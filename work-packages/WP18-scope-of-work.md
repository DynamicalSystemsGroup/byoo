# WP18 — Scope of work: the pruning

| | |
|---|---|
| **Status** | DRAFT (27 Dec 2026, 16:40, by the PM). Approved only by the recorded act below. Nothing in this package is executed before then. |
| **Supervisor (accountable)** | mzargham |
| **Repository** | `DynamicalSystemsGroup/byoo`, on `dev`; this document is `work-packages/WP18-scope-of-work.md` |
| **Approval record** | The ACE's approval under the chief engineer's mandate, quoted with its time in `work-packages/WP18-decisions.md` (`ORG.md`) |
| **Acceptance record** | The ACE's acceptance under the same mandate, in `WP18-decisions.md`. The chief engineer's own act is his merge of milestone M6's pull request, which closes phase 0 |
| **Mission** | `MISSION-3.md`: G1, D-1, R-1, R-16; the defaults on the pruning's knock-on edits |

## Purpose

Mission 3 builds the base from the approved glossary and the specification. Everything off mission leaves the tree now, so that no later package renames, carves or maintains what is about to be deleted. The first mission's engine goes with it: referenced at named commits, not retained. What goes is listed with the commit that removed it, so that later units, which start from what exists (R-16), can read it where it was. What stays is Mission 2's architecture records and diagrams, its executable specification and the tests of that specification. The check and CI stay green throughout.

## Reference commits

| Name | Commit | What it is |
|---|---|---|
| The M5 merge | `b19acf7a` | The last state of the engine as Mission 2 accepted it, on `main` |
| The pre-pruning commit (P) | the `dev` head just before the first pruning commit merges (`49535ba6` as this scope is drafted; the scope and its approval add documents only) | The last state of everything that is deleted, and of the pages that are edited. Unit U0 writes its hash into the pruning list. Code paths at P equal those at `b19acf7a`: `git diff --stat b19acf7a HEAD -- src packages spec tests scripts deploy docs spikes baselines pyproject.toml uv.lock .github` is empty at drafting |

## Goals

- **G1. A tree on mission.** Everything the closing plan's section 3 lists as off mission is deleted, the first mission's engine, surface and their tests included; Mission 2's architecture records and diagrams stay (MISSION-3 G1, R-1).
- **G2. Nothing lost, nothing carried.** Each deleted part is findable at P in one command, with the inventory's disposition for it (reuse, learn from, move), so that the research sprint and R-16's briefs start from it. Nothing is rewritten in history (D-1).
- **G3. What stays still works.** The kept specification's tests pass as before, `scripts/check.sh` and CI on `dev` are green at every merge, and nothing that stays reads a path that is gone (the pruning's knock-on edits).
- **G4. Live pages tell the truth.** The pages a newcomer or an agent reads first no longer point at deleted code; their full rewrite is later (D-11).

## Non-goals

- The carve-back of the context of use from the design and the specification (WP19). The specification's content is not edited, only the files named under the knock-on edits.
- Applying the glossary's words (WP20), the check on retired code identifiers (R-3's check), and the documentation site's scope (WP21).
- Moving the approved glossary, its crosswalk or the three figures in `docs/images/` to the documentation source. They stay where they are until the package that owns that move.
- Any new base, example or guide code, and any new check beyond keeping the existing one running.
- Touching Mission 2's architecture records and diagrams (`notes/mission-2/`), `notes/inputs/`, `notes/directions/`, `notes/architecture-practice.md`, `notes/mission-3/`, the decisions files, `driver-log.md`, `ORG.md` or the mission documents. This includes the superseded WP13 candidate drafts under `notes/mission-2/architecture/` (see the defaults).
- Rewriting `README.md` and `AGENTS.md` as the front doors (D-11, phase 7); only their pointers are repaired.
- Rewriting history, tags, releases, merges to `main` and settings: not this package's, and the last four are the chief engineer's.

## What is deleted, what is kept

The kept set is named so that the pruning has a known end. **Anything else is deleted**, unless it is read by a kept file (then the pruning list names the reader and keeps it, as `work-packages/README.md` already requires).

