# WP39 — Scope of work: the contract text package

| | |
|---|---|
| **Status** | DRAFT for the ACE (Fri 01 Jan 2027, 15:19, by a scope agent for PM15). It is approved only by the recorded act below, and nothing in it is executed before then |
| **Supervisor (accountable)** | mzargham |
| **Approval record** | The ACE's approval under the chief engineer's mandate, quoted with its time in `work-packages/WP39-decisions.md` |
| **Acceptance record** | The ACE's acceptance in `WP39-decisions.md` |
| **Mission** | `MISSION-3.md`, phase 3, R-15, R-18; `MISSION-3-decisions.md`, Fri 01 Jan 2027: 12:13 (the engine is a slot), 15:10 (his read: the low-level items are not his), 15:11 (the ACE's call deciding each of them as a default, on the written recommendation); 15:24 (the ACE: `candidate.md` line 29 corrected, H9 and H10 with no text); Thu 31 Dec 2026, 19:51 (W-1); `WP39-decisions.md`, 15:13 (the package planned). Inputs: `notes/mission-3/design/candidate.md` section 2, the list this package carries |

## Purpose

The design candidate lists the ACE's calls for the chief engineer's sight, and the design is accepted (WP28) on that candidate. Until the accepted text is in the contracts and the glossary, the record contradicts the design it describes: the engine is a slot in his ruling but not in C-P4; W-1 is yielded but in no clause; the simple game, the identity picks and the step bound exist only as proposals. WP39 carries that text into `notes/mission-2/architecture/contracts/` and `docs/vocabulary/glossary.md`, item by item, each traced to its source, with no meaning beyond the recommendation the ACE accepted.

## R-15, the glossary and this package

R-15 sends each change to a slot or hookup contract to the chief engineer, checked by the contracts' `git log` against the decisions files. He has said how that holds for these items: at 15:10 and 15:11 he said they are not his, and the ACE decided each as a revisable default, and he sees them as one list (`candidate.md` section 2). So R-15 is met when each contract commit names the decisions row it carries (his 12:13 ruling for the engine, the ACE's 15:11 call for the rest) and the items are in the list he sees. No further allowance from him is needed where the ACE's calls stand. A text that would go past its recommendation, or re-trade a pick, stops its unit and goes to the ACE, who judges whether it is problem-level and his. The glossary is not the same case: the mission's non-goals and its own header change it only by his ruling, and his words of 15:10 do not reach that (`MISSION-3-decisions.md`, 15:30). The tiers only reorder entries, so they are the ACE's call; the *base* and *guard* entries are drafted here and land only on his ruling, which the ACE puts to him with the mission amendment as one read.

## Goals and non-goals

