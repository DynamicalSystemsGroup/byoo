# WP39 — Scope of work: the contract text package

| | |
|---|---|
| **Status** | DRAFT for the ACE (Fri 01 Jan 2027, 15:19, by a scope agent for PM15). It is approved only by the recorded act below, and nothing in it is executed before then |
| **Supervisor (accountable)** | mzargham |
| **Approval record** | The ACE's approval under the chief engineer's mandate, quoted with its time in `work-packages/WP39-decisions.md` |
| **Acceptance record** | The ACE's acceptance in `WP39-decisions.md` |
| **Mission** | `MISSION-3.md`, phase 3, R-15, R-18; `MISSION-3-decisions.md`, Fri 01 Jan 2027: 12:13 (the engine is a slot), 15:10 (his read: the low-level items are not his), 15:11 (the ACE's call deciding each of them as a default, on the written recommendation; `candidate.md` cites it as 15:12); Thu 31 Dec 2026, 19:51 (W-1); `WP39-decisions.md`, 15:13 (the package planned). Inputs: `notes/mission-3/design/candidate.md` section 2, the list this package carries |

## Purpose

The design candidate lists the ACE's calls for the chief engineer's sight, and the design is accepted (WP28) on that candidate. Until the accepted text is in the contracts and the glossary, the record contradicts the design it describes: the engine is a slot in his ruling but not in C-P4; W-1 is yielded but in no clause; the simple game, the identity picks and the step bound exist only as proposals. WP39 carries that text into `notes/mission-2/architecture/contracts/` and `docs/vocabulary/glossary.md`, item by item, each traced to its source, with no meaning beyond the recommendation the ACE accepted.

## R-15 and this package

R-15 sends each change to a slot or hookup contract to the chief engineer, checked by the contracts' `git log` against the decisions files. He has said how that holds for these items: at 15:10 and 15:11 he made them the ACE's, decided as revisable defaults, and he sees them as one list (`candidate.md` section 2). So R-15 is met when each contract commit names the decisions row it carries (his 12:13 ruling for the engine, the ACE's 15:11 call for the rest) and the items are in the list he sees. No further allowance from him is needed where the ACE's calls stand. A text that would go past its recommendation, or re-trade a pick and change its meaning, is his: the unit stops and the ACE is told.

## Goals and non-goals

- **G1. The engine as a slot, with A3.** His 12:13 ruling's text (`proposals/engine-slot.md`) with its three wording defaults; W-1's texts entering with the acceptance (A3), confined to games on the CometBFT filling.
- **G2. The queued move, and the estimate.** H13 (b), H15 (b, settle first), H16 (b, the actor and roles kept with a queued move) and H17 (b, the as-if state).
- **G3. The simple game and the step bound.** G5b's three clauses (no actuator where nothing outside is written or read); C-B5.38, a deterministic step bound per call with its meter physical; and, as default 9, C8h's clarifying sentence for C-B2.6.
- **G4. Identity.** C-B4.3 (a subject never reassigned); C-B4.4 with C-B3's actor sentence (claims out of the record); C-B5.21 (a signed request's wire check). Q for the actuation's identity and no verification record need no text.
- **G5. The glossary.** Its tiers, and entries for *base* and *guard*.
- **Not:**
  - the mission amendment's text (the ACE drafts it; it stays his);
  - any base code change in `spec/` or `tests/`, the phase 4 inputs (the meter, the node's binary, the block store, several validators, a game moving between fillings), and WP28's closing review and acceptance;
  - re-trading any pick, or adopting an item not in the 15:11 list (H9 and H10's option (b), the glossary's merges of near-synonyms, the verification record, T4's B text);
  - H14 (a), H18 (a), H19 (a) and C-B1.2, which change no text: they are recorded as carried with none;
  - the private names in older records; a private source or the confidential KOI-net specification;
  - an outward act.

## Deliverables

| ID | Deliverable | Serves |
|---|---|---|
| D-1 | **The contract text**, in `parts.md`, `adapter.md`, `bindings.md` and `couplings.md`: each clause below with its text, test form, raised Version and Revision line | G1 to G4 |
| D-2 | **The glossary**: the tiers, the two entries, the header naming where the change is recorded, with `tests/scripts/test_glossary_rulings.py`'s data updated first; the two lines of `docs/guides/simple-game.md` that say the entries are missing | G5 |
| D-3 | **The trace**, `work-packages/WP39-trace.md` *(default 15)*: one row per item, with its clause, the Version that carries it, its source (file and line at a named commit), and every word that differs from the draft, with why | G1 to G5 |
| D-4 | **The records**: the design README's contracts table and its items for his sight; `WP39-decisions.md`, `board.md`, WP39's row in `INDEX.md` | G1 to G5 |

**The items, and where their text is drafted** (paths under `notes/mission-3/` unless named otherwise):

| Item | Clauses | Drafted text |
|---|---|---|
| Engine slot | C-P4 Interface (sequencing item); C-B5.23 and C-B5's Interface (*C-B5 adapters*); C-B5's Refusals (assembly) | `design/proposals/engine-slot.md` lines 11, 15, 21, 25; the wording defaults in `design/review-round-2027-01-01.md` lines 61 to 63. The C-P4 sentence must be redrafted to carry them, so no drafted text exists for its final form (default 4) |
| A3 (W-1, CometBFT filling only) | C-B5.37 (P-1), C-B5.14 (P-2), C-B5.35's first test line (P-4); C-B1.2 none | `research/mitigations/worker.md` lines 185, 186, 189, 191; the reach in `engine-slot.md` lines 49, 57, 65 |
| H13 (b) | C-B5.31 and its test column (P-3, with nothing declared only) | `worker.md` line 187, first half; `design/whole-design-review.md` line 97 |
| H15 (b) | C-P3.5, C-B5.35, C-P4.13 | `research/mitigations/fourth-form.md` lines 104 to 106 (its rig-wide reading, line 108). No test form is drafted (default 8) |
| H16 (b) | C-B5.2; C-B4.4's cross-reference | `research/mitigations/entries.md` line 130. No test form is drafted, and C-B4.4's "keeps no identity" has no drafted sentence (defaults 6, 8) |
| H17 (b) | C-K3.6 | `closure/trades/g3-as-if-update.md` line 81 |
| G5b | C-B1.17 (new), C-B5.16, C-B5.25 (a sentence and one row) | `design/proposals/bare-game-actuator.md` lines 101, 103, 105 to 111 |
| C-B5.38 | C-B5.38 (new), C-B5's Refusals | `research/mitigations/c8g-game-call-bound.md` lines 108 to 114, at `fc81f99e0` on `WP35-C8g` |
| C8h *(default 9)* | C-B2.6, one sentence | `research/mitigations/c8h-coupling-answer.md` line 104, at `c6a41ecd1` on `WP35-C8h` |
| Identity | C-B4.3; C-B4.4 and C-B3's actor row; C-B5.21 | `identity/synthesis.md` lines 74 and 75, 106 and 107, 94 and 95 |
| Glossary | the tiers; *base*; *guard* | None drafted: the candidate at `9ad7eb564^`, lines 105 to 110, names the three tiers; `docs/guides/simple-game.md` lines 144 and 146 give working senses (defaults 10, 11) |

**Where the drafts disagree.** (1) The reach of H13, H15 and H16: their texts carry no filling, and WP28-G7's review found each trigger arises on the base filling too, for a write left queued (`WP28-decisions.md`, 12:27; `review-round-2027-01-01.md` line 60), while `candidate.md` line 29 summarises them as CometBFT's. The review round's finding is the recommendation written, so they reach both fillings *(default 17)*, and the candidate's line is the ACE's to correct. (2) C-B5.35: the engine slot adds a reach sentence after the sentence H15 replaces (default 5).

## Requirements

| ID | Requirement | Checked by |
|---|---|---|
| R-1 | **Every item carried.** Each item of the 15:11 row, the 12:13 ruling's text and default 9 has a trace row naming its clause, the Version that carries it and its source | D-3 cross-checked against the 15:11 row and `candidate.md` section 2 |
| R-2 | **No meaning beyond the recommendation.** Each clause's text is its drafted text, except the words D-3 lists, each with its default; where no draft exists, the new words say no more than the recommendation and its default | A fresh review comparing each clause with its source |
| R-3 | **IDs, Versions and Revision lines.** Each changed clause keeps its ID; the only new IDs are C-B1.17 and C-B5.38. Each touched contract's minor Version is raised, with a Revision line naming the clauses, the source and the decisions row; the design README's contracts table matches | `uv run --frozen pytest -q tests/scripts/test_trade_studies.py tests/scripts/test_design_record.py` |
| R-4 | **Test forms.** Each changed or new clause carries its test form, drafted or written under default 8 | Inspection of each clause in D-1 |
| R-5 | **W-1 confined.** P-1, P-2 and P-4 reach the CometBFT filling only, and the base filling keeps today's words for C-B5.37, C-B5.14 and C-B5.35's test line | Inspection; the fresh review |
| R-6 | **The glossary.** Each new or moved entry has its four cells and one gap word; each entry appears once; the records check's data is changed before the glossary and cites the 15:11 row; every link to a moved entry resolves | `uv run --frozen pytest -q tests/scripts/test_glossary_rulings.py tests/scripts/test_documentation_scope.py`; the vocabulary check |
| R-7 | **Untouched.** `spec/`, every test outside `tests/scripts/`, `MISSION-3.md`, the design candidate, the proposals and research pages, `pyproject.toml` and `uv.lock` are unchanged | `git diff --exit-code <merge base> -- spec tests/closure tests/contract_examples tests/functional tests/guides tests/logical tests/physical tests/support tests/surface MISSION-3.md notes/mission-3/design/candidate.md notes/mission-3/design/proposals notes/mission-3/research pyproject.toml uv.lock` is empty |
| R-8 | **R-15 traced.** Each contract commit names its decisions row; each WP39 decisions row saying his sight is indexed in the design README in the same push | `git log -- notes/mission-2/architecture/contracts`; `test_trade_studies.py::test_his_sight_items` |
| R-9 | **Method.** Test first where a test applies; units of about 600 lines or fewer, fix rounds of 60 or fewer, each reviewed fresh; glossary words; no AI attribution; record times from `date`; repository-relative paths | The reviews; `ruff format --check`; the vocabulary check; `test_no_local_paths.py` |

## Definitions

- **Good:** the contracts and the glossary say what the accepted design says, so that WP28's review reads one record, and the chief engineer's list and the text agree line for line.
- **Good enough:**
  - every item of the table is carried, with its source (R-1), and no clause goes past its recommendation (R-2);
  - R-1 to R-9 hold, and a fresh review bounded to them finds no open defect;
  - `scripts/check.sh --full` and CI on `dev` are green.
- **Done:** good enough, **no open item unresolved**, and the ACE's acceptance recorded.

## Units (the PM's call), sized first

| Unit | Work | Size |
|---|---|---|
| C1 | the engine slot and A3: C-P4's item, C-B5.23, the Refusals, P-1, P-2 and P-4 on the CometBFT filling; the README table | about 250 lines |
| C2 | the queued move and the estimate: H13, H15 (with default 5), H16's C-B5.2, H17 | about 200 |
| C3 | identity: C-B4.3, C-B4.4 (T1c and H16's cross-reference), C-B3's actor row, C-B5.21 | about 150 |
| C4 | the simple game and the step bound: C-B1.17, C-B5.16, C-B5.25, C-B5.38 and its Refusals, C-B2.6 (default 9) | about 250 |
| G1 | the glossary: the records check's data first, then the tiers, *base*, *guard*, the header and the guide's two lines | about 350 |
| R | the trace completed, the his-sight rows, the README's prose that still calls these texts proposed | about 120 |

C1 starts on approval. C1 to C4 run in that order, since each edits `adapter.md` and raises Versions in turn; C4 waits until WP35's gate merges C8g and C8h into `dev` *(default 14)*. G1 writes other files and runs beside them. R follows the last. Each unit is reviewed fresh and merged through a gate; WP39 merges before WP28's acceptance.

**Blast radius.** Writes: the four contract files; `docs/vocabulary/glossary.md`; `docs/guides/simple-game.md` (two lines); `tests/scripts/test_glossary_rulings.py` (its data); `notes/mission-3/design/README.md`; `work-packages/WP39-*.md`, `board.md`, `briefs/`, `INDEX.md` (WP39's row). Not: anything R-7 names.

## Agent's defaults (approved or changed as one decision; each is a revisable default)

1. The fillings are called *the base filling* and *the CometBFT filling*; *null* stays a single rule's null (the review round's carried item).
2. The rig's binding names the filling and nothing is inferred from the rules; a declared rule the named filling cannot honour is refused at assembly naming the rule and the filling. No draft lists which rules those are, so the clause gives the refusal's form only, and the list is phase 4's build.
3. The engine is "chosen in the rig's binding, with the custodian and the designer", not called a slot of the game; the glossary's *slot* is unchanged.
4. C-P4's sequencing sentence is redrafted from `engine-slot.md` section 1 under defaults 1 to 3; its test form is section 1's, with the filling named in the binding.
5. C-B5.35 takes H15's replacing sentence; the engine slot's section 3.3 sentence is not added where it restates what H15 replaces, and only P-4's test line is marked for the CometBFT filling.
6. H16 gives C-B4.4 a cross-reference only ("except the record of a queued move, C-B5.2"), written with T1c's C-B4.4 change in C3.
7. One minor Version per contract per unit, each with a Revision line citing his 12:13 ruling or the ACE's 15:11 call, the source page and "for his sight".
8. Where no test form is drafted (H15, H16) it is written from the proof the recommendation rests on (`fourth-form.md` section 5; `entries.md` section 5); an Interface change's test form goes in the clause it cites (C-P4.7, C-B5.25).
9. C8h's sentence for C-B2.6 is carried: it changes no meaning (its page says so), and the ACE may drop it.
10. The tiers: a first section, *Start here*, holds the words a designer meets first, moved rather than copied; sections 1 to 7 keep the contract vocabulary and their numbers; sections 8 and 9 are the rest. Tier one is the words `docs/guides/simple-game.md` lists, with *base* and *guard*.
11. *base* and *guard* are written from the guide's working senses and the contracts' use, each with its four cells; the glossary's header names the 15:11 row as their record.
12. The guide's two lines point to the new entries; the crosswalk is unchanged.
13. H14 (a), H18 (a), H19 (a) and C-B1.2 are trace rows marked "no text".
14. C4 reads C8g and C8h from `dev` once merged; if they are not merged when C3 is, it cites the branch commits above, read with `git show`.
15. One trace file for the package, filled by each unit.
16. The design README's prose that calls a carried text proposed (for example the G5b paragraph) is updated to name the Version that carries it.
17. H13 (b), H15 (b) and H16 (b) reach both fillings, as their texts are drafted and as the review round found (`review-round-2027-01-01.md` line 60; `WP28-decisions.md`, 12:27): a write left queued on the base filling meets each of them. Their texts name no filling.

## Open decisions

None. The one disagreement the draft found, the reach of H13, H15 and H16, is settled by the review round's written finding (default 17).

The Agent's defaults list goes to the ACE as one item at the gate.

## Amendments

None.
