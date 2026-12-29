"""A7 demand and peak congestion (AI-047): slots, the cold-start baseline, the model seam and peaks.

Calls and berth counts are SYNTHETIC, chosen for hand computation.
"""

import logging
from collections.abc import Callable
from datetime import UTC, datetime, timedelta
from decimal import Decimal
from pathlib import Path
from typing import Any

import pytest

from common import registry
from common.config import ConfigurationError, PortSettings
from common.demand_feedback import DemandFeatures
from common.registry import ArtifactStore, ModelKey
from part1.demand import (
    COUNTED_STATUSES,
    SLOT_KEY,
    BaselineModel,
    Call,
    CongestionScorer,
    DemandContext,
    Method,
    Period,
    SlotModel,
    baseline_scorer,
    features_of,
    forecast,
    resolve_scorer,
    slot_length,
    slot_rows,
    slots_covering,
)

T0 = datetime(2026, 12, 28, 6, tzinfo=UTC)
HOUR = timedelta(hours=1)
MINUTE = timedelta(minutes=1)
NO_DB: Any = object()


def call(
    request_id: int,
    eta: datetime,
    window: Period | None = None,
    status: str = "CUSTOMS_APPROVED",
) -> Call:
    return Call(request_id, status, eta, window)


def context(*calls: Call, berths: int = 4) -> DemandContext:
    return DemandContext(as_of=T0, active_berths=berths, calls=calls)


def hours(start: int, end: int) -> Period:
    return Period(T0 + start * HOUR, T0 + end * HOUR)


# Slots


def test_slots_cover_the_period_on_a_grid_that_does_not_move_with_the_run() -> None:
    period = Period(T0 + 20 * MINUTE, T0 + 2 * HOUR + 5 * MINUTE)
    assert slots_covering(period, HOUR) == (hours(0, 1), hours(1, 2), hours(2, 3))


def test_a_period_on_the_grid_gets_no_extra_slot() -> None:
    assert slots_covering(hours(0, 72), HOUR) == tuple(hours(i, i + 1) for i in range(72))


def test_periods_must_be_utc_and_not_empty() -> None:
    with pytest.raises(ValueError, match="UTC"):
        Period(T0.replace(tzinfo=None), T0 + HOUR)
    with pytest.raises(ValueError, match="end after"):
        Period(T0, T0)


def test_the_slot_length_comes_from_port_settings() -> None:
    assert slot_length(PortSettings([(SLOT_KEY, "60", "INT")])) == HOUR
    with pytest.raises(ConfigurationError):
        slot_length(PortSettings([]))
    with pytest.raises(ConfigurationError, match="positive"):
        slot_length(PortSettings([(SLOT_KEY, "0", "INT")]))


# Which slot a call counts in


def test_a_call_without_a_window_counts_in_the_slot_of_its_eta() -> None:
    ctx = context(call(1, T0 + HOUR))  # exactly on the boundary: the later slot
    assert ctx.arrivals_in(hours(0, 1)) == 0
    assert ctx.arrivals_in(hours(1, 2)) == 1


@pytest.mark.parametrize(
    ("eta_hour", "slot_hour"),
    [(0.5, 2), (3.5, 3), (9, 4)],
    ids=["before the window", "inside it", "after it"],
)
def test_a_confirmed_window_counts_once_in_the_slot_nearest_the_eta(
    eta_hour: float, slot_hour: int
) -> None:
    ctx = context(
        call(1, T0 + eta_hour * HOUR, window=hours(2, 5), status="ENTRY_WINDOW_CONFIRMED")
    )
    counted = [i for i in range(12) if ctx.arrivals_in(hours(i, i + 1))]
    assert counted == [slot_hour]


def test_only_the_counted_statuses_count() -> None:
    assert COUNTED_STATUSES == {
        "PRELIMINARY_APPROVED",
        "CUSTOMS_APPROVED",
        "ENTRY_WINDOW_CONFIRMED",
        "RECOMMENDATION_GENERATED",
        "PLAN_CONFIRMED",
    }
    ctx = context(call(1, T0, status="SUBMITTED"), call(2, T0, status="PLAN_CONFIRMED"))
    assert ctx.arrivals_in(hours(0, 1)) == 1
    assert ctx.status_counts() == {"PLAN_CONFIRMED": 1, "SUBMITTED": 1}


