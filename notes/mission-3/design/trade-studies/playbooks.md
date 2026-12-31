# Trade study: the playbook slot (how a game's plays are held, addressed and returned)

| | |
|---|---|
| **Status** | WP28 study S6, a record of deliverable D-1 (`work-packages/WP28-scope-of-work.md`; mission R-18). A recommendation for the ACE's call, logged in `work-packages/WP28-decisions.md`. Read against `dev` at `7142e125`. |
| **Level** | Logical, with the physical choice named only where it is what is compared. The scope assigns this study no physical choice. |

## Question

What serves the playbook slot: own code, or an existing tool or format, for holding a game's plays, addressing each by role and stage, and returning those a row meets beside the listing?

- **Serves.** C-P6 (Version 0.1): one playbook per game, empty by default; a play is a nonempty text, an address (a role and a stage, each optional) and, where given, whether it worked; the base offers the plays to the listing and nothing else. C-B5 (Version 0.7), clause C-B5.3: with each row the listing returns every play whose address the row meets, in declared order, apart from the action's own guidance. Mission R-4 and R-5, and G7 (a thin core).
- **Hard to undo.** The shape of a play is what a game's authors write and what the listing returns; a change after games exist moves every game's playbook. The file form is not hard to undo, since the base opens no file.
- **Not decided here.** A file form for a game's plays is the game's (or phase 5's template game's); the rendering of plays over MCP and the command line is S12's.
- **Read as merged.** `spec/logical/declarations.py::Play` holds `text`, `role`, `stage` and `worked`, and `meets(roles, stage)`; `spec/logical/declarations.py::GameDeclaration` holds `playbook` as a tuple of plays in declared order and refuses at assembly an empty text, an undeclared role or stage, and a fourth value of `worked` (C-P6.2, C-P6.4, C-P6.5); `spec/logical/components.py::Row` carries `plays`; `spec/logical/listing.py` selects them by role and stage alone and reads no state of play to do so. The slot is already own code, a few lines, with no dependency.

## Sources

- `notes/mission-2/architecture/contracts/parts.md`, C-P6 (Version 0.1), clauses C-P6.1 to C-P6.8; `notes/mission-2/architecture/contracts/adapter.md`, C-B5 (Version 0.7), C-B5.3 and C-B5.22; both at `7142e125`.
- `docs/vocabulary/glossary.md`: *play*, *playbook*, *policy*, *SOP*, and section 8's row on *skill file* (a play may be implemented as a skill file, the one allowed sense).
- `notes/mission-3/research/slots.md`, the playbooks entry: its five tests (readable text; selected by situation; advice only; held as given; optional), its eight candidates and their reads. Mission 2 has no study of this part, so nothing is carried.
- The first mission's guidance store, read as `git show f2d8fcec:src/byoo/domain/guidance.py` (54 lines; held text delivered byte for byte, no file opened by the base): evidence of a need, not a constraint.
- Public pages, re-read on 30 Dec 2026 (licences as the research record read them on 29 Dec 2026, release facts re-read now):
  - CDS Hooks: https://cds-hooks.hl7.org/ ; https://api.github.com/repos/HL7/cds-hooks/releases (latest release v2.0.1, STU2 Errata 1, published 2025-03-12). Licence CC-BY-4.0 (specification; the research record's read).
  - Agent Skills: https://agentskills.io/specification ; https://api.github.com/repos/agentskills/agentskills/commits (latest commit 2026-11-04; no release). Apache-2.0 for code, CC-BY-4.0 for documentation (the research record's read; the commits page read now shows no licence).
  - CACAO Security Playbooks 2.0: https://www.oasis-open.org/committees/tc_home.php?wg_abbrev=cacao (the latest item listed is Layout Extension 1.0, a Committee Specification approved 2024-06-07; the page does not confirm the date of v2.0, which the research record reads as Committee Specification 01, 2023-11-27; not an OASIS Standard). Licence: OASIS's, as the research record read.

## Alternatives

