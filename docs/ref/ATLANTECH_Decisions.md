# ATLANTECH — Decisions, Conflicts and Open Points

This file lists every decision that must be closed before implementation, every conflict between the source documents, and every open point. Each item has a fixed ID from `DEC-01` to `DEC-65`.

- **Closing task:** has the same ID as the item and belongs to the owner team. It sits in the sprint where the first task that needs the decision starts, and is closed at that sprint's FRR or earlier.
- **Status:** `Open` needs a decision by its closing sprint. `Closed` is already settled and kept for reference.
- **Recommendation:** my proposal based on the documents. The final decision is written in the "Decision" row when the Leads Council closes the item.
- **القصة:** under each item, a short story in Arabic that explains where the problem is.

**Single source of truth.** This file is the only record of project decisions; there is no separate decision log. Every change is made directly in the entry it concerns:

- **Edit, don't duplicate.** Update the existing `DEC-` entry for its topic. A decision that belongs to one AI task and has no `DEC-` ID goes in [AI task decisions](#ai-task-decisions), keyed by the task ID. New official `DEC-` IDs are never assigned outside the Leads Council.
- **Proposed until approved.** A proposed change is written as a `Proposed change` row in the entry's table (date · task · change · reason · evidence · awaiting whom); the Status and Decision rows stay as they are until the owner approves it.
- **Approved.** The approval is written into the Status and Decision rows, with who approved it and when, and the `Proposed change` row is removed.
- **Follow-ups.** A sub-detail left unresolved by an approved decision is listed under the entry as a follow-up; it does not reopen the decision.

## Summary

| ID | Item | Owner | Status | Close by |
| --- | --- | --- | --- | --- |
| DEC-01 | AI completion signal | Backend Team | Closed | Sprint 1 |
| DEC-02 | Who writes status transitions, history, audit and run rows | Backend Team | Closed | Sprint 1 |
| DEC-03 | Location of the shared validation rule sets (override, yard adjustment, BAPLIE correction, window re-check) | AI Team | Closed | Sprint 1 |
| DEC-04 | Job envelope, versioning, retries and stale-run timeout | AI Team | Closed | Sprint 1 |
| DEC-05 | SSE source for the dashboard | Backend Team | Closed | Sprint 1 |
| DEC-06 | Joint solve scope: which requests may change per trigger | AI Team | Closed | Sprint 1 |
| DEC-07 | Storing a NO_FEASIBLE_WINDOW result | AI Team | Closed | Sprint 5 |
| DEC-08 | Database read source and worker privileges | Backend Team | Closed | Sprint 1 |
| DEC-09 | Where deviation thresholds live | Backend Team | Closed | Sprint 6 |
| DEC-10 | Scope of the AI FastAPI service | AI Team | Closed | Sprint 1 |
| DEC-11 | Redis persistence | Backend Team | Closed | Sprint 3 |
| DEC-12 | AI `port_settings` keys | AI Team | Closed | Sprint 1 |
| DEC-13 | Who keeps the OpenAPI file current | Backend Team | Closed | Sprint 1 |
| DEC-14 | C-01 · Part 1 run | AI Team | Closed | Sprint 1 |
| DEC-15 | C-02 · Part 2 solve | AI Team | Closed | Sprint 1 |
| DEC-16 | C-03 · Yard placement | AI Team | Closed | Sprint 1 |
| DEC-17 | C-04 · BAPLIE parse | AI Team | Closed | Sprint 1 |
| DEC-18 | C-05 · Validation | AI Team | Closed | Sprint 1 |
| DEC-19 | C-06 · Completion message | AI Team | Closed | Sprint 1 |
| DEC-20 | Tug requirement formula | AI Team | Closed | Sprint 2 |
| DEC-21 | Phase 1 delay-risk rule | AI Team | Closed | Sprint 3 |
| DEC-22 | Financial-impact data in ranking | AI Team | Closed | Sprint 4 |
| DEC-23 | Objective terms, weights and number of options | AI Team | Closed | Sprint 1 |
| DEC-24 | Part 1 settings: horizon, time step, minimum window, slot | AI Team | Closed | Sprint 4 |
| DEC-25 | Uncertainty margin and window confidence | AI Team | Closed | Sprint 3 |
| DEC-26 | Weather and marine providers | AI Team | Closed | Sprint 4 |
| DEC-27 | Tidal constants source, datum and reference | AI Team | Closed | Sprint 4 |
| DEC-28 | Definition of moves | AI Team | Closed | Sprint 3 |
| DEC-29 | Yard recommendation method, objective and confidence | AI Team | Closed | Sprint 3 |
| DEC-30 | Numeric thresholds register | AI Team | Open | Sprint 2 |
| DEC-31 | Part 3 scheduling host | AI Team | Open | Sprint 6 |
| DEC-32 | Availability semantics for pilots and tug masters | AI Team | Closed | Sprint 3 |
| DEC-33 | Manual-planning baseline | AI Team | Open | Sprint 7 |
| DEC-34 | Building A4 rules on synthetic data | AI Team | Closed | Sprint 3 |
| DEC-35 | Sign-in identifier | Backend Team | Closed | Sprint 1 |
| DEC-36 | One role per user vs role history | Backend Team | Closed | Sprint 2 |
| DEC-37 | "Reject with reason" on P-44 and P-47 | Backend Team | Open | Sprint 6 |
| DEC-38 | Where to activate the tide constituent set | UI/UX Team | Closed | Sprint 3 |
| DEC-39 | CT Supervisor status list | Backend Team | Closed | Sprint 6 |
| DEC-40 | Mobile Acknowledge event type and payload | Backend Team | Closed | Sprint 6 |
| DEC-41 | Automatic sync right after saving an event while online | Mobile Team | Closed | Sprint 4 |
| DEC-42 | Staff pages on the tablet and a provisioning screen | Leads Council | Closed | Sprint 2 |
| DEC-43 | Recommendation confidence field on P-38 | AI Team | Open | Sprint 6 |
| DEC-44 | Storing the clock-skew review note | Backend Team | Closed | Sprint 6 |
| DEC-45 | Display time zone | Frontend Team | Open | Sprint 1 |
| DEC-46 | Supported browsers and viewports | Frontend Team | Open | Sprint 1 |
| DEC-47 | Backend environment for development and testing | Backend Team | Closed | Sprint 2 |
| DEC-48 | Field roles on the web | Leads Council | Closed | Sprint 2 |
| DEC-49 | Status and error colours and the icon set | UI/UX Team | Closed | — |
| DEC-50 | BAPLIE correction and withdraw | Leads Council | Closed | — |
| DEC-51 | Shared berths | Leads Council | Closed | — |
| DEC-52 | Boat management (P-61) | Leads Council | Closed | — |
| DEC-53 | Screens baseline | Leads Council | Closed | — |
| DEC-54 | Licence, SaaS and READ_ONLY in the task files | Leads Council | Closed | — |
| DEC-55 | TIMING and NCT recommendation producers | Leads Council | Closed | — |
| DEC-56 | SaaS API location and licence signing key | Leads Council | Closed | — |
| DEC-57 | Port API status codes, error catalogue and version token | Backend Team | Closed | — |
| DEC-58 | Field task details from the CT-07 Mobile review | Backend Team | Closed | — |
| DEC-59 | `port_settings` min and max, and CHAMPION `deployed_at` | Backend Team | Closed | Sprint 2 |
| DEC-60 | Mobile sign-in from a revoked device | Backend Team | Closed | P1-C3 |
| DEC-61 | Yard zone type `EMPTY` | Backend Team | Closed | P2-F4 |
| DEC-62 | Berthing request limits as Backend `port_settings` keys | Backend Team | Closed | P3-G1 |
| DEC-63 | Server log of mobile sync events and event history by period | Backend Team | Closed | P5-O2 |
| DEC-64 | BAPLIE auto-match by vessel and carrier voyage | Leads Council | Closed | P3-H2 |
| DEC-65 | Part 3 model registry: `w_part3` registers versions, the Backend promotes | Backend Team | Closed | DEC-65 |

## Backend–AI integration decisions

### DEC-01 · AI completion signal

| | |
| --- | --- |
| Source | D-01 · OD-01 · AIBD-010 |
| Owner | Backend Team |
| Status | Closed |
| Closing task | DEC-01 · Sprint 1 |
| Affects | P3-I3 · AI-011 · CT-14 |
| Decision | Closed (2026-10-27), full text in CT-14 v1.0. Option 1: after commit the worker RPUSHes C-06 to `queue:ai-results`; a supervised consumer (`php artisan ai:consume-results`, BLPOP) handles it; a poller every 30 s is the safety net (runs DONE/FAILED with `result_handled_at IS NULL`, and `drift_measurements` with `is_drifted = 1` and `notified_at IS NULL`). De-duplication: `result_handled_at` claim on run tables, Redis key on `job_id` for VALIDATION and PART3_EVALUATION. |

<div dir="rtl">

**القصة.** الموظف داس "موافقة الجمارك"، والـ AI حسب نوافذ الدخول وكتبها في الـ database. بس الـ Laravel مايعرفش إن الـ AI خلص، فالشاشة فاضلة واقفة على "جاري الحساب" لحد ما حد يعمل refresh. محتاجين طريقة الـ AI يقول بيها للـ Backend "أنا خلصت".

</div>

**Topic.** Laravel must learn that a worker finished so it can send SSE and notifications within 5 seconds of the commit. No mechanism is documented.

**Options:**

1. After committing, the worker pushes a JSON message (RPUSH) to a list named `queue:ai-results`; the Backend runs a consumer as a supervised artisan command.
2. A Backend poller reads the run tables at intervals (slower).
3. MySQL change capture (new infrastructure).

**Recommendation.** Option 1 with a poller as a safety net. Both teams agree, and it needs no new infrastructure because Redis is already there.

### DEC-02 · Who writes status transitions, history, audit and run rows

| | |
| --- | --- |
| Source | D-02 · OD-02 · AIBD-011 · AIBD-013 · AIBD-025 · INT-B11 (amendment) |
| Owner | Backend Team |
| Status | Closed |
| Closing task | DEC-02 · Sprint 1 |
| Affects | P3-I2 · P4-K1 · P4-K3 · AI-058 · AI-059 |
| Decision | Closed (2026-10-27), full text in CT-15 v1.0. Option 1: the Backend creates run rows, writes every request transition, history row and audit entry, and closes old rows (REPLACED, ACTIVE, CONFIRMED, REJECTED); workers insert new rows and complete only their own run (guarded by `status = 'RUNNING'`). `solver_version` is set by the Backend from `port_settings` and overwritten by the worker if different. The yard worker's `lifecycle_status` write is limited to GENERATED / GENERATION_FAILED. **Amended (2026-12-27, INT-B11, option (a), as the AI Team recommended; decided by the Backend lead, AI Team review and Leads Council notice pending):** one exception to "the Backend closes old rows". When `w_part2` writes a new `INITIAL` recommendation for a request that already has a current one, it first sets that one to `REPLACED`, in the same transaction. Only `PENDING_REVIEW` and `MODIFIED_BY_STAFF` may be replaced this way, never `CONFIRMED`. The audit entry stays with the Backend, on C-06. Rules in CT-10 v1.3 and CT-15 v1.4. |

<div dir="rtl">

**القصة.** لو الـ AI والـ Backend الاتنين بيغيّروا حالة الطلب، ممكن الاتنين يكتبوا في نفس اللحظة والحالة تبوظ، أو الـ history يتسجل مرتين، أو يتسجل من غير audit. لازم يبقى فيه "صاحب" واحد بس لحالة الطلب.

</div>

**Topic.** Request status (SM-4), its history and its audit need a single writer. `solver_runs.solver_version` is mandatory and only the worker knows it.

**Options:**

1. The Backend writes every request transition, history row and audit entry, and creates the run row as QUEUED before enqueueing. The AI writes run progress and result tables only.
2. The AI writes everything in its result transaction.

**Recommendation.** Option 1 (agreed). The Backend writes `solver_version` from `port_settings`; the worker overwrites it if different.

**Why the amendment (INT-B11).** `uq_rec_active` allows one current `INITIAL` recommendation per request (`PENDING_REVIEW`, `MODIFIED_BY_STAFF` or `CONFIRMED`). If the Backend replaced the old version only after C-06, the new row could never be inserted, so a regeneration always failed. Options considered:

- (a) `w_part2` replaces the previous version in its result transaction. **Chosen:** a failed or infeasible solve writes nothing, so the previous version stays current (FR-RC-15).
- (b) The Backend replaces it before it enqueues the solve. A failed solve would leave the request with no current version, against FR-RC-15.
- (c) A new status outside `active_key` until C-06 is handled. A schema and vocabulary change for the same result.

### DEC-03 · Location of the shared validation rule sets (override, yard adjustment, BAPLIE correction, window re-check)

| | |
| --- | --- |
| Source | D-03 · OD-03 · AIBD-008 · AIBD-034 |
| Owner | AI Team |
| Status | Closed |
| Closing task | DEC-03 · Sprint 1 |
| Affects | P4-K4 · P6-P3 · P3-H6 · AI-060 · AI-067 · AI-F03 · CT-13 |
| Decision | Closed (2026-10-27), full text in CT-13 v1.0. Option 1 (async on a worker), since FastAPI is cancelled (DEC-10): override and yard adjustment on `queue:validate` (`w_validate`, SELECT only); BAPLIE correction on `queue:edi` with `source = STAGED_PAYLOAD`; window re-check stays in Laravel. Violations are warnings (override with a reason, audited as SAFETY_EXCEPTION); no result within `validation_timeout_seconds` → change refused (fail closed). |

<div dir="rtl">

**القصة.** الـ AI اقترح الرصيف B12 للسفينة. الموظف عمل override وغيّره لـ B7، بس B7 أقل عمق من الغاطس بتاع السفينة. القاعدة اللي بتمنع ده مكتوبة في كود الـ AI بس. لو الـ Backend كتب نسخة تانية من القاعدة، النسختين ممكن يختلفوا مع الوقت. ولو سأل الـ AI في الخلفية، الموظف هيستنى. لازم نحدد القواعد دي هتعيش فين.

</div>

**Topic.** The same hard rules must apply in two places: when the AI generates a result and when a user edits it. The teams disagree: the AI wants a background job, the Backend wants the check inside Laravel.

**Options:**

1. Async job on the worker (C-05): one Python implementation; the user waits for the result over SSE.
2. A second copy of the rules in Laravel with shared test vectors: instant answer, but two codebases that must stay identical.
3. A synchronous endpoint on the AI FastAPI service: Laravel calls it and waits; the rules are written once in Python.

**Recommendation.** Option 3 for override and yard adjustment: an instant answer (422 with the broken constraint) and a single implementation. BAPLIE correction stays async on `queue:edi` because it is heavy. If FastAPI is unreachable the Backend refuses the change (fail closed). The window re-check stays in Laravel: it confirms the proposal is the latest and the forecast run is still the newest.

### DEC-04 · Job envelope, versioning, retries and stale-run timeout

| | |
| --- | --- |
| Source | D-04 · OD-22 |
| Owner | AI Team |
| Status | Closed |
| Closing task | DEC-04 · Sprint 1 |
| Affects | P3-I1 · AI-011 · CT-08 |
| Decision | Closed (2026-10-27): Option 1. JSON envelope pushed with RPUSH on unprefixed queue names (`queue:part1`, `queue:part2`, `queue:yard`, `queue:edi`, `queue:validate`), `contract_version = "1.0"`; payload schemas per job type referenced from `envelope.schema.json` (CT-08). Retries: Part 1 up to `part1_max_retries` (3), other jobs once, VALIDATION never. A run RUNNING longer than `run_stale_after_seconds` is marked FAILED / TIMEOUT by the Backend sweeper (`part1_run_timeout_seconds` from DEC-14 is dropped). Full envelope, worker and error-category rules in CT-08 v1.0 (approved 2026-10-30 on Backend Team sign-off). |

<div dir="rtl">

**القصة.** الـ Laravel بيحط الـ jobs في Redis بصيغة PHP، والـ worker مكتوب Python ومش هيعرف يقراها. ولو الـ worker وقع وهو شغال، الـ run هيفضل "RUNNING" للأبد. محتاجين نتفق على شكل الرسالة، ونعيد المحاولة كام مرة، وإمتى نعتبر الـ run مات.

</div>

**Topic.** The default Laravel queue format serialises PHP classes that Python cannot read.

**Options:**

1. JSON envelope pushed with RPUSH onto the documented queue name, `contract_version = "1.0"`.
2. Laravel job classes with a decoder in Python.

**Recommendation.** Option 1 (agreed), with unprefixed key names. Retries: Part 1 up to 3 (documented), others once. A run left RUNNING longer than `run_stale_after_seconds` is marked FAILED.

### DEC-05 · SSE source for the dashboard

| | |
| --- | --- |
| Source | D-06 |
| Owner | Backend Team |
| Status | Closed |
| Closing task | DEC-05 · Sprint 1 |
| Affects | P3-I4 · FE-033 · CT-05 |
| Decision | Closed (2026-10-30): Option 1. A Laravel streamed endpoint, `GET /api/v1/events`, filtered by role and terminal, with `Last-Event-ID` catch-up from a short-lived Redis store. Reverb for mobile only. Risk for P3-I4: each open browser holds a PHP worker, so limit the connection time and size the worker pool. |

<div dir="rtl">

**القصة.** الـ dashboard لازم يتحدث لحظيًا من غير refresh. محدش اتفق الأحداث دي بتطلع منين وبأي شكل. فالـ Frontend مش هيعرف يبني الـ SSE client، والـ Backend مش هيعرف يبني الـ endpoint.

</div>

**Topic.** The AI documents do not say what feeds the SSE.

**Options:**

1. A Laravel streamed endpoint reading from a short-lived events store (Redis); Reverb for mobile only.
2. Reverb for both web and mobile.

**Recommendation.** Option 1 (Backend position): `GET /api/v1/events` filtered by role and terminal, with `Last-Event-ID` catch-up.

### DEC-06 · Joint solve scope: which requests may change per trigger

| | |
| --- | --- |
| Source | D-07 · OD-08 |
| Owner | AI Team |
| Status | Closed |
| Closing task | DEC-06 · Sprint 1 |
| Affects | AI-050 · AI-055 · P4-K1 · P4-K5 |
| Decision | Closed (2026-10-27): **Option 2** (changed from the earlier Option 1 note). Only the requests listed in the PART2_SOLVE message are variable; every confirmed plan and every other pending recommendation is fixed capacity. Only the previous current version of a solved request becomes REPLACED: since 2026-12-27 `PENDING_REVIEW` or `MODIFIED_BY_STAFF`, by `w_part2` in its result transaction (DEC-02 amendment, INT-B11). Full rules in CT-10. |

<div dir="rtl">

**القصة.** سفينة جديدة وصلت والـ AI هيحسب لها مكان. هل مسموح يحرّك السفن التانية اللي لسه توصياتها مستنية موافقة؟ ولا يحطها بس في الأماكن الفاضية؟ ولو حرّك سفينة، التوصية القديمة بتاعتها تتلغي؟

</div>

**Topic.** CP-SAT solves for the whole port, so we must define what is fixed and what is variable.

**Options:**

1. Confirmed plans are fixed; pending requests and the trigger request are variable.
2. Only the trigger request is variable.

**Recommendation.** Option 1 (agreed). It defines which pending versions become REPLACED.

### DEC-07 · Storing a NO_FEASIBLE_WINDOW result

| | |
| --- | --- |
| Source | D-08 · OD-10 · PS-01 |
| Owner | AI Team |
| Status | Closed |
| Closing task | DEC-07 · Sprint 5 |
| Affects | P4-J1 · AI-048 |
| Decision | Closed (2026-12-09): Option 1. When Part 1 finds no feasible window, the worker still inserts one entry_window_proposals row (status PROPOSED, the same forecast_run_id and tide_prediction_run_id data versions, peak_congestion_score as computed or NULL) with its blocked_periods rows and no feasible_windows rows, in the same result transaction, and sets part1_runs.entry_window_proposal_id to it. The C-06 PART1_RUN message carries entry_window_proposal_id with both WINDOWS_FOUND and NO_FEASIBLE_WINDOW; it is null only with ENV_DATA_UNAVAILABLE and FAILED. A proposal with no windows can never be CONFIRMED (chk_ewp_confirmed needs confirmed_window_id); the Backend shows it as 'no feasible window' with its blocked periods and reasons. A rerun follows the normal rule: the Backend marks the earlier proposal REPLACED. The only schema change is the note on part1_runs.entry_window_proposal_id: 'set whenever a proposal is inserted' (PS-01). Approved by the AI Team (Rashwan), 2026-12-09. |

<div dir="rtl">

**القصة.** الطقس وحش طول الأيام الجاية، والـ AI مالقاش أي نافذة دخول. لازم يسجل "مفيش نافذة" ومعاها الفترات الممنوعة وسببها. بس الـ schema مايسمحش بفترة ممنوعة من غير proposal.

</div>

**Topic.** `blocked_periods.proposal_id` is mandatory, so a proposal must exist even when no window exists.

**Options:**

1. A proposal with no windows, linked from the run (schema note change only).
2. An unlinked proposal found by request and time.

**Recommendation.** Option 1 (agreed).

**Follow-ups (they don't reopen DEC-07):**

- Backend Team: P4-J1 returns the blocked periods of a `NO_FEASIBLE_WINDOW` proposal and never offers it for confirmation. The `part1_runs.entry_window_proposal_id` comment changes in the next migration batch (CT-17 §7).
- Frontend Team: the Part 1 result screen shows "no feasible window" with the blocked periods and their reasons, and no confirm action (CT-20 v1.1).
- AI Team: AI-048 writes the proposal and its blocked periods for `NO_FEASIBLE_WINDOW`.
- AI-007: the NO_FEASIBLE_WINDOW persistence rule (OD-10) is settled by this decision.

### DEC-08 · Database read source and worker privileges

| | |
| --- | --- |
| Source | D-09 · OD-21 · AIBD-028 |
| Owner | Backend Team |
| Status | Closed |
| Closing task | DEC-08 · Sprint 1 |
| Affects | P3-I5 · AI-013 |
| Decision | Closed (2026-10-27): Option 1. Workers read from the primary; six accounts (`w_part1`, `w_part2`, `w_yard`, `w_edi`, `w_validate`, `w_part3`); no DELETE, no DDL, column-level UPDATE on tables a worker does not own; no `audit_logs` access (the Backend writes all audit entries on C-06). Rule: **workers insert new rows; the Backend retires old ones** (REPLACED / ACTIVE transitions), with one exception for `recommendations` (DEC-02 amendment, 2026-12-27). Full matrix under "Final grants" below. The Backend writes the grants script. |

<div dir="rtl">

**القصة.** لو كل الـ workers داخلين على الـ database بنفس الحساب بكل الصلاحيات، أي bug في الـ parser ممكن يمسح جدول الخطط. ولو قرأوا من نسخة متأخرة، ممكن يحسبوا على رصيف اتحجز من ثواني.

</div>

**Topic.** Each worker must read port state and write only its own results.

**Options:**

1. Read from the primary, one account per worker with limited rights, `audit_logs` INSERT/SELECT only.
2. Read from the replica and tolerate lag.

**Recommendation.** Option 1 (agreed); the Backend writes the grants script.

**Final grants (agreed with the AI Team, 2026-10-27):**

| Account | Queue / trigger | INSERT | UPDATE (columns) |
| --- | --- | --- | --- |
| `w_part1` | `queue:part1` + Part 1 scheduler (weather pull, daily tide, demand forecast) | `entry_window_proposals` · `feasible_windows` · `blocked_periods` · `forecast_runs` (SCHEDULED / ON_DEMAND) · `environment_forecast_points` · `tide_prediction_runs` · `tide_prediction_points` · `demand_forecast_slots` | `part1_runs` (`status`, `outcome`, `retry_count`, `entry_window_proposal_id`, `started_at`, `finished_at`) on its own run only |
| `w_part2` | `queue:part2` | `solver_run_model_versions` · `recommendations` · `recommendation_options` · `recommendation_option_tugs` · `recommendation_rationale_factors` | `solver_runs` (`status`, `objective_value`, `solve_time_ms`, `solver_version`, `result_detail`, `started_at`, `finished_at`) · `recommendations` (`status`, only to `REPLACED`; DEC-02 amendment, INT-B11) |
| `w_yard` | `queue:yard` | `yard_placement_items` | `yard_runs` (`status`, `outcome`, `error_category`, `result_detail`, `worker_version`, `started_at`, `finished_at`) · `terminal_recommendations` (`lifecycle_status`, `confidence`, `rationale_template_id`, `rationale_params`, `failure_reason`) |
| `w_edi` | `queue:edi` (parse and BAPLIE correction) | `baplie_parse_issues` · `containers` (new numbers only) · `container_manifest_entries` | `baplie_parse_runs` (`status`, `outcome`, `error_category`, `retry_count`, `container_count`, `result_detail`, `worker_version`, `started_at`, `finished_at`) · `baplie_files` (`parse_status`, `staged_payload`) · `vessels` (`flag_state`, only when NULL; `call_sign` removed by DEC-64) |
| `w_validate` | `queue:validate` (override and yard-adjustment validation) | — | — |
| `w_part3` | Part 3 scheduler (host per DEC-31) | `evaluation_metrics` · `drift_measurements` · `ml_model_versions` (column-level, no `status`, `deployed_at`, `retired_at`: CHALLENGER rows only, DEC-65) | — |

**Update 2026-10-28:** `retry_count` added to `w_edi` on `baplie_parse_runs` so the grants match CT-15 v1.1, which lists it among the AI columns (backend `feature/CT-15-edi-retry-count`). The full matrix, generated from the grants script, is `contracts/ai/table-ownership.md` (CT-15 output).

**Update 2026-12-27:** `w_part2` gets UPDATE on `recommendations.status` (INT-B11). MySQL limits the column, not the value: that the worker writes only `REPLACED`, and only over `PENDING_REVIEW` or `MODIFIED_BY_STAFF`, is a CT-15 rule that the worker's guarded UPDATE keeps.

**Read grants (all accounts):** SELECT on every port table, except: `users` column-level (`id`, `name`, `is_active`); `license_states` column-level (`mode`, `read_only_reason`); no access to `audit_logs`, `notification_logs`, `user_devices`, `recommendation_reviews` or the SaaS database.

**Done by the Backend, not by workers:**

- `baplie_files.status` (new file → ACTIVE, previous ACTIVE → REPLACED) on C-06 with PARSED.
- The previous `part1_runs` → REPLACED when a new run is enqueued (same as `yard_runs` in CT-11).
- The previous `entry_window_proposals` → REPLACED on C-06 when a new proposal was produced.
- Every `audit_logs` entry, on C-06.
- Marking stale RUNNING runs as FAILED (sweeper, P3-I2).

**Not in the grants now:** `terminal_recommendations` TIMING / STORAGE_ALLOCATION and `storage_allocation_items` (out of MVP, DEC-55); `retraining_runs` until retraining is built (`ml_model_versions` INSERT was granted to `w_part3` by DEC-65; promotion stays with the Backend). Both are added through CT-17.

**Worker health:** each worker writes a Redis key `worker:{name}:heartbeat` (timestamp, version, queue depth; TTL 60 s). No DB grant is needed.

**Rules confirmed by the AI Team (acknowledgement, 2026-10-27):**

- **Final run update is guarded:** `UPDATE <run> SET status = 'DONE' … WHERE id = :run_id AND status = 'RUNNING'`. 0 rows → the Backend replaced the run; the worker rolls back the whole transaction (including inserted proposals or recommendations) and sends no C-06. Applies to `part1_runs`, `solver_runs`, `yard_runs` and `baplie_parse_runs`.
- **Failed weather pull:** `w_part1` inserts a new `forecast_runs` row with `status = FAILED`, `data_stale = 1` and no points; it never updates an older row. "Is the stored data stale?" is computed at read time from the age of the latest SUCCESS run against `part1_stored_data_max_age_hours` (48).
- **Backend reads the current proposal** through `part1_runs.entry_window_proposal_id` of the latest DONE run, never by `status = 'PROPOSED'` (there is a short window with two PROPOSED rows before C-06 is handled). Applies to `GET …/part1-result` and the window re-check on confirm.
- **C-06 for `PART1_RUN`** carries `entry_window_proposal_id` (required when a proposal was inserted, otherwise `null`). Input to DEC-19.

### DEC-09 · Where deviation thresholds live

| | |
| --- | --- |
| Source | D-10 · OD-16 (part) · AIBD-020 |
| Owner | Backend Team |
| Status | Closed |
| Closing task | DEC-09 · Sprint 6 |
| Affects | P5-O6 · P5-O7 |
| Decision | Closed (2026-10-31): Option 1. `port_settings` keys per component type. The numbers come from DEC-30, and the keys are added to `reference-seed.json` then. |

<div dir="rtl">

**القصة.** القاطرة اتأخرت 10 دقايق. هل ده تأخير مهم يستاهل إعادة تخطيط، ولا عادي؟ الحد ده لازم الـ Port Admin يغيّره، بس مفيش مكان في الـ database نحفظه فيه.

</div>

**Topic.** The thresholds that make a delay "significant" per operation type have no place in the schema.

**Options:**

1. `port_settings` keys per component type.
2. A new table.

**Recommendation.** Option 1 (agreed). Edited from P-62.

### DEC-10 · Scope of the AI FastAPI service

| | |
| --- | --- |
| Source | New decision |
| Owner | AI Team |
| Status | Closed |
| Closing task | DEC-10 · Sprint 1 |
| Affects | AI-F01 · AI-F02 · AI-F03 · CT-16 |
| Decision | Closed (2026-10-27): FastAPI is cancelled. Laravel and Python talk only through Redis and MySQL. Validation moves to `queue:validate` (CT-13); health moves to Redis heartbeat keys `worker:{name}:heartbeat` (CT-16). |

<div dir="rtl">

**القصة.** اتقرر إن الـ AI هيبقى ليه APIs بـ FastAPI، بس كل المستندات مبنية على إن الكلام بين الـ Backend والـ AI عن طريق Redis بس. لو ماحددناش الـ FastAPI مسؤول عن إيه، كل تيم هيفترض حاجة. ممكن نلاقي نفس الشغل متعمل مرتين، أو حل CP-SAT واخد ثواني مستني جوه HTTP request.

</div>

**Topic.** The AI will expose APIs with FastAPI. The documents say Laravel and Python talk only through Redis, so the role of FastAPI must be set.

**Options:**

1. FastAPI is an internal API layer on top of the workers: health and readiness of each worker, synchronous validation (DEC-03), and run status for diagnosis. Heavy work (Part 1, Part 2, parsing, yard) stays on the queues.
2. FastAPI replaces the queues and all work becomes HTTP.

**Recommendation.** Option 1. FastAPI is internal to the port server and is not exposed to the web or mobile app. Laravel is its only client, authenticated with a service token header (`X-Service-Token`). FastAPI publishes its own OpenAPI file (CT-16).

### DEC-11 · Redis persistence

| | |
| --- | --- |
| Source | AIBD-029 |
| Owner | Backend Team |
| Status | Closed |
| Closing task | DEC-11 · Sprint 3 |
| Affects | P3-I2 · P6-R6 |
| Decision | Closed (2026-10-31): Option 1. AOF enabled with `appendfsync everysec`, and the P3-I2 sweeper as the safety net. The SSE catch-up store (CT-05) stays short-lived: a client whose events are lost gets `RESYNC`. |

<div dir="rtl">

**القصة.** السيرفر عمل restart، والـ Redis كان فيه 5 jobs لسه ماتنفذتش. من غير persistence الـ jobs دي هتضيع، والطلبات هتفضل "مستنية" على الشاشة ومحدش هيحسبها.

</div>

**Topic.** If Redis goes down, queued jobs may be lost. Persistence is not documented.

**Options:**

1. AOF enabled (`appendfsync everysec`).
2. RDB snapshots only.
3. No persistence; rely on the sweeper that re-queues QUEUED runs.

**Recommendation.** Option 1, with the sweeper (P3-I2) as a safety net.

### DEC-12 · AI `port_settings` keys

| | |
| --- | --- |
| Source | AIBD-021 · PS-02 |
| Owner | AI Team |
| Status | Closed |
| Closing task | DEC-12 · Sprint 1 |
| Affects | AI-012 · P2-F9 |
| Decision | Closed (2026-10-27): Option 1. AI settings live in `port_settings`, edited only by `PORT_GM` with audit and min / max plus cross-field validation on save; workers read them per job without cache. Key list and defaults in CT-18 v1.0. |

<div dir="rtl">

**القصة.** لو وقت الـ solver أو عدد مرات إعادة المحاولة مكتوبين جوه الكود، أي تغيير محتاج developer وdeploy جديد. محتاجين قايمة متفق عليها بالإعدادات اللي الـ Backend يحطها في الـ database والـ AI يقراها.

</div>

**Topic.** AI settings must change without code changes.

**Options:**

1. Proposed list: `weather_pull_hours`, `tide_horizon_days`, `part1_stored_data_max_age_hours` (48), `part1_assessment_horizon_hours`, `part1_time_step_minutes`, `part1_min_window_minutes`, `demand_slot_minutes`, `solver_time_limit_seconds` (10), `solver_options_per_request`, `part1_max_retries` (3), `run_stale_after_seconds`, `part3_evaluation_cron`, `drift_psi_threshold`, `drift_mae_threshold`.
2. Environment variables (cannot change at runtime).

**Recommendation.** Option 1. Undocumented values are set in DEC-24 and DEC-30.

### DEC-13 · Who keeps the OpenAPI file current

| | |
| --- | --- |
| Source | Backend open inputs |
| Owner | Backend Team |
| Status | Closed |
| Closing task | DEC-13 · Sprint 1 |
| Affects | P1-A4 · CT-02 |
| Decision | Closed (2026-10-29): Option 1. The Backend Team is the single owner of the OpenAPI file (CT-02). Its source is project-backend `ATLANTECH/openapi/port-api.yaml`, published unchanged to PortHub `contracts/openapi/port-api.yaml` with `composer contracts:openapi`. Every backend PR that adds or changes an endpoint updates the file in the same PR, opens the paired PortHub PR, and the backend drift test and the Spectral CI check fail otherwise. The API readiness pack (CT-23) links the OpenAPI diff. Decided by Marwan (Backend lead) in P1-A4. |

<div dir="rtl">

**القصة.** الـ Backend غيّر اسم حقل في الـ API ونسي يحدّث الـ OpenAPI. الـ Frontend بنى الشاشة على الاسم القديم، والشاشة وقعت في الـ demo. لازم يبقى فيه صاحب واحد للملف ده وقاعدة إنه يتحدث مع كل تغيير.

</div>

**Topic.** Frontend and Mobile build against the OpenAPI file, so it must stay up to date.

**Options:**

1. The Backend Team is the single owner; any PR that changes an endpoint updates the file in the same PR.
2. Each team updates its own part.

**Recommendation.** Option 1, with an OpenAPI diff in the API readiness pack (CT-23).


## AI contract v1 (C-01 to C-06)

### DEC-14 · C-01 · Part 1 run

| | |
| --- | --- |
| Source | AI contract v1 · AIBD-001 |
| Owner | AI Team |
| Status | Closed |
| Closing task | DEC-14 · Sprint 1 |
| Affects | P3-I7 · P4-J3 · AI-048 · CT-09 |
| Decision | Approved (2026-10-26). Payload schema as proposed by the AI Team: `berthing_request_id` (integer ≥ 1), `reason` (CUSTOMS_APPROVAL / RECOMPUTE / MANUAL_DATA / REOPEN), `manual_forecast_run_id` required only when MANUAL_DATA and forbidden otherwise; `additionalProperties: false`. Backend validates every message against the schema before RPUSH and sends `triggered_by_user_id = null` for CUSTOMS_APPROVAL, the acting user otherwise. Open question to the AI Team: confirm the schema covers `payload` only and is referenced from `envelope.schema.json` (CT-08) when `job_type = PART1_RUN`. |

<div dir="rtl">

**القصة.** بعد موافقة الجمارك، الـ Backend بيبعت للـ AI رسالة "احسب نوافذ الدخول للطلب ده". لو الحقول وأسباب الإعادة مش متفق عليها، الـ AI ممكن يرفض الرسالة أو يحسب غلط. ومفيش حد محدد للـ run ياخد قد إيه قبل ما نعتبره فشل.

</div>

**Topic.** The message that starts the entry-window computation for one request on `queue:part1`.

**Options:**

1. Payload: `berthing_request_id`, `reason` (CUSTOMS_APPROVAL / RECOMPUTE / MANUAL_DATA / REOPEN), `manual_forecast_run_id` when MANUAL_DATA.

**Recommendation.** Approve the proposed payload. The timeout is not documented: proposed `part1_run_timeout_seconds = 120` in `port_settings`.

### DEC-15 · C-02 · Part 2 solve

| | |
| --- | --- |
| Source | AI contract v1 · AIBD-002 to 005 |
| Owner | AI Team |
| Status | Closed |
| Closing task | DEC-15 · Sprint 1 |
| Affects | P4-J3 · P4-K3 · P4-K5 · P5-O7 · AI-058 · CT-10 |
| Decision | Approved (2026-10-26), full text in CT-10 v1.0. Payload-only schema referenced from the envelope. Only one `PART2_SOLVE` QUEUED or RUNNING at a time; triggers arriving meanwhile are merged, so the payload carries a `triggers` list (each entry: `trigger_type`, `berthing_request_ids` min 1, plus `changed_resources` / `operational_plan_id` / `requested_by_user_id` per type, optional `context_note` ≤ 500 for logs only). `payload.trigger_type` = highest precedence (REPLAN > RESOURCE_CHANGE > MANUAL > NEW_REQUEST). `purpose` removed from the payload and derived per request by the AI. `result_detail` is per request, with run outcomes SOLVED / PARTIALLY_SOLVED / NO_FEASIBLE_PLAN / FIFO_FALLBACK / GENERATION_FAILED, a closed STRUCTURAL constraint list, and `failure_reason` only when status = ERROR. |

<div dir="rtl">

**القصة.** نفس الـ worker بيتطلب منه 4 حاجات مختلفة: توصية جديدة، إعادة توليد، رصيف اتعطل، أو سفينة اتأخرت. كل حالة ليها بيانات مختلفة، ولو الرسالة مش واضحة الـ AI مش هيعرف هو بيحل مشكلة إيه بالظبط.

</div>

**Topic.** The message for solve, regenerate, resource change and delay re-plan on `queue:part2`.

**Options:**

1. Payload: `trigger_type` (NEW_REQUEST / MANUAL / RESOURCE_CHANGE / REPLAN), `berthing_request_ids`, `purpose` (INITIAL / DELAY_REPLAN), `changed_resource`, `operational_plan_id`, `context_note`; plus the `result_detail` shape with the outcome and binding constraints.

**Recommendation.** Approve as proposed. `context_note` is stored in logs only.

### DEC-16 · C-03 · Yard placement

| | |
| --- | --- |
| Source | AI contract v1 · AIBD-006 |
| Owner | AI Team |
| Status | Closed |
| Closing task | DEC-16 · Sprint 1 |
| Affects | P6-P1 · AI-066 · CT-11 |
| Decision | Approved (2026-10-27), full text in CT-11 v1.0. Payload-only schema with `terminal_recommendation_id` and `operational_plan_id` (both required). Runs on a new `queue:yard` with its own worker. Run tracking in a new `yard_runs` table (Backend adds it through CT-17; `run_id = yard_runs.id`). Regeneration reuses the same `terminal_recommendations` row and marks older active runs REPLACED. Partial placement → `YARD_REC_GENERATED` with unplaced containers and reason codes in `yard_runs.result_detail`; none placed → `GENERATION_FAILED` / `INFEASIBLE`. `yard_slot_id` is filled for every placed container, as a recommendation, not a reservation: the Backend reserves nothing and only checks the slot at accept and at export; `confidence` per DEC-29 (edited 2026-11-07 by the Leads Council, DEC-29; previously "always NULL in v1" and "preferred-zone share (DEC-29 Option A)"). CT-11 v1.2 follows. |

<div dir="rtl">

**القصة.** الخطة اتأكدت لسفينة حاويات، والـ Backend لازم يطلب من الـ AI توصية أماكن الحاويات في الساحة. محتاجين نتفق على شكل الطلب، ونتفق كمان إن الـ AI بيقترح بس ومش بيحجز أماكن بنفسه.

</div>

**Topic.** The yard recommendation message on `queue:part2`.

**Options:**

1. Payload: `terminal_recommendation_id` (in YARD_REC_REQUESTED) and `operational_plan_id`. The worker never reserves a slot.

**Recommendation.** Approve as proposed.

### DEC-17 · C-04 · BAPLIE parse

| | |
| --- | --- |
| Source | AI contract v1 · AIBD-007 |
| Owner | AI Team |
| Status | Closed |
| Closing task | DEC-17 · Sprint 1 |
| Affects | P3-H3 · AI-030 · AI-033 · CT-12 |
| Decision | Approved (2026-10-27), full text in CT-12 v1.0: the Backend proposal accepted by the AI Team. Payload `baplie_file_id` + `source` (FILE / STAGED_PAYLOAD); new `baplie_parse_runs` table (CT-17); outcomes PARSED / QUARANTINED / REJECTED plus FAILED runs for technical errors; the worker writes `parse_status` and `staged_payload` only, the Backend sets ACTIVE / REPLACED on C-06; corrections are re-validated and committed by the worker. Supported versions: SMDG BAPLIE 2.2.1 (D.95B) and 3.1.1 (D.13B); anything else is REJECTED. NFR-PERF-2 (BAPLIE parse time by file size) is **removed from the MVP**, requested by the AI Team and approved by the Leads Council on 2026-10-27; QA runs no BAPLIE performance tests (CT-24). |

<div dir="rtl">

**القصة.** المطلوب إن تحليل الملف ياخد 3 أو 10 أو 25 ثانية حسب "حجمه"، بس محدش عرّف يعني إيه ملف صغير أو كبير. فمش هنعرف نختبر الأداء ولا نقول إنه ناجح.

</div>

**Topic.** The BAPLIE parsing message on `queue:edi`.

**Options:**

1. Payload: `baplie_file_id` only; the worker reads the rest from the row. The NFR-PERF-2 size classes (3 / 10 / 25 seconds) need size definitions.

**Recommendation.** Approve. Size classes (proposed): small up to 500 containers, medium up to 5,000, large up to 20,000.

### DEC-18 · C-05 · Validation

| | |
| --- | --- |
| Source | AI contract v1 · AIBD-008 |
| Owner | AI Team |
| Status | Closed |
| Closing task | DEC-18 · Sprint 1 |
| Affects | AI-F03 · P4-K4 · P6-P3 · CT-13 |
| Decision | Closed (2026-10-27), full text in CT-13 v1.0. Async variant: `VALIDATION` job with `validation_type` (OVERRIDE / YARD_ADJUSTMENT), `subject_id`, `proposed_change`; `run_id = null`, correlation by `job_id`; result `validation_result` returned in C-06. |

<div dir="rtl">

**القصة.** لما الموظف يعدّل الرصيف، الـ Backend هيسأل الـ AI "التعديل ده سليم؟". لو شكل السؤال والإجابة مش متفق عليهم، رسالة الخطأ اللي هتوصل للموظف مش هتقول هو كسر أنهي قيد.

</div>

**Topic.** The shape of the validation request and its result. Depends on DEC-03 and DEC-10.

**Options:**

1. If DEC-03 = FastAPI: `POST /internal/v1/validate` with `validation_type` (OVERRIDE / YARD_ADJUSTMENT), `subject_id`, `proposed_change`; the answer `{valid, violations[]}` comes back immediately.
2. If async: the same fields plus `request_token`, with the result returned through C-06.

**Recommendation.** Option 1 for override and yard adjustment; BAPLIE correction async on `queue:edi` with the same fields.

### DEC-19 · C-06 · Completion message

| | |
| --- | --- |
| Source | AI contract v1 · AIBD-010 |
| Owner | AI Team |
| Status | Closed |
| Closing task | DEC-19 · Sprint 1 |
| Affects | P3-I3 · AI-011 · CT-14 |
| Decision | Closed (2026-10-27), full text in CT-14 v1.0. Fields: `contract_version`, `job_type`, `job_id`, `run_id`, `status` (DONE / FAILED), `outcome`, `error_category`, `finished_at`, `worker_version`, plus one extra field per job type (`entry_window_proposal_id`, `terminal_recommendation_id`, `baplie_file_id`, `validation_result`, `drift_measurement_ids`). List name `queue:ai-results`. |

<div dir="rtl">

**القصة.** لما الـ AI يخلص، رسالة "خلصت" لازم تقول خلص إيه، ونجح ولا فشل، وليه. من غير كده الـ Backend مش هيعرف يغيّر حالة الطلب صح ولا يبعت الإشعار المناسب.

</div>

**Topic.** The shape of the completion message the worker sends to the Backend.

**Options:**

1. `{contract_version, job_type, run_id, status, outcome, error_category, finished_at}`; Part 3 uses it for DRIFT_ALERT.

**Recommendation.** Approve; the list name is `queue:ai-results`.


## AI decisions (inputs and logic)

### DEC-20 · Tug requirement formula (N_min, N_cap, BP_req per berthing request)

| | |
| --- | --- |
| Source | OD-04 · RSK-01 |
| Owner | AI Team |
| Status | Closed |
| Closing task | DEC-20 · Sprint 2 |
| Affects | AI-054 · AI-055 |
| Decision | Closed (2026-11-03), **interim tables**: the hybrid in "Decision detail" below. Tug requirements are computed before the solver, outside CP-SAT, and passed to it per berthing request as `N_min`, `N_cap`, `BP_req` (tonnes), `eligible_tugs` and flags. The values are interim until the open items below are settled. |
| Agreed with | Mostafa Mohamed Rashwan, Leads Council, 2026-11-03. AI lead approval: Menna Gamal (AI lead, @MennaGamal-87), 2026-11-03. |
| Implementation | `project-ai` `part2/tugs.py`, `part2/tug_rules.json`, `tests/unit/part2/test_tugs.py` (AI-054). CP-SAT constraints: AI-055. |

<div dir="rtl">

**القصة.** سفينة طولها 300 متر داخلة الميناء. محتاجة كام قاطرة؟ 2 ولا 3 ولا 4؟ القاعدة دي بيقررها خبراء القطر مش المبرمجين، ولحد دلوقتي محدش ادّاها لنا. من غيرها الـ solver مش هيعرف يحجز قاطرات.

</div>

**Topic.** The number of tugs per vessel (from GT, DWT and tug power) is not defined, and this blocks CP-SAT.

**Options:**

1. Input from the Tug Manager / Marine Safety Officer.
2. A provisional table by vessel length until the input arrives.

**Recommendation.** Request the formula formally in Sprint 1. If it does not arrive, the provisional table is marked "unvalidated" in the rationale and can be replaced without code changes (pluggable rule).

**Decision detail.** Option 2, extended to a hybrid: a table by LOA, with a mass-based bollard pull for tankers and bulk carriers. No formula has arrived from the Tug Manager or Marine Safety Officer, and Sprint 2 needs a rule. The rules are from literature and not yet validated by them, and they can be replaced without code changes.

**Options considered:**

| Option | Result |
| --- | --- |
| Fixed table by length only | Rejected: ignores vessel mass for heavy, slow ships |
| Hybrid: table by LOA, plus mass-based bollard pull for tankers and bulk carriers | **Chosen** |
| Physics only | Rejected: needs windage and environmental data not available in v1 |
| Free solver choice | Rejected: the solver could choose too few tugs |

**Calculation (per berthing request):**

1. **Compulsory towage.** If `gross_tonnage` is below `T_COMPULSORY`, `pilot_requested` is `False` and there is no `pilot_override`: `N_min` = `N_cap` = `BP_req` = 0. `T_COMPULSORY` = 1000, interim and conservative. If `pilot_requested` is unknown below `T_COMPULSORY`, the table applies, with flag `pilot_request_unknown`.
2. **Displacement, only for step 3's types.** Δ = LOA × beam × draught × Cb × 1.025 (tonnes).
   - **Draught:** `berthing_requests.arrival_draft`; if missing, `vessels.max_draft` with flag `max_draft_used`.
   - **Cb:** `berthing_requests.block_coefficient`; if missing or outside [0.50, 0.90], bulk carrier 0.80, tanker 0.80, container 0.65, other 0.85, with flag `cb_fallback_used`.
   - **LOA instead of LBP** slightly overestimates Δ, accepted as conservative. GT and NT are never used as a weight: they measure volume.
3. **Mass-based bollard pull, `TANKER` and `BULK_CARRIER` only.** BP_mass = 60 × Δ / 100,000 + 40 (tonnes).
4. **Table: MPA's column for vessels with power (interim).** Upper LOA limits are inclusive, so a decimal LOA between bands takes the higher band. `BP_floor` is N_base × the minimum, derived here; MPA doesn't state it.

   | LOA (m) | N_base | Min BP per tug (t) | BP_floor (t) |
   | --- | --- | --- | --- |
   | ≤ 60 | 1 | 10 | 10 |
   | ≤ 122 | 2 | 10 | 20 |
   | ≤ 200 | 2 | 17 | 34 |
   | ≤ 280 | 2 | 25 | 50 |
   | > 280 or GT ≥ 75,000, draught < 17 m | 4 | 25 | 100 |
   | > 280 or GT ≥ 75,000, draught ≥ 17 m | 4 | 45 | 180 |

5. **Final values.** `BP_req` = ceil(max(BP_mass if it applies, BP_floor)). `N_min` = N_base. `N_cap` = `N_min` + 1. `eligible_tugs`: tugs whose `tug_power` is in bollard pull and at least the minimum per tug. This is by rating only: availability is AI-055's job (DEC-32). A tug rated in `HP` or `KW` is excluded with flag `tug_power_not_bollard_pull`; no conversion is agreed.
6. **Pilot override.** An optional `pilot_override` replaces `N_min`, `BP_req` or both, with flag `pilot_override`. `N_cap` follows the overridden `N_min`, and eligibility stays by the band from step 4.

Every result carries flag `rules_unvalidated` until the rules are validated and `part2/tug_rules.json` has status `APPROVED`. Closing this decision doesn't validate them: the file stays `PROPOSED` (see the open items).

**Worked example:** bulk carrier, LOA 225 m, beam 32 m, draught 13 m, Cb 0.80, GT 40,000: Δ = 76,752 t, BP_mass = 86.05 t, `BP_req` = 87, `N_min` = 2, `N_cap` = 3.

**Thrusters:** credit for bow or stern thrusters is out of scope for v1. The berthing request has no thruster data, so results are conservative.

**CP-SAT interface (AI-055).** For each request r and tug t, with x[r,t] ∈ {0,1}:
- Σ x[r,t] over eligible tugs ≥ `N_min`
- Σ x[r,t] over eligible tugs ≤ `N_cap`
- Σ BP(t) · x[r,t] over eligible tugs ≥ `BP_req`
- x[r,t] = 0 for a tug that isn't eligible

If infeasible, the request is reported as infeasible; the requirement is never silently relaxed.

**Data requirements:** `vessels.loa`, `vessels.beam`, `vessels.max_draft`, `vessel_types.code`, `berthing_requests.arrival_draft`, `gross_tonnage`, `block_coefficient`, `tugboats.tug_power`, `tugboats.tug_power_unit`. Missing from the schema: `pilot_requested` and a tug-count `pilot_override`. A missing or non-positive LOA, beam, GT or draught raises an error.

**Deviation from AI-012:** the values are in `part2/tug_rules.json`, not `port_settings`, whose `setting_value` is `varchar(255)` and can't hold the table or its sources. A change needs a deploy, not a code change.

**Open items (follow-ups; they don't reopen the decision):**

1. Confirm `T_COMPULSORY` (1000 or 2000) with the Alexandria Port Authority.
2. Replace the interim MPA table with the Alexandria Port Authority's own table.
3. Confirm whether the form's draught is the arrival draught or the maximum draught. The schema holds `arrival_draft`, with `vessels.max_draft` as the fallback.
4. v2: wind-based bollard pull for high-windage ships: BP_wind = 1.25 × 0.5·ρ·C·A_L·V²/9810. Needs windage area and gust forecasts.
5. Fitting SWL limit on `eligible_tugs`: not applied. Check whether the schema has the field; `contracts/db/schema.sql` on PortHub `main` at `b4d2deb` has no match for `swl`, `safe_working` or `fitting`.
6. After the validation in item 9, change `part2/tug_rules.json` from `PROPOSED` to `APPROVED`, which removes the `rules_unvalidated` flag, in a separate code task. That task also updates `tests/unit/part2/test_tugs.py`, which asserts `PROPOSED`, and `part2/README.md`, which still says DEC-20 is Open.
7. Vessels without power: MPA has a separate, higher column, which isn't used. No field says which applies.
8. Tug Manager: decide whether `LNG_CARRIER` should use the mass-based formula. It's "other" for now.
9. Tug Manager and Marine Safety Officer: validate the rules (AI-005). `DWT` isn't used.
10. Backend: add `pilot_requested` to the request, and a place for a tug-count override.
11. Tug Manager: enter fleet power in bollard pull, or agree a conversion.

**References:**
- MPA Singapore Tug Assignment Guidelines, rev. 11 Feb 2025: https://www.mpa.gov.sg/api/media/c3d47522-816b-4197-b4f2-8bbaa3f87097/tug_assignment_guidelines.pdf. Checked on 2026-11-03: the column for vessels with power matches the table.
- Formula: https://www.seanews.com.tr/authors/cahit-istikbal/what-is-bollard-pull-and-how-to-calculate-it/162591/. Checked on 2026-11-03: confirms the formula and the example of 10,000 t giving 46 t, as a rough minimum. It names neither Hensen nor ship types.
- Hensen, *Tug Use in Port* (IMO MSC.1/Circ.1101): cited by the AI lead for the attribution and the limit to tankers and bulk carriers; not checked.
- Compulsory towage, cited by the AI lead, not checked: Alexandria Port Authority, https://apa.gov.eg/en/alex-port-navigation-data/ (above 2000); Ministry of Transport, https://www.mts.gov.eg/en/port/%D9%85%D9%8A%D9%86%D8%A7%D8%A1-%D8%A7%D9%84%D8%AF%D8%AE%D9%8A%D9%84%D8%A9/ (1000 and above).

### DEC-21 · Phase 1 delay-risk rule

| | |
| --- | --- |
| Source | OD-05 |
| Owner | AI Team |
| Status | Closed |
| Closing task | DEC-21 · Sprint 3 |
| Affects | AI-053 · P-38 (Frontend Team) |
| Decision | Closed (2026-11-05), **interim rule**: Option 2 as a level, not a probability. B4 writes LOW / MEDIUM / HIGH with its driving factors, from a weather factor and a congestion factor, or NULL when the forecast is missing or stale. Thresholds are calibrated on IMF PortWatch and Open-Meteo history for Damietta (2019-01-01 to 2026-10-30) and are interim until our own data allows M4 (data-gated, AI-001). Interim storage: the level is written to the existing column `recommendation_options.delay_risk` as a fixed code (LOW = 0.100, MEDIUM = 0.500, HIGH = 0.900), with no schema change. Full rule in "Decision detail" below. |
| Agreed with | Mostafa Mohamed Rashwan, Leads Council, 2026-11-05. Decided by the Leads Council; the AI Team (owner) is informed. |
| Implementation | `project-ai` AI-053 (not yet implemented). |

<div dir="rtl">

**القصة.** الشاشة المفروض تقول للموظف "الخطة دي احتمال تتأخر 30%". بس إحنا لسه مافيش عندنا تاريخ تأخيرات نتعلم منه. لازم نتفق على قاعدة بسيطة مؤقتة، أو نعرض "مش متقيّم".

</div>

**Topic.** B4 needs a rule to estimate delay probability before any history exists.

**Options:**

1. NULL until a rule is approved.
2. A simple rule from weather margin and port congestion.

**Recommendation.** A simple rule approved in Sprint 1 so B4 is fully delivered. If not approved, it writes NULL and P-38 shows "Not assessed".

**Decision detail.** Option 2, as a level and not a probability. There is no delay history to learn from, so the rule is calibrated on public data for Damietta and is interim until our own operational data allows M4 (data-gated, AI-001).

**Rule (per recommendation, at planning time, over the vessel's window):**

1. **Weather factor W**, from the Open-Meteo forecast for the port:
   - HIGH: max gust > 35 kn, or max wind > 20 kn, or max wave height > 2.0 m
   - MEDIUM: max gust 30–35 kn, or max wave height 1.5–2.0 m
   - LOW: otherwise

   These are forecast-model screening levels, NOT safety limits. When the `safety_constraints` defaults exist (DEC-30 TR-10), headroom to those limits is added as an extra HIGH/MEDIUM condition.
2. **Congestion factor C** = expected arrivals in the 24 h around the ETA ÷ the median daily arrivals of the last 28 days:
   - MEDIUM: ratio ≥ 1.3
   - HIGH: ratio ≥ 1.6

   A ratio is used so the rule is scale-free (PortWatch undercounts versus the port authority, and the live system uses its own counts).
3. **Post-storm backlog.** If the window starts 1–3 days after a day where W was HIGH, C goes up one level (capped at HIGH).
4. **Result** = max(W, C). The rationale names the factor(s) that set the level.
5. **NULL** when the forecast is missing or older than `part1_stored_data_max_age_hours` (48).
6. Every result carries flag `rules_unvalidated` until the rule is validated.
7. **Storage (interim).** The level is written to the existing column `recommendation_options.delay_risk` as a fixed code: LOW = 0.100, MEDIUM = 0.500, HIGH = 0.900. These are level codes, NOT probabilities. Conditions:
   - (a) P-38 and every other screen show the level only, never the number (< 0.34 LOW, < 0.67 MEDIUM, otherwise HIGH);
   - (b) each recommendation records the rule version in `solver_run_model_versions`, so Phase 1 codes can be told apart from M4's calibrated probabilities later;
   - (c) Part 3 evaluates Phase 1 values as levels only, with no probability metrics (for example Brier score) on them;
   - (d) when M4 is promoted, the same column carries its probability and the codes stop.

Weekday and month are not inputs: the weekday effect is small (Sunday ≈ 7 % lower) and seasonality is already captured by the forecast.

**Evidence (Damietta, PortWatch port274 / EG DAM, 2,860 days, no gaps):**

- Daily calls rose from ≈5 (2019–2022) to ≈7 (2023–2026). 2023+ percentiles: median 7, P75 9, P90 11, P95 12 → ratio cut-offs 9/7 ≈ 1.3 and 11/7 ≈ 1.6.
- Busiest months May–June (≈8/day), quietest December (5.7).
- Calls relative to the surrounding 29-day median, by weather:

  | Weather | Calls vs normal | Days with 0–1 calls |
  | --- | --- | --- |
  | gust ≤ 30 kn and wave ≤ 1.5 m | normal | 2–3 % |
  | gust 30–35 kn or wave 1.5–2 m | −15 % | 7–10 % |
  | gust 35–40 kn | −37 % | 18 % |
  | gust > 40 kn, wind > 20 kn or wave > 2 m | −41 % to −49 % | 25–40 % |

- Rough days (W = HIGH) are 3.9 % of days, ≈3 a month Jan–Mar, ≈0 Jun–Oct; 80 episodes, 57 of them one day long.
- Day 2 and day 3 after an episode: +11 % and +17 % above normal (backlog).
- Same rough days at neighbouring ports: Alexandria 0.56, El Dekheila 0.47, Port Said 0.80 of normal → regional weather effect.

**Limitations:**

- PortWatch is an AIS estimate and reads lower than the port authority bulletin (4 checked days: bulletin 9–15 arrivals, PortWatch 3–12); only relative patterns are used.
- ERA5 reanalysis smooths peaks (max wind never above 25 kn in 8 years); thresholds are in model units and must be applied to Open-Meteo forecast values, not anemometer readings.
- Fewer calls is a proxy for slow-down or closure, not a measured delay.

**Open items (follow-ups; they don't reopen the decision):**

1. Frontend: P-38 shows the level, never the `delay_risk` number (condition a). Column: `recommendation_options.delay_risk` `decimal(4,3)`, CHECK `chk_ro_values` 0–1 (`schema.sql` lines 1149–1178), unchanged.
2. AI-053 implements the rule with the thresholds in a data file (like `part2/tug_rules.json`, status `PROPOSED`), not in code.
3. Recalibrate the cut-offs from our own operational data once available; M4 replaces the rule only after beating it (AI-001, DEC-30 TR-05).
4. P-38 shows "Not assessed" when the level is NULL (Frontend).
5. Open-Meteo free tier is non-commercial only; the commercial licence is DEC-26.
6. Record every input (W values, C ratio, post-storm flag) with each recommendation so M4 has features from day one.

**References:**

- IMF PortWatch Daily_Ports_Data (ArcGIS FeatureServer), port274.
- Open-Meteo Historical (ERA5) and Marine archive APIs, Damietta (31.46, 31.76), offshore wave point (31.53, 31.76). Weather data by Open-Meteo.com (CC BY 4.0).
- Data script: `research/fetch_damietta_history.py` (copy with the retry fix).

### DEC-22 · Financial-impact data in ranking

| | |
| --- | --- |
| Source | OD-06 |
| Owner | AI Team |
| Status | Closed |
| Closing task | DEC-22 · Sprint 4 |
| Affects | AI-055 · AI-057 |
| Decision | Closed (2026-12-06): Option 1. Options are ranked by time only, using the DEC-23 score (waiting time and resource use). There is no financial-impact step, no cost term in objective_terms, and rationale templates show no money values. A cost model (cost per waiting hour, berth operating cost) is future work: once approved cost data exists it is added as a new objective term under a new decision, with a CT-18 seed update. Approved by the AI Team (Rashwan), 2026-12-06. |

<div dir="rtl">

**القصة.** الترتيب المطلوب للاختيارات بالوقت الأول وبعدين بالتكلفة المالية. بس مفيش أي داتا عن تكلفة انتظار السفينة أو تشغيل الرصيف، فمش هنعرف نرتب بالفلوس.

</div>

**Topic.** The documented order is time first, then financial impact, but there is no cost data.

**Options:**

1. Time-only ranking until a cost model is approved.
2. An estimated cost per waiting hour.

**Recommendation.** Option 1.

**Follow-ups (they don't reopen DEC-22):**

- The AI-055 task decision sub-detail "waits for DEC-22" is settled: DEC-22 is Closed, Option 1.
- Architecture §8.8 "then by financial impact" is to be aligned by its owner.
- Seed-spec DEC-22 row: no new objective term.
- Tell the Backend and Frontend teams that P-38 shows no cost.

### DEC-23 · Objective terms, weights and number of options

| | |
| --- | --- |
| Source | OD-07 |
| Owner | AI Team |
| Status | Closed |
| Closing task | DEC-23 · Sprint 1 |
| Affects | AI-009 · AI-055 · AI-057 |
| Decision | Closed (2026-10-27): objective terms `WAITING_TIME` and `RESOURCE_COST`, equal weights (1.0 / 1.0) stored as `port_settings` keys `objective_weight_waiting_time` and `objective_weight_resource`; each term normalised to [0, 1] per request before weighting (scaled ×1000 for CP-SAT). 1 to 3 options per request: options 2 and 3 only within `solver_option_equivalence_pct` (10) of option 1. Full text in CT-10 and CT-18. |

<div dir="rtl">

**القصة.** الـ solver محتاج يعرف "أحسن خطة" يعني إيه: أقل انتظار للسفن؟ ولا أعلى استغلال للأرصفة؟ ولا الاتنين؟ وبأي نسبة؟ وكمان يطلع للموظف كام اختيار؟

</div>

**Topic.** CP-SAT needs a clear objective.

**Options:**

1. Codes for waiting time and resource utilisation, and 3 options per request.
2. Lexicographic: time, then utilisation.

**Recommendation.** Option 1 with initial weights in the seed data (AI-009), adjustable later.

### DEC-24 · Part 1 settings: horizon, time step, minimum window, slot

| | |
| --- | --- |
| Source | OD-09 |
| Owner | AI Team |
| Status | Closed |
| Closing task | DEC-24 · Sprint 4 |
| Affects | AI-047 · AI-048 |
| Decision | Closed (2026-12-06): Option 1. port_settings (CT-18 §4): part1_assessment_horizon_hours = 72 (min 24, max 168), part1_time_step_minutes = 30 (10–60), part1_min_window_minutes = 60 (30–240, a multiple of the step), demand_slot_minutes = 60 (30–240). The PORT_GM can change them within these bounds without code. Approved by the AI Team (Rashwan), 2026-12-06. |

<div dir="rtl">

**القصة.** الـ AI بيدوّر على نوافذ دخول آمنة. بيدوّر لقدّام قد إيه؟ بيفحص كل كام دقيقة؟ وأقل نافذة مقبولة طولها قد إيه؟ من غير الأرقام دي الحساب مش هيبدأ.

</div>

**Topic.** The window computation needs fixed values set by the Marine Safety Officer and staff.

**Options:**

1. Horizon 72 hours, step 30 minutes, minimum window 60 minutes, demand slot 60 minutes (proposed).

**Recommendation.** Approve the proposed values as `port_settings` keys, changeable later without code.

**Follow-ups (they don't reopen DEC-24):**

- AI-048 decides how hourly forecast values are used at 30-minute steps, and the gap tolerance (DEC-30 TR-21).
- The horizon stays within the providers' forecast length (DEC-26).
- Marine Safety Officer review when available.
- The values go into `contracts/ai/seed-spec.json` with the next AI-009 delivery.

### DEC-25 · Uncertainty margin and window confidence

| | |
| --- | --- |
| Source | OD-11 |
| Owner | AI Team |
| Status | Closed |
| Closing task | DEC-25 · Sprint 3 |
| Affects | AI-044 · AI-048 |
| Decision | Closed (2026-11-05): Option 1. The MVP applies no uncertainty margin: A4 checks forecast values against the `safety_constraints` thresholds as they are, and every window's confidence (`feasible_windows.confidence`) is written as NULL. A6 stays out of scope (AI-001). Full text in "Decision detail" below. |
| Agreed with | Mostafa Mohamed Rashwan, Leads Council, 2026-11-05. Decided by the Leads Council; the AI Team (owner) is informed. |
| Implementation | `project-ai` AI-044 (no margin term in the threshold check) and AI-048 (window confidence written as NULL) (not yet implemented). |

<div dir="rtl">

**القصة.** التوقعات الجوية مش مضمونة 100%. المفروض نسيب هامش أمان، ونعرض للموظف "واثقين من النافذة دي بنسبة كذا". بس حساب الهامش ده اتأجل لـ future work، فلازم نقرر نعرض إيه دلوقتي.

</div>

**Topic.** A6 (margin) is future work, so MVP behaviour must be defined.

**Options:**

1. Zero margin and confidence = NULL.

**Recommendation.** This option. P-37 shows no confidence value.

**Decision detail.** Option 1, recorded as already settled by AI-001 (Closed), which lists A6 as out of scope and states that the MVP uses zero margin and `confidence` = NULL.

1. **No margin.** A6 is future work, so there is no model to compute a margin. A4 compares forecast values directly with the `safety_constraints` thresholds.
2. **Safety rests on the thresholds.** With zero margin, the `safety_constraints` defaults must be conservative. A separate fixed margin in `port_settings` is not added: it would duplicate tightening the thresholds, which the Marine Safety Officer owns (DEC-30 TR-10), and give two sources for the same safety limit.
3. **Confidence NULL means "not assessed".** It is never stored or shown as 0 % or 100 %.
4. **Not the DEC-21 headroom.** DEC-21 uses headroom to the safety limits for the delay-risk level only. That is not an A6 margin and does not change any window.

**Open items (follow-ups; they don't reopen the decision):**

1. Frontend: P-37 shows no confidence value; when it is NULL the field is hidden, never shown as "0%".
2. When the Marine Safety Officer provides the TR-10 values (DEC-30, CT-25), he is told that no margin is added on top of them, so the values must already be conservative.
3. Building A6 later needs a new decision; it does not reopen this one.

**References:**

- AI-001 · AI scope and component inventory (this file): A6 out of scope, zero margin, `confidence` NULL.
- DEC-30 TR-10 (`safety_constraints` defaults) and TR-22 (this decision).
- DEC-21 (delay-risk headroom, separate from A6).
- Schema: `contracts/db/schema.sql` in PortHub and `docs/ref/db/schema.sql` in project-ai (same lines), lines 686–697 (`feasible_windows.confidence`, line 691, `decimal(4,3) DEFAULT NULL`, nullable; `chk_fw_values` on line 696 allows NULL).

### DEC-26 · Weather and marine providers

| | |
| --- | --- |
| Source | OD-12 · RSK-04 |
| Owner | AI Team |
| Status | Closed |
| Closing task | DEC-26 · Sprint 4 |
| Affects | AI-020 · AI-040 |
| Decision | Closed (2026-12-06): Primary Open-Meteo (Forecast API: wind speed, gust, wind direction, visibility; Marine API: wave height, period and direction, ocean current, sea level). Secondary Stormglass (weather point API and sea level). Free tiers are for development and tests only (both are non-commercial); each provider needs a commercial plan before production use. Open-Meteo data is CC BY 4.0 and is credited. A variable a provider does not supply is stored as NULL (a gap), never a default. Both providers give sea level relative to mean sea level, including tide; it is converted to the tide datum (DEC-27) with the recorded MSL-above-LAT offset before it is written to environment_forecast_points.sea_level, and stays NULL while no offset is recorded. AI-020 records the variable, unit, horizon and licence comparison and the recorded sample payloads. Approved by the AI Team (Rashwan), 2026-12-06. |

<div dir="rtl">

**القصة.** الـ Part 1 محتاج توقعات رياح وأمواج ورؤية لميناء دمياط. لسه ماختارناش هنجيبها منين، ولا اتأكدنا إن الرخصة تسمح نستخدمها، ولا لو المصدر الأساسي وقع هنعمل إيه.

</div>

**Topic.** A primary and a fallback are needed covering every A4 variable (wind, visibility, waves, current, sea level).

**Options:**

1. Open-Meteo (Forecast + Marine) as primary, and a second provider as fallback after comparing licence and coverage.

**Recommendation.** Compare 2 or 3 providers on variables, licence and coverage for Damietta, and pick two in Sprint 1.

**Follow-ups (they don't reopen DEC-26):**

- Buy the commercial plans before production (AI Team with the project lead).
- Outbound internet from the port server (AIBD-031).
- `weather_pull_hours` = 6 (backlog AI-040).
- Open-Meteo says the coastal accuracy of its tides and currents is limited: checked in AI-043. Result: on the two AI-020 recordings (Damietta, 2026-12-06 and 2026-12-07), Open-Meteo sea level against the EOT20 tide has an offset of about −0.35 m (sd about 0.05 m). Decided 2026-12-09: no correction, conservative (AI-043 item 6, Marine Safety Officer, Rashwan).
- DEC-21 follow-up 5 (Open-Meteo commercial licence) is answered here.

### DEC-27 · Tidal constants source, datum and reference

| | |
| --- | --- |
| Source | OD-13 · RSK-05 |
| Owner | AI Team |
| Status | Closed |
| Closing task | DEC-27 · Sprint 4 |
| Affects | AI-021 · AI-042 · P2-F5 |
| Decision | Closed (2026-12-06): Constants come from EOT20 at each port's coordinates (Damietta is the reference port for tests), read with pyTMD, on LAT. EOT20 is the global ocean tide model of DGFI-TUM (CC BY 4.0, 17 constituents). Datum: LAT, computed from these constituents over an 18.6-year prediction; the MSL-above-LAT offset (Z0) is recorded with the set and used by DEC-26 to put provider sea level on LAT. navigation_channel.depth_datum, berth.depth_datum and tide_constituent_sets.datum_reference are all 'LAT'. A later constituent set may replace EOT20, for example with tide-gauge constants. Approved by the AI Team (Rashwan), 2026-12-06. Changed 2026-12-07: no external reference table; DEC-27 does not depend on any external reference to be Closed. Approved by the AI Team (Rashwan). |

<div dir="rtl">

**القصة.** عشان نحسب المد لازم ثوابت فلكية خاصة بالميناء. ولازم عمق الأرصفة والمد يتقاسوا من نفس المستوى المرجعي. لو المستويين مختلفين بمتر، ممكن نقول إن السفينة تعدّي وهي فعلًا هتلمس القاع.

</div>

**Topic.** A2 needs published constants for the reference port and a single datum shared with the depths.

**Options:**

1. Published constants for Damietta on LAT.

**Recommendation.** This option; AI-021 checks the stored constants against pyTMD's own prediction at the same cell (no external reference table).

**Follow-ups (they don't reopen DEC-27):**

- Confirm with port charts that charted channel and berth depths are on Chart Datum equal to LAT (Backend / domain reviewer).
- `tide_constituent_sets` has no source, licence or epoch column, so AI-021 records them in its provenance file and `version_label`.
- FES2022 cross-check if an AVISO+ account is obtained.

### DEC-28 · Definition of moves

| | |
| --- | --- |
| Source | OD-14 |
| Owner | AI Team |
| Status | Closed |
| Closing task | DEC-28 · Sprint 3 |
| Affects | AI-052 |
| Decision | Closed (2026-11-05): Option 1, made precise. Moves = discharge + loading, one move per container. Discharge = containers in the request's ACTIVE BAPLIE whose port of discharge is this port's UN/LOCODE. Loading = `berthing_requests.loading_container_count` (G-09, planned) when set; when empty, the larger of discharge and the number of containers known to be loaded onto this vessel, with flag `loading_estimated` (until onward-vessel data exists that number is 0, so loading = discharge) (amended 2026-11-06). A container vessel is solved only once its BAPLIE is ACTIVE; if a request still reaches the solver without one, it is left out with reason `MISSING_MOVES` as a safety net, and moves are never guessed. Full rule in "Decision detail" below. |
| Agreed with | Mostafa Mohamed Rashwan, Leads Council, 2026-11-05. Decided by the Leads Council; the AI Team (owner) is informed. |
| Implementation | `project-ai` AI-052 (not yet implemented). |

<div dir="rtl">

**القصة.** زمن خدمة السفينة بيتحسب من عدد حركات الونش. ملف الـ BAPLIE فيه كل الحاويات اللي على المركب، وكل حاوية مكتوب عليها هتنزل في أنهي ميناء، فنقدر نعدّ اللي نازل عندنا. بس الحاويات اللي هتطلع على المركب مش في الملف خالص. لازم نتفق هنعرف العدد الكلي إزاي.

</div>

**Topic.** Service time (B3) needs the number of moves.

**Options:**

1. Discharge from the BAPLIE + loading count entered or estimated.

**Recommendation.** This option. Loading count is an optional request field; if empty it is estimated equal to discharge.

**Decision detail.** Option 1, made precise. The BAPLIE lists every container on board, each with its port of discharge, so discharge is counted from it; loading is not in the BAPLIE.

**Rule (per berthing request of a container vessel, `vessel_types.code` = `CONTAINER`):**

1. **Discharge** = the number of `container_manifest_entries` rows of the request's ACTIVE BAPLIE (`baplie_files.status` = `ACTIVE`) whose `port_of_discharge` equals the port's UN/LOCODE (`port_profiles.port_code`). The code is read from the port's data, never hard-coded. Transshipment containers discharged here count; containers staying on board do not. If the port's UN/LOCODE (`port_profiles.port_code`) is not set, the job fails with `CONFIGURATION_ERROR` (CT-08 §7); discharge is never counted as zero.
2. **Loading** = `berthing_requests.loading_container_count` (G-09, planned) when set. When empty, loading = the larger of discharge and the number of containers known to be loaded onto this vessel (containers in the yard or on other vessels' ACTIVE BAPLIEs whose onward vessel is this vessel, DEC-29 open item 1), with flag `loading_estimated`. Until onward-vessel data exists that number is 0, so loading = discharge (amended 2026-11-06).
3. **Moves** = discharge + loading. One container is one move. Twin and tandem lifts are not credited, so service time errs long (conservative, as in DEC-20).
4. **Out of the MVP:** restows, hatch-cover moves, and twin or tandem lift credit.
5. **Precondition and safety net.** A container vessel's request is solved only once its BAPLIE is ACTIVE; the Backend does not enqueue the solve before that (planning flow agreed by the Leads Council; CT-10 does not yet state it, see open item 2). If a request still reaches the solver without an ACTIVE BAPLIE (for example, the BAPLIE was withdrawn or quarantined after the solve was enqueued), moves are NULL and the request is left out with reason `MISSING_MOVES`. Moves are never guessed.
6. **Vessels other than container vessels** have no BAPLIE. Rule 5 does not apply to them; their B3 basis is not set by this decision (open item 4).
7. Each result records discharge, loading and `loading_estimated`, so M2 (B3 Phase 2) has these features from day one.

**Open items (follow-ups; they don't reopen the decision):**

1. Backend (G-09): `loading_container_count int NULL`, CHECK ≥ 0, container vessels only, on the request form (P3-G1, Sprint 3); agreed 2026-11-06 (amended 2026-11-06).
2. Backend (G-11, CT-10 v1.2, P4-J3, Sprint 5): for a container vessel the solve is enqueued when the request is `ENTRY_WINDOW_CONFIRMED` and has an ACTIVE BAPLIE, whichever comes last; it starts by itself when the BAPLIE becomes ACTIVE. Agreed 2026-11-06. Until then such requests can reach the solver early, are left out with `MISSING_MOVES`, and nothing re-triggers them (amended 2026-11-06).
3. Backend (G-12, CT-10 v1.2, P4-K1, Sprint 5): a new per-request outcome (name to agree, e.g. `NOT_SOLVED`) with `reason_code` `MISSING_MOVES`; no schema change. Agreed 2026-11-06 (amended 2026-11-06).
4. AI Team: the B3 basis for vessels other than container vessels.
5. Terminal operations: confirm that loading ≈ discharge is a fair default for Damietta.
6. Backend (G-10): the dev seed sets `EGDAM`; a UN/LOCODE CHECK is added to `port_profiles.port_code`; production provisioning must set it. Agreed 2026-11-06 (amended 2026-11-06).
7. AI-030: confirm the port-of-discharge qualifier against the SMDG BAPLIE message implementation guides (2.2.1 and 3.1.1), not the samples. The `LOC+11` / `LOC+12` sample is the corpus file `01-valid-221.edi` (CT-24, synthetic); the CT-12 example has no `LOC+11` / `LOC+12`. It puts the discharge port on `LOC+12` and the load port on `LOC+11`, which may not match the guide. If AI-030 finds the corpus file wrong, the AI Team corrects it (AI-023) (amended 2026-11-06).

**References:**

- DEC-17 and CT-12 (BAPLIE parse, ACTIVE / QUARANTINED / REJECTED) · DEC-50 (correction and withdraw) · CT-10 (PortHub `contracts/ATLANTECH_Contracts.md` lines 489–497 solve rules, 499–537 `result_detail` and per-request `outcome`) · DEC-20 (conservative rounding).
- Schema (PortHub `contracts/db/schema.sql`): `baplie_files` (lines 65–96: `berthing_request_id` line 68, `status` line 74); `container_manifest_entries` (lines 367–398: `port_of_discharge` line 384); `port_profiles` (lines 1066–1083: `port_code` line 1069, nullable, filled from SaaS); `berthing_requests` (lines 195–235, no loading-count field); `vessel_types` (lines 1828–1834; seed `contracts/db/reference-seed.json` line 180, code `CONTAINER`). Parser: no BAPLIE parser code exists yet (`edi/` holds only a README; AI-030 is not implemented); the corpus file `contracts/ai/baplie-corpus/01-valid-221.edi` (lines 10–11, CT-24, synthetic) shows the load port as `LOC+11` and the discharge port as `LOC+12`, to be confirmed in AI-030; the CT-12 example has no `LOC+11` / `LOC+12` (amended 2026-11-06). Planning gate: not documented; CT-10 sends `NEW_REQUEST` when Part 1 finishes with `WINDOWS_FOUND` and does not mention the BAPLIE, while the BAPLIE gate in CT-11 (lines 572 and 630) applies to the yard job only.

### DEC-29 · Yard recommendation method, objective and confidence

| | |
| --- | --- |
| Source | OD-15 · RSK-09 |
| Owner | AI Team |
| Status | Closed |
| Closing task | DEC-29 · Sprint 3 |
| Affects | AI-065 · AI-066 |
| Decision | Closed (2026-11-07): Option B, CP-SAT, at slot level. Every container in scope gets a yard slot (block, bay, row, tier) as a recommendation, not a reservation: the Backend reserves nothing and only checks the slot at accept and at export. The objective is the fewest expected re-handles: a container is not placed above one that leaves earlier. The solve reads other vessels of the same terminal only. The Leads Council also approved recording container placement and removal from the tablet as an MVP feature (Backend data gap G-02), because the solver needs the yard's current state. DEC-16 is edited to match. Full rule in "Decision detail" below. |
| Agreed with | Mostafa Mohamed Rashwan, Leads Council, 2026-11-07. Decided by the Leads Council; the AI Team (owner) is informed. Backend positions on the data gaps: Marwan (Backend lead), proposal of 2026-11-06; the Leads Council's amendments accepted by the Backend on 2026-11-07. |
| Implementation | `project-ai` AI-065 and AI-066 (not yet implemented). |

<div dir="rtl">

**القصة.** الـ AI المفروض يقترح الحاويات تتحط فين في الساحة، بس محدش حدد يعمل ده إزاي. هل بقواعد بسيطة زي "المبرّد جنب الكهربا"؟ ولا بموديل optimization؟ وإيه اللي يخلّينا "واثقين" في الاقتراح؟

</div>

**Topic.** The B8 method is not defined.

**Options:**

1. Option A: rule-based heuristic (group by movement, type and weight, then compatible blocks).
2. Option B: CP-SAT assignment (needs an objective that is not documented).

**Recommendation.** Option A; confidence = share of containers placed in a zone of their preferred type.

**Decision detail.** Option B. Option B lacked an objective; the Leads Council set it: place each container where it will not have to be moved to reach another one. Travel distance and fuel are not terms of the objective.

**Rule (per yard recommendation, for the containers in scope per CT-11):**

1. **Output.** Every placed container gets `yard_block_id` and `yard_slot_id` in `yard_placement_items`, as a recommendation, not a reservation (DEC-16 as edited). The Backend reserves nothing: it only checks the slot at accept and at export (open item 6). A 40 ft or 45 ft container takes two adjacent slots: bays b and b+1, same block, row and tier (representation: open item 4).
2. **Departure time per container**, first that applies:
   - (a) onward vessel known (open item 1): that vessel's confirmed plan start, else its berthing request's `requested_eta`, else the onward ETA from the BAPLIE. ETA changes therefore flow through;
   - (b) import with no onward vessel: the discharging vessel's planned berth start + the default import dwell time (`port_settings`, open item 5);
   - (c) otherwise unknown. Containers with an unknown departure go in stacks of their own per arrival vessel and are never mixed with dated containers.

   Containers already in the yard and slots held by other recommendations get departure times the same way.
3. **Objective.** Minimise expected re-handles: each container placed above one that leaves earlier counts as one.
4. **Hard constraints:**
   - one container per slot; only `ACTIVE` slots;
   - no tier above the highest tier row of that stack, and no floating container: tier t > 1 needs tier t − 1 filled (in the yard, held, or placed in this run);
   - one length per stack (20 ft, or 40 / 45 ft);
   - a reefer only in a REEFER zone, with reefers in the zone ≤ `reefer_zone_details.total_power_plugs`;
   - a DG container only in a DG zone that allows its IMDG class;
   - an OOG container only in an OOG zone within its limits.
5. **Look-ahead (the solve reads other vessels of the same terminal only):**
   - (a) a slot held by another yard recommendation in `YARD_REC_GENERATED`, `YARD_REC_ACCEPTED` or `EXPORTED_TO_TOS` counts as taken until its container is recorded in the yard (open item 2), or its plan is `CANCELLED` or `COMPLETED` (`operational_plans.status`). Holding a slot is a solver-side rule, not a Backend reservation;
   - (b) berthing requests with an ACTIVE BAPLIE and an ETA but no confirmed plan get no slots; their expected discharge TEU is kept free in compatible zones, in ETA order;
   - (c) a slot occupied now counts as taken, even if its container is expected to leave before this vessel discharges (conservative).
6. **Parallel runs.** Two yard runs can read the same free slots. The Backend checks each slot at accept and at export and refuses a clash with `YARD_SLOT_CONFLICT` (open item 6).
7. **Time limit and fallback.** The solve has its own time limit (`port_settings`, open item 8) and returns the best solution found. With none, a greedy fallback applies the same hard rules. No container is ever placed against a hard rule; an unplaced container gets a reason code (CT-11).
8. **Confidence** = containers placed with zero expected re-handles ÷ all containers in scope. NULL whenever the run is `GENERATION_FAILED` (CT-11): a run that places nothing has no recommendation to be confident about. (Corrected 2026-11-08 on the Backend's proposal; was "0 when none is placed".)
9. **Re-generation.** When a vessel's ETA or plan changes the departure order, the affected yard recommendations are regenerated (open item 9).
10. Each placement records its departure time, the source of that time ((a), (b) or (c)) and its expected re-handles, for evaluation.
11. **Yard baseline.** Existing stock is not imported. The terminal officer sets every slot of a stack (all tiers of a bay and row) that holds existing stock to `BLOCKED`, and unblocks it once that stock has left. The solver treats every unrecorded `ACTIVE` slot as free. If it proposes a slot that is physically taken, the CT Supervisor records the actual slot.

**Open items (follow-ups; they don't reopen the decision):**

1. **G-01, Backend:** onward vessel and its ETA per container (nullable columns on `container_manifest_entries`, CT-12 optional fields), after a real BAPLIE confirms the data; AI-030 parses them. Until then rule 2(a) has no data. The Leads Council provides a real BAPLIE. **Narrowed by DEC-64 (2026-12-05):** no BAPLIE version carries an onward ETA (SMDG 2.2.1 and 3.1.1), so there is no onward-ETA column and rule 2(a) never reaches its BAPLIE fallback; it takes the onward vessel's ETA from that vessel's own berthing request, found by vessel + carrier voyage. The onward vessel (IMO, call sign, name, voyage) comes only from the optional BAPLIE 3.1.1 container `TDT+30`, and the onward port from `LOC+83`, `LOC+13` or `LOC+152`. None of the 14 public samples has a container `TDT+30`, so a real BAPLIE from the port is still needed before these columns are built.
2. **G-02, Backend + Mobile:** the CT Supervisor records container placement and removal (slot and time) from the tablet; FR-YD-04 and FR-YD-05 are updated. Approved as an MVP feature by the Leads Council, 2026-11-06. Backend plan (2026-11-07): Sprint 6, in order: CT-07 event type, `yard_slot_events` migration and tablet page design; Backend handler (new CT Supervisor ability, idempotent apply, audit, refusal reasons), slot check at accept and export, occupancy read in AI-066; Mobile tablet screen; QA. The tablet identifies the container by its number (ISO 6346) and the slot by block, bay, row and tier. The placement screen is a field-role page and is not covered by DEC-42 (Leads Council, 2026-11-07). Until Sprint 6 the solver is tested on the G-03 demo yard only, and its results are not fit for production.
3. **G-03, Backend:** creating all slots of a block, and a Damietta demo yard (P2-F4, Sprint 3).
4. **G-04, Backend:** two-slot representation for 40 / 45 ft containers (tentative: `yard_slots.container_part` 1 or 2, UNIQUE (`container_id`, `container_part`), second slot = bay + 1). Terminal operations: Damietta's yard bay numbering.
5. **G-05, AI Team:** a default import dwell time key in `seed-spec.json`; the value comes from Terminal operations.
6. **G-06, Backend:** slot check at accept and export in one locking transaction, `YARD_SLOT_CONFLICT` (409), without naming the other vessel.
7. **G-07, AI Team + Backend:** CT-11 v1.2 (slot output, look-ahead within the terminal, this confidence, when a hold ends, slot-level reason codes) and CT-13 `YARD_ADJUSTMENT` slot validation, through contract-change.
8. **AI Team:** the yard solver time-limit key (DEC-30, CT-18).
9. **Backend + AI Team:** the trigger that regenerates yard recommendations on an ETA or plan change (CT-11 v1.2).
10. **G-08:** reefer plugs stay per zone; a per-slot flag is added only if a terminal provides plug positions.
11. **Risk:** this is larger than the original AI-065 / AI-066 plan and may not fit Sprint 3. Large vessels may need the solve split: blocks first, then stacks.

**References:**

- DEC-16 · DEC-42 · DEC-48 · CT-11 · CT-13 · DEC-08 (`w_yard` INSERT on `yard_placement_items`).
- Backend proposal on the 16 data gaps, Marwan (Backend lead), 2026-11-06, and his reply of 2026-11-07 (not in this repository).
- Schema (PortHub `contracts/db/schema.sql`, main 3f21022): `yard_slots` (lines 1970–1987: `bay` 1973, `row_no` 1974, `tier` 1975, `status` 1976, `container_id` 1977, `uq_ys_position` 1981, `chk_ys_blocked_empty` 1985) · `yard_placement_items` (1918–1936: `yard_block_id` 1923, `yard_slot_id` 1924) · `container_manifest_entries` (367–398: `full_empty` 371, `imdg_class` 373, `reefer_set_temperature` 379, `port_of_discharge` 384) · `container_size_types` (403–: `length_ft` 406) · `reefer_zone_details` (1312–1322: `total_power_plugs` 1315) · `dg_zone_allowed_classes` (474–484: `imdg_class` 477) · `oog_zone_details` (901–913: `max_length` 904 to `max_weight` 907) · `terminal_recommendations.lifecycle_status` (line 1638, in 1626–1665) · `operational_plans.status` (line 923).

### DEC-30 · Numeric thresholds register

| | |
| --- | --- |
| Source | OD-16 |
| Owner | AI Team |
| Status | Open |
| Closing task | DEC-30 · Sprint 2 |
| Affects | AI-008 · AI-072 |
| Decision | ______ |
| Proposed change | 2026-10-31 · AI-008 · Adopt the thresholds register below as the DEC-30 decision: 6 `FILLED`, 13 `DEFERRED` (each with an owner and the task that needs it), 1 `OUT OF MVP SCOPE` and 7 `REFERENCE` rows. A value becomes `AGREED` only when this change is approved · Reason: there is no single register yet. CT-18 waits on DEC-30 for `drift_psi_threshold`, `drift_mae_threshold` and the `safety_constraints` defaults, and AI-016 waits on it for the coverage gate · Evidence: the register below; `docs/tasks/status/AI-008.md`. Every `FILLED` value is traced to a non-NFR source; NFR figures and IDs are not used as sources (user ruling, 2026-10-31) · Impact: AI-016 · AI-021 · AI-024 · AI-044 · AI-061 · AI-071 · AI-072 · AI-090 · AI-101 to AI-103 · AI-104; CT-18 seed (Backend Team); CT-25 (QA Team) · Awaiting: AI Team owner, with approval by the whole team (option 1) |
| Approved change (TR-21) | 2026-12-09 · AI-043 · **Approved by the AI Team (Rashwan), owner, 2026-12-09** (owner's message: "3. part1_max_interpolation_gap_minutes = 60 (min 0, max 120): Approved (DEC-30 TR-21 gap tolerance).") · TR-21, gap tolerance only: 60 minutes, read from the `port_settings` row `part1_max_interpolation_gap_minutes` `part1_max_interpolation_gap_minutes` (min 0, max 120), which is in the CT-18 Proposed v1.4 rows (CT-18 still awaits the Backend Team). The other TR-21 items stay with DEC-24 · Reason: DEC-24 is Closed but sets no gap tolerance (its follow-up leaves it to AI-048 / TR-21), and A3 needs one ("do not interpolate across gaps larger than the agreed tolerance") · Evidence: `part1/surge/residual.py`, `tests/unit/part1/surge/test_residual.py`, branch `feature/AI-043-surge-residual` · Impact: AI-043, AI-044, AI-045, AI-048 · Awaiting: AI Team (owner) |
| Proposed change | 2026-12-26 · AI-045 · add register row **TR-26**, "A5 squat-model validity bounds" (values Proposed; they become `AGREED` only when this change is approved): minimum depth/draft ratio H/T 1.1 (below it the step is blocked), open-water H/T 1.4 (above it, with blockage S at least 0.10, Cb·V²/50 is used), open-water blockage 0.10 (below it Cb·V²/100 is used), maximum blockage 0.25 (above it the step is blocked), Cb range 0.5 to 0.85 (outside it Cb·V²/50 is used). Read per job from six DECIMAL `port_settings` rows (`ukc_squat_min_depth_draft_ratio`, `ukc_squat_open_water_depth_draft_ratio`, `ukc_squat_open_water_blockage`, `ukc_squat_max_blockage`, `ukc_squat_cb_min`, `ukc_squat_cb_max`), proposed in CT-18 Proposed v1.4; never written in code. The code refuses values out of order (H/T minimum above 1 and below the open-water ratio; 0 < open-water blockage < maximum blockage < 1; 0 < Cb minimum < Cb maximum < 1) · Reason: the backlog leaves the Barrass variant open (OD-16 / domain input), and the rule order of the AI-045 task decision needs these six bounds · Evidence: Rashwan's message with the formula (user's message of 2026-12-26, quoted in the AI-045 task decision); `part1/ukc/settings.py`, `part1/ukc/model.py` (`SquatThresholds`), `tests/unit/part1/ukc/` on branch `feature/AI-045-a5-ukc-barrass-squat` · Impact: AI-045, AI-048, `contracts/ai/seed-spec.json`, Backend seeder (CT-18) · Awaiting: AI Team (owner); Marine Safety Officer / domain reviewer (sign-off, AI-045 criterion 3) |

<div dir="rtl">

**القصة.** أرقام كتير الشغل محتاجها ومحدش حددها. إمتى نقول إن الموديل بدأ يبوظ (drift)؟ وكام سم خطأ مسموح في حساب المد؟ من غيرها مش هنعرف نقول إن أي حاجة نجحت أو فشلت.

</div>

**Topic.** Drift, deviation significance, data sufficiency, tide tolerance, BAPLIE size classes, coverage.

**Options:**

1. One register owned by the AI Team and approved by the whole team.

**Recommendation.** This option: inputs prepared (QA-AI1), approved in Sprint 1, final write-up in AI-008.

**Proposed thresholds register (AI-008, 2026-10-31; not approved).** This register is part of the Proposed change above.
- **Labels:** `TR-xx` labels are local to this register. They are not official IDs.
- **Sources:** NFR figures and IDs are not used as sources.
- **Statuses:**
  - `FILLED`: a non-NFR document states the value.
  - `DEFERRED`: no agreed value yet; the owner and the task that needs it are named.
  - `OUT OF MVP SCOPE`: excluded by a decision.
  - `REFERENCE`: defined by another decision or contract, not by this register.
- **Approval:** values become `AGREED` only when DEC-30 is approved.

| TR | Threshold | Status | Value | Source | Owner | Needed by |
| --- | --- | --- | --- | --- | --- | --- |
| TR-01 | Drift PSI threshold (`drift_psi_threshold`) | DEFERRED | — | CT-18 §4 (⟨AI⟩ value) | AI Team | AI-072 · CT-18 seed |
| TR-02 | Drift rolling-MAE threshold (`drift_mae_threshold`) | DEFERRED | — | CT-18 §4 (⟨AI⟩ value); one key covers M2, M3 and M4, which have different units | AI Team | AI-072 · CT-18 seed |
| TR-03 | Rolling-MAE window length | DEFERRED | — | Arch §9.1 (C2) | AI Team | AI-072 |
| TR-04 | Data sufficiency per model (M2, M3, M4, C4) | DEFERRED | — | Arch §9.5 gives an estimate (about 9,500 calls a year, "several months"), not a threshold | AI Team | AI-024 (records the criteria here) |
| TR-05 | Phase 2 promotion margin over the Phase 1 baseline (M2, M3, M4) | DEFERRED | — | Arch §10; the meaning of "MAE" for the M4 classifier is open (OD-16) | AI Team | AI-101 · AI-102 · AI-103 |
| TR-06 | C3 Champion/Challenger guard | FILLED | Challenger promoted only if not worse on both MAE and override rate, on held-out time-based data; no numeric margin | Arch §9.3 · UML AD-16 P6/D3 | AI Team | AI-104 |
| TR-07 | Tide prediction tolerance and test period | DEFERRED | — | DEC-27 (tolerance set in DEC-30) | AI Team, with the DEC-27 source | AI-021 |
| TR-08 | BAPLIE size classes and parse-time targets | OUT OF MVP SCOPE | — | Out of MVP scope – per DEC-17 Decision row and CT-12 v1.0 | — | — |
| TR-09 | Test coverage gate | DEFERRED | — | AI-016 acceptance criterion "Coverage gate enforced at the agreed value" · AI-016 task decision item (8) | AI Team | AI-016 (`fail_under`) |
| TR-10 | Port-wide `safety_constraints` defaults (wind, gust, visibility, wave, minimum UKC and others) | DEFERRED | — | CT-18 §1 and §7 | AI Team (seed); input from the Marine Safety Officer through CT-25 (QA Team) | AI-044 · CT-18 seed |
| TR-11 | Window-accuracy definition (C1) | DEFERRED | — | AI-071 (OD-16) | AI Team | AI-071 |
| TR-12 | Stored environmental data freshness | FILLED | 48 h, and the data must cover the assessment horizon | CT-18 v1.0 `part1_stored_data_max_age_hours` · DEC-12 (Closed) · Arch §7.2 · UML 2.10 | AI Team | AI-025 · AI-041 |
| TR-13a | CP-SAT solver time limit | FILLED | 10 s (configurable default; min 1, max 120) | CT-18 v1.0 `solver_time_limit_seconds` · CT-10 | AI Team | AI-055 |
| TR-13b | Total Part 2 pipeline time | DEFERRED | — | No non-NFR source | AI Team | AI-061 |
| TR-14a | Recommendation latency percentiles under concurrency | DEFERRED | — | No non-NFR source | AI Team | AI-061 |
| TR-14b | Parallel solves | DEFERRED | — | No non-NFR source | AI Team | AI-061 |
| TR-15 | Option equivalence | FILLED | 10 % of option 1 | DEC-23 (Closed) · CT-18 `solver_option_equivalence_pct` · CT-10 | AI Team | AI-055 |
| TR-16 | Validation timeout and result TTL | FILLED | 15 s / 600 s | CT-13 · CT-18 `validation_timeout_seconds`, `validation_result_ttl_seconds` | AI Team | AI-060 · AI-067 |
| TR-17 | Part 1 retries | FILLED | 3 | DEC-04 (Closed) · CT-08 v1.0 · CT-18 `part1_max_retries` | AI Team | AI-048 |
| TR-18 | Worker restart time and availability | DEFERRED | — | No non-NFR source; CT-16 raises an alert when a worker is DOWN for more than 2 minutes | AI Team; consulted: Backend Team | AI-090 |
| TR-19 | Evaluation key question (not a threshold) | REFERENCE | — | Master_Context §4 (Port Authority daily bulletin): whether the port can handle more than about 26 vessels a day, assessed experimentally, not a pass/fail limit | AI Team | AI-084 |
| TR-20 | Deviation significance per operation type (UML AD-16 D1) | REFERENCE | — | DEC-09 (Open, Sprint 6); a Port Admin setting | Backend Team | — |
| TR-21 | Part 1 horizon, time step, minimum window, demand slot, gap tolerance | REFERENCE | Gap tolerance 60 min (`part1_max_interpolation_gap_minutes`, min 0, max 120), approved by the AI Team 2026-12-09 | DEC-24 (Closed 2026-12-06); gap tolerance: AI-043, approved 2026-12-09 | AI Team | — |
| TR-22 | Uncertainty margin and window confidence | REFERENCE | — | DEC-25 (Closed 2026-11-05; the MVP uses zero margin and `confidence` NULL) | AI Team | — |
| TR-23 | Tug count per vessel | REFERENCE | — | DEC-20 (Closed, interim tables) | AI Team | — |
| TR-24 | `run_stale_after_seconds` | REFERENCE | — | CT-18 §4 and §7 (the AI Team supplies it with its calculation) | AI Team | — |
| TR-25 | Clock-skew suspect rule | REFERENCE | — | `ClassDiagramContext.md` OI-06 | Backend Team | — |

### DEC-31 · Part 3 scheduling host

| | |
| --- | --- |
| Source | OD-17 |
| Owner | AI Team |
| Status | Open |
| Closing task | DEC-31 · Sprint 6 |
| Affects | AI-073 |
| Decision | ______ |

<div dir="rtl">

**القصة.** الـ Part 3 بيقيّم أداء الـ AI بشكل دوري، بس مفيش حد مسؤول يشغّله، ومفيش queue خاصة بيه. لازم نحدد مين اللي بيقول له "يلا اشتغل".

</div>

**Topic.** There is no `queue:part3`.

**Options:**

1. A scheduler inside the Part 3 worker.
2. The Laravel scheduler enqueues (needs a new queue).

**Recommendation.** Option 1.

### DEC-32 · Availability semantics for pilots and tug masters

| | |
| --- | --- |
| Source | OD-19 |
| Owner | AI Team |
| Status | Closed |
| Closing task | DEC-32 · Sprint 3 |
| Affects | AI-050 · P5-M1 |
| Decision | Closed (2026-11-05): Option 1, made precise. One definition of "available" for pilots and tugs, applied by both the AI (AI-050) and the Backend (P5-M1). A pilot or tug is busy when it is assigned in a confirmed plan, or proposed in option 1 of a `PENDING_REVIEW` or `MODIFIED_BY_STAFF` recommendation, over an overlapping operation interval. Only option 1 holds resources; confirming option 2 or 3 triggers a Backend re-check that refuses the confirmation on a conflict. Until the schema stores an operation interval per pilot and tug assignment, the option or plan window is used (it over-reserves). Full rule in "Decision detail" below. |
| Agreed with | Mostafa Mohamed Rashwan, Leads Council, 2026-11-05. Decided by the Leads Council; the AI Team (owner) is informed. |
| Implementation | `project-ai` AI-050 (port-state loader, done). Backend P4-L1 builds the re-check (Sprint 5) and P5-M1 uses it for the pilot or tug replacement (amended 2026-11-06). |

<div dir="rtl">

**القصة.** المرشد ده "متاح"؟ هو في ورديته، بس اتقترح لسفينة تانية في نفس الوقت ولسه محدش أكد. لو الـ AI والـ Backend عرّفوا "متاح" بشكلين مختلفين، هنحجز نفس المرشد لسفينتين.

</div>

**Topic.** B2 and B5 need a definition of "available".

**Options:**

1. A pilot is on shift and not proposed or assigned in an overlapping window. A tug is available when its status is available and its master is on shift.

**Recommendation.** This option.

**Decision detail.** Option 1, made precise so the AI and the Backend apply the same test.

**Rule (for an operation interval [start, end) of a pilotage or towage job):**

1. **Pilot available** when all hold:
   - (a) the user is active (`users.is_active`) and the active role is Pilot (`user_role_assignments.role` = `MARINE_PILOT`, `active_to` NULL; DEC-36);
   - (b) a shift (`pilot_schedules`, with the times of its `port_shifts` row) covers the whole interval; a job that crosses a shift change is not available;
   - (c) the pilot is not busy (rule 3).
2. **Tug available** when all hold:
   - (a) its status (`tugboats.status`) is not `MAINTENANCE` or `INACTIVE`;
   - (b) its tug master (`tug_master_profiles.assigned_tugboat_id`) is available by rule 1 for the same interval, using `tug_master_schedules` for the shift and the active role `TUG_MASTER`;
   - (c) the tug is not busy (rule 3).

   `BUSY` is a current-state flag set by the Tug Master; it is not used here. Busyness comes only from overlap (rule 3).
3. **Busy.** The pilot or tug appears, with an overlapping operation interval, in:
   - (a) a confirmed operational plan (`operational_plans.status` = `CONFIRMED`); or
   - (b) option 1 of a recommendation whose status is `PENDING_REVIEW` or `MODIFIED_BY_STAFF` (for `MODIFIED_BY_STAFF`, the assignment as modified).

   `INVALIDATED`, `REPLACED` and `REJECTED` recommendations, and options 2 and 3, hold nothing.
4. **Overlap** is measured on the operation interval of the assignment, not on the vessel's berth stay. Intervals are half-open, so back-to-back jobs do not overlap. **Interim source:** the schema does not yet store a separate operation interval per assignment, so the interval used is:
   - for the pilot and tugs of an option, `recommendation_options.planned_start` and `planned_end`;
   - for a confirmed plan, `plan_components.planned_start` and `planned_end` of its `PILOT` or `TUG` row (pilot: `assigned_user_id`; tug: `tugboat_id`).

   This interim interval is longer than the real job, so it over-reserves: it never double-books, but fewer pilots and tugs look free.

   For a confirmed plan's PILOT row, the pilot is `assigned_user_id` when set; before dispatch it is the selected option's pilot (`operational_plans.recommendation_option_id` -> `recommendation_options.pilot_user_id`). Confirmed by the Backend, 2026-11-06 (G-16; amended 2026-11-06).
5. **Same run.** Requests solved in the same run do not hold resources against each other: they are variables of the same solve (DEC-06). The previous `PENDING_REVIEW` or `MODIFIED_BY_STAFF` recommendation of a request in the run holds nothing either, since it becomes `REPLACED`.
6. **Confirming option 2 or 3.** The Backend re-checks the option's pilot and tugs with this rule, excluding the same recommendation's option 1, in the same step as the window re-check (DEC-03). On a conflict the confirmation is refused and names the busy resource; the user picks another option or requests regeneration (MANUAL). There is no override: a double-booked pilot or tug cannot be executed.
7. **Replacing a pilot or tug** (P5-M1) uses the same rule.
8. **One definition.** AI-050 and P5-M1 implement this text and run the same test vectors.

**Open items (follow-ups; they don't reopen the decision):**

1. Backend (G-15): one availability service implementing rules 1 to 4, built in P4-L1 (Sprint 5) and reused by P5-M1 and P5-M2; refusal code `RESOURCE_UNAVAILABLE`, HTTP 409, naming the resource type and id, not the other vessel (`error-codes.md` v1.4). Agreed 2026-11-06 (amended 2026-11-06).
2. Backend (G-14): nullable `pilot_start` / `pilot_end` on `recommendation_options` and `planned_start` / `planned_end` on `recommendation_option_tugs`; when NULL the option window applies, so rule 4 stays valid. P4-L1 copies the job interval into the PILOT and TUG `plan_components` rows. Agreed 2026-11-06 (amended 2026-11-06).
3. AI Team: until item 2 is done, watch for solves that fail on pilot or tug shortage caused by the over-reservation in rule 4.
4. AI Team: write the shared test vectors (overlap edges, shift change, same-run requests, option 2/3 conflict); the Backend runs them in P5-M1.
5. CT-10: add that a pending recommendation holds capacity through its option 1 only (rule 3). Today it says only that "every other pending recommendation is fixed and treated as occupied capacity".

**References:**

- DEC-06 (fixed and variable requests per solve) · DEC-03 (re-check in Laravel) · DEC-36 (one active role) · CT-10 (PortHub `contracts/ATLANTECH_Contracts.md`: line 481, tug master shift change sent as `TUG` (DEC-32); line 497, solve scope and REPLACED).
- Schema: `contracts/db/schema.sql` in PortHub and `docs/ref/db/schema.sql` in project-ai (same lines). `users.is_active` 1816 · `user_role_assignments.role` 1791, `active_to` 1795 · `pilot_schedules` 1011–1025 · `tug_master_schedules` 1733–1747 · `port_shifts.start_time` and `end_time` 1109–1110 · `tug_master_profiles.assigned_tugboat_id` 1722 · `tugboats.status` 1758 · `recommendations.status` 1265 · `recommendation_options.pilot_user_id` 1157, `planned_start` and `planned_end` 1155–1156 · `recommendation_option_tugs` 1137–1144 (no interval) · `operational_plans.status` 923 · `plan_components.planned_start` and `planned_end` 1040–1041.

### DEC-33 · Manual-planning baseline

| | |
| --- | --- |
| Source | OD-20 |
| Owner | AI Team |
| Status | Open |
| Closing task | DEC-33 · Sprint 7 |
| Affects | AI-084 |
| Decision | ______ |
| Proposed change | 2026-10-31 · AI-008 · Draft manual-planning baseline procedure (option 1): (1) **Scenarios:** agreed replay scenarios built from the reference-port data (CT-25, AI-022), each value labelled published or synthetic. (2) **Manual plan:** each scenario is planned with documented manual planning rules agreed with a domain expert. **These rules are still pending** (QA-AI1). (3) **AI and FIFO:** the same scenarios run through the AI recommendation and the FIFO fallback. (4) **Indicators:** the three plans are compared on the six Master_Context §4 indicators: conflicts detected and resolved; resource utilisation (berths, tugs, pilots, equipment); avoidable idle time; estimated operational cost; feasibility and quality of recommendations; downstream effect on re-handling where demonstrated. (5) **Roles:** the QA Team prepares the procedure and scenarios, a domain expert agrees the manual rules, and the AI Team runs the comparison in AI-084 · Reason: AI-008 acceptance criterion "Manual baseline procedure documented"; AI-084 needs a defined baseline · Evidence: Master_Context §4 · Proposal §12 (Table 8) · DEC-33 option 1 · AI-084 · Impact: AI-062 · AI-084; QA Team (QA-AI1, CT-25) · Awaiting: AI Team owner; QA Team and a domain expert for the manual rules |

<div dir="rtl">

**القصة.** عشان نقول إن الـ AI أحسن من التخطيط اليدوي، لازم نعرف التخطيط اليدوي بيتعمل إزاي بالظبط ونقيسه على نفس السيناريوهات. من غير كده المقارنة مالهاش معنى.

</div>

**Topic.** Evaluating the AI needs a comparison with manual planning.

**Options:**

1. Replay scenarios with documented manual rules agreed with an expert.

**Recommendation.** This option; the QA Team prepares the procedure (QA-AI1).

### DEC-34 · Building A4 rules on synthetic data

| | |
| --- | --- |
| Source | Plan decision |
| Owner | AI Team |
| Status | Closed |
| Closing task | DEC-34 · Sprint 3 |
| Affects | AI-044 · AI-051 |
| Decision | Closed (2026-11-20): Option 1. AI-044 (A4) is built and tested on labelled synthetic forecast, tide and surge series behind the same input interface the real pipeline will use (same fields, units, datum and gap handling as `environment_forecast_points`), so AI-044 no longer waits for AI-043; its prerequisites become AI-009 and AI-014, with synthetic fixtures from AI-015 (extended to environmental series if needed). AI-051 consumes AI-044 in Sprint 3 so Part 2 starts CP-SAT (AI-055) in Sprint 4. The real feed (AI-040 → AI-041 → AI-043) connects later through that interface with no change to the rules. Gate: AI-048 is not marked Done until the AI-044 table-driven tests pass on real recorded provider payloads (AI-020) and the real tide (AI-042). Hard limits (wind, wave, visibility, UKC) are never loosened by any data. Every synthetic dataset is labelled synthetic in file names and metadata, and no result on synthetic data is reported as operational performance. Affected teams informed: AI Team (task order), QA Team (labelling and real-data re-test), Backend Team (for information, no contract change). |

<div dir="rtl">

**القصة.** الـ Part 2 (أهم جزء) محتاج قواعد الأمان بتاعة الـ Part 1 عشان يبدأ. لو استنينا الـ Part 1 يخلص كله بالداتا الحقيقية، الـ Part 2 هيتأخر كذا sprint. الحل إننا نبني القواعد على داتا تجريبية الأول.

</div>

**Topic.** The documented critical path is AI-040 → 041 → 043 → 044, but Part 2 needs AI-044 early.

**Options:**

1. A4 is built and tested on synthetic series; the real surge feed joins later.
2. Wait for the full Part 1 chain.

**Recommendation.** Option 1, so Part 2 starts CP-SAT in Sprint 4.


## Product and screen decisions

### DEC-35 · Sign-in identifier

| | |
| --- | --- |
| Source | Screens P-16/P-52 · FR-AC-01 · FR-AC-09 |
| Owner | Backend Team |
| Status | Closed |
| Closing task | DEC-35 · Sprint 1 |
| Affects | P1-C1 · P1-C3 · FE-025 · MB-P52 |
| Decision | Closed (2026-10-28): Option 1. Users sign in with `username` on the web (P-16) and the tablet (P-52); the `users` table has no email column. `username` is unique and stored lowercase; `phone` is contact only and never used for sign-in. P-16 shows a Username field instead of Email. CT-03 and CT-04 use `{ "username", "password" }`. |

<div dir="rtl">

**القصة.** شاشة الدخول على الويب بتطلب email، بس الـ requirements بتقول إن المستخدم بيتعمل بـ username وتليفون ومن غير email خالص. يعني المستخدم مش هيلاقي حاجة يدخل بيها.

</div>

**Topic.** Screens: email on the web, username on the tablet. The FRD creates users with name, username and phone, with no email.

**Options:**

1. Username on web and tablet.
2. Add an email to users and use it on the web.

**Recommendation.** Option 1 because it matches the requirements. P-16 uses username instead of email.

### DEC-36 · One role per user vs role history

| | |
| --- | --- |
| Source | Screens P-24 · P2-E2 |
| Owner | Backend Team |
| Status | Closed |
| Closing task | DEC-36 · Sprint 2 |
| Affects | P2-E2 · FE-045 |
| Decision | Closed (2026-10-28): Option 1. A user has one active role at a time. Assigning a new role ends the current one (`active_to` set) and inserts the new row in the same transaction; rows are never deleted, so `user_role_assignments` keeps the full history. Schema: `uq_ura_active` becomes unique on (`user_id`, `active_assignment_key`) so the database refuses a second active role. P-24 shows the active role and the history list. |

<div dir="rtl">

**القصة.** الشاشة بتقول إن كل مستخدم ليه دور واحد، والـ Backend معمول إنه يدّي أدوار وينهيها بتاريخ. لو موظف اتنقل من Tug Officer لـ Pilotage Officer، هل بيبقى معاه الاتنين؟ ولا القديم بينتهي؟

</div>

**Topic.** The screens say one role; the Backend assigns and ends roles with dates.

**Options:**

1. One active role at a time; history kept with `active_to`.

**Recommendation.** This option.

### DEC-37 · "Reject with reason" on P-44 and P-47

| | |
| --- | --- |
| Source | Screens P-44/P-47 · P5-M2 |
| Owner | Backend Team |
| Status | Open |
| Closing task | DEC-37 · Sprint 6 |
| Affects | P5-M2 · FE-067 · FE-070 |
| Decision | ______ |

<div dir="rtl">

**القصة.** الشاشة فيها زرار "رفض بسبب" للمرشد المقترح، بس الـ Backend مفيهوش endpoint للرفض، وفيه تأكيد أو استبدال بس. لو الـ Frontend عمل الزرار، مش هيلاقي حاجة يكلمها.

</div>

**Topic.** The Backend tasks only have confirm or replace.

**Options:**

1. Add reject with a reason (new endpoint and component status).
2. Confirm or replace only.

**Recommendation.** Option 2: replace covers the case and no new status is needed.

### DEC-38 · Where to activate the tide constituent set

| | |
| --- | --- |
| Source | Screens P-59 · P2-F5 |
| Owner | UI/UX Team |
| Status | Closed |
| Closing task | DEC-38 · Sprint 3 |
| Affects | P2-F5 · FE-076 |
| Decision | Closed (recorded 2026-12-04; agreed with the UI/UX Team, reported by the Backend lead Marwan): Option 1. The tide constituent set is activated on P-59 by the Marine Safety Officer (ability `safety-constraints.manage`, role matrix on `develop`). The navigation channel and its `depth_datum` stay with the Port Admin on P-26 (FR-MD-02, P2-F1). Activation is refused with 422 when the set's `datum_reference` differs from an active navigation channel or any berth `depth_datum` (P2-F5); only one set is active. |

<div dir="rtl">

**القصة.** تفعيل ثوابت المد مع فحص المستوى المرجعي محتاج زرار في شاشة. ممكن يبقى عند الـ Marine Safety Officer أو عند الـ Port Admin، ومحدش قرر مين.

</div>

**Topic.** Activation with the datum check can live on P-59 or P-26.

**Options:**

1. P-59 (Marine Safety Officer).
2. P-26 (Port Admin, next to the chart datum).

**Recommendation.** Option 1, since it is the same Backend task (P2-F5) and the same decision owner.

### DEC-39 · CT Supervisor status list

| | |
| --- | --- |
| Source | Screens P-55 · Flutter tasks |
| Owner | Backend Team |
| Status | Closed |
| Closing task | DEC-39 · Sprint 6 |
| Affects | P5-O8 · MB-P55 |
| Decision | Closed (2026-10-31): Option 1. `new_status` is `STARTED` or `DONE` for terminal components too; P-55 labels them In progress and Executed. Full text in CT-07 v1.0. |

<div dir="rtl">

**القصة.** مشرف التيرمنال بيسجل حالة الشغل من التابلت، بس محدش حدد الحالات اللي هيختار منها. هل هي نفس حالات المرشد (بدأ وخلص)؟ ولا حالات خاصة بالتيرمنال؟

</div>

**Topic.** P-55 says the terminal status list needs confirmation.

**Options:**

1. The same task statuses: In progress and Executed.
2. Terminal-specific statuses from `status_types`.

**Recommendation.** Option 1 for the MVP: In progress and Executed on the terminal component.

### DEC-40 · Mobile Acknowledge event type and payload

| | |
| --- | --- |
| Source | Flutter R1 |
| Owner | Backend Team |
| Status | Closed |
| Closing task | DEC-40 · Sprint 6 |
| Affects | P5-O3 · MB-P55 · MB-P19 · CT-07 |
| Decision | Closed (2026-10-31): Option 1. `type = "ACKNOWLEDGE"` and `payload = { notification_id }`. A repeat is recognised from the notification state and returns `DUPLICATE`; no new column. Full text in CT-07 v1.0. |

<div dir="rtl">

**القصة.** المرشد بيدوس "استلمت" على الإشعار وهو مش متصل بالنت، فالحدث بيتحفظ على الجهاز ويتبعت بعدين. لو شكل الحدث مش متفق عليه، الـ Backend هيرفضه، والنظام هيفضل يصعّد كأن المرشد ماستلمش.

</div>

**Topic.** Acknowledge goes through the Outbox and needs an agreed event type.

**Options:**

1. `event_type = "ACKNOWLEDGE"` and `payload = {notification_id}`.

**Recommendation.** This option, documented in CT-07.

### DEC-41 · Automatic sync right after saving an event while online

| | |
| --- | --- |
| Source | Flutter F4 (suggested) |
| Owner | Mobile Team |
| Status | Closed |
| Closing task | DEC-41 · Sprint 4 |
| Affects | MB-F4A |
| Decision | Closed (2026-12-04, Mobile Team): Option 1. When the app is online, it starts a sync cycle right after an event is saved in the Outbox. Pending events are also sent when the connection comes back, at app start, and every 30 s while any are left. Built in MB-F4A (mobile commit 44b7693). |

<div dir="rtl">

**القصة.** المرشد داس "بدأت" والنت شغال. هل التحديث يتبعت على طول؟ ولا يستنى لحد ما يدوس زرار sync؟ لو استنى، المكتب هيشوف الحالة متأخرة.

</div>

**Topic.** Should the app sync immediately after saving an event when it is online?

**Options:**

1. Yes, immediate sync.
2. Only on triggers (connection restored, sync button).

**Recommendation.** Option 1 so updates reach the office quickly.

### DEC-42 · Staff pages on the tablet and a provisioning screen

| | |
| --- | --- |
| Source | Screens OQ-9 · A-2 |
| Owner | Leads Council |
| Status | Closed |
| Closing task | DEC-42 · Sprint 2 |
| Affects | — |
| Decision | Closed (2026-11-01): Option 1. Staff pages on the tablet and a provisioning screen are not in the MVP, and no task builds them. Brought by Marwan (Backend lead) for the Leads Council. |

<div dir="rtl">

**القصة.** ملف الشاشات القديم كان فيه سؤال: هل موظفي المكتب يستخدموا التابلت؟ وهل فيه شاشة لتجهيز الأجهزة؟ الحاجتين دول مش موجودين في الـ requirements، ولازم نقفل السؤال عشان محدش يشتغل عليهم.

</div>

**Topic.** They are not in the requirements.

**Options:**

1. Not in the MVP.
2. Add them.

**Recommendation.** Option 1.

### DEC-43 · Recommendation confidence field on P-38

| | |
| --- | --- |
| Source | FE-OQ-11 |
| Owner | AI Team |
| Status | Open |
| Closing task | DEC-43 · Sprint 6 |
| Affects | FE-059 |
| Decision | ______ |

<div dir="rtl">

**القصة.** الـ Frontend عايز يعرض "درجة الثقة" في التوصية، بس مفيش حقل زي ده في الـ database، والـ AI مش بيحسبه. يا نشيله من الشاشة، يا نضيفه في كل الطبقات.

</div>

**Topic.** There is no stored confidence field for a recommendation.

**Options:**

1. Not shown.
2. Add a field.

**Recommendation.** Option 1: P-38 shows the objective score and rationale only.

### DEC-44 · Storing the clock-skew review note

| | |
| --- | --- |
| Source | FE-OQ-31 |
| Owner | Backend Team |
| Status | Closed |
| Closing task | DEC-44 · Sprint 6 |
| Affects | P5-O5 · FE-065 |
| Decision | Closed (2026-10-31): Option 1. The flag is shown with no review note for the MVP. |

<div dir="rtl">

**القصة.** ساعة التابلت كانت غلط، فالحدث وصل بوقت مش منطقي واتعلّم "مشكوك فيه". الموظف عايز يكتب ملاحظة إنه راجعه، بس مفيش مكان يتحفظ فيه الكلام ده.

</div>

**Topic.** P-41 shows a Clock-skew suspect flag; where a review note is stored is unclear.

**Options:**

1. Show the flag only, no note.
2. A note field on `actual_status_updates`.

**Recommendation.** Option 1 for the MVP.

### DEC-45 · Display time zone

| | |
| --- | --- |
| Source | FE-OQ-14 |
| Owner | Frontend Team |
| Status | Open |
| Closing task | DEC-45 · Sprint 1 |
| Affects | FE-006 · MB-F1 |
| Decision | ______ |

<div dir="rtl">

**القصة.** الـ database بتسجل كل حاجة بتوقيت UTC. لو الشاشة عرضت الوقت زي ما هو، الموظف هيشوف السفينة جاية الساعة 7 وهي فعلًا جاية الساعة 10 بتوقيت مصر.

</div>

**Topic.** The database is UTC and shifts are local time.

**Options:**

1. Display in port time from `port_profiles.timezone`.
2. User device time.

**Recommendation.** Option 1 on web and mobile.

### DEC-46 · Supported browsers and viewports

| | |
| --- | --- |
| Source | FE-OQ-23 |
| Owner | Frontend Team |
| Status | Open |
| Closing task | DEC-46 · Sprint 1 |
| Affects | FE-006 · FE-108 |
| Decision | ______ |

<div dir="rtl">

**القصة.** من غير ما نحدد المتصفحات والمقاسات اللي هندعمها، الـ QA مش هيعرف يختبر على إيه، وأي مشكلة على متصفح قديم هتبقى bug ملهاش نهاية.

</div>

**Topic.** The test scope must be defined.

**Options:**

1. Latest two versions of Chrome, Edge and Firefox; desktop from 1280 px and tablet from 768 px.

**Recommendation.** This option.

### DEC-47 · Backend environment for development and testing

| | |
| --- | --- |
| Source | FE-OQ-29 |
| Owner | Backend Team |
| Status | Closed |
| Closing task | DEC-47 · Sprint 2 |
| Affects | FE-101 · MB-F4B · QA-01 |
| Decision | Closed (2026-10-29): Option 1 as the target. A shared dev server is updated on every merge to `develop`, and a separate demo on every release; the host and the deployment come with P6-R6 (or earlier if a host becomes available). Until then Frontend, Mobile and QA run the backend from `develop` on their own machine with `docker compose --profile server up -d --build` (app, nginx, MySQL 8.4, Redis 7.4; no local PHP needed; http://localhost:8000). Seed data arrives with P1-B6. Decided by Marwan (Backend lead). |

<div dir="rtl">

**القصة.** الـ Frontend والـ Mobile عايزين يجربوا على API حقيقي، بس الـ Backend شغال على جهازه بس. من غير سيرفر مشترك بيتحدث أول بأول، كل تيم هيختبر على حاجة مختلفة.

</div>

**Topic.** Frontend, Mobile and QA need a server with the latest develop and seed data.

**Options:**

1. A dev server updated on every merge to develop, and a separate demo updated on every release.

**Recommendation.** This option.

### DEC-48 · Field roles on the web

| | |
| --- | --- |
| Source | FE-OQ-12 |
| Owner | Leads Council |
| Status | Closed |
| Closing task | DEC-48 · Sprint 2 |
| Affects | FE-021 |
| Decision | Closed (2026-11-01): Option 1. A pilot, tug master or CT Supervisor who signs in on the web lands on P-20 with a "use the mobile app" message; there is no web version of My Tasks. Brought by Marwan (Backend lead) for the Leads Council. |

<div dir="rtl">

**القصة.** المرشد فتح الموقع من الكمبيوتر وعمل login. مفيش ليه أي شاشة على الويب، فهيشوف إيه؟

</div>

**Topic.** What happens when a pilot, tug master or CT Supervisor signs in on the web.

**Options:**

1. P-20 with a "use the mobile app" message.
2. A web version of My Tasks.

**Recommendation.** Option 1.


## Closed items (for reference)

### DEC-49 · Status and error colours and the icon set

| | |
| --- | --- |
| Source | FE-OQ-21 · FE-OQ-22 |
| Owner | UI/UX Team |
| Status | Closed |
| Closing task | — |
| Affects | FE-015 · FE-018 |
| Decision | Closed. |

<div dir="rtl">

**القصة.** الـ Frontend كان مستني يعرف ألوان الأخطاء والتحذيرات وشكل الأيقونات. الحاجات دي اتعتمدت مع الهوية.

</div>

**Topic.** Colours and button styles are approved.

### DEC-50 · BAPLIE correction and withdraw

| | |
| --- | --- |
| Source | Old screens file vs FRD |
| Owner | Leads Council |
| Status | Closed |
| Closing task | — |
| Affects | P3-H5 · P3-H6 · FE-052 |
| Decision | Closed: implemented (P3-H5, P3-H6) and shown on P-31. |

<div dir="rtl">

**القصة.** ملف الشاشات القديم كان بيقول "مفيش تعديل ولا سحب لملف الـ BAPLIE"، والـ requirements بتقول فيه. اتقفلت على حسب الـ requirements.

</div>

**Topic.** The requirements include correction and withdraw.

### DEC-51 · Shared berths

| | |
| --- | --- |
| Source | Old screens file vs P2-F2 |
| Owner | Leads Council |
| Status | Closed |
| Closing task | — |
| Affects | P2-F2 · FE-049 |
| Decision | Closed: allowed; P-28 takes one or more terminals. |

<div dir="rtl">

**القصة.** ملف الشاشات القديم كان بيقول "كل رصيف لتيرمنال واحد"، والـ database بتسمح برصيف مشترك. اتقفلت إن الرصيف المشترك مسموح.

</div>

**Topic.** The requirements and the schema allow a shared berth.

### DEC-52 · Boat management (P-61)

| | |
| --- | --- |
| Source | Old screens file |
| Owner | Leads Council |
| Status | Closed |
| Closing task | — |
| Affects | — |
| Decision | Closed: future work. |

<div dir="rtl">

**القصة.** كانت فيه شاشة لإدارة الـ boats، بس مفيش جدول ولا requirement ليها. اتنقلت لـ future work.

</div>

**Topic.** There is no boat entity in the requirements or the schema.

### DEC-53 · Screens baseline

| | |
| --- | --- |
| Source | Old Figma |
| Owner | Leads Council |
| Status | Closed |
| Closing task | — |
| Affects | UX-W1 to UX-W6 |
| Decision | Closed. |

<div dir="rtl">

**القصة.** تصميمات الـ Figma القديمة كانت مبنية على ملف شاشات قديم. ملف الشاشات الجديد اتعتمد وبقى هو المرجع.

</div>

**Topic.** The new screens file is approved.

### DEC-54 · Licence, SaaS and READ_ONLY in the task files

| | |
| --- | --- |
| Source | D-11 · OD-18 · AIBD-023 |
| Owner | Leads Council |
| Status | Closed |
| Closing task | — |
| Affects | — |
| Decision | Closed: future work. |

<div dir="rtl">

**القصة.** ملفات التاسكات كان فيها شغل للرخص والـ READ_ONLY، وده كله اتأجل لـ future work.

</div>

**Topic.** Licence and SaaS are approved as future work, and READ_ONLY behaviour is defined by the team.

### DEC-55 · TIMING and NCT recommendation producers

| | |
| --- | --- |
| Source | OD-23 |
| Owner | Leads Council |
| Status | Closed |
| Closing task | — |
| Affects | — |
| Decision | Closed: future work. |

<div dir="rtl">

**القصة.** كان فيه سؤال مين هيعمل توصيات التوقيت والتيرمنال غير الحاويات. الاتنين برا الـ MVP.

</div>

**Topic.** Outside the current scope.

### DEC-56 · SaaS API location and licence signing key

| | |
| --- | --- |
| Source | Backend open inputs |
| Owner | Leads Council |
| Status | Closed |
| Closing task | — |
| Affects | — |
| Decision | Closed: future work. |

<div dir="rtl">

**القصة.** الـ Backend كان سايب سؤالين: الـ SaaS API هيتحط فين، ومفتاح توقيع الرخصة. الاتنين تبع الـ SaaS اللي اتأجل.

</div>

**Topic.** Both belong to SaaS and licensing.

### DEC-57 · Port API status codes, error catalogue and version token

| | |
| --- | --- |
| Source | CT-01 draft and FR-GL-08 vs the code; NFR-CONC-1 vs FR-GL-05 |
| Owner | Backend Team |
| Status | Closed |
| Closing task | CT-01 |
| Affects | FR-GL-08 · NFR-CONC-1 · CT-01 · P1-A2 · P1-C1 · P2-D4 · FE-030 |
| Decision | Closed: (1) the API status set adds 400, 404, 405, 419, 429 and 500 to FR-GL-08's list, with 423 reserved (DEC-54). (2) Stable codes live in `contracts/error-codes.md`. (3) The version token is `updated_at DATETIME(6)`, returned as `version`, not an integer. (4) v1.0 of CT-01 is adopted by the Backend lead without team review. (5) The Backend code is the source of truth for CT-01 and CT-02: Frontend and Mobile review critical changes only, and QA tests without reviewing. |

<div dir="rtl">

**القصة.** الـ FR-GL-08 كان بيعد 7 أكواد بس، والـ API بيرجع أكواد تانية زي 404 و 405 و 419. فاتسجلت القايمة الكاملة، والأكواد الثابتة اتنقلت لملف لوحدها. وكمان الـ NFR-CONC-1 كان بيقول version رقم، والـ FR-GL-05 بيقول `updated_at`، فاتثبت `updated_at` بدقة الـ microseconds.

</div>

**Topic.** The full API status set, one error catalogue file, and one version token.

### DEC-58 · Field task details from the CT-07 Mobile review

| | |
| --- | --- |
| Source | CT-07 review on PortHub PR #27 |
| Owner | Backend Team |
| Status | Closed |
| Closing task | — |
| Affects | P1-C5 · P5-N3 · P5-O1 · P5-O3 · MB-P19 · MB-P54 · MB-P55 · CT-04 · CT-07 |
| Decision | Closed (2026-10-31): (1) Acknowledging any notification of a re-sent task marks all its `SENT` rows `ACKNOWLEDGED`. (2) `notification_logs.status` stays `SENT` · `FAILED` · `ACKNOWLEDGED`; the `ESCALATED` value in the CT-21 example is corrected there. (3) Tasks carry a server-set `system_label` for the P-55 labels (CT-07). (4) `GET /api/v1/system/info` is the connectivity check, with no `GET /system/ping` (CT-04 v1.1). |

<div dir="rtl">

**القصة.** الـ Mobile راجع CT-07 ولقى حاجات مش متحددة: الإشعار بيتبعت أكتر من مرة، فالتأكيد يسري على مين؟ والشاشة بتعرض labels ملهاش مصدر، والـ UML بيعتمد على ping مش موجود في أي عقد.

</div>

**Topic.** The review found gaps between CT-07, CT-21, the P-55 screen and the UML.

**Options:**

1. For the labels: the app works them out from its cache, with a `reason` on `removed`.
2. For the labels: the server sends `system_label`.

**Recommendation.** The Backend recommended Option 1 to save time. The lead chose Option 2, so every client gets the same answer.

### DEC-59 · `port_settings` min and max, and CHAMPION `deployed_at`

| | |
| --- | --- |
| Source | CT-18 · `reference-seed.json` |
| Owner | Backend Team |
| Status | Closed |
| Closing task | DEC-59 · Sprint 2 |
| Affects | P1-B6 · P2-F9 · P2 settings page (P-62) · AI-009 · CT-17 · CT-18 |
| Decision | Closed (2026-11-04): Option 1. `port_settings` has `min_value` and `max_value` (added by P1-B6, backend PR #48), and a `CHAMPION` row in the seed carries `deployed_at`. The AI Team approved CT-18 v1.1 (reported by Marwan). |

<div dir="rtl">

**القصة.** CT-18 بيطلب إن الـ min والـ max يتطبقوا لما الـ setting يتحفظ، بس جدول `port_settings` مفيهوش أعمدة ليهم. وكمان مثال الـ CHAMPION كان ناقصه `deployed_at`، فالصف ماكانش هيدخل الجدول أصلًا.

</div>

**Topic.** CT-18 needs min and max stored and enforced, and the schema has no columns for them. The CT-18 example also breaks the `chk_mlv_champion_deployed` check.

**Options:**

1. Add two columns to `port_settings`.
2. Read min and max from the seed files at runtime.

**Recommendation.** Option 1, chosen by the Backend lead on 2026-10-31, so the app does not depend on contract files in production. It closes when the AI Team approves CT-18 v1.1. A `CHAMPION` row in `seed-spec.json` also carries `deployed_at`.

### DEC-60 · Mobile sign-in from a revoked device

| | |
| --- | --- |
| Source | P1-C3 · lead's answer L2 (Marwan, 2026-11-01) |
| Owner | Backend Team |
| Status | Closed |
| Closing task | P1-C3 |
| Affects | P1-C3 · P2-E3 · MB-P52 · CT-01 (`error-codes.md`) · CT-04 |
| Decision | Closed (2026-11-01): Option 1. A device the Port Admin revoked (`user_devices.revoked_at` set) is refused at mobile sign-in with 403 `DEVICE_REVOKED` (`errors.device_revoked`), audited, and no token is issued. A token of a revoked device is revoked on its next use and gets 401. CT-04 v1.2 carries the detail; it waits for Mobile Team approval, and P1-C3 does not merge before the contract change. |

<div dir="rtl">

**القصة.** الـ Port Admin بيلغي جهاز (tablet) اتسرق أو ضاع، وبعدين اليوزر يحاول يسجّل دخول من نفس الجهاز. العقد ماكانش بيقول إيه اللي يحصل، والـ error codes مفيهاش كود للحالة دي.

</div>

**Topic.** CT-04 lists no refusal for a sign-in from a revoked device, and `error-codes.md` has no code for it.

**Options:**

1. Refuse the sign-in with a new stable code, `DEVICE_REVOKED` 403.
2. Let the user sign in again and clear `revoked_at`.

**Recommendation.** Option 1, chosen by the Backend lead on 2026-11-01: revoking a lost or stolen tablet only works if the device cannot sign itself back in. The code name was proposed by the developer on 2026-11-05.

### DEC-61 · Yard zone type `EMPTY`

| | |
| --- | --- |
| Source | P2-F4 · FR-MD-12 |
| Owner | Backend Team |
| Status | Closed |
| Closing task | P2-F4 |
| Affects | P2-F4 · CT-18 · AI yard solver |
| Decision | Closed (2026-11-30): add the yard zone type `EMPTY` (name "Empty containers", `zone_detail = NONE`) to `reference-seed.json`, `spec_version` 1.1. Approved by the Backend lead; the AI Team review is pending and any change they ask for is made then. |

<div dir="rtl">

**القصة.** الـ yard محتاج zone للحاويات الفاضية، والأنواع المزروعة مافيهاش.

</div>

**Topic.** FR-MD-12 lists an "empty" zone; the seeded zone types have none and `zone_detail` has no EMPTY value.

**Options:**

1. A new zone type `EMPTY` with `zone_detail = NONE`.
2. Use a `GENERAL` zone for empty stacks and record a gap.

**Recommendation.** Option 1.

### DEC-62 · Berthing request limits as Backend `port_settings` keys

| | |
| --- | --- |
| Source | P3-G1 (G1-Q13) · CT-18 |
| Owner | Backend Team |
| Status | Closed |
| Closing task | P3-G1 |
| Affects | P3-G1 · P3-G3 · P2-F1 · CT-18 |
| Decision | Closed (2026-11-29): Option 1. `berthing_same_call_window_hours` (INT, 48, min 1, max 168) and `berthing_eta_past_tolerance_hours` (INT, 6, min 0, max 72) are Backend `port_settings` keys; a missing or invalid row answers 503. Approved by the Backend lead; the AI Team review is pending (workers read only their own keys). |

<div dir="rtl">

**القصة.** حدود طلب الرسو (فترة الطلب المكرر لنفس السفينة، والسماح لـ ETA في الماضي) لازم تتغير من غير deploy.

</div>

**Topic.** The same-call window (48 h) and the past tolerance of the ETA (6 h) must be changeable without a deploy.

**Options:**

1. Two Backend `port_settings` keys; a missing or invalid row is 503.
2. Constants in the code.

**Recommendation.** Option 1.

### DEC-63 · Server log of mobile sync events and event history by period

| | |
| --- | --- |
| Source | CT-07 · FR-MB-02 · FR-EX-06 · Mobile Team request (MB-F4A, MB-P56), 2026-12-04 |
| Owner | Backend Team |
| Status | Closed |
| Closing task | P5-O2 |
| Affects | CT-07 (v1.2) · CT-17 (new table `sync_event_logs`) · P5-O2 · MB-P56 · FR-MB-02 |
| Decision | Closed (2026-12-06): Option 1, approved by the Backend lead and the Mobile Team (Farouk) on PortHub PR #84. Every event answered by `POST /api/v1/sync/events` is kept 12 months in `sync_event_logs` (one row per `client_event_id`, first result), and `GET /api/v1/sync/events?from=&to=` returns the caller's own events for at most 31 days. Built in P5-O2; detail in CT-07 v1.2 section 5. |

<div dir="rtl">

**القصة.** التابلت بيمسح الأحداث اللي خلصت أو اترفضت بعد 30 يوم (FR-MB-02). شاشة P-56 هيبقى فيها فلتر بالشهر، والشهور القديمة لازم تيجي من السيرفر. بس السيرفر بيحفظ الـ status update اللي اتطبق بس في `actual_status_updates`. الـ acknowledgement والحدث المرفوض مالهمش أي صف، مع إن FR-EX-06 بيقول إن الرفض "is logged". ومفيش endpoint بيقرا أحداث قديمة.

</div>

**Topic.** The tablet purges `DONE` and `REJECTED` events after 30 days, and the Mobile Team wants older months from the server. Today the server keeps only applied status updates (`actual_status_updates`); acknowledgements and rejected events leave no row, although FR-EX-06 says a rejection is logged. CT-07 v1.1 has no read endpoint for past events.

**Options:**

1. A Backend-only table `sync_event_logs`: one row per `client_event_id`, written by `POST /api/v1/sync/events` (P5-O2) in the same transaction as the event's effect, holding the first result (`APPLIED`, `DUPLICATE` or `REJECTED`) and `reason_code`. A read endpoint `GET /api/v1/sync/events?from=&to=` returns the caller's own rows. Range at most 31 days, rows kept 12 months, then purged by a scheduled command.
2. Read history from the existing tables only (`actual_status_updates` and the notification's `acknowledged_at`). No new table, but no rejected events and no `DUPLICATE` rows, so FR-EX-06 is still not met.
3. No server history: the tablet keeps the 30-day window only.

**Recommendation.** Option 1, with `from` and `to` (the device works out its own month in UTC, so month boundaries follow the device's time zone), CT-01 page pagination, newest first, and a `task` display copy taken from the plan component when the server still has it. CT-07 v1.2 is minor (additive). P5-O2 builds the table, the log write and the read endpoint, and adds the table to CT-17 with its migration. The 12-month retention is the Backend lead's call.

### DEC-64 · BAPLIE auto-match by vessel and carrier voyage

| | |
| --- | --- |
| Source | P3-H2 (FR-BQ-02) · Leads Council research, 2026-12-05: SMDG BAPLIE 2.2.1 and 3.1.1 user guides, 14 public BAPLIE samples · DEC-29 open item G-01 |
| Owner | Leads Council |
| Status | Closed |
| Closing task | P3-H2 |
| Affects | FR-BQ-02 · FR-BQ-05 · P3-H1 · P3-H2 · P3-G1 · P3-H7 · CT-11 · CT-12 · CT-15 · DEC-29 (G-01) · AI-030 · Frontend vessel and berthing request forms |
| Decision | Closed (2026-12-05): (1) When staff upload a BAPLIE without selecting a request, the file is matched to an open berthing request by the vessel and the carrier voyage number. The vessel is found by the IMO number in the header `TDT+20` or, when the file has none, by its call sign. The voyage must equal the discharge voyage in `TDT` (8028) or one of the `RFF+VON` values; a placeholder such as `UNKNOWN` is ignored. Exactly one match links the file; zero or several answer 422 and staff select the request. The ETA is not used. (2) `berthing_requests.carrier_voyage_number` is new: required when a request is created, nullable for rows created before it; two open requests of the same vessel cannot share it. (3) `vessels.call_sign` becomes required (NOT NULL) and is entered when the vessel is registered. The BAPLIE worker no longer fills it; a different call sign in the file is a WARNING. (4) DEC-29 G-01 is narrowed (see that item); CT-11 v1.3 drops `ONWARD_BAPLIE_ETA`, which can no longer occur. (5) BAPLIE versions (added 2026-12-06 on the AI Team's review): the EDI parser supports SMDG BAPLIE 2.2.1 (UN/EDIFACT D.95B) and 3.1.1 (D.13B) only, as CT-12 says; D.17A is not supported, and FR-BQ-05 is corrected to match. Approved by the Backend lead for the Leads Council; approved by the AI Team on 2026-12-06 (Rashwan, PortHub #89: CT-11 v1.3, CT-12 v1.2, CT-15 v1.2). |

<div dir="rtl">

**القصة.** FR-BQ-02 كان بيطابق ملف الـ BAPLIE بالطلب بالـ IMO والـ ETA في حدود 24 ساعة. البحث وضّح إن الـ ETA اختياري في الـ BAPLIE (من 13 رسالة: 3 بس فيها ETA صالح)، وإن الصناعة بتعرّف زيارة المركب بالمركب + رقم الرحلة بتاع الخط الملاحي. والـ IMO نفسه نادر في الملفات اللي شكلها حقيقي (واحدة من 13) والـ call sign هو الشائع (7 من 13)، أما رقم الرحلة فموجود في الـ 13 كلهم. الـ 24 ساعة كانت متنقولة من مطابقة إقرار EGMSW (Module 9 D-13)، اللي كان ليها مفتاح أساسي، واتنقل الـ fallback بس.

</div>

**Topic.** How an uploaded BAPLIE finds its berthing request when staff don't select one, given that the ETA is optional in BAPLIE and the IMO number is often absent.

**Options:**

1. Vessel (IMO, else call sign) + carrier voyage number; no ETA.
2. Keep IMO + ETA within 24 h (FR-BQ-02 as written).
3. Vessel + voyage, then ETA as a tie-breaker, then the vessel's only open request.

**Recommendation.** Option 1: the voyage is required in `TDT` and present in every sample, the ETA is optional and often empty, and terminal systems key a vessel call on vessel + voyage. Option 3 adds steps that only help when a vessel has two open requests with one voyage, which (2) forbids.

### DEC-65 · Part 3 model registry: `w_part3` registers versions, the Backend promotes

| | |
| --- | --- |
| Source | AI Team request on AI-070 (Rashwan, 2026-12-09): INT-B6, INT-B7 · DEC-08 · CT-15 · CT-17 |
| Owner | Backend Team |
| Status | Closed |
| Closing task | DEC-65 (backend) |
| Affects | DEC-08 (grants) · CT-15 (v1.3) · CT-17 (`ml_model_versions.artifact_sha256`) · AI-070 · AI-101 · AI-103 · AI-105 · AIBD-027 · FR-LM-06 |
| Decision | Closed (2026-12-09): Option B, as the AI Team recommended. (1) `w_part3` gets a column-level INSERT on `ml_model_versions` (`ml_model_id`, `version_no`, `hyperparameters`, `training_window_start`, `training_window_end`, `training_row_count`, `artifact_path`, `artifact_sha256`, `trained_at`) and registers a new trained version, which always takes the default status `CHALLENGER`. It cannot set `status`, `deployed_at` or `retired_at` and gets no UPDATE there, so it cannot insert or make a CHAMPION. (2) The Backend promotes a version to `CHAMPION` and archives the previous one (`ARCHIVED`, `retired_at`) in one transaction, after a human review. This is built with the retraining review (AIBD-027, FR-LM-06, post-MVP); until then the CHAMPION comes from the seed. (3) New nullable column `ml_model_versions.artifact_sha256` CHAR(64), lower-case hex (`chk_mlv_sha256`), written by the worker on INSERT. (4) Phase 1 rule-based methods get no version rows; the Backend does not rely on them. `retraining_runs` stays out of the worker grants until retraining is built. |

<div dir="rtl">

**القصة.** فريق الـ AI خلّص تحميل الموديل الشغّال (CHAMPION) في AI-070. لكن بعد إعادة التدريب، مفيش طريقة يسجّلوا بيها نسخة جديدة، لأن `w_part3` ملوش أي صلاحية كتابة على `ml_model_versions` (DEC-08 أجّلها لحد ما إعادة التدريب تتبني). وكمان محتاجين نحدد مين اللي يرقّي النسخة لـ CHAMPION.

</div>

**Topic.** Retraining (AI-101, AI-103, AI-105) must record new model versions, and someone must promote one to CHAMPION. DEC-08 left Part 3 retraining tables out of the worker grants until retraining is built. Promotion must archive the old CHAMPION and set the new one in one transaction (`champion_key` is unique per model; `chk_mlv_champion_deployed` needs `deployed_at`).

**Options:**

1. Option A: `w_part3` inserts and promotes (INSERT plus UPDATE on `status`, `deployed_at`, `retired_at`). Needs a written exception to DEC-08, and the human review must be enforced in the worker.
2. Option B: `w_part3` inserts CHALLENGER rows only; the Backend promotes after a human review. Fits DEC-08 ("workers insert new rows; the Backend retires old ones").

**Recommendation.** Option B (AI Team and Backend), plus the optional `artifact_sha256` column so the artefact hash lives in the database instead of a sidecar file only.

## AI task decisions

Decisions that belong to one AI backlog task and have no `DEC-` ID. Each is keyed by its task ID; no `DEC-` ID is assigned here. Their text was first drafted on 2026-10-27 as entries DL-001 and DL-002 of the retired decision log and moved here by SETUP-002 unchanged in substance. The one exception: DL-002's per-module queue assignments are left to the AI-010 follow-up on the worker-to-module mapping.

| Task | Item | Owner | Status |
| --- | --- | --- | --- |
| AI-001 | AI scope and component inventory | AI Team | Closed |
| AI-010 | AI code repository location and module structure | AI Team | Closed |
| AI-016 | CI provider, Python tooling and quality gates | AI Team | Proposed |
| AI-014 | Unit, datum and time utilities | AI Team | Proposed |
| AI-003 | AIBD-032 and AIBD-036 outcome for contract v1 | AI Team | Closed |
| AI-012 | Configuration management | AI Team | Proposed |
| AI-011 | Shared worker runtime | AI Team | Proposed |
| AI-013 | Data-access layer | AI Team | Proposed |
| AI-015 | Test harness and scenario generator | AI Team | Proposed |
| AI-050 | Port-state loader: pilot identification, berth availability and holds | AI Team | Proposed |
| AI-053 | Delay-risk Phase 1: missing inputs, boundaries and flags | AI Team | Proposed |
| AI-052 | Service time Phase 1: profile choice, rounding and non-container vessels | AI Team | Proposed |
| AI-044 | A4 threshold feasibility: code lists, scope, comparison, missing values and blocked periods | AI Team | Proposed |
| AI-051 | B2 constraint filter: rules, reason codes, UKC gap and blocked equipment limits | AI Team | Proposed |
| AI-040 | A1 scheduled ingestion: fallback, failed runs, staleness, alert, interval and location | AI Team | Proposed |
| AI-041 | A1 on-demand pull: request horizon, which stored data a request may use, and the FAILED row | AI Team | Proposed |
| AI-042 | A2 astronomical tide: prediction convention, runs, daily job, missing hours and the CI check | AI Team | Proposed |
| AI-043 | A3 surge residual: datum check, interpolation, gaps, rounding and the provider sea-level offset | AI Team | Proposed |
| AI-045 | A5 UKC with Barrass squat: formula, rule order, missing inputs, worst-case current and the berth check | AI Team | Proposed |
| AI-070 | Model registry: champion read, artefact hash and what waits for grants | AI Team | Proposed |
| AI-007 | Peak-time score: a model trained on system feedback | AI Team | Proposed |
| AI-047 | A7 demand and peak congestion: interface, cold-start baseline, model seam and feedback contract | AI Team | Proposed |
| AI-048 | Part 1 run: channel choice, half-hour steps, usable steps, missing data, discarded and manual runs | AI Team | Proposed |

### AI-001 · AI scope and component inventory

| | |
| --- | --- |
| Source | AI-001 · Master_Context §6 · `ATLANTECH_AI_ARCHITECTURE.md` §4.3, §8.14, §9.5, §14, §15 · plan OD-17, OD-23 (plan not in this repository) |
| Owner | AI Team |
| Status | Closed |
| Affects | AI-009 · AI-010 · AI-065 · AI-073 · DEC-21 · DEC-25 · DEC-29 · DEC-31 · DEC-55 |
| Decision | **MVP:** B1 BAPLIE parser (EDI Parser worker) · A1 data ingestion · A2 astronomical tide · A3 surge residual · A4 threshold feasibility · A5 UKC with Barrass squat · A7 demand aggregation (Phase 1) · B2 constraint filter · B3 service time (Phase 1 formula) · B4 delay risk (Phase 1 rule, or NULL until DEC-21 is closed) · B5 CP-SAT solver with FIFO fallback · B6 template rationale · B7 re-planning · B8 yard placement · C1 outcome evaluation · C2 drift monitor. **DATA-GATED:** M2 service time LightGBM (B3 Phase 2) · M3 demand LightGBM (A7 Phase 2) · M4 delay-risk LightGBM (B4) · C3 guarded retraining · C4 forecast bias correction. A data-gated model replaces its Phase 1 path only after passing its baseline comparison. **OUT-OF-SCOPE (future work):** A6 uncertainty margin (the MVP uses zero margin and `confidence` = NULL, DEC-25) · TIMING terminal recommendations and NCT storage allocation (DEC-55) · Vision module · any cross-port or SaaS model sharing. **B8:** working label for Part 2 yard placement (UML assigns it to Part 2; AI Architecture v3 does not list it, while this repository's `ATLANTECH_AI_ARCHITECTURE.md` §8.14 and §14 do). **Owner of B8: AI Team.** Its method is set by DEC-29; the Part 3 scheduling host by DEC-31. |
| Approval | The AI-001 decision record supplied on 2026-10-27 states `Closed`, approved by AI Lead · Team Lead (roles as named in that record), with the decision date left blank. The repository user (Git user `mostafa`) explicitly approved this inventory, and set the B8 owner to AI Team, on 2026-10-28 (SETUP-002). No other approver names or dates are recorded. |
| Proposed change | 2026-12-28 · AI-007 · A7: the trained model M3 is the intended implementation of the congestion score, and the Phase 1 aggregation is its cold start. M3 stays data-gated: it runs only once a version is approved · Reason: project owner's decision (Rashwan), relayed 2026-12-28 · Evidence: AI-007 task decision · Impact: AI-047, AI-100, AI-102, AI-104 · Awaiting: AI Team (owner) |

**Follow-ups (they don't reopen the decision):**

- The supplied record's decision date is blank; add it if the AI Lead or Team Lead provides it.
- DEC-21 (B4 rule), DEC-25 (A6 and confidence) and DEC-29 (B8 method) are Closed (DEC-21 and DEC-25 on 2026-11-05, DEC-29 on 2026-11-07). Still open: DEC-31 (Part 3 host).
- `Master_Context.md` §6.4 calls C3/C4 "future work", while this decision and Architecture §9.5 call them data-gated. The owner of `Master_Context.md` should align its wording.

### AI-010 · AI code repository location and module structure

| | |
| --- | --- |
| Source | AI-010 · `Master_Context.md` §5.4 · `ATLANTECH_AI_ARCHITECTURE.md` I-5, §4.3 · D18 · plan F-18 (plan not in this repository) |
| Owner | AI Team |
| Status | Closed |
| Affects | AI-011 – AI-016 · CT-26 |
| Decision | (1) AI code lives in `Atlantech-project/project-ai`, with one `feature/<task>` branch per task from `develop`, merged by pull request. (2) Top-level modules: `common/` (shared by all workers), `edi/` (EDI Parser, B1), `part1/` (A1–A7), `part2/` (B2–B8) and `part3/` (C1–C4, periodic). Each part is one deployable worker (D18). Implemented as a documentation-only skeleton by AI-010 (PR #3, merged into `develop` as `9edc32e`). |
| Approval | AI-010 was merged into `develop` on 2026-10-27 (PR #3). The repository user (Git user `mostafa`) approved the location and the five modules as a decision on 2026-10-28 (SETUP-002). No other approver names are recorded. |

**Follow-ups (they don't reopen the decision):**

- **Worker-to-module mapping for yard and validation.** The module READMEs from AI-010 still place B8 on `queue:part2` and have no validation worker. The newer closed decisions use a separate yard worker on `queue:yard` (`w_yard`, DEC-16, CT-11) and a validation worker on `queue:validate` (`w_validate`, DEC-03, DEC-18, CT-13), with accounts set by DEC-08. Where these two workers live in the module tree, and the matching README text, still need to be decided. That README update should also refresh the "Pending" list in `common/README.md`, which still names DEC-02 and DEC-10, both now Closed.
- **Left open by AI-010:** Python tooling, version, dependency management and environment (OQ-1); the in-repo location of schemas (OQ-2); tests, tools and model-artefact locations (OQ-7). The "FastAPI module" question is moot, because DEC-10 cancelled FastAPI.
- `Master_Context.md` §5.4 lists `project-backend`, `project-frontend` and `project-mobile` but not `project-ai`. Its owner should add it.

### AI-016 · CI provider, Python tooling and quality gates

| | |
| --- | --- |
| Source | AI-016 (backlog: "CI provider not documented") · AI-010 follow-ups OQ-1 (Python tooling, version, dependency management, environment) and OQ-7 (test location) · CT-17 §2 (MySQL 8.4, UTC sessions) · CT-08 (unprefixed keys, RPUSH/BLPOP) · AI-012 AC "No secret in the repository (scan in CI)" |
| Owner | AI Team |
| Status | Proposed |
| Affects | AI-011 – AI-015 (all code is written under these gates) · AI-012 (CI secret scan) · AI-008 / DEC-30 (coverage figure) |
| Decision | ______ |
| Proposed change | 2026-10-28 · AI-016 · (1) **CI:** GitHub Actions, `.github/workflows/ci.yml`, on every push and every pull request, no path filters. (2) **Python 3.14** (`requires-python = ">=3.14,<3.15"`, `.python-version`). (3) **uv** with a committed `uv.lock`; the project is not packaged (`tool.uv.package = false`). (4) **Tools:** Ruff (lint and format), mypy strict with an explicit `files` scope, pytest and pytest-cov. PyMySQL and redis-py are test-only (`test` dependency group); production DB and Redis clients are chosen by AI-011 / AI-013. (5) **Tests:** `tests/unit/`, `tests/integration/`, `tests/support/` at the root; the production package layout (OQ-8) stays with AI-011. (6) **Services in CI:** `mysql:8.4` (CT-17) and `redis:7.4`, the latter **provisional** until the Backend Team confirms its Redis version. (7) **Secret scan:** Gitleaks CLI 8.30.1, pinned and checksum-verified (not the separately licensed Gitleaks Action), over the full fetched history; one narrow allowlist for false positives, each entry justified in the AI-016 status record; GitHub secret scanning and push protection to be enabled by a repository admin. (8) **Coverage:** measured and reported, **no threshold** until AI-008 / DEC-30 agrees the figure. (9) **Required check:** the aggregate job `ci-ok`, to be required by branch protection on `develop`, `main` and `release` (PR required, branch up to date, no bypass), applied by a repository admin · Reason: AI-016 needs a CI provider and tooling, and AI-010 left OQ-1 open · Evidence: `docs/tasks/status/AI-016.md` (Python 3.14 compatibility check, local and Linux-container runs) · Impact: every AI task's local setup and CI; Backend (Redis version) · Awaiting: AI Team owner |
| Approval | None yet as the team decision. The repository user (Git user `mostafa`) approved these choices for the AI-016 implementation on 2026-10-28. |

**Follow-ups (open):**

- The Backend Team confirms the Redis version; until then `redis:7.4` is provisional.
- A repository admin enables branch protection with `ci-ok` required and GitHub secret scanning with push protection; both are verified afterwards and recorded in the AI-016 status record.
- AI-008 / DEC-30 supplies the coverage figure, which becomes `fail_under` in `pyproject.toml`.

### AI-014 · Unit, datum and time utilities

| | |
| --- | --- |
| Source | AI-014 (backlog: "Reject unknown units; never guess") · `ATLANTECH_AI_ARCHITECTURE.md` §7.2, §7.3, §13.1 · `ClassDiagramContext.md` (`SpeedUnit`, `VisibilityUnit`, `ConstraintUnit`, `PortShift`, `PortProfile.timezone`) · AI-010 follow-up OQ-8 (package layout) · DEC-27 (datum, Open) |
| Owner | AI Team |
| Status | Proposed |
| Affects | AI-020 · AI-021 · AI-025 · AI-044 and every later worker using `common` · AI-011 (OQ-8) |
| Decision | ______ |
| Proposed change | 2026-10-29 · AI-014 · (1) **Layout:** `common/__init__.py`, `common/units.py`, `common/time.py`, `common/datum.py`, imported as `common.units` / `common.time` / `common.datum`; tests in `tests/unit/common/`; the final package layout is left to AI-011 (OQ-8). `common/time.py` shares the stdlib `time` name: safe with absolute imports, and no script is ever run from inside `common/`. (2) **Time-zone data:** `tzdata` is an unconditional runtime dependency (`tzdata>=2026.6`, locked in `uv.lock`), so every platform uses the same IANA database version; zones come only from `zoneinfo.ZoneInfo`, with no OS fallback. (3) **Datum:** consistency check only; `MissingDatumError` for a missing or empty value, `DatumMismatchError` unless the tide set's `datum_reference`, the channel's `depth_datum` and the berth's `depth_datum` are exactly equal (no normalisation); no conversion between datums, which depends on DEC-27. (4) **DST:** a local time in a spring-forward gap raises `NonExistentLocalTimeError`, one in a fall-back overlap `AmbiguousLocalTimeError` (both `LocalTimeError`); no fold or earlier/later option, and any such option needs its own decision · Reason: AI-014 must convert units and times in one place and never guess (backlog guidance) · Evidence: `docs/tasks/status/AI-014.md`, tests in `tests/unit/common/` · Impact: AI-020, AI-021, AI-025, AI-044 and every later worker using `common`; AI-011 (OQ-8) · Awaiting: AI Team owner |
| Approval | None yet as the team decision. The repository user approved these choices for the AI-014 implementation on 2026-10-29. |

### AI-003 · AIBD-032 and AIBD-036 outcome for contract v1

| | |
| --- | --- |
| Source | AI-003 (backlog: "Every AIBD contract marked PROPOSED is either approved or explicitly rejected") · AIBD §2.1 AIBD-032 and AIBD-036, as supplied by the AI lead on 2026-11-03 (`ATLANTECH_AI_BACKEND_DEPENDENCIES.md` is not in the repository) · CT-16 · CT-18 · AI-090 · AI-009 |
| Owner | AI Team |
| Status | Closed |
| Affects | AI-003 · AI-009 · AI-090 |
| Decision | (1) **AIBD-032** is rejected as a contract v1 item. Health visibility is covered by CT-16 (Approved). The supervision tool is a deployment choice, left to AI-090. (2) **AIBD-036:** CT-18 v1.0, approved on 2026-10-27, defines the seed shape and scope, and that counts as approval for contract v1. The seed content is AI-009's deliverable and stays tracked there. |
| Approval | Decided by MennaGamal-87 (AI lead), 2026-11-03. Item (2) rests on the existing CT-18 approval by the Backend Team. |

**Follow-ups (they don't reopen the decision):**

- AI-090 chooses the supervisor tool. The AI lead cites implementation plan §7, "supervisor tool chosen in AI-090"; that plan is not in this repository.
- AI-009 delivers the seed content and the ⟨AI⟩ values in CT-18. This decision doesn't make AI-009 done.
### AI-012 · Configuration management

| | |
| --- | --- |
| Source | AI-012 (backlog) · DEC-12 · DEC-08 · CT-18 §4 and §7 · CT-08 §7 · `ATLANTECH_AI_ARCHITECTURE.md` (secrets live in environment configuration) · AIBD §6.1 as quoted by the user on 2026-11-03 (`ATLANTECH_AI_BACKEND_DEPENDENCIES.md` is not in the repository, so the names were not checked against it) |
| Owner | AI Team |
| Status | Proposed |
| Affects | AI-011 · AI-013 · AI-020 and every worker · Backend Team (deployment environment, BOOL text) |
| Decision | ______ |
| Proposed change | 2026-11-03 · AI-012 · (1) **Layout:** `common/config.py`, imported as `common.config`; final package layout left to AI-011 (OQ-8). (2) **Environment names:** `AI_DB_HOST`, `AI_DB_USER_<PART>`, `AI_REDIS_URL`, `AI_PROVIDER_PRIMARY_KEY`, `AI_PROVIDER_SECONDARY_KEY`, `AI_ARTIFACT_DIR`, `AI_BAPLIE_VOLUME` (AIBD §6.1), plus `AI_DB_PASSWORD_<PART>`, `AI_DB_PORT` and `AI_DB_NAME`. `<PART>` is `PART1`, `PART2`, `YARD`, `EDI`, `VALIDATE` or `PART3`, one per DEC-08 account. CI maps its existing `MYSQL_*` and `REDIS_URL` values to these names without renaming them. (3) **Missing configuration:** a missing database or Redis variable stops the worker at startup. The startup check covers only keys the worker uses that have an approved value in CT-18 today; ⟨AI⟩ keys are read when a job needs them, and a problem during a job fails that job with `CONFIGURATION_ERROR` (CT-08 §7, CT-18 §4). (4) **Refresh rule:** per job, no cache (DEC-12), on an autocommit connection, or committing or rolling back after every read. (5) **BOOL text:** exactly `1`, `0`, `true`, `false`; anything else is an error. (6) **DECIMAL:** parsed with `Decimal`, never `float`. · Reason: no contract names the environment variables or the BOOL text, and backlog criterion 1 ("stops the worker") needs reconciling with CT-08 §7 and CT-18 §4 · Evidence: `common/config.py`, `tests/unit/common/test_config.py`, `tests/integration/test_port_settings.py` · Impact: AI-011, AI-013, AI-020 and every worker; Backend for (2) and (5) · Awaiting: AI Team owner; Backend Team to confirm the environment names and what Laravel writes for BOOL values |
| Approval | None yet as the team decision. The repository user approved these choices for the AI-012 implementation on 2026-11-03. `AI_DB_PORT` and `AI_DB_NAME` were added by the implementer, not taken from AIBD §6.1, because a connection needs them and code holds no defaults; the user approved them the same day. All the names stay Proposed, awaiting Backend confirmation. |

### AI-011 · Shared worker runtime

| | |
| --- | --- |
| Source | AI-011 (backlog) · CT-08 §2, §6 and §7 · CT-10 · CT-11 · CT-12 · CT-14 · CT-15 · CT-17 · DEC-04 · DEC-08 · AI-010 follow-ups OQ-2 and OQ-8 |
| Owner | AI Team |
| Status | Proposed |
| Affects | AI-013 and every worker · AI-090 (schema files) · Backend Team (`AI_SCHEMA_DIR`, CT-08, CT-15, DEC-08, `chk_p1r_retry`) |
| Decision | ______ |
| Proposed change | 2026-11-03 · AI-011 · (1) **Layout (OQ-8):** `common/runtime/`, imported as `common.runtime.<module>`; no packaging; workers run as `python -m <module>` from the repository root. (2) **Connections:** the runtime takes a DB-API connection factory, in manual commit; AI-013 owns the driver and pool. (3) **Wrong queue:** a `job_type` that doesn't match the queue is logged at ERROR with `job_type`, `run_id` and queue, dropped and never claimed. This deviates from CT-08 §6 step 3; a `Proposed change` to CT-08 is on PortHub. A missing `job_type` isn't treated as a wrong queue. (4) **Retries:** immediate, no delay. (5) **Schemas (OQ-2):** loaded from `AI_SCHEMA_DIR`, Proposed like the AI-012 names. It defaults to `docs/ref/ai-payloads/` only inside a Git checkout (development and CI), with a warning. A missing schema stops the worker at startup. (6) **`part1_max_retries` above 3:** `CONFIGURATION_ERROR`, never clamped, until the Backend resolves it against `chk_p1r_retry`. (7) **`yard_runs.retry_count`:** used; a `Proposed change` to CT-15 and DEC-08 is on PortHub. (8) **Before settings are read:** a failed read gets one retry, since Part 1's limit isn't known yet. (9) **Logs:** an exception is logged as its type and traceback location, never its text. · Reason: no contract covers (1), (2), (4), (5), (8) and (9), and (3) and (6) handle gaps in the approved text · Evidence: `common/runtime/`, `tests/unit/common/runtime/`, `tests/integration/test_worker_runtime.py` · Impact: AI-013, AI-090 and every worker; Backend for (3), (5), (6) and (7) · Awaiting: AI Team owner; Backend Team for (3), (5), (6) and (7) |
| Approval | None yet as the team decision. The repository user approved these choices for the AI-011 implementation on 2026-11-03, including `yard_runs.retry_count` for the AI Team. |

**Follow-ups (they don't reopen the decision):**

- Retry delay is undefined. If a provider needs one, it should come from `port_settings`.
- AI-090 ships the schema files and sets `AI_SCHEMA_DIR`.
- Where the yard and validation workers live in the module tree (AI-010 follow-up).

### AI-013 · Data-access layer

| | |
| --- | --- |
| Source | AI-013 (backlog) · CT-15 · CT-17 §2 and §6 · DEC-08 · AI-010 follow-up OQ-8 |
| Owner | AI Team |
| Status | Proposed |
| Affects | Every worker · AI-015 · AI-090 (TLS, environment) · Backend Team (CT-17 test setup, environment names) |
| Decision | ______ |
| Proposed change | 2026-11-03 · AI-013 · (1) **Layout (OQ-8):** `common/db/`, imported as `common.db.<module>`. (2) **Driver:** SQLAlchemy Core, PyMySQL and `cryptography`, pinned in `uv.lock`. (3) **Connections:** `connect_worker` gives one transaction shared by the runtime's raw cursors and the repositories, with a pool of one and one overflow, and a pre-ping. (4) **Test setup, a deviation from CT-17 §6:** tests run on our own CI services, not the Backend's docker compose, from the full `schema.sql` with the six accounts created as `atlantech:worker-accounts` does, and without the CT-18 seed. (5) **Schema copy:** `docs/ref/db/schema.sql`, byte-exact, with its source commit and SHA-256 in `schema.sql.source.json`, checked offline. (6) The backlog's "PortSync.md DDL" is read as `contracts/db/schema.sql`. (7) **Initial status of `recommendations`:** workers insert only `PENDING_REVIEW`. CT-15 names no status; evidence: DEC-06 and CT-10 ("Only the previous PENDING_REVIEW version of a solved request becomes REPLACED"), the CT-20 example and the schema default. (8) **Datetimes:** a value with an offset is converted to UTC; one without is taken as UTC; workers create only aware values, with `datetime.now(UTC)`. Reason: the task needs these, and CT-17 §6's setup isn't usable from this repository's CI. Evidence: `common/db/`, `tests/integration/test_worker_accounts.py`, `tests/integration/test_db_layer.py`, `tests/integration/test_runtime_real_accounts.py`. Impact: AI-015 and every worker; Backend for points 4 and 7. Awaiting: AI Team; Backend Team for points 4 and 7 |
| Approval | None yet as the team decision. The repository user approved these choices for the AI-013 implementation on 2026-11-03 and 2026-11-04. MennaGamal-87 (AI lead) approved on 2026-11-04 counting the privilege matrix as Backend-approved, because it is generated from Backend's `workers.sql` and CT-15 is approved by Backend; `yard_runs.retry_count` stays pending its PortHub Proposed change. |

**Follow-ups (they don't reopen the decision):**

- CT-15 writes the worker's `lifecycle_status` value as `GENERATED`; the ENUM and CT-11 use `YARD_REC_GENERATED`. The code follows the ENUM. CT-15's wording should be corrected.
- **Deployment risk for AI-090:** workers and MySQL share the port server, so TLS may be off there. PyMySQL 1.2.3 uses TLS by default, without checking the certificate. Without TLS, its first `caching_sha2_password` login crashes, even with `cryptography` installed. Backend question: does production/prototype MySQL offer TLS to the worker accounts? If not, it must be fixed before deployment.
- `database/grants/workers.sql` on backend `develop` has a stray `-- DEMO (do not merge)` comment that isn't in `schema.sql`.

### AI-015 · Test harness and synthetic scenario generator

| | |
| --- | --- |
| Source | AI-015 (backlog: "Never present results on synthetic data as operational performance"; "Distribution choices are assumptions; document them") · `Master_Context.md` §4 · NFR-CAP-1 (`UML_Context.md`) · AI-010 follow-up OQ-7 (locations for tests and tools) · AI-013 follow-up (real seed data with parent rows) |
| Owner | AI Team |
| Status | Proposed |
| Affects | AI-022 · AI-061 · AI-062 and every later test that needs master data |
| Decision | ______ |
| Proposed change | 2026-11-05 · AI-015 · (1) **Locations (OQ-7):** `tools/scenario_generator/` (generator, command line `python -m tools.scenario_generator`), `tests/fixtures/` (sample scenarios and the seed register `scenario_seeds.json`), `tests/support/scenarios.py` (fixture loader). (2) **Format:** one JSON file per scenario, `SYNTHETIC_<size>_seed<N>.json`, with a `metadata` block (`synthetic: true`, `label`, `size`, `seed`, `days`, `generator_version`, `start_date`, `counts`, `assumptions`) and rows per table in insert order. (3) **Label rule:** every file name starts with `SYNTHETIC_`, every name inside the data starts with "SYNTHETIC" (the generator does this and a test checks it), and the loader refuses a file or scenario whose file name or metadata isn't labelled. The port has no UN/LOCODE, sits at latitude 0, longitude 0, and IMO numbers carry a deliberately wrong check digit, so no real port or ship can be meant. (4) **Reproducibility:** one `random.Random(seed)`, a fixed start date (2026-01-05 UTC) and no wall clock; the samples are compared byte for byte with a fresh run. (5) **Loading:** with foreign key checks on, in one transaction, into the schema copy `docs/ref/db/schema.sql`. (6) **Assumptions:** the distribution choices are listed in `tools/scenario_generator/README.md` and in each file's metadata. They are assumptions, not Damietta data. (7) **Scope:** master data for the port, terminals, berths, channel, tugboats, vessels and berthing requests only; users, tides, weather, pilots, containers and BAPLIE data are not generated · Reason: the backlog asks for repeatable scenarios before real data exists, and no document fixes the file format or locations · Evidence: `tools/scenario_generator/`, `tests/unit/tools/`, `tests/integration/test_scenario_load.py`, `docs/tasks/status/AI-015.md` · Impact: AI-022, AI-061, AI-062 · Awaiting: AI Team owner |
| Approval | None yet as the team decision. Mostafa Rashwan (Lead Council) approved the AI-015 task and its PROPOSED justification on 2026-11-05, and the implementation plan the same day. |

**Follow-ups (they don't reopen the decision):**

- The schema copy is at PortHub `b4d2deb`. A Backend migration adds `port_settings.min_value` and `port_settings.max_value`; the generator writes no `port_settings` rows, so it is not affected, but the copy needs refreshing when PortHub regenerates `schema.sql`.
- AI-022 supplies real reference-port master data; this generator doesn't replace it.

### AI-050 · Port-state loader: pilot identification, berth availability and holds

| | |
| --- | --- |
| Source | AI-050 (backlog: "Pilot occupancy rule F-21 implemented as decided") · AI-006 follow-up "Berth availability rule not written as a separate statement" · DEC-32 · DEC-06 · `schema.sql` `plan_components` (lines 1030–1061), `operational_plans` (918–936), `recommendation_options` (1149–1179), `berths` (240–259) |
| Owner | AI Team |
| Status | Proposed |
| Affects | AI-051 · AI-055 · AI-060 · P5-M1 · DEC-32 (applies it; does not change it) |
| Decision | ______ |
| Proposed change | 2026-11-05 · AI-050 · (1) **Pilot of a confirmed plan.** The pilot of a `PILOT` row of `plan_components` is `assigned_user_id` when it is set; otherwise it is `recommendation_options.pilot_user_id` of the option the plan references (`operational_plans.recommendation_option_id`). `assigned_user_id` wins, because a replacement (P5-M1) may change it. The interval is the `PILOT` row's `planned_start` and `planned_end` (DEC-32 rule 4). A `PILOT` row can identify its pilot only this way, because `chk_pc_resource` leaves its `berth_id`, `tugboat_id` and `terminal_id` NULL. No other component needs the fallback: a `TUG` row is identified by `tugboat_id` (never NULL for a `TUG` row; its master comes from `tug_master_profiles.assigned_tugboat_id`, DEC-32 rule 2(b)), a `BERTH` row by `berth_id`, and a `TERMINAL_OPS` row by `terminal_id`. (2) **Berth available** for `[start, end)` when: (a) `berths.status` is `ACTIVE`, not `MAINTENANCE` or `INACTIVE`; (b) a `berth_terminals` row allows the berth for the request's terminal; (c) it is not busy, meaning it appears, over an overlapping interval, in a `BERTH` row of `plan_components` with `reservation_state = RESERVED` under an `operational_plans` row with `status = CONFIRMED`, or in option 1 of a recommendation whose status is `PENDING_REVIEW` or `MODIFIED_BY_STAFF` (`recommendation_options.berth_id`, `planned_start`, `planned_end`; for `MODIFIED_BY_STAFF` the assignment as modified). `INVALIDATED`, `REPLACED` and `REJECTED` recommendations and options 2 and 3 hold nothing. Intervals are half-open. The option window is the real berth stay, so a berth hold does not over-reserve. A delayed vessel still alongside after its `planned_end` is not detected by the loader; delays arrive as `REPLAN` triggers (CT-10). (3) **Holds carry their request.** Every hold the loader returns (confirmed `plan_components` rows and pending option-1 holds, for berths, pilots and tugs) carries its `berthing_request_id`, and a pending hold also its `recommendation_id` and option rank, so the solver can drop the holds of the requests in the current run and their previous `PENDING_REVIEW` recommendations (DEC-32 rule 5, DEC-06). The loader exposes them and does not drop them itself. Pending holds are not `RESERVED` rows and go beyond the backlog output list; DEC-32 rule 3(b) requires them. (4) **Overlap, not containment:** the loader returns every hold, shift and status row that overlaps `[horizon_start, horizon_end)`; both are required arguments. · Reason: DEC-32 names `assigned_user_id` for the pilot of a confirmed plan, but that column is filled at dispatch (`chk_pc_assigned` allows NULL), so a confirmed plan could show no pilot and the pilot would look free; AI-006 left the berth rule unwritten · Evidence: `schema.sql` lines 922, 1033–1041, 1058–1059, 1155–1157, 248; DEC-32 rules 3 to 5; `part2/state/` and its tests on branch `feature/AI-050-port-state-loader` · Impact: AI-051, AI-055 (the solver drops the holds of its own run), AI-060, P5-M1 (pilot replacement, same rule); Backend · Awaiting: AI Team (owner) |
| Approval | None yet as the team decision. Mostafa Rashwan (Lead Council) approved the AI-050 plan with these rulings on 2026-11-05. |

**Follow-ups (they don't reopen the decision):**

- Backend: confirm rule (1), or fill `plan_components.assigned_user_id` for the `PILOT` row at confirm time, which makes the fallback unnecessary. The Backend confirmed rule (1) on 2026-11-06 (G-16); DEC-32 rule 4 is amended to match.
- If `MODIFIED_BY_STAFF` versions keep the staff-modified assignment somewhere other than option 1 of that recommendation, the loader must read it from there (Backend to confirm).
- 2026-11-22 · schema follow-ups (DEC-32 follow-up 2, G-14; DEC-28 follow-up 1, G-09), now in PortHub `schema.sql` at `d55a263`. Option 1 of a pending recommendation holds its pilot over `pilot_start`/`pilot_end` and each tug over its own `planned_start`/`planned_end` when they are set, else over the option window (rule 4). Each hold is kept only when its own interval overlaps the horizon. The request read carries `loading_container_count` (NULL = not entered, B3 estimates). Branch `feature/AI-050-dec28-dec32-schema-followups`. Writing per-job intervals for new options is AI-058's; the solver still schedules pilots and tugs over the option window, because no source gives the job durations.

### AI-053 · Delay-risk Phase 1: missing inputs, boundaries and flags

| | |
| --- | --- |
| Source | AI-053 (backlog: "Write NULL until a rule is approved; never invent a score") · DEC-21 rules 1 to 5 · DEC-30 TR-10 and TR-12 · CT-18 `part1_stored_data_max_age_hours` |
| Owner | AI Team |
| Status | Proposed |
| Affects | AI-055 · AI-057 · P-38 (Frontend Team) · DEC-21 (applies it; does not change it) |
| Decision | ______ |
| Proposed change | 2026-11-05 · AI-053 · Result = max(W, C), so a missing input can only make the level too low: a HIGH is always reliable, and a LOW or MEDIUM computed with a gap is a lower bound. (1) **NULL stays limited** to DEC-21 rule 5 (forecast missing or older than `part1_stored_data_max_age_hours`, 48 h), plus the degenerate case of no forecast point in the option's window. In every other case the level is computed, and each gap is a flag next to `rules_unvalidated`; the rationale names what was not assessed. (2) **Congestion C unavailable** (median of daily arrivals 0, fewer than 28 days of history, or either input missing): W alone, flag `congestion_unavailable`; never a division by zero, never NULL. (3) **Boundaries:** gust 30 to 35 kn and wave 1.5 to 2.0 m are MEDIUM, both ends inclusive; HIGH is strictly above 35 kn (gust), 20 kn (wind) and 2.0 m (wave); wind has no MEDIUM band. (4) **Safety-limit headroom is not applied**; the result is unchanged even when `safety_constraints` rows exist, until the headroom cut-offs are agreed. (5) **Post-storm backlog:** "1 to 3 days after" is counted in port days (Africa/Cairo, `port_profiles.timezone`), not UTC days. History unknown is kept apart from no HIGH days: unknown gives flag `storm_history_unknown` and rule 3 is not applied. (6) **Partial forecast coverage:** compute, flag `forecast_partial`, and record the coverage (points used vs expected); NULL only when no point falls in the window. · Reason: DEC-21 names one NULL case and gives no behaviour for a missing arrivals source, missing history, partial coverage, the exact edges, or headroom before TR-10 exists · Evidence: DEC-21 "Decision detail" rules 1 to 5 and its evidence table (edges "gust ≤ 30 kn" vs "30–35"); DEC-30 TR-10 (DEFERRED) and TR-12 (proposed); `part2/delay_risk.py` and its tests on branch `feature/AI-053-delay-risk-phase-1` · Impact: AI-055 and AI-056 (the caller supplies the inputs and reads the flags), AI-057 (rationale names what was not assessed), P-38 (level only) · Awaiting: AI Team (owner) |
| Approval | None yet as the team decision. Mostafa Rashwan (Leads Council) gave these rulings on 2026-11-05 as interpretations of DEC-21. |

**Follow-ups (they don't reopen the decision):**

- AI Team (open question 1): say where "expected arrivals in the 24 h around the ETA" (berthing requests by ETA, and which statuses?) and the "daily arrivals" for the median come from. DEC-21 doesn't say.
- AI Team (open question 2): the first 28 days after go-live. The system's own counts give no 28-day median until then, so C is unavailable for every recommendation in that period (flag `congestion_unavailable`, result from W alone, a lower bound). Say whether that is acceptable, or whether a backfilled history (for example the Damietta PortWatch series DEC-21 was calibrated on, scaled by the ratio the rule uses) may seed the median.
- Raise a Proposed change on DEC-21 with the headroom cut-offs when DEC-30 TR-10 is filled.
- Revisit rule (6) when DEC-30 closes: if TR-12 is approved as written and read as part of "stale", partial coverage becomes NULL.
- DEC-21 condition (b) is not done by the pure function, which returns `rule_version`. Recording it in `solver_run_model_versions` belongs to AI-058 (recommendation persistence and version records), and needs a Backend-seeded `ml_model_versions` row for the Phase 1 rule.
- DEC-21 open item 6: the function returns every input (W maxima, C ratio, post-storm flag, coverage). Storing them with each recommendation is AI-058's, and needs a place to store them (the schema has none beyond `rationale_params`); the Backend/AI Team decide where.

### AI-052 · Service time Phase 1: profile choice, rounding and non-container vessels

| | |
| --- | --- |
| Source | AI-052 (backlog: "Resolve profile by date and vessel type with terminal default fallback"; "No valid profile → candidate excluded with reason"; "P90 NULL for FORMULA") · DEC-28 rules 1 to 7 · Architecture §8.6 · `schema.sql` `terminal_productivity_profiles` (1576–1595), `chk_ro_p90` and `chk_ro_values` (1177–1178) |
| Owner | AI Team |
| Status | Proposed |
| Affects | AI-055 · AI-056 · AI-058 · DEC-28 (applies it; does not change it) |
| Decision | ______ |
| Proposed change | 2026-11-07 · AI-052 · (1) **Reference date.** The profile is resolved on one date per request and terminal: the port-local date (Africa/Cairo, `port_profiles.timezone`) of the start of the request's earliest confirmed window, passed in by the caller. B3 runs before the solver, so there is no planned start; a stay that crosses a profile change is not split. (2) **Rounding.** `hours = moves / productivity_rate + fixed_overhead_minutes / 60`, rounded up to 0.01 h (`ROUND_CEILING`) once, at the end, so service time errs long as in DEC-28 and DEC-20. (3) **Profile choice.** A row is valid for the candidate terminal when `valid_from` ≤ date and (`valid_to` is NULL or date ≤ `valid_to`), both ends inclusive. A row for the vessel's type beats the terminal default (`vessel_type_id` NULL). Two valid rows at the same level are bad data (the Backend rejects overlaps) and the candidate is excluded with `AMBIGUOUS_PROFILE`; no row is picked. No valid row: `NO_VALID_PROFILE`. (4) **Non-container vessels.** Excluded with `BASIS_UNDEFINED` for Phase 1: DEC-28 open item 4 sets no basis for them and `berthing_requests` has no cargo-quantity field, so no quantity is guessed. This is the vessel-type check, made before the moves check, so the reason names the real cause. (5) **Safety nets.** A container vessel whose profile unit is not `MOVES_PER_HOUR` is excluded with `PROFILE_UNIT_MISMATCH` (`chk_tpp_unit` makes it impossible for a container terminal); a result of 0 h or less is excluded with `NON_POSITIVE_SERVICE_TIME` (`chk_ro_values` needs P50 > 0). Moves unknown (no ACTIVE BAPLIE) is `MISSING_MOVES`, as DEC-28 rule 5 says. Every result records discharge, loading, `loading_estimated`, moves, the profile id, rate, unit, overhead and date (DEC-28 rule 7). · Reason: DEC-28 and the backlog give the formula and the exclusion but not the date, rounding, tie-break or the non-container behaviour · Evidence: DEC-28 "Decision detail"; `part2/service_time.py` and `tests/unit/part2/test_service_time.py` on branch `feature/AI-052-b3-service-time-phase-1` · Impact: AI-055 and AI-056 (the caller reads the profiles, the BAPLIE rows, the loading count and `port_code`, and passes the date; non-container vessels get `NO_FEASIBLE_PLAN` with `BASIS_UNDEFINED`), AI-058 (stores the inputs) · Awaiting: AI Team (owner) |
| Approval | None yet as the team decision. Mostafa Rashwan (Leads Council) approved the AI-052 plan with rulings 1 to 5 as proposed on 2026-11-07. |
| Known limitation | **Phase 1 gives no service time to vessels other than container vessels.** Until DEC-28 open item 4 is settled, such a request is left out with `BASIS_UNDEFINED`, so it cannot get a recommendation. Accepted by the Leads Council (Mostafa Rashwan) on 2026-11-07 for Phase 1. |

**Follow-ups (they don't reopen the decision):**

- **DEC-28 open item 4 stays open:** the AI Team sets the B3 basis for vessels other than container vessels (a cargo quantity in tonnes, cubic metres or units needs a request field and a matching `rate_unit`). Then `BASIS_UNDEFINED` is replaced by a computation.
- AI-055/AI-056: add the reads this function does not do: `terminal_productivity_profiles` (not in `common/db/tables.py` yet), `port_of_discharge` of the ACTIVE BAPLE (the AI-050 loader's `ManifestEntry` has no such field), `port_profiles.port_code` and the loading count; pass the port-local date.
- DEC-28 open items 1 to 3, 5 to 7 are unchanged (Backend CT-17, CT-10, CT-18; Terminal operations; AI-030).
- A P50 of 10000 h or more would not fit `decimal(6,2)`; not expected from real profiles. The caller or AI-058 should reject it rather than let the insert fail.

### AI-044 · A4 threshold feasibility: code lists, scope, comparison, missing values and blocked periods

| | |
| --- | --- |
| Source | AI-044 (backlog: "Resolve scope by terminal, berth, vessel type, IMDG class; apply comparator; margins only tighten") · DEC-34 (synthetic series behind the real input interface) · DEC-25 (no margin) · Architecture §7.5 · Master_Context §7.3 ("the strictest value wins") · UML 2.10 · `schema.sql` `constraint_types`, `safety_constraints`, `environment_forecast_points`, `forecast_runs` (unit columns), `blocked_periods` · `docs/drafts/ai-payloads/seed-spec.json` (AI-009) |
| Owner | AI Team |
| Status | Proposed |
| Affects | AI-045 · AI-048 · AI-051 · AI-009 (new codes) · Backend Team · Frontend Team (P-37) |
| Decision | ______ |
| Proposed change | 2026-11-20 · AI-044 · (1) **Three code lists.** `constraint_types` has no column naming the quantity a code limits, so `part1/feasibility/series.py` keeps two disjoint lists: codes A4 owns, each mapped to a forecast series (`MAX_WIND_KN` → `wind_speed`, `MAX_WAVE_HEIGHT_M` → `wave_height`), and codes owned elsewhere, with their owner (`MIN_UKC_M` → AI-045, A5; vessel and berth safety codes such as LOA → B2, AI-051, once seeded). A code in neither list with a row that applies to the request fails the run with `CONFIGURATION_ERROR` (CT-08); it is never skipped. Every seeded code is in exactly one list (test). The lists decide, not `category`. (2) **Scope.** A row applies when each scope column is NULL or matches the request's terminal, berth, vessel type or one of its IMDG classes. With no berth, the normal Part 1 case, every berth-scoped row of the requested terminal applies (conservative). The berth is an optional input, so AI-051 can resolve the same rows per candidate berth. Rows scoped to an equipment category never apply in A4. IMDG codes are classes (`2`) or divisions (`2.1`): a row for a class applies to cargo of any of its divisions, and a row for a division applies only to that division (conservative; review finding, user ruling 2026-11-20). (3) **Active period.** Half-open `[active_from, active_to)` in UTC, checked per step; `active_to` NULL is open-ended. (4) **Strictest wins.** Among applicable rows of one type at one step: the lowest value for `MAX_ALLOWED`, the highest for `MIN_REQUIRED`; a tie goes to the lowest row id. `is_hard_safety_limit` does not change A4: every Part 1 limit is hard (D13). (5) **Comparison.** The reading is converted into `constraint_types.unit` with `common.units.convert` (AI-014); a unit of another dimension is `CONFIGURATION_ERROR`. A value equal to the limit passes. No tolerance and no margin (DEC-25): a converted value a hair above the limit blocks, because a tolerance would loosen a hard limit (I-6). (6) **Missing value.** No reading for a series that has an applicable limit blocks the step with reason `MISSING_VALUE`, naming the series; a limit failure has reason `LIMIT_EXCEEDED`. Gap tolerance stays with AI-048 (DEC-24). (7) **Blocked periods.** One period per reason and constraint type per run of adjacent blocked steps (exactly one step length apart), `[first step, last step + step length)`. `MISSING_VALUE` periods are kept separate from `LIMIT_EXCEEDED` periods, and periods of different types or reasons may overlap · Reason: no document maps codes to series, says how no-berth scope or a missing reading is handled, or says how several failing limits become blocked periods · Evidence: `part1/feasibility/` and `tests/unit/part1/feasibility/` on branch `feature/AI-044-a4-threshold-feasibility-rules`; `tests/fixtures/a4/SYNTHETIC_a4_threshold_cases.json` · Impact: AI-045 (owns UKC codes), AI-048 (persists periods and decides gap tolerance), AI-051 (calls the scope resolution per berth; applies equipment limits), AI-009 (each new code needs a list entry), Backend Team and Frontend Team (overlapping periods) · Awaiting: AI Team (owner); Marine Safety Officer on the no-berth rule |
| Approval | None yet as the team decision. The user approved the AI-044 plan with these rulings on 2026-11-20 (items 1 to 7 as changed at approval). |

**Follow-ups (they don't reopen the decision):**

- **Open question for the Marine Safety Officer:** with no berth, a berth-specific limit currently applies to the whole terminal, so it can block entry for a vessel that will not use that berth. Is that the intended Part 1 behaviour, or should berth-specific limits wait for the berth (AI-051)?
- **Open question for the Marine Safety Officer (IMDG):** cargo recorded only by class (`2`) does not get division limits (`2.1`). Should a division limit also apply when the cargo's division is unknown?
- **AI-051 must apply equipment-specific limits** (`safety_constraints.equipment_category_id`); A4 never does. **Blocked** (AI-051, 2026-11-20): the snapshot has no berth–equipment link (the schema links equipment only to a terminal, and the AI-050 snapshot loads no equipment). Unblocking needs an AI-050 loader change (owner: AI Team) or a schema change adding a berth–equipment link (owner: Backend Team). See the AI-051 task decision.
- **Backend Team and Frontend Team (P-37 display):** a proposal's `blocked_periods` can overlap in time, one row per limiting constraint type. The display should not assume one period at a time.
- **AI-048 and Backend Team:** `blocked_periods` has no reason column, so a `MISSING_VALUE` period and a `LIMIT_EXCEEDED` period of the same type look alike once stored. Decide how a missing-data period is stored and shown.
- **AI-009 criterion 1:** gust, visibility and tide/surge codes each need an entry in the A4 list when seeded; the wave unit (metres) is still unconfirmed (AI-009 R-7).
- **Backlog:** AI-044 still lists AI-043 as a prerequisite (§2, §3.2, §5) and the waves and critical path (§3.3, §3.4) still follow it; DEC-34 changed that.

### AI-051 · B2 constraint filter: rules, reason codes, UKC gap and blocked equipment limits

| | |
| --- | --- |
| Source | AI-051 (backlog: "Reuse A4 scope resolution; return reasons as constraint_type codes"; "Filter applied to FIFO output"; "Reasons usable for NO_FEASIBLE_PLAN") · Architecture §8.4, §8.5, §8.8, §8.9 · UML 2.13 · CT-10 `binding_constraints` · CT-13 STRUCTURAL codes · DEC-20 · DEC-32 · AI-044 and AI-050 task decisions · `schema.sql` `berths`, `berth_terminals`, `pilot_rank_limits`, `recommendation_options`, `equipment` |
| Owner | AI Team |
| Status | Proposed |
| Affects | AI-045 · AI-055 · AI-056 · AI-058 · AI-060 · AI-009 · CT-10 · Backend Team (P5-M1 uses the same codes) |
| Decision | ______ |
| Proposed change | 2026-11-20 · AI-051 · (1) **Before the solve, per berth:** `TERMINAL_COMPATIBILITY` (berth not allowed for the requested terminal), `BERTH_UNAVAILABLE` (`MAINTENANCE` or `INACTIVE`), `MAX_LOA` (LOA over `max_vessel_loa`; equal passes), `MAX_DRAFT` (static: arrival draft over `water_depth`; equal passes). **Per request:** `ENTRY_WINDOW` (no confirmed window), `PILOT_UNAVAILABLE` (no active pilot), `PILOT_RANK_LIMIT` (no active pilot whose rank may take the LOA; a rank with no `pilot_rank_limits` row may not), `TUG_COUNT` (fewer eligible tugs in service than AI-054's `n_min`; the detail says "unvalidated" while AI-054's rules are not `APPROVED`, DEC-20 interim tables). Every berth keeps all its reasons. (2) **Marine Safety Officer limits:** B2-owned codes compare a vessel or request attribute (LOA, beam, arrival draft, deadweight) with the strictest applicable row for the candidate berth, found with A4's `resolve_limit`, over the confirmed window (a row active at any moment of `[start, end)` applies). B2 codes are listed by A4 as owned elsewhere; A4-owned codes are not rechecked; codes owned elsewhere (UKC: AI-045) are skipped; a code in no list with an applying row is `CONFIGURATION_ERROR`. The B2 list is empty: no such code is seeded. (3) **On every emitted option, AI or FIFO:** the pairing rules for its berth, the start inside the confirmed window `[start, end)` in UTC (`ENTRY_WINDOW`), and DEC-32 availability over the option's interval with the run's own holds dropped: `BERTH_OCCUPIED`, `PILOT_UNAVAILABLE` (also when no pilot is assigned, with the detail "no pilot assigned": pilotage is compulsory, see the Confirmed rule row), `PILOT_RANK_LIMIT`, `TUG_UNAVAILABLE`, `TUG_COUNT` (option tugs outside `eligible_tugs` don't count). A plan's other options count as holds, so a FIFO plan that double-books fails. (4) **NO_FEASIBLE_PLAN reasons:** one CT-10 `binding_constraints` item per distinct reason, SAFETY first then STRUCTURAL by code, `detail` at most 255 characters naming the berths. (5) **Inputs not in the AI-050 snapshot** (constraint types, `vessel_type_code` → id, AI-054 results) are arguments · Reason: no document fixes the rule set, the codes for rank and tug count, or how a plan's own options are checked against each other · Evidence: `part2/filter/` and `tests/unit/part2/filter/` on branch `feature/AI-051-b2-constraint-filter` · Impact: AI-055 and AI-056 (call the filter before the solve and on every option), AI-058 (writes the reasons), AI-060 (same rules for overrides), Backend Team · Awaiting: AI Team (owner) |
| Approval | None yet as the team decision. The user approved the AI-051 plan with these rulings on 2026-11-20 (seven changes at approval). |
| Confirmed rule | **Pilotage is compulsory for every vessel** at Damietta (entry, departure and movement between berths). An option with no pilot is therefore never valid: it fails with `PILOT_UNAVAILABLE` and the detail "no pilot assigned" (distinct from a pilot who exists but is busy or off shift), and a request with no available pilot ends as `NO_FEASIBLE_PLAN` with `PILOT_UNAVAILABLE`, never as an option with a NULL pilot. Confirmed by team research (2026-11-20). Egyptian ports apply compulsory pilotage under Law No. 24 of 1983 and its amendments; Alexandria Port Authority states pilotage is compulsory for all vessels: https://apa.gov.eg/en/alex-port-navigation-data/. A Damietta Port Authority reference is still to be added. |

**Follow-ups (they don't reopen the decision):**

- **UKC is not enforced by B2 until AI-045 exists.** A berth where the vessel's draft equals the water depth passes `MAX_DRAFT` today. A skipped test ("B2 rejects a berth that fails MIN_UKC_M via AI-045", including `arrival_draft == water_depth`) is enabled with AI-045. AI-045 is a prerequisite for marking AI-055 Done and for any Part 2 demo (user's ruling, 2026-11-20; the backlog does not say so yet).
- **Merge gate for AI-058:** the CT-10 Proposed change (`PILOT_RANK_LIMIT`, `TUG_COUNT`) must be approved by the Backend Team before AI-058 merges. AI-058 does not hide these reasons: without them a `NO_FEASIBLE_PLAN` would be unexplainable to staff.
- **Equipment-specific limits are blocked.** Blocker: the snapshot has no berth–equipment link. The schema links equipment only to a terminal (`equipment.terminal_id`, `equipment_category_id`, no berth column), the AI-050 snapshot loads no equipment rows, and these limits are weather-dependent (for example cranes stop above a wind limit). Unblocking needs an AI-050 loader change that loads terminal equipment, if terminal-level application is enough (owner: AI Team), or a schema change adding a berth–equipment link (owner: Backend Team, schema owner).
- **AI-009:** Marine Safety Officer limit codes must be seeded (and added to the B2 list) before the Marine Safety Officer rules are active in production.
- **Source to add:** a Damietta Port Authority reference for compulsory pilotage (Confirmed rule row).

### AI-059 · B7 re-planning: started components fixed, solve scope from the triggers

| | |
| --- | --- |
| Source | AI-059 (backlog: outputs "New versions or DELAY_REPLAN proposals; previous version unchanged on failure"; guidance "RESOURCE_CHANGE touches pending recommendations only; DELAY_REPLAN fixes STARTED components"; criteria "Each trigger tested", "Failure keeps previous version current", "STARTED components unchanged in DELAY_REPLAN output") · Architecture §8.13 ("Rolling-horizon re-solve with `STARTED` components fixed") and §8.10 ("fixed intervals … for components already `STARTED`") · UML 2.14, SM-5 · CT-07 and DEC-39 (field statuses `STARTED`, `DONE`) · CT-17 `plan_components.derived_status` (from the latest `actual_status_updates` row) · CT-10 (trigger entries, purpose) · DEC-32 rule 4 · AI-050, AI-055, AI-056 task decisions |
| Owner | AI Team |
| Status | Proposed |
| Affects | AI-058 (persists the DELAY_REPLAN proposals) · the PART2_SOLVE handler (AI-059, after AI-058 merges) · Backend Team (confirms the proposal and keeps the started components) |
| Decision | ______ |
| Proposed change | 2026-11-22 · AI-059 · (1) **Begun component:** a BERTH, PILOT or TUG `plan_components` row of the request's CONFIRMED plan with a `STARTED` or `DONE` event; the lifecycle only moves forward, so event order doesn't matter. Rows count unless `RELEASED` (no source says when a row becomes `CONSUMED`, and a finished job is as fixed as a running one). Events are taken as reported (`clock_skew_suspect` is a Part 3 evaluation rule, and keeping a component fixed is the safe side). The pilot is identified as in AI-050 rule 1. Read by the AI-050 loader in the same snapshot (`PortState.started_components`). (2) **Pin:** "fixed" = same resource and same interval. An option has one interval for its berth, pilot and tugs (DEC-32 rule 4), so the pin fixes the option's start and end to the begun components' interval, and B3's estimate is not used for that request; a begun berth or pilot is the only one allowed; begun tugs must be on the option, the rest is re-planned. Begun components with different intervals, more than one begun berth or pilot, or an interval off the whole minute fail the run with `PRECONDITION_FAILED`: one option can't hold them. (3) **Solver and FIFO** narrow the request's domains to the pin; B2 still checks every option, so a pinned resource that is no longer usable (for example a begun tug now in `MAINTENANCE`) gives `NO_FEASIBLE_PLAN` with a reason, never a moved component. A pinned start outside the confirmed window gives `ENTRY_WINDOW`. Every emitted option is checked against its pin; a miss is a `SolverInvariantError`. (4) **Scope:** the run is the union of the trigger entries; `purpose = DELAY_REPLAN` for the `REPLAN` entry; a request in two entries, or a `REPLAN` entry with other than one request, is `INVALID_ENVELOPE` (CT-10 sending rules the schema can't express). (5) **Not built here:** the PART2_SOLVE handler that runs the scope through B2 to B6 and AI-058 (needs AI-058 merged); the "pending recommendations only" check of RESOURCE_CHANGE (needs AI-058's current-version read); the regenerate write (INT-B11). · Reason: the sources say "STARTED fixed" but not how a component is known to be started, what "fixed" means for a one-interval option, or what happens when a started resource is no longer usable · Evidence: `part2/replan.py`, `part2/solver/model.py` (`Pin`), `part2/solver/cpsat.py`, `part2/outcomes.py`, `part2/state/snapshot.py`; `tests/unit/part2/test_replan.py`, `tests/integration/test_port_state_loader.py` (MySQL) on branch `feature/AI-059-started-components-replan` · Impact: Part 2 delay re-plans · Awaiting: AI Team (owner) |
| Proposed change | 2026-11-22 · AI-059 (trigger handler) · (1) **Module** `part2/job.py` (`handler`, `DEFINITION` for `queue:part2`) and `part2/inputs.py` (run horizon, REPLAN plan check, B3 inputs). The runtime (AI-011) claims, retries and commits; the handler writes only through AI-058. (2) **Horizon** = the run's own `solver_runs.horizon_start` / `horizon_end` (set by the Backend, CT-10). (3) **REPLAN** entries must name the request's CONFIRMED plan, else `PRECONDITION_FAILED`; their begun components are pinned (item (2) of the first row). (4) **Requests not found with a vessel** fail the run (`PRECONDITION_FAILED`); a tug requirement DEC-20 rejects is `DATA_UNAVAILABLE` (as AI-060). (5) **B3** per request at its requested terminal on the port-local date of its confirmed window's start (AI-052 ruling 1), from `port_profiles.port_code`, `terminal_productivity_profiles` and the ACTIVE, PARSED BAPLIE's `port_of_discharge`. A request B3 can't time (or without a confirmed window) is `NO_FEASIBLE_PLAN` with STRUCTURAL `ENTRY_WINDOW` "No service time (B3): <reason>", as AI-056 already writes for FIFO; the run outcome is recomputed (none placed → `NO_FEASIBLE_PLAN` / `INFEASIBLE`; some → `PARTIALLY_SOLVED`; FIFO stays `FIFO_FALLBACK`). CT-10 v1.2 `NOT_SOLVED` / `MISSING_MOVES` is not used (Proposed). (6) **B4** is called per option with no forecast: no forecast feed exists (AI-020, AI-021) and no rule says which `forecast_runs` row a solve uses, so the level is NULL (DEC-21 rule 5); congestion and storm history are passed as unavailable (AI-053 items 2 and 5). (7) **Regenerate** (MANUAL or RESOURCE_CHANGE of a request with a current version) is refused by AI-058 before any write (INT-B11); MANUAL and RESOURCE_CHANGE of a request without one are written. The RESOURCE_CHANGE "pending only" rule is AI-058's CONFIRMED refusal ("only REPLAN may re-solve it"). (8) **No model version** is recorded in Phase 1 (`model_version_ids = ()`). (9) **A pinned option** keeps B3's estimate in `service_time_p50_hours` while its interval is the started one; P50 stays the estimate, the interval is the plan. (10) **The REPLAN plan is checked again** in the write transaction, so pins read from a plan that is no longer CONFIRMED are never written; a run horizon that ends before it starts is `PRECONDITION_FAILED` (also held by `chk_sr_horizon`). (11) A request without a confirmed window gets the detail "The request has no confirmed entry window". · Reason: the backlog asks for the trigger jobs but no source says how a run's inputs are read, what happens to a request B3 can't time, or which forecast a solve uses · Evidence: `part2/job.py`, `part2/inputs.py`; `tests/integration/test_part2_job.py` (15 scenarios, MySQL and Redis through `Worker.process_message`), `tests/unit/part2/test_job.py` on branch `feature/AI-059-part2-solve-trigger-handler` · Impact: Part 2 end to end; Backend C-06 handling · Awaiting: AI Team (owner); INT-B11 for item (7) |

**Follow-ups (open):** extending a started component (for example a longer berth stay after a delay) is not in the sources ("keep STARTED"), so it is not done; separate pilot and tug job intervals (DEC-32 G-14, INT-B4) would let a re-plan keep a started pilot job while moving the berth.

### AI-062 · Part 2 validation suite: indicator definitions, the FIFO baseline and what is not defined

| | |
| --- | --- |
| Source | AI-062 (backlog: outputs "Property tests; harness computing conflicts, waiting, utilisation for CP-SAT vs FIFO"; guidance "Indicators exactly as named in the proposal"; criteria "Property suite in CI", "Harness produces the indicator table for any scenario") · Master_Context "Evaluation" (six indicators) · DEC-32 rule 3 (option 1 holds resources) · AI-055, AI-056 task decisions · Proposal §12 and plan §7.2 are cited but not in this repository |
| Owner | AI Team |
| Status | Proposed |
| Affects | AI-084 (evaluation against FIFO and manual baselines) · AI-061 |
| Decision | ______ |
| Proposed change | 2026-11-22 · AI-062 · (1) **Module** `tools/evaluate/harness.py`: `compare` runs the same run through CP-SAT and through FIFO with AI-056's `handle_solve` (FIFO = its timeout path), `indicators`, the table as rows and Markdown; pure. (2) **Input** = what every scenario becomes before a solve: the AI-050 snapshot, the B2 context and B3's service times (from MySQL through the handler's own readers, or from the test builders). (3) **Plan** = option 1 of each placed request (DEC-32 rule 3). (4) **Indicators:** requests placed of total; conflicts = overlapping pairs on the same berth, pilot or tug among the plan's options and against the fixed holds of the snapshot; hard-constraint violations = options B2's `check_plan` rejects; waiting = whole minutes from the confirmed window's start to the start (total, mean, max), AI-055's `WAITING_TIME` minutes; utilisation per kind = minutes booked ÷ (resources of the kind in the snapshot × horizon minutes); feasibility = options passing B2 ÷ placed. Means and shares to 4 decimals, half up; "n/a" when nothing is placed. (5) **Not defined, never estimated:** estimated operational cost and downstream re-handling (R16). (6) **Property suite:** zero conflicts and violations in both plans; an OPTIMAL solve places at least as many requests as FIFO; indicator ranges; determinism; every property asserts that something was placed. CP-SAT is not required to wait less than FIFO: with equal DEC-23 weights it trades waiting against tugs (seeds 2, 4, 11 show more raw waiting). · Reason: the backlog names the indicators but not their formulas, the baseline, or what the plan of a run is; the proposal it points to is not available · Evidence: `tools/evaluate/harness.py`; `tests/unit/part2/test_validation_suite.py`, `tests/integration/test_evaluation_harness.py` (MySQL) on branch `feature/AI-062-part2-validation-harness` · Impact: AI-084, AI-061 · Awaiting: AI Team (owner); R16 for item (5) |

**Follow-ups (open):** formulas for operational cost and re-handling (R16); a manual-planning baseline (AI-084); the indicator names to be checked against Proposal §12 when it is in the repository.

### AI-060 · OVERRIDE validation: applying changes, message keys and change attribution

| | |
| --- | --- |
| Source | AI-060 (backlog: "Same filter code as B2; invocation per OD-03"; criteria "Valid and invalid overrides for each component type tested", "Response matches contract v1") · CT-13 v1.1 (OVERRIDE payload, result, STRUCTURAL codes, example message keys) · `c05-validation.schema.json` · `c06-completion.schema.json` (`validation_result`, `violation`) · DEC-03 · DEC-32 · AI-051 task decision |
| Owner | AI Team |
| Status | Proposed |
| Affects | AI-067 (YARD_ADJUSTMENT, same result shape) · CT-13 (message keys; AI Team owns CT-13, Backend Team reviews) · Frontend Team (translations of the keys) · Backend Team (shows violations, audits `SAFETY_EXCEPTION`) |
| Decision | ______ |
| Proposed change | 2026-11-21 · AI-060 · (1) **Package** `part2.validation` (`parse_changes`, `apply_changes`, `validate_override`, `OverrideResult.validation_result()`), pure: the caller passes the port state, the option and B2's `FilterContext`. (2) **Applying changes:** all items are applied to the option as one plan (CT-13 "validated together"); `BERTH` and `PILOT` replace; `TUG` replaces `original` by `override` (null original = add, null override = remove); `START_TIME` moves the option and **keeps its duration**. A change that does not fit the option (a tug to replace that it lacks, a tug added that it has, an item without its value, a start without a UTC offset) raises `OverrideMismatchError`, which the handler reports as C-06 `FAILED` · `PRECONDITION_FAILED`. (3) **Check:** B2's `check_option` on the changed option; the request's own holds are dropped (its recommendation is the one being changed), every other hold counts. (4) **`message_key`** per STRUCTURAL code: the CT-13 example `validation.berth.draft_exceeded` (`MAX_DRAFT`), and `validation.berth.loa_exceeded`, `validation.berth.terminal_not_allowed`, `validation.berth.unavailable`, `validation.berth.occupied`, `validation.tug.unavailable`, `validation.tug.count_below_minimum`, `validation.pilot.unavailable`, `validation.pilot.rank_limit`, `validation.start.outside_entry_window`; SAFETY codes use the CT-13 example `validation.ukc.below_minimum` for `MIN_UKC_M` and otherwise `validation.safety.<code in lower case>`. (5) **`change_index`:** the index of the one change the code is about — berth codes and berth-scoped SAFETY limits → the `BERTH` item, pilot codes → the `PILOT` item, `ENTRY_WINDOW` → the `START_TIME` item, `TUG_UNAVAILABLE` → the one `TUG` item that adds an unavailable tug; `null` when no such single item exists (for example `TUG_COUNT`, or the option's unchanged berth). (6) **`is_hard_safety_limit`** comes from the `constraint_types` row; an unknown SAFETY code counts as hard. (7) At most 500 violations, then `violations_truncated = true` (CT-13). · Reason: CT-13 fixes the result shape and two example keys but not the other keys, `change_index` attribution or how a start change moves the end · Evidence: `part2/validation/override.py`; `tests/unit/part2/validation/test_override.py` (27 tests, each result validated against `c06-completion.schema.json`) on branch `feature/AI-060-override-validation-service` · Impact: Frontend Team (keys), Backend Team (display), AI-067 · Awaiting: AI Team (owner); Backend Team as CT-13 reviewer for the keys |

**Follow-ups (they don't change the rules above):**

- **Worker handler (2026-11-21, Proposed, branch `feature/AI-060-validate-queue-handler`).** `part2/validation/job.py` reads the option, its tugs and its recommendation status (precondition `PENDING_REVIEW` or `MODIFIED_BY_STAFF`, else `PRECONDITION_FAILED`), rolls back, loads the port state over the option interval and the changed interval together, and builds B2's context with the shared loader `part2/context.py` (`constraint_types`, `vessel_types`, AI-054 tug requirements from the snapshot; `pilot_requested` stays `None`, no such column exists). A change that does not fit the option → `PRECONDITION_FAILED`; tug data DEC-20 rejects → `DATA_UNAVAILABLE`; `YARD_ADJUSTMENT` → `CONFIGURATION_ERROR` until AI-067. Reference rows are read in their own read-only transaction after the snapshot. Evidence: `tests/unit/part2/validation/test_job.py` (12), `tests/integration/test_validate_reads.py` (2, MySQL).
- `YARD_ADJUSTMENT` is AI-067.
### AI-055 · B5 CP-SAT model: objective terms, grid, scheduling order and alternatives

| | |
| --- | --- |
| Source | AI-055 (backlog guidance: "Interval variables and no-overlap; confirmed window as hard bound; deterministic seeds; 10 s limit"; criteria: known optima, zero hard-constraint violations, time limit, options ranked by the approved objective) · Architecture §8.4, §8.8–§8.10 · DEC-06 · DEC-20 (CP-SAT interface) · DEC-23 · DEC-32 · CT-10 · CT-18 §4–§5 · AI-050, AI-051 and AI-054 task decisions |
| Owner | AI Team |
| Status | Proposed |
| Affects | AI-056 · AI-057 · AI-058 · AI-059 · AI-061 · AI-062 · DEC-22 (financial-impact ranking, Closed: Option 1) · DEC-23 (sub-details below; it is not reopened) |
| Decision | ______ |
| Proposed change | 2026-11-21 · AI-055 · (1) **`RESOURCE_COST` of an option = tugs assigned ÷ the request's `N_cap`** (DEC-20), in [0, 1]. DEC-23 and CT-18 name the term but never define it. Berth occupancy was considered and rejected: B3's Phase 1 service time depends on the terminal, not the berth (AI-052), so it is the same for every candidate berth and would be a constant. Requires AI Team confirmation. (2) **`WAITING_TIME` = (start − first allowed start) ÷ (last allowed start − first allowed start)** on the request's confirmed window; 0 when the window allows one start minute. "Worst possible value in the request" (CT-18 §5) is read as the last allowed start. (3) **Minute grid.** Starts and ends are whole UTC minutes: a window's first start rounds up, the last start is the last whole minute before the window end (half-open), a service time rounds up, and other holds widen to whole minutes. Every rounding is conservative. (4) **Scheduling first, then cost.** The model maximises the number of scheduled requests, then minimises Σ 1000 × (w_wait × `WAITING_TIME` + w_res × `RESOURCE_COST`). A request that cannot be placed is left unscheduled (`NOT_PLACED`), never forced or relaxed; AI-056 reports it. (5) **Score.** CP-SAT works on per-minute and per-tug coefficients rounded to 10⁻⁶ of a score unit; the reported `objective_score` is recomputed exactly and rounded half-up to 4 decimals (`decimal(14,4)`). (6) **Options.** Option 1 is the joint solution and holds resources (DEC-32 rule 3), whatever the alternatives score. Options 2 and 3 are solved one request at a time against every other request's option 1, each on a berth no better option of that request uses, and are kept only while their exact score ≤ option 1's × (1 + `solver_option_equivalence_pct` ÷ 100) (inclusive). (7) **Time limit.** `solver_time_limit_seconds` bounds the joint solve and the alternatives together; alternatives left without time are skipped with flag `ALTERNATIVES_TIME_LIMIT`. One search worker and seed 0, so the same input gives the same result unless the limit cuts the search. (8) **Pilot and tug interval.** Each pilot and tug works the whole option interval inside one active shift (its own, or its tug master's), as B2 checks it (DEC-32 rule 4 interim source). (9) **Re-check.** Every emitted option is checked by B2's `check_option`; a failure raises `SolverInvariantError` (a model defect, never a business outcome). (10) **Dependency.** OR-Tools `ortools>=9.15.6755` (cp314 wheels), locked in `uv.lock` with its declared dependencies (`absl-py`, `immutabledict`, `numpy`, `pandas`, `protobuf`, `typing-extensions`). · Reason: DEC-23 settles the terms and weights but not what each term measures, and the backlog does not say how options 2 and 3 are found · Evidence: `part2/solver/cpsat.py`, `part2/solver/model.py`; `tests/unit/part2/solver/test_cpsat.py` (51 tests) on branch `feature/AI-055-b5-cp-sat-allocation-model` · Impact: AI-056 (maps `SolveStatus` and `Unscheduled` to the CT-10 outcomes), AI-057 (term values for the rationale), AI-058 (`objective_score`, `solver_runs.objective_value`, `solve_time_ms`, `solver_version`) · Awaiting: AI Team (owner) |

**Follow-ups (they don't reopen DEC-23):**

- **AI-055 is not `DONE` before AI-045 exists** (user's ruling recorded with AI-051, 2026-11-20): B2 does not enforce UKC yet, so the solver may place a vessel at a berth where its draft equals the water depth.
- **Financial-impact ranking** (Architecture §8.8 "then by financial impact") does not apply: DEC-22 is Closed, Option 1 (2026-12-06). Options are ranked by time only, using the DEC-23 score; there is no financial-impact step.
- **Over-reservation:** with the DEC-32 interim interval, a pilot or tug must be free and on one shift for the whole berth stay, so long stays may find no pilot. Watch for `NOT_PLACED` caused by it (DEC-32 follow-up 3) until G-14 adds `pilot_start` / `pilot_end` and tug intervals.
- **Scale:** the joint model was measured on synthetic instances only (40 requests, 4 berths, 8 tugs, 4 pilots within a 1 s limit in the unit tests). NFR-PERF figures are AI-061's.

### AI-056 · Solver outcomes: FIFO triggers and order, and reasons for unplaced requests

| | |
| --- | --- |
| Source | AI-056 (backlog: "OPTIMAL/FEASIBLE → AI; ERROR/timeout → FIFO by arrival through filter; INFEASIBLE → binding constraints, no recommendation"; guidance "FIFO must never run on infeasibility; total time ≤ 12 s"; criteria: forced timeout → FIFO with reason, infeasible → binding constraints and no recommendation row, FIFO output passes the filter) · Architecture §8.9 · CT-10 v1.1 (run and request outcomes, `result_detail`, `failure_reason`) · AI-051 and AI-055 task decisions · DEC-20 · DEC-32 |
| Owner | AI Team |
| Status | Proposed |
| Affects | AI-058 (persists the result) · AI-059 · Backend Team (`NO_FEASIBLE_PLAN` and `FIFO_FALLBACK` display) |
| Decision | ______ |
| Proposed change | 2026-11-21 · AI-056 · (1) **Module** `part2/outcomes.py`, `handle_solve(...)`, pure; returns the run outcome, `solver_runs.status`, `source`, error category and per-request outcomes, and builds `result_detail` (`recommendation_id` left null for AI-058). (2) **FIFO triggers:** B5's `TIMEOUT` (no solution within `solver_time_limit_seconds`) → `TIMEOUT`; a `SolverInvariantError` (an option B2 rejects, or an impossible CP-SAT status) → `SOLVER_ERROR`. A configuration or data error is not a FIFO trigger: it fails the run (`GENERATION_FAILED`). FIFO never runs when the solve finished, even if it placed nothing. (3) **No request placed** after a finished solve → run `NO_FEASIBLE_PLAN`, `solver_runs.status = INFEASIBLE`, no options. (4) **FIFO order:** `requested_eta`, then request id. Each request takes the earliest start at which a candidate berth, a pilot and tugs are free after the requests before it; starts are tried at the window start and at each time a hold, an earlier FIFO option or a shift changes availability (rounded up to the minute). Tugs: strongest first until `N_min` and `BP_req` are met, never above `N_cap`. FIFO options carry no objective score (NULL). The whole FIFO plan is checked by B2's `check_plan`; a failure raises (a defect), it is never written. (5) **Reasons for a request without an option:** B2's own binding constraints when B2 removed every berth; `ENTRY_WINDOW` when the window holds no whole start minute; otherwise, against fixed holds and the other requests' options, each of `BERTH_OCCUPIED`, `PILOT_UNAVAILABLE` and `TUG_UNAVAILABLE` whose resource is never free for the service time inside the window, or all three, with a "never together" detail, when each is free at some time but never at once. (6) **Not implemented:** the CT-10 v1.2 per-request `NOT_SOLVED` / `MISSING_MOVES` (Proposed, not approved). · Reason: the backlog names the three outcomes but not the FIFO order rule, the failure triggers or how to explain a request the joint solve could not place · Evidence: `part2/outcomes.py`; `tests/unit/part2/test_outcomes.py` (19 tests) on branch `feature/AI-056-solver-outcome-handling` · Impact: AI-058, Backend display · Awaiting: AI Team (owner) |
### AI-057 · B6 rationale: factor rows, placeholder values and what waits for templates

| | |
| --- | --- |
| Source | AI-057 (backlog: outputs "Factor rows per option; template link; rendered text for display"; guidance "One active version per code; no free text generation; no cross-terminal data"; criteria "Every option has ≥ 1 factor", "Rendering tests per template", "Isolation test: no other terminal's data appears"; open question "Language(s) of rationale") · Architecture §8.11 (B6), I-9 · CT-18 §5 and §6 (the worker writes `rationale_template_id` and `rationale_params`; the Backend renders) · `schema.sql` `rationale_templates` (`active_code`), `recommendation_rationale_factors` (`chk_rrf_kind`, `factor_value` decimal(14,4)) · AI-055 and AI-056 task decisions · AI-009 (criterion 3 open; `rationale_templates: []`) |
| Owner | AI Team |
| Status | Approved 2026-12-09 (items 1 to 5, 7, 8) by Rashwan, AI Team Lead (owner), in the AI-057 close-out instruction: "I confirm the AI-057 task decision in docs/ref/ATLANTECH_Decisions.md (items 1 to 5 and 7, 8: factors, placeholders, catalogue). Item 6 (selection) is replaced by the INT-Q4 rule below." Item 3 follows R11 (a) Option 1, approved the same day. Item 6 superseded by INT-Q4 (PortHub PR #97). One reading in the selection rule stays Proposed (row below) |
| Affects | AI-058 (writes the rows) · AI-066 (yard rationale reuses the template grammar) · QA Team / domain reviewer (INT-Q4) · Backend Team (renders the text) |
| Decision | (1) **Modules** `part2/rationale/templates.py` (CT-18 §6 placeholder grammar, `TemplateCatalog`, `render`) and `part2/rationale/build.py` (`build_rationales`, `objective_factors`, `option_params`); pure, they read and write nothing; AI-058 resolves codes to ids and writes. (2) **Factors of an AI option:** one `OBJECTIVE_TERM` row per DEC-23 term the solve scored (`WAITING_TIME`, `RESOURCE_COST`); `factor_value` = the term's share of `objective_score`, normalised value × weight × 1000 (CT-18 §5), rounded half-up to 4 decimals, so the shares add up to the score within rounding; `display_order` = largest share first, ties by code. No `CONSTRAINT` row: a solved option has no binding constraint, and no source says which constraint "drove" a placed option. (3) **FIFO options:** no factor row, in a separate function (`fifo_factors`) (R11 (a) Option 1, approved 2026-12-09). Scope exception: criterion 1 reads "every AI option"; a FIFO option is explained by its template `BERTH_FIFO` and `recommendations.source = FIFO`. (4) **Placeholder values** the worker fills for a berth option, all from the option's own request, berth and confirmed window: `vessel` (vessel name), `berth` (berth code), `etb` and `window_start` / `window_end` (UTC, ISO 8601 with `Z`; the Backend converts), `waiting_minutes` (whole minutes from the confirmed window's start to the option start: the minutes AI-055's `WAITING_TIME` term counts), `tug_count` (tugs assigned). Not filled, because no source defines them for an option: `terminal` (the snapshot holds terminal ids, not names), `delta_minutes` (no definition), `constraint` · `value` · `limit` · `unit` (no option-level constraint). A template that uses one of these is refused (`TemplateError`, a `CONFIGURATION_ERROR`), never filled with a guess. (5) **`rationale_params`** holds exactly the selected template's placeholders. (6) **Template selection:** *Superseded 2026-12-09 by INT-Q4 (PortHub PR #97); the 2026-11-22 text was "passed in by the caller; the default selects none, so `rationale_template_id` and `rationale_params` stay NULL until INT-Q4 delivers the templates and their selection rule".* The PART2_SOLVE job passes `berth_template_selector` (`part2/rationale/selection.py`), which applies the domain-approved rule in this order: (1) `recommendations.source` = FIFO → `BERTH_FIFO`; (2) `recommendations.purpose` = DELAY_REPLAN → `BERTH_REPLAN`; (3) AI, rank 1, `waiting_minutes` = 0 → `BERTH_BEST_NO_WAIT`; (4) AI, rank 1, `waiting_minutes` > 0 → `BERTH_BEST_WAIT`; (5) AI, rank > 1, the option differs in resource/tug allocation → `BERTH_ALT_RESOURCES`; (6) AI, rank > 1, otherwise → `BERTH_ALT_WAIT`. `waiting_minutes` and `tug_count` are the values of item 4. A selected code without an active row stays a `CONFIGURATION_ERROR`. The templates are the six version 1 rows of `seed-spec.json` 1.1; English is canonical, the Arabic display text is in `rationale-templates-ar.json`. (7) **Catalogue:** active rows only, one per code; a second active version of a code is refused; a placeholder outside CT-18 §6, `{}` or an unpaired brace is a seed error. (8) **No template text** is written by the AI Team here; the test fixtures are marked `SYNTHETIC`. · Evidence: `part2/rationale/`; `tests/unit/part2/rationale/test_rationale.py`; `tests/integration/test_part2_job.py` (branch `feature/AI-057-int-q4-templates`) |
| Proposed change | 2026-12-09 · AI-057 · Reading of selection rule 5 ("the option differs in resource/tug allocation", PortHub PR #97): an AI option of rank > 1 differs when its `tug_count` differs from the `tug_count` of the rank 1 option of the same request; otherwise it is `BERTH_ALT_WAIT`. Implemented that way in `berth_template_selector` · Reason: the approved rule does not say what "differs" compares (number or identity of tugs, berth, pilot); `BERTH_ALT_RESOURCES` shows `{tug_count}`, so a different count is the difference its text can show · Evidence: `test_rule_5_an_alternative_with_another_tug_count_is_berth_alt_resources`; `test_rule_6_an_alternative_with_the_same_tug_count_is_berth_alt_wait` (other tugs, same count → `BERTH_ALT_WAIT`) · Impact: which of the two alternative texts staff see; no schema or contract change · Awaiting: QA domain reviewer Mahmoud Wageh to confirm (owner AI Team) |

**Follow-ups (open, not decided here):** a definition of `delta_minutes`; a terminal name in the Part 2 snapshot if templates need `{terminal}`; the `BERTH_FIFO` text names only a timeout while FIFO also follows a solver error (a version 2 row is the domain reviewer's call). *2026-12-09: template texts, the rationale language and the selection rule delivered by INT-Q4 (PortHub PR #97); the FIFO factor rule decided (R11 (a) Option 1).*

### AI-058 · Recommendation persistence: rows, checks, regenerate refusal and CT-10 v1.1 codes

| | |
| --- | --- |
| Source | AI-058 (backlog: outputs "One transaction per run writing all rows; solver_version; model versions used"; guidance "Status changes on berthing_request per OD-02 (not by the worker if the Backend owns them)"; criteria "All checks (chk_ro_values, chk_ro_p90, uq_ro_rank) satisfied in tests", "Previous version REPLACED only on success", "Run fully traceable") · DEC-02 (= OD-02; Closed, Backend Team) · CT-10 v1.1 (approved: `result_detail`, closed STRUCTURAL list) and its Proposed change (AI-051, INT-B1) · CT-15 (`w_part2` INSERT; `solver_runs` handler columns) · CT-18 §6 · DEC-32 rule 4 · `schema.sql` `recommendations` (`uq_rec_active`), `recommendation_options`, `recommendation_option_tugs`, `recommendation_rationale_factors`, `solver_run_model_versions` · AI-056 and AI-057 task decisions |
| Owner | AI Team |
| Status | Proposed |
| Affects | AI-059 (the PART2_SOLVE handler calls it) · AI-066 · Backend Team (reads the rows on C-06; INT-B11) |
| Decision | ______ |
| Proposed change | 2026-11-22 · AI-058 · (1) **Module** `part2/persist.py`: pure `plan_run` (rows checked before any write) and `write_run` (inserts through `WorkerRepository`, returns the `JobResult`); the runtime commits the rows with its guarded `solver_runs` update or rolls all back (AI-011, CT-08). Reads: `read_objective_term_ids`, `read_template_catalog` (AI-057's catalogue from the active rows), `read_current_versions`. (2) **Rows:** one `recommendations` row per request with options (`PENDING_REVIEW`; `source` and `purpose` from AI-056; `entry_window_proposal_id` = the request's CONFIRMED proposal from the AI-050 snapshot; `terminal_id` = the requested terminal); one `recommendation_options` row per option with `pilot_start` / `pilot_end` NULL (DEC-32 rule 4: no source gives job durations); tug rows with NULL intervals; AI-057's factor rows with ids resolved by code (a code without a seeded row is a `CONFIGURATION_ERROR`); one `solver_run_model_versions` row per model version used (none in Phase 1). `solver_runs` gets `status`, `objective_value`, `solve_time_ms`, `solver_version`, `result_detail` with `recommendation_id` filled. (3) **Checks before the write**, the schema's own: `chk_ro_values` (rank > 0, end > start, P50 > 0, `delay_risk` in [0, 1]), `chk_ro_p90` (P90 exactly for ML, ≥ P50), ranks 1..n with n ≤ 3 (`uq_ro_rank`, CT-10 `options_count`), column precision (`decimal(6,2)`, `decimal(4,3)`, `decimal(14,4)`, `varchar(40)`), FIFO options and only they without a score; a failure is a defect upstream and writes nothing. (4) **Regenerate refused (INT-B11):** a request with options and purpose INITIAL that already has a current INITIAL version (`active_key` not NULL) fails the run with `PRECONDITION_FAILED` before any write, naming INT-B11; a CONFIRMED version gets "only REPLAN may re-solve it". The previous version stays current. First recommendations and DELAY_REPLAN proposals are written. When INT-B11 is decided, only this check changes. (5) **CT-10 v1.1 codes:** B2's `PILOT_RANK_LIMIT` and `TUG_COUNT` (Proposed, INT-B1) are written as the approved `PILOT_UNAVAILABLE` and `TUG_UNAVAILABLE`, with B2's text kept in `detail`; any other code outside v1.1 is refused. This replaces the earlier note that AI-058's merge waits for INT-B1; once the Proposed change is approved, the two mappings are removed. (6) **Not written by the worker:** any other recommendation's status and the `berthing_requests` status (DEC-02). · Reason: the backlog names the tables but not the checks, the regenerate conflict (INT-B11) or how to stay inside CT-10 v1.1 · Evidence: `part2/persist.py`, `common/db/tables.py` (`OBJECTIVE_TERMS`, `RATIONALE_TEMPLATES`); `tests/unit/part2/test_persist.py`, `tests/integration/test_persist.py` (MySQL, `w_part2`) on branch `feature/AI-058-recommendation-persistence` · Impact: AI-059, Backend C-06 handling · Awaiting: AI Team (owner); INT-B11 (Backend Team, Leads Council) for item (4) |

**Follow-ups (open):** INT-B11 / R13 (regenerate write); INT-B1 (then drop the code mapping of item (5)); pilot and tug job intervals once a source gives job durations (DEC-32 G-14, INT-B4).

### AI-031 · BAPLIE content rules: codes, references, stowage bounds and the correction path

| | |
| --- | --- |
| Source | AI-031 (backlog: "Each rule has positive and negative tests"; "Correction validation path uses the same code (test proves it)"; "IMO mismatch is a blocking issue"; guidance "Package the rule set so the OD-03 decision can call it") · CT-12 v1.1 (ERROR and WARNING issue lists; quarantine and correction) · CT-24 and the AI-023 corpus oracles (`tests/edi_corpus/`) · DEC-03 (correction on `queue:edi` with `source = STAGED_PAYLOAD`) · `schema.sql` `chk_cme_*` checks |
| Owner | AI Team |
| Status | Proposed (items 1–9) · item (10) Approved 2026-11-22 (user, for the AI Team) |
| Affects | AI-032 (calls the rules, writes `staged_payload` and the issues) · AI-033 · CT-24 (QA Team: seven new codes incl. `MALFORMED_CALL_SIGN`, case 12 bounds; INT-Q1, INT-Q2) · Backend Team (quarantine screen shows the codes) |
| Decision | **Item (10), R12 — Approved 2026-11-22 by the user, for the AI Team (decision owner), in the session of that date.** A corrected `call_sign` that `vessels.call_sign` (`varchar(10)`) cannot store is an ERROR with the new code `MALFORMED_CALL_SIGN`: longer than 10 characters (counted like utf8mb4, one per code point), or not text (a JSON number, boolean, list or object; reported with its raw text, never dropped). File-level finding; `segment_ref` is NULL on the correction path, the only path that can fire it (the parser reads the IMO and name from TDT only and never a call sign). It quarantines the file even when the vessel already has a call sign and no fill would happen: the value is invalid wherever it is used. No call-sign format is checked (no source gives one); surrounding spaces are not trimmed, by decision: the value is checked as typed, and this changes only with an approved requirement. No existing code fits (`IMO_MISMATCH` = identity, `VESSEL_NAME_MISMATCH` = name, each `MALFORMED_<FIELD>` names another field). Before this, the fill failed with MySQL error 1406 and the correction run failed. Evidence: `edi/rules/checks.py`, `edi/rules/staged.py`, `edi/records.py`; `test_call_sign_must_fit_its_column`, `test_file_path_never_carries_a_call_sign`, `test_corrected_call_sign_boundary`, `test_corrected_call_sign_that_is_not_text_is_malformed`, `test_oversized_call_sign_is_quarantined_not_filled`, `tests/integration/test_edi_call_sign.py`; branch `feature/AI-031-call-sign-length`, **implemented and merged: PR #61, merge `c116038`, 2026-11-22**. A lone UTF-16 surrogate (raised by the independent review) cannot reach the fill: reproduced against MySQL 8.4 on 2026-11-22, the JSON column rejects the escaped form (`\ud800`) with error 3140 "The surrogate pair in string is invalid", and a client cannot even encode the raw form (`surrogates not allowed`). The worker reads the corrected value only from that column, so no fix is needed. Valid text counts the same in Python `len` and MySQL `CHAR_LENGTH` (one emoji = 1; a letter plus a combining mark = 2). **Not yet done:** the QA Team's CT-24 listing of the code (INT-Q2). Items (1)–(9) remain Proposed (row below). |
| Proposed change | 2026-11-21 · AI-031 · (1) **Package:** `edi.rules` (`validate`, `outcome`, `Reference`, `Finding`, `validate_staged_payload`, `read_staged_payload`), pure, with the reference data passed in by the caller. (2) **Codes with a corpus case** are used exactly as the oracles give them (code, severity, `segment_ref`, message): `IMO_MISMATCH`, `DUPLICATE_CONTAINER_NUMBER`, `UNKNOWN_SIZE_TYPE`, `UNKNOWN_IMDG_CLASS`, `MALFORMED_WEIGHT`, `MALFORMED_UNLOCODE`, `TEMPERATURE_OUT_OF_RANGE`, `REEFER_MISSING_TEMPERATURE`, `INVALID_STOWAGE_COORDINATE`, `MISSING_MANDATORY_SEGMENT`, `CHECK_DIGIT_MISMATCH`, `MISSING_FULL_EMPTY` (the last already Proposed for CT-24 by AI-023). (3) **New codes** for CT-12 rules no case covers: ERROR `MALFORMED_CONTAINER_NUMBER` (missing, or not four letters and seven digits after uppercasing and removing spaces; `containers.container_number` is `char(11)`), ERROR `MALFORMED_TEMPERATURE` (not a number), ERROR `MALFORMED_OOG` (overhang not a positive number, `chk_cme_oog`), WARNING `MISSING_PORT_OF_DISCHARGE`, WARNING `VESSEL_NAME_MISMATCH` (compared after collapsing spaces and case-folding), WARNING `SIZE_TYPE_CHANGED`. (4) **No IMO read from the file** (no `TDT+20`, an invalid check digit, or a call sign in C222) is no `IMO_MISMATCH`: the IMO is compared only when one is read (CT-12 v1.2, DEC-64; edited 2026-12-06 by SETUP-dec64-c222-alignment, user's instruction); a request vessel with no IMO is a caller error, not an issue. (5) **Duplicates:** one ERROR per repeated number, at its second line. (6) **An unrecognised full/empty code** is `MISSING_FULL_EMPTY` (written NULL), with the code in the message. (7) **Stowage:** only the schema bounds are enforced (`chk_cme_stowage`: bay > 0, row ≥ 0, tier > 0) plus a position that is not seven digits; upper bounds are not defined anywhere, so corpus case 12 (bay 999, row 99, tier 99) is skipped, not guessed. (8) **Correction path:** a corrected payload is read into the parser's records and checked by the same `validate`; a value of the wrong JSON type is kept as unconverted text so the same malformed-value rules apply; with no segment texts in the payload, issues point at the line's `segment_ref`. (9) **Storable range** (added 2026-11-22, branch `feature/AI-031-storable-range-checks`): a weight, overhang or stowage value above 2,147,483,647, the maximum of the signed `int` columns of `container_manifest_entries`, is an ERROR under the rule's existing code (`MALFORMED_WEIGHT`, `MALFORMED_OOG`, `INVALID_STOWAGE_COORDINATE`). Before this, such a value passed the rules and the AI-032 write failed with MySQL error 1264, so the file was retried and failed instead of reaching staff correction. This is the column's storage limit, not an operational bound; case 12 stays skipped. · Reason: CT-12 names the rules but not their codes, references or the correction mechanics, and the corpus covers only twelve of them · Evidence: `edi/rules/checks.py`, `edi/rules/staged.py`; `tests/unit/edi/test_rules.py` (70 tests, 1 skipped) on branch `feature/AI-031-baplie-validation-rules`; item (9): `test_every_int_field_boundary`, `test_oversized_weight_from_a_file_is_quarantined`, `test_oversized_corrected_values_are_quarantined` and `tests/integration/test_edi_storable_values.py` on branch `feature/AI-031-storable-range-checks` · Impact: AI-032, CT-24 (QA Team), Backend quarantine screen · Awaiting: AI Team (owner); the new codes also need the QA Team (CT-24 owner) |

**Follow-ups (they don't change the rules above):**

- **Case 12 oracle:** its message says "99/99/99" while the position `9999999` reads as bay 999, row 99, tier 99. The QA Team (CT-24) or the Leads Council to give the upper bounds of bay, row and tier, or to drop the case.
- **CT-24:** the six new codes of item (3) need a CT-24 Proposed change by the QA Team, like AI-023's three codes (`docs/followups/contracts-followup.md` item 3).
- `baplie_parse_issues` has no `code` column: codes reach staff only through `staged_payload`. Whether the table gets one is the Backend Team's call (CT-17).
- **Call sign from the file (2026-12-06, SETUP-dec64-c222-alignment):** since CT-12 v1.2 the parser reads a call sign from `TDT+20` C222 when it holds no IMO number, so item (10)'s "the parser … never a call sign" no longer holds. R12 still fires on staff corrections only: a call sign read from the file is always 2 to 10 letters or digits and never `MALFORMED_CALL_SIGN`. Item (10) is not reopened.

### AI-032 · BAPLIE commit: what the worker writes, and what stays with the Backend

| | |
| --- | --- |
| Source | AI-032 (backlog: "One transaction: vessel find-or-create (fill empty only), earlier ACTIVE → REPLACED, containers, manifest entries, ACTIVE/PARSED; QUARANTINED with staged_payload; FAILED"; criteria: fault injection proves no partial commit, vessel fields already set unchanged, previous ACTIVE file REPLACED in the same transaction) · CT-12 v1.1 (run flow steps 3 and 5, outcomes, `staged_payload`, `result_detail`) · CT-15 / DEC-08 grants (`w_edi`: INSERT issues, containers, manifest entries; UPDATE `baplie_files.parse_status`, `staged_payload`; `vessels.call_sign`, `flag_state`) · AI-031 task decision |
| Owner | AI Team |
| Status | Closed 2026-12-06 (Approved by the AI Team (Rashwan), 2026-12-06, decision owner) |
| Affects | AI-033 · AI-066 · AI-080 · Backend Team (CT-12 step 5) |
| Decision | **Approved by the AI Team (Rashwan), 2026-12-06** (user's message of that date, quoted in `docs/tasks/status/AI-032.md`), as proposed on 2026-11-21, text kept: (1) **Contract over backlog:** the worker never writes `baplie_files.status` and never creates vessels. The backlog's "earlier ACTIVE → REPLACED" and "ACTIVE" are the Backend's on `PARSED` (CT-12 step 5, DEC-08), so acceptance criterion 3 is met by the Backend, not here (DECISION_RECOMMENDATIONS R6). (2) **Modules:** `edi/commit.py` (pure write plan: outcome, issue rows, `staged_payload`, container and manifest rows, vessel fills, `result_detail`) and `edi/job.py` (the `queue:edi` handler and its `WorkerDefinition`; files read only from inside `AI_BAPLIE_VOLUME`, at most 10 MB). (3) **One transaction:** the handler only reads and calls `WorkerRepository`; the AI-011 runtime commits with the guarded run update or rolls everything back. (4) **Outcomes:** `REJECTED` → the parser's one issue, `parse_status = FAILED`; `QUARANTINED` → issues and `staged_payload`, no data rows; `PARSED` → new containers only (DEC-08), one manifest entry per line, WARNING issues, `call_sign` filled only when NULL (`flag_state` is not in the parsed records), `parse_status = PARSED`. (5) **Issue rows:** the table has no code column, so `message` = `<CODE>: <text>` (≤ 500), `segment_ref` cut to 60. (6) **`staged_payload`:** CT-12 format 1.0 exactly; file-level issues stay in `baplie_parse_issues` (the CT-12 vessel object has no issues list); temperatures are JSON numbers. (7) **`result_detail`:** `container_count`, `discharged_here_count` (`port_of_discharge` = `port_profiles.port_code`), `issue_counts`, `vessel_fields_filled`, `failure_reason` null. (8) **Preconditions:** missing or WITHDRAWN file, a vessel without IMO, or a STAGED_PAYLOAD run on a file that is not QUARANTINED → `PRECONDITION_FAILED`; file missing on the volume → `DATA_UNAVAILABLE`; no size types → `CONFIGURATION_ERROR`. **Scope exception (approved with it):** acceptance criterion 3 ("Previous ACTIVE file becomes REPLACED in the same transaction") is the Backend's deliverable under CT-12 step 5; AI-032 is DONE when criteria 1 and 2 pass (DECISION_RECOMMENDATIONS R6, APPROVED). Evidence: `edi/commit.py`, `edi/job.py`; `tests/unit/edi/test_commit.py`, `tests/integration/test_edi_job.py` (PR #51, re-run 2026-12-06 with MySQL 8.4 and Redis 7.4). |

**Follow-ups (do not reopen the decision):**
- **INT-B10 (Backend Team):** the CT-12 step-5 handler and its test (new file `ACTIVE`, previous ACTIVE `REPLACED`, one transaction). Not on Backend `develop` `141b471` (checked 2026-12-06).
- **Backlog wording:** AI-032 criterion 3 and the expected output's "earlier ACTIVE → REPLACED … ACTIVE" should name the Backend (CT-12 step 5) at the backlog's next revision; the backlog is read-only here.
- **OD-02:** who writes the audit entry for parse results stays open; the worker writes none.

### AI-092 · Observability: job log context, metrics as log lines and redaction

| | |
| --- | --- |
| Source | AI-092 (backlog: "JSON logs with run id; job duration, queue wait, outcome counters"; guidance "Redact commercially sensitive manifest data from logs"; criteria "Every job log line has run id", "Metrics exported for duration and outcomes", "Redaction test"; open question "Log aggregation tool not documented") · AI-011 JSON logs (`common/runtime/logs.py`) · UML 2.10 / 2.12 (provider failure alerts in the application log) · §42 isolation (`staged_payload` commercially sensitive) |
| Owner | AI Team |
| Status | Proposed |
| Affects | AI-090 · AI-091 · AI-095 · every worker |
| Decision | ______ |
| Proposed change | 2026-11-21 · AI-092 · (1) **Job context:** while a message is handled, its ids (`queue`, `job_type`, `job_id`, `run_id`, `contract_version`) are attached to every log line, including lines logged deep inside a handler; explicit fields win. (2) **Metrics are log lines:** with no aggregation tool documented, each handled message gives one `job_metrics` JSON line (`status`, `outcome`, `error_category`, `duration_ms`, `queue_wait_ms`), and `common.observability.METRICS` keeps in-process counters and duration sums (`snapshot()`); nothing is sent to any external service. `status = NOT_SENT` marks a message with no completion (not claimed, lost to the Backend, crashed). (3) **Queue wait** = handling start − envelope `enqueued_at`, in ms; a negative value (clock skew) is kept, not clamped; no offset → `null`. (4) **Redaction** in the JSON formatter: values under manifest keys (`staged_payload`, `lines`, `container_number`, `iso_size_type`, `weight_kg`, `imdg_class`, `reefer_set_temperature`, `oog`, `stowage`, `port_of_load`, `port_of_discharge`, `placements`, `manifest`, `container_numbers`) are replaced at any depth, and ISO 6346 container numbers in any string are masked. (5) A metrics failure is logged and never stops the worker. · Reason: the backlog leaves the export path open and does not list the sensitive fields · Evidence: `common/observability.py`, `common/runtime/logs.py`, `common/runtime/worker.py` (`process_message`, `_observe`, `_send`); `tests/unit/common/test_observability.py` (16 tests) on branch `feature/AI-092-observability-logs-metrics` · Impact: operations (AI-090, AI-095 document how to read the lines) · Awaiting: AI Team (owner) |

**Follow-ups:** when the port server's log or metrics tool is chosen (AI-090), an exporter can read `METRICS.snapshot()` or the `job_metrics` lines; no code depends on a tool today.
### AI-025 · Data-quality checks: freshness boundary, coverage and trusted rows

| | |
| --- | --- |
| Source | AI-025 (backlog: "Reusable checks: ranges, completeness, freshness, coverage, datum equality, trusted-row filter"; "Return structured reasons usable in outcomes and logs"; criteria "Each check has positive and negative tests", "Freshness boundary (exactly 48 h) tested") · UML 2.10 ("usable only if measured within 48 h and covering the horizon") · Architecture §7.2 freshness rule, I-13 (trusted data only) · CT-18 `part1_stored_data_max_age_hours` (48, 1 to 168) · DEC-30 TR-12 · `schema.sql` `chk_efp_direction`, `chk_efp_values`, `actual_status_updates.clock_skew_suspect` · AI-014 `common/datum.py` · AI-044 task decision (gap tolerance stays with AI-048, DEC-24) |
| Owner | AI Team |
| Status | Proposed |
| Affects | AI-041 · AI-048 · AI-071 · AI-074 · AI-100 |
| Decision | ______ |
| Proposed change | 2026-11-21 · AI-025 · (1) **Module** `common/quality.py`; every check returns a `QualityResult` of `QualityIssue(code, field, detail)` and never raises on bad data (only on a caller error such as a naive datetime). (2) **Freshness:** usable when `now − measured_at ≤ max_age`, so exactly 48 h is usable and one microsecond more is `STALE`; a measurement after `now` is `FUTURE_TIMESTAMP`, not usable. (3) **Coverage of `[start, end]`:** a point at or before `start` and one at or after `end`; consecutive points inside the horizon are checked for a gap only when the caller passes `max_gap` (the tolerance is AI-048's, DEC-24 Open; no default is assumed). (4) **Ranges** follow the schema checks of `environment_forecast_points` (directions in [0, 360), other measures ≥ 0); a missing value is a completeness issue, not a range issue. (5) **Datum equality** wraps `common.datum.check_datum_consistency` (no second implementation). (6) **Trusted rows:** kept only when `clock_skew_suspect` is 0; 1, NULL or a missing flag is excluded (trust is never assumed). · Reason: the sources state the 48 h rule and I-13 but not the boundary, a future timestamp, the coverage test or a NULL flag · Evidence: `common/quality.py`; `tests/unit/common/test_quality.py` (21 tests) on branch `feature/AI-025-data-quality-checks` · Impact: Part 1 data checks (AI-041, AI-048), Part 3 trusted-data selection (AI-074) · Awaiting: AI Team (owner) |

### AI-074 · Trusted-data selection: one read path for field events

| | |
| --- | --- |
| Source | AI-074 (backlog: "Only trusted events feed evaluation and training"; guidance "Human review never makes a record trusted"; criterion "Suspect rows excluded in every Part 3 query (test)") · Architecture I-13 · UML rule 8 ("a record is trusted when `clock_skew_suspect` = 0") · `schema.sql` `actual_status_updates` · AI-025 task decision (trusted-row rule) |
| Owner | AI Team |
| Status | Proposed |
| Affects | AI-071 · AI-072 · AI-100 · AI-104 · AI-105 |
| Decision | ______ |
| Proposed change | 2026-11-21 · AI-074 · (1) **Module** `part3/trusted.py`: `trusted_select(...)` always adds `clock_skew_suspect = 0`; `trusted_status_updates(connection, reported_from, reported_to, plan_component_ids=None)` reads trusted events in a half-open period, ordered by `reported_at`, then id; `filter_trusted(rows)` applies AI-025's rule to in-memory datasets. (2) **No way to include suspect rows:** no parameter, flag or override exists; a human review never makes a row trusted. (3) **Every Part 3 query:** a unit test fails if any Part 3 module other than `part3/trusted.py` names `actual_status_updates`, so new Part 3 code must use the trusted read. (4) `part3` joins the mypy and coverage scopes (`pyproject.toml`) now that it has code; `ACTUAL_STATUS_UPDATES` is added to `common/db/tables.py`. · Reason: the backlog asks for exclusion in every Part 3 query before those queries exist · Evidence: `part3/trusted.py`; `tests/unit/part3/test_trusted.py` (8 tests), `tests/integration/test_trusted.py` (MySQL, CI) on branch `feature/AI-074-trusted-data-selection` · Impact: Part 3 tasks · Awaiting: AI Team (owner) |
### AI-070 · Model registry: champion read, artefact hash and what waits for grants

| | |
| --- | --- |
| Source | AI-070 (backlog: "Load champion by model key; register versions; artefacts on local volume with hash"; guidance "artifact_path on local volume only; never upload anywhere"; criteria "One-champion rule enforced (test)", "Champion loading falls back to Phase 1 path when none exists", "Artefact hash verified on load") · `schema.sql` `ml_models`, `ml_model_versions` (`champion_key` UNIQUE, `chk_mlv_champion_deployed`) · D8 · DEC-08 and CT-15 (no worker writes `ml_model_versions` until retraining is built) · DEC-59 |
| Owner | AI Team |
| Status | Proposed |
| Affects | AI-071 · AI-072 · AI-094 · AI-101 to AI-104 · AI-058 (`solver_run_model_versions`) |
| Decision | ______ |
| Proposed change | 2026-11-21 · AI-070 · (1) **Module** `common/registry.py`: `read_champion(connection, model_key)`, `load_champion(connection, model_key, store)`, `ArtifactStore`. (2) **Fallback:** no CHAMPION row → `None`, and the caller runs its Phase 1 path (formula, rule or NULL). (3) **Hash:** the schema has no hash column, so each artefact has a SHA-256 sidecar `<artefact>.sha256` written with it; `load` refuses a missing file, a missing sidecar or a mismatch. A champion with a damaged artefact raises `ArtifactError`: it is never used and never silently replaced by Phase 1. (4) **Paths:** `artifact_path` is relative to the store root (`<model_key>/v<version_no>/model.bin`); absolute paths, drives, URLs and `..` are refused, and an artefact is never overwritten. (5) **One champion:** held by the schema (`champion_key` UNIQUE), tested against MySQL; `read_champion` also refuses two CHAMPION rows. (6) **Not built:** registering versions and promoting a champion write `ml_model_versions`, which no worker may do until retraining is built (DEC-08); they come with AI-104 and the grant change through CT-17. · Reason: the backlog asks for a hash but the schema has nowhere to store it, and the write side has no grant · Evidence: `common/registry.py`, `common/db/tables.py` (`ML_MODELS`, `ML_MODEL_VERSIONS`); `tests/unit/common/test_registry.py` (16 tests), `tests/integration/test_registry.py` (2 tests, MySQL, CI) on branch `feature/AI-070-model-registry-integration` · Impact: Part 3 and Phase 2 model use · Awaiting: AI Team (owner) |
| Proposed change | 2026-12-09 · AI-070 (branch `feature/AI-070-registry-completion`) · replaces items (3) and (6) above; the other items stand. (3a) **Fallback on a damaged champion:** model users call `resolve_champion(connection, model_key, store)`, which returns the champion with its verified artefact, or `NoChampion(model_key, reason, version_id)` with `reason` one of `NO_CHAMPION`, `MULTIPLE_CHAMPIONS`, `UNSAFE_PATH`, `ARTIFACT_MISSING`, `ARTIFACT_UNREADABLE`, `HASH_MISSING`, `HASH_MISMATCH` (a sidecar that is not ASCII counts as a mismatch). It logs `model_champion_fallback` (INFO for `NO_CHAMPION`, the normal MVP state per CT-18; ERROR otherwise) and never raises for these cases, so the caller takes its Phase 1 / CT-10 path and a damaged model is neither used nor crashes the worker. A database error still propagates (DEC-04 retry). `load_champion` stays as the strict form (raises `ArtifactError`). This reverses the 2026-11-21 wording "never silently replaced by Phase 1": the replacement is now logged, not silent. (3b) **Retried save:** `ArtifactStore.save` accepts a file that already holds exactly the same bytes and hash (a register whose commit failed), without rewriting it; different bytes are still refused. (6a) **Register and promote built, not usable in production:** `register_version` locks the `ml_models` row, takes the next `version_no`, inserts a CHALLENGER row, then writes the artefact and its sidecar under the store root; `promote` checks the version is a CHALLENGER of that model, sets the previous CHAMPION to ARCHIVED with `retired_at`, then the version to CHAMPION with `deployed_at`, in the caller's transaction. MySQL refuses both for `w_part3` today (error 1142, tested): they wait for the DEC-08 retraining grants (INT-B6; CT-17 Proposed change of 2026-12-09). (6b) **Who promotes (needs a decision):** DEC-08's rule is "workers insert new rows; the Backend retires old ones", and promotion retires the previous CHAMPION. Whether `w_part3` gets that UPDATE or the Backend runs promotion (for example after human approval, AI-104) is for the DEC-08 owner (Backend Team) with the AI Team; the code works for either. (7) **Phase 1 methods** (rules and formulas, no artefact) get no version rows; Part 2 keeps `model_version_ids=()`. · Reason: the owner asked for a logged fallback, never a worker crash, on a missing or bad champion; the backlog's expected output "register versions" was not built · Evidence: owner's message of 2026-12-09 (Rashwan, AI Team): "This message is my plan approval for AI-070 (the plan is the scope below; write it into the status record as the approved plan) and my APPLY CHANGES once your own review, tests and checks pass." and scope item 1: "no CHAMPION, missing file or bad hash → a clear 'no champion' result so the caller uses its Phase 1 / CT-10 fallback, logged, never a worker crash"; `common/registry.py`; `tests/unit/common/test_registry.py` (31), `tests/integration/test_registry.py` (8, MySQL) · Impact: AI-071, AI-072, AI-094, AI-101 to AI-105 (callers use `resolve_champion`), Backend Team (grants, who promotes) · Awaiting: AI Team (owner); item (6b) also the Backend Team (DEC-08 owner) |

**Follow-ups:** OD-17 (whether Phase 1 methods get version rows, cited by the backlog) is not decided in this repository; the read path does not need it. Mismatch noted 2026-12-09: in this file OD-17 is the source of DEC-31 (Part 3 scheduling host), not a version-row question; the backlog's citation needs checking by its owner. No model user calls the registry yet: B3 (M2), A7 (M3), B4 (M4) and C4 run Phase 1 only, and the ML paths that would call `resolve_champion` come with AI-101 to AI-103 and AI-105. A hash column on `ml_model_versions` would replace the sidecar; that is the Backend Team's schema (CT-17).

### AI-071 · C1 evaluation: metric rows, scope, missing data, and what waits for definitions

| | |
| --- | --- |
| Source | AI-071 (backlog: outputs "`evaluation_metric` rows: MAE, OVERRIDE_RATE, WAIT_TIME, WINDOW_ACCURACY"; guidance "System-level metrics without model version; MAE requires one"; criteria "Hand-computed metric expectations reproduced", "Untrusted rows excluded (test)"; open question "Window-accuracy definition (OD-16)") · Architecture §9.1 (C1) · `schema.sql` `evaluation_metrics` (`chk_em_scope`, `chk_em_period`, `decimal(14,5)`) · CT-15 (`w_part3` INSERT) · DEC-30 TR-11 (DEFERRED) · AI-072 task decision (`rolling_mae`) · AI-074 task decision (the only read of field events) |
| Owner | AI Team |
| Status | Proposed |
| Affects | AI-073 (schedules the run, DEC-31) · AI-094 · Backend Team (dashboards read the rows) |
| Decision | ______ |
| Proposed change | 2026-11-22 · AI-071 · (1) **Module** `part3/evaluation.py`: `EvaluationMetric` (one row), `mae_metric`, `write_metrics`; pure apart from the insert, which the caller commits. (2) **Scope** follows `chk_em_scope` exactly and is checked before the database: `MAE` needs `model_version_id`; `OVERRIDE_RATE` and `WAIT_TIME` must have none; `WINDOW_ACCURACY` may have either. `period_end > period_start`; datetimes timezone-aware UTC. (3) **Value:** finite, at most 5 decimals and below 10⁹ in absolute value (`decimal(14,5)`); the code never rounds a value it is given, it refuses it. (4) **MAE** = mean absolute error over the (actual, predicted) pairs the caller passes, computed by AI-072's `rolling_mae` (rounded half-up to 5 decimals), in the model's own unit. (5) **Missing data:** no pairs → no row, never a zero. (6) **Not built, because no source defines them:** the computation of `OVERRIDE_RATE` and `WAIT_TIME` (R9) and `WINDOW_ACCURACY` (DEC-30 TR-11, OD-16), and the selection of the MAE pairs (which trusted field events give the actual service time). Rows for them can be stored once a definition is approved; the scope rules already hold. · Reason: the backlog names the metrics but defines only their scope; every formula except MAE is missing · Evidence: `part3/evaluation.py`; `tests/unit/part3/test_evaluation.py`, `tests/integration/test_evaluation.py` (MySQL) on branch `feature/AI-071-evaluation-metric-rows` · Impact: Part 3 · Awaiting: AI Team (owner); definitions per R9 and DEC-30 TR-11 |
| Proposed change | 2026-12-28 · AI-071 · adds to item (6) above: the R9 definition of `OVERRIDE_RATE` is built as a **proposal, not approved by the AI Team**. (7) **Denominator:** `operational_plans` with `confirmed_at` in [start, end) whose recommendation has `source = AI`. **Numerator:** those whose berthing request has at least one `recommendation_overrides` row, on any option of any of its versions, with `overridden_at <= confirmed_at`. The value is rounded half-up to 5 decimals; no such plan → no row; `dataset_type = PRODUCTION`, no model version. FIFO plans, rejections and regenerations are not counted. (8) **Cases R9 leaves open, read literally:** (E1) a plan later cancelled or completed still counts; (E2) when a request is cancelled and re-planned, both plans count, and an override before the first also marks the second; (E3) several overrides on one request count once; (E4) an override in the same second as the confirmation counts. (9) **Not used yet:** no caller or schedule writes the row (AI-073). · Reason: gives the AI Team a tested proposal to approve, change or reject · Evidence: `part3/evaluation.py` (`override_counts`, `override_rate_metric`); `tests/unit/part3/test_evaluation.py`, `tests/integration/test_evaluation.py` on branch `feature/AI-071-override-rate` · Impact: Part 3; AI-104 (TR-06 compares override rates) · Not stated by any source read: the `source` the Backend writes on a `MODIFIED_BY_STAFF` version, and whether a confirmed delay re-plan changes the plan's `recommendation_id` or `confirmed_at` · Awaiting: AI Team (owner) |

**Follow-ups (open):** the R9 definitions (proposals in `docs/tasks/DECISION_RECOMMENDATIONS.md`, not decided); TR-11 window accuracy; a model version to attach MAE to (OD-17, AI-070 registration).

### AI-072 · C2 drift monitor: PSI binning, rolling MAE and thresholds

| | |
| --- | --- |
| Source | AI-072 (backlog: "PSI per feature, rolling MAE; alert signal for Backend notification"; guidance "Threshold from the register; alert delivered by the Backend"; criteria: PSI and MAE computations tested, above-threshold case produces alert signal, healthy case stored with `is_drifted` false; open question "Needs model version rows (OD-17)") · Architecture §9 (C2) · UML 3.4 · DEC-30 TR-01 / TR-02 (DEFERRED) · CT-18 keys `drift_psi_threshold`, `drift_mae_threshold` · `schema.sql` `drift_measurements` (`is_drifted` = `metric_value > threshold`, `chk_dm_feature`) · CT-15 (`w_part3` INSERT; Backend writes `notified_at`) |
| Owner | AI Team |
| Status | Proposed |
| Affects | AI-073 (schedules the run) · AI-106 · Backend Team (`DRIFT_ALERT` notification) |
| Decision | ______ |
| Proposed change | 2026-11-21 · AI-072 · (1) **Module** `part3/drift.py`: `psi`, `rolling_mae`, `measure`, `write_measurements`, `alerts`, `Thresholds.from_port_settings`. (2) **PSI:** bin edges are the reference deciles; repeated edges merge; PSI = Σ (a − e) · ln(a / e) with an empty bin's share raised to 10⁻⁴; values rounded half-up to 5 decimals (`decimal(14,5)`). (3) **Rolling MAE** is over the pairs the caller passes; the window length is the caller's (not set by any document). (4) **Drifted** = `metric_value > threshold`, the schema's own expression; the alert signal is the stored row, which the Backend turns into `DRIFT_ALERT` (CT-17 §7). (5) **Thresholds** come only from the CT-18 keys; while DEC-30 TR-01 / TR-02 are DEFERRED, reading them raises `ConfigurationError`, so no drift run stores a guessed threshold. (6) **Blocked in production** until a model version exists to watch (`drift_measurements.model_version_id` NOT NULL; no M2/M3/M4 version rows yet, OD-17) and the thresholds are seeded. · Reason: the backlog fixes the metrics but not the binning, the empty-bin rule or the window · Evidence: `part3/drift.py`; `tests/unit/part3/test_drift.py` (15 tests), `tests/integration/test_drift.py` (MySQL, CI) on branch `feature/AI-072-drift-monitor` · Impact: Part 3 · Awaiting: AI Team (owner); threshold values from DEC-30 |
### AI-065 · B8 yard placement: constraint-to-table mapping, inputs and reason codes

| | |
| --- | --- |
| Source | AI-065 (backlog acceptance criteria: "OD-15 recorded"; "Constraint list mapped to tables"; guidance "No LIFO rule assumed (AD-14)") · DEC-29 (Closed 2026-11-07, rules 1–11 and open items) · DEC-16 (as edited by DEC-29) · CT-11 Approved v1.1 and Proposed v1.2 (PortHub) · DEC-08 (`w_yard` INSERT on `yard_placement_items`) · PortHub `contracts/db/schema.sql` tables `storage_facilities`, `yard_zones`, `yard_zone_types`, `yard_blocks`, `yard_slots`, `reefer_zone_details`, `dg_zone_allowed_classes`, `oog_zone_details`, `containers`, `container_size_types`, `container_manifest_entries`, `baplie_files`, `berthing_requests`, `operational_plans`, `recommendation_options`, `terminal_recommendations`, `yard_placement_items`, `yard_runs`, `rationale_templates`, `port_profiles`, `port_settings` |
| Owner | AI Team |
| Status | Approved 2026-11-22 (the user, for the AI Team, decision owner) |
| Affects | AI-066 · AI-067 · AI-068 · AI-009 · CT-11 (names marked "to confirm with the AI Team") · CT-18 (two yard keys) · Backend Team (G-01, G-02, G-04, G-05 data gaps, for information) |
| Decision | **Approved 2026-11-22 by the user, for the AI Team (decision owner), in the session of that date** ("I officially approve the Yard Placement Mapping you recommended for AI-065"). As recommended (R7): (1) criterion 1 is met by DEC-29 (source OD-15, Closed 2026-11-07); nothing in DEC-29 is reopened or reworded. (2) The constraint-to-table mapping below (inputs I1–I13, hard constraints H1–H11, objective, confidence, writes) is the B8 specification AI-066 implements. (3) The AI Team confirms the CT-11 v1.2 names marked "to confirm with the AI Team": `no_rehandle_count`; reason codes `NO_SLOT_OF_LENGTH`, `STACK_HEIGHT_REACHED`; `departure_source` values `ONWARD_PLAN` · `ONWARD_REQUEST_ETA` · `IMPORT_DWELL` · `UNKNOWN` (`ONWARD_BAPLIE_ETA` dropped: change approved 2026-12-06 by the user, for the AI Team, in the SETUP-dec64-c222-alignment session; DEC-64 narrows DEC-29 G-01 since no BAPLIE version carries an onward ETA; CT-11 v1.3 removes the value, Approved in PortHub #89/#90). This is the AI Team's side only: CT-11 stays Proposed v1.2 until its owner, the Backend Team, approves it (INT-B2) (since then CT-11 v1.2 and v1.3 are Approved in PortHub; v1.3 on PortHub #89/#90, 2026-12-06). (4) Engineering rulings P1–P8 below, each reversible. **Not approved by this decision:** any Backend-owned field, table or contract (CT-11, CT-12, CT-17, the DEC-29 data gaps G-01, G-02, G-04, G-06) and any value of the two P7 keys (from Terminal operations and DEC-30). Evidence: DEC-29 entry; CT-11 v1.2 text in PortHub; PortHub `schema.sql` DDL of the tables listed in Source; merged as PR #48 (merge `7fc6954`, 2026-11-22) |

**Inputs (what the solver reads, per yard run):**

| # | Input | DEC-29 / CT-11 | Tables and columns | Data today |
| --- | --- | --- | --- | --- |
| I1 | Containers in scope | CT-11 "Containers in scope" | `container_manifest_entries` of the request's `baplie_files` with `status = 'ACTIVE'` and `parse_status = 'PARSED'`, where `port_of_discharge = port_profiles.port_code` | Available |
| I2 | Length and TEU | rule 4 (one length per stack), CT-11 capacity | `container_manifest_entries.container_id` → `containers.size_type_id` → `container_size_types.length_ft`, `teu_factor` | Available |
| I3 | Reefer | rule 4 | `container_size_types.is_reefer` (generated from `type_group = 'REEFER'`) | Available |
| I4 | DG class | rule 4 | `container_manifest_entries.imdg_class` (FK `imdg_classes.code`; NULL = not dangerous) | Available |
| I5 | OOG size and weight | rule 4 | `container_manifest_entries.oog_over_front_cm`, `oog_over_back_cm`, `oog_over_right_cm`, `oog_over_left_cm`, `oog_over_height_cm`, `weight_kg`; standard size from `container_size_types` (`length_ft`, `is_high_cube`) | Overhangs and weight available; standard width and height are not columns (P6) |
| I6 | Departure time, rule 2 (a) onward vessel | rule 2 (a), open item 1 | No onward-vessel column exists (G-01: nullable columns on `container_manifest_entries`, CT-12 optional fields). When it exists: onward request's CONFIRMED `operational_plans` → `recommendation_options.planned_start` of `recommendation_option_id` (`ONWARD_PLAN`), else the onward vessel's own berthing request, found by vessel + carrier voyage, `berthing_requests.requested_eta` (`ONWARD_REQUEST_ETA`). No BAPLIE onward ETA (DEC-64; approved 2026-12-06) | **Gap G-01 (Backend).** Rule 2 (a) never applies until then |
| I7 | Departure time, rule 2 (b) import | rule 2 (b), open item 5 | Discharging request's CONFIRMED `operational_plans` → `recommendation_options.planned_start` + `port_settings` import dwell key (P7) | **Gap G-05 (AI Team key, value from Terminal operations).** Until seeded, every container falls to rule 2 (c) |
| I8 | Departure time, rule 2 (c) | rule 2 (c) | — (`UNKNOWN`, `departure_at` null) | — |
| I9 | Yard structure of the terminal | rule 4, CT-11 precondition 8 | `storage_facilities` (`terminal_id` = `terminal_recommendations.terminal_id`, `detail_kind = 'CONTAINER_YARD'`) → `yard_zones` (`container_yard_id`, `zone_detail`) → `yard_blocks` (`yard_zone_id`) → `yard_slots` (`yard_block_id`, `bay`, `row_no`, `tier`, `status`, `container_id`) | Available; demo yard from G-03 (Backend) |
| I10 | Stack height limit | rule 4 ("no tier above the highest tier row of that stack") | MAX(`yard_slots.tier`) per (`yard_block_id`, `bay`, `row_no`) | Derived |
| I11 | Current occupancy | rules 5 (c), 11 | `yard_slots.container_id IS NOT NULL` = taken; `status = 'BLOCKED'` = unusable (holds existing stock, rule 11). Departure of a recorded container: its `container_manifest_entries` row on the ACTIVE `baplie_files` of its discharging request, then rule 2 | `container_id` available; recording from the tablet is G-02 (Backend + Mobile, Sprint 6) |
| I12 | Slots held by other recommendations | rule 5 (a) | `yard_placement_items.yard_slot_id` of `terminal_recommendations` with the same `terminal_id`, `rec_type = 'YARD_PLACEMENT'`, `lifecycle_status IN ('YARD_REC_GENERATED','YARD_REC_ACCEPTED','EXPORTED_TO_TOS')`, other than the run's own row. Released when the item's container is recorded in that slot (`yard_slots.container_id` = its `container_id`) or the plan joined on `operational_plans.recommendation_id = terminal_recommendations.recommendation_id` is `CANCELLED` or `COMPLETED` | Available |
| I13 | Look-ahead TEU kept free | rule 5 (b) | `berthing_requests` with `requested_terminal_id` = the run's terminal, an ACTIVE `baplie_files`, no CONFIRMED `operational_plans` (`active_key` IS NULL), ordered by `requested_eta`; TEU = SUM(`teu_factor`) of their in-scope lines, per category (reefer, DG class, OOG, general) | Available; request-status filter is P8 |

**Hard constraints (never broken; DEC-29 rules 4 and 7):**

| # | Constraint | DEC-29 | Tables and columns | Reason code when no slot satisfies it |
| --- | --- | --- | --- | --- |
| H1 | One container per slot | rule 4 | `yard_slots` (one `container_id`, UNIQUE); free = `container_id IS NULL`, not held (I12), not placed in this run | `NO_CAPACITY` |
| H2 | Only `ACTIVE` slots | rule 4 | `yard_slots.status = 'ACTIVE'` (`chk_ys_blocked_empty`) | `NO_CAPACITY` |
| H3 | No tier above the stack's highest tier row | rule 4 | I10 | `STACK_HEIGHT_REACHED` (compatible stacks exist but all are full to their highest tier) |
| H4 | No floating container | rule 4 | tier t > 1 needs (`yard_block_id`, `bay`, `row_no`, t − 1) filled: recorded (I11), held (I12) or placed in this run | `STACK_HEIGHT_REACHED` / `NO_CAPACITY` |
| H5 | One length per stack: 20 ft, or 40 / 45 ft | rule 4 | I2 for placed containers; for recorded and held containers via `containers.size_type_id` | `NO_SLOT_OF_LENGTH` |
| H6 | 40 / 45 ft takes bays b and b+1, same block, row and tier | rule 1, open item 4 | both slots meet H1–H5; `yard_placement_items.yard_slot_id` = slot of bay b | `NO_SLOT_OF_LENGTH` |
| H7 | Reefer only in a REEFER zone, reefers ≤ plugs | rule 4, open item 10 | `yard_zones.zone_detail = 'REEFER'`; COUNT(reefers recorded + held + placed in the zone) ≤ `reefer_zone_details.total_power_plugs` | `NO_REEFER_CAPACITY` |
| H8 | DG only in a DG zone that allows its class | rule 4 | `yard_zones.zone_detail = 'DANGEROUS_GOODS'` and a `dg_zone_allowed_classes` row (`yard_zone_id`, `imdg_class`) equal to `container_manifest_entries.imdg_class` | `NO_DG_ZONE` |
| H9 | OOG only in an OOG zone within its limits | rule 4 | `yard_zones.zone_detail = 'OOG'`; overall size (standard size + overhangs, P6) ≤ `oog_zone_details.max_length`, `max_width`, `max_height`; `weight_kg` / 1000 ≤ `max_weight` | `NO_OOG_ZONE` |
| H10 | Same terminal only | rule 5 | every slot via `yard_blocks` → `yard_zones` → `storage_facilities.terminal_id` = run's terminal; other terminals are never read | — |
| H11 | Unknown-departure containers stack apart | rule 2 (c) | a stack holding an `UNKNOWN` container holds only `UNKNOWN` containers of the same arrival request (`baplie_files.berthing_request_id`) | `NO_CAPACITY` |

**Objective and outputs:**

- **Objective (rule 3; no LIFO rule assumed, AD-14):** minimise Σ expected re-handles. A container's expected re-handles = 1 when any container below it in the same stack (recorded, held or placed) has an earlier `departure_at`, else 0 (P2). Travel distance and fuel are not terms (DEC-29 detail).
- **Confidence (rule 8):** `terminal_recommendations.confidence` = placed containers with 0 expected re-handles ÷ `in_scope_count`, rounded to 3 decimals (`decimal(4,3)`, `chk_tr_confidence`); NULL with `GENERATION_FAILED`.
- **Writes (one transaction, CT-11 run-flow step 3):** `yard_placement_items` (`terminal_recommendation_id`, `rec_type = 'YARD_PLACEMENT'`, `manifest_entry_id`, `yard_block_id`, `yard_slot_id`; INSERT by `w_yard`, DEC-08); `terminal_recommendations` (`lifecycle_status`, `confidence`, `rationale_template_id`, `rationale_params`, `failure_reason`); `yard_runs` (`status`, `outcome`, `error_category`, `result_detail` with `in_scope_count`, `placed_count`, `no_rehandle_count`, `placements[]`, `unplaced[]`, `failure_reason`).
- **Rationale template:** an active `rationale_templates` row for the yard is not seeded yet (AI-009 criterion 3); without it the run fails with `CONFIGURATION_ERROR` (CT-11).

**Engineering rulings where DEC-29 is silent (approved 2026-11-22, reversible):**

- **P1 · Reason-code precedence.** An unplaced container gets the first code that applies: its category code (`NO_REEFER_CAPACITY`, `NO_DG_ZONE`, `NO_OOG_ZONE`), then `NO_SLOT_OF_LENGTH`, then `STACK_HEIGHT_REACHED`, then `NO_CAPACITY`. A container that is both reefer and DG, or both DG and OOG, needs a zone of two kinds, which one `zone_detail` cannot be; it is unplaced with the code of its first category in the order reefer, DG, OOG.
- **P2 · Ties.** Equal `departure_at` values are not a re-handle. `UNKNOWN` containers are never compared with dated ones (H11 keeps them apart).
- **P3 · General containers stay out of special zones.** A container that is not reefer, DG or OOG is placed only in zones with `zone_detail = 'NONE'`, so special capacity stays free. Confirmed by the AI Team, 2026-11-22.
- **P4 · Lengths other than 20, 40 and 45 ft** are unplaced with `NO_SLOT_OF_LENGTH`.
- **P5 · Facility status.** Only `storage_facilities` with `status = 'ACTIVE'` are used.
- **P6 · OOG standard size.** The schema stores `length_ft` and `is_high_cube` only. The standard width and height come from ISO 668 nominal external dimensions, kept as named constants in AI-066 with the source cited; a NULL `oog_zone_details` limit means that dimension is not limited. Confirmed by the AI Team, 2026-11-22; if the Backend adds dimension columns, they win.
- **P7 · Two `port_settings` key names (CT-18, AI-owned seed):** `yard_import_dwell_hours` (G-05, value from Terminal operations) and `yard_solver_time_limit_seconds` (DEC-29 open item 8, value through DEC-30). Names only; no value is proposed.
- **P8 · Look-ahead request filter (rule 5 (b)).** Requests count only while their status is before the plan is confirmed and not closed; the exact status list is taken from CT-21 when AI-066 starts.

**Follow-ups (they don't reopen DEC-29):**

- AI-066 cannot run on production data before G-01 (onward vessel), G-02 (tablet recording), G-04 (two-slot representation) and G-05 (dwell value) are delivered; until then it runs on the G-03 demo yard and its results are not fit for production (DEC-29 open item 2).
- The two keys of P7 are added to `seed-spec.json` and CT-18 by AI-009 or AI-066, with values only from their owners.

### AI-066 · B8 yard placement generator: rulings where DEC-29 and the AI-065 mapping are silent

| | |
| --- | --- |
| Source | AI-066 (backlog criteria: "Zero rule violations on scenarios"; "Failure path writes failure_reason"; "chk_tr_* constraints satisfied") · DEC-29 (Closed) · the AI-065 mapping (Approved 2026-11-22) · CT-11 v1.3 (Approved) · CT-17 §8 |
| Owner | AI Team |
| Status | Proposed |
| Affects | AI-067 · AI-068 · CT-18 (yard settings and template) · Backend Team (for information) |
| Decision | ______ |
| Proposed change | 2026-12-28 · AI-066 · rulings Y1 to Y9 below, each reversible · Reason: DEC-29, CT-11 and the AI-065 mapping don't settle these points, and the solver needs an answer to each · Evidence: `part2/yard/`, `tests/unit/part2/yard/`, `tests/integration/test_yard_job.py` on branch `feature/AI-066-yard-placement-generator` · Impact: AI-067, AI-068, CT-18 · The user accepted Y1 to Y9 on 2026-12-28, to be recorded as Proposed and reversible (Y9, found during implementation, was accepted after the review) · Awaiting: AI Team (owner) |

- **Y1 · Order of the objective.** Place as many containers as possible, then minimise expected re-handles. With the second alone, placing nothing would score best.
- **Y2 · Only on top.** New containers go above the top taken tier, with every tier below it filled.
- **Y3 · No overlap.** Two 40/45 ft stacks can't share a bay of the same row.
- **Y4 · End of a hold.** A held slot is released when its container is recorded in any slot of the terminal (DEC-29 rules 5 (a) and 11).
- **Y5 · Unmatched container.** A recorded container with no matching manifest entry closes its stack to new containers, because its departure and vessel aren't known.
- **Y6 · Expected calls (AI-065 P8).** `SUBMITTED`, `NEEDS_REVISION`, `PRELIMINARY_APPROVED`, `CUSTOMS_APPROVED`, `ENTRY_WINDOW_CONFIRMED`, `RECOMMENDATION_GENERATED`. Not `PLAN_CANCELLED`: a call that continues returns to `ENTRY_WINDOW_CONFIRMED`.
- **Y7 · Space kept for expected calls is a hard limit**, as CT-11 says ("kept free"). It is taken from the compatible zones in ETA order, so a confirmed vessel's container can stay unplaced with `NO_CAPACITY`. Giving the confirmed vessel priority would need a DEC-29 and CT-11 change.
- **Y8 · Template code.** The worker looks up the active `rationale_templates` row with code `YARD_PLACEMENT`. It can fill `{vessel}` and `{etb}`; a template that needs another placeholder fails with `CONFIGURATION_ERROR` until its meaning is agreed.
- **Y9 · Re-planned calls.** After a confirmed re-plan the plan row points at the newer recommendation, so an older yard recommendation has no plan of its own. Its hold stays while the call has a CONFIRMED plan, which also times it, because an accepted placement is still live (CT-11); it ends when that plan is cancelled or completed (DEC-29 rule 5 (a)). A container is held once, by its newest recommendation. A call is never blocked by its own older recommendations.

**Follow-ups:**

- Production use still waits for DEC-29 G-01, G-02, G-04 and G-06 (INT-B3), values for the two AI-065 P7 settings (INT-L1, INT-L2), and a yard template.
- Until the dwell time has a value, every departure is `UNKNOWN`, no re-handle can be expected, and confidence is only the share of containers placed.
- For the domain owners, with no rule in DEC-29: stacking on out-of-gauge containers, weight order in a stack, and empty reefers (they take a reefer slot and a plug, by the literal rule).

### AI-020 · Weather and marine adapters: result shape, units, directions, gaps and sea level

| | |
| --- | --- |
| Source | AI-020 (backlog: "Adapters return data mapped to forecast_run/environment_forecast_point fields and units"; guidance "a missing variable must surface as a gap, not a default value. Note whether sea level is relative to a datum and which one") · DEC-26 (Closed 2026-12-06) · DEC-27 (Closed 2026-12-06, LAT) · DEC-21 (Damietta points) · `docs/ref/db/schema.sql` (`forecast_runs`, `environment_forecast_points`) · AI-014 (`common.units`) · AI-012 (`AI_PROVIDER_SECONDARY_KEY`) |
| Owner | AI Team |
| Status | Proposed |
| Affects | AI-040 · AI-041 · AI-043 · AI-044 / AI-048 (A4 input) · Backend Team (current direction column, item 7) |
| Decision | ______ |
| Proposed change | 2026-12-06 · AI-020 · (1) **Modules:** `part1/providers/` with `result.py` (`ForecastResult`, `ForecastPoint`, `Gap`), `values.py` (units, directions, datum, HTTP), `open_meteo.py`, `stormglass.py`. `parse` is pure; `fetch` takes an injectable HTTP getter (HTTPS, 30 s timeout, no retry). No scheduling, no fallback between providers, no DB write (AI-040, AI-041). (2) **`forecast_runs.source`:** `OPEN_METEO` and `STORMGLASS`; `provider_rank` PRIMARY and SECONDARY as DEC-26. (3) **Points:** wind and visibility at the port point, waves, current and sea level at the wave point (DEC-21: 31.46, 31.76 and 31.53, 31.76 for Damietta), both passed in by the caller; Stormglass therefore takes two requests per pull (free tier: ten a day). (4) **Units:** speeds and visibility keep the provider's unit, recorded in the run's unit columns; each provider's unit texts map to `common.units` names and an unknown text is an error; a value is converted only when a variable's unit differs from its group's run unit (for example gusts in another unit than wind), rounded to the column's scale; when every variable of a group is missing, the run unit is the provider's documented default (the columns are NOT NULL). (5) **Gaps:** `NOT_SUPPLIED` (variable absent from the answer), `MISSING_VALUES` (some steps empty, with the count), `NO_DATUM_OFFSET` (sea level without an offset); the value is always NULL, never a default. (6) **Directions:** degrees true, "from", in [0, 360). Open-Meteo `ocean_current_direction` is documented as "where the current is heading towards" and is turned round. Stormglass documents `currentDirection` as "0° indicates current coming from north", so it is **not** turned round; this differs from the assumption that every provider gives currents as "towards". **Confirmed 2026-12-07** on the recorded answers: over 156 shared hours Stormglass `currentDirection` minus Open-Meteo's turned heading has a circular mean of -0.6° (R = 0.92); read as "towards" it would be 179° (`tests/unit/part1/providers/test_stormglass_recorded.py`, branch `feature/AI-020-weather-providers`). (7) **Current direction** has no column in `environment_forecast_points`: the result carries it as `current_direction_deg`, and `point_rows()` leaves it out. Whether the table gains a column is the schema owner's call if A4 or A5 need it. (8) **Horizon:** first and last step; a single step leaves `horizon_end` NULL (`chk_fr_horizon`). Open-Meteo `forecast_days` 1 to 16, with the Marine request capped at its maximum of 8 (later steps have NULL marine fields); Stormglass takes the caller's start and end. (9) **Stormglass source:** the `sg` values by default; a value without that source is NULL. (10) **Sea level:** Open-Meteo `sea_level_height_msl` and Stormglass weather-point `seaLevel`, both above MSL with tide, plus the caller's `msl_above_lat_m` (Z0 from AI-021); the Stormglass tide sea-level endpoint is not used. (11) **Keys:** the worker passes `AI_PROVIDER_SECONDARY_KEY` (AI-012) to the Stormglass adapter in the `Authorization` header, never in a URL; `STORMGLASS_API_KEY` is read only by `tools/providers/record_payloads.py`, which strips the key from every file it writes. · Reason: DEC-26 and the schema fix the providers and the columns but not the mapping details, the provider-specific direction conventions, or the missing current-direction column · Evidence: `part1/providers/*.py`; `tests/unit/part1/providers/` (56 tests) on the recorded Open-Meteo answers and SYNTHETIC Stormglass answers; `tests/unit/tools/test_record_payloads.py` (3) on branch `feature/AI-020-weather-providers` · Impact: AI-040, AI-041 (writes), AI-043 (coastal accuracy check), Backend Team (item 7, for information) · Awaiting: AI Team (owner) |

### AI-021 · Tidal constants for Damietta: extraction, prediction convention, LAT and where Z0 lives

| | |
| --- | --- |
| Source | AI-021 (backlog: "Constituent set has source and datum recorded"; "pyTMD predictions match the reference table within the agreed tolerance over the agreed test period" (dropped 2026-12-07 by a documented scope exception approved by the AI Team: there is no external reference table); "Datum equals the channel and berth datum used in test data"; guidance "Record source, licence, datum and epoch. Tolerance from the thresholds register") · DEC-27 (Closed 2026-12-06, changed 2026-12-07: no external reference table) · DEC-21 (Damietta position) · `docs/ref/db/schema.sql` (`tide_constituent_sets`, `tide_constituents`, `chk_tc_values`) |
| Owner | AI Team |
| Status | Proposed |
| Affects | AI-042 (A2) · AI-020 / AI-040 (sea level to LAT) · AI-045 · Backend Team (tide set onboarding P2-F5; item 6) |
| Decision | ______ |
| Proposed change | 2026-12-07 · AI-021 · (1) **Tooling:** `tools/tide/` with `constituents.py` (rows, speeds, prediction, LAT, the self-consistency check, the set file) and `extract_eot20.py`. `pytmd` becomes a runtime dependency (A2 will use it); `h5py` (reads the model files) is dev-only. (2) **Codes:** the 17 EOT20 constituents stored as `2N2, J1, K1, K2, M2, M4, Mf, Mm, N2, O1, P1, Q1, S1, S2, Sa, Ssa, T2`, mapped one to one to pyTMD names. All 17 are kept, as DEC-27 says. Sa, Ssa and S1 are partly seasonal or radiational rather than astronomical; whether LAT should leave them out is a question for the owner, not changed here. (3) **Prediction convention**, which A2 must use so that Z0 stays valid: h = Σ f·A·cos(V + u − g), pyTMD `FES` nodal corrections, no inferred minor constituents, ΔT = 0; heights are about the model's mean sea level and the height above LAT is h + Z0. (4) **Position:** bilinear at the port position; when that is land in the grid (Damietta is), the nearest ocean cell within ±1° is used and recorded (31.500 N, 31.750 E, 4.55 km). (5) **Rounding and LAT:** amplitudes, phases and speeds are rounded to the column scales; LAT is the minimum of a prediction from the stored (rounded) set over 18.61 years from 2026-01-01T00:00Z at 10-minute steps; Z0 = −LAT, rounded to the millimetre (0.243 m for `EOT20_DAMIETTA_V1`). (6) **Where Z0 lives:** `tide_constituent_sets` has no column for it, and a Z0 row in `tide_constituents` is impossible (`chk_tc_values` needs `speed_deg_per_hour > 0`). Proposed for the schema owner (Backend Team): a column such as `tide_constituent_sets.msl_above_datum_m decimal(6,3)`. Until then Z0 is in `data/tide/<label>.json` and is passed to AI-020 / AI-040 / AI-042 by configuration. (7) **Self-consistency check (no external reference table):** the stored set, at the column precision, must reproduce pyTMD's own prediction from the unrounded model constants at the same cell, at every step of 30 days at 10-minute steps, within a bound that comes only from the schema rounding: Σ f·(0.00005 m + A·0.0005°), with half a unit of the stored amplitude (4 decimals) and phase (3 decimals) and pyTMD's nodal factor f; the stored speed is not used by the prediction. No other tolerance is set. The extraction stops if the check fails; the result is in the provenance file (Damietta: 0.154 mm against a bound of 0.906 mm). (8) **Datum of the test data:** every `navigation_channel` and `berth` `depth_datum` in the AI-015 generator and its committed SYNTHETIC scenarios is `LAT`, the set's `datum_reference`; nothing to change in AI-015. · Reason: DEC-27 fixes the source and the datum but not the extraction, the prediction convention, the land-cell case or where Z0 is stored · Evidence: `tools/tide/*.py`; `data/tide/EOT20_DAMIETTA_V1.csv`, `.json`; `tests/unit/tools/test_tide_constituents.py` (27), `test_tide_extract.py` (2), `test_tide_data.py` (5); the stored set reproduces pyTMD's own prediction from the cell within 0.154 mm over 30 days, inside the rounding bound; on branch `feature/AI-021-tidal-constants` · Impact: AI-042, AI-020/AI-040, Backend Team (item 6, schema) · Awaiting: AI Team (owner); item 6 also the Backend Team (schema owner) |

### AI-040 · A1 scheduled ingestion: fallback, failed runs, staleness, alert, interval and location

| | |
| --- | --- |
| Source | AI-040 (backlog: "Both providers failing keeps last data and sets data_stale; never deletes data"; criteria "Primary success, primary-fail/secondary-success and both-fail paths tested", "Pull interval from configuration", "Alert logged on primary failure"; open question "READ_ONLY behaviour per OD-18") · DEC-26 (Closed 2026-12-06) · DEC-27 · DEC-24 · DEC-54 (OD-18, Closed: future work) · CT-15 (`forecast_runs`: "a failed pull inserts a FAILED run") · CT-18 §4 · `docs/ref/db/schema.sql` (`forecast_runs.data_stale` comment, `chk_fr_on_demand`, INSERT-only grants of `r_part1`) · architecture §7.2, §11 · UML 2.12 · AI-020 and AI-021 task decisions |
| Owner | AI Team |
| Status | Proposed |
| Affects | AI-041 · AI-048 · Backend Team (CT-20 conditions view reads `data_stale` and the FAILED rows; items 2 and 6, for information) |
| Decision | ______ |
| Approved items | 2026-12-09 · AI Team (Rashwan), owner: **item 3** (`data_stale`, column-comment reading: 1 only when the latest successful data is older than `part1_stored_data_max_age_hours`, 48 h; the UML 2.12 / architecture §7.2 reading "on every double failure" is not adopted) and **item 7** (interval from `weather_pull_hours`, value 6, min 1, max 24) are approved. Evidence, the owner's message of 2026-12-09: "1. weather_pull_hours = 6 (min 1, max 24): Approved." and "4. data_stale (AI-040 task decision item 3): the column-comment reading wins. data_stale = 1 only when the latest successful data is older than part1_stored_data_max_age_hours (48 h). The UML 2.12 / architecture §7.2 reading ("on every double failure") is not adopted." The other items stay Proposed. The CT-18 row for `weather_pull_hours` still awaits the Backend Team |
| Proposed change | 2026-12-09 · AI-040 · (1) **Modules:** `part1/ingestion/` (`providers.py`, `pull.py`, `store.py`, `scheduled.py`), `part1/scheduler/loop.py` (`python -m part1.scheduler.loop`, runs as `w_part1`), and `part1/tide/datum_offset.py` for Z0. (2) **One row per pull, INSERT only:** a successful pull writes one `forecast_runs` row (`SCHEDULED`, `provider_rank` of the provider that answered, `SUCCESS`, `data_stale` 0) and its points. When both providers fail it writes one `FAILED` row without points: `source` lists the providers tried (`OPEN_METEO,STORMGLASS`), `provider_rank` and the horizon are NULL, and the NOT NULL unit columns hold the PRIMARY's documented defaults. Nothing is ever updated or deleted; the grant is INSERT only. (3) **`data_stale`** (approved 2026-12-09, see Approved items) follows the column comment, "1 = latest data older than the allowed age". It is 1 on the FAILED row when no successful SCHEDULED run was pulled within `part1_stored_data_max_age_hours` (48), else 0, and always 0 on a SUCCESS row. UML 2.12 and architecture §7.2 say "keep the last data, set data_stale true" on every double failure. The owner chose the column-comment reading on 2026-12-09; the UML / architecture rewording is a Proposed change below. (4) **A failed provider** is one whose call raises, whose answer does not cover now to now + `part1_assessment_horizon_hours`, or whose values would break `chk_efp_values`, `chk_efp_direction` or a column's DECIMAL range. The last case is the AI-020 follow-up: such an answer is not stored, so no value is guessed or clipped. Error codes: `HTTP_<status>`, `TIMEOUT`, `NETWORK_ERROR`, `INVALID_PAYLOAD`, `NOT_CONFIGURED`, `INSUFFICIENT_HORIZON`, `INVALID_VALUES`, `INTERNAL_ERROR`. (5) **Alert:** there is no alerts table, so the alert is a structured log line through `common.runtime.logs`. `forecast_provider_failed` (WARNING, `alert` true, provider, `provider_rank`, `error_code`, `pull_type`) is written for each failed provider, including the PRIMARY, and `forecast_pull_failed` (ERROR) when both fail. The exception text is never logged, because it can hold a URL or a key. No metric: `JobMetrics` counts handled queue messages with a C-06 completion, which a scheduler pull is not. (6) **Pull horizon:** from now to now + `part1_assessment_horizon_hours` + `part1_stored_data_max_age_hours` (120 h with today's values), so a stored run still covers a request's horizon for as long as it may be used (AI-041). A provider answer must cover at least now to now + `part1_assessment_horizon_hours`. Open-Meteo is asked for whole days from midnight (`forecast_days`, at most 16); Stormglass for the window rounded out to whole hours. (7) **Interval** (approved 2026-12-09, `weather_pull_hours` = 6, min 1, max 24): a pull is due when the latest SCHEDULED run, SUCCESS or FAILED, is `weather_pull_hours` or more old, or when none exists. The setting is read on every tick (60 s), per CT-18 §4, and a value below 1 is a configuration error. A failed scheduled pull is not retried before the next interval: DEC-04 retries cover queue jobs. The proposed value 6 is in the CT-18 Proposed row (A1, "every 6 h"). (8) **Location:** both the weather and the marine request use the `port_profiles` position (architecture §7.2). AI-020 recorded the marine values at a separate offshore wave point (DEC-21: 31.53, 31.76 for Damietta), which has no column; adding one is for the schema owner (Backend Team), if wanted. (9) **READ_ONLY:** OD-18 is DEC-54, Closed as future work, which does not say what a scheduled pull does. Architecture §11 limits READ_ONLY to new runs started by user actions, and no data is lost by pulling, so the scheduled pull goes on and no licence check is made. (10) **Z0** comes from the active set's provenance file `data/tide/<version_label>.json` and is read only in `part1/tide/datum_offset.py` (AI-021 item 6). With no active set or no file, sea level is NULL with the `NO_DATUM_OFFSET` gap (DEC-26). A file on another datum than the set's `datum_reference` is a configuration error. (11) **Keys:** the Stormglass key comes from `AI_PROVIDER_SECONDARY_KEY` (AI-012); without it the SECONDARY fails as `NOT_CONFIGURED`. The free Open-Meteo API needs no key. Using `AI_PROVIDER_PRIMARY_KEY` with a commercial plan is a follow-up (DEC-26). · Reason: DEC-26, CT-15 and the schema fix the providers, the rows and the grants, but not what a FAILED row holds, when `data_stale` is 1, what counts as a failed provider, how the alert is raised, the pull horizon, or the READ_ONLY behaviour (DEC-54 leaves it to the team) · Evidence: `part1/ingestion/*.py`, `part1/scheduler/loop.py`, `part1/tide/datum_offset.py`; `tests/unit/part1/ingestion/`, `tests/unit/part1/scheduler/`, `tests/unit/part1/tide/`; `tests/integration/test_part1_ingestion.py` (MySQL, `w_part1`, the recorded AI-020 answers); branch `feature/AI-040-scheduled-ingestion` · Impact: AI-041 (on-demand pull, same rules), AI-048, Backend Team (conditions view: FAILED rows and `data_stale`; item 8) · Awaiting: AI Team (owner) |
| Proposed change | 2026-12-09 · AI-040 · reword the `data_stale` behaviour in `docs/ref/UML_Context.md` 2.12 ("Both fail – Keep the last data, set data_stale true"; story "the last data is kept but marked stale") and `docs/ref/ATLANTECH_AI_ARCHITECTURE.md` §7.2 ("If both fail, the last data is kept with `data_stale = 1`") to the approved column-comment reading: the failed pull is recorded as a FAILED run, and its `data_stale` is 1 only when the latest successful data is older than `part1_stored_data_max_age_hours` · Reason: item 3 was approved on 2026-12-09 with the column-comment reading, so the two documents now say something the code and the schema comment do not · Evidence: item 3 above; `part1/ingestion/store.py` `is_stale`; `tests/integration/test_part1_ingestion.py` (stale 0 at 10 h, 1 at 49 h) · Impact: UML 2.12 and architecture §7.2 readers (Backend, QA) · Awaiting: owners of `UML_Context.md` and `ATLANTECH_AI_ARCHITECTURE.md` |

### AI-041 · A1 on-demand pull: request horizon, which stored data a request may use, and the FAILED row

| | |
| --- | --- |
| Source | AI-041 (backlog: criteria "ON_DEMAND rows carry the request id", "Stored data older than 48 h or not covering the horizon is refused", "Outcome ENV_DATA_UNAVAILABLE produced when nothing usable"; guidance "Each request uses its own data, never another request's result (AD-10 note)"; input "Request horizon (OD-09)") · UML 2.10 · architecture §7.2, §7.9 · CT-10 C-01 (no horizon field) and C-06 (`ENV_DATA_UNAVAILABLE`) · CT-15 · CT-18 §4 (`part1_stored_data_max_age_hours` = 48, `part1_assessment_horizon_hours`) · `docs/ref/db/schema.sql` (`chk_fr_on_demand`) · AI-040 task decision |
| Owner | AI Team |
| Status | Proposed |
| Affects | AI-048 (uses `EnvironmentData`; writes the outcome and `entry_window_proposals.forecast_run_id`) · Backend Team (CT-20 `data_sources`, for information) |
| Decision | ______ |
| Proposed change | 2026-12-09 · AI-041 · (1) **Module:** `part1/ingestion/on_demand.py`, `on_demand_pull(connection, berthing_request_id, settings, build_providers, now)`, which returns `EnvironmentData`: source `FRESH`, `STORED` or `UNAVAILABLE`, the forecast run to use, the ON_DEMAND row written, and the provider failures. It never commits; the run's writes commit with its guarded final update (CT-08). (2) **Request horizon:** now to now + `part1_assessment_horizon_hours`. C-01 carries no horizon, so nothing else is read. The pull asks for exactly that window. (3) **Always a fresh pull:** every run asks the providers, PRIMARY then SECONDARY, under the AI-040 failure rules, even when stored data exists, and writes an ON_DEMAND row with its `berthing_request_id` (`chk_fr_on_demand`): SUCCESS with points, or FAILED without points (CT-15). (4) **Which stored data a request may use:** SUCCESS runs of the port-wide SCHEDULED series, or this request's own earlier ON_DEMAND runs. Another request's ON_DEMAND run is never used (AD-10 note). FAILED runs are never used. MANUAL runs reach Part 1 only through C-01 `manual_forecast_run_id` (AI-048). (5) **Usable** means pulled within `part1_stored_data_max_age_hours` (exactly 48 h old is still usable; one second more is not) and `horizon_start` ≤ now and `horizon_end` ≥ now + the horizon. The newest such run wins. (6) **The use of stale data, as the schema allows:** `part1_runs` has no column for it. The FAILED ON_DEMAND row records that this request's pull failed. Its `data_stale` follows the AI-040 rule (1 when the newest successful run this request may use is older than the limit, or there is none). `EnvironmentData.stale_warning` is true, and a `forecast_stored_data_used` WARNING log line names the run and its age. AI-048 writes the stored run's id into `entry_window_proposals.forecast_run_id`, which shows the Backend the source and `pulled_at` (CT-20 `data_sources`). (7) **Nothing usable:** source `UNAVAILABLE`; `outcome` is `ENV_DATA_UNAVAILABLE`, the CT-10 / C-06 value (checked against `c06-completion.schema.json`), which AI-048 writes to `part1_runs.outcome`. · Reason: the backlog and UML 2.10 fix the rule (48 h, covering the horizon) but not which stored runs a request may use, how the use of stored data is recorded with no column for it, or where the horizon comes from when C-01 has none · Evidence: `part1/ingestion/on_demand.py`; `tests/unit/part1/ingestion/test_on_demand.py`; `tests/integration/test_part1_on_demand.py` (13 tests, MySQL, `w_part1`); branch `feature/AI-041-on-demand-pull` · Impact: AI-048, Backend Team (for information) · Awaiting: AI Team (owner) |

### AI-042 · A2 astronomical tide: prediction convention, runs, daily job, missing hours and the CI check

| | |
| --- | --- |
| Source | AI-042 (backlog: "Daily tide_prediction_run and hourly points; missing-hours computation on demand"; guidance "On error keep existing predictions and log"; criteria "Daily job writes a run covering the configured horizon", "Error path keeps previous run current", "Validation from AI-021 re-run in CI on a fixed period"; open question "Horizon length (OD-09)") · DEC-27 (Closed, changed 2026-12-07: no external reference table) · D7, D10 · architecture §7.1, §7.3 · UML 2.12 · CT-15 (INSERT only on `tide_prediction_runs`, `tide_prediction_points`) · CT-18 §4 (`tide_horizon_days` ⟨AI⟩) · AI-021 task decision items 3, 6 and 7 |
| Owner | AI Team |
| Status | Proposed |
| Affects | AI-048 (`ensure_tide`, `entry_window_proposals.tide_prediction_run_id`) · AI-043 · AI-045 · AI-090 (deploys `tools/tide`) |
| Decision | ______ |
| Approved items | 2026-12-09 · AI Team (Rashwan), owner: **item 7** (`tide_horizon_days` = 5, min 1, max 30) is approved. Evidence, the owner's message of 2026-12-09: "2. tide_horizon_days = 5 (min 1, max 30): Approved." The other items stay Proposed. The CT-18 row still awaits the Backend Team |
| Proposed change | 2026-12-09 · AI-042 · (1) **Module:** `part1/tide/compute.py`. The daily job is `tide_tick` in `part1/scheduler/loop.py`, next to the A1 pull. Both run on each tick in their own transaction, so a failed pull never skips the tide. (2) **Prediction convention:** A2 calls `tools.tide.constituents.predict` (pyTMD `FES` nodal corrections, no inferred minor constituents), the function that computed Z0 (AI-021 item 3). Using any other function could put the heights off the datum. A height is the prediction about MSL plus Z0 (`part1/tide/datum_offset.py`, AI-021 item 6), on the set's `datum_reference`, rounded half-even to `decimal(5,3)`. No datum is hard-coded: Z0's file must name the set's own datum. Part 1 runtime code importing `tools/tide` is a packaging point for AI-090. (3) **Run:** one `tide_prediction_runs` row (`computed_at`, `horizon_start`, `horizon_end` on whole hours) and one point per hour, both ends included. Everything is computed before anything is written, and both go in one transaction. The current predictions are the newest run of the active set (INSERT only, CT-15). (4) **Daily job:** due when the active set has no run computed in the last 24 h (architecture §7.1 "daily"), so a new active set gets its run on the next tick. It covers the current hour to + `tide_horizon_days`, read per job. A value below 1, a missing value, no active set, no Z0, or a row outside `chk_tc_values` is a configuration error. (5) **Error path:** any error rolls the job back, so nothing is written, and logs `tide_computation_failed` (ERROR, exception type only). The previous run stays current, and the job is tried again on the next tick (architecture §7.3, UML 2.12). (6) **Missing hours on demand:** `ensure_tide(connection, start, end, now)` returns the latest run when it covers the request's hours; otherwise it computes a run over the whole request horizon. `entry_window_proposals.tide_prediction_run_id` names one run, so a run holding only the missing hours would not serve the request. Errors propagate there, so the Part 1 run fails and retries (DEC-04). (7) **`tide_horizon_days`** (approved 2026-12-09, see Approved items): 5 (min 1, max 30) in a CT-18 Proposed change row, with its reasoning. (8) **CI check (criterion 3; scope exception approved by the AI Team, Rashwan, 2026-12-09):** the ADMIRALTY reference was cancelled on 2026-12-07, so CI re-runs the AI-021 self-consistency check instead, on the fixed 30 days from 2026-01-01. The stored Damietta set, read the way A2 reads `tide_constituents`, must reproduce pyTMD's prediction from the unrounded EOT20 constants at the same cell within the schema-rounding bound. A2's stored heights must equal that prediction plus Z0 within the bound plus the height rounding (0.0005 m). The 17 unrounded constants at the cell are a small fixture, `tests/fixtures/tide/EOT20_DAMIETTA_V1_model_cell.json` (EOT20, CC BY 4.0), so CI needs no model files. · Reason: DEC-27 and the backlog fix the method and the daily cadence, but not the prediction function A2 must share with Z0, what "current" means with INSERT-only tables, how missing hours fit the single `tide_prediction_run_id`, the horizon value, or what replaces the cancelled reference validation · Evidence: `part1/tide/compute.py`, `part1/scheduler/loop.py`; `tests/unit/part1/tide/test_compute.py`; `tests/integration/test_part1_tide.py` (MySQL, `w_part1`, the committed EOT20 set); branch `feature/AI-042-tide-computation` · Impact: AI-043, AI-045, AI-048, AI-090 · Awaiting: AI Team (owner) |

### AI-043 · A3 surge residual: datum check, interpolation, gaps, rounding and the provider sea-level offset

| | |
| --- | --- |
| Source | AI-043 (backlog: "Surge = sea level − tide on one datum"; guidance "Refuse on datum mismatch; do not interpolate across gaps larger than the agreed tolerance"; criteria "Formula tests", "Datum mismatch raises a configuration error"; open question "Gap tolerance (OD-09)") · architecture §7.4 · CT-20 ("Surge is not stored") · `environment_forecast_points` comment (P12-02) · DEC-26 (sea level on LAT with Z0; follow-up "coastal accuracy … checked in AI-043") · DEC-27 · DEC-30 TR-21 · AIBD-033 (Backend conditions view, "same surge formula") |
| Owner | AI Team |
| Status | Proposed |
| Affects | AI-044 · AI-045 · AI-048 · Backend Team (AIBD-033, conditions view P4-J6) |
| Decision | **Item 6 (provider sea-level offset), decided by the Marine Safety Officer (Rashwan), 2026-12-09:** option "no correction, conservative". Open-Meteo sea level is used as it is (provider value + Z0 on LAT, per DEC-26). No offset, bias correction or rolling-mean removal is applied anywhere (A1, A3, A5, or the Backend conditions view). Z0 = 0.243 m is not changed. Reason: with no correction, available depth in A5 is lower than with the EOT20 tide alone, so the UKC check can only be stricter, never looser; a correction without measured evidence could make it unsafe. The bias is a fixed offset, not random error: A6 (uncertainty margin) must not count it as part of a statistical margin. Any future correction needs a new decision by the Marine Safety Officer, based on a tide-gauge comparison, with a maximum correction stated (see follow-ups). Evidence, the message of Rashwan (acting as the Marine Safety Officer for this item, and AI Team owner), 2026-12-09: "1. Decision on AI-043 task decision item 6 (provider sea-level offset, about -0.35 m, Open-Meteo against EOT20 at Damietta): option "no correction, conservative". Open-Meteo sea level is used as it is (provider value + Z0 on LAT, per DEC-26). No offset, bias correction or rolling-mean removal is applied anywhere (A1, A3, A5, or the Backend conditions view). Z0 = 0.243 m is not changed. 2. Reason: with no correction, available depth in A5 is lower than with the EOT20 tide alone, so the UKC check can only be stricter, never looser. A correction without measured evidence could make it unsafe." Report: Atlantech project files, sprint-5/sea-level-bias-035m-report.md (not in this repository). Items 1, 2, 3 and 5 are not decided here and stay Proposed (item 4 is approved, see Approved items) |
| Approved items | 2026-12-09 · AI Team (Rashwan), owner: **item 4** (interpolation only between samples at most `part1_max_interpolation_gap_minutes` = 60 apart, min 0, max 120; NULL otherwise) is approved. Evidence, the owner's message of 2026-12-09: "3. part1_max_interpolation_gap_minutes = 60 (min 0, max 120): Approved (DEC-30 TR-21 gap tolerance)." Item 6 was decided on 2026-12-09 by the Marine Safety Officer (Rashwan): no correction, conservative (see Decision). Items 1, 2, 3 and 5 stay Proposed. The CT-18 row still awaits the Backend Team |
| Owner reading (item 6) | Owner reading 2026-12-09: no correction for now (conservative); awaiting tide-gauge comparison and the Marine Safety Officer. Report: sprint-5/sea-level-bias-035m-report.md. Superseded 2026-12-09 by the Marine Safety Officer decision in the Decision row, which keeps "no correction". |
| Proposed change | 2026-12-09 · AI-043 · (1) **Module:** `part1/surge/residual.py`. `surge_series(sea_level, sea_level_datum, tide, tide_datum, times, max_gap)` is the formula; `surge_for_runs(connection, forecast_run_id, tide_prediction_run_id, times, settings)` reads both series from their runs for AI-048. Surge is not stored (CT-20, P12-02), and the schema has no column for it. (2) **Formula:** Surge(t) = SeaLevel(t) − Tide(t), in metres, rounded half-even to the millimetre, per time step. A negative surge is kept. (3) **Datum:** the forecast sea level is on the datum Z0 is measured above (`part1/tide/datum_offset.py`; DEC-26 adds Z0 to the provider's MSL value). The tide is on its set's `datum_reference`. If any sea level is present and the two differ, it is a `ConfigurationError` (CT-08 `CONFIGURATION_ERROR`), never a shift. With no Z0, every sea level is NULL (DEC-26) and the surge is NULL, with no datum claim. (4) **Interpolation** (approved 2026-12-09, see Approved items): each series is interpolated linearly at a step only between two samples at most `part1_max_interpolation_gap_minutes` apart (TR-21; 60, approved 2026-12-09, read per job). A missing value is a gap. Nothing is extrapolated before the first or after the last sample. Where either side is missing, the surge at that step is NULL. (5) **Backend formula (AIBD-033):** `project-backend` `develop` at `141b471` (2026-12-06), read-only through a temporary shallow clone that was removed afterwards, has no surge computation. The conditions view (P4-J6) is not built, and only comments and documents mention surge. The only related code is `TideConstituentSetService`, which checks on activation that the set's datum matches the channel and berth datum. When P4-J6 is built it should use items 2 to 4. (6) **Provider sea-level offset (DEC-26 follow-up):** on the AI-020 recordings (Open-Meteo, Damietta, 2026-12-06 and 2026-12-07, 168 h each, Z0 = 0.243 m), the surge against the EOT20 tide has a mean of −0.351 m and −0.345 m (sd 0.056 and 0.051 m; range −0.457 to −0.200 m). The sea level follows the tide (correlation 0.83 and 0.86), but Open-Meteo's "MSL" and EOT20's mean sea level differ by about 0.35 m. The surge therefore carries that bias, which lowers A5's available depth. No correction is applied (item 6 decided 2026-12-09 by the Marine Safety Officer: no correction, conservative; see Decision; no longer Proposed) · Reason: the backlog and architecture fix the formula and the refusal on mismatch, but not the interpolation rule, rounding, the no-Z0 case, or what the Backend does; the recordings show a provider offset that DEC-26 did not foresee · Evidence: `part1/surge/residual.py`; `tests/unit/part1/surge/test_residual.py` (16); `tests/integration/test_part1_surge.py` (3, MySQL, `w_part1`); the statistics above, from `tests/fixtures/providers/openmeteo_*_2026-12-0[67].json` and `data/tide/EOT20_DAMIETTA_V1.csv`; branch `feature/AI-043-surge-residual` · Impact: AI-044, AI-045, AI-048, Backend Team (P4-J6) · Awaiting: AI Team (owner), items 1, 2, 3 and 5 |

**Follow-ups (they don't reopen item 6):**

- Tide-gauge comparison (item 6): compare Open-Meteo sea level and the EOT20 tide against a real tide gauge at or near Damietta (hourly, referenced to chart datum, at least 30 days, ideally more than one season). Owner: AI Team with the Marine Safety Officer. Any future correction needs a new decision by the Marine Safety Officer, based on that comparison, with a maximum correction stated. AI-105 (C4 forecast bias correction) is the task that could later apply a measured correction. Data request: INT-P1 (`docs/tasks/INTEGRATION_TASKS.md`).
- A5 (AI-045) uses tide + surge as A3 gives them, with no sea-level correction; A6 (AI-046) must not count the offset as part of a statistical margin (item 6, 2026-12-09).

### AI-007 · Peak-time score: a model trained on system feedback

| | |
| --- | --- |
| Source | OD-09 · AI-007 · AI-047 · project owner's decision (Rashwan), relayed by the repository user 2026-12-28: "the congestion/peak-time score will NOT be a fixed hand-written formula. It will be a trained ML model that predicts peak times, and it is part of the Part 1 decision. The model is trained on the feedback that flows back from the system." |
| Owner | AI Team |
| Status | Proposed |
| Affects | AI-001 · AI-047 · AI-048 · AI-100 · AI-102 · AI-104 · DEC-30 (TR-04, TR-05, TR-06) · CT-15 · CT-17 · CT-18 |
| Decision | ______ |
| Proposed change | 2026-12-28 · AI-007 · (1) The Part 1 congestion score comes from a trained model (`M3_DEMAND_FORECAST`), not a fixed formula. (2) It is trained on this port's trusted feedback; no data or model leaves the server. (3) Until a version is approved, the baseline `min(1, expected_arrivals_in_slot / ACTIVE_berths)` is used and marked `AGGREGATION`. (4) Callers use one interface, so the model replaces the baseline without caller changes. (5) The score is advisory: it never changes a window or a safety limit. (6) AI-001 is amended: M3 is the intended implementation, aggregation its cold start. (7) AI-048 may start once the AI-047 baseline is merged; AI-047 and AI-007 stay open until the model is approved. The target, features, feedback records, cadence, thresholds and cold start are in the backlog entry AI-007 · Reason: AI-047 stopped because no source gave a congestion formula · Evidence: `docs/tasks/status/AI-007.md` · Impact: AI-047, AI-048, AI-100, AI-102, AI-104, Backend Team (tables, grants) · Awaiting: AI Team (owner) · Backend Team (tables, grants) · Marine Safety Officer (peak definition, counted statuses) |

**Limits known now:**

- At the reference port the baseline stays near 0: about 26 calls a day is about 1.08 per 60-minute slot, and over 36 berths that is about 0.03. It counts arrivals only, not vessels already alongside.
- A trained version is not expected soon: the QA draft of TR-04 (9,500 calls, not approved) is about a year of traffic, and PortHub DEC-65 makes promotion a Backend step built after the MVP.
- Baseline scores are ratios and model scores are probabilities. They must not be compared.

**Open questions:**

- AI Team: keep the arrivals baseline, or count vessels expected alongside (needs service times)?
- AI Team: approve the counted statuses, the slot of a wide window, the peak scope, and NULL with no windows (AI-047 task decision)?
- AI Team: may the public daily PortWatch counts for Damietta (DEC-21) support early training? They cannot teach hourly peaks.
- AI Team: what does the override-rate guard (TR-06) mean for this model?
- Marine Safety Officer: what is a peak in practice: a number of arrivals, berth occupancy, or tug and pilot load?
- Marine Safety Officer: is pilot start an acceptable stand-in for arrival? Which request statuses are firm enough to plan around?

**Follow-ups:**

- `entry_window_proposals` does not record which demand model gave its peak score: nullable `demand_model_version_id` requested in CT-17 (Proposed).
- Owners of the read-only references should align them: Architecture §7.1, §7.8, §9.5, §10 and §14, Master_Context §6, UML 2.10 (A14) and the class diagram's `DemandForecastSlot`. Architecture §9.3 and Master_Context §6.4 (promotion without human approval) also conflict with PortHub DEC-65.
- Backlog AI-100, AI-102 and AI-104 are P3, and AI-104 depends on AI-101: priority and order to be reviewed for M3.
- PortHub: sync DEC-24 (still Open there) and the CT-18 v1.4 rows; bring DEC-65, CT-15 v1.4 and the newer schema into this repository.

### AI-047 · A7 demand and peak congestion: interface, cold-start baseline, model seam and feedback contract

| | |
| --- | --- |
| Source | AI-047 (backlog: "demand_forecast_slot rows (AGGREGATION); peak score per proposal"; criteria "Slots written with method AGGREGATION and NULL model version", "Scores within 0–1", "Peak score matches hand computation on fixtures") · AI-007 task decision · DEC-07 · DEC-24 (`demand_slot_minutes`) · `schema.sql` `chk_dfs_method`, `chk_dfs_values` · AI-070 (`resolve_champion`) · AI-074 |
| Owner | AI Team |
| Status | Proposed |
| Affects | AI-007 · AI-048 (calls it) · AI-100 · AI-102 (provides the model loader) |
| Decision | ______ |
| Proposed change | 2026-12-28 · AI-047 · (1) **Module** `part1/demand/`: `CongestionScorer.score(slot, context)` in [0, 1] and `DemandForecast.peak(windows or horizon)`. (2) **Baseline:** `min(1, expected_arrivals_in_slot / ACTIVE_berths)`; an empty slot scores 0; arrivals with no ACTIVE berth score 1. (3) **Counted statuses:** `PRELIMINARY_APPROVED`, `CUSTOMS_APPROVED`, `ENTRY_WINDOW_CONFIRMED`, `RECOMMENDATION_GENERATED`, `PLAN_CONFIRMED`. `SUBMITTED` and `NEEDS_REVISION` are read as a feature only. The request being assessed is left out. (4) **Slot of a call:** its `requested_eta`, moved to the nearest slot inside its confirmed window. A confirmed window holds only from `ENTRY_WINDOW_CONFIRMED` to `PLAN_CONFIRMED`, so a reopened request goes back to its ETA. (5) **Peak:** the highest score of the slots that overlap the feasible windows; NULL with no windows. (6) **Slot grid:** fixed in UTC, not tied to when a run starts, so a forecast and its outcome name the same slot; calls are read for the whole of the first and last slot, also outside the horizon. (7) **Model seam:** `resolve_scorer(connection, store, loader)` loads the `M3_DEMAND_FORECAST` CHAMPION. With no champion, no loader, a damaged artefact or a loader error, the baseline runs. If a model fails or gives an invalid value on any slot, the baseline gives every slot, so methods never mix; the event `demand_model_fallback` is logged as an error. (8) **Feedback contract** `common/demand_feedback.py`: `FeatureSnapshot` and `SlotOutcome`. Nothing writes them until CT-17 has the tables · Reason: no source gives these rules, and the owner decided the score will be a trained model · Evidence: `tests/unit/part1/demand/test_congestion.py`, `tests/unit/common/test_demand_feedback.py`, `tests/integration/test_part1_demand.py` on branch `feature/AI-047-demand-peak-congestion` · Impact: AI-048 writes `slot_rows` and the peak in the run's transaction · Awaiting: AI Team (owner); Marine Safety Officer for item 3 |

**Follow-ups:**

- AI Team: an overdue call (ETA before the first slot, no confirmed window) is not counted in any slot. Should it count in the first one?
- The scheduled `DEMAND_FORECAST` job (CT-08, CT-16) has no cadence in any document; it is not built here.
- AI-102 brings the LightGBM dependency, the artefact format and the loader. The realised-arrival history feature is read from `demand_slot_outcomes` once that table exists.
### AI-045 · A5 UKC with Barrass squat: formula, rule order, missing inputs, worst-case current and the berth check

| | |
| --- | --- |
| Source | AI-045 (backlog: "Depth feasibility for transit and berth"; outputs "UKC per step and berth; blocked steps with UKC limiting factor"; guidance "Use speed_limit_knots as worst-case speed (column note). Variant and coefficients reviewed by the domain reviewer"; criteria "Hand-computed cases reproduced", "Boundary at minimum UKC tested", "Domain reviewer sign-off recorded"; open question "Barrass variant (OD-16 / domain input)") · Architecture §7.6 · `schema.sql` (`navigation_channels`, `berths`, `berthing_requests`, `vessels`, `environment_forecast_points`, `blocked_periods`) · AI-044 task decision (`MIN_UKC_M` owned by AI-045; `resolve_limit`) · AI-043 task decision item 6 (no sea-level correction) · DEC-25 (zero margin) |
| Owner | AI Team |
| Status | Proposed |
| Affects | AI-048 (calls A5, chooses the channel, persists periods) · AI-051 / AI-055 / AI-056 (B2 berth check, once wired) · AI-046 · Backend Team (CT-18 rows) |
| Decision | ______ |
| Proposed change | 2026-12-26 · AI-045 · (1) **Module** `part1/ukc/` (pure): `assess_transit` (channel), `assess_berth` (one berth), `candidate_berths` and `assess_berths` (Part 1), `blocked_periods`, `squat_thresholds` (settings). (2) **Formula** (V in knots, metres otherwise; T = `arrival_draft`, Cb = `block_coefficient`, B = `beam`): H = ChartedDepth + Tide(t) + Surge(t); V = max(0, `speed_limit_knots` + V_head_current); F_B = [7.7 + 20(1 − Cb)²]·B; W_eff = min(W_channel, F_B); S = (B·T)/(W_eff·H); general squat = Cb·S^0.81·V^2.08/20; UKC(t) = H − T − Squat; feasible ⇔ UKC(t) ≥ `MIN_UKC_M` (equal passes; no tolerance, I-6; no margin, DEC-25). (3) **Rule order, first match wins:** 1. any input missing → configuration error (see item 5); 2. H/T < 1.1 or S > 0.25 → blocked, UKC (`MIN_UKC_M`) the limiting factor, reason `OUTSIDE_SQUAT_RANGE`; 3. Cb outside 0.5–0.85 → Cb·V²/50 with a warning; 4. S < 0.10 → Cb·V²/100; 5. H/T > 1.4 (and S ≥ 0.10) → Cb·V²/50 with a warning; 6. otherwise the general formula. This order gives deep water with a small S the /100 form, not /50. The six bounds are configuration (DEC-30 TR-26, CT-18 rows, both Proposed), never written in code. (4) **Current** (user's answer, 2026-12-26): `environment_forecast_points` has `current_speed` but no direction, and no channel heading exists, so every current counts as a head current: V = speed limit + current speed in knots (worst case, larger squat). (5) **Missing inputs** (user's answer, 2026-12-26): a missing or non-positive static particular (draft, Cb, beam, channel depth, width or speed limit, berth water depth, LOA for the candidate filter), a channel or berth `depth_datum` other than the tide datum, no `MIN_UKC_M` constraint type (or one not in a length unit), or no `MIN_UKC_M` row applying at a step raise `ConfigurationError` (CT-08 `CONFIGURATION_ERROR`). A missing tide, surge or (transit only) current reading blocks only that step, reason `MISSING_VALUE`, as A4 does. (6) **`MIN_UKC_M`** is read as A4 reads its limits (`part1.feasibility.resolve_limit`: active period, scope, strictest = highest). The transit uses no berth, so berth-scoped rows apply to it (conservative, as A4); the berth check uses its berth. (7) **Berth check** (static, no squat): BerthDepth + Tide(t) + Surge(t) − Draft ≥ `MIN_UKC_M`, Draft = `arrival_draft`, per step. (8) **Part 1 berths** (user's answer, 2026-12-26): candidates are berths that are `ACTIVE`, allowed for the requested terminal and with `max_vessel_loa` ≥ LOA; a step is blocked when no candidate passes (reason `NO_CANDIDATE_BERTH` with no candidate, `MISSING_VALUE` with a missing reading, otherwise `LIMIT_EXCEEDED`); each candidate's own results are returned. (9) **Blocked periods:** adjacent blocked steps of one check and one reason, `[first, last + step)`, limiting constraint type `MIN_UKC_M` (`blocked_periods.limiting_constraint_type_id`). (10) **Not modelled; assumed to be inside `MIN_UKC_M`:** heel, trim, water density and wave allowance. (11) **Not in AI-045** (user's answer, 2026-12-26): wiring the berth check into B2, CP-SAT and FIFO, and reading tide and surge in Part 2 (needs a forecast-run selection rule); the channel choice per request (no schema link; AI-048). Until the wiring, B2 does not enforce UKC and AI-055 stays not DONE (ruling of 2026-11-20). · Reason: the backlog leaves the Barrass variant to domain input (OD-16), and no document fixes the rule order, the bounds, the current, missing inputs or the berth check · Evidence: Rashwan's message with the formula, in the user's message of 2026-12-26: "H = ChartedDepth + Tide(t) + Surge(t) · V = max(0, V_speed_limit + V_head_current) · F_B = [7.7 + 20(1 - Cb)^2] * B · W_eff = min(W_channel, F_B) · S = (B*T) / (W_eff * H) · General squat = Cb * S^0.81 * V^2.08 / 20 · UKC(t) = H - T - Squat · Feasible <=> UKC(t) >= MIN_UKC_M", with the rule order 1 to 6 and the bounds 1.1, 1.4, 0.10, 0.25, 0.5 and 0.85 as in items (2) and (3), and "Heel, trim, water density and wave allowance are assumed to be inside MIN_UKC_M"; the user's answers of 2026-12-26 for items (4), (5), (8) and (11); `part1/ukc/`; `tests/unit/part1/ukc/` (hand-computed cases in `tests/fixtures/a5/SYNTHETIC_a5_hand_cases.json`, including Cb 0.8, V 8, B 48, T 14, W 300, H 17 → F_B 408, W_eff 300, S ≈ 0.132, squat ≈ 0.59 m, UKC ≈ 2.41 m) on branch `feature/AI-045-a5-ukc-barrass-squat` · Impact: AI-048, AI-051, AI-055, AI-056, Backend Team (CT-18 seeding) · Awaiting: **Marine Safety Officer / domain reviewer** (formula, coefficients, rule order and bounds: AI-045 criterion 3, needs the reviewer's name and sign-off date); AI Team (owner) |

**Follow-ups (open):**

- Domain reviewer sign-off (AI-045 criterion 3): name and date. AI-045 is not DONE without it.
- Wire the berth check into B2 (pre-solve and every option), CP-SAT and FIFO, with tide and surge in Part 2 and a forecast-run selection rule (AI Team); then enable `test_b2_rejects_a_berth_that_fails_min_ukc_via_ai_045`.
- Channel choice per request (AI-048).
- A current-direction source, if the worst-case head current proves too strict.
- Real `MIN_UKC_M` rows (DEC-30 TR-10, DEFERRED; Marine Safety Officer through CT-25).

### AI-048 · Part 1 run: channel choice, half-hour steps, usable steps, missing data, discarded and manual runs

| | |
| --- | --- |
| Source | AI-048 (backlog: "Discard if the request is no longer CUSTOMS_APPROVED; retry technical failures up to 3; write results in one transaction") · UML 2.10 · architecture §7.5, §7.6, §7.9 · DEC-07 · DEC-08 · DEC-24 (follow-up: hourly values at 30-minute steps) · CT-08 §7 · CT-09 · CT-14 · AI-043 item 4 · AI-044 and AI-045 follow-ups left to AI-048 · `schema.sql` (`navigation_channels`, `blocked_periods`, `part1_runs`) |
| Owner | AI Team |
| Status | Proposed |
| Affects | AI-049 · AI-080 · AI-090 · Backend Team · Frontend Team (P-37) |
| Decision | ______ |
| Proposed change | 2026-12-30 · AI-048 · (D1) **Channel:** requests have no link to a channel, so every active `navigation_channels` row must pass the transit check; no active channel is `CONFIGURATION_ERROR`. (D2) **Hourly values at the steps:** wind, gust, visibility, waves, current and tide are interpolated linearly at each mark, only between samples at most `part1_max_interpolation_gap_minutes` apart, as AI-043 item 4 does for surge; otherwise the reading is missing. Nothing is extrapolated. (D3) **Usable step:** a step is the time between two neighbouring marks, and is usable only when every check passes at both ends, with one same berth passing at both. A window is a run of usable steps of at least `part1_min_window_minutes`; a shorter free stretch is neither a window nor a blocked period. (D4) **Missing data and no window:** the outcome is `ENV_DATA_UNAVAILABLE`, without a proposal, when limits alone would leave a window; otherwise `NO_FEASIBLE_WINDOW`. (D5) **Missing-data periods** are stored in `blocked_periods` under the limit that could not be checked, separate from exceeded periods; the table has no reason column, so only the `part1_run_assessed` log line tells them apart. A channel and a berth failing together give one `MIN_UKC_M` period. (D6) **Discarded run:** a request that is not `CUSTOMS_APPROVED`, at the start or when the result is written, ends the run as FAILED / `PRECONDITION_FAILED`, never retried, with nothing written. The second check takes a shared lock (`FOR SHARE`) until commit. (D7) **Manual run:** a `MANUAL_DATA` job's run must be `MANUAL`, `SUCCESS` and of the same request, otherwise `PRECONDITION_FAILED`. No provider is asked and no age limit applies; hours it does not cover are missing. (8) **Grid:** fixed UTC marks from the first at or after now to the last inside `part1_assessment_horizon_hours`. (9) **REPLACED:** the worker never sets it (DEC-08); its C-06 names the new proposal · Reason: no document settles these points, and the backlog and DEC-24 leave some of them to AI-048 · Evidence: `part1/run/`; `tests/unit/part1/run/`; `tests/integration/test_part1_run.py` on branch `feature/AI-048-part1-run-orchestrator` · Impact: windows can only be fewer or shorter than with a looser reading; a port with a second, shallow active channel would block deep vessels (D1) · Awaiting: AI Team (owner); Marine Safety Officer for D1 to D4 |
| Approval | None yet as the team decision. The user approved the AI-048 plan, including D1 to D7, on 2026-12-30. |

**Follow-ups (open):**

- Backend Team: a reason column on `blocked_periods` (D5), and how a discarded run is shown to staff (D6).
- Backend Team and Marine Safety Officer: windows cover the horizon from now, whatever the `requested_eta`, so a vessel due after the horizon gets windows before its ETA. Is that intended?
- Clearance is checked for the entry only, not for the stay at the berth at a later low tide (B2, AI-045 follow-up).
- Gust and visibility are read but not checked: no constraint code for them is seeded (AI-009 criterion 1).
- AI-090: the Part 1 worker needs `AI_ARTIFACT_DIR`, and `run_worker(definition(env), …)` as its start command.