# Baseline (Proposed): min(1, expected arrivals in the slot / ACTIVE berths)


def test_an_empty_slot_scores_zero() -> None:
    assert baseline_scorer().score(hours(0, 1), context()) == 0.0
    assert baseline_scorer().score(hours(0, 1), context(berths=0)) == 0.0


@pytest.mark.parametrize(("arrivals", "berths", "score"), [(1, 4, 0.25), (4, 4, 1.0), (9, 4, 1.0)])
def test_the_baseline_is_arrivals_over_active_berths_capped_at_one(
    arrivals: int, berths: int, score: float
) -> None:
    ctx = context(*(call(i, T0) for i in range(arrivals)), berths=berths)
    assert baseline_scorer().score(hours(0, 1), ctx) == score


def test_arrivals_with_no_active_berth_score_one() -> None:
    assert baseline_scorer().score(hours(0, 1), context(call(1, T0), berths=0)) == 1.0


# Peak, by hand: 4 ACTIVE berths; slot 0 has 1 call (0.25), slot 1 none (0), slot 2 three (0.75),
# slot 3 two (0.5).


def by_hand() -> DemandContext:
    etas = [0, 2, 2, 2, 3]
    calls = [call(i, T0 + hour * HOUR + 10 * MINUTE) for i, hour in enumerate(etas)]
    windowed = call(9, T0, window=hours(3, 4), status="PLAN_CONFIRMED")
    return context(*calls, windowed)


def test_peak_matches_the_hand_computation() -> None:
    result = forecast(baseline_scorer(), slots_covering(hours(0, 4), HOUR), by_hand())
    assert [s.score for s in result.slots] == [0.25, 0.0, 0.75, 0.5]
    assert [s.expected_arrivals for s in result.slots] == [1, 0, 3, 2]
    assert result.peak(hours(0, 4)) == 0.75  # the whole horizon
    assert result.peak([hours(0, 2)]) == 0.25  # one window
    assert result.peak([hours(0, 1), hours(3, 4)]) == 0.5  # windows around the busy slot
    # A window that only touches part of the busy slot still counts it.
    assert result.peak([Period(T0 + HOUR, T0 + 2 * HOUR + MINUTE)]) == 0.75


def test_no_windows_give_no_peak() -> None:
    result = forecast(baseline_scorer(), slots_covering(hours(0, 4), HOUR), by_hand())
    assert result.peak([]) is None


def test_a_peak_outside_the_forecast_slots_is_refused() -> None:
    result = forecast(baseline_scorer(), slots_covering(hours(0, 4), HOUR), by_hand())
    with pytest.raises(ValueError, match="not covered"):
        result.peak([hours(3, 6)])


# Rows


def test_baseline_rows_are_aggregation_without_a_model_version() -> None:
    result = forecast(baseline_scorer(), (hours(0, 1),), context(call(1, T0), berths=3))
    assert slot_rows(result) == [
        {
            "generated_at": T0,
            "slot_start": T0,
            "slot_end": T0 + HOUR,
            "expected_arrivals": 1,
            "congestion_score": Decimal("0.333"),
            "method": "AGGREGATION",
            "model_version_id": None,
        }
    ]


# The model seam


class FixedModel:
    def __init__(self, arrivals: float = 2.5, score: float = 0.9) -> None:
        self.arrivals, self.value = arrivals, score

    def expected_arrivals(self, slot: Period, context: DemandContext) -> float:
        return self.arrivals

    def score(self, slot: Period, context: DemandContext) -> float:
        return self.value


def model_scorer(model: SlotModel) -> CongestionScorer:
    return CongestionScorer(model, Method.LIGHTGBM, 7)


def test_a_trained_model_replaces_the_baseline_without_changing_the_caller() -> None:
    result = forecast(model_scorer(FixedModel()), (hours(0, 1),), by_hand())
    (row,) = slot_rows(result)
    assert (row["method"], row["model_version_id"]) == ("LIGHTGBM", 7)
    assert (row["expected_arrivals"], row["congestion_score"]) == (3, Decimal("0.900"))
    assert result.peak([hours(0, 1)]) == 0.9


def test_a_method_and_its_version_must_agree() -> None:
    with pytest.raises(ValueError, match="model version"):
        CongestionScorer(BaselineModel(), Method.AGGREGATION, 7)
    with pytest.raises(ValueError, match="model version"):
        CongestionScorer(FixedModel(), Method.LIGHTGBM, None)


