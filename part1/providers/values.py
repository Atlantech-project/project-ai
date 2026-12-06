"""Value handling shared by the adapters (AI-020): numbers, units, directions, datum, HTTP.

Units go only through `common.units` (AI-014): each provider has a table from its unit text to a
PortSync unit name; an unlisted text is an error, never a guess. Converted values are rounded to
the scale of their `environment_forecast_points` column.
"""

import urllib.request
from collections.abc import Callable, Iterable, Mapping
from dataclasses import dataclass
from decimal import ROUND_HALF_EVEN, Decimal
from enum import StrEnum
from typing import Final
from urllib.parse import urlsplit

from common.units import Dimension, Unit, UnitError, convert, dimension_of, parse_unit
from part1.providers.result import ProviderPayloadError

# Decimal places of each `environment_forecast_points` column (docs/ref/db/schema.sql).
COLUMN_SCALE: Final[Mapping[str, int]] = {
    "wind_speed": 2,
    "wind_gust": 2,
    "wind_direction_deg": 1,
    "visibility": 2,
    "wave_height": 2,
    "wave_period": 1,
    "wave_direction_deg": 1,
    "current_speed": 2,
    "sea_level": 3,
    "current_direction_deg": 1,
}

HttpGet = Callable[[str, Mapping[str, str]], bytes]
TIMEOUT_SECONDS: Final = 30


def number(value: object, what: str) -> Decimal | None:
    """A JSON number as `Decimal`; JSON null as `None`; anything else is an error."""
    if value is None:
        return None
    if isinstance(value, bool) or not isinstance(value, int | float | Decimal):
        raise ProviderPayloadError(f"{what}: value {value!r} is not a number")
    result = Decimal(repr(value)) if isinstance(value, float) else Decimal(value)
    if not result.is_finite():
        raise ProviderPayloadError(f"{what}: value {value!r} is not finite")
    return result


def provider_unit(text: object, names: Mapping[str, str], what: str) -> Unit:
    """The PortSync unit for a provider's unit text."""
    name = names.get(text) if isinstance(text, str) else None
    if name is None:
        raise ProviderPayloadError(f"{what}: unknown unit {text!r}")
    return parse_unit(name)


def require_dimension(unit: Unit, dimension: Dimension, what: str) -> Unit:
    if dimension_of(unit) is not dimension:
        raise ProviderPayloadError(f"{what}: unit {unit.value} is not a {dimension.value} unit")
    return unit


def in_unit(value: Decimal | None, source: Unit, target: Unit, column: str) -> Decimal | None:
    """`value` in `target`, rounded to the column's scale when a conversion was needed."""
    if value is None or source is target:
        return value
    try:
        converted = convert(float(value), source, target)
    except UnitError as error:
        raise ProviderPayloadError(f"{column}: {error}") from None
    return _round(Decimal(repr(converted)), column)


def direction_from(value: Decimal | None, *, towards: bool) -> Decimal | None:
    """Degrees true the flow comes from, in [0, 360); `towards` turns a heading round."""
    if value is None:
        return None
    turned = value + 180 if towards else value
    result = turned % 360
    return result + 360 if result < 0 else result


def msl_to_lat(value: Decimal | None, msl_above_lat_m: Decimal | None) -> Decimal | None:
    """Sea level above LAT from sea level above MSL; `None` without an offset (DEC-26)."""
    if value is None or msl_above_lat_m is None:
        return None
    return _round(value + msl_above_lat_m, "sea_level")


def _round(value: Decimal, column: str) -> Decimal:
    places = COLUMN_SCALE[column]
    return value.quantize(Decimal(1).scaleb(-places), rounding=ROUND_HALF_EVEN)


def http_get(url: str, headers: Mapping[str, str]) -> bytes:
    """GET over HTTPS with a timeout. No retry: retries and fallback are A1's (AI-040)."""
    if urlsplit(url).scheme != "https":
        raise ValueError("provider URLs must use https")
    request = urllib.request.Request(url, headers=dict(headers))  # noqa: S310 (https only)
    with urllib.request.urlopen(request, timeout=TIMEOUT_SECONDS) as answer:  # noqa: S310
        body: bytes = answer.read()
    return body


