# DEC-07 follow-up for the Frontend and Mobile Teams: "no feasible window" on the Part 1 result screen

From: AI Team (task DEC-07, branch `feature/DEC-07-no-feasible-window-storage`, pull request into `develop`) · 2026-12-09
Scope: the Part 1 result screen only. DEC-07 is Closed, Option 1 (approved by the AI Team (Rashwan), 2026-12-09).

## What changes for the screen
When Part 1 finds no feasible window, the Backend now returns a proposal with no windows, plus its blocked periods and their reasons (P4-J1, `GET /api/v1/berthing-requests/{id}/part1-result`, CT-20).

## What the Frontend and Mobile Teams do
1. Show "no feasible window" for this outcome (`NO_FEASIBLE_WINDOW`).
2. List the blocked periods with their reasons (the limiting factors).
3. Show no confirm action: such a proposal can never be confirmed. Staff recompute later, when conditions may have changed.

`NO_FEASIBLE_WINDOW` is a Part 1 run outcome, not a request status; the request status does not change (see the Part 1 diagrams in `UML_Context.md`).

Reference: DEC-07 in `docs/ref/ATLANTECH_Decisions.md`; the CT-20 `Proposed change` row (Backend Team owner, Frontend Team reviewer) is still awaiting approval.
