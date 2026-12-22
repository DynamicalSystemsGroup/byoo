# TS-F4: the MCP server framework

Question: TS-F4
Script: tsf4_scoring.py
Decision: pending

Status: a study for the ACE. It recommends and records no decision. Prepared 2026-12-21 (WP6f unit U2). Weights and scores are the analyst's proposals. The ACE decides TS-F4 at the decision gate after the studies (`WP6f-decisions.md`, 21:30, "The decision gate after the studies") and records it there.

## Question and scope

On what should WP6f's MCP adapter (D-4, unit U8) be built? The adapter is one of two thin front-ends over the operations layer (IF-4). Its tools are derived from the pairing's declarations, never written per pairing (R-5). It serves a hosted instance over streamable HTTP and, as an option, a local one (G3, F-14, R-18). It binds each call's identity and role at the surface (F-13, R-11, MX-2). Amendment 3, default 1, and WP6f default 12 make the library already locked for SCAT (`mcp` 1.30.0) a candidate that is used only if this study recommends it and the ACE decides so.

Requirements the study scores against, at the functional and logical level only:

- **Derived, not written (R-5, R-6).** The tools offered equal those derived from the pairing's actions, readers and attachments, plus the generic surface operations, and nothing else. Renaming, adding or removing an action in a copy of a pairing changes the offered set with no change to the surface's code. Every tool lists its parameters and what it returns.
- **Hosted first, local optional (F-14, R-18; UC-4).** A remote transport for clients that share no store with the service, and a local transport giving the same results.
- **Identity on every call (F-13, R-11; protocol section 9).** A person's own acts on the person's identity while an agent acts in a machine role, in the same instance, and one identity in one role usable on every path (F-12). The identity provider and its binding are TS-F3's. This study scores only whether the framework gives TS-F3 the hooks it needs: a bearer token checked at the transport, and the accepted identity readable in the handler.
- **Refusals whole (R-9; UC-26).** The adapter passes every refusal unchanged. Any framework can do this, since a tool returns a document. It is not a criterion.
- **Reuse before build** (`notes/architecture-practice.md`; mission R-12).

Out of scope: the hosting platform (TS-F1), the store (TS-F2), the identity provider (TS-F3) and the command line's argument parser (WP6f default 7). The joint view of TS-F1 to TS-F3 is unit U1's.

## Desk research

**What SCAT does today** (the pattern amendment 3 names). `packages/scat-tools/src/scat_tools/mcp_server/` (scat-tools at `ae1ba7d` in byoo, last touched by `4e41443d` on `dev`) builds its server with the SDK's high-level class (`from mcp.server.fastmcp import FastMCP`, `server.py:12`). It registers about 24 tools with static `@mcp.tool` decorators, so it does not derive tools from declarations. It serves `run("stdio")` or `streamable_http_app()` under uvicorn (`__main__.py:68-74`). Its only authorisation is a shared key: an ASGI wrapper answers 401 to any request without `Authorization: Bearer <key>` or `X-API-Key`, and HTTP is refused off the loopback address without a key (`gate.py`). SCAT pins `mcp>=1.2,<2` in its `mcp` extra and its dev group (`packages/scat-tools/pyproject.toml:13,23`). The workspace has one lock (`pyproject.toml`: `members = ["packages/*"]`; `uv.lock` holds `mcp` 1.30.0 with starlette, uvicorn, sse-starlette, pyjwt and pydantic). WP5d's TS-5 already noted "`mcp` 2.x against SCAT's pin of 1.x" (row I3).

**The protocol.** The current revision is 2026-07-28. Its authorisation part makes a protected MCP server an OAuth 2.1 resource server: it must publish OAuth 2.0 Protected Resource Metadata (RFC 9728) and must check that a token was issued for it (RFC 8707). Authorisation applies to HTTP transports, and a stdio server takes its credentials from the environment. The authorisation server is a separate role, which is TS-F3's.

