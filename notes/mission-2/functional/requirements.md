# The functional requirements

Generated from `requirements.yaml` by `spec/functional/requirements.py`; do not edit by hand
(WP14c, D-4). Each requirement traces to the conceptual architecture (`conceptual.md`, `CON-n`)
and, where one applies, to a mission requirement (`MISSION-2.md`). It is realised by sections of
`spec.md` (§) and by blocks and wires of the executable step (`spec/functional/byoo.py`), and
verified by a test under `tests/functional/` or by inspection. Tiers: abstract (fixed by the base),
concrete (declared by a class), bound (supplied by an instance); blank where a requirement spans
tiers. A group requirement, realised by the whole step, is marked (group). Ids are stable: a split
requirement takes letter suffixes, and a merged one is retired (listed at the end), never reused.

63 requirements, 11 ids retired; 31 conceptual statements, 2 of them untraced with a reason; 20 blocks; 53 wires.

## Requirements

| Id | Requirement | Traces to | Realised by | Verified by | Departure | Tier |
|---|---|---|---|---|---|---|
| FR-1a | The functional architecture shall take the state to be x = (ξ, σ, y): the domain state as the world's systems hold it, every case's position, and the last measurement with the index it landed at; with no metric part, Y_∅ = {∅} and the state reduces to (ξ, σ). | CON-6, CON-23 | §1.2, §4.4; land; advance; W-47 to W-52 | `test_the_counts_are_the_spec_s`; inspection: spec.md 1.2, the state space and its object table | DEP-1 | abstract |
| FR-1b | byoo shall hold and compute only σ and y; it shall never hold, rebuild or compute ξ, which the systems hold, apply the writes to and answer for. | CON-5 | §1.2, §1.4, §4.4; advance; W-49 to W-52 | `test_the_wiring_rules_hold`; inspection: spec.md 1.4, the paragraph after the update table |  |  |
| FR-2 | The step shall condition every check and decision on the belief x̂ = (ξ̂, σ, y), whose domain part is an observation of the variables the checks need, each value with its token, source and time; only the bound blocks observe and land shall read ξ. | CON-5, CON-6, CON-8, mission R-6 | §1.1, §1.2, §4.3; observe; land; W-47, W-48 | `test_the_wiring_rules_hold` |  | bound |
| FR-3 | The domain part shall accept optional declarations of the variables the world changes outside byoo, K^ext, and of the transitions the world admits, Υ_D, and shall read their absence as "anything may change"; outside change shall be a disturbance within them, which byoo notices and never overwrites. | CON-7, mission R-6 | §1.3; disturbance input; land; W-37 | `test_the_wiring_rules_hold`; `test_the_disturbance_tag_lets_dst001_refuse_a_disturbance_into_a_policy`; inspection: spec.md 1.3, the two declarations, their undeclared default and the set of outside changes | DEP-2 | concrete |
| FR-4 | The disturbances of a step, outside change w and the answering systems' dispositions ω, shall enter the update alone, through land, and shall never reach a Policy. | CON-5, CON-7 | §1.4, §4.3; disturbance input; land; W-37 | `test_the_disturbance_tag_lets_dst001_refuse_a_disturbance_into_a_policy`; `test_the_step_translates_and_passes_gds_core_verification`; `test_the_wiring_rules_hold` |  | bound |
| FR-5 | The process part shall give the laws of motion: stages and entry stages, each stage's AICC steps, statuses, actions with their parameters, the actions afforded at each position, where each action moves a case, guards and relaxation places. Stages may be re-entered and none need be final, and many cases shall run at once, as coordinates of σ. | CON-9, mission R-3 | §1.4, §4.9; intake; state check; advance; W-2, W-7 | inspection: spec.md 1.4, the process's declarations and their tiers in the object table |  | concrete |
| FR-6 | The update shall follow the cases of section 1.4: a landed action moves its case to τ_a(σ_c, p) and no other case's position; a declared outcome (deferred, staged or compensated) acts as it says and is not a refusal; and a refused, stale or undetermined action leaves σ and y as they were and changes ξ only by outside change. | CON-9, CON-25, mission R-6 | §1.4, §4.7; land; advance; W-33, W-34, W-38, W-51, W-52 | inspection: spec.md 1.4, the update table, and 4.7, the paragraph after the refusal table |  | abstract |
| FR-7 | The architecture shall keep apart what the world admits, U°(ξ), and what the protocol permits, U_α(x̂) = U_R(α, σ) ∩ U_P(x̂). Given that every instance's afforded writes lie in Υ_D, U_α(x̂) shall lie within U°(ξ) for every belief: the protocol never enlarges what the world admits. | CON-10, mission R-4 | §1.5; role check; state check; land; W-21 to W-23 | inspection: spec.md 1.5, the two admissible sets and the paragraph 'The protocol only restricts' |  | abstract |
| FR-8 | The state check shall admit an ordinary proposal only when its action is afforded at the case's position by the process and by the systems, its writes lie within the write scope, every MUST guard holds and no MUST NOT guard does. A condition that cannot be determined shall refuse as such, and SHOULD and SHOULD NOT guards shall give warnings that never block. | CON-9, CON-10, mission R-4, mission R-5 | §1.5, §4.2; state check; observe; W-7, W-18, W-21, W-23 | inspection: spec.md 1.5, the first stage U_P^1 and the notes under it |  | concrete |
| FR-9 | A relaxation shall be admitted only at a place declared for the case's position, with a rationale, when every condition holds but the guards that place departs from; the role check shall permit it through a grant of the place. | CON-9, CON-11, mission R-8 | §1.5, §2.5; state check; role check; W-6, W-7 | inspection: spec.md 1.5, the relaxation's membership, and 2.5, the name a grant reads |  | concrete |
| FR-10a | Land shall refuse as stale an action for which any token, position or measurement index that its checks or estimate read has changed by landing, and shall refuse only as stale or as cannot be determined. | CON-8, CON-10, mission R-5 | §4.7, §4.9; land; W-33, W-48, W-51 | `test_land_reads_the_permit_the_disturbance_and_the_state_it_lands_on`; inspection: spec.md 4.9, the stale test, and DEP-11 | DEP-11 |  |
| FR-10b | Where each landing makes at most one write and is conditional on every token, position and measurement index its checks and estimate read, the oracles and the authority give the same answer to the same input, and the system affordance Aff_S does not change between a check and its landing, an execution whose checks and landings interleave shall give the landed writes, positions and measured losses of the serial execution of its landed proposals, in landing order. | CON-8, CON-24 | §4.9; land; advance; W-47, W-51 | inspection: spec.md 4.9, Proposition 3 and its proof | DEP-11 |  |
| FR-11 | A class shall need only the domain and process parts: with the role, metric and logging parts null, and only their coupling C-K2, it shall reduce to section 4.8's minimal step, the plant with the process as its one check and verbose persistence only while the verbose mode is on; with C-K2 null too, to its positions-only variant, which also loses W-19. | CON-3, CON-23, mission R-1 | §2.1, §4.8; request; disturbance input; intake; identify; observe; state check; decide; land; advance; raise events; verbose persistence; reply; W-1 to W-5, W-7, W-10, W-12 to W-14, W-18, W-19, W-21, W-23, W-33 to W-42, W-47 to W-53 | `test_the_minimal_class_reduces_to_the_spec_s_reduced_step`; `test_the_positions_only_variant_also_removes_w19` | DEP-3 | concrete |
| FR-12 | A block whose part is null shall take its null filling, a constant output from the part's empty declarations (none from the loss blocks when the metric part is null), when its outputs reach the decision or the update, and shall be dropped with its wires when they reach only droppable blocks and the stores; a null block shall feed only null blocks, and a slot shall be null exactly when the part or coupling that owns it is. | CON-23, CON-25 | §4.2; role assignment; role check; loss inputs; oracle calls; loss evaluation; rule check; verbose persistence; logging rules; logging pipeline; W-27, W-28 | `test_a_null_part_that_must_stay_is_null_filled_never_left_empty`; `test_an_owned_slot_is_null_exactly_when_its_owner_is`; `test_a_null_part_feeding_a_part_that_is_not_null_is_refused` |  | abstract |
| FR-14 | When nothing restricts by role, because the role policy is null (every verified actor then holds the one role none) or because roles are declared and the role–process coupling is null (every role then holds every grant at every stage), the role check shall permit every verified actor any action the process affords, and the roles shall at most sort actors into populations. | CON-14, CON-22, mission R-16 | §2.5, §3, §4.2; role assignment; role check; W-11, W-15, W-17 | `test_the_minimal_class_reduces_to_the_spec_s_reduced_step`; `test_an_owned_slot_is_null_exactly_when_its_owner_is`; inspection: spec.md 2.5, the empty role policy, and 3, the paragraph after Proposition 1 | DEP-4 | concrete |
| FR-16 | With no logging policy, the logging rules and the logging pipeline shall be dropped and no event triggered; with the verbose mode off as well, byoo shall persist nothing, and the writes to the systems shall be the record. | CON-21, CON-23, mission R-9 | §2.4, §4.5, §4.8; verbose persistence; logging rules; logging pipeline; W-42 to W-46 | `test_the_minimal_class_reduces_to_the_spec_s_reduced_step` | DEP-9 | concrete |
| FR-17 | A coupling shall be the only way one part's map reads another part's symbols. Present, it shall add its wires and fills and never a block; null, the map that would read through it shall be constant in that argument. | CON-22, mission R-17 | §2.2, §3; role check; state check; loss inputs; rule check; logging rules; W-17, W-19, W-20, W-25, W-26, W-29, W-44, W-45 | `test_the_couplings_are_the_spec_s_table`; `test_the_wires_are_the_spec_s_tables_and_every_wire_s_types_match`; `test_conditional_wires_leave_with_their_coupling_and_an_unfed_input_is_refused` |  | concrete |
| FR-18 | Every coupling shall be optional: a class that omits one shall not be refused, its null being the one section 2.2 gives, and a coupling that touches a null part shall be null. | CON-22, CON-23 | §2.2; state check; observe; W-19 | `test_a_coupling_that_touches_a_null_part_is_null`; `test_the_positions_only_variant_also_removes_w19` | DEP-7 | concrete |
| FR-19 | The interconnection matrix shall allow at most six couplings, domain–process, domain–metric, domain–logging, process–metric, process–logging and process–role, and shall keep domain–role a structural zero, so that roles reach the domain only through the process. The other three zeros, metric–logging, metric–role and logging–role, shall rest on the coupling analysis (coupling-analysis.md 2.1), not on a conceptual statement. | CON-13, CON-22, mission R-17 | §2.2, §3; role check; logging rules; W-17, W-44, W-45 | `test_the_couplings_are_the_spec_s_table` |  | abstract |
| FR-21 | Under the process–domain coupling, conditions shall read the observation on the variables each declares, and each action's writes shall be named and lie within its write scope: Sc(s) ∩ Sc(s, q) at a position with a step, Sc(s) at a stage with none, and the scope of τ_a(∅, p) for a start action, an undeclared scope being empty. Null, the state check shall read no domain variable and no action shall write. | CON-9, CON-22 | §2.2, §3; observe; state check; W-19 | `test_the_positions_only_variant_also_removes_w19`; inspection: spec.md 2.2, the write scope and the C-K2 row |  | concrete |
| FR-23 | The process–metric coupling shall declare three reads separately, each with its own wire, present only where that declaration is non-empty: the rule map, which gates an action on its estimate (W-29); bindings of loss inputs to positions (W-25); and conditions that read the measurement, by when it landed, idx(y), or, under a declared condition read, the loss values in y (W-20), so the process can require the measurement and gate on its result. | CON-15, CON-16, CON-22, 12:29 | §2.2, §2.3, §3; state check; loss inputs; rule check; W-20, W-25, W-29 | `test_conditional_wires_leave_with_their_coupling_and_an_unfed_input_is_refused`; `test_the_wires_are_the_spec_s_tables_and_every_wire_s_types_match` | DEP-5, DEP-6 | concrete |
| FR-26 | Each loss shall be L_i(x̂) = cond_i(ℓ_i(x̂ ∘ β_i)), a non-negative real surrogate whose inputs are bound to the observation through the domain–metric coupling and to the positions through the process–metric coupling, reported against its tolerance ε_i; with neither, it reads nothing. | CON-15, CON-30, mission R-7 | §2.3, §3; observe; loss inputs; oracle calls; loss evaluation; W-25 to W-28 | `test_the_wires_are_the_spec_s_tables_and_every_wire_s_types_match`; inspection: spec.md 2.3, the loss and its object table | DEP-5 | concrete |
| FR-27 | An oracle output that is malformed or outside the non-negative reals shall refuse as malformed, an oracle that cannot evaluate as cannot be determined, and a failure of the code as a code failure, each on the port loss evaluation was computing: the rule check shall take it on the estimate as its own refusal, and decide on the losses. | CON-15, mission R-5, mission R-7 | §2.3, §4.2, §4.7; oracle calls; loss evaluation; rule check; decide; W-28 to W-30 | `test_oracle_outputs_reach_the_rule_check_on_the_estimate_and_decide_on_the_losses`; inspection: spec.md 4.2, the note after the block table, and 4.7, the refusal table |  | concrete |
| FR-28 | The estimate shall be L̂(x̂, u) = L(x̃(x̂, u)) and its change Δ(x̂, u) = L̂(x̂, u) − L(x̂), on the as-if belief x̃, which takes the values the proposal declares for its writes, not the bound effect known only at landing, and moves the case to τ_a(σ_c, p). It shall be computed only inside the check of an action in dom(rule), write nothing to the state, and reach only the rule check and raise events, never decide, land or advance. | CON-8, CON-16, mission R-7 | §2.3, §4.2, §4.6; loss inputs; oracle calls; loss evaluation; rule check; raise events; W-8, W-27 to W-29, W-31 | `test_the_wiring_rules_hold`; inspection: spec.md 2.3, the estimate and the as-if belief |  | abstract |
| FR-29 | The rule check shall apply the declared rule to the estimate, elementwise (every Δ_i ≤ 0), directional (νᵀΔ ≤ 0 for declared weights ν) or inform only (always, with the estimate shown); an action outside dom(rule), and the measurement, shall pass. | CON-16, mission R-7 | §1.5, §2.3; rule check; W-9, W-29, W-32 | inspection: spec.md 2.3, the rule forms, and 1.5, the second stage |  | concrete |
| FR-30 | Whenever the metric part is not null, the base shall supply the measurement a_y, a proposal made on demand that names no case, and the step shall treat it as section 4.6 lists: intake needs no held case; the role check needs a grant of a_y at ∅ or ∗; its affordance is ⊤; loss evaluation gives L(x̂) on the losses only; land applies the stale test and writes no system; advance writes y⁺ = (L(x̂), n) and nothing else; and its event, of a base kind, belongs to no case and carries y⁺. Loss values shall enter the state along this path alone. | CON-16, mission R-7 | §2.3, §4.6; intake; role check; observe; loss inputs; oracle calls; loss evaluation; decide; land; advance; raise events; W-30, W-34, W-41 | `test_the_wiring_rules_hold`; inspection: spec.md 4.6, the measurement's path block by block | DEP-8 | abstract |
| FR-31 | No measured loss value shall reach a check except through a declared condition read of the process–metric coupling, on W-20 into the state check: observe shall pass on from the held state only σ, idx(y) and, under that read, the values in y; and no loss, role check or log map shall read y from the belief. | CON-13, CON-16, 12:29 | §2.3, §4.3, §4.5; observe; state check; role check; loss inputs; logging rules; W-20, W-50 | `test_no_measured_loss_value_reaches_a_check` | DEP-6 | concrete |
| FR-33 | Raise events shall raise the step's raw events on every path, whatever the class declares, each with its kind, case, index and payload and attributed to the actor and its roles, which every persisted envelope carries too; the base's own kinds shall include refusals, checks, decisions, landings and the measurement, and the domain's events shall be raised, in every class, from the outside changes observe reports. | CON-11, CON-18, mission R-8, mission R-9 | §2.4, §2.5, §4.5; identify; role assignment; raise events; logging pipeline; W-12, W-16, W-35, W-39, W-41, W-53 | `test_the_blocks_are_the_spec_s_table`; `test_raise_events_receives_the_actor_and_roles_and_feeds_both_persisting_chains`; `test_an_outside_change_observe_reports_raises_an_e_d_event_a_c_k6_rule_persists`; `test_every_class_raises_one_e_d_event_per_report_and_none_once_the_action_ended`; inspection: spec.md 2.4, item 1, and 2.5, attribution to the actor |  | concrete |
| FR-34 | The record shall be byoo's record of its own behaviour, not the world's history: no check and no update shall read the raw events or a store, a ControlAction shall feed only ControlActions, and no raw event shall be carried beyond its step. | CON-18 | §2.4, §4.3, §4.4; raise events; verbose persistence; logging rules; logging pipeline; reply; W-42, W-43, W-46 | `test_the_wiring_rules_hold`; `test_the_counts_are_the_spec_s` |  | abstract |
| FR-35 | The base shall always support a verbose mode, set by the instance and on unless turned off, that persists every raw event whole, every landing and deviation included, to the verbose store; it may run in production, and while it is off verbose persistence shall leave the step. | CON-21, mission R-8 | §2.4, §4.5; verbose persistence; W-42 | `test_the_minimal_class_reduces_to_the_spec_s_reduced_step`; `test_a_null_part_that_must_stay_is_null_filled_never_left_empty` | DEP-9 | bound |
| FR-36 | Independently of the verbose mode, the logging chain shall persist the events of the kinds the class names, landings and deviations on the same terms: the logging rules trigger on N_P ∪ N_D ∪ N_B and form each payload by the log map, reading the positions only through the process–logging coupling (W-44) and the observation only through the domain–logging coupling (W-45); the logging pipeline writes each as an entry with its envelope and content hash, appended to the partition, by case and time, of each store named for it. | CON-19, CON-21, CON-22, mission R-8, mission R-9 | §2.4, §3, §4.5; observe; logging rules; logging pipeline; W-43 to W-46 | `test_the_wires_are_the_spec_s_tables_and_every_wire_s_types_match`; inspection: spec.md 2.4, items 3 and 4 and the paragraph after them | DEP-9 | concrete |
| FR-38 | The decision's event shall carry the estimate where one was computed, so a logging rule may record it as the action's justification; a class shall log an action's estimate without gating the action by declaring an inform-only rule for it. | CON-20 | §2.3, §2.4, §4.5; loss evaluation; raise events; logging rules; W-31, W-43 | `test_the_wiring_rules_hold`; inspection: spec.md 4.5, the paragraph on W-31, and 2.3, the inform-only rule |  | concrete |
| FR-39 | The step shall end in reply's result together with the entries of each persisting block in it; reply shall run beside the persisting blocks, not after them, and a store that cannot be reached shall give cannot be determined on its entries beside the result. | CON-21, CON-25 | §4.5; reply; verbose persistence; logging pipeline; W-36, W-40 | `test_reply_runs_beside_the_persisting_blocks`; inspection: spec.md 4.5, the step's outputs, and DEP-12 | DEP-12 | abstract |
| FR-40a | Identity shall enter at one point: the credential shall travel on W-1 alone into identify, which verifies it with the instance's authority. | CON-12, mission R-16 | §2.5, §4.3; request; identify; W-1 | `test_the_wiring_rules_hold` |  | bound |
| FR-40b | The credential shall never be kept, and shall never appear in an event or the log. | CON-12, mission R-16 | §2.5; identify; raise events; W-12 | `test_the_wiring_rules_hold`; inspection: spec.md 2.5, identity at the boundary |  | bound |
| FR-41 | The actor's roles shall be the union of μ over the claims the authority returns; the actor shall reach role assignment and, for attribution only, raise events, and no check shall read it. | CON-11, CON-12, mission R-16 | §2.5, §4.3; identify; role assignment; W-11, W-12 | `test_the_wiring_rules_hold`; inspection: spec.md 2.5, ρ(α) as the union of μ over the claims |  | concrete |
| FR-42 | The role check shall read only the proposal's name, the actor's roles and, under the role–process coupling, the case's stage (W-6, W-15, W-17), and shall permit when one of the roles holds a grant of that name at that stage or at every stage; so a role shall reach the domain only through the process, and an actor's ordinary proposals shall write only within its roles' reach. | CON-11, CON-13, CON-22, mission R-16 | §2.2, §2.5, §3; observe; role assignment; role check; W-6, W-15, W-17, W-22 | `test_the_wiring_rules_hold`; inspection: spec.md 2.5, the role factor U_R, and 3, Proposition 1 | DEP-10 | concrete |
| FR-43 | The role check and the state check shall commute, joined by no path and sharing no side effect. | CON-10, CON-11, mission R-16 | §4.1; role check; state check; W-22, W-23 | `test_no_path_joins_the_role_check_and_the_state_check`; inspection: spec.md 4.1, Proposition 2 and its proof |  | abstract |
| FR-46 (group) | One step shall be the state transition map h(x, η, (w, ω)) = f(x, g(x, η), (w, ω)), with exactly the twenty blocks of section 4.2 (two BoundaryActions; eleven Policies, which form g; two Mechanisms, which form f; five ControlActions, which form the output map), the 47 wires of section 4.3 and the six cross-step wires of section 4.4. | CON-24, CON-25 | §4, §4.2, §4.3, §4.4; every block; every wire | `test_the_blocks_are_the_spec_s_table`; `test_the_wires_are_the_spec_s_tables_and_every_wire_s_types_match`; `test_the_counts_are_the_spec_s`; `test_the_full_class_keeps_the_whole_step` |  |  |
| FR-47 (group) | Every block, port and data type shall have a tier, abstract, concrete or bound; a block shall use no type of a lower tier than its own; a class shall fill every concrete slot and an instance bind every bound one, and neither shall fill an abstract one. | CON-3, CON-4, CON-27, CON-28 | §4.2, §4.3; every block | `test_the_types_and_their_tiers_are_the_spec_s_table`; `test_a_block_using_a_type_of_a_lower_tier_is_refused`; `test_a_class_fills_every_concrete_slot_and_an_instance_binds_every_bound_one`; `test_a_concrete_or_bound_slot_left_empty_is_refused`; `test_a_fill_of_the_wrong_tier_is_refused` |  |  |
| FR-48 (group) | Every block shall have typed ports, and every wire shall run from an output port to an input port whose type is the source's type or a supertype of it; at most one wire shall feed an input port, and every input port shall be fed except where a coupling is null. | CON-4, CON-25, CON-28 | §4.3; every wire | `test_a_wire_whose_types_differ_is_refused_when_built`; `test_a_wire_may_narrow_its_type_but_not_widen_it`; `test_two_wires_into_one_input_port_are_refused`; `test_each_input_is_fed_exactly_once_and_the_step_is_acyclic`; `test_conditional_wires_leave_with_their_coupling_and_an_unfed_input_is_refused` |  | abstract |
| FR-49 | The wires inside a step shall be acyclic, and the only wires across steps shall be the two named loops, world (W-47, W-48) and held (W-49 to W-52), so the unrolled trajectory is acyclic. | CON-24, CON-25 | §4.3, §4.4, §4.9; intake; observe; land; advance; W-47 to W-52 | `test_a_cycle_inside_a_step_is_refused`; `test_only_a_declared_cross_step_wire_may_close_the_loop`; `test_each_input_is_fed_exactly_once_and_the_step_is_acyclic` |  | abstract |
| FR-50 | The step shall run intake, identify, observe, the role and state checks in either order, the estimate, decide, land and the record, in an order the wiring fixes: three verdict-only wires run identify after intake (W-3), observe after identify so that no system is read before identity passes (W-13), and the estimate after the first stage so that no oracle is called for a proposal it refused (W-24). | CON-12, CON-25, mission R-16 | §4.1; intake; identify; observe; state check; loss inputs; W-3, W-13, W-24 | `test_three_verdict_only_wires_fix_the_order_of_the_checks` |  | abstract |
| FR-51 | When intake or identify refuses, the action shall end: each later block shall receive none in place of that stage's output, and a check that receives none shall return not evaluated, with the reason. | CON-25, mission R-5 | §4.1, §4.7; intake; identify; decide; W-4, W-14 | inspection: spec.md 4.1, the paragraph after the order table |  | abstract |
| FR-52a | Refusals shall be typed and distinct, each raised by its block as section 4.7 lists: intake's conformance findings; identify's credential not verified and authority unreachable; the role check's not permitted to the role; the state check's not afforded, not permitted and cannot be determined, including a position the instance cannot establish; the rule check's improvement rule broken; loss evaluation's malformed oracle output, cannot be determined and code failure; and land's stale and cannot be determined. | CON-10, CON-12, mission R-5, mission R-16 | §4.7; intake; identify; role check; state check; loss evaluation; rule check; land; W-4, W-14, W-22, W-23, W-32 | inspection: spec.md 4.7, the refusal table |  | abstract |
| FR-52b | Decide shall permit only if every check that ran permits; otherwise the decision shall be the set of refusals in the fixed order identify, role check, state check (first stage, then estimate), naming each stage that did not run as not evaluated, with the reason. | CON-10, mission R-5, mission R-16 | §4.7; decide; W-4, W-14, W-22, W-23, W-32 | `test_decide_reads_every_verdict_and_feeds_the_update_and_the_record`; inspection: spec.md 4.7, the paragraph after the refusal table |  | abstract |
| FR-52c | A refusal shall name the check, the kinds and the declared names, and never a value or the credential. | CON-12, mission R-5 | §4.7; decide; reply; W-36 | inspection: spec.md 4.7, the paragraph after the refusal table |  | abstract |
| FR-53 | Intake shall refuse as a conformance finding a malformed draft, an undeclared action, or, for a proposal that names one, a case not held, reading of the held state only which cases are held; it shall pass a well-formed proposal to the checks and to decide, and its verdict to identify and decide. | CON-1, CON-9, mission R-5 | §4.3, §4.7; intake; W-2 to W-10, W-49 | `test_intake_feeds_every_check_and_decide`; inspection: spec.md 4.7, the first refusal, and 4.3, wiring rule 5 |  | concrete |
| FR-54 | Observe shall read σ and idx(y) exactly from the held state, and the observation and the system affordance through the instance's adapters, for only the variables the conditions, the loss bindings and the log map name, with the outside changes the adapters report; it shall not refuse, and what it cannot read shall reach the state check as cannot be determined. | CON-6, CON-8, mission R-6 | §4.1, §4.2; observe; W-5, W-13, W-18, W-21, W-47, W-50, W-53 | `test_observe_returns_no_verdict_and_feeds_only_the_checks_and_the_log`; inspection: spec.md 4.1, stage 3, and 4.2, observe's row |  | bound |
| FR-55 | Decide, the base's alone, shall form a permit carrying the proposal, the positions, tokens and measurement index the checks read, the warnings and, for the measurement, the losses; and reply shall return the decision with the answer. | CON-1, CON-3, CON-25 | §1.4, §4.2, §4.7; decide; reply; W-10, W-30, W-33 to W-36, W-40 | `test_decide_reads_every_verdict_and_feeds_the_update_and_the_record`; inspection: spec.md 1.4, the update, and 4.2, decide's and reply's rows |  | abstract |
| FR-57 | The base shall refuse a class only when it is ill-formed: a type, wire or tier that does not match, a cycle inside a step, or a filling that disagrees with the definition of null. A well-formed bad game, with an unsatisfiable guard, a grant to a role no one holds or a loss unrelated to any goal, shall build, verify and run; whether a class is a good game shall be for analysis, whose conditions are diagnostics and never admission rules, and no guarantee shall be claimed. | CON-4, CON-17, CON-31 | §4.7, §6.5, §6.7; role assignment; role check; state check; loss evaluation | `test_a_bad_game_builds_and_verifies`; `test_a_wire_whose_types_differ_is_refused_when_built`; `test_a_cycle_inside_a_step_is_refused`; `test_an_owned_slot_is_null_exactly_when_its_owner_is` |  | abstract |
| FR-58 | The game reading shall map the actors to players; their role sets to player types, one type when nothing restricts by role, since an actor's admissible proposals depend on it only through its roles; U_α(x̂) ∪ {∅}, the role factor included, to admissible actions; h with its disturbances to the dynamics; and the losses of the next state to utility nodes every player shares. | CON-2, CON-11, CON-14 | §2.5, §6.1; request; role assignment; role check; loss evaluation; W-15 | `test_the_wiring_rules_hold`; inspection: spec.md 6.1, the table of game elements and Proposition 5 | DEP-14 |  |
| FR-59 | Strategies shall be the agents', outside byoo: maps from an actor's listing to a proposal or none, filling the decision nodes, so that request has no input inside the step and byoo makes no actor's choice. | CON-3, CON-8 | §5.2, §6.2; request; W-1, W-2 | `test_request_has_no_input`; inspection: spec.md 5.2, the closed loop, and 6.2, strategies | DEP-13 |  |
| FR-60 | An agent's listing shall give, for each running case, a row for each action its roles hold (every afforded action when the role policy is null) with the first stage's verdict, reasons and warnings, and the estimate where a rule is defined; each row shall be computed by the act's own blocks, intake to rule check, on the same state, stopping before decide, landing nothing and raising no event of the action. | CON-1, CON-8, mission R-4 | §4.10, §5.2; intake; identify; role assignment; observe; role check; state check; loss inputs; oracle calls; loss evaluation; rule check | inspection: spec.md 4.10, the information set |  |  |
| FR-61 | The potential shall be J = λᵀL, with non-negative weights that are the analysis's, constant when there is no metric part or the losses read nothing; J ∘ ex shall be an exact potential of every one-step game, with deviations ranging over the protocol's restriction and the measurement neutral. | CON-2, CON-17 | §6.3, §6.4; loss evaluation; decide; W-30 | inspection: spec.md 6.3, the potential, and 6.4, Proposition 6 and its proof |  |  |
| FR-62 | The game reading shall state what an instance must supply before any stability or convergence analysis: the players with their claims; the strategies; the plant dynamics, meaning outside change, the systems' effects and answers, and the dispositions; the weights; the oracle behaviour; the interleaving; the initial state; the observer's fidelity; the systems' affordance Aff_S; and the persistence settings, χ or N_B. | CON-17 | §6.5; request; disturbance input; identify; role assignment; observe; oracle calls; land; verbose persistence; logging rules; W-37 | inspection: spec.md 6.5, the analysis data |  |  |
| FR-63 | A game shall be analysed both by the measured change, from successive measurements held in y, and by the expected reduction, the sum of the estimates of the actions that landed between them, read from the record; their gap shall be the residual, whose sources section 6.6 names. The expected reduction shall need the verbose mode on, or a logging rule that names the decision kind. | CON-16, CON-17, CON-20 | §6.6; advance; raise events; verbose persistence; logging rules; W-31, W-35, W-41 to W-43 | inspection: spec.md 6.6, the three quantities and Proposition 7 |  |  |
| FR-64 (group) | The multi-agent influence diagram shall map onto the step: every node to a block, every arc to non-empty paths of wires, the arc existing exactly when one of its paths survives, judged by declaration, every block the image of a node, every wire on the image of an arc, and the diagram acyclic. | CON-25, CON-27 | §5, §5.1, §5.3; every block; every wire | `test_proposition_4a_blk_is_a_homomorphism_into_the_closed_loop_dag_s_reachability`; `test_proposition_4b_an_arc_exists_exactly_when_one_of_its_paths_survives_reduction`; `test_proposition_4c_every_block_and_every_wire_is_accounted_for`; `test_proposition_4e_the_diagram_and_the_closed_loop_dag_are_acyclic`; `test_the_path_check_names_each_planted_fault` |  |  |
| FR-65 | The system shall move at events: the index n shall count the actions the base processes, fixed at landing, not clock ticks, with one actor's request processed at each index, in the arrival order. | CON-24 | §4, §4.9, §6.2; request; land; W-1, W-2, W-33 | `test_one_request_brings_the_only_credential_and_draft`; inspection: spec.md 4.9, 6.2 and the reading note on n before section 1 |  | abstract |
| FR-66 (group) | The step and each worked reduction shall translate into a gds-core GDSSpec that passes gds-core's verification with only the expected warnings, and the step shall render as a block diagram showing roles, tiers, ports and the cross-step wires. | CON-27 | §4; every block; every wire | `test_the_step_translates_and_passes_gds_core_verification`; `test_the_minimal_class_reduces_to_the_spec_s_reduced_step`; `test_the_positions_only_variant_also_removes_w19`; `test_a_bad_game_builds_and_verifies`; `test_a_well_formed_step_passes_every_gds_check`; `test_the_translation_keeps_roles_tiers_traces_and_wires`; `test_a_step_renders_as_mermaid_with_roles_tiers_ports_and_cross_step_wires`; `test_the_figures_regenerate_with_no_difference` |  |  |
| FR-67 | The base shall prespecify the typed fields a class fills: Boolean-valued judgements (named conditions, valued in the Booleans with cannot be determined; the system affordance; the logging trigger) and real-valued losses, which with a domain and a process ontology suffice to instantiate the game. | CON-30 | §1.4, §1.5, §2.3, §2.4; state check; loss evaluation; logging rules; W-21 | inspection: spec.md 1.4 and 1.5, the Boolean-valued maps, and 2.3, the losses' codomain |  | abstract |
| FR-68 | The common operating picture of every case shall be formed outside the step, by readers of the positions the instance holds and of the stores, which read and never write; nothing they form shall reach a check, a decision or the update. | CON-1, CON-18 | §2.4, §4.3; advance; verbose persistence; logging pipeline; W-42, W-46 | `test_no_reader_of_the_record_feeds_a_check_or_the_update`; inspection: spec.md 2.4, the common operating picture, and 4.3, wiring rule 8 |  |  |
| FR-69 | Derived variables shall be computed by their authorities from their inputs, behind land, and never written by an action: a landing shall change only the variables its action writes and, through their authorities, the derived variables computed from them. | CON-5, CON-6, mission R-6 | §1.1, §3, §5; land; W-33, W-48 | inspection: spec.md 1.1, the derived variables' row, 3, the proof of Proposition 1, and 5, derivations behind land |  | concrete |

