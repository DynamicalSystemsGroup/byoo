# WP2: acceptance review

Fresh-context reviewer, independent of the units. Reviewed at `dev` 6f39cbfd (all WP2 units merged), worktree branch `WP2-review`, 2026-12-20. Against `work-packages/WP2-scope-of-work.md`; approval is recorded in `WP2-decisions.md` (ACE, 08:15, under the mandate). This review does not accept the work and writes no decision: acceptance and the three decisions are the ACE's.

**Recommendation: recommend acceptance with the listed gaps noted**, after the ACE records a decision (or an explicit deferral) for TS-1, TS-2 with TS-4, and TS-3. Until then good enough is not met on its last line, and no dependent package starts.

## Commands run (all on this worktree, 2026-12-20)

| Check | Result |
|---|---|
| `uv run python docs/trade-studies/check_studies.py --root docs/trade-studies --require-joint` | `0 failure(s), 0 warning(s) in 3 study file(s)`; R-1 to R-9, R-11 to R-14 ok for every study (it resolves the reference checkouts at `byoo-refs`, outside the repository) |
| `ts1_scoring.py`, `ts2_ts4_scoring.py`, `ts3_scoring.py`, `joint_scoring.py`, each with `--check` and plain | all exit 0; "tables equal the script output" for the four documents |
| Spike TS-1: `uv run --with pyshacl==0.40.2 --with rdflib==7.6.0 python docs/trade-studies/spikes/ts1/requiredfrom_shacl.py` | "10 of 10 cases equal the oracle"; every output line occurs in the study |
| Spike TS-1 oracle: `PYTHONDONTWRITEBYTECODE=1 uv run --isolated --no-project --python 3.12 --with pydantic --with PyYAML --with rdflib python .../scat_oracle.py` | exit 0, 10 cases; every line occurs in the study |
| Spike TS-2: `uv run python docs/trade-studies/spikes/ts2-ts4/two_clones.py` | exit 0; merge and signing results as quoted (11 lines, all in the study) |
| Spike TS-3: `uv run --with rdflib==7.6.0 --with PyLD==3.3.0 --with PyYAML==6.0.5 python .../roundtrip.py` | exit 0; every output line occurs in the study |
| `uv run ruff check .`; `uv run ruff format --check .`; `./scripts/check.sh` | "All checks passed!"; "65 files already formatted"; lint, format, lock, attribution all pass |
| Install commands of R-3 (seven distinct, `--isolated --no-project --python 3.12`) | rdflib, pyshacl, PyLD, PyYAML, eventsourcing, pyoxigraph import; **pyrudof 0.3.50 fails** (libssl dylib not found), as the TS-1 study says |
| Red test (scratch copy of the repository files, outside the worktree) | baseline 0 failures; delete heading `## Robustness` from TS-3: `FAIL R-1 ts3-serialization.md: heading "Robustness" is missing`; delete all `[D]` sources of TS-1: `FAIL R-9 ... alternative D has 0 source(s); at least 2 are needed`; edit a score table cell: caught by `ts1_scoring.py --check` (not by `check_studies.py`, as R-6 assigns) |

## Requirements

