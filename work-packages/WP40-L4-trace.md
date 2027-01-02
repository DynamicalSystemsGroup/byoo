# WP40-L4 trace: the firm's friction log

Writer for PM15, on branch `WP40-L4` in worktree `byoo-wt/WP40-L4`, cut from WP40-G4.3's tip `b67c5c960` (the ACE: the friction logs are the critical path). Briefs: `work-packages/briefs/wp40-l4-brief.txt` and `wp40-l-common.txt`. Documents only; no game code.

## Calls

Each time is a `TZ=America/New_York date` reading taken at the call or the first one after it.

| Time (America/New_York) | Call | Why |
|---|---|---|
| Fri 01 Jan 2027, 23:07 | Worktree cut from `b67c5c960` | The brief |
| 23:11 | **G4 has no trace of its own.** Its notes are carried in G4.1's trace ("Level 2, carried from G4"), as default 18 says. The log gathers them from there | `git log --all -- work-packages/WP40-G4-trace.md` is empty |
| 23:11 | **Every friction note gathered and merged into 26 rows.** C-K1.4 is merged into the actor row (L4-6), since T1 met both. Sequencing is merged into the stale row (L4-9). The engagement's placement is merged into base defect 15's row (L4-1). The game's own 09:55 fixes (an unhashable assignee, hours that are not a number) are review fixes to game code, not contract friction, and get no row. The amounts row (L4-23) stands for them, with base defect 34 | One row per finding, duplicates merged |
| 23:11 | **Level 2's and 3's "said plainly" for a metric over an unreadable roster is corrected.** The guards read it as cannot be determined, while the metric reads it as malformed measure output (`test_firm_level2.py` line 93, `test_firm_level3.py` line 180), because `spec/`'s `inputs` gives None. That is base defect 29's face (L4-11) | The candidate's item 29; `spec/logical/oracles.py` |
| 23:11 | **The firm meets C-K7.4.** `Coupling.facts` is tested at assembly only (`spec/logical/declarations.py`, lines 113 to 127). At run time only the answer's schema is applied (`spec/logical/components.py`, `ask`, line 451). So `conflict_check` (`level3/firm3.py`, lines 203 to 210) tests the matters' shape itself. The log cites L1's page and writes none | The L4 brief |
| 23:12 | **One new D-4 page, `trades/c-p5-5-granted-scope.md`**, for L4-7, stopping at rung 1 with no contract text. T1's page covers the actor in a guard, not delegation (checked by grep: it names C-P5.5 only as future scope) | R-6; the G4.2 review's placement, PM15's record at 21:11 |
| 23:12 | The page notes for the ACE that WP37's amendment 6 (a) could read the rung 1 pick as rung 0, since its pieces are all declarations in the firm's own slots. It keeps the review's placement; the rung is with the ACE | Said once, with no change |
| 23:15 | The common brief changed on disk: the unit list is frozen. No new `spec/` defect is found here, so nothing is sent for a number | The brief as it now stands |
| 23:15 | **The kinds re-judged on the ACE's rule** (PM15's message): the kind judges the contract. L4-1, L4-6 and L4-17 become said with effort, and L4-11, L4-24 and L4-25 said plainly, each with its base defect (or T3) in "where it went". Only L4-15, a contract silence, stays a defect. The sum is now 14, 10, 1 and 1 | The ACE's rule |

## What I read

AGENTS.md; both briefs; `WP40-scope-of-work.md` whole (D-3, D-4, R-5, R-6, R-11, "Good enough", defaults 7, 8 and 15); `wp40-common.txt` and `wp40-g-common.txt`; the firm's spike whole; the traces of G4.1, G4.2 and G4.3, with their friction notes, "Left for level 2", "Left for level 3" and "Left for the friction log"; G4's commit `a7796a41f` (its stat); the README; `WP40-decisions.md`'s rows for T1 to T6 and the firm's reviews, on this tip and on dev (22:40 to 23:06); MISSION-3-decisions' 16:50 to 16:52 rows; `candidate.md` section 4 on dev (base defects 1 to 34); the trades pages `c-p2-6-actor.md`, `c-p2-6-prior.md` and `update-inputs.md` (for the pages' shape); C-P5, C-K1.4, C-K1.5, C-K7.4, C-B1.7, C-B4, C-B5.27 and C-P2.6 in the contracts; `level1/DEPLOY.md` and the fishery's; level 2's and level 3's records and coupling code; `spec/logical/declarations.py` (`Coupling`), `components.py` (`ask`) and `oracles.py` (`inputs`); WP37's amendments 5 and 6; `WP40-T3-trace.md`'s head.

