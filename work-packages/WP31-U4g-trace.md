# WP31-U4g: trace of a metric and a forecast over the unknown mark

WP31-U4e found a defect, and this unit fixes it in the logical layer. A metric whose input values held the unknown mark was still measured. The fishery's measure did arithmetic on the mark and raised a TypeError that escaped oracle calls. A forecast over a state holding the mark was also called, and its guard was cannot be determined with a TypeError as its reason instead of the mark's. C-P2.6 asks for cannot be determined with the mark's reason in both cases. Basis: the ACE's call of Thu 31 Dec 2026, 16:04 in `work-packages/WP31-decisions.md`, part (2), and his call of 16:07 in `work-packages/WP30-decisions.md` on the forecast. Built Thu 31 Dec 2026, 16:10 to 16:18.

| Clause | Change | Where | Basis | Test |
|---|---|---|---|---|
| C-P2.6 | `oracles.unknown` gives the first unknown mark among a metric's input values, by case and then by fact in sorted order. Oracle calls does not call a measure whose input values hold the mark: the measure's output is the mark. | `spec/logical/oracles.py`, `spec/logical/components.py` (`oracle_calls`) | 16:04 (2) | `test_a_metric_over_an_unknown_fact_is_not_measured_and_reads_cannot_be_determined_with_the_marks_reason` |
| C-P2.6 | `metrics_of` does not apply cond_i to an output that is the mark. The metric is refused as cannot be determined, with the mark's reason in `reasons` under the metric's name, as a guard is. The assessment and the estimate both go through `metrics_of`. | `spec/logical/oracles.py` | 16:04 (2) | the same test: catch and quota both marked, the measure not called, `overcatch` cannot be determined with the catch's reason |
| C-P2.6 | In `state_check`, before the forecast is called, a fact of the case's state that holds the mark (the first in sorted order) raises `Unreadable` with the mark's reason. The guard is then cannot be determined with that reason, and a SHOULD warns. | `spec/logical/components.py` (`state_check`) | 16:07 | `test_a_forecast_over_an_unknown_fact_is_not_called_and_its_guard_warns_with_the_marks_reason` |
| — | The examples' anchors into `spec/logical/components.py` and `spec/logical/oracles.py` follow the lines this unit moved, and each still points at the same source line. | `notes/mission-3/examples/` | the anchors check | `tests/scripts/test_examples_anchors.py` |

## Not done: the functional layer

The 60-line cap was reached at 59 hand lines in `spec/` and `tests/`, so the functional layer's half of item 1 is not built. In the functional layer, each example has its own `measure_inputs`, `oracle_calls` and `metric_evaluation`: game, letters, eligibility and traceability. None of them is given the mark on `dev`. Only WP31-U4d's sensors give it, in sensing, eligibility and traceability, and sensing has no metric. The shared helper belongs in `spec/functional/base.py`, next to the `unknown_reason` that U4d adds, and this unit may not edit that file. The remainder is therefore one unit after U4d merges. It adds a base helper for the first mark among a metric's inputs, and the eligibility and traceability examples' oracle calls and cond_i use it, so that both layers agree. It is about 30 lines with its tests.

## Judgement calls

| Call | Reason |
|---|---|
| The check sits in oracle calls and `metrics_of`, not in `measure_inputs` | Measure inputs only builds the questions, and the measure is called in oracle calls, so skipping it there is what keeps the metric's function from being called. A mark carried as the raw output lets metric evaluation give the reading without a new port. |
| The reading is a refusal on `metrics` (or `estimate`) of the kind cannot be determined, named for the metric, with the reason in `reasons` | It is the existing path for a malformed measure output, and decide already carries a metrics refusal and its reasons into the decision. |
| The expected-metric execute's `metric_process` is unchanged | It is the execute's process hook, outside the assessment and the rule's estimate that 16:04 (2) names. Its interpret hook would need its own reading of the mark. |
| A rig that binds its own oracle calls in place of `components.oracle_calls` still calls its measures | The rig fills the bound slot. `metrics_of` still reads a mark that such a rig passes through as cannot be determined. |
