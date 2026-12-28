"""The demand model's feedback contract (AI-047; AI-007 task decision). PROPOSED.

Two append-only records join a forecast to what happened:

- `FeatureSnapshot` (Part 1): a slot's inputs as known when it was forecast. It must be stored
  then, because `berthing_requests.requested_eta` keeps no history a worker can read; features
  rebuilt later would leak what was learned afterwards.
- `SlotOutcome` (Part 3): the slot's realised arrivals, once late offline events have settled.

Neither table exists yet: `as_row` gives the columns of the CT-17 proposal, and nothing writes them
until the Backend Team approves it. Realised-arrival history needs no snapshot: at training time it
is read from outcomes with `observed_at` at or before `captured_at`.
"""

import json
from collections.abc import Iterable, Mapping
from dataclasses import asdict, dataclass
from datetime import datetime, timedelta
from typing import Final

FEATURE_SCHEMA_VERSION: Final = 1
LABEL_RULE_VERSION: Final = 1
SETTLE_TIME: Final = timedelta(hours=24)  # Proposed: how long late offline events may take


def _require_aware(**moments: datetime) -> None:
    for name, value in moments.items():
        if value.utcoffset() is None:
            raise ValueError(f"{name} must be timezone-aware: {value.isoformat()}")


@dataclass(frozen=True)
class DemandFeatures:
    """One slot's inputs. A change of fields or meaning raises `FEATURE_SCHEMA_VERSION`."""

    arrivals_by_requested_eta: int
    arrivals_by_confirmed_window: int
    active_berths: int
    requests_by_status: Mapping[str, int]  # open requests of the whole horizon
    lead_minutes: int  # from the forecast to the slot start; negative once the slot has begun

    def __post_init__(self) -> None:
        counts = (
            self.arrivals_by_requested_eta,
            self.arrivals_by_confirmed_window,
            self.active_berths,
            *self.requests_by_status.values(),
        )
        if min(counts) < 0:
            raise ValueError(f"a feature count is negative: {self}")


@dataclass(frozen=True)
class FeatureSnapshot:
    demand_forecast_slot_id: int  # gives the slot, the prediction, the method and the version
    captured_at: datetime
    features: DemandFeatures

    def __post_init__(self) -> None:
        _require_aware(captured_at=self.captured_at)

    def as_row(self) -> dict[str, object]:
        return {
            "demand_forecast_slot_id": self.demand_forecast_slot_id,
            "captured_at": self.captured_at,
            "feature_schema_version": FEATURE_SCHEMA_VERSION,
            "features": json.dumps(asdict(self.features), sort_keys=True),
        }


@dataclass(frozen=True)
class ArrivalEvent:
    """A call's reported start: its PILOT / STARTED, else its BERTH / STARTED (Proposed proxy).

    The system records no arrival time. Both happen after any waiting, so queues are
    under-measured. `trusted` is `clock_skew_suspect = 0` (UML rule 8).
    """

    request_id: int
    reported_at: datetime
    trusted: bool

    def __post_init__(self) -> None:
        _require_aware(reported_at=self.reported_at)


@dataclass(frozen=True)
class SlotOutcome:
    slot_start: datetime
    slot_end: datetime
    observed_at: datetime
    actual_arrivals: int
    excluded_untrusted_count: int

    @property
    def is_complete(self) -> bool:
        """False when an arrival was lost to the clock-skew rule: the slot must not train."""
        return self.excluded_untrusted_count == 0

    def as_row(self) -> dict[str, object]:
        return {
            "slot_start": self.slot_start,
            "slot_end": self.slot_end,
            "observed_at": self.observed_at,
            "label_rule_version": LABEL_RULE_VERSION,
            "actual_arrivals": self.actual_arrivals,
            "excluded_untrusted_count": self.excluded_untrusted_count,
            "is_complete": self.is_complete,
        }


def slot_outcome(
    slot_start: datetime,
    slot_end: datetime,
    events: Iterable[ArrivalEvent],
    observed_at: datetime,
) -> SlotOutcome:
    """The realised arrivals of `[slot_start, slot_end)`.

    A call counts once, at its earliest trusted event. A call with only suspect events in the slot
    is never counted; it makes the slot incomplete. Pass each call's earlier events too, so a call
    that arrived in an earlier slot isn't counted again here.
    """
    _require_aware(slot_start=slot_start, slot_end=slot_end, observed_at=observed_at)
    if slot_end <= slot_start:
        raise ValueError(f"the slot must end after it starts: {slot_start} to {slot_end}")
    if observed_at < slot_end + SETTLE_TIME:
        raise ValueError(f"the slot is not settled before {slot_end + SETTLE_TIME}")
    arrived: dict[int, datetime] = {}
    suspect: set[int] = set()
    for event in events:
        if event.trusted:
            known = arrived.get(event.request_id, event.reported_at)
            arrived[event.request_id] = min(known, event.reported_at)
        elif slot_start <= event.reported_at < slot_end:
            suspect.add(event.request_id)
    return SlotOutcome(
        slot_start,
        slot_end,
        observed_at,
        actual_arrivals=sum(slot_start <= at < slot_end for at in arrived.values()),
        excluded_untrusted_count=len(suspect - arrived.keys()),
    )
