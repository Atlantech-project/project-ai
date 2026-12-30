"""The Part 3 scheduler loop (AI-073; DEC-31 Option 1: inside the Part 3 worker, no queue).

Each tick reads `part3_evaluation_cron` (per tick, no cache, CT-18 §4). When a cron minute has
passed since the last tick, one evaluation runs under a database lock, in one transaction, and
its C-06 is sent after the commit (CT-14). A slot missed while the worker was down, skipped
because the lock was held, or failed, waits for the next cron match.

`EVALUATION_STEPS` is empty: no metric is both approved and computable yet. `OVERRIDE_RATE` must
not be added before R9 is approved (AI Team, 2026-12-30). Retraining is not scheduled here. The
lock doesn't stop a second worker from repeating a finished slot, so run one Part 3 worker, and
make a step that writes metrics skip a period it has already stored.
"""

import json
import logging
import os
import signal
import socket
import sys
import threading
import time
import uuid
from collections.abc import Callable, Mapping, Sequence
from datetime import UTC, datetime
from typing import Any, Final, Protocol

from common.config import (
    ConfigurationError,
    PortSettings,
    WorkerPart,
    load_env_settings,
    read_port_settings,
)
from common.db.connection import connect_worker, dispose_engines, transaction
from common.observability import METRICS
from common.runtime.envelope import Schemas, load_schemas, resolve_schema_dir
from common.runtime.errors import ErrorCategory, JobError
from common.runtime.logs import configure_logging, job_log_context, log_event
from common.runtime.runs import Connection
from common.runtime.worker import AI_RESULTS_QUEUE, connect_redis
from part3.scheduler.cron import parse_cron
from part3.scheduler.lock import evaluation_lock

CRON_KEY: Final = "part3_evaluation_cron"
JOB_TYPE: Final = "PART3_EVALUATION"
WORKER_VERSION: Final = "part3-0.1.0"
TICK_SECONDS: Final = 60
_COMPLETION_VERSION: Final = "1.0"
# The categories the C-06 schema allows for PART3_EVALUATION.
_ALLOWED: Final = frozenset(
    {
        ErrorCategory.DATA_UNAVAILABLE,
        ErrorCategory.CONFIGURATION_ERROR,
        ErrorCategory.TIMEOUT,
        ErrorCategory.INTERNAL_ERROR,
    }
)

# One part of an evaluation. It writes its rows without committing and returns the ids of the
# `drift_measurements` rows that are drifted.
type Step = Callable[[Connection, PortSettings, datetime], Sequence[int]]

EVALUATION_STEPS: Final[tuple[Step, ...]] = ()


class ResultsQueue(Protocol):
    def rpush(self, name: Any, *values: Any) -> Any: ...


def _category(error: Exception) -> ErrorCategory:
    if isinstance(error, JobError) and error.category in _ALLOWED:
        return error.category
    if isinstance(error, ConfigurationError):
        return ErrorCategory.CONFIGURATION_ERROR
    return ErrorCategory.INTERNAL_ERROR


