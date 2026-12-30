"""The `queue:part1` PART1_RUN handler (AI-048): one request to its windows (UML 2.10, CT-09).

The runtime (AI-011) claims the run, retries technical failures up to `part1_max_retries`, and
commits these writes with the guarded `part1_runs` update, or rolls all of them back. The handler
never commits. It:

1. stops unless the request is CUSTOMS_APPROVED (PRECONDITION_FAILED: never retried);
2. gets the forecast: a fresh pull or usable stored data (AI-041), or the MANUAL run named by a
   MANUAL_DATA job. With none, the outcome is ENV_DATA_UNAVAILABLE and there is no proposal;
3. gets the tide (AI-042) and the surge (AI-043), and assesses every step (`assessment.py`);
4. checks the status again, now locked, whatever the outcome, and inserts the proposal with its
   windows, its blocked periods and the demand slots. NO_FEASIBLE_WINDOW also has a proposal,
   without windows (DEC-07).

Earlier runs and proposals are set to REPLACED by the Backend (DEC-08); this worker has no right to.
"""

import logging
from collections.abc import Callable, Mapping
from dataclasses import dataclass
from datetime import UTC, datetime, timedelta
from decimal import ROUND_HALF_EVEN, Decimal
from pathlib import Path
from typing import Final

from common.config import (
    ConfigurationError,
    OptionalEnvVar,
    PortSettings,
    WorkerPart,
    require_env,
)
from common.db.repository import WorkerRepository
from common.registry import ArtifactStore
from common.runtime.envelope import JobType
from common.runtime.errors import ErrorCategory, JobError
from common.runtime.logs import log_event
from common.runtime.runs import Connection
from common.runtime.worker import JobContext, JobResult, WorkerDefinition
from part1.demand import (
    SLOT_KEY,
    DemandForecast,
    Period,
    forecast,
    read_context,
    resolve_scorer,
    slot_length,
    slot_rows,
    slots_covering,
)
from part1.ingestion.on_demand import on_demand_pull, request_window
from part1.ingestion.scheduled import HORIZON_KEY, MAX_AGE_KEY, ProviderFactory
from part1.ingestion.store import utc_seconds
from part1.run.assessment import (
    Assessment,
    Outcome,
    RunInputs,
    assess_run,
    environment_steps,
    time_grid,
)
from part1.run.inputs import (
    read_forecast,
    read_port_inputs,
    require_eligible,
    require_manual_run,
)
from part1.scheduler.loop import provider_factory
from part1.surge.residual import GAP_KEY, gap_tolerance, read_tide, surge_for_runs
from part1.tide.compute import ensure_tide
from part1.ukc import SQUAT_SETTING_KEYS, SquatThresholds, squat_thresholds

WORKER_VERSION: Final = "part1-0.1.0"
STEP_KEY: Final = "part1_time_step_minutes"  # DEC-24
MIN_WINDOW_KEY: Final = "part1_min_window_minutes"  # DEC-24
RETRIES_KEY: Final = "part1_max_retries"  # read by the runtime
USED_SETTING_KEYS: Final = (
    HORIZON_KEY,
    STEP_KEY,
    MIN_WINDOW_KEY,
    SLOT_KEY,
    MAX_AGE_KEY,
    GAP_KEY,
    RETRIES_KEY,
    *SQUAT_SETTING_KEYS,
)
ASSESSED: Final = "part1_run_assessed"
_THOUSANDTH: Final = Decimal("0.001")  # `peak_congestion_score` decimal(4,3)

Clock = Callable[[], datetime]


@dataclass(frozen=True)
class _Settings:
    """Read before the providers are asked, so a missing one fails at once."""

    step: timedelta
    min_window: timedelta
    slot: timedelta
    gap: timedelta
    thresholds: SquatThresholds

    @classmethod
    def read(cls, settings: PortSettings) -> _Settings:
        step = _minutes(settings, STEP_KEY)
        min_window = _minutes(settings, MIN_WINDOW_KEY)
        # The grid can lose up to a step at each end. Too short a horizon would look like unsafe
        # conditions (NO_FEASIBLE_WINDOW) instead of a wrong setting.
        if timedelta(hours=settings.get_int(HORIZON_KEY)) < min_window + 2 * step:
            raise ConfigurationError(
                f"{HORIZON_KEY} is too short to hold {MIN_WINDOW_KEY}",
                [HORIZON_KEY, MIN_WINDOW_KEY, STEP_KEY],
            )
        return cls(
            step,
            min_window,
            slot_length(settings),
            gap_tolerance(settings),
            squat_thresholds(settings),
        )


def _minutes(settings: PortSettings, key: str) -> timedelta:
    minutes = settings.get_int(key)
    if minutes <= 0:
        raise ConfigurationError(f"{key} must be positive, not {minutes}", [key])
    return timedelta(minutes=minutes)


