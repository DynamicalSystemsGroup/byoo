# TS-F3: the identity provider and its binding to roles (by category)

Question: TS-F3
Script: tsf3_scoring.py
Decision: pending

## Question and scope

How does each call to the operating surface carry an acting identity, recognised by whom, and bound to a role where (F-13, R-11; amendment 3, "identity binding")? MX-2 leaves recognition outside the base: the base "reads the acting identity's role from a binding supplied from outside the base. The binding itself (how an identity is recognised) is not the base's" (`docs/architecture/logical.md`, MX-2), and PH-13 asks that each request carry an identity and that a binding from identity to role be supplied from outside. The surface is where that is done.

**What is decided here, and by whom.** The ACE's ruling of Mon 21 Dec 2026, 21:30: for identity, the ACE decides only the **category** (for example an OpenID Connect provider), so the code stays provider-neutral; the chief engineer chooses the **provider** when he goes live. Providers are named here only as representatives, for evidence. What each provider would cost him to operate is in the joint view (`joint-hosted-choices.md`).

**What the binding must do, from the user-side bar** (WP6c's criteria and WP6d's protocol, not fitted to a design): one identity cannot act under another's identity or beyond its role, the attempt refused with a named reason (UC-3 (i)); a person's acts (a confirmation, a signature, a waiver's justification) are made on the person's own identity, through the person's own client, while an assistant agent acts in a machine role in the same instance (protocol section 9; protocol section 3, rule 5); in a synthetic run a person's act is made under a **test identity marked synthetic**, never reused for a real person, existing in the disposable environment (protocol section 3, rules 1 to 4); and the same request can be made under one identity in one role on the MCP adapter, the command line and the library call (F-12; protocol section 9; WP6d review 4.2 (a)).

Out of scope: the hosting category (TS-F1), the store (TS-F2), the MCP framework (TS-F4). Nothing here creates an account or registers an application with any provider (R-21).

## Desk research

**The MCP transport's authorisation.** The current revision of the MCP specification, 2026-07-28, makes authorisation optional; when it is offered over HTTP, the MCP server is an OAuth 2.1 resource server and a separate authorisation server issues the tokens. The server MUST publish OAuth 2.0 Protected Resource Metadata (RFC 9728) naming its authorisation server; clients MUST send a `resource` parameter (RFC 8707) naming the server; the server MUST validate that a token was issued for it as the audience and MUST NOT accept or pass on any other token; clients SHOULD support Client ID Metadata Documents, and Dynamic Client Registration is kept but deprecated; clients acting on their own behalf use the client-credentials grant; a stdio server SHOULD NOT follow this and takes credentials from the environment (MCP specification, Authorization, 2026-07-28). The specification fixes how a token reaches the server and that it is meant for it; it says nothing about roles. Role binding is therefore the surface's under every alternative.

**The Python SDK's support.** The MCP Python SDK offers a `TokenVerifier` (one async method from token to access token or none) with `AuthSettings`, serves the RFC 9728 document from them, and gives a tool handler the verified token through `get_access_token()`; authorisation applies only over HTTP (SDK authorisation documentation, found by search). Open issues report that the default provider verifier does not check the token's resource or audience (python-sdk issues 1435, 1444, 1445), so a verifier must add those checks. The locked library is mcp 1.30.0 (2026-09-07, MIT); the latest is v2.4.1 (2026-12-21). Which is used is TS-F4's.

**Providers that can sit behind it.** Keycloak (Apache-2.0, release 26.8.4 on 2026-12-21, last push 2026-12-21, 38,491 stars) publishes an MCP authorisation-server guide: conformance to MCP 2025-03-26 "Supported", to 2025-06-18, 2025-11-25 and 2026-07-28 "Experimental"; Client ID Metadata Documents and RFC 8707 resource indicators are experimental features behind flags, and without the latter Keycloak ignores `resource` and audience must be set by mappers; Dynamic Client Registration is supported (Keycloak MCP guide). ZITADEL (AGPL-3.0, release v4.22.1 on 2026-12-16, 15,891 stars) is a second self-hostable provider; its AGPL licence binds changes to ZITADEL itself, not to a client that calls it. Auth0 (a hosted provider): Free plan to 25,000 monthly active users and 1,000 machine-to-machine tokens; paid plans from USD 35 a month (B2C Essentials, 500 users); an "Auth0 for AI Agents" add-on at 50% of the base price (Auth0 pricing). For the disposable environment, navikt's mock-oauth2-server (MIT, release 8.1.0 on 2026-12-14, last push 2026-12-21, 450 stars) is an OAuth 2.0 and OIDC server made for tests and Docker Compose; Keycloak also runs as a local container. Whether the mock server speaks the MCP profile (RFC 9728 discovery, resource indicators) was not checked.

**The hosting platform's own identity.** Google's Identity-Aware Proxy can be enabled on a Cloud Run service and asks applications to verify its signed headers against spoofing; programmatic access goes through a configured OAuth client (IAP overview). AWS Cognito: 10,000 monthly active users free on Lite and Essentials, 50 free for federated OIDC users, and machine-to-machine tokens charged per token response with "no free tier" (Cognito pricing). Cloudflare Zero Trust, with Access: free to 50 users, then USD 7 per user a month (Cloudflare plans). None has a local counterpart that is the same path.

**Signed tokens issued by the operator.** SCAT's MCP server already gates HTTP with one shared key compared in constant time, "a front door, not a decision" (`packages/scat-tools/src/scat_tools/mcp_server/gate.py`). Per-identity signed tokens are the step beyond it: the operator signs a token per person and per agent naming its subject (and, if wanted, its role and a test marker), and the surface verifies the signature. PyJWT is MIT, release 2.15.1 on 2026-09-28, seven releases in 2026 (PyPI).

**The local form today.** byoo's records command takes the actor from, in order, the `--actor` flag, the environment, the git configuration and the operating-system user, and records which source gave it (`src/byoo/records/command.py`, `ACTOR_SOURCES`, `resolve_actor_from`).

**What the binding is, whichever category.** Every alternative yields a subject; none yields a byoo role. The surface holds the binding from subject to role (the operator's, for example a binding file or a claim mapping) and passes the role to the base as PH-13 asks; the client never names its own role. A test identity is marked by an attribute the provider or issuer sets (for example a claim `synthetic`), carried into the trajectory (R-11). An agent acting for a person holds its own identity in a machine role; a person's token in an agent's hands is the case UC-3 (i) and PC-21 refuse, which a provider can detect by the client the token was issued to (OAuth's `azp` or `client_id` claim) and the surface refuses.

Stability records (access date 2026-12-21, from the pages under Sources). For a category the rows are representatives. WP2's thresholds (a release within 12 months, a commit within 6 months, an OSI licence or terms that allow our use, users beyond us) are read for hosted services as: in operation with published terms and prices.

| Alternative | Released | Maintained | Licensed | User base | Accessed | Install |
|---|---|---|---|---|---|---|
| P, Q (Keycloak) | 26.8.4 on 2026-12-21 | last push 2026-12-21; 3,823 open issues and pull requests | Apache-2.0 | 38,491 stars; an MCP authorisation-server guide on keycloak.org | 2026-12-21 | n/a (a container or Java distribution, not a Python package) |
| P, Q (ZITADEL) | v4.22.1 on 2026-12-16 | last push 2026-12-21 | AGPL-3.0 (the server; clients are not bound) | 15,891 stars | 2026-12-21 | n/a |
| P, Q (Auth0, hosted) | in operation; Free plan stated | pricing page current | commercial terms | no figure fetched | 2026-12-21 | n/a |
| P, Q, test (navikt mock-oauth2-server) | 8.1.0 on 2026-12-14 | last push 2026-12-21 | MIT | 450 stars | 2026-12-21 | n/a (a container) |
| Q (MCP Python SDK, the verifier side) | 1.30.0 on 2026-09-07 (locked); v2.4.1 on 2026-12-21 | nine 1.x releases in 2026; open issues on audience checks | MIT | used by SCAT here; no figure fetched | 2026-12-21 | n/a (locked in `uv.lock` as SCAT's optional extra) |
| R (Google IAP) | in operation; on Cloud Run | documented | commercial terms | no figure fetched | 2026-12-21 | n/a |
| R (AWS Cognito) | in operation; free tier stated | pricing page current | commercial terms | no figure fetched | 2026-12-21 | n/a |
| R (Cloudflare Access) | in operation; free to 50 users | plans page current | commercial terms | no figure fetched | 2026-12-21 | n/a |
| T (byoo records command) | on dev at aefb4d19 | ours, tested in the suite | the repository's | ours | 2026-12-21 | n/a |

Marks against the thresholds: every reused component passes; ZITADEL's AGPL is acceptable for a service we call but would bind a modified ZITADEL we host and expose. **The MCP profile is the weak point of Q**: the specification is a 2026 revision, Keycloak marks its conformance experimental, and the SDK's default verifier needs the audience check added. S is a build over PyJWT (whose record is in the desk research), and its issuer is ours.

## Alternatives

| ID | Alternative | Version or commit | Kind |
|---|---|---|---|
| P | External OpenID Connect provider, used directly: the client obtains a token from the provider (authorisation code or device flow for persons, client credentials for agents) and sends it as a bearer header; the surface verifies it against the provider's keys | category; representatives Keycloak 26.8.4, ZITADEL v4.22.1, Auth0 (hosted) | reuse as is |
| Q | MCP authorisation flow with a provider behind it: the surface is an OAuth 2.1 resource server that publishes RFC 9728 metadata naming an OIDC provider, requires audience-bound tokens (RFC 8707), and verifies them; any conforming MCP client signs in by the specification's flow | category; MCP specification 2026-07-28 with a provider as for P | reuse as is |
| R | The hosting platform's own identity: a proxy or user pool of the host asserts the caller's identity to the service | category; representatives Google IAP, AWS Cognito, Cloudflare Access | reuse as is |
| S | Signed tokens issued by the operator: a small issuer the operator runs by hand signs one token per person and per agent; the surface verifies the signature with the operator's public key | PyJWT 2.15.1 and an issuer we write | build |
| T | Local form: the actor from a flag, the environment, git or the operating-system user, as byoo's records command does today; for a local stdio MCP server, credentials from the environment | byoo `records` command at aefb4d19 | reuse as is |

The scope's five categories are all kept; none is eliminated by a gate. T is scored on every criterion although it serves only the local form, so that the record shows why it is the local option and not the hosted one. Mutual TLS with client certificates was considered and not scored: the MCP specification's flow is bearer tokens, and certificates per person and agent are S with harder custody.

## Criteria and weights

Gates: none. Every category is scored.

The weights are the analyst's proposals, each with its reason, and are the ACE's to change. The scope's criteria are kept with two changes, each stated. **Merged:** "no account created by WP6f" is folded into I4, because the only place WP6f might need an account is the test identity, and every alternative's test path is scored there. **Added:** I6, one identity in one role on every path, because F-12, R-11 and protocol section 9 require it and an identity scheme that works on only one adapter fails it; and I9, the chief engineer's operating burden and cost, because the ACE's ruling makes the provider his choice and the joint view must say what each costs him.

| ID | Criterion | Weight | Kind | Cites | Reason |
|---|---|---|---|---|---|
| I1 | Binds identity to role at the surface, never inside the base | 0.12 | other | MX-2; PH-13; IF-4 | the contracts fix where the binding lives; most alternatives allow it, so it discriminates less than I2 |
| I2 | One identity cannot act as another | 0.16 | other | UC-3 (i); PC-21; R-11 | the collective case rests on it; the highest weight |
| I3 | Persons and agents, an agent in its own machine role beside a person | 0.12 | other | protocol section 9; protocol section 3; UC-9; UC-2 | a person's acts on the person's own identity while an agent assists |
| I4 | A marked test identity with no real account, and none created by WP6f | 0.14 | other | protocol section 3; R-21; ACE ruling 21:30 (3) | synthetic runs and hosted tests need it in the disposable environment |
| I5 | Works with the MCP transport's authorisation | 0.12 | other | amendment 3; F-14; MCP specification 2026-07-28 | an agent holding only a client must be able to sign in |
| I6 | One identity in one role on every path | 0.10 | other | F-12; R-11; protocol section 9; WP6d review 4.2 (a) | paths compared without role confounding (added) |
| I7 | Stability | 0.08 | reuse | mission R-12; R-20 | reuse first; the representatives mostly pass |
| I8 | Reversibility and provider neutrality | 0.08 | reversibility | ACE ruling 21:30 (provider-neutral code) | the provider is chosen later and may change |
| I9 | Operating burden and cost for the chief engineer | 0.08 | reuse | ACE ruling 21:30; amendment 3 | he operates and pays (added) |

## Scores and reasons

Scores are 1 to 5, higher better, and the reasons are the analyst's. Nothing was registered or run; cells rest on the specification and providers' pages. Q's I4 (whether a local provider in the disposable environment speaks enough of the MCP profile) is the most uncertain cell and is varied in the robustness section.

<!-- scores:begin -->
| Criterion | Weight | P External OpenID Connect provider, used directly | Q MCP authorisation flow with a provider behind it | R The hosting platform's own identity | S Signed tokens issued by the operator | T Local form: the operating-system user or a flag |
|---|---|---|---|---|---|---|
| I1 Binds identity to role at the surface, never inside the base | 0.120 | 5: the surface reads the subject of a verified token and looks the role up in the operator's binding; the base reads only the binding (PH-13) | 5: as for P: subject from the verified token, role from the operator's binding at the surface | 4: the platform asserts the identity in a signed header; the role binding stays at the surface, but the platform's IAM roles invite a second binding | 5: the surface verifies the operator's signature and binds the subject to a role at the surface | 4: the actor comes from a flag, the environment, git or the OS user, and the role from the binding, at the surface |
| I2 One identity cannot act as another | 0.160 | 4: signature, issuer and expiry are checked; the audience check is the surface's to add, so a token for another application is refused only if it does | 5: the specification requires audience-bound tokens (RFC 8707) and the server to refuse a token not issued for it, and the issuer is checked (RFC 9207) | 4: the platform's signed assertion must be verified by the surface, or a spoofed header passes | 3: as strong as the operator's key custody and the handing out of tokens; no sign-in proves the holder, and revocation is ours to build | 1: any caller can type any name: nothing stops one identity acting as another |
| I3 Persons and agents, an agent in its own machine role beside a person | 0.120 | 4: persons by the authorisation-code or device flow, agents as their own clients by client credentials; a person's token handed to an agent is refused by checking the client | 4: persons by the authorisation code with PKCE, agents as client-credentials clients on their own identity, as the specification allows; the person signs through their own client | 3: service accounts and programmatic access differ per platform; machine tokens are charged on some (Cognito, no free tier) | 4: the operator issues one token per person and per agent, the agent's in a machine role | 2: a person and an agent under one OS user are told apart only by what they type |
| I4 A marked test identity with no real account, and none created by WP6f | 0.140 | 5: a provider started in the disposable environment (Keycloak, or a mock OIDC server, MIT) issues test identities with a synthetic marker claim; no account | 4: a provider started in the disposable environment issues marked test identities with no account, but must speak the MCP profile, which Keycloak marks experimental for 2026-07-28 | 1: no local counterpart: a test identity means faking the platform's header, which is not the hosted path, or a real account | 5: a test issuer in the disposable environment mints tokens marked synthetic; no account | 4: a flag value can be marked test with no account, but the marker is a convention |
| I5 Works with the MCP transport's authorisation | 0.120 | 3: MCP clients expect the discovery flow (RFC 9728); used directly, a token must be obtained outside the client and configured as a header | 5: it is the transport's own authorisation: discovery, registration and token use as specified | 2: not the MCP discovery flow; general MCP clients cannot sign in through it | 2: a static bearer header that only some clients let one set; not the specification's discovery flow | 2: for a local stdio server the specification says to take credentials from the environment; nothing for HTTP |
| I6 One identity in one role on every path | 0.100 | 5: the same bearer token on the command line, the MCP adapter and the library call | 4: the MCP client runs the flow; the command line needs the same flow or a device grant, and the library call takes the token | 3: the command line must obtain the platform's token with the platform's tool | 5: the same token on every path | 4: the same flag on every local path; no hosted path |
| I7 Stability | 0.080 | 5: Keycloak 26.8.4 on 2026-12-21, Apache-2.0, 38,491 stars; hosted providers in wide use | 4: a 2026 specification that changed twice in a year; providers' MCP support partly experimental; the SDK's default verifier has open issues on audience checks | 5: large providers' services in operation | 3: the JWT library is stable (PyJWT 2.15.1, MIT, seven releases in 2026); the issuer, rotation and revocation are ours | 4: already in byoo's records command and tested |
| I8 Reversibility and provider neutrality | 0.080 | 4: standard OIDC: another provider is a new issuer and key set, with subjects remapped in the binding | 4: any conforming authorisation server; changing it is a metadata and binding change | 1: ties the surface's code to one platform, against the ACE's provider-neutral ruling | 4: the verification is standard JWT, so moving to P or Q later is a change of issuer | 5: nothing to undo |
| I9 Operating burden and cost for the chief engineer | 0.080 | 3: a hosted provider is free at a small team's size (Auth0 Free: 25,000 users, 1,000 machine tokens) but is an account and a dependency; a self-hosted one is a service and a database to run | 3: as for P, and the provider must support the MCP profile, which narrows the choice | 4: little to run where the service is already on that platform (Cloudflare Access free to 50 users) | 4: no service to run; the operator mints and rotates tokens by hand, which grows with the collective | 5: nothing to run |
<!-- scores:end -->

## Result

<!-- result:begin -->
| Alternative | Weighted score | Rank |
|---|---|---|
| P External OpenID Connect provider, used directly | 4.24 | 2 |
| **Q MCP authorisation flow with a provider behind it** | **4.32** | 1 |
| R The hosting platform's own identity | 2.96 | 5 |
| S Signed tokens issued by the operator | 3.88 | 3 |
| T Local form: the operating-system user or a flag | 3.20 | 4 |
<!-- result:end -->

## Robustness

<!-- robustness:begin -->
Winner at the base weights: Q MCP authorisation flow with a provider behind it.

One weight at a time (the weight of one criterion from 0.00 to 0.80 in steps of 0.001, the others rescaled in proportion); the winner from each weight on:

- I1 Binds identity to role at the surface, never inside the base: 0.00 Q
- I2 One identity cannot act as another: 0.00 P; 0.09 Q
- I3 Persons and agents, an agent in its own machine role beside a person: 0.00 Q
- I4 A marked test identity with no real account, and none created by WP6f: 0.00 Q; 0.20 P
- I5 Works with the MCP transport's authorisation: 0.00 P; 0.08 Q
- I6 One identity in one role on every path: 0.00 Q; 0.17 P
- I7 Stability: 0.00 Q; 0.15 P
- I8 Reversibility and provider neutrality: 0.00 Q; 0.57 T
- I9 Operating burden and cost for the chief engineer: 0.00 Q; 0.36 S; 0.45 T

Random weights (Dirichlet(1), 50000 draws, seed 0): P 46.4%; Q 45.0%; R 0.0%; S 5.4%; T 3.3%.
Random score error (plus or minus 1 per cell, base weights, 50000 draws, seed 1): P 38.5%; Q 57.0%; R 0.0%; S 4.5%; T 0.0%.
Both perturbed (50000 draws, seed 2): P 36.9%; Q 44.3%; R 0.8%; S 13.5%; T 4.5%.

Most uncertain cell (Q MCP authorisation flow with a provider behind it on I4 A marked test identity with no real account, and none created by WP6f), varied over 3 to 5:

| Score | P External OpenID Connect provider, used directly | Q MCP authorisation flow with a provider behind it | R The hosting platform's own identity | S Signed tokens issued by the operator | T Local form: the operating-system user or a flag | Winner |
|---|---|---|---|---|---|---|
| 3 | 4.24 | 4.18 | 2.96 | 3.88 | 3.20 | P |
| 4 | 4.24 | 4.32 | 2.96 | 3.88 | 3.20 | Q |
| 5 | 4.24 | 4.46 | 2.96 | 3.88 | 3.20 | Q |
<!-- robustness:end -->

Robustness verdict: not robust between Q and P, robust against R, S and T. Q leads at the base weights (4.32 against P's 4.24) and wins 57.0% of random score errors, but P wins slightly more random-weight draws (46.4% against 45.0%). The lead flips to P if the weight of I2 falls below 0.09 or of I5 below 0.08, if I4 passes 0.20, I6 passes 0.17 or I7 passes 0.15, or if a local provider in the disposable environment cannot speak enough of the MCP profile to sign a test identity in (Q's I4 at 3). P and Q are one family: Q is P's provider plus the specification's discovery and audience binding at the surface, so the flip changes what the surface publishes and checks, not which providers qualify. R is last under every perturbation and fails the ACE's provider-neutral ruling; S leads only if burden weighs over 0.36, T only if reversibility weighs over 0.57.

## Assumptions about the other studies

- **TS-F1 (hosting).** Q and P verify a bearer token inside the application, so they work on every hosting category; the provider can be hosted (no extra service) or self-hosted beside the surface on a virtual machine (TS-F1's recommendation) as a second container. Under R the hosting category and the identity are one choice, which is why R scores low on I8.
- **TS-F2 (shared store).** The store does not recognise identities; it records the actor and role the surface passes through the base's step (PH-8). The binding table (subject to role) is operator configuration, not instance state, under every alternative. If the ACE wants role assignments to be governed data of the instance, that is a change of where the binding lives and is raised, not assumed.
- **TS-F4 (MCP framework).** Q needs the framework to publish RFC 9728 metadata, challenge with `WWW-Authenticate`, and hand the verified token to the handler; the SDK does this (`TokenVerifier`, `AuthSettings`, `get_access_token()`), and its verifier must add the audience and issuer checks the open issues report missing. A framework without these hooks moves the work into our middleware.

## Recommendation to the ACE

This is a recommendation, not a decision: the ACE decides the category and records it in `work-packages/WP6f-decisions.md`; the provider is the chief engineer's choice when he goes live (ACE ruling, 21:30).

The recommendation is the category **Q, the MCP authorisation flow with an OpenID Connect provider behind it**, for the hosted form, with **T kept as the local option** (the actor from the environment or a flag, as the records command does, and as the specification asks of a stdio server). Concretely, at the level of the category and not a design: the surface is an OAuth 2.1 resource server; it publishes RFC 9728 metadata naming the operator's provider by configuration; it accepts only tokens whose issuer is that provider and whose audience is the surface, and refuses any other with the transport's 401 or 403; it takes the subject from the token and the role from the operator's binding at the surface (the client never names its role); persons sign in through their own clients, agents hold their own client-credentials identity in a machine role, and a person's token presented by an agent's client is refused; test identities are issued by a provider started in the disposable environment with a synthetic marker the trajectory carries. The lead over P is 0.08 and not robust; P is the same provider used without the discovery flow, and is the fallback by configuration if no provider the chief engineer chooses speaks the MCP profile, at the cost of clients being given a token by hand.

| Alternative | Outcome | Why | Revisit trigger |
|---|---|---|---|
| P | not recommended | 0.08 behind Q (4.24 against 4.32) and level on random weights; the same providers and binding, but MCP clients must be handed a token, and the audience check is ours to remember | no provider the chief engineer will run or pay for supports the MCP profile (RFC 9728 discovery, resource indicators), or a local provider cannot sign a test identity in through it (Q's I4 at 3) |
| Q | recommended | highest at the base weights (4.32), most random score errors (57.0%); the transport's own authorisation, with audience-bound tokens and the issuer checked; persons and agents on their own identities; provider-neutral by configuration | the MCP specification revises authorisation incompatibly, or the chosen provider's MCP support stays experimental at go-live (then P), or the SDK's verifier still lacks the audience check when U4 starts (then our own verifier over it, not a change of category) |
| R | not recommended | last (2.96); no local counterpart for a test identity, general MCP clients cannot sign in through it, and it ties the code to one platform | the ACE lifts the provider-neutral ruling and the chief engineer fixes one platform for good |
| S | not recommended | 3.88; no service to run and a trivial test issuer, but identity rests on hand-issued bearer tokens, revocation is ours, and clients need a static header | the collective stays at a handful of named people and agents and the chief engineer prefers minting tokens to running or paying for a provider (burden over 0.36) |
| T | not recommended for the hosted form | 3.20; nothing stops one identity typing another's name; kept as the local form's option, as today | never for the hosted form; for the local form it stays as is |

Consequence for other studies and the mission: Q constrains TS-F4 (the framework must expose the authorisation hooks) and adds to D-7's readiness record the chief engineer's steps: choose a provider, register the surface with it, assign roles in the binding, and hold the keys. **Findings for the ACE:** (1) the MCP specification gives no role, so the binding from subject to role is operator configuration under every category; whether role assignment should itself be a governed act of the instance is not asked by the scope and is raised, not assumed; (2) protocol section 3's "test identity marked synthetic" is met by a marker the test provider sets, which the hosted provider must never set; the readiness record should say so. No mission change is needed.

## Checks on this study

| Constraint | Checked by | Result |
|---|---|---|
| Tables equal the script output | `uv run python docs/surface/studies/tsf3_scoring.py --check` | pass |
| WP2's form (headings, tables, sources, recommendation table); WP2's checker is not extended to `docs/surface/` (WP6f default 2) | the reviewer's read against `docs/trade-studies/README.md` and `notes/architecture-practice.md` | see the unit's report |
| No account, registration or charge | the reviewer's read: the study rests on public pages only | none made |

## Sources

- [Q, P, T] https://modelcontextprotocol.io/specification/latest/basic/authorization accessed 2026-12-21 - revision 2026-07-28: optional; OAuth 2.1 resource server; RFC 9728 MUST; RFC 8707 resource MUST; audience validation MUST; CIMD SHOULD, DCR deprecated; client credentials; stdio takes credentials from the environment
- [Q] https://py.sdk.modelcontextprotocol.io/authorization/index.md accessed 2026-12-21 - TokenVerifier, AuthSettings, get_access_token, RFC 9728 document served; HTTP only (found by search)
- [Q] https://github.com/modelcontextprotocol/python-sdk/issues/1435 accessed 2026-12-21 - default verifier does not check the token's resource (with issues 1444 and 1445 on audience and issuer)
- [Q] https://pypi.org/pypi/mcp/json accessed 2026-12-21 - 1.30.0 on 2026-09-07, MIT, nine 1.x releases in 2026
- [Q] https://api.github.com/repos/modelcontextprotocol/python-sdk/releases/latest accessed 2026-12-21 - v2.4.1 on 2026-12-21
- [P, Q] https://www.keycloak.org/securing-apps/mcp-authz-server accessed 2026-12-21 - MCP conformance: 2025-03-26 supported, later revisions experimental; CIMD and RFC 8707 experimental behind flags; DCR supported
- [P, Q] https://api.github.com/repos/keycloak/keycloak/releases/latest accessed 2026-12-21 - 26.8.4 on 2026-12-21
- [P, Q] https://api.github.com/repos/keycloak/keycloak accessed 2026-12-21 - Apache-2.0, last push 2026-12-21, 38,491 stars, 3,823 open
- [P, Q] https://api.github.com/repos/zitadel/zitadel accessed 2026-12-21 - AGPL-3.0, last push 2026-12-21, 15,891 stars
- [P, Q] https://api.github.com/repos/zitadel/zitadel/releases/latest accessed 2026-12-21 - v4.22.1 on 2026-12-16
- [P, Q] https://auth0.com/pricing accessed 2026-12-21 - Free 25,000 MAU and 1,000 M2M tokens; Essentials from USD 35; AI Agents add-on
- [P, Q] https://api.github.com/repos/navikt/mock-oauth2-server accessed 2026-12-21 - test OAuth2/OIDC server, MIT, last push 2026-12-21, 450 stars
- [P, Q] https://api.github.com/repos/navikt/mock-oauth2-server/releases/latest accessed 2026-12-21 - 8.1.0 on 2026-12-14
- [R] https://docs.cloud.google.com/iap/docs/concepts-overview accessed 2026-12-21 - IAP on Cloud Run; verify signed headers; programmatic access by OAuth client
- [R] https://aws.amazon.com/cognito/pricing/ accessed 2026-12-21 - 10,000 MAU free; federated 50 free; M2M per token, no free tier
- [R] https://www.cloudflare.com/plans/zero-trust-services/ accessed 2026-12-21 - free to 50 users with Access; USD 7 per user a month after
- [S] https://pypi.org/pypi/PyJWT/json accessed 2026-12-21 - 2.15.1 on 2026-09-28, MIT, seven releases in 2026
- [S] packages/scat-tools/src/scat_tools/mcp_server/gate.py on dev at aefb4d19 accessed 2026-12-21 - one shared key, constant-time compare, a front door
- [T] src/byoo/records/command.py on dev at aefb4d19 accessed 2026-12-21 - actor from flag, environment, git, OS user, with its source recorded
- [general] docs/architecture/logical.md on dev at aefb4d19 accessed 2026-12-21 - MX-2 and PH-13
- [general] git show WP6d-U1:docs/user-testing/protocol.md (995e696c) accessed 2026-12-21 - section 3 (identity classes and rules) and section 9 (needs)
- [general] docs/user-testing/criteria.md on dev at aefb4d19 accessed 2026-12-21 - UC-3, UC-4, UC-28