## Conceptual statements with no requirement

| Id | Reason |
|---|---|
| CON-26 | The method of building the architecture level by level, not a statement of function. By the ACE's call of 12:28 (WP14c-decisions), R-8 covers every conceptual statement of function. |
| CON-29 | The physical architecture (abstract base classes and worked examples), the level after the logical one. Untraced by the ACE's call of 12:28 (WP14c-decisions). |

## Findings: where the spec is silent on a conceptual statement

None open.

## Coverage: CON × FR

| CON | Requirements | Count |
|---|---|---|
| CON-1 | FR-53, FR-55, FR-60, FR-68 | 4 |
| CON-2 | FR-58, FR-61 | 2 |
| CON-3 | FR-11, FR-47, FR-55, FR-59 | 4 |
| CON-4 | FR-47, FR-48, FR-57 | 3 |
| CON-30 | FR-26, FR-67 | 2 |
| CON-5 | FR-1b, FR-2, FR-4, FR-69 | 4 |
| CON-6 | FR-1a, FR-2, FR-54, FR-69 | 4 |
| CON-7 | FR-3, FR-4 | 2 |
| CON-8 | FR-2, FR-10a, FR-10b, FR-28, FR-54, FR-59, FR-60 | 7 |
| CON-9 | FR-5, FR-6, FR-8, FR-9, FR-21, FR-53 | 6 |
| CON-10 | FR-7, FR-8, FR-10a, FR-43, FR-52a, FR-52b | 6 |
| CON-11 | FR-9, FR-33, FR-41, FR-42, FR-43, FR-58 | 6 |
| CON-12 | FR-40a, FR-40b, FR-41, FR-50, FR-52a, FR-52c | 6 |
| CON-13 | FR-19, FR-31, FR-42 | 3 |
| CON-14 | FR-14, FR-58 | 2 |
| CON-15 | FR-23, FR-26, FR-27 | 3 |
| CON-16 | FR-23, FR-28, FR-29, FR-30, FR-31, FR-63 | 6 |
| CON-17 | FR-57, FR-61, FR-62, FR-63 | 4 |
| CON-18 | FR-33, FR-34, FR-68 | 3 |
| CON-19 | FR-36 | 1 |
| CON-20 | FR-38, FR-63 | 2 |
| CON-21 | FR-16, FR-35, FR-36, FR-39 | 4 |
| CON-22 | FR-14, FR-17, FR-18, FR-19, FR-21, FR-23, FR-36, FR-42 | 8 |
| CON-23 | FR-1a, FR-11, FR-12, FR-16, FR-18 | 5 |
| CON-24 | FR-10b, FR-46, FR-49, FR-65 | 4 |
| CON-25 | FR-6, FR-12, FR-39, FR-46, FR-48, FR-49, FR-50, FR-51, FR-55, FR-64 | 10 |
| CON-31 | FR-57 | 1 |
| CON-26 | untraced | 0 |
| CON-27 | FR-47, FR-64, FR-66 | 3 |
| CON-28 | FR-47, FR-48 | 2 |
| CON-29 | untraced | 0 |

