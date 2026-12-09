"""The providers A1 pulls from (AI-040), on top of the AI-020 adapters.

A provider answers for a `Window` of UTC time. Open-Meteo (PRIMARY, DEC-26) is asked for whole
days from midnight, enough to reach the window's end; Stormglass (SECONDARY) for the window rounded
out to whole hours. Both use the port position for weather and marine values (architecture §7.2: the
forecast location is the `port_profiles` position). The MSL-above-LAT offset (Z0) is passed in;
without it sea level stays NULL (DEC-26).
"""

from dataclasses import dataclass, field
from datetime import datetime, timedelta
from decimal import Decimal
from typing import Final, Protocol

from part1.providers import open_meteo, stormglass
from part1.providers.result import ForecastResult, Location, ProviderRank
from part1.providers.values import HttpGet, RunUnits, http_get

_HOUR: Final = timedelta(hours=1)


class ProviderNotConfigured(RuntimeError):
    """The provider can't be asked: a required setting, such as its key, is missing."""


@dataclass(frozen=True)
class Window:
    """A span of UTC time, start before end, both timezone-aware."""

    start: datetime
    end: datetime

    def __post_init__(self) -> None:
        for value in (self.start, self.end):
            if value.utcoffset() is None:
                raise ValueError(f"window time {value!r} is not timezone-aware")
        if self.end <= self.start:
            raise ValueError("a window's end must be after its start")


def floor_hour(value: datetime) -> datetime:
    return value.replace(minute=0, second=0, microsecond=0)


def ceil_hour(value: datetime) -> datetime:
    floored = floor_hour(value)
    return floored if floored == value else floored + _HOUR


def forecast_days(window: Window) -> int:
    """Open-Meteo `forecast_days` whose last hourly step is at or after the window's end."""
    midnight = window.start.replace(hour=0, minute=0, second=0, microsecond=0)
    hours = int((ceil_hour(window.end) - midnight) / _HOUR)
    days = hours // 24 + 1
    if days > open_meteo.MAX_FORECAST_DAYS:
        raise ValueError(
            f"the window needs {days} forecast days; Open-Meteo gives at most "
            f"{open_meteo.MAX_FORECAST_DAYS}"
        )
    return days


class Provider(Protocol):
    @property
    def source(self) -> str: ...

    @property
    def rank(self) -> ProviderRank: ...

    @property
    def default_units(self) -> RunUnits: ...

    def fetch(self, window: Window) -> ForecastResult: ...


@dataclass(frozen=True)
class OpenMeteoProvider:
    position: Location
    msl_above_lat_m: Decimal | None
    get: HttpGet = http_get
    source: str = open_meteo.SOURCE
    rank: ProviderRank = open_meteo.RANK
    default_units: RunUnits = open_meteo.DEFAULT_UNITS

    def fetch(self, window: Window) -> ForecastResult:
        return open_meteo.fetch(
            self.position,
            self.position,
            forecast_days(window),
            msl_above_lat_m=self.msl_above_lat_m,
            get=self.get,
        )


@dataclass(frozen=True)
class StormglassProvider:
    position: Location
    api_key: str | None = field(repr=False)
    msl_above_lat_m: Decimal | None
    get: HttpGet = http_get
    source: str = stormglass.SOURCE
    rank: ProviderRank = stormglass.RANK
    default_units: RunUnits = stormglass.DEFAULT_UNITS

    def fetch(self, window: Window) -> ForecastResult:
        if self.api_key is None or not self.api_key.strip():
            raise ProviderNotConfigured("the Stormglass key (AI_PROVIDER_SECONDARY_KEY) is not set")
        return stormglass.fetch(
            self.position,
            self.position,
            floor_hour(window.start),
            ceil_hour(window.end),
            api_key=self.api_key,
            msl_above_lat_m=self.msl_above_lat_m,
            get=self.get,
        )
