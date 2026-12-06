# DEC-24 · Part 1 settings: horizon, time step, minimum window, slot
| Field | Value |
|---|---|
| Status | IN REVIEW (documents only; DONE when its PR merges). DEC-24 itself is Closed, Option 1 |
| Owner | AI Team |
| Branch | `feature/DEC-24-part1-settings` (from ``feature/DEC-22-financial-impact-ranking` at `dfe474b``) |
| Plan | documented exception: decision task, no separate plan file. The steps in the user's message of 2026-12-06 are the plan · approved: yes, 2026-12-06 (same message) |
| Updated | 2026-12-06 |

Decision task. No code, config or tests changed.

## Approval
Evidence, quoted from the user's message of 2026-12-06: "My approvals (Rashwan, AI Team, owner of all four decisions), 2026-12-06. This message is my approval of the four decision texts below. Close each decision directly (Status Closed), not as Proposed, and record 'Approved by the AI Team (Rashwan), 2026-12-06'." and "This message is also my plan approval for each of the four tasks (the plan is the steps below) and my APPLY CHANGES for each of them, after your own review and document checks pass."

## Summary of the change
- **`docs/ref/ATLANTECH_Decisions.md`:** the DEC-24 summary row (Open â†’ Closed), the entry's Status row, its Decision row (the user's text) and a follow-ups list; in DEC-30, the TR-21 source cell now reads "DEC-24 (Closed 2026-12-06)" (reference only; DEC-30 stays Open). Source, Owner, Closing task, Affects, the Arabic story, Topic, Options and Recommendation of DEC-24 are unchanged.
- **`docs/ref/ATLANTECH_Contracts.md`:** one `Proposed change` row in the CT-18 header table (**Proposed v1.2** on this branch, corrected to v1.4 in the DEC-27 branch) with the four Part 1 values and bounds, awaiting the Backend Team as reviewer. CT-18's Status row is unchanged. **Version note:** on the DEC-24 branch the row says Proposed v1.2, because this repository's CT-18 stops at Approved v1.1. PortHub `main` already has CT-18 Approved v1.2 (2026-12-04, DEC-61/DEC-62) and v1.3 (2026-12-06, P3-I2), so the correct number is Proposed v1.4. The fix is in the DEC-27 branch (`feature/DEC-27-tidal-constants-datum`); this copy of CT-18 is synced by the DEC-64 follow-up.
- **`docs/tasks/status/DEC-24.md`:** this record.
- **`docs/tasks/WORK_STATUS.md`:** this task's row.

## Verification
**Code tests: NOT APPLICABLE.** Only documents changed.

**Document checks (2026-12-06):**
- `git diff --check`: exit 0, no output.
- Table cells: the summary row has 5 cells like its header; the entry's rows have 2 cells; the CT-18 Proposed change row has 2 cells.
- Line endings: every line of the changed files is CRLF.
- Cited IDs exist: OD-09 (the entry's Source), DEC-26, DEC-30 (TR-21), AI-047, AI-048, AI-009, CT-18 آ§4 and its four keys, DEC-59.
- No conflict with a Closed decision or an approved contract: CT-18 آ§4 already lists the four keys and the rule that the minimum window is a multiple of the step; the bounds are new and proposed only.

## Contract / decision items
- **DEC-24:** Closed, Option 1 (2026-12-06), approved by the AI Team (Rashwan).
- **CT-18:** Proposed v1.2 `Proposed change` row on this branch (corrected to v1.4 in the DEC-27 branch); awaits the Backend Team (reviewer). CT-18 stays Approved v1.1.
- **DEC-30 TR-21:** reference only; DEC-30 stays Open.

## Review findings
Local manual review of the diff in this session: the changed lines are exactly those listed above. No Critical or Important findings. No remote PR review has happened yet; `gh` is not logged in on this machine, so the PR must be opened from the pushed branch.

## Open questions / follow-ups
1. AI-048 decides how hourly forecast values are used at 30-minute steps, and the gap tolerance (DEC-30 TR-21).
2. The horizon stays within the providers' forecast length (DEC-26).
3. Marine Safety Officer review when available.
4. The values go into `contracts/ai/seed-spec.json` with the next AI-009 delivery.
5. CT-18 version number: corrected from v1.2 to v1.4 in the DEC-27 branch (see the version note).
- PortHub is not touched in this task.
