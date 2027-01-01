# WP31-U6g: trace of the nesting bound on a value Log hashes

Fix 3 of WP31-U6e's brief (`work-packages/briefs/wp31-u6e-brief.txt`, its "Added" section: WP31-U6c's second delta review, F1). WP31-U6e with all three fixes came to 80 lines, over the cap of 60, so the coordinator split fix 3 off into this unit. It breaks the contract that a resolution never raises. Contracts: C-B5.6 and C-B5.29 (intake's form check). Built on `WP31-U6g` from WP31-U6e at `e54cbc535`. Finished Thu 31 Dec 2026 at 19:26. 36 added hand lines in `spec/` and `tests/` (spec 16, tests 20), under the cap of 60.

The defect: whether a draft is malformed depended on the interpreter's recursion limit.

- At the default limit, a move value nested about 985 deep passed traceability's `_logged` and then raised `RecursionError` out of Log's entry hash: the ledger pipeline calls `entry`, which calls `_h`, which calls `canonical`.
- Under a raised limit, a value nested 3000 deep was admitted.

| Fix | Clause | Change | Where | Test |
|---|---|---|---|---|
| 3 | C-B5.6, C-B5.29 | `_within(v, n=64)`: whether a value is nested at most n deep. It walks dataclass fields, mapping keys and values, and list, tuple, set and frozenset, and its own recursion stops at n. `_logged` tests it before Log's serialisation, so the verdict no longer depends on the interpreter's recursion limit. The logical binding gets the same fix through `valid=_logged` | `spec/functional/examples/traceability.py` (`_within`, `_logged`) | `tests/logical/test_logical_example_traceability.py`, in both layers with the same stores: a value nested 64 deep, which with its parameters' mapping is one level past the bound, is a malformed draft; the 3000-deep value, with the recursion limit raised to 5000 and restored in try/finally, is a malformed draft; a direct check that the bound sits at 64 exactly |

Red, with the new check switched off over the new tests: 2 of 172 failed. The value one level past the bound and the 3000-deep value under the raised limit were both admitted by intake, reaching `not admissible` at the state check rather than the malformed draft. Green here: 172 passed in that file.

The targeted tests were the draft-form test, `test_logical_components.py`, every functional and logical example test, `test_contract_shapes.py`, `test_contract_couplings.py`, `test_examples_anchors.py`, both vocabulary script tests and `test_unique_test_basenames.py`: 1026 passed. `ruff format --check` and `ruff check` are clean.

## The contract judgement

A value nested past the bound cannot be logged whatever the interpreter allows, so it fails intake's form check exactly as a value with no canonical form does, and is refused as the existing `malformed draft`. No refusal type is added. `_logged` still catches `RecursionError` as a second line of defence, for a call already made deep in the stack.

## Judgement calls

| Call | Reason |
|---|---|
| The bound is 64 | A low-level default, revisable. It is far above any value the examples give and far below the default recursion limit, so the verdict is the same under any limit the interpreter is set to |
| The bound is in the example, not the base | Only traceability's intake refuses a draft because Log cannot hash it, through `_logged`. The base's `earlier` checks form, not hashability, and of the other functional examples only sensing has a ledger pipeline, and its intake refuses any params. A bound in the base would refuse deeply nested params in games that never hash them, a behaviour change beyond the defect |
| Depth counts each container as one level, a mapping's keys and values together | That is the shape `canonical` recurses over, so the bound measures what Log's serialisation would |

No private source opened.
