# T1: a guard that sees who is moving (C-P2.6), met in the guild and the firm

| | |
|---|---|
| **Status** | WP40's D-4 page for one finding of kind *cannot be said* (unit T1; `work-packages/WP40-scope-of-work.md`, G5, D-4, R-6, defaults 7 and 8, amendment 1; `work-packages/WP40-decisions.md`, Fri 01 Jan 2027, 18:37). A recommendation for the ACE. The pick changes what a guard sees, so it is a change of meaning: its text is proposed for the chief engineer (R-15) in section 6 and applied in WP40-T4 by his ruling of Fri 01 Jan 2027, 18:54. Written on Fri 01 Jan 2027 from 18:40 (`TZ=America/New_York date`); the trace is `work-packages/WP40-T1-trace.md` |
| **Findings** | The guild (WP40-G1, paused at `10f0b8a33`, `notes/mission-3/games/guild/`) and the firm (WP40-G4, paused at `a7796a41f`, `notes/mission-3/games/firm/`), as their writers reported them |
| **Read at** | `dev` at `9572978b5`: C-P2 (Version 0.8) and C-P5 (0.2) in `parts.md`; C-B4 (0.2) in `bindings.md`; C-B5 (0.22) in `adapter.md`; C-K1 (0.2) and C-K7 (0.4) in `couplings.md`, all under `notes/mission-2/architecture/contracts/` |
| **Ladder** | WP37's (`WP37-scope-of-work.md`, amendments 5 and 6): rung 0, the machinery as built, with a guide; rung 1, a component filling existing slots; rung 2, a widened contract; rung 3, a new slot. It stops at the first rung that meets the need (WP40 default 8) |

*Actor* is the contracts' word for the verified identity bound for a call, its issuer and subject together (C-B4.3). The glossary has no entry for it; its words are *player* and *identity*, and its *rules* entry says admissibility never depends "on who is moving". This page uses *actor* as the contracts do and proposes no term.

## 1. The need and its evidence

**The guild.** Work is taken up from below: a contributor claims an issue, the game checks the claim, and the work is credited once merged (WP40 G3; the guild's spike, sections 3 and 7, after the triage practice its S29 and S32 record, where a contributor assigns an issue to themselves and releases it when they cannot finish). The designer tried to say that *a contributor claims for themselves* and that *only the claimant may release*. Neither can be said. C-P2.6 gives a guard no input about the actor, and C-P5.4 gives the role check nothing of the state of play, so the level written at `10f0b8a33` makes the claimant a parameter of `claim`, which the caller names and no check ties to the caller, and grants `release` at the claimed stage to every contributor. Any contributor may claim in another's name, and any contributor may release another's claim.

**The firm.** Partners assign from above; the assignee delivers; a reviewer accepts or returns the work (WP40 G3; the firm's spike, section 5, whose move table gives *deliver* to "the assignee" and guards *accept* with "the reviewer is not the assignee"). The designer tried to say that *only the assignee delivers* and that *the reviewer is not the assignee*. Neither can be said. `deliver` is granted to every staff member at the assigned stage, and the separation check `self_review` reads a `reviewer` the caller names. The firm's test `test_a_reviewer_named_as_the_assignee_is_refused_but_the_name_is_the_callers_word` shows the gap: the guard refuses a reviewer named as the assignee, and an assignee who also holds the reviewer role could accept their own work by naming someone else.

**The shape common to both.** Each statement relates the actor of the move to something the game already holds or is given:

| Statement | Relation | Which side holds the other term |
|---|---|---|
| a contributor claims for themselves | the actor is a parameter's value | the move |
| only the claimant may release | the actor is a fact's value | the state of play (the host's assignee) |
| only the assignee delivers | the actor is a fact's value | the state of play (the item's assignee) |
| the reviewer is not the assignee | the actor is not a fact's value | the state of play |

No role can carry these. A role is declared once for the game (C-P5.1), is bound from the authority's claims (C-B4.5), and its grant names a role, an action and a stage and nothing more (C-K1.3). *The claimant of issue 7* is a fact of one case, changing in play. This is the relation RBAC's literature calls a separation of duty or an ownership rule; C-P5.5 names constraints as future scope.

### Why C-P2.6 and C-P5.4 say what they say

The two checks were kept apart from Mission 2 on, for reasons the records give:

- **Two checks, each with one question.** Mission 2's R-4 gave admissibility a closed list of inputs (stage, step, observed state, affordance and the estimate) and its R-16 gave the role policy the actor's roles and the case's stage; F-B12 requires both to be evaluated separately and a move to land only when both allow; F-B13 closes the list of the state check's inputs. C-P2.6's "none about the actor" was written into the first contracts (WP14-U1) from these rows.
- **They commute.** `coupling-analysis.md` section 4 proves it: "each check is a read-only function of inputs the other does not read", and neither writes, raises an event the other reads or changes the case before actuation (C-B5.8). The proof rests on the read-only and no-write halves; the disjoint inputs make independence easy to test (vary the actor alone: the state check is unchanged).
- **Refusals typed apart.** A refusal names the check that failed: *not permissible to the role* or *not admissible* (C-B5.11, F-B20), so a player knows whether to seek another role or another state of play.
- **The role check stays a lookup.** His ruling of 30 Dec 2026, 13:10 (1.4), made the grant a (role, action, stage) row, a *may*; C-P5.4 and C-P5.5 add that the role check reads nothing of the state of play and has no attribute or constraint. Study S4 (`notes/mission-3/design/trade-studies/roles.md`) chose core RBAC as own code on that footing, over policy engines that read attributes.
- **Nothing kept.** byoo owns no identity (mission R-10); the roles slot holds only the mapping (C-P5.2), and the base keeps no identity except the record of a queued move, read by no check (C-B4.4, C-B5.2).
- **What a guard reads about the move.** His ruling 1.2 of the same sitting gave a guard "prior state, the move and the posterior state"; request 1 put *the move* as its parameters, and C-P2.6 reads it so. Who makes the move was not asked.

One precedent already runs the other way, outside both checks: a move's identity is scoped to its actor, a repeat by another actor being a new move (C-B5.26), and the base keeps spent identities under their actor (C-B5.36). The resolution reads the actor; the checks do not.

## 2. The ladder

### Rung 0: the machinery as built, with a guide

