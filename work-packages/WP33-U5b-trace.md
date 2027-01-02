# WP33-U5b: trace of the actuator worker outside FinalizeBlock

The unit writes, under `notes/mission-3/research/reuse/roundtrip/`, the new files `app/worker_app.py`, `app/worker.py`, `compare_worker.py`, `tests/test_worker.py` and `worker.md`, plus one dependency row in `size.md` by the ACE's ruling. It works under the WP33 scope (F-3; R-4, W-1) and its briefs, `work-packages/briefs/wp33-common.txt` and `wp33-u5b-brief.txt`, in the worktree `WP33-U5b`, cut from dev at `055c2d767`. Recorded Fri 01 Jan 2027, 01:57 (`TZ=America/New_York date`).

## What was read

- `AGENTS.md`; both briefs, from the shared checkout, since the U5b brief came after the branch point; `WP33-decisions.md`'s rows 01:44 to 01:50; `roundtrip/README.md`, `findings.md` (F-3), `prior-art.md`'s closing pattern, `run.sh`, and `app/fishery_app.py`, `compare.py` and their tests as U4 left them; `node/configure.py`; `bindings/server.py`'s `running`.
- C-B1.15 and the conditional write in the Mission 2 contracts' `bindings.md`; C-B5.14, C-B5.16, C-B5.25, C-B5.27, C-B5.28, C-B5.30, C-B5.31 and C-B5.34 in `adapter.md`.
- In `spec/` and the tests' support: `settle`, `advanced`, `sent`, `actuation_state`, `Receipt`, `Shock`, `HeldState`, `Queued` and `Permissible` in `functional/base.py`; `advance` in `logical/components.py`; the observation's early settling in `logical/binding.py`; `Actuator` and `EmulatedWorld` in `tests/support/world.py`; `tests/contract_examples/fishery.py`.
- Public, read on Fri 01 Jan 2027, between 01:50 and 01:52, at the tag v0.38.17: `rpc/openapi/openapi.yaml` (the websocket endpoint and `subscribe`), `rpc/core/events.go` (`Subscribe`) and `rpc/jsonrpc/server/ws_handler.go` (the 30 s read wait and the pings). Also read, on Fri 01 Jan 2027, 01:50: the PyPI JSON records of websockets and websocket-client.
- No private source was opened, and no read-only clone was read.

## Calls (the writer's, as defaults)

1. **The estimate went to the ACE first.** The first estimate was about 440 lines, with a websocket client written on the standard library. I stopped before writing anything. The ACE ruled (c) at 01:50: a mature websocket library, pinned by `--with`. The unit then came to about 340 lines plus records.
2. **The library is websockets 17.4** (BSD-3-Clause, last release 30 Oct 2026). It was chosen over websocket-client 1.9.2 (Apache-2.0, last release 31 Aug 2026) on maturity and licence. Its PyPI record marks it production/stable, against beta. It has no requirements of its own, so the overlay adds one package. Its blocking client answers the node's pings by itself. Both licences are permissive. It is imported only inside `Worker.run`, so `run.sh`'s current test command, which lacks the pin, still collects and passes the new tests (checked: 6 passed).
3. **No actuation in FinalizeBlock, without editing U4.** `WorkerApp` subclasses `FisheryApp` and sets U4's `unreachable` input before each request. `spec/` then resolves with no receipt within the resolution: a write replies queued and its emulated actuator writes nothing. U4's evaluator is frozen, so the subclass wraps it in a namespace with a `resolve` that keeps the resolution's values, to read the decision's actor and tokens for the event.
4. **The event's fields.** The event carries C-B1.15's four fields, named from the clause, with the two instants as two attributes, plus the conditional write's tokens. The key is the identity, or else the sequence index. The application maps that key back to `spec/`'s key, n (F-6).
5. **The receipt settles in its own block.** `spec/`'s `settle` runs on the receipt's transaction. `spec/` refuses the next harvest as not afforded while open_season is queued, so the settling has to come before the next request, which U4's holding of receipts until the next request would not do. A receipt naming no queued move is recorded as an `unmatched_receipt` event (C-B5.34). That record was added after the first draft, its assertion and fix together. U4's application got the record from `spec/`'s resolution, and settling outside a resolution had lost it.
6. **The world behind the worker.** The worker reuses `spec/`'s emulated `Actuator.actuate` on the same `EmulatedWorld` the application's gauges read, with an empty state of play: the position half of the stale test is not the system of record's (F-5). The stock's regrowth, the outside change and the reachability go to the worker from the harness, the last two for the next actuation, so the outside change lands between the request's reading and the worker's act, as it does in the base.
7. **Sameness.** A call is the same when its settled outcome is the base's and its reply differs from the base's at most by a queued move. The test also checks that the queued replies are exactly calls 1, 4, 5, 6 and 8.

## Test first

`tests/test_worker.py` was written first. It failed at collection ("No module named 'compare_worker'"). After the three modules were written, four of its six tests failed on the frozen evaluator (call 3); with the wrapper, all six passed.

## Processes

The node is started by `configure.start` and stopped by `configure.stop` on its own PID. The application's server and the worker are threads of the harness, stopped by their own stop calls.
Another `cometbft start` process was running (started 01:51:15, before my first run at 01:53:41, under another temporary home). It is not this unit's and was left alone.

## Checks (Fri 01 Jan 2027, 01:56 to 01:58)

```text
$ uv run --frozen --with grpcio-tools==1.86.1 --with grpcio==1.86.1 --with protobuf==7.37.1 --with websockets==17.4 pytest notes/mission-3/research/reuse/roundtrip/tests -q
44 passed in 13.12s
$ uv run --frozen --with grpcio-tools==1.86.1 --with grpcio==1.86.1 --with protobuf==7.37.1 --with websockets==17.4 python notes/mission-3/research/reuse/roundtrip/compare_worker.py
10 calls, 0 differ   (pasted whole in worker.md; exit status 0)
$ uv run --frozen ruff format --check notes/mission-3/research/reuse/roundtrip
35 files already formatted
$ uv run --frozen ruff check notes/mission-3/research/reuse/roundtrip
All checks passed!
$ uv run --frozen python scripts/check_vocabulary.py --terms scripts/vocabulary-prose-terms.txt --base notes/mission-3/research/reuse/roundtrip
vocabulary: no listed word in notes/mission-3/research/reuse/roundtrip (13 terms, 0 allowed hits)
```

The vocabulary check first flagged `WebSocketException`, which it splits into words including *socket*. The worker now catches `ConnectionClosed` and `InvalidHandshake` instead. The comparison was rerun after that change, with the same lines.
