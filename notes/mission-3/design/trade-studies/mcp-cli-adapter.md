# Trade study S12: the MCP and command-line adapter

| | |
|---|---|
| **Status** | WP28 study S12, a record of deliverable D-1 (`work-packages/WP28-scope-of-work.md`; mission R-18). A recommendation for the ACE's call, logged in `work-packages/WP28-decisions.md`. Re-read after S11's recommendation (R-7), because the log destination is S11's. |
| **Commit read** | `66fd988e0` on `dev` (30 Dec 2026): C-B5 (Version 0.7) in `notes/mission-2/architecture/contracts/adapter.md`, clauses C-B5.4 and C-B5.11 and the five operations of C-B5.1; the symbols below in `spec/` as merged. |
| **Level** | Physical: what the adapter's MCP wire and command line are built on, and where each sits. |

## Question

What does the adapter use for the MCP wire (an MCP SDK, or own code over the standard library) and for the command line (`argparse` or a library), and in which of the five places does each sit?

- **Serves.** C-B5 (Version 0.7): the five operations (C-B5.1), the listing's rows computed as the act is (C-B5.4), a refusal that reports every failed check (C-B5.11), and the adapter clauses that bound the choice: C-B5.19 (no SDK in the core; one seam), C-B5.20 (the same result on both adapters), C-B5.21 (the wire's checks are the adapter's), C-B5.22 (the tool list is the listing) and C-B5.23 (one image per game). Mission R-11, R-2 and R-12.
- **Carried from Mission 2.** `notes/mission-2/architecture/trade-studies/mcp-image.md` found that the core does not need the MCP SDK and recommended reuse behind one seam, with the line to be chosen by a spike. Its alternatives A (SDK 1.x), B (SDK 2.x), C (SDK in the core) and D (build the wire) are the candidates here (default 3). Its packaging half (one image per game, its P1) is S13's.
- **No research entry.** The research record has no entry for the adapter (WP28 R-3), so each alternative traces to `mcp-image.md`. The command-line libraries have no trace in either: they are named by this study's question and recorded as a gap in the research record, not scored as research candidates.
- **Not decided here.** The log destination, which is S11's: this study treats it as open. The base image and stage layout (S13). Whether the estimate may be gated on the role check (C-B5.10, S4's).

## Sources

All read on 30 Dec 2026, public pages and repository files only; no private source opened.