**What was found**, in five findings.

1. **The official Python SDK has two live lines.** 2.0.0 was released on 2026-07-28 and 2.4.0 on 2026-12-18. 1.x is in maintenance: the migration guide says v1.x gets "critical bug fixes and security patches". The last 1.x release is 1.30.0 (2026-09-07), the version in byoo's lock. In 2.x the `FastMCP` class is renamed `MCPServer` and `mcp.server.fastmcp` is gone (importing it raises `ModuleNotFoundError`). Transport settings move to `run()` and the app methods, and the low-level server takes its handlers as constructor arguments. v2 serves the 2026-07-28 revision and the 2025 era on one endpoint. A 2026 request carries no session, so any replica can answer it. 2025-era clients still need sticky routing.
2. **The SDK gives the resource-server half of authorisation.** It provides a token-verifier hook ("token in, `AccessToken | None` out"), resource-server settings, and `get_access_token()` inside a handler. The identity provider is separate. Two issues in the SDK's tracker (1435, 1445) report that the default verifier does not check the token's audience, so the verifier must do it. In 2.x an `AuthSettings` option sets whether the server refuses tokens not issued for its resource URL.
3. **Tools can be derived at run time** in both lines. The low-level server answers `tools/list` and `tools/call` from handlers, so a tool list built from declarations needs no generated functions. The high-level class adds tools after construction. A change to the tool list after start reaches only clients that handle `notifications/tools/list_changed`. For WP6f that does not bind, because an instance's pairing is fixed while it runs (OD2 (a): the operator installs pairings).
4. **FastMCP (PrefectHQ) is the higher-level framework**, in two live lines. 3.4.x needs `mcp>=1.24,<2`, which lies inside SCAT's pin (`mcp>=1.2,<2`), so the two resolve together. 4.x needs `mcp>=2.3,<3`. It adds identity-provider integrations the SDK leaves to the user: a JWT verifier against a provider's keys (issuer and audience), a remote provider that adds discovery metadata, an OAuth proxy for providers without dynamic registration, a full authorisation server, and combinations of these. It adds run-time tool control (`add_tool`, providers, enable and disable). Its `server` extra lists 22 dependencies, 21 of them beside the SDK itself. It released three major lines within 2026 (2.14.x to 2026-04, 3.4.x, and 4.0.0 on 2026-08-31).
5. **Servers in another language.** The official TypeScript SDK and the Rust SDK (`rmcp`) are active. A server in either needs the base's declarations, which are Python objects, carried across a wire boundary to the Python operations layer. It also adds a second runtime.

No measurement spike was run. The questions that turn the result are a pin and a lock (the SCAT pin against 2.x), and a run cannot settle those. Whether a derived tool list works is a property of the low-level API, which every Python option shares. U8's tests (R-5) will show it on the chosen library.

Stability records (access date 2026-12-21, from the pages listed under Sources). Thresholds as in WP2 (default 8): a release within 12 months, a commit within 6 months, an OSI licence that permits a public repository, and users beyond the authors.

| Alternative | Released | Maintained | Licensed | User base | Accessed |
|---|---|---|---|---|---|
| A SDK 1.x | 1.30.0 on 2026-09-07; 1.26.0 to 1.30.0 in 2026 (nine releases) | repository pushed 2026-12-21; the 1.x line gets critical and security fixes only | MIT | 25,214 stars, 4,292 forks (the repository); about 395 million downloads of `mcp` in the last month (pypistats, all versions) | 2026-12-21 |
| B SDK 2.x | 2.0.0 on 2026-07-28; 2.1.0, 2.1.1, 2.0.1, 2.2.0, 2.3.0; 2.4.0 on 2026-12-18 | as A; the line the docs call stable | MIT | as A | 2026-12-21 |
| C FastMCP 3.4 | 3.4.16 on 2026-12-15 (fastmcp and fastmcp-slim); 3.4.1 to 3.4.16 since 2026-06-05; 4.2.10 on 2026-12-15 on the other line | repository pushed 2026-12-22 (UTC) | Apache-2.0 | 29,078 stars; about 149 million downloads of `fastmcp` in the last month | 2026-12-21 |
| D build | nothing released: ours | ours | ours | none | n/a |
| E another language | TypeScript `@modelcontextprotocol/sdk` 1.32.3 (npm); Rust `rmcp` 3.16.0 on 2026-12-17 (crates.io) | both repositories pushed 2026-12-22 (UTC) | MIT (npm); Apache-2.0 (crates.io); GitHub reports NOASSERTION for both repositories' licence files | 13,960 and 4,267 stars; rmcp about 69 million crate downloads in all | 2026-12-21 |

