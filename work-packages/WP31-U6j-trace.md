# WP31-U6j: trace of the last draft-value escapes, and the boundary's design

Brief: `work-packages/briefs/wp31-u6j-brief.txt`, items 1 to 3. The ACE's 20:36 call (`work-packages/WP31-decisions.md`) widened the unit: close the class at one boundary for every call from the base into code a game supplies, with the sweep as the check, and report the size and the design first if the boundary takes the unit past about 250 hand lines. Contracts: C-B5.6, C-B5.10, C-B5.29 and C-B3.4. Built on `WP31-U6j` from WP31-U6i's tip `1d3871596`, which includes WP31-U6h. First delivered Thu 31 Dec 2026 at 20:49.

Size: 100 added hand lines in `spec/` and `tests/` (spec 18, tests 82), with 38 removed. About 20 of the test lines are the sweep's module docstring reflowed.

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

## The boundary: its design, not yet built

The ACE's call asks for one boundary for every call from the base into code a game supplies. A raise there is a malformed draft at intake and a code failure after it. The brief's cap on it is about 250 hand lines. A scratch probe outside the repository measured the surface first. It replaced each slot of game code in every example declaration, one slot at a time, with code that raises, and sent each write action's base draft. These sites let the raise out of resolve:

| Game code | Base call site | Stage | Games |
|---|---|---|---|
| `values` (`declares`) | `Action.declared` from the state check (`written`, `_posterior`), the sensor's `records` and the actuator | before the decision, and at actuation | 11 |
| `tau` | the state check's scope, `oracles.questions_for`, `advance`, the emulated actuator | before the decision, and after actuation | 8 |
| a metric's `cond` | `oracles.metrics_of` | the estimate | 8 |
| an execute's `scope` and `interpret` hooks | measure inputs and metric evaluation | the estimate | 1 (tuning) |
| an event kind's `derive` | raise events | after actuation | 1 (letters) |

Already inside a boundary: `valid` (`holds`), the measures (`ex.measured`), the conditions and forecasts (cannot be determined, C-K2.3) and the couplings (code failure, C-K7.5).

**The design.**
- One base function, `ex.supplied(f, *args)`, gives the game code's result, the unknown mark where the code cannot say (C-B2.5, C-B2.6), or a `CodeFailure`. `measured` and `holds` are rewritten on it, so there is one boundary, not a parallel one. Its kind is read with the existing `ex.unmeasured`.
- Each call site before the decision refuses with that kind at its own check: the state check for `values` and `tau`, and the estimate for `cond` and the hooks, as a measure's code failure is refused today (C-B5.10).
- The state check's and `_posterior`'s existing `except KeyError`, which reads a missing parameter from the values, stays in front of the boundary.
- The functional rigs mirror each site that changes a port, so that the layers still agree.

**What needs a ruling before building.**
1. **Calls after actuation.** `advance`'s `tau`, the actuator's `values` and move update, and an event kind's or log rule's `derive` run after the world is written, so no refusal is possible. The contracts give no type for a fault there: C-B3's pipeline gap is the nearest. The options are:
   - (a) call `tau` and `values` through the boundary at the state check with the same arguments, so a later call of the same deterministic code cannot fail unseen, and carry a `derive` fault as a code failure in the event's payload;
   - (b) leave the calls after actuation raising, as a fault of the game's declaration.
2. **Size.** About 14 call sites in `spec/logical`, with one planted test each, the functional mirrors for port parity, and the anchors moved in the examples records (`components.py` 467, 574 and 626; `oracles.py` 192 and 197). The estimate is 250 to 350 hand lines on top of this unit's 100. That is past the cap, so it is reported here and not built.

## Findings

| Finding | Where | State |
|---|---|---|
| F1: an escape of this class, after actuation, in both layers. Letters' `write` with a plain value of the wrong type for `draft` (1, -1, 0.5, True, None) is admitted and actuated. Then the `draft written` event's `derive` (`draft_sections`; functional `raise_events`) raises `TypeError` out of resolve. The sweep's poisons are not plain data, so the sweep does not find it; a scratch probe with plain values did. It is the first design question above | `spec/logical/examples/letters.py:77`, `spec/functional/examples/letters.py:387` | for the ACE, with the boundary |
| F2: a NaN measure output passes the game's `cond`, which is the identity, in both layers. The rule check then refuses it as improvement rule broken, not as malformed measure output (C-P3: finite, non-negative). The layers agree; it is not a raise | `spec/logical/examples/game.py` (`count`), `spec/functional/examples/game.py` | for the ACE: outside the raise class |
| F3: on a world with no defects record for a held case, the functional game's reads carry no token where the logical game's carry 0. The game's own records always hold one | the game's measure inputs, both layers | for the ACE: not a draft value |

## Records fix

WP31-U6h's ordering note said intake's check on parameters whose keys are not all text runs before the name checks. With B1 it also refuses parameters whose entries cannot be read. The note now says so, in `work-packages/WP31-U6h-trace.md`.

## Judgement calls

| Call | Reason |
|---|---|
| B1 is fixed in `keyed`, not at the boundary | A draft whose parameters cannot be read is a form fault, so it is refused at intake before any game code runs. The ACE's call keeps the narrow fix where it is still needed |
| I1 reuses `ex.measured` and `ex.unmeasured` | Those are the existing code-failure path that letters, traceability and the logical layer use, so the functional game joins it rather than adding its own |
| Part 2 uses the rig's `x0()` world | The swept actions now reach the measures, which read the rig's records. An empty world measured a rig state that no game holds |
| The boundary is reported, not built | Its estimate is past the ACE's cap, and the calls after actuation need a type the contracts do not give |

No private source opened.
