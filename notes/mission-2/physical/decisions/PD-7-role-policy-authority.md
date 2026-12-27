# PD-7: The role policy is built directly; the identify fitting takes a verified claim set

**Call.**

- *Role policy.* byoo writes the role check as a set lookup in the core: a held role has a grant of the action at the case's stage or at every stage, over the declared role-process coupling; `role_assignment` is the union of the class's declared claim-to-role mapping over the actor's claims. No policy library. Hierarchies, constraints and attributes stay future scope.
- *Identify fitting.* The core defines the authority's contract and ships a file stand-in; it imports nothing for credentials. The contract: a credential in; out, one of a verified claim set (issuer, subject, claims or groups; the user is the pair issuer and subject), "credential not verified", or "authority unreachable", which the step reads as cannot be determined. A role mapping to nothing is "not permitted to the role" (WP13's reading; contract left to WP14). Verification of a token is done by the transport: for MCP over HTTP, the MCP Python SDK's `TokenVerifier` (`mcp` 2.4.1, MIT; its `AccessToken` carries `subject` and `claims` with `iss`) checks signature, expiry and audience, and a thin adapter turns an `AccessToken` or its absence into the contract's outcomes. Over stdio, the credential is read from the environment (MCP authorization spec) through the file stand-in. `authority_state` is the stand-in's file, read-only to the core; a real authority keeps its own state, so byoo adds no store.
- *Where.* The contract and the file stand-in live in the core (custodian fitting). The MCP adapter lives in the MCP surface, which already depends on the SDK. No new extra. A JWT verifier (PyJWT 2.15.1, MIT) is available later as an `auth` extra behind the same callable, if the ACE weights a turnkey HTTP deployment higher (see below).

**Why.** The role check is a pure function (RS7 f2; LR-9), 15 lines, and no library does the job without adding a second policy format or a dependency (S7a: 470 against 305, robust, flips only if headroom weighs over 41). The floor is that byoo authenticates no one (G9, R-16, K-3): taking a verified claim set keeps all token parsing outside byoo, adds no dependency, and uses the seam the SDK already offers (S7b: 430 against 410).

**Losing options.**

- pycasbin 1.43.0 (Apache-2.0, last release 2025-05-10): second policy format, one more dependency, hierarchy above core; lost on dependency and format. A policy server (cerbos SDK 0.16.1): a service to run; lost on every cost criterion.
- A byoo-shipped JWT verifier with PyJWT 2.15.1 (or Authlib 1.10.0, joserfc 1.8.0): lost narrowly (410 against 430; Authlib 370) on the floor and on thin code; it wins on turnkey deployment and on telling an unreachable key set from a bad token.

**What reopens it.** The ACE weighting a turnkey HTTP deployment above 20 of 100 (or the MCP fit above 25, or the three refusals above 29): add the PyJWT verifier as an `auth` extra. A richer policy (hierarchies, constraints) in scope, or headroom weighted above 41: reconsider pycasbin behind the same role-check interface. A change to the MCP SDK's `TokenVerifier` or `AccessToken` shape: only the adapter changes. The MCP authorization page is a draft (example protocol version 2026-07-28) and changes often.

**Traces.**

- logical: LR-9 (the role check takes only the proposal, the roles and the positions)
- logical: LR-10 (no wire joins identify to land; identify reaches observe by its verdict alone)
- logical: LR-16 (the identity verdict is the one custodian output leading to decide)
- logical: K-3 (the credential is never kept)
- logical: WP13 D-3 (`notes/mission-2/architecture/trade-studies/role-policy-authority.md`, recommendation A)
- handed-on: `authority_state` (boundaries.md section 6; the stand-in's file, read-only to the core)
- handed-on: `identify.credential`, `identify.actor`, `identify.verdict` (boundaries.md section 6)

**Dependency effect.** Core runtime: none added (still rdflib, pyshacl). Extras: none added by this call; the MCP surface already uses the MCP SDK, which itself requires `pyjwt[crypto]`. Test groups: none (the file stand-in is the test authority).

**Code estimate.** 60 lines in the core: the role check and mapping (about 15, already written in the logical build), the contract's three outcomes and the file stand-in (about 40), and a few lines of outcome-to-refusal glue. About 25 more in the MCP surface for the `AccessToken` adapter (outside the core count). No import does the core's job: the check is a set lookup, and verification is the transport's.

```yaml
decision: PD-7
status: proposed
core_runtime_deps_added: []
thin_code_lines: 60
serves: [LR-9, LR-10, LR-16, K-3, WP13-D3, authority_state, identify.credential, identify.actor, identify.verdict]
```
