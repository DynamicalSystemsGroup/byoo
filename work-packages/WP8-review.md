# WP8: Review report (acceptance review for TQ1, against the whole WP8 scope)

| | |
|---|---|
| **Scope of work** | `work-packages/WP8-scope-of-work.md`; amended by the rows of `work-packages/WP8-decisions.md`. TQ1 answers `work-packages/WP8-TQ1-audit.md` |
| **Scope approval verified** | `WP8-decisions.md`, Tue 22 Dec 2026, 06:12: the ACE's approval under the chief engineer's mandate, quoting the draft `78fa3c0c`, with OD1 to OD5 and defaults 1 to 9 (default 6 relaxed). Amendments: 06:37, 07:19, 10:08, 10:41, 10:46, 11:06 (W-A to W-A3); 23 Dec 16:12 (W-A4); 24 Dec 06:59 (CI1, CI into the gate); 07:57 (TQ1 and the no-new-literal rule); 10:31 (CI1-M); 11:23 (Linux CI on gate trees); 12:50 (TQ1 sized, two tiers); 12:56 (the pruning, the chief engineer's choice quoted verbatim); 13:38 (CI1-W); 17:23 (CI1-S); 18:08 (CI1-V); 19:30 (class 1 re-cut); 21:20 (class 2 bounded); 21:58 (U4b) |
| **Work reviewed** | `origin/dev` at `acd7b9a3` (Fri 25 Dec 2026, 13:46). TQ1's last unit merged at gate61 (`4b4ef828`); its records head `529cdac4` is the last head with a finished CI run that holds all of TQ1 and nothing of Mission 2 |
| **Reviewer** | A fresh-context reviewer. Review only: nothing was fixed |
| **Supervisor (accepts)** | The ACE, under the mandate (`mzargham` accountable); the chief engineer accepts by merging the milestone PR that carries WP8 (M4) |
| **Acceptance record** | Verbal, quoted with the time in `WP8-decisions.md`, on this review |

**How the checklist was built.** The scope's own IDs (D-1 to D-9, R-1 to R-16, the good-enough items, the non-goals) are checked first. TQ1 and CI1 were added by decision rows and have no IDs in the scope, so their items are named by the row that set them (for example "TQ 12:56"). The documentation and release half of WP8 (W-A to W-D, W-B2, W-C1, W-C3) merged before TQ1 and is checked here because it falls under the same scope.

**Commands run** (all in a detached scratch worktree of `origin/dev` at `acd7b9a3`, except the probes and mutants, which ran in a second scratch worktree and were reverted after each run):

- `uv run --frozen --all-packages pytest --collect-only -q`: **27,413 tests collected** (27,416 ids with SCAT's root-imported cases).
- `BYOO_FULL=1 uv run --frozen --all-packages pytest -q tests/guide tests/release tests/support tests/architecture tests/close -rs`: **1 failed, 514 passed, 3 skipped** in 101 s. The failure is `tests/close/test_d8_close_lists.py::test_every_decisions_file_is_pointed_to` (`MISSION-2-decisions.md`), a Mission 2 record, not WP8 (G-3). Skips: the two disposable-form tests (no running form named) and one Linux-only own-peak case.
- `./scripts/check.sh --scat`: **5759 passed, 26 skipped, total 5785 equals the baseline**; SCAT lint and format passed; rc 0.
- Serial single-file runs: the pin files, the support kit (`test_budgets.py`, `test_child.py`) and `test_signoff_status_and_trial.py` (42 passed).
- CI: `gh run list --branch dev` and `gh run view` (runs cited per item).
- No other suite-sized run: the machine's load reached the cap (25) during the review, and at the coordinator's instruction the full suite is cited from CI, not re-run.

## Deliverables

| ID | Verdict | Evidence |
|---|---|---|
| D-1 | met (home differs) | `docs/guide/heavy.md`, `light.md` (W-B2) and `agentic.md` (WP6b-2's B5, per the WP6b-2 scope). They live in `docs/guide/`, not `docs/guide/getting-started/` (default 1) (O-5) |
| D-2 | met | `docs/guide/user.md`; `tests/guide/test_guide_user.py` passed |
| D-3 | met | `docs/reference/{README,generic,scat,ant}.md`, `docs/reference/generate.py`; `tests/guide/test_reference.py` and `test_reference_commands_run.py` passed |
| D-4 | met (by WP7 U3) | `docs/guide/author.md`. WP7's approved scope (23 Dec 20:58) took W-C2 into WP7 U3; `tests/guide/test_author_coverage.py` passed |
| D-5 | met | `docs/guide/operator.md`; `tests/guide/test_guide_operator.py` passed (its disposable-form case skipped, O-6) |
| D-6 | met | `tests/guide/` (9 files), passed as above |
| D-7 | met | `tests/release/` (`test_declared_imports.py`, `test_licences.py`, `test_build_install.py`, `test_sdist_contents.py`) passed under `BYOO_FULL=1`; the build-and-install test ran (it was not among the 3 skips) |
| D-8 | met | `docs/release/readiness.md` (checked at `820bb896`, 23 Dec) and `docs/release/runbook.md`; every publishing step reads "The chief engineer's act: not run" (runbook steps 5 to 8) |
| D-9 | partly met | This review exists. **No glossary block**: `glossary.yaml` has none of the proposed terms, though "getting-started path", "release set" and "release runbook" are used in `docs/guide/README.md` and `docs/release/` (default 7) (G-4). The versions are listed in `docs/guide/README.md` (0.1.0 each), but no hand-off to WP6e's last pass took place (G-1) |

## Requirements

| ID | Verdict | Evidence |
|---|---|---|
| R-1 | met | Three paths; hosted form of the light path run in-process by `test_guide_getting_started.py` (`hosted("ant", ...)`), passed |
| R-2 | met on a stated reading | Each path's commands and stated results are played and asserted, and passed. **Probe:** `  name: ant` changed to `  name: antx` in a scratch copy of `light.md` fails with "the result shows '  name: antx', which did not appear". The test against the running docker disposable form skips unless `BYOO_GUIDE_DISPOSABLE` names one, so the hosted path's run in CI is the in-process service (O-6) |
| R-3 | met | `test_the_{heavy,light}_path_reads_the_attributes_and_names_every_key` passed |
| R-4 | met | `tests/guide/test_guide_links.py` passed (planted-fault cases included) |
| R-5 | met | `docs/guide/README.md`, "Who is given what", one row per persona P1 to P5 |
| R-6 | met | `tests/guide/test_reference.py` passed (coverage both ways, two runs byte-equal, committed equals fresh) |
| R-7 | met | `tests/guide/test_author_coverage.py` passed |
| R-8 | met | `tests/guide/test_guide_operator.py` passed (backup, restore and compare) |
| R-9 | met | `test_guide_links.py::private_hits` (private names, home paths, the ant-rdf commit) passed. `dsg-ant-private` was not opened |
| R-10 | met | `test_declared_imports.py` passed. **Probe:** `import httpx` planted in `packages/ant-entry/src/ant_entry/cases.py` fails it (1 failed, 2 passed) |
| R-11 | met | `test_licences.py` passed |
| R-12 | met | `test_build_install.py` passed under `BYOO_FULL=1` |
| R-13 | met for TQ1's gates | Every TQ1 gate tree green on Linux: ci/gate48, 51b, 52, 53b, 54, 55, 55b, 57b, 59b, 60, 61 (`success`). ci/gate56 failed and was replaced by gate57b. Dev at `529cdac4`: run 51789256369, every job `success`. The gate61 merge message records macOS green in every shard, SCAT 5,759 and 26. **Dev's head is red now** for a Mission 2 record (G-3) |
| R-14 | met | `git tag --list` is empty; the runbook marks every publishing step "not run" |
| R-15 | **not met** | No W-E: WP6e has not run its last pass. It moved to Mission 2 (OD-1, `MISSION-2-decisions.md`, 25 Dec 09:51), and no WP8 row disposes of W-E or R-15. WP7's scope still lists W-E as "Remaining, WP8's own" (G-1) |
| R-16 | met, as amended | TQ1's merges change `tests/**`, plus `pyproject.toml`'s `pythonpath` (approved 12:50) and the ledger lines in `future-work.md`, `docs/ant/alignment.md`, `docs/domain-rules.md` and `WP6f-review.md` (U2c; approved 12:50). The scope's "never edited by WP8" list (tests outside `tests/guide` and `tests/release`, `scripts/`, `.github/`) is superseded by the 07:57, 11:23, 12:50 and 17:23 rows. Outside both: see "Outside the scope" |

## TQ1 and CI1 (the amendment rows)

| Row | Item | Verdict | Evidence |
|---|---|---|---|
| 07:57 | Audit by class, with counts, examples, a fixture or constant per class, and a guard | met | `WP8-TQ1-audit.md`, classes 1 to 7 and 2b, guards and mutants named |
| 07:57, 12:50 | Rule for new tests in `tests/README.md` | met, with stale lines | `tests/README.md`, rules 1 to 9. It still calls `pins.py` "*Later*", though the file exists and four pin files use it (O-3). Rule 7 is not true at 9 sites (O-2) |
| 12:50 | Class 3: tests of the platform | met | `tests/support/platform_probes.py`; `test_domain_errors_kept.py` compares with `os_error_for`. **Mutants:** `load_domain` raising `ValueError` instead of the kept class: killed; raising an `OSError` with the wrong errno: killed |
| 12:50 | Class 4: state across files | met | `pythonpath` in `pyproject.toml`; `tests/test_no_state_at_import.py`. **Plants:** `sys.path.insert` at import in `tests/coupling/test_validate.py`: killed; `os.environ[...] =` at import: killed |
| 12:50, 13:38 | Class 6: machine thresholds | met for the audit's sites; residue | `tests/support/budgets.py`; the audit's 22 listed sites route through `budgets.seconds` (for example `test_oidc.py:401`, `test_check2_target_list.py:205`); `TIME_BOUND` is a base scaled by `budgets.seconds` (CI1-W). 9 bare wall-clock assertions remain that the audit's regex missed (O-2) |
| 12:50, 19:30 | Class 1: harness | met | `tests/support/child.py` (`run_child`, `WATCHER`); one `worker_cap` (in `pool_support.py`); no own watcher loop remains (the 3 `os._exit` hits outside support end a child, not watch it). Starts left outside are named with reasons in README rule 1. **Mutant:** `worker_cap` returning 64: killed |
| 12:50, 21:20 | Class 2: sizes | met | `tests/support/sizes.py`. **Mutant:** the codec's pre-size check `> limit` to `>= limit` (`forms.py:1100`, the audit's `forms.py:556` moved): killed by `test_codec_presize.py`. The shared-parts check at `forms.py:617` with `>=`: killed in `tests/surface` |
| 12:50 | Class 2b: expected sets from ledgers | met, two sites kept literal | `tests/support/ledgers.py`; FW, R6F-obs, AD and SCAT sets read from ledgers. **Mutants:** the FW row regex narrowed (`\[?` dropped): killed; one FW row deleted from `future-work.md`: killed. `test_trace.py:98-103` and `test_validate.py:65` keep range literals with a comment (frozen WP5c scope) where the brief said `table_ids` (O-4) |
| 12:50 | Class 7: pins | met | `tests/support/pins.py`; four pin files. **Mutants, all killed:** `_REPR` `[^"\\]` to `[^"]`, `[^'\\]` to `[^']`, the `\\.` escape dropped, the `b?` prefix dropped; `_HEX` `[1-9a-f]` to `[0-9a-f]`; `_MARKER` `[1-9]` to `[0-9]` and its length plus one; OIDC `LABEL` `{0,61}` to `{0,62}` |
| 12:56 | Pruning, as the chief engineer chose | met for F1, F2, F5 and F3; **F6 not pruned** | Families by the audit's own `families.py` over today's collection, against its run at `82307f98`: F1 9,061 to 4,993; F2 6,371 to 3,163; F5 4,811 to 1,298; F3 2,468 to 2,432 (U5f's 148 duplicates); **F6 2,493 to 2,531**; total 37,121 to 27,416 (projected about 19,500) (O-1). `SHARED_PARTS_SEEDS = 50` in `sizes.py` cites the 12:56 row |
| 12:56 | Guards of the prune | met | **F1:** `type(m) is not str` to `isinstance` at `assembly/domain.py:246`: killed in `tests/assembly`. **F2:** the formatter's escape skipped (`byoo/shown.py` `_escape`): killed by the pruned `test_echo_sites.py`. **Routing:** RR-29's place written raw (`{t.key!s}`): killed; RR-30's found text written raw: killed |
| 21:58 | U4b: children inherit the import roots | met | `tests/conftest.py::pytest_sessionstart`; `tests/support/test_child_inherits_import_roots.py`. **Mutant:** the `PYTHONPATH` line removed: killed |
| 06:59 to 18:08 | CI1 (H, G, R, T, P, M, N, W, S, V) | met | CI green on TQ1's final head (run 51789256369, 8 jobs `success`); `ci.yml` runs the shard matrix plus checks, SCAT and coverage (CI1-S); `tests/surface/test_layer_call_peak.py` (CI1-M); `test_signoff_status_and_trial.py` passed (CI1-V) |
| all | Per-unit guards (named mutant before and after; ids unchanged unless a prune says so) | not re-run per unit; recorded | Each gate merge message on dev records its unit's review (for example gate61: "G3 exactly 153 removed and 48 added ... 11 independent routing plants fail"). The sample of mutants above was re-run independently |

## Definition of good enough

| Item | Verdict | Evidence |
|---|---|---|
| R-1 to R-16 met, each with its check run and output kept here | not met | R-15 not met (G-1); everything else met as above |
| D-1 to D-5 handed to WP6e before its last pass, versions recorded; UC-5 judged there | **not met** | WP6e's last pass did not run in Mission 1 (OD-1, 25 Dec 09:51) (G-1) |
| After WP6e: documents revised, reference regenerated, R-2 to R-12 rerun (R-15) | **not met** | as above (G-1) |
| Every distribution builds, installs cleanly, passes, licences present (R-10 to R-12) | met | `tests/release` passed under `BYOO_FULL=1`; probe for R-10 caught |
| Runbook and licence reminder in `docs/release/`; nothing published | met | `docs/release/runbook.md`, `readiness.md`; no tags |
| The ACE has recorded its own `scripts/check.sh --full` at the final merge | **not met** | Not found in `WP8-decisions.md` or `driver-log.md`. The PM's gate61 verdict and Linux CI on `529cdac4` exist (G-2) |

## Outside the scope

- **Out-of-scope changes:** TQ1-U4 renamed the test module `scat_records.py` to `scat_stand_in.py` and followed the name in `docs/domain-rules.md`, `docs/rule-form/{circularity,classification,loader-facts}.md`, `docs/rule-form/scat_side.py`, one line of `glossary.yaml` and `work-packages/briefs/parent-differential/differential.py`: mechanical renames, no change of meaning.
- **Non-goals touched:** none found. No upload, tag, account or deploy (R-14). No change to `src/byoo/**` or a member's `src/**` in TQ1's merges (all non-test paths listed above). No site generator.

## Observations (not counted as failures)

- **O-1. The pruned suite is larger than the choice the chief engineer was shown.** He chose all four prunes for about 19,500 cases. The suite now has 27,416. Three reasons: (a) F6's pairs are a fixed list of named pairs (`tests/step/step_version_pairs.py`, `PAIRS`), not random seeds, so "100 random pairs" had nothing to cut. That finding is recorded only in `board.md` and `briefs/pm-handover.md` ("F6 has no random pairs (left whole)"), with no row in `WP8-decisions.md`. (b) The ACE's 25 Dec rulings (accepted cases are never pruned; a case that is the only one reaching a later check is kept; driver log, "Standing rules") keep more F1 and F2 cases than projected. (c) Tests were added by other packages since the audit. Each of these loses less than he accepted. He has not been told the result.
- **O-2. Rule 7 is not true at 9 sites in 7 files**, all from 23 Dec, all times reported by a child, which the audit's regex did not match: `test_codec_presize.py:77` (`< 2.0`), `test_git_timeout_hardening.py:383` (`< 1.4`, and `grew_mb < 80`), `test_git_timeout.py:439` (`0.9 < took < 6`), `test_readiness_lock.py:216` (`< 1.0`), `domain/test_shared_identity_cost.py:45` (`< 2`), `domain/test_worker_cap.py:499` (`< 60`), `support/test_pool_support.py:146` and `:170` (`< 30`, `< 15`).
- **O-3. `tests/README.md` is stale in two places:** the opening paragraph about helpers "marked *later*", and "*Later:* the pin tables (`tests/support/pins.py`, rule 8)".
- **O-4. Class 2b residue:** `tests/coupling/test_trace.py:98-103` (range sets and `len(ids) == 10 + 4 + 14 + 45`) and `tests/coupling/test_validate.py:65` keep literals with a reason in a comment. The U2c brief asked for `table_ids` where a record cannot carry a ledger. `tests/domain/test_locality_docs.py:107` keeps `== 32`.
- **O-5. The paths' home** is `docs/guide/{heavy,light,agentic}.md`, not `docs/guide/getting-started/` as default 1 says. The user's set lists them and the tests read them there.
- **O-6. The docker disposable form is never run by CI.** Its two tests (getting-started and operator) skip unless a running form is named. The hosted commands are checked against an in-process service.
- **O-7. `docs/release/readiness.md` is dated `820bb896`, 23 Dec.** WP7's scope gives its refresh to WP7 U3.

## Open decisions (for the ACE)

Under this review's brief, the ACE disposes of the gaps; the decision loop was not run with the supervisor.

- **G-1 (affects good enough).** R-15 and good-enough items 2 and 3 (hand-off to WP6e's last pass, UC-5 judged, revision after WP6e) cannot be met in Mission 1, because OD-1 moved WP6e to Mission 2. No WP8 row says where W-E goes. Options: accept as is (record that W-E moves with WP6e to Mission 2's phase 6, D-8 guides), fix before acceptance, or follow-up work package.
- **G-2 (affects good enough).** The ACE's own `scripts/check.sh --full` at the final merge is not recorded. Options: accept as is (on the PM's gate61 verdict and CI run 51789256369), fix before acceptance (the ACE runs and records it), or follow-up.
- **G-3 (affects R-13 at the current head; not WP8's own work).** Dev's CI has been red since `385f4316` (25 Dec, 10:14 New York): `tests/close/test_d8_close_lists.py::test_every_decisions_file_is_pointed_to` fails on `MISSION-2-decisions.md` (run 51825761746, s4-rest: 1 failed, 16,678 passed), and it fails locally on `acd7b9a3`. The standing rule needs green CI on dev for any gate or milestone PR (M4). Options: accept as is for WP8 (fixed under Mission 2's records), fix before acceptance, or follow-up.
- **G-4 (affects D-9).** No glossary block for WP8's terms (default 7). Options: accept as is, fix before acceptance, or follow-up.
- **G-5 (observations O-1 to O-7, as one item).** Accept these as is, or pick any to act on. O-1 also concerns what the chief engineer was told about his pruning choice.

## Gap dispositions

| Gap | Disposition (accept as is / fix before acceptance / follow-up work package) | Reason or follow-up |
|---|---|---|
| G-1 | accept as is | OD-1 (25 Dec, 09:51) moved WP6e and the rest of WP7 to Mission 2 (D-9); W-E, R-15 and good-enough items 2 and 3 move with them and are judged there |
| G-2 | accept as is | gate61's full macOS gate (the sharded form of `check.sh --full`) and CI run 51789256369 on `529cdac4`, all eight jobs green; from now the ACE records the full-gate evidence in each acceptance row |
| G-3 | fixed before acceptance | `4cdb07b4`: the first mission's close test scoped to the first mission, Mission 2's files checked against its breakdown |
| G-4 | fixed before acceptance | the three terms added to `glossary.yaml` |
| G-5 (O-1 to O-7) | O-1 recorded and reported to the chief engineer; O-2 a small fix unit (WP8-O2) for the PM; O-3 fixed (`tests/README.md`); O-4 to O-7 accepted as is | O-4's literals carry their reasons; O-5's home is where the user's set and tests read it; O-6 needs Docker, and the hosted commands are checked in-process; O-7 moved to Mission 2 with WP7's rest |

## Recommendation

**Recommend acceptance with the listed gaps noted**, on condition that the ACE disposes of G-1 and G-2. The deciding reasons:

- **TQ1 is delivered and works.** Each class has its shared helper. Every mutant and plant re-run in this review was killed: 22 of them, across classes 1 to 4, 7 and 2b, the F1 and F2 prunes, routing and U4b. No class 6 mutant was re-run because of the load cap. CI is green on TQ1's final head on every job, and the SCAT oracle reads 5759/26/5785.
- **The documentation and release half meets R-1 to R-14 and R-16** by their stated checks and probes.
- **What is not met is outside WP8's reach in Mission 1:** R-15 and the WP6e hand-off, since OD-1 moved WP6e to Mission 2. One item is a missing record (the ACE's `--full`). Dev's current red is a Mission 2 record.

Acceptance is the supervisor's act, recorded as named above. This report does not accept the work.
