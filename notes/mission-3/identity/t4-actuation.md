# Trade T4: the identity an actuation runs under

| | |
|---|---|
| **Status** | WP38's trade T4, a page of deliverable D-2 (`work-packages/WP38-scope-of-work.md`, G2; R-1, R-3, R-4, R-9), written by unit I4 under `work-packages/briefs/wp38-i4-brief.txt`; its trace is `work-packages/WP38-I4-trace.md`. Written on Fri 01 Jan 2027 from 12:43 (`TZ=America/New_York date`). A recommendation for the ACE; nothing here is adopted. No contract, `spec/` file or test is edited; the one change the pick needs is proposed text, for his sight |
| **Read at** | `WP38-I4` at `e6909e1d8`; the contracts as merged in `notes/mission-2/architecture/contracts/`: C-B1 (Version 0.7), C-B4 (Version 0.1), C-B5 (Version 0.18), C-B3 (Version 0.10) |
| **Level** | Logical: what the actuation carries and under whose identity the system of record sees it act; the physical builds are named because they are what the custodian binds |

## Question

Under whose identity does an actuation act on the system of record: the actuator's own, which the custodian provisions (today); the player's, delegated by token exchange; or whichever each actuator declares in the binding?

- **The gap.** At 12:21 (`work-packages/MISSION-3-decisions.md`) he was told that players cannot take actions their identities lack inside the game, with a gap at actuation: a provisioned actuator acts under its own identity. The game's grants decide what a player may ask; the actuator's provisioned scope decides what the system of record lets it do. Where the player's own standing in the system of record is narrower than the actuator's scope, the actuation can do there what the player could not.
- **Serves.** C-B1 (Version 0.7): each actuation carries the player it serves, what was asked, its two instants and its key (C-B1.15); the adapter acts only through its declared affordances and the custodian may enforce stronger rules (C-B1.9); a decline leaves the write's declared status (C-B1.7); a receipt may come late or not at all (C-B1.14). C-B4.4 and C-B5.29: no credential kept; it is dropped at entry. C-B5.27: a late receipt settles its move. MISSION-3.md R-6 (an actuation carries the move and player it serves) and R-10 (identity may be inherited from the tools the game acts on).
- **From I1** (`cases.md`, 4.6): an actuator acting under its own provisioned identity is not a player; the identity an actuation runs under is sent here. From T3: under its delegated option the actor is the principal, so the actuation's player is the principal.
- **H16** (`notes/mission-3/design/whole-design-review.md`) asks whether a queued move keeps its actor and roles until its receipt. The actuation is sent at the resolution that admits the move, when C-B1.15 already gives it its player, so no option here waits on H16 to act; H16 bears only on the entries raised at a late receipt.
- **Not decided here.** Linking the game's identity to the system of record's (T1); a player's standing revoked while a move waits (T2).
- **Old table.** None: this trade is new. The design record's actuator study (`notes/mission-3/design/trade-studies/actuator.md`) traded the write, the key and the position, not the identity; its finding 2 (the actuation did not carry its player) became C-B1.15. It is not reopened and no cell of it moves.

## Sources

Public documentation, read on Fri 01 Jan 2027 between 12:36 and 12:43, as on T3's page; U-6 read at 12:58. U-5 is cited as WP35 read it, not re-read.

