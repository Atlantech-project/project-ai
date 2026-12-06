# DEC-22 · Financial-impact data in ranking
| Field | Value |
|---|---|
| Status | IN REVIEW (documents only; DONE when its PR merges). DEC-22 itself is Closed, Option 1 |
| Owner | AI Team |
| Branch | `feature/DEC-22-financial-impact-ranking` (from `origin/develop` at `5ed4e0a`) |
| Plan | documented exception: decision task, no separate plan file. The steps in the user's message of 2026-12-06 are the plan · approved: yes, 2026-12-06 (same message) |
| Updated | 2026-12-06 |

Decision task. No code, config or tests changed.

## Approval
Evidence, quoted from the user's message of 2026-12-06: "My approvals (Rashwan, AI Team, owner of all four decisions), 2026-12-06. This message is my approval of the four decision texts below. Close each decision directly (Status Closed), not as Proposed, and record 'Approved by the AI Team (Rashwan), 2026-12-06'." and "This message is also my plan approval for each of the four tasks (the plan is the steps below) and my APPLY CHANGES for each of them, after your own review and document checks pass."

## Summary of the change
- **`docs/ref/ATLANTECH_Decisions.md`:** the DEC-22 summary row (Open → Closed), the entry's Status row, its Decision row (the user's text) and a follow-ups list under the entry. In the AI-055 entry: the Affects cell now says DEC-22 is Closed, Option 1, and the follow-up line that said financial ranking "waits for DEC-22 (Open)" now says DEC-22 is Closed, Option 1. Source, Owner, Closing task, Affects, the Arabic story, Topic, Options and Recommendation of DEC-22 are unchanged.
- **`docs/ref/ATLANTECH_Contracts.md`:** not changed (the decision lists no contract change).
- **`docs/tasks/status/DEC-22.md`:** this record.
- **`docs/tasks/WORK_STATUS.md`:** this task's row.

## Verification
**Code tests: NOT APPLICABLE.** Only documents changed.

**Document checks (2026-12-06):**
- `git diff --check origin/develop`: exit 0, no output.
- Table cells: the DEC-22 summary row has 5 cells like its header; the entry's rows have 2 cells.
- Line endings: every line of `ATLANTECH_Decisions.md` is CRLF (2586 of 2586).
- Cited IDs exist: OD-06 (the entry's Source), DEC-23, AI-055 and AI-057 (Decisions file), CT-18 (Contracts file), screen P-38 (Decisions file, DEC-43 area).
- No conflict with a Closed decision or an approved contract: DEC-23 (the score) is used as is; no contract text mentions a financial term.

## Contract / decision items
- **DEC-22:** Closed, Option 1 (2026-12-06), approved by the AI Team (Rashwan). No contract change; the seed-spec has no new term.
- **DEC-23, AI-055:** referenced; AI-055's two mentions of DEC-22 updated as above.

## Review findings
Local manual review of the diff in this session: the changed lines are exactly those listed above. No Critical or Important findings. No remote PR review has happened yet.

## Open questions / follow-ups
1. Architecture §8.8 "then by financial impact" to be aligned by its owner.
2. Tell the Backend and Frontend teams that P-38 shows no cost.
3. PortHub is not touched in this task.
