"""SYNTHETIC yards for the B8 tests (AI-066). Nothing here describes a real terminal.

`check_plan` is a second rule checker, written apart from `part2.yard.rules`, so the two can't
share a mistake. It walks every stack from the ground up.
"""

import random
from collections.abc import Mapping, Sequence
from dataclasses import dataclass, field
from datetime import UTC, datetime, timedelta
from decimal import Decimal
from typing import Final

from part2.yard.model import (
    UNKNOWN_DEPARTURE,
    Container,
    Departure,
    DepartureSource,
    ExpectedCall,
    Occupant,
    OogLimits,
    OogSize,
    Placement,
    Slot,
    Yard,
    Zone,
    ZoneKind,
)

T0: Final = datetime(2027, 1, 10, tzinfo=UTC)
REQUEST: Final = 1  # the call the run is for
OTHER: Final = 2  # another vessel's call

GENERAL: Final = Zone(1, ZoneKind.NONE)
REEFER: Final = Zone(2, ZoneKind.REEFER, plugs=3)
DG: Final = Zone(3, ZoneKind.DANGEROUS_GOODS, classes=frozenset({"3", "8"}))
OOG: Final = Zone(
    4,
    ZoneKind.OOG,
    limits=OogLimits(Decimal("13"), Decimal("3.5"), Decimal("4"), Decimal("40")),
)


def day(number: float) -> Departure:
    return Departure(T0 + timedelta(days=number), DepartureSource.IMPORT_DWELL)


def box(
    entry: int, length: int = 20, departs: Departure | None = None, **more: object
) -> Container:
    teu = {10: "0.5", 20: "1", 40: "2", 45: "2.25"}[length]
    return Container(
        entry,
        length,
        Decimal(teu),
        departs or UNKNOWN_DEPARTURE,
        **more,  # type: ignore[arg-type]
    )


@dataclass
class YardBuilder:
    """One block per zone (same id), `bays` x `rows` x `tiers`, all ACTIVE and empty."""

    zones: Sequence[Zone] = (GENERAL,)
    bays: int = 1
    rows: int = 1
    tiers: int = 3
    blocked: set[int] = field(default_factory=set)
    occupants: dict[int, Occupant] = field(default_factory=dict)

    def slot(self, zone: int, bay: int, row: int, tier: int) -> int:
        return zone * 1_000_000 + bay * 10_000 + row * 100 + tier

    def fill(
        self,
        zone: int,
        bay: int,
        row: int,
        tier: int,
        *,
        length: int = 20,
        departs: Departure = UNKNOWN_DEPARTURE,
        request: int | None = OTHER,
        reefer: bool = False,
    ) -> YardBuilder:
        occupant = Occupant(length, bay, reefer, departs, request)
        for b in (bay,) if length == 20 else (bay, bay + 1):
            self.occupants[self.slot(zone, b, row, tier)] = occupant
        return self

    def block(self, zone: int, bay: int, row: int, tier: int) -> YardBuilder:
        self.blocked.add(self.slot(zone, bay, row, tier))
        return self

    def build(self) -> Yard:
        slots = tuple(
            Slot(i := self.slot(z.id, b, r, t), z.id, b, r, t, i not in self.blocked)
            for z in self.zones
            for b in range(1, self.bays + 1)
            for r in range(1, self.rows + 1)
            for t in range(1, self.tiers + 1)
        )
        return Yard(
            {z.id: z for z in self.zones}, {z.id: z.id for z in self.zones}, slots, self.occupants
        )


