# Mission 3, phase 4: the work breakdown (draft)

| | |
|---|---|
| **For** | The chief engineer's OK on the plan for phase 4, once he has read the design. Phase 4 starts on his word; nothing here opens a package. |
| **Status** | DRAFT by the ACE, 2 Jan 2027, with a fresh review's fixes applied. Only the first package needs to be firm; the rest is revisited at each acceptance. |
| **Inputs** | `MISSION-3.md` (phase 4, D-7, G4, G5, G7, R-10, R-12, R-15, R-16, R-18, and the non-goals); the accepted design (`notes/mission-3/design/README.md`, the thirteen studies, the contracts at their current Versions); `notes/mission-3/design/candidate.md` section 4 (base defects 1 to 37, N1 to N6, the engine inputs, the other phase 4 inputs); the closure and the four games as acceptance tests. |

## What phase 4 delivers

The base (D-7) is byoo's own code under `src/byoo`. It is built from the accepted design and serves each game through MCP and a command line, with an image definition. Its gate is the ACE's acceptance, then **M7**, his merge.

**Done means three things are true at once:**
1. Every contract clause's test form passes against the base, or names why it can't run here and which later phase runs it.
2. The fishery's closure and the four test games run on the base in place of the phase 3 harness, with the same results.
3. The core imports no library of a representation, an adapter or a standard tool, and its line count stays under mission R-12's limit: 14,998, the first mission's engine.

**What each package starts from** (R-16). Each brief names what it reuses:
- `spec/` (about 4,700 lines), the design's executable form;
- the phase 3 closure's working components: the fishery's engine application, ledger, logging carrier, oracle jobs and adapter;
- the first mission's engine, at its reference commits.

Nothing is written fresh where one of these meets the contract.

## The packages, in order

Each line gives the package's goal and what it fixes for those after it. Sizes are in units of about 600 lines, each written test first and reviewed fresh.

