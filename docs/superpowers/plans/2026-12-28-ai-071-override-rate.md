# AI-071 · `OVERRIDE_RATE` slice · implementation plan

> Approved by the user, 2026-12-28, including E1 to E4 and the temporary containers. This approves the plan, not the R9 formula.
> Not committed by the task workflow. Publishing goes through `/atlantech-review-and-publish AI-071`.
> Superpowers is not installed on this machine, so this plan was written directly in the workflow's required structure.

## Task

- **ID:** AI-071 · Implement C1 outcome evaluation on trusted data (P7, P1, M, flag A)
- **Branch:** `feature/AI-071-override-rate`, from `develop` `ad0f0d8` (= `origin/develop`). The older `feature/AI-071-evaluation-metric-rows` is fully merged (PR #65) and stays untouched.
- **Go-ahead (user, 2026-12-28):** this slice may start while AI-070 is recorded as BLOCKED, because it does not use the registry; a new branch is allowed. **AI-071 stays open after this slice.**
- **Formula status:** `OVERRIDE_RATE` is **Proposed (R9)**. The AI Team has not approved it. No approver or date is recorded anywhere.

## The proposed formula (R9)

For a period [start, end):

- **Denominator:** `operational_plans` with `confirmed_at` in the period whose recommendation (`recommendation_id`) has `source = 'AI'`.
- **Numerator:** those plans whose berthing request has at least one `recommendation_overrides` row, on any option of any of its recommendation versions, with `overridden_at <= confirmed_at`.
- **Value:** numerator / denominator, in [0, 1], rounded half-up to 5 decimals. No plan in the denominator: no row, never a zero.
- **Row:** `metric_name = OVERRIDE_RATE`, `dataset_type = PRODUCTION`, `model_version_id` NULL (`chk_em_scope`).
- FIFO plans, rejections and regenerations are not counted.

### Cases R9 does not spell out

The code follows R9's wording literally. Each reading gets a test and is listed in the Proposed entry for the AI Team to confirm or change.

| # | Case | Literal reading |
|---|---|---|
| E1 | Plan later `CANCELLED` or `COMPLETED` | Counted: R9 selects on `confirmed_at`, not on status |
| E2 | One request with two confirmed plans (cancel, then re-plan) | Two plans counted. An override before the first also marks the second, because R9 counts per request |
| E3 | Several overrides on one request | Counted once |
| E4 | Override in the same second as the confirmation | Counted (`<=`; both columns have one-second precision) |

## Scope

**In**

1. A read of the two counts for a period, and the metric row built from them.
2. The `recommendation_overrides` table definition, needed for that read.
3. Unit and MySQL tests with hand-computed values.
4. Records: Proposed decision row, status, tracker, Backend question, AI-070 follow-up.

**Out**

- `WAIT_TIME`, `WINDOW_ACCURACY`, MAE pair selection.
- Any schedule or caller (AI-073, DEC-31 Open). Nothing writes an `OVERRIDE_RATE` row in production after this slice.
- Any change to `common/registry.py` (AI-070 follow-up below).
- Any contract, schema, grant or PortHub change.

## Files likely to change

| File | New or existing | Change |
|---|---|---|
| `part3/evaluation.py` | Existing | `override_counts(connection, period)`: one SELECT returning (overridden, confirmed). `override_rate_metric(overridden, confirmed, period, computed_at)`: the row, or `None`. Module docstring updated: the formula is Proposed (R9), and the module now has one read |
| `common/db/tables.py` | Existing | `RECOMMENDATION_OVERRIDES`, from `schema.sql` |
| `tests/unit/part3/test_evaluation.py` | Existing | Unit tests below |
| `tests/integration/test_evaluation.py` | Existing | MySQL tests below, with cleanup of the seeded tables |
| `docs/ref/ATLANTECH_Decisions.md` | Existing | A second `Proposed change` row in the AI-071 task decision: formula, E1 to E4, awaiting the AI Team. Status and Decision rows unchanged |
| `docs/tasks/DECISION_RECOMMENDATIONS.md` | Existing | R9: implemented as Proposed, still not decided; E1 to E4 |
| `docs/tasks/INTEGRATION_TASKS.md` | Existing | The Backend question; the AI-070 mismatch |
| `docs/tasks/BLOCKED_TASKS.md`, `docs/tasks/WORK_STATUS.md`, `docs/tasks/status/AI-071.md` | Existing | Current state; AI-071 stays BLOCKED |

## Steps (test first)

1. Write the failing unit tests, then `override_rate_metric`.
2. Add `RECOMMENDATION_OVERRIDES`; the existing schema test in `tests/integration/test_db_layer.py` checks it against the real schema.
3. Write the failing MySQL tests, then `override_counts`.
4. Run the full suite, lint and types. Update the records with the actual output.

## Tests

**Unit**

- 1 of 3 gives `0.33333`; 2 of 3 gives `0.66667`; 0 of 4 gives `0.00000`; 4 of 4 gives `1.00000`.
- 0 confirmed plans gives `None`.
- Negative counts, or more overridden than confirmed, raise `ValueError`.
- The row is `PRODUCTION` with no model version.

**MySQL, reading as `w_part3`**

- A hand-counted set of plans: with and without an override, a FIFO plan, an override made after confirmation, and an override on an earlier version of the same request.
- E1 to E4, one assertion each.
- Period edges: a plan at `start` counts, a plan at `end` does not. A timezone-naive or reversed period is refused.
- The row is written with `write_metrics` and read back.

**Commands**

```
uv run --frozen pytest -q tests/unit/part3/test_evaluation.py tests/integration/test_evaluation.py tests/integration/test_db_layer.py
uv run --frozen pytest -q
uv run --frozen ruff check .
uv run --frozen ruff format --check .
uv run --frozen mypy
```

The integration tests need MySQL 8.4 and Redis 7.4. Neither is running locally now, so I would start two temporary Docker containers for this task and remove only those afterwards. If they can't run, the MySQL tests are reported as not run.

## Dependencies

| Item | State |
|---|---|
| AI-074 | DONE. Not used here: this metric reads no field events |
| AI-070 | Recorded BLOCKED; not used (user go-ahead above) |
| `w_part3` SELECT on the four source tables, INSERT on `evaluation_metrics` | Granted (PortHub `1d0073a`, `contracts/db/schema.sql`) |
| R9 approval | Open, AI Team. Needed before the value is treated as an official metric |

## Risks

| Risk | Handling |
|---|---|
| The AI Team changes the formula | One query and one function to change; nothing calls them yet |
| The Backend writes a `MODIFIED_BY_STAFF` version with a different `source` than the version it came from | R9 reads the confirmed version's `source`, so a mislabelled version would be miscounted. No source read so far states what the Backend writes. Noted in the Proposed entry |
| A confirmed delay re-plan may change the plan's `recommendation_id` or `confirmed_at` | Not specified in the sources read. The code uses the values in the row. Noted in the Proposed entry |
| Someone reads the merged code as an approved definition | Docstring, decision entry and records all say Proposed (R9) |
| `feature/AI-066-*` is unmerged and also edits the tracker files | Possible conflict in the records at merge time; keep both sides |

## Contract and decision changes

- No contract change and no new ID.
- AI-071 task decision: one more `Proposed change` row. R9 stays open. DEC-30 TR-11 untouched.

## Acceptance criteria

| Backlog criterion (quoted) | After this slice | Verification |
|---|---|---|
| "Hand-computed metric expectations reproduced" | Partly met: `MAE`, plus `OVERRIDE_RATE` against the Proposed formula. Open for `WAIT_TIME` and `WINDOW_ACCURACY` | Unit and MySQL tests above |
| "Untrusted rows excluded (test)" | **Still open.** `OVERRIDE_RATE` reads no field events, and `recommendation_overrides` has no trust marker | None in this slice |

## Separate follow-ups (not in this slice)

1. **AI-070 / DEC-65 mismatch.** See `docs/tasks/status/AI-071.md`, "Follow-ups".
2. **Backend question** on BERTH events. Same section.