class EvaluationScheduler:
    """Decides on each tick whether an evaluation is due, and runs it."""

    def __init__(
        self,
        connect: Callable[[], Connection],
        results: ResultsQueue,
        schemas: Schemas,
        started_at: datetime,
        steps: Sequence[Step] = EVALUATION_STEPS,
    ) -> None:
        self._connect = connect
        self._results = results
        self._schemas = schemas
        self._steps = tuple(steps)
        self._checked = started_at
        self._problem: str | None = None

    def tick(self, now: datetime) -> None:
        """Run the evaluation if it is due. If the database is unreachable this raises, and the
        slot stays due for the next tick."""
        connection = self._connect()
        try:
            with transaction(connection):
                settings = read_port_settings(connection)
            try:
                cron = parse_cron(CRON_KEY, settings.get_str(CRON_KEY))
            except ConfigurationError as error:
                self._report_problem(error)
            else:
                self._problem = None
                if cron.due(self._checked, now):
                    self._evaluate(connection, settings, now)
        finally:
            connection.close()
        self._mark_checked(now)

    def _mark_checked(self, now: datetime) -> None:
        # A clock set back must not make a finished slot due again.
        self._checked = max(self._checked, now)

    def _report_problem(self, error: ConfigurationError) -> None:
        """Fail the job once per problem, not once per tick."""
        if str(error) == self._problem:
            return
        self._problem = str(error)
        job_id = str(uuid.uuid4())
        with job_log_context({"job_type": JOB_TYPE, "job_id": job_id}):
            self._send(self._failed(job_id, error))

    def _evaluate(self, connection: Connection, settings: PortSettings, now: datetime) -> None:
        job_id = str(uuid.uuid4())
        fields: dict[str, object] = {
            "job_type": JOB_TYPE,
            "job_id": job_id,
            "steps": len(self._steps),
        }
        began = time.monotonic()
        with job_log_context(fields):
            with evaluation_lock(connection) as held:
                # From here the slot is used up, whatever fails later: it must not run twice.
                self._mark_checked(now)
                if not held:
                    log_event(logging.WARNING, "part3_evaluation_skipped", {"reason": "locked"})
                    return
                try:
                    with transaction(connection):
                        drifted = [
                            row_id
                            for step in self._steps
                            for row_id in step(connection, settings, now)
                        ]
                        message = self._done(job_id, drifted)
                except Exception as error:  # noqa: BLE001 - reported as a FAILED job
                    message = self._failed(job_id, error)
            self._send(message)
            METRICS.observe(
                job_type=JOB_TYPE,
                completion=message,
                duration_ms=round((time.monotonic() - began) * 1000),
                queue_wait_ms=None,
                fields=fields,
            )

    def _done(self, job_id: str, drifted: Sequence[int]) -> dict[str, object]:
        if drifted:
            return self._completion(
                job_id, "DONE", "DRIFT_DETECTED", None, {"drift_measurement_ids": list(drifted)}
            )
        return self._completion(job_id, "DONE", "EVALUATED", None)

    def _failed(self, job_id: str, error: Exception) -> dict[str, object]:
        category = _category(error)
        # Only our own messages are logged: a driver's text can hold values.
        known = isinstance(error, (ConfigurationError, JobError))
        log_event(
            logging.ERROR,
            "part3_evaluation_failed",
            {
                "error_category": category.value,
                "reason": str(error) if known else f"unexpected {type(error).__name__}",
            },
        )
        return self._completion(job_id, "FAILED", None, category)

    def _completion(
        self,
        job_id: str,
        status: str,
        outcome: str | None,
        category: ErrorCategory | None,
        extra: Mapping[str, object] | None = None,
    ) -> dict[str, object]:
        """Build C-06 and check it against its schema; a DONE one before anything is committed."""
        message: dict[str, object] = {
            "contract_version": _COMPLETION_VERSION,
            "job_type": JOB_TYPE,
            "job_id": job_id,
            "run_id": None,
            "status": status,
            "outcome": outcome,
            "error_category": None if category is None else category.value,
            "finished_at": datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ"),
            "worker_version": WORKER_VERSION,
            **(extra or {}),
        }
        self._schemas.completion.validate(message)
        return message

    def _send(self, message: Mapping[str, object]) -> None:
        try:
            self._results.rpush(AI_RESULTS_QUEUE, json.dumps(message))
        except Exception:
            # Committed already. The Backend's poller covers drifted rows (CT-14).
            log_event(logging.ERROR, "completion_not_sent", {}, exc_info=True)


def run_loop(
    tick: Callable[[datetime], object],
    *,
    clock: Callable[[], datetime],
    wait: Callable[[float], bool],
) -> None:
    """Call `tick` until `wait` returns True; a failing tick is logged (type only) and skipped."""
    while True:
        try:
            tick(clock())
        except Exception as error:  # noqa: BLE001 - the scheduler must outlive one bad tick
            fields = {"exception": type(error).__name__}
            log_event(logging.ERROR, "part3_scheduler_tick_failed", fields)
        if wait(TICK_SECONDS):
            return


def main(env: Mapping[str, str] = os.environ) -> int:
    configure_logging()
    fields = {"job_type": JOB_TYPE, "host": socket.gethostname()}
    try:
        settings = load_env_settings(env, WorkerPart.PART3)
        schemas = load_schemas(resolve_schema_dir(env))
        results = connect_redis(settings.redis_url)
        results.ping()
    except Exception as error:  # noqa: BLE001 - the exit code tells the service manager
        known = isinstance(error, ConfigurationError)
        reason = str(error) if known else f"unexpected {type(error).__name__}"
        log_event(logging.CRITICAL, "startup_failed", fields | {"reason": reason})
        return 1

    stopping = threading.Event()
    for name in (signal.SIGTERM, signal.SIGINT):
        signal.signal(name, lambda *_: stopping.set())
    scheduler = EvaluationScheduler(
        lambda: connect_worker(settings), results, schemas, datetime.now(UTC)
    )
    log_event(logging.INFO, "worker_started", fields)
    run_loop(scheduler.tick, clock=lambda: datetime.now(UTC), wait=stopping.wait)
    dispose_engines()
    log_event(logging.INFO, "worker_stopped", fields)
    return 0


if __name__ == "__main__":  # pragma: no cover
    sys.exit(main())
