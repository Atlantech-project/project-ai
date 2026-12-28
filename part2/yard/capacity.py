"""What room the yard has: columns a container can be stacked in, and space kept for later calls.

A column is one 20 ft stack (block, bay, row), or one 40/45 ft stack over bays b and b+1 (H6).
New containers go only on top of what is already there (ruling Y2).
"""

from collections import defaultdict
from collections.abc import Iterable, Mapping, Sequence
from dataclasses import dataclass, replace
from datetime import datetime
from decimal import ROUND_CEILING, Decimal
from typing import Final

from part2.yard.model import (
    Container,
    ExpectedCall,
    Occupant,
    Placement,
    Slot,
    Yard,
    ZoneKind,
    length_class,
    zone_allows,
)

type StackKey = tuple[int, int, int]  # block, row, bay

SLOTS_PER_LENGTH: Final[Mapping[int, int]] = {20: 1, 40: 2}


@dataclass(frozen=True)
class Column:
    """One place to stack containers of one length class."""

    zone_id: int
    block_id: int
    row: int
    bay: int
    length: int  # 20 or 40
    slot_ids: tuple[int, ...]  # free and reachable, lowest tier first; bay b's slots for 40
    full: bool  # filled up to its highest tier (H3)
    closed: bool  # takes nothing new (see `_Stack.closed`)
    earliest_below: datetime | None  # earliest known departure among what is already there
    holds_dated: bool
    unknown_request: int | None  # the arrival request of its UNKNOWN containers, if any (H11)

    @property
    def bays(self) -> tuple[StackKey, ...]:
        """The stacks it uses. Two columns that share one can't both be used (ruling Y3)."""
        spans = SLOTS_PER_LENGTH[self.length]
        return tuple((self.block_id, self.row, self.bay + step) for step in range(spans))

    def accepts(self, is_unknown: bool, request_id: int) -> bool:
        """H11 against what is already in the column."""
        if self.closed:
            return False
        if is_unknown:
            return not self.holds_dated and self.unknown_request in (None, request_id)
        return self.unknown_request is None


@dataclass(frozen=True)
class _Stack:
    occupants: tuple[Occupant, ...]
    free: Mapping[int, int]  # tier -> slot id, directly above the top, with no gap
    top: int
    highest: int
    sound: bool  # filled from the ground up with no gap

    @property
    def closed(self) -> bool:
        """Takes nothing new: a gap below the top, an unmatched container (ruling Y5), or
        UNKNOWN containers already mixed with dated ones or with another call's (H11)."""
        unknown = {o.request_id for o in self.occupants if o.departure.at is None}
        dated = any(o.departure.at is not None for o in self.occupants)
        return (
            not self.sound
            or any(o.request_id is None for o in self.occupants)
            or len(unknown) > 1
            or bool(unknown and dated)
        )


def _stacks(yard: Yard) -> dict[StackKey, _Stack]:
    by_key: dict[StackKey, dict[int, Slot]] = defaultdict(dict)
    for slot in yard.slots:
        by_key[(slot.block_id, slot.row, slot.bay)][slot.tier] = slot
    result: dict[StackKey, _Stack] = {}
    for key, tiers in by_key.items():
        taken = sorted(tier for tier, slot in tiers.items() if slot.id in yard.occupants)
        top = taken[-1] if taken else 0
        sound = taken == list(range(1, top + 1))
        free: dict[int, int] = {}
        tier = top + 1
        while sound and tier in tiers and tiers[tier].active:
            free[tier] = tiers[tier].id
            tier += 1
        occupants = tuple(yard.occupants[tiers[t].id] for t in taken)
        result[key] = _Stack(occupants, free, top, max(tiers), sound)
    return result


def columns(yard: Yard) -> tuple[Column, ...]:
    """Every column that can exist now, full and closed ones included, in a fixed order."""
    stacks = _stacks(yard)
    found: list[Column] = []
    for (block, row, bay), stack in sorted(stacks.items()):
        zone = yard.block_zones[block]
        if all(length_class(o.length_ft) == 20 for o in stack.occupants):
            found.append(_column(zone, (block, row, bay), 20, stack, stack.free, stack.highest))
        other = stacks.get((block, row, bay + 1))
        if other is None:
            continue
        pair = (*stack.occupants, *other.occupants)
        if stack.top == other.top and all(
            length_class(o.length_ft) == 40 and o.anchor_bay == bay for o in pair
        ):
            free = {tier: slot for tier, slot in stack.free.items() if tier in other.free}
            highest = min(stack.highest, other.highest)
            found.append(_column(zone, (block, row, bay), 40, stack, free, highest))
    return tuple(found)


