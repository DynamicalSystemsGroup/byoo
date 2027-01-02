# Trade T2: evidence, with revocation and expiry mid-case and key rotation

| | |
|---|---|
| **Status** | WP38's trade T2, a record of deliverable D-2 (`work-packages/WP38-scope-of-work.md`, G2; R-1, R-3, R-4, R-9), written by unit I3 under `work-packages/briefs/wp38-i3-brief.txt`; its trace is `work-packages/WP38-I3-trace.md`. Written on Fri 01 Jan 2027 from 12:43 (`TZ=America/New_York date`). A recommendation for the ACE's call. No contract, `spec/` file or test is edited; a change of meaning is proposed text only, for the chief engineer's sight (R-15). |
| **Commit read** | `578b25ce0` on branch `WP38-I3` (I1's review round merged with `dev`). The contracts cited are as I1 read them at `02140f787`; `git diff 02140f787 578b25ce0` of the contracts, the design review and the mitigations is empty. C-B4 (Version 0.1) and C-B3 (Version 0.10) in `bindings.md`; C-B5 (Version 0.18) in `adapter.md`; C-P5 (Version 0.2) and C-P2 (Version 0.8) in `parts.md`. |
| **Input** | `notes/mission-3/identity/cases.md` (I1), whose verdict table sends here: a signature over the call (case 4.4), the presentation as evidence (4.5), a membership or group withdrawn while a token lives (4.1, 4.3), a credential revoked while a move waits (4.5, H16), and key rotation with the key as subject (4.4). |
| **Level** | Logical: what the base keeps and where a check sits. The physical forms (a signature scheme, a digest form) are named because they are what is compared. |

## Question

After entry identifies a call, what does the base keep as evidence of why the call held its actor and roles: nothing beyond the actor and roles, as today, where the credential is dropped at entry; the signed request or presentation itself; or its hash? And, since C-B4 gives the authority the credential and not the call (I1, case 4.4), where is a signature over the call checked? Then the two cross-cutting questions: a membership, group or credential revoked or expired while a move is queued, with the packet's H16; and key rotation.

- **Serves.** C-B4 (Version 0.1): the credential is "a plain value the actor presents"; C-B4.3 (issuer and subject), C-B4.4 (nothing kept; the credential in no refusal, event or log), C-B4.8 (no credential form assumed). C-B5 (Version 0.18): C-B5.2 (each call identified; nothing kept between calls), C-B5.16 (the queued moves in the working state), C-B5.21 (the wire's checks are the MCP adapter's), C-B5.26 and C-B5.36 (identities under their actor), C-B5.29 (the credential dropped at entry; the request waits with its actor and roles). C-B3 (Version 0.10): the bundle's actor field ("never the credential"), declared extensions, the chain (C-B3.4, C-B3.8). C-P2.6: a guard reads nothing about the actor. Mission R-9 (the ledger records by whom and why), R-10, R-12, R-15, R-17.
- **Carried, not reopened.** WP35-M7a (`notes/mission-3/research/mitigations/credentials.md`, section 3) traded what enters the engine's blocks and chose identification beside the node (its (a)). Its (e), a credential whose exposure is harmless, and (f), a digest of the credential, are this page's B and C asked for another purpose: there to carry the call to the node, here to keep evidence after it. Its choice, (a), stands. One reading differs: M7a marked (e) as meeting C-B4.4 and C-B5.29 for a signature, but a signature kept in an event is the credential C-B4 names, so this page reads both literally (B), which moves none of M7a's choices. Its sources P-5 (RFC 6750) and P-6 (OWASP) are read with them.
- **H16, read and not decided.** `notes/mission-3/design/whole-design-review.md`, H16: whether a queued move's actor and roles are kept until its receipt settles it, against C-B5.2. His options are (a) today's text, the settled entries naming the base with the call's actor as a key in the payload; (b) the proposed exception, kept as the queued move's record (WP35-M7c's sentence, `entries.md`, section 7); (c) the actor alone. This page bears on H16 only where revocation meets a queued move, and it is scored to hold under each of (a), (b) and (c).
- **Hard to undo.** Whatever the base keeps enters every event of every game, under a hash chain that cannot be edited (C-B3.8); a credential form fixed here would bind every authority (C-B4.8).

## Sources

Public documentation only, read on Fri 01 Jan 2027 between 12:38 and 12:46 unless marked as I1's (read before 12:30, `cases.md`, section 3, cited there by S-number). No sign-in, account or credential was used, and no network service was called except to read these pages.

| # | Source | What it shows, for this page |
|---|---|---|
| E-1 | IETF, [RFC 9421, HTTP Message Signatures](https://www.rfc-editor.org/rfc/rfc9421) (I1's S-12, re-read) | 1.2: signer and verifier each build the signature base from their own copy of the message, so the verifier needs the message; 1: content is not covered directly but through the Digest specification (RFC 9530's `Content-Digest`, signed as a component, section 7.2.8); 2.3: `created`, `expires`, `nonce`, `keyid`; 1.4: how a key is found from `keyid` is the application's |
| E-2 | IETF, [RFC 9449, OAuth 2.0 Demonstrating Proof of Possession (DPoP)](https://www.rfc-editor.org/rfc/rfc9449) | 4.2: a proof holds `htm`, `htu`, `iat`, `jti`, and `ath` (a hash of the access token); "only these two message parts are covered", the method and the URI; 4.3: the server checks them against the request it received; 11.1: proofs accepted only for a short time, `jti` stored for that window, or only its hash |
| E-3 | Model Context Protocol, [Transports, revision 2025-06-18](https://modelcontextprotocol.io/specification/2025-06-18/basic/transports) | Streamable HTTP: the server "MUST provide a single HTTP endpoint path", and every client message is a new POST to it; over standard input and output there is no HTTP request at all |
| E-4 | IETF, [RFC 7662, OAuth 2.0 Token Introspection](https://www.rfc-editor.org/rfc/rfc7662) | 2.2: `active` is false for a token expired or revoked; a resource may cache the answer at the cost of freshness; 4: a long cache "creates a window during which a revoked token could be used"; an answer is not cached past its `exp` |
| E-5 | OpenID Foundation, [Continuous Access Evaluation Profile 1.0](https://openid.net/specs/openid-caep-1_0-final.html) (Final, 29 Aug 2025) | Events from a transmitter to a receiver under the Shared Signals Framework: `session-revoked`, `token-claims-change`, `credential-change` and others, so that receivers can "attenuate access"; what a receiver does is left to it |
| E-6 | W3C, [Bitstring Status List v1.0](https://www.w3.org/TR/vc-bitstring-status-list/) (Recommendation, 15 May 2025) | 2.1: `revocation` is not reversible, `suspension` is; 2.2 and 3.2: a `ttl` for refreshing the list, and verifiers should cache it; 1 and 6.1: herd privacy, and the issuer learning who checks |
| E-7 | W3C, [DID Core v1.0](https://www.w3.org/TR/did-core/) (I1's S-15, re-read) | 9.6: check that keys were not expired when used; 9.7: rotation changes only the latest document, and verifying an older proof needs when the method was valid and a registry with history; 9.8: revocation "only nullifies future use", and an older proof stands only where the document's version at signing time is shown; 9.16: proof of control moves with the secret key, and compromise cannot be told "from the cryptography alone"; B.11 (Changing the DID subject): the `id` "is immutable for the lifetime of the DID document"; B.12 (Changing the DID controller): a change of control by a change of keys "might be indistinguishable from a standard key rotation" |
| E-8 | IETF, [RFC 7517 (JWK)](https://www.rfc-editor.org/rfc/rfc7517), 4.5 and 5, and [RFC 7638 (JWK Thumbprint)](https://www.rfc-editor.org/rfc/rfc7638) (I1's S-13, S-14) | A key set chooses keys by `kid` during rollover; a key named by its thumbprint has a new name when it changes |
| E-9 | W3C, [VC Data Model v2.0](https://www.w3.org/TR/vc-data-model-2.0/) (I1's S-16) | A presentation carries its credentials' claims; validity and status are checked by the verifier, which applies its own rules |
| E-10 | IETF, [RFC 9701, JWT Response for OAuth Token Introspection](https://www.rfc-editor.org/rfc/rfc9701) (Proposed Standard, Jan 2025; read at 12:57) | An authorization server may return its introspection answer as a signed JWT, so the answer is checkable against the authority's key |

Repository: the contracts as in the Commit read row; `credentials.md` and `entries.md` (WP35-M7a, M7c); `whole-design-review.md`, H16; `spec/physical/component_map.py` (`s-authority-state`); the glossary's *identity*, *actor*, *player*, *custodian*, *move*, *call*.

## Alternatives

| Id | Option | Concretely |
|---|---|---|
| A | **The credential dropped at entry (today)** | Entry asks the authority, binds the actor and roles, and drops the credential (C-B5.29). Events carry the actor and the roles bound, the instants and the versions in force, never the credential (C-B3's bundle). Evidence of why a credential was good is the authority's, in its own log, the custodian's tooling (R-17) |
| B | **The signed request or presentation kept** | Where the authority binding declares its credential to be non-bearer (a signature over the call, or a presentation signed over a per-call challenge), the base keeps its bytes with the call's event, so that anyone can verify it later |
| C | **Its hash kept** | The base keeps a digest of the credential (or of the signed request) with the call's event: a commitment that matches the bytes only if someone else kept them |
| D | **Entry's verification record** | The authority binding returns, beside the verified identity, a record of what it checked under names it declares: the key's id, each credential's issuer and kind, the validity window, the status read and when. No credential, nothing that authorises a call, and no digest of the credential. The base carries it in the call's event as a declared extension of the bundle (C-B3, item (b)) and reads it in no check |

### Pros and cons

- **A.** *Pros:* nothing secret or personal is kept beyond the actor and roles, which M7a's closed run shows (`credentials.md`, section 5); it assumes no credential form (C-B4.8); replay reads the carried actor and roles and asks no authority; no text changes. *Cons:* the ledger says who and with which roles, and by the versions in force which mapping gave them (R-9), but not which credential or why it was good; asking the authority again later gives its answer now, not at the call (E-4; M7a's P-5).
- **B.** *Pros:* the strongest evidence: a signature anyone can check later, without trusting the rig. *Cons:* it is the credential, so it breaks C-B4.4 and C-B5.29 as written; it is safe only for non-bearer forms, so a binding's wrong declaration keeps a live secret under a chain that cannot be edited; a presentation brings every claim of its credentials into every event (E-9); checking it later needs the key's history (E-7, 9.7 and 9.8).
- **C.** *Pros:* small; reveals nothing of a signed, per-call request; a precedent exists in DPoP's `ath` and its stored `jti` hashes (E-2). *Cons:* alone it proves nothing, because the bytes must be kept elsewhere; a bearer credential reused across calls gives one digest that links every call it made, and a short one can be guessed (M7a's (f)); C-B4.4's "never appears in an event" is read to cover a function of the credential, as M7a read it.
- **D.** *Pros:* says which key, which issuers, which window and which status were checked, with no secret; form-neutral, since each binding declares what it records and one that records nothing is A; it adopts the gateway's forwarded claims (M7a's P-4) in place of the token. *Cons:* the record is entry's word, protected by the chain from later change but not checkable against the issuer; a key id or issuer name is one more correlator of a player; it needs a declared extension and a sentence in C-B4, for his sight.

## Criteria and weights

| Id | Criterion | Trace | Weight |
|---|---|---|---|
| 1 | Nothing secret is kept: no bearer value, nor anything that authorises another call, in an event, refusal, block or log | C-B4.4, C-B5.29; M7a (G-R2); RFC 6750 5 | 0.25 |
| 2 | Evidence: the record alone shows why the call held its actor and roles (which credential, which issuer, valid when), without asking the authority again | R-9; C-B3's bundle (provenance, versions in force); E-4 | 0.20 |
| 3 | No credential form assumed, and the slot not preordained: the option works for a bearer token, a signature and a presentation alike | C-B4.8; WP38 R-3 | 0.20 |
| 4 | What the record adds about a player beyond the actor and roles, and whether it links calls | C-B3's actor field; C-B3.8 (the chain cannot be edited); glossary *identity* | 0.15 |
| 5 | Replay from the record alone, whatever the authority answers later | C-B5.16, C-P4.6; M7a, section 4 | 0.10 |
| 6 | No change to a contract's meaning, and least code in the base | R-15; R-12 | 0.10 |

The weights sum to 1.00. Criterion 1 is heaviest because a kept secret cannot be taken back from a chained ledger; criteria 2 and 3 are the trade's two sides, evidence against form-neutrality.

## Scores

Scale 1 (poor) to 5 (good). Totals are weighted means.

| | A | B | C | D |
|---|---|---|---|---|
| 1 | 5: nothing kept; M7a's closed run finds the credential in no file | 2: safe only where the binding's declaration is right; a short self-signed token that covers no call is a bearer value within its window (`cases.md`, 4.4), and a wrong declaration keeps it for good | 4: a digest of a signed per-call request authorises nothing; a short bearer credential can be guessed from its digest (M7a's (f)) | 4: no bytes of the credential; scored 4, not 5, because what a binding puts in the record is its own declaration, and a careless one could put a secret there |
| 2 | 2: actor, roles, instants and versions in force show which mapping granted the roles, but not which credential or why it was good; the authority's own log can, matched by actor and arrival, outside the record | 4: verifiable by anyone later; not 5, because a rotated or revoked key needs a history the registry or DID method must hold (E-7, 9.7, 9.8) | 3: proves which bytes were identified only against a copy kept elsewhere; names no issuer or window | 4: names the key, issuers, window and status checked, at the arrival; entry's word, not the issuer's signature |
| 3 | 5: no form assumed | 2: a bearer token can never be kept, so the option exists for some bindings only and the base must branch on a declared form | 4: any credential can be hashed; a reused bearer credential turns the digest into a linking key (criterion 4) | 4: each binding declares its record's names, as it declares its claims; a binding with none is A |
| 4 | 5: adds nothing | 1: a presentation puts every claim of its credentials, personal data among them, into every event, under a chain that cannot be edited | 3: a per-call digest links nothing; a reused credential's digest links every call it made | 4: a key id or issuer name is one more stable value per player, beside the actor the events already carry |
| 5 | 5: replay reads the carried actor and roles (M7a) | 5: replay need not read the kept bytes | 5: as B | 5: as B |
| 6 | 5: no text; no code | 1: C-B4.4 and C-B5.29 change meaning; a new bundle field; a branch on the credential's form | 2: C-B4.4's event clause changes meaning; a new bundle field | 3: one sentence in C-B4's interface; the bundle already admits a declared extension (C-B3, item (b); C-B3.4) |
| **Total** | **4.40** | **2.45** | **3.55** | **4.00** |

## Robustness

Method, rerunnable: the repository's own scoring checks, `tests/scripts/trade_study_checks.py` (`totals`, `breakpoints`, `draws`, `number_problems`), run on this page's tables. Single-weight sweeps: each weight runs across 0 to 1 with the others scaled in proportion, and each crossing is found in closed form. Random weights: `random.Random(4)`, `expovariate(1.0)` per criterion, normalised. Cell shifts: `random.Random(4)`, each score shifted by -1, 0 or +1 and clipped to 1 to 5, at the base weights; a tie shares the draw.

A leads D by 0.40 at the base weights (4.40 against 4.00); C is third at 3.55 and B last at 2.45.

| Criterion (base) | Flip point of the leader (A) |
|---|---|
| 1 (0.25) | none |
| 2 (0.20) | above 0.333, D leads |
| 3 (0.20) | none |
| 4 (0.15) | none |
| 5 (0.10) | none |
| 6 (0.10) | none |

- **Random weights** (20,000 draws, seed 4): A 85.4%, B 0.0%, C 0.0%, D 14.6%.
- **Cell shifts** (20,000 draws, seed 4; a tie shares the draw): A 62.6%, B 0.0%, C 4.2%, D 33.2%.
- **The runner-up is D, and one weight decides between them.** Evidence (criterion 2) above 0.333, from 0.20, hands D the lead; no other weight moves it. No single cell does: D's cell on 1 raised from 4 to 5 gives D 4.25, and at 5 the evidence weight that hands D the lead falls from 0.333 to 0.256, its cell on 2 raised to 5 gives 4.20, and its cell on 6 raised from 3 to 4 (if he reads the record as already admitted by C-B3's extensions, with no sentence needed) gives 4.10. Two together do: D's cells on 1 and 2 both at 5 give D 4.45, ahead of A. C leads in 4.2% of the cell draws and never under the weights; B never leads, failing criteria 1, 3, 4 and 6 together.

## Recommendation

**A, the credential dropped at entry, as the contracts stand.** The base keeps the actor and roles it binds and nothing of the credential. Evidence of why a credential was good is the authority's: the custodian's authority keeps its own verification log in the custodian's tooling (R-17), matched to the ledger by actor and arrival instant. No text is needed for A.

**What each party declares (R-3).** The authority binding declares nothing new. The custodian declares whether its authority logs its verifications, and for how long. The game declares nothing. Left open: evidence inside the ledger itself, signed by no one but the chain, which is D, and is his to open (below). No case of `cases.md` is left without a route: 4.4's and 4.5's evidence is the authority's log under A, or D's record if he opens it.

**D, for his sight, if he wants the why in the ledger.** D leads if evidence weighs above 0.333. That is a reading of R-9 ("by whom and why") he can make and the study cannot. If he takes it, the proposed text is:

> *C-B4, Interface, today:* "a **verified identity**: issuer and subject together, with claims or groups;"
>
> *Proposed, a sentence added after the three replies:* "With a verified identity, the authority binding may return a verification record under names it declares: what it checked, such as a key's id, each credential's issuer and kind, a validity window and a status read with its instant. The record holds no credential, no value that authorises a call and no digest of the credential. The base carries it in the call's event as a declared extension of the bundle, and no check reads it."
>
> *Test form:* "A stub binding that returns a record: the call's event carries it, covered by the content hash (C-B3.4), and a search of the event for the credential and for a digest of it finds neither. The same call under a binding that returns no record: the same decision, and no record in the event."

The bundle's actor field ("Never the credential") and C-B4.4 stand unchanged under D.

### The signature over the call

I1 found that C-B4 gives the authority "a plain value the actor presents", not the call, so a signature over the call needs the credential to carry what it signs (`cases.md`, 4.4). The sources settle where each half of the check sits. A verifier of an HTTP message signature rebuilds the signature base from the message it received (E-1, 1.2), and DPoP's server checks the proof's method and URI against its own request (E-2, 4.3). So two checks, not one: that the signed parts are the request received, and that the signature over them is good.

- **The check of the signed parts is a wire check, the MCP adapter's (C-B5.21).** *Pros:* the adapter holds the request, as E-1 and E-2 require, and C-B5.21 already names "what the transport authenticates" as the adapter's; the core is unchanged. *Cons:* over Streamable HTTP every call is a POST to one endpoint (E-3), so DPoP's coverage (method and URI, E-2, 4.2) cannot tell one move from another, and a signature must cover a digest of the content (E-1, section 7.2.8); over standard input and output there is no HTTP message, and the credential must carry a signed digest of the call's content in a form the binding and the adapter share.
- **The signature itself is the authority's (C-B4), unchanged.** The adapter passes the credential, the signature with the signed parts, to identification unchanged (C-B5.21), and the binding verifies it against its key registry. Where the adapter finds that the parts are not the request, it drops the credential, and identification refuses the call as not verified, which is the behaviour C-B5.21's test form already asks of a wire that drops the credential. *Pros:* no new refusal type; C-B4.8 holds, since only the binding knows the form. *Cons:* the adapter and the binding share a digest form, a physical agreement the custodian declares.
- **Not taken: the authority handed the call.** *Pros:* the binding checks everything, as an RFC 9421 verifier with the message does, and no digest form is shared with the adapter. *Cons:* widening C-B4's interface to offer the call, or its digest, beside the credential would put the request's content before the authority and change C-B4's meaning, when the adapter already holds the request.

**A reading for his sight (R-15).** Whether "the wire's own checks" in C-B5.21 reach the check that a credential's signed parts are the request received. Today's text has the adapter pass the credential unchanged, so the drop on failure is new under either reading, and under a narrow reading the check is too. This sentence is proposed:

> *C-B5.21, today:* "The wire's own checks (what the transport authenticates, origin and host checks, the token's audience, the tool list's framing) are the MCP adapter's, never the core's."
>
> *Proposed, added:* "Where a credential signs parts of the request, the check that they are the request received is one of them; where it fails, the adapter drops the credential."
>
> *Test form:* "A stub credential signing the digest of one request, sent with another: refused credential not verified. Sent with its own request: identified; in both, the authority stub is unchanged, and on the mismatch it receives no credential."

Under A, nothing of the signed request outlives entry; under D, the record may name the key that signed it.

### Revocation and expiry while a move is queued

**The question.** A membership, group or credential is revoked, or expires, after entry has identified a call and before its move settles. Two windows: from entry to the request's resolution, while it waits with its actor and roles (C-B5.29); and from actuation to receipt, while the move is queued with status unknown (C-B5.16). Today a token is judged at arrival: one that expires in flight is not verified (`cases.md`, 4.3). After entry, a revocation bears on the actor's next call only. An actuation already sent cannot be recalled, since only a receipt changes its status (C-B5.16). A guard cannot refuse a revoked actor, because it reads nothing about the actor (C-P2.6).

| Id | Option | Pros | Cons |
|---|---|---|---|
| R1 | **Entry's binding stands for its call (today)**; the window is bounded by the authority's freshness, which the custodian declares: token life, introspection caching (E-4), a status list's `ttl` (E-6) | Nothing kept; replay-stable; no text; each authority tunes its own window | A revoked role still resolves the requests it made before the revocation, and its queued moves settle |
| R2 | **Identified again at resolution** | Narrows the first window to the wait for resolution | The credential must wait with the request, against C-B5.29, and in the engine's blocks (M7a, G-R2); the second window stays open |
| R3 | **A revocation signal to the base**: the custodian's authority sends an event naming the actor (E-5's `session-revoked`, `credential-change`), and the base refuses that actor's requests still waiting | Closes the first window with an adopted standard; the waiting requests already carry their actor | A new signal kind and a withdrawal, which are new machinery in C-B5's sequencing and his to rule; the second window stays open; the base learns revocations, not only identities |

| Id | Criterion | Trace | Weight |
|---|---|---|---|
| V1 | Nothing kept beyond the call's own record | C-B4.4, C-B5.2, C-B5.29 | 0.35 |
| V2 | The window in which a revoked membership still acts | glossary *identity* (actions an identity lacks); WP38 Purpose | 0.30 |
| V3 | Replay from the record alone | C-B5.16, C-P4.6; M7a | 0.15 |
| V4 | No new machinery in the base; the slot open | C-B4.8, R-12, R-15; WP38 R-3 | 0.20 |

| | R1 | R2 | R3 |
|---|---|---|---|
| V1 | 5: the credential dropped at entry | 1: the credential waits, and enters the blocks | 4: nothing new kept; the signal names an actor, which the base records as data |
| V2 | 2: open from entry to settlement, narrowed only by the authority's freshness | 4: closed up to resolution | 4: closed up to resolution, for the custodians who send the signal |
| V3 | 5: replay reads carried actors and roles | 2: a replay cannot ask the authority again (M7a), so the recorded answer must be kept, beside the credential | 4: the signal is recorded and replayed like any signal |
| V4 | 5: none | 2: C-B5.29 changes meaning | 1: a signal kind and a withdrawal are added to C-B5 |
| **Total** | **4.10** | **2.25** | **3.40** |

| Criterion (base) | Flip point of the leader (R1) |
|---|---|
| V1 (0.35) | none |
| V2 (0.30) | above 0.481, R3 leads |
| V3 (0.15) | none |
| V4 (0.20) | below 0.030, R3 leads |

- **Random weights** (20,000 draws, seed 4): R1 85.0%, R2 0.5%, R3 14.5%.
- **Cell shifts** (20,000 draws, seed 4; a tie shares the draw): R1 78.2%, R2 0.0%, R3 21.8%.

**Pick: R1.** The custodian bounds the window through its authority: short-lived tokens, a short or no introspection cache (E-4), a status list's `ttl` (E-6). A game that needs a revoked player's queued moves undone declares a deviation or a compensating move for an operator, as for any move it regrets. **What it leaves open:** the window from entry to settlement, which R3 would close up to resolution. R3 leads only if that window weighs above 0.481, and it is the form to bring him if a game shows the need.

**H16, read with it.** R1 holds under each of H16's options. A revocation after entry changes none of them, because none asks the authority again at settlement, and each records at most what was bound at entry. Under (b), the settled entries carry the roles bound at entry even if one was revoked since. That is a true record of the call, not a grant read later, since no check reads it. Under (a), the entries name the base, and the call's actor is a key in the payload. Under (c), the actor alone. Which of these he takes is H16's, and this page takes none.

### Key rotation

**The question.** A player signing with keys rotates them. Whether the actor survives depends on what the binding makes the subject (C-B4.3). If it does not, the move identities (C-B5.26), held answers (C-B5.5, C-B5.36) and the ledger's attribution split between two actors for one player.

| Id | Option | Pros | Cons |
|---|---|---|---|
| K1 | **The key as subject** (its thumbprint, E-8) | No registry needed to name the actor; an old signature names its key | Each rotation makes a new actor, losing identities and held answers; roles follow only if the registry gives the new key the same claims |
| K2 | **An account as subject, with a key registry** the custodian keeps: a key set per account, chosen by `kid` during rollover (E-8) | Rotation keeps the actor; a mature, simple form; the registry, the authority's store, also holds seen nonces (`cases.md`, 4.4) | Who may add a key is the registry's enrolment rule, so a handover through the account is a handover of the actor; verifying an old signature needs retired keys kept with their windows (E-7, 9.7) |
| K3 | **A DID as subject**, keys rotating under it (E-7, B.11) | The `id` does not change for the document's life; a standard with a resolution process | A handover of keys is indistinguishable from a rotation (E-7, B.12, 9.16); an old signature stands only where the method serves its history (E-7, 9.8) |

| Id | Criterion | Trace | Weight |
|---|---|---|---|
| P1 | The actor is the same across a rotation | C-B4.3; C-B5.5, C-B5.26, C-B5.36 | 0.40 |
| P2 | A handover or compromise does not pass for a rotation | E-7, 9.16 and B.12; C-B4.1 | 0.20 |
| P3 | A signature made before a rotation can still be checked (needed only under B or D's key id) | E-7, 9.7 and 9.8; criterion 2 above | 0.15 |
| P4 | Adopted, and no standard imposed on a game | C-B4.8; WP38 R-3 | 0.25 |

| | K1 | K2 | K3 |
|---|---|---|---|
| P1 | 1: every rotation is a new actor | 5: the account stays the subject | 5: the DID stays the subject (B.11) |
| P2 | 3: a handed-over key keeps its actor; a new key is plainly new | 3: the registry's enrolment rule decides, and it can require proof from the old key or the account | 2: B.12 and 9.16 say the keys alone cannot tell |
| P3 | 4: the thumbprint names the key, which checks the signature if kept | 3: the registry must keep retired keys with their windows | 3: only where the method serves versions (9.8) |
| P4 | 4: a plain JWK; every binding can do it | 4: JWK sets, the custodian's registry | 3: a DID method and resolver, one ecosystem among several |
| **Total** | **2.60** | **4.05** | **3.60** |

| Criterion (base) | Flip point of the leader (K2) |
|---|---|
| P1 (0.40) | below 0.059, K1 leads |
| P2 (0.20) | none |
| P3 (0.15) | above 0.653, K1 leads |
| P4 (0.25) | none |

- **Random weights** (20,000 draws, seed 4): K1 20.2%, K2 79.8%, K3 0.0%.
- **Cell shifts** (20,000 draws, seed 4; a tie shares the draw): K1 0.3%, K2 81.4%, K3 18.3%.

**Pick: K2 as the default the custodian's binding declares, with K3 where the custodian's players already hold DIDs; K1 never where an actor must outlive a key.** The base needs nothing: C-B4.3 already makes the subject the binding's choice, and a stable subject is what keeps the actor. The key registry is the authority's store, not the base's (C-P5.2 bounds the roles slot only). Under A, no signature outlives entry, so P3 matters only if he opens D and its record names a key. **Left open:** a handover through the account (K2) or through the keys (K3) hands over the actor; the registry's enrolment rule and the custodian's proofs are the guard, and no clause of the base can be.

## Losing options and what would reopen them

- **D (entry's verification record), 4.00.** Reopen if he reads R-9's "why" to cover why the roles were bound (criterion 2 above 0.333), or if he reads C-B3's declared extensions as already admitting the record, so that no sentence is needed. The proposed text above is then the change, with its test form. This page marks it for the synthesis as T2's optional item for his sight, beside the C-B5.21 sentence, which the page proposes outright. A variant answers D's main con: the authority signs the record, as a signed introspection answer does (E-10). Criterion 2 rises to 5 where the authority signs and criterion 3 falls to 3, since not every authority can; D stays at 4.00.
- **C (the hash kept), 3.55.** Reopen for a custodian whose players keep their own signed requests and who wants the ledger to commit to them. It would come as a declared extension under D's sentence, holding only per-call signed requests, never a bearer credential's digest (M7a's (f)).
- **B (the signed request or presentation kept), 2.45.** Reopen only if a game needs evidence checkable without trusting the rig, and the credentials are non-bearer and hold no personal data. It needs C-B4.4 and C-B5.29 changed, and would be a new trade, with the chain's immutability weighed against erasure.
- **R3 (a revocation signal), 3.40.** Reopen if a game shows the window from entry to resolution matters (V2 above 0.481), with CAEP's events (E-5) as the adopted form. It is new machinery in C-B5's sequencing, for his ruling.
- **R2 (identified again at resolution), 2.25.** Reopen only if C-B5.29's drop at entry is itself reopened.
- **K3 (a DID as subject), 3.60.** Not a loser for a custodian whose players hold DIDs: it is the binding's choice there, with B.12's handover risk stated. **K1 (the key as subject), 2.60:** reopen for a game whose actors live no longer than a key, such as a pseudonymous game (`cases.md`, 4.7).
- **Past trades.** The roles study's criterion 3 (`notes/mission-3/design/trade-studies/roles.md`) and WP35-M7a's trade (`credentials.md`, section 3) are unchanged under A: nothing more is kept. Under D, the roles study's criterion 3 would read an event carrying the record, and every option there shares it, so no cell moves. H16 is not decided here.
