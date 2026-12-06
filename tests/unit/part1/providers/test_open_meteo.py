"""Open-Meteo adapter on the payloads recorded for Damietta on 2026-12-06 (AI-020)."""

import copy
from collections.abc import Mapping
from datetime import UTC, datetime
from decimal import Decimal
from typing import Any
from urllib.parse import parse_qs, urlsplit

import pytest

from common.units import Unit
from part1.providers import open_meteo
from part1.providers.result import (
    COLUMN_FIELDS,
    Gap,
    GapReason,
    Location,
    ProviderPayloadError,
    ProviderRank,
)
from tests.unit.part1.providers.payloads import FIXTURES, load

FORECAST = "openmeteo_forecast_damietta_2026-12-06.json"
MARINE = "openmeteo_marine_damietta_2026-12-06.json"
PORT = Location(latitude=Decimal("31.46"), longitude=Decimal("31.76"))  # DEC-21
WAVE_POINT = Location(latitude=Decimal("31.53"), longitude=Decimal("31.76"))  # DEC-21


def _payloads() -> tuple[dict[str, Any], dict[str, Any]]:
    return load(FORECAST), load(MARINE)


def test_recorded_payloads_map_to_the_run_and_point_fields() -> None:
    forecast, marine = _payloads()
    result = open_meteo.parse(forecast, marine, msl_above_lat_m=None)

    assert result.source == "OPEN_METEO"
    assert result.provider_rank is ProviderRank.PRIMARY
    assert len(result.points) == 168
    assert result.horizon_start == datetime(2026, 12, 6, 0, 0, tzinfo=UTC)
    assert result.horizon_end == datetime(2026, 12, 12, 23, 0, tzinfo=UTC)
    assert result.wind_speed_unit is Unit.KM_PER_HOUR
    assert result.current_speed_unit is Unit.KM_PER_HOUR
    assert result.visibility_unit is Unit.METRES

    first = result.points[0]
    assert first.valid_at == datetime(2026, 12, 6, 0, 0, tzinfo=UTC)
    assert first.wind_speed == Decimal("7.9")
    assert first.wind_gust == Decimal("19.4")
    assert first.wind_direction_deg == Decimal("240")
    assert first.visibility == Decimal("23680.0")
    assert first.wave_height == Decimal("0.78")
    assert first.wave_period == Decimal("5.7")
    assert first.wave_direction_deg == Decimal("312")
    assert first.current_speed == Decimal("0.7")
    # Open-Meteo gives the direction the current flows towards (90 = towards east): from = 270.
    assert first.current_direction_deg == Decimal("270")
    assert first.sea_level is None


def test_without_an_offset_sea_level_is_null_and_a_gap() -> None:
    result = open_meteo.parse(*_payloads(), msl_above_lat_m=None)
    assert all(point.sea_level is None for point in result.points)
    assert result.gaps == (Gap("sea_level", GapReason.NO_DATUM_OFFSET, 168),)


def test_with_an_offset_sea_level_is_converted_from_msl_to_lat() -> None:
    # Offset value for the test only (SYNTHETIC); the real Z0 comes from AI-021.
    result = open_meteo.parse(*_payloads(), msl_above_lat_m=Decimal("0.500"))
    assert result.points[0].sea_level == Decimal("0.080")  # -0.42 m above MSL + 0.5 m
    assert result.gaps == ()


def test_recorded_values_satisfy_the_table_checks() -> None:
    result = open_meteo.parse(*_payloads(), msl_above_lat_m=Decimal("0.5"))
    for point in result.points:
        for name in ("wind_direction_deg", "wave_direction_deg", "current_direction_deg"):
            value = getattr(point, name)
            assert value is not None and Decimal(0) <= value < Decimal(360)
        for name in ("wind_speed", "wind_gust", "visibility", "wave_height", "current_speed"):
            assert getattr(point, name) >= 0


def test_point_rows_hold_exactly_the_table_columns() -> None:
    result = open_meteo.parse(*_payloads(), msl_above_lat_m=None)
    row = result.point_rows()[0]
    assert tuple(row) == ("valid_at", *COLUMN_FIELDS)
    assert "current_direction_deg" not in row
    assert result.run_fields() == {
        "source": "OPEN_METEO",
        "provider_rank": "PRIMARY",
        "horizon_start": datetime(2026, 12, 6, 0, 0, tzinfo=UTC),
        "horizon_end": datetime(2026, 12, 12, 23, 0, tzinfo=UTC),
        "wind_speed_unit": "KM_PER_HOUR",
        "current_speed_unit": "KM_PER_HOUR",
        "visibility_unit": "METRES",
    }


