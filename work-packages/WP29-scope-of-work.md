# WP29 — Scope of work: the playbooks' contract and glossary entries (D-6), batch 3 applied

| | |
|---|---|
| **Status** | DRAFT (Wed 30 Dec 2026, 14:39, by the scope agent for PM13; revised 14:43 after a fresh review). Approved only by the recorded act below. Nothing in this package is executed before then |
| **Supervisor (accountable)** | mzargham |
| **Repository** | `DynamicalSystemsGroup/byoo`, on `dev`; this document is `work-packages/WP29-scope-of-work.md` |
| **Approval record** | The ACE's approval under the chief engineer's mandate, quoted with its time in `work-packages/WP29-decisions.md` (`ORG.md`; not yet written) |
| **Acceptance record** | The ACE's acceptance under the same mandate, in `WP29-decisions.md`. Inside the package, his review of the contract and glossary text (R-15) is a gate, recorded with its time in `MISSION-3-decisions.md` |
| **Mission** | `MISSION-3.md`: the phase 3 row, D-6, G4, G6, R-4, R-15, R-18. `MISSION-3-decisions.md`, Wed 30 Dec 2026: 14:17 (his ruling 3.1) and 14:40 (his glossary ruling: *play* the noun and *play* the verb; *skill file* for a play's implementation). `WP26-decisions.md`, 14:35 and 14:38. `work-packages/MISSION-3-phase-3-breakdown.md` (Q9) |
| **Number** | The breakdown's WP28 (the component trade studies, ending at the design acceptance) keeps its number; WP29 runs after WP26 and before WP28's acceptance |

## Purpose

He has ruled request 3 (3.1): a playbook is a collection of plays, each relevant at addressable situations; it need not cover every situation and may hold several plays for one; a play is a text giving a recommended course of action, how to assess or interpret it, and when it has run its course, with whether it worked: yes, no or cannot be determined. He has also ruled the glossary's words: *play* as a noun is one item of a playbook, apart from *play* as playing (*state of play*); *playbook* is a collection of plays; "skill file" is allowed only as the way a play is implemented, and section 8 is narrowed to say so. This package writes the rulings as a new playbook contract, C-B5.3's edit and the glossary text, for his review (R-15); then makes the executable contract in `spec/` and turns the pin. `spec/` is the executable specification, not base code (R-18).

## Reference commit

Request 3 as sent: `e2bc5b4d` (the pin `test_q9_...` in `tests/contract_examples/test_contract_review_desk.py`). The design reads `dev` at approval.

## Goals

- **G1. The rulings as contract and glossary text, reviewed first (R-15).** One reviewable diff; he has reviewed it before any `spec/`, pin or check change lands.
- **G2. The executable contract follows (D-6; G4, G6).** A game can declare a playbook, and the listing returns a player's plays.
- **G3. The design record kept.** Q9 reads applied at the end.

## Non-goals

- Base code (R-18); any dependency; the component trade studies (WP28).
- WP26's clauses and symbols; WP27's: C-B1's reading and receipt clauses, C-B2, C-B3, C-P4, C-B5.14 to C-B5.16. C-B5.3 is this package's alone.
- A play keyed by a condition of the state of play (request 3's option (d)), a record of whether a play worked, or anything that executes, selects or ranks plays: the base returns plays, and the choice stays the player's.
- Sending the text to him and recording his review: the ACE's acts, in one sitting with WP26's batch 2 text and WP27's.
- Merges to `main`, tags, releases and settings (the chief engineer's).

## Deliverables

| ID | Deliverable | Serves |
|---|---|---|
| D-1 | **The text**, as one diff: a new contract C-P6, *the base with the playbook slot* (`parts.md`, Version 0.1; the id follows the five slots, and the README's count and table with it); C-B5.3 edited (`adapter.md`, Version raised); the glossary (*play* added, *playbook* reworded, section 8's *skill file* row narrowed); the crosswalk lines that repeat them; the vocabulary checks that read section 8 (R-7); with a trace table in the unit's report, ruling to clause, marking each default that writes text as the ACE's reading | G1 |
| D-2 | **The executable contract**: `spec/logical/declarations.py` (`Play`; `GameDeclaration.playbook`, a tuple of `Play`, empty by default), `components.py` (`Row.plays`), `listing.py` | G2 |
| D-3 | **The pin as checks**: `test_q9_...` turned and renamed, with the planted cases of R-3 to R-6, in `tests/contract_examples/`; the review desk's guidance moved into a declared playbook | G2 |
| D-4 | **The records**: Q9 applied in the design record; the examples record citing the turned pin | G3 |

## Requirements

| ID | Requirement | Checked by |
|---|---|---|
| R-1 | **The text.** C-P6 has the five fields (README section 2); each invariant has a trace and a test form; it cites C-P5 for roles and C-P2 for stages and copies neither; C-B5.3 says the listing returns, with each row, the plays whose address the row meets, and that the action's own guidance stays separate (default 3) | The diff; a fresh review against the 14:17 row and the glossary ruling, clause by clause |
| R-2 | **The gate.** Nothing under `spec/`, `tests/contract_examples/`, `tests/scripts/` or `scripts/` lands on `dev` before his review is recorded. The text merges as he reviewed it, with his changes, re-reviewed fresh; the vocabulary checks change with the glossary and merge with the text after his review (default 7) | `git log --first-parent dev --format='%h %cI %s' -- spec tests/contract_examples tests/scripts scripts` must show no commit of this package before the review row's time; `git diff <reviewed commit> <merge commit> -- notes/mission-2/architecture/contracts docs/vocabulary` must show only the changes he asked for |
| R-3 | **Plays and addresses.** A game has one playbook, `GameDeclaration.playbook`, a collection of plays, empty by default (default 5). A play is a nonempty text and an address: a role and a stage, either left off to mean any (default 1). A game may have several plays at one address and none at another; a play naming a role or stage the game does not declare is refused at assembly as a conformance finding naming the slot and the fault | Planted cases: an empty playbook; a bare game with none; two plays at one address; an address with none; an undeclared role; an undeclared stage; an empty text |
| R-4 | **The listing.** A row carries the plays whose address it meets: a play with a role is for a player holding that role, a play with a stage for a row of a case at that stage, and a row of no case meets only plays with no stage (default 2). The listing reads no state of play to choose plays and chooses none: it returns all that meet, in declared order | The pin turned: the desk's referee at the review stage sees the declared plays and a player of another role or stage sees none; planted cases: no role, no stage, a row of no case, two plays in order |
| R-5 | **What a play holds.** The contract states that a play's text carries a recommended course of action, how to assess or interpret it, and when it has run its course, and that an outcome, where one is given, is yes, no or cannot be determined, none read as another. The base reads no outcome and checks only that the text is nonempty (default 4) | The invariants' test forms, as the contracts README (section 2) requires; the fresh review of the text |
| R-6 | **Guidance, not rules.** The base enforces nothing from a play: with every play deleted, a move resolves as before | A planted test: one fixture with and without a playbook gives equal verdicts |
| R-7 | **The glossary and its checks.** *play* is a new entry in section 3 in the glossary's form, one item of a playbook, apart from *play* the verb (*state of play*, *run of play*); *playbook* is a collection of plays for addressable situations, keeping *guidance, not rules*; the three values are named as *coupling* names three, with cannot be determined so written. Section 8's row: only *skill file* is reclaimed, allowed solely as the way a play is implemented and avoided in every other use; *skill* on its own stays avoided and the row's *say instead* is unchanged (default 6). The checks that read section 8 follow the row: the `SECTION_8` row and the entry-name snapshot in `tests/scripts/test_glossary_rulings.py`; `AVOID_WORDS` in `tests/scripts/rename_list_checks.py` (with `tests/scripts/test_rename_list.py` if its expected kinds change); and `scripts/check_vocabulary.py` with `scripts/vocabulary-terms.txt` and `vocabulary-allow.txt`, only if they flag the allowed sense | `uv run pytest tests/scripts/test_glossary_rulings.py tests/scripts/test_rename_list.py tests/scripts/test_glossary_gaps.py`, the snapshot holding exactly one new entry name, *play*; `scripts/check.sh` (vocabulary steps); planted cases: *skill file* as a play's implementation passes, in any other use fails, *skill* alone fails |
| R-8 | **The records.** Q9 reads applied in the design record, which reads request 3 at its sent commit; the examples record cites the turned pin by its new name | `tests/scripts/test_design_record.py`; `tests/scripts/test_examples_record.py` |
| R-9 | **Bounds and method.** The diff stays in the blast radius; `uv.lock` unchanged; the glossary's words, and none of section 8's other avoided words; no new hit of WP23's four renamed words; the chief engineer quoted nowhere; test first, red before green; units of about 600 hand lines or fewer, each reviewed fresh; no AI attribution; synthetic | `git diff --stat`; `uv lock --check`; `scripts/check.sh`; `tests/scripts/test_vocabulary_renames.py`; the units' pasted runs |

## Definition of good

- He reads one diff and sees the playbook as he ruled it: plays, not one text; addressed, not total; read by the player, not enforced.
- A designer declares a playbook in a few lines and reads it back as the guidance a player is shown.

## Definition of good enough

- His review of D-1 recorded with its time; R-2's log shows no gated path on `dev` before it.
- The pin turned; R-3 to R-6's planted cases green; the vocabulary checks follow the narrowed row (R-7); Q9 applied; `uv.lock` unchanged; exactly one glossary entry added.
- A fresh review bounded to R-1 to R-9 finds no open defect; `scripts/check.sh --full` and CI on `dev` green.

## Definition of done

Good enough is met, **no open item remains unresolved**, and the ACE has accepted the work by the acceptance record above.

## Suggested units (the PM's call after approval; not a requirement)

- **U1**: D-1 on its branch, the checks changed test first; a fresh review; the ACE sends the diff with WP26's and WP27's text; his changes made and re-reviewed; merged after his recorded review.
- **U2** (after U1, and after WP26's units on `declarations.py`, `components.py`, `listing.py` and the review desk, and WP27's on `listing.py` and `adapter.md`): the pin turned, test first, then `Play`, `playbook`, `Row.plays` and the listing (D-2, D-3).
- **U3** (last, after WP26's design-record edits have merged): D-4, and the fresh review of R-1 to R-9.

## Blast radius

Writes: `notes/mission-2/architecture/contracts/` (`parts.md`: C-P6; `adapter.md`: C-B5.3 and its Version; `README.md`: section 1); `docs/vocabulary/glossary.md` (*play*, *playbook*, section 8's row), `crosswalk/crosswalk.md`, `crosswalk/crosswalk.ttl`; `tests/scripts/test_glossary_rulings.py`, `tests/scripts/rename_list_checks.py`, `tests/scripts/test_rename_list.py`, `scripts/check_vocabulary.py`, `scripts/vocabulary-terms.txt`, `scripts/vocabulary-allow.txt` (only the lines the narrowed row forces); `spec/logical/declarations.py`, `components.py`, `listing.py`, and the examples and tests a changed symbol forces, each listed in its unit's report; `tests/contract_examples/` (the review desk and its test); `notes/mission-3/examples/README.md` (the pin's cell); `notes/mission-3/design/README.md` (Q9's status); the PM's records (`work-packages/WP29-*.md`, `board.md`, `INDEX.md`, `briefs/`). Not: WP26's and WP27's clauses and symbols; C-B5.14 to C-B5.16; `MISSION-3.md`; the decisions files other than `WP29-decisions.md`; `pyproject.toml`, `uv.lock`, `.github/`.

## Agent's defaults

The ACE approves or changes this list as one decision.

1. **A situation is addressed by role and stage**, the two things the glossary's *situation* holds that the listing can read, each optional as a grant's are (WP26's 1.4): the simplest form his words allow. Nearest request 3's option (b), as a collection of plays with the key optional; option (d)'s condition is not used. *(default)*
2. **A row of no case** meets only plays with no stage. *(default)*
3. **C-B5.3's per-action guidance stays separate** from the playbook: the action's own text with its strength is the rules' (C-P2); a play is a player's guidance. The listing returns both. *(default)*
4. **The base keeps no record of whether a play worked.** The three values are the contract's vocabulary for a stated outcome; who reports one, and where, is not fixed, so no ledger or coupling clause is edited. *Cannot be determined* is the glossary's wording for a third value; his words were "i don't know". Shown to him with D-1. *(default)*
5. **Where plays live:** `GameDeclaration.playbook`, a tuple of `Play`, empty by default, so a game with none runs as before. *(default)*
6. **Section 8's row** keeps *skill* avoided on its own and reclaims only *skill file*, in the one sense, as his ruling says. *(default)*
7. **The vocabulary checks merge with the text in U1**, since the glossary and the checks that read it cannot be green apart. *(default)*

## Open decisions (for the supervisor)

None. Every ruling WP29 applies is recorded (14:17 and the glossary ruling). Defaults 1 to 4 write text as the ACE's readings and go to him in D-1's trace table, so his review settles them.
