# A stage that a reading should move (C-P2 and C-B1.12), met in the guild

| | |
|---|---|
| **Status** | WP40's D-4 page for one finding met at rung 0, *said with effort* under the ACE's rule that *cannot be said* is kept for rungs 2 and 3 (unit L1; `work-packages/WP40-scope-of-work.md`, G5, D-4, R-6, defaults 7 and 8; `work-packages/WP40-decisions.md`, Fri 01 Jan 2027, 21:10, which owes the guild's F-7 a page). It stops at rung 0 and proposes no contract text. Its guide line is proposed for the ACE, applied nowhere. Written on Fri 01 Jan 2027 from 23:11 (`TZ=America/New_York date`); the trace is `work-packages/WP40-L1-trace.md` |
| **Finding** | The guild's F-7, met at every level (WP40-G1 at `10f0b8a33`, G1.1, G1.2, G1.3 with its round A) |
| **Read at** | `WP40-G1.3` at `dcfe9e1ca`: C-P2 (Version 0.11) and C-P6 (0.1) in `parts.md`; C-B1 (0.8) in `bindings.md`; C-B5 (0.25) in `adapter.md`; the guild's spike, sections 3.1 and 7 |
| **Ladder** | WP37's (amendments 5 and 6): rung 0, the machinery as built, with a guide; rung 1, a component filling existing slots; rung 2, a widened contract; rung 3, a new slot. It stops at the first rung that meets the need (default 8) |

## 1. The need

The spike's sketch gives the issue the stages open, claimed, submitted and credited, and a law of motion: "a merged pull request that closes a claimed issue moves the case to submitted" (section 7, after the host's closing keywords, S27). Level 3 met a second face of it: a contributor assigns an issue on the host, outside the game, and the issue's held stage stays open, so the metrics count it as waiting.

What the designer tried to say: **a reading moves a case's stage.** It cannot be said. A case's position is held by the base and changes only when an action is applied (C-P2's Interface and C-P2.3; C-B5.16). An observation overwrites facts in the state of play and nothing else (C-B1.12). No law of motion or observation update reaches the position.

## 2. The ladder

- **Rung 0, the machinery as built, with a guide: meets it.** A player's act is a declared move (WP37, amendment 6). So `submit` is declared at the claimed stage, guarded by a condition over the merge reading (as level 2's `merged_by_claimant` guards the credit), and the contributing guide adds a play saying who makes it when the reading arrives. The listing shows `submit` open once the merge is read (C-B5.3), so the move is seen, not guessed. The outside assignment is met the same way, by a declared move that records it, guarded by H1's reading of the assignee. Levels 2 and 3 took a shorter road: the merge is a guard on the credit itself, so the submitted stage is not needed. G1.3's round A dropped F-7 to this rung.
- **Rung 1, a component in an existing slot:** a player that makes `submit` when the reading arrives. It is not needed, since rung 0 meets the need, and it would add a player the guild's shape does not have.
- **Rungs 2 and 3:** a stage moved by an observation would widen C-B1.12 and C-P2 and put the position in the observation update. Not climbed.

**What rung 0 costs.** Between the reading and the move, the held stage and the host disagree. In the guild's situation that is honest: the game holds what its players did, and the host holds what happened on the host. The gap is shown to players by the listing, and to governance by the stale-claims metric, which counts the outside assignment as waiting until someone records it.

## 3. The guide line (proposed, applied nowhere)

The designer's page (`docs/guides/simple-game.md`) says nothing about moving a case when the world changes. A first-time designer meets this early. The ACE decides whether a T unit adds this line, under amendment 2:

> A case's stage changes only by a move. Where a change in the world should move a case, such as a merge the host reports, declare the move, guard it with a condition over the reading, and add a play that says who makes it. Until someone does, the case stays where it is, and the listing shows the move open.

## 4. What would reopen it

A game whose stage must follow a reading with no player to make the move, such as a device's state that no person watches, would climb to rung 1 (a player component), and to rung 2 only if no player may be declared.
