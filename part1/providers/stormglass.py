"""Stormglass adapter, the SECONDARY provider (DEC-26): weather point API (AI-020).

Two weather point requests, as for Open-Meteo: wind and visibility at the port point; waves,
current and sea level at the wave point. The API key goes in the `Authorization` header, never
in the URL; the caller supplies it (the worker reads `AI_PROVIDER_SECONDARY_KEY`, AI-012).

Each value in `hours[]` is an object keyed by data source; the adapter reads one source (`sg`,
Stormglass's own blend, by default) and a value without that source is a gap.

Units and conventions are not in the answer; they are the documented ones (docs.stormglass.io,
endpoints/weather-point, read 2026-12-06): wind speed, gust and current speed m/s; visibility
km; wave height and sea level m; wave period s; wind, wave and current directions "0° indicates
... coming from north", so no direction is turned round. `seaLevel` is "relative to MSL" and is
converted to LAT with the caller's offset (DEC-26, DEC-27).

Free tier: 10 requests a day, not for commercial use; production needs a paid plan.
"""

from collections.abc import Mapping
from datetime import datetime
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
    utc_from_iso,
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

SOURCE: Final = "STORMGLASS"
RANK: Final = ProviderRank.SECONDARY
WEATHER_POINT_URL: Final = "https://api.stormglass.io/v2/weather/point"
DATA_SOURCE: Final = "sg"

WEATHER_VARIABLES: Final = (
    Variable("windSpeed", "wind_speed", Kind.WIND),
    Variable("gust", "wind_gust", Kind.WIND),
    Variable("windDirection", "wind_direction_deg", Kind.FROM),
    Variable("visibility", "visibility", Kind.VISIBILITY),
)
MARINE_VARIABLES: Final = (
    Variable("waveHeight", "wave_height", Kind.METRES),
    Variable("wavePeriod", "wave_period", Kind.SECONDS),
    Variable("waveDirection", "wave_direction_deg", Kind.FROM),
    Variable("currentSpeed", "current_speed", Kind.CURRENT),
    Variable("currentDirection", "current_direction_deg", Kind.FROM),
    Variable("seaLevel", "sea_level", Kind.SEA_LEVEL),
)
WEATHER_PARAMS: Final = tuple(v.name for v in WEATHER_VARIABLES)
MARINE_PARAMS: Final = tuple(v.name for v in MARINE_VARIABLES)

# The documented unit of each parameter, as a unit text, and those texts as PortSync units.
DOCUMENTED_UNITS: Final[Mapping[str, str]] = {
    "windSpeed": "m/s",
    "gust": "m/s",
    "windDirection": "°",
    "visibility": "km",
    "waveHeight": "m",
    "wavePeriod": "s",
    "waveDirection": "°",
    "currentSpeed": "m/s",
    "currentDirection": "°",
    "seaLevel": "m",
}
UNIT_NAMES: Final[Mapping[str, str]] = {
    "m/s": "METRES_PER_SECOND",
    "km": "KILOMETRES",
    "m": "METRES",
    "°": "DEGREES",
}
DEFAULT_UNITS: Final = RunUnits(
    wind_speed_unit=Unit.METRES_PER_SECOND,
    current_speed_unit=Unit.METRES_PER_SECOND,
    visibility_unit=Unit.KILOMETRES,
)


def request(
    at: Location, params: tuple[str, ...], start: datetime, end: datetime, api_key: str
) -> tuple[str, dict[str, str]]:
    """The URL and headers of one weather point request; the key is only in the header."""
    if not api_key.strip():
        raise ValueError("a Stormglass API key is required")
    for value in (start, end):
        if value.utcoffset() is None:
            raise ValueError("start and end must be timezone-aware UTC")
    if end <= start:
        raise ValueError("end must be after start")
    query = {
        "lat": str(at.latitude),
        "lng": str(at.longitude),
        "params": ",".join(params),
        "start": str(int(start.timestamp())),
        "end": str(int(end.timestamp())),
        "source": DATA_SOURCE,
    }
    return f"{WEATHER_POINT_URL}?{urlencode(query, safe=',')}", {"Authorization": api_key}


def fetch(
    weather: Location,
    marine: Location,
    start: datetime,
    end: datetime,
    *,
    api_key: str,
    msl_above_lat_m: Decimal | None,
    get: HttpGet = http_get,
) -> ForecastResult:
    """Two requests (two of the free tier's ten a day). Errors propagate (AI-040 falls back)."""
    payloads = []
    for at, params in ((weather, WEATHER_PARAMS), (marine, MARINE_PARAMS)):
        url, headers = request(at, params, start, end, api_key)
        payloads.append(load_payload(get(url, headers)))
    return parse(payloads[0], payloads[1], msl_above_lat_m=msl_above_lat_m)


def parse(
    weather: Mapping[str, Any],
    marine: Mapping[str, Any],
    *,
    msl_above_lat_m: Decimal | None,
    data_source: str = DATA_SOURCE,
) -> ForecastResult:
    """Map a weather and a marine answer to one result. The inputs are not changed."""
    series = []
    supplied: set[str] = set()
    units: list[RunUnits] = []
    for payload, variables, what in (
        (weather, WEATHER_VARIABLES, "weather"),
        (marine, MARINE_VARIABLES, "marine"),
    ):
        times, raw = _read_hours(payload, variables, data_source, what)
        columns, run_units = convert_columns(
            variables, raw, DOCUMENTED_UNITS, UNIT_NAMES, DEFAULT_UNITS, msl_above_lat_m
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


def _read_hours(
    payload: Mapping[str, Any], variables: tuple[Variable, ...], data_source: str, what: str
) -> tuple[list[datetime], dict[str, list[Decimal | None]]]:
    hours = payload.get("hours")
    if not isinstance(hours, list) or not all(isinstance(h, dict) for h in hours):
        raise ProviderPayloadError(f"{what}: the answer has no hours list")
    times = [utc_from_iso(hour.get("time"), what) for hour in hours]
    raw: dict[str, list[Decimal | None]] = {}
    for v in variables:
        if not any(v.name in hour for hour in hours):
            continue  # not supplied at all: a NOT_SUPPLIED gap
        raw[v.name] = [_value(hour.get(v.name), data_source, v.name) for hour in hours]
    return times, raw


def _value(by_source: object, data_source: str, name: str) -> Decimal | None:
    if by_source is None:
        return None
    if not isinstance(by_source, dict):
        raise ProviderPayloadError(f"{name}: {by_source!r} is not an object keyed by source")
    return number(by_source.get(data_source), name)
