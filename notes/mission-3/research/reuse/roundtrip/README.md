# The CometBFT round trip (WP33)

The fishery's fixed sequence (`../proofs/README.md`, section 1), driven through one pinned CometBFT node by a Python ABCI++ application, and its outcomes compared with the base's.
The node runs on localhost only, under the engine's operating profile (no gas, blocks on traffic, one validator, first in first out).
It is evidence for phase 4's trade, not product: nothing in `spec/` or `tests/` imports it (`work-packages/WP33-scope-of-work.md`).

## How to run

The whole proof and its tests are one command, from anywhere:

```sh
sh notes/mission-3/research/reuse/roundtrip/run.sh
```

It fetches the pinned release into `${XDG_CACHE_HOME:-$HOME/.cache}/byoo-cometbft`, checked against the release's published checksum, and the tag's message definitions beside it, checked against `size.md`. Then it runs the tests with the locked pytest and every pinned package (default 6; `uv.lock` and `pyproject.toml` unchanged): grpcio-tools 1.86.1, grpcio 1.86.1 and protobuf 7.37.1 for the bindings, websockets 17.4 for the worker. Last come the comparison (`compare.py`) and the comparison with the actuator worker (`compare_worker.py`). It takes about a minute and a half once the release is cached.

The latency run is its own command (section Latency), about 8 minutes at the tag's `timeout_commit` of 1 s and 1 to 2 minutes at 0 s or 10 ms; `--timeout-commit` sets the node's wait, and without it the tag's 1 s stands:

```sh
uv run --frozen --with grpcio-tools==1.86.1 --with grpcio==1.86.1 --with protobuf==7.37.1 \
    python notes/mission-3/research/reuse/roundtrip/latency.py --timeout-commit 10ms
```

## Method

**The tag:** v0.38.17, the ACE's ruling (`work-packages/WP33-decisions.md`, Fri 01 Jan 2027, 00:36; `node/TAG.md`): the latest stable release, v0.40.1, publishes no binary (finding F-1, `findings.md`).
The gap: v0.38.17 is nine patch releases behind v0.38.27, the newest of its line, whose notes mark it as carrying important security fixes.
The proof runs on localhost only, with no outside peer, so the gap bears little on it; an adoption would take the supported line's current patch.

