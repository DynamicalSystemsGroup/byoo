# T1: several authorities, identity linking and stable subjects

| | |
|---|---|
| **Status** | WP38's trade T1, a page of deliverable D-2 (`work-packages/WP38-scope-of-work.md`, G2; R-1, R-3, R-4, R-9), written by unit I2 under `work-packages/briefs/wp38-i2-brief.txt`; its trace is `work-packages/WP38-I2-trace.md`. A recommendation for the ACE; nothing here is adopted. Written on Fri 01 Jan 2027 from 12:46 (`TZ=America/New_York date`) |
| **Input** | `notes/mission-3/identity/cases.md` (I1), whose verdict table sends to T1 the MCP audience rule, the per-call cost and a broker's issuer (case 4.1), stable subjects and the address in events (4.2), pairwise subjects, the SAML sign-in and the transient NameID (4.3), the account subject that survives rotation (4.4), the issuer of a self-vouching DID (4.5), a shared or per-call anonymous subject (4.7) and linking (4.8) |
| **Read at** | `dev` at `c650713f9`, through this unit's branch; the contracts as merged in `notes/mission-2/architecture/contracts/` (C-B4 at Version 0.1) |
| **Form** | The design record's (`notes/mission-3/design/trade-studies/`), with a pros and cons list for each option (the scope's default 2). Three questions share one page, each with its own criteria, scores and sweep |

Standards' and tools' names (OIDC, SAML, DID, Keycloak, Dex, MCP) are used only as their names; byoo's own things take the glossary's words (`docs/vocabulary/glossary.md`).

## Question