| ID | Option | Concretely |
|---|---|---|
| A | **Own code: plays as values of the declaration** (as merged) | A game writes `Play(text, role, stage, worked)` values in its declaration. The base checks them at assembly and the listing returns those a row meets. The base opens no file. A game that keeps its text in files reads them in its own code. |
| B | **Own code, plus a loader for markdown plays** | A: and a loader of about thirty lines of the standard library reads one markdown file per play, with a front matter of the three optional keys `role`, `stage` and `worked` (one `key: value` per line; no YAML), and hands `Play` values to the declaration. Declared order is file-name order. It sits outside the core, with a game's assembly. |
| C | **Agent Skills layout** (research candidate: Agent Skills) | One directory per play with a `SKILL.md`: YAML front matter (`name`, `description`, `metadata` for role and stage) and a markdown body, read by a YAML reader (PyYAML is in the `spec` group only; the base declares none). |
| D | **CDS Hooks card as the shape of a play** (research candidate: CDS Hooks) | Each returned play becomes a card: a one-line `summary`, an `indicator`, a `source` and a markdown `detail`. Shape adopted, no library: it adds fields to C-P6's play. |
| E | **CACAO playbook** (research candidate: CACAO Security Playbooks 2.0) | A JSON workflow of start, end, action, playbook-action, parallel and conditional steps, held as the play. |

Screened out before scoring, by the research record's tests: AGENTS.md (no address; selects by place in a directory tree and a chat prompt overrides it, test 2), py_trees and BehaviorTree.CPP ("a decision making engine", which in the glossary's sense is a player's policy, tests 3 and 4), Unified Planning (a planner independent problem language) and BPMN (a notation to design and run processes). None gives a guidance-only slot; each is a candidate for a player's way of choosing or an actuator's work, not for this slot.

## Criteria and weights

| ID | Criterion | Traces to | Weight |
|---|---|---|---|
| P1 | Advice only: no part that acts, grants or pre-approves | C-P6.7, C-P6.8; mission R-5; F-B12 | 20 |
| P2 | Selected by role and stage, each optional; several plays per address; declared order; text held as given | C-P6.2, C-P6.5, C-P6.6; C-B5.3 | 15 |
| P3 | Thin core: no format library or parser in the core | mission G7, R-12; C-P6.2 (the base checks nothing else of the text) | 20 |
| P4 | A person, an assistant or an agent can read and author a play without byoo | mission R-5; glossary *playbook*, *play* | 15 |
| P5 | Upkeep: stays current at little cost to byoo | mission G8, R-12 | 10 |
| P6 | One seam: a change of authoring form touches one place | mission R-17; F-B3 | 10 |
| P7 | Checked at assembly, naming the playbook and the fault | C-P6.5, C-P6.8; LB2 | 10 |

## Scores

Scale 1 (poor) to 5 (good). Totals are weighted means (maximum 5).

