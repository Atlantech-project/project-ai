# SETUP-dec64-baplie-call-sign-voyage · DEC-64 in the EDI worker: no `vessels.call_sign` write, call-sign WARNING, voyage numbers in `staged_payload` (setup task, not in the backlog)

| Field | Value |
|---|---|
| Status | IN REVIEW (reviewed and tested; published after `APPLY CHANGES`; DONE when its PR merges) |
| Owner | AI Team |
| Branch | `feature/SETUP-dec64-baplie-call-sign-voyage` (from `develop` at `6fb26c4`) |
| Plan | presented in the planning conversation of 2026-12-06 (no plan file) · approval: the user's explicit reply in that conversation, "approved … Plan is approved. Proceed with parts 2 and 3", with decisions 1–4 below; verified in `/atlantech-review-and-publish`, 2026-12-06 |
| Updated | 2026-12-06 |

Changes the behaviour of AI-030, AI-031 and AI-032 (all DONE) after the Backend Team's DEC-64 update. Not in the backlog; confirmed by the user as a SETUP task on 2026-12-06.

## User decisions (2026-12-06)
1. `docs/inbox/` and four untracked `reports/*.md` stay untracked and are never staged.
2. Branch `feature/SETUP-dec64-baplie-call-sign-voyage` from `develop`.
3. R12 (`MALFORMED_CALL_SIGN`, call sign over 10 characters) is kept as is.
4. The parser does not read a call sign from the file until the Backend gives its C222 rule; `CALL_SIGN_MISMATCH` comes only from staff corrections for now.

## Summary of the change
- **No `vessels.call_sign` write:** `edi/commit.py` no longer fills it, so `result_detail.vessel_fields_filled` is `[]`; `WorkerRepository.fill_vessel_nulls` refuses `call_sign` (`WriteRefused`) although the pinned CT-15 v1.1 grant still lists it. `edi/job.py` still calls `fill_vessel_nulls` when a plan has fills; none has today.
- **Call-sign WARNING:** `Reference.vessel_call_sign` (from `FileContext`) and the WARNING `CALL_SIGN_MISMATCH` (proposed code) when the call sign differs from the registered one, ignoring case and extra spaces. No comparison when either is missing or the correction is blank.
- **Voyage numbers:** `ParsedVessel.voyage_number` (header `TDT+20` 8028) and `loading_voyage_numbers` (header `RFF+VON`, before the first container, file order), as written, placeholder `UNKNOWN` dropped in any case (`edi/mapping.py`: `VOYAGE_ELEMENT`, `LOADING_VOYAGE_QUALIFIER`, `VOYAGE_PLACEHOLDERS`, `voyage()`). Written to `staged_payload.vessel`; `edi/rules/staged.py` reads them back (missing keys → `null` / `[]`; a wrong JSON type is dropped, not reported). `format_version` stays `1.0`.
- **Records:** `Proposed change` rows in CT-12 and CT-15 (`docs/ref/ATLANTECH_Contracts.md`) and under the AI-065 task decision (`ONWARD_BAPLIE_ETA`, `docs/ref/ATLANTECH_Decisions.md`); `edi/README.md`.

## Files
- Code: `edi/commit.py`, `edi/mapping.py`, `edi/parser.py`, `edi/records.py`, `edi/rules/checks.py`, `edi/rules/staged.py`, `common/db/repository.py`, `edi/README.md`
- Tests: `tests/unit/edi/test_mapping.py`, `tests/unit/edi/test_rules.py`, `tests/unit/edi/test_commit.py`, `tests/unit/edi/expected_records.py`, `tests/integration/test_db_layer.py`, `tests/integration/test_edi_call_sign.py`
- Records: `docs/ref/ATLANTECH_Contracts.md`, `docs/ref/ATLANTECH_Decisions.md`, this file, `docs/tasks/WORK_STATUS.md`

## Prerequisites and dependencies
- AI-030, AI-031, AI-032: DONE (merged into `develop`).
- DEC-64: Closed on PortHub PR #85 (`docs/DEC-64-baplie-voyage-match`, head `97a2ccb`), **not merged into PortHub `main`** on 2026-12-06 (latest there: DEC-63). Its text is not copied into the shared part of `ATLANTECH_Decisions.md` until it merges (PortHub sync rule).
- CT-12 v1.2 and CT-15 v1.2: PortHub PR #88 (`feature/DEC-64-contracts`, head `8e784dc`), not merged; marked there "Approved v1.2 … AI Team review pending". Proposed here.
- Backend: the C222 rule for the call sign, and the full placeholder list.

## Contract / decision items
- CT-12: `Proposed change` row (v1.2, DEC-64), awaiting AI Team (reviewer) approval and the Backend's merge of PR #88.
- CT-15: `Proposed change` row (v1.2), same; re-pin follow-up listed in the row.
- AI-065 task decision: `Proposed change` row (I6 loses `ONWARD_BAPLIE_ETA`), awaiting AI Team; CT-11 name for the Backend Team.
- CT-24: `CALL_SIGN_MISMATCH` to be listed (QA Team).
- D.17A vs CT-12 (FR-BQ-05, AI-023, AI-030): analysed in the session, no document changed; FRD v3 is not in this repository.

