# RS5: MCP servers and container images

**Question.** MCP servers: the SDK's server patterns, serving one concrete class, packaging as a container image with a
local build.

Read 25 Dec 2026. Mission 2 terms in their `MISSION-2.md` sense (class, instance, part, coupling policy).

## Findings

1. **The current specification is the 2026-07-28 revision, and it is stateless.** Per-request metadata (`_meta`
   protocol version, client info and capabilities) replaces the `initialize` handshake; protocol-level sessions and the
   Streamable HTTP GET stream are removed; server-initiated requests are replaced by "multi round-trip requests"
   (`InputRequiredResult`); change notices come over a `subscriptions/listen` request [1][2]. A server speaking only
   this revision should answer GET and DELETE with 405 and ignore `Mcp-Session-Id` [2]. Older revisions (to
   2025-11-25) keep sessions; clients probe with `server/discover` and fall back to `initialize` [3].
2. **Server features are tools, resources and prompts; tools are the one the model drives.** A tool has `name`,
   `inputSchema`, optional `outputSchema` and `annotations`; a result carries `content` and optionally
   `structuredContent`, which must conform to `outputSchema` when one is declared, and should also be serialised in a
   text block for older clients. Two error channels: JSON-RPC protocol errors (unknown tool, malformed request) and
   `isError: true` tool-execution errors, the latter meant for the model to self-correct on [4]. This maps onto G1's
   "typed errors, a conformance finding is never a bug": a refusal is a tool-execution error with a typed body, a
   defect is a protocol error.
3. **The tool list may vary with the caller's authorization but not with the connection.** Servers SHOULD return it in a
   deterministic order; it MUST NOT vary "per-connection or as a side effect of other requests" [4]. A catalogue
   computed from a class's declarations at each call, filtered by role, fits that text; a list that grows as an
   instance advances through stages would not, unless the change is announced by list-changed and is a function of
   stored state rather than of the connection.
4. **State is explicit under the new revision.** The specification's own guidance for stateful tools is to return a
   handle from a creating tool and accept it as an argument later, validating the caller's authority on every call
   because "a handle is a name, not a capability" [4]. That is the shape of byoo's instance and case ids.
5. **Two standard transports.** stdio: newline-delimited JSON-RPC on the client-launched subprocess's stdin and
   stdout; nothing but MCP messages on stdout, logging only on stderr; exit when stdin closes [5]. Streamable HTTP: one
   POST endpoint; the server must validate `Origin` (403 if present and invalid), should bind to localhost when local,
   should authenticate; headers `MCP-Protocol-Version`, `Mcp-Method`, `Mcp-Name` are mirrored from the body and must
   match, else 400 `HeaderMismatch` (-32020) [2]. The old HTTP+SSE transport is deprecated [2].
6. **Authorization is for HTTP only.** An MCP server is an OAuth 2.1 resource server; it must publish RFC 9728
   protected-resource metadata, validate that a token's audience is itself, and must not accept or pass on other
   tokens; 401 on invalid, 403 on insufficient scope. Over stdio the specification says implementations should *not*
   follow it and should take credentials from the environment [6]. This is the actor-credential split RS7 needs: a
   verified token subject over HTTP, an environment or flag value over stdio and the command line.
7. **The Python SDK has two lines.** `mcp` 1.30.0 (7 Sep 2026) is the 1.x line, which byoo locks (`mcp>=1.30,<2`);
   it still receives critical fixes and security patches, and its README tells users to keep `<2`, while the same README
   calls v2 the current stable release [7][8][9]. `mcp` 2.4.1 (23 Dec 2026, not a pre-release [19]) supports the 2026-07-28 revision, needs Python 3.11 or later, is MIT licensed [7][10]. Both are MIT.