- **G1. The engine as a slot, with A3.** His 12:13 ruling's text (`proposals/engine-slot.md`) with its three wording defaults; W-1's texts entering with the acceptance (A3), confined to games on the CometBFT filling.
- **G2. The queued move, and the estimate.** H13 (b), H15 (b, settle first), H16 (b, the actor and roles kept with a queued move) and H17 (b, the as-if state), carried because it is on the 15:11 list (`candidate.md` line 45), though the ACE's request did not name it.
- **G3. The simple game and the step bound.** G5b's three clauses (no actuator where nothing outside is written or read); C-B5.38, a deterministic step bound per call with its meter physical.
- **G4. Identity.** C-B4.3 (a subject never reassigned); C-B4.4 with C-B3's actor sentence (claims out of the record); C-B5.21 (a signed request's wire check). Q for the actuation's identity and no verification record need no text.
- **G5. The glossary.** Its tiers (the ACE's call), and entries for *base* and *guard*, drafted here and merged only on his ruling (`MISSION-3-decisions.md`, 15:30).
- **Not:**
  - the mission amendment's text (the ACE drafts it; it stays his);
  - any base code change in `spec/` or `tests/`, the phase 4 inputs (the meter, the node's binary, the block store, several validators, a game moving between fillings), and WP28's closing review and acceptance;
  - re-trading any pick, or adopting an item not in the 15:11 list (the glossary's merges of near-synonyms, the verification record, T4's B text); H9 and H10 carry no text, as the ACE decided (`MISSION-3-decisions.md`, 15:24);
  - H14 (a), H18 (a), H19 (a) and C-B1.2, which change no text: they are recorded as carried with none;
  - the private names in older records; a private source or the confidential KOI-net specification;
  - an outward act.

## Deliverables

| ID | Deliverable | Serves |
|---|---|---|
| D-1 | **The contract text**, in `parts.md`, `adapter.md`, `bindings.md` and `couplings.md`: each clause below with its text, test form, raised Version and Revision line | G1 to G4 |
| D-2 | **The glossary**: the tiers, the two entries, the header naming where the change is recorded, with `tests/scripts/test_glossary_rulings.py`'s data and section reader updated first; the two lines of `docs/guides/simple-game.md` that say the entries are missing, and its links to entries that move | G5 |
| D-3 | **The trace**, `work-packages/WP39-trace.md` *(default 15)*: one row per item, with its clause, the Version that carries it, its source (file and line at a named commit), and every word that differs from the draft, with why | G1 to G5 |
| D-4 | **The records**: the design README's contracts table and its items for his sight; `WP39-decisions.md`, `board.md`, WP39's row in `INDEX.md` | G1 to G5 |

**The items, and where their text is drafted** (paths under `notes/mission-3/` unless named otherwise):

| Item | Clauses | Drafted text |
|---|---|---|
| Engine slot | C-P4 Interface (sequencing item); C-B5.23 and C-B5's Interface (*C-B5 adapters*); C-B5's Refusals (assembly) | `design/proposals/engine-slot.md` lines 11, 15, 21, 25; the wording defaults in `design/review-round-2027-01-01.md` lines 61 to 63. The C-P4 sentence must be redrafted to carry them, so no drafted text exists for its final form (default 4) |
| A3 (W-1, CometBFT filling only) | C-B5.37 (P-1), C-B5.14 (P-2), C-B5.35's first test line (P-4); C-B1.2 none | `research/mitigations/worker.md` lines 185, 186, 189, 191; the reach in `engine-slot.md` lines 49, 57, 65 |
| H13 (b) | C-B5.31 and its test column (P-3, with nothing declared only) | `worker.md` line 187, first half; `design/whole-design-review.md` line 97 |
| H15 (b) | C-P3.5, C-B5.35, C-P4.13 | `research/mitigations/fourth-form.md` lines 104 to 106, with line 108's rig-wide reading (default 18). No test form is drafted (default 8) |
| H16 (b) | C-B5.2; C-B4.4's cross-reference | `research/mitigations/entries.md` line 130. No test form is drafted, and C-B4.4's "keeps no identity" has no drafted sentence (defaults 6, 8) |
| H17 (b) | C-K3.6 | `closure/trades/g3-as-if-update.md` line 81 |
| G5b | C-B1.17 (new), C-B5.16, C-B5.25 (a sentence and one row) | `design/proposals/bare-game-actuator.md` lines 101, 103, 105 to 111 |
| C-B5.38 | C-B5.38 (new), C-B5's Refusals | `research/mitigations/c8g-game-call-bound.md` lines 108 to 114, at `fc81f99e0` on `WP35-C8g` |
| Identity | C-B4.3; C-B4.4 and C-B3's actor row; C-B5.21 | `identity/synthesis.md` lines 74 and 75, 106 and 107, 94 and 95 |
| Glossary | the tiers; *base*; *guard* | None drafted: the candidate at `9ad7eb564^`, lines 105 to 110, names the three tiers; `docs/guides/simple-game.md` lines 144 and 146 give working senses (defaults 10, 11) |

**Where the drafts disagree.** (1) The reach of H13, H15 and H16: their texts carry no filling, and WP28-G7's review found each arises on the base filling too, for a write left queued (`WP28-decisions.md`, 12:27; `review-round-2027-01-01.md` line 60; `engine-slot.md` line 85). `candidate.md` line 29, which summarised them as CometBFT's, was corrected by the ACE (`MISSION-3-decisions.md`, 15:24), so they reach both fillings *(default 17)*. (2) C-B5.35: the engine slot adds a reach sentence after the sentence H15 replaces (default 5).

## Requirements

| ID | Requirement | Checked by |
|---|---|---|
| R-1 | **Every item carried.** Each item of the 15:11 row and the 12:13 ruling's text has a trace row naming its clause and the Version that carries it, or "no text" (default 13), and its source | D-3 cross-checked against the 15:11 and 15:24 rows and `candidate.md` section 2 |
| R-2 | **No meaning beyond the recommendation.** Each clause's text is its drafted text, except the words D-3 lists, each with its default; where no draft exists, the new words say no more than the recommendation and its default | A fresh review comparing each clause with its source |
| R-3 | **IDs, Versions and Revision lines.** Each changed clause keeps its ID; the only new IDs are C-B1.17 and C-B5.38. Each touched contract's minor Version is raised, with a Revision line naming the clauses, the source and the decisions row; the design README's contracts table matches | `uv run --frozen pytest -q tests/scripts/test_trade_studies.py tests/scripts/test_design_record.py`; inspection of each touched contract's Version, Revision line and new IDs against D-3 |
| R-4 | **Test forms.** Each changed or new clause carries its test form, drafted or written under default 8 | Inspection of each clause in D-1 |
| R-5 | **W-1 confined.** P-1, P-2 and P-4 reach the CometBFT filling only, and the base filling keeps today's words for C-B5.37, C-B5.14 and C-B5.35's test line | Inspection; the fresh review |
| R-6 | **The glossary.** Each new or moved entry has its four cells and one gap word; each entry appears once; the records check's data is changed before the glossary and cites the 15:30 row for the tiers and his ruling for the two entries; every link to a moved entry resolves to the section that holds it | `uv run --frozen pytest -q tests/scripts/test_glossary_rulings.py tests/scripts/test_documentation_scope.py`; the vocabulary check; inspection of the guide's glossary links |
| R-7 | **Untouched.** `spec/`, every test but `tests/scripts/test_glossary_rulings.py`, `MISSION-3.md`, the design candidate, the proposals, research, identity and closure pages, `pyproject.toml` and `uv.lock` are unchanged | `git diff --exit-code <merge base> -- spec tests ':(exclude)tests/scripts/test_glossary_rulings.py' MISSION-3.md notes/mission-3/design/candidate.md notes/mission-3/design/proposals notes/mission-3/research notes/mission-3/identity notes/mission-3/closure pyproject.toml uv.lock` is empty |
| R-8 | **R-15 traced.** Each contract commit names its decisions row; each WP39 decisions row saying his sight is indexed in the design README in the same push | `git log -- notes/mission-2/architecture/contracts`; `test_trade_studies.py::test_his_sight_items` |
| R-9 | **Method.** Test first where a test applies; units of about 600 lines or fewer, fix rounds of 60 or fewer, each reviewed fresh; glossary words; no AI attribution; record times from `date`; repository-relative paths | The reviews; `ruff format --check`; the vocabulary check; `test_no_local_paths.py` |

## Definitions

- **Good:** the contracts and the glossary say what the accepted design says, so that WP28's review reads one record, and the chief engineer's list and the text agree line for line.
- **Good enough:**
  - every item of the table is carried, with its source (R-1), and no clause goes past its recommendation (R-2);
  - R-1 to R-9 hold, and a fresh review bounded to them finds no open defect;
  - `scripts/check.sh --full` and CI on `dev` are green.
- **Done:** good enough, **no open item unresolved**, and the ACE's acceptance recorded. G1 merges only after his ruling on the two entries is recorded; until then WP39 is done but for G1, which waits on him, not on work, and the contract units do not wait for it.

## Units (the PM's call), sized first

| Unit | Work | Size |
|---|---|---|
| C1 | the engine slot and A3: C-P4's item, C-B5.23, the Refusals, P-1, P-2 and P-4 on the CometBFT filling; the README table | about 250 lines |
| C2 | the queued move and the estimate: H13, H15 (with default 5), H16's C-B5.2, H17 | about 200 |
| C3 | identity: C-B4.3, C-B4.4 (T1c and H16's cross-reference), C-B3's actor row, C-B5.21 | about 150 |
| C4 | the simple game and the step bound: C-B1.17, C-B5.16, C-B5.25, C-B5.38 and its Refusals | about 250 |
| G1 | the glossary: the records check's data first, then the tiers, *base*, *guard*, the header and the guide's two lines | about 350 |
| R | the trace completed, the his-sight rows, the README's prose that still calls these texts proposed | about 120 |

C1 starts on approval. C1 to C4 run in that order, since each edits `adapter.md` and raises Versions in turn; each updates the design README's contracts table for the Versions and IDs it changes. C4 reads C8g from `dev` once WP35's gate merges it, or at the branch commit above if it is not merged when C3 is (default 14). G1 is built and reviewed beside them, and is merged only after his ruling on *base* and *guard* is recorded (15:30); it writes other files, with its trace rows in their own section of the trace file. R follows the last. Each unit is reviewed fresh and merged through a gate; the contract units merge before WP28's acceptance, and G1 when he has ruled.

**Blast radius.** Writes: the four contract files; `docs/vocabulary/glossary.md`; `docs/guides/simple-game.md` (the two lines, and its links to entries that move); `tests/scripts/test_glossary_rulings.py` (its data, and its section reader for the new first section); `notes/mission-3/design/README.md`; `work-packages/WP39-*.md`, `board.md`, `briefs/`, `INDEX.md` (WP39's row). Not: anything R-7 names.

## Agent's defaults (approved or changed as one decision; each is a revisable default)

1. The fillings are called *the base filling* and *the CometBFT filling*; *null* stays a single rule's null (the review round's carried item).
2. The rig's binding names the filling and nothing is inferred from the rules; a declared rule that only the CometBFT filling can honour is refused at assembly on the base filling, as a conformance finding naming the rule. No draft lists which rules those are, so the clause gives the refusal's form only, and the list is phase 4's build.
3. The engine is "chosen in the rig's binding, with the custodian and the designer", not called a slot of the game; the glossary's *slot* is unchanged.
4. C-P4's sequencing sentence is redrafted from `engine-slot.md` section 1 under defaults 1 to 3; its test form is section 1's, with the filling named in the binding.
5. C-B5.35 takes H15's replacing sentence. The engine slot's section 3.3 reach sentence is not added: its first part holds on the base filling without saying, its second is carried by marking P-4's test line for the CometBFT filling, and its third is settled by default 17.
6. H16 gives C-B4.4 a cross-reference only ("except the record of a queued move, C-B5.2"), written with T1c's C-B4.4 change in C3.
7. One minor Version per contract per unit, each with a Revision line citing his 12:13 ruling or the ACE's 15:11 call, the source page and "for his sight".
8. Where no test form is drafted (H15, H16) it is written from the proof the recommendation rests on (`fourth-form.md` section 5; `entries.md` section 5); an Interface change's test form goes in the clause it cites (C-P4.7, C-B5.25).
9. C8h's optional sentence for C-B2.6 is not carried: it is outside the 15:11 list and changes no meaning.
10. The tiers: a first section, *Start here*, holds the words a designer meets first, moved rather than copied; sections 1 to 7 keep the contract vocabulary and their numbers; sections 8 and 9 are the rest. Tier one is the words `docs/guides/simple-game.md` lists, with *base* and *guard*.
11. *base* and *guard* are written from the guide's working senses and the contracts' use, each with its four cells. The glossary's header records the tiers as the ACE's call (`MISSION-3-decisions.md`, 15:11 and 15:30) and the two entries as his ruling, with its date, once he gives it.
12. The guide's two lines point to the new entries, and its links to moved entries point to *Start here*; its words and `docs/vocabulary/crosswalk/` are unchanged.
13. H9, H10, H14 (a), H18 (a), H19 (a), C-B1.2, Q for the actuation's identity and no verification record are trace rows marked "no text", each with its source (H14's is `candidate.md` section 3, a reading that stands).
14. C4 reads C8g from `dev` once merged; if it is not merged when C3 is, it cites the branch commit above, read with `git show`.
15. One trace file for the package, filled by each unit.
16. The design README's prose that calls a carried text proposed (for example the G5b paragraph) is updated to name the Version that carries it.
17. H13 (b), H15 (b) and H16 (b) reach both fillings, as their texts are drafted, as the review round found (`review-round-2027-01-01.md` line 60; `WP28-decisions.md`, 12:27; `engine-slot.md` line 85) and as the ACE confirmed in correcting `candidate.md` line 29 (`MISSION-3-decisions.md`, 15:24): a write left queued on the base filling meets each of them. Their texts name no filling.
18. H15's texts carry `fourth-form.md` line 108's reading: where a potential reads several cases, the wait is on every earlier queued move of the rig, not of the case.

## Open decisions

None. The one disagreement the draft found, the reach of H13, H15 and H16, the ACE settled at 15:24 (default 17).

The Agent's defaults list goes to the ACE as one item at the gate.

## Amendments

These record calls made during execution, each at its row; they are put to the ACE with the acceptance.

1. **The engine keyed on what a filling does** (the ACE, on his direction; `MISSION-3-decisions.md`, 16:07 and 16:08; `WP39-decisions.md`, 16:08 and 16:17). The clauses that differ by filling key on its kind, a filling that settles a write in its call or by a later receipt, and name the base and CometBFT fillings once as the two known and tested; defaults 1 and 2 are revised to match, and R-5 reads "a filling that settles a write by a later receipt" for "the CometBFT filling".
2. **G2, the glossary's identity wording** (the ACE's order, `WP39-decisions.md`, 18:17 and 18:20, on his ruling of 18:14, `MISSION-3-decisions.md`). *role*, *identity*, *slot* and *integration* are aligned to R-10 and C-P5.2; the blast radius gains `docs/vocabulary/crosswalk/` (for this wording, in place of default 12's "unchanged") and `notes/mission-3/documentation-scope.md` (the how-to's title).
3. **R2, the requirements trace refreshed** (the ACE, `WP39-decisions.md`, 18:25). `notes/mission-3/design/requirements-trace.md` is refreshed to the amended `MISSION-3.md` and joins the blast radius.
