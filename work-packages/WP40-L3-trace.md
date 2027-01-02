# WP40-L3 trace: the media outlet's friction log

| | |
|---|---|
| **Unit** | WP40-L3, under `work-packages/WP40-scope-of-work.md` frozen at amendment 2; brief `work-packages/briefs/wp40-l3-brief.txt` with `wp40-l-common.txt` (PM15) |
| **Writer** | the L3 writer, worktree `byoo-wt/WP40-L3`, branch WP40-L3, cut from WP40-G3.3's tip `696cb2530` |
| **Written** | Fri 01 Jan 2027, from 23:11 (EST), times from `TZ=America/New_York date`; the reads and the probe came before the first time taken |

## Reads

AGENTS.md; the two briefs; the scope whole (D-3, D-4, R-5, R-6, R-11, "Good enough", defaults 7, 8 and 15); the spike's sections 3 to 6; the traces `WP40-S3-trace.md`, `WP40-G3.1-trace.md`, `WP40-G3.2-trace.md` and `WP40-G3.3-trace.md` whole, each with its friction notes and what it left; the game's README; `WP40-decisions.md`'s rows for T1 to T6 and for G3.1's, G3.2's and G3.3's reviews, with dev's later rows to 23:06 (read by `git show dev:`); the three pages in `notes/mission-3/games/trades/`; `candidate.md` section 4 on dev (base defects 1 to 34); MISSION-3-decisions, 16:47 and 16:52; the clauses the rows cite (C-P1.9, C-P1.11, C-P2.6, C-P3.1, C-P3.5, C-P3.8, C-P4.4, C-P6.4, C-P6.8, C-K2.3, C-K6.6, C-K7.3 to C-K7.5, C-B1.7, C-B1.9, C-B1.16, C-B2.5, C-B3.2, C-B5.5, C-B5.6, C-B5.34); level 3's coupling and forecast, and `spec/`'s `Coupling`, `_facts`, `ask` and the forecast's call in `logical/components.py`. There is no `WP40-G3-trace.md`; G3's notes 1 to 6 are carried in G3.1's. L1's page `trades/c-k7-4-fact-schema.md` is not yet written on any branch, so it is cited by path.

## Calls, with times

| Time | Call |
|---|---|
| before 23:11 | Probe in the scratchpad (`WP40-L3/`), a copy of the game: level 3's coupling with its own re-test removed, revoke on `m2` with `sub` read as `"bogus"` and as `42`. With the re-test: both *refused (cannot be determined)*. Without it: both *refused (not admissible)*; a spy on what answers shows `sub` given raw as `'bogus'`, and `42` given as `Undetermined` (the shape). So C-K7.3 holds for the shape, and the declared fact schema is never applied (row 26b) |
| 23:11 | Rows gathered: 31 from notes 2 to 32, note 26 split into 26 and 26b, notes 1 and 19 kept out of the table as not about a contract. Note 28 said plainly (C-P3.8 requires no potential); note 30 said with effort at rung 0; note 32 a defect, base defect 13 (corrected in round A: said with effort, a `spec/` lag under a plain contract); note 11's `spec/` side read as base defect 10's simplest-game change |
| 23:11 | Level changes measured by `git diff --stat` and `--numstat` between `6e201ad0d`, `9c6a4584e`, `e3f1eabb7` and `696cb2530` on the game's folder (below) |
| 23:11 | No D-4 page written: no row is *cannot be said*; rows 13 and 32 are numbered base defects; row 26b cites L1's page and goes to the PM as a case |

## The levels' diff, pasted

