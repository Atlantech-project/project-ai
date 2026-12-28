"""Zones, columns, kept-free space, departures, and the independent rule checker (AI-066)."""

from datetime import timedelta
from decimal import Decimal

import pytest

from common.config import ConfigurationError, PortSettings
from part2.yard.capacity import columns, free_plugs, free_slots, kept_free
from part2.yard.departure import departure, import_dwell, oog_size
from part2.yard.model import (
    UNKNOWN_DEPARTURE,
    Container,
    Departure,
    DepartureSource,
    ExpectedCall,
    OogLimits,
    OogSize,
    Placement,
    Yard,
    Zone,
    ZoneKind,
    zone_allows,
)
from part2.yard.rules import violations
from tests.support.yard import DG, GENERAL, OOG, OTHER, REEFER, REQUEST, T0, YardBuilder, box, day

SIZE = OogSize(Decimal("12.5"), Decimal("3"), Decimal("3"))


# Zones (H7-H9, P1, P3, P6)


@pytest.mark.parametrize(
    ("container", "zone", "allowed"),
    [
        (box(1), GENERAL, True),
        (box(1), REEFER, False),
        (box(1, is_reefer=True), REEFER, True),
        (box(1, is_reefer=True), GENERAL, False),
        (box(1, imdg_class="3"), DG, True),
        (box(1, imdg_class="1.1"), DG, False),
        (box(1, imdg_class="3"), GENERAL, False),
        (box(1, oog=SIZE, weight_kg=40_000), OOG, True),
        (box(1, oog=SIZE, weight_kg=40_001), OOG, False),
        (box(1, oog=SIZE), OOG, False),  # unknown weight against a weight limit
        (
            box(1, oog=OogSize(Decimal("12.5"), Decimal("3.51"), Decimal(3)), weight_kg=1),
            OOG,
            False,
        ),
        (box(1, oog=OogSize(Decimal("13.1"), Decimal(3), Decimal(3)), weight_kg=1), OOG, False),
        (box(1, oog=OogSize(Decimal(12), Decimal(3), Decimal("4.1")), weight_kg=1), OOG, False),
        (box(1, oog=SIZE), Zone(4, ZoneKind.OOG, limits=OogLimits()), True),  # NULL = no limit
        (box(1, oog=SIZE), Zone(4, ZoneKind.OOG), False),  # no detail row
        (box(1, is_reefer=True, imdg_class="3"), REEFER, False),
        (box(1, is_reefer=True, imdg_class="3"), DG, False),
    ],
)
def test_which_zone_takes_which_container(container: Container, zone: Zone, allowed: bool) -> None:
    assert zone_allows(zone, container) is allowed


def test_oog_size_adds_overhangs_to_the_iso_668_size() -> None:
    size = oog_size(40, True, front_cm=10, back_cm=5, right_cm=20, left_cm=None, height_cm=30)
    assert size == OogSize(Decimal("12.342"), Decimal("2.638"), Decimal("3.196"))


def test_no_overhang_is_not_oog() -> None:
    nothing = dict.fromkeys(("front_cm", "back_cm", "right_cm", "left_cm", "height_cm"))
    assert oog_size(20, False, **nothing) is None


# Departures (rule 2)


def _settings(*rows: tuple[str, str, str]) -> PortSettings:
    return PortSettings(rows)


def test_import_departure_is_the_berth_start_plus_the_dwell_time() -> None:
    found = departure(T0, timedelta(hours=72))
    assert found == Departure(T0 + timedelta(days=3), DepartureSource.IMPORT_DWELL)


def test_departure_is_unknown_without_a_dwell_time_or_a_plan() -> None:
    assert departure(T0, None) == UNKNOWN_DEPARTURE
    assert departure(None, timedelta(hours=1)) == UNKNOWN_DEPARTURE


def test_a_missing_dwell_key_is_not_an_error_but_a_bad_one_is() -> None:
    assert import_dwell(_settings()) is None
    assert import_dwell(_settings(("yard_import_dwell_hours", "5", "INT"))) == timedelta(hours=5)
    for value in ("0", "-1", "x"):
        with pytest.raises(ConfigurationError):
            import_dwell(_settings(("yard_import_dwell_hours", value, "INT")))


