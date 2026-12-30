"""The Part 3 scheduler (AI-073): cadence on a test clock, failures, C-06 and the loop."""

import contextlib
import json
from collections.abc import Callable, Iterator, Sequence
from contextlib import contextmanager
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Any

import pytest

from common.config import ConfigurationError, PortSettings
from common.observability import METRICS
from common.runtime.envelope import load_schemas
from common.runtime.errors import ErrorCategory, JobError
from common.runtime.runs import Connection
from common.runtime.runs import Cursor as RuntimeCursor
from part3.scheduler import loop
from part3.scheduler.loop import CRON_KEY, EVALUATION_STEPS, EvaluationScheduler, Step, run_loop
from tests.unit.part1.ingestion.stubs import capture, events

SCHEMAS = load_schemas(Path(__file__).resolve().parents[4] / "docs" / "ref" / "ai-payloads")
START = datetime(2026, 11, 2, tzinfo=UTC)
MINUTE = timedelta(minutes=1)
DAILY = (CRON_KEY, "0 2 * * *", "STRING")


class Cursor:
    rowcount = 0

    def __init__(self, rows: Sequence[Sequence[Any]]) -> None:
        self._rows = rows

    def execute(self, query: str, args: Any = None) -> object:
        assert "port_settings" in query
        return None

    def fetchone(self) -> Any:
        raise AssertionError("not used")

    def fetchall(self) -> Sequence[Sequence[Any]]:
        return self._rows

    def close(self) -> None:
        return None


class FakeConnection:
    def __init__(self, port: Port) -> None:
        self._port = port

    def cursor(self) -> RuntimeCursor:
        return Cursor(self._port.rows)

    def commit(self) -> None:
        self._port.log.append("commit")

    def rollback(self) -> None:
        self._port.log.append("rollback")

    def close(self) -> None:
        self._port.log.append("close")


class Port:
    """The settings, the lock, the queue and what happened to them, in order."""

    def __init__(self, *rows: Sequence[Any]) -> None:
        self.rows: list[Sequence[Any]] = list(rows)
        self.log: list[str] = []
        self.sent: list[dict[str, Any]] = []
        self.runs: list[datetime] = []
        self.down = False
        self.redis_down = False
        self.lock_free = True

    def connect(self) -> Connection:
        if self.down:
            raise OSError("secret host is down")
        return FakeConnection(self)

    def rpush(self, name: Any, *values: Any) -> Any:
        assert name == "queue:ai-results"
        if self.redis_down:
            raise OSError("redis is down")
        self.log.append("send")
        self.sent += [json.loads(value) for value in values]

    @contextmanager
    def lock(self, _connection: Connection) -> Iterator[bool]:
        yield self.lock_free

    def step(self, _c: Connection, _s: PortSettings, now: datetime) -> Sequence[int]:
        self.runs.append(now)
        self.log.append("step")
        return ()


@pytest.fixture
def port(monkeypatch: pytest.MonkeyPatch, caplog: pytest.LogCaptureFixture) -> Port:
    port = Port(DAILY)
    monkeypatch.setattr(loop, "evaluation_lock", port.lock)
    capture(caplog)
    return port


def scheduler(port: Port, *steps: Step, start: datetime = START) -> EvaluationScheduler:
    return EvaluationScheduler(port.connect, port, SCHEMAS, start, steps or (port.step,))


def tick_through(
    subject: EvaluationScheduler, start: datetime, end: datetime, every: timedelta = MINUTE
) -> None:
    now = start
    while now <= end:
        subject.tick(now)
        now += every


def test_runs_at_the_configured_cadence(port: Port) -> None:
    tick_through(scheduler(port), START, START + timedelta(days=3) - MINUTE)
    assert port.runs == [START + timedelta(days=day, hours=2) for day in range(3)]
    assert len(port.sent) == 3


def test_drifting_ticks_give_one_run_per_slot(port: Port) -> None:
    every = timedelta(seconds=67)
    tick_through(scheduler(port), START, START + timedelta(days=2), every)
    assert len(port.runs) == 2
    for day, run in enumerate(port.runs):
        slot = START + timedelta(days=day, hours=2)
        assert slot <= run < slot + every


