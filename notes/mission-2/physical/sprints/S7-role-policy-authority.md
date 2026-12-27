# S7: How is the role policy realised, and what does the authority's identify fitting accept?

Two choices, two tables (S7a, S7b), one sprint. Checked on 27 Dec 2026.

## Question and why it is hard to undo

(a) Is the role check a pure function over the declared role-process coupling, or a maintained policy engine outside the core? (b) What does the identify fitting accept (a credential to verify, or a claim set already verified), where does credential verification live, and with which dependency, if any?

Hard to undo because (a) fixes the policy format every class declares its grants in, and (b) fixes the shape of the one port through which an identity provider could leak into every class and into the custodian's contract (K-3: the credential is never kept; mission R-16: byoo authenticates no one). A dependency added in the core is also an R-12 breach: the core has two runtime dependencies and the limit is two.

## Handed-on items closed

- `boundaries.md` section 6: the `identify` block and its ports `identify.credential`, `identify.actor`, `identify.verdict`; the store `authority_state` (the fitting's own state). The call: `authority_state` is the stand-in's file, read and never written by the core; a real authority keeps its own state outside byoo, so no byoo store is added (see PD-7).
- `boundaries.md` section 5: the identity fitting and K-1, K-3.
- WP13 D-3 (`notes/mission-2/architecture/trade-studies/role-policy-authority.md`), recommendation A: confirmed at the physical level (S7a), not re-scored on its criteria.

## Research reused

- RS7 (`notes/mission-2/research/RS7-rbac-authority.md`): findings 1, 2 (NIST core RBAC is a pure set lookup), 3 to 5 (MCP authorization is for HTTP; a token, not roles; `iss` plus `sub`; RFC 9068 names), 7 (libraries; pycasbin, oso, cerbos), 8 to 10 (first mission's seam; stdio credential; one refusal for all identity failure).
- WP13's trade study `role-policy-authority.md`: option A over B (library), C (roles from authority), D (first mission's seam). Not redone; S7a re-asks only the physical form of A against B and a policy server.
- Logical: `spec/logical/components.py` (`role_assignment`, `role_check`, `Custodian.identify`); LR-9 (the role check takes only the proposal, the roles and the positions).

New since RS7 (checked live): the MCP draft authorization page; the MCP Python SDK's token verifier seam; current PyJWT, Authlib and joserfc releases; pycasbin and cerbos releases.

## Candidates

**S7a, the role policy.**

| ID | Candidate | Concretely |
|---|---|---|
| direct | Build as is | The role check stays the set lookup it is in the logical build (`role_check`: any held role has a grant of the action at the case's stage or at every stage; about 15 lines), with `role_assignment` as the union of the class's mapping over the actor's claims. Core, no dependency. |
| pycasbin | Reuse a maintained engine, outside the core | pycasbin (`casbin`) 1.43.0, Apache-2.0, one runtime dependency (`simpleeval`), uploaded 2025-05-10 (about 19.5 months before this date), `requires_python >=3.3` on PyPI. An adapter extra translating the declared grants to its model and policy rows; source https://pypi.org/pypi/casbin/json. |
| policy_server | A policy server | cerbos SDK 0.16.1, Apache-2.0, uploaded 2026-10-12; a client to a separate Cerbos service (RS7 f7); source https://pypi.org/pypi/cerbos/json. |

**S7b, the identify fitting.**

| ID | Candidate | Concretely |
|---|---|---|
| claim_set_in | The fitting takes a verified claim set; the transport verifies | The identify fill's contract: a credential token goes to an authority callable that answers a verified claim set (`iss`, `sub`, claims or groups), "not verified" or "cannot be determined". In the MCP server the verification is done by the transport: the MCP Python SDK (`mcp` 2.4.1, MIT, 2026-12-23) defines a `TokenVerifier` protocol whose `verify_token` returns an `AccessToken` carrying `subject`, `client_id`, `scopes`, `expires_at`, `resource` and a `claims` dict that holds `iss` (read from `mcp/server/auth/provider.py` on `main`); the server is the resource server that checks the audience. The file stand-in implements the same callable for tests and local use. byoo ships no JWT code. Source https://github.com/modelcontextprotocol/python-sdk. |
| pyjwt_verifier | byoo ships a JWT verifier in an extra | The first mission's pattern: a verifier in an `auth` extra, PyJWT 2.15.1 (MIT, 2026-09-28, `>=3.9`; `cryptography` only with the `crypto` extra) checking signature, `iss`, `aud`, `exp` and `sub` against the issuer's published key set. Note `mcp` 2.4.1 already requires `pyjwt[crypto]>=2.10.1`, so the HTTP surface's tree holds it either way. Source https://pypi.org/pypi/pyjwt/json. |
| authlib_verifier | Same, with Authlib | Authlib 1.10.0 (BSD-3-Clause, 2026-12-21, `>=3.11`; requires `cryptography>=45.0.1` and `joserfc>=1.6.8`), or joserfc 1.8.0 (BSD-3-Clause, 2026-11-03) alone. Larger tree, not in `mcp`'s. Source https://pypi.org/pypi/authlib/json. |

## Criteria

**S7a.**

| ID | Criterion | Source | Weight |
|---|---|---|---|
| dependency | No dependency added in the core or in a mandatory extra | R-12; minimal-dependency rule | 30 |
| thin_core | Fewest lines of byoo code | MISSION-2 G8 (thin code); the 14,998-line cap | 15 |
| check_independence | The role check stays a pure function of the proposal, the roles and the positions; no policy row can carry a condition or read the actor | LR-9; R-4; R-16 | 20 |
| one_policy_format | The class declares its grants once, in the class's own declarations, with no second policy language | G2; F-B14 | 15 |
| headroom | A richer policy (hierarchies, constraints) can be added | G9, F-B38 (future scope) | 10 |
| maintained | The thing relied on is maintained and has users beyond us | architecture-practice, "reuse of stable tools" | 10 |

**S7b.**

| ID | Criterion | Source | Weight |
|---|---|---|---|
| no_authentication | byoo's code does not parse, verify or hold a credential | R-16, G9; floor; K-3 | 20 |
| no_core_dep | No core dependency added; any new one is in an extra | R-12 | 15 |
| three_refusals | The three refusals (not permitted to the role, credential not verified, authority unreachable) are told apart, the last as "cannot be determined" | R-16; LR-16 (verdict is the one identity output into decide) | 15 |
| swappable | Any authority swaps in with no change to a class; a file stands in for tests | R-10, R-17 | 15 |
| mcp_fit | Matches the MCP authorization spec: HTTP tokens checked for audience, 401 on invalid, stdio credentials from the environment | MCP authorization draft | 10 |
| thin_code | Fewest lines of byoo code | G8 | 10 |
| turnkey_http | An HTTP deployment works with byoo's own parts, with no recipe the adopter writes | MISSION-2 aim (usable package) | 15 |

## Scores

**S7a.**

| | direct | pycasbin | policy_server |
|---|---|---|---|
| dependency | 5: none | 3: one extra, one transitive dependency (`simpleeval`); core unchanged | 1: a service to run plus a gRPC and protobuf tree (RS7 f7) |
| thin_core | 5: the existing check, about 15 lines | 3: an adapter translating grants, roughly 40 lines | 2: a client adapter and a service deployment |
| check_independence | 5: pure by construction; the lookup is tested (LR-9) | 3: `enforce` is pure but model rows can carry conditions the role check must then forbid | 2: attributes and derived roles are part of its policy model; a remote call per check |
| one_policy_format | 5: grants live in the class declaration | 2: a model file and a policy file beside the declaration | 1: a separate policy language in a separate service |
| headroom | 2: hierarchies mean a new check behind the same interface | 5: RBAC1 by default, constraints in rows (RS7 f7) | 5: attributes, derived roles |
| maintained | 5: not applicable, no outside code | 3: last release about 19.5 months ago; the README floor (3.9) disagrees with PyPI (3.3) | 4: released 2026-10-12 |

**S7b.**

| | claim_set_in | pyjwt_verifier | authlib_verifier |
|---|---|---|---|
| no_authentication | 5: the transport verifies; byoo sees a verified claim set | 3: byoo's code verifies signatures and claims, though it keeps nothing | 3: as pyjwt_verifier |
| no_core_dep | 5: none | 4: in an extra; `mcp` already brings PyJWT into the HTTP tree | 3: an extra with a tree `mcp` does not already bring (Authlib, joserfc) |
| three_refusals | 4: the contract has the three outcomes; telling "cannot be determined" from "not verified" is each transport adapter's duty, so it relies on the adopter's adapter | 5: the verifier itself tells an unreachable key set from a bad token (first mission kept held keys, then refused; RS7 f10) | 5: as pyjwt_verifier |
| swappable | 5: the callable is the seam; file and SDK verifiers both fit | 4: swappable as a token hook, but byoo's verifier is the default people will lean on | 4: as pyjwt_verifier |
| mcp_fit | 4: the spec puts token validation and audience in the resource server, which is what the SDK's seam does; stdio takes the environment through the file stand-in | 5: audience, `iss`, `exp` checked by byoo itself | 4: as pyjwt_verifier, with the larger tree |
| thin_code | 5: the contract and the file stand-in, about 40 lines | 3: about 120 lines (the first mission's verifier was this size class) plus tests | 3: as pyjwt_verifier |
| turnkey_http | 2: the adopter wires a `TokenVerifier` to their issuer; byoo gives a recipe, not a verifier | 5: works with a key set URL | 4: works with a key set URL; Python 3.11 floor (byoo's is 3.12, so no clash) |

Totals are recomputed below.

## Robustness

Computed with the snippet at the end of this section (weights varied one at a time with the rest rescaled to keep the sum 100; random weights from a flat draw, 20,000 draws, seed 20261227; each cell shifted by -1, 0 or +1 with equal chance, clipped to 1..5, base weights, 20,000 draws).

**S7a.** direct holds by 165 points over the next candidate (470 against 305, out of 500). The only weight that flips it is headroom, from 42 (base 10): a richer policy wanted soon. Random weights: direct 19,876 of 20,000; cell shifts: direct 19,998. The choice is robust; it also confirms WP13's finding that the flip is headroom.

**S7b.** The margin is narrow (430 against 410). The winner flips to pyjwt_verifier if turnkey_http exceeds 20 (base 15), if mcp_fit exceeds 25 (base 10), if three_refusals exceeds 29 (base 15), or if no_authentication falls below 12 (base 20). Random weights: claim_set_in 12,835, pyjwt_verifier 7,165 of 20,000 (64% against 36%); cell shifts: claim_set_in 12,479, pyjwt_verifier 6,298, authlib_verifier 1,223. So the call depends on how much a turnkey HTTP deployment weighs against the floor that byoo authenticates no one. That is a judgement of the ACE's, flagged; the tie-break is the floor (it is a mission term, G9 and R-16, not a preference). Neither authlib_verifier nor policy_server comes near first.

The reversal is cheap either way: pyjwt_verifier is a verifier behind the same callable, added later as an `auth` extra with no change to a class or to the contract (swappable, S7b), so the choice reverses by adding a package, not by changing the core.

```python
import random
def tot(w,c): return {k:sum(w[x]*v[x] for x in w) for k,v in c.items()}
S={}
S['S7a']=({'dependency':30,'thin_core':15,'check_independence':20,'one_policy_format':15,'headroom':10,'maintained':10},
{'direct':{'dependency':5,'thin_core':5,'check_independence':5,'one_policy_format':5,'headroom':2,'maintained':5},
 'pycasbin':{'dependency':3,'thin_core':3,'check_independence':3,'one_policy_format':2,'headroom':5,'maintained':3},
 'policy_server':{'dependency':1,'thin_core':2,'check_independence':2,'one_policy_format':1,'headroom':5,'maintained':4}})
S['S7b']=({'no_authentication':20,'no_core_dep':15,'three_refusals':15,'swappable':15,'mcp_fit':10,'thin_code':10,'turnkey_http':15},
{'claim_set_in':{'no_authentication':5,'no_core_dep':5,'three_refusals':4,'swappable':5,'mcp_fit':4,'thin_code':5,'turnkey_http':2},
 'pyjwt_verifier':{'no_authentication':3,'no_core_dep':4,'three_refusals':5,'swappable':4,'mcp_fit':5,'thin_code':3,'turnkey_http':5},
 'authlib_verifier':{'no_authentication':3,'no_core_dep':3,'three_refusals':5,'swappable':4,'mcp_fit':4,'thin_code':3,'turnkey_http':4}})
for n,(w,c) in S.items():
    assert sum(w.values())==100
    t=tot(w,c); print(n,t,max(t,key=t.get))
    base=max(t,key=t.get)
    for k in w:
        flips=[x for x in range(0,101) if (lambda ww:(lambda tt:max(tt,key=tt.get)!=base)(tot(ww,c)))({**{j:w[j]*(100-x)/(100-w[k]) for j in w if j!=k},k:x})]
        print(' ',k,'flips at',(min(flips),max(flips)) if flips else None)
    random.seed(20261227);wins={};
    for _ in range(20000):
        r=[random.random() for _ in w];s=sum(r);ww={k:100*x/s for k,x in zip(w,r)};tt=tot(ww,c);m=max(tt,key=tt.get);wins[m]=wins.get(m,0)+1
    print(' random weights',wins)
    wins={}
    for _ in range(20000):
        cc={k:{x:min(5,max(1,v[x]+random.choice((-1,0,1)))) for x in w} for k,v in c.items()};tt=tot(w,cc);m=max(tt,key=tt.get);wins[m]=wins.get(m,0)+1
    print(' cell shifts',wins)
```

Output pasted from the run (the numbers in the yaml blocks are the inputs):

```
S7a {'direct': 470, 'pycasbin': 305, 'policy_server': 205} direct
  headroom flips at (42, 100)      (the other five weights: no flip)
  random weights {'direct': 19876, 'pycasbin': 112, 'policy_server': 12}
  cell shifts {'direct': 19998, 'pycasbin': 2}
S7b {'claim_set_in': 430, 'pyjwt_verifier': 410, 'authlib_verifier': 370} claim_set_in
  no_authentication flips at (0, 11)
  three_refusals flips at (30, 100)
  mcp_fit flips at (26, 100)
  turnkey_http flips at (21, 100)   (no_core_dep, swappable, thin_code: no flip)
  random weights {'claim_set_in': 12835, 'pyjwt_verifier': 7165}
  cell shifts {'pyjwt_verifier': 6298, 'claim_set_in': 12479, 'authlib_verifier': 1223}
```

(Flip ranges are one weight at a time with the others rescaled to sum 100.)

## Recommendation

**(a) direct.** The role check is the set lookup over the declared role-process coupling, in the core, with the claim-to-role mapping the class declares. No library; pycasbin is not added. It is the WP13 call carried to the physical level.

**(b) claim_set_in.** The identify fitting's contract takes a credential and answers a verified claim set, "not verified" or "cannot be determined"; the verification of a token is done by the transport (in MCP over HTTP, the SDK's `TokenVerifier`, whose `AccessToken` carries `subject` and `claims` with `iss`); a file implementing the same callable stands in for tests and local use, and for stdio the credential comes from the environment as the MCP spec directs. Role names come from the class's mapping, never from byoo's own claim vocabulary. A user is the pair (`iss`, `sub`). No dependency is added anywhere. Flagged: the margin over a byoo-shipped PyJWT verifier is narrow (see Robustness); it reverses by adding a verifier in an `auth` extra.

```yaml
sprint: S7a
weights: {dependency: 30, thin_core: 15, check_independence: 20, one_policy_format: 15, headroom: 10, maintained: 10}
candidates:
  direct: {dependency: 5, thin_core: 5, check_independence: 5, one_policy_format: 5, headroom: 2, maintained: 5}
  pycasbin: {dependency: 3, thin_core: 3, check_independence: 3, one_policy_format: 2, headroom: 5, maintained: 3}
  policy_server: {dependency: 1, thin_core: 2, check_independence: 2, one_policy_format: 1, headroom: 5, maintained: 4}
winner: direct
```

```yaml
sprint: S7b
weights: {no_authentication: 20, no_core_dep: 15, three_refusals: 15, swappable: 15, mcp_fit: 10, thin_code: 10, turnkey_http: 15}
candidates:
  claim_set_in: {no_authentication: 5, no_core_dep: 5, three_refusals: 4, swappable: 5, mcp_fit: 4, thin_code: 5, turnkey_http: 2}
  pyjwt_verifier: {no_authentication: 3, no_core_dep: 4, three_refusals: 5, swappable: 4, mcp_fit: 5, thin_code: 3, turnkey_http: 5}
  authlib_verifier: {no_authentication: 3, no_core_dep: 3, three_refusals: 5, swappable: 4, mcp_fit: 4, thin_code: 3, turnkey_http: 4}
winner: claim_set_in
```
