# WP40-K: trace of the cross-case page and the records

The unit writes WP40's D-5, `notes/mission-3/games/README.md`, and WP40's row in `work-packages/INDEX.md`, under `work-packages/briefs/wp40-k-brief.txt` and `wp40-common.txt`. Worked in the worktree `WP40-K`, on branch `WP40-K`, cut from dev at `135ec5eb1`, on Fri 01 Jan 2027 from 23:27 (`TZ=America/New_York date`). No code was written, no node was run, and no private source or reference clone was opened. The games' branches were read only with `git show`.

## What was read

`AGENTS.md`; the K brief and the common brief; `WP40-scope-of-work.md` whole (frozen at amendment 2); `WP40-decisions.md`, rows 17:16 to 23:27, those from 22:00 whole; `MISSION-3-decisions.md` 18:52, 18:54 and 19:30; the four friction logs at their final tips: L1 `1789872be`, L2 `55a46ce67`, L3 `4c57c84c7`, L4 `25d04f596`; the level 3 games' READMEs, headers and test names at `ea51072a1` (G1.3b's final tip), `129c5317f`, `696cb2530` and `354ee5482`; `fishery/DEPLOY.md` (G0); WP36's `closure/README.md` and `closure/fishery/README.md` (E1b, E2), `declaration.py` and `slots.py`; `tests/contract_examples/fishery.py`'s docstring; the phase 2 record's Diversity table; `candidate.md` section 4's headings, 1 to 36; the design README's contracts table; WP28-T2's commit `26ef4829d`, for T5's Versions; the spikes' Ostrom sources; the glossary's *game profile*; `MISSION-3.md` R-20 and R-21; `tests/scripts/test_record_pointers.py`.

**Sources read for the fishery** (Fri 01 Jan 2027, all public): McGinnis's IAD guide, version 2h (sections 7, 8.2.4, 15.2 and 17, as text extracted from the PDF); Schlager and Ostrom's working paper R92-7 from the Digital Library of the Commons (whole, as extracted text; the lobster case and the Monhegan closed season); FAO's Technical Guidelines No. 4, sections 1 and 3 (HTML). The downloads sit in the session scratchpad and were read as text only.

## Messages from the PM

1. L1's final tip is `1789872be` (34 rows: 17, 16, 0, 1; F-35 is base defect 36; base defect 16 widened). Use G1.3b's reviewed tip `bb5f2003d` for the level figures.
2. G1.3b's round A is in at `91b8b9cdc`, to use in place of `bb5f2003d`.
3. G1.3b's final tip is `ea51072a1`: round B adds 5 test lines, and the README figures are unchanged. Rerun: `git diff --numstat 91b8b9cdc ea51072a1` gives the tests +4 −1 (and the G1.3b trace +4).

## Calls, each with its reason

1. **The nearest-example column becomes the nearest other case** (23:33). Phase 2's column names an example under `spec/`. No source pairs these cases with one, and naming the nearest of the five shows R-7's "no two share both" directly.
2. **Game profile given by the slot columns, plus one paragraph per level.** At level 3 all five are full games, so the profile is read at each level, and the diversity rests on world models and rules.
3. **Lines added are split from the README** in section 4, so that the five rows count alike. The guild's log folds the README into its totals, so its per-file figures are split here. The firm's log gives no README figure, so none is shown.
4. **The guild's level 3 is rerun** at `ea51072a1`: `git diff --numstat 3748abbb3^ ea51072a1 -- notes/mission-3/games/guild` gives 538 added to the game and 315 to the tests (853), the README +95 −1, and nothing under `level1/` or `level2/`.
5. **The fishery's level 3 is counted on dev**: `wc -l` over `closure/fishery/*.py` (6 files, 1,738) and `tests/*.py` (7 files, 1,406) gives 3,144 in 13 files, and the README 510. The contract example's last commit is WP27's (`git log -- tests/contract_examples/fishery.py`), so WP36 edited none of level 1.
6. **The sums by kind are recounted from the logs' tables**, by the kind cell: guild 17/16/0/1, supply chain 11/17/0/1, media outlet 14/16/0/1, firm 14/11/0/1. The firm's two plain rows with a suffix, L4-22 and L4-26, are counted as plain. All four: 120 rows, 56, 60, 0, 4. These match each log's own sum line and the PM's 23:27 row.
7. **"25 of the 60"** counts the rows said with effort whose "where it went" names a base defect, read from the same tables: guild 7, supply chain 9, media outlet 5, firm 4.
8. **T5's Versions** are taken from WP28-T2's commit (C-P2 0.9 to 0.10, C-B5 0.24 to 0.25), not from T5's review row. That row named them before WP28-T1 renumbered C-B5.
9. **A fifth guide line**, the media outlet's row 15 (a measure with no input returns the unknown mark), is listed beside the four the brief names, since L3 marks it as a guide line.
10. **Base defect 28 is listed for the fishery's deploy**, the one `spec/` lag a fishery unit met in WP40 (G0, 21:03).
11. **The trades pages on the L branches** (`c-p3-window.md`, `c-p2-stage-by-reading.md`, `c-p5-5-granted-scope.md`, `c-k7-4-fact-schema.md`) are cited by path. They reach dev with the L units' gate. `test_record_pointers.py` reads only the contracts records and the functional spec, so the page's pointers do not enter it.
12. **INDEX row 40**: the state phrase is unchanged. The gates since pm15-34 are added from the decisions rows (pm15-37, pm15-38), and the units in work are listed. The PM's final list replaces them at the end.
13. **The framework's long name is not written**, since it contains a section 8 word. The page says "IAD", as McGinnis's title does.

## Checks

The vocabulary check, run after the page was written:

```text
$ uv run --frozen python scripts/check_vocabulary.py --terms scripts/vocabulary-prose-terms.txt --allow scripts/vocabulary-prose-allow.txt
vocabulary: no listed word in <worktree>/spec, <worktree>/tests, <worktree>/notes/mission-2/architecture/contracts, <worktree>/notes/mission-3, <worktree>/notes/directions (13 terms, 43 allowed hits)
```

A hand grep of the page, this trace and the INDEX row for the thirteen words found no hit.

```text
$ uv run --frozen ruff format --check notes/mission-3/games
39 files already formatted
$ uv run --frozen pytest tests/scripts/test_no_local_paths.py tests/scripts/test_record_pointers.py -q    # after git add
7 passed
$ git diff --exit-code $(git merge-base origin/dev HEAD) -- spec tests MISSION-3.md pyproject.toml uv.lock ':!tests/guides'; echo $?
0
```

The merge base is `135ec5eb1`.

## Round A (Fri 01 Jan 2027, 23:43)

K's fresh review passed with fixes, every figure, section 8's 21 rows, the Versions and the links rerun and held (PM15). Three lines of the page: section 5's "needed a contract change" narrowed to "reached rung 2", since T5 and C-K7.4 0.6 also changed contracts from findings; McGinnis's section 17 is pp. 23–24; "Collective choice sits above the table." INDEX row 40 lists the units as PM15 gave them, with gate pm15-42 to come. The checks below were rerun after `git add`: vocabulary clean, the hand grep no hit, `ruff format --check` 39 files formatted, `test_no_local_paths` and `test_record_pointers` 7 passed, R-9's diff empty.