| Requirement | Verdict | Evidence | Open items |
|---|---|---|---|
| R-1 Sections | met | checker R-1 ok x3; the headings exist in order (TS-3: `## Question and scope` ... `## Sources`, lines 7 to 241) | the checker accepted a heading renamed `## Robustness notes` (prefix match); see gap 6 |
| R-2 Real alternatives | met | five alternatives each in TS-1 (A to E), TS-2 (A to E), TS-3 (A to E); TS-4 P, Q, R, S; each with a reuse-as-is row and a name with version or `repo@hash`; TS-1 line 100 keeps all three D-1 9.2 seeds, drops TopQuadrant with a reason; TS-2 and TS-3 seeds covered | none |
| R-3 Available and stable | met | checker R-3 ok; four facts and access dates in each stability table; installs run: 6 of 7 import; pyrudof fails and the study marks it (TS-1 line 85). Sampled facts re-fetched below | scat-tools and ant-rdf marked as failing facts (no release, no licence file for scat-tools; no release for ant-rdf); the studies say so and score them down |
| R-4 Criteria traced | met | checker R-4 ok (weights sum, ids resolve against mission, D-1 tables, review K1 to K7, four kinds tagged) | weights are the analyst's proposals, the ACE's to change |
| R-5 D-1 evidence used | met | checker R-5 ok x3; TS-1 line 24 cites G-5, G-10, K-021, X-1 to X-12, AC-10, X-38, TS-1 and has the "does not bear" line 26 | none |
| R-6 Scores reproduced | met | all three `--check` exit 0, tables equal; checker counts cell reasons | none |
| R-7 Robustness stated | met | Robustness section and `Robustness verdict:` line in each; numbers equal the script (R-6 diff). Verdicts: TS-1 not robust (C 61.1% of random weights, A 33.5%); TS-2 not robust (B 43.6%); TS-3 not robust (A 45.6%, E 23.6% with scores perturbed); TS-4 robust to its uncertain cell, 47.6% of random weights | none; verdicts follow from the numbers |
| R-8 Recommendation, not decision | met | each study says it is a recommendation and the ACE decides in `WP2-decisions.md`; every alternative has a loser reason and an observable trigger; every study has `Decision: pending`, nothing decided | triggers are observable except "the ACE judges B's attribution not to meet K5" (TS-2 E) and "the ACE accepts a dump as reviewable" (TS-2 C), which are decisions by the ACE, acceptable |
| R-9 Sources | met | checker R-9 ok (forms, at least two per alternative, `repo@hash:path` resolves with `git show`); sample of seven fetched (below) | the sample was drawn by this reviewer from all three studies |
| R-10 Spikes bounded | partly | one spike per study in the studies' text; all four scripts under `spikes/`, commands reproduce the quoted output; `pyproject.toml` and `uv.lock` untouched by WP2 units | TS-1 holds two scripts (`requiredfrom_shacl.py` and `scat_oracle.py`, the second as the oracle check on the first), over "at most one spike"; the oracle command uses unpinned `--with pydantic --with PyYAML --with rdflib`, against "`==<version>`"; it imports `scat_tools` from the reference checkout on `sys.path` (read only, no bytecode written). Gap 4 |
| R-11 Coupling | met | `joint-consistency.md`: dependency table, matrix, 500 combinations ranked, verdict line, mission check table; `joint_scoring.py --check` ok; checker R-11 ok. Each study has "Assumptions about the other studies" | the matrix was not individually re-derived; the checker and script agree with it |
| R-12 Mission D-6 content | met | TS-2/TS-4 study table at line 116 has the four storage items, a "Hard-wires SCAT's vault?" column, the four D-6 qualities as criteria, two stages stated with reason (default 11); checker R-12 ok | none |
| R-13 Index | met | `README.md` lists every study and script, run commands, status "pending the ACE's decision", names the D-6 study; checker R-13 ok | status line to be updated by the ACE's merge after the decisions (default 18) |
| R-14 Scripts plain | met | scripts import only the standard library plus each other (import scan: collections, difflib, random, itertools, argparse, ast, csv, subprocess, pathlib, re, sys, os); ruff and check.sh pass; deterministic (twice-run, equal); `pyproject.toml`, `uv.lock` not changed by any WP2 unit commit | the changes to both since 2a0fea8 are `b00e7b49 WP4-U1` (workspace), not WP2 |
| R-15 Test first | partly | `fixtures/` with a good fixture, `run_fixtures.py`, `test_tradelib.py`, commit `c4feb44b` precedes the studies; my red test failed as required for heading and sources | I did not re-run `run_fixtures.py`'s full defective set nor read the unit reports pasted red/green; checkable on request |
| R-16 Terms and form | met | studies name the glossary terms and list proposed additions (TS-1 line 20, TS-3 line 13); `grep` for emoji and for "co-authored" or "generated by" in `docs/trade-studies`: none; attribution check passes | none |
| R-17 Boundary | met | every WP2 unit commit (`^WP2-U[0-9]`, outside `packages/`) touches only `docs/trade-studies/`; `git diff --name-only 2a0fea8..HEAD` for MISSION.md, AGENTS.md, ORG.md, glossary.yaml, src, tests, `docs/d1-*`, notes, references.md: empty; `scripts/` and `.claude/agents/pm.md` changed in the range by WP4-U1/U2, not by WP2 units | the board row commit (6f39cbfd) is the PM's and allowed; 14 commits named `WP2-U5/U6` in the range are the imported scat-tools history under `packages/scat-tools` (a name collision, not WP2) |

## Deliverables

| ID | Verdict | Evidence |
|---|---|---|
| D-1 TS-1 study and script | met | `docs/trade-studies/ts1-conformance-engine.md` (234 lines), `ts1_scoring.py` |
| D-2 TS-2 with TS-4 (mission D-6) | met | `ts2-ts4-canonical-store-and-process-state.md` (383 lines), `ts2_ts4_scoring.py` |
| D-3 TS-3 | met | `ts3-serialization.md` (272 lines), `ts3_scoring.py` |
| D-4 Joint | met | `joint-consistency.md` (487 lines), `joint_scoring.py` |
| D-5 Library and checker | met | `tradelib.py`, `check_studies.py`, with `fixtures/` |
| D-6 Index | met | `README.md` |
| D-7 Records | partly | `WP2-decisions.md` holds only the scope approval; this file is the review. The three decisions are not recorded (gate: the ACE) |

