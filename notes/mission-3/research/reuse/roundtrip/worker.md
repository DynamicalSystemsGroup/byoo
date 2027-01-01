# The actuator worker outside FinalizeBlock (WP33-U5b)

U4's round trip acted on the emulated system of record inside `FinalizeBlock` (F-3), which the pattern the application follows forbids (`prior-art.md`, the closing pattern).
This unit runs the fixed sequence with that actuation moved out: `FinalizeBlock` emits the actuation as an event, an actuator worker beside the node acts and returns the receipt as its own transaction, and the receipt settles the queued move.
It exercises W-1, the late resolution he yielded (`WP32-decisions.md`, Thu 31 Dec 2026, 19:51). No contract is edited. U6 folds this page into `README.md` and `findings.md`.

## Method

**The application** (`app/worker_app.py`) is U4's, subclassed, with two changes.
A request is resolved by `spec/` with no receipt within its resolution, so a move with a write replies queued and nothing is written (C-B5.25).
For each actuation the resolution sends, the request's result carries an `actuation` event with C-B1.15's fields: `player` (the move's actor), `asked` (the action, case, parameters and identity), `arrival` and `source` (the request's two instants, C-B5.28: its arrival is the block's time on the base's clock, and its source instant is its arrival, since the request carries no time of its own), and `key` (the move's identity, or else its sequence index). It also carries `tokens`, the tokens the checks read, which the conditional write carries (C-B1's interface).
A receipt, entering as its own transaction, settles the move its key names at its own index, in its own block (C-B5.27, C-B5.34). Its result gives the move's state after it. A receipt naming no queued move changes nothing and is recorded as an `unmatched_receipt` event.

**The worker** (`app/worker.py`) is a thread the harness starts once the node has committed its first block.
It subscribes over the node's RPC websocket on 127.0.0.1 (`/websocket`, JSON-RPC `subscribe`, query `tm.event='Tx' AND actuation.key EXISTS`), the path the tag's RPC documentation gives for event subscriptions (https://github.com/cometbft/cometbft/blob/v0.38.17/rpc/openapi/openapi.yaml, read Fri 01 Jan 2027).
For each actuation it acts on the emulated world with `spec/`'s emulated actuator: first the stale test on the event's tokens, then the declared writes.
It returns done where the write was applied and mismatch where the stale test failed, each broadcast as a transaction. Where the system of record is unreachable it returns nothing, and the move stays queued.
The emulated world's own inputs belong to the worker now, not to the node: the stock's regrowth, the outside change and the reachability, the last two taken by the next actuation. The application's gauges read the same world, as a real system of record is read by sensors and written by its actuator.
The node drops a websocket client that leaves its pings unanswered past 30 s (`rpc/jsonrpc/server/ws_handler.go` at the tag); the library answers them.
The worker does not reconnect: a closed connection is recorded in its errors and the harness stops the run, so no event missed while disconnected goes unnoticed. A worker for phase 4 would resubscribe and catch up from the last block it saw.

**The websocket library**, by the ACE's ruling (`WP33-decisions.md`, Fri 01 Jan 2027, 01:50), runs through default 6. It is pinned by `--with`, and `uv.lock` and `pyproject.toml` are unchanged. It is recorded in `size.md`.

| Package | Version | Licence | Last release | Page |
|---|---|---|---|---|
| websockets | 17.4 | BSD-3-Clause | 17.4, 30 Oct 2026 | https://pypi.org/project/websockets/ |

Read from its PyPI JSON record (`https://pypi.org/pypi/websockets/json`) on Fri 01 Jan 2027, 01:50. It was chosen over websocket-client 1.9.2 (Apache-2.0) on maturity: it is marked production/stable where websocket-client is marked beta, has no requirements of its own, and has a blocking client that answers pings by itself. It is imported only by the worker's `run`, so the tests run without it.

**The comparison** (`compare_worker.py`) plays the fixed sequence's ten calls as `compare.py` does.
The emulated world's inputs go to the worker. The fixed sequence's own receipts and each request are broadcast and waited on until committed. For each actuation a request sent, the harness waits for the worker's receipt to commit.
Each line gives the base's outcome, the reply's move state, and the outcome settled on the receipt's block. A call is the same when its settled outcome is the base's and its reply differs from the base's at most by a queued move; otherwise it DIFFERS, and the exit status is 1.
`tests/test_worker.py` checks the event's fields, the settling in the receipt's own block, the worker's three answers, and the whole sequence through the application and the worker without the node. It also checks that altering one settled outcome makes that call, and only it, differ, with exit status 1 (R-4).

## How to run

With the pinned release and the tag's definitions fetched (`run.sh`'s first two steps), from the repository's root:

