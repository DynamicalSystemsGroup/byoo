# WP28 — Scope of work: the component trade studies and the design record closed (D-6), ending at the design's acceptance

| | |
|---|---|
| **Status** | DRAFT for the ACE (Wed 30 Dec 2026, 20:10, by the scope agent for PM13; revised 20:15 after the drift review). Approved only by the recorded act below. Nothing in this package is executed before then |
| **Supervisor (accountable)** | mzargham |
| **Repository** | `DynamicalSystemsGroup/byoo`, on `dev`; this document is `work-packages/WP28-scope-of-work.md` |
| **Approval record** | The ACE's approval under the chief engineer's mandate, quoted with its time in `work-packages/WP28-decisions.md` (`ORG.md`; not yet written) |
| **Acceptance record** | The ACE's acceptance of the design under the same mandate, in `WP28-decisions.md`: phase 3's gate (D-6) |
| **Mission** | `MISSION-3.md`: the phase 3 row, D-6, D-12, G7, G10, R-12, R-15, R-17, R-18, R-19. `MISSION-3-decisions.md`, Wed 30 Dec 2026, 20:07. `work-packages/MISSION-3-phase-3-breakdown.md`, item 4 and "Left to later gates" |
| **Reference commit** | Contracts and `spec/` as on `dev` at approval; each study names the commit it read |

## Purpose

Phase 3 corrects the contracts, then chooses what each part is built on. WP25 to WP27 and WP29 carry his rulings into the contracts; this package studies, for each part, whether an existing tool or own code serves it (G10), so that no dependency enters the base without a recorded study naming the alternatives, the upkeep, and why a lighter tool or own code would not do (mission R-18). It also closes the design record's index and fixes the seam on which phase 5's template game, with its CI/CD and CA/CP (G11), builds (Q4). Its end is the ACE's acceptance of the design, after which the base's code may start (D-7).

## The parts

The unit is a part of the contracts README's section 1 (seventeen contracts: C-P1 to C-P6 parts, C-K1 to C-K6 joins between two parts, C-B1 to C-B5 outside bindings), taken where the base has a free physical choice (`notes/architecture-practice.md`), with the research record's fourteen items. Each part is one study with the binding that is its other face; C-B1 splits between S8 and S9, C-B5 by clause among S6, S9, S12 and S13, and C-K1 to C-K6 are served by the studies of the two parts each joins.

