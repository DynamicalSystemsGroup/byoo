# WP14d review: the logical architecture candidate

| | |
|---|---|
| **Scope of work** | `work-packages/WP14d-scope-of-work.md` (G, D, R and I ids are the scope's) |
| **Scope approval verified** | The chief engineer's verbal approval, "Approve the WP14d scope and accept WP14c. anything else you need to go autonomous", recorded in `WP14d-decisions.md` at Sat 26 Dec 2026, 21:21 (the scope at 98c57ebc; FA-1, the Agent's defaults and the provenance items with it) |
| **Work reviewed** | `dev`, aeaa73c2 (the driver log of 22:17 after the approval) to cbad1d94, 26 commits: `notes/mission-2/logical/`, `spec/logical/`, `tests/logical/`, the cross-step figure fix in `spec/functional/` (D-6), and the records (below, "Non-goals and scope") |
| **Supervisor (accepts)** | mzargham (the chief engineer) |
| **Acceptance record** | His verbal acceptance, quoted with its time in `WP14d-decisions.md`. It closes the logical part of M5 |

**Head.** cbad1d94 (`git rev-parse --short HEAD`, 27 Dec 2026, 00:18, clean tree). Every check below was run on that tree. The PM re-runs the decisions on the final head (R-15 is a placeholder, below).

**Checks run for this report (27 Dec 2026, 00:18 to 00:20, `TZ=America/New_York date`).**

- `uv run --frozen pytest -q tests/logical`: 1032 passed in 11.80s.
- `PYTHONPATH=spec uv run --frozen python -m logical.requirements --check`, `-m logical.glossary --check` and `-m logical.figures --check`: each exit 0. `PYTHONPATH=spec uv run --frozen python -m functional.figures --check`: exit 0.
- `uv run --frozen ruff format --check .` (it checks the python blocks in the Markdown too): 1122 files already formatted. `uv run --frozen ruff check .`: all checks passed.
- `uv run --frozen pytest -q tests/records tests/guide`: 839 passed, 3 skipped.
- `git diff aeaa73c2..HEAD -- pyproject.toml uv.lock`: empty. `git diff --name-only aeaa73c2..HEAD -- src`: empty.
- A scripted check of `notes/mission-2/logical/README.md`: 56 `file::test` citations, none missing from `tests/`.

The full check and Linux CI are R-15's, owed on the final head.

Paths below are under `notes/mission-2/logical/` unless they say otherwise.

## Deliverables

