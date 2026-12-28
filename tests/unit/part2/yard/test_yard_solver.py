"""The yard solve and its results (AI-066): hand-worked cases, brute force, random scenarios."""

import itertools
import time
from collections.abc import Sequence
from datetime import timedelta
from decimal import Decimal

import pytest

from common.config import ConfigurationError, PortSettings
from part2.yard import solver
from part2.yard.capacity import free_slots, kept_free
from part2.yard.model import Container, ExpectedCall, Placement, ReasonCode, Yard
from part2.yard.result import YardResult, build_result
from part2.yard.rules import violations
from part2.yard.solver import YardSolution, solve, time_limit
from tests.support.yard import (
    GENERAL,
    REEFER,
    REQUEST,
    T0,
    YardBuilder,
    box,
    check_plan,
    day,
    random_case,
    rehandles,
)

SEEDS = range(40)


def _solve(
    yard: Yard, containers: Sequence[Container], calls: Sequence[ExpectedCall] = ()
) -> YardSolution:
    return solve(yard, containers, calls, request_id=REQUEST, time_limit_seconds=20)


def _result(
    yard: Yard, containers: Sequence[Container], calls: Sequence[ExpectedCall] = ()
) -> YardResult:
    placements = _solve(yard, containers, calls).placements
    assert check_plan(yard, containers, placements, calls) == []
    return build_result(yard, containers, placements, REQUEST)


# Hand-worked cases


def test_later_departures_go_to_the_bottom_so_nothing_is_rehandled() -> None:
    b = YardBuilder()
    result = _result(b.build(), [box(1, 20, day(1)), box(2, 20, day(3)), box(3, 20, day(2))])
    assert {p.entry_id: p.slot_id for p in result.placements} == {
        2: b.slot(1, 1, 1, 1),
        3: b.slot(1, 1, 1, 2),
        1: b.slot(1, 1, 1, 3),
    }
    assert dict(result.rehandles) == {1: 0, 2: 0, 3: 0}
    assert result.confidence == Decimal("1.000")


def test_a_free_stack_beats_a_place_above_an_earlier_departure() -> None:
    b = YardBuilder(rows=2, tiers=2).fill(1, 1, 1, 1, departs=day(1))
    result = _result(b.build(), [box(1, 20, day(5)), box(2, 20, day(5))])
    assert {p.slot_id for p in result.placements} == {b.slot(1, 1, 2, 1), b.slot(1, 1, 2, 2)}


def test_a_rehandle_is_counted_when_only_that_place_is_left() -> None:
    b = YardBuilder(rows=2, tiers=2).fill(1, 1, 1, 1, departs=day(1))
    result = _result(b.build(), [box(n, 20, day(5)) for n in (1, 2, 3)])
    assert len(result.placements) == 3  # placing comes before avoiding a re-handle (Y1)
    assert sorted(result.rehandles.values()) == [0, 0, 1]
    assert result.no_rehandle_count == 2
    assert result.confidence == Decimal("0.667")


def test_equal_departures_are_not_a_rehandle() -> None:
    yard = YardBuilder(tiers=2).fill(1, 1, 1, 1, departs=day(5)).build()
    assert dict(_result(yard, [box(1, 20, day(5))]).rehandles) == {1: 0}


def test_unplaced_containers_lower_the_confidence() -> None:
    result = _result(YardBuilder(tiers=1).build(), [box(1), box(2), box(3)])
    assert result.confidence == Decimal("0.333")
    assert set(result.unplaced.values()) == {ReasonCode.STACK_HEIGHT_REACHED}


def test_forty_foot_columns_dont_overlap() -> None:
    result = _result(YardBuilder(bays=3, tiers=2).build(), [box(n, 40) for n in range(4)])
    assert len(result.placements) == 2


def test_reefers_stop_at_the_number_of_plugs() -> None:
    yard = YardBuilder((REEFER,), rows=2).fill(2, 1, 1, 1, reefer=True, departs=day(9)).build()
    result = _result(yard, [box(n, 20, day(1), is_reefer=True) for n in range(5)])
    assert len(result.placements) == 2
    assert set(result.unplaced.values()) == {ReasonCode.NO_REEFER_CAPACITY}


