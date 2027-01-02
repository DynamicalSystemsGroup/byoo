# WP31-U4i: trace of a stored value of another shape, and the review findings folded forward

WP31-U4d's review found a defect, F1. A stored evidence record that is not a mapping (none, say, in x₀) made the two layers disagree. The functional state check raised a TypeError in `all_evidenced`, where the logical state check read the guard as cannot be determined, naming the shape. The assessment over such a record raised the same TypeError in `untraced`, in both layers. This unit fixes both readings, adds F2's test, and makes the record corrections F3, G1 and G2. Basis: the ACE's call of Thu 31 Dec 2026, 16:22 in `work-packages/WP31-decisions.md` (F1 to F4 into U4h or U4i), with 15:48 and 16:04 (2). Contracts: C-K2.3, C-P2.6. Built to Thu 31 Dec 2026, 16:52. The 60-line cap was reached at exactly 60 added lines in `spec/` and `tests/` with F1 and F2. H1, H3, F4 and H2 are not done (see below).

| Clause | Change | Where | Basis | Test |
|---|---|---|---|---|
| C-K2.3 | The functional state check reads the observation through `_seen`, so an evidence record of another shape is read as the mark. Its reason is the logical one ("the observation gives 'evidence' a value of the shape NoneType, not Mapping"). Each guard over it is then cannot be determined, with that reason in `reasons` under the guard's name, as sensing and eligibility read the mark (`unknown_reason`). A MUST refuses and a SHOULD warns. The move's own shape check and the observation's now share one `_misfit`. | `spec/functional/examples/traceability.py` (`Trace.state_check`, `_misfit`, `_seen`) | 16:22 (F1) | `test_a_stored_evidence_record_of_another_shape_reads_cannot_be_determined_with_its_reason` |
| C-K2.3, C-P2.6 | The metrics' input values are built through the same `_seen`, so the measure is not called (U4h's skip in `Office.oracle_calls`). Both metrics are cannot be determined, with the shape's reason. | `spec/functional/examples/traceability.py` (`Trace.measure_inputs`) | 16:22 (F1) | the same test, on the assessment |
| C-K2.3, C-P2.6 | `questions_for` builds the metrics' input values through `_fit`. An observed value of the wrong declared shape becomes the mark, carrying `_misfit`'s reason, so U4g's skip (`unknown`) stops its measure in both `components.oracle_calls` and `metric_process`. `metrics_of` then reads the metric as cannot be determined with that reason. `_fit` sits at the end of the module, so no anchor moves. | `spec/logical/oracles.py` (`questions_for`, `_fit`) | 16:22 (F1) | `test_a_stored_evidence_record_of_another_shape_gives_the_same_value_on_every_port`: x₀ stores none as evidence, then open, submit and `a_y` |
| C-P2.6 | A test of the adapters' fallback. An `Office` whose trace reads `("c1", "attestation")` over an empty world gives the mark ("an unknown fact: no record of 'attestation'") with token 0. | `tests/functional/test_example_traceability.py` | 16:22 (F2) | `test_a_read_of_a_fact_the_adapters_hold_no_record_of_and_give_no_meaning_is_the_mark` |
| — | F3: rows 22 and 23 of WP31-U4d's trace note that requirements' None test was restored in the review round. G1: the "Not done" paragraph of WP31-U4g's trace names the remainder as WP31-U4h. G2: its forecast judgement row says that a MUST refuses and a SHOULD warns. | `work-packages/WP31-U4d-trace.md`, `work-packages/WP31-U4g-trace.md` | 16:22 (F3); U4g's delta review | none (records) |

Red on `dev` (`501dd3746`): both F1 tests fail with `TypeError: argument of type 'NoneType' is not iterable` at `all_evidenced`. With only the functional half built, the comparison still fails with the same TypeError in the logical `untraced`. F2's test passes on `dev`, as a test of behaviour WP31-U4d already built.

## Not done: into a next unit

| Item | Size | Note |
|---|---|---|
| H1: the logical `unknown`'s body becomes `return ex.unknown_input(inputs)` | 3 added, 3 removed | The docstring takes a second line ("the functional ``unknown_input``"), so no anchor moves. |
| H3: the eligibility metric test asserts kinds, names and reasons | 5 added, 1 removed | ruff formats the one assertion over five lines. |
| F4: the clause in `Ruling`'s docstring on `reasons` by fact, for a move's value of the wrong shape (C-K2.3) | 4 added, 3 removed | The paragraph grows by one line, so the 15 anchors into `spec/functional/base.py` in `notes/mission-3/examples/` (README, fishery, dock gate, tender) move down by one. |
| H2: eligibility's `_cond` docstring in traceability's two-line form | 2 added, 1 removed | |

## Judgement calls

| Call | Reason |
|---|---|
| The logical check sits in `questions_for`, not in `components.oracle_calls` or `metric_process` | Those two do not see the declaration, so they cannot know the declared shape. The examples build `oracle_calls` from the measures alone. `questions_for` holds the declaration and builds the input values for both paths, the metric's and the expected metric's execute, so the skip still happens at U4g's two places. The questions port then holds the same values in both layers, and the comparison checks that. |
| A value of the wrong shape is carried as the mark, with the shape's reason | A mark carried in the raw output is the path U4g's metric evaluation already reads as cannot be determined, with no new port. A guard already reads the two alike (`_read_value`, C-P2.6 and C-K2.3). |
| `_fit` imports `_misfit` from `components` inside the function | `components` imports `oracles`, so an import at the top of the module would be circular. Moving `_misfit` would move the anchors into `components`. |
| A stored mark stays the mark: `_fit` and `_seen` leave it as it is, and do not give it a shape reason | The logical `_read_value` tests for the mark before the shape, and both layers keep that order. |
| The functional move check stays strict, so a move that gives the mark as evidence is refused as of another shape | The logical `_misfit` on a move does the same. |
| The comparison runs the default variant only, and F2's test has no docstring | These keep the unit within the cap. Under the other variants, open, submit and `a_y` take the same path. |
