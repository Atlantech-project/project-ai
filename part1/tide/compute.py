"""A2 astronomical tide (AI-042; D7, D10, DEC-27): hourly heights from the active constituent set.

Heights are computed in-house with pyTMD, with exactly the AI-021 prediction convention (FES nodal
corrections, no inferred minor constituents), by reusing `tools.tide.constituents`: Z0 was computed
with that convention, so any other would put the heights off the datum. A height is the prediction
about mean sea level plus Z0, the height of mean sea level above the set's `datum_reference`
(`part1.tide.datum_offset`), rounded to `tide_prediction_points.height` (decimal(5,3)).

A run is one `tide_prediction_runs` row and its hourly points, written together; the worker may only
INSERT (CT-15), so the current predictions are the latest run of the active set. The daily job
covers `tide_horizon_days` from the current hour; `ensure_tide` computes a run for a Part 1 request
whose horizon the latest run does not cover.
"""

from collections.abc import Callable, Iterable, Mapping, Sequence
from dataclasses import dataclass
from datetime import UTC, datetime, timedelta
from decimal import ROUND_HALF_EVEN, Decimal
from typing import Final

import sqlalchemy as sa

from common.config import ConfigurationError, PortSettings, WorkerPart
from common.db.connection import core_of
from common.db.repository import WorkerRepository
from common.db.tables import TIDE_CONSTITUENTS, TIDE_PREDICTION_RUNS
from common.runtime.runs import Connection
from part1.ingestion.providers import ceil_hour, floor_hour
from part1.ingestion.store import utc_seconds
from part1.tide.datum_offset import ActiveSet, active_datum_offset, read_active_set
from tools.tide.constituents import Constituent, as_datetime64, predict

__all__ = ["Constituent"]

HORIZON_KEY: Final = "tide_horizon_days"
DAILY: Final = timedelta(hours=24)
_HEIGHT: Final = Decimal("0.001")  # decimal(5,3)

# The height function, injectable so the error path can be tested.
Heights = Callable[[Sequence[Constituent], Decimal, Sequence[datetime]], list[Decimal]]


@dataclass(frozen=True)
class TideRun:
    id: int
    constituent_set_id: int
    computed_at: datetime
    horizon_start: datetime
    horizon_end: datetime

    def covers(self, start: datetime, end: datetime) -> bool:
        """True when every hourly step from `start` to `end` is in this run."""
        return self.horizon_start <= floor_hour(start) and ceil_hour(end) <= self.horizon_end


def constituents_from_rows(rows: Iterable[Mapping[str, object]]) -> list[Constituent]:
    """`tide_constituents` rows as constituents; a row the table checks refuse is an error."""
    result = []
    for row in rows:
        code = str(row["constituent_code"])
        try:
            result.append(
                Constituent(
                    code,
                    Decimal(str(row["amplitude"])),
                    Decimal(str(row["phase_lag"])),
                    Decimal(str(row["speed_deg_per_hour"])),
                )
            )
        except ValueError as error:
            raise ConfigurationError(f"tide constituent {code}: {error}") from None
    if not result:
        raise ConfigurationError("the active tide constituent set has no constituents")
    return result


def read_constituents(connection: Connection, set_id: int) -> list[Constituent]:
    rows = (
        core_of(connection)
        .execute(
            sa.select(TIDE_CONSTITUENTS)
            .where(TIDE_CONSTITUENTS.c.constituent_set_id == set_id)
            .order_by(TIDE_CONSTITUENTS.c.constituent_code)
        )
        .mappings()
    )
    return constituents_from_rows(dict(row) for row in rows)


def hourly_times(start: datetime, end: datetime) -> list[datetime]:
    """Whole hours from `start` (rounded down) to `end` (rounded up), both included."""
    first, last = floor_hour(start), ceil_hour(end)
    count = int((last - first) / timedelta(hours=1)) + 1
    return [first + timedelta(hours=i) for i in range(count)]


