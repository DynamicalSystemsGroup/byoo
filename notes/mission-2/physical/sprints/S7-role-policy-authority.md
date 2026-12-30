# S7: How is the role policy realised, and does byoo ship a credential verifier?

Two choices, two tables (S7a, S7b), one sprint. Package facts checked on 27 Dec 2026.

## Question and why it is hard to undo

(a) Is the role check a pure function over the declared role-process coupling, or a maintained policy engine outside the core? (b) The identify plugin's contract takes a credential and answers a verified claim set or a typed refusal (that part is common to every option below). The open choice is whether byoo ships a verifier that turns a token into a claim set, in an extra, or ships the contract and the file stand-in only and leaves the verifier to the adopter's transport.

Hard to undo because (a) fixes the policy format every class declares its grants in, and (b) fixes what byoo owns and must keep correct at the one port through which an identity provider could leak into every class (K-3: the credential is never kept; C-B4.4). A dependency added in the core would breach R-12 (two runtime dependencies today, and no new one but the MCP SDK).

Gate, not a score: byoo authenticates no one by itself (MISSION-2.md, "the authority interface" default). Every candidate passes it: a verifier checks a token the authority issued against the authority's published keys; the authority authenticates. Nothing here makes byoo keep an identity, a password or an assignment.

## Handed-on items closed

