# Request 4: the hookups

| | |
|---|---|
| **Batch** | 4 of 5 |
| **Contract area** | hookups: the sensor, the actuator and the oracle (C-B1, C-B2, C-B5) |
| **Sitting** | The second, with requests 2, 3 and 5 |
| **Settles** | F3, F4, Q2, RK, X4, X5, Q3 (six questions, 4.1 to 4.6) |

**How to read it.** Each question has one answer: choose one lettered option. Each option is a plain statement of what the base and a game would do. Where today's behaviour is coherent, one option keeps it and states it in the contract; the options are listed with today's behaviour first and then by how much changes. The evidence is a pinned test that shows today's behaviour, or, for RK and Q3, the record row that names the gap. Under each question, the last label says what a ruling would edit, so that you need not open the records. One word is used in a sense that differs from a Mission 2 title, *oracle*; a second title is cited for its likeness. C-B1 is titled *Domain adapter*: it serves one system of record through a read and a conditional write, so it holds both the sensor's and the actuator's side of what the glossary calls hookups, and its *adapter* is the glossary's adapter. C-B2 is titled *Oracle*: it is the interface by which a metric's measures are computed (a use the glossary retires: a measure is computed from the state of play, inside the game), and the glossary's *oracle* is a machine outside the game that answers a question the game cannot answer by querying itself (an execute is answered by one). Question 4.6 is about the glossary's sense; of the C-B2 clauses it cites, C-B2.5 types an answer and C-B2.7 limits what an oracle sees.

### 4.1 A reading's how and when

**Items.** F3

**Contract.** C-B1 (Version 0.2) (its read call, and C-B1.5: every observation, which the glossary calls a reading, carries its source and the time of the read); `spec/functional/base.py::Read`, `spec/logical/binding.py::observation`.

**Question.** Must a reading say how it was taken and when the sensor took it, beyond which sensor took it?

**Evidence.**
- `tests/contract_examples/test_contract_fishery.py::test_f3_bind_refuses_two_sensors_claiming_one_variable` shows that assembly refuses two sensors that claim one variable, so a variable has one sensor.
- `tests/contract_examples/test_contract_fishery.py::test_f3_two_gauges_read_one_stock_under_two_variables_and_their_readings_differ_only_in_source` shows that a reading holds a value, a token, a source and a time, so two gauges that read one stock alike differ only in the name of the source.
- `tests/contract_examples/test_contract_fishery.py::test_f3_a_readings_time_is_the_resolution_index_not_a_time_at_the_sensor` shows that a reading's time is the index of the resolution that read it, and a change in the world shows in its token and not in a time.

**Options.** Today's behaviour first, then by how much changes. The records name a how and a when for a reading (the glossary's *reading* entry, and the research row for F3); no option is constructed beyond them.
- (a) A reading keeps its value, token, source and the index of the resolution that read it, and the contract says that its how is the sensor's name and its time is the resolution index.
- (b) A reading gains a how, a procedure name that each sensor declares, and its time stays the resolution index.
- (c) A reading gains the time at which the sensor took it, beside the resolution index, and has no how.
- (d) A reading gains both the declared how and the time at which the sensor took it.

**What a ruling changes.**
- (a) C-B1's read call and C-B1.5 are reworded to state the sensor's name as the how and the resolution index as the time; `Read` and `observation` are unchanged; the three pins stay pins of a stated rule; the glossary's *reading* entry changes, since it says a reading carries which sensor, how and when; it bears on 4.2, since how and source are fields of one reading, and on 1.1 as ruled (13:33): the world model declares how an observation bears on the facts, and that declaration reads what a reading carries.
- (b) C-B1's read call and C-B1.5 gain a declared how per sensor; `Read` gains a field and `observation` sets it from the sensor; the two-gauges pin turns into a check that two procedures read one stock under different hows; the time pin stays; the glossary is unchanged; it bears on 4.2, since how and source are fields of one reading, and on 1.1 as ruled (13:33): the world model declares how an observation bears on the facts, and that declaration reads what a reading carries.
- (c) C-B1's read call and C-B1.5 gain the sensor's own time as a second time; `Read` gains a field and `observation` sets it; the time pin turns into a check of both times; the two-gauges pin stays; the glossary's *reading* entry changes, since it says which sensor, how and when and would lose its how; it bears on 4.2, since how and source are fields of one reading, and on 1.1 as ruled (13:33): the world model declares how an observation bears on the facts, and that declaration reads what a reading carries.
- (d) The edits of (b) and (c) together; the two-gauges and time pins both turn; the glossary is unchanged; it bears on 4.2, as in (b), and on 1.1 as ruled (13:33): the world model declares how an observation bears on the facts, and that declaration reads what a reading carries. In every option the claim-check pin holds, since the claim check is not touched.

