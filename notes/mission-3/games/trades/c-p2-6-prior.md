# T2: the observed prior and a move's own write (C-P2.6 against C-P1.11 and the glossary's *world model*)

| | |
|---|---|
| **Status** | WP40's D-4 page for one ambiguity of wording (unit T2; `work-packages/WP40-scope-of-work.md`, G5, D-4, R-6, defaults 7 and 8; `work-packages/WP40-decisions.md`, Fri 01 Jan 2027, 18:45 and 18:46, with the G2.1 review's evidence sent by PM15 at 18:51). A recommendation for the ACE. Its contract text words what the design already means and is the ACE's call; its glossary line changes no meaning but the glossary changes only by his word, so it goes to him beside T1's. Applied in WP40-T4 (section 3). Written on Fri 01 Jan 2027 from 18:48 (`TZ=America/New_York date`); the trace is `work-packages/WP40-T2-trace.md` |
| **Findings** | The guild's F-1 (WP40-G1.1) and the firm's level 1 note (WP40-G4.1): a bare game keeps no fact of its own that changes in play; the G1.1, G2.1 and G4.1 reviews of them |
| **Read at** | `dev` at `933cf6a6c`: C-P1 (Version 0.7), C-P2 (0.8) in `parts.md`; C-B1 (0.8) in `bindings.md`; C-B5 (0.22) in `adapter.md`; C-K2 (0.6) in `couplings.md`, all under `notes/mission-2/architecture/contracts/`; the glossary; `notes/mission-3/design/candidate.md`; `notes/mission-3/design/proposals/bare-game-actuator.md`; `MISSION-3-decisions.md`, 30 Dec 2026, 13:10, 13:33 and 13:34; `WP26-decisions.md`, 17:38 and 17:44, with `tests/contract_examples/stock_gauging.py` |
| **Ladder** | WP37's (amendments 5 and 6), as WP40 default 8 applies it. This is not a *cannot be said* finding: the designer's statement can be said at rung 0 (section 4). The ladder is used only to place the one alternative that would change behaviour |

## 1. The question

The design reads the state of play as changed by three updates, held apart and fused by a declared policy: an explicit move, a computed update (the forecast) and a measured update (an observation) (C-P1.9, C-P1.10). C-P1.11 says "a move's update and an observation's update overwrite the facts they touch", and the glossary's *world model* says "a move or an observation overwrites the facts it touches". Both read as if the game holds what a move writes. C-P2.6 makes a guard's prior "the observed state before the move". The guild wanted a guard to read who holds an issue after a claim, and the firm wanted a guard to read an item's assignee after an assignment. Both found that the write did not reach the next guard unless it was read back, and the firm wrote the assignee into the stage name instead. The reviews settled that this is not a contract limit (18:45, 18:46). They left two things open: whether the contracts deliberately keep no fact in the base, or leave that open, and what C-P1.11 and the glossary should say to match.

## 2. The reading, clause by clause

**Which reading holds.** The G2.1 reviewer reads the contracts as deliberate. The G4.1 reviewer reads C-P1.7 as letting a local store be a fact's authority, and so as leaving the question open. Both are right about what they cite, and together they give one answer: **a local store may be a kind's authority, but only as a system of record behind a domain adapter. A move's write reaches a later move's prior only as its authority is observed again.** The contracts are deliberate. C-P2.6 and C-B5.9 take the prior from observation, and C-B5.34 has each request read the sensors at its own index. C-B5.16 adds no fact a later guard reads: the only fact values it holds key a kept coupling answer, which an act neither reads nor keeps (C-B5.4). The ACE read these clauses the same way for WP26's estimator (`WP26-decisions.md`, 17:38), and he saw that reading on 31 Dec 2026 (`WP28-decisions.md`, 05:42 and 08:32):

