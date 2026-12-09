"""A1 on-demand pull for one Part 1 run (AI-041; UML 2.10; architecture §7.2, §7.9).

Each run asks the providers afresh (PRIMARY, then SECONDARY) and writes an ON_DEMAND
`forecast_runs` row carrying its `berthing_request_id` (`chk_fr_on_demand`). When both fail, the
FAILED row records that, and stored data may stand in only if it was pulled within
`part1_stored_data_max_age_hours` and covers the request horizon. With nothing usable, the run's
outcome is ENV_DATA_UNAVAILABLE (CT-10, C-06): the data is missing, not the conditions unsafe.

Stored data is the port-wide SCHEDULED series, or this request's own earlier ON_DEMAND pull;
another request's pull is never used (AD-10 note: each request uses its own data). MANUAL runs
reach Part 1 only through `manual_forecast_run_id` (C-01 `MANUAL_DATA`), which AI-048 handles.

Nothing here commits: under the runtime, the writes commit with the run's guarded final update.
"""

import logging
from dataclasses import dataclass
from datetime import datetime, timedelta
from enum import StrEnum
from typing import Final

import sqlalchemy as sa

from common.config import PortSettings, WorkerPart
from common.db.connection import core_of
from common.db.repository import WorkerRepository
from common.db.tables import FORECAST_RUNS
from common.runtime.logs import log_event
from common.runtime.runs import Connection
from part1.ingestion.providers import Window
from part1.ingestion.pull import ProviderFailure, pull_with_fallback
from part1.ingestion.scheduled import HORIZON_KEY, MAX_AGE_KEY, ProviderFactory
from part1.ingestion.store import (
    ON_DEMAND,
    SCHEDULED,
    StoredRun,
    is_stale,
    read_port_position,
    stored_run,
    utc_seconds,
    write_failed,
    write_success,
)
from part1.tide.datum_offset import active_datum_offset

ENV_DATA_UNAVAILABLE: Final = "ENV_DATA_UNAVAILABLE"
STORED_DATA_USED: Final = "forecast_stored_data_used"


class DataSource(StrEnum):
    FRESH = "FRESH"  # this run's own pull answered
    STORED = "STORED"  # both providers failed; usable stored data stands in (stale warning)
    UNAVAILABLE = "UNAVAILABLE"  # nothing usable: outcome ENV_DATA_UNAVAILABLE


@dataclass(frozen=True)
class EnvironmentData:
    source: DataSource
    forecast_run_id: int | None  # the run whose points the assessment uses
    pull_run_id: int  # the ON_DEMAND row this pull wrote (SUCCESS or FAILED)
    failures: tuple[ProviderFailure, ...]

    def __post_init__(self) -> None:
        if (self.forecast_run_id is None) != (self.source is DataSource.UNAVAILABLE):
            raise ValueError("usable data names its forecast run; unavailable data names none")

    @property
    def outcome(self) -> str | None:
        """The `part1_runs.outcome` this forces, if any."""
        return ENV_DATA_UNAVAILABLE if self.source is DataSource.UNAVAILABLE else None

    @property
    def stale_warning(self) -> bool:
        return self.source is DataSource.STORED


def request_window(now: datetime, settings: PortSettings) -> Window:
    """The request horizon: `part1_assessment_horizon_hours` from now (C-01 carries none)."""
    return Window(now, now + timedelta(hours=settings.get_int(HORIZON_KEY)))


def _own_or_port_wide(berthing_request_id: int) -> sa.ColumnElement[bool]:
    return sa.or_(
        FORECAST_RUNS.c.pull_type == SCHEDULED,
        sa.and_(
            FORECAST_RUNS.c.pull_type == ON_DEMAND,
            FORECAST_RUNS.c.berthing_request_id == berthing_request_id,
        ),
    )


def _newest(connection: Connection, *conditions: sa.ColumnElement[bool]) -> StoredRun | None:
    found = (
        core_of(connection)
        .execute(
            sa.select(FORECAST_RUNS)
            .where(FORECAST_RUNS.c.status == "SUCCESS", *conditions)
            .order_by(FORECAST_RUNS.c.pulled_at.desc(), FORECAST_RUNS.c.id.desc())
            .limit(1)
        )
        .mappings()
        .first()
    )
    return None if found is None else stored_run(found)


def usable_stored_run(
    connection: Connection,
    berthing_request_id: int,
    required: Window,
    now: datetime,
    max_age_hours: int,
) -> StoredRun | None:
    """The newest successful run this request may use that is recent enough and covers it."""
    oldest = utc_seconds(now - timedelta(hours=max_age_hours))
    if oldest < now - timedelta(hours=max_age_hours):  # fractions dropped: stay within the limit
        oldest += timedelta(seconds=1)
    return _newest(
        connection,
        _own_or_port_wide(berthing_request_id),
        FORECAST_RUNS.c.pulled_at >= oldest,
        FORECAST_RUNS.c.horizon_start <= required.start,
        FORECAST_RUNS.c.horizon_end >= required.end,
    )


def on_demand_pull(
    connection: Connection,
    berthing_request_id: int,
    settings: PortSettings,
    build_providers: ProviderFactory,
    now: datetime,
) -> EnvironmentData:
    """Pull fresh data for one request, or fall back to usable stored data. The caller commits."""
    if berthing_request_id < 1:
        raise ValueError("an ON_DEMAND pull needs the run's berthing_request_id")
    required = request_window(now, settings)
    max_age = settings.get_int(MAX_AGE_KEY)
    offset = active_datum_offset(connection)
    providers = build_providers(
        read_port_position(connection), None if offset is None else offset.msl_above_datum_m
    )
    log_fields = {"berthing_request_id": berthing_request_id}
    outcome = pull_with_fallback(
        providers, required, required, pull_type=ON_DEMAND, log_fields=log_fields
    )
    repository = WorkerRepository(connection, WorkerPart.PART1)
    if outcome.result is not None:
        run_id = write_success(
            repository,
            outcome.result,
            pull_type=ON_DEMAND,
            pulled_at=now,
            berthing_request_id=berthing_request_id,
        )
        return EnvironmentData(DataSource.FRESH, run_id, run_id, outcome.failures)
    stored = usable_stored_run(connection, berthing_request_id, required, now, max_age)
    latest = _newest(connection, _own_or_port_wide(berthing_request_id))
    ordered = sorted(providers, key=lambda p: p.rank.value)  # PRIMARY sorts first
    pull_run_id = write_failed(
        repository,
        sources=[p.source for p in ordered],
        units=ordered[0].default_units,
        pull_type=ON_DEMAND,
        pulled_at=now,
        data_stale=is_stale(
            None if latest is None else latest.pulled_at, now, max_age_hours=max_age
        ),
        berthing_request_id=berthing_request_id,
    )
    if stored is None:
        return EnvironmentData(DataSource.UNAVAILABLE, None, pull_run_id, outcome.failures)
    log_event(
        logging.WARNING,
        STORED_DATA_USED,
        {
            **log_fields,
            "forecast_run_id": stored.id,
            "pulled_at": stored.pulled_at.isoformat(),
            "age_hours": round((now - stored.pulled_at).total_seconds() / 3600, 2),
        },
    )
    return EnvironmentData(DataSource.STORED, stored.id, pull_run_id, outcome.failures)
