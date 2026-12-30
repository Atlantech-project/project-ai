"""What a Part 1 run reads from the port database (AI-048). Reads only; nothing here commits."""

from collections import defaultdict
from collections.abc import Mapping
from dataclasses import dataclass
from datetime import UTC, datetime
from decimal import Decimal
from typing import Final

import sqlalchemy as sa

from common.db.connection import core_of
from common.db.tables import (
    BAPLIE_FILES,
    BERTH_TERMINALS,
    BERTHING_REQUESTS,
    BERTHS,
    CONSTRAINT_TYPES,
    CONTAINER_MANIFEST_ENTRIES,
    ENVIRONMENT_FORECAST_POINTS,
    FORECAST_RUNS,
    NAVIGATION_CHANNELS,
    SAFETY_CONSTRAINTS,
    VESSELS,
)
from common.runtime.errors import ErrorCategory, JobError
from common.runtime.runs import Connection
from part1.feasibility import (
    AssessmentScope,
    Category,
    Comparator,
    ConstraintType,
    SafetyConstraint,
    SeriesUnits,
)
from part1.run.assessment import FORECAST_SERIES
from part1.surge.residual import Sample
from part1.ukc import BerthParticulars, ChannelParticulars, VesselParticulars

ELIGIBLE_STATUS: Final = "CUSTOMS_APPROVED"


@dataclass(frozen=True)
class PortInputs:
    """The request's vessel and scope, and the port data it is checked against."""

    vessel: VesselParticulars
    scope: AssessmentScope
    channels: tuple[ChannelParticulars, ...]
    berths: tuple[BerthParticulars, ...]
    constraint_types: tuple[ConstraintType, ...]
    constraints: tuple[SafetyConstraint, ...]


@dataclass(frozen=True)
class ForecastSeries:
    units: SeriesUnits
    samples: Mapping[str, tuple[Sample, ...]]  # `EnvironmentStep` field -> its readings


def require_eligible(connection: Connection, request_id: int, *, lock: bool = False) -> None:
    """Stop the run unless its request is still CUSTOMS_APPROVED (UML 2.10: discard the run).

    `lock` reads the latest committed status, whatever this transaction saw before, and holds the
    row until the run commits, so the request can't leave the status under a result being written.
    """
    statement = sa.select(BERTHING_REQUESTS.c.status).where(BERTHING_REQUESTS.c.id == request_id)
    if lock:
        statement = statement.with_for_update(read=True)
    status = core_of(connection).execute(statement).scalar()
    if status != ELIGIBLE_STATUS:
        found = "does not exist" if status is None else f"is {status}"
        raise JobError(
            ErrorCategory.PRECONDITION_FAILED,
            f"berthing request {request_id} {found}, not {ELIGIBLE_STATUS}: the run is discarded",
        )


def read_port_inputs(connection: Connection, request_id: int) -> PortInputs:
    core = core_of(connection)
    r, v = BERTHING_REQUESTS, VESSELS
    request = core.execute(
        sa.select(
            r.c.requested_terminal_id,
            r.c.arrival_draft,
            r.c.block_coefficient,
            v.c.vessel_type_id,
            v.c.beam,
            v.c.loa,
        )
        .select_from(r.join(v, v.c.id == r.c.vessel_id))
        .where(r.c.id == request_id)
    ).first()
    if request is None:
        raise JobError(
            ErrorCategory.PRECONDITION_FAILED, f"berthing request {request_id} has no vessel"
        )
    return PortInputs(
        vessel=VesselParticulars(
            request.arrival_draft, request.block_coefficient, request.beam, request.loa
        ),
        scope=AssessmentScope(
            terminal_id=int(request.requested_terminal_id),
            vessel_type_id=int(request.vessel_type_id),
            imdg_classes=_imdg_classes(connection, request_id),
        ),
        channels=_active_channels(connection),
        berths=_berths(connection),
        constraint_types=_constraint_types(connection),
        constraints=_constraints(connection),
    )


def read_forecast(connection: Connection, forecast_run_id: int) -> ForecastSeries:
    core = core_of(connection)
    f, p = FORECAST_RUNS, ENVIRONMENT_FORECAST_POINTS
    run = core.execute(
        sa.select(f.c.wind_speed_unit, f.c.visibility_unit, f.c.current_speed_unit).where(
            f.c.id == forecast_run_id
        )
    ).one()
    points = core.execute(
        sa.select(p.c.valid_at, *(p.c[name] for name in FORECAST_SERIES))
        .where(p.c.forecast_run_id == forecast_run_id)
        .order_by(p.c.valid_at)
    ).mappings()
    samples: dict[str, list[Sample]] = {name: [] for name in FORECAST_SERIES}
    for point in points:
        moment = _utc(point["valid_at"])
        for name in FORECAST_SERIES:
            samples[name].append(Sample(moment, point[name]))
    return ForecastSeries(
        SeriesUnits(run.wind_speed_unit, run.visibility_unit, run.current_speed_unit),
        {name: tuple(values) for name, values in samples.items()},
    )


