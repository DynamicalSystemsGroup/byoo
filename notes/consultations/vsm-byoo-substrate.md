# VSM review of an organisation run on byoo (outside consultant, non-binding)

*Record note. Commissioned by the ACE at the chief engineer's request (`work-packages/MISSION-3-decisions.md`, the row of Fri 01 Jan 2027, 08:32). This is read-only advice from an outside consultant using the Viable System Model (Beer). Nothing in it is adopted unless the chief engineer decides it. Paths are relative to the repository root. I read the glossary, `MISSION-3.md`, the design record's index, the whole-design packet, the closure table, the sequencing design and the contracts' interface sections. I did not read every clause, and I did not run any code. "Absent" means I found no clause, slot, spec symbol or example, and I say in each case what would show me wrong.*

## 1. Summary verdict

**An organisation run on byoo, as designed, is not yet viable in Beer's sense. It is a strong substrate for the operational half of a viable system (S1, S2 and a thin S3), and it says little about the adaptive half.**

**Strongest:**
- **S1 autonomy.** A player's choice stays the player's: a policy belongs to the player, and a playbook is guidance, not input to any check (`docs/vocabulary/glossary.md` *policy*, *playbook*; C-P6.7). The players are also agents and people alike.
- **S2.** Coordination is explicit, with the ordering engine (C-P4.7 to C-P4.13, `notes/mission-3/design/sequencing.md`), spent move identities and conditional writes with tokens (C-B1.1 to C-B1.3). The optional potential gives a formal anti-oscillation argument, which Beer's S2 usually lacks (C-P3.8, `notes/mission-3/design/potentials-check.md`).
- **Evidence.** The hash-chained ledger (C-B3.8) is better than most organisations have.
- **Reading versus receipt.** A receipt says what the actuator did, and only a later reading says what changed (glossary *receipt*, *actuation*). That is a sound audit instinct.
- **Ashby's limits.** The glossary's *envelope* (every metric within its acceptable range) is Ashby's essential variables held within limits.

**Missing:**
- **The loop that acts on a limit breach.** byoo has the limits and the detection (`within` on a reply) but nothing that acts when a limit is breached and stays breached. That is Ashby's step mechanism, Beer's 3-4 homeostat and his algedonic channel. Revision, the rules of change and the adoption of a new game version are described in the glossary, but no contract or `spec/` symbol exists for them.
- **Recursion.** Nothing lets a set of games be governed as one system. A nested procedure is explicitly "two games" (C-P2.2).
- **S3\* independence.** Audit is done by the machinery that is audited, and the custodian holds the logs, the hookups and the deployment.

Much of this is deliberate scoping. CI/CD and CA/CP are "phase 5's template game" (`notes/mission-3/design/README.md`, the Scope table), and the base only provides a seam. So the fair verdict is that **byoo is viability-ready at the operational level and viability-silent at the adaptive level.** Whether that silence is a choice or a hole is the chief engineer's call (section 6).

**Evidence grade.** Of the closure's 39 rows, 2 are working, 10 working in part and 25 missing (`notes/mission-3/closure/README.md`). Roles, metrics, ledger, playbooks, couplings and the adapter are not yet run through the engine. My mapping is of the design (contracts and `spec/`), not of a running organisation.

## 2. The mapping

Three recursion levels are used: the set of games at a fieldsite (the system in focus), one game, and one level down, a player that is an agent or a person with an assistant. The player is itself an S1 unit that should be viable, and the glossary gives it a principal, which is the natural S5 at that level.

### Level A: the organisation as a set of games on one fieldsite