| Clause | What it says about a move's write | What `spec/` does (at `933cf6a6c`) |
|---|---|---|
| C-P1.2 | Every kind names exactly one authority. A fact the game writes has an authority, which is not the base | Each kind is read through a bound sensor; a declaration names no store |
| C-P1.7 | The declaration assumes no local store. Its swap test replaces "a local store with a remote one", so a local store is one more adapter meeting C-B1 (C-B1.10: "a remote adapter passes the same tests as a local one"). This is the G4.1 reading, and it places the store outside the base | No local store is offered outside test support: `tests/support/world.py` (`EmulatedWorld`, `Sensor`, `Actuator`) is the only one, and `tests/contract_examples/dock_gate.py` binds it (lines 30, 118 to 135) |
| C-P1.9 | A move's update "reads the state of play, the move's parameters and the move's time". Its last sentences: "An update gives the state of play only; what a system of record holds stays as C-P1.2 and C-B1.2 say" | `spec/logical/components.py::_posterior` (lines 270 to 316) applies the update to the prior; `spec/logical/declarations.py::writes` (lines 767 to 800) gives the values a system of record applies |
| C-P1.11 | A move's update overwrites the facts it touches. The clause does not say in which state of play, or for how long. **This is the ambiguity** | The overwrite is in the move's posterior (`_posterior` returns `prior \| given`, line 316), and through the actuator in the world (`tests/support/world.py`, line 344) |
| C-P2.6 | The prior is "the observed state before the move"; the posterior is the move's update applied to the prior. A guard sees its own move's write only in the posterior | `prior = {k: r.value for (c, k), r in obs.items() if c == u.case}` (`components.py`, line 284; the move's case only, which is base defect 15) |
| C-K2.5 | An action names the move update it applies; the kinds that update writes lie in the stage's and step's write scope. A write is to a kind, and every kind has an authority (C-P1.2) | `Action.written`; the scope check in `components.py` (lines 498 to 503) |
| C-B1.2 | No write is unconditional: every write carries the tokens its check read. A write reaches a system of record, never the base | The kit actuator's `_stale` and `actuate` (`tests/support/world.py`, lines 294 to 348) |
| C-B1.12 | An observation enters the state of play only through the observation update, and overwrites the facts that update touches | `declarations.py::bearing` (lines 804 to 830), called once per resolution in `spec/logical/binding.py` (line 113) |
| C-B1.17 | An actuator is required where the game writes a kind or its checks read an observation, whose token it tests. A game that does neither may bind none, and the base then applies only the case's position and the index | Phase 4 (candidate section 4, items 1, 2 and 10) |
| C-B5.9 | The state check's first stage reads "the observed state through the named conditions (C-K2) as the prior state" | `binding.py` (lines 103 to 109) reads exactly the records `decl.records` names, from the sensors, at each resolution |
| C-B5.14 | The stale test reads "the case's position and each observation with the token it carried". A write is tested against its record's token, which only its authority holds | `_stale` compares the positions, the tokens and the index |
| C-B5.16 | The rig's working state is the case's position, the queued moves and their statuses, and the chains' heads, and it "grows only with" unsettled moves, spent identities, execute answers, kept coupling answers and the pool. The only fact values on it key a kept coupling answer (C-B5.4), which no act's check reads. **No move's write is on it** | `spec/functional/base.py::HeldState` (lines 305 to 319) holds σ, y, n, the spent identities and the queue, and nothing else |
| C-B5.34 | "Each request's observation still reads the sensors at its own index"; a reading takes the place only of its own sensor's earlier one. Where a state of play stands between indices (C-B5.3's listing, C-B1.16's signal), it carries readings, never a move's write | `binding.py` (lines 103 to 109) reads the sensors at every resolution; `spec/` carries no state of play between resolutions |

**What follows for a move's own write.** The move update is the explicit-move channel of the three. It is held in two places only: in the posterior its own check reads (C-P2.6), and in its authority through its write (C-B1.2). It has no standing of its own in a later move's state of play. A later move's prior receives it only as a measured update, when the authority is read again (C-B1.12). The declared fusion of C-P1.9 fuses sensors' readings. It never fuses a move's write with a reading, since between moves the write exists only in the world. The case's position and the index are the two things a move changes that the base does hold (C-B5.16, C-B1.17). This is why the firm could write its assignee into a stage name and could not write it into a fact.

Under this reading, gap (a) of the G4.1 review ("no state of play is kept apart from observation") is not a `spec/` gap. `HeldState` is C-B5.16's list, and `spec/` does what the contracts say. What the reviews did find is narrower. Keeping a written fact takes a local store as its authority, and the only local store is in test support. Section 6 says where that goes.

**Against his ruling of 30 Dec (13:10, 13:33, 13:34).** The estimator he asked to keep buildable is built under this reading (`tests/contract_examples/stock_gauging.py`): a declared `record` move writes the corrected posterior to its authority, and the next observation update carries it to the reading's time by the game's own law and then corrects it. So the last posterior is carried forward at its authority, not the measurement alone. The base does not keep a correction that no move records.

## 3. The smallest text (proposed, applied in WP40-T4)

*Applied in WP40-T4: C-P1.11 by the ACE's call of Fri 01 Jan 2027, 19:02, and the* world model *line by his ruling of 19:03 (option A).*

**C-P1.11** (C-P1, Version 0.7 to 0.8). Keep its first sentence, "A move's update and an observation's update overwrite the facts they touch and no other fact.", and add after it:

> A move's update overwrites them in the posterior state its own check reads (C-P2.6) and, through its write, at each fact's authority (C-P1.2, C-B1.2). An observation's update overwrites them in the state of play that later checks read as their prior. A later move's prior is read from observation at its own index (C-P2.6, C-B5.34), so it holds a move's write only as that fact's authority is observed again (C-B1.12).

Add to the test form:

> A move writes a fact, and a later move's guard reads that fact's prior: with the authority read back by a sensor, the guard reads the written value; with the record changed outside in between, the guard reads the outside value; the rig's working state gains no entry for the fact (C-B5.16).

Trace, appended: "the ACE's call, `WP40-decisions.md`, <time> (`notes/mission-3/games/trades/c-p2-6-prior.md`)". Revision line: "Revision 0.7 to 0.8 (<date>, the ACE's call on WP40-T2). C-P1.11 and its test form: where a move's write overwrites a fact, and that a later prior holds it only as observed."

**Glossary, *world model*.** Replace "A move or an observation overwrites the facts it touches;" with:

> A move overwrites the facts it touches for its own check and, through its actuation, in the world, and a later move sees that write only as the world is observed again; an observation overwrites the facts it touches in the state of play;

C-P2.6, C-B5.9, C-B5.16 and C-B5.34 are unchanged; each already says its half. In the glossary, *action* ("write (change the state of play)") and *move* ("applies it to the state of play") can be read as *world model* was. They stand, since a move's posterior is a state of play and the new line says where it holds, but they go to him beside it, so he reads the three together.

## 4. Whose call

**The contract text words what the design already means, so it is the ACE's call.** It changes no result for any game. No admitted or refused decision, no move state and no read set differs, because C-P2.6, C-B5.9, C-B5.14 and C-B5.16 already fix the behaviour and `spec/` already follows them (section 2). The test form's three lines describe what a binding like `dock_gate.py`'s already does. They are not run here; the unit that lands the text runs them. **The glossary line also changes no meaning, but the glossary changes only by his word** (candidate section 2, *Words and small readings*; WP40 G5). It goes to him beside T1's *rules* line, so that he reads the glossary once.

**The other way, a game-held write, would change what a base game does and would be his.** In that design the base would hold a fact a move writes and give it to the next guard with no read-back. On WP37's ladder it is rung 2. It would put a move's write into C-B5.16's working state, for later checks to read. It would reverse C-B1.17's first clause (no actuator needed for a kind the base holds). It would give C-B5.14 a fact with no token to test. It would make C-P1.2's "one authority" the base for such kinds, and C-P2.6's prior would become "observed, or held". It is not recommended. The need it meets is met at rung 0 (below), and it would bring back the synchronisation the mission's non-goals rule out (C-B5.15's trace), since a held copy and its world record could drift.

