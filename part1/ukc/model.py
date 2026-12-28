"""A5 data: the particulars and water levels the UKC checks read, and the results (AI-045).

The inputs mirror `berthing_requests` (`arrival_draft`, `block_coefficient`), `vessels` (`beam`,
`loa`), `navigation_channels`, `berths` and the per-step tide (A2), surge (A3) and current
(`environment_forecast_points.current_speed`). Values stay `Decimal`, as the database returns them;
every datetime is timezone-aware UTC. A `None` particular means the column was NULL or not read.

The formula, the rule order and the thresholds are **Proposed** (AI-045 task decision), awaiting
the Marine Safety Officer / domain reviewer.
"""

from collections.abc import Mapping
from dataclasses import dataclass
from datetime import datetime
from decimal import Decimal
from enum import StrEnum

from common.config import ConfigurationError

MIN_UKC_CODE = "MIN_UKC_M"


class Check(StrEnum):
    """Which A5 check a result belongs to."""

    TRANSIT = "TRANSIT"  # the channel transit, with squat
    BERTH = "BERTH"  # alongside, static, no squat


class Reason(StrEnum):
    """Why a step is blocked. The limiting factor is always `MIN_UKC_M`."""

    LIMIT_EXCEEDED = "LIMIT_EXCEEDED"  # UKC below the minimum
    MISSING_VALUE = "MISSING_VALUE"  # no tide, surge or current reading at the step
    OUTSIDE_SQUAT_RANGE = "OUTSIDE_SQUAT_RANGE"  # rule 2: H/T or blockage outside the model
    NO_CANDIDATE_BERTH = "NO_CANDIDATE_BERTH"  # Part 1: no berth may take the vessel at all


class SquatRule(StrEnum):
    """The squat formula a step used (rules 3 to 6 of the AI-045 task decision)."""

    CB_OUT_OF_RANGE = "CB_OUT_OF_RANGE"  # rule 3: Cb * V^2 / 50, with a warning
    OPEN_WATER = "OPEN_WATER"  # rule 4: Cb * V^2 / 100
    DEEP_WATER_CONFINED = "DEEP_WATER_CONFINED"  # rule 5: Cb * V^2 / 50, with a warning
    GENERAL = "GENERAL"  # rule 6: Cb * S^0.81 * V^2.08 / 20


@dataclass(frozen=True)
class VesselParticulars:
    """This call's vessel: draft and Cb from `berthing_requests`, beam and LOA from `vessels`."""

    arrival_draft: Decimal | None  # T, metres
    block_coefficient: Decimal | None  # Cb
    beam: Decimal | None  # B, metres
    loa: Decimal | None  # metres; only for the Part 1 candidate-berth filter


@dataclass(frozen=True)
class ChannelParticulars:
    """A `navigation_channels` row."""

    id: int
    depth: Decimal | None  # controlling charted depth, metres below `depth_datum`
    depth_datum: str
    width: Decimal | None  # metres
    speed_limit_knots: Decimal | None  # worst-case speed (column note)


@dataclass(frozen=True)
class BerthParticulars:
    """A `berths` row, with the terminals the berth is allowed for."""

    id: int
    code: str
    water_depth: Decimal | None  # metres below `depth_datum`
    depth_datum: str
    status: str  # ACTIVE / MAINTENANCE / INACTIVE
    max_vessel_loa: Decimal
    terminal_ids: frozenset[int]


@dataclass(frozen=True)
class WaterStep:
    """One time step: tide (A2, on the tide datum), surge (A3) and current speed."""

    valid_at: datetime
    tide_m: Decimal | None
    surge_m: Decimal | None
    current_speed: Decimal | None = None  # in the forecast run's `current_speed_unit`


@dataclass(frozen=True)
class SquatThresholds:
    """The six squat-model bounds (DEC-30 TR-26, Proposed), read from `port_settings`."""

    min_depth_draft_ratio: Decimal  # rule 2: H/T below it is blocked (1.1)
    open_water_depth_draft_ratio: Decimal  # rule 5: H/T above it uses /50 (1.4)
    open_water_blockage: Decimal  # rule 4: S below it uses /100 (0.10)
    max_blockage: Decimal  # rule 2: S above it is blocked (0.25)
    cb_min: Decimal  # rule 3 (0.5)
    cb_max: Decimal  # rule 3 (0.85)

    def __post_init__(self) -> None:
        problems = []
        if not self.min_depth_draft_ratio > 1:
            problems.append("the minimum H/T must be above 1")
        if not self.open_water_depth_draft_ratio > self.min_depth_draft_ratio:
            problems.append("the open-water H/T must be above the minimum H/T")
        if not 0 < self.open_water_blockage < self.max_blockage < 1:
            problems.append("blockage bounds must satisfy 0 < open water < maximum < 1")
        if not 0 < self.cb_min < self.cb_max < 1:
            problems.append("Cb bounds must satisfy 0 < minimum < maximum < 1")
        if problems:
            raise ConfigurationError(f"squat thresholds: {'; '.join(problems)}")


@dataclass(frozen=True)
class SquatResult:
    """How the squat at one step was found. Ratios are dimensionless; widths and squat metres."""

    rule: SquatRule
    squat_m: float
    speed_knots: Decimal  # V, speed through water
    effective_width: Decimal  # W_eff = min(W, F_B)
    blockage: Decimal  # S
    depth_draft_ratio: Decimal  # H/T
    warning: str | None = None


@dataclass(frozen=True)
class StepUkc:
    """One check at one step for one channel or berth. `reason` None = the step passes."""

    valid_at: datetime
    check: Check
    subject_id: int  # the channel id (TRANSIT) or berth id (BERTH)
    reason: Reason | None
    available_depth_m: Decimal | None  # H; None when a reading is missing
    ukc_m: float | None  # None when missing or outside the squat range
    min_ukc_m: Decimal  # the strictest applicable `MIN_UKC_M`, in metres
    safety_constraint_id: int
    squat: SquatResult | None = None  # TRANSIT only; None when not computed

    @property
    def feasible(self) -> bool:
        return self.reason is None


@dataclass(frozen=True)
class BerthStep:
    """Part 1, one step: the candidate berths that pass. Blocked when none does."""

    valid_at: datetime
    passing_berth_ids: tuple[int, ...]
    reason: Reason | None

    @property
    def feasible(self) -> bool:
        return self.reason is None


@dataclass(frozen=True)
class BerthsAssessment:
    """Part 1 berth check: per step overall, and every candidate berth's own steps."""

    candidate_berth_ids: tuple[int, ...]
    steps: tuple[BerthStep, ...]
    per_berth: Mapping[int, tuple[StepUkc, ...]]  # read-only (`MappingProxyType`)


@dataclass(frozen=True)
class UkcBlockedPeriod:
    """Adjacent blocked steps of one check and one reason, as `[start, end)`.

    `constraint_type_id` is the `MIN_UKC_M` type: the `blocked_periods.limiting_constraint_type_id`.
    """

    start: datetime
    end: datetime
    check: Check
    reason: Reason
    constraint_type_id: int
    constraint_type_code: str
