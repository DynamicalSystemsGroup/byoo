# T5: an update whose inputs no condition reads (C-P2.6 and C-B5.9, against C-P1.13 and C-B5.14)

| | |
|---|---|
| **Status** | WP40's D-4 page for one contract silence (unit T5; `work-packages/WP40-scope-of-work.md`, G5, D-4, R-6, default 7, a contract silent where a game forces an answer; `work-packages/WP40-decisions.md`, Fri 01 Jan 2027, 19:01, the ACE approving the PM's default). A recommendation. The pick changes a read set and some decisions, so its text is proposed for the chief engineer (R-15) in section 5 and applied in WP28-T2 by his ruling of 19:30. Written on Fri 01 Jan 2027 from 19:06 (`TZ=America/New_York date`); the trace is `work-packages/WP40-T5-trace.md` |
| **Findings** | WP40-T2's item (ii) (`c-p2-6-prior.md`, section 6) and the G2.1 review of the supply chain (`WP40-decisions.md`, 18:49): the crate relay keeps one posterior MUST on its close only so that the close's update runs at the decision (`WP40-G2`, `notes/mission-3/games/supply_chain/level1/crate_relay.py`, docstring) |
| **Read at** | `dev` at `c6ce379ca`: C-P1 (Version 0.7) and C-P2 (0.8) in `parts.md`; C-B1 (0.8) in `bindings.md`; C-B5 (0.22) in `adapter.md`; C-K2 (0.6) and C-K3 (0.4) in `couplings.md`, all under `notes/mission-2/architecture/contracts/`; `notes/mission-3/design/candidate.md` section 4; `WP26-decisions.md`, 15:54, 16:23 and 16:30 |
| **Probed** | In the session's scratch folder, not in the repository: the crate relay as written, and the same game with the close's MUST removed, each with a malformed outside value, a value of the wrong shape and an outside change between check and actuation; and the test suite with the update's reads always joined to the prior (section 3) |

## 1. The silence

A move's update gives the facts the move writes. The contracts say how it is computed for the check, but no clause says what an admitted move writes when the check could not compute it, or that the value written is the one the check saw.

| Clause | What it says now |
|---|---|
| C-P1.9 | "A move's update reads the state of play, the move's parameters and the move's time", and "An update gives the state of play only; what a system of record holds stays as C-P1.2 and C-B1.2 say." |
| C-P1.13 | The state check reads each kind's shape, "refusing a move whose update gives a value of the wrong shape". This assumes the update's value is at the check |
| C-P2.6 | The posterior is "the move's update, C-P1.9, applied to the prior". The clause covers only the empty update: "Where a move's update is empty, each fact the move writes is unknown in the posterior". **It says nothing of an update whose reads the prior lacks** |
| C-B5.9 | The first stage reads "the observed state through the named conditions (C-K2) as the prior state". So the prior holds only what a condition names |
| C-K3.6 | The as-if state "holds the values its actuation would write: those its parameters declare, overwritten by its move update applied to the state of play"; "where a fact its move update reads is unknown, the update is not called and each fact it writes is unknown (C-P2.6)" |
| C-B5.14 | "Nothing is written until the decision admits and the stale test holds." The test reads "the case's position and each observation with the token it carried" |
| C-B1.2, C-B1 Interface | "every write carries the tokens its check read"; a conditional write carries "a value, the token the check read for every record in the write's scope". **Neither says where the value comes from** |
| C-B1.15 | An actuation carries "what was asked" |

**What `spec/` and test support do** (the probes confirm each step):

