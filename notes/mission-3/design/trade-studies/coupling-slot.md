# Trade study S7: the coupling slot (a three-valued oracle in a slot)

| | |
|---|---|
| **Status** | WP28 study S7, a record of deliverable D-1 (`work-packages/WP28-scope-of-work.md`; R-1 to R-6, R-10). A recommendation for the ACE's call, logged in `work-packages/WP28-decisions.md`. |
| **Level** | Logical, with the physical options named because they are what is compared. |
| **Read at** | `7990fe7b` on `dev`, 30 Dec 2026. Contracts cited at the Version each has there. |

## Question

What is the coupling slot's evaluator built on: own code, a parser or an expression language beside it? And does the slot need a contract of its own?

- **Serves.** The glossary's *coupling* (an optional rule linking slots, answering a boolean question over boolean facts that are true, false or cannot be determined, with declared schemas, an unknown fact never silently false) and *oracle* (a question in and an answer out, each read through a declared schema); the mission's R-7, G7, G10, R-12 and R-18; design record items Q8 (why a coupling cannot be determined) and F1 (a guard may be undetermined).
- **No contract exists.** The specification has no contract for this slot; Mission 2's C-K1 to C-K6 are six named joins, each between two parts, and none declares schemas for its inputs and output (`notes/mission-3/research/slots.md`, "couplings", Contract). What exists is the three values for conditions: `spec/logical/declarations.py::Condition` (a function returning true, false, or `spec/logical/declarations.py::Undetermined` or none for cannot be determined) and `spec/logical/components.py::state_check` (a guard that cannot be determined refuses a MUST and warns on a SHOULD). The six joins are `spec/functional/byoo.py::COUPLINGS`, switched off through `spec/logical/declarations.py::GameDeclaration`.
- **Cited, not studied here.** C-K1 (Version 0.2), C-K2 (Version 0.4), C-K3 (Version 0.3), C-K4 (Version 0.3), C-K5 (Version 0.2) and C-K6 (Version 0.2) are each served by the studies of the two parts it joins: C-K1 by S4 (roles) and S2 (rules); C-K2 by S2 and S1 (world model); C-K3 by S1 and S3 (metrics); C-K4 by S2 and S3; C-K5 by S2 and S5 (ledger); C-K6 by S1 and S5. This study adds no row for them. It asks only what a slot for an optional coupling would need beyond them.
- **Hard to undo.** The composition of an undetermined fact through each connective, once games write couplings against it. Changing strong for weak composition later changes which results a game's couplings give.
- **Not decided here.** Contract text (a finding below, for him); the oracle's question-and-answer form (S10, C-B2 (Version 0.2)); a physical choice for this slot (the scope assigns none to S7).

## Sources

Research record: `notes/mission-3/research/slots.md`, "couplings" (the seven tests, the candidates, "Takes", "Departs", "Placement", "Inventory"); `notes/mission-3/research/hookups.md`, "oracle"; `notes/mission-3/coupling-oracle-patterns.md` (abstracted; synthetic). Glossary: `docs/vocabulary/glossary.md`, *coupling* and *oracle*. Contracts as merged on `dev` at `7990fe7b`: C-K1 to C-K6 (`notes/mission-2/architecture/contracts/couplings.md`), C-B2 (Version 0.2) (C-B2.5, C-B2.7, C-B2.8), C-P2 (Version 0.5) (C-P2.5), C-B5 (Version 0.7) (C-B5.9, C-B5.24). Design record: `notes/mission-3/design/README.md`, Q8 and F1.

Mission 2's `oracles.md` is the nearest earlier study; it weighs a batch oracle's interface, not a rule language, so no score is carried from it.

Public pages read for licence, last release and date (all read 30 Dec 2026):

| Tool | Page | Licence | Last release |
|---|---|---|---|
| Strong Kleene logic (reference semantics, not a tool) | https://plato.stanford.edu/entries/logic-manyvalued/ | page carries copyright lines, no licence | first published 2026-01-17, revised 2026-09-29 |
| Python `ast` | https://docs.python.org/3/library/ast.html | PSF-2.0 (examples 0BSD), per the page footer | standard library; ships with the interpreter |
| Lark | https://pypi.org/pypi/lark/json ; https://github.com/lark-parser/lark | MIT (PyPI, repository) | 1.3.1, 2025-10-27; latest commit 2026-12-17 |
| cel-python (CEL) | https://pypi.org/pypi/cel-python/json ; https://github.com/cloud-custodian/cel-python ; https://github.com/google/cel-spec/blob/master/doc/langdef.md | Apache-2.0 (repository's licence file; PyPI field empty) | 0.5.0, 2026-01-31; latest commit 2026-12-30 |
| JsonLogic, Python `json-logic` | https://pypi.org/pypi/json-logic/json ; https://jsonlogic.com/operations.html | MIT (PyPI) | 0.6.3, 2015-12-04; pre-release 0.7.0a0, 2017-03-31 |

