# WP4: review report

| | |
|---|---|
| **Scope of work** | `work-packages/WP4-scope-of-work.md` (amended by `WP4-decisions.md`: OD1 option (a); verification tiers, `--full` is what the merge gate and CI run) |
| **Scope approval verified** | `WP4-decisions.md`, row "Scope approval (ACE, under the mandate)", Sun 20 Dec 2026, 08:15, "Approved as amended". The scope names the ACE as holder of both gates under the mandate in `driver-log.md`; this is a recorded verbal act, not a PR merge |
| **Work reviewed** | `dev` at `fb765276` (units WP4-U1 `aba534d2` and WP4-U2 `da1ef2da` merged). Review worktree: branch `WP4-review` at `fb765276` |
| **Reviewer** | fresh context, did not build WP4; reviews only, accepts nothing |
| **Supervisor / acceptance** | the ACE records acceptance in `WP4-decisions.md`; mzargham accepts by merging the M2 PR |

## Evidence produced for this review

| Run | Result |
|---|---|
| `scripts/check-scat-import.sh` (reference clone `/Users/z/Documents/GitHub/byoo-refs/scat-tools`), no log | every line `ok`, "import check passed" (R-1, R-2, R-3, R-6, R-7, R-8, R-10; R-4 skipped, no log) |
| `./scripts/check.sh --full` at `fb765276`, on macOS, log saved at `/private/tmp/claude-501/s/347766081206/scratchpad/full.log` | exit 0, 7:49 wall; `5741 passed, 26 skipped in 0:07:43`; "scat-tools: 5741 passed, 26 skipped, total 5767 equals the baseline"; member lint "All checks passed!", member format "260 files already formatted"; "check passed" |
| `scripts/check-scat-import.sh <that log>` | `ok   R-4 scat-tools: 5741 passed, 26 skipped, total 5767 equals the baseline`; "import check passed" |
| `./scripts/check.sh` (fast) | exit 0 ("check passed", lock and attribution steps ran) |
| `git status --short -- packages` after the full run | empty (nothing rewrote the member) |
| `gh run list --branch dev`; `gh run view 50640908476 --log` | run 50640908476 on `fb765276` (the current tip): success; `5734 passed, 33 skipped`, "scat-tools: 5734 passed, 33 skipped, total 5767 equals the baseline", "check passed" |
| Judge trials with `scripts/check.sh --scat-judge` on synthetic summary lines | `1 failed` fails; `1 error` fails; 5740 passed + 26 skipped (one test lost) fails; 5733 + 33 fails; 5741 + 25 skipped fails; 5734 + 33 passes; 5741 + 26 passes |

## Deliverables

| ID | Verdict | Evidence |
|---|---|---|
| D-1 | met | `packages/scat-tools/` on `dev`; join `0ed307ac` has two parents (`2a0fea81`, `e0b140c7`) and its message names the source hash `ae1ba7de...`; 975 tracked files in the source, 771 carried |
| D-2 | met | `work-packages/WP4-import.md` has source URL and hash, filter-repo version `a40bce548d2c`, exact commands, excluded paths with reasons, carve-outs with readers, attribution counts; `work-packages/WP4-import-commit-map.txt` has 1533 lines |
| D-3 | met | `pyproject.toml` diff against the pre-WP4 base `2a0fea81`: only `[tool.uv.workspace] members = ["packages/*"]` and `extend-exclude += "packages/scat-tools"` (with comment); `uv.lock` updated, `uv lock --check` passes; `scripts/check.sh` has the `--full` steps; `ci.yml` changed by one line (`scripts/check.sh --full`) |
| D-4 | met | `baselines/scat-tools.md`: command, output, counts, wall time, date, byoo commit, skip reasons, differing resolved versions. My run reproduces 5741 passed, 26 skipped |
| D-5 | met | `scripts/check-scat-import.sh` runs and passes (above); it is outside `check.sh` and CI |
| D-6 | met | layout note in `WP4-import.md`; it states the limit that a shim needs byoo in the environment (see finding F-2) |

## Requirements

