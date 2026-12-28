"""B8 yard placement (AI-066): the plain values the yard solver works on.

Sources: DEC-29, the AI-065 mapping (inputs I1-I13, constraints H1-H11, rulings P1-P8) and CT-11.
Nothing here reads the database.
"""

from collections.abc import Mapping
from dataclasses import dataclass
from datetime import datetime
from decimal import Decimal
from enum import StrEnum
from typing import Final


class ZoneKind(StrEnum):
    """`yard_zones.zone_detail`."""

    NONE = "NONE"
    REEFER = "REEFER"
    DANGEROUS_GOODS = "DANGEROUS_GOODS"
    OOG = "OOG"


class ReasonCode(StrEnum):
    """`unplaced[].reason_code` (CT-11, closed list)."""

    NO_REEFER_CAPACITY = "NO_REEFER_CAPACITY"
    NO_DG_ZONE = "NO_DG_ZONE"
    NO_OOG_ZONE = "NO_OOG_ZONE"
    NO_SLOT_OF_LENGTH = "NO_SLOT_OF_LENGTH"
    STACK_HEIGHT_REACHED = "STACK_HEIGHT_REACHED"
    NO_CAPACITY = "NO_CAPACITY"


class DepartureSource(StrEnum):
    """`placements[].departure_source` (CT-11). The two `ONWARD_*` values need the onward-vessel
    columns (DEC-29 G-01), which don't exist yet, so nothing here can produce them."""

    IMPORT_DWELL = "IMPORT_DWELL"
    UNKNOWN = "UNKNOWN"


@dataclass(frozen=True)
class Departure:
    at: datetime | None  # UTC; None = unknown
    source: DepartureSource

    def __post_init__(self) -> None:
        if (self.at is None) != (self.source is DepartureSource.UNKNOWN):
            raise ValueError("a departure time is missing exactly when its source is UNKNOWN")
        if self.at is not None and self.at.utcoffset() is None:
            raise ValueError("a departure time must have a UTC offset")


UNKNOWN_DEPARTURE: Final = Departure(None, DepartureSource.UNKNOWN)


@dataclass(frozen=True)
class OogSize:
    """Overall size of an out-of-gauge container, metres (standard size plus overhangs, P6)."""

    length: Decimal
    width: Decimal
    height: Decimal


@dataclass(frozen=True)
class Container:
    """One container that needs a slot. `entry_id` is `container_manifest_entries.id`."""

    entry_id: int
    length_ft: int
    teu: Decimal
    departure: Departure = UNKNOWN_DEPARTURE
    is_reefer: bool = False
    imdg_class: str | None = None
    oog: OogSize | None = None
    weight_kg: int | None = None

    @property
    def kinds(self) -> tuple[ZoneKind, ...]:
        """The special zones it needs, in P1 order (reefer, DG, OOG)."""
        needs = (
            (ZoneKind.REEFER, self.is_reefer),
            (ZoneKind.DANGEROUS_GOODS, self.imdg_class is not None),
            (ZoneKind.OOG, self.oog is not None),
        )
        return tuple(kind for kind, needed in needs if needed)


@dataclass(frozen=True)
class OogLimits:
    """`oog_zone_details`; None = that dimension isn't limited (P6). Metres and tonnes."""

    max_length: Decimal | None = None
    max_width: Decimal | None = None
    max_height: Decimal | None = None
    max_weight: Decimal | None = None


@dataclass(frozen=True)
class Zone:
    id: int
    kind: ZoneKind
    plugs: int = 0  # REEFER only
    classes: frozenset[str] = frozenset()  # DANGEROUS_GOODS only
    limits: OogLimits | None = None  # OOG only; None = no detail row, so nothing is allowed


@dataclass(frozen=True)
class Slot:
    id: int
    block_id: int
    bay: int
    row: int
    tier: int
    active: bool = True


@dataclass(frozen=True)
class Occupant:
    """What fills a slot now: a recorded container (I11) or one another recommendation holds (I12).

    A 40 or 45 ft container fills the slots of bays b and b+1; both carry `anchor_bay` = b.
    `request_id` None: no manifest entry matches the container, so its departure and vessel can't
    be known, and its stack takes no new container (ruling Y5).
    """

    length_ft: int
    anchor_bay: int
    is_reefer: bool
    departure: Departure
    request_id: int | None


@dataclass(frozen=True)
class Yard:
    """One terminal's active container yards."""

    zones: Mapping[int, Zone]
    block_zones: Mapping[int, int]  # yard_blocks.id -> yard_zones.id
    slots: tuple[Slot, ...]
    occupants: Mapping[int, Occupant]  # by yard_slots.id


@dataclass(frozen=True)
class ExpectedCall:
    """A request with a BAPLIE and an ETA but no confirmed plan (DEC-29 rule 5 (b), I13)."""

    request_id: int
    eta: datetime
    containers: tuple[Container, ...]


@dataclass(frozen=True)
class Placement:
    """`slot_id` is the slot of bay b; a 40 or 45 ft container also fills bay b+1 (H6)."""

    entry_id: int
    block_id: int
    slot_id: int


FORTY_LENGTHS: Final = frozenset({40, 45})


def length_class(length_ft: int) -> int | None:
    """20, or 40 for 40 and 45 ft, which may share a stack (H5). None: no slot fits it (P4)."""
    if length_ft == 20:
        return 20
    return 40 if length_ft in FORTY_LENGTHS else None


def zone_allows(zone: Zone, container: Container) -> bool:
    """H7 (kind only; plugs are counted per zone), H8, H9 and P1/P3 on zone kinds."""
    kinds = container.kinds
    if not kinds:
        return zone.kind is ZoneKind.NONE
    if len(kinds) > 1 or zone.kind is not kinds[0]:
        return False
    if zone.kind is ZoneKind.DANGEROUS_GOODS:
        return container.imdg_class in zone.classes
    if zone.kind is ZoneKind.OOG:
        return container.oog is not None and _fits(zone.limits, container.oog, container.weight_kg)
    return True


def _fits(limits: OogLimits | None, size: OogSize, weight_kg: int | None) -> bool:
    if limits is None:
        return False
    for value, limit in (
        (size.length, limits.max_length),
        (size.width, limits.max_width),
        (size.height, limits.max_height),
    ):
        if limit is not None and value > limit:
            return False
    if limits.max_weight is None:
        return True
    # An unknown weight can't be shown to be within the limit.
    return weight_kg is not None and Decimal(weight_kg) / 1000 <= limits.max_weight
