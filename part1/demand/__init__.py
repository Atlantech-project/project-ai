"""A7 demand and peak congestion (AI-047): arrivals and a 0-1 score per slot, and their peak.

The score's real implementation is a trained model (AI-007 task decision, Proposed). Until one is
CHAMPION, the Proposed cold-start baseline runs behind the same interface.
"""

from part1.demand.model import (
    COUNTED_STATUSES,
    BaselineModel,
    Call,
    CongestionScorer,
    DemandContext,
    DemandForecast,
    Method,
    ModelOutputError,
    Period,
    SlotForecast,
    SlotModel,
    baseline_scorer,
    forecast,
    slots_covering,
)
from part1.demand.store import (
    SLOT_KEY,
    ModelLoader,
    features_of,
    read_context,
    resolve_scorer,
    slot_length,
    slot_rows,
)

__all__ = [
    "COUNTED_STATUSES",
    "SLOT_KEY",
    "BaselineModel",
    "Call",
    "CongestionScorer",
    "DemandContext",
    "DemandForecast",
    "Method",
    "ModelLoader",
    "ModelOutputError",
    "Period",
    "SlotForecast",
    "SlotModel",
    "baseline_scorer",
    "features_of",
    "forecast",
    "read_context",
    "resolve_scorer",
    "slot_length",
    "slot_rows",
    "slots_covering",
]
