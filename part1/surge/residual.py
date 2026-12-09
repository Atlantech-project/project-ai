"""A3 surge residual (AI-043; architecture §7.4): Surge(t) = SeaLevel(t) - Tide(t), on one datum.

Surge is a definition, not a prediction, and it is not stored (CT-20; the
`environment_forecast_points` comment, P12-02): it is computed here, per time step, for A4 and A5.
Both series must be on the same datum. The forecast sea level is on the datum Z0 is measured above
(DEC-26: the provider's MSL value plus Z0); the tide is on its set's `datum_reference`. A mismatch
is a configuration error, never a silent shift.

At a time step between two samples, a series is interpolated linearly, but only when the two
samples are at most the gap tolerance apart (DEC-30 TR-21; the value is read from `port_settings`
and its default is Proposed). Otherwise, or when a value is missing, the surge at that step is NULL.
"""

from bisect import bisect_left
from collections.abc import Sequence
from dataclasses import dataclass
from datetime import UTC, datetime, timedelta
from decimal import ROUND_HALF_EVEN, Decimal
from typing import Final

import sqlalchemy as sa

from common.config import ConfigurationError, PortSettings
from common.db.connection import core_of
from common.db.tables import (
    ENVIRONMENT_FORECAST_POINTS,
    TIDE_CONSTITUENT_SETS,
    TIDE_PREDICTION_POINTS,
    TIDE_PREDICTION_RUNS,
)
from common.runtime.runs import Connection
from part1.tide.datum_offset import active_datum_offset

# Proposed CT-18 §4 setting (AI-043): the widest gap between two samples that is interpolated.
GAP_KEY: Final = "part1_max_interpolation_gap_minutes"
_MILLIMETRE: Final = Decimal("0.001")


@dataclass(frozen=True)
class Sample:
    valid_at: datetime
    value: Decimal | None  # metres on the series' datum; None is a gap


@dataclass(frozen=True)
class SurgePoint:
    valid_at: datetime
    surge_m: Decimal | None


def gap_tolerance(settings: PortSettings) -> timedelta:
    minutes = settings.get_int(GAP_KEY)
    if minutes < 0:
        raise ConfigurationError(f"{GAP_KEY} must not be negative, not {minutes}", [GAP_KEY])
    return timedelta(minutes=minutes)


def _aware(value: datetime) -> datetime:
    if value.utcoffset() is None:
        raise ValueError(f"time {value!r} is not timezone-aware")
    return value.astimezone(UTC)


def _known(samples: Sequence[Sample]) -> tuple[list[datetime], list[Decimal]]:
    pairs = sorted((_aware(s.valid_at), s.value) for s in samples if s.value is not None)
    return [t for t, _ in pairs], [v for _, v in pairs]


def value_at(samples: Sequence[Sample], at: datetime, max_gap: timedelta) -> Decimal | None:
    """The series at `at`: a sample there, or linear between neighbours at most `max_gap` apart."""
    times, values = _known(samples)
    return _interpolate(times, values, _aware(at), max_gap)


def _interpolate(
    times: list[datetime], values: list[Decimal], at: datetime, max_gap: timedelta
) -> Decimal | None:
    index = bisect_left(times, at)
    if index < len(times) and times[index] == at:
        return values[index]
    if index == 0 or index == len(times):
        return None  # before the first or after the last sample: no extrapolation
    before, after = times[index - 1], times[index]
    if after - before > max_gap:
        return None
    fraction = Decimal(str((at - before) / (after - before)))
    return values[index - 1] + (values[index] - values[index - 1]) * fraction


def surge_series(
    sea_level: Sequence[Sample],
    sea_level_datum: str | None,
    tide: Sequence[Sample],
    tide_datum: str,
    times: Sequence[datetime],
    max_gap: timedelta,
) -> list[SurgePoint]:
    """Surge at each time step, in metres to the millimetre; NULL where either side is missing.

    `sea_level_datum` is None when there is no Z0: then every sea level must be NULL (DEC-26).
    """
    has_sea_level = any(s.value is not None for s in sea_level)
    if has_sea_level and sea_level_datum != tide_datum:
        raise ConfigurationError(
            f"surge needs one datum: sea level is on {sea_level_datum or 'an unknown datum'}, "
            f"the tide on {tide_datum}"
        )
    sea_times, sea_values = _known(sea_level)
    tide_times, tide_values = _known(tide)
    result = []
    for step in times:
        at = _aware(step)
        sea = _interpolate(sea_times, sea_values, at, max_gap)
        height = _interpolate(tide_times, tide_values, at, max_gap)
        surge = None
        if sea is not None and height is not None:
            surge = (sea - height).quantize(_MILLIMETRE, rounding=ROUND_HALF_EVEN)
        result.append(SurgePoint(at, surge))
    return result


def _utc(value: datetime) -> datetime:
    return value if value.utcoffset() is not None else value.replace(tzinfo=UTC)


def read_sea_level(connection: Connection, forecast_run_id: int) -> list[Sample]:
    points = ENVIRONMENT_FORECAST_POINTS
    rows = core_of(connection).execute(
        sa.select(points.c.valid_at, points.c.sea_level)
        .where(points.c.forecast_run_id == forecast_run_id)
        .order_by(points.c.valid_at)
    )
    return [Sample(_utc(r.valid_at), r.sea_level) for r in rows]


def read_tide(connection: Connection, tide_prediction_run_id: int) -> tuple[str, list[Sample]]:
    """The run's datum (its set's `datum_reference`) and its hourly heights."""
    datum = (
        core_of(connection)
        .execute(
            sa.select(TIDE_CONSTITUENT_SETS.c.datum_reference)
            .join(
                TIDE_PREDICTION_RUNS,
                TIDE_PREDICTION_RUNS.c.constituent_set_id == TIDE_CONSTITUENT_SETS.c.id,
            )
            .where(TIDE_PREDICTION_RUNS.c.id == tide_prediction_run_id)
        )
        .scalar()
    )
    if datum is None:
        raise ConfigurationError(f"tide prediction run {tide_prediction_run_id} does not exist")
    points = TIDE_PREDICTION_POINTS
    rows = core_of(connection).execute(
        sa.select(points.c.valid_at, points.c.height)
        .where(points.c.tide_prediction_run_id == tide_prediction_run_id)
        .order_by(points.c.valid_at)
    )
    return str(datum), [Sample(_utc(r.valid_at), r.height) for r in rows]


def surge_for_runs(
    connection: Connection,
    forecast_run_id: int,
    tide_prediction_run_id: int,
    times: Sequence[datetime],
    settings: PortSettings,
) -> list[SurgePoint]:
    """Surge for a Part 1 run from its forecast run and its tide run (AI-048 calls this)."""
    offset = active_datum_offset(connection)
    tide_datum, heights = read_tide(connection, tide_prediction_run_id)
    return surge_series(
        read_sea_level(connection, forecast_run_id),
        None if offset is None else offset.datum_reference,
        heights,
        tide_datum,
        times,
        gap_tolerance(settings),
    )
