"""The provider-neutral result every weather and marine adapter returns (AI-020).

A result maps one pull to a `forecast_runs` row (source, provider rank, horizon, the three unit
columns) and its `environment_forecast_points` rows. Writing them, the pull type and the status
belong to A1 ingestion (AI-040, AI-041); this module never touches the database.

Rules (DEC-26):
- A variable the provider does not supply, or a step it leaves empty, is `None` (NULL) and listed
  in `gaps`; it is never replaced by a default.
- Directions are degrees true, the direction the wind, waves or current come *from*, in [0, 360).
- Sea level is metres above the tide datum (LAT, DEC-27): the provider's MSL value plus the
  MSL-above-LAT offset. Without an offset it is `None` and a `NO_DATUM_OFFSET` gap.
"""

import json
from collections.abc import Collection, Iterable, Mapping
from dataclasses import dataclass, fields
from datetime import UTC, datetime, timedelta
from decimal import Decimal
from enum import StrEnum
from typing import Any, Final

from common.units import Unit


class ProviderPayloadError(ValueError):
    """The provider's answer cannot be read without guessing."""


class ProviderRank(StrEnum):
    """`forecast_runs.provider_rank` values an adapter sets (`MANUAL` is the Backend's)."""

    PRIMARY = "PRIMARY"
    SECONDARY = "SECONDARY"


class GapReason(StrEnum):
    NOT_SUPPLIED = "NOT_SUPPLIED"  # the payload has no such variable at all
    MISSING_VALUES = "MISSING_VALUES"  # the variable is there but some steps have no value
    NO_DATUM_OFFSET = "NO_DATUM_OFFSET"  # sea level supplied, but no MSL-above-LAT offset


@dataclass(frozen=True)
class Location:
    """A point in decimal degrees (WGS 84). The port's points come from the caller."""

    latitude: Decimal
    longitude: Decimal


@dataclass(frozen=True)
class ForecastPoint:
    """One step: the `environment_forecast_points` value columns, plus the current direction.

    Speeds and visibility are in the run's unit columns; wave height and sea level in metres;
    wave period in seconds; directions in degrees true, "from".
    """

    valid_at: datetime  # UTC, aware
    wind_speed: Decimal | None = None
    wind_gust: Decimal | None = None
    wind_direction_deg: Decimal | None = None
    visibility: Decimal | None = None
    wave_height: Decimal | None = None
    wave_period: Decimal | None = None
    wave_direction_deg: Decimal | None = None
    current_speed: Decimal | None = None
    sea_level: Decimal | None = None
    # Not a column of `environment_forecast_points` (the table has no current direction); kept
    # for consumers that need it and never written by `point_rows` (AI-020 task decision).
    current_direction_deg: Decimal | None = None


VALUE_FIELDS: Final = tuple(f.name for f in fields(ForecastPoint) if f.name != "valid_at")
COLUMN_FIELDS: Final = tuple(f for f in VALUE_FIELDS if f != "current_direction_deg")


@dataclass(frozen=True)
class Gap:
    field: str  # a `ForecastPoint` field
    reason: GapReason
    steps: int  # how many steps have no value


@dataclass(frozen=True)
class ForecastResult:
    source: str  # `forecast_runs.source`
    provider_rank: ProviderRank
    horizon_start: datetime
    horizon_end: datetime | None  # None for a single step (`chk_fr_horizon` needs end > start)
    wind_speed_unit: Unit
    current_speed_unit: Unit
    visibility_unit: Unit
    points: tuple[ForecastPoint, ...]
    gaps: tuple[Gap, ...]

    def run_fields(self) -> dict[str, object]:
        """The `forecast_runs` columns the provider determines."""
        return {
            "source": self.source,
            "provider_rank": self.provider_rank.value,
            "horizon_start": self.horizon_start,
            "horizon_end": self.horizon_end,
            "wind_speed_unit": self.wind_speed_unit.value,
            "current_speed_unit": self.current_speed_unit.value,
            "visibility_unit": self.visibility_unit.value,
        }

    def point_rows(self) -> list[dict[str, object]]:
        """The `environment_forecast_points` columns, one dict per step (no run id)."""
        return [
            {"valid_at": p.valid_at, **{name: getattr(p, name) for name in COLUMN_FIELDS}}
            for p in self.points
        ]