### 4.2 What a source vouches for

**Items.** F4

**Contract.** C-B1 (Version 0.2) (C-B1.5, a source; C-B1.9, only declared affordances); `spec/functional/base.py::Read`, `spec/logical/binding.py::bind`.

**Question.** Must the base make a reading's source something a game can trust beyond the sensor's own claim, and if so by what means?

**Evidence.**
- `tests/contract_examples/test_contract_dock_gate.py::test_f4_a_sensor_that_names_the_records_as_its_source_is_taken_for_them` shows that a sensor that reads a falsehood under the records' name is taken for the records, and the same falsehood under its own name is refused, so only the name decides.
- `tests/contract_examples/test_contract_dock_gate.py::test_f4_the_binding_does_not_ask_that_a_source_name_one_sensor_and_a_reading_holds_no_proof` shows that binding accepts a second sensor under the records' name, and a reading's source is a string with no field for a proof.

**Options.** Today's behaviour first, then by how much changes. The records name who vouches for a source and a receipt, and the research row lists attestation and signed receipts as candidates; (b) is constructed for this request, and the records name only the question it answers.
- (a) A source stays the name the sensor supplies, and the contract says it is a label: a game that must resist spoofing relies on the custodian's choice of which sensors are bound.
- (b) A game declares the source names it accepts for each variable, and assembly refuses a binding in which two sensors carry one name or a sensor's name is not declared.
- (c) A reading carries a proof of its source, which the base checks at each read and refuses where it fails, and what counts as proof is the sensor's adapter's.

**What a ruling changes.**
- (a) C-B1.5 is reworded to call the source a label and to name the custodian's provisioning as what a game relies on; `Read` and `bind` are unchanged; both pins stay pins of a stated rule; the glossary's *reading* entry changes, since it says the source lets a game resist spoofing; it bears on 4.1 and 4.3.
- (b) C-B1.5 and C-B1's refusals at assembly gain the declared names, and a declaration of them is added whose home (the game's declarations or the binding) is not ruled; C-B1.5 speaks of the system of record's declared name, which differs from the spec's sensor name, and the edit says which is checked; `bind` refuses the two cases; the second pin turns into a check that the twin sensor is refused, and the first stays, to show a sensor can still lie under a declared name; the glossary is unchanged; it bears on 4.1, since how and source are fields of one reading, and on 4.3, since a receipt's maker is as unproved as a source.
- (c) C-B1's read call, C-B1.5 and its refusals gain the proof; `Read` gains a field and `bind` and `observation` check it; both pins turn; the glossary's *reading* entry gains the proof; it bears on 4.1 and 4.3.

### 4.3 A retry's identity

**Items.** Q2

**Contract.** C-B1 (Version 0.2) (the conditional write and its receipt; C-B1.2, C-B1.7); C-B5 (Version 0.3) (C-B5.14 to C-B5.16); `spec/functional/base.py::MoveResult`, `spec/logical/components.py::advance`.

**Question.** When an actuation's receipt is dropped, must the base be able to tell a retry of that move from a new move?

