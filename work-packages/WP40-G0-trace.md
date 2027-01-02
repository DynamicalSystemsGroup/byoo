# WP40-G0 trace: the fishery's baseline deploy count

Writer for PM15, branch `WP40-G0`, worktree `byoo-wt/WP40-G0`, cut from dev at `bb8134bab`. Briefs: `work-packages/briefs/wp40-g0-brief.txt` and, for its deploy-record method and rules, `wp40-g-l1-common.txt`. This unit writes no game: it deploys the fishery's contract example, its level 1 (the scope's section 10), and counts it as the four level 1 games were counted (D-2, R-11, default 17). The record is `notes/mission-3/games/fishery/DEPLOY.md`.

## Calls

| Time (America/New_York) | Call | Why |
|---|---|---|
| Fri 01 Jan 2027, 20:52 | The example is deployed as one file copied whole plus one file written beside it, `fishery_rig.py`, holding the `rig()` and `__main__` | The example has neither; its `Run` binds through test support's `emulated_bind`, which the guide's path does not use. Editing the copy would hide what the deployer writes |
| 20:52 | The rig's `play()` is the guide's, saying the bay's catch and stock where the guide says a tool's stage; the credential is `"any"` | The example's authority, `Yard.identify`, verifies every credential |
| 20:52 | First run, with the guide's binding as it stands: `NullPartError`, `'oracle calls' is null, its owner 'metric' present`. `oracle_calls(MEASURES)` added; the next run answered | The fishery declares a metric; the guide's game does not, so the guide's `rig()` passes no oracle |
| 20:53 | The path typed again in a fresh folder with the fixed rig; that clean pass is the one counted, and the first attempt is recorded beside it | The four games' counts are of clean runs |
| 20:53 | A table beside the four games adds a column that counts the same four steps for all five | Their records counted the path settings, the `ls` check and `&&`-joined lines differently (6, 4, 3, 4 as recorded; 4 each counted alike) |

## What I read

The two briefs; `WP40-scope-of-work.md`'s G0 row, D-2, R-11, section 10 and default 17; the four level 1 deploy records and the WP40-G4.1 trace for the form; `docs/guides/simple-game.md`; `tests/contract_examples/fishery.py`; `tests/support/harness.py` (`emulated_bind`); `spec/logical/binding.py` (`bind`) and `spec/logical/components.py` (`Custodian`, `oracle_calls`).

## Result

| Files | Lines | Commands |
|---|---|---|
| 2 (one copied, one written) | 314 (269 copied, 45 written) | 4 |

Beside the guild (1, 93, 4), the firm (1, 127, 4), the media outlet (1, 145, 4) and the crate relay (1, 212, 4), in files, lines and steps counted alike. The fishery is the only one of the five whose deployer writes code, because the example carries no `rig()`, and the only one whose binding needs an oracle, because it is the only one with a metric.

## For the ACE

The guide's `rig()` pattern binds a bare game. A game with a metric cannot be bound by it as written: `bind` refuses the null oracle calls, and the guide neither shows `oracle_calls` nor says that a metric needs one. The guide's "What a simple game can skip" lists metrics, so this is a limit of its reach, not a defect in it. It is noted here as an input for phase 4's deploy path; this unit changes nothing outside its two files.

The base's one other owned slot that a rig binds is the ledger's pipeline (owner `ledger`), so a game with a ledger bound through `Custodian(identify)` meets the same refusal. `bind`'s docstring documents neither `oracle_calls` nor `NullPartError` (a `spec/` gap, for the candidate's list); the guide's line goes to a T unit.

## Checks, at 20:54

```text
$ uv run --frozen ruff format --config pyproject.toml --check <scratchpad>/WP40-G0/fishery/fishery_rig.py
1 file already formatted
$ uv run --frozen ruff check --config pyproject.toml --no-force-exclude <scratchpad>/WP40-G0/fishery/fishery_rig.py
All checks passed!
$ uv run --frozen ruff format --check notes/mission-3/games/fishery/DEPLOY.md
1 file already formatted
$ uv run --frozen python scripts/check_vocabulary.py --terms scripts/vocabulary-prose-terms.txt --allow scripts/vocabulary-prose-allow.txt
vocabulary: no listed word in spec, tests, notes/mission-2/architecture/contracts, notes/mission-3, notes/directions (13 terms, 43 allowed hits)
$ cmp <scratchpad>/WP40-G0/fishery/fishery.py tests/contract_examples/fishery.py
exit 0
```

`test_no_local_paths` is run after `git add` and reported with the commit.
