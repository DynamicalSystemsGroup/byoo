# Refusals and the chain: F-4 and F-6 (L-6)

WP35's mitigation page for F-4 and F-6 (unit M3; `work-packages/WP35-scope-of-work.md`, D-5, G3; R-5 to R-8, R-12), one heading for each gap. Written on Fri 01 Jan 2027 from 02:39 (`TZ=America/New_York date`). The proof ran on WP33's harness, imported and not edited (section 5). No contract is edited (R-8). The unit's trace is `work-packages/WP35-M3-trace.md`.

## 1. The gaps

**F-4** (`../reuse/roundtrip/findings.md`). A request refused at entry takes no index on the node, as C-B5.29 says, but `spec/` resolves it and gives it an $n$. The fixed sequence holds no such call.

**F-6, L-6.** The refusal's link moves the head of the chain of no case (C-B3.8). That head lives in the application's memory, outside the state the app hash covers, because `CheckTx` is not replayed: a replay runs only `FinalizeBlock` and `Commit` for each stored block. WP33's `tests/test_gaps.py` (L-6) stops the node, restarts it on its stored blocks with a fresh application, and gets the same app hash with the head back at its start. The link is lost. It is worse than a lost head. Once a refusal has moved a head, the next sequenced entry in that chain links to the refusal's entry. A replay writes that entry with a different predecessor, so an entry the pipeline is sent again (C-B3.13) would not be the entry as first written.

**The held request refused at its bound** (C-P4.11, C-B5.30) also takes no index, and C-B3.8 links it in its case's chain where the rig holds the case. So does a move that *settle first* holds until the bound, whose entries are written "when the base records them" (C-B3.8, C-B5.35). M5's page (`time.md`, section 4, item 4) already carries the expired request in the block its clock item heads. This page uses the same path for every event that takes no index.

**Two new gaps** (the standing rule of 02:22):

- **G-R1. WP33's `CheckTx` refuses a case not held at entry.** It runs the whole of `spec/`'s intake, so a request naming a case the rig does not hold gets code 4 and no index. C-B5.7 and C-B5.29 leave that check out of entry: such a request passes entry and is refused at its index, which it keeps. This unit's run found it (`refusals_test.py`, second test). It is traded in section 7.
- **G-R2. The credential is in the stored transaction.** On CometBFT a request's bytes are kept in the block as they were sent. A request that carries its credential would put the credential in every replica's block store, against C-B4.4 ("never held after the call") and C-B5.29 ("the credential is dropped there"). WP33's requests carry none: the application fills in a fixed value. This is identity's concern, not refusals', so it is placed in a WP35-M7 unit of its own, with three options named. (i) The adapter identifies the caller and submits a transaction that carries only the actor and roles, so identification runs before the node. (ii) `PrepareProposal` strips the credential; the mempool removes committed transactions by their hash, so the application would then have to track the originals. (iii) A credential that is used once and whose exposure is harmless. This page's records carry no credential (section 4).

## 2. The prior art

Each source was read on Fri 01 Jan 2027, between 02:40 and 02:47.

