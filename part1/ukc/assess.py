"""A5 under-keel clearance per time step: channel transit and berth (AI-045, Architecture §7.6).

Pure functions: the caller reads the rows and series and passes plain values, so nothing here
touches the database, the clock or the queue. Which channel a request uses, window formation and
persistence are AI-048's. The formula, the rule order and the thresholds are **Proposed** (AI-045
task decision), awaiting the Marine Safety Officer / domain reviewer.

- **Transit** (per channel): H = charted depth + tide + surge; V = max(0, speed limit + current),
  every current counted as a head current (worst case: the schema has no current direction);
  squat by `part1.ukc.squat`; UKC = H - T - squat.
- **Berth** (per berth, static, no squat): UKC = water depth + tide + surge - T.
- **Feasible** when UKC >= `MIN_UKC_M`, the strictest applicable row read as A4 does
  (`part1.feasibility.resolve_limit`). Equal passes; no tolerance and no margin (I-6, DEC-25).
- **Missing inputs:** a missing or non-positive static particular, a channel or berth datum other
  than the tide datum, no `MIN_UKC_M` type, or no `MIN_UKC_M` row that applies at a step raise
  `ConfigurationError` (CT-08 `CONFIGURATION_ERROR`); never a silent pass. A missing tide, surge or
  (transit) current reading blocks only that step, with `MISSING_VALUE`.
- **Part 1 berths:** Part 1 has no assigned berth. The candidates are the berths that are ACTIVE,
  allowed for the requested terminal, and take the vessel's LOA. A step is blocked when no
  candidate passes; each candidate's own steps are returned too (for B2, once wired).
- **Not modelled; assumed to be inside `MIN_UKC_M`:** heel, trim, water density and wave allowance.
"""

from collections.abc import Iterable, Sequence
from dataclasses import replace
from datetime import datetime, timedelta
from decimal import Decimal
from types import MappingProxyType
from typing import Protocol

from common.config import ConfigurationError
from common.units import Unit, UnitError, convert, dimension_of
from part1.feasibility import AssessmentScope, ConstraintType, SafetyConstraint, resolve_limit
from part1.feasibility.scope import require_utc
from part1.ukc.model import (
    MIN_UKC_CODE,
    BerthParticulars,
    BerthsAssessment,
    BerthStep,
    ChannelParticulars,
    Check,
    Reason,
    SquatResult,
    SquatThresholds,
    StepUkc,
    UkcBlockedPeriod,
    VesselParticulars,
    WaterStep,
)
from part1.ukc.squat import OutsideSquatRange, squat

ACTIVE_BERTH = "ACTIVE"


class _Limits:
    """`MIN_UKC_M` rows and the strictest one per moment and scope, in metres."""

    def __init__(
        self,
        constraint_types: Iterable[ConstraintType],
        constraints: Iterable[SafetyConstraint],
    ) -> None:
        self.ctype = min_ukc_type(constraint_types)
        self._rows = tuple(r for r in constraints if r.constraint_type_id == self.ctype.id)
        for row in self._rows:
            require_utc(row.active_from, f"safety constraint {row.id} active_from")
            if row.active_to is not None:
                require_utc(row.active_to, f"safety constraint {row.id} active_to")

    def at(self, scope: AssessmentScope, moment: datetime, what: str) -> tuple[Decimal, int]:
        row = resolve_limit(self._rows, self.ctype, scope, moment)
        if row is None:
            raise ConfigurationError(
                f"no {MIN_UKC_CODE} row applies to {what} at {moment.isoformat()}",
                keys=(MIN_UKC_CODE,),
            )
        if self.ctype.unit == Unit.METRES.value:
            return row.value, row.id
        metres = convert(float(row.value), self.ctype.unit, Unit.METRES)
        return Decimal(repr(metres)), row.id


def min_ukc_type(constraint_types: Iterable[ConstraintType]) -> ConstraintType:
    """The `MIN_UKC_M` constraint type; a length unit is required."""
    found = [t for t in constraint_types if t.code == MIN_UKC_CODE]
    if not found:
        raise ConfigurationError(f"no {MIN_UKC_CODE} constraint type", keys=(MIN_UKC_CODE,))
    ctype = found[0]
    try:
        same = dimension_of(ctype.unit) is dimension_of(Unit.METRES)
    except UnitError as error:
        raise ConfigurationError(f"{MIN_UKC_CODE}: {error}", keys=(MIN_UKC_CODE,)) from error
    if not same:
        raise ConfigurationError(
            f"{MIN_UKC_CODE} is in {ctype.unit}, not a length", keys=(MIN_UKC_CODE,)
        )
    return ctype