## References inspected
- Read: `edi/commit.py`, `edi/records.py`, `edi/parser.py`, `edi/mapping.py` (all), `edi/job.py` (parts), `edi/rules/checks.py` and `edi/rules/staged.py` (parts), `common/db/repository.py` and `common/db/rights.py` (parts), the affected tests.
- Read sections: `docs/ref/ATLANTECH_Contracts.md` CT-12 and CT-15 headers and the `vessels` rule; `docs/ref/ATLANTECH_Decisions.md` DEC-29 G-01 and AI-065; backlog AI-023 and AI-030; status records AI-023 and AI-030 (grep).
- PortHub (fetched 2026-12-06): diffs of PR #85, PR #88 (Contracts, `table-ownership.md`, `schema.sql`, OpenAPI by grep) and PR #86 (no overlap).
- Missing: `ATLANTECH_FRD_v3` (FR-BQ-05).

## Verification (actual, 2026-12-06)
- TDD: the new unit tests failed first at collection (`TypeError` for `voyage_number` and `vessel_call_sign`), then passed.
- `pytest tests/unit/edi`: 260 passed, 2 skipped (undefined stowage bounds, existing).
- `pytest -m "not integration"`: 1939 passed, 50 skipped (baseline before the change: 1913 passed, 50 skipped).
- Full suite with `mysql:8.4` (8.4.13) and `redis:7.4` containers on ports 13306 / 16379, CI variables, `ATLANTECH_REQUIRE_SERVICES=1`: `pytest --cov` exit 0, 2445 passed, 51 skipped, 1 xfailed; no test skipped for missing services (the extra skip is the existing SIGTERM-on-Windows one). Coverage 98% total; no uncovered line is in a changed hunk.
- `ruff check` exit 0; `ruff format --check` 280 files formatted; `mypy` no issues (179 files).
- After the review fix (blank call sign): the new parameter case failed first, then `pytest tests/unit/edi` 262 passed, 2 skipped; full suite with the same services and `ATLANTECH_REQUIRE_SERVICES=1`: exit 0, 2447 passed, 51 skipped, 1 xfailed, no test skipped for missing services, coverage 98%; `ruff check` exit 0; `ruff format --check` 281 files formatted; `mypy` no issues (179 files).

## Review findings
Local review in `/atlantech-review-and-publish` (2026-12-06): a code-reviewer subagent dispatched through `superpowers:requesting-code-review`, each finding verified in the code (`superpowers:receiving-code-review`). Verdict: ready; no Critical or Important findings.
- **Resolved (Minor 1):** a correction whose call sign is only spaces gave `CALL_SIGN_MISMATCH` with a blank value, unlike an empty one. Fixed in `edi/rules/checks.py` (a blank call sign is not compared); test case `"   "` and `""` added to `test_corrected_call_sign_that_matches_or_is_absent_is_silent`.
- **Declined (Minor 2):** the message says "Call sign in BAPLIE file" although the value comes only from corrections for now. Kept: the same wording is used by `VESSEL_NAME_MISMATCH` on corrections, and the file becomes the source once the Backend's C222 rule arrives.
- **Declined (Minor 3):** the `fill_vessel_nulls` refusal has no unit test without MySQL. `WorkerRepository` needs a real `WorkerConnection`; the refusal is covered by `tests/integration/test_db_layer.py::test_call_sign_is_never_filled`, which CI runs with `ATLANTECH_REQUIRE_SERVICES=1`.
- Scope at the content level: every hunk belongs to the approved plan; no unrelated change.

## Remote PR review
Has not occurred: the branch is not on `origin` and no PR exists yet; `gh` is not signed in on this machine, and `.github/workflows/` holds only `ci.yml` (no review integration). Only the local review above has been done; the remote review should happen once the PR is open.

## Open questions / follow-ups
- Backend: the C222 rule (which 1131 / 3055 values mark a call sign versus an IMO). Until then a file with a call sign in C222 component 0 is read as the IMO and gets `IMO_MISMATCH`.
- Backend: the full voyage placeholder list.
- After PR #88 merges and the AI Team approves: re-pin `table-ownership.md`, `schema.sql`, `common/db/tables.py`; drop `call_sign` from `common/db/rights.py`; remove the `vessels.call_sign` exclusion in `tests/integration/test_db_layer.py`; fold the CT-12 / CT-15 rows into v1.2.
- After PR #85 merges: copy DEC-64 and the G-01 narrowing into the shared part of `ATLANTECH_Decisions.md`.
- D.17A: Leads Council to record the narrowing; FR-BQ-05 owner; AI-023 backlog title; `Master_Context.md`, `ATLANTECH_AI_ARCHITECTURE.md`, `UML_Context.md` owners; the repository `README.md` (AI Team).
- The Backend reply is drafted in the session, not sent.
