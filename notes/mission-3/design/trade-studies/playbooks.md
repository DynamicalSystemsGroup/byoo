# Trade study S6: the playbook slot (how a game's plays are held, addressed and returned)

| | |
|---|---|
| **Status** | WP28 study S6, a record of deliverable D-1 (`work-packages/WP28-scope-of-work.md`; mission R-18). A recommendation for the ACE's call, logged in `work-packages/WP28-decisions.md`. Read against `dev` at `7142e125`. |
| **Level** | Logical, with the physical choice named only where it is what is compared. The scope assigns this study no physical choice. |

## Question

What serves the playbook slot: own code, or an existing tool or format, for holding a game's plays, addressing each by role and stage, and returning those a row meets beside the listing?

- **Serves.** C-P6 (Version 0.1): one playbook per game, empty by default; a play is a nonempty text, an address (a role and a stage, each optional) and, where given, whether it worked; the base offers the plays to the listing and nothing else. C-B5 (Version 0.18), clause C-B5.3: with each row the listing returns every play whose address the row meets, in declared order, apart from the action's own guidance. Mission R-4 and R-5, and G7 (a thin core).
- **Hard to undo.** The shape of a play is what a game's authors write and what the listing returns; a change after games exist moves every game's playbook. The file form is not hard to undo, since the base opens no file.
- **Not decided here.** A file form for a game's plays is the game's (or phase 5's template game's); the rendering of plays over MCP and the command line is S12's.
- **Read as merged.** `spec/logical/declarations.py::Play` holds `text`, `role`, `stage` and `worked`, and `meets(roles, stage)`; `spec/logical/declarations.py::GameDeclaration` holds `playbook` as a tuple of plays in declared order and refuses at assembly an empty text, an undeclared role or stage, and a fourth value of `worked` (C-P6.2, C-P6.4, C-P6.5); `spec/logical/components.py::Row` carries `plays`; `spec/logical/listing.py` selects them by role and stage alone and reads no state of play to do so. The slot is already own code, a few lines, with no dependency.

## Sources

- `notes/mission-2/architecture/contracts/parts.md`, C-P6 (Version 0.1), clauses C-P6.1 to C-P6.8; `notes/mission-2/architecture/contracts/adapter.md`, C-B5 (Version 0.18), C-B5.3 and C-B5.22; read at `7142e125` at Version 0.7 and re-read at the head in the last note below.
- `docs/vocabulary/glossary.md`: *play*, *playbook*, *policy*, *SOP*, and section 8's row on *skill file* (a play may be implemented as a skill file, the one allowed sense).
- `notes/mission-3/research/slots.md`, the playbooks entry: its five tests (readable text; selected by situation; advice only; held as given; optional), its eight candidates and their reads. Mission 2 has no study of this part, so nothing is carried.
- The first mission's guidance store, read as `git show f2d8fcec:src/byoo/domain/guidance.py` (54 lines; held text delivered byte for byte, no file opened by the base): evidence of a need, not a constraint.
- Public pages and repository files, read on 30 Dec 2026:
  - CDS Hooks: https://cds-hooks.hl7.org/ (the specification page: CC BY 4.0, copyright HL7 International and Boston Children's Hospital); https://github.com/HL7/cds-hooks (repository LICENSE: Apache-2.0, via GitHub's API; latest commit 2026-11-24, not archived); https://api.github.com/repos/HL7/cds-hooks/releases (latest release v2.0.1, STU2 Errata 1, published 2025-03-12).
  - Agent Skills: https://github.com/agentskills/agentskills (Apache-2.0 for code and CC-BY-4.0 for documentation, the repository page; no release listed); https://api.github.com/repos/agentskills/agentskills/commits (latest commit 2026-11-04); https://agentskills.io/specification (the front matter fields).
  - CACAO Security Playbooks 2.0: https://docs.oasis-open.org/cacao/security-playbooks/v2.0/security-playbooks-v2.0.html (Committee Specification 01, 27 November 2023, copyright OASIS Open 2023, provided under the Non-Assertion Mode of the OASIS IPR Policy; not an OASIS Standard); https://www.oasis-open.org/committees/tc_home.php?wg_abbrev=cacao (the latest item listed there is Layout Extension 1.0, a Committee Specification approved 2024-06-07).
  - The research record's reads of the remaining candidates (29 Dec 2026), `notes/mission-3/research/slots.md`, the playbooks entry.

