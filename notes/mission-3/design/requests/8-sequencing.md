# Request 8: the sequencing engine

| | |
|---|---|
| **Batch** | 8 |
| **Contract area** | The sequencing engine (C-P2, C-P4, C-B1, C-B3, C-B5), with the oracle's call (C-B2), the improvement rule (C-P3, C-K4) and one glossary word |
| **Sitting** | The fifth: with WP30's text, for your review |
| **Settles** | S5 F3 and S5 F4 (8.1), S8 F1 (8.2), S10 F1 (8.3), S12 F1 (8.4), V1 (8.5), and the fourth improvement-rule form under the batch's state (8.6) |
| **Ruled** | In the fifth to eighth sittings, Thu 31 Dec 2026; his words are in `work-packages/MISSION-3-decisions.md` and `work-packages/WP30-decisions.md` at these times, and each ruling is cited with the clauses that now carry it, at their Versions on `dev` after WP30's closing records. 8.1 at 15:47, in the sixth sitting, after the option sheet he asked for at 12:58: option (b), the engine writes each case entry's predecessor at the sequence index, from a head per case and one for events with no case (C-B3 (Version 0.10): C-B3.8, C-B3.13, C-B3.18; C-B5 (Version 0.18): C-B5.16, C-B5.29, C-B5.30, C-B5.33; C-P4 (Version 0.8): C-P4.4). 8.2 at 12:58: each sensor's reading for a variable is held apart with its source, and readings are fused only by a fusion the world model declares (C-P1 (Version 0.7): C-P1.9; C-B1 (Version 0.7): C-B1.5; C-B5.34). 8.3 at 12:58, an option the request did not list: the custodian provisions each bound on a held request's wait and on an oracle's call, a game may declare a shorter one and never a longer one, which is refused at assembly, and expiry reads as cannot be determined (C-P4.11; C-B2 (Version 0.7): C-B2.6; C-B5.30). 8.4 at 14:46, in the sense of *execute* he chose at 15:00: a write resolves atomically in its call, and an execute is replied to without the oracle's answer, which is read later; what one tool-list entry is, which he left to the text, is Q1's (C-B5.34, C-B5.37; C-B2.6 and C-B2's Interface; C-P3 (Version 0.6): C-P3.6's test form; C-P4's Interface). 8.5 at 14:46, option (c), and its word at 15:47: the wrapper is the *bundle*, and the glossary's section 9 records *envelope*'s retired use (C-P4.4 and C-P4's Interface; C-B3's Interface and item (b), C-B3.1, C-B3.10, C-B3.14; C-K5 (Version 0.3): C-K5.4; C-K6 (Version 0.3): C-K6.4; the glossary's *bundle*). 8.6 at 14:46, option (a), with the fourth improvement-rule form's bound composing along a batch's moves (C-P4.13; C-B5.35; C-P3.5). The sixth sitting's follow-ups, at 15:47: Q1, an option the sheet did not list, a tool-list entry is one action in one case, filtered by the actor's roles and the state check's first stage and read by a lookup that calls no oracle (C-B5.3, C-B5.4, C-B5.22; C-K7 (Version 0.4): its Interface); Q2, option (b), byoo holds an execute's answer as a signal at its own index, read by its move's actor through the move's identity (C-B5.5, C-B5.16, C-B5.28, C-B5.29, C-B5.31, C-B5.34, C-B5.36, C-B5.37; C-B2.6 and C-B2's Interface; C-P4.9); Q3, each fourth-form rule declares two switches, each on unless declared off, all four combinations allowed (C-P3.5; C-K4 (Version 0.5): C-K4.4; C-B5.35, C-B5.37; C-P4.11, C-P4.13). The seventh sitting's five points, at 17:16: (1) option (b), with the identity gates revisited, so an event with no index links in its case's chain only where its caller was identified and the rig holds the case, and otherwise in the chain of no case (C-B3.8, C-B3.18; C-B5.29, C-B5.30); (2) a listing row need not call a coupled guard's coupling every time: its answer is kept, keyed by the coupling, the case and the values of the facts it reads rather than by session (the ACE's reading, WP30-decisions, 17:41), and reused while they are unchanged (C-B5.3, C-B5.4, C-B5.16, C-B5.22; C-K7's Interface); (3) option (a), the custodian bounds an execute's job from its taking, a game may declare a shorter bound, and at the bound byoo enters cannot be determined as the answer (C-B2.6 and C-B2's Interface; C-B5.34, C-B5.36, C-B5.37); (4) option (a), the switches act under the batch's state only (C-B5.35, as written); (5) the switches are named *settle first* and *judge in order* (C-P3.5; C-B3.8, C-B3.18; C-B5.33, C-B5.35, C-B5.37). The texts, each approved as written: WP30's text at `e3ef5c452` at 12:58; WP30-pack at `77e8cf69f` (8.2 to 8.6) at 15:47; WP30-join at `01e7cfb7c` (8.1, 8.5's word, Q1 to Q3) at 17:16; WP30-U13 at `4081dd6f8` (the five points) at 18:23, in the eighth sitting. Which batch takes an item at a closing instant is a low-level call, not a ruling (WP30-decisions, 18:33; C-P4.8). The questions below stand as they were put, the record of what was asked. |

**How to read it.** Each question has one answer: choose one lettered option. Each option is a plain statement of what the base and a game would do. The options are listed with today's behaviour first and then by how much changes, which is not a ranking; where today's behaviour is coherent, option (a) keeps it and states it in the contract. The evidence is a pinned test that shows today's behaviour or, where no test pins it, the contract clause and the symbol of `spec/`, said so. Under each question, the last label says what a ruling would edit. Questions 8.1 to 8.5 are request 6's 6.5 with 6.6, 6.8, 6.11, 6.12 and 6.13, which the engine's design (`notes/mission-3/design/sequencing.md`) takes in and cannot settle alone (`work-packages/WP30-U3-trace.md`); 8.6 is where the fourth form of 7.1 meets the engine's batch rule (WP31-decisions, 10:07). Contracts are cited at the Versions of WP30's text, which goes to you with this request; nothing here changes a contract. *Pool*, *batch*, *sequence index* and *counter* are used in their everyday senses, as that text uses them, and are not in the glossary. *Envelope* is used for a ledger event's wrapper, as the contracts use it (8.5 asks about it). Mission 2's titles C-B2 *Oracle* and C-K4 *Process–metric coupling* use those words in another sense than the glossary's; they are cited as titles.

### 8.1 Where a case entry's link is made, and the events with no case

**Items.** S5 F3, S5 F4

**Contract.** C-B3 (Version 0.6) (C-B3.5, C-B3.8, C-B3.9, C-B3.13, C-B3.18); C-B5 (Version 0.11) (C-B5.16, C-B5.18, C-B5.33); C-P4 (Version 0.4) (C-P4.4); `spec/functional/base.py::entry`, `spec/functional/base.py::check_chain`, `spec/functional/base.py::Envelope`.

**Question.** Must a case entry's predecessor be assigned where the engine fixes the sequence or supplied by the pipeline the custodian binds, and what chain must the events with no case form?

**Evidence.**
- `tests/functional/test_functional_chain.py::test_the_link_is_covered_by_the_entrys_own_hash_and_id` shows that the predecessor is inside the hash and the id, so an entry built again on a new head has another id and the pipeline cannot tell it from a new entry.
- `tests/functional/test_functional_chain.py::test_the_base_keeps_no_head_so_an_entry_made_with_no_predecessor_has_none` shows that the base keeps no head and takes the predecessor as given.
- `tests/functional/test_functional_chain.py::test_two_cases_each_have_their_own_chain` shows that a chain is one case's entries; no test builds entries with no case, which `Envelope` allows and `check_chain` passes as one chain.
- `tests/contract_examples/test_contract_tender.py::test_q7_each_entry_names_its_predecessor_in_the_envelope_and_no_log_rule_does` shows that the link is the envelope's and that no ledger slot rule names it.

**Options.** This question reopens your ruling 5.1 (Wed 30 Dec 2026, 14:35): (a) keeps it as the ACE read it (C-B3.8, the pipeline supplies each predecessor and the base keeps no head), and (b) to (d) move the link to where the engine gives the entry its sequence index (C-B5.33), so that no caller builds on a head and no retry can lose a race. The chain per case stands under (a) to (c); under (d) each case's chain is read from the one chain. One chain for each event kind, request 6's 6.6 (b), is not offered again: no source the research read keeps one (the research record, 6.6), and four options are the limit. (b) to (d) are constructed for this request from the research record's findings for 6.5 and 6.6.
- (a) The pipeline supplies each case entry's predecessor and the base keeps no head, as today, a retry resends the entry as built, and the events with no case form one chain, as the check passes them today; the contract says so.
- (b) The engine assigns each case entry's predecessor when it gives the entry its sequence index, so a retry resends the same entry, and the events with no case form one chain, linked the same way.
- (c) As (b), with the events with no case forming no chain: each carries no predecessor, and the check claims nothing for them.
- (d) The engine links every item, with a case or none, to the one before it in the canonical sequence, so that the sequence is the one chain and each case's chain is read from it by its key, and a retry resends the same entry.

**What a ruling changes.**
- (a) C-B3.8, C-B3.9 and C-B3.13 each gain a sentence and C-B3's Version is raised; no `spec/` symbol changes; the link and head pins stay pins of a stated rule, and a new test builds entries with no case; the glossary is unchanged; it bears on 5.1 as ruled (14:35): none, and on 8.5, since no option makes a batch an entry.
- (b) C-B3.8 says the engine assigns each predecessor at the sequence index, C-B3.13 that a retry resends the entry as built, C-B3.18 and C-B5.33 carry the link, and C-B5.16's working state gains each chain's head; C-B3's and C-B5's Versions are raised; `entry` takes its predecessor from the engine and `check_chain` is unchanged; the head pin turns, and a new test appends, loses the acknowledgement, retries and finds one entry; the glossary is unchanged; it bears on 5.1 as ruled (14:35), whose reading by the ACE (WP27 default 10) it replaces, and on 8.5 as in (a).
- (c) As (b), and C-B3.8, C-B3.9 and C-B5.18 say the base's case-less events are not chained; `check_chain` refuses a case-less list as unchainable; the head pin turns, and a new test builds case-less entries; the glossary is unchanged; it bears on 5.1 as ruled (14:35) and on 8.5, as in (b).
- (d) C-B3.8 and C-B3.9 say that the canonical sequence is the one chain and a case's chain is read from it by its key, C-B3.13 that a retry resends the entry as built, C-B3.18 and C-B5.33 carry the link, and C-B5.16's working state gains the sequence's head; C-B3's and C-B5's Versions are raised; `entry` takes its predecessor from the engine and `check_chain` checks the whole sequence and reads a case's chain by its key; the head pin and the per-case chain pin turn, and a new test reads two cases' chains from one sequence; the glossary is unchanged; it bears on 5.1 as ruled (14:35), whose chain per case it makes a view of the one chain, and on 8.5 as in (a).

### 8.2 Several sensors for one variable

**Items.** S8 F1

**Contract.** C-B1 (Version 0.6) (C-B1.5, C-B1.13, C-B1.16); C-P1 (Version 0.6) (C-P1.9, how an observation bears on the facts); C-B5 (Version 0.11) (C-B5.34); C-P4 (Version 0.4) (C-P4.10, the order inside a batch); `spec/logical/binding.py::observation`, `spec/logical/binding.py::bind`.

**Question.** May a declared variable have several sensors, and if it may, how must their readings bear on its one fact?

**Evidence.**
- `tests/contract_examples/test_contract_fishery.py::test_f3_bind_refuses_two_sensors_claiming_one_variable` shows that binding refuses two sensors that claim one variable.
- `tests/contract_examples/test_contract_fishery.py::test_f3_two_gauges_read_one_stock_under_two_variables_and_their_readings_differ_in_procedure_and_time` shows that two gauges read one stock under two variables, their readings differing in source, procedure and time.

**Options.** Today binding refuses a second sensor for a variable. WP30's text keeps each reading's source instant beside the fact's value (C-B1.16), so that an older reading taking a newer one's place can be told, and chooses nothing among several readings (C-B5.34). (b) to (d) are constructed for this request from request 6's options and the research record's finding for 6.8.
- (a) A variable has exactly one sensor, and the contract says so; a game that fuses readings declares one variable per sensor and a derived fact that its observation update computes.
- (b) A variable may have several sensors, and its fact is the reading last in the batch's declared order (C-P4.10), each reading clearing at its own sequence index.
- (c) A variable may have several sensors, and the state of play holds each reading apart, with its source, procedure and source instant, so that a guard names the reading it reads.
- (d) A variable may have several sensors, and the observation update reads every reading of the variable that its batch holds and writes the one fact, the combining being the game's.

**What a ruling changes.**
- (a) C-B1.5's test form is rewritten to two variables over one record and C-B1's Version is raised; no `spec/` symbol changes; the binding pins stay pins of a stated rule; the glossary is unchanged; it bears on 8.3 as another hookup's declaration.
- (b) C-B1.5 and C-B5.34 say that the last reading in sequence order stands, and C-B1's and C-B5's Versions are raised; `bind` no longer refuses a second sensor; the first pin turns, and a new test sends two readings of one variable in one batch under two precedences; the glossary is unchanged; it bears on 8.3 as in (a).
- (c) C-B1.5 and C-P1.9 say that several readings are held apart, and C-P1's reading of a fact changes with it; `observation` and `bind` no longer refuse, and a fact gains its source in its key; both pins turn; the glossary's *sensor* entry may gain it; it bears on 8.3 as in (a).
- (d) C-B1.5 and C-P1.9 say that the observation update reads all of a variable's readings in its batch, and C-B5.34 that they clear together; `observation` and `bind` no longer refuse, and the update's input is a list of readings; both pins turn; the glossary is unchanged; it bears on 8.3 as in (a).

### 8.3 A bound on an oracle's call or a request's wait

**Items.** S10 F1

**Contract.** C-B2 (Version 0.3) (C-B2.5, C-B2.6), whose title *Oracle* names the measures' interface; C-B5 (Version 0.11) (C-B5.30, the pool); C-P4 (Version 0.4) (C-P4.8, a batch's grace; C-P4.11, per-actor order); `spec/logical/declarations.py::Hooks`.

