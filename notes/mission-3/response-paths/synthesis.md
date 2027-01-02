# Response paths: the synthesis (D-3)

| | |
|---|---|
| **Status** | WP37's deliverable D-3 (`work-packages/WP37-scope-of-work.md`, G3, G4, R-4; amendments 1, 4, 5 and 6 govern; unit S, `work-packages/briefs/wp37-s-brief.txt`). A recommendation for the ACE; nothing here is adopted, and no pick is reopened. Written on Fri 01 Jan 2027 from 10:00 (`TZ=America/New_York date`). The unit's trace is `work-packages/WP37-S-trace.md` |
| **Reads** | The needs he approved (`needs-proposal.md`); A2's and B2's trades as merged after their reviews (`a-trade.md`, `b-trade.md`; `work-packages/WP37-decisions.md`, 09:54 and 09:56); their prior art (`a-prior-art.md`, `b-prior-art.md`); T2's page (`notes/mission-3/closure/trades/t2-incident-reporting.md`). Research input, not requirements: the stress review (`notes/consultations/stress-review-adaptive-layers.md`) and the VSM review (`notes/consultations/vsm-byoo-substrate.md`) |
| **Read at** | `dev` with WP37-A2 and WP37-B2 merged in, at `da0df85cb`; contracts as merged in `notes/mission-2/architecture/contracts/` |

For byoo's own things the page uses the glossary's words (`docs/vocabulary/glossary.md`). *Posture*, *drain*, *register*, *band* and *latch* are everyday words, as the trades use them; prior art's names are used only as its names. No term is proposed.

**In one paragraph.** Under amendments 5 and 6, every need but N2 and N10 stops at rung 0, the machinery as built with a guide for a real activity; N2 stops at rung 1 for one build reused across games, the band coupling. No contract clause, slot, glossary term or `spec/` symbol changes for them. Every act of a player, the provisioned agent's included, is declared in the game. N10 climbs to rung 2 for one part only, play while the ledger is down, and asks one thing of him: a binding option in C-B5.18, *may*. In the coverage table one part of one cell stays not buildable until he rules on it: a write that needs a known append (N10).

## 1. Each need and its pick

"Rung" is amendment 5's: 0, the machinery as built; 1, components that fill existing slots through their present contracts; 2, a widened contract; 3, a new slot. Each need stops at the first rung that meets it. Amendment 6: rung 0 includes a guide for a real activity of governance, the designer or the custodian (section 1.2).

| Need | Rung | Settled by | What carries it |
|---|---|---|---|
| **N1** know the state of play against its envelope | 0 | B2's coverage pass | metrics against their acceptable ranges (C-P3.3); the assessment's `within` (Q4's seam); a ledger rule recording each assessment (C-B5.18, C-K5); continuous analysis reading the record out |
| **N2** warn before a limit is crossed | 1 | B2's N2 trade: 4.55 against rung 0's 4.40 | the declared band (a SHOULD guard at a tighter threshold), with **the band coupling** and **the provisioned agent** latching a fact by a move the game declares and grants to the agent's role |
| **N3** respond inside the game | 0 (amendment 6) | B2's N3 trade: 4.55 against 4.50 (close) | rung 0's shape (withdrawal, a recovery stage, plays, recovery guards unlike the hazard's, the designer's reach check), with **the provisioned agent** as the mover and **the handler** reaching a person; sanctions against one player at rung 0, through the organisation's authority (C-B4.5, C-B5.2) |
| **N4** report and escalate | 0 | B2's coverage pass: T2's picks, G-1 B, G-2 A, G-3 B, not reopened (02:22 (2)) | a `report` action starting a case; triage as a stage; escalation as an actuation with a receipt; persistence counted in the rig (section 7) |
| **N5** degrade gracefully | 0 (amendment 6) | B2's N5 trade: 4.45 against 4.25 | **the register sensor**, a `regime` kind every case's guards read; the example's resume action (rung 0), so the safe stage can be left |
| **N6** wind down in order | 0 (amendment 6) | B2's N6 trade: 4.55 against 4.25 | the register reading *draining*, and **the provisioned agent** running the steps to quiescence and the closing write; the anchor's holder is N10's |
| **N7** adapt inside the game | 0 | A2's coverage pass | a `quota` fact written by a granted `set_quota` under a MUST guard on the posterior, declared in the fishery's own declaration (C-P1.3, C-B1.8, C-K2.6, C-K2.7, C-K1.3, C-P2.5, C-B5.14) |
| **N8** adapt onto the game | 0 (amendment 6) | A2's T-1: 4.40 against 4.10 | **the posture sensor and drain guard**; the drain as the release procedure of the template game's delivery (R-19) |
| **N9** govern the designer and custodian | 0 (amendment 6) | A2's T-2: 4.70 against 3.90; its proof by T-3: 4.50 against 4.40 (close; by the stop rule) | **the second game**, and **the anchoring pipeline** with replay by governance's holder |
| **N10** keep operating safely as custodian | posture, integrity: rung 0 (amendment 6); the ledger down: rung 2 | A2's T-1 and T-3 (posture, integrity); B2's coverage pass (a hookup down: rung 0); B2's N10 trade (the ledger down: rung 2, 3.65 against rung 1's 4.10, by the ladder) | **the posture sensor**, **the anchoring pipeline** and **the register sensor** reading *unrecorded*; C-B5.18's binding option once he rules (section 4) |
| **N11** learn | 0 (amendment 6) | A2's T-2, no trade of its own | **the second game**: a proposal names the cases it answers (T2's report cases, continuous analysis's findings) |