```text
$ git diff --numstat 6e201ad0d 9c6a4584e -- notes/mission-3/games/media_outlet
59	0	notes/mission-3/games/media_outlet/README.md
41	0	notes/mission-3/games/media_outlet/level1/DEPLOY.md
145	0	notes/mission-3/games/media_outlet/level1/media_outlet.py
8	0	notes/mission-3/games/media_outlet/level1/tests/conftest.py
110	0	notes/mission-3/games/media_outlet/level1/tests/test_media_outlet_level1.py
$ git diff --numstat 9c6a4584e e3f1eabb7 -- notes/mission-3/games/media_outlet
91	0	notes/mission-3/games/media_outlet/README.md
302	0	notes/mission-3/games/media_outlet/level2/media_outlet2.py
8	0	notes/mission-3/games/media_outlet/level2/tests/conftest.py
153	0	notes/mission-3/games/media_outlet/level2/tests/test_media_outlet_level2.py
$ git diff --numstat e3f1eabb7 696cb2530 -- notes/mission-3/games/media_outlet
105	1	notes/mission-3/games/media_outlet/README.md
413	0	notes/mission-3/games/media_outlet/level3/media_outlet3.py
8	0	notes/mission-3/games/media_outlet/level3/tests/conftest.py
233	0	notes/mission-3/games/media_outlet/level3/tests/test_media_outlet_level3.py
$ git diff --stat 4a2795831 9c6a4584e -- notes/mission-3/games/media_outlet   # L1b's edit of level 1
 4 files changed, 73 insertions(+), 37 deletions(-)
```

## Pages written or cited

- Written: none.
- Cited: base defects 8, 10, 13, 15, 16, 17, 21 and 29 (`notes/mission-3/design/candidate.md` section 4); L1's `notes/mission-3/games/trades/c-k7-4-fact-schema.md` (row 26b); the closure's gap 2 (row 30). T1 to T6's pages bear on no row.

## For the ACE, through the PM

- Row 26b, C-K7.4: the case in `friction.md` section 6, for L1's page. If the page finds the contract silent, the gap is the ACE's.
- No `spec/` defect to number, no proposed contract text, no change of meaning.

## Checks

Run after staging, at the time shown; the root is shown as `$BYOO`.

```text
Fri Jan  1 23:13:01 EST 2027
$ uv run --frozen python scripts/check_vocabulary.py --terms scripts/vocabulary-prose-terms.txt --allow scripts/vocabulary-prose-allow.txt
vocabulary: no listed word in $BYOO/spec, $BYOO/tests, $BYOO/notes/mission-2/architecture/contracts, $BYOO/notes/mission-3, $BYOO/notes/directions (13 terms, 43 allowed hits)
$ uv run --frozen pytest tests/scripts/test_no_local_paths.py -q
2 passed in 0.42s
$ uv run --frozen ruff format --check notes/mission-3/games/media_outlet work-packages/WP40-L3-trace.md
14 files already formatted
$ git diff --cached --exit-code $(git merge-base origin/dev HEAD) -- spec tests MISSION-3.md pyproject.toml uv.lock ':!tests/guides'; echo exit $?
exit 0
$ git diff --cached --numstat
90	0	notes/mission-3/games/media_outlet/friction.md
55	0	work-packages/WP40-L3-trace.md
```

## Round A (PM15, from the fresh review, on the ACE's ruling that the kind judges the contract)

At 23:18: row 13 said plainly and row 32 said with effort, each a `spec/` lag under a plain contract (base defects 16 and 13), row 32 naming round B's wider refusals; row 26b says C-K7.4 is silent on what a fact outside its schema meets at run time; note 19 and round B's faults named; the sum 14, 16, 0, 1; the L1b sentence adds the README's 37; section 5 cites L1's page for the one defect. Counted: 19 lines of `friction.md`; the trace beside. Checks after staging:

```text
Fri Jan  1 23:18:49 EST 2027
$ uv run --frozen python scripts/check_vocabulary.py --terms scripts/vocabulary-prose-terms.txt --allow scripts/vocabulary-prose-allow.txt
vocabulary: no listed word in $BYOO/spec, $BYOO/tests, $BYOO/notes/mission-2/architecture/contracts, $BYOO/notes/mission-3, $BYOO/notes/directions (13 terms, 43 allowed hits)
$ uv run --frozen pytest tests/scripts/test_no_local_paths.py -q
2 passed in 0.47s
$ uv run --frozen ruff format --check notes/mission-3/games/media_outlet work-packages/WP40-L3-trace.md
14 files already formatted
$ git diff --cached --exit-code $(git merge-base origin/dev HEAD) -- spec tests MISSION-3.md pyproject.toml uv.lock ':!tests/guides'; echo exit $?
exit 0
$ git diff --cached --numstat -- notes
8	11	notes/mission-3/games/media_outlet/friction.md
```
