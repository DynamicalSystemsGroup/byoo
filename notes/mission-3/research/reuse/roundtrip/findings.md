# The round trip's findings, for the chief engineer's review

Each finding names what differs and the smallest change proposed; none edits a contract (WP33, default 9). They go to his review in one list (MISSION-3 R-15). F-1 to F-4 are the comparison's (U2, U4), F-5 to F-8 the gaps' (U5), F-9 to F-11 the actuator worker's (U5b, `worker.md`), F-12 the latency's at a shortened block wait (U6), F-13 to F-15 the coverage's (WP35-C6, `coverage/matrix-c6.md`), and F-16 and F-17 the worker's on the other four games (WP35-C8, `coverage/matrix-c8.md`), both closed in C8b before their gate and numbered after the acceptance review (WP35-S3).

| Finding | Clause | Smallest change |
|---|---|---|
| F-1, no recent binaries | A1 | none to the design; phase 4's trade counts the build route (source with a Go toolchain, or the container images) in the engine's cost, and asks his allowance there |
| F-2, the transaction cache | C-B5.26, C-B5.29 | a fifth profile point, no transaction cache (`cache_size = 0`); kept, with two revisit triggers |
| F-3, W-1's late resolution | C-B5.25, C-B1.15 | an event for each actuation sent, with C-B1.15's fields; W-1's clauses revised with the adoption |
| F-4, a refusal at entry | C-B5.29 | none; `spec/`'s departure is on WP32's list |
| F-5, P-4's fusion | C-P1.9, C-B5.34 | `spec/`'s observation update gains the declared fusion (phase 4) |
| F-6, L-6's lost link | C-B3.8, C-B5.29 | the application stores each event that takes no index, and the head it moves, beside the blocks; or C-B3.8 revised (his) |
| F-7, L-7's block time | C-P4.8, C-B2.6, C-P4.11, C-P4.12 | the base's clock enters as its own transaction; C-P4.12 reads block time |
| F-8, N-3's re-judgment | C-B5.35, C-P3.5 | none from the engine; the fourth form is built in `spec/` and tested then |
| F-9, the stale test's position half | C-B5.14 | the position half at the sending, in the engine; the token half at the system of record |
| F-10, the key of a move with no identity | C-B1.15 | none; `spec/`'s departure joins WP32's list |
| F-11, a lone receipt's block | C-B5.31 | none; or the proposal holds a lone signal until a request arrives |
| F-12, the block wait | C-P4.10 (L-5; PC1's second point) | none to the contracts; the profile names `timeout_commit` as the engine's tuning value, short (10 ms) for phase 4, the empty proof blocks accepted |
| F-13, replay through the worker | C-B5.16; C-P4.6, C-B5.35 | on the working default (g), WP35-M7e and M7f: each reading attached to its request's item in `PrepareProposal` and read in `FinalizeBlock`, with the cursor in the game's state and the system of record out of the app hash (G-Y2); (e) is the alternative, with text for him (the packet's V13) |
| F-14, a settled write's ledger entry | C-B5.7, C-B5.27, C-B3.2 | raise, at the receipt's index, the events the move's final state adds (WP35-M7c, `../../mitigations/entries.md`, section 3); `spec/`'s `settle` has the same hole |
| F-15, CheckTx's refusal log | C-B5.6 | codespace `intake`, the kind's code, and a log naming the check, kinds and names (WP35-M7c, `entries.md`, section 4); WP33's `check_tx` gains it |
| F-16, a stray receipt's log entry through the worker | C-B5.34, C-B3.2 | the game's ledger rule run on the unmatched receipt at its index, the entry handed to the pipeline; built in WP35-C8b |
| F-17, a write's values computed at time 0 | C-B1.15, C-B5.25 | the actuation carries the declared values the engine computed at the sending index (option (a)); no clause's text changes; built in WP35-C8b |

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

**Since M1.** The call of 02:05 is amended, not flipped: the cache stays off, and WP35-M1 adds a per-submission nonce at intake, the one option of seven that meets all four tests (`WP35-decisions.md`, Fri 01 Jan 2027, 02:49; `notes/mission-3/research/mitigations/profile.md`).

## F-3. W-1's late resolution: named, not exercised (C-B5.25, C-B1.15)

**What was found.** The emulated system of record lives in the application, as `spec/`'s emulated binding has it, so a write's actuation and its stale test run inside `FinalizeBlock`, and a reachable write replies applied or stale in its own call, as the base does. Under the pattern the application follows (`prior-art.md`, part 1) a real system of record is written by the custodian's actuator worker outside the chain: each write would reply queued and take applied or stale at its receipt's later index. On the fixed sequence that is the first, fourth, fifth, sixth and eighth calls. This is W-1, which he yielded (`WP32-decisions.md`, Thu 31 Dec 2026, 19:51), so it is named here and not counted a failure. One thing it needs that `spec/` lacks: `spec/` raises its actuation event only once a move is applied (`raise_events` in `spec/logical/components.py`), so a queued move emits nothing for a worker to act on (`tests/test_app.py` shows it).

**Smallest change proposed.** With the adoption, the engine emits an event for each actuation it sends, at the sending item's index, carrying C-B1.15's fields (the player, what was asked, the request's two instants and the key); the clauses W-1 touches are revised with the adoption, after his review, as `WP32-decisions.md` records.

**Exercised since** (U5b, `worker.md`). The application emits that event, and an actuator worker beside the node acts and returns each receipt as its own transaction: calls 1, 4, 5, 6 and 8 reply queued and settle to the base's states on their receipts' blocks, ten of ten the same. Its findings are F-9 to F-11.

## F-4. A refusal at entry takes no index on the node, and an index in `spec/` (C-B5.29)

**What differs.** The application's `CheckTx` refuses a request `spec/`'s intake refuses (a harvest of a negative haul, in `tests/test_app.py`), with its kind in the log and code, and the request takes no index, as C-B5.29 says. `spec/` resolves such a request and gives it an $n$ (`../proofs/README.md`, section 2). The fixed sequence holds no such call, so the comparison does not show it.

**Smallest change proposed.** None to the design: the node meets the clause, and `spec/`'s departure is already on WP32's list of what `spec/` does not implement.

**Since U7.** Entry now checks intake's form alone, as C-B5.29 says: a request for a case not held passes `CheckTx` and is refused at its index, which it keeps, as `spec/` resolves it (C-B5.7; WP35-M3's G-R1; `tests/test_app.py`).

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

## F-9. The stale test's position half is not the system of record's (C-B5.14)

**What differs.** C-B5.14's test has two halves. The case's position must still hold, and so must each observation's token. A real system of record checks only the tokens, by the conditional write (C-B1.6). The position is byoo's own working state, which the worker does not hold. So the worker tests the tokens only: it acts on an empty state of play, with no position to compare. Under late resolution, a later move on the same case could move the position while the first is queued, and the system of record could not see it. The fixed sequence never does this, because each call waits for its receipt, so no outcome differs.

**Smallest change proposed.** C-B5.14 places the position half at the sending, in the engine, where the position is the one the checks read (one request per block). It places the token half at the system of record. A position moved by a later move while the first is queued is then for the game to guard, through the status (C-B5.16).

**Proof: none run, and why.** WP35-M2's plan names WK-1 for it (`../../mitigations/worker.md`, section 7): two writes on one case, the second sent before the first's receipt. WK-1 tests the position half at the sending, and that placement is contract text awaiting him (P-2 and P-4, `../../mitigations/README.md`, section 4), so the harness does not build it and WK-1 has nothing to run against. It is phase 4's proof, with WK-2 to WK-4, once he has ruled on the text (WP35-S3, on the acceptance review's G-5).

## F-10. `spec/` keys a move with no identity by n, where C-B1.15 keys it by its sequence index (C-B1.15)

**What differs.** C-B1.15 says a move with no identity is keyed by its sequence index, which takes the place of the sending resolution's index. `spec/` keys the queued move by the resolution's index n (`key_of` in `spec/functional/base.py`). The two differ once a receipt has taken an index, as the worker's first receipt does after call 1. The event carries the clause's key, and the application maps it back to `spec/`'s key when the receipt arrives, so no outcome differs.

**Smallest change proposed.** None to the design: the clause already says this, and `spec/`'s departure joins WP32's list of what `spec/` does not implement.

## F-11. The receipt settles in a block of its own, where the null would batch it with the next request (C-B5.31)

**What differs.** Under the null, C-B5.31 holds a lone receipt for the next request's batch. U4's proposal closes a block at the first request, so a block holding only the worker's receipt commits on its own, and the application takes the receipt in at its own index, as C-B5.34 says. The state the next request's checks read is the same either way, because the receipt settles before them (C-B5.27), and no outcome differs. Only a read between the two could tell them apart.

**Smallest change proposed.** None to the design. If the clause is to hold exactly, the proposal would keep a lone signal in the mempool until a request arrives, at the cost of the worker's receipt waiting for the next call.

## F-12. The null's block per request is the block wait's pace, and a short wait adds an empty block after a paced request (C-P4.10; L-5, PC1's second point)

**What was measured.** `latency.py` at the tag's `timeout_commit` of 1 s and at 0 s and 10 ms (`README.md`, Latency), 200 harvests a run. At every setting the null gives each request its own block, 200 blocks for 200 harvests. The default's one-second replies are the wait: at 10 ms the median reply is 138 ms with one sender and 282 ms with four (about fourteen requests a second), against 1,038 ms and 4,160 ms at 1 s. So a block per request does not cap a game at a request a second. What the wait decides is where a block's app hash goes. It must be carried by the next block (`needProofBlock` in `consensus/state.go` at the tag). At 1 s a sender who waits for each reply sends the next request inside the wait, and the hash rides on it (1 empty block in the run, the last). At 0 s and 10 ms the node makes that block before the next request arrives, so an empty block follows nearly every request (190 and 197 of 200). With four senders the mempool is never empty and the hash rides on the next request (2 empty blocks at 0 s and 10 ms, 1 at 1 s). An empty block carries no request and changes no state, and once traffic stops only one is made (R-6).

**Alternatives.**

| Option | One sender's reply (median) | Empty blocks under paced traffic | Cost |
|---|---|---|---|
| (a) the tag's 1 s | 1.04 s | none while requests come within the wait | the null caps a game near one request a second; a busier game declares a count or time (C-P4.8) |
| (b) 10 ms | 0.14 s | one after each request that comes after the wait | up to twice the blocks to store and replay, each empty |
| (c) a wait set to the game's traffic, between the two | not measured | fewer as the wait passes the usual gap between requests | one more value for each game to declare |

**Smallest change proposed.** None to the contracts. PC1's second point keeps blocks on traffic (`create_empty_blocks = false`) and names `timeout_commit` as the engine's tuning value, a revisable default like F-2's point: (b) for phase 4, the empty blocks accepted, since byoo's evidence is its own hash chain (P-5), not the count of blocks. The round trip keeps the tag's 1 s, so its comparisons and the profile's and gaps' tests, whose idle waits and L-7's lag are stated at 1 s, stand as run.

**Since the ACE's 02:38 call.** 10 ms is the profile's provisional default, revisable, with the round trip run at 1 s as before; WP35-M1's L-5 page trades it against the other settings with these runs, and that trade governs (`WP33-decisions.md`, Fri 01 Jan 2027, 02:38; `notes/mission-3/research/mitigations/profile.md`).

## F-13. A restart through the actuator worker does not rebuild the state from the blocks (C-B5.16; C-P4.6, C-B5.35)

**What differs.** WP35-C6 restarted the node through the worker for the tender and the fishery (`coverage/matrix-c6.md`). The replay halts at the first receipt's block. Two layers cause it. First, WP33's app hash covers the emulated system of record, which the worker writes outside the blocks, so a replay from a fresh world departs at that block. Second, with that left out of the hash, the replay still departs at the first request whose observation reads what the worker wrote, since an observation reads the live world and no block carries the reading.

**Smallest change proposed.** WP35-M7b traded it, and M7e re-traded it with M5's shape added (`../../mitigations/replay.md`). (g) is the working default: the reading is made for the request's index in `PrepareProposal`, carried on the request's item and read in `FinalizeBlock`, as M5 carries the estimate's answer. It keeps the contract's text on the reading of C-B5.34's "at its own index" as "made for that index". (e), readings as their own signals, needs text for C-B5.34, C-B5.35, C-B1.16 and C-B1.5. The two are within noise, 4.30 against 4.25, and both are in the packet as V13, a default he may overturn. M7f proves (g) through the node: the tender and the fishery give 0 differ, and a replay of the stored blocks rebuilds results, ledger, app hash and cursor, with every read served from an attachment. The closure row is working. The system of record stays out of the app hash under either option (G-Y2). The finding belongs to engines that replay their inputs; WP32's ranking stands on L-1.

## F-14. A write that settles at its receipt writes no ledger entry (C-B5.7, the log step; C-B5.27, C-B3.2)

**What differs.** Through the worker, `bid ana 5` and `bid bo 4` settle applied at their receipts, and the ledger holds no entry. On the carried path the same calls write `bid by ana` and `bid by bo`. `spec/`'s `settle` raises no events either.

**Smallest change proposed.** WP35-M7c's pick (`../../mitigations/entries.md`, section 3): at the receipt's index, raise the events the move's final state adds, into the case's chain from its head at that point, the shape of an IBC acknowledgement. No contract's meaning changes. Which actor and roles those entries carry is H16 in the packet (C-B5.2).

## F-15. CheckTx's refusal names only the kind (C-B5.6)

**What differs.** WP33's `check_tx` logs only the kind (`undeclared action`, `malformed draft`); `spec/`'s verdict names the check and the declared names (`frob`, `bid bo`).

**Smallest change proposed.** WP35-M7c's pick (`../../mitigations/entries.md`, section 4): codespace `intake`, the kind's code as today, and the log as JSON with the check, kinds and names, as the Cosmos SDK uses ABCI's own fields. WP33's `check_tx` gains the two lines in the harness unit after gate pm15-11.

## F-16. A receipt that names no queued move writes no log entry through the worker (C-B5.34; C-B3.2)

**What differs.** WP35-C8 ran the dock gate through the worker (`coverage/matrix-c8.md`, its findings). The receipts `+done(m9)` (no such move) and `+done(m1)` (already applied) settle nothing and raise an `unmatched_receipt` event on their own results, but no dock log entry follows. The base carries each in the next request's resolution, and the game's rule on unmatched receipts writes it to the dock log (`logged`). It is F-14's sibling: M7c's entries run the ledger rule for a settled move, not for a stray receipt.

**Smallest change proposed.** The settle step runs the game's ledger rule on the unmatched receipt's report at its index and hands the entry to the pipeline, as M7c's entries do for a settled move. No contract changes. **Pick and unit:** that change, a harness defect, built in WP35-C8b (`coverage/matrix-c8b.md`); the matrix's C-B5.34 row passes since.

## F-17. The worker computes a write's values at time 0 (C-B1.15; C-B5.25)

**What differs.** Through the worker, stock gauging's `harvest 6` settles applied with the level written as the haul taken from the recorded level, stamp 0, so the check after it forecasts 54.20. The base carries the harvest to its own time (n 4) first, then takes the haul, and the check gives 77.59. WP33's worker acts with `spec/`'s actuator on an empty state of play, and the actuation carries the action and its parameters, not the values.

**Smallest change proposed.** Traded in C8's fragment in the design record's form: (a) the actuation carries the declared values the engine computed at the sending index, and the system of record writes them under the tokens; (b) it carries the move's time, and the worker computes the values from its own state; (c) the worker takes only games whose writes depend on their parameters alone. **Pick and unit:** (a), on the ACE's call of 11:22, its condition (no clause's text changes) met at C8's review, 11:46 (`work-packages/WP35-decisions.md`); built in WP35-C8b. The values ride in the conditional write's value (`bindings.md`, Interface), beside C-B1.15's fields, so no clause's text changes; the matrix's C-B1.15 row passes since.
