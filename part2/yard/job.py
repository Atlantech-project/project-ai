"""The `queue:yard` YARD_PLACEMENT handler (AI-066): one C-03 job to its rows (CT-11 run flow).

The runtime (AI-011) claims the run, retries technical errors once and commits these writes with
the guarded `yard_runs` update, or rolls everything back and records GENERATION_FAILED with its
reason. The handler reads in one transaction, ends it, solves, then writes in a second one that
starts with the CT-17 §8 locks.

Until their owners deliver them, a real run stops with CONFIGURATION_ERROR: the solver time limit
(INT-L2) and the yard rationale template have no approved value, and none is assumed here.
"""

import logging
from collections.abc import Mapping
from datetime import UTC
from typing import Final

from common.config import WorkerPart
from common.db.connection import core_of
from common.db.repository import WorkerRepository
from common.runtime.envelope import JobType
from common.runtime.errors import ErrorCategory, JobError
from common.runtime.logs import log_event
from common.runtime.worker import JobContext, JobResult, WorkerDefinition
from part2.persist import read_template_catalog
from part2.rationale.templates import RationaleTemplate, render
from part2.yard.capacity import free_slots, kept_free
from part2.yard.departure import KEY_IMPORT_DWELL, import_dwell
from part2.yard.result import YardResult, build_result
from part2.yard.rules import violations
from part2.yard.snapshot import YardCall, read_call, read_inputs
from part2.yard.solver import KEY_YARD_TIME_LIMIT, YardSolverError, solve, time_limit

WORKER_VERSION: Final = "yard-0.1.0"
TEMPLATE_CODE: Final = "YARD_PLACEMENT"  # Proposed (ruling Y8); its text comes from its owner
OUTCOME_GENERATED: Final = "YARD_REC_GENERATED"


def handler(context: JobContext) -> JobResult:
    run_id = context.envelope.run_id
    if run_id is None:  # the envelope schema requires it for YARD_PLACEMENT
        raise JobError(ErrorCategory.INVALID_ENVELOPE, "YARD_PLACEMENT needs a run_id")
    payload = context.envelope.payload
    connection = context.connection
    try:
        call = read_call(
            connection,
            int(payload["terminal_recommendation_id"]),
            int(payload["operational_plan_id"]),
        )
        seconds = time_limit(context.settings)
        dwell = import_dwell(context.settings)
        template = read_template_catalog(connection).require(TEMPLATE_CODE)
        params = rationale_params(call, template)
        inputs = read_inputs(connection, call, dwell)
    finally:
        core_of(connection).rollback()  # hold no transaction during the solve

    solution = solve(
        inputs.yard,
        inputs.containers,
        inputs.expected_calls,
        request_id=call.request_id,
        time_limit_seconds=seconds,
    )
    free, kept = free_slots(inputs.yard), kept_free(inputs.yard, inputs.expected_calls)
    broken = violations(
        inputs.yard,
        inputs.containers,
        solution.placements,
        request_id=call.request_id,
        room={zone: free[zone] - kept[zone] for zone in inputs.yard.zones},
    )
    if broken:
        raise YardSolverError(f"the plan breaks {len(broken)} rules: {broken[0]}")
    result = build_result(inputs.yard, inputs.containers, solution.placements, call.request_id)
    log_event(
        logging.WARNING if solution.is_fallback else logging.INFO,
        "yard_solved",
        {
            "fallback_used": solution.is_fallback,
            "optimal": solution.is_optimal,
            "in_scope_count": len(result.containers),
            "placed_count": len(result.placements),
        },
    )
    if not result.placements:
        raise JobError(ErrorCategory.INFEASIBLE, result.nothing_placed_message())
    write(
        WorkerRepository(connection, WorkerPart.YARD, run_id),
        call.recommendation_id,
        result,
        template.id,
        params,
    )
    return JobResult(
        outcome=OUTCOME_GENERATED,
        run_columns={"result_detail": result.detail()},
        completion_fields={"terminal_recommendation_id": call.recommendation_id},
    )


def rationale_params(call: YardCall, template: RationaleTemplate) -> dict[str, object]:
    """The CT-18 §6 placeholders with a settled meaning for a yard recommendation. A template that
    needs another one is a configuration error: its meaning isn't this worker's to choose."""
    values: dict[str, object] = {
        "vessel": call.vessel_name,
        "etb": call.planned_start.astimezone(UTC).strftime("%Y-%m-%dT%H:%M:%SZ"),
    }
    render(template, values)  # raises TemplateError when a placeholder has no value
    return {name: values[name] for name in template.placeholders}


def write(
    repo: WorkerRepository,
    recommendation_id: int,
    result: YardResult,
    template_id: int,
    params: Mapping[str, object],
) -> None:
    """CT-11 step 3, in the runtime's transaction. A run or recommendation the Backend replaced
    meanwhile stops here; the runtime's own guards then write and send nothing."""
    if not repo.lock_yard_result(recommendation_id):
        raise JobError(ErrorCategory.PRECONDITION_FAILED, "the yard run was replaced")
    repo.insert_many(
        "yard_placement_items",
        [
            {
                "terminal_recommendation_id": recommendation_id,
                "rec_type": "YARD_PLACEMENT",
                "manifest_entry_id": p.entry_id,
                "yard_block_id": p.block_id,
                "yard_slot_id": p.slot_id,
            }
            for p in result.placements
        ],
    )
    updated = repo.update_terminal_recommendation(
        recommendation_id,
        {
            "lifecycle_status": OUTCOME_GENERATED,
            "confidence": result.confidence,
            "rationale_template_id": template_id,
            "rationale_params": dict(params),
            "failure_reason": None,
        },
    )
    if not updated:
        raise JobError(ErrorCategory.PRECONDITION_FAILED, "the recommendation was reset")


DEFINITION: Final = WorkerDefinition(
    JobType.YARD_PLACEMENT, handler, (KEY_YARD_TIME_LIMIT, KEY_IMPORT_DWELL), WORKER_VERSION
)
