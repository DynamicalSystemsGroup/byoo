# The logical requirements

Generated from `requirements.yaml` by `spec/logical/requirements.py`; do not edit by hand (WP14d, D-7, R-13).
Each requirement states what the logical architecture must do or refuse, at the functional and logical level,
and traces to a functional requirement (`FR-n` of `notes/mission-2/functional/requirements.yaml`), to FA-1 or
to a ruling of the chief engineer by time. It serves a requirement of the scope (`R-n`) and is verified by a
test or by inspection. Status: **tested**, every test it names exists; **planned**, a later unit writes the
tests it names, whose names are the intended ones; **inspection**, verified by inspection alone.

54 requirements: 22 tested, 30 planned, 2 by inspection; the planned ones name 45 tests, some of which exist.

## Requirements

| Id | Requirement | Traces to | Serves | Verified by | Status |
|---|---|---|---|---|---|
| LR-1 | The board shall classify each of the twenty blocks exactly once, as soldered, a base component or a slot, consistently with the block's tier: abstract blocks soldered, concrete blocks base components or policy slots, bound blocks slots of the sensor, actuator, processor, custodian or unassigned kind. | FR-46, FR-47, 18:08, 18:14 | R-1 | `test_every_block_is_classified_exactly_once`; `test_each_classification_is_consistent_with_the_blocks_tier`; `test_the_kinds_are_the_boards_six`; `test_the_boards_kinds_are_the_expected_ones_block_by_block` | tested |
| LR-2 | A class shall wire nothing: every block but the slots shall be filled by the base, soldered or as a component driven by the class's declarations in forms the base fixes, and a class shall declare data and fill slots only. | FR-67, FR-47, 18:08, 18:14 | R-1, R-3 | `test_the_reduced_example_defines_no_block_body_wire_or_port_type`; `test_the_reduced_example_is_clean` | tested |
| LR-3a | The minimal class, reduced to its slots, shall give on the board the same value on every port at every step, hence the same decisions, writes, events and entries, as its functional filling, under outside change and under silent systems alike. | FR-11, FR-46, FR-66 | R-2 | `test_the_reduced_class_gives_the_same_value_on_every_port_at_every_step`; `test_outside_change_and_silent_systems_give_the_same_values`; `test_the_reduced_binding_reduces_to_the_same_blocks_as_the_functional_one` | tested |
| LR-3b | Each of the other worked examples (letters, eligibility, traceability, game, sensing), reduced to its slots, shall give on the board the same decisions, writes, events and entries as its functional filling. | FR-11, FR-46, FR-66 | R-2 | `test_each_reduced_example_gives_the_same_decisions_writes_events_and_entries_as_its_functional_filling` | planned |
| LR-4 | A part or coupling a class leaves null shall make its blocks take their null fillings, a constant output of the empty declarations, and a socket left empty shall still output a constant. | FR-12, FR-18, FR-11 | R-1, R-2 | `test_a_part_left_null_takes_its_null_filling`; `test_a_pipeline_bound_while_logging_is_null_is_refused_with_a_clear_message` | tested |
| LR-5a | A reduced example shall fill only slots: it shall define no block body, wire, port type or structural name, and shall pass a function to the base only as the content of a declared policy slot. | FR-67, FR-46, 18:08 | R-3 | `test_the_reduced_example_is_clean`; `test_each_way_round_the_rule_is_caught`; `test_a_function_passed_to_a_declaration_or_in_a_table_is_a_slot`; `test_a_function_used_beside_its_table_is_caught_with_its_place` | tested |
| LR-5b | The sensing example, reduced to its slots, shall still handle a sensor's anomaly by declarations alone: a jump refuses acceptance, flagging moves the case to corroboration, and a second source confirms or contradicts. | FR-8, FR-54, 17:54, 17:56 | R-3 | `test_the_reduced_sensing_example_handles_its_anomaly_by_declarations_alone` | planned |
| LR-6a | The board shall be the functional step plus exactly the additions of FA-1: twenty blocks, the functional wires plus W-54 and W-55 and the loosened W-25 and W-26, the closed-loop wire CL-5, the new and widened types, and no other block, wire, type or tier. | FA-1, FR-46 | R-4 | `test_the_step_has_exactly_the_functional_blocks`; `test_the_wires_are_the_functional_ones_plus_w54_and_w55_and_w25_w26_uncoupled`; `test_links_w54_w55_and_cl5_are_the_literal_wires_of_fa1`; `test_the_types_are_the_functional_ones_plus_the_new_and_the_widened`; `test_the_new_ports_are_those_of_fa1_and_no_others`; `test_the_arcs_are_the_functional_ones_plus_fa1s_three_and_the_tables_agree` | tested |
| LR-6b | The FA-1 step shall build and pass the verification of the specification-graph translation with only the expected warnings. | FR-66, FA-1 | R-4, R-12 | `test_the_fa1_step_passes_gds_core` | tested |
| LR-6c | Each item of the board, the boundaries and the crew stations shall derive from the functional specification, FA-1 or a direction, and none shall add a block, wire, type or tier. | FA-1, 19:13, 19:16 | R-4 | inspection: the fresh reviewer's read of D-1 to D-3 against the specification, FA-1 and the decisions | inspection |
| LR-7 | Every bound block, port and store shall belong to exactly one of the four boundaries (operators, world, command, custodian), a block of the base to none, and the reply's two FA-1 ports to the operators. | 17:27, 17:36, 19:16, FA-1 | R-5 | `test_every_bound_block_port_and_store_is_at_exactly_one_boundary`; `test_each_bound_block_and_port_is_at_its_own_boundary_and_listing_evaluation_at_operators`; `test_no_item_of_a_concrete_or_abstract_block_has_a_boundary_but_the_two_reply_ports` | tested |
| LR-8 | The credential shall leave no boundary but the operators' into identify: only request, identify and listing evaluation shall have a port of that type, and no result, event, payload or entry shall carry one. | FR-40a, FR-40b | R-5 | `test_o1_k3_only_request_and_identify_have_a_credential_port_and_nothing_carries_one_out` | tested |
| LR-9 | Permission shall never read who the actor is: the role check shall take only the proposal, the roles and the positions. | FR-42, 19:43 | R-5 | `test_o2_the_role_check_reads_no_actor` | tested |
| LR-10 | Nothing from an operator, from command or from identity shall reach the world except a write on a permit through land: no wire shall join request or identify to land or observe. | FR-55, FR-1b, 17:27, 17:30 | R-5 | `test_o3_c1_w6_nothing_reaches_the_world_from_request_or_command_or_identify`; `test_w3_land_is_reached_by_a_decision_from_decide_alone` | tested |
| LR-11 | Only observe and land shall have a port of the world's type, so that no check and no decision reads the domain state. | FR-1b, FR-2 | R-5 | `test_w1_only_observe_and_land_have_a_world_port` | tested |
| LR-12 | The disturbance shall enter land alone: the only wire out of the disturbance input shall be the one into land. | FR-4 | R-5 | `test_w2_the_disturbance_enters_land_alone` | tested |
| LR-13 | Only advance shall output the held state, and the last measurement that observe carries shall feed a check alone, never a write to the measured losses. | FR-30, FR-31 | R-5 | `test_w5_only_advance_outputs_the_held_state_and_observe_last_feeds_only_a_check` | tested |
| LR-14 | Command shall reach no request, land or advance and shall act only through an operator role or by redeclaration; a view of command shall reach no check, decision or update. | 17:27, 17:30, 17:36, FR-34, FR-41 | R-5 | `test_o3_c1_w6_nothing_reaches_the_world_from_request_or_command_or_identify`; `test_c2_k1_k2_o7_the_persisting_blocks_feed_nothing_and_no_control_action_feeds_a_check` | tested |
| LR-15 | The record shall feed no check: no wire from a persisting block, store or event shall reach any check, decide or the update, and the operators shall read the record only through a read action or a view of command. | FR-34, 19:13 | R-5 | `test_c2_k1_k2_o7_the_persisting_blocks_feed_nothing_and_no_control_action_feeds_a_check` | tested |
| LR-16 | The custodian shall reach no decision: decide shall be fed by the checks and the losses alone, the only custodian output leading to it being the identity verdict and the oracles' losses. | FR-55, 17:36, 19:16 | R-5 | `test_k1_decide_is_fed_by_the_checks_and_the_losses_alone` | tested |
| LR-17 | An instance shall run only declared policy versions, each envelope shall name the versions it ran under, and a redeclaration shall take effect only as a new version. | 19:12, FR-33, FR-36 | R-5, R-6 | `test_an_instance_refuses_an_undeclared_policy_version_and_each_envelope_names_its_version` | planned |
| LR-18 | Each open item named by the boundaries record and each row of the functional specification's logical hand-off shall be settled, or listed for the physical level with its reason, and none shall be left open. | 19:13, 19:16, FA-1 | R-6 | `test_every_hand_off_row_has_one_disposition_settled_or_physical_with_a_reason`; inspection: the fresh reviewer's read of D-2 section 7 | planned |
| LR-19 | Each of the four boundaries shall state its basic affordances and what may never cross it as structural facts a test can read from the step and the declarations, and no boundary shall carry a feature beyond them. | 17:27, 17:36, 19:16 | R-4, R-5 | `test_each_never_crosses_statement_names_its_boundary_and_a_structural_fact` | planned |
| LR-20 | Forecasts and analysis shall affect decisions only through declared checks and the operators: no processed result or estimate shall be written as a measurement or an observation, no wire shall carry one to decide, land or advance, and only the measurement action shall write the measured losses. | FA-1 I-1, FR-28, FR-30, FR-31, 18:37 | R-8 | `test_o6_w4_k4_no_prediction_reaches_decide_land_or_advance_or_the_world_as_a_measurement`; `test_logical_fa1_no_processed_wire_reaches_decide_land_or_advance`; `test_logical_fa1_an_execute_never_writes_y_or_the_domain`; `test_logical_fa1_a_result_reaches_a_decision_only_through_a_declared_check` | planned |
| LR-21 | A processed result that informed an action shall be recorded exactly when a logging rule names the decision kind or the verbose mode is on, and otherwise nothing shall be persisted. | FA-1 I-1, FR-33, FR-38, FR-35, 18:35 | R-8 | `test_logical_fa1_w55_records_the_processed_result_when_named_or_verbose` | planned |
| LR-22 | A read, and by default an execute, shall land but write nothing and move no case, leaving the domain state, the positions and the measured losses unchanged; a logging rule naming the landing's kind shall record it, and otherwise none shall be persisted. | FA-1 I-2, FA-1 item 2, FR-6, 19:39 | R-8 | `test_logical_fa1_a_read_lands_writing_nothing_and_moving_no_case`; `test_logical_fa1_an_execute_lands_writing_nothing_and_moving_no_case`; `test_logical_fa1_a_rule_naming_the_landing_kind_records_it` | planned |
| LR-23 | Reply shall return a listing or an execute's result, a ruling included, only on a permit, and filtered to the permit's proposal; a refused read or execute, for each refusal kind, shall return neither. | FA-1 I-3, FR-55, FR-52a | R-8 | `test_o5_reply_processed_is_fed_by_loss_evaluation_alone_and_decide_takes_no_processed`; `test_logical_fa1_reply_returns_a_listing_or_result_only_on_a_permit`; `test_logical_fa1_reply_filters_the_result_to_the_permits_proposal` | planned |
| LR-24 | The listing that reply returns shall be the listing of the actor whose request is at the index, and never another actor's. | FA-1 I-4, FR-60, FR-65 | R-8 | `test_logical_fa1_cl5_carries_the_listing_of_the_actor_processed` | planned |
| LR-25 | The logical run shall run listing evaluation, so that a granted read returns its rows with the values of the relevant information; only section 4's step alone shall null-fill the reply's listing port, and that port shall be fed by CL-5 in the loop. | FA-1 I-5, FR-48, FR-60, FR-68 | R-8 | `test_cl5_is_a_closed_loop_link_from_listing_evaluation_to_reply_at_the_same_index`; `test_the_full_class_reduces_to_the_step_and_reply_listing_is_loop_fed`; `test_logical_fa1_a_granted_read_returns_its_rows_in_the_logical_run`; `test_logical_fa1_section4_step_alone_null_fills_the_listing_port` | planned |
| LR-26 | Reads and executes shall be refused like any action, as not permitted to the role, not afforded or broken by a rule, and a read or execute shall be recorded exactly when a rule names its kind or the verbose mode is on. | FA-1 item 2, 18:17, 19:39, FR-52a, FR-8 | R-8 | `test_a_read_or_execute_not_granted_or_not_afforded_is_refused_like_any_action` | planned |
| LR-27 | A granted read shall return the values of the relevant information of its actions: for the case, the observation's records with token, source and time, the position and the measured losses with their index, exact where the state holds them. | FA-1 item 1, FA-1 item 2, FR-54, FR-60, 18:16, 18:17 | R-8 | `test_a_granted_read_returns_the_values_of_rel_with_token_source_and_time` | planned |
| LR-28 | W-54 and W-55 shall exist exactly when an execute is declared, and W-25 and W-26 shall also exist with an execute where the process-metric and domain-metric couplings are null, and in no minimal class that declares none. | FA-1, FR-17, FR-23, FR-46 | R-4, R-8 | `test_w25_and_w26_stay_with_an_execute_where_c_k3_and_c_k4_are_null_and_w54_w55_with_them`; `test_logical_fa1_w54_and_w55_exist_exactly_with_an_execute` | planned |
| LR-29 | Processed and Listing shall be abstract, the widened types shall keep their tiers, and no block shall use a type of a tier farther from the base than its own. | FA-1, FR-47 | R-4 | `test_logical_fa1_the_new_types_have_the_abstract_tier_and_pass_the_tier_check` | planned |
| LR-30 | Every action shall declare its kind (write, read or execute) and its relevant information; the expected-loss execute and any other execute shall be named by the four hooks (when, scope, process, interpret), and the board, not the user's processor, shall attach the scoped context. | FA-1 item 1, FA-1 item 2, FA-1 item 3, 18:25, 18:26, 19:39 | R-8, R-9 | `test_the_hooks_name_an_execute_and_the_board_attaches_the_scoped_context` | planned |
| LR-31a | The expected-loss execute shall return, for one candidate or several, the prediction and the predicted change as the step computes them under a rule, and by the functional formula otherwise, reaching reply on W-54 and the record on W-55 and W-31. | FA-1 item 3, FR-28, 18:26, 18:38 | R-9 | `test_logical_fa1_the_estimate_is_computed_for_any_considered_action`; `test_the_game_what_if_gives_the_worked_changes_and_the_ranking_of_crew_stations` | planned |
| LR-31b | A battery of at least two simulator-bound runs shall return analysis data, directly and through a later execute that asks the processor holding the job, with no job result stored by byoo. | FA-1 item 2, FR-63, 18:20, 18:25, 18:35 | R-9 | `test_a_battery_of_two_simulator_runs_returns_analysis_data_directly_and_through_a_later_execute` | planned |
| LR-32 | Considering one candidate action or several shall be an execute, an affordance granted and afforded like any action, that returns each candidate's result to inform the choice and moves no case. | FA-1 item 2, 18:38, 19:39 | R-8, R-9 | `test_considering_several_candidates_returns_one_result_each_in_order_and_moves_no_case` | planned |
| LR-33 | A seat's view, per role and stage, shall be generated from the class's declarations alone: its knobs as the grant slice, its live knobs as those afforded at the position, its procedures as the interlocks, destination and write scope of each, and its panel as the union of the relevant information over the granted actions. | FA-1 item 1, FR-5, FR-8, FR-14, 18:13, 18:16 | R-7 | `test_the_generated_seat_tables_equal_the_records_tables_for_the_five_examples`; `test_logical_fa1_the_panel_is_the_union_of_rel_over_granted_actions` | planned |
| LR-34 | A declared relevant information of an action shall replace the default whole, the default being the action's guard reads, its writes and the positions, with the measured losses where a guard reads them and for the measurement. | FA-1 item 1, 18:16 | R-7 | `test_a_declared_rel_replaces_the_default_whole_on_one_action_of_each_of_two_examples` | planned |
| LR-35 | A seat's panel shall lie in the declared variables, the positions and the measured losses, and shall name no log, store or credential; a seat that holds a panel and no read grant, or a knob never afforded, shall be a diagnostic of the class and never a refusal. | FA-1 item 1, FR-34, FR-40b, FR-57 | R-7 | `test_every_panel_lies_in_the_closed_set_and_the_diagnostics_never_refuse` | planned |
| LR-36 | A seat's view shall be the same in simulator and in flight, and under a second source of sensors and actuators: a function of the class, with only the source of the numbers changed. | FA-1 item 1, 18:13 | R-7, R-10 | `test_a_seats_view_is_identical_under_a_second_emulated_source` | planned |
| LR-37 | The seat views of each role-bearing example shall be drawn from the same derivation, and the figures shall regenerate unchanged. | 18:13, 18:27 | R-7, R-11 | `test_the_seat_figure_per_role_bearing_example_regenerates_unchanged` | planned |
| LR-38 | On a class with re-entry and no terminal stage, a drifting world and conflicting losses, a scripted operator shall read, consider alternatives, choose and land over a simulator-bound run, the choice differing from the one without the considering result, and the measured loss shall follow, exercising CL-3 to CL-5. | FA-1 item 2, FR-59, FR-63, 18:13, 18:37, 18:38, 18:40 | R-16 | `test_logical_fa1_the_loop_closes_through_the_crew`; `test_the_choice_with_the_considering_result_differs_from_the_choice_without_it` | planned |
| LR-39 | byoo shall hold no strategy: an operator's choice, a person's, an agent's or a scripted one, shall be outside the base, and the base shall make no actor's choice. | FR-59, 18:13, 18:37 | R-16 | inspection: no block of the board takes or returns a strategy; request has no input inside the step | inspection |
| LR-40 | One class shall be bound to an emulated world in testing and to real sensors and actuators in operation, unchanged; every battery binding shall be marked simulator, and an example's sensors and actuators shall rebind to a second source. | FR-62, 17:46, 18:13 | R-10 | `test_an_examples_sensors_and_actuators_rebind_to_a_second_source_with_the_class_unchanged`; `test_every_battery_binding_is_marked_simulator` | planned |
| LR-41 | The emulated world shall supply the disturbance apart from the sensors, so that one sensor can be faulted alone, and shall drift or depart from the declared writes by default. | FR-4, FR-62, 17:36, 18:13 | R-10 | `test_a_sensor_can_be_faulted_alone_and_the_emulated_world_drifts_by_default` | planned |
| LR-42 | Time shall be salient in one example: an emulated physical process with time and rates as declared domain variables read by sensors, a deadline guard, a loss on time-to-threshold, and a process rule that affords a check-up a set time after a stage-entry time written as a declared domain write. | FR-5, FR-65, 19:23, 19:26, 19:28 | R-17 | `test_the_tank_example_reads_time_and_rates_as_declared_variables_and_afford_a_check_up_after_a_set_time` | planned |
| LR-43 | A clock read shall be a sensor, in the canonical ISO 8601 form, and the custodian's clock sensor shall stamp each log envelope's time and be bindable by any class; byoo shall hold no clock of its own. | FR-65, FR-33, 19:26, 19:29, 19:31 | R-17 | `test_a_clock_read_is_a_sensor_in_iso_8601_and_the_envelope_time_is_the_custodians` | planned |
| LR-44 | Each common policy of the placement guide shall be expressed in a test class by filling only its named slots, and any that cannot be shall be listed with its reason, person-level separation of duty being one. | FR-14, FR-17, 19:43, 19:45, 18:14 | R-18 | `test_each_placed_policy_is_expressed_by_filling_only_its_named_slots_or_listed_with_its_reason` | planned |
| LR-45 | The stage view and the loop view shall be generated from the step and its loop, regenerate unchanged, and place each block in one stage of the functional order of checks, with the rule check beside the estimate it reads, so that the stages form an acyclic chain. | FR-50, FR-64, 18:27 | R-11 | `test_the_figures_regenerate_with_no_difference`; `test_every_block_is_in_exactly_one_stage`; `test_the_stage_graph_is_an_acyclic_chain`; `test_the_rule_check_is_placed_with_the_estimate_it_reads` | tested |
| LR-46 | In the stage view a wire that carries only a verdict shall fold into the gate, a record flow into the record stage, and each slot shall be drawn as a socket by the board's classification and annotated with its boundary. | FR-46, 18:08, 18:27 | R-11 | `test_verdict_only_wires_are_folded_into_gates`; `test_record_flows_are_folded_into_the_record_stage`; `test_slot_markers_equal_the_boards_classification`; `test_the_boundaries_are_annotations` | tested |
| LR-47 | In the stage view, the loop view and the functional step figures, every cross-step wire shall be drawn once, from the previous step to its consumer, with no self-loop and no dangling edge. | FR-49, FR-64, FR-66, 21:19 | R-11 | `test_no_stage_view_wire_is_a_self_loop_or_dangles`; `test_each_cross_step_wire_appears_once_from_a_previous_step_node`; `test_the_loop_shows_the_operators_the_step_and_the_world`; `test_no_self_loop_and_no_dangling_edge`; `test_each_cross_wire_once_from_previous_step_to_consumer`; `test_influence_no_self_loop_and_no_dangling_edge`; `test_influence_lagged_arcs_drawn_from_a_previous_step_stub` | tested |
| LR-48 | The figure of the verified specification-graph translation shall regenerate unchanged, and the translation shall keep every block and every wire. | FR-66, 18:27 | R-12 | `test_the_gds_figure_is_gds_viz_of_the_verified_spec`; `test_the_translation_keeps_every_block_and_wire` | tested |
| LR-49 | Each logical requirement shall trace to a functional requirement, to FA-1 or to a direction by time, with the planned tests named and counted, and each new term shall be defined once, clash with no term or symbol of the functional glossary, and be disambiguated where a word is shared. | FR-57, 18:28 | R-13 | `test_every_requirement_traces_to_an_existing_functional_requirement_fa1_or_a_ruling_time`; `test_every_term_is_unique_and_clashes_with_no_functional_term_or_symbol`; `test_a_requirement_marked_tested_names_only_existing_tests` | tested |