| Group | Deleted | Kept |
|---|---|---|
| The engine and what ships with it | `src/` (`src/byoo`, 15,029 lines); `packages/` as a whole: `byoo-surface`, `byoo-registry`, `agentic-entry`, `ant-entry`, `glossary-entry`, `scat-tools`; `baselines/`; `deploy/` and `.dockerignore`, which build and host the surface (the inventory's disposition: the image definition is learned from at P) | — |
| Their tests | Every `tests/` directory and file that tests a deleted thing: `agentic`, `ant`, `architecture`, `assembly`, `close`, `coupling`, `domain`, `factors`, `glossary`, `guide`, `mechanics`, `pairings`, `process`, `records`, `registry`, `release`, `scat_records`, `shown`, `step`, `support`, `surface`, `tiers`, `use_path`, `user_testing`, `usertest`, `README.md`, and the top-level files of the same kind (bounded texts, impostor kinds, export, gate lock, parent differential, shards, smoke, import alone, stakeholder data files) | The specification's tests: `tests/functional`, `tests/logical`, `tests/physical`, `tests/scripts`, `conftest.py`, and the top-level tests of what stays (`test_check_refs_sh`, `test_check_sh_full_env`, `test_unique_test_basenames`, `test_no_state_at_import`, `test_module_state_given_back`, `test_check_vocabulary`, `test_check_sh`), each edited only as the knock-on edits require. A test survives if and only if it tests a kept thing |
| Scripts | `scripts/check-scat-import.sh`, `gate-ok.sh`, `gate-shards.sh`, `gate-lock-path`, `shards.py`, `usertest/` | `check.sh`, `check-refs.sh`, `count_core.py`, `check_vocabulary.py` |
| Documents | `docs/` except `docs/images/`; `spikes/`; `MISSION.md`; the first mission's `glossary.yaml` at the root; `MISSION-amendment-1.md` to `-4.md` | `docs/images/` (three figures); `MISSION-decisions.md`, which `ORG.md` cites; `MISSION-2*.md`; `MISSION-3.md` |
| The first mission's work-package records and briefs | The records of WP0 to WP9b and their unit briefs, rounds, evidence and runs: `WPn-scope-of-work.md`, `-decisions.md`, `-review.md` and the other files named for them, `breakdown.md`, `future-work.md`, `references.md`, `D-8-close.md`, `M1-`, `M2-`, `M4-reviewers-guide.md`, `M2-tidiness.md`, `WP8-TQ1-audit.md`, `evidence/`, `WP6e-runs/`; in `briefs/`, every first-mission unit brief and its gate tooling (`tq1-*`, `ti*-`, `wp6*`, `wp7*`, `wp8*`, `def-*`, `lean-scopes-*`, `reviewers/`, `ci-rig/`, `parent-differential/`, `watchdog.py`, `gate-guard.py`, `gate-shards.sh`, `tq1-u5e/`, `tq1-u5g/`) | `INDEX.md`, `README.md`, `board.md`, `driver-log.md`; `MISSION-decisions.md`, `MISSION-2-*` and `MISSION-3-decisions.md`; WP10 to WP15 (with `WP14c-trials/`, `WP14-source-trace.md`); in `briefs/`, `BRIEF-TEMPLATE.txt`, `gate.md`, `ace-orders.md`, `morning-2026-12-27.md`, `pm-handover.md`, `pm-mission-3.md`, `WP14d-common.md`, `WP15-common.md`, `WP15-rulings.md`, `scope-agent-m2-brief.txt`, `wp10-*`, `wp12-*`, `wp13/`, `wp14/` |
| Kept whole | — | `spec/`, `notes/` (`mission-2` in full, `inputs`, `directions`, `mission-3`, `architecture-practice.md`), `MISSION-2-primer.md`, `MISSION-2-prior-art.md`, `ORG.md`, `AGENTS.md`, `README.md`, `LICENSE`, `NOTICE`, `.claude/`, `.github/` |

## Deliverables

| ID | Deliverable | Serves |
|---|---|---|
| D-1 | **The pruned tree**: the deletions above, as ordinary commits on `dev` (no history rewrite), grouped by path | G1 |
| D-2 | **The pruning list**, `work-packages/WP18-pruning-list.md`: the reference commits; one row per deleted group with its paths, files and lines, the commit that removed it, the inventory's disposition (reuse, learn from, move, delete) with its reason, and the command to read it at P; totals before and after; the kept set; and what the pruning kept because a kept file reads it, with the reader | G2 (MISSION-3 D-1) |
| D-3 | **The knock-on edits**, so the kept things run without the deleted ones: `pyproject.toml` and `uv.lock`; `scripts/check.sh`, which also gains `uv run python notes/mission-2/crosswalk/build.py --check` so the crosswalk stays gated once `tests/records` is deleted (ACE's edit at approval); `.github/workflows/ci.yml`; `scripts/count_core.py` and its test; `scripts/check_vocabulary.py` and its test; `spec/physical/component_map.py` and `tests/physical/test_physical_component_map.py`; the other kept tests that read a deleted path; `NOTICE` | G3 |
| D-4 | **Repaired pointers and records**: the pointers in `README.md`, `AGENTS.md` and `work-packages/README.md`; `work-packages/INDEX.md` (a note that the documents of WP0 to WP9b were removed by WP18 and are read at P, and a WP18 row); `work-packages/board.md` (finished rows of earlier missions dropped, WP18's units in) | G4 |

## Requirements

| ID | Requirement | Checked by |
|---|---|---|
| R-1 | P is a commit on `dev` that is an ancestor of every pruning commit, and is written in the list with `b19acf7a`. Their code paths agree, or each difference is listed with its reason | `git merge-base --is-ancestor P HEAD`; `git diff --stat b19acf7a P -- <code paths above>` |
| R-2 | No path of the deleted set exists at the head of `dev`; every kept path of the kept set does. The set is the table above, with the list's reader exceptions | A path check run by the reviewer over `git ls-files`, from the list's own rows |
| R-3 | The kept set is untouched, but for the files D-3 and D-4 name: `git diff --name-only P HEAD` outside the deleted set is within that named set. In particular `notes/mission-2`, `notes/inputs`, `notes/directions`, `notes/mission-3`, `ORG.md`, the decisions files, `driver-log.md` and `docs/images` show no change | `git diff --name-only --diff-filter=ACMR P HEAD`, compared with the list |
| R-4 | The list covers every deletion and is true: each row's paths are gone, its commit removes them, and `git show P:<first path>` of the row reads; the totals equal `git diff --shortstat P HEAD` for the deleted set; each reader exception names a reader that exists | The reviewer runs each row's command; a count comparison |
| R-5 | The specification's battery is unchanged: the collected test ids of `tests/functional`, `tests/logical`, `tests/physical` and `tests/scripts` before (at P) and after are the same, except those the list names as edited, and all pass. No test or assertion is weakened: each edited test keeps its assertions, with changed inputs only where a deleted path was the input | `pytest --collect-only -q` at P and at head, diffed; `uv run pytest`; the reviewer reads each edited test's diff |
| R-6 | `spec/physical/component_map.py` and its test no longer need `src/byoo` on disk: the engine's file list and line counts are read at `b19acf7a` from git *(default)*, and the generated component map is byte-equal to `notes/mission-2/physical/component-map.md` as it stands | Regenerate the map and compare; the test passes with `src/` absent |
| R-7 | `scripts/count_core.py` runs and its test passes on the pruned tree. R-12's limit (14,998 lines in `src/byoo` at `5dc1b1a0`) stays stated; the first mission's entry-package figures are no longer read *(default)*; with no base yet it reports no core and exits 0 | `uv run scripts/count_core.py`; `tests/scripts` |
| R-8 | `scripts/check.sh` and `scripts/check.sh --full` pass on the pruned tree; no step reads a deleted path. The crosswalk check (`notes/mission-2/crosswalk/build.py --check`) is a step. The steps that exist only for deleted things go: `--scat`, the contracts and architecture-trace checks, the sharded gate. `scripts/check.sh --checks` passes | The three runs, output pasted |
| R-9 | CI on `dev` is green at every merge of this package and at its end, on Linux. Its jobs are those of the kept check (the tests; the checks); the shard, SCAT and coverage jobs go | CI's run for each merge; `gh run list --branch dev` |
| R-10 | `pyproject.toml` and `uv.lock` agree and describe only what stays: no workspace members; no runtime dependency that nothing kept imports (`pyshacl`); `rdflib`, which the kept crosswalk build imports, moves from the runtime dependencies to a dependency group for the records tooling; the specification's group stays. The root is not built as a package until the base exists *(default)*. A fresh checkout syncs and runs | `uv lock --check`; `uv sync --frozen` in a clean clone; a search of kept code for imports of each removed dependency; `uv run python notes/mission-2/crosswalk/build.py --check` passes in the clean clone |
| R-11 | The vocabulary check passes on the pruned tree without reading a deleted path; its first-mission word lists (SCAT, ANT, agentic) are dropped and its identifier machinery and import rule stay *(default)*. R-3 of the mission is WP20's | `scripts/check.sh` step; `tests/test_check_vocabulary.py` |
| R-12 | No live file names a deleted path as a link or a path a script or test reads. Outside the history set (`notes/`, the decisions files, `driver-log.md`, `INDEX.md`, the list, `MISSION-2*.md`, `MISSION-3.md`), a search for each deleted top-level path returns nothing | The reviewer runs the search, built from the list's rows |
| R-13 | Each unit is about 600 lines or fewer of edited and added lines (deleted lines are not counted), is test first for what it edits, and is reviewed fresh before it merges into `dev`. No `--amend`, no reset, no AI attribution; no worktree or unit branch left after the package | `git log`; the board; `git worktree list`; `check.sh`'s attribution step |

## Definition of good

- The tree holds only what serves Mission 3, and each thing kept has a reason in the list. A reader of the list finds any deleted part, and the inventory's view of it, in one command. The pruned suite is fast enough that CI's sharding is not needed, and the kept battery is the specification's own, untouched.

## Definition of good enough

- R-1 to R-13 met, with each check's output in the package's review; D-1 to D-4 delivered; CI on `dev` green at the head, on Linux; no unit open, and no worktree or branch left.

## Definition of done

Good enough is met, **no open item remains unresolved**, and the ACE has accepted the work by the acceptance record above. The package then waits for milestone M6, the chief engineer's merge.

## Suggested units (the PM's call after approval; not a requirement)

Deleting the engine breaks the check, so each deletion merges with the knock-on edit it causes, and `dev` is green at each merge. Test-first units of about 600 edited lines:

- **U0**: P and the baseline: the collected ids of the kept battery at P; the pruning list's skeleton and its path-check tests.
- **U1**: `packages/scat-tools`, `baselines/`, `--scat`, CI's SCAT job, `check-scat-import.sh`.
- **U2**: `src/`, `packages/` (the rest) and their tests, with `pyproject.toml` and `uv.lock`, `component_map.py` and its test, `count_core.py`, the vocabulary check, `check.sh`, the shard and coverage jobs and the gate scripts.
- **U3**: `docs/` (but its images), `spikes/`, `deploy/`, `scripts/usertest/`, `MISSION.md`, the root `glossary.yaml`, `NOTICE`.
- **U4**: the first mission's work-package records and briefs; `INDEX.md`, `board.md`, the pointers in the three pages; the list's totals; the final search (R-12).

U1 and U3's document deletions have disjoint files and can run beside U2's edits once U0 is in.

## Blast radius

Owned: the deleted set; the edited files of D-3 and D-4; the new `work-packages/WP18-pruning-list.md`. Nothing else. `pyproject.toml` and `uv.lock` are the ACE's (`ORG.md`): their edits (R-10) are part of this scope, and its approval is the ACE's approval of them.

## Agent's defaults

The ACE approves or changes this list as one decision.

1. **Mission 2's architecture records stay in full**, the superseded WP13 candidate drafts under `notes/mission-2/architecture/` (`functional.md`, `logical.md`, `coupling-analysis.md`, `terms.md`) among them. The closing plan's section 3 lists those drafts as off mission, and R-1's exception keeps Mission 2's architecture records under `notes/mission-2/`; this scope follows R-1 and the instruction to keep them, and they say they are a crosswalk only.
2. **"Last commit before the pruning"** is P, defined above and fixed by U0.
3. **Things that exist only to build, run or gate the deleted code go with it**, though the closing plan's paragraph does not name them: `deploy/`, the gate scripts and `scripts/usertest/`, the first mission's gate tooling in `briefs/`, `tests/README.md` (the guide to the deleted harness), and `NOTICE`'s paragraph on the imported scat-tools (the import stays in git history).
4. **The first mission's work packages are WP0 to WP9b, with their amendments and milestone guides**; Mission 2's are WP10 to WP15. A file that is neither, or that a kept file reads, stays and is named in the list.
5. **The component map reads the engine at `b19acf7a` through git** (R-6); CI already fetches full history.
6. **The count script** drops the entry-package figures and reports no core until the base exists (R-7).
7. **The vocabulary check** keeps its identifier machinery and import rule and drops the first mission's word lists; WP20 builds the check that fails on retired code identifiers (R-11).
8. **`pyproject.toml`**: `package = false` for the root and no workspace, until the base exists; `pyshacl` leaves the dependencies, and `rdflib` moves to a dependency group for the records tooling, because the kept crosswalk build imports it (R-10, ACE's edit at approval). The `spec` group stays.
9. **CI** becomes two jobs, the tests and the checks, once the suite no longer needs shards (R-9).
10. **`board.md`** drops the finished rows of earlier missions; git keeps them.
11. **Not edited here, and flagged to the ACE:** `.claude/agents/pm.md` still names `MISSION-2.md` and `glossary.yaml`, and `AGENTS.md`'s glossary line is repaired in D-4 only as a pointer to the approved glossary.

## Open decisions (for the supervisor)

None. Every item was resolved through the decision loop *(the defaults above await the ACE's one approval)*.
