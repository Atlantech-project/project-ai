# DEC-26 · Weather and marine providers
| Field | Value |
|---|---|
| Status | IN REVIEW (documents only; DONE when its PR merges). DEC-26 itself is Closed, Option 1 |
| Owner | AI Team |
| Branch | `feature/DEC-26-weather-providers` (from ``feature/DEC-24-part1-settings` at `4f9a7bc``) |
| Plan | documented exception: decision task, no separate plan file. The steps in the user's message of 2026-12-06 are the plan · approved: yes, 2026-12-06 (same message) |
| Updated | 2026-12-06 |

Decision task. No code, config or tests changed.

## Approval
Evidence, quoted from the user's message of 2026-12-06: "My approvals (Rashwan, AI Team, owner of all four decisions), 2026-12-06. This message is my approval of the four decision texts below. Close each decision directly (Status Closed), not as Proposed, and record 'Approved by the AI Team (Rashwan), 2026-12-06'." and "This message is also my plan approval for each of the four tasks (the plan is the steps below) and my APPLY CHANGES for each of them, after your own review and document checks pass."

## Summary of the change
- **`docs/ref/ATLANTECH_Decisions.md`:** the DEC-26 summary row (Open â†’ Closed), the entry's Status row, its Decision row (the user's text) and a follow-ups list. Source, Owner, Closing task, Affects, the Arabic story, Topic, Options and Recommendation are unchanged. DEC-21's follow-up 5 is not edited; DEC-26's follow-ups say it is answered here.
- **`docs/ref/ATLANTECH_Contracts.md`:** the CT-18 `Proposed change` row (added by DEC-24, Proposed v1.2) now also carries `weather_pull_hours` = 6 (min 1, max 24), its reason and evidence lines name DEC-26. CT-18's Status row is unchanged (Approved v1.1; see the version note in the DEC-24 record).
- **`docs/tasks/status/DEC-26.md`:** this record.
- **`docs/tasks/WORK_STATUS.md`:** this task's row.

## Verification
**Code tests: NOT APPLICABLE.** Only documents changed.

**Document checks (2026-12-06):**
- `git diff --check`: exit 0, no output.
- Table cells: the summary row has 5 cells like its header; the entry's rows have 2 cells; the CT-18 Proposed change row still has 2 cells.
- Line endings: every line of the changed files is CRLF.
- Cited IDs exist: OD-12 and RSK-04 (the entry's Source), DEC-21, DEC-24, DEC-27, AI-020, AI-040, AI-043, CT-18 آ§4 `weather_pull_hours`, `environment_forecast_points.sea_level`. AIBD-031 is cited by the backlog (AI-040 requirements) but its source document (`ATLANTECH_AI_BACKEND_DEPENDENCIES.md`) is not in this repository.
- No conflict with a Closed decision or an approved contract: DEC-12 and DEC-21 are untouched; CT-12/CT-10 `source` free text (DEC-26) is consistent.

## Contract / decision items
- **DEC-26:** Closed, Option 1 (2026-12-06), approved by the AI Team (Rashwan).
- **CT-18:** `weather_pull_hours` added to the Proposed v1.2 row; awaits the Backend Team. CT-18 stays Approved v1.1.
- **DEC-27, DEC-21:** referenced only.

## Review findings
Local manual review of the diff in this session: the changed lines are exactly those listed above. No Critical or Important findings. No remote PR review has happened yet; `gh` is not logged in on this machine, so the PR must be opened from the pushed branch.

## Open questions / follow-ups
1. Buy the commercial plans before production (AI Team with the project lead).
2. Outbound internet from the port server (AIBD-031).
3. `weather_pull_hours` = 6 (backlog AI-040).
4. Open-Meteo coastal tide and current accuracy: checked in AI-043.
5. DEC-21 follow-up 5 is answered here.
- PortHub is not touched in this task.
