# Replay through the actuator worker: readings as their own signals (C6's finding 1)

WP35's mitigation page for replay through the actuator worker (unit M7b; `work-packages/WP35-scope-of-work.md`, D-5, G3; R-5 to R-8, R-12). Written on Fri 01 Jan 2027 from 04:34 (`TZ=America/New_York date`). The proof imports WP33's harness, C1's coverage harness and C6's driver, and edits none of them (section 7). Only the cached CometBFT v0.38.17 ran, on 127.0.0.1, with one validator, each node started and stopped by its own PID. No contract is edited (R-8): the text proposed for him is in section 6. The unit's trace is `work-packages/WP35-M7b-trace.md`.

## 1. The gap, in two layers

C6 (`../reuse/roundtrip/coverage/c6.py`, path `worker`) plays a sequence through U5b's worker, then gives a fresh application the node's stored blocks. The node halts: on the call for bids (`gating.worker`) at sequence index 4 of 10, the first run's app hash `0f7ea7da...` against the replay's `094bebf9...`; on the fishery (`fishery.fixed`) at index 3 of 18. Without the worker both replay the same. C6's fresh review, and this unit's runs, find two layers:

- **Layer 1: the app hash covers the system of record.** WP33's `FisheryApp.app_hash` hashes `run.world`, the emulated world the worker writes outside the blocks. The replaying application starts from a fresh world, so the hash fails at the block of the first receipt after a write changed the world (index 3 on the call for bids, the receipt of `bid ana 5`), before any request reads that write. This is the halt C6 recorded.
- **Layer 2: the observation reads the sensors at the request's index.** With the world left out of the hash, the replay still departs, at the first request whose observation reads what the worker wrote. On the call for bids, `close` (its guard *MUST any_bid*) is admitted in the first run and refused *not admissible* in the replay, and the node halts at index 7 of 10. On the fishery the second request's gauges read 52.00 in the first run and 40.00 in the replay (the regrowth was the worker's), and the node halts at index 13 of 18. A replay that meets the system of record as the first run left it, as a real restart would, departs earlier: `bid ana 5` is refused as *has_bid_ana* already holds (section 7).

So layer 1 is a harness fault that hides layer 2, and layer 2 is the contract's: C-B5.34 ("each request's observation still reads the sensors at its own index") and C-B5.35 ("its observation reads the sensors at that index") have every resolution read the live world, while W-1 writes that world beside the chain. A replayed `FinalizeBlock` then reads a world the first never read. Nothing else in C6's worker application departs: with both layers removed the replay gives the same results and app hash (section 7). WP32's record already named the change of meaning this needs (`../reuse/blockchain.md`, CometBFT, Would change: "an observation no longer reads the sensors at the request's index").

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

(f) is part of every option but T and (c): it is necessary and not enough (section 1, layer 2).

### Criteria and weights

| Id | Criterion | Traces to | Weight |
|---|---|---|---|
| 1 | A replay of the blocks alone rebuilds the state | C-B5.16, C-B3.13; M3's, M4's and M7a's proofs | 0.25 |
| 2 | No actuation repeated; W-1 kept | WR-6; C-B1.2, C-B5.14 | 0.15 |
| 3 | The contracts' meaning kept, or least changed | C-B5.34, C-B5.35, C-B1.16; R-15 | 0.15 |
| 4 | The reading is fresh at the request | C-B5.35 ("at that index"); the stale test catches the rest (C-B5.14) | 0.10 |
| 5 | Holds with several validators | C-B5.23 (L-3) | 0.10 |
| 6 | Any engine in WP32's trade carries it | `../reuse/recommendation.md`, section 1 | 0.10 |
| 7 | Cost: code, blocks, stores to keep | mission G7 | 0.15 |

The weights sum to 1.00.

### Cells (1 poor to 5 good) and totals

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

### Robustness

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
- T leads only where replay weighs under 0.0625, that is where a halted node is accepted; the record keeps its total, but a halt is not a state the rig may run in (C-B5.16).

### The recommendation

**(e), readings as their own transactions, with (f).** It adopts the pull shape (RP-3) and event sourcing's rule (RP-4, RP-5): the replicated step reads only what the log carries, and the sensor side of W-1's worker puts it there. It builds nothing new in kind: C-B1.16's signal and M4's reading forms already exist. **The option that came closest, (a), 3.75,** leads only where freshness weighs above 0.3333, and it is the same change of meaning. Neither (a) nor (e) can be taken without him (section 6).

## 4. The mitigation: the observation reads what the sequence carries

1. **The reader.** The custodian binds, beside the node, a reader for each system of record its sensors read: the sensor side of the worker. Before a request goes in, and whenever the system of record reports a change (C-B1.4's cursor), it reads the records its sensors name and submits the reading as its own transaction: its source, procedure, source instant, and each record with its value and token (C-B1.5).
2. **Entry.** `CheckTx` refuses a reading from an unbound source (C-B1.16, C-B5.29). A reading takes no request's place: it is a signal.
3. **The batch.** A reading never closes a batch (C-B5.31). Pooled with the request it precedes, it clears first in the same block (C-B5.32's signals first).
4. **At its index** (`FinalizeBlock`) the reading is held in the state of play under its sensor (C-B5.34, C-P1.9), with its token; the state the app hash covers holds it. The system of record is never in that state (f).
5. **The resolution** reads the readings held, as the state the previous index left (null) or the batch's signals left; it asks no sensor. The conditional write carries the held reading's tokens, so a change between the reading and the actuation makes the write mismatch and the move stale (C-B1.2, C-B5.14): freshness costs stale moves, never a wrong write.
6. **Replay** reads the readings from the blocks and rebuilds every held reading, fact and app hash. Several validators see the same transactions.

**G-Y1, new (traded under 02:22): a reading older than the request.** (i) Accept it, the stale test guarding the write (above). (ii) The reader also reports each change (C-B1.4), so the reading held is as fresh as the system of record's notice. (iii) Add (a) on top: the proposer reads again in `PrepareProposal`. (iv) A game's guard reads the reading's source instant against the request's (C-B5.28) and refuses one too old (RP-3's maximum age). **Chosen (i) with (ii)**, and (iv) left to any game that wants it, with no text.

**G-Y2, new: the app hash covers the system of record (layer 1).** A WP33 harness fault (`app/fishery_app.py`, `app_hash`), reported to the PM to be fixed forward in WP33, as G-R1 was; this page's proof leaves the world out of the hash by holding only readings in it.

## 5. Does the finding tell the engines apart?

**No.** Layer 2 comes from the contract, not from CometBFT: an observation that reads the live world at resolution, with W-1's writes landing beside the replicated step, departs under any recovery that runs the resolutions again from a log. Each option in WP32's trade meets it the same way:

- **1, CometBFT:** the handshake replays transactions through `FinalizeBlock` (RP-1); proved here.
- **2, Temporal:** a workflow is replayed against its history, and an outside read must be an activity whose result the history records (RP-5). The reading enters the log, as under (e); the engine makes it the rule.
- **3, the eventsourcing library:** state is rebuilt from the stored events (`../reuse/event-sourcing-workflow.md`, the family), so the reading must be recorded in an event to rebuild the facts (RP-4's gateway).
- **4, build:** a base that never replays (C-P4.6 as written) never departs, but restarts with nothing rebuilt (C-B5.16's cannot be determined); one that replays departs as CometBFT does.

So every option needs the reading in its log before the resolution that reads it, and the change of meaning is the same under all four. WP32's row "Low-level defaults revised" lists readings entering the order under option 1 only; the evidence says it belongs to every option that replays. That corrects a row and moves no cell: Temporal's history does the recording for it, but its loss, no one sequence across cases, is untouched. **WP32's ranking stands**, and the call to adopt with it; the trade is not weighed again.

## 6. The contracts' meaning

(a) and (e) both change what an observation reads. **Proposed text, for his review (R-15); not merged.**

- **C-B5.34.** In place of "Each request's observation still reads the sensors at its own index." read: "Each request's observation reads the readings held at its own index, each carried by a signal before it (C-B1.16); it asks no sensor, so that the sequence carries every value a resolution reads."
- **C-B5.35.** In place of "its observation reads the sensors at that index, after its batch's signals have cleared" read "its observation reads the readings held at that index, after its batch's signals have cleared (C-B5.34)"; in place of "each request's observation reads the sensors once, when those signals have cleared" read "each request's observation reads the readings held once those signals have cleared".
- **C-B1.16.** After its first sentence add: "A resolution asks no sensor: every reading reaches the state of play as such a signal, reported by the sensor or by a reader the custodian binds beside the base."
- **C-B1.5.** In place of "It enters the state of play beside the index of the resolution that read it" read "It enters the state of play beside the index of the signal that carried it". Its test lines stand.

Under (a) the same first two sentences would read "carried ahead of it in its batch", and C-B5.29 would need an item the base enters past entry, as at a job's bound.

**The packet item, for him** (its number the PM's):

> **What a request's observation reads, under W-1.** Does a request's observation read the sensors at its own index, or only readings the sequence already carries? (a) The sensors at its index, as written today; (b) readings entered as their own signals before the request (C-B1.16), the text above; (c) readings the proposer reads and carries in the block ahead of the request. Evidence (WP35-C6, M7b): through the worker a replay from the blocks halts the node. First, the app hash covered the system of record (a harness fault, G-Y2): `0f7ea7da...` against `094bebf9...` at index 4 of 10. With that removed, a request that reads what the worker wrote departs: `close` admitted, then refused, halting at index 7 of 10 (the fishery: gauges 52.00 against 40.00, index 13 of 18). Under (b) both games replay to the same app hash (`e86a55aa...`, `384302db...`). Whether it tells the engines apart: no; every replaying engine needs the reading in its log.

## 7. The proof

Test first: `proofs/replay_test.py` was collected at 04:36 with no module and failed; then `proofs/replay_app.py`. `Recorded` is C6's `GameWorkerApp` whose world holds only the readings the blocks carry; `Reader` and `Sensing` put a reading before each request; `Unhashed` and `unhashed` give today's failure with layer 1 removed, the replay on a fresh world or on the world as the first run left it. Six tests: two without the node (a reading's entry and batch; the observation reads only readings carried, not a write in the system of record), and for each of `gating.worker` and `fishery.fixed`, today's replay halting with and without layer 1, and (e)'s replay the same.

```text
$ uv run --frozen --with grpcio-tools==1.86.1 --with grpcio==1.86.1 --with protobuf==7.37.1 --with websockets==17.4 \
    pytest notes/mission-3/research/mitigations/proofs/replay_test.py -q
Fri Jan  1 04:41:29 EST 2027
......                                                                   [100%]
6 passed in 145.72s (0:02:25)
```

`python notes/mission-3/research/mitigations/proofs/replay_app.py gating.worker` (the same `uv run --with` line), 04:38:43, pasted whole but for the panics' full hashes, cut at "Got":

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
call                        | base (spec/)                             | reply   | settled through the worker
                            | decision  refused by   move      n gauges | move    | decision  refused by   move      n gauges |
cy: call                    | admitted  -            applied   0      - | queued  | admitted  -            applied   0      - | same    block 3, receipt 4
ana: bid ana 5              | admitted  -            applied   1      - | queued  | admitted  -            applied   1      - | same    block 6, receipt 7
bo: bid bo 4                | admitted  -            applied   2      - | queued  | admitted  -            applied   2      - | same    block 9, receipt 10
cy: close                   | admitted  -            applied   3      - | queued  | admitted  -            applied   3      - | same    block 12, receipt 13
cy: award                   | admitted  -            applied   4      - | queued  | admitted  -            applied   4      - | same    block 15, receipt 16

5 calls, 0 differ
a fresh application given the node's stored blocks:
  first run app hash e86a55aa6fbcc38b, 5 results, 0 ledger entries, the last -
  replay    app hash e86a55aa6fbcc38b, 5 results, 0 ledger entries, the last -
  results, ledger, app hash: same, same, same
  replay agrees: True
exit status 0
```

The fishery, 04:39:42 (the trace holds the run whole): as C6 ran it, halted at index 3 of 18; with the world out of the hash, first divergence at request 2 (gauges 52.00 against 40.00), halted at index 13 of 18; meeting the world as left, request 2 refused *under_quota*, halted at index 3 of 18. Under (e): 10 calls, 0 differ, first run and replay app hash `384302db79bccb73`, results, ledger and app hash the same, exit status 0.

**What it shows.** Layer 1 alone gives C6's halt; removing it exposes layer 2 on both games; (e) removes both, the settled lines stay the base's, and the blocks alone rebuild the state. Each reading took a block of its own here, as the harness commits each transaction before the next (blocks 2, 5, 8...). **What it does not show.** `spec/`'s observation stamps a fact with its own resolution's instant, not the reading's source instant (C-B1.16), and reads the world through its sensors, so the proof holds the readings in the run's world; several validators; G-Y1's window.

## 8. The clauses touched, and phase 4

Read, not edited: C-B5.34, C-B5.35, C-B1.16, C-B1.5 (proposed text, section 6); C-B5.16, C-B3.13, C-P4.6, C-B3.17 (replay); C-B1.2, C-B1.4, C-B5.14, C-B5.28, C-B5.29, C-B5.31, C-B5.32 (the reader, entry and the window); C-P1.9, C-B1.12 (held readings); C-B5.23 (validators).

**What `spec/` must build at phase 4** (untouched now): (1) the resolution's observation reads the readings held in the state of play, never a sensor; `binding.observation` becomes the reader's, beside the base; (2) a reading signal with its records' tokens, cleared at its index through the observation update, the fact keeping the reading's source instant (C-B1.16); (3) the conditional write carries the held reading's token; (4) the engine's application hashes the state of play and never the system of record (G-Y2). If he keeps today's reading, the worker path runs without replay, as the closure table's stand-in row has it.
