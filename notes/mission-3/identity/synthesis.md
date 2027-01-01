# The identity slot: the synthesis (D-4)

| | |
|---|---|
| **Status** | WP38's deliverable D-4 (`work-packages/WP38-scope-of-work.md`, G4; R-3, R-4, R-9), written by unit S under `work-packages/briefs/wp38-s-brief.txt`; its trace is `work-packages/WP38-S-trace.md`. A recommendation for the ACE; nothing here is adopted, and no pick is changed. Written on Fri 01 Jan 2027 from 13:21 (`TZ=America/New_York date`). No contract, `spec/` file, test or glossary entry is edited; a change of meaning is proposed text only, for the chief engineer's sight (R-15) |
| **Reads** | The cases (`cases.md`, I1), the trades as merged after their reviews (`t1-authorities.md`, I2; `t1b-authority-change.md`, I2b; `t2-evidence.md`, I3; `t3-agent-principal.md`, I4; `t4-actuation.md`, I4 and I4b), and `work-packages/WP38-decisions.md`, every row to 13:17. The stubs (`proofs/README.md`, I5) are not yet merged; section 4 waits for them |
| **Read at** | Branch `WP38-S`, cut from gate pm15-22 at `d9363b796`, which holds I1 to I4b; the contracts as merged in `notes/mission-2/architecture/contracts/` |

For byoo's own things the page uses the glossary's words (`docs/vocabulary/glossary.md`). Standards' and tools' names (OIDC, SAML, DID, MCP, Keycloak, Dex) are used only as their names.

