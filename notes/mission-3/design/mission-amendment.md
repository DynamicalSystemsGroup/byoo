# Mission 3: the phase 3 amendment, proposed

| | |
|---|---|
| **Status** | DRAFT for the chief engineer, read as one item (`work-packages/MISSION-3-decisions.md`, 15:11 and 15:30). `MISSION-3.md` is unchanged until he approves it. Drafted by the ACE, Fri 01 Jan 2027, 15:53; revised after its fresh review |
| **Why** | `MISSION-3.md` was approved on 27 Dec 2026, before phase 3's loops. He has since ruled on the engine, the governance surface, identity and the closure. A reader of the mission alone would miss those rulings. This amendment adds no requirement he has not given; each change cites the row it carries |
| **With it** | The two new glossary entries, *base* and *guard* (WP39-G1), for his ruling at the same reading |

Each item shows today's text, the proposed text and its source. Only the quoted passages change.

## 1. Intent: the layered governance surface

**Today** (Intent, third paragraph): "Governance gives a game its purpose, and the custodian gives it its facilities; the designer builds the game, and players, people and agents, play it."

**Proposed:** "A game sits inside an organisation: governance, the designer, the custodian and the players. Players act inside the game; the other three act on it, in layers of the governance surface. The designer configures and adjusts the game within the ranges governance sets; the custodian runs and changes its facilities (the engine, the hookups, delivery); governance keeps the goals, the ranges and the rules of change. With delivery in place, a designer's change may reach the game as little more than a merged pull request."

This explains how the parts relate; it is not a requirement.

**Source:** 11:55 (the layered governance surface, his ruling); 10:19 and 11:12 (*organisation* in the glossary); 10:09 and 10:10 (the nesting, as framing).

## 2. Intent: the engine is a slot

**Proposed, added** after "The base supplies the machinery that resolves moves": "What orders moves is a slot, defined by what any engine in it must do: put moves in one agreed order, settle each write in its call or by a later receipt, and give the same order and results on every replay. Anything that does so can fill it, from a simple append-only store to a chain. The base alone is the default; the engine adopted and tested for games that declare sequencing rules orders events among permissioned players, with no payments and no gas. The custodian runs it, pinned; it is not a dependency of the core."

**Source:** 12:13 (the engine is a slot, his ruling); 16:07 (the slot defined by what a filling must do, his words); Thu 31 Dec, 19:33 (adopt rather than invent); `WP28-decisions.md`, 00:16 (no payments, gas kept out of the way); `WP33-decisions.md`, 00:41 (used for its event management, not its cryptography).

## 3. Phase 3: the closure

**Today** (High-level plan, phase 3): the work is the detailed design and the component trade studies; the output is D-6; the gate is "**His review** of each contract change; the ACE accepts the design".

**Proposed:**
- **Work, added:** "and the closure: for every part the design names, one working component, provisional and replaceable behind its contract, all run together in an extended fishery, with tests, so the architecture is shown working."
- **Output:** "D-6, with the closure."
- **Gate:** "His read of the design; the ACE accepts it."
- **R-18, added after its first clause:** "The closure's code proves the architecture at phase 3. It is neither the base nor the examples; phase 4 may reuse it where it meets the contracts."

**Source:** 02:21 (phase 3 extended, his words, which asked for this amendment). The gate follows item 5 below (15:10 and 15:11, his words at his read of the candidate).

## 4. R-10: identity

**Today:** "The roles slot holds players' identity, or identity is inherited from the tools the game acts on; a permissionless game checks admissibility only."

**Proposed:** "byoo owns no identity. It connects to an identity authority the custodian chooses, and the roles slot maps what that authority vouches for onto the game's roles. Players play as themselves, so a move on an outside tool is done only if the player's own standing there allows it. A permissionless game checks admissibility only."

**Source:** 12:21 (identity is a slot: handle the likely cases without preordaining the model, his direction); WP38, accepted at 14:23.

## 5. R-15: what reaches him

**Today:** "From phase 3 on, each change to a slot or hookup contract goes to the chief engineer."

**Proposed:** "From phase 3 on, each change to a slot or hookup contract is traced to its decisions row and listed for his sight. A change to what a slot or hookup is for, a change to the mission, a glossary entry, a new binary and a milestone merge are his. Lower-level contract text is the ACE's call, as a revisable default."

The first of the Agent's defaults ("contract changes from phase 3 on are his") is read the same way.

**Source:** Thu 31 Dec, 17:17 (low-level calls are preferred defaults, not edicts, his words); Fri 01 Jan, 15:10 and 15:11 (his words at his read of the candidate); the scope table (the glossary changes only by his ruling).

## 6. Non-goals: two added

- "byoo owning identity: it connects to authorities the custodian chooses (R-10)."
- "A public or trustless chain, and payments or gas for moves."

**Source:** 12:21; `WP28-decisions.md`, 00:16; `WP33-decisions.md`, 00:41.

## 7. What does not change

- **Response paths** (incident response, graceful degradation, winding down, adaptation): WP37 found every need met by the machinery as built, with guides for governance, the designer and the custodian. One part is left open: play while the ledger is down, which would need a small optional setting in the base. It is deferred, not adopted. So no goal or requirement is added, as he asked: a heavy penalty on changes to the base, and components that fill existing slots first (09:38, 09:43).
- **The goals, the other deliverables, and the other requirements** stand as written.