def require_manual_run(connection: Connection, forecast_run_id: int, request_id: int) -> int:
    """The MANUAL forecast run a MANUAL_DATA job names, if it is this request's (PROPOSED, D7).

    Its readings then pass the same limits as any other data (I-15).
    """
    f = FORECAST_RUNS
    run = (
        core_of(connection)
        .execute(
            sa.select(f.c.pull_type, f.c.status, f.c.berthing_request_id).where(
                f.c.id == forecast_run_id
            )
        )
        .first()
    )
    if run is None or tuple(run) != ("MANUAL", "SUCCESS", request_id):
        raise JobError(
            ErrorCategory.PRECONDITION_FAILED,
            f"forecast run {forecast_run_id} is not a successful MANUAL run of berthing request "
            f"{request_id}",
        )
    return forecast_run_id


def _imdg_classes(connection: Connection, request_id: int) -> frozenset[str]:
    """The dangerous-goods classes in the request's ACTIVE, PARSED BAPLIE file."""
    e, f = CONTAINER_MANIFEST_ENTRIES, BAPLIE_FILES
    rows = core_of(connection).execute(
        sa.select(e.c.imdg_class)
        .distinct()
        .select_from(e.join(f, f.c.id == e.c.baplie_file_id))
        .where(
            f.c.berthing_request_id == request_id,
            f.c.status == "ACTIVE",
            f.c.parse_status == "PARSED",
            e.c.imdg_class.is_not(None),
        )
    )
    return frozenset(str(row.imdg_class) for row in rows)


def _active_channels(connection: Connection) -> tuple[ChannelParticulars, ...]:
    c = NAVIGATION_CHANNELS
    rows = core_of(connection).execute(
        sa.select(c.c.id, c.c.depth, c.c.depth_datum, c.c.width, c.c.speed_limit_knots)
        .where(c.c.is_active == 1)
        .order_by(c.c.id)
    )
    return tuple(
        ChannelParticulars(int(r.id), r.depth, r.depth_datum, r.width, r.speed_limit_knots)
        for r in rows
    )


def _berths(connection: Connection) -> tuple[BerthParticulars, ...]:
    core = core_of(connection)
    b, t = BERTHS, BERTH_TERMINALS
    terminals: dict[int, set[int]] = defaultdict(set)
    for link in core.execute(sa.select(t.c.berth_id, t.c.terminal_id)):
        terminals[int(link.berth_id)].add(int(link.terminal_id))
    rows = core.execute(
        sa.select(
            b.c.id, b.c.code, b.c.water_depth, b.c.depth_datum, b.c.status, b.c.max_vessel_loa
        ).order_by(b.c.id)
    )
    return tuple(
        BerthParticulars(
            int(r.id),
            r.code,
            r.water_depth,
            r.depth_datum,
            r.status,
            r.max_vessel_loa,
            frozenset(terminals[int(r.id)]),
        )
        for r in rows
    )


def _constraint_types(connection: Connection) -> tuple[ConstraintType, ...]:
    c = CONSTRAINT_TYPES
    rows = core_of(connection).execute(
        sa.select(
            c.c.id, c.c.code, c.c.category, c.c.unit, c.c.comparator, c.c.is_hard_safety_limit
        ).order_by(c.c.id)
    )
    return tuple(
        ConstraintType(
            int(r.id),
            r.code,
            Category(r.category),
            r.unit,
            Comparator(r.comparator),
            bool(r.is_hard_safety_limit),
        )
        for r in rows
    )


def _constraints(connection: Connection) -> tuple[SafetyConstraint, ...]:
    """Every row; `part1.feasibility.applies` decides scope and active period per moment."""
    s = SAFETY_CONSTRAINTS
    rows = core_of(connection).execute(sa.select(s).order_by(s.c.id)).mappings()
    return tuple(
        SafetyConstraint(
            id=int(r["id"]),
            constraint_type_id=int(r["constraint_type_id"]),
            value=Decimal(r["value"]),
            active_from=_utc(r["active_from"]),
            active_to=None if r["active_to"] is None else _utc(r["active_to"]),
            terminal_id=r["terminal_id"],
            berth_id=r["berth_id"],
            vessel_type_id=r["vessel_type_id"],
            imdg_class=r["imdg_class"],
            equipment_category_id=r["equipment_category_id"],
        )
        for r in rows
    )


def _utc(value: datetime) -> datetime:
    return value if value.utcoffset() is not None else value.replace(tzinfo=UTC)
