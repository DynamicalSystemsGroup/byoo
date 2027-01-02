# WP31-U6d: trace of the draft fields the ledger cannot hash

A defect on dev in every game's intake, found by WP31-U6c's review on `origin/dev`, and fixed as a new unit under the ACE's freeze because it breaks the contract that a resolution never raises. Brief: `work-packages/briefs/wp31-u6d-brief.txt`. Contracts: C-B5.6, C-B5.29 (intake's form check), C-B5.26. Built on `WP31-U6d` from dev at `d301f3e8b`. Finished Thu 31 Dec 2026 at 18:57. 54 added hand lines in `spec/` and `tests/` (spec 8, tests 46), under the cap of 60.

| Fix | Clause | Change | Where | Test |
|---|---|---|---|---|
| 1 | C-B5.6, C-B5.29 | The base's `earlier`, which every intake calls first (each functional example's and the logical `components.intake`), refuses as `malformed draft` a draft whose case or identity is neither text nor none, and ends the action there, before any lookup that hashes them | `spec/functional/base.py` (`earlier`) | `tests/logical/test_logical_draft_form.py`: identity `object()`, `["k"]`, NaN and `7`, and case `["c"]`, each as a submit before open (refused after intake before the fix) and as an open (admitted before the fix), on the traceability example, whose ledger logs every refusal; port for port in both layers, the same stores and seen entries, the refusal `(("intake", ("malformed draft",), (action,)),)`, no identity spent |
| 2 | C-B5.6 | An action that is not text is a malformed draft at the same check, naming nothing, not `undeclared action` naming it | `spec/functional/base.py` (`earlier`) | The same test: action `object()` and `["open"]`, the refusal naming nothing |
| 3 | — | `base.py` keeps 1150 lines: the docstring is folded to one line, and the key `(case, identity)` is bound once | `spec/functional/base.py` | `tests/scripts/test_examples_anchors.py` green |

Red on `d301f3e8b`, 14 rows of 14: `TypeError: unhashable type: 'list'` at `base.py:505` (the spent lookup) for a list identity, and at the traceability intake's `case not held` and `undeclared action` lines for a list case and a list action; `TypeError: object has no canonical form` at `base.py:749` from the logged refusal for an `object()` identity refused after intake and for an `object()` action; `ValueError: Out of range float values are not JSON compliant: nan` from the logged refusal for a NaN identity; and, for the rows that did not raise (an `object()` or NaN identity admitted; an int identity either way), a decision other than intake's malformed draft. Green here: 14 passed.

Targeted tests run green here: the new test, `test_logical_components.py`, every logical example test, every functional example test, `test_game_deployment.py`, `test_move_identity.py`, `test_receipt_input.py`, `test_receipt_settle.py`, `test_functional_call_line.py`, all of `tests/contract_examples/` (the shapes and couplings tests among them), `tests/scripts/test_examples_anchors.py`, both vocabulary script tests, `test_check_vocabulary.py` and `test_unique_test_basenames.py`: 1202 passed, 14 xfailed (the xfails are not this unit's). `ruff format --check` and `ruff check` are clean on the changed files.

## The contract judgement

For a value that is not plain data (a list, an object), the fix sits within C-B5.29's form check as written: intake's form at entry is a declared action and plain values (C-B5.6), and `Act` already types the action as `str` and the case and identity as `str | None`, so a draft outside those types fails the form, and C-B5.6 already names the refusal (a conformance finding at intake, naming the check, the kind and the declared names, never the value). No refusal type is added: `malformed draft` is an existing intake kind. C-B5.26's repeats are unchanged: a well-formed draft with a spent identity still returns the first move's decision, marked a repeat, and a refused draft spends no identity (the test asserts it).

One behaviour change: an identity that is not text (an int, a float) is now refused, where before it was accepted. No test or example uses one: every identity in `spec/` and `tests/` is text or none (searched by `identity=` and by the fourth positional field of `Act(...)`), and the targeted tests stay green. An int or float identity is plain data, so its refusal rests on `Act`'s declared type and on the receipt key (base.py:339, :357), where a move with no identity is keyed by its int index n, so an int identity could match another move's receipt; not on C-B5.6's plain-value test.

## Judgement calls

| Call | Reason |
|---|---|
| A type test (text, or none for the case and identity), not "has a canonical form and is hashable" | Every example's cases are text (`c1`, `p1`, `d1` and so on; the game's are its defects' keys), so the brief's type test applies. It is also what `Act` declares, it covers NaN (a float, with a canonical form and a hash, which the ledger's JSON still refuses), and it needs no call to `canonical` at intake |
| The action is held to text too, not only to "has a canonical form and is hashable" | Every declared action is text, so a non-text action can never be a declared one, and one check for all three fields keeps the change line-neutral. Its only further effect is that an int action reads `malformed draft` naming nothing, where it read `undeclared action` naming the int; no test sends one |
| A non-text action is named by nothing (an empty names tuple), not by a fixed word | C-B5.6 says intake's refusal names the declared names and never the value; a non-text action is not a declared name, and a fixed word would read as one. No reader of intake's verdict zips its kinds with its names strictly, and the decision and the ledger carry the empty tuple as they would any other |
| The docstring is folded to one line | The anchor test pins `base.py` lines at 777 and later; the fold, with the key bound once, keeps the file at 1150 lines. The nonce's explanation it dropped is C-B5.26's, which the docstring still cites |
| The test lives in a new `tests/logical/test_logical_draft_form.py`, building its own traceability pair | WP31-U6c changes both traceability test files, so neither is touched nor imported from; the pair is four lines |

No private source opened.
