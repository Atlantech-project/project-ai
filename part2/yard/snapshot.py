"""What one yard run reads: the CT-11 preconditions, then the yard, the containers and the calls
still expected (AI-065 inputs I1-I13).

The caller keeps both functions in one transaction, so they see one state of the database, and ends
it before the solve. Only rows of the run's own terminal are read (DEC-29 rule 5, H10).
"""

import logging
from collections import defaultdict
from dataclasses import dataclass
from datetime import UTC, datetime, timedelta
from typing import Any, Final

import sqlalchemy as sa

from common.db.connection import core_of
from common.db.tables import (
    BAPLIE_FILES,
    BERTHING_REQUESTS,
    CONTAINER_MANIFEST_ENTRIES,
    CONTAINER_SIZE_TYPES,
    CONTAINERS,
    DG_ZONE_ALLOWED_CLASSES,
    OOG_ZONE_DETAILS,
    OPERATIONAL_PLANS,
    PORT_PROFILES,
    RECOMMENDATION_OPTIONS,
    REEFER_ZONE_DETAILS,
    STORAGE_FACILITIES,
    TERMINAL_RECOMMENDATIONS,
    VESSELS,
    YARD_BLOCKS,
    YARD_PLACEMENT_ITEMS,
    YARD_SLOTS,
    YARD_ZONES,
)
from common.runtime.errors import ErrorCategory, JobError
from common.runtime.logs import log_event
from common.runtime.runs import Connection
from part2.yard.departure import departure, oog_size
from part2.yard.model import (
    UNKNOWN_DEPARTURE,
    Container,
    Departure,
    ExpectedCall,
    Occupant,
    OogLimits,
    Slot,
    Yard,
    Zone,
    ZoneKind,
    length_class,
)

# Slots in these recommendations are held (DEC-29 rule 5 (a)).
HOLDING_STATUSES: Final = ("YARD_REC_GENERATED", "YARD_REC_ACCEPTED", "EXPORTED_TO_TOS")
# ... until the plan has one of these.
RELEASING_PLAN_STATUSES: Final = frozenset({"CANCELLED", "COMPLETED"})
# Ruling Y6 (AI-065 P8): requests still on the way to a plan. PLAN_CANCELLED isn't one: a call that
# continues goes back to ENTRY_WINDOW_CONFIRMED.
EXPECTED_STATUSES: Final = (
    "SUBMITTED",
    "NEEDS_REVISION",
    "PRELIMINARY_APPROVED",
    "CUSTOMS_APPROVED",
    "ENTRY_WINDOW_CONFIRMED",
    "RECOMMENDATION_GENERATED",
)


@dataclass(frozen=True)
class YardCall:
    """The call a yard run is for, after its preconditions passed."""

    recommendation_id: int
    terminal_id: int
    request_id: int
    baplie_file_id: int
    port_code: str
    planned_start: datetime  # the confirmed plan's berth start, UTC
    vessel_name: str


@dataclass(frozen=True)
class YardInputs:
    yard: Yard
    containers: tuple[Container, ...]
    expected_calls: tuple[ExpectedCall, ...]


