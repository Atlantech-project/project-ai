# AI-070 · Align the model registry with DEC-65 · implementation plan

> Approved by the user, 2026-12-29, including D1, D2 and up to three temporary container pairs. Not committed by the task workflow; publishing goes through `/atlantech-review-and-publish AI-070`.
> Superpowers is not installed on this machine, so this plan was written directly in the workflow's required structure.

## Task

- **ID:** AI-070, "Implement model registry integration" (P7, P1, M). Earlier parts are merged: PR #42 (read side) and PR #97 (register and promote).
- **Branch:** `feature/AI-070-dec65-alignment`, from `develop` once PR #105 (`SETUP-sync-porthub-1d0073a`) is merged. Confirmed by the user on 2026-12-29.
- **Goal:** `register_version` works through the real `w_part3` account, as DEC-65 (Closed 2026-12-09) defines it. Promotion is left to the Backend.

## What is wrong today

| Today (`common/registry.py`) | DEC-65 / MySQL |
|---|---|
| Locks the `ml_models` row with `FOR UPDATE` | Refused for `w_part3` (error 1142) |
| Sets `status = CHALLENGER` on insert | Refused: the column is not in the grant. The default is `CHALLENGER` |
| Does not write `artifact_sha256` | The worker writes it on insert |
| `promote` updates `status`, `deployed_at`, `retired_at` | The Backend's job; `w_part3` has no UPDATE |

## Design

**Registering a version**

1. Read the model's id and its highest `version_no`, with no locking read.
2. Compute the artefact's SHA-256.
3. Insert the row through `WorkerRepository(connection, WorkerPart.PART3)`, so the existing column rules apply. `status` is left out; `artifact_sha256` is included.
4. If MySQL reports a duplicate on `uq_mlv_model_version` (1062), another registration took that number: try the next number. Any other error propagates.
5. Write the file, still before the caller commits, as today.

**Why try the next number instead of reading the maximum again:** MySQL's default isolation (REPEATABLE READ) keeps showing the old maximum inside the transaction. A shared lock on the version rows could make two registrations deadlock. A duplicate proves that the number exists, so the loop always moves forward and needs no retry limit.

A deadlock or lock timeout still propagates, and the job's normal retry handles it (DEC-04).

**Removed:** `promote` and the `ARCHIVED` constant. A search found no caller outside the registry's own tests.

## Decisions for the user

| # | Question | Recommended |
|---|---|---|
| D1 | A registration that writes its file and then fails to commit leaves the file behind. The next one gets the same number with different bytes and is refused until someone deletes the file. This was left open in December, and a race can now cause it | **Put part of the hash in the file name:** `<model_key>/v<n>/model-<first 12 hex digits>.bin`. Different bytes then never collide. It changes item (4) of the AI-070 task decision, which is still Proposed. A leftover file stays on disk, unused |
| D2 | Should loading also check the file against `artifact_sha256`? Your scope only says to write it | **Yes, when the column is filled.** The sidecar check stays. Without this, a file and sidecar replaced together go unnoticed. A mismatch uses the existing `HASH_MISMATCH` fallback |

If D1 is declined, the path stays as it is and the limitation stays a follow-up. If D2 is declined, the column is only written.

## Scope

**In:** the design above, D1 and D2 if approved, the tests, and the records below, including the stale BLOCKED status.

**Out**

- Promotion, human review and `retraining_runs` (Backend; AIBD-027, AI-104).
- Removing the sidecar, or cleaning up leftover files.
- Calling the registry from B3, B4 or C4 (AI-101 to AI-105).
- `common/db/rights.py`, the schema and the grants: PR #105 already has them.
- The status records of AI-058 and AI-059, which are also stale.

## Files likely to change (all existing, except this plan)

