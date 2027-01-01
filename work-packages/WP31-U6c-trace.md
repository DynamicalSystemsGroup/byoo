# WP31-U6c: trace of a key with no canonical form

A requirements key with no canonical form escaped `Evaluator.resolve`, against the contract that a resolution never raises. The defect was found by WP31-U6a's delta review; this unit fixes it under the ACE's freeze, from the brief `work-packages/briefs/wp31-u6c-brief.txt`. Contracts: C-K2.3, C-P1.13, C-K6. Built on `WP31-U6c`, cut from `WP31-U6a` at `8eb021c23`. Started Thu 31 Dec 2026 at 18:39 and finished at 18:44. 44 added hand lines in `spec/` and `tests/` (spec 19, tests 25), under the cap of 60. The brief estimated about 15: the rest is fix 2, which the shape fix made necessary (see below).

| Fix | Clause | Change | Where | Test |
|---|---|---|---|---|
| 1 | C-K2.3, C-K6 | One helper, `_logged(v)`, says whether Log can hash `v`: whether the base's `_dump` of its `canonical` form succeeds, False on `TypeError` (no canonical form) or `ValueError` (a number that is not finite: NaN or infinity, which `_dump` refuses with `allow_nan=False`) or `RecursionError` (a value nested too deep to serialise, or one that holds itself). A record fits its shape only if every key is logged, so a mapping with such a key reads cannot be determined. `found` names that key by its type alone, before any entry that does not fit: "dict whose key is of type Plain". It never shows the value or its `repr`. `rerun_record` keeps only logged ids and still carries the reason | `spec/functional/examples/traceability.py` (`_logged`, `_Of.__instancecheck__`, `_Of.found`, `rerun_record`) | Three rows join the logical comparison list, compared port for port in both layers. Two are requirements written outside at open: one with a plain key whose `str` and `repr` raise, one with an `object()` key, each beside a well-shaped `R2`, with rerun `("R2",)`. The third is stored evidence keyed by the plain key, with rerun `("R1", "R2")`. Two rows join the functional stored-record test, evidence `{P: 5}` and requirements `{"R1": ..., object(): 3}`. The mixed-ids test reads `rerun_record({"R1": 3, P: 3}, {})["rerun"] == ("R1",)`. Red on `8eb021c23`: the two requirements rows raised `TypeError: Plain has no canonical form` and `TypeError: object has no canonical form` at `base.py:749` (`canonical`), out of `resolve`. The evidence row gave `{"rerun": ()}` with no reason, because the record read as fitting. The functional rows gave the reason without the key clause, and the mixed-ids line gave `(P, "R1")`. Green here |
| 2 | C-P1.13 | A move with a value that has no canonical form is a malformed draft at intake, in both layers. Functional intake adds `or not _logged(d.params)` to its parameters check; the logical declaration gives every action `valid=_logged` | `spec/functional/examples/traceability.py` (`Trace.intake`), `spec/logical/examples/traceability.py` (`trace`) | A logical test, compared port for port: `record` with evidence `{P: Ev}` and with evidence `object()`, each logged in the case log as "malformed draft". Red on `8eb021c23`: the `object()` evidence raised `TypeError: object has no canonical form` from the refusal's entry. The `{P: Ev}` evidence was applied with no refusal, so the case log was empty (IndexError in the test). Green here |
| 3 | — | The trace of WP31-U6a, line 46, now says an id with no canonical form makes Log's entry raise `TypeError` out of `resolve` in both layers, as on dev, and that this unit fixes it | `work-packages/WP31-U6a-trace.md` | (record) |

## What the check of other hashed records found (the brief's item 3)

Log hashes three payloads in this game: the rerun record (requirement ids and a reason), the refusal (the decision, which carries the move with its parameters), and the attestation (its parameter, the estimate and the prior position).

- **Evidence keys in a stored record** (whether a Shock wrote it or it was stored before) go through the same `_Of` shape, so fix 1 covers them. Only requirement ids reach the rerun record.
- **Evidence keys given by a move** were the real gap. On `8eb021c23` a `record` move with evidence `{P: Ev}` was applied without a check, which wrote a key that cannot be hashed into the world. With fix 1 alone, the state check would refuse it as not admissible, and the logged refusal, holding the move, would then raise. Fix 2 refuses it at intake instead. An intake refusal carries no move, so nothing that cannot be hashed is logged.
- **Any move value with no canonical form, or with a number that is not finite,** raised on `8eb021c23` once the move was refused or attested: evidence `object()` at analyse, the same before open, and attestation `object()` at attest all raised `TypeError` from the entry. Fix 2 covers all three in both layers. After the review round it also covers an evidence value of NaN or infinity, which `_dump` refuses with `ValueError`. A probe confirms each is now a malformed draft at intake and raises nothing.
- **A case with no canonical form** is refused at intake as "case not held", with no move logged. A whole stored record of `object()` reads cannot be determined with the reason "object", and its rerun is `()`. Neither raises.
- **Found and not fixed here: an identity with no canonical form.** A draft whose `identity` is `object()` (the field is typed `str | None`) raises `TypeError` from the refusal's entry when the move is refused, for example a submit before open. The identity belongs to the base's `Act` in every game, not to this game's records. The review confirmed it, together with the case and action escapes (its F2 and F3), and the ACE gave them their own unit, WP31-U6d.

