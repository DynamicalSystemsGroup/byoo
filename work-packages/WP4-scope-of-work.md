# WP4 — Scope of work: SCAT brought in (scat-tools at `ae1ba7d`, with history, in a path of its own)

| | |
|---|---|
| **Status** | DRAFT. Approved only by the recorded act below. Nothing in this package is executed before then. |
| **Supervisor (accountable)** | mzargham |
| **Repository** | `DynamicalSystemsGroup/byoo`; this document at `work-packages/WP4-scope-of-work.md` on `dev` |
| **Approval record** | Verbal, quoted verbatim with the time in `work-packages/WP4-decisions.md` (OD-7). Under the mandate in `work-packages/driver-log.md` the ACE holds this gate. |
| **Acceptance record** | Verbal, quoted verbatim with the time in `work-packages/WP4-decisions.md` (OD-7). The ACE holds this gate, on its own independent verification; the supervisor sees the result in the milestone M2 PR and accepts it by merging to `main`. |
| **Precondition** | WP0 has landed: the read-only reference clone of scat-tools at `ae1ba7d` is recorded in `work-packages/references.md`, and `scripts/check.sh` and CI exist. |

**Numbering.** The goals, deliverables and requirements below (G1, D-1, R-1, ...) are local to WP4. Items of `MISSION.md` are cited as "mission G1", "mission R-4" and so on.

## Purpose

The mission's regression oracle is SCAT's own behaviour (mission default; mission R-4: "the SCAT pairing passes SCAT's existing test suite"). WP5 carves the base out of SCAT in behaviour-preserving steps, and it can only do that if SCAT's code and its suite are in this repository, green under this repository's check, with a counted baseline to compare against. This package brings scat-tools in as it is at `ae1ba7d`, with its history, and changes nothing about it. The outcome intended is a tree path where SCAT lives unchanged, a check and CI that run its full suite, and one recorded baseline number.

## Goals

<!-- Feasible set: what must be achieved. -->

- **G1. SCAT is in the tree, with its history.** scat-tools at `ae1ba7d` is imported into a path of its own in byoo, and the history of the carried paths is present and navigable.
- **G2. The tree is exactly SCAT's, minus its records.** What is carried equals `ae1ba7d`'s tree for the carried paths. SCAT's own work-package and decision records are not carried into the tree; how git history keeps them is stated.
- **G3. The suite is green under byoo's tooling, and counted.** SCAT's full existing test suite runs green under `scripts/check.sh` and CI, and the number of tests passed is recorded with the exact command and its output. That number is the baseline for mission R-4.
- **G4. WP5 can move code out without churn.** The workspace shape (path, member `pyproject.toml`, root configuration, lock) is laid out so that moving modules from the imported path into `src/byoo/` later changes no packaging, no root check wiring and no history.

## Non-goals

<!-- Feasible set: the boundary. Keeps the package small. -->

- Any behaviour change, refactor, reformat, dependency bump, test change or test deletion in the imported SCAT code.
- Moving any code into `src/byoo/` (WP5).
- Choosing dependencies for the base. The imported SCAT's own declared dependencies are carried as they are; the root `pyproject.toml` gets only what the workspace needs.
- Carrying SCAT's other CI jobs (docs build, image build, release, pages) or its deploy tooling's execution. The files under `deploy/` are carried as files; nothing runs them.
- GitHub settings, branch protection, secrets, tags, releases.
- Merging to `main` (the supervisor merges the milestone PR).
- Writing to `DynamicalSystemsGroup/scat-tools`, to the supervisor's own checkouts of scat-tools or ant-rdf, or to the reference clone. The reference clone is read only.
- Judging SCAT's tests, or fixing one that fails at baseline (see R-9).

## Deliverables