| # | Source | What it shows, for this page |
|---|---|---|
| U-1 | IETF, [RFC 8693, OAuth 2.0 Token Exchange](https://www.rfc-editor.org/rfc/rfc8693) | Delegation (1.1); a subject token and an actor token (2.1); the `act` claim (4.1); `may_act` (4.4), a claim inside the subject token set by its issuer, not a rule the token service applies; the `subject_token` is required (2.1); issuance is at the authorization server's discretion |
| U-6 | IETF, [RFC 7523, JWT Profile for OAuth 2.0 Client Authentication and Authorization Grants](https://www.rfc-editor.org/rfc/rfc7523) | A signed JWT as a grant (2.1): `iss` the issuer, `sub` the party the token is requested for, `aud` the authorization server, which rejects a bad signature, a wrong audience or an expired JWT (3); issuer, keys and subjects are agreed out of band, with no user-approval step |
| U-2 | GitHub, [Authenticating with a GitHub App on behalf of a user](https://docs.github.com/en/apps/creating-github-apps/authenticating-with-a-github-app/authenticating-with-a-github-app-on-behalf-of-a-user) | One app, two identities: as an installation its acts are attributed to the app; with a user access token they are attributed to the user, with the app shown, and reach only what both the user and the app may reach |
| U-3 | Kubernetes, [User impersonation](https://kubernetes.io/docs/reference/access-authn-authz/user-impersonation/) | A privileged caller, holding the `impersonate` verb for a named user, has its request authorized as that user, and the page warns that this allows any action as that user; the audit event names both |
| U-4 | AWS IAM, [Monitor and control actions taken with assumed roles](https://docs.aws.amazon.com/IAM/latest/UserGuide/id_credentials_temp_control-access_monitor.html) | A role session may carry a source identity, fixed for the session and present in every request and in CloudTrail: the service's own identity acts, and the person behind it is recorded |
| U-5 | IETF, [RFC 6750](https://www.rfc-editor.org/rfc/rfc6750#section-5), section 5 (WP35's P-5) | A bearer token works for whoever holds it; keep it from stores and logs and give it a short life, which also fails a later re-verification |

byoo's own: the glossary's *actuation*, *hookup*, *binding*, *custodian* and *player*; `cases.md`; WP34's hookup criteria (`notes/mission-3/research/hookup-layer/README.md`, criterion 2: the custodian provisions each hookup and holds its credential) and its platform reading (`platforms.md`, S-A2: a Slack bot token from the environment); WP35's credentials page (`notes/mission-3/research/mitigations/credentials.md`, sections 2 and 3).

## Alternatives

| Id | Option | Concretely |
|---|---|---|
| P | **Provisioned** (today) | Every actuator acts under its own identity, which the custodian provisions, holds and bounds (WP34's criterion 2). The actuation carries its player as data (C-B1.15); the adapter may pass it to the system of record as a label where one is taken (U-4's source identity), which records and does not bound |
| D1 | **Delegated, the player's token carried** | Entry exchanges the player's credential for a token for the system of record, naming the player as subject and the actuator as actor (U-1), and the request waits with that token until its actuation |
| D2 | **Delegated at actuation, for every actuator** | The base requires each actuation to act as its player: the actuator presents, at a token service the system of record trusts, a subject token naming the player C-B1.15 carries, one it is trusted to mint, with its own as the actor token (U-1 2.1); or a JWT grant with the player as `sub` (U-6); or it impersonates per request, as U-3's `impersonate` verb allows. Which actuator may name which player is the custodian's rule at that service. The system of record checks the player's standing (U-2's overlap). No player's credential is kept |
| B | **Declared per actuator, in the binding** | Each actuator's hookup declares at assembly, for each write, the identity its actuation runs under: its own (P), or the player's by D2's exchange where the system of record affords it. A bare binding declares nothing and runs as P. The declaration is readable at assembly, so the designer and governance can see where an actuation acts beyond its player |

### Pros and cons

- **P, provisioned.**
  - Pro: as built; no player's credential is kept, and the actuator's credential is the custodian's to renew, revoke or replace with the game unchanged, so a late receipt, a queued move and a restart are untouched.
  - Pro: binds any system of record, those with no delegation included (S-A2).
  - Con: the gap stays: the system of record sees the actuator, so the player's own standing there bounds nothing, and only the game's grants stand between a player and the actuator's scope.
  - Con: the player reaches the system of record's record only as a label, where the adapter passes one.
- **D1, the player's token carried.**
  - Pro: the system of record checks and records the player itself.
  - Con: a credential is kept from entry to actuation, against C-B4.4 and C-B5.29; on the engine it would enter the block store, the gap WP35 closed (`credentials.md`, section 1).
  - Con: the token expires while a move is queued or a write deferred, and a replay cannot exchange again (U-5).
- **D2, delegated at actuation, for every actuator.**
  - Pro: closes the gap wherever it runs: the system of record checks the player's standing, as U-2's user token does, and records both.
  - Pro: keeps no player's credential: C-B1.15's actor is enough.
  - Con: required of every actuator, it refuses every system of record without delegation (S-A2), and every rig needs a token service the system of record trusts and that knows the game's players (T1).
  - Con: it is a rule the base would impose on hookups, against C-B1.9's "the base requires none".
- **B, declared per actuator.**
  - Pro: closes the gap where the system of record affords delegation, and names it where it does not, so a designer can match a grant to the actuator's scope, or governance refuse the binding.
  - Pro: the slot stays open: each custodian's hookup declares, and a bare binding is today's.
  - Con: adds one declaration to C-B1's assembly face, for his sight.
  - Con: where an actuator declares its own identity the gap is seen, not closed.

## Criteria and weights

| Id | Criterion | Traces to | Weight |
|---|---|---|---|
| 1 | **The player, end to end.** The actuation carries its player, and the system of record's own record shows it | C-B1.15; MISSION-3.md R-6; glossary *actuation* | 15 |
| 2 | **No action beyond the player's identity.** The system of record's check applies to the player, so an actuation cannot do there what the player could not | 12:21 (the gap at actuation); MISSION-3.md R-10 | 20 |
| 3 | **Nothing kept.** No player's credential is held past entry | C-B4.4; C-B5.2, C-B5.29; `credentials.md` | 20 |
| 4 | **Late receipts, queued moves, replay.** What the actuation needs is still valid when it goes, and settling is unchanged | C-B1.14; C-B5.27; H16 | 10 |
| 5 | **Contracts as written.** No clause's meaning changes | C-B1; C-B1.9; MISSION-3.md R-15 | 10 |
| 6 | **The slot open.** Any system of record and any authority; the custodian's hookup declares | C-B1.9; C-B4.8; WP38 R-3; WP34's criterion 2 | 15 |
| 7 | **Adopted, not invented.** Rests on a public standard or a mature practice | MISSION-3-decisions, 31 Dec 2026, 19:33; U-1 to U-4 | 10 |

The weights sum to 100. Criteria 2 and 3 carry the two halves of the 12:21 row (players cannot act beyond their identities; nothing is kept) and weigh most.

## Scores

Scale 1 (poor) to 5 (good). Totals are weighted means.

| | P | D1 | D2 | B |
|---|---|---|---|---|
| 1 | 3: carried to the adapter (C-B1.15); in the system of record only as a label, where afforded (U-4) | 5: the system of record's token names the player | 5: as D1, the actuator named as actor (U-2: the user, with the app shown) | 4: as D2 where declared; as P elsewhere, and the declaration says which |
| 2 | 2: the actuator's scope bounds it, not the player's standing | 5: the system of record checks the player's own token | 4: the system of record checks the player; not 5, since the token service trusts the actuator to name any player it may act for (U-3's warning) | 3: as D2 where declared; where not, the excess is declared and can be matched by the game's grants |
| 3 | 5: nothing of the player's is held | 1: a token held from entry to actuation | 5: the actor from C-B1.15 alone | 5: as D2 and P |
| 4 | 5: the actuator's credential is independent of any move | 2: a token expires while a move waits; no exchange on replay (U-5) | 4: exchanged at actuation; a player withdrawn at the system of record meanwhile declines the write (C-B1.7), a new path but a declared one | 4: as D2 where declared |
| 5 | 5: as built | 1: C-B4.4 and C-B5.29 change | 2: a new clause requiring every actuation to act as its player, against C-B1.9 | 3: one declaration added to C-B1's assembly face; a bare binding unchanged |
| 6 | 5: any system of record | 2: every system of record must take the authority's delegation, and entry must know each actuator's audience | 1: a system of record without delegation cannot be bound (S-A2) | 5: each hookup declares what its platform affords |
| 7 | 4: every hookup WP34 read holds its own credential; U-2's installation identity | 3: RFC 8693, but the base exchanging tokens departs from "it authenticates no one" (C-B4) | 3: RFC 8693, U-2, U-3, but no practice requires it of every integration | 4: U-2 is this choice, made per app: installation or user |
| **Total** | **4.00** | **2.85** | **3.60** | **4.05** |

## Robustness

Method: as T3's page, with `tests/scripts/trade_study_checks.py`: Python `random`, seed 4; single-weight sweeps in closed form; 20,000 draws of weights and 20,000 of cell shifts; totals to nine decimals, and a tie shares the draw.

B leads P by 0.05 at the base weights (4.05 against 4.00); D2 is third at 3.60, D1 last at 2.85.

| Criterion (base) | Flip point of the leader (B) |
|---|---|
| 1 (15) | below 10.53, P leads; above 41.38, D2 leads |
| 2 (20) | below 15.79, P leads; above 44.83, D2 leads; above 54.29, D1 leads |
| 3 (20) | none |
| 4 (10) | above 14.29, P leads |
| 5 (10) | above 12.20, P leads |
| 6 (15) | below 4.23, D2 leads |
| 7 (10) | none |

- **Random weights** (20,000 draws, seed 4): P 62.6%, D1 2.3%, D2 10.2%, B 24.9%.
- **Cell shifts** (20,000 draws, seed 4; a tie shares the draw): P 34.7%, D1 0.0%, D2 7.1%, B 58.2%.
- **The close call is B against P, and it is close.** They differ on four criteria: B gains a point each on 1 and 2 (the player at the system of record), P a point on 4 and two on 5 (nothing new to settle, no text). The weight draws favour P and the cell draws B. One fair cell flips the lead: P's criterion 7 at 5 gives P 4.10, and B's criterion 5 at 2 gives B 3.95. What holds in every sweep: D1 leads only where the gap weighs above 54.29, and D2 only where it weighs above 44.83 or the player's attribution above 41.38.
- **What the pick rests on.** The 12:21 statement: criterion 2 is held at 20 because it is the gap he was told of. Below 15.79 the study would keep P and name the gap in the custodian's guide alone.

## Recommendation

**B: each actuator declares, in the binding, the identity its actuation runs under, its own or its player's by token exchange at actuation; with nothing declared, its own, as today.** No player's credential is kept in either case: the exchange, where declared, is the actuator's, with the player C-B1.15 already gives it. What each party declares:

- **The custodian's hookup** declares, per write, its own identity or the player's. Under the player's, the custodian runs or binds a token service the system of record trusts, whose rules say which actuator may name which of the game's players, and links the game's identity to the system of record's (T1). The custodian's guide gains these lines (for S).
- **The game** declares nothing new. A designer reading an actuator that acts under its own identity can narrow the grant of that write to the roles whose holders the actuator's scope suits; governance may refuse such a binding. The game is the same whatever binding fills it.
- **The authority binding** is unchanged: it verifies at entry, and the credential is dropped there.

**Cases left open.** A system of record without delegation (S-A2) keeps the gap, declared. An actuation under the player's identity whose player's standing at the system of record is withdrawn before the actuation goes: declined with its declared status (C-B1.7), which the system of record decides, not the base. Under T3's C the player is the principal, so the agent is not named at the system of record unless the token service nests it (U-1 4.1, informational). Whether the actuation's entry in the ledger names the identity it ran under is C-B3's bundle and is not proposed: the declaration is readable at assembly.

### Proposed text for his sight

**C-B1's interface, first bullet.** Today: "At assembly it declares, for each kind it serves, what the system of record affords (read, write, observation; F-I3), each write's consistency scope and whether it can resume observation." Proposed: "At assembly it declares, for each kind it serves, what the system of record affords (read, write, observation; F-I3), each write's consistency scope, whether it can resume observation, and, for each write, the identity its actuation runs under: the adapter's own, which the custodian provisions, or the actuation's player's, by a delegation a token service the system of record trusts grants at actuation; with none declared, the adapter's own."

**A new invariant, C-B1.18 (proposed).** "Each write's declared identity is the one its actuation runs under. Under the player's, the adapter acts for the player the actuation carries (C-B1.15) and holds no credential of that player's (C-B4.4); a system of record that refuses the player declines the write, which leaves its declared status (C-B1.7). The base reads the declaration and requires neither identity (C-B1.9)."

**Its test form.** "Two actuator stubs, one declaring its own identity for a write and one the player's: both assemble, the assembled game lists each write with its declared identity, and each stub records the identity declared and the actuation's player. Under the player's, a stub system of record that refuses that player declines the write with its declared status, and the base refuses no move for it; no credential of the player's appears in the stub, in any refusal or in any event. A stub declaring nothing runs under its own identity."

**Its place.** The binding, *may*; the bare binding is today's. It touches C-B1's interface and adds C-B1.18; it touches no clause of C-B4 or C-B5. Numbered C-B1.18 because G5b proposes a C-B1.17; the two do not conflict in substance.

## Losing options and what would reopen them

- **P, provisioned, undeclared.** It stays the default of B. Reopen as the pick if he declines the text (the declaration then lives only in the custodian's guide), or if criterion 2 weighs below 15.79.
- **D2, required of every actuator.** Reopen if the systems of record byoo's games bind all afford delegation, and a game must be sure that no actuation acts beyond its player; it would need a clause in C-B1 requiring it, against C-B1.9's "the base requires none". No text is drafted.
- **D1, the player's token carried.** Reopen only if a system of record must see the player's own credential, not a delegation; it would change C-B4.4 and C-B5.29 and bring back the stored credential WP35 closed. No text is drafted.