| # | Package | Goal | Fixes for later | Size |
|---|---|---|---|---|
| WP41 | **The base's frame and its contract suite** | `src/byoo` as a built package, with the physical architecture's core and adapter layout, still empty; the import-graph test extended to it (R-12's thin core); and the conformance suite's frame: a registry of every contract clause, each with its test form's status (passing, failing with the package that closes it, or not runnable here with the phase that runs it), run first against `spec/` | The layout every package fills; the one suite every package turns green; the line count measured from the first commit, for the core and for all of `src/byoo` | 2 to 3 |
| WP42 | **The game's declaration and its assembly** | The world model, rules, metrics, roles, playbooks and couplings as a game declares them (S1 to S4, S6, S7; C-P1 to C-P6, C-K7's interface), with every assembly refusal, the open-circuit check (C-B1.18) among them | The game object every later part reads | 4 to 6 |
| WP43 | **The ledger and the logs** | The hash chain, its envelope and byte forms (versions 1 and 2), the chain of no case, the deviation event, the chains' heads and C-B5.16's restart rule; the one log line and its sink (S5, S11; C-B3, C-P4's recording clauses) | What resolution records and rebuilds from. It can run beside WP42 | 2 to 3 |
| WP44 | **The boundaries: hookups and identity** | Sensor, actuator and oracle as byoo-side interfaces (S8 to S10; C-B1, C-B2, C-K1 to C-K6), with each call's bound and the oracle's assembly checks (C-B2.3); the identity authority's interface and the roles mapping (C-B4, R-10), with the file authority for tests and local use; a reference hookup for each on an emulated platform (N1) | Everything resolution reads from and acts on. It starts once WP42 lands | 3 to 5 |
| WP45 | **Resolving moves on the base alone** | The state check, the decision, the move's states (admitted, queued, applied, stale, unknown), the stale test, tokens, spent identities, the held state and its store, the listing (S9; C-B5's machinery, C-P4's rules), the step limit on game code (C-B5.38, with a short trade on how steps are counted), and the engine slot's default filling, in which the base settles each move in its call | A base that plays a game end to end in process, on WP42 to WP44 | 4 to 6 |
| WP46 | **The engine slot's sequencing filling** | CometBFT as the adopted engine for games that declare sequencing: the application side, the clock item at each block's head, each coupling's answer recorded in the block for replay, several validators judging another proposer's block as their own (the engine inputs O-4, O-5, O-8, O-10, O-11, O-13, and C8h), O-21's bound on a game's own timestamps, and the stuck oracle call's cap, with the engine run out of process | Moves that settle by a later receipt, on a real engine | 3 to 5 |
| WP47 | **The adapter: MCP and the command line** | Each game served as MCP tools, one per action and case, from the listing (C-B5.22), and as a command line (S12), starting with S12's spike check (its own wire comes back only if the spike fails) | How designers and players reach a game. Phase 5's examples run through it | 3 to 4 |
| WP48 | **The image** | The two-stage Containerfile (S13), built and run locally | A deployable rig | 1 |
| WP49 | **Phase 4 close** | The closure's fishery and the four test games moved from the phase 3 harness onto the base, with the same results; every clause of the suite accounted for; the core's line count (the figure R-12 bounds, not all of `src/byoo`) under 14,998, and the import graph; a fresh acceptance review | M7 | 2 to 3 |

**Order and overlap:**
1. WP41 comes first.
2. WP42 and WP43 can run side by side.
3. WP44 follows WP42.
4. WP45 follows WP42 to WP44.
5. WP46 and WP47 follow WP45 and can run side by side.
6. WP48 can come any time after WP47.
7. WP49 is last.

## Where each phase 4 input goes

Every item of `candidate.md` section 4 has a home. WP41's registry carries this table, and WP49 checks it is empty.

| Package | Base defects | Other inputs |
|---|---|---|
| WP41 | None; it lists them all | N6: every clause phase 3 left unrun enters the registry with the package that runs it |
| WP42 | 13 (assembly checks), 14 (the fourth rule form), 24 (a listing row's guidance field), 33 (the kinds' fields and the blocks' forms), 34 (the huge-integer overflow) | C-K4.3 (several rules to an action); S1 F2, S2 F2 (c), S3's and S4's notes |
| WP43 | 21 (provenance), 27 (version 2 entries), 32 (the deviation event), 38 (`spec/`'s chain check and the events with no case) | N2 (provenance recorded as given); S9 F3 (the restart clause) |
| WP44 | 6 (test support's actuator), 7 (claims in the records), 9 (the actor's encoding), 11 (the file authority), 19 (an execute's answer held as a signal), 20 (the oracle against C-B2), 23 (asking oracles unbidden; the replay half is WP46's), 26 (a refusal's type-name bound), 28 (`bind`'s documentation), 29 (an unread metric input) | N1 (emulated platforms and authorities) |
| WP45 | 1, 2, 3, 4, 5, 8, 10 (the simplest game), 12 (the potential rules' estimate), 15, 16, 17, 18 (a guard reads the actor), 22, 25, 30, 31, 35 (the coupling's fact schema), 36, 37 | G-N2, M7d's listing gap and F-4 (the lags in WP35's mitigations README, section 7); S6 F2 (the listing's size bound, beside S11's line bound) |
| WP46 | 23's replay half | The engine inputs above; the clock item; O-21; the stuck call's cap. O-3 and O-15 are accepted observations, not design gaps |
| WP48 | None | N5 (the image built) |
| Out of phase 4 | None | N3 (what a game keeps between runs: phase 5's template game); N4 (tamper-evidence beyond the hash chain: waits on the binary it needs) |

## For his sight

**New runtime dependencies and binaries are his**, by his mandate. R-15 names a new binary, and a dependency needs a recorded trade study (G10). `pyproject.toml` has no runtime dependency today, so any is new. Three packages need his word before their scope is approved:
- **WP46** must speak CometBFT's application protocol at run time. The gRPC and protobuf pins are a dev-only group today. Either they become runtime dependencies of the sequencing filling, outside the core, or byoo writes the socket protocol's framing itself. A short trade decides, and his allowance is needed only if it picks the packages. The CometBFT binary itself is the engine he ruled at 12:13 on 1 Jan, and he allowed the pinned v0.38.17 at 00:21 on 1 Jan. Running it in a rig is the custodian's.
- **WP47** uses the MCP SDK and Click, as S12 picked, in the adapter, outside the core.
- **WP48** needs a container builder binary to build the image (N5).

**The step limit's meter** (WP45): a sandbox leads, and its binary would be his too.

**State rebuilt, not persisted:** the mission's non-goal holds. WP43 builds the chains' heads and C-B5.16's restart rule, and reads no ledger back, since three clauses forbid it and S9 rejected reading the log. Rebuilding the working state from the engine's blocks and the rig's file is WP46's replay. No package persists the full state.

**The line count:** R-12 bounds the core. WP41 reports both the core's lines and all of `src/byoo`'s, because the count script counts every file there, adapters included. A package that would push the core past 14,998 lines is seen early.

## What stays out of phase 4

- The examples, the three preconfigured games and the template game (phase 5);
- the documentation site (phase 6);
- the simplicity record and front doors (phase 7);
- live platforms and identity providers, which stay the custodian's, at deployment (N1).

## The first package, firm

**WP41, the base's frame and its contract suite**, is scoped first on his word. It writes no game logic. It gives phase 4 three things:
- its layout;
- its thin-core check;
- its measure of done: a suite that lists every contract clause and shows, from the first day, which ones the base doesn't yet pass and which package will make each pass.
