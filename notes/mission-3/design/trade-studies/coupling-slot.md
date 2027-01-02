# Trade study S7: the coupling slot (a three-valued oracle in a slot)

| | |
|---|---|
| **Status** | WP28 study S7, a record of deliverable D-1 (`work-packages/WP28-scope-of-work.md`; R-1 to R-6, R-10). A recommendation for the ACE's call, logged in `work-packages/WP28-decisions.md`. |
| **Level** | Logical, with the physical options named because they are what is compared. |
| **Read at** | `7990fe7b` on `dev`, 30 Dec 2026, as first scored (the record, at the end of this file). Re-cut at `df47fcbdb` on `dev`, 1 Jan 2027, against C-K7 (Version 0.4), which answers this study's finding; contracts cited at the Version each has at the head (closing note below). |

## Question

What is the coupling slot's evaluator built on: own code, a parser or an expression language beside it? And does the slot need a contract of its own?

- **Serves.** The glossary's *coupling* (an optional rule linking slots, answering a boolean question over boolean facts that are true, false or cannot be determined, with declared schemas, an unknown fact never silently false) and *oracle* (a question in and an answer out, each read through a declared schema); the mission's R-7, G7, G10, R-12 and R-18; design record items Q8 (why a coupling cannot be determined) and F1 (a guard may be undetermined).
- **A contract now exists: C-K7 (Version 0.4) in `notes/mission-2/architecture/contracts/couplings.md`, which answers this study's finding (his ruling of 31 Dec 2026, 08:17, 6.7 (b)).** At `7990fe7b`, where the study was first scored, the specification had no contract for this slot; Mission 2's C-K1 to C-K6 are six named joins, each between two parts, and none declares schemas for its inputs and output (`notes/mission-3/research/slots.md`, "couplings", Contract). What exists is the three values for conditions: `spec/logical/declarations.py::Condition` (a function returning true, false, or `spec/logical/declarations.py::Undetermined` or none for cannot be determined) and `spec/logical/components.py::state_check` (a guard that cannot be determined refuses a MUST and warns on a SHOULD). The six joins are `spec/functional/byoo.py::COUPLINGS`, switched off through `spec/logical/declarations.py::GameDeclaration`.
- **Cited, not studied here.** C-K1 (Version 0.2), C-K2 (Version 0.6), C-K3 (Version 0.3), C-K4 (Version 0.5), C-K5 (Version 0.3) and C-K6 (Version 0.3) are each served by the studies of the two parts it joins: C-K1 by S4 (roles) and S2 (rules); C-K2 by S2 and S1 (world model); C-K3 by S1 and S3 (metrics); C-K4 by S2 and S3; C-K5 by S2 and S5 (ledger); C-K6 by S1 and S5. This study adds no row for them. It asks only what a slot for an optional coupling would need beyond them.
- **Hard to undo.** The declared facts, schemas and three values that every coupling a game writes is built against (C-K7.1 to C-K7.4). As first scored the study also weighed the composition of an undetermined fact through each connective in the base; C-K7 leaves that to the coupling (the base composes nothing), so it is no longer the base's to undo.
- **Not decided here.** A text form of a coupling in the base, and the comparison of two couplings' results (C-K7 leaves both out, request 6, 6.7 (c) not ruled in; they are his, as a new decision); the oracle's question-and-answer form (S10, C-B2 (Version 0.7)); a physical choice for this slot (the scope assigns none to S7, and C-K7 names none).

## Sources

Research record: `notes/mission-3/research/slots.md`, "couplings" (the seven tests, the candidates, "Takes", "Departs", "Placement", "Inventory"); `notes/mission-3/research/hookups.md`, "oracle"; `notes/mission-3/coupling-oracle-patterns.md` (abstracted; synthetic). Glossary: `docs/vocabulary/glossary.md`, *coupling* and *oracle*. Contracts as merged on `dev` at `7990fe7b`: C-K1 to C-K6 (`notes/mission-2/architecture/contracts/couplings.md`), C-B2 (Version 0.7) (C-B2.5, C-B2.7, C-B2.8), C-P2 (Version 0.8) (C-P2.5), C-B5 (Version 0.18) (C-B5.9, C-B5.24), and C-K7 (Version 0.4) (C-K7.1 to C-K7.8), all at the head. Design record: `notes/mission-3/design/README.md`, Q8 and F1.

Mission 2's `oracles.md` is the nearest earlier study; it weighs a batch oracle's interface, not a rule language, so no score is carried from it.

Public pages read for licence, last release and date (all read 30 Dec 2026):

| Tool | Page | Licence | Last release |
|---|---|---|---|
| Strong Kleene logic (reference semantics, not a tool) | https://plato.stanford.edu/entries/logic-manyvalued/ | page carries copyright lines, no licence | first published 2026-01-17, revised 2026-09-29 |
| Python `ast` | https://docs.python.org/3/library/ast.html | PSF-2.0 (examples 0BSD), per the page footer | standard library; ships with the interpreter |
| Lark | https://pypi.org/pypi/lark/json ; https://github.com/lark-parser/lark | MIT (PyPI, repository) | 1.3.1, 2025-10-27; latest commit 2026-12-17 |
| cel-python (CEL) | https://pypi.org/pypi/cel-python/json ; https://github.com/cloud-custodian/cel-python ; https://github.com/google/cel-spec/blob/master/doc/langdef.md | Apache-2.0 (repository's licence file; PyPI field empty) | 0.5.0, 2026-01-31; latest commit 2026-12-30 (GitHub commits API, read 2026-12-30) |
| JsonLogic, Python `json-logic` | https://pypi.org/pypi/json-logic/json ; https://jsonlogic.com/operations.html | MIT (PyPI) | 0.6.3, 2015-12-04; pre-release 0.7.0a0, 2017-03-31 |