| VSM part | byoo affordance | Evidence |
|---|---|---|
| S1 | Each game, as a unit of primary activity laid over a work unit of the fieldsite. | Glossary, "What byoo does"; `MISSION-3.md`, Intent |
| S2 (between games) | Absent as a designed channel. The only incidental cross-game damper is the conditional write: a game holding a stale token is refused and never overwrites another's change. | C-B1.1 to C-B1.3; no clause joins games |
| S3 | Partial. The custodian's common facilities (image per game, one process per deployment, shared hookups). No resource bargain across games. | C-B5.23; glossary *custodian*, *facilities* |
| S3\* | Absent across games. Per-game logs and ledgers only. | C-B3; glossary *logs* |
| S4 | A role, not a mechanism: the game designer "reads the ledger and logs and proposes changes". CA/CP is out of the base. | Glossary *game designer*, *continuous analysis*; design README, Scope table |
| S5 | Governance, a role with a defined *surface* and no defined process ("byoo does not say who that is or how they decide"). | Glossary *governance*, *governance surface* |
| 3-4 homeostat | Absent. | No clause |
| Algedonic | Absent. | See section 3 |
| Environment | The world at the fieldsite, its stakeholders and the external parties whose acceptance is external legitimacy. | Glossary *world*, *stakeholder*, *legitimacy* |

### Level B: one game

| VSM part | byoo affordance | Evidence |
|---|---|---|
| S1 | Players making moves (writes, executes, reads). Operations proper are the actuations into the world via actuators. | Glossary *player*, *move*, *actuation*; C-B1 |
| S2 | The rules: stages, admissibility, mutual exclusion; the sequencing engine; identity spent per move; per-actor order; optionally a potential under which each player improving its own standing improves the whole. | C-P2; C-P4.10 to C-P4.12; C-B5.26 to C-B5.37; C-P3.8 |
| S3 | Thin and static. Roles and grants (C-P5, C-K1); metrics with acceptable ranges (C-P3.3); improvement rules per action (C-K4). The only dynamic S3 is an optional coupling, "a permission that holds only while a metric is in its acceptable range" (C-K7). No in-game S3 agent exists. | Glossary *coupling*; `notes/mission-2/architecture/contracts/couplings.md` |
| S3\* | Partial. The ledger with its chain and check (`intact`, `check_chain`); the custodian's logs and verification; the receipt/reading distinction; readings held apart by sensor (P-4). Nobody is named to run an audit. | C-B3.8; `spec/functional/base.py::intact`; `notes/mission-3/research/mitigations/readings.md` |
| S4 | A forecast only where a guard asks (C-P1.11); oracles (a solver or an AI model behind a question and an answer); sensors. No outward-and-forward function for the game itself. | Glossary *world model*, *oracle* |
| S5 | Governance through the surface: goals, metrics and ranges, rules and rules of change, roles, resources. | Glossary *governance surface* |
| 3-4 homeostat | Absent (section 5, G1). | |
| Algedonic | Absent. The envelope flag and the ledger leave the game write-only. | `notes/mission-3/design/README.md`, "Q4's seam", tests 1 and 2 |
| Environment | Fieldsite as seen through sensors (`observability`); actuators (`controllability`); disturbances. | Glossary section 4 and section 7 |

### Level C: one player that is an agent (or a person with an assistant)

| VSM part | byoo affordance | Evidence |
|---|---|---|
| S1 | The moves the player takes in a turn. | Glossary *turn*, *move* |
| S2 | The listing (what it may do now and why), typed results, refusals that name the failed check. | C-B5.1 to C-B5.5; glossary *listing*, *result* |
| S3 | The player's policy and the playbook's guidance. | Glossary *policy*, *playbook*; C-P6 |
| S3\* | The game's record of the player's moves, held by others. | Ledger, with actor and roles |
| S4 | An assistant or an oracle the player consults. | Glossary *assistant*, *oracle* |
| S5 | The principal, who "bounds what it may do and answers for what it does". This is the best-fitting S5 in byoo, and the one with a clear definition. | Glossary *principal* |
| Algedonic | Absent. An agent that is stuck or at risk has no declared way to signal its principal. | No clause |

## 3. Variety and channels

