"""A7's edges (AI-047): the settings, the open requests and berths, the champion, and the rows.

Reads only; `slot_rows` gives the `demand_forecast_slots` rows, which AI-048 writes in the run's
own transaction. The model format is AI-102's: it passes a `ModelLoader` that turns the verified
artefact into a `SlotModel`. Until then there is no loader and the baseline runs.
"""

import logging
from collections.abc import Callable, Sequence
from datetime import UTC, datetime, timedelta
from decimal import ROUND_HALF_EVEN, Decimal
from typing import Final

import sqlalchemy as sa

from common.config import ConfigurationError, PortSettings
from common.db.connection import core_of
from common.db.tables import BERTHING_REQUESTS, BERTHS, ENTRY_WINDOW_PROPOSALS, FEASIBLE_WINDOWS
from common.demand_feedback import DemandFeatures
from common.registry import ArtifactStore, ModelKey, NoChampion, resolve_champion
from common.runtime.logs import log_event
from common.runtime.runs import Connection
from part1.demand.model import (
    COUNTED_STATUSES,
    FALLBACK_EVENT,
    Call,
    CongestionScorer,
    DemandContext,
    DemandForecast,
    Method,
    Period,
    SlotModel,
    baseline_scorer,
)

SLOT_KEY: Final = "demand_slot_minutes"  # DEC-24
_THOUSANDTH: Final = Decimal("0.001")  # `decimal(4,3)`

# Not counted as arrivals, but read so a model and the feedback see how many are waiting (Proposed).
_UNDECIDED_STATUSES: Final = frozenset({"SUBMITTED", "NEEDS_REVISION"})
# A reopened request is CUSTOMS_APPROVED again, so its earlier window no longer holds.
_WINDOW_STATUSES: Final = frozenset(
    {"ENTRY_WINDOW_CONFIRMED", "RECOMMENDATION_GENERATED", "PLAN_CONFIRMED"}
)

ModelLoader = Callable[[bytes], SlotModel]


def slot_length(settings: PortSettings) -> timedelta:
    minutes = settings.get_int(SLOT_KEY)
    if minutes <= 0:
        raise ConfigurationError(f"{SLOT_KEY} must be positive, not {minutes}", [SLOT_KEY])
    return timedelta(minutes=minutes)


def resolve_scorer(
    connection: Connection, store: ArtifactStore, loader: ModelLoader | None = None
) -> CongestionScorer:
    """The CHAMPION demand model, or the baseline when there is none or it can't be used."""
    champion = resolve_champion(connection, ModelKey.M3_DEMAND_FORECAST, store)
    if isinstance(champion, NoChampion):
        return baseline_scorer()  # already logged by the registry
    version_id = champion.version.id
    if loader is None:
        fields = {"reason": "NO_LOADER", "model_version_id": version_id}
        log_event(logging.ERROR, FALLBACK_EVENT, fields)
        return baseline_scorer()
    try:
        return CongestionScorer(loader(champion.artifact), Method.LIGHTGBM, version_id)
    except Exception:
        fields = {"reason": "LOAD_FAILED", "model_version_id": version_id}
        log_event(logging.ERROR, FALLBACK_EVENT, fields, exc_info=True)
        return baseline_scorer()


def read_context(
    connection: Connection,
    slots: Sequence[Period],
    *,
    as_of: datetime,
    exclude_request_id: int | None = None,
) -> DemandContext:
    """ACTIVE berths, and the open requests expected in the slots to forecast.

    The slots, not the horizon, set the range: the first and last slot usually reach past the
    horizon, and a call due anywhere in them counts. A request belongs to the range by its
    confirmed window, or by its ETA while it has none.
    `exclude_request_id` is the request being assessed: its own arrival isn't congestion to it.
    """
    if not slots:
        raise ValueError("no slots to forecast")
    start, end = min(s.start for s in slots), max(s.end for s in slots)
    core = core_of(connection)
    r, p, w = BERTHING_REQUESTS, ENTRY_WINDOW_PROPOSALS, FEASIBLE_WINDOWS
    confirmed = p.join(w, p.c.confirmed_window_id == w.c.id)
    statement = (
        sa.select(r.c.id, r.c.status, r.c.requested_eta, w.c.window_start, w.c.window_end)
        .select_from(
            r.outerjoin(
                confirmed,
                sa.and_(
                    p.c.berthing_request_id == r.c.id,
                    p.c.status == "CONFIRMED",
                    r.c.status.in_(sorted(_WINDOW_STATUSES)),
                ),
            )
        )
        .where(
            r.c.status.in_(sorted(COUNTED_STATUSES | _UNDECIDED_STATUSES)),
            sa.or_(
                sa.and_(
                    w.c.id.is_(None),
                    r.c.requested_eta >= start,
                    r.c.requested_eta < end,
                ),
                sa.and_(w.c.window_start < end, w.c.window_end > start),
            ),
        )
        .order_by(r.c.id)
    )
    if exclude_request_id is not None:
        statement = statement.where(r.c.id != exclude_request_id)
    calls = tuple(
        Call(
            row.id,
            row.status,
            _utc(row.requested_eta),
            None
            if row.window_start is None
            else Period(_utc(row.window_start), _utc(row.window_end)),
        )
        for row in core.execute(statement)
    )
    berths = core.execute(
        sa.select(sa.func.count()).select_from(BERTHS).where(BERTHS.c.status == "ACTIVE")
    ).scalar_one()
    return DemandContext(as_of=as_of, active_berths=int(berths), calls=calls)


def _utc(value: datetime) -> datetime:
    return value if value.utcoffset() is not None else value.replace(tzinfo=UTC)


def slot_rows(forecast: DemandForecast) -> list[dict[str, object]]:
    """The `demand_forecast_slots` rows of a forecast."""
    return [
        {
            "generated_at": forecast.generated_at,
            "slot_start": item.slot.start,
            "slot_end": item.slot.end,
            "expected_arrivals": item.expected_arrivals,
            "congestion_score": Decimal(str(item.score)).quantize(_THOUSANDTH, ROUND_HALF_EVEN),
            "method": forecast.method.value,
            "model_version_id": forecast.model_version_id,
        }
        for item in forecast.slots
    ]


def features_of(slot: Period, context: DemandContext) -> DemandFeatures:
    """The slot's features as known at `context.as_of`, for the feedback snapshot."""
    counted = context.counted_calls()
    return DemandFeatures(
        arrivals_by_requested_eta=sum(slot.contains(c.requested_eta) for c in counted),
        arrivals_by_confirmed_window=sum(
            slot.contains(c.arrival()) for c in counted if c.confirmed_window is not None
        ),
        active_berths=context.active_berths,
        requests_by_status=context.status_counts(),
        lead_minutes=int((slot.start - context.as_of) / timedelta(minutes=1)),
    )
