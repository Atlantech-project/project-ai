"""Open-Meteo adapter, the PRIMARY provider (DEC-26): Forecast API plus Marine API (AI-020).

Wind and visibility come from the Forecast API at the port point; waves, current and sea level
from the Marine API at the wave point (DEC-21 uses 31.46, 31.76 and 31.53, 31.76 for Damietta;
the points are the caller's). Both are asked for hourly values in GMT. Units are read from
`hourly_units`, so a request in other units still maps correctly; an unknown unit is an error.

Conventions, from the Open-Meteo documentation (read 2026-12-06):
- wind and wave directions are where they come from; `ocean_current_direction` is where the
  current is heading ("0° = Going north"), so it is turned round;
- `sea_level_height_msl` is metres above global mean sea level, tides included, so it is
  converted to LAT with the caller's MSL-above-LAT offset (DEC-26, DEC-27).

Data licence CC BY 4.0 (credit Open-Meteo.com); the free API is non-commercial only.
"""

from collections.abc import Mapping
from datetime import UTC, datetime
from decimal import Decimal
from typing import Any, Final
from urllib.parse import urlencode

from common.units import Unit
from part1.providers.result import (
    VALUE_FIELDS,
    ForecastResult,
    Location,
    ProviderPayloadError,
    ProviderRank,
    assemble,
    load_payload,
    merge_steps,
)
from part1.providers.values import (
    HttpGet,
    Kind,
    RunUnits,
    Variable,
    convert_columns,
    http_get,
    number,
)

SOURCE: Final = "OPEN_METEO"
RANK: Final = ProviderRank.PRIMARY
FORECAST_URL: Final = "https://api.open-meteo.com/v1/forecast"
MARINE_URL: Final = "https://marine-api.open-meteo.com/v1/marine"
MAX_FORECAST_DAYS: Final = 16  # Forecast API `forecast_days` 0-16
MAX_MARINE_DAYS: Final = 8  # Marine API `forecast_days` 0-8

FORECAST_VARIABLES: Final = (
    Variable("wind_speed_10m", "wind_speed", Kind.WIND),
    Variable("wind_gusts_10m", "wind_gust", Kind.WIND),
    Variable("wind_direction_10m", "wind_direction_deg", Kind.FROM),
    Variable("visibility", "visibility", Kind.VISIBILITY),
)
MARINE_VARIABLES: Final = (
    Variable("wave_height", "wave_height", Kind.METRES),
    Variable("wave_period", "wave_period", Kind.SECONDS),
    Variable("wave_direction", "wave_direction_deg", Kind.FROM),
    Variable("ocean_current_velocity", "current_speed", Kind.CURRENT),
    Variable("ocean_current_direction", "current_direction_deg", Kind.TOWARDS),
    Variable("sea_level_height_msl", "sea_level", Kind.SEA_LEVEL),
)

# Open-Meteo unit texts (`hourly_units`) to PortSync unit names. "mp/h" and imperial lengths
# have no PortSync unit and are rejected.
UNIT_NAMES: Final[Mapping[str, str]] = {
    "km/h": "KM_PER_HOUR",
    "m/s": "METRES_PER_SECOND",
    "kn": "KNOTS",
    "m": "METRES",
    "km": "KILOMETRES",
    "°": "DEGREES",
}
# The API's defaults, used for a unit column whose variables are all missing.
DEFAULT_UNITS: Final = RunUnits(
    wind_speed_unit=Unit.KM_PER_HOUR,
    current_speed_unit=Unit.KM_PER_HOUR,
    visibility_unit=Unit.METRES,
)


def request_urls(weather: Location, marine: Location, forecast_days: int) -> tuple[str, str]:
    """The Forecast and Marine request URLs. The Marine horizon is capped at its API maximum."""
    if not 1 <= forecast_days <= MAX_FORECAST_DAYS:
        raise ValueError(f"forecast_days must be 1 to {MAX_FORECAST_DAYS}, not {forecast_days}")
    marine_days = min(forecast_days, MAX_MARINE_DAYS)
    return (
        _url(FORECAST_URL, weather, FORECAST_VARIABLES, forecast_days),
        _url(MARINE_URL, marine, MARINE_VARIABLES, marine_days),
    )