### The picks' parts in drop-in form (amendments 1 and 6)

The functional slot is the slot the component fills, with its place in the game profile; where it fills none, the reason. Each part is (a) declared in the game, (b) the custodian's hookup or binding under an existing contract, with the custodian's guide, or (c) the organisation's. Every component is optional in use: a game that uses none declares nothing new and behaves as today. The clauses are the contracts' own, each with its own test form; the test forms below are what an F run asserts through those clauses.

| Component (needs) | Kind (a, b, c); slot; game profile | Logical clauses | Test forms for the F run | Physical build |
|---|---|---|---|---|
| **Band coupling**, parameterised by kind, inner threshold and latch fact (N2) | (a) in the game's couplings slot, answering a SHOULD guard's condition, **may**; rung 1 only as the one build reused across games | C-K7.1 to C-K7.6; C-P2.5; C-K2.3, C-K2.9 | stock inside the band: `harvest` admitted with a warning naming the condition; an unknown stock read as cannot be determined, never false (C-K7.3); the coupling raising under the SHOULD: a warning of its failure type (C-K7.5); a fact outside its declared names refused at assembly (C-K7.1) | F1, in `response-paths/fishery/`, on E2's coupling slot |
| **Provisioned agent**, running plays implemented as skill files: latch (N2), recover (N3), wind down (N6) | **(a), declared in the game**: its role in the roles slot (**should**, C-P5); its standing grants (C-K1.3, C-K1.4) and the moves it may make, with their write scope and guards, in the rules (**must**, C-K2.7); its plays in the playbooks (**should**, C-P6.5). Only its provisioning, running it and keeping it live, is the custodian's, with the custodian's guide (glossary *principal*); what prompts it is its own policy or its play's text, which the base never reads (C-P6.3, C-P6.7), so C-P6.8 holds | C-P5; C-K1.3, C-K1.4; C-B5.1, C-B5.2, C-B5.3, C-B5.22; C-P6.5; C-B5.5; C-B4.5 | each of its moves attributed like any player's and admitted only under its role's grant at the stage; its play offered in the listing rows for its role and stage; quiescence read from the rig's state with no role check; its claim withdrawn by the authority: its next move refused as not permissible | F1, a scripted player in the test, provisioned for the fisheries office |
| **Register sensor** over the organisation's own register, giving a `regime` kind: *running*, *reduced*, *draining*, *unrecorded* (N5, N6, N10) | (b) a sensor hookup under C-B1, with the custodian's guide; the register and its monitor (c); the `regime` kind (C-P1.9) and its guards (a), **must** | C-P1.9; C-B1.5, C-B1.12, C-B1.13, C-B1.16; C-K2.3; C-P2.5, C-P2.6; C-B5.9 | every reading carries source, procedure and time; a sensor with no procedure refused at assembly; *reduced*: `harvest` refused with its reason in every case, `restock` and `survey` admitted; the register unreadable: a MUST refuses as cannot be determined, a SHOULD warns | F1, an emulated register in `response-paths/fishery/` |
| **Handler** holding a recovery move that cannot be determined for a person (N3) | (b) the binding's part under C-B5.24, with the custodian's guide; the person it reaches (c) | C-B5.24; C-P2.5 | the same declarations assemble with and without it; with both gauges out, `restock` held for the warden; a MUST that cannot be determined is never let past, held or refused as cannot be determined | F1, in the fishery's binding |
| **Posture sensor and drain guard** (N8; N10's posture) | (b) a sensor hookup under C-B1, with the custodian's guide; the drain guard (a) in the rules, **must**, used only where a game binds the sensor | C-B1.5, C-B1.12, C-B1.16; C-K2.3, C-K2.4; C-P2.5; C-B5.4, C-B5.5, C-B5.16, C-B5.27; C-B1.14, C-B1.15 for an outstanding actuation | *draining*: each write refused with the posture named in its listing row, reads returned; an outstanding actuation settled by the actuator adapter's late receipt, read from the system of record under the actuation's key; no receipt composed; at quiescence the new version started, every event naming its version (C-B3.3), and a replay across the boundary giving every recorded result | F2 |
| **Second game** over the first game's declaration (N9, N11) | (a) a game declared with byoo as built; its actuator adapter (b), C-B1.14, C-B1.15; its own world model and rules (**must**), roles and ledger (**should**), and an actuator hookup over the custodian's delivery; the governed game fills nothing new | C-P1.6, C-K1.3, C-K2.7, C-P2.5, C-B1.15, C-B3.8, C-B5.16, C-B5.27 | the designer proposes, governance adopts, the custodian enacts by actuation and its receipt settles the move; the designer's own adoption refused as not permissible; an unknown receipt leaves the deployment unconfirmed; the record of revisions linked in one chain | F2, an example game of about the fishery's size |
| **Anchoring pipeline** sending each entry's hash to governance's holder (N9's proof; N10's integrity) | (b) the ledger's export under C-B3's append face; the holder (c), governance's; the ledger slot's append face, the pipeline the custodian binds and the slot does not declare (C-P4.4); **should** (the slot) | C-B3.8, C-B3.9, C-B3.13, C-B3.17; C-P4.4 | the last entry dropped: shown against the holder's current anchor, not shown without one; the pipeline cannot alter the bundle; the base keeps no store; a replay under another declaration shows the first differing result | F2, on E4's ledger through the node |

### Picks that rest on readings a fresh review confirmed

- **T-1's outstanding actuation** is settled by the actuator adapter reading the outcome under the actuation's key and delivering it as its own late receipt (C-B1.14, C-B1.15, C-B5.27), not by a receipt the custodian composes (09:54). T-1's posture reaches every case by observation, not by a move.
- **T-2's second game** holding the first game's version and digest as facts is within C-P1 (09:54).
- **T-3's slot** is C-B3's append face, whose interface leaves whether and how to anchor to the custodian, so another holder may take the anchor (09:54). T-3 rests on the stop rule, not the sweep.
- **B2's four components** stretch no contract (09:56): the band coupling reads declared facts; the register sensor's readings are not case-scoped, since C-K2.7 scopes only writes; the handler's hold for a person is C-B5.24's; a play's text is free under C-P6.8. Graduated sanctions at rung 0 hold (C-B5.2, C-B4.4, C-B4.5). The agent is declared in the game (a); only its provisioning is the custodian's.

### 1.2 The guides rung 0 rests on (amendment 6)

| Guide | Role | Activity | Needs |
|---|---|---|---|
| the designer's guide to response paths | game designer | declaring bands and latches, recovery stages with the reach check, the agent's role, grants, moves and plays, `regime` guards, safe and wind-down stages, bounded settings, drain and posture guards, report cases | N2 to N8, N10 |
| the custodian's operating guide | custodian | provisioning each agent for its principal and keeping it live; binding and securing the register and posture sensors; naming a handler; releasing by drain, with an outstanding actuation settled by the actuator adapter's late receipt; binding the anchoring pipeline and the escalation channel | N2 to N6, N8 to N10 |
| governance's guide to revision and proof | governance | setting acceptable ranges and reading the publication; running the second game (propose, adopt, refuse, and adjudication by the role it declares); naming the anchor's holder, checking the chain and replaying | N1, N6, N9 to N11 |

## 2. How the picks meet

- **What path A reaches that the rules cannot.** A release, a return to an earlier version, adoption and refusal, and the anchor held by another all act on the game or its deployment, not in play; play cannot change the rules of change (glossary). So N8, N9 and N10's integrity are carried outside the game, by the custodian's sensor, the second game's actuation and the pipeline. A receipt that never came is settled only by the actuator adapter, never by a move.
- **What the rules reach that path A cannot.** A refusal at the edge of a range, a warning in the band, and a recovery move in one case are the game's own (N2, N3). The second game acts on the deployment and makes no move in the governed game's cases; sanctions against one player are the organisation's authority, not a response on the game.
- **Where they share a component.** A2's posture sensor and B2's register sensor have one shape: a reading with a labelled source that every case's guards read, with *running*, *reduced* and *draining* in common and *unrecorded* B2's alone. Both rest on the custodian's binding for trust, since a source is a label (stress review F8). B2's closing write (N6) is checked against A2's current anchor (T-3).
- **Where they pull apart.** A drain guard on every write also withdraws the recovery moves of N3 while a release drains: the stress review's F6 again, from outside. The designer chooses which writes the drain guards; a recovery move left unguarded keeps the boundary from being empty, which T-1's pick assumes. A posture sensor that cannot be read makes a MUST refuse every write (C-B5.9), so a designer may prefer a SHOULD, which warns (A2).

## 3. The coverage table

Rows are the needs (amendment 4); columns are the four parties. Each cell names the affordance with which that party builds the need, or reads "not buildable" or "not this party's". Each row's reading says whether it is the game acting on play or the organisation acting on the game: players act inside the game, and the other three act from outside it, through the loop and their guides. This is framing only, and proposes no glossary entry.

| Need | Game designer | Custodian | Players | Governance |
|---|---|---|---|---|
| N1, the game acting on play | metrics with acceptable ranges (C-P3.3); a ledger rule recording each assessment (C-K5) | binds the sensors and the ledger pipeline; runs the rig | the assessment's `within` on the reply (Q4's seam) | sets the acceptable ranges on its surface; continuous analysis over the recorded assessments, and reads the publication |
| N2, the game acting on play | a band under a SHOULD guard (C-K2.3, C-K2.9); the band coupling (C-K7); the latch fact, the latch move and its grant to the agent's role; the latch play | provisions the latching agent and keeps it live; binds the coupling's build | a warning with its reason in the result and the listing (C-B5.4); the agent's latch move | not this party's; the band sits inside the range it sets |
| N3, the game acting on play | withdrawal guards; a recovery stage with plays; recovery guards unlike the hazard's; the reach check; the agent's role and its grants at the recovery stage | provisions the recovery agent; names the handler (C-B5.24) | the agent's and the warden's recovery moves; a person reached by the handler | adjudication of a breach as a case; the organisation's authority withdraws a claim (C-B4.5) |
| N4, the game acting on play | a `report` action; triage as a stage; an `escalate` write (T2) | the channel's actuator adapter and its recipients; persistence counted in the rig (phase 5) | report, triage and escalate moves | a recipient of escalation; *reported* is his (H18) |
| N5, the game acting on play | guards on the `regime` kind in every case; a safe stage with a resume action | binds and secures the register sensor; may set *reduced* | refusals and warnings with reasons; `restock` and `survey` stay | the regime named in the organisation's register, outside the game |
| N6, the game acting on play | stages with no write scope; the wind-down play; a closing write; the agent's grants for the moves to those stages | provisions the wind-down agent; an actuator adapter that reads an outstanding outcome (C-B1.15); the anchoring pipeline | the agent's moves; quiescence read from the rig's state (C-B5.5) | names the anchor's holder and checks the closed chain (C-B3.9); the decision to stop is the organisation's |
| N7, the game acting on play | a writable `quota` with its bounds, guard and grant | not this party's beyond binding the write's one authority (C-B1.8) | the warden's `set_quota` | the bounds, moved only by revision (N8, N9) |
| N8, the organisation acting on the game | the revision; the drain guard on each write it chooses | the posture sensor; the drain; starts the new version | refusals naming the posture; reads go on | adopts the revision, in the second game |
| N9, the organisation acting on the game | proposes, in the second game | enacts by actuation with a receipt; runs the anchoring pipeline | a role in the second game where governance grants one (Ostrom's principle 3) | supervises: adopts and refuses in the second game, where a role that game declares adjudicates; its holder replays (T-3) |
| N10, the organisation acting on the game | guards on posture and on *unrecorded*; a guard on an unknown status (C-B5.16) | the posture sensor; the anchoring pipeline; its monitor writes *unrecorded*; **a write that needs a known append: not buildable** until he rules on C-B5.18's option | not this party's: each result shows the posture and the log outcome (C-B5.4, C-B5.18) | holds the anchor and replays (T-3) |
| N11, the organisation acting on the game | a proposal naming the cases it answers | runs the rig | report cases (T2, G-2 A) | continuous analysis and its findings; adopts revisions that name their findings; adjudication's rulings |

**One "not buildable" cell remains, in part: N10, the custodian's.** With the picks as they stand, a game cannot ask that no write apply without a record. The register's *unrecorded* reading under a MUST guard narrows the window but cannot close it, since a move may apply unrecorded before the reading changes (B2, N10 rung 1). The gap closes only with C-B5.18's binding option (section 4.1), which is his. Every other cell is built from existing slots, hookups and the loop he named. Two increments the needs do not require stay his as well: a report filed as *reported* (H18), and a grade reported in the assessment (B2's N2 rung 2a, open point 9).

