# The capability matrix (WP35, D-3)

- **Unit:** S, the summary, as a documents-only draft (`work-packages/briefs/wp35-s-brief.txt`; `WP35-decisions.md`, Fri 01 Jan 2027, 05:54). Drafted on Fri 01 Jan 2027 from 05:59 (`TZ=America/New_York date`).
- **What it joins:** the nine merged fragments, [C1], [C2], [C3a], [C3b], [C4a], [C4b], [C5], [C6] and [M7d]. C7, C7b and C8 have places below, filled when they merge.
- **The runs** stay pasted whole in the fragments, each with its exit status. Each row links the fragment's run section, so D-3's "each run's output pasted whole" is met by the fragments (the default of 05:54). No run was made for this page.

Each row is one clause the runs exercise, or one aspect of a clause where the fragments split it. A status is one of: **passes**; **differs**, with the finding (F-1 to F-15) or the known `spec/` gap and its phase 4 input; **cannot run**, with the reason; **stand-in**, where the engine runs it on a mitigation's own application and the side-by-side with `spec/` cannot run. Where two fragments record a clause differently, the row shows both and names the evidence that decides it. The columns each fragment compares are in its head.

## The totals

Counted over the 90 rows of the table below, which name 77 distinct clauses:

| Status | Rows |
|---|---|
| passes (13 with a limit the row states: in part, one side only, or a column not compared) | 60 |
| differs | 11 |
| cannot run | 15 |
| stand-in | 4 |
| **Total** | **90** |

The 11 rows that differ: F-4 in four (C-B3.8 with F-6, C-B5.29, C-B5.33, C-P1.9), F-7 in two (C-B2.6, C-B5.31 with C-P4.8; both pass on the clock item's stand-in), F-13, F-14 and F-15 in one each, G-C2 in one (C-B4.4), and the known `spec/` gap in one (C-B5.3, M7d's listing gap). Of the 15 that cannot run, 6 are refused at assembly; 1 is a property of a coupling's signature and wiring that no outcome shows (C-K7.7); 5 rest on what `spec/` does not build (a fusion, a start action, an answer as a signal, a spent identity scoped by actor, several rules on one action); and 3 on what the harness has no step for (a signal, in two rows, and a chain check read by a call).

The 11 rows that differ, by clause and finding:

