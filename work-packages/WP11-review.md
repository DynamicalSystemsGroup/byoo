# WP11 — Review report

| | |
|---|---|
| **Scope of work** | `work-packages/WP11-scope-of-work.md` |
| **Scope approval verified** | The ACE's approval under the chief engineer's mandate, quoted at Fri 25 Dec 2026, 13:53 in `work-packages/WP11-decisions.md`, committed at 161912c4 (13:53:46); the scope is unchanged since (`git diff 5492bb8e..HEAD -- work-packages/WP11-scope-of-work.md` is empty) |
| **Work reviewed** | `dev` at 083c0535 (gate63). WP11's own commits: ddc6b5cc, c32b1091, 5b3af75d, 6b5a959d (count script and test, U2); bfb36120, e5d43ccf, c80bdc40 (guide check, U3); 4e7779e0, c7444f98, 41b0a88c, a89d9dcf (concept audit, U1); merges of `dev` into the unit branches (9b0efbdf, 0d5ac584, 254eb8f3) |
| **Supervisor (accepts)** | mzargham, through the ACE under his mandate |
| **Acceptance record** | The ACE's acceptance, quoted with its time in `work-packages/WP11-decisions.md` |

Reviewed by a fresh reviewer at Fri 25 Dec 2026, 17:28 (New York). WP11 is judged against its own scope and against `MISSION-2.md` as approved at 71d4fdca, which the audit was written to (its last commit, a89d9dcf, came before directions 55 to 57). What those directions put in question is under Observations.

## Deliverables

| ID | Verdict | Evidence |
|---|---|---|
| D-1 | met | `notes/mission-2/research/concept-audit.md` (311 lines): sources with listing commands; a source-to-row table; 83 rows with id, concept, where it lives, verdict, level and part, reason; a summary count by verdict (18 kept, 20 block, 35 moved out, 10 removed; 14,998 lines); the M3 baseline table |
| D-2 | met | `notes/mission-2/research/spdg-check.md`: the five R-15 criteria with finding, evidence and gap flag; docstring lint counts; the guide's other practice; a closing list of nine gaps ordered by phase-4 work, each with its fix |
| D-3 | met | `scripts/count_core.py`: `.py` lines under `src/byoo`, the core dependencies, the three process modules and each package's lines; tree by default, `--ref`, `--json` |
| D-4 | met | `tests/scripts/test_count_core.py`: five tests, two asserting the M3 figures at `5dc1b1a0`, skipped with a stated reason where the ref is absent |

## Requirements

