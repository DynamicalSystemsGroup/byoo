# WP40-L2: trace of the supply chain's friction log

The unit writes the crate relay's friction log (WP40 D-3; R-5, R-6, R-11; defaults 7 and 8) and the D-4 page its findings owe, under `work-packages/briefs/wp40-l2-brief.txt` and `wp40-l-common.txt`. Worked in the worktree `WP40-L2`, on branch `WP40-L2`, cut from WP40-G2.3's tip `129c5317f`, on Fri 01 Jan 2027 from 23:10 (`TZ=America/New_York date`). No game code was written, no node was run, no network was called, and no private source or reference clone was opened.

## What was read

`AGENTS.md`; the two briefs, with `wp40-common.txt` and `wp40-g-common.txt`; `WP40-scope-of-work.md` whole (frozen at amendment 2); `spike.md` whole; the traces of G2.1, G2.2 and G2.3 whole, with their 30 friction notes and G2.3's "Left for the friction log" (G2's own notes are carried in G2.1's; no G2 trace exists); the README's three level sections; level 3's coupling, window and measure; `WP40-decisions.md`, the rows for T1 (18:37, 18:43), T2 and T5 (19:00, 19:01, 19:19, 19:21, 19:27), T4 (18:55), T6 (21:03, 21:08), the supply chain's reviews (18:49, 21:08, 22:41, 23:03) and the rows from 22:40 to 23:06 on dev; `candidate.md` section 4, base defects 13 to 34; the pages in `trades/` (T1, T2, T5), their heads and forms; in the contracts, C-K7 whole, C-K2.3, C-K3's clauses, C-P1.2, C-P1.8, C-P1.13, C-P3's interface and C-P3.8, C-K6.4, C-P4.5, C-P6; WP37's ladder (defaults 5 and 6); `docs/guides/simple-game.md`'s line on metrics.

## Calls, each with its reason

1. **A `spec/` lag counts as a defect** (23:10). The common brief's kinds say a defect is the contract contradicting itself or the glossary, or silent; its page rules treat a `spec/` defect already numbered as a defect citing its number, and the brief names note 26 as base defect 31. So each note where `spec/` lags a clause the contract states is of kind defect, with its number: notes 9 (22), 11 (33), 14 (17), 17 (29), 20 (13), 22 (21), 26 (31), and G2.2's review F2 (23). The writers had marked most of them *said with effort*; the judgement cell says how the game says it meanwhile.
2. **Note 11 is base defect 33.** C-P1.2 names one authority per kind, and base defect 33 records that `spec/`'s declaration has no form for a kind's authority. The game holds demand's authority by convention.
3. **Merged:** note 5 into F-2 (the week's close and its name), note 16 into F-11 (the levels' change), note 19 into F-17 (what each role may see). Added from the reviews: G2.2's F2, the assessment before the role check (base defect 23's face), and G2.3's overflow, whose `spec/` face is base defect 34. 29 rows.
4. **Note 6, the window: a D-4 page, short, at rung 0.** G2.3 left the choice to L2 (a guide line or a page); the G2.2 review's row (21:08) named a page as owed. The page records the ladder and stops at rung 0; the guide line is proposed on it and in the log, for the PM to place.
5. **Note 24:** said with effort, as the ACE's 22:40 row leaves it; the guide line is proposed in the log's "Guide lines owed".
6. **Note 30, C-K7.4:** no page of mine; the row cites L1's page, `trades/c-k7-4-fact-schema.md`, and this game's case is below, for the PM to pass on.
7. **Note 13 stays said with effort** though C-P1.13 sends a length to a posterior guard: the guard runs only at the close, which is how note 30's empty mail reaches the coupling at an order's check.
8. **No new `spec/` defect for the candidate's list.** Note 25's never-called `Condition` function is a one-line cost the contract does not ask for and does not contradict; it stays said with effort.

## Round A: the kind of a `spec/` lag (the ACE's ruling, passed by PM15)

Call 1 is reversed. The kind judges the contract: where the contract says a thing and `spec/` lags, the row is said plainly or said with effort by what the designer had to do, with its base defect in "where it went"; defect is kept for the contract's own failure. F-18 (13) becomes said plainly; F-8 (22), F-10 (33, confirmed), F-13 (17), F-15 (29), F-16 (23), F-20 (21) and F-24 (31) said with effort. F-28, C-K7.4's silence, stays a defect. The sum is now said plainly 11, said with effort 17, cannot be said 0, defect 1. The two guide lines (F-5, F-22) go to phase 5's guides and are listed on WP40-K's cross-case page; no unit carries them.

## For L1's page

