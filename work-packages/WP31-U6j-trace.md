# WP31-U6j: trace of the last draft-value escapes, and the boundary for game code

Brief: `work-packages/briefs/wp31-u6j-brief.txt`, items 1 to 3. The ACE's 20:36 call (`work-packages/WP31-decisions.md`) widened the unit: close the class at one boundary for every call from the base into code a game supplies, with the sweep as the check, and report the size and the design first if the boundary takes the unit past about 250 hand lines. Contracts: C-B5.6, C-B5.10, C-B5.29 and C-B3.4. Built on `WP31-U6j` from WP31-U6i's tip `1d3871596`, which includes WP31-U6h. First delivered Thu 31 Dec 2026 at 20:49.

Round 1's size: 100 added hand lines in `spec/` and `tests/` (spec 18, tests 82), with 38 removed. About 20 of the test lines are the sweep's module docstring reflowed.

| Item | Clause | Change | Where | Test |
|---|---|---|---|---|
| 1 (B1) | C-B5.6 | `keyed` walks the parameters' items, not only their keys, so a mapping whose entries cannot be read is not keyed. Intake then refuses it as a malformed draft, before the names check and before any game code reads it. The line count is unchanged, so no anchor moves | `spec/functional/base.py` (`keyed`) | the sweep: `Raising` is built from a list of keys, and each base draft with parameters also goes in with `Raising(base.params)`, whose keys are exactly the declared names |
| 2 (I1) | C-B5.10 | The functional game's oracle calls run each measure through `ex.measured`, as letters and traceability do. A new `_cond` reads a measure that gave nothing to read as its kind, with its reason, as the logical `metrics_of` does. Metric evaluation returns that refusal as the estimate (or the assessment's metrics), and the rule check returns it as its verdict, as the logical rule check does | `spec/functional/examples/game.py` (`_cond`, `metric_evaluation`, `rule_check`, `oracle_calls`) | `tests/logical/test_logical_example_game.py`: a new script, `fix` with `defects` of `"x"`, runs through both layers under every variant with every port compared; a new test pins the functional refusal, code failure at the rule check naming `defects`, with the measure's reason |
| 3 | C-B5.6, C-B5.29, C-B3.4 | The sweep takes every write action of every game and rig, not only the first (`write_moves`, `swept`). The floor test stays | `tests/logical/test_logical_draft_sweep.py` | the sweep |

Two changes to the sweep's part 2 came with item 3. Before it, no rig's swept draft reached the game's measures.
- **The rig's own records.** Each rig resolves on its module's `x0()` world where it declares one. On an empty world the functional game reads no token for an absent defects record, where the logical game reads token 0. That is a difference on a record the game always holds, not on a draft value. It is listed under findings below.
- **The ports compared.** `measure inputs.questions` is compared only on whether it is given, as `test_logical_example_game.py` does: its form is the rig's own in the functional game. Every other port is compared with `alike`, which reads a NaN a measure computed from the NaN given as equal to itself. Without it, a NaN draft fails on `nan != nan` where both layers hold the same value.

