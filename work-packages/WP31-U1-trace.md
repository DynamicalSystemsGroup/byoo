# WP31-U1: trace of the contract and glossary text to his rulings

Request 6's rulings 6.1 (c), 6.7 (b) and 6.14, and item 2 reopened, as contract and glossary text for his review (Thu 31 Dec 2026, 08:56). The rulings are the rows of `work-packages/WP28-decisions.md` of 31 Dec 2026, cited by time; his words are in `notes/inputs/sequencing-engine.md` and are not repeated here. Request 6 is cited as sent at `4ad2f97e7`. Marked **for his explicit sight**: the ACE's readings (defaults 1, 2, 4 and 8 of `work-packages/WP31-scope-of-work.md`) and the points where the writer read the ruling.

## Versions

| Contract | File | Before | After |
|---|---|---|---|
| C-P1 | `parts.md` | 0.5 | 0.6 |
| C-P2 | `parts.md` | 0.5 | 0.6 |
| C-K2 | `couplings.md` | 0.4 | 0.5 |
| C-K7 | `couplings.md` | (new) | 0.1 |
| C-B2 | `bindings.md` | 0.2 | 0.3 |
| C-B5 | `adapter.md` | 0.8 | 0.9 |

The contracts README's id table gains C-K7 and its count reads eighteen; the design record's Contracts table (`notes/mission-3/design/README.md`) follows the new invariant ids and Versions, so that its check stays true.

## The rulings

