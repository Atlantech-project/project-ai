"""A5 transit and berth UKC per step (AI-045, Proposed formula). Values are SYNTHETIC."""

from dataclasses import replace
from datetime import timedelta
from decimal import Decimal
from typing import Any

import pytest

from common.config import ConfigurationError
from part1.feasibility import Category, Comparator, ConstraintType
from part1.ukc import (
    Check,
    Reason,
    SquatRule,
    assess_berth,
    assess_berths,
    assess_transit,
    blocked_periods,
    candidate_berths,
    min_ukc_type,
)
from tests.unit.part1.ukc.builders import (
    DATUM,
    SCOPE,
    STEP,
    T0,
    TERMINAL,
    THRESHOLDS,
    TYPES,
    UKC,
    berth,
    channel,
    hand_cases,
    min_ukc,
    steady,
    vessel,
    water,
)

TOL = 5e-6


def transit(
    steps: Any = None,
    rows: Any = None,
    v: Any = None,
    ch: Any = None,
    unit: str = "KNOTS",
    types: Any = TYPES,
) -> Any:
    return assess_transit(
        v if v is not None else vessel(),
        ch if ch is not None else channel(),
        steps if steps is not None else steady(),
        types,
        rows if rows is not None else (min_ukc("1.00"),),
        SCOPE,
        tide_datum=DATUM,
        current_speed_unit=unit,
        thresholds=THRESHOLDS,
    )


def at_berth(steps: Any = None, rows: Any = None, v: Any = None, b: Any = None) -> Any:
    return assess_berth(
        v if v is not None else vessel(),
        b if b is not None else berth(),
        steps if steps is not None else steady(),
        TYPES,
        rows if rows is not None else (min_ukc("1.00"),),
        SCOPE,
        tide_datum=DATUM,
    )


# --- Hand-computed cases through the transit check ----------------------------------------------


@pytest.mark.parametrize("case", hand_cases(), ids=lambda c: c["name"])
def test_hand_computed_transit_ukc_is_reproduced(case: dict[str, Any]) -> None:
    (result,) = transit(
        steps=steady(current=case["current_knots"]),
        v=vessel(draft=case["draft"], cb=case["cb"], beam=case["beam"]),
        ch=channel(depth=case["depth"], width=case["width"], speed=case["speed_limit_knots"]),
        rows=(min_ukc("0.30"),),
    )
    expected = case["expected"]
    assert result.check is Check.TRANSIT
    assert result.squat is not None and result.squat.rule is SquatRule(expected["rule"])
    assert result.ukc_m == pytest.approx(expected["ukc"], abs=TOL)
    assert result.feasible


def test_the_required_case_gives_about_2_41_m() -> None:
    (result,) = transit()
    assert result.available_depth_m == Decimal("17.00")
    assert round(result.ukc_m, 2) == 2.41
    assert result.feasible


# --- Boundary at the minimum UKC ----------------------------------------------------------------


def _exact_transit(min_value: str) -> Any:
    # Cb 0.5, V 10, S < 0.10: squat = 0.5 * 100 / 100 = 0.5 exactly; H 25, T 12 -> UKC 12.5
    return transit(
        v=vessel(draft="12.00", cb="0.500", beam="32.00"),
        ch=channel(depth="24.00", width="400.00", speed="10.0"),
        rows=(min_ukc(min_value),),
    )[0]


def test_transit_ukc_equal_to_the_minimum_passes() -> None:
    result = _exact_transit("12.500")
    assert result.ukc_m == 12.5
    assert result.feasible


def test_transit_ukc_one_millimetre_below_the_minimum_blocks() -> None:
    result = _exact_transit("12.501")
    assert result.reason is Reason.LIMIT_EXCEEDED


def test_berth_ukc_equal_to_the_minimum_passes_and_one_millimetre_below_blocks() -> None:
    # 15.00 + 0.70 + 0.30 - 14.00 = 2.00
    assert at_berth(rows=(min_ukc("2.000"),))[0].feasible
    assert at_berth(rows=(min_ukc("2.001"),))[0].reason is Reason.LIMIT_EXCEEDED


# --- Rule 1: missing inputs ---------------------------------------------------------------------