- **0a. The caller names the person** (what both games wrote). A parameter `claimant`, `reviewer` or `assignee`, compared by a guard with the case's facts. It holds only while every caller tells the truth: the guard checks the name, not the actor. *Does not meet the need.*
- **0b. The custodian fills the parameter.** The operations adapter (MCP or command line) verifies the credential, writes the actor's issuer and subject into a declared parameter, and refuses a call that names another; a custodian's guide says so. The guards of 0a then read the actor in substance. The core cannot tell: C-B5.1 keeps the core ignorant of the adapter, intake takes plain values (C-B5.6), and any other path to the five operations (a test harness, another custodian's adapter for the same game) names whom it likes. The declaration says "the claimant named", never "the claimant is who moves", so the rule lives in a guide, and WP37's amendment 6 says a player's act left to documentation does not meet its need. It also gives the state check, by a side door, the one input C-P2.6 says it has none of: C-P2.6's test "change the actor alone: unchanged" would pass in the core and fail end to end. That is a change of meaning made without text, which R-15 reserves to him. *Does not meet the need.* Amendment 6's (b), a custodian's binding under an existing contract with a guide, is for a component that fills no slot of the game; who may make a move is the game's rules, which amendment 6 requires declared in the game.
- **0c. The world enforces it.** Mission R-10: a move on an outside tool is done only if the player's own standing there allows it. Where the actuator writes with the player's standing, the host refuses what its permissions refuse. On the guild's host, changing any issue's assignees starts at its triage standing (spike S27, section 3), so "only the claimant may release" is not the host's rule; the firm has no host for delivery or review. After the fact, each ledger event carries its actor (C-B4.4), so an audit can find a release by someone other than the claimant; the game does not refuse it. *Does not meet the need.*
- **0d. A binding that checks a parameter against the verified actor.** One binding as built receives both: each actuation carries the move's actor and what was asked (C-B1.15), so a custodian's actuator could refuse a write that names someone else, or, reading the system of record's assignee, a release by another. It acts only after the decision and only on a move that sends a write (a move that writes no kind is settled with nothing sent, C-B5.37), so the move is admitted and its write then refused at the system of record, with the write's declared refused-confirm status (C-B1), never refused as not admissible; the rule is the custodian's binding, not the game's declaration (WP37 amendment 6), and the listing never shows it. Before the decision no place holds both: the authority is offered only the credential (C-B4's interface) and intake compares nothing with the identity (C-B5.6). Building that check widens C-B5.6: it is option 2b below. *Does not meet the need.*

### Rung 1: a component filling existing slots

No slot's contract hands the actor to its component with the state of play:

- **Roles** (C-P5): the role check reads roles, action and stage only (C-P5.4), with no constraint or attribute (C-P5.5); the mapping infers nothing (C-B4.7). A role per person meets none of the four statements, since the claimant is a fact of the case, not of the game.
- **A coupling** (C-K7): it reads only the facts its condition declares (C-K7.1).
- **A sensor** (C-B1): it reads a system of record. A reading of "who calls now" would be the custodian's invention, as a receipt the adapter makes up is (C-B1.14), and the same side door as 0b.
- **The ledger slot** (C-P4): it reads the actor only to order one actor's requests (C-P4.11); it admits or refuses nothing on the state of play.
- **Metrics and the estimate**: the estimate reads nothing about the actor (C-B5.10). **Playbooks**: a play is guidance, never an input to a check (C-P6.7).

*Does not meet the need.*

### Rung 2: a widened contract

**2a. A guard reads the actor.** C-P2.6's list gains the actor, its issuer and subject (C-B4.3), never its claims or roles; C-B5.8 says the state check reads the actor only where a guard does; C-B5.9 lists it; C-K2.3 lets a condition read it; in a listing row the actor is the caller's (C-B5.2 identifies every call, the listing included). The role check, the estimate and C-P5 are unchanged.

- *The guild writes:* `claim` keeps its `claimant` parameter, which its update writes as the case's claimant (an update reads no actor, C-P1.9), under a MUST guard "the claimant named is the actor"; `release` gets a MUST guard "the actor is the case's claimant". A maintainer's release, which no guard can tell from a contributor's since a guard sees no role, becomes its own action granted to maintainers (the guild already has `expire`).
- *The firm writes:* `deliver` gets a MUST guard "the actor is the item's assignee" (the partner's grant of `deliver` then reads as delivering their own assignments); `accept` gets a MUST NOT guard "the actor is the item's assignee" and drops its `reviewer` parameter.
- *Cost:* four clauses and one glossary line (section 6). In `spec/`, `Belief` gains the actor and `decide` and the listing pass it, a phase 4 base change for the candidate's list; the C-P2.6 pin ("change the actor alone") turns into "unchanged unless a guard reads the actor". A game that writes no such guard declares nothing new and behaves as today.
- *What it keeps:* the checks still commute, both read-only and neither writing; the role check stays a (role, action, stage) lookup with nothing of the state of play; a refusal for "not the claimant" is *not admissible*, a fault of the state of play and the move, apart from *not permissible to the role*; the estimate reads no actor; nothing new is kept, since each event already carries its actor (C-B4.4), so replay has the guard's input (mission R-9). C-B4.3's subject, never reassigned within its issuer, is what makes a stored claimant safe to compare with a later actor.
- *What it breaks or leaves:* the disjoint inputs of the two checks: both now read something of who moves, the role check the roles bound from the claims, the state check the issuer and subject; the independence tests read "vary the actor alone" as "vary the roles alone". Players who share one subject (C-B4.3) cannot be told apart by a guard, as by design. A fact the game compares must hold the actor, issuer and subject, not a handle (C-B4.3): the guild's host gives both, and its guide must say which. *Changes a contract's meaning*, and the glossary's *rules*.

**2b. Intake binds a declared parameter to the actor.** An action may mark one parameter as the actor's; intake fills it from the verified identity, or refuses a call that names another as a conformance finding (C-B5.6 widened; the declaration form gains the mark). Guards read it as a parameter, so C-P2.6's list is unchanged in letter.

- *The games write:* the guild marks `claimant` and needs no guard for the claim; `release` and the firm's `deliver` and `accept` each take a marked parameter and a guard comparing it with the case's fact.
- *Cost:* a new declaration field, an intake step, C-B5.6 and C-P2.6's "none about the actor" reworded, the glossary's *rules* line as 2a, and in `spec/` `Action` and intake.
- *What it breaks or leaves:* C-P2.6 keeps its list and loses its sense, since a parameter is then the actor; a listing row has no parameters (C-P2.6's empty reads, WP26 default 7), so "release: not the claimant" can never show in a player's listing; each action that needs the rule grows a parameter the caller must send and the base overwrites. *Changes a contract's meaning*, and the glossary's.

**2c. The role check reads the case's facts.** A grant may name a relation between the actor and a fact (an owner or assignee relation, as relationship-based systems have it). C-P5.4 and C-P5.5 reversed, C-K1.3 widened. The games would write grants such as (contributor, release, claimed, actor is claimant). It puts the state of play into the role check: the role check enters the stale window, which section 4 of the coupling analysis keeps it out of; "not the claimant" would be refused as *not permissible to the role*; and it reopens the ground of his 1.4 ruling and of S4's choice of core RBAC over policy engines. *Changes several contracts' meaning*; it is the largest change of the three.

### Rung 3: a new slot

Not reached, since rung 2 meets the need. It would be a slot for constraints between the actor and the case (C-P5.5's future scope), a third check with its own refusal type beside the two, its own declaration form and its own contract: more machinery than any of the four statements needs.

## 3. Criteria and verdicts

Default 8 stops at the first rung that meets the need, so the rungs are judged pass or fail on criterion 1 and the options within rung 2 are compared on the rest.

| Criterion | 0a | 0b | 0c | 1 | 2a | 2b | 2c |
|---|---|---|---|---|---|---|---|
| 1. The four statements said in the declaration and enforced by the base | no | no: enforced by the adapter only, said in a guide | no | no | yes | yes | yes |
| 2. The checks commute and stay read-only (C-B5.8) | yes | yes | yes | yes | yes | yes | yes, with the role check in the stale window |
| 3. Refusals typed apart, each naming its real fault | yes | yes | yes | yes | yes | yes | no: a state relation refused as the role's |
| 4. The role check a (role, action, stage) lookup (his 1.4; C-P5.4, C-P5.5) | yes | yes | yes | yes | yes | yes | no |
| 5. The listing shows the rule to the player (C-B5.3) | no | no | no | no | yes | no | no: the row is dropped, with no reason (C-B5.3) |
| 6. Nothing new kept; replay has the input (C-B4.4; mission R-9) | yes | yes | yes | yes | yes | yes | yes |
| 7. Change to byoo (base clauses, glossary, `spec/`) | none | none in text; a meaning changed without text | none | none | four clauses, one glossary line, `Belief` | three clauses, one glossary line, a declaration field, intake | four or more clauses, the roles slot's form, the glossary's *role* and *rules* |

## 4. Robustness

- **2a against 2b.** 2b wins only if the chief engineer holds C-P2.6's list fixed in letter above all. It then costs as many clauses and more in the declaration (a field, and a parameter in every such action) and hides the rule from the listing. If the listing were dropped as a criterion, the two would be near even on cost and 2a would still say plainly what a guard reads.
- **Back to rung 0.** 0b would meet the need if the core could trust that every call reaches it through one adapter the custodian runs. C-B5.1 keeps the core ignorant of its adapters, and a game is written outside byoo and bound to any custodian's rig (mission R-13), so the rule would hold on one rig and not on another serving the same declaration; this does not flip.
- **Up to rung 3.** A need for a relation the state of play does not hold (for example "not the same person as the one who opened the engagement two cases ago", a history) would strain 2a, since the case's history is not its stage (C-P5.5). Neither game has such a need at level 2; the firm's level 3 may, and is where it would be met by writing the person into a fact when the earlier move is made.

## 5. The pick

**Rung 2, option 2a: a guard may read the actor, its issuer and subject.** It is the first rung that meets all four statements in the declaration with the base enforcing them; its widening is no larger than 2b's and leaves the declaration form as it is; it keeps every reason of section 1 that the proof of commuting and the typed refusals rest on, and gives up only the disjointness of the checks' inputs, which was a convenience for testing; it keeps the role check and S4's choice as they are; and it lets the player's listing say why a move is not open to them. Because it changes what a guard sees, it is a change of meaning and a change to the glossary's *rules* entry: the text below is proposed for him under R-15 and applied in WP40-T4 by his ruling of Fri 01 Jan 2027, 18:54, and WP40's acceptance waits on his ruling (R-6). If he rules for it, the contract text lands traced to that ruling, the Versions raised and the his-sight rows indexed in the design README in the same push; `spec/`'s `Belief` and the listing join the candidate's phase 4 list.

## 6. Text for him (R-15), applied by his ruling

*Applied as written by his ruling of Fri 01 Jan 2027, 18:54, option A (`work-packages/MISSION-3-decisions.md`), in unit WP40-T4: C-P2 0.9, C-K2 0.7, C-B5 0.23 and the glossary's* rules.

**C-P2.6** (C-P2, Version 0.8 to 0.9). Invariant, in place of the present text:

> Admissibility reads only stage, step, the prior state (the observed state before the move), the move's parameters, the actor (the verified identity, issuer and subject, C-B4.3; never its claims or its roles), the posterior state (the move's update, C-P1.9, applied to the prior), affordance and, where required, the estimate; the declaration offers a guard no other input. Where a move's update is empty, each fact the move writes is unknown in the posterior: a guard's read of that posterior value is cannot be determined, and its read of the prior is as before.

Trace, appended: "his ruling on WP40-T1 (`notes/mission-3/games/trades/c-p2-6-actor.md`)". Test form, in place of "Change the actor alone: unchanged.":

> Change the actor alone under a declaration with no guard over the actor: unchanged. A MUST guard that the actor is a fact's value, the fact holding one actor: that actor admitted, another refused not admissible, each with the same roles. Change the actor's claims alone, its roles and its issuer and subject fixed: unchanged.

**C-B5.8** (C-B5, Version 0.22 to 0.23). In the invariant, in place of "the state check, in both stages, reads nothing about the actor;":

> the state check's first stage reads the actor's issuer and subject where a guard reads them (C-P2.6) and nothing else about the actor, neither its claims nor its roles nor its credential, and the estimate reads nothing about the actor (C-B5.10);

Trace, appended: "his ruling on WP40-T1". Test form, appended: "Vary the actor alone, its roles fixed: the role result is unchanged."

**C-B5.9** (same Version; trace appended as C-B5.8's). After "the move's parameters (plain values, C-B5.6),", insert:

> the actor's issuer and subject where a guard reads them (C-P2.6; in a listing row, the caller's, C-B5.3),

**C-K2.3** (C-K2, Version 0.6 to 0.7; trace appended: "his ruling on WP40-T1"). In place of "A condition may also read the move's parameters and the posterior value of a kind (C-P2.6).":

> A condition may also read the move's parameters, the actor's issuer and subject (never its claims or roles), and the posterior value of a kind (C-P2.6).

**Glossary, *rules*.** In place of "Admissibility depends only on the state of play before the move, the move's parameters and the state of play after it, never on who is moving; permissibility depends on who is moving, through the roles, and on the case's stage where a rule names one.":

> Admissibility depends only on the state of play before the move, the move's parameters, the state of play after it and, where a guard asks, who is moving by their identity, never by their role; permissibility depends on who is moving through the roles alone, and on the case's stage where a rule names one.

*Permissionless* is left as it is: its players need no distinguishing identity, and a permissionless game that writes a guard over the actor is one whose players then do; he may prefer the entry to say so.

**Revision lines.** C-P2: "Revision 0.8 to 0.9 (his ruling on WP40-T1). C-P2.6 and its test form (a guard may read the actor's issuer and subject)." C-B5: "Revision 0.22 to 0.23 (his ruling on WP40-T1). C-B5.8 and C-B5.9 and their test forms (the state check reads the actor where a guard does)." C-K2: "Revision 0.6 to 0.7 (his ruling on WP40-T1). C-K2.3 (a condition may read the actor's issuer and subject, C-P2.6)." C-P5, C-B4, C-K7 and C-B5.10 are unchanged.

## 7. Each game's level 2, meanwhile

- **Both:** keep the form written at the paused commits, the person named by the caller, with each guard over that name marked *said so* and the finding in the friction log as *cannot be said*, pointing here. Build nothing on 0b: a custodian-filled parameter would hide the change this page proposes. Keep one named test per statement that shows the gap, so that his ruling, if it is 2a, turns each test by adding one guard and nothing in the level below is edited.
- **The guild:** keep `claimant` as a parameter under the claim's guards, and grant `release` to contributors and maintainers as now; add the test that another contributor can release a claim and can claim in another's name. Write the claimant fact as the host's stable account number, not its login, so that 2a's guard can compare it with the actor's issuer and subject when it lands (C-B4.3).
- **The firm:** keep `self_review` over the named reviewer and its test; add the test that a staff member other than the assignee can deliver. Record the assignee as the authority's subject, for the same reason.
- **If he rules against 2a:** the statements stay *cannot be said*, each level says so in its README, and 2b is the fallback to put to him, at the cost section 2 gives.

## 8. Losing options and what would reopen them

- **0a, the caller's word:** reopened for a game whose players are indistinguishable (one shared subject, C-B4.3), where no guard can tell players apart anyway and the caller's word is all there is.
- **0b, the custodian's stamp:** reopened if a later contract lets the core know that every call comes through one adapter, which C-B5.1 rules out today.
- **0c, the world's permissions:** stays the right answer where the rule is the outside tool's own, as mission R-10 intends; it is not the game's rule.
- **2b, the actor's parameter:** reopened if he holds C-P2.6's list fixed in letter.
- **2c, the role check over facts:** reopened only with C-P5.5's future scope (constraints, attributes), which is a new package, not a trade.
- **Rung 3, a constraints slot:** reopened by a need over the case's history that 2a cannot say.
