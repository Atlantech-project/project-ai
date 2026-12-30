"""One request's horizon, from readings to windows and an outcome (AI-048). Pure: no database.

A4 (`part1.feasibility`) and A5 (`part1.ukc`) check instants. A *step* is the time between two
neighbouring marks of the grid, and the rules here turn instants into steps. They are PROPOSED
(AI-048 task decision D1 to D4), awaiting the AI Team and the Marine Safety Officer:

- D1: every active channel must pass; no active channel is a configuration error.
- D2: hourly readings are interpolated linearly at the marks, only between samples at most the gap
  tolerance apart (AI-043 item 4). Otherwise the reading is missing. Nothing is extrapolated.
- D3: a step is usable only when every check passes at both its ends, and one same berth passes at
  both. Checking only the start could offer a window whose last minutes are over a limit.
- D4: with no window, the outcome is ENV_DATA_UNAVAILABLE when limits alone would leave one, so the
  readings are what is missing; otherwise NO_FEASIBLE_WINDOW.

No limit is changed and no margin is added (I-6, DEC-25). Nothing is allocated (I-2).
"""

from collections import Counter
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from datetime import UTC, datetime, timedelta
from decimal import Decimal
from enum import StrEnum
from itertools import pairwise
from typing import Final

from common.config import ConfigurationError
from part1.demand import Period
from part1.feasibility import (
    AssessmentScope,
    ConstraintType,
    EnvironmentStep,
    SafetyConstraint,
    SeriesUnits,
    assess,
)
from part1.surge.residual import Sample, value_at
from part1.ukc import (
    BerthParticulars,
    BerthsAssessment,
    ChannelParticulars,
    Check,
    Reason,
    SquatThresholds,
    VesselParticulars,
    WaterStep,
    assess_berths,
    assess_transit,
    min_ukc_type,
)

_EPOCH: Final = datetime(1970, 1, 1, tzinfo=UTC)
# `EnvironmentStep` fields read from `environment_forecast_points`; tide and surge come from A2, A3.
FORECAST_SERIES: Final = ("wind_speed", "wind_gust", "visibility", "wave_height", "current_speed")


class Outcome(StrEnum):
    """`part1_runs.outcome`."""

    WINDOWS_FOUND = "WINDOWS_FOUND"
    NO_FEASIBLE_WINDOW = "NO_FEASIBLE_WINDOW"
    ENV_DATA_UNAVAILABLE = "ENV_DATA_UNAVAILABLE"


@dataclass(frozen=True)
class RunInputs:
    """Everything the assessment reads. `steps` holds the readings at each mark of the grid."""

    steps: tuple[EnvironmentStep, ...]
    min_window: timedelta
    units: SeriesUnits
    vessel: VesselParticulars
    channels: tuple[ChannelParticulars, ...]  # the active ones
    berths: tuple[BerthParticulars, ...]
    constraint_types: tuple[ConstraintType, ...]
    constraints: tuple[SafetyConstraint, ...]
    scope: AssessmentScope
    tide_datum: str
    thresholds: SquatThresholds


@dataclass(frozen=True)
class BlockedSpan:
    """A `blocked_periods` row, `[start, end)`. `missing`: the limit could not be checked."""

    start: datetime
    end: datetime
    constraint_type_id: int
    missing: bool


@dataclass(frozen=True)
class Assessment:
    outcome: Outcome
    windows: tuple[Period, ...]
    blocked: tuple[BlockedSpan, ...]
    blocked_steps: Mapping[str, int]  # "<check>:<reason>" -> steps, for the log
    squat_warnings: tuple[str, ...]


@dataclass(frozen=True)
class _Block:
    """One reason a step can't be used."""

    label: str
    constraint_type_id: int
    missing: bool