**Evidence.**
- `tests/contract_examples/test_contract_dock_gate.py::test_q2_a_dropped_receipt_leaves_the_badge_outside_and_a_retry_is_a_new_move` shows that with the receipt dropped, the write is actuated twice, the retry is as permissible as the first move, and neither a move nor a result holds anything that names a retry; the result is cannot be determined, or no result when the receipt says nothing.
- `tests/contract_examples/test_contract_dock_gate.py::test_q2_a_dropped_receipt_lets_a_second_badge_enter_the_occupied_berth` shows that with the receipt dropped no entry is held, so a second badge enters the occupied berth (this pin is also 4.5's).
- `tests/contract_examples/test_contract_dock_gate.py::test_q2_a_late_receipt_has_no_way_into_the_held_state` shows that a receipt for an earlier move arrives at a later resolution and nothing in that resolution asks for it (this pin is also 4.5's).

**Options.** Today's behaviour first, then by how much changes. The records name the gap (the contract is silent on a retry's identity) and an actuation's identity that is the same across repeats (the actuator entry of `notes/mission-3/research/hookups.md`; the glossary's *actuation* entry says only that an actuation carries the move it serves), which (b) follows; (c) is constructed for this request.
- (a) A retry is a new move, and the contract says so: a dropped receipt leaves the result cannot be determined, the next call is a new move, and a game that needs a write once only makes its guard read the confirmation.
- (b) A move carries an identity, which the caller supplies or the base derives, and the actuation passes it on so that a repeated identity is the same move.
- (c) The base takes no new move on a case while an earlier actuation on it has no receipt, until a later reading settles it.

**What a ruling changes.**
- (a) C-B5.14 to C-B5.16 and C-B1's conditional write state the rule; `MoveResult` and `advance` are unchanged; the three pins stay pins of a stated rule; the glossary is unchanged; it bears on 4.4 and 4.5, and on 4.2, since a receipt's maker is as unproved as a source.
- (b) C-B1's conditional write and C-B5.14 to C-B5.16 gain the identity and what a repeat does; `Act` and `MoveResult` gain a field and `advance` reads it; the first pin turns into a check that a retry is recognised, and the other two stay as 4.5's; the glossary is unchanged, since the *actuation* entry already says it carries the move it serves; it bears on 4.4 and 4.5, and on 4.2 as in (a), and on 1.2 as ruled (13:10): the ruling line says what posterior state a guard reads for a move whose identity repeats one already actuated.
- (c) C-B5.16's position gains an unreceipted state and C-B5.14 to C-B5.16 say what it refuses; `HeldState` and `advance` change; only the first pin turns, and the second turns only if a guard reads the unreceipted state (4.5(b)); the glossary's *result* entry may gain a kind; it needs an unreceipted state in the held state, so it is incompatible with 4.5(a); it bears on 4.4 and 4.5, and on 4.2 as in (a), and on 1.2 as ruled (13:10): a guard reads the prior state, which would carry the unreceipted state if the held state holds it.

### 4.4 The typed result of a move

**Items.** RK

**Contract.** C-B5 (Version 0.3) (the typed result and typed refusal of its action contract; C-B5.11, C-B5.15, C-B5.18); `spec/functional/base.py::MoveResult`, `spec/functional/base.py::Reply`.

**Question.** Which kinds must a move's typed result have?

**Evidence.**
- `notes/mission-3/code-inventory.md`, section 6, the R-5 row: the specification has the kinds applied, no write, stale and cannot be determined with refusals apart in `Reply`'s decision, and only a permit (the specification's name for a move that is admissible and permissible) carries warnings, so the glossary's four kinds are not one type there; the symbols are `spec/functional/base.py::MoveResult` and `spec/functional/base.py::Reply`.
- `tests/contract_examples/test_contract_dock_gate.py::test_q2_a_dropped_receipt_leaves_the_badge_outside_and_a_retry_is_a_new_move` shows that a dropped receipt gives the kind cannot be determined, or no result when the receipt says nothing; cannot be determined is a kind of the move result and is not among the glossary's four.

