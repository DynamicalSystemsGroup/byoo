# Request 1: the game's declaration

| | |
|---|---|
| **Batch** | 1 of 5 |
| **Contract area** | The game's declaration: the world model, the rules, the roles and the couplings (C-P1, C-P2, C-P5, C-K1, and a possible new contract for the glossary's coupling) |
| **Sitting** | The first, taken alone: question 1.1 bears on 1.2, question 1.4 bears on 3.1 in request 3, and 3.1 (d) bears on 1.3 |
| **Settles** | Q1 (1.1), X7 (1.2), F1 and Q8 (1.3), F2 (1.4) |
| **Ruled** | In the first sitting, Wed 30 Dec 2026; his words are in `work-packages/MISSION-3-decisions.md` at these times. 1.1 at 13:33, no combining: the world model declares what a move does to the facts, the forecast by the laws of motion and how an observation bears on the facts, any of which may be empty, the base applies each update as it comes and runs a forecast only where a check asks for one, uncertainty is the game's, and each change is recorded with its kind (move, forecast, measured). 1.1 was asked again with reconciled options after his first answer at 13:10, the ruling is recorded at 13:33, and he clarified it at 13:34: no new glossary term and no estimator in the base, while a Kalman-style estimator stays implementable by a game. 1.2 at 13:10: a guard reads the prior state, the move (its parameters) and the posterior state, which is the move applied to the prior state. 1.3 at 13:10: a guard has three values, true, false and cannot be determined, a reason may be attached to cannot be determined, and what to do on it may belong to a part other than the guard. 1.4 at 13:10: the specification's grant stands, as a may: a grant names a role, an action and a stage, and leaving off the role or the stage grants the action to any role or at any stage. The questions below stand as they were put, the record of what was asked. |

**How to read it.** Each question has one answer, chosen from lettered options. An option that keeps today's behaviour is listed first, and the others follow from the smallest change to the largest; that is the only order used, and it is not a ranking. Under each question, the evidence is a test that plays a small example game against the contracts as they stand and pins what happens today, and the last part says, for each option, what a ruling would edit and which pin would turn into a check of the new behaviour. Each Options line says which options no record names. Nothing here changes a contract: each contract is cited by its id and Version, and the specification by path and symbol. Two words are used in more than one sense. Mission 2's contract titles C-K1 *Role–process coupling* and C-K2 *Process–domain coupling* use *coupling* for a join between two parts of a game, named by those parts; the glossary's *coupling* is an optional rule in a slot, answering a boolean question over facts from the slots with true, false or cannot be determined. Question 1.3 is the only one about the glossary's sense, and the titles are cited as titles. Mission 2's *guidance* (terms.md; F-B15, F-B21) is the normative text each action carries with its strength, and C-B5.3 has the listing return it; the specification's actions carry strengths as guards and no text, and request 3 treats the text.

### 1.1 Who owns the laws of motion

**Items.** Q1

