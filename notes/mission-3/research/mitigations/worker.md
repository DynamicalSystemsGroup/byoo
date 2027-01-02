# The actuator worker: late resolution, the stale test, the key and the lone receipt (F-3, F-9 to F-11)

WP35's mitigation page for the actuator worker's gaps (unit M2; `work-packages/WP35-scope-of-work.md`, D-5, G3; R-5 to R-8, R-12). Written on Fri 01 Jan 2027 from 03:09 (`TZ=America/New_York date`). One proof ran on WP33's harness, imported and not edited: `proofs/worker_batch.py`, with its tests (section 5.3). Only the cached CometBFT v0.38.17 ran, on 127.0.0.1, with one validator, started and stopped by its own PID. No contract is edited (R-8). Four points of contract text are proposed for his review (section 8), and two readings are his to confirm. Three new gaps (G-W1 to G-W3) are traded here under the 02:22 rule. The unit's trace is `work-packages/WP35-M2-trace.md`. M1's page (`profile.md`, branch `WP35-M1` at `cf790c45a`) and M5's (`time.md`) are read before M1's merge.

## 1. The prior art

Each source read on Fri 01 Jan 2027, between 03:05 and 03:09; M1's and M5's sources are cited by their ids.

| # | Source | What it shows |
|---|---|---|
| WR-1 | CometBFT v0.38.17, [`docs/core/configuration.md`](https://github.com/cometbft/cometbft/blob/v0.38.17/docs/core/configuration.md), `[rpc]` | A subscriber that cannot read fast enough may have events "silently" dropped; `experimental_close_on_slow_client` closes the connection instead; each subscription buffers at most `experimental_subscription_buffer_size` events (at least 100) |
| WR-2 | C. Richardson, [Transactional outbox](https://microservices.io/patterns/data/transactional-outbox.html) (microservices.io) | The message is stored with the state in one transaction and a relay publishes it afterwards. The relay may publish a message twice, if it stops after publishing and before recording that it did, so consumers must be idempotent |
| WR-3 | Stripe, [Idempotent requests](https://docs.stripe.com/api/idempotent_requests) | The server keeps the first result under the client's key and returns it for every retry, errors included; keys are dropped after 24 hours; a retry whose parameters differ is refused |
| WR-4 | M1's D-5, IETF, [draft-ietf-httpapi-idempotency-key-header-07](https://datatracker.ietf.org/doc/draft-ietf-httpapi-idempotency-key-header/) (15 Oct 2025), read by M1 on Fri 01 Jan 2027 | Repeats are judged by a key the client gives, never by the transport's bytes |
| WR-5 | IBC, [ICS-004](https://github.com/cosmos/ibc/blob/main/spec/core/ics-004-channel-and-packet-semantics/README.md) | A sent packet's commitment is kept in the sender's state, and relayers find unrelayed packets by reading that state, not by listening. The receiver writes an acknowledgement. A receipt per sequence (unordered) or a next-sequence counter (ordered) refuses a second delivery. An ordered channel delivers in sequence, and a timeout is judged against the receiver's recorded time |
| WR-6 | M5's P-2 (`spec/abci/abci++_methods.md` at v0.38.17) and M1's D-2 | `FinalizeBlock` must be deterministic, and a replay runs it again, so it cannot act on the world; the engine's duplicate protection is best effort and the application's own is required |

**What they teach.** The action leaves the replicated step and is driven from what the log records (WR-2, WR-5, WR-6). The driver pulls from the log and does not trust a push (WR-1, WR-5). Delivery is at least once, so the far side keys each action and gives a repeat the first result (WR-2, WR-3, WR-4, WR-5). Where order matters it is enforced on the log's sequence (WR-5, ordered).

## 2. F-3: W-1's late resolution

### 2.1 The gap, clause by clause

F-3 (`../reuse/roundtrip/findings.md`): `FinalizeBlock` cannot actuate (WR-6), so a write replies queued and reaches applied or stale at its receipt's later index. U5b exercised it (`worker.md` in the round trip): an event per actuation sent, a worker beside the node, each receipt its own transaction, ten calls of ten the same.

- **C-B5.25**, the two machines. Holds as written: queued goes to applied or stale on a receipt, and stale only from queued. Under W-1 every write passes through queued, which the table already allows.
- **C-B1.15**, what an actuation carries. Holds: the event carries the player, what was asked, the two instants and the key. The key's form is F-10 (section 4).
- **C-B5.37**, "a write resolves atomically in its call". Contradicted: the reply carries queued. He yielded the atomic write (`WP32-decisions.md`, 19:51); the packet's A3 asks when the text follows.
- **C-B5.14**, the stale test at actuation. Split between the engine and the system of record: F-9 (section 3).
- **C-B5.35**, actuation in sequence order. The events are emitted in sequence order; the worker must act on them in that order, which a push subscription does not promise (G-W3, section 6).
- **C-B2.6**, an execute's job bound "from its taking" (M5's question, `time.md`, section 4). Under W-1 the worker dispatches the job after the block.

**G-W1, new: a later call reads the position before the receipt settles.** The fixed sequence passes only because the harness waits for each receipt before the next request (`worker.md` in the round trip: `spec/` refuses the next harvest as not afforded while open_season is queued). A caller who sends at once sees a refusal the base, whose write resolved in its call, does not give. In the base this happens only when a system of record is unreachable; under W-1 it happens to every write for the worker's round trip (two blocks: about 0.3 s at the null's 10 ms wait, estimated from F-12's median of 138 ms a request, not measured here).

### 2.2 The options for the write's reply

| Option | What it is | Cost | C-B5.37 | C-B5.25 |
|---|---|---|---|---|
| (a) actuate in `FinalizeBlock` (U4) | the emulated binding's way | a replay acts again (WR-6); forbidden by the pattern | holds | holds |
| (b) A3 (a): the text follows with the adoption | nothing now | the accepted design contradicts its engine until then | no | holds |
| (c) A3 (b): the reply carries queued, and the move settles at its receipt's index; the rig may hold the reply until it settles, within a provisioned bound | text for C-B5.37 | a bound to provision; the held reply waits two blocks | with text | holds |
| (d) the reply always waits for the receipt | intake holds every write's reply | a lost receipt hangs the call for ever, since C-B5.16 sets no timeout | with text | holds |

**Chosen: (c),** the packet's proposed A3 (b), with proposed text (section 8, P-1). The held reply is a physical choice of intake's, off by default.

### 2.3 G-W1, traded

| Option | What it is | Cost | Clause fit |
|---|---|---|---|
| (i) the status guard | a game that must not act on a case with a write in flight writes a guard that reads the status (C-B5.16: "a guard that reads it refuses a second badge for an occupied berth") | the game declares it; callers see refusals while a write is in flight | the contracts' own means; no change |
| (ii) the held reply | (c)'s option: intake replies once the receipt settles or at the bound, so a caller who waits for each reply sends the next request after the settle | the reply waits about 0.3 s at 10 ms; a bound | P-1 |
| (iii) per-case order (WR-5, ordered) | the engine holds a request on a case while a receipt is awaited | a wait rule the contracts lack, with a bound; a lost receipt stalls the case | changes C-B5.30's meaning (his) |
| (iv) a speculative position | the position moves at the sending and moves back on stale | against C-B5.16 (the position changes only at an actuation) and C-B5.25 (stale leaves the position) | no |

**Chosen: (i) and (ii).** (i) covers callers who do not wait, and (ii) gives a caller who waits the base's sequence.

### 2.4 The execute's taking (C-B2.6)

The job's bound counts from its resolving block's instant, M5's clock item, and not from the worker's dispatch. A late dispatch shortens the oracle's time but never moves the bound, and the bound stays derivable from the blocks, so a replay rebuilds it. The dispatch is not recorded in the log, so counting from it would need a further signal that C-B5.28's list does not name. No text is needed: "its taking" is read as the move's resolution, when byoo sends the job.

## 3. F-9: the stale test's position half (C-B5.14)

### 3.1 The gap

C-B5.14's test reads two halves: the case's position (with the assessment's index, also byoo's working state) and each observation's token. The worker holds no position (`HeldState({case: None})` in the round trip's `worker.py`), so only the tokens are tested, through the conditional write (C-B1.6). A later move on the same case could move the position while the first is queued, and the system of record cannot see it. In the base the position half runs inside the resolution. A receipt that arrives later is never tested against the position again, so the window already exists there, for unreachable writes. W-1 makes it every write's.

### 3.2 The options

| Option | What it is | Cost | C-B5.14 |
|---|---|---|---|
| (a) the position half at the sending, the token half at the system of record (F-9's change) | `FinalizeBlock` tests the position at the sending index; the conditional write tests the tokens when the worker acts | none; the window is the game's, through the status guard (2.3 (i)) | with text |
| (b) test the position again at the receipt | the engine finds the move stale if the position moved | the write is already done, so stale would say nothing was written when it was | no |
| (c) per-case send order (WR-5, ordered) | a case's next actuation is held until the last settles, then tested on the position and sent or found stale | serial writes per case; a lost receipt stalls the case; a held sending with a bound is a new rule | holds, with a new wait (his) |
| (d) the position as a token the worker holds | the worker mirrors byoo's positions from the events | a second holder of the working state, against C-B5.16 | no |

**Chosen: (a),** with proposed text (section 8, P-2). (c) is exact, but it needs a wait the contracts lack, so it is named for him as the option if a game needs more than the status guard. It is not proposed. Under the batch's state (C-B5.35), two writes on one case in one batch both pass the position half under (a), since the first is still queued when the second is sent. In the base the first is applied and catches the second. The token half still catches the second where the first writes a record the second read, since the worker acts in sequence order (G-W3 (c)) and the first's write changes the token. Only a change of position alone escapes, against C-B5.35's first test line; the status guard covers it, and the test line is revised (section 8, P-4).

## 4. F-10: the key of a move with no identity (C-B1.15)

**The gap.** C-B1.15 keys a move with no identity by its sequence index. `spec/` keys it by the resolution's index n (`key_of` in `spec/functional/base.py`). U5b's application maps one to the other. The proof's run shows the two apart: calls 5, 6 and 8 were sent at sequence indices 8, 10 and 14, where `spec/`'s n are 4, 5 and 7.

| Option | Cost | C-B1.15 |
|---|---|---|
| (a) the application maps the key to `spec/`'s (today); `spec/`'s departure on WP32's list | a map per unsettled move | holds |
| (b) `spec/` keys by sequence index in phase 4 | a `spec/` change | holds |
| (c) the transaction's hash, unique by construction with M1's nonce | not in the state's order; hashes are physical | no |
| (d) the engine gives every move an identity | against C-B5.26: with none, every call is a new move, and an identity is the caller's intent | no |

**Chosen: (a) now, (b) in phase 4.** No contract change. **M1's nonce bears on it only at the edges.** The key does not depend on the nonce. A receipt the worker sends again is a new transaction under its own nonce. It reaches the application, finds its move settled, changes nothing and is recorded (C-B5.34). Without the nonce a byte-identical resend while pooled would be dropped by `txsMap`, which is equally harmless. Since `CheckTx` refuses a submission with no nonce (M1, section 2.3), the worker submits through intake's path, as the custodian's bound source (C-B5.29).

## 5. F-11: the lone receipt (C-B5.31)

### 5.1 The gap

Under the null, C-B5.31 holds a lone receipt for the next request's batch. The node commits it in a block of its own and U5b settles it there. The next request's checks read the same state either way. A query between the two reads the receipt settled, where the base reads it pooled (C-B5.37: a query reads nothing in the pool). W-1 adds weight here. In the base a late receipt was the exception; under W-1 every write's receipt is late. So under the clause as written, a write's final state waits for the next request, and in a quiet game it may never show.

### 5.2 The options

Criteria: (1) C-B5.31 as written; (2) a write's final state shows without a later call; (3) the receipt survives a restart (C-B5.30 allows its loss); (4) no empty blocks while it waits (PC1); (5) cost.

| Option | (1) | (2) | (3) | (4) | (5) |
|---|---|---|---|---|---|
| (a) its own block, settled there (U5b, today) | no | yes | yes, in the block | yes | none |
| (b) held in the mempool until a request comes (F-11's alternative) | yes | no | no | no: an empty block each round while held (M1's proof: 0.8 a second at 1 s, 13.8 at 10 ms), for as long as no request comes | small |
| (c) carried in its block, held in the application's open batch; the next request closes the batch, the receipt first at its own index | yes | no | yes, and better than the base: a replay rebuilds it | yes | a few lines; the open batch in the app hash |
| (d) (a), with C-B5.31 revised: a lone receipt closes its own batch, as the cannot be determined entered at a job's bound already does | with text | yes | yes | yes | text for him |

**Chosen: (d),** with proposed text (section 8, P-3). The clause already closes a batch on a signal byoo enters at a job's bound, so that it "clears at its own index without waiting on a later item"; W-1 gives receipts the same need. **If he keeps the clause, (c)**: proved below, so either ruling is covered. (b) is refused: its empty blocks never stop while a game is quiet.

### 5.3 The proof: (c) on the node

`OpenBatch` is U5b's application with one change. A receipt is carried in its block, kept in the application's held signals (which its app hash covers), and given no index. The next request closes the batch: the receipt takes its index first and `spec/` settles it before the checks (C-B5.27, C-B5.34). A `settled` event on the request's result names each receipt cleared. `Keyed` is G-W2's worker (section 6). Tests first: `proofs/worker_batch_test.py`, 6 passed (Fri 01 Jan 2027, 03:12), five without the node and the whole sequence with it. The command, from the repository's root:

```sh
uv run --frozen --with grpcio-tools==1.86.1 --with grpcio==1.86.1 --with protobuf==7.37.1 --with websockets==17.4 \
    python notes/mission-3/research/mitigations/proofs/worker_batch.py
```

The run of Fri 01 Jan 2027, 03:13, pasted whole:

```text
Fri 01 Jan 2027, 03:13 EST | CometBFT v0.38.17
receipts held in the open batch (F-11, option (c))
call                        | base (spec/)                             | reply   | settled                                  |
open_season                 | admitted  -            applied   0      - | queued  | admitted  -            applied   0      - | same    block 2, settled in block 4
harvest 4 h1 unreachable    | admitted  -            queued    1  52.00 | queued  | admitted  -            queued    1  52.00 | same    block 4
harvest 4 h1 +deferred(h1)  | admitted  -            queued    2      - | queued  | admitted  -            queued    2      - | same    block 6
harvest 3 h2 +mismatch(h1)  | admitted  -            applied   3  52.00 | queued  | admitted  -            applied   3  52.00 | same    block 8, settled in block 10
harvest 4 outside=30        | admitted  -            stale     4  61.50 | queued  | admitted  -            stale     4  61.50 | same    block 10, settled in block 12
harvest 4                   | admitted  -            applied   5  30.00 | queued  | admitted  -            applied   5  30.00 | same    block 12, settled in block 14
harvest 4                   | refused   under_quota  -         6  26.00 | -       | refused   under_quota  -         6  26.00 | same    block 14
harvest 3 +done(h9)         | admitted  -            applied   7  26.00 | queued  | admitted  -            applied   7  26.00 | same    block 16, settled in block 18
harvest 1                   | refused   under_quota  -         8  23.00 | -       | refused   under_quota  -         8  23.00 | same    block 18
harvest 4 h1                | admitted  -            stale     9      - | stale   | admitted  -            stale     9      - | same    block 19

10 calls, 0 differ
call 1: receipt 0 in block 3, pool 0 after it, move queued there, settled in block 4
call 4: receipt h2 in block 9, pool 0 after it, move queued there, settled in block 10
call 5: receipt 8 in block 11, pool 0 after it, move queued there, settled in block 12
call 6: receipt 10 in block 13, pool 0 after it, move queued there, settled in block 14
call 8: receipt 14 in block 17, pool 0 after it, move queued there, settled in block 18
exit status 0
```

**What it shows.** Ten calls of ten settle to the base's outcomes. Each of the worker's five receipts committed in its own block with the mempool empty after it, so the node had nothing to propose and made no empty block while the receipt waited. This is the node's state, not a timed count. At that point the move was still queued, which is what a query between reads in the base. The next request's block settled it first (blocks 4, 10, 12, 14 and 18), before its own checks. The receipts' keys (8, 10, 14) are F-10's sequence indices.

## 6. The worker's delivery: G-W2 and G-W3 (new, traded under 02:22)

**G-W2: a write done, its receipt lost, then acted on again (C-B1.2, C-B5.14, C-B5.25).** Delivery is at least once (WR-2). If the worker stops after the system of record applies a write and before the receipt commits, the actuation is acted on again on restart. The conditional write then carries the old tokens. The test `test_a_re_acted_actuation_says_mismatch_for_a_write_already_done` shows it on the emulated world: the harvest's first act says done, and its second says mismatch. The move would go stale while its write stands in the system of record, which C-B5.14 rules out ("nothing is written until ... the stale test holds").

| Option | Cost | Fit |
|---|---|---|
| (a) at most once: the worker journals each key before acting; a key journaled with no receipt is not acted on again and gets none | the move stays queued with status unknown (C-B5.16), honest but stalled | holds |
| (b) at least once, the system of record keyed by C-B1.15's key, which the conditional write already carries (C-B1's interface): a repeat gets the first receipt and writes nothing (WR-3, WR-4; WR-5's receipts) | the system of record must offer a key; the key kept for at least the worker's restart window | holds, on a reading of C-B1.2 (below) |
| (c) read back the record after a restart and infer whether the write landed | cannot tell byoo's write from an outside change with the same value, without the receipt's token (WP36-T6, `../../closure/trades/own-write.md`) | no |
| (d) a two-phase commit with the system of record | rarely offered; heavy | holds |

**Chosen: (b) where the system of record offers a key, otherwise (a).** `Keyed` emulates (b), holding its record in the worker only for the emulation; in phase 4 the record is the system of record's. The restart itself is WK-3's to prove, in phase 4's plan (section 7). In the test `test_keyed_by_c_b1_15s_key_...`, a repeat gets done again and the catch is unchanged, while an unreachable act keeps nothing, so it is tried again. No contract change: the key is already in the write. **A reading for him:** C-B1.2's "an identity passed with a write adds no way round a token" is read as being about a new write, not the same actuation delivered twice under its key. If he reads it otherwise, (a) alone stands.

**G-W3: an actuation silently missed (C-B5.16, C-B5.35).** The RPC's event subscription may drop events without notice (WR-1), and U5b's worker notices only a closed connection. A missed actuation leaves its move queued for ever, and the order of acts rests on the push.

| Option | Cost | Fit |
|---|---|---|
| (a) push only (today) | a silent drop stalls the move | no |
| (b) `experimental_close_on_slow_client = true`, with resubscription and a catch-up | the drop is seen; the catch-up is still (c) | with (c) |
| (c) pull: the worker reads `block_results` by height from a cursor it keeps durably, and acts in (height, transaction) order, which is sequence order; the subscription only wakes it (WR-2's relay, WR-5's relayers) | one RPC call per block; a cursor file; re-acts after a restart are safe under G-W2 (b) | holds, C-B5.35's order included |
| (d) the application emits every unsettled actuation again in each block | the events grow with the queue; replay-safe but noisy | holds |

**Chosen: (c) with (b)'s setting on.** Its proof is WK-4, in phase 4's plan (section 7).

## 7. The proof plan, written for C6 and now phase 4's (the worker across the games)

| Sequence | What it sends | Expected |
|---|---|---|
| WK-1 position window (F-9) | two writes on one case, the second sent before the first's receipt; once without and once with a guard on the status | without: both written, the position the second's transition; with: the second refused, `same` as the base with the first unreachable |
| WK-2 held reply (G-W1 (ii)) | the fixed sequence sent at once, intake holding each write's reply until it settles | ten of ten `same`, the harness not waiting on the worker |
| WK-3 restart (G-W2) | the worker stopped between its act and its receipt, then started | with `Keyed`: the move applied, one write; without: stale, the failure recorded |
| WK-4 missed events (G-W3) | the worker's subscription closed after a request; a pulling worker started from its cursor | the actuation acted on once, in sequence order; the move settles |
| WK-5 lone receipt (F-11 (d)) | the fixed sequence with U5b's application, and a query between each receipt and the next request | the query reads the move settled; under (c), queued |

Each runs on the round trip's node, CometBFT v0.38.17 on 127.0.0.1, one validator, each process by its own PID, waiting on the node's state, not on a clock.

**Not run in WP35, and why** (WP35-S3, on the acceptance review's G-5). C6 and C8 ran the worker across the games with the fixed sequences and none of these five. WK-1 tests the position half at the sending, which is contract text awaiting him (P-2, P-4, section 8), so the harness does not build it. WK-2 to WK-4 test G-W1 (ii), G-W2 and G-W3, page gaps whose picks are built at phase 4 (the held reply is P-1's, a `Keyed` system of record and a pulling worker are the engine's); R-7 asks no proof of a page gap. WK-5 tests F-11's (d), text P-3, awaiting him; (c) is proved in section 5.3. So all five are phase 4's proof plan, run once he has ruled on P-1 to P-4 and the engine builds the worker.

## 8. Proposed contract text, for his review (R-15)

- **P-1, C-B5.37 (F-3; the packet's A3 (b)).** In place of "A write resolves atomically in its call: the call is replied to once its request is resolved at its index, or, under C-B5.35's *settle first*, once its wait ends, with the decision and the move's state (C-B5.25); with nothing declared that is at once, and under a declared batch rule the call waits for its batch." read: "A write is replied to once its request is resolved at its index, or, under C-B5.35's *settle first*, once its wait ends, with the decision and the move's state (C-B5.25): applied or stale where its receipt came within that resolution, and otherwise queued, the move reaching applied or stale at its receipt's later index (C-B5.27), which its actor reads by reading the case. The rig may hold the reply until that receipt settles the move, within a bound the custodian provisions, and reply with the settled state, or queued at the bound. With nothing declared the resolution is at once, and under a declared batch rule the call waits for its batch." The test column's "Under the null, a write's result comes back in its own call" no longer stands; it reads: "Under the null, a write's call returns its decision and the move's state: applied or stale where its receipt came within the resolution, or where the rig held the reply until it came; otherwise queued, the move settling at its receipt's index."
- **P-2, C-B5.14 (F-9).** In place of "is asked to still hold at actuation, and each write is conditional on the tokens of its consistency scope" read: "is asked to still hold at actuation: the position where the base sends the actuation, at the sending index, and each observation by the system of record, each write being conditional on the tokens of its consistency scope". After "one mismatch refuses the whole write (C-B1.6)." add: "A position that another move changes while a move on the case is queued is for the game to guard, through the status (C-B5.16)." In the test column, "Change the case's position in between by another applied action: stale" reads "between the check and the sending".
- **P-3, C-B5.31 (F-11).** In place of "With nothing declared, each request closes the batch that holds it and every signal received before it." read: "With nothing declared, each request closes the batch that holds it and every signal received before it, and a receipt with no request after it closes the batch that holds it, as the cannot be determined entered at a job's bound does, so that its move settles at its own index without waiting on a later request." In the test column, "a receipt alone waits for the next request" reads "a receipt alone clears in its own batch", and "a receipt then a request make one batch of two" reads "a receipt with a request already pooled make one batch of two", which is all it held on the node. **Under a declared criterion too** (his, since it touches C-P4.8's batches): a count rule holds a write's lone receipt until the count fills, and under W-1 every write has one. So after the sentence above, add: "Under any declared criterion, a receipt received with no request pooled closes the batch that holds it in the same way." With requests pooled, the receipt joins their batch and settles first when it closes (C-B5.27), so no count is cut short. If he declines, (c) stands with no text, and under a count the receipt waits for the batch, as the write's call does (C-B5.37).

- **P-4, C-B5.35's first test line (F-9 under the batch's state).** After "the second is found stale at actuation and writes nothing" add: "where the first changed a record the second read; where it changes only the case's position, which moves at the first's receipt, the second passes the position half at its sending, and a guard on the status (C-B5.16) refuses it." The clause's own text needs none: it actuates in sequence order under C-B5.14, which P-2 revises.

**Readings for him**, with no text: C-B2.6's "its taking" read as the move's resolution (section 2.4); C-B1.2's identity sentence read as being about a new write, not the same actuation delivered twice (section 6). C-B1.2, which the packet's A3 lists, is handled by that reading: a mismatch still refuses a write and the base still finds the move stale (C-B5.14, revised by P-2), so no text is proposed.

## 9. The clauses touched

Read, not edited: C-B5.25, C-B1.15 (F-3, F-10); C-B5.37, C-B5.14, C-B5.35, C-B5.27, C-B5.16 (W-1's and G-W1's); C-B5.31, C-B5.34, C-B5.30 (F-11); C-B1.2, C-B1.6, C-B1.14 and C-B1's interface (G-W2); C-B5.26, C-B5.29 (the key and the nonce); C-B2.6, C-B5.28 (the taking). Proposed text: C-B5.37 with its test column, C-B5.14, C-B5.31, and C-B5.35's first test line (section 8).
