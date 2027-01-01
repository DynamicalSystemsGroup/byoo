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

## F-5. P-4: readings held apart reach a declared fusion through the node; `spec/` has no form to declare one (C-P1.9, C-B5.34)

**What was tested.** `tests/test_gaps.py` (P-4), through the node: two sensors' readings of one variable each enter as their own transaction, take their own sequence index and are held apart under the variable and the sensor; a later reading replaces its own sensor's only; a fact is written only by the fusion the world model declares (the stock, as the mean of the sonar's and the trawl's readings), and two readings of a variable with no declared fusion (a depth) write none. It passes: the engine carries each reading with its source, order and index, and the combining is the application's, as C-P1.9 asks. The world model is test-only (`app/readings.py`), beside the fishery, because the fishery declares no fusion.

**What is missing.** `spec/` has no form to declare a fusion. The fishery's observation update gives either gauge's reading as the stock (`gauged` in `tests/contract_examples/fishery.py`), so the fact holds whichever reading is taken last, where C-P1.9 says no sensor's reading takes another's place unless a fusion is declared. Its guards read the two gauges apart, as the clause asks.

**Smallest change proposed.** None to the contracts or the engine: `spec/`'s observation update gains the fusion C-P1.9 already states (the variable, the sensors it reads, the fact it writes), built in phase 4, with the fishery declaring one.

## F-6. L-6: a refusal at entry links into a chain that a replay of the blocks does not rebuild (C-B3.8, C-B5.29)

**What was tested.** `tests/test_gaps.py` (L-6): a request refused at `CheckTx` (a negative haul) takes no index and no block carries it. Its link moves the head of the chain of no case, which lives in the application's memory outside the state the app hash covers: `CheckTx` is not part of the replicated execution, since a replay runs only `FinalizeBlock` and `Commit` for each stored block. The node and the application are stopped, and the node is started again on its stored blocks with a fresh application. The replay rebuilds the indices and the state (the same app hash), but the head is back where it started: **the link is lost**. Several nodes are not examined, by the scope's non-goal.

**Smallest change proposed.** (a) The application writes each event that takes no index, and the head it moves, to its own store beside the blocks before it replies, and the ledger's chains are read from that store with the blocks. That is L-6's first branch, a physical choice, with no contract change. (b) The other branch revises C-B3.8's refusal link, which changes a contract's meaning and is his (R-15).

## F-7. L-7: the block's time is not the base's clock (C-P4.8, C-B2.6, C-P4.11, C-P4.12)

**What was measured.** A block's time is the median of its last commit's vote times (`spec/consensus/bft-time.md` at the tag, https://github.com/cometbft/cometbft/blob/v0.38.17/spec/consensus/bft-time.md, read Fri 01 Jan 2027). With one validator, that is when the validator voted for the block before. In a run on Fri 01 Jan 2027, 01:50, `FinalizeBlock` read a block time about 1.05 to 1.19 s behind the wall clock while traffic was steady (the default `timeout_commit` of 1 s). After 5 s with no traffic, the block carrying the next request bore a time 4.0 s before the request arrived. `tests/test_gaps.py` (L-7) asserts that lag. The block's time is the same on every replay; the wall clock is not.

**For each clause.**
- **C-P4.8** (a batch closes a time after its first item on the base's clock, or once the base's clock passes a source-time boundary by a grace): block time does not serve. It lags by up to the idle spell before the block, and with no traffic no block is made to close the batch when its time passes (C-B5.31).
- **C-B2.6** (the bound on an execute's job from its taking): block time does not serve, for the same reason. At the bound, byoo enters cannot be determined with nothing else arriving. The bound on an estimate's oracle call is a wait inside one resolution, on the wall clock; the answer it gives inside `FinalizeBlock` would have to be recorded for a replay to rebuild it, a related point not examined here.
- **C-P4.11** (the bound on a per-actor wait): block time does not serve. A request held at its bound must read cannot be determined with nothing else arriving.
- **C-P4.12** (how long a spent identity is remembered): block time serves where the span is declared in time. The span is judged at the repeat's index against the spend's block time, the same on every replay. It is off by at most the difference between the two blocks' lags, which is about the idle spell before one of them.

**Smallest change proposed.** The base's clock enters as its own item: a timer beside the node submits a clock transaction when a declared time, grace or bound passes. `PrepareProposal` closes the batch on it, and `FinalizeBlock` reads the clock's time from it, so the close or the cannot be determined replays alike. C-P4.12 reads block time. No contract change is needed if the clause's "base's clock" may be read as that item; otherwise the point is his (R-15).

## F-8. N-3: C-B5.35's re-judgment under fourth-form rules cannot be tested: `spec/` builds no fourth form (C-B5.35, C-P3.5)

**What was found.** `spec/` builds three of C-P3.5's four rule forms (`spec/logical/declarations.py`: the fourth is not built). No fourth-form rule can bind a move of the fishery's, so the re-judgment beside the chain has nothing to run. His ruling 8.6 (`MISSION-3-decisions.md`, Thu 31 Dec 2026, 14:46) is that for this kind of rule the guarantee composes: moves that each meet the bound meet it together as a sequence. His answer of 15:47 (Q3) gave each such rule two switches, settle first and judge in order.

**What the engine offers**, from this unit's tests. Under the null each block carries one request, so no earlier move shares its batch, and the re-judgment arises only under the batch's state (C-P4.13). Under a count rule, one `FinalizeBlock` resolves its requests in block order, which is the order they were submitted in (R-8, `tests/test_profile.py`). So the re-judgment against the state the batch's earlier moves left can run there, the same on every replay, as 8.6's composition needs. Two parts rest on other findings. Settle first waits for receipts that enter as later transactions (W-1, F-3), so a batch's later moves actuate in later blocks. Its bound needs the base's clock (F-7).

**Smallest change proposed.** None to the contracts from the engine. The fourth form is built in `spec/` (phase 4), and the re-judgment is tested then, through the node under a count rule.