**Contract.** C-P1 (Version 0.2), the world model, whose interface and invariants C-P1.1 to C-P1.8 declare the kinds of fact, their authority (C-P1.2: one for each kind), what a write leaves when a confirm is refused and the event kinds, and no law of motion; C-K2 (Version 0.2) (C-K2.5: each stage and step declares the kinds an action there may write (Mission 2's *step* is a place within a stage, not the retired `step`); C-K2.7: the write check reads the action's declared writes and the case's position); C-B1 (Version 0.2), whose system of record supplies the values a write leaves; `spec/logical/declarations.py::GameDeclaration`, `spec/logical/declarations.py::Action`.

**Question.** Where must a game declare how the facts of its world model change?

**Evidence.**
- `tests/contract_examples/test_contract_fishery.py::test_q1_the_stock_regrows_by_the_emulated_worlds_dynamics_and_no_resolution_runs_the_law` shows that the stock's regrowth is run by test support's emulated world and that no resolution runs it, so the state of play is as it was.
- `tests/contract_examples/test_contract_fishery.py::test_q1_the_declaration_has_no_slot_for_a_law_of_motion_and_tau_moves_stages_only` shows that the one function field of `GameDeclaration` is the position map, which gives a stage and no value.
- `tests/contract_examples/test_contract_fishery.py::test_q1_what_a_harvest_does_to_the_stock_is_not_declared_but_supplied_by_the_systems_of_record` shows that for the harvest the action names the variables it writes and the systems of record supply the values, so what the move does to the facts is not declared.

**Options.** The records name only the gap (which slot holds how facts change); (b) and (c) are constructed for this request.
- (a) Keep today, and say so in the contract: the declaration names the facts a move writes and, where they follow from its parameters, their values, and the laws of motion are the game's understanding, held outside the declaration.
- (b) The world model declares what each move does to the facts, as a function of the state of play and the move's parameters, and the base reads it wherever it needs the state a move would produce; the world's own change stays outside.
- (c) As (b), and the world model also declares how the facts change on their own, as a function of the state of play, which the base may read where a check needs the state the world is expected to reach and never applies to the world.

**What a ruling changes.**
- (a) C-P1's interface gains a statement that no law of motion is declared and a new invariant, with its Version raised; no `spec/` symbol changes; the three pins stay and become checks of the stated behaviour; the glossary changes by a line in *laws of motion* and *world model*, which give the laws of motion to the world model and would say where they are held; bears on 1.2: a guard can read the state a move would produce only where the values follow from its parameters.
- (b) C-P1 gains the move's declaration, C-P1.2 is read against values that no system of record supplies, C-K2.7 reads the declared writes from the world model and C-K2.5 reads their kinds, C-B1 says what a system of record still supplies, and C-P2's actions give up their declared values; `GameDeclaration` gains the declaration and `Action` loses its `values` and `wr`; the second and third pins turn; the glossary changes by a line in *laws of motion* and *world model*, since the world's own change stays outside; bears on 1.2: every move then has a state it would produce.
- (c) The edits of (b), and C-P1 gains an invariant on the world's own change; `GameDeclaration` gains the second declaration; all three pins turn; the glossary does not change; bears on 1.2 as (b) does.

### 1.2 What a guard may read about the move

**Items.** X7

**Contract.** C-P2 (Version 0.3) (C-P2.6: admissibility reads only stage, step, observed state, affordance and, where required, the estimate); C-B5 (Version 0.3) (C-B5.4: a row of the listing is computed by the same checks as the act; C-B5.6, which uses "values" for a call's parameters, while C-B5.9's "with its values" is not defined and is read here as the declared write values (the contract does not say which); C-B5.9: the inputs of the state check's first stage); `spec/functional/base.py::Belief`, `spec/logical/components.py::state_check`, `spec/logical/listing.py`, `spec/logical/components.py::Row`. The spec's guard reads the positions, the observation and the last assessment, and not the estimate, which belongs to the rule check; C-P2.6 lists the estimate and no last assessment, so the two differ and a ruling states the guard's inputs.

**Question.** What must a guard be able to read about the move it judges, beyond the state of play as it stands?

**Evidence.**
- `tests/contract_examples/test_contract_fishery.py::test_q1_the_quota_guard_bounds_a_running_total_and_the_harvest_may_overshoot_it` shows that a haul of 4 at a catch of 8 is actuated and ends at 12 against a quota of 10, and only the next harvest is refused; a guard written over the haul parameter would refuse the first, and `Belief` carries no parameter to write it over.

**Options.** The records name only the fault; (b) and (c) are constructed for this request.
- (a) Keep today, and say so in the contract: a guard reads the positions (the belief holds every position, and the game's `sigma_reads` says whether the recorded reads hold every position or the move's case alone), the observation and the last assessment, and nothing of the move's parameters or its declared write values.
- (b) A guard also reads the move's parameters, as plain values, so that it can compare a running total with what the move proposes.
- (c) A guard reads the state of play as the move would produce it, from its declared write values, and reads no parameter itself.

**What a ruling changes.**
- (a) C-P2.6 is rewritten to the guard's inputs as the spec has them, with a sentence that a guard reads no parameter, and C-B5.9's "with its values" is clarified to mean the declared write values; `Belief` and `state_check` do not change; the pin stays and becomes a check of the stated behaviour; the glossary does not change; bears on 1.1 and 4.5: none.
- (b) C-P2.6 and C-B5.9 name the move's parameters as a guard input; `Belief` gains the parameters and `state_check` passes them; C-B5.4, `listing.py` and `Row`: a row is checked with no parameter values, so a guard over them reads none there, and the ruling must say what a row shows; the pin turns, since the haul of 4 at a catch of 8 is then refused as not admissible; the glossary's *rules* entry, where admissibility depends on the state of play alone, gains the move itself; bears on 1.1: none, and on 4.5 (b) and (c): the guards' inputs then carry the pending record.
- (c) C-P2.6 and C-B5.9 name the state the move would produce as a guard input; `Belief` gains that state and `state_check` forms it; C-B5.4, `listing.py` and `Row`: a row is checked with no parameter values, so a guard over them reads none there, and the ruling must say what a row shows; the pin turns only with 1.1 (b) or (c), since the harvest declares no values and has no such state under 1.1 (a); the glossary does not change; bears on 1.1: a move whose values come from the systems of record has no such state under (a), and on 4.5 (b) and (c): the guards' inputs then carry the pending record.

### 1.3 A guard that cannot be determined

**Items.** F1, Q8

**Contract.** C-P2 (Version 0.3) (C-P2.5: guards and their strengths); C-K2 (Version 0.2) (C-K2.3 and C-K2.8: a condition reads as met, unmet or cannot be determined, and a system of record that cannot say is never read as met or broken; C-K2.4: a MUST guard names a condition declared there), whose title is *Process–domain coupling*, a join of two parts, so that its three readings are those of the condition a rule's guard names and not those of the glossary's coupling; C-B5 (Version 0.3) (C-B5.9: a system of record that cannot be read is cannot be determined, never allowed); `spec/logical/declarations.py::Condition`, `spec/logical/components.py::state_check`. No contract declares the glossary's coupling, so a declaration for it would be new.

**Question.** How must a game's declaration say that a guard cannot be determined?

**Evidence.**
- `tests/contract_examples/test_contract_review_desk.py::test_f1_a_must_guard_that_cannot_be_determined_refuses_and_is_not_a_false_guard` shows that a MUST guard that cannot be determined refuses, naming the fault cannot be determined, apart from the fault not admissible that a false guard names.
- `tests/contract_examples/test_contract_review_desk.py::test_f1_a_should_guard_that_cannot_be_determined_warns_in_its_own_kind_and_is_permissible` shows that a SHOULD guard that cannot be determined permits the move and warns with its own name, cannot be determined, apart from not met.
- `tests/contract_examples/test_contract_review_desk.py::test_f1_an_undetermined_guard_moves_nothing_and_writes_nothing` shows that a refusal for an undetermined guard moves no case and writes nothing.
- `tests/contract_examples/test_contract_review_desk.py::test_q8_a_guard_cannot_say_why_it_is_undetermined_and_no_coupling_is_declared` shows that a fact never read and a report still outstanding give one and the same refusal, and that `Condition` has four fields and the declarations hold no coupling.

**Options.** Option (a) is today's; the reason in (b) and the coupling declaration in (c) are named by the examples record's Q8 row; a guard that returns two values in (c) is constructed for this request.
- (a) Keep today, and say so in the contract: a rule's guard names a condition that reads true, false or cannot be determined, as C-K2.3 gives it and C-B5.9 refuses one that cannot be determined, with the refusal and the warning played in the pins, no reason is carried, and no coupling is declared.
- (b) Keep the three-valued guard, and add a reason: a guard that cannot be determined says whether the fact is unknown, or its answer was malformed or failed, and the refusal or warning names it.
- (c) The guard returns true or false alone, and the third value moves into a declared coupling: the game declares a schema for each fact that comes in and for the one answer that goes out, true, false or cannot be determined with a reason, and a guard names the coupling where a fact may be unknown.

**What a ruling changes.**
- (a) C-P2 gains a clause and cites C-K2.3 and C-B5.9, with the Version raised; no `spec/` symbol changes; the four pins stay and become checks of the stated behaviour; the glossary changes by a line that three values belong to a guard too, since it gives three values to a coupling alone; closes Q8 with no coupling declaration; bears on 3.1: none.
- (b) C-P2 and C-K2.3 and C-K2.8 name the reason; `Condition` returns it and `state_check` names it in the refusal and the warning; the Q8 pin turns, and the F1 pins turn where they compare the names of a refusal or a warning; the glossary changes by the same line as (a), that three values belong to a guard too, and by the reason; bears on 3.1 (d): a playbook keyed by a condition meets the reason.
- (c) A new contract declares the coupling, and C-P2 and C-K2 change; C-K2.8 then says that a system of record that cannot say makes the coupling's answer cannot be determined, since the guard returns two values and is never undetermined itself; `GameDeclaration` gains the declaration, `Condition.fn` returns two values and `state_check` reads the coupling's answer; the Q8 pin turns and the F1 pins turn where a guard is built over a coupling; the glossary does not change, but the contracts then hold the word *coupling* in C-K1 to C-K6's sense and in the glossary's, and the new contract's title is for the ruling to settle; bears on 3.1 (d): a condition keying a playbook may be a coupling.

### 1.4 A grant and the stage

**Items.** F2

**Contract.** C-K1 (Version 0.1) (C-K1.4: a grant is keyed by the action's name alone and names no stage), whose title is *Role–process coupling*, a join of two parts; C-P5 (Version 0.1) (C-P5.4: the roles slot depends on the actor's roles and the action's name only); `spec/logical/declarations.py::Roles`, `spec/logical/components.py::role_check`.

**Question.** May a grant of an action to a role name a stage, so that permission reads the case's stage, or must permission depend on the actor's roles and the action alone?

**Evidence.**
- `tests/contract_examples/test_contract_review_desk.py::test_f2_the_same_referee_is_admitted_at_review_and_refused_by_the_role_at_revision` shows that the same referee is admitted at the review stage and refused at the revision stage as not permissible to the role.
- `tests/contract_examples/test_contract_review_desk.py::test_f2_the_action_is_afforded_at_both_stages_so_only_the_grant_reads_the_stage` shows that the action is afforded at both stages and the grant, which names the review stage alone, is the only part whose answer differs between the two stages; the affordance reads the stage too and answers the same at both.

**Options.** Option (a) keeps what runs, and (b) keeps what the contract says; the records name both, as loosening the contract or tightening the spec.
- (a) Keep today's spec, and change the contract: a grant names a role, an action and a stage or every stage, so that permission reads the case's stage and the actor's roles, and the contracts say so.
- (b) Keep the contract, and change the specification: a grant names a role and an action and no stage, and a game that limits a role to one stage affords the action at that stage alone.

**What a ruling changes.**
- (a) C-K1.4 is reversed, with C-K1.1, C-K1.5, C-P5.4, C-P5.5 and C-B5.8 reworded; no `spec/` symbol changes; both pins stay and become checks of the stated behaviour; the glossary's *rules* and *role* entries change, since permissibility would then depend on who is moving and on the case's stage; bears on 3.1 (b), (c) and (d): the stage in a playbook's key then matches the stage in a grant.
- (b) C-K1 and C-P5 do not change, apart from a clarifying line; `Roles` grants become pairs of role and action, `role_check` stops reading the case's position, and the game declaration's `role_reads` flag goes; a game in which two roles take one action at different stages declares two actions; both pins turn, since the desk affords the report at the review stage alone and the revision stage refuses it as not afforded; the glossary does not change; bears on 3.1 (b), (c) and (d): the stage in a playbook's key is then the only place a role and a stage meet.
