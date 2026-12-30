# WP27-U1: trace of the contract text to his rulings

Batches 4 and 5 (requests 4 and 5) as contract and glossary text for his review. Contracts are in `notes/mission-2/architecture/contracts/`; each Version rose by one minor over its value at the branch point and has a revision line under it. Rulings are cited by time (`MISSION-3-decisions.md`, 30 Dec 2026). Marked **for his explicit sight**: defaults 4, 5, 6 and 8, and each point that goes beyond the options he chose.

WP29-U1 also raises C-B5 (to 0.5) in the same sitting; whichever of the two merges second takes the next minor and rewrites its revision line to match, with no other change.

## Versions

| Contract | File | Before | After |
|---|---|---|---|
| C-B1 | `bindings.md` | 0.3 | 0.4 |
| C-B2 | `bindings.md` | 0.1 | 0.2 |
| C-B3 | `bindings.md` | 0.4 | 0.5 |
| C-B5 | `adapter.md` | 0.4 | 0.5 |
| C-P4 | `parts.md` | 0.2 | 0.3 |
| C-P1 | `parts.md` | 0.3 | 0.4 |
| C-P2 | `parts.md` | 0.4 | 0.5 |
| C-K2 | `couplings.md` | 0.3 | 0.4 |
| C-K3 | `couplings.md` | 0.2 | 0.3 |
| C-K5 | `couplings.md` | 0.1 | 0.2 |
| C-K6 | `couplings.md` | 0.1 | 0.2 |

## The rulings

