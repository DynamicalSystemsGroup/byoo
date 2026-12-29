# PD-7: The roles slot is built directly; the identify fitting is a contract, a file stand-in and an MCP adapter wrapper, with no verifier shipped yet

**Call.**

- *Roles slot (core).* byoo writes the role check as a set lookup: a held role has a grant of the action at the case's stage or at every stage, over the declared role-process coupling; `role_assignment` is the union of the game's declared claim-to-role mapping over the actor's claims. A verified identity that maps to no role is "not permissible to the role" (C-B4.6). No authorization library. Hierarchies, constraints and attributes stay future scope.
- *Identify contract (core).* A credential in; out, a verified claim set (issuer, subject, groups), "credential not verified", or "authority unreachable", which the resolution reads as `cannot_be_determined` (the envelope's outcome token). The credential is never kept (K-3; C-B4.4): the adapter copies out issuer, subject and groups and drops the token object (a pydantic `AccessToken` could print its token in a log line).
- *Actor encoding (ruling R-I).* `Who.subject` carries the composite `<iss>#<sub>` (an OIDC issuer has no fragment, so the first `#` splits unambiguously); `Who.claims` stays the tuple of group strings; there is no `claims["iss"]`. Identity is keyed on the pair. Making the issuer a first-class `Who` field is a **proposed revision for D-8** (logical level), not an edit here. Test: two issuers with one `sub` give distinct `Who` and distinct hashes. The jobs' actor field holds the composite subject only.
- *File stand-in (core, owned here; ruling R-B).* A file of verified claim sets keyed by the digest of the credential (never the credential: K-3), read by the core and never written, for tests and local use; PD-5 points here. About 50 lines (PD-5's earlier figure of about 30 is dropped). Over stdio the credential comes from the environment (MCP authorization spec). It is an assertion, not an authentication: a local user can type another's name (RS7 f9), and the docs say so. A missing or unreadable stand-in file is the unreachable case, `cannot_be_determined`; a test says so. `authority_state` is this file.
- *HTTP path (MCP adapter; ruling R-J).* The SDK's `TokenVerifier` is only a Protocol, `verify_token(token) -> AccessToken | None`; the SDK ships no verifier, and stock middleware answers only 401 (it catches only `AuthenticationError`; its default `on_error` answers 400, and any other exception is a 500). So the MCP adapter builds its own Starlette app, as the first mission's `sdk.py` `http_app` does: a `BearerAuthBackend` subclass catches a typed `AuthorityUnreachable` from the verifier and raises `AuthenticationError`, and `on_error=` (or `_send_auth_error`) answers 503 for unreachable and 401 for not verified, with the typed outcome in the response body and in the **diagnostic log**, not the trail (the trail records resolutions; C-P4.1, "nothing else persists"). Absence of a token never reaches a handler (the backend returns none, and `RequireAuthMiddleware` sends a bare 401): that case is outside the trail, a **gap against C-B5.2 and C-P4.1, carried to D-8 as a proposed revision**. On stdio and the command line, identify runs in the core and the envelope carries the typed outcome.
- *Core identify over HTTP.* The credential (the bearer token) is passed unchanged to identify (C-B5.21). The HTTP authority callable answers from the verification the middleware already made for that token in this request, matched by the token's digest, with no second fetch and no second verification; with none present it answers "credential not verified".
- *Required settings and refusals.* The MCP adapter sets `AuthSettings.resource_server_url` and `validate_token_resource=True` (the SDK checks the audience only then; its default flips in 3.0); the verifier must set `AccessToken.expires_at` (the backend checks expiry only if set) and `AccessToken.resource` (with the check on, a none resource refuses every token). The adapter answers "credential not verified" when `subject` or the issuer is missing or `claims` is none (both Optional in the SDK, `iss` only a docstring convention; C-B4.3 needs the pair), and when the composite would contain no `sub`. Contract tests through the HTTP path: no token, an invalid token, a wrong-audience token, `claims=None`, an unreachable authority (503), and the two-issuers test above.
- *Verifier: none shipped yet.* The adopter supplies the transport's verifier. The first mission's `oidc.py` is **not** carried by this call. It is a later work item, priced first: its real carry is the removal of its imports of `layer/identity.Claim` and `mcp/identity.Verified` (retired with `layer/identity.py`, which keeps assignments, against F-B36), of `byoo_surface.forms` (1,983 lines, used only for `forms.shown`), and of or listing of pydantic (in the `mcp` tree); the addition of group extraction (a configured claim name, shape validation, size bounds, because today's `Claim` has no groups and "roles never come from the token"); the loss of its `MARKER_CLAIM` test identity's consumer; and a defined unreachable case (the verifier is deliberately non-blocking: unknown key id during refresh is refused at once, held keys verify through grace; unreachable would mean no keys ever fetched, or held keys past TTL plus grace with the refresh failing) with a typed `AuthorityUnreachable`. If carried it would sit in the `auth` extra of the one `byoo` distribution, on PyJWT 2.15.1 (MIT).

**Why.** The role check is a pure function (RS7 f2; LR-9), and no library does the job without a second policy format or another dependency (S7a: direct 450, pycasbin 305; flips only if headroom weighs about 39 or more (base 10)). For the verifier, S7b scores contract_only 400, pyjwt_verifier 360, authlib_verifier 330: the real carry is expensive and every HTTP option needs the same wrapper and settings. Whether a usable package needs the verifier is a mission-aim call outside the table, for the ACE.

**Losing options.**

- pycasbin 2.8.0 (PyPI `pycasbin`, Apache-2.0, 2026-02-02, `simpleeval` and `wcmatch`; eight releases 2025-10-04 to 2026-02-02, none since): a second policy format and two more dependencies. cerbos SDK 0.16.1: a service to run.
- Carrying `oidc.py` now (360): lost on thin code and on the rework it needs; it wins on turnkey deployment, and a turnkey weight of 34 or more would flip the call. Authlib 1.10.0 or joserfc 1.8.0 (330): a rewrite on a larger tree.

**What reopens it.** The ACE judging that the package needs a shipped verifier (turnkey_http weighted 34 or more, or thin_code's weight 1 or less): scope the carry. A richer roles slot in scope, or headroom weighted about 39 or more: pycasbin behind the same check interface. A change to the SDK's `TokenVerifier`, `AccessToken` or `AuthSettings` (3.0 changes a default) changes the wrapper only.

**Traces.**

- logical: LR-9 (the role check takes only the move, the roles and the positions)
- logical: LR-10 (no wire joins identify to actuate; identify reaches observation by its verdict alone)
- logical: LR-16 (the identity verdict is the one custodian output leading to decide)
- logical: K-3 (the credential is never kept)
- logical: C-B4.6 (an identity that maps to no role is not permissible to the role)
- handed-on: WP13-D3, `notes/mission-2/architecture/trade-studies/role-policy-authority.md`, recommendation A
- handed-on: authority_state (`notes/mission-2/logical/boundaries.md` section 6; owned here)
- handed-on: identify.credential (boundaries.md section 6)
- handed-on: identify.actor (boundaries.md section 6)
- handed-on: identify.verdict (boundaries.md section 6)

**Dependency effect.** Core runtime: none added. Extras: none now (a later `auth` extra would carry PyJWT with `cryptography`, already in the `mcp` tree). Test groups: none beyond pytest.

**Code estimate.** All figures are estimated lines (ruling R-O), to be measured at the build. R-12's basis is `scripts/count_core.py`: every `.py` under `src/byoo`, which is 15,029 lines today against the 14,998 limit, so any line added there is over a limit already passed. Core, under `src/byoo`: 100 lines (an upper reading with docstrings: the check and mapping, 29 in the logical code; the contract and the 50-line stand-in; glue). The MCP adapter wrapper, the `BearerAuthBackend` subclass and the app, about 80 lines, live in the separate package `packages/byoo-surface` (PD-1), outside the count; the MCP adapter is reported beside it. Counted total now: 100 (MCP adapter 80 reported beside). If the verifier is carried later (about 343 code lines reworked, say 400 with the new group extraction and typed unreachable): placed in an `auth` extra under `src/byoo` it counts, 100 + 400 = about 500; placed in `packages/byoo-surface`, or excluded by a count-script change, 100 counted and 480 reported beside. The exclusion rule is a **proposed revision for D-8**, the chief engineer's call, and is not assumed. No import does the core's job: the check is a lookup, and verification is the transport's.

```yaml
decision: PD-7
status: proposed
core_runtime_deps_added: []
thin_code_lines: 100
adapter_lines: 80
extra_lines: 0
serves: [LR-9, LR-10, LR-16, K-3, C-B4.6, WP13-D3, authority_state, identify.credential, identify.actor, identify.verdict]
```
