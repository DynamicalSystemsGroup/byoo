# The whole design at one level: the packet for his review

Phase 3's design, brought to one level of detail, for the chief engineer's review before the design is accepted (`MISSION-3.md`, D-6; WP28's acceptance is that acceptance). Drafted by PM15 for the ACE on Thu 31 Dec 2026 from the closing lists and acceptance rows of WP30, WP31 and WP32 and from WP28's open items; the ACE brings it to him. Each item is sorted as **his** (a problem-level ruling, or a change to a contract's meaning under mission R-15) or as a **revisable default** (a low-level call, shown so that he can overturn it; under his word of 19:33, `MISSION-3-decisions.md`, his own low-level rulings are such defaults too). Words are the glossary's (`docs/vocabulary/glossary.md`).

The design as it stands: eighteen contracts with their invariants and Versions (this folder's `README.md`, Contracts), thirteen studies of the parts (`README.md`, Studies; `trade-studies/`), the sequencing engine's design (`sequencing.md`) and the trade for its machinery (`notes/mission-3/research/reuse/recommendation.md`). Every finding of the studies is ruled, settled or a phase 4 input (`README.md`, Findings).

**In short.** WP32's call is to adopt CometBFT with ABCI++ as the engine's machinery. His A2 is answered (the round trip allowed, 00:21; it has run, ten calls of ten agreeing). He owes the decisions below. The reading given is today's record, the option (a) of each row in sections 1 and 3, and he may leave any of them as it stands. The rest are defaults he may overturn (section 4).

- **A1**, adopt CometBFT: adopt, subject to the round trip. Phase 4's pinned binary needs his allowance (A1's note).
- **A3**, when the contracts take W-1: with the adoption, after his review (proposed: before the design's acceptance).
- **Ledger evidence:** H1, an anchor stays optional; H2, the principal is not required; H3, the payload is not covered by the commitment; H5, a `derive` raise after the write is a fault in the declaration; H8, a refusal at entry is recorded in the block that carries it, and its number is bookkeeping.
- **Engine and time:** H7, "at once" is the first block after the instant; H9, no item bound in the contracts, so an oversize call is a transport failure (proposed: C-B5.6's sentence); H14, "its taking" is the move's resolution.
- **Readings and fusion:** H10, a fact takes the last reading's source (proposed: C-P1.9's sentence); H11, a fused fact keeps its value after a drop until the next reading.
- **Identity:** H12, a call's actor and roles in its block are the call's own record. H16: are a call's actor and roles kept with its queued move until the receipt settles it (C-B5.2)?
- **Writes and actuation:** H6, an add-only write carries the token of every record the check read; H13, a write's lone receipt waits in the open batch for the next request (proposed: C-B5.31's P-3).
- **Measures:** H4, every metric is non-negative, as C-B2.4 and C-P3.3 are written.
- **A flipped ruling of his, H15:** his 17:16 (4), "(a) Batch only", lost its premise at his W-1 yield of 19:51. Today's text is not violated; its guarantee no longer reaches any write on the engine (M6's proof: -1.5 against the bounds' -2.0). Options: keep (a), standing until he rules, or the proposed change, settle first under either value.

## 1. The engine: adopt CometBFT with ABCI++

**The call** (WP32, accepted by the ACE at 20:39, `WP32-decisions.md`). CometBFT becomes the engine's sequencing machinery, and the game's rules, admission among them, are its application, written in Python; the Cosmos SDK is not taken, since its application is a Go module and it brings fees and gas. In CometBFT's terms, `CheckTx` is entry, the mempool is the pool, `PrepareProposal` closes and orders a batch, `FinalizeBlock` fixes each index and resolves in order, and blocks are a store for the ledger. Of the trade's four options (CometBFT, Temporal, the eventsourcing library, build), it is the only one whose machinery carries one sequence over every case with a pool and batches; under the others that stays byoo's code. It meets his six problem-level rulings as its application's code: the three-valued guard (P-1), the decision and move states (P-2), the custodian's hookups and bounds (P-3), signals held apart (P-4, not yet examined), the hash-chained ledger (P-5), execute answers held under the move's identity (P-6) (`recommendation.md`, sections 1 and 2).

**The one problem-level revision, yielded.** `FinalizeBlock` cannot actuate, so a write replies queued and its applied or stale state arrives later as a signal (W-1). He yielded 8.4's atomic write at 19:51 (`WP32-decisions.md`). The contracts still say otherwise: C-B5.37 (a write resolves in its call), C-B5.14 (the stale test at actuation), C-B5.35 (actuation in sequence order, with the re-judgment under fourth-form rules) and C-B1.2. Whether that re-judgment still holds beside the chain (N-3, his ruling 8.6) was examined by the round trip (F-8) and by WP35-M6's proof (`notes/mission-3/research/mitigations/fourth-form.md`): judged again in `FinalizeBlock`, it holds under the batch's state, and under the null its guarantee reaches no write on the engine (H15). No contract has been edited (WP32's R-4).

**What the evidence leaves thin** (`recommendation.md`, section 2). No maintained Python ABCI++ binding exists (py-abci is archived and predates ABCI++), so byoo writes and keeps its own, of unknown size. The round trip now records the latency (`notes/mission-3/research/reuse/roundtrip/README.md`, the latency section; F-12): under the null each request is a block of its own, and at the profile's provisional block wait of 10 ms (`WP33-decisions.md`, Fri 01 Jan 2027, 02:38) a request takes about 0.14 s. The one-second figures at the tag's default were the wait, not the engine's speed. A node runs beside the application. No user list was read. P-4 (signals held apart reaching a fusion the world model declares) was examined by the round trip (F-5) and mitigated by WP35-M4 (`notes/mission-3/research/mitigations/readings.md`); what it leaves for him is H10 and H11.

**What would change the call.** A failed round trip (bindings past a small unit, or a block per request too slow with no batched default acceptable), or a problem-level ruling failing on it, reopens the trade among the other three options. If a Go application is acceptable, the call takes the Cosmos SDK with CometBFT.

| # | Item | Sort | Options (the first is today's record) |
|---|---|---|---|
| A1 | Adopt CometBFT with ABCI++ as the design's engine | **his** | (a) adopt, subject to the round trip (A2); (b) hold the call until the round trip has run; (c) weigh the trade again. A finding bears on (a)'s cost: CometBFT's stable releases since February 2025 ship no binaries, so phase 4 would build from source with Go or use the project's container images, and either needs his allowance (WP33-decisions, Fri 01 Jan 2027, 00:35 and 00:36; WP33's F-1) |
| A2 | The round trip: a Python ABCI++ application drives the fishery's fixed sequence through a pinned CometBFT node, its decisions, move states and indices compared with the base's; it also tests P-4, N-3, L-6 and L-7 (WP32-review G-2 to G-5), and states and tests the engine's operating profile (PC1) | **his**: it needs his allowance to download and run a pinned CometBFT release, as for TLA+ at 19:25 | (a) allow it, a package before phase 4's build; (b) allow it as phase 4's first package; (c) not now |
| A3 | When the contracts take W-1 | **his** (R-15) | (a) with the adoption, after his review of the whole design (`WP32-decisions.md`, 19:51); (b) before the design's acceptance, as a relaxation that lets a write resolve in its call or through its receipt at a later index, the engine's choice, so the accepted design does not contradict its engine whatever the round trip shows. Proposed: (b) |

**Revisable defaults the adoption brings** (`recommendation.md`, section 2; none is edited yet):

| # | Default | Note |
|---|---|---|
| L-1 | A reading and an estimate's answer enter the order before the move that reads them (C-B5.34, C-B5.35) | no concern to him (19:30) |
| L-2 | The application rebuilds its state by replaying blocks (C-P4.6, C-B3.17) | no concern to him (19:30) |
| L-3 | One process per deployment becomes a node and an application, and several validators if custodians share a rig (C-B5.23) | no concern to him (19:30) |
| L-4 | The block's byte bound returns (C-P4.8) | |
| L-5 | A batch closes with the consensus round; a count or time is the application's choice in `PrepareProposal`; under the null each request is a block (C-P4.8, C-B5.31, C-P4.13) | answered: the null keeps a block per request at every block wait tried (0 s, 10 ms and 1 s); the wait is set per rig from its batch rule, 10 ms under the null (F-12), and WP35-M1's L-5 trade governs (`WP35-decisions.md`) |
| L-6 | An event that takes no index (a refusal at entry, or at a held request's bound) links into a chain no block carries: the heads persist outside block replay | examined by the round trip (F-6) and mitigated by WP35-M3 (`notes/mission-3/research/mitigations/refusals.md`), the refusal's record and number for him in H8. The other branch, revising C-B3.8's refusal link (approved in his eighth sitting, 18:23), changes a contract's meaning and is his (R-15) |
| L-7 | `FinalizeBlock` reads the block's time, not the base's clock, which C-P4.8, C-B2.6, C-P4.11 and C-P4.12 use | examined by the round trip (F-7) and mitigated by WP35-M5 (`notes/mission-3/research/mitigations/time.md`); "at once" on the engine is H7 |
| L-8 (new here) | Where the engine sits: the CometBFT node in the image beside the game (S13), the ABCI++ bindings own code behind the engine's interface, outside the thin core (mission G7, R-12) | proposed here; no record yet sets it |

## 2. Package candidates

| # | Candidate | Source |
|---|---|---|
| PC1 | The round trip (A2), with the engine's operating profile tested on the fishery, a default of the ACE's: (1) no gas and no fees: the block gas limit off, gas reported as zero, and a test that no transaction is refused or ordered by gas; (2) blocks made only when there is traffic, the block time and the batch close following the game's batch rule (L-5), and the latency measured, with the block wait (`timeout_commit`) at 10 ms as the provisional default (F-12; `WP33-decisions.md`, Fri 01 Jan 2027, 02:38); (3) one validator per deployment by default, several only where custodians share a rig (L-3), and finality on commit named as what C-B5's indices rest on; (4) no priority reordering in the mempool, so the order stays C-P4.10's; (5) no transaction cache (`[mempool] cache_size = 0`), byoo's move identity the only duplicate protection (F-2; `WP33-decisions.md`, Fri 01 Jan 2027, 02:05), with a per-submission nonce at intake (WP35-M1; `WP35-decisions.md`, 02:49). It opens with a short read of prior art on CometBFT, a default of the ACE's, cited from each project's own documentation with nothing downloaded or installed: oracles (Slinky, now Connect, on dYdX v4; the price-voting modules of Terra, Sei, Umee and Ojo; Band Protocol), each mapped onto byoo's signals and P-4; and for sensors and actuators IBC's packet lifecycle, THORChain's observers and jointly signed outbound transfers, and Axelar, each mapped onto C-B5's actuation and receipt clauses and P-3, P-4 and P-6 | WP32-review G-5; `WP32-decisions.md`, 19:43; `WP28-decisions.md`, Fri 01 Jan 2027, 00:16, 00:18 and 00:19 |
| PC2 | Request 7's executable form: 7.1 (d) and the universal binding in `spec/`, lifting the two strict expected failures of `tests/contract_examples/test_contract_potentials.py`; a phase 4 input beside the adoption | WP31-review G-1; `WP31-decisions.md`, 22:27 |
| PC3 | The custodian's evidence-grade profile: a Merkle tree and signed head, trusted time, retention, export and backup (EV-3, EV-4, EV-16 to EV-21), with Tessera or immudb behind the custodian's pipeline | WP32-review G-6; `recommendation.md`, section 4 |
| PC4 | The contracts revised with the adoption: W-1 if not taken under A3 (b), and L-4 to L-7 as the round trip settles them | section 1 |

## 3. His items: contract meanings and problem-level points

Grouped by theme; each group opens with its question. H15 is a flipped ruling of his, shown under the standing rule of 02:22 (2). The numbers stay as first given.

### 3.1 Ledger evidence

What must the ledger's record carry, and when is an event recorded?

| # | Item | Source | Options (the first is today's record) |
|---|---|---|---|
| H1 | **EV-5, the anchor.** Requiring an anchor revises his ruling 5.1 (an anchor is optional) | `notes/mission-3/research/reuse/evidence.md`; WP32-review G-1 | (a) optional, as ruled; (b) required in an evidence-grade profile (PC3); (c) required |
| H2 | **EV-8, the principal.** An agent's principal as a required field is a new schema version (C-B3.14) | as H1 | (a) not required; (b) required, a new schema version |
| H3 | **EV-22, the commitment.** A commitment to the payload changes what C-B3.4 covers | as H1 | (a) not covered; (b) covered |
| H5 | **A `derive` raise after the write.** Today it is a fault in the game's declaration, outside the boundary's guarantee (option (ii)); carrying it as a code failure in the event's payload (option (i)) changes C-B3's event, beside the adoption's pipeline changes | `WP31-decisions.md`, 20:51 | (a) a fault in the declaration, as built; (b) a code failure carried in the event (C-B3 revised) |
| H8 | **When a refusal at entry is recorded, and its number.** WP35-M3 carries each refusal at entry as a record in the next block, linked there with no index. It reads C-B3.8's "when the base records it" as the block that carries the record, so a chain's head moves up to a round after the reply. It also keeps a record number r, which is not the sequence counter, in the state the app hash covers, where C-B5.29 says such a refusal changes "no state but one chain's head"; it reads r as the engine's bookkeeping for carrying records. It proposes no text | `WP35-decisions.md`, M3's rows | (a) both readings, as M3 designs; (b) the head moves at the reply, and r is a change to C-B5.29 (either contract revised) |

### 3.2 Engine and time

How do the contracts read on the engine's blocks and its later receipts?

| # | Item | Source | Options (the first is today's record) |
|---|---|---|---|
| H7 | **"At once" on the engine.** C-B5.30 has a move replied to "at once", and C-B5.31 and C-B5.37 close a batch at its bound. On the engine a reply is sent at the first block after the criterion's instant, up to a round later while items are pooled, or up to the wake's delay otherwise. WP35-M5 reads "at once" as that first block and proposes no text (`notes/mission-3/research/mitigations/time.md`, section on whether a contract change is needed) | `WP35-decisions.md`, M5's rows | (a) "at once" is the first block after the instant, as read; (b) "at once" bounds the delay, with a bound stated in the contracts |
| H9 | **A call over the engine's item bound.** The engine refuses a transaction over 1 MB before `CheckTx`, with no record; the base has no item bound. WP35-M1 proposes one sentence at the end of C-B5.6: a call whose encoded form exceeds the rig's declared item bound is refused at entry as a conformance finding, naming the check and the kind, never the value | `WP35-decisions.md`, M1's row | (a) no bound in the contracts, the oversize a transport failure with no record; (b) C-B5.6 gains the sentence, as proposed |
| H14 | **When a move is taken.** C-B2.6 times a move from "its taking". With W-1 a write replies queued and settles at its receipt's later index, so WP35-M2 reads "its taking" as the move's resolution, not its settling; an execute job's bound counts from the resolving block's instant (M5's clock item). No text proposed | `WP35-decisions.md`, M2's rows | (a) the move's resolution, as read; (b) its settling at the receipt |

### 3.3 Readings and fusion

What does a fused fact carry, and what happens to it when a sensor is dropped?

| # | Item | Source | Options (the first is today's record) |
|---|---|---|---|
| H10 | **A fused fact's source.** Today a world model's update stamps a fact with the last reading's source. WP35-M4 designs a fusion the world model declares, over readings held apart by sensor, and proposes one sentence for C-P1.9: a fused fact carries the fusion as its source and, for each reading it read, the sensor, the procedure, the source instant and the index, and a guard that reads it reads these with it | `WP35-decisions.md`, M4's row | (a) the last reading's source, as written; (b) C-P1.9 gains the sentence, as proposed |
| H11 | **A fused fact after a sensor is dropped.** On M4's design the fact keeps its value until the variable's next reading; re-fusing at the drop would be a change none of C-P1.10's kinds covers | as H10 | (a) the value kept until the next reading, as designed; (b) re-fused at the drop, C-P1.10 gaining that kind |

### 3.4 Identity

May a call's block, or its queued move until the receipt, hold its actor and roles?

| # | Item | Source | Options (the first is today's record) |
|---|---|---|---|
| H12 | **An actor and roles in the block.** WP35-M7a identifies each caller at entry, beside the node, and drops the credential there, so each call's block carries its actor and roles, with no credential. C-B4.4 says the base keeps no identity or assignment, and C-B5.2 that none is kept between calls. M7a reads the block as the call's own record, read only by replay, as a ledger event carries its actor | `WP35-decisions.md`, M7a's row | (a) the block is the call's own record, as read; (b) the block store counts as keeping them, so blocks are pruned once a snapshot holds the state, giving up replay from blocks; (c) a pseudonymous actor id in the block, a keyed digest of the actor, though the rig then keeps the key that maps ids back, the roles still sit in the block, and the pipeline's events need the actor itself. C-B4.4's and C-B5.2's tests ("afterward the rig holds neither") narrow under (a) to the rig's own state, leaving out the block store |
| H16 | **A queued move's actor and roles, until its receipt.** A write settles by a later receipt (W-1). WP35-M7c raises the move's events at the receipt's index, so the ledger holds what the move did. Those entries need an actor and roles, and the receipt often arrives after other calls. C-B5.2 says no identity, role assignment or session is kept between calls. Keeping the call's actor and roles with its queued move until it settles is keeping an assignment across calls. M7c proposes one sentence for C-B5.2: "The actor and roles bound for a call are kept as the record of its queued move, read by no check and no other call, until the move settles" (`notes/mission-3/research/mitigations/entries.md`, section 7). Until he rules, the design carries today's text and M7c's sentence as proposed | `WP35-decisions.md`, M7c's rows | (a) today's text: nothing is kept, and the settled entries name the base as their actor, with the call's actor as a key in the payload; (b) the proposed exception: the call's actor and roles are kept as the queued move's record until it settles, and the settled entries carry them as the call's entries do; (c) the actor alone is kept, not the roles |

### 3.5 Writes and actuation

Does an add-only write meet C-B1.2, and where does a write's lone receipt settle?

| # | Item | Source | Options (the first is today's record) |
|---|---|---|---|
| H6 | **An add-only write and C-B1.2.** C-B1.2 has a write carry "the tokens its check read"; C-B1's Interface, "the token the check read for every record in the write's scope". A Slack post or a new Drive file creates a record, so nothing is overwritten, but neither platform refuses the post when another record the check read has moved (WP34-U3b, `gaps.md`, section 5). Only the Slack write trade (SL-1) depends on the answer; the Drive and cross-platform leaders and S9's recommendation hold under all three | `WP34-decisions.md`, 02:49 | (a) every record the check read, as written: no window is defined away, but an add-only post on Slack or Drive keeps a check-then-write window, recorded as the platform's limit; SL-1's leader is one actuator per channel updating only its own posts (3.80 against 3.55); (b) the write's scope only, a new record's token read as absent: add-only writes meet C-B1.2 with a window only for byoo's own resend (none for Drive's pre-generated IDs), but a post no longer answers to the other records the check read; SL-1's leader is add-only posts carrying byoo's key (4.05); (c) only writes the platform refuses on a token: C-B1.2 holds at the platform with no window, but Slack gets no actuator and Drive writes only through its MCP server or by pre-generated ID |
| H13 | **A write's lone receipt.** Under W-1 every write returns a receipt later, and C-B5.31 gives a lone signal no batch of its own. WP35-M2 proposes text for C-B5.31 (its P-3): with nothing declared a lone receipt closes its own batch; under any declared criterion, a receipt arriving with no request pooled closes its own batch, and one arriving with requests pooled joins their batch and settles first. The reach under a declared criterion touches C-P4.8. M2 also drafts the texts A3 (b) needs: P-1 for C-B5.37 and its test column, P-2 for C-B5.14, P-4 for C-B5.35's first test line (`notes/mission-3/research/mitigations/worker.md`, section 8) | `WP35-decisions.md`, M2's rows | (a) C-B5.31 as written: the receipt is held in the application's open batch until the next request (M2's option (c), proved); (b) P-3 under the null only; (c) P-3 with its reach under a declared criterion |

### 3.6 Measures

Must every metric be non-negative, or only a potential's bound?

| # | Item | Source | Options (the first is today's record) |
|---|---|---|---|
| H4 | **Non-negativity.** C-B2.4 requires every measure output to be non-negative and C-P3.3 every metric, while his ruling 2.1 makes a potential's codomain the non-negative reals, and a metric need not be a potential. The base follows C-B2.4 as written (WP31-U6k) | `WP31-decisions.md`, 23:04 | (a) every metric non-negative, as written; (b) only a potential bound non-negative, C-B2.4 and C-P3.3 revised |

### 3.7 Rules and their guarantee

Should settle first reach the null's writes on the engine?

| # | Item | Source | Options (the first is today's record) |
|---|---|---|---|
| H15 | **A flipped ruling of his: the switches under the null.** His ruling of Thu 31 Dec 2026, 17:16 (4), gave the switches under the null as "(a) Batch only". His W-1 yield of 19:51 (`WP32-decisions.md`) made every write settle by a later receipt, and C-B5.35 leaves a move applied by a later receipt outside the null's claim. Today's text is not violated; its guarantee no longer reaches any write on the engine. WP35-M6's proof shows what that leaves uncovered: two fourth-form writes, each bounded at -1.0, give a change of -1.5 against the bounds' sum of -2.0 under (a), and the second is found stale, a change of -1.0, under the proposed change. M6 proposes text for C-P3.5, C-B5.35 and C-P4.13 (`notes/mission-3/research/mitigations/fourth-form.md`, section 7). Until he rules, the design carries his ruling as standing and M6's change as proposed | `MISSION-3-decisions.md`, Thu 31 Dec 2026, 17:16; `WP35-decisions.md`, M6's rows | (a) batch only, his ruling, standing; (b) the proposed change: settle first acts under either value, waiting on every earlier move on the move's case still queued with a write sent, and judge in order stays batch-only |

## 4. Revisable defaults, for sight

Each stands unless he overturns it. The first three are WP30's, carried at its acceptance (`WP30-decisions.md`, 19:38).

| # | Default | Source |
|---|---|---|
| V1 | At a job's bound, the cannot be determined the base enters closes the batch that holds it, so it clears at its own index without waiting for later traffic, under the null and under any criterion (C-B5 0.18, C-P4 0.8). It keeps his purpose for 18:23's option (a), that the actor learns the job failed or ran out; what a player notices is named to him here, as the 19:26 row provides | `WP30-decisions.md`, 19:26; WP30-review G-1 |
| V2 | A coupling's answer is kept keyed by the coupling, the case and the values of the facts it reads, not by session; an answer that timed out or could not be reached is not kept (C-B5.4) | `WP30-decisions.md`, 17:41 |
| V3 | The batch boundary: an item arriving at the instant a batch closes goes to the next batch (C-P4.8) | `WP30-decisions.md`, 18:33 |
| V4 | Two couplings answering one condition are refused at assembly, a reading of C-K7's Refusals | `WP31-decisions.md`, 11:51 |
| V5 | No label or version on `Coupling`: one gap across the parts (the contracts' README, section 6), deferred to phase 4 | `WP31-decisions.md`, 14:46 (1), 14:53 |
| V6 | Absence with a meaning is the sensor's to state; a `None` evidence write is refused as not admissible; *handling* (what the handler of a cannot be determined decides) is plain English, not a glossary term | `WP31-decisions.md`, 15:22, 15:48, 16:10, 10:15 |
| V7 | *Envelope* in `spec/physical` (`trace.py`, `component_map.py`) names the adapter's reply, a third sense; request 8's 8.5 named only the functional and logical symbols. A default because it extends his 8.5 to one more symbol without a new sense in the glossary; if he reads it as a new sense, it is his | `WP31-decisions.md`, 22:54; WP31-review G-2 |
| V8 | On a world with no defects record for a held case, the functional game's measure inputs carry no token where the logical game's carry 0 (`spec/functional/examples/game.py`); no clause names that token, and the declared start state excludes it | `WP31-U6j-trace.md`; WP31-review G-2 |
| V9 | EV-14: the actor's signature as a covered extension under C-B3's item (b), for the adoption's schema work | WP32-review G-6 |
| V10 | For phase 4's adapters: an adapter on `urllib.request` reads an unreachable host as a code failure (`URLError` is neither a `ConnectionError` nor the resolver's error), and `spec/physical/component_map.py` plans the SysML adapter on it | WP31-review G-4 |
| V11 | The studies the adoption bears on (S5 ledger, S9 actuator and receipts, S12 the adapter, S13 the image) stand as recommended and are re-read after the round trip; WP32's trade is the engine's study under mission R-18, named in this folder's index beside the thirteen | proposed here, for WP28's closing |
| V12 | S7, the coupling slot, now recommends A, own code: callables over declared facts with declared schemas, the base composing nothing, matching C-K7, and the one option C-K7 admits (it places a coupling written as text "not here"), so the recommendation rests on conformance; with the drop alone and A's first scores, C would lead, and A's lead in the table rests on two rescores the study states; the criteria C-K7 leaves without an invariant (a text form walked by the base, equivalence and rendering) were dropped under R-2 and the old table kept as the record. No contract changes; a text form in the base would reopen as a new decision | `WP28-decisions.md`, Fri 01 Jan 2027, 00:23 and 00:34; WP28-U18a |

The phase 4 inputs (S1 F2, S2 F2 (c), S3's note, S4 F3, S6 F2, S9 F3, S9 F4, S10 F2, S10 F3), mostly the spec's lags behind complete contract text, ask nothing of him (`README.md`, Findings). One more is his, since a change to `spec/` is his (WP35's and WP36's non-goals: proposed text for his review), built in phase 4: **G-N2**, `spec/` builds no fourth form (in `Rule` and `rule_holds`), no batch's state (C-P4.13) and no actuation with its waiting set and switches (C-B5.35). Until phase 4 builds them, the fourth-form rules run only on WP35-M6's own application, a stand-in in the closure table, and their side-by-side with `spec/` cannot run (`notes/mission-3/research/mitigations/fourth-form.md`, section 4; `notes/mission-3/closure/README.md`). Also his, on the same ground: `spec/`'s `Action.rule` holds one rule, while C-K4.3 allows several on one action, admitted only if each holds, with each broken rule named (his ruling of Thu 31 Dec 2026, 09:51, 7.1, reviewed at 11:32). So WP35-C4's several-rules case cannot run until phase 4 builds a rule list; this is `spec/` lagging an accepted contract, not a new question. And, on the same ground: `spec/`'s listing calls the measure's oracle for the assessment row, and for any rule-bound write whose values are not its parameters, while C-B5.3 says a listing calls no oracle but a coupled guard's coupling (WP35-M7d: one editor listing of the review desk calls it once; the engine's application now conforms, calling no oracle, and shows those rows differing from `spec/` as the known gap). M7d's pick, with no change to the contract's meaning, is that the assessment row names the metric's evaluation as not evaluated and shows the last value, as C-B5.4 has a rule-bound row do. And F-4: `spec/` gives a request refused at entry an index, where C-B5.29 gives none (E-2). The engine's application conforms, with a failed identification refused at entry (WP35-C7b), and shows the base's lines differing in $n$ as the known gap. The split of entry from resolution is also a precondition of the comparison for any game whose update reads the move's time (the reopened records below).

### Reopened, decisions unchanged (the standing rule of 02:22 (2))

WP35-C3b's run gave new evidence: after entry refuses two calls, stock gauging's next harvest is $n$ 3 on the base and $n$ 1 on the engine, so the level it writes differs, 69.93 against 46.00 (C-P1.9: a move's update reads the move's time, which is $n$ in version 1). So F-4's renumbering reaches a game's facts, not only $n$ (`notes/mission-3/research/mitigations/refusals.md`, section 8). Two accepted records rested on "$n$ up to renumbering". Each is reopened; its decision stands; its text is kept and the added premise is shown beside it. Neither record is edited in place.

| Record | Text kept | Added beside it | Decision |
|---|---|---|---|
| `sequencing.md`, section 9, item 1 (E-2) | "A request refused at entry takes no sequence index, where today a refused resolution takes an index $n$; Proposition 3 already compares $n$ up to the renumbering of refused resolutions." | Facts read through the move's time are renumbered with it, so the base and the engine agree only once both number alike: `spec/` splitting entry from resolution (F-4's smallest change, a phase 4 input) is a precondition of the comparison for any game whose update reads the move's time | E-2 stands: no index at entry |
| Mission 2's functional spec, Proposition 3 | "… with the index $n$ compared up to the renumbering of the refused resolutions." | Repair (2), adopted as the working default (the ACE, `WP35-decisions.md`): facts read through $n$ are compared up to the same renumbering as $n$. It leaves the claim whole and changes no contract's meaning. The alternative, for him: (1) the premise that no move update reads the index. It narrows the proposition, since C-P1.9 permits such updates and stock gauging is one, so it would be contract meaning (R-15) | The proposition stands, with the wider comparison |

## 5. Rows to mark seen

Four decisions rows are indexed as not yet seen (`README.md`, Items for his sight). Each is marked seen, with the time, once he has read this packet:

- `WP26-decisions.md`, Wed 30 Dec 2026, 19:02: WP26's acceptance restates C-B5.24's wording fix and the estimator's belief (carried between resolutions only through a move that writes it).
- `WP28-decisions.md`, Wed 30 Dec 2026, 20:20: WP28's scope approval says its items are shown to him with the design's acceptance; this packet is that showing.
- `WP27-decisions.md`, Thu 31 Dec 2026, 02:44: S5's batch (the covered fields per version, a retry after the head moved, events with no case), put to him in request 6 and settled in WP30's text.
- `WP28-decisions.md`, Thu 31 Dec 2026, 01:59: S9 F1 and S9 F2, put to him in request 6 and settled in WP30's text.

## 6. After his review

His answers are recorded verbatim with their times in `MISSION-3-decisions.md`. If he takes A3 (b), one small text package revises C-B5.37, C-B5.14, C-B5.35 and C-B1.2 for his review under R-15 and merges before the acceptance; any of H1 to H5 he changes joins it. The index then marks the four rows seen and names the engine's study (V11), WP28's closing review is rerun on R-1 to R-11, and the ACE accepts the design.
