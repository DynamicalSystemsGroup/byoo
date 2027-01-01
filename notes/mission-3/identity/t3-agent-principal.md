# Trade T3: how an agent's principal reaches the role check

| | |
|---|---|
| **Status** | WP38's trade T3, a page of deliverable D-2 (`work-packages/WP38-scope-of-work.md`, G2; R-1, R-3, R-4, R-9), written by unit I4 under `work-packages/briefs/wp38-i4-brief.txt`; its trace is `work-packages/WP38-I4-trace.md`. Written on Fri 01 Jan 2027 from 12:43 (`TZ=America/New_York date`). A recommendation for the ACE; nothing here is adopted. No contract, `spec/` file or test is edited |
| **Read at** | `WP38-I4` at `e6909e1d8`, which holds I1's cases after their review; the contracts as merged in `notes/mission-2/architecture/contracts/`: C-B4 (Version 0.1), C-P5 (Version 0.2), C-B5 (Version 0.18), C-B3 (Version 0.10), C-B1 (Version 0.7) |
| **Level** | Logical: what reaches the role check and the record; the physical builds are named because they are what the custodian binds |

## Question

When an agent plays, how does its principal reach the role check: not at all, the agent playing as itself under a role the game declares; by the agent presenting its principal's credential; or by a delegation that carries both, the principal and the agent acting for it?

- **Serves.** C-B4 (Version 0.1): the actor is issuer and subject together (C-B4.3); each call asks the authority anew (C-B4.4); the roles are the declared roles the claims map to, and any one granting role allows (C-B4.5); claims are matched by name and no delegation is inferred (C-B4.7); any authority swaps in (C-B4.8). C-P5 (Version 0.2): the roles slot holds no identity and no delegation (C-P5.2, C-P5.5). C-B3 (Version 0.10): the bundle's actor field is the verified identity and the roles bound, never the credential. C-B1.15: each actuation carries the player it serves. C-B5.2 and C-B5.29: identification at entry, the credential dropped there. MISSION-3.md R-9 (the ledger records each move and by whom) and R-10 (the roles slot holds players' identity, or identity is inherited from the tools).
- **From I1** (`cases.md`, 4.6 and 4.5; section 5). An agent with its own identity, and an agent using its principal's credential, are handled as built; delegation, where the principal must reach the role check, is a gap sent here. A move made with the principal's credential records no agent. A holder presenting a credential whose subject is someone else (case 4.5) is sent here too.
- **From WP37** (`notes/mission-3/response-paths/synthesis.md`, section 1). The provisioned agent is declared in the game: its role in the roles slot, its grants and moves in the rules, its plays in the playbooks. Only its provisioning, running it and keeping it live, is the custodian's. Withdrawing its claim refuses its next move.
- **Not decided here.** The identity an actuation runs under (T4); several authorities, linking and stable subjects (T1); a delegated token revoked while a move waits (T2, with H16). Which agent a principal may use, and how many, is the principal's and the custodian's, outside the base.
- **Old table.** None: this trade is new. Mission 2's `role-policy-authority.md` and the design record's roles study (`notes/mission-3/design/trade-studies/roles.md`) chose the check itself; neither weighed an agent, and neither is reopened.

## Sources

Public documentation, read on Fri 01 Jan 2027 between 12:36 and 12:43 (`TZ=America/New_York date` after the last). Pages are unversioned unless a version is named. A-2 and A-6 are cited as I1 read them, not re-read.