| # | Source | What it shows |
|---|---|---|
| P-1 | CometBFT v0.38.17, [`spec/abci/abci++_app_requirements.md`](https://github.com/cometbft/cometbft/blob/v0.38.17/spec/abci/abci++_app_requirements.md), sections "Mempool Connection", "Crash Recovery", "Consensus Connection Requirements", "Taking Snapshots" | `CheckTx` is a weak filter with a state of its own, reset to the committed state at every `Commit`. On restart the node asks `Info` for the application's last height and replays `FinalizeBlock` for the stored blocks after it, halting if the results differ. New state depends only on the previous state and the decided block. A snapshot carries the application's state |
| P-2 | CometBFT v0.38.17, [`spec/abci/abci++_methods.md`](https://github.com/cometbft/cometbft/blob/v0.38.17/spec/abci/abci++_methods.md), `PrepareProposal`, `CheckTx`, `Info` | The application may add transactions to its proposal, and CometBFT "will not add the transaction to the mempool". `PrepareProposal` may be non-deterministic. A transaction with a non-zero `CheckTx` code is kept out of the mempool and out of blocks |
| P-3 | Cosmos SDK v0.50.13, [`docs/docs/learn/advanced/00-baseapp.md`](https://github.com/cosmos/cosmos-sdk/blob/v0.50.13/docs/docs/learn/advanced/00-baseapp.md) and [`01-tx-lifecycle.md`](https://github.com/cosmos/cosmos-sdk/blob/v0.50.13/docs/docs/learn/beginner/01-tx-lifecycle.md) | What `CheckTx` writes goes to `checkState`, which is never committed and is reset at `Commit`, so a transaction failing `CheckTx` leaves no trace. A transaction whose messages fail in `FinalizeBlock` keeps its ante handler's changes, so the failure leaves its mark in the committed state |
| P-4 | Hyperledger Fabric, [transaction flow](https://hyperledger-fabric.readthedocs.io/en/latest/txflow.html), "Transaction is validated and committed" | Blocks carry invalid transactions, each tagged valid or invalid; only valid ones change the world state. The rejection is part of the replicated record |
| P-5 | etcd's raft library, [`README.md`](https://github.com/etcd-io/raft/blob/main/README.md), "Usage" | Entries and hard state are written to stable storage before any message that depends on them is sent: persist, then reply |
| P-6 | WP35-M5's page, `time.md` (this folder, `3974647d8`) | The proposer puts items first in the block (the clock item, an expired held request); a wake item makes a block when nothing is pooled; `FinalizeBlock` reads no clock |

**What they teach.** What `CheckTx` changes is thrown away by design (P-1, P-3), and that is where F-6 comes from. A ledger that must keep a rejection carries it in a block, marked, changing nothing else (P-4) or only what the rejection itself costs (P-3). The proposer may add such an item itself (P-2, P-6). A reply that promises a record follows a durable local write (P-5).

## 3. The options

| Option | What it is | C-B5.29 (at once, no index) | Replay (C-B5.16, C-B3.13) | C-B4.4 | Cost |
|---|---|---|---|---|---|
| (a) The rig's own store beside the blocks (F-6's first branch) | `CheckTx` writes the refusal's entry and the height it follows to a store, and a replay reads them back between blocks | yes | only with the store. If the heads are outside the app hash, a lost store makes a replay write other links. If they are inside it, a lost store gives an app hash the stored blocks do not carry, and the node halts (P-1); a snapshot lacks them | yes | a store with its own recovery; the chain's record split between the store and the blocks |
| (b) A refusal record carried by the next block, written first to the rig's file | `CheckTx` appends a record to a file and flushes it, then replies; `PrepareProposal` puts the records first in the next block; `FinalizeBlock` links them, with no index; the heads are in the app hash | yes; the link is fixed at the next block | yes, from the blocks alone; the file covers only the moments before a block | yes: the record holds no credential | 144 lines in the proof (`proofs/refusals_app.py`); a block for each refusal when nothing else is pooled (the wake) |
| (c) Revising C-B3.8's refusal link (his, R-15) | for example, events that take no index are linked in no chain | yes | nothing to rebuild | yes | C-B3.9 no longer covers refusals; reverses part of what he approved in his eighth sitting (18:23), as L-6 says |
| (d) Admit at `CheckTx` and refuse in `FinalizeBlock` (P-3, P-4) | the refused request itself enters the block, tagged refused, with no index | no: the reply waits for the commit | yes | no: a refused request's bytes too (and G-R2) | least code; junk and unbound signals fill blocks (F-2's second revisit trigger) |
| (e) (b) without the file | as (b), with the record held in memory until a block carries it | yes | a crash between the reply and the block loses a refusal that was replied to, a silent drop (C-B3.13) | yes | (b) less a few lines |

(a) keeps the record in two places, and it fails in a way that either forks the links or halts the node. (c) is his and not needed. (d) fails C-B4.4 and C-B5.29. (e) leaves a silent drop.

**Chosen: (b).** It adopts the engine's own extension point (P-2) and the pattern of carrying a rejection in the replicated record (P-4), and it adds the persist-then-reply order (P-5) for the moments before a block. It wraps rather than builds: the one new item rides M5's path (P-6).

## 4. The mitigation: the refusal record

**What is written, where and when.**

1. *At entry* (`CheckTx`, on a new transaction and never on a recheck), a request refused by intake's form or by identification, a request refused as late (C-P4.9), or a signal refused at entry gets a *refusal record*. The record holds its number $r$ (the next after the last written), its kinds, its two instants (the arrival from the custodian's clock, as M5 reads it; the source instant, or the arrival where the request has none: C-B5.28), and the case it names where its chain is that case's (C-B3.8). It holds no actor where identification failed, and never the credential or any digest of the request (C-B4.4). The record is appended to the rig's file and flushed to disk. Only then is the reply sent, at once, with its refusal's kind (C-B5.29). If nothing is pooled, the wake is called (M5's timer, or the application itself off its server thread).
2. *In the next block* (`PrepareProposal`), after M5's clock item: every record not yet carried, in order of $r$, with M5's expired held requests and any entries written at a *settle first* bound, in order of their instants. Then the batch, as the batch rule closes it.
3. *At the block* (`FinalizeBlock`): each record is linked in its chain (the chain of no case for intake's form, identification and signals; the case's chain for a late request, or a held request at its bound, where the rig holds the case). Its entry is handed to the pipeline from that chain's head, and the head moves (C-B3.8, C-B5.33). It takes no sequence index, uses no counter, spends no identity and changes no state but that head (C-B5.29, C-B5.30). The heads, and the last $r$ carried, are in the state the app hash covers.

