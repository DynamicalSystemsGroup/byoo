# WP31-U6i: trace of the sweep over every example game's draft fields

Item 8 of WP31-U6h's brief (`work-packages/briefs/wp31-u6h-brief.txt`, the ACE's suggestion, taken as PM14's call): close the class, not one more path. WP31-U6h came to 111 hand lines without the sweep. PM14 re-cut the work: the fix stays in WP31-U6h, and the sweep is this unit. Contracts: C-B5.6, C-B5.29 (intake's form check) and C-B3.4. Built on `WP31-U6i` from WP31-U6h at `1108c2325`. First delivered Thu 31 Dec 2026 at 20:11.

Size: 233 added hand lines in `tests/`, one new file, and none in `spec/`. That is within PM14's allowance of about 250 for this unit.

| Item | Clause | Change | Where |
|---|---|---|---|
| 8 | C-B5.6, C-B5.29, C-B3.4 | One sweep, read from the declarations, so a new game is swept too. Part 1 takes every game a function of `logical.examples` gives with no argument (16 today), on the emulated world. Part 2 takes every functional example's rig beside the board of its reduced declarations (6 today), port for port | `tests/logical/test_logical_draft_sweep.py` |

**What is swept.**
- **The base draft** of each game is its first write action, at a case held at a position where it is afforded, with a value for each parameter.
- **The values:** object() (no canonical form), a mapping with a list key, NaN, inf, -inf, a value 65 deep (past the bound), one 3000 deep, and a cyclic list.
- **The fields** each value goes into:
  - the action, the case and the identity;
  - the parameters whole;
  - one more parameter key;
  - each parameter's value, once under the game's action and once under an action the game does not declare, so that the order of intake's checks shows;
  - inside that value.
- **The actors:** each draft is sent by an actor the game verifies and by one it does not. So a move can pass intake, and one is refused after it, at identify.
- **The candidate path:** in part 1, where the declarations give a metric, each draft is also the candidate of the expected-metric execute (`oracles.consider`), added to the game and granted to every role.
- **Count:** about 4800 resolutions, 488 of them admitted, in under a second.

**What is asserted**, the assertion PM14 approved:
- Nothing raises out of resolve.
- Each form field (action, case, identity, parameters, key) is refused at intake as a malformed draft.
- In a game that logs its moves, a value Log cannot hash (`loggable`) is also a malformed draft at intake.
- In an admitted execute, a form field of the candidate is a malformed draft in its answer.
- Every refusal is of a kind the contracts name (`KINDS`).
- In part 2 the layers agree on the world, the held state, every port and the stores.

