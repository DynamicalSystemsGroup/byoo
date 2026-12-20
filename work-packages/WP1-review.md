# WP1 — Review report

| | |
|---|---|
| **Scope of work** | `work-packages/WP1-scope-of-work.md` (IDs are local to WP1; "mission R-n" is `MISSION.md`) |
| **Scope approval verified** | `work-packages/WP1-decisions.md`: ACE approval under the mandate, Sun 20 Dec 2026 07:17 New York, "Approved as amended" (three amendments recorded). The scope names a decisions file, not a PR, so the record was read. Scope locked at `dcb6499` per `INDEX.md`. |
| **Work reviewed** | branch `dev` at `aeeee7e`; fresh clone at `/private/tmp/claude-501/s/347766081206/scratchpad/wp1acc`; range `dcb6499..dev` |
| **Supervisor (accepts)** | mzargham (via the ACE's recorded acceptance, then the milestone M1 PR merge) |
| **Acceptance record** | Verbal, quoted in `WP1-decisions.md`. No acceptance entry exists yet (correct: this review precedes it). |

Reviewer: fresh-context subagent, not the builder. Mutating trials ran only on copies of `docs/` under `/private/tmp/claude-501/s/347766081206/scratchpad/mut/`. The reference clones were only read (`git status --porcelain` empty in both before and after).

## Deliverables

| ID | Verdict | Evidence |
|---|---|---|
| D-1 record | met, with open items (see gaps G-1, G-2) | `docs/d1-commonality-variability.md`, 453 lines: method (s2), findings (s1, s3), coupling inventory (s4), policy inventory (s5), ANT gaps and narrative (s6), OD-9 (s7), input coverage (s8), AC and TS candidates (s9), glossary additions (s10), input list (s11), open items (s12). Its status line still says "Draft for acceptance review". |
| D-2 classification table | met | `docs/d1-classification.csv`, 518 rows; header `id,kind,path,lines,class,reason,ref_hash`; counts recomputed: mechanism 135, domain 176, process 76, mixed 131 (match s1). |
| D-3 check scripts | met | `docs/d1-checks/{README.md,assemble.py,check.py,run_all.sh}`; output under R-14. |
| D-4 WP1 records | partly, as expected | `WP1-decisions.md` holds the approval and no acceptance entry; `WP1-review.md` is this file. |

## Requirements

| ID | Verdict | Evidence |
|---|---|---|
| R-1 | met | `check.py schema` PASS. Trials on copies: unknown class `bogus` -> `FAIL schema (R-1): 1 failure(s)`; a `mixed` row with reason "no split here" -> `FAIL schema (R-1): 1 failure(s)`. |
| R-2 | met | `check.py coverage` PASS (66 modules, `contracts/`, `scat.ttl` terms, lifecycle stages, L1-L20). Trial: deleting one row -> rc=1. |
| R-3 | met | `check.py terms` PASS (terms derived by script, string literals only). Not trialled by a literal-specific mutation; the coupling and policy mutations also exercise literal lookups. |
| R-4 | met | `check.py resolve` PASS. Trial: `lines` set to `1-99999` -> rc=1. All rows carry `ref_hash` `ae1ba7d`. |
| R-5 | met | `check.py coupling` PASS. `grep -c requiredFrom` at `ae1ba7d` agrees with the record's nine (s4.1). Trial: deleting `X-4x` rows -> rc=1. Derived edge status added as `X-42` during execution (12.0). |
| R-6 | met | `check.py policy` PASS; s5 table maps every survey "Policy in code" location to rows; further locations added (`P-20` to `P-54`). |
| R-7 | met | `check.py gaps` and `gap-refs` PASS. Trial: empty verdict -> rc=1. Sampled all 6 scope candidates against ant-rdf `d71b34e` (see Sampling). 14 gaps, each with a verdict and evidence; one `unknown` (G-7) with what would settle it. |
| R-8 | met | s6.2 and `ant-findings.md` s2: "domain vocabulary", with SCAT and ANT evidence, resolvable (see Sampling). |
| R-9 | met, one part weak | Each input file is named (script trial: renaming one path -> rc=1). K1-K7 each judged against SCAT (s8.1). Six questions answered (s8.2). OD-8 and OD-9 applied; OD-9 ant sources sampled and resolve. Weak: only five of the variation points of the review's section 3 were tested ("the others were not tested row by row", s8.1); the prior art is partly read by survey and `gds-core` was not read (s8.2, 12.11). |
| R-10 | met | `git diff dcb6499..dev --stat -- MISSION.md` is empty; `MISSION.md` is not in `git diff --name-only dcb6499..dev`. AC-1 to AC-10 each carry id, need, evidence, mission item (s9.1). |
| R-11 | met | s9.2 TS-1 to TS-4 are candidates ("none is a choice"; "storage is D-6; the engine is mission R-12"). `grep -niE "decided|we choose|will use|should use|we adopt|the choice is"` over the record and `ant-findings.md`: no match. |
| R-12 | met, with a caution | `check.py breakdown` PASS (190 cited ids). Trials: `C-945` and `AC-77` in section 11 -> `FAIL breakdown (R-12)`. Caution: see gap G-4. |
| R-13 | met, with notes | s10 lists proposed additions and leaves `glossary.yaml` unchanged (`git log dcb6499..dev -- glossary.yaml` is empty). Uses of mechanism, domain ontology, process ontology, coupling constraint and state space follow the glossary. See gap G-6 on "policy". |
| R-14 | met | `docs/d1-checks/run_all.sh` in the fresh clone: PASS assemble, schema, coverage, terms, resolve, coupling, policy, gaps, gap-refs, breakdown; rc=0; `git status --porcelain` clean afterwards (assembly is reproducible). 8 of 8 mutation trials returned rc=1 against baseline rc=0. `pyproject.toml` last touched by WP0 commits (`34348d4`, `0a58215`), not WP1; scripts use `uv run --with rdflib`. |

`scripts/check.sh` (repo check): `1 passed`, ruff `All checks passed!`, `29 files already formatted`, lock ok, `attribution check passed`; rc=0.

## Sampling (done independently)

- **10 random classification rows** (seed 7): `T-020`, `K-060`, `T-093`, `C-050`, `C-075`, `K-002`, `T-063`, `C-060`, `O-012`, `C-039`. I read the cited lines at `ae1ba7d`. Nine are supported. `C-039` (`fix.py:16-31`, `head_for`) is classed `process` but is mostly string formatting that reads the decider table; `mixed` or mechanism with a process table is arguable. `T-093` (`lifecycle.md:271-273`, risks note) is classed mechanism though it is prose about a risk; harmless.
- **Six candidate gaps** against ant-rdf: G-1 (`material-semiotics-core.ttl:181-185` Characterization, a reified n-ary relation) holds. G-2 (`:41-45` one `Actant` class) holds. G-3 (`:192-203` Perspective, Practice; `authoredUnder` at `:477-483`) holds. G-4 (`ONTOLOGICAL_COMMITMENTS.md:108-111`, `verify.py:208-214` refusal for Tier-1, `:395-398` expiry; only wiki pages and no waiver instance are committed) holds. G-5 (cross-reference code in `verify.py`) cited; not independently re-read beyond the path. G-6 `git grep -iE "lifecycle|\bstage\b"` over `src`, `ontology`, commitments, `adr` finds only unrelated prose ("perspective", "Roles ... stage" occurrences are not lifecycle), so "ant has no lifecycle" holds. Verdicts are justified by evidence, not argument.
- **Narrative finding:** `scat.ttl:179-185` (Narrative is a page type with `scat:key "narrative"`), `tbox.py:176-179` ("the one page type that tells edges"), `graph.py:543-551` (derived status) read and match. `git grep -c '"narrative"' ae1ba7d -- src/scat_tools` gives 55 lines in 15 files, matching "about 55". ANT line refs `:47-51` (Network), `:92-96` (Inscription), `:181-185`, `:477-483` match the roles named. The finding rests on two pairings and says so.
- **Section 11 ids** (5 inputs: 3, 8, 14, 17, 22): ids resolve; `X-30`/`X-31`/`P-2`/`P-3` are the done guard rows as described; `O-036`, `P-35`, `O-044`, `T-058` match item 8 including the STAGE_TOOLS disagreement. Items 3, 14, 17, 22 are inputs (constraint, seam, risk). Item 8 is a candidate seam. None is a work package. Items 19 and 21 are borderline (see G-4).
- **OD-9 sources** (`cli.py:872`, `CLAUDE.md:64`, `settings.json:13`, `ant-ingest/SKILL.md:15, 36-40`, `ant-gvrn/SKILL.md:24+`) read; they say what s7 says.

## Definition of good enough

| Item | Verdict | Evidence |
|---|---|---|
| R-1 to R-14 met, every script run, output kept in this review | met | tables above; run output pasted above |
| D-1 to D-4 delivered at their paths, each traced to a goal | met (D-4 acceptance entry pending by design) | paths listed under Deliverables |
| No gap without a verdict, no policy location unclassified, no module unclassified | met | `gaps`, `policy`, `coverage` PASS |
| Unresolved `unknown` verdicts listed with what would settle them, each routed | met | G-7 in 12.1, routed to input 20 (spike) and D-5 |

## Definition of done: "no open item remains unresolved"

**Cannot hold as the record stands.** Section 12 lists the following as unresolved (the record says "Not settled here" or gives only "what would settle it"):

- 12.1 G-7 verdict `unknown` (routed, but not settled).
- 12.2 `STAGE_TOOLS`: mechanism, process or policy; three parts and the survey disagree (`P-33` vs `O-037` vs `T-058`).
- 12.3 eleven overlay-versus-classification class disagreements on the same lines (record advises sizing from the finer class).
- 12.7 `lifecycle.toml` has no instance in the repository at `ae1ba7d`.
- 12.9 narrative literal counts are not reconciled between two measures.
- 12.10 `mixed` line splits by sentence are approximate; input 24 repeats this.
- 12.11 prior art partly read by survey; `gds-core` not read.
- Informational, resolved by wording: 12.8 (15 vs 20 transitions), 12.12, 12.13, 12.14, 12.15; 12.4 to 12.6 are resolved (12.0).

Each needs a disposition by the ACE: close with a reason, route to the breakdown, or fix.

## Outside the scope

- **Changes outside the blast radius in `dcb6499..dev`** (WP1-attributable):
  - `docs/d1-parts/` (13 files: `rows-*.csv`, `notes-*.md`, `gaps.csv`, `ant-findings.md`, `coupling-policy.md`): an extra staging area, not in the blast-radius list. The record cites the parts by id, and `assemble.py` builds the three CSVs from them. Flagged.
  - `work-packages/board.md`: WP1 rows and unit states (not listed in the WP1 blast radius; the board is WP0's).
  - `work-packages/driver-log.md`: ACE calls (expected by the mandate).
  - `work-packages/INDEX.md`: row 1 "in execution" (allowed "when it lands"; this is earlier).
  - `scripts/check.sh`, 2 one-line commits (`4bedfc1`, `5ec1f7e`, labelled WP0-U1): attribution scan exclusions for `WP0-review.md`; WP0 repair made during WP1.
- The remaining names in `git diff --name-only dcb6499..dev` (`.github/`, `.gitignore`, `.python-version`, `AGENTS.md`, `ORG.md`, `pyproject.toml`, `scripts/check-refs.sh`, `src/byoo/`, `tests/`, `uv.lock`, `work-packages/{README,references}.md`) belong to WP0 commits.
- **Non-goals touched:** none found. `MISSION.md`, `glossary.yaml`, `notes/`, the reference checkouts, `src/` base code and `pyproject.toml` are unchanged by WP1. No decision on storage or conformance engine.

## Observations (not counted as failures)

- The record's own note (s1) says it "adds no analysis beyond" the parts. The narrative finding and several verdicts are thus the units' text re-stated; I sampled the evidence myself and it held.
- `scat.ttl` has no `lifecycle.toml` instance (12.7). OD-8's "stage is a separate file" is evidenced by `stage.py:32,91-111` only.
- The `P-` "policy inventory" holds six rows classed mechanism or domain (3 + 3). "Policy" in the glossary is who may do what and when; the inventory is better read as "policy-in-code candidates".
- Section 12.14 says the record's id check is "a separate script, reported with the unit"; the `breakdown` subcommand does this and I trialled it. The wording is stale.
- Checks are existence and range checks; they cannot tell whether a `reason` or a class is right. That rests on inspection, which I sampled (10 rows).

## Open decisions (for the supervisor)

- **G-1.** Section 12 unresolved items (list above; "no open item remains" cannot hold) — options: accept as is (each with a reason) / fix before acceptance / follow-up work package or route to the breakdown.
- **G-2.** `docs/d1-parts/` is an extra staging area outside the blast radius, and `assemble.py` depends on it — options: accept as is (keep as the source of the tables, amend the scope) / fix before acceptance (move or fold into `docs/`) / follow-up.
- **G-3.** `board.md` and `scripts/check.sh` edits sit outside the WP1 blast radius — options: accept as is / fix / follow-up.
- **G-4.** Section 11 items 19 ("needs a recorded trade study before any storage work") and 21 ("the ANT process ontology (D-5) is written from the practice in section 7") read close to work-package statements, which R-12 forbids — options: accept as is / reword before acceptance / leave to the breakdown.
- **G-5.** R-9 variation points: five of those in section 3 of the review were tested, the rest not; `gds-core` unread — options: accept as is / fix / follow-up spike.
- **G-6.** Weak class calls and labels: `C-039`, `T-093`; the "policy" inventory label — options: accept as is / fix / follow-up.

## Gap dispositions

Not yet decided: the gaps above go to the ACE through the decision loop. Nothing has been dispositioned by this review.

| Gap | Disposition | Reason or follow-up |
|---|---|---|
| G-1 to G-6 | pending | to be recorded in `WP1-decisions.md` |

## Recommendation

Do not recommend acceptance yet, only because the definition of done ("no open item remains unresolved") is not met until the ACE gives G-1 a disposition (in particular 12.2, 12.3, 12.7, 12.9 and 12.11). Every check script passes, the mutation trials fail when they should, the sampled classifications, gap verdicts, narrative finding and input ids hold against the reference checkouts, `MISSION.md` is unchanged, and no decision language was found. If the ACE accepts or routes the open items and notes G-2 to G-6, the deliverable would merit "recommend acceptance with the listed gaps noted".

Acceptance is the supervisor's act, recorded as named above. This report does not accept the work.
