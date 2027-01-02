# WP40-L1b: trace

The guide's fixed `play()` (WP40-T3, merged at gate pm15-32, `e0f12740d`) goes into the four level 1 games, test first. Each deploy is re-run and re-pasted, and G1.1's two dropped optional items are carried (`work-packages/briefs/wp40-l1b-brief.txt`). Worktree `../byoo-wt/WP40-L1b`, branch `WP40-L1b`, at `d0fe257ab`. Written Fri 01 Jan 2027, 19:27.

## Read

`AGENTS.md`; the brief and the three common briefs it names; `work-packages/WP40-T3-trace.md`; `docs/guides/tool_library.py` and the `play()` paragraph of `docs/guides/simple-game.md`; `tests/guides/test_tool_library.py`; `Reply`, `Permissible`, `Refusal` and `refused` in `spec/functional/base.py`; the four games, their tests, READMEs and DEPLOY.md files; G1.1's trace (the two dropped items) and `WP40-decisions.md` rows 18:48; the contracts' Version lines (`parts.md`, `couplings.md`, `bindings.md`, `adapter.md`).

## Calls, each with its reason

1. **The fixed logic, in each game's own names.** Each game's line now comes from `seen["reply.result"]`. It gives the decision in the base's words (admitted, admitted with a warning, refused) and the first reason where there is one. It adds "and <state>" where a move was made, and the case's stage only for a case of the game (`ISSUES`, `CASES`, `tuple(ITEMS)`; tuple membership, so a list needs no hash). `Refusal` left each game's imports.
2. **The crate relay's words live in `said(reply)`**, since its `play()` returns the `Reply` itself. The fix goes into `said()`. It shows no stage, since the chain's stage is always *running*.
3. **The firm keeps its own reason format**, "kind: names" (for example "not admissible: qualified"), since its core tests tell the two MUST guards apart by name. A warning, which is (kind, name), prints the same way. Refusal entries with no kind are skipped, so a refusal with no reasons says "refused" alone.
4. **No SHOULD guard in any of the four.** The guild, the crate relay, the media outlet and the firm declare MUST guards only, so no move of theirs can be admitted with a warning, and no test of one is written. The logic that says a warning is copied unchanged from the guide, which tests it.
5. **What fails on the old `play()`, game by game.** A refusal with no reasons (a card reader giving `base.SKIPPED`) crashed all four with `IndexError`. A move with no result did not crash the old code, which said "admitted" for any `Permissible`. What fails there is the line with a result, which must now say "and applied"; the no-result half, "admitted" alone, holds on both. A malformed case (a list) was refused, not crashed, in the guild, the media outlet and the firm, but the old line showed a stage for it ("['i1'] is open"). Now it gets the refusal alone. In the crate relay a malformed order was already refused cleanly by the old `said()`. Those tests failed on the old code only because `opened()` expects "admitted and applied".
6. **G1.1's two optional items.** The guild's docstring names the contract Versions on dev now (C-P1 0.7, C-P2 0.8, C-K2 0.6, C-B4 0.2, C-B5 0.22, checked against the Version lines). It now also names C-P1, the world model it fills. Its DEPLOY.md says the environment must already be installed (`uv sync --frozen`), and that installing it is not counted.
7. **Deploy paths.** Each deploy was re-run with its DEPLOY.md's own commands. The only change is the scratch folder, now under `WP40-L1b` as the brief requires, and each record says so. Every deployed copy is byte-identical to the committed file (`cmp`, 19:27).

## Test first

