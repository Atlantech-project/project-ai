# SETUP-sync-porthub-1d0073a · Sync schema, rights, contracts and decisions with PortHub `1d0073a`
| Field | Value |
|---|---|
| Status | IN REVIEW (implemented, tested and reviewed locally; waits for the PR review and merge) |
| Owner | AI Team |
| Branch | `feature/SETUP-sync-porthub-1d0073a` (from `develop` at `7b65495`) |
| Plan | `docs/superpowers/plans/2026-12-28-setup-sync-porthub-1d0073a.md` · approved: yes, by the user, 2026-12-29, including S1 to S3 |
| Updated | 2026-12-29 |

Setup task, not in the official backlog; confirmed by the user on 2026-12-28.

## Prerequisites and dependencies
- PortHub `main` `1d0073a` (read-only; re-checked 2026-12-29). The previous schema copy was `d55a263`.
- The plan was written on `ad0f0d8`. The branch was fast-forwarded to `7b65495` before any commit, so it includes AI-045, AI-047, AI-066 and AI-071.
- Unblocks AI-070 (DEC-65) and AI-058 (INT-B11). It finishes neither.

## Summary of the change
- `schema.sql` (byte for byte, with its manifest) and `table-ownership.md` (CT-15 v1.4).
- Table definitions: `berthing_requests.carrier_voyage_number`, `ml_model_versions.artifact_sha256`, `vessels.call_sign` required, `updated_at` on `terminal_productivity_profiles`, `yard_blocks` and `yard_zones`. The two yard columns were a follow-up in the plan; they are done here because AI-066 merged first.
- Worker rights: `w_part2` may update `recommendations.status`; `w_edi` may update only `vessels.flag_state`; `w_part3` may insert into `ml_model_versions`, but not `status`, `deployed_at` or `retired_at`.
- Scenario generator version 2: `call_sign` is `SYN` plus six digits. Both samples regenerated; only `call_sign` and the metadata changed.

## Contract / decision items
- Adopted as published: CT-07, 08, 09, 10, 14, 15, 17, 18, 19, 20; DEC-02, 06, 07, 08, 65, with their summary rows.
- CT-10 v1.3, CT-14 v1.2, CT-15 v1.4 and the DEC-02 amendment keep PortHub's words "AI Team review pending". No AI Team approval is recorded here.
- `Proposed change` rows removed because PortHub has answered them: DEC-07 in CT-14, CT-17 and CT-20; the two AI-070 rows in CT-17.

**Differences from PortHub that remain (compared 2026-12-29):**

| Where | Difference |
|---|---|
| Both files | Title and introduction, the "AI task decisions" section, and links written as "PortHub `contracts/<file>`" |
| CT-17 | Our open AI-047 `Proposed change` row |
| CT-18 | Our open `Proposed change` rows: DEC-24, AI-042, AI-043, AI-066, AI-007, AI-045 |
| DEC-22, 24, 26, 27 | Closed here (AI Team, 2026-12-06), Open in PortHub |
| DEC-07 | Our extra follow-up line on AI-007 (OD-10) |
| DEC-30 | Our approved TR-21 change and the Proposed TR-26 row |

## Validation results (actual)
- Full suite, 2026-12-29, `uv run --frozen pytest -q` in three parallel parts, each with its own MySQL 8.4 and Redis 7.4: 3,255 collected; 3,204 passed, 50 skipped, 1 expected failure, 0 failed. Run twice that day with the same totals: after the implementation and again before publishing.
- `ruff check`, `ruff format --check` (380 files), `mypy` (263 files) and `git diff --check`: clean.
- Before the code changes, the updated tests failed as expected (5 failed, 82 passed).
- `schema.sql` has the same SHA-256 as PortHub `1d0073a` (`4b23f277…`). `table-ownership.md` is identical apart from line endings.
- gitleaks 8.30.1 (CI's pinned version and config) on the files to publish: no leaks.

## Review findings
Local manual review on 2026-12-29 (Superpowers is not installed). No Critical or Important findings. Two Minor ones stay open, outside this task's plan:

1. `common/registry.py` (docstring) and `tests/integration/test_registry.py` (comments) still say that no worker may write `ml_model_versions` and that it has no hash column. `part2/persist.py` still names INT-B11 as unanswered. AI-070 and AI-058 change that code and should update the text with it.
2. The status records of AI-058, AI-059 and AI-070 still say BLOCKED on INT-B11 or INT-B6; the tracker and `BLOCKED_TASKS.md` are newer. Each task updates its own record when it resumes.

## Remote PR review
Has not occurred: no PR exists for this branch yet.

## Open questions / follow-ups
1. AI-070: align `register_version` with DEC-65 (no `FOR UPDATE`, no `status`, write `artifact_sha256`); leave `promote` to the Backend.
2. AI-058: build the regenerate write with the guarded `REPLACED` update. MySQL limits the column, not the value.
3. AI Team: review CT-10 v1.3, CT-14 v1.2, CT-15 v1.4 and the DEC-02 amendment.
4. Send DEC-22, 24, 26, 27 and the open CT-17 and CT-18 rows to PortHub.
