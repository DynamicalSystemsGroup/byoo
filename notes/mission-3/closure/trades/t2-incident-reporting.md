# T2: reporting what goes wrong in play, and taking it to who can act

WP36's trade page for the gap the chief engineer named first from the VSM review (unit T2; `work-packages/WP36-scope-of-work.md`, D-4, G4, R-6; `work-packages/MISSION-3-decisions.md`, Fri 01 Jan 2027, 08:49; `work-packages/WP36-decisions.md`, 08:49). It is traded under the standing rule (`MISSION-3-decisions.md`, Fri 01 Jan 2027, 02:22 (1)), and narrowed by the ACE's call of 08:56 (`WP36-decisions.md`): the prior art and the whole stage map stay, and only detect, report, and triage and escalate are traded and picked. Respond, recover and learn are mapped and marked for WP37, the response-path sprint. Written on Fri 01 Jan 2027 from 08:55 (`TZ=America/New_York date`). The review (`notes/consultations/vsm-byoo-substrate.md`) is read as a source of gaps, chiefly G2 (no algedonic channel) and G7 (no channel for participants' judgement), and not as a list of features. No contract, `spec/`, `tests/` or glossary file is edited (R-7). The unit's trace is `work-packages/WP36-T2-trace.md`.

*Incident* is not a glossary word, so this page does not use it for byoo's own things. It says **what is reported** for a disturbance, a hazard or play outside the envelope that someone, or the game, brings to notice, and uses detect, report, triage, escalate, respond, recover and learn as everyday verbs. Section 6 proposes *incident* as text for his ruling.

## 1. Prior art, read and not adopted wholesale

Public sources only. Each row says what the practice does at each stage and what bears on byoo.

| Source | Detect and report | Triage, escalate, respond | Recover and learn | What bears on byoo |
|---|---|---|---|---|
| **NIST SP 800-61.** Rev. 2 (2012, [csrc.nist.gov/pubs/sp/800/61/r2/final](https://csrc.nist.gov/pubs/sp/800/61/r2/final)) lays out four phases: preparation; detection and analysis; containment, eradication and recovery; post-incident activity. Rev. 3 (April 2025, [csrc.nist.gov/pubs/sp/800/61/r3/final](https://csrc.nist.gov/pubs/sp/800/61/r3/final)) supersedes it and places the same work under the CSF 2.0 functions | Detection from monitoring and from people's reports, then analysis to confirm and to judge severity | Containment first, then removal of the fault and a return to service | Lessons learned feed back into preparation | The phases are the brief's stages almost one for one. Rev. 3's move, from a separate lifecycle to response running through ordinary risk work, matches a game where reporting uses the same machinery as play |
| **SRE incident command.** Google's *Site Reliability Engineering* (O'Reilly, 2016), ch. 14, [sre.google/sre-book/managing-incidents](https://sre.google/sre-book/managing-incidents/), and ch. 15 on blameless postmortems, [sre.google/sre-book/postmortem-culture](https://sre.google/sre-book/postmortem-culture/). Adapted from FEMA's Incident Command System | Declare early: when a second team is needed, when users see it, or when an hour of analysis has not solved it | Named roles (command, operations, communication, planning); only operations changes the running service; a live document holds the state; command is handed over explicitly | A blameless postmortem, kept for later analysis | Roles and stages, not new machinery: byoo's roles and a case moving through stages can carry them. Communication is its own role, reaching people outside the response |
| **ITIL 4** incident management and problem management practice guides (AXELOS, 2020; [axelos.com, ITIL 4 Practitioner: Incident Management](https://axelos.com/certifications/itil-service-management/itil-practices-manager/itil-4-specialist-monitor-support-and-fulfil/itil-4-practitioner-incident-management)) | Incidents logged and categorised against what normal service is agreed to be | Incident management restores normal service as fast as it can, with a workaround where needed; escalation by severity | Problem management looks behind repeated incidents for the underlying fault, and records known errors | Two loops at two speeds: restore now (play's recovery), and fix what lies behind (revision). Normal service is defined by agreed levels, as byoo's envelope is by acceptable ranges |
| **Voluntary reporting in aviation and clinical practice.** NASA's ASRS, [asrs.arc.nasa.gov/overview/immunity.html](https://asrs.arc.nasa.gov/overview/immunity.html), with the FAA's limited immunity (AC 00-46F). AHRQ PSNet, *Reporting patient safety events*, [psnet.ahrq.gov/primer/reporting-patient-safety-events](https://psnet.ahrq.gov/primer/reporting-patient-safety-events) | Anyone may report, confidentially, through a third party, without penalty for an honest report; reports are de-identified | Time-critical reports are passed on at once; the rest are aggregated | Findings are published back to the community; reports flag where deeper investigation is needed, and miss much of the harm | A report from a person who is not acting in the process is the point. Its source must be able to stay a label, not a person, and reports are evidence for learning, not verdicts |
| **Beer's algedonic channel.** *Brain of the Firm*, 2nd ed. (Wiley, 1981); in Project Cybersyn, as told by E. Medina, *Cybernetic Revolutionaries* (MIT Press, 2011) | A variable outside its limits raises an alert at the level that runs it | If it is not corrected within a set time, the alert climbs to the next level, bypassing the usual filters | The higher level may change the lower one's limits or resources | The two parts are limits and time. byoo has the limits (the envelope). What it lacks is persistence and an address: who hears of an exit that lasts |
| **Chains and oracle networks.** Cosmos SDK circuit breaker, [pkg.go.dev/cosmossdk.io/x/circuit](https://pkg.go.dev/cosmossdk.io/x/circuit); its upgrade module, which halts the chain at a height a governance proposal sets, [docs.cosmos.network/main/build/modules/upgrade](https://docs.cosmos.network/main/build/modules/upgrade); OpenZeppelin's `Pausable`, "a common emergency response mechanism", [docs.openzeppelin.com/contracts/5.x/api/utils](https://docs.openzeppelin.com/contracts/5.x/api/utils#Pausable); Chainlink's risk guidance for data feeds, [docs.chain.link/data-feeds/selecting-data-feeds](https://docs.chain.link/data-feeds/selecting-data-feeds) | Consumers watch for stale, missing or deviating values; monitors alert off chain | An authorised account trips a breaker on named message kinds, or pauses a contract; governance's authority by default | A reset by the same authority; a halt and a coordinated upgrade through a governance proposal; off-chain postmortems | The first response is a permission withdrawn under a declared authority, inside the rules, and the heavy step goes through governance. Detection and alerting sit outside the chain, reading what it emits |

**Across them.** Detection is partly automatic and partly people's reports. Triage is a role's judgement, and escalation carries it to someone named, outside the responders where need be. None of them puts the alerting inside the thing watched: it sits beside it, reading what it emits.

## 2. What byoo already affords, stage by stage

Cited by glossary entry (`docs/vocabulary/glossary.md`), clause (`notes/mission-2/architecture/contracts/`) and study (`notes/mission-3/design/README.md`).

| Stage | Today's affordances | Covers |
|---|---|---|
| **Detect** | *Envelope exit:* each metric is reported against its range (C-P3.3); the assessment's reply carries `within` (Q4's seam, test 2; S3), and a ledger rule may record each computation (C-B5.18, C-K5). *A reading or receipt that cannot be determined:* a guard's third value with its reason (C-P2.5, C-K2.3); a system of record that cannot be read gives cannot be determined, refusing under a MUST guard and warning under a SHOULD (C-B5.9); an actuation with no receipt has unknown status (glossary *actuation*; C-B5.14 to C-B5.16); an unreachable pipeline answers cannot be determined (C-B3.13). *Refusals:* typed, naming each failed check (C-B5.11, C-B5.20). *The custodian's logs:* one line per call with the result's kinds (C-B3.16; S11). *A disturbance from the world:* only as readings (glossary *disturbance*, *reading*) | **in part.** Each exit or fault is seen once, on a reply, an entry or a line. Nothing says when an exit has *lasted*: a series exists only where a ledger rule records it (Q4's seam, closing paragraph). Traded as G-1 |
| **Report** | *By the game:* emit only; replies, entries and lines leave write-only and reach no check or move (Q4's seam, tests 1 and 6). *By a player:* any write the rules declare, attributed in the ledger (C-B3.1), or a declared deviation with its rationale, always logged (C-P2.7, C-B5.13). *By a participant:* the bundle's provenance kind *reported* exists for a participant's report with evidence (C-B3.2; F-B34, F-I4), but no path in the five operations produces it: `spec/functional/base.py::entry` gives *observed* to every event that is not a deviation, an actuation or an assessment's actuation, unless its caller names another. A participant who is not a player has no door but a sensor (glossary *hookup*) | **in part.** A player can report, if the designer declares the action. The game's emit is addressed to no one (G2). A participant's report can arrive through a sensor, but is then filed as observed (G7). Traded as G-2 |
| **Triage and escalate** | *Triage inside the game:* roles decide who may act at which stage (C-P5, C-K1); a case moves through the stages the rules lay out (C-P2). *To governance:* the governance surface and revision under the rules of change (glossary), with no contract or `spec/` symbol (review, G1); CA/CP are the rig's and phase 5's template game's (design README, the Scope rows; mission R-19). *To the custodian:* the logs (C-B3.16) and the duty to replace a compromised hookup (glossary *hookup*). *To a principal:* the principal bounds and answers for its agent (glossary), with no channel. *Out of the game at all:* only through an actuator, for an admitted write, with a receipt (glossary *actuation*; C-B1) | **in part.** Triage is covered by roles and stages, if the designer lays them out. No step carries a report to governance, the custodian or a principal. Traded as G-3 |
| **Respond** | *Guidance:* a play for a situation addressed by role and stage, saying its course, how to judge it and when it has run its course, and where given whether it worked: yes, no or cannot be determined (C-P6.2 to C-P6.5). A play names no metric or condition (C-P6.8), and the base keeps no record of whether a play worked (C-P6.4). *Automatic:* a MUST guard on a condition over observed state, including a derived kind (C-K2.4), or a coupling that answers it (C-K7; S7), withdraws a permission while the condition holds, as a circuit breaker does; C-K4.8 allows no gate on an estimated metric. *A halt:* a granted action that moves a case to a stage that affords no harvest (the fishery's `close_season`) | **in part:** guidance and automatic withdrawal are covered; a response is not joined to what was reported, and whether one response worked is kept only if a player writes it. **Goes to WP37, the response-path sprint**; not traded here |
| **Recover** | The glossary's *recovery*, *guarantee* and *harm bound*: rules written so that play tends back into the envelope (C-P3.5, the four forms, and a potential, C-P3.8). Recovery is seen at later assessments | **covered** as a property of the rules; *how quickly* is read from the assessments the ledger records. **Goes to WP37, the response-path sprint**; not traded here |
| **Learn** | The ledger, attributed, with versions in force (C-B3.1 to C-B3.3; R-9); the logs for verification; *revision*, *adjudication* and *continuous analysis* (glossary), continuous analysis the rig's and adjudication whoever the rules of change name. No revision contract (review, G1) | **in part.** The evidence is in the ledger; the loop that changes the rules is the rig's and governance's, outside the base by design. **Goes to WP37, the response-path sprint**; not traded here |

## 3. The gaps traded here

- **G-1. An exit that lasts reaches no one (detect, escalate).** The game sees each envelope exit once and addresses it to nobody (Q4's seam; review G2). Beer's channel and the SRE rule to declare early both turn on *persistence*: an exit that lasts longer than a declared span.
- **G-2. A participant's report has no door and no label (report).** A report from a participant who is not playing can come in only through a sensor, and whatever comes in is filed as observed, though C-B3.2 keeps *reported* apart (review G7; F-B34).
- **G-3. No step takes a report to who can act (triage, escalate).** Triage can be laid out with roles and stages, but nothing carries a report on to governance, the custodian or a principal.

The response-side gap the map shows (a response not joined to its report) goes to WP37 with its stage.

## 4. The trades

**Criteria.** One set for the three gaps, since they are three stages of one path. The weights are this page's.

| Id | Criterion | Trace | Weight |
|---|---|---|---|
| 1 | Fidelity: what is reported reaches a role that can act on it, with its source and time, early enough to matter | glossary *recovery*, *guarantee*; mission R-8, R-19; F-B34, F-I4 | 0.30 |
| 2 | The seams hold: the read-only picture reaches no check or move, a play stays guidance, and the base keeps its five operations | Q4's seam; C-P6.7; C-B5.1; mission R-17 | 0.20 |
| 3 | Smallest machinery that works: build cost, and reuse of what is chosen | the ACE's call of 08:49; mission R-12, R-18; adopt over invent (31 Dec 2026, 19:33) | 0.20 |
| 4 | Evidence: the report and what follows are in the ledger, attributed, with versions, for validation, adjudication and revision | mission R-9; C-B3.1 to C-B3.3; glossary *ledger*, *adjudication* | 0.15 |
| 5 | No change to a contract's meaning or to the glossary | R-15; the glossary's ruling rule | 0.15 |

**Method** (`notes/mission-3/design/README.md`, How to read a study): single-weight sweeps in steps of 0.001, the other weights scaled in proportion, with exact crossings; 20,000 random weightings, `random.Random(4)`, one `expovariate(1.0)` per criterion, normalised; 20,000 cell shifts of -1, 0 or +1 at the base weights, clipped to 1 to 5; a tie shares its draw. The script ran in scratch and is not kept. These gaps are new, so there is no old table to keep.

### G-1: an exit that lasts

| Id | Option |
|---|---|
| A | **Existing affordances, with a note and an example.** A ledger rule records each assessment; the assessor's play says to report (G-2) when `within` reads false |
| B | **A, plus a persistence rule in the rig's continuous analysis.** Phase 5's template game counts an exit across the recorded assessments and alerts a recipient the rig names, once the exit has lasted a span the rig declares. The base is unchanged; R-19 already asks the rig to report play against the envelope continuously |
| C | **G2's declared event kind.** The metric vector declares a span; the base emits an event *envelope exit persisted* through the same write-only route, and the rig turns it into an alert |
| D | **An addressed channel from the base.** The base notifies a declared recipient (governance, the custodian or a principal) directly |

| Criterion | A | B | C | D |
|---|---|---|---|---|
| 1 | 3: each exit reaches the assessment's caller and the ledger; how long it lasts is left to a player's memory | 4: persistence counted and addressed, at the rig | 4: persistence marked by the base, still addressed to no one | 5: addressed and persistent |
| 2 | 5 | 5: the rig reads what is emitted, as Q4's seam says | 4: the same route, but the base keeps a count per metric across assessments | 1: the base reaches outside itself, a sixth operation or an actuation of its own |
| 3 | 5: nothing to build | 4: one rule in the template game, within R-19 | 3: a declaration field, held state and an event kind | 1: a new hookup from the base |
| 4 | 4: each assessment and the report in the ledger | 4: as A; the alert itself is the rig's | 5: the persisted exit is an entry | 3: the notice lives outside the ledger |
| 5 | 5 | 5 | 2: C-P3 and C-B3 gain clauses | 1: C-B5.1 and the glossary's *hookup* change |
| **Total** | **4.25** | **4.35** | **3.65** | **2.50** |

**Robustness.** B leads A by 0.10: a close call. Single-weight sweeps: criterion 1 below 0.222, A leads, and above 0.754, D leads; criterion 3 above 0.273, A leads; criterion 4 above 0.500, C leads; criteria 2 and 5 tie A with B only at 1.0. Random weights (20,000 draws, seed 4): A 48.3%, B 45.9%, C 5.4%, D 0.3%. Cell shifts: B 59.9%, A 34.9%, C 5.1%, D 0.0%. A and B share everything in the base and differ only in whether the template game counts persistence; C and D lose under every test, and random weights favour A.

### G-2: a participant's report

| Id | Option |
|---|---|
| A | **Existing affordances, with an example.** The participant plays, under whatever identity the game holds, which may be none (glossary *identity*), with a grant of a `report` action to a role or to every role (C-K1); the action starts a case for the report, naming the case it concerns |
| B | **A sensor over the participants' channel.** An adapter over an inbox or a chat channel delivers each report as a reading (value, source, procedure, time; C-B1.5), taken into a declared kind of fact. The source stays a label, so a report can stay confidential |
| C | **A, with the report filed as reported.** The action is declared as a report, and its entry is persisted with provenance *reported* and the evidence in its payload (C-B3.2, F-B34). B stays open to a game that needs a confidential door |
| D | **G7's assessment hookup kind.** A fourth kind of hookup beside sensor, actuator and oracle, carrying participants' judgement |

| Criterion | A | B | C | D |
|---|---|---|---|---|
| 1 | 3: reaches the game at once, but the reporter must play | 4: any participant, through a tool they already use, confidentially | 4: as A, and a reader can tell a report from an observation | 5: judgement carried as its own kind |
| 2 | 5 | 4: a judgement read as a fact of the world, held apart only by its label | 5 | 3: the glossary's three hookups become four |
| 3 | 5 | 4: an adapter per channel, as E3's hookups are built | 4: one mark on an action and one mapping in the entry | 2: a new contract and its checks |
| 4 | 3: attributed, but filed as observed | 3: filed as observed | 5: attributed and filed as reported, with its evidence | 4: its own entries, once specified |
| 5 | 5 | 5 | 2: C-B3.2 gains a rule and C-P2's action a report mark, against C-P4.4; F-B34's *reported* widens from an act to an act or a sighting | 1: a new contract and a glossary change |
| **Total** | **4.10** | **4.00** | **4.05** | **3.25** |

**Robustness.** A leads C by 0.05: a close call. Single-weight sweeps: criterion 1 above 0.333, C leads, and above 0.611, D leads; criterion 2 below 0.111, B leads; criterion 3 below 0.158, C leads; criterion 4 above 0.171, C leads; criterion 5 below 0.136, C leads. Random weights (20,000 draws, seed 4): A 49.4%, C 36.3%, B 12.6%, D 1.8%. Cell shifts: B 35.7%, C 33.0%, A 31.0%, D 0.3%. C is A with one increment, so the close call is only whether that increment is worth his ruling.

### G-3: taking a report to who can act

| Id | Option |
|---|---|
| A | **Existing affordances, with an example: triage as a stage.** The report's case starts at *raised*; a `triage` write, granted to a role (C-K1), records a severity as a fact of the case and moves it to *triaged* (C-P2). Escalation out of the game is left to G-1's rig alert |
| B | **A, plus escalation as an actuation.** An `escalate` write, granted to a role at *triaged*, actuates through a hookup to the recipient's own channel (governance's, the custodian's or a principal's): what was asked, for which move and player, and when, with a receipt (glossary *actuation*, *receipt*; C-B1). The recipients are the hookup's binding, the custodian's to provision |
| C | **An escalation table in the rules.** The rules declare, by severity, a recipient, and the base routes each report there |
| D | **An addressed channel from the base.** As G-1's D |

| Criterion | A | B | C | D |
|---|---|---|---|---|
| 1 | 3: judged by a named role at a named stage, but a player's report goes no further than the game | 5: judged, then carried to a named recipient, with a receipt | 5: carried by severity | 5 |
| 2 | 5 | 5: actuation is how the game already reaches the world; nothing read back reaches a check | 3: the base routes, which no clause gives it | 1: as G-1's D |
| 3 | 5 | 4: one actuator adapter per channel, as E3's hookups are built | 2: a declaration form, its checks and routing | 1 |
| 4 | 5: each step an entry in the case's chain (C-B3.8) | 5: the escalation an actuation with its receipt, in the same chain | 4: the routing lives in the base, outside the entries | 3 |
| 5 | 5 | 5 | 1: C-P2 and C-B5 gain a form | 1 |
| **Total** | **4.40** | **4.80** | **3.25** | **2.50** |

**Robustness.** B leads A by 0.40. Single-weight sweeps: criterion 1 below 0.125, A leads; criterion 3 above 0.429, A leads; criteria 2, 4 and 5 tie A with B only at 1.0. Random weights (20,000 draws, seed 4): B 67.2%, A 32.8%. Cell shifts: B 81.3%, A 18.7%.

## 5. The picks

- **G-1: B.** A now, and a persistence rule in phase 5's template game: the rig counts an exit across the recorded assessments and alerts its named recipient once the exit lasts its declared span. The base keeps its emit-only seam. Beer's channel is met beside the game, as every practice in section 1 places its alerting. A is the closure's to show either way, so the close call decides only whether the template game carries the rule, and R-19 already asks it to report against the envelope.
- **G-2: A, a close call.** A declared `report` action, granted to a role or to every role, that starts a case. C's increment, the entry filed as reported, is a change of C-B3.2's meaning and a mark on C-P2's action declaration, both his (R-15), so it goes to him as section 6 item 2. B, a sensor over a channel, stays available to a game that needs confidential reports, as ASRS does, and needs nothing new.
- **G-3: B.** Triage as a stage granted to a role, and escalation as an actuation to the recipient's own channel, with a receipt.

Together: a report is a move that starts a case, filed as reported if he rules item 2 in; a role triages it, and a role escalates it by actuation; the rig watches for an exit that lasts. Nothing in the base changes unless he rules item 2 in, and every step is in the ledger.

**Past trades touched** (02:22 (2)). Q4's seam (test 1) stands: G-1's pick keeps the emit-only picture, and the evidence supports it rather than reopening it. S9 (`actuator`) and S6 (`playbooks`) stand: G-3 uses the write and its receipt as they are, and G-1's note uses a play as it is. No cell of a past table is rescored.

## 6. Proposed text, for his review (R-15); not adopted

1. **The glossary, a new entry in section 7, for his ruling.** "**incident** | something that goes wrong | A disturbance, a hazard, or play outside the envelope, once someone, or the game, brings it to notice. It is reported, triaged and escalated through the game's own machinery, and the ledger keeps each step; watching for an exit that lasts is continuous analysis, the rig's | narrower". If he declines the word, this page's phrase *what is reported* stands in.
2. **C-B3.2's meaning, widened, and C-P2's report mark, for his review.** C-P2's action declaration gains a mark, *report*, that names the entry's provenance, which C-P4.4 and C-K6 now hold as the base's. C-B3.2 gains, after the invariant: "An entry is *reported* when the action that raised it is declared a report, a participant's account of an act in the world or of what they saw there, with its evidence in the payload; every other event keeps the provenance it has today." It widens F-B34's "reported doing" to include a sighting, which is why it is his. Test form, added: "**A declared report action is admitted: its entry reads reported; the same write undeclared reads observed.**"
3. **For phase 5's template game (R-19), not a contract.** The continuous analysis declares, per metric, a span and a recipient, and alerts once an exit has lasted the span, reading only the recorded assessments.

## 7. For an E unit: reporting, triage and escalation shown in the extended fishery

No new contract; the *reported* line needs his ruling on section 6 item 2. The item goes to **E3**, since escalation is an actuation through a hookup on an emulated platform. The chain link (C-B3.8), the provenance and the reader over recorded assessments rest on E4's ledger through the node: those assertions wait for E4, and the rest stand. The report's entry reads observed until he rules on item 2; after that, reported is named by the closure's caller of `spec/`'s `entry`, with no edit to `spec/` or WP33's harness. What is done after escalation is WP37's.

**Item for E3's brief, worded for the PM.** "*Reporting, triage and escalation (T2, `closure/trades/t2-incident-reporting.md`).* Extend E1a's declaration with a case for a report: a `report` action that starts it at *raised*, naming the fishery case it concerns, granted to every role; a `triage` write granted to the warden that records a severity and moves it to *triaged*; an `escalate` write granted to the warden at *triaged* that actuates through an emulated channel hookup to a recipient the binding names. A named test through the node plays: an assessment with `depletion` outside its range; the assessor's `report`; the warden's `triage`; the warden's `escalate`, with its receipt settling the move. It asserts each result, the report case's entries linking in one chain (C-B3.8), the actuation carrying its move, player, request and time, the report's entry read as observed, and as *reported* once he rules section 6 item 2 in, and a test-side reader that counts consecutive exits from the recorded assessments (a stand-in for phase 5's continuous analysis, G-1's B)."

**Closure row, for the PM to add at the merge.**

| Part | Contract | Provisional component | Trade or reason | Status now | Test, or the unit that will show it |
|---|---|---|---|---|---|
| Reporting, triage and escalation (T2) | C-P2, C-P5, C-K1, C-B1, C-B3.2, C-B3.8 | A report case in the extended fishery: its stages and grants; escalation by actuation through an emulated channel; a test-side reader for an exit that lasts | `closure/trades/t2-incident-reporting.md` (G-1 B, G-2 A, G-3 B); respond, recover and learn to WP37 | missing; at the close stand-in in three parts, the provenance *reported* if he rules it in (section 6 item 2), the persistence rule (phase 5's template game, R-19) and the platform behind the channel (default 3), with byoo's side working | E3 |

Clauses read, not edited: C-P2.5, C-P2.7, C-P3.3, C-P3.5, C-P3.8, C-P5, C-P6.1 to C-P6.8, C-K1, C-K2.3, C-K2.4, C-K4.8, C-K5, C-K7, C-B1.5, C-B3.1 to C-B3.3, C-B3.8, C-B3.13, C-B3.16, C-B5.1, C-B5.9, C-B5.11, C-B5.13 to C-B5.16, C-B5.18, C-B5.20.