Red: with the new tests written and before the spec change, 14 of 93 failed in the two touched files.
- 10 sweep rows raised `ZeroDivisionError` from code that read the parameters' entries, the first of them minimal's `write_values` through `Action.declared`: 7 in part 1 (eligibility, game, minimal, and placement's budget, corroboration, quality and quarantine, most of them games with no ledger) and 3 in part 2 (eligibility, game, minimal).
- With the B1 fix alone, the game rig still raised `TypeError` from `MEASURES[2]` in the functional oracle calls (I1).
- 3 script rows of the game test failed, under the plain, `a_y at no case` and `star role take` variants, and so did the new code-failure test, each with the same `TypeError`.

Green: 93 passed in those files. The targeted tests gave 1194 passed and 14 xfailed: every functional and logical example test, `test_functional_base.py`, `test_game_deployment.py`, the draft-form test, the sweep, `test_logical_components.py`, the FA-1 tests that read the game, `test_logical_oracle_answer.py`, `test_logical_reads.py`, `test_logical_scoped_context.py`, `test_logical_placement.py`, the contract example tests, the physical game tests, the support listing tests, `test_examples_anchors.py`, the vocabulary tests and `test_unique_test_basenames.py`. `ruff format --check` and `ruff check` are clean.

## The boundary: design and size, reported first (round 1)

The ACE's call asks for one boundary for every call from the base into code a game supplies. A raise there is a malformed draft at intake and a code failure after it. The brief's cap on it is about 250 hand lines. A scratch probe outside the repository measured the surface first. It replaced each slot of game code in every example declaration, one slot at a time, with code that raises, and sent each write action's base draft. The raise got out of resolve through `values` in 11 games, `tau` in 8, a metric's `cond` in 8, an execute's hooks in 1 (tuning) and an event kind's `derive` in 1 (letters). The estimate was 250 to 350 hand lines on top of round 1's 100, past the cap, with the calls after the write needing a ruling. So round 1 reported it and did not build it.

## Round 2: the boundary, built

PM14 set the design in its message after round 1, and the ACE (20:50, `work-packages/WP31-decisions.md`) kept PM14's default for game code that runs where no refusal is possible, with one bound. Built on `31bcdfcff`. Finished Thu 31 Dec 2026 at 21:03.

Size: 231 added hand lines in `spec/` and `tests/` in this round (spec 134, tests 97), with 72 removed. For the whole unit that makes 331 added and 108 removed, within PM14's stop at 450. The records' anchors move as listed below.

**The ACE's bound.** The early run applies only to game code without effects: `tau`, `values` and `declares`, a metric's `cond`, and the move update. That code runs first, at its check, on the inputs the later step gives it, through the boundary. A raise there is a code failure at that check (C-K4.7, C-B5.10). Code with effects keeps its place and is never run early or twice: an execute's hooks and its oracle, and an actuation. For those the boundary only makes sure that a raise lands as its typed outcome. An execute's failure is an answer that cannot be determined (C-B5.37). Where the early run needs the posterior, it is the one the guards already see (his 1.2): `_posterior` computes it once, and the state check reads it.

| Part | Change | Where |
|---|---|---|
| The boundary | `ex.supplied(f, *args)` gives the game code's result, the unknown mark where the code cannot say (C-B2.5, C-B2.6), or a `CodeFailure`, whose `cause` is kept for the caller and never compared or shown. `measured` and `holds` are rewritten on it, so there is one path, and its kind is read with `ex.unmeasured` | `spec/functional/base.py` |
| The state check | `values` (through `written` and `_posterior`'s `declared`), the move update and `tau` go through `_game`. `_game` calls `ex.supplied`, and it raises a KeyError again so that the existing reading of a missing parameter stays in front. `tau` runs at the case's position when the action is afforded, and for a new case, on the inputs `advance`, the estimate's as-if belief and the emulated actuator give it. A failure refuses the move at the state check with its kind, naming the action or the update, with its reason. A KeyError that names no parameter the move omits, which used to raise, is a code failure. `_omitted` reads the key safely | `spec/logical/components.py` (`_game`, `_Failed`, `_omitted`, `_posterior`, `state_check`) |
| A listing row | The row's Wr (`wr_of(a, fault=True)`) goes through the same boundary, so a row is refused as the act is. `_probed` calls `written` through `ex.supplied`, and a TypeError, ValueError or AttributeError on the probe value still means not known | `spec/logical/declarations.py` (`wr_of`, `_probed`) |
| The sensor | `_written_for` reads values that fail as not known, so the sensor reads the variable and the state check refuses the move | `spec/logical/declarations.py` (`_written_for`) |
| The estimate | `metrics_of` runs each `cond_i` through `ex.supplied`. A failure is its metric's kind, with its reason, as a measure's code failure is. The rule check refuses it as code failure | `spec/logical/oracles.py` |
| An execute | A scope that fails asks one item, refused as cannot be determined. An oracle that fails marks each item the same way. An interpret that fails answers each item as cannot be determined. Each carries its reason (C-B5.37), and none runs twice or early | `spec/logical/components.py` (`measure_inputs`, `oracle_calls`, `metric_evaluation`, `_cannot`) |
| `derive` | Event kinds and log rules call `derive` through one function, `_derived`, outside the boundary. It runs after the write, on the move result and the position after it. If the ACE rules that a raise there is carried as a code failure, that is one change in one place | `spec/logical/components.py` (`_derived`) |
| F1, option (ii) | Letters declares `valid=drafted` for `write`: a draft, where given, maps section names to text (`ex.keyed`). The functional letters intake checks the same predicate, so a plain draft of the wrong type is a malformed draft at intake in both layers | `spec/functional/examples/letters.py` (`drafted`, `intake`); `spec/logical/examples/letters.py` |

**Tests.**
- `tests/logical/test_logical_draft_sweep.py` gains a row that swaps each slot of game code for code that raises (`with_raising`): `tau`, `values`, `valid`, the move updates, the forecast, the conditions, the couplings, the execute hooks and `cond`. It runs on every game, every write action and the expected-metric candidate, by a verified actor and an unverified one. It asserts that nothing raises and that every refusal and answer is of a kind the contracts name. Its docstring says why `derive` is left out, and why the row runs on the reduced games: the functional rigs' code is their own, not slotted.
- A second test pins the typed outcomes on the game: `tau` and `values` give code failure at the state check, `cond` gives code failure at the rule check, and the hooks give a candidate answer that cannot be determined.
- `tests/logical/test_logical_example_letters.py`: a draft of 1, -1, 0.5, True, None, a string, a list, or a mapping with a key that is not text is a malformed draft at intake in both layers, with every port and store the same.
- Four pinned tests turn with the contract. They had expected a values typo (a key no parameter names) to raise. Now the act and the row refuse as a code failure at the state check, and the declaration's `reads` reads conservatively: `tests/logical/test_logical_guard_inputs.py` and `tests/contract_examples/test_contract_tender.py`.

Red: with the round's tests written and the spec as it was at `31bcdfcff`, 27 of 269 failed in the four touched files. Each of the 14 games raised `ArithmeticError` out of resolve in the raising-code row; the typed-outcome test raised too; the 8 letters drafts were admitted, or raised; and the 4 turned pins failed.

Green: 269 passed in those files. The targeted tests gave 2353 passed and 20 xfailed: `tests/logical`, the contract example tests, `tests/physical`, `tests/support`, the functional example tests, `test_functional_base.py`, `test_game_deployment.py`, `test_examples_anchors.py`, the vocabulary tests, `test_unique_test_basenames.py`, `test_no_state_at_import.py` and `test_module_state_given_back.py`. `ruff format --check` and `ruff check` are clean. An earlier run in this round took in nearly every directory of `tests/`, close to the full suite that the brief rules out; later runs kept to the list above.

**What the raising-code row found.** The sites were those of round 1's probe. Besides those, it found:
- the sensor's `records` (through `_written_for`, `rel` and `wr_of`);
- the listing row's Wr;
- the expected-metric scope's call of `questions_for` on a candidate;
- the emulated actuator's `tau` (it is covered by the early run).

Nothing else raised.

**Anchors moved**, in `notes/mission-3/examples/` (`README.md`, `dock_gate.md`, `fishery.md`, `review_desk.md`, `route_choice.md`): `components.py` 206 to 213, 207 to 214, 411 to 446, 574 to 622 and 626 to 681; `oracles.py` 192 to 193 and 197 to 198.

### Round 2's judgement calls

| Call | Reason |
|---|---|
| The later step calls the same effect-free code again on the same inputs, rather than being handed the checked result | Handing it over would add ports in the logical layer alone, and the paired examples compare every port. The code has no effects, so on the inputs the check gave it it cannot raise where the check's call did not. `advance` reads the settled held state, as the observation that gave the check its positions does |
| A KeyError from game code that names no parameter the move omits is a code failure | It used to raise out of the state check and out of a listing row (the pinned "defect that raises"). The ACE's 20:36 call makes a raise after intake a code failure |
| A failing scope or oracle yields refused items, not an absent answer | An execute's failure is an answer that cannot be determined (C-B5.37). A refused item is the form `interpret` already passes through as an answer's ruling |
| The emulated actuator and the functional rigs' own `actuate` are not wrapped | They are the rig's code, not the base's slots. The pure calls the emulated actuator makes (`tau`, `values`) are covered by the early run. Residual: its call of the move update reads the world at actuation, which an outside change the stale test does not see could make differ from the check's prior. That is named for the review |

## Findings

| Finding | Where | State |
|---|---|---|
| F1: an escape of this class, after the write, in both layers. Letters' `write` with a plain value of the wrong type for `draft` was admitted and actuated, and then the `draft written` event's `derive` raised `TypeError` out of resolve | `spec/logical/examples/letters.py` (`draft_sections`), `spec/functional/examples/letters.py` (`raise_events`) | fixed in round 2 by option (ii): a malformed draft at intake in both layers. Whether a `derive` raise after the write is carried as a code failure is with the ACE (option (i)) |
| F2: a NaN measure output passes the game's `cond`, which is the identity, in both layers, and the rule check refuses it as improvement rule broken, not as malformed measure output (C-P3: finite, non-negative). The usual `cond`, `nonneg`, likewise lets inf through. The layers agree; it is not a raise, so it does not belong at the boundary | `spec/logical/examples/game.py` (`count`), `spec/logical/declarations.py` (`nonneg`), `spec/functional/examples/game.py` (`_cond`) | a named item for the ACE |
| F3: on a world with no defects record for a held case, the functional game's reads carry no token where the logical game's carry 0. The game's own records always hold one | the game's measure inputs, both layers | a named item for the ACE: not this class |

## Records fix

WP31-U6h's ordering note said intake's check on parameters whose keys are not all text runs before the name checks. With B1 it also refuses parameters whose entries cannot be read. The note now says so, in `work-packages/WP31-U6h-trace.md`.

## Judgement calls

| Call | Reason |
|---|---|
| B1 is fixed in `keyed`, not at the boundary | A draft whose parameters cannot be read is a form fault, so it is refused at intake before any game code runs. The ACE's call keeps the narrow fix where it is still needed |
| I1 reuses `ex.measured` and `ex.unmeasured` | Those are the existing code-failure path that letters, traceability and the logical layer use, so the functional game joins it rather than adding its own |
| Part 2 uses the rig's `x0()` world | The swept actions now reach the measures, which read the rig's records. An empty world measured a rig state that no game holds |
| The boundary was reported in round 1, not built | Its estimate was past the ACE's cap, and the calls after the write needed a ruling; round 2 built it on PM14's design and the ACE's bound |

No private source opened.
