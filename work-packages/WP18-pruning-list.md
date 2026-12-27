# WP18: the pruning list

What WP18 deletes from the tree, where each part can be read, and what stays. Scope: `WP18-scope-of-work.md` (D-2). Skeleton written by unit U0 on Sun 27 Dec 2026, 16:41 (New York); later units add rows.

PRUNING IN PROGRESS

The line above is the marker. While it stands, the list may be missing rows, and the check that every file deleted since P falls under a row (`tests/scripts/test_pruning_list.py`) is skipped. The last unit (U4) removes the marker once the rows are complete.

**How to read a deleted file.** Every deleted file is at P: `git show <P>:<path>` prints it, and `git ls-tree -r --name-only <P> -- <folder>` lists a deleted folder (`<P>` is the full hash below). To read the engine as the first mission accepted it, use the same commands at `b19acf7a`.

**How a row is written.** One row per deleted group, in the table under Deleted groups.

- Paths: each in backticks, separated by `;`; a folder ends in a slash. The first path is the one the row's checks read.
- Removing commit: one commit in backticks, on `dev`, a descendant of P, whose diff against its first parent deletes the first path.
- Files and lines: the count of files under the paths at P, and the newline count of their text files (`git grep -I -c ''` at P, summed).
- Disposition: the inventory's word (`notes/mission-3/code-inventory.md`: reuse, learn from, move, delete), then the reason.
- Read at P: the command that prints the first path at P.

## Reference commits

| Name | Commit | What it is |
|---|---|---|
| The M5 merge | `b19acf7acd0160bd306f2b196932e102cd6e3462` | The last state of the engine as Mission 2 accepted it, on `main` |
| The pre-pruning commit (P) | `f2d8fcec7685da32d13b4e9c71a55967916e4546` | The `dev` head before the first pruning commit: the last state of everything deleted and of the pages edited. Its code paths equal those at the M5 merge |

## Code paths at P against the M5 merge

The code paths are `src packages spec tests scripts deploy docs spikes baselines pyproject.toml uv.lock .github`. At P, `git diff --stat b19acf7a f2d8fcec -- <code paths>` is empty (WP18 R-1; the whole-tree difference is documents only, 36 files). A difference would be listed here with its reason, and none is.

| Path | Reason |
|---|---|

## Deleted groups

