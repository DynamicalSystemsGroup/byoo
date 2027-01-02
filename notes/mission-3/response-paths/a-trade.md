# A2: adaptation onto the game and its governance (N7, N8, N9, N11 and part of N10)

| | |
|---|---|
| **Status** | WP37's D-2 page for its first group of needs (unit A2; `work-packages/WP37-scope-of-work.md`, G1, R-1, R-2, with amendments 1, 2, 4 and 5; `work-packages/WP37-decisions.md`, Fri 01 Jan 2027, 09:38 and 09:43). A recommendation for the ACE; nothing here is adopted. Written on Fri 01 Jan 2027 from 09:43 (`TZ=America/New_York date`). The unit's trace is `work-packages/WP37-A2-trace.md` |
| **Needs** | From the approved list (`notes/mission-3/response-paths/needs-proposal.md`): N7, adapt inside the game; N8, adapt onto the game; N9, govern the designer and custodian; N11, learn; and N10's parts on the custodian's conduct: releases, a visible posture, and the record's integrity checkable by someone other than the custodian |
| **Left to B2** | N10's behaviour in play while a hookup or the ledger is down (refusal by guard, C-B5.9; the stress review's F4, a write that needs a known append); the reach of a game-wide pause, degraded state or wind-down to every case (the stress review's F3, with route 3, a widening of C-K2.7), since it serves N3, N5 and N6 |
| **Read at** | `dev` at `e9a211617`, merged into this unit's branch; contracts as merged in `notes/mission-2/architecture/contracts/` |

Prior art's names (halt, upgrade at a height, circuit breaker, pause guardian) are used only as its names. For byoo's own things the page uses the glossary's words (`docs/vocabulary/glossary.md`); *pause*, *drain* and *posture* are everyday words. It proposes no term. *What is reported* is T2's phrase for a report.

## Question

For each need, which is the lowest rung of amendment 5's ladder that meets it? The rungs: **R0**, the machinery as built, used as is, in the game or outside it through the loop the chief engineer named (the game's continuous analysis and publication reporting out, the designer adjusting the design, the change returning through the custodian's integration and delivery); **R1**, components and plugins that fill existing slots through their present contracts and extend along the slots' lines, with no base change; **R2**, a widened contract; **R3**, a new slot. The coverage pass comes first (amendment 4); only what R0 does not meet whole is traded, and every rung of a trade is scored. The scope's five questions for path A are answered for each rung under Alternatives.

### The coverage pass

| Need | R0, with the clause or the loop step | Verdict |
|---|---|---|
| **N7** adapt inside the game | A bounded setting is a fact of the world model (the extended fishery's `quota`, `notes/mission-3/closure/fishery/declaration.py`), written by a write action granted to a role (C-K1.3) within its stage's write scope (C-K2.7), held within bounds by a MUST guard on the posterior (C-P2.5). Today the open stage's write scope is `catch` and `stock`, and `quota` is read through the tally gauge, so the fishery's own declaration must declare a write of `quota` with its refused-confirm status (C-P1.3) through its one authority (C-B1.8), add `quota` to a stage's or step's scope (C-K2.6, C-K2.7), and add `set_quota` with its guard and grant: changes to the game, adopted through N8, each per case (the stress review's F3). The bounds sit in the declaration, so only a revision moves them (`notes/mission-3/design/sequencing.md`, section 8). The move is in the ledger with its versions (C-B3.3). A harvest queued on the old value becomes stale when the fact it read changes (C-B5.14, C-B5.25) | **met at R0**, not yet shown: no example writes `quota`. No trade |
| **N8** adapt onto the game | The designer writes a revision, governance adopts it under the rules of change, the custodian puts it into use (glossary *revision*, *rules of change*, *custodian*); the template game's delivery hands the adopted version to a rig (mission R-19). The version in force is recorded (C-P1.6) and named on every event (C-B3.3), so the ledger proves which rules applied to each move (R-9). A way back is a revision to a known earlier version | **in part.** No clause says what a move queued, or a request pooled, under one version meets when the next takes force (the stress review's F1). **T-1** |
| **N9** govern the designer and custodian | The glossary names governance, the governance surface, adjudication, the rules of change and the record of revisions (*legitimacy*, procedural sense); no contract or `spec/` symbol holds them (the VSM report, G1) | **missing as a form: T-2**. Its proof that what runs is what was adopted goes with N10 to **T-3** |
| **N10** the custodian's conduct | *Releases:* as N8. *Posture* (running, reduced, draining): the custodian can announce it outside the game, but no guard or listing row reads it. *Integrity:* each chain is checkable in order with an optional anchor, "a hash the custodian holds" (C-B3.9); a lost entry shows at the next link (C-B3.13) | *releases* with T-1. *Posture* **not met at R0**; met at R1 by T-1's pick, the same component. *Integrity* **in part**: the anchor is the custodian's, and nothing ties a version's label to the content that ran (the stress review's F2). **T-3** |
| **N11** learn | What is reported becomes a case (T2's G-2 and G-3 picks); continuous analysis reads the ledger; adjudication's rulings can lead to a revision (glossary); the change returns through N8 | **in part**: the loop runs, but nothing joins a revision to the findings behind it. Met by **T-2**'s pick; no trade of its own |

## Sources

- Prior art: `notes/mission-3/response-paths/a-prior-art.md` (A1), sections 1.2 (upgrades at a height), 1.4 (pause guardians, timelocks), 2 (runtime assurance, Simplex), 5 (Ostrom's levels of rules), 9 (best practices by level) and 10 (candidates by kind); T2's page, `notes/mission-3/closure/trades/t2-incident-reporting.md`, sections 2 (respond, recover, learn) and 5. Nothing is surveyed again (default 4).
- Research input, not requirements: the stress review, `notes/consultations/stress-review-adaptive-layers.md` (F1 to F4, F7, F8; section 3's scenarios; section 6, questions 1 and 3); the VSM report, `notes/consultations/vsm-byoo-substrate.md` (G1 (b), recursion).
- Contracts read, not edited: C-P1.6, C-P2.5 (`parts.md`); C-K1.3, C-K2.4, C-K2.7 (`couplings.md`); C-B1.5, C-B1.12, C-B1.14, C-B1.15, C-B1.16, C-B3.1, C-B3.3, C-B3.8, C-B3.9, C-B3.13, C-B3.17 (`bindings.md`); C-B5.4, C-B5.5, C-B5.9, C-B5.14, C-B5.16, C-B5.25, C-B5.27 (`adapter.md`). Mission: R-9, R-15, R-17, R-19. Glossary: *component*, *plugin*, *hookup*, *slot*, *game profile*.
- The form: `notes/mission-3/design/README.md`, "How to read a study"; S7 (`notes/mission-3/design/trade-studies/coupling-slot.md`) for its shape.

## Alternatives

### T-1: the boundary for moves in flight at a release (N8; N10's releases and posture)

| Rung | Option |
|---|---|
| R0 | **Drain by stopping calls.** The custodian's delivery stops serving the game's adapters, lets pooled requests resolve and receipts settle (C-B5.27), reads the rig's state for no queued move and no unknown status (C-B5.5, C-B5.16), and starts the rig on the new version, which establishes each position from what the rig holds (C-B5.16) |
| R1 | **A posture sensor and a drain guard.** A sensor adapter, a plugin the custodian binds, delivers the posture (running, reduced, draining) as a reading with its source and time (C-B1.5, C-B1.16), taken into an observed kind by the world model's observation update (C-B1.12); a small library of rules gives each write action a MUST guard on a condition over that kind (C-K2.4, C-P2.5). While draining, writes are refused with the reason in each listing row (C-B5.4), reads go on (C-B5.5), and receipts settle regardless (C-B5.27); at quiescence the delivery starts the new version, as R0. The posture reaches every case's guard by observation, not by a move, since each request's observation reads the sensors at its index (C-B5.35, C-B1.16, C-P1.9). For an outstanding actuation, the actuator adapter reads the outcome from the system of record under the actuation's key (C-B1.15) and delivers it as its own late receipt (C-B1.14, C-B5.27); a receipt the custodian composes would be invented (C-B1.14) and is not on R1 |
| R2 | **Stale at the boundary** (the stress review's F1). C-B5.14's stale test also asks the version in force to still hold; C-P1.6 says a version takes force at a recorded resolution index |
| R3 | **A release plan**, after the Cosmos SDK's upgrade module (A1, 1.2): name, resolution index and a handler that maps the state of play, with a cancel path; the base stops at the index, maps, resumes, and records where each version began |

### T-2: governance's form over the designer and custodian (N9; N11)

| Rung | Option |
|---|---|
| R0 | **Outside byoo.** The organisation governs under its own rules of change and keeps the record of revisions itself, for example in the template game's repository (R-19). byoo holds each event's version (C-B3.3) |
| R1 | **A second game** (recursion, the VSM report's G1 (b); default 5), built from components in existing slots. Its world model holds the first game's declaration (version and content digest, as facts) and its deployment's status; its rules are the rules of change as stages (proposed, adopted or refused, in force, in adjudication); its roles are designer, governance and custodian, and a role it declares to adjudicate a dispute between the designer and the custodian, whose grants by stage keep the duties apart (C-K1.3); governance supervises and does not adjudicate; enacting is a write that actuates through an actuator adapter over the custodian's delivery, and its receipt settles the move (C-B1.15, C-B5.27). A delay before force is a guard over a clock reading; an emergency revision is a stage with a narrow grant and an expiry (the stress review's F7). A proposal names the cases it answers (T2's report cases, continuous analysis's findings), joining learning to revision in the ledger (N11). Its ledger is the record of revisions (C-B3.8). Who changes its own rules is governance, outside byoo. The variant where the governed game holds its own revision stages is left out: play cannot change the rules of change (glossary) |
| R2 | **The version carries its adoption.** C-P1.6 and C-B3.3 widened: the version in force names who adopted it, when, and under which rules of change |
| R3 | **A revision contract.** The base declares revisions, adoption and the record of revisions (the VSM report's section 6, question 1 (c)) |

### T-3: proof, checkable by others, that what runs is what was adopted and the record is whole (N9; N10's integrity)

| Rung | Option |
|---|---|
| R0 | **An anchor handed out, and a replay by another party.** The custodian gives each chain's last hash to a holder governance names, at a cadence the organisation sets; the holder checks the exported chains against it (C-B3.9) and replays the events under the adopted declaration each names (R-9's test). Another declaration shows where replayed and recorded results first differ |
| R1 | **An anchoring pipeline.** A plugin in C-B3's append face, the pipeline the custodian binds for the ledger slot and which the ledger slot does not declare (C-P4.4; C-B3.13, C-B3.17; mission R-17). C-B3's interface leaves "whether to anchor, and how" to the custodian, beside C-B3.9's "a hash the custodian holds", so a holder other than the custodian may take the anchor. It forwards each entry's hash to governance's holder as it is appended, so the anchor is always current; the holder's check (C-B3.9) and replay are as R0. The base neither names nor breaks a chain (C-P4.4) |
| R2 | **A digest on every event** (the stress review's F2, claim 2): the declaration and binding in force, beside the version (C-B3.1's bundle, C-B3.3, C-P1.6) |
| R3 | **A witness**: a new hookup kind, a party outside the custodian that countersigns each chain's head |

### The five questions, for each rung

| Rung | Who may act | In or out | Recursion | Sequencing | Replay |
|---|---|---|---|---|---|
| T-1 R0 | the custodian, enacting governance's adoption | out | none | nothing in flight at the boundary; calls fail unseen while it drains | by ranges: each event names its version (C-B3.3) |
| T-1 R1 | the custodian, through its sensor; the guards refuse | out, seen in the game | none | as R0, and each refused write names the posture | by ranges; the posture readings and refusals recorded |
| T-1 R2 | the custodian; the base makes moves stale | out, seen in the ledger as stale moves | none | queued moves stale, even one whose actuation is done and whose receipt is to come | exact, the boundary's index recorded |
| T-1 R3 | governance schedules; the base stops and maps | both | a plan over the game's own declaration | a fixed index; the handler settles what waits | exact, with the applied plans |
| T-2 R0 | governance, in the organisation's forms | out | none | through T-1 | versions on events; revisions outside any ledger |
| T-2 R1 | the second game's roles: designer proposes, governance adopts or refuses, custodian enacts | in the second game; out for the first, by actuation | yes | enacting is T-1's release; an unknown receipt is a deployment not yet confirmed (C-B5.16) | the two ledgers join by version |
| T-2 R2 | governance; the base records it | in every event | none | through T-1 | each event names its adoption |
| T-2 R3 | governance, in a form the base declares | in the base | none | through T-1 | a revision record in the base |
| T-3 R0 | the named holder, with the export | out, after the fact | none | none | the check is a replay |
| T-3 R1 | the holder, fed at each append | out, at each append | none | none | as R0, with a current anchor |
| T-3 R2 | the base writes; anyone reads | in every event | none | none | each event names its content |
| T-3 R3 | the witness | out, a hookup | none | none | the countersigned heads |

## Criteria and weights

| Id | Criterion | Trace | Weight |
|---|---|---|---|
| 1 | Change to byoo: the base's contracts, slots, glossary terms and `spec/` changed; none scores 5 (R0 and R1), and a widened clause beats a new slot | amendments 4 and 5; the chief engineer's clarification of 09:38; R-15 | 0.30 |
| 2 | The bare game unchanged: a game that uses none of this declares nothing new and behaves as today; a new affordance is *may* | amendments 2 and 4; glossary *slot*, *game profile* | 0.20 |
| 3 | Fidelity to the need under stress: met whole in the stress review's scenarios, not only in the nominal case | N7 to N11; the stress review, section 3; A1, section 9 (L3) | 0.20 |
| 4 | Exact replay and evidence: each event read at its version in force; the record chained and answering upward | R-9; C-P1.6, C-B3.3, C-B3.8, C-B3.9; A1, section 9 | 0.10 |
| 5 | Accountability: who acts is named; the designer specifies, governance adopts, the custodian enacts; a response is contestable | glossary *governance*, *custodian*, *rules of change*, *adjudication*; A1, section 9 (L1; contestable) | 0.10 |
| 6 | Size and reuse: what must be built, anywhere, and whether it serves many games | amendment 5 (R1 judged on its size and reuse); adopt over invent (31 Dec 2026, 19:33) | 0.10 |

## Scores

### T-1

| | R0 stop calls | R1 posture sensor and guard | R2 stale at the boundary | R3 release plan |
|---|---|---|---|---|
| 1 | 5: no base change | 5: no base change | 2: C-B5.14 and C-P1.6, his (R-15) | 1: a slot, its contract and terms |
| 2 | 5: nothing declared | 5: a game that binds no posture sensor declares nothing | 4: every game's stale test reads the version | 4: *may*, but the base gains a stop at an index |
| 3 | 2: the boundary is empty, but calls fail with no reason a player can read, the drain leaves no entry, a receipt that never comes holds the release (C-B5.16 has no timeout), and an emergency fix waits | 3: empty boundary, seen: each refusal names the posture and reads go on; the stuck receipt and the wait remain | 3: nothing waits, but a move whose actuation is done turns stale and its late receipt changes nothing (C-B5.27): the record and the world part | 5: fixed boundary, mapped state, cancel path |
| 4 | 4: ranges by each event's version; where one began is read from the events | 5: as R0, with the drain itself recorded | 5: the boundary's index recorded | 5: the applied plans recorded |
| 5 | 3: the drain is the custodian's unrecorded act | 4: the custodian's posture is visible; its source is a label the binding makes true (C-B1.5; the stress review's F8) | 4: the custodian enacts; the stale moves are the base's, not a named role's | 4: governance schedules, with a cancel path |
| 6 | 5: a procedure, nothing built | 4: one sensor adapter and a condition per write; reused by any game, and by B2's degraded states | 4: two sentences and their tests | 2: a slot's machinery |
| **Total** | **4.10** | **4.40** | **3.30** | **3.20** |

### T-2

| | R0 outside byoo | R1 a second game | R2 adoption on the version | R3 revision contract |
|---|---|---|---|---|
| 1 | 5: no base change | 5: components only | 2: C-P1.6 and C-B3.3, his | 1: a contract and its terms |
| 2 | 5: nothing declared | 5: the governed game declares nothing new | 3: every event's bundle grows | 4: *may*, but a new form in the base |
| 3 | 2: adoption happens with no form, and a dispute between designer and custodian rests on evidence the custodian holds | 4: propose, adopt, refuse, adjudicate (by a role the second game declares), record, with learning joined; the second game has a custodian too, and its proof rests on T-3 | 3: who adopted is named, but proposals, refusals and disputes have no form | 5: every part declared |
| 4 | 2: the record of revisions lies outside any ledger | 5: a chained record of revisions (C-B3.8) | 4: the adoption on each event, but no record of proposals or refusals | 5: a record in the base |
| 5 | 3: duties kept apart only as the organisation says | 5: grants by stage keep duties apart; adjudication is a stage | 3: who adopted is named, but no duty is kept apart | 3: byoo would say how governance decides, which the glossary says it does not |
| 6 | 5: nothing built | 4: an example game of about the fishery's size and one actuator adapter; one game serves every game it governs | 4: two sentences and their tests | 2: a contract's machinery |
| **Total** | **3.90** | **4.70** | **2.90** | **3.10** |

### T-3

| | R0 anchor and replay | R1 anchoring pipeline | R2 digest on every event | R3 witness |
|---|---|---|---|---|
| 1 | 5: no base change | 5: a plugin in the custodian's pipeline | 2: C-B3.1's bundle, C-B3.3, C-P1.6, his | 1: a hookup kind, its contract, a term |
| 2 | 5: nothing declared | 5: nothing declared | 3: every bundle field is on every event (C-B3.1), so every game's entries change | 4: *may* |
| 3 | 3: found after the fact, by a replay; the anchor only as fresh as its cadence; unexercised parts of a declaration unseen | 4: the anchor current at each append, so a dropped entry shows at once; content still proved by replay | 5: each event names its content; a dispute is settled by a hash | 5: each head countersigned |
| 4 | 4: the chain check and a replay at each version; content proved by behaviour, not named | 4: as R0; its fresher anchor is criterion 3's | 5: each event names its content | 5: countersigned heads and the chain |
| 5 | 4: a holder other than the custodian | 4: as R0, though the custodian runs the pipeline | 4: the custodian still writes the digest | 5: a party outside the custodian |
| 6 | 5: a hand-off, nothing built | 4: one pipeline plugin, reused by any game with a ledger | 4: one field and its tests | 2: a hookup kind's machinery |
| **Total** | **4.40** | **4.50** | **3.50** | **3.30** |

## Robustness

**Method** (rerunnable, as the design record's "How to read a study" says). A script run in scratch, not kept; its output is in the trace. Single-weight sweeps: each criterion's weight x runs from 0 to 1, the others scaled as w_j (1 - x) / (1 - w_k), with exact crossings. `random.Random(4)`, reseeded before each distribution: random weights, one `expovariate(1.0)` per criterion in table order, normalised; cell shifts, `choice((-1, 0, 1))` per rung and criterion in table order, clipped to 1 to 5, at the base weights; totals rounded to nine decimals, a tie sharing its draw.

**T-1.** R1 leads R0 by 0.30. Criterion 3 above 0.500, R3 leads; criterion 6 above 0.308, R0 leads; criteria 1, 2, 4 and 5: none (at 1, R0 and R1 tie on criteria 1 and 2, and R1, R2 and R3 on 4 and 5; at criterion 1's weight 0, R1 and R3 tie). Random weights (20,000 draws, seed 4): R1 76.4%, R0 12.5%, R3 11.2%, R2 0.0%. Cell shifts (20,000 draws, seed 4): R1 77.4%, R0 21.6%, R2 0.9%, R3 0.1%.

**T-2.** R1 leads R0 by 0.80. Criterion 3 above 0.692, R3 leads; criterion 6 above 0.500, R0 leads; criteria 1, 2, 4 and 5: none (at 1, R0 and R1 tie on 1 and 2, R1 and R3 on 4). Random weights (20,000 draws, seed 4): R1 96.1%, R0 2.7%, R3 1.2%, R2 0.0%. Cell shifts (20,000 draws, seed 4): R1 98.1%, R0 1.9%, R2 0.0%, R3 0.0%.

**T-3.** R1 leads R0 by 0.10. Criterion 3 below 0.111, R0 leads, and above 0.600, R2 leads; criterion 4 above 0.550, R2 leads; criterion 5 above 0.591, R3 leads; criterion 6 above 0.182, R0 leads; criteria 1 and 2: none (at criterion 1's weight 0, R1 and R3 tie). Random weights (20,000 draws, seed 4): R0 45.3%, R1 32.1%, R3 12.7%, R2 9.9%. Cell shifts (20,000 draws, seed 4): R1 63.3%, R0 36.4%, R2 0.3%, R3 0.0%. **A close call, which random weights give to R0.** The pick rests on the ladder's stop rule (Recommendation), not on the sweep: R0 leaves scenario N10 unmet.

## Recommendation

| Need | Rung | What is built, the slot it fills, and the clauses it relies on |
|---|---|---|
| N7 | R0 | In the fishery's own declaration: a declared write of `quota` with its status, through its one authority; `quota` in a stage's scope; `set_quota` with a MUST guard on the posterior and a grant: C-P1.3, C-B1.8, C-K2.6, C-K2.7, C-K1.3, C-P2.5, C-B5.14 |
| N8; N10's releases and posture | R1 (T-1) | **A posture sensor adapter** (a plugin in a sensor hookup the custodian binds) and **a drain guard** (a condition per write, in the rules slot): C-B1.5, C-B1.12, C-B1.16, C-K2.4, C-P2.5, C-B5.4, C-B5.5, C-B5.16, C-B5.27; with the drain as the release procedure of the template game's delivery (R-19) |
| N9; N11 | R1 (T-2) | **A second game**: components in the world model, rules, roles and ledger slots, and an actuator adapter over the custodian's delivery: C-P1.6, C-K1.3, C-K2.7, C-P2.5, C-B1.15, C-B3.8, C-B5.16, C-B5.27 |
| N9's proof; N10's integrity | R1 (T-3), by the stop rule | **An anchoring pipeline plugin** in C-B3's append face, which the custodian binds for the ledger slot (C-P4.4), with replay by governance's holder: C-B3.8, C-B3.9, C-B3.13, C-B3.17, C-P4.4; R-9 |

**The ladder's stop rule.** Each pick stands on what the rung below leaves unmet, not on its margin. T-1: at R0 the posture is unseen, so N10's posture part is unmet. T-2: at R0 governance has no form and no chained record of revisions. T-3: at R0 the anchor is only as fresh as its cadence, so a last entry dropped after the last hand-off does not show against a stale anchor (C-B3.9), and scenario N10 fails.

**Together.** Every need in this group stops at R0 or R1: no contract, slot, glossary term or `spec/` changes, as the chief engineer asked. Three components are built (the posture sensor with its guard, the second game, the anchoring pipeline), each reusable across games. Two design consequences for the F units and S: a posture sensor that cannot be read makes a MUST guard refuse every write (C-B5.9), so the designer may prefer a SHOULD, which warns; and T-1's outstanding actuation is settled only by the actuator adapter's own late receipt, read from the system of record under the actuation's key (C-B1.14, C-B1.15, C-B5.27), never by a receipt the custodian composes. T-1's R1 answers the stress review's question 3 by keeping the boundary empty, rather than choosing among (a), (b) and (c) for what waits.

**A1's six kinds, placed** (section 10). (1) Pausing an action or a stage and (2) freezing a role are N3's, and B2's, inside the game; from outside, the posture reading (N10) and the custodian's withdrawal of an actor's access at identification, an existing L1 act, are this page's. (3) Changing a setting within its bounds is N7, at R0. (4) An emergency revision is T-1's drain with T-2's fast-path stage; whether the fast role may also resume, left open by A1 (1.4), is the second game's grants. (5) A return to an earlier version is another revision through T-1; the known-good version held ready is a fact of the second game, and Simplex's automatic switch is not taken, since putting a version into use stays the custodian's. (6) Shutdown to settlement is N6, B2's; the draining posture and T-3's current anchor serve its close. Kinds 1, 2 and 6 share one component from outside, the posture sensor; no kind needs a slot of its own.

**Past trades touched** (02:22 (2)). None rescored. T2's G-2 and G-3 picks are used as they are; its G-1 pick (persistence in the rig) feeds N11's loop.

**Proposed text for him (R-15): none.** No pick changes a contract's or the glossary's meaning. The rungs that would (T-1 R2: C-B5.14, C-P1.6; T-2 R2: C-P1.6, C-B3.3; T-3 R2: C-B3.1, C-B3.3, C-P1.6; each R3: a new contract) are drafted only if one reopens. The stress review's optional glossary line, a game laid over another game's declaration, is not needed: *fieldsite* is the setting a game is laid over, the organisation included, and a game is part of the organisation.

**N9's disputes, reworded** (`work-packages/WP37-decisions.md`, Fri 01 Jan 2027, 22:02 and 22:05). Governance supervises the designer and the custodian and does not rule inside a game. The second game closes its own loop like any game, so a dispute between the two is settled by a role it declares. T-2 R1's roles, its criterion 3 cell and N9's scenario now say so; no rating changed.

### Scenarios with sample organisations, for the F units (named, not written)

| Need | Scenario (the extended fishery first); the component it exercises | Stress set |
|---|---|---|
| N7 | A fishing association: the warden's `set_quota` within its bounds while harvests are queued; a value outside the bounds refused; queued harvests that read the old value found stale (R0) | the stress review's scenario 2, first half |
| N8 | The association's designer releases a version with a wrong bound; the custodian's posture goes to draining, writes are refused with the reason, one outstanding actuation is settled by the actuator adapter's late receipt, read from the system of record; the fix is released, then a return to the earlier version; a replay across both boundaries gives every recorded result (posture sensor and drain guard) | scenarios 2 (second half) and 4 |
| N9 | A second game over the fishery's declaration: the designer proposes, governance adopts, the custodian enacts by actuation with a receipt; a refused proposal; a dispute taken to adjudication by a role the governance game declares (the second game) | scenario 5 |
| N10 | A custodian outage in mid-season: posture reduced, then draining, harvests refused with reasons (posture sensor); each entry's hash at governance's holder, and a dropped last entry shown against it (anchoring pipeline) | scenarios 3 and 8 |
| N11 | What is reported (T2's report case: `depletion` outside its range) is named by the designer's proposal in the second game; the adopted revision's entry names the case (the second game) | T2's item for E3, then scenario 4 |
| N9, N10 | The custodian runs a declaration other than the adopted one; governance's holder, replaying, finds the first differing result (anchoring pipeline) | scenario 5 |

## Losing options and what would reopen them

- **T-1 R0, stopping calls.** Stays the fallback where a game binds no posture sensor; reopens as the pick if size weighs above 0.308 (the sweep's crossing).
- **T-1 R2, stale at the boundary** (C-B5.14, C-P1.6; his). Reopen if a game cannot drain, for example one whose receipts routinely outlast any release, and only with a rule for a move whose actuation is done: its late receipt would have to apply it (C-B5.27), or the record and the world part.
- **T-1 R3, a release plan.** Reopen if releases must take force at an index fixed in advance across several rigs at once, as a chain's upgrade does, or if state mappings between versions become common enough to outweigh a slot.
- **T-2 R0, outside byoo.** Stays open to any organisation that governs through its own forms; the second game is an example, not a requirement.
- **T-2 R2 and R3.** Reopen if several organisations' second games converge on one form, so that a contract would record practice rather than invent it (adopt over invent).
- **T-3 R0, an anchor by hand.** The close call: reopen if the pipeline plugin proves heavier than a hand-off at the organisation's cadence.
- **T-3 R2, a digest on every event** (C-B3.1, C-B3.3, C-P1.6; his). Reopen if a dispute must be settled without a full replay, or if a declaration's unexercised parts matter to adoption.
- **T-3 R3, a witness.** Reopen if an outside party needs proof it holds itself at each append, under external legitimacy.