- **Q1, several authorities.** When one rig must take players from more than one provider (GitHub and an organisation's single sign-on, say), what stands in front of the base: one authority per rig, a binding that holds several authorities, or a broker (Keycloak, Dex)?
- **Q2, linking.** When one person reaches a rig through several identities, are they linked into one actor in the authority, in the game, or not at all?
- **Q3, stable subjects.** What value does the authority binding return as the subject: a provider's numeric or opaque subject, a pairwise subject, a handle or address, an open authority's pseudonym per player, or one shared subject?

- **Serves.** C-B4.3 (issuer and subject together), C-B4.4 (nothing kept; each call asks anew), C-B4.5 and C-B4.7 (roles from claims by name only), C-B4.8 (any authority swaps in), the interface's "which authority a rig binds is rig-level" and point 17 (the credential's transport, phase 3's); C-P5.2 (the roles slot keeps no identity); C-B5.2 (every operation identifies), C-B5.5 and C-B5.26 (held answers and move identities scoped to the actor); C-B3.1 and C-B1.15 (the actor travels on events and actuations). Mission R-10, R-11 (served through MCP), R-12, R-18; `MISSION-3-decisions.md`, 31 Dec 2026, 19:33 (adopt rather than invent).
- **Not decided here.** A claim withdrawn while a token lives, and whether a signature checked against cached keys "asks the authority anew" (C-B4.4): T2's. An agent's principal at the role check: T3's. Keeping two roles apart for one person: C-P5.5's future scope (cases 4.8).
- **Hard to undo.** The subject is in every event, block and move identity of the player's play (C-B3.1; C-B5.26). Changing the issuer or the subject after play begins makes every player a new actor (C-B4.3).
- **No model imposed (WP38 R-3).** The base keeps its one authority per rig and its mapping. Every pick below says what the authority binding, the custodian or the game declares; none is asked of every game.

## Sources

- **The cases' sources**, S-1 to S-20 in `cases.md` section 3, read there on Fri 01 Jan 2027 before 12:30, and cited here by their numbers: S-1 and S-2 (GitHub's durable id and reclaimable login), S-3 to S-6 (GitHub's OAuth sign-in, memberships and rate limit), S-8 (Dex's GitHub connector), S-9 (OIDC Core: sections 2, 5.7 and 8), S-10 (SAML), S-11 (Keycloak's brokering), S-19 (MCP authorization, revision 2025-06-18), S-20 (Privacy Pass).
- **Read for this page**, public documentation only, on Fri 01 Jan 2027 before 12:46 (the reading of `TZ=America/New_York date` taken after the last, 12:45):
  - T-1. MCP, [Security Best Practices](https://modelcontextprotocol.io/specification/2025-06-18/basic/security_best_practices) (served as latest, linking to revision 2025-11-25): token passthrough, where a server takes tokens not issued to it and passes them to a downstream API, is forbidden; its risks include bypassed rate limits and an audit trail that cannot tell clients apart; servers "MUST NOT accept any tokens that were not explicitly issued for the MCP server".
  - T-2. Dex, [Connectors](https://dexidp.io/docs/connectors/) (latest): fifteen connectors, among them GitHub, SAML 2.0, LDAP, OpenID Connect and Microsoft; SAML 2.0 without refresh tokens. The GitHub connector's page (S-8) adds that on a refresh Dex re-queries GitHub for the user's information.
  - T-3. Dex, [Custom scopes, claims and clients](https://dexidp.io/docs/configuration/custom-scopes-claims-clients/) (latest): the `federated:id` scope returns the connector's id and the user id the upstream provider assigned; a client may ask for a token whose audience is another, trusting client. Neither page read describes linking two upstream accounts.
  - T-4. Keycloak, [Server Administration Guide](https://www.keycloak.org/docs/latest/server_admin/index.html) (latest), the sections on integrating identity providers: the brokering overview (Keycloak issues its own token to the application, which does not see the outside provider's protocol); general configuration (sync mode: import updates a user's data at the first login only, force at each login); the first login flow (a user with the same email or username is asked to confirm the link, then verified by email or by re-authenticating); linking an existing user to a provider. The pairwise subject identifier mapper, a protocol mapper that replaces `sub` and stores a sector identifier URL; and, for a SAML provider, the Principal Type, which tracks a user by the Subject NameID or an attribute, the Subject NameID not allowed with the transient NameID format (read after the review, by 12:59).
  - T-5. The projects' public metadata, [api.github.com/repos/dexidp/dex](https://api.github.com/repos/dexidp/dex) and [api.github.com/repos/keycloak/keycloak](https://api.github.com/repos/keycloak/keycloak), with their latest releases: Dex, Apache-2.0, Go, v2.46.1 on 2026-10-21; Keycloak, Apache-2.0, Java, 26.8.4 on 2026-12-21.
- **Contracts read, not edited:** C-B4 (interface, C-B4.1 to C-B4.8, points 2 and 17, `bindings.md`); C-B5.2, C-B5.5, C-B5.26, C-B5.29 (`adapter.md`); C-P5.2, C-P5.5, C-P4.11 (`parts.md`). Past studies read: S4 (`notes/mission-3/design/trade-studies/roles.md`: own code for the check; Keycloak read as the custodian's tooling, not scored) and Mission 2's `role-policy-authority.md` (the authority verifies, byoo maps). No tool was installed or run, and no sign-in, account or credential was used.

## Alternatives

### Q1: several authorities

| Id | Option | Concretely |
|---|---|---|
| A | **One authority per rig**, bound direct | The rig binds one provider's verifier (an OIDC verifier, or the GitHub adapter over REST). Players of a second provider play in a second rig of the game |
| B | **A binding that holds several authorities** | The custodian's authority binding holds a verifier per provider, picks one by the credential's form or issuer, and returns that provider's issuer and subject; the base still sees one authority |
| C | **A broker** in front of the providers | Keycloak or Dex signs players in through each provider and issues its own tokens for the game as audience; the rig binds one OIDC verifier for the broker's issuer |

- **A.** Pros: nothing to run beyond one verifier; the issuer never changes. Cons: several providers means several rigs, with cases split between them; the SAML sign-in has nothing to turn it into per-call credentials (cases 4.3).
- **B.** Pros: each provider keeps its own issuer, so actors never change when a provider is added; each call reaches the provider itself, so claims are current. Cons: the custodian writes and keeps the dispatch, and each member's typing of refusals (GitHub's rate-limit 403 against a refusal, C-B4.2); a GitHub member breaks MCP's audience rule over HTTP (T-1).
- **C.** Pros: mature, adopted tools that take OIDC, OAuth 2.0, SAML and GitHub (S-11, T-2), with tokens issued for the game, which meets MCP's rule; the check is a signature, with no upstream call per game call. Cons: a service with a store for the custodian to run; the actor's issuer is the broker's, so putting one in after play began makes every player new (cases 4.1); claims are as fresh as the broker's last sign-in or refresh (T-2, T-4).

### Q2: linking one person's identities

| Id | Option | Concretely |
|---|---|---|
| N | **Not at all** (today) | Each identity is its own actor (C-B4.3's test form); the custodian may give both identities the claims the game maps |
| U | **In the authority** | The broker links an outside account to its own user (T-4), or a binding holding several authorities keeps a link table, and returns one issuer and subject for both |
| G | **In the game** | The game's world model holds a fact joining two actors, read by its rules |

- **N.** Pros: nothing is kept or joined; a person who keeps identities apart stays two players. Cons: a retry under the other identity is a new move (C-B5.26), and an answer held for one is not read by the other (C-B5.5).
- **U.** Pros: the base sees one actor, so move identities, held answers and attribution follow the person; Keycloak asks the person to confirm the link (T-4). Cons: the link is an identity store, the custodian's; a broker's link is lost with its store.
- **G.** Pros: the game sees and may reason about the link. Cons: the base still scopes by actor, so the fact changes no move identity or held answer; the mapping reads claims only (C-B4.7), so no role follows the link; the link is a fact, and so is in the ledger's events.

### Q3: the subject

| Id | Option | Concretely |
|---|---|---|
| O | **A public numeric or opaque subject** | The provider's durable value: GitHub's numeric id (S-1), an OIDC provider's public `sub` (S-9, section 2), a key registry's account (cases 4.4), a DID (cases 4.5). Handle and address are claims |
| P | **A pairwise subject** | One value per relying party or sector (S-9, section 8), with the custodian's sector spanning its rigs |
| H | **A handle or address** | The login, the username or the email address as the subject |
| Y | **A pseudonym per player** from an open authority | A guest token the custodian's open authority mints once per player, for anonymous play (cases 4.7) |
| X | **One shared subject** | Every player is one actor: the indistinguishable players of the glossary's *identity* |

- **O.** Pros: never reassigned; offered by every case's authority. Cons: the same value at every service, and GitHub's id resolves publicly to the profile (S-1's by-id endpoint).
- **P.** Pros: never reassigned, and tells nothing across services. Cons: only providers that offer it (GitHub offers none, S-3), unless a broker issues one (T-4's pairwise mapper); the value is keyed to the client's sector (S-9, 8.1: the redirect host, or a sector_identifier_uri the client registers), and under MCP over HTTP the client is the player's application, which registers itself, so one player on two applications, or one registered again under another host, is two actors.
- **H.** Pros: readable; every provider has one. Cons: a given-up login goes to another holder (S-2), an address may be reused (S-9, 5.7), taking the old player's actor, move identities and held answers; a personal value in every event (cases 4.2).
- **Y.** Pros: anonymous and distinct; never reassigned. Cons: lasts only while the player keeps the token; a per-call pseudonym is the limit, with which no move identity ever repeats.
- **X.** Pros: the simplest open authority; no personal value anywhere. Cons: players cannot be told apart, so move identities collide unless callers choose them at random, and an answer held under an identity goes to anyone presenting it (C-B5.26, C-B5.5; cases 4.7).

## Criteria and weights

Weights are points out of 100.

### Q1: several authorities

| Id | Criterion | Traces to | Weight |
|---|---|---|---|
| K1 | One rig takes several providers, the SAML sign-in among them | WP38 G1 (cases 4.3, 4.8); C-B4.8 | 20 |
| K2 | MCP's audience rule holds over HTTP: the credential is a token issued for the game, never passed through | R-11; point 17; S-19, T-1 | 15 |
| K3 | A claim withdrawn at the provider is refused at the next call | C-B4.4, C-B4.5; feeds T2 | 15 |
| K4 | No upstream call, and no provider rate limit, per game call | C-B5.2, C-B4.4; S-6 | 10 |
| K5 | One player stays one actor for the rig's life | C-B4.3; C-B5.5, C-B5.26; C-B3.1 | 15 |
| K6 | Adopted and light for the custodian: no own code, nothing extra to run | 19:33 (adopt rather than invent); R-18 | 15 |
| K7 | One person's identities can be linked outside the base | cases 4.8; C-B4.4, C-P5.2 | 10 |

### Q2: linking

| Id | Criterion | Traces to | Weight |
|---|---|---|---|
| L1 | Neither the base nor the roles slot holds a link | C-B4.4, C-P5.2; R-10 | 25 |
| L2 | Where one player is wanted, move identities and held answers follow the person | C-B5.26, C-B5.5 | 20 |
| L3 | A role the person holds reaches the move under either identity, with nothing inferred | C-B4.5, C-B4.7, C-P5.5 | 15 |
| L4 | Identities the person keeps apart stay apart; no link is written in events | C-B3.1; glossary *identity*; S-9, section 8 | 15 |
| L5 | The custodian or the game declares it; a game that wants two players keeps them | WP38 R-3; C-B4.8 | 15 |
| L6 | Adopted, with least upkeep | 19:33; R-18 | 10 |

### Q3: the subject

| Id | Criterion | Traces to | Weight |
|---|---|---|---|
| M1 | Names one holder and never passes to another within its issuer | C-B4.3; C-B5.5, C-B5.26; S-9, sections 2 and 5.7 | 30 |
| M2 | Lasts for as long as the game wants one player | C-B5.26 (a retry); C-B3.1 (attribution) | 20 |
| M3 | No personal value in events and blocks | C-B3.1, C-B1.15; `credentials.md` section 4 | 15 |
| M4 | Not correlated across other services | S-9, section 8; glossary *identity* | 10 |
| M5 | Handle and address still reach display and the mapping, as claims | C-B4.7; cases 4.1, 4.2 | 10 |
| M6 | Offered by the cases' authorities as they come | C-B4.8; WP38 G1 | 15 |

## Scores

Scale 1 (poor) to 5 (good). Totals are weighted means (maximum 5).

### Q1: several authorities

| | A | B | C |
|---|---|---|---|
| K1 | 2: a second provider is a second rig; SAML has no session holder (cases 4.3) | 3: any verifiers composed, but SAML still needs a session holder | 5: Keycloak brokers OIDC, OAuth 2.0 and SAML (S-11); Dex has GitHub, SAML 2.0, LDAP and OIDC connectors (T-2) |
| K2 | 3: holds when the one provider issues tokens for the game; GitHub's does not (cases 4.1) | 2: every member must; a GitHub member sending its token to `GET /user` is the passthrough T-1 forbids | 5: the broker issues tokens for the game (T-4; Dex's audience scope, T-3); upstream tokens stay with it |
| K3 | 4: a REST provider answers the present membership each call (S-4, S-5); a signed token is as fresh as its life | 4: as A, member by member | 2: the token carries claims as of sign-in; Keycloak updates them at each login under force, once under import (T-4); Dex at a refresh (S-8) |
| K4 | 3: GitHub over REST costs three reads a call, at most about 1,600 calls an hour (cases 4.1); an OIDC token costs none | 3: as A | 5: a signature checked against the broker's key set; no upstream call per game call |
| K5 | 5: one issuer, the provider's subject | 5: each member keeps its issuer; adding one changes no actor | 3: the issuer is the broker's, so a broker put in later makes every player new (cases 4.1); its subject lives in its store |
| K6 | 5: one verifier, nothing else to run | 2: own code for the dispatch, each member's refusal types (C-B4.2) and any link table | 3: adopted, Apache-2.0, current releases (T-5), but a service with a store to run, upgrade and secure |
| K7 | 1: one provider, nothing to link | 3: a link table the custodian writes into the binding | 4: Keycloak links with the person's confirmation (T-4); Dex's pages describe no linking (T-3) |
| **Total** | **3.35** | **3.15** | **3.85** |

### Q2: linking

| | N | U | G |
|---|---|---|---|
| L1 | 5: nothing to hold | 5: the link is in the broker's or binding's store, the custodian's (cases 4.8) | 2: the game holds identities as facts, beside R-10's roles slot and tools |
| L2 | 1: two actors; a retry under the other identity is a new move | 5: one actor | 1: the base scopes by actor; the fact changes nothing |
| L3 | 3: the custodian must give both identities the mapped claims | 5: one identity, one claim set | 2: the mapping reads claims only; a guard on the link is an attribute (C-P5.5) |
| L4 | 5: nothing joined | 3: joined in the custodian's store, with the person's confirmation (T-4) | 1: the link is a fact, so it is in the ledger's events |
| L5 | 4: the default; nothing declared | 4: the custodian's choice per rig; the game is unchanged | 3: each game that wants it writes its own |
| L6 | 5: nothing to keep | 3: adopted in Keycloak, own code in a binding | 2: link actions and rules in every such game |
| **Total** | **3.75** | **4.35** | **1.80** |

### Q3: the subject

| | O | P | H | Y | X |
|---|---|---|---|---|---|
| M1 | 5: never reassigned (S-9, section 2; S-1) | 5: as O (S-9, section 8) | 1: reclaimable login (S-2), reusable address (S-9, 5.7) | 5: minted once | 1: names every player |
| M2 | 5: durable | 3: within one client's sector only (S-9, 8.1); another application or host is a new actor | 3: a rename makes a new actor | 3: while the token is kept | 1: never one player |
| M3 | 3: opaque, but GitHub's id resolves to the profile (S-1) | 5: opaque and local | 1: an address in every event (cases 4.2) | 5: opaque | 5: nothing personal |
| M4 | 2: the same value at every service | 5: differs by sector | 1: the same everywhere | 5: local to the open authority | 5: nothing to correlate |
| M5 | 5: returned as claims | 5: as O | 4: it is the subject, and may also be a claim | 2: none, unless the open authority issues a display name | 1: none |
| M6 | 5: GitHub, OIDC, key registries, DIDs | 3: OIDC providers that offer it, or a broker (T-4); not GitHub (S-3) | 4: every provider has one | 2: only an open authority the custodian runs | 3: any open authority |
| **Total** | **4.40** | **4.30** | **2.15** | **3.85** | **2.30** |

### Before the review (at `1b7cfb28b`), kept: Q3's scores, with P's M2 at 5 ("within the sector, which the custodian sets across its rigs")

| | O | P | H | Y | X |
|---|---|---|---|---|---|
| M1 | 5 | 5 | 1 | 5 | 1 |
| M2 | 5 | 5 | 3 | 3 | 1 |
| M3 | 3 | 5 | 1 | 5 | 5 |
| M4 | 2 | 5 | 1 | 5 | 5 |
| M5 | 5 | 5 | 4 | 2 | 1 |
| M6 | 5 | 3 | 4 | 2 | 3 |
| **Total** | **4.40** | **4.70** | **2.15** | **3.85** | **2.30** |

## Robustness

Method, as in the design record's studies (`notes/mission-3/design/trade-studies/roles.md`), computed with `tests/scripts/trade_study_checks.py` (`breakpoints`, `draws`) and checked with its `number_problems` on each question (the trace has the command). Seed 4, the standard library's `random.Random(4)` fresh for each draw set. Single-weight sweeps: each weight runs across 0 to 100, the others scaled in proportion, and each crossing where the leader changes is found in closed form. Random weights: 20,000 draws, one `expovariate(1.0)` per criterion, normalised. Cell shifts: 20,000 draws, each score shifted by -1, 0 or +1, clipped to 1 to 5, at the base weights; a tie shares the draw.

### Q1: several authorities

C leads at 3.85, then A 3.35 and B 3.15.

| Criterion (base) | Flip point of the leader (C) |
|---|---|
| K1 (20) | below 4.00, A leads |
| K2 (15) | none |
| K3 (15) | above 32.00, A leads |
| K4 (10) | none |
| K5 (15) | above 32.00, A leads |
| K6 (15) | above 32.00, A leads |
| K7 (10) | none |

- **Random weights** (20,000 draws, seed 4): A 21.2%, B 5.9%, C 72.9%.
- **Cell shifts** (20,000 draws, seed 4): A 12.7%, B 5.3%, C 82.0%.
- **What the lead rests on.** K1: a rig with one provider (K1 near nothing) is A's, as it should be. Beyond that, C gives way to A only where one of freshness, a stable actor or the custodian's upkeep is weighted at more than twice its base. B never leads in a single sweep; it is the composite's own code (K6) that holds it down.

### Q2: linking

U leads at 4.35, then N 3.75 and G 1.80.

| Criterion (base) | Flip point of the leader (U) |
|---|---|
| L1 (25) | none |
| L2 (20) | below 5.88, N leads |
| L3 (15) | none |
| L4 (15) | above 34.62, N leads |
| L5 (15) | none |
| L6 (10) | above 30.77, N leads |

- **Random weights** (20,000 draws, seed 4): N 36.1%, U 63.9%, G 0.0%.
- **Cell shifts** (20,000 draws, seed 4): N 8.0%, U 92.0%, G 0.0%.
- **What the lead rests on.** L2 is scored where one player is wanted; where the game wants the identities as two players, L2 falls away and N leads (below 5.88). Keeping identities apart (L4) above 34.62 also gives N the lead. G leads nowhere.

### Q3: the subject

O leads at 4.40, then P 4.30, Y 3.85, X 2.30 and H 2.15. **Flipped from P by the review's F1**: P's M2 fell from 5 to 3 (OIDC Core 8.1); the table before it is kept under Scores.

| Criterion (base) | Flip point of the leader (O) |
|---|---|
| M1 (30) | none |
| M2 (20) | below 15.79, P leads |
| M3 (15) | above 19.05, P leads |
| M4 (10) | above 12.90, P leads |
| M5 (10) | none |
| M6 (15) | below 10.53, P leads |

- **Random weights** (20,000 draws, seed 4): O 41.9%, P 58.1%, H 0.0%, Y 0.0%, X 0.0%.
- **Cell shifts** (20,000 draws, seed 4): O 55.8%, P 40.4%, H 0.0%, Y 3.8%, X 0.0%.
- **What the lead rests on.** O and P share M1. P's privacy (M3, M4) does not make up for its shorter life (M2) and narrower offer (M6), though the close call shows in the weight draws, where P leads more often. Where the custodian fixes one sector for every client of its rigs, P's M2 is 5 again and P leads at 4.70, the table before the review. H and X lead under no weighting: both fail M1.

## Recommendation

**Q1: a broker (C), where the custodian puts several providers, a SAML sign-in, or MCP over HTTP behind one rig; the rig binds the broker as its one authority.** The contract's "which authority a rig binds is rig-level" stands: from the base's side a broker is one authority, an OIDC verifier for its issuer. The broker is the custodian's tooling (S4's placement of Keycloak), so the base gains no dependency (R-12, R-18). A rig with one provider keeps A, bound direct; that is what K1's flip point says. **Declared:** the custodian declares the broker and its connectors; the authority binding declares the broker's issuer; the game declares its mapping over the broker's claim names (C-B4.8). **Left open:** a claim withdrawn while a broker's token lives (T2); a rig that moves from a direct provider to a broker after play began, whose players all become new actors (C-B4.3), which no clause covers: a finding for S below.

**Q2: linking, when wanted, in the authority (U); not linking (N) stays the default.** The base and the game hold no link. A custodian who wants one person to be one player links in the broker (Keycloak, with the person's confirmation) or in its binding; with no link, two identities are two players, as built (cases 4.8). **Declared:** the custodian, per rig. **Left open:** a game that must keep two roles apart for one person (C-P5.5's future scope).

**Q3: a subject that is never reassigned, the provider's public durable subject (O), with a pairwise subject (P) where the custodian fixes the clients' sector; handles and addresses as claims.** A GitHub rig returns GitHub's numeric id; a broker can issue pairwise subjects in front of it under a sector the custodian fixes. **Declared:** the authority binding declares which value is the subject, whether public or pairwise, and the sector; the game declares nothing. A game of indistinguishable players may declare one shared subject (X) through an open authority, taking C-B5.26 and C-B5.5 as they then read (move identities chosen at random by callers, an answer going to whoever presents its identity; and a ledger slot declaring per-actor order (C-P4.11) would order every player by one counter, so such a game keeps it null); a game of anonymous but distinct players binds a pseudonym per player (Y). **Not met:** an authority that cannot know of reassignment, such as a custodian's own mail check keyed by address, whose opaque subject would pass with the address (cases 4.2); it is named in the proposed text's reach below.

### The cases' T1 gaps, answered

| Case (cases.md) | Gap sent to T1 | Answer |
|---|---|---|
| 4.1 GitHub | MCP's audience rule, the per-call cost, a broker's issuer | Over HTTP under MCP, a broker (Q1, K2, K4); over standard input and output, the GitHub adapter direct (A); the issuer is fixed when the rig is first bound, since changing it renews every actor |
| 4.2 Email | The address as subject; the address in events | A provider's subject, the address as a claim (Q3); a mail check keyed by address alone cannot meet the proposed C-B4.3 text (its reach, below); the custodian's guide says so |
| 4.3 SSO | Pairwise subjects; SAML; the transient NameID | Pairwise where the custodian fixes the sector (Q3); SAML through a broker (Q1), whose subject lasts only where it tracks the person by a persistent NameID or an identifying attribute; Keycloak refuses to track by a transient NameID (T-4, Principal Type) |
| 4.4 Public keys | The account subject across rotation | The registry's account as subject (O); the key chooses, not names (rotation itself is T2's) |
| 4.5 Trust over IP | The issuer of a self-vouching DID | The binding declares one constant issuer (the verifier's name or the DID method) and keeps it for the rig's life; the DID is the subject (O) |
| 4.7 Anonymous | A shared or per-call subject | A pseudonym per player (Y) keeps C-B5.26 and C-B5.5 whole; a shared subject (X) is a game's declared choice with the consequences above; a per-call subject is a pseudonym that lasts one call |
| 4.8 Several identities | Linking | In the authority, when wanted (Q2) |

### Proposed text, for his sight (R-15; WP38 R-4)

Q3's pick asks something of every authority binding that C-B4.3 does not yet say: that the subject is never reassigned. It is a change of meaning, so it is proposed, not made; S gathers it into `synthesis.md`.

- **Clause.** C-B4.3 (`notes/mission-2/architecture/contracts/bindings.md`, Version 0.1).
- **Today's text.** Invariant: "The actor is the verified identity: issuer and subject together, never the subject alone." Test form: "Two identities with one subject and two issuers: two actors, each bound to its own roles."
- **Proposed invariant.** "The actor is the verified identity: issuer and subject together, never the subject alone. A subject is never reassigned: once it names a holder, it never comes to name another in that holder's place within its issuer. A value that can pass to another holder, such as a handle or an address, is never the subject; it may be a claim. One subject shared by every player of a game whose players are indistinguishable names no single holder, and is no reassignment."
- **Proposed test form.** Today's, and: "The authority adapter's conformance suite: a stub provider whose holder gives up a handle that a second holder then takes returns two subjects, the first holder's unchanged; an adapter that returns the handle as the subject fails, as a reply of another shape does under C-B4.1; a stub open authority returning one subject for every credential passes, as one actor."
- **Its reach.** It binds the adapter, not the base, which cannot see a reassignment. An authority that cannot know of one (a mail check keyed by address) cannot meet it, which the custodian's guide should say.
- **Trace.** S-1, S-2; S-9, sections 2 and 5.7; cases 4.1, 4.2, 4.7; this page, Q3.

Q1 and Q2 change no contract's meaning: a broker is one authority, and a link in the authority is the authority's. They become lines for the custodian's guide in S, with Q3's choices the clause leaves to the binding: which value is the subject, public or pairwise, and its sector.

### Findings

- **A shared anonymous subject collides only where identities repeat.** C-B5.26's identity is the caller's to choose. Under one shared subject, identities chosen at random do not collide in practice; the held answer of C-B5.5 then goes to whoever presents the identity, which makes the identity a bearer value. This narrows I1's reading of case 4.7: the shared subject is a declarable choice for indistinguishable players, not a defect of the slot.
- **Changing the authority after play begins renews every actor.** Moving from a direct provider to a broker, or changing a binding's declared issuer or the value it returns as the subject (public to pairwise, a client's sector, Dex's useLoginAsID), makes each player a new actor under C-B4.3, with move identities and held answers left behind. No clause names this. It is for S: a line for the custodian's guide and the packet's identity item; no clause, since the base cannot see it.
- **MCP forbids the GitHub adapter over HTTP.** Sending a player's GitHub token to `GET /user` is the token passthrough MCP forbids (T-1); over HTTP a GitHub rig needs a broker, and over standard input and output the adapter is fine. This refines I1's reading of case 4.1 from the same source.

## Losing options and what would reopen them

- **A (one authority per rig).** It is the right arrangement for a rig with one provider (K1 below 4.00). Reopen as the recommendation for several providers if cases split across rigs become acceptable to the game, or if freshness (K3), a stable actor (K5) or the custodian's upkeep (K6) is weighted above 32.00.
- **B (a binding holding several authorities).** Reopen if an adopted library composes verifiers and types their refusals (K6 from 2 to 4 gives B 3.45, still behind C; with K2 at 4 as well, for providers that all issue tokens for the game, 3.75), or if T2 finds that claims must be current at each call, which only a direct reach gives; even then K3's weight above 32.00 hands the lead to A, not B, since B's own code still weighs on it.
- **N (no linking), as the recommendation.** It stays the default. Reopen as the only answer if a ruling says a link is an identity the custodian may not keep either, or if keeping identities apart is weighted above 34.62.
- **G (linking in the game).** Reopen only if the role mapping may read facts of the world model, a change to C-B4.7 and C-P5.5, which is future scope.
- **P (a pairwise subject).** Pick of the reading before the review, flipped by F1. Reopen if the custodian fixes one sector for every client (M2 at 5: P 4.70), or if M3 weighs above 19.05 or M4 above 12.90.
- **H (a handle or address).** Reopen only for a provider that guarantees its handles are never reassigned; none read does (S-2, S-9).
- **Y and X (a pseudonym per player; one shared subject).** Not losers for their games: they are the declarations for anonymous and for indistinguishable players. Reopen as the general pick never; both fail to distinguish or to last (M1, M2).