def read_call(connection: Connection, recommendation_id: int, plan_id: int) -> YardCall:
    """CT-11 preconditions 2 to 8, in order (the runtime's claim is the first)."""
    core = core_of(connection)
    tr, op, bf, cme = (
        TERMINAL_RECOMMENDATIONS,
        OPERATIONAL_PLANS,
        BAPLIE_FILES,
        CONTAINER_MANIFEST_ENTRIES,
    )
    row = core.execute(
        sa.select(
            tr.c.recommendation_id,
            tr.c.terminal_id,
            tr.c.terminal_type,
            tr.c.rec_type,
            tr.c.lifecycle_status,
        ).where(tr.c.id == recommendation_id)
    ).first()
    if (
        row is None
        or row.rec_type != "YARD_PLACEMENT"
        or row.lifecycle_status != "YARD_REC_REQUESTED"
    ):
        raise _precondition(f"terminal recommendation {recommendation_id} isn't awaiting placement")

    ro = RECOMMENDATION_OPTIONS
    plan = core.execute(
        sa.select(op.c.status, op.c.recommendation_id, op.c.berthing_request_id, ro.c.planned_start)
        .select_from(op.join(ro, ro.c.id == op.c.recommendation_option_id))
        .where(op.c.id == plan_id)
    ).first()
    if (
        plan is None
        or plan.status != "CONFIRMED"
        or plan.recommendation_id != row.recommendation_id
    ):
        raise _precondition(f"plan {plan_id} isn't the confirmed plan of this recommendation")
    if row.terminal_type != "CONTAINER":
        raise _precondition(f"terminal {row.terminal_id} isn't a container terminal")

    request_id = int(plan.berthing_request_id)
    file_id = core.execute(
        sa.select(bf.c.id).where(
            bf.c.berthing_request_id == request_id,
            bf.c.status == "ACTIVE",
            bf.c.parse_status == "PARSED",
        )
    ).scalar()
    if file_id is None:
        raise _precondition(f"request {request_id} has no ACTIVE, PARSED BAPLIE")
    incomplete = core.execute(
        sa.select(sa.func.count())
        .select_from(cme)
        .where(
            cme.c.baplie_file_id == file_id,
            sa.or_(cme.c.full_empty.is_(None), cme.c.port_of_discharge.is_(None)),
        )
    ).scalar_one()
    if incomplete:
        raise _precondition(
            f"{incomplete} manifest lines have no full/empty state or port of discharge"
        )
    port_code = core.execute(sa.select(PORT_PROFILES.c.port_code).limit(1)).scalar()
    if not port_code:
        raise JobError(ErrorCategory.CONFIGURATION_ERROR, "port_profiles.port_code is not set")
    in_scope = core.execute(
        sa.select(sa.func.count())
        .select_from(cme)
        .where(cme.c.baplie_file_id == file_id, cme.c.port_of_discharge == port_code)
    ).scalar_one()
    if not in_scope:
        raise _precondition(f"no container of request {request_id} is discharged at {port_code}")
    slot_rows = _slot_query(int(row.terminal_id)).where(YARD_SLOTS.c.status == "ACTIVE").limit(1)
    if core.execute(slot_rows).first() is None:
        raise JobError(
            ErrorCategory.CONFIGURATION_ERROR,
            f"terminal {row.terminal_id} has no container yard with active slots",
        )
    vessel = core.execute(
        sa.select(VESSELS.c.name)
        .select_from(BERTHING_REQUESTS.join(VESSELS, VESSELS.c.id == BERTHING_REQUESTS.c.vessel_id))
        .where(BERTHING_REQUESTS.c.id == request_id)
    ).scalar_one()
    return YardCall(
        recommendation_id=recommendation_id,
        terminal_id=int(row.terminal_id),
        request_id=request_id,
        baplie_file_id=int(file_id),
        port_code=port_code,
        planned_start=_utc(plan.planned_start),
        vessel_name=vessel,
    )


def read_inputs(connection: Connection, call: YardCall, dwell: timedelta | None) -> YardInputs:
    core = core_of(connection)
    zones = _zones(core, call.terminal_id)
    slots: list[Slot] = []
    block_zones: dict[int, int] = {}
    recorded: dict[int, int] = {}  # slot -> containers.id
    for r in core.execute(_slot_query(call.terminal_id)):
        if r.zone_id not in zones:
            continue
        slots.append(
            Slot(int(r.id), int(r.block_id), r.bay, r.row_no, r.tier, r.status == "ACTIVE")
        )
        block_zones[int(r.block_id)] = int(r.zone_id)
        if r.container_id is not None:
            recorded[int(r.id)] = int(r.container_id)

    occupants = _Occupants(slots)
    details = _recorded_containers(core, call, set(recorded.values()), dwell)
    for slot_id, container_id in sorted(recorded.items()):
        occupants.add(slot_id, details[container_id])
    for slot_id, held in _held(core, call, set(recorded.values()), dwell):
        occupants.add(slot_id, held)

    departs = departure(call.planned_start, dwell)
    containers = tuple(
        _container(r, departs)
        for r in core.execute(
            _manifest_query()
            .where(
                CONTAINER_MANIFEST_ENTRIES.c.baplie_file_id == call.baplie_file_id,
                CONTAINER_MANIFEST_ENTRIES.c.port_of_discharge == call.port_code,
            )
            .order_by(CONTAINER_MANIFEST_ENTRIES.c.id)
        ).mappings()
    )
    return YardInputs(
        yard=Yard(zones, block_zones, tuple(slots), occupants.by_slot),
        containers=containers,
        expected_calls=_expected_calls(core, call),
    )


@dataclass(frozen=True)
class _Known:
    """A container that is recorded in the yard or held by another recommendation."""

    length_ft: int
    is_reefer: bool
    departure: Departure
    request_id: int | None