def heights_on_datum(
    constituents: Sequence[Constituent], z0: Decimal, times: Sequence[datetime]
) -> list[Decimal]:
    """Heights above the set's datum: prediction about MSL plus Z0, to the millimetre."""
    about_msl = predict(constituents, as_datetime64(times))
    return [
        (Decimal(repr(float(h))) + z0).quantize(_HEIGHT, rounding=ROUND_HALF_EVEN)
        for h in about_msl
    ]


def latest_run(connection: Connection, set_id: int) -> TideRun | None:
    """The current predictions of a set: its newest run."""
    found = (
        core_of(connection)
        .execute(
            sa.select(TIDE_PREDICTION_RUNS)
            .where(TIDE_PREDICTION_RUNS.c.constituent_set_id == set_id)
            .order_by(TIDE_PREDICTION_RUNS.c.computed_at.desc(), TIDE_PREDICTION_RUNS.c.id.desc())
            .limit(1)
        )
        .mappings()
        .first()
    )
    if found is None:
        return None
    return TideRun(
        int(found["id"]),
        int(found["constituent_set_id"]),
        _utc(found["computed_at"]),
        _utc(found["horizon_start"]),
        _utc(found["horizon_end"]),
    )


def _utc(value: datetime) -> datetime:
    return value if value.utcoffset() is not None else value.replace(tzinfo=UTC)


def require_active_set(connection: Connection) -> ActiveSet:
    active = read_active_set(connection)
    if active is None:
        raise ConfigurationError("there is no active tide constituent set")
    return active


def tide_due(latest: TideRun | None, now: datetime) -> bool:
    """Daily (architecture §7.1): due when the active set has no run computed in the last 24 h."""
    return latest is None or now - latest.computed_at >= DAILY


def compute_run(
    connection: Connection,
    active: ActiveSet,
    start: datetime,
    end: datetime,
    now: datetime,
    heights: Heights = heights_on_datum,
) -> int:
    """Compute and insert one run with its hourly points; returns its id. The caller commits.

    Nothing is written until every height is computed, and the run and its points go in one
    transaction, so an error leaves no partial run.
    """
    offset = active_datum_offset(connection)
    if offset is None:
        raise ConfigurationError(
            f"tide set {active.version_label} has no Z0 (MSL above {active.datum_reference}); "
            "heights on the datum cannot be computed"
        )
    constituents = read_constituents(connection, active.id)
    times = hourly_times(start, end)
    values = heights(constituents, offset.msl_above_datum_m, times)
    if len(values) != len(times):
        raise ValueError("the tide computation returned the wrong number of heights")
    repository = WorkerRepository(connection, WorkerPart.PART1)
    run_id = repository.insert(
        TIDE_PREDICTION_RUNS.name,
        {
            "constituent_set_id": active.id,
            "computed_at": utc_seconds(now),
            "horizon_start": times[0],
            "horizon_end": times[-1],
        },
    )
    repository.insert_many(
        "tide_prediction_points",
        [
            {"tide_prediction_run_id": run_id, "valid_at": t, "height": h}
            for t, h in zip(times, values, strict=True)
        ],
    )
    return run_id


def daily_tide_run(
    connection: Connection,
    settings: PortSettings,
    now: datetime,
    heights: Heights = heights_on_datum,
) -> int | None:
    """The daily job: a run over `tide_horizon_days` from the current hour, if one is due."""
    days = settings.get_int(HORIZON_KEY)
    if days < 1:
        raise ConfigurationError(f"{HORIZON_KEY} must be at least 1, not {days}")
    active = require_active_set(connection)
    if not tide_due(latest_run(connection, active.id), now):
        return None
    start = floor_hour(now)
    return compute_run(connection, active, start, start + timedelta(days=days), now, heights)


def ensure_tide(
    connection: Connection,
    start: datetime,
    end: datetime,
    now: datetime,
    heights: Heights = heights_on_datum,
) -> int:
    """The run a Part 1 request uses: the latest if it covers the request, else a new one.

    `entry_window_proposals.tide_prediction_run_id` names one run, so a new run covers the whole
    request horizon, not only the missing hours. Errors propagate: the Part 1 run fails and retries.
    """
    active = require_active_set(connection)
    latest = latest_run(connection, active.id)
    if latest is not None and latest.covers(start, end):
        return latest.id
    return compute_run(connection, active, start, end, now, heights)
