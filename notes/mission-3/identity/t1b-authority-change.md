# T1b: a change of authority during play

| | |
|---|---|
| **Status** | WP38's trade T1b, a page of deliverable D-2 (`work-packages/WP38-scope-of-work.md`, G2; R-1, R-3, R-4, R-9), written by unit I2b under `work-packages/briefs/wp38-i2b-brief.txt`, on the ACE's call of Fri 01 Jan 2027, 12:52 (`work-packages/WP38-decisions.md`); its trace is `work-packages/WP38-I2b-trace.md`. A recommendation for the ACE; nothing here is adopted. Written on Fri 01 Jan 2027 from 13:03 (`TZ=America/New_York date`) |
| **Input** | T1's finding (`notes/mission-3/identity/t1-authorities.md`, Findings): changing the authority after play begins makes every player a new actor, and no clause covers it. The review widened it (F6): a change of the value returned as the subject does the same as a change of issuer |
| **Read at** | The branch `WP38-I2b`, cut from `WP38-I2` at `ab531d0c8` with `dev` merged in (`3d9d47ba9`); the contracts as merged in `notes/mission-2/architecture/contracts/` |

## Question

A rig's authority is rig-level (C-B4's interface), and the actor is the issuer and subject the authority returns (C-B4.3). When a custodian changes what stands behind the rig after play has begun, how is the change made? The changes in view are: a move from a direct provider to a broker, or between brokers; a change of the binding's declared issuer; and F6's widened case, a change of the value returned as the subject with the issuer kept (public to pairwise, a client's sector (S-9, 8.1), Dex's `useLoginAsID` (S-8)).

- **What the change strands.** Walked against the clauses, with every player renewed as a new actor:
  - *Move identities (C-B5.26, C-B5.36).* The base keeps each spent identity under its actor, by default while its case is held. A player who retries, under the new actor, a move whose reply was lost makes a new move, decided on its merits, and it actuates a second time unless the game's admissibility refuses it.
  - *Held answers (C-B5.5, C-B5.34).* An execute's answer is held under the old actor for the identity's span, and no new actor can read it.
  - *Queued moves (H16; C-B5.27).* A receipt settles its move by key whatever the actor. Under H16's option (a), the settled entries name the base, with the old actor as a key in the payload; under option (b), they carry the old actor and roles. Either way, the move is attributed to an actor the player no longer has.
  - *The ledger (C-B3.1, C-B3.3, C-B3.8).* Every event carries its actor, the issuer and subject (the bundle's *actor*; `spec/`'s `<iss>#<sub>`, PD-7), so one player's entries split at the change, and a change of issuer shows. What does not show is which new actor continues which old one (no field names the authority binding; C-B3.3's versions name the parts and the game), nor F6's change with the issuer kept, which reads as new players arriving.
  - *The roles slot (C-P5.2, C-B4.8).* It holds no identity, so nothing in it is stranded. If the new authority's claim names differ, only the mapping is revised.
- **What the base can see.** Each call's issuer and subject, but nothing to compare them with: it keeps no identity (C-B4.4; C-B5.36's keys aside), and the interface has no field for the binding's issuer or the form of its subject, so a changed authority and new players look alike. Any rule about the change is therefore the custodian's, unless a contract gives the base something to compare.
- **Not decided here.** Whether H16's queued move keeps its actor (his ruling); revocation while a move waits (T2).

## Sources

- The cases' sources, cited by their numbers in `notes/mission-3/identity/cases.md`, section 3: S-8 (Dex's GitHub connector: GitHub's internal id by default, or the login with `useLoginAsID`), S-9 (OIDC Core; section 8.1 read again before 12:59 under T1's review: the sector is the host of the registered redirect URI, or of a `sector_identifier_uri` the client registers), S-11 (Keycloak's brokering).
- T1's sources, cited by their numbers in `t1-authorities.md`: T-3 (Dex: the `federated:id` scope returns the connector's id and the user id the upstream provider assigned) and T-4 (Keycloak: at the first login, a user with the same email or username is asked to confirm the link, then verified by email or by re-authenticating).
- Contracts read, not edited: C-B4's interface, C-B4.3, C-B4.4, C-B4.8 (`bindings.md`); C-B3's interface, C-B3.1, C-B3.3, C-B3.8 (`bindings.md`); C-B5.5, C-B5.16, C-B5.26, C-B5.27, C-B5.34, C-B5.36 (`adapter.md`); C-P5.2, C-P4.12 (`parts.md`). H16 (`notes/mission-3/design/whole-design-review.md`). Mission R-9, R-13. WP37's drain, T-1's R0 (`notes/mission-3/response-paths/a-trade.md`).
- No new public page was needed. No tool was installed or run, and no sign-in or credential was used.

## Alternatives

