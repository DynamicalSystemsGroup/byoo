# WP0 — Scope of work: Setup and persisted working agreements

| | |
|---|---|
| **Status** | DRAFT. Approved only by the recorded act below. Nothing in this package is executed before then. |
| **Supervisor (accountable)** | mzargham |
| **Repository** | `byoo` (`DynamicalSystemsGroup/byoo`); this document lives at `work-packages/WP0-scope-of-work.md` |
| **Approval record** | Verbal, quoted verbatim with the time in `work-packages/WP0-decisions.md` (MISSION OD-7). Under the mandate in `work-packages/driver-log.md` the ACE holds the gate and records the approval there. |
| **Acceptance record** | The same: verbal, quoted in `work-packages/WP0-decisions.md`; the ACE accepts on its own independent verification (fresh-context review). It lands on `dev`; the chief engineer sees it in the M1 pull request. |

## Purpose

The mission (`MISSION.md`) needs a working base to build on before any package that builds: a Python project that runs tests, a single check that keeps work honest, read-only copies of the two source repositories that D-1 reads, and working agreements that stop being "to be confirmed". WP0 puts these in place and only these. Outcome: a clean checkout runs one command that passes, D-1 can read both sources at recorded commits without any risk of writing to them, and `AGENTS.md`, `ORG.md` and the work-packages README no longer carry open "confirmed in WP0" markers.

It serves the mission's R-9 (test-driven steps need a test runner and a check), R-12 (physical choices by trade study, hence no dependency is chosen here) and the rule in `AGENTS.md` of no AI attribution (made checkable).

## Goals

- G1. **A runnable, test-driven project skeleton.** A Python package `byoo` with a test runner and a linter configured, a smoke test, and a reproducible lockfile, with no runtime dependency chosen.
- G2. **One check that keeps work honest.** A single local command that runs the tests, the lint and format checks, the lockfile check and the attribution rule, and the same checks run on pull requests into `main`.
- G3. **Reference sources for D-1, safe to read.** Read-only checkouts of scat-tools and ant-rdf at recorded commits, outside the repository, whose read-only state is checkable.
- G4. **Visible work state.** A board that shows each unit of work, its agent, branch, state, dependencies and completion.
- G5. **Working agreements settled.** The branching rule, the tooling pin and the team-organisation details are confirmed and no longer marked as awaiting WP0.

## Non-goals

- Any base code, or any other code beyond the smoke test.
- Importing any scat-tools code or history (driver-log, 20 Dec 07:15: that is done when the breakdown says what is brought).
- Choosing any dependency, runtime or development beyond the test runner and linter (R-12).
- Any change to GitHub repository settings (branch protection, required checks, secrets).
- Any merge to `main`, tag or release.
- Writing `.claude/agents/pm.md` (it already exists) or changing its content.
- Any content of D-1 to D-8, including reading the reference checkouts for findings.

## Deliverables

| ID | Deliverable | Serves |
|---|---|---|
| D-1 | **Python scaffold:** `.python-version`, `pyproject.toml`, `src/byoo/`, `tests/` with a smoke test, ruff and pytest configuration, `uv.lock` *(default)* | G1 |
| D-2 | **The check command**, plus its attribution-rule script and exclusion list *(default: `scripts/check.sh`)* | G2 |
| D-3 | **CI workflow** `.github/workflows/ci.yml` | G2 |
| D-4 | **Board** `work-packages/board.md` | G4 |
| D-5 | **Reference checkouts and record:** two read-only worktrees outside the repository, `work-packages/references.md` (paths, commit hashes, how to verify), and the verification command *(default: `scripts/check-refs.sh`)* | G3 |
| D-6 | **Settled agreements:** the marker edits listed under R-9 in `AGENTS.md`, `ORG.md` and `work-packages/README.md`, and the `INDEX.md` row for WP0 | G5 |
| D-7 | **WP0 records:** `work-packages/WP0-decisions.md` (verbatim approval and acceptance) and `work-packages/WP0-review.md` | process |

## Requirements

Requirements are functional. Tool names, paths and file layouts are defaults, listed below, not requirements.

