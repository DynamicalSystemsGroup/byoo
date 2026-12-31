# WP31-U4h: trace of a functional metric over the unknown mark

WP31-U4g changed the logical layer so that a metric whose input values hold the unknown mark is not measured. Such a metric reads as cannot be determined, with the mark's reason. This unit makes the same change in the functional layer, which U4g's 60-line cap left out. Basis: the ACE's call of Thu 31 Dec 2026, 16:04 in `work-packages/WP31-decisions.md`, part (2), and his approval of U4h. Contract: C-P2.6. Part A came to 53 added hand lines in `spec/` and `tests/`. WP31-U4d's review findings F1 to F4 would bring the total to about 77. The ACE's call folds them in only if the total stays under 60, so all four go to WP31-U4i (see below).

| Clause | Change | Where | Basis | Test |
|---|---|---|---|---|
| C-P2.6 | `unknown_input` gives the first unknown mark among a metric's input values, by case and then by fact in sorted order, else none. It uses the same order as the logical `oracles.unknown`. It sits beside `unknown_reason`, at the end of the module, so no anchor into the module moves. | `spec/functional/base.py` | 16:04 (2) | `test_the_first_unknown_mark_among_a_metrics_input_values_is_by_case_then_fact` |
| C-P2.6 | Oracle calls does not call a measure whose input values hold the mark. The measure's output is the mark, as in U4g's logical oracle calls. | `spec/functional/examples/traceability.py` (`Office.oracle_calls`), `spec/functional/examples/eligibility.py` (`Board.oracle_calls`) | 16:04 (2) | `test_a_metric_over_an_unknown_fact_is_not_measured_and_reads_cannot_be_determined` in both examples' tests: a measure that is called fails the test |
| C-P2.6 | cond_i does not read an output that is the mark. The metric is refused as cannot be determined, with the mark's reason in `reasons` under the metric's name. This gives the same ruling as U4g's `metrics_of`, on the metrics port for the assessment and on the estimate port for a rule's action. | `spec/functional/examples/traceability.py` (`_cond`), `spec/functional/examples/eligibility.py` (`_cond`) | 16:04 (2) | the same tests; traceability checks both ports |

## Not done: into WP31-U4i

| Item | Size | Note |
|---|---|---|
| F1: the observation-side shape mirror in the functional traceability state check, and a comparison script whose x0 stores none as evidence (open, then submit) | about 18 lines (spec 6, tests 12) | Checked on this branch with a scratch script that was not committed. Open then submit raises `TypeError: argument of type 'NoneType' is not iterable` in the functional state check. An assessment (`a_y`) over the same x0 raises the same TypeError in `untraced`. So the measure over a misshapen input also needs a reading, in both layers. The logical half of that edits `components.oracle_calls`, which U4g also edits. |
| F2: a functional test of `Office.observation`'s fallback for `("c1", "attestation")` over an empty world | about 6 lines (tests) | |
| F3: the note on rows 22 and 23 of `work-packages/WP31-U4d-trace.md` | no lines in `spec/` or `tests/` | Held back with the others, because the ACE's call is all or none. |
| F4: the `Ruling.reasons` docstring clause on a move's value of the wrong shape (C-K2.3) | 1 line (spec) | |

## Judgement calls

| Call | Reason |
|---|---|
| The tests plant the mark in the questions and do not drive it through a sensor | No example's sensor can give the mark to a metric's input. Traceability's metrics read requirements and evidence, and eligibility's reads draft, released and cases. Each sensor reads every one of these, when absent, as its declared "no record" value (U4d). |
| Game and letters are unchanged | Their sensors index the world directly and never give the mark. |
| No comparison test against the logical layer for a metric over the mark | The logical half (U4g) is not merged into this branch. Here, the logical oracle calls still call the measure. Once both are on `dev`, the comparison could be one more traceability script with the mark planted. |
| The functional ruling copies the logical one (kinds, names and `reasons` keyed by the metric's name) | `decide` already carries a metrics refusal and its reasons into the decision, so the two layers' ports agree once U4g merges. |