## Checks, at 23:15

```text
$ uv run --frozen python scripts/check_vocabulary.py --terms scripts/vocabulary-prose-terms.txt --allow scripts/vocabulary-prose-allow.txt
vocabulary: no listed word in spec, tests, notes/mission-2/architecture/contracts, notes/mission-3, notes/directions (13 terms, 43 allowed hits)
$ grep -i each word of scripts/vocabulary-prose-terms.txt in the two documents   # no output
$ uv run --frozen ruff format --check notes/mission-3/games/firm notes/mission-3/games/trades
17 files already formatted
$ git diff --exit-code $(git merge-base origin/dev HEAD) -- spec tests MISSION-3.md pyproject.toml uv.lock ':!tests/guides'
exit 0
```

The vocabulary line is shown with the worktree's paths made relative. `test_no_local_paths` is run after `git add` and pasted below.

## Pages written or cited

- Written: `notes/mission-3/games/trades/c-p5-5-granted-scope.md` (L4-7, rung 1).
- Cited: `c-p2-6-actor.md` (T1; L4-6), `c-p2-6-prior.md` (T2; L4-2), `c-k7-4-fact-schema.md` (L1's, not yet on this tip; L4-15); `work-packages/WP40-T3-trace.md` (L4-25).
- Base defects cited: 15, 16, 17, 18, 29 and 34. None new.

## For the PM

- **The firm's C-K7.4 case, for L1's page.** The conflict check declares schemas for `client`, `adverse` and `matters`, and one for its answer. Only the answer's is applied in play. So the coupling's own function tests that the matters are a mapping of sets of names, and answers cannot be determined otherwise (`level3/firm3.py`, lines 203 to 216; tests `test_matters_not_sets_of_names_cannot_be_determined_never_a_substring_match` and `test_the_conflict_check_with_the_matters_unreadable_refuses_never_a_crash`).
- **The README's level 3 figures predate round B:** 363, 9 and 245 lines (617), where the tree has 366, 9 and 246 (621). The log gives the tree's numbers and says so. It does not edit the README.

```text
$ uv run --frozen pytest tests/scripts/test_no_local_paths.py -q   # after git add
2 passed in 0.71s
```

## Round A (PM15, from the fresh review)

| Time (America/New_York) | Call | Why |
|---|---|---|
| 23:24 | Eight items applied. (1) Realisation and collection dropped from the concepts table: they are S13's, not the 16:50 rows'. (2) The granted scope's state is left out for simplicity. (3) The rung 1 placement is reattributed to the G4.2 review, as PM15 recorded it at 21:11, not to an ACE ruling. (4) Section 2 says the core needed no actor in a guard at level 1. (5) L4-23 is grounded in C-K2.3 and C-B5.9. (6) Level 3's figures are G4.3's tip `354ee5482` (366, 9 and 248; 623; 42 cases), with its `git diff --stat` re-run against that tip. (7) "R-4's two refusals (L4-4)". (8) L4-15 cites C-K7.4 0.6 and base defect 35. L4-7's rung is left for the ACE | PM15's round A |

## Round B (PM15, on the ACE's ruling)

| Time (America/New_York) | Call | Why |
|---|---|---|
| 23:25 | *Cannot be said* is kept for a finding that needs rung 2 or 3; the log's "How to read" says so. L4-7 is re-picked at rung 0: grant and withdraw moves, a scope kind in the practice records and a MUST guard over the actor, all declarations in the firm's own slots or the existing adapter (the guild's F-7 and N3 as precedents). The page stops at rung 0 with its guide line named, not applied; base defect 18 stays as the `spec/` cost beside it, and round A's reattribution of 21:11 is kept. L4-7 is said with effort (rung 0); section 5, the concepts table and the sum (14, 11, 0, 1) follow. Section 2's doubled sentence from round A is made one | The ACE's ruling, relayed by PM15 |