**Options.** Today's behaviour first, then by how much changes. Today a reply holds a decision, which is an admissible and permissible move with its warnings or a refusal, and a move result of the kinds actuated, no write, stale and cannot be determined; the glossary's four are refused, stale, applied and applied and actuated. This request reads `actuated` as applied and actuated, `no write` as applied, and `cannot be determined` as outside the glossary's four; that mapping is this request's reading. It has two strains: in the eligibility example (`spec/functional/examples/eligibility.py`, `actuate`) the assessment's move result is of the kind `actuated` yet writes nothing, while a move with nothing to write is `no write`, and cannot be determined belongs to couplings, to guards (1.3 as ruled (13:10)) and to C-B1.10's answer for a conditional write. The records name the glossary's four kinds and the gap; (b) and (c) are shapes constructed for this request.
- (a) The reply keeps two values, a decision and a move result, and the contract states the kinds of each and where a warning rides, and says that the glossary's four kinds are read across them.
- (b) The result becomes one value of five kinds, the glossary's four and cannot be determined, and each kind carries its warnings.
- (c) The result becomes one value of exactly the glossary's four kinds, each carrying its warnings, and what an actuator or a system of record could not determine is a field of the result and not a kind.

**What a ruling changes.**
- (a) C-B5's action contract and C-B5.11, C-B5.15 and C-B5.18 list the kinds and where warnings ride; `MoveResult` and `Reply` are unchanged; the declined-write names of C-B5.15 and the logged result of C-B5.18 stay on the move result as the contract text has them, and `MoveResult` has no field for them today and gets none; the Q2 pin stays a pin of a stated kind; the glossary's *result* entry changes to say how its four kinds map; it bears on 4.3 and 4.5, since a receipt's absence is a kind of this result, and on 1.1 as ruled (13:33): each change is recorded with its kind (move, forecast, measured), a sort beside this result's kinds, which the ruling line keeps apart or maps.
- (b) C-B5's action contract and C-B5.11, C-B5.15 and C-B5.18 define one result of five kinds with warnings on each; the declined-write names and the logged result become fields of the one result; `Reply` and `MoveResult` merge into one type and the refusal moves into it; the Q2 pin turns into a check of the merged type; the glossary's *result* entry gains cannot be determined as a kind; it bears on 4.3 and 4.5, as in (a), and on 1.1 as ruled (13:33): each change is recorded with its kind (move, forecast, measured), a sort beside this result's kinds, which the ruling line keeps apart or maps.
- (c) C-B5's action contract and the same clauses define the four kinds and a field for what could not be determined, and C-B1's replies of cannot be determined map to that field; the declined-write names and the logged result are fields of the result beside it; `Reply` and `MoveResult` merge as in (b) and `advance` reads the field; the Q2 pin turns; the glossary is unchanged; it bears on 4.3 and 4.5, as in (a), and on 1.1 as ruled (13:33): each change is recorded with its kind (move, forecast, measured), a sort beside this result's kinds, which the ruling line keeps apart or maps, and on 1.3 as ruled (13:10): a reason may be attached to cannot be determined.

### 4.5 What a dropped or a late receipt leaves in the held state

**Items.** X4, X5

**Contract.** C-B1 (Version 0.2) (the conditional write and its receipt); C-B5 (Version 0.3) (C-B5.14 to C-B5.16); `spec/functional/base.py::HeldState`, `spec/functional/base.py::MoveResult`.

**Question.** What must the held state say about a move whose actuation's receipt is dropped or arrives after its resolution?

**Evidence.**
- `tests/contract_examples/test_contract_dock_gate.py::test_q2_a_dropped_receipt_lets_a_second_badge_enter_the_occupied_berth` shows that the guard reads held positions, none is held inside while the world holds a confirmed entry, and so a second badge enters the occupied berth.
- `tests/contract_examples/test_contract_dock_gate.py::test_q2_a_late_receipt_has_no_way_into_the_held_state` shows that a receipt for an earlier move arrives at a later resolution and nothing in it carries the receipt, so the badge stays outside though confirmed.

