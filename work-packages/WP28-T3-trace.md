# WP28-T3: trace

The ACE's call, `work-packages/WP28-decisions.md`, Fri 01 Jan 2027, 19:46 (1), approving WP28-T3 after T2 on the two findings of WP28-T1's review (19:45). Both are wording, the ACE's, and no clause's meaning moves. Brief: `work-packages/briefs/wp28-t3-brief.txt`. Worktree `byoo-wt/WP28-T3`, branch `WP28-T3`, made from `dev` (C-P2 0.10, C-K4 0.6). Written on Fri 01 Jan 2027, 20:10 to 20:12 (`TZ=America/New_York date`).

## The changes

| # | Clause | Old text | New text | Source |
|---|---|---|---|---|
| 1 | C-K4.5 (`couplings.md`) | "and never for a listing (settled point 14);" | "and never for a listing (C-B5's settled point 14);" | The ACE's call, WP28-decisions, 19:46 (1); T1's review, 19:45 |
| 2 | C-P2.6, test form (`parts.md`) | "Run with the role check stubbed to allow and to refuse: same result." | "Run with the role check stubbed to allow and to refuse, a recording stub holding the estimate's and each coupling's answers fixed: the stub receives the same inputs, and the result is the same." | The ACE's call, WP28-decisions, 19:46 (1); T1's review, 19:45. The brief's text, in C-B5.8's wording, replaces the sentence whole, so it fits with no other word changed |

Versions, each with a Revision line in its file's bold form: C-K4 0.6 to 0.7, C-P2 0.10 to 0.11. The design README's contracts table follows.

## Checks

All run in the worktree after `git add` of the four files, on Fri 01 Jan 2027, 20:11:

- `tests/scripts/test_trade_studies.py`, `test_design_record.py`, `test_no_local_paths.py`, `test_record_pointers.py` and `tests/contract_examples`: 352 passed, 14 xfailed.
- `ruff format --check` on the two contract files, the design README and this trace: already formatted.
- `scripts/check_vocabulary.py --terms scripts/vocabulary-prose-terms.txt --allow scripts/vocabulary-prose-allow.txt`: no listed word.