- C-B2.6 (the replay): F-7; passes on the clock item's stand-in
- C-B3.8 (a request refused at entry): F-4 and F-6
- C-B4.4: G-C2
- C-B5.3: the known `spec/` gap (M7d's listing gap)
- C-B5.6: F-15
- C-B5.7 (the log step at a receipt): F-14
- C-B5.16 (a restart through the worker): F-13
- C-B5.29: F-4
- C-B5.31, C-P4.8 (V1): F-7; passes on the clock item's stand-in
- C-B5.33 (after refusals at entry): F-4
- C-P1.9 (the move's time): F-4

## The rows

| Clause | What the calls show | Reached by | Status |
|---|---|---|---|
| C-B1.12 | a gauge's reading enters only through the observation update, with its time | [C1] `fishery.fixed` 2, 4 to 9; [C3a] `stock_gauging.readings` 3, 7, 11, `stock_gauging.unrecorded` | **passes** |
| C-B1.16 | a reading reported unasked is a signal that clears at its own index | [C3a] none | **cannot run**: the harness has no signal step; M4's proof runs signals (`../../../mitigations/readings.md`, section 5) |
| C-B2.1 | the measure's value on each assessment | [C2] `review_desk.desk` 5, 13 | **passes** |
| C-B2.4 | a measure that gives none, or a negative one, is malformed measure output | [C2] `review_desk.desk` 1; [C4a] `potentials.estimates` 6 | **passes** |
| C-B2.5 | malformed output, a code failure and cannot be determined told apart on one oracle | [C4a] `potentials.estimates` 6 to 8 | **passes** |
| C-B2.6 (in the resolution) | a measure that times out is cannot be determined; a job answered within its bound, or reaching it, in `spec/`'s form | [C4a] `potentials.estimates` 8; [C5] `harbour.jobs` 3 to 6, `harbour.counted` 8, `harbour.bound` 5 | **passes** on the first run, in both of C5's forms; C4a plays no bound on a call's wait |
| C-B2.6 (the replay) | as it stands the replay asks the oracle again, 3 times in `jobs`, and the results differ while the app hash does not; on the clock item it asks 0 times | [C5] `harbour.jobs`, `harbour.counted`, their replays | **differs**: F-7 as it stands; passes on the clock item's stand-in (M5's option (c)) |
| C-B3.5 | an event's id and hash come from its content; every entry's hash on the node is the base's | [C3b] `tender.bids` 2 to 12, `tender.tie` 2, 3, 5 | **passes** |
| C-B3.8 (a case's chain) | each sequenced entry names its case's previous entry's hash | [C3b] `tender.bids` 2 to 12; [C2] none compared | **passes**: C3b reaches it; C2 recorded cannot run, since its columns compare no log entry |
| C-B3.8 (a request refused at entry) | the base resolves it at an index and links it in the chain of no case; the node writes no entry | [C3b] `tender.bids` 13, 14 | **differs**: F-4 and F-6 |
| C-B3.9 | a check over one chain's entries in order | [C3b] none | **cannot run**: no call reads a chain check |
| C-B3.17 | a fresh application given the stored blocks rebuilds the entries, each with the same hash | [C6] `replay gating.index`, `replay gating.worker` | **passes** |
| C-B4.1 | the authority's three replies | [C6] `gating.index` 1, 7, 8; [C2] every call; [C3b] `tender.bids` 6 | **passes**: C6 reaches all three, C2 two of them; C3b identifies at the index, the placement M7a's page mitigates (G-R2, `../../../mitigations/credentials.md`) |
| C-B4.2 | credential not verified and authority unreachable typed apart | [C6] `gating.index` 7, 8; `gating.entry` 2, 3 | **passes** |
| C-B4.3 | one subject under two issuers is two actors | [C6] `gating.index` 2 to 4 | **passes** |
| C-B4.4 | on WP33's path each credential sent is kept in three of the node's stores; through M7a's entry none is | [C3b] every `tender` call; [C6] `gating.index` (carried), `gating.entry` | **differs**: G-C2, G-R2's instance on the harness (`credentials.md`, section 7), not a numbered finding |
| C-B4.5 | an actor mapped to two roles is allowed where one of them is granted | [C6] `gating.index` 10 | **passes** |
| C-B4.6 | a claim that maps to no role is refused not permissible to the role | [C6] `gating.index` 6 | **passes** |
| C-B4.7 | a claim the mapping does not name adds no role | [C6] `gating.index` 10 | **passes** |
| C-B5.2 | identification refuses with its own type, and no later check is reported | [C2] `dock_gate.calls` 1, `review_desk.desk` 21; [C5] `harbour.cases` 9; [C6] `gating.index` 7, 8 | **passes**; C5's at the index, as `spec/` resolves it |
| C-B5.3 | the listing for an actor's roles, calling no oracle but a coupled guard's coupling | [M7d] every listing; [C2] none | **differs**: the known `spec/` gap, 5 of 37 rows (`spec/` calls the measure's oracle; phase 4 input, M7d's listing gap). The node conforms, and M7d records passes. C2 recorded cannot run (no ABCI `Query`); M7d, built later on C2's option (a), reaches it |
| C-B5.4 | a row gives what the act then gives on the same state | [M7d] `dock_gate`, `review_desk` | **passes** |
| C-B5.6 | CheckTx's refusal names the kind only, not the check or the declared names | [C6] `gating.entry` 4, 5 | **differs**: F-15 |
| C-B5.7 (the case held) | a request for a case not held passes entry and is refused at its index, which it keeps | [C2] `review_desk.desk` 20; [C3a] `route_choice.rules` 6; [C6] `gating.index` 9, `gating.entry` 6 | **passes** |
| C-B5.7 (the log step at a receipt) | a write that settles at its receipt writes no ledger entry | [C6] `gating.worker` | **differs**: F-14 |
| C-B5.8 | the role check and the state check each refuse with their own type | [C2] `review_desk.desk` 4 to 18; [C6] `gating.index` 5, 12 | **passes** |
| C-B5.9 | MUST and MUST NOT guards, and a write beyond the stage's scope, refuse as not admissible; a SHOULD warns; a guard that cannot be determined refuses a MUST with its reason | [C2] as named there; [C3b] `tender.bids` 3, 9; [C4a] `coupled_gate.slot` 4 to 22; [C6] `gating.index` 12 | **passes** |
| C-B5.10 | the estimate runs only where the first stage allows and a rule binds, and ends only with its own types | [C3a] `route_choice.rules` 1 to 6; [C4a] `potentials.estimates` 1 to 12 | **passes**; the vector's version is not compared |
| C-B5.11 | every failed check named, in the fixed order; a refused decision has no move | [C2] `dock_gate.calls` 6, 10, `review_desk.desk` 18; [C3a]; [C3b] `tender.bids` 3 to 6, 9, 11; [C4a]; [C6] `gating.index` 12 | **passes** |
| C-B5.12 | an action not afforded at the case's stage | [C2] `dock_gate.calls` 6, 10, `review_desk.desk` 18; [C3b] `tender.bids` 11; [C6] `gating.index` 12 | **passes** |
| C-B5.14 | a change since the checks read makes a queued move stale, not refused | [C1] `fishery.fixed` 4, 5, 10 | **passes** |
| C-B5.16 (the status) | a write with no receipt leaves its case's status unknown; a guard reads it; it clears at the receipt | [C2] `dock_gate.calls`, `lost`, `status` | **passes** |
| C-B5.16 (a restart through the worker) | the node halts at the first receipt's block, for both games | [C6] `worker gating.worker`, `worker fishery.fixed` | **differs** (F-13), closed on the default (g) by M7f, awaiting C8's rerun. The evidence, outside the fragments: M7f's proof of (g) replays both games to the same app hash (`../../../mitigations/replay.md`, section 4), and the closure's replay row is working (`WP35-decisions.md`, 05:52) |
| C-B5.17 | a refusal names only a declared MUST guard | [C1] `fishery.fixed` 7, 9 | **passes**, the refusal side only |
| C-B5.24 | with no handler named, a MUST that cannot be determined refuses and a SHOULD warns | [C4a] `coupled_gate.slot` 7, 9, 12, 15 | **passes**, the no-handler side |
| C-B5.25 | an admitted move applied or queued, then applied or stale; through the worker every write replies queued and settles at its receipt | [C1] `fishery.fixed` 1 to 10; [C2] `calls`, `lost`, `status`; [C6] `gating.worker` 1 to 5, `fishery.fixed` (worker) | **passes** |
| C-B5.26 (the same actor, or no identity) | a repeat returns the first move's state; with no identity each call is a new move; one identity on two cases is two moves | [C1] `fishery.fixed` 3, 10; [C2] `calls` 3 to 5, `lost` 1, 2; [C5] `harbour.cases` 3, 4, 7; [C6] `gating.index` 2, 3 | **passes** |
| C-B5.26 (another actor's use of a spent identity) | refused at the role check on both sides, where the clause makes it a new move | [C5] `harbour.cases` 5; [C6] `gating.index` 4 | **cannot run** in the clause's form: `spec/` keys a spent identity by case and identity (C5, run at 04:58). C6, run at 04:27, recorded passes on `spec/`'s reading, the scoping by actor being phase 4's |
| C-B5.27 | a late receipt settles the queued move before the next move is checked | [C1] `fishery.fixed` 3; [C2] as named there; [C5] `harbour.cases` 6, 7 | **passes** |
| C-B5.29 | a request refused at entry takes no index | [C3b] `tender.bids` 13, 14, `route_choice_entry.refused` 2, 3, `stock_gauging_entry.refused` 2, 3; [C6] `gating.entry` 2 to 7; [C2] `dock_gate.calls` 1, `review_desk.desk` 21 | **differs**: F-4 (the node takes no index, `spec/` gives an n). C2's path recorded cannot run, since WP33's CheckTx checked intake's form alone; C3b's entry driver and C6's entry path (M7a's entry) reach it |
| C-B5.31, C-P4.8 (V1) | under a count of 3, a batch holding a job at its bound | [C5] `harbour.bound` 4, 5 | **differs**: F-7 as it stands, the batch never committed; passes on the clock item's stand-in, closing at the survey |
| C-B5.33 (n) | n counts the resolutions; the sequence index is on the node's side only | [C1]; [C2]; [C3a]; [C5] all four sequences | **passes** for n |
| C-B5.33 (after refusals at entry) | the next resolution is n 3 on the base and n 1 on the node | [C3b] `route_choice_entry.refused` 4, `stock_gauging_entry.refused` 4 | **differs**: F-4 |
| C-B5.34 (a receipt naming no move) | it changes nothing and is recorded | [C1] `fishery.fixed` 8; [C2] `dock_gate.calls` 6 | **passes**; C2 compares the record, C1 does not |
| C-B5.34 (a reading at its own index) | a reading taken in at its own index through the observation update | [C3a] none | **cannot run**: no signal step in the harness |
| C-B5.34, C-B5.36, C-B5.37 (an execute's answer) | the answer as a signal at its own index, held under the move's identity for its span | [C5] none | **cannot run**: `spec/` takes the answer in the resolution and holds none as a signal |
| C-B5.35 | the second move judged again against the state the first left, under each switch, and under the null | [C4b] `fourth_run.py`: `batch`, `batch_both`, `batch_settle_off`, `null` | **stand-in**: passes on M6's application (H15); the side-by-side with `spec/` cannot run (G-N2) |
| C-B5.37 (a query) | a query takes no sequence index and reads the state the last fixed index left | [M7d] every listing | **passes** in part: the pool's side is not run |
| C-K1.4 | a grant names a stage | [C2] `review_desk.desk` 11, 17; [C3b] `tender.bids` 11 | **passes** |
| C-K1.5 | an action allowed only where a grant gives it to one of the actor's roles | [C2] `review_desk.desk` 15; [C3b] `tender.bids` 1 to 12 | **passes** |
| C-K2.3 | a fact's update of the wrong shape is refused, naming the fact and the shape | [C4a] `coupled_gate.slot` 21 | **passes** in part; the rest is in the contract test |
| C-K4.3 | several rules on one action; a rule outside the forms built, refused at declaration | [C3a] none; [C4b] none | **cannot run**: a declaration-time check that no call reaches (C3a); `spec/`'s `Action.rule` holds one rule where the contract allows several (C4b; a phase 4 input) |
| C-K4.5 | an action no rule binds calls no oracle | [C4a] `potentials.estimates` 3, 4, 11, 12 | **passes** |
| C-K4.6 | one change refused under one action and admitted under another: the rule is a fact of the action | [C4b] `potentials.rules` 8, 9 | **passes**, the action side |
| C-K4.7 (the three forms) | a move whose estimate breaks its rule is refused, naming the rule | [C3a] `route_choice.rules` 3; [C4b] `potentials.rules` 3 to 10 | **passes** |
| C-K4.7 (the fourth form) | a change of zero refused under the fourth form | [C4b] `fourth_run.py` `zero` | **stand-in**: passes on M6's application; the side-by-side cannot run (G-N2) |
| C-K5.5 | the dock log takes exactly what its rule names | [C2] `dock_gate.calls` 6, 7, `lost` 6 | **passes** |
| C-K6.5 | the base logs exactly what the triggers say | [C3b] `tender.bids` 1 to 12, `tender.tie` | **passes** |
| C-K7.1 | the plan is given the fact its condition observes | [C4a] `coupled_gate.slot` 2 to 21 | **passes**, the run side |
| C-K7.2 | one answer per call, reaching the guard as given | [C4a] `coupled_gate.slot` 2 to 15 | **passes** |
| C-K7.3 | none under a MUST is cannot be determined | [C4a] `coupled_gate.slot` 7, 21, 22 | **passes** |
| C-K7.4 | a missing schema is refused | none | **cannot run**: refused at assembly, before any call |
| C-K7.5 | an answer outside the schema and a fault refuse a MUST and warn a SHOULD | [C4a] `coupled_gate.slot` 11 to 19 | **passes**, the run side |
| C-K7.6 | one coupling's fault stops no other | [C4a] `coupled_gate.slot` 23 | **passes** |
| C-K7.7 | a coupling has no handle to an actuator | none | **cannot run**: a property of the signature and the wiring |
| C-K7.8 | a coupling adds no join and no refusal of the matrix | none | **cannot run**: an assembly property |
| C-P1.9 (the three updates) | the move, forecast and observation updates carry and correct the level | [C3a] `stock_gauging.readings` 3 to 14, `stock_gauging.unrecorded` 2, 3 | **passes** |
| C-P1.9 (a declared fusion) | several sensors of a variable, fused as the world model declares | [C3a] none | **cannot run**: no form in `spec/` (F-5) |
| C-P1.9 (the move's time) | after two refusals at entry the harvest's level differs, 69.93 against 46.00 | [C3b] `stock_gauging_entry.refused` 4 | **differs**: F-4, in a fact as well as in n |
| C-P1.10 | each level read from the record of its kind | [C3a] `stock_gauging.readings` 3 to 14 | **passes** |
| C-P1.11 | a forecast overwrites no fact | [C3a] `stock_gauging.readings` 5 to 11 | **passes** |
| C-P1.12 | the base holds no uncertainty; the variance is the game's fact | [C3a] `stock_gauging.readings` 4 to 12 | **passes** |
| C-P2.5 | a MUST that cannot be determined refuses; a failed SHOULD warns | [C3a] `stock_gauging.readings` 2, 14 | **passes** |
| C-P2.6 | an empty update leaves the posterior unknown | [C4a] `coupled_gate.slot` 22 | **passes** in part; the rest is in the contract test |
| C-P2.10 | a start action naming a case not yet held creates it | [C2] `review_desk.desk` 20 | **cannot run**: `spec/` builds no start action |
| C-P3.5 (the three forms) | directional, inform only and elementwise rules | [C3a] `route_choice.rules` 1 to 5; [C4b] `potentials.rules` 2 to 10, `two_potentials.both` 2 to 7 | **passes** |
| C-P3.5 (the fourth form) | bounded changes admitted or refused; *settle first* on and off | [C4b] `fourth_run.py`: `batch`, `batch_both`, `batch_settle_off`, `zero`, `inside` | **stand-in**: passes on M6's application; the side-by-side cannot run (G-N2) |
| C-P3.8 | a move under two potentials admitted only if neither rises | [C4b] `two_potentials.both` 2 to 7 | **passes** |
| C-P4.6 | the working state rebuilt from the blocks, not the log | [C6] `replay gating.index`, `replay gating.worker` | **passes**, on the carried path |
| C-P4.8 (a count) | a batch closes at its count and holds the item that meets it | [C5] `harbour.counted` 1 to 12, both forms | **passes** in part: every counted item is a request, and V3's form for time is not run |
| C-P4.8, C-P4.13 (two actors in one batch) | the third move reads the state the first two left | [C5] `harbour.counted` 4 to 6 | **passes**, the null value of C-P4.13 |
| C-P4.10 | within a batch, items in arrival order | [C5] `harbour.counted`, `harbour.bound` | **passes** |
| C-P4.13 (the batch's state) | the batch's requests read the state its signals left | [C4b] `fourth_run.py`: `batch`, `batch_both`, `batch_settle_off`, `null` | **stand-in**: passes on M6's application; the side-by-side cannot run (G-N2) |
| C-P6.2 | a play with an empty text is refused | [C2] none | **cannot run**: refused at assembly, which no call reaches |
| C-P6.4 | a fourth value for whether a play worked is refused | [C2] none | **cannot run**: refused at assembly |
| C-P6.5 (an undeclared name) | a play naming an undeclared role or stage is refused | [C2] none | **cannot run**: refused at assembly |
| C-P6.5 (a play's address) | plays with a role, a stage, both and neither meet the rows they address | [M7d] `plays` | **passes** |
| C-P6.6 | two plays at one address are both listed, in declared order | [M7d] `plays`; [C2] none | **passes** (M7d); C2 had it under C-B5.3's cannot run |
| C-P6.7 | the same verdicts with two plays and with five | [M7d] `review_desk`, `plays` | **passes** |
| C-P6.8 | a play naming an action, metric or condition is refused | [C2] none | **cannot run**: refused at assembly |

## R-2: every game, every named capability

| G1's item | Sequences that run it |
|---|---|
| dock gate | [C2] `dock_gate.calls`, `lost`, `status`; [M7d] `dock_gate` |
| fishery | [C1] `fishery.fixed`; [C5] `harbour.cases`, `jobs`, `counted`, `bound`; [C6] `worker fishery.fixed` |
| review desk | [C2] `review_desk.desk`; [M7d] `review_desk`, `plays` |
| route choice | [C3a] `route_choice.rules`; [C3b] `route_choice_entry.refused` |
| stock gauging | [C3a] `stock_gauging.readings`, `unrecorded`; [C3b] `stock_gauging_entry.refused` |
| tender | [C3b] `tender.bids`, `tender.tie`; [C6] `gating.index`, `gating.entry`, `gating.worker` |
| couplings and estimates | [C4a] `coupled_gate.slot`, `potentials.estimates` |
| potentials and their rules | [C4b] `potentials.rules`, `two_potentials.both`, `fourth_run.py` (stand-in) |
| execute jobs with bounds | [C5] `harbour.jobs`, `harbour.bound` |
| several cases and actors | [C5] `harbour.cases`, `harbour.counted` 4 to 6 |
| batches under a count rule | [C5] `harbour.counted`, `harbour.bound` |
| identity gating | [C6] `gating.index`, `gating.entry`; [C2] through `actors.py` |
| refusals of each kind | [C6] for identification, the role and state checks, not afforded, case not held and intake's two kinds; [C4a] and [C4b] for improvement rule broken, malformed measure output, malformed answer and code failure (C6's head names them there); cannot be determined at the state check in [C2] `review_desk.desk` 2, 6, [C3a] `stock_gauging.readings` 2 and [C4a] `coupled_gate.slot` 7, 9; refusals at assembly are cannot run rows |
| the actuator worker | [C6] `worker gating.worker`, `worker fishery.fixed` |
| replay | [C6] `replay gating.index`, `replay gating.worker`; [C5] each form's replay |

**Result: one hole, with its unit named.** The actuator worker has run on the tender and the fishery only. On the dock gate, the review desk, route choice and stock gauging it is C6's "not yet run, at the gate", and C8's first item runs it, with the replay on (g). Every other item has a sequence that runs.

## R-3: every clause exists

Each of the 77 clause ids in the table was checked against the ids written in `notes/mission-2/architecture/contracts/` (`README.md`, `adapter.md`, `bindings.md`, `couplings.md`, `parts.md`) by a script on Fri 01 Jan 2027 at 06:01: 77 found, 0 missing (the trace gives the command). Each status cites a fragment's pasted runs, through the row's link, or a reason.

## Places for the units still running

These rows are filled when each unit merges, from its fragment; until then the rows above stand as the fragments recorded them.

- **C7, `matrix-c7.md`** (the harness unit): the rows its brief names as changed, F-14 and F-15 the same as the base, C6's C-B5.6 and C-B5.7 rows, and layer 1 of F-13 gone. *To be filled.*
- **C7b, `matrix-c7b.md`** (C7's follow-up): C-B5.2 with a forged submission, C-B5.29 with a failed identification refused at entry and the base's lines tagged the known `spec/` gap (F-4), and the re-pinned proofs. *To be filled.*
- **C8, `matrix-c8.md`**: the worker on the four other games, each replayed on (g); C-B1.4's cursor read in `FinalizeBlock`; C-B1.10's cannot say. *To be filled*, closing R-2's hole.

[C1]: matrix-c1.md#the-run
[C2]: matrix-c2.md#the-runs-pasted-whole-each-with-its-exit-status
[C3a]: matrix-c3a.md#the-runs
[C3b]: matrix-c3b.md#the-runs
[C4a]: matrix-C4a.md#the-runs
[C4b]: matrix-C4b.md#the-runs
[C5]: matrix-c5.md#the-runs
[C6]: matrix-c6.md#the-runs
[M7d]: matrix-m7d.md#the-runs-pasted-whole-each-with-its-exit-status