class RaisingModel(FixedModel):
    def score(self, slot: Period, context: DemandContext) -> float:
        raise RuntimeError("broken model")


class BadLaterModel(FixedModel):
    def score(self, slot: Period, context: DemandContext) -> float:
        return 0.9 if slot.start == T0 else 1.5


@pytest.mark.parametrize(
    "model",
    [
        FixedModel(score=1.01),
        FixedModel(score=-0.01),
        FixedModel(score=float("nan")),
        FixedModel(arrivals=-1),
        FixedModel(arrivals=float("inf")),
        RaisingModel(),
        BadLaterModel(),
    ],
    ids=["above 1", "below 0", "nan", "negative arrivals", "infinite", "raises", "bad later slot"],
)
def test_a_failing_model_falls_back_for_every_slot_and_is_logged(
    model: SlotModel, caplog: pytest.LogCaptureFixture
) -> None:
    slots = slots_covering(hours(0, 4), HOUR)
    with caplog.at_level(logging.ERROR, logger="common.runtime"):
        result = forecast(model_scorer(model), slots, by_hand())
    assert result == forecast(baseline_scorer(), slots, by_hand())  # never a mix of methods
    assert [r.getMessage() for r in caplog.records] == ["demand_model_fallback"]


class _Rows:
    def __init__(self, rows: list[dict[str, Any]]) -> None:
        self._rows = rows

    def execute(self, _statement: object) -> _Rows:
        return self

    def mappings(self) -> list[dict[str, Any]]:
        return self._rows


def champion(monkeypatch: pytest.MonkeyPatch, store: ArtifactStore, data: bytes | None) -> None:
    path = store.path_for(ModelKey.M3_DEMAND_FORECAST, 1, "0" * 64)
    if data is not None:
        store.save(path, data)
    row = {
        "id": 7,
        "version_no": 1,
        "status": "CHAMPION",
        "artifact_path": path,
        "artifact_sha256": None,
        "trained_at": T0,
        "deployed_at": T0,
    }
    monkeypatch.setattr(registry, "core_of", lambda _connection: _Rows([row]))


def test_the_champion_is_loaded_through_the_loader(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    store = ArtifactStore(tmp_path)
    champion(monkeypatch, store, b"0.4")
    scorer = resolve_scorer(NO_DB, store, lambda data: FixedModel(score=float(data)))
    assert (scorer.method, scorer.model_version_id) == (Method.LIGHTGBM, 7)
    assert scorer.score(hours(0, 1), context()) == 0.4


def test_without_a_champion_the_baseline_is_used(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    monkeypatch.setattr(registry, "core_of", lambda _connection: _Rows([]))
    assert resolve_scorer(NO_DB, ArtifactStore(tmp_path)) == baseline_scorer()


def _refusing_loader(data: bytes) -> SlotModel:
    raise ValueError("not a model")


@pytest.mark.parametrize(
    ("data", "loader"),
    [(None, FixedModel), (b"x", None), (b"x", _refusing_loader)],
    ids=["artefact missing", "no loader yet", "loader refuses it"],
)
def test_an_unusable_champion_falls_back_to_the_baseline(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
    caplog: pytest.LogCaptureFixture,
    data: bytes | None,
    loader: Callable[[bytes], SlotModel] | None,
) -> None:
    store = ArtifactStore(tmp_path)
    champion(monkeypatch, store, data)
    with caplog.at_level(logging.ERROR, logger="common.runtime"):
        assert resolve_scorer(NO_DB, store, loader) == baseline_scorer()
    assert len(caplog.records) == 1


# The features Part 1 captures for the feedback loop


def test_features_are_the_slot_inputs_known_at_forecast_time() -> None:
    moved = call(2, T0, window=hours(2, 4), status="PLAN_CONFIRMED")  # ETA slot 0, window slot 2
    ctx = context(call(1, T0 + 2 * HOUR), moved, call(3, T0 + 2 * HOUR, status="SUBMITTED"))
    features = features_of(hours(2, 3), ctx)
    assert features == DemandFeatures(
        arrivals_by_requested_eta=1,
        arrivals_by_confirmed_window=1,
        active_berths=4,
        requests_by_status={"CUSTOMS_APPROVED": 1, "PLAN_CONFIRMED": 1, "SUBMITTED": 1},
        lead_minutes=120,
    )
