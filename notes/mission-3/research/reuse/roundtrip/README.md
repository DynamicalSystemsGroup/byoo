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

**Results:** pending U4 and U5.
