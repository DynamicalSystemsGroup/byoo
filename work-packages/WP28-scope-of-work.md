# WP28 — Scope of work: the component trade studies and the design record closed (D-6), ending at the design's acceptance

| | |
|---|---|
| **Status** | DRAFT for the ACE (Wed 30 Dec 2026, 20:10, by the scope agent for PM13). Approved only by the recorded act below. Nothing in this package is executed before then |
| **Supervisor (accountable)** | mzargham |
| **Repository** | `DynamicalSystemsGroup/byoo`, on `dev`; this document is `work-packages/WP28-scope-of-work.md` |
| **Approval record** | The ACE's approval under the chief engineer's mandate, quoted with its time in `work-packages/WP28-decisions.md` (`ORG.md`; not yet written) |
| **Acceptance record** | The ACE's acceptance of the design under the same mandate, in `WP28-decisions.md`: phase 3's gate (D-6) |
| **Mission** | `MISSION-3.md`: the phase 3 row, D-6, D-12, G7, G10, R-12, R-15, R-17, R-18, R-19. `MISSION-3-decisions.md`, Wed 30 Dec 2026, 20:07 (this scope drafted beside WP27's last units). `work-packages/MISSION-3-phase-3-breakdown.md`, item 4 and "Left to later gates" (Q4; parts no question touches) |

## Purpose

Phase 3 corrects the contracts, then chooses what each part is built on. WP25 to WP27 and WP29 carry his rulings into the contracts; this package studies, for each part, whether an existing tool or own code serves it (G10), so that no dependency enters the base without a recorded study naming the alternatives, the upkeep, and why a lighter tool or own code would not do (R-18). It also closes the design record's index, so that each contract stands with its invariants and Version, and fixes the seam that phase 5's template game, with its CI/CD and CA/CP (G11), builds on (Q4). Its end is the ACE's acceptance of the design, after which the base's code may start (R-18, D-7).

## Reference commit

Contracts and `spec/` as on `dev` at approval. Each study names the commit it read; the studies of parts on the later side (below) read `dev` after WP27's acceptance.

## The parts, and how the list was derived

The unit is a *part*, as the contracts README's section 1 lists them: seventeen contracts, six parts (C-P1 to C-P6), six couplings (C-K1 to C-K6) and five outside bindings (C-B1 to C-B5). A study is owed where the base has a free physical choice (`notes/architecture-practice.md`): a form it declares and checks, or a seam it offers, that a tool might serve. The list follows from three steps, so that every contract and every item of the research record (`notes/mission-3/research/README.md`, fourteen items) lands in a study or is out with a reason:

1. Each part is one study, joined with the binding that is its other face: the ledger with C-B3's envelope, the roles with C-B4's authority.
2. The six couplings are one study: the glossary has one *coupling* slot, a three-valued condition over declared schemas, and a coupling refers to its two parts and to nothing else (README section 6), so the six share one choice. Each C-K id is also cited by the studies of the two parts it joins.
3. C-B1 is two studies, the sensor and the actuator, as the research record weighs them (they differ in tools and in upkeep). C-B5 is two: the MCP and command-line adapter, and the image definition (the research record's gap, which Mission 2's study packaged with the adapter).

| Study | Contracts it serves | Research entry | WP27's remaining units |
|---|---|---|---|
| S1 world model | C-P1 (with C-K2, C-K3 as joins) | slots: world model | none |
| S2 rules | C-P2, C-K2 | slots: rules | **U5b** adds a field to `Belief`, which guards read (R-6) |
| S3 metrics | C-P3, C-K3, C-K4 | slots: metrics | none |
| S4 roles and authority | C-P5, C-K1, C-B4 | slots: roles | none (`Custodian` keeps the identity; C-B4 is outside WP27's radius) |
| S5 ledger | C-P4, C-B3, C-K5, C-K6 | slots: ledger | **U7a-3** (`Custodian`, the persistence component's removal), **U8** |
| S6 playbooks | C-P6 | slots: playbooks | none |
| S7 couplings | C-K1 to C-K6 (the condition seam) | slots: couplings | none |
| S8 sensor | C-B1, the read call | hookups: sensor | none (U3 merged) |
| S9 actuator and receipts | C-B1, the conditional write; C-B5.14 to C-B5.16, C-B5.26, C-B5.27 | hookups: actuator | **U5a** (`Act`, `advance`), **U5b** (`HeldState`, the receipt input) |
| S10 oracle | C-B2 | hookups: oracle | none (U6 merged) |
| S11 the logs' interface | C-B3's line and envelope, C-P4 | gaps: the logs' interface | **U7a-3**, **U8** (the call's line, the sink test) |
| S12 MCP and command-line adapter | C-B5, the operations interface | none of its own (Mission 2's `mcp-image.md`) | none: a late receipt is no sixth operation (C-B5.27) |
| S13 the image definition | C-B5 (one image per game) | gaps: the image definition | none |

Out, with reason: CI/CD for games and CA/CP for games (the research record's other gaps) are phase 5's template game (D-13) and the custodian's tooling by their placement; they are no part of the base, and only their seam is here (G3). The documentation site is phase 6's.

**The line.** Studies with "none" may start once this scope is approved (nine: S1, S3, S4, S6, S7, S8, S10, S12, S13). S2, S5, S9 and S11 wait for WP27's acceptance, because a remaining unit edits a symbol they read. Read from `WP27-scope-of-work.md` (U5a, U5b, U7a-3, U8, U9) and `WP27-progress.md`. WP27's contract text is already merged (his review, 15:36), so the earlier side reads settled clauses; default 3 guards the rest.

## Goals

- **G1. Each part has a recorded study (D-6, G10, R-18).** Thirteen studies, in the house form, each ending in an existing tool or own code with its place in the stack stated.
- **G2. The design record closed (D-6).** The index holds each contract with its invariants and Version, each study, and Q4's seam.
- **G3. Q4's seam fixed for phase 5.** What the template game's CA/CP can build on, and what it must still settle, stated.
- **G4. The design accepted (D-6).** The ACE's acceptance records phase 3's gate; the base's code may then start.

## Non-goals

- Base code (R-18); any dependency added by this package. A study recommends; adoption is a logged call of the ACE at the study's acceptance, and the code is phase 4's.
- Contract text or `spec/` changes (R-15). A study that finds a contract wrong or incomplete lists it as a finding, and the ACE sends it to him as a request in the design record's form; nothing is edited here.
- The documentation site; phase 5's template game, its CI/CD and CA/CP, its monitor and its dashboards; the examples. Real deployments and publishing are the custodian's and his.
- Redoing Mission 2's studies where nothing they weighed has changed (default 3); editing the research record.
- Merges to `main`, tags, releases and settings (the chief engineer's).

## Deliverables

| ID | Deliverable | Serves |
|---|---|---|
| D-1 | **Thirteen studies**, one per part above, in `notes/mission-3/design/trade-studies/`, each in the house form (R-2), the nine on the earlier side first | G1 |
| D-2 | **The index closed**: `notes/mission-3/design/README.md` gains a table of the seventeen contracts (each with its invariant ids and its Version) and of the studies (each with its recommendation, its place and the ACE's call) | G2 |
| D-3 | **Q4's seam**, a section of the design record: what is fixed and what is left (R-8) | G3 |
| D-4 | **The checks**: the studies' form and the index against the contracts, in `tests/scripts/` | G1, G2 |
| D-5 | **The records**: `WP28-decisions.md` (a row per study's call), the closing review, the acceptance | G4 |

## Requirements

| ID | Requirement | Checked by |
|---|---|---|
| R-1 | **Coverage.** The index maps each of the seventeen contract ids, and each of the research record's fourteen items, to a study or to "out" with its reason; no study is unmapped | The index's table against `contracts/README.md` section 1 and `research/README.md`'s table, by the check of D-4 with a planted unmapped id red |
| R-2 | **The house form.** Each study has, in order, `Question`, `Sources`, `Alternatives`, `Criteria and weights`, `Scores`, `Robustness`, `Recommendation`, `Losing options and what would reopen them` (as in `notes/mission-2/architecture/trade-studies/`); the criteria trace to invariants or goals; every score has a reason | The form check; a fresh review of three studies in full, the rest by the form and a sample |
| R-3 | **Alternatives, upkeep, and the lighter choice (R-18).** Each study weighs at least two real alternatives, always including own code and, where the research entry has candidates, reuse as is; every candidate of the part's research entry is an alternative or is named as set aside, with its reason; each tool alternative states licence, last release and its date read, and maintainer; the recommendation says why a lighter tool or own code would not do, or that own code is chosen | The check reads for the rows and the sentence; the fresh review compares each study's candidates with its research entry |
| R-4 | **Against the corrected contracts.** Each study cites the contracts it serves as `C-xx (Version n)` equal to the Version line it read, and the `spec/` symbols as `path::Symbol`; the criteria come from the invariants as merged; where a ruling changed a clause, the study reads the corrected clause | The check compares each cited Version with the contract at the commit the study names; the review |
| R-5 | **Placement and the thin core (G7, R-12).** Each recommendation says where the tool or the code sits: the core, the adapter or image build, a component's own dependency, the custodian's tooling, or the template game; a tool is recommended for the core only where the study shows no lighter route, and the core's import graph and `dependencies = []` stay as they are | The check reads one of the five places; `uv lock --check`; the import-graph test; `git diff --stat -- pyproject.toml uv.lock` empty |
| R-6 | **Robustness.** Each study shows what would flip its recommendation: the single weights and the cell shifts of the house form, with the method stated | The robustness section's method line; one study's numbers rerun by the reviewer |
| R-7 | **Order.** The nine earlier-side studies may start at approval; S2, S5, S9, S11 start only after WP27's acceptance record; before WP28's acceptance, each earlier-side study is re-read against `dev` after that acceptance, and any contract or `spec/` symbol it cites that changed is rescored or the study says why not | `git log` of each wait-side study's first commit against the WP27 acceptance row; `git diff <commit read> <WP27 acceptance> -- <contracts and symbols cited>` shown in the study's closing note, empty or answered |
| R-8 | **Q4's seam.** The record states, from the research record's seven tests: what a deployment hands to CA/CP (what it already holds: each metric with its range, whether play is within the envelope, the ledger's record, reporting), that the view is read-only and reaches no check or move, whether it is pulled or emitted and whether it shares the logs' emit seam (taken from S11's study, which weighs both), and what the base's side needs of a contract, if anything; and what is left to phase 5's opening sprint (default 9) | The section's presence in the index; each of the seven tests answered; S11 cites it; the review |
| R-9 | **The index closed.** For each contract the index lists every invariant id and the Version, equal to the contract's text at the closing commit; a clause added or a Version raised later fails the check until the index is updated | The check of D-4 against `contracts/*.md`, a planted missing id and a planted stale Version red first |
| R-10 | **Findings go to him.** A study's contract finding is recorded in the study and in the index, and is either sent to him (R-15) and ruled, or the ACE records why it is no change; none is edited here | The index's findings column; `git log` of the contracts shows no change by this package |
| R-11 | **Bounds and method.** The diff stays in the blast radius; the glossary's words, none of section 8's avoided words, no new hit of WP23's four renamed words; the chief engineer quoted nowhere; reference clones read by file reads or `git --git-dir show` only; no private source; synthetic; tests first, red before green; units of about 600 hand lines or fewer, each reviewed fresh; no AI attribution | `git diff --stat`; `scripts/check.sh`; `tests/scripts/test_vocabulary_renames.py`; the units' pasted runs |

## Definition of good

- A study reads as a short, honest weighing: the reader sees the real alternatives, what each costs to keep, and why this one, and sees own code chosen where it is the lighter route.
- The stack stays lean: no tool enters the base that a standard-library routine or a few lines of own code serve as well.
- Phase 4 starts from one index: each contract, its invariants, its Version, the choice behind it.
- Phase 5's opening sprint starts from Q4's seam without re-reading phase 3.

## Definition of good enough

- Thirteen studies in the form, each with a recommendation and its place; R-1 to R-9's checks green; the index equal to the contracts.
- The wait-side studies written after WP27's acceptance, the earlier-side ones re-read against it (R-7).
- Q4's seam stated; every finding sent or answered (R-10); the ACE's call recorded for each study.
- A fresh review bounded to R-1 to R-11 finds no open defect; `uv.lock` and `pyproject.toml` unchanged; `scripts/check.sh --full` and CI on `dev` green.

## Definition of done

Good enough is met, **no open item remains unresolved**, and the ACE has accepted the design by the acceptance record above.

## Suggested units (the PM's call after approval; not a requirement)

- **U1**: the checks first (D-4): the form, the coverage, the index against the contracts, each with a planted case red before green; the index's skeleton (D-2), empty cells marked. Before the studies, so each study meets its check.
- **U2 to U7** at approval, in parallel up to the builders' limit, one study each, and each a unit with a fresh review: S1, S3, S4, S6, S7, S8, S10, S12, S13 (nine; the PM may pair the shortest, S6 and S10, S12 and S13, if the pair stays under the bound).
- **U8 to U11** after WP27's acceptance: S2, S5, S9, S11. S11 before D-3.
- **U12**: D-3, and the earlier side's re-read (R-7).
- **U13** (last): the index closed with every call and finding (D-2), the ACE's calls recorded, and the fresh review of R-1 to R-11.

## Blast radius

Writes: `notes/mission-3/design/trade-studies/` (new: thirteen files); `notes/mission-3/design/README.md` (the contracts table, the studies table, Q4's section; the item rows stay WP27's until its U9 merges); `tests/scripts/` (a new `test_trade_studies.py`; `test_design_record.py` for the index, edited after WP27-U9 merges); the PM's records (`work-packages/WP28-*.md`, `board.md`, `INDEX.md`, `briefs/`). Read only: `notes/mission-2/` (the seven studies and the research), `notes/mission-3/research/`, the contracts, `spec/`, the glossary, the reference clones. Not: the contracts and `spec/` (R-15); `docs/vocabulary/`; the research record; `MISSION-3.md`; the decisions files other than `WP28-decisions.md`; `pyproject.toml`, `uv.lock`, `.github/`.

## Agent's defaults

The ACE approves or changes this list as one decision.

1. **Where the studies live and what they are called:** `notes/mission-3/design/trade-studies/<part>.md`, one file per part, the names of S1 to S13 in the table. *(default)*
2. **The thirteen parts and the derivation** above, including that the couplings are one study and the sensor and the actuator two; the units' grain is the ACE's to change. *(default)*
3. **Mission 2's studies stand as inputs.** Each new study is whole, and where Mission 2's study of the same question stands because its criteria and candidates are unchanged, the new study cites it, carries its scores and rescored only the cells a ruling or a corrected clause moved, saying which. *(default)*
4. **Criteria and weights** come from the part's invariants and the mission's goals (G7, G10, R-12 among them), with weights stated and summing to one, and robustness as the house form: 20,000 random draws of weights, cells shifted by one point, a stated seed. *(default)*
5. **The five places** of the research record are the vocabulary of a recommendation's placement: core, adapter or image build, component dependencies, custodian's tooling, template game and test support. *(default)*
6. **The ACE's call per study:** a row in `WP28-decisions.md` accepts, changes or sends back each recommendation; it is his to take, and goes to the chief engineer only where a call changes the mission. *(default)*
7. **Where the two sides meet:** the line is drawn by the symbols a remaining WP27 unit edits, not by contract text, which is merged. S2 waits because guards read `Belief`; S4 does not, because C-B4 is outside WP27's radius. The ACE may move a study across the line. *(default)*
8. **Findings:** a contract finding in a study goes to the ACE as it is found; he sends it as a request (the design record's form), and the package's acceptance needs it ruled or answered, not applied. *(default)*
9. **Q4's seam.** Fixed now: the view's content and limits (the research record's seven tests) and the pull-or-emit choice, which the logs' study weighs among its alternatives; if the choice needs contract text, it goes as a request. Left to phase 5's opening sprint: the monitor and its dashboards (custodian's tooling), the template game's CI/CD and CA/CP, the report's layout and its cadence. *(default)*
10. **The index form:** a table of contracts, each with its invariant ids in full (no text; the contract holds that), its Version and its study; checked against the contracts, so it needs no hand count. *(default)*
11. **Checks and units:** a new `test_trade_studies.py` for the studies' form, coverage and citations; `test_design_record.py` for the index, edited after WP27-U9 so the two units do not share the file. *(default)*

## Open decisions (for the supervisor)

None. Defaults 2, 7 and 9 shape the plan and the seam, and the ACE sees them with this list.
