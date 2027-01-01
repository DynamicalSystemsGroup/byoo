# Path B's trade: the needs met inside the game (N1 to N6, and N10's in-game part)

| | |
|---|---|
| **Status** | WP37's deliverable D-2 for path B (`work-packages/WP37-scope-of-work.md`, G2, R-1, R-2; unit B2, `work-packages/briefs/wp37-b2-brief.txt`), re-cut by amendment 4 (the ACE, Fri 01 Jan 2027, 09:38) around his approved needs (`needs-proposal.md`), with amendment 5's ladder (09:43). A recommendation for the ACE; S writes the synthesis and the coverage table. Written on Fri 01 Jan 2027 from 09:43 (`TZ=America/New_York date`). The unit's trace is `work-packages/WP37-B2-trace.md` |
| **Level** | Logical: which slots, components and clauses carry each need. The physical build is the F units' |
| **Read at** | `dev` at `e9a211617` (amendments 3 to 5 folded in), merged into `WP37-B2`. Contracts as merged: C-P1 to C-P6, C-K1, C-K2, C-K4, C-K7, C-B1 to C-B5 (`notes/mission-2/architecture/contracts/`) |

## Question

Which of needs N1 to N6, and the part of N10 that lands inside the game, does the machinery as built already meet, inside the game or outside it through the loop he named; and, for each it meets only in part, which is the lowest rung of amendment 5's ladder that meets it?

- **The loop he named** (`needs-proposal.md`, his clarifications): the game's continuous analysis and publication report out; the designer adjusts the design; the change returns through the custodian's integration and delivery as a new game version (glossary *continuous analysis*, *revision*, *custodian*). A need met there is met with no change.
- **The ladder** (amendment 5). Rung 0, the machinery as built, used as is. Rung 1, components that fill existing slots through their present contracts, with no change to the base. Rung 2, a widened contract. Rung 3, a new slot. Each need stops at the first rung that meets it.
- **N10's split.** This page takes a hookup or the ledger down *as play sees it*, and reduced service. It leaves to A2: the custodian settling an actuation whose receipt never came by reconciling with the system of record; the record's integrity checkable by someone other than the custodian (an anchor holder, a digest of what runs); the custodian's own outage, restart and status as acts on the deployment; and keeping the record after a wind-down.
- **Not here.** The synthesis, the coverage table (rows N1 to N11) and the drop-in form of any slot are S's. N7 to N9 and N11 are A2's. Reporting and escalation are T2's picks (N4 below).

## Sources

