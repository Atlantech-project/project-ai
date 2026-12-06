# SETUP-dec64-c222-alignment · EDI parser aligned with CT-12 v1.2 (C222 rule, placeholders) and docs/ref sync
| Field | Value |
|---|---|
| Status | IN REVIEW (reviewed and tested; DONE when its PR merges) |
| Owner | AI Team |
| Branch | feature/SETUP-dec64-c222-alignment (from `develop` `bf4aec8`) |
| Plan | docs/superpowers/plans/2026-12-06-setup-dec64-c222-alignment.md (local, git-ignored) · approval: given by the user in the session of 2026-12-06 ("Approved with D1-D5 as recommended"), D3c later deferred by the user |
| Updated | 2026-12-06 |

Setup task, not in the official backlog; requested and named by the user on 2026-12-06.

## Summary of the change

- `edi/mapping.py`: `PLACEHOLDERS` (`UNKNOWN`, `UNK`, `N/A`, `NA`, `NIL`, `NONE`, `TBA`, `TBN`, `TBD`), `clean`, `is_valid_imo`, `imo_from_c222`, `call_sign_from_c222`, `CALL_SIGN_QUALIFIERS` (`103`, `CALLSIGN`). Trimming and upper-casing match the Backend's PHP `trim` and `strtoupper` (ASCII whitespace and NUL, ASCII letters). `voyage` uses `clean` and keeps the value as written.
- `edi/parser.py` `_vessel`: a valid IMO, else a call sign, else neither; the name is always read (D1).
- `edi/rules/checks.py`: `IMO_MISMATCH` only when an IMO was read; comments for `CALL_SIGN_MISMATCH` (CT-12 v1.2) and R12 (corrections only).
- `edi/records.py`, `edi/commit.py`, `edi/README.md`: wording for CT-12 v1.2; the README also states the correction-path behaviour (no IMO in a payload is not compared; a corrected call sign is checked as typed).
- Corpus 04 and 14 (`.edi`, `.expected.json`): IMO `9123456` (invalid check digit) → `9123453` (D2).
- Tests: `tests/unit/edi/test_mapping.py`, `test_rules.py`, `test_commit.py`, `test_corpus_parse.py`, `tests/integration/test_edi_call_sign.py`.
- `docs/ref/ATLANTECH_Decisions.md`: shared part byte-identical with PortHub `50a546e` up to and including `## AI task decisions` (D3a); AI-031 item (4) edited and a follow-up added (D5); AI-065 `ONWARD_BAPLIE_ETA` change folded in as approved by the user for the AI Team, 2026-12-06, its Proposed row removed, and a note that CT-11 is now Approved in PortHub (D4).
- `docs/ref/ATLANTECH_Contracts.md`: CT-11, CT-12, CT-15 entries and summary rows equal to PortHub `50a546e` (D3b); our two Proposed rows removed.

**Deviation (user decision, 2026-12-06): D3c deferred.** Copying `table-ownership.md` v1.2 broke `test_worker_accounts[EDI]` (2 tests): the test database's grants come from the pinned `docs/ref/db/schema.sql` (PortHub `d55a263`, `r_edi` UPDATE `call_sign, flag_state`). The user chose to keep our v1.1 copy and move it with the `schema.sql` re-pin task; the edits it forced to `common/db/rights.py`, `tests/unit/common/db/test_rights.py`, `tests/integration/test_db_layer.py` and `common/db/repository.py` were put back to their committed content. Until that task, `docs/ref/ai-payloads/table-ownership.md` says v1.1 while the CT-15 entry says v1.2.

## Verification (actual commands and results)