**Re-read after WP27's acceptance (`47c866fd7`).** Commit read: `7142e125` (the Status row's "Read against `dev`"; the study has no "Commit read" row). `git diff 7142e125 47c866fd7 --stat` over the cited files: `parts.md` 10 lines, all in C-P1 (C-P6 untouched, Version 0.1 as cited); `adapter.md` 14 (C-B5.15's wording and the Interface's action sentence, the Version, Rests on, Refusals; C-B5.3, C-B5.22 and C-B5.23 untouched); `spec/logical/declarations.py` (`Play`, `GameDeclaration`) and `pyproject.toml` unchanged; `spec/logical/components.py` 75 (`Row` untouched; the changes are in intake, `state_check`, `advance`, the events and `Custodian`); `spec/logical/listing.py` 69 (the plays' selection untouched; the changes add `sink`, `listed` and `_evaluated`). Moves nothing: no WP27 ruling touches the playbook, its address or the rows' plays, and the call's line (U8, U8b) carries no play and no listing size, so finding 2 (no bound on the listing's size) stands as written; *status* for *outcome* (U10) is in a clause the study does not cite. C-B5 was read at 0.7 and is now 0.8, not rewritten. S12 has answered the question passed to it (how the plays are rendered); the study's own findings are left as they stand. The totals, sweeps and draws stand and the recommendation stands.

**Re-read against the contracts at the head (`df47fcbdb`, WP28-U18c).** `git diff 47c866fd7 df47fcbdb -- notes/mission-2/architecture/contracts/` on the cited clauses: C-P6 (0.1) is unchanged; C-B5 is at 0.18 (read at 0.7), and of C-B5.3, C-B5.22 and C-B5.23 the first two changed (C-B5.23 and C-B5.15 did not).
- **C-B5.3.** The listing's result for each row is now the result of the state check's first stage, read from the state of play as the last fixed index left it, a lookup that takes no reading and calls no oracle but a coupled guard's coupling (C-B5.4), the estimate running only when a move is made (his rulings 31 Dec 2026, 15:47, Q1, and 17:16, 2). The clause's sentences on the plays are word for word as read: all the plays whose address the row meets, in declared order, a play with a role meeting the row when the actor holds it, a play with a stage when the case is at that stage, a row of no case meeting only plays with no stage, the listing choosing plays from no state of play, and the action's guidance kept separate from the plays. Criterion P2 (selection by role and stage, declared order) and P7 read the same clause; no cell moves.
- **C-B5.22.** An entry of an MCP adapter's tool list is one action in one case (or none), the filter is the role check and the first stage, and a fetch is one listing. It says nothing of how the plays beside a row are rendered, so the note "To S12" stands, and Finding 2 (no bound on a listing's size: rows times plays times text) stands: a row is now one per action and case, and neither clause bounds it.
**No cell moves; the totals, sweeps and both draw sets (20,000 each, seed 4) stand as printed, and the recommendation (own code in the core, A and B as the study leaves them) stands.** Cited Versions for C-B5 in the Serves and Sources bullets are now 0.18; C-P6 stays 0.1.