1. `declarations.py::phi_reads` (lines 577 to 586) joins the update's declared reads to the prior only where a guard reads the posterior. This was the ACE's call for a posterior guard (`WP26-decisions.md`, 16:23). With no such guard, `records` asks the sensors for none of them, unless the action's declared Rel names them in a game that declares a read (`rel_reads`).
2. The update is then called at the decision over a prior that lacks its inputs, so each fact it writes is unknown (`components.py`, lines 305 and 314). No guard reads those facts, so the move is admitted. Its decision carries no token for the update's inputs: the crate relay's close without its MUST carries 0 tokens, and 21 with it.
3. At actuation the kit actuator runs the update a second time, over the world's raw values (`tests/support/world.py`, lines 330 and 331, through `declarations.py::writes`, line 796). That call is outside the `ex.supplied` boundary (`spec/functional/base.py`, line 1188), and no shape check follows it. It runs twice even when the guard is present: the probe counts two calls per admitted close either way.
4. What follows, from the probes of the close without its MUST: a demand of `None` or `"x"` raises `TypeError` in `actuate`, where the guarded close is refused as a code failure. A week of `1.5` is written as `2.5`, where the guarded close is refused as not admissible, naming the fact and the shape. A demand changed from 6 to 40 between check and actuation is applied over the new value, where the guarded close is found stale.
5. The same omission shows on the node. Under WP35-C8b's option (a), which the ACE approved as changing no clause (`WP35-decisions.md`, 11:22), the engine writes the values it computes from the readings attached at the move's index, which are the records `GameDeclaration.records` names. They lack the update's reads, so the values cannot be determined, no receipt comes, and the move stays queued where `spec/` applies it (WP36-E3b, gap E3b-G1, `work-packages/WP36-E3b-trace.md` item 7). E3b's workaround names the reads in the action's Rel. In `spec/` that brings them to the decision only in a game that declares a read, and never to the stale test: the crate relay with a read and such a Rel refuses the malformed demand and the wrong-shape week, but applies the outside change over, with 0 tokens.

The ACE named the `rel` effect (an action's relevant information holding the update's reads under a posterior guard) for WP26's review to judge, pinned either way (16:30). The review's reading was pinned at `44837751a`, with a second pin, of today's behaviour, for an update read under a prior-only guard. The first pin's docstring reads: "a prior-only guard on its own reads alone, though the same update runs at actuation" (`tests/logical/test_logical_guard_inputs.py`, the pins for `rel` and for an update read under a prior-only guard). The ACE's call of 15:54 the same day set the principle that the second run breaks: "a rig must not have to supply a refusal the contract states."

## 2. The alternatives

- **(a) The update always runs at the decision.** Its declared reads (C-P1.9) join C-B5.9's prior for every move with an update, whether or not a guard reads the posterior. A value it cannot compute (an input cannot be determined) refuses the move as cannot be determined. An update that fails refuses with the failure's type. A value of the wrong shape refuses as not admissible (C-P1.13). Actuation writes the values the decision computed.
- **(b) As (a), but a value it cannot compute is actuated with nothing written.** The move is admitted, and the facts the update could not give are left as they stand at their authority.
- **(c) The update runs only at actuation.** Its written values are shape-checked there, and a wrong shape or a failure gives a typed refusal at the system of record: the write's declared refused-confirm status (C-P1.3, C-B1). A posterior guard still needs the update at the decision (C-P2.6), so a game with one computes it twice.
- **(d) As today, worded.** The update runs at the decision over what the named conditions read, and again at actuation over the system of record's values, with no shape check there.

## 3. The trade