## 4. Proposed text for him, gathered; not adopted

### 4.1 N10: C-B5.18's binding option (B2)

- **The text** (B2, Recommendation). C-B5.18 gains: "A binding may declare that a write needs a known append; where it does, the append precedes the actuation, and an unreachable pipeline or an append of unknown outcome refuses the write as cannot be determined, nothing actuated."
- **As corrected (S; section 7).** "A binding may declare that a write needs a known append; where it does, the move's entry, recording the decision and the actuation asked and no outcome, is appended before the actuation, the one exception to logging as the last step, and an unreachable pipeline or an append of unknown outcome refuses the write as cannot be determined, nothing actuated. What follows is logged after it, as the last step: the refusal, or the actuation's outcome (stale included, C-B5.14) and any later receipt (C-B5.27); so an early entry that landed though its append's outcome was unknown (C-B3.13) is followed in its chain by the refusal, and until that entry is appended the result states the refusal beside a cannot-be-determined log outcome." C-B5.14 is unchanged: its conditions are necessary, not sufficient.
- **Its test form.** "Under the option, a write while the pipeline is unreachable: refused as cannot be determined, nothing actuated; without it, the same write applies and its result carries the log outcome cannot be determined."
- **Its place.** The binding, *may*; the default is today's behaviour, so the bare game is unchanged. It answers the stress review's question 4 with (b). A note on the clause's first sentence is in section 7.