**In one paragraph.** The identity slot takes every likely case without a contract change: two of the eight cases are handled as built and six by a binding the custodian provides, and every gap went to a trade (`cases.md`, section 5). Of the ten picks, eight need no text. One asks something of every authority binding that C-B4.3 does not yet say: that a subject is never reassigned (T1, Q3). One, where a signature over the call is checked, needs a sentence under C-B5.21, and only for a credential that signs its request (T2). T2 also offers an optional verification record in C-B4's interface, if he wants the why in the ledger. Three picks are close calls (T1's Q3, T3 and T4), and three results moved on review (Q3 and T4 flipped, T1b's M was rescored), each with its old table kept. No past trade is reopened. What each pick declares is the authority binding's or the custodian's; no game is asked to take an identity model.

## 1. Each case and each trade to its pick

### 1.1 The cases

| Case (`cases.md`) | Verdict | Where its gaps went, and the pick that meets them |
|---|---|---|
| 4.1 GitHub | a binding: a GitHub authority adapter over REST, or Dex in front of GitHub | Over MCP's HTTP transport, a broker (T1 Q1 C), since passing a GitHub token to `GET /user` is the passthrough MCP forbids; over standard input and output, the adapter direct (Q1 A). The numeric id is the subject and the login a claim (Q3 O). A membership withdrawn while a token lives: entry's binding stands, the window bounded by the authority's freshness (T2 R1) (`t1-authorities.md`, the cases' T1 gaps; `t2-evidence.md`, revocation) |
| 4.2 Email | a binding: a provider with a stable subject and the verified address as a claim; the address as subject is a gap | The provider's subject, the address a claim (Q3 O). A mail check keyed by address alone cannot meet the proposed C-B4.3 text, which the custodian's guide says (`t1-authorities.md`, Q3, Not met) |
| 4.3 SSO, OIDC | a binding: an OIDC verifier | A pairwise subject where the custodian fixes the sector (Q3 P); a group removed while a token lives (T2 R1) |
| 4.3 SSO, SAML | a binding only through a broker or gateway issuing per-call credentials | A broker (Q1 C), tracking the person by a persistent NameID or an identifying attribute; Keycloak refuses a transient NameID as the Principal Type (`t1-authorities.md`, T-4) |
| 4.4 Public keys | a binding: a key registry with a stable account subject; a signature over the call is a gap | The registry's account as subject (Q3 O; T2 K2). The signature over the call: the signed parts checked as a wire check by the MCP adapter (C-B5.21), the signature verified by the authority under C-B4 unchanged, with nothing kept after entry (T2 A) |
| 4.5 Trust over IP | a binding: a presentation verifier with DID resolution, a status check and a trust registry | The presentation as evidence: the authority's log (T2 A), or D's record if he opens it. A credential revoked while a move waits: R1, under each of H16's options. The DID as subject, with one constant issuer the binding declares (Q3 O); K3 where players hold DIDs. A holder presenting another subject's credential: T3, where A presents only the agent's own credential and C names the holder by `act` |
| 4.6 Agents | as built (its own identity; the principal's credential); delegation is a gap | T3: the agent as its own player (A) by default, or delegated with the principal as actor (C). The actuation's identity: T4, provisioned with the player's standing checked (Q) |
| 4.7 Anonymous, permissionless | a binding: an open authority issuing a pseudonym per player; a shared or per-call subject is a gap | A pseudonym per player (Q3 Y). One shared subject (X) is a game's declared choice for indistinguishable players, not a defect of the slot, which narrows I1's reading (`t1-authorities.md`, Findings); a per-call subject is a pseudonym lasting one call |
| 4.8 Several identities | as built (two players); linking is a gap | Not linking stays the default (Q2 N); where one player is wanted, the custodian links in the authority (Q2 U) |

One gap was found by a trade, not a case: changing the authority after play begins renews every actor (`t1-authorities.md`, Findings). It was traded on its own page, T1b, under the ACE's call of 12:52.

### 1.2 The trades

Margin is the pick's lead over the runner-up at the base weights. The shares are the pick's in 20,000 random weight draws and 20,000 cell-shift draws, seed 4, as each page computed them.

| Trade | Pick | Total | Runner-up | Margin | Shares (weights; cells) | How close | Why it leads | Page |
|---|---|---|---|---|---|---|---|---|
| T1 Q1, several authorities | C, a broker, where one rig takes several providers, a SAML sign-in or MCP over HTTP; A, one authority bound direct, otherwise | 3.85 | A 3.35 | 0.50 | 72.9%; 82.0% | clear; A leads below K1 4.00 | only C takes SAML and several providers (K1) and meets MCP's audience rule (K2), with no upstream call per game call (K4) | `t1-authorities.md`, Q1 |
| T1 Q2, linking | U, in the authority, when wanted; N, not at all, the default | 4.35 | N 3.75 | 0.60 | 63.9%; 92.0% | clear; N leads where the game wants two players (L2 below 5.88) | one actor where one player is wanted (L2), with no link in the base or the roles slot (L1) | `t1-authorities.md`, Q2 |
| T1 Q3, the subject | O, the provider's public durable subject; P, pairwise, where the custodian fixes the clients' sector | 4.40 | P 4.30 | 0.10 | 41.9%; 55.8% | close: P takes 58.1% of the weight draws | O and P share M1; P's privacy (M3, M4) does not make up for its shorter life (M2) and narrower offer (M6) | `t1-authorities.md`, Q3 |
| T1b, a change of authority during play | M, the new binding keeps the old actors, by federation or confirmed links | 4.15 | A 3.85 | 0.30 | 45.5%; 78.4% | moderate; A takes 38.0% of the weight draws | an unbroken actor (C4) and open cases going on in one rig (C7) | `t1b-authority-change.md` |
| T2, evidence | A, the credential dropped at entry (today) | 4.40 | D 4.00 | 0.40 | 85.4%; 62.6% | clear on weights; D leads only where evidence weighs above 0.333 | nothing secret kept (1), no credential form assumed (3), no text (6); D gains only on evidence (2) | `t2-evidence.md`, Scores |
| T2, the signature over the call | the signed parts a wire check of the MCP adapter (C-B5.21); the signature the authority's (C-B4), unchanged | unscored | the authority handed the call | — | — | pros and cons only | the adapter holds the request the check needs (E-1, E-2); C-B4 and the core unchanged | `t2-evidence.md`, the signature over the call |
| T2, revocation while queued | R1, entry's binding stands for its call (today) | 4.10 | R3 3.40 | 0.70 | 85.0%; 78.2% | clear | nothing kept, replay from the record, no new machinery (V1, V3, V4) | `t2-evidence.md`, revocation |
| T2, key rotation | K2, an account as subject with a key registry; K3 where players hold DIDs | 4.05 | K3 3.60 | 0.45 | 79.8%; 81.4% | clear | the actor survives rotation (P1) in a mature form (P4); a DID's keys cannot tell a handover from a rotation (P2) | `t2-evidence.md`, key rotation |
| T3, an agent's principal | A, the agent as its own player, by default; C, delegated with the principal as actor, where the principal must bound each move | 4.10 | C 4.05 | 0.05 | 59.3%; 38.5% | close: C takes 45.2% of the cell draws; C's per-call form scores 4.25 | A is as built and WP37's shape, not the margin; C where a principal's standing must bound each move (2) | `t3-agent-principal.md` |
| T4, the actuation's identity | Q, provisioned, with the player's standing checked before each write | 4.10 | B 4.05; P 4.00 | 0.05 | 30.9%; 38.9% | three-way close: P takes 41.1% of the weight draws, B 37.7% of the cell draws | the system of record answers for the player (2) within the contracts as written (5), which B reaches only with text | `t4-actuation.md` |

### 1.3 The flips found on review

| Trade | Before | After | Evidence | Record |
|---|---|---|---|---|
| T1 Q3 | P 4.70, O 4.40: pairwise led | O 4.40, P 4.30: the public durable subject leads | A pairwise subject is keyed to the client's sector (OIDC Core 8.1), and under MCP over HTTP the client is the player's own application, so one player on two applications is two actors; P's M2 fell from 5 to 3. P leads again at 4.70 where the custodian fixes one sector for every client | `t1-authorities.md`, Scores (the table before the review, at `1b7cfb28b`); `WP38-decisions.md`, 12:58 |
| T4 | B 4.05, P 4.00, D2 3.60, D1 2.85: declared per actuator led | Q 4.10, B 4.05, P 4.00 | The review found an option missing: the actuator asks the system of record whether the player may write (Kubernetes' SubjectAccessReview, GitHub's permission endpoint), under C-B1.9's stronger rules. No cell of P, D1, D2 or B moved | `t4-actuation.md`, the reading before the review; `WP38-decisions.md`, 12:59 and 13:04 |
| T1b | M 4.60, A 3.85 | M 4.15, A 3.85; the pick unchanged | M's cells contradicted its own con: an unmatched player fares as under F, and a wrong match joins two players. C1, C2 and C4 went from 5 to 4 | `t1b-authority-change.md`, Scores (before the review, at `e6890f262`); `WP38-decisions.md`, 13:15 |

T3's pick did not flip: the review named C's per-call form, which would score C 4.25 at criterion 2 of 5, ahead of A, and the pick of A and C as bindings stands (`WP38-decisions.md`, 13:04).

## 2. Readings the pages leave to the synthesis

- **Identification with no roles slot (C-B5.2 and R-10).** C-B5.2 asks every operation to identify its caller, roles slot or none, where R-10 says a permissionless game "checks admissibility only" (`WP38-decisions.md`, 12:35). The cases read them together: a permissionless game binds an open authority, which verifies every call, and its empty roles slot gives every verified actor one role, so the role check allows (`cases.md`, 4.7; `notes/mission-3/research/slots.md`, roles). On that reading the two do not conflict, and no text is proposed; if he reads R-10 as excluding identification at entry, C-B5.2 would need an exception, which no page drafts.
- **No delegation inferred (C-B4.7) under T3's C.** The delegation is made by the authority and reaches the base as claims by name, so the base infers nothing (`t3-agent-principal.md`, Proposed text).
- **A change of authority the base cannot see.** C-B4 has no field for the binding's issuer or the form of its subject, so any rule about the change is the custodian's. A change of issuer shows on every later entry's actor (`<iss>#<sub>`, PD-7); which new actor continues which old one shows nowhere (`t1b-authority-change.md`, Question).

## 3. The proposed clause text, for his sight (R-4, R-15)

Each text is quoted from its page. Two serve picks: 3.1 binds every authority adapter, 3.3 only a credential that signs its request. One, 3.2, is optional, as its page marks it.

### 3.1 C-B4.3, the subject never reassigned: proposed, needed by T1's Q3

- **Clause.** C-B4.3 (`notes/mission-2/architecture/contracts/bindings.md`, Version 0.1).
- **Today's text.** Invariant: "The actor is the verified identity: issuer and subject together, never the subject alone." Test form: "Two identities with one subject and two issuers: two actors, each bound to its own roles."
- **Proposed invariant.** "The actor is the verified identity: issuer and subject together, never the subject alone. A subject is never reassigned: once it names a holder, it never comes to name another in that holder's place within its issuer. A value that can pass to another holder, such as a handle or an address, is never the subject; it may be a claim. One subject shared by every player of a game whose players are indistinguishable names no single holder, and is no reassignment."
- **Proposed test form.** Today's, and: "The authority adapter's conformance suite: a stub provider whose holder gives up a handle that a second holder then takes returns two subjects, the first holder's unchanged; an adapter that returns the handle as the subject fails, as a reply of another shape does under C-B4.1; a stub open authority returning one subject for every credential passes, as one actor."
- **Its reach.** It binds the adapter, not the base, which cannot see a reassignment. An authority that cannot know of one (a mail check keyed by address) cannot meet it (`t1-authorities.md`, Proposed text). T1b's M stays within it only where links are confirmed at the old authority, or made by a provider that holds both values, never through an address (`t1b-authority-change.md`, Recommendation).

### 3.2 C-B4's interface, entry's verification record: optional (T2's D)

The page offers it "if he wants the why in the ledger": D leads only if evidence weighs above 0.333, a reading of R-9's "by whom and why" that is his (`t2-evidence.md`, Recommendation). T2's pick, A, needs no text.

- **Clause.** C-B4's interface, after the three replies (`bindings.md`, Version 0.1).
- **Today's text.** "a **verified identity**: issuer and subject together, with claims or groups;"
- **Proposed, a sentence added.** "With a verified identity, the authority binding may return a verification record under names it declares: what it checked, such as a key's id, each credential's issuer and kind, a validity window and a status read with its instant. The record holds no credential, no value that authorises a call and no digest of the credential. The base carries it in the call's event as a declared extension of the bundle, and no check reads it."
- **Test form.** "A stub binding that returns a record: the call's event carries it, covered by the content hash (C-B3.4), and a search of the event for the credential and for a digest of it finds neither. The same call under a binding that returns no record: the same decision, and no record in the event."
- The bundle's actor field ("Never the credential") and C-B4.4 stand unchanged under it.

### 3.3 C-B5.21, the wire check of a signed request: proposed, for a credential that signs its request

The page proposes this sentence outright, since the drop on a failed check is new under either reading of C-B5.21 (`t2-evidence.md`, the signature over the call; `WP38-decisions.md`, 12:57). It serves T2's placement of case 4.4's signature over the call; T2's scored picks (A, R1, K2) do not need it (12:51), and a game whose credentials sign no request never meets it.

- **Clause.** C-B5.21 (`notes/mission-2/architecture/contracts/adapter.md`, Version 0.18).
- **Today's text.** "The wire's own checks (what the transport authenticates, origin and host checks, the token's audience, the tool list's framing) are the MCP adapter's, never the core's. The MCP adapter passes the credential to identification unchanged. If the SDK is not used for the wire, the MCP adapter holds an equivalent layer behind the same seam; the core is unchanged either way." Test form: "Replace a stub wire by another: results and refusals equal, and the core is unchanged. A stub wire that drops the credential: the call is refused credential not verified."
- **Proposed, added.** "Where a credential signs parts of the request, the check that they are the request received is one of them; where it fails, the adapter drops the credential."
- **Proposed test form.** "A stub credential signing the digest of one request, sent with another: refused credential not verified. Sent with its own request: identified; in both, the authority stub is unchanged, and on the mismatch it receives no credential."

### 3.4 Drafted, not proposed; and named, not drafted

- **T4's B text and C-B1.18 are drafts, kept for B's reopen; none is asked.** The addition to C-B1's interface (each write's declared identity) and the invariant C-B1.18 were drafted before the review, and T4's pick, Q, needs no text (`t4-actuation.md`, B's text). C-B1.18 is so numbered because G5b proposes a C-B1.17; the two do not conflict in substance (`WP38-decisions.md`, 12:59). Under Q it would gain a third value, "the adapter's own, with the player's standing checked at the system of record before the write" (`t4-actuation.md`, B's text).
- **Named only, where an option would reopen:** T1 Q2's G, the mapping reading facts of the world model (C-B4.7, C-P5.5); T1b's A enforced by the base (the binding declaring its issuer and subject form, the rig refusing to start under a changed declaration while a case is open); T1b's F with a marker among C-B3.3's versions in force; T2's B (C-B4.4, C-B5.29), C (C-B4.4's event clause), R2 (C-B5.29) and R3 (a signal kind and a withdrawal in C-B5); T3's E, an acting party touching C-B4's interface, C-B4.3, C-B3's actor field and C-B1.15; T4's D2, a clause in C-B1 requiring delegation of every actuator, and D1 (C-B4.4, C-B5.29). No page drafts any of them.