def assemble(
    *,
    source: str,
    provider_rank: ProviderRank,
    wind_speed_unit: Unit,
    current_speed_unit: Unit,
    visibility_unit: Unit,
    points: Iterable[ForecastPoint],
    not_supplied: Collection[str],
    datum_offset_known: bool,
) -> ForecastResult:
    """Sort the steps, set the horizon and list the gaps."""
    ordered = tuple(sorted(points, key=_utc_key))
    if not ordered:
        raise ProviderPayloadError(f"{source}: no forecast steps in the answer")
    start, last = ordered[0].valid_at, ordered[-1].valid_at
    return ForecastResult(
        source=source,
        provider_rank=provider_rank,
        horizon_start=start,
        horizon_end=last if last > start else None,
        wind_speed_unit=wind_speed_unit,
        current_speed_unit=current_speed_unit,
        visibility_unit=visibility_unit,
        points=ordered,
        gaps=_gaps(ordered, not_supplied, datum_offset_known),
    )


def _utc_key(point: ForecastPoint) -> datetime:
    if point.valid_at.utcoffset() != timedelta(0):
        raise ProviderPayloadError(f"step time {point.valid_at!r} is not timezone-aware UTC")
    return point.valid_at


def _gaps(
    points: tuple[ForecastPoint, ...], not_supplied: Collection[str], datum_offset_known: bool
) -> tuple[Gap, ...]:
    gaps: list[Gap] = []
    for name in VALUE_FIELDS:
        empty = sum(getattr(p, name) is None for p in points)
        if name in not_supplied:
            gaps.append(Gap(name, GapReason.NOT_SUPPLIED, empty))
        elif name == "sea_level" and not datum_offset_known:
            gaps.append(Gap(name, GapReason.NO_DATUM_OFFSET, empty))
        elif empty:
            gaps.append(Gap(name, GapReason.MISSING_VALUES, empty))
    return tuple(gaps)


def load_payload(raw: bytes) -> dict[str, Any]:
    """Read a JSON answer with every number as an exact `Decimal` or `int`."""
    try:
        data = json.loads(raw, parse_float=Decimal, parse_constant=_no_constant)
    except ValueError as error:  # JSONDecodeError and UnicodeDecodeError are ValueErrors
        raise ProviderPayloadError(f"the answer is not valid JSON: {error}") from None
    if not isinstance(data, dict):
        raise ProviderPayloadError("the answer is not a JSON object")
    return data


def _no_constant(name: str) -> Any:
    raise ProviderPayloadError(f"the answer holds the non-finite number {name}")


def utc_from_iso(text: object, what: str) -> datetime:
    """An ISO 8601 time with an offset, as aware UTC."""
    if not isinstance(text, str):
        raise ProviderPayloadError(f"{what}: time {text!r} is not text")
    try:
        value = datetime.fromisoformat(text)
    except ValueError:
        raise ProviderPayloadError(f"{what}: time {text!r} is not ISO 8601") from None
    if value.utcoffset() is None:
        raise ProviderPayloadError(f"{what}: time {text!r} has no UTC offset")
    return value.astimezone(UTC)


def merge_steps(
    series: Iterable[tuple[list[datetime], Mapping[str, list[Decimal | None]]]],
) -> list[ForecastPoint]:
    """One point per time found in any payload; each field from the payload that has it."""
    by_time: dict[datetime, dict[str, Decimal | None]] = {}
    for times, columns in series:
        if len(set(times)) != len(times):
            raise ProviderPayloadError("the answer has a repeated step time")
        for index, valid_at in enumerate(times):
            values = by_time.setdefault(valid_at, {})
            for name, column in columns.items():
                values[name] = column[index]
    return [ForecastPoint(valid_at=t, **values) for t, values in by_time.items()]
