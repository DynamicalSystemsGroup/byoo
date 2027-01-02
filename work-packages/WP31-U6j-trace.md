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
| The boundary | `ex.supplied(f, *args)` gives the game code's result, the unknown mark where the code cannot say (C-B2.5, C-B2.6), or a `CodeFailure`, whose `raised` is kept for the caller and never compared or shown. `measured` and `holds` are rewritten on it, so there is one path, and its kind is read with `ex.unmeasured` | `spec/functional/base.py` |
| The state check | `values` (through `written` and `_posterior`'s `declared`), the move update and `tau` go through `_game`. `_game` calls `ex.supplied`, and it raises a KeyError again so that the existing reading of a missing parameter stays in front. `tau` runs at the case's position when the action is afforded, and for a new case, on the inputs `advance`, the estimate's as-if belief and the emulated actuator give it. A failure refuses the move at the state check with its kind, naming the action or the update, with its reason. A KeyError that names no parameter the move omits, which used to raise, is a code failure. `_omitted` reads the key safely | `spec/logical/components.py` (`_game`, `_Failed`, `_omitted`, `_posterior`, `state_check`) |
| A listing row | The row's Wr (`wr_of(a, fault=True)`) goes through the same boundary, so a row is refused as the act is. `_probed` calls `written` through `ex.supplied`, and a TypeError, ValueError or AttributeError on the probe value still means not known | `spec/logical/declarations.py` (`wr_of`, `_probed`) |
| The sensor | `_written_for` reads values that fail as not known, so the sensor reads the log rules' observation variables; `rel` and `rel_reads`, through `wr_of`, read less. The state check refuses the move either way | `spec/logical/declarations.py` (`_written_for`) |
| The estimate | `metrics_of` runs each `cond_i` through `ex.supplied`. A failure is its metric's kind, with its reason, as a measure's code failure is. The rule check refuses it as code failure | `spec/logical/oracles.py` |
| An execute | A scope that fails asks one item, refused with its kind. An oracle that fails marks each item the same way, and an interpret that fails answers each item so. Each carries its reason, and none runs twice or early. The kind was cannot be determined in round 2; review round 1 made a raise a code failure (C-B2.5) | `spec/logical/components.py` (`measure_inputs`, `oracle_calls`, `metric_evaluation`, `_unanswered`) |
| `derive` | Event kinds and log rules call `derive` through one function, `_derived`, outside the boundary. It runs after the write, on the move result and the position after it. If the ACE rules that a raise there is carried as a code failure, that is one change in one place | `spec/logical/components.py` (`_derived`) |
| F1, option (ii) | Letters declares `valid=drafted` for `write`: a draft, where given, maps section names to text (`ex.keyed`). The functional letters intake checks the same predicate, so a plain draft of the wrong type is a malformed draft at intake in both layers | `spec/functional/examples/letters.py` (`drafted`, `intake`); `spec/logical/examples/letters.py` |

**Tests.**
- `tests/logical/test_logical_draft_sweep.py` gains a row that swaps each slot of game code for code that raises (`with_raising`): `tau`, `values`, `valid`, the move updates, the forecast, the conditions, the couplings, the execute hooks and `cond`. It runs on every game, every write action and the expected-metric candidate, by a verified actor and an unverified one. It asserts that nothing raises and that every refusal and answer is of a kind the contracts name. Its docstring says why `derive` is left out, and why the row runs on the reduced games: the functional rigs' code is their own, not slotted.
- A second test pins, on the game, that each raise is refused with its kind by the check that runs it: `tau` and `values` give code failure at the state check, `cond` gives code failure at the rule check, and the hooks give a candidate answer refused as code failure (from review round 1).
- `tests/logical/test_logical_example_letters.py`: a draft of 1, -1, 0.5, True, None, a string, a list, or a mapping with a key that is not text is a malformed draft at intake in both layers, with every port and store the same.
- Four pinned tests turn with the contract. They had expected a values typo (a key no parameter names) to raise. Now the act and the row refuse as a code failure at the state check, and the declaration's `reads` does not raise. It reads less where `rel` and `rel_reads` read Wr, and more for the log rules' observation variables; the state check refuses the move either way (corrected in review round 1): `tests/logical/test_logical_guard_inputs.py` and `tests/contract_examples/test_contract_tender.py`.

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

## Review round 1

Review of the unit after round 2: pass with fixes. The ACE allowed one fold-in round of up to about 70 hand lines. First the branch was restacked onto dev with `git merge --no-ff origin/dev` (`e5f294eca`). The one conflict, in `notes/mission-3/examples/README.md`, was WP31-U6f's Q2 row: dev's rows were taken, with this unit's anchor moves applied to them. Finished Thu 31 Dec 2026 at 21:28.

Size: 134 added hand lines in `spec/` and `tests/` (spec 65, tests 69), with 54 removed. That is past the allowance of 70 (the ACE's 21:21 row, `work-packages/WP31-decisions.md`). It was reported before it was committed, and the ACE's 21:30 row commits it as one round, under a fresh delta review.

| Finding | Fix | Where |
|---|---|---|
| 1: `_posterior` read any KeyError as a missing prior value | A missing prior value is read only for a key the update declares it reads and the prior lacks. Any other KeyError of the game's code is a code failure, with no draft value in its reason | `spec/logical/components.py` (`_posterior`) |
| 2: with C-K2 null the state check read no values, but the estimate (`questions_for`) called them | The state check runs the values there too, through the boundary | `spec/logical/components.py` (`state_check`) |
| 3: one failing candidate failed the whole expected-metric scope | Each candidate's `questions_for` goes through the boundary, so each candidate has its own answer, refused with its kind | `spec/logical/oracles.py` (`expected_metric_scope`) |
| 4: an observation update that raised escaped | It goes through the boundary. On a failure the reading's fact is the unknown mark, with the reason (C-P2.6, C-K2.3) | `spec/logical/declarations.py` (`bearing`) |
| 5: the raising row did not test every slot | The row adds the world-update tests' three-fact game, with a move update, a forecast and an observation update; an observation slot; a slot where the expected-metric execute's oracle raises; and a values slot under C-K2 null. It runs with an ArithmeticError and with a KeyError | `tests/logical/test_logical_draft_sweep.py` |
| 6: a test's name | Renamed `test_a_raise_in_game_code_is_refused_with_its_kind_by_the_check_that_runs_it`. It also pins one answer per candidate, and a KeyError of the update's own as code failure | the same |
| 7: the row's catch | `_game` is now `_typed(ex.supplied(...))`, and the row calls `_typed(d.wr_of(a, True))`. `wr_of(fault=True)` returns the `CodeFailure` instead of raising | `spec/logical/components.py`, `spec/logical/declarations.py` |
| 8: a section 8 word | `CodeFailure.cause` is renamed `raised` | `spec/functional/base.py` and its readers |
| 9: "reads conservatively" overstated | The docstring of `wr_of` and this trace say what reads less and what reads more. The tender test is renamed to what it shows: `reads` does not raise | `spec/logical/declarations.py`, `tests/contract_examples/test_contract_tender.py` |
| 10: `alike` compared hidden fields | It compares only the fields a dataclass compares | `tests/logical/test_logical_draft_sweep.py` |
| 11: C-B2.5 (the ACE's ruling) | A raise in an execute hook or an oracle is a code failure, not cannot be determined. Cannot be determined stays for a timeout, an unreachable oracle and a job's bound (C-B5.37). `_cannot` is now `_unanswered`, and it reads the kind with `ex.unmeasured` | `spec/logical/components.py` |
| 12: the calls that keep their own catches | Named below | this trace |

**Calls that keep their own catches.** A guard's condition (`phi.fn`) and its forecast read as cannot be determined with the failure's reason (C-K2.3). A coupling's raise is its code failure (C-K7.5). Neither goes through `ex.supplied`, and the raising row covers both.

**Rig residual.** The emulated actuator (`tests/support/world.py`) calls `tau` on the held state before the receipts settle (`held.sigma`), and before the stale test. The state check calls `tau` on the settled positions. Where a receipt moves the case between them, the actuator's call has other inputs than the checked one. The actuator's call of the move update reads the world at actuation, as round 2 named.

Red: with this round's tests written and the spec as it was at `e5f294eca`, 14 of 74 failed in the two touched test files. The raising row raised out of resolve in 13 cases: tuning, traceability, placement.quality, letters, game and the three-fact game with both errors, and tank with a KeyError. The kind test also failed.

Green: 74 passed in those files. The targeted tests gave 2597 passed and 20 xfailed, with `GIT_OPTIONAL_LOCKS=0`: round 2's list, with `test_vocabulary_identifiers.py` added. The anchors test is in that list. `git merge-tree` against `origin/dev` is clean. `ruff format --check` and `ruff check` are clean.

Mutations: every one of the reviewer's 14 mutations fails, the move update called directly and the oracle called directly among them. Five more mutations fail as well: the observation update called directly; the candidate's `questions_for` called directly; no values run under C-K2 null; every KeyError read as a missing prior value; and an oracle's raise read as cannot be determined.

**Anchors moved** from `e5f294eca`: `components.py` 446 to 457, 622 to 638 and 681 to 697.

## Delta review of round 1

The delta review of `699291ac5` passed with fixes, at about 15 lines. Finished Thu 31 Dec 2026 at 21:47.

| Finding | Fix | Where |
|---|---|---|
| 1: a raise escaped a listing through its estimate | A row at a case with a position did not run `tau` at the state check, and the listing's estimate (`questions_for`) then called `d.tau` directly. The row now runs `tau` where the estimate does: a rule's write with no values. The raising row now also runs the listing | `spec/logical/components.py` (`state_check`), `tests/logical/test_logical_draft_sweep.py` |
| 2: with C-K2 null a row was refused for values it cannot run | A row has no parameters, so the state check runs no values for it; the estimate does not run them for a row either | the same, and a new test |
| 3: "the actuator" in a comment and in this trace | It is the estimate (`questions_for`) | `spec/logical/components.py`, this trace |
| 4: two gaps in the kind test | An oracle that times out gives each candidate's answer cannot be determined (C-B2.5). A failed observation update leaves the unknown mark as the reading's fact | `tests/logical/test_logical_draft_sweep.py` |

**Direct calls the earlier check protects.** `advance` calls `tau`, and the estimate (`questions_for`) calls `d.tau`, directly. Both run on inputs the state check has already run `tau` on, so a fault in it has refused the move, or the row, before they run.

Size: 33 added hand lines in `spec/` and `tests/` (spec 6, tests 27), with 5 removed.

Red: with this round's tests and `components.py` as at `699291ac5`, 3 of 59 in the sweep test failed: the raising row raised out of the listing for game.work_queue with both errors, and the null-coupling row was refused.

Green: 59 passed in the sweep test. The targeted tests (`tests/logical`, `tests/contract_examples`, `tests/functional`, the anchors test and both vocabulary tests) gave 2536 passed and 14 xfailed, with `GIT_OPTIONAL_LOCKS=0`. `ruff format --check` and `ruff check` are clean.

Mutations: all 25 fail, the 19 earlier ones among them. The two new ones undo findings 1 and 2.

**Anchors moved** from `699291ac5`: `components.py` 638 to 640 and 697 to 699.

## Second delta review

The second delta review of `05a1dde21` passed with fixes, with one blocking finding. Finished Thu 31 Dec 2026 at 21:59.

| Finding | Fix | Where |
|---|---|---|
| Fix 1 ran `tau` for every row at no position, under C-K2 null too, where nothing reads it. So a null-coupling row with values was refused when `tau` raised or read a parameter; at `1d3871596` it was allowed | A row runs `tau` only where the estimate runs it (a rule's write with no values) or where the C-K2 scope reads it. The null-row test's `tau` now raises | `spec/logical/components.py` (`state_check`), `tests/logical/test_logical_draft_sweep.py` |

Size: 5 changed hand lines (spec 3, tests 2). The line count is unchanged, so no anchor moves.

Red: with the test changed and `components.py` as at `05a1dde21`, the null-row test failed, refused as a code failure. The reviewer's probe gave a code failure for a null-coupling row at no position, both when `tau` raises and when it reads a parameter. At this fix the probe allows both, and the coupled rows are still refused.

Green: 59 passed in the sweep test. The targeted tests (`tests/logical`, `tests/contract_examples`, `tests/functional`, the anchors test and both vocabulary tests) gave 2536 passed and 14 xfailed, with `GIT_OPTIONAL_LOCKS=0`. `ruff format --check` and `ruff check` are clean.

Mutations: 24 of the 25 fail. `p1_row_values`, which puts back `if writes and not d.coupled:`, now survives, and it is an equivalent mutation. Under C-K2 null a row now writes only for a rule's write with no values, and there `declared` returns nothing without calling game code. So the `or row` in that guard is redundant. It was kept because the review asked for exactly this change.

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