@pytest.mark.parametrize(
    ("v", "ch", "name"),
    [
        (vessel(draft=None), channel(), "arrival_draft"),
        (vessel(cb=None), channel(), "block_coefficient"),
        (vessel(beam=None), channel(), "beam"),
        (vessel(), channel(depth=None), "depth"),
        (vessel(), channel(width=None), "width"),
        (vessel(), channel(speed=None), "speed_limit_knots"),
        (vessel(draft="0"), channel(), "arrival_draft"),
    ],
)
def test_a_missing_static_particular_is_a_configuration_error(v: Any, ch: Any, name: str) -> None:
    with pytest.raises(ConfigurationError, match=name):
        transit(v=v, ch=ch)


def test_a_missing_berth_depth_is_a_configuration_error() -> None:
    with pytest.raises(ConfigurationError, match="water_depth"):
        at_berth(b=berth(depth=None))


def test_no_min_ukc_row_at_a_step_is_a_configuration_error() -> None:
    rows = (min_ukc("1.00", active_to=T0 + STEP),)  # stops before the second step
    with pytest.raises(ConfigurationError, match="no MIN_UKC_M row applies"):
        transit(steps=steady(2), rows=rows)


def test_no_min_ukc_type_is_a_configuration_error() -> None:
    with pytest.raises(ConfigurationError, match="no MIN_UKC_M constraint type"):
        transit(types=(TYPES[0],))


def test_a_min_ukc_type_that_is_not_a_length_is_a_configuration_error() -> None:
    wrong = ConstraintType(3, "MIN_UKC_M", Category.UKC, "KNOTS", Comparator.MIN_REQUIRED)
    with pytest.raises(ConfigurationError, match="not a length"):
        min_ukc_type((wrong,))


def test_an_unknown_min_ukc_unit_is_a_configuration_error() -> None:
    wrong = ConstraintType(3, "MIN_UKC_M", Category.UKC, "FATHOMS", Comparator.MIN_REQUIRED)
    with pytest.raises(ConfigurationError, match="MIN_UKC_M"):
        min_ukc_type((wrong,))


def test_a_min_ukc_in_another_length_unit_is_converted_to_metres() -> None:
    nautical = ConstraintType(
        3, "MIN_UKC_M", Category.UKC, "NAUTICAL_MILES", Comparator.MIN_REQUIRED
    )
    one_metre = str(1 / 1852)
    (result,) = at_berth(rows=(min_ukc(one_metre),), b=berth())  # METRES type: 0.00054 m
    assert result.min_ukc_m == Decimal(one_metre)
    (converted,) = assess_berth(
        vessel(), berth(), steady(), (nautical,), (min_ukc(one_metre),), SCOPE, tide_datum=DATUM
    )
    assert float(converted.min_ukc_m) == pytest.approx(1.0)
    assert converted.feasible  # UKC 2.00 m >= 1 m


def test_a_channel_on_another_datum_is_a_configuration_error() -> None:
    with pytest.raises(ConfigurationError, match="same datum"):
        transit(ch=channel(datum="MSL"))


def test_a_berth_on_another_datum_is_a_configuration_error() -> None:
    with pytest.raises(ConfigurationError, match="same datum"):
        at_berth(b=berth(datum="MSL"))


@pytest.mark.parametrize(
    "levels",
    [(None, "0.30", "0.00"), ("0.70", None, "0.00"), ("0.70", "0.30", None)],
    ids=["tide", "surge", "current"],
)
def test_a_missing_reading_blocks_only_that_step(levels: Any) -> None:
    results = transit(steps=water(("0.70", "0.30", "0.00"), levels, ("0.70", "0.30", "0.00")))
    assert [r.reason for r in results] == [None, Reason.MISSING_VALUE, None]
    assert results[1].ukc_m is None


def test_the_berth_check_does_not_need_a_current_reading() -> None:
    assert at_berth(steps=water(("0.70", "0.30", None)))[0].feasible


# --- Rule 2 through the transit check -----------------------------------------------------------


