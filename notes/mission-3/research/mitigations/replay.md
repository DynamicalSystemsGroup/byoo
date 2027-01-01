# Replay through the actuator worker: the reading carried on the request's item (C6's finding 1, F-13)

WP35's mitigation page for replay through the actuator worker (unit M7b; `work-packages/WP35-scope-of-work.md`, D-5, G3; R-5 to R-8, R-12). Written on Fri 01 Jan 2027 from 04:34 (`TZ=America/New_York date`). The proof imports WP33's harness, C1's coverage harness and C6's driver, and edits none of them (section 7). Only the cached CometBFT v0.38.17 ran, on 127.0.0.1, with one validator, each node started and stopped by its own PID. No contract is edited (R-8): the pick needs no text, and the text the runner-up would need is in section 6. The unit's trace is `work-packages/WP35-M7b-trace.md`. **Re-traded by M7e** from 05:16, after M7b's fresh review: option (g), M5's shape, is added, (a) is weighed again against M5, the engines section is rewritten, and the pick is now (g), which needs no contract text (sections 3 to 6, 8). M7b's tables are kept as the record; (g)'s proof is M7f's.

## 1. The gap, in two layers

C6 (`../reuse/roundtrip/coverage/c6.py`, path `worker`) plays a sequence through U5b's worker, then gives a fresh application the node's stored blocks. The node halts: on the call for bids (`gating.worker`) at sequence index 4 of 10, the first run's app hash `0f7ea7da...` against the replay's `094bebf9...`; on the fishery (`fishery.fixed`) at index 3 of 18. Without the worker both replay the same. C6's fresh review, and this unit's runs, find two layers:

- **Layer 1: the app hash covers the system of record.** WP33's `FisheryApp.app_hash` hashes `run.world`, the emulated world the worker writes outside the blocks. The replaying application starts from a fresh world, so the hash fails at the block of the first receipt after a write changed the world (index 3 on the call for bids, the receipt of `bid ana 5`), before any request reads that write. This is the halt C6 recorded.
- **Layer 2: the observation reads the sensors at the request's index.** With the world left out of the hash, the replay still departs, at the first request whose observation reads what the worker wrote. On the call for bids, `close` (its guard *MUST any_bid*) is admitted in the first run and refused *not admissible* in the replay, and the node halts at index 7 of 10. On the fishery the second request's gauges read 52.00 in the first run and 40.00 in the replay (the regrowth was the worker's), and the node halts at index 13 of 18. A replay that meets the system of record as the first run left it, as a real restart would, departs earlier: `bid ana 5` is refused as *has_bid_ana* already holds (section 7).

So layer 1 is a harness fault that hides layer 2, and layer 2 is the read's place: made inside `FinalizeBlock`, C-B5.34 ("each request's observation still reads the sensors at its own index") and C-B5.35 ("its observation reads the sensors at that index") reach the live world, while W-1 writes that world beside the chain. A replayed `FinalizeBlock` then reads a world the first never read. Nothing else in C6's worker application departs: with both layers removed the replay gives the same results and app hash (section 7). WP32's record named a change of meaning for readings entering the order ahead of the move (`../reuse/blockchain.md`, CometBFT, Would change), L-1, which he called no concern (`WP32-decisions.md`, Thu 31 Dec 2026, 19:30); section 3's (g) needs none.

## 2. The prior art

Each source read on Fri 01 Jan 2027, between 04:34 and 04:36; M2's, M3's and M4's sources are cited by their ids.

| # | Source | What it shows |
|---|---|---|
| RP-1 | CometBFT v0.38.17, [`spec/abci/abci++_methods.md`](https://github.com/cometbft/cometbft/blob/v0.38.17/spec/abci/abci++_methods.md), `PrepareProposal`, `ExtendVote`, `VerifyVoteExtension`, `FinalizeBlock` | `PrepareProposal` may reorder, remove or add transactions and may be non-deterministic; an extension made in `ExtendVote` may be non-deterministic and reaches a later proposer's `PrepareProposal`; `VerifyVoteExtension` and `FinalizeBlock` must be deterministic. M3's P-1: a replay that gives another app hash halts the node |
| RP-2 | Skip's Slinky, now Connect, [`README.md`](https://github.com/skip-mev/connect/blob/main/README.md) and [`abci/preblock/oracle/README.md`](https://github.com/skip-mev/connect/blob/main/abci/preblock/oracle/README.md) (archived 24 Mar 2025; end of life; business source licence) | Each validator's sidecar reads prices; they ride vote extensions; the proposer injects them in `PrepareProposal`, `ProcessProposal` checks them, and the pre-block handler aggregates them (by default a stake-weighted median) and writes them to state before the block's transactions |
| RP-3 | Pyth, [pull integration on EVM](https://docs.pyth.network/price-feeds/core/use-real-time-data/pull-integration/evm) and [pull updates](https://docs.pyth.network/price-feeds/core/pull-updates) | The application fetches a signed update off chain and submits it (`updatePriceFeeds`, with a fee) before reading the price in the same transaction; `getPriceNoOlderThan` reverts with `StalePrice` past a maximum age. The chain reads only a price some caller put there |
| RP-4 | M. Fowler, [Event Sourcing](https://martinfowler.com/eaaDev/EventSourcing.html) (12 Dec 2005), External Queries and External Updates | A replay that queries an outside source gets today's answer, not the first one, so rebuilt state departs; a gateway records each answer and gives the recorded one on replay, and suppresses outside updates during replay |
| RP-5 | Temporal, [Workflow definition](https://docs.temporal.io/workflow-definition), Deterministic constraints | A workflow is recovered by replaying its code against its history; outside calls go through activities, whose results the history records, so replay reads the stored result |
| RP-6 | M3's and M4's pages (`refusals.md`, option (a); `readings.md`), M2's WR-6 (`worker.md`) | A record kept beside the blocks and read back on replay halts the node when lost; readings entering as their own transactions, held apart, replay from the blocks; `FinalizeBlock` cannot act on the world |

**What they teach.** Every replaying engine reads only what its log recorded (RP-1, RP-4, RP-5). An outside value reaches the replicated step by entering the log first: as a transaction a caller submits before the read (RP-3), as an item the proposer injects (RP-2), or as a recorded answer (RP-4, RP-5). A recorded answer kept apart from the log is lost with its store (RP-6).

## 3. The trade

### Options

| Id | Option | Concretely |
|---|---|---|
| T | **Today's reading** | the observation reads the sensors at the request's index, inside `FinalizeBlock`; the app hash as WP33 has it |
| (a) | **The proposer carries readings (the Slinky shape)** | `PrepareProposal` reads the case's sensors, or gathers vote extensions, and puts the readings in the block ahead of the request; `ProcessProposal` checks their form; the observation reads them |
| (b) | **A journal of reads beside the blocks** | `FinalizeBlock` writes each read to a file before it returns; a replay reads the journal in place of the sensors (M3's option (a)) |
| (c) | **Actuate inside `FinalizeBlock`** | U4's application: the resolution writes and reads one world |
| (d) | **Restart from snapshots only** | the application persists its state at each commit and never replays blocks; a new node takes a snapshot |
| (e) | **Readings as their own transactions (the pull shape)** | a reader beside the node, the sensor side of the worker, submits each reading as a signal before the request; it clears at its index (C-B1.16); the observation reads only readings already held |
| (f) | **The system of record out of the app hash** | the hash covers only what the blocks build; the observation as today |
| (g) | **The reading carried on the request's item (M5's shape; added by M7e)** | `PrepareProposal` runs the block's resolutions on a copy, the batch's signals cleared first, reads the sensors each observation asks, and attaches each reading to the item of the request that reads it; `ProcessProposal` refuses a request lacking one; `FinalizeBlock` reads the attached reading where it would read the sensor, as it reads the estimate's answer (`time.md`, section 4; M6's re-estimate, `fourth-form.md`) |

(f) is part of every option but T and (c): it is necessary and not enough (section 1, layer 2).

### Criteria and weights

| Id | Criterion | Traces to | Weight |
|---|---|---|---|
| 1 | A replay of the blocks alone rebuilds the state | C-B5.16, C-B3.13; M3's, M4's and M7a's proofs | 0.25 |
| 2 | No actuation repeated; W-1 kept | WR-6; C-B1.2, C-B5.14 | 0.15 |
| 3 | The contracts' meaning kept, or least changed | C-B5.34, C-B5.35, C-B1.16; R-15; L-1, readings entering the order before the move, no concern to him (`WP32-decisions.md`, 19:30; the packet's L-1 row) | 0.15 |
| 4 | The reading is fresh at the request | C-B5.35 ("at that index"); the stale test catches the rest (C-B5.14) | 0.10 |
| 5 | Holds with several validators | C-B5.23 (L-3) | 0.10 |
| 6 | Any engine in WP32's trade carries it | `../reuse/recommendation.md`, section 1 | 0.10 |
| 7 | Cost: code, blocks, stores to keep | mission G7 | 0.15 |

The weights sum to 1.00.

### Cells (1 poor to 5 good) and totals: M7b's table, kept as the record

| | T | (a) | (b) | (c) | (d) | (e) | (f) |
|---|---|---|---|---|---|---|---|
| 1 | 1: halts (section 7) | 5: the readings are in the block | 2: only with the journal; lost, the node halts (RP-6) | 2: a replay writes again and its tokens have moved | 2: no replay; a crash between commit and snapshot halts | 5: proved (section 7) | 1: still departs (section 7) |
| 2 | 5 | 5 | 5 | 1: forbidden (WR-6) | 5 | 5 | 5 |
| 3 | 5: as written | 2: C-B5.34's sentence, and a new item the proposer makes, entering without C-B5.29's entry check | 3: as written in the first run, but a store read back, against C-P4.6 and C-B3.17's spirit | 4: undoes W-1, which he yielded, back to C-B5.37 as written | 4: L-2's replay given up, which M3 and M7a lean on | 3: C-B5.34's and C-B5.35's sentence; C-B1.16 already makes a reading reported unasked a signal at its index | 5: as written |
| 4 | 5: at the index | 4: read at the proposal, one block ahead | 5 | 5 | 5 | 3: read before the request is sent; a write between is caught stale by its tokens | 5 |
| 5 | 1: each validator reads apart, and the app hashes part | 3: only the proposer reads; extensions let each read, a height late (RP-1, RP-2) | 1: each validator's journal differs | 1: each validator writes | 1: each reads apart | 4: a reading is a transaction checked at entry for a bound source, the same at every validator | 1: as T |
| 6 | 2: only an engine that never replays (option 4 with no restart) | 3: a sequencer that reads is possible in any engine, but CometBFT's extensions are its own | 3 | 2 | 3 | 5: every engine takes a signal in its log (C-B1.16) | 2 |
| 7 | 5: nothing | 3: sensor reads on the proposer's path delay each block; a check in `ProcessProposal` | 2: a store with its own recovery | 4: U4's application | 2: a snapshot per commit and its restore | 3: a reader beside the node; a reading per request at worst, a block each under the null unless pooled with it; M4's forms | 5: a line |
| **Total** | **3.30** | **3.75** | **2.90** | **2.65** | **3.05** | **4.10** | **3.30** |

### Robustness: M7b's, the record

Method as in the design record's studies (`../../design/trade-studies/oracle.md`, Robustness): a script in scratch, not kept; single-weight sweeps with the others rescaled, on a 0.00001 step, a tie not a lead; 20,000 random weight draws (`random.Random(4)`, `expovariate(1.0)` per criterion, normalised) and 20,000 cell shifts (`random.Random(4)`, `choice((-1, 0, 1))` per cell, clipped to 1 to 5), a tie sharing its draw.

(e) leads (a) by 0.35 at the base weights; T and (f) tie at 3.30.

| Criterion (base) | Where (e) loses the lead |
|---|---|
| 1 (0.25) | below 0.0625, T and (f) lead, tied |
| 2 (0.15), 5 (0.10), 6 (0.10) | nowhere in 0 to 1 |
| 3 (0.15) | above 0.3929, T and (f) lead, tied |
| 4 (0.10) | above 0.3333, (a) leads |
| 7 (0.15) | above 0.3929, T and (f) lead, tied |

- **Random weights:** (e) 69.0%, T 13.6%, (f) 13.6%, (a) 3.0%, (d) 0.8%, (b) 0.0%, (c) 0.0%.
- **Cell shifts:** (e) 79.3%, (a) 19.3%, (f) 0.6%, T 0.5%, (d) 0.3%, (b) 0.0%, (c) 0.0%.
- **One cell alone** never flips it: (e) a point lower anywhere stays at 3.85 or above; (a) a point higher anywhere reaches at most 3.90.

### M7b's recommendation, the record (superseded below)

**(e), readings as their own transactions, with (f).** It adopts the pull shape (RP-3) and event sourcing's rule (RP-4, RP-5): the replicated step reads only what the log carries, and the sensor side of W-1's worker puts it there. It builds nothing new in kind: C-B1.16's signal and M4's reading forms already exist. **The option that came closest, (a), 3.75,** leads only where freshness weighs above 0.3333, and it is the same change of meaning. Neither (a) nor (e) can be taken without him (section 6).

### The re-trade (M7e, 05:16): (g) added, (a) weighed again against M5

Weights and criteria as above. Cells changed from M7b's: (a) on criterion 3, 2 to 4 (M5's clock item already admits an item the proposer makes past entry, so what remains is C-B5.34's sentence, L-1, no concern to him); (e) on criterion 3, 3 to 4, on the same ground; T and (f) on criterion 6, 2 to 4 (engines that replay recorded results keep today's reading: section 5).

| | T | (a) | (b) | (c) | (d) | (e) | (f) | (g) |
|---|---|---|---|---|---|---|---|---|
| 1 | 1 | 5 | 2 | 2 | 2 | 5 | 1 | 5: the readings ride the block |
| 2 | 5 | 5 | 5 | 1 | 5 | 5 | 5 | 5 |
| 3 | 5 | 4: L-1's sentence | 3 | 4 | 4 | 4: L-1's sentence | 5 | 5: no text (section 6) |
| 4 | 5 | 4 | 5 | 5 | 5 | 3 | 5 | 4: read for the index's state, a round before `FinalizeBlock` |
| 5 | 1 | 3 | 1 | 1 | 1 | 4 | 1 | 3: only the proposer reads; `ProcessProposal` checks presence and form, not value (M5's bound) |
| 6 | 4: Temporal and eventsourcing | 3 | 3 | 2 | 3 | 5 | 4 | 4: a step's read recorded with it (RP-4, RP-5) |
| 7 | 5 | 3 | 2 | 4 | 2 | 3 | 5 | 3: each resolution run twice, on M5's and M6's copy; the block waits for its slowest sensor, under `timeout_propose` |
| **Total** | **3.50** | **4.05** | **2.90** | **2.65** | **3.05** | **4.25** | **3.50** | **4.30** |

**Robustness**, by the same method and seed. (g) leads (e) by 0.05.

| Criterion (base) | Where (g) loses the lead |
|---|---|
| 1 (0.25) | at or below 0.0625, T and (f) |
| 2 (0.15) | nowhere; at 1 all but (c) tie |
| 3 (0.15) | below 0.1053, (e) |
| 4 (0.10) | below 0.0526, (e); at or above 0.5, T and (f) |
| 5 (0.10), 6 (0.10) | above 0.1429, (e) |
| 7 (0.15) | above 0.3929, T and (f) |

- **Random weights:** (e) 44.0%, (g) 31.6%, T 12.2%, (f) 12.2%, the rest 0.0%.
- **Cell shifts:** (g) 45.6%, (e) 38.2%, (a) 16.0%, T 0.1%, (f) 0.1%, the rest 0.0%.
- **One cell** flips it to (e): any of (g)'s a point lower, or (e)'s a point higher on 3, 4, 5 or 7.

### The recommendation (M7e)

**(g), the reading carried on the request's item, with (f).** It adopts M5's shape, already designed for the estimate's answer and reused by M6, and event sourcing's rule (RP-4, RP-5): the log records the read the resolution made. It changes no contract's meaning on section 6's reading of C-B5.34, so no text is proposed; the packet item shows (g) and (e) side by side, a default he may overturn (section 8). The lead is thin: (e) is as good on the balance, better with several validators (criterion 5 above 0.1429) and in any engine, and it is proved (section 7). What would reopen it: several validators sharing a rig, or a sensor too slow for `timeout_propose`; then (e), with the text of section 6.

## 4. The mitigation: the reading carried on the request's item (g)

1. **`PrepareProposal`** runs the block's resolutions in order on a copy of the state, each batch's signals cleared first (C-B5.35). Where an observation asks a sensor, it reads it through the adapter (C-B1.3, C-B1.4) and attaches the reading, with its source, procedure, source instant and token (C-B1.5), or cannot be determined where the system of record cannot say (C-B1.10), to that request's item. A reading asked by no resolution is not read.
2. **`ProcessProposal`** refuses a request whose observation lacks its attached reading; it checks form, not value (the one-validator bound, as M5's estimate).
3. **`FinalizeBlock`** reads the attached reading where the observation would read the sensor; the reading enters the state of play beside the resolution's index (C-B1.5), and the conditional write carries its token. A round refused or timed out reads again; only the committed block's reading is read. The adapter's cursor (C-B1.4) moves with the committed block, not the proposal.
4. **Replay** reads the readings from the blocks, and the app hash covers the state of play, never the system of record (f).

**Proved (M7f).** `proofs/replay_g.py` (with `proofs/replay_g_test.py`, 5 passed) builds (g) on C6's worker application: the copy is a fresh application given the committed blocks, and the attachment is an item the proposer puts just before the request, naming its hash and index, which `CheckTx` refuses from the pool. The sensor's cursor (C-B1.4) is each record's token as last committed, in the state the blocks build and the app hash covers; the copy reads from it and names the records changed since, so a round that never commits leaves it where it was, and after a restart it is rebuilt with the committed blocks. Through the node, Fri 01 Jan 2027, 05:31:17 and 05:31:30, the summary lines of `python .../proofs/replay_g.py <sequence>` (the trace holds both runs whole):

```text
sequence gating.worker, option (g): 5 calls, 0 differ
  first run app hash cac11c3db7ef592c, 5 results, 0 ledger entries, the last -
  replay    app hash cac11c3db7ef592c, 5 results, 0 ledger entries, the last -
  results, ledger, app hash: same, same, same
  sensor reads: first run 8 (in PrepareProposal's copies), replay 0
  replay's reads served from attachments 16, missed 0
  readings made for their request's index: 5 of 5
  cursor: 2 records; the replay's the same: True
sequence fishery.fixed, option (g): 10 calls, 0 differ
  first run app hash 589ecda587560cb5, 10 results, 0 ledger entries, the last -
  replay    app hash 589ecda587560cb5, 10 results, 0 ledger entries, the last -
  results, ledger, app hash: same, same, same
  sensor reads: first run 21 (in PrepareProposal's copies), replay 0
  replay's reads served from attachments 53, missed 0
  readings made for their request's index: 10 of 10
  cursor: 3 records; the replay's the same: True
```

**Since WP35-C7 and C7b** (06:33:38 and 06:34:03): `Proposed` checks entry's tag at ProcessProposal and folds its results into the hash; `gating.worker` now reads app hash `206ca674e7b947da` with C6's 2 ledger entries (F-14), `fishery.fixed` `ef44c343f8c0acb2`; every other line as above.

**Since WP35-C7c:** the app hash also covers the nonces the blocks hold, random per submission, so it differs from run to run and each replay compares within its run; the cursor test enters its last call anew, since a committed nonce is spent.

The clauses of section 6 that the harness reaches held as read: each reading was made for its request's index on the state the previous index left, no resolution asked a sensor in `FinalizeBlock`, and the cursor moved only with a committed block (a refused round, in the unit test). Several validators are not exercised. `ProcessProposal` checks the attachment's form and its request's hash; its records, `at` and `changed` are unchecked, as M5's estimate is, so a wrong reading from a proposer goes unnoticed with one validator, the bound WP35's R-10 sets (`work-packages/WP35-scope-of-work.md`). The cursor is hashed and rebuilt exactly, but `FinalizeBlock` does not yet read `changed`, and the "cannot say" path (a token of none, read again in `PrepareProposal`, C-B1.10) is not exercised. "0 sensor reads on replay" is structural: the handshake never calls `PrepareProposal`, where reads are counted. What the proof asserts is that every replay read was served from an attachment and none missed.

### 4.2 (e), M7b's design, the runner-up

1. **The reader.** The custodian binds, beside the node, a reader for each system of record its sensors read: the sensor side of the worker. Before a request goes in, and whenever the system of record reports a change (C-B1.4's cursor), it reads the records its sensors name and submits the reading as its own transaction: its source, procedure, source instant, and each record with its value and token (C-B1.5).
2. **Entry.** `CheckTx` refuses a reading from an unbound source (C-B1.16, C-B5.29). A reading takes no request's place: it is a signal.
3. **The batch.** A reading never closes a batch (C-B5.31). Pooled with the request it precedes, it clears first in the same block (C-B5.32's signals first).
4. **At its index** (`FinalizeBlock`) the reading is held in the state of play under its sensor (C-B5.34, C-P1.9), with its token; the state the app hash covers holds it. The system of record is never in that state (f).
5. **The resolution** reads the readings held, as the state the previous index left (null) or the batch's signals left; it asks no sensor. The conditional write carries the held reading's tokens, so a change between the reading and the actuation makes the write mismatch and the move stale (C-B1.2, C-B5.14): freshness costs stale moves, never a wrong write.
6. **Replay** reads the readings from the blocks and rebuilds every held reading, fact and app hash. Several validators see the same transactions.

**G-Y1, new (traded under 02:22): a reading older than the request.** (i) Accept it, the stale test guarding the write (above). (ii) The reader also reports each change (C-B1.4), so the reading held is as fresh as the system of record's notice. (iii) Add (a) on top: the proposer reads again in `PrepareProposal`. (iv) A game's guard reads the reading's source instant against the request's (C-B5.28) and refuses one too old (RP-3's maximum age). **Chosen (i) with (ii)**, and (iv) left to any game that wants it, with no text. **The remainder:** a move with nothing to write is decided on the reading it was given, and no stale test catches a later change. Under (g) the window is the round between the proposal's read and the block; under (e), from the reading's submission to the request's index.

**G-Y2, new: the app hash covers the system of record (layer 1).** U4's hash (`app/fishery_app.py`) is right where the world is written in `FinalizeBlock`; the fault is in U5b's `app/worker_app.py` and C6's `GameWorkerApp`, which inherit it while the worker writes the world outside. Reported to the PM, to be fixed forward (C7, item 4); this page's proof leaves the world out of the hash by holding only readings in it.

## 5. Does the finding tell the engines apart?

**Yes, by how an engine replays; it moves no cell of WP32's trade.** The finding belongs to engines that replay their inputs, running the resolutions again: CometBFT's handshake replays transactions through `FinalizeBlock` (RP-1), and so would a build that replays commands. Engines that replay recorded results keep C-B5.34 as written: Temporal records an activity's result and its replay reads the stored result (RP-5), and the eventsourcing library replays events, not commands (`../reuse/event-sourcing-workflow.md`, the family; RP-4). A build that never replays (C-P4.6 as written) never departs, and rebuilds nothing after a restart (C-B5.16).

**WP32's ranking stands**, on its own record: CometBFT's one cost here is L-1, readings entering the order before the move (C-B5.34, C-B5.35), which he called no concern (`WP32-decisions.md`, Thu 31 Dec 2026, 19:30; the packet's L-1 row). Under (g) even that cost falls, since the reading is the resolution's own read, recorded in the block as Temporal records an activity's result. M7b's correction of WP32's row is withdrawn.

## 6. The contracts' meaning

**(g) changes no contract's meaning.** Clause by clause, on M5's reading of the estimate's answer ("taken in the resolution that asks", C-B5.34):

- **C-B5.34**, "each request's observation still reads the sensors at its own index": the read is made for that index, on the state the previous index left, and read by that resolution only. It is made a round before `FinalizeBlock`, as the estimate's answer is.
- **C-B5.35**: the copy clears the batch's signals first; under the batch's state each request's observation reads once, after them.
- **C-B1.5**, "beside the index of the resolution that read it": the reading enters at that resolution's index, with the sensor's own time.
- **C-B1.3, C-B1.4**: the read is the adapter's observation as today; a "cannot say" is re-read in `PrepareProposal`, and the cursor moves with the committed block.

One reading is for his sight, with no text: "at its own index" is read as "made for that index", up to a round earlier in time. C-B1.5 grounds it: the reading enters beside the resolution's index, "which is a different time", so an index is a position in the sequence, not an instant. This extends M5's reading from "taken in the resolution that asks" to a clause that names the index. The pick turns on it: read strictly, (g) needs C-B5.34 text as well, its criterion 3 falls to 4 (total 4.15), and (e) leads.

**If he prefers (e)**, it needs text (R-15), L-1's shape, which he called no concern at 19:30:

- **C-B5.34.** In place of "Each request's observation still reads the sensors at its own index." read: "Each request's observation reads the readings held at its own index, each carried by a signal before it (C-B1.16); it asks no sensor, so that the sequence carries every reading."
- **C-B5.35.** In place of "its observation reads the sensors at that index, after its batch's signals have cleared" read "its observation reads the readings held at that index, after its batch's signals have cleared (C-B5.34)"; in place of "each request's observation reads the sensors once, when those signals have cleared" read "each request's observation reads the readings held once those signals have cleared".
- **C-B1.16.** After its first sentence add: "A resolution asks no sensor: every reading reaches the state of play as such a signal, reported by the sensor or by a reader the custodian binds beside the base."
- **C-B1.5.** In place of "It enters the state of play beside the index of the resolution that read it" read "It enters the state of play beside the index of the signal that carried it". Its test lines stand.

## 7. The proof

Test first: `proofs/replay_test.py` was collected at 04:36 with no module and failed; then `proofs/replay_app.py`. `Recorded` is C6's `GameWorkerApp` whose world holds only the readings the blocks carry; `Reader` and `Sensing` put a reading before each request; `Unhashed` and `unhashed` give today's failure with layer 1 removed, the replay on a fresh world or on the world as the first run left it. Six tests: two without the node (a reading's entry and batch; the observation reads only readings carried, not a write in the system of record), and for each of `gating.worker` and `fishery.fixed`, today's replay halting with and without layer 1, and (e)'s replay the same.

```text
$ uv run --frozen --with grpcio-tools==1.86.1 --with grpcio==1.86.1 --with protobuf==7.37.1 --with websockets==17.4 \
    pytest notes/mission-3/research/mitigations/proofs/replay_test.py -q
Fri Jan  1 05:18:34 EST 2027
......                                                                   [100%]
6 passed in 145.46s (0:02:25)
```

`python notes/mission-3/research/mitigations/proofs/replay_app.py gating.worker` (the same `uv run --with` line), 04:38:43, pasted whole but for the panics' full hashes, cut at "Got", and (e)'s table:

```text
2027-01-01T09:38:43+00:00 | sequence gating.worker

today, as C6 ran it:
  first run app hash 0f7ea7daf16325f4, 5 results, 0 ledger entries, the last -
  replay    app hash 094bebf9dc59ffc2, 2 results, 0 ledger entries, the last -
  the node halts at sequence index 4 of 10: panic: block.AppHash does not match AppHash after replay. Got ...
  results, ledger, app hash: DIFFER, same, DIFFER
  replay agrees: False

today, the world out of the app hash, the replay on a fresh world:
  first run app hash 50e190645bbe83bb, 5 results, 0 ledger entries, the last -
  replay    app hash d1043b77e2dde38d, 4 results, 1 ledger entries, the last d67ae5aa924ca3ce
  the node halts at sequence index 7 of 10: panic: block.AppHash does not match AppHash after replay. Got ...
  results, ledger, app hash: DIFFER, DIFFER, DIFFER
  replay agrees: False
  first divergence (request, first run, replay): (4, ['admitted', [], 'queued', 3, None], ['refused', [[['not admissible'], ['any_bid']]], None, 3, None])

the same, the replay meeting the world as left:
  first run app hash 50e190645bbe83bb, 5 results, 0 ledger entries, the last -
  replay    app hash 794b30a1e20e2365, 2 results, 1 ledger entries, the last 5a0df906a192f6df
  the node halts at sequence index 3 of 10: panic: block.AppHash does not match AppHash after replay. Got ...
  results, ledger, app hash: DIFFER, DIFFER, DIFFER
  replay agrees: False
  first divergence (request, first run, replay): (2, ['admitted', [], 'queued', 1, None], ['refused', [[['not admissible'], ['has_bid_ana']]], None, 1, None])

option (e), readings as their own transactions:
[(e)'s table, nine lines, cut by M7e: five calls, each same; 5 calls, 0 differ]
a fresh application given the node's stored blocks:
  first run app hash e86a55aa6fbcc38b, 5 results, 0 ledger entries, the last -
  replay    app hash e86a55aa6fbcc38b, 5 results, 0 ledger entries, the last -
  results, ledger, app hash: same, same, same
  replay agrees: True
exit status 0
```

The fishery, 04:39:42 (the trace holds the run whole): as C6 ran it, halted at index 3 of 18; with the world out of the hash, first divergence at request 2 (gauges 52.00 against 40.00), halted at index 13 of 18; meeting the world as left, request 2 refused *under_quota*, halted at index 3 of 18. Under (e): 10 calls, 0 differ, first run and replay app hash `384302db79bccb73`, results, ledger and app hash the same, exit status 0.

**(g)'s proof is M7f's**, a unit of its own: this proof shows the two layers and (e). **What it shows.** Layer 1 alone gives C6's halt; removing it exposes layer 2 on both games; (e) removes both, the settled lines stay the base's, and the blocks alone rebuild the state. Each reading took a block of its own here, as the harness commits each transaction before the next (blocks 2, 5, 8...). **What it does not show.** `spec/`'s observation stamps a fact with its own resolution's instant, not the reading's source instant (C-B1.16), and reads the world through its sensors, so the proof holds the readings in the run's world; several validators; G-Y1's window.

## 8. The clauses touched, phase 4, and the packet item

Read, not edited: C-B5.34, C-B5.35, C-B1.5, C-B1.3, C-B1.4 ((g)'s reading, section 6); C-B1.16 ((e)'s text, section 6); C-B5.16, C-B3.13, C-P4.6, C-B3.17 (replay); C-B1.2, C-B1.10, C-B5.14, C-B5.28, C-B5.29, C-B5.31, C-B5.32 (entry, the batch and the window); C-P1.9, C-B1.12 (held readings); C-B5.23 (validators).

**What `spec/` must build at phase 4** (untouched now), for (g): (1) the resolution's observation reads an attached reading where the engine gives one, as the estimate reads an attached answer (M5's item); (2) the reading carries its records' tokens, and the conditional write carries them; (3) the fact keeps the reading's source instant; (4) the engine's application hashes the state of play and never the system of record (G-Y2). If he keeps today's reading, the worker path runs without replay, as the closure table's stand-in row has it.

**The packet item** (its number the PM's). **No text proposed; a default he may overturn**, shown with both options side by side and no lean (the ACE, 05:22).

> **What a request's observation reads, under W-1.** Today's reading: each request's observation reads the sensors at its own index (C-B5.34, C-B5.35). Through the worker a replay from the blocks halts the node (WP35-C6, M7b). First, the app hash covered the system of record (G-Y2, a harness fault): `0f7ea7da...` against `094bebf9...`, halting at index 4 of 10. With that removed, a request that reads what the worker wrote departs: `close` admitted, then refused, halting at index 7 of 10 (the fishery: gauges 52.00 against 40.00, halting at index 13 of 18). Two options, side by side, within noise of each other: (g) 4.30 and (e) 4.25; (e) leads in 44.0% of weight draws, (g) in 31.6%. (g) reads the sensors for that index in `PrepareProposal` and carries the reading on the request's item, as M5 carries the estimate's answer. It keeps the contract's text, on the reading of "at its own index" as "made for that index", up to a round earlier; read strictly, (g) needs C-B5.34 text as well, and (e) leads, 4.25 to 4.15. Its proof is M7f's. (e), readings as their own signals, needs text (section 6), L-1's shape, which he called no concern (`WP32-decisions.md`, 19:30); both games replayed to one app hash under it (`e86a55aa...`, `384302db...`). (g) is the working default until he rules. The finding belongs to engines that replay their inputs; WP32's ranking stands on L-1.