| ID | Deliverable | Serves |
|---|---|---|
| D-1 | **The imported tree** at `packages/scat-tools/` *(default)*, on `dev`, joined to byoo's history by a recorded `--no-ff` merge commit | G1, G2 |
| D-2 | **The import record**: the join commit's message plus `work-packages/WP4-import.md` (source URL and hash, method, exact commands, the filter-repo version, the excluded-path list with the reason for each, the carve-outs from OD1, the commit map file `work-packages/WP4-import-commit-map.txt` from the filter run) | G1, G2 |
| D-3 | **The workspace wiring**: root `pyproject.toml` (`[tool.uv.workspace]`, the ruff exclusion), the updated `uv.lock`, and `scripts/check.sh` extended minimally to run the imported suite and its own lint; `.github/workflows/ci.yml` changed only if `scripts/check.sh` alone does not cover it | G3, G4 |
| D-4 | **The baseline record** at `baselines/scat-tools.md` *(default)*: the exact command, its pasted output, the counts (passed, skipped, failed), the wall time, the date, the byoo commit | G3 |
| D-5 | **The import check** `scripts/check-scat-import.sh` *(default)*: runs R-1 to R-5 against the reference clone (it is not part of `scripts/check.sh` or CI, because the reference clone is outside the repository, as `scripts/check-refs.sh` is) | G1, G2 |
| D-6 | **The layout note** (a short section in `work-packages/WP4-import.md`): the workspace shape and the rule for how WP5 moves code out of the member | G4 |

## Requirements