Marks against the thresholds: A, B, C and E pass all four. **A is a maintenance line**: it passes on its last release (2026-09-07), and its revisit trigger watches for a lapse. D is a build and has no record.

## Alternatives

| ID | Alternative | Version | Kind |
|---|---|---|---|
| A | The official MCP Python SDK as locked: SCAT's `mcp` 1.30.0 with no lock change. The adapter builds its tool list from the declarations through the low-level server (or `add_tool`) and wraps the streamable HTTP app with the identity hook TS-F3 picks | mcp 1.30.0 | reuse as is |
| B | The official MCP Python SDK, current line: `mcp` 2.x (`MCPServer`, low-level server with constructor handlers) | mcp 2.4.0 | reuse as is |
| C | FastMCP over SDK 1.x: the higher-level framework, on the line compatible with SCAT's pin | fastmcp 3.4.16 | reuse as is |
| D | Build on the protocol directly: our own JSON-RPC handling over Starlette and uvicorn, our streamable HTTP and stdio framing, our RFC 9728 metadata and token checks | ours | build |
| E | A server in another language over the base: the TypeScript or Rust SDK, calling the Python operations layer over a wire boundary | @modelcontextprotocol/sdk 1.32.3 or rmcp 3.16.0 | reuse as is, plus a boundary we build |

The scope's four starting options are all here: A is "the official MCP Python SDK, already locked for SCAT", C is "a higher-level framework over it", D is "building on the protocol directly" and E is "a server in another language over the base". The research split the SDK into A and B, because the line chosen decides the fit with SCAT. **FastMCP 4.x** is not scored separately. It needs `mcp>=2.3` and so inherits B's conflict with SCAT's pin, and it carries C's dependency weight on top, so it would score below both on C5 and C6. It is the variant of C to revisit if B's trigger fires. No gate removes an alternative.

## Criteria and weights

The scope's six criteria are C1 to C6. Two are added. **C7 (reversibility)**: WP2's studies carry it, and a framework that the adapter leans on is costlier to leave than one it only calls. **C8 (cost to operate hosted)**: the brief to the analysts asked every study to say what each option would cost the chief engineer to operate, so it is scored, at a small weight, without choosing a provider. The weights are the analyst's proposals and are the ACE's to change.

| ID | Criterion | Weight | Cites | Reason |
|---|---|---|---|---|
| C1 | Tools derived at run time from declarations | 0.22 | R-5, R-6, G2, mission R-15 | the surface must hold no process content, and this is where an MCP adapter could leak it (risk 3) |
| C2 | Streamable HTTP and a local transport | 0.14 | G3, F-14, R-18, UC-4, amendment 3 "Revision" | hosted is first-class and local an option, and both forms must give equal results |
| C3 | Authorisation hooks for TS-F3 | 0.16 | F-13, R-11, MX-2, PH-13, protocol section 9 | identity bound at the surface on every call, for persons and agents, with a marked test identity |
| C4 | Maintenance, licence and release cadence | 0.14 | mission R-12, `architecture-practice.md` | stable, released, licensed, used |
| C5 | Fit with SCAT's `mcp_server/` as the pattern, and with the one workspace lock | 0.12 | amendment 3 ("SCAT's `mcp_server/` is the pattern"), R-1, WP6f default 12 | the pattern is named, and SCAT's suite is the regression oracle under one `uv.lock` |
| C6 | Dependency weight | 0.08 | scope criterion; mission R-9 | each package added is one more to lock, audit and patch |
| C7 | Reversibility | 0.07 | mission R-12 | added: how cheaply the choice is undone |
| C8 | Cost to operate hosted | 0.07 | the brief to the WP6f analysts (U0 to U2); the ACE's 21:30 gate record asks it of the joint view | added: the chief engineer runs and patches what is chosen |

