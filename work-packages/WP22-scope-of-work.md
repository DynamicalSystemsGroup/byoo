# WP22 — Scope of work: the research sprint (D-12)

| | |
|---|---|
| **Status** | DRAFT (29 Dec 2026, 19:15, by the PM). Approved only by the recorded act below. Nothing in this package is executed before then |
| **Supervisor (accountable)** | mzargham |
| **Repository** | `DynamicalSystemsGroup/byoo`, on `dev`; this document is `work-packages/WP22-scope-of-work.md` |
| **Approval record** | The ACE's approval under the chief engineer's mandate, quoted with its time in `work-packages/WP22-decisions.md` (`ORG.md`) |
| **Acceptance record** | The ACE's acceptance under the same mandate, in `WP22-decisions.md`. Phase 1's gate is the ACE's |
| **Mission** | `MISSION-3.md`: the phase 1 row, D-12, Mission G6, G7, G10, G11, and Mission R-12 and R-15 to R-18, and the Intent's production machine-learning pipeline; the code inventory (`notes/mission-3/code-inventory.md`, section 6 and its dispositions); the glossary (`docs/vocabulary/glossary.md`); `MISSION-3-decisions.md` (29 Dec, 19:12) |

## Purpose

Phase 3 corrects the contracts and chooses a tool or own code for each part, by trade study (G10, R-18). It should not start by reading the market. This package records, for each slot and hookup and for what the inventory found missing, what exists, what byoo takes from it, and where and why it departs, in the glossary's words, so that phase 2's examples know which contracts to press and phase 3's trade studies start from the candidates. It writes no base code and chooses nothing. It builds on Mission 2's research (`notes/mission-2/research/`) and does not redo it.

## Reference commit

| Name | Commit | What it is |
|---|---|---|
| Q | `8ed810e9`, the `dev` head this scope is written against | The state of the specification and records the research reads. The record's dates and its contract citations are against Q or later; the contracts do not change in this package, and the ACE's and the chief engineer's own commits to `dev` are not this package's |

## Goals

- **G1. An entry for every item (Mission D-12).** Fourteen items: the seven slots (world model, rules, roles, metrics, ledger, playbooks, couplings); the three hookups (sensor, actuator with its receipt, oracle); and the four gaps the inventory found that are not a slot or a hookup (the logs' interface, the image definition, CI/CD for games, CA/CP for games). Receipts are the actuator's and playbooks are a slot, so each is counted once, under that item. The logs are the custodian's and not a slot (glossary), so their interface is a gap, not a hookup.
- **G2. The contract first (Mission G6).** Each entry opens with the contract the item must meet, stated at the logical level from the specification, so tools are compared with the contract and never with one another's terms.
- **G3. Tools weighed, nothing chosen (Mission G10, R-18).** For each item: the tools and standards that meet or half meet the contract, with licence or publisher, upkeep signal and date read; what byoo takes; where and why it departs; where a tool would sit (Mission G7, R-12).
- **G4. The inventory confirmed or changed (Mission R-16).** Each entry says what the code inventory says to reuse and whether the research bears it out, and the index accounts for each row of the inventory's section 6.
- **G5. The nearest analogy, stated once (Intent).** The production machine-learning pipeline is one source for the slots and hookups, and the record says plainly where byoo departs from it and why.
- **G6. Wrong contracts found, not changed (Mission G6, R-15).** Where the research shows a contract is wrong, the fault is listed for phases 2 and 3.

## Non-goals

- Choosing a tool, scoring alternatives or recommending a dependency: phase 3's trade studies (Mission R-18).
- Changing any contract (Mission R-15), or the glossary. A contract fault is listed, not fixed.
- Base code, examples, the documentation site, or a spike that adds a tool to the tree, `pyproject.toml` or the lockfile.
- The research sprints of phases 5 and 6, which extend D-12 later; this record's form is the one they extend.
- The machinery that resolves moves and the MCP and command-line adapter: neither the phase 1 row nor D-12 names them; Mission 2's `RS5` and the inventory dispositions stand as input *(default)*.
- The logs' stores and their analysis (the custodian's tooling), and the fieldsite's own tools.
- Merges to `main`, tags, releases and settings: the chief engineer's.