| ID | Verdict | Evidence |
|---|---|---|
| R-1 | met | Re-ran the audit's listing commands at `5dc1b1a0` and checked each item against the source-to-row table by script: 67 modules, all mapped, and every line figure equal to `git show \| wc -l` (the two split modules, `assembly/pair.py` 408 + 36 = 444 and `process/attachments.py` 197 + 39 = 236, add up); 294 `__all__` names in 19 modules, 0 unmapped; 118 glossary terms at M3 plus 8 since (126 at the tip), 0 unmapped and none extra; 84 contract ids (PC, DC, CC, AX), 0 unmapped. Module lines in the table sum to 14,998 |
| R-2 | met | Script over the concept table: 83 rows, 6 cells each, no empty cell; every verdict one of the four (counts sum to 83); the per-verdict line sums (3,754; 6,390; 4,075; 779) equal the summary table. Each reason cites a mission G, R, D, the primer, the Intent or a measured fact |
| R-3 | met | Read against `MISSION-2.md` as approved: no domain content kept in the base (kept rows are checks, the pipeline, refusals, the no-coupling default, mechanism apart from policy); no removed row is one a requirement needs (CN-44's deviations go through the one store per R-8 and R-9; CN-72's export survives as CN-71 for R-1); no kept row is out of scope. No contradiction found |
| R-4 | met | Every row touching a trade-study choice is worded "Proposed disposition for D-2 ... a trade-study choice stays D-2's" (CN-14, -15, -21, -28, -29, -51, -58, -65 to -68, -73); `rdflib` and `pyshacl` appear as today's facts, not reasons. CN-28's "action split" for SCAT is a disposition of an example class, not a physical choice |
| R-5 | met | `uv run pytest tests/scripts -q`: 5 passed. `uv run python scripts/count_core.py --ref 5dc1b1a0`: `core_lines 14998`, `dependencies pyshacl rdflib`, heavy 358, agentic 258, light 255, with the three paths of the scope. Cross-checked by hand: `git show` of the 67 files at `5dc1b1a0` piped to `wc -l` gives 14998 |
| R-6 | met | `uv run python scripts/count_core.py` on the tree: exit 0, `core_lines 15029`, equal to `find src/byoo -name '*.py' ... \| wc -l` (15029). `--ref nosuchref`: exit 1, `count_core: not found: ref nosuchref`. A tree without `src/byoo`: exit 1, `count_core: not found: src/byoo`. Imports are standard library only (`argparse`, `json`, `re`, `subprocess`, `sys`, `tomllib`, `pathlib`). One edge case leaks a traceback (G-2) |
| R-7 | met | `PROCESS_MODULES` is the one table, commented "Change it here and nowhere else"; the test reads it from the script; lines are `count(b"\n")`, the `wc -l` measure |
| R-8 | met | Each finding cites a path, a command or a guide page. Re-ran: the numpy-convention `D` lint gives 791 errors with the record's per-rule counts exactly; the missing-docstring rules give 200 (D102 103, D107 37, D105 36, D101 17, D103 7); 217 underscore defs; `mkdocs.yml` and `src/byoo/py.typed` absent; no `authors`, `classifiers` or `urls` in `pyproject.toml`; no docs step in CI; 0 `Parameters` sections. All five R-15 criteria appear |
| R-9 | met | `git show --stat` of each of WP11's eleven non-merge commits lists only `notes/mission-2/research/concept-audit.md`, `notes/mission-2/research/spdg-check.md`, `scripts/count_core.py`, `tests/scripts/test_count_core.py`; nothing under `src/`, `packages/`, `docs/` or `pyproject.toml`. The merge commits carry `dev`'s other work into the unit branches, not WP11's |
| R-10 | met | `./scripts/check.sh --checks` (lint, format, lock, attribution, contracts, architecture trace, vocabulary): `check passed`. `uv run --frozen ruff format --check` on D-3 and D-4: "2 files already formatted"; `ruff check`: "All checks passed!". `tests/scripts` lands in `s4-rest` (`scripts/shards.py coverage`: shards equal the tree, 27,487 ids) with no change to `shards.py`. The full fast tier was not run here (load); gate63's macOS re-gate is green and Linux CI on 083c0535 was pending at 17:28 (G-3). No attribution lines in the four files or their commits. The audit states no private source was opened; nothing in it is borrowed from one |

## Definition of good enough

| Item | Verdict | Evidence |
|---|---|---|
| R-1 to R-10 met, each check run and its output noted in the records or in `WP11-decisions.md` | not met as delivered; supplied by this review | R-1 to R-10 are met (above). R-1, R-2, R-5's hand count and R-8 have their commands and outputs in the two records; R-5 and R-6's test run, R-9's diff check and R-10's check run were noted nowhere in WP11's records or `WP11-decisions.md` (it holds only the approval). This review records them (G-1) |
| Every verdict has a reason; every gap is flagged; the count test is green on the tree and on the ref | met | No empty reason cell (R-2 script); nine gaps flagged GAP-1 to GAP-9 in D-2; 5 passed locally, and the script exits 0 on the tree and at `5dc1b1a0` |

## Outside the scope