**Re-read against the contracts as of `f9534773b` (WP28-G1).** `git diff df47fcbdb f9534773b -- notes/mission-2/architecture/contracts/` over the clauses this study cites. Versions now: C-P6 (Version 0.1), unchanged; C-B5 (Version 0.25). Clause by clause:
- **C-B5.3, changed in meaning in its lookup half; no cell.** A listing calls no oracle or coupling; a row reads the coupling's answer last kept for its case, or cannot be determined (C-B5.4; his ruling of 1 Jan 2027, 19:30). The sentences on the plays, which P2 and P7 read, are word for word as read.
- **C-B5.22, changed in meaning the same way.** A fetch calls no coupling. It is cited only in the note to S12, which stands, and Finding 2 (no bound on the listing's size) stands.
- **C-B5.23, changed in meaning for the CometBFT filling.** The node beside the application runs under one process supervisor. The sentence the study cites, that a game outside the repository runs without a change to the core, is word for word as read, so the left file form stays phase 5's.
- **In the notes: C-B5.4.** A listing row calls no coupling; no play depends on it.
- **Unchanged.** C-P6.1 to C-P6.8 and C-B5.15.

**Rescored.** No cell. The totals (A 4.60, B 4.45, C 3.40, D 3.05, E 1.90), the sweeps and both draw sets stand as printed. **The pick holds:** own code in the core, A and B as the study leaves them.

## Alternatives

| ID | Option | Concretely |
|---|---|---|
| A | **Own code: plays as values of the declaration** (as merged) | A game writes `Play(text, role, stage, worked)` values in its declaration. The base checks them at assembly and the listing returns those a row meets. The base opens no file. A game that keeps its text in files reads them in its own code. |
| B | **Own code, plus a loader for markdown plays** | A: and a loader of about thirty lines of the standard library reads one markdown file per play, with a front matter of the three optional keys `role`, `stage` and `worked` (one `key: value` per line; no YAML), and hands `Play` values to the declaration. Declared order is file-name order. It sits outside the core, with a game's assembly. |
| C | **Agent Skills layout** (research candidate: Agent Skills) | One directory per play with a `SKILL.md`: YAML front matter (`name`, `description`, `metadata` for role and stage) and a markdown body, read by a YAML reader (PyYAML is in the `spec` group only; the base declares none). |
| D | **CDS Hooks card as the shape of a play** (research candidate: CDS Hooks) | Each returned play becomes a card: a one-line `summary`, an `indicator`, a `source` and a markdown `detail`. Shape adopted, no library: it adds fields to C-P6's play. |
| E | **CACAO playbook** (research candidate: CACAO Security Playbooks 2.0) | A JSON workflow of start, end, action, playbook-action, parallel and conditional items, held as the play. |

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
| P1 | 5: a play has text, an address and `worked`; no field can act (C-P6.7; `spec/logical/declarations.py::Play`) | 5: three keys only, any other key refused by the loader (C-P6.7) | 3: `allowed-tools` pre-approves tools (https://agentskills.io/specification); a loader must refuse it, which C-P6.7 requires | 4: a card's `summary`, `indicator` and `detail` act on nothing; the full form's `systemActions` and `autolaunchable` link do (research record, tests 3) | 1: an action item "contains the actual commands to be executed" (the CACAO specification page; C-P6.7) |
| P2 | 5: `Play.meets` gives role and stage each optional, several plays per address, declared order (C-P6.5, C-P6.6; `spec/logical/declarations.py::Play`) | 4: the loader yields `Play` values, so address and order are A's, with the order set by a file-name rule the loader must state (C-P6.6) | 3: the same loader and file-name order as B, but role and stage ride in the free `metadata` field, outside the format's defined fields (https://agentskills.io/specification), so a game names them by convention | 2: a card is selected by hook and context, not role and stage (https://cds-hooks.hl7.org/; C-P6.5) | 2: no role or stage address; targets and triggers instead (the CACAO specification page; C-P6.5) |
| P3 | 5: nothing added to the core; `Play` is a few lines already merged (C-P6.2; `spec/logical/declarations.py::Play`) | 4: core unchanged; the loader and its front-matter subset are code byoo owns, beside the core (mission G7) | 3: core unchanged, but a YAML reader is a dependency of a component, where the base declares none (`pyproject.toml`: `dependencies = []`; PyYAML only in the `spec` group) | 3: new fields in `Play` and `Row`, so more in the core (C-P6.2 admits text, address and `worked` only) | 2: a workflow format to read before any address could be taken (the CACAO specification page; C-P6.2) |
| P4 | 3: authors edit Python strings; guidance is readable through the listing (C-B5.3), not as files | 5: plain markdown files read anywhere (glossary *playbook*) | 5: the glossary's one allowed sense, a play as a skill file; any agent that reads skill files reads it (glossary, section 8) | 3: markdown `detail` inside a JSON payload (https://cds-hooks.hl7.org/) | 2: JSON for security tools, with commands (the CACAO specification page) |
| P5 | 5: no outside format or loader to follow; the only upkeep is keeping `Play` and `GameDeclaration._check_playbook` in step with C-P6's Version line, which any revision of the contract costs every option (C-P6; `spec/logical/declarations.py::Play`) | 4: thirty lines and a note of the subset; no outside format to follow (mission G8) | 3: no release, latest commit 2026-11-04, `allowed-tools` still experimental (https://github.com/agentskills/agentskills; the specification page) | 3: v2.0.1 of 2025-03-12 and a commit of 2026-11-24 (https://api.github.com/repos/HL7/cds-hooks/releases), but a clinical specification borrowed in shape only | 2: Committee Specification 01 of 27 Nov 2023 and a 2024 extension (https://www.oasis-open.org/committees/tc_home.php?wg_abbrev=cacao); a large format to track |
| P6 | 4: the `Play` value is the one seam between authoring and the listing (`spec/logical/components.py::Row`), but a game that moves its plays into files writes its own reading code, so the change is repeated in each game and not made once | 5: the loader is the one seam (mission R-17) | 4: the loader is one seam, and the format's own changes arrive through it (mission R-17) | 3: changes `Play` and `Row`, which games and the listing share (`spec/logical/components.py::Row`) | 3: a loader would be one seam, over a large format (mission R-17) |
| P7 | 5: `GameDeclaration._check_playbook` refuses an empty text, an undeclared role or stage and a fourth `worked` value, naming the play (C-P6.2, C-P6.4, C-P6.5; `spec/logical/declarations.py::GameDeclaration`) | 4: A's checks, plus refusal of a malformed file naming the file (C-P6.5) | 3: A's checks, plus the format's own (the format's own name and description limits; https://agentskills.io/specification) | 3: the card's required `summary`, `indicator` and `source` to check as well (https://cds-hooks.hl7.org/) | 2: item kinds and commands to refuse by type (the CACAO specification page; C-P6.8) |
| **Total** | **4.60** | **4.45** | **3.40** | **3.05** | **1.90** |

## Robustness

A leads B by 0.15, and C, D and E trail A by 1.2 or more. The lead is close: B overtakes A at single weights and at one-point cell changes, listed below.

**Method (rerunnable).** Single-weight sweep: for each criterion in turn its weight runs from 0 to 100 and the other six keep their base proportions and are rescaled to sum to 100 minus that weight; totals are recomputed from the Scores table (weighted mean of the scores) at every point, and the flip point is the weight at which another option first leads (a crossing of two totals, solved exactly; the sweep is checked on a 0.01 step). A tie at a weight is not a lead. Scores are not changed. Random draws use the standard library's `random.Random(4)`, a fresh generator for each set. Weights: for each of 20,000 draws, `expovariate(1.0)` per criterion in table order, normalised. Cells: for each of 20,000 draws, for each option and criterion in table order, `choice((-1, 0, 1))` added and clipped to 1 to 5, at base weights. A tie shares the draw. Shares are rounded half up to one decimal place from the draw counts.

| Criterion (base) | Flip point of the leader (A) |
|---|---|
| P1 (20) | none in 0 to 100 (at 100, A and B tie at 5) |
| P2 (15) | none in 0 to 100 (A and B tie at 0; A leads above) |
| P3 (20) | below 5.9, B leads |
| P4 (15) | above 20.9, B leads (at 100, B and C tie at 5) |
| P5 (10) | none in 0 to 100 |
| P6 (10) | above 21.7, B leads |
| P7 (10) | none in 0 to 100 |

- **C, D and E are never first.** They lead under no single weight in 0 to 100.
- **A against B.** B takes the lead at P4 above 20.9 (authoring by plain files), at P6 above 21.7 (one seam for a change of authoring form) and at P3 below 5.9 (a thin core counted almost for nothing). Single cells: one point off A on P1 or P3 hands B the lead, and one point off A on P2 or P4, or one point on B's P2, ties them; one point on B's P3 hands B the lead. Any other one-point change leaves A first.
- **Random weights** (20,000 draws, each weight exponential and normalised, seed 4): A 66.8% (13,365 draws), B 33.2% (6,635 draws). **Each score shifted by -1, 0 or +1** (independently and with equal chance per cell, clipped to 1 to 5; base weights; 20,000 draws, seed 4; a tie shares the draw): A 55.7%, B 44.2%, C 0.1%.
- **Flip point named:** if games are mostly written by people who keep plays as files (P4 above 20.9), or a change of authoring form must touch one place for every game (P6 above 21.7), ship B's loader, placed beside assembly and never in the core. A and B are not ranked: the core is the same in both, and whether a loader ships is left to the game or phase 5.

## Recommendation

**The core holds A: own code. Plays stay values of the game's declaration; the core holds them as given, checks them at assembly and returns those a row meets; no tool is added. A and B are not ranked.** They share this core; B adds only a loader of about thirty lines outside it, which the scope assigns to the game or phase 5. A's 0.15 lead lies within the study's own noise (B first under 33.2% of random weights and 44.2% of cell shifts), and B's P3 of 4 is a judgement, since B puts nothing in the core. Place: **the core**, which already holds it (`spec/logical/declarations.py::Play`, `spec/logical/declarations.py::GameDeclaration`, `spec/logical/components.py::Row`, `spec/logical/listing.py`). A lighter tool would not do because there is none: the slot is a nonempty text and two optional names, and the research record's tests are met by that value alone; no candidate gives a guidance-only slot (the formats read either run what they hold or are written for coding agents alone). For the ACE's call.

**Physical choices.** The scope assigns none to this study. Recorded as left: the file form in which a game keeps its plays (B's loader, or a play as a skill file, C's layout, in the glossary's one allowed sense). It is the template game's and test support's, phase 5's, since the base opens no file and C-B5 (Version 0.18) clause C-B5.23 has a game outside the repository supply its own declarations. A game may therefore write a play as a skill file and read it in its own code.

**The outside tool that came closest** is Agent Skills (C), at 3.40 against A's 4.60: the one outside format whose files an assistant already reads, and the glossary's one allowed sense for a play. No single weight puts it first (at P4 = 100 it only ties B at 5). Even if its specification reached a release, dropped `allowed-tools` as experimental and defined role and stage as fields, and Python read YAML in its standard library, C's cells would rise to P1 5, P2 4, P3 4 and P5 3 and total 4.15, still under B's 4.45. What would flip the choice to it is the criteria and not the tool: it leads only where a game's plays must be read as skill files by assistants with no byoo code between (P4 near 100), and then B's loader reading its layout does the work, so the tool is used as a file form and the code stays own.

**Findings (to go to him as requests; no contract edited here).**

1. *C-P6 (Version 0.1), Interface, "its label": a reading, no change.* "Its label" is the playbook part's own label (LB1), as the contracts README section 1 says every part carries one. `spec/logical/declarations.py::GameDeclaration`'s `playbook` carries none, as no part in `spec/logical/declarations.py` carries a version. No change to C-P6, or a spec-wide request.
2. *C-P6 (Version 0.1) and C-B5 (Version 0.7), clause C-B5.3: no bound on the listing's size.* Every row carries every play it meets in full, so a listing's size is rows times plays times text. A bound on a play's text at assembly would change C-P6.2, which has the base check a nonempty text "and nothing else of it", so it is a contract change and goes to him as a request. A cap on the plays per row or on the listing's size is a physical or adapter choice, for phase 4 or S12. Outcomes: either a ruling adds a bound, or no change: an adapter's rendering limit.

To S12, not a finding: C-B5 clause C-B5.22 makes an MCP tool list equal the listing, and says nothing of how the plays beside each row are rendered over MCP or the command line.

## Losing options and what would reopen them

- **B (own loader, not ranked against A):** reopen if the template game or several games keep plays as files and each rewrites the same loader; then place it in the template game's support, still outside the core (P4 above 20.9).
- **C (Agent Skills layout):** reopen if games want their plays read by assistants as skill files, with the loader refusing `allowed-tools`; it is B with another file form, and needs a YAML reader as a component's dependency. The specification has no release; reread its upkeep first.
- **D (CDS Hooks card):** reopen if a ruling wants a one-line summary and an urgency in a play (a change to C-P6's play and C-B5.3's row, a request to him); take the shape and not `systemActions`.
- **E (CACAO) and the screened-out formats:** reopen only if a game's plays must be run by an actuator, which is no longer guidance (C-P6.7) and belongs to S9.