class _Occupants:
    """Slots that are taken. A 40 or 45 ft container is stored with one slot, taken to be bay b;
    bay b+1 is then taken too (H6; the two-slot representation is DEC-29 G-04, still open)."""

    def __init__(self, slots: list[Slot]) -> None:
        self._slots = {s.id: s for s in slots}
        self._positions = {(s.block_id, s.bay, s.row, s.tier): s.id for s in slots}
        self.by_slot: dict[int, Occupant] = {}

    def add(self, slot_id: int, known: _Known) -> None:
        slot = self._slots.get(slot_id)
        if slot is None:  # held in a yard that is no longer active
            return
        occupant = Occupant(
            known.length_ft, slot.bay, known.is_reefer, known.departure, known.request_id
        )
        # What is recorded was added first and wins over a hold.
        self.by_slot.setdefault(slot_id, occupant)
        if length_class(known.length_ft) == 40:
            second = self._positions.get((slot.block_id, slot.bay + 1, slot.row, slot.tier))
            if second is not None:
                self.by_slot.setdefault(second, occupant)


def _slot_query(terminal_id: int) -> sa.Select[Any]:
    sf, yz, yb, ys = STORAGE_FACILITIES, YARD_ZONES, YARD_BLOCKS, YARD_SLOTS
    return (
        sa.select(
            ys.c.id,
            ys.c.yard_block_id.label("block_id"),
            yb.c.yard_zone_id.label("zone_id"),
            ys.c.bay,
            ys.c.row_no,
            ys.c.tier,
            ys.c.status,
            ys.c.container_id,
        )
        .select_from(
            ys.join(yb, yb.c.id == ys.c.yard_block_id)
            .join(yz, yz.c.id == yb.c.yard_zone_id)
            .join(sf, sf.c.id == yz.c.container_yard_id)
        )
        .where(
            sf.c.terminal_id == terminal_id,
            sf.c.detail_kind == "CONTAINER_YARD",
            sf.c.status == "ACTIVE",  # P5
        )
        .order_by(ys.c.id)
    )


def _zones(core: sa.Connection, terminal_id: int) -> dict[int, Zone]:
    sf, yz = STORAGE_FACILITIES, YARD_ZONES
    rows = core.execute(
        sa.select(yz.c.id, yz.c.zone_detail)
        .select_from(yz.join(sf, sf.c.id == yz.c.container_yard_id))
        .where(
            sf.c.terminal_id == terminal_id,
            sf.c.detail_kind == "CONTAINER_YARD",
            sf.c.status == "ACTIVE",
        )
    ).all()
    ids = [r.id for r in rows]
    rz, dz, oz = REEFER_ZONE_DETAILS, DG_ZONE_ALLOWED_CLASSES, OOG_ZONE_DETAILS
    plugs = {
        r.yard_zone_id: r.total_power_plugs
        for r in core.execute(
            sa.select(rz.c.yard_zone_id, rz.c.total_power_plugs).where(rz.c.yard_zone_id.in_(ids))
        )
    }
    classes: dict[int, set[str]] = defaultdict(set)
    for r in core.execute(
        sa.select(dz.c.yard_zone_id, dz.c.imdg_class).where(dz.c.yard_zone_id.in_(ids))
    ):
        classes[r.yard_zone_id].add(r.imdg_class)
    limits = {
        r.yard_zone_id: OogLimits(r.max_length, r.max_width, r.max_height, r.max_weight)
        for r in core.execute(
            sa.select(
                oz.c.yard_zone_id,
                oz.c.max_length,
                oz.c.max_width,
                oz.c.max_height,
                oz.c.max_weight,
            ).where(oz.c.yard_zone_id.in_(ids))
        )
    }
    zones: dict[int, Zone] = {}
    for r in rows:
        if r.zone_detail not in ZoneKind:  # CT-17 §6: warn and skip
            log_event(
                logging.WARNING,
                "unknown_enum_value_skipped",
                {"table": "yard_zones", "column": "zone_detail", "value": r.zone_detail},
            )
            continue
        zones[int(r.id)] = Zone(
            id=int(r.id),
            kind=ZoneKind(r.zone_detail),
            plugs=plugs.get(r.id, 0),
            classes=frozenset(classes[r.id]),
            limits=limits.get(r.id),
        )
    return zones