## The scope's requirements

| Scope | Logical requirements | Count |
|---|---|---|
| R-1 | LR-1, LR-2, LR-4 | 3 |
| R-2 | LR-3a, LR-3b, LR-4 | 3 |
| R-3 | LR-2, LR-5a, LR-5b | 3 |
| R-4 | LR-6a, LR-6b, LR-6c, LR-19, LR-28, LR-29 | 6 |
| R-5 | LR-7, LR-8, LR-9, LR-10, LR-11, LR-12, LR-13, LR-14, LR-15, LR-16, LR-17, LR-19 | 12 |
| R-6 | LR-17, LR-18 | 2 |
| R-7 | LR-33, LR-34, LR-35, LR-36, LR-37 | 5 |
| R-8 | LR-20, LR-21, LR-22, LR-23, LR-24, LR-25, LR-26, LR-27, LR-28, LR-30, LR-32 | 11 |
| R-9 | LR-30, LR-31a, LR-31b, LR-32 | 4 |
| R-10 | LR-36, LR-40, LR-41 | 3 |
| R-11 | LR-37, LR-45, LR-46, LR-47 | 4 |
| R-12 | LR-6b, LR-48 | 2 |
| R-13 | LR-49 | 1 |
| R-14 | not covered | 0 |
| R-15 | not covered | 0 |
| R-16 | LR-38, LR-39 | 2 |
| R-17 | LR-42, LR-43 | 2 |
| R-18 | LR-44 | 1 |

