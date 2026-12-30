"""Time grid, interpolation, windows, blocked periods and the outcome of a Part 1 run (AI-048)."""

from datetime import UTC, datetime, timedelta
from decimal import Decimal
from types import MappingProxyType

import pytest

from common.config import ConfigurationError
from part1.demand import Period
from part1.run.assessment import (
    BlockedSpan,
    Outcome,
    assess_run,
    berth_reasons,
    environment_steps,
    time_grid,
)
from part1.surge.residual import Sample
from part1.ukc import BerthsAssessment, Check, Reason, StepUkc
from tests.unit.part1.run.builders import (
    BERTH,
    DEEP,
    LIMITS,
    SHALLOW,
    STEP,
    T0,
    UKC,
    WAVE,
    WIND,
    environment,
    inputs,
    limit,
)

HOUR = timedelta(hours=1)


def span(first: int, last: int, type_id: int, *, missing: bool = False) -> BlockedSpan:
    return BlockedSpan(T0 + first * STEP, T0 + last * STEP, type_id, missing)


def window(first: int, last: int) -> Period:
    return Period(T0 + first * STEP, T0 + last * STEP)


# --- Time grid ---


def test_the_grid_starts_at_the_first_mark_after_now_and_ends_inside_the_horizon() -> None:
    now = datetime(2026, 12, 7, 13, 10, tzinfo=UTC)
    grid = time_grid(now, now + 72 * HOUR, STEP)
    assert grid[0] == datetime(2026, 12, 7, 13, 30, tzinfo=UTC)
    assert grid[-1] == datetime(2026, 12, 10, 13, 0, tzinfo=UTC)
    assert len(grid) == 144


def test_a_run_on_a_mark_keeps_both_ends() -> None:
    grid = time_grid(T0, T0 + 72 * HOUR, STEP)
    assert (grid[0], grid[-1], len(grid)) == (T0, T0 + 72 * HOUR, 145)


@pytest.mark.parametrize("step", [timedelta(0), -STEP])
def test_the_step_must_be_positive(step: timedelta) -> None:
    with pytest.raises(ConfigurationError):
        time_grid(T0, T0 + HOUR, step)


# --- Hourly values at the steps (D2) ---


def samples(*values: str | None) -> list[Sample]:
    return [Sample(T0 + i * HOUR, None if v is None else Decimal(v)) for i, v in enumerate(values)]


def wind_at(points: list[Sample], tolerance: timedelta, count: int) -> list[Decimal | None]:
    steps = environment_steps(
        [T0 + i * STEP for i in range(count)],
        {"wind_speed": points},
        tide=samples("0.5", "0.7", "0.9"),
        surge=[None] * count,
        max_gap=tolerance,
    )
    return [s.wind_speed for s in steps]


def test_half_hour_steps_are_interpolated_between_hourly_values() -> None:
    assert wind_at(samples("10", "20", "30"), HOUR, 5) == [10, 15, 20, 25, 30]


def test_a_gap_above_the_tolerance_is_missing_not_bridged() -> None:
    points = samples("10", None, "30")
    assert wind_at(points, HOUR, 5) == [10, None, None, None, 30]
    assert wind_at(points, 2 * HOUR, 5) == [10, 15, 20, 25, 30]


def test_nothing_is_extrapolated_and_an_absent_series_is_missing() -> None:
    steps = environment_steps(
        [T0 + i * STEP for i in range(4)],
        {"wind_speed": samples("10", "20")},
        tide=samples("0.5", "0.7"),
        surge=[Decimal("0.1")] * 4,
        max_gap=HOUR,
    )
    assert [s.wind_speed for s in steps] == [10, 15, 20, None]
    assert [s.tide_m for s in steps] == [Decimal("0.5"), Decimal("0.6"), Decimal("0.7"), None]
    assert {s.surge_m for s in steps} == {Decimal("0.1")}
    assert {s.wave_height for s in steps} == {None}


# --- Windows and blocked periods (D3) ---


def test_calm_conditions_give_one_window_over_the_whole_grid() -> None:
    result = assess_run(inputs(environment(9)))
    assert result.outcome is Outcome.WINDOWS_FOUND
    assert (result.windows, result.blocked) == ((window(0, 8),), ())


def test_a_step_is_unusable_when_it_fails_at_its_start_or_at_its_end() -> None:
    # Over the limit only at mark 4: both steps that touch it are blocked.
    result = assess_run(inputs(environment(9, wind_speed={4: "25.01"})))
    assert result.windows == (window(0, 3), window(5, 8))
    assert result.blocked == (span(3, 5, WIND),)


def test_a_reading_equal_to_the_limit_passes() -> None:
    assert assess_run(inputs(environment(5, wind_speed={2: "25"}))).windows == (window(0, 4),)


@pytest.mark.parametrize(("marks", "found"), [(3, True), (2, False)])
def test_the_minimum_window_is_inclusive(marks: int, found: bool) -> None:
    # Free from mark 0 to mark `marks - 1`, then over the limit to the end.
    windy: dict[int, str | None] = {i: "40" for i in range(marks, 9)}
    result = assess_run(inputs(environment(9, wind_speed=windy)))
    assert result.windows == ((window(0, marks - 1),) if found else ())
    assert result.outcome is (Outcome.WINDOWS_FOUND if found else Outcome.NO_FEASIBLE_WINDOW)


def test_limits_failing_together_give_overlapping_periods_per_type() -> None:
    steps = environment(9, wind_speed={3: "40", 4: "40"}, wave_height={4: "3"})
    result = assess_run(inputs(steps))
    assert result.blocked == (span(2, 5, WIND), span(3, 5, WAVE))