def check_plan(
    yard: Yard,
    containers: Sequence[Container],
    placements: Sequence[Placement],
    calls: Sequence[ExpectedCall] = (),
) -> list[str]:
    """Every hard rule a plan breaks (H1-H11, CT-11 kept-free space)."""
    bad: list[str] = []
    boxes = {c.entry_id: c for c in containers}
    place = {s.id: (s.block_id, s.bay, s.row, s.tier) for s in yard.slots}
    at = {v: k for k, v in place.items()}
    usable = {s.id for s in yard.slots if s.active}
    # position -> (length family, anchor bay, departure, request, is new)
    grid: dict[tuple[int, int, int, int], tuple[int, int, datetime | None, int | None, bool]] = {}
    for slot, o in yard.occupants.items():
        family = 20 if o.length_ft == 20 else 40
        grid[place[slot]] = (family, o.anchor_bay, o.departure.at, o.request_id, False)
    if len({p.entry_id for p in placements}) != len(placements):
        bad.append("placed twice")
    used: dict[int, int] = dict.fromkeys(yard.zones, 0)
    plugs = {z.id: z.plugs for z in yard.zones.values() if z.kind is ZoneKind.REEFER}
    for slot, o in yard.occupants.items():
        block, bay, _, _ = place[slot]
        if o.is_reefer and o.anchor_bay == bay and yard.block_zones[block] in plugs:
            plugs[yard.block_zones[block]] -= 1
    for p in placements:
        c = boxes[p.entry_id]
        block, bay, row, tier = place[p.slot_id]
        zone = yard.zones[yard.block_zones[block]]
        if block != p.block_id:
            bad.append("wrong block")
        if c.length_ft not in (20, 40, 45):
            bad.append("length has no slot")
        for b in (bay,) if c.length_ft == 20 else (bay, bay + 1):
            spot = (block, b, row, tier)
            if spot not in at or at[spot] not in usable:
                bad.append(f"{spot} missing or blocked")
            if spot in grid:
                bad.append(f"{spot} taken")
            family = 20 if c.length_ft == 20 else 40
            grid[spot] = (family, bay, c.departure.at, REQUEST, True)
            used[zone.id] += 1
        special = c.is_reefer or c.imdg_class or c.oog
        if not special and zone.kind is not ZoneKind.NONE:
            bad.append("general box in a special zone")
        if c.is_reefer:
            if zone.kind is not ZoneKind.REEFER:
                bad.append("reefer outside a reefer zone")
            else:
                plugs[zone.id] -= 1
        if c.imdg_class and (
            zone.kind is not ZoneKind.DANGEROUS_GOODS or c.imdg_class not in zone.classes
        ):
            bad.append("dangerous goods in the wrong zone")
        if c.oog:
            limit = zone.limits
            if zone.kind is not ZoneKind.OOG or limit is None:
                bad.append("OOG outside an OOG zone")
            elif (
                c.oog.length > (limit.max_length or 999)
                or c.oog.width > (limit.max_width or 999)
                or c.oog.height > (limit.max_height or 999)
            ):
                bad.append("OOG over a limit")
    bad += [f"zone {z} is short of plugs" for z, left in plugs.items() if left < 0]

    for block, bay, row in {(b, y, r) for b, y, r, _ in grid}:
        stack = {t: v for (b, y, r, t), v in grid.items() if (b, y, r) == (block, bay, row)}
        if not any(v[4] for v in stack.values()):
            continue
        if sorted(stack) != list(range(1, len(stack) + 1)):
            bad.append(f"stack {(block, bay, row)} floats")
        if len({v[0] for v in stack.values()}) > 1 or len({v[1] for v in stack.values()}) > 1:
            bad.append(f"stack {(block, bay, row)} mixes lengths or overlaps")
        unknown = {v[3] for v in stack.values() if v[2] is None}
        if unknown and (len(unknown) > 1 or any(v[2] is not None for v in stack.values())):
            bad.append(f"stack {(block, bay, row)} mixes unknown departures")

    # Upper bound on what may be used: free slots minus what the expected calls need, per zone set
    # of one zone (the scenarios give each kind of cargo exactly one zone).
    for zone_id, zone in yard.zones.items():
        need = 0
        for call in calls:
            teu = sum((c.teu for c in call.containers if _only_zone(zone, c)), Decimal(0))
            need += -int(-teu // 1)
        free = sum(
            1 for s in yard.slots if yard.block_zones[s.block_id] == zone_id and s.id in usable
        ) - sum(1 for s in yard.occupants if yard.block_zones[place[s][0]] == zone_id)
        if used[zone_id] and used[zone_id] > max(0, free - need):
            bad.append(f"zone {zone_id} uses space kept for expected calls")
    return bad


def _only_zone(zone: Zone, c: Container) -> bool:
    if c.is_reefer:
        return zone.kind is ZoneKind.REEFER
    if c.imdg_class:
        return zone.kind is ZoneKind.DANGEROUS_GOODS and c.imdg_class in zone.classes
    if c.oog:
        return zone.kind is ZoneKind.OOG
    return zone.kind is ZoneKind.NONE


def rehandles(yard: Yard, containers: Sequence[Container], placements: Sequence[Placement]) -> int:
    """Expected re-handles counted straight from P2."""
    place = {s.id: (s.block_id, s.bay, s.row, s.tier) for s in yard.slots}
    departs = {c.entry_id: c.departure.at for c in containers}
    there = [(place[slot], o.departure.at) for slot, o in yard.occupants.items()]
    there += [(place[p.slot_id], departs[p.entry_id]) for p in placements]
    count = 0
    for p in placements:
        spot, own = place[p.slot_id], departs[p.entry_id]
        count += own is not None and any(
            other[:3] == spot[:3] and other[3] < spot[3] and at is not None and at < own
            for other, at in there
        )
    return count


@dataclass(frozen=True)
class RandomCase:
    yard: Yard
    containers: tuple[Container, ...]
    calls: tuple[ExpectedCall, ...]


def random_case(seed: int) -> RandomCase:
    """A SYNTHETIC yard with reefer, DG and OOG zones, blocked stacks, existing 20 and 40 ft
    stacks of other calls, one expected call, and a mixed discharge."""
    rng = random.Random(seed)  # noqa: S311 - test data
    builder = YardBuilder((GENERAL, REEFER, DG, OOG), bays=5, rows=3, tiers=3)
    for zone in builder.zones:
        for row in range(1, 4):
            choice = rng.random()
            if choice < 0.2:
                for tier in range(1, 4):
                    builder.block(zone.id, rng.randint(1, 5), row, tier)
            elif choice < 0.5:
                builder.fill(
                    zone.id,
                    2,
                    row,
                    1,
                    departs=day(rng.randint(1, 6)),
                    request=OTHER,
                    reefer=zone.kind is ZoneKind.REEFER,
                )
            elif choice < 0.8:
                length = rng.choice((40, 45))
                when = rng.choice((UNKNOWN_DEPARTURE, day(rng.randint(1, 6))))
                for tier in range(1, rng.randint(2, 3)):
                    builder.fill(zone.id, 3, row, tier, length=length, departs=when)
    builder.blocked -= set(builder.occupants)

    def one(entry: int) -> Container:
        length = rng.choice((20, 20, 40, 45))
        departs = rng.choice((day(1), day(3), day(5), UNKNOWN_DEPARTURE))
        kind = rng.random()
        if kind < 0.15:
            return box(entry, length, departs, is_reefer=True)
        if kind < 0.3:
            return box(entry, length, departs, imdg_class=rng.choice(("3", "8", "1.1")))
        if kind < 0.4:
            size = OogSize(Decimal("12.5"), Decimal(rng.choice(("3", "3.9"))), Decimal("3"))
            return box(entry, length, departs, oog=size, weight_kg=20_000)
        return box(entry, length, departs)

    containers = tuple(one(entry) for entry in range(1, rng.randint(15, 45)))
    waiting = tuple(one(1000 + n) for n in range(rng.randint(0, 12)))
    return RandomCase(builder.build(), containers, (ExpectedCall(9, T0, waiting),))


SYNTHETIC_SETTINGS: Final[Mapping[str, str]] = {
    # Test values only. Neither key has an approved value (INT-L1, INT-L2).
    "yard_import_dwell_hours": "72",
    "yard_solver_time_limit_seconds": "5",
}
SYNTHETIC_TEMPLATE: Final = "SYNTHETIC TEST TEXT: yard placement for {vessel}, berthing {etb}."