- `boundaries.md` section 6: the block `identify`, its ports `identify.credential`, `identify.actor`, `identify.verdict`, and the store `authority_state`. Call: `authority_state` and the file stand-in are owned by PD-7 alone (the PM's ruling R-B): the stand-in is a file read by the core and never written by it; PD-5 points here. A real authority keeps its own state outside byoo, so byoo adds no store.
- `boundaries.md` section 5: the identity plugin; K-1, K-3.
- WP13 D-3 (`notes/mission-2/architecture/trade-studies/role-policy-authority.md`, recommendation A): carried to the physical level by S7a.

## Research reused

- RS7 (`notes/mission-2/research/RS7-rbac-authority.md`): f1, f2 (NIST core RBAC is a set lookup), f3 to f5 (MCP authorization is HTTP only; a token, not roles; `iss` plus `sub`; RFC 9068), f7 (libraries), f8 to f10 (the first mission's seam; the stdio credential and its caution: a local user can type another's name; one refusal for all identity failure).
- WP13's study `role-policy-authority.md`: A over B, C, D. Not redone.
- Logical: `spec/logical/components.py` (`role_assignment`, `role_check`: 29 lines together; `Custodian.identify`); LR-9; C-B4.6 (a verified identity that maps to no role is "not permitted to the role", settled, not left to WP14).

New since RS7, checked live: the MCP authorization page (the version showing example protocol version 2026-07-28, live and marked latest); the MCP Python SDK's auth provider and settings; PyJWT, Authlib, joserfc, pycasbin, cerbos on PyPI.

## Candidates

**S7a, the role policy.**

| ID | Candidate | Concretely |
|---|---|---|
| direct | Build | The set lookup as in the logical build (`role_check`), with `role_assignment` as the union of the class's declared claim-to-role mapping over the actor's claims. Core, no dependency. |
| pycasbin | Reuse a maintained engine, outside the core | pycasbin 2.8.0 (PyPI name `pycasbin`, the current one; `casbin` is the stale name), Apache-2.0, uploaded 2026-02-02, `requires_python >=3.8` (README 3.9), dependencies `simpleeval>=1.0.3` and `wcmatch>=10.1`; eight releases from 2.3.0 (2025-10-04) to 2.8.0 (2026-02-02), none since. An adapter would translate the declared grants to its model and policy rows. https://pypi.org/pypi/pycasbin/json |
| policy_server | A policy server | cerbos SDK 0.16.1, Apache-2.0, 2026-10-12: a client to a separate Cerbos service (RS7 f7). https://pypi.org/pypi/cerbos/json |

**S7b, does byoo ship a verifier?** The contract (credential in; a verified claim set with issuer, subject and claims, or "credential not verified", or "authority unreachable", read by the resolution as `cannot_be_determined`) and the file stand-in are core in every option.

| ID | Candidate | Concretely |
|---|---|---|
| contract_only | Ship no verifier | The adopter supplies the transport's verifier. In the MCP server that is the SDK's `TokenVerifier`: a Protocol, `verify_token(token) -> AccessToken or None` (`mcp` 2.4.1, MIT, 2026-12-23; `src/mcp/server/auth/provider.py`). The SDK ships no JWT verifier of its own. byoo's adapter wraps whatever the adopter plugs in. |
| pyjwt_verifier | Carry the first mission's verifier into an `auth` extra | `packages/byoo-surface/src/byoo_surface/mcp/oidc.py` (469 physical lines, 343 code lines; tested by `tests/surface/test_oidc.py`, `test_oidc_label_pins.py`, `test_oidc_review.py`) checks signature (RS256 and ES256 only), key id against the issuer's key set, `iss`, `aud`, `exp` and a non-empty `sub` through PyJWT 2.15.1 (MIT, 2026-09-28, `>=3.9`; `cryptography` via the `crypto` extra). `mcp` 2.4.1 already requires `pyjwt[crypto]>=2.10.1`. **The real carry is more than a move:** it imports `byoo_surface.layer.identity.Claim` (line 73) and `mcp.identity.Verified` (both retired: `layer/identity.py` keeps assignments, against F-B36), `byoo_surface.forms` (1,983 lines) only for `forms.shown` (line 151), and pydantic (`AnyHttpUrl`, `ValidationError`; in the `mcp` tree, and listed in the extra); it extracts no group or role claims (its `Claim` is issuer, subject, client, marked, and "roles never come from the token"), while the role assignment maps claims or groups, so group extraction (a configured claim name, shape validation as a list of strings, size bounds) is new; its test identity `MARKER_CLAIM` loses its consumer; and it is deliberately non-blocking (an unknown key id during a refresh is refused at once; held keys verify through a grace period while the issuer is down), so the key set counts as unreachable only when no keys were ever fetched, or when held keys are past TTL plus grace and the refresh fails; that definition and a typed `AuthorityUnreachable` are new. Under ruling R-K its lines count under R-12 (`src/byoo` is already 15,029 lines against 14,998). https://pypi.org/pypi/pyjwt/json |
| authlib_verifier | A new verifier on Authlib | Authlib 1.10.0 (BSD-3-Clause, 2026-12-21, `>=3.11`; needs `cryptography>=45.0.1` and `joserfc>=1.6.8`), or joserfc 1.8.0 (BSD-3-Clause, 2026-11-03) alone. A rewrite and a tree `mcp` does not bring. https://pypi.org/pypi/authlib/json |

## Criteria

**S7a.**

| ID | Criterion | Source | Weight |
|---|---|---|---|
| dependency | No dependency added in the core or in a mandatory extra | R-12; minimal-dependency rule | 30 |
| thin_core | Fewest lines of byoo code | MISSION-2.md R-12 (core line count) | 15 |
| check_independence | The check stays a pure function of the proposal, the roles and the positions; no policy row can carry a condition or read the actor | LR-9; R-4; R-16 | 20 |
| one_policy_format | Grants are declared once, in the class, with no second policy language | F-B14; the minimal-dependency rule | 15 |
| headroom | A richer policy (hierarchies, constraints) can be added | G9, F-B38 (future scope) | 10 |
| maintained | The thing relied on is maintained and has users beyond us (neutral 3 where nothing outside is relied on) | architecture-practice, "reuse of stable tools" | 10 |

**S7b.** (The no-authentication floor is the gate above, not a criterion.)

| ID | Criterion | Source | Weight |
|---|---|---|---|
| no_core_dep | No core dependency added; any new one is in an extra | R-12 | 20 |
| three_refusals | The three refusals (not permitted to the role, credential not verified, authority unreachable) are told apart, each typed and logged | R-16; C-B4.2 (unreachable never reported as not verified); C-B5.2 | 20 |
| swappable | Any authority and verifier swap in with no change to a class; a file stands in for tests | R-10, R-17 | 15 |
| mcp_fit | Matches the MCP authorization spec: audience checked, 401 on invalid, stdio credential from the environment | MCP authorization page | 10 |
| thin_code | Fewest lines byoo must own and keep correct | MISSION-2.md R-12 | 15 |
| turnkey_http | An HTTP deployment works with byoo's own parts, no recipe the adopter writes | the mission's aim: a usable package | 20 |

## Scores

**S7a.**

| | direct | pycasbin | policy_server |
|---|---|---|---|
| dependency | 5: none | 3: an extra, two transitive dependencies (`simpleeval`, `wcmatch`); core unchanged | 1: a service to run plus a gRPC and protobuf tree (RS7 f7) |
| thin_core | 5: the existing check, 29 lines with the mapping | 3: an adapter translating grants, about 40 lines | 2: a client adapter and a deployment |
| check_independence | 5: pure by construction (LR-9) | 3: `enforce` is pure but model rows can carry conditions the check must then forbid | 2: attributes and derived roles belong to its model; a remote call per check |
| one_policy_format | 5: grants live in the class declaration | 2: a model file and policy rows beside the declaration | 1: a separate policy language in a separate service |
| headroom | 2: hierarchies mean a new check behind the same interface | 5: RBAC1 by default, constraints in rows (RS7 f7) | 5: attributes, derived roles |
| maintained | 3: neutral, nothing outside is relied on | 3: eight releases from 2025-10-04 to 2026-02-02 and none in the 11 months since (3 to 4; scored 3, flips nothing), Apache-2.0 | 4: released 2026-10-12 |

**S7b.**

| | contract_only | pyjwt_verifier | authlib_verifier |
|---|---|---|---|
| no_core_dep | 5: none | 4: an extra; `mcp` already brings PyJWT into the HTTP tree | 3: an extra with a tree `mcp` does not bring |
| three_refusals | 3: a bad or failed token is typed by the surface's wrapper and logged in the diagnostic log (not the trail); telling an unreachable authority from a bad token depends wholly on the adopter's verifier raising the typed error; an absent token never reaches a handler and is a bare 401 outside the trail (a gap, PD-7) | 3: `oidc.Verifier` returns a claim or none, and its unreachable case is narrow (defined above) and surfaces as 401 (RS7 f10); typing it is new work; absence is the same bare 401 | 3: as pyjwt_verifier, and written new |
| swappable | 5: the callable is the seam | 4: swappable as the same callable, though the shipped verifier is what adopters lean on | 4: as pyjwt_verifier |
| mcp_fit | 5: the surface sets `validate_token_resource=True` and `resource_server_url` for every option (PD-7) and the verifier populates `AccessToken.resource`, so the SDK checks the audience | 5: the verifier checks `aud`, `iss`, `exp` itself and populates `resource` | 4: as pyjwt_verifier, with a larger tree |
| thin_code | 5: the contract and stand-in, about 100 core lines, nothing else owned | 2: 343 code lines to rework (imports, group extraction, typed unreachable, tests re-pointed) and keep correct, counted under R-12 | 2: the same size, new, with no tests |
| turnkey_http | 2: the adopter writes and tests a verifier; byoo gives a recipe | 4: a key set URL is enough once the carry work above is done | 4: a key set URL once written; Python floor 3.11 is below byoo's 3.12 |

## Robustness

Recomputed by the snippet below (weights varied one at a time with the rest rescaled to sum 100; random weights from a flat draw; each cell shifted by -1, 0 or +1 with equal chance, clipped 1 to 5, base weights; 20,000 draws, seed 20261227).

**S7a.** direct 450, pycasbin 305, policy_server 205. direct holds under every single weight except headroom from about 39 (base 10; the first integer weight that flips is 40) and maintained from 74 (base 10). Random weights: direct 19,469 of 20,000; cell shifts: direct 19,977. Robust. (direct's `maintained` is a neutral 3, not a free 5.)

**S7b.** contract_only 400, pyjwt_verifier 360, authlib_verifier 330. After review the earlier near-tie (395 to 390 for the verifier) reversed: contract_only's `mcp_fit` is 5 (the surface sets the audience check for every option), and the carry's real cost (imports, group extraction, a defined unreachable case) lowers pyjwt_verifier's `thin_code` to 2 and `turnkey_http` to 4. The winner flips to pyjwt_verifier only if turnkey_http weighs 34 or more (base 20) or thin_code weighs 1 or less (base 15); no other single weight flips it. Random weights: contract_only 18,127 of 20,000; cell shifts: contract_only 13,362, pyjwt_verifier 5,117, authlib_verifier 1,521. (An earlier printout line "three_refusals flips at (100, 100)" was vacuous, one criterion alone at weight 100; it no longer appears.) The margin of 40 is moderate, not large.

```python
import random


def tot(w, c):
    return {k: sum(w[x] * v[x] for x in w) for k, v in c.items()}


S = {}
S["S7a"] = (
    {
        "dependency": 30,
        "thin_core": 15,
        "check_independence": 20,
        "one_policy_format": 15,
        "headroom": 10,
        "maintained": 10,
    },
    {
        "direct": {
            "dependency": 5,
            "thin_core": 5,
            "check_independence": 5,
            "one_policy_format": 5,
            "headroom": 2,
            "maintained": 3,
        },
        "pycasbin": {
            "dependency": 3,
            "thin_core": 3,
            "check_independence": 3,
            "one_policy_format": 2,
            "headroom": 5,
            "maintained": 3,
        },
        "policy_server": {
            "dependency": 1,
            "thin_core": 2,
            "check_independence": 2,
            "one_policy_format": 1,
            "headroom": 5,
            "maintained": 4,
        },
    },
)
S["S7b"] = (
    {
        "no_core_dep": 20,
        "three_refusals": 20,
        "swappable": 15,
        "mcp_fit": 10,
        "thin_code": 15,
        "turnkey_http": 20,
    },
    {
        "contract_only": {
            "no_core_dep": 5,
            "three_refusals": 3,
            "swappable": 5,
            "mcp_fit": 5,
            "thin_code": 5,
            "turnkey_http": 2,
        },
        "pyjwt_verifier": {
            "no_core_dep": 4,
            "three_refusals": 3,
            "swappable": 4,
            "mcp_fit": 5,
            "thin_code": 2,
            "turnkey_http": 4,
        },
        "authlib_verifier": {
            "no_core_dep": 3,
            "three_refusals": 3,
            "swappable": 4,
            "mcp_fit": 4,
            "thin_code": 2,
            "turnkey_http": 4,
        },
    },
)
for n, (w, c) in S.items():
    assert sum(w.values()) == 100
    t = tot(w, c)
    print(n, t, max(t, key=t.get))
    base = max(t, key=t.get)
    for k in w:
        flips = [
            x
            for x in range(0, 101)
            if (lambda ww: (lambda tt: max(tt, key=tt.get) != base)(tot(ww, c)))(
                {**{j: w[j] * (100 - x) / (100 - w[k]) for j in w if j != k}, k: x}
            )
        ]
        print(" ", k, "flips at", (min(flips), max(flips)) if flips else None)
    random.seed(20261227)
    wins = {}
    for _ in range(20000):
        r = [random.random() for _ in w]
        s = sum(r)
        ww = {k: 100 * x / s for k, x in zip(w, r)}
        tt = tot(ww, c)
        m = max(tt, key=tt.get)
        wins[m] = wins.get(m, 0) + 1
    print(" random weights", wins)
    wins = {}
    for _ in range(20000):
        cc = {
            k: {x: min(5, max(1, v[x] + random.choice((-1, 0, 1)))) for x in w}
            for k, v in c.items()
        }
        tt = tot(w, cc)
        m = max(tt, key=tt.get)
        wins[m] = wins.get(m, 0) + 1
    print(" cell shifts", wins)
```

Output of that run (pasted):

```
S7a {'direct': 450, 'pycasbin': 305, 'policy_server': 205} direct
  dependency flips at None
  thin_core flips at None
  check_independence flips at None
  one_policy_format flips at None
  headroom flips at (40, 100)
  maintained flips at (74, 100)
 random weights {'direct': 19469, 'pycasbin': 480, 'policy_server': 51}
 cell shifts {'direct': 19977, 'pycasbin': 23}
S7b {'contract_only': 400, 'pyjwt_verifier': 360, 'authlib_verifier': 330} contract_only
  no_core_dep flips at None
  three_refusals flips at None
  swappable flips at None
  mcp_fit flips at None
  thin_code flips at (0, 1)
  turnkey_http flips at (34, 100)
 random weights {'contract_only': 18127, 'pyjwt_verifier': 1873}
 cell shifts {'contract_only': 13362, 'pyjwt_verifier': 5117, 'authlib_verifier': 1521}
```

## Recommendation

**(a) direct.** The role check is the set lookup over the declared role-process coupling, in the core. A verified identity that maps to no role is "not permitted to the role" (C-B4.6). pycasbin is not added.

**(b) contract_only, now.** The contract and the file stand-in are core, the surface wraps the adopter's transport verifier, and byoo ships no verifier yet. Carrying `oidc.py` into an `auth` extra is a later work item, scoped when the real carry (imports retired, group extraction added, a typed unreachable case, tests re-pointed, lines counted under R-12) is priced; the table puts it second at 360, and a turnkey weight of 34 or more would bring it first. Whether a usable package needs it is a mission-aim call for the ACE and is not in the table.

```yaml
sprint: S7a
weights: {dependency: 30, thin_core: 15, check_independence: 20, one_policy_format: 15, headroom: 10, maintained: 10}
candidates:
  direct: {dependency: 5, thin_core: 5, check_independence: 5, one_policy_format: 5, headroom: 2, maintained: 3}
  pycasbin: {dependency: 3, thin_core: 3, check_independence: 3, one_policy_format: 2, headroom: 5, maintained: 3}
  policy_server: {dependency: 1, thin_core: 2, check_independence: 2, one_policy_format: 1, headroom: 5, maintained: 4}
winner: direct
```

```yaml
sprint: S7b
weights: {no_core_dep: 20, three_refusals: 20, swappable: 15, mcp_fit: 10, thin_code: 15, turnkey_http: 20}
candidates:
  contract_only: {no_core_dep: 5, three_refusals: 3, swappable: 5, mcp_fit: 5, thin_code: 5, turnkey_http: 2}
  pyjwt_verifier: {no_core_dep: 4, three_refusals: 3, swappable: 4, mcp_fit: 5, thin_code: 2, turnkey_http: 4}
  authlib_verifier: {no_core_dep: 3, three_refusals: 3, swappable: 4, mcp_fit: 4, thin_code: 2, turnkey_http: 4}
winner: contract_only
```
