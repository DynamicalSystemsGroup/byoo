# Trade study S12: the MCP and command-line adapter

| | |
|---|---|
| **Status** | WP28 study S12, a record of deliverable D-1 (`work-packages/WP28-scope-of-work.md`; mission R-18). A recommendation for the ACE's call, logged in `work-packages/WP28-decisions.md`. Re-read after S11's recommendation (R-7), because the log destination is S11's. |
| **Commit read** | `66fd988e0` on `dev` (30 Dec 2026), re-checked after merging `dev` at `462cf9ba6`: C-B5 (Version 0.7) in `notes/mission-2/architecture/contracts/adapter.md`, clauses C-B5.4 and C-B5.11 and the five operations of C-B5.1; the symbols below in `spec/` as merged. |
| **Level** | Physical: what the adapter's MCP wire and command line are built on, and where each sits. |

## Question

What does the adapter use for the MCP wire (an MCP SDK, or own code over the standard library) and for the command line (`argparse` or a library), and in which of the five places does each sit?

- **Serves.** C-B5 (Version 0.7): the five operations (C-B5.1), rows computed as the act is (C-B5.4), a refusal that reports every failed check (C-B5.11), and the adapter clauses that bound the choice: C-B5.19 (no SDK in the core; the adapter reuses it as is behind one seam), C-B5.20 (the same result on both adapters), C-B5.21 (the wire's checks are the adapter's), C-B5.22 (the tool list is the listing), C-B5.23 (one image per game). Mission R-5, R-11, R-18, G10.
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

## Alternatives

| ID | Option | Concretely |
|---|---|---|
| A | **Own code**: the wire over the standard library | `tools/list` and `tools/call` over stdio (newline-delimited JSON-RPC) and a Streamable HTTP POST endpoint without streaming; the JSON-RPC errors, input validation, Origin and Host checks and the token's passage are ours. No dependency. |
| B | **`mcp` 2.x low-level server behind one seam file** | `mcp` 2.4.1 (`>=2.4.1,<3`), the carried alternative B. The seam registers `on_list_tools` and `on_call_tool` and supplies schemas from the declarations. |
| C | **`mcp` 1.x behind one seam** | `mcp` 1.30.0 (`<2`), the carried alternative A. |

Not scored: the SDK in the core (carried C), which C-B5.19 forbids; and the command-line library. In every option the command line is a separate adapter that imports no `mcp` and builds one subcommand per operation and per action from the catalogue; a scored command-line row would be equal across A, B and C, so the library is argued under Recommendation, "Why argparse".

## Criteria and weights

| Id | Criterion | Trace | Weight |
|---|---|---|---|
| C1 | A typed refusal reaches the actor as its own type, a code failure as its own, and both adapters agree | C-B5.20; C-B5.11; mission R-5 | 15 |
| C2 | The wire's own checks hold and the credential passes unchanged | C-B5.21; C-B5.2 | 15 |
| C3 | The tool list is the actor's listing, per request, with schemas from the declarations and no session kept | C-B5.22; C-B5.2; C-B5.4 | 10 |
| C4 | Upkeep: the effort to keep current with a protocol and an SDK that move | mission G10, R-18 | 15 |
| C5 | A change of wire touches one seam | C-B5.19 | 10 |
| C6 | Footprint and new dependencies: packages resolved and image weight, counted once | mission R-18; C-B5.23; `pyproject.toml` | 20 |
| C7 | Standard clients can use it: the current revision, as the clients meet it | mission R-11 | 15 |

The carried study's M1 (core free of a surface library) is dropped as a criterion: the core is free in all three options, which C-B5.19 requires, so it would score 5 throughout. Its "no new dependency" half is C6, where packages are counted once. A command-line row is dropped for the reason above.

## Scores

Scale 1 (poor) to 5 (good). Totals are weighted means (maximum 5).

| | A Own code | B SDK 2.x | C SDK 1.x |
|---|---|---|---|
| C1 | 4: our handler maps each `Reply` and `Refusal` (`spec/functional/base.py::Reply`) to a result or an `isError` result, but we also own the JSON-RPC error and input-validation paths (tools page, error handling) | 4: v2 turns an uncaught handler exception into a generic internal error, so the seam catches every one and returns `isError`; automatic input validation is gone (migration guide), as it is ours anyway | 4: v1's low-level handler maps exceptions to `isError` itself (migration guide); validation is ours |
| C2 | 2: Origin, Host and token checks by hand for HTTP (transports page); the carried study scored a built wire 1 on protocol and security risk (`mcp-image.md`, M7), and this one is smaller only because 2026-07-28 has no session | 4: transports and the HTTP binding are the SDK's; the migration guide shows a verified access token read from the request, not how a low-level handler reaches the credential per call (page truncated), so not 5 | 4: the first mission's proven path (`mcp-image.md`, M7 scored 5); critical and security fixes only (v1.x README) |
| C3 | 5: our `tools/list` handler returns the listing for the credential on the request; the spec lets the list vary by the authorization presented (tools page) | 4: `on_list_tools` returns a full result with explicit schemas (migration guide); the credential's route into it per call is unconfirmed (the same truncated page) | 4: v1's `@server.list_tools()` has the same shape (`mcp-image.md`, M6 scored 4) |
| C4 | 2: we own every revision (2025-11-25, 2026-07-28) and the old-era `initialize` fallback that clients expect (transports page, "Backward Compatibility") | 3: the SDK tracks revisions behind the seam, but its one major in five months changed registration, errors and the HTTP library, seven releases followed, and `mcp-types` is pinned exactly (PyPI history, migration guide); the seam absorbs it and is rewritten at a major | 2: maintenance only, no release since 7 Sep 2026 while 2.x had three more (PyPI history); a line to leave |
| C5 | 4: the wire is one module of ours, which is the seam; nothing third-party to replace | 5: one file holds every `mcp` import (`adapter_seam` in `spec/physical/component_map.py`; C-B5.19) | 5: as B |
| C6 | 5: no package; `dependencies = []` stays (`pyproject.toml`) | 2: 28 packages resolved (measured), among them `cryptography` and `cffi`, and a new runtime dependency that mission R-18 wants studied, as this study does | 2: 29 packages resolved (measured), the same R-18 case |
| C7 | 2: the current revision by our reading of two pages, no client tried; the old-era fallback is counted in C4, not here | 5: the README says v2 speaks 2026-07-28; the SDK is what clients are tested against | 3: the v1.x README names no revision, so whether 1.30.0 speaks 2026-07-28 is unconfirmed; scored for the doubt |
| **Total** | **3.40** | **3.70** | **3.25** |

