# Proposal: the bare game's actuator

| | |
|---|---|
| **Status** | WP28 unit G-5b, the ACE's trade of G-5's finding (`work-packages/WP28-decisions.md`, 12:24). A recommendation for the ACE's call, with proposed clause text for his sight. No dependency is added and no contract or `spec/` file is edited. G-5's page (`docs/guides/simple-game.md` on branch `WP28-G5`) stays as written until the pick lands. |
| **Commit read** | `02140f787` on `dev`, 01 Jan 2027, and G-5's game at `WP28-G5:docs/guides/tool_library.py`. C-B1 (Version 0.7) in `notes/mission-2/architecture/contracts/bindings.md`; C-B5 (Version 0.18) in `adapter.md`; C-K2 (Version 0.6) in `couplings.md`; C-P6 (Version 0.1) in `parts.md`. |
| **Level** | Logical, with the `spec/` change named because it is what the options differ in. |

## Question

A game that acts on nothing outside itself, such as G-5's tool library, must today bind an actuator: `spec/logical/binding.py::bind` takes `actuators` as a required argument and reads `actuators.actuate`, and `spec/logical/components.py::board` binds it to the actuate block, which `spec/functional/byoo.py` lists as a bound block with no null filling. `spec/` holds no actuator of its own, so the tool library binds test support's `Actuator` over an empty `EmulatedWorld` and imports `support.world` to do it. Should an actuator be required only where the game writes a kind, should the base ship a default, should the present form stay, or is there another form?

