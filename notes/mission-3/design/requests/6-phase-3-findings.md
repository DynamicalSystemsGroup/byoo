# Request 6: the phase 3 findings

| | |
|---|---|
| **Batch** | 6 |
| **Contract area** | Findings of the phase 3 studies and of the vocabulary review: the world model, rules, roles, ledger, coupling slot, sensor, actuator, oracle and adapter contracts (C-P1, C-P2, C-B1, C-B2, C-B3, C-B5) and two glossary words |
| **Sitting** | The third: his next session, with the items for his sight, as one sitting. Every question below suits it; none waits for another |
| **Settles** | S1 F1 (6.1), S2 F1 (6.2), S4 F2 (6.3), S5 F1 remainder (6.4), S5 F3 (6.5), S5 F4 (6.6), S7 F1 (6.7), S8 F1 (6.8), S9 F1 (6.9), S9 F2 (6.10), S10 F1 (6.11), S12 F1 (6.12), V1 (6.13), V2 (6.14) |

**How to read it.** Each question has one answer: choose one lettered option. Each option is a plain statement of what the base and a game would do. The options are listed with today's behaviour first and then by how much changes, which is not a ranking; where today's behaviour is stated, or can be stated, in the contract, option (a) keeps it and states it there. The evidence is a pinned test that shows today's behaviour or, where no test pins it, the contract clause and the symbol of `spec/`, said so. Under each question, the last label says what a ruling would edit, so that you need not open the records. Each question is one finding of a phase 3 study (a contract found wrong, incomplete or missing, recorded in the index's Findings table); no study's preference is given here, because a ruling is yours. Nothing here changes a contract: each is cited by its id and Version, and the specification by path and symbol. A ruling is applied by a package of its own, scoped after the ruling. Two words are used in a sense the glossary does not give them, and each is cited as the contracts use it: *answer* for a guard's or a hookup's reply, and *envelope* for a ledger event's wrapper (questions 6.13 and 6.14 ask about both). Mission 2's titles C-B2 *Oracle* and C-K1 to C-K6 *couplings* use those words in another sense than the glossary's; they are cited as titles.

### 6.1 A value of the wrong kind

**Items.** S1 F1

