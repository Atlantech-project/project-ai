"""Barrass squat rules 2 to 6 (AI-045, Proposed formula). Values are SYNTHETIC."""

from decimal import Decimal
from typing import Any

import pytest

from common.config import ConfigurationError
from part1.ukc import OutsideSquatRange, SquatRule, SquatThresholds, effective_width, squat
from tests.unit.part1.ukc.builders import THRESHOLDS, hand_cases

TOL = 5e-6


def _squat(cb: str, v: str, b: str, t: str, w: str, h: str) -> Any:
    return squat(
        cb=Decimal(cb),
        speed_knots=Decimal(v),
        beam=Decimal(b),
        draft=Decimal(t),
        width=Decimal(w),
        available_depth=Decimal(h),
        thresholds=THRESHOLDS,
    )


@pytest.mark.parametrize("case", hand_cases(), ids=lambda c: c["name"])
def test_hand_computed_cases_are_reproduced(case: dict[str, Any]) -> None:
    h = Decimal(case["depth"]) + Decimal("1.00")  # tide 0.70 + surge 0.30
    v = Decimal(case["speed_limit_knots"]) + Decimal(case["current_knots"])
    result = squat(
        cb=Decimal(case["cb"]),
        speed_knots=v,
        beam=Decimal(case["beam"]),
        draft=Decimal(case["draft"]),
        width=Decimal(case["width"]),
        available_depth=h,
        thresholds=THRESHOLDS,
    )
    expected = case["expected"]
    assert result.rule is SquatRule(expected["rule"])
    assert float(result.effective_width) == pytest.approx(expected["effective_width"], abs=TOL)
    assert float(result.blockage) == pytest.approx(expected["blockage"], abs=TOL)
    assert float(result.depth_draft_ratio) == pytest.approx(expected["depth_draft_ratio"], abs=TOL)
    assert result.squat_m == pytest.approx(expected["squat"], abs=TOL)
    assert (result.warning is not None) is expected["warning"]


def test_the_required_case_matches_the_users_figures() -> None:
    result = _squat("0.8", "8", "48", "14", "300", "17")
    assert effective_width(Decimal("0.8"), Decimal("48"), Decimal("1000")) == Decimal("408.0")
    assert result.effective_width == Decimal("300")
    assert round(float(result.blockage), 3) == 0.132
    assert round(result.squat_m, 2) == 0.59
    assert round(17 - 14 - result.squat_m, 2) == 2.41


# --- Rule 2: outside the model -----------------------------------------------------------------


def test_depth_draft_ratio_below_the_minimum_is_outside_the_model() -> None:
    with pytest.raises(OutsideSquatRange, match="H/T 1.099"):
        _squat("0.8", "8", "48", "14", "300", "15.39")


def test_depth_draft_ratio_exactly_at_the_minimum_is_inside() -> None:
    result = _squat("0.8", "8", "30", "10", "300", "11")  # H/T = 1.1 exactly
    assert result.depth_draft_ratio == Decimal("1.1")


def test_blockage_above_the_maximum_is_outside_the_model() -> None:
    with pytest.raises(OutsideSquatRange, match="blockage S 0.350"):
        _squat("0.8", "8", "60", "14", "150", "16")


def test_blockage_exactly_at_the_maximum_is_inside() -> None:
    result = _squat("0.8", "8", "50", "10", "160", "12.5")
    assert result.blockage == Decimal("0.25")
    assert result.rule is SquatRule.GENERAL


def test_rule_2_comes_before_rule_3() -> None:
    with pytest.raises(OutsideSquatRange):
        _squat("0.9", "8", "48", "14", "300", "15")  # Cb out of range too, but H/T 1.07


# --- Rules 3 to 6 --------------------------------------------------------------------------------


@pytest.mark.parametrize("cb", ["0.45", "0.90"])
def test_cb_outside_the_range_uses_the_confined_form_with_a_warning(cb: str) -> None:
    result = _squat(cb, "10", "32", "12", "400", "25")
    assert result.rule is SquatRule.CB_OUT_OF_RANGE
    assert result.squat_m == pytest.approx(float(Decimal(cb)) * 100 / 50)
    assert result.warning is not None and f"Cb {cb}" in result.warning


@pytest.mark.parametrize("cb", ["0.5", "0.85"])
def test_cb_at_either_bound_is_in_range(cb: str) -> None:
    result = _squat(cb, "10", "32", "12", "400", "25")
    assert result.rule is SquatRule.OPEN_WATER


def test_small_blockage_in_deep_water_uses_open_water_not_confined() -> None:
    """The ordering conflict the user fixed: H/T > 1.4 with S < 0.10 gives /100."""
    result = _squat("0.7", "10", "32", "12", "400", "25")
    assert result.depth_draft_ratio > THRESHOLDS.open_water_depth_draft_ratio
    assert result.blockage < THRESHOLDS.open_water_blockage
    assert result.rule is SquatRule.OPEN_WATER
    assert result.squat_m == pytest.approx(0.7)
    assert result.warning is None


def test_deep_water_with_real_blockage_uses_the_confined_form_with_a_warning() -> None:
    result = _squat("0.75", "6", "40", "10", "250", "15")
    assert result.rule is SquatRule.DEEP_WATER_CONFINED
    assert result.squat_m == pytest.approx(0.54)
    assert result.warning is not None and "H/T 1.500" in result.warning


def test_otherwise_the_general_formula() -> None:
    result = _squat("0.8", "8", "48", "14", "300", "17")
    assert result.rule is SquatRule.GENERAL
    expected = 0.8 * (672 / 5100) ** 0.81 * 8**2.08 / 20
    assert result.squat_m == pytest.approx(expected, rel=1e-12)
    assert result.warning is None


def test_no_speed_means_no_squat() -> None:
    assert _squat("0.8", "0", "48", "14", "300", "17").squat_m == 0.0


def test_squat_grows_with_speed() -> None:
    slow = _squat("0.8", "6", "48", "14", "300", "17").squat_m
    fast = _squat("0.8", "9", "48", "14", "300", "17").squat_m
    assert fast > slow > 0


# --- Thresholds ----------------------------------------------------------------------------------


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("min_depth_draft_ratio", "1.0"),
        ("open_water_depth_draft_ratio", "1.1"),
        ("open_water_blockage", "0.25"),
        ("max_blockage", "1.0"),
        ("cb_min", "0.85"),
        ("cb_max", "1.0"),
    ],
)
def test_thresholds_out_of_order_are_a_configuration_error(field: str, value: str) -> None:
    values = {
        "min_depth_draft_ratio": Decimal("1.1"),
        "open_water_depth_draft_ratio": Decimal("1.4"),
        "open_water_blockage": Decimal("0.10"),
        "max_blockage": Decimal("0.25"),
        "cb_min": Decimal("0.5"),
        "cb_max": Decimal("0.85"),
    }
    values[field] = Decimal(value)
    with pytest.raises(ConfigurationError, match="squat thresholds"):
        SquatThresholds(**values)
