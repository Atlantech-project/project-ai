"""Constituent sets, prediction and LAT for onboarding (AI-021). SYNTHETIC constituents only."""

from datetime import UTC, datetime, timedelta
from decimal import Decimal

import numpy as np
import pytest

from tools.tide.constituents import (
    EOT20_CODES,
    Constituent,
    as_datetime64,
    db_code,
    lowest_astronomical_tide,
    make_constituent,
    predict,
    pytmd_name,
    speed_deg_per_hour,
)

T0 = datetime(2026, 1, 1, tzinfo=UTC)


def test_the_eot20_names_map_to_database_codes_and_back() -> None:
    assert len(EOT20_CODES) == 17
    assert db_code("m2") == "M2" and db_code("2n2") == "2N2"
    assert db_code("mf") == "Mf" and db_code("sa") == "Sa" and db_code("ssa") == "Ssa"
    for name in EOT20_CODES:
        assert pytmd_name(db_code(name)) == name
        assert len(db_code(name)) <= 10  # constituent_code varchar(10)


def test_an_unknown_constituent_is_rejected() -> None:
    with pytest.raises(ValueError, match="unknown"):
        db_code("xx9")
    with pytest.raises(ValueError, match="unknown"):
        pytmd_name("XX9")


@pytest.mark.parametrize(
    ("name", "published"),
    # Standard speeds (degrees per mean solar hour), e.g. Pugh and Woodworth (2014) table 4.2.
    [("m2", "28.984104"), ("s2", "30.000000"), ("k1", "15.041069"), ("o1", "13.943036")],
)
def test_speeds_match_the_published_values(name: str, published: str) -> None:
    assert abs(speed_deg_per_hour(name) - Decimal(published)) <= Decimal("0.000002")


def test_a_constituent_is_rounded_to_the_table_scales() -> None:
    c = make_constituent("m2", amplitude_m=0.123456, phase_deg=-10.0006)
    assert c == Constituent("M2", Decimal("0.1235"), Decimal("349.999"), c.speed_deg_per_hour)
    assert c.speed_deg_per_hour == c.speed_deg_per_hour.quantize(Decimal("0.000001"))


def test_a_phase_that_rounds_to_360_is_stored_as_0() -> None:
    assert make_constituent("m2", 0.1, 359.9999).phase_lag_deg == Decimal("0.000")


@pytest.mark.parametrize(
    "values",
    [
        ("M2", Decimal("-0.1"), Decimal("1"), Decimal("1")),
        ("M2", Decimal("0.1"), Decimal("360"), Decimal("1")),
        ("M2", Decimal("0.1"), Decimal("-1"), Decimal("1")),
        ("M2", Decimal("0.1"), Decimal("1"), Decimal("0")),
        ("ABCDEFGHIJK", Decimal("0.1"), Decimal("1"), Decimal("1")),
    ],
)
def test_the_table_checks_are_enforced(values: tuple[str, Decimal, Decimal, Decimal]) -> None:
    with pytest.raises(ValueError):
        Constituent(*values)


def _hours(start: datetime, count: int, step_minutes: int = 60) -> np.ndarray:
    return as_datetime64(start + timedelta(minutes=step_minutes * i) for i in range(count))


def test_a_single_s2_tide_peaks_at_its_amplitude_at_the_phase_lag() -> None:
    # S2 has no nodal modulation and a 12 h period, so heights repeat exactly.
    s2 = make_constituent("s2", amplitude_m=0.5, phase_deg=0.0)
    heights = predict([s2], _hours(T0, 24 * 60, step_minutes=1))
    assert heights.max() == pytest.approx(0.5, abs=1e-6)
    assert heights.min() == pytest.approx(-0.5, abs=1e-6)
    # A 90 degree phase lag delays the peak by a quarter period (3 h).
    lagged = predict([make_constituent("s2", 0.5, 90.0)], _hours(T0, 24 * 60, step_minutes=1))
    first_peak = int(np.argmax(heights[:720]))
    lagged_peak = int(np.argmax(lagged[:720]))
    assert (lagged_peak - first_peak) % 720 == 180


def test_predictions_add_up_over_constituents() -> None:
    times = _hours(T0, 48)
    m2 = make_constituent("m2", 0.3, 40.0)
    k1 = make_constituent("k1", 0.1, 200.0)
    np.testing.assert_allclose(
        predict([m2, k1], times), predict([m2], times) + predict([k1], times), atol=1e-12
    )


def test_predict_rejects_an_empty_set() -> None:
    with pytest.raises(ValueError, match="no constituents"):
        predict([], _hours(T0, 2))


def test_lat_of_a_single_s2_tide_is_minus_its_amplitude() -> None:
    result = lowest_astronomical_tide([make_constituent("s2", 0.5, 0.0)], T0, years=1)
    assert result.lat_m == pytest.approx(-0.5, abs=1e-4)
    assert result.z0_m == Decimal("0.500")
    assert result.period_start == T0
    assert result.step_minutes == 10


def test_lat_includes_the_nodal_cycle() -> None:
    # M2's nodal factor f ranges about 0.963 to 1.037 over 18.61 years: LAT goes below -A.
    m2 = make_constituent("m2", 1.0, 0.0)
    result = lowest_astronomical_tide([m2], T0, years=18.61, step_minutes=30)
    assert -1.04 < result.lat_m < -1.02
    assert result.period_end - result.period_start > timedelta(days=6797)


def test_lat_needs_an_aware_start() -> None:
    with pytest.raises(ValueError, match="UTC"):
        lowest_astronomical_tide([make_constituent("s2", 0.5, 0.0)], T0.replace(tzinfo=None))