def _manifest_query() -> sa.Select[Any]:
    cme, c, st, bf = CONTAINER_MANIFEST_ENTRIES, CONTAINERS, CONTAINER_SIZE_TYPES, BAPLIE_FILES
    return sa.select(
        cme.c.id,
        cme.c.container_id,
        cme.c.imdg_class,
        cme.c.weight_kg,
        cme.c.oog_over_front_cm,
        cme.c.oog_over_back_cm,
        cme.c.oog_over_right_cm,
        cme.c.oog_over_left_cm,
        cme.c.oog_over_height_cm,
        st.c.length_ft,
        st.c.is_high_cube,
        st.c.is_reefer,
        st.c.teu_factor,
        bf.c.berthing_request_id,
    ).select_from(
        cme.join(c, c.c.id == cme.c.container_id)
        .join(st, st.c.id == c.c.size_type_id)
        .join(bf, bf.c.id == cme.c.baplie_file_id)
    )


def _container(row: sa.RowMapping, departs: Departure) -> Container:
    return Container(
        entry_id=int(row["id"]),
        length_ft=row["length_ft"],
        teu=row["teu_factor"],
        departure=departs,
        is_reefer=bool(row["is_reefer"]),
        imdg_class=row["imdg_class"],
        oog=oog_size(
            row["length_ft"],
            bool(row["is_high_cube"]),
            front_cm=row["oog_over_front_cm"],
            back_cm=row["oog_over_back_cm"],
            right_cm=row["oog_over_right_cm"],
            left_cm=row["oog_over_left_cm"],
            height_cm=row["oog_over_height_cm"],
        ),
        weight_kg=row["weight_kg"],
    )


def _recorded_containers(
    core: sa.Connection, call: YardCall, container_ids: set[int], dwell: timedelta | None
) -> dict[int, _Known]:
    """I11: each recorded container, with the departure of the call that discharged it here."""
    if not container_ids:
        return {}
    c, st = CONTAINERS, CONTAINER_SIZE_TYPES
    known = {
        int(r.id): _Known(r.length_ft, bool(r.is_reefer), UNKNOWN_DEPARTURE, None)
        for r in core.execute(
            sa.select(c.c.id, st.c.length_ft, st.c.is_reefer)
            .select_from(c.join(st, st.c.id == c.c.size_type_id))
            .where(c.c.id.in_(container_ids))
        )
    }
    cme, bf, br, op, ro = (
        CONTAINER_MANIFEST_ENTRIES,
        BAPLIE_FILES,
        BERTHING_REQUESTS,
        OPERATIONAL_PLANS,
        RECOMMENDATION_OPTIONS,
    )
    arrivals = core.execute(
        sa.select(cme.c.container_id, br.c.id.label("request_id"), ro.c.planned_start)
        .select_from(
            cme.join(bf, bf.c.id == cme.c.baplie_file_id)
            .join(br, br.c.id == bf.c.berthing_request_id)
            .outerjoin(
                op,
                sa.and_(
                    op.c.berthing_request_id == br.c.id,
                    op.c.status.in_(("CONFIRMED", "COMPLETED")),
                ),
            )
            .outerjoin(ro, ro.c.id == op.c.recommendation_option_id)
        )
        .where(
            cme.c.container_id.in_(container_ids),
            cme.c.port_of_discharge == call.port_code,
            bf.c.status == "ACTIVE",
            br.c.requested_terminal_id == call.terminal_id,
        )
        # The latest planned call wins; MySQL sorts NULL first, so a call without a plan loses.
        .order_by(ro.c.planned_start, br.c.id)
    )
    for r in arrivals:
        before = known[int(r.container_id)]
        known[int(r.container_id)] = _Known(
            before.length_ft,
            before.is_reefer,
            departure(None if r.planned_start is None else _utc(r.planned_start), dwell),
            int(r.request_id),
        )
    return known


