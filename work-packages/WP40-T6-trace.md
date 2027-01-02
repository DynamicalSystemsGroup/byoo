# WP40-T6: trace

The designer's page names the one more part a metric or a ledger binds (`work-packages/briefs/wp40-t6-brief.txt`; WP40-G0's finding, a strain under default 7, met by a T unit under amendment 2). Worktree `../byoo-wt/WP40-T6`, branch `WP40-T6`, cut from `dev` at `5d4fafecf`. Written Fri 01 Jan 2027, 21:06 (`TZ=America/New_York date`).

## Read

The brief; `AGENTS.md`; WP40's scope, amendment 2, default 7 and the blast radius; `docs/guides/simple-game.md`; `tests/guides/test_tool_library.py`; in `spec/`, `logical/binding.py`'s `bind` (`oracle_calls` keyword-only), `logical/components.py`'s `oracle_calls(measures, processes=None)`, `Custodian(identify, pipeline=None)` and `board`, and `functional/model.py`'s `NullPartError`; `logical/examples/game.py` (`oracle_calls(MEASURES)`) and `letters.py` (`Custodian(..., pipeline=...)`).

## Found against the brief

The metric case is as the brief says: `NullPartError`, "'oracle calls' is null, its owner 'metric' present". The ledger case is not: `board` checks the pipeline first and raises `ValueError`, "declares a ledger: the custodian needs a pipeline". Both name the part, so the sentence says `bind` "stops with an error naming any part left out", not which error. `spec/` is not edited; that `bind`'s docstring documents neither error is the ACE's, for the candidate's list.

## Changes

- `tests/guides/test_tool_library.py`, test first: the page's game with a metric added fails to bind without `oracle_calls` (`NullPartError`) and binds with `oracle_calls((on_loan,))`; with a ledger rule added, fails without a pipeline (`ValueError`) and binds with `Custodian(identify, pipeline)`; and the page's "What a simple game can skip" section holds `oracle_calls=oracle_calls(MEASURES)` and `Custodian(identify, pipeline)`. Red before the sentence (the page assertion; 1 failed, 7 passed), green after.
- `docs/guides/simple-game.md`: the roles, metrics and ledger bullet gains two sentences naming each part and where it comes from (`logical.components`).

## Checks

- `PYTHONDONTWRITEBYTECODE=1 uv run --frozen pytest -q -p no:cacheprovider tests/guides`: 8 passed.
- `uv run --frozen ruff format --check` on the page and the test: 2 files already formatted; `ruff check --no-force-exclude` on the test: all checks passed.
- `scripts/check_vocabulary.py --terms scripts/vocabulary-prose-terms.txt --allow scripts/vocabulary-prose-allow.txt`: no listed word.
- `mkdocs build --strict` is not in `scripts/check.sh`, so not run.
- `tests/scripts/test_no_local_paths.py` after `git add`: 2 passed.
