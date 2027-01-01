# The round trip's findings, for the chief engineer's review

Each finding names what differs and the smallest change proposed; none edits a contract (WP33, default 9). They go to his review in one list (MISSION-3 R-15).

## F-1. Recent CometBFT releases ship no binaries (bears on A1, the adoption's cost)

**What was found.** No stable CometBFT release published after 3 Feb 2025 carries a binary or a checksum file: v0.38.18 to v0.38.27, v0.39.x and v0.40.x publish none, the latest stable release v0.40.1 (5 Dec 2026) included (the releases, https://github.com/cometbft/cometbft/releases, read Fri 01 Jan 2027, 00:31; `node/TAG.md`). The round trip therefore runs v0.38.17, the newest release of the supported v0.38 line with binaries, nine patch releases behind v0.38.27, by the ACE's ruling (`work-packages/WP33-decisions.md`, Fri 01 Jan 2027, 00:36).

**Why it matters.** If the adoption stands, phase 4 cannot take a current official binary as this proof does. It would build CometBFT from its source with a Go toolchain, or run the project's container images. Either needs his allowance (the 00:21 allowance covers one release binary), and either adds to the adoption's cost: a toolchain or a container runtime in the lean stack, and the work of tracking the supported line's security patches.

**Smallest change proposed.** None to the design. Phase 4's trade (A1) counts the build route as part of the engine's cost, and his allowance for one of the two is asked for there.

## F-2. The node's transaction cache refuses a repeat sent byte for byte (C-B5.26, C-B5.29)

**What differs.** With the node's default mempool cache, the round trip stopped at the fixed sequence's fourth call, `h1` sent again: the RPC answered "tx already exists in cache", and the application never saw the call. The cache refuses any transaction byte-identical to one it has seen, and keeps each committed one (`mempool/clist_mempool.go` at the tag, https://github.com/cometbft/cometbft/blob/v0.38.17/mempool/clist_mempool.go, read Fri 01 Jan 2027). So the engine would judge repeats by content, where C-B5.26 judges them by the move's identity: a repeat with an identity gets the first move's state, and two calls with no identity are two moves, as the sequence's two harvests of 4 are. It would also refuse at entry an item no entry check refuses (C-B5.29).

**Smallest change proposed.** The engine's operating profile gains a fifth point beside the four of 00:16: no transaction cache (`[mempool] cache_size = 0`, for which the tag uses a cache that keeps nothing), so every call reaches `CheckTx` and byoo's intake judges a repeat. The round trip runs with it (`node/configure.py`), and with it every outcome is the base's.

**Kept, and when to revisit.** The cache stays off, and byoo's move identity is the only protection against duplicates (`WP33-decisions.md`, Fri 01 Jan 2027, 02:05). Two conditions reopen the call:

1. More than one validator. The cache also damps the re-checking and re-gossip of transactions between peers, so the cost of running without it is measured again before such a rig is built.
2. Untrusted submitters, or an endpoint reachable from outside. The cache then also damps floods, so intake is rate-limited, or the call is reconsidered.

## F-3. W-1's late resolution: named, not exercised (C-B5.25, C-B1.15)

**What was found.** The emulated system of record lives in the application, as `spec/`'s emulated binding has it, so a write's actuation and its stale test run inside `FinalizeBlock`, and a reachable write replies applied or stale in its own call, as the base does. Under the pattern the application follows (`prior-art.md`, part 1) a real system of record is written by the custodian's actuator worker outside the chain: each write would reply queued and take applied or stale at its receipt's later index. On the fixed sequence that is the first, fourth, fifth, sixth and eighth calls. This is W-1, which he yielded (`WP32-decisions.md`, Thu 31 Dec 2026, 19:51), so it is named here and not counted a failure. One thing it needs that `spec/` lacks: `spec/` raises its actuation event only once a move is applied (`raise_events` in `spec/logical/components.py`), so a queued move emits nothing for a worker to act on (`tests/test_app.py` shows it).

**Smallest change proposed.** With the adoption, the engine emits an event for each actuation it sends, at the sending item's index, carrying C-B1.15's fields (the player, what was asked, the request's two instants and the key); the clauses W-1 touches are revised with the adoption, after his review, as `WP32-decisions.md` records.

## F-4. A refusal at entry takes no index on the node, and an index in `spec/` (C-B5.29)

**What differs.** The application's `CheckTx` refuses a request `spec/`'s intake refuses (a harvest of a negative haul, in `tests/test_app.py`), with its kind in the log and code, and the request takes no index, as C-B5.29 says. `spec/` resolves such a request and gives it an $n$ (`../proofs/README.md`, section 2). The fixed sequence holds no such call, so the comparison does not show it.

**Smallest change proposed.** None to the design: the node meets the clause, and `spec/`'s departure is already on WP32's list of what `spec/` does not implement.
