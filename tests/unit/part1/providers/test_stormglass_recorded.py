"""Stormglass adapter on the answers recorded for Damietta on 2026-12-07 (AI-020).

Recorded with `tools/providers/record_payloads.py` (key in a header, stripped from the files).
The Open-Meteo answers recorded in the same run check Stormglass's direction convention.
"""

import math
from datetime import UTC, datetime
from decimal import Decimal

from common.units import Unit
from part1.providers import open_meteo, stormglass
from part1.providers.result import ForecastResult, Gap, GapReason
from tests.unit.part1.providers.payloads import load

WEATHER = "stormglass_weather_damietta_2026-12-07.json"
MARINE = "stormglass_marine_damietta_2026-12-07.json"


def _result(offset: Decimal | None = None) -> ForecastResult:
    return stormglass.parse(load(WEATHER), load(MARINE), msl_above_lat_m=offset)


def test_recorded_answers_map_to_the_run_and_point_fields() -> None:
    result = _result()
    assert len(result.points) == 169
    assert result.horizon_start == datetime(2026, 12, 7, 12, 0, tzinfo=UTC)
    assert result.horizon_end == datetime(2026, 12, 14, 12, 0, tzinfo=UTC)
    assert result.wind_speed_unit is Unit.METRES_PER_SECOND
    assert result.visibility_unit is Unit.KILOMETRES
    first = result.points[0]
    assert first.wind_speed == Decimal("10.84")
    assert first.wind_gust == Decimal("17.15")
    assert first.wind_direction_deg == Decimal("289.1")
    assert first.visibility == Decimal("24.13")
    assert first.wave_height == Decimal("2.38")
    assert first.wave_period == Decimal("5.98")
    assert first.current_speed == Decimal("0.47")
    assert first.current_direction_deg == Decimal("270.14")


def test_every_a4_variable_is_supplied_and_only_sea_level_waits_for_the_offset() -> None:
    assert _result().gaps == (Gap("sea_level", GapReason.NO_DATUM_OFFSET, 169),)
    assert _result(Decimal("0.243")).gaps == ()
    assert _result(Decimal("0.243")).points[0].sea_level == Decimal("0.073")  # -0.17 + 0.243


def test_recorded_values_satisfy_the_table_checks() -> None:
    for point in _result(Decimal("0.243")).points:
        for name in ("wind_direction_deg", "wave_direction_deg", "current_direction_deg"):
            value = getattr(point, name)
            assert value is not None and 0 <= value < 360
        for name in ("wind_speed", "wind_gust", "visibility", "wave_height", "current_speed"):
            assert getattr(point, name) >= 0


def test_current_direction_is_coming_from_like_the_turned_open_meteo_heading() -> None:
    """Stormglass documents "coming from"; Open-Meteo "heading towards" (turned round).

    If Stormglass were "towards", the two would differ by about 180 degrees. On the recorded
    hours the circular mean difference is near 0 and the differences are concentrated.
    """
    sg = {p.valid_at: p for p in _result().points}
    om = open_meteo.parse(
        load("openmeteo_forecast_damietta_2026-12-07.json"),
        load("openmeteo_marine_damietta_2026-12-07.json"),
        msl_above_lat_m=None,
    )
    diffs = []
    for p in om.points:
        other = sg.get(p.valid_at)
        if other is None:
            continue
        a, b = other.current_direction_deg, p.current_direction_deg
        if a is not None and b is not None:
            diffs.append(math.radians(float(a - b)))
    assert len(diffs) > 100
    c = sum(math.cos(d) for d in diffs) / len(diffs)
    s = sum(math.sin(d) for d in diffs) / len(diffs)
    assert abs(math.degrees(math.atan2(s, c))) < 20  # mean difference
    assert math.hypot(c, s) > 0.8  # concentration