**Amplified and attenuated.**
- **Environment to game (heavily attenuated, by design).** The world model is "local, simplified", the game sees only the kinds of fact it declares, and each reading carries a value, source, procedure and time (glossary *world model*, *reading*; C-B1.5). This is proper attenuation, and the glossary admits it ("a game respects the limits of this representation").
- **Game to environment (amplified only within the afforded set).** Actuation goes out through named actuators, scoped to what they are provisioned to do, and returns a receipt.
- **Player to game (attenuated by the listing).** Players' variety is cut to what the roles and the stage afford, and playbooks add guidance without restricting (C-P6.7). This is a good S1 to S2/S3 attenuator.
- **Game to governance (attenuated very hard).** A vector of non-negative numbers with ranges (C-P3.3, and H4 in `notes/mission-3/design/whole-design-review.md`), flags and versions. The ledger keeps the full record and allows drill-down, which gives some restoration of variety on demand.
- **Governance to game (amplified only by revision).** Parameters on the surface change through a new game version, slowly. Nothing in the base carries this.

**Channels and transducers.**

| Channel | Exists? | Transducer |
|---|---|---|
| Sensor, world to game | Yes (C-B1) | The sensor's reading form (F3, F4 in the design README) |
| Actuator, game to world | Yes | The receipt; a later reading confirms (C-B1.15) |
| Oracle, question and answer | Yes (C-B2) | Declared schema or data dictionary |
| Player to game, and back | Yes | MCP and command-line adapters over five operations (C-B5.1) |
| Game to governance | Only as emit: the reply's metrics, the ledger's entries, the call's line to a sink. Read-only and reaching no check (Q4's seam) | The `Assessment` (`spec/functional/base.py`) for the metrics; no transducer addresses a recipient |
| Governance to game | **Missing in the base**: no revision or adoption contract | None |
| Participants to governance or to the game | **Missing**: participants experience outcomes, and "substantive legitimacy is argued" (glossary *outcome*, *legitimacy*), but no channel carries their judgement | None. Assessment "pulls outcomes back into the game" only through readings |
| Game to game | **Missing** as a designed channel | None |
| Audit probe, S3\* | **Missing** as a declared independent channel | None |

The one relevant clause on the emit side is a design decision, not an oversight: the common operating picture is "one read-only, continuous picture that reaches no check or move". That keeps CA/CP from being gamed through the game's own checks. The cost is that the same property makes an algedonic signal impossible by construction.

## 4. Recursion

**Evidence for.** The five operations are uniform at any scale (C-B5.1). *Game* is defined for any "world model and rules" at any fieldsite, and hookups are abstract ("systems of record", a game "reaches outside itself" through sensor, actuator or oracle). Nothing I found forbids one game's adapter from being another game's sensor or actuator. A player may be an agent with a principal, and the agent's own loop is a small viable unit. Two deployments run "side by side" is a stated success criterion (`MISSION-3.md`, What success looks like).

**Evidence against.**
- **One world model per game.** C-P1.1 allows one. C-P2.2 refuses a lifecycle inside a step: "a nested procedure is two games", joined by an observed-state guard (the test form in `notes/mission-2/architecture/contracts/parts.md`; `notes/mission-2/architecture/blocks-and-metrics.md` is cited as the trade study).
- **No glossary term or contract for a set of games.** A set has no envelope, no shared metric, no set-level version, no shared surface. Coupling in the glossary links slots within a game (K-S4 says a coupling belongs to its game).
- **No statement that a game may be another's hookup.** The uniform interface makes it plausible, but no contract, example or test tries it, and C-B1's tokens and C-B2's oracle are written for external systems of record.
- **Governance has no form at a level above the game.** The crosswalk says byoo has a single Ostrom level (`docs/vocabulary/crosswalk/crosswalk.md`, *rules of change*).

**Reading.** byoo has the same structure at each level for S1, S2 and the operations interface, and it has no structure for S3 to S5 above or between games. To be clear, I found no text stating that a set of games can be governed as one. This reading would be shown wrong by a contract, example or test in which one game serves as another's hookup, or in which a set has its own declared surface.