The other candidates of the research entry (SQL logic, pandas' nullable boolean, FEEL in feel-scala, JMESPath, simpleeval, scikit-learn's estimator API) are not alternatives: SQL, pandas and FEEL give the composition that strong Kleene states and are read as evidence for it (the research entry's "Takes"); JMESPath counts null as false (test 1 fails by construction); simpleeval evaluates through `ast` and adds nothing over C below; scikit-learn's `fit` and `predict` shape is the pattern for test 5 and adds no dependency.

**Re-read after WP27's acceptance (`47c866fd7`).** Commit read: `7990fe7b` (the "Read at" row; the study has no "Commit read" row). `git diff 7990fe7b 47c866fd7 --stat` over the cited files: `couplings.md` (C-K1 to C-K6) and `spec/logical/declarations.py` unchanged; `parts.md` 10 lines, all in C-P1 (C-P2 untouched); `bindings.md` 16, all in C-B1 and one line past C-B4 (C-B2 untouched); `adapter.md` 14 (C-B5.15's wording and the Interface's action sentence, the Version, Rests on, Refusals; C-B5.9 and C-B5.24 untouched); `spec/functional/byoo.py` 68 (the receipt input and the removed persistence block; `COUPLINGS` unchanged); `spec/logical/components.py` 75. Moves nothing: *status* for *outcome* (U10) touches no clause or symbol cited here; the receipts (U5b), the persistence component removed (U7), the routing check (U6, which reads C-B2.8 as a fence on values, not on influence, so the slot's answer stays outside the game's machinery as the glossary's *oracle* has it), the envelope's `schema` and fixed `time` (U2b, U2c) and the call's line (U8, U8b) concern parts this study does not score. One change bears: WP27-U5d and U5f changed `state_check`, so that a guard or forecast that raises, or answers other than true, false or undetermined, reads as cannot be determined with the failure named, and the other guards still run (C-K2.3). That is part of the wrapper option A names, and T2's clause "a failure in one coupling does not stop the others" now holds in A's starting code. A's T2 cell (2) rests on `Condition.reads` being a bare set of names with no declared schema, which is untouched, so no cell is rescored. As a sensitivity only (T2 for A from 2 to 3, seed 4, script in scratch): A 3.40 against B 4.25, C 4.20, D 4.05, E 2.75, F 2.05; random weights B 72.3%, C 17.9%, A 9.9%; cell shifts C 46.3%, B 39.2%, D 14.4%, A 0.1%. B still leads, so the recommendation stands whichever way the ACE reads that clause into the cell. The finding (the slot has no contract) is still open: no contract text for it was added. Versions: C-B5 was read at 0.7 and is now 0.8 (the wording change above), not rewritten; C-K1 to C-K6, C-B2 and C-P2 are unchanged at the Versions cited.

