"""Slots, the scoring interface, the cold-start baseline and the peak (AI-047). Pure: no database.

Callers use `CongestionScorer.score(slot, context)` and `DemandForecast.peak(windows | horizon)`.
Both stay the same when a trained model (`SlotModel`) replaces `BaselineModel`.

PROPOSED (AI-007 and AI-047 task decisions, awaiting the AI Team and the Marine Safety Officer):
the baseline formula, `COUNTED_STATUSES`, how a confirmed window maps to one slot, the score with
no ACTIVE berth, and NULL as the peak when there are no windows. A baseline score is a ratio and a
model score is a probability, so the two must not be compared; `method` tells them apart.
"""

import logging
import math
from collections import Counter
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from datetime import UTC, datetime, timedelta
from enum import StrEnum
from typing import Final, Protocol

from common.runtime.logs import log_event
from part1.feasibility.scope import require_utc

FALLBACK_EVENT: Final = "demand_model_fallback"
_EPOCH: Final = datetime(1970, 1, 1, tzinfo=UTC)
_INSTANT: Final = timedelta(microseconds=1)

# Proposed: requests firm enough to be an expected arrival. No project document lists them.
COUNTED_STATUSES: Final = frozenset(
    {
        "PRELIMINARY_APPROVED",
        "CUSTOMS_APPROVED",
        "ENTRY_WINDOW_CONFIRMED",
        "RECOMMENDATION_GENERATED",
        "PLAN_CONFIRMED",
    }
)


class ModelOutputError(ValueError):
    """A model gave arrivals or a score outside what the schema and the contract allow."""


@dataclass(frozen=True)
class Period:
    """A UTC period `[start, end)`: a slot, a feasible window or the horizon."""

    start: datetime
    end: datetime

    def __post_init__(self) -> None:
        require_utc(self.start, "a period's start")
        require_utc(self.end, "a period's end")
        if self.end <= self.start:
            raise ValueError(f"a period must end after it starts: {self.start} to {self.end}")

    def contains(self, moment: datetime) -> bool:
        return self.start <= moment < self.end

    def overlaps(self, other: Period) -> bool:
        return self.start < other.end and other.start < self.end


@dataclass(frozen=True)
class Call:
    """One berthing request. `confirmed_window` only while its confirmation still holds."""

    request_id: int
    status: str
    requested_eta: datetime
    confirmed_window: Period | None = None

    def arrival(self) -> datetime:
        """The ETA, moved to the nearest instant inside the confirmed window if there is one."""
        window = self.confirmed_window
        if window is None:
            return self.requested_eta
        return min(max(self.requested_eta, window.start), window.end - _INSTANT)


@dataclass(frozen=True)
class DemandContext:
    """What is known at `as_of`. New model inputs are added here, so callers don't change."""

    as_of: datetime
    active_berths: int
    calls: tuple[Call, ...]

    def __post_init__(self) -> None:
        require_utc(self.as_of, "as_of")
        if self.active_berths < 0:
            raise ValueError(f"active_berths must not be negative: {self.active_berths}")

    def counted_calls(self) -> list[Call]:
        return [c for c in self.calls if c.status in COUNTED_STATUSES]

    def arrivals_in(self, slot: Period) -> int:
        """Counted calls expected in the slot; each call counts in exactly one slot."""
        return sum(slot.contains(c.arrival()) for c in self.counted_calls())

    def status_counts(self) -> Mapping[str, int]:
        return dict(sorted(Counter(c.status for c in self.calls).items()))


class SlotModel(Protocol):
    """What a trained model provides (AI-102). It reads the context and never writes."""

    def expected_arrivals(self, slot: Period, context: DemandContext) -> float: ...

    def score(self, slot: Period, context: DemandContext) -> float: ...


@dataclass(frozen=True)
class BaselineModel:
    """PROPOSED cold start: min(1, expected arrivals in the slot / ACTIVE berths).

    An empty slot scores 0. Arrivals with no ACTIVE berth score 1.
    """

    def expected_arrivals(self, slot: Period, context: DemandContext) -> float:
        return float(context.arrivals_in(slot))

    def score(self, slot: Period, context: DemandContext) -> float:
        arrivals = context.arrivals_in(slot)
        if arrivals == 0:
            return 0.0
        if context.active_berths == 0:
            return 1.0
        return min(1.0, arrivals / context.active_berths)