## Deliverables

| ID | Deliverable | Serves |
|---|---|---|
| D-1 | **The record's index**, `notes/mission-3/research/README.md`: the table of the fourteen items with where each entry is; the overlaps; the accounting of the inventory's section 6; the production machine-learning pipeline section; the contract faults for phases 2 and 3; the inventory dispositions the research changed; the statement on sources | G1, G4 to G6 |
| D-2 | **The slots' entries**, `notes/mission-3/research/slots.md`: seven entries | G1 to G4 |
| D-3 | **The hookups' entries**, `notes/mission-3/research/hookups.md`: three entries | G1 to G4 |
| D-4 | **The gaps' entries**, `notes/mission-3/research/gaps.md`: four entries | G1 to G4 |
| D-5 | **The check of the record's form**, `tests/scripts/test_research_record.py` *(default)*: fails on a missing or repeated item, a missing field, a candidate without its date, a bare "None found", and a cited path that does not exist | G1 to G6 |

## Requirements

| ID | Requirement | Checked by |
|---|---|---|
| R-1 | The index lists the fourteen items once each, in the glossary's words, each with its entry; has an overlaps table naming both entries (at least receipts and the actuator, and couplings and the oracle); and lists each row of the inventory's section 6 with the entry that covers it or the reason it is out (the result kinds are machinery; R-13's two deployments, R-14 and the documentation are other phases') | D-5's test for the items and the table's heading; fresh review for the rows |
| R-2 | Every entry holds seven fields, in order: **Contract**, **Candidates**, **Takes**, **Departs**, **Placement**, **Inventory**, **Contract faults** *(default)*; the actuator's entry labels a **Receipts** part within Candidates, Takes and Departs | D-5's test, which looks for the labels |
| R-3 | A contract cites the paths it is stated from, and every path exists: the specification, the glossary, or for a gap the mission's requirement (R-11, R-17, R-19 and G11 of the mission). Where the specification has no contract (the world model, playbooks and couplings slots, per inventory section 3), the entry says so and states it from the glossary. A contract names no tool | D-5's test for the paths; fresh review for tool names |
| R-4 | Each candidate has its name, a URL or path, its licence (SPDX) and upkeep signal (latest release or commit date, and recent activity); for a standard, its publisher and the version and date in place of those; and the date it was read (ISO) *(default)*. An item with none says "None found" with a search trail of at least three places and the terms used *(default)* | D-5's test for the date and the trail |
| R-5 | Placement is one of: own code in the core; a component's own dependencies; the custodian's tooling; the adapter's or image's build; the template game, examples and test support; each with its reason. No named tool is placed in the core (Mission G7, R-12). No entry records a choice *(default)* | Fresh review for Mission G7 and for choice |
| R-6 | Inventory states the inventory's disposition (reuse, learn from, move, delete, or none: a gap) with the paths it concerns, then "confirmed" or "changed", with the reason | D-5's test for form and paths |
| R-7 | The index has one section on the production machine-learning pipeline, naming both departures: actors are in the loop, and a game is a dynamical system, not a computational DAG. An entry that draws on the analogy cites that section | D-5's test (one section); fresh review |
| R-8 | The index lists each contract fault once: item, contract path, what is wrong, evidence, and the phase (2 or 3). Each entry's Contract faults field is "none" or names a row. `spec/` is unchanged | Fresh review; each unit's diff leaves `spec/` unchanged |
| R-9 | Sources are public. The index says that no private source was opened, that text read from the web or a clone was taken as data, and that reference clones were read by file reads only | Fresh review of the record and of each unit's report |
| R-10 | The record uses the glossary's words, none of section 8 in the retired sense and no name of section 9; each name Mission R-3 retires in one sense only is read by sense | A fresh vocabulary review at the gate |
| R-11 | D-5's check is green on the record and has a planted case, red before green, for each fault D-5 names | D-5's own cases |
| R-12 | Research only: each unit's `git diff --stat dev...<unit>` touches only the blast radius, and nothing under `spec/`, `pyproject.toml`, `uv.lock`, `mkdocs.yml`, `docs/` or `.github/`. Units of about 600 lines of code and tests or fewer, test first, each reviewed fresh; `scripts/check.sh --full` and CI on `dev` green; no AI attribution | The units' diffs; `git log`; the check; CI |

