# WP31-U4j: trace of an inform-only rule over an estimate with no value

C-K4.7 says that under inform only the estimate is shown and never refuses. On `dev`, an estimate with no value still refused under inform only, whether a metric input was unknown (after WP31-U4g) or a measure output was malformed. This unit fixes that defect in both layers. Under inform only, an estimate with no value now warns with each of its kinds and names and keeps its reasons, as a SHOULD guard that cannot be determined warns. In the logical layer the binding's handler (C-B5.24) is asked for each kind, as it is for such a guard, and the move is refused only if the handler refuses or holds it. Every other form is unchanged. Basis: the ACE's call of Thu 31 Dec 2026, 16:28 in `work-packages/WP31-decisions.md` (inform only), and his answer "Warn, as written". Built Thu 31 Dec 2026, finished at 16:53. Exactly 60 added hand lines in `spec/` and `tests/` (spec 21, tests 39), at the cap.

| Clause | Change | Where | Basis | Test |
|---|---|---|---|---|
| C-K4.7, C-B5.24 | The rule check takes the binding's handler. Under inform only, an estimate refused for any kind (cannot be determined, malformed measure output) is read kind by kind as a SHOULD guard that cannot be determined: the handler is asked `(move, ("SHOULD", metric name), reason)`, and `undetermined_guard` gives the refusal or the warning. With no handler, each kind warns. The verdict keeps the estimate's reasons. `filling` passes its handler to the rule check, as it does to the state check, so the resolution and the listing both ask it. | `spec/logical/components.py` (`rule_check`, `filling`) | 16:28 | `test_an_inform_only_estimate_with_no_value_asks_the_bindings_handler` (a handler that refuses: refused, keeping the estimate's kind; one that allows: allowed, with no warning; the handler is asked once, with the metric's name and the reason) |
| C-K4.7 | `informed` gives an inform-only rule's verdict on an estimate with no value: allowed, warning with each kind and name, with the estimate's reasons. It is appended at the end of the module, so no anchor into it moves. | `spec/functional/base.py` | 16:28 | the comparison tests below |
| C-K4.7 | Each example's rule check, under inform only, gives `informed(est)` for an estimate with no value. The functional layer has no handler, so its verdict is the logical layer's with no handler. | `spec/functional/examples/traceability.py`, `letters.py`, `eligibility.py` (`rule_check`) | 16:28 | `test_an_inform_only_rule_warns_on_an_estimate_with_no_value_and_the_move_goes_on`, below, for traceability; the two widened comparison tests, below, for letters and eligibility |
| C-K4.7, C-P2.6 | Traceability, both layers driven over open then record (record is inform only), compared on every port. With the unknown mark stored as the evidence record, the sensor gives it, the measures are not called, and record is admitted. Its warnings are cannot be determined on both metrics, with the mark's reason, and the evidence is written. With a malformed shortfall output, record is admitted with a warning of malformed measure output on shortfall. | `tests/logical/test_logical_example_traceability.py` | 16:28 | red on `dev` (both cases refused at the rule check); green here |
| C-K4.7 | Eligibility's and letters' comparison tests over malformed measure outputs also run under an inform-only rule (eligibility's amend, letters' open). Both layers are compared on every port, so the functional examples' change must match the logical one. | `tests/logical/test_logical_example_eligibility.py`, `tests/logical/test_logical_example_letters.py` | 16:28 | green on `dev` (both layers refused alike). With the logical change and without the two examples' lines, 6 cases fail; green with both |
| — | The examples' anchor into `advance` in `spec/logical/components.py` follows the nine lines the rule check gained (617 to 626) and still points at the same source line. | `notes/mission-3/examples/README.md`, `notes/mission-3/examples/dock_gate.md` | the anchors check | `tests/scripts/test_examples_anchors.py` |

## Pins turned

| Pin | Before | After | Why |
|---|---|---|---|
| `tests/logical/test_logical_example_traceability.py::test_other_measures_give_the_same_values_on_every_port`, ids `[a malformed output-measurements]`, `[a malformed output-to closed and measured]` and `[a malformed output-no change, then measurement]` | Both layers refused record and attest (inform only) as malformed measure output | Both admit them with that warning, and the scripts run on | C-K4.7. The test compares the layers only, so its text is unchanged |
| `tests/logical/test_logical_example_eligibility.py::test_malformed_measure_outputs_refuse_the_same_way` | Ran under the elementwise rule only | Renamed `..._read_the_same_way` and also run under inform only, where it warns | Under inform only the outputs no longer refuse, so the old name is wrong. WP20's id lists are historical and stay as they are |
| `tests/logical/test_logical_example_letters.py::test_malformed_measure_outputs_refuse_the_same_way` | Ran under the default rules only | Renamed `..._read_the_same_way` and also run with an inform-only rule on open | as above |