**Contract.** C-P1 (Version 0.5) (the Interface's "the checks of LB2" and Refusals, which end at assembly); C-K2 (Version 0.4) (C-K2.3, the kinds a condition observes); `spec/logical/declarations.py::GameDeclaration`, `spec/logical/declarations.py::Updates`.

**Question.** Must the base refuse a fact whose value is of the wrong kind, or one that a declared constraint forbids, and what must the refusal name?

**Evidence.**
- No test pins it: C-P1 declares the kinds of fact and their shape, and no invariant of C-P1 or C-K2 says that a value of the wrong kind is refused; `spec/logical/declarations.py::GameDeclaration` carries no declaration of the kinds of fact, so no check of a value exists to pin.

**Options.** Today the base checks no value, so a value of the wrong kind is applied as it is given. The records name the check and not its place; (b) and (c) are constructed for this request.
- (a) The base checks no value's kind, and the contract says so: a game that needs the check makes it in a guard or in its own adapter.
- (b) The world model owns the check: an update that gives a value of the wrong kind, or a combination a constraint forbids, is refused where it is applied, naming the fact and the kind found.
- (c) The state check owns the check: a move whose posterior holds such a value is refused as not admissible, and an observation of such a value reads as cannot be determined with that reason, each naming the fact and the kind found.

**What a ruling changes.**
- (a) C-P1 gains a clause that the base checks no value and C-P1's Version is raised; no `spec/` symbol changes; no pin exists to turn; the glossary is unchanged; it bears on 6.2, since the refusals' content is stated there.
- (b) C-P1 gains an invariant and a Refusals line, and its Version is raised; `GameDeclaration` and `Updates` gain the kinds and constraints to check against, which S1 F2 records as a phase 4 input in any case; no pin turns and a new test plants a wrong value; the glossary is unchanged; it bears on 6.2 as in (a).
- (c) C-K2.3 and C-B5.9 gain the check and the reading, and C-P1 says the world model leaves the check to the state check; `state_check` gains the refusal and the reason; no pin turns and a new test plants a wrong value; the glossary is unchanged; it bears on 6.2 as in (a).

### 6.2 What a refusal carries when several guards bear on one move

**Items.** S2 F1

**Contract.** C-P2 (Version 0.5) (C-P2.5); C-B5 (Version 0.8) (C-B5.7, C-B5.9, C-B5.11); `spec/logical/components.py::state_check`, `spec/functional/base.py::refused`.

**Question.** When several guards bear on one move, must a refusal carry every kind found, each with the declared name it concerns, or one kind alone?

**Evidence.**
- `tests/logical/test_logical_undetermined_guard.py::test_with_no_handler_a_must_refuses_as_cannot_be_determined_naming_the_reason` shows that one guard's refusal carries its kind and the declared name of the guard, and its reason where it has one; no test plants two guards on one move, so what the refusal carries then is the specification's reading (`state_check` collects every kind found and `refused` returns them with their names) and no clause says it.

**Options.** Today the specification's reading is every kind found. The records name the question and a combining rule that other access languages declare; (b) and (c) are constructed for this request.
- (a) A refusal carries every kind found, each with the declared name it concerns, and no kind outranks another; the contract states it.
- (b) A refusal carries one kind, chosen in a fixed order the contract states (a broken guard first, then one that cannot be determined, then a write out of scope), with the names of that kind alone.
- (c) The game declares, for an action, how the kinds found combine into the refusal's content, and with no declaration the refusal carries every kind found.

**What a ruling changes.**
- (a) C-P2.5 and C-B5.9 gain one sentence each and their Versions are raised; no `spec/` symbol changes; no pin turns, and a new test plants a broken guard beside one that cannot be determined; the glossary is unchanged; it bears on 6.1 as the check there may add a kind to the refusal.
- (b) As (a), with the fixed order in C-P2.5; `state_check` and `refused` return one kind; no pin turns, and a new test plants the same two guards and finds one kind; the glossary is unchanged; it bears on 6.1 as in (a), and C-B5.11's report of every failed check stays as it is.
- (c) C-P2 gains a declaration for the combination and C-B5.9 reads it; `Action` gains a field and `state_check` reads it; no pin turns, and the new tests are those of (a) and (b) under a declaration; the glossary may gain the word the declaration uses; it bears on 6.1 as in (a).

### 6.3 A spent identity repeated by another actor

**Items.** S4 F2

**Contract.** C-B5 (Version 0.8) (C-B5.26, C-B5.11); C-P5 (Version 0.2) (C-P5.4, the role slot depends on nothing of the state of play); `spec/functional/base.py::decide`, `spec/functional/base.py::HeldState`.

**Question.** When an actor other than the one who spent a move's identity repeats it, must the refusal be the role check's, or a refusal of the state check, or a refusal of a kind of its own?

**Evidence.**
- `tests/functional/test_move_identity.py::test_another_verified_actor_naming_a_spent_identity_is_refused_and_sees_nothing_of_it` shows that a different verified actor naming a spent identity is refused at the role check as not permissible to the role, with no move, no repeat marked and no actuation shown to that actor.

**Options.** Today's behaviour is the ACE's ruling of Wed 30 Dec 2026, 20:09 and 20:14 (`work-packages/WP27-decisions.md`): identification runs first and the repeat is refused at the role check with the existing reason, with no new refusal kind. The answer comes from `HeldState.spent`, which is a fact of the state of play. (b) and (c) are constructed for this request.
- (a) The role check refuses it as not permissible to the role, and C-B5.26 states the reason: the second actor learns nothing of the first move.
- (b) The state check refuses it, as a fact of the state of play, as not admissible naming the identity, and the second actor learns that the identity is spent.
- (c) A refusal of a kind of its own, naming that the identity is spent by another actor, is given at the role check, and the second actor learns that the identity is spent.

**What a ruling changes.**
- (a) C-B5.26 gains a sentence giving the refusal's type and its reason, and C-B5.8 and C-P5.4, which say the role check reads nothing of the state of play, gain an exception for the actor who spent the identity; C-B5's Version is raised; no `spec/` symbol changes; the pin stays a pin of the stated rule; the glossary is unchanged; it bears on 6.9, as the same clause is asked there.
- (b) C-B5.26 and C-B5.9 take the refusal, and C-B5.8's statement that the state check reads nothing about the actor gains an exception for the actor who spent the identity; `decide` changes; the pin turns; the glossary is unchanged; it bears on 6.9 as in (a).
- (c) C-B5.26 and the refusal kinds of C-B5.11 gain a kind, and C-B5.8 and C-P5.4 gain the exception of (a); `decide` and the kinds it refuses with change; the pin turns; the glossary's refusal kinds may gain it; it bears on 6.9 as in (a).

### 6.4 The covered fields of each version of the entry's byte form

**Items.** S5 F1 (remainder)

**Contract.** C-B3 (Version 0.5) (the Interface's clause, item (b), and C-B3.4, C-B3.14); `spec/functional/base.py::Envelope`, `spec/functional/base.py::COVERED`.

**Question.** Must the contract name the fields that a version of the entry's canonical byte form covers, and their order, or leave them to the code?

**Evidence.**
- `tests/functional/test_functional_base.py::test_an_entry_of_schema_1_keeps_its_hash_and_id` shows that an entry of version 1 keeps its hash and id, pinned to a value written before the version field was added, so version 1 covers exactly the fields it did.
- `tests/functional/test_functional_base.py::test_every_version_from_2_covers_schema` shows that every later version of `COVERED` lists the version field itself.

**Options.** Today the fields are named by version in the code (`COVERED`), and item (b) says only that the form is versioned with the schema version. (c) is constructed for this request.
- (a) Item (b) stays as it is, and the contract says that the list of covered fields is the code's, kept with each version, and is not stated in the contract.
- (b) Item (b) names the covered fields and their order as part of each version, version 1 being today's fields, and a test checks that an entry of version 1 still passes after a field is added in version 2.
- (c) Item (b) says that every version covers every field of the envelope but the hash itself, in a fixed order, so that adding a field is always a new version and no list is kept.

**What a ruling changes.**
- (a) C-B3's item (b) gains a sentence and its Version is raised; no `spec/` symbol changes; the version 1 pin stays a pin of a stated rule; the glossary is unchanged; it bears on 6.5 and 6.6, which are about the same clause.
- (b) C-B3's item (b) and C-B3.4 name the fields per version, and C-B3.14 says earlier versions stay readable by their list; `COVERED` is the list and is unchanged for version 1; the version 1 pin stays and a new test adds a field under version 2; the glossary is unchanged; it bears on 6.5 and 6.6 as in (a).
- (c) C-B3's item (b) and C-B3.4 state the rule; `COVERED` is derived from `Envelope`'s fields and not listed, and `entry` and `intact` change; the version 1 pin stays and the version 2 test of the list is dropped; the glossary is unchanged; it bears on 6.5 and 6.6 as in (a).

### 6.5 A retry after the head moved

**Items.** S5 F3

**Contract.** C-B3 (Version 0.5) (C-B3.5, C-B3.8, C-B3.13); `spec/functional/base.py::entry`, `spec/functional/base.py::check_chain`.

**Question.** When an append is retried after another entry has joined the same case's chain, must the retry be the entry as it was built, or may it be built again on the new head?

**Evidence.**
- `tests/functional/test_functional_chain.py::test_the_link_is_covered_by_the_entrys_own_hash_and_id` shows that the predecessor is inside the hash and the id, so an event built again on another predecessor has another hash and another id, and the pipeline cannot tell it from a new event.
- `tests/functional/test_functional_chain.py::test_the_base_keeps_no_head_so_an_entry_made_with_no_predecessor_has_none` shows that the base keeps no head and takes the predecessor as given; no test appends, loses the acknowledgement and retries, so the lost race and the retry are the contract's silence, read in the study's probe.

**Options.** Today C-B3.13 says only that a retry of the same event is safe, and C-B3.5 gives the id from the content. (c) is constructed for this request;
- (a) The contract says what happens today: an event built again on a new head has another id, so it is a new entry linked after the first, and a game or custodian that cannot accept two entries resends the entry as built.
- (b) C-B3.13 says that a retry resends the entry as built, with the same predecessor, and that an append names the head it was built on, so a lost race is the pipeline's refusal and the base's rebuild.
- (c) The id is taken over the event without its predecessor, so that an event built again on a new head has the same id and the pipeline tells the retry from a new entry; the hash still covers the predecessor.

**What a ruling changes.**
- (a) C-B3.13 and C-B3.5 gain a sentence each and C-B3's Version is raised; no `spec/` symbol changes; the id pin stays a pin of a stated rule; the glossary is unchanged; it bears on 6.4 and 6.6 as the same clause.
- (b) C-B3.13 gains the sentence and the append names its head; `entry` is unchanged and the pipeline's seam gains the head; the id pin stays; a new test appends, loses the acknowledgement, retries, and finds one entry; the glossary is unchanged; it bears on 6.4 and 6.6 as in (a).
- (c) C-B3.5 and C-B3.4 change, since the id no longer derives from all that the hash covers; `entry` changes; the id pin turns; the glossary is unchanged; it bears on 6.4 and 6.6 as in (a).

### 6.6 Events with no case

**Items.** S5 F4

**Contract.** C-B3 (Version 0.5) (C-B3.8, C-B3.9); C-B5 (Version 0.8) (C-B5.18, the base's own events); `spec/functional/base.py::Envelope`, `spec/functional/base.py::check_chain`.

**Question.** Do the events that belong to no case form one chain, one chain for each kind of event, or none?

**Evidence.**
- `tests/functional/test_functional_chain.py::test_two_cases_each_have_their_own_chain` shows that a chain is one case's entries, each case having its own.
- `tests/functional/test_functional_chain.py::test_an_entry_of_another_case_is_shown_and_the_check_never_returns_content` shows that an entry of another case in the list fails the check at its position; no test builds entries with no case, which `Envelope` allows and which `check_chain` passes as one chain (the study's probe).

**Options.** Today a list of entries with no case passes as one chain, and C-B3.8 says only that the case fixes the chain. (b) and (c) are constructed for this request.
- (a) Events with no case form one chain, and the contract says so.
- (b) Events with no case form one chain for each event kind, so that an authority result and a refusal before a case is named are two chains.
- (c) Events with no case form no chain: each carries no predecessor, and the check claims nothing for them.

**What a ruling changes.**
- (a) C-B3.8 and C-B3.9 gain a sentence and C-B3's Version is raised; no `spec/` symbol changes; no pin turns, and a new test builds case-less entries; the glossary is unchanged; it bears on 6.4 and 6.5 as the same clause.
- (b) C-B3.8 and C-B3.9 name the kind as the chain's key for a case-less event; `check_chain` and the pipeline's supply of a predecessor read the kind; no pin turns, and a new test builds two kinds of case-less entry; the glossary is unchanged; it bears on 6.4 and 6.5 as in (a).
- (c) C-B3.8 and C-B3.9 and C-B5.18 say the base's case-less events are not chained; `check_chain` refuses a case-less list as unchainable; no pin turns, and a new test builds case-less entries; the glossary is unchanged; it bears on 6.4 and 6.5 as in (a).

### 6.7 A contract for the coupling slot

**Items.** S7 F1

**Contract.** C-K1 (Version 0.2), C-K2 (Version 0.4) (C-K2.3, C-K2.8), C-K3 (Version 0.3), C-K4 (Version 0.3), C-K5 (Version 0.2) and C-K6 (Version 0.2), the six joins titled couplings; C-P2 (Version 0.5) (C-P2.5); C-B2 (Version 0.2) (C-B2.5); the glossary's *coupling* entry; `spec/logical/declarations.py::Condition`, `spec/functional/byoo.py::COUPLINGS`.

**Question.** Must the base state a contract for the glossary's coupling, the optional rule in a slot that answers true, false or cannot be determined over declared facts, and what must it hold?

**Evidence.**
- `tests/contract_examples/test_contract_review_desk.py::test_q8_a_guard_says_why_it_is_undetermined_and_two_reasons_give_two_refusals_each_naming_its_reason` shows that a guard answers with a reason where it cannot be determined, that `Condition` holds a name, a function, what it reads and what forecast it asks, and that neither the game declaration nor its module has a field or a name for a coupling slot; no clause tests a slot's three values or its schemas.

**Options.** Today the base states six named joins and a guard's three readings, and the glossary's coupling has no contract. The records name the missing contract and seven candidate invariants, not their text; (b) and (c) are constructed for this request from them.
- (a) The base states no contract for the slot: the contract says that the six joins and the guard's three readings are all it offers, and a game that wants the glossary's coupling supplies it behind an oracle.
- (b) A new contract states the slot's interface and its core: the facts in, each addressed by a declared name; one answer out, true, false or cannot be determined, with an unknown fact never counted as false; a declared schema for each fact and the answer; a typed refusal, and a failure in one coupling not stopping the others; no reach to an actuator.
- (c) As (b), and the contract also states that a coupling written as text is parsed over declared names and walked by the base's code within bounds, and that two couplings over the same facts can be compared so that a revision shows which results it changes.

**What a ruling changes.**
- (a) The glossary's *coupling* entry says that the base states no contract for the slot, and C-K1 to C-K6 are unchanged; no `spec/` symbol changes; no pin exists to turn; it bears on 6.2, since a guard's reading is the only three-valued answer the base states.
- (b) A new contract is added to `couplings.md` or `bindings.md` and the contracts README's table gains its id; `spec/` gains a declaration for the slot and its checks, built in phase 4; no pin turns, and new tests are written for each invariant; the glossary is unchanged; it bears on 6.2 as in (a), and on whether the six joins are instances of the slot, which the contract would say.
- (c) As (b), and the text form and the comparison of revisions are part of the contract, which adds a grammar and a walk to the base's own code; the glossary is unchanged; it bears on 6.2 as in (a).

### 6.8 One sensor for a variable, or several

**Items.** S8 F1

**Contract.** C-B1 (Version 0.5) (C-B1.5, C-B1.13); `spec/logical/binding.py::observation`, `spec/logical/binding.py::bind`.

**Question.** May a declared variable have more than one sensor, or exactly one?

**Evidence.**
- `tests/contract_examples/test_contract_fishery.py::test_f3_bind_refuses_two_sensors_claiming_one_variable` shows that binding refuses two sensors that claim one variable, and a sensor that claims every variable beside another bound sensor.
- `tests/contract_examples/test_contract_fishery.py::test_f3_two_gauges_read_one_stock_under_two_variables_and_their_readings_differ_in_procedure_and_time` shows that two gauges read one stock under two variables, their readings differing in source, procedure and time.

**Options.** Today binding refuses a second sensor for a variable, and C-B1.5's test form reads as if two sensors could read one record. (b) and (c) are constructed for this request.
- (a) A variable has exactly one sensor, and the contract says so; two sensors reading one record do so under two variables, as the example does.
- (b) A variable may have several sensors, and the state of play holds each reading apart, with its source, procedure and time, so that a guard names the reading it reads.
- (c) A variable may have several sensors, and the observation's update reads every reading of the variable and writes the one fact; the combining is the game's.

**What a ruling changes.**
- (a) C-B1.5's test form is rewritten to two variables over one record, and C-B1's Version is raised; no `spec/` symbol changes; the binding pins stay pins of a stated rule; the glossary is unchanged; it bears on 6.11, which is also about a hookup's declaration.
- (b) C-B1.5 and C-P1.9 say several readings are held apart, and C-P1's reading of a fact changes with it; `observation` and `bind` no longer refuse, and the facts of the state of play gain a source in their key; the two pins turn; the glossary's *sensor* entry may gain it; it bears on 6.11 as in (a).
- (c) C-B1.5 is as in (b) and C-P1.9 says the update reads all of a variable's readings; `observation` and `bind` no longer refuse and the observation update's input is a list of readings; the two pins turn; the glossary is unchanged; it bears on 6.11 as in (a).

### 6.9 How long a spent identity is remembered

**Items.** S9 F1

**Contract.** C-B5 (Version 0.8) (C-B5.16, C-B5.26); C-B1 (Version 0.5) (C-B1.2); `spec/functional/base.py::HeldState`.

**Question.** For how long must the base remember a spent identity, and what must a repeat after that answer?

**Evidence.**
- `tests/functional/test_move_identity.py::test_a_repeat_with_the_identity_actuates_nothing_and_returns_the_first_moves_state` shows that a repeat of a spent identity writes nothing and returns the first move's state; the specification keeps each spent identity in `HeldState.spent` and drops none, and no test runs a long log.
- `tests/functional/test_move_identity.py::test_a_repeat_is_not_decided_again_where_the_checks_would_now_refuse_it` shows that the repeat is answered from the spent entry and not decided again.

**Options.** Today the identity is remembered for as long as the held state, and C-B5.26 is silent on how long and on any later repeat; which C-B5.16's rule that the working state grows only with unsettled moves does not except. (b) and (c) are constructed for this request.
- (a) An identity is remembered for as long as its case is held, and the contract says so, with C-B5.16's bound read as excepting the spent identities.
- (b) A game declares a span for the memory of an identity, and a repeat after the span is a new move and writes again.
- (c) A game declares a span, and a repeat after the span is refused as cannot be determined, with the reason that the identity is past its span.

**What a ruling changes.**
- (a) C-B5.26 states the keeping and C-B5.16's last sentence is reworded to except it, and C-B5's Version is raised; no `spec/` symbol changes; the two pins stay pins of a stated rule; the glossary is unchanged; it bears on 6.3, which is about the same clause.
- (b) C-B5.26 gains the span and C-B5.16 holds; `GameDeclaration` gains the span and `HeldState.spent` is pruned; the first pin turns for a repeat past the span; the glossary is unchanged; it bears on 6.3 as in (a), and on C-B1.2, since a late write is then a new move with its own tokens.
- (c) As (b), with the refusal and its reason added to C-B5.26 and C-B5.11; the first pin turns for a repeat past the span; the glossary is unchanged; it bears on 6.3 as in (a).

### 6.10 What an actuation carries

**Items.** S9 F2

**Contract.** C-B1 (Version 0.5) (the conditional write, C-B1.14); C-B5 (Version 0.8) (C-B5.26, C-B5.27); the glossary's *actuation* entry; `spec/functional/base.py::key_of`, `spec/functional/base.py::Act`.

**Question.** What must the base hand the actuator with each write: the player, the time asked, and the key by which a later receipt names the move?

**Evidence.**
- `tests/functional/test_receipt_settle.py::test_the_key_is_the_identity_or_the_index_of_the_sending_resolution` shows that a receipt names a move by its identity or, with none, by the index of the resolution that sent it; C-B1's write lists no such index, and `Act` has no field for a player or a time.
- `tests/functional/test_receipt_input.py::test_a_move_with_an_identity_is_keyed_by_it` shows that the queue holds a move under its identity.

**Options.** Today C-B1's write passes a value, the tokens, the declared status and the identity; the specification gives the actuator the decision and the held state, from which the index is read; the glossary says an actuation carries its player and its time. (b) and (c) are constructed for this request.
- (a) The write is as the specification has it: a value, the tokens, the declared status, the identity and, for a move with no identity, the resolution's index as the key; the contract says so, and says that the player and the time are in the ledger entry for the call and are not handed to the actuator.
- (b) The write also lists the player, the time asked and the key, for every write, so that an actuation carries what the glossary says.
- (c) The write lists the key alone, the player and the time being left to the custodian's own record of the call, and the glossary's sentence is shortened to match.

**What a ruling changes.**
- (a) C-B1's write interface and C-B5.27 name the index as the key, C-B1's Version is raised; the glossary's *actuation* entry changes to say that the player and time are the ledger's; no `spec/` symbol changes; the key pin stays a pin of a stated rule; it bears on 6.9 as to the key of a move with an identity.
- (b) C-B1's write interface lists the three; `Act` or the actuator's input gains the player and the time, and `key_of` is unchanged; the key pins stay and a new test checks the three reach a stub actuator; the glossary is unchanged; it bears on 6.9 as in (a).
- (c) C-B1's write interface and C-B5.27 list the key; `key_of` is unchanged; the key pins stay; the glossary's *actuation* entry is shortened; it bears on 6.9 as in (a).

### 6.11 A deadline for an oracle's call

**Items.** S10 F1

**Contract.** C-B2 (Version 0.2) (C-B2.5, C-B2.6); C-B5 (Version 0.8) (the cost of the oracle, point 14); `spec/logical/declarations.py::Hooks`.

**Question.** Must the base bound how long it waits for an oracle's call, and who declares the bound?

**Evidence.**
- No test pins it: C-B2.6 says that a never-answering engine gives cannot be determined but states no bound and no field that declares one, and `spec/logical/declarations.py::Hooks` carries only `latency`, immediate or later, with no deadline.

**Options.** Today the contract names no bound and the declaration has no field for one. (b) and (c) are constructed for this request.
- (a) The base sets no bound, and the contract says that an oracle's latency is physical and that a deadline is the custodian's to enforce on the hookup.
- (b) A game declares a deadline for a call with the oracle's binding, after which the answer is cannot be determined and a late answer is discarded.
- (c) The custodian provisions a deadline for each hookup when the rig is built, the declaration names none, and the base reads an expiry as cannot be determined.

**What a ruling changes.**
- (a) C-B2.6's text and its test form say the bound is the custodian's and the never-answering stub is bound by its own hookup, and C-B2's Version is raised; no `spec/` symbol changes; no pin exists to turn; the glossary is unchanged; it bears on 6.8 as another hookup's declaration.
- (b) C-B2.6 gains the declared deadline and C-B5's point 14 is settled in part; `Hooks` gains the field and the call's code gains a wait that it can abandon; no pin turns, and a test binds a stub that never answers; the glossary is unchanged; it bears on 6.8 as in (a).
- (c) C-B2.6 gains the provisioned bound and says the declaration holds none; `Hooks` is unchanged and the oracle's call reads the provisioned deadline; no pin turns, and the same stub test is written; the glossary is unchanged; it bears on 6.8 as in (a).

### 6.12 What a tool of the adapter is

**Items.** S12 F1

**Contract.** C-B5 (Version 0.8) (C-B5.22, C-B5.3, C-B5.4); `spec/logical/listing.py::evaluate`.

**Question.** In the adapter's list of what an actor may call, is one entry an action across cases or one action in one case, and does each fetch of the list cost a listing?

**Evidence.**
- `tests/logical/test_logical_fa1_listing_rows.py::test_a_row_names_the_rule_check_as_unevaluated_exactly_when_its_write_values_come_from_parameters` shows that the listing's rows are keyed by action and case, each row carrying its own verdict and its own list of unevaluated checks, so that the listing holds one decision for each action in each case.
- `tests/logical/test_logical_fa1_listing_rows.py::test_the_rows_drawn_cover_refused_permissible_warned_and_estimated_rows` shows that a row carries a verdict, warnings and an estimate, and that some rows are estimated, which is a call to the oracle.

**Options.** Today no adapter is built and no clause says what an entry is; the listing's rows are one for each action and case. All three options are constructed for this request.
- (a) An entry is one action in one case, so that the list grows with the cases, and each fetch costs one listing, as in (b).
- (b) An entry is an action, with the case as an argument whose range is the listing's cases, and the contract says that each fetch of the list costs one listing, the oracle's calls for every row included.
- (c) An entry is an action the actor's roles hold, from the declarations alone, with no state check, and the rows with their verdicts are read by a separate call; a fetch of the list costs no oracle call.

**What a ruling changes.**
- (a) C-B5.22 gains a sentence for what an entry is, a row, and one for the cost; no `spec/` symbol changes; the pins stay; the glossary is unchanged; it bears on 6.11, where the oracle's cost is also asked.
- (b) C-B5.22 gains a sentence for what an entry is and one for the cost, and C-B5's Version is raised; no `spec/` symbol changes; the two pins stay pins of the listing as it is; the glossary is unchanged; it bears on 6.11 as in (a).
- (c) C-B5.22 is rewritten so that the list is not the listing, and C-B5.3's relation to it is stated; `spec/logical/listing.py` gains the role-only list; the pins stay and a new test compares the list with the grants; the glossary's *listing* entry may change; it bears on 6.11 as in (a).

### 6.13 The word envelope

**Items.** V1

**Contract.** The glossary's *envelope* entry (the range of play that counts as acceptable, also used by *unquantified*, *guarantee*, *harm bound*, *hazard* and *recovery*); C-P4 (Version 0.3), C-B3 (Version 0.5), C-B4 (Version 0.1), C-K5 (Version 0.2), C-K6 (Version 0.2) and C-B5 (Version 0.8), which use the word for a ledger event's wrapper; `spec/functional/base.py::Envelope`, `spec/logical/clock.py::TimedEnvelope`, `spec/logical/declarations.py::refuse_envelope`.

**Question.** Which word must name a ledger event's wrapper, given that the glossary's *envelope* is the acceptable range of play?

**Evidence.**
- No test pins it: the glossary entry gives the word one sense, the range of play, while C-B3 and `spec/functional/base.py::Envelope` use it for the fields every ledger event carries; neither sense is tested as a word.

**Options.** Today both senses are in use. (b) and (c) are constructed for this request, and neither names the new word, which is yours to give.
- (a) Both senses stay, and the glossary's entry says that the contracts and the specification also use the word for a ledger event's wrapper.
- (b) The ledger event's wrapper keeps *envelope*, and the range of play takes another word in the glossary and everywhere it is used.
- (c) The glossary keeps *envelope* for the range of play, and the ledger event's wrapper takes another word in the contracts and the specification.

**What a ruling changes.**
- (a) The glossary's *envelope* entry gains a second sense; the contracts and `spec/` are unchanged; no test turns; it bears on 6.14, which is the same kind of question about another word.
- (b) The glossary's entries *envelope*, *unquantified*, *guarantee*, *harm bound*, *hazard* and *recovery*, their crosswalk and the sentences that use the range of play change; the contracts and `spec/` are unchanged; no test turns except the glossary's own checks; it bears on 6.14 as in (a).
- (c) The wrapper's word changes in C-P4, C-B3, C-B4, C-K5, C-K6 and C-B5, each Version raised, and in `Envelope`, `TimedEnvelope`, `refuse_envelope` and the tests that name them (the chain, base, time, records, binding, tender, trace and example tests); the glossary's section 9 records the retired use; it bears on 6.14 as in (a).

### 6.14 The word answer

**Items.** V2

**Contract.** The glossary's *answer* line in section 9 (the word is kept for an oracle's reply) and its *oracle* entry; C-P2 (Version 0.5), C-K2 (Version 0.4), C-B1 (Version 0.5), C-B2 (Version 0.2), C-B3 (Version 0.5) and C-B5 (Version 0.8), which use the word for a guard's reply and for a hookup's; `spec/logical/declarations.py::Undetermined`, `spec/logical/oracles.py::OracleRaw`.

**Question.** Must *answer* name an oracle's reply alone, with other words for a guard's and a hookup's reply, or may it name any call's reply?

**Evidence.**
- WP27's vocabulary review (03:53) and the index's V2 row name a guard's and an adapter's reply; the contracts' case for a hookup is C-B1.10.
- No test pins it: the glossary keeps *answer* for an oracle's reply, while C-P2.5 says a guard answers true, false or cannot be determined, C-B1.10 says a system of record answers cannot be determined, and the docstring of `spec/logical/declarations.py::Undetermined` calls it a guard's answer.

**Options.** Today both uses stand. (b) is constructed for this request, and does not name the other words, which are yours to give.
- (a) The word is a general one for any call's reply, and the glossary says that it also names an oracle's reply, as its oracle entry has it.
- (b) The word is kept for an oracle's reply alone, and the contracts and the specification say something else for a guard's and a hookup's reply.

**What a ruling changes.**
- (a) The glossary's section 9 line for *answer* is reworded to say the word is general and has a special use for an oracle; the contracts and `spec/` are unchanged; no test turns; it bears on 6.13, which is the same kind of question about another word.
- (b) The word changes in C-P2, C-K2, C-B1, C-B2, C-B3 and C-B5, each Version raised, and in the docstrings and names of `spec/logical/components.py`, `spec/logical/oracles.py`, `spec/logical/declarations.py` and `spec/functional/base.py`; the vocabulary check's list gains the retired use; it bears on 6.13 as in (a).