**Where the frames meet.** Ostrom's operational choice is S1/S2, collective choice is S3 to S5's revision, and constitutional choice is beyond S5. byoo supplies the first fully and the second only in name. The control-theoretic frame (players as fast inner loops, governance as a slower outer loop) is Beer's time-scale split. Ashby's ultrastable system is the closest match to what byoo lacks: the fast loop plus a slow loop that changes the fast loop's parameters when essential variables leave their limits. byoo has the limits (the envelope) and the fast loop, but the step mechanism is absent.

## 5. Fitness findings

### Structural

**G1. The adaptation loop (S4, revision, and the 3-4 homeostat) has no affordance in the base.**
- **Evidence.** The glossary defines *revision*, *rules of change* ("part of the rules" and naming who adjudicates), *governance surface* and *adjudication*. In the contracts and `spec/` I found no form for a rules-of-change declaration, no operation that proposes or adopts a revision, and no trigger from an envelope exit. The only mention of rules of change in the design record beyond the glossary is `notes/mission-3/design/sequencing.md` line 134: a declaration changes only with a new game version, and the base adds no change at run time. `spec/` has no proposal or adoption symbol. `notes/mission-3/design/README.md` sends CI/CD and CA/CP to "phase 5's template game".
- **Could be shown wrong by** a contract clause, spec symbol or test that carries a revision or a rules-of-change declaration.
- **Why it matters.** A game can leave its envelope and nothing in the base asks anyone to change it. The game is then a stable controller with no adaptive layer.
- **Recommendation and cost.** Either (a) state plainly in the glossary and README that the adaptive loop is a rig or template-game matter, with the seam it needs named (cheap; no contract changes its meaning); or (b) model revision as a game whose world model is another game's declaration, with actuation into the custodian's deployment. That is recursion used well and it makes G3 cheaper to close. Its cost is a new contract and a glossary ruling (his, R-15), and it touches no existing contract's meaning, though it touches C-P1.6's "version in force".

**G2. No algedonic channel, and the emit seam forbids one by construction.**
- **Evidence.** "One read-only, continuous picture that reaches no check or move" (Q4's seam, test 1 in `notes/mission-3/design/README.md`). A metric outside its range is a flag on a reply and an entry in the ledger (test 2). No clause addresses a recipient, sets a persistence threshold, or bypasses the reporting path. The glossary's *hazard*, *disturbance* and *recovery* have no matching event.
- **Could be shown wrong by** a clause that names a recipient or threshold for an envelope exit.
- **Recommendation and cost.** A declared event kind for "envelope exit persisted for a declared span", emitted through the same write-only route, with the rig's CA/CP turning it into an alert (low cost; a new event kind, no existing contract's meaning changes). The harder question, whether a participant may raise such a signal, is question 3 below.