# Columns (H2-H6, H11, Y2, Y3, Y5)


def _column(yard: Yard, length: int, bay: int = 1) -> list[tuple[int, ...]]:
    return [c.slot_ids for c in columns(yard) if c.length == length and c.bay == bay]


def test_an_empty_stack_offers_every_tier_from_the_ground() -> None:
    b = YardBuilder(bays=2)
    yard = b.build()
    assert _column(yard, 20) == [tuple(b.slot(1, 1, 1, t) for t in (1, 2, 3))]
    assert _column(yard, 40) == [tuple(b.slot(1, 1, 1, t) for t in (1, 2, 3))]
    assert _column(yard, 40, bay=2) == []  # there is no bay 3


def test_a_blocked_tier_ends_the_column() -> None:
    b = YardBuilder().block(1, 1, 1, 2)
    assert _column(b.build(), 20) == [(b.slot(1, 1, 1, 1),)]


def test_a_blocked_ground_slot_closes_the_stack() -> None:
    b = YardBuilder().block(1, 1, 1, 1)
    assert _column(b.build(), 20) == [()]


def test_new_containers_go_only_above_the_top_one() -> None:
    b = YardBuilder().fill(1, 1, 1, 1, departs=day(1))
    assert _column(b.build(), 20) == [(b.slot(1, 1, 1, 2), b.slot(1, 1, 1, 3))]


def test_a_gap_below_a_held_container_closes_the_stack() -> None:
    b = YardBuilder().fill(1, 1, 1, 2, departs=day(1))
    assert _column(b.build(), 20) == [()]


def test_a_twenty_stack_and_a_forty_stack_dont_mix() -> None:
    twenty = YardBuilder(bays=2).fill(1, 1, 1, 1, departs=day(1)).build()
    assert _column(twenty, 40) == []
    forty = YardBuilder(bays=3).fill(1, 1, 1, 1, length=45, departs=day(1)).build()
    assert _column(forty, 20) == []
    assert len(_column(forty, 40)[0]) == 2  # 40 on 45 is allowed
    assert _column(forty, 40, bay=2) == []  # it would overlap the one in bays 1 and 2


def test_an_unmatched_container_closes_its_stack() -> None:
    yard = YardBuilder().fill(1, 1, 1, 1, request=None).build()
    assert _column(yard, 20) == [()]
    assert free_slots(yard) == {1: 0}


def test_unknown_departures_share_a_stack_only_within_one_call() -> None:
    [own] = columns(YardBuilder().fill(1, 1, 1, 1, request=REQUEST).build())
    [other] = columns(YardBuilder().fill(1, 1, 1, 1, request=OTHER).build())
    [dated] = columns(YardBuilder().fill(1, 1, 1, 1, departs=day(1)).build())
    assert own.accepts(is_unknown=True, request_id=REQUEST)
    assert not own.accepts(is_unknown=False, request_id=REQUEST)
    assert not other.accepts(is_unknown=True, request_id=REQUEST)
    assert not dated.accepts(is_unknown=True, request_id=REQUEST)
    assert dated.accepts(is_unknown=False, request_id=REQUEST)


def test_a_forty_foot_reefer_uses_one_plug() -> None:
    yard = YardBuilder((REEFER,), bays=2).fill(2, 1, 1, 1, length=40, reefer=True).build()
    assert free_plugs(yard) == {2: 2}


# Space kept for expected calls (rule 5 (b), Y7)


def _call(request: int, days: int, *containers: Container) -> ExpectedCall:
    return ExpectedCall(request, T0 + timedelta(days=days), containers)


def test_kept_space_is_the_teu_of_each_kind_in_its_own_zone() -> None:
    yard = YardBuilder((GENERAL, REEFER, DG)).build()
    kept = kept_free(yard, [_call(5, 1, box(1), box(2, 45), box(3, is_reefer=True))])
    assert kept == {1: 3, 2: 1, 3: 0}  # three slots only, although 3.25 TEU round up to 4


def test_kept_space_stops_at_what_the_zone_has() -> None:
    yard = YardBuilder().build()
    assert kept_free(yard, [_call(5, 1, *(box(n) for n in range(9)))]) == {1: 3}


