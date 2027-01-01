# The CometBFT round trip (WP33)

The fishery's fixed sequence (`../proofs/README.md`, section 1), driven through one pinned CometBFT node by a Python ABCI++ application, and its outcomes compared with the base's.
The node runs on localhost only, under the engine's operating profile (no gas, blocks on traffic, one validator, first in first out).
It is evidence for phase 4's trade, not product: nothing in `spec/` or `tests/` imports it (`work-packages/WP33-scope-of-work.md`).

**How to run**, from anywhere: `sh notes/mission-3/research/reuse/roundtrip/run.sh`. It fetches the pinned release into `${XDG_CACHE_HOME:-$HOME/.cache}/byoo-cometbft`, checked against the release's published checksum, and the tag's message definitions beside it, checked against `size.md`; then it runs the tests with the locked pytest and the bindings' three pinned packages (default 6; `uv.lock` and `pyproject.toml` unchanged):

```sh
uv run --frozen --with grpcio-tools==1.86.1 --with grpcio==1.86.1 --with protobuf==7.37.1 \
    pytest notes/mission-3/research/reuse/roundtrip/tests -q
```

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
`CheckTx` is entry: a request `spec/`'s intake refuses is refused there, its kind in the log and the code, and takes no index (C-B5.29).
`PrepareProposal` closes the batch under the null: the mempool's order up to and including the first request, so each block carries one request (C-P4.10); `ProcessProposal` accepts that shape.
`FinalizeBlock` fixes each item's sequence index and resolves each request as `spec/` does, returning its events and the hash of the state as the block's app hash (at v0.38 `Commit` returns only a retain height).
Receipts, the system of record's reachability and outside changes enter as their own transactions, the prior-art pattern (`prior-art.md`), and wait for the next request, as the null holds a signal (C-B5.31); receipts and requests take sequence indices, the emulated world's inputs none.
The node runs with no transaction cache (`[mempool] cache_size = 0`; finding F-2).

**The comparison** (`compare.py`): the fixed sequence's ten calls played on the base, as WP32's Hypothesis script plays its base column, and through the node, each transaction broadcast over the RPC on 127.0.0.1 and waited on until committed.
Each line gives the outcome from both in the same columns (decision, refused by, the reply's move state per C-B5.25, the index $n$, the gauges' reading), marks it same or DIFFERS, and gives the request's block and sequence index; the exit status is 1 if any line differs.
`tests/test_compare.py` checks that altering one outcome makes that line, and only it, differ, and the exit status 1 (R-4).
The node's column is the committed transaction's result read back over the RPC (`broadcast_tx_commit`'s `tx_result.data`); events and the app hash are not compared, and both columns share the application module's `inputs` and `outcome`. Both run `spec/`'s rules, so the comparison tests the engine's path (entry, the batch, the indices, the commit), not an independent reading of the rules.

**Result** (the run of Fri 01 Jan 2027, 01:32, pasted whole; the cache's two lines show the cache variable in place of the home folder):

```text
Fri Jan  1 01:32:09 EST 2027
${XDG_CACHE_HOME:-$HOME/.cache}/byoo-cometbft/v0.38.17/cometbft
${XDG_CACHE_HOME:-$HOME/.cache}/byoo-cometbft/v0.38.17/proto
......................................                                   [100%]
38 passed in 10.28s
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
```

Every outcome is the base's, and the ten lines are WP32's (`../proofs/README.md`, section 2).
That needed one change to the node's profile: with its default transaction cache the node refused the fixed sequence's fourth call, a repeat sent byte for byte, before the application saw it (F-2).
Each request took its own block; the signals and the emulated world's inputs took theirs before it, since each transaction was waited on.
The sequence index counts receipts beside requests, so from the fourth call it runs ahead of $n$; both are the contracts' (C-B5.33, E-6).
W-1's late resolution is named, not exercised (F-3), and a refusal at entry differs from `spec/` outside the sequence (F-4).

**Results of U5:** pending.