## Coverage: block × FR

| Block | Requirements | Count |
|---|---|---|
| request | FR-11, FR-40a, FR-46, FR-47, FR-58, FR-59, FR-62, FR-64, FR-65, FR-66 | 10 |
| disturbance input | FR-3, FR-4, FR-11, FR-46, FR-47, FR-62, FR-64, FR-66 | 8 |
| intake | FR-5, FR-11, FR-30, FR-46, FR-47, FR-49, FR-50, FR-51, FR-52a, FR-53, FR-60, FR-64, FR-66 | 13 |
| identify | FR-11, FR-33, FR-40a, FR-40b, FR-41, FR-46, FR-47, FR-50, FR-51, FR-52a, FR-60, FR-62, FR-64, FR-66 | 14 |
| role assignment | FR-12, FR-14, FR-33, FR-41, FR-42, FR-46, FR-47, FR-57, FR-58, FR-60, FR-62, FR-64, FR-66 | 13 |
| observe | FR-2, FR-8, FR-11, FR-18, FR-21, FR-26, FR-30, FR-31, FR-36, FR-42, FR-46, FR-47, FR-49, FR-50, FR-54, FR-60, FR-62, FR-64, FR-66 | 19 |
| role check | FR-7, FR-9, FR-12, FR-14, FR-17, FR-19, FR-30, FR-31, FR-42, FR-43, FR-46, FR-47, FR-52a, FR-57, FR-58, FR-60, FR-64, FR-66 | 18 |
| state check | FR-5, FR-7, FR-8, FR-9, FR-11, FR-17, FR-18, FR-21, FR-23, FR-31, FR-43, FR-46, FR-47, FR-50, FR-52a, FR-57, FR-60, FR-64, FR-66, FR-67 | 20 |
| loss inputs | FR-12, FR-17, FR-23, FR-26, FR-28, FR-30, FR-31, FR-46, FR-47, FR-50, FR-60, FR-64, FR-66 | 13 |
| oracle calls | FR-12, FR-26, FR-27, FR-28, FR-30, FR-46, FR-47, FR-60, FR-62, FR-64, FR-66 | 11 |
| loss evaluation | FR-12, FR-26, FR-27, FR-28, FR-30, FR-38, FR-46, FR-47, FR-52a, FR-57, FR-58, FR-60, FR-61, FR-64, FR-66, FR-67 | 16 |
| rule check | FR-12, FR-17, FR-23, FR-27, FR-28, FR-29, FR-46, FR-47, FR-52a, FR-60, FR-64, FR-66 | 12 |
| decide | FR-11, FR-27, FR-30, FR-46, FR-47, FR-51, FR-52b, FR-52c, FR-55, FR-61, FR-64, FR-66 | 12 |
| land | FR-1a, FR-2, FR-3, FR-4, FR-6, FR-7, FR-10a, FR-10b, FR-11, FR-30, FR-46, FR-47, FR-49, FR-52a, FR-62, FR-64, FR-65, FR-66, FR-69 | 19 |
| advance | FR-1a, FR-1b, FR-5, FR-6, FR-10b, FR-11, FR-30, FR-46, FR-47, FR-49, FR-63, FR-64, FR-66, FR-68 | 14 |
| raise events | FR-11, FR-28, FR-30, FR-33, FR-34, FR-38, FR-40b, FR-46, FR-47, FR-63, FR-64, FR-66 | 12 |
| verbose persistence | FR-11, FR-12, FR-16, FR-34, FR-35, FR-39, FR-46, FR-47, FR-62, FR-63, FR-64, FR-66, FR-68 | 13 |
| logging rules | FR-12, FR-16, FR-17, FR-19, FR-31, FR-34, FR-36, FR-38, FR-46, FR-47, FR-62, FR-63, FR-64, FR-66, FR-67 | 15 |
| logging pipeline | FR-12, FR-16, FR-33, FR-34, FR-36, FR-39, FR-46, FR-47, FR-64, FR-66, FR-68 | 11 |
| reply | FR-11, FR-34, FR-39, FR-46, FR-47, FR-52c, FR-55, FR-64, FR-66 | 9 |