No pin asserted a refusal under inform only in so many words. The 16:28 call expected one that refuses a malformed output under inform only. That is the traceability comparison above, which pinned it only by agreement between the layers.

## Not done: split

| Item | Size | Note |
|---|---|---|
| A measure that raises, under inform only: warns with its reason (code failure), the handler is asked, and the move goes on | about 20 lines (spec about 8, tests about 12) | Neither layer has a code-failure path for a measure today. A measure that raises escapes the resolution as its exception in both layers. This was checked on this branch with a scratch script that was not committed: traceability's record over a measure raising RuntimeError raises RuntimeError in both the functional and the logical resolution. The refusal has to be made where the measure is called: `components.oracle_calls` and `oracles.metric_process` in the logical layer, and each example's `oracle_calls` in the functional layer. The brief gives those functions to WP31-U4i, which is changing them now, so this item waits for U4i to merge. Once a measure's raise reads as a code-failure refusal of the estimate, the rule check here already warns on it under inform only, since it reads any kind. Under every other form it refuses as code failure (C-B5.10), which is new behaviour: today the resolution raises |
| A functional test of the three examples' rule check over a planted estimate with no value | about 12 lines (tests) | It was written and then dropped to stay under the cap. The comparison tests cover the same lines |

## Judgement calls

| Call | Reason |
|---|---|
| The mark is planted as a stored record (`("c1", "evidence"): (mark, 1)` in the world), not in the questions | A full resolution in both layers needs the mark to come through the sensor. Both sensors pass a stored value as is, so it reaches measure inputs and the skip that WP31-U4g and U4h added, which is the path an unknown input takes. U4g's and U4h's tests plant it in the questions because they test one block. |
| The handler is asked with `("SHOULD", metric name)` | Under inform only the estimate is to be treated as a SHOULD guard. The handler's signature names a guard, and the metric is what is undetermined, so its name stands in the guard's place. |
| A handler that refuses or holds keeps the estimate's own kind (cannot be determined, or malformed measure output), not cannot be determined for all | The decision should say what failed. `undetermined_guard` decides only whether the kind refuses or warns. |
| The handler is asked for a malformed measure output too | This departs from C-B5.9, where a coupling's failure (malformed answer, code failure) under a SHOULD warns and asks no handler (C-P2.5, C-K7.5). The ACE's call at 16:28 asks the handler for every kind of an estimate with no value. |
| An allowed verdict over an estimate with no value carries no reads | The estimate has no value, so nothing was relied on for it. The state check's reads still go to the stale test. |
| The expected-metric execute is unchanged | Its answer is an oracle result, not a decision (I-1). A candidate with no estimate still shows its refusal in its row, under any form. |
| Game's rule check is unchanged | It has no inform-only form. |

## Review round (finished at 17:01)

The fresh review gave pass with fixes, with nothing blocking. Fixed in one round:

| Finding | Change | Test |
|---|---|---|
| Nothing tested that the handler reaches the rule check through the board: with `filling` mutated to `rule_check(d)`, every test passed | A test builds traceability through `components.board(..., handler=h)`, with a malformed shortfall measure and a handler that refuses. Record is refused as `("rule check", ("malformed measure output",), ("shortfall",))`, and the handler saw `("SHOULD", "shortfall")`. | `test_a_handler_bound_on_the_board_is_asked_by_the_rule_check_under_inform_only`: red against the mutation (record is admitted), green here |
| The handler's docstrings named the state check only | `filling` says the handler is for the state check and the rule check. The `board` parameter adds :func:`rule_check`, where under an inform-only rule the metric's name stands in the guard's place. | — |
| `Ruling`'s docstring said a warning names a guard | A warning is a kind with the name it concerns: a guard's, or under an inform-only rule a metric's, with the estimate's kind (C-K4.7). `reasons` also holds, by fact, why a value a move gives is of the wrong shape (C-K2.3). | — |
| `UnknownFact`'s docstring, at the coordinator's request | A metric's input value of the wrong declared shape is carried as the mark, with the shape's reason, so its metric cannot be determined (C-K2.3). This describes WP31-U4i's change: it holds on `dev` once U4i merges. | — |
| — | The two docstrings add four lines to `spec/functional/base.py`. Every anchor into that module in `notes/mission-3/examples/` moves down to match, and the board docstring's extra line in `spec/logical/components.py` lies after every anchor there. | `tests/scripts/test_examples_anchors.py` |

The listing row the review suggested is not added. Traceability's two actions under a rule, record and attest, take their written values from their parameters, so a listing row names the rule check as not evaluated and never asks the handler.