**Rung 0, the machinery as built.** A designer who wants a guard to read a fact a move wrote names a local store as that kind's authority, binds a sensor and an actuator over it, and the next guard reads the write back. The G1.1 reviewer's probe did this in about 12 lines (18:45). This is *said with effort*, not *cannot be said*.

**Against candidate section 2's simplest-game change.** That change is already text (C-B1.17, C-B5.16, C-B5.25 at C-B1 0.8 and C-B5 0.22, from G-5b). It covers a move that writes no kind: the base applies the case's position and the index with no receipt. It does not cover a written fact. It requires an actuator wherever a game writes a kind or reads an observation, so it sits on the side of this page's reading. A game-held write would undo its first clause. The proposed text needs nothing from the change, and the change needs nothing from the text.

## 5. The level 2 games, meanwhile

- **A fact a move writes and a later guard reads** (the guild's claimant and claim counts; the firm's assignee and load; the same shape in the other two games) is kept by naming a stand-in store as its authority and binding the kit's sensor and actuator over it, as `tests/contract_examples/dock_gate.py` does. Each such fact goes in the friction log as *said with effort*, with its lines counted, pointing here.
- **The cost at level 1 is one kit sensor per game, not one per fact:** a `Sensor` with no reads map reads every variable. The friction is R-13 (the stand-in lives only in `tests/support`), item (ii) and base defect 15, not R-11.
- **No stage name carries a fact.** The firm's one stage per person stays at level 1 as written. At level 2 the assignee becomes a fact with a stand-in authority, once base defect 15 (a guard reads the move's case only) is worked around or fixed. The stage then says where the work stands and nothing else.
- **No game builds a store into its own code for its guards to read.** That would be the game-held write by a side door, and it would hide the cost this page records.
- **The level DEPLOY.md files say that the stand-in comes from test support.** So a game outside the repository cannot bind it yet (R-13), as with the bare game's actuator before G-5b.