def make_handler(
    build_providers: ProviderFactory,
    store: ArtifactStore,
    clock: Clock = lambda: datetime.now(UTC),
) -> Callable[[JobContext], JobResult]:
    """The PART1_RUN handler. `clock` is replaced only by tests on recorded forecasts."""

    def handler(context: JobContext) -> JobResult:
        run_id = context.envelope.run_id
        if run_id is None:  # the envelope schema requires it for PART1_RUN
            raise JobError(ErrorCategory.INVALID_ENVELOPE, "PART1_RUN needs a run_id")
        payload = context.envelope.payload
        request_id = int(payload["berthing_request_id"])
        connection = context.connection
        now = utc_seconds(clock())

        require_eligible(connection, request_id)
        settings = _Settings.read(context.settings)
        horizon = request_window(now, context.settings)
        port = read_port_inputs(connection, request_id)

        manual_run_id = payload.get("manual_forecast_run_id")
        forecast_run_id: int | None
        if manual_run_id is None:
            forecast_run_id = on_demand_pull(
                connection, request_id, context.settings, build_providers, now
            ).forecast_run_id
        else:
            forecast_run_id = require_manual_run(connection, int(manual_run_id), request_id)
        if forecast_run_id is None:
            return _unavailable(connection, request_id)

        tide_run_id = ensure_tide(connection, horizon.start, horizon.end, now)
        moments = time_grid(horizon.start, horizon.end, settings.step)
        series = read_forecast(connection, forecast_run_id)
        tide_datum, tide = read_tide(connection, tide_run_id)
        surge = surge_for_runs(connection, forecast_run_id, tide_run_id, moments, context.settings)
        assessment = assess_run(
            RunInputs(
                steps=environment_steps(
                    moments,
                    series.samples,
                    tide=tide,
                    surge=[point.surge_m for point in surge],
                    max_gap=settings.gap,
                ),
                min_window=settings.min_window,
                units=series.units,
                vessel=port.vessel,
                channels=port.channels,
                berths=port.berths,
                constraint_types=port.constraint_types,
                constraints=port.constraints,
                scope=port.scope,
                tide_datum=tide_datum,
                thresholds=settings.thresholds,
            )
        )
        log_event(
            logging.INFO,
            ASSESSED,
            {
                "berthing_request_id": request_id,
                "outcome": assessment.outcome.value,
                "forecast_run_id": forecast_run_id,
                "tide_prediction_run_id": tide_run_id,
                "windows": len(assessment.windows),
                # `blocked_periods` can't say which steps only lacked a reading; this can (D5).
                "blocked_steps": dict(assessment.blocked_steps),
                "squat_warnings": list(assessment.squat_warnings),
            },
        )
        if assessment.outcome is Outcome.ENV_DATA_UNAVAILABLE:
            return _unavailable(connection, request_id)

        slots = slots_covering(Period(horizon.start, horizon.end), settings.slot)
        demand = forecast(
            resolve_scorer(connection, store),
            slots,
            read_context(connection, slots, as_of=now, exclude_request_id=request_id),
        )
        require_eligible(connection, request_id, lock=True)
        proposal_id = write(
            WorkerRepository(connection, WorkerPart.PART1, run_id),
            request_id,
            forecast_run_id,
            tide_run_id,
            assessment,
            demand,
        )
        return JobResult(
            outcome=assessment.outcome.value,
            run_columns={"entry_window_proposal_id": proposal_id},
            completion_fields={"entry_window_proposal_id": proposal_id},
        )

    return handler


def _unavailable(connection: Connection, request_id: int) -> JobResult:
    """The data is missing, not the conditions unsafe: no proposal, a null id in C-06 (DEC-07)."""
    require_eligible(connection, request_id, lock=True)
    return JobResult(
        outcome=Outcome.ENV_DATA_UNAVAILABLE.value,
        completion_fields={"entry_window_proposal_id": None},
    )


def write(
    repository: WorkerRepository,
    request_id: int,
    forecast_run_id: int,
    tide_run_id: int,
    assessment: Assessment,
    demand: DemandForecast,
) -> int:
    """The proposal and its rows, in the runtime's transaction; returns the proposal id."""
    peak = demand.peak(assessment.windows)
    proposal_id = repository.insert(
        "entry_window_proposals",
        {
            "berthing_request_id": request_id,
            "forecast_run_id": forecast_run_id,
            "tide_prediction_run_id": tide_run_id,
            "peak_congestion_score": None
            if peak is None
            else Decimal(str(peak)).quantize(_THOUSANDTH, ROUND_HALF_EVEN),
            "status": "PROPOSED",
            "generated_at": demand.generated_at,
        },
    )
    repository.insert_many(
        "feasible_windows",
        [
            {
                "proposal_id": proposal_id,
                "window_start": window.start,
                "window_end": window.end,
                "confidence": None,  # DEC-25
            }
            for window in assessment.windows
        ],
    )
    repository.insert_many(
        "blocked_periods",
        [
            {
                "proposal_id": proposal_id,
                "period_start": span.start,
                "period_end": span.end,
                "limiting_constraint_type_id": span.constraint_type_id,
            }
            for span in assessment.blocked
        ],
    )
    repository.insert_many("demand_forecast_slots", slot_rows(demand))
    return proposal_id


def definition(env: Mapping[str, str]) -> WorkerDefinition:
    """The Part 1 worker for `run_worker` (`AI_ARTIFACT_DIR` is required)."""
    root = require_env(env, [OptionalEnvVar.ARTIFACT_DIR])[OptionalEnvVar.ARTIFACT_DIR]
    handler = make_handler(provider_factory(env), ArtifactStore(Path(root)))
    return WorkerDefinition(JobType.PART1_RUN, handler, USED_SETTING_KEYS, WORKER_VERSION)