Rows are added by the unit that deletes the group. Files and lines are counted at P, as the header says. The rows of unit U3 (the engine, the packages it ships, the deployment, their tests and the gate scripts), of unit U4 (the imported SCAT tools, their baseline and import check) and of unit U5 (the first mission's documentation, spikes and mission documents) are below.

| Group | Paths | Files | Lines | Removing commit | Disposition and reason | Read at P |
|---|---|---|---|---|---|---|
| The first mission's engine | `src/` | 67 | 15,029 | `18030c7e8494d5f90aaf9aec0f1c544768e6275f` | Inventory section 1, by part: reuse 123 lines, learn from 7,723, move 704, delete 6,479 of 15,029. Under R-1 the whole of `src/byoo` leaves the tree whatever the word: *reuse* and *learn from* mean read it at P or at `b19acf7a` | `git ls-tree -r --name-only f2d8fcec7685 -- src/` |
| The MCP, command-line and hosted surface | `packages/byoo-surface/` | 54 | 14,787 | `18030c7e8494d5f90aaf9aec0f1c544768e6275f` | Inventory section 2, by part: reuse 200 lines, learn from 5,282, move 980, delete 8,072 (non-test Python, 14,534). Read at P or `b19acf7a`, as the engine | `git ls-tree -r --name-only f2d8fcec7685 -- packages/byoo-surface/` |
| The DCAT registry | `packages/byoo-registry/` | 18 | 1,249 | `18030c7e8494d5f90aaf9aec0f1c544768e6275f` | delete (inventory section 2): entry-point discovery replaces it | `git ls-tree -r --name-only f2d8fcec7685 -- packages/byoo-registry/` |
| The entry packages | `packages/agentic-entry/`; `packages/ant-entry/`; `packages/glossary-entry/` | 91 | 7,450 | `18030c7e8494d5f90aaf9aec0f1c544768e6275f` | delete (inventory section 2): the first mission's pairings, closing plan section 3 | `git ls-tree -r --name-only f2d8fcec7685 -- packages/agentic-entry/` |
| The image and hosted deployment | `deploy/` | 19 | 937 | `18030c7e8494d5f90aaf9aec0f1c544768e6275f` | Inventory section 5, by part: `Containerfile` learn from (the image definition, per PD-9); `compose.yaml`, `proxy/`, `hosted.env` move (a deployment example for the custodian's how-to); `disposable/` and `README.md` delete. `.dockerignore` is not in the tree at P (WP18-decisions.md, 17:38): nothing to delete | `git ls-tree -r --name-only f2d8fcec7685 -- deploy/` |
| Tests of assembly | `tests/assembly/` | 27 | 8,006 | `18030c7e8494d5f90aaf9aec0f1c544768e6275f` | learn from (inventory section 4): ill-formed pairings refused with reasons; planted faults are a pattern for the contract tests (R-4) | `git ls-tree -r --name-only f2d8fcec7685 -- tests/assembly/` |
| Tests of the process rules | `tests/process/` | 42 | 31,855 | `18030c7e8494d5f90aaf9aec0f1c544768e6275f` | learn from (inventory section 4): admissibility, permissions, stages; cases to re-plant against the rules and roles slots (R-4, R-10) | `git ls-tree -r --name-only f2d8fcec7685 -- tests/process/` |
| Tests of the world model and rules kept apart | `tests/factors/` | 9 | 3,179 | `18030c7e8494d5f90aaf9aec0f1c544768e6275f` | learn from (inventory section 4): static import rules; import-graph checks (R-2, R-12) | `git ls-tree -r --name-only f2d8fcec7685 -- tests/factors/` |
| Tests of build and release | `tests/release/` | 7 | 1,024 | `18030c7e8494d5f90aaf9aec0f1c544768e6275f` | learn from (inventory section 4): build, install, sdist contents, declared imports, licences; packaging checks for the base (R-11, R-12, R-14) | `git ls-tree -r --name-only f2d8fcec7685 -- tests/release/` |
| Tests of the step | `tests/step/` | 63 | 17,398 | `18030c7e8494d5f90aaf9aec0f1c544768e6275f` | Inventory section 4: `test_land`, `test_trial`, `test_trajectory` and `test_state_space` learn from (result and ledger cases, R-5, R-9); the rest delete (version escape pins, kind checks, hardening) | `git ls-tree -r --name-only f2d8fcec7685 -- tests/step/` |
| Tests of the surface | `tests/surface/` | 148 | 43,904 | `18030c7e8494d5f90aaf9aec0f1c544768e6275f` | Inventory section 4: the MCP and command-line paths (`test_mcp_*`, `test_cli_*`, `test_remote_client_errors`) learn from (one interface, two adapters, R-11); the rest delete (vault, git store, export, snapshot, deployment) | `git ls-tree -r --name-only f2d8fcec7685 -- tests/surface/` |
| The first mission's test harness | `tests/support/` | 23 | 3,464 | `18030c7e8494d5f90aaf9aec0f1c544768e6275f` | delete (inventory section 4): child processes, memory watchers, impostors, pins; first-mission hardening harness | `git ls-tree -r --name-only f2d8fcec7685 -- tests/support/` |
| Tests of the first mission's architecture records | `tests/architecture/` | 2 | 558 | `18030c7e8494d5f90aaf9aec0f1c544768e6275f` | delete (inventory section 4, and section 9 item 6): it tests `docs/architecture` and `docs/recommended-future-work.md`, first-mission records that go with `docs/` | `git ls-tree -r --name-only f2d8fcec7685 -- tests/architecture/` |
| Tests of the entry packages and the registry | `tests/agentic/`; `tests/ant/`; `tests/glossary/`; `tests/registry/`; `tests/pairings/`; `tests/use_path/` | 37 | 9,469 | `18030c7e8494d5f90aaf9aec0f1c544768e6275f` | delete (inventory section 4): with the entries | `git ls-tree -r --name-only f2d8fcec7685 -- tests/agentic/` |
| Tests of the first mission's engine, vault and guides | `tests/coupling/`; `tests/domain/`; `tests/records/`; `tests/scat_records/`; `tests/shown/`; `tests/tiers/`; `tests/mechanics/`; `tests/guide/` | 188 | 48,516 | `18030c7e8494d5f90aaf9aec0f1c544768e6275f` | delete (inventory section 4): with the engine. The two crosswalk and glossary checks in `tests/records` are replaced by the `crosswalk` step of `scripts/check.sh` (WP18-decisions.md, 16:35) | `git ls-tree -r --name-only f2d8fcec7685 -- tests/coupling/` |
| Tests of the first mission's close lists | `tests/close/` | 1 | 176 | `c3e80250cce892202369e41ec936006fbb5c3b79` | delete (inventory section 4): it tests only a first-mission record, `docs/D-8-close.md`. Removed ahead of the rest by unit U3a, the ACE's call of 27 Dec 2026, 17:30 (WP18-decisions.md), because three of its tests were red on `dev` | `git ls-tree -r --name-only f2d8fcec7685 -- tests/close/` |
| The first mission's user tests | `tests/usertest/`; `tests/user_testing/` | 17 | 6,409 | `18030c7e8494d5f90aaf9aec0f1c544768e6275f` | delete (inventory section 4): off mission | `git ls-tree -r --name-only f2d8fcec7685 -- tests/usertest/` |
| Top-level tests of deleted things | `tests/test_bounded_everywhere.py`; `tests/test_bounded_marker_pins.py`; `tests/test_ci_shards.py`; `tests/test_exact_kind_by_identity.py`; `tests/test_export_deterministic.py`; `tests/test_gate_guard_lock.py`; `tests/test_import_alone.py`; `tests/test_parent_differential_recorder.py`; `tests/test_root_missing_attribute_bounded.py`; `tests/test_smoke.py`; `tests/test_stakeholder_guard_data_files.py` | 11 | 2,151 | `18030c7e8494d5f90aaf9aec0f1c544768e6275f` | delete (inventory section 4, top level, the rest): bounded texts, impostor kinds, export, gate lock, parent differential, shards, smoke, stakeholder data files, and `test_import_alone.py` (learn from: the pattern of a check by planted failures, for the retired-name check; it tests `import byoo`, which is gone) | `git ls-tree -r --name-only f2d8fcec7685 -- tests/test_bounded_everywhere.py` |
| The guide to the deleted test harness | `tests/README.md` | 1 | 112 | `18030c7e8494d5f90aaf9aec0f1c544768e6275f` | delete (the scope's default 3): the guide to the harness above | `git ls-tree -r --name-only f2d8fcec7685 -- tests/README.md` |
| The sharded gate | `scripts/gate-ok.sh`; `scripts/gate-shards.sh`; `scripts/gate-lock-path`; `scripts/shards.py` | 4 | 345 | `18030c7e8494d5f90aaf9aec0f1c544768e6275f` | delete (inventory section 5): a gate for a 166k-line suite; CI's matrix read `shards.py` | `git ls-tree -r --name-only f2d8fcec7685 -- scripts/gate-ok.sh` |
| The first mission's user-test harness | `scripts/usertest/` | 6 | 2,266 | `18030c7e8494d5f90aaf9aec0f1c544768e6275f` | delete (inventory section 5): off mission | `git ls-tree -r --name-only f2d8fcec7685 -- scripts/usertest/` |
| The imported SCAT tools | `packages/scat-tools/` | 792 | 96,571 | `845cba32d8f21832d0023773d9384ec44a7c9787` | delete (inventory section 2): closing plan section 3; ends SCAT's regression check in byoo. The `packages/` folder and the `[tool.uv.workspace]` table go with it (it was the last member). Kept in mind for later: scat is a good candidate for one of the out-of-the-box examples (MISSION-3 G8, R-21), but it needs an intermediate set of component classes before it can be built on byoo; read it at P (`git show f2d8fcec7685:packages/scat-tools/<path>`) or upstream at `ae1ba7d` (read only). A note, not a requirement of WP18 | `git ls-tree -r --name-only f2d8fcec7685 -- packages/scat-tools/` |
| The SCAT baseline and its import check | `baselines/`; `scripts/check-scat-import.sh` | 2 | 327 | `845cba32d8f21832d0023773d9384ec44a7c9787` | delete (inventory section 5): with scat-tools. `baselines/scat-tools.md` (192 lines) was the pass-count baseline `check.sh --scat` judged against; `check-scat-import.sh` (135 lines) checked the import. Both existed only to check the package | `git ls-tree -r --name-only f2d8fcec7685 -- baselines/` |
| The first mission's documentation | `docs/agentic/`; `docs/ant/`; `docs/architecture/`; `docs/contracts/`; `docs/coupling-build.md`; `docs/coupling-build.py`; `docs/d1-checks/`; `docs/d1-classification.csv`; `docs/d1-commonality-variability.md`; `docs/d1-coupling-policy.csv`; `docs/d1-gaps.csv`; `docs/d1-parts/`; `docs/d6-converter-readout.md`; `docs/domain-rules.md`; `docs/domain-rules.py`; `docs/glossary/`; `docs/guide/`; `docs/mechanics/`; `docs/recommended-future-work.md`; `docs/records-measurements.md`; `docs/records-store.md`; `docs/registry/`; `docs/release/`; `docs/rule-form/`; `docs/surface/`; `docs/trade-studies/`; `docs/user-testing/` | 173 | 39,779 | `9b35fa061a8aa81ae3a377df26d52fff458803cd` | delete (inventory section 5, `docs/` rest, with section 9 item 6): the contracts, the architecture trace and its future-work record, the rule form, the registry, surface, release, agentic and ANT records, the trade studies, the user-testing records, the guides and the first-mission glossary pages. The documentation site (WP21) replaces it. `docs/images/` is not in this row: it stays | `git ls-tree -r --name-only f2d8fcec7685 -- docs/agentic/` |
| The reference-page generator | `docs/reference/` | 5 | 1,570 | `9b35fa061a8aa81ae3a377df26d52fff458803cd` | learn from (inventory section 5): `generate.py` (512 lines) generates reference pages from the catalogue, a pattern for the documentation's generated reference (G9, D-9). The other four files are its generated pages (`ant.md`, `generic.md`, `scat.md`) and a README | `git ls-tree -r --name-only f2d8fcec7685 -- docs/reference/` |
| The first mission's spikes | `spikes/` | 21 | 8,536 | `9b35fa061a8aa81ae3a377df26d52fff458803cd` | delete (inventory section 5): `wp2b` and `wp5d`, closing plan section 3. They imported `scat_tools` and the deleted engine, so they were dead after the packages went | `git ls-tree -r --name-only f2d8fcec7685 -- spikes/` |
| The first mission's mission documents | `MISSION.md`; `glossary.yaml`; `work-packages/MISSION-amendment-1.md`; `work-packages/MISSION-amendment-2.md`; `work-packages/MISSION-amendment-3.md`; `work-packages/MISSION-amendment-4.md` | 6 | 746 | `9b35fa061a8aa81ae3a377df26d52fff458803cd` | delete (the scope's Documents row): the first mission's statement, its terms (the root `glossary.yaml`, replaced by the approved glossary) and its four amendments. `work-packages/MISSION-decisions.md`, which `ORG.md` cites, stays | `git show f2d8fcec7685:MISSION.md` |

## Kept because a kept file reads it

Paths that would be deleted by the scope's table but stay because a kept file reads them. Each row names the reader. None yet. Units U3 and U5 found none among their groups: after their deletions the whole test suite and `scripts/check.sh` pass with every path of the rows above absent. For U5 a search of the kept files (outside `notes/`, `work-packages/` and the mission documents) for `docs/`, `spikes`, `MISSION.md`, `glossary.yaml` and `MISSION-amendment` found only the pointers in `README.md` and `AGENTS.md` (repaired by U6) and the pages' links to `docs/images/`, which stays.

| Group | Kept path | Reader | Reason |
|---|---|---|---|

## The kept set

Copied from the scope's table (What is deleted, what is kept); anything else is deleted. Each path below must exist at the head of dev; a pattern must match at least one path.

| Group | Kept |
|---|---|
| The engine and what ships with it | none |
| Their tests: the specification's | `tests/functional/`; `tests/logical/`; `tests/physical/`; `tests/scripts/`; `tests/conftest.py` |
| Their tests: of what stays | `tests/test_check_refs_sh.py`; `tests/test_check_sh_full_env.py`; `tests/test_unique_test_basenames.py`; `tests/test_no_state_at_import.py`; `tests/test_module_state_given_back.py`; `tests/test_check_vocabulary.py`; `tests/test_check_sh.py` |
| Scripts | `scripts/check.sh`; `scripts/check-refs.sh`; `scripts/count_core.py`; `scripts/check_vocabulary.py` |
| Documents | `docs/images/`; `MISSION-2*.md`; `MISSION-3.md`; `work-packages/MISSION-decisions.md` |
| The first mission's records: indexes and logs | `work-packages/INDEX.md`; `work-packages/README.md`; `work-packages/board.md`; `work-packages/driver-log.md` |
| The first mission's records: the missions' decisions | `work-packages/MISSION-decisions.md`; `work-packages/MISSION-2-*`; `work-packages/MISSION-3-decisions.md` |
| Mission 2's packages (WP10 to WP15) | `work-packages/WP1[0-5]*` |
| Briefs that stay | `work-packages/briefs/BRIEF-TEMPLATE.txt`; `work-packages/briefs/gate.md`; `work-packages/briefs/ace-orders.md`; `work-packages/briefs/morning-2026-12-27.md`; `work-packages/briefs/pm-handover.md`; `work-packages/briefs/pm-mission-3.md`; `work-packages/briefs/WP14d-common.md`; `work-packages/briefs/WP15-common.md`; `work-packages/briefs/WP15-rulings.md`; `work-packages/briefs/scope-agent-m2-brief.txt`; `work-packages/briefs/wp10-*`; `work-packages/briefs/wp12-*`; `work-packages/briefs/wp13/`; `work-packages/briefs/wp14/` |
| Kept whole | `spec/`; `notes/mission-2/`; `notes/inputs/`; `notes/directions/`; `notes/mission-3/`; `notes/architecture-practice.md`; `MISSION-2-primer.md`; `MISSION-2-prior-art.md`; `ORG.md`; `AGENTS.md`; `README.md`; `LICENSE`; `NOTICE`; `.claude/`; `.github/` |
| Also kept, not named in the scope's table (U0's addition, flagged to the PM) | `CLAUDE.md`; `pyproject.toml`; `uv.lock`; `.gitignore`; `.python-version`; `work-packages/WP18-*`; `work-packages/briefs/wp18-*` |

## Totals

Counted at P with the commands below. The after column is filled by U4 from the head of `dev`, and the deleted-set line from `git diff --shortstat P HEAD` for the deleted set.

- Files: `git ls-tree -r --name-only <P> | wc -l`.
- Lines: `git grep -I -c '' <P> | awk -F: '{s+=$NF} END{print s}'` (the newline count of every text file).

| Measure | At P | After the pruning |
|---|---:|---|
| Tracked files | 2,603 | to be filled by U4 |
| Lines in text files | 456,604 | to be filled by U4 |
| Lines of `src/byoo` (inventory: 15,029) | 15,029 | none |
| Files and lines of the deleted set | not applicable | to be filled by U4 |

## Baseline at P

The kept battery (`tests/functional`, `tests/logical`, `tests/physical`, `tests/scripts`) at P: 1,879 collected ids, saved in `work-packages/WP18-kept-battery-ids.txt` (365, 1,122, 333 and 59 in the four folders). `uv run --frozen pytest -q` on the four folders at P: 1,873 passed, 6 xfailed, in 30.6 s. `scripts/check.sh --checks` at P: 11.6 s. After the pruning the same four folders collect the same ids, except those this list names as edited and the ids of the new `tests/scripts/test_pruning_list.py` (R-5).
