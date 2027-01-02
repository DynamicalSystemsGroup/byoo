# S1: Which MCP SDK line serves byoo, over which transports, in which package, with what envelope?

Read and checked 27 Dec 2026 (01:55 EST). Terms as `notes/mission-2/logical/glossary.md` has them.

## Question and why it is hard to undo

Which library speaks MCP for the operators' boundary, on which line, over which transports; whether serving lives in the core or in a surface package; what a tool result, a typed refusal and a job ticket look like on the wire; and how a class's declarations reach a bound fill. Hard to undo because the SDK's two lines break each other (RS5 f8), the wire shape is what every client and every example case sees, and the core's dependency count is capped (mission R-12: no more than rdflib and pyshacl, plus the MCP SDK only where the core needs it).

## Handed-on items closed

- `WP13-D4`: the MCP SDK line (candidate A below) and the envelope (Recommendation, section "The envelope").
- `7.3-row-8` (boundaries.md section 7, row 8): the transport of declarations to a fill, "the server's mechanism" (Recommendation, "Declarations to a fill"). The encoding of what crosses is closed by S2 (`S2-data-standard.md`, row 8 paragraph); the fingerprint is S3's. What S1 settles is only the server's mechanism, as a *(default)* that follows S2.
- `P-4` (boundaries.md section 7), the transport half only: the ticket's form on the wire. Unguessability and actor binding are the job store's (S5).
- `7.3-row-14` and `7.3-row-9`, partly closed: the Result and Entries pair travels in the envelope below (row 14), and the envelope's shape is fixed. The field encoding of the data types is S2's and S3's.

## Research reused

- RS5 (`notes/mission-2/research/RS5-mcp-images.md`): f1 to f6 (revision, tools, transports, authorization), f7 and f8 (SDK lines), f9 (one-file seam), f10 (one process per instance). Not repeated.
- WP13's `notes/mission-2/architecture/trade-studies/mcp-image.md`: criteria M1 to M7 (adapted below, not inherited unchanged), scores and the finding that the core does not need the SDK, which is inherited.

**What changed at the logical level, and what it did to the criteria.**

- The catalogue is role-filtered and derived from declarations (LR-30, LR-33): M6 stays, and now includes the three kinds.
- Listing is a read (FA-1, LR-25, LR-27): one more tool, no new wire.
- An execute may hold a job that a later execute asks (FA-1 section on execute; LR-31b; P-4): a ticket must travel as an ordinary argument. MCP Tasks would be an alternative, and it is checked below.
- Serving over the operators' boundary is a surface (boundaries.md section 2; LR-7): no function in the core needs the SDK, so core placement is not a candidate (gate below).
- Stale evidence, re-checked: WP13 scored `mcp` 2.x at 2.4.1 "released 3 days before". PyPI now shows 8 stable 2.x releases (2.0.0 on 28 Jul to 2.4.1 on 23 Dec; 7 since 2.0.0), with a 77-day gap between 2.3.0 (2 Oct) and 2.4.0 (18 Dec), and no 1.x release since 1.30.0 (7 Sep).

**Gate before scoring: serving is not in the core.** Mission R-12 allows the SDK into the core "where D-2 finds the core needs it". The core owes the surface a catalogue of operations, typed results and typed refusals (LR-30, LR-23, LR-26); the wire, the Origin and Host checks and the token audience are the surface's. No logical requirement needs the SDK's types in the core, and putting its tree there (13 required distributions, below) would add a runtime dependency for nothing. Placement in the core is therefore ruled out, not scored; it reopens only if a core function needs an SDK type.

## Candidates

All three sit in the surface package behind one seam file; the core exposes the operations interface.

