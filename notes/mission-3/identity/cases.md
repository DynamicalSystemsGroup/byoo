# The identity cases

WP38's deliverable D-1 (`work-packages/WP38-scope-of-work.md`, G1; R-2, R-3, R-9), written by unit I1 under `work-packages/briefs/wp38-i1-brief.txt`; its trace is `work-packages/WP38-I1-trace.md`. Written on Fri 01 Jan 2027 from 12:30 (`TZ=America/New_York date`). Each of the eight cases of the 12:21 row (`work-packages/MISSION-3-decisions.md`) is read from public standards and tool documentation, walked on paper through the slot's clauses, and given a verdict: **handled as built**, **handled by a binding the custodian provides** (named), or **a gap**, with the trade of G2 it goes to. No contract is edited, no code is written, and no network service was called except to read public documentation.

## 1. The slot, as the contracts state it

The clauses are read from `notes/mission-2/architecture/contracts/bindings.md` (C-B4), `parts.md` (C-P5) and `adapter.md` (C-B5), as they stand on `dev` at `02140f787`.

| Clause | What it asks, in short |
|---|---|
| C-B4.1 | The authority gives exactly one of three replies: a verified identity with claims or groups, not verified, cannot be determined |
| C-B4.2 | An unreachable authority and a rejected credential are refused with different types |
| C-B4.3 | The actor is issuer and subject together, never the subject alone |
| C-B4.4 | The base keeps no identity, assignment, credential or session; each call asks the authority anew; the credential appears in no refusal, event or log |
| C-B4.5 | The roles bound are exactly the declared roles the claims map to; any number; none chosen by the caller; the action is permissible when any granted role holds |
| C-B4.6 | A verified identity with no mapped claim is bound to no role and refused as not permissible to the role, naming no claim value |
| C-B4.7 | Claims are matched by name as declared; unnamed claims are ignored; no hierarchy, attribute or delegation is inferred |
| C-B4.8 | Any authority swaps in with no code change; no provider, transport or credential form is assumed; only the mapping is revised |
| C-P5 (C-P5.2, C-P5.3, C-P5.5) | The roles slot holds the roles and the mapping, and nothing else: no identity, assignment or credential; a mapping names only declared roles; no hierarchy, constraint, attribute or delegation |
| C-B5.2 | Every operation, read or act, identifies the caller's credential for that call; the two refusals end it; nothing is kept between calls |
| C-B5.10 | The estimate reads nothing about the actor or the roles |
| C-B5.28 | Each request is received with its arrival, on the base's clock, and its source's instant, the player's time where the request gives one |
| C-B5.29 | Entry checks intake's form and identification with its roles; the credential is dropped there, and the request waits with its actor and roles; a request refused at identification carries no actor |

The interface also says the authority names no role of the game, and that the credential reaches the base as a plain value with the call (point 17). The stand-in is the file authority of `spec/` (`spec/physical/component_map.py`, `s-authority-state`): a read-only file of verified claim sets keyed by the credential's digest, with the actor carried as `<iss>#<sub>` (`spec/physical/trace.py`, PD-7). Since WP35-M7a, identification on the engine runs beside the node, and each block carries the call's actor and roles, never its credential (`notes/mission-3/research/mitigations/credentials.md`, section 4); whether that block counts as keeping an identity is one of his readings there, and H16 asks whether a queued move keeps its actor and roles until its receipt (`notes/mission-3/design/whole-design-review.md`, H16).

## 2. The walk

Each case walks one call, a move by a player on a case, through the same steps. Only what differs from this common walk is written under the case.

1. **Entry (C-B5.28, C-B5.29).** The call arrives with its credential. Entry takes its arrival and its source instant, checks intake's form, then asks the authority.
2. **The reply (C-B4.1, C-B4.2, C-B5.2).** The authority binding turns what its provider says into one of the three replies. A reply of any other shape is a code failure of the binding.
3. **The actor (C-B4.3).** Which value is the issuer and which the subject, and whether the pair stays the same for one player across calls.
4. **The roles (C-B4.5 to C-B4.7, C-P5.3).** Which claims the binding returns, and how the game's mapping names them.
5. **What is kept (C-B4.4, C-P5.2, C-B5.29).** The credential is dropped at entry; the request waits with its actor and roles; nothing is kept for the next call.
6. **The rest of the call.** The estimate reads nothing of the actor (C-B5.10) in every case, so it is named below only where a case bears on it. The binding swaps in with no code change (C-B4.8), named below only where a case strains it.