| File | Change |
|---|---|
| `common/registry.py` | `register_version`; `promote` removed; docstrings; D1 and D2 |
| `tests/integration/test_registry.py` | Registration through `w_part3`; race tests; promote tests removed |
| `tests/unit/common/test_registry.py` | Path and hash cases (D1, D2) |
| `tests/unit/part1/demand/test_congestion.py` | Only if D1 or D2 is approved: its fake CHAMPION row needs the new path call or column |
| `docs/ref/ATLANTECH_Decisions.md` | One new `Proposed change` row in the AI-070 task decision |
| `docs/tasks/status/AI-070.md` | BLOCKED corrected; this run recorded |
| `docs/tasks/WORK_STATUS.md`, `BLOCKED_TASKS.md`, `INTEGRATION_TASKS.md` | AI-070 rows |

## Steps

1. After PR #105 is merged: update `develop`, create the branch, and check that DEC-65, the column and the grant are there.
2. Correct the stale BLOCKED status in the AI-070 record.
3. Write the new tests and confirm that they fail for the expected reason.
4. Change `register_version`; remove `promote` and its tests.
5. D1 and D2, if approved, test first.
6. Task decision row and records.
7. Full suite, lint, types, local review.

## Tests

MySQL, all through the real `w_part3` account:

- Two registrations give versions 1 and 2. Both rows are `CHALLENGER`, with `deployed_at` and `retired_at` empty and `artifact_sha256` equal to the file's hash.
- An existing CHAMPION is unchanged after a registration.
- **Race, first one commits:** the second waits on the same number, then gets the next one.
- **Race, first one rolls back:** the second gets that number, and its own bytes are stored (D1).
- **Old snapshot:** a session that read before another one committed still registers, with the next number.
- Four registrations at once get four different numbers.
- `w_part3` still cannot set `status` or update a version (existing account tests).
- A model with no `ml_models` row is refused, and no file is written.

Unit: a different database error is not retried; a file that does not match `artifact_sha256` falls back with `HASH_MISMATCH`; an empty column uses the sidecar only (D2).

Replaced: `test_the_part3_worker_account_cannot_register_yet`. Removed with `promote`: its two tests.

```
uv run --frozen pytest -q
uv run --frozen ruff check .
uv run --frozen ruff format --check .
uv run --frozen mypy
```

The full suite needs MySQL 8.4 and Redis 7.4: up to three temporary container pairs, so its parts run in parallel. Only those are removed afterwards.

## Dependencies

| Item | State |
|---|---|
| PR #105 | **Open.** The branch cannot be created before it is merged |
| AI-009, AI-013 (prerequisites) | DONE in their status records and the tracker on `develop` (checked 2026-12-29). AI-009 was closed with partial scope by Leads ruling |
| DEC-65 | Closed 2026-12-09 |
| CT-15 v1.4 | Approved. Its AI Team review is pending for the `w_part2` change only, which this task does not use |
| Backend promotion (AIBD-027) | Post-MVP. Until then the CHAMPION comes from the seed |

## Risks

| Risk | Handling |
|---|---|
| A second registration waits while the first one writes its file | Expected. A lock timeout goes to the normal job retry |
| Race tests that depend on timing | The test waits until MySQL reports the second session as blocked, not for a fixed time |
| D1 changes the path format | No seeded version exists, and loading uses the stored `artifact_path`, so older paths still load |
| Other work changes the registry first | Re-check `develop` before branching |

## Contract and decision changes

- **DEC-65, DEC-08, CT-15, CT-17:** followed, not changed.
- **AI-070 task decision (Proposed, owner AI Team):** one new `Proposed change` row. It replaces item (6a), records that DEC-65 answers item (6b), and covers D1 and D2. It stays Proposed until the AI Team approves it.

## Acceptance criteria (quoted from the backlog)

| Criterion | Verification |
|---|---|
| "One-champion rule enforced (test)" | Existing `test_the_schema_allows_one_champion_per_model`; new: a registration leaves the CHAMPION unchanged |
| "Champion loading falls back to Phase 1 path when none exists" | Existing fallback tests stay green |
| "Artefact hash verified on load" | Existing sidecar tests, plus the D2 cases |
| Expected output "register versions" | The `w_part3` tests above |

## Follow-ups (not in this task)

1. Backend: promotion with human review (AIBD-027).
2. Remove the sidecar once every version has `artifact_sha256`.
3. Correct the AI-058 and AI-059 status records when those tasks resume.
