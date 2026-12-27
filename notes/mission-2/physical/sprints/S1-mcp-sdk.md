# S1: Which MCP SDK line serves byoo, over which transports, in which package, with what envelope?

Read and checked 27 Dec 2026 (01:55 EST). Terms as `notes/mission-2/logical/glossary.md` has them.

## Question and why it is hard to undo

Which library speaks MCP for the operators' boundary, on which line, over which transports; whether serving lives in the core or in a surface package; what a tool result, a typed refusal and a job ticket look like on the wire; and how a class's declarations reach a bound fill. Hard to undo because the SDK's two lines break each other (RS5 f8), the wire shape is what every client and every example case sees, and the core's dependency count is capped (mission R-12: no more than rdflib and pyshacl, plus the MCP SDK only where the core needs it).

## Handed-on items closed

- `WP13-D4`: the MCP SDK line (candidate A below) and the envelope (Recommendation, section "The envelope").
- `7.3-row-8` (boundaries.md section 7, row 8): the transport of declarations to a fill, "the server's mechanism" (Recommendation, "Declarations to a fill").
- `P-4` (boundaries.md section 7), the transport half only: the ticket's form on the wire. Unguessability and actor binding are the job store's (a later sprint).
- `7.3-row-14` and `7.3-row-9`, the encoding half only: the Result and Entries pair travels in the envelope below. The field encoding of the data types is the data-standard sprint's.

## Research reused

- RS5 (`notes/mission-2/research/RS5-mcp-images.md`): f1 to f6 (revision, tools, transports, authorization), f7 and f8 (SDK lines), f9 (one-file seam), f10 (one process per instance). Not repeated.
- WP13's `notes/mission-2/architecture/trade-studies/mcp-image.md`: criteria M1 to M7, scores and the finding that the core does not need the SDK. Inherited.

**What changed at the logical level, and what it did to the criteria.**

- The catalogue is role-filtered and derived from declarations (LR-30, LR-33): M6 stays, and now includes the three kinds.
- Listing is a read (FA-1, LR-25, LR-27): one more tool, no new wire.
- An execute may hold a job that a later execute asks (FA-1 section on execute; LR-31b; P-4): a ticket must travel as an ordinary argument. MCP Tasks would be an alternative, and it is checked below.
- Serving over the operators' boundary is a surface (boundaries.md section 2; LR-7, LR-16): no function in the core needs the SDK, so core placement is not a candidate (gate below).
- The stale-evidence fix: RS5 f7 and WP13 scored `mcp` 2.x at 2.4.1 "released 3 days before". Re-checked: 2.x has had 12 releases since 2.0.0 (28 Jul), and 1.x none since 1.30.0 (7 Sep).

**Gate before scoring: serving is not in the core.** Mission R-12 allows the SDK into the core "where D-2 finds the core needs it". The core owes the surface a catalogue of operations, typed results and typed refusals (LR-30, LR-23, LR-26); the wire, the Origin and Host checks and the token audience are the surface's. No logical requirement needs the SDK's types in the core, and putting its tree there (13 or 14 requirements, see below) would add a runtime dependency for nothing. Placement in the core is therefore ruled out, not scored; it reopens only if a core function needs an SDK type.

## Candidates

All three sit in the surface package behind one seam file; the core exposes the operations interface.