### 4.2 Losing options that would touch the base, listed only as reopen conditions

No text is drafted for these; each is drafted only if it reopens.

| Option | Would touch | Reopens if |
|---|---|---|
| T-1 R2, stale at the boundary | C-B5.14, C-P1.6 | a game cannot drain, and with a rule for a move whose actuation is done |
| T-1 R3, a release plan | a new slot | releases must take force at an index fixed in advance across several rigs, or state mappings become common |
| T-2 R2 and R3, adoption on the version; a revision contract | C-P1.6, C-B3.3; a new contract | several organisations' second games converge on one form |
| T-3 R2, a digest on every event | C-B3.1, C-B3.3, C-P1.6 | a dispute must be settled without a full replay, or unexercised parts of a declaration matter to adoption |
| T-3 R3, a witness | a new hookup kind | an outside party needs proof it holds itself at each append |
| N2 2a and 3, named ranges; a grades slot | C-P3.3, open point 9; a new slot | two or more scenarios need a grade in the assessment, or he rules open point 9 so a gate may read a range |
| N2 2b, a coupling that keeps state | C-K7.1, C-B5.4 | its state can be recorded for replay |
| N2 2c, a barrier form of improvement rule | C-P3.5, C-K4.3, C-K4.8 | a game needs correction scaled to the distance from the edge, after H17 |
| N3 2a, a play addressed by a condition | C-P6.8 | the F runs show the recovery play missed at the recovery stage |
| N3 2b, a role a granted move can suspend | C-P5.2, C-P5.4, C-P5.5 | he lifts C-P5's future scope (30 Dec 2026, 13:10 (1.4)), or claims cannot change fast enough for a sanction to bite |
| N3 3, N5 3, N6 3, the base acting on a condition | *move*, LB13, a new act and word | no agent can be kept live where a response must follow at once |
| N5 2 and N6 2, a game-scope kind (and an anchor the base requires) | C-K2.7, C-P1 (and C-B3.9) | a register's label proves too weak a source for a whole-game regime (F8) |
| N10 3, a status slot | a new slot | several games need the same status and their custodians ask for it in the base |

