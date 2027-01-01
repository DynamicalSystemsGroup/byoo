# The engine's profile: binaries, duplicates, the byte bound and the block interval (F-1, F-2 with G-T2, L-4, L-5 with F-12)

WP35's mitigation page for the engine's operating profile (unit M1; `work-packages/WP35-scope-of-work.md`, D-5, G3; R-5 to R-8, R-12). Written on Fri 01 Jan 2027 from 02:36 (`TZ=America/New_York date`). One proof ran on WP33's harness, imported and not edited: `proofs/duplicates.py`, with its tests (section 2.6). Only the cached CometBFT v0.38.17 ran, on 127.0.0.1, with one validator, each node started and stopped by its own PID. No contract is edited (R-8). One point of contract text is proposed for his review (section 3). The unit's trace is `work-packages/WP35-M1-trace.md`. M5's page (`time.md`) and WP33-U6's runs (branch `WP33-U6` at `b79416eb0`: its README's Latency section and `findings.md` F-12) are read before their merges.

## 1. F-1: recent releases ship no binaries

**The gap** (`../reuse/roundtrip/findings.md`, F-1). No stable release after 3 Feb 2025 publishes a binary. The round trip runs v0.38.17, the last with one, ten patch releases behind v0.38.27 (5 Dec 2026). The tag's `CHANGELOG.md` lists, above v0.38.26, a security fix to the weighted median of block time (GHSA-xhmq-g59g-c4cv). It concerns a validator holding less than a third of the power, a case that cannot arise with one validator.

**Prior art** (each read Fri 01 Jan 2027, 02:37 to 02:40):

- [The releases](https://api.github.com/repos/cometbft/cometbft/releases): v0.40.1 and v0.38.27 were published on 5 Dec 2026, with no assets.
- [`docs/guides/install.md` at v0.38.17](https://github.com/cometbft/cometbft/blob/v0.38.17/docs/guides/install.md): `go install github.com/cometbft/cometbft/cmd/cometbft@<tag>`, or `make install` from a clone. The `go.mod` files ask for Go 1.22.11 at [v0.38.17](https://github.com/cometbft/cometbft/blob/v0.38.17/go.mod) and Go 1.25.0 at [v0.38.27](https://github.com/cometbft/cometbft/blob/v0.38.27/go.mod) and [v0.40.1](https://github.com/cometbft/cometbft/blob/v0.40.1/go.mod).
- [The project's images, `cometbft/cometbft`](https://hub.docker.com/r/cometbft/cometbft/tags): tags for v0.38.20 to v0.38.27, v0.39.4 and v0.40.1 among others, each for amd64 and arm64.

**Options, costed; none fetched or tried** (default 6):

| Option | What phase 4 does | Cost | New binary (his, R-15) |
|---|---|---|---|
| (a) Hold v0.38.17 | keep the last release with a binary | nothing now; falls behind the supported line's patches, and the gap widens at each release | no |
| (b) Build from source | `go install` at a pinned tag and commit, with the tag's Go version, recording the binary's SHA-256 | a Go toolchain in the build stage only (not in the running image); a rebuild at each patch; the build is byoo's to make reproducible | yes |
| (c) The project's image | take the binary from `cometbft/cometbft:<tag>`, pinned by digest, in a stage of byoo's two-stage Containerfile (S13) | a container builder, which S13 already uses; trust in the project's image build, checked by digest only | yes |

**Chosen (a default, not tried):** (a) for the round trip. For phase 4, (c) where byoo ships its image (S13, L-8), since it adds one stage and no toolchain, with (b) as the route where no container builder is at hand. Either needs his allowance for a new binary, asked at A1 with the engine's cost.

## 2. F-2 with G-T2: duplicates

### 2.1 The gap

F-2: the node's cache refuses a byte-identical repeat, so the cache is off (`[mempool] cache_size = 0`; `WP33-decisions.md`, 02:05). G-T2 (M5's page, section 1): with the cache off, the mempool still drops a transaction byte-identical to one it holds. `CheckTx` runs and answers code 0, and the broadcaster is told so. Then the `txsMap` check in `resCbFirstTime` finds the same key and does not add it ("transaction already there, not adding it again": `mempool/clist_mempool.go` at v0.38.17). So two identity-less calls sent in the same bytes become one move, against C-B5.26, if the second arrives while the first is pooled. This happens under a batch held open by a count or a time. It happens under the null too, inside the round between the first's `CheckTx` and the commit that removes it (about a second at the tag's `timeout_commit`). That case is derived from the code and was not run; the proof runs the held batch. The second call leaves no record, since `CheckTx` is not replicated (F-4, F-6).

### 2.2 Prior art

Each read Fri 01 Jan 2027, 02:37 to 02:40.

| # | Source | What it shows |
|---|---|---|
| D-1 | CometBFT v0.38.17, [`mempool/clist_mempool.go`](https://github.com/cometbft/cometbft/blob/v0.38.17/mempool/clist_mempool.go) | The cache check comes before `CheckTx`. The `txsMap` check comes after it, whatever the cache holds. `Update` puts each committed transaction in the cache and removes it from the pool |
| D-2 | CometBFT v0.38.17, [`spec/abci/abci++_app_requirements.md`](https://github.com/cometbft/cometbft/blob/v0.38.17/spec/abci/abci++_app_requirements.md), Replay Protection | The mempool's protection against duplicates is best effort and guarantees nothing; the application implements its own |
| D-3 | CometBFT v0.38.17, [ADR-111, the `nop` mempool](https://github.com/cometbft/cometbft/blob/v0.38.17/docs/architecture/adr-111-nop-mempool.md), and `mempool/nop_mempool.go` | Built into the tag. The application stores and proposes the transactions itself, and the RPC's broadcast fails. A configuration with `nop` and `create_empty_blocks = false` is refused |
| D-4 | Cosmos SDK, [ADR-070, unordered transactions](https://github.com/cosmos/cosmos-sdk/blob/main/docs/architecture/adr-070-unordered-account.md) | Beside the per-account sequence (ordered, and stalled by a gap), a transaction may carry a timeout. Its sender and timeout are kept in state until that time and refused if seen again, and the timeout has an upper bound, so the stored set stays small |
| D-5 | IETF, [draft-ietf-httpapi-idempotency-key-header-07](https://datatracker.ietf.org/doc/draft-ietf-httpapi-idempotency-key-header/) (15 Oct 2025) | The client gives a key where a repeat must not act twice, and the resource judges repeats by that key. The transport's bytes are not the test |
| D-6 | CometBFT v0.38.17, [`docs/core/running-in-production.md`](https://github.com/cometbft/cometbft/blob/v0.38.17/docs/core/running-in-production.md), DoS Exposure | Do not expose a validator's RPC. Where it must be exposed, use rate limiting and authentication in a reverse proxy, and expose only the endpoints needed |

**What they teach.** Duplicate protection is the application's, judged by a key the caller gives (D-2, D-4, D-5). That key is byoo's move identity (C-B5.26). The engine's byte-level dedupe cannot tell a retry from a second call, and at v0.38.17 part of it (`txsMap`) cannot be switched off while the mempool stays (D-1, D-3).

### 2.3 The trade

Criteria: (1) two identity-less calls are two moves (C-B5.26); (2) a retry with an identity reaches the rules and gets the first move's state (C-B5.26, C-B5.36); (3) every call reaches the application and leaves a record (C-B5.29); (4) it holds under the null and under held batches; (5) its cost.

| Option | (1) | (2) | (3) | (4) | (5) Cost |
|---|---|---|---|---|---|
| (a) cache on | no | no: "tx already exists in cache" | no | no | none |
| (b) cache off, no nonce (today) | no, inside the pool window (G-T2) | yes, though a byte-identical retry while pooled is dropped into the first's hash | no, for the dropped call | no | none |
| (c) cache off, a per-submission nonce at intake (the ACE's option) | yes | yes | yes | yes | about 30 bytes a transaction; intake adds the nonce; `CheckTx` refuses a request transaction with none, as a transaction of no known form (code 1, below byoo's refusals, as today) |
| (d) the application judges repeats, no nonce | no: the dropped copy never reaches `FinalizeBlock`; re-adding it in `PrepareProposal` from `CheckTx` counts is not replicated, and rechecks confuse it | yes | no | no | fragile |
| (e) the `nop` mempool (D-3) with byoo's own pool | yes | yes | yes | yes | a block each round for ever (`create_empty_blocks` must be on), giving up PC1's second point; byoo builds the pool and the broadcast |
| (f) a per-actor sequence (D-4's ordered path) | yes | a retry reuses its number | yes | yes | it imposes per-actor order, which C-P4.11 makes a declared rule with none as the null; a gap stalls the actor |
| (g) a nonce with the cache on | yes, if every submission carries one | yes, a retry having a new nonce | for nonced calls | yes | an echo of the same bytes is refused before the application, best effort (D-2) |

**Chosen: (c).** Intake, the custodian's path into the node, gives every submission it makes a fresh random nonce (8 bytes as 16 hex digits, as in the proof) inside the transaction. That includes signals: receipts and readings too, since two byte-identical readings would also merge under `txsMap` (C-B1.16). `CheckTx` refuses a submission with no nonce. The nonce is not the move's identity. The rules never read it. Under the null and one validator it is not kept in the state and not hashed into the app hash. It stays in the block, so a replay sees the same bytes. Each submission's bytes differ, so `txsMap` never merges two calls. A retry is a new submission with a new nonce: it reaches `FinalizeBlock`, and intake's identity rule returns the first move's state (C-B5.26), as the proof shows. One application rule completes it, designed here and not shown by the proof. Where a repeat with the same actor, case and identity falls in the same batch as the request it repeats, `FinalizeBlock` joins it to that request: it takes no index, and both calls get that request's one result (C-B5.36). Without the nonce the mempool does this only for byte-identical repeats, by accident. M5's clock item keys each arrival by transaction hash (`time.md`, section 4), and with the nonce no two submissions share a hash by construction.

### 2.4 The 02:05 call, re-traded under the 02:22 rule

**The record** (`WP33-decisions.md`, 02:05 and its correction, the ACE's): the cache stays off, and the move identity is the only duplicate protection. The reasons: the cache judges bytes, not identity; it refuses retries; a refused call leaves no record; and the cache is best effort. Refused: a nonce on every call with the cache kept on, "because it still refuses retries, which are byte-identical on purpose". The row rests on one more premise: with the cache off, two identity-less calls are two moves.

**The evidence.** G-T2 from the code (D-1), and the proof's run in section 2.6. With the cache off and no nonce, two identity-less calls in one held batch were one transaction and one move (n 1). With the nonce they were two moves (n 1 and n 2).

**Rescored, the old position kept as the record:**

| Option | 02:05's reading | Now |
|---|---|---|
| cache on | refused: retries and second calls refused, with no record | unchanged |
| cache off | chosen: every call reaches `CheckTx`; identity judges repeats | criterion (1) fails inside the pool window (G-T2); chosen only with the nonce |
| a nonce per call, cache on | refused: the nonce is kept on a retry, so the cache refuses the retry | a nonce given per submission is new on each retry, so that reason no longer holds. It becomes (g), the designed answer to revisit trigger 1 (section 2.5) |
| cache off, a nonce per submission | not considered | **chosen** |

**Result: an amendment, not a flip.** The cache stays off, and the move identity stays the only protection against duplicate calls. The nonce is no protection: it keeps the engine from merging calls. The 02:05 premise does not hold on its own, so the profile gains a sixth point, a nonce per submission at intake. The refused alternative's reason falls for a per-submission nonce. **For the packet:** 02:05 amended by (c), and (g) moved from refused to trigger 1's answer. No contract's meaning changes, since the contracts name no transaction. The nonce is a low-level call, the ACE's.

### 2.5 The two revisit triggers, designed

1. **More than one validator.** With the cache off, a peer's gossip of a pooled transaction runs `CheckTx` again. A late gossip of one already committed is pooled again and can be proposed again, and for an identity-less request that would be a second move. The answer is (g) with D-4's pattern. Turn the cache on, which damps re-checks and re-gossip; with nonces it never refuses a genuine call. The guarantee comes from the state: the nonce carries an expiry instant under a declared upper bound. The application keeps each committed nonce in the replicated state until that expiry, pruned at each block by M5's clock item. This is added replicated state and the ACE's default. The packet marks it for his review if he reads it as changing a contract. A nonce already committed, or past its expiry, is refused in `CheckTx` and passed over in `FinalizeBlock`. An echo passed over is the same submission, not a call, so it takes no index and no refusal type. If he reads an echo as a call, that point is his (R-15). The cost of running without the cache is measured again before such a rig is built, as the 02:05 row asks.
2. **Untrusted submitters, or an endpoint reachable from outside.** The cache never damped a deliberate flood: a flood needs only to change one byte, and with nonces every transaction differs anyway. The answer follows D-6. The node's RPC stays on 127.0.0.1, and byoo's intake beside it is the only way in. Intake caps connections before identification; a connection dropped there is a transport failure, and no call has yet been made. It identifies each caller (C-B5.2) and paces each actor by a token bucket. A call over the actor's rate waits at intake rather than being refused, so entry adds no refusal type (C-B5.29). CometBFT's bounds stay as the last line: the pool's 5,000 transactions and 1 GB (`config/config.go` at the tag), and the RPC's connection limit, set lower than its default of 900. Refusing by rate rather than pacing would add a refusal type, and that is his (R-15); it is not proposed.

**Since C7c** (WP35-C7d, Fri 01 Jan 2027, run at 08:39). Trigger 1's expiry now runs under one validator, on the coverage harness's carrier (`../reuse/roundtrip/coverage/carrier.py`). Entry binds an instant, now plus the custodian's window, under its tag beside the nonce. `CheckTx` refuses an item past its instant, against the wall clock, with code 5 and log `expired`, as it refuses an untagged one: no refusal type, no record and no index. The committed nonces are kept in the state with their instants, in the app hash, and pruned at each block where the instant is before the block header's time; that time is in the block, so a replay rebuilds the same set, and a pruned nonce, being past its instant, is still refused. The judgement against the block's time in `PrepareProposal`, `ProcessProposal` and `FinalizeBlock`, and C5's clock item, follow in a further unit. A game's shortening of the window would be new contract text, his (R-15), and is not built (`matrix-c7d.md`, beside the carrier).

### 2.6 The proof

`proofs/duplicates.py`, on WP33's node, application and bindings, imported. `HeldCount` is the fishery's application under a count rule that holds the batch open until its count is pooled, proposing nothing short of it. Tests first (`proofs/test_duplicates.py`, 6 passed). The command, from the repository's root:

```sh
uv run --frozen --with grpcio-tools==1.86.1 --with grpcio==1.86.1 --with protobuf==7.37.1 \
    python notes/mission-3/research/mitigations/proofs/duplicates.py
```

The run of Fri 01 Jan 2027, 02:45, pasted whole:

```text
Fri 01 Jan 2027, 02:45 EST | CometBFT v0.38.17 | count of 4

with a nonce: no
| sent | CheckTx code | hash |
|---|---|---|
| open_season | 0 | 947E4994DA82 |
| harvest 1 (no identity) | 0 | 13D1A1ED9BB5 |
| harvest 1 (no identity) | 0 | 13D1A1ED9BB5 |
| harvest 1 f0 (filler) | 0 | 82C7A0D396F6 |
| harvest 1 f1 (filler) | 0 | FA5724DD3134 |
new CheckTx calls before the fillers: 3
empty blocks in 4 s held short of the count: 3
| block | seq | action | identity | n | move |
|---|---|---|---|---|---|
| 7 | 0 | open_season | None | 0 | applied |
| 7 | 1 | harvest | None | 1 | applied |
| 7 | 2 | harvest | f0 | 2 | applied |
| 7 | 3 | harvest | f1 | 3 | applied |

with a nonce: yes
| sent | CheckTx code | hash |
|---|---|---|
| open_season | 0 | 6570F6071C69 |
| harvest 1 (no identity) | 0 | F41BAC292D44 |
| harvest 1 (no identity) | 0 | 8C3D0AFAA03B |
| harvest 1 f0 (filler) | 0 | C2D7E559FD32 |
new CheckTx calls before the fillers: 3
empty blocks in 4 s held short of the count: 3
| block | seq | action | identity | n | move |
|---|---|---|---|---|---|
| 5 | 0 | open_season | None | 0 | applied |
| 5 | 1 | harvest | None | 1 | applied |
| 5 | 2 | harvest | None | 2 | applied |
| 5 | 3 | harvest | f0 | 3 | applied |
held one harvest under a count of 2, timeout_commit 1s: 0.8 empty blocks a second
held one harvest under a count of 2, timeout_commit 10ms: 13.8 empty blocks a second

retry under a new nonce (the null):
hash 77971A9F65BD seq 1 n 1 move applied world {'bay/stock': 39.0, 'bay/catch': 1.0, 'bay/quota': 10.0}
hash 22BEA261E05B seq 2 n 2 move applied world {'bay/stock': 39.0, 'bay/catch': 1.0, 'bay/quota': 10.0}
```

**What it shows.** Without the nonce, both calls reached `CheckTx` and both callers were told code 0, under one hash. The batch carried one harvest with no identity: G-T2, one move where C-B5.26 makes two. It needed a second filler to reach its count of 4. With the nonce, the two calls had two hashes and became two moves, at n 1 and n 2. The retry under a new nonce reached the application (seq 2) and got the first move's state, and nothing actuated: the catch stayed at 1. While held short of its count, the node made an empty block each round (section 4).

### 2.7 The clauses touched

Read, not edited: C-B5.26, C-B5.29, C-B5.36, C-P4.11. No contract text is proposed here.

## 3. L-4: the block's byte bound returns (C-P4.8)

**What the engine bounds** (`types/params.go` and `config/config.go` at v0.38.17, read 02:38). The block's `max_bytes` is 22,020,096 (21 MB) by default; -1 means 100 MB. `PrepareProposal` receives what is left after the header as `max_tx_bytes`, and the fishery's application already stops there. A transaction over `[mempool] max_tx_bytes` (1 MB) is refused by the mempool before `CheckTx` ("tx too large"), and the RPC's body limit is 1 MB. The fixed sequence's transactions are under 200 bytes, and R-5's 50 kB the largest tested.

**What the profile sets.** The tag's defaults: 21 MB a block and 1 MB an item, stated as the profile's physical values. No gas (PC1's first point) and no other bound.

**What byoo does at the block's bound.** The bound never closes a batch. C-P4.8 still refuses a byte criterion, and its note ("a byte or cost bound is phase 4's, physical") is met here. A batch the bound cuts goes on in the next block, before any item of the next batch, with its signals first (C-P4.10). Its requests are resolved in the block that carries its last item where they read the batch's state (C-P4.13, C-B5.35). Under the null read they may be resolved as they come, one after another. Where a batch ends can be derived from the blocks: under the null at its request, under a count at the count, and under a time at M5's clock item. So a replay rebuilds it, and `ProcessProposal` refuses a block that opens a batch while the last is unfinished. The cost is a round for each cut. At byoo's sizes, 21 MB holds over 100,000 items, so a cut needs a count or time batch of that size. **No clause changes for the block.**

**The item's bound changes one.** The base has no item bound, so a call over 1 MB is admitted by `spec/` and refused by the engine before `CheckTx`, leaving no record and taking a refusal outside C-B5.29's. Intake, beside the node, checks the size before it broadcasts. Either it refuses such a call at entry, with a record, which gives intake's form a check the contract lacks. Or the oversize is left as a transport failure, with no record, as an unreachable node is. The first is chosen, and it needs text. **Proposed text, for his review (R-15)**, added at the end of C-B5.6: "A call whose encoded form exceeds the rig's declared item bound, a physical value of the engine's profile, is refused as a conformance finding at entry, naming the check (intake) and the kind, never the value."

## 4. L-5 with F-12: the batch and the block interval

**The gap.** L-5: a batch closes with the consensus round, and under the null each request is a block (C-P4.8, C-B5.31, C-P4.13). F-12 (WP33-U6, `b79416eb0`, not yet merged): the null's block per request runs at the pace of the block wait, and a short wait adds an empty block after each paced request. M5's evidence (`time.md`, P-3): at v0.38.17 `Update` signals transactions available after each commit while the pool is not empty, so a held batch makes an empty block every round until it closes. This page's proof measures it.

**Prior art.** U6's runs at `timeout_commit` 1 s, 0 s and 10 ms (its README's Latency section, the runs of 01:51, 02:22 and 02:24), 200 harvests a run:

| Wait | Null, one sender: median, empty blocks | Null, four senders: median, empty | Count of 4, four senders: median, blocks |
|---|---|---|---|
| 1 s | 1,038 ms, 1 | 4,160 ms, 1 | 1,036 ms, 50 |
| 0 s | 139 ms, 190 | 303 ms, 2 | 139 ms, 50 |
| 10 ms | 138 ms, 197 | 282 ms, 2 | 170 ms, 59 |

D-1's `Update`. D-3's note that the "do not create empty blocks" path is hardly used in production, and that with it an app hash refers to the block before. [`next_block_delay` in v0.40.1's ABCI](https://github.com/cometbft/cometbft/blob/v0.40.1/spec/abci/abci++_methods.md) (read 02:39): the application sets the wait after each block. It is absent from v0.38.17 and v1.0.1, and v0.40.1 ships no binary (F-1). This page's proof (section 2.6): one harvest held under a count of 2 gave 0.8 empty blocks a second at 1 s and 13.8 at 10 ms.

**What each batch rule needs:**

- **The null** needs a block per request, and it holds at every wait: 200 blocks for 200 harvests. The reply is the wait plus about 0.13 s. At a short wait, each paced request is followed by an empty block that carries its app hash.
- **A count or a time** needs the batch held open. While held, the node makes an empty block each round: about one a second at 1 s, and about 14 a second at 10 ms, which is some 50,000 an hour. A count never met holds for ever, in the base as on the node, but only the node makes blocks meanwhile. The close follows the rule, and the block carrying the batch comes within a round after it (M5's clock item for time).

**F-12's trade, rescored with the held batch** (U6's table kept as the record in `findings.md`, F-12):

| Option | Under the null | Under a held count or time | Verdict |
|---|---|---|---|
| (a) the tag's 1 s | 1.04 s a reply; about one request a second | about 1 empty block a second while held | good for held batches, slow for the null |
| (b) 10 ms (F-12's pick) | 0.14 s a reply; up to twice the blocks | about 14 empty blocks a second while held | good for the null, costly for held batches |
| (c) a wait per rig, from its batch rule | 10 ms under the null | about the close delay the game tolerates (1 s by default), since the close lags by at most a round | **chosen** |
| (d) `next_block_delay` (v0.40.1) | short after a request | the wait set to the next due instant, with no empty blocks while held | best, but a new binary (his, R-15; F-1) |
| (e) keep held items out of the pool, or the `nop` mempool (D-3) | as today | no signal while held, but `nop` forces a block every round for ever; an own pool means the broadcast is byoo's | refused |

**Result.** F-12's (b) stands for the null. With the held batch's cost in the table, the profile chooses (c): `timeout_commit` is set per rig from its batch rule, with (b)'s 10 ms as the null's value. This bears on F-12's recommendation, which names 10 ms for phase 4 as a whole. **For the PM:** F-12's pick is refined, not flipped, once U6 merges. No clause changes: C-P4.8 and C-B5.31 name closes, not blocks.

**Does PC1's "blocks only on traffic" hold as worded?** No. PC1's second point reads "blocks made only when there is traffic, the block time and the batch close following the game's batch rule". Under the null it holds, apart from the empty block that carries each app hash. Under a held count or time the node makes blocks while items wait, but the block time follows the round, not the batch rule. **Proposed text for the profile's second point** (the ACE's default; no contract): "(2) Blocks only while something waits. With nothing pooled and no app hash to carry, no block is made (`create_empty_blocks = false`). While items are pooled, the node makes a block each round. A block carries a batch once the game's batch rule closes it, and it is empty while a count or time holds the batch open. One empty block carries the last app hash after traffic. `timeout_commit` is set per rig from the batch rule: 10 ms under the null (F-12), and under a count or time the close delay the game tolerates, since each round held costs an empty block. The latency is measured (WP33-U5, U6)."