def assess_transit(
    vessel: VesselParticulars,
    channel: ChannelParticulars,
    steps: Iterable[WaterStep],
    constraint_types: Iterable[ConstraintType],
    constraints: Iterable[SafetyConstraint],
    scope: AssessmentScope,
    *,
    tide_datum: str,
    current_speed_unit: str,
    thresholds: SquatThresholds,
) -> tuple[StepUkc, ...]:
    """The channel transit, one result per step, in the same order."""
    ordered = _ordered(steps)
    draft = _positive(vessel.arrival_draft, "arrival_draft")
    cb = _positive(vessel.block_coefficient, "block_coefficient")
    beam = _positive(vessel.beam, "beam")
    what = f"channel {channel.id}"
    depth = _positive(channel.depth, f"{what} depth")
    width = _positive(channel.width, f"{what} width")
    speed_limit = _positive(channel.speed_limit_knots, f"{what} speed_limit_knots")
    _same_datum(channel.depth_datum, tide_datum, what)
    _knots(Decimal(0), current_speed_unit)  # an unusable unit fails before any step
    limits = _Limits(constraint_types, constraints)
    transit_scope = replace(scope, berth_id=None)

    results = []
    for step in ordered:
        min_ukc, row_id = limits.at(transit_scope, step.valid_at, what)
        reason: Reason | None
        available: Decimal | None = None
        ukc: float | None = None
        found: SquatResult | None = None
        if step.tide_m is None or step.surge_m is None or step.current_speed is None:
            reason = Reason.MISSING_VALUE
        else:
            available = depth + step.tide_m + step.surge_m
            speed = max(Decimal(0), speed_limit + _knots(step.current_speed, current_speed_unit))
            try:
                found = squat(
                    cb=cb,
                    speed_knots=speed,
                    beam=beam,
                    draft=draft,
                    width=width,
                    available_depth=available,
                    thresholds=thresholds,
                )
            except OutsideSquatRange:
                reason = Reason.OUTSIDE_SQUAT_RANGE
            else:
                ukc = float(available - draft) - found.squat_m
                reason = None if ukc >= float(min_ukc) else Reason.LIMIT_EXCEEDED
        results.append(
            StepUkc(
                step.valid_at,
                Check.TRANSIT,
                channel.id,
                reason,
                available_depth_m=available,
                ukc_m=ukc,
                min_ukc_m=min_ukc,
                safety_constraint_id=row_id,
                squat=found,
            )
        )
    return tuple(results)


def assess_berth(
    vessel: VesselParticulars,
    berth: BerthParticulars,
    steps: Iterable[WaterStep],
    constraint_types: Iterable[ConstraintType],
    constraints: Iterable[SafetyConstraint],
    scope: AssessmentScope,
    *,
    tide_datum: str,
) -> tuple[StepUkc, ...]:
    """One berth alongside, static (no squat): water depth + tide + surge - draft >= MIN_UKC_M.

    Draft is the arrival draft. B2 calls this over a stay `[start, end)` once it is wired.
    """
    ordered = _ordered(steps)
    draft = _positive(vessel.arrival_draft, "arrival_draft")
    what = f"berth {berth.code}"
    depth = _positive(berth.water_depth, f"{what} water_depth")
    _same_datum(berth.depth_datum, tide_datum, what)
    limits = _Limits(constraint_types, constraints)
    berth_scope = replace(scope, berth_id=berth.id)

    results = []
    for step in ordered:
        min_ukc, row_id = limits.at(berth_scope, step.valid_at, what)
        reason: Reason | None = Reason.MISSING_VALUE
        available: Decimal | None = None
        ukc: float | None = None
        if step.tide_m is not None and step.surge_m is not None:
            available = depth + step.tide_m + step.surge_m
            clearance = available - draft
            reason = None if clearance >= min_ukc else Reason.LIMIT_EXCEEDED
            ukc = float(clearance)
        results.append(
            StepUkc(
                step.valid_at,
                Check.BERTH,
                berth.id,
                reason,
                available_depth_m=available,
                ukc_m=ukc,
                min_ukc_m=min_ukc,
                safety_constraint_id=row_id,
            )
        )
    return tuple(results)


def candidate_berths(
    vessel: VesselParticulars, berths: Iterable[BerthParticulars], terminal_id: int
) -> tuple[BerthParticulars, ...]:
    """Berths that may take the vessel at all: ACTIVE, allowed for the terminal, LOA fits."""
    loa = _positive(vessel.loa, "loa")
    return tuple(
        sorted(
            (
                b
                for b in berths
                if b.status == ACTIVE_BERTH
                and terminal_id in b.terminal_ids
                and loa <= b.max_vessel_loa
            ),
            key=lambda b: b.id,
        )
    )


