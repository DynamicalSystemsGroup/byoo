# The capability matrix (WP35, D-3)

- **Unit:** S, the summary, as a documents-only draft (`work-packages/briefs/wp35-s-brief.txt`; `WP35-decisions.md`, Fri 01 Jan 2027, 05:54). Drafted on Fri 01 Jan 2027 from 05:59 (`TZ=America/New_York date`); brought up to date by S2 from 13:23 (`work-packages/briefs/wp35-s2-brief.txt`; `WP35-decisions.md`, 13:17), and by S3 from 17:02, after the acceptance review's G-1 (`work-packages/briefs/wp35-s3-brief.txt`; `work-packages/WP35-review.md`).
- **What it joins:** the twenty-six merged fragments: [C1], [C2], [C3a], [C3b], [C4a], [C4b], [C5], [C6] and [M7d], then the harness chain [C7], [C7b], [C7c], [C7d], [C7e], [C7f], [C7g] and [C7h], the worker on the other four games, [C8] and [C8b], and the crash fixes and the stamp bound of gate pm15-24, [C8c], [C8d], [C8e], [C8f], [C8i], [C8j] and [C8k].
- **The runs** stay pasted whole in the fragments, each with its exit status. Each row links the fragment's run section, so D-3's "each run's output pasted whole" is met by the fragments (the default of 05:54). No run was made for this page.

Each row is one clause the runs exercise, or one aspect of a clause where the fragments split it. A status is one of: **passes**; **differs**, with the finding (F-1 to F-15) or the known `spec/` gap and its phase 4 input; **cannot run**, with the reason; **stand-in**, where the engine runs it on a mitigation's own application and the side-by-side with `spec/` cannot run; **known difference**, where the harness's copy of a game carries a fix, on a recorded call, that the contract example awaits at phase 4, so the base on the example differs on that input alone, its side read, not run, where it does not return (C8j's bad stamp; the ACE's call of 14:55). Where two fragments record a clause differently, the row shows both and names the evidence that decides it. The columns each fragment compares are in its head.

## The totals

Counted over the 126 rows of the table below, which name 82 distinct clauses:

| Status | Rows |
|---|---|
| passes (14 with a limit the row states: in part, one side only, or a column not compared) | 97 |
| differs | 9 |
| known difference | 1 |
| cannot run | 15 |
| stand-in | 4 |
| **Total** | **126** |

The draft counted 90 rows: 60 pass, 11 differ. C7 to C8b turned three differing rows to passes (C-B4.4, C-B5.6, C-B5.7's log step) and added fourteen, thirteen passing and one differing (C-B5.16's reading at the reply, F-3). Of the 9 that differ, 5 are the known `spec/` gaps with the node conforming: F-4 in four (C-B3.8, C-B5.29, C-B5.33, C-P1.9) and M7d's listing gap in one (C-B5.3). The other 4 are F-7 in two (C-B2.6, C-B5.31 with C-P4.8; both pass on the clock item's stand-in), F-13's layer 2 in one (on WP33's worker; it passes on (g)), and F-3 in one (W-1, yielded). Of the 15 that cannot run, 6 are refused at assembly; 1 is a property of a coupling's signature and wiring that no outcome shows (C-K7.7); 5 rest on what `spec/` does not build (a fusion, a start action, an answer as a signal, a spent identity scoped by actor, several rules on one action); and 3 on what the harness has no step for (a signal, in two rows, and a chain check read by a call). C8c to C8k added 22 rows, one for each row of their fragments but C8e's xfail row, which C8f's row supersedes: 21 pass and 1 is the known difference, C-P1.9's bad stamp against the base (O-21). They name no new clause.

The 9 rows that differ, by clause and finding:

- C-B2.6 (the replay): F-7; passes on the clock item's stand-in
- C-B3.8 (a request refused at entry): F-4, the known `spec/` gap; F-6 closed by C7c
- C-B5.3: the known `spec/` gap (M7d's listing gap)
- C-B5.16 (a restart through WP33's worker): F-13's layer 2; passes on (g)
- C-B5.16 (the reading at the reply): F-3 (W-1, yielded)
- C-B5.29 (no index): F-4, the known `spec/` gap
- C-B5.31, C-P4.8 (V1): F-7; passes on the clock item's stand-in
- C-B5.33 (after refusals at entry): F-4, the known `spec/` gap
- C-P1.9 (the move's time): F-4, the known `spec/` gap

The 1 known difference is C-P1.9, C-B2.5 (the bad stamp against the base): O-21's pick (b), built in the harness's copy of stock gauging by C8j, the contract example's copy a phase 4 input.

## The rows

| Clause | What the calls show | Reached by | Status |
|---|---|---|---|
| C-B1.3, C-B1.10 | a gauge that gives no answer by the proposer's bound (three tries) is attached with a token of none and read as no record: each survey refused *cannot be determined* on `sighted`, as the base with no gauge record; the replay the same, the tokens rebuilt | [C8] `stock_gauging.unrecorded silent` 2, 3 | **passes** |
| C-B1.4 (the cursor) | FinalizeBlock reads from the attachment only the records whose token moved since the committed cursor, and holds the rest from the state of play: 24 read and 16 held, the replay the same | [C8] `stock_gauging.readings` 2, 3; [C8b] the hold alone, by a test that fails without it | **passes**: C8's test passed with the hold taken out; C8b's test is the evidence for the hold |
| C-B1.4 (a read made again) | a read given no answer is made again within the round: four first tries unanswered, each answered on the next, the lines the base's | [C8] `stock_gauging.unrecorded again` | **passes** |
| C-B1.4 (an attachment's keys) | an attachment whose keys are not strings is rejected at ProcessProposal, where FinalizeBlock's sort raised (O-18) | [C8d] `[O-18]` | **passes** |
| C-B1.12 | a gauge's reading enters only through the observation update, with its time | [C1] `fishery.fixed` 2, 4 to 9; [C3a] `stock_gauging.readings` 3, 7, 11, `stock_gauging.unrecorded` | **passes** |
| C-B1.15 | the actuation carries its fields, and the write its values as the engine computed them at the request's n: the harvest carried to its own time, the check after it 77.59 as the base's, each later check and survey the base's; the replay the same | [C8] `stock_gauging.readings` 6, 7, 10, 11; [C8b] 5 to 7, 9 to 11 | **passes** since C8b (option (a), no clause's text changed; `WP35-decisions.md`, 11:46, 12:37). C8 recorded differs: the worker computed the values at time 0 (54.20), a gap closed in C8b |
| C-B1.15, C-B5.34 (write values no float holds) | a gauge of `10**400` gives write values of none, not OverflowError | [C8e] `test_write_values_that_overflow_are_carried_as_none` | **passes** |
| C-B1.16 | a reading reported unasked is a signal that clears at its own index | [C3a] none | **cannot run**: the harness has no signal step; M4's proof runs signals (`../../../mitigations/readings.md`, section 5) |
| C-B2.1 | the measure's value on each assessment | [C2] `review_desk.desk` 5, 13 | **passes** |
| C-B2.4 | a measure that gives none, or a negative one, is malformed measure output | [C2] `review_desk.desk` 1; [C4a] `potentials.estimates` 6 | **passes** |
| C-B2.5 | malformed output, a code failure and cannot be determined told apart on one oracle | [C4a] `potentials.estimates` 6 to 8 | **passes** |
| C-B2.5 (an oracle that raises) | on the clock application, a survey whose depth is text, and a warm ask of `10**400`, are finalized as a code failure, where PrepareProposal raised (O-28) | [C8i] `test_an_oracle_that_raises_is_a_code_failure_not_a_crash` | **passes** |
| C-B2.5, C-K7.5 (an oracle not reached) | an oracle that raises ConnectionError, on the clock application: the survey is cannot be determined, not a code failure | [C8i] `test_an_oracle_not_reached_cannot_say_not_a_code_failure` | **passes** |
| C-B2.6 (in the resolution) | a measure that times out is cannot be determined; a job answered within its bound, or reaching it, in `spec/`'s form | [C4a] `potentials.estimates` 8; [C5] `harbour.jobs` 3 to 6, `harbour.counted` 8, `harbour.bound` 5 | **passes** on the first run, in both of C5's forms; C4a plays no bound on a call's wait |
| C-B2.6 (the replay) | as it stands the replay asks the oracle again, 3 times in `jobs`, and the results differ while the app hash does not; on the clock item it asks 0 times | [C5] `harbour.jobs`, `harbour.counted`, their replays; [C7] `c5.py harbour.jobs` | **differs**: F-7 as it stands; passes on the clock item's stand-in (M5's option (c)). Since C7 the app hash sees the differing results, so the handshake halts the replay after 2 asks |
| C-B3.5 | an event's id and hash come from its content; every entry's hash on the node is the base's | [C3b] `tender.bids` 2 to 12, `tender.tie` 2, 3, 5 | **passes** |
| C-B3.8 (a case's chain) | each sequenced entry names its case's previous entry's hash | [C3b] `tender.bids` 2 to 12; [C2] none compared | **passes**: C3b reaches it; C2 recorded cannot run, since its columns compare no log entry |
| C-B3.8 (a request refused at entry) | the base resolves it at an index; the node, since C7c, links its record in the chain of no case with no index, each naming the one before, and a fresh application given the blocks rebuilds the same ledger; a held record is linked once across a restart | [C3b] `tender.bids` 13, 14; [C7b] `tender.bids` 5, `gating.index` 6, 7; [C7c] the same, with `route_choice_entry.refused`, `stock_gauging_entry.refused`, `gating.entry`; [C7h] the restart | **differs**: F-4, the known `spec/` gap; the node conforms. The node's F-6, recorded by C3b and C7b, is closed by C7c, the later evidence |
| C-B3.9 | a check over one chain's entries in order | [C3b] none | **cannot run**: no call reads a chain check |
| C-B3.17 | a fresh application given the stored blocks rebuilds the entries, each with the same hash | [C6] `replay gating.index`, `replay gating.worker` | **passes** |
| C-B4.1 | the authority's three replies | [C6] `gating.index` 1, 7, 8; [C2] every call; [C3b] `tender.bids` 6 | **passes**: C6 reaches all three, C2 two of them; C3b identifies at the index, the placement M7a's page mitigates (G-R2, `../../../mitigations/credentials.md`) |
| C-B4.2 | credential not verified and authority unreachable typed apart | [C6] `gating.index` 7, 8; `gating.entry` 2, 3 | **passes** |
| C-B4.3 | one subject under two issuers is two actors | [C6] `gating.index` 2 to 4 | **passes** |
| C-B4.4 | on WP33's path each credential sent was kept in three of the node's stores; since C7 none enters a transaction from any driver, and since C7b CheckTx refuses a request carrying one (code 5), so none enters a block | [C3b] every `tender` call; [C6] `gating.index` (carried), `gating.entry`; [C7] `c6.py carried gating.index`; [C7b] the WP33-form case | **passes** (C7, corrected by C7b, the later evidence). C3b and C6 recorded differs: G-C2, G-R2's instance on the harness (`credentials.md`, section 7) |
| C-B4.5 | an actor mapped to two roles is allowed where one of them is granted | [C6] `gating.index` 10 | **passes** |
| C-B4.6 | a claim that maps to no role is refused not permissible to the role | [C6] `gating.index` 6 | **passes** |
| C-B4.7 | a claim the mapping does not name adds no role | [C6] `gating.index` 10 | **passes** |
| C-B5.2 | identification refuses with its own type, and no later check is reported | [C2] `dock_gate.calls` 1, `review_desk.desk` 21; [C5] `harbour.cases` 9; [C6] `gating.index` 7, 8 | **passes**; C5's at the index, as `spec/` resolves it |
| C-B5.2 (a forged or untagged submission) | a direct submission past entry with a claimed actor and roles and a tag not made under the run's key, the same with no tag, and WP33's form carrying its credential: each refused at CheckTx, code 5; ProcessProposal rejects a block holding one and PrepareProposal leaves one out, on the carrier and on C5's and C6's worker applications | [C7b] `test_c7b.py`, through the node | **passes** |
| C-B5.2 (a resent tag) | a committed call sent again is refused at CheckTx, `resent`, also after a keyless restart in a new process; once its nonce is pruned, `expired`; a block holding a resend, or one nonce twice, is rejected | [C7c]; [C7d]; [C7f] the carrier; [C7g] C5's application | **passes**; under C5's application the pruned resend follows from the clock item's rising instant and is not tested (C7g) |
| C-B5.2 (the tag's domain) | a request tagged by entry and sent again as a refusal record is refused at CheckTx, its nonce not spent; another proposer's block holding an unhashable nonce or junk bytes is rejected, where it raised before; M7a's entry gate tags in the same form | [C7e] `test_c7c.py`, `test_c6.py`, `c6.py entry gating.entry` | **passes** |
| C-B5.2 (an instant not an int) | a tagged request whose `until` is text, none or a list is left out of the proposal as forged, and one whose `until` is a bool as past, where `_past` raised (O-12; M1's trigger 1, `profile.md` 2.5) | [C8c] `test_c8c.py` | **passes** |
| C-B5.2, C-B5.29 (a signed request's actor and roles) | a signed request whose roles are not a list, or with no actor or no roles, is forged, where FinalizeBlock raised (O-23, O-24) | [C8f] `[O-23 roles]`, `[O-24 actor gone]`, `[O-24 roles gone]` | **passes** |
| C-B5.2 (the actor carried) | a signed request whose actor is not text is forged on `Worked`, where PrepareProposal's copy raised (O-25) | [C8f] `[O-25 actor]` | **passes** |
| C-B5.2 (the roles carried) | roles that are not text (`[[1]]`) are forged on the tender, where FinalizeBlock raised (O-23) | [C8f] `[O-23 roles of text]` | **passes** |
| C-B5.3 | the listing for an actor's roles, calling no oracle but a coupled guard's coupling | [M7d] every listing; [C2] none | **differs**: the known `spec/` gap, 5 of 37 rows (`spec/` calls the measure's oracle; phase 4 input, M7d's listing gap). The node conforms, and M7d records passes. C2 recorded cannot run (no ABCI `Query`); M7d, built later on C2's option (a), reaches it |
| C-B5.4 | a row gives what the act then gives on the same state | [M7d] `dock_gate`, `review_desk` | **passes** |
| C-B5.6 | CheckTx's refusal names the check (codespace and log `intake`), the kinds and the declared names, never a value, as `spec/`'s verdict does | [C6] `gating.entry` 4, 5; [C7] the same, `tender.bids` 13, 14 | **passes** since C7, the later evidence; C6 recorded differs, the kind only (F-15) |
| C-B5.6 (a request's case a plain value), C-B5.29 | a request whose case is an object is left out at PrepareProposal and rejected at ProcessProposal; at CheckTx it is intake's, code 2, its record held; before, harbour's game code raised at FinalizeBlock (O-26) | [C8f] `[O-26 case]` | **passes** |
| C-B5.6 (a receipt's case a plain value), C-B5.29 | on `C5App`, a receipt whose case is `[1]`, then a request: refused at CheckTx (code 1), left out at PrepareProposal, rejected at ProcessProposal; before, the base's `settle` raised at FinalizeBlock (O-29) | [C8k] `[O-29 receipt's case]` | **passes** |
| C-B5.6, C-B5.29 (a receipt's case, on the clock) | the same on the clock application, with a case of `{"a": 1}`, which was proposed before | [C8k] `[O-29 on the clock]` | **passes** |
| C-B5.7 (the case held) | a request for a case not held passes entry and is refused at its index, which it keeps | [C2] `review_desk.desk` 20; [C3a] `route_choice.rules` 6; [C6] `gating.index` 9, `gating.entry` 6 | **passes** |
| C-B5.7 (the log step at a receipt) | a write that settles at its receipt writes its entries there: through the worker 2 entries, the carried path's | [C6] `gating.worker`; [C7] `worker gating.worker` | **passes** since C7, the later evidence; C6 recorded differs, no entry (F-14) |
| C-B5.8 | the role check and the state check each refuse with their own type | [C2] `review_desk.desk` 4 to 18; [C6] `gating.index` 5, 12 | **passes** |
| C-B5.9 | MUST and MUST NOT guards, and a write beyond the stage's scope, refuse as not admissible; a SHOULD warns; a guard that cannot be determined refuses a MUST with its reason | [C2] as named there; [C3b] `tender.bids` 3, 9; [C4a] `coupled_gate.slot` 4 to 22; [C6] `gating.index` 12 | **passes** |
| C-B5.10 | the estimate runs only where the first stage allows and a rule binds, and ends only with its own types | [C3a] `route_choice.rules` 1 to 6; [C4a] `potentials.estimates` 1 to 12 | **passes**; the vector's version is not compared |
| C-B5.11 | every failed check named, in the fixed order; a refused decision has no move | [C2] `dock_gate.calls` 6, 10, `review_desk.desk` 18; [C3a]; [C3b] `tender.bids` 3 to 6, 9, 11; [C4a]; [C6] `gating.index` 12 | **passes** |
| C-B5.12 | an action not afforded at the case's stage | [C2] `dock_gate.calls` 6, 10, `review_desk.desk` 18; [C3b] `tender.bids` 11; [C6] `gating.index` 12 | **passes** |
| C-B5.14 | a change since the checks read makes a queued move stale, not refused | [C1] `fishery.fixed` 4, 5, 10 | **passes** |
| C-B5.16 (the status) | a write with no receipt leaves its case's status unknown; a guard reads it; it clears at the receipt | [C2] `dock_gate.calls`, `lost`, `status` | **passes** |
| C-B5.16 (a restart through WP33's worker) | the node halts where an observation reads the live world: since C7 (layer 1 gone, G-Y2) at index 7 of 10 on `gating.worker`, where the record halted at 4, and at index 3 of 18 on `fishery.fixed`, whose gauges read 52.00 in the first run and 40.00 in the replay | [C6] `worker gating.worker`, `worker fishery.fixed`; [C7]; [C7b]; [C7c]; [C7d] | **differs**: F-13's layer 2, on WP33's worker as it stands; closed on (g), the next row |
| C-B5.16, C-P4.6 (a restart through the worker, on (g)) | a fresh application given the stored blocks rebuilds the results and the app hash, reading no sensor, every replay read served from an attachment; since C8b a replay that reads a sensor fails the run | [C7b] `replay_g.py gating.worker`, `fishery.fixed`; [C8] all six runs; [C8b] the same, and the read put back | **passes** on the six games: the tender and the fishery on M7f's proof, the other four by C8 |
| C-B5.16 (what the working state may grow with) | the set of committed nonces is held for the window and pruned at each block: at most 3 on the carrier, at most 2 on C5's application over twelve blocks | [C7d] `test_c7d.py`, through the node; [C7g] `test_c7g.py` | **passes**: C7g closes C7d's "in part", the later evidence. Whether the set belongs on the clause's list is for his sight (C7c's note) |
| C-B5.16 (the reading at the reply) | a line's reading is the reply's, taken before its write settles (`leave` shows `in?/-` for the base's `out/-`); a later line on the case reads the settled state | [C8] `dock_gate.calls` 9, `review_desk.desk` 14, 16, 19, `stock_gauging.readings` 4, 5, 8, 9, 12, 13; [C8b] the same | **differs**: F-3 (W-1, yielded) |
| C-B5.17 | a refusal names only a declared MUST guard | [C1] `fishery.fixed` 7, 9 | **passes**, the refusal side only |
| C-B5.24 | with no handler named, a MUST that cannot be determined refuses and a SHOULD warns | [C4a] `coupled_gate.slot` 7, 9, 12, 15 | **passes**, the no-handler side |
| C-B5.25 | an admitted move applied or queued, then applied or stale; through the worker every write replies queued and settles at its receipt | [C1] `fishery.fixed` 1 to 10; [C2] `calls`, `lost`, `status`; [C6] `gating.worker` 1 to 5, `fishery.fixed` (worker); [C8] the four other games, every line | **passes** |
| C-B5.26 (the same actor, or no identity) | a repeat returns the first move's state; with no identity each call is a new move; one identity on two cases is two moves | [C1] `fishery.fixed` 3, 10; [C2] `calls` 3 to 5, `lost` 1, 2; [C5] `harbour.cases` 3, 4, 7; [C6] `gating.index` 2, 3 | **passes** |
| C-B5.26 (another actor's use of a spent identity) | refused at the role check on both sides, where the clause makes it a new move | [C5] `harbour.cases` 5; [C6] `gating.index` 4 | **cannot run** in the clause's form: `spec/` keys a spent identity by case and identity (C5, run at 04:58). C6, run at 04:27, recorded passes on `spec/`'s reading, the scoping by actor being phase 4's |
| C-B5.27 | a late receipt settles the queued move before the next move is checked | [C1] `fishery.fixed` 3; [C2] as named there; [C5] `harbour.cases` 6, 7 | **passes** |
| C-B5.29 (no index) | a request refused at entry takes no index: intake's form at CheckTx and, since C7b, a failed identification at entry; since C7c the node links its record (C-B3.8). `spec/` gives it an n | [C3b] `tender.bids` 13, 14, `route_choice_entry.refused` 2, 3, `stock_gauging_entry.refused` 2, 3; [C6] `gating.entry` 2 to 7; [C7b] `gating.index` 6, 7, `tender.bids` 5, `dock_gate.calls` 0, `review_desk.desk` 20, `harbour.cases` 8; [C7c]; [C8] `dock_gate.calls`, `review_desk.desk` 21; [C2] `dock_gate.calls` 1, `review_desk.desk` 21 | **differs**: F-4, the known `spec/` gap; the node conforms, and since C7c exactly those lines give exit 0. C2's path recorded cannot run, since WP33's CheckTx checked intake's form alone; C3b's entry driver and C6's entry path reach it |
| C-B5.29 (entry adds no refusal type) | an item past its instant is refused at CheckTx, rejected at ProcessProposal, left out by PrepareProposal and passed over at FinalizeBlock, code 5, `expired`, with no record and no index, on the carrier and on C5's application | [C7d]; [C7f]; [C7g]; [C7h] | **passes**: C7h closes the proposal side that C7d, C7f and C7g left open, the later evidence |
| C-B5.29 (a refusal record is not lost) | a held record past its window is tagged again and linked once, across a restart too; a record whose source instant is a string commits; a record a field short or long is refused at CheckTx | [C7e] `test_c7c.py`; [C7h] `test_c7g.py` | **passes** |
| C-B5.29, C-B3.8 (the record's form) | a refusal record naming NaN, signed under the key, is forged, where ProcessProposal accepted it and `_link` raised (O-6) | [C8d] `[O-6]` | **passes** |
| C-B5.29 (an outside change checked at entry) | an outside change whose value is not `{case: {fact: value}}` is refused at CheckTx (code 1) and rejected at ProcessProposal, where FinalizeBlock raised (O-20); so is one holding NaN or infinity, by WP33's decode, a faulty block's given code 1 (WP36-K5), on C5's application too | [C8d] `[O-20]`, the two K5b tests; closure's `test_sequenced.py` `test_k5_*` and `test_oracle.py`'s faulty block | **passes** |
| C-B5.29 (a receipt checked at entry) | a receipt whose `says` is a list is refused at CheckTx (code 1), left out and rejected, where WP33's decode raised (O-22) | [C8f] `[O-22 says]` | **passes** |
| C-B5.29 (the rig's file) | rig-file lines that are not objects, and one with no nonce, are not held, and PrepareProposal and FinalizeBlock run past them, where `carrying` raised (O-27) | [C8f] `test_held_lines_not_records_are_left_out_not_raised_on` | **passes** |
| C-B5.29 (the rig's file in the property test) | the carrier on a rig file holding two lines that are not records and one refusal record: no raise, the record carried in each block | [C8k] `test_every_malformed_item_is_refused_or_dropped_never_raised` | **passes** |
| C-B5.29, C-B5.6 (the class of malformed input) | one property test over every decode path, seed 35, 500 cases, each on a fresh application: C8e found five crashes (O-22 to O-26) and marked it xfail, strict; with C8f's fixes it passes with no marker | [C8e], [C8f] `test_every_malformed_item_is_refused_or_dropped_never_raised` | **passes** since C8f, the later evidence; C8e recorded xfail |
| C-B5.29, C-B5.6, C-B2.5 (the class, widened) | the same test with game code and the oracle path run (a survey, receipts naming a case, route choice's and stock gauging's requests, `Worked` on stock gauging, games opened first, random clock answers, a 5 s alarm per case): no raise and no halt | [C8i] the same test | **passes** |
| C-B5.31, C-P4.8 (V1) | under a count of 3, a batch holding a job at its bound | [C5] `harbour.bound` 4, 5 | **differs**: F-7 as it stands, the batch never committed; passes on the clock item's stand-in, closing at the survey |
| C-B5.33 (n) | n counts the resolutions; the sequence index is on the node's side only | [C1]; [C2]; [C3a]; [C5] all four sequences | **passes** for n |
| C-B5.33 (after refusals at entry) | the next resolution is n 3 on the base and n 1 on the node | [C3b] `route_choice_entry.refused` 4, `stock_gauging_entry.refused` 4; [C7c] the same | **differs**: F-4, the known `spec/` gap; since C7c the contract base's row (the base without the calls refused at entry), exit 0 |
| C-B5.34 (a receipt naming no move) | it changes nothing and is recorded; through the worker, since C8b, with the game's dock log entry as the base's | [C1] `fishery.fixed` 8; [C2] `dock_gate.calls` 6; [C8], [C8b] `dock_gate.calls` 6, 7 | **passes**; C2 and C8b compare the record, C1 does not. C8 recorded differs, no log entry through the worker, a gap closed in C8b |
| C-B5.34, C-B1.14, C-B5.16 (no canonical key; values that cannot be determined) | a stray receipt keyed NaN is recorded as its event alone, not a crash; a harvest whose stamp reading has no answer carries its values as none, the worker sends no receipt, and the move stays queued with its status unknown for the run, since C-B5.16 sets no timeout (`WP35-decisions.md`, 12:46) | [C8b] `test_a_stray_receipt_with_no_canonical_key_is_recorded_not_a_crash`, `test_write_values_that_cannot_be_determined_are_carried_as_none_not_a_crash` | **passes**, the node side only: `spec/`'s emulated base raises KeyError on the silent stamp (O-17; `../../../mitigations/README.md`, section 8) |
| C-B5.34 (a request's reading, on (g)) | each reading was made for its request's index: 9 of 9, 20 of 20, 6 of 6, 14 of 14, 3 of 3 and 3 of 3 | [C8] all six runs; [C8b] the same | **passes** |
| C-B5.34 (an attachment before its request) | an attachment with another item between it and its request is rejected, where M7f's check raised AttributeError in ProcessProposal (O-19) | [C8d] the `unreachable` and `regrowth` cases | **passes** |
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
| C-P1.9 (the move's time) | after two refusals at entry the harvest's level differs, 69.93 against 46.00 | [C3b] `stock_gauging_entry.refused` 4; [C7c] the same | **differs**: F-4, the known `spec/` gap, in a fact as well as in n; since C7c the contract base's row, the level 46.00 that `refusals.md`, section 8, reads as the contract's, exit 0 |
| C-P1.9, C-B2.5 (a stamp outside the run) | in the harness's copy of stock gauging, a client's `record` with stamp `-10**12` then a harvest, and a second validator's attachment with stamp `-10**400` or `10**400` then a harvest: each harvest refused as a code failure, FinalizeBlock returning at once; before, no return by a 5 s timeout, or the stamp after the index admitted (O-21's pick (b)) | [C8j] `[before]`, `[after]` | **passes** |
| C-P1.9 (an honest stamp) | a stamp of 0 is carried as before: the client's harvest applied at 63.48, the second validator's queued under (g); the stock gauging sequences give the base's lines | [C8j] `[honest]`; [C8], [C8b] | **passes** |
| C-P1.9, C-B2.5 (the bad stamp against the base) | the base on `spec/`, with the contract example's copy of stock gauging, carries once per resolution from a bad stamp and stalls (linear in the stamp; `-10**400` never returns), where the harness's copy refuses it as a code failure; read from the example's `carried` and its two callers, not run, since it does not return | [C8j] | **known difference**: O-21's pick (b), applied in the harness's copy on the ACE's call of 14:55; the contract example's copy is a phase 4 input (`../../../mitigations/README.md`, section 7) |
| C-P1.10 | each level read from the record of its kind | [C3a] `stock_gauging.readings` 3 to 14 | **passes** |
| C-P1.11 | a forecast overwrites no fact | [C3a] `stock_gauging.readings` 5 to 11 | **passes** |
| C-P1.12 | the base holds no uncertainty; the variance is the game's fact | [C3a] `stock_gauging.readings` 4 to 12 | **passes** |
| C-P2.5 | a MUST that cannot be determined refuses; a failed SHOULD warns | [C3a] `stock_gauging.readings` 2, 14 | **passes** |
| C-P2.6 | an empty update leaves the posterior unknown | [C4a] `coupled_gate.slot` 22 | **passes** in part; the rest is in the contract test |
| C-P2.10 | a start action naming a case not yet held creates it | [C2] `review_desk.desk` 20 | **cannot run**: `spec/` builds no start action |
| C-P3.5 (the three forms) | directional, inform only and elementwise rules | [C3a] `route_choice.rules` 1 to 5; [C4b] `potentials.rules` 2 to 10, `two_potentials.both` 2 to 7 | **passes** |
| C-P3.5 (the fourth form) | bounded changes admitted or refused; *settle first* on and off | [C4b] `fourth_run.py`: `batch`, `batch_both`, `batch_settle_off`, `zero`, `inside` | **stand-in**: passes on M6's application; the side-by-side cannot run (G-N2) |
| C-P3.8 | a move under two potentials admitted only if neither rises | [C4b] `two_potentials.both` 2 to 7 | **passes** |
| C-P4.6 | the working state rebuilt from the blocks, not the log | [C6] `replay gating.index`, `replay gating.worker`; [C8] the six replays on (g) | **passes**, on the carried path and through the worker on (g) (C-B5.16's row) |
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
| dock gate | [C2] `dock_gate.calls`, `lost`, `status`; [M7d] `dock_gate`; [C8] `dock_gate.calls` (worker) |
| fishery | [C1] `fishery.fixed`; [C5] `harbour.cases`, `jobs`, `counted`, `bound`; [C6] `worker fishery.fixed` |
| review desk | [C2] `review_desk.desk`; [M7d] `review_desk`, `plays`; [C8] `review_desk.desk` (worker) |
| route choice | [C3a] `route_choice.rules`; [C3b] `route_choice_entry.refused`; [C8] `route_choice.rules` (worker) |
| stock gauging | [C3a] `stock_gauging.readings`, `unrecorded`; [C3b] `stock_gauging_entry.refused`; [C8] `stock_gauging.readings`, `unrecorded` (worker; silent and again gauges) |
| tender | [C3b] `tender.bids`, `tender.tie`; [C6] `gating.index`, `gating.entry`, `gating.worker` |
| couplings and estimates | [C4a] `coupled_gate.slot`, `potentials.estimates` |
| potentials and their rules | [C4b] `potentials.rules`, `two_potentials.both`, `fourth_run.py` (stand-in) |
| execute jobs with bounds | [C5] `harbour.jobs`, `harbour.bound` |
| several cases and actors | [C5] `harbour.cases`, `harbour.counted` 4 to 6 |
| batches under a count rule | [C5] `harbour.counted`, `harbour.bound` |
| identity gating | [C6] `gating.index`, `gating.entry`; [C2] through `actors.py`; [C7] to [C7h], the one carrier and entry's tag |
| refusals of each kind | [C6] for identification, the role and state checks, not afforded, case not held and intake's two kinds; [C4a] and [C4b] for improvement rule broken, malformed measure output, malformed answer and code failure (C6's head names them there); cannot be determined at the state check in [C2] `review_desk.desk` 2, 6, [C3a] `stock_gauging.readings` 2 and [C4a] `coupled_gate.slot` 7, 9; refusals at assembly are cannot run rows |
| the actuator worker | [C6] `worker gating.worker`, `worker fishery.fixed`; [C8], [C8b] the dock gate, the review desk, route choice and stock gauging |
| replay | [C6] `replay gating.index`, `replay gating.worker`; [C5] each form's replay; [C7b] `replay_g.py` on two games; [C8] on four |

**Result: no hole.** The draft's one hole, the actuator worker on the dock gate, the review desk, route choice and stock gauging (C6's "not yet run, at the gate"), is closed by C8: six runs, each replayed on (g), 0 lines differing in decision, refusals, move and n, and results, ledger and app hash the same on replay ([C8b]'s counts). Every item has a sequence that runs.

## R-3: every clause exists

Each of the 82 clause ids in the table was checked against the ids written in `notes/mission-2/architecture/contracts/` (`README.md`, `adapter.md`, `bindings.md`, `couplings.md`, `parts.md`) by a script, first on Fri 01 Jan 2027 at 06:01 (77 of 77), again after S2's rows at 13:25, and after S3's at 17:03: 82 found, 0 missing, over 126 rows (the trace gives the command). Each status cites a fragment's pasted runs, through the row's link, or a reason.

## The later fragments

What each fragment from C7 on brought to the rows above; their runs and tests are in the fragments. Three rows the fragments give name no clause, and are kept there: C7c's tagging rule for F-4's known lines (R-1's honesty, not a clause), C7b's re-pinned proofs of M3 and M7c, and C7e's clock item rejected when out of range or malformed (O-1, fixed).

- **C7:** one credential carrier; F-15 and F-14 the same as the base; the app hash over the state of play and the results (G-Y2), so F-13's layer 1 is gone and C-B2.6's replay halts.
- **C7b:** entry's keyed tag; a failed identification refused at entry with no index, F-4's known lines tagged; C-B4.4 corrected.
- **C7c:** M3's refusal record on the carrier, in the chain of no case (F-6 closed); the exact tagging rule; the nonce; a keyless restart.
- **C7d, C7f, C7g, C7h:** the custodian's expiry window (M1's trigger 1), on the carrier and on C5's application, frozen at C7h (`WP35-decisions.md`, 09:24).
- **C7e:** the tag's domain, the item's kind bound in; the malformed-item crashes fixed (O-1).
- **C8, C8b:** the worker on the four other games, replayed on (g); the cursor, the read made again and the cannot say path; the stray receipt's entry and the write's values (option (a)), two gaps closed in C8b.
- **C8c, C8d, C8f, C8i, C8k:** the crashes where a rejection belongs, fixed under the ACE's call of 09:55 (O-6, O-12, O-18 to O-20, O-22 to O-29), each by a test that failed first; **C8e:** `_valued`'s overflow and one property test over every decode path, widened by C8i and C8k.
- **C8j:** O-21's pick (b) in the harness's copy of stock gauging, and the one known difference against the base.

[C1]: matrix-c1.md#the-run
[C2]: matrix-c2.md#the-runs-pasted-whole-each-with-its-exit-status
[C3a]: matrix-c3a.md#the-runs
[C3b]: matrix-c3b.md#the-runs
[C4a]: matrix-C4a.md#the-runs
[C4b]: matrix-C4b.md#the-runs
[C5]: matrix-c5.md#the-runs
[C6]: matrix-c6.md#the-runs
[M7d]: matrix-m7d.md#the-runs-pasted-whole-each-with-its-exit-status
[C7]: matrix-c7.md#the-summary-lines
[C7b]: matrix-c7b.md#the-runs-pasted
[C7c]: matrix-c7c.md#the-runs-pasted
[C7d]: matrix-c7d.md#the-runs-pasted
[C7e]: matrix-c7e.md#the-runs-pasted
[C7f]: matrix-c7f.md#the-runs-pasted
[C7g]: matrix-c7g.md#the-runs-pasted
[C7h]: matrix-c7h.md#the-runs-pasted
[C8]: matrix-c8.md#the-runs-pasted-whole
[C8b]: matrix-c8b.md#the-runs-pasted-whole
[C8c]: matrix-c8c.md
[C8d]: matrix-c8d.md
[C8e]: matrix-c8e.md
[C8f]: matrix-c8f.md
[C8i]: matrix-c8i.md
[C8j]: matrix-c8j.md
[C8k]: matrix-c8k.md