## 6. Two items outside the smallest text

**(i) A local store outside test support.** This is what remains of gap (a), restated. Under C-P1.7 a local store is a legitimate authority, and for a game with no outside tool it is the natural one. But `spec/` offers none: the only store is `tests/support/world.py`, which a rig outside the repository cannot import (R-13; the bare-game-actuator proposal's criterion 1). It is recommended for candidate section 4 in place of the note on gap (a), as a phase 4 input, not a base defect: *the base ships no local store a rig can bind as a kind's authority, with its sensor and actuator*. Whether the base ships one or the guide teaches one is phase 4's choice.

**(ii) An update whose reads no condition observes** (the G2.1 review, via PM15, 18:51). This is not in the same smallest text. It is named here as its own item. What happens today:

1. A move's update is computed at the decision over the prior (`components.py::_posterior`, always called for a write). But the prior holds the update's reads only where a guard reads the posterior: `declarations.py::phi_reads` (lines 577 to 586) adds the update's reads to K_phi only under a posterior guard, and `records` (lines 739 to 760) reads no more.
2. With no posterior guard, the update's reads are missing from the prior, so each fact the move writes is unknown in the posterior (lines 305 and 314). No guard reads those facts, so the move is admitted.
3. At actuation, the kit actuator runs the update a second time, on the world's raw values, not on any reading (`tests/support/world.py`, lines 330 and 331, through `declarations.py::writes`, line 796, which calls the game's code outside the `ex.supplied` boundary).
4. So C-P1.13's shape check never sees what is written, and a malformed outside value raises inside actuation instead of being refused.

C-P2.6 covers an empty update and is silent on an update whose reads are not observed. The contracts do mean the update to read the observed state: C-P1.9 says it reads the state of play, C-P2.6 applies it to the prior, and H17 says estimates use what the move will write. But closing the gap takes more than a sentence. C-B5.9's read set would have to include every update's reads. A rule is also needed for a move whose update cannot be computed: refused as cannot be determined, or actuated with nothing written. That is a choice the ACE should see on its own. **Recommended:** the kit actuator's second run and crash join the phase 4 base defects (test support, reached by every game that binds the kit's actuator). The contract silence gets its own small T unit, with the two options for the uncomputable update.

## 7. Losing options and what would reopen them

- **A game-held write (rung 2).** Reopened if a game needs a fact that no system of record can hold, not even a local store, and that the case's position cannot carry. Neither game has such a fact at level 2.
- **Leaving the wording as it is.** Reopened if he holds the glossary line fixed. The contract text would then stand alone, and the glossary would keep a line that a first-time designer reads the G1.1 way.