def test_a_variable_missing_from_the_payload_is_null_and_a_gap() -> None:
    forecast, marine = _payloads()
    del marine["hourly"]["wave_height"]
    del marine["hourly_units"]["wave_height"]
    result = open_meteo.parse(forecast, marine, msl_above_lat_m=Decimal("0.5"))
    assert all(point.wave_height is None for point in result.points)
    assert result.gaps == (Gap("wave_height", GapReason.NOT_SUPPLIED, 168),)


def test_null_values_stay_null_and_are_counted() -> None:
    forecast, marine = _payloads()
    forecast["hourly"]["visibility"][3] = None
    forecast["hourly"]["visibility"][4] = None
    result = open_meteo.parse(forecast, marine, msl_above_lat_m=Decimal("0.5"))
    assert result.points[3].visibility is None
    assert result.gaps == (Gap("visibility", GapReason.MISSING_VALUES, 2),)


def test_a_shorter_marine_horizon_leaves_marine_fields_null() -> None:
    forecast, marine = _payloads()
    for key in marine["hourly"]:
        marine["hourly"][key] = marine["hourly"][key][:144]
    result = open_meteo.parse(forecast, marine, msl_above_lat_m=Decimal("0.5"))
    assert len(result.points) == 168
    assert result.points[150].wave_height is None
    assert result.points[150].wind_speed is not None
    assert Gap("wave_height", GapReason.MISSING_VALUES, 24) in result.gaps


def test_wind_in_knots_is_recorded_as_knots() -> None:
    forecast, marine = _payloads()
    forecast["hourly_units"]["wind_speed_10m"] = "kn"
    forecast["hourly_units"]["wind_gusts_10m"] = "kn"
    result = open_meteo.parse(forecast, marine, msl_above_lat_m=None)
    assert result.wind_speed_unit is Unit.KNOTS
    assert result.points[0].wind_speed == Decimal("7.9")


def test_gusts_in_another_unit_are_converted_to_the_wind_unit() -> None:
    forecast, marine = _payloads()
    forecast["hourly_units"]["wind_gusts_10m"] = "m/s"
    forecast["hourly"]["wind_gusts_10m"][0] = Decimal("10")
    result = open_meteo.parse(forecast, marine, msl_above_lat_m=None)
    assert result.wind_speed_unit is Unit.KM_PER_HOUR
    assert result.points[0].wind_gust == Decimal("36.0")


@pytest.mark.parametrize(
    ("variable", "unit"),
    [("wave_height", "ft"), ("ocean_current_velocity", "mp/h"), ("wave_direction", "rad")],
)
def test_an_unknown_unit_is_rejected(variable: str, unit: str) -> None:
    forecast, marine = _payloads()
    marine["hourly_units"][variable] = unit
    with pytest.raises(ProviderPayloadError, match=variable):
        open_meteo.parse(forecast, marine, msl_above_lat_m=None)


def test_a_wave_period_not_in_seconds_is_rejected() -> None:
    forecast, marine = _payloads()
    marine["hourly_units"]["wave_period"] = "min"
    with pytest.raises(ProviderPayloadError, match="wave_period"):
        open_meteo.parse(forecast, marine, msl_above_lat_m=None)


def test_a_payload_not_in_utc_is_rejected() -> None:
    forecast, marine = _payloads()
    forecast["utc_offset_seconds"] = 7200
    with pytest.raises(ProviderPayloadError, match="UTC"):
        open_meteo.parse(forecast, marine, msl_above_lat_m=None)


def test_a_payload_without_hourly_data_is_rejected() -> None:
    forecast, marine = _payloads()
    del forecast["hourly"]
    with pytest.raises(ProviderPayloadError, match="hourly"):
        open_meteo.parse(forecast, marine, msl_above_lat_m=None)


def test_a_series_of_the_wrong_length_is_rejected() -> None:
    forecast, marine = _payloads()
    forecast["hourly"]["wind_speed_10m"].pop()
    with pytest.raises(ProviderPayloadError, match="wind_speed_10m"):
        open_meteo.parse(forecast, marine, msl_above_lat_m=None)


