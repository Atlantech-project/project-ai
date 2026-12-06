# DEC-27 · Tidal constants source, datum and reference
| Field | Value |
|---|---|
| Status | IN REVIEW (documents only; DONE when its PR merges). DEC-27 itself is Closed, Option 1 |
| Owner | AI Team |
| Branch | `feature/DEC-27-tidal-constants-datum` (from ``feature/DEC-26-weather-providers` at `41321fb``) |
| Plan | documented exception: decision task, no separate plan file. The steps in the user's message of 2026-12-06 are the plan · approved: yes, 2026-12-06 (same message) |
| Updated | 2026-12-06 |

Decision task. No code, config or tests changed.

## Approval
Evidence, quoted from the user's message of 2026-12-06: "My approvals (Rashwan, AI Team, owner of all four decisions), 2026-12-06. This message is my approval of the four decision texts below. Close each decision directly (Status Closed), not as Proposed, and record 'Approved by the AI Team (Rashwan), 2026-12-06'." and "This message is also my plan approval for each of the four tasks (the plan is the steps below) and my APPLY CHANGES for each of them, after your own review and document checks pass."

## Summary of the change
- **`docs/ref/ATLANTECH_Decisions.md`:** the DEC-27 summary row (Open â†’ Closed), the entry's Status row, its Decision row (the user's text) and a follow-ups list. In DEC-30, a second `Proposed change` row on TR-07 (RMSE <= 0.05 m, maximum absolute error <= 0.10 m, high and low water times within 30 minutes, over at least 30 days), awaiting the AI Team; DEC-30 stays Open and the TR-07 register row is unchanged. Source, Owner, Closing task, Affects, the Arabic story, Topic, Options and Recommendation of DEC-27 are unchanged.
- **`docs/ref/ATLANTECH_Contracts.md`:** not changed (the decision lists no contract change).
- **`docs/tasks/status/DEC-27.md`:** this record.
- **`docs/tasks/WORK_STATUS.md`:** this task's row.

## Verification
**Code tests: NOT APPLICABLE.** Only documents changed.

**Document checks (2026-12-06):**
- `git diff --check`: exit 0, no output.
- Table cells: the summary row has 5 cells like its header; the entry's rows have 2 cells; the new DEC-30 Proposed change row has 2 cells.
- Line endings: every line of the changed files is CRLF.
- Cited IDs exist: OD-13 and RSK-05 (the entry's Source), DEC-26, DEC-30 (TR-07), AI-021, AI-042, P2-F5, and the columns `navigation_channel.depth_datum`, `berth.depth_datum` and `tide_constituent_sets.datum_reference`, all present in `docs/ref/db/schema.sql`.
- No conflict with a Closed decision or an approved contract: DEC-30 stays Open, the tolerance is only proposed; DEC-26's offset use is consistent.

## Contract / decision items
- **DEC-27:** Closed, Option 1 (2026-12-06), approved by the AI Team (Rashwan).
- **DEC-30:** Proposed change row on TR-07; awaits the AI Team. DEC-30 stays Open.
- **DEC-26:** referenced only. No contract changed.

## Review findings
Local manual review of the diff in this session: the changed lines are exactly those listed above. No Critical or Important findings. No remote PR review has happened yet; `gh` is not logged in on this machine, so the PR must be opened from the pushed branch.

## Open questions / follow-ups
1. Confirm with port charts that charted channel and berth depths are on Chart Datum equal to LAT (Backend / domain reviewer).
2. `tide_constituent_sets` has no source, licence or epoch column: AI-021 records them in its provenance file and `version_label`.
3. FES2022 cross-check if an AVISO+ account is obtained.
- PortHub is not touched in this task.