## Scores and reasons

Scores run from 1 to 5, higher is better, and the reasons are the analyst's. No option was run, so C1 is scored on each library's documented API. U8's derivation test is where that is shown. B's C5 cell is the most uncertain, because it depends on what the ACE allows for SCAT's pin (see the robustness section).

<!-- scores:begin -->
| Criterion | Weight | A Official SDK 1.x as locked | B Official SDK 2.x | C FastMCP 3.4 over SDK 1.x | D Build on the protocol | E Server in another language |
|---|---|---|---|---|---|---|
| C1 Tools derived at run time from declarations | 0.220 | 4: the low-level server lists and calls tools from handlers, so a tool set built from declarations at run time fits; SCAT itself only shows static decorators, so derivation is unshown here | 4: as A: the low-level server takes its list and call handlers as constructor arguments, and the high-level server adds tools; derivation unshown here | 4: add_tool, tool providers and enable or disable at run time; a tool with an explicit input schema was not confirmed on the pages read | 5: full control: the tool list is built directly from the declarations | 3: the declarations are Python objects of the base, so the layer must first export them in a wire form the other language reads |
| C2 Streamable HTTP and a local transport | 0.140 | 4: stdio and streamable HTTP, both run by SCAT today; serves the 2025-era revisions, and 2026-07-28 clients fall back to it, with sessions needing sticky routing across replicas | 5: stdio, streamable HTTP and SSE; one endpoint serves the 2026-07-28 revision and the 2025 era, and 2026 requests carry no session, so any replica answers | 4: rides SDK 1.x's transports, as A | 2: streamable HTTP, sessions for 2025-era clients, the 2026-07-28 changes and stdio framing are ours to write and keep in step with the revisions | 4: the official TypeScript and Rust SDKs list stdio and streamable HTTP; not run in this study |
| C3 Authorisation hooks for TS-F3 | 0.160 | 4: a token verifier hook and resource-server settings, and the accepted token readable in a handler; the audience check is left to the verifier (issues 1435, 1445) | 4: token_verifier and auth on the server, with an audience setting (validate_token_resource); the resource-server half only, as A | 5: a JWT verifier against an identity provider's keys with issuer and audience, a remote provider with discovery metadata, an OAuth proxy, and several combined | 2: protected resource metadata (RFC 9728), bearer validation, the audience check and the 401 and 403 challenges are ours to write | 4: the TypeScript SDK has a token verifier interface; the identity must then cross a second boundary to the layer |
| C4 Maintenance, licence and release cadence | 0.140 | 3: MIT, 25,214 stars and about 395 million downloads a month for the package, but 1.x is the maintenance line: critical and security fixes only, last release 1.30.0 on 2026-09-07 | 5: the current stable line: 2.0.0 on 2026-07-28, 2.4.0 on 2026-12-18, MIT, the protocol's own SDK | 3: Apache-2.0, 29,078 stars, about 149 million downloads a month, 3.4.16 on 2026-12-15; but three majors in 2026 (2.14, 3.4, 4.2) and no stated support term for 3.x | 2: nothing released; ours to maintain against each protocol revision | 4: TypeScript SDK 1.32.3 on npm, MIT, 13,960 stars; Rust rmcp 3.16.0 on 2026-12-17, Apache-2.0; both active on 2026-12-22 |
| C5 Fit with SCAT's mcp_server and the one lock | 0.120 | 5: exactly SCAT's pattern and lock: mcp 1.30.0 in uv.lock, the FastMCP class, streamable_http_app, the key gate | 1: SCAT pins mcp<2 in its extra and dev group, and its server imports mcp.server.fastmcp, which 2.x removes; under one workspace lock taking 2.x breaks SCAT's regression oracle (R-1) unless SCAT migrates, outside WP6f | 3: FastMCP needs mcp>=1.24,<2, inside SCAT's pin of mcp>=1.2,<2, so both resolve together; close to the SDK's FastMCP class, but a different API from SCAT's server | 2: leaves SCAT's pattern; the surface and SCAT then speak MCP through two codes | 1: not Python: SCAT's pattern cannot be carried, and the service becomes two processes |
| C6 Dependency weight | 0.080 | 5: already in the lock: no new package | 4: replaces 1.30.0 in the lock and adds mcp-types, httpx2 and opentelemetry-api | 2: 21 server dependencies beside the SDK (cyclopts, openapi-pydantic, websockets, watchfiles and others) | 4: starlette, uvicorn and pyjwt are already in the lock | 1: a second runtime (Node or a Rust toolchain) and a wire boundary to the Python layer |
| C7 Reversibility | 0.070 | 4: a thin adapter over the layer (IF-4); the move to 2.x is a documented migration of renames and transport settings | 4: a thin adapter, as A | 3: the adapter comes to lean on the framework's providers and auth classes, so leaving costs more than leaving the SDK | 3: our protocol code is thrown away on leaving, but the adapter stays thin | 2: a second codebase and a wire format between it and the layer |
| C8 Cost to operate hosted | 0.070 | 3: one Python process beside the store; sticky routing if more than one replica; a migration to 2.x is owed later | 4: one Python process; 2026 requests run behind a plain round-robin balancer with no sticky routing | 3: as A, plus a fast-moving dependency to keep current | 2: security fixes to our own protocol and token handling fall on the operator | 2: two runtimes to patch and run in one service |
<!-- scores:end -->

