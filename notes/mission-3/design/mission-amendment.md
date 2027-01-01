# Mission 3: the phase 3 amendment, proposed

| | |
|---|---|
| **Status** | DRAFT for the chief engineer: text he reads as one item (`work-packages/MISSION-3-decisions.md`, 15:11 and 15:30). `MISSION-3.md` is unchanged until he approves it. Drafted by the ACE on Fri 01 Jan 2027 |
| **Why** | `MISSION-3.md` was approved on 27 Dec 2026, before phase 3's loops. Since then he has ruled on the engine, the governance surface, identity and the closure, and given the organisation framing. A reader of the mission alone would miss all of it. This amendment brings the mission in line. It adds no requirement he has not given; each change cites the row it carries |
| **With it** | The two new glossary entries, *base* and *guard*, drafted in WP39-G1, for his ruling at the same reading |

Each item shows today's text, the proposed text, and its source. Only the quoted passages change.

## 1. Intent: the organisation around a game, and the layered governance surface

**Today** (Intent, third paragraph): "Governance gives a game its purpose, and the custodian gives it its facilities; the designer builds the game, and players, people and agents, play it."

**Proposed:** "A game sits inside an organisation, which sits in the world. The organisation is governance, the designer, the custodian and the players; it is bounded and recognisable, but no game specifies it completely. Players act inside the game; the other three act on it, to keep it calibrated to the organisation and the world. They do so in layers of the governance surface: the designer configures and calibrates the game within the ranges governance sets; the custodian runs and changes its facilities (the engine, the hookups, delivery); governance keeps the goals, the ranges, the roles and the rules of change. With delivery in place, a designer's change may reach the game as little more than a merged pull request."

**Source:** 09:11, 10:09 and 10:24 (his framing); 10:19 (*organisation* in the glossary, his ruling); 11:55 (the layered governance surface, his ruling; Zargham and Nabben 2023, https://law.mit.edu/pub/dao-precedents-cybernetics).

## 2. Intent: the engine is a slot

**Today** (Intent, second paragraph, after "The base supplies the machinery that resolves moves"): nothing on what orders moves.

**Proposed, added:** "What orders moves is chosen in the rig's binding. The base alone is the default: each write settles in the call that makes it, in one process. A game whose ledger declares sequencing rules takes an adopted engine instead, CometBFT, in which a write replies *queued* and settles by a later receipt. byoo uses it for ordering events among permissioned players, not as a public chain: no payments and no gas."

**Source:** 12:13 (the engine is a slot, his ruling); Thu 31 Dec, 19:33 (adopt rather than invent) and 19:51 (writes may settle later, his yield); `WP28-decisions.md`, 00:16 (no payments for moves, gas kept out of the way, on his question); `WP33-decisions.md`, 00:41 (it is used for its event management, not its cryptographic guarantees, on his question).

## 3. The phase 3 row: the closure

**Today** (High-level plan, phase 3): work "Detailed design of each slot and hookup, … component trade studies, choosing an existing tool or own code for each part"; output D-6; gate "**His review** of each contract change; the ACE accepts the design".

**Proposed:**
- **Work, added:** "and the closure: for every part the design names, one working component, chosen provisionally and replaceable behind its contract, all run together in an extended fishery, with tests, so the architecture is shown working."
- **Gate:** "His read of the design; the ACE accepts it."
- **R-18, added after its first clause:** "The closure's code is proof of the architecture at phase 3, not the base or the examples; phase 4 may reuse it where it meets the contracts."

**Source:** 02:21 (phase 3 extended, his words, which asked for this amendment); 15:10 and 15:11 (his read).

## 4. R-10: identity

**Today:** "The roles slot holds players' identity, or identity is inherited from the tools the game acts on; a permissionless game checks admissibility only."

**Proposed:** "byoo owns no identity. An identity authority the custodian connects verifies each caller, and the roles slot maps what it vouches for onto the game's roles. byoo keeps no identity between calls, and any authority can be swapped in. Players play as themselves: where a move acts on an outside tool, it is done only if the player's own standing there allows it. A permissionless game checks admissibility only."

**Source:** 12:21 (identity is a slot: handle the likely cases, don't preordain the model, his direction); WP38, accepted at 14:23 (eight cases shown; T4's pick, the actuator checking the player's standing).

**Checked by:** unchanged ("Tests of each"), with WP38's stubs as the phase 3 proof.

## 5. R-5 and R-12, read for two fillings

**R-5, added at the end:** "On an engine that settles writes later, a write first replies *queued*, and its typed result comes with its receipt."

**R-12, added at the end:** "An adopted engine is a binary the custodian runs, pinned and checksummed; it is not a runtime dependency of the core."

**Source:** 12:13; 31 Dec, 19:51; the downloads he allowed (CometBFT v0.38.17, pinned).

## 6. R-15: what reaches him

**Today:** "From phase 3 on, each change to a slot or hookup contract goes to the chief engineer."

**Proposed:** "From phase 3 on, each change to a slot or hookup contract is traced to its decisions row and listed for his sight. A change to the mission, a glossary entry, a new binary and a milestone merge are his rulings. Low-level contract text is the ACE's call, as a revisable default."

**Source:** Thu 31 Dec, 17:2x ("way in the weeds": low-level calls are preferred defaults, not edicts); Fri 01 Jan, 15:10 and 15:11 (his words at his read of the candidate); MISSION-3.md's scope table (the glossary changes only by his ruling).

**Agent's defaults:** the first bullet ("contract changes from phase 3 on are his") reads the same way.

## 7. Non-goals: two added

- "byoo owning identity: it connects to authorities the custodian chooses (R-10)."
- "A public or trustless chain, and payments or gas for moves."

**Source:** 12:21; `WP28-decisions.md`, 00:16; `WP33-decisions.md`, 00:41.

## 8. What does not change

- **Response paths** (incident response, graceful degradation, winding down, adaptation): WP37 found every need met by the machinery as built, with guides for governance, the designer and the custodian. The one exception is a component that fills an existing slot. So no goal or requirement is added. This is what he asked for: a heavy penalty on changes to the base, and the middle rung of components that fill existing slots (09:38, 09:43).
- **Goals G1 to G11, the deliverables, and R-1 to R-4, R-6 to R-9, R-11, R-13, R-14 and R-16 to R-21** stand as written.