Red, with the sweep run in a scratch worktree of dev before the fix (`be03538dc`): 22 of 22 failed. The old base was given `keyed` and `loggable`, unused by its own code, so the check could run. The failures:
- 10 raised `TypeError: unhashable type: 'list'` at `set(params)`;
- 4 raised `TypeError: object has no canonical form` out of Log's hash;
- 3 were candidates whose identity is not text, not refused;
- 1 was a candidate answer with no ruling;
- 1 was a candidate in traceability whose execute Log could not hash, admitted;
- 3 were ledger games (sensing in both layers, traceability's functional rig) refusing a value Log cannot hash under an undeclared action, but not as a malformed draft.

On WP31-U6h with the functional sensing intake's `logs=True` taken out, part 2 fails for sensing. It shows the port disagreement WP31-U6h fixed.

Green: 22 passed. With the draft-form test, the vocabulary tests, `test_unique_test_basenames.py`, `test_no_state_at_import.py` and `test_module_state_given_back.py`: 439 passed. `ruff format --check` and `ruff check` are clean.

The sweep found nothing new: WP31-U6h's fix holds across every game and path swept.

## Judgement calls

| Call | Reason |
|---|---|
| Values in games with no ledger are only checked not to raise | Such a game never hashes its moves, so the contract promises no refusal of a value; WP31-U6h left those games unchanged |
| The refusal after intake is at identify (an unknown credential), not at the role check | Identify runs second in every game, whatever its roles, so the one move is refused after intake without knowing the game's grants |
| The candidate path runs on the logical layer only | The functional examples declare no execute |
| The pairing needs no table: the rig is the functional module's class with `identify`, the credential is its `TOKENS` entry whose roles are granted the action, and the board is the reduced module's `board` | All of it is read from the modules and the declarations. One difference is read from `board`'s signature: minimal's board takes only the rig, which holds the game |
| The undeclared action is added to the value field | Without it the sweep missed the sensing disagreement that WP31-U6h fixed: it shows only where intake's checks run in a different order |

## Records fix

WP31-U6h's trace said the scratch sweep covered 17 declarations. It covered 16, since `placement.verification` needs an argument. Corrected in `work-packages/WP31-U6h-trace.md`.

## Review round 1

Review of `dfe0d656c`: pass with fixes, two of them blocking. Fixed in one commit, finished Thu 31 Dec 2026 at 20:20. 25 added hand lines in this round, all in `tests/logical/test_logical_draft_sweep.py`.

| Finding | Fix |
|---|---|
| F1 (blocking): no floor on discovery, so a sweep that found no games would pass | `test_the_sweep_finds_every_example_game_and_rig`: at least 16 games and 6 rigs, with the sorted names as its message |
| F2 (blocking): the port comparison left `measure inputs.questions` out | `FORM_PORTS` is dropped. Part 2 now checks the world and held state equal, the reduced ports a superset of the functional ones that adds only `metric evaluation.processed` (FA-1), and every shared port equal. This is how the existing port tests bound it, and it passes |
| F3: two red lines in this trace named the wrong games | Corrected above: the candidate was traceability's, and the three refusals were sensing in both layers and traceability's functional rig, refused but not as a malformed draft |
| F4: the rig filter could take a class imported into the module | It takes only classes defined in the module |
| F5: the return annotation was matched as a string | It is matched with `inspect.signature(f, eval_str=True).return_annotation is GameDeclaration` |
| F6: "one move can be admitted" overstated it | Reworded, here and in the module docstring: a move can pass intake, and one is refused after it |
| F7: only a form field's candidate answer was checked | Every admitted execute's answer ruling is checked against `KINDS`; a form field's must also be a malformed draft |
| F8: the docstring did not say what is not swept | It names `placement.verification`: it takes an argument, and it declares no ledger and no metric |
| F9: part 1 built each game twice | It builds it once |

Red still holds. A spot-check mutation on WP31-U6h's base, with `earlier` no longer refusing parameters Log cannot hash (`odd = not keyed(p)`), gives 8 of 23 failed:
- 4 raised `TypeError: object has no canonical form`;
- 1 was a candidate whose execute Log could not hash, admitted;
- 3 were undeclared-action values not refused as a malformed draft.

Green: 23 passed in the sweep. With the draft-form test and `test_unique_test_basenames.py`: 110 passed. `ruff format --check` and `ruff check` are clean.

## Round 2: the raising mapping, after WP31-U6h's review

WP31-U6h's review round 1 (`f7c25443b`) was merged into this branch with `git merge --no-ff`. That review found a pre-existing raise, F4, that the sweep should catch. Eligibility's `amend`, with a parameter value whose entries raise when read, raised `ZeroDivisionError` out of resolve in both layers, and through the candidate path too. The raise came from the game's own check of the values (X_draft, `in_x_draft`). Fixed in one commit, finished Thu 31 Dec 2026 at 20:27. 23 added hand lines in this round (spec 14, tests 9).

| Finding | Fix | Test |
|---|---|---|
| F4: a game's check of a draft's values that raises escaped resolve | A new base helper, `holds(check, values)`, says whether a game's check of a draft's values holds. One that raises does not, so the draft is a malformed draft. It covers the logical intake (`components.intake`) and the candidate check (`oracles._unfit`) for every game that declares `valid`, and the functional eligibility intake's own `in_x_draft`. It sits at the end of `base.py`, so no anchor moves; `components.py` keeps its line count | The sweep has a ninth value: a mapping whose entries raise when read |

Red, with the new value and before the fix: 2 of 23 failed, eligibility in both parts, each with `ZeroDivisionError` out of resolve. Nothing else failed. Green: 23 passed. The targeted tests gave 1397 passed and 14 xfailed: every functional, logical and physical example test, the contract example tests, the draft-form test, the sweep, `test_logical_components.py`, `test_logical_fa1_expected_metric.py`, `test_logical_placement.py`, `test_examples_anchors.py`, the vocabulary tests, `test_unique_test_basenames.py` and `test_functional_base.py`. `ruff format --check` and `ruff check` are clean.

Records fix: WP31-U6h's review-round section gave its size as 13 hand lines (spec 4, tests 9). It was 17 (spec 4, tests 13). Corrected in `work-packages/WP31-U6h-trace.md`.

No private source opened.