| ID | Candidate | State checked 27 Dec 2026 |
|---|---|---|
| `sdk2_surface` | **Reuse as is: `mcp>=2.4.1,<3`**, the 2.x line, low-level server with two handlers (`tools/list`, `tools/call`), input check off, catalogue rendered per call | 2.4.1 uploaded 23 Dec 2026 (GitHub tag page says 21 Dec); MIT; Python 3.11+. 14 releases since 2.0.0b1 (30 Jun); 2.0.0 on 28 Jul, 2.4.0 on 18 Dec. Speaks 2026-07-28 and earlier. 13 required distributions (anyio, httpx2, jsonschema, mcp-types pinned to the same version, opentelemetry-api, pydantic, pyjwt, python-multipart, sse-starlette, starlette, typing-extensions, typing-inspection, uvicorn; pywin32 on Windows). Releases 2.2.0 and 2.4.0 added redirect-origin limits, issuer validation and stricter Host and Origin validation; 2.4.1 bounded JSON decoding. Tasks extension not implemented. |
| `sdk1_surface` | **Reuse as is: `mcp>=1.30,<2`**, the 1.x line, same shape (the first mission's seam) | 1.30.0 uploaded 7 Sep 2026; MIT; Python 3.10+. "Maintenance mode"; critical and security fixes only (v2.0.0 release notes). No 1.x release in the 111 days since. Negotiates revisions to 2025-11-25 only (RS5 thin-sources). 14 required distributions (adds httpx, httpx-sse, pydantic-settings; no httpx2, otel or mcp-types). |
| `build_surface` | **Build** the wire in the surface: JSON-RPC, stdio, a stateless Streamable HTTP endpoint with Origin, header-mirror and token checks | No SDK. Would use starlette and uvicorn at least (not studied further; gap). byoo would track a specification that moved twice in a year (RS5 f1). |

Sources:

- PyPI `mcp` metadata, releases and `requires_dist`: https://pypi.org/pypi/mcp/json , https://pypi.org/pypi/mcp/2.4.1/json , https://pypi.org/pypi/mcp/1.30.0/json (fetched 27 Dec 2026).
- SDK release notes (2.4.1, 2.4.0, 2.2.0, 2.0.0, 1.30.0; 1.x "maintenance mode"; Tasks "not part of this release", SEP-2663 a known gap): https://github.com/modelcontextprotocol/python-sdk/releases
- SDK README (v2 supports 2026-07-28; stdio, Streamable HTTP, SSE; Python 3.11+; MIT): https://raw.githubusercontent.com/modelcontextprotocol/python-sdk/main/README.md
- Specification, current revision 2026-07-28, stateless, no newer revision listed: https://modelcontextprotocol.io/specification/latest
- Tools page (tool list may vary by authorization, not per connection; deterministic order; two error channels; `structuredContent`, `outputSchema` MUST conform; handles; annotations untrusted): https://modelcontextprotocol.io/specification/2026-07-28/server/tools.md
- Tasks extension (optional, negotiated per request, `tasks/get`): https://modelcontextprotocol.io/extensions/tasks/overview.md

## Criteria

| ID | Criterion | Source | Weight |
|---|---|---|---|
| `current_revision` | Speaks the current MCP revision (2026-07-28, stateless): no session state; per-request authorization | mission G6, R-5; LR-7; RS5 f1, f3 | 20 |
| `maintenance_runway` | Maintained and released, with a user base beyond us | minimal-dependency rule (import only the stable); mission G8 | 15 |
| `hand_written_code` | Little wire code for byoo to write and own in the surface (counts toward R-12's 14,998 beside the core, RS5 f9) | R-12; "import before write" | 20 |
| `dependency_weight` | Distributions the surface adds (not the core) | minimal-dependency rule; mission R-12 "reported beside" | 10 |
| `seam_cost` | A later change of SDK or revision touches one file | mission G1, R-17 | 10 |
| `catalogue_fit` | Renders a role-filtered, typed catalogue of three kinds per call; refusals as results; tickets as ordinary arguments | LR-23, LR-26, LR-30, LR-33; RS5 f2, f3, f9 | 10 |
| `protocol_security` | Origin, Host, token-audience and body-size checks are done by tested code | RS5 f5, f6; LR-8 (credential never kept) | 15 |

Weights sum to 100 (checked below).

## Scores

| | `sdk2_surface` | `sdk1_surface` | `build_surface` |
|---|---|---|---|
| `current_revision` | 5: speaks 2026-07-28 and earlier (README, 2.0.0 notes) | 2: stops at 2025-11-25 and keeps sessions (RS5) | 4: whatever revision we write, by hand |
| `maintenance_runway` | 4: 14 releases since June; last 23 Dec; v2 is the README's headline line; one SDK Tasks gap | 2: maintenance mode, security only, no release since 7 Sep | 1: byoo would maintain a protocol |
| `hand_written_code` | 4: the seam shrinks from the first mission's 781 lines, since 2.4.0 validates Host and Origin itself; estimate in PD-1 | 3: the seam keeps the first mission's host, origin, `/healthz` and one-call middleware (RS5 f9) | 1: JSON-RPC, three header rules, discovery, stdio framing, bearer checks |
| `dependency_weight` | 3: 13 distributions (otel, httpx2 and an exact `mcp-types` pin are new) | 3: 14 distributions (httpx, httpx-sse, pydantic-settings) | 4: fewer, at least starlette and uvicorn |
| `seam_cost` | 5: one file; renamed types already paid | 3: one file, but a forced 1.x to 2.x migration lies ahead | 3: our code is the seam, and also the protocol |
| `catalogue_fit` | 4: low-level handlers return full result types, so `isError` is ours to set, which is what we want; migration guide read to half only (RS5) | 4: proven path of the first mission | 5: full control |
| `protocol_security` | 4: tested origin, issuer and body-bound checks; young | 3: tested but frozen at 1.30; no 2.4 hardening | 1: all by hand |

## Robustness

Recomputed by a short script over the yaml block below (totals as weighted means: `sdk2_surface` 4.20, `sdk1_surface` 2.75, `build_surface` 2.50; single-weight sweep at 0.01 steps with the rest rescaled in proportion; every single-cell shift of one point; 20,000 seeded draws for each random test).

- **Weights.** `sdk2_surface` leads at every value of every weight from 0 to 100 except two: above 66.67 on `dependency_weight` or on `catalogue_fit`, `build_surface` leads. Neither is near its base weight (10).
- **One score changes.** All 36 single-cell shifts (any score of any candidate, plus or minus one): 0 flip the winner.
- **Random scores** (each cell plus or minus one or zero, 20,000 draws): `sdk2_surface` 100.0%, the others 0.0%. **Random weights** (exponential, 20,000 draws): `sdk2_surface` 98.9%, `build_surface` 1.1%, `sdk1_surface` 0.0%.
- **What would flip it.** Only a coordinated shift: `sdk2_surface` one point lower and `sdk1_surface` one point higher on all of `current_revision`, `maintenance_runway`, `hand_written_code`, `dependency_weight` and `seam_cost` gives 3.45 against 3.50 for 1.x. In words: a spike that finds the 2.x seam rewrite costly, 2.x unstable, and the 1.x line more current than README says.
- The decision is not close and not easy to reverse by accident; it is reversible by one file (the seam), so no deeper study is warranted.

## Recommendation

**`mcp>=2.4.1,<3` in the surface package, behind one seam file, never in the core.** The call, with its detail:

**Transports.** stdio (the default for local use and for tests; the actor comes from the environment, RS5 f6) and Streamable HTTP in stateless form (the 2026-07-28 revision's own; verified token subject; Origin, Host and body-size checks by the SDK). Not served: SSE, WebSocket, any session reliance. The command line is a second adapter over the same operations interface, in process, and imports no `mcp`.

**The catalogue.** One tool per action the actor's roles are granted, listed in sorted name order, computed from the class's declarations at each call. It varies by authorization (the role set the credential yields) and never by connection or stage, as the tools page requires; stage affordance is shown by the listing read (a tool), not by the tool list. No `listChanged`, so no subscription stream. Reads and executes appear beside writes. The kind is stated in the description and, for a read, in the `readOnlyHint` annotation (advisory only: annotations are untrusted).

**The envelope** (the tool result for every call): `structuredContent` is one JSON object, mirrored as one text block:

```
{ "outcome": "permitted" | "refused" | "cannot_determined",
  "result":    <the Result, a decision or a typed refusal: checks, kinds, declared names>,
  "entries":   <the step's own Entries, with each append's outcome>,
  "listing":   <Rows, for a read, else absent>,
  "processed": <ProcessedResult, for an execute, else absent>,
  "ticket":    <an opaque string, for a deferred execute, else absent> }
```

- `outcome: permitted` gives `isError: false`. `refused` (the typed refusal of the step) and `cannot_determined` (a store declined an append, row 6) give `isError: true`, with the same body shape. A refusal is a tool-execution error, so a model may read and correct; a defect (an unknown tool, a malformed request, a byoo fault) is a JSON-RPC protocol error. A conformance finding is never a bug.
- No `outputSchema` is declared per tool; the one envelope schema is published with the catalogue instead, because a declared `outputSchema` must be satisfied by every result and the refusal body differs from the success body. (If a later study wants per-tool schemas, it reopens this.)
- The credential is in no field of the envelope (LR-8, K-3). `listing` and `processed` are present only on a permit and filtered to the proposal (LR-23); an unauthorised actor's tool is absent from the list and a direct call is refused as not permitted to the role.
- The field encoding of each embedded value is the data-standard sprint's; this record fixes the envelope's shape only.

**Job tickets.** A deferred execute returns `ticket`; a later execute names the processor and passes the ticket as an ordinary argument, as the tools page's stateful-tool guidance describes ("a handle is a name, not a capability": authorisation is checked on every call). An unknown, wrong-case or expired ticket is a typed refusal, "unknown job", indistinguishable from a missing one (WP14d decisions, 23:07). The MCP Tasks extension is **not** used: it is optional and negotiated per client, the SDK does not implement it (2.0.0 notes; SEP-2663 listed as a gap), and byoo stores no job result by design (18:35), so a server-held task would add a store. Reopened if the SDK implements Tasks and byoo wants client-driven polling.

**Declarations to a fill** (7.3 row 8). The server's mechanism is in-process: at binding the custodian hands the fill a frozen, versioned, read-only view of the declarations the fill reads (K-phi, beta-i, Log for observe), as an immutable mapping carrying the class's version fingerprint. No wire, no file. A fill that runs out of process receives the same view serialised as JSON in the call that binds or invokes it, never as a request channel for the declarations to change. Nothing in it needs the SDK, so it is core code (small; estimate in PD-1).

**Image and process.** One process per instance, one image per class, inherited from WP13 (P1); not re-studied here.

## Flags (not settled here)

- RS5 read the v2 migration guide only to half (100,000 of 194,000 characters); a spike (`tests/physical/spikes/`, group `s1_mcp`) that builds the two handlers on 2.4.1 is recommended before the seam is written, and is the evidence that would move `catalogue_fit` or `seam_cost`. No spike was run here.
- The SDK's behaviour when a low-level handler raises under 2.x (RS5 f8: no longer converted to `isError`) is handled by the envelope rule above (the seam returns refusals as results), but that is unread in code.
- GitHub release pages date 2.4.1 at 21 Dec and PyPI at 23 Dec; the record uses PyPI's upload time.
- The authority interface (how a bearer token becomes a subject and roles) is another sprint's; this one assumes a verifier callable.

```yaml
sprint: S1
weights: {current_revision: 20, maintenance_runway: 15, hand_written_code: 20, dependency_weight: 10, seam_cost: 10, catalogue_fit: 10, protocol_security: 15}
candidates:
  sdk2_surface: {current_revision: 5, maintenance_runway: 4, hand_written_code: 4, dependency_weight: 3, seam_cost: 5, catalogue_fit: 4, protocol_security: 4}
  sdk1_surface: {current_revision: 2, maintenance_runway: 2, hand_written_code: 3, dependency_weight: 3, seam_cost: 3, catalogue_fit: 4, protocol_security: 3}
  build_surface: {current_revision: 4, maintenance_runway: 1, hand_written_code: 1, dependency_weight: 4, seam_cost: 3, catalogue_fit: 5, protocol_security: 1}
winner: sdk2_surface
```