- **Prior art:** `b-prior-art.md` (B1), sections 1 to 4, with its candidates B-a to B-k; T2's page, `notes/mission-3/closure/trades/t2-incident-reporting.md`, its picks (G-1 B, G-2 A, G-3 B) and its Respond and Recover rows. No source is surveyed again (the scope's default 4).
- **Research input, not requirements:** the stress review, `notes/consultations/stress-review-adaptive-layers.md` (findings F3 to F8, section 3's eight scenarios, section 5); the VSM review, `notes/consultations/vsm-byoo-substrate.md`.
- **Four findings of B1 shape every trade below.** (1) The rules only refuse: a guard, a coupling and an improvement rule withdraw moves, and only a player moves (glossary *move*; LB13's five operations). (2) Graduated sanctions against one player cannot be written in the rules, since admissibility never reads who moves (C-P2.6), the roles part holds no assignment (C-P5.2) and permission never reads the state of play (C-P5.4). (3) The improvement rules are the Lyapunov side of barrier functions, not the barrier side (C-P3.5). (4) A guard has no margin or hysteresis unless a fact records it.
- **The example game:** `notes/mission-3/closure/fishery/declaration.py` (E1a): roles warden, skipper and assessor; `harvest` under MUST `under_quota` and `stock_sighted`; `restock` under MUST `stock_sighted` and `room_to_grow`, with the fourth-form `recovery` rule; `close_season` from `open` to `closed`, a stage with no write scope and no way back.

## Alternatives

### The coverage pass: the machinery as built

| Need | Met today by | Where | Verdict |
|---|---|---|---|
| **N1** Know the state of play against its envelope | Each metric reported against its acceptable range (C-P3.3); the assessment's `within` (Q4's seam); a ledger rule recording each assessment (C-B5.18, C-K5); continuous analysis reading the record out (glossary) | the game, and the loop's first step | **met.** No trade |
| **N2** Warn before a limit is crossed | A condition over the observed kind at a tighter threshold (C-K2.3) under a SHOULD guard, which warns and never blocks (C-P2.5), one condition per grade (C-K2.9); the listing carries the warning and its reason (C-B5.4); an exit that lasts counted by the rig (T2, G-1 B) | the game; the rig | **in part.** The warning is there; hysteresis and persistence need a fact that no one is assigned to write. Traded |
| **N3** Respond inside the game | Withdrawal by a MUST guard or a coupling (C-P2.5, C-K2.4, C-K7); recovery as a stage granted to a role (C-K1.4, C-P2.1) with its plays (C-P6.5); recovery conditions on the moves that carry them (C-P3.5); sanctions through the organisation's authority, which maps claims to roles (C-B4.5, C-B5.2) | the game; the organisation | **in part.** Nothing makes the recovery move but a person, and the fault that calls for recovery can withdraw it (stress review F6). Traded |
| **N4** Report and escalate | T2's picks: a `report` action that starts a case naming the case it concerns; triage as a stage granted to a role; escalation as an actuation whose receipt acknowledges the reach (C-K1, C-P2, C-B1); an exit that lasts counted in the rig | the game; the rig | **met by T2's picks**, with *reported* as a provenance his to rule (the packet's H18). No new evidence, so not reopened (02:22 (2)) |
| **N5** Degrade gracefully | A stage whose grants allow only safe actions (C-K1.4, C-K2); a fact naming a regime, read by guards (C-P2.6); a lost hookup withdraws exactly the moves that depend on it (C-K7.5, C-B5.9) | the game | **in part.** Reaching every case takes one move per case (stress review F3), and the example's safe stage is terminal. Traded |
| **N6** Wind down in order | A stage with no write scope; receipts settle whatever the stage (C-B5.27); a read of the rig's state shows the queue and each unknown status (C-B5.5, C-B5.16); a chain check against the custodian's anchor (C-B3.9) | the game; the custodian | **in part.** Each step exists; stopping every case is N5's gap, and nothing runs the steps in order. Traded |
| **N10, in the game** A hookup or the ledger down, as play sees it; reduced service | A hookup down: cannot be determined refuses under a MUST and warns under a SHOULD (C-K2.8, C-K7.5, C-B2.6), or a handler holds the move for a person (C-B5.24). The ledger down: the move still applies and its result carries a log outcome of cannot be determined (C-B5.18, C-B3.13). Reduced service: N5 | the game | **in part.** A hookup down is met. While the ledger is down play goes on unrecorded, and a game cannot ask otherwise (stress review F4). Traded for the ledger only |

B1's candidates feed the rungs: B-a to B-f are rung 0; B-g, B-h, B-i and B-j are rung 2; B-k is rung 3. Each of the scope's G2 candidates is taken: couplings (B-a at rung 0; a band coupling at N2 rung 1; B-j at N2 rung 2b), the potential rules (B-b at N3 rung 0; B-g at N2 rung 2c), a stage for recovery (B-c, N3 rung 0), plays with a role (B-e at N3 rung 0; B-h at N3 rung 2a) and the scope's degraded modes (B-c and B-d at N5 rung 0; B-k at N5 rung 3).

### N2: warn before a limit is crossed

| Rung | Option |
|---|---|
| 0 | **A band declared.** A condition `stock_low` over `stock` at a tighter threshold, under a SHOULD guard on `harvest`, beside the MUST guards at the edge. Hysteresis only if someone writes a regime fact (B-d); persistence only in the rig |
| 1 | **A band coupling and a latching agent.** A coupling built once and parameterised by kind, inner threshold and latch fact, answering the SHOULD guard's condition (the coupling slot). An agent the custodian provisions for the warden's office sets a `regime` fact to *amber* when the band is entered and clears it only well inside, counting how long the band has held in its own memory, a player's policy |
| 2a | **Named ranges per metric** (C-P3.3; stress review F5 (b)): grades inside each acceptable range, reported by the assessment |
| 2b | **A coupling that keeps state** (B-j; C-K7.1, C-B5.4): hysteresis with no written fact |
| 2c | **A barrier form of improvement rule** (B-g; C-P3.5, C-K4.3): allowed change scaled to the distance from the edge |
| 3 | **A slot for grades with responses set in advance** (the envelope pattern, research input from the withdrawn amendment 3) |

### N3: respond inside the game

| Rung | Option |
|---|---|
| 0 | **Withdraw, then recover by a person.** A guard or coupling withdraws the hazard's moves (B-a); recovery is a stage granted to a role (B-c), with plays addressed to it (B-e) and recovery conditions (B-b); recovery moves carry guards unlike the hazard's (a SHOULD, or a second sensor), so the fault does not withdraw them; the designer checks a recovery move exists from every hazard (B-f). Sanctions through the organisation's authority, with the breach and its adjudication as a case (T2's pattern) |
| 1 | **Rung 0, with a recovery agent and a handler.** An agent the custodian provisions for the fisheries office holds the grants at the recovery stage and runs its play, implemented as a skill file; a handler in the binding holds a recovery move that cannot be determined for a person, never letting a MUST pass |
| 2a | **A play addressed by a condition** (B-h; reverses C-P6.8) |
| 2b | **A role a granted move can suspend** (B-i; C-P5.2, C-P5.4, C-P5.5, which his ruling of 30 Dec 2026, 13:10 (1.4) keeps as future scope) |
| 3 | **A transition the base makes on a condition** (B-k): the base moves the case to the recovery stage with no player's move |

### N5: degrade gracefully

| Rung | Option |
|---|---|
| 0 | **A stage or regime per case**, set by one granted move per case (B-c, B-d); the example gains a resume action, so the safe stage can be left (stress review F7) |
| 1 | **Rung 0, with a register sensor.** A sensor over a register the organisation keeps (the fisheries office's) gives a `regime` kind that every case's guards read: *running*, *reduced*, *draining*, *unrecorded*. `harvest` is refused with its reason everywhere at once, while `restock` and `survey` stay (F3, route 1) |
| 2 | **A game-scope kind one granted move writes** (C-K2.7, C-P1; F3, route 3) |
| 3 | **The base moves every case to a declared stage on a condition** (B-k) |

### N6: wind down in order

| Rung | Option |
|---|---|
| 0 | **Four steps by hand.** Move each case to a stage with no write scope; let receipts settle (C-B5.27); read quiescence from the rig's state (C-B5.5, C-B5.16); a granted closing write enters the last entry, and the chain is checked against the custodian's anchor (C-B3.9); an anchor held by another is A2's |
| 1 | **The register reads *draining* (N5's sensor), and a wind-down agent runs the steps in order:** it waits for quiescence and makes the closing write. The decision is the organisation's; a receipt that never comes is the custodian's to reconcile (A2) |
| 2 | **N5's game-scope kind, and an anchor the base requires at the close** (C-K2.7, C-P1, C-B3.9) |
| 3 | **A wind-down the base runs** on a condition or the custodian's word (B-k, and an act beyond the five operations) |

### N10, in the game: the ledger down, as play sees it

| Rung | Option |
|---|---|
| 0 | **Play on.** The move applies and its result carries the log outcome (C-B5.18); a lost entry shows at the next link (C-B3.9, C-B3.13) |
| 1 | **N5's register sensor reads *unrecorded*** when the custodian's monitor sees the pipeline down, and a game that wants no write without a record puts a MUST guard on it |
| 2 | **A binding option: a write needs a known append** (C-B5.18, whose logging is the last step, and C-B5.14; F4 (b)), *may* |
| 3 | **The rig's status as a fact the base holds**, read by any guard |

## Criteria and weights

One set for the five trades. The first two are amendments 4 and 5's; the others are drawn from B1's best practice at L2 and L1 (section 3).

| Id | Criterion | Trace | Weight |
|---|---|---|---|
| 1 | **Change to byoo**, counting base changes only (contract clauses, slots, glossary terms, `spec/`): 5 none (rungs 0 and 1); 3 one clause's meaning; 2 two or three clauses, or a new term; 1 a new slot, or a core term's meaning (*move*) | amendments 4 and 5; his clarification of 09:38; R-15 | 0.35 |
| 2 | **The bare game unchanged:** a game that uses none of it declares nothing new and behaves as today; a new affordance is *may* | amendments 2 and 4; glossary *game profile* | 0.20 |
| 3 | **The need met as L2's practice asks:** switch before the edge with its own rule for switching back; a way back from every hazard that survives the fault, in time; ordered regimes reached quickly | B1 section 3, L2; glossary *guarantee*, *recovery* (and how quickly); mission R-8 | 0.25 |
| 4 | **Visible and recorded:** each transition attributed in the ledger and shown in the listing with its reason | B1 2.5 (mode confusion); C-B5.4; C-B3.1; mission R-9 | 0.10 |
| 5 | **What is built and kept:** a component's size and its reuse across games (amendment 5), and what the custodian must provision, secure and keep live | amendment 5; B1 section 3, L1; glossary *custodian*, *hookup* | 0.10 |

## Scores

Scale 1 to 5; totals are weighted means.

### N2

| | 0 band declared | 1 coupling and latch | 2a named ranges | 2b stateful coupling | 2c barrier form | 3 grades slot |
|---|---|---|---|---|---|---|
| 1 | 5: none | 5: none | 2: C-P3.3, the assessment's reply, a word for a grade; open point 9 stays his | 2: C-K7.1 and C-B5.4 | 2: C-P3.5 and C-K4.3, with C-K4.8 | 1: a slot, its clauses and terms |
| 2 | 5 | 5 | 4: the assessment's reply changes shape | 5 | 5 | 4 |
| 3 | 3: warns at the band, refuses at the edge; no one latches or counts | 4: warning, a latch with hysteresis, and persistence, all before the edge; the latch waits on the agent | 5 | 4: hysteresis with no fact | 3: restrains moves near the edge, warns no one; the update estimate (H17) | 5 |
| 4 | 4: the warning travels with the result and the listing | 5: the latch is an attributed move | 5 | 2: state hidden from the ledger, so replay cannot see it | 3: a refusal naming the rule | 5 |
| 5 | 5: declarations only | 3: a small coupling and an agent, each reusable with any band; the agent to keep live | 5 | 3 | 5 | 4 |
| **Total** | **4.40** | **4.55** | **3.75** | **3.20** | **3.25** | **3.30** |

### N3

| | 0 by a person | 1 agent and handler | 2a play by condition | 2b suspendable role | 3 base transition |
|---|---|---|---|---|---|
| 1 | 5: none | 5: none | 3: C-P6.8 | 2: C-P5.2, C-P5.4, C-P5.5, against his ruling | 1: *move*, LB13 (C-B5.1), a new word |
| 2 | 5 | 5 | 5 | 4: held state in every roles part | 4 |
| 3 | 3: every response declarable and kept through the fault, but it waits on a person's attention; sanctions through the authority | 4: a mover always on hand, and a person reached when a guard cannot be determined; sanctions as rung 0 | 4 | 4: sanctions inside the game | 5: no player needed |
| 4 | 5: each move attributed | 5 | 4 | 4 | 3: made by no one, unanticipated |
| 5 | 5: declarations only | 3: an agent and a handler to provision; both reusable with other plays and bindings | 3 | 2: the base holds an assignment, against C-B4.4 | 4 |
| **Total** | **4.50** | **4.55** | **3.75** | **3.10** | **3.10** |

### N5

| | 0 per case | 1 register sensor | 2 game-scope kind | 3 base moves all |
|---|---|---|---|---|
| 1 | 5: none | 5: none | 2: C-K2.7 and C-P1 | 1: *move* and a new act |
| 2 | 5 | 5 | 4 | 4 |
| 3 | 2: one move per case, slow at scale | 4: every case at once, service reduced not stopped; the source a label, so trust rests on the binding (F8) | 5 | 4: a condition that cannot be determined leaves it unsettled |
| 4 | 5 | 4: the reading carries source and time, the listing its reason; not a move of this game | 5 | 3 |
| 5 | 5 | 3: one sensor to bind and secure, a strong input; reused by N6 and N10 | 4 | 4 |
| **Total** | **4.25** | **4.45** | **3.65** | **2.85** |

### N6

| | 0 by hand | 1 draining and agent | 2 kind and anchor | 3 base wind-down |
|---|---|---|---|---|
| 1 | 5: none | 5: none | 2: C-K2.7, C-P1, C-B3.9 | 1: a slot and a new act |
| 2 | 5 | 5 | 4 | 4 |
| 3 | 2: each case stopped by hand; nothing keeps the order | 4: the in-game steps in order; the unsettled receipt is A2's | 4 | 5 |
| 4 | 5 | 5 | 5 | 4: the base's own entries |
| 5 | 5 | 3: N5's sensor again and the agent with one more play | 4 | 3 |
| **Total** | **4.25** | **4.55** | **3.40** | **3.10** |

### N10, in the game

| | 0 play on | 1 status reading | 2 known append | 3 status slot |
|---|---|---|---|---|
| 1 | 5: none | 5: none | 2: C-B5.18's order and C-B5.14 | 1: a new slot |
| 2 | 5 | 5 | 4: *may* | 4 |
| 3 | 2: a game cannot ask for no write without a record | 3: it can, but a move may apply unrecorded before the reading changes | 5 | 4 |
| 4 | 3: an unrecorded move shows only in its result and at the next link | 3: as rung 0 during the lag; afterwards the refusal names the status | 5 | 4 |
| 5 | 5 | 3: the custodian's monitor must write the register promptly | 4 | 4 |
| **Total** | **4.05** | **4.10** | **3.65** | **2.95** |

## Robustness

**Method** (`notes/mission-3/design/README.md`, How to read a study): single-weight sweeps, each weight run from 0 to 1 with the others scaled in proportion, crossings exact; 20,000 random weightings, `random.Random(4)`, one `expovariate(1.0)` per criterion in table order, normalised; 20,000 cell shifts of -1, 0 or +1 at the base weights, clipped to 1 to 5; totals rounded to nine decimals, a tie sharing its draw. The script ran in scratch and is not kept; its output is in the trace. These needs are new, so there is no old table to keep.

- **N2.** Rung 1 leads rung 0 by 0.15. Criterion 1 below 0.114, 2a leads; criterion 3 below 0.118, 0 leads, and above 0.583, 2a leads; criterion 5 above 0.163, 0 leads; criteria 2 and 4, none. Random weights (20,000 draws, seed 4): 1 38.3%, 0 32.5%, 2a 29.2%, others 0.0%. Cell shifts (20,000 draws, seed 4): 1 62.4%, 0 35.3%, 2a 2.2%, 2b 0.1%, others 0.0%.
- **N3.** Rung 1 leads rung 0 by 0.05. Criterion 3 below 0.211, 0 leads, and above 0.694, 3 leads; criterion 5 above 0.122, 0 leads; criteria 1, 2 and 4, none. Random weights: 0 65.9%, 1 30.0%, 3 4.1%. Cell shifts: 1 56.0%, 0 40.0%, 2a 3.9%, 2b 0.1%.
- **N5.** Rung 1 leads rung 0 by 0.20. Criterion 1 below 0.114, 2 leads; criterion 3 below 0.167, 0 leads, and above 0.583, 2 leads; criterion 4 above 0.250, 0 leads; criterion 5 above 0.182, 0 leads; criterion 2, none. Random weights: 0 59.1%, 2 21.7%, 1 19.1%. Cell shifts: 1 70.7%, 0 25.8%, 2 3.5%.
- **N6.** Rung 1 leads rung 0 by 0.30. Criterion 3 below 0.118, 0 leads, and above 0.694, 3 leads; criterion 5 above 0.217, 0 leads; criteria 1, 2 and 4, none. Random weights: 0 49.4%, 1 44.8%, 3 3.7%, 2 2.1%. Cell shifts: 1 77.4%, 0 21.3%, 2 1.3%.
- **N10.** Rung 1 leads rung 0 by 0.05. Criterion 1 below 0.235, 2 leads; criterion 3 below 0.211, 0 leads, and above 0.388, 2 leads; criterion 4 above 0.265, 2 leads; criterion 5 above 0.122, 0 leads; criterion 2, none. Random weights: 2 46.0%, 0 43.0%, 1 11.0%. Cell shifts: 1 50.0%, 0 37.1%, 2 12.4%, 3 0.6%.

**Where the calls are close.** Rungs 0 and 1 differ only on criteria 3 and 5, fidelity against what must be built, so every trade is close between them, and N3 and N10 by 0.05. The ladder settles it, not the margin: rung 0 meets each need only in part (the coverage pass), so each climbs to rung 1. N10's rung 1 also meets it only in part (criterion 3: 3), so N10 climbs to rung 2, which leads there once change to byoo weighs below 0.235, or fidelity above 0.388. No rung 3 option leads at the base weights or in the cell shifts.

## Recommendation

**Every need this page holds but N10 stops at rung 1 or below, with no change to a contract clause, slot, glossary term or `spec/` symbol. N10 climbs to rung 2 and touches one clause, C-B5.18, his (proposed text below).** Four components carry N2, N3, N5 and N6, and two of them serve more than one need. Three components fill existing slots; the fourth, the provisioned agent, is a player declared in the game (its role, C-P5; standing grants, C-K1.3, C-K1.4; moves and plays, C-P6.5), and only its provisioning is the custodian's (glossary *principal*; amendment 6) (glossary *agent*), reaching the game through the adapter (C-B5.1, C-B5.22) and its plays through the listing (C-B5.3, C-P6.5); what prompts it (band, fault, quiescence) is its own policy or its play's text, which the base never reads (C-P6.3, C-P6.7), so C-P6.8 holds.

| Component | Serves | Slot it fills | Clauses it relies on |
|---|---|---|---|
| **A band coupling**, parameterised by kind, inner threshold and latch fact | N2 | the coupling slot, answering a SHOULD guard's condition | C-K7.1 to C-K7.6; C-P2.5; C-K2.3, C-K2.9 |
| **A provisioned agent**, a player whose role holds the grants (C-K1.3, C-B4.5), running plays implemented as skill files: latch (N2), recover (N3), wind down (N6) | N2, N3, N6 | declared in the game (amendment 6): its role (C-P5), standing grants (C-K1.3, C-K1.4), moves and plays (C-P6.5); only its provisioning is the custodian's; a player under a granted role, through the adapter's operations, provisioned by the custodian for its principal (glossary *agent*, *principal*) | C-K1.3, C-K1.4; C-B5.1, C-B5.3, C-B5.22; C-P6.5; C-B5.5 for quiescence |
| **A register sensor** over the organisation's own register, giving a `regime` kind every case reads | N5, N6 | none of the game's slots: a hookup bound through C-B1's sensor interface, secured by the custodian | C-B1.5, C-B1.13; C-K2.3; C-P2.5, C-P2.6 |
| **A handler** that holds a recovery move that cannot be determined for a person | N3 | the binding's handler | C-B5.24; C-P2.5 |

- **N1 and N4: met, not traded.** N4 rests on T2's picks as merged; H18 (*reported*) stays his and does not bear on this page.
- **N2: rung 1.** Rung 0's declared band warns; the band coupling and the latching agent add hysteresis and persistence as attributed moves. Rung 2a (named ranges) follows if designers find the pattern too costly; it touches C-P3.3 and open point 9, his.
- **N3: rung 1, a close call.** Rung 0 stays the whole of the response's shape; the agent gives it a mover that does not wait, and the handler reaches a person when the fault leaves a guard undetermined. Sanctions against one player stay at rung 0, through the organisation's authority, and C-P5's future scope stays where his ruling put it.
- **N5: rung 1.** The register sensor reaches every case at once; the example's resume action (rung 0) makes the safe stage one that can be left.
- **N6: rung 1.** The register reads *draining* and the agent runs the steps; the receipt that never comes and the anchor's holder are A2's.
- **N10: rung 2, his.** Rung 1's reading narrows the unrecorded window but cannot close it (criterion 3: 3, the mark of meeting in part), so the ladder climbs to a binding option, *may*: a write needs a known append (C-B5.18, C-B5.14; F4 (b)); the default is today's behaviour.

**Proposed text, for his review (R-15); not adopted.** C-B5.18 gains: "A binding may declare that a write needs a known append; where it does, the move's entry, recording the decision and the actuation asked and no outcome, is appended before the actuation, the one exception to logging as the last step, and an unreachable pipeline or an append of unknown outcome refuses the write as cannot be determined, nothing actuated. What follows is logged after it, as the last step: the refusal, or the actuation's outcome (stale included, C-B5.14) and any later receipt (C-B5.27); so an early entry that landed though its append's outcome was unknown (C-B3.13) is followed in its chain by the refusal, and until that entry is appended the result states the refusal beside a cannot-be-determined log outcome." C-B5.14 is unchanged: its conditions are necessary, not sufficient (corrected after WP37-S's review). Test form: "Under the option, a write while the pipeline is unreachable: refused as cannot be determined, nothing actuated; without it, the same write applies and its result carries the log outcome cannot be determined."

**Where the picks rest on other parts.** The band coupling rests on WP36-E2's couplings; rung 0's declared band does not, so F1 can start there. The register sensor is a reading of the organisation's register, a sensor like any other and not the game's emitted picture, so Q4's seam holds; the rig's own count (T2 G-1 B) reaching a guard would be the stress review's question 5, his, and nothing here needs it. The agent rests on the custodian provisioning it and keeping it live for its principal, which S may name as a duty in the guide.

### Scenarios for the F units (named, not written)

Each on the extended fishery, extended by import. The sample organisation: the fisheries office (warden, and the principal of the agent), the licence holders (skippers) and the science panel (assessor).

| Need | Scenario | Component exercised | Stress set |
|---|---|---|---|
| N1 | A season's assessments recorded; `depletion` leaves its range; a test-side reader of the recorded assessments reports it out | rung 0 | section 3, 6 |
| N2 | Stock falls into the band: a `harvest` is admitted with a warning naming the band, and the agent sets `regime` to *amber*; stock rises just inside the band's edge and the latch holds; well inside, the agent clears it; a skipper splitting a haul meets the same warning | band coupling; agent | section 3, 6 |
| N3 | A gauge fails in a collapse: `harvest` is refused as cannot be determined; the agent moves the case to the recovery stage, where `restock` is guarded on a second gauge and admitted; with both gauges out, the handler holds `restock` for the warden; the warden is reached but cannot pass the MUST: the move stays held or is refused as cannot be determined (C-B5.24). A skipper's second breach is recorded and adjudicated, the licence authority withdraws the claim, and the next `harvest` is refused as not permissible | agent; handler | section 3, 1 |
| N4 | T2's E3 item as carried | T2's | T2 |
| N5 | A pause mid-haul: the office's register reads *reduced*; every case refuses `harvest` with its reason and admits `restock` and `survey`; the register reads *running* and `harvest` is admitted again | register sensor | section 3, 7 and 8 |
| N6 | The scheme ends: the register reads *draining*; a queued `harvest`'s receipt arrives and settles it; the agent reads no queued move and makes the closing write; the chain is checked against the custodian's anchor | register sensor; agent | section 5 |
| N10 | A custodian outage mid-season, run with the binding option set and unset: unset, a `harvest` applies with its log outcome undetermined and the lost entry shows at the next link once the pipeline returns; set, the same `harvest` is refused as cannot be determined and nothing is actuated | the binding option (rung 2, once he rules it) | section 3, 3 |

## Losing options and what would reopen them

- **Rung 0, for each traded need.** It reopens as the pick wherever a game cannot keep an agent or a sensor: it meets each need in part, and its totals trail rung 1 by 0.05 to 0.30.
- **N2 2a (named ranges) and 3 (a grades slot).** Reopen if two or more scenarios need a grade reported in the assessment, or if he rules open point 9 so that a gate may read an acceptable range.
- **N2 2b (a coupling that keeps state, B-j).** Reopen only with a way to record its state for replay.
- **N2 2c (barrier form, B-g).** Reopen if a game needs correction scaled to the distance from the edge on the moves themselves, after H17 settles how an update move is estimated.
- **N3 2a (a play by condition, B-h).** Reopen if the F runs show the recovery play missed at the recovery stage; it reverses C-P6.8, his.
- **N3 2b (a suspendable role, B-i).** Reopen if he lifts C-P5's future scope (30 Dec 2026, 13:10 (1.4)), or an organisation cannot change claims fast enough for a sanction to bite.
- **N3 3, N5 3 and N6 3 (the base acting on a condition, B-k).** Reopen if a scenario shows that no agent can be kept live where a response must follow at once; it changes *move* and LB13, and a word for it would be his (the scope's default 6).
- **N5 2 and N6 2 (a game-scope kind).** Reopen if a register's label proves too weak a source for a whole-game regime (F8), so the switch must be one attributed move of the game.
- **N10 1 (the status reading).** Reopens if he declines the option: a game then guards on the register's *unrecorded* and accepts the window before the reading changes.
- **N10 3 (a status slot).** Reopen only if several games need the same status and the custodians ask for it in the base.

Clauses read, not edited: C-P1.6, C-P1.8, C-P2.1, C-P2.5 to C-P2.8, C-P3.3, C-P3.5, C-P3.8, C-P5.2, C-P5.4, C-P5.5, C-P6.4, C-P6.5, C-P6.8, C-K1.3, C-K1.4, C-K2.3, C-K2.4, C-K2.7 to C-K2.9, C-K4.3, C-K4.8, C-K7.1 to C-K7.7, C-B1.5, C-B1.13, C-B2.6, C-B3.9, C-B3.13, C-B4.4, C-B4.5, C-B5.1 to C-B5.5, C-B5.14, C-B5.16, C-B5.18, C-B5.22, C-B5.24, C-B5.25, C-B5.27.
