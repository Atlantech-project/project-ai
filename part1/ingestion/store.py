"""`forecast_runs` and `environment_forecast_points`, as A1 writes and reads them (AI-040, AI-041).

The Part 1 worker may only INSERT into both tables (CT-15, `r_part1`), so nothing is ever updated
or deleted: every pull adds one run, and a failed pull adds a FAILED run without points.

`data_stale` follows the column comment, "1 = latest data older than the allowed age": a
successful pull is fresh (0); a failed pull is 1 when no successful run of the port-wide series
(SCHEDULED) was pulled within `part1_stored_data_max_age_hours`.
"""

from dataclasses import dataclass
from datetime import UTC, datetime, timedelta
from decimal import Decimal

import sqlalchemy as sa

from common.config import ConfigurationError
from common.db.connection import core_of
from common.db.repository import WorkerRepository
from common.db.tables import FORECAST_RUNS, PORT_PROFILES
from common.runtime.runs import Connection
from part1.providers.result import ForecastResult, Location
from part1.providers.values import RunUnits

SCHEDULED = "SCHEDULED"
ON_DEMAND = "ON_DEMAND"


@dataclass(frozen=True)
class StoredRun:
    id: int
    source: str
    provider_rank: str | None
    pull_type: str
    berthing_request_id: int | None
    pulled_at: datetime
    horizon_start: datetime | None
    horizon_end: datetime | None


def utc_seconds(value: datetime) -> datetime:
    """`value` in UTC without fractions: `pulled_at` is DATETIME(0), which would round them."""
    if value.utcoffset() is None:
        raise ValueError(f"time {value!r} is not timezone-aware")
    return value.astimezone(UTC).replace(microsecond=0)


def is_stale(latest_pulled_at: datetime | None, now: datetime, *, max_age_hours: int) -> bool:
    """True when there is no data, or the latest is older than the allowed age."""
    if latest_pulled_at is None:
        return True
    return now - latest_pulled_at > timedelta(hours=max_age_hours)


def write_success(
    repository: WorkerRepository,
    result: ForecastResult,
    *,
    pull_type: str,
    pulled_at: datetime,
    berthing_request_id: int | None = None,
) -> int:
    """One SUCCESS run and its points; returns the run id."""
    run_id = repository.insert(
        FORECAST_RUNS.name,
        {
            **result.run_fields(),
            "pull_type": pull_type,
            "data_stale": 0,
            "berthing_request_id": berthing_request_id,
            "status": "SUCCESS",
            "pulled_at": utc_seconds(pulled_at),
        },
    )
    rows = [{"forecast_run_id": run_id, **row} for row in result.point_rows()]
    repository.insert_many("environment_forecast_points", rows)
    return run_id


def write_failed(
    repository: WorkerRepository,
    *,
    sources: list[str],
    units: RunUnits,
    pull_type: str,
    pulled_at: datetime,
    data_stale: bool,
    berthing_request_id: int | None = None,
) -> int:
    """One FAILED run, without points (CT-15: "a failed pull inserts a FAILED run").

    No provider supplied data, so `provider_rank` and the horizon are NULL; `source` lists the
    providers tried; the NOT NULL unit columns hold the first provider's documented defaults.
    """
    return repository.insert(
        FORECAST_RUNS.name,
        {
            "source": ",".join(sources),
            "pull_type": pull_type,
            "provider_rank": None,
            "data_stale": int(data_stale),
            "berthing_request_id": berthing_request_id,
            "status": "FAILED",
            "pulled_at": utc_seconds(pulled_at),
            "horizon_start": None,
            "horizon_end": None,
            "wind_speed_unit": units.wind_speed_unit.value,
            "current_speed_unit": units.current_speed_unit.value,
            "visibility_unit": units.visibility_unit.value,
        },
    )


def stored_run(row: sa.RowMapping) -> StoredRun:
    return StoredRun(
        id=int(row["id"]),
        source=row["source"],
        provider_rank=row["provider_rank"],
        pull_type=row["pull_type"],
        berthing_request_id=row["berthing_request_id"],
        pulled_at=_aware(row["pulled_at"]),
        horizon_start=_aware(row["horizon_start"]),
        horizon_end=_aware(row["horizon_end"]),
    )


def _aware[T: datetime | None](value: T) -> T:
    if value is None or value.utcoffset() is not None:
        return value
    return value.replace(tzinfo=UTC)


def latest_scheduled_success(connection: Connection) -> StoredRun | None:
    """The newest successful run of the port-wide (SCHEDULED) series."""
    row = (
        core_of(connection)
        .execute(
            sa.select(FORECAST_RUNS)
            .where(FORECAST_RUNS.c.pull_type == SCHEDULED, FORECAST_RUNS.c.status == "SUCCESS")
            .order_by(FORECAST_RUNS.c.pulled_at.desc(), FORECAST_RUNS.c.id.desc())
            .limit(1)
        )
        .mappings()
        .first()
    )
    return None if row is None else stored_run(row)


def latest_scheduled_attempt(connection: Connection) -> datetime | None:
    """When the latest SCHEDULED pull, successful or not, was made."""
    value = (
        core_of(connection)
        .execute(
            sa.select(sa.func.max(FORECAST_RUNS.c.pulled_at)).where(
                FORECAST_RUNS.c.pull_type == SCHEDULED
            )
        )
        .scalar()
    )
    return None if value is None else _aware(value)


def read_port_position(connection: Connection) -> Location:
    """The forecast location: the `port_profiles` position (architecture §7.2)."""
    row = (
        core_of(connection)
        .execute(
            sa.select(PORT_PROFILES.c.latitude, PORT_PROFILES.c.longitude)
            .order_by(PORT_PROFILES.c.id)
            .limit(1)
        )
        .first()
    )
    if row is None:
        raise ConfigurationError("port_profiles has no row: the forecast location is unknown")
    return Location(Decimal(row.latitude), Decimal(row.longitude))