**The bindings** (`bindings/`, WP33-U3; their cost in `size.md`).
The messages and the service are generated from the tag's definitions (`size.md` lists each file with its SHA-256) by the protobuf compiler of `grpcio-tools`, run as a Python package by the command in `bindings/generate.py`, which heads every generated file; `tests/test_generate.py` regenerates them and compares the bytes.
Two imports are not in the tag's source (R-2).
`google/protobuf/timestamp.proto` and `duration.proto` are the copies bundled in grpcio-tools 1.86.1, with its compiler, libprotoc 35.1.
`gogoproto/gogo.proto` is not used: the tag takes it from the Buf registry (`proto/buf.yaml`, `buf.build/cosmos/gogo-proto`; its Go module is `github.com/cosmos/gogoproto` v1.7.0 in `go.mod`), and neither is a release already allowed.
Its options are stripped instead, by `generate.strip_gogoproto`, tested: every one of them governs Go code generation only (pointers, Go names, Go time types, equality methods, JSON tags; https://github.com/cosmos/gogoproto/blob/v1.7.0/extensions.md, read Fri 01 Jan 2027), none the wire format, so every field, number and type stays the tag's.

**The transport** is CometBFT's TCP connection with each message prefixed by its length as an unsigned varint (`bindings/framing.py`, as `abci/types/messages.go` at the tag writes and reads it), served by `bindings/server.py` at the node's `proxy_app`, 127.0.0.1.
The tag's client-server section (https://github.com/cometbft/cometbft/blob/v0.38.17/spec/abci/abci++_client_server.md, read Fri 01 Jan 2027) offers both transports to an application not written in Go: gRPC as the easier where a gRPC library exists, at a significant cost in performance, and the length-prefixed connection for higher performance; the node's configuration defaults to the latter.
So gRPC is not the plain path, and the length-prefixed connection is chosen: latency is measured (R-6), and it needs no gRPC library at run time (the generated service module is never imported).

**The smoke test** (`tests/test_smoke.py`): a minimal application, answering every call with an empty result, runs at the node's `proxy_app`; the node commits one block carrying one transaction. It passes (run of Fri 01 Jan 2027, 01:00: 28 passed, the trace).

**The application** (`app/fishery_app.py`, WP33-U4) runs the fishery's rules by importing `spec/` and `tests/contract_examples/fishery.py` unchanged (default 5), its state and the emulated world in memory for one run.
`CheckTx` is entry: a request `spec/`'s intake refuses by its form is refused there, its kind in the log and the code, and takes no index (C-B5.29); a request for a case not held passes entry and is refused at its index, which it keeps (C-B5.7; F-4, since U7).
`PrepareProposal` closes the batch under the null: the mempool's order up to and including the first request, so each block carries one request (C-P4.10); `ProcessProposal` accepts that shape.
`FinalizeBlock` fixes each item's sequence index and resolves each request as `spec/` does, returning its events and the hash of the state as the block's app hash (at v0.38 `Commit` returns only a retain height).
Receipts, the system of record's reachability and outside changes enter as their own transactions, the prior-art pattern (`prior-art.md`), and wait for the next request, as the null holds a signal (C-B5.31); receipts and requests take sequence indices, the emulated world's inputs none.
An outside change is a non-empty object holding no NaN or infinity, which `spec/`'s hash cannot take: one that holds either has no form, refused at `CheckTx`, left out, rejected, and in a faulty proposer's block given code 1, never hashed (WP36-K5).
The node runs with no transaction cache (`[mempool] cache_size = 0`; finding F-2).

**The comparison** (`compare.py`): the fixed sequence's ten calls played on the base, as WP32's Hypothesis script plays its base column, and through the node, each transaction broadcast over the RPC on 127.0.0.1 and waited on until committed.
Each line gives the outcome from both in the same columns (decision, refused by, the reply's move state per C-B5.25, the index $n$, the gauges' reading), marks it same or DIFFERS, and gives the request's block and sequence index; the exit status is 1 if any line differs.
`tests/test_compare.py` checks that altering one outcome makes that line, and only it, differ, and the exit status 1 (R-4).
The node's column is the committed transaction's result read back over the RPC (`broadcast_tx_commit`'s `tx_result.data`); events and the app hash are not compared, and both columns share the application module's `inputs` and `outcome`. Both run `spec/`'s rules, so the comparison tests the engine's path (entry, the batch, the indices, the commit), not an independent reading of the rules.

## Result

`run.sh`'s run of Fri 01 Jan 2027, 03:52 to 03:54 (WP33-U8, after U7), pasted whole, both comparisons in it; the cache's two lines show the cache variable in place of the home folder, the three lines uv prints while it builds the worktree's environment are left out, and the last line is `run.sh`'s exit status:

```text
Fri Jan  1 03:52:44 EST 2027
${XDG_CACHE_HOME:-$HOME/.cache}/byoo-cometbft/v0.38.17/cometbft
${XDG_CACHE_HOME:-$HOME/.cache}/byoo-cometbft/v0.38.17/proto
............................................................             [100%]
60 passed in 51.16s
call                                | base (spec/)                             | node (CometBFT v0.38.17)
                                    | decision  refused by   move      n gauges | decision  refused by   move      n gauges |
open_season                         | admitted  -            applied   0      - | admitted  -            applied   0      - | same    block 2 seq 0
harvest 4 h1 unreachable            | admitted  -            queued    1  52.00 | admitted  -            queued    1  52.00 | same    block 5 seq 1
harvest 4 h1 +deferred(h1)          | admitted  -            queued    2      - | admitted  -            queued    2      - | same    block 7 seq 3
harvest 3 h2 +mismatch(h1)          | admitted  -            applied   3  52.00 | admitted  -            applied   3  52.00 | same    block 9 seq 5
harvest 4 outside=30                | admitted  -            stale     4  61.50 | admitted  -            stale     4  61.50 | same    block 12 seq 6
harvest 4                           | admitted  -            applied   5  30.00 | admitted  -            applied   5  30.00 | same    block 13 seq 7
harvest 4                           | refused   under_quota  -         6  26.00 | refused   under_quota  -         6  26.00 | same    block 14 seq 8
harvest 3 +done(h9)                 | admitted  -            applied   7  26.00 | admitted  -            applied   7  26.00 | same    block 16 seq 10
harvest 1                           | refused   under_quota  -         8  23.00 | refused   under_quota  -         8  23.00 | same    block 17 seq 11
harvest 4 h1                        | admitted  -            stale     9      - | admitted  -            stale     9      - | same    block 18 seq 12

10 calls, 0 differ
CometBFT v0.38.17, the actuator worker outside FinalizeBlock
call                        | base (spec/)                             | reply   | settled through the worker
                            | decision  refused by   move      n gauges | move    | decision  refused by   move      n gauges |
open_season                 | admitted  -            applied   0      - | queued  | admitted  -            applied   0      - | same    block 2, receipt 3
harvest 4 h1 unreachable    | admitted  -            queued    1  52.00 | queued  | admitted  -            queued    1  52.00 | same    block 4
harvest 4 h1 +deferred(h1)  | admitted  -            queued    2      - | queued  | admitted  -            queued    2      - | same    block 6
harvest 3 h2 +mismatch(h1)  | admitted  -            applied   3  52.00 | queued  | admitted  -            applied   3  52.00 | same    block 8, receipt 9
harvest 4 outside=30        | admitted  -            stale     4  61.50 | queued  | admitted  -            stale     4  61.50 | same    block 10, receipt 11
harvest 4                   | admitted  -            applied   5  30.00 | queued  | admitted  -            applied   5  30.00 | same    block 12, receipt 13
harvest 4                   | refused   under_quota  -         6  26.00 | -       | refused   under_quota  -         6  26.00 | same    block 14
harvest 3 +done(h9)         | admitted  -            applied   7  26.00 | queued  | admitted  -            applied   7  26.00 | same    block 16, receipt 17
harvest 1                   | refused   under_quota  -         8  23.00 | -       | refused   under_quota  -         8  23.00 | same    block 18
harvest 4 h1                | admitted  -            stale     9      - | stale   | admitted  -            stale     9      - | same    block 19

10 calls, 0 differ
exit status 0
```

Every outcome is the base's, and the ten lines are WP32's (`../proofs/README.md`, section 2).
That needed one change to the node's profile: with its default transaction cache the node refused the fixed sequence's fourth call, a repeat sent byte for byte, before the application saw it (F-2).
Each request took its own block; the signals and the emulated world's inputs took theirs before it, since each transaction was waited on.
The sequence index counts receipts beside requests, so from the fourth call it runs ahead of $n$; both are the contracts' (C-B5.33, E-6).
In the second comparison the actuation leaves `FinalizeBlock` for the actuator worker: the five actuating calls reply queued and settle to the base's states on their receipts' blocks, which exercises W-1 (F-3; section The worker). A refusal at entry differs from `spec/` outside the sequence (F-4).

## The operating profile, tested on the game (WP33-U5)

Each point runs through the node to the fishery's application, in `tests/test_profile.py`; the configuration is `node/configure.py`, and U2's tests of it with the node's built-in application are `tests/test_node.py`.

| Point | What the test sends and reads | Result |
|---|---|---|
| R-5, no gas | a 50 kB transaction, then a small one: both committed with code 0, gas wanted and used zero, in the order sent; `CheckTx` reports no gas; `max_gas` is -1 in genesis | passes |
| R-6, blocks on traffic | three requests under the null: each in its own block, the request last. Then idle for 4 s, twice: the height is the last request's block plus one. That one is the empty block that carries the last app hash (`needProofBlock` in `consensus/state.go` at the tag); it changes no state, so no block follows | passes |
| R-7, one validator | the `validators` call and genesis: one validator | passes |
| R-8, no reordering | a count rule closing at three items (`FisheryApp(close_at=3)`, a test setting of `PrepareProposal`); nine requests sent at once: the block order is the order sent, at most three a block, and some block carries more than one. `CheckTx`'s response has no priority field at v0.38 | passes |
| F-2, no cache | one request sent twice, byte for byte: both reach the application and take their own sequence index | passes |

The fifth point is kept by the ACE's call (`WP33-decisions.md`, Fri 01 Jan 2027, 02:05): byoo's move identity (C-B5.26) is the only protection against duplicates, and F-2 names the two conditions that reopen it (several validators; untrusted submitters or an endpoint reachable from outside). The second point's block wait, `timeout_commit`, runs at the tag's 1 s as run here; the profile's provisional default is 10 ms (the ACE's call, `WP33-decisions.md`, Fri 01 Jan 2027, 02:38), traded in WP35-M1's L-5 page (`notes/mission-3/research/mitigations/profile.md`), which governs (section Latency; F-12).

**Finality on commit**, what C-B5's indices rest on (R-7): the tag's introduction (`docs/introduction/README.md`, section "Consensus Overview", https://github.com/cometbft/cometbft/blob/v0.38.17/docs/introduction/README.md, read Fri 01 Jan 2027) says validators never commit conflicting blocks at the same height while fewer than a third of them are faulty, and that a block is committed once more than two thirds precommit it. With one validator the block it commits is the only one at its height, and no later block replaces it. So an index fixed in a committed block is final, and the application needs no wait for forks.

**The batch close** (L-5): under the null, `PrepareProposal` closes a block at the mempool's first request; under a count rule it closes at the count. A count rule here caps a block; it does not hold a batch open until the count is met, which is not examined: a proposal left short would make an empty block at each round.

## Latency (R-6, default 8)

From the call to `broadcast_tx_commit` to its return, once the transaction is committed, over 200 harvests a run, each run on a fresh node, by the command in section How to run. Three settings of the node's wait after each commit, `timeout_commit`: the tag's 1 s, which the profile leaves unchanged, and 0 s and 10 ms (the ACE's call, `WP33-decisions.md`, Fri 01 Jan 2027, 02:06). "Empty blocks" counts the blocks after the season's block that carry no request, the proof block after the last harvest among them; the column was added in this unit.

**At 1 s**, the run of Fri 01 Jan 2027, 01:51 to 01:59, pasted whole. Its label "Darwin 26.5.2" is macOS 26.5.2 (the Darwin kernel is 25.5.0); `latency.py` now writes it as macOS:

```text
Fri 01 Jan 2027, 01:51 EST | MacBookPro18,2, Apple M1 Max, Darwin 26.5.2, Python 3.12.12
CometBFT v0.38.17, one validator, create_empty_blocks = false, timeout_commit = 1s, 200 harvests a run
| batch rule | senders | blocks | median (ms) | 95th percentile (ms) |
|---|---|---|---|---|
| null | 1 | 200 | 1038 | 1093 |
| null | 4 | 200 | 4160 | 4293 |
| count of 4 | 4 | 50 | 1036 | 1088 |
```

The same command rerun at Fri 01 Jan 2027, 02:26 to 02:34, for the empty blocks, gave 1 on each row, the proof block after the last harvest, with medians of 1044, 4162 and 1037 ms (the trace has it whole).

**At 0 s**, the run of Fri 01 Jan 2027, 02:22 to 02:24, pasted whole:

```text
Fri 01 Jan 2027, 02:22 EST | MacBookPro18,2, Apple M1 Max, macOS 26.5.2, Python 3.12.12
CometBFT v0.38.17, one validator, create_empty_blocks = false, timeout_commit = 0s, 200 harvests a run
| batch rule | senders | blocks | empty blocks | median (ms) | 95th percentile (ms) |
|---|---|---|---|---|---|
| null | 1 | 200 | 190 | 139 | 200 |
| null | 4 | 200 | 2 | 303 | 466 |
| count of 4 | 4 | 50 | 48 | 139 | 849 |
```

**At 10 ms**, the run of Fri 01 Jan 2027, 02:24 to 02:25, pasted whole:

```text
Fri 01 Jan 2027, 02:24 EST | MacBookPro18,2, Apple M1 Max, macOS 26.5.2, Python 3.12.12
CometBFT v0.38.17, one validator, create_empty_blocks = false, timeout_commit = 10ms, 200 harvests a run
| batch rule | senders | blocks | empty blocks | median (ms) | 95th percentile (ms) |
|---|---|---|---|---|---|
| null | 1 | 200 | 197 | 138 | 226 |
| null | 4 | 200 | 2 | 282 | 358 |
| count of 4 | 4 | 59 | 35 | 170 | 262 |
```

**Which setting the null's block per request (L-5) needs.** None for the block per request itself: at every setting each request took its own block, 200 blocks for 200 harvests, since `PrepareProposal` closes a block at its first request. The setting decides two things. First, the pace: the default's one-second figures are the wait, not the engine's speed. At 10 ms one sender's median reply is 138 ms and four senders' 282 ms, against 1,038 ms and 4,160 ms at 1 s, so the null serves about fourteen requests a second with four senders, not one. Second, where each block's app hash goes. The next block must carry it. At 1 s a sender waiting on each reply sends its next request inside the wait, and the hash rides on it (1 empty block in each run, the last). At 0 s and 10 ms the node makes that block first, so an empty block follows nearly every paced request (190 and 197 of 200). With four senders the mempool never empties: 2 empty blocks at 0 s and at 10 ms, 1 at 1 s.

**Does it hold at each setting?** Each request in its own block: yes, at all three. No empty block beyond the proof block: at 1 s, yes; at 0 s and 10 ms, yes under steady traffic (four senders), but under paced traffic each request has a proof block of its own. Each changes no state, and once traffic stops only one is made (R-6). A count of 4 gives four senders a reply at the pace of one block at any setting; at 10 ms a count caps a block without holding it open, so 59 blocks took the 200. At 0 s that row's 95th percentile, 849 ms, is a tail this single run showed and the 10 ms run did not; its cause was not examined. The trade of the wait is finding F-12; the round trip runs at the tag's 1 s as run, so `node/configure.py` and the profile's text are unchanged; the profile's provisional default is 10 ms (the ACE's call, `WP33-decisions.md`, Fri 01 Jan 2027, 02:38), traded in WP35-M1's L-5 page (`notes/mission-3/research/mitigations/profile.md`).

## The gaps (R-9)

Each is a test and a finding in `findings.md`, with its clause and the smallest change proposed; no contract is edited.

- **P-4** (F-5): readings enter as their own transactions, held apart by sensor, and combine only by a declared fusion, through the node with a test-only world model (`app/readings.py`); `spec/` has no form to declare a fusion.
- **L-6** (F-6): a refusal at entry is in no block; a replay of the stored blocks rebuilds the indices and the state, not the refusal's link. The loss is recorded; several nodes are not examined, by non-goal.
- **L-7** (F-7): the block's time lags the wall clock, by the idle spell before it; it serves C-P4.12, not C-P4.8, C-B2.6 or C-P4.11.
- **N-3** (F-8): `spec/` builds no fourth-form rule, so the re-judgment cannot run; the engine resolves a batch's requests in block order, which is what it needs.

## The worker (WP33-U5b)

`worker.md` runs the fixed sequence with the actuation moved out of `FinalizeBlock`, as the pattern the application follows has it: `app/worker_app.py` emits an event for each actuation, with C-B1.15's fields, and `app/worker.py`, subscribed over the node's websocket on 127.0.0.1 through websockets 17.4, acts on the emulated system of record and returns each receipt as its own transaction. `compare_worker.py` is the second comparison in section Result. Its method, its limits and the library's record are in `worker.md`.

## Findings

`findings.md` opens with an index of the twelve, each with its clause and the smallest change: F-1 to F-4 from the comparison, F-5 to F-8 from the gaps, F-9 to F-11 from the worker, F-12 from the latency at a shortened block wait. None edits a contract; each goes to his review.