def _column(
    zone_id: int, key: StackKey, length: int, stack: _Stack, free: Mapping[int, int], highest: int
) -> Column:
    block, row, bay = key
    dated = [o.departure.at for o in stack.occupants if o.departure.at is not None]
    unknown = {o.request_id for o in stack.occupants if o.departure.at is None}
    closed = stack.closed
    return Column(
        zone_id=zone_id,
        block_id=block,
        row=row,
        bay=bay,
        length=length,
        slot_ids=() if closed else tuple(free[tier] for tier in sorted(free)),
        full=stack.sound and stack.top >= highest,
        closed=closed,
        earliest_below=min(dated, default=None),
        holds_dated=bool(dated),
        unknown_request=next(iter(unknown), None),
    )


def free_slots(yard: Yard) -> dict[int, int]:
    """Free, reachable slots per zone. 1 slot = 1 TEU (CT-11)."""
    count = dict.fromkeys(yard.zones, 0)
    for (block, _, _), stack in _stacks(yard).items():
        if not stack.closed:
            count[yard.block_zones[block]] += len(stack.free)
    return count


def free_plugs(yard: Yard) -> dict[int, int]:
    """Plugs left per REEFER zone after the reefers already there (H7)."""
    left = {z.id: z.plugs for z in yard.zones.values() if z.kind is ZoneKind.REEFER}
    for slot in yard.slots:
        occupant = yard.occupants.get(slot.id)
        zone = yard.block_zones[slot.block_id]
        # A 40 ft container fills two slots but uses one plug.
        if (
            occupant is not None
            and occupant.is_reefer
            and occupant.anchor_bay == slot.bay
            and zone in left
        ):
            left[zone] -= 1
    return {zone: max(0, plugs) for zone, plugs in left.items()}


def allowed_zones(yard: Yard, container: Container) -> frozenset[int]:
    return frozenset(z.id for z in yard.zones.values() if zone_allows(z, container))


def kept_free(yard: Yard, calls: Iterable[ExpectedCall]) -> dict[int, int]:
    """Slots per zone that this run may not use (DEC-29 rule 5 (b), CT-11; ruling Y7).

    A hard limit: each expected call's discharge TEU is taken from its compatible zones in ETA
    order, until those zones have no room left. Zones that fit fewer kinds of cargo go first.
    A container no zone can take needs no space.
    """
    room = free_slots(yard)
    kept = dict.fromkeys(yard.zones, 0)
    for call in sorted(calls, key=lambda c: (c.eta, c.request_id)):
        teu: dict[frozenset[int], Decimal] = defaultdict(Decimal)
        for container in call.containers:
            zones = allowed_zones(yard, container)
            if zones and length_class(container.length_ft) is not None:
                teu[zones] += container.teu
        for zones, amount in sorted(teu.items(), key=lambda item: (len(item[0]), sorted(item[0]))):
            need = int(amount.to_integral_value(rounding=ROUND_CEILING))
            for zone in sorted(zones, key=lambda z: (len(yard.zones[z].classes), z)):
                taken = min(need, room[zone] - kept[zone])
                kept[zone] += taken
                need -= taken
    return kept


def with_placements(
    yard: Yard, containers: Sequence[Container], placements: Iterable[Placement], request_id: int
) -> Yard:
    """The yard with these placements in it."""
    by_id = {c.entry_id: c for c in containers}
    slots = {s.id: s for s in yard.slots}
    positions = {(s.block_id, s.row, s.bay, s.tier): s.id for s in yard.slots}
    occupants = dict(yard.occupants)
    for placement in placements:
        container = by_id[placement.entry_id]
        slot = slots[placement.slot_id]
        occupant = Occupant(
            container.length_ft, slot.bay, container.is_reefer, container.departure, request_id
        )
        occupants[slot.id] = occupant
        if length_class(container.length_ft) == 40:
            occupants[positions[(slot.block_id, slot.row, slot.bay + 1, slot.tier)]] = occupant
    return replace(yard, occupants=occupants)