| ID | Requirement | Checked by |
|---|---|---|
| R-1 | **Scaffold.** The project is a Python 3.12 package `byoo` in a `src/` layout, importable after `uv sync`, with `tests/` holding a passing smoke test (import the package, assert it exposes a version) | `uv sync && uv run python -c "import byoo"`; `uv run pytest` exits 0 and reports at least one test |
| R-2 | **No dependency chosen.** The project declares no runtime dependencies; the development group holds only the test runner and linter | `uv run python -c "import tomllib,sys;p=tomllib.load(open('pyproject.toml','rb'));sys.exit(bool(p['project'].get('dependencies')))"` exits 0; inspection of the dev group |
| R-3 | **Reproducible lock.** `uv.lock` is committed and agrees with `pyproject.toml` | `uv lock --check` exits 0; `git ls-files uv.lock` lists it |
| R-4 | **One check command.** One documented local command runs, in order: tests (`uv run pytest`), lint (`uv run ruff check .`), format (`uv run ruff format --check .`), lock agreement (`uv lock --check`) and the attribution rule (R-5), and exits non-zero if any fails. It runs from a clean checkout with only `uv` and `git` installed | `scripts/check.sh` exits 0 on `dev`; make each of the five fail in a scratch clone (a failing test, a lint error, a misformatted file, an edited dependency, a trailer) and confirm a non-zero exit naming the failed step |
| R-5 | **Attribution rule is checked.** The check fails if any commit message in the checked range carries a `Co-Authored-By` trailer, or any commit message or tracked file carries an AI-attribution line ("Generated by/with" naming an AI tool or model, e.g. Claude, ChatGPT, Copilot, an AI). Ordinary uses of the words ("views generated by the compiler") are not flagged, and neither are the files that state the rule itself (ACE amendment before approval) | In a scratch clone: add a commit with a `Co-Authored-By:` trailer, and separately a tracked file containing a "generated by" line; the check exits non-zero for each. On `dev` as it stands it exits 0 with the rule-stating files present |
| R-6 | **CI on merges.** A GitHub Actions workflow runs the R-4 check on pull requests into `main`, installing only what the check needs. Lint and tests also run on pushes to `dev` if that costs no extra configuration *(default)* | Inspection of `.github/workflows/ci.yml` (triggers, one job running the R-4 command); `uv run --with pyyaml python -c "import yaml;yaml.safe_load(open('.github/workflows/ci.yml'))"` exits 0. A first CI run is not required for WP0 |
| R-7 | **Board.** `work-packages/board.md` holds a units table with the columns unit, agent, branch, state, waits on, done, and a row for WP0's own work | `grep -c "^| Unit | Agent | Branch | State | Waits on | Done |" work-packages/board.md` prints 1 |
| R-8 | **Read-only references.** scat-tools is checked out detached at `ae1ba7d` and ant-rdf at the head of `upgrade/5-parity` (hash recorded), each outside the repository, and `work-packages/references.md` records each path, repository, hash and the verifying command. The read-only property is checkable: in each, `git status --porcelain` is empty and `HEAD` equals the recorded hash | `scripts/check-refs.sh` exits 0, and exits non-zero after `touch <ref>/x` in a reference (then remove `x`) or after a checkout of another commit in it; `git -C /Users/z/Documents/GitHub/scat-tools status --porcelain` and `worktree list` are unchanged from before WP0 (and likewise for ant-rdf); no path in `references.md` is inside `/Users/z/Documents/GitHub/byoo` |
| R-9 | **Agreements settled, exactly these lines.** The "to be confirmed" markers are removed or replaced by the settled statement: `AGENTS.md` line 21 (branching; the sentence "*(Default, following tradespace; to be confirmed in WP0.)*" is removed); `AGENTS.md` line 25 (tooling; "*(Pinned in WP0.)*" is replaced by the pin: Python 3.12, uv, ruff, pytest, the check command); `ORG.md` line 6 (the sentence "Details here are *(default)* until WP0 confirms them" is removed); `ORG.md` line 17 ("written in WP0" becomes a plain reference to the existing `.claude/agents/pm.md`); `work-packages/README.md` line 16 ("details confirmed in WP0" is removed) and line 15 (the approval record is stated: verbal, quoted in `WPn-decisions.md`, per OD-7). No other line in these files changes | `git diff <WP0 base>..HEAD -- AGENTS.md ORG.md work-packages/README.md` shows only those lines; `grep -n "WP0\|to be confirmed\|Pinned" AGENTS.md ORG.md work-packages/README.md` shows no remaining awaiting-WP0 marker |
| R-10 | **Nothing outside the blast radius changes, and the base stays empty.** The set of files changed by WP0 is within the blast radius below; `src/byoo/` holds only what R-1 needs; no file from scat-tools or ant-rdf is copied in | `git diff --name-only <WP0 base>..HEAD` is a subset of the blast radius; `git ls-files src` lists only `src/byoo/__init__.py` and any `py.typed`; `scripts/check.sh` exits 0 |
| R-11 | **No outward effects.** WP0 pushes only to `dev`; no merge to `main`, tag, release or GitHub setting changes | `git rev-parse origin/main` after WP0 equals its value before WP0 (recorded in `WP0-review.md`); `git tag` lists no new tag; no `gh api` write call is made |

### Blast radius

WP0 owns these files and no others:

- New: `.python-version`, `pyproject.toml`, `uv.lock`, `src/byoo/__init__.py`, `tests/test_smoke.py`, `scripts/check.sh`, `scripts/check-refs.sh`, `.github/workflows/ci.yml`, `work-packages/board.md`, `work-packages/references.md`, `work-packages/WP0-decisions.md`, `work-packages/WP0-review.md`.
- Edited, only the lines in R-9 plus the WP0 row: `AGENTS.md`, `ORG.md`, `work-packages/README.md`, `work-packages/INDEX.md`; and `.gitignore` if the scaffold needs entries (for example `.ruff_cache/`, `.pytest_cache/`).
- Outside the repository: the two read-only reference clones at the paths in `references.md`. Nothing is written to the supervisor's scat-tools or ant-rdf repositories, not even git metadata (ACE amendment before approval).