- **Out-of-scope changes:** none. WP11's commits touch only the four deliverable paths. `count_core.py` adds a `--repo` option the scope did not ask for (6b5a959d, used by the test's throwaway repository); it is inside D-3's path and harmless.
- **Non-goals touched:** none. No change under `src/byoo`, `packages/`, `docs/` or `pyproject.toml`; no architecture or interface contract drawn; no tool named as a reason (D-2's ProperDocs note asks no decision); no research index, catalogue outline or spike; `packages/scat-tools/` read only at its process module (`instance.py` line 314).

## Observations (not counted as failures)

- **Directions 55 to 57 put some verdicts in question** (G-4 to G-7):
  - Direction 56 dropped SCAT preservation from R-11. CN-21, CN-28, CN-41, CN-51 and CN-60 give R-11 as half their reason ("SCAT keeps its behaviour"). The verdicts stand on their other grounds, but the restatements they plan for SCAT (the exemption as an admissible action, the done move split by role, SCAT's adapter keeping all-or-nothing) may no longer be needed.
  - Direction 56 dropped D-9. CN-75 moves the user-testing method "under D-9", which no longer exists, so in effect it is removed. G7 now reads "drawn from the existing processes and domains where the product needs them", so CN-40, CN-41, CN-60 and CN-74, which send content to a SCAT or vault example class, assume an example that may not be built.
  - Direction 57 asks for a core as small and simple as possible. The audit's "block" verdict lets a block sit "inside the base or beside it" and does not say which, and blocks hold 6,390 lines (42.6%). The largest are the hardening layer (CN-65 to CN-68, 2,407 lines), the rule runner (CN-34, 938) and the default store (CN-58). Direction 57 now presses WP13 to put each block outside the core package unless it is needed there.
  - R-12 now compares "each example's process entry ... where one exists". The script still pins all three M3 process modules, including the heavy one (scat-tools). Under direction 56 that one may get no counterpart. R-7's one table keeps the change to one place in phase 7.
  - Direction 55 does not touch the audit's verdicts. `byoo-surface` appears only as the name of today's package (CN-69 to CN-71), and the script reports packages by directory name.
- The audit has 83 rows, a little above the scope default's "about 40 to 80" (G-8).

## Open decisions (for the supervisor)

- **G-1.** Good-enough item 1: the outputs of R-5, R-6, R-9 and R-10 were not noted in WP11's records or decisions file. This review now records them. Options: accept as is / fix before acceptance / follow-up work package.
- **G-2.** `count_core.py --repo DIR`, where DIR has no `packages/`, exits 1 with a Python traceback instead of a `count_core: not found` message (`Tree.packages` lists the folder without the `Missing` check the other readers have). R-6's stated cases pass. Options: accept as is / fix before acceptance / follow-up work package.
- **G-3.** Linux CI on 083c0535, the merge that carries D-3 and D-4, was pending at 17:28. Options: accept as is / fix before acceptance / follow-up work package.
- **G-4 to G-7.** The directions' effects on verdicts (Observations, first bullet: SCAT preservation dropped; D-9 dropped and G7 reworded; a small core and the place of blocks; R-12's process-entry table). Options: accept as is / fix before acceptance / follow-up work package.
- **G-8.** 83 rows against the default's "about 40 to 80". Options: accept as is / fix before acceptance / follow-up work package.

## Gap dispositions

Proposed by the reviewer. The ACE decides, and records each in `WP11-decisions.md`.

| Gap | Disposition (proposed) | Reason or follow-up |
|---|---|---|
| G-1 | accept as is | This review runs and records each check with its output, and the acceptance record can cite it. Nothing in the deliverables changes |
| G-2 | follow-up (a small fix unit, test first) | A defect, so it should be fixed. It lies outside R-6's stated cases and is two or three lines in `Tree.packages`, so it need not hold acceptance |
| G-3 | accept once Linux CI on 083c0535 is green | CI is part of every gate. Locally the count test and `check.sh --checks` pass. If CI is red on these files, fix before acceptance |
| G-4 to G-7 | accept as is; WP13's scope carries them | The audit is a dated research record, correct against the mission it was written to. WP13 starts from it, so WP13's scope should name these rows and the place of blocks under directions 55 to 57. R-12's table is phase 7's one-place change |
| G-8 | accept as is | "About" 40 to 80. The four extra rows are `a` sub-rows that split a module between a declaration and its check |

## Recommendation

Recommend acceptance with the listed gaps noted, once Linux CI on 083c0535 is green. The reasons: all four deliverables exist at their paths, and R-1 to R-10 are met with re-run evidence. The concept list is complete against all three sources. The count reproduces M3 exactly on the ref and runs on the tree. No non-goal was touched. The one good-enough shortfall (G-1) is a missing note of check outputs, which this review supplies. The directions' effects (G-4 to G-7) belong to WP13, not to this record.

Acceptance is the supervisor's act, recorded as named above. This report does not accept the work.
