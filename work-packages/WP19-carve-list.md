# WP19: the carve list

CARVE IN PROGRESS

What WP19 carves out of the specification and its tests, where each part was, what it became and the commit that did it, and which test ids go, move or are added. Scope: `WP19-scope-of-work.md` (D-1). Skeleton written by unit C0a on Sun 27 Dec 2026, 19:31 (New York); unit C0b fills the inventory and units C1 to C6 add the rows of their carves. The list holds no row for a carve that has not happened.

Reference commit Q: `aa7fbbf82ba81202be643bfc1ff82bf084ab2115`, the `dev` head the carve branched from: the last state of the specification, tests and records before the carve.

The first mission's engine (R-16): `b19acf7acd0160bd306f2b196932e102cd6e3462` (`b19acf7a`), the reference for the engine's code: units name what they reuse or learn from it, or say nothing fits.

**How to read old code.** Everything the carve removes or changes is at Q: `git show Q:<path>` prints a file (read it with the full hash above in place of `Q`), and `git ls-tree -r --name-only Q -- <folder>` lists a folder. To read the engine as the first mission accepted it, use the same commands at `b19acf7a`.

**The baseline.** `WP19-baseline-ids.txt` holds the 1,899 test ids that `uv run --frozen pytest --collect-only -q tests/functional tests/logical tests/physical tests/scripts` collects at Q, one per line, in collection order. Run at Q, those tests give 1,893 passed and 6 xfailed in 42.75 s, and `scripts/check.sh --checks` takes about 2.5 s. `tests/support/`, the emulated world's home, does not exist at Q.

**What checks the list.** `tests/scripts/test_carve_list.py` reads the rows against git and against the collected tests. Its own ids, which are not carve rows, are outside the comparison. The check that the collected ids equal the baseline as the rows change it is skipped while the marker line above is present; the last unit (C6) removes the marker line, and the check then runs.

**How a row is written.**

- Carved items: one row per item. Was at Q: each path in backticks, separated by `;`, a folder ending in a slash, with an optional line range after a colon (`path:10-40`); the first path is the one the checks read. Became: starts with `removed`, `moved to` (then each new path in backticks) or `reworded`. Removing commit: one commit in backticks, on `dev`, a descendant of Q, whose diff against its first parent touches the first path. Requirement ids touched: the ids, or a dash. Read at Q: a `git show Q:<first path>` command in backticks.
- Test ids: one row per id, the id in backticks (an id may hold spaces and backticks; the cell is read from its first backtick to its last), or a dash where there is none. Dispositions: `removed` (id at Q, a dash at head), `moved` and `re-id'd` (both, and different), `added` (a dash at Q, an id at head). A dropped parametrisation counts as removed and added. The carve item names the row of Carved items whose behaviour the id belongs to.

## Carved items

| Item | Was at Q | Became | Removing commit | Requirement ids touched | Read at Q |
|---|---|---|---|---|---|

## Test ids

| Id at Q | Disposition | Id at head | Carve item |
|---|---|---|---|

## Records: design or history

A record is history when its own status line says it is a dated review, sprint, trade-study record, audit, research note, decisions file or draft (default 7): not edited. The rest of the functional, logical, physical and architecture folders is design.

| File | Class | Reason from the file's own status line |
|---|---|---|

## Retired names

| Name or pattern | Meaning | Allowed places |
|---|---|---|

## Cross-imports the carve breaks

| Importer at Q | Imports | From | Fixed by |
|---|---|---|---|

## The one bind

Unit C1 fills this note: the one signature of `bind`, and what became of the kit-dependent copy that lets the listing read apart.

## Requirements: ruling for each

| Requirement | Ruling | Reason | Commit |
|---|---|---|---|

## Hand-off to the documentation

| Closing plan section 1 concept | Record it left | Page that will carry it |
|---|---|---|

## Totals

| Figure | At Q | At head | How counted |
|---|---|---|---|
