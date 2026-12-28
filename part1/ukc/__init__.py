"""A5 under-keel clearance with Barrass squat (AI-045): channel transit and berth, per time step.

The formula, rule order and thresholds are Proposed (AI-045 task decision), awaiting the Marine
Safety Officer / domain reviewer. Heel, trim, water density and wave allowance are not modelled:
they are assumed to be inside `MIN_UKC_M`.
"""

from part1.ukc.assess import (
    assess_berth,
    assess_berths,
    assess_transit,
    blocked_periods,
    candidate_berths,
    min_ukc_type,
)
from part1.ukc.model import (
    MIN_UKC_CODE,
    BerthParticulars,
    BerthsAssessment,
    BerthStep,
    ChannelParticulars,
    Check,
    Reason,
    SquatResult,
    SquatRule,
    SquatThresholds,
    StepUkc,
    UkcBlockedPeriod,
    VesselParticulars,
    WaterStep,
)
from part1.ukc.settings import SQUAT_SETTING_KEYS, squat_thresholds
from part1.ukc.squat import OutsideSquatRange, effective_width, squat

__all__ = [
    "MIN_UKC_CODE",
    "SQUAT_SETTING_KEYS",
    "BerthParticulars",
    "BerthStep",
    "BerthsAssessment",
    "ChannelParticulars",
    "Check",
    "OutsideSquatRange",
    "Reason",
    "SquatResult",
    "SquatRule",
    "SquatThresholds",
    "StepUkc",
    "UkcBlockedPeriod",
    "VesselParticulars",
    "WaterStep",
    "assess_berth",
    "assess_berths",
    "assess_transit",
    "blocked_periods",
    "candidate_berths",
    "effective_width",
    "min_ukc_type",
    "squat",
    "squat_thresholds",
]