**G3. No affordance for governing a set of games as one system.**
- **Evidence.** Section 4. No set-level envelope, version, surface, shared metric, or cross-game S2.
- **Could be shown wrong by** a test or example with one game as another's hookup, or a declared set.
- **Why it matters.** A real organisation is many games. If each game is sovereign and nothing couples their envelopes, the organisation has as many S5s as games and no viability at the level of the whole (Beer's recursion theorem).
- **Recommendation and cost.** Option (i): say in the glossary that a game may be another game's fieldsite or hookup, and add one example (a tender game whose award actuates a dock-gate game). This is cheap and touches no contract's meaning if the five operations suffice. Option (ii): a declared "set" with a surface and a version, which is a new contract and touches C-P1.6 and the glossary (his).

### Significant

**G4. S3\* is not independent of what it audits.**
- **Evidence.** The ledger is written by the base, whose correctness is in question. The custodian holds the logs, the hookups, the deployment and the optional anchor (C-B3.8 and C-B3.9; H1 in `notes/mission-3/design/whole-design-review.md`, "an anchor stays optional"). The chain check exists (`spec/functional/base.py::intact`), yet no clause names who runs it or when. The Merkle tree, signed head and trusted time are PC3, named but not built (closure table, "The evidence-grade profile").
- **Could be shown wrong by** a clause that requires the anchor or the check to be held or run by a party other than the custodian.
- **Recommendation and cost.** Name the holder of the anchor and the checker as a role distinct from the custodian for a full game, as a default in the rig (medium cost: H1 and PC3, and the ruling on H1 is his).
- **Credit due.** Readings held apart by sensor (P-4) and the receipt-versus-reading rule are sound sporadic-audit instincts.

**G5. S3 is static and its one dynamic mechanism is unexercised.**
- **Evidence.** Roles and grants are declared once. The coupling slot is "optional" and empty in every example (`notes/mission-3/examples/README.md`, Diversity table: none fills couplings). In the closure, C-K7 and S7 read "missing". The resource bargain (goals, resources) sits on the governance surface with no contract.
- **Could be shown wrong by** an example or test where a permission turns on a metric.
- **Recommendation and cost.** One example game that fills couplings (`notes/mission-3/closure/README.md` has it as E2; low cost, within scope).

**G6. The S2 claim by potential is only partly expressible and not yet verified.**
- **Evidence.** `notes/mission-3/design/potentials-check.md`: rule (ii), the strict decrease with a coefficient, is not expressible, and a move under two potentials at once is not expressible as two rules. The test file has 14 xfailed (strict) (PC2 in the packet).
- **Could be shown wrong by** the two strict expected failures turning into passes.
- **Recommendation and cost.** PC2 as planned. Until then, the convergence argument should not be quoted as a guarantee.

**G7. No channel for participants' judgement.**
- **Evidence.** *Outcome*, *legitimacy* and *adjudication* all rest on participants' judgement, which "stays open to adjudication", and no operation, event kind or hookup carries it back to the game or to governance.
- **Could be shown wrong by** a declared path for a participant's assessment.
- **Recommendation and cost.** An assessment hookup kind or a declared event from participants (medium; a new contract, his).

### Minor

**G8.** Whether a given fieldsite needs which profile is not guided: the game profile lets a game be *permissionless*, *unquantified* and *memoryless*, and those three together leave no S3, no envelope and no S3\*. That is legitimate for a bare game, but a one-paragraph note saying which profile a viable organisation's core games need would help (nil cost; no contract).

**G9.** The refusal at entry takes no index and links into a chain that the block replay does not rebuild (L-6, H8; now recorded by WP35-C7c). That is a blind spot for S3\* until E4 passes.

**G10.** Reading a case or a rig's state needs no role check (C-B5.5). Any identified actor can see the rig's working state, which suits a common operating picture but is worth a line in the roles guidance.

## 6. Questions for the chief engineer

1. **Is the adaptive loop (revision, rules of change, the reaction to an envelope exit) part of what byoo provides, or the rig's and the template game's?** (a) The rig's and the template game's: say so in the glossary and README and name the seam. (b) The base's: a declared rules-of-change form and a trigger from the envelope. (c) Model revision as a game over another game's declaration, using recursion.
2. **Should one game be able to serve as another's hookup or fieldsite, and a set of games carry a surface of its own?** (a) No: each game is sovereign and the organisation's coherence is the users' business. (b) Yes, with no new contract: add an example and a glossary sentence. (c) Yes, with a declared set.
3. **Should a game's envelope exit be able to reach governance (or participants) as something addressed and persistent?** (a) Keep emit only, read-only, as the seam says. (b) Add a declared, persistent envelope-exit event that a rig's CA/CP turns into an alert. (c) Add a channel a participant can use directly.
4. **Should the audit of a full game be independent of its custodian?** (a) No; the custodian keeps the chain and the anchor, as today. (b) Yes for an evidence-grade profile (PC3, H1 (b)). (c) Yes for every game with a ledger.
5. **Is a viable organisation a design target of byoo, or a property left to those who use it?** (a) A target, so the gaps above are gaps. (b) A property of use; byoo claims only viable parts (S1, S2, a thin S3) and the glossary says so.