| ID | Verdict | Evidence | Open items |
|---|---|---|---|
| R-1 | met | script: join has two parents; 1533 = 1533 commits; map old hashes equal the source's `rev-list`, new hashes equal the second-parent lineage; author, committer, dates and messages equal commit by commit. My sample with `git log --follow` (5 files, oldest commit shown): `src/scat_tools/cli.py` 34 commits back to `d2357c4` (2026-11-23, equals the source's own oldest); `pyproject.toml` 8 commits to `21990c3b` (2026-11-23); `README.md` 8 to `738545b3` "Initial commit"; `ontology/scat.ttl` 20 to `f0d27968` "Add SCAT TBox"; `tests/test_wp37_names.py` 1 (single commit, authored 2026-11-28 by Michael Zargham) | none |
| R-2 | met | script: `e0b140c7:packages/scat-tools` tree object equals `ae1ba7d^{tree}`; `ls-tree -r` at HEAD (771 files, modes and blob ids) equals the source's minus exclusions plus carve-outs; `diff -r` of the source archive (exclusions applied) against `HEAD:packages/scat-tools` is empty | none |
| R-3 | met | script: for each of the 8 excluded paths nothing is tracked beyond the carve-outs and one file per path is readable from `e0b140c7` | none |
| R-4 | met on its intent; partly on its wording | `--full` on macOS: 5741 passed, 26 skipped; CI: 5734 passed, 33 skipped; both total 5767 and both judged "equals the baseline". The wording "later runs report the same passed count" is no longer literally true: the passed count differs by platform (7 `needs_mac`/`osacompile` tests skip on `ubuntu-latest`). The new rule (no failures or errors; passed plus skipped equals `Total:`; skipped between `Skipped:` and `Skipped:` plus `Environment-skips:`) still fails a lost test, because a lost test lowers the total (judge trials above). Its slack: on a Mac up to 7 tests could turn into skips undetected, and any 7 skips pass on Linux; WP4-U2 records this as a known limit | F-1: the scope text for R-4 should be read as amended (the ACE records it) |
| R-5 | met | `ci.yml` runs `scripts/check.sh --full`; run 50640908476 on dev tip `fb765276`: success, exit "check passed". CI runs on `dev` before `da1ef2da` failed at the count step (the old rule, see `gh run view 50637455363`); the first success is `50640243332` after the rule change | none |
| R-6 | met | `./scripts/check.sh` and `--full` pass root `ruff check .` and `ruff format --check .` (root excludes the member), member lint and format pass under its own configuration; `git status -- packages` empty after the full run | none |
| R-7 | met | `uv lock --check` ok (also in check.sh "lock" step); root `dependencies = []`; member `pyproject.toml` equals `git show ae1ba7d:pyproject.toml` (cmp, in the script); root diff limited to the workspace declaration and exclusion | none |
| R-8 | met | script: `check-refs.sh` exit 0; reference clone `status --porcelain` empty (I also counted 0 lines); neither `scat-tools` nor `ant-rdf` lists a byoo worktree; `git remote -v` names no local path | none |
| R-9 | met (nothing to report) | baseline lists 0 failures; my run 0 failures | none |
| R-10 | met | script: trailers 0, generated-lines 0, in tree 0; `check.sh` attribution step is unmodified in intent (patterns unchanged; `ATTRIBUTION_EXCLUDE` unchanged) and passes | none |
| R-11 | partly (reviewer's trial reduced) | The scope asks for a flipped assertion in a scratch clone and a full `--full` run (about 8 min). I did not run it. I read `scat_suite()` in `scripts/check.sh` (nonzero pytest exit returns that code, the `step` wrapper prints "FAILED: <name>" and exits 1), and ran the judge on synthetic failing summaries (failed, error, lower total all rejected). CI history shows the step fails and names itself ("FAILED: scat-tools tests (packages/scat-tools, full suite)", runs 50639560341 and 50637455363, under the old count rule) | the genuine trial is not run by this review; ACE decides whether the code reading plus the CI failures suffice |
| R-12 | not checkable here | not run (cost; the scope allows reviewer's judgement only on "if cheap"). By reading: a module move needs no change in `pyproject.toml`, `uv.lock` or `check.sh`, but the member declares no byoo dependency, so a shim `from byoo.x import ...` works only when the root step has installed byoo first (the layout note says this and narrows its own claim) | F-2 |
| R-13 | met | WP4 commits other than the import (list from `git log --no-merges ^e0b140c7 2a0fea81..fb765276 --grep=WP4 --name-only`): `.github/workflows/ci.yml`, `pyproject.toml`, `uv.lock`, `scripts/check.sh`, `scripts/check-scat-import.sh`, `baselines/scat-tools.md`, `work-packages/WP4-import.md`, `work-packages/WP4-import-commit-map.txt`, `work-packages/board.md` (bookkeeping, listed in the blast radius), and the tree under `packages/scat-tools/`. All are in the blast radius. `src/`, `tests/`, `glossary.yaml`, `MISSION.md` unchanged against `2a0fea81` (`git diff --stat` empty). `pyproject.toml` diff is limited as required | none |

## Definition of good enough

| Item | Verdict | Evidence |
|---|---|---|
| R-1 to R-13 met | partly | R-1 to R-3, R-5 to R-10, R-13 met; R-4 met on intent (F-1); R-11 and R-12 trials not run by this review |
| D-1 to D-6 delivered | met | table above |
| `scripts/check.sh` (the amended `--full`) exits 0 | met | my run, exit 0 |
| CI green on the WP4 tip | met | run 50640908476 on `fb765276`, success |
| baseline record exists | met | `baselines/scat-tools.md` |
| trials R-11, R-12 run by a fresh reviewer | not met by this review | see R-11, R-12; the ACE may commission them |
| no open item remains | not yet | findings below |

## Outside the scope

- **Out-of-scope changes:** none found in the WP4 commits. `.claude/agents/pm.md` differs between `2a0fea81` and `fb765276` but is not touched by any WP4 commit (not WP4's).
- **Non-goals touched:** none. No code, test or dependency change in the member (R-2, R-7); `src/byoo/` and `tests/` untouched; no write to the reference or source clones (R-8).
- **Carve-out list against readers (OD1 a):** the eight carried files each have a reader in SCAT's tests, confirmed by my grep of `packages/scat-tools/tests` for the excluded paths: `check_metrics.py` and `metrics.jsonl` (`tests/scripts/test_check_metrics.py`), `decisions/log.md` (`tests/test_wp37_names.py`), `acceptance/release/evidence.md` (`tests/docs/test_release_evidence.py`), `acceptance/probes/plan.md` (`tests/skills/test_wp31_probes.py`), `acceptance/walkthrough-chat.md` (`tests/docs/test_chat_guides.py`), `acceptance/residue-sweep.md` (`tests/docs/test_residue_patterns.py`), `MISSION.md` (`test_release_evidence.py`). No test reads `ORG.md`, `CLAUDE.md`, `.github/` or any other file of the excluded paths (`test_wp47_template.py` mentions a `.claude/` path inside a template, not the member's). Nothing else from the excluded paths is carried (R-2 and R-3 scripts).

## Observations (not counted as failures)

- **F-1. R-4 wording.** R-4 says later runs "report the same passed count". CI and Mac legitimately differ (5734 vs 5741). The amended rule keys on the total and a skip range, and honours the intent that a lost test fails the step. The scope text was not amended in `WP4-decisions.md` (the change is in WP4-U2's commit `00eb12ea` and `baselines/scat-tools.md`); the verification-tier amendment does not mention it. Known limit, recorded by WP4-U2: skips are judged by count, not per test, so up to 7 tests could turn into skips undetected on a Mac, and any 7 skips on Linux.
- **F-2. WP5 and the byoo dependency.** The member has no dependency on byoo (R-7 forbids editing its `pyproject.toml`). A WP5 shim into `src/byoo/` works only while the root step installs byoo first (true under `--full`, CI and the merge gate; false for `uv run --package scat-tools pytest` alone, which fails at collection). WP5 needs a decision: keep the order, or add the dependency to the member and relax R-7. R-12's claim is narrowed accordingly.
- **F-3. SCAT's `MISSION.md` is carried** at `packages/scat-tools/MISSION.md`, because `test_release_evidence.py` reads it. It is an exception to the scope's own wording ("excluded only if no test reads them"), is recorded in `WP4-import.md`, and the layout note says it is SCAT's. An agent working in that path could read it as instructions; accepted by the records, but the ACE should confirm.
- **F-4. Licence.** scat-tools has no licence file (`ls packages/scat-tools | grep -i licen` returns nothing), so byoo now carries 771 files without a stated licence. This is not in the scope; it matters before any public release.
- **F-5. CI cost.** CI runs about 5.5 minutes per push to `dev` with `--full`; earlier runs failed on the old count rule (50636602492, 50637205016, 50637455363, 50638225895, 50639560341) before WP4-U2 fixed it.
- **F-6. Pack size.** `git count-objects`-level growth was not measured by this review; the scope accepted about 9 MB.
- **F-7. Judge limits.** The judge accepts `deselected` and `xfailed` counts (they do not enter the total) so a test deselected by configuration lowers passed and fails the total check; a test moved to xfail would lower passed and also fail. Both are caught indirectly; no gap found.

## Open decisions (for the supervisor)

- **G-1.** R-11 and R-12 trials were not run by this review (scope calls for a fresh reviewer's pasted trial output). Options: accept as is (evidence by code reading, CI history and judge trials) / fix before acceptance (run the two trials) / follow-up work package (R-12 with WP5).
- **G-2.** F-1: R-4's wording versus the count rule. Options: accept as is (record an amendment in `WP4-decisions.md`) / fix before acceptance / follow-up.
- **G-3.** F-2, F-3, F-4: decisions for WP5 (byoo dependency), the carried SCAT `MISSION.md`, and the missing licence. Options: accept as is with a note / fix before acceptance / follow-up work package.

## Gap dispositions

Not yet resolved: the decision loop with the ACE is the next step; dispositions are not set by this reviewer.

| Gap | Disposition | Reason or follow-up |
|---|---|---|
| G-1 | open | ACE to decide |
| G-2 | open | ACE to decide |
| G-3 | open | ACE to decide |

## Recommendation

Do not recommend acceptance yet, only because the gaps have no disposition; once G-1 to G-3 are resolved I would recommend acceptance with the listed gaps noted. Every requirement except R-11 and R-12 is met with evidence I produced (full run green on macOS, CI green on the dev tip, import check passes, history and tree equal the source), and no out-of-scope change or touched non-goal was found.

Acceptance is the supervisor's act, recorded as named above. This report does not accept the work.