**Question.** Must the base bound how long an oracle's call, or a request held for its actor's earlier one, may wait, and may a game or the custodian declare the bound?

**Evidence.**
- No test pins it: C-B2.6 says that a never-answering engine gives cannot be determined but states no bound and no field to declare one, C-B5.30 says that the base sets no bound on a wait in the pool, and `spec/logical/declarations.py::Hooks` carries only `latency`, immediate or later.

**Options.** Today neither wait has a bound. A batch's grace is a ledger slot rule already (C-P4.8) and is not asked. (b) to (d) are constructed for this request from request 6's options and the research record's finding for 6.11.
- (a) The base sets no bound, and the contract says that an oracle's latency and a held request's wait are physical, a deadline being the custodian's to enforce on the hookup.
- (b) A game declares each bound, an oracle call's with the oracle's binding and a held request's with per-actor order (C-P4.11), and an expiry reads as cannot be determined, a late answer being discarded.
- (c) The custodian provisions each bound when the rig is built, the declarations name none, and the base reads an expiry as cannot be determined.
- (d) As (b), and the game also declares what follows an expiry, such as asking another oracle or letting the held request go on without its earlier one.

**What a ruling changes.**
- (a) C-B2.6's text and test form say that the bound is the custodian's, C-B5.30 says the same of a held wait, and C-B2's and C-B5's Versions are raised; no `spec/` symbol changes; no pin exists to turn; the glossary is unchanged; it bears on 8.2 as another hookup's declaration, and on 8.4, since a call may wait for its batch.
- (b) C-B2.6 gains the declared deadline, C-P4.11 the declared wait, and C-B5.30 and C-B5's Refusals the expiry, each Version raised; `Hooks` gains the field and the oracle's call a wait it can abandon; no pin turns, and a test binds a stub that never answers and holds a request whose earlier one never comes; the glossary is unchanged; it bears on 8.2 and 8.4 as in (a).
- (c) C-B2.6 and C-B5.30 gain the provisioned bound and say that the declarations hold none, each Version raised; `Hooks` is unchanged and the call reads the provisioned deadline; no pin turns, and the same stub tests are written; the glossary is unchanged; it bears on 8.2 and 8.4 as in (a).
- (d) As (b), and C-B2.6 and C-P4.11 name the declared sequel; `Hooks` and the ledger slot's declaration gain it; no pin turns, and the stub tests run under each sequel; the glossary is unchanged; it bears on 8.2 and 8.4 as in (a).