def test_several_slots_in_one_interval_give_one_run(port: Port) -> None:
    port.rows = [(CRON_KEY, "*/5 * * * *", "STRING")]
    scheduler(port).tick(START + timedelta(hours=1))
    assert len(port.runs) == 1


def test_a_slot_before_the_start_is_not_caught_up(port: Port) -> None:
    start = START + timedelta(hours=2, minutes=30)
    subject = scheduler(port, start=start)
    tick_through(subject, start, start + timedelta(hours=23, minutes=29))
    assert port.runs == []
    subject.tick(START + timedelta(days=1, hours=2))
    assert len(port.runs) == 1


def test_a_changed_cron_applies_from_the_next_tick(port: Port) -> None:
    subject = scheduler(port)
    subject.tick(START + MINUTE)
    port.rows = [(CRON_KEY, "2 0 * * *", "STRING")]
    subject.tick(START + 2 * MINUTE)
    assert port.runs == [START + 2 * MINUTE]


def test_a_clock_set_back_does_not_repeat_a_slot(port: Port) -> None:
    subject = scheduler(port)
    two = START + timedelta(hours=2)
    subject.tick(two)
    tick_through(subject, two - 10 * MINUTE, two + 10 * MINUTE)
    assert port.runs == [two]


@pytest.mark.parametrize(
    "rows", [[], [(CRON_KEY, "2", "INT")], [(CRON_KEY, "not a cron", "STRING")]]
)
def test_an_unusable_cron_fails_the_job_once_until_it_is_seeded(
    port: Port, caplog: pytest.LogCaptureFixture, rows: list[Sequence[Any]]
) -> None:
    port.rows = rows
    subject = scheduler(port)
    tick_through(subject, START, START + timedelta(hours=3))
    assert port.runs == []
    assert len(port.sent) == 1
    assert port.sent[0]["status"] == "FAILED"
    assert port.sent[0]["error_category"] == "CONFIGURATION_ERROR"
    assert [e["event"] for e in events(caplog)].count("part3_evaluation_failed") == 1

    port.rows = [DAILY]
    # 02:00 passed while the key was unusable, so the next run is tomorrow's.
    tick_through(subject, START + timedelta(hours=3), START + timedelta(days=1, hours=2))
    assert port.runs == [START + timedelta(days=1, hours=2)]

    port.rows = rows
    subject.tick(START + timedelta(days=1, hours=2, minutes=1))
    assert len(port.sent) == 3  # the problem came back, so it is reported again


def test_a_database_outage_delays_the_run(port: Port) -> None:
    subject = scheduler(port)
    subject.tick(START + timedelta(hours=1, minutes=59))
    port.down = True
    with pytest.raises(OSError):
        subject.tick(START + timedelta(hours=2))
    port.down = False
    back = START + timedelta(hours=2, minutes=7)
    subject.tick(back)
    assert port.runs == [back]


def test_a_held_lock_skips_the_slot(port: Port, caplog: pytest.LogCaptureFixture) -> None:
    subject = scheduler(port)
    port.lock_free = False
    subject.tick(START + timedelta(hours=2))
    port.lock_free = True
    subject.tick(START + timedelta(hours=2, minutes=1))
    assert port.runs == [] and port.sent == []
    assert "part3_evaluation_skipped" in [e["event"] for e in events(caplog)]


def test_c06_is_sent_after_the_commit(port: Port) -> None:
    scheduler(port).tick(START + timedelta(hours=2))
    assert port.log[-4:] == ["step", "commit", "send", "close"]
    message = port.sent[0]
    SCHEMAS.completion.validate(message)
    assert (message["job_type"], message["run_id"]) == ("PART3_EVALUATION", None)
    assert (message["status"], message["outcome"]) == ("DONE", "EVALUATED")
    assert "drift_measurement_ids" not in message


def test_drifted_ids_of_every_step_are_reported(port: Port) -> None:
    subject = scheduler(port, lambda *_: (41,), port.step, lambda *_: (42, 43))
    subject.tick(START + timedelta(hours=2))
    assert port.sent[0]["outcome"] == "DRIFT_DETECTED"
    assert port.sent[0]["drift_measurement_ids"] == [41, 42, 43]