Red runs, before the code change (the lines that matter; each saved in the scratchpad's `WP40-L1b` folder):
```
Fri Jan  1 19:24:18 EST 2027   (guild)
E       IndexError: tuple index out of range
E       assert "refused (mal...'i1'] is open" == 'refused (malformed draft)'
8 failed, 8 passed in 0.18s
Fri Jan  1 19:24:41 EST 2027   (crate relay)
E       AssertionError: assert 'admitted' == 'admitted and applied'
E       IndexError: tuple index out of range
14 failed, 4 passed in 0.12s
Fri Jan  1 19:24:56 EST 2027   (media outlet)
E       IndexError: tuple index out of range
E       AssertionError: assert 'refused (mal... is not begun' == 'refused (malformed draft)'
5 failed, 3 passed in 0.08s
Fri Jan  1 19:25:15 EST 2027   (firm)
E       IndexError: tuple index out of range
E       AssertionError: assert 'refused (mal...is unassigned' == 'refused (mal...raft: assign)'
7 failed, 12 passed in 0.10s
```
The rest of each red run is the existing assertions, which now expect "admitted and applied". The firm's first two attempts at the fix raised `AttributeError` (reading `refusals` on a `Permissible`, then `warnings` on a `Refusal`). The third, an if/else, passed.

## Deploys and pastes

| Game | Run | File lines (was) | Files | Commands |
|---|---|---|---|---|
| guild | 19:25:51 | 93 (86) | 1 | 6 |
| crate relay | 19:25:55 | 212 (209) | 1 | 4 |
| media outlet | 19:25:59 | 145 (140) | 1 | 3 command lines |
| firm | 19:26:03 | 126 (118) | 1 | 4 |

Each README's command output and `-v` test run were re-pasted whole in the form it already used (guild 19:26, crate relay 19:26, media outlet 19:26, firm 19:27).

## Lines

318 added, 185 removed (503 changed), in 16 files. Python: 158 added, 36 removed. The rest is the DEPLOY and README re-pastes, most of them the crate relay's 30 weekly rows. This trace is beside the count.

## Checks
```
Fri Jan  1 19:27:29 EST 2027
$ PYTHONPATH=spec:tests uv run --frozen pytest -q -p no:cacheprovider notes/mission-3/games/guild/level1/tests
16 passed in 0.17s
$ PYTHONPATH=spec:tests uv run --frozen pytest -q -p no:cacheprovider notes/mission-3/games/supply_chain/level1/tests
18 passed in 0.12s
$ PYTHONPATH=spec:tests uv run --frozen pytest -q -p no:cacheprovider notes/mission-3/games/media_outlet/level1/tests
8 passed in 0.06s
$ PYTHONPATH=spec:tests uv run --frozen pytest -q -p no:cacheprovider notes/mission-3/games/firm/level1/tests
19 passed in 0.08s
$ uv run --frozen ruff format --check notes/mission-3/games
23 files already formatted
$ uv run --frozen ruff check --no-force-exclude notes/mission-3/games
All checks passed!
$ uv run --frozen python scripts/check_vocabulary.py --terms scripts/vocabulary-prose-terms.txt --allow scripts/vocabulary-prose-allow.txt
vocabulary: no listed word in <worktree>/spec, <worktree>/tests, <worktree>/notes/mission-2/architecture/contracts, <worktree>/notes/mission-3, <worktree>/notes/directions (13 terms, 43 allowed hits)
$ git diff --exit-code dev -- spec tests MISSION-3.md pyproject.toml uv.lock
exit 0
```
A grep of the added lines for the words in `scripts/vocabulary-prose-terms.txt` found none.

After `git add`, Fri Jan  1 19:28:10 EST 2027: `uv run --frozen pytest -q -p no:cacheprovider tests/scripts/test_no_local_paths.py`, 2 passed.

## Review fix (PM15's round)

Written Fri 01 Jan 2027, 19:37 (EST). The fresh review passed with two fixes, made as PM15 gave them.

1. **The firm's reason that names nothing.** A refusal whose names are empty printed `refused (malformed draft: )`. Test first: `play("tok-ann", None, "w1")` must say `refused (malformed draft); w1 is unassigned`. Before the code change (19:36:37): `1 failed, 18 passed`. `firm.py` now prints "kind: names" only when there are names, and the kind alone otherwise. `main()`'s output is unchanged. The deploy was re-run at 19:36:51 in `WP40-L1b/deploy-firm-r2`: same output, exit 0, copy byte-identical. DEPLOY.md now says 127 lines (was 126), with the re-run's time. The README's test run was re-run at 19:36, and only its timing line changed (0.07s to 0.08s).
2. **The guild's docstring** now says the Versions are those "on dev before WP40-T4's revisions", since the game rests on C-P2.6 at 0.8.

Lines: 11 added, 9 removed (20 changed), under the 60 stop.

Checks, Fri Jan  1 19:37:02 EST 2027: guild 16 passed, crate relay 18, media outlet 8, firm 19; `ruff format --check` 23 files already formatted; `ruff check --no-force-exclude` all checks passed; the vocabulary check found no listed word (13 terms, 43 allowed hits); R-9's diff exit 0.