### 4.3 T2's items, cross-referenced

H18, a participant's report filed as *reported* (C-B3.2, C-P2; T2 section 6 item 2), and H19, the word *incident* (T2 section 6 item 1), are in the packet (`notes/mission-3/design/whole-design-review.md`) and are not repeated here. N4's pick stands without either.

### 4.4 Not contract text

- **The guides** are in section 1.2; the custodian's guide carries the agent's provisioning and liveness, on which N2, N3 and N6 rest.
- **Not proposed.** The stress review's glossary line, a game laid over another game's declaration, is not needed (A2): a game is part of the organisation, and *fieldsite* already covers it. No slot or game-profile text is proposed, since no pick changes either.

**Past trades reopened:** none. A2 and B2 change no cell of a past table; T2's picks and Q4's seam are used as they are.

## 5. What the F units test

F1 takes B2's needs and N10's in-game part; F2 takes A2's and N10's custodian part. One scenario per need on the extended fishery, each extended by import; B2's sample organisation is the fisheries office (warden, and the agent's principal), the licence holders (skippers) and the science panel (assessor), and A2's is a fishing association with a designer, governance and a custodian. Stress scenarios are numbered as in the stress review's section 3.

| Need | Unit | Scenario | Component | Stress set | Waits on, beyond the gate and E1b |
|---|---|---|---|---|---|
| N1 | F1 | a season's assessments recorded; `depletion` leaves its range; a test-side reader of the recorded assessments reports it | rung 0 | 6 | E4 (the ledger rule, C-K5) |
| N2 | F1 | stock falls into the band: `harvest` admitted with a warning; the agent sets the latch fact to *amber*; the latch holds just inside the edge and clears well inside; a split haul meets the same warning | band coupling; agent | 6 | E2 (couplings; the playbooks for the latch play) |
| N3 | F1 | a gauge fails in a collapse: `harvest` refused; the agent moves the case to recovery, where `restock` is guarded on a second gauge; both out, the handler holds `restock` for the warden, who cannot pass the MUST; a second breach adjudicated and the claim withdrawn | agent; handler | 1 | E2 (the playbooks) |
| N4 | E3, cited by F1 | T2's carried item, as written | T2's | T2 | E3; E4 for the chain |
| N5 | F1 | a pause mid-haul: the register reads *reduced*; every case refuses `harvest` with its reason and admits `restock` and `survey`; back to *running* | register sensor | 7, 8 | none further; E3 if the register needs more than the gauges' sensor path |
| N6 | F1 | the scheme ends: *draining*; a queued `harvest`'s receipt settles it; the agent reads no queued move and makes the closing write; the chain checked against the anchor | register sensor; agent | section 5 | E2 (the playbooks); E4 |
| N7 | F2 | `set_quota` within bounds while harvests are queued; a value out of bounds refused; queued harvests stale | rung 0 | 2 (first half) | none further |
| N8 | F2 | a release with a wrong bound: *draining*, writes refused with the reason, an outstanding actuation settled by the adapter's late receipt; the fix, then a return; a replay across both boundaries | posture sensor; drain guard | 2 (second half), 4 | E4 (the replay; C-B3.3); E3 if the posture needs more than the gauges' sensor path |
| N9 | F2 | the second game: a proposal adopted and enacted by actuation with a receipt; one refused; a dispute taken to adjudication by a role the governance game declares; a custodian running another declaration found by the holder's replay | second game; anchoring pipeline | 5 | E4 (the chain of revisions; the pipeline) |
| N10 | F1, F2 | a custodian outage mid-season: F2, posture *reduced* then *draining*, and a dropped last entry shown against the holder's anchor; F1, with the binding option set and unset: unset, `harvest` applies with its log outcome undetermined; set, it is refused and nothing actuated | posture sensor; anchoring pipeline; register sensor; the option | 3, 8 | E4; the option's half waits on his ruling |
| N11 | F2 | T2's report case (`depletion` out of range) named by the designer's proposal; the adopted revision's entry names the case | second game | 4 | E3 (the report case); E4 (the revision's entry) |