| Ruling | Clauses changed or added | Note |
|---|---|---|
| 4.1, 14:17 (a reading carries the sensor's declared procedure and the time the sensor took it) | C-B1 read call; C-B1.5; C-B1.13 added | Beyond the options: a sensor with no procedure is refused at assembly (default 8) **for his explicit sight** |
| 4.2, 14:30 (the custodian owns the hookups and may enforce stronger rules) | C-B1.5 (a source is a label, no proof checked); C-B1.9; C-B1 interface | Beyond the options: the contract says the base requires and checks no proof and that a stronger rule is the custodian's **for his explicit sight** |
| 4.3, 14:30 (a move may carry an identity; it resolves once) | C-B1 conditional write; C-B1.2; C-B5.26 added | Beyond the options: the identity is optional, given by the caller where the move must not happen twice, scoped to the case; a refused decision spends none (default 7) **for his explicit sight** |
| 4.4, 14:30 (two state machines: decision; move) | C-B5 action text and the transition table; C-B5.11, C-B5.14, C-B5.15, C-B5.18; C-B5.25 added; C-B1.2, C-B1.7; README section 5, *Stale* row; glossary *result*, *move* | Beyond the options: the queued kind and the queue of admitted moves; *no write*, *actuated* and *cannot be determined* leave the move's kinds; stale is a final state reached only from queued and no refusal (defaults 4, 5) **for his explicit sight** |
| 4.5, 14:30 (no receipt: unknown status; a late receipt updates) | C-B5.16; C-B5.27 added; C-B1 receipt; C-B1.14 added; glossary *receipt*, *actuation*, *resolution* | Beyond the options: the status is named unknown and nothing names it otherwise; the base sets no timeout (default 6) **for his explicit sight** |
| 4.6, 14:35 (routing; the custodian provisions the rest) | C-B2.8 added; C-B2.5, C-B2.7 refer to it | Within option (a). The clause reads *oracle* in the glossary's sense and the title is unchanged (default 11) |
| 5.1, 14:35 (hash chain; anchor optional) | C-B3 envelope (predecessor's hash); C-B3.8, C-B3.9; C-P4.4 | Beyond the options: an optional anchor the check accepts and the base never requires or stores (default 10) **for his explicit sight** |
| 5.2, 14:35 (one line per call; the persistence dropped) | C-B3.5, C-B3.13 (the pipeline's append); C-B3.16, C-B3.17 added; C-B3.6, .7, .10 to .12, .15 and C-P4.3 moved, listed not deleted; C-P4.1, C-P4 interface | Beyond the options: the moved store clauses and the line's content (defaults 9, 11) **for his explicit sight** |

## The ACE's readings (defaults 4 to 11)

| Default | Where written | Mark |
|---|---|---|
| 4: a receipt maps to the move's state: done is applied; a mismatch is found stale; declined as deferred or staged is queued; declined as compensated is found stale; unreachable or no receipt is queued with the status unknown; a move with nothing to write is applied; *cannot be determined* stays an adapter's and a guard's answer | The table in C-B5's Interface; C-B5.14, C-B5.15, C-B5.16, C-B5.25 | **for his explicit sight** |
| 5: stale is reached only from queued (a failed stale test or a compensated decline is queued and found stale in the same resolution); the *Stale* row of `README.md` section 5 says a move's final state, no refusal | C-B5.14, C-B5.25; `README.md` section 5 | **for his explicit sight** |
| 6: queued moves are held per case in the working state; no base timeout; a late receipt is an input of a resolution; the working state grows only with unsettled moves | C-B5.16, C-B5.27 | **for his explicit sight** |
| 7: a move's identity is scoped to the case and named only in *move*; a refused decision spends none | C-B5.26; glossary *move* | |
| 8: a sensor declares its procedure, a name; one with none is refused at assembly as a conformance finding | C-B1.13; C-B1 refusals | **for his explicit sight** |
| 9: the call's line is a function of the call and its result, with the time, the operation, the case, the result's kinds and the entry's hash where there is one, and no value and no credential; the bound's value and the byte form are not here | C-B3.16 | |
| 10: the chain runs per case in resolution order; the pipeline supplies each predecessor's hash, so the base keeps no head; the anchor is a hash passed to the check | C-B3.8, C-B3.9 | |
| 11: C-B3.6, .7, .10 to .12, .15 and C-P4.3 move to the custodian and stay listed; C-B3.5 and .13 are reworded to the pipeline's append; C-B2's new clause reads *oracle* in the glossary's sense | C-B3; C-P4; C-B2.8 | |

## Points beyond the request, found in the text

| Point | Where | Mark |
|---|---|---|
| A write's receipt reads *done*, where C-B1 read *actuated*, so that *actuated* is no move's kind and no receipt's | C-B1 interface, C-B1.2 | **for his explicit sight** |
| Where an action writes several systems of record, the move is applied when every write is done, stale when any is found stale, queued otherwise; no atomicity is added | C-B5.15 | **for his explicit sight** |
| The identity is the caller's, given where its intent is that the move cannot happen twice; the base derives none (request option (b) allowed either) | C-B5.26 | **for his explicit sight** |
| A receipt reaches a resolution from the rig's actuator side, so the five operations stay five | C-B5.27 | |
| An admitted decision spends an identity at admission, before the move is applied | C-B5.26 | **for his explicit sight** |
| C-B3 item (c): the chain starts at a case's first event, where dev said a partition's (default 10) | C-B3 interface | |
| C-B3 is retitled *Ledger, with the event schema*, with its row in `README.md` section 1; the base holds no store | `bindings.md`, `README.md` | **for his explicit sight** |

## Settled in the text

- C-B5.9 and C-B5.3 are untouched (WP26's and WP29's). The status of an actuation is read by a guard as the position is (C-B5.16).
- The glossary: lines only in *result*, *move*, *actuation*, *receipt*, *reading* and *resolution*; no entry added or removed; *identity* stays a player's. The crosswalk's five repeated definitions follow, and one scope note (*unsafe control action*) that said the stale test refuses.
- Level of detail: the contracts name no function, type or library.

## Consistency edits the rulings force

Each follows from 4.4 (decision and move are two machines; *actuated* is no result of a decision) or 5.2 (no store), and adds no ruling of its own.

| Edit | Where | Mark |
|---|---|---|
| *Admitted* for the decision where the text said *actuated* | C-B5.7, C-B5.13, C-B5.17 and its test form, C-B5.18 | consistency edit the ruling forces |
| A move with a write is queued when admitted and may be settled in the resolution that admitted it; the reply carries the state it ends in | C-B5 table lead-in | consistency edit the ruling forces |
| Glossary *reading*: the source works with the custodian's choice of which sensors are bound | `glossary.md` | consistency edit the ruling forces (4.2) |
| C-B3.14's test form speaks of a pipeline stub, not a store | C-B3.14 | consistency edit the ruling forces (5.2) |
| Stale is no refusal: C-K2, C-K3, C-P1 and C-P2 Refusals say a stale move arises at actuation; each rises one minor (C-K2 0.3 to 0.4, C-K3 0.2 to 0.3, C-P1 0.3 to 0.4, C-P2 0.4 to 0.5) | `couplings.md`, `parts.md` | consistency edit the ruling forces (4.4) |
| The append gap names the ledger's pipeline | `README.md` section 5 *Extension*; `adapter.md` gaps | consistency edit the ruling forces (5.2) |
| C-K5 no longer cites C-P4.3; C-K5 0.1 to 0.2 | `couplings.md` | consistency edit the ruling forces (5.2) |
| *Admitted* for the decision in C-P2.1, .5, .7, C-K2.5, C-K5.6 and `README.md` section 5's *Warning* row; the provenance kind *actuated* (C-B3.2, C-K6.6, C-K6) stays | `parts.md`, `couplings.md`, `README.md` | consistency edit the ruling forces (4.4) |
| *Log store* becomes *ledger* in the C-B3 header line and C-B5's *Not here* row | `bindings.md`, `adapter.md` | consistency edit the ruling forces (5.2) |
| *Admitted* for the decision in C-B5.9's test form, a clause of the text approved at 14:37 (WP26); C-B5 rises no further | `adapter.md` | consistency edit the ruling forces (4.4); **for his explicit sight**, since it touches approved text |
| The append gap and C-K5's Refusals name the ledger's pipeline, not a store; C-P2's and C-K2's revision lines name the clauses changed to *admitted* | `adapter.md` gaps, `couplings.md`, `parts.md` | consistency edit the ruling forces (5.2, 4.4) |
| C-K5's and C-K6's *Rests on* say the stores are C-P4.1's, not C-B3's; C-K6's Refusals name the pipeline's append failure; C-K6 0.1 to 0.2; shared clause K-S3's swap test replaces the ledger's pipeline, not a log store | `couplings.md` | consistency edit the ruling forces (5.2) |