### 8.4 What a tool of the adapter is, and what a waiting player sees

**Items.** S12 F1

**Contract.** C-B5 (Version 0.11) (C-B5.2, C-B5.3, C-B5.22, C-B5.25, C-B5.37); C-B4 (Version 0.1) (C-B4.4); C-P4 (Version 0.4) (the Interface, where what a player may see of its own waiting requests has no declaration); `spec/logical/listing.py::evaluate`, `spec/functional/base.py::MoveResult`.

**Question.** Is one entry of the adapter's tool list an action across cases or one action in one case, and under a declared batch rule must a move's call wait for its batch, or be replied to at once that its request waits?

**Evidence.**
- `tests/logical/test_logical_fa1_listing_rows.py::test_a_row_names_the_rule_check_as_unevaluated_exactly_when_its_write_values_come_from_parameters` shows that the listing's rows are keyed by action and case, each with its own verdict and its own list of unevaluated checks.
- `tests/logical/test_logical_fa1_listing_rows.py::test_the_rows_drawn_cover_refused_permissible_warned_and_estimated_rows` shows that a row carries a verdict, warnings and an estimate, and that some rows are estimated, which is a call to the oracle.

**Options.** Today no adapter is built and no clause says what an entry is; the listing's rows are one for each action and case, and with nothing declared a call's result comes back in the call (C-B5.37). A reply that a request waits would add a result to C-B5.25's typed results, your ruling 4.4 (Wed 30 Dec 2026, 14:30), and keep the actor and roles past the call, where C-B4.4 and C-B5.2 keep nothing between calls. All four options are constructed for this request, (a) to (c) from request 6's.
- (a) An entry is one action in one case, each fetch of the list costs one listing, and under a batch rule a move's call waits for its batch, its player seeing nothing of the waiting request.
- (b) An entry is an action with the case as an argument whose range is the listing's cases, each fetch costs one listing with every row's oracle calls, and a move's call waits for its batch as in (a).
- (c) An entry is an action the actor's roles hold, from the declarations alone, the rows with their verdicts being a separate call that alone calls the oracle, and a move's call waits for its batch as in (a).
- (d) An entry is as in (b), and under a batch rule a move's call is replied to at once that its request waits, its player reading its own waiting requests, and then the result, by later queries.