## Good enough

| Item | Verdict | Note |
|---|---|---|
| R-1 to R-17 met, scripts run | met with R-10 and R-15 partly | above |
| D-1 to D-7 delivered | met except D-7 decisions | the ACE's |
| Each study and the joint view carry recommendation, losers, triggers; none a decision | met | |
| Sample of five sources resolves and supports | met | seven fetched, none replaced |
| Failed stability, non-robust verdicts, vault hard-wiring stated and carried | met | below in this review |
| The ACE has recorded a decision or deferral for TS-1, TS-2/TS-4, TS-3 | **not yet** | the one open line; WP2 is not accepted before it |

## Source sample (fetched 2026-12-20)

| Study | Source | Claim in the study | Result |
|---|---|---|---|
| TS-1 | `https://pypi.org/pypi/pyshacl/json` | 0.40.2 of 2026-10-28; releases 2026-01-16, 07-08, 07-28, 10-28; Apache-2.0 | supports (releases and dates identical; licence text Apache 2.0) |
| TS-1 | `https://api.github.com/repos/RDFLib/pySHACL` | last commit 2026-10-28, Apache-2.0 | supports (`pushed_at` 2026-10-28T22:07:57Z, SPDX Apache-2.0) |
| TS-1 | `https://pypi.org/pypi/pyrudof/json` | 0.3.50 on 2026-12-19; Apache-2.0 or MIT | supports (0.3.50 uploaded 2026-12-19; `MIT OR Apache-2.0`) |
| TS-2 | `https://api.github.com/repos/DynamicalSystemsGroup/scat-tools/license` | 404, no licence file | supports (HTTP 404; repository API reports `license: null`, last push 2026-12-07, 0 stars) |
| TS-2 | `https://pypi.org/project/pyoxigraph/` | 0.5.14 uploaded 2026-12-09, MIT or Apache-2.0 | supports (JSON index: 0.5.14 on 2026-12-09, `MIT OR Apache-2.0`); `pypistats` 1,364,534 downloads equals the study |
| TS-2 | `https://api.github.com/repos/mzargham/ant-rdf` | pushed 2026-09-16, 3 stars, 2 forks | supports (identical) |
| TS-3 | `https://raw.githubusercontent.com/digitalbazaar/pyld/master/CHANGELOG.md` | 4.0.0 unreleased: RDFC1.0, rdflib dependency, breaking N-Quads change | supports (header "4.0.0 - unreleased", `RDFC10`, added `rdflib` dependency, "BREAKING ... removed pyld.nquads") |
| TS-3 | `https://pypi.org/pypi/PyYAML/json` | 6.0.5 of 2026-12-15, MIT | supports (6.0.5 on 2026-12-15, MIT) |

## The ACE's three decisions

Each study is a recommendation; the weights are the analyst's.

**TS-1 conformance engine.** Recommended **C**: pySHACL for every rule that is a shape, plus one declared rule form (tier, threshold, waivability) applied by the base's runner (3.74). Robustness: not robust, C leads A by 0.10, and C and A are the same engine, so the question is whether to build the runner; the lead flips to A if C's C5 cell is 3, or if C3 exceeds 0.22, C4 0.20 or C8 0.16. Measured: the SHACL half, 10 of 10 cases equal to SCAT's own checker; the other 30 rule ids, the fixes and the runner are not.
Losing and revisit: A pySHACL as is (3.64) if the port shows all but two of SCAT's 31 rules are shapes; B SCAT's catalogue (2.42) if scat-tools cuts a tagged release under an OSI licence with rules as data; D rudof (2.52, pyrudof does not import here) if it imports on clean macOS and Linux and equals the oracle; E Jena (3.32) if the base adds a JVM for another reason. C: pySHACL no release for 12 months (last 2026-10-28) or the port fails the oracle.

**TS-2 with TS-4 (mission D-6).** Recommended TS-2 **B** deterministic Turtle per scope, ant-rdf's form (3.58), TS-4 **R** process records in the store (3.62). Robustness: TS-2 not robust (B wins 43.6% of random weightings; C1 above 0.31 puts A first); TS-4 robust to its uncertain cell, R leads under both runner-up TS-2 conditions. B does not hard-wire SCAT's vault; A does.
Losing and revisit: TS-2 A Markdown vault (3.06) if the weight of fit to SCAT passes 0.31 or scat-tools gets a licence and a release; C quad store (3.33) if pyoxigraph releases 1.0 or a committed N-Quads dump is accepted as the reviewable form; D event log (3.30) if a rule reads past events; E event files in git (3.36) if the weight of traceability passes 0.21. B: the largest ANT case loads in more than 5 seconds in CI, or ant-rdf has no commit for 6 months. TS-4 P separate file (3.34) if the weight of D5 passes 0.31; Q fields in the record (2.80) if OD-8 is amended; S git history (2.96) if the base holds only X_P; R: two clones moving a stage produce a fork a check cannot detect.