| Criterion | (a) always at the decision | (b) uncomputable: nothing written | (c) only at actuation | (d) as today, worded |
|---|---|---|---|---|
| 1. The checks commute, both read-only (C-B5.8) | yes: the state check reads more facts, still nothing of the actor, and writes nothing | yes | yes for the two checks; the refusal falls after both | yes |
| 2. Typed refusals at the check (C-B5.9, C-B5.11, C-P1.13, C-K2.3) | yes: cannot be determined, the failure's type, or not admissible, each naming the update or the fact | no: an update that cannot be computed is never refused, and the move reads applied (C-B5.25) though it wrote nothing it declared | no: a wrong shape is refused after admission, as the write's refused-confirm status, against C-P1.13's "the state check ... refusing" | no: no refusal; a raise or a write no check saw |
| 3. One computation per move, the value checked is the value written (C-K3.6; C-B1's "a value"; C-B1.15) | yes, with C-B5.14's new sentence (section 5) | yes, as (a) | only where no guard reads the posterior and no rule needs the as-if state (C-K3.6); otherwise two | no: two runs, over different inputs (probe: two calls per close); and the node, which writes the engine's values (WP35 11:22), leaves queued a move `spec/` applies (E3b-G1) |
| 4. Replay and the stale test (C-B5.14, C-B1.2, C-P1.10; mission R-9) | yes: the update's inputs carry their tokens, an outside change makes the move stale, and the recorded write follows from the recorded reads | yes, as (a), for what it writes | partly in `spec/`, no on the node: the system of record tests its own tokens, but neither the decision's record nor the block's attachments hold the write's inputs, so a replay from the attachments cannot give the write (E3b-G1's alternative (c); against WP35-C8b's option (a), 11:22) | no: a change between check and actuation is applied over values no record holds (probe: 6 to 40, applied) |
| 5. The 09:55 rule (a crash where a refusal belongs is a defect; `WP35-decisions.md`, 09:55) | yes: the call is inside `ex.supplied` at the check | yes | yes, if the base types the failure before sending | no: `TypeError` in actuation (probe) |
| 6. What else moves (C-B5.4, C-K3.6, C-B5.10) | a listing row computes no posterior and is unchanged; C-K3.6's unknown branch stays, reached only where no first stage ran; more moves are found stale, since an outside change to any input of the update between check and actuation now makes the move stale (the probe's demand 6 to 40) | as (a) | a posterior guard and the estimate keep their run at the decision, so two runs for them | nothing |
| 7. Change to byoo, and whose | C-P2.6, C-B5.9 and C-B5.14; `phi_reads` and the kit actuator; two pins turn. A read set and decisions change: **his**; it also closes WP36's E3b-G1, since `records` reads K_phi (`declarations.py`, line 759) | as (a), plus a move applied with nothing written: a move's state, **his** | C-P1.13, C-B5.9, C-B5.25 and C-B1: **his**; and it undoes WP35-C8b's option (a) on the node | wording only: **the ACE's**, but it words a crash |

**Probe of (a)'s reach.** With the update's declared reads joined to the prior for every move with an update, `tests/logical`, `tests/contract_examples` and `tests/guides` give 1724 passed and 2 failed, where the tree as it stands gives 1726 passed (14 expected failures each time). The two failures are the WP26 pins quoted in section 1: `test_rel_holds_the_facts_an_update_reads_only_for_an_action_whose_guard_reads_the_posterior` and `test_a_fact_the_update_reads_is_not_stale_where_the_guard_declares_only_the_prior`. Nothing else flips. The fishery's harvest has a posterior guard already, and the guide's tool library declares no update. The probe joins the reads only. The other half, the kit actuator writing the decision's values, is not probed; its reach is for the unit that builds it. Over `tests/functional`, `tests/physical` and `tests/closure` as well, the same two fail and nothing else (2597 passed, against 2599).

**Robustness.** (b) would win only if a move must never wait on its update's inputs. But a move that wrote none of its declared facts and still reads applied is the false settlement his ruling of 30 Dec 2026, 14:30 (4.4) rules out: *no write* is not a move's kind (C-B5.25). (c) would win only where the written value can be computed only at the authority, such as a counter the system of record increments. Such a value belongs to the system of record, not to a move's update. (d) would stand only if the crash and the unchecked write were accepted, and the 09:55 rule does not accept them.

## 4. The pick

**(a): a move's update always runs at the decision, over its declared reads, and actuation writes what it gave.** It is the only option that passes every criterion. It generalises the ACE's call of 30 Dec 2026, 16:23 from a posterior guard to every move with an update. It ends the second run, so the kit actuator no longer supplies behaviour the contract states (15:54). It also makes the crate relay's MUST unnecessary.

**Whose call.** Wording only would be the ACE's, and (d) is the only wording-only option. (a) widens C-B5.9's read set, and it changes decisions: the probes' malformed demand, wrong-shape week and outside change, admitted today, are refused or found stale under it. So it is his (R-15, as `WP35-decisions.md` 11:22 reads it: a change that moves a clause's meaning is his). The WP26 precedent does not make it the ACE's: that call added reads under a guard that already rested on them, while this one refuses moves that no guard reads. WP35-C8b's option (a) (11:22), which the ACE approved as changing no clause, already writes the engine's computed values on the node, so C-B5.14's sentence alone might be read as wording. It is the read set that makes (a) his.

## 5. Proposed text for him (R-15), applied in WP28-T2 by his ruling of 19:30

**C-P2.6** (C-P2, Version 0.9 to 0.10, after WP40-T4's application of T1's text). After "and its read of the prior is as before.", add:

> A move's update reads the facts it declares it reads (C-P1.9) from the prior, whether or not a guard reads the posterior. Where one of them cannot be determined the move is refused as cannot be determined, and where the update fails, with the failure's type, each naming the update (C-B5.9); where it gives a fact a value of the wrong shape, as not admissible (C-P1.13). A listing row computes no posterior and is unchanged (C-B5.4).

Test form, appended: "A move whose update reads a fact no guard reads: with that fact unreadable, refused as cannot be determined naming the update; with it malformed so that the update raises, refused as code failure; with the update giving a value of the wrong shape, not admissible; with the fact changed outside between check and actuation, stale."

**C-B5.9** (C-B5, Version 0.23 to 0.24, after WP40-T4's). After "the observed state through the named conditions (C-K2) as the prior state,", insert:

> with the facts the action's move update declares it reads (C-P1.9, C-P2.6),

**C-B5.14** (same Version). After "Nothing is written until the decision admits and the stale test holds.", insert:

> What is written is what the move's posterior gave at the decision (C-P2.6): actuation does not compute a move's update again.

Test form, appended: "An update stub counts its calls: one per admitted move, none at actuation."

Trace, appended to each: "his ruling on WP40-T5 (`notes/mission-3/games/trades/update-inputs.md`)". Revision lines: C-P2: "Revision 0.9 to 0.10 (<date>, his ruling on WP40-T5, <time>). C-P2.6 and its test form: a move's update reads its declared inputs from the prior, and a value it cannot give refuses the move." C-B5: "Revision 0.23 to 0.24 (<date>, his ruling on WP40-T5, <time>). C-B5.9 (the prior holds the update's reads) and C-B5.14 and its test form (actuation writes the decision's values)."

C-P1.9, C-P1.13, C-B1.2, C-B1.15 and C-K3.6 are unchanged: each already says its half. T2's proposed C-P1.11 sentence ("A move's update overwrites them in the posterior state its own check reads (C-P2.6) and, through its write, at each fact's authority (C-P1.2, C-B1.2).") reads the same under this text. If he rules for it, the two WP26 pins turn, `phi_reads` joins the update's reads for every move, and the kit actuator writes the decision's values. Both join the phase 4 list under item 22 below. The ACE's 19:00 row calls this C-P1.9's silence. C-P1.9 says what an update reads, and it stays as it is; when the update runs and what is written are C-P2.6's and C-B5's.

## 6. The base-defect line for candidate section 4, for the ACE to add

> 22. **A move's update runs again at actuation** (WP40-T5): the kit actuator recomputes a move's writes from the world's raw values through `GameDeclaration.writes`, outside the `ex.supplied` boundary. So where no guard reads the posterior, what it writes is a value no check computed and no shape check saw, and a malformed outside value raises `TypeError` in actuation instead of being refused. `records` leaves the update's reads out in the same case (`phi_reads`), which leaves a node write's values undetermined (WP36-E3b, E3b-G1).

This line stands whatever he rules. Under (a) the fix is the one section 5 names. Under any other ruling the second run must still move inside the boundary, with a typed outcome, under the 09:55 rule.

## 7. The level 2 games, meanwhile

- **A move whose update reads facts** (the crate relay's close; any game whose update reads a count, a pipeline or a holder) keeps a sensor over those facts and one posterior MUST, as the crate relay does. A sensor alone does not bring the reads to the decision (18:49). Nor does naming them in the action's Rel, WP36-E3b's workaround: that reaches the decision only in a game that declares a read, and never the stale test. The MUST is logged in the friction log as *said with effort*, pointing here.
- **Each such game keeps one named test** showing that a malformed outside value is refused, not raised. If he rules (a), the MUST becomes redundant: each test still passes with the MUST removed, and nothing below it is edited.
- **No game guards around the crash in its own update** (for example, by coercing a malformed value to zero). That would hide the defect this page records.
- **If he rules against (a),** the MUST stays, each level's README says why, and item 22 is fixed in phase 4 all the same.

## 8. Losing options and what would reopen them

- **(b), nothing written:** reopened if he prefers that a move never waits on its update's inputs, at the price of a move's state (C-B5.25).
- **(c), only at actuation:** reopened for a value that only the authority can compute, if a game is found whose update cannot run on observed facts.
- **(d), as today:** not reopened while the 09:55 rule stands.