| ID | Verdict | Evidence |
|---|---|---|
| D-1 | met | `board.md` (244 lines): each of the twenty blocks classified once as soldered, a base component or a slot of a named kind, with the declarations that drive it; section 5 is what a user fills. `test_logical_core.py::test_every_block_is_classified_exactly_once` and `test_each_classification_is_consistent_with_the_blocks_tier` |
| D-2 | met | `boundaries.md` (325 lines): the four boundaries (sections 2 to 5), every bound block, port and store at one boundary (section 6: 8 bound blocks, 27 ports, 6 stores, 41 items), the 14 rows of spec 7.3 and the two named open items settled or listed (section 7: twelve settled, two physical, none open), and 7 flagged items (section 8) |
| D-3 | met | `crew-stations.md` (451 lines): the seats, their knobs, instruments and procedures, executes, the loop through the crew, simulator and flight. `test_logical_seats.py::test_the_generated_seat_tables_equal_the_records_tables_for_the_five_examples` |
| D-4 | met | `spec/logical/`: the board's components (`components.py`, `step.py`, `declarations.py`), the binding seam and emulated world (`binding.py`, `clock.py`), the processors and listing (`processors.py`, `listing.py`), the seat and figure generators (`seats.py`, `figures.py`), the slot checker (`slots.py`), and nine reduced examples in `examples/` (minimal, letters, eligibility, traceability, game, sensing, tank, placement, tuning) |
| D-5 | met | `tests/logical/`: 22 modules (including `conftest.py`), 1032 tests passed |
| D-6 | met | `figures/`: `stage-view.mmd`, `loop.mmd`, `gds-spec.mmd` and six seat views (eligibility, game, letters, sensing, traceability, tuning), 9 files, regenerated unchanged by `logical.figures --check` (exit 0). The functional step figures' cross-step wires are drawn from a previous-step group (`notes/mission-2/functional/figures/{step,minimal-step,influence}.mmd`; `functional.figures --check` exit 0). The ACE looked at the rendered figures (driver log, 23:23). Counted from the files: the stage view and the loop view have no self-edge; the gds-viz figure has 2 of 48 edges that join a node to itself (see "Notes for D-9") |
| D-7 | met | `requirements.yaml` and `requirements.md`: 54 requirements (LR-1 to LR-49, with the split ids LR-3a/b, 5a/b, 6a/b/c, 31a/b), 52 tested and 2 by inspection (LR-6c and LR-39); `glossary.yaml` and `glossary.md`: 49 terms. Both `--check` commands exit 0 |
| D-8 | met | `README.md`: 44 rows of the case table, from 17:27 to 23:28, each with its record, requirement, code, test and figure, a section on the rows that quote but are not his direction, and a gaps section. The scripted citation check found 56 of 56 tests present |
| D-9 | this record | `work-packages/WP14d-review.md` |
| D-10 | met | `FA-1.md` (252 lines): the amendment stated (section 1), invariants I-1 to I-5 and the test of each (2), what it amends in spec sections and FRs (3), new wires, types and declarations (4), terms (5), flagged F-1 to F-10 (6) and the decisions taken in implementation (7) |
| D-11 | met | `placement.md` (366 lines) and `spec/logical/examples/placement.py`; `test_logical_placement.py` (17 tests cited by LR-44) |

## Requirements