## Robustness

Method: seed 4, one standard-library `random.Random(seed)` generator for both draw sets, reseeded before each; single-weight sweep solved exactly (a tie is not a lead); in both draws a tie among leaders shares the draw; shares rounded half up from the counts (count / 200). The script is in scratch and not kept.

B leads A by 0.30 at the base weights (3.70 against 3.40); C is 3.25.

| Criterion (base) | Flip point of the leader (B) |
|---|---|
| C1 (15) | none in 0 to 100 |
| C2 (15) | none in 0 to 100 |
| C3 (10) | above 30.77, A leads |
| C4 (15) | none in 0 to 100 |
| C5 (10) | none in 0 to 100 |
| C6 (20) | above 27.27, A leads |
| C7 (15) | below 5.56, A leads |

- **Random weights** (20,000 draws, seed 4): A 24.1%, B 75.9%, C 0.0%. Counts: A 4,829, B 15,171, C 0.
- **Cell shifts** (20,000 draws, seed 4): A 18.0%, B 68.6%, C 13.4%. Counts: A 3,605.33, B 13,718.33, C 2,676.33 (ties shared).
- **One cell alone** changes neither the leader nor makes a tie. Two cells tie A with B at 3.70 each (A's C4 and C7 each raised a point).
- **The dropped criterion, as a sensitivity.** With the carried study's M1 kept at its old weight of 20 (core free and no new dependency, scored A 5, B 4, C 4) and the seven above scaled to 80, the totals are A 3.72, B 3.76, C 3.40: B still leads, by 0.04.

## Recommendation

**B as the working choice: `mcp` 2.x behind a one-file seam, in the adapter, never the core; `argparse` for the command line.** C-B5.19 already places the SDK behind one seam; this study confirms it on the scores (B 3.70, A 3.40, C 3.25; B leads in 75.9% of random weights and 68.6% of cell shifts). Point 17's spike confirms the line: a stdio and Streamable HTTP wire, with Origin, Host and token checks, against two revisions (2025-11-25 and 2026-07-28), and the per-call credential route read whole. A returns only if the SDK fails one of those checks, and then as a contract-change request on C-B5.19 naming the failed check.

**The strongest alternative, A (own wire), and what would bring it back.** Its case is C6 and C3: it adds nothing, and the 2026-07-28 revision, with no session and newline-delimited stdio, makes a tools-only server small. The scores favour B when the weight on footprint (C6) stays under 27.27 and on the tool list (C3) under 30.77, or when B's C7 stays at 5; the weight on current-client reach (C7) below 5.56 would favour A. The fact that would bring A back is a failed spike check, not a weight: for instance the credential not reaching a low-level handler per call, or a revision the SDK cannot speak. The seam keeps either choice cheap to reverse.

**Why argparse.** Mission R-18 asks why a lighter tool or own code would not do. For the command line one does: `argparse` builds a subcommand per operation and per action from the catalogue in a loop, and its usage errors come back through an `ArgumentParser.error` override. Click 8.5.1 would do the same loop and is already in `mcp`'s resolved tree (measured), so under these criteria it ties; but the command-line adapter imports no `mcp`, and a command-line-only image would take Click as a new package that the standard library does without. Typer adds 11 further packages (measured). FastMCP (Apache-2.0, read, not weighed) has no trace in `mcp-image.md`.

**Place.** The adapter package (`byoo-surface`), outside the core; no dependency in the base's set. `pyproject.toml` and `uv.lock` are unchanged by this study; adoption is the ACE's call and the code is phase 4's.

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

- **A (own wire):** reopen on a failed spike check, as above: the SDK failing the Origin, Host or token checks, either revision, or the per-call credential route. It then goes to him as a contract-change request on C-B5.19 naming the check.
- **C (`mcp` 1.x):** reopen only if 2.x proves unstable in its first releases; a line with no release in nearly four months is not a base to start from.
- **Click, Typer:** reopen Click if the command line grows past what the catalogue loop serves cleanly; Typer is Click with 11 more packages.
- **The SDK in the core:** not reopened; C-B5.19 and mission R-12 forbid it.