| Ruling | Clauses and entries | Note |
|---|---|---|
| 6.1 (c), 07:57, confirmed 08:09 (the state check refuses a move whose posterior holds a value of the wrong shape, naming the fact and the shape found) | C-K2.3; C-B5.9; C-K2's Refusals | Named as not admissible, never showing the value (LR-6) |
| 6.1 (c) (an observation of such a value reads as cannot be determined with that reason) | C-K2.3; C-B5.9 | The condition or guard that reads the fact reads cannot be determined; the observation itself is applied as given |
| 6.1 (c) (the world model leaves the check to the state check) | C-P1.13; C-P1's Interface and Refusals | |
| 6.7 (b), 08:17 (a contract for the coupling slot, its interface and core) | C-K7, a new contract in `couplings.md` with the five fields | No text form and no comparison of revisions: those are 6.7 (c), not ruled |
| 6.7 (b): facts in, each by a declared name | C-K7.1 | |
| 6.7 (b): one answer out, true, false or cannot be determined | C-K7.2 | |
| 6.7 (b): an unknown fact never false | C-K7.3 | |
| 6.7 (b): a declared schema for each fact and the answer | C-K7.4 | |
| 6.7 (b): a typed refusal | C-K7.5 | |
| 6.7 (b): one coupling's failure does not stop the others | C-K7.6 | |
| 6.7 (b): no reach to an actuator | C-K7.7 | Read as C-B2.8 holds for an oracle |
| 6.7 (b), where the slot bears on C-P2.5 | C-P2.5 | A guard reads the answer of a coupling that answers its condition |
| 6.7 (b), where the slot bears on C-B2.5 | C-B2.5 | A coupling's failures are told apart in its reason, not as C-B2.5's three types |
| 6.14, 08:28 (*signal*, new) | The glossary's *signal* (section 4, after *receipt*) | A player's request is not a signal: it is the controlled input |
| 6.14 (*verdict*, new) | The glossary's *verdict* (section 3, after *role*) | Gives the identification's three values as well as the checks' |
| 6.14 (*answer* kept for an oracle's reply) | Section 9's *answer* row, unchanged | The row already says *answer* is kept for an oracle's reply; the new entries do not require a change, so it is not changed |
| 6.14 (the two edits of C-B5) | C-B5.14 (the adapter's reply); C-B5.25 (a guard's verdict and the adapter's reply); C-B5's Version | Wording only |
| 6.14 (the vocabulary check flags the retired use) | `scripts/vocabulary-prose-terms.txt` (three terms); `scripts/vocabulary-prose-allow.txt` | The hits are held by transitional rows, removed by the spec unit: `spec/functional/base.py`, `spec/logical/declarations.py` and `tests/logical/test_logical_undetermined_guard.py` (the last outside the four files of 6.14 (b), and to be named in the spec unit's brief) |
| Item 2, 08:32 (a game may have one or more potentials, configured by its designer, and need have none) | The glossary's introduction; *metric*; *potential* (one function becomes one or more); *unquantified*; the crosswalk's *metric*, *potential* and *unquantified* definitions and the three field notes that said "the potential" (Lyapunov function, potential game, potential energy), with `crosswalk.md` rebuilt | No admissibility rule is written into the glossary: the check of such a rule is D-2's |

## The ACE's readings and the defaults that write text

| Default | Where written | Mark |
|---|---|---|
| 1: the state check reads the shape C-P1 already declares for each kind of fact | C-P1.13 ("the shape this part declares") | **for his explicit sight**. That the specification carries the shape optionally, so existing examples run unchanged, is the spec unit's and is not written here |
| 2: a forbidden combination is a guard on the posterior | C-P1.13 | **for his explicit sight** |
| 3: the slot's contract in `couplings.md`, with the next free id | C-K7 | |
| 4: the six joins are not instances of the slot | C-K7.8; C-K7's Interface | **for his explicit sight**. The text shows none to be one: each is a declaration between two parts that assembly checks and that answers no question |
| 6: *signal* in section 4, *verdict* in section 3 | The glossary | |
| 8: the verb's other contract uses stay | The table below | **for his explicit sight** |
| The ACE's note at approval: a coupling's three-valued return keeps *answer* | C-K7 (its answer); C-P2.5 | A coupling is an oracle in a slot (the glossary's *oracle* and *coupling*), and *answer* is kept for an oracle's reply |

## The writer's readings

| Point | Where | Reason |
|---|---|---|
| The wrong shape is the one a move's update gives | C-K2.3, C-B5.9, C-P1.13 | A wrong-shape value that an observation put in the prior is also in every later posterior; read literally, it would refuse every later move. So the move is refused for a value its update gives, and an observed one reads as cannot be determined, which is the ruling's second half. **for his explicit sight** |
| A coupling answers a named condition of the rules | C-K7's Interface, C-K7.1; C-P2.5 | So the rules name no coupling (`README.md` section 6: a part refers to no coupling), and a coupling reads what that condition may read (C-K2.3), so nothing about the actor (C-P2.6). The glossary's example of a permission that holds only while a metric is in its range is not expressible this way, since a grant holds no condition (C-K1.3, C-K1.4): flagged, not changed. **for his explicit sight** |
| Cannot be determined may carry a reason | C-K7.2 | As a guard's may (C-P2.5); S7 left the question open, and the glossary's three values say nothing against it |
| A coupling's failure reads as cannot be determined with the reason malformed or failed | C-K7.5; C-B2.5 | A carve-out from C-B2.5's three types, which hold for every oracle: a coupling, an oracle in a slot, carries malformed or failed in the reason of its cannot be determined, as C-K2.3 already reads a condition. **for his explicit sight** |
| Strong or weak composition of an unknown fact | Not written | Behind the contract: the base composes nothing (C-K7's Interface), and the choice was not ruled |
| *signal* and gds-core | The glossary's *signal*; the section below | Defined in byoo's own words, as the 08:28 row does, by where it comes from (the core's subsystems, not a player), and mapped to no single gds-core term in the glossary or the crosswalk. The crosswalk gains no row for it (it changes for item 2 only). The scope of the term is unchanged |
| The 08:28 record's gds-core analogy | The section below | The 08:28 row set a player's request, the controlled input, against the signals after gds-core's split of controlled inputs from exogenous signals. That overstated the match: in gds-core every outside input is an exogenous signal z, and z divides into controlled inputs and disturbances (B13, B14). The text cites no gds-core correspondence, and the analogy changes nothing in the term's scope |

## *signal* against gds-core's blocks (the rationale only; the scope is as approved at 08:28)

Read on 31 Dec 2026 from gds-core's public documentation: B13 the glossary (<https://github.com/BlockScience/gds-core/blob/main/docs/framework/guide/glossary.md>), B14 the disturbance formalization (<https://github.com/BlockScience/gds-core/blob/main/docs/framework/design/disturbance-formalization.md>) and B15 the blocks guide (<https://github.com/BlockScience/gds-core/blob/main/docs/framework/guide/blocks.md>), numbered as in WP30's research file (`notes/mission-3/research/sequencing/sources-blockscience.md`). In gds-core an outside input enters only at a boundary action, as an exogenous signal z (B13, B15). B14 splits z into controlled inputs, which feed the policy, the policy map g (B14; B13 calls g the input map), and disturbances, a boundary action tagged as such, which bypass the policy and enter the mechanism, the update f, directly; a routing check refuses a disturbance wired to a policy (B14). Mechanisms are the only blocks that write state (B13, B15), so a disturbance reaches decisions only through the next state.

| byoo's word | Enters, in gds-core's blocks | Kind there | Why, in byoo's contracts |
|---|---|---|---|
| A player's request (not a signal) | A boundary action feeding the policy | Controlled input (B14 lists a user's command) | The move is what the checks decide on (C-B5.7) |
| A sensor's reading | A boundary action wired to the mechanism | Disturbance | An observation enters the state of play only through the world model's observation update (C-P1.9, C-B1.12), and a check reads it as the prior state of a later resolution (C-B5.9). B14 also counts a sensor's reading fed straight to a controller as a controlled input; byoo's routing through the state is the disturbance pattern. B14's guidance would also make it a controlled input, since a guard takes it as part of its decision; it falls with the disturbances on the routing criterion alone |
| An actuator's receipt | A boundary action wired to the mechanism | Disturbance | It settles the queued move in the working state before the next move on the case is checked (C-B5.27), so decisions see it only through that state |
| An oracle's answer | A Policy block inside g for the computation over the core's question (a boundary action takes no input, B15); what it brings from outside enters as a boundary action feeding the policy | Controlled input | The estimate's answer feeds the state check's decision in the same resolution (C-K4.7, C-B5.10), and a coupling's answer feeds a guard (C-K7, C-P2.5) |
| The authority's identification | A boundary action feeding the policy | Controlled input | Its verdict decides identification and feeds the role check of the same call (C-B5.2, C-B5.8) |

So byoo's *signal* falls partly with gds-core's disturbances (readings, receipts) and partly with its controlled inputs (answers, identifications), and a player's request is a controlled input too. The line byoo draws is by source, not by routing: everything from the core's subsystems is a signal, and a player's request is the controlled input the game resolves. Nothing here changes the entry.

## Other files

`tests/scripts/test_design_record.py` changed because the Version raises require it (the PM's call): request 6 is read at batch 6's sent commit, as requests 1 to 5 are, with the two checks of a sent request that apply to it.

## The verb's other uses in the contracts (default 8: unchanged unless he asks)

| Clause | The use | The word by the mapping |
|---|---|---|
| C-P2.5 | a guard answers true, false or cannot be determined | *verdict* |
| C-B1.10 | an unreachable system of record answers cannot be determined (read, observation and write in the test form) | *reading* for a read or an observation, *receipt* for a write |
| C-B1.14 | the adapter answers cannot be determined where it cannot say | *receipt* |
| C-B3.13 | a pipeline that cannot be reached answers cannot be determined | *receipt* (the nearest: the mapping names no word for the ledger's pipeline) |
| C-B5.2 | a stub authority that answers not verified, then unreachable (test form) | *verdict* (the identification's) |
| C-B5.16 | a position after a restart is answered as cannot be determined (also the open point 6 row of `adapter.md`) | *verdict* (the state check's) |
| C-B5.24, test form | the handler's answer stands | *verdict* |
| C-B1, Interface | any call may answer unreachable | *reading* or *receipt*, by the call |
| C-B5, Interface | a write sent that none has answered; the system of record's answer cannot be determined | *receipt* |
| C-K2.3 (found beyond the scope's list) | a condition's answer malformed or failed | *verdict* |

The oracle's uses (C-B2.5, C-B2.6, C-B2.8) and the coupling's (C-K7) keep *answer*.

## Checks of the text

`tests/scripts/test_glossary_rulings.py` gains exactly *signal* and *verdict* in its snapshot, with their sections, gap words and phrases. `tests/test_check_vocabulary.py` plants "a guard's answer", "an adapter's answer" and "an answer of an adapter" and finds each flagged, and an oracle's answer not. Both were red before the text and the term list, and green after.