class Method(StrEnum):
    """`demand_forecast_slots.method`."""

    AGGREGATION = "AGGREGATION"
    LIGHTGBM = "LIGHTGBM"


@dataclass(frozen=True)
class SlotForecast:
    slot: Period
    expected_arrivals: int
    score: float


@dataclass(frozen=True)
class CongestionScorer:
    """A model with the `method` and version its rows carry (`chk_dfs_method`)."""

    model: SlotModel
    method: Method
    model_version_id: int | None

    def __post_init__(self) -> None:
        if (self.method is Method.LIGHTGBM) != (self.model_version_id is not None):
            raise ValueError(f"{self.method} does not fit model version {self.model_version_id}")

    def score(self, slot: Period, context: DemandContext) -> float:
        """The slot's congestion score in [0, 1]; `ModelOutputError` if the model breaks that."""
        value = float(self.model.score(slot, context))
        if not 0.0 <= value <= 1.0:  # also refuses NaN
            raise ModelOutputError(f"the score must be within 0 and 1, not {value}")
        return value

    def slot_forecast(self, slot: Period, context: DemandContext) -> SlotForecast:
        arrivals = float(self.model.expected_arrivals(slot, context))
        if not (math.isfinite(arrivals) and arrivals >= 0):
            raise ModelOutputError(f"expected arrivals must be 0 or more, not {arrivals}")
        # The column is an integer; half rounds up.
        return SlotForecast(slot, math.floor(arrivals + 0.5), self.score(slot, context))


def baseline_scorer() -> CongestionScorer:
    return CongestionScorer(BaselineModel(), Method.AGGREGATION, None)


@dataclass(frozen=True)
class DemandForecast:
    """The slots of one forecast, all from one method and version."""

    generated_at: datetime
    method: Method
    model_version_id: int | None
    slots: tuple[SlotForecast, ...]

    def peak(self, scope: Period | Sequence[Period]) -> float | None:
        """The highest score of the slots that overlap the horizon (one period) or the windows.

        None with no windows (stored as NULL, DEC-07). A period the slots don't cover is refused:
        a peak over part of it could hide the busy slot.
        """
        periods = [scope] if isinstance(scope, Period) else list(scope)
        for period in periods:
            self._require_covered(period)
        scores = [s.score for s in self.slots if any(s.slot.overlaps(p) for p in periods)]
        return max(scores, default=None)

    def _require_covered(self, period: Period) -> None:
        reached = period.start
        for item in self.slots:  # in time order
            if item.slot.contains(reached):
                reached = item.slot.end
        if reached < period.end:
            raise ValueError(f"{period.start} to {period.end} is not covered by the forecast slots")


def slots_covering(period: Period, length: timedelta) -> tuple[Period, ...]:
    """Every slot that overlaps the period, on a fixed UTC grid.

    The grid doesn't depend on when a run starts, so a forecast and its later outcome name the
    same slot.
    """
    if length <= timedelta(0):
        raise ValueError(f"the slot length must be positive: {length}")
    start = period.start - (period.start - _EPOCH) % length
    slots = []
    while start < period.end:
        slots.append(Period(start, start + length))
        start += length
    return tuple(slots)


def forecast(
    scorer: CongestionScorer, slots: Sequence[Period], context: DemandContext
) -> DemandForecast:
    """Forecast every slot. If a model fails on any of them, the baseline gives all of them.

    A congestion score is advisory, so a bad model is logged and never fails the Part 1 run.
    """
    try:
        return _forecast(scorer, slots, context)
    except Exception:
        if scorer.method is Method.AGGREGATION:
            raise
        log_event(
            logging.ERROR,
            FALLBACK_EVENT,
            {"reason": "MODEL_FAILED", "model_version_id": scorer.model_version_id},
            exc_info=True,
        )
        return _forecast(baseline_scorer(), slots, context)


def _forecast(
    scorer: CongestionScorer, slots: Sequence[Period], context: DemandContext
) -> DemandForecast:
    ordered = sorted(slots, key=lambda slot: slot.start)
    return DemandForecast(
        context.as_of,
        scorer.method,
        scorer.model_version_id,
        tuple(scorer.slot_forecast(slot, context) for slot in ordered),
    )
