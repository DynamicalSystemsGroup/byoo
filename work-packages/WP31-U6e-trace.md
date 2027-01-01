# WP31-U6e: trace of the draft parameters and candidates of the wrong form

Defects on dev found by WP31-U6d's review. They break the contract that a resolution never raises, so they are fixed as a new unit under the ACE's freeze. Brief: `work-packages/briefs/wp31-u6e-brief.txt`. Contracts: C-B5.6 and C-B5.29 (intake's form check); LR-6 (a refusal names the declared names, never the offending value). Built on `WP31-U6e` from dev at `5cb07798d`. Finished Thu 31 Dec 2026 at 19:24. 44 added hand lines in `spec/` and `tests/` (spec 6, tests 38), under the cap of 60.

The brief's fix 3, the nesting bound, moved to WP31-U6g, stacked on this unit. The three fixes together came to 80 lines, over the cap, so the coordinator split them: fixes 1 and 2 here, fix 3 there.

| Fix | Clause | Change | Where | Test |
|---|---|---|---|---|
| 1 | C-B5.6, C-B5.29 | The base's `earlier`, which every intake calls first, refuses as `malformed draft` a draft whose params is not a mapping. It names the action where that is text, as it does for the other fields | `spec/functional/base.py` (`earlier`) | `tests/logical/test_logical_draft_form.py`: params `None`, a list and text, as a submit before open and as an open, on traceability, in both layers: the same stores and seen entries, no identity spent. A second test calls every example's intake directly (functional Review, WorkQueue, Letters, Eligibility, Trace, Watch; logical `components.intake` over review, work queue, letters, eligibility, trace, watch, tank, tuning and concerns) and gets the same typed refusal from each |
| 2 | LR-6, C-B5.6 | In the expected-metric execute's candidate check, a candidate whose action is not text, or whose case is neither text nor none, is `("malformed draft", "candidate")`. It no longer raises, and it no longer names the value in `undeclared action` | `spec/logical/oracles.py` (`_unfit`) | `tests/logical/test_logical_fa1_expected_metric.py`: a list case and an int action, each refused in its row while the other candidate is still computed |
| 2a | C-B5.6 | A candidate whose params is not a mapping, which also raised, is `("malformed draft", <action>)`, the form of the existing bad-params line | `spec/logical/oracles.py` (`_unfit`) | The same test: params `None` |

Red on `5cb07798d`: 42 of 101 rows in the two test files failed.

- The functional intakes raised `TypeError: 'NoneType' object is not iterable` at `set(d.params)`.
- The list-case candidate raised `TypeError: unhashable type: 'list'` at `c.case not in positions`, and the `None`-params candidate raised at `set(c.params)`.
- The other rows gave a verdict other than the malformed draft: `undeclared action`, a malformed draft naming the wrong thing, or an admitted draft.

Green here: 1149 passed. The targeted tests were the draft-form test, `test_logical_components.py`, `test_logical_oracle_answer.py`, `test_logical_fa1_expected_metric.py`, every functional and logical example test, `test_contract_shapes.py`, `test_contract_couplings.py`, `test_examples_anchors.py`, both vocabulary script tests, `test_unique_test_basenames.py`, `test_functional_base.py` and `test_move_identity.py`. `ruff format --check` and `ruff check` are clean.

## The contract judgement

Both fixes sit within C-B5.29's form check as written. `Act` declares params a mapping, and intake's form at entry is a declared action with plain values (C-B5.6), so a draft whose params is not a mapping fails the form. `malformed draft` is an existing intake kind, so no refusal type is added. The candidate check follows LR-6: an action that is not text is never a declared name, so the refusal names the fixed word `candidate`, which the check already used for a candidate that is not an `Act`, and never the value.

## Findings beyond the brief

| Finding | What was done |
|---|---|
| Sensing's intake tests `elif d.params:`, so params `None` or `""` passed as empty, and the draft was admitted with no refusal | Covered by fix 1: `earlier` runs before that line. The direct-intake rows for Watch pin it |
| A candidate whose params is `None` raised `TypeError` at `set(c.params)` in `_unfit`, the same defect class as the brief's case and action | Fixed as row 2a, naming the text action as the existing bad-params refusal does |
| The functional layer has no expected-metric execute (no `consider` in `spec/functional`) | Fix 2 has no functional port, so the candidate rows compare nothing across layers. Fix 1 is in the shared base, so it holds in both layers |

## Judgement calls

| Call | Reason |
|---|---|
| The params test is folded into `earlier`'s existing form check, with a named boolean | It keeps `base.py` at 1150 lines, so no anchor in `README.md` or `notes/mission-3/examples/tender.md` moves |
| A candidate with bad params names its action, not `candidate` | That is the form of `_unfit`'s existing bad-params refusal and of intake's refusal for the same fault. The action is text there, so naming it carries no value |
| The every-intake test calls each intake fill directly rather than running a full resolution per example | The fault sits in the shared `earlier`, which every intake calls first. Only traceability's ledger stores refusals, and its full-resolution rows check the stores in both layers |

No private source opened.