**What a ruling changes.**
- (a) C-B5.22 gains a sentence for what an entry is, a row, and one for the cost, C-B5.37 says that a call waits for its batch, and C-B5's Version is raised; no `spec/` symbol changes; the pins stay; the glossary is unchanged; it bears on 8.3, which may bound the wait.
- (b) As (a), with the entry an action and the case its argument; no `spec/` symbol changes; the pins stay; the glossary is unchanged; it bears on 8.3 as in (a).
- (c) C-B5.22 is rewritten so that the list is not the listing, C-B5.3's relation to it is stated, and C-B5.37 is as in (a); `spec/logical/listing.py` gains the role-only list; the pins stay and a new test compares the list with the grants; the glossary's *listing* entry may change; it bears on 8.3 as in (a).
- (d) C-B5.22 as in (b), C-B5.25 gains a result for a waiting request, C-B5.37 the reply and the queries, and C-B4.4 and C-B5.2 an exception for the actor kept as a waiting request's key, each Version raised; `MoveResult` gains the result; the pins stay, and a new test sends a call under a batch rule and reads its waiting request; the glossary's *result* entry gains the waiting result; it bears on 4.4 as ruled (14:30), and on 8.3 as in (a).

### 8.5 The word for a ledger entry's wrapper

**Items.** V1

