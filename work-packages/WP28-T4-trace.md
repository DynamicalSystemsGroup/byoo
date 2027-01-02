# WP28-T4: trace

The ACE's reading, `work-packages/WP36-decisions.md`, Fri 01 Jan 2027, 21:05: C-B2.4 refuses a malformed measure output on every call, under every form, and C-K4.7's "never refuses" covers the verdict on a well-formed estimate only. A clarifying clause, which the ACE lists for the chief engineer. Brief: `work-packages/briefs/wp28-t4-brief.txt`. Worktree `byoo-wt/WP28-T4`, branch `WP28-T4`, made from `dev` (C-K4 0.7). Written on Fri 01 Jan 2027, 21:08 to 21:09 (`TZ=America/New_York date`).

## The changes

| # | Clause | Old text | New text | Source |
|---|---|---|---|---|
| 1 | C-K4.7 (`couplings.md`) | "under inform only the estimate is shown and never refuses. A change of zero" | "under inform only the estimate is shown and never refuses; a malformed measure output is still refused, under every form (C-B2.4). A change of zero" | The ACE's reading, WP36-decisions, 21:05; the brief's example words |
| 2 | C-K4.7, Trace | "his ruling, 31 Dec 2026, 09:51 (7.1)" | "his ruling, 31 Dec 2026, 09:51 (7.1); the ACE's reading, WP36-decisions, Fri 01 Jan 2027, 21:05" | The brief, item 2 |
| 3 | C-K4.7, test form | "the move is refused when either fails, naming it." | "the move is refused when either fails, naming it. An oracle stub returning a negative measure: refused as malformed measure output under each form, inform only included." | The ACE's reading, WP36-decisions, 21:05 |

Versions: C-K4 0.7 to 0.8, with a Revision line in the file's bold form. The design README's contracts table follows. The design README's sight table already indexes the WP36-decisions 21:05 row (added with that row), so it is unchanged. `spec/` is not edited.

## Checks

All run in the worktree after `git add` of the three files, on Fri 01 Jan 2027, 21:09:

- `tests/scripts/test_trade_studies.py`, `test_design_record.py`, `test_no_local_paths.py`, `test_record_pointers.py` and `tests/contract_examples`: 352 passed, 14 xfailed.
- `ruff format --check` on `couplings.md`, the design README and this trace: already formatted.
- `scripts/check_vocabulary.py --terms scripts/vocabulary-prose-terms.txt --allow scripts/vocabulary-prose-allow.txt`: no listed word.