def test_too_little_water_under_the_keel_for_the_model_blocks_the_step() -> None:
    (result,) = transit(ch=channel(depth="14.39"))  # H 15.39, H/T 1.099
    assert result.reason is Reason.OUTSIDE_SQUAT_RANGE
    assert result.ukc_m is None
    assert result.available_depth_m == Decimal("15.39")


def test_too_much_blockage_for_the_model_blocks_the_step() -> None:
    (result,) = transit(v=vessel(beam="60.00"), ch=channel(depth="15.00", width="150.00"))
    assert result.reason is Reason.OUTSIDE_SQUAT_RANGE


# --- Speed through water ------------------------------------------------------------------------


def test_every_current_counts_as_a_head_current() -> None:
    still = transit(ch=channel(speed="6.0"))[0]
    with_current = transit(ch=channel(speed="6.0"), steps=steady(current="2.00"))[0]
    assert with_current.squat.speed_knots == Decimal("8.00")
    assert with_current.ukc_m < still.ukc_m


def test_a_current_in_metres_per_second_is_converted_to_knots() -> None:
    two_knots = str(2 * 1852 / 3600)
    (result,) = transit(
        ch=channel(speed="6.0"), steps=steady(current=two_knots), unit="METRES_PER_SECOND"
    )
    assert float(result.squat.speed_knots) == pytest.approx(8.0, abs=1e-9)


def test_an_unknown_current_unit_is_a_configuration_error() -> None:
    with pytest.raises(ConfigurationError, match="current_speed_unit"):
        transit(unit="FURLONGS")


# --- Tide and surge -----------------------------------------------------------------------------


def test_a_negative_surge_lowers_the_available_depth() -> None:
    high, low = transit(steps=water(("0.70", "0.30", "0.00"), ("0.70", "-0.35", "0.00")))
    assert low.available_depth_m == Decimal("16.35")
    assert low.ukc_m < high.ukc_m


def test_the_tide_changes_the_result_step_by_step() -> None:
    results = at_berth(
        steps=water(("1.20", "0.00", None), ("0.10", "0.00", None), ("0.90", "0.00", None)),
        rows=(min_ukc("1.50"),),
    )
    assert [r.reason for r in results] == [None, Reason.LIMIT_EXCEEDED, None]


# --- MIN_UKC_M read as A4 does ------------------------------------------------------------------


def test_the_strictest_min_ukc_row_blocks_when_it_is_above_the_ukc() -> None:
    (result,) = transit(rows=(min_ukc("0.50"), min_ukc("2.50")))
    assert result.min_ukc_m == Decimal("2.50")
    assert result.reason is Reason.LIMIT_EXCEEDED


def test_a_row_for_another_berth_applies_to_the_transit_conservatively() -> None:
    (result,) = transit(rows=(min_ukc("0.50"), min_ukc("3.00", berth_id=99)))
    assert result.min_ukc_m == Decimal("3.00")


def test_a_berth_scoped_row_applies_only_to_its_berth() -> None:
    rows = (min_ukc("0.50"), min_ukc("3.00", berth_id=12))
    assert at_berth(b=berth(berth_id=11), rows=rows)[0].min_ukc_m == Decimal("0.50")
    assert at_berth(b=berth(berth_id=12), rows=rows)[0].min_ukc_m == Decimal("3.00")


def test_a_row_becomes_active_mid_horizon() -> None:
    rows = (min_ukc("0.50"), min_ukc("2.50", active_from=T0 + STEP))
    first, second = at_berth(steps=steady(2), rows=rows)
    assert (first.min_ukc_m, second.min_ukc_m) == (Decimal("0.50"), Decimal("2.50"))
    assert first.feasible and second.reason is Reason.LIMIT_EXCEEDED


# --- Part 1 berths ------------------------------------------------------------------------------


def test_candidates_are_active_allowed_for_the_terminal_and_take_the_loa() -> None:
    berths = (
        berth(11),
        berth(12, status="MAINTENANCE"),
        berth(13, terminals=frozenset({TERMINAL + 1})),
        berth(14, max_loa="250.00"),
        berth(15, max_loa="300.00"),  # LOA equal fits
    )
    assert [b.id for b in candidate_berths(vessel(), berths, TERMINAL)] == [11, 15]