Not touched: `MISSION.md`, `glossary.yaml`, `notes/`, `.claude/`, `work-packages/driver-log.md` (the ACE logs calls there, outside the unit's files), `work-packages/MISSION-decisions.md`, and the contents of scat-tools and ant-rdf.

## Definition of good

- The first thing a new contributor or agent does, `uv run` the check, works in one step and says plainly what failed and why. Every later package inherits a quick, honest feedback loop, and the reference checkouts cannot be damaged by accident. The agreements read as settled, not provisional.

## Definition of good enough

- R-1 to R-11 are met with their checks run and the output recorded in `WP0-review.md`.
- `scripts/check.sh` exits 0 on `dev` and fails, as R-4 and R-5 describe, in the scratch-clone trials.
- `scripts/check-refs.sh` exits 0, and the hash recorded for ant-rdf is the head of `upgrade/5-parity` at the time of checkout.
- The listed lines of R-9 are changed and no others.
- WP0 is pushed to `dev` and `work-packages/INDEX.md` is updated.

## Definition of done

Good enough is met, **no open item remains unresolved**, and the supervisor has accepted the work by the acceptance record above.

## Agent's defaults

Each is marked *(default)* where it appears, except those that appear only here. The supervisor approves or changes this list as one item.

1. Python 3.12 pinned in `.python-version`; `pyproject.toml` with build backend and name `byoo`; a `[dependency-groups] dev` holding `pytest` and `ruff` only; ruff and pytest configured in `pyproject.toml` (R-1, R-2). *(default)*
2. The package layout is `src/byoo/__init__.py` exposing `__version__`, and one smoke test `tests/test_smoke.py` (R-1). *(default)*
3. The check is a shell script `scripts/check.sh`, not a justfile (`just` is not installed here, and a script has no extra dependency) (R-4). *(default)*
4. Check order and range: tests, lint, format, lock, attribution, stopping at the first failure and naming the step; the commit range is `origin/main..HEAD` when `origin/main` exists, otherwise all commits (R-4, R-5). *(default)*
5. Attribution rule implementation: case-insensitive `grep -E` for `^co-authored-by:` over `git log --format=%B`, and for `generated (by|with)` followed on the same line by an AI tool or model name (claude, anthropic, chatgpt, openai, copilot, gemini, an? ai\b) over commit messages and `git ls-files`. The files that state the rule are excluded by an explicit list at the top of the script (`AGENTS.md`, `ORG.md`, `work-packages/README.md`, the WP scope and decisions files, and the script itself); the script builds its patterns from fragments so it does not match itself. Adding a file to the list needs a reason in the commit message (R-5). *(default)*
6. CI: one job on `ubuntu-latest` using `astral-sh/setup-uv` and running `scripts/check.sh`; triggers are `pull_request` into `main` and `push` to `dev` (R-6). The attribution step needs full history, so the job checks out with `fetch-depth: 0`. *(default)*
7. Board layout: the table columns in R-7, state values `todo`, `active`, `review`, `merged`, `blocked`, and one row per unit (R-7). *(default)*
8. Reference paths: `/Users/z/Documents/GitHub/byoo-refs/scat-tools` and `/Users/z/Documents/GitHub/byoo-refs/ant-rdf`, created by `git clone` from the local repositories, then `git checkout --detach <hash>` (R-8). A clone reads its source and writes nothing to it. *(default; ACE amendment before approval, replacing `git worktree add`)*
9. Reference ant-rdf commit: head of `upgrade/5-parity`, found in `/Users/z/Documents/GitHub/ant-rdf` (branch exists locally and as `origin/upgrade/5-parity`; head at drafting `d71b34ea76413a44764623ee583852debfe4e067`; the executor re-reads it at checkout and records what it finds) (R-8). *(default)*
10. `scripts/check-refs.sh` reads paths and hashes from the table in `work-packages/references.md`, and is not part of the CI check because the references live outside the repository (R-8). *(default)*
11. The read-only property is enforced by checking, not by file permissions; making the worktrees read-only at the filesystem level is optional and not required (R-8). *(default)*
12. The exact lines of R-9 are those found at drafting (AGENTS.md 21 and 25; ORG.md 6 and 17; work-packages/README.md 15 and 16); if a line has moved the executor edits the same sentence and says so in `WP0-review.md` (R-9). *(default)*
13. `INDEX.md` gets WP0 set to scoped and approved, then accepted, per its own convention (D-6). *(default)*
14. The R-6 check parses the workflow with `uv run --with pyyaml`, which adds no project dependency (R-6). *(default)*
15. Branching is confirmed as stated in `AGENTS.md` (`dev` for day-to-day, `main` only by merge of a pull request from `dev`), without protection rules, since settings are out of scope (R-9). *(default)*

## Open decisions (for the supervisor)

None. Every item was resolved through the decision loop.
