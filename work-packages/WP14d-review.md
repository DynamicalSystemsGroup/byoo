# WP14d review: the logical architecture candidate

| | |
|---|---|
| **Scope of work** | `work-packages/WP14d-scope-of-work.md` (G, D, R and I ids are the scope's) |
| **Scope approval verified** | The chief engineer's verbal approval of the WP14d scope, with the acceptance of WP14c, recorded with its time in `work-packages/WP14d-decisions.md`, the row of Sat 26 Dec 2026, 21:21 (the scope at 98c57ebc; FA-1, the Agent's defaults and the provenance items with it) |
| **Work reviewed** | `dev`, aeaa73c2 (the driver log of 22:17 after the approval) to c70d97b0 (the head below), 46 commits (the first 26, to cbad1d94, were the package as first reviewed; the other 20 are the extra review round's fixes, "Reviews and rework"): `notes/mission-2/logical/`, `spec/logical/`, `tests/logical/`, the cross-step figure fix in `spec/functional/` (D-6), and the records (below, "Non-goals and scope") |
| **Supervisor (accepts)** | mzargham (the chief engineer) |
| **Acceptance record** | His verbal acceptance, quoted with its time in `WP14d-decisions.md`. It closes the logical part of M5 |

**Head.** c70d97b0 (`git rev-parse --short HEAD` in the review worktree, `dev` plus all the extra round's fixes, 27 Dec 2026, 01:14, clean tree before this report's own edits). Every check below was run on that tree. This report is committed after it, so the PM re-states the head, and re-runs the checks, at the end (R-15 is a placeholder, below).

**Checks run for this report (27 Dec 2026, 01:13 to 01:18, `TZ=America/New_York date`).**

- `uv run --frozen pytest -q tests/logical`: 1119 passed in 13.57s.
- `PYTHONPATH=spec uv run --frozen python -m logical.requirements --check`, `-m logical.glossary --check` and `-m logical.figures --check`: each exit 0. `PYTHONPATH=spec uv run --frozen python -m functional.figures --check`: exit 0.
- `uv run --frozen ruff format --check .` (it checks the python blocks in the Markdown too): 1126 files already formatted. `uv run --frozen ruff check .`: all checks passed.
- `uv run --frozen --all-packages pytest -q tests/records tests/guide`: 839 passed, 3 skipped.
- `git diff aeaa73c2..HEAD -- pyproject.toml uv.lock`: empty. `git diff --name-only aeaa73c2..HEAD -- src`: empty.
- A scripted check of `notes/mission-2/logical/README.md`: 56 `file::test` citations, none missing from `tests/logical/`.

The full check and Linux CI are R-15's, owed on the final head.

Paths below are under `notes/mission-2/logical/` unless they say otherwise.

## Deliverables

| ID | Verdict | Evidence |
|---|---|---|
| D-1 | met | `board.md` (244 lines): each of the twenty blocks classified once as soldered, a base component or a slot of a named kind, with the declarations that drive it; section 5 is what a user fills. `test_logical_core.py::test_every_block_is_classified_exactly_once` and `test_each_classification_is_consistent_with_the_blocks_tier` |
| D-2 | met | `boundaries.md` (333 lines): the four boundaries (sections 2 to 5), every bound block, port and store at one boundary (section 6: 8 bound blocks, 27 ports, 6 stores, 41 items), the 14 rows of spec 7.3 and the two named open items settled or listed (section 7: twelve settled, two physical, none open; the logical data model of the listing rows and findings at row 9), the physical-level items P-1 to P-4 (section 7, from the extra round) and 10 flagged items (section 8) |
| D-3 | met | `crew-stations.md` (451 lines): the seats, their knobs, instruments and procedures, executes, the loop through the crew, simulator and flight. `test_logical_seats.py::test_the_generated_seat_tables_equal_the_records_tables_for_the_five_examples` |
| D-4 | met | `spec/logical/`: the board's components (`components.py`, `step.py`, `declarations.py`), the binding seam and emulated world (`binding.py`, `clock.py`), the processors and listing (`processors.py`, `listing.py`, which reads through `apart`), the seat and figure generators (`seats.py`, `figures.py`), the slot checker (`slots.py`), and nine reduced examples in `examples/` (minimal, letters, eligibility, traceability, game, sensing, tank, placement, tuning) |
| D-5 | met | `tests/logical/`: 23 test modules, `conftest.py` and one helper module (`logical_listing_helpers.py`), 1119 tests passed |
| D-6 | met | `figures/`: `stage-view.mmd`, `loop.mmd`, `gds-spec.mmd` and six seat views (eligibility, game, letters, sensing, traceability, tuning), 9 files, regenerated unchanged by `logical.figures --check` (exit 0). The functional step figures' cross-step wires are drawn from a previous-step group (`notes/mission-2/functional/figures/{step,minimal-step,influence}.mmd`; `functional.figures --check` exit 0). The ACE looked at the rendered figures (driver log, 23:23). Counted from the files: the stage view and the loop view have no self-edge; the gds-viz figure has 2 of 48 edges that join a node to itself (see "Notes for D-9") |
| D-7 | met | `requirements.yaml` and `requirements.md`: 54 requirements (LR-1 to LR-49, with the split ids LR-3a/b, 5a/b, 6a/b/c, 31a/b), 52 tested and 2 by inspection (LR-6c and LR-39), counted from `requirements.yaml`; `glossary.yaml` and `glossary.md`: 49 terms. Both `--check` commands exit 0 |
| D-8 | met | `README.md`: 44 rows of the case table, from 17:27 to 23:28, each with its record, requirement, code, test and figure, a section on the rows that quote but are not his direction, and a gaps section. The scripted citation check, re-run at this head, found 56 of 56 tests present |
| D-9 | this record | `work-packages/WP14d-review.md` |
| D-10 | met | `FA-1.md` (253 lines): the amendment stated (section 1), invariants I-1 to I-5 and the test of each (2; `test_every_test_that_fa1_names_in_any_section_exists` checks the names), what it amends in spec sections and FRs (3), new wires, types and declarations (4), terms (5), flagged F-1 to F-11, each marked with its state (6) and the decisions taken in implementation (7) |
| D-11 | met | `placement.md` (368 lines) and `spec/logical/examples/placement.py`; `test_logical_placement.py` (17 tests cited by LR-44) |

## Requirements

| ID | Verdict | Evidence |
|---|---|---|
| R-1 | met | `test_logical_core.py::test_every_block_is_classified_exactly_once`, `test_each_classification_is_consistent_with_the_blocks_tier`, `test_the_boards_kinds_are_the_expected_ones_block_by_block` (LR-1, LR-2, LR-4) |
| R-2 | met | `test_the_reduced_class_gives_the_same_value_on_every_port_at_every_step` in each of the five example modules (LR-3a, LR-3b), `test_outside_change_and_silent_systems_give_the_same_values`, `test_the_reduced_binding_reduces_to_the_same_blocks_as_the_functional_one`. The price is eight board configuration options (see "Proposed record revisions") |
| R-3 | met | `test_logical_slots.py::test_the_reduced_example_is_clean`, `test_each_way_round_the_rule_is_caught`, `test_a_function_passed_to_a_declaration_or_in_a_table_is_a_slot`; `test_logical_example_sensing.py::test_the_anomaly_is_handled_by_declarations_alone` (LR-2, LR-5a, LR-5b) |
| R-4 | met | Tests: `test_logical_core.py::test_the_step_has_exactly_the_functional_blocks`, `test_the_wires_are_the_functional_ones_plus_w54_and_w55_and_w25_w26_uncoupled`, `test_the_types_are_the_functional_ones_plus_the_new_and_the_widened`, `test_the_fa1_step_passes_gds_core`. Reviewer: LR-6c (inspection) was read by R1 (D-1 to D-3), and R10 read the whole package against the functional spec, FA-1 and the decisions (`WP14d-decisions.md`, 00:10: good enough). The F-label items flagged and ruled are in the section below |
| R-5 | met | `test_every_bound_block_port_and_store_is_at_exactly_one_boundary`, `test_each_bound_block_and_port_is_at_its_own_boundary_and_listing_evaluation_at_operators`, `test_o1_k3_only_request_and_identify_have_a_credential_port_and_nothing_carries_one_out`, `test_o2_the_role_check_reads_no_actor`, `test_o3_c1_w6_nothing_reaches_the_world_from_request_or_command_or_identify`, `test_logical_records.py::test_every_never_crosses_statement_of_the_record_is_mapped_to_a_test_or_an_inspection` (LR-7 to LR-19) |
| R-6 | met | `test_logical_records.py::test_every_hand_off_row_has_one_disposition_settled_or_physical_with_a_reason`, `test_the_physical_rows_are_the_link_of_an_entry_and_the_schema_version_and_none_is_left_open`; `boundaries.md` section 7: 14 rows, twelve settled, two physical, none open; the physical-level list is carried below. A fresh reviewer's read is R10's |
| R-7 | met | `test_logical_seats.py::test_the_generated_seat_tables_equal_the_records_tables_for_the_five_examples`, `test_a_declared_rel_replaces_the_default_whole_on_one_action_of_each_of_two_examples`, `test_every_panel_lies_in_the_closed_set_and_the_diagnostics_never_refuse`, `test_the_seat_figure_per_role_bearing_example_regenerates_unchanged` (LR-33 to LR-37) |
| R-8 | met | I-1: `test_logical_core.py::test_o6_w4_k4_no_prediction_reaches_decide_land_or_advance_or_the_world_as_a_measurement`, `test_logical_fa1_invariants.py::test_logical_fa1_no_processed_wire_reaches_decide_land_or_advance`, `test_logical_fa1_a_result_reaches_a_decision_only_through_a_declared_check`; I-2: `test_logical_fa1_a_read_lands_writing_nothing_and_moving_no_case`, `test_logical_fa1_an_execute_never_writes_y_or_the_domain_in_each_reduced_example`; refusal like any action: `test_logical_seats.py::test_a_read_or_execute_not_granted_or_not_afforded_is_refused_like_any_action`; reads return Rel values: `test_logical_seats.py::test_a_granted_read_returns_the_values_of_rel_with_token_source_and_time`; rows carry verdict, warnings and estimate: `test_logical_fa1_listing_rows.py::test_a_row_carries_a_verdict_warnings_and_an_estimate`; recording: `test_logical_fa1_invariants.py::test_logical_fa1_w55_records_the_processed_result_when_named_or_verbose`; the listing leaves every sensor memory as it found it (I-5): `test_logical_fa1_listing_state.py::test_listing_evaluation_leaves_every_sensors_memory_as_it_found_it` (LR-20 to LR-32) |
| R-9 | met | `test_logical_fa1_expected_loss.py::test_logical_fa1_the_estimate_equals_the_steps_own_when_a_rule_is_declared`, `test_logical_fa1_without_a_rule_the_estimate_follows_the_formula_of_spec_2_3`, `test_logical_fa1_considering_one_candidate_returns_its_estimate_alone`, `test_logical_fa1_considering_several_returns_one_finding_per_candidate_in_order`, `test_logical_fa1_a_simulator_bound_run_returns_analysis_data_directly`, `test_logical_fa1_a_long_running_processor_holds_its_job_and_a_later_execute_asks_it` (through a later execute) |
| R-10 | met | `test_logical_binding.py::test_an_examples_sensors_and_actuators_rebind_to_a_second_source_with_the_class_unchanged`, `test_every_battery_binding_is_marked_simulator`, `test_a_sensor_faulted_alone_other_sensors_keep_reading_the_truth`, `test_logical_fa1_crew_loop.py::test_the_emulated_world_drifts_and_departs_by_default_and_a_plant_alone_is_exact`; the seal: `test_logical_binding.py::test_a_simulator_with_its_fillings_replaced_is_refused`. The mark covers bindings made by `bind`; `board()` bindings are the equivalence fittings, outside it (ruling 00:10 (4); LR-40) |
| R-11 | met | `test_logical_figures.py::test_every_block_is_in_exactly_one_stage`, `test_the_stage_graph_is_an_acyclic_chain`, `test_the_rule_check_is_placed_with_the_estimate_it_reads`, `test_verdict_only_wires_are_folded_into_gates`, `test_record_flows_are_folded_into_the_record_stage`, `test_the_figures_regenerate_with_no_difference`, `test_no_stage_view_wire_is_a_self_loop_or_dangles`; `tests/functional/test_functional_figure_cross_wires.py::test_no_self_loop_and_no_dangling_edge`. Looked at once rendered (driver log, 23:23) |
| R-12 | met | `test_the_gds_figure_is_gds_viz_of_the_verified_spec`, `test_the_translation_keeps_every_block_and_wire`, `test_the_fa1_step_passes_gds_core` (LR-6b, LR-48) |
| R-13 | met | `test_logical_requirements_glossary.py::test_every_requirement_traces_to_an_existing_functional_requirement_fa1_or_a_ruling_time`, `test_every_term_is_unique_and_clashes_with_no_functional_term_or_symbol`, `test_a_requirement_marked_tested_names_only_existing_tests`, `test_a_word_shared_with_a_functional_term_is_disambiguated` (LR-49); `test_every_public_declaration_field_is_named_in_the_records` (U24) |
| R-14 | met | `README.md`: 44 case rows from 17:27 on, each carrying a disposition; its gaps section lists none outstanding and two readings for the PM (18:44 has no requirement of its own; R-14 and R-15 are the two `not_covered` entries of `requirements.yaml`); the "uncovered rows" are the process rows marked record only (18:28, 18:41, 18:56, 19:14, 21:17, 21:21) with their reasons. All 56 cited tests exist. R10 ran while U22 was still being written; the extra round's consistency reviewer read the committed README whole at f576c5cc and found every row's home correct but for its minors 2 and 3, fixed in U30 (377f402b; `test_each_section_the_readme_stated_column_cites_exists_in_the_cited_record`, `test_the_readme_rows_on_time_cite_sections_that_speak_of_a_clock_or_of_time`). That closes the fresh-reviewer clause |
| R-15 | pending | R-15: pending: `scripts/check.sh --full` and Linux CI on c70d97b0 (a placeholder: the PM re-states the final head and fills this with that head's two outputs) |
| R-16 | met | `test_logical_fa1_crew_loop.py::test_each_cycle_shows_the_order_interval_read_consider_land_measure`, `test_the_listing_the_operator_reads_is_its_own_the_result_returns_on_reply_and_the_loop_feeds_back`, `test_a_strategy_that_ignores_the_considering_result_does_worse_than_one_that_follows`, `test_the_measured_potential_does_not_rise_when_the_strategy_follows_the_considering_result` (LR-38; LR-39 is by inspection: no block takes or returns a strategy) |
| R-17 | met | `test_logical_time.py::test_the_tank_example_reads_time_and_rates_as_declared_variables_and_afford_a_check_up_after_a_set_time`, `test_every_entry_the_custodian_stores_carries_the_custodians_time_and_is_intact`, `test_byoos_components_and_declarations_import_neither_time_nor_datetime`; `test_logical_binding.py::test_a_clock_read_is_a_sensor_in_iso_8601_and_the_envelope_time_is_the_custodians` (LR-42, LR-43) |
| R-18 | met | `test_logical_placement.py::test_each_placed_policy_is_expressed_by_filling_only_its_named_slots_or_listed_with_its_reason` and the per-policy tests (who verifies and who validates, separation of concerns, four eyes between roles, deadlines and check-ups, a surprising reading corroborated). Person-level separation of duty is listed as inexpressible, with its reason: `test_person_level_separation_of_duty_cannot_be_expressed_one_person_may_hold_both_roles` (17 tests, LR-44) |

## Definition of good enough

| Item | Verdict | Evidence |
|---|---|---|
| D-1 to D-11 exist | met | Above; D-9 is this record |
| R-1 to R-18 hold on a fresh review and the battery | met for R-1 to R-14 and R-16 to R-18 on the battery run for this report (1119 passed), on R10 and on the extra review round; R-15 pending | Above; R10's report (decisions, 00:10) found WP14d at good enough, with one major and minor points, all dispositioned below. Above all, R-2, R-3, R-18 and R-17 hold |
| Every finding is fixed, or ruled out of scope with a reason | met | "Reviews and rework" (R10 and the extra round): nothing is deferred; the items left to the physical level are the architecture's own listed rows, with their reasons |
| The ACE recommends acceptance in D-9 | met, conditional on R-15 | "Recommendation" |

## Definition of good

His reading is whether he recognises the crewed simulator in the board. The evidence for that is in the artefacts: the stage view (`figures/stage-view.mmd`, slots as sockets), the six seat views, the board's section 5 (what a user fills), the placement guide's table, and nine small classes that fill only slots. This record offers the evidence and does not claim the judgement: it is his.

## Reviews and rework

Each unit was reviewed fresh, and fixes went forward into new units. Findings and fixes are taken from the decisions rows and the commit subjects; where the record names no count, none is given. The reviews R1 to R6 have no row of their own in the decisions files, so their findings are known only from the fixes the next commits name, and the pairing of a review with its units follows the board's rows (`work-packages/board.md`) and the commit subjects; it is inferred, not recorded.

| Review | Covered | Found, and where fixed |
|---|---|---|
| R1 (records) | D-10, D-1, D-2, D-3 (U2 to U5) | Fixed before the commit of the records, as 6a557e70 says ("after a fresh review"); the flagged items F-1 to F-10 of `FA-1.md` section 6 and the PM defaults of 21:35 came from the units' reports |
| R2 (core) | The FA-1 step, board tables, base components, minimal example (U6a, U6b) | Fixed forward in U6c (core pins, arcs and nodes, b439948b) and U6d (component fixes and the strengthened slot check, ec24afda) |
| R3 (components) | The components and the slot checker (U6c, U6d) | Fixed in U6d and U8c1 (a stronger slot check, `6a78af2e`) |
| R4 (reductions) | Letters, eligibility, traceability, sensing (U7a, U7b), with D-7 (U15) | Fixed in U8c1 and U8c2: examples' observers honour the declared reads; FA-1 tests and records tightened (6a78af2e). Board configuration options 1 to 7 were first named here |
| R5 (reductions, with the game) | The game reduced (U7c) | The same two units (U8c1, U8c2) |
| R6 (FA-1 part 1 and executes) | Rel_a, reads, the listing, executes, the processor pattern (U8a, U8b) | The calls of 22:29 and 21:35 recorded the F-6 to F-13 flags and their defaults in `FA-1.md` section 7; U8c2 tightened the tests; the security review of `Jobs.ask` found that a deferred job's ticket was collectable across cases, and U8d bound each job to its case (2ed4f207; 23:07 row (1)); unguessable tickets and binding to the actor went to the physical-level list |
| R7 (binding and time) | The binding seam, emulated world, clock sensor, the time stamp of the log (U9, U17) | U18 (fa77bb7a): stores stamped by the custodian (ruling 23:30 (4): the Stamper's entry factory), an unforgeable simulator mark, the binding split in three modules; U17 (1baf9a88) took the clock variable out of the stale test |
| R8 (seats and crew loop) | Seat views, the crew in the loop with a drifting world (U10, U12) | U19 (fa77bb7a): execute validation and the rename of `Hooks.cost` to `latency` (23:30 (3)); `emulated_world` made the default of the battery with `Plant` its exact base (23:30 (1)) |
| R9 (placement, requirements, records) | The tank, the placement guide, the requirements and records (U11, U16, U20) | U20 (fa77bb7a): records, requirements (52 tested) and glossary; the board configuration options ruled as options and listed as the price of R-2 (23:30 (2)); policy versions and the schema version listed for the physical level (23:30 (5)); U21: the worker-cap guard after the CI failures on 6a78af2e and on 1baf9a88 (both `test_every_fan_out_in_the_repository_is_registered`) |
| R10 (the whole package, against R-1 to R-18) | Everything, at the head of 229e3b22 | Good enough, with one major and minor points (00:10). **F-1 (major):** `ClassDecl.sigma_reads` was a board configuration option missing from the records; fixed in U24 (cbad1d94): it joins the options, is a glossary term, and `test_every_public_declaration_field_is_named_in_the_records` now fails if any declaration field goes unnamed. **The others, by ruling (00:10):** items (2) `Hooks.metric`, `Hooks.reads`, `Hooks.latency`, `Condition.y`, `Action.valid` and the `derive` callables are parts of the hooks pattern and of the functional declarations (`FA-1.md` section 4 says so); (3) request and disturbance input are classified in `board.md` F-1 as slots of the provisional kind `unassigned`; (4) the simulator mark's scope; (5) the gds-viz figure's temporal wiring |
| Extra round (the ACE's own: math and control, consistency, code and figures) | Everything, at f576c5cc | Three fresh reviewers, read-only, with probes (ruling 00:30; their notes are in the ACE's scratchpad, `wp14d_extra/`). **1 blocker, 4 majors, about 14 minors, nits.** All fixed forward in units U25 to U31 and re-reviewed per unit (R-U25 to R-U31); each finding, its unit and its evidence are in "The extra review round" below |

Fixes are by unit (all commits are on `dev` before this head; the commit subjects name the unit). One process slip is recorded under "Notes for D-9".

### The extra review round

The reviewers were three fresh readers, each read-only and with probes of their own: math and control (against FA-1's invariants and the functional propositions), consistency (the records, the review and the decisions against each other), and code and figures (the code, the slot checker, the seal, the rendered figures). The ruling of 00:30 records the findings and the order to fix them all before the package goes to him. Reviewer ids are the notes' own (math 1 to 7, code 1 to 10, consistency 1 to 8); the units and evidence are from the commits and the tests named.

| Finding | Fixed in | Evidence |
|---|---|---|
| **Blocker (math 1).** Listing evaluation consumed the sensors' change memory (`Sensor.news`), so with the listing fed the step lost the outside-change events (reproduced by the ACE and by the reviewer's probe): a read changed state, against I-5 and R-2 | U25 (bd94c091) found the cause; U26 and U31 (75c3d702, 1fc5d4af, c70d97b0) fixed it: the simulator's observe carries an `apart` fill, listing reads through it, one fresh copy of the sensors per row, so no row sees another's reads and nothing of the step's own memory moves | `test_logical_fa1_listing_state.py::test_the_listing_fed_step_raises_the_same_events_as_the_step_alone`, `test_listing_evaluation_leaves_every_sensors_memory_as_it_found_it`, `test_every_row_reads_as_the_step_s_own_look_does_whatever_the_rows_before_it`, `test_the_sensing_case_has_news_pending_so_the_memory_check_is_not_vacuous`; `test_logical_binding.py::test_every_simulator_binds_an_observe_with_an_apart_fill`, `test_apart_reads_as_the_fill_does_and_leaves_the_originals_memories_untouched`, `test_apart_does_not_deepcopy_a_clock_source_holding_a_lock`, `test_the_copy_of_a_sensor_has_its_own_memory` |
| **Major (math 2).** Listing rows lacked the step's verdict, warnings and estimate (spec 4.10; FA-1 item 2) | U26 (2cca0c1e), U31: a row carries `verdict`, `warnings` and `estimate`, each the step's own look at the action proposed with no parameter values (G-11); `estimate` is none where the write's values depend on its parameters (tuning's `adjust`, the game's `fix`, the letters' `write`), since a row has no values to forecast | `test_logical_fa1_listing_rows.py::test_a_row_carries_a_verdict_warnings_and_an_estimate`, `test_a_row_s_verdict_is_the_decision_the_real_step_gives_when_the_action_is_proposed`, `test_every_row_the_step_does_not_refuse_at_intake_gives_the_steps_decision`, `test_an_estimate_equals_the_value_of_the_processors_queries_and_estimate`, `test_a_write_whose_values_come_from_its_parameters_has_no_estimate_on_its_row`; the record: `boundaries.md` row 9 |
| **Major (math 3).** Clock guards lie outside Proposition 3 since U17 took the clock out of the stale test, unrecorded; a `MUST NOT past_deadline` permit formed at 119 s lands at 129 s | U27 (a comment at the actuator), U30 (377f402b): recorded in `placement.md` section 4 and `boundaries.md` P-1 and flagged item 8, with the one-directional safety of a monotone guard and the remedy for WP15 (re-check clock-reading guards at landing, or a staleness bound on clock reads) | `test_logical_records.py::test_the_physical_level_items_are_listed_by_id_in_section_7_and_flagged_in_section_8`; the records above |
| **Major (math 4).** Inform-only acts as a staleness gate under drift at every step (the estimate's reads enter the permit), and the tuning docstring said it put no gate; R-16's drift acts only on the interval's read | U29 (d831e03f, ed8dd144): the tuning docstring corrected; the drift condition stated in `crew-stations.md` section 9, item 13 and in the crew-loop test; P-2 lists the remedy (a staleness tolerance, or estimate reads outside the stale test) | `test_logical_fa1_crew_loop.py::test_inform_only_is_a_staleness_gate_because_the_estimates_reads_enter_the_permit` |
| **Major (code 1).** The simulator seal survived `dataclasses.replace`, so a "simulator" with real fillings passed `assert_simulator` | U27 (be1b44de, 49494e9a, 23a3e12a): the seal is `init=False`, set only by `bind`, outside equality; the actuator is type-checked; `bind` works on copies | `test_logical_binding.py::test_the_seal_is_no_init_field_and_no_part_of_equality`, `test_a_simulator_with_its_fillings_replaced_is_refused`, `test_the_seal_stops_accidents_only_a_hand_that_sets_it_is_accepted_a_documented_limit` (the private-name route is a documented limit) |
| **Minors, code.** The slot checker was a blocklist with gaps (attribute chains, `sys.modules`, functional type constructors, an imported body); an `Actuator` subclass could be sealed; `bind` mutated the caller's actuator; `LoopBinding.reduce` copied `Binding.reduce`; the loop figure had glitches (a reply stub inside the frame, a label wrapped mid-id, a short CL-4 link) | U28 (0d44029e, f30a4c49, 87881bcb): the checker is an allow-list of imports, with the limit of a syntactic check stated; U27: the actuator check (`land` not overridden), `bind` on a copy, an agreement test between the two `reduce`; U28: the figure glitches | `test_logical_slots.py::test_the_nine_examples_import_only_from_the_allow_list`, `test_the_module_says_what_a_syntactic_check_cannot`; `test_logical_binding.py::test_a_simulator_refuses_an_actuator_whose_land_is_overridden`, `test_bind_leaves_the_callers_actuator_alone_and_each_bind_keeps_its_own_clocks`, `test_the_loop_binding_reduce_agrees_with_the_functional_one_on_nulls_folds_and_unfed_inputs`; `test_logical_figures.py::test_the_loop_labels_break_before_the_id_and_the_reply_stub_has_its_own_frame`, `test_the_cl4_link_is_long_so_its_label_clears_the_operators_title` |
| **Minors, math.** The tank's level was uncontrollable (`open_valve` wrote nothing); considering reveals the estimate of candidates beyond the actor's grants; a panel value's "time" is the step index | U29 (07624757, d831e03f): `open_valve` writes a validated `outflow`, so the loss responds; F-11 recorded in `FA-1.md` section 6 as an information-structure consequence, accepted; the panel's step index (`Read.time`, not a clock time) stated in `crew-stations.md` | `test_logical_time.py::test_opening_the_valve_writes_the_outflow_so_the_loss_responds_to_the_control_action`, `test_a_malformed_outflow_is_refused_and_a_good_one_or_none_still_behaves`, `test_open_valve_with_no_outflow_is_permitted_and_writes_nothing` |
| **Minors and nits, consistency (8 minors and about 10 nits):** three test names in FA-1 that did not exist, README "Stated" cites to sections that do not speak of the matter, 19:23 and 19:28 stated in no logical record, the clock sensor absent from `board.md` section 5, stale "last row" pointers, FA-1 section 6 reading as open where resolved, the F-8 mislabel in this report, wrong decision-file pointers, and the wording nits | U30 (377f402b, 291c7578): the records, the README, the glossary and the decisions file's pointers fixed; this report's items in this unit (U32) | `test_logical_requirements_glossary.py::test_every_test_that_fa1_names_in_any_section_exists`; `test_logical_records.py::test_each_flagged_item_of_fa1_and_of_the_board_carries_a_mark_of_its_state`, `test_each_section_the_readme_stated_column_cites_exists_in_the_cited_record`, `test_the_readme_rows_on_time_cite_sections_that_speak_of_a_clock_or_of_time` |
| **Nits, code (7, 8, 9).** A vacuous assert (`or True`), a redundant `or` in the gds figure test, an unused `WIRE_ID` | U27 (be1b44de, the assert), U28 (0d44029e, the figure test and `WIRE_ID`) | `grep -rn 'WIRE_ID\|or True' spec/logical tests/logical` is empty at this head; the figure test is one `endswith` (`test_logical_figures.py`, line 188) |

**The per-unit fresh reviews of the fix round.** Each unit was reviewed fresh before it merged. The decisions rows do not itemise these reviews; what each found is from the commit that followed it and from the ACE's brief, so the pairing is as inferred as R1 to R6's.

| Review | Pushed back or merged with | Fixed in, and held by |
|---|---|---|
| R-U25 (with U26) | The listing's rows shared one random source across rows, so a row read as the rows before it had left the source | U31: one fresh copy per row; `test_every_row_reads_as_the_step_s_own_look_does_whatever_the_rows_before_it` |
| R-U27 | A sensor whose fault could not be deep-copied broke the copy; a clock source holding a lock could not be copied | U27 review round (49494e9a), U31 (1fc5d4af): faults must be deep-copyable and the bind refuses one that is not; a clock source is shared, not copied; `test_a_simulator_refuses_a_sensor_whose_fault_cannot_be_deep_copied`, `test_apart_does_not_deepcopy_a_clock_source_holding_a_lock`, `test_logical_fa1_listing_state.py::test_a_faulted_sensor_keeps_its_fault_s_state_and_the_listing_still_reads_through_it` |
| R-U28 | Star imports and attribute chains still passed the checker | U28 (87881bcb): both closed; the bypass table of `test_logical_slots.py` gains the star imports and the attribute chains, which `test_each_way_round_the_rule_is_caught` runs |
| R-U29 | `open_valve` took an unvalidated outflow | U29 (07624757): the outflow is validated; `test_a_malformed_outflow_is_refused_and_a_good_one_or_none_still_behaves` |
| R-U30 | The records' fixes needed a second round (291c7578, "review fix round"); the commit does not itemise it | The records' tests: `test_logical_records.py::test_each_flagged_item_of_fa1_and_of_the_board_carries_a_mark_of_its_state` and the two README-citation tests above |
| R-U31 | The wording of P-3 named the wrong mechanism (it spoke of copies of the sensors where the simulator reads apart per row and a flight source cannot be copied) | U31 (1fc5d4af): P-3 and flagged item 10 reworded in `boundaries.md`; `test_logical_records.py::test_the_physical_level_items_are_listed_by_id_in_section_7_and_flagged_in_section_8` |

## Non-goals and scope

- **Physical design:** untouched. `git diff --name-only aeaa73c2..HEAD -- src` is empty. No server, deployment or storage engine.
- **Dependencies:** none added. `git diff aeaa73c2..HEAD -- pyproject.toml uv.lock` is empty. The `spec` group is unchanged, and gds-viz runs at test time from it.
- **Learning, adaptation or an optimisation engine:** none. The tuning example is a declared class, with nothing built into byoo.
- **Command's and the custodian's internals:** specified only as interface contracts (`boundaries.md` sections 4 and 5).
- **Functional blocks, wires, types and tiers beyond FA-1's list:** none. `test_the_step_has_exactly_the_functional_blocks` and the wire and type tests above. The board configuration options are no block, wire, type or tier (ruling 23:30 (2)).
- **`notes/mission-2/architecture/` (the contracts):** no diff. Their revisions are proposed below.

**Changed files by group** (`git diff --name-only aeaa73c2..HEAD`):

| Group | Files | In scope by |
|---|---|---|
| `notes/mission-2/logical/` | 19 (records, `figures/`) | D-1 to D-3, D-6 to D-8, D-10, D-11 |
| `spec/logical/` | 15, plus 10 under `examples/` (25) | D-4 |
| `tests/logical/` | 25 (23 test modules, `conftest.py`, `logical_listing_helpers.py`) | D-5 |
| `spec/functional/diagram.py`, `spec/functional/figures.py`, `tests/functional/test_diagram.py`, `tests/functional/test_functional_figure_cross_wires.py`, `notes/mission-2/functional/figures/{step,minimal-step,influence}.mmd` | 7 | D-6: the step figures' cross-step wires, by his call at 21:19; the spec, glossary, FRs and examples of WP14c are untouched |
| `MISSION-2.md`, `MISSION-2-primer.md`, `MISSION-2-prior-art.md` | 3 | U1: the amendments A-1 to A-13, approved at 21:21 with the acceptance of WP14c |
| `work-packages/` (the board, INDEX, driver log, decisions files, briefs, `WP14c-review.md` for R-15 on 229400ba, this report, and `MISSION-2-breakdown.md`, `WP15-scope-of-work.md`, `WP15-decisions.md`) | 12 | Records. The WP15 files are the ACE's scope for the next package, approved under the mandate; they are not WP14d's deliverables |

None of the changes lies outside these groups. `README.md`, `docs/`, `src/` and `tests/` other than `functional` and `logical` are untouched.

## Proposed record revisions

For the chief engineer to approve. None is made. The sources are `notes/mission-2/architecture/contracts/{surface,couplings,bindings,parts}.md`, `logical.md` and `functional.md`; the paths below are under `notes/mission-2/architecture/`. D-2's rows 1 and 2 of spec 7.3 hand these over here (`boundaries.md` section 7).

### Free reads (FA-1 makes every read an action, 18:17)

The records let some reads pass identification only. FA-1 item 1 makes every read of instance-held state (positions, versions, $y$, the listing) a read action: afforded by stage, granted by role and checked like any action; a read that names no case is granted by the stage-free grants only (PM default 21:35 (4)).

| Id | Record | Current wording (brief) | Proposed revision |
|---|---|---|---|
| C-B5.1 | `contracts/surface.md` | The operations interface is "five operations and no other" (LB13: read the declarations, list, act, read a case, read an instance's state) | The reads of a case and of the instance's state are read actions granted in C-K1, and the listing is the query form of a read action; "act" has three kinds (write, read, execute). The count of five operations is restated, or reads are the kind of act, as he prefers |
| C-B5.3 | `contracts/surface.md` | "The listing is a question, not an act ... it lands nothing, logs nothing of the action" | The listing is a read action. It lands as the existing `landing` event with no write (recorded only when a rule names the kind or the verbose mode is on), moves no case, returns at once, is filtered to the permit's proposal on reply (I-3), and its rows carry $\mathrm{Rel}_a$'s values (the seat's panel), the step's verdict, its warnings and its estimate (see "The listing rows' data model"). Evaluation ignores $\mathrm{Aff}_S$, which depends on parameter values (G-11) |
| C-B5.5 | `contracts/surface.md` | "Reading a case or an instance's state is not an act ... passes identification and no role check" | A read of positions, versions or $y$ is a read action and passes the role check; the base's own state is no longer free. The "reads of the base's own state open to every verified identity" item of the settled points (item 7) is withdrawn; a class that wants every actor to read declares the read and grants it to every role, or leaves the null role policy, under which every verified actor holds the role none |
| C-K1.7 | `contracts/couplings.md` | "There is no separate permission to read. A read is limited only by declaring it as an action of the process and granting it here" | Kept in its first sentence: permission to read is the grant of the read action. Its second sentence closes open point 3 of C-B5 (does every read go through an action): yes, every read does |
| LB13 | `logical.md` | "read the declarations, list ..., act, read a case, read an instance's state" | The reads of a case and of the state are read actions through act; the listing is the query form of the read kind; the declarations' read stays an operation. The MCP server and the command line stay adapters over it |
| F-B21 | `functional.md` | "An operator MUST be able to read, without acting, which actions their roles hold now ... (admissible set read as a question, not an act)" | "Without acting" means "without writing": the listing is a read action, granted and checked like any action. The reasons for a refusal stay in the rows |
| F-B26 | `functional.md` | "Another system MUST be able to read an instance's state ..." | By a read action, granted to that system's role |

### The loss-only oracle contract (C-B2)

C-B2.1 (`contracts/bindings.md`): "An oracle takes a batch of states and returns one row per state ... with k finite, non-negative losses per row, smaller being better"; C-B2.4 refuses output that is not finite, not non-negative or not of the declared length. Under FA-1 a processor is any oracle (a query, a data pipeline, a statistical analysis, a trade study); the metric is one filling of the processor pattern, which an execute need not use. **Revision:** C-B2 splits in two. The loss oracle keeps C-B2.1 to C-B2.5 and C-B2.7 as they are. The processor's contract takes the scoped context the board attaches, returns the process hook's raw output, and has the class's interpret hook turn it into a Processed value (an interpreted result, a ruling or none); malformed or undetermined results refuse as FR-27 amended says, carried by `processed`. C-B2.6 (a heavy or remote engine binds through the interface alone) holds for both; a long-running processor holds its job and a later execute asks it (byoo stores no job result). Both contracts keep C-B2.7: the processor sees only the scoped context, no part, coupling, actor or role.

### The envelope's time field

`contracts/bindings.md` C-B3 gives the envelope a "case; time" field; `spec/functional/base.py`'s `Envelope` has an index $n$ and no time. WP14d adds the time on what the custodian stores: `clock.TimedEnvelope` and `clock.Stamper` (ruling 23:30 (4)). **Revision:** the functional `Envelope` gains the field `time`, an ISO 8601 instant with offset, stamped by the custodian's clock sensor on the entry it stores, with the content hash re-formed over it; the time the envelope fixes in the partition (case, time) is this field; an event observed or reported keeps the source's own time where it differs, as the contract says ("two clocks").

### The board configuration options (the price of R-2)

Eight options of `ClassDecl`, each with the base behaviour as its default, are no block, wire, type or tier. They exist because R-2 holds each reduced example to its functional filling's exact outputs, so each example's departure from the base behaviour is a declared option and not a different component. Ruling 23:30 (2) and 00:10 (1); `FA-1.md` section 7; `glossary.yaml`.

1. `rule_reads`
2. `role_reads`
3. `token_reads`
4. `not_evaluated`
5. `measurement_case`
6. `records`
7. `sensed_for`
8. `sigma_reads` (`"all"` or `"case"`: which positions the checks' permits read; the default is `"all"`)

**Revision, for his decision:** keep the eight in the logical record as options of the base components (the recommendation: the price of R-2, and none adds structure); or fold the examples' differences into the base so that fewer options remain, which changes the functional examples' outputs and so R-2's meaning.

### The listing rows' data model, and what evaluating a listing may touch

Three revisions, one for each of the extra round's findings that change a record of the architecture (`boundaries.md` rows 9 and 7, P-3).

- **The row (`boundaries.md` row 9).** A listing's row is `action`, `case`, `params` (the names), `rel` (the $\mathrm{Rel}_a$ values with token, source and time), and three fields the extra round added: `verdict` (a permit or a refusal with its reasons), `warnings` ((kind, guard name) pairs) and `estimate` (`Estimated` or none). The verdict is the step's own decision on the action proposed with no parameter values (G-11), so it reflects $\mathrm{Aff}_S$ as observe computes it for that proposal. **The estimate is absent for a write whose declared values come from its parameters** (tuning's `adjust`, the game's `fix`, the letters' `write`): a row has no parameter values, so there is nothing written to forecast; the parameterised form is the physical refinement of row 3. **Revision:** the logical data model of the listing's types (the contracts' `Row` and the functional type of the listing) gains the three fields with this reading of `estimate`.
- **A listing reads through `apart` (spec 4.10, I-5).** Listing evaluation changes no state: with the simulator the observe fill carries an `apart` form, and each row reads through a fresh copy of the sensors, so no row sees what another's read left, and the step's own change detection is undisturbed. **Revision:** the contract of a sensor fitting (`contracts/bindings.md`) states that a read for a listing starts nothing and leaves the fitting's memory as it found it; a fitting that cannot be copied (a flight source) is the physical level's (P-3).
- **A fault must be deep-copyable.** A simulator's sensor is copied per row, and a fault carried by a sensor (the faults of `logical.faults`) is copied with it, so a fault that cannot be deep-copied is refused at `bind`; a clock source holding a lock is shared and not copied. **Revision:** the emulated world's contract names the constraint; the plant, the views, the sources and the oracles that the copies share must be free of side effects.

### Spec 7.3, rows 1 and 2

Row 1: "the revision of the records each departure names; the mission's amendments (D-10)". Row 2: "the revision of the records to state this spec's reading of each gap: G-1 to G-7, G-9, G-10, G-12" (G-11 is closed by FA-1). `boundaries.md` section 7 marks both *settled here*, in that they are carried by this record, and flags that a reviewer may prefer a third disposition (section 8, item 1). **Revision:** disposition "carried by D-9": the revisions are the ones in this section, and the departures' records (DEP-1 to DEP-21) are revised when he approves them. The word "settled" is dropped from the two rows, so that the physical-level list and the rows settled by a record do not mix with them.

### The physical-level list

For WP15, with the reason each stays there (`boundaries.md` sections 7 and 8; the PM ruling 23:30 (5); the ruling of 00:30). P-1 to P-4 are the ids `boundaries.md` section 7 gives the items the reviews raised, each also flagged in section 8 (P-4 has no flag of its own).

1. **P-1. Clock-reading guards and the stale test.** The actuator leaves clock-claimed variables out of its stale test, so a permit whose guard reads a clock is outside Proposition 3: the time of check is not the time of use. A guard monotone in time is safe in one direction only (`MUST check_up_due` safe, `MUST NOT past_deadline` unsafe). Remedy: re-check clock-reading guards at landing, or a declared staleness bound on clock reads.
2. **P-2. Tolerance-based staleness for continuous variables.** An inform-only rule's estimate reads enter the permit, so under drift at every step no write whose permit reads the drifting record lands. Remedy: a staleness tolerance for continuous variables, or estimate reads outside the stale test for inform-only.
3. **P-3. Listing reads of a stateful source.** A simulator listing reads apart, so it starts nothing; a flight fill cannot be copied and is called once per afforded row, so a source that keeps state or counts reads is advanced by each. The fitting's contract for a read that starts nothing is the physical level's.
4. **P-4. Jobs of the hosted processors.** Tickets unguessable (not a counter), bound to the case (specified) and to the actor where jobs are private (23:07 (1)).
5. **Custodian-owned versions:** the refusal of an undeclared policy, metric or schema version, and the fingerprinting and publication of each version (K-5, C-6, LR-17), with LR-17 as re-worded: "each envelope shall name the versions in force it was given ... a version the custodian does not declare shall be refused by the custodian, at the physical level." The logical level only tests that each envelope names the versions in force it was given.
6. Row 4 of 7.3, the predecessor link of an entry (C-B3.8): the storage engine's append and ordering semantics.
7. Row 5, the schema version and the byte form it versions: an encoding.
8. The parameterised listing row (row 3): a row evaluated for named parameters with the stage's write scope read (it would give the estimate of a parameterised write).
9. The storage keys, indexes and retention of the log's partition; batching and caching of observe's reads; the server's wire format for each crossing type; the reader of command's views (`boundaries.md` section 8, items 4 and 5).

### The decisions of `FA-1.md` sections 6 and 7 (the F-labels)

Two files use F-labels, and they differ. `FA-1.md` section 6 flags F-1 to F-11, each now marked with its state; section 7 records what implementation decided, and F-12 and F-13 arose in U8b. `board.md` has its own F-1 to F-8 (F-1 is the kind of request and disturbance input; F-8 is the oracle calls). Each item is inside the additions list, and none adds a block, wire, type or tier. To be folded into the functional record when he approves it, listed by `FA-1.md`'s labels:

- **F-1 (the cost of an execute), resolved:** it is the hooks' `latency`, `immediate` or `later`, renamed from `cost` because the glossary's alias `cost` of the loss clashed (23:30 (3)).
- **F-2 (where a candidate set is declared), resolved:** the candidates are the execute's parameters, one `Act` or several, with no new type (21:35 (2)).
- **F-3 (the hooks' blocks):** when, scope, process and interpret map to the existing checks, loss inputs, oracle calls and loss evaluation, with `processed` a port of loss evaluation (21:35 (3)). `Hooks.metric`, `Hooks.reads`, `Hooks.latency`, `Condition.y`, `Action.valid` and the `derive` callables are parts of the pattern and of the functional declarations (00:10 (2)).
- **F-4 (W-25 and W-26 in a minimal class with an execute), resolved:** they are present, as `step.minimal(execute=True)` builds it; the wire count of FR-46 becomes conditional.
- **F-5 (the node for `processed`), open:** N-15 widened, no new node; a distinct node is the alternative and would change the node count of 5.1.
- **F-6, a read or execute naming no case:** its event partition is "no case", as the measurement's (DEP-20) (22:29).
- **F-7, F-9, F-10:** the default $\mathrm{Rel}_a$ includes $y$ where a guard reads it under C-K4, and for $a_y$ (F-7); the clash between WP14c's D-10 (the mission amendments) and this package's D-10 (`FA-1.md`) is left, and the name of one may change (F-9); an execute naming no case reads the stage $\varnothing$ for its grants (F-10).
- **F-8 of `FA-1.md`** is the working name "4.6a" of the subsection beside 4.6, open. (The oracle calls sit on the custodian's boundary is `board.md`'s F-8.)
- **F-11 (ruled):** the expected-loss execute does not check a candidate's affordance or guards, so considering reveals the estimate of candidates beyond the actor's grants, an information-structure consequence recorded in `FA-1.md` section 6. A seat that wants only the permitted candidates reads the listing, whose rows now carry the step's verdict.
- **F-12:** with a metric part and no execute, W-54 and W-55 stay in the reduced step and carry none; the amendment's "absent otherwise" holds only for a class with neither.
- **F-13:** a sensor bound to its own action table (the sensing example's `Watch.reads`) cannot serve an execute it does not know.
- **The Stamper:** the custodian's clock sensor stamps the time on what the custodian stores, through an entry factory the adapters use; an entry already stamped stays (see "The envelope's time field").
- **The seal:** the simulator mark is unforgeable (not an init field, set only by `bind`, outside equality, so `replace` cannot carry it) and is carried by bindings made by `bind`; `board()` bindings are the equivalence fittings, outside the mark (00:10 (4)). A hand that sets the private name is accepted, a documented limit.
- **The duration:** ISO 8601 is the canonical form of a time variable, a duration included (19:29): `clock.duration_iso` and `clock.parse_duration`.

## Notes for D-9 from the PM rulings

- **Request and disturbance input** are classified in `board.md` F-1 as slots of the provisional kind `unassigned`, and sit on the operators' and the world's boundaries as ports. This supersedes ruling 21:35 (6) as to the word only. For his decision: keep `unassigned`, or name the kind.
- **`board()` bindings** are outside the simulator mark's scope: the mark is carried by bindings made by `bind`. The battery's `board()` bindings are the equivalence fittings that hold R-2, and they are emulated.
- **The gds-viz figure's temporal wiring** is drawn with self-loops, as gds-viz draws it: counted from the file, 2 of the 48 edges of `figures/gds-spec.mmd` join a node to itself. The 21:19 call named the functional step figures, whose cross-step wires are drawn from the previous step; the stage view and the loop view have none.
- **Unit-commit bundling.** The commits cbb67f0a (U7a, U7b, U15) and 2ed4f207 (U8d, U9, U10) each carried several units and exceeded 600 non-test lines; the ACE re-stated the rule at 23:23 (about 600 lines of non-test code a unit, one fresh review a unit). The reviews happened per unit, and the ACE's rule applies from there.
- **Dependencies added: none.** `git diff aeaa73c2..HEAD -- pyproject.toml uv.lock` is empty; the spec group is unchanged.
- **No AI attribution** appears in any commit or record of this package.

## Recommendation

**I recommend acceptance, with the proposed record revisions and the notes above for his decision, on the condition that R-15 holds on the final head.** The reasons:

- D-1 to D-11 exist; D-9 is this record.
- R-1 to R-14 and R-16 to R-18 are met on the battery run for this report (1119 logical tests passed; the requirements, glossary and figures checks exit 0; 52 of the 54 requirements tested and 2 by inspection) and on the ten fresh reviews and the extra round's three.
- The whole-package review, R10, found WP14d at good enough. Its one major finding (F-1, `sigma_reads`) is fixed in U24, with a test that holds the fix; its minor points are ruled and recorded.
- **Extra review round.** At f576c5cc the ACE ran three more fresh reviews (math and control, consistency, code), by his instruction. They found 1 blocker, 4 majors, about 14 minors and nits; all are fixed in U25 to U31 and re-reviewed per unit, and each is held by a test or a record (the table in "The extra review round"). The blocker was a real defect of the loop: a listing read consumed the sensors' change memory, which broke "a read starts nothing"; it is fixed at its cause (listing reads apart) and tested through the step. Two of the majors are limits of the logical run and not defects of it (clock guards outside Proposition 3, inform-only as a staleness gate under drift at every step): they are stated in the records, tested where a test can show them, and listed for WP15 as P-1 and P-2. The recommendation is the same as before the round, on a package that has had its second review. It still depends on R-15 on the final head, which must now cover the whole extra round's commits.
- No non-goal was touched; no dependency was added; `src/` is unchanged.
- Every finding is fixed or ruled with a reason, and nothing is deferred; what goes to WP15 is the physical-level list, which the logical records themselves name.

The condition is R-15: `scripts/check.sh --full` must pass from the main checkout, and Linux CI must be green, on the final head of `dev`. R-15: pending: `scripts/check.sh --full` and Linux CI on c70d97b0 (a placeholder; the PM re-states the final head at the end).

**What he decides.** One act: acceptance of WP14d as it stands, conditional on R-15. Accepting takes the readings above as noted, and approves the proposed record revisions unless he names an exception: striking one removes that item and nothing else.

Acceptance is the chief engineer's act, recorded in `WP14d-decisions.md`. This report does not accept the work.

## Gaps

Each gap is stated with its disposition proposed; none is deferred.

| Gap | Disposition | Reason or follow-up |
|---|---|---|
| R-15: the full check and Linux CI on the final head | Pending | The PM re-states the head, then fills the placeholder in R-15 and in "Recommendation" |
| LR-6c and LR-39 are verified by inspection only | Accept as is | LR-6c is the reviewer's read of D-1 to D-3 against the spec, FA-1 and the decisions (R1, R10). LR-39 says no block takes or returns a strategy, which no test can show |
| R-14's fresh-reviewer clause | Closed | My checks of the README are mechanical (44 rows, 56 cited tests present); the extra round's consistency reviewer read the committed file whole |
| The findings of R1 to R6 are not counted in any decisions row | Accept as is | The fixes are named in the commit subjects; the later rounds (R7 to R10) are in the decisions rows with their rulings |
| Units bundled over 600 non-test lines (cbb67f0a, 2ed4f207) | Accept as is, noted for him | The reviews were per unit; the rule is re-stated and applies from 23:23 |
| The gds-viz figure shows 2 self-edges | Accept as is, noted for him | It is gds-viz's drawing of the bridge's temporal wiring; the stage and loop views, and the functional step figures, have none |
| Eight board configuration options | His decision | The price of R-2; "Proposed record revisions" |
| The proposed record revisions (free reads, C-B2, the envelope's time, the listing rows' data model and what a listing may touch, spec 7.3 rows 1 and 2, the physical-level list, the F-labels of `FA-1.md`) | His decision | Proposed above; none is made |
| The physical-level items (P-1 to P-4: clock guards, tolerance staleness, listing reads of a stateful source, jobs; custodian-owned versions, LR-17, the link of an entry, the schema version, the parameterised listing row) | Follow-up work package | WP15, which the ACE has scoped |
