# PD-1: The MCP SDK on its 2.x line, in the MCP adapter package, with one envelope

**Call.** byoo imports `mcp` (MIT) at `>=2.4.1,<3`, in the MCP adapter package only, behind one seam file that holds every `mcp` import. byoo writes, in the MCP adapter: the seam (low-level server, two handlers: `tools/list` and `tools/call`, the SDK's input check off, the catalogue rendered per call from the game's declarations and filtered by the actor's roles), the envelope below, and the verifier hook for the authority interface. Transports: stdio and stateless Streamable HTTP; none other. The command line is a separate in-process adapter that imports no `mcp`. The core imports nothing from the SDK.

- **Envelope.** A tool result is one JSON object in `structuredContent`, mirrored as one text block: `outcome` (`allowed`, `refused`, `cannot_be_determined`), `result`, `entries` (each Entry is PD-4's stored line, CloudEvents-shaped, with `byooschema: byoo.entry/1` on each line; the envelope has no schema field), and, only where they apply and on an `allowed` result, `listing`, `processed`, `ticket`. `allowed` (`isError: false`) is an actuated move, including one whose store declined an append (cannot-be-determined in `entries`, boundaries.md section 7, row 6). `refused` (`isError: true`) is the resolution's typed refusal, a permissible decision whose move result is `stale`, and a failure of a game's own callable (kind `code failure`, caught by the seam). Top-level `cannot_be_determined` (`isError: true`) is an unreachable authority, an undeterminable state check, an actuation whose result is cannot-be-determined (an unreachable system of record), PD-5's held-state divergence result, or a locked-database read; the underscore token is new on the wire (the spec's words are "cannot be determined"; the glossary has no entry). The resolution lock's kind is PD-5's carry, not decided here (default: an asyncio lock when the MCP adapter is async). Only byoo's own faults are JSON-RPC protocol errors. No per-tool `outputSchema`; the one envelope schema is published with the catalogue. No credential in any field.
- **Catalogue.** Role-filtered by authorization, sorted by name, the same for every connection; no `listChanged`; `ttlMs` and `cacheScope` set on every `tools/list` result, with `cacheScope: "private"` and `ttlMs` 0 or short (the list is role-filtered). Tool names obey the specification's character rule, up to 128, enforced at game load; `listing` is reserved. Reads, writes and executes are tools; the kind is in the description, and `readOnlyHint` marks reads.
- **Job tickets** are opaque strings passed as an ordinary argument of a later execute; MCP Tasks is not used.
- **Declarations to a fill** (7.3 row 8, *(default)* following S2 and S3): an in-process fill receives the frozen `GameDeclaration`; an out-of-process fill the data part with its fingerprint and loads callables by name (S2). No core code from this decision.
- **Credential failures.** Over HTTP they are the transport's answer (401; 503 for an unreachable authority) from the MCP adapter's own Starlette app, the typed outcome in the body and the diagnostic log, not the trail; a missing token is a bare 401 outside the trail (a gap against C-B5.2 and C-P4.1, proposed to D-8); the verifier populates `AccessToken.resource`. Over stdio and the command line identify runs in the core and the envelope carries the typed outcome; a failed identify over stdio gives an empty `tools/list`.
- **Install.** The seam lives in the MCP adapter package, installed as `byoo-surface`.
- **Validation and limits:** byoo validates tool inputs (typed refusals); rate limiting is in the MCP adapter, not the core. Python 3.12 or later remains the floor.

**Why.** Scored in `notes/mission-2/physical/sprints/S1-mcp-sdk.md`: 2.x speaks the current stateless revision, is the actively released line (8 stable releases from 28 Jul to 23 Dec, with a 77-day gap in Oct to Dec; 1.x in maintenance mode with no release since 7 Sep), and its 2.4.0 and 2.4.1 notes record Host, Origin and body-check hardening that is not confirmed for 1.x. It leads at base weights (3.90 against 2.75 and 2.40) and under every single-score shift; this reverses WP13's near-tie on newer evidence (S1 lists the change per criterion), which a seam spike would confirm. It does not make the seam smaller: 1.x already ships the transport checks the first mission's seam uses. The core has no need of the SDK (LR-7), so mission R-12's allowance goes unused.

**Losing options.**

- `mcp` 1.x (`>=1.30,<2`): stops at revision 2025-11-25, security fixes only, a migration owed later; it keeps the seam larger.
- Build the wire: byoo would own a protocol that moved twice in a year and every security check by hand.
- The SDK in the core: ruled out by the gate (no function needs it; it would add a runtime dependency against R-12).
- MCP Tasks for deferred executes: not implemented by the SDK, optional for clients, and would add a server-held job store byoo is not to keep (18:35).

**What reopens it.** A spike on 2.4.1 that finds the seam costly or the low-level handlers unstable (back to 1.x for the line); a release that drops or breaks the low-level server API; the SDK implementing the Tasks extension (reopen job tickets); a data-standard choice that makes per-tool `outputSchema` cheap (reopen the envelope); a core function that needs an SDK type (reopen placement).

**Traces.**

- logical: LR-7
- logical: LR-8
- logical: LR-23
- logical: LR-26
- logical: LR-30
- logical: LR-33
- handed-on: 7.3-row-9
- handed-on: 7.3-row-14
- handed-on: WP13-D4
- handed-on: 7.3-row-8
- handed-on: P-4

**Dependency effect.** Core runtime: none. MCP adapter package: moves `mcp` from `>=1.30,<2` (`packages/byoo-surface/pyproject.toml`) to `>=2.4.1,<3`; the `mcp` extra of `packages/scat-tools` (`mcp>=1.2,<2`, and its dev group line 35) conflicts under one lock and is bumped, or left out of the workspace lock, by the package that builds the MCP adapter (flagged in S1). The tree (13 direct required distributions, the same count as 1.x; transitive trees not measured: anyio, httpx2, jsonschema, mcp-types, opentelemetry-api, pydantic, pyjwt, python-multipart, sse-starlette, starlette, typing-extensions, typing-inspection, uvicorn). Test groups: a spike group `s1_mcp` is recommended, not added here.

**Code estimate.** Core: none (the frozen `GameDeclaration` is S2's). The MCP adapter, reported beside the core (R-12 counts the core only, `MISSION-2.md` line 176): the seam and envelope, an unmeasured estimate of 400 to 700 estimated code lines (R-O: not raw newlines; `adapter_lines: 550` is the midpoint on that basis). The first mission's `sdk.py` was 781 lines, but much of that was test clients, `bindable`, `free_port`, readiness and the OIDC hook, and it already delegated Host and Origin to the SDK. No import does the job: the SDK serves a tool list but not byoo's catalogue from declarations, nor its envelope, nor the envelope's outcome mapping.

```yaml
decision: PD-1
status: proposed
core_runtime_deps_added: []
thin_code_lines: 0
adapter_lines: 550
serves: [LR-7, LR-8, LR-23, LR-26, LR-30, LR-33, 7.3-row-9, 7.3-row-14, WP13-D4, 7.3-row-8, P-4]
```