The other candidates of the research entry (SQL logic, pandas' nullable boolean, FEEL in feel-scala, JMESPath, simpleeval, scikit-learn's estimator API) are not alternatives: SQL, pandas and FEEL give the composition that strong Kleene states and are read as evidence for it (the research entry's "Takes"); JMESPath counts null as false (test 1 fails by construction); simpleeval evaluates through `ast` and adds nothing over C below; scikit-learn's `fit` and `predict` shape is the pattern for test 5 and adds no dependency.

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

## Scores

Scale 1 (poor) to 5 (good). Totals are weighted means (maximum 5).

| | A callables | B own text | C `ast` + own walk | D Lark + own walk | E CEL | F JsonLogic |
|---|---|---|---|---|---|---|
| T1 | 3: `Undetermined` cannot be read as a truth value (it raises), so a silent false is hard; but the composition is whatever each function does | 5: strong Kleene written once in the base's walk; SQL, pandas, FEEL and CEL agree on it | 5: same walk | 5: same walk | 3: CEL's connectives absorb an error and keep commutativity, but its pages give no definition of unknown | 1: `and`, `or` return an argument by truthiness; a missing fact is false |
| T2 | 2: `Condition.reads` names facts only; no meaning, type or refusal | 4: the walk checks every name against the declared schema; the base writes the refusal | 4: same | 4: same | 4: declared variable types and a checker, optional and not affecting the result | 2: no declarations; what `var` gives for a missing key is not stated |
| T3 | 1: no text form; facts are read inside host code | 5: own tree, own walk, own bounds | 4: a tree only, but `ast`'s page warns a small input can exhaust memory or stack; the allow-list and bounds are the base's | 5: own grammar, own walk | 3: a terminating, side-effect-free language, but run by the library, not the base's walk | 3: a data tree, run by the library |
| T4 | 5: no parser, no dependency | 3: a grammar and parser to write and test (unmeasured) | 4: no dependency, no parser; the allow-list walk is the base's | 2: a parser library in the core | 1: an expression engine in the core | 2: small, but in the core and its semantics are wrong for T1 |
| T5 | 2: a function is opaque: equivalence by enumerating 3 to the n values; no tree to render | 5: tree enumerated and rendered | 4: tree enumerated and rendered; Python-shaped | 5: same as B | 3: the library's tree access was not read | 3: a readable JSON tree, but its semantics are the library's |
| T6 | 5: an estimator is wrapped as a callable; one call | 4: a tree's call and an estimator's `predict` meet behind a base wrapper | 4: same | 4: same | 3: a learned one is wrapped outside the activation | 3: same |
| T7 | 5: none outside byoo | 4: own parser to keep; no upstream to follow | 4: `ast` node kinds shift between Python versions; the allow-list is the base's | 4: MIT, 1.3.1 on 2025-10-27, over a year old, active repository | 3: Apache-2.0, 0.5.0 on 2026-01-31, an implementation of a specification that moves (v0.27.0 on 2026-12-11) | 1: last release 2015 |
| **Total** | **3.25** | **4.25** | **4.20** | **4.05** | **2.75** | **2.05** |

## Robustness

B leads C by 0.05: the choice of own code is robust; the choice between B and C is a coin.

**Method (rerunnable).** A script run in scratch, not kept. Single-weight sweep: for each criterion in turn its weight runs from 0 to 100 and the other six keep their base proportions and are rescaled to sum to 100 minus that weight; totals are recomputed from the Scores table at every point on a 0.01 step, and the flip point is the weight at which another option first leads. A tie at a weight is not a lead. Scores are not changed. Random weights: 20,000 draws, each weight an independent exponential(1) value, normalised, seed 4. Cell shifts: 20,000 draws in which every cell shifts independently by -1, 0 or +1 with equal chance, clipped to 1 to 5, at the base weights, seed 4; the generator is reseeded before each set; totals are rounded to 9 decimals and a tie shares the draw.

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
- **B against C.** One point off any one of B's scores, or one point up on any of C's on T2 to T7, hands C the lead; one point up on D's T4 ties D with B. The two are a parser's cost apart.
- **Random weights** (20,000 draws, seed 4): B 73.0%, C 19.8%, A 7.2%; D, E and F 0%. **Each score shifted by -1, 0 or +1** (seed 4): C 46.1%, B 39.6%, D 14.3%; A, E and F 0%.
- **Flip point named:** a coupling language that a game's designers must write as text, with a parser kept to a few lines, favours C; a wish to refuse everything outside a grammar the base can show favours B. Either way no dependency enters.

## Recommendation

**Own code in the core: a three-valued evaluator, strong Kleene by the research entry's reading of four agreeing engines, over declared facts with declared schemas; a text form, if the design keeps one, parsed to a tree and walked by the base's own code (B or C; the choice between them is left to the code phase and costs no dependency).** Place: the core, as the base's own seam; the base names no tool (G7). A parser library (D), an expression language (E) and a rules-by-truthiness library (F) would put a dependency in the core, and own code is lighter: the whole composition is three connectives over three values, enumerated over a few facts. For the ACE's call.

A coupling component that a game brings may use any tool behind the slot's contract (the research entry's Placement: component dependencies); that is the game's, not the base's.