| ID | Candidate | State checked 27 Dec 2026 |
|---|---|---|
| `sdk2_surface` | **Reuse as is: `mcp>=2.4.1,<3`**, the 2.x line, low-level server with two handlers (`tools/list`, `tools/call`), input check off, catalogue rendered per call | 2.4.1 uploaded 23 Dec 2026 (GitHub tag page says 21 Dec); MIT; Python 3.11+. 8 stable 2.x releases (2.0.0 on 28 Jul; 2.0.1, 2.1.0, 2.1.1, 2.2.0, 2.3.0, 2.4.0, 2.4.1), after betas from 30 Jun; a 77-day gap from 2 Oct to 18 Dec. Speaks 2026-07-28 and earlier. 13 direct required distributions (anyio, httpx2, jsonschema, mcp-types pinned to the same version, opentelemetry-api, pydantic, pyjwt, python-multipart, sse-starlette, starlette, typing-extensions, typing-inspection, uvicorn; pywin32 on Windows). 2.4.0's notes: duplicate `Host` (421) or `Origin` (403) headers rejected, wildcard `:*` entries need a numeric port; 2.4.1: bounded JSON decoding of Streamable HTTP bodies. Tasks extension not implemented. |
| `sdk1_surface` | **Reuse as is: `mcp>=1.30,<2`**, the 1.x line, same shape (the first mission's seam) | 1.30.0 uploaded 7 Sep 2026; MIT; Python 3.10+. "Maintenance mode"; critical and security fixes only (v2.0.0 release notes). No 1.x release in the 111 days since. Negotiates revisions to 2025-11-25 only (RS5 thin-sources). 13 direct required distributions (anyio, httpx, httpx-sse, jsonschema, pydantic-settings, pydantic, pyjwt, python-multipart, sse-starlette, starlette, typing-extensions, typing-inspection, uvicorn; pywin32 on Windows): the same count, swapping httpx, httpx-sse and pydantic-settings for httpx2, opentelemetry-api and mcp-types. It already ships `mcp.server.transport_security` (Host 421, Origin 403, body limit), which the first mission's seam uses. Duplicate-header rejection: no match for "duplicate" in that file at v1.30.0 or v1.29.1 (a keyword search, not a read of the logic), so unconfirmed for 1.x. Transitive trees (for example `pyjwt[crypto]` pulls `cryptography`) were not measured; counts are direct requirements only. |
| `build_surface` | **Build** the wire in the surface: JSON-RPC, stdio, a stateless Streamable HTTP endpoint with Origin, header-mirror and token checks | No SDK. Would use starlette and uvicorn at least (the rest of its tree was not studied: a gap, so `dependency_weight` is scored neutral). byoo would track a specification that moved twice in a year (RS5 f1). |

Sources:

- PyPI `mcp` metadata, releases and `requires_dist`: https://pypi.org/pypi/mcp/json , https://pypi.org/pypi/mcp/2.4.1/json , https://pypi.org/pypi/mcp/1.30.0/json (fetched 27 Dec 2026).
- SDK release notes (2.4.1, 2.4.0, 2.2.0, 2.0.0, 1.30.0; 1.x "maintenance mode"; Tasks "not part of this release", SEP-2663 a known gap): https://github.com/modelcontextprotocol/python-sdk/releases
- SDK README (v2 supports 2026-07-28; stdio, Streamable HTTP, SSE; Python 3.11+; MIT): https://raw.githubusercontent.com/modelcontextprotocol/python-sdk/main/README.md
- Specification, current revision 2026-07-28, stateless, no newer dated revision listed: https://modelcontextprotocol.io/specification/latest
- Tools page (tool list may vary by authorization, not per connection; deterministic order; two error channels; `structuredContent`, `outputSchema` MUST conform; handles; annotations untrusted): https://modelcontextprotocol.io/specification/2026-07-28/server/tools.md
- Tasks extension (optional, negotiated per request, `tasks/get`): https://modelcontextprotocol.io/extensions/tasks/overview.md

## Criteria

| ID | Criterion | Source | Weight |
|---|---|---|---|
| `current_revision` | Speaks the current MCP revision (2026-07-28, stateless): no session state; per-request authorization | RS5 f1 (the revision), f3; mission G6, R-5; LR-7 | 20 |
| `maintenance_runway` | Maintained and released, with a user base beyond us | minimal-dependency rule (import only the stable); mission G8 | 15 |
| `hand_written_code` | Little wire code for byoo to write and own in the surface (R-12 counts the core only, MISSION-2.md line 176, so this is reported beside it; the surface stays thin all the same) | "import before write"; mission G8 | 20 |
| `dependency_weight` | Distributions the surface adds (not the core) | minimal-dependency rule; mission R-12 "reported beside" | 10 |
| `seam_cost` | A later change of SDK or revision touches one file | mission G1, R-17 | 10 |
| `catalogue_fit` | Renders a role-filtered, typed catalogue of three kinds per call; refusals as results; tickets as ordinary arguments | LR-23, LR-26, LR-30, LR-33; RS5 f2, f3, f9 | 10 |
| `protocol_security` | Host, Origin, header and body-size checks are done by tested SDK code (token audience is the authority sprint's) | RS5 f5, f6; LR-8 (credential never kept) | 15 |

Weights sum to 100 (checked below).

## Scores

| | `sdk2_surface` | `sdk1_surface` | `build_surface` |
|---|---|---|---|
| `current_revision` | 5: speaks 2026-07-28 and earlier (README, 2.0.0 notes) | 2: stops at 2025-11-25 and keeps sessions (RS5) | 4: whatever revision we write, by hand |
| `maintenance_runway` | 4: 7 stable releases since 2.0.0 in five months, though a 77-day gap in Oct to Dec; last 23 Dec; v2 is the README's headline line | 2: maintenance mode, security only, no release since 7 Sep | 1: byoo would maintain a protocol |
| `hand_written_code` | 3: the first mission's seam (781 lines, `packages/byoo-surface/src/byoo_surface/mcp/sdk.py`) already delegates Host and Origin to the SDK's `transport_security`; its lines are mostly the two handlers, the bearer hook, `/healthz`, test clients (`Client`, `Remote`), `bindable` and `free_port`, and readiness. 2.x changes the handler signatures, not this size; a 2.x seam is about the same, unmeasured | 3: same seam as measured | 1: JSON-RPC, header-mirror rules, discovery, stdio framing, bearer checks |
| `dependency_weight` | 3: 13 distributions (otel, httpx2 and an exact `mcp-types` pin are new) | 3: 13 distributions (httpx, httpx-sse, pydantic-settings) | 3: neutral; starlette and uvicorn at least, the rest unstudied |
| `seam_cost` | 4: one file; the 2.4.1 source has `on_list_tools`, `on_call_tool` and `cache_hints` on the low-level server (`src/mcp/server/lowlevel/server.py`), but no 2.x seam exists and no spike ran | 3: one file, but a forced 1.x to 2.x migration lies ahead | 3: our code is the seam, and also the protocol |
| `catalogue_fit` | 4: low-level handlers return full result types, so `isError` is ours to set, which is what we want; migration guide read to half only (RS5) | 4: proven path of the first mission | 5: full control |
| `protocol_security` | 4: tested Host and Origin checks, rejecting duplicate headers (2.4.0 notes) and bounded JSON bodies (2.4.1 notes); young | 3: tested Host, Origin and body-limit checks (1.30 ships `transport_security`), frozen at 1.30; the 2.4 changes are not confirmed there | 1: all by hand |

## Robustness

Recomputed by a short script over the yaml block below. Totals are weighted means: `sdk2_surface` 3.90, `sdk1_surface` 2.75, `build_surface` 2.40. Tests: a single-weight sweep at 0.01 steps (the rest rescaled in proportion), every one-point single-cell shift (37), and 20,000 seeded draws for each random test.

- **Weights.** `sdk2_surface` is the sole leader at every value of `current_revision`, `maintenance_runway`, `seam_cost` and `protocol_security` from 0 to 100. On `hand_written_code` it ties with 1.x only at 100; on `dependency_weight` all tie only at 100; from 64.0 on `catalogue_fit`, `build_surface` ties it and leads above. None is near a base weight.
- **One score changes.** All 37 single-cell shifts: 0 flip the winner.
- **Random scores** (each cell plus or minus one or zero): `sdk2_surface` 99.4%, `sdk1_surface` 0.5% (shared ties). **Random weights** (exponential): `sdk2_surface` 99.5%, `build_surface` 0.5%.
- **What would flip it.** A coordinated shift: `sdk2_surface` one point lower and `sdk1_surface` one point higher on all four of `current_revision`, `maintenance_runway`, `hand_written_code` and `dependency_weight` gives 3.25 against 3.40 for 1.x.

**A reversal of WP13's near-tie, and why.** WP13 called 1.x against 2.x too close to call (2.x ahead by 0.15, 4.25 against 4.10). This sprint puts 2.x well ahead (3.90 against 2.75), so the result moved, and what moved it, by criterion:

- `current_revision` (WP13's M2: 3 to 2 for 1.x): this sprint weights it 20 against 15 and reads RS5 f1 and the 1.x revision list (stops at 2025-11-25) as a gap against the stateless revision, not a fallback.
- `maintenance_runway` (M3: 3 to 2 for 1.x): new evidence, no 1.x release in the 111 days since 1.30.0 and the "maintenance mode" statement in the 2.0.0 notes; 2.x has 7 releases since 2.0.0.
- `protocol_security` (M7: 5 to 3 for 1.x, 3 to 4 for 2.x): WP13 took 1.x as the proven path; the 2.4.0 and 2.4.1 notes (duplicate Host and Origin headers, numeric-port wildcards, bounded JSON) are new since WP13's evidence and are not confirmed for 1.x.
- `seam_cost` (M5: 5 to 4 for 2.x, 5 to 3 for 1.x): 1.x now carries a forced migration ahead.
- WP13's M1 (core free of a library) is a gate here, and `hand_written_code` is new; both are level between 1.x and 2.x.

These are judgement changes on newer evidence, not new measurement; a seam spike is the evidence that would confirm them.

## Recommendation

**`mcp>=2.4.1,<3` in the surface package, behind one seam file, never in the core.** Python 3.12 or later stays byoo's floor (2.x needs 3.11 or later). The call, with its detail:

**Transports.** stdio (the default for local use and for tests; the actor comes from the environment, RS5 f6) and Streamable HTTP in stateless form (the 2026-07-28 revision's own; verified token subject; Origin, Host and body-size checks by the SDK). Not served: SSE, WebSocket, any session reliance. The command line is a second adapter over the same operations interface, in process, and imports no `mcp`.

**The catalogue.** One tool per action the actor's roles are granted, listed in sorted name order, computed from the class's declarations at each call. It varies by authorization (the role set the credential yields) and never by connection or stage, as the tools page requires; stage affordance is shown by the listing read (a tool), not by the tool list. No `listChanged`, so no subscription stream. Reads and executes appear beside writes. The kind is stated in the description and, for a read, in the `readOnlyHint` annotation (advisory only: annotations are untrusted). Tool names follow the specification's character rule ([A-Za-z0-9_.-], up to 128 characters), enforced at class load, and the name `listing` is reserved for the listing read. The 2026-07-28 revision requires `tools/list` results to carry `ttlMs` and `cacheScope`; a role-filtered catalogue is served with `cacheScope: "private"` and `ttlMs` 0 or short, never `public`.

**The envelope** (the tool result for every call): `structuredContent` is one JSON object, mirrored as one text block:

```
{ "outcome": "permitted" | "refused" | "cannot_be_determined",
  "result":    <the Result, a decision or a typed refusal: checks, kinds, declared names>,
  "entries":   <the resolution's own Entries, each one PD-4's stored line, with each append's outcome>,
  "listing":   <Rows, for a read, else absent>,
  "processed": <ProcessedResult, for an execute, else absent>,
  "ticket":    <an opaque string, for a deferred execute, else absent> }
```

- Outcomes, by what happened:
  - `permitted`, `isError: false`: the action landed. This holds when a store declined an append: the cannot-be-determined is in `entries`, naming the store (boundaries.md section 7, row 6).
  - `refused`, `isError: true`: the resolution's typed refusal, and also a permit that landed `stale` (the landing refused it, the result naming the stale kind), and a failure of a class's own callable (a guard, interpret or oracle that raised or returned malformed output), which the seam catches and returns as `refused` with the kind `code failure`. Only byoo's own faults are protocol errors.
  - top-level `cannot_be_determined` (`isError: true`): an authority that cannot be reached; a state check that cannot be determined; a landing whose answer is cannot-be-determined (an unreachable system, PD-6); PD-5's held-state divergence answer (the log ahead of the held index at open); a held-state or log read that fails on a locked database. The spec's words are "cannot be determined"; the underscore token is new on the wire, and the glossary has no entry for it. It is distinct from the declined append above.
- **Entries on the wire.** Every Entry in `entries` is PD-4's stored line: a CloudEvents-shaped object whose `byooschema` field is `byoo.entry/1` (PD-3's domain tag). A message carries entries as lines, so `byooschema` rides on each line and not on the envelope; the envelope has no schema field of its own.
- **Resolution lock.** The kind of lock that serialises a resolution (asyncio or thread) is PD-5's carry. PD-1 does not decide it; by default it is an asyncio lock when the surface is async. A refusal is a tool-execution error, so a model may read and correct; a defect (an unknown tool, a malformed request, a byoo fault) is a JSON-RPC protocol error. A conformance finding is never a bug.
- Tool inputs are validated by byoo, not the SDK (its input check is off), and an invalid input is a typed refusal. Rate limiting is not in the core: it sits in the surface (a one-call-at-a-time gate as in the first mission, and the proxy in front of an HTTP deployment).
- No `outputSchema` is declared per tool; the one envelope schema is published with the catalogue instead, because a declared `outputSchema` must be satisfied by every result and the refusal body differs from the success body. (If a later study wants per-tool schemas, it reopens this.)
- The credential is in no field of the envelope (LR-8, K-3). `listing` and `processed` are present only on a permit and filtered to the proposal (LR-23); an unauthorised actor's tool is absent from the list and a direct call is refused as not permitted to the role.
- The field encoding of each embedded value is the data-standard sprint's; this record fixes the envelope's shape only.

**Job tickets.** A deferred execute returns `ticket`; a later execute names the processor and passes the ticket as an ordinary argument, as the tools page's stateful-tool guidance describes ("a handle is a name, not a capability": authorisation is checked on every call). An unknown, wrong-case or expired ticket is a typed refusal, "unknown job", indistinguishable from a missing one (WP14d decisions, 23:07). The MCP Tasks extension is **not** used: it is optional and negotiated per client, the SDK does not implement it (2.0.0 notes; SEP-2663 listed as a gap), and byoo stores no job result by design (18:35), so a server-held task would add a store. Reopened if the SDK implements Tasks and byoo wants client-driven polling.

**Declarations to a fill** (7.3 row 8), a *(default)* that follows S2 (encoding) and S3 (fingerprint). A fill in the server's process receives the frozen `ClassDecl` itself, read-only (S2). A fill in another process receives the data part of the declarations with its fingerprint (S3's `byoo.decls/1`) and loads the callables by name (S2). Neither is a request channel for changing declarations. Nothing in it needs the SDK and S1 adds no core code for it.

**Credential failures and identify.** Over HTTP, a credential failure is the transport's answer, produced by the surface's own Starlette app and not by a tool: 401, and 503 for an unreachable authority, from a bearer-backend subclass that catches the typed unreachable failure, as the first mission's `http_app` does. The typed outcome is in the response body and the diagnostic log, not the trail (the trail records resolutions). A request with no token is a bare 401 outside the trail, a gap against C-B5.2 and C-P4.1 carried to D-8 as a proposed revision. The verifier must populate `AccessToken.resource`. Over stdio and the command line, identify runs in the core and the envelope carries the typed outcome; if identify fails over stdio, `tools/list` returns an empty list (no roles) and any call returns the typed outcome. The verified subject reaches the core as PD-7 states it (`<iss>#<sub>`).

**Where the seam lives.** In the surface package, which a user installs as the `byoo-surface` distribution (the install name; the package's own name is D-5's component map).

**Image and process.** One process per instance, one image per class, inherited from WP13 (P1); not re-studied here.

## Flags (not settled here)

- A seam spike on 2.4.1 should also check: that the low-level `Server` needs no third handler (discovery, `subscriptions/listen`) for stateless HTTP, and that `ttlMs` and `cacheScope` can be set on the `tools/list` result.
- Workspace conflict: `packages/byoo-surface/pyproject.toml` pins `mcp>=1.30,<2`, and `packages/scat-tools/pyproject.toml` has an `mcp` extra `mcp>=1.2,<2` and a dev group line 35 `mcp>=1.2,<2`; a single lock cannot hold both with the new pin. PD-1 names the bump.
- RS5 read the v2 migration guide only to half (100,000 of 194,000 characters); a spike (`tests/physical/spikes/`, group `s1_mcp`) that builds the two handlers on 2.4.1 is recommended before the seam is written, and is the evidence that would move `catalogue_fit` or `seam_cost`. No spike was run here.
- The SDK's behaviour when a low-level handler raises under 2.x (RS5 f8: no longer converted to `isError`) is handled by the envelope rule above (the seam returns refusals as results), but it is unread in code. The surface line count is an estimate, not measured.
- GitHub release pages date 2.4.1 at 21 Dec and PyPI at 23 Dec; the record uses PyPI's upload time.
- The authority interface (how a bearer token becomes a subject and roles) is another sprint's; this one assumes a verifier callable.

```yaml
sprint: S1
weights: {current_revision: 20, maintenance_runway: 15, hand_written_code: 20, dependency_weight: 10, seam_cost: 10, catalogue_fit: 10, protocol_security: 15}
candidates:
  sdk2_surface: {current_revision: 5, maintenance_runway: 4, hand_written_code: 3, dependency_weight: 3, seam_cost: 4, catalogue_fit: 4, protocol_security: 4}
  sdk1_surface: {current_revision: 2, maintenance_runway: 2, hand_written_code: 3, dependency_weight: 3, seam_cost: 3, catalogue_fit: 4, protocol_security: 3}
  build_surface: {current_revision: 4, maintenance_runway: 1, hand_written_code: 1, dependency_weight: 3, seam_cost: 3, catalogue_fit: 5, protocol_security: 1}
winner: sdk2_surface
```
