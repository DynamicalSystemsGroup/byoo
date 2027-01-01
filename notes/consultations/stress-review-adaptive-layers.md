# Stress review of byoo's adaptive and response layers (outside consultant, non-binding)

*Record note. Commissioned by the ACE at the chief engineer's request. This is read-only advice from an outside consultant in resilience and safety engineering, read alongside control theory and institutional analysis. It is research only and adds no scope. Nothing in it is adopted unless the chief engineer decides it. Paths are relative to the repository root. The pages in flight are cited by the branch that holds them: WP36-T2 (`notes/mission-3/closure/trades/t2-incident-reporting.md`), WP37-A1 (`notes/mission-3/response-paths/a-prior-art.md`) and WP37-B1 (`notes/mission-3/response-paths/b-prior-art.md`). The one outside source cited by name is the public preprint "Protocols and Institutions" (Zargham and Ben-Meir, doi:10.5281/zenodo.15116452). Other materials were read for understanding and are put in general terms. I read the glossary, `MISSION-3.md`, the design README, `whole-design-review.md`, the contracts (`couplings.md` and `adapter.md` in full, the others by search), `sequencing.md` section 8, the closure README and its extended fishery, the examples record, the VSM report, the WP36 and WP37 scopes and decisions, and the three pages in flight. I ran nothing. "Absent" means I found no clause, and each time I say what would show me wrong.*

## 1. Summary verdict

**byoo's design can carry most of the chief engineer's layered model with the slots it already has. It does not yet show that it can, and four specific places would break under stress.**

- **What holds.** "The rules only refuse" (B1 §1, WP37-B1) is the right stance. The preprint frames institutions the same way: the control law is replaced by a restriction on admissible actions, and stability means persistence of function, not prevention of demise. Supervisory control (Ramadge and Wonham) is the matching theory. Fail-safe by refusal is already built in: an unknown fact never counts as false (C-K7.3), a guard that cannot be determined refuses a MUST (C-B5.9), and a restart never falls back to a default (C-B5.16).
- **What breaks.** The four places are these, ranked in section 2:
  1. The version boundary is undefined: what queued moves, pooled requests and replay meet when a version takes force (F1).
  2. Governance over the designer-and-custodian pair has no form. Nothing binds a version label to the content that runs (F2).
  3. A game-wide response, whether pause, degrade or wind-down, has no settled way to reach every case (F3).
  4. A ledger outage does not stop play, and there is no way for the designer to ask it to (F4).
- **The design choice that keeps the slot count low.** The response to a deviation is a player's move. A provisioned agent holding a standing grant is a player. So no "transition the base makes on its own" (B-k, B1 §4 (iii)) is needed, and I recommend against it. That one choice removes the largest candidate for a new slot. The glossary already says the custodian provisions agents.
- **Governance on the pair** is the layer with no owner among the units in flight. The smallest fit with no new slot is a game whose world model is the declaration and deployment state, with roles designer, custodian and governance. This is the VSM report's recursion option, used with existing slots. I would not trade it as a response slot.
- **The scopes in flight** cover the chief engineer's layers 2 and 4b well, and layers 1, 3 and 4c poorly. WP37's three levels (L1 the custodian's, L2 the game's behaviour, L3 release control) are not his four layers. Layer 3 and the wind-down half of layer 4c have no unit.

## 2. The layers, as slots

Status is covered, in part or missing. "His" means the change touches a contract's meaning or the glossary (R-15), so it is the chief engineer's.