**`ProcessProposal`** accepts records only at the head of the block, numbered on from the last carried, each equal to the one the rig's file holds. A record can never enter through the mempool, since `CheckTx` refuses the form. With one validator the file is the proposer's own, so the check holds. A validator lacking the file would reject every block that carries a record, so with several validators the check must be dropped or cut to the record's form alone, as with M5's arrivals. This is the one-validator bound (the scope's non-goal).

**How a replay or a restart rebuilds the head.** The node's handshake replays the stored blocks through `FinalizeBlock` (P-1). Every record is in them, so each head is rebuilt as the positions are, from what the rig holds (C-B5.16), and the links of every later entry come out as first written, so a retry resends the same bytes (C-B3.13). Because the app hash covers the heads, a head that came out differently would not match the app hash the next stored block carries, and the node halts rather than forking a chain. A record the file holds above the last $r$ carried was replied to but not yet carried: the next proposal carries it, and the wake is called on start if any is pending. Lines at or below the last $r$ carried are redundant and may be trimmed at each commit. The file is pending work, like the pool (C-B5.30), and not a log store. Rebuilding state by replaying the blocks is L-2, which is of no concern to him (19:30; `../../design/whole-design-review.md`).

**What the ledger's chain check reads.** C-B3.9 is unchanged: it checks the entries handed to the pipeline, one chain at a time. Two things are new. Every link's input is now in a block, so a custodian can rebuild a chain's entries from the blocks and compare them with the pipeline's; the proof does exactly this. And the head in the committed state at a height is a hash the custodian can read and pass as C-B3.9's optional anchor. The base stores no anchor.

**F-4's `spec/` departure.** `spec/` is untouched. At phase 4 the base splits entry from resolution, as the design record's sequencing says (`../../design/sequencing.md`, section 9, item 1). Entry runs intake's form without the check of whether the case is held, then identification. A refusal there yields a refusal record and no $n$ or index. Whether the case is held is read at the index (C-B5.7). The base offers the engine two functions: entry (a call to a waiting item or a refusal record), and link (a record and a head to an entry and a new head), which the engine calls in `CheckTx` and `FinalizeBlock`. Proposition 3 already compares $n$ up to the renumbering of refused resolutions.

**Each clause, now.**

| Clause | Holds? | Why |
|---|---|---|
| C-B5.29 | yes | replied at once; no index; one head moved, when the block carries the record; the event persists, from the file to the block to the pipeline |
| C-B3.8 | yes | "linked when the base records it" is the carrying block, at most a round after the reply (about 1.04 s under steady traffic, WP33's latency), in the carrying block's order: the record goes first in the next block; the proof covers the chain of no case |
| C-B5.30, C-P4.11 | yes | the expired request is carried by M5's block, on the same path |
| C-B5.16 | yes | heads rebuilt from the blocks; never restarted at none |
| C-B3.13 | yes | no silent drop (the file); a retry resends the entry as written |
| C-B4.4 | yes | no credential or digest in the record or the file; blocks: see G-R2 |
| C-B3.17, C-P4.6 | yes | the file is pending work; state is rebuilt from blocks (L-2) |

**Whether a contract change is needed.** None. One reading is for his sight, as M5's "at once" is: C-B3.8's "when the base records it" is read as the block that carries the record, so the head moves up to a round after the reply. If he reads "records" as the moment of the reply, that point is his (R-15). A second reading is also for his sight. The record number $r$ and the last number carried are new counted state in the app hash, where C-B5.29 says a refusal at entry changes "no state but one chain's head". They are read as the engine's bookkeeping for carrying records, not the base's state of play: $r$ is not the sequence counter, takes no index and orders nothing but the records. If he reads them as state under C-B5.29, the point is his (R-15). This page proposes no text.

## 5. The proof

`proofs/refusals_app.py` builds option (b) as a subclass of WP33's `FisheryApp`, with entry by intake's form alone (G-R1). `proofs/refusals_test.py` was written first and failed (no module), then passed. It runs the cached CometBFT v0.38.17 on 127.0.0.1 with one validator, each node started and stopped by its own PID (`compare.started`). It has four unit tests and two restart sequences:

- *A replay of the blocks alone rebuilds the head.* Open the season. Send a harvest of $-1$ carrying a credential: it is refused at once (code 2, malformed draft), and the wake makes the block that carries its record. Harvest 1. Stop the node, and start it again on its stored blocks with a fresh application and no file. The head and the app hash are the first run's. The entries rebuilt from the blocks equal the entries handed out in both runs and pass the chain check. No block holds the refused request or the credential.
- *A restart before any block keeps the refusal.* With the wake down, refuse a request and stop the node before any block follows. Restart with a fresh application over the same file and send a harvest. The block carries the record first, then the harvest, and the head is the record's.
- *The unit tests.* The record is written before the reply, with no credential, and a recheck writes none. A case not held passes entry; WP33's application, refusing it at entry when this page was written (G-R1), passes it too since WP33-U7. A record is proposed first and carried once; one out of place, or not held by the rig, is refused. The chain check names an altered record.

The run of Fri 01 Jan 2027, 03:09, pasted whole, after the restart test's fix (the trace, "The restart test under load"):

```text
......                                                                   [100%]
6 passed in 11.16s
```

Run, from the repository's root:

```sh
uv run --frozen --with grpcio-tools==1.86.1 --with grpcio==1.86.1 --with protobuf==7.37.1 \
    pytest notes/mission-3/research/mitigations/proofs/refusals_test.py -q
```

**Since WP35-C7 and C7b.** The proof reads and pins CheckTx's kinds from F-15's JSON log, and `Recorded` folds its results into WP33's hash as `finalize_block` now does.

**For the coverage units** (C6, refusals of each kind; after M5, C5): the sequences above as matrix rows. Then: an undeclared action and a failed identification, each refused at entry with its record in the chain of no case; a signal with an unbound source; a late request under a source-time criterion, its record in its case's chain between two of the case's entries; and a held request at its bound on M5's clock item. After each, a replay with a fresh application and no file rebuilds every head.

## 6. The clauses touched

Read, not edited: C-B5.29 and C-B3.8 (F-4, F-6); C-B5.30, C-P4.11 and C-B5.35 (the bounds); C-B5.7 (G-R1); C-B4.4 and C-B5.2 (G-R2); C-B5.16, C-B3.9, C-B3.13, C-B3.17, C-B5.28, C-B5.33 and C-P4.6. No contract text is proposed.

## 7. New gaps and past trades (the standing rule of 02:22)

**G-R1, traded.**

| Option | Cost | C-B5.7, C-B5.29 |
|---|---|---|
| (i) `CheckTx` runs intake's form less the case-held check, as `proofs/refusals_app.py` does | a few lines in WP33's `app/fishery_app.py` (a change there is reported to the PM first) | yes |
| (ii) keep it, and count case-held as an entry check | none now; `spec/` and the node then differ on every unheld case | no, and it changes C-B5.7's meaning (his) |
| (iii) `spec/` splits its intake into entry and resolution at phase 4, and the application calls the entry half | phase 4's work (section 4) | yes |

Chosen: (i) now, in the harness, and (iii) at phase 4, when (i) becomes the call to the base's entry function. The coverage units should treat it as a finding against WP33's application, with its own matrix row.

**G-R2** is placed in a WP35-M7 unit of its own (section 1).

**Evidence for past calls.** Under (b) a refusal makes a block when nothing else is pooled. An untrusted caller sending malformed requests therefore makes blocks, which bears on PC1's "blocks only on traffic" and on F-2's second revisit trigger (M1's page). The ledger study's criterion 4 (S5, `../../design/trade-studies/ledger.md`: no store, a head per chain as working state) is unchanged by this evidence, since the heads stay working state, now rebuilt from the blocks, so no rescore is asked.

## 8. Since C3b: F-4 reaches a game's facts (the standing rule of 02:22 (2))

Added on Fri 01 Jan 2027, 04:43, by WP35-M7c; sections 1 to 7 stand as written, section 3's table included.

**The evidence.** WP35-C3b (`../reuse/roundtrip/coverage/matrix-c3b.md`, the C-P1.9 row; `stock_gauging_entry.refused`, line 4). A move's update reads the move's time (C-P1.9), and in version 1 the base's time is the resolution index $n$ (C-B3, item (b)). Stock gauging's law of motion counts in resolutions. After entry has refused two calls, the next harvest is $n$ 3 on the base and $n$ 1 on the node, so the level it carries and writes differs: 69.93 against 46.00. The node's is the contract's (C-B5.29, C-B5.33). So F-4's renumbering is not confined to $n$: wherever a fact reads the move's time, `spec/` and the node write different facts after any refusal at entry.

**What still removes it.** F-4's smallest change, `spec/` splitting entry from resolution at phase 4 (section 4), removes it, since the base then gives no $n$ to a refusal at entry. M5's clock item (`time.md`) does not, as designed: it carries the base's clock for batches and bounds, and a move's time stays $n$ under version 1. Reading the move's time from the clock item instead would change what C-P1.9's "the move's time" is, which is his (R-15), and is not needed.

**The calls that rest on "$n$ up to renumbering".**

1. *This page, section 4*, "Proposition 3 already compares $n$ up to the renumbering of refused resolutions": true of $n$, not of the facts. It now reads with this section: the split is needed before the base can stand beside the engine for any game whose update reads the move's time, and until then each such line is F-4's (as C3b records).
2. *The design record*, `../../design/sequencing.md`, section 9, item 1, says the same. E-2's decision (no index at entry) is the contract and stands; its reason is incomplete. Reported to the PM for the record's owner: the sentence should add that facts read through the move's time are renumbered with it, so the base and the engine agree only once both number alike.
3. *Proposition 3*, `notes/mission-2/functional/spec.md`, compares an interleaved run with the serial run of its actuated moves, "with the index $n$ compared up to the renumbering of the refused resolutions". Its premises do not exclude a move update that reads $n$; where one does, the serial run writes other values, so "the same actuated writes" fails. Reported to the PM for reopening: the evidence is C3b's run; the proposition gains the premise that no move update reads the index, or compares facts read through it up to the same renumbering. Of the two repairs, only the second leaves the claim whole and changes no contract's meaning: "no move update reads the index" narrows the proposition to games without such updates, though C-P1.9 permits them and stock gauging is one, so that repair is contract meaning and his (R-15); comparing facts read through $n$ up to the same renumbering as $n$ narrows nothing.
4. *F-4's row in `findings.md`* ("none to the design") stands: the node meets C-B5.29, and the change is `spec/`'s. What moves is its weight: the split is now a precondition of the comparison for time-reading games, not a cosmetic difference in $n$.

No option in section 3 is rescored: the evidence bears on `spec/`'s departure, not on how a refusal is recorded, so the old table stands as the record.

**Since M7c.** The refusal record of section 4 carries the check and the declared names with its kinds, as CheckTx's reply now does (`entries.md`, section 4; C-B5.6).
