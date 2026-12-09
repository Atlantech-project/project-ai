"""A3 surge residual (AI-043): Surge(t) = SeaLevel(t) - Tide(t), on one datum (architecture §7.4).

Values are SYNTHETIC test numbers chosen for exact arithmetic.
"""

from datetime import UTC, datetime, timedelta
from decimal import Decimal

import pytest

from common.config import ConfigurationError, PortSettings
from part1.surge.residual import (
    GAP_KEY,
    Sample,
    gap_tolerance,
    surge_series,
    value_at,
)

T0 = datetime(2026, 12, 7, 0, tzinfo=UTC)
HOUR = timedelta(hours=1)
HALF = timedelta(minutes=30)
GAP = timedelta(minutes=60)


def hourly(*values: str | None) -> list[Sample]:
    return [Sample(T0 + i * HOUR, None if v is None else Decimal(v)) for i, v in enumerate(values)]


def test_surge_is_sea_level_minus_tide_at_each_step() -> None:
    sea = hourly("0.900", "1.000", "0.850")
    tide = hourly("0.700", "0.800", "0.900")
    surge = surge_series(sea, "LAT", tide, "LAT", [T0, T0 + HOUR, T0 + 2 * HOUR], GAP)
    assert [p.surge_m for p in surge] == [Decimal("0.200"), Decimal("0.200"), Decimal("-0.050")]
    assert [p.valid_at for p in surge] == [T0, T0 + HOUR, T0 + 2 * HOUR]


def test_a_negative_surge_is_kept() -> None:
    (point,) = surge_series(hourly("0.300"), "LAT", hourly("0.450"), "LAT", [T0], GAP)
    assert point.surge_m == Decimal("-0.150")


def test_half_hour_steps_interpolate_between_adjacent_hourly_values() -> None:
    sea = hourly("1.000", "1.100")
    tide = hourly("0.600", "0.800")
    (point,) = surge_series(sea, "LAT", tide, "LAT", [T0 + HALF], GAP)
    assert point.surge_m == Decimal("0.350")  # 1.050 - 0.700


def test_no_interpolation_across_a_gap_wider_than_the_tolerance() -> None:
    sea = hourly("1.000", None, "1.200")  # one missing hour: a 120-minute gap
    tide = hourly("0.500", "0.500", "0.500")
    steps = [T0, T0 + HALF, T0 + HOUR, T0 + HOUR + HALF, T0 + 2 * HOUR]
    surge = surge_series(sea, "LAT", tide, "LAT", steps, GAP)
    assert [p.surge_m for p in surge] == [Decimal("0.500"), None, None, None, Decimal("0.700")]


def test_a_wider_tolerance_bridges_the_gap() -> None:
    sea = hourly("1.000", None, "1.200")
    tide = hourly("0.500", "0.500", "0.500")
    (point,) = surge_series(sea, "LAT", tide, "LAT", [T0 + HOUR], timedelta(minutes=120))
    assert point.surge_m == Decimal("0.600")


def test_a_zero_tolerance_uses_exact_samples_only() -> None:
    sea, tide = hourly("1.000", "1.100"), hourly("0.600", "0.800")
    steps = [T0, T0 + HALF, T0 + HOUR]
    surge = surge_series(sea, "LAT", tide, "LAT", steps, timedelta(0))
    assert [p.surge_m for p in surge] == [Decimal("0.400"), None, Decimal("0.300")]


def test_a_step_outside_the_samples_is_null() -> None:
    surge = surge_series(hourly("1.0"), "LAT", hourly("0.5"), "LAT", [T0 - HOUR, T0 + HOUR], GAP)
    assert [p.surge_m for p in surge] == [None, None]


def test_a_missing_tide_value_makes_the_surge_null() -> None:
    surge = surge_series(hourly("1.0", "1.0"), "LAT", hourly(None, "0.5"), "LAT", [T0], GAP)
    assert surge[0].surge_m is None


def test_the_surge_is_rounded_to_the_millimetre() -> None:
    sea = hourly("1.001", "1.002")  # 1.0015 at the half hour
    tide = hourly("0.000", "0.000")
    (point,) = surge_series(sea, "LAT", tide, "LAT", [T0 + HALF], GAP)
    assert point.surge_m == Decimal("1.002")  # half-even of 1.0015


def test_a_datum_mismatch_is_a_configuration_error() -> None:
    with pytest.raises(ConfigurationError, match="datum"):
        surge_series(hourly("1.0"), "LAT", hourly("0.5"), "MSL", [T0], GAP)


def test_an_unknown_sea_level_datum_with_values_is_a_configuration_error() -> None:
    with pytest.raises(ConfigurationError, match="datum"):
        surge_series(hourly("1.0"), None, hourly("0.5"), "LAT", [T0], GAP)


def test_no_sea_level_at_all_gives_a_null_surge_without_a_datum() -> None:
    # DEC-26: without Z0 every sea level is NULL; there is nothing to put on a datum.
    (point,) = surge_series(hourly(None), None, hourly("0.5"), "LAT", [T0], GAP)
    assert point.surge_m is None


def test_naive_times_are_refused() -> None:
    with pytest.raises(ValueError, match="timezone-aware"):
        surge_series(hourly("1"), "LAT", hourly("0"), "LAT", [T0.replace(tzinfo=None)], GAP)


def test_value_at_on_an_exact_sample_needs_no_neighbour() -> None:
    assert value_at(hourly("0.123"), T0, timedelta(0)) == Decimal("0.123")


def settings(**values: str) -> PortSettings:
    return PortSettings([(k, v, "INT") for k, v in values.items()])


def test_the_gap_tolerance_comes_from_configuration() -> None:
    assert gap_tolerance(settings(**{GAP_KEY: "60"})) == timedelta(minutes=60)
    assert gap_tolerance(settings(**{GAP_KEY: "0"})) == timedelta(0)


def test_a_missing_or_negative_tolerance_is_a_configuration_error() -> None:
    with pytest.raises(ConfigurationError, match=GAP_KEY):
        gap_tolerance(settings())
    with pytest.raises(ConfigurationError, match=GAP_KEY):
        gap_tolerance(settings(**{GAP_KEY: "-1"}))