- **Serves.** The glossary's game profile: a game **must** have a world model and rules, **should** have roles, metrics, a ledger and playbooks, and **may** have couplings; a *bare game* has only the two it must have, and a hookup is in no profile. Mission R-2 (one binding, no mode; emulated hookups only under test support and the examples), R-4 (the bare game; only an ill-formed game refused, naming the slot and the fault), R-12 (no dependency, a small core) and R-14 (legibility, the guides' code run as tests).
- **Clauses.** C-B1's Interface ("a game may hold any number of adapters and one world model") and Refusals ("a kind with no adapter that affords it", at assembly); C-B1.14 (the adapter "invents no receipt"); C-B5.12 (a write's affordance is held in the process and in the adapter); C-B5.14 (the stale test reads the case's position); C-B5.16 (the position "changes only at an actuation, never at a refusal"); C-B5.25 and its table; C-K2.5 ("a stage or step with no declaration may write nothing"); C-P6.1, the form of an empty slot ("a game with no playbook runs as one with an empty playbook").

## Sources

- The game: `WP28-G5:docs/guides/tool_library.py::rig`, which binds `Actuator(game(), EmulatedWorld({}))`; its page's skip list says the code "still hands the base an actuator that does nothing, because the base asks for one today".
- Symbols, as merged: `spec/logical/binding.py::bind`, `spec/logical/components.py::board` (which already refuses a ledger pipeline bound to a game with no ledger, the one binding refused for having nothing to run), `spec/functional/byoo.py` (`_BLOCKS`, the actuate row), `spec/functional/base.py::declared_change`, `spec/functional/base.py::actuation_state`, `spec/functional/base.py::settled`, `spec/functional/base.py::TRANSITIONS`, `spec/logical/declarations.py::Action.written`, and `tests/support/world.py::Actuator` (`_stale`, `actuate`).
- The design record's form and its closest study: `notes/mission-3/design/trade-studies/actuator.md` (S9), whose pick (own code, the held state in `HeldState`) this proposal keeps.
- No tool is a candidate: the question is where the base's own code draws a line, and no package was read or run.

**What the actuate filling does today for a game with no hookup.** `Actuator.actuate` applies the disturbance to the empty world, then, for an admitted move: `declared_change` counts the case's position (`σ`) and the index `y` as changes, so a borrow "has a write" and is queued (`settled`); `_stale` compares the move's read positions with `held.sigma` and its read index with `held.y`; and `actuation_state` settles it by the event "the receipt is done", drawn from the disturbance's disposition, `"receipt"` by default. Two things follow. The stale test on the position is the base's logic (it reads working state, not a system of record), yet `spec/` offers it to no rig: it is written out in test support and kept private in two functional examples (`spec/functional/examples/letters.py`, `eligibility.py`). And the bare game's move is applied by a receipt no actuator sent, which C-B1.14 forbids an adapter to invent.

## Alternatives

| Id | Option | Concretely | Pros | Cons |
|---|---|---|---|---|
| A | **An actuator only where the game writes a kind** (the brief's (a)) | `bind` and `board` take `actuators=None`. A game whose write scopes name no kind (C-K2.5) and whose checks read no observation binds none, and `board` binds the base's own actuate: the stale test on position and index, moved from test support into `spec/`, and the move applied with no receipt. A game that writes a kind or reads an observation and binds none is refused at assembly naming the actuate slot; the token half of the stale test (C-B5.14) stays the actuator's | The bare game binds only what it has; no test support imported; C-B1's refusal of a kind with no adapter made explicit for actuate; the base's stale test on the position becomes specification, not test support; one path for a positions-only move | Three clauses change in wording or form (C-B1.17 added, C-B5.16, C-B5.25's table); about 40 lines into `spec/`; a game that reads observations and writes no kind still binds an actuator for the token half of the stale test |
| B | **The base ships a no-op actuator as the default binding** (the brief's (b)) | `bind(..., actuators=NoActuator())`: a class in the base with the same stale test on position and index, which writes nothing and settles every move as done | Smallest change (about 20 lines, one default argument); no contract text needed for the bare game; a game that writes no kind is unaffected whether it binds one or not | A game that writes a kind and forgets its actuator assembles and runs, its writes applied and never sent: a done receipt invented (C-B1.14) and a write afforded with no adapter (C-B5.12), found late or never. Guarding it by a run-time error in the default is A moved from assembly to run time. A stand-in for a hookup in the base sits close to R-2's line |
| C | **As today, documented** (the brief's (c)) | G-5's page as it stands: the bare game binds test support's `Actuator` over an empty `EmulatedWorld`, and the page says why | No code, no clause; the guide is already written and tested | The game imports test support, which a game outside the repository cannot (R-13; test support is not part of the specification, `binding.py`'s docstring); every designer of a bare game writes or copies an actuator with the base's stale test in it; the move is applied by a receipt nothing sent (C-B1.14); the page carries two terms (an emulated world, an actuator) a bare game has no use for |
| D | **Actuators as a collection, one per system of record** (found here) | `actuators` becomes an iterable, as `sensors` already is; each kind written names its authority (C-P1.2) and its write goes to that authority's actuator; the empty collection is a game with no hookup; the base keeps the stale test on position and index | The bare game passes `[]` for both hookups, the same form; matches C-B1's one adapter per system of record and C-B5.15's per-write status across several systems of record directly; includes A's assembly refusal as C-B1 already states it | `spec/` declares no authority per kind today: a new declaration, a dispatch and C-B5.15's combination of statuses (about 120 lines); every binding that passes one actuator changes its call; it solves a second problem (several systems of record) that no game has asked for yet |

Read and not weighed: **the custodian carries the actuator** (`Custodian(identify, pipeline, actuator=None)`: the custodian owns the hookups, but the meaning is A's with the argument moved, so it is A's physical variant and left to phase 4); **a no-op actuator in the base, bound by name** (B with no default: it avoids B's silent default but binds a stand-in, so criterion 2's bareness fails and, until `actuation_state` changes, the invented receipt stays; dominated by A); **a declared profile flag for "no hookups"** (a declaration the write scopes already imply, and a flag of the kind R-2 rules out; not an option).

## Criteria and weights

| Id | Criterion | Traces to | Weight |
|---|---|---|---|
| 1 | One binding, no stand-in: the bare game imports nothing from test support, and nothing in the base fakes a hookup or invents a receipt | R-2; C-B1.14; R-13 | 0.25 |
| 2 | The bare game is bare: it assembles from its two slots with no hookup bound, and a game that writes a kind with no actuator is refused at assembly naming the slot | R-4; the glossary's game profile; C-B1's Refusals; C-P6.1's form | 0.25 |
| 3 | Fit with the clauses on writes and the move: an adapter per system of record, a write afforded in two places, the stale test on the position, the move table | C-B1's Interface; C-B5.12; C-B5.14; C-B5.15; C-B5.16; C-B5.25 | 0.20 |
| 4 | A small core: no dependency and fewest lines added to `spec/` | R-12 | 0.15 |
| 5 | Legibility: the designer's page reads with no term the game does not use | R-14; his standard of 11:55 (easy to design simple games) | 0.15 |

The weights sum to 1.00.

## Scores

Scale 1 (poor) to 5 (good). Totals are weighted means (maximum 5).

| | A | B | C | D |
|---|---|---|---|---|
| 1 | 5: the tool library drops `support.world`; the base's actuate asks no system of record and settles with no receipt | 3: no test support imported, but the default stands in for a hookup and, in a game that writes a kind, returns a done receipt for a write never sent (C-B1.14) | 1: the game imports test support, which does not resolve outside the repository (R-13), and its move is applied by the disturbance's default `"receipt"`, a receipt nothing sent | 5: as A, with `[]` |
| 2 | 5: the bare game binds identity alone beside its declarations; a write of a kind with no actuator is refused naming the actuate slot at assembly | 3: the bare game assembles, but so does a game that writes a kind with no actuator: an ill-formed game not refused (R-4) | 2: the bare game assembles only with a stand-in world and actuator bound, so its binding is not bare | 5: as A; the refusal names the kind with no actuator, as C-B1's Refusals word it |
| 3 | 4: C-B1's refusal and C-B5.12's two places hold; the stale test on the position becomes the base's (its token half stays the actuator's). Not 5: several systems of record still meet one actuator, which the custodian composes (C-B5.15 holds inside it) | 2: C-B1's assembly refusal of a kind with no adapter is hidden by the default, and C-B5.12's adapter half is met by a stand-in | 3: no clause is broken in form, but `spec/` is stricter than C-B1 (an actuator for a game that writes no kind) and its move table is reached by an invented receipt | 5: one actuator per system of record (C-B1), each write's status its own (C-B5.15), the stale test in the base |
| 4 | 4: about 40 lines: the base's actuate (about 20, of which the stale test moves from test support), the declaration's test (about 4), `board`'s two refusals (about 6), `bind`'s optional argument (about 4), one row of the move table and the event (about 4) | 5: about 20 lines, one class and a default | 5: none | 2: about 120 lines: an authority per kind in the declarations, a dispatch, the combination of statuses, and the iterable in `bind` |
| 5 | 5: the page drops the import, the empty world and the stand-in, and its skip list loses the parenthesis | 4: the page drops the stand-in, but a reader meets an actuator that does nothing yet moves the case | 2: the page explains an emulated world that holds nothing and an actuator that does nothing | 4: the page passes `[]` twice, the same form; a game that writes meets authorities and dispatch |
| **Total** | **4.65** | **3.25** | **2.40** | **4.40** |

## Robustness

Method (rerunnable; the script is in scratch and not kept). Seed 4, with the standard library's `random.Random(seed)` for both draw sets, as WP28's studies use it. Single-weight sweeps: each weight x runs across 0 to 1, the other four scaled in proportion, w_j (1 - x) / (1 - w_k), and each crossing at which the leader changes is found in closed form from the totals, which are linear in x. Random weights: a fresh `random.Random(4)`; for each of 20,000 draws, `expovariate(1.0)` once per criterion in table order, normalised. Cell shifts: a fresh `random.Random(4)`; for each of 20,000 draws, for each option in table order, for each criterion in table order, `choice((-1, 0, 1))` added and clamped to 1 to 5. Ties share a draw.

A leads D by 0.25 at the base weights (4.65 against 4.40); B is third at 3.25 and C last at 2.40.

| Criterion (base) | Flip point of the leader (A) |
|---|---|
| 1 (0.25) | none in 0 to 1 (at 1, A and D tie at 5) |
| 2 (0.25) | none in 0 to 1 (at 1, A and D tie at 5) |
| 3 (0.20) | above 0.360, D leads |
| 4 (0.15) | below 0.029, D leads; above 0.646, B leads |
| 5 (0.15) | none in 0 to 1 |

- **Random weights** (20,000 draws, seed 4): A 81.7%, B 1.7%, C 0.1%, D 16.5%.
- **Cell shifts** (20,000 draws, seed 4): A 75.7%, B 0.0%, C 0.0%, D 24.3%.
- **Counts.** In the weight draws A took 16,348, B 347, C 14 and D 3,291; in the cell draws A took 15,135.83, B 9.33 and D 4,854.83.
- **One cell ties, none flips.** A's criterion 1 or 2 from 5 to 4 gives A 4.40 against D's 4.40; A's criterion 3 from 4 to 3 leaves A at 4.45. D's criterion 4 from 2 to 3 gives D 4.55, still below.
- **What the flips say.** D leads only where the fit with several systems of record weighs 1.8 times its base, or where the core's size weighs almost nothing. B leads only where the core's size weighs 4.3 times its base: the 20 lines saved against a game that writes a kind and is never refused.

## Recommendation

**A: an actuator is required exactly where the game writes a kind or its checks read an observation; a game that does neither may bind none, and the base then applies its moves itself, each once it passes the stale test on the case's position and the index, with no receipt.** A game that writes a kind or whose checks read an observation, and binds no actuator, is refused at assembly naming the actuate slot: the token half of C-B5.14's stale test is the actuator's, so a game that reads observations binds one even where it writes no kind. An actuator bound to a game that needs none is not refused, so no existing binding changes.

**A against D.** D is A with the actuator split per system of record; it shares A's cells on criteria 1 and 2 and leads on criterion 3 by the one point A concedes, C-B5.15's several systems of record. It costs three times A's lines for a case no game has asked for, and A does not close it off: D is A with an iterable where A has an optional object. **A against B.** B is lighter by about 20 lines and lets an ill-formed game run: the margin is criterion 2's refusal and criterion 1's invented receipt. **C** is the present form; its one strength, no change, is the cost counted in criteria 1, 2 and 5.

### Findings

1. **The base's stale test on the position is offered to no rig** (a spec gap, closed by A). C-B5.14's test reads "the case's position and each observation with the token it carried"; `spec/` holds the position's half only inside `tests/support/world.py::Actuator._stale` and two examples' private copies, so any rig outside the repository re-implements it. A moves it into `spec/`, shared by the base's actuate and by test support's `Actuator`.
2. **A positions-only move, in the bare game or any other, is applied by an invented receipt** (a spec defect, closed by A). `actuation_state` settles a queued positions-only move by "the receipt is done", taken from the disturbance's default disposition; no actuator sent anything. C-B5.25's table has no event for a move that is settled with nothing sent, so A adds one (proposed text 3).
3. **The disturbance input of a bare game** (for phase 4, no clause). G-5's `play` supplies `Shock()` each resolution because the disturbance input binds "the world and the systems of record". Under A the base's actuate reads no disposition, so a bare game's runner supplies the empty disturbance, and its state's world is empty; phase 4's runner says so and the page's `nothing_else` can go with it.

### Proposed clause text, for his sight

The pick changes the meaning of C-B1 (an actuator's presence becomes a binding rule) and of C-B5.25's table (a new transition, which reaches a move that writes no kind in every game, not only the bare game's), and of C-B5.16 (a position may now change with nothing sent). Each is proposed below, today's text first.

**1. C-B1, a new invariant C-B1.17.** Today C-B1's Interface says: "a game may hold any number of adapters and one world model", and its Refusals list, at assembly, "a kind with no adapter that affords it". Proposed:

| Id | Invariant | Trace | Test form |
|---|---|---|---|
| C-B1.17 | An actuator is required where the game writes a kind (its write scopes name a kind at some stage, C-K2.5) or its checks read an observation, whose token the actuator tests (C-B5.14). A game that does neither may bind none; the base then applies its moves sending nothing and asking no receipt, each once it passes the stale test on its case's position and the index (C-B5.16, C-B5.25). A game that requires an actuator and binds none is refused at assembly as a conformance finding naming the actuate slot. | R-4; C-B1's Refusals; C-B5.12; C-K2.5; the ACE's call on G-5b | A bare game (the tool library) binds no actuator: it assembles, a borrow is applied and the tool's position moves, and no receipt is asked for or recorded. The same game with one stage's scope naming a kind and no actuator: refused naming the actuate slot. A game whose guard reads an observed variable, writing no kind, with no actuator: refused naming the actuate slot; with one bound, it assembles, and an outside change to the observed record between check and actuation makes the move stale. The bare game with an actuator bound: it assembles and runs alike. |

**2. C-B5.16, its second sentence.** Today: "It is read before each check and changes only at an actuation, never at a refusal." Proposed: "It is read before each check and changes only when a move is applied: at an actuation, or, for a move that writes no kind, when it passes the stale test on its case's position and on the index and is settled with nothing sent (C-B5.25); never at a refusal." Test form, added to C-B5.16's: "In a bare game, a refused borrow leaves the position and an applied one moves it, with no actuation; in a game that writes a kind, a move that changes only the position does the same; a positions-only move whose case's position changed between check and actuation is stale and leaves the position as the other move set it."

**3. C-B5's Interface, the move table (C-B5.25).** Today the move reaches applied from queued only by "the receipt is done", and the table does not say whether a change of position alone is a write. Proposed: one sentence before the table, "A move has a write where it changes a kind, its case's position or the index (an assessment); a change of position alone is settled by the base, since no system of record is asked", and one row. This reaches every game: a move that writes no kind is settled at actuation and never left queued for a receipt or an unreachable system of record, since none is asked; it supersedes the queued half of the reading in WP27-decisions, 18:44 (the ACE's call, WP28-decisions, 12:45). It still passes the stale test on its case's position and on the index before it settles: a change of either between check and actuation makes it stale, never applied. On either filling of the engine slot (`MISSION-3-decisions.md`, 12:13) such a move settles in the resolution that admits it; W-1 reaches only a move that sends a write. The row:

| Machine | From | Event | To |
|---|---|---|---|
| Move | queued | the move writes no kind and the stale test holds at actuation | applied |

Test form, added to C-B5.25's: "A positions-only move whose position still holds at actuation: queued, then applied in its resolution, with no receipt. A positions-only move whose case's position, or the index, changed between check and actuation: found stale, not applied. A positions-only game with a ledger declaring C-P4.13's batch value, two borrows of one tool in one batch, both checked against the shelf: the second is stale. The table test finds this transition and no other new one."

### The `spec/` change, a phase 4 input

No `spec/` edit is made here. On his approval of the text above, phase 4 makes these changes, test first:

- `spec/logical/declarations.py::GameDeclaration`: a property, true where some stage's scope names a kind with C-K2 present (the condition under which an admitted move can write a kind, since the state check refuses a write beyond its stage's scope), or some condition reads an observed variable.
- `spec/functional/base.py`: the move table (`TRANSITIONS`) gains the row of proposed text 3; `actuation_state` takes whether anything is sent, and with nothing sent settles by the new event, never "the receipt is done"; a function for the stale test on position and index, moved from `tests/support/world.py::Actuator._stale`, which then calls it.
- `spec/logical/components.py`: a base actuate filling (the function above, the move result by `actuation_state`, the world passed through unchanged); `board` takes `actuators: Fill | None = None`, binds the base's filling where none is given, and raises `ValueError` naming the actuate slot only where the game writes a kind or reads an observation and none is given (C-B1.17), beside the ledger pipeline's check.
- `spec/logical/binding.py::bind`: `actuators` optional, with the clock exclusion set only on an actuator given.
- `spec/functional/byoo.py`: the actuate row's deployment note (`_DEPLOYMENT`) reads "the systems of record, or the base where none is written".
- Tests: no binding that hands `tests/support/world.py::Actuator` to a game that writes no kind changes; and, as part of the pick, `tests/functional/test_move_machines.py::test_a_move_whose_only_change_is_the_cases_position_is_queued_or_stale_like_a_write` flips: its no-receipt case goes from queued to applied, and its stale case stays stale; G-5's `tool_library.py` and its page drop `support.world`, the empty world and the skip list's parenthesis.

## Losing options and what would reopen them

- **B (a no-op actuator by default).** Reopen if the core's size is weighed above 0.646, or if C-B1's Refusals drop the assembly check of a kind with no adapter, so that a forgotten actuator may be found at run time.
- **C (as today, documented).** Reopen only if test support ships with the package as a supported part, which R-2 and `binding.py`'s docstring rule out; then the bare game's import resolves, though the invented receipt (Finding 2) stays a defect to fix.
- **D (actuators as a collection).** Reopen when a game writes kinds held by two systems of record and one composed actuator cannot give each write its own status (C-B5.15), or when the fit with the clauses is weighed above 0.360; A's optional object then becomes D's iterable, with the same refusals.
- **The custodian carries the actuator.** Reopen at phase 4 as the physical form of A, if the custodian's object is where the rig's hookups are gathered.