## Result

<!-- result:begin -->
| Alternative | Weighted score | Rank |
|---|---|---|
| **A Official SDK 1.x as locked** | **3.99** | 1 |
| B Official SDK 2.x | 3.92 | 2 |
| C FastMCP 3.4 over SDK 1.x | 3.60 | 3 |
| D Build on the protocol | 2.89 | 5 |
| E Server in another language | 2.90 | 4 |
<!-- result:end -->

## Robustness

<!-- robustness:begin -->
Winner at the base weights: A Official SDK 1.x as locked.

One weight at a time (the weight of one criterion from 0.00 to 0.80 in steps of 0.001, the others rescaled in proportion); the winner from each weight on:

- C1 Tools derived at run time from declarations: 0.00 A; 0.63 D
- C2 Streamable HTTP and a local transport: 0.00 A; 0.20 B
- C3 Authorisation hooks for TS-F3: 0.00 A; 0.40 C
- C4 Maintenance, licence and release cadence: 0.00 A; 0.17 B
- C5 Fit with SCAT's mcp_server and the one lock: 0.00 B; 0.10 A
- C6 Dependency weight: 0.00 B; 0.01 A
- C7 Reversibility: 0.00 A
- C8 Cost to operate hosted: 0.00 A; 0.13 B

Random weights (Dirichlet(1), 50000 draws, seed 0): A 53.1%; B 45.5%; C 1.2%; D 0.1%; E 0.0%.
Random score error (plus or minus 1 per cell, base weights, 50000 draws, seed 1): A 51.6%; B 39.8%; C 8.6%; D 0.0%; E 0.1%.
Both perturbed (50000 draws, seed 2): A 50.3%; B 42.3%; C 6.5%; D 0.4%; E 0.4%.