| Study | Contracts | Side, and the symbols a WP27 unit still edits |
|---|---|---|
| S1 world model | C-P1 | before; cites `GameDeclaration`, `Action`, not `advance` |
| S2 rules | C-P2 | after; `Belief` |
| S3 metrics | C-P3 | before |
| S4 roles and authority | C-P5, C-B4, C-B5.10 | after; `HeldState.spent`, the role check |
| S5 ledger | C-P4, C-B3's event `Envelope` and chain | after; `Custodian` |
| S6 playbooks | C-P6, C-B5.3 | before |
| S7 the coupling slot | none declared (the glossary's *coupling*; Q8 of the design record); C-K1 to C-K6 cited, each served by its two parts' studies | before |
| S8 sensor | C-B1, the read call | before; cites `Read` and `observation` only |
| S9 actuator and receipts | C-B1, the write; C-B5.14 to C-B5.16, C-B5.26, C-B5.27 | after; `Act`, `advance`, `HeldState` |
| S10 oracle | C-B2 | before |
| S11 the logs' interface | C-B3's line, C-P4 | after; `Custodian`, the call's line |
| S12 MCP and command-line adapter | C-B5 operations, C-B5.4, C-B5.11 (candidates from Mission 2's `mcp-image.md`; no research entry) | before; re-read after S11 |
| S13 the image definition | C-B5, one image per game | before; re-read after S11 |

Out, with reason: CI/CD and CA/CP for games are phase 5's template game (D-13) and the custodian's tooling, and no part of the base; only their seam is here (G3). The documentation site is phase 6's.

**The line.** Eight studies may start at approval (S1, S3, S6, S7, S8, S10, S12, S13); five wait for WP27's acceptance because a remaining unit (WP27-U5a, WP27-U5b, WP27-U7a-3, WP27-U8; WP27-U9 edits none of these symbols) edits a symbol they read (S2, S4, S5, S9, S11). R-7 holds the rest.

## Goals

- **G1. Each part has a recorded study (D-6, G10, mission R-18):** thirteen, each ending in an existing tool or own code with its place stated.
- **G2. The design record closed (D-6):** each contract with its invariants and Version, each study, the items for his sight, and Q4's seam.
- **G3. Q4's seam fixed for phase 5.**
- **G4. The design accepted (D-6):** phase 3's gate; the base's code may then start.

## Non-goals

- Base code (mission R-18); any dependency added here. A study recommends; adoption is the ACE's logged call, the code phase 4's.
- Contract text or `spec/` changes (mission R-15). A contract found wrong, incomplete or missing is a finding for him (R-10).
- The documentation site; phase 5's template game, its monitor and dashboards; real deployments and publishing.
- Redoing Mission 2's studies where nothing they weighed changed (default 3); editing the research record.
- Merges to `main`, tags, releases and settings (the chief engineer's).

## Deliverables

| ID | Deliverable | Serves |
|---|---|---|
| D-1 | Thirteen studies in `notes/mission-3/design/trade-studies/` *(default)* | G1 |
| D-2 | The index closed in `notes/mission-3/design/README.md`: the seventeen contracts (invariant ids, Version, study); the studies (recommendation, place, the ACE's call); the findings; the items for his sight | G2 |
| D-3 | Q4's seam, a section of the design record | G3 |
| D-4 | The checks, in `tests/scripts/`, scripted for coverage, headings, cited Versions and the index *(default)* | G1, G2 |
| D-5 | The records: `WP28-decisions.md` (a call per study *(default)*), the closing review, the acceptance | G4 |

## Requirements

| ID | Requirement | Checked by |
|---|---|---|
| R-1 | **Coverage and the index.** Each of the seventeen contract ids and fourteen research items maps to a study or to "out" with its reason; for each contract the index lists every invariant id and the Version, equal to the contract's text at the closing commit; C-K1 to C-K6 map to the two studies of the parts each joins, read from `couplings.md` | The D-4 check against `contracts/*.md` and `research/README.md`; planted: an unmapped id, a missing invariant, a stale Version, each red first |
| R-2 | **Form and citation.** Each study has, in order, `Question`, `Sources`, `Alternatives`, `Criteria and weights`, `Scores`, `Robustness`, `Recommendation`, `Losing options and what would reopen them` (as in `notes/mission-2/architecture/trade-studies/`); criteria trace to invariants or goals; every score has a reason; contracts are cited as `C-xx (Version n)` equal to the Version line at the commit read, and symbols as `path::Symbol`, read as merged | The D-4 check (headings, cited Versions); the fresh review |
| R-3 | **Alternatives, upkeep, the lighter choice (mission R-18).** At least two real alternatives, always own code; each other alternative traces to a research candidate (or, for S12, to `mcp-image.md`); each tool states licence, last release and the date read now (a carried Mission 2 score re-reads these); the recommendation says why a lighter tool or own code would not do, or that own code is chosen. The physical choices the contracts leave to phase 3 are each answered in a study or recorded as left, among them: the event `Envelope`'s canonical byte form and hash (S5); the bound and byte form of the call's line (S11); whether C-B5.10 gates the estimate on the role check (S4); the form of C-B5.16's case position (S9) | The fresh review; `grep -nE "phase 3's|physical choice" notes/mission-2/architecture/contracts/*.md`, each hit answered or recorded as left in the index |
| R-4 | **Placement and the thin core (mission G7, R-12).** Each recommendation names one place: the core, the adapter or image build, a component's dependency, the custodian's tooling, or the template game and test support; a tool in the core needs a shown absence of a lighter route; `pyproject.toml` and `uv.lock` unchanged | The fresh review; `uv lock --check`; the import-graph test |
| R-5 | **Robustness.** Each study shows what flips its recommendation, as the house form does | The fresh review reruns one study's numbers |
| R-6 | **Method of the numbers.** Weights stated and summing to one; 20,000 random weight draws (exponential, normalised), cell shifts of one point, single-weight sweeps, a stated seed (default 4) | The robustness section's method line |
| R-7 | **Order.** S2, S4, S5, S9, S11 begin once no remaining WP27 unit edits a symbol they read (amended 30 Dec, WP28-decisions: S2 at once; S4 and S9 after WP27-U5b merges; S5 and S11 after WP27-U8 merges), and each is re-read against `dev` after WP27's acceptance like the earlier-side studies; S12 and S13 take the log destination from S11 and are re-read after S11's recommendation; before WP28's acceptance each earlier-side study is re-read against `dev` after WP27's acceptance, and a cited contract or symbol that changed is rescored or the study says why not | `git log` of each later study's first commit against the acceptance row; `git diff <commit read> <acceptance> -- <the files of the cited contracts and symbols>` in each closing note |
| R-8 | **Q4's seam.** A table with one row per CA/CP test (the seven of `research/gaps.md`), each giving the answer and its source (the tests, S3, S5; S11 supplies the emit option and the call's line); it records whether a pull would need a sixth operation or a wider C-B5.5 (C-B5.1, C-P4), and if so that it goes to him | The D-4 check counts the rows against the seven numbered tests of `research/gaps.md`'s CA/CP entry, and each row has a nonempty source; the review |
| R-9 | **Items for his sight (D-2).** The index lists each item marked for his sight in the decisions files at the closing commit, among them an estimator's belief carrying between resolutions only through a move that writes it (`WP26-decisions.md`, 17:38) and the same-actor repeat with C-B5.2's reading that the actor is a fact of the move (`WP27-decisions.md`, 20:09 and later), each with where it is and whether he has seen it | `grep -n "his sight" work-packages/*-decisions.md`, every hit in the index; the review |
| R-10 | **Findings go to him.** A finding (a contract wrong, incomplete or missing, among them a contract for the coupling slot, which S7 may find missing) is recorded in its study and in the index, and is sent as a request (R-15) and ruled, or the ACE records why it is no change; none is edited here | The index's findings column; `git log` of the contracts shows no change by this package. An applying package is scoped separately and merges before the acceptance |
| R-11 | **Bounds and method.** The diff stays in the blast radius; the glossary's words, none of section 8's avoided words; no new hit of WP23's four renamed words; reference clones read by file reads or `git --git-dir show` only; no private source; synthetic; test first, red before green; units of about 600 hand lines or fewer, each reviewed fresh; no AI attribution | A reviewer reads each study's Sources (public pages and repository files only) and greps the diff for his verbatim words (the quoted rulings of `MISSION-3-decisions.md`, 14:17 to 14:40); `git diff --stat`; `scripts/check.sh`; `tests/scripts/test_vocabulary_renames.py` |

## Definition of good

- A study is a short, honest weighing: the real alternatives, what each costs to keep, why this one, and own code chosen where it is the lighter route; no tool enters the base that a few lines serve as well.
- Phase 4 starts from one index, and phase 5's opening sprint from Q4's seam, without re-reading phase 3.

## Definition of good enough

- R-1 to R-11 met; the ACE's call recorded for each study and finding; `scripts/check.sh --full` and CI on `dev` green.

## Definition of done

Good enough is met, **no open item remains unresolved**, and the ACE has accepted the design by the acceptance record above.

## Suggested units (the PM's call after approval; not a requirement)

1. **U1**: the checks (D-4), red first, and the index's skeleton.
2. **U2 to U9**: the eight earlier studies, one unit each (the PM may pair S6 with S10 and S12 with S13 under the bound).
3. **U10 to U14**: the five later studies after WP27's acceptance.
4. **U15**: D-3, the re-reads (R-7), the index closed with the calls and findings (D-2), and the fresh review of R-1 to R-11.

## Blast radius

Writes: `notes/mission-3/design/trade-studies/` (thirteen new files); `notes/mission-3/design/README.md` (the tables and Q4's section; its item rows stay WP27's until its U9 merges); `tests/scripts/` (a new `test_trade_studies.py`; `test_design_record.py` for the index, edited after WP27-U9); the PM's records (`work-packages/WP28-*.md`, `board.md`, `INDEX.md`, `briefs/`). Read only: `notes/mission-2/`, `notes/mission-3/research/`, the contracts, `spec/`, the glossary, the reference clones. Not: what the non-goals exclude.

## Agent's defaults

The ACE approves or changes this list as one decision.

1. **Where the studies live:** `notes/mission-3/design/trade-studies/<part>.md`, one file per part. *(default)*
2. **The thirteen parts and their sides** above; the ACE confirms the count and may move a study across the line. *(default)*
3. **Mission 2's studies are inputs.** Each new study is whole; where Mission 2's study of the same question stands, the new one carries its scores, keeps its candidates, re-reads their licence, release and date, and rescoring only the cells a ruling or a corrected clause moved, saying which. *(default)*
4. **The numbers' method** of R-6. *(default)*
5. **The ACE's call per study** is a row in `WP28-decisions.md`; it goes to the chief engineer only where a call changes the mission. *(default)*
6. **Checks and units:** scripted checks for coverage, headings, cited Versions and the index; everything else by the fresh review. *(default)*

## Open decisions (for the supervisor)

None for the chief engineer. **For the ACE, one boundary to set: Q4's seam, what phase 5's template game builds on.**

- (a) Fix now what the view reads (CA/CP tests 1 to 3 of `research/gaps.md`) and that it is one read-only, continuous picture that reaches no check or move (tests 4 to 6). Leave the monitor, the dashboards, the cadence, the layout and the custodian's tooling to phase 5's opening sprint (test 7).
- (b) Fix nothing now.
- (c) Also fix the monitor and its tool now.

Recommended: (a). (b) leaves phase 5 without the seam, and (c) chooses a tool before the template game shows what it needs. Under any option, a pull that would need a sixth operation or a wider C-B5.5 goes to the chief engineer as a request (mission R-15). The ACE sets this boundary.