**Physical choices.** The scope assigns S7 none. Recorded as left: the grammar of the text form and which of B or C builds the tree (code phase); the choice of strong or weak composition, which the research entry says is the design phase's and which is his (below).

**Finding for him (R-10): the coupling slot has no contract.** What: Mission 2's contracts define six named joins (C-K1 to C-K6) and none defines the glossary's optional three-valued oracle in a slot; the specification offers `Condition` and a guard's three readings, not a slot's contract. Which clause: none exists, so a clause is missing; related are C-K2.8 and C-P2.5 (a guard may be undetermined) and C-B2.5 (cannot be determined told apart from malformed output and a fault). Why: the glossary says the slot holds a contract of values in and one out with schemas, a game may leave it empty, and the mission's R-7 requires the three values and the schemas; no clause tests any of it. What the contract would have to say, without text:

- *Interface.* The facts in, each addressed by a declared name and read from a slot or from players in fixed roles; the one answer out, one of three values; the schema of each fact and of the answer, from the ontology the designer brings. An empty slot, recorded in the game profile as couplings or none.
- *Invariants (candidates).* (1) The answer is one of three values, and the composition of each connective over an undetermined fact is defined, never an unknown taken for false (the choice of strong or weak composition is a ruling). (2) Each fact and the answer carry a declared schema; a fact outside it is refused naming the difference, never its value. (3) A written rule and a learned estimator answer through one call. (4) A rule written as text is parsed to a tree over declared names and walked by the base's code, within bounds. (5) Two couplings over the same few facts are compared, and a revision shows which results it changes. (6) A refusal is typed; a failure in one coupling does not stop the others. (7) A coupling reaches no actuator and acts on nothing (as C-B2.8 holds for an oracle).
- *Open questions for him.* Whether the six named joins are instances of this slot or stay apart (the inventory reads them as not an optional slot); whether a cannot-be-determined answer carries a reason (Q8's question; the glossary's three values say none, and `Undetermined.reason` exists in the specification); whether the text form is in the base at all.

If he rules a contract wanted, an applying package is scoped separately (WP28 R-10). No contract is edited here.

## Losing options and what would reopen them

- **A (callables only):** reopen if he rules that couplings are never text and equivalence need not be shown; its score rests on T3 and T5, which then drop out.
- **C or B, whichever is not built:** reopen if the other's parser cost proves smaller (C) or its refusal surface proves wider than the allow-list can hold (B).
- **D (Lark):** reopen if the text form's grammar outgrows a few productions, so that own parser code exceeds what a core of this size should hold (T4 at 2 is the cell to move).
- **E (CEL):** reopen if games arrive with CEL expressions as the designers' existing assets, in which case it is a component's dependency behind the slot, never the base's; also if CEL's specification defines unknown as a value (its pages give none now).
- **F (JsonLogic):** reopen only if its truthiness rule changes to keep a missing fact apart from false, which its pages do not suggest; its last release is 2015.
