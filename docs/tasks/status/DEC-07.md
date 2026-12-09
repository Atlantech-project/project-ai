# DEC-07 · Storing a NO_FEASIBLE_WINDOW result
| Field | Value |
|---|---|
| Status | IN REVIEW (documents only; DONE when its PR merges). DEC-07 itself is Closed, Option 1, 2026-12-09 |
| Owner | AI Team |
| Branch | `feature/DEC-07-no-feasible-window-storage` (from `origin/feature/AI-021-tidal-constants` at `d983417`; the Sprint 4 stack DEC-26, DEC-27, AI-032, AI-020, AI-021 is still open) |
| Plan | documented exception: decision task, no separate plan file. The steps in the user's message of 2026-12-09 are the plan · approved: yes, 2026-12-09 (same message) |
| Updated | 2026-12-09 |

Decision task. No code, config or tests changed.

## Approval
Evidence, quoted from the user's message of 2026-12-09: "My approval (Rashwan, AI Team, owner of DEC-07), 2026-12-09. This message is my approval of the DEC-07 decision text below. Close it directly (Status Closed), not as Proposed, and record 'Approved by the AI Team (Rashwan), 2026-12-09'." The same message states: "This message is also my plan approval (the plan is the steps below) and my APPLY CHANGES, after your own review and document checks pass."

## Summary of the change
- **`docs/ref/ATLANTECH_Decisions.md`:** the DEC-07 summary row and the entry's Status (Open to Closed), the Decision row (the user's text) and a follow-ups list. Source, Owner, Closing task, Affects, Arabic story, Topic, Options and Recommendation unchanged.
- **`docs/ref/ATLANTECH_Contracts.md`:** three `Proposed change` rows dated 2026-12-09, none folded into the approved text: CT-14 (PART1_RUN row wording), CT-17 (§7 condition cell) and CT-20 (the rule that `proposal` may be null on `NO_FEASIBLE_WINDOW`). The file says an approved contract changes only with both sides' agreement; the Backend has not approved, so they stay Proposed, awaiting the Backend Team.
- **`docs/followups/backend-dec07-followup.md`, `docs/followups/frontend-mobile-dec07-followup.md`:** team notes.
- **`docs/tasks/status/DEC-07.md`, `docs/tasks/WORK_STATUS.md`:** this record and the task's row.

## Verification
**Code tests: NOT APPLICABLE.** No code behaviour changed: the diff touches only the two canonical documents, two follow-up notes and the task records.

**Document checks (2026-12-09):**
- `git diff --check`: exit 0, no output.
- Table cells: the summary row has 5 cells like its header; the entry's rows have 2 cells; the three new contract `Proposed change` rows have 2 cells; the WORK_STATUS row has 6 cells like its header.
- Line endings: every line of every changed or new file is CRLF (Decisions 2641/2641, Contracts 1541/1541, WORK_STATUS 79/79, the three new files all lines).
- Cited IDs exist: OD-10 and PS-01 (the entry's Source), P4-J1, AI-048, AI-007, CT-14, CT-17, CT-20, DEC-07; `chk_ewp_confirmed`, `confirmed_window_id`, `peak_congestion_score` and `tide_prediction_run_id` are in `docs/ref/db/schema.sql`.
- The Decision row is the user's text, unchanged. Source, Owner, Closing task, Affects, the Arabic story, Topic, Options and Recommendation are unchanged.

## Review findings (resolved / unresolved / deferred)
Local manual review in this session (the Superpowers review skills were not run for this documents-only change). Scope checked line by line: 13 insertions and 3 deletions in the two canonical files, one row in WORK_STATUS. No Critical or Important findings. Minor, left as follow-ups below.

## Remote PR review
Has not occurred: no PR exists for this branch yet. Only the local review in this session has been done.

## Contract / decision items
- **DEC-07:** Closed, Option 1.
- **CT-14, CT-17, CT-20:** Proposed change rows, awaiting the Backend Team.
- No conflict with a Closed decision or an approved contract: `contracts/ai/c06-completion.schema.json` (local copy `docs/ref/ai-payloads/`) allows an integer or null for `entry_window_proposal_id` with `NO_FEASIBLE_WINDOW`, so the decision fits it.

## Open questions / follow-ups
- Backend, Frontend and Mobile actions: see the two team notes and the follow-ups under the DEC-07 entry.
- Not changed (outside the approved file list): `docs/tasks/BLOCKED_TASKS.md`, `DECISION_RECOMMENDATIONS.md` and `AUTONOMOUS_EXECUTION_PLAN.md` still list DEC-07 as Open; the C-06 JSON schema could require an integer for `NO_FEASIBLE_WINDOW`; PortHub still shows DEC-07 Open (PortHub is not touched in this task).
- Merge order: DEC-26 (#83), DEC-27 (#84), AI-032 (#85), AI-020 (#86), AI-021 (#88), then this PR (stacked branches).
