"""Stormglass adapter (AI-020) on SYNTHETIC payloads built from its documentation.

No Stormglass API key was available on 2026-12-06, so these fixtures are hand-made
(`SYNTHETIC_` in the name and a `_synthetic` note inside). The criterion "recorded payloads
used as test fixtures" stays open for Stormglass until a payload is recorded.
"""

from collections.abc import Mapping
from datetime import UTC, datetime, timedelta, timezone
from decimal import Decimal
from typing import Any
from urllib.parse import parse_qs, urlsplit

import pytest

from common.units import Unit
from part1.providers import stormglass
from part1.providers.result import Gap, GapReason, Location, ProviderPayloadError, ProviderRank
from tests.unit.part1.providers.payloads import FIXTURES, load

WEATHER = "SYNTHETIC_stormglass_weather_damietta.json"
MARINE = "SYNTHETIC_stormglass_marine_damietta.json"
PORT = Location(latitude=Decimal("31.46"), longitude=Decimal("31.76"))
WAVE_POINT = Location(latitude=Decimal("31.53"), longitude=Decimal("31.76"))
START = datetime(2026, 12, 6, 0, 0, tzinfo=UTC)
END = datetime(2026, 12, 6, 5, 0, tzinfo=UTC)
KEY = "test-key-not-real"


def _payloads() -> tuple[dict[str, Any], dict[str, Any]]:
    return load(WEATHER), load(MARINE)


def test_the_fixtures_are_labelled_synthetic() -> None:
    for name in (WEATHER, MARINE):
        assert name.startswith("SYNTHETIC_")
        assert str(load(name)["_synthetic"]).startswith("SYNTHETIC:")


def test_synthetic_payloads_map_to_the_run_and_point_fields() -> None:
    result = stormglass.parse(*_payloads(), msl_above_lat_m=None)
    assert result.source == "STORMGLASS"
    assert result.provider_rank is ProviderRank.SECONDARY
    assert result.wind_speed_unit is Unit.METRES_PER_SECOND
    assert result.current_speed_unit is Unit.METRES_PER_SECOND
    assert result.visibility_unit is Unit.KILOMETRES
    assert result.horizon_start == START
    assert result.horizon_end == END
    first = result.points[0]
    assert first.wind_speed == Decimal("2.0")  # the "sg" value, not the "noaa" one
    assert first.wind_gust == Decimal("4.0")
    assert first.wind_direction_deg == Decimal("350.0")
    assert first.visibility == Decimal("24.0")
    assert first.wave_height == Decimal("0.8")
    assert first.wave_period == Decimal("5.5")
    assert first.wave_direction_deg == Decimal("310.0")
    assert first.current_speed == Decimal("0.2")
    # Documented as "0° indicates current coming from north": already a "from" direction.
    assert first.current_direction_deg == Decimal("90.0")
    assert first.sea_level is None


def test_sea_level_is_converted_from_msl_with_the_offset() -> None:
    result = stormglass.parse(*_payloads(), msl_above_lat_m=Decimal("0.5"))
    assert result.points[0].sea_level == Decimal("0.10")  # -0.40 m above MSL + 0.5 m
    assert result.gaps == (Gap("visibility", GapReason.MISSING_VALUES, 1),)


def test_a_value_missing_in_one_hour_is_null() -> None:
    result = stormglass.parse(*_payloads(), msl_above_lat_m=None)
    assert result.points[2].visibility is None
    assert result.gaps == (
        Gap("visibility", GapReason.MISSING_VALUES, 1),
        Gap("sea_level", GapReason.NO_DATUM_OFFSET, 6),
    )


def test_a_parameter_absent_from_every_hour_is_not_supplied() -> None:
    weather, marine = _payloads()
    for hour in weather["hours"]:
        hour.pop("gust")
    result = stormglass.parse(weather, marine, msl_above_lat_m=Decimal("0.5"))
    assert all(point.wind_gust is None for point in result.points)
    assert Gap("wind_gust", GapReason.NOT_SUPPLIED, 6) in result.gaps


def test_a_value_without_the_chosen_source_is_null() -> None:
    weather, marine = _payloads()
    weather["hours"][0]["windSpeed"] = {"noaa": Decimal("3.1")}
    result = stormglass.parse(weather, marine, msl_above_lat_m=Decimal("0.5"))
    assert result.points[0].wind_speed is None