## 4. The stubs (filled when WP38-I5 merges)

*This section waits for `proofs/README.md` (I5, `work-packages/briefs/wp38-i5-brief.txt`). When I5 merges it will report, from that README and by its test names and results:*

- *The cases, through the base with its file authority: each case called handled, as built or by a binding (4.1 to 4.8, with 4.3's OIDC and SAML rows), with the clauses each test shows (C-B4.1 to C-B4.8, C-B5.2, C-B5.5, C-B5.26, C-B5.28, C-B5.29, C-P5).*
- *The GitHub authority adapter on stubs: a verified caller (the numeric id as subject, the login, organisation and team as claims); a rejected credential; an unreachable authority; a rate-limit 403 told apart from a refusal (C-B4.2).*
- *The picks a stub can show: a subject never reassigned, the handle given up and taken coming back as two subjects (T1 Q3, section 3.1's test form); the credential not kept after entry (T2 A); a queued move keeping the actor bound at entry (T2 R1); an agent as its own player under its own role (T3 A).*
- *What could not be shown, and why: the picks that need a broker or a system of record the stubs lack (T1 Q1's broker, T1b's M, T2 K2's registry, T3's C, T4's Q), each with its reason as the README names it, and whether I5b takes it up.*

## 5. Lines for the custodian's guide

Collected from each page's recommendation; each line cites its source.

- **Which authority binding.** A rig with one provider binds that provider's verifier direct (T1 Q1 A). A GitHub rig over standard input and output binds the GitHub adapter over REST, which tells GitHub's rate-limit 403 from a refusal and asks anew each call, about 1,600 calls an hour at most per person (`cases.md`, 4.1). Fix the issuer when the rig is first bound: changing it later renews every actor (`t1-authorities.md`, the cases' T1 gaps, 4.1).
- **When a broker.** Where one rig takes several providers, a SAML sign-in, or MCP over HTTP, put a broker (Keycloak, Dex) in front and bind it as the rig's one authority, an OIDC verifier for its issuer (T1 Q1 C). Its claims are as fresh as its last sign-in or refresh (T1 Q1, K3). For SAML, track the person by a persistent NameID or an identifying attribute, never a transient NameID (`t1-authorities.md`, 4.3).
- **Which value is the subject, and its sector.** The binding declares which value is the subject: the provider's public durable subject (GitHub's numeric id, an OIDC `sub`, a key registry's account, a DID), with handles and addresses as claims; a pairwise subject only where the custodian fixes one sector for every client of its rigs (T1 Q3). A mail check keyed by address cannot give a subject never reassigned (section 3.1's reach). For anonymous but distinct players, an open authority mints a pseudonym per player (Y); a game of indistinguishable players may declare one shared subject (X), with move identities chosen at random by callers and per-actor order (C-P4.11) kept null (`t1-authorities.md`, Q3). A self-vouching DID takes one constant issuer the binding declares and keeps for the rig's life (`t1-authorities.md`, 4.5).
- **How to link.** By default, do not: two identities are two players (Q2 N). Where the game wants one player, link in the authority, in the broker with the person's confirmation or in the binding, and never in the game (Q2 U).
- **How to change authority mid-play.** Keep the old actors in the new binding: by federation where the broker passes on the upstream id the old binding used, with the old issuer declared; otherwise by a mapping built from links each person confirms by signing in at the old authority, never by email alone. A player who cannot be matched becomes a new actor. Where no match can be made, change only when no case is open (A), or open a new rig for new cases (R). Changing freely or after a drain strands spent identities and held answers for their span (C-B5.36). The base cannot see the change (`t1b-authority-change.md`, Recommendation).
- **What evidence the authority log keeps.** The base keeps the actor and roles and drops the credential at entry; evidence of why a credential was good is the authority's own verification log, in the custodian's tooling (R-17), matched to the ledger by actor and arrival instant. Declare whether it logs its verifications, and for how long (T2 A). Bound the window in which a revoked membership still acts through the authority: short-lived tokens, a short or no introspection cache, a status list's `ttl`. A game that needs a revoked player's queued moves undone declares a deviation or a compensating move (T2 R1). Where a credential signs its request, the MCP adapter and the binding share a digest form the custodian declares; over MCP's HTTP transport the signature covers a content digest, since every call is a POST to one endpoint (`t2-evidence.md`, the signature over the call).
- **Key rotation.** Make an account the subject, with a key registry holding a key set per account chosen by `kid` during rollover; its enrolment rule, requiring proof from the old key or the account, is the guard against a handover passing for a rotation (T2 K2). Where players already hold DIDs, the DID may be the subject, with the handover risk stated (K3). Never make the key the subject where an actor must outlive a key (`t2-evidence.md`, key rotation).
- **Agents and delegation.** Provision each agent an identity of its own, whose role, grants and moves the game declares, and keep the record of which agent serves which principal (T3 A; WP37's provisioned agent). Where a principal's standing must bound each move, run a token service issuing tokens whose subject is the principal and whose actor is the agent, under `may_act`, narrowed to the overlap, with the `act` party returned as a claim the game may map (T3 C); its per-call form, checking both parties on each call, leaves no token outliving a withdrawal. An agent given its principal's own credential is the principal's risk: the record names no agent, and the base cannot tell (`t3-agent-principal.md`, Recommendation).
- **The actuator's identity.** Each actuator acts under its own provisioned identity and, where its system of record can answer (an access review; a permission read), first asks whether the actuation's player may make the write, maps the answer to the write, and declines with the write's declared status if not, or answers cannot be determined where the check cannot be reached. Where the platform cannot answer, the actuator runs as today; name each actuator that does not check. Link the game's identity to the system of record's user for the check (T1). Where the platform affords delegation, an actuator may act as the player by token exchange instead, under the same clause, C-B1.9 (`t4-actuation.md`, Recommendation).

## 6. R-3: what each pick declares, and which cases stay open

| Pick | The authority binding declares | The custodian declares | The game declares | Left open |
|---|---|---|---|---|
| T1 Q1 C or A | the broker's issuer | the broker and its connectors, or one provider | its mapping over the claim names (C-B4.8) | a claim withdrawn while a broker's token lives (T2); moving to a broker after play began (T1b) |
| T1 Q2 N or U | under U, one issuer and subject for both identities | whether to link, per rig | nothing | keeping two roles apart for one person (C-P5.5's future scope) |
| T1 Q3 O or P | which value is the subject, public or pairwise, and the sector | under P, one sector for every client of its rigs | nothing; a game of indistinguishable players may declare a shared subject (X) | an authority that cannot know of reassignment (a mail check keyed by address) |
| T1b M | the old issuer, and where the old subject comes from | the arrangement: federation, a confirmed mapping, or A or R | nothing; the mapping is revised only if claim names change | a player whose upstream id changed and who confirms no link |
| T2 A | nothing new | whether its authority logs its verifications, and for how long | nothing | evidence in the ledger itself (D, his to open) |
| T2, the signature over the call | the credential's form, which only it knows (C-B4.8) | the digest form the adapter and the binding share, a physical agreement | nothing | over standard input and output, a signed digest in a form the binding and adapter share |
| T2 R1 | — | the authority's freshness: token life, introspection caching, a status list's `ttl` | a deviation or compensating move, where it needs a revoked player's queued moves undone | the window from entry to settlement, which R3 would close up to resolution |
| T2 K2 (K3) | an account (or a DID) as subject | the key registry and its enrolment rule | nothing | a handover through the account or the keys hands over the actor |
| T3 A and C | under A, optionally, a claim naming the agent's principal; under C, the `act` party and the narrowed standing | the agent's identity (A), or the token service and `may_act` (C); which agent serves which principal | the agent's role, grants, moves and plays; under C, a role mapped from the agent's claim, if wanted | under A, whom the agent served, and under C, which agent acted, reach the record only as a role bound or in the custodian's records; a delegated token revoked before expiry; nested `act` |
| T4 Q | unchanged | which actuators check, and the mapping of the platform's answer to the write | nothing new | a platform that answers no query; a change between check and write; the system of record records the actuator, not the player |

## 7. Past trades reopened

**None is reopened.** Under the standing rule (`work-packages/MISSION-3-decisions.md`, 02:22 (2)), each page read the past trades it bears on and left them as they stand:

- The roles study (`notes/mission-3/design/trade-studies/roles.md`) and Mission 2's `role-policy-authority.md`: read by T1 and T3, neither reopened; under T2's A nothing more is kept, and under D no cell of the roles study's criterion 3 moves (`t2-evidence.md`, Losing options).
- WP35-M7a's trade (`notes/mission-3/research/mitigations/credentials.md`, section 3): carried by T2, its choice (a) standing. One reading differs, M7a's (e) read literally, and it moves none of M7a's choices (`t2-evidence.md`, Carried, not reopened).
- The actuator study (`notes/mission-3/design/trade-studies/actuator.md`): T4 traded the identity, not the write, the key or the position, and no cell moves (`t4-actuation.md`, Old table).
- WP37's synthesis: T3's A rests on its provisioned agent, unchanged.

**Within WP38, marked for the packet.** The flips of section 1.3 are WP38's own trades moving on review, each with its old table kept. T1's Q3 flip is recorded as a re-trade under the standing rule (`WP38-decisions.md`, 12:58), and 02:22 (2) asks that a flipped recommendation be shown to him in the packet; the item below carries Q3's and T4's flips. I1 also corrected the scope's default 6 from evidence (GitHub issues no OIDC token for a person; 12:35), a correction of a default, not a trade.

## 8. The fresh packet's identity item (default 7; for the ACE, who builds the packet)

Drafted in the packet's form (`notes/mission-3/design/whole-design-review.md`, the items' table: item, source, options), today's text first, with no lean beyond the pages' own scores. The ACE numbers it.

| Id | Item | Source | Options |
|---|---|---|---|
| (the ACE's) | **The subject never reassigned (C-B4.3).** Today C-B4.3 reads: "The actor is the verified identity: issuer and subject together, never the subject alone." Its test form: "Two identities with one subject and two issuers: two actors, each bound to its own roles." It does not say that a subject names one holder for good. A handle or address that passes to a new holder would hand the old player's actor, move identities (C-B5.26) and held answers (C-B5.5) to a stranger. WP38's T1 Q3 picks a subject never reassigned: O, the provider's public durable subject, 4.40, against P, pairwise, 4.30, a close call (P takes 58.1% of the weight draws). It flipped on review from P 4.70, since a pairwise subject is keyed to the client's sector. O and P both score 5 on M1, "Names one holder and never passes to another within its issuer", which is what the text states. The text binds the authority adapter through its conformance suite, not the base, which cannot see a reassignment; under (b), an authority that cannot know of a reassignment, such as a mail check keyed by address, cannot meet C-B4.3 (`t1-authorities.md`, Proposed text, its reach) | `notes/mission-3/identity/t1-authorities.md`, Q3 and Proposed text; `synthesis.md`, section 3.1; `WP38-decisions.md`, 12:51, 12:58 | (a) today's text, with the rule in the custodian's guide only; (b) the invariant and test form as proposed (section 3.1) |

**Beside it, for his sight, each independent of (a) and (b):**

- *Entry's verification record (C-B4's interface; T2's D, 4.00, against the pick, A, 4.40).* (i) today's text: evidence stays in the authority's log; (ii) the sentence of section 3.2. D leads only if evidence weighs above 0.333, which is his reading of R-9's "by whom and why".
- *A signed request's wire check (C-B5.21).* (i) today's text; (ii) the sentence of section 3.3, serving T2's placement of case 4.4's signature over the call, which T2's scored picks do not need.

**The picks that need no text, for his information:** T1 Q1, a broker where one rig takes several providers (3.85 against 3.35); Q2, linking in the authority when wanted (4.35 against 3.75); T1b, the old actors kept by the new binding (4.15 against 3.85, rescored on review from 4.60); T2, the credential dropped at entry (4.40 against 4.00), entry's binding standing while a move is queued (4.10 against 3.40), an account subject with a key registry (4.05 against 3.60); T3, the agent as its own player or delegated with the principal as actor (4.10 against 4.05, close); T4, the actuator as itself with the player's standing checked (4.10 against 4.05 and 4.00, three-way close, flipped on review from B, declared per actuator, 4.05). T4's B text and C-B1.18 are drafts, not asked (section 3.4).

**Items it touches.** H16: T2's R1 holds under each of its options (a), (b) and (c), and T4 waits on none of them (`t2-evidence.md`, H16; `t4-actuation.md`, H16). H12: under T2's A nothing is kept beyond the actor and roles, which H12 reads in the block (`t2-evidence.md`, A's pros). H2 (EV-8, the principal as a required field): under T3's A the agent is the actor and its principal is outside the record unless a principal claim is mapped to a role; under C the principal is the actor and the agent appears only as a role bound (`t3-agent-principal.md`, Scores, criterion 1). T3's option E, an acting party carried, would be the contract change; T3 did not read H2, and the two should be read together.

## 9. Sources

The pages of this folder as listed in the Reads row, with their own sources (S-1 to S-20 in `cases.md`; T-1 to T-5, E-1 to E-10, A-1 to A-6 and U-1 to U-8 on the trades' pages); `work-packages/WP38-decisions.md`; `work-packages/MISSION-3-decisions.md`, 02:22, 12:21 and 13:17; `notes/mission-3/design/whole-design-review.md`, H2, H12 and H16; `notes/mission-3/research/reuse/evidence.md`, EV-8; `MISSION-3.md`, R-10. No public page was read for this synthesis, and no sign-in, account or credential was used.
