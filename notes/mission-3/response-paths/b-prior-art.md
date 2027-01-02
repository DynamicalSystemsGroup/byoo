# Path B's prior art: bringing play back within its envelope by the game's own rules

WP37's deliverable D-1 for path B (`work-packages/WP37-scope-of-work.md`, G2, R-3; unit B1, `work-packages/briefs/wp37-b1-brief.txt`, with the ACE's amendments 1, of 09:02, and 2). Written on Fri 01 Jan 2027 from 09:04 (`TZ=America/New_York date`). The unit's trace is `work-packages/WP37-B1-trace.md`.

**Path B** is the set of paths by which play returns within its envelope through the game's own rules, with no act on the game from outside it (that is path A, `a-prior-art.md`). The scope names five candidates: couplings (a permission that holds only while a metric is in range, C-K7); the potential rules; a stage for recovery; plays for an addressable situation, with a role that runs them; degraded modes. This page reads each source on R-3's list that bears on them, says what byoo could take and what it leaves, and maps each to the part that already exists, by clause. Section 3 lists the sources' best practice at three levels, for the synthesis's coverage table (amendment 2), and section 4 the candidate alternatives for B2, grouped as amendment 1 asks. It weighs nothing and picks nothing: that is B2's work.

Public sources only. Prior art's names (runtime assurance, circuit breaker, supervisor, mode, sanction) are used only as its names. *Degraded mode* is the scope's phrase and not a glossary word; a byoo word for it, if a pick needs one, is proposed in D-3 (the scope's default 6). No contract, glossary or design file is changed (R-7).

## 1. What byoo already has for path B

Read before the sources, so that each mapping below can cite it. Clauses are those of `notes/mission-2/architecture/contracts/`.

| Part | What it does for path B | Clause |
|---|---|---|
| A MUST guard on a named condition | Refuses a move while the condition is unmet, and admits it again once the condition holds. Admissibility reads the prior state, the move's parameters and the posterior state, never who is moving | C-P2.5, C-P2.6 |
| A gate over observed state | A MUST guard over a derived kind, including an acceptable-range gate; it names no metric or estimate | C-K2.4; C-K4.8 (no gate on an estimated metric; its setting is his at M5, open point 9) |
| A coupling | An oracle in the slot that answers a guard's condition over named facts: true, false or cannot be determined, or a typed failure; an unknown fact never counts as false | C-K7.1 to C-K7.5 |
| The improvement rules | Elementwise, directional, inform only, or the fourth form (the weighted change at most minus a coefficient times a scale), over one or more potentials | C-P3.5, C-P3.8 |
| Stages and grants | Stages may be re-entered; a stage limits what may be written and which actions are afforded; a grant may name a stage, so permission reads the case's stage, but never the state of play | C-P2.1, C-K1.4, C-K2, C-P5.4 |
| A declared deviation | Allowed only at a declared place, to a granted role, with a rationale, and always logged | C-P2.7, C-K1.6 |
| A handler | A binding may name a part that receives a guard that cannot be determined, and may refuse, warn or hold the move for a person; it never lets a MUST be passed | C-B5.24 |
| A play | Guidance for a situation addressed by role and stage: a course of action, how to judge it, when it has run its course, and whether it worked. It names no condition and enforces nothing | C-P6.2 to C-P6.8 |
| What the ledger and assessment show | Each metric is reported against its acceptable range; the ledger records moves and, where a rule says so, each assessment | C-P3.3, C-B5.18 |

Two facts shape everything below. **The rules only refuse.** A guard, a coupling and an improvement rule each withdraw moves; none makes one. Only a player moves (glossary *move*), so a stage changes only when a granted player takes an action whose declared transition changes it (the fishery's `close_season`, `notes/mission-3/closure/fishery/declaration.py`), and nothing changes a case between calls: the base acts only through its five operations, each a call (LB13, `adapter.md`), and time reaches a game only as a reading's time or the world model's forecast (`notes/mission-3/design/sequencing.md`, section 8). **Permission does not read the state of play** (C-P5.4), and admissibility does not read who is moving (C-P2.6). A response keyed to the state of play goes through admissibility; one keyed to a player goes through roles.

The extended fishery already uses the guard and improvement-rule rows, and has no coupling yet (WP36-E2's): `harvest` has MUST guards `under_quota` (over the posterior) and `stock_sighted`, the directional `stock_guard`, and `restock` carries the fourth-form `recovery` rule.

## 2. The sources

### 2.1 Runtime assurance and the Simplex architecture

**What it does.** Simplex pairs a complex, high-performing controller, which may be unverified, with a simple safety controller that is verified, and a decision module that hands over to the safety controller when the state nears the edge of a region from which it is known to recover; the complex part can then be restarted or replaced while running (L. Sha, "Using simplicity to control complexity", *IEEE Software* 18(4):20-28, 2001, doi:10.1109/MS.2001.936213; D. Seto, B. Krogh, L. Sha and A. Chutinan, "The Simplex architecture for safe online control system upgrades", *Proc. American Control Conference*, 1998). ASTM F3269 makes the same pattern a standard practice for aircraft: an input manager, one or more safety monitors that check behaviour against declared limits, a run-time assurance switch, and recovery functions that take over to keep the aircraft safe ([store.astm.org/f3269-21.html](https://store.astm.org/f3269-21.html); the 2017 edition, [store.astm.org/f3269-17.html](https://store.astm.org/f3269-17.html); NASA's extension to a network of monitors, [ntrs.nasa.gov/citations/20200001756](https://ntrs.nasa.gov/citations/20200001756)). The 2021 revision's rationale is in P. Nagarajan, S. K. Kannan, C. Torens, M. E. Vukas and G. F. Wilber, "ASTM F3269: an industry standard on run time assurance for aircraft systems", *AIAA SciTech Forum*, 2021 ([elib.dlr.de/144352](https://elib.dlr.de/144352/)).

**What bears on path B.**

- *The switch acts before the edge.* The monitor watches a recoverable region inside the safe limits, with margin, so the recovery function still has room to act. byoo's acceptable-range gate (C-K2.4) fires at the range's edge; a margin would be a second, tighter range on a derived kind, or a coupling that reads one.
- *Switching back needs its own rule.* Simplex hands back to the complex part only when the state is well inside again, or on a person's word. A byoo guard admits again the moment its condition holds, so without a recorded fact it cannot hold the switch off until play is well inside (no hysteresis). A listing keeps a coupling's answer by the facts' values alone (C-B5.4), which presumes an answer that is a function of them, so a coupling gives no hysteresis either.
- *The recovery function is a different actor.* The safety controller takes over; the complex one is fenced off. In byoo the fence exists (a guard or coupling withdraws `harvest`), but nothing takes over: a recovery move is made by a player, for example one holding a grant at a recovery stage (C-K1.4), guided by a play (C-P6.5). The monitor and switch map to existing parts; the recovery function maps to a role and a play, not to machinery.
- *Verify the small part.* Simplex trusts the safety controller because it is small enough to verify. The byoo analogue is that the guards, couplings and improvement rules are the verified core and players' policies are the complex part, which is how the glossary already frames it (*guarantee*, *harm bound*).

**Drop-in form.** F3269 is close to a slot in byoo's sense: a functional split (monitor, switch, recovery function), a contract between them (the monitor's verdict and the switch's rule), and free builds behind each. byoo already has two of its three functions, in the guard (C-P2.5) and the coupling slot (C-K7).

### 2.2 Control barrier functions

**What it does.** A control barrier function h is nonnegative on a safe set; safety holds if every input chosen satisfies a bound on how fast h may fall, ḣ ≥ −α(h), so that h may fall freely far from the edge and less and less as it nears zero. A safety filter then changes a nominal input as little as it can, by a quadratic program, to meet the bound. The survey frames barrier functions as doing for safety what Lyapunov functions do for convergence (A. D. Ames, S. Coogan, M. Egerstedt, G. Notomista, K. Sreenath and P. Tabuada, "Control barrier functions: theory and applications", *Proc. European Control Conference*, 2019, [arXiv:1903.11199](https://arxiv.org/abs/1903.11199)). In discrete time the bound reads h(x⁺) − h(x) ≥ −γ·h(x), with 0 < γ ≤ 1 (A. Agrawal and K. Sreenath, "Discrete control barrier functions for safety-critical control of discrete systems with application to bipedal robot navigation", *Robotics: Science and Systems* XIII, 2017, doi:10.15607/RSS.2017.XIII.073).

**What bears on path B.**

- *byoo's improvement rules are the Lyapunov side, not the barrier side.* The directional form forbids any rise of the weighted metrics anywhere, which is stricter than a barrier inside the envelope; the fourth form demands a fixed fall (C-P3.5), which is a decrease condition. Neither lets the allowed change depend on how far play is from a range's edge. A form whose slack scales with the distance to the edge (the discrete bound above) would be new: an extension of C-P3.5's forms, and, since it reads an acceptable range, it meets C-K4.8 and open point 9, which are his.
- *A barrier with γ = 1 is already expressible.* It asks only that the posterior stay inside. That is a MUST guard over the posterior of a derived kind (C-P2.6, C-K2.4), as the fishery's `under_quota` is.
- *byoo refuses; it does not filter.* The game never rewrites a player's move. The filter, choosing the admissible move closest to the one wanted, belongs to a player's policy (glossary *policy*), which a designer may write for an agent, or to a play that says how to choose.

**Drop-in form.** A barrier condition is a contract on a rule (h, γ, the safe set), with builds free behind it; the filter is a policy, outside the slots.

### 2.3 Supervisory control of discrete-event systems

**What it does.** A plant generates events, some controllable and some not. A supervisor may disable only controllable events, and it keeps the plant's behaviour inside a legal language; the largest such behaviour, the supremal controllable sublanguage, is the least restrictive supervisor, and a nonblocking supervisor also keeps a marked state reachable (P. J. Ramadge and W. M. Wonham, "Supervisory control of a class of discrete event processes", *SIAM J. Control and Optimization* 25(1):206-230, 1987, doi:10.1137/0325013; W. M. Wonham and K. Cai, *Supervisory Control of Discrete-Event Systems*, Springer, 2019). A supervisor in the original theory cannot force an event; forcible events came later, with timed discrete-event systems (B. A. Brandin and W. M. Wonham, "Supervisory control of timed discrete-event systems", *IEEE Trans. Automatic Control* 39(2):329-342, 1994).

**What bears on path B.**

- *The fit is close.* Players' moves are the controllable events, and guards disable them (C-P2.5). Observations and receipts are the uncontrollable ones (glossary *observation*, *receipt*, *disturbance*). byoo's rules, like an untimed supervisor, can disable but not force, which is the first fact of section 1.
- *Controllability is the test of a guarantee.* The rules can keep play inside the envelope only if no run of uncontrollable events can carry it out whatever the guards refuse. Where one can, the right answer is to refuse earlier, at the states from which an uncontrollable path leads out (the margin of 2.1), not to add machinery.
- *Nonblocking is the test of recovery.* From every hazard some admissible, permitted move must lead back. In the fishery, `restock` needs `stock_sighted` and `room_to_grow` and must meet `recovery`'s fall; whether a recovery move is always available is a question for the designer's analysis of the reach (glossary *reach*, *recovery*), needing no slot.
- *Least restrictive.* The theory's aim, to refuse no more than needed, matches the glossary's *satisficing* reading of the envelope and the governance surface's "no larger".
- *Forcing is where byoo stops.* A transition that happens because a condition holds, with no player's move, is what Brandin and Wonham add with time. In byoo it would be a new kind of rule (section 4, (iii)).

**Drop-in form.** A theory, not a build; its checks (controllability, nonblocking) are analyses a designer could run on a declaration.

### 2.4 Ashby's ultrastability and Beer's algedonic channel

**What it does.** Ashby's ultrastable machine has a fast loop that keeps essential variables within limits, and a slow loop of step mechanisms that change the fast loop's parameters whenever an essential variable leaves its limits, until a setting is found under which they stay in (W. R. Ashby, *Design for a Brain*, Chapman and Hall, 1952; 2nd ed. 1960). Beer's algedonic channel carries an alert, when a variable stays outside its limits past a set time, up to a level that can change the lower one's limits or resources (S. Beer, *Brain of the Firm*, 2nd ed., Wiley, 1981).

**What bears on path B.**

- *The fast loop is path B; the step mechanism is path A.* The envelope is the essential variables' limits (glossary *envelope*). A step changes the fast loop's parameters, which in byoo is a new declaration: a declaration changes only with a new game version, and the base adds no change at run time (`notes/mission-3/design/sequencing.md`, section 8). So Ashby's step is revision, and the VSM report places it there (`notes/consultations/vsm-byoo-substrate.md`, section 4 and G1).
- *A step inside the game is possible only as a regime already declared.* If the rules declare two or more regimes in advance (a fact of the state of play that names one, or a stage), a granted move can switch between them without a revision. That is a degraded mode in the sense of 2.5, and it stays within path B because nothing in the declaration changes.
- *The algedonic channel is reporting.* It is T2's G-1 (a persistence rule in phase 5's template game) and is cited here, not surveyed again (`notes/mission-3/closure/trades/t2-incident-reporting.md`, sections 1 and 5). Path B meets it only where an exit that lasts should change what the rules allow, which needs persistence as a fact the rules can read.

### 2.5 Mode logic and degraded modes in safety-critical work

**What it does.** Safety-critical automation declares modes and the transitions between them. Airbus's fly-by-wire aircraft step from normal law to alternate law to direct law as failures accumulate, each law keeping fewer protections, and a single computer can still fly in direct law ([SKYbrary, *Flight Control Laws*](https://skybrary.aero/articles/flight-control-laws)). ISO 26262 names a safe state and emergency operation for road vehicles (ISO 26262-1:2018, [iso.org/standard/68383.html](https://www.iso.org/standard/68383.html)), and SAE J3016 names a minimal risk condition that the automation or the driver reaches when the driving task cannot continue ([sae.org/standards/content/j3016_202104](https://www.sae.org/standards/content/j3016_202104/)). The human-factors work on mode confusion shows the cost: automatic transitions people do not anticipate lead to actions meant for one mode taken in another (N. Sarter and D. Woods, "How in the world did we ever get into that mode?", *Human Factors* 37(1):5-19, 1995; A. Degani and M. Heymann, "Formal verification of human-automation interaction", *Human Factors* 44(1):28-43, 2002).

**What bears on path B.**

- *A degraded mode is a declared regime with fewer actions.* In byoo a stage already is one: it limits writes and afforded actions (C-K2, C-P2.8), grants may name it (C-K1.4), and it can be re-entered (C-P2.1). A fact of the state of play that names a regime, read by guards, is another: grants stay as they are and admissibility changes (C-P2.6). The first keys on the case, the second on the facts.
- *Failures already degrade by refusal.* A reading or an answer that cannot be determined refuses under a MUST (C-P2.5, C-K7.5), so a lost hookup withdraws exactly the moves that depend on it, as alternate law withdraws the protections whose sensors failed. A handler (C-B5.24) can hold the move for a person instead, which is a degraded path chosen per binding, with the game unchanged.
- *Transitions should be visible.* byoo's transitions are moves, in the ledger, and the listing shows what is afforded now with a guard's reason (C-B5.4). That meets the mode-confusion finding. A transition the base made on its own (section 4, (iii)) would need the same visibility.
- *A minimal risk condition is a target stage.* J3016's fallback names where to go, not only what to stop; byoo's analogue is a stage whose grants allow only recovery moves, reached by a granted move.

**Drop-in form.** The law hierarchy is a functional pattern (ordered regimes, each with its allowed set), with no shared contract across industries.

### 2.6 Ostrom's graduated sanctions and conflict-resolution mechanisms

**What it does.** Among the design principles of long-enduring common-pool resource arrangements, principle 5 is graduated sanctions, by monitors accountable to the users or by the users themselves, scaled to the seriousness and context of the breach; principle 6 is rapid, low-cost local arenas for resolving conflicts (E. Ostrom, *Governing the Commons*, Cambridge University Press, 1990, doi:10.1017/CBO9780511807763). A review of 91 studies found broad support for the principles, with refinements (M. Cox, G. Arnold and S. Villamayor Tomás, "A review of design principles for community-based natural resource management", *Ecology and Society* 15(4):38, 2010, [ecologyandsociety.org/vol15/iss4/art38](https://www.ecologyandsociety.org/vol15/iss4/art38/)).

**What bears on path B.**

- *Sanctions bring a player back; a guard brings play back.* Graduated sanctions key on a particular player and their record. byoo's admissibility never reads who is moving (C-P2.6), and permission never reads the state of play (C-P5.4). So no existing rule can withdraw one skipper's `harvest` after a second breach: the roles slot would need a role that a granted move can suspend, or the change is an act on the game (path A). A fact per licence, read by a guard over a move parameter naming it, could withdraw `harvest` under that licence, but the game cannot tie the actor to the licence (C-P5.2), so the gap stands. This is a real gap for path B, not a mapping.
- *Monitoring is a role.* Ostrom's monitors are accountable to the users; in byoo, a role granted a survey or a report (the fishery's `assessor`; T2's `triage`) is the same shape with the existing parts.
- *Conflict resolution is adjudication.* The glossary's *adjudication* is named by the rules of change and settles what the rules did not; a dispute about a breach is a case with stages (T2's pattern). Local, fast resolution is a play for the role that adjudicates, not new machinery.

### 2.7 Market circuit breakers

**What it does.** Limit up and limit down keeps each US stock's trades within a price band around a recent reference price (5 or 10 percent for most stocks, by tier); a stock at its band enters a limit state, and if it does not leave it within 15 seconds, trading pauses for five minutes. Market-wide circuit breakers halt all trading when the S&P 500 falls 7 or 13 percent from the prior close (15 minutes, before 3:25 p.m.) or 20 percent (the rest of the day) ([SEC and investor.gov, *Measures to address market volatility*](https://www.investor.gov/news-alerts/investor-bulletins/measures-address-market-volatility); [FINRA, *Guardrails for market volatility*](https://www.finra.org/investors/insights/guardrails-market-volatility); the plan's approval, [sec.gov/news/press/2012/2012-107.htm](https://www.sec.gov/news/press/2012/2012-107.htm)).

**What bears on path B.**

- *The band is a guard over the posterior.* A trade whose price would fall outside the band is not executed; in byoo, a MUST guard over the move's parameters and the posterior state (C-P2.6), against a reference held as a fact.
- *The reference moves.* The band follows a recent price, and the market-wide levels the prior close. In byoo the reference is a fact updated by observation or assessment, so the guard is fixed while its threshold moves, with no revision.
- *Pauses are timed and end on their own.* The limit state becomes a pause after a span, and trading resumes after a fixed time. byoo's rules hold no clock of their own: time reaches a game as a reading's time (glossary *reading*) or through the world model's forecast, and a resumption on its own would be a transition the base makes (section 4, (iii)). A pause that a granted role ends, with a play saying when, needs nothing new.
- *Graded levels.* Three thresholds, each with a longer halt, are ordered regimes (2.5).

**Drop-in form.** Close to a contract: a band (reference, width by tier), a persistence span, a pause length and a resumption. Each is a parameter on a part byoo has, except the timed end.

### 2.8 Incident practice and chain governance

Incident practice (NIST SP 800-61, SRE incident command) is T2's and is cited, not repeated: T2 maps respond, recover and learn to WP37, and its section 2 already finds that a MUST guard, or a coupling that answers one, withdraws a permission as a circuit breaker does, and that a play is the guidance (`notes/mission-3/closure/trades/t2-incident-reporting.md`, section 2, rows Respond and Recover). SRE's named roles, with only one changing the running service, bear on path B as a role that runs a play at a recovery stage. Chain governance (halts, upgrades at a height, the Cosmos SDK's circuit module, pause guardians) acts on the chain, not within its rules, and is path A's (`a-prior-art.md`); the circuit module's message-kind breaker is noted there.

## 3. Best practice by level

Amendment 2 sets the objective: the smallest set of affordances with which best practice for effective and safe behaviour can be built, at three levels. L1 is the custodian's; L2 is the game's behaviour, path B's; L3 is the gating of what is released onto the game's state (the amendment's release control), path A's. This page's sources are read at each level below, so the synthesis can build its coverage table's rows. CI/CD and CA/CP themselves stay out; their affordances in the base (the versions in force on each entry, the logs, the recorded assessments) are named where a practice rests on them. *Now* says which part exists today, or *none*.

### L1: the custodian's

| Practice | Source | Now |
|---|---|---|
| Keep the fallback part small, verified and apart from the complex part, and keep its own health watched | Simplex; F3269 (2.1) | the guards and couplings are the game's; which build answers a coupling is the binding's (C-K7, glossary *binding*) |
| Check inputs before the monitor trusts them | F3269's input manager (2.1) | a reading carries its source and procedure (C-B1.5); the custodian calibrates and replaces hookups (glossary *hookup*, *calibration*) |
| Fail to a safe state when a sensor or a computer is lost, losing protections in order | Airbus laws; ISO 26262; J3016 (2.5) | a hookup that cannot answer reads as cannot be determined and a MUST refuses (C-K7.5, C-B2.6); a handler per binding may hold the move for a person (C-B5.24) |
| Keep the reference a band is drawn from current | limit up and limit down (2.7) | a reference is a fact, updated by observation (glossary *observation*) |
| Alert beside what is watched, not inside it | T2's sources (2.8) | the logs (C-B3.16); the assessments the ledger records (C-B5.18); the rig's continuous analysis, outside the base |
| Keep a record that shows which rules were in force at each step | market rules, published and approved before they bind (2.7) | the versions in force on each entry (glossary *bundle*; C-P1.6) |

### L2: the game's behaviour (path B)

| Practice | Source | Now |
|---|---|---|
| Watch a region inside the limits and switch before the edge, with a separate rule for switching back | Simplex; F3269 (2.1) | a guard or coupling at the edge (C-P2.5, C-K2.4, C-K7); margin and hysteresis only through a declared fact (B-a, B-d) |
| Let play move freely far from the edge and ever less near it | barrier functions (2.2) | a posterior gate (C-P2.6); the directional and fourth forms, which do not scale with the distance (C-P3.5); *none* for a barrier form (B-g) |
| Disable only what players choose, refuse no more than needed, and keep a way back from every hazard | supervisory control (2.3) | guards refuse moves only (C-P2.5); the checks are a designer's analysis (B-f) |
| Declare ordered regimes, each with fewer allowed actions, and make every transition visible and anticipated | mode logic; Airbus laws; J3016; market levels (2.5, 2.7) | stages and grants by stage (C-P2.1, C-K1.4, C-K2); a regime fact (C-P2.6); the listing with reasons (C-B5.4); transitions are moves in the ledger |
| Keep a player's moves within a band around a moving reference, and pause when the band holds too long | limit up and limit down (2.7) | a guard over the posterior against a fact (C-P2.6); persistence and a timed end: *none* in the rules (B-d, B-k) |
| Scale sanctions to the breach and the player's record, with monitors accountable to the players | Ostrom, principle 5 (2.6) | *none* keyed to a player (C-P2.6, C-P5.4); a monitoring role with its grants (C-K1) (B-i) |
| Settle disputes quickly and cheaply, close to the play | Ostrom, principle 6 (2.6) | a dispute as a case with stages (T2's pattern); adjudication named by the rules of change (glossary) |
| Give named roles the recovery work, with one role changing play, guided by written steps | SRE via T2; F3269's recovery function (2.8, 2.1) | roles and grants (C-K1); plays by role and stage (C-P6.5); a declared deviation (C-P2.7) |

### L3: what is released onto the game's state (path A)

| Practice | Source | Now |
|---|---|---|
| When essential variables stay outside their limits, change the fast loop's parameters | Ashby's step mechanism (2.4) | revision under the rules of change (glossary); no contract (VSM report, G1) |
| Let the level above change the limits or resources of the level below | Beer (2.4) | the governance surface: the metrics and their acceptable ranges (glossary) |
| Replace or upgrade the complex part while running, with the verified core unchanged | Simplex's online upgrade (2.1; Seto et al.'s title) | a new game version put into use by the custodian (glossary *revision*, *custodian*); the version in force recorded (C-P1.6) |
| Fix the halt's levels and lengths in advance, under an approved rule, not at the moment | market-wide circuit breakers (2.7) | the rules of change (glossary); the halt itself is path A's (`a-prior-art.md`) |
| Let those the rules bind take part in changing them | Ostrom, principle 3 (Ostrom 1990, as in 2.6) | governance, whoever it is (glossary *governance*); the crosswalk's single Ostrom level |

## 4. The candidate alternatives for B2

Each candidate is a response by which play returns within its envelope. They are grouped as the ACE's amendment 1 asks, by what each needs of the slots: (i) the existing slots unchanged; (ii) an extension of a named existing slot; (iii) a new slot. Where prior art shows a drop-in form (a functional slot, a contract and free builds), it is noted. Nothing is weighed here.

### (i) The existing slots unchanged

- **B-a. Withdrawal by a guard or a coupling.** A MUST guard over a derived kind, or a coupling answering its condition, withdraws a write while play is outside its range and restores it when play is back (C-P2.5, C-K2.4, C-K7; the fishery's `stock_sighted`). Prior art: F3269's monitor and switch by refusal (2.1); the disabled controllable event (2.3); the band (2.7). Limits: fires at the edge unless a margin is declared as a second range; no hysteresis without a recorded fact. Drop-in: F3269's monitor is already the coupling slot's contract.
- **B-b. The improvement rules as a recovery condition.** The directional form forbids worsening and the fourth form demands a fall, on the moves that carry them (C-P3.5; the fishery's `stock_guard` and `recovery`). Prior art: the Lyapunov side of 2.2.
- **B-c. A stage for recovery.** A lifecycle stage whose grants allow only recovery actions (C-K1.4) and whose write scope is narrow (C-K2), entered and left by granted moves (C-P2.1), with a play addressed to the stage and the role that runs it (C-P6.5). Prior art: Simplex's safety controller and J3016's minimal risk condition as a target (2.1, 2.5); the halt (2.7). Limit: a player must make the move into and out of it.
- **B-d. A declared regime as a fact.** A fact of the state of play names the regime (normal, restricted, closed), set by a granted move and read by guards, so admissibility narrows while grants stay fixed (C-P2.6, C-K2.3). It also carries a margin's hysteresis or a persistence count, if a move or an observation writes it. Prior art: ordered laws and levels (2.5, 2.7); Ashby's step among regimes declared in advance (2.4).
- **B-e. Plays with a role that runs them.** Plays addressed by role and stage say what to do, how to judge it and when it has run its course (C-P6.2 to C-P6.5), for a role granted the recovery actions (C-K1); the handler (C-B5.24) can hold a move for a person. Prior art: SRE's roles via T2 (2.8); F3269's recovery function carried by a person; Ostrom's monitors (2.6).
- **B-f. The designer's analysis of the reach.** Check, before play, that the guards refuse early enough that no run of observations leaves the envelope (controllability), and that from every hazard a recovery move is admissible and granted (nonblocking). No slot is touched. Prior art: 2.3.

### (ii) An extension of a named existing slot

- **B-g. A barrier form of improvement rule (the rules, in the metric vector's C-P3.5).** A fifth form whose allowed change scales with the distance to the acceptable range's edge. Prior art: 2.2. It reads an acceptable range, so it meets C-K4.8 and open point 9, and a meaning change is his (R-15). Drop-in: the barrier condition (h, γ, the safe set) is a contract with free builds.
- **B-h. A play addressed by a condition (the playbooks, C-P6.5, C-P6.8).** A play's address could name a condition, so the listing offers it when, for example, a range is left. C-P6.8 now forbids a condition in a play's address. Prior art: F3269's recovery function chosen by the monitor's verdict. Reversing C-P6.8 is a change of meaning, so it is his (R-15).
- **B-i. A role a granted move can suspend (the roles, C-P5, C-K1).** A player's role held in standing, warned or suspended, changed by a granted move of a monitoring role, so graduated sanctions can key on a player without admissibility reading who moves. It reverses C-P5.2 (no assignment held) and C-P5.5 (no attribute or constraint, nothing that reads history; future scope by his ruling of 30 Dec 2026, 13:10 (1.4)) and touches C-P5.4, so it is a change of meaning and his (R-15), and may belong to path A instead. Prior art: 2.6.
- **B-j. A coupling that keeps state (the couplings, C-K7).** A coupling whose answer may depend on its last answer, giving hysteresis and persistence without a fact in the world model. It touches C-K7.1 (declared facts only) and C-B5.4's keeping by the facts' values. Prior art: 2.1's return rule; 2.7's limit state. Both are changes of meaning, so it is his (R-15).

### (iii) A new slot

- **B-k. A transition the base makes on a condition.** When a declared condition holds (a range left, an exit lasting a span), the base moves a case to a declared stage, or writes a regime fact, with no player's move, and enters it in the ledger with the condition's reason. It is what makes the switch automatic, as in F3269, the limit state's pause and its timed end, and forcible events (2.1, 2.3, 2.7). It changes the meaning of *move* (only players move) and adds a change the base makes with no call, beyond LB13's five operations, so it is his, and a word for it would be proposed in D-3. Drop-in: F3269's switch is the clearest functional slot and contract for it. It also has to be as visible as a move, for the reasons of 2.5.

**Ruled in or out for B2 to decide.** Each of the scope's five candidates appears above: couplings as B-a and B-j; the potential rules as B-b and B-g; a stage for recovery as B-c; plays with a role as B-e and B-h; degraded modes as B-c, B-d and B-k. B-f and B-i come from the sources. B2 takes each as an alternative or rules it out with its reason (R-2).