def test_a_missing_loa_is_a_configuration_error() -> None:
    with pytest.raises(ConfigurationError, match="loa"):
        candidate_berths(vessel(loa=None), (berth(),), TERMINAL)


def _berths(berths: Any, steps: Any, rows: Any = None) -> Any:
    return assess_berths(
        vessel(),
        berths,
        steps,
        TYPES,
        rows if rows is not None else (min_ukc("1.00"),),
        SCOPE,
        tide_datum=DATUM,
    )


def test_a_step_passes_when_one_candidate_berth_passes() -> None:
    shallow, deep = berth(11, depth="14.50"), berth(12, depth="16.00")
    result = _berths((shallow, deep), steady())  # UKC 1.50 / 3.00 against 1.00 ... both pass
    assert result.steps[0].passing_berth_ids == (11, 12)
    low = _berths((shallow, deep), water(("0.00", "0.00", None)))  # 0.50 / 2.00
    assert low.steps[0].passing_berth_ids == (12,)
    assert low.steps[0].feasible
    assert low.per_berth[11][0].reason is Reason.LIMIT_EXCEEDED


def test_a_step_is_blocked_when_no_candidate_berth_passes() -> None:
    result = _berths((berth(11, depth="14.50"),), water(("0.00", "0.00", None)))
    assert result.steps[0].reason is Reason.LIMIT_EXCEEDED
    assert result.steps[0].passing_berth_ids == ()


def test_no_candidate_berth_blocks_every_step() -> None:
    result = _berths((berth(11, status="INACTIVE"),), steady(2))
    assert result.candidate_berth_ids == ()
    assert [s.reason for s in result.steps] == [Reason.NO_CANDIDATE_BERTH] * 2


def test_a_missing_reading_blocks_the_berth_step_as_missing() -> None:
    result = _berths((berth(11),), water((None, "0.30", None)))
    assert result.steps[0].reason is Reason.MISSING_VALUE


# --- Blocked periods ----------------------------------------------------------------------------


def test_adjacent_blocked_steps_merge_into_one_period_per_reason() -> None:
    results = transit(
        steps=water(
            ("0.70", "0.30", "0.00"),
            (None, "0.30", "0.00"),
            (None, "0.30", "0.00"),
            ("0.70", "0.30", "0.00"),
        ),
    )
    periods = blocked_periods(results, Check.TRANSIT, UKC, STEP)
    assert len(periods) == 1
    (period,) = periods
    assert (period.start, period.end) == (T0 + STEP, T0 + 3 * STEP)
    assert period.reason is Reason.MISSING_VALUE
    assert (period.constraint_type_id, period.constraint_type_code) == (UKC.id, "MIN_UKC_M")
    assert period.check is Check.TRANSIT


def test_a_change_of_reason_or_a_gap_starts_a_new_period() -> None:
    results = at_berth(
        steps=water(("0.00", "0.00", None), (None, "0.00", None), ("0.00", "0.00", None)),
        rows=(min_ukc("1.50"),),
    )
    periods = blocked_periods(results, Check.BERTH, UKC, STEP)
    assert [p.reason for p in periods] == [
        Reason.LIMIT_EXCEEDED,
        Reason.MISSING_VALUE,
        Reason.LIMIT_EXCEEDED,
    ]
    steps = (replace(results[0]), replace(results[2], valid_at=T0 + 4 * STEP))
    assert len(blocked_periods(steps, Check.BERTH, UKC, STEP)) == 2


def test_part1_berth_steps_give_periods_too() -> None:
    result = _berths((berth(11, status="INACTIVE"),), steady(3))
    (period,) = blocked_periods(result.steps, Check.BERTH, UKC, STEP)
    assert (period.start, period.end) == (T0, T0 + 3 * STEP)
    assert period.reason is Reason.NO_CANDIDATE_BERTH


def test_a_non_positive_step_length_is_refused() -> None:
    with pytest.raises(ValueError, match="positive"):
        blocked_periods((), Check.TRANSIT, UKC, timedelta(0))


def test_steps_must_be_increasing_utc() -> None:
    steps = steady(2)
    with pytest.raises(ValueError, match="strictly increasing"):
        transit(steps=(steps[1], steps[0]))