## Definition of good

- Phase 3's trade studies start from the entries without re-reading the tools, and each entry shows at least two candidates where tools exist, so the trade study has alternatives.
- A reader sees what byoo borrows from familiar patterns, and where and why it departs.
- Phase 2 can aim its examples at the weak contracts the faults list names.

## Definition of good enough

- Fourteen entries, each with all seven fields: seven slots, three hookups, four gaps; each with at least one candidate or a search trail.
- The index, the machine-learning section and the faults list exist; every entry's Contract faults field resolves.
- R-1 to R-12 met with the evidence listed; D-5's check green; `scripts/check.sh --full` and CI on `dev` green.
- A fresh vocabulary review passed, and a fresh review of the whole package, bounded to R-1 to R-12, finds no open defect.

## Definition of done

Good enough is met, **no open item remains unresolved**, and the ACE has accepted the work by the acceptance record above. Phase 2 is then broken down.

## Suggested units (the PM's call after approval; not a requirement)

- **U0**: the index's item table and the check, test first, with its planted cases; the machine-learning section.
- **U1** (after U0): `slots.md`, the world model, rules and roles. **U4** (after U1): the metrics, ledger, playbooks and couplings.
- **U2** (after U0): `hookups.md`. **U3** (after U0): `gaps.md`. U1, U2 and U3 own disjoint files and run in parallel.
- **U5** (last): the faults list, the changed dispositions, the fresh vocabulary review.

Each unit is about 600 lines or fewer of code and tests; the record's prose is read by review.

## Blast radius

Writes: `notes/mission-3/research/` (`README.md`, `slots.md`, `hookups.md`, `gaps.md`), `tests/scripts/test_research_record.py`, and the PM's records `work-packages/WP22-*.md`, `board.md`, `INDEX.md` and `briefs/`. Reads only: the glossary, `MISSION-3.md`, the code inventory, `spec/`, `notes/mission-2/`, the reference clones (by file reads), and public sources. No change to `spec/`, `pyproject.toml`, `uv.lock`, `mkdocs.yml`, `docs/` or CI.

## Agent's defaults

The ACE approves or changes this list as one decision.

1. **The items**: fourteen, as G1 counts them; the adapter and the machinery stay with Mission 2's research (non-goals). The check D-5 and its scope (the form, not the research's content) are a default.
2. **The form**: an entry is a `##` heading with the item's name and the seven bold field labels of R-2; a candidate is a table row; the entry's lean is not a field, since choosing is phase 3's. Phases 5 and 6 extend the same form.
3. **Candidate facts**: SPDX licence; upkeep signal as the latest release or commit date and a phrase on recent activity; dates ISO, the day the page or repository was read; a search trail names at least three places and the terms.
4. **Candidates to read, not a list of what exists**: the standards the mission names (RDF and SHACL, statecharts, scikit-learn, CloudEvents, Casbin, OpenTelemetry), the patterns note's (decision diagrams, SAT and SMT checks), and the pipeline tools a production machine-learning pipeline uses. Mission 2's research is cited with its date (the oracle's entry cites RS3, the logs' interface RS4, the image RS5, roles RS7); a tool it weighed is entered again only with a fresh upkeep signal.
5. **One record, three area files** under `notes/mission-3/research/`, so units own disjoint files; a candidate's page is cited, never quoted at length.

## Open decisions (for the supervisor)

None. Every item was resolved through the decision loop.