**Re-read against the contracts at the head, and re-cut (`df47fcbdb`, 1 Jan 2027; R-2, R-7; WP28-review G-1; the ACE's call, option (a), `work-packages/WP28-decisions.md`, 1 Jan 2027, 00:23).** The earlier note read the contracts at `47c866fd7`; WP30 and WP31 then changed and added clauses this study cites (`git diff 47c866fd7 df47fcbdb -- notes/mission-2/architecture/contracts/`). Clause by clause:
- **C-K7 (Version 0.4), new: the answer to this study's finding.** The slot's contract is C-K7, ruled 31 Dec 2026, 08:17 (6.7 (b)), and named in its Rests on as answered by this study. C-K7.1 (facts declared by name, one declared condition, refused at assembly), C-K7.2 (one answer: three values or a typed failure), C-K7.3 (an unknown fact never false; a cannot-be-determined answer never read as true or false), C-K7.4 (a declared schema for each fact and the answer), C-K7.5 (failures typed as C-B2.5 types an oracle's), C-K7.6 (one failure stops no other), C-K7.7 (no actuator handle) and C-K7.8 (the six joins are not couplings of this slot). Its Interface says the base composes nothing, the answer being the coupling's, and lists a coupling written as text and the comparison of two couplings' results as not here (6.7 (c), not ruled in).
- **Criteria T3 and T5 lose their ground; dropped, not rescored.** T3 (text parsed and walked by the base) and T5 (equivalence over a few facts, a glass-box rendering) scored a text form and a comparison that C-K7 leaves out, so no invariant stands behind either. They are dropped under R-2 and their weight is spread over T1, T2, T4, T6 and T7 in proportion (each by 100/75: 80/3, 20, 80/3, 40/3, 40/3). No option is dropped. The old tables are kept in the record at the end of the file.
- **T1 and T2, re-cut to C-K7 and rescored for A.** T1 no longer asks for a defined composition of each connective, which is the coupling's; it asks for C-K7.2 and C-K7.3. A was 3 on each function composing unknowns as it likes; it is 4 (the guarantee holds in `Undetermined.__bool__`; the call that gives an unknown fact is to write). T2 is C-K7.4 to C-K7.6; A was 2 on `Condition.reads` being bare names, and is 4 on the wrapper the contract describes, as B to E are, since each is a wrapper with schemas. The cells of B to F for T1, T2, T4, T6 and T7 are as first scored.
- **C-B2.5 (C-B2 0.2 to 0.7), C-K2.3 (0.4 to 0.6), C-P2.5 (0.5 to 0.8): changed; no further cell.** C-B2.5 types a coupling's failures as the oracle's and C-K2.3 has such a failure read as its own type, never cannot be determined (C-K7.5); this is the typing already in A's starting code (WP27-U5d and U5f). C-P2.5's additions (several guards, the multi-kind condition) leave the three-valued answer as read. C-B5.9, C-B5.24 and C-K1 to C-K6 bear nothing new on a cell.
- **Symbols.** `spec/logical/declarations.py::Condition`, `spec/logical/declarations.py::Undetermined` and `spec/logical/components.py::state_check` are as read, apart from the failure handling above.

**Rescored and re-cut.** Totals, from 3.25, 4.25, 4.20, 4.05, 2.75 and 2.05 to A 4.53, B 4.00, C 4.27, D 3.73, E 2.67, F 1.73. Sweeps, rerun at seed 4: only T1 flips the leader, above 42.11, to C; at T4 weight 0 A and C tie. Random weights (20,000 draws): A 87.2%, C 12.8% (from B 73.0%, C 19.8%, A 7.2%). Cell shifts (20,000 draws): A 57.3%, C 30.9%, B 9.7%, D 2.1% (from C 46.3%, B 39.2%, D 14.5%). **The recommendation changes from a text evaluator in the base (B or C) to A, callables over declared facts with declared schemas**, the shape C-K7 has; it is the ACE's call (option (a)), made on the report of this unit, and is not a contract change: the study catches up with a contract he ruled. A text form in the base reopens as a new decision. Versions cited are updated to C-K1 0.2, C-K2 0.6, C-K3 0.3, C-K4 0.5, C-K5 0.3, C-K6 0.3, C-K7 0.4, C-B2 0.7, C-P2 0.8 and C-B5 0.18.

**Re-read against the contracts as of `f9534773b` (WP28-G1).** `git diff df47fcbdb f9534773b -- notes/mission-2/architecture/contracts/` over the clauses this study cites. Versions now: C-K7 (Version 0.6), C-K2 (Version 0.7), C-P2 (Version 0.11), C-B2 (Version 0.9), C-B5 (Version 0.25). Clause by clause:
- **C-K7.4, changed in meaning; no cell.** At the state check, a fact whose value its schema does not pass, or whose schema cannot test it, is given to the coupling as cannot be determined with a reason naming the fact and the schema, never the value, as an unknown fact is (C-K7.3; the ACE's call, WP40-decisions, 23:20). Its revision line names this study's run-time wrapper as what it follows. T2's cell for A (4) already counts that wrapper as code to write; the clause says what the wrapper does with a failing fact and asks no new capability. B to D's cells (4) score the check of names against the declared schema at assembly, which is unchanged.
- **C-K7's Interface, changed in meaning; no cell.** A listing's row calls no coupling and reads the answer last kept for the case (C-B5.4). T6 scores one call behind a declaration, which stands.
- **Unchanged.** C-K7.1 to C-K7.3, C-K7.5 to C-K7.8, C-P2.5, C-K2.8 and C-B2.5.
- **In the notes: C-K2.3, C-B2.7 and C-B5.9.** A condition may read the actor's issuer and subject, C-B2.7's test form is reworded, and the state check's prior holds the update's reads. None reaches a criterion.

**Rescored.** No cell. The totals (A 4.53, C 4.27, B 4.00, D 3.73, E 2.67, F 1.73), T1's flip (above 42.11, C leads) and both draw sets stand as printed. **The pick holds:** A, which rests on conformance to C-K7, and C-K7.4 now writes A's wrapper into the clause.

## Alternatives

Each alternative is read against the seven tests of the research entry: 1 three values and no silent false; 2 declared schemas; 3 facts across slots and players; 4 parsed, never evaluated; 5 one interface for written and learned; 6 equivalence for revisions; 7 a typed refusal, and one failing coupling does not stop the others. Test 3 is a property of what the slot is given, not of the tool, so it is not scored.

| ID | Option | Concretely | Research candidate |
|---|---|---|---|
| A | **Own: callables over declared facts** | A coupling stays a function, as `Condition.fn` is: it returns true, false or undetermined; the base adds declared fact names with schemas and runs each coupling through one wrapper that refuses a fact outside its schema. No text form. | own code (the specification's nearest start) |
| B | **Own: a small text form, own grammar, own walk** | A rule written as text is parsed by a small recursive-descent parser the base owns into a tree over the declared fact names, walked by the base's three-valued connectives; bounds on size and depth. | own code; the patterns note |
| C | **Own walk over the standard library's `ast`** | The text is read by `ast.parse` as a tree only, never compiled; the base's walk allows a short list of node kinds (boolean operators, `not`, names, constants, comparisons) and refuses the rest. | Python `ast` (the research entry's parse-never-evaluate techniques) |
| D | **Lark grammar, own walk** | A grammar the base owns, parsed by Lark (a dependency in the core); the walk is the base's own. | Lark |
| E | **CEL through cel-python** | The rule is a CEL expression evaluated by the library over an activation of the facts; an optional type check over declared variables. | CEL |
| F | **JsonLogic through `json-logic`** | The rule is one JSON object evaluated by the library. | JsonLogic |

Common to all: what answers behind a coupling stays outside the game's machinery (glossary *oracle*); the slot holds only the contract.

## Criteria and weights

Weights per hundred, summing to 100, as re-cut at `df47fcbdb`: T3 (text parsed into a tree and walked by the base, 15) and T5 (equivalence and a glass-box rendering, 10) are dropped under R-2, because since C-K7 (Version 0.4) no invariant or goal stands behind either (the base composes nothing, the answer is the coupling's; a coupling written as text and the comparison of two couplings' results are not here, request 6, 6.7 (c) not ruled in). Their 25 is spread over the remaining five in proportion, each weight multiplied by 100/75, and written exactly: 80/3 is 26.67 and 40/3 is 13.33. No option is dropped, and T1 and T2 are re-cut to C-K7's clauses. The criteria and weights as first scored are kept, with the record, at the end of this file.

| ID | Criterion | Traces to | Weight |
|---|---|---|---|
| T1 | Three values, and no unknown taken for false: an unknown fact is given as cannot be determined and a cannot-be-determined answer is never read as true or false; how a coupling composes its own facts is the coupling's, not the base's | glossary *coupling*; mission R-7; C-K7.2, C-K7.3; C-P2.5, C-K2.8 | 80/3 |
| T2 | Declared schemas on each fact and the answer, a declaration missing one refused at assembly; an answer outside its schema typed as a malformed answer naming the coupling, never the value; a failure in one coupling does not stop the others | glossary *oracle*; mission R-7; C-K7.4 to C-K7.6; C-B2.5 | 20 |
| T4 | Thin core: no new dependency, least own code | mission G7, G8, R-12; G10 | 80/3 |
| T6 | One call for a written rule and a learned estimator: what answers behind a declaration is free and hidden | C-K7 (Interface); C-B2.5; patterns note 4 | 40/3 |
| T7 | Upkeep and licence risk (mission R-18): what must be maintained and by whom | mission R-18, G10 | 40/3 |

## Scores

Scale 1 (poor) to 5 (good). Totals are weighted means (maximum 5). Cells are as first scored except T1 and T2 of A, rescored on C-K7 (the cell text says why); the scores as first scored are in the record at the end of this file.

| | A callables | B own text | C `ast` + own walk | D Lark + own walk | E CEL | F JsonLogic |
|---|---|---|---|---|---|---|
| T1 | 4: the base gives an unknown fact as cannot be determined and never reads a cannot-be-determined answer as true or false (C-K7.3); `Undetermined.__bool__` raises, so the second half holds in `spec/logical/declarations.py::Undetermined`, and the call that gives the unknown fact is to write, so not 5; first scored 3, on each function composing unknowns as it likes, which C-K7 now leaves to the coupling | 5: strong Kleene written once in the base's walk; SQL, pandas and FEEL give the same tables (slots.md "What each page gave"; PostgreSQL page) | 5: same walk | 5: same walk | 3: connectives absorb an error and are commutative (an error or true is true), but the language definition does not define unknown (cel-spec langdef, slots.md) | 1: `and` and `or` return an argument by truthiness, so a missing fact is false (jsonlogic.com/operations.html; slots.md "Departs") |
| T2 | 4: each fact and the answer carry a declared schema, a declaration missing one refused at assembly (C-K7.4); an answer outside it is a typed malformed answer naming the coupling (C-K7.5); one failure does not stop the others (C-K7.6), which `state_check` already does after WP27-U5d and U5f; the wrapper that holds the schemas beside `Condition.reads` is to write, so not 5; first scored 2, on `reads` being bare names. The move from 2 to 4 rests on C-K7.4 to C-K7.6 asking what A's definition already holds (declared schemas and one wrapper), scored as a design as B to D's walks are, and not on a changed clause alone | 4: the walk checks each name against the declared schema and the base writes the refusal; C-K2 (K-S2) already refuses a name a part does not declare | 4: same walk | 4: same walk | 4: declared variable types and a checker, optional and not affecting the result (cel-spec langdef, slots.md) | 2: no declarations; what `var` gives for a missing key is not stated on the pages read (jsonlogic.com/operations.html) |
| T4 | 5: no parser, no dependency; `pyproject.toml` has none | 3: a grammar and parser to write and test; for scale, the first mission's deleted `coupling/` was 741 lines (code inventory, "Inventory") | 4: no dependency and no parser; the allow-list walk is the base's code | 2: a parser library in the core (`dependencies = []` today, `pyproject.toml`) | 1: cel-python needs lark, google-re2, jmespath, pendulum and pyyaml (PyPI `requires_dist`, read 2026-12-30) | 2: one small package, but a dependency in the core, and its semantics fail T1 |
| T6 | 5: an estimator wrapped as a callable gives one call (scikit-learn page, slots.md "Takes"; C-B2.5 types the answers) | 4: a tree's call and an estimator's `predict` meet behind a base wrapper (patterns note 4) | 4: same | 4: same | 3: a learned estimator sits outside the activation and needs its own wrapper (cel-python README) | 3: same as E (a rule is data to the library) |
| T7 | 5: no upstream; byoo owns it | 4: a parser to keep, with no upstream to follow | 4: `ast` is in the standard library (PSF-2.0, docs.python.org); node kinds change across Python releases, and the allow-list is the base's | 4: MIT, 1.3.1 on 2025-10-27, repository active to 2026-12-17 (PyPI; GitHub) | 3: Apache-2.0, 0.5.0 on 2026-01-31, an implementation of a specification that moves (v0.27.0 on 2026-12-11; slots.md) | 1: last release 2015-12-04, a pre-release in 2017 (PyPI) |
| **Total** | **4.53** | **4.00** | **4.27** | **3.73** | **2.67** | **1.73** |

## Robustness

A leads C by 0.27 (4.53 against 4.27), B by 0.53, D by 0.80, E by 1.87 and F by 2.80.

**Method (rerunnable).** A script run in scratch, not kept. Single-weight sweep: for each criterion in turn its weight runs from 0 to 100 and the other four keep their base proportions and are rescaled to sum to 100 minus that weight; totals are recomputed from the Scores table at every point, and the flip point is the weight at which another option first leads. A tie at a weight is not a lead. Scores are not changed. Both draw sets use the standard library's `random.Random(4)`, a fresh generator for each set, seed 4. Random weights: for each of 20,000 draws, `r.expovariate(1.0)` for each criterion in table order, normalised. Cell shifts: for each of 20,000 draws, for each option in table order, for each criterion in table order, `r.choice((-1, 0, 1))`, added and clipped to 1 to 5, at the base weights. In both, totals are rounded to 9 decimals and a tie among leaders shares the draw equally. Shares are to one decimal place, rounded half up from the exact counts.

| Criterion (base) | Flip point of the leader (A) |
|---|---|
| T1 (26.67) | above 42.11, C leads (at 100, B, C and D tie at 5) |
| T2 (20) | none in 0 to 100 (at 100, A, B, C, D and E tie at 4) |
| T4 (26.67) | none in 0 to 100 (at 0, A, B, C and D tie at 4.36) |
| T6 (13.33) | none in 0 to 100 |
| T7 (13.33) | none in 0 to 100 |

- **Random weights** (20,000 draws, seed 4): A 87.2%, C 12.8%; B, D, E and F 0.0%. **Each score shifted by -1, 0 or +1** (20,000 draws, seed 4; counts 11,458.75, 1,949.58, 6,173.42, 418.25, 0, 0 for A to F, ties sharing a draw): A 57.3%, C 30.9%, B 9.7%, D 2.1%; E and F 0.0%.
- **One point does not move the lead to another option, but it can tie it.** A's T1 or T4 lowered by one point ties A with C at 4.27, and C's T4 raised by one ties them at 4.53; no single change of one point puts C or any other option first.
- **The lead is C's to take on T1 and T4.** C leads if T1 weighs more than 42.11 (base 26.67), where all of B, C and D score 5 to A's 4. A's lead over C rests on T4 (no parser, no dependency, A 5 to C 4) and on T6 (A 5 to C 4).
- **What the re-cut did to the lead.** As first scored, B led at 4.25 and A was third at 3.25. With the drop alone, at the first-scored cells (A's T1 at 3 and T2 at 2), C leads at 4.27 and A totals 3.87 (random weights C 60.1%, A 39.9%; cell shifts C 61.4%, B 24.2%, A 7.6%, D 6.9%); T1 rescored alone gives A 4.13, T2 alone 4.27, a tie with C. A leads only with both rescores. The lead passes to A through the drop of T3 and T5 (25 of 100, on which A scored 1 and 2 and B and C 5 and 4 or 5) and through A's T1 and T2 rescored on C-K7; with T3 and T5 kept at their weights and only A's cells rescored, B would still lead (B 4.25, C 4.20, A 3.75). The drop is the decision (the ACE, option (a), 1 Jan 2027, 00:23), so the result is stated as it is.
- **Cost of a text form.** B to D score T4 as a grammar or parser to write or a parser library to take, which is what each option is. An evaluator with no text form is A with a walk that C-K7 does not ask for, not a further option, so B to D's T4 cells are not raised.

## Recommendation

**Own code in the core, option A.** The recommendation rests on conformance to the ruled contract, not on a rescored lead: C-K7 (Version 0.4) places a coupling written as text "not here" and leaves composition to the coupling (C-K7.3, the Interface), so B to F, each a text form and B to D composing in the base's walk, do not conform, and A is the one option C-K7 admits. B to F stay scored for the record and for what would reopen them, a text form being a new decision. **Own code in the core, option A: a coupling is a callable over declared facts with declared schemas, run through one wrapper of the base; no evaluator and no text form in the base.** That is the shape C-K7 (Version 0.4) gives the slot, and it answers this study's finding that the slot had no contract: a coupling reads only the facts it declares and answers one declared condition (C-K7.1); it gives true, false or cannot be determined, or a typed failure (C-K7.2); an unknown fact is given as cannot be determined, never false, and the base never reads a cannot-be-determined answer as true or false (C-K7.3); each fact and the answer carry a declared schema, refused at assembly if one is missing (C-K7.4); an answer outside its schema is a malformed answer and a raised fault a code failure, and a time-out gives cannot be determined (C-K7.5, C-B2.5); one failure stops no other coupling (C-K7.6); and a coupling has no handle to an actuator (C-K7.7). The base composes nothing: what answers behind a declaration (code, a solver, an AI model, a service) is free and hidden. A is the option that names only this wrapper over `spec/logical/declarations.py::Condition` and `spec/logical/declarations.py::Undetermined`, which exist, and over the guard's three readings (`spec/logical/components.py::state_check`). Place: the core, the base's own seam; the base names no tool (G7), and no dependency is added. A parser library (D), an expression language (E) and a rules-by-truthiness library (F) would put a dependency in the core for an evaluator the contract does not ask for. For the ACE's call; his call, at the start of this re-cut, is recorded in `work-packages/WP28-decisions.md`.

**Closest outside tool: the `ast` walk (C), 4.27.** It trails A by 0.27 and would lead if T1 weighed more than 42.11 (base 26.67) or under a pair of one-point changes in its favour (for example C's T4 from 4 to 5 and A's T1 from 4 to 3). It is an evaluator and a text form in the base, which C-K7 leaves out. A coupling component that a game brings may use any tool behind the slot's contract (the research entry's Placement: component dependencies), including CEL, Lark or JsonLogic; that is the game's, not the base's.

**Physical choices.** The scope assigns S7 none and C-K7 names none. Left: nothing. The grammar of a text form, and the choice of B or C to build its tree, come back only if a text form enters the base (below).

**Finding for him (R-10), answered by C-K7.** The finding, that the slot had no contract, is answered by C-K7 (Version 0.4), ruled 31 Dec 2026, 08:17 (6.7 (b)): its interface and eight invariants cover what the finding listed, apart from three items the contract leaves out on purpose. What remains for him: (1) whether a text form of a coupling enters the base (C-K7 says not here); (2) whether two couplings' results are compared, to show what a revision changes (not ruled in); (3) the strong or weak composition of unknown facts is no longer a base question, since the base composes nothing, and stays the coupling's own. No contract is edited here.

## Losing options and what would reopen them

- **B (own text form, own grammar, own walk) and C (`ast` with an own walk).** Reopen as a **new decision** if he rules a text form of a coupling, or the comparison of two couplings' results, into the base (C-K7's "not here", request 6, 6.7 (c)). T3 and T5 then come back with their first weights and the lead returns to B (4.25) over C (4.20) and A (3.75), as the record at the end of this file has it, the choice between B and C left to the code phase.
- **A (callables over declared facts), if it is reversed:** nothing in the contract reverses it; a coupling's own evaluator, a solver or a model, sits behind the wrapper as the game's component.
- **D (Lark).** Reopen with a text form in the base, if the grammar outgrows a few productions so that own parser code exceeds what a core of this size should hold (T4 at 2 is the cell to move). As a component's dependency behind a coupling it needs no decision of the base's.
- **E (CEL).** Reopen if games arrive with CEL expressions as the designers' existing assets, in which case it is a component's dependency behind the slot, never the base's; also if CEL's specification defines unknown as a value (its pages give none now).
- **F (JsonLogic).** Reopen only if its truthiness rule changes to keep a missing fact apart from false, which its pages do not suggest; its last release is 2015.

### The study as first scored (the record)

Kept unedited as the record of the scoring at `7990fe7b` (30 Dec 2026), before the re-cut above. The checks read the criteria, scores and robustness above, not this record.

#### Criteria and weights, as first scored

Weights per hundred, summing to 100.

| ID | Criterion | Traces to | Weight |
|---|---|---|---|
| T1 | Three values, a defined composition for each connective, no unknown taken for false | glossary *coupling*; mission R-7; test 1; C-P2.5, C-K2.8 | 20 |
| T2 | Declared schemas; a fact outside them refused naming the difference, never the value; a failure in one coupling does not stop the others | glossary *oracle*; mission R-7; tests 2, 7; C-K (K-S2) | 15 |
| T3 | Text parsed into a tree and walked by the base, never evaluated in a host language | test 4; mission G7; the inventory's note on bounded text | 15 |
| T4 | Thin core: no new dependency, least own code | mission G7, G8, R-12; G10 | 20 |
| T5 | Equivalence for a revision over a few facts, and a glass-box rendering | test 6; patterns note 5, 6 | 10 |
| T6 | One call for a written rule and a learned estimator | test 5; C-B2.5; patterns note 4 | 10 |
| T7 | Upkeep and licence risk (mission R-18): what must be maintained and by whom | mission R-18, G10 | 10 |

#### Scores, as first scored

Scale 1 (poor) to 5 (good). Totals are weighted means (maximum 5).

| | A callables | B own text | C `ast` + own walk | D Lark + own walk | E CEL | F JsonLogic |
|---|---|---|---|---|---|---|
| T1 | 3: `Undetermined.__bool__` raises, so it cannot be read as a truth value (`spec/logical/declarations.py::Undetermined`), but each function composes unknowns as it likes (`Condition.fn`; slots.md "Departs") | 5: strong Kleene written once in the base's walk; SQL, pandas and FEEL give the same tables (slots.md "What each page gave"; PostgreSQL page) | 5: same walk | 5: same walk | 3: connectives absorb an error and are commutative (an error or true is true), but the language definition does not define unknown (cel-spec langdef, slots.md) | 1: `and` and `or` return an argument by truthiness, so a missing fact is false (jsonlogic.com/operations.html; slots.md "Departs") |
| T2 | 2: `Condition.reads` is a set of names with no meaning or type (`spec/logical/declarations.py::Condition`); the code inventory row R-7 names the gap | 4: the walk checks each name against the declared schema and the base writes the refusal; C-K2 (K-S2) already refuses a name a part does not declare | 4: same walk | 4: same walk | 4: declared variable types and a checker, optional and not affecting the result (cel-spec langdef, slots.md) | 2: no declarations; what `var` gives for a missing key is not stated on the pages read (jsonlogic.com/operations.html) |
| T3 | 1: no text form, so the facts are read inside host functions (`Condition.fn`) | 5: own tree, own walk, own size and depth bounds (the inventory's note on bounded text) | 4: gives a tree and no execution, but the `ast` page says a sufficiently large or complex string can crash the interpreter (`ast.parse`), so the allow-list and bounds are the base's (docs.python.org/3/library/ast.html) | 5: Lark parses a grammar to a tree (PyPI page); the walk is the base's | 3: the language is terminating and side-effect-free (cel-spec langdef), but the library runs it, not the base's walk | 3: a data tree (jsonlogic.com), but run by the library |
| T4 | 5: no parser, no dependency; `pyproject.toml` has none | 3: a grammar and parser to write and test; for scale, the first mission's deleted `coupling/` was 741 lines (code inventory, "Inventory") | 4: no dependency and no parser; the allow-list walk is the base's code | 2: a parser library in the core (`dependencies = []` today, `pyproject.toml`) | 1: cel-python needs lark, google-re2, jmespath, pendulum and pyyaml (PyPI `requires_dist`, read 2026-12-30) | 2: one small package, but a dependency in the core, and its semantics fail T1 |
| T5 | 2: a function is opaque, so equivalence is by running it over 3 to the n fact values and there is no tree to render (patterns note 5, 6) | 5: tree enumerated over 3 to the n values and rendered (patterns note 5, 6) | 4: tree enumerated and rendered, but shaped as Python syntax | 5: same as B | 3: cel-python compiles to an AST (its README) but evaluates through the library's semantics, so enumeration follows CEL's unknown, which langdef leaves undefined | 3: a readable JSON tree (jsonlogic.com), but enumeration follows the library's truthiness |
| T6 | 5: an estimator wrapped as a callable gives one call (scikit-learn page, slots.md "Takes"; C-B2.5 types the answers) | 4: a tree's call and an estimator's `predict` meet behind a base wrapper (patterns note 4) | 4: same | 4: same | 3: a learned estimator sits outside the activation and needs its own wrapper (cel-python README) | 3: same as E (a rule is data to the library) |
| T7 | 5: no upstream; byoo owns it | 4: a parser to keep, with no upstream to follow | 4: `ast` is in the standard library (PSF-2.0, docs.python.org); node kinds change across Python releases, and the allow-list is the base's | 4: MIT, 1.3.1 on 2025-10-27, repository active to 2026-12-17 (PyPI; GitHub) | 3: Apache-2.0, 0.5.0 on 2026-01-31, an implementation of a specification that moves (v0.27.0 on 2026-12-11; slots.md) | 1: last release 2015-12-04, a pre-release in 2017 (PyPI) |
| **Total** | **3.25** | **4.25** | **4.20** | **4.05** | **2.75** | **2.05** |

#### Robustness, as first scored

B leads C by 0.05: the choice of own code is robust; the choice between B and C is a coin.

**Method (rerunnable).** A script run in scratch, not kept. Single-weight sweep: for each criterion in turn its weight runs from 0 to 100 and the other six keep their base proportions and are rescaled to sum to 100 minus that weight; totals are recomputed from the Scores table at every point on a 0.01 step, and the flip point is the weight at which another option first leads. A tie at a weight is not a lead. Scores are not changed. Both draw sets use the standard library's `random.Random(4)`, a fresh generator for each set. Random weights: for each of 20,000 draws, `r.expovariate(1.0)` for each criterion in table order, normalised. Cell shifts: for each of 20,000 draws, for each option in table order, for each criterion in table order, `r.choice((-1, 0, 1))`, added and clipped to 1 to 5, at the base weights. In both, totals are rounded to 9 decimals and a tie among leaders shares the draw equally.

| Criterion (base) | Flip point of the leader (B) |
|---|---|
| T1 (20) | none in 0 to 100 (at 100, B, C and D tie at 5) |
| T2 (15) | none in 0 to 100 (at 100, B, C, D and E tie at 4) |
| T3 (15) | below 10.53, C leads |
| T4 (20) | at 0, B and D tie; above 23.81, C leads; above 58.98, A leads |
| T5 (10) | below 5.27, C leads |
| T6 (10) | above 55, A leads |
| T7 (10) | above 55, A leads |

- **E and F lead under no single weight.** They trail by 1.5 or more.
- **Own code against a library.** A (callables) leads only where T4 passes 58.98 or T6 or T7 passes 55, each far above its base. D (Lark) leads under no single weight; it trails B by 0.20.
- **B against C.** One point off any one of B's scores, or one point up on any of C's on T2 to T7, hands C the lead; one point up on D's T4 ties D with B. The two are a parser's cost apart. The two perturbations favour different options: random weights favour B (73.0 to 19.8), and score shifts favour C (46.3 to 39.2). B's lead is under one point of any single cell, so the study does not rank them.
- **Random weights** (20,000 draws, seed 4): B 73.0%, C 19.8%, A 7.2%; D, E and F 0.0%. **Each score shifted by -1, 0 or +1** (seed 4): C 46.3%, B 39.2%, D 14.5%; A, E and F 0.0%.
- **Flip point named:** a coupling language that a game's designers must write as text, with a parser kept to a few lines, favours C; a wish to refuse everything outside a grammar the base can show favours B. Either way no dependency enters.

#### Recommendation, as first scored

**Own code in the core: a three-valued evaluator, strong Kleene by the research entry's reading of three agreeing engines (SQL, pandas and FEEL; CEL's connectives match it only if its error is read as unknown, which its language definition does not say), over declared facts with declared schemas; a text form, if the design keeps one, parsed to a tree and walked by the base's own code (B or C; the choice between them is left to the code phase and costs no dependency).** Place: the core, as the base's own seam; the base names no tool (G7). A parser library (D), an expression language (E) and a rules-by-truthiness library (F) would put a dependency in the core, and own code is lighter: the whole composition is three connectives over three values, enumerated over a few facts. For the ACE's call.

**Closest outside tool: Lark (D).** It scores 4.05, 0.20 under B. What would flip the choice to it: a text form whose grammar outgrows a few productions, so that own parser code costs more than a library in the core. Scored, that is D's T4 moving from 2 to 3 (a library judged light enough for the core), which ties D with B at 4.25 and leaves C at 4.20, below both; or B and C both falling to 2 on T4 and B to 3 on T7, which puts D first at 4.05 over B 3.95 and C 3.80.

A coupling component that a game brings may use any tool behind the slot's contract (the research entry's Placement: component dependencies); that is the game's, not the base's.

**Physical choices.** The scope assigns S7 none. Recorded as left: the grammar of the text form and which of B or C builds the tree (code phase); the choice of strong or weak composition, which the research entry says is the design phase's and which is his (below).

**Finding for him (R-10): the coupling slot has no contract.** What: Mission 2's contracts define six named joins (C-K1 to C-K6) and none defines the glossary's optional three-valued oracle in a slot; the specification offers `Condition` and a guard's three readings, not a slot's contract. Which clause: none exists, so a clause is missing; related are C-K2.8 and C-P2.5 (a guard may be undetermined) and C-B2.5 (cannot be determined told apart from malformed output and a fault). Why: the glossary says the slot holds a contract of values in and one out with schemas, a game may leave it empty, and the mission's R-7 requires the three values and the schemas; no clause tests any of it. What the contract would have to say, without text:

- *Interface.* The facts in, each addressed by a declared name and read from a slot or from players in fixed roles; the one answer out, one of three values; the schema of each fact and of the answer, from the ontology the designer brings. An empty slot, recorded in the game profile as couplings or none.
- *Invariants (candidates).* (1) The answer is one of three values, and the composition of each connective over an undetermined fact is defined, never an unknown taken for false (the choice of strong or weak composition is a ruling). (2) Each fact and the answer carry a declared schema; a fact outside it is refused naming the difference, never its value. (3) A written rule and a learned estimator answer through one call. (4) A rule written as text is parsed to a tree over declared names and walked by the base's code, within bounds. (5) Two couplings over the same few facts are compared, and a revision shows which results it changes. (6) A refusal is typed; a failure in one coupling does not stop the others. (7) A coupling reaches no actuator and acts on nothing (as C-B2.8 holds for an oracle).
- *Open questions for him.* Whether the six named joins are instances of this slot or stay apart (the inventory reads them as not an optional slot); whether a cannot-be-determined answer carries a reason (Q8's question; the glossary's three values say none, and `Undetermined.reason` exists in the specification); whether the text form is in the base at all.

If he rules a contract wanted, an applying package is scoped separately (WP28 R-10). No contract is edited here.

#### Losing options and what would reopen them, as first scored

- **A (callables only):** reopen if he rules that couplings are never text and equivalence need not be shown; its score rests on T3 and T5, which then drop out.
- **C or B, whichever is not built:** reopen if the other's parser cost proves smaller (C) or its refusal surface proves wider than the allow-list can hold (B).
- **D (Lark):** reopen if the text form's grammar outgrows a few productions, so that own parser code exceeds what a core of this size should hold (T4 at 2 is the cell to move).
- **E (CEL):** reopen if games arrive with CEL expressions as the designers' existing assets, in which case it is a component's dependency behind the slot, never the base's; also if CEL's specification defines unknown as a value (its pages give none now).
- **F (JsonLogic):** reopen only if its truthiness rule changes to keep a missing fact apart from false, which its pages do not suggest; its last release is 2015.