class Kind(StrEnum):
    """How a provider variable becomes a `ForecastPoint` field."""

    WIND = "WIND"  # speed in the run's wind_speed_unit (wind speed and gust share it)
    VISIBILITY = "VISIBILITY"  # distance in the run's visibility_unit
    CURRENT = "CURRENT"  # speed in the run's current_speed_unit
    METRES = "METRES"  # wave height
    SEA_LEVEL = "SEA_LEVEL"  # metres above MSL from the provider, above LAT in the result
    SECONDS = "SECONDS"  # wave period; the unit text must be "s"
    FROM = "FROM"  # degrees true, coming from
    TOWARDS = "TOWARDS"  # degrees true, going towards; turned round


@dataclass(frozen=True)
class Variable:
    name: str  # the provider's variable name
    field: str  # the `ForecastPoint` field
    kind: Kind


@dataclass(frozen=True)
class RunUnits:
    wind_speed_unit: Unit
    current_speed_unit: Unit
    visibility_unit: Unit


_GROUPS: Final = {
    Kind.WIND: ("wind_speed_unit", Dimension.SPEED),
    Kind.CURRENT: ("current_speed_unit", Dimension.SPEED),
    Kind.VISIBILITY: ("visibility_unit", Dimension.DISTANCE),
}


def convert_columns(
    variables: Iterable[Variable],
    raw: Mapping[str, list[Decimal | None]],
    unit_texts: Mapping[str, object],
    unit_names: Mapping[str, str],
    defaults: RunUnits,
    msl_above_lat_m: Decimal | None,
) -> tuple[dict[str, list[Decimal | None]], RunUnits]:
    """Field columns from the provider columns present in `raw`, and the run's unit columns.

    A group's run unit is the unit of its first variable present; with none present, the
    provider's documented default (the column is NOT NULL even when the data is missing).
    """
    present = [v for v in variables if v.name in raw]
    units = {
        v.name: _unit_of(v, unit_texts.get(v.name), unit_names)
        for v in present
        if v.kind is not Kind.SECONDS
    }
    run = {
        attribute: next(
            (units[v.name] for v in present if v.kind is kind), getattr(defaults, attribute)
        )
        for kind, (attribute, _) in _GROUPS.items()
    }
    columns: dict[str, list[Decimal | None]] = {}
    for v in present:
        values = raw[v.name]
        if v.kind is Kind.SECONDS:
            if unit_texts.get(v.name) != "s":
                raise ProviderPayloadError(f"{v.name}: unit {unit_texts.get(v.name)!r} is not s")
            columns[v.field] = list(values)
        elif v.kind in _GROUPS:
            target = run[_GROUPS[v.kind][0]]
            columns[v.field] = [in_unit(x, units[v.name], target, v.field) for x in values]
        elif v.kind is Kind.METRES:
            columns[v.field] = [in_unit(x, units[v.name], Unit.METRES, v.field) for x in values]
        elif v.kind is Kind.SEA_LEVEL:
            metres = [in_unit(x, units[v.name], Unit.METRES, v.field) for x in values]
            columns[v.field] = [msl_to_lat(x, msl_above_lat_m) for x in metres]
        else:
            towards = v.kind is Kind.TOWARDS
            columns[v.field] = [direction_from(x, towards=towards) for x in values]
    return columns, RunUnits(**run)


def _unit_of(variable: Variable, text: object, unit_names: Mapping[str, str]) -> Unit:
    unit = provider_unit(text, unit_names, variable.name)
    if variable.kind in _GROUPS:
        return require_dimension(unit, _GROUPS[variable.kind][1], variable.name)
    if variable.kind in (Kind.METRES, Kind.SEA_LEVEL):
        return require_dimension(unit, Dimension.DISTANCE, variable.name)
    return require_dimension(unit, Dimension.ANGLE, variable.name)