- Baseline before Task 1: `pytest -m "not integration"` 1941 passed, 50 skipped.
- TDD: Task 1/2 tests failed first (68 failed: missing helpers); Task 3 tests failed first (13 failed: IMO compared when none read); the review's parity tests failed first (12 failed). Corpus 04/14 failed under the new rule until their IMO became `9123453`. The new integration test and the three correction-path/qualifier pinning tests were written after the behaviour existed, so they were not seen failing first.
- Final run, after the review fixes: `ruff check` passed; `ruff format --check` 282 files formatted; `mypy` no issues (179 files); `git diff --check` exit 0.
- Final full suite, `mysql:8.4` on 13306 and `redis:7.4` on 16379, the CI variables including `AI_*`, `ATLANTECH_REQUIRE_SERVICES=1`: `pytest --cov` exit 0, 2549 passed, 51 skipped, 1 xfailed, coverage 98%; no test skipped for missing services.
- Earlier runs, for the record: without the `AI_*` variables 8 `test_port_settings` tests failed ("AI_* variables not configured", environment only); with `table-ownership.md` v1.2 the 2 `test_worker_accounts[EDI]` tests failed (see Deviation); after the deferral, 2531 passed.

## Review findings (resolved / unresolved / deferred)

Local review in this session: a reviewer subagent (Superpowers `requesting-code-review`), each finding verified against the code (`receiving-code-review`). No Critical or Important findings.

- **Resolved, Minor 1 (Unicode parity):** Python `strip()`/`upper()` are Unicode-aware, PHP's are not (`ßAB` read as `SSAB`, no-break spaces trimmed). Reproduced, then fixed in `edi/mapping.py` (`_PHP_TRIM`, `_ASCII_UPPER`, `_trim_upper`) with failing-first tests.
- **Resolved, Minor 2 (correction path, null IMO no longer an ERROR):** follows CT-12 v1.2; pinned by `test_corrected_payload_without_imo_is_not_compared` and stated in the README.
- **Resolved, Minor 3 (corrected call sign not placeholder-filtered):** matches R12 "checked as typed"; pinned by `test_corrected_call_sign_is_checked_as_typed` and stated in the README.
- **Resolved, Minor 4 (AI-065 sentence "CT-11 stays Proposed v1.2"):** note added that CT-11 v1.2 and v1.3 are now Approved in PortHub.
- **Resolved, Minor 6 (valid IMO under 1131 `103`, rules level):** `test_valid_imo_under_qualifier_103_is_still_compared`.
- **Not changed, Minor 5:** the WORK_STATUS row and status record of SETUP-dec64-baplie-call-sign-voyage still say IN REVIEW although PR #79 merged (`bf4aec8`); another task's records, left as a follow-up.

## Remote PR review

Has not occurred: the branch is not on the remote and no PR exists yet (checked 2026-12-06 through the public GitHub API; `gh` is not installed). The only workflow is CI (`.github/workflows/ci.yml`); no review integration is configured. Only the local review above has been done.

## Contract / decision items

- CT-11 v1.3, CT-12 v1.2, CT-15 v1.2: Approved in PortHub (AI Team approval recorded through the merge of PortHub #89 by `mostafa-rashwan`, PR #90; no review comment); copied as they are.
- DEC-61 to DEC-64 and the rest of the shared Decisions part: copied from PortHub.
- AI-031 item (4): edited in place (the entry stays Proposed for items 1–9).
- AI-065: the `ONWARD_BAPLIE_ETA` change approved by the user, for the AI Team (decision owner), 2026-12-06, in this session.
- No new `DEC-`/`CT-` IDs; no logs.

## Blockers and follow-ups

- No publish blocker known.
- QA Team (CT-24): PortHub corpus case 04 uses IMO `9123456` (invalid check digit); `CALL_SIGN_MISMATCH` not yet in CT-24. To be reported by the user.
- Separate sync task: `schema.sql` re-pin (PortHub `50a546e`) with `table-ownership.md` v1.2, `rights.py`, `test_rights.py`, the `test_db_layer` exclusion and the `repository.py` docstring; and the CT-07, CT-08, CT-09, CT-10, CT-18 drift.
- Records of SETUP-dec64-baplie-call-sign-voyage to be set DONE (PR #79 merged).
- AI Team owes `run_stale_after_seconds` (CT-18).
- No real BAPLIE file in the workspace: the real-format tests use the C222 forms the Backend reports from 14 public samples.