def test_space_for_expected_calls_is_a_hard_limit() -> None:
    """Y7: the confirmed vessel goes without, although slots are physically free."""
    yard = YardBuilder().build()
    calls = [ExpectedCall(9, T0, (box(100), box(101)))]
    result = _result(yard, [box(1), box(2)], calls)
    assert len(result.placements) == 1
    assert list(result.unplaced.values()) == [ReasonCode.NO_CAPACITY]


def test_expected_calls_can_leave_nothing_at_all() -> None:
    yard = YardBuilder().build()
    calls = [ExpectedCall(9, T0 + timedelta(days=99), tuple(box(100 + n) for n in range(3)))]
    result = _result(yard, [box(1)], calls)
    assert result.placements == ()
    assert result.nothing_placed_message() == (
        "none of the 1 containers can be placed: NO_CAPACITY 1"
    )


# Reason codes (P1, P4)


@pytest.mark.parametrize(
    ("builder", "container", "reason"),
    [
        (YardBuilder(), box(1, is_reefer=True), ReasonCode.NO_REEFER_CAPACITY),
        (YardBuilder(), box(1, imdg_class="3"), ReasonCode.NO_DG_ZONE),
        (YardBuilder((REEFER,)), box(1, is_reefer=True, imdg_class="3"), "NO_REEFER_CAPACITY"),
        (YardBuilder(), box(1, 10), ReasonCode.NO_SLOT_OF_LENGTH),
        (YardBuilder(), box(1, 40), ReasonCode.NO_SLOT_OF_LENGTH),
        (
            YardBuilder(tiers=1).fill(1, 1, 1, 1, departs=day(1)),
            box(1, 20, day(1)),
            ReasonCode.STACK_HEIGHT_REACHED,
        ),
        (YardBuilder().block(1, 1, 1, 1), box(1), ReasonCode.NO_CAPACITY),
        (YardBuilder().fill(1, 1, 1, 1), box(1, 20, day(1)), ReasonCode.NO_CAPACITY),
    ],
)
def test_reason_codes(builder: YardBuilder, container: Container, reason: ReasonCode) -> None:
    assert dict(_result(builder.build(), [container]).unplaced) == {1: reason}


# result_detail (CT-11 v1.3)


def test_result_detail_has_the_contract_shape() -> None:
    result = _result(YardBuilder(tiers=1).build(), [box(7, 20, day(1)), box(8, 40, day(1))])
    assert result.detail() == {
        "in_scope_count": 2,
        "placed_count": 1,
        "no_rehandle_count": 1,
        "placements": [
            {
                "manifest_entry_id": 7,
                "departure_at": "2027-01-11T00:00:00Z",
                "departure_source": "IMPORT_DWELL",
                "expected_rehandles": 0,
            }
        ],
        "unplaced": [{"manifest_entry_id": 8, "reason_code": "NO_SLOT_OF_LENGTH"}],
        "failure_reason": None,
    }


def test_an_unknown_departure_is_null_in_the_detail() -> None:
    detail = _result(YardBuilder().build(), [box(7)]).detail()
    assert detail["placements"] == [
        {
            "manifest_entry_id": 7,
            "departure_at": None,
            "departure_source": "UNKNOWN",
            "expected_rehandles": 0,
        }
    ]


# Random scenarios: "Zero rule violations on scenarios"


@pytest.mark.parametrize("seed", SEEDS)
def test_random_scenarios_break_no_rule(seed: int) -> None:
    case = random_case(seed)
    solution = _solve(case.yard, case.containers, case.calls)
    assert solution.placements, "the scenario must place something, or it checks nothing"
    assert check_plan(case.yard, case.containers, solution.placements, case.calls) == []
    free, kept = free_slots(case.yard), kept_free(case.yard, case.calls)
    room = {zone: free[zone] - kept[zone] for zone in free}
    assert (
        violations(case.yard, case.containers, solution.placements, request_id=REQUEST, room=room)
        == []
    )
    result = build_result(case.yard, case.containers, solution.placements, REQUEST)
    assert sum(result.rehandles.values()) == rehandles(
        case.yard, case.containers, solution.placements
    )
    assert len(result.placements) + len(result.unplaced) == len(case.containers)


