# Trade study S12: the MCP and command-line adapter

| | |
|---|---|
| **Status** | WP28 study S12, a record of deliverable D-1 (`work-packages/WP28-scope-of-work.md`; mission R-18). A recommendation for the ACE's call, logged in `work-packages/WP28-decisions.md`. Re-read after S11's recommendation (R-7), because the log destination is S11's. |
| **Commit read** | `66fd988e0` on `dev` (30 Dec 2026), re-checked after merging `dev` at `462cf9ba6`: C-B5 (Version 0.7) in `notes/mission-2/architecture/contracts/adapter.md`, clauses C-B5.4 and C-B5.11 and the five operations of C-B5.1; the symbols below in `spec/` as merged. |
| **Level** | Physical: what the adapter's MCP wire and command line are built on, and where each sits. |

## Question

What does the adapter use for the MCP wire (an MCP SDK, or own code over the standard library) and for the command line (`argparse` or a library), and in which of the five places does each sit?

- **Serves.** C-B5 (Version 0.18): the five operations (C-B5.1), rows computed as the act is (C-B5.4), a refusal that reports every failed check (C-B5.11), and the adapter clauses that bound the choice: C-B5.19 (no SDK in the core; the adapter reuses it as is behind one seam), C-B5.20 (the same result on both adapters), C-B5.21 (the wire's checks are the adapter's), C-B5.22 (the tool list is the listing), C-B5.23 (one image per game). Mission R-5, R-11, R-18, G10.
- **Carried from Mission 2.** `notes/mission-2/architecture/trade-studies/mcp-image.md` found that the core does not need the SDK and recommended reuse behind one seam, the line left to a spike. Its alternatives A (SDK 1.x), B (SDK 2.x), C (SDK in the core) and D (build the wire) are the candidates here (default 3); its packaging half is S13's.
- **No research entry.** The research record has none for the adapter (WP28 R-3), so each alternative traces to `mcp-image.md`. The command-line libraries trace to neither; the question names them.
- **Not decided here.** The log destination (S11's; treated as open). The base image and stage layout (S13). C-B5.10's gating of the estimate on the role check (S4's).

## Sources

All read on 30 Dec 2026; public pages and repository files only; no private source opened.

- Contracts and spec as merged: `notes/mission-2/architecture/contracts/adapter.md` (C-B5.1 to C-B5.5, C-B5.19 to C-B5.23, open points 14 and 17); `spec/logical/listing.py`, `spec/logical/components.py`, `spec/functional/base.py`, `spec/physical/component_map.py` (the `adapter_seam` row); `pyproject.toml` (`dependencies = []`); `mcp-image.md`; S6's note (`notes/mission-3/design/trade-studies/playbooks.md`, finding 2) and S10's (`notes/mission-3/design/trade-studies/oracle.md`, "The cost bound").
- `mcp` (Python SDK): https://pypi.org/project/mcp/, 2.4.1, 23 Dec 2026, MIT; history https://pypi.org/project/mcp/#history (2.0.0 on 28 Jul 2026, seven releases to 2.4.1; last 1.x is 1.30.0, 7 Sep 2026). Repository files: https://github.com/modelcontextprotocol/python-sdk (README), https://raw.githubusercontent.com/modelcontextprotocol/python-sdk/main/docs/migration.md (first half read; the page was truncated), https://raw.githubusercontent.com/modelcontextprotocol/python-sdk/v1.x/README.md.
- MCP specification 2026-07-28: https://modelcontextprotocol.io/specification/2026-07-28/server/tools and https://modelcontextprotocol.io/specification/2026-07-28/basic/transports.
- Command line: https://docs.python.org/3/library/argparse.html (standard library; the page describes Python 3.15.3 and states no licence of its own); https://pypi.org/project/click/ (8.5.1, 6 Nov 2026, BSD-3-Clause); https://pypi.org/project/typer/ (0.35.0, uploaded 31 Dec 00:30 UTC, which is 30 Dec in New York; MIT).
- Read, not weighed: https://pypi.org/project/fastmcp/ (4.2.12, 28 Dec 2026, Apache-2.0).
- Resolved trees, measured in scratch with `uv pip compile` (uv 0.9.18, Python 3.12; `pyproject.toml` and `uv.lock` untouched): `mcp>=2.4.1,<3` gives 28 packages (among them `click`, `cryptography`, `cffi`, `starlette`, `uvicorn`, `httpx2`, `mcp-types`, `opentelemetry-api`); `mcp>=1.30,<2` gives 29; `click` alone 1; `typer` 12.

**Re-read after WP27's acceptance (`47c866fd7`).** Commit read: `66fd988e0`, re-checked at `462cf9ba6` (the "Commit read" row). `git diff 66fd988e0 47c866fd7 --stat` over the cited files: `adapter.md` 14 lines (C-B5.15's wording and the Interface's action sentence, the Version, Rests on, Refusals; C-B5.1, C-B5.4, C-B5.11 and C-B5.19 to C-B5.23 untouched); `spec/functional/base.py` 437; `spec/logical/components.py` 75; `spec/logical/listing.py` 69; `spec/physical/component_map.py` 31; `spec/logical/declarations.py` (`Play`) and `pyproject.toml` unchanged. Moves nothing: in `base.py`, `Reply` and `Refusal` keep their form (the receipts, `Act.identity` and the settled queue are added beside them, and `Replied` is unchanged), so the one typed body of C1 holds; `spec/logical/listing.py::evaluate` still computes every row's estimate at once (it now calls `_evaluated`), so the answer on point 14 and F1's cost stand; the `adapter_seam` row of `component_map.py` is unchanged (the receipt input is added and the persistence rows are removed, U5b and U7). The receipt input and an act's optional identity (U5b, C-B5.26) add an argument the tool's schema takes from the declarations, which C3 already says. F1 (C-B5.22 incomplete) stays open: C-B5.22 is untouched. C-B5 was read at 0.7 and is now 0.8, not rewritten. **S11's settlement of the log** (standard error, one line and `\n` a write, taken by the image's runtime; ASCII key=value, bound 480) differs from what this study assumed: it treated the destination as open and said "the adapter logs nothing itself (C-B5.18)". Under S11's answers 3 and 4 (the `sink` seam is U8's; no adapter exists yet in `spec/`), the adapter binds `run_with_listing`'s and `listed`'s `sink` to a function writing the line to standard error and guards its failure in one helper, labelling the result `call line: cannot be determined` (S11, answers 3 and 4). That is a few lines of standard library in the adapter, on both adapters alike (C-B5.20), and it adds no package, so C6 and the other cells are as scored. Standard output stays the MCP wire's (stdio) and the command line's result body, so the destination clashes with none of A to D. The byte form and bound are not the adapter's concern: only the label rides on the result. A `tools/list` now also emits one line (operation listing), a small addition to F1's cost. No cell moves, the totals, sweeps and draws stand, and the recommendation stands. The "Log destination: open" paragraph and the "not decided here" clause on it are resolved by S11.

**Re-read after WP30 and WP31 (head `df47fcbdb`).** The closing note above reads the contracts at `47c866fd7`; this one reads them at the head, `git diff 47c866fd7 df47fcbdb -- notes/mission-2/architecture/contracts/`. Versions now: C-B5 0.18 (read above at 0.7 and 0.8; the Serves line cites 0.18, and the Commit read row stays as the study read it) and C-P6 0.1 (unchanged). The adoption of CometBFT (`notes/mission-3/research/reuse/recommendation.md`) is not weighed here: this study's re-read against it waits for the round trip (U18c's index says so). Re-read against the contract text only; no page was re-read and no tool run, so the measured trees, versions and dates stand as read on 30 Dec 2026.
- **Cited clauses whose text did not change.** C-B5.1, C-B5.2, C-B5.11, C-B5.19, C-B5.20, C-B5.21 and C-B5.23 read as at `47c866fd7`, and so does open point 17 (the SDK line is phase 3's, with the spike and the resolved trees). Criteria C1, C2, C5, C6 and C7 trace to these and to the packages measured, and the `adapter_seam` row of `spec/physical/component_map.py` and `pyproject.toml` (`dependencies = []`) are unchanged since `47c866fd7`, so those cells stand. C8 traces to C-B5.20 and the catalogue, and stands.
- **C-B5.22 (criterion C3; finding F1).** The clause now says what a tool is: one entry of the tool list is one action in one case (or in none, for a row of no case), a row the listing returns for the actor's roles that the first stage does not refuse as not afforded or not admissible, a row that reads cannot be determined staying with its reason; the filter is the role check and that first stage; a fetch is one listing, a lookup that calls no oracle but a coupled guard's coupling (C-B5.3, C-B5.4). Against F1: F1 found the clause incomplete on two points and read a tool as an action with the case as an argument whose enum is the listing's cases, adding "if he rules a tool to be a row, the list grows by case". The clause is that second reading: a tool is a row, one entry per action and case. F1's other point, that a `tools/list` costs the oracle calls of every row for each client refresh, no longer holds: a listing calls no oracle (the estimate runs only when a move is made, C-B5.3, C-B5.4, point 14), and a coupled guard's coupling is called only where no answer is kept or a fact it reads changed, the kept answer being held in the rig's working state keyed by the coupling, the case and the values read, and by no actor, role or session (C-B5.4, C-B5.16). So "no session kept" (criterion C3) is now stated by the contract and the adapter keeps no answer of its own. F1 is answered; the study's `ttlMs` 0 and `cacheScope` private remain the adapter's own choice and the kept answer makes a fetch cheap either way.
- **Effect of C-B5.22 on C3's cells.** The cells score whether the tool list is the actor's listing, per request, with schemas from the declarations and no session: A (5) by our `tools/list` handler; B, C and D (4) because `on_list_tools` returns a full result with explicit schemas and the per-call credential route is unconfirmed. Tools per row instead of per action change what the handler returns (a longer list, the case fixed in each entry and no case argument in its schema) and not who produces it or what it needs from the credential, so the same doubt sits on B, C and D and the same ease on A. The tool name's form for an action and a case (what characters and length the MCP revision allows) was not read and is left to the seam's first build; it is the same in every option. No cell moves.
- **C-B5.3, C-B5.4 (criteria C1 and C3, the physical choices table).** C-B5.3 adds that a listing takes no reading and calls no oracle, and C-B5.4 that a row of an action a rule binds names the estimate as not evaluated, with that reason, and never reads as allowed. The refusal's form (C-B5.11) and the two adapters' agreement (C-B5.20) are as read, and a row "not evaluated" is a typed part of the same body, so C1's cells stand. Two rows of the "Physical choices" table are superseded by point 14 and are left as written with this note as their disposition: the answer "at once, as `spec/logical/listing.py::evaluate` does" is the specification's and not the contract's any more (the contract says a listing runs none; `spec/logical/listing.py` has not changed since `47c866fd7` and still evaluates each row's estimate, a `spec/` gap for phase 4), and the left item "a bound on the calls in a listing" loses its oracle half, since a listing calls none; what stays is a bound on the coupling calls of a listing, which C-B2.6's bound on a call's wait gives per call (C-K7.5: one that times out is cannot be determined, not kept), and the size of the list, which now grows with the cases (one entry per action and case) and is still unmeasured.
- **C-B5.10.** The clause now says the estimate "applies each of the action's rules" (C-K4). The study cites it only for the estimate's gating on the role check, which is S4's, so no cell rests on it and none moves.
- **C-B5.5 (criterion C2).** A read of a case that gives a move's identity returns to that move's actor alone the execute's answer held under it, and to any other actor none. The read already passes identification (C-B5.2) and the adapter passes the credential to it unchanged (C-B5.21) on both adapters, so C2's cells (the credential passes unchanged) are as scored; the read is a case read and not a sixth operation, so the five operations are still the five (C-B5.1).
- **Not cited and not re-read.** C-B5.28 to C-B5.37 (the sequencing machinery: two instants on each call, a pool, a reply that waits for its batch under a declared rule, C-B5.37) are not cited by this study and enter no cell. They ask the same of every option (a wire that holds a call open and a request that may carry its own time and counter), and C-B5.37 is among the clauses whose text the packet's A3 may still change, so any re-check of them waits for that text.
- **Robustness.** No cell of the Scores table moves, so the totals (D 3.70, B 3.65, A 3.50, C 3.30), the flip table (C2 below 5.56, C3 above 25.0, C6 above 25.0, C7 below 3.57, with A leading past each), both 20,000-draw sets at seed 4 and the dropped-criterion sensitivity (A 3.80, B 3.72, C 3.44, D 3.56) stand as printed; `tests/scripts/test_trade_study_numbers.py` reruns them from the tables. The recommendation (D, `mcp` 2.x behind one seam with Click, in the adapter and never the core) stands; its conditions (Click a direct dependency; a rescore if the spike fails) are as written.
- **Findings.** F1 is answered by C-B5.22 as set out above (a tool is one action in one case; a fetch calls no oracle). The records note (no research entry for the adapter) is as it was.

**Re-read after the round trip (head `071d8b516`).** Read as in S5's note, with `notes/mission-3/research/mitigations/credentials.md` (entry) and the matrices `matrix-c2.md`, `matrix-c3a.md`, `matrix-c6.md`, `matrix-c7.md` and `matrix-m7d.md`. No tool was run and no page re-read, so the measured trees, versions and dates stand as read on 30 Dec 2026. Entry is the one new stage: it runs in the rig's process beside the node, where the engine receives a call from the adapter, so the adapter's seam ends where it did. Cell by cell:
- **C1 (a typed refusal reaches the actor as its own type), no move.** The refusal's body is the core's and the same on both adapters (C-B5.20). The round trip keeps it: C-B5.11 passes in `matrix-c2.md`, `matrix-c3a.md`, `matrix-c3b.md` and `matrix-c6.md`; F-15 (CheckTx names only the kind) is closed by `matrix-c7.md`'s C-B5.6 row (codespace `intake`, the check, kinds and names). One edge is his and already open: a call over the node's 1 MB item bound is refused before `CheckTx` with no record (H9); under (a) it reaches the actor as a transport failure, on both adapters alike. Alike on both adapters: an item past entry's window is refused at `CheckTx` with code 5, `expired`, with no refusal type and no record (`matrix-c7d.md`, the C-B5.29 row), and F-2's cache refusal, an RPC error no adapter could type, is off by the profile's fifth point (`cache_size = 0`).
- **C2 (the wire's checks hold, the credential passes unchanged), no move.** The adapter passes the credential to entry unchanged, and entry gives it to the authority unread and drops it (`credentials.md`, section 4; C-B4.8, C-B5.29). Nothing of the wire's own checks moves to the engine.
- **C3 (the listing per request, no session), no move.** The listing reaches the application as a query under the caller's identification and enters no block (`matrix-m7d.md`, the C-B5.3 row). Its cost stays the contract's (no oracle), and `spec/`'s listing still calls one, a phase 4 gap the matrix names.
- **C4, C5, C7, C8, no move.** A write now replies queued and settles by a later receipt (W-1; `matrix-c6.md`, the C-B5.25 row passes), and a reply waits for its block, about 0.14 s at the profile's 10 ms wait (F-12). Both are the core's typed body, the same under every option, and the study already set C-B5.28 to C-B5.37 aside for that reason. The seam is still the one file, since entry sits behind it. No client was tried.
- **C6 (footprint), no move.** The 28 and 29 packages are as measured. The engine's own pins (grpcio, protobuf and websockets in the round trip) belong to the image (S13's I6), not to the adapter's choice, and a shared package could only lower B, C and D's marginal cost. A's "`dependencies = []`" stays true of the adapter and ends for the image when the bindings land.

**Rescored.** No cell. The totals (D 3.70, B 3.65, A 3.50, C 3.30), the flip table, both draw sets and the dropped-criterion sensitivity stand as printed, and the recommendation (D, `mcp` 2.x behind one seam with Click, in the adapter and never the core) stands, its conditions as written. Nothing here changes a contract's meaning or adds a binary.

## Alternatives

| ID | Option | Concretely |
|---|---|---|
| A | **Own code**: the wire over the standard library, `argparse` | `tools/list` and `tools/call` over stdio (newline-delimited JSON-RPC) and a Streamable HTTP POST endpoint without streaming; the JSON-RPC errors, input validation, Origin and Host checks and the token's passage are ours. No dependency. |
| B | **`mcp` 2.x low-level server behind one seam file**, `argparse` | `mcp` 2.4.1 (`>=2.4.1,<3`), the carried alternative B. The seam registers `on_list_tools` and `on_call_tool` and supplies schemas from the declarations. |
| C | **`mcp` 1.x behind one seam**, `argparse` | `mcp` 1.30.0 (`<2`), the carried alternative A. |
| D | **`mcp` 2.x behind one seam, with Click for the command line** | As B, with the command line on Click 8.5.1. |

In every option the command line is a separate adapter that imports no `mcp` and builds one subcommand per operation and per action from the catalogue. Not scored: the SDK in the core (carried C), which C-B5.19 forbids; and Typer, which is D with 11 more packages (measured).

## Criteria and weights

| Id | Criterion | Trace | Weight |
|---|---|---|---|
| C1 | A typed refusal reaches the actor as its own type, a code failure as its own, and both adapters agree | C-B5.20; C-B5.11; mission R-5 | 15 |
| C2 | The wire's own checks hold and the credential passes unchanged | C-B5.21; C-B5.2 | 15 |
| C3 | The tool list is the actor's listing, per request, with schemas from the declarations and no session kept | C-B5.22; C-B5.2; C-B5.4 | 10 |
| C4 | Upkeep: the effort to keep current with a protocol and an SDK that move | mission G10, R-18 | 15 |
| C5 | A change of wire touches one seam | C-B5.19 | 10 |
| C6 | Footprint and new dependencies: packages resolved and image weight, counted once | mission R-18; C-B5.23; `pyproject.toml` | 20 |
| C7 | Standard clients can use it: the current revision, as the clients meet it | mission G6, R-11 | 10 |
| C8 | The command line renders the catalogue, with help and exit codes that name the kind | C-B5.20; mission R-11 | 5 |

The weights are the writer's judgement, and the flip table shows what each would change. The carried study's M1 (core free of a surface library) is not a criterion: the core is free in all four options, as C-B5.19 requires, so it would score 5 throughout; its "no new dependency" half is C6.

## Scores

Scale 1 (poor) to 5 (good). Totals are weighted means (maximum 5).

| | A Own code | B SDK 2.x | C SDK 1.x | D SDK 2.x with Click |
|---|---|---|---|---|
| C1 | 4: our handler maps each `Reply` and `Refusal` (`spec/functional/base.py::Reply`) to a result or an `isError` result, but we also own the JSON-RPC error and input-validation paths (tools page, error handling) | 4: v2 turns an uncaught handler exception into a generic internal error, so the seam catches every one and returns `isError`; automatic input validation is gone (migration guide), as it is ours anyway | 4: v1's low-level handler maps exceptions to `isError` itself (migration guide); validation is ours | 4: as B |
| C2 | 2: Origin, Host and token checks by hand for HTTP (transports page); the carried study scored a built wire 1 on protocol and security risk (`mcp-image.md`, M7), and this one is smaller only because 2026-07-28 has no session | 4: transports and the HTTP binding are the SDK's; the migration guide shows a verified access token read from the request, not how a low-level handler reaches the credential per call (page truncated), so not 5 | 4: the first mission's proven path (`mcp-image.md`, M7 scored 5); critical and security fixes only (v1.x README) | 4: as B |
| C3 | 5: our `tools/list` handler returns the listing for the credential on the request; the spec lets the list vary by the authorization presented (tools page) | 4: `on_list_tools` returns a full result with explicit schemas (migration guide); the credential's route into it per call is unconfirmed (the same truncated page) | 4: v1's `@server.list_tools()` has the same shape (`mcp-image.md`, M6 scored 4) | 4: as B |
| C4 | 2: we own every revision (2025-11-25, 2026-07-28) and the old-era `initialize` fallback that clients expect (transports page, "Backward Compatibility") | 3: the SDK tracks revisions behind the seam, but its one major in five months changed registration, errors and the HTTP library, seven releases followed, and `mcp-types` is pinned exactly (PyPI history, migration guide); the seam is rewritten at a major | 2: maintenance only, no release since 7 Sep 2026 while 2.x had three more (PyPI history); a line to leave | 3: as B; Click is already in `mcp`'s tree (measured), so it adds no line to track |
| C5 | 4: the wire is one module of ours, which is the seam; nothing third-party to replace | 5: one file holds every `mcp` import (`adapter_seam` in `spec/physical/component_map.py`; C-B5.19) | 5: as B | 5: as B; Click is imported only by the command-line adapter |
| C6 | 5: no package; `dependencies = []` stays (`pyproject.toml`) | 2: 28 packages resolved (measured), among them `cryptography` and `cffi`, and a new runtime dependency that mission R-18 wants studied, as this study does | 2: 29 packages resolved (measured), the same R-18 case | 2: as B; Click is among the 28, and a command-line-only image would gain one package |
| C7 | 2: the current revision by our reading of two pages, no client tried; the old-era fallback is counted in C4, not here | 5: the README says v2 speaks 2026-07-28; the SDK is what clients are tested against | 3: the v1.x README names no revision, so whether 1.30.0 speaks 2026-07-28 is unconfirmed; scored for the doubt | 5: as B |
| C8 | 4: `add_subparsers` builds a subcommand per operation and action from the catalogue; usage errors come back through an `ArgumentParser.error` override, a few lines (argparse page) | 4: as A | 4: as A | 5: groups, help and exit handling come with Click (Click page) |
| **Total** | **3.50** | **3.65** | **3.30** | **3.70** |

## Robustness

Method: seed 4, one standard-library `random.Random(seed)` generator for both draw sets, reseeded before each; single-weight sweep solved exactly (a tie is not a lead); in both draws a tie among leaders shares the draw; shares rounded half up from the counts (count / 200). The script is in scratch and not kept.

D leads at the base weights (3.70), B is 3.65, A 3.50 and C 3.30. B and D share every cell but C8, so D weakly dominates B, and B's share of the draws is not a measure of the SDK line. The real contest is A against the pair, which leads A by 0.15 (B) to 0.20 (D).

| Criterion (base) | Flip point of the leader (D) |
|---|---|
| C1 (15) | none in 0 to 100 |
| C2 (15) | below 5.56, A leads |
| C3 (10) | above 25.0, A leads |
| C4 (15) | none in 0 to 100 |
| C5 (10) | none in 0 to 100 |
| C6 (20) | above 25.0, A leads |
| C7 (10) | below 3.57, A leads |
| C8 (5) | none in 0 to 100 |

- **Random weights** (20,000 draws, seed 4): A 18.4%, B 0.0%, C 0.0%, D 81.6%. Counts: A 3,685, B 0, C 0, D 16,315.
- **Cell shifts** (20,000 draws, seed 4): A 13.9%, B 36.6%, C 8.1%, D 41.4%. Counts: A 2,783.42, B 7,317.42, C 1,610.08, D 8,289.08 (ties shared).
- **One cell alone** can change the leader inside the pair: a point more on B's C1, C2, C3, C4 or C6, or a point less on D's C1 to C7, puts B first; a point more on B's C8 or less on D's C8 ties them. No single cell puts A first.
- **The dropped criterion, as a sensitivity.** With the carried study's M1 at its old weight of 20 (core free and no new dependency, scored A 5, B 4, C 4, D 3) and the eight above scaled to 80, the totals are A 3.80, B 3.72, C 3.44, D 3.56: A leads, by 0.08. This is the one weighting under which A leads. Old C1 was dropped because its core-free half binds only the core, which is free in every option, and its dependency half counted packages a second time beside C6; it is shown so the weight of that call is visible. It does not by itself bring A back: A returns only as a C-B5.19 change request naming a failed spike check.

## Recommendation

**D as the working choice: `mcp` 2.x behind a one-file seam, with Click for the command line, in the adapter, never the core.** C-B5.19 already places the SDK behind one seam; this study confirms it on the scores (D 3.70, B 3.65, A 3.50, C 3.30). B and D share every cell but C8, so D weakly dominates B, and the real contest is A against the pair, which leads A by 0.15 to 0.20. Point 17's spike confirms the line: a stdio and Streamable HTTP wire, with Origin, Host and token checks, against two revisions (2025-11-25 and 2026-07-28), and the per-call credential route read whole. Two conditions:

- **Click is a direct dependency**, pinned in the lock and never relied on through `mcp`'s tree.
- **A rescore if the spike fails:** if the spike sends the MCP side to own code (A), the command-line choice is rescored then.

**The strongest alternative, A (own wire), and what would bring it back.** Its case is C6 and C3: it adds nothing, and the 2026-07-28 revision, with no session and newline-delimited stdio, makes a tools-only server small. A leads if the weight on footprint (C6) or on the tool list (C3) passes 25.0, or the weight on wire checks (C2) or on current-client reach (C7) falls below 5.56 or 3.57; C2 and C7 are far from their base, and so is C3 (25.0 against 10); C6 (25.0 against 20) is the nearest. A returns only if the SDK fails a spike check (the Origin, Host or token checks, either revision, or the per-call credential route), and then as a contract-change request on C-B5.19 naming the failed check. The seam keeps either choice cheap to reverse.

**argparse: the criterion not scored.** That `argparse` is in the standard library, and so adds no package to a command-line-only image, is a criterion this study did not score, and it is not scored now. It would weigh only if the MCP side went to own code, when the whole footprint argument turns and the command-line choice is rescored.

**Place.** The adapter package (`byoo-surface`), outside the core. `pyproject.toml` and `uv.lock` are unchanged by this study; adoption is the ACE's call and the code is phase 4's.

**The five operations over the two adapters.** One catalogue from the declarations renders both (C-B5.1, C-B5.20): the MCP wire serves one tool per action in the actor's listing plus the fixed reads, the command line a subcommand for the same set, and a typed result or refusal is one body (`spec/functional/base.py::Refusal`, `spec/logical/components.py::Replied`) carried as `structuredContent` and as JSON on standard output, a refusal as `isError` and a nonzero exit that names the kind.

**Credential.** It travels as a bearer header per request over HTTP, and as an environment value over stdio and on the command line, attached to every call unchanged (C-B5.21). Left to S4: which value, who verifies it, and whether it may be fixed per process (note C-B5.2: no identity kept between calls).

**S6's question: how the plays beside each row are rendered (C-B5.22), answered.** Each row carries `guidance` and a separate `plays` list in declared order, each play whole (`text`, `role`, `stage`, `worked`, as `spec/logical/declarations.py::Play` holds them), uncut and never merged with the guidance (C-P6 (Version 0.1)); the command line prints them under `plays:` and `--json` prints the same body as MCP. The tool list's descriptions carry the action's guidance only, since a tool spans cases and a play's address is a role and a stage.

**Physical choices in this study's clauses.**

| Choice | Hit in `adapter.md` | Answer |
|---|---|---|
| The SDK line, and a wire layer of the adapter's own if the SDK is unused (point 17; C-B5.19, C-B5.21) | "The home is phase 3 (D-4), with the spike and the resolved trees" | Left: the spike settles the SDK line. The resolved trees are measured above (28 and 29 packages); the spike is not run, no code being in scope. |
| Whether a listing computes every row's estimate at once or on request (point 14; C-B5.4, C-B5.11) | "if an uncomputed row reads not evaluated" | Answered: at once, as `spec/logical/listing.py::evaluate` does, the oracle calls of every row. That is F1's cost: every `tools/list` runs them. No on-request path exists among the five operations. |
| A bound on the calls in a listing, and on a listing's size (from S6 and S10) | "The cost of the oracle is phase 3's to bound" | Left. The call bound is not the adapter's: it reaches the core only through the five operations and cannot count calls inside `evaluate`. A value held in listing evaluation, with the cost bound, is S4's and phase 4's; rows past it read not evaluated, naming that reason (C-B5.4). The size bound is left too: the adapter will not cut a play's text, C-B5.3 gives the listing no narrowing by case, and the size is unmeasured. |

**Findings.**

- **F1: C-B5.22 (Version 0.7) is incomplete.** It reads in full: "What an MCP adapter lists to an actor is what the listing returns for that actor's roles: the tool list's filter by role is the role check, not a second one." It does not say what a tool is (an action across cases, or a row), nor that a `tools/list` call then costs a listing: the oracle calls of every row, once for each client refresh. This study reads a tool as an action, with the case as an argument whose enum is the listing's cases, and sets `ttlMs` to 0 and `cacheScope` to private. If he rules a tool to be a row, the list grows by case. No contract edited.
- **Note (a records gap, not a finding):** the research record has no entry for the adapter.

**Log destination.** Open and S11's. The adapter logs nothing itself (C-B5.18), so no choice here depends on it; this study is re-read after S11 (R-7).

## Losing options and what would reopen them

- **B (`mcp` 2.x with `argparse`):** reopen if the spike fails and the MCP side goes to own code, or if a standard-library criterion is scored and outweighs Click's one point on C8.
- **A (own wire):** reopen on a failed spike check, as above, through a contract-change request on C-B5.19 naming the check.
- **C (`mcp` 1.x):** reopen only if 2.x proves unstable in its first releases; a line with no release in nearly four months is not a base to start from.
- **Typer:** D with 11 more packages; reopen only with Click.
- **The SDK in the core:** not reopened; C-B5.19 and mission R-12 forbid it.