def _held(
    core: sa.Connection, call: YardCall, recorded: set[int], dwell: timedelta | None
) -> list[tuple[int, _Known]]:
    """I12: slots other recommendations of the terminal hold. A hold ends when its container is
    recorded anywhere in the terminal's yard (ruling Y4) or its plan is cancelled or completed.

    Ruling Y9, for calls whose plan was re-planned: the plan row then points at the newer
    recommendation, so an older one has no plan of its own. Its hold stays (an accepted placement
    is still live, CT-11) for as long as the call has a CONFIRMED plan, which also times it. A
    container is held once, by its newest recommendation, and never by an older recommendation of
    this run's own call.
    """
    ypi, tr, op, ro = (
        YARD_PLACEMENT_ITEMS,
        TERMINAL_RECOMMENDATIONS,
        OPERATIONAL_PLANS,
        RECOMMENDATION_OPTIONS,
    )
    cme, c, st, bf = CONTAINER_MANIFEST_ENTRIES, CONTAINERS, CONTAINER_SIZE_TYPES, BAPLIE_FILES
    current = op.alias("current_plan")
    rows = core.execute(
        sa.select(
            ypi.c.id,
            ypi.c.yard_slot_id,
            cme.c.container_id,
            st.c.length_ft,
            st.c.is_reefer,
            bf.c.berthing_request_id,
            op.c.status.label("plan_status"),
            ro.c.planned_start,
        )
        .select_from(
            ypi.join(tr, tr.c.id == ypi.c.terminal_recommendation_id)
            .join(cme, cme.c.id == ypi.c.manifest_entry_id)
            .join(c, c.c.id == cme.c.container_id)
            .join(st, st.c.id == c.c.size_type_id)
            .join(bf, bf.c.id == cme.c.baplie_file_id)
            .outerjoin(op, op.c.recommendation_id == tr.c.recommendation_id)
            .join(  # a call without a CONFIRMED plan holds nothing
                current,
                sa.and_(
                    current.c.berthing_request_id == bf.c.berthing_request_id,
                    current.c.status == "CONFIRMED",
                ),
            )
            .join(ro, ro.c.id == current.c.recommendation_option_id)
        )
        .where(
            tr.c.terminal_id == call.terminal_id,
            tr.c.rec_type == "YARD_PLACEMENT",
            tr.c.lifecycle_status.in_(HOLDING_STATUSES),
            tr.c.id != call.recommendation_id,
            bf.c.berthing_request_id != call.request_id,
        )
        .order_by(tr.c.id.desc(), ypi.c.id)
    )
    seen: set[int] = set()
    held: list[tuple[int, _Known]] = []
    for r in rows:
        if r.plan_status in RELEASING_PLAN_STATUSES or r.container_id in recorded:
            continue
        if r.container_id in seen:
            continue
        seen.add(r.container_id)
        if r.yard_slot_id is None:  # CT-11 fills it since v1.2; without it there's no slot to hold
            log_event(logging.WARNING, "yard_hold_without_slot", {"yard_placement_item": r.id})
            continue
        held.append(
            (
                int(r.yard_slot_id),
                _Known(
                    r.length_ft,
                    bool(r.is_reefer),
                    departure(_utc(r.planned_start), dwell),
                    int(r.berthing_request_id),
                ),
            )
        )
    return held


def _expected_calls(core: sa.Connection, call: YardCall) -> tuple[ExpectedCall, ...]:
    """I13: calls of this terminal with an ACTIVE BAPLIE and no confirmed plan."""
    br, bf, op, cme = (
        BERTHING_REQUESTS,
        BAPLIE_FILES,
        OPERATIONAL_PLANS,
        CONTAINER_MANIFEST_ENTRIES,
    )
    planned = sa.exists().where(op.c.berthing_request_id == br.c.id, op.c.status == "CONFIRMED")
    etas = {
        int(r.id): _utc(r.requested_eta)
        for r in core.execute(
            sa.select(br.c.id, br.c.requested_eta).where(
                br.c.requested_terminal_id == call.terminal_id,
                br.c.id != call.request_id,
                br.c.status.in_(EXPECTED_STATUSES),
                ~planned,
            )
        )
    }
    lines: dict[int, list[Container]] = defaultdict(list)
    for r in core.execute(
        _manifest_query()
        .where(
            bf.c.berthing_request_id.in_(etas),
            bf.c.status == "ACTIVE",
            cme.c.port_of_discharge == call.port_code,
        )
        .order_by(cme.c.id)
    ).mappings():
        lines[int(r["berthing_request_id"])].append(_container(r, UNKNOWN_DEPARTURE))
    return tuple(
        ExpectedCall(request_id, etas[request_id], tuple(found))
        for request_id, found in sorted(lines.items())
    )


def _precondition(message: str) -> JobError:
    return JobError(ErrorCategory.PRECONDITION_FAILED, message)


def _utc(value: datetime) -> datetime:
    return value.replace(tzinfo=UTC) if value.tzinfo is None else value.astimezone(UTC)
