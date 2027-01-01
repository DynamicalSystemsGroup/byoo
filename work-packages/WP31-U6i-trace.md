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
- **The actors:** each draft is sent by an actor the game verifies and by one it does not. So one move can be admitted, and one is refused after intake, at identify.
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
- 1 was a candidate in tank whose execute Log could not hash, admitted;
- 3 were functional ledger games admitting a value Log cannot hash under an undeclared action.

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
| One port's form is compared by neither side: `measure inputs.questions` | Its form differs between the base and a functional example's own measure inputs, as `test_logical_example_game.py` already records |
| The undeclared action is added to the value field | Without it the sweep missed the sensing disagreement that WP31-U6h fixed: it shows only where intake's checks run in a different order |

## Records fix

WP31-U6h's trace said the scratch sweep covered 17 declarations. It covered 16, since `placement.verification` needs an argument. Corrected in `work-packages/WP31-U6h-trace.md`.

No private source opened.
