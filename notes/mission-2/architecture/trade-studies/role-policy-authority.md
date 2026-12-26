# Trade study: the role policy and the authority interface

| | |
|---|---|
| **Status** | WP13 unit U4, a record of deliverable D-3 (`work-packages/WP13-scope-of-work.md`; WP13 R-6, R-8). A recommendation for the ACE's call, logged in `work-packages/WP13-decisions.md` and held to the architecture review (M5). |
| **Level** | Logical. A physical option is named only where it is what is compared. |

## Question

What is the core role model, how does it relate to the role-based access control (RBAC) standard, what does the interface to the upstream identity and role authority carry, and how are the refusals typed?

- **Serves.** Mission G9 and R-16 (the role check is independent of the state check; credential checked with an upstream authority through a typed, drop-in interface; roles bound from the verified identity; byoo keeps no identities or assignments); mission R-4, R-5, R-12, R-17. In `functional.md`: F-B12, F-B14, F-B20, F-B36 to F-B38, F-C5, F-C7.
- **The terms of the question.** Core role model: the roles and the grants a class declares. Authority interface: credential in, verified identity (with claims or groups) or a typed refusal out, consulted like an oracle. Typed refusals: not permitted to the role; credential not verified; authority unreachable (cannot be determined). The role check never reads the process's inputs (stage, step, observed state, affordance, estimated change in V).
- **Granularity question (RS6, "where sources are thin"):** is a human's permission to an actor finer than core RBAC, and does it need to be in the core?
- **Hard to undo.** The authority interface is the one place an identity provider's shape could leak into every class and instance; the role vocabulary of a class is declared in every example.
- **Weighed against directions 55 to 57.** RS7 predates them. Its "takes" of the first mission's binding seam (RS7 f8, f9) are evidence of what a seam needs, not a constraint (direction 56); RS7 itself keeps hierarchies, constraints and administration out (direction 57's smallness agrees).
- **A richer role policy** (hierarchies, constraints, attributes, delegation) **is future scope** (mission G9; F-B38). It is named here and not designed.

### The NIST core model and byoo's terms (WP13 R-8, mission R-16)

RS7 records the core model as users, roles, permissions, operations, objects, sessions and two many-to-many assignments (RS7 f1, f2; its December 2000 draft was read by the acceptance review). The trace:

| NIST core RBAC term | In byoo | Held by |
|---|---|---|
| **Users** | The verified identity: issuer and subject together, never subject alone (RS7 f4) | The authority; byoo keeps none (F-B36) |
| **Roles** | The role policy's roles (F-C5) | The class |
| **Operations** | The process ontology's named actions | The class's process part |
| **Objects** | What an action is declared to write (F-C8, process-domain); the role policy never reads it | The class's couplings |
| **Permissions** | A grant of an action to a role. NIST's permission is an operation on an object; the object drops out because the role-process coupling grants by action (F-B14, F-C7), and what an action writes is the process-domain coupling's (F-C8), which the role check never reads | The role-process coupling (F-C7) |
| **User assignment** | The authority's claims or groups for the identity, mapped to roles by the class's declared mapping (mission Intent; G9) | The authority (membership), the role policy (mapping) |
| **Permission assignment** | The role-process coupling's grants | The class |
| **Sessions** | One call under one verified identity with the roles bound for it; no persistent session (RS7 f2). More than one active role per call is open (`functional.md` section 5, for WP14) | The base, per call |

### Granularity, answered

The core's grain is role to action. A human's permission to an agent actor is expressed upstream: the authority gives the agent's own verified identity a role, and the role policy sees only that. Anything finer (per case, per time, delegation, attributes) is future scope (mission G9, F-B38). RS6's source for the question is private, so the question's content is thin; no outside source was read (gap).

## Sources

