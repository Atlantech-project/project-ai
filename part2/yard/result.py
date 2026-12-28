"""From a yard solution to what CT-11 stores: re-handles, reason codes, confidence, detail."""

from collections import Counter, defaultdict
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from datetime import UTC, datetime
from decimal import ROUND_HALF_UP, Decimal
from typing import Final

from part2.yard.capacity import columns, with_placements
from part2.yard.model import (
    Container,
    Placement,
    ReasonCode,
    Yard,
    ZoneKind,
    length_class,
    zone_allows,
)

_KIND_REASONS: Final[Mapping[ZoneKind, ReasonCode]] = {
    ZoneKind.REEFER: ReasonCode.NO_REEFER_CAPACITY,
    ZoneKind.DANGEROUS_GOODS: ReasonCode.NO_DG_ZONE,
    ZoneKind.OOG: ReasonCode.NO_OOG_ZONE,
}
_CONFIDENCE_STEP: Final = Decimal("0.001")  # decimal(4,3)


@dataclass(frozen=True)
class YardResult:
    containers: tuple[Container, ...]
    placements: tuple[Placement, ...]
    rehandles: Mapping[int, int]  # by manifest entry id, placed containers only
    unplaced: Mapping[int, ReasonCode]  # by manifest entry id

    @property
    def no_rehandle_count(self) -> int:
        return sum(1 for count in self.rehandles.values() if count == 0)

    @property
    def confidence(self) -> Decimal:
        """DEC-29 rule 8: placed with zero expected re-handles ÷ all in scope."""
        share = Decimal(self.no_rehandle_count) / len(self.containers)
        return share.quantize(_CONFIDENCE_STEP, rounding=ROUND_HALF_UP)

    def detail(self) -> dict[str, object]:
        """`yard_runs.result_detail` (CT-11 v1.3)."""
        departures = {c.entry_id: c.departure for c in self.containers}
        return {
            "in_scope_count": len(self.containers),
            "placed_count": len(self.placements),
            "no_rehandle_count": self.no_rehandle_count,
            "placements": [
                {
                    "manifest_entry_id": p.entry_id,
                    "departure_at": _iso(departures[p.entry_id].at),
                    "departure_source": departures[p.entry_id].source.value,
                    "expected_rehandles": self.rehandles[p.entry_id],
                }
                for p in self.placements
            ],
            "unplaced": [
                {"manifest_entry_id": entry, "reason_code": reason.value}
                for entry, reason in sorted(self.unplaced.items())
            ],
            "failure_reason": None,
        }

    def nothing_placed_message(self) -> str:
        counts = Counter(reason.value for reason in self.unplaced.values())
        reasons = ", ".join(f"{reason} {count}" for reason, count in sorted(counts.items()))
        return f"none of the {len(self.containers)} containers can be placed: {reasons}"


def build_result(
    yard: Yard,
    containers: Sequence[Container],
    placements: Sequence[Placement],
    request_id: int,
) -> YardResult:
    placed = {p.entry_id for p in placements}
    after = with_placements(yard, containers, placements, request_id)
    return YardResult(
        containers=tuple(containers),
        placements=tuple(placements),
        rehandles=expected_rehandles(after, containers, placements),
        unplaced={c.entry_id: _reason(after, c) for c in containers if c.entry_id not in placed},
    )


def expected_rehandles(
    after: Yard, containers: Sequence[Container], placements: Sequence[Placement]
) -> dict[int, int]:
    """P2: 1 when any container below, in the finished yard, leaves earlier; else 0. Equal times
    aren't a re-handle, and an unknown time is never compared."""
    slots = {s.id: s for s in after.slots}
    stacks: dict[tuple[int, int, int], list[tuple[int, datetime]]] = defaultdict(list)
    for slot_id, occupant in after.occupants.items():
        slot = slots[slot_id]
        if occupant.departure.at is not None:
            stacks[(slot.block_id, slot.bay, slot.row)].append((slot.tier, occupant.departure.at))
    departs = {c.entry_id: c.departure.at for c in containers}
    result: dict[int, int] = {}
    for p in placements:
        slot, own = slots[p.slot_id], departs[p.entry_id]
        below = stacks[(slot.block_id, slot.bay, slot.row)]
        result[p.entry_id] = int(
            own is not None and any(tier < slot.tier and at < own for tier, at in below)
        )
    return result


def _reason(after: Yard, container: Container) -> ReasonCode:
    """P1: the first code that applies, judged on the finished yard."""
    if container.kinds:
        return _KIND_REASONS[container.kinds[0]]
    length = length_class(container.length_ft)
    stacks = [
        c
        for c in columns(after)
        if c.length == length and zone_allows(after.zones[c.zone_id], container)
    ]
    if not stacks:
        return ReasonCode.NO_SLOT_OF_LENGTH
    if all(c.full for c in stacks):
        return ReasonCode.STACK_HEIGHT_REACHED
    return ReasonCode.NO_CAPACITY


def _iso(value: datetime | None) -> str | None:
    return None if value is None else value.astimezone(UTC).strftime("%Y-%m-%dT%H:%M:%SZ")
