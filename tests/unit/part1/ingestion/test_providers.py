"""A1 provider builders (AI-040) on the recorded AI-020 answers: no network."""

from collections.abc import Mapping
from datetime import UTC, datetime, timedelta
from decimal import Decimal

import pytest

from common.units import Unit
from part1.ingestion.providers import (
    OpenMeteoProvider,
    ProviderNotConfigured,
    StormglassProvider,
    Window,
    ceil_hour,
    floor_hour,
    forecast_days,
)
from part1.providers.result import Location, ProviderRank
from tests.unit.part1.providers.payloads import FIXTURES

DAMIETTA = Location(Decimal("31.46"), Decimal("31.76"))
NOW = datetime(2026, 12, 7, 13, 10, tzinfo=UTC)


def recorded(files: Mapping[str, str]) -> tuple[list[tuple[str, dict[str, str]]], object]:
    asked: list[tuple[str, dict[str, str]]] = []

    def get(url: str, headers: Mapping[str, str]) -> bytes:
        asked.append((url, dict(headers)))
        name = next(file for prefix, file in files.items() if url.startswith(prefix))
        return (FIXTURES / name).read_bytes()

    return asked, get


def test_hour_rounding() -> None:
    assert floor_hour(NOW) == datetime(2026, 12, 7, 13, tzinfo=UTC)
    assert ceil_hour(NOW) == datetime(2026, 12, 7, 14, tzinfo=UTC)
    assert ceil_hour(floor_hour(NOW)) == floor_hour(NOW)


def test_a_window_needs_aware_times_in_order() -> None:
    with pytest.raises(ValueError, match="timezone-aware"):
        Window(NOW.replace(tzinfo=None), NOW)
    with pytest.raises(ValueError, match="after"):
        Window(NOW, NOW)


@pytest.mark.parametrize(
    ("hours", "days"),
    [(72, 4), (120, 6), (9, 1), (10, 2)],
)
def test_forecast_days_reach_the_window_end_from_midnight(hours: int, days: int) -> None:
    # From 2026-12-07 13:10: the last hourly step of `days` days must be at or after the end.
    assert forecast_days(Window(NOW, NOW + timedelta(hours=hours))) == days


def test_forecast_days_beyond_the_api_maximum_is_an_error() -> None:
    with pytest.raises(ValueError, match="16"):
        forecast_days(Window(NOW, NOW + timedelta(days=17)))


def test_open_meteo_asks_both_apis_at_the_port_position() -> None:
    asked, get = recorded(
        {
            "https://api.open-meteo.com/": "openmeteo_forecast_damietta_2026-12-07.json",
            "https://marine-api.open-meteo.com/": "openmeteo_marine_damietta_2026-12-07.json",
        }
    )
    provider = OpenMeteoProvider(DAMIETTA, Decimal("0.243"), get=get)  # type: ignore[arg-type]
    result = provider.fetch(Window(NOW, NOW + timedelta(hours=72)))
    assert provider.source == "OPEN_METEO" and provider.rank is ProviderRank.PRIMARY
    assert result.provider_rank is ProviderRank.PRIMARY
    assert all("latitude=31.46&longitude=31.76" in url for url, _ in asked)
    assert all("forecast_days=4" in url for url, _ in asked)
    assert all(p.sea_level is not None for p in result.points[:24])  # converted with Z0


def test_open_meteo_without_an_offset_leaves_sea_level_null() -> None:
    _, get = recorded(
        {
            "https://api.open-meteo.com/": "openmeteo_forecast_damietta_2026-12-07.json",
            "https://marine-api.open-meteo.com/": "openmeteo_marine_damietta_2026-12-07.json",
        }
    )
    result = OpenMeteoProvider(DAMIETTA, None, get=get).fetch(  # type: ignore[arg-type]
        Window(NOW, NOW + timedelta(hours=72))
    )
    assert all(p.sea_level is None for p in result.points)


def test_stormglass_sends_the_key_in_a_header_and_the_hour_bounds() -> None:
    asked, get = recorded(
        {"https://api.stormglass.io/": "stormglass_weather_damietta_2026-12-07.json"}
    )
    # The weather answer serves both calls here; only the request shape is under test.
    provider = StormglassProvider(DAMIETTA, "k-123", Decimal("0.243"), get=get)  # type: ignore[arg-type]
    provider.fetch(Window(NOW, NOW + timedelta(hours=72)))
    assert provider.source == "STORMGLASS" and provider.rank is ProviderRank.SECONDARY
    url, headers = asked[0]
    assert headers == {"Authorization": "k-123"} and "k-123" not in url
    start = int(datetime(2026, 12, 7, 13, tzinfo=UTC).timestamp())
    end = int(datetime(2026, 12, 10, 14, tzinfo=UTC).timestamp())
    assert f"start={start}" in url and f"end={end}" in url


@pytest.mark.parametrize("key", [None, "", "   "])
def test_stormglass_without_a_key_is_not_configured(key: str | None) -> None:
    provider = StormglassProvider(DAMIETTA, key, None)
    with pytest.raises(ProviderNotConfigured):
        provider.fetch(Window(NOW, NOW + timedelta(hours=72)))


def test_the_key_never_shows_in_the_provider_repr() -> None:
    assert "k-123" not in repr(StormglassProvider(DAMIETTA, "k-123", None))


def test_the_documented_default_units() -> None:
    assert OpenMeteoProvider(DAMIETTA, None).default_units.wind_speed_unit is Unit.KM_PER_HOUR
    assert StormglassProvider(DAMIETTA, None, None).default_units.wind_speed_unit is (
        Unit.METRES_PER_SECOND
    )
