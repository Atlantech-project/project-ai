"""An independent check of a finished yard plan against H1-H11 (AI-065) and the kept-free space.

It works slot by slot and doesn't use the solver's columns, so a mistake there is caught before
anything is written. The one shared figure is `room`, which the caller computes with `capacity`.
AI-067 can use it for planner adjustments ("same rules as generation").
"""

from collections import Counter, defaultdict
from collections.abc import Mapping, Sequence

from part2.yard.model import (
    Container,
    Occupant,
    Placement,
    Slot,
    Yard,
    ZoneKind,
    length_class,
    zone_allows,
)


def violations(
    yard: Yard,
    containers: Sequence[Container],
    placements: Sequence[Placement],
    *,
    request_id: int,
    room: Mapping[int, int],
) -> list[str]:
    """Every rule the plan breaks, as text; empty when it is valid. `room` is the slots per zone
    the run may use after the space kept for expected calls."""
    found: list[str] = []
    by_entry = {c.entry_id: c for c in containers}
    by_id = {s.id: s for s in yard.slots}
    by_position = {(s.block_id, s.bay, s.row, s.tier): s for s in yard.slots}
    filled: dict[int, Occupant] = dict(yard.occupants)
    new: dict[int, int] = {}  # slot -> entry
    used: Counter[int] = Counter()
    reefers: Counter[int] = Counter()

    repeated = [e for e, n in Counter(p.entry_id for p in placements).items() if n > 1]
    found += [f"container {entry} is placed more than once" for entry in repeated]
    for p in placements:
        container, slot = by_entry.get(p.entry_id), by_id.get(p.slot_id)
        if container is None or slot is None or slot.block_id != p.block_id:  # H10
            found.append(f"placement {p} isn't in this run's containers and yard")
            continue
        length = length_class(container.length_ft)
        if length is None:
            found.append(f"container {p.entry_id}: no slot takes {container.length_ft} ft")
            continue
        spots: list[Slot | None] = [slot]
        if length == 40:  # H6
            spots.append(by_position.get((slot.block_id, slot.bay + 1, slot.row, slot.tier)))
        zone = yard.zones[yard.block_zones[slot.block_id]]
        if not zone_allows(zone, container):  # H7, H8, H9
            found.append(f"container {p.entry_id} isn't allowed in zone {zone.id}")
        occupant = Occupant(
            container.length_ft, slot.bay, container.is_reefer, container.departure, request_id
        )
        for spot in spots:
            if spot is None:
                found.append(f"container {p.entry_id}: slot {slot.id} has no bay {slot.bay + 1}")
            elif not spot.active:  # H2
                found.append(f"slot {spot.id} is blocked")
            elif spot.id in filled:  # H1
                found.append(f"slot {spot.id} is taken twice")
            else:
                filled[spot.id] = occupant
                new[spot.id] = p.entry_id
                used[zone.id] += 1
        if container.is_reefer:
            reefers[zone.id] += 1

    stacks: dict[tuple[int, int, int], list[Slot]] = defaultdict(list)
    for slot in yard.slots:
        stacks[(slot.block_id, slot.bay, slot.row)].append(slot)
    for key, slots in stacks.items():
        if not any(s.id in new for s in slots):
            continue
        found += _stack_violations(key, slots, filled, new)

    for zone_id, count in used.items():
        if count > room[zone_id]:
            found.append(f"zone {zone_id} uses {count} slots, {room[zone_id]} are available")
    for zone in yard.zones.values():
        if zone.kind is ZoneKind.REEFER and reefers[zone.id]:
            there = sum(
                1
                for s in yard.slots
                if yard.block_zones[s.block_id] == zone.id
                and s.id in yard.occupants
                and yard.occupants[s.id].is_reefer
                and yard.occupants[s.id].anchor_bay == s.bay
            )
            if there + reefers[zone.id] > zone.plugs:  # H7
                found.append(f"zone {zone.id} has {zone.plugs} plugs for more reefers")
    return found


def _stack_violations(
    key: tuple[int, int, int],
    slots: Sequence[Slot],
    filled: Mapping[int, Occupant],
    new: Mapping[int, int],
) -> list[str]:
    found: list[str] = []
    tiers = {s.tier: s for s in slots}  # H3: no tier exists above the highest row
    inside = [filled[s.id] for s in slots if s.id in filled]
    for tier, slot in tiers.items():
        if slot.id not in new:
            continue
        below = tiers.get(tier - 1)
        if tier > 1 and (below is None or below.id not in filled):  # H4
            found.append(f"slot {slot.id} floats: nothing under it")
        if any(s.tier > tier and s.id in filled and s.id not in new for s in slots):  # Y2
            found.append(f"slot {slot.id} is under a container that was already there")
    if len({length_class(o.length_ft) for o in inside}) > 1:  # H5
        found.append(f"stack {key} mixes lengths")
    if len({o.anchor_bay for o in inside}) > 1:  # H6, Y3
        found.append(f"stack {key} holds 40 ft containers that overlap")
    unknown = {o.request_id for o in inside if o.departure.at is None}
    if unknown and (len(unknown) > 1 or any(o.departure.at is not None for o in inside)):  # H11
        found.append(f"stack {key} mixes containers with an unknown departure")
    if any(o.request_id is None for o in inside):  # Y5
        found.append(f"stack {key} holds a container that matches no manifest")
    return found