def test_a_non_numeric_value_is_rejected() -> None:
    forecast, marine = _payloads()
    forecast["hourly"]["wind_speed_10m"][0] = "7.9"
    with pytest.raises(ProviderPayloadError, match="wind_speed_10m"):
        open_meteo.parse(forecast, marine, msl_above_lat_m=None)


@pytest.mark.parametrize(
    ("towards", "expected"),
    [
        (Decimal("0"), Decimal("180")),
        (Decimal("180"), Decimal("0")),
        (Decimal("359.5"), Decimal("179.5")),
    ],
)
def test_current_direction_is_turned_round(towards: Decimal, expected: Decimal) -> None:
    forecast, marine = _payloads()
    marine["hourly"]["ocean_current_direction"][0] = towards
    result = open_meteo.parse(forecast, marine, msl_above_lat_m=None)
    assert result.points[0].current_direction_deg == expected


def test_a_wind_direction_of_360_is_stored_as_0() -> None:
    forecast, marine = _payloads()
    forecast["hourly"]["wind_direction_10m"][0] = Decimal("360")
    result = open_meteo.parse(forecast, marine, msl_above_lat_m=None)
    assert result.points[0].wind_direction_deg == Decimal("0")


def test_request_urls_ask_for_the_mapped_variables_in_utc() -> None:
    forecast_url, marine_url = open_meteo.request_urls(PORT, WAVE_POINT, forecast_days=7)
    forecast = urlsplit(forecast_url)
    marine = urlsplit(marine_url)
    assert f"{forecast.scheme}://{forecast.netloc}{forecast.path}" == open_meteo.FORECAST_URL
    assert f"{marine.scheme}://{marine.netloc}{marine.path}" == open_meteo.MARINE_URL
    fq, mq = parse_qs(forecast.query), parse_qs(marine.query)
    assert fq["latitude"] == ["31.46"] and fq["longitude"] == ["31.76"]
    assert mq["latitude"] == ["31.53"] and mq["longitude"] == ["31.76"]
    assert fq["hourly"] == [",".join(v.name for v in open_meteo.FORECAST_VARIABLES)]
    assert mq["hourly"] == [",".join(v.name for v in open_meteo.MARINE_VARIABLES)]
    assert fq["timezone"] == mq["timezone"] == ["GMT"]
    assert fq["forecast_days"] == mq["forecast_days"] == ["7"]


def test_the_marine_request_is_capped_at_the_marine_horizon() -> None:
    forecast_url, marine_url = open_meteo.request_urls(PORT, WAVE_POINT, forecast_days=16)
    assert parse_qs(urlsplit(forecast_url).query)["forecast_days"] == ["16"]
    assert parse_qs(urlsplit(marine_url).query)["forecast_days"] == ["8"]


@pytest.mark.parametrize("days", [0, 17])
def test_forecast_days_outside_the_api_range_are_rejected(days: int) -> None:
    with pytest.raises(ValueError, match="forecast_days"):
        open_meteo.request_urls(PORT, WAVE_POINT, forecast_days=days)


def test_fetch_calls_both_apis_and_parses_the_answers() -> None:
    forecast, marine = _payloads()
    raw = {
        "forecast": _raw(FORECAST),
        "marine": _raw(MARINE),
    }
    calls: list[tuple[str, Mapping[str, str]]] = []

    def get(url: str, headers: Mapping[str, str]) -> bytes:
        calls.append((url, headers))
        return raw["marine"] if "marine" in url else raw["forecast"]

    result = open_meteo.fetch(PORT, WAVE_POINT, forecast_days=7, msl_above_lat_m=None, get=get)
    assert [url for url, _ in calls] == list(open_meteo.request_urls(PORT, WAVE_POINT, 7))
    assert all(headers == {} for _, headers in calls)
    assert result == open_meteo.parse(forecast, marine, msl_above_lat_m=None)


def _raw(name: str) -> bytes:
    return (FIXTURES / name).read_bytes()


def test_parse_does_not_change_its_input() -> None:
    forecast, marine = _payloads()
    before = copy.deepcopy((forecast, marine))
    open_meteo.parse(forecast, marine, msl_above_lat_m=Decimal("0.5"))
    assert (forecast, marine) == before