| Id | Option | Concretely |
|---|---|---|
| A | **Refuse the change while any case is open** (the ACE's (a)) | The custodian changes the authority only when the rig holds no open case |
| M | **Keep the old actors in the authority** (the ACE's (b), with federation as its light form) | The new binding returns each known player's old issuer and subject. By federation, where the broker passes on the upstream id the old binding used: Dex's `federated:id` gives the upstream user id (T-3), and the binding declares the old issuer. Otherwise by a mapping the custodian keeps in the authority, built from links the person confirms by signing in at the old authority (T-4's re-authentication), not by email alone. A player it cannot match gets a new actor |
| F | **Change freely** (the ACE's (c)) | Every player becomes a new actor at the change, and the ledger's actors change with it |
| R | **A new rig** | The old rig keeps the old authority until its cases end; a new rig of the game, with the new authority, opens new cases (R-13: two rigs, separate state) |
| Q | **Change at quiescence** | The custodian drains the rig (WP37's T-1 R0: stop calls, let receipts settle, read the rig's state for no queued move and no unknown status), then changes; every player becomes a new actor, with nothing in flight |

- **A.** Pros: nothing is stranded; nothing to build. Cons: a game whose cases stay open never changes its authority; the base cannot check the rule; a player is still two actors across cases.
- **M.** Pros: the base sees no change at all, so move identities, held answers, queued moves and the ledger's attribution all continue; federation needs no table. Cons: a table is an identity store, though the authority's and not the base's; a wrong match gives one player's actor to another, a reassignment under T1's proposed C-B4.3 text; federation fails where the upstream id itself changes (`useLoginAsID`, public to pairwise); a link confirmed by email alone vouches only for the address's present holder (T-4; T1's H), so it can pass an old subject to a new holder; and the ledger's issuer then names the old authority for calls the new one verifies, so no entry shows the change.
- **F.** Pros: no procedure and no store; covers every change. Cons: a retry across the change can actuate twice; held answers are stranded; the ledger shows a change of issuer, but never which new actor continues which old one, and a change of the subject's value only as new players.
- **R.** Pros: each rig keeps one authority for its whole life, so nothing is stranded; covers every change. Cons: play splits across two rigs; a case that never ends keeps the old rig, and the old authority, running.
- **Q.** Pros: no queued move or unknown status crosses the change; an adopted procedure. Cons: spent identities and held answers stay under the old actors for their span (C-B5.36), so a retry can still actuate twice and an answer can still be stranded; play pauses while the rig drains.

**F6's widened case, option by option.** A, F, R and Q treat a change of the subject's value exactly as a change of issuer: A and R avoid the stranding, F and Q suffer it. M covers it only where the custodian can match old to new: federation does not, since the upstream id is what changed, but a confirmed link or a mapping does. For public to pairwise at one provider, the provider knows both values.

## Criteria and weights

Weights are points out of 100.

| Id | Criterion | Traces to | Weight |
|---|---|---|---|
| C1 | No move actuates twice across the change: a player's retry is still a repeat | C-B5.26, C-B5.36; mission R-5 | 20 |
| C2 | Held answers still reach their player | C-B5.5, C-B5.34, C-B5.36 | 10 |
| C3 | Queued moves settle with their actor recorded | H16; C-B5.27; C-B3.1 | 10 |
| C4 | One player stays one actor in the ledger | C-B4.3; C-B3.1; mission R-9 (by whom) | 15 |
| C5 | The base keeps no identity, and needs no new contract text | C-B4.4, C-P5.2; R-15 | 10 |
| C6 | Covers every change, F6's widened case included | T1's finding and F6; C-B4.8 | 10 |
| C7 | Open cases go on, in one rig | C-B5.16; mission R-13 | 15 |
| C8 | Adopted and light for the custodian | `MISSION-3-decisions.md`, 31 Dec 2026, 19:33; R-18 | 10 |

## Scores

Scale 1 (poor) to 5 (good). Totals are weighted means (maximum 5).

| | A | M | F | R | Q |
|---|---|---|---|---|---|
| C1 | 5: no open case, no spent identity to meet | 4: a matched player's retry is a repeat; an unmatched player's is a new move, as under F | 2: a retry under the new actor is a new move, refused only where admissibility catches it | 5: the old rig answers the old cases | 3: nothing in flight, but spent identities stay under the old actor (C-B5.36) |
| C2 | 5: none held | 4: read by each matched player; an unmatched player's stranded, as under F | 1: stranded under the old actor | 4: served by the old rig while it runs | 1: held for the span, under the old actor |
| C3 | 5: none queued | 5: the same actor | 4: settled by key; the old actor on the entries | 5: settled in the old rig | 5: none queued |
| C4 | 2: a new actor for the player's later cases | 4: unbroken for each matched player; an unmatched player split, and a wrong match joins two players in one actor | 1: split mid-case; a new issuer shows in the entries, the link from old actor to new does not | 2: split between rigs | 1: split mid-case, as F |
| C5 | 5: the custodian's rule; no text | 4: no text; a table, where kept, is the authority's store | 5: nothing | 5: nothing | 5: nothing |
| C6 | 4: covers all, but only as the custodian applies it | 4: every change the custodian can match; federation alone misses a changed upstream id | 5: all, badly | 5: all | 5: all, with its strandings |
| C7 | 1: never, for a game whose cases stay open | 5: no break | 5: no break | 2: cases split; the old rig runs on | 4: a pause to drain |
| C8 | 5: nothing to build | 3: federation adopted (T-3); a table is own code | 5: nothing | 3: two rigs run side by side for a time | 4: WP37's drain |
| **Total** | **3.85** | **4.15** | **3.30** | **3.80** | **3.35** |

### Before the review (at `e6890f262`), kept: the rows that differ; every other row is as above

| | A | M | F | R | Q |
|---|---|---|---|---|---|
| C1, C2, C4 | 5, 5, 2 | 5, 5, 5 | 2, 1, 1 | 5, 4, 2 | 3, 1, 1 |
| **Total** | **3.85** | **4.60** | **3.30** | **3.80** | **3.35** |

## Robustness

Method as in T1 (`t1-authorities.md`, Robustness), computed with `tests/scripts/trade_study_checks.py` (`breakpoints`, `draws`) and checked with its `number_problems` and `form_problems`. Seed 4, `random.Random(4)` fresh for each draw set; single-weight sweeps across 0 to 100 with the others scaled in proportion; random weights and cell shifts, 20,000 draws each, a tie sharing the draw.

M leads at 4.15, then A 3.85, R 3.80, Q 3.35 and F 3.30.

| Criterion (base) | Flip point of the leader (M) |
|---|---|
| C1 (20) | above 38.46, A leads |
| C2 (10) | above 30.77, A leads |
| C3 (10) | none |
| C4 (15) | none |
| C5 (10) | above 30.77, A leads |
| C6 (10) | above 33.33, R leads |
| C7 (15) | below 8.11, A leads |
| C8 (10) | above 21.74, A leads |

- **Random weights** (20,000 draws, seed 4): A 38.0%, M 45.5%, F 6.8%, R 9.2%, Q 0.5%.
- **Cell shifts** (20,000 draws, seed 4): A 11.7%, M 78.4%, F 0.1%, R 8.9%, Q 0.9%.
- **What the lead rests on.** M leads A by 0.30, resting on C4 and C7. It scores 4 on C1, C2 and C4 for unmatched players, and gives up C5, C8 and C6. It loses where C1 or C8 is weighted at about twice its base, C2, C5 or C6 at about three times, or C7 below 8.11. F and Q lead in no sweep, and each in under 7% of the weight draws.

## Recommendation

**M: when the custodian changes a rig's authority after play begins, the new binding keeps the old actors.** It does so by federation where the broker passes on the upstream id the old binding used (a move from GitHub direct to Dex in front of GitHub, with the old issuer declared). Otherwise it keeps a mapping in the authority, built from links each person confirms at the old authority. A player it cannot match becomes a new actor, as under F. Where the custodian cannot or will not keep the old actors, the next best arrangements are A (no open case) and R (a new rig for new cases). Changing freely (F) or at quiescence (Q) strands spent identities and held answers.

- **Declared.** The custodian declares the arrangement, and the authority binding declares the old issuer and where the old subject comes from. The game declares nothing; the mapping of claims to roles is revised only if claim names change (C-B4.8). No identity model is imposed (WP38 R-3): a game whose players are indistinguishable (T1's X) has nothing to keep, and its change is F with no loss.
- **Not met.** Old and new cannot be matched where the upstream id itself changed and the person never confirms a link. That player is renewed, with the strandings of F.
- **No contract text.** From the base's side, M is no change at all, and the returned subject is never reassigned so long as each match is confirmed at the old authority, or made by a provider that holds both values, never through an address that can pass to another (T1's proposed C-B4.3 text). The pick is a line for the custodian's guide, which S gathers.

## Losing options and what would reopen them

- **A (refuse while any case is open).** It is second, and it is the custodian's plain rule when no match can be made. Reopen if the base is to enforce it. That would take text letting the base compare: the binding declaring its issuer and the form of its subject, and the rig refusing to start under a changed declaration while its working state holds an open case (C-B5.16). It would be proposed for his sight then; today the base has nothing to compare. A also leads where C1 is above 38.46, C2 above 30.77, C5 above 30.77 or C8 above 21.74, or C7 below 8.11.
- **R (a new rig).** Reopen where play is naturally in seasons, so that cases end and no case runs on under the old authority. It leads where covering every change outweighs all else (C6 above 33.33).
- **F (change freely).** Reopen for a game whose players are indistinguishable, or which uses no move identities and no execute answers, since nothing is then stranded. The ACE's "the ledger showing the break" is met today for a change of issuer, and not for a change of subject value, nor as a link from old actor to new. A marker (the authority binding among the versions in force) would be new C-B3.3 text, proposed only if F reopens.
- **Q (change at quiescence).** Reopen if the span of spent identities and held answers ends with the queue (C-B5.36, C-P4.12: a ledger slot declaring a short span). Then a drain leaves nothing behind, and Q scores as A without the closed cases.