def test_a_container_no_zone_takes_keeps_no_space() -> None:
    yard = YardBuilder().build()
    assert kept_free(yard, [_call(5, 1, box(1, imdg_class="3"), box(2, 10))]) == {1: 0}


def test_kept_space_uses_the_zone_with_fewest_classes_first() -> None:
    narrow = Zone(7, ZoneKind.DANGEROUS_GOODS, classes=frozenset({"3"}))
    yard = YardBuilder((DG, narrow)).build()
    assert kept_free(yard, [_call(5, 1, box(1, imdg_class="3"))]) == {3: 0, 7: 1}


# The checker used before every write: each rule must be able to fail


def _check(b: YardBuilder, *plan: tuple[Container, tuple[int, int, int, int]]) -> str:
    yard = b.build()
    return "; ".join(
        violations(
            yard,
            [c for c, _ in plan],
            [Placement(c.entry_id, at[0], b.slot(*at)) for c, at in plan],
            request_id=REQUEST,
            room=free_slots(yard),
        )
    )


def test_a_valid_plan_has_no_violation() -> None:
    b = YardBuilder((GENERAL, REEFER), bays=2, rows=2)
    plan = (
        (box(1, 40, day(2)), (1, 1, 1, 1)),
        (box(2, 45, day(1)), (1, 1, 1, 2)),
        (box(3, 20, is_reefer=True), (2, 1, 1, 1)),
    )
    assert _check(b, *plan) == ""


@pytest.mark.parametrize(
    ("builder", "plan", "message"),
    [
        (YardBuilder(), [(box(1), (1, 1, 1, 1)), (box(2), (1, 1, 1, 1))], "taken twice"),
        (YardBuilder(), [(box(1), (1, 1, 1, 1)), (box(1), (1, 1, 1, 2))], "more than once"),
        (YardBuilder().block(1, 1, 1, 1), [(box(1), (1, 1, 1, 1))], "blocked"),
        (YardBuilder(), [(box(1), (1, 1, 1, 9))], "isn't in this run's"),
        (YardBuilder(), [(box(1), (1, 1, 1, 2))], "floats"),
        (
            YardBuilder(bays=2),
            [(box(1, 40), (1, 1, 1, 1)), (box(2), (1, 1, 1, 2))],
            "mixes lengths",
        ),
        (YardBuilder(), [(box(1, 40), (1, 1, 1, 1))], "no bay 2"),
        (YardBuilder(), [(box(1, 10), (1, 1, 1, 1))], "no slot takes 10 ft"),
        (
            YardBuilder(bays=3),
            [(box(1, 40), (1, 1, 1, 1)), (box(2, 40), (1, 2, 1, 2))],
            "overlap",
        ),
        (
            YardBuilder((REEFER,), rows=2),
            [
                (box(n, is_reefer=True), (2, 1, row, tier))
                for n, (row, tier) in enumerate([(1, 1), (1, 2), (1, 3), (2, 1)])
            ],
            "plugs",
        ),
        (YardBuilder((DG,)), [(box(1, imdg_class="1.1"), (3, 1, 1, 1))], "isn't allowed"),
        (
            YardBuilder(),
            [(box(1), (1, 1, 1, 1)), (box(2, 20, day(1)), (1, 1, 1, 2))],
            "unknown departure",
        ),
        (
            YardBuilder().fill(1, 1, 1, 2, departs=day(1)),
            [(box(1, 20, day(1)), (1, 1, 1, 1))],
            "already there",
        ),
        (
            YardBuilder().fill(1, 1, 1, 1, request=None),
            [(box(1), (1, 1, 1, 2))],
            "no manifest",
        ),
    ],
)
def test_each_broken_rule_is_reported(
    builder: YardBuilder, plan: list[tuple[Container, tuple[int, int, int, int]]], message: str
) -> None:
    assert message in _check(builder, *plan)


def test_using_kept_space_is_reported() -> None:
    b = YardBuilder()
    found = violations(
        b.build(),
        [box(1)],
        [Placement(1, 1, b.slot(1, 1, 1, 1))],
        request_id=REQUEST,
        room={1: 0},
    )
    assert found == ["zone 1 uses 1 slots, 0 are available"]