## Judgement calls

| Call | Reason |
|---|---|
| Refuse a move that cannot be logged at intake ("malformed draft"), not at the state check ("not admissible") | Every refusal after intake is logged holding the move, so a refusal at the state check would raise in turn. Intake's refusal holds no move. Intake is where both layers already check a draft's parameters (the logical one through `Action.valid`) |
| `_logged` checks the whole parameter mapping, not each key | One call covers keys and values at any depth, which is exactly what the refusal's entry will hash |
| `found` names the key with no canonical form first, as the first such key in `_order` | The key cannot be shown, so the entry under it cannot be named by its key. Using `_order` keeps the choice deterministic, as for entries |
| WP31-U6a's trace also loses the clause "which is the entry's contract and not this unit's" | It followed the replaced clause and contradicts the correction |
| `_logged` calls the base's `_dump`, not `json.dumps` | The review asked for the base's serialisation where it exists. `_dump` is the function Log's hash uses, so the check and the hash cannot drift |
| The deep and cyclic rows give evidence, not an attestation | The move test drives `record`. Intake checks every draft's parameters with the same `_logged` before any stage matters, so an evidence value follows the same path an attestation would, and no new test is needed |
| The test's NaN key is a named constant, `NAN` | It keeps the row on one line, like the rows around it |
| The logical example imports the private `_logged` from the functional example | The logical example already reuses the functional example's shape and rerun. A second copy would let the two layers drift apart |

## Review round

The review of `3778ad929` passed with fixes: one finding blocked. Folded in one commit on it, red first. Built Thu 31 Dec 2026, finished at 18:55. 10 added hand lines in `spec/` and `tests/` this round (spec 3, tests 7), 50 in the unit, under the cap of 60.

| Finding | Change | Where | Test |
|---|---|---|---|
| F1 (blocked) | `_logged` serialises the canonical form with the base's `_dump`, which Log's hash uses, and catches `ValueError` as well as `TypeError`. A number that is not finite, as a key or as a move's value, is now refused like a value with no canonical form. Before this, since fix 2, a `record` move whose `Ev` value was NaN or infinity raised out of `resolve` at intake in both layers; on `8eb021c23` it was admitted | `spec/functional/examples/traceability.py` (`_logged`) | Two rows join the logical move test: evidence whose `R1` value is `float("nan")` and `float("inf")`, each logged as "malformed draft". One ODD row, "a requirement's id that is not finite", `({"evidence": EVIDENCE}, {**R2, NAN: 3}, ("R2",))`. Red on `3778ad929`: `ValueError: Out of range float values are not JSON compliant: nan` (and `: inf`) from `json/encoder.py:258`, in all three rows. Green here |
| F4 (wording) | WP31-U6a's trace, line 46, now says "as it does on dev for a key that can be shown (one that cannot raises `ZeroDivisionError` there first)" | `work-packages/WP31-U6a-trace.md` | (record) |
| F2, F3 | Not in this round: they go to WP31-U6d | — | — |

## Delta review round

The delta review of `3939e6808` passed with fixes, nothing blocking; the ACE folded in one defect that predates the unit. Folded in one commit on it, red first. Built Thu 31 Dec 2026, finished at 19:03. 9 added hand lines in `spec/` and `tests/` this round (spec 3, tests 6), 56 in the unit (spec 20, tests 36), under the cap of 60.

| Finding | Change | Where | Test |
|---|---|---|---|
| N2 (predates) | `_logged` also catches `RecursionError`, so a move value nested too deep to serialise, or one that holds itself, is a malformed draft. Before this, `RecursionError` escaped `resolve` from `_logged`; on dev it escaped from the hash | `spec/functional/examples/traceability.py` (`_logged`) | Two rows join the logical move test: evidence nested 3000 deep (`DEEP`, built in a loop) and a list that holds itself (`CYCLE`), each logged as "malformed draft". Red on `3939e6808`: `RecursionError: maximum recursion depth exceeded` at `spec/functional/base.py:737` (`canonical`), in both rows. Green here |
| N1 | The review round's finish time now reads 18:55, the commit's time from `date` | this trace | (record) |
| N4 | WP31-U6a's trace, line 46, splits the two parentheticals into a clause and a sentence | `work-packages/WP31-U6a-trace.md` | (record) |

The bound is the interpreter's, not the draft's: at the default recursion limit a value nested 984 to 989 deep passes `_logged` and then raises out of Log's entry hash, and under a raised limit the 3000-deep row is admitted. A fixed nesting bound checked before the serialisation closes both; it goes to WP31-U6e, since it takes this unit over 60 lines.

Targeted tests run green here: both layers' traceability and eligibility example tests, `test_logical_fa1_invariants.py`, `test_logical_fa1_expected_metric.py`, `test_logical_components.py`, `test_logical_oracle_answer.py`, `test_contract_shapes.py`, `test_contract_couplings.py` and `tests/scripts/test_examples_anchors.py` (492 passed after the delta review round; 490 after the review round; 487 before it). `test_check_vocabulary.py`, `test_unique_test_basenames.py` and the two vocabulary script tests also pass (315 passed). `ruff format --check` and `ruff check` are clean on `spec/` and `tests/`, and both vocabulary checks pass.

No private source opened.