@pytest.mark.parametrize(
    ("error", "category"),
    [
        (JobError(ErrorCategory.DATA_UNAVAILABLE, "no rows"), "DATA_UNAVAILABLE"),
        (JobError(ErrorCategory.SOLVER_ERROR, "not for Part 3"), "INTERNAL_ERROR"),
        (ConfigurationError("no threshold"), "CONFIGURATION_ERROR"),
        (RuntimeError("secret text"), "INTERNAL_ERROR"),
    ],
)
def test_a_failed_step_rolls_back_and_waits_for_the_next_slot(
    port: Port, caplog: pytest.LogCaptureFixture, error: Exception, category: str
) -> None:
    def fail(*_: object) -> Sequence[int]:
        raise error

    subject = scheduler(port, port.step, fail)
    subject.tick(START + timedelta(hours=2))
    assert port.log[-4:] == ["step", "rollback", "send", "close"]
    SCHEMAS.completion.validate(port.sent[0])
    assert port.sent[0]["status"] == "FAILED"
    assert port.sent[0]["error_category"] == category
    assert "secret text" not in str(events(caplog))
    subject.tick(START + timedelta(hours=2, minutes=1))
    assert len(port.runs) == 1


def test_a_failed_send_is_logged_and_the_run_is_not_repeated(
    port: Port, caplog: pytest.LogCaptureFixture
) -> None:
    port.redis_down = True
    subject = scheduler(port)
    subject.tick(START + timedelta(hours=2))
    subject.tick(START + timedelta(hours=2, minutes=1))
    assert len(port.runs) == 1
    assert "completion_not_sent" in [e["event"] for e in events(caplog)]


@pytest.mark.parametrize("broken", ["metrics", "close"])
def test_an_error_after_the_commit_does_not_repeat_the_slot(
    port: Port, monkeypatch: pytest.MonkeyPatch, broken: str
) -> None:
    def fail(*_: object, **__: object) -> None:
        raise OSError("gone")

    subject = scheduler(port)
    with monkeypatch.context() as patch:
        if broken == "metrics":
            patch.setattr(METRICS, "observe", fail)
        else:
            patch.setattr(FakeConnection, "close", fail)
        with contextlib.suppress(OSError):
            subject.tick(START + timedelta(hours=2))
    subject.tick(START + timedelta(hours=2, minutes=1))
    assert len(port.runs) == 1
    assert len(port.sent) == 1


def test_no_step_is_scheduled_yet_and_the_log_says_so(
    port: Port, caplog: pytest.LogCaptureFixture
) -> None:
    """Ruling of 2026-12-30: no OVERRIDE_RATE before R9 is approved, no retraining."""
    assert EVALUATION_STEPS == ()
    EvaluationScheduler(port.connect, port, SCHEMAS, START).tick(START + timedelta(hours=2))
    done = [e for e in events(caplog) if e["event"] == "job_metrics"]
    assert len(done) == 1
    assert done[0]["steps"] == 0 and done[0]["outcome"] == "EVALUATED"


def test_the_loop_survives_a_failed_tick_and_stops(caplog: pytest.LogCaptureFixture) -> None:
    capture(caplog)
    ticks: list[datetime] = []

    def tick(now: datetime) -> None:
        ticks.append(now)
        if len(ticks) == 1:
            raise RuntimeError("secret text")

    waits: list[float] = []

    def wait(seconds: float) -> bool:
        waits.append(seconds)
        return len(ticks) == 3

    clock: Callable[[], datetime] = lambda: START  # noqa: E731
    run_loop(tick, clock=clock, wait=wait)
    assert len(ticks) == 3 and waits == [60, 60, 60]
    failed = [e for e in events(caplog) if e["event"] == "part3_scheduler_tick_failed"]
    assert len(failed) == 1 and "secret text" not in str(failed[0])


def test_startup_stops_on_missing_configuration(caplog: pytest.LogCaptureFixture) -> None:
    capture(caplog)
    assert loop.main({}) == 1
