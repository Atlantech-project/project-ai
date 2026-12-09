# DEC-07 follow-up for the Backend Team: storing a NO_FEASIBLE_WINDOW result

From: AI Team (task DEC-07, branch `feature/DEC-07-no-feasible-window-storage`, pull request into `develop`) · 2026-12-09
Scope: what the Backend changes now that DEC-07 is Closed, Option 1 (approved by the AI Team (Rashwan), 2026-12-09). Nothing here edits PortHub.

## What was decided
When Part 1 finds no feasible window, the AI worker still inserts one `entry_window_proposals` row (status `PROPOSED`, the same `forecast_run_id` and `tide_prediction_run_id`, `peak_congestion_score` as computed or NULL) with its `blocked_periods` rows and no `feasible_windows` rows, in the same result transaction, and sets `part1_runs.entry_window_proposal_id` to it. A proposal with no windows can never be `CONFIRMED` (`chk_ewp_confirmed` needs `confirmed_window_id`). A rerun follows the normal rule: the Backend marks the earlier proposal `REPLACED`.

## What the Backend does
1. **Comment (next migration batch, CT-17 §7, PS-01).** Change the comment on `part1_runs.entry_window_proposal_id` to exactly: `set whenever a proposal is inserted`. Comment only; no column, constraint or grant changes.
2. **C-06 field rule (CT-14).** For `PART1_RUN`, `entry_window_proposal_id` is an integer with both `WINDOWS_FOUND` and `NO_FEASIBLE_WINDOW`. It is `null` only with `ENV_DATA_UNAVAILABLE` and with `status = FAILED`. Handle a `NO_FEASIBLE_WINDOW` message by reading that proposal, not by treating the id as absent.
3. **Part 1 result endpoint (P4-J1, `GET /api/v1/berthing-requests/{id}/part1-result`, CT-20).** For a `NO_FEASIBLE_WINDOW` proposal return its blocked periods with their reasons and an empty windows list, and never offer it for confirmation (the confirm action must be rejected for a proposal with no windows).

## Contract rows awaiting the Backend Team
`docs/ref/ATLANTECH_Contracts.md` carries three `Proposed change` rows dated 2026-12-09 (DEC-07): CT-14 (C-06 fields table wording), CT-17 (§7 condition cell becomes "Required: DEC-07 Closed, Option 1") and CT-20 (the common rule that said `proposal` may be null on `NO_FEASIBLE_WINDOW`). They stay Proposed until the Backend Team approves them.

Note: `contracts/ai/c06-completion.schema.json` already allows an integer with `NO_FEASIBLE_WINDOW` (it forces an integer only for `WINDOWS_FOUND`). Making it required for `NO_FEASIBLE_WINDOW` is a separate schema change, not part of DEC-07.

Reference: DEC-07 in `docs/ref/ATLANTECH_Decisions.md`.