**TS-3 serialization.** Recommended **A** frontmatter with Markdown tables (3.55), with **E** (pages as authoring surface plus canonical N-Quads exchange form, 3.50) offered beside it as the ACE's choice. Robustness: not robust, A leads E by 0.05; E rests on no measurement of its adapter. Under a Turtle store E collapses to B.
Losing and revisit: B deterministic Turtle (3.45) if TS-2 selects Turtle per scope; C JSON-LD 1.1 (3.10) if a pairing needs a JSON-only consumer; D canonical N-Quads (3.10) if the joint study rejects an adapter or PyLD 4.0.0 is released. A: scat-tools still has no licence file when the base depends on its reader, or ANT needs n-ary record kinds pages cannot carry.

**Joint verdict** (500 combinations ranked; reading aid only). On the matrix reading the recommended set (TS-1 C, TS-2 B, TS-3 A, TS-4 R) is jointly feasible but costly (14.49, two costly pairs: a converter for TS-2 B with TS-3 A; n-ary conventions for TS-3 A with TS-4 R). On the strict reading (pages must stay the canonical hand-written form) TS-2 B with TS-3 A is incompatible, the recommended set is not feasible, and the joint recommendation differs: TS-3 B or E. The clean reading is TS-1 C, TS-2 B, TS-3 B, TS-4 R (14.39, no costly pair). The study asks the ACE to decide TS-2 and TS-3 together, and the judgement behind it is whether SCAT's hand editing of pages is part of the first release. TS-1 and TS-4 can be decided on their own. TS-3 E with TS-2 B is not a distinct option (it collapses to B).

## Findings that may amend the mission (mission R-10 candidates)

1. **scat-tools has no licence file** (GitHub licence API 404; `license: null`; no licence field in `pyproject.toml`). This blocks reuse of its reader or rules in this public repository, and lowers TS-1 B, TS-2 A and TS-3 A. For the chief engineer through the ACE: add a licence, or accept that every SCAT-derived reuse is by re-derivation.
2. **Under TS-2 B, SCAT's authors lose hand editing of Markdown pages**, which the mission's definition of good ("SCAT's users notice nothing") names. D-6 contemplates a local Markdown cache; nothing scored a cache read back into the store. Candidate for a later study or an addition to the SCAT pairing.
3. **The write path from a hand-edited page's `status` field to a process record (TS-4 R)** and what it means for attributable writes (review K5) is scored by no study (joint study, "Not scored"). It is the largest cost under TS-3 A or E with TS-4 R.
4. **Mission D-2 consequence of TS-1 C:** a process ontology declares an ordered status set and a threshold form, and the contract names the runner's rule record. Mission R-12 holds with three builds named (runner, process record types, and under E the pages adapter).
5. **Stability marks:** ant-rdf has no release (so TS-2 B and TS-3 B reuse "as is" an unreleased project of ours); pyrudof fails to import on this macOS host (libssl); PyLD 4.0.0, which adds RDFC-1.0, is unreleased (3.3.0 offers only URDNA2015).

## Gaps and observations

1. The three decisions are not yet recorded (D-7, good enough). The ACE's.
2. All three recommendations are "not robust" and each leading margin is 0.05 to 0.10; TS-1 C scores a runner that is not built, TS-3 E scores an adapter that is not built, the joint sum carries four sets of weights. The studies say so; the numbers do not settle the choice.
3. Reproducibility depends on `byoo-refs` beside the repository (as `scripts/check-refs.sh`); the checker fails without it (26 R-4 and R-9 failures in a scratch copy without `--refs`). Not a defect of WP2 as scoped; say so in the index.
4. R-10: the TS-1 study has two spike scripts and one unpinned oracle command (see table). Accept as is (the second script validates the first against SCAT's own checker; no dependency added) or pin the oracle versions.
5. R-3 coverage: stability of the non-Python alternatives (Jena, TopQuadrant) is taken from page fetches; this review re-fetched only the sample above.
6. `check_studies.py` accepts `## Robustness notes` for `## Robustness` (prefix match), so a renamed heading is not caught. A defect in a tool of the studies, minor.
7. Out of scope changes: none by WP2 units. The branch is clean against the blast radius.
8. Not checked: R-15's pasted unit reports; the full defective-fixture run; reading every cell reason of every score table (read: TS-1 C3 and the TS-3 C6 rows; the reasons are consistent with the sources fetched).

Dispositions for the gaps are the ACE's under the decision loop; observations 3 to 8 can go as one item ("accept as is, or pick any to act on").
