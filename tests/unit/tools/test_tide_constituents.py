"""Constituent sets, prediction and LAT for onboarding (AI-021). SYNTHETIC constituents only."""

from datetime import UTC, datetime, timedelta
from decimal import Decimal
from math import radians
from pathlib import Path

import numpy as np
import pytest

from tools.tide.constituents import (
    AMPLITUDE_ROUNDING_M,
    EOT20_CODES,
    PHASE_ROUNDING_DEG,
    Constituent,
    as_datetime64,
    check_self_consistency,
    db_code,
    harmonics,
    lowest_astronomical_tide,
    make_constituent,
    nodal_factors,
    predict,
    pytmd_name,
    read_constituents,
    rounding_bound,
    speed_deg_per_hour,
    write_constituents,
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


def _model(phase_shift: float = 0.0, amplitude_shift: float = 0.0) -> dict[str, complex]:
    """SYNTHETIC unrounded model constants (more decimals than the columns hold)."""
    values = {
        "m2": (0.102734567, 238.7523456),
        "s2": (0.057012345, 249.8297654),
        "k1": (0.024498765, 276.0741234),
        "o1": (0.016187654, 242.8734567),
    }
    return {
        name: complex((a + amplitude_shift) * np.exp(-1j * np.radians(g + phase_shift)))
        for name, (a, g) in values.items()
    }


def _stored(model: dict[str, complex]) -> list[Constituent]:
    return [
        make_constituent(n, abs(hc), float(np.degrees(np.arctan2(-hc.imag, hc.real))))
        for n, hc in model.items()
    ]


def test_s2_has_no_nodal_modulation() -> None:
    f = nodal_factors(["s2"], _hours(T0, 24))
    np.testing.assert_allclose(f, 1.0)


def test_the_rounding_bound_is_half_a_unit_of_each_stored_decimal() -> None:
    s2 = make_constituent("s2", 0.5, 10.0)
    bound = rounding_bound([s2], _hours(T0, 3))
    expected = AMPLITUDE_ROUNDING_M + (0.5 + AMPLITUDE_ROUNDING_M) * radians(PHASE_ROUNDING_DEG)
    np.testing.assert_allclose(bound, expected)
    assert AMPLITUDE_ROUNDING_M == 0.00005 and PHASE_ROUNDING_DEG == 0.0005


def test_a_rounded_set_reproduces_its_model_within_the_bound() -> None:
    model = _model()
    result = check_self_consistency(_stored(model), model, T0, days=30)
    assert result.passed
    assert 0 < result.max_abs_m <= result.max_bound_m
    assert result.days == 30 and result.step_minutes == 10


def test_an_amplitude_off_by_more_than_rounding_fails() -> None:
    result = check_self_consistency(_stored(_model()), _model(amplitude_shift=0.0003), T0, days=2)
    assert not result.passed


def test_a_phase_off_by_more_than_rounding_fails() -> None:
    # 0.5 deg on M2 (0.103 m) moves heights by up to ~0.9 mm, above the ~0.2 mm bound.
    result = check_self_consistency(_stored(_model()), _model(phase_shift=0.5), T0, days=2)
    assert not result.passed


def test_the_check_needs_the_same_constituents_and_an_aware_start() -> None:
    model = _model()
    with pytest.raises(ValueError, match="different constituents"):
        check_self_consistency(_stored(model)[:2], model, T0)
    with pytest.raises(ValueError, match="UTC"):
        check_self_consistency(_stored(model), model, T0.replace(tzinfo=None))


def test_harmonics_round_trip_the_stored_values() -> None:
    hc = harmonics([make_constituent("m2", 0.1027, 238.752)])["m2"]
    assert abs(hc) == pytest.approx(0.1027)
    assert np.degrees(np.arctan2(-hc.imag, hc.real)) % 360 == pytest.approx(238.752)


def test_the_set_file_round_trips(tmp_path: Path) -> None:
    rows = _stored(_model())
    path = tmp_path / "set.csv"
    write_constituents(path, rows)
    assert read_constituents(path) == rows
    assert path.read_text(encoding="utf-8").splitlines()[0] == (
        "constituent_code,amplitude,phase_lag,speed_deg_per_hour"
    )
