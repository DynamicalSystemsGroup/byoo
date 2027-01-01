# WP28-G6: trace of the requirements table

Brief: `work-packages/briefs/wp28-g6-brief.txt` (PM15). Fri 01 Jan 2027, 12:17 (EST).

## Test first

`tests/scripts/test_requirements_trace.py` written before the table: three tests (each R-1 to R-21 of `MISSION-3.md` has exactly one row; each row has four cells and a status; each cited `path::name` exists). Run with no table: 3 failed.

## The table

`notes/mission-3/design/requirements-trace.md`: 21 rows. Shown: R-1, R-2, R-7, R-8, R-9, R-17 (6). Shown in part: R-3, R-4, R-5, R-6, R-10, R-12, R-14, R-15, R-18, R-20 (10). Not shown: R-11, R-13, R-16, R-19, R-21 (5). A review round then narrowed R-5's note to W-1, added two tests (R-2, R-14), and made the test fail a shown row that cites no test (seen to fail on a copy). R-5 and R-12 are marked narrowed by his ruling of Fri 01 Jan 2027, 12:13.