| # | Source | What it shows, for this page |
|---|---|---|
| A-1 | IETF, [RFC 8693, OAuth 2.0 Token Exchange](https://www.rfc-editor.org/rfc/rfc8693) (I1's S-18) | 1.1: under impersonation A holds all of B's rights and cannot be told from B; under delegation A keeps its own identity and acts representing B. 2.1: the `subject_token` is the party the new token is for, the `actor_token` the acting party. 4.1: the `act` claim names the current actor; nested `act` claims are prior actors, informational only, and only the top-level claims and the current actor count for access decisions. 4.4: `may_act` names who may become the actor for the subject. Whether a composite token is issued is for the authorization server |
| A-2 | Model Context Protocol, [Authorization, revision 2025-06-18](https://modelcontextprotocol.io/specification/2025-06-18/basic/authorization) (I1's S-19) | A client acts for a resource owner with an access token issued for the server as audience; a server must not pass a received token through |
| A-3 | GitHub, [Authenticating with a GitHub App on behalf of a user](https://docs.github.com/en/apps/creating-github-apps/authenticating-with-a-github-app/authenticating-with-a-github-app-on-behalf-of-a-user) | Requests made with a user access token are attributed to the user, with the app shown beside; the app reaches only what the user can reach, what the app is permitted, and where it is installed; to be attributed to the app itself, it authenticates as an installation |
| A-4 | Kubernetes, [User impersonation](https://kubernetes.io/docs/reference/access-authn-authz/user-impersonation/) | A caller sends `Impersonate-User` headers; the server authenticates the caller, checks that it holds the `impersonate` verb for that user, then authorizes the request as the impersonated user; the audit event names both, `user` and `impersonatedUser` |
| A-5 | AWS IAM, [Monitor and control actions taken with assumed roles](https://docs.aws.amazon.com/IAM/latest/UserGuide/id_credentials_temp_control-access_monitor.html) | A source identity names the person or application behind a role session; once set it cannot change for the session, persists through role chaining, is present in each request and in CloudTrail, and may be required by a condition key |
| A-6 | W3C, [Verifiable Credentials Data Model v2.0](https://www.w3.org/TR/vc-data-model-2.0/), 1.2 (I1's S-16) | The holder is often, not always, the subject of a credential |

byoo's own: the glossary's *agent*, *principal*, *player*, *assistant* and *identity* (`docs/vocabulary/glossary.md`); `cases.md`; WP37's synthesis; the contracts as read.

## Alternatives

| Id | Option | Concretely |
|---|---|---|
| A | **The agent as its own player** (as built; WP37's shape) | The custodian provisions the agent an identity at the authority; the game declares its role, grants and moves. The actor is the agent's issuer and subject. The principal does not reach the check: it is known to the custodian, who provisioned the agent for it. The authority may return a claim naming the agent's principal, which the game maps or ignores (C-B4.7) |
| B | **The principal's credential** (as built; impersonation, A-1 1.1) | The agent presents a credential issued to its principal, or a token issued to the agent's client for that principal (A-2). The actor is the principal, with the principal's roles; the base cannot see that an agent made the move |
| C | **Delegated: the principal as actor, the agent as a claim** (RFC 8693's reading) | The agent exchanges its principal's token and its own at the custodian's token service for a token for the game as audience: subject the principal, `act` the agent. The service issues it only where `may_act` allows, and narrows its claims to the overlap of the principal's standing and what the agent is allowed (as A-3's user token is). The authority binding verifies it and returns the `act` party as a claim under a name it declares; the game may map that claim to a role of its own. The actor is the principal. **C's per-call form:** the agent authenticates as itself on each call and names its principal, and the authority checks both every time, as Kubernetes checks the caller and the impersonated user (A-4), so no token outlives a withdrawal |
| D | **Delegated: the agent as actor, the principal's standing as claims** | The same token, read the other way: the binding reports the `act` party as the verified identity's subject, and returns the principal's standing as claims under names it declares (as A-5's source identity rides beside a role session). The actor is the agent |
| E | **An acting party carried beside the actor** (a contract change) | C's token and check, and the verified identity gains an optional acting party, issuer and subject, which the bundle and each actuation carry beside the actor and which no check reads (A-1 4.1: informational; A-4: both named in the audit event) |

### Pros and cons

- **A, the agent as its own player.**
  - Pro: every clause as written; the agent's moves are attributed to it and admitted only under its declared role's grants, and withdrawing its claim refuses its next move (WP37's test form).
  - Pro: inside the game it is just a player, as the glossary asks; the game declares what the agent may do.
  - Con: the principal's bound is static, the game's grants to the agent's role and the custodian's provisioning; a principal whose own standing is withdrawn leaves the agent playing until the custodian withdraws the agent's claim too.
  - Con: whom the agent served is not in the record, only in the custodian's provisioning, unless the authority returns it as a claim and the game maps it.
- **B, the principal's credential.**
  - Pro: as built, and MCP's ordinary shape (A-2): the principal answers for every move, which the glossary's *principal* allows.
  - Con: the record names no agent (I1); the agent holds all of the principal's roles, so the principal cannot bound it below its own standing, nor withdraw it without withdrawing its own credential.
  - Con: a holder presenting another subject's credential (case 4.5) is granted that subject's roles unseen.
- **C, delegated, the principal as actor.**
  - Pro: both reach the check: the principal's standing through the token's narrowed claims, the agent through `may_act` at the token service and, where the game maps it, a role of its own; each call asks anew, so either's withdrawal refuses the next move once the token is renewed.
  - Pro: adopts RFC 8693 as written, with no contract change: the `act` party is one more claim, matched by name (C-B4.7), and the narrowing is the authority's, not inferred by the base.
  - Con: needs a token service in the custodian's binding; in the exchange form a token already issued lives to its expiry after a withdrawal (T2), which the per-call form avoids at a check of both on every call.
  - Con: the agent holds its principal's token to exchange it; that token's audience is the token service, and its use is bound by `may_act`.
  - Con: the agent reaches the record only as a role bound, its kind and not its identity, because the bundle carries the actor and the roles and no claim.
- **D, delegated, the agent as actor.**
  - Pro: the agent is attributed and the principal's standing bounds each move, as in C.
  - Con: it reads RFC 8693's subject backwards: the token is for the principal, and the binding reporting the `act` party as subject stretches C-B4.3's "the actor is the verified identity".
  - Con: the principal reaches the record only as a role bound, as the agent does in C.
- **E, an acting party carried.**
  - Pro: the fullest record: every event and actuation names who acted and for whom, as Kubernetes' audit does (A-4).
  - Con: changes the meaning of C-B4's interface, C-B4.3, the bundle's actor field and C-B1.15, all for his sight (R-15).
  - Con: the base then says in every event that an agent acted, where the glossary keeps it just *player* inside the game.

## Criteria and weights

| Id | Criterion | Traces to | Weight |
|---|---|---|---|
| 1 | **Attribution.** The record names who made the move and whom it served | MISSION-3.md R-9; C-B3's actor field; C-B1.15; glossary *principal* (answers for what it does) | 20 |
| 2 | **The principal bounds the agent.** The agent's moves stay within what its principal may do, and withdrawing either's standing refuses the next move | glossary *principal* (bounds what it may do); C-B4.4, C-B4.5; C-B5.2 | 20 |
| 3 | **Contracts as written.** No clause's meaning changes, and the base infers no delegation | C-B4.3, C-B4.7; C-P5.5; MISSION-3.md R-15 | 15 |
| 4 | **The slot open.** Any authority serves; no token service is required of a game that does not want one; what is bound is the custodian's declaration | C-B4.8; WP38 R-3; glossary *identity* | 15 |
| 5 | **Just a player inside the game.** The base does not tell an agent from a person; the game declares an agent's role where it wants one | glossary *player*, *agent*; WP37's synthesis; C-P5 | 10 |
| 6 | **Adopted, not invented.** Rests on a public standard or a mature tool's practice, at a small build for the custodian | MISSION-3-decisions, 31 Dec 2026, 19:33; A-1 to A-5 | 10 |
| 7 | **Holder and subject.** A credential presented by one party about another grants no roles unseen | C-B4.5; `cases.md` 4.5; A-6 | 10 |

The weights sum to 100. Criteria 1 and 2 carry the glossary's two duties of a principal; criterion 3 is held below them because a change is possible, at his sight.

## Scores

Scale 1 (poor) to 5 (good). Totals are weighted means.

| | A | B | C | D | E |
|---|---|---|---|---|---|
| 1 | 3: the agent is the actor; whom it served is outside the record, in the custodian's provisioning, unless a principal claim is mapped to a role | 1: every move is the principal's; no agent is recorded (I1) | 3: the principal is the actor; the agent appears only as a role bound where its claim is mapped, its kind and not its identity | 3: the agent is the actor; the principal appears only as a role bound | 5: both, on every event and actuation |
| 2 | 3: bound by the game's grants to the agent's role, static; the agent's claim withdrawn refuses its next move; the principal's withdrawal does not reach it | 2: exactly the principal's roles, never fewer; the agent cannot be withdrawn apart from the principal | 4: the token service issues under `may_act` and narrows the claims (A-3's overlap); either's withdrawal stops the next token; not 5, since in the exchange form an issued token lives to its expiry (T2); the per-call form would earn 5 | 4: as C | 4: as C |
| 3 | 5: as built | 5: as built | 5: the `act` party is a claim by name (C-B4.7); the narrowing is the authority's | 3: C-B4.3 holds only by the binding reporting the `act` party as the subject, against the token's own subject | 1: C-B4's interface, C-B4.3, the actor field and C-B1.15 change |
| 4 | 5: any authority that can verify the agent | 5: any authority | 4: a binding option; a game that wants it needs an authority with token exchange | 4: as C | 4: as C, with an optional field |
| 5 | 5: the agent is a player with a declared role | 5: the agent is invisible | 4: the agent shows only if the game maps its claim | 4: the principal's standing shows only as the game maps it | 2: every event marks an agent acting |
| 6 | 4: a provisioned workload identity, as A-3's installation token | 3: MCP's client token (A-2); a raw principal's credential in an agent's hands is a bearer risk | 5: RFC 8693 as written; A-3's overlap | 3: against RFC 8693's reading of the subject; A-5 is the nearest practice | 5: RFC 8693's `act`; A-4's audit; A-5's source identity |
| 7 | 5: the agent presents only its own credential | 1: the mechanism by which a holder takes a subject's roles | 4: the holder is named by `act` and admitted only where `may_act` allows | 4: as C | 5: holder and subject both named |
| **Total** | **4.10** | **3.00** | **4.05** | **3.55** | **3.75** |

## Robustness

Method: as the design record's studies (`notes/mission-3/design/README.md`, How to read a study), with `tests/scripts/trade_study_checks.py` (`breakpoints`, `draws`): Python `random`, seed 4; each weight swept from 0 to 100 with the others scaled in proportion, the leader's changes found in closed form; 20,000 draws of weights (`expovariate(1.0)` per criterion, normalised) and 20,000 of cell shifts (each score shifted by -1, 0 or +1, clipped to 1 to 5); totals to nine decimals, and a tie shares the draw.

A leads C by 0.05 at the base weights (4.10 against 4.05); E is third at 3.75, D 3.55, B 3.00.

| Criterion (base) | Flip point of the leader (A) |
|---|---|
| 1 (20) | above 31.91, E leads |
| 2 (20) | above 23.81, C leads |
| 3 (15) | below 6.85, E leads |
| 4 (15) | below 10.53, C leads |
| 5 (10) | below 5.26, C leads |
| 6 (10) | above 14.29, C leads |
| 7 (10) | below 5.26, C leads |

- **Random weights** (20,000 draws, seed 4): A 59.3%, B 0.0%, C 22.9%, D 0.0%, E 17.8%.
- **Cell shifts** (20,000 draws, seed 4; a tie shares the draw): A 38.5%, B 0.0%, C 45.2%, D 7.0%, E 9.3%.
- **The close call is A against C, and it is close.** A and C differ on five criteria, each by one point: C gains on 2 (the live bound) and 6 (the standard), A on 4, 5 and 7. One cell moved flips them: criterion 2 at 5, C's per-call form, puts C at 4.25, ahead of A; and the cell draws give C the larger share. What does not move: B, the principal's credential, leads in no sweep and no draw; D never leads on weights; E leads only where attribution weighs above 31.91 or contracts as written below 6.85.
- **What the pick asks of him does not depend on the close call.** A and C are both bindings under the contracts as written; neither needs text. Only E, which no sweep puts first at the base weights, would.

## Recommendation

**A and C, each a binding the custodian declares, with no contract change: the agent plays as its own player (A), as WP37 declared it, by default, a default resting on WP37 and on A being as built, not on the margin; and where a principal's standing must bound each move, the custodian binds a delegating authority (C), whose token names the principal as subject and the agent as actor, narrowed to the overlap, with the `act` party returned as a claim the game may map.** What each party declares:

- **The game** declares the agent's role, grants, moves and plays (WP37), and, under C, a role mapped from the agent's claim if it wants the agent's moves told apart; nothing else changes in the game, which is the same whatever binding fills it.
- **The custodian** provisions the agent an identity (A), or runs the token service with the agent's `may_act` for each principal (C), and keeps the record of which agent serves which principal, as the glossary's *principal* gives it. The custodian's guide gains these lines (for S).
- **The authority binding** declares the claim names it returns: under A, optionally, a claim naming the agent's principal; under C, the `act` party and the narrowed standing. It never returns a game's role (C-B4's interface).

**B stays possible, as built, and is named as the principal's risk.** A principal who gives an agent its own credential answers for every move, and the record names no agent (I1); a custodian may refuse to bind it, by giving agents identities of their own, but the base cannot tell.

**Cases left open.** Under A, whom the agent served, and under C, which agent acted, reach the record only as a role bound or in the custodian's records, not as an identity: E's reopen condition. A delegated token revoked before its expiry (T2). An agent's moves under C, actuated: the actuation carries the actor, the principal, and T4 decides whose identity acts. A chain of agents (nested `act`): prior actors are informational only (A-1 4.1), so a binding returns at most the current actor as a claim.

**Proposed text:** none. No pick changes a contract's meaning. One reading for S, not a change: C-B4.7's "nothing is inferred: no ... delegation" holds under C because the delegation is made by the authority and reaches the base as claims by name; the base infers nothing.

## Losing options and what would reopen them

- **C as the default, over A.** Reopen if the custodian's guide or an F run shows principals withdrawn while their agents play on (criterion 2), or if token exchange becomes the ordinary form of the authorities custodians bind (criterion 6 weighs above 14.29).
- **E, an acting party carried.** Reopen if a game or governance must read from the record alone which agent made a move for which principal, where a role bound is not enough (criterion 1 above 31.91). It would touch C-B4's interface, C-B4.3, C-B3's actor field and C-B1.15; text is drafted only then, with the nested `act` kept informational.
- **D, the agent as actor.** Reopen if a platform's delegated tokens name the agent as subject and the principal as a claim (as A-5's role session does), so that C's reading would be the stretch and D's the plain one.
- **B as a supported shape.** It stays as built; reopen as a refusal only if he wants the base to refuse a credential whose holder is not its subject, which no authority form can show the base (C-B4.8).