| | A own values | B own loader | C Agent Skills | D CDS Hooks card | E CACAO |
|---|---|---|---|---|---|
| P1 | 5: a play has text, an address and `worked`; no field can act | 5: three keys only; any other key is refused | 3: `allowed-tools` pre-approves tools (the page's field, experimental); a loader must refuse it | 4: the card's shape alone acts on nothing; the full form's `systemActions` and `autolaunchable` link do | 1: an action step "contains the actual commands to be executed" |
| P2 | 5: `Play.meets` gives role and stage each optional, several per address, declared order (`spec/logical/declarations.py::Play`) | 4: as A once read; declared order needs the file-name rule | 3: selection is by the description, which an agent reads; role and stage fit only in `metadata` | 2: selection is by hook and context, not role and stage | 2: no role or stage address; targets and triggers instead |
| P3 | 5: nothing added to the core; `Play` is a few lines already merged | 4: core unchanged; the loader and its front-matter subset are code byoo owns, beside the core | 3: core unchanged, but a YAML reader is a dependency of a component, where the base declares none | 3: new fields in `Play` and `Row`, so more in the core | 2: a workflow format to read before any address could be taken |
| P4 | 3: authors edit Python strings; guidance is readable through the listing, not as files | 5: plain markdown files read anywhere | 5: the glossary's one allowed sense, a play as a skill file; read by any agent that reads skills | 3: markdown detail inside a JSON payload | 2: JSON for security tools, with commands |
| P5 | 5: nothing to keep beyond the contract | 4: thirty lines and a note of the subset | 3: a specification with no release, commits to 2026-11-04 and an experimental field | 3: stable (v2.0.1, 2025-03-12) but a clinical specification, borrowed in shape only | 2: Committee Specification of 2023 with a 2024 extension; heavy to track |
| P6 | 5: the `Play` value is the seam; any file form reaches it through game code | 5: the loader is the one seam | 4: loader is one seam; its format's changes arrive through it | 3: changes `Play` and `Row`, which games and the listing share | 3: a loader would be one seam, over a large format |
| P7 | 5: `GameDeclaration._check_playbook` refuses an empty text, undeclared role or stage and a fourth `worked` value, naming the play (`spec/logical/declarations.py::GameDeclaration`) | 4: A's checks, plus refusal of a malformed file naming the file | 3: A's checks, plus the format's own (name and description limits, unknown keys) | 3: the card's required fields to check as well | 2: step kinds and commands to refuse by type |
| **Total** | **4.70** | **4.45** | **3.40** | **3.05** | **1.90** |

## Robustness

A leads B by 0.25, and C, D and E trail by 1.3 or more.

**Method (rerunnable).** Single-weight sweep: for each criterion in turn its weight runs from 0 to 100 and the other six keep their base proportions and are rescaled to sum to 100 minus that weight; totals are recomputed from the Scores table (weighted mean of the scores) at every point, and the flip point is the weight at which another option first leads (a crossing of two totals, solved exactly; the sweep is checked on a 0.01 step). A tie at a weight is not a lead. Scores are not changed. Random draws use one generator with seed 4: the weight draws first, then the cell draws.

| Criterion (base) | Flip point of the leader (A) |
|---|---|
| P1 (20) | none in 0 to 100 (at 100, A and B tie at 5) |
| P2 (15) | none in 0 to 100 |
| P3 (20) | none in 0 to 100 |
| P4 (15) | above 24.4, B leads (at 100, B and C tie at 5) |
| P5 (10) | none in 0 to 100 |
| P6 (10) | none in 0 to 100 (at 100, A and B tie at 5) |
| P7 (10) | none in 0 to 100 |

- **C, D and E are never first.** They lead under no single weight in 0 to 100.
- **A against B.** B takes the lead only where authoring by plain files outweighs the rest: P4 above 24.4. One point on any single cell, up or down, for any option, leaves A first.
- **Random weights** (20,000 draws, each weight exponential and normalised, seed 4): A 80.2%, B 19.9% (a tie shares the draw, so the shares sum to 100 within rounding). **Each score shifted by -1, 0 or +1** (independently and with equal chance per cell, clipped to 1 to 5; base weights; 20,000 draws, seed 4; a tie shares the draw): A 63.2%, B 36.8%.
- **Flip point named:** if games are mostly written by people who keep plays as files and a file form is wanted in the base (P4 above 24.4 and P3 not counted), choose B, and place its loader beside assembly, never in the core.

## Recommendation

**A: own code. Plays stay values of the game's declaration; the core holds them as given, checks them at assembly and returns those a row meets; no tool is added.** Place: **the core**, which already holds it (`spec/logical/declarations.py::Play`, `spec/logical/declarations.py::GameDeclaration`, `spec/logical/components.py::Row`, `spec/logical/listing.py`). A lighter tool would not do because there is none: the slot is a nonempty text and two optional names, and the research record's tests are met by that value alone; no candidate gives a guidance-only slot (the formats read either run what they hold or are written for coding agents alone). For the ACE's call.

**Physical choices.** The scope assigns none to this study. Recorded as left: the file form in which a game keeps its plays (B's loader, or a play as a skill file, C's layout, in the glossary's one allowed sense). It is the template game's and test support's, phase 5's, since the base opens no file and C-B5 (Version 0.7) clause C-B5.23 has a game outside the repository supply its own declarations. A game may therefore write a play as a skill file and read it in its own code.

**Findings (to go to him as requests; no contract edited here).**

1. *C-P6 (Version 0.1), Interface, "its label": incomplete.* The part "declares ... its label" without saying whose. `spec/logical/declarations.py::Play` has no label and `GameDeclaration` has `name`; whether a play, or the playbook, carries a label, and what reads it, is not stated.
2. *C-P6 (Version 0.1) and C-B5 (Version 0.7), clause C-B5.3: no bound.* Every row carries every play it meets in full, so a listing's size is rows times plays times text. Neither contract bounds a play's text or the plays a row returns, whereas the call's line has a bound in view (S11). Whether a bound sits on the text at assembly or the listing is for a ruling.

To S12, not a finding: C-B5 clause C-B5.22 makes an MCP tool list equal the listing, and says nothing of how the plays beside each row are rendered over MCP or the command line.

## Losing options and what would reopen them

- **B (own loader):** reopen if the template game or several games keep plays as files and each rewrites the same loader; then place it in the template game's support, still outside the core (P4 above 24.4).
- **C (Agent Skills layout):** reopen if games want their plays read as skills by assistants, with the loader refusing `allowed-tools`; it is B with another file form, and needs a YAML reader as a component's dependency. The specification has no release; reread its upkeep first.
- **D (CDS Hooks card):** reopen if a ruling wants a one-line summary and an urgency in a play (a change to C-P6's play and C-B5.3's row, a request to him); take the shape and not `systemActions`.
- **E (CACAO) and the screened-out formats:** reopen only if a game's plays must be run by an actuator, which is no longer guidance (C-P6.7) and belongs to S9.
