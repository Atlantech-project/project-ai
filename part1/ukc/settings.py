"""The squat-model thresholds from `port_settings` (AI-045; DEC-30 TR-26 and CT-18, Proposed).

Read per job, as `part1_max_interpolation_gap_minutes` is (AI-043): until the six rows are seeded,
a job that calls A5 fails with `CONFIGURATION_ERROR`. The proposed values are 1.1, 1.4, 0.10, 0.25,
0.5 and 0.85; they are not written in code. `SquatThresholds` checks their order.
"""

from typing import Final

from common.config import PortSettings
from part1.ukc.model import SquatThresholds

MIN_DEPTH_DRAFT_RATIO_KEY: Final = "ukc_squat_min_depth_draft_ratio"
OPEN_WATER_DEPTH_DRAFT_RATIO_KEY: Final = "ukc_squat_open_water_depth_draft_ratio"
OPEN_WATER_BLOCKAGE_KEY: Final = "ukc_squat_open_water_blockage"
MAX_BLOCKAGE_KEY: Final = "ukc_squat_max_blockage"
CB_MIN_KEY: Final = "ukc_squat_cb_min"
CB_MAX_KEY: Final = "ukc_squat_cb_max"

SQUAT_SETTING_KEYS: Final = (
    MIN_DEPTH_DRAFT_RATIO_KEY,
    OPEN_WATER_DEPTH_DRAFT_RATIO_KEY,
    OPEN_WATER_BLOCKAGE_KEY,
    MAX_BLOCKAGE_KEY,
    CB_MIN_KEY,
    CB_MAX_KEY,
)


def squat_thresholds(settings: PortSettings) -> SquatThresholds:
    """The six DECIMAL keys. A missing or mistyped key, or a broken order: ConfigurationError."""
    return SquatThresholds(
        min_depth_draft_ratio=settings.get_decimal(MIN_DEPTH_DRAFT_RATIO_KEY),
        open_water_depth_draft_ratio=settings.get_decimal(OPEN_WATER_DEPTH_DRAFT_RATIO_KEY),
        open_water_blockage=settings.get_decimal(OPEN_WATER_BLOCKAGE_KEY),
        max_blockage=settings.get_decimal(MAX_BLOCKAGE_KEY),
        cb_min=settings.get_decimal(CB_MIN_KEY),
        cb_max=settings.get_decimal(CB_MAX_KEY),
    )