def time_grid(now: datetime, end: datetime, step: timedelta) -> tuple[datetime, ...]:
    """The fixed UTC marks from the first at or after `now` to the last at or before `end`."""
    if step <= timedelta(0):
        raise ConfigurationError(f"the time step must be positive, not {step}")
    first = now + (_EPOCH - now) % step
    return tuple(first + i * step for i in range((end - first) // step + 1))


def environment_steps(
    moments: Sequence[datetime],
    forecast: Mapping[str, Sequence[Sample]],
    *,
    tide: Sequence[Sample],
    surge: Sequence[Decimal | None],
    max_gap: timedelta,
) -> tuple[EnvironmentStep, ...]:
    """The readings at each mark (D2). `surge` is A3's, already one value per mark."""
    return tuple(
        EnvironmentStep(
            moment,
            tide_m=value_at(tide, moment, max_gap),
            surge_m=surge_m,
            **{name: value_at(forecast.get(name, ()), moment, max_gap) for name in FORECAST_SERIES},
        )
        for moment, surge_m in zip(moments, surge, strict=True)
    )


def assess_run(inputs: RunInputs) -> Assessment:
    if len(inputs.steps) < 2:
        raise ValueError("an assessment needs at least two marks")
    if not inputs.channels:
        raise ConfigurationError("there is no active navigation channel to assess the transit in")
    blocks, warnings = _blocks(inputs)
    windows = _windows(inputs, [not b for b in blocks])
    if windows:
        outcome = Outcome.WINDOWS_FOUND
    elif _windows(inputs, [all(x.missing for x in b) for b in blocks]):
        outcome = Outcome.ENV_DATA_UNAVAILABLE
    else:
        outcome = Outcome.NO_FEASIBLE_WINDOW
    return Assessment(
        outcome,
        windows,
        _spans(inputs, blocks),
        dict(sorted(Counter(label for b in blocks for label in {x.label for x in b}).items())),
        warnings,
    )


def _blocks(inputs: RunInputs) -> tuple[list[set[_Block]], tuple[str, ...]]:
    """What blocks each step, and the squat warnings met on the way."""
    count = len(inputs.steps) - 1
    blocks: list[set[_Block]] = [set() for _ in range(count)]

    results = assess(
        inputs.steps, inputs.constraint_types, inputs.constraints, inputs.scope, inputs.units
    )
    for index, (start, end) in enumerate(pairwise(results)):
        for failure in (*start.failures, *end.failures):
            blocks[index].add(
                _Block(
                    f"{failure.constraint_type_code}:{failure.reason.value}",
                    failure.constraint_type_id,
                    failure.reason.value == Reason.MISSING_VALUE.value,
                )
            )

    ukc_type = min_ukc_type(inputs.constraint_types)

    def add(index: int, check: Check, reason: Reason | None) -> None:
        if reason is not None:
            missing = reason is Reason.MISSING_VALUE
            blocks[index].add(_Block(f"{check.value}:{reason.value}", ukc_type.id, missing))

    water = [WaterStep(s.valid_at, s.tide_m, s.surge_m, s.current_speed) for s in inputs.steps]
    warnings: set[str] = set()
    for channel in inputs.channels:
        transit = assess_transit(
            inputs.vessel,
            channel,
            water,
            inputs.constraint_types,
            inputs.constraints,
            inputs.scope,
            tide_datum=inputs.tide_datum,
            current_speed_unit=inputs.units.current_speed_unit,
            thresholds=inputs.thresholds,
        )
        warnings |= {s.squat.warning for s in transit if s.squat and s.squat.warning}
        for index, (at_start, at_end) in enumerate(pairwise(transit)):
            add(index, Check.TRANSIT, at_start.reason)
            add(index, Check.TRANSIT, at_end.reason)
    berths = assess_berths(
        inputs.vessel,
        inputs.berths,
        water,
        inputs.constraint_types,
        inputs.constraints,
        inputs.scope,
        tide_datum=inputs.tide_datum,
    )
    for index, reason in enumerate(berth_reasons(berths, count)):
        add(index, Check.BERTH, reason)
    return blocks, tuple(sorted(warnings))


def berth_reasons(berths: BerthsAssessment, count: int) -> list[Reason | None]:
    """Per step, why no single candidate berth passes at both its ends; None when one does."""
    if not berths.candidate_berth_ids:
        return [Reason.NO_CANDIDATE_BERTH] * count
    reasons: list[Reason | None] = []
    for index in range(count):
        ends = [{r.reason for r in rows[index : index + 2]} for rows in berths.per_berth.values()]
        if {None} in ends:
            reasons.append(None)
        elif any(found <= {None, Reason.MISSING_VALUE} for found in ends):
            reasons.append(Reason.MISSING_VALUE)
        else:
            reasons.append(Reason.LIMIT_EXCEEDED)
    return reasons


def _windows(inputs: RunInputs, usable: Sequence[bool]) -> tuple[Period, ...]:
    """The runs of usable steps that last at least the minimum window."""
    periods = (_period(inputs, first, last) for first, last in _runs(usable))
    return tuple(p for p in periods if p.end - p.start >= inputs.min_window)


def _spans(inputs: RunInputs, blocks: Sequence[set[_Block]]) -> tuple[BlockedSpan, ...]:
    """One period per constraint type, and per missing or exceeded, for each run of steps."""
    kinds = {(x.constraint_type_id, x.missing) for b in blocks for x in b}
    spans = []
    for type_id, missing in kinds:
        blocked = [
            any((x.constraint_type_id, x.missing) == (type_id, missing) for x in b) for b in blocks
        ]
        for first, last in _runs(blocked):
            period = _period(inputs, first, last)
            spans.append(BlockedSpan(period.start, period.end, type_id, missing))
    return tuple(sorted(spans, key=lambda s: (s.start, s.constraint_type_id, s.missing)))


def _period(inputs: RunInputs, first: int, last: int) -> Period:
    return Period(inputs.steps[first].valid_at, inputs.steps[last].valid_at)


def _runs(flags: Sequence[bool]) -> list[tuple[int, int]]:
    """`[first, last)` index pairs of each run of true flags."""
    runs = []
    start: int | None = None
    for index, flag in enumerate([*flags, False]):
        if flag and start is None:
            start = index
        elif not flag and start is not None:
            runs.append((start, index))
            start = None
    return runs