**Contract.** The glossary's *envelope* entry (the acceptable range of play, also used by *unquantified*, *guarantee*, *harm bound*, *hazard* and *recovery*); C-P4 (Version 0.4), C-B3 (Version 0.6), C-B4 (Version 0.1), C-K5 (Version 0.2), C-K6 (Version 0.2) and C-B5 (Version 0.11), which use the word for a ledger event's wrapper; `spec/functional/base.py::Envelope`, `spec/logical/clock.py::TimedEnvelope`, `spec/logical/declarations.py::refuse_envelope`.

**Question.** Which word must name a ledger event's wrapper, given that the glossary's envelope is the acceptable range of play?

**Evidence.**
- No test pins it: the glossary gives the word one sense, the range of play, while C-B3's item (b) and `spec/functional/base.py::Envelope` use it for the fields every ledger event carries; neither sense is tested as a word.

**Options.** Today both senses are in use. WP30's text adds no second wrapper: a batch is a number and a place on each item (C-B5.33), not an entry, so one word is asked. (b) and (c) are constructed for this request, as in request 6, and neither names the new word, which is yours to give; no glossary text is drafted ahead of it.
- (a) Both senses stay, and the glossary's entry says that the contracts and the specification also use the word for a ledger event's wrapper.
- (b) The ledger event's wrapper keeps *envelope*, and the range of play takes another word in the glossary and everywhere it is used.
- (c) The glossary keeps *envelope* for the range of play, and the ledger event's wrapper takes another word in the contracts and the specification.

