# Trade C8g: the bound on the base's call into a game's code

| | |
|---|---|
| **Status** | WP35's unit C8g, a trade in the design record's form (`work-packages/WP35-scope-of-work.md`, D-5, R-6, R-12; the ACE's call, `work-packages/WP35-decisions.md`, Fri 01 Jan 2027, 14:25; the standing rule of `MISSION-3-decisions.md`, 02:22). Research only, written on Fri 01 Jan 2027 from 14:33 (`TZ=America/New_York date`): no code kept, no node run, no contract edited (R-8). A recommendation for the ACE's call. The pick changes a contract's meaning, so its text is drafted below for him, as one addendum to the design candidate. Trace: `work-packages/WP35-C8g-trace.md` |
| **Reads** | `dev` at `8c229c177`: C-B5 (Version 0.18), C-B2 (Version 0.7), C-P1 (Version 0.7), C-P2 (Version 0.8), C-P4 (Version 0.8), C-K7 (Version 0.4); C8e's reproduction, `matrix-c8e.md` at `1afa04fe7` on WP35-C8d, read with `git show` |
| **Level** | Logical: what bounds the call and what an exceeded bound reads as. The meter's build is named for phase 4 |

## Question

What bounds the time of the base's call into a game's own code, so that one call cannot stall a resolution, on the base alone and on CometBFT?

- **The gap.** C8e's property test found a halt, not a raise. A second validator's block whose attachment carries a stamp far below the index (`-10**400`), or on the one-validator rig a client's `record` request with a large negative stamp followed by a harvest (C8d to C8f's review), makes stock gauging's `tests/contract_examples/stock_gauging.py::carried` run its loop once per step between the stamp and the index, so `FinalizeBlock` never returns; it was interrupted after more than a minute. No bound on the stamp at the node is contract-true, since a stamp is a game fact (C-B1.12; O-21, whose pick is the game's update bounding its own span, a phase 4 input). The wider gap holds on either filling: no clause bounds the base's call into a game's code, which is the three updates of C-P1.9 (a move's update, the forecast, the observation update) and a fusion, the condition a guard names (C-P2.5), a metric's conditioning function (C-P3.1) and the potential where a game declares one. `carried` is a total function; it ends for every input, yet not in any useful time. Totality is not a bound.
- **What is bounded today.** An oracle call's wait and an execute's job (C-B2.6), a coupling's call through it (C-K7.5: one that times out gives cannot be determined), and a held request's wait (C-P4.11). Each takes his bound ruling's form. The game's own code has no bound.
- **His bound ruling.** His ruling of 31 Dec 2026, 12:58 (8.3), as `MISSION-3-decisions.md` records it, gives the custodian the bounds that keep the system working and lets a game declare a shorter bound, never a longer; his ruling of 17:16 (3) bounds an execute's job in the same way. C-B2.6 (Version 0.7) writes them as: "the custodian provisions the bound when the rig is built, and a game may declare a shorter one, never a longer one, which is refused at assembly as a conformance finding naming the bound. A call unanswered at its bound reads as cannot be determined". The ACE's call of 19:33 counts the custodian owning bounds among his problem-level rulings.
- **The checks it must fit.** C-B5.7 (the order; the checks never end each other; log last on every path), C-B5.9 and C-P2.5 (a guard that cannot be determined refuses a MUST and warns on a SHOULD; a code failure is its own type), C-P2.6 (an empty update leaves the facts it writes unknown), C-B2.5 (cannot be determined, malformed output and code failure told apart), C-B5.4 (a listing row gives the act's result on the same state), C-B5.35 and C-B5.33 (one request resolved at each index; a fixed index never undone), and C-P4.7 (no timing rule of the base's own in sequencing).

## Sources

Read on Fri 01 Jan 2027 before 14:33 (the unit's first `date` read, 14:32:59), public pages only, by WebFetch.

| # | Source | What it shows |
|---|---|---|
| G-1 | CometBFT v0.38.17, [`spec/abci/abci++_app_requirements.md`](https://github.com/cometbft/cometbft/blob/v0.38.17/spec/abci/abci++_app_requirements.md) | Requirements 11 and 12: `FinalizeBlock`'s new state and results "exclusively depend" on the previous state and the decided block. Requirements 4 and 5: `ProcessProposal` is a deterministic function of the state and the block, and correct processes accept the same blocks; a non-deterministic one makes its process in effect Byzantine, and liveness is not guaranteed. Requirement 1: `PrepareProposal` must not outrun the propose timer. No timeout is named for `FinalizeBlock` |
| G-2 | CometBFT v0.38.17, [`consensus/replay.go`](https://github.com/cometbft/cometbft/blob/v0.38.17/consensus/replay.go) | On start the handshake reads the application's last height and `replayBlocks` runs each stored block it lacks through `ExecCommitBlock`, or, where CometBFT's state also lacks the last block, `replayBlock` runs it through `ApplyBlock`. A block that stalls the application is replayed on every restart |
| G-3 | Ethereum, [Gas and fees](https://ethereum.org/en/developers/docs/gas/) | Each transaction carries a gas limit, so hostile or accidental infinite loops cannot spend unlimited work; out of gas, the EVM reverts the changes and the gas is still consumed. A count, not a clock, so every node agrees |
| G-4 | CosmWasm, [`docs/GAS.md` at v1.5.0](https://github.com/CosmWasm/cosmwasm/blob/v1.5.0/docs/GAS.md) | Each Wasm operation and host call is charged; gas consumption is deterministic across hardware and operating systems |
| G-5 | Wasmtime, [`Config`](https://docs.wasmtime.dev/api/wasmtime/struct.Config.html) | `consume_fuel` traps when fuel runs out and is the option for deterministic trapping, at a cost; `epoch_interruption` is faster (up to 2 to 3 times, in some measurements) and its interruptions are not deterministic |
| G-6 | Starlark in Go, [`starlark/eval.go`](https://raw.githubusercontent.com/google/starlark-go/master/starlark/eval.go) | `SetMaxExecutionSteps` limits a thread's computation steps; past it the thread is cancelled with "too many steps". What a step is is unspecified and may change, so the count is pinned with the interpreter's version |
| G-7 | Python 3, [`sys.monitoring`](https://docs.python.org/3/library/sys.monitoring.html) | Added in 3.12 (byoo requires 3.12). Events for each jump and each call; a non-Python callable is seen only at its call and return, not inside |
| G-8 | Erlang/OTP, [Supervisor behaviour](https://www.erlang.org/doc/system/sup_princ.html) | A supervisor restarts a failed child; past the restart intensity in its period it stops its children and itself, handing the failure up |
| G-9 | WP35's time page, `time.md`, section 4 | On CometBFT the estimate's oracle is asked in `PrepareProposal` under C-B2.6's wall-clock bound, and its answer, or cannot be determined at the bound, is recorded in the block for `FinalizeBlock` and any replay to read (Temporal's recorded results) |

**A probe (scratch, not kept; trace).** A meter over `sys.monitoring`'s jump and call events, raising at a budget, run on CPython 3.12.12: `carried` over 5 steps counted 12 steps on each of two runs; over `10**400` steps it stopped at a budget of 100,000 in 0.026 s; the metered loop ran 3.4 times slower than the bare one. A single call into C escaped the count: `pow(3, 10**7)` took 4.5 s for 3 steps, and `sum(range(10**8))` 1.9 s for 3. A second probe (the review's, scratch, not kept, CPython 3.12.12): a call through an `lru_cache` counted 1,004 steps in a fresh process and 3 once warm; an `re.match` 356, then 7; a function's first `import json` 4,515, then 13; a loop over a set of eight strings 9, 7 and 11 steps in three processes (the hash seed).

**What they teach.** A replicated application bounds work by a count that every node computes alike (G-3 to G-6), never by a clock (G-1, G-5). A wall-clock verdict is safe only where it is recorded in the block and read back (G-9). A restart does not clear a stall inside a decided block (G-2, G-8).

## Alternatives

- **A, a wall-clock bound per call.** The custodian provisions a time for each call into the game's code; a game may declare a shorter one, never a longer; a call past it is stopped and reads as cannot be determined. Pure Python can be stopped between instructions by a signal in the main thread; a call into C only from outside, by running the call in a process of its own.
- **B, a step bound per call.** As A, in steps: the base meters each call into the game's code (G-7, as the probe did), the custodian provisions the count and may state its calibration in time on the image, a game declares a shorter one, never a longer, and a call that exhausts it reads as cannot be determined. Work that escapes the count (one long call into C) is caught by a wall-clock watchdog, the custodian's tooling, which stops the node by its process id and names the call: a halt, never a verdict, so validators never diverge.
- **C, game code declared total.** No bound is enforced; the game profile declares its code total, and the custodian's supervisor restarts a stalled node (G-8).
- **D, as today.** No bound and no declaration.
- **E, a verdict recorded by the proposer.** On CometBFT, `PrepareProposal` runs each resolution on a copy under A's wall-clock bound and records in the block each call that reached it; `FinalizeBlock` and replays read that record (G-9's pattern). On the base alone it is A.
- **F, a metered sandbox.** The game's code runs in an interpreter that meters every instruction, its libraries included: CPython built for WASI under Wasmtime's fuel (G-5), or the game's code written in Starlark with a step limit (G-6). Bound as B, with no escape.

Not scored: moving heavy work (such as carrying a variance across a span) out of the game's code into an oracle, whose wait C-B2.6 already bounds. It is how a game stays within any bound, not how the base enforces one.

## Criteria and weights

| Id | Criterion | Trace | Weight |
|---|---|---|---|
| 1 | Agreement: every validator and every replay reaches the same verdict on the same call and inputs | G-1 (Requirements 4, 5, 11, 12); C-B5.33, C-B5.4; the replay page (`replay.md`) | 0.25 |
| 2 | The node keeps resolving: no call into a game's code stalls a resolution, on the base alone or on CometBFT, C8e's path included | C-B5.35, C-B5.7 (log last on every path); C-B5.16 (response time flat) | 0.20 |
| 3 | His bound ruling's form: the custodian provisions, a game declares shorter only, longer refused at assembly, the bound reads as cannot be determined | C-B2.6, C-P4.11; his rulings of 31 Dec 2026, 12:58 (8.3) and 17:16 (3) | 0.15 |
| 4 | Typed outcomes in the checks' order: an exceeded bound is cannot be determined, never not admissible or a code failure; a MUST refuses, a SHOULD warns; an update's facts unknown | C-B2.5, C-P2.5, C-P2.6, C-B5.9, C-B5.20 | 0.15 |
| 5 | Coverage: every call into the game's code is bounded, work in its libraries and in C included | C-P1.9, C-P2.5, C-P3.1 | 0.10 |
| 6 | Thin and adopted: no new binary or dependency, no change to how a game is written, a small run-time cost | mission G7, R-12, R-18; C-B5.23; WP35 R-10 | 0.15 |

Agreement weighs most: a split verdict forks or halts the chain, and no other criterion can repair it. Keeping the node resolving is the gap itself. The ruling's form and the typed outcomes are his and the contracts' constraints, weighed alike. Coverage weighs least because the residue it measures (one long call into C) is rarer than a loop, and B's watchdog turns it into a halt. Thinness weighs as the ruling does, since a new binary is his (R-15).

## Scores

Scale 1 (poor) to 5 (good). Totals are weighted means.

| Criterion | A | B | C | D | E | F |
|---|---|---|---|---|---|---|
| 1 | 1: a clock's verdict differs by machine and load, so a replay after a restart can flip it and the app hash (G-1, 11 and 12; G-5: not deterministic) | 4: the count is fixed by the code, the inputs and the interpreter the image pins (C-B5.23), and also by the process's history: a warmed cache or a first import counts hundreds or thousands of steps in a fresh process and a handful in a warm one, and a set's order moves with the hash seed (the second probe), so a replay after a restart can count more than the node that ran on. Counting only the game's own code under a pinned seed narrows it; a game's own cache remains | 4: no verdict to split; a stall is the same everywhere. Not 5: liveness then differs by each node's patience | 4: as C | 3: replay reads the recorded verdict (G-9); with several validators `ProcessProposal` cannot check a recorded expiry except by re-running, against Requirements 4 and 5 | 5: Wasmtime's fuel is its deterministic option (G-5) |
| 2 | 4: each call ends by its bound on either filling. Not 5: a call into C stops only if run in a process of its own | 4: the C8e-shaped loop stopped in 0.026 s (probe). Not 5: a long call into C escapes the count, and the watchdog halts rather than resolves | 1: a restart replays the decided block and stalls again (G-2); the supervisor gives up (G-8); `carried` is total and still does not return | 1: the found halt stands | 2: the proposer's bound stops its own run, but `FinalizeBlock` re-runs what the block marks finished, and a second validator's block, C8e's path, can mark a looping call finished | 5: every instruction is counted, libraries included (G-5, G-6) |
| 3 | 5: C-B2.6's form and unit exactly | 4: the form holds (custodian's count, shorter only, refused at assembly, cannot be determined). Not 5: the unit is steps, tied to time by the custodian's calibration | 1: no bound | 1: no bound | 5: the custodian's wall-clock bound | 4: as B |
| 4 | 3: cannot be determined with the bound as reason, a raise still a code failure (C-B2.5); but the same call may read otherwise on a listing row, against C-B5.4 | 5: cannot be determined naming the bound, the same on the row and the act (C-B5.4); a raise stays a code failure; updates as an empty one (C-P2.6) | 2: a stalled call gives no typed outcome and no log line (C-B5.7) | 2: as C | 3: the act's verdict is fixed once recorded, but a row computed elsewhere may differ (C-B5.4) | 5: as B |
| 5 | 4: a separate process bounds work in C too. Not 5: in-process, only between instructions | 3: Python-level steps, libraries written in Python included; a call into C counts as one (probe: 1.9 s for 3 steps) | 1: nothing | 1: nothing | 4: as A | 5: all instructions (G-5) |
| 6 | 3: standard library, but a process per call, or signals in the main thread only | 4: standard library (G-7), games unchanged, no binary; 3.4 times slower while metered (probe) | 4: no base code; a supervisor is the custodian's tooling. Not 5: the declaration is never checked | 5: nothing | 2: the time page's scale again per call, block items and their checks, and CometBFT only | 1: a new binary (Wasmtime and CPython for WASI) or a rewrite of every game in Starlark: his (R-15, R-10) |
| **Total** | **3.10** | **4.05** | **2.35** | **2.50** | **3.05** | **4.25** |

**The table before the review** (the page as built, `e11571e4c`), kept as the record (R-12). One cell differs: B's on criterion 1 read "5: the count is a function of the code and inputs on the image, which C-B5.23 pins for every validator; the probe counted 12 on both runs (G-4)". Every other cell, and its reason, is the one above.

| Criterion | A | B | C | D | E | F |
|---|---|---|---|---|---|---|
| 1 | 1 | 5 | 4 | 4 | 3 | 5 |
| 2 | 4 | 4 | 1 | 1 | 2 | 5 |
| 3 | 5 | 4 | 1 | 1 | 5 | 4 |
| 4 | 3 | 5 | 2 | 2 | 3 | 5 |
| 5 | 4 | 3 | 1 | 1 | 4 | 5 |
| 6 | 3 | 4 | 4 | 5 | 2 | 1 |
| **Total** | **3.10** | **4.30** | **2.35** | **2.50** | **3.05** | **4.25** |

On it B led F by 0.05, with 43.1% of random weights to F's 53.3% and 60.5% of cell shifts to F's 39.4%. The review's second probe showed the count depends on the process's history, so B's cell fell to 4 and the meter's lead moved to F, 4.25 against 4.05 (`work-packages/WP35-decisions.md`, 14:46). The contract-level pick did not move.

## Robustness

Method, as the design record's studies: the check module's functions (`tests/scripts/trade_study_checks.py::breakpoints` and `tests/scripts/trade_study_checks.py::draws`) run on the tables above from a scratch script, not kept. Seed 4, the standard library's `random.Random(4)`, fresh for each draw set; random weights are 20,000 draws of `expovariate(1.0)` per criterion, normalised; cell shifts are 20,000 draws adding `choice((-1, 0, 1))` to each cell, clipped to 1 to 5, at the base weights; totals rounded to nine decimals, and a tie shares the draw. Single-weight sweeps run each weight from 0 to 1 with the others scaled in proportion, crossings found in closed form.

F leads B by 0.20 (4.25 against 4.05); A is third at 3.10, E 3.05, D 2.50, C 2.35. This is a lead between two meters of the same bound.

| Criterion (base) | Flip point of the leader (F) |
|---|---|
| 1 (0.25) | below 0.062, B leads |
| 2 (0.20) | none in 0 to 1 |
| 3 (0.15) | above 0.605, A leads |
| 4 (0.15) | none in 0 to 1 |
| 5 (0.10) | none in 0 to 1 |
| 6 (0.15) | above 0.203, B leads; above 0.667, D leads |

- **Random weights** (20,000 draws, seed 4): A 3.3%, B 31.3%, C 0.0%, D 0.4%, E 0.5%, F 64.6%.
- **Cell shifts** (20,000 draws, seed 4; a tie shares the draw): A 0.1%, B 43.2%, C 0.0%, D 0.0%, E 0.1%, F 56.7%.
- **Cells.** B's agreement cell back to 5, or F's down to 4, puts B first; B's liveness cell up one, or F's down one, ties them. No single cell shift puts A, C, D or E first.
- **What moves the leader.** Only B contends. F leads on agreement and coverage, B on thinness: B leads if a new binary weighs above 0.203, or agreement below 0.062. A leads only if his ruling's unit (time) weighs four times its weight. No weight puts C or E first. Agreement is what removes A and E.

## Recommendation

**A deterministic step bound per call into a game's code, set by the custodian, shortened by the game, with exhaustion reading cannot be determined; the meter is physical.** That is the contract's part (C-B5.38, below), one addendum item for him, as the ACE's call of Fri 01 Jan 2027, 14:37 (`WP35-decisions.md`) states it. B and F give that one meaning and differ only in the meter, so the 0.20 between them is a choice of meter, not of meaning. The meter is phase 4's, traded then with adoption weighed as usual: B's standard-library count, which needs no allowance, counts only the game's own code under a pinned hash seed, and halts by a wall-clock watchdog on work escaping the count; or an adopted sandbox (F), which leads here on agreement and coverage and whose new binary needs his allowance (R-15). Either meter closes the found halt's class (a Python loop); B's residue (one long call into C) is a loud stop, never a split verdict.

- **Each check, under the bound.** C-B5.7: the bound ends the call inside its check, the other check still runs and log stays last. C-B5.9 and C-P2.5: a condition that exhausts its count is a guard that cannot be determined, with the bound as its reason: a MUST refuses and a SHOULD warns, unless a handler is named (C-B5.24). C-P2.6: a move's update that exhausts it leaves the facts it writes unknown, as an empty update does. C-B2.5: a raise stays a code failure, and the bound is never one. C-B5.4: a row and the act agree. C-B5.35 and C-B5.33: each index resolves in bounded steps, and a replay reaches the same verdicts. C-P4.7: the bound orders and times nothing in sequencing. C-B2.6 and C-K7.5: calls into an oracle or a coupling keep their wall-clock bound, recorded in the block on CometBFT (G-9).
- **Against his bound ruling.** The custodian provisions the bound that keeps the system working, and a game may only shorten it (his ruling of 31 Dec 2026, 12:58 (8.3), `MISSION-3-decisions.md`): that is the pick's form. The unit is steps, because a clock cannot give every validator the same verdict (G-1, G-5). The custodian ties steps to time by a calibration on the image, stated beside the bound.
- **On either filling.** On the base alone the bound is the same, with no consensus to keep; under B the watchdog stops the rig's process.

### The contract change, for him (R-15)

**Yes, the pick changes a contract's meaning.** No clause bounds a call into a game's code today; the text below adds one, with a new reading of cannot be determined and a new conformance finding at assembly. It is one addendum to the design candidate, not a new packet. Proposed, in `adapter.md` after C-B5.37, for his review (R-15):

> **C-B5.38** *Machinery.* Each call the base makes into a game's own code (a move's update, the forecast, the observation update and a fusion (C-P1.9), a condition a guard names (C-P2.5), a metric's conditioning function (C-P3.1), and the potential where the game declares one (C-P3.8)) is bounded by a number of steps, counted by a meter the game's image fixes, so that the same call on the same inputs counts the same on every run, in every process and on every validator, and never by a clock. The custodian provisions the bound when the rig is built, and a game may declare a shorter one, never a longer one, refused at assembly as a conformance finding naming the bound. A call that reaches its bound ends there and reads as cannot be determined, with the bound as its reason: a guard on that condition refuses a MUST and warns on a SHOULD (C-P2.5); the facts a move's update writes are unknown in the posterior, as an empty update's are (C-P2.6); an observation update or a fusion that reaches it leaves the facts it writes unknown, the reading still held apart (C-B5.34); a forecast, a conditioning function or the potential that reaches it gives the estimate cannot be determined (C-B5.10). It is never a code failure, which stays a raised fault (C-B2.5). Work the count does not reach is stopped, if at all, by stopping the rig, never by a verdict. A call into an oracle or a coupling is bounded by C-B2.6, not here.
>
> *Trace.* C8g (`notes/mission-3/research/mitigations/c8g-game-call-bound.md`); G-1 (CometBFT's ABCI++ Requirements 11 and 12); C-B2.5, C-B2.6; C-P1.9, C-P2.5, C-P2.6; his ruling, 31 Dec 2026, 12:58 (8.3), as the ACE read it; the ACE's call, `WP35-decisions.md`, Fri 01 Jan 2027, 14:37
>
> *Test form.* Provision a bound and bind three conditions: one that never ends, one that ends within the bound and one that raises. The first reads cannot be determined naming the bound, refused under a MUST and warned under a SHOULD; the second gives its verdict; the third is a code failure. Run each twice in one process, once in a fresh process after a warm one, and on a replay: the same counts and verdicts. A move's update that never ends: each fact it writes unknown in the posterior. An observation update that never ends: the reading held, each fact it writes unknown. A forecast that never ends: the estimate cannot be determined naming the bound. A game declaring a shorter bound: its calls end at it; one declaring a longer bound: refused at assembly naming the bound.

With it, C-B5's Refusals name C-B5.38 beside C-B5.9 at the state check's first stage and beside C-B5.10 at the estimate, and their last sentence reads: "At assembly: a conformance finding naming the bound, for a game's bound on an oracle's call, an execute's job, a held request's wait or a call into its own code longer than the custodian's (C-B2.6, C-P4.11, C-B5.35, C-B5.38)." No other clause's meaning changes; C-B2.6 and C-K7.5 are as written.

### What phase 4 would build

1. **The meter**, chosen by a phase 4 trade with adoption weighed (the Recommendation). B's: a wrapper around each call C-B5.38 names, counting `sys.monitoring`'s jump and call events local to the game's own code objects (`set_local_events`; the global set counts the standard library's caches and first imports), under one tool id, with the image pinning `PYTHONHASHSEED`, raising at the bound. F's: the sandbox, with his allowance for its binary. B's pitfall in the probe: the meter switches its events off before it raises, or the handler's own jumps raise again.
2. **The bound's declarations:** the custodian's count at rig build, with its calibration in time on the image; a game's shorter count; the assembly check.
3. **The watchdog**, under B, the custodian's tooling: a wall-clock limit per call, past which it stops the node or rig by its own process id and names the call. After such a stop the custodian lowers the count or the game changes, which is a new version of the rig, since replayed verdicts change with the bound.
4. **Tests** to C-B5.38's test form, in `spec/`'s suite and through the node; the C8e reproduction as one of them, beside the game's own span bound on a stamp, which C8j built in the harness's copy of stock gauging (O-21's pick (b)); C8f added no bound at the node.

### Findings

1. **A coupling's answer on CometBFT (new; reported to the PM).** C-K7.5 reads a coupling that times out as cannot be determined, a wall-clock verdict, and a coupling is called at the state check inside `FinalizeBlock`. The time page records the estimate's oracle answer in the block (G-9) but says nothing of couplings, so a slow coupling can split verdicts across validators or replays. Alternatives: (a) record each coupling's answer in the block as the estimate's is; (b) bound in-process couplings by C-B5.38's count; (c) as today. It is not this trade's, since a coupling is an oracle in a slot, so it goes to the PM for a unit of its own, not deferred (02:22 (1)).
2. **Evidence bearing on a past trade.** The image study (S13, `notes/mission-3/design/trade-studies/image.md`) fixes one image per game; B's agreement rests on it, since a step count changes with the interpreter. No flip: the evidence adds a reason for that study's pick, named for its record (02:22 (2)).

## Losing options and what would reopen them

- **B and F, the two meters (4.05 and 4.25).** Not losers: C-B5.38 is the meaning of both, and the meter is phase 4's (the Recommendation). B leads the meter if a new binary weighs above 0.203 or agreement below 0.062, or if its count is shown the same in a fresh process and a warm one (its agreement cell to 5); F's binary, or a rewrite of the games in Starlark, is his (R-15, R-10).
- **A, a wall-clock bound (3.10).** Reopen if the ruling's unit, time, weighs above 0.605, or on a deployment that never replays and never runs a second validator, where agreement weighs nothing; it is then B's contract with a clock in place of the count.
- **E, a recorded verdict (3.05).** Reopen with one validator only and no second validator's blocks, where its recorded verdict replays safely; no weight alone puts it first.
- **D, as today (2.50).** Reopen only if thinness weighs above 0.667.
- **C, declared total (2.35).** Not reopened: `carried` is total and stalls, and a restart replays the stall (G-2). No weight puts it first.
