# WP31-U6h: trace of the base's check on a value Log hashes

Brief: `work-packages/briefs/wp31-u6h-brief.txt`, items 1 to 7 and 9. WP31-U6g's review found the defect, and it is on dev: Log's hash of the move (`entry`, then `_h`) raises out of resolve in every game with a ledger, not only in traceability. Contracts: C-B5.6, C-B5.29 (intake's form check) and C-B3.4. Built on `WP31-U6h` from dev at `be03538dc`, after WP31-U6e and U6g merged. First delivered Thu 31 Dec 2026 at 20:05.

Size: 111 added hand lines in `spec/` and `tests/` (spec 46, tests 65). That is past the brief's cap of 60. PM14 re-cut the unit: this one keeps the fix, and the sweep test (item 8) follows as WP31-U6i. About 14 of the spec lines are traceability's `_within` and `_logged` body, moved into the base. 9 of the test lines are ruff's wrap of item 9's one binding.

| Item | Clause | Change | Where | Test |
|---|---|---|---|---|
| 1 | C-B5.6, C-B5.29 | `loggable(v)`: whether Log can hash a value. It checks the fixed nesting bound of 64 (a revisable default), then runs `canonical` and `_dump`. Every walk runs inside one `try` that catches any exception (review round 1, F1). Traceability's `_within` and `_logged` are gone, and its four other uses call the base's check | `spec/functional/base.py` (`loggable`, after `_dump`); `spec/functional/examples/traceability.py` | `tests/logical/test_logical_example_traceability.py`: the bound test now calls `loggable`, and the traceability rows stay green |
| 2 | C-B5.6, C-B5.29, C-B3.4 | `earlier(held, draft, logs=False)`: in a game that logs its moves, a draft whose parameters Log cannot hash has the wrong form. Callers: the logical `components.intake` passes `logs=d.ledger is not None`; the functional letters, traceability and sensing intakes pass `logs=True`. The logical traceability's `valid=_logged` is dropped, since the base covers it at intake and, from review round 1 (F2), at the candidate check. Games with no ledger are unchanged | `spec/functional/base.py` (`earlier`); `spec/logical/components.py` (`intake`); `spec/functional/examples/{letters,traceability,sensing}.py`; `spec/logical/examples/traceability.py` | the item 3 rows |
| 3 | as 2 | red rows, port for port | — | `tests/logical/test_logical_example_letters.py`: a letters `write` of object(), NaN, inf, a value 65 deep and a cyclic list is a malformed draft in both layers, with the same values on every port and the same stores. `tests/logical/test_logical_draft_form.py`: tank `open_valve` with an outflow of inf, and `start` with a deadline 3000 deep, are malformed drafts at intake |
| 5 | C-B5.6 | `keyed(p)`: whether the parameters are a mapping whose keys are all text. A walk of its keys that raises counts as not keyed. `earlier` refuses parameters that are not keyed, and so does `_unfit` for a candidate | `spec/functional/base.py` (`keyed`, `earlier`); `spec/logical/oracles.py` (`_unfit`) | `test_logical_draft_form.py`: a `Mapping` whose one key is `['k']` is a malformed draft at every intake of both layers and at the candidate check |
| 6 | C-B5.6 | `_unfit` refuses a candidate whose identity is neither text nor none, in the same check as its action and case | `spec/logical/oracles.py` (`_unfit`) | `test_logical_draft_form.py`: a candidate whose identity is object() |
| 7 | — | line 4 of the module docstring reflowed to the width around it | `tests/logical/test_logical_draft_form.py` | — |
| 9 | — | `BROKEN` is now one binding, `type("Broken", (Mapping,), {...})`, wrapped by ruff | `tests/logical/test_logical_example_traceability.py` | — |

Red: with the new tests written and before the spec change, 25 of 423 failed in the three touched test files.
- 5 raised `TypeError: unhashable type: 'list'` at `set(params)`.
- Three kinds of raise came out of Log's hash: `TypeError` (no canonical form), `ValueError` (NaN, inf) and `RecursionError` (a cyclic list).
- These were admitted: the 65-deep write, both tank drafts, the candidate whose identity is not text, and 11 intakes, whose verdict was something other than malformed draft.
- One failed because `loggable` did not exist yet.

Green: 423 passed in those files. The targeted tests gave 1212 passed: every functional and logical example test, the draft-form test, `test_logical_components.py`, `test_logical_fa1_expected_metric.py`, `test_logical_placement.py`, `test_contract_shapes.py`, `test_contract_couplings.py`, `test_examples_anchors.py`, the vocabulary tests, `test_unique_test_basenames.py` and `test_functional_base.py`. The physical example and contract example tests gave 220 passed and 14 xfailed. `ruff format --check` and `ruff check` are clean.

## The check sits in `earlier`, with `logs=`

The brief placed the check in each intake's parameter branch. It sits in the base's `earlier` instead, for two reasons. First, the intake branch would have added two lines to `spec/logical/components.py` and moved about twelve anchors in five examples records: those into `role_check`, `state_check`, `metric_evaluation` and `advance`. Second, one check in one place runs in one order in both layers.

That brings one ordering change. In a game with a ledger, the form check, Log's hash included, now runs before the undeclared-action and parameter-name checks, and, in every game, so does the check on parameters whose keys are not all text or whose entries cannot be read. An undeclared action with parameters Log cannot hash is therefore a malformed draft, not an undeclared action. The change is the same in both layers.

## Anchors moved

`spec/functional/base.py` grows by 29 lines: 2 in `earlier` and 27 after `_dump`, where `keyed` and `loggable` sit. `settle` is untouched. The anchors after them were moved in the Q7 rows of `notes/mission-3/examples/README.md` and `notes/mission-3/examples/tender.md`: `entry` 777 to 806, `intact` 838 to 867 and `check_chain` 863 to 892.

## What the scratch sweep found

A sweep outside the repository ran before the fix and again after it.
- **Logical layer:** every example declaration that takes no arguments (16), on a generic emulated rig. Each of 8 values went into every draft field: object(), NaN, inf, -inf, 70 deep, 3000 deep, a cyclic list, and a list key. Each ran as two moves, one by an actor holding every role and one refused at the role check. The candidate path ran too, with `consider` added to every game with a metric.
- **Functional layer:** the six rigs, over the same values and fields.

Besides the brief's letters and tank, the sweep found two more escapes, both fixed here.
- **placement.audit_trail** logs its moves and raised the same way. It is covered by the logical intake's check.
- **The candidate path** raised in games with a ledger, because the execute's own parameters hold the candidate and are logged. It is covered by the same check.

After the fix, nothing raised in either layer. In a game with a ledger, one value is still admitted: a mapping with a list key nested inside a parameter's value. Log can hash that, since `canonical` handles any key, so it is not an escape.

An intake comparison across the six paired games found a port disagreement, fixed here. At first only letters and traceability passed `logs=True` in the functional layer. The logical sensing refused as a malformed draft, in 18 cases, a draft the functional sensing refused as an undeclared action. The functional sensing intake now passes `logs=True` as well, since its rig has a ledger pipeline. With that there are 0 disagreements.

## Which examples log moves

| Example | Logical | Functional |
|---|---|---|
| letters | logs moves | logs moves (ledger pipeline) |
| traceability | logs moves | logs moves (ledger pipeline) |
| sensing | logs moves | logs moves (ledger pipeline); its intake refuses any parameters |
| tank | logs moves | — |
| placement.audit_trail | logs moves | — |
| minimal, game, eligibility | no ledger: unchanged | no ledger: unchanged |
| tuning; placement's budget, concerns, corroboration, deadline, four_eyes, quality and quarantine | no ledger: unchanged | — |

## Judgement calls

| Call | Reason |
|---|---|
| The check sits in `earlier`, with `logs=` | See the section above: the anchors, and one check in one order in both layers |
| `keyed` is public in the base | Both `earlier` and the candidate check use it, so the two cannot drift |
| A walk of the keys that raises counts as not keyed (`except Exception`) | A mapping's own iteration may raise anything. The rule is the one `_order` already follows in traceability |
| The logical traceability's `valid=_logged` is dropped | The base refuses the same drafts for every game with a ledger: at intake, and, from review round 1 (F2), at the candidate check in `_unfit`. So a second check would say nothing new |

## Review round 1

Review of `1108c2325`: pass with fixes, two of them blocking. Fixed in one commit, finished Thu 31 Dec 2026 at 20:26. 17 added hand lines in this round (spec 4, tests 13).

| Finding | Fix | Test |
|---|---|---|
| F1 (blocking): `loggable` caught only TypeError, ValueError and RecursionError. A mapping whose `__getitem__` raised anything else (KeyError, ZeroDivisionError) still raised out of resolve in every game with a ledger | `loggable` catches any exception (`except Exception`, with the reason), as `keyed` does. `base.py`'s line count is unchanged, so no anchor moves | `test_a_draft_that_log_cannot_hash_is_a_malformed_draft_on_both_bindings`: a new row, a mapping whose `__getitem__` raises, is a malformed draft in both layers. Red: `ZeroDivisionError` out of resolve |
| F2 (blocking, a regression from dropping `valid=_logged`): the candidate check no longer refused a candidate Log cannot hash in traceability; `Act("record", "c1", {"evidence": nan})` was admitted | `_unfit` refuses a candidate whose parameters are not keyed, or, in a game with a ledger, not loggable, so the candidate check matches intake | `test_a_candidate_log_cannot_hash_in_a_game_that_logs_its_moves_is_a_malformed_draft`. Red: `None`, not `("malformed draft", "record")` |
| F3: the ordering note left out the keys check | The note now says that, in every game, a check on parameters whose keys are not all text also runs before the name checks | — |

Red: 2 of 252 failed in the two touched test files. Green: 252 passed. The targeted tests gave 1374 passed and 14 xfailed: every functional, logical and physical example test, the contract example tests, the draft-form test, `test_logical_components.py`, `test_logical_fa1_expected_metric.py`, `test_logical_placement.py`, `test_examples_anchors.py`, the vocabulary tests, `test_unique_test_basenames.py` and `test_functional_base.py`. `ruff format --check` and `ruff check` are clean.

No private source opened.
