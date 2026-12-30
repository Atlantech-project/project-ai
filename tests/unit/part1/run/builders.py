"""SYNTHETIC inputs for the Part 1 run assessment tests (AI-048). No value is a real limit.

By hand, for the vessel (T 10, Cb 0.7, B 32) at 8 kn, still water, tide 0.5 m and surge 0:
- channel depth 16: H 16.5, S 0.078 (< 0.10), squat 0.7*64/100 = 0.448, UKC 6.052 m;
- channel depth 10.5: H 11.0, S 0.116, squat about 0.46, UKC about 0.54 m.
"""

from collections.abc import Mapping, Sequence
from dataclasses import replace
from datetime import UTC, datetime, timedelta
from decimal import Decimal
from typing import Any, Final

from part1.feasibility import (
    AssessmentScope,
    Category,
    Comparator,
    ConstraintType,
    EnvironmentStep,
    SafetyConstraint,
    SeriesUnits,
)
from part1.run.assessment import RunInputs
from part1.ukc import BerthParticulars, ChannelParticulars, SquatThresholds, VesselParticulars

T0: Final = datetime(2026, 12, 7, 13, tzinfo=UTC)
STEP: Final = timedelta(minutes=30)
WIND, WAVE, UKC = 1, 2, 3
TYPES: Final = (
    ConstraintType(WIND, "MAX_WIND_KN", Category.ENVIRONMENTAL, "KNOTS", Comparator.MAX_ALLOWED),
    ConstraintType(
        WAVE, "MAX_WAVE_HEIGHT_M", Category.ENVIRONMENTAL, "METRES", Comparator.MAX_ALLOWED
    ),
    ConstraintType(UKC, "MIN_UKC_M", Category.UKC, "METRES", Comparator.MIN_REQUIRED),
)
DEEP: Final = ChannelParticulars(1, Decimal("16"), "LAT", Decimal("250"), Decimal("8"))
SHALLOW: Final = replace(DEEP, id=2, depth=Decimal("10.5"))
BERTH: Final = BerthParticulars(
    11, "SYN-B1", Decimal("15"), "LAT", "ACTIVE", Decimal("280"), frozenset({7})
)


def limit(type_id: int, value: str, **scope: Any) -> SafetyConstraint:
    return SafetyConstraint(
        id=type_id * 100 + len(scope),
        constraint_type_id=type_id,
        value=Decimal(value),
        active_from=scope.pop("active_from", T0 - timedelta(days=30)),
        **scope,
    )


LIMITS: Final = (limit(WIND, "25"), limit(WAVE, "2"), limit(UKC, "1"))


def moments(count: int) -> tuple[datetime, ...]:
    return tuple(T0 + i * STEP for i in range(count))


def environment(count: int, **at: Mapping[int, str | None]) -> tuple[EnvironmentStep, ...]:
    """Calm steps; `at` changes a field at some indexes: `wind_speed={2: "30"}`."""
    calm = {
        "wind_speed": "10",
        "wave_height": "1",
        "current_speed": "0",
        "tide_m": "0.5",
        "surge_m": "0",
    }
    steps = []
    for index, moment in enumerate(moments(count)):
        values = {
            name: at[name][index] if name in at and index in at[name] else value
            for name, value in calm.items()
        }
        numbers = {k: None if v is None else Decimal(v) for k, v in values.items()}
        steps.append(EnvironmentStep(moment, **numbers))
    return tuple(steps)


def inputs(
    steps: Sequence[EnvironmentStep], *, min_window: timedelta = 2 * STEP, **changes: Any
) -> RunInputs:
    made = RunInputs(
        steps=tuple(steps),
        min_window=min_window,
        units=SeriesUnits("KNOTS", "METRES", "KNOTS"),
        vessel=VesselParticulars(Decimal("10"), Decimal("0.7"), Decimal("32"), Decimal("200")),
        channels=(DEEP,),
        berths=(BERTH,),
        constraint_types=TYPES,
        constraints=LIMITS,
        scope=AssessmentScope(terminal_id=7, vessel_type_id=21),
        tide_datum="LAT",
        thresholds=SquatThresholds(
            *(Decimal(v) for v in ("1.1", "1.4", "0.1", "0.25", "0.5", "0.85"))
        ),
    )
    return replace(made, **changes)