8. **v2 breaks what byoo's adapter uses.** FastMCP is renamed `MCPServer` (`mcp.server.mcpserver`); the low-level
   `Server`'s decorators (`@server.list_tools()`, `@server.call_tool()`) become `on_*` constructor keywords with
   `(ctx, params)` handlers that return full result types; on the low-level `Server`, tool exceptions no longer become `isError` results (`MCPServer`'s `@mcp.tool()` still converts generic exceptions to them); the
   lifespan runs once at the session-manager's start under HTTP; `stateless_http`, host and port move from the
   constructor to the `run`/`streamable_http_app` calls; the WebSocket transport and `McpError` (now `MCPError`) go;
   `httpx` and `httpx-sse` give way to `httpx2`; `pydantic-settings` is dropped; `opentelemetry-api` and an exactly
   pinned `mcp-types` are added; POST bodies are limited to 4 MiB by default [10].
9. **How the first mission uses the SDK.** `byoo_surface/mcp/sdk.py` (781 lines) holds every `mcp` import of byoo_surface (scat-tools imports FastMCP directly [20]) so that "a
   change of the SDK touches one file"; it builds the low-level `Server` with exactly two handlers (`tools/list`,
   `tools/call`), turns the SDK's own input check off (`validate_input=False`, "the schema describes and never
   gates"), returns `structuredContent` and `isError`, and wraps the SDK's streamable HTTP app in its own middleware
   for host and origin checks, the bearer-token verifier, a `/healthz` route and one-call-at-a-time execution [11][12].
   No tool is written by hand: `Service.offered()` renders the layer's catalogue for the instance's installed pairing at
   each call, so an action added to a pairing becomes a tool with no change to the adapter [12]. The adapter package
   (`mcp/` is 3,099 lines in ten modules) is where part of Mission 2's R-12 count will fall; `sdk.py` and `oidc.py`
   are 40 percent of it (781 and 469 lines) [11].
10. **One process serves one instance today.** The service entry point takes one instance and one installed pairing
    from environment or options (`BYOO_SURFACE_INSTANCE`, `_ENTRY`, `_INSTALLED`, `_STORE`, `_BINDINGS`, `_RESOURCE`,
    `_ISSUER`); the command line is an adapter over the same operations layer, building its commands at each call from
    the operations offered, locally or through `--service URL` against a hosted service [11][13]. A class is found by
    name through the entry-point group `byoo_surface.entries`, one per workspace package [11][14]. So "two
    instances side by side" (R-14) is now two containers, or two instances of one entry in one store; the SDK does
    not stop either (my inference).
11. **The image practice already exists and matches the usual practice.** `deploy/Containerfile` has one build stage after a uv helper stage: base `python:3.12.8-slim-bookworm` pinned by tag, uv copied from `ghcr.io/astral-sh/uv:0.9.18`, `git`
    installed without recommends (the store runs the git program), `uv sync --frozen --no-dev --no-editable
    --compile-bytecode` on named packages, a system user at uid 10001, a volume for the git store, `EXPOSE 8000`,
    environment defaults, a Python `HEALTHCHECK` on `/healthz`, an exec-form `ENTRYPOINT`. Its compose file runs it
    read-only, all capabilities dropped, `no-new-privileges`, behind a Caddy proxy published on 127.0.0.1 only; the
    build is a local one and nothing is pushed [15][16]. The comment in it says to pin bases by digest for a hosted
    build.
12. **Published guidance agrees, and adds two things.** uv's Docker guide shows a two-stage example (a builder with
    `uv sync --frozen --no-install-project --no-editable`, then `uv sync --locked --no-editable`, with a cache mount),
    copying only `/app/.venv` into a fresh final stage. Its other sections give `UV_NO_DEV=1`, `UV_LINK_MODE=copy` and
    `--compile-bytecode`, and say to pin the uv image by version or digest (its example uses `:latest`); it does not
    cover non-root users [17]. Docker's practice: multi-stage
    builds, `.dockerignore`, minimal packages, digest-pinned bases, an explicit non-root uid, exec-form entry points
    so the application is PID 1 [18]. Against these, byoo's image today ships `uv` and the build's tree in
    its final image and pins bases by tag, not digest [15]; the other practices listed are present.
13. **Local build, no registry.** Nothing in the first mission's image path pushes or pulls beyond the build's own
    fetches (base images, the git package, locked wheels); the README says "the person who builds runs it", and
    `up.sh` runs with `--pull never` [13][15]. The fetch at build time is the only network use, and it is by hash from
    `uv.lock`.

## Where sources disagree or are thin

- **SDK v1 against v2 (settled).** The specification's current revision is 2026-07-28; mcp 1.30.0 negotiates
  2024-11-05, 2025-03-26, 2025-06-18 and 2025-11-25 (`SUPPORTED_PROTOCOL_VERSIONS` on the v1.x branch, read from the
  branch, not the tag) [21], so it does not speak the stateless revision. 2.4.1 was released 23 Dec 2026 and is not a
  pre-release [19]. The v2 migration guide was read only to 100,000 of 194,000 characters; its auth and low-level
  sections are summarised, not read in full [10].
- **Statelessness.** The specification's HTTP transport is stateless; byoo's `call_tool` already runs one call at a
  time and keeps no per-connection state, so the move is small on the wire, but I did not read v1's session-manager
  code to confirm what it does under `stateless_http`.
- **Image size and build time** were not measured; no containers were built (read only). The first mission's image
  size is unknown to this record.
- **Multiple classes in one process** (several `Server` objects behind one Starlette app) is mentioned in the SDK README
  only as "mount in an ASGI app"; no code was read. No source says how a client discriminates among them beyond the
  URL path.
