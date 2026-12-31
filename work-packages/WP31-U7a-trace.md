# WP31-U7a: trace of a coupling's failure as C-B2.5's types to the contract text

His review of WP31's text, Thu 31 Dec 2026, 09:51 (`work-packages/MISSION-3-decisions.md` and `work-packages/WP31-decisions.md`, the rows of that time; his words are there and are not repeated here). On C-K7.5 he ruled that a coupling's failure follows C-B2.5: it is its own typed refusal, as an oracle's is, and C-K7.2's one answer gains that outcome beside true, false and cannot be determined. The carve-out of the text he reviewed at `ac8402868` (a coupling's failure read as cannot be determined, with "malformed" or "failed" as the reason) is withdrawn. This text goes to him through the ACE before any `spec/` change (WP31 R-2). Points marked **for his explicit sight** are the writer's readings.

## Versions

| Contract | File | Before | After |
|---|---|---|---|
| C-P2 | `parts.md` | 0.6 | 0.7 |
| C-K2 | `couplings.md` | 0.5 | 0.6 |
| C-K7 | `couplings.md` | 0.1 | 0.2 |
| C-B2 | `bindings.md` | 0.3 | 0.4 |
| C-B5 | `adapter.md` | 0.9 | 0.10 |

Each has a Revision line citing 09:51. The design record's Contracts table (`notes/mission-3/design/README.md`) follows the five Versions, so that `tests/scripts/test_trade_studies.py` stays true; it is the only change outside the contracts and this file.

## The changes

| Change | Clause | Ruling | Test form it turns into |
|---|---|---|---|
| One answer per call: true, false or cannot be determined (with a reason or none), or a typed failure, malformed answer or code failure | C-K7.2 | 09:51 (C-K7.2's one answer gains the failure) | Stubs giving each of the three values, the third with and without a reason, one answering outside its schema and one raising: each reaches the guard as given, the last two as their types |
| The failure types are C-B2.5's, each naming the coupling; neither reads as false, as cannot be determined or as another type; a time-out or an unreachable coupling gives cannot be determined, never a fault (C-B2.5's own test form, C-B2.6) | C-K7.5 | 09:51 (C-B2.5 followed) | Under a MUST guard: refused as malformed answer, then as code failure, naming the coupling, never cannot be determined or not admissible; a stub that times out and one that cannot be reached: cannot be determined |
| What the guard does with a failure: a MUST refuses with the failure's type, a SHOULD warns with it | C-K7.5; C-P2.5; C-B5.9 | 09:51, stated from C-P2.5 (a MUST guard refuses, a SHOULD warns and never blocks) and C-B2.5 (the type is kept apart) | Under a SHOULD the same stubs: admitted with a warning naming the type and the coupling |
| The failed coupling among others is named with its type | C-K7.6, test form | 09:51 | Three couplings, the second raising: the first and third answer, the second's failure is code failure |
| C-K7's Refusals: at run time, malformed answer and code failure are its own | C-K7, Refusals | 09:51 | As C-K7.5 |
| C-B2.5: a coupling's failures are this clause's types, malformed answer and code failure; C-B2's Refusals point to C-K7 | C-B2.5; C-B2, Refusals | 09:51 | A coupling stub that raises and one that answers outside its schema: code failure and malformed answer, never cannot be determined |
| C-P2.5's reading of a coupling's answer: met, unmet, cannot be determined, or a failure of a stated type, which gives no verdict; C-P2's Refusals point to C-K7 | C-P2.5; C-P2, Refusals | 09:51 | A guard on a condition a stub answers outside its schema, then raising: the MUST refuses with each type, the SHOULD warns with each |
| C-K2.3: where a coupling answers a condition, its failure reads as its own type, not as cannot be determined | C-K2.3 | 09:51 | A condition a coupling stub answers, the stub raising, then answering outside its schema: code failure, then malformed answer |
| C-B5.9 and C-B5's Refusals: the state check's first stage refuses a MUST guard whose coupling fails with the failure's type | C-B5.9; C-B5, Refusals | 09:51 | A coupling stub that raises, under a MUST and a SHOULD: refused as code failure; admitted with a warning |
| A new type in the closed set: malformed answer, a coupling's answer outside its declared schema | `README.md` section 5 | 09:51, under the section's extension rule (a clause that traces to a recorded call says so: C-K7.5's trace) | As C-K7.5 |

## The writer's readings

| Point | Where | Reason |
|---|---|---|
| The malformed type is named *malformed answer*, a new row of the closed set | `README.md` section 5; C-K7.2, C-K7.5, C-B2.5 | C-B2.5 says "malformed output", but the closed set holds only *malformed measure output*, which is defined as a measure vector (F-B29, C-B2.4) and does not fit a three-valued answer; a contract names a type as the README writes it. The other way, widening *malformed measure output* to cover a coupling, keeps the set's size but gives a coupling's answer a measure's name. *answer* is the right word: a coupling is an oracle in a slot. **for his explicit sight** |
| A guard gives no verdict on a failed coupling; *verdict* stays three-valued | C-P2.5, C-K7.5; the glossary's *verdict*, unchanged | As C-B2.5 does for an oracle: an oracle's failure is not a rule's holding or not, and the estimate ends the action with the failure's own type (C-B5.10, C-K4's Refusals). So a guard on a failed coupling gives no true, false or cannot be determined, and the check refuses (MUST) or warns (SHOULD) with the failure's type. No glossary entry states the carve-out: *coupling* gives its three values and "one out", as *oracle* gives "an answer out", and neither names its failures, which are the contracts'. The glossary is not changed |
| No handler receives a failure | C-P2.5, C-B5.9 (no "unless a handler" on the failure clause) | C-B5.24's handler receives a guard that cannot be determined; a failure is not cannot be determined, so the handler's clause does not reach it, and an oracle's failure has no handler either (C-B5.10). This is read from C-B5.24's own scope, not added to it. **for his explicit sight** |
| A failure under a SHOULD guard warns and the action is admitted | C-K7.5, C-P2.5, C-B5.9 | C-P2.5: a SHOULD never blocks, read as reaching a failure as it reaches cannot be determined. The 09:51 row calls the failure a typed refusal, and an oracle's failure at the estimate always refuses (C-B5.10). So whether a SHOULD guard's code failure may admit the action is his. **for his explicit sight** |
| A condition's own answer malformed or failed still reads as cannot be determined with a reason | C-K2.3 | That reading is his ruling 1.3 of 30 Dec 2026, 13:10, for a guard's condition in general (request 1's option (b)); it predates the coupling slot and is not the carve-out. 09:51 rules on a coupling only, so C-K2.3 keeps 1.3's reading and adds the coupling's exception. **for his explicit sight** |
| A time-out or an unreachable coupling gives cannot be determined, never a fault | C-K7.5 | C-B2.5's test form and C-B2.6 say so of an oracle; following C-B2.5 carries it over |
| C-B5.9 and C-B5's Refusals change, beyond the brief's list | C-B5.9; C-B5, Refusals | Before, a coupling's failure was cannot be determined, which C-B5.9 and the Refusals already listed at the first stage; with the failure its own type, leaving them would make C-B5 list the first stage's types short |
| A binding handler's return is a *handling* (refuse, warn, hold or allow) | C-B5.24; spec/logical/components.py::HANDLINGS | The spec unit applying 6.14 named it so: it is neither a verdict (a check's three values) nor a reply (the adapter's, outward). Plain English for what the cannot-tell handler decides, not a glossary term (the ACE, WP31-decisions). |
| Two couplings answering one condition | C-K7's Refusals (a malformed declaration); C-P3.3 | A reading of C-K7's Refusals, not new text: refused at assembly naming the condition and both couplings, as C-P3.3 refuses a duplicate; a silent last-wins is a defect (the ACE, WP31-decisions). **for his explicit sight** |
| `Coupling` carries no label or version | `README.md` section 6; spec/logical/declarations.py::Coupling | No part in `spec/` carries a label or a version (none of `Rule`, `Metric`, `Metrics`, `Hooks`, `Roles`, `Condition`, `Updates`, `Play`, `LogRule`, `GameDeclaration`; `test_logical_records` keeps versions out of `spec/logical`; the versions in the ledger's envelope are those recorded with an entry, C-B3.8), so `Coupling` has none either: one gap across the parts, deferred to phase 4, where versions are recorded with what runs (F-B35) (the ACE, WP31-decisions, 14:46) |

## Checked and unchanged

- The glossary: *coupling*, *oracle*, *verdict* and *rules* state no carve-out (see above); unchanged.
- C-K7.1, C-K7.3, C-K7.4, C-K7.7, C-K7.8 and C-K7's Interface: none states the carve-out. C-K7.3 (the base never reads cannot be determined as true or false) stands as written.
- `notes/mission-3/design/trade-studies/coupling-slot.md` (S7) and request 1's option (b): records of what was weighed and asked, not changed.
- `work-packages/WP31-U1-trace.md`'s row for the carve-out stays as the record of the text he reviewed.

## For the merge

`tests/functional/test_functional_call_line.py::test_every_refusal_type_the_contracts_name_is_a_kind_of_the_line` reads section 5's type names against `spec/functional/base.py::KINDS`, so the new row makes it fail until *malformed answer* is a kind there. That is a `spec/` change, held by R-2 until his sight of this text. So the README row lands with the `spec/` unit that adds the kind (the coupling slot's). The whole of this text lands with that unit: C-K7.2, C-K7.5, C-B2.5, C-P2.5 and C-B5.9 name the type, and section 5 lets a contract name only the types it lists. If the other reading (widening *malformed measure output*) is taken, the row is dropped and those clauses and the Refusals of C-K7, C-B2, C-B5 and C-P2 are reworded with it.