**What every F unit waits on.** WP35's coverage gate and WP36-E1b's merge (the scope's Units), and neither runs a node on the harness while a WP35 C unit does. F1 waits for E2's couplings as well; the band coupling rests on them, while rung 0's declared band does not, so F1 may start N2 there. Where a row waits on another E unit, the F unit waits for it or names it as the reason a pick is not shown yet (G3).

## 6. Close calls, in one list

Each with its trade's margin at the base weights, and whether the pick rests on the ladder or the sweep. Under amendment 6 both options of each B2 trade and of T-3 sit at rung 0, so "the ladder" below reads as the stop rule: the lesser option meets the need only in part.

- **B2's N3**, rung 1 over rung 0 by 0.05; random weights give rung 0 65.9%. **The ladder**: rung 0 meets N3 only in part.
- **B2's N10**, rung 1 over rung 0 by 0.05, and the pick, rung 2, trails rung 1 (3.65 against 4.10); random weights put rung 2 first, 46.0%. **The ladder**: rung 1 rates 3 on fidelity, its mark of meeting in part.
- **A2's T-3**, R1 over R0 by 0.10; random weights give R0 45.3% after criterion 4 was equalised. **The ladder**: at R0 a dropped last entry does not show against a stale anchor.
- **B2's N2**, rung 1 over rung 0 by 0.15; random weights give rung 1 38.3%, rung 0 32.5%. **The ladder.**
- **B2's N5**, rung 1 by 0.20, and **N6**, rung 1 by 0.30; random weights favour rung 0 (59.1%; 49.4% against 44.8%). **The ladder**: rungs 0 and 1 differ only on fidelity and on what is built, so the sweep leans to rung 0 wherever build cost weighs more.
- **A2's T-1** (0.30) and **T-2** (0.80) are not close; their sweeps agree with the picks (76.4%; 96.1%).
- **T2's G-1 (0.10) and G-2 (0.05)** are T2's close calls, recorded on its page.

## 7. For the PM

- **C-B5.18's first sentence.** B2's text sat against the clause's opening, "Logging is the last step on every path of every operation", and left the early entry unsaid; section 4.1's corrected text answers both, and the PM corrects `b-trade.md` to match.
- **N4 on the ladder.** On amendment 5 alone, T2's escalation channel's actuator adapter would read as a rung-1 component in an existing hookup; under amendment 6 it is the custodian's hookup under C-B1, with its guide, so N4 sits at rung 0.
- **The latch fact is not the register's `regime` kind.** N2's latch is a fact the agent writes by a declared move; N5's `regime` is an observed kind from the register sensor.
- **One sensor or two.** The posture sensor (A2) and the register sensor (B2) may be one component with one `regime` kind in F1 and F2, so the guide teaches one pattern. No total changes either way.
- **The drain and recovery.** Section 2's conflict between a drain guard and N3's recovery moves is worth one F variant, within N8's or N10's scenario, not a unit.