```sh
uv run --frozen --with grpcio-tools==1.86.1 --with grpcio==1.86.1 --with protobuf==7.37.1 --with websockets==17.4 \
    python notes/mission-3/research/reuse/roundtrip/compare_worker.py
```

The tests take the same pins: `uv run --frozen --with grpcio-tools==1.86.1 --with grpcio==1.86.1 --with protobuf==7.37.1 --with websockets==17.4 pytest notes/mission-3/research/reuse/roundtrip/tests -q` (44 passed, Fri 01 Jan 2027, 01:57).

## Result

The run of Fri 01 Jan 2027, 01:56, pasted whole:

```text
Fri Jan  1 01:56:59 EST 2027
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

**W-1 as exercised.** Calls 1, 4, 5, 6 and 8 reply queued and reach the base's applied, applied, stale, applied and applied on their receipt's block, the next one. Calls 2 and 3 stay queued, as in the base: the worker finds the system of record unreachable and returns no receipt, and the sequence's own receipts for `h1` settle it later (deferred, then mismatch). Call 10, a repeat of `h1`, replies with the first move's settled state, stale.
The order matters: `spec/` refuses the next harvest as not afforded while open_season is still queued. So each receipt has to settle before the next request's checks (C-B5.27), which the harness ensures by waiting on it.

**For the README** (U6): the worker's run is its own command, above, with websockets 17.4 pinned; `run.sh` and `README.md` are U5's files and gain it at U6.

## Findings (for `findings.md`, U6)

### F-5. The stale test's position half is not the system of record's (C-B5.14)

**What differs.** C-B5.14's test has two halves. The case's position must still hold, and so must each observation's token. A real system of record checks only the tokens, by the conditional write (C-B1.6). The position is byoo's own working state, which the worker does not hold. So the worker tests the tokens only: it acts on an empty state of play, with no position to compare. Under late resolution, a later move on the same case could move the position while the first is queued, and the system of record could not see it. The fixed sequence never does this, because each call waits for its receipt, so no outcome differs.

**Smallest change proposed.** C-B5.14 places the position half at the sending, in the engine, where the position is the one the checks read (one request per block). It places the token half at the system of record. A position moved by a later move while the first is queued is then for the game to guard, through the status (C-B5.16).

### F-6. `spec/` keys a move with no identity by n, where C-B1.15 keys it by its sequence index

**What differs.** C-B1.15 says a move with no identity is keyed by its sequence index, which takes the place of the sending resolution's index. `spec/` keys the queued move by the resolution's index n (`key_of` in `spec/functional/base.py`). The two differ once a receipt has taken an index, as the worker's first receipt does after call 1. The event carries the clause's key, and the application maps it back to `spec/`'s key when the receipt arrives, so no outcome differs.

**Smallest change proposed.** None to the design: the clause already says this, and `spec/`'s departure joins WP32's list of what `spec/` does not implement.

### F-7. The receipt settles in a block of its own, where the null would batch it with the next request (C-B5.31)

**What differs.** Under the null, C-B5.31 holds a lone receipt for the next request's batch. U4's proposal closes a block at the first request, so a block holding only the worker's receipt commits on its own, and the application takes the receipt in at its own index, as C-B5.34 says. The state the next request's checks read is the same either way, because the receipt settles before them (C-B5.27), and no outcome differs. Only a read between the two could tell them apart.

**Smallest change proposed.** None to the design. If the clause is to hold exactly, the proposal would keep a lone signal in the mempool until a request arrives, at the cost of the worker's receipt waiting for the next call.

**A limit, not a finding.** The application's gauges still read the emulated world live in `FinalizeBlock`, as in U4. They do not enter as readings in their own transactions (the pattern's fourth part), which this unit does not exercise.