- The `server.md` page of the SDK's v2 docs was not found (404), so lifespan and structured-output behaviour of `MCPServer`
  is taken from the migration guide only.

## What byoo takes, what it leaves

- **Takes:** the low-level server with two handlers and a catalogue rendered from the class's declarations, with the
  SDK's input check off; typed refusals as `isError` results and defects as protocol errors (the first mission's pattern); `structuredContent` with
  a text mirror; explicit handles for instances and cases; the one-file SDK seam; role-filtered tool lists; token
  authorization only on HTTP, and stdio's actor from the environment or an option; Origin and Host checks and `/healthz`;
  a read-only, non-root, capability-dropped container on a loopback-only proxy for local builds.
- **Leaves:** hand-registered tools (the SDK's high-level decorators register one tool per function; the catalogue
  rule of G1 has no counterpart there; whether to use them is D-2's); resources and prompts as core concepts until an operator view needs them (G6); the SDK's own OAuth provider
  and client; the deprecated HTTP+SSE transport; session reliance (the new revision has none); any registry push or
  hosted deployment (outward acts are the supervisor's).
- **Options for D-2 and D-4, undecided here:** SDK 1.x or 2.x (v2 migration items in finding 8, the 1.x line's
  protocol range in the thin-sources section); a one-stage or two-stage image and digest or tag pins (findings 11, 12).

## Feeds

- G1, R-2: the core imports no surface library; the SDK stays in the one `sdk.py` seam, in the surface package (R-12).
- G6: the operator's tools and the command line come from one catalogue; stdio and HTTP differ only in identity.
- G9, R-16: the verified token subject over HTTP and the environment credential over stdio (with RS7).
- R-14: one image, one process per instance today; D-2 decides one process per instance or many.
- R-12: the adapter's 3,099 lines and the SDK's dependency set (v1: `httpx-sse`, `pydantic-settings`, `sse-starlette`,
  `python-multipart`, `jsonschema`; v2 swaps and adds more) count against the bar.
- D-2's MCP and image study: SDK line (1.x or 2.x) with its migration cost; per-instance process or multi-class server;
  stateless HTTP; image stages and base pins. D-4: base-image and uv-version choices; D-5: the image definition.

## Sources

1. https://modelcontextprotocol.io/specification/latest (revision 2026-07-28; read 25 Dec 2026)
2. https://modelcontextprotocol.io/specification/2026-07-28/basic/transports/streamable-http.md
3. https://modelcontextprotocol.io/specification/2026-07-28/basic/transports.md and `.../transports/stdio.md` (backward-compatibility sections)
4. https://modelcontextprotocol.io/specification/2026-07-28/server/tools.md
5. https://modelcontextprotocol.io/specification/2026-07-28/basic/transports/stdio.md
6. https://modelcontextprotocol.io/specification/2026-07-28/basic/authorization.md
7. https://pypi.org/pypi/mcp/json (latest 2.4.1; 1.30.0 of 2026-09-07; MIT)
8. https://github.com/modelcontextprotocol/python-sdk (README, main)
9. https://raw.githubusercontent.com/modelcontextprotocol/python-sdk/v1.x/README.md (pin `<2`)
10. https://raw.githubusercontent.com/modelcontextprotocol/python-sdk/main/docs/migration.md (first 100,000 characters)
11. `packages/byoo-surface/src/byoo_surface/mcp/sdk.py`, `__main__.py`, `settings.py`, `oidc.py` (line counts); `packages/byoo-surface/pyproject.toml`
12. `packages/byoo-surface/src/byoo_surface/mcp/server.py`
13. `packages/byoo-surface/src/byoo_surface/cli/main.py` (module docstring)
14. `packages/*/pyproject.toml` (the `byoo_surface.entries` entry points); `uv.lock` (`mcp` 1.30.0 and its dependencies)
15. `deploy/Containerfile`, `deploy/Containerfile.dockerignore`, `deploy/compose.yaml`, `deploy/README.md`
16. `deploy/disposable/compose.entries.yaml`, `compose.maker.yaml`, `up.sh`
17. https://docs.astral.sh/uv/guides/integration/docker/
18. https://docs.docker.com/build/building/best-practices/
19. https://pypi.org/project/mcp/2.4.1/ (release 23 Dec 2026, no pre-release label; read 25 Dec 2026)
20. `packages/scat-tools/src/scat_tools/mcp_server/server.py`, `reader.py`, `stage.py` (FastMCP imports)
21. https://raw.githubusercontent.com/modelcontextprotocol/python-sdk/v1.x/src/mcp/shared/version.py (branch v1.x)