| ID | Verdict | Evidence |
|---|---|---|
| R-1 | met | `test_logical_core.py::test_every_block_is_classified_exactly_once`, `test_each_classification_is_consistent_with_the_blocks_tier`, `test_the_boards_kinds_are_the_expected_ones_block_by_block` (LR-1, LR-2, LR-4) |
| R-2 | met | `test_the_reduced_class_gives_the_same_value_on_every_port_at_every_step` in each of the five example modules (LR-3a, LR-3b), `test_outside_change_and_silent_systems_give_the_same_values`, `test_the_reduced_binding_reduces_to_the_same_blocks_as_the_functional_one`. The price is eight board configuration options (see "Proposed record revisions") |
| R-3 | met | `test_logical_slots.py::test_the_reduced_example_is_clean`, `test_each_way_round_the_rule_is_caught`, `test_a_function_passed_to_a_declaration_or_in_a_table_is_a_slot`; `test_logical_example_sensing.py::test_the_anomaly_is_handled_by_declarations_alone` (LR-2, LR-5a, LR-5b) |
| R-4 | met | Tests: `test_logical_core.py::test_the_step_has_exactly_the_functional_blocks`, `test_the_wires_are_the_functional_ones_plus_w54_and_w55_and_w25_w26_uncoupled`, `test_the_types_are_the_functional_ones_plus_the_new_and_the_widened`, `test_the_fa1_step_passes_gds_core`. Reviewer: LR-6c (inspection) was read by R1 (D-1 to D-3), and R10 read the whole package against the functional spec, FA-1 and the decisions (`WP14d-decisions.md`, 00:10: good enough). The F-1 to F-13 items flagged and ruled are in the section below |
| R-5 | met | `test_every_bound_block_port_and_store_is_at_exactly_one_boundary`, `test_each_bound_block_and_port_is_at_its_own_boundary_and_listing_evaluation_at_operators`, `test_o1_k3_only_request_and_identify_have_a_credential_port_and_nothing_carries_one_out`, `test_o2_the_role_check_reads_no_actor`, `test_o3_c1_w6_nothing_reaches_the_world_from_request_or_command_or_identify`, `test_logical_records.py::test_every_never_crosses_statement_of_the_record_is_mapped_to_a_test_or_an_inspection` (LR-7 to LR-19; 24 tests) |
| R-6 | met | `test_logical_records.py::test_every_hand_off_row_has_one_disposition_settled_or_physical_with_a_reason`, `test_the_physical_rows_are_the_link_of_an_entry_and_the_schema_version_and_none_is_left_open`; `boundaries.md` section 7: 14 rows, twelve settled, two physical, none open; the physical-level list is carried below. A fresh reviewer's read is R10's |
| R-7 | met | `test_logical_seats.py::test_the_generated_seat_tables_equal_the_records_tables_for_the_five_examples`, `test_a_declared_rel_replaces_the_default_whole_on_one_action_of_each_of_two_examples`, `test_every_panel_lies_in_the_closed_set_and_the_diagnostics_never_refuse`, `test_the_seat_figure_per_role_bearing_example_regenerates_unchanged` (LR-33 to LR-37) |
| R-8 | met | I-1: `test_logical_core.py::test_o6_w4_k4_no_prediction_reaches_decide_land_or_advance_or_the_world_as_a_measurement`, `test_logical_fa1_invariants.py::test_logical_fa1_no_processed_wire_reaches_decide_land_or_advance`, `test_logical_fa1_a_result_reaches_a_decision_only_through_a_declared_check`; I-2: `test_logical_fa1_a_read_lands_writing_nothing_and_moving_no_case`, `test_logical_fa1_an_execute_never_writes_y_or_the_domain_in_each_reduced_example`; refusal like any action: `test_logical_seats.py::test_a_read_or_execute_not_granted_or_not_afforded_is_refused_like_any_action`; reads return Rel values: `test_a_granted_read_returns_the_values_of_rel_with_token_source_and_time`; recording: `test_logical_fa1_w55_records_the_processed_result_when_named_or_verbose`. 27 tests under LR-20 to LR-32 |
| R-9 | met | `test_logical_fa1_expected_loss.py::test_logical_fa1_the_estimate_equals_the_steps_own_when_a_rule_is_declared`, `test_logical_fa1_without_a_rule_the_estimate_follows_the_formula_of_spec_2_3`, `test_logical_fa1_considering_one_candidate_returns_its_estimate_alone`, `test_logical_fa1_considering_several_returns_one_finding_per_candidate_in_order`, `test_logical_fa1_a_simulator_bound_run_returns_analysis_data_directly`, `test_logical_fa1_a_long_running_processor_holds_its_job_and_a_later_execute_asks_it` (through a later execute) |
| R-10 | met | `test_logical_binding.py::test_an_examples_sensors_and_actuators_rebind_to_a_second_source_with_the_class_unchanged`, `test_every_battery_binding_is_marked_simulator`, `test_a_sensor_faulted_alone_other_sensors_keep_reading_the_truth`, `test_the_emulated_world_drifts_and_departs_by_default_and_a_plant_alone_is_exact`. The mark covers bindings made by `bind`; `board()` bindings are the equivalence fittings, outside it (ruling 00:10 (4); LR-40) |
| R-11 | met | `test_logical_figures.py::test_every_block_is_in_exactly_one_stage`, `test_the_stage_graph_is_an_acyclic_chain`, `test_the_rule_check_is_placed_with_the_estimate_it_reads`, `test_verdict_only_wires_are_folded_into_gates`, `test_record_flows_are_folded_into_the_record_stage`, `test_the_figures_regenerate_with_no_difference`, `test_no_stage_view_wire_is_a_self_loop_or_dangles`; `tests/functional/test_functional_figure_cross_wires.py::test_no_self_loop_and_no_dangling_edge`. Looked at once rendered (driver log, 23:23) |
| R-12 | met | `test_the_gds_figure_is_gds_viz_of_the_verified_spec`, `test_the_translation_keeps_every_block_and_wire`, `test_the_fa1_step_passes_gds_core` (LR-6b, LR-48) |
| R-13 | met | `test_logical_requirements_glossary.py::test_every_requirement_traces_to_an_existing_functional_requirement_fa1_or_a_ruling_time`, `test_every_term_is_unique_and_clashes_with_no_functional_term_or_symbol`, `test_a_requirement_marked_tested_names_only_existing_tests`, `test_a_word_shared_with_a_functional_term_is_disambiguated` (LR-49); `test_every_public_declaration_field_is_named_in_the_records` (U24) |
| R-14 | met on my checks; the fresh-reviewer clause is R10's | `README.md`: 44 case rows from 17:27 on, each carrying a disposition; its gaps section lists none outstanding and two readings for the PM (18:44 has no requirement of its own; R-14 and R-15 are the two `not_covered` entries of `requirements.yaml`); the "uncovered rows" are the process rows marked record only (18:28, 18:41, 18:56, 19:14, 21:17, 21:21) with their reasons. All 56 cited tests exist. R10 ran while U22 was still being written, so whether it saw the committed README is not recorded: the PM should confirm that R10 or a re-check read the README at the final head |
| R-15 | pending | R-15: pending: `scripts/check.sh --full` and Linux CI on cbad1d94 (the PM fills this with the final head's two outputs) |
| R-16 | met | `test_logical_fa1_crew_loop.py::test_each_cycle_shows_the_order_interval_read_consider_land_measure`, `test_the_listing_the_operator_reads_is_its_own_the_result_returns_on_reply_and_the_loop_feeds_back`, `test_a_strategy_that_ignores_the_considering_result_does_worse_than_one_that_follows`, `test_the_measured_potential_does_not_rise_when_the_strategy_follows_the_considering_result` (LR-38; LR-39 is by inspection: no block takes or returns a strategy) |
| R-17 | met | `test_logical_time.py::test_the_tank_example_reads_time_and_rates_as_declared_variables_and_afford_a_check_up_after_a_set_time`, `test_every_entry_the_custodian_stores_carries_the_custodians_time_and_is_intact`, `test_byoos_components_and_declarations_import_neither_time_nor_datetime`; `test_logical_binding.py::test_a_clock_read_is_a_sensor_in_iso_8601_and_the_envelope_time_is_the_custodians` (LR-42, LR-43) |
| R-18 | met | `test_logical_placement.py::test_each_placed_policy_is_expressed_by_filling_only_its_named_slots_or_listed_with_its_reason` and the per-policy tests (who verifies and who validates, separation of concerns, four eyes between roles, deadlines and check-ups, a surprising reading corroborated). Person-level separation of duty is listed as inexpressible, with its reason: `test_person_level_separation_of_duty_cannot_be_expressed_one_person_may_hold_both_roles` (17 tests, LR-44) |

## Definition of good enough

| Item | Verdict | Evidence |
|---|---|---|
| D-1 to D-11 exist | met | Above; D-9 is this record |
| R-1 to R-18 hold on a fresh review and the battery | met for R-1 to R-14 and R-16 to R-18 on the battery run for this report (1032 passed) and on R10; R-15 pending | Above; R10's report (decisions, 00:10) found WP14d at good enough, with one major and minor points, all dispositioned below. Above all, R-2, R-3, R-18 and R-17 hold |
| Every finding is fixed, or ruled out of scope with a reason | met | "Reviews and rework": nothing is deferred; the items left to the physical level are the architecture's own listed rows, with their reasons |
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
| R9 (placement, requirements, records) | The tank, the placement guide, the requirements and records (U11, U16, U20) | U20 (fa77bb7a): records, requirements (52 tested) and glossary; the board configuration options ruled as options and listed as the price of R-2 (23:30 (2)); policy versions and the schema version listed for the physical level (23:30 (5)); U21: the worker-cap guard after a CI failure on 6a78af2e |
| R10 (the whole package, against R-1 to R-18) | Everything, at the head of 229e3b22 | Good enough, with one major and minor points (00:10). **F-1 (major):** `ClassDecl.sigma_reads` was a board configuration option missing from the records; fixed in U24 (cbad1d94): it joins the options, is a glossary term, and `test_every_public_declaration_field_is_named_in_the_records` now fails if any declaration field goes unnamed. **The others, by ruling (00:10):** items (2) `Hooks.metric`, `Hooks.reads`, `Hooks.latency`, `Condition.y`, `Action.valid` and the `derive` callables are parts of the hooks pattern and of the functional declarations (`FA-1.md` section 4 says so); (3) request and disturbance input are classified in `board.md` F-1 as slots of the provisional kind `unassigned`; (4) the simulator mark's scope; (5) the gds-viz figure's temporal wiring |

The ACE's own extra review round follows this record, as the handover says. One process slip is recorded under "Notes for D-9".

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
| `spec/logical/` | 15, plus 10 under `examples/` | D-4 |
| `tests/logical/` | 22 | D-5 |
| `spec/functional/diagram.py`, `spec/functional/figures.py`, `tests/functional/test_diagram.py`, `tests/functional/test_functional_figure_cross_wires.py`, `notes/mission-2/functional/figures/{step,minimal-step,influence}.mmd` | 7 | D-6: the step figures' cross-step wires, by his call at 21:19; the spec, glossary, FRs and examples of WP14c are untouched |
| `MISSION-2.md`, `MISSION-2-primer.md`, `MISSION-2-prior-art.md` | 3 | U1: the amendments A-1 to A-13, approved at 21:21 with the acceptance of WP14c |
| `work-packages/` (the board, INDEX, driver log, decisions files, briefs, `WP14c-review.md` for R-15 on 229400ba, and `MISSION-2-breakdown.md`, `WP15-scope-of-work.md`, `WP15-decisions.md`) | 11 | Records. The WP15 files are the ACE's scope for the next package, approved under the mandate; they are not WP14d's deliverables |

None of the changes lies outside these groups. `README.md`, `docs/`, `src/` and `tests/` other than `functional` and `logical` are untouched.

## Proposed record revisions

For the chief engineer to approve. None is made. The sources are `notes/mission-2/architecture/contracts/{surface,couplings,bindings,parts}.md`, `logical.md` and `functional.md`; the paths below are under `notes/mission-2/architecture/`. D-2's rows 1 and 2 of spec 7.3 hand these over here (`boundaries.md` section 7).

### Free reads (FA-1 makes every read an action, 18:17)

The records let some reads pass identification only. FA-1 item 1 makes every read of instance-held state (positions, versions, $y$, the listing) a read action: afforded by stage, granted by role and checked like any action; a read that names no case is granted by the stage-free grants only (PM default 21:35 (4)).

| Id | Record | Current wording (brief) | Proposed revision |
|---|---|---|---|
| C-B5.1 | `contracts/surface.md` | The operations interface is "five operations and no other" (LB13: read the declarations, list, act, read a case, read an instance's state) | The reads of a case and of the instance's state are read actions granted in C-K1, and the listing is the query form of a read action; "act" has three kinds (write, read, execute). The count of five operations is restated, or reads are the kind of act, as he prefers |
| C-B5.3 | `contracts/surface.md` | "The listing is a question, not an act ... it lands nothing, logs nothing of the action" | The listing is a read action. It lands as the existing `landing` event with no write (recorded only when a rule names the kind or the verbose mode is on), moves no case, returns at once, is filtered to the permit's proposal on reply (I-3), and its rows carry $\mathrm{Rel}_a$'s values (the seat's panel). Evaluation ignores $\mathrm{Aff}_S$, which depends on parameter values (G-11) |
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

### Spec 7.3, rows 1 and 2

Row 1: "the revision of the records each departure names; the mission's amendments (D-10)". Row 2: "the revision of the records to state this spec's reading of each gap: G-1 to G-7, G-9, G-10, G-12" (G-11 is closed by FA-1). `boundaries.md` section 7 marks both *settled here*, in that they are carried by this record, and flags that a reviewer may prefer a third disposition (section 8, item 1). **Revision:** disposition "carried by D-9": the revisions are the ones in this section, and the departures' records (DEP-1 to DEP-21) are revised when he approves them. The word "settled" is dropped from the two rows, so that the physical-level list and the rows settled by a record do not mix with them.

### The physical-level list

For WP15, with the reason each stays there (`boundaries.md` sections 7 and 8; the PM ruling 23:30 (5)):

1. **Custodian-owned versions:** the refusal of an undeclared policy, metric or schema version, and the fingerprinting and publication of each version (K-5, C-6, LR-17). The logical level only tests that each envelope names the versions in force it was given.
2. **Job tickets unguessable,** and bound to the actor where jobs are private. The specification binds a job to the case; the rest is a matter of the hosted processor (23:07 (1)).
3. **LR-17 as re-worded:** "each envelope shall name the versions in force it was given ... a version the custodian does not declare shall be refused by the custodian, at the physical level."
4. Row 4 of 7.3, the predecessor link of an entry (C-B3.8): the storage engine's append and ordering semantics.
5. Row 5, the schema version and the byte form it versions: an encoding.
6. The parameterised listing row (row 3): a row evaluated for named parameters with the stage's write scope read.
7. The storage keys, indexes and retention of the log's partition; batching and caching of observe's reads; the server's wire format for each crossing type; the reader of command's views (`boundaries.md` section 8, items 4 and 5).

### The decisions of `FA-1.md` section 7 (F-1 to F-13)

Section 6 of `FA-1.md` flagged F-1 to F-10 and section 7 records what implementation decided; F-11 to F-13 arose in U8b. Each is inside the additions list, and none adds a block, wire, type or tier. To be folded into the functional record when he approves it:

- **F-1 (the cost of an execute), resolved:** it is the hooks' `latency`, `immediate` or `later`, renamed from `cost` because the glossary's alias `cost` of the loss clashed (23:30 (3)).
- **Hooks (F-3):** when, scope, process and interpret map to the existing checks, loss inputs, oracle calls and loss evaluation, with `processed` a port of loss evaluation (21:35 (3)). `Hooks.metric`, `Hooks.reads`, `Hooks.latency`, `Condition.y`, `Action.valid` and the `derive` callables are parts of the pattern and of the functional declarations (00:10 (2)).
- **The Stamper:** the custodian's clock sensor stamps the time on what the custodian stores, through an entry factory the adapters use; an entry already stamped stays (see "The envelope's time field").
- **The seal:** the simulator mark is unforgeable and is carried by bindings made by `bind`; `board()` bindings are the equivalence fittings, outside the mark (00:10 (4)).
- **The duration:** ISO 8601 is the canonical form of a time variable, a duration included (19:29): `clock.duration_iso` and `clock.parse_duration`.
- **F-6, a read or execute naming no case:** its event partition is "no case", as the measurement's (DEP-20).
- **F-7, F-8, F-9, F-10:** the default $\mathrm{Rel}_a$ includes $y$ where a guard reads it under C-K4, and for $a_y$; oracle calls sit on the custodian's boundary; the clash between WP14c's D-10 (the mission amendments) and this package's D-10 (`FA-1.md`) is left, and the name of one may change; an execute naming no case reads the stage $\varnothing$ for its grants.
- **F-11 (ruled):** the expected-loss execute does not check a candidate's affordance or guards. A seat that wants only the permitted candidates reads the listing.
- **F-12:** with a metric part and no execute, W-54 and W-55 stay in the reduced step and carry none; the amendment's "absent otherwise" holds only for a class with neither.
- **F-13:** a sensor bound to its own action table (the sensing example's `Watch.reads`) cannot serve an execute it does not know.

## Notes for D-9 from the PM rulings

- **Request and disturbance input** are classified in `board.md` F-1 as slots of the provisional kind `unassigned`, and sit on the operators' and the world's boundaries as ports. This supersedes ruling 21:35 (6) as to the word only. For his decision: keep `unassigned`, or name the kind.
- **`board()` bindings** are outside the simulator mark's scope: the mark is carried by bindings made by `bind`. The battery's `board()` bindings are the equivalence fittings that hold R-2, and they are emulated.
- **The gds-viz figure's temporal wiring** is drawn with self-loops, as gds-viz draws it: counted from the file, 2 of the 48 edges of `figures/gds-spec.mmd` join a node to itself. The 21:19 call named the functional step figures, whose cross-step wires are drawn from the previous step; the stage view and the loop view have none.
- **Unit-commit bundling.** The commits cbb67f0a (U7a, U7b, U15) and 2ed4f207 (U8d, U9, U10) each carried several units and exceeded 600 non-test lines; the ACE re-stated the rule at 23:23 (about 600 lines of non-test code a unit, one fresh review a unit). The reviews happened per unit, and the ACE's rule applies from there.
- **`Jobs` and dependencies added: none.** `git diff aeaa73c2..HEAD -- pyproject.toml uv.lock` is empty; the spec group is unchanged.
- **No AI attribution** appears in any commit or record of this package.

## Recommendation

**I recommend acceptance, with the proposed record revisions and the notes above for his decision, on the condition that R-15 holds on the final head.** The reasons:

- D-1 to D-11 exist; D-9 is this record.
- R-1 to R-14 and R-16 to R-18 are met on the battery run for this report (1032 logical tests passed; the requirements, glossary and figures checks exit 0; 52 of the 54 requirements tested and 2 by inspection) and on the ten fresh reviews.
- The whole-package review, R10, found WP14d at good enough. Its one major finding (F-1, `sigma_reads`) is fixed in U24, with a test that holds the fix; its minor points are ruled and recorded.
- No non-goal was touched; no dependency was added; `src/` is unchanged.
- Every finding is fixed or ruled with a reason, and nothing is deferred; what goes to WP15 is the physical-level list, which the logical records themselves name.

The condition is R-15: `scripts/check.sh --full` must pass from the main checkout, and Linux CI must be green, on the final head of `dev`. R-15: pending: `scripts/check.sh --full` and Linux CI on cbad1d94.

**What he decides.** One act: acceptance of WP14d as it stands, conditional on R-15. Accepting takes the readings above as noted, and approves the proposed record revisions unless he names an exception: striking one removes that item and nothing else.

Acceptance is the chief engineer's act, recorded in `WP14d-decisions.md`. This report does not accept the work.

## Gaps

Each gap is stated with its disposition proposed; none is deferred.

| Gap | Disposition | Reason or follow-up |
|---|---|---|
| R-15: the full check and Linux CI on the final head | Pending | The PM fills the placeholder in R-15 and in "Recommendation" |
| LR-6c and LR-39 are verified by inspection only | Accept as is | LR-6c is the reviewer's read of D-1 to D-3 against the spec, FA-1 and the decisions (R1, R10). LR-39 says no block takes or returns a strategy, which no test can show |
| R-14's fresh-reviewer clause | Accept as is, with the PM's confirmation | My checks of the README are mechanical (44 rows, 56 cited tests present). R10 ran while the README was being written; the PM confirms that R10, or a re-check, read the committed file |
| The findings of R1 to R6 are not counted in any decisions row | Accept as is | The fixes are named in the commit subjects; the later rounds (R7 to R10) are in the decisions rows with their rulings |
| Units bundled over 600 non-test lines (cbb67f0a, 2ed4f207) | Accept as is, noted for him | The reviews were per unit; the rule is re-stated and applies from 23:23 |
| The gds-viz figure shows 2 self-edges | Accept as is, noted for him | It is gds-viz's drawing of the bridge's temporal wiring; the stage and loop views, and the functional step figures, have none |
| Eight board configuration options | His decision | The price of R-2; "Proposed record revisions" |
| The proposed record revisions (free reads, C-B2, the envelope's time, spec 7.3 rows 1 and 2, the physical-level list, FA-1 section 7) | His decision | Proposed above; none is made |
| The physical-level items (custodian-owned versions, unguessable job tickets, LR-17, the link of an entry, the schema version, the parameterised listing row) | Follow-up work package | WP15, which the ACE has scoped |