@pytest.mark.parametrize("seed", SEEDS)
def test_the_greedy_fallback_keeps_the_same_rules_and_is_never_better(
    seed: int, monkeypatch: pytest.MonkeyPatch
) -> None:
    case = random_case(seed)
    best = _solve(case.yard, case.containers, case.calls)
    monkeypatch.setattr(solver, "_cp_sat", lambda *_: None)
    fallback = _solve(case.yard, case.containers, case.calls)
    assert fallback.is_fallback and fallback.placements
    assert check_plan(case.yard, case.containers, fallback.placements, case.calls) == []
    assert best.is_optimal
    score = [
        (len(p), -rehandles(case.yard, case.containers, p))
        for p in (best.placements, fallback.placements)
    ]
    assert score[0] >= score[1]


def test_the_same_input_gives_the_same_plan() -> None:
    case = random_case(3)
    assert _solve(case.yard, case.containers, case.calls) == _solve(
        case.yard, case.containers, case.calls
    )


# Brute force on small yards


def _brute_force(yard: Yard, containers: Sequence[Container]) -> tuple[int, int]:
    """The best (placed, -re-handles) over every assignment of containers to slots."""
    best = (0, 0)
    slots: list[int | None] = [None, *(s.id for s in yard.slots)]
    blocks = {s.id: s.block_id for s in yard.slots}
    for chosen in itertools.product(slots, repeat=len(containers)):
        plan = [
            Placement(c.entry_id, blocks[s], s)
            for c, s in zip(containers, chosen, strict=True)
            if s is not None
        ]
        if len(plan) >= best[0] and not check_plan(yard, containers, plan):
            best = max(best, (len(plan), -rehandles(yard, containers, plan)))
    return best


@pytest.mark.parametrize(
    ("builder", "containers"),
    [
        (
            YardBuilder(rows=2, tiers=2).fill(1, 1, 1, 1, departs=day(2)),
            [box(1, 20, day(1)), box(2, 20, day(3)), box(3, 20, day(4))],
        ),
        (
            YardBuilder(rows=2, tiers=2)
            .fill(1, 1, 1, 1, departs=day(2))
            .fill(1, 1, 2, 1, departs=day(4)),
            [box(1, 20, day(3)), box(2, 20, day(5)), box(3, 20, day(1))],
        ),
        (
            YardBuilder(bays=3, tiers=2),
            [box(1, 40, day(1)), box(2, 40, day(3)), box(3, 20, day(2)), box(4)],
        ),
        (
            YardBuilder(bays=2, rows=1, tiers=3).fill(1, 1, 1, 1, length=40, departs=day(2)),
            [box(1, 45, day(3)), box(2, 40, day(1)), box(3, 20, day(1))],
        ),
        (
            YardBuilder((GENERAL, REEFER), rows=1, tiers=2),
            [box(1, is_reefer=True), box(2, 20, day(1), is_reefer=True), box(3), box(4)],
        ),
    ],
)
def test_the_solver_matches_brute_force(builder: YardBuilder, containers: list[Container]) -> None:
    yard = builder.build()
    solution = _solve(yard, containers)
    found = (len(solution.placements), -rehandles(yard, containers, solution.placements))
    assert solution.is_optimal
    assert found == _brute_force(yard, containers)


# Settings and scale


def test_the_time_limit_has_no_default() -> None:
    with pytest.raises(ConfigurationError, match="yard_solver_time_limit_seconds"):
        time_limit(PortSettings([]))
    with pytest.raises(ConfigurationError, match="positive"):
        time_limit(PortSettings([("yard_solver_time_limit_seconds", "0", "INT")]))


def test_a_large_call_is_solved_and_breaks_no_rule() -> None:
    """2,000 containers into 6,000 slots. The time is printed, not asserted: no target exists."""
    builder = YardBuilder(bays=40, rows=30, tiers=5)
    for row in range(1, 31, 3):
        for bay in range(1, 40, 4):
            builder.fill(1, bay, row, 1, departs=day(row % 7))
    yard = builder.build()
    containers = [box(n, (20, 40, 45)[n % 3], day(n % 5)) for n in range(2000)]
    began = time.monotonic()
    solution = _solve(yard, containers)
    print(f"large call: {time.monotonic() - began:.1f} s, optimal={solution.is_optimal}")
    assert len(solution.placements) == 2000
    assert check_plan(yard, containers, solution.placements) == []
