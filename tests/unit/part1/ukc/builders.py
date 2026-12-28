"""SYNTHETIC builders for the A5 tests (AI-045).

Every particular, water level and limit here is made up for the tests. None is a real vessel,
channel or operating limit, and the `MIN_UKC_M` rows are not a proposal for the
`safety_constraints` defaults (DEC-30 TR-10, DEFERRED). The thresholds are the Proposed AI-045
values, passed in as the code reads them from `port_settings`.
"""

import json
from datetime import UTC, datetime, timedelta
from decimal import Decimal
from itertools import count
from pathlib import Path
from typing import Any, Final

from part1.feasibility import (
    AssessmentScope,
    Category,
    Comparator,
    ConstraintType,
    SafetyConstraint,
)
from part1.ukc import (
    BerthParticulars,
    ChannelParticulars,
    SquatThresholds,
    VesselParticulars,
    WaterStep,
)

T0: Final = datetime(2026, 1, 5, tzinfo=UTC)
STEP: Final = timedelta(minutes=30)
DATUM: Final = "LAT"
TERMINAL: Final = 1
VESSEL_TYPE: Final = 21

UKC: Final = ConstraintType(3, "MIN_UKC_M", Category.UKC, "METRES", Comparator.MIN_REQUIRED)
WIND: Final = ConstraintType(
    1, "MAX_WIND_KN", Category.ENVIRONMENTAL, "KNOTS", Comparator.MAX_ALLOWED
)
TYPES: Final = (WIND, UKC)

THRESHOLDS: Final = SquatThresholds(
    min_depth_draft_ratio=Decimal("1.1"),
    open_water_depth_draft_ratio=Decimal("1.4"),
    open_water_blockage=Decimal("0.10"),
    max_blockage=Decimal("0.25"),
    cb_min=Decimal("0.5"),
    cb_max=Decimal("0.85"),
)

SCOPE: Final = AssessmentScope(terminal_id=TERMINAL, vessel_type_id=VESSEL_TYPE)

CASES_FILE: Final = Path(__file__).parents[3] / "fixtures" / "a5" / "SYNTHETIC_a5_hand_cases.json"

_ids = count(100)


def hand_cases() -> list[dict[str, Any]]:
    cases: list[dict[str, Any]] = json.loads(CASES_FILE.read_text(encoding="utf-8"))["cases"]
    return cases


def vessel(
    draft: str | None = "14.00",
    cb: str | None = "0.800",
    beam: str | None = "48.00",
    loa: str | None = "300.00",
) -> VesselParticulars:
    return VesselParticulars(
        arrival_draft=None if draft is None else Decimal(draft),
        block_coefficient=None if cb is None else Decimal(cb),
        beam=None if beam is None else Decimal(beam),
        loa=None if loa is None else Decimal(loa),
    )


def channel(
    depth: str | None = "16.00",
    width: str | None = "300.00",
    speed: str | None = "8.0",
    datum: str = DATUM,
) -> ChannelParticulars:
    return ChannelParticulars(
        id=7,
        depth=None if depth is None else Decimal(depth),
        depth_datum=datum,
        width=None if width is None else Decimal(width),
        speed_limit_knots=None if speed is None else Decimal(speed),
    )


def berth(
    berth_id: int = 11,
    depth: str | None = "15.00",
    status: str = "ACTIVE",
    max_loa: str = "350.00",
    terminals: frozenset[int] = frozenset({TERMINAL}),
    datum: str = DATUM,
) -> BerthParticulars:
    return BerthParticulars(
        id=berth_id,
        code=f"B{berth_id}",
        water_depth=None if depth is None else Decimal(depth),
        depth_datum=datum,
        status=status,
        max_vessel_loa=Decimal(max_loa),
        terminal_ids=terminals,
    )


def water(
    *levels: tuple[str | None, str | None, str | None],
) -> tuple[WaterStep, ...]:
    """Steps from (tide, surge, current) strings, `STEP` apart from `T0`."""
    return tuple(
        WaterStep(
            T0 + i * STEP,
            None if tide is None else Decimal(tide),
            None if surge is None else Decimal(surge),
            None if current is None else Decimal(current),
        )
        for i, (tide, surge, current) in enumerate(levels)
    )


def steady(
    n: int = 1, tide: str = "0.70", surge: str = "0.30", current: str = "0.00"
) -> tuple[WaterStep, ...]:
    return water(*[(tide, surge, current)] * n)


def min_ukc(
    value: str,
    *,
    active_from: datetime = T0 - timedelta(days=1),
    active_to: datetime | None = None,
    berth_id: int | None = None,
) -> SafetyConstraint:
    """A SYNTHETIC `MIN_UKC_M` row."""
    return SafetyConstraint(
        id=next(_ids),
        constraint_type_id=UKC.id,
        value=Decimal(value),
        active_from=active_from,
        active_to=active_to,
        berth_id=berth_id,
    )
