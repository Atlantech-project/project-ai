"""B6 template selection (AI-057): which seeded template explains an option.

The rule is INT-Q4's, approved by the domain reviewer in PortHub PR #97 (2026-12-09), evaluated
in this order:

1. `recommendations.source` = FIFO → `BERTH_FIFO`
2. `recommendations.purpose` = DELAY_REPLAN → `BERTH_REPLAN`
3. source AI, rank 1, `waiting_minutes` = 0 → `BERTH_BEST_NO_WAIT`
4. source AI, rank 1, `waiting_minutes` > 0 → `BERTH_BEST_WAIT`
5. source AI, rank > 1, the option differs in resource/tug allocation → `BERTH_ALT_RESOURCES`
6. source AI, rank > 1, otherwise → `BERTH_ALT_WAIT`

Rule 5 is read as: this option's `tug_count` differs from the `tug_count` of the rank 1 option of
the same request. That reading is a Proposed row under the AI-057 task decision, awaiting the
domain reviewer's confirmation.

`waiting_minutes` and `tug_count` are the values `option_params` writes to `rationale_params`, so
the template chosen always agrees with the numbers it shows. The template texts live only in the
seed (`rationale_templates`); a selected code without an active row is a `TemplateError`
(`CONFIGURATION_ERROR`) raised by the catalogue.
"""

from typing import Final

from part2.outcomes import (
    PURPOSE_DELAY_REPLAN,
    SOURCE_AI,
    SOURCE_FIFO,
    PlannedOption,
    RequestOutcome,
)
from part2.rationale.build import RationaleError, TemplateSelector, option_params
from part2.state.model import PortState

BERTH_BEST_NO_WAIT: Final = "BERTH_BEST_NO_WAIT"
BERTH_BEST_WAIT: Final = "BERTH_BEST_WAIT"
BERTH_ALT_WAIT: Final = "BERTH_ALT_WAIT"
BERTH_ALT_RESOURCES: Final = "BERTH_ALT_RESOURCES"
BERTH_FIFO: Final = "BERTH_FIFO"
BERTH_REPLAN: Final = "BERTH_REPLAN"
BERTH_TEMPLATE_CODES: Final = (
    BERTH_BEST_NO_WAIT,
    BERTH_BEST_WAIT,
    BERTH_ALT_WAIT,
    BERTH_ALT_RESOURCES,
    BERTH_FIFO,
    BERTH_REPLAN,
)


def berth_template_selector(state: PortState) -> TemplateSelector:
    """The INT-Q4 selector over this snapshot (it gives `waiting_minutes` and `tug_count`)."""

    def select(source: str, request: RequestOutcome, planned: PlannedOption) -> str:
        if source == SOURCE_FIFO:
            return BERTH_FIFO
        if source != SOURCE_AI:
            raise RationaleError(f"unknown recommendation source {source!r}")
        if request.purpose == PURPOSE_DELAY_REPLAN:
            return BERTH_REPLAN
        params = option_params(state, planned.option)
        if planned.rank == 1:
            return BERTH_BEST_NO_WAIT if params["waiting_minutes"] == 0 else BERTH_BEST_WAIT
        first = next((o for o in request.options if o.rank == 1), None)
        if first is None:
            raise RationaleError(
                f"option {planned.rank} of request {request.request_id}: no rank 1 option"
            )
        if params["tug_count"] != option_params(state, first.option)["tug_count"]:
            return BERTH_ALT_RESOURCES
        return BERTH_ALT_WAIT

    return select