**The crate relay's case for C-K7.4.** Level 3's order-up-to coupling (`level3/crate_relay_l3.py`, `coupling` and `up_to`) reads each echelon's books, each fact with a declared schema: a pipeline of whole numbers for a mail or a road, a whole number for a count. Before G2.3's round A, a mail of `()` or a road of `(6, "x")` set from outside reached the rule unchecked: both pass C-P1.13's shape check (each is a tuple), so C-K2.3's "cannot be determined" for a wrong-shaped observation does not catch them, and `spec/`'s `ask` tests the answer's schema but never the facts'. The rule indexed the empty mail or summed the `"x"` and raised, so the order's SHOULD guard warned with a code failure naming the coupling: blame put on what answers (C-K7.5, "a fault in what answers") for a value the world gave. Level 3 now tests each fact against its schema inside the answer, and the mail's length by hand, and answers cannot be determined; the guard warns with that (`test_a_malformed_fact_leaves_the_coupling_undetermined_not_failed`, two parameters). So the designer applies the declared schemas the base carries but does not use. The game's reading: the contract is silent where the game forces an answer, and the answer that fits C-K7.3 (an unknown fact is given as cannot be determined) and C-K2.3 (a wrong-shaped observation reads cannot be determined) is that a fact outside its declared schema is given to the coupling as cannot be determined, or the coupling not called and its condition read as cannot be determined with the reason, never a code failure. The empty mail adds a point: a pipeline's length is not a shape (C-P1.13), and the posterior MUST that checks it runs only at the close, so a coupling's fact schema is the one place an order's check could carry it, if the base applied it.

## Checks

Run at 23:12 on the files to be staged, and after staging at 23:13.

```text
$ uv run --frozen python scripts/check_vocabulary.py --terms scripts/vocabulary-prose-terms.txt --allow scripts/vocabulary-prose-allow.txt
vocabulary: no listed word in <byoo>/spec, <byoo>/tests, <byoo>/notes/mission-2/architecture/contracts, <byoo>/notes/mission-3, <byoo>/notes/directions (13 terms, 43 allowed hits)
$ grep -n -i -w -f <(the terms file's words) friction.md c-p3-window.md
(no hit)
$ uv run --frozen ruff format --check notes/mission-3/games/supply_chain notes/mission-3/games/trades
17 files already formatted
$ uv run --frozen pytest -p no:cacheprovider tests/scripts/test_no_local_paths.py -q
2 passed
$ git diff --exit-code $(git merge-base origin/dev HEAD) -- spec tests MISSION-3.md pyproject.toml uv.lock ':!tests/guides'
(empty; exit 0)
$ git diff --cached --numstat
68	0	notes/mission-3/games/supply_chain/friction.md
35	0	notes/mission-3/games/trades/c-p3-window.md
76	0	work-packages/WP40-L2-trace.md
```

The count: 103 lines of documents (the log 68, the page 35), with this trace beside. The log's lines are long, one table row each.

The levels' change, between the levels' last commits (the log's R-11 section):

```text
$ git diff --stat 852fdd929 9c6a4584e -- notes/mission-3/games/supply_chain/level1
 .../mission-3/games/supply_chain/level1/DEPLOY.md  |  45 +++++
 .../games/supply_chain/level1/crate_relay.py       | 212 +++++++++++++++++++++
 .../games/supply_chain/level1/tests/conftest.py    |   8 +
 .../level1/tests/test_crate_relay_l1.py            | 127 ++++++++++++
 4 files changed, 392 insertions(+)
$ git diff --stat 9c6a4584e 4d21418d0 -- notes/mission-3/games/supply_chain
 notes/mission-3/games/supply_chain/README.md       |  87 +++++++
 .../games/supply_chain/level2/crate_relay_l2.py    | 258 +++++++++++++++++++++
 .../games/supply_chain/level2/tests/conftest.py    |   9 +
 .../level2/tests/test_crate_relay_l2.py            | 183 +++++++++++++++
 4 files changed, 537 insertions(+)
$ git diff --stat 4d21418d0 2bd48c76e -- notes/mission-3/games/supply_chain
 notes/mission-3/games/supply_chain/README.md       | 106 +++++++
 .../games/supply_chain/level3/crate_relay_l3.py    | 323 +++++++++++++++++++++
 .../games/supply_chain/level3/tests/conftest.py    |   9 +
 .../level3/tests/test_crate_relay_l3.py            | 220 ++++++++++++++
 4 files changed, 658 insertions(+)
$ git diff --stat 9c6a4584e 2bd48c76e -- notes/mission-3/games/supply_chain/level1
(empty: levels 2 and 3 edit no line of level 1)
$ git diff --stat 4d21418d0 2bd48c76e -- notes/mission-3/games/supply_chain/level2
(empty: level 3 edits no line of level 2)
$ git diff --stat f253873d8 9c6a4584e -- notes/mission-3/games/supply_chain
 notes/mission-3/games/supply_chain/README.md       | 104 +++++++++++----------
 .../mission-3/games/supply_chain/level1/DEPLOY.md  |  22 ++---
 .../games/supply_chain/level1/crate_relay.py       |   9 +-
 .../level1/tests/test_crate_relay_l1.py            |  20 +++-
 4 files changed, 87 insertions(+), 68 deletions(-)
```

The last is WP40-L1b's copy of the guide's fixed `play()` into level 1, not an edit forced by a higher level.

## Pages written or cited

- **Written:** `notes/mission-3/games/trades/c-p3-window.md` (F-5, rung 0; a guide line proposed).
- **Cited:** `trades/c-p2-6-prior.md` (T2; F-7), `trades/update-inputs.md` (T5; F-8), `trades/c-p2-6-actor.md` (T1; the allocation section), and L1's `trades/c-k7-4-fact-schema.md` (F-28), not yet in this tree.
- **Base defects cited, no page:** 13 (F-18), 17 (F-13), 21 (F-20), 22 (F-8), 23 (F-16), 29 (F-15), 31 (F-24), 33 (F-10), 34 (F-29).