**What a ruling changes.**
- (a) The glossary's *envelope* entry gains a second sense; the contracts and `spec/` are unchanged; no test turns; it bears on 6.14 as ruled (08:28), the same kind of question about another word, and on 8.1, whose options make no batch an entry.
- (b) The glossary's entries *envelope*, *unquantified*, *guarantee*, *harm bound*, *hazard* and *recovery*, their crosswalk and the sentences that use the range of play change; the contracts and `spec/` are unchanged; no test turns except the glossary's own checks; it bears on 6.14 and 8.1 as in (a).
- (c) The wrapper's word changes in C-P4, C-B3, C-B4, C-K5, C-K6 and C-B5, each Version raised, and in `Envelope`, `TimedEnvelope`, `refuse_envelope` and the tests that name them; the glossary's section 9 records the retired use; it bears on 6.14 and 8.1 as in (a).

### 8.6 The fourth improvement-rule form under the batch's state

**Items.** P1 of `notes/mission-3/design/potentials-check.md`, as ruled in 7.1, read under C-P4.13; it has no Findings row (WP31-decisions, 10:07, point 2).

**Contract.** C-P3 (Version 0.2) (C-P3.5: three forms here; the fourth is WP31's text, before you now); C-K4 (Version 0.3) (C-K4.3), whose title is *Process–metric coupling*, a join of two parts; C-P4 (Version 0.4) (C-P4.13); C-B5 (Version 0.11) (C-B5.10, C-B5.14, C-B5.35); `spec/logical/declarations.py::FORMS`, `spec/logical/oracles.py::rule_holds`, `spec/functional/base.py::decide`.

**Question.** When a batch's requests are all checked against the state its signals left, must a fourth-form rule's bound hold only for each move against that state, or also along the batch's moves as they are applied?

**Evidence.**
- `tests/contract_examples/test_contract_route_choice.py::test_q6_a_move_that_leaves_the_movers_cost_unchanged_is_admitted_in_both_variants` shows that today a move whose change is zero is admitted, which the fourth form refuses.
- `tests/contract_examples/test_contract_potentials.py::test_rule_ii_admits_a_move_exactly_when_its_change_is_at_most_minus_the_coefficient_times_the_scale` (marked as an expected failure) shows that the fourth form cannot be written today.
- No test pins the batch's state: C-P4.13 and C-B5.35 are WP30's text, and `spec/functional/base.py::decide` resolves each request against the state the previous one left, the null.

**Options.** Under the null each move is judged against the state the previous index left, so the bound holds along the run. Under the batch's state each move is judged against the batch's one state; where several of its moves change the metrics a potential reads, a move's change as applied can differ from its change as judged, and C-B5.14's stale test asks only that the case's position and the observations its checks read still hold. All three options are constructed for this request.
- (a) The bound holds for each move against the batch's state, as C-B5.35 reads, and the contract says so; a game that needs it along the run declares the null.
- (b) A ledger slot declaring the batch's state is refused at assembly, naming the ledger slot, in a game that declares a fourth-form rule.
- (c) Under the batch's state, a move under a fourth-form rule is judged again at actuation against the state the batch's earlier moves left, and one whose change no longer meets the bound is stale and actuates nothing.

**What a ruling changes.**
- (a) C-P4.13's open sentence and C-B5.35 state the reading per move, and C-P4's and C-B5's Versions are raised; no `spec/` symbol changes beyond 7.1's; no pin turns, and a new test runs two moves of one batch under the batch's state and finds each judged against it; the glossary is unchanged; it bears on 7.1 as ruled (09:51), whose bound then holds per move.
- (b) C-P4.13 gains the refusal and C-P4's Version is raised; the declaration's assembly checks gain it; no pin turns, and a new test declares both and finds the refusal; the glossary is unchanged; it bears on 7.1 as ruled (09:51): none.
- (c) C-B5.14 and C-B5.35 extend the stale test to a fourth-form rule's bound, and C-B5's Version is raised; the stale test calls `rule_holds` again at actuation; no pin turns, and the new test of (a) finds the second move stale where the first moved the potential; the glossary is unchanged; it bears on 7.1 as ruled (09:51).

## Points shown with WP30's text, asking nothing

These go to you with WP30's text for your explicit sight. None asks a question: each is a reading of the design (`notes/mission-3/design/sequencing.md`, section 9, items 1 to 8) or a call of the ACE's, with the clause that holds it.

- Item 1: identification and intake's form run at entry, and a request refused there takes no sequence index (C-B5.7, C-B5.29).
- Item 2: with nothing declared, the engine runs as today's resolution does (C-P4.7).
- Item 3: a late item is refused as a conformance finding, so no refusal type is coined (C-P4.9).
- Item 4: the ordering's fields name no actor and no role (C-P4.10, C-B5.32).
- Item 5: 6.9: a spent identity's span is a ledger slot rule with today as its null, request 6's (b) and (c) becoming declarable, and C-B5.16's bound leaves out the spent identities and the pool (C-P4.12, C-B5.16, C-B5.36).
- Item 6: 6.10: an actuation carries its player, what was asked and when, as the glossary's *actuation* says, request 6's (b) (C-B1's write, C-B1.15).
- Item 7: whether a batch's requests read the previous index's state or the batch's is a ledger slot rule, serial by default (C-P4.13, C-B5.35; the ACE, WP30-decisions, 09:41, point 1).
- Item 8: spent identities and counters are kept by actor across calls, as keys, which C-B4.4 and C-B5.2 are read as not covering (C-B5.36).
- The counter: the caller gives it with its request (C-P4's Interface, C-P4.11; the ACE, WP30-decisions, 11:33).
- The identity span's measure is left unstated (C-P4.12; the ACE, WP30-decisions, 11:33).
- The ordering fields: a closed list, the machinery's interface, with the reason each field is kept or left out (C-P4's Interface; the ACE, WP30-decisions, 09:41, point 2).
- *Unreachable*, under 6.14: the system of record's reading or receipt cannot be determined, where C-B5 said *answer* (C-B5's Interface, the state machines; the ACE, WP31-decisions, 11:33).
- *Pool*, *batch*, *sequence index* and *counter*: glossary candidates, reported and not adopted (the ACE, WP30-decisions, 09:41).
