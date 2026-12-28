"""Barrass squat for one time step (AI-045; formula and rule order Proposed, awaiting the reviewer).

V in knots, everything else in metres. T is the arrival draft, Cb the block coefficient, B the beam,
W the channel width and H the available depth (charted depth + tide + surge).

    F_B     = [7.7 + 20 (1 - Cb)^2] * B          (effective width of influence)
    W_eff   = min(W, F_B)
    S       = (B * T) / (W_eff * H)              (blockage factor)
    General = Cb * S^0.81 * V^2.08 / 20

Rules, first match wins (rule 1, missing inputs, is checked by the caller):
    2. H/T < min ratio, or S > max blockage   -> outside the model: the step is blocked
    3. Cb outside [cb_min, cb_max]            -> Cb * V^2 / 50, with a warning
    4. S < open-water blockage                -> Cb * V^2 / 100
    5. H/T > open-water ratio (and S >= that) -> Cb * V^2 / 50, with a warning
    6. otherwise                              -> the general formula

**Not modelled; assumed to be inside `MIN_UKC_M`:** heel, trim, water density and wave allowance.

The ratios and the /100 and /50 forms are exact `Decimal` arithmetic; only the general formula, with
its non-integer exponents, is computed in float.
"""

from decimal import Decimal

from part1.ukc.model import SquatResult, SquatRule, SquatThresholds


class OutsideSquatRange(Exception):
    """Rule 2: H/T or the blockage factor is outside the range the formula is used in."""

    def __init__(self, detail: str, depth_draft_ratio: Decimal, blockage: Decimal | None) -> None:
        super().__init__(detail)
        self.detail = detail
        self.depth_draft_ratio = depth_draft_ratio
        self.blockage = blockage


def effective_width(cb: Decimal, beam: Decimal, width: Decimal) -> Decimal:
    """W_eff = min(W, F_B), F_B = [7.7 + 20 (1 - Cb)^2] * B."""
    influence = (Decimal("7.7") + 20 * (1 - cb) ** 2) * beam
    return min(width, influence)


def squat(
    *,
    cb: Decimal,
    speed_knots: Decimal,
    beam: Decimal,
    draft: Decimal,
    width: Decimal,
    available_depth: Decimal,
    thresholds: SquatThresholds,
) -> SquatResult:
    """The squat at one step, or `OutsideSquatRange` (rule 2). All inputs must be positive."""
    ratio = available_depth / draft
    if ratio < thresholds.min_depth_draft_ratio:
        raise OutsideSquatRange(
            f"H/T {_fmt(ratio)} is below {thresholds.min_depth_draft_ratio}", ratio, None
        )
    w_eff = effective_width(cb, beam, width)
    blockage = (beam * draft) / (w_eff * available_depth)
    if blockage > thresholds.max_blockage:
        raise OutsideSquatRange(
            f"blockage S {_fmt(blockage)} is above {thresholds.max_blockage}", ratio, blockage
        )

    def result(rule: SquatRule, value: float, warning: str | None = None) -> SquatResult:
        return SquatResult(rule, value, speed_knots, w_eff, blockage, ratio, warning)

    v_squared = speed_knots**2
    if not thresholds.cb_min <= cb <= thresholds.cb_max:
        return result(
            SquatRule.CB_OUT_OF_RANGE,
            float(cb * v_squared / 50),
            f"Cb {cb} is outside {thresholds.cb_min} to {thresholds.cb_max}: Cb*V^2/50 used",
        )
    if blockage < thresholds.open_water_blockage:
        return result(SquatRule.OPEN_WATER, float(cb * v_squared / 100))
    if ratio > thresholds.open_water_depth_draft_ratio:
        return result(
            SquatRule.DEEP_WATER_CONFINED,
            float(cb * v_squared / 50),
            f"H/T {_fmt(ratio)} is above {thresholds.open_water_depth_draft_ratio} with blockage "
            f"S {_fmt(blockage)} at least {thresholds.open_water_blockage}: Cb*V^2/50 used",
        )
    general = float(cb) * float(blockage) ** 0.81 * float(speed_knots) ** 2.08 / 20
    return result(SquatRule.GENERAL, general)


def _fmt(value: Decimal) -> str:
    return f"{value:.3f}"