def test_another_source_can_be_chosen() -> None:
    result = stormglass.parse(*_payloads(), msl_above_lat_m=None, data_source="noaa")
    assert result.points[0].wind_speed == Decimal("9.99")
    assert result.points[0].wind_gust is None


def test_directions_are_normalised_into_0_to_360() -> None:
    weather, marine = _payloads()
    weather["hours"][0]["windDirection"] = {"sg": Decimal("360")}
    result = stormglass.parse(weather, marine, msl_above_lat_m=None)
    assert result.points[0].wind_direction_deg == Decimal("0")


def test_a_time_without_an_offset_is_rejected() -> None:
    weather, marine = _payloads()
    weather["hours"][0]["time"] = "2026-12-06T00:00:00"
    with pytest.raises(ProviderPayloadError, match="time"):
        stormglass.parse(weather, marine, msl_above_lat_m=None)


def test_a_time_in_another_offset_is_read_as_utc() -> None:
    weather, marine = _payloads()
    local = (START + timedelta(hours=1)).astimezone(timezone(timedelta(hours=2)))
    weather["hours"][1]["time"] = local.isoformat()
    result = stormglass.parse(weather, marine, msl_above_lat_m=None)
    assert result.points[1].valid_at == START + timedelta(hours=1)
    assert result.points[1].valid_at.tzinfo is UTC


def test_a_repeated_hour_is_rejected() -> None:
    weather, marine = _payloads()
    weather["hours"][1]["time"] = weather["hours"][0]["time"]
    with pytest.raises(ProviderPayloadError, match="repeated"):
        stormglass.parse(weather, marine, msl_above_lat_m=None)


def test_a_payload_without_hours_is_rejected() -> None:
    weather, marine = _payloads()
    del weather["hours"]
    with pytest.raises(ProviderPayloadError, match="hours"):
        stormglass.parse(weather, marine, msl_above_lat_m=None)


def test_requests_send_the_key_in_the_header_only() -> None:
    url, headers = stormglass.request(WAVE_POINT, stormglass.MARINE_PARAMS, START, END, KEY)
    parts = urlsplit(url)
    query = parse_qs(parts.query)
    assert f"{parts.scheme}://{parts.netloc}{parts.path}" == stormglass.WEATHER_POINT_URL
    assert headers == {"Authorization": KEY}
    assert KEY not in url
    assert query["lat"] == ["31.53"] and query["lng"] == ["31.76"]
    assert query["params"] == [",".join(stormglass.MARINE_PARAMS)]
    assert query["source"] == ["sg"]
    assert query["start"] == [str(int(START.timestamp()))]
    assert query["end"] == [str(int(END.timestamp()))]


@pytest.mark.parametrize("key", ["", "   "])
def test_a_blank_key_is_rejected(key: str) -> None:
    with pytest.raises(ValueError, match="API key"):
        stormglass.request(PORT, stormglass.WEATHER_PARAMS, START, END, key)


def test_naive_or_reversed_times_are_rejected() -> None:
    with pytest.raises(ValueError, match="UTC"):
        stormglass.request(PORT, stormglass.WEATHER_PARAMS, START.replace(tzinfo=None), END, KEY)
    with pytest.raises(ValueError, match="after"):
        stormglass.request(PORT, stormglass.WEATHER_PARAMS, END, START, KEY)


def test_fetch_requests_both_points_and_parses_the_answers() -> None:
    raw = {"weather": (FIXTURES / WEATHER).read_bytes(), "marine": (FIXTURES / MARINE).read_bytes()}
    calls: list[tuple[str, Mapping[str, str]]] = []

    def get(url: str, headers: Mapping[str, str]) -> bytes:
        calls.append((url, headers))
        return raw["marine"] if "waveHeight" in url else raw["weather"]

    result = stormglass.fetch(
        PORT, WAVE_POINT, START, END, api_key=KEY, msl_above_lat_m=None, get=get
    )
    assert [url for url, _ in calls] == [
        stormglass.request(PORT, stormglass.WEATHER_PARAMS, START, END, KEY)[0],
        stormglass.request(WAVE_POINT, stormglass.MARINE_PARAMS, START, END, KEY)[0],
    ]
    assert all(headers == {"Authorization": KEY} for _, headers in calls)
    assert result == stormglass.parse(*_payloads(), msl_above_lat_m=None)