Most uncertain cell (B Official SDK 2.x on C5 Fit with SCAT's mcp_server and the one lock), varied over 1 to 4:

| Score | A Official SDK 1.x as locked | B Official SDK 2.x | C FastMCP 3.4 over SDK 1.x | D Build on the protocol | E Server in another language | Winner |
|---|---|---|---|---|---|---|
| 1 | 3.99 | 3.92 | 3.60 | 2.89 | 2.90 | A |
| 2 | 3.99 | 4.04 | 3.60 | 2.89 | 2.90 | B |
| 3 | 3.99 | 4.16 | 3.60 | 2.89 | 2.90 | B |
| 4 | 3.99 | 4.28 | 3.60 | 2.89 | 2.90 | B |
<!-- robustness:end -->

Robustness verdict: **not robust**. A wins on plurality and does not dominate. A leads at the base weights (3.99 against B's 3.92) and wins 53.1% of random-weight draws, 51.6% of random score errors and 50.3% with both perturbed. B takes 45.5%, 39.8% and 42.3%. The lead flips to B if B's fit cell (C5) rises from 1 to 2, which happens if the ACE allows SCAT's pin to be lifted, or the surface to be kept out of SCAT's lock. It also flips to B if the weight of C2 exceeds 0.20, of C4 exceeds 0.17, of C8 exceeds 0.13, or of C5 falls below 0.10. It flips to C only if the weight of C3 exceeds 0.40, and to D only if the weight of C1 exceeds 0.63. C, D and E are not in contention. **A and B are the same library in two lines, and the real question for the ACE is when to cross SCAT's pin, not which framework to use.** Either way the adapter's code is nearly the same: a tool list built from declarations through the low-level server, the streamable HTTP app, and a token hook.

## What each option would cost the chief engineer to operate hosted

Scored as C8. No provider is assumed (the ACE's ruling of 21:30: he picks the provider when he goes live). The brief to the analysts asked every study for this table. All five run as a service process behind the hosting TS-F1 picks, beside the store TS-F2 picks, with tokens issued by the provider TS-F3 picks.

| Option | To operate hosted |
|---|---|
| A | One Python process (uvicorn) in one image with the base and the pairings. One replica needs nothing more. Several replicas need sticky routing, because 2025-era sessions are tied to a worker. Patches come from lock bumps on a line that gets security fixes only, and a migration to 2.x is owed before that line ends |
| B | One Python process as A. A 2026-revision request carries no session, so a plain round-robin balancer serves several replicas (2025-era clients still need stickiness). Routine lock bumps on the current line |
| C | As A, plus a framework that has released three major lines this year, whose updates he must track and test. Its provider integrations may save him writing token-verification glue |
| D | One Python process, but every protocol revision and every security fix to token handling is work for whoever maintains our code, which falls on him once WP6f ends |
| E | Two runtimes (Node or a Rust binary, and Python) in one service, an internal wire hop between them, and two patch streams |

## Assumptions about the other studies

TS-F1, TS-F2 and TS-F3 are being written in parallel (units U0 and U1), so the study assumes their categories, not their picks.

- **TS-F3 (identity).** Under an external OpenID Connect provider, or the MCP authorisation flow with a provider behind it, A and B take a token verifier (a JWT check against the provider's keys, with issuer and audience), and C has one ready-made. Under signed tokens issued by the operator, all three verify a JWT. Under the platform's own identity (a header set by a proxy in front of the service), any option reads a request header, and C's integrations add nothing. Under the local form's operating-system user or a flag (stdio), the protocol says credentials come from the environment, and no framework's hook is used. The recommendation holds under each category. C3's spread (4 against C's 5) matters only if TS-F3 picks a provider without dynamic client registration and the ACE wants no glue code.
- **TS-F1 (hosting).** Under a serverless or function platform, B's sessionless 2026 requests fit better than A's sessions, and C8's gap widens. If TS-F1 recommends that category, B's trigger (below) should be read as met in spirit.
- **TS-F2 (store).** The store does not bear on the framework.

## Recommendation to the ACE

This is a recommendation, not a decision. The ACE decides and records the decision in `WP6f-decisions.md`.

The recommendation is **A: the official MCP Python SDK as locked (`mcp` 1.30.0)**, reused as is, with no change to `uv.lock`, and with **B as the planned successor**. U8 builds the adapter on the SDK's low-level server: the tool list is built from the pairing's declarations at start, every call goes to the operations layer, and the streamable HTTP app is wrapped by the token hook TS-F3 decides. Using the low-level server rather than decorators keeps the derivation free of generated code and keeps the step to 2.x small (handlers move into the constructor). A wins because it costs nothing in the lock and fits SCAT exactly. B scores better on cadence, transports and hosted operation, and is held back only by SCAT's `mcp<2` pin under one lock, a change outside WP6f's blast radius. The lead is 0.07 and not robust (see the verdict).

| Alternative | Outcome | Why | Revisit trigger |
|---|---|---|---|
| A | recommended | highest weighted score (3.99); already locked; SCAT's exact pattern; the auth hook and low-level derivation TS-F3 and R-5 need | the 1.x line has no release for 6 months (last 1.30.0 on 2026-09-07), or a security advisory is left unfixed on 1.x, or B's trigger fires |
| B | not recommended now; the planned successor | second (3.92), 0.07 behind A; the current line with sessionless 2026 requests, held back only by SCAT's `mcp<2` pin under one lock | SCAT's server migrates to 2.x or its pin is lifted (by a unit outside WP6f), or the ACE allows the surface its own lock, or TS-F1 recommends a serverless or function platform where sessions cost more |
| C | not recommended | third (3.60); the richest identity integrations, but 21 more dependencies, a fast major cadence and an API different from SCAT's | TS-F3 picks a provider without dynamic client registration and the ACE wants its OAuth proxy rather than glue code; then FastMCP on whichever SDK line is in force (3.4 on 1.x, 4.x on 2.x) |
| D | not recommended | last (2.89); full control of the tool list, but the protocol, its revisions and token handling become ours | no maintained Python SDK serves a protocol revision the surface's clients require |
| E | not recommended | fourth (2.90); healthy SDKs, but a second runtime and a wire boundary to a Python base | the operations layer gains a wire form for another reason (for example a service API apart from MCP), and a client the surface must serve is supported only by another language's SDK |

Consequence for other units and the mission: none for the mission. **For U8:** use the low-level server, never `@tool` decorators written per action, and keep the adapter's imports of `mcp` in one module, so the 2.x step stays one file. **For the PM:** the decision adds no dependency (WP6f's `pyproject.toml` row is not triggered), unless the ACE decides B or C. **For a later unit outside WP6f:** SCAT's migration to `mcp` 2.x is the step that unlocks B.

## Open points for the ACE

1. **May SCAT's `mcp<2` pin move?** The scope does not say. SCAT pins `mcp>=1.2,<2` (`packages/scat-tools/pyproject.toml`, lines 13 and 23), and `packages/scat-tools/**` is outside WP6f's blast radius. Under the one workspace lock, that pin decides between A and B (B's C5 cell). Lifting it, or giving the surface its own lock, is the ACE's call, made by a unit outside WP6f.

## Checks on this study

| Constraint | Checked by | Result |
|---|---|---|
| Tables equal the script output | `uv run python docs/surface/studies/tsf4_scoring.py --check` | pass |
| `mcp` version in the lock | `uv.lock`, the `mcp` entry | 1.30.0 |
| SCAT's pin and pattern | `packages/scat-tools/pyproject.toml:13,23`; `mcp_server/server.py:12`, `__main__.py:68-74`, `gate.py` | as stated in the desk research |

## Sources

- [A, B] https://pypi.org/pypi/mcp/json accessed 2026-12-21 - releases and dates (1.x and 2.x), licence MIT, dependencies of 2.4.0
- [A, B] https://api.github.com/repos/modelcontextprotocol/python-sdk accessed 2026-12-21 - stars, forks, last push 2026-12-21, licence
- [A, B] https://pypistats.org/api/packages/mcp/recent accessed 2026-12-21 - downloads in the last month
- [A, B] https://py.sdk.modelcontextprotocol.io/v2/migration/ accessed 2026-12-21 - FastMCP renamed MCPServer, v1.x critical and security fixes, transport and low-level changes
- [A, B] https://py.sdk.modelcontextprotocol.io/v2/whats-new/ accessed 2026-12-21 - 2026-07-28 and 2025-era revisions on one endpoint, sessionless requests, v1.x to maintenance
- [A, B] https://py.sdk.modelcontextprotocol.io/v2/llms-full.txt accessed 2026-12-21 - list_changed notifications, constructor handlers, validate_token_resource, multiple workers
- [A, B] https://py.sdk.modelcontextprotocol.io/run/authorization/ accessed 2026-12-21 (by search summary) - resource-server half, token verifier, get_access_token
- [A, B] https://github.com/modelcontextprotocol/python-sdk/issues/1435 and /1445 accessed 2026-12-21 (by search summary) - default verifier does not check the audience
- [A, B] https://pypi.org/project/mcp/2.4.0/ accessed 2026-12-21 - transports stdio, streamable HTTP, SSE; MCPServer
- [all] https://modelcontextprotocol.io/specification/latest/basic/authorization accessed 2026-12-21 - revision 2026-07-28, server as OAuth 2.1 resource server, RFC 9728 and RFC 8707, stdio takes credentials from the environment
- [C] https://pypi.org/pypi/fastmcp/json accessed 2026-12-21 - releases and dates of 2.14.x, 3.4.x, 4.x; licence Apache-2.0
- [C] https://pypi.org/pypi/fastmcp/3.4.16/json and https://pypi.org/pypi/fastmcp-slim/3.4.16/json accessed 2026-12-21 - 3.4.16 needs mcp>=1.24,<2; 22 server dependencies, mcp among them
- [C] https://pypi.org/pypi/fastmcp-slim/4.2.10/json accessed 2026-12-21 - 4.x needs mcp>=2.3,<3; server dependency list
- [C] https://api.github.com/repos/PrefectHQ/fastmcp accessed 2026-12-21 - stars, last push, licence
- [C] https://pypistats.org/api/packages/fastmcp/recent accessed 2026-12-21 - downloads in the last month
- [C] https://gofastmcp.com/servers/auth/authentication accessed 2026-12-21 - JWT verifier, remote provider, OAuth proxy, full server, combined
- [C] https://gofastmcp.com/servers/tools accessed 2026-12-21 - add_tool, providers, enable and disable, list_changed
- [E] https://registry.npmjs.org/@modelcontextprotocol/sdk/latest accessed 2026-12-21 - version 1.32.3, MIT
- [E] https://api.github.com/repos/modelcontextprotocol/typescript-sdk accessed 2026-12-21 - stars, last push, licence assertion
- [E] https://crates.io/api/v1/crates/rmcp accessed 2026-12-21 - version 3.16.0, Apache-2.0, downloads
- [E] https://api.github.com/repos/modelcontextprotocol/rust-sdk accessed 2026-12-21 - stars, last push, licence assertion
- [A, B, C] byoo `packages/scat-tools/src/scat_tools/mcp_server/` (server.py, __main__.py, gate.py) and `packages/scat-tools/pyproject.toml`, `uv.lock`, `pyproject.toml` at `aefb4d19` accessed 2026-12-21 - the pattern, the pin, the one lock
- [all] `docs/trade-studies/ts5-records-store-layout-serialisation-and-command.md` row I3 accessed 2026-12-21 - the earlier note of mcp 2.x against SCAT's pin
