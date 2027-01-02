# L4: a scope a person granted (C-P5.5), met in the firm

| | |
|---|---|
| **Status** | WP40's D-4 page for one finding of kind *cannot be said* (unit L4; `work-packages/WP40-scope-of-work.md`, G5, D-4, R-6, defaults 7 and 8). It stops at rung 1, so it proposes no contract text. The G4.2 review placed it there, as PM15 recorded (`work-packages/WP40-decisions.md`, Fri 01 Jan 2027, 21:11), and the candidate's base defect 18 is its listing (`notes/mission-3/design/candidate.md`, section 4). Written on Fri 01 Jan 2027 from 23:12 (`TZ=America/New_York date`); the trace is `work-packages/WP40-L4-trace.md` |
| **Finding** | The firm's row L4-7 (`notes/mission-3/games/firm/friction.md`), carried from level 2 to level 3 (`work-packages/WP40-G4.2-trace.md` and `WP40-G4.3-trace.md`, friction notes and "Left for the friction log") |
| **Read at** | `WP40-G4.3`'s tip, `b67c5c960`: C-P2 (Version 0.11) and C-P5 (0.2) in `parts.md`; C-K1 (0.2) and C-K2 (0.7) in `couplings.md`; C-B3 (0.11) and C-B4 (0.2) in `bindings.md`, all under `notes/mission-2/architecture/contracts/` |
| **Ladder** | WP37's (`WP37-scope-of-work.md`, amendments 5 and 6): rung 0, the machinery as built, with a guide; rung 1, a component filling existing slots; rung 2, a widened contract; rung 3, a new slot. It stops at the first rung that meets the need (WP40 default 8) |

## 1. The need

The second 16:50 row's fifth concept: every actor, person or agent, acts inside a scope a person granted, and an override is kept with its reason. The override half is said at rung 1 and exercised at level 3 (row L4-8): a SHOULD guard, and a `reason` parameter that rides in the firm record with the move. This page is about the other half.

In the firm, a scope is granted by a partner or by the person who holds the work, and it changes in play. An example, the designer's: an agent acting for ben may record time and deliver on the items assigned to ben, and on no other item, until ben withdraws it. The spike puts it this way: an agent is a player with a principal, acting inside a scope a partner granted (spike, section 3, participants; question 9). The glossary agrees: inside the game an agent is a player, with a known human principal (*agent*, *player*).

What the contracts say against it as a grant:

| Clause | What it says |
|---|---|
| C-P5.5 | The roles slot has "no hierarchy, constraint, attribute or delegation, and nothing that reads the case's history; those are future scope" |
| C-P5.2, C-B4.4 | The roles slot holds no identity and no assignment, and the base keeps none |
| C-K1.4 | A grant names an action and may name a stage; it names no parameter, observed state or case history |
| C-B4.5, C-B4.7 | The roles bound are exactly those the claims map to; nothing is inferred, "no hierarchy, attribute or delegation" |

So a grant cannot say "the agent ben granted, on ben's items". A grant is a (role, action, stage) row, declared once for the game.

## 2. The ladder

**Rung 0, the machinery as built: meets a fixed scope only.** A role per scope, such as a role granted only `deliver`, is mapped from claims the identity authority gives the agent (C-B4.5). The person who sets those claims at the authority does grant something. But that scope is the same on every case, it is set outside play, and nothing in the game records who granted it. It cannot say "on ben's items", and it cannot be granted or withdrawn by a move. Rung 0 fails for the firm's need.

**Rung 1, a component filling existing slots: meets it, once `spec/` follows C-P2.6 0.9.** The pieces, each in a slot the firm already fills:
- **The scope is a fact** in the firm's system of record: the practice records keep, for each person, the agents acting for them and the actions each may take (the world model, C-P1; the domain adapter, C-B1). byoo keeps no assignment (C-B4.4), and the records keep their authority (concept 7).
- **Granting and withdrawing are moves** a person makes, declared in the rules (C-P2) and granted to that person's role (C-K1). Their update writes the scope fact (C-P1.9), and the write is conditional (C-B1.2).
- **Acting inside the scope is a MUST guard** on each move an agent may make. It reads the actor's subject (C-P2.6 0.9; C-K2.3 0.7) against the scope fact and the item's assignee: the actor is the assignee, or an agent the assignee granted for this action. It is the same form as the two actor guards T1 placed (`c-p2-6-actor.md`, pick 2a).
- **Who granted what, and when,** is in the ledger: each grant is a move, and its record carries the actor (C-B3, the event schema's `actor`).

The role check is unchanged, and reads nothing of the state of play (C-P5.4). The scope is state of play, so it belongs to the state check, as T1's pick already argues for the claimant and the assignee. Two costs remain, both in `spec/`, not in the contracts:
- **The actor in a guard.** `spec/`'s `Belief` has no actor yet. That is base defect 18, which is this finding's listing, as it is T1's. Until then, the guard can only read a name the caller gives, which is worse than no guard.
- **The scope fact on the move's case.** A scope held on the person, not on the item, must be derived onto every item's case, as level 2 derives `staff` (base defect 15, row L4-1).

**Rungs 2 and 3: not reached.** Rung 2 would widen C-P5.5 and C-K1.4 so that a grant names a delegation. Rung 3 would be a delegation slot. Rung 1 meets the need with no change to byoo, so neither is weighed (default 8).

**A note for the ACE.** WP37's amendment 6 (a) counts a player's act declared in the game as rung 0. Rung 1's pieces are all declarations in the firm's own slots, with no component outside them, so the pick could be read as rung 0. This page keeps the review's placement, recorded at 21:11, and changes nothing by the reading; the rung is with the ACE. No contract text follows from either.

## 3. The pick

**Rung 1.** A granted scope is a fact in the system of record. A person's move writes it, and a MUST guard over the actor's subject reads it. No contract changes and no proposed text goes to him. The pick is listed as base defect 18 (the actor in `spec/`'s `Belief`), with base defect 15 as a cost beside it. Neither is a new `spec/` defect.

## 4. The firm meanwhile

Not built. Every player in the firm game is a person, and the one actor guard the game needs already waits on base defect 18 (row L4-6, with its two `gap` tests). A granted-scope guard written today would read the caller's word, like `self_review`. So it is left out with its reason in the friction log (section 3, concept 5), and it is built once `spec/` passes the actor.

## 5. What would reopen it

- **Rung 2** reopens if a scope must be checked before any fact is read, in the role check itself. That is C-P5.5's future scope (constraints and attributes), a new package, not a trade.
- **Rung 2 also reopens** if a scope must depend on the case's history, such as "only the agent who drafted it". The history is not the stage (C-P5.5), and a fact would then have to keep the history. The firm has no such need.