- Contracts and spec as merged at `66fd988e0`: `notes/mission-2/architecture/contracts/adapter.md` (the Interface, C-B5.1 to C-B5.5, C-B5.19 to C-B5.23, open points 14 and 17); `spec/logical/listing.py`, `spec/logical/components.py`, `spec/functional/base.py`, `spec/functional/byoo.py`, `spec/physical/component_map.py` (the `adapter_seam` row: `mcp` 2.x, MIT, about 550 lines, with `starlette` and `uvicorn`); `pyproject.toml` (`dependencies = []`, `requires-python >=3.12`).
- `notes/mission-2/architecture/trade-studies/mcp-image.md` (the carried study); `notes/mission-3/research/hookups.md` (the oracle's entry: the MCP tools page as a candidate there).
- S6's note to S12 (`notes/mission-3/design/trade-studies/playbooks.md`, its finding 2 and the closing note) and S10's (`notes/mission-3/design/trade-studies/oracle.md`, "The cost bound").
- MCP Python SDK on PyPI: https://pypi.org/project/mcp/ (2.4.1, 23 Dec 2026, MIT, Python 3.11 or later) and its release history, https://pypi.org/project/mcp/#history (2.0.0 on 28 Jul 2026, then 2.0.1, 2.1.0, 2.1.1, 2.2.0, 2.3.0, 2.4.0 and 2.4.1; the last 1.x is 1.30.0 on 7 Sep 2026).
- SDK repository files: https://github.com/modelcontextprotocol/python-sdk (README: v2 speaks 2026-07-28; stdio, Streamable HTTP and SSE); https://raw.githubusercontent.com/modelcontextprotocol/python-sdk/main/docs/migration.md (handlers become constructor arguments; schemas explicit; automatic input and output validation removed; an exception in a low-level handler becomes a JSON-RPC internal error and no longer `isError`; `httpx2`, `opentelemetry-api` and an exactly pinned `mcp-types` added; read to its first half, the page being truncated); https://raw.githubusercontent.com/modelcontextprotocol/python-sdk/v1.x/README.md (v1.x is "the maintenance line", critical fixes and security patches, keep `<2`; names no protocol revision).
- MCP specification 2026-07-28: https://modelcontextprotocol.io/specification/2026-07-28/server/tools (`tools/list` may vary by the authorization on the request, not by connection; deterministic order; pagination, caching fields; protocol errors against tool execution errors with `isError`; no protocol session) and https://modelcontextprotocol.io/specification/2026-07-28/basic/transports (stdio is newline-delimited JSON-RPC; Streamable HTTP is one POST per message; every request carries its version and capabilities in `_meta`; earlier eras used an `initialize` handshake and clients fall back).
- Command-line candidates: https://docs.python.org/3/library/argparse.html (standard library, subparsers, `exit_on_error`; the page describes Python 3.15.3 and states no licence of its own); https://pypi.org/project/click/ (8.5.1, 6 Nov 2026, BSD-3-Clause); https://pypi.org/project/typer/ (0.35.0, dated 31 Dec 2026 on the page as shown, MIT, depends on `rich` and `pydantic` and vendors Click).
- Outside the candidates, read and not weighed: https://pypi.org/project/fastmcp/ (4.2.12, 28 Dec 2026, Apache-2.0, by Prefect). It has no trace in `mcp-image.md`, so it is not an alternative (R-3); see the last section.
- Resolved trees, measured in scratch with `uv pip compile` (uv 0.9.18, Python 3.12, 30 Dec 2026; `pyproject.toml` and `uv.lock` untouched): `mcp>=2.4.1,<3` resolves to 28 packages (including `click` 8.5.1, `cryptography`, `cffi`, `starlette`, `uvicorn`, `httpx2`, `mcp-types`, `opentelemetry-api`); `mcp>=1.30,<2` to 29; `click` alone to 1; `typer` to 12.

## Alternatives

| ID | Option | Concretely |
|---|---|---|
| A | **Own code**: the wire over the standard library, `argparse` | The tool server answers `tools/list` and `tools/call` over stdio (newline-delimited JSON-RPC) and a Streamable HTTP POST endpoint without streaming; Origin and Host checks and the bearer token's passage are ours. Command line: `argparse` subparsers built from the catalogue. No dependency. |
| B | **SDK 2.x, low-level server, behind one seam file**, `argparse` | `mcp` 2.4.1 (`>=2.4.1,<3`), the carried alternative B of `mcp-image.md`. The seam registers `on_list_tools` and `on_call_tool` and supplies the schemas from the declarations; the command line is as in A and imports no `mcp`. |
| C | **SDK 1.x behind one seam**, `argparse` | `mcp` 1.30.0 (`<2`), the carried alternative A. |
| D | **SDK 2.x behind one seam, and Click** for the command line | As B, with the command line on Click 8.5.1. |

Not scored: the carried alternative C (the SDK in the core), which C-B5.19 and mission R-2 forbid; and Typer, which is D with 11 more packages (`rich`, `pydantic` and others, measured) for what Click already gives, so every cell of it would be D's or lower. The command-line choice is isolated by B against D, and the wire choice by A against B against C.

## Criteria and weights

| Id | Criterion | Trace | Weight |
|---|---|---|---|
| C1 | The core free of a surface library, and no new dependency anywhere in the base's set | C-B5.19; mission R-2, R-12, G7, G8; `pyproject.toml` | 20 |
| C2 | A typed refusal reaches the actor as its own type, a code failure as its own, and the two adapters agree | C-B5.20; C-B5.11; mission R-2, R-5 | 15 |
| C3 | The wire's own checks hold and the credential passes unchanged | C-B5.21; C-B5.2 | 15 |
| C4 | The tool list is the actor's listing, per request, with the schemas from the declarations and no session kept | C-B5.22; C-B5.2; C-B5.4 | 10 |
| C5 | Upkeep: effort to keep current with a protocol and an SDK that move | mission G8, R-12 | 10 |
| C6 | A change of wire touches one seam | C-B5.19; mission R-17 | 10 |
| C7 | Footprint beside the core: packages and image weight | C-B5.23; mission R-12 ("reported beside") | 10 |
| C8 | Standard clients, old and new, can use it: the current revision and the fallback | mission G6, R-11 | 5 |
| C9 | The command line renders the catalogue, with help and exit codes that name the kind | C-B5.20; mission R-11 | 5 |

## Scores

Scale 1 (poor) to 5 (good). Totals are weighted means (maximum 5). A's wire includes the HTTP endpoint; its C3 cell is for that. If phase 4 serves stdio only, the cell reads 4 (the Origin, Host and token checks do not arise), and A's total is 4.35.

| | A Own code | B SDK 2.x | C SDK 1.x | D SDK 2.x with Click |
|---|---|---|---|---|
| C1 | 5: nothing added in the core or beside it; `dependencies = []` stays (`pyproject.toml`) | 4: `mcp` joins the adapter package only (`spec/physical/component_map.py`, `adapter_seam`); the core and the base's set are untouched | 4: as B | 3: as B, and the command-line path gains Click, which `argparse` does without |
| C2 | 5: our handler maps every `Reply` and `Refusal` (`spec/functional/base.py::Reply`) to a result or an `isError` result; nothing is generic | 4: v2 turns an uncaught handler exception into a generic internal error, so the seam must catch every one and return an `isError` result (migration guide); a few lines, but a duty | 4: v1's low-level handler maps exceptions to `isError` itself (migration guide); input validation is ours either way | 4: as B; Click's own usage exit shares code 2 with `argparse`, so the exit-code table is ours in both |
| C3 | 2: Origin, Host and token checks written by hand for HTTP (the spec's duties on a transport, transports page); the carried study scored a built wire 1 (`mcp-image.md`, M7) and this one is smaller only because the 2026-07-28 revision has no session | 4: transports and the HTTP binding are the SDK's; the migration guide shows a verified access token read from the request (`get_access_token`), but not how a low-level handler reaches the credential per call (page truncated), so not 5 | 4: the first mission's proven path (`mcp-image.md`, M7 scored 5 there); critical and security fixes only (v1.x README) | 4: as B |
| C4 | 5: our `tools/list` handler returns the listing for the credential on the request; the spec lets the list vary by authorization (tools page) | 4: `on_list_tools` returns a full result with explicit schemas (migration guide); the per-request credential's route into it is unconfirmed (the same truncated page) | 4: v1's `@server.list_tools()` is the same shape (`mcp-image.md`, M6 scored 4) | 4: as B |
| C5 | 3: two methods of the tools page and the stdio framing, and the stateless revision removed the handshake; the cost left is the old-era fallback and the two revisions the protocol has had since the carried study (2025-11-25, 2026-07-28) | 3: one major in five months changed registration, errors and the HTTP library, and seven releases followed in five months (PyPI history), with `mcp-types` pinned exactly; the seam absorbs it but is rewritten at a major | 2: maintenance only, no release since 7 Sep 2026 while 2.x had three more (PyPI history); a line to be left | 3: as B; Click is already in `mcp`'s tree (measured), so it adds no line to track |
| C6 | 4: the wire is one module of ours, which is the seam; nothing third-party to replace | 5: one file holds every `mcp` import (`adapter_seam`, C-B5.19) | 5: as B | 5: as B |
| C7 | 5: no package; the image is Python and our files | 2: 28 packages resolved (measured), among them `cryptography` and `cffi` | 2: 29 packages resolved (measured) | 2: as B; Click is among the 28 |
| C8 | 2: current revision only by our reading of two pages, and a client of the earlier era needs the `initialize` handshake we would also write (transports page, "Backward Compatibility"); no client was tried | 5: the README says v2 speaks 2026-07-28; the SDK carries the fallback | 3: the v1.x README names no revision, so whether 1.30.0 speaks 2026-07-28 is unconfirmed; scored for the doubt | 5: as B |
| C9 | 4: `add_subparsers` builds one command per operation and per action from the catalogue; usage errors come back through an `ArgumentParser.error` override, a few lines (argparse page, subparsers and `exit_on_error`) | 4: as A | 4: as A | 5: groups, help and exit handling come with it; a command per action is built from the catalogue as in A |
| **Total** | **4.05** | **3.85** | **3.65** | **3.70** |

## Robustness

Method (rerunnable; the script is in scratch and not kept). Seed 4, the standard library's `random.Random(seed)`, one generator for both draw sets. Single-weight sweep: each weight runs from 0 to 100, the other eight keep their proportions and rescale, totals are recomputed from the Scores table, and a flip point is where another option first leads (a tie is not a lead; solved exactly). Random weights: a fresh `random.Random(4)`; for each of 20,000 draws, `expovariate(1.0)` once per criterion in table order, normalised. Cell shifts: a fresh `random.Random(4)`; for each of 20,000 draws, for each option in table order, for each criterion in table order, `choice((-1, 0, 1))` added and clipped to 1 to 5, at the base weights. In both, a tie among leaders shares the draw equally. Shares are to one decimal place, rounded half up from the exact counts (count / 200).

A leads B by 0.20 at the base weights (4.05 against 3.85); D is 3.70 and C 3.65. The lead is C1's: A's five against B's four is worth exactly 0.20 of it, so the choice is whether not adding a dependency outweighs what the SDK carries for us on C3, C5 and C8.

| Criterion (base) | Flip point of the leader (A) |
|---|---|
| C1 (20) | below 3.03, D leads |
| C2 (15) | none in 0 to 100 |
| C3 (15) | above 22.73, B leads |
| C4 (10) | none in 0 to 100 |
| C5 (10) | none in 0 to 100 |
| C6 (10) | above 25.0, B leads |
| C7 (10) | below 3.57, B leads |
| C8 (5) | above 10.94, B leads |
| C9 (5) | above 29.63, D leads |

- **Random weights** (20,000 draws, seed 4): A 46.6%, B 22.2%, C 0.0%, D 31.2%. Counts: A 9,322, B 4,441, C 0, D 6,237. D beats B on weights alone whenever C9's draw exceeds C1's, which is the whole of their difference, so D's share is the command-line library's coin and says nothing of the SDK.
- **Cell shifts** (20,000 draws, seed 4): A 41.1%, B 32.1%, C 13.1%, D 13.7%. Counts: A 8,225.75, B 6,428.92, C 2,610.42, D 2,734.92 (ties shared).
- **One cell alone** never flips A: A's C1 lowered by a point, or B's C1 raised by a point, ties A with B at 3.85 and 4.05 respectively and no cell passes it. **Two cells** do: A's C3 and C5 each lowered by a point put B first (3.80 against 3.85), and so do B's C3 and C5 each raised by a point (4.10 against A's 4.05). The cells most open to doubt are B's C3 and C4 (how a low-level handler reaches the credential per call, unconfirmed) and A's C5 (the size of the old-era fallback, unmeasured); lifting B's C3 to 5 gives 4.00, still behind A.
- **What reopens it.** A weight on the wire's checks (C3) above 22.73 or on current-revision reach (C8) above 10.94 puts B first; a weight on a one-file seam (C6) above 25.0 does too; a weight on footprint (C7) below 3.57 does. If the weight on C1 were below 3.03, D would lead, which is the command-line choice read alone.

## Recommendation

**Place: the adapter (the surface package), never the core. Own code on the standard library, for the wire and for the command line (`argparse`); no dependency is added anywhere and `pyproject.toml` and `uv.lock` stay as they are.** The score is narrow (A 4.05, B 3.85) and rests on the weight of C1, so the ACE's call is whether to take it.

**Why a lighter tool would not do, and why no tool.** No lighter tool exists for the wire: the SDK is the lightest of the tools and adds 27 packages beyond itself (measured). The 2026-07-28 revision has no session and its stdio binding is newline-delimited JSON-RPC, so a server that serves only tools is two methods and a framing, which is small enough to own. `argparse` already builds a command per operation from the catalogue; Click adds nothing the catalogue loop lacks and one package where the command line stands alone.

**The outside tool that came closest, and what would flip to it: B, `mcp` 2.4.1's low-level server behind the one seam, with `argparse`.** It flips if the weight on the wire's checks (C3) exceeds 22.73 against the base 15, if the weight on reach of current clients (C8) exceeds 10.94 against 5, or if the facts under two cells move: the migration guide, read to its first half, showing the credential reaches a low-level handler per call (B's C3 and C4 each to 5 give 4.10, ahead of A), or phase 4 needing the Streamable HTTP endpoint with its Origin, Host and token checks on a public port, which drops A's C3 to 1 and leaves it at 3.90 against B's 3.85 (still A, by 0.05). If the HTTP endpoint is judged out of reach of own code, the safe reading is stdio only for A (its C3 then 4 and its total 4.35), with the HTTP binding served by B behind the same seam, since C-B5.21 lets the adapter hold either layer and leaves the core unchanged.

**The five operations over the two adapters.** One catalogue from the declarations renders both (C-B5.1, C-B5.20): the MCP wire serves one tool per action in the actor's listing plus the four fixed reads (declarations, listing, case, rig state), and the command line serves one subcommand per the same set. A result and a refusal are one typed body (`spec/functional/base.py::Reply`, `Refusal`, with `spec/logical/components.py::Replied`), carried as `structuredContent` with the same text in `content`, and as JSON on standard output; a typed refusal is an `isError` result and a nonzero exit that names the kind (a usage error stays 2, a code failure its own code), never a success (C-B5.20). C-B5.11's refusal that reports every failed check, in the order identify, role check, state check, is the body as the core returns it; the adapter adds and drops nothing.

**Credential.** The adapter reads the actor's credential once from outside (an environment value at start over stdio, the bearer header per request over HTTP, an environment value on the command line, never an argument) and attaches it to every call unchanged; the core keeps nothing between calls (C-B5.2, C-B5.21). This is a choice of this study and consistent with the carried one (`mcp-image.md`, the identity input).

**S6's question: how the plays beside each row are rendered (C-B5.22), answered.** A play is rendered whole and apart from the action's guidance. In the listing's result (and in the rows an act's reply carries, `spec/logical/components.py::Rows`), each row has `guidance` and a separate `plays` list in declared order, each play an object of `text` verbatim, `role`, `stage` and `worked` as `spec/logical/declarations.py::Play` holds them; the adapter reads none of it and cuts none of it (C-P6 (Version 0.1), whose base reads only that the text is nonempty). On the command line the human form prints each row, its guidance, then `plays:` with each text on its own indented lines; `--json` prints the same structure as the MCP body. The tool list's descriptions carry the action's guidance only: a play's address is a role and a stage, and a tool spans cases, so plays belong to the listing's rows and not to a tool.

**Physical choices from the contract's text, in this study's clauses.**

| Choice | Hit in `adapter.md` | Answer |
|---|---|---|
| The SDK line, and a wire layer of the adapter's own if the SDK is unused (point 17; C-B5.19, C-B5.21) | "The home is phase 3 (D-4), with the spike and the resolved trees" | Answered: own wire, no SDK. The resolved trees are measured above (28 and 29 packages); the spike of the carried study is not run (no code in scope), and B is the stated fallback behind the same seam. |
| Whether a listing computes every row's estimate at once or on request (point 14; C-B5.4, C-B5.11) | "if an uncomputed row reads not evaluated" | Answered: at once, as `spec/logical/listing.py::evaluate` does, one oracle call set per row whose action is a write with a rule and no parameters; a row the bound below stops reads not evaluated, naming that reason, never allowed (C-B5.4). No on-request path exists in the operations. |
| A bound on the calls in a listing (passed from S6 and S10) | "The cost of the oracle is phase 3's to bound" | Left, to S4 and phase 4, and said which: not the adapter's. The adapter reaches the core through the five operations only and cannot count calls inside `evaluate`, so the bound is a value declared with the binding beside S10's deadline and held in listing evaluation; this study requires only that rows past it read not evaluated. |
| A bound on a listing's size (rows by plays by text, S6) | none | Left, with the reason: the adapter will not cut a play's text (C-P6), the listing takes no narrowing by case in C-B5.3, and its size has not been measured. A measure on the first example with a playbook is phase 4's. |
| C-B5.10's gating of the estimate on the role check | point 14, C-B5.10 | Not this study's (S4's). |

**Findings.**

- **F1: C-B5.22 (Version 0.7) is incomplete.** It makes the tool list equal the listing but does not say what a tool is (an action across cases, or a row), nor that a `tools/list` call then costs a listing, with its oracle calls per row, once for every client refresh. This study reads a tool as an action, the case as an argument whose enum is the listing's cases, and sets `ttlMs` of the list to zero and `cacheScope` to private. If he rules a tool to be a row, the catalogue grows by case. The study does not edit the contract.
- **F2: a gap in the research record, not a contract fault.** It has no entry for the adapter, so the command-line libraries have no candidate trace. Recorded here and for the ACE.

**Log destination.** Open and S11's: the adapter logs nothing itself (C-B5.18 makes logging the base's), so no choice here depends on it, and this study is re-read after S11 (R-7).

## Losing options and what would reopen them

- **B (SDK 2.x, `argparse`):** reopen on the flips above: a weight on C3 over 22.73, on C8 over 10.94 or on C6 over 25.0; evidence that a low-level handler reaches the credential per call; or phase 4 needing HTTP on a public port. Then B takes the HTTP binding behind the same seam and A keeps stdio.
- **D (SDK 2.x with Click):** reopen only if the command line grows beyond what `argparse` serves cleanly (C9 above 29.63).
- **C (SDK 1.x):** reopen only if 2.x proves unstable in its first releases; a line with no release in nearly four months is not a base to start from.
- **The SDK in the core and Typer:** not reopened; C-B5.19 forbids the first, and the second is D with a larger tree.
- **FastMCP:** not weighed, having no trace in `mcp-image.md`; if the ACE wants it weighed, it needs its own trace and a read of its tree, neither done here.