## Scope requirements with no logical requirement

| Scope | Reason |
|---|---|
| R-14 | D-8's map of the directions to where they live is a document a fresh reviewer checks; it states no behaviour of the logical architecture. |
| R-15 | The full check and the green continuous integration on the development branch are the package's gate, cited in D-9; they constrain the repository, not the architecture. |

## Tests named by the planned requirements

| Test | Requirements |
|---|---|
| `tests/logical/test_logical_binding.py::test_a_sensor_can_be_faulted_alone_and_the_emulated_world_drifts_by_default` | LR-41 |
| `tests/logical/test_logical_binding.py::test_an_examples_sensors_and_actuators_rebind_to_a_second_source_with_the_class_unchanged` | LR-40 |
| `tests/logical/test_logical_binding.py::test_every_battery_binding_is_marked_simulator` | LR-40 |
| `tests/logical/test_logical_core.py::test_cl5_is_a_closed_loop_link_from_listing_evaluation_to_reply_at_the_same_index` | LR-25 |
| `tests/logical/test_logical_core.py::test_o5_reply_processed_is_fed_by_loss_evaluation_alone_and_decide_takes_no_processed` | LR-23 |
| `tests/logical/test_logical_core.py::test_o6_w4_k4_no_prediction_reaches_decide_land_or_advance_or_the_world_as_a_measurement` | LR-20 |
| `tests/logical/test_logical_core.py::test_the_full_class_reduces_to_the_step_and_reply_listing_is_loop_fed` | LR-25 |
| `tests/logical/test_logical_core.py::test_w25_and_w26_stay_with_an_execute_where_c_k3_and_c_k4_are_null_and_w54_w55_with_them` | LR-28 |
| `tests/logical/test_logical_examples_reduced.py::test_each_reduced_example_gives_the_same_decisions_writes_events_and_entries_as_its_functional_filling` | LR-3b |
| `tests/logical/test_logical_examples_reduced.py::test_the_reduced_sensing_example_handles_its_anomaly_by_declarations_alone` | LR-5b |
| `tests/logical/test_logical_fa1_crew_loop.py::test_logical_fa1_the_loop_closes_through_the_crew` | LR-38 |
| `tests/logical/test_logical_fa1_crew_loop.py::test_the_choice_with_the_considering_result_differs_from_the_choice_without_it` | LR-38 |
| `tests/logical/test_logical_fa1_expected_loss.py::test_a_battery_of_two_simulator_runs_returns_analysis_data_directly_and_through_a_later_execute` | LR-31b |
| `tests/logical/test_logical_fa1_expected_loss.py::test_considering_several_candidates_returns_one_result_each_in_order_and_moves_no_case` | LR-32 |
| `tests/logical/test_logical_fa1_expected_loss.py::test_logical_fa1_the_estimate_is_computed_for_any_considered_action` | LR-31a |
| `tests/logical/test_logical_fa1_expected_loss.py::test_the_game_what_if_gives_the_worked_changes_and_the_ranking_of_crew_stations` | LR-31a |
| `tests/logical/test_logical_fa1_expected_loss.py::test_the_hooks_name_an_execute_and_the_board_attaches_the_scoped_context` | LR-30 |
| `tests/logical/test_logical_fa1_invariants.py::test_logical_fa1_a_granted_read_returns_its_rows_in_the_logical_run` | LR-25 |
| `tests/logical/test_logical_fa1_invariants.py::test_logical_fa1_a_read_lands_writing_nothing_and_moving_no_case` | LR-22 |
| `tests/logical/test_logical_fa1_invariants.py::test_logical_fa1_a_result_reaches_a_decision_only_through_a_declared_check` | LR-20 |
| `tests/logical/test_logical_fa1_invariants.py::test_logical_fa1_a_rule_naming_the_landing_kind_records_it` | LR-22 |
| `tests/logical/test_logical_fa1_invariants.py::test_logical_fa1_an_execute_lands_writing_nothing_and_moving_no_case` | LR-22 |
| `tests/logical/test_logical_fa1_invariants.py::test_logical_fa1_an_execute_never_writes_y_or_the_domain` | LR-20 |
| `tests/logical/test_logical_fa1_invariants.py::test_logical_fa1_cl5_carries_the_listing_of_the_actor_processed` | LR-24 |
| `tests/logical/test_logical_fa1_invariants.py::test_logical_fa1_no_processed_wire_reaches_decide_land_or_advance` | LR-20 |
| `tests/logical/test_logical_fa1_invariants.py::test_logical_fa1_reply_filters_the_result_to_the_permits_proposal` | LR-23 |
| `tests/logical/test_logical_fa1_invariants.py::test_logical_fa1_reply_returns_a_listing_or_result_only_on_a_permit` | LR-23 |
| `tests/logical/test_logical_fa1_invariants.py::test_logical_fa1_section4_step_alone_null_fills_the_listing_port` | LR-25 |
| `tests/logical/test_logical_fa1_invariants.py::test_logical_fa1_w55_records_the_processed_result_when_named_or_verbose` | LR-21 |
| `tests/logical/test_logical_fa1_panel_and_types.py::test_logical_fa1_the_new_types_have_the_abstract_tier_and_pass_the_tier_check` | LR-29 |
| `tests/logical/test_logical_fa1_panel_and_types.py::test_logical_fa1_the_panel_is_the_union_of_rel_over_granted_actions` | LR-33 |
| `tests/logical/test_logical_fa1_panel_and_types.py::test_logical_fa1_w54_and_w55_exist_exactly_with_an_execute` | LR-28 |
| `tests/logical/test_logical_placement.py::test_each_placed_policy_is_expressed_by_filling_only_its_named_slots_or_listed_with_its_reason` | LR-44 |
| `tests/logical/test_logical_records.py::test_an_instance_refuses_an_undeclared_policy_version_and_each_envelope_names_its_version` | LR-17 |
| `tests/logical/test_logical_records.py::test_each_never_crosses_statement_names_its_boundary_and_a_structural_fact` | LR-19 |
| `tests/logical/test_logical_records.py::test_every_hand_off_row_has_one_disposition_settled_or_physical_with_a_reason` | LR-18 |
| `tests/logical/test_logical_seats.py::test_a_declared_rel_replaces_the_default_whole_on_one_action_of_each_of_two_examples` | LR-34 |
| `tests/logical/test_logical_seats.py::test_a_granted_read_returns_the_values_of_rel_with_token_source_and_time` | LR-27 |
| `tests/logical/test_logical_seats.py::test_a_read_or_execute_not_granted_or_not_afforded_is_refused_like_any_action` | LR-26 |
| `tests/logical/test_logical_seats.py::test_a_seats_view_is_identical_under_a_second_emulated_source` | LR-36 |
| `tests/logical/test_logical_seats.py::test_every_panel_lies_in_the_closed_set_and_the_diagnostics_never_refuse` | LR-35 |
| `tests/logical/test_logical_seats.py::test_the_generated_seat_tables_equal_the_records_tables_for_the_five_examples` | LR-33 |
| `tests/logical/test_logical_seats.py::test_the_seat_figure_per_role_bearing_example_regenerates_unchanged` | LR-37 |
| `tests/logical/test_logical_time.py::test_a_clock_read_is_a_sensor_in_iso_8601_and_the_envelope_time_is_the_custodians` | LR-43 |
| `tests/logical/test_logical_time.py::test_the_tank_example_reads_time_and_rates_as_declared_variables_and_afford_a_check_up_after_a_set_time` | LR-42 |