- `notes/mission-2/research/RS7-rbac-authority.md`: findings 1 and 2 (NIST core model; role check is a pure function of roles), 3 to 6 (MCP authorization is HTTP only; the token, not roles; claims and groups; SCIM), 7 (libraries), 8 to 10 (the first mission's bindings; stdio credential; one refusal type for all identity failure); "Where sources disagree or are thin"; "What byoo takes".
- `notes/mission-2/research/RS6-mission-twin.md`: findings 2 and 6 (the check is byoo's, the grant is not; separation of duty is future scope) and "Granularity".
- `notes/mission-2/research/RS5-mcp-images.md`, finding 6 (credential over HTTP and over stdio); `concept-audit.md` CN-31 (identity bound to role, moved to the role policy and the authority binding).
- Outside sources as RS7 cites them: NIST RBAC project and December 2000 draft standard [1][16]; MCP authorization draft [3]; OIDC Core [4]; RFC 9068 [5]; SCIM [6]; pycasbin [7][9].

## Alternatives

| ID | Option | Concretely |
|---|---|---|
| A | **Build the check directly; the authority interface verifies and byoo maps** | Core RBAC as a set lookup of (role, action) over the role-process coupling. The authority interface: credential in; verified identity with claims or groups out, or a typed refusal. A declared mapping from claims or groups to roles. A file stands in for the authority in tests and local use (mission default). |
| B | **Reuse a maintained library for the check**, authority as A | pycasbin 1.43.0 (RS7 f7: Apache-2.0, one runtime dependency, last release 10 May 2025), outside the core, behind the same check interface. |
| C | **The authority returns roles**; no mapping in byoo | The interface answers "credential to identity and roles"; role names are the authority's. |
| D | **Reuse the first mission's seam as is**: byoo holds operator bindings | Bindings keyed on issuer and subject giving role; one refusal for all identity failure (RS7 f8, f10). |

## Criteria and weights

| ID | Criterion | Traces to | Weight |
|---|---|---|---|
| R1 | byoo keeps no identities or assignments; a verified identity is bound to roles | mission G9, R-16; F-B36 | 25 |
| R2 | The three refusals are told apart | mission R-5, R-16; F-B20 | 10 |
| R3 | Small core: fewest lines, no added dependency | mission G8, R-12; F-B40; direction 57 | 20 |
| R4 | The role check is independent of the state check, each stubbed for the other | mission R-4, R-16; F-B12, F-B14 | 10 |
| R5 | Traces to the NIST core terms with no extra concept | mission R-16; F-B38 | 10 |
| R6 | Any authority swaps in with no code change; no provider assumed | mission R-16, R-17; F-B3, F-B37; RS6 | 15 |
| R7 | Headroom: a richer policy can be added behind the same check interface | mission G9 (future scope) | 10 |

## Scores

| | A Build, map | B Library | C Roles from authority | D First mission's seam |
|---|---|---|---|---|
| R1 | 5: authority holds assignments (RS7 "Takes") | 5: as A | 3: byoo keeps nothing, but the mapping the mission gives the role policy (Intent) moves upstream | 1: byoo holds the bindings, against F-B36 |
| R2 | 5: verified, not verified, cannot be determined, as separate answers | 5: as A | 5: as A | 2: one refusal for all identity failure; an unreachable key set shows as 401 (f10) |
| R3 | 5: a set lookup (RS7 "Leaves") | 2: adds a library and a second policy format; hierarchy by default is above core (f7) | 5: less than A | 3: identity and verifier modules (f8) |
| R4 | 5: pure function of roles | 4: `enforce` is pure, but policy rows can carry conditions | 5 | 5 |
| R5 | 5: the table above | 4: implements RBAC0 and RBAC1 (f7), more than core | 3: user assignment and role mapping fall outside the role policy | 3: bindings merge user assignment with the class |
| R6 | 5: file stand-in; the token hook seam (f8) | 5: as A | 3: the class's role names must be the authority's | 3: tied to issuer and subject bindings |
| R7 | 3: a richer policy means a new check implementation behind the same interface | 5: hierarchy and constraints at hand | 2: the authority's roles cannot express constraints | 2 |
| **Total** | **4.80** | **4.20** | **3.70** | **2.50** |

## Robustness

- A leads B, C and D by 0.6 or more and holds under any single weight from 0 to 100, except R7: **if R7 (headroom) exceeds about 31 (base 10), B leads.** That is the flip point: it would mean a richer policy is wanted soon.
- One point off A on any single cell leaves A first; two points off R3 (to 3) leaves A at 4.4 against B's 4.2. Random weights (20,000 draws): A 82%, B 18%. Each score shifted by -1, 0 or +1 (independently and with equal chance per cell, clipped to 1 to 5; base weights; 20,000 draws, seed 20261226; a tie shares the draw): A 94%, B 6%.
- D fails R1 outright, a mission term (G9, R-16): its score is irrelevant to the call, but the reuse option is kept honest.

## Recommendation

**A: the core role model is NIST core RBAC as a set lookup of (role, action) over the role-process coupling; the authority is consulted through a typed, drop-in interface that returns a verified identity with claims or groups, or one of two typed refusals; the class's declared mapping turns claims or groups into roles; the role check runs beside the state check and never reads its inputs.** It sits behind two logical interfaces: the **authority interface** (credential in; verified identity, "not verified" or "cannot be determined" out) and the **role check** (roles and action in; permitted or "not permitted to the role" out). A file stands in for the authority in tests and local use. For the ACE's call.

**Problem-level item for the ACE.** A verified identity that maps to no role is not named by the mission's three refusals; the recommendation reads it as "not permitted to the role" and leaves the contract to WP14.

## Losing options and what would reopen them

- **B (library):** reopen when a richer policy becomes scope (hierarchies, constraints), or R7's weight passes about 31; pycasbin's maintenance (19 months since its release at the date RS7 read it) then needs a fresh look.
- **C (roles from authority):** reopen if an organisation's authority already issues roles named as the class's and wants no mapping; this can be an authority adapter outside the core, with no change to A.
- **D (first mission's seam):** reopen only if byoo is allowed to keep assignments, which mission G9 rules out.
- **Policy server options** (RS7 f7, cerbos): out of process; reopen only with a richer policy and a custodian that runs one.
