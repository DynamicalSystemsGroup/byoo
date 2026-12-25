# RS7: Role-based access control with identity and roles from an upstream authority

**Question.** Role-based access control with identity and roles from an upstream authority: the NIST core model; the MCP
authorization specification and the subject it provides; standard claims and groups for roles (OpenID Connect, SCIM);
maintained Python libraries that implement core RBAC; what the first mission's bindings already do; what stands as the
actor's credential over stdio and the command line.

## Findings

1. **The standard.** (Its December 2000 draft, with Core and Hierarchical RBAC and static and dynamic separation of duty, which the later
   standard names Constrained RBAC, is the text findings 1 and 2 rest on; the acceptance review read it and confirmed Definition 1 [16].) NIST's RBAC model (Ferraiolo and Kuhn 1992, merged with Sandhu et al. in 2000) became ANSI INCITS
359-2004 and was revised as INCITS 359-2012, in two parts: a reference model (users, roles, permissions, operations, objects
and their relations) and a system and administrative functional specification [1]. The 2004 standard has three levels: Core,
Hierarchical, Constrained [2]. The model's rule: a subject may exercise a permission only if it holds a role, that role is
active, and the role includes the permission [2]. In the model's formal terms, core RBAC is two many-to-many assignments,
user-to-role and permission-to-role, plus sessions in which a user activates roles [1][2]. Hierarchies (senior roles
inherit) and separation-of-duty constraints are the next two levels, so they are the future scope MISSION-2.md names [2][8].
2. **Core RBAC is a pure function of the actor's roles.** The draft's Definition 1 gives USERS, ROLES, OPS and OBS, many-to-many UA and
   PA, SESSIONS, and functions such as CreateSession, AddActiveRole and CheckAccess [16]. With roles supplied by the caller, the core check is "does one of
