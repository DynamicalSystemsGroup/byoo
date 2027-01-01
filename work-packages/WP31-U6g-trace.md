# WP31-U6g: trace of the nesting bound on a value Log hashes

Fix 3 of WP31-U6e's brief (`work-packages/briefs/wp31-u6e-brief.txt`, its "Added" section: WP31-U6c's second delta review, F1). WP31-U6e with all three fixes came to 80 lines, over the cap of 60, so the coordinator split fix 3 off into this unit. It breaks the contract that a resolution never raises. Contracts: C-B5.6 and C-B5.29 (intake's form check). Built on `WP31-U6g` from WP31-U6e at `e54cbc535`. First delivered Thu 31 Dec 2026 at 19:26; review round 1 finished at 19:34. 44 added hand lines in `spec/` and `tests/` over the unit (spec 16, tests 28), under the cap of 60.

The defect: whether a draft is malformed depended on the interpreter's recursion limit.

- At the default limit, a move value nested about 985 deep passed traceability's `_logged` and then raised `RecursionError` out of Log's entry hash: the ledger pipeline calls `entry`, which calls `_h`, which calls `canonical`.
- Under a raised limit, a value nested 3000 deep was admitted.

| Fix | Clause | Change | Where | Test |
|---|---|---|---|---|
| 3 | C-B5.6, C-B5.29 | `_within(v, n=64)`: whether a value is nested at most n deep. It walks dataclass fields, mapping keys and values, and list, tuple, set and frozenset, and its own recursion stops at n. `_logged` tests it before Log's serialisation, so the verdict no longer depends on the interpreter's recursion limit. The logical binding gets the same fix through `valid=_logged` | `spec/functional/examples/traceability.py` (`_within`, `_logged`) | `tests/logical/test_logical_example_traceability.py`, in both layers with the same stores: a value nested 64 deep, which with its parameters' mapping is one level past the bound, is a malformed draft; the 3000-deep value, with the recursion limit raised to 5000 and restored in try/finally, is a malformed draft; a direct check that the bound sits at 64 exactly |

Red, with the new check switched off over the new tests: 2 of 172 failed. The value one level past the bound and the 3000-deep value under the raised limit were both admitted by intake, reaching `not admissible` at the state check rather than the malformed draft. Green here: 172 passed in that file.

The targeted tests were the draft-form test, `test_logical_components.py`, every functional and logical example test, `test_contract_shapes.py`, `test_contract_couplings.py`, `test_examples_anchors.py`, both vocabulary script tests and `test_unique_test_basenames.py`: 1026 passed. `ruff format --check` and `ruff check` are clean.

## The contract judgement

A value nested past the bound cannot be logged whatever the interpreter allows, so it fails intake's form check exactly as a value with no canonical form does, and is refused as the existing `malformed draft`. No refusal type is added. The bound's walk runs inside `_logged`'s `try`, with the serialisation. So a walk that raises (a mapping whose entries cannot be read, or a deep value when the call is already near the recursion limit) is a value Log cannot hash, not a raise.

## Judgement calls

| Call | Reason |
|---|---|
| The bound is 64 | A low-level default, revisable. It is far above any value the examples give and far below the default recursion limit, so the verdict is the same under any limit the interpreter is set to |
| The bound is in the example, not the base, in this unit | Traceability's intake is the one that refuses a draft because Log cannot hash it, through `_logged`, and the defect the review found is there. The base's `earlier` checks form, not hashability. Letters (its ledger pipeline, `letters.py:528`) and the logical-only tank (`tank.py:168-171`) also hash draft params through Log, and they still escape resolve on a value Log cannot hash: in letters, a `write` with `object()`, NaN or a 3000-deep value; in tank, `open_valve` with `outflow=inf`. A base-level check for every game with a ledger follows as WP31-U6h |
| Depth counts each container as one level, a mapping's keys and values together | That is the shape `canonical` recurses over, so the bound measures what Log's serialisation would |

## Review round 1

Review of `978c10ba6`: pass with fixes, two of them blocking. Fixed in one commit, finished Thu 31 Dec 2026 at 19:34. 11 added hand lines in this round (spec 2, tests 9).

| Finding | Fix | Test |
|---|---|---|
| F1: `_within` ran outside `_logged`'s `try`, so a walk that raised escaped resolve. Two cases: a mapping whose `__getitem__` raises `TypeError`, and a 63-deep value under a recursion limit of 100 to 140, since the walk costs two frames a level. Both were refused without a raise on `e54cbc535` | The bound's test moved inside the `try`, ahead of the serialisation, under the same `except (TypeError, ValueError, RecursionError)` | `test_a_move_giving_a_value_that_cannot_be_logged_is_a_malformed_draft_on_both_bindings`: a new row, a `Mapping` subclass whose `__getitem__` raises `TypeError`, is a malformed draft in both layers. Red on `978c10ba6`: `TypeError: object of type 'NoneType' has no len()` out of resolve. Green: 173 passed in that file. Checked by hand at limits 100 to 140: the 63-deep value gives a verdict at each and never raises |
| F2: the trace said only sensing, among the other examples, has a ledger pipeline. That was false: letters and tank have one too | The "bound is in the example" row above was rewritten: letters and tank also hash draft params and still escape, the bound stays in the example in this unit, and a base-level check follows as WP31-U6h | — |

Targeted tests after the round: 1027 passed. They were the draft-form test, `test_logical_components.py`, every functional and logical example test, `test_contract_shapes.py`, `test_contract_couplings.py`, `test_examples_anchors.py`, both vocabulary script tests and `test_unique_test_basenames.py`. `ruff format --check` and `ruff check` are clean.

No private source opened.