def _url(base: str, at: Location, variables: tuple[Variable, ...], days: int) -> str:
    query = {
        "latitude": str(at.latitude),
        "longitude": str(at.longitude),
        "hourly": ",".join(v.name for v in variables),
        "timezone": "GMT",
        "forecast_days": str(days),
    }
    return f"{base}?{urlencode(query, safe=',')}"


def fetch(
    weather: Location,
    marine: Location,
    forecast_days: int,
    *,
    msl_above_lat_m: Decimal | None,
    get: HttpGet = http_get,
) -> ForecastResult:
    """Ask both APIs (no key) and map the answers. Errors propagate: fallback is AI-040's."""
    forecast_url, marine_url = request_urls(weather, marine, forecast_days)
    forecast_payload = load_payload(get(forecast_url, {}))
    marine_payload = load_payload(get(marine_url, {}))
    return parse(forecast_payload, marine_payload, msl_above_lat_m=msl_above_lat_m)


def parse(
    forecast: Mapping[str, Any], marine: Mapping[str, Any], *, msl_above_lat_m: Decimal | None
) -> ForecastResult:
    """Map a Forecast and a Marine answer to one result. The inputs are not changed."""
    series = []
    supplied: set[str] = set()
    units: list[RunUnits] = []
    for payload, variables, what in (
        (forecast, FORECAST_VARIABLES, "forecast"),
        (marine, MARINE_VARIABLES, "marine"),
    ):
        times, raw, unit_texts = _read_hourly(payload, variables, what)
        columns, run_units = convert_columns(
            variables, raw, unit_texts, UNIT_NAMES, DEFAULT_UNITS, msl_above_lat_m
        )
        series.append((times, columns))
        supplied.update(columns)
        units.append(run_units)
    return assemble(
        source=SOURCE,
        provider_rank=RANK,
        wind_speed_unit=units[0].wind_speed_unit,
        visibility_unit=units[0].visibility_unit,
        current_speed_unit=units[1].current_speed_unit,
        points=merge_steps(series),
        not_supplied=frozenset(VALUE_FIELDS) - supplied,
        datum_offset_known=msl_above_lat_m is not None,
    )


def _read_hourly(
    payload: Mapping[str, Any], variables: tuple[Variable, ...], what: str
) -> tuple[list[datetime], dict[str, list[Decimal | None]], Mapping[str, object]]:
    if payload.get("utc_offset_seconds") != 0:
        raise ProviderPayloadError(f"{what}: the answer is not in UTC (utc_offset_seconds)")
    hourly = payload.get("hourly")
    if not isinstance(hourly, dict) or not isinstance(hourly.get("time"), list):
        raise ProviderPayloadError(f"{what}: the answer has no hourly times")
    unit_texts = payload.get("hourly_units", {})
    if not isinstance(unit_texts, dict):
        raise ProviderPayloadError(f"{what}: hourly_units is not an object")
    times = [_utc(text, what) for text in hourly["time"]]
    raw: dict[str, list[Decimal | None]] = {}
    for v in variables:
        if v.name not in hourly:
            continue
        values = hourly[v.name]
        if not isinstance(values, list) or len(values) != len(times):
            raise ProviderPayloadError(f"{what}: {v.name} does not have one value per time")
        raw[v.name] = [number(x, v.name) for x in values]
    return times, raw, unit_texts


def _utc(text: object, what: str) -> datetime:
    """`hourly.time` is local ISO time without an offset; with GMT asked, that is UTC."""
    if not isinstance(text, str):
        raise ProviderPayloadError(f"{what}: time {text!r} is not text")
    try:
        value = datetime.fromisoformat(text)
    except ValueError:
        raise ProviderPayloadError(f"{what}: time {text!r} is not ISO 8601") from None
    if value.utcoffset() is not None:
        return value.astimezone(UTC)
    return value.replace(tzinfo=UTC)