| ID | Requirement | Checked by |
|---|---|---|
| R-1 | **History is present.** The commits of `ae1ba7d` (`git -C <ref> rev-list --count ae1ba7d`, 1533 at sizing) are all reachable from the join commit's second parent in byoo; their messages, authors and dates equal the source's in order; `git log --follow -- packages/scat-tools/src/scat_tools/<some module>` shows commits that predate the import; the join is a `--no-ff` merge commit recorded in D-2 | `scripts/check-scat-import.sh`: compare `rev-list --count`, and `git log --format='%an %ae %aI %s'` of the source against the imported second-parent lineage (after the commit map); `git log --follow` on a named module; `git cat-file -p <join>` shows two parents |
| R-2 | **The tree equals the source's, minus the excluded paths.** The tree at `packages/scat-tools/` equals `ae1ba7d`'s tree with the excluded paths (D-2 list, carve-outs applied) removed, byte for byte, including modes | `scripts/check-scat-import.sh`: `git archive ae1ba7d` extracted to scratch, the excluded paths removed, then `diff -r` against `packages/scat-tools/`: empty; and `git diff --stat` between `<join>^2:packages/scat-tools` after the exclusion step and the same tree: empty |
| R-3 | **Excluded paths are absent, and their history is kept.** No excluded path is tracked under `packages/scat-tools/` at `HEAD`, and each remains readable from the imported history (`git show <import-tip>:packages/scat-tools/work-packages/board.md`) | `git ls-files packages/scat-tools/<excluded>`: empty; `git show <import-tip>:<path>`: succeeds for one file per excluded path |
| R-4 | **The full suite is green and counted.** `scripts/check.sh` runs SCAT's full suite from the member and it passes; the baseline file records the exact command, its pasted output, and the counts. Later runs report the same passed count; a lower count means a test was lost and fails the step | Run `scripts/check.sh`, exit 0; `scripts/check-scat-import.sh` extracts the passed count from the last run's output and compares it to `baselines/scat-tools.md` |
| R-5 | **CI covers it.** The CI job that runs `scripts/check.sh` runs the imported suite; a run on `dev` is green | The CI run on the WP4 branch tip, named in the review |
| R-6 | **Root ruff does not touch the imported code.** `ruff check .` and `ruff format --check .` from the root do not reformat or lint the imported path (root exclusion, as a default, with the reason: no behaviour or format change); the imported path's own lint, under its own configuration, is run by `scripts/check.sh` as a separate step and passes | `scripts/check.sh` exit 0; `git diff --stat` of the member tree against the import tip is empty after a full `scripts/check.sh` run (nothing rewrote files) |
| R-7 | **The lock agrees.** `uv.lock` is updated for the workspace member and `uv lock --check` passes; the root `pyproject.toml` gains only the workspace declaration and the ruff exclusion, and adds no dependency; the member's `[project]` dependencies, groups and optional extras are byte-for-byte those of `ae1ba7d` | `uv lock --check`; `git diff <base> -- pyproject.toml` shows only those lines; `diff` of `packages/scat-tools/pyproject.toml` against `git show ae1ba7d:pyproject.toml`: empty |
| R-8 | **The sources are untouched.** `/Users/z/Documents/GitHub/scat-tools` and `ant-rdf` are not written to; the reference clone stays at `ae1ba7d` with a clean status; no worktree or remote of byoo points into them | `scripts/check-refs.sh` exit 0; `git -C <ref> status --porcelain` empty; `git worktree list` in each source repository lists no byoo path; `git remote -v` in byoo names no local source path after the import |
| R-9 | **A baseline failure is reported, not fixed.** If any SCAT test fails or errors under byoo's tooling at the baseline, the package stops short of green, reports the test, the output and its likely cause (environment, path, or lock resolution against SCAT's own lock), and changes no SCAT test or code. If the cause is in byoo's wiring (path, working directory, resolved versions), it is fixed in byoo's files | The baseline file lists every failing or erroring test by node id, or states none; the review compares it to a fresh run |
| R-10 | **The attribution scan is unchanged and passes over the imported range.** `scripts/check.sh`'s attribution step is not edited to special-case the import; imported commits are not rewritten to satisfy it; the count of matches in the imported history and tree is recorded (0 at sizing) | `scripts/check.sh` attribution step exit 0; `git log --format=%B <join>^2 | grep -ciE '^[[:space:]]*co-authored-by'` and the "generated" pattern: 0; recorded in D-2 |
| R-11 | **A failing SCAT test fails the check (reviewer's trial).** In a scratch clone of byoo at the WP4 tip, one SCAT test is broken (an assertion flipped); `scripts/check.sh` fails at the imported-suite step and names it; the scratch clone is then discarded | The trial's pasted output in the review, from a reviewer who did not write the wiring |
| R-12 | **WP5 can move code without churn.** A trial in a scratch clone: move one module (for example a leaf utility module) from `packages/scat-tools/src/scat_tools/` to `src/byoo/` with an import shim; no change to `pyproject.toml`, `uv.lock` or `scripts/check.sh` is needed to keep both suites green | The trial's pasted output in the review (the trial is not committed) |
| R-13 | **Nothing outside the blast radius changes.** The WP4 diff against its base touches only the files in "Blast radius" | `git diff --name-only <base>..HEAD` compared to the list, by the reviewer |

## Blast radius

The files this package owns, and nothing else:

- `packages/scat-tools/**` (new; the imported tree), and the history merged in behind it.
- `pyproject.toml` (the workspace declaration and the ruff exclusion only), `uv.lock`.
- `scripts/check.sh` (the minimal extension: run the imported suite and its own lint), `scripts/check-scat-import.sh` (new).
- `.github/workflows/ci.yml` only if the existing `scripts/check.sh` call does not cover the new step (for example a timeout); no other workflow.
- `baselines/scat-tools.md` (new), `work-packages/WP4-import.md`, `work-packages/WP4-import-commit-map.txt`, `work-packages/WP4-decisions.md`, `work-packages/WP4-review.md` (new).
- `work-packages/INDEX.md` and `work-packages/board.md`, by the PM, as bookkeeping.

Not touched: `src/byoo/`, `tests/`, `glossary.yaml`, `MISSION.md`, other packages' files, the reference clones, any other repository.

## Definition of good

<!-- Objective: the direction to push in. Aspirational. -->

- A reader who has never seen SCAT can run one command and see its whole suite pass, can read one file for the exact import and how to repeat it, and can follow any imported file back to the commit that wrote it. WP5 moves code with nothing to rearrange. The imported tree is so exactly SCAT's that a reviewer's `diff` finds nothing.

## Definition of good enough

<!-- Stopping criterion: when met, stop and present for review. Concrete and checkable. -->

- R-1 to R-13 met; D-1 to D-6 delivered; `scripts/check.sh` exits 0 and CI is green on the WP4 tip; the baseline record exists; the reviewer's trials (R-11, R-12) were run by a fresh reviewer; no open item remains.

## Definition of done

<!-- Outer loop: closed only by the supervisor's recorded acceptance. -->

Good enough is met, **no open item remains unresolved**, and the supervisor has accepted the work by the acceptance record above.

## Agent's defaults

<!-- Details the supervisor didn't state and that don't change whether the work does what they intend. Each is
marked *(default)* where it appears. The supervisor approves or changes this list as one decision. -->

- **Import method: a filtered-history merge.** On a scratch clone of the reference clone (made with `git clone --no-local`, outside the repository, in the session scratchpad), check out `ae1ba7d` as a branch, then run `git filter-repo --to-subdirectory-filter packages/scat-tools` (git-filter-repo `a40bce548d2c` is installed). Then in byoo, `git fetch <scratch> <branch>` and `git merge --allow-unrelated-histories --no-ff` into the WP4 branch. Reasons: it is the only method that makes `git log --follow` and `git log -- packages/scat-tools/<path>` show the original commits at the new path; `git subtree add` joins the original commits at their old root paths, so path history stops at the join; a squash import loses the history the mission default asks for. Cost: commit hashes are rewritten; the commit map (D-2) maps each original hash to its new one, and the join commit message states the source hash `ae1ba7defb2afe9e5aba1fcb3bcc5cda911e86a4`. *(default)*
- **History of the excluded paths is kept, the paths are not carried in the tree.** The filter step keeps all paths in the history (it does not prune the records), and a following `git rm -r` commit removes the excluded paths from the tree. Reason: this is the repository's own practice (`work-packages/README.md`: records are removed with `git rm`, and "git keeps them"), it keeps the imported commits whole (each commit's tree is SCAT's real tree at that time, so history-reading tools and `git show <hash>:<path>` work), and it needs no judgement about which records are history. The alternative, dropping the excluded paths from the history in the filter step (`--path-glob ... --invert-paths`), makes the imported history smaller and the commits that touched only records vanish; it is rejected because it rewrites what each commit contained, loses the commit that wrote each decision, and cannot be undone once the merge lands on `dev`. Cost: the pack grows by about 9 MB (source pack 9.02 MiB at sizing, of which `work-packages/`, `acceptance/`, `decisions/` and `research/` are the larger part); accepted. *(default)*
- **Path: `packages/scat-tools/`**, a uv workspace member with its own `pyproject.toml`, `uv.lock` carried as is (for tree equality; the resolution that counts is the root `uv.lock`), `src/scat_tools/`, `tests/`. Not `vendor/`: the code is not frozen third-party code; WP5 edits it and moves modules out of it. `src/byoo/` stays the base's, a sibling package at the root. *(default)*
- **Workspace shape.** Root `pyproject.toml` gains `[tool.uv.workspace] members = ["packages/*"]` and no dependency. The root suite (`tests/`, root `testpaths`) and the member suite (the member's `tests/`, its own `testpaths`) are run separately from `scripts/check.sh` (the member's with its own directory as the working directory, because its tests find their fixtures from the repository-root-relative paths of the tree, `Path(__file__).parents[n]`). The member's package name `scat-tools` is not renamed. WP5 moves code by editing imports and deleting from the member; the member `pyproject.toml` stays until its last module is gone. *(default)*
- **Extended check, minimally.** `scripts/check.sh` gains two steps after the existing `tests` step: the member's tests, and the member's own `ruff check` and `ruff format --check` under the member's configuration (as SCAT's CI runs them). The step names say so. SCAT's CI steps `scripts/sync_assistant.py --check` and `work-packages/check_metrics.py` are SCAT project-management checks, not part of the suite, and are not run; `work-packages/check_metrics.py` is carried only because a test loads it (OD1). `--frozen` is used on the `uv run` steps as the existing script does. *(default)*
- **Root ruff exclusion.** Root `[tool.ruff]` `extend-exclude` gains `packages/scat-tools`. Reason: no behaviour or format change to imported code; the member is checked under its own configuration (line length 100, `extend-exclude = ["research", "*.md"]`), which already passes at `ae1ba7d`. *(default)*
- **Excluded paths** (not carried in the tree): `work-packages/`, `decisions/` and `acceptance/`, the SCAT project's own records (the ACE's words: records are not carried), subject to the carve-outs of OD1; `.github/` (the four workflows would be inert at a subpath, and byoo's CI runs the suite); and SCAT's own project instructions and agent definitions (`CLAUDE.md`, `ORG.md`, `MISSION.md`, `.claude/`), because a nested `CLAUDE.md` is read by agents working under that path as instructions for byoo, which is wrong; these four are excluded only if the closure run shows no test reads them. Everything else is carried, including `research/` whole (about 1.9 MB, 414 files: at least eleven tests read vaults and fixtures under it, and trimming it saves little and risks breaking golden tests), `docs/`, `contracts/`, `ontology/`, `deploy/`, `skills/`, `scripts/`, `src/`, `tests/`, `pyproject.toml`, `uv.lock`, `mkdocs.yml`, `README.md`, `GLOSSARY.md`, `glossary.yml`. *(default)*
- **The closure run decides the carve-outs.** The executor imports into a scratch tree with the exclusions applied, runs the member suite, and adds back to the carried set exactly the files whose absence fails a test, each recorded in D-2 with the test that reads it. The sizing run found these readers of excluded paths: `tests/scripts/test_check_metrics.py` (`work-packages/check_metrics.py`), `tests/test_wp37_names.py` (a tracked file under `decisions/` containing an old name), `tests/docs/test_release_evidence.py` (`acceptance/release/evidence.md`), `tests/skills/test_wp31_probes.py` (`acceptance/probes/plan.md`), `tests/docs/test_chat_guides.py` (`acceptance/walkthrough-chat.md`). The list may be longer; the run decides. *(default)*
- **Baseline run.** The command is `uv run --frozen --package scat-tools pytest` from `packages/scat-tools/` (final form fixed by the executor and pasted in D-4), with no `-x`, no deselection, no `-p` plugin added, `-q` for the summary. At sizing, an archive extract of `ae1ba7d` ran 5008 tests passed and 16 skipped in 377 s before stopping at its first failure, which was an artefact of running outside git (`tests/test_wp37_names.py` calls `git ls-files`); the full count is therefore not yet known and is the baseline's job. Skips are recorded with their reasons; the baseline is "passed" and "skipped" counts, and the passed count is the number R-4 compares. *(default)*
- **Runtime of the check.** The member suite takes more than six minutes. `scripts/check.sh` runs it as one step; no parallel runner is added, because that would be a new dependency (a base-level choice, not this package's). If CI's default job limit is a problem, the executor reports it with the numbers and does not split the suite silently. *(default)*
- **Resolution differences.** The member resolves in the root's `uv.lock`, not its own, so resolved versions of `pydantic`, `PyYAML`, `rdflib`, `matplotlib`, `mcp` and others may differ from the member's own lock. The baseline is recorded under the root lock; a divergence from SCAT's own lock is listed in D-4 for information (R-9 applies if a test fails because of it). *(default)*
- **Attribution scan, no special case.** The scan's range is `origin/main..HEAD`, so the imported commits enter it at the first PR. The imported history and tree have no match for either pattern at sizing (0 trailers, 0 "generated by/with" lines), so no exclusion is needed and none is added. Imported commits are never rewritten for attribution; if a later re-import ever carried a match, the scan would not be edited here: it would be reported to the ACE as a tension between "history kept" and "no AI attribution lines" (OD-free, because it does not arise today). *(default)*
- **Branch and merge.** The work is done on a WP4 branch from `dev` and merged to `dev` by the PM under the merge gate with `--no-ff`; the join is a merge commit inside that branch. Pushes go to `dev` only. *(default)*
- **Units** *(default estimate; the PM may re-cut)*: U1 import and exclusion (scratch filter run, join merge, exclusion commit, closure run, D-2); U2 workspace wiring (root `pyproject.toml`, member run command, lock, R-6, R-7); U3 check and CI (`scripts/check.sh` extension, ci.yml if needed, R-4, R-5); U4 baseline and import check (D-4, D-5, R-1 to R-3, R-8, R-10); U5 independent review, including the trials R-11 and R-12. U1 then U2 then U3, with U4 after U3; U5 last. Five units, with wall time dominated by the six-minute suite run, repeated at U1 (closure), U3, U4 and U5, about a half day.

## Open decisions (for the supervisor)

<!-- Problem-level items only, resolved through the decision loop (`~/.claude/skills/CLAUDE.md`) before the scope gate. When empty, write: "None. Every item was resolved through the decision loop." -->

- **OD1. Records that SCAT's own tests read.** The ACE's instruction is that SCAT's work-package and decision records are not carried into the tree, and the mission requires the existing suite to pass unchanged (R-4: any changed test is listed with its reason and approved). At sizing, at least five tests read files under the records paths (`work-packages/check_metrics.py`, a file under `decisions/` that carries an old name, three files under `acceptance/`), so the two cannot both hold literally. Options: (a) carry only the files the suite reads, each listed with its reader, and nothing else of the records paths; the suite is unchanged. (b) carry nothing from those paths, and treat the failing tests as changed tests under R-4: each is listed, with its reason, for approval, and the baseline count is lower by the number deselected or edited. (c) carry the three records paths whole (about 2.6 MB), so that no test changes and no file selection is needed. The default for the rest of this scope is (a), but the choice changes what is delivered (what is in the tree) and how R-4's baseline is read, so it is put to the ACE rather than set as a default.