def test_windows_and_blocked_periods_cover_the_grid_when_no_free_stretch_is_too_short() -> None:
    result = assess_run(inputs(environment(13, wind_speed={5: "40"}, wave_height={9: "3"})))
    covered = [(p.start, p.end) for p in result.windows]
    covered = sorted(covered + [(b.start, b.end) for b in result.blocked])
    assert covered[0][0] == T0 and covered[-1][1] == T0 + 12 * STEP
    assert all(a[1] == b[0] for a, b in zip(covered, covered[1:], strict=False))


# --- Channels and berths (D1) ---


def test_every_active_channel_must_pass() -> None:
    steps = environment(5)
    assert assess_run(inputs(steps, channels=(DEEP,))).outcome is Outcome.WINDOWS_FOUND
    both = assess_run(inputs(steps, channels=(DEEP, SHALLOW)))
    assert both.outcome is Outcome.NO_FEASIBLE_WINDOW
    assert both.blocked == (span(0, 4, UKC),)


def test_no_active_channel_is_a_configuration_error() -> None:
    with pytest.raises(ConfigurationError, match="channel"):
        assess_run(inputs(environment(5), channels=()))


def test_transit_and_berth_failing_together_are_one_period() -> None:
    shallow_berth = BERTH.__class__(**{**BERTH.__dict__, "water_depth": Decimal("10")})
    result = assess_run(inputs(environment(5), channels=(SHALLOW,), berths=(shallow_berth,)))
    assert result.blocked == (span(0, 4, UKC),)
    assert result.blocked_steps == {"TRANSIT:LIMIT_EXCEEDED": 4, "BERTH:LIMIT_EXCEEDED": 4}


@pytest.mark.parametrize(("current", "missing"), [("25", False), (None, True)])
def test_the_transit_is_checked_at_both_ends_of_a_step(current: str | None, missing: bool) -> None:
    # Only the transit reads the current: 8 + 25 kn gives a squat of 7.6 m, more than the 6.5 m.
    result = assess_run(inputs(environment(9, current_speed={4: current})))
    assert result.windows == (window(0, 3), window(5, 8))
    assert result.blocked == (span(3, 5, UKC, missing=missing),)


def test_no_berth_for_the_vessel_is_no_feasible_window() -> None:
    result = assess_run(inputs(environment(5), berths=()))
    assert result.outcome is Outcome.NO_FEASIBLE_WINDOW
    assert result.blocked == (span(0, 4, UKC),)


def berths(**per_berth: tuple[Reason | None, ...]) -> BerthsAssessment:
    ids = {name: int(name[1:]) for name in per_berth}
    rows = {
        ids[name]: tuple(
            StepUkc(T0 + i * STEP, Check.BERTH, ids[name], reason, None, None, Decimal(1), 1)
            for i, reason in enumerate(reasons)
        )
        for name, reasons in per_berth.items()
    }
    return BerthsAssessment(tuple(rows), (), MappingProxyType(rows))


def test_the_same_berth_must_pass_at_both_ends_of_a_step() -> None:
    low, gone = Reason.LIMIT_EXCEEDED, Reason.MISSING_VALUE
    assert berth_reasons(berths(b1=(None, low), b2=(low, None)), 1) == [low]
    assert berth_reasons(berths(b1=(None, None), b2=(low, low)), 1) == [None]
    # A berth held back only by a missing reading might have passed; one over a limit could not.
    assert berth_reasons(berths(b1=(None, gone), b2=(low, low)), 1) == [gone]
    assert berth_reasons(berths(b1=(low, gone), b2=(gone, low)), 1) == [low]


# --- Missing readings (D4) ---


def test_only_missing_readings_in_the_way_is_env_data_unavailable() -> None:
    gone: dict[int, str | None] = dict.fromkeys(range(5))
    result = assess_run(inputs(environment(5, surge_m=gone)))
    assert result.outcome is Outcome.ENV_DATA_UNAVAILABLE
    assert result.windows == ()


def test_limits_that_rule_out_every_window_win_over_missing_readings() -> None:
    gone: dict[int, str | None] = dict.fromkeys(range(5))
    windy: dict[int, str | None] = dict.fromkeys(range(5), "40")
    result = assess_run(inputs(environment(5, surge_m=gone, wind_speed=windy)))
    assert result.outcome is Outcome.NO_FEASIBLE_WINDOW
    assert set(result.blocked) == {span(0, 4, WIND), span(0, 4, UKC, missing=True)}


def test_a_stretch_too_short_even_without_the_gap_is_no_feasible_window() -> None:
    windy: dict[int, str | None] = {i: "40" for i in range(2, 9)}
    result = assess_run(inputs(environment(9, wind_speed=windy, surge_m={0: None})))
    assert result.outcome is Outcome.NO_FEASIBLE_WINDOW


def test_a_partial_gap_keeps_the_windows_around_it() -> None:
    result = assess_run(inputs(environment(9, surge_m={4: None})))
    assert result.outcome is Outcome.WINDOWS_FOUND
    assert result.windows == (window(0, 3), window(5, 8))
    assert result.blocked == (span(3, 5, UKC, missing=True),)


# --- Configuration ---


def test_no_min_ukc_limit_is_a_configuration_error() -> None:
    with pytest.raises(ConfigurationError, match="MIN_UKC_M"):
        assess_run(inputs(environment(5), constraints=LIMITS[:2]))


def test_a_limit_that_starts_during_the_horizon_applies_from_then_on() -> None:
    late = limit(WIND, "5", active_from=T0 + 4 * STEP)
    result = assess_run(inputs(environment(9), constraints=(*LIMITS, late)))
    assert result.windows == (window(0, 3),)


def test_a_grid_without_a_single_step_is_refused() -> None:
    with pytest.raises(ValueError, match="two"):
        assess_run(inputs(environment(1)))