**Options.** Today's behaviour first, then by how much changes. The records name the question (the two discoveries); (b) and (c) are constructed for this request.
- (a) The held state ignores an actuation without a receipt and a late receipt has no input, and the contract says so: only a later reading changes what the held state says, and a game guards on a reading.
- (b) The held state records an actuation without a receipt as pending on its case, guards can read it, and only a later reading settles it.
- (c) As (b), and a resolution takes the receipts that have arrived as an input, which settle the pending actuation before the next move is checked.

**What a ruling changes.**
- (a) C-B1 and C-B5.14 to C-B5.16 state the rule; `HeldState` and `MoveResult` are unchanged; both pins stay pins of a stated rule; the glossary is unchanged; it is incompatible with 4.3(c), which needs an unreceipted state in the held state; it bears on 4.3 and 4.4, since a receipt's absence is a kind of the result there, and on 1.1 as ruled (13:33): a reading taken into the state of play is a measured update.
- (b) C-B5.16's position and C-B5.14 to C-B5.16 gain the pending record and say who reads it; `HeldState` gains it, so the prior state a guard reads carries it; the first pin turns into a check that the second badge is refused and the second stays; the glossary is unchanged; it bears on 4.3 and 4.4 as in (a), and on 1.2 as ruled (13:10): the pending record is part of the prior state, which a guard reads, and on 1.1 as ruled (13:33): a reading taken into the state of play is a measured update.
- (c) The edits of (b), and C-B1's receipt and C-B5.14 to C-B5.16 gain the receipt as an input of a resolution; `HeldState` and the resolution's inputs in `spec/functional/byoo.py` change; both pins turn; the glossary's *resolution* entry gains the input; it bears on 4.3 and 4.4 as in (a), and on 1.2 as ruled (13:10), as in (b), and on 1.1 as ruled (13:33): a reading taken into the state of play is a measured update, and the ruling line says which kind a receipt taken in is recorded with.

### 4.6 How the base holds that an oracle never acts on the world

**Items.** Q3

**Contract.** C-B2 (Version 0.1) (C-B2.5, three typed answers; C-B2.7, the oracle sees only its batch; read as a title in the older sense, with this question in the glossary's sense); `spec/logical/oracles.py::execute`.

**Question.** How must the base hold that an oracle never acts on the world, when an oracle's interface cannot guarantee it?

**Evidence.**
- `notes/mission-3/research/README.md`, the Q3 row: an interface's own statement of whether a call changes anything is untrusted unless its server is, so the glossary, and the boundaries record's K-4 and WB-4, rely on where an answer goes and not on the interface; the symbol is `spec/logical/oracles.py::execute`, which writes nothing. No example needed it and no test pins it.

**Options.** Today's behaviour first, then by how much changes. The records name the hold by where an answer goes, and name a check or the custodian's provisioning rule as the open choice (the Q3 row of the research record); the forms of (b) and (c) are constructed for this request.
- (a) The base holds it by where an answer goes: an answer is never written as a reading or an observation and is wired to neither the sensor's observation nor the actuator (WB-4 and K-4 of the boundaries record), and the contract says this is the whole of the base's hold and that what the machine behind an oracle does is the custodian's provisioning.
- (b) The contract also requires a test of each bound oracle, run beside a system of record that records every write, showing that it saw none.
- (c) The contract also requires that an oracle be bound with no write access to any system of record, and the binding declares that it has none; the base refuses a binding that declares otherwise.

**What a ruling changes.**
- (a) C-B2 and the contract text on where an answer goes state the rule and its limit; `execute` is unchanged; no pin exists to turn; the glossary is unchanged; no other question.
- (b) C-B2 gains a test form for each bound oracle, and the base's code is unchanged; a new test is written and no pin turns; the glossary is unchanged; no other question.
- (c) C-B2 gains a declaration and an assembly refusal, and the provisioning rule is stated for the custodian; `execute` and the oracle binding gain the declaration; a new check is written and no pin turns; the glossary is unchanged; it bears on 5.2, since the custodian's provisioning is stated there too.
