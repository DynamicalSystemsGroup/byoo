# PD-1: The MCP SDK on its 2.x line, in the surface package, with one envelope

**Call.** byoo imports `mcp` (MIT) at `>=2.4.1,<3`, in the surface package only, behind one seam file that holds every `mcp` import. byoo writes, in the surface: the seam (low-level server, two handlers: `tools/list` and `tools/call`, the SDK's input check off, the catalogue rendered per call from the class's declarations and filtered by the actor's roles), the envelope below, and the verifier hook for the authority interface. Transports: stdio and stateless Streamable HTTP; none other. The command line is a separate in-process adapter that imports no `mcp`. The core imports nothing from the SDK.

- **Envelope.** A tool result is one JSON object in `structuredContent`, mirrored as one text block: `outcome` (`permitted`, `refused`, `cannot_determined`), `result`, `entries`, and, only where they apply and on a permit, `listing`, `processed`, `ticket`. `refused` and `cannot_determined` give `isError: true`; defects are JSON-RPC protocol errors. No per-tool `outputSchema`; the one envelope schema is published with the catalogue. No credential in any field.
- **Catalogue.** Role-filtered by authorization, sorted by name, the same for every connection; no `listChanged`. Reads, writes and executes are tools; the kind is in the description, and `readOnlyHint` marks reads.
- **Job tickets** are opaque strings passed as an ordinary argument of a later execute; MCP Tasks is not used.
- **Declarations to a fill** (7.3 row 8): an in-process frozen, versioned, read-only view handed at binding by the custodian; the same view as JSON for an out-of-process fill.

**Why.** Scored in `notes/mission-2/physical/sprints/S1-mcp-sdk.md`: 2.x speaks the current stateless revision, is the actively released line (14 releases since June; 1.x in maintenance mode with no release since 7 Sep), and has absorbed Host and Origin validation that the first mission's seam wrote by hand. It leads at base weights (4.20 against 2.75 and 2.50) and under every single-score shift. The core has no need of the SDK (LR-7, LR-16), so mission R-12's allowance goes unused.

**Losing options.**

- `mcp` 1.x (`>=1.30,<2`): stops at revision 2025-11-25, security fixes only, a migration owed later; it keeps the seam larger.
- Build the wire: byoo would own a protocol that moved twice in a year and every security check by hand.
- The SDK in the core: ruled out by the gate (no function needs it; it would add a runtime dependency against R-12).
- MCP Tasks for deferred executes: not implemented by the SDK, optional for clients, and would add a server-held job store byoo is not to keep (18:35).

**What reopens it.** A spike on 2.4.1 that finds the seam costly or the low-level handlers unstable (back to 1.x for the line); a release that drops or breaks the low-level server API; the SDK implementing the Tasks extension (reopen job tickets); a data-standard choice that makes per-tool `outputSchema` cheap (reopen the envelope); a core function that needs an SDK type (reopen placement).

**Traces.**

- logical: LR-7
- logical: LR-8
- logical: LR-16
- logical: LR-23
- logical: LR-26
- logical: LR-30
- logical: LR-33
- handed-on: WP13-D4
- handed-on: 7.3-row-8
- handed-on: P-4

**Dependency effect.** Core runtime: none. Surface package: adds `mcp>=2.4.1,<3` and its tree (13 required distributions: anyio, httpx2, jsonschema, mcp-types, opentelemetry-api, pydantic, pyjwt, python-multipart, sse-starlette, starlette, typing-extensions, typing-inspection, uvicorn). Test groups: a spike group `s1_mcp` is recommended, not added here.

**Code estimate.** About 450 lines of thin code: seam and envelope in the surface (about 400; the first mission's `sdk.py` was 781 lines, including the host and origin middleware the 2.x SDK now does itself; an estimate, not measured), and the frozen declarations view in the core (about 50). No import does the job: the SDK serves a tool list but not byoo's catalogue from declarations, nor its envelope, nor the read-only view for fills.

```yaml
decision: PD-1
status: proposed
core_runtime_deps_added: []
thin_code_lines: 450
serves: [LR-7, LR-8, LR-16, LR-23, LR-26, LR-30, LR-33, WP13-D4, 7.3-row-8, P-4]
```
