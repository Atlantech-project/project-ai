# SETUP-gitleaks-ct18-rows · Gitleaks false positive on the CT-18 Proposed change row
| Field | Value |
|---|---|
| Status | IN REVIEW (checked; DONE when its PR merges) |
| Owner | AI Team |
| Branch | feature/SETUP-gitleaks-ct18-rows-v2 (from `origin/develop` `5ed4e0a`) |
| Plan | given in full by the user in the session of 2026-12-07 · approval: "I approve this plan and APPLY CHANGES (Rashwan, AI Team, 2026-12-07) once your checks pass"; redo approved as "Option 1" the same day |
| Updated | 2026-12-07 |

Setup task, not in the official backlog; the user confirmed it and named it on 2026-12-07.

## Summary of the change

- `.gitleaks.toml`: one allowlist, modelled on the AI-009 entry. It applies to rule `generic-api-key` and path `^docs/ref/ATLANTECH_Contracts\.md$`, with `regexTarget = "match"`. Its one regex allows only the exact five CT-18 §4 setting names `part1_assessment_horizon_hours`, `part1_time_step_minutes`, `part1_min_window_minutes`, `demand_slot_minutes` and `weather_pull_hours`, each only in the form the row uses. Default rules are unchanged.
- `docs/tasks/status/AI-016.md`: justification and verification under "Secret-scan allowlist: CT-18 rows".
- This record and its `WORK_STATUS.md` row.
- Not changed: `ci.yml`, `docs/ref/ATLANTECH_Contracts.md`, `docs/ref/ATLANTECH_Decisions.md`, any history. No rebase, no force-push.

## Why

The `secret-scan` job of PRs #81 to #86 fails on `docs/ref/ATLANTECH_Contracts.md:1192`, in commits `4f9a7bc` (DEC-24), `41321fb` (DEC-26) and `ff4d602` (DEC-27). The flagged value is a setting name that CT-18 §4 fixes. See AI-016 for the full justification.

## First attempt (closed)

PR #87 (branch `feature/SETUP-gitleaks-ct18-rows`, commit `6eb6628`) quoted the matched text in AI-016, a file outside the allowlist, and CI flagged it twice. The local check had swapped in the new config but hadn't fetched the new commit. On 2026-12-07 the user approved closing #87, deleting that branch, and redoing the change here. These records don't quote the matched text. This time the scan ran on the actual commit, both before the push and after it.

## Verification (actual commands and results)

The full detail is in AI-016, "Secret-scan allowlist: CT-18 rows".

- **Binary:** Gitleaks 8.30.1, the Linux x64 archive. Its SHA-256 matches the `ci.yml` pin `551f6fc8…3f2470eb`, and it ran in a Linux container.
- **Refs:** a fresh clone of `origin` (all branches) plus the local `feature/AI-021-tidal-constants` (`a8a96f3`, not on `origin`) and this branch's commit.
- **Before (`develop` config):** 3 findings, all the CT-18 row.
- **After:** the CI command `gitleaks git --redact --exit-code 1 --log-opts="--all" .`: "no leaks found", exit 0. It was run before the push and on the pushed commit fetched back from `origin`.
- **Secret not hidden:** test strings in a throwaway directory, deleted afterwards. A random value, the name with a suffix, `api_key` values, a GitHub token, and the allowed match in other files were all still flagged. The control line was flagged without the new entry and not flagged with it.
- **Not applicable:** pytest, ruff and mypy. No Python changed.
- `git diff --check`: exit 0.

## After merge (user's step 5)

On PRs #81 to #86, in stack order, take in `develop` by merge ("Update branch", or a merge of `origin/develop` into each branch). Don't change their content. Then confirm `ci-ok` and `secret-scan` are green on each.
