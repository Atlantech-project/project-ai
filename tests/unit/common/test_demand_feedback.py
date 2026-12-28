"""The demand feedback contract (AI-047, Proposed): what the loop stores and which slots train."""

import json
from datetime import UTC, datetime, timedelta

import pytest

from common.demand_feedback import (
    FEATURE_SCHEMA_VERSION,
    LABEL_RULE_VERSION,
    SETTLE_TIME,
    ArrivalEvent,
    DemandFeatures,
    FeatureSnapshot,
    SlotOutcome,
    slot_outcome,
)

T0 = datetime(2026, 12, 28, 6, tzinfo=UTC)
HOUR = timedelta(hours=1)
SETTLED = T0 + HOUR + SETTLE_TIME


def features(**changes: object) -> DemandFeatures:
    values: dict[str, object] = {
        "arrivals_by_requested_eta": 2,
        "arrivals_by_confirmed_window": 1,
        "active_berths": 5,
        "requests_by_status": {"CUSTOMS_APPROVED": 3},
        "lead_minutes": 120,
    }
    return DemandFeatures(**(values | changes))  # type: ignore[arg-type]


def test_a_snapshot_is_the_row_the_loop_stores() -> None:
    row = FeatureSnapshot(41, T0, features()).as_row()
    assert row["demand_forecast_slot_id"] == 41
    assert row["captured_at"] == T0
    assert row["feature_schema_version"] == FEATURE_SCHEMA_VERSION
    assert json.loads(str(row["features"])) == {
        "arrivals_by_requested_eta": 2,
        "arrivals_by_confirmed_window": 1,
        "active_berths": 5,
        "requests_by_status": {"CUSTOMS_APPROVED": 3},
        "lead_minutes": 120,
    }


def test_negative_counts_and_naive_times_are_refused() -> None:
    with pytest.raises(ValueError, match="negative"):
        features(active_berths=-1)
    with pytest.raises(ValueError, match="negative"):
        features(requests_by_status={"SUBMITTED": -1})
    with pytest.raises(ValueError, match="timezone-aware"):
        FeatureSnapshot(1, T0.replace(tzinfo=None), features())


def outcome(*events: ArrivalEvent, observed_at: datetime = SETTLED) -> SlotOutcome:
    return slot_outcome(T0, T0 + HOUR, events, observed_at)


def test_an_outcome_counts_each_call_once_at_its_earliest_trusted_start() -> None:
    result = outcome(
        ArrivalEvent(1, T0, trusted=True),
        ArrivalEvent(1, T0 + timedelta(minutes=30), trusted=True),  # later start of the same call
        ArrivalEvent(2, T0 + timedelta(minutes=59), trusted=True),
        ArrivalEvent(3, T0 + HOUR, trusted=True),  # the next slot
        ArrivalEvent(4, T0 - timedelta(minutes=1), trusted=True),  # arrived in the slot before
        ArrivalEvent(4, T0 + timedelta(minutes=5), trusted=True),
    )
    assert result.actual_arrivals == 2
    assert (result.excluded_untrusted_count, result.is_complete) == (0, True)
    assert result.as_row() == {
        "slot_start": T0,
        "slot_end": T0 + HOUR,
        "observed_at": SETTLED,
        "label_rule_version": LABEL_RULE_VERSION,
        "actual_arrivals": 2,
        "excluded_untrusted_count": 0,
        "is_complete": True,
    }


def test_an_empty_slot_is_a_complete_zero() -> None:
    result = outcome()
    assert (result.actual_arrivals, result.is_complete) == (0, True)


def test_a_suspect_arrival_is_never_counted_and_makes_the_slot_incomplete() -> None:
    result = outcome(ArrivalEvent(1, T0, trusted=True), ArrivalEvent(2, T0, trusted=False))
    assert result.actual_arrivals == 1
    assert (result.excluded_untrusted_count, result.is_complete) == (1, False)


def test_a_suspect_event_of_a_call_with_a_trusted_start_loses_nothing() -> None:
    result = outcome(ArrivalEvent(1, T0, trusted=True), ArrivalEvent(1, T0, trusted=False))
    assert (result.actual_arrivals, result.is_complete) == (1, True)


def test_a_slot_is_not_labelled_before_late_events_can_arrive() -> None:
    with pytest.raises(ValueError, match="not settled"):
        outcome(observed_at=SETTLED - timedelta(seconds=1))