## 3. The sources

Every source is public documentation, read on Fri 01 Jan 2027 before 12:30, the reading of `TZ=America/New_York date` taken after the last of them. Pages are cited at the version read; where a page is unversioned, it is cited as latest.

| # | Source | What it shows, for this page |
|---|---|---|
| S-1 | GitHub REST, [Users: get the authenticated user, get a user using their ID](https://docs.github.com/en/rest/users/users#get-the-authenticated-user) (latest) | `GET /user` returns `id`, an int64, and `login`, a string; the by-id endpoint takes "their durable user ID instead of their login, which can change over time" |
| S-2 | GitHub, [Username changes](https://docs.github.com/en/account-and-profile/concepts/username-changes) (latest) | A changed username is free for anyone else to claim |
| S-3 | GitHub, [Authorizing OAuth apps](https://docs.github.com/en/apps/oauth-apps/building-oauth-apps/authorizing-oauth-apps) (latest) | Sign-in is OAuth 2.0, the authorization code grant and the device grant; the app finds the person by `GET /user` with the access token; expiring access tokens last eight hours, and from 5 Jan 2027 new apps get only expiring tokens. The page names no OpenID Connect ID token |
| S-4 | GitHub REST, [Organization members](https://docs.github.com/en/rest/orgs/members) (latest) | `GET /user/memberships/orgs/{org}` gives a membership whose state is `active` or `pending` and whose role is `admin`, `member` or `billing_manager`; 404 where the person is not affiliated |
| S-5 | GitHub REST, [Teams: list teams for the authenticated user](https://docs.github.com/en/rest/teams/teams#list-teams-for-the-authenticated-user) (latest) | `GET /user/teams` lists each team with its numeric `id`, its `slug` and its organisation; an OAuth token needs the `user`, `repo` or `read:org` scope |
| S-6 | GitHub REST, [Rate limits for the REST API](https://docs.github.com/en/rest/using-the-rest-api/rate-limits-for-the-rest-api) (latest) | 5,000 requests an hour for an authenticated person, shared with the person's other apps and tokens; exceeding it returns 403 or 429 |
| S-7 | GitHub Actions, [OpenID Connect](https://docs.github.com/en/actions/concepts/security/openid-connect) (latest) | GitHub's OIDC provider (issuer `https://token.actions.githubusercontent.com`) issues a token per workflow job, not per person; its claims include `actor` and `actor_id` (the person who triggered the run) and `repository_owner_id`; repositories created after 15 July 2026 get a default subject built from numeric ids |
| S-8 | Dex, [GitHub connector](https://dexidp.io/docs/connectors/github/) (latest) | Dex signs a person in through GitHub and issues its own ID token; the user id defaults to GitHub's internal id, and `useLoginAsID` is offered with the warning that usernames change; groups are `org:team`, by team name or slug |
| S-9 | OpenID Foundation, [OpenID Connect Core 1.0](https://openid.net/specs/openid-connect-core-1_0.html) | Section 2: `iss` and `sub`, the subject "never reassigned within the Issuer"; 3.1.3.7: the ID token's checks (issuer match, audience, signature, expiry); 5.1: `email` and `email_verified`; 5.7: only `iss` and `sub` together are a stable, unique identifier, and `email`, `phone_number`, `preferred_username` and `name` must not be used as one; 8: public and pairwise subjects |
| S-10 | OASIS, [SAML V2.0 Technical Overview](https://docs.oasis-open.org/security/saml/Post2.0/sstc-saml-tech-overview-2.0.html) | The assertion's Issuer, its Subject with a NameID (formats include persistent, transient and email address; a transient id is for one sign-in and discarded after it), its attribute statement (group membership), its conditions (`NotOnOrAfter`, audience) and its signature; the Web Browser SSO profile posts the assertion to the service provider once, at sign-in |
| S-11 | Keycloak, [Server Administration Guide](https://www.keycloak.org/docs/latest/server_admin/index.html#_identity_broker) (latest; table of contents and concepts read) | Keycloak brokers OIDC, OAuth 2.0 and SAML providers, links an outside account to its own user at first sign-in, maps incoming claims and assertions, and issues its own signed tokens, so the application trusts Keycloak, not the outside provider |
| S-12 | IETF, [RFC 9421, HTTP Message Signatures](https://www.rfc-editor.org/rfc/rfc9421) (Proposed Standard, Feb 2024) | A signature over chosen parts of an HTTP message, with the parameters `created`, `expires`, `nonce` and `keyid`; how a verifier finds the key from `keyid` is for the application to define |
| S-13 | IETF, [RFC 7517, JSON Web Key](https://www.rfc-editor.org/rfc/rfc7517) | Section 4.5: `kid` chooses among the keys of a set during rollover; section 5: the key set |
| S-14 | IETF, [RFC 7638, JWK Thumbprint](https://www.rfc-editor.org/rfc/rfc7638) | A digest over a key's required members, used to identify the key; a new key has a new thumbprint |
| S-15 | W3C, [Decentralized Identifiers (DIDs) v1.0](https://www.w3.org/TR/did-core/) (Recommendation, 19 Jul 2022) | 3.1: `did:<method>:<id>`; 5.1.2: the controller; 5.2: verification methods; 5.3.1: the `authentication` relationship; 7.1: resolution; B.11: the document's `id` is immutable for its lifetime; 9.16 and B.12: handing the keys to a new holder may be indistinguishable from a key rotation |
| S-16 | W3C, [Verifiable Credentials Data Model v2.0](https://www.w3.org/TR/vc-data-model-2.0/) (Recommendation, 15 May 2025) | 1.2: issuer, holder, verifier and subject, and the holder is often but not always the subject; 4.7 to 4.10: `issuer`, `credentialSubject`, `validFrom` and `validUntil`, and status (for example a bitstring status list); 3.3: a presentation by a holder may combine credentials from several issuers; verification is not a finding that the claims are true, and the verifier applies its own business rules |
| S-17 | Trust over IP, [Trust Registry Query Protocol v2.0](https://trustoverip.github.io/tswg-trust-registry-protocol/approved/) (ToIP Approved Deliverable) | An authorization query asks whether an authority authorizes an entity (`entity_id`, `authority_id`, `action`, `resource`, optional `context` with a time) and returns `authorized` with the time evaluated; a recognition query asks whether one authority recognizes another; the standard is read-only and leaves the registry's upkeep to its system of record |
| S-18 | IETF, [RFC 8693, OAuth 2.0 Token Exchange](https://www.rfc-editor.org/rfc/rfc8693) | 1.1: impersonation against delegation; 2.1: `subject_token` and `actor_token`; 4.1: the `act` claim names the current actor, nested `act` claims are prior actors, "informational only", and must not be used for access decisions; 4.4: `may_act` |
| S-19 | Model Context Protocol, [Authorization, revision 2025-06-18](https://modelcontextprotocol.io/specification/2025-06-18/basic/authorization) | Over HTTP, an MCP client acts for a resource owner with an OAuth 2.1 access token sent on every request; the MCP server must accept only tokens issued for it as audience, and must not pass a received token through; over standard input and output, credentials come from the environment |
| S-20 | IETF, [RFC 9576, The Privacy Pass Architecture](https://www.rfc-editor.org/rfc/rfc9576) (Informational, Jun 2024) | A token shows that a client passed an attestation without revealing which client; redemptions cannot be linked to issuance; the origin refuses a token already redeemed; the first use was to limit abusive traffic |

The glossary's *identity*, *player*, *agent*, *principal*, *role* and *permissionless* (`docs/vocabulary/glossary.md`) are read with them, and for the agent case WP37's synthesis (`notes/mission-3/response-paths/synthesis.md`: the provisioned agent declared in the game, its provisioning the custodian's).

## 4. The cases

### 4.1 GitHub as the first identity of record

**What it is.** GitHub signs a person in by OAuth 2.0, with the code grant or the device grant, and the app then asks `GET /user` with the access token for who the person is (S-3). The answer holds `id`, a durable int64, and `login`, which can change (S-1) and, once changed, can be claimed by someone else (S-2). Organisation membership, with its state and role, and team membership, with each team's numeric id and slug, are further REST reads with the same token (S-4, S-5). GitHub's own OIDC provider issues tokens for workflow jobs, not for people signing in (S-7). A person therefore reaches an OIDC token through GitHub only by a broker: Dex signs the person in through GitHub and issues its own ID token, with GitHub's internal id as the user id by default and teams as `org:team` groups (S-8). So the scope's reading of GitHub "from its OIDC and REST documentation" (default 6) holds with one correction: for a person, the REST reads are GitHub's side, and OIDC comes from a broker in front of it.

**The walk.**

- *The reply.* The binding, a GitHub authority adapter, takes the access token as the credential and calls `GET /user`. A person returned is verified; a rejected token is not verified; no answer, a server error, or a rate limit reply (403 or 429, S-6) is cannot be determined. The rate limit's 403 shares its code with a refusal, so the binding must tell them apart, or it breaks C-B4.2 by reporting a busy authority as a bad credential.
- *The actor.* Issuer: a constant the binding declares for GitHub. Subject: the numeric `id`, in decimal. Never the login: a login given up and claimed again would hand the old player's actor, its move identities (C-B5.26) and its held execute answers (C-B5.5) to a stranger.
- *The roles.* The login is returned as a claim, for display and for a mapping that wants it. Organisation membership is a claim only when its state is `active`: a `pending` invitation is not membership. Each team is a claim, named by organisation and slug, or by the team's numeric id where the game wants a name that survives a rename; the slug's stability on rename was not read. The game maps, for example, one team's claim to its warden role; an organisation's admin role is a claim the game may map or leave unnamed, in which case it is ignored (C-B4.7).
- *What is kept.* Nothing: each call asks GitHub anew, three REST reads for identity, organisations and teams. At 5,000 requests an hour a person's token allows at most about 1,600 calls an hour, less the person's other use (S-6). A cache would keep an identity across calls, against C-B4.4.
- *The rest.* A workflow job calling the game is an agent with a principal (case 4.6): its OIDC token's subject is the job, and `actor_id` names the person who started it (S-7).

**Two strains.** First, over MCP's HTTP transport a server must accept only tokens issued for it (S-19): a GitHub token, issued for GitHub, is not one. Passing it through the adapter to the authority is what MCP forbids. It is fine over standard input and output, where the credential comes from the environment, but then every call carries one credential, the rig process's own. A broker that issues tokens for the game as audience (Dex, S-8) meets MCP, and its tokens are verified by signature, which also removes the per-call REST cost; but a signature verified against the broker's keys says nothing of a team membership withdrawn since the token was issued. Second, the issuer here is GitHub's when the adapter reads REST, and the broker's when a broker stands in front: the same person is two actors under the two bindings (C-B4.3).

**Verdict: handled by a binding the custodian provides**, a GitHub authority adapter over REST (or Dex in front of GitHub, issuing OIDC). No clause bends: the numeric id is a stable subject, and login, organisation and team are claims. The MCP audience rule, the per-call cost and the broker's change of issuer go to **T1** (a broker against a binding holding the authority). A membership withdrawn while a broker's token lives goes to **T2**, the cross-cutting question of revocation and expiry.

### 4.2 Email

**What it is.** An address is verified when someone has taken steps to confirm that the person receives mail at it. In OIDC it is a claim, `email`, with `email_verified` true only after such steps (S-9, 5.1); SAML has an email address NameID format (S-10). OIDC Core says an address may change and may be reused for another person over time, and must not be used as a unique identifier (S-9, 5.7). A custodian can also run the check itself: send a one-time code to the address and accept a credential issued for it.

**The walk.**

- *The reply.* Through an OIDC provider, as in case 4.3. Through the custodian's own mail check, the binding verifies the credential it issued after the code was confirmed; a wrong or expired one is not verified; the binding's store unreachable is cannot be determined.
- *The actor.* Through a provider, issuer and `sub`, with the address as a claim: the stable form (S-9, 5.7). Through a mail check alone, the only subject to hand is the address. It then carries the address's weaknesses: a reassigned address gives the new holder the old player's actor, with its move identities and held answers, and its roles if they were mapped from that actor's other claims.
- *The roles.* The address, and its domain, are claims only when verified. A game that grants a role to everyone at one domain maps a domain claim, which the binding must return by name: the base infers nothing from an address (C-B4.7). An unverified address is not returned as a claim at all.
- *What is kept.* Nothing in the base. But the actor travels: events carry it (C-B3.1, the bundle's actor field; C-B1.15 carries it to each actuation), and on the engine so does each block (`credentials.md`, section 4). An address as subject puts a personal address into every event and block of the player's moves, where a provider's `sub` puts an opaque value.

**Verdict: handled by a binding the custodian provides**, an OIDC provider returning `email` and `email_verified` (or any provider with a stable subject and the address as a claim). The address as subject, where a mail check is the only authority, is **a gap** of stable subjects, which goes to **T1**'s cross-cutting question; the address in the ledger and the blocks goes to **T1**'s stable subjects (an opaque subject keeps a personal address out of them).

### 4.3 Single sign-on: OIDC and SAML

**What it is.** In OIDC the provider issues an ID token naming `iss` and `sub`, the subject never reassigned within the issuer; the relying party checks the issuer, the audience, the signature and the expiry (S-9, sections 2 and 3.1.3.7). A provider may give each relying party its own pairwise subject (S-9, 8). Groups are not a standard claim; providers add them. In SAML the identity provider posts a signed assertion naming its Issuer, a Subject NameID in a declared format, attributes such as group membership, and conditions that bound its life and audience (S-10). Web Browser SSO delivers the assertion once, at sign-in, to the service provider, which keeps its own sign-in session from then on (S-10).

**The walk, OIDC.**

- *The reply.* A token that passes the four checks is verified (a signed access token for the game is checked the same way, for issuer, audience, signature and expiry; an opaque one is checked by the provider); one that fails any is not verified; the provider's keys or discovery unreachable is cannot be determined. The credential each call carries is an access token for the game as audience, not the ID token, which is meant for the client at sign-in.
- *The actor.* `iss` and `sub`: C-B4.3 was drawn from this pair, and S-9, 5.7 names it the only stable identifier. A pairwise subject is stable within the rig and differs across rigs of other sectors.
- *The roles.* The provider's group claim, by the names the provider uses. Another provider with other names changes the mapping alone (C-B4.8).
- *What is kept.* Nothing; the token is dropped at entry (C-B5.29). Whether its signature may be checked against keys the binding holds, with no call to the provider, is the same question as case 4.1's broker: a token verified that way is as fresh as its expiry, so a group removed at the provider holds until then.
- *The rest.* The authority judges the token's expiry when entry asks it, at the arrival, not at the source instant: a request sent before the expiry that arrives after it is not verified (C-B5.28, C-B5.29: identification is at entry). Once entry passes it, expiry no longer bears: the request waits holding its actor and roles, not its token (C-B5.29).

**The walk, SAML.** An assertion is built for one delivery at sign-in, with a short life and an audience (S-10), and the base keeps no session (C-B4.4). So a SAML assertion does not travel with each call; something that holds the sign-in session and issues a per-call credential must stand between: a broker such as Keycloak, which brokers SAML providers and issues its own tokens (S-11), or a gateway of the custodian's. The actor is then the broker's issuer and subject, and the SAML NameID reaches the game only through the broker's link. A transient NameID changes at each sign-in (S-10): as a subject it would make one player a new actor each time, losing its move identities and held answers between sign-ins.

**Verdict.** OIDC: **handled by a binding the custodian provides**, an OIDC verifier binding; every clause holds as written. SAML: **handled by a binding the custodian provides** only through a broker or gateway that turns the sign-in into per-call credentials, which goes to **T1**. A transient or pairwise subject goes to **T1**'s stable subjects; a group removed while a token lives goes to **T2**.

### 4.4 Public keys, with rotation

**What it is.** The player holds a private key and signs. RFC 9421 signs chosen parts of an HTTP request, with `created`, `expires`, `nonce` and `keyid`, and leaves to the application how the verifier finds the key (S-12). A key set selects keys by `kid` during rollover (S-13). A key can name itself by its thumbprint, and a new key has a new one (S-14).

**The walk.**

- *The reply.* The binding looks the key up in a registry the custodian keeps (a file, or a directory service), checks the signature, the window between `created` and `expires`, and that the nonce is fresh. All pass: verified. A bad signature, an unknown or retired key, a window passed or a nonce seen: not verified. The registry unreachable: cannot be determined.
- *The actor.* Two forms. With the key as subject (its thumbprint), rotation makes a new actor: the roles follow only if the registry gives the new key the same claims, and the move identities, held answers and the ledger's attribution split between two actors for one player. With an account as subject, and the registry mapping each of the account's keys to it, as a key set with old and new keys during rollover (S-13), rotation keeps the actor: the issuer is the registry, the subject the account, and the key id only chooses the key.
- *The roles.* The registry returns the account's claims; the mapping is as in any case.
- *What is kept.* The base keeps nothing. The registry keeps the seen nonces, which is the authority's store and not the base's (C-P5.2 bounds the roles slot only).
- *The rest.* A signature's `created` is the player's own time on its request, and can be the request's source instant (C-B5.28).

**The strain.** A signature that covers the request binds the credential to that call, which is its strength: a copied signature cannot carry another move. C-B4's interface gives the authority the credential alone, "a plain value the actor presents", not the call it signs, and the base drops it at entry. So the binding can verify a signature over the call only if the credential also carries the signed parts of the call, or if the interface hands the authority the call; and the signed call is exactly what T2's second option would keep as evidence. A signed token that does not cover the call (a short self-signed token with a nonce) fits C-B4 as written, but is a bearer credential within its window.

**Verdict: handled by a binding the custodian provides**, a key registry with a stable account subject and a short signed token. A signature over the call itself is **a gap** of C-B4's interface, which goes to **T2** (the signed request kept, or its hash). Rotation with the key as subject goes to the cross-cutting question of **key rotation** (in T2), and the account subject that survives it to **T1**'s stable subjects.

### 4.5 Trust over IP: DIDs, verifiable credentials and a trust registry

**What it is.** A DID, `did:<method>:<id>`, resolves to a document listing verification methods; those under `authentication` may prove that a caller is the DID's subject (S-15, 3.1, 5.2, 5.3.1, 7.1). The document's `id` does not change for its life (B.11), so keys rotate under one DID; but a handover of keys to a new holder may look the same as a rotation (9.16, B.12). A verifiable credential is a set of claims an issuer makes about a subject, with a validity window and a status that can show revocation or suspension; a holder presents one or more credentials, possibly from several issuers, in a presentation the holder signs; the holder is often, not always, the subject; and a verifier applies its own business rules to what it verifies (S-16). A trust registry answers, read-only, whether an authority authorizes an entity for an action on a resource, or recognizes another authority, at a given time (S-17).

**The walk.**

- *The reply.* The credential is a presentation, signed by the holder over a challenge. The binding, a presentation verifier, resolves the holder's DID and checks the presentation's proof against an `authentication` method; checks each credential's proof, window and status; and asks the trust registry whether each credential's issuer is authorized to issue that kind of credential. A presentation whose proof fails is not verified. A credential that fails its own checks, or whose issuer the registry does not authorize, yields no claims, and the holder may be left with no role (C-B4.6). A DID resolver, status list or registry unreachable is cannot be determined (C-B4.2).
- *The actor.* The subject is the holder's DID. The issuer in C-B4.3's sense is whoever vouches for that subject, and a DID vouches for itself: the binding declares the issuer, the DID's method or the verifier's own name, and either works, since the DID is unique on its own. This issuer is not the credentials' issuers, which are the sources of claims. Rotation under one DID keeps the actor; a handover of keys hands over the actor too (S-15, 9.16).
- *The roles.* Each credential's claims become claims named by issuer and kind, so that the mapping, matching names only (C-B4.7), can grant a role for a credential from one issuer and not another. The registry decides which issuers' claims are returned at all; the game's mapping still decides the roles. If the registry were asked whether a holder may act as the game's warden, the authority would be naming a game's role, which C-B4's interface rules out: the registry vouches for issuers, the game maps roles.
- *What is kept.* Nothing: the presentation is dropped at entry. The presentation is, though, the natural evidence of why a role was granted, signed by its holder and its issuers, which is T2's second option.
- *The rest.* A credential whose subject is not the holder, such as a parent presenting a child's credential (S-16, 1.2), is a claim about someone else: returned as the holder's, it would grant the holder roles meant for another. A credential revoked after entry, while the move waits for its receipt, is H16's question.

**Verdict: handled by a binding the custodian provides**, a presentation verifier with DID resolution, a status check and a trust registry for issuers; the contracts hold as written. The presentation as evidence, and a credential revoked while a move waits (H16), go to **T2**. A holder presenting another subject's credential goes to **T3**. Which value is the issuer for a self-vouching DID goes to **T1**'s stable subjects.

### 4.6 Agents with principals

**What it is.** In byoo's words, an agent acts for a principal, who bounds what it may do and answers for it; inside the game an agent is a player with a known human principal; an organisation's agent is provisioned by the custodian (glossary, *agent*, *principal*). The standards give three shapes. An agent with its own identity, as WP37's provisioned agent, declared in the game with its role and grants (`synthesis.md`). An agent using its principal's credential: an MCP client makes requests for a resource owner with a token issued to it for that owner (S-19), which RFC 8693 calls impersonation when the actor cannot be told from the subject (S-18, 1.1). An agent delegated by token exchange: a token whose subject is the principal and whose `act` claim names the agent, with nested prior actors informational only (S-18, 4.1).

**The walk, by shape.**

- *Its own identity.* The reply, actor and roles are those of any player: the agent's issuer and subject, its role from its own claims (C-B4.5). Its principal is known outside the base, by the custodian's provisioning. This is WP37's shape: its moves are attributed and admitted like any player's, and withdrawing its claim refuses its next move.
- *The principal's credential.* The actor is the principal; the agent is not visible to the base, which the glossary allows (inside the game it is just *player*). The principal answers for every move. Nothing records that an agent made them, an input to T3.
- *Delegated.* The actor is the token's issuer and subject, the principal (C-B4.3). The `act` claim is a claim like any other: unnamed by the mapping, it is ignored (C-B4.7); named, it grants a role of its own, but only one the mapping declares for it. Whether the agent's moves should be bound by the principal's roles, the agent's, or both, is a rule the base cannot apply: C-B4.7 and C-P5.5 infer no delegation.
- *What is kept.* Nothing; in every shape the credential is dropped at entry.
- *The rest.* The estimate reads nothing of the actor (C-B5.10), so no shape changes an estimate. An agent acting over standard input and output carries the rig process's credential (S-19), one actor for every call. An agent that is an actuator, acting on a system of record under its own provisioned identity rather than the player's, is not a player at all: that is the gap at actuation named at 12:21.

**Verdict.** Its own identity, and the principal's credential: **handled as built**. Delegation, where the principal must reach the role check, is **a gap**, which goes to **T3**. The identity an actuation runs under goes to **T4**.

### 4.7 Anonymous and permissionless play

**What it is.** A player's identity may be none; a game with no roles slot is permissionless, admissibility alone deciding, and its players need no distinguishing identity (glossary, *player*, *identity*, *permissionless*; `MISSION-3.md`, R-10). The research record reads the specification so: an empty roles slot gives every verified actor one role, and the role check allows (`notes/mission-3/research/slots.md`, roles). The standards offer pseudonyms of several strengths: a SAML transient NameID for one sign-in (S-10), an OIDC pairwise subject per relying party (S-9, 8), and Privacy Pass tokens that show a client was attested without saying which, refused when redeemed twice, first used to limit abusive traffic (S-20).

**The walk.**

- *The reply.* C-B5.2 still asks every operation to identify a credential, roles slot or none. So an anonymous game binds an open authority: it verifies every call, or every call with a token of a kind it issues, and returns a verified identity. Its not verified is for a malformed or spent token; its cannot be determined for an issuer it cannot reach.
- *The actor.* Two forms, and each strains a clause that is scoped by actor. With one shared subject for everyone, every player is one actor: a move's identity (C-B5.26) collides across players, so one player's move can be taken as another's repeat and return the first move's state; and an execute's answer held under an identity is readable by every player (C-B5.5). With a fresh subject per call, no move identity ever repeats, so a retry is always a new move. A pseudonym per player and per sign-in (a guest token the binding issues, a transient or pairwise subject) keeps both clauses whole for as long as the pseudonym lasts.
- *The roles.* Permissionless: no roles slot; every verified actor holds the one role, and the role check allows. Anonymous with roles: the binding returns a claim everyone holds, mapped to the one role every player holds (glossary, *role*).
- *What is kept.* Nothing in the base. Privacy Pass's refusal of a spent token is the issuer's and origin's store, not the base's.
- *The rest.* Many pseudonyms for one person are many players: a permissionless game decides by admissibility alone, so limiting how many identities one person takes is the custodian's facilities' concern (S-20's first use), not the base's.

**Verdict: handled by a binding the custodian provides**, an open authority issuing a pseudonym per player (a guest token, or a transient or pairwise subject from a provider). One shared subject, or a fresh subject per call, is **a gap** of the actor-scoped clauses (C-B5.5, C-B5.26), which goes to **T1**'s stable subjects: the case where the subject is deliberately shared or short-lived. That identification still runs in a game with no roles slot (C-B5.2) is a reading for the synthesis, with R-10's "checks admissibility only", not a new trade.

### 4.8 One person with several identities

**What it is.** OIDC's only unique identifier is the issuer and subject together (S-9, 5.7), so one person signed in through two providers is two identities; a pairwise subject makes one person two identities even at one provider, for two sectors (S-9, 8). A broker links them: Keycloak links an outside account to its own user at first sign-in, and the application sees only Keycloak's tokens (S-11). Dex issues its own token for each connector's sign-in (S-8).

**The walk.**

- *The reply.* Each identity is verified on its own, by its own authority or by the one binding that holds both.
- *The actor.* C-B4.3 makes them two actors, each bound to its own roles; its test form (one subject under two issuers: two actors) applies the same rule. The ledger attributes the person's moves to two actors; a move's identity given under one does not repeat under the other (C-B5.26); an answer held for one is not read by the other (C-B5.5).
- *The roles.* Each identity's claims map on their own, so a person may hold through one identity a role the other lacks. A game that must keep two roles apart for one person cannot say so today: the roles slot has no constraint (C-P5.5), which C-P5.5 leaves to future scope, so it is not traded here, and two identities would defeat one anyway.
- *What is kept.* Nothing in the base links them, and nothing may: a link table is an identity store. A link lives in a broker (S-11) or in a binding that holds several authorities, both the custodian's.

**Verdict.** Where the game treats the identities as different players: **handled as built**, by C-B4.3. Where it wants one player: **a gap**, identity linking, which goes to **T1** (a broker, a binding holding several authorities, or one authority per rig).

## 5. The verdicts

| Case | Verdict | Clauses | Trade |
|---|---|---|---|
| 4.1 GitHub | handled by a binding: a GitHub authority adapter over REST, or Dex in front of GitHub | C-B4.1, C-B4.2 (the rate limit's 403), C-B4.3 (numeric id, never login), C-B4.4 (per-call reads), C-B4.5, C-B4.7; C-B5.2 | T1 (MCP audience, per-call cost, a broker's issuer); T2 (a membership withdrawn while a token lives) |
| 4.2 Email | handled by a binding: a provider with a stable subject and a verified address as a claim; the address as subject is a gap | C-B4.3, C-B4.7; C-B5.5, C-B5.26; C-B3.1, C-B1.15 | T1 (stable subjects; the address in events and blocks) |
| 4.3 SSO, OIDC | handled by a binding: an OIDC verifier | C-B4.1 to C-B4.8; C-B5.28, C-B5.29 | T1 (pairwise subjects); T2 (a group removed while a token lives) |
| 4.3 SSO, SAML | handled by a binding only through a broker or gateway that issues per-call credentials | C-B4.3, C-B4.4; C-B5.2 | T1 (broker; transient NameID) |
| 4.4 Public keys | handled by a binding: a key registry with a stable account subject and a short signed token; a signature over the call is a gap | C-B4 interface (the credential alone), C-B4.3, C-B4.8; C-B5.28, C-B5.29 | T2 (the signed request; key rotation); T1 (stable subjects) |
| 4.5 Trust over IP | handled by a binding: a presentation verifier with DID resolution, status check and trust registry | C-B4 interface (no game role from the authority), C-B4.1, C-B4.2, C-B4.3, C-B4.6, C-B4.7 | T2 (presentation as evidence; revocation mid-case, H16); T3 (holder not subject); T1 (the issuer of a self-vouching DID) |
| 4.6 Agents | handled as built (own identity; principal's credential); delegation is a gap | C-B4.3, C-B4.5, C-B4.7; C-P5.5; C-B5.10 | T3 (the principal at the role check); T4 (the actuation's identity) |
| 4.7 Anonymous, permissionless | handled by a binding: an open authority issuing a pseudonym per player; a shared or per-call subject is a gap | C-B5.2, C-B5.5, C-B5.26; C-B4.3; C-P5 | T1 (stable subjects) |
| 4.8 Several identities | handled as built (two players); linking them into one is a gap | C-B4.3, C-B4.4; C-P5.5; C-B5.5, C-B5.26 | T1 (linking) |

**What the table says.** No case needs a contract changed to be taken at all: each is handled as built or by a binding the custodian provides, and the slot assumes no identity model. The gaps are of four kinds, and each has a trade. What the subject is and how long it lasts (email, SAML transient, anonymous play, several identities) is T1's. What a signed credential leaves behind, and what happens when it is revoked or rotated while a move waits, is T2's. How a principal reaches the role check is T3's, and whose identity an actuation carries is T4's. No case needed a trade outside T1 to T4.