the actor's roles hold (action, object)?" It reads no process state, which is what R-16 and G9 need to keep the role policy
orthogonal to the process's admissibility [8]. The model's sessions (active role subset) map to byoo's one call under one
bound identity; byoo needs no persistent session [2][8].
3. **MCP authorization applies to HTTP only.** It is optional; HTTP transports SHOULD follow it, and stdio implementations
SHOULD NOT and "instead retrieve credentials from the environment" [3]. The MCP server is an OAuth 2.1 resource server; it
MUST publish Protected Resource Metadata (RFC 9728), MUST validate that a token was issued for it as audience (RFC 8707),
MUST answer an invalid or expired token with 401; its error table lists 403 ("invalid scopes or insufficient permissions") as a MUST, and
the `insufficient_scope` challenge on a scope shortfall is a SHOULD [3]. The draft is a moving target; the page shows no date or
hash, and the version read is the one whose example protocol version is 2026-07-28 [3].
4. **What the spec gives byoo is the token, not roles.** The spec defines audience, scope and challenge handling (its 403 "insufficient permissions" concerns scopes, not a role claim) but says
nothing of roles or groups, and says the authorization server's implementation is out of scope [3]. The subject is whatever
the access token's `sub` is. OIDC Core defines `sub` as locally unique within its issuer, never reassigned, case-sensitive,
at most 255 ASCII characters; so a user is the pair (`iss`, `sub`), never `sub` alone [4].
5. **Standard claims for roles exist only as a profile.** OIDC Core's standard claims define no roles or groups claim;
unknown claims are ignored [4]. RFC 9068 (JWT profile for access tokens) requires `iss`, `exp`, `aud`, `sub`, `client_id`,
`iat`, `jti`; requires the resource server to check `typ` (`at+jwt`), `aud`, issuer and signature and to reject `alg: none`;
and says the authorization server SHOULD use `groups`, `roles` and `entitlements` (names registered in the JWT claims
registry, values as in RFC 7643) with no vocabulary defined for `roles` and `entitlements` [5]. In practice
provider-specific claims vary; RFC 9068's names are the only standard ones read here.
6. **SCIM 2.0 is the provisioning side.** User `roles` is multi-valued with no defined vocabulary; User `groups` is
read-only (membership changes go through the Group resource, whose `displayName` is required and whose `members` hold User
or Group references) [6]. SCIM is how an authority keeps assignments; a runtime check at byoo does not need to call it,
since the token's claims or the authority's answer carry the result.
7. **Libraries that do core RBAC.** Read from PyPI and project pages: **pycasbin** 1.43.0, Apache-2.0, one runtime
dependency (`simpleeval`), last release 10 May 2025, README says Python 3.9+; models are configured files (PERM metamodel)
and `enforce(sub, obj, act)` answers; it implements RBAC0 and RBAC1 (hierarchy by default, up to 10 levels), and constraints
are left to policy rows or the application [7][9]. **oso** 0.27.3, last release 13 Jan 2024, the legacy open-source library
is deprecated by its maker (support and critical fixes only), depends on `cffi` [10]. **cerbos** 0.16.1 (Oct 2026) is an SDK
to a separate service with a heavy gRPC and protobuf tree, so it is a policy server, not a library [11]. `rbac` 1.0 (GPL v3,
2012), `pyrbac` 0.4 (2015) and `py-abac` 0.4.1 (2020, attribute-based) are unmaintained or a different model [11]. Only
pycasbin is a recent-enough, permissive, in-process candidate (last release 2025-05-10, about 19 months before this record); its hierarchy default is more than core, and its model and policy files
add a second policy format.
8. **The first mission's bindings already do the authority-facing half.** `byoo_surface.layer.identity` holds `Claim(issuer,
subject, client, marked)` and operator `Binding`s keyed on (instance, issuer, subject) giving actor, role, allowed clients
and capabilities; `Bindings.bind` returns a bound identity or refuses with `surface:unbound`; "roles never come from the
token: the binding gives them" [12][13]. What the role may do is left to the base ([12]). Hosted, `oidc.Verifier` checks a
signed token (RS256/ES256 only, key id from the issuer's published key set, `iss`, `aud`, `exp`, non-empty `sub`) through
PyJWT and returns a verified claim [13]; a token hook is the drop-in seam (`TokenHook`: token in, `Verified` or None out)
[14]. A binding file is JSON; a test verifier and a test mark exist [12][14].
9. **The actor's credential over stdio and the command line.** Local form: `--actor`, then `BYOO_SURFACE_ACTOR` (MCP) or
`BYOO_ACTOR` (command line), claimed under issuer `local`; the command line with no binding file falls back to the
operating-system user in a default person-role binding; the docs say plainly that a local user can type another's name
[12][14][15]. This matches the MCP spec's stdio guidance (credentials from the environment) [3]. `BYOO_SURFACE_TOKEN` is the remote client's bearer token (cli/remote.py, mcp/sdk.py), not a local stdio credential, and no token file
exists in the code; a token file would be a possibility for a stronger local credential. The OS user and
environment are an assertion, not an authentication [14].
10. **Refusal types.** The first mission has one refusal for all identity failure (`surface:unbound`, plus the transport's
401) [12][13]. R-16 asks for three apart: not permitted to the role, credential not verified, authority unreachable. A key
set that cannot be fetched is already told apart inside the verifier (it keeps held keys, then refuses) but surfaces as a
401 [13].

## Where sources disagree or are thin

- NIST's primary core definitions (the 2000 and 2001 papers, INCITS 359 itself) were not read in full: the paper URL tried
returned 404 and the final 2004 standard is paywalled; findings 1 and 2 rest on NIST's December 2000 draft standard [16], the project page, the prior-art index and a
secondary summary [1][2][8]. A reviewer wanting the formal function names (CreateSession, CheckAccess) must read the
standard.
- The MCP authorization page is a draft and is revised often; it is silent on roles, so the role claim name is a deployment
choice. RFC 9068 recommends names but many providers use their own (not surveyed here; a candidate for D-4) [3][5].
- pycasbin's release is 19 months old at the date read; the page shows no recent release date beyond PyPI [7][9]. Its Python
floor differs between PyPI metadata (>=3.3) and README (3.9) [7][9]. Whether it is "maintained" is a judgement the sources
do not settle.
- Whether an authority is asked per call (introspection, a directory) or read from token claims is a design choice; neither
the MCP spec nor RFC 9068 requires one.

## What byoo takes, what it leaves

- **Takes.** The NIST core vocabulary as the role policy's contract: roles, permissions as (action, object) grants to roles,
user-to-role assignment held upstream, a per-call active role set. The role check as a pure function of the bound roles and
the declared role-process coupling, run beside the state check, each stubbed for the other. The first mission's seam: a
verified (issuer, subject) claim in, roles out, typed refusals; the token hook as the typed drop-in interface
(audience-checked per the MCP spec and RFC 9068). A file standing in for the authority for tests and local use; stdio
credentials from the environment, as the MCP spec directs.
- **Leaves.** Hierarchies, constraints, administration and attributes (future scope; pycasbin's default hierarchy and
policy-file formats). Any library for core RBAC, since the check is a set lookup; pycasbin stays an option only if a richer
policy arrives. SCIM calls at runtime, user stores, and authentication by byoo. A new claim vocabulary: roles' source is a
declared mapping (claims or groups to roles), not a byoo-defined claim.

## Feeds

- G9, R-16: the core model's terms and the three typed refusals; the check's independence from state (R-4).
- R-12: the library comparison (finding 7) for the "implemented directly or by a maintained library" decision.
- R-17: the authority and the role policy as swappable parts joined by a coupling policy.
- D-2's role-policy and authority-interface study: findings 3 to 6 and 8 to 10. D-4: the verifier and local credential
detail.

## Sources

1. https://csrc.nist.gov/projects/role-based-access-control (NIST RBAC project page, read 25 Dec 2026)
2. https://en.wikipedia.org/wiki/Role-based_access_control (secondary summary of INCITS 359-2004 levels, read 25 Dec 2026)
3. https://modelcontextprotocol.io/specification/draft/basic/authorization (draft, read 25 Dec 2026)
4. https://openid.net/specs/openid-connect-core-1_0.html (ID token and subject identifier sections; read 25 Dec 2026, first
part of page only)
5. https://www.rfc-editor.org/rfc/rfc9068.html (read 25 Dec 2026)
6. https://www.rfc-editor.org/rfc/rfc7643.html (SCIM core schema, 4.1.2 and 4.2, read 25 Dec 2026)
7. https://pypi.org/pypi/casbin/json (1.43.0, uploaded 2025-05-10, read 25 Dec 2026)
8. MISSION-2.md (G9, R-4, R-12, R-16, R-17, agent's defaults); MISSION-2-prior-art.md (RBAC row)
9. https://github.com/casbin/pycasbin and https://casbin.apache.org/docs/rbac/ (read 25 Dec 2026)
10. https://pypi.org/pypi/oso/json (0.27.3, 2024-01-13, deprecation notice)
11. https://pypi.org/pypi/{cerbos,rbac,pyrbac,py-abac}/json (read 25 Dec 2026)
12. packages/byoo-surface/src/byoo_surface/layer/identity.py
13. packages/byoo-surface/src/byoo_surface/mcp/oidc.py
14. packages/byoo-surface/src/byoo_surface/mcp/identity.py and mcp/settings.py
15. packages/byoo-surface/src/byoo_surface/cli/local.py
16. https://csrc.nist.gov/csrc/media/projects/role-based-access-control/documents/rbac-std-draft.pdf (NIST draft RBAC standard, Dec 2000; read by the unit's reviewer and by the acceptance review)