## Coverage: wire × FR

| Wire | Requirements | Count |
|---|---|---|
| W-1 | FR-11, FR-40a, FR-46, FR-48, FR-59, FR-64, FR-65, FR-66 | 8 |
| W-2 | FR-5, FR-11, FR-46, FR-48, FR-53, FR-59, FR-64, FR-65, FR-66 | 9 |
| W-3 | FR-11, FR-46, FR-48, FR-50, FR-53, FR-64, FR-66 | 7 |
| W-4 | FR-11, FR-46, FR-48, FR-51, FR-52a, FR-52b, FR-53, FR-64, FR-66 | 9 |
| W-5 | FR-11, FR-46, FR-48, FR-53, FR-54, FR-64, FR-66 | 7 |
| W-6 | FR-9, FR-42, FR-46, FR-48, FR-53, FR-64, FR-66 | 7 |
| W-7 | FR-5, FR-8, FR-9, FR-11, FR-46, FR-48, FR-53, FR-64, FR-66 | 9 |
| W-8 | FR-28, FR-46, FR-48, FR-53, FR-64, FR-66 | 6 |
| W-9 | FR-29, FR-46, FR-48, FR-53, FR-64, FR-66 | 6 |
| W-10 | FR-11, FR-46, FR-48, FR-53, FR-55, FR-64, FR-66 | 7 |
| W-11 | FR-14, FR-41, FR-46, FR-48, FR-64, FR-66 | 6 |
| W-12 | FR-11, FR-33, FR-40b, FR-41, FR-46, FR-48, FR-64, FR-66 | 8 |
| W-13 | FR-11, FR-46, FR-48, FR-50, FR-54, FR-64, FR-66 | 7 |
| W-14 | FR-11, FR-46, FR-48, FR-51, FR-52a, FR-52b, FR-64, FR-66 | 8 |
| W-15 | FR-14, FR-42, FR-46, FR-48, FR-58, FR-64, FR-66 | 7 |
| W-16 | FR-33, FR-46, FR-48, FR-64, FR-66 | 5 |
| W-17 | FR-14, FR-17, FR-19, FR-42, FR-46, FR-48, FR-64, FR-66 | 8 |
| W-18 | FR-8, FR-11, FR-46, FR-48, FR-54, FR-64, FR-66 | 7 |
| W-19 | FR-11, FR-17, FR-18, FR-21, FR-46, FR-48, FR-64, FR-66 | 8 |
| W-20 | FR-17, FR-23, FR-31, FR-46, FR-48, FR-64, FR-66 | 7 |
| W-21 | FR-7, FR-8, FR-11, FR-46, FR-48, FR-54, FR-64, FR-66, FR-67 | 9 |
| W-22 | FR-7, FR-42, FR-43, FR-46, FR-48, FR-52a, FR-52b, FR-64, FR-66 | 9 |
| W-23 | FR-7, FR-8, FR-11, FR-43, FR-46, FR-48, FR-52a, FR-52b, FR-64, FR-66 | 10 |
| W-24 | FR-46, FR-48, FR-50, FR-64, FR-66 | 5 |
| W-25 | FR-17, FR-23, FR-26, FR-46, FR-48, FR-64, FR-66 | 7 |
| W-26 | FR-17, FR-26, FR-46, FR-48, FR-64, FR-66 | 6 |
| W-27 | FR-12, FR-26, FR-28, FR-46, FR-48, FR-64, FR-66 | 7 |
| W-28 | FR-12, FR-26, FR-27, FR-28, FR-46, FR-48, FR-64, FR-66 | 8 |
| W-29 | FR-17, FR-23, FR-27, FR-28, FR-29, FR-46, FR-48, FR-64, FR-66 | 9 |
| W-30 | FR-27, FR-30, FR-46, FR-48, FR-55, FR-61, FR-64, FR-66 | 8 |
| W-31 | FR-28, FR-38, FR-46, FR-48, FR-63, FR-64, FR-66 | 7 |
| W-32 | FR-29, FR-46, FR-48, FR-52a, FR-52b, FR-64, FR-66 | 7 |
| W-33 | FR-6, FR-10a, FR-11, FR-46, FR-48, FR-55, FR-64, FR-65, FR-66, FR-69 | 10 |
| W-34 | FR-6, FR-11, FR-30, FR-46, FR-48, FR-55, FR-64, FR-66 | 8 |
| W-35 | FR-11, FR-33, FR-46, FR-48, FR-55, FR-63, FR-64, FR-66 | 8 |
| W-36 | FR-11, FR-39, FR-46, FR-48, FR-52c, FR-55, FR-64, FR-66 | 8 |
| W-37 | FR-3, FR-4, FR-11, FR-46, FR-48, FR-62, FR-64, FR-66 | 8 |
| W-38 | FR-6, FR-11, FR-46, FR-48, FR-64, FR-66 | 6 |
| W-39 | FR-11, FR-33, FR-46, FR-48, FR-64, FR-66 | 6 |
| W-40 | FR-11, FR-39, FR-46, FR-48, FR-55, FR-64, FR-66 | 7 |
| W-41 | FR-11, FR-30, FR-33, FR-46, FR-48, FR-63, FR-64, FR-66 | 8 |
| W-42 | FR-11, FR-16, FR-34, FR-35, FR-46, FR-48, FR-63, FR-64, FR-66, FR-68 | 10 |
| W-43 | FR-16, FR-34, FR-36, FR-38, FR-46, FR-48, FR-63, FR-64, FR-66 | 9 |
| W-44 | FR-16, FR-17, FR-19, FR-36, FR-46, FR-48, FR-64, FR-66 | 8 |
| W-45 | FR-16, FR-17, FR-19, FR-36, FR-46, FR-48, FR-64, FR-66 | 8 |
| W-46 | FR-16, FR-34, FR-36, FR-46, FR-48, FR-64, FR-66, FR-68 | 8 |
| W-53 | FR-11, FR-33, FR-46, FR-48, FR-54, FR-64, FR-66 | 7 |
| W-47 | FR-1a, FR-2, FR-10b, FR-11, FR-46, FR-48, FR-49, FR-54, FR-64, FR-66 | 10 |
| W-48 | FR-1a, FR-2, FR-10a, FR-11, FR-46, FR-48, FR-49, FR-64, FR-66, FR-69 | 10 |
| W-49 | FR-1a, FR-1b, FR-11, FR-46, FR-48, FR-49, FR-53, FR-64, FR-66 | 9 |
| W-50 | FR-1a, FR-1b, FR-11, FR-31, FR-46, FR-48, FR-49, FR-54, FR-64, FR-66 | 10 |
| W-51 | FR-1a, FR-1b, FR-6, FR-10a, FR-10b, FR-11, FR-46, FR-48, FR-49, FR-64, FR-66 | 11 |
| W-52 | FR-1a, FR-1b, FR-6, FR-11, FR-46, FR-48, FR-49, FR-64, FR-66 | 9 |

## Retired ids

| Id | Merged into | Why |
|---|---|---|
| FR-13 | FR-1a, FR-12, FR-30 | The null metric part's effects, already stated by the state, the null filling and the measurement. |
| FR-15 | FR-14 | Roles declared with the role–process coupling null; one requirement with the null role policy. |
| FR-20 | FR-42 | The role check's read of the stage; one requirement for the role check's inputs. |
| FR-22 | FR-26 | The domain–metric binding; part of the loss's definition. |
| FR-24 | FR-31, FR-36 | The logging couplings' reads, into the logging chain; its measured-loss clause into FR-31. |
| FR-25 | FR-42 | The role check's inputs and Proposition 1; one requirement for the role check. |
| FR-32 | FR-28, FR-30 | The estimate's reach into FR-28, the measured losses' path into FR-30. |
| FR-37 | FR-35, FR-36 | Landings and deviations are persisted on the verbose mode's and the logging rules' terms. |
| FR-44 | FR-33 | Attribution of events and envelopes; one requirement with the raw events. |
| FR-45 | FR-58 | Proposition 5, the ground of player types as role sets. |
| FR-56 | FR-11 | The minimal class's reduction; one requirement with the required parts. |