| Layer | Carried today by | In flight adds | Status |
|---|---|---|---|
| **1. Adaptation inside the game** | Facts written by granted moves (the fishery's `quota` is a fact, `declaration.py`); guards and bounds (C-P2.5, C-K2.4); couplings (C-K7); improvement rules (C-P3.5); stages (C-K1.4) | A1 item 3(i): a setting is a fact, written by a granted action, held within bounds by admissibility. B1 B-d: a regime fact | **covered in part.** The channels exist. Nothing shows a bounded setting with a named writer, and persistence or hysteresis needs a fact someone writes (F5) |
| **2. Adaptation onto the game** | The glossary's *revision*, *rules of change*, *custodian*; the version in force recorded (C-P1.6, C-B3.3); "a declaration changes only with a new game version" (`sequencing.md` §8); the binding and rig (glossary) | A1 §1.2 and §9 name the practices. A2 will trade them | **in part.** No contract for a release, its boundary, or what waits across it (F1, F2) |
| **3. Governance on the pair** | The glossary's *governance*, *governance surface*, *adjudication*, *rules of change*, and "the record of revisions" (procedural legitimacy). No contract, no `spec/` symbol (VSM report, G1) | Nothing. The withdrawn amendment 3 was the only attempt | **missing** as a form; recoverable with existing slots (F2) |
| **4a. Nominal** | The envelope (glossary §7); metrics with ranges (C-P3.3); the assessment's `within` (Q4's seam); listing with reasons (C-B5.4) | T2 G-1: persistence counted in the rig (phase 5) | **covered**, except that the envelope is binary (F5) |
| **4b. Response paths** | Guards, couplings, improvement rules, stages, plays (B1 §1) | B1 candidates B-a to B-k; A1 kinds 1 to 6; T2's triage and escalation | **in part.** Refusal is strong. Making a recovery move depends on a player (F3, F6) |
| **4c. Shutdown and degradation** | A stage with limited grants (the fishery's `closed`); refusal on loss of a sensor; restart that never defaults | A1 kind 6 (settlement stage), B1 B-c and B-d | **in part** (section 5) |

### F1. The version boundary is undefined (high)

**Claim.** No contract says what a move queued or a request pooled under version v1 meets when v2 takes force, nor what a replay that crosses the boundary uses.

**Evidence.**
- C-P1.6 requires only that the version in force is recorded. C-B3.3 puts it on each entry.
- C-B5.14 defines the stale test as the case's position and the observation tokens still holding. The rules themselves are not in that test.
- `sequencing.md` §8 says only that a declaration changes with a new version.
- C-B5.16 treats a restart as "established from what the rig holds, or cannot be determined". A version change is a restart with different rules.
- The engine's application replays blocks to rebuild state (L-2, `whole-design-review.md` §1). I found no test or page where a replay crosses a version boundary. A1 lists "moves waiting at a change settled by a declared rule" as a best practice (A1 §9), so the gap is known but unclaimed.

**Would be shown wrong by** a clause or test that handles a queued move or a replay across versions. I did not read every clause.

**Slot.** No new slot.
- The smallest widening is one sentence in C-B5.14: the version in force is part of what the stale test asks to still hold. Queued moves then become stale at a boundary, a final state that already exists (C-B5.25).
- A second sentence in C-P1.6 says a version takes force at a recorded resolution index.
- Replay needs each range's declaration. That is physical, the engine application's, and Cosmos's upgrade handler is the prior art (A1 §1.2).
- A state mapping between versions is a *may*, declared with the new version, not a slot.

**Cost.** Two sentences with test forms, plus one F-run test (a replay across a boundary). Touches the meaning of C-B5.14 and C-P1.6, so it is his. Glossary unchanged.

### F2. Governance on the pair has no form, and a version label is not tied to content (high)

**Claim 1.** "The record of revisions" (glossary, *legitimacy*) is where procedural legitimacy of changes is proved, but no slot or contract holds it. The game's ledger records moves. A revision is not a move in the game.

**Claim 2.** The version is "a name and a comparable version" (C-P1.6). Nothing binds that label to the content that was adopted or to what the custodian runs. In a dispute between designer and custodian ("that is not what I released"), the evidence (chain, logs, anchor) is the custodian's (VSM report G4; H1, the anchor, stays optional).

**Would be shown wrong by** a bundle field or clause carrying a digest of the declaration and binding in force.

**Slot for claim 1 (recommended).** Do not add a slot. Add an example that uses the existing five.
- The world model holds the declaration and the deployment's status. The rules are the rules of change, as stages: proposed, adopted, in force.
- The roles are designer, custodian and governance. Grants by stage give the separation of duties: the designer proposes, governance adopts, the custodian enacts.
- The actuator is the custodian's deployment, and its receipt settles the move. An unknown receipt is a deployment that did not confirm, which the design already handles (C-B5.16, C-B5.27).
- A delay or timelock is a guard over a clock reading (time enters only as a reading, B1 §1).
- The ledger is the record of revisions. That is the VSM report's recursion option (G1 (b)) used with no new contract. A glossary sentence "a game may be another game's fieldsite" would cost one line.

The chain ends honestly. Whoever changes the release game's own rules is governance, outside byoo.

**Slot for claim 2.** One *may* field: a digest of the declaration and binding beside the version, on the bundle (C-B3.3, C-P1.6). It serves the glossary's *verification* ("as adopted and runs as written").

**Cost.** One example game of about the fishery's size and a test that plays a proposal through to a receipt. One bundle field. The field touches C-B3's schema version and C-P1.6, so it is his. The example needs no ruling.

### F3. A game-wide response has no settled way to reach every case (high)

**Claim.** A1 kind 1 asks whether one move can set a fact that every case's guard reads, and leaves it to A2. Today writes are scoped to the move's case (C-K2.7). In the extended fishery, `close_season` is per case, granted to the warden at `open` (`declaration.py`). A whole-game pause, degrade or wind-down is therefore one move per case, or a guard on a fact that a single move cannot set.

**Would be shown wrong by** a declared case-less or game-scope kind that one granted action writes.

**Slot.** There are three routes. The first two need no widening.
1. A sensor supplies the switch. The game-wide fact is a reading with a labelled source (governance's or the custodian's), so every case reads it as an observed kind. This is the existing hookup, and the loop closes through the world, as the glossary's *outcome* does. The custodian posture ("running, reduced, draining") is one such reading.
2. A provisioned agent holds a grant and moves each case to the safe stage. This costs one move per case and is ledgered and visible, but it is slow at scale.
3. A declared game-scope kind, *may*, widening C-K2.7's write scope. Only if neither route serves a scenario below.

Recommend A2 settle this first, because kinds 1, 2 and 6 of A1 all depend on it.

**Cost.** Routes 1 and 2 need one F-run test each and a paragraph in the guide. Route 3 touches C-K2.7 and C-P1, so it is his.

### F4. A ledger outage does not stop play (medium-high)

**Claim.** C-B5.18 says the result carries the move's state "even where the log then fails", beside a cannot-be-determined log outcome. C-B3.13 makes a retry safe. So a full game whose pipeline is down keeps applying moves and actuating the world without the record that is its procedural legitimacy. No clause lets a game, or its custodian's binding, say "no record, no write". C-B5.24's handler is about guards, not the log.

**Would be shown wrong by** a binding option that refuses writes while the append is unknown.

**Slot.** The custodian's bounds around the ledger slot, not a new slot. A binding-level declaration "a write needs a known append" is a *may*, and the default is today's behaviour. A chain gap shows at the next link (C-B3.9). A lost last entry shows only against an anchor (Q7).

**Cost.** One clause, one test, in C-B5.18 or C-B3.13. It touches the meaning of C-B5.18, so it is his. The organisation decides whether to stop the process instead, which is an L1 act outside byoo.

### F5. The envelope is binary, with no band inside it (medium-high)

**Claim.** An acceptable range has two outcomes, in or out (glossary *envelope*; C-P3.3). Graded alerting with responses set in advance, and a boundary band inside the limit where detection is built in, have no home in the contract. The safe form is a response at the inner edge, before the limit is crossed. B1 finds the same: a guard fires at the range's edge, a margin is "a second, tighter range on a derived kind", and there is no hysteresis without a recorded fact (B1 §2.1). C-K2.9 already says strictness by state is "one condition per level over a derived kind". C-K4.8 and open point 9 (whether a gate may read an acceptable range) are his and open.

**Would be shown wrong by** an example in which an inner range gates an action and a response follows it.

**Slot.** Existing first: a second metric or derived kind with a tighter range, and one condition per grade. The wider option is *ordered named ranges per metric*, widening C-P3.3. I would take it only if two or more scenarios below force it, because it touches C-P3.3, the assessment reply and the reporting. A nested limit with a different owner (an outer limit governance sets, an inner one the designer declares) is the same widening with an owner label. The organisation sets the outer limit. byoo only needs to let it be declared, so that crossing it is recorded and reportable upward.

**Cost.** The pattern costs a fishery example with an amber metric. The widening costs a contract change, his. Open point 9 is his either way.

### F6. The response is a player's move, and the same fault can remove it (medium-high)

**Claim.** In the extended fishery `restock` carries MUST guards `stock_sighted` and `room_to_grow` (`declaration.py`). A sensor that cannot be read makes `stock_sighted` unknown. `harvest` is refused, which is right, but `restock`, the recovery move, is refused by the same unknown (C-B5.9). The fault that calls for recovery withdraws it. B1 notes that nothing makes a recovery move (§1).

**Would be shown wrong by** a restock path that does not depend on the failed sensor, or a handler that holds it for a person (C-B5.24).

**Slot.** The rules, and a pattern. Recovery actions take guards that differ from the hazard's: a SHOULD, a different sensor, or a hold for a person through the binding's handler. The provisioned agent (F3 route 2) is the mover. Nothing in the base changes.

**Cost.** One F-run scenario with a planted sensor fault. Not his.

### F7. The designer's bad release has no fast-path form, and the closed stage is terminal (medium)

**Claim.** Recovery from a bad release needs a fallback version held ready and a switch (Simplex, A1 §2), or a rollback. byoo today has the custodian "put the adopted version into use" and nothing about *fast*. Separately, the extended fishery's `closed` stage is terminal. `open_season` is granted only where there is no case yet (`at=(None,)`), and `close_season` only at `open`. The example's halt is a one-way wind-down, not a pause.

**Would be shown wrong by** an action at `closed` that reopens or settles.

**Slot.** Rules of change in the release game (F2): a fast-path stage with narrow scope, a declared expiry and a boundary index. A returned version is F1's boundary again. In the fishery example, add a resume action and a settlement action so the example does not teach that a halt is final.

**Cost.** Example text, within F2's example. Not his.

### F8. A sensor named by its own source proves nothing (medium; already known)

**Claim.** A source is a label any sensor may carry (examples record, F4: "wrong"). Spoofing resistance rests on the custodian binding and securing sensors (glossary *reading*). Under F3 route 1 a governance or custodian reading is a powerful input. Its source is a label, so the custodian's binding is what carries the trust.

**Slot.** The hookups and the custodian's bounds. Say so in the release game's guide.

**Cost.** A paragraph. No contract.

### F9. The guarantee for update moves is not held by `spec/` today (medium; in flight)

**Claim.** `spec/`'s estimate ignores a move's update (E1a-G1, T1's G-3 flip, H17), so a directional rule admits an update move that raises the potential. Separately, the batch-only guarantee no longer reaches any write on the engine (H15). Both are exactly what an adversarial player at an envelope's edge would use. Both are correctly recorded and waiting on his rulings.

**Slot.** Improvement rules and the estimate. No new slot.

**Cost.** Already in the packet. My only addition is that the stress scenarios in section 3 depend on these rulings.

## 3. Stress scenarios

Each is on the extended fishery (`notes/mission-3/closure/fishery/declaration.py`) unless stated.

1. **A gauge fails during a stock collapse.** *Today:* the stock gauges return nothing, so `stock_sighted` is cannot be determined. `harvest` is refused as cannot be determined, which is correct fail-safe. `restock` is refused too (F6). The warden's `close_season` still works, because it has no such guard. *Breaks:* recovery is withdrawn with the hazard, and the halt is terminal (F7). *Carried by:* the rules (guards on recovery differ from the hazard's) and the roles (a provisioned agent). No slot widens.

2. **A quota change must take force while harvests are queued.** *Today:* if `quota` is a fact, a granted `set_quota` move changes it within a bound held by admissibility (A1 kind 3 (i)). Queued harvests become stale if the facts they read changed (C-B5.14, C-B5.25). This is sound. If the quota is in the declaration, it is a new version. *Breaks:* there is no rule for queued moves across a version (F1). *Carried by:* C-B5.14 and C-P1.6, widened by one sentence each.

3. **A custodian outage in mid-season.** *Today:* the ledger pipeline is unreachable, so moves continue with a cannot-be-determined log outcome (C-B5.18). Actuations with no receipt stay queued with unknown status and no timeout (C-B5.16). A guard reading the status can refuse later moves on that case. *Breaks:* unrecorded play (F4); cases stuck on an unknown receipt, with no clause saying the custodian may settle it by a receipt obtained from the system of record. *Carried by:* the custodian's bounds (binding option for F4) and the hookup contract. The reconciliation is the custodian's act.

4. **A designer's bad release.** *Today:* governance adopts, the custodian puts it into use, and the ledger records each entry's version. Rolling back is another version. *Breaks:* what the boundary does to queued moves and to replay (F1); no fast path or fallback form (F7). *Carried by:* the release game (F2) and F1's clauses.

5. **A governance dispute over the pair.** *Today:* "adjudication" is named, with no record form. The ledger holds the version label. *Breaks:* the label is not tied to content, and the evidence is the custodian's (F2). *Carried by:* the release game's ledger and the digest field.

6. **An adversarial player at an envelope's edge.** *Today:* quota is guarded on the posterior (`under_quota`), so splitting a haul into many small ones still accumulates. `stock_guard` is directional. *Breaks:* update moves are estimated at zero change, so a directional rule admits a raising move (F9); the fourth form's bound weakens under the null (H15). A skipper with two identities is out of scope for a permissioned game (C-P5.2). *Carried by:* improvement rules, awaiting his H17 and H15.

7. **A game-wide emergency pause while skippers are mid-haul.** *Today:* one `close_season` per case (F3). *Breaks:* the delay and the scale. *Carried by:* route 1 (a labelled reading) or route 2 (an agent's moves).

8. **Cascading degradation.** A gauge fails (1), the custodian's ledger pipeline goes down (3), and a receipt never arrives. *Today:* each fails safe on its own. Together, harvests are refused, restock is refused, writes continue unrecorded, and cases sit on unknown receipts. Nothing names the whole as a degraded state. *Breaks:* F4, F6, F3 in combination; no declared reduced-service state for CA/CP or players to see. *Carried by:* a custodian-posture reading (F3 route 1) that guards and the listing read, with a stage for reduced service.

## 4. Consolidated scope review

**Mapping.** WP37's L1, L2 and L3 are the custodian's, the game's behaviour and release control. The chief engineer's four layers are different. WP37 L2 is layer 4b. WP37 L3 is layer 2. L1 is a party, not a layer. Layers 1, 3 and 4c do not map onto a level.

**Overlaps.**
- T2's triage stage, WP37-B1's "a stage for recovery" (B-c) and "plays with a role" (B-e) are one mechanism, a stage granted to a role. They should be traded once.
- T2's G-1 (an exit that lasts, counted in the rig) and B1's persistence and hysteresis (B-d, B-j, B-k) are one hole: how a detection becomes something the rules can read. The route with no new slot is the rig's detector delivering a labelled reading. That needs a ruling on the seam (question 5).
- T2's escalation is an actuation with a receipt. A1's "who may do it" answers would use the same actuation. The release game is the recipient for both.

**Uncovered.**
- **Layer 3.** No unit owns it. Amendment 3, which named the envelope pattern, was withdrawn, and I agree with the ACE's decision not to add scope. The cost is that layer 3 must be answered inside A2, B2 and S as "the release game", or left as a named gap.
- **Layer 4c wind-down.** A1 kind 6 (settlement) and B1 degraded modes cover the states. Nothing covers quiescence (settle all unknown receipts, stop admitting, close the ledger with an anchor) (section 5).
- **Learn.** T2 marks "learn" (revision, problem management) for WP37, and WP37 treats it only as revision under L3.
- **L1, the custodian's.** A1 and B1 list the custodian's practices, but nobody trades what the base affords at its boundary (custodian posture, settling an unknown receipt, ledger-required). Those are F3, F4 and scenario 3.

**Accretion risk.**
- A2 weighs six kinds across three options each, and B2 eleven candidates. Amendment 1 asks for drop-in slot forms. Left alone, a "response slot" shaped on the Cosmos circuit module will win on fidelity. It is a guard on a switch fact plus a grant to a role, which the design already has (A1 §1.3's own "takes" says so).
- My recommendation is to run amendment 2's coverage table first, and trade only the cells marked "not buildable" from the existing slots. That is a sequencing change inside the scope, not new scope.
- T2 and WP37 together propose about five new glossary words: *incident*, grades, safe state, degraded mode, response. Each should enter only if a clause needs it. A degraded mode is a stage.

**Sequencing risk.** F1 and F2 (the WP37 runs) wait on E2's couplings. The scenarios that matter for layers 2, 3 and 4c are E3's and E4's (sensor loss, receipt loss, ledger down). I recommend the F runs add these as test variants, not units.

**Recommended order of the findings (rank, cost, contract or glossary):**

| Rank | Finding | Cost | Touches his? |
|---|---|---|---|
| 1 | F1 version boundary | 2 sentences, 1 test | yes (C-B5.14, C-P1.6) |
| 2 | F2 release game and digest | 1 example, 1 field | digest yes; example no |
| 3 | F3 game-wide reach | 2 tests, 1 paragraph | only if route 3 |
| 4 | F4 ledger required | 1 clause, 1 test | yes (C-B5.18) |
| 5 | F6 recovery guards differ | 1 test | no |
| 6 | F5 band inside the envelope | pattern, or a widening | widening yes; open point 9 yes |
| 7 | F7, F8, F9 | examples, a paragraph | F9 already his |

## 5. Graceful shutdown and degradation

**A safe state defined in advance.** Expressible today as a stage whose grants allow only safe actions, declared in the rules (C-K1.4, C-P2.1). Entry is by a granted move, which a provisioned agent can make. *Belongs to:* layer 4c, in the rules and roles. *Missing:* the game-wide reach (F3) and an example whose safe state is not terminal (F7).

**Reduced service rather than a stop.** Expressible today as a stage or a regime fact that guards read, with reasons shown in the listing (C-B5.4). Failures already degrade by refusal: the moves that depend on a lost hookup are exactly the ones withdrawn (B1 §2.5). *Belongs to:* layer 4b and 4c together, in the rules. *Missing:* a declared name for the reduced state that reporting can read. Under route 1 the custodian's posture is a labelled reading, so players, guards and CA/CP all see it. That costs nothing in the base.

**An orderly wind-down.** A sequence:
1. Stop admitting writes, by the safe-state stage or a posture reading.
2. Let receipts arrive. They are signals and settle regardless of stage (C-B5.27).
3. Reach quiescence. A read of the rig's state shows no queued move and no unknown status (C-B5.5, C-B5.16).
4. Settle any case still unknown. The custodian reconciles against the system of record and delivers a receipt. The clause need only say this is allowed.
5. Enter a last closing entry, and hand its hash to a holder other than the custodian. The ledger's last entry is provable only against an anchor (the tender example, Q7), and the anchor is optional today (H1).

*Belongs to:* the game (1 to 3), the custodian (4), governance's choice of anchor holder (5).

**The boundary.** The organisation owns the decision to shut down, the notice to stakeholders and regulators, the settlement with outside parties, the archive and retention, and the outer limits. byoo should afford: the state machine (stages), the record (ledger and export, closing entry, anchor), and the read of quiescence. It should not afford the decision.

**What I recommend against.** A transition the base makes on a condition (B-k). It would change the meaning of *move* and add a sixth kind of act (LB13, C-B5.1). The provisioned agent does the same work inside the existing design, with a principal, an identity and a ledger entry. The condition is that the custodian's provisioning and the agent's liveness are named as the custodian's duty in the guide.

## 6. Questions for the chief engineer

1. **Governance on the pair.** How should byoo answer "governance operates on the designer and custodian together"?
   - (a) Leave it to the organisation, and say so in the glossary with the seam named.
   - (b) Show it as an example game over the declaration and deployment, with the custodian as an actuator, and no new contract. This is my recommendation.
   - (c) Add a declared contract for revisions.

2. **Who moves when nobody does.** When a response is needed and no player has moved:
   - (a) A provisioned agent with a standing grant is a player, and makes the move. This is my recommendation.
   - (b) The base makes the transition itself (a new kind of act and a new word).

3. **A version taking force.** Queued moves and pooled requests at the boundary:
   - (a) Become stale (the smallest change).
   - (b) Settle under the version that admitted them.
   - (c) The designer declares it per release.

   And should the version carry a digest of what was adopted (yes or no)?

4. **A ledger that cannot record.**
   - (a) Play on unrecorded, as today, and the custodian stops it if needed.
   - (b) A binding option refuses writes while the append is unknown, *may*.
   - (c) Every full game refuses.

5. **A detector feeding the game.** May the rig's continuous analysis deliver its finding back into the game as a labelled reading, given the seam's intent (the picture reaches no check)?
   - (a) No, the seam is absolute. Persistence-based responses then need a player to write the fact.
   - (b) Yes, as a hookup the designer chooses to wire.

6. **A band inside the envelope.**
   - (a) A pattern only (a second metric), with open point 9 decided separately.
   - (b) Widen acceptable ranges to ordered named ranges with an owner label.

Files I read that matter most: `docs/vocabulary/glossary.md`, `notes/mission-2/architecture/contracts/adapter.md`, `notes/mission-2/architecture/contracts/couplings.md`, `notes/mission-3/closure/fishery/declaration.py`, `notes/mission-3/design/whole-design-review.md`, `notes/consultations/vsm-byoo-substrate.md`, `work-packages/WP37-scope-of-work.md`, `work-packages/WP37-decisions.md`.