def assess_berths(
    vessel: VesselParticulars,
    berths: Iterable[BerthParticulars],
    steps: Iterable[WaterStep],
    constraint_types: Iterable[ConstraintType],
    constraints: Iterable[SafetyConstraint],
    scope: AssessmentScope,
    *,
    tide_datum: str,
) -> BerthsAssessment:
    """Part 1 berth check: a step is blocked when no candidate berth passes.

    The blocked reason is `NO_CANDIDATE_BERTH` when no berth may take the vessel at all,
    `MISSING_VALUE` when a candidate has no reading at the step, and `LIMIT_EXCEEDED` otherwise.
    """
    ordered = _ordered(steps)
    types = tuple(constraint_types)
    rows = tuple(constraints)
    candidates = candidate_berths(vessel, berths, scope.terminal_id)
    per_berth = {
        b.id: assess_berth(vessel, b, ordered, types, rows, scope, tide_datum=tide_datum)
        for b in candidates
    }
    out = []
    for index, step in enumerate(ordered):
        at_step = [per_berth[b.id][index] for b in candidates]
        passing = tuple(r.subject_id for r in at_step if r.feasible)
        if passing:
            reason = None
        elif not candidates:
            reason = Reason.NO_CANDIDATE_BERTH
        elif any(r.reason is Reason.MISSING_VALUE for r in at_step):
            reason = Reason.MISSING_VALUE
        else:
            reason = Reason.LIMIT_EXCEEDED
        out.append(BerthStep(step.valid_at, passing, reason))
    return BerthsAssessment(
        tuple(b.id for b in candidates), tuple(out), MappingProxyType(per_berth)
    )


class _Stepped(Protocol):
    @property
    def valid_at(self) -> datetime: ...

    @property
    def reason(self) -> Reason | None: ...


def blocked_periods(
    results: Sequence[_Stepped],
    check: Check,
    min_ukc: ConstraintType,
    step_length: timedelta,
) -> tuple[UkcBlockedPeriod, ...]:
    """Merge adjacent blocked steps into periods, one per reason, as in A4.

    Steps are adjacent when their `valid_at` are exactly `step_length` apart. A period ends one
    step after its last step. The limiting constraint type is always `MIN_UKC_M`.
    """
    if step_length <= timedelta(0):
        raise ValueError(f"the step length must be positive, got {step_length}")
    _require_increasing([r.valid_at for r in results], "results")
    periods: list[UkcBlockedPeriod] = []
    start: datetime | None = None
    last: datetime | None = None
    current: Reason | None = None

    def close() -> None:
        if start is not None and last is not None and current is not None:
            periods.append(
                UkcBlockedPeriod(
                    start, last + step_length, check, current, min_ukc.id, min_ukc.code
                )
            )

    for result in results:
        adjacent = last is not None and result.valid_at - last == step_length
        if result.reason is not None and result.reason is current and adjacent:
            last = result.valid_at
            continue
        close()
        start, last, current = (
            (result.valid_at, result.valid_at, result.reason)
            if result.reason is not None
            else (None, result.valid_at, None)
        )
    close()
    return tuple(periods)


def _positive(value: Decimal | None, name: str) -> Decimal:
    if value is None:
        raise ConfigurationError(f"A5 needs {name}, which is missing", keys=(name,))
    if value <= 0:
        raise ConfigurationError(f"A5 needs a positive {name}, got {value}", keys=(name,))
    return value


def _same_datum(depth_datum: str, tide_datum: str, what: str) -> None:
    if depth_datum != tide_datum:
        raise ConfigurationError(
            f"{what} depth is on {depth_datum} but the tide is on {tide_datum}; "
            "they must be the same datum"
        )


def _knots(value: Decimal, unit: str) -> Decimal:
    if unit == Unit.KNOTS.value:
        return value
    try:
        return Decimal(repr(convert(float(value), unit, Unit.KNOTS)))
    except UnitError as error:
        raise ConfigurationError(f"current_speed_unit {unit!r}: {error}") from error


def _ordered(steps: Iterable[WaterStep]) -> tuple[WaterStep, ...]:
    ordered = tuple(steps)
    _require_increasing([s.valid_at for s in ordered], "steps")
    return ordered


def _require_increasing(moments: Sequence[datetime], what: str) -> None:
    for moment in moments:
        require_utc(moment, f"{what} valid_at")
    for earlier, later in zip(moments, moments[1:], strict=False):
        if later <= earlier:
            raise ValueError(f"{what} must be strictly increasing in time: {earlier} then {later}")
