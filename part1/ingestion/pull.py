"""A1 provider fallback (AI-040): PRIMARY first, then SECONDARY (DEC-26).

A provider has failed when its call raises, when its answer does not cover the required window,
or when a value would break the `environment_forecast_points` checks or column sizes. Each
failure is logged as an alert (there is no alerts table): the provider, its rank and an error
code, never the exception text, which can hold a URL or a key. When every provider fails, an
ERROR line says so; keeping the earlier data and marking it stale is the caller's.
"""

import logging
import urllib.error
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from decimal import Decimal
from typing import Final

from common.config import ConfigurationError
from common.db.tables import ENVIRONMENT_FORECAST_POINTS
from common.runtime.logs import log_event
from part1.ingestion.providers import Provider, ProviderNotConfigured, Window
from part1.providers.result import COLUMN_FIELDS, ForecastResult, ProviderPayloadError

PROVIDER_FAILED: Final = "forecast_provider_failed"
PULL_FAILED: Final = "forecast_pull_failed"

# chk_efp_values: these may not be negative. chk_efp_direction: directions in [0, 360).
_NON_NEGATIVE: Final = frozenset(
    {"wind_speed", "wind_gust", "visibility", "wave_height", "wave_period", "current_speed"}
)
_DIRECTIONS: Final = frozenset({"wind_direction_deg", "wave_direction_deg"})
_RANK_ORDER: Final = {"PRIMARY": 0, "SECONDARY": 1}


@dataclass(frozen=True)
class ProviderFailure:
    source: str
    rank: str
    code: str


@dataclass(frozen=True)
class PullOutcome:
    result: ForecastResult | None  # None: every provider failed
    failures: tuple[ProviderFailure, ...]


def error_code(error: BaseException) -> str:
    """A short, text-free code for a provider failure."""
    if isinstance(error, urllib.error.HTTPError):
        return f"HTTP_{error.code}"
    if isinstance(error, TimeoutError):  # socket.timeout is TimeoutError
        return "TIMEOUT"
    if isinstance(error, urllib.error.URLError) and isinstance(error.reason, TimeoutError):
        return "TIMEOUT"
    if isinstance(error, OSError):  # URLError and connection errors are OSErrors
        return "NETWORK_ERROR"
    if isinstance(error, ProviderPayloadError):
        return "INVALID_PAYLOAD"
    if isinstance(error, ProviderNotConfigured):
        return "NOT_CONFIGURED"
    return "INTERNAL_ERROR"


def _limit(name: str) -> Decimal:
    """The first value a DECIMAL(p, s) column can't hold: 10^(p - s)."""
    column_type = ENVIRONMENT_FORECAST_POINTS.c[name].type
    precision, scale = column_type.precision, column_type.scale  # type: ignore[attr-defined]
    return Decimal(10) ** (int(precision) - int(scale))


_LIMITS: Final = {name: _limit(name) for name in COLUMN_FIELDS}


def invalid_values(result: ForecastResult) -> list[str]:
    """The fields with a value the table would refuse, in column order."""
    bad: set[str] = set()
    for point in result.points:
        for name in COLUMN_FIELDS:
            value = getattr(point, name)
            if value is None:
                continue
            if abs(value) >= _LIMITS[name]:
                bad.add(name)
            elif name in _NON_NEGATIVE and value < 0:
                bad.add(name)
            elif name in _DIRECTIONS and not 0 <= value < 360:
                bad.add(name)
    return [name for name in COLUMN_FIELDS if name in bad]


def covers(result: ForecastResult, required: Window) -> bool:
    end = result.horizon_end or result.horizon_start
    return result.horizon_start <= required.start and end >= required.end


def pull_with_fallback(
    providers: Sequence[Provider],
    extent: Window,
    required: Window,
    *,
    pull_type: str,
    log_fields: Mapping[str, object] | None = None,
) -> PullOutcome:
    """Ask each provider in rank order for `extent`; the first usable answer wins."""
    if not providers:
        raise ConfigurationError("no weather provider is configured")
    context = {"pull_type": pull_type, **(log_fields or {})}
    failures: list[ProviderFailure] = []
    for provider in sorted(providers, key=lambda p: _RANK_ORDER[p.rank.value]):
        code = _try(provider, extent, required)
        if isinstance(code, ForecastResult):
            return PullOutcome(code, tuple(failures))
        failure = ProviderFailure(provider.source, provider.rank.value, code)
        failures.append(failure)
        log_event(
            logging.WARNING,
            PROVIDER_FAILED,
            {
                **context,
                "alert": True,
                "provider": failure.source,
                "provider_rank": failure.rank,
                "error_code": failure.code,
            },
        )
    log_event(
        logging.ERROR,
        PULL_FAILED,
        {
            **context,
            "alert": True,
            "providers": [f.source for f in failures],
            "error_codes": [f.code for f in failures],
        },
    )
    return PullOutcome(None, tuple(failures))


def _try(provider: Provider, extent: Window, required: Window) -> ForecastResult | str:
    try:
        result = provider.fetch(extent)
    except Exception as error:  # noqa: BLE001 - any provider error means: try the next one
        return error_code(error)
    if not covers(result, required):
        return "INSUFFICIENT_HORIZON"
    if invalid_values(result):
        return "INVALID_VALUES"
    return result
