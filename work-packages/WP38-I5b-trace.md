# WP38-I5b: trace

The GitHub authority adapter on stubs, the rest of D-3 of WP38 (`work-packages/WP38-scope-of-work.md`, G3; R-5, R-8; default 6 as corrected at I1), split from I5 at the adapter by I5's size (`work-packages/WP38-I5-trace.md`). Worktree `byoo-wt/WP38-I5b`, branch `WP38-I5b`, cut from `WP38-I5` at `bf023fbf3`. Times are from `TZ=America/New_York date`.

## What was read

I5's brief and PM15's instruction for I5b; `notes/mission-3/identity/cases.md`, case 4.1 and sources S-1 to S-6; T1's proposed C-B4.3 test form (`git show WP38-I2:notes/mission-3/identity/t1-authorities.md`).

## Calls, with their reasons

| Time | Call | Reason |
|---|---|---|
| 13:22 | The adapter takes a transport `(path, token) -> (status, headers, body)`, and ships none | The proofs bind a stub; no HTTP client is written, so no network call can be made (R-8) |
| 13:22 | Claims named by kind: `login:`, `org:`, `org:<org>:admin`, `team:<org>/<slug>`; a pending membership is no claim | Case 4.1's walk; the mapping matches names only (C-B4.7) |
| 13:22 | A 429, or a 403 with `x-ratelimit-remaining: 0` or `retry-after`, cannot be determined; another 403 is not verified; any other failure cannot be determined | GitHub's rate-limit page (S-6) and I1's finding that a rate-limit 403 must not read as a bad credential (C-B4.2) |
| 13:28 | The draft moved from I5's worktree into `proofs/` unchanged; the README's "not shown" row for 4.1 and T1's Q3 becomes six rows of the table | PM15's instruction |
| 13:34 | Fix round after the fresh review: a 403 whose message names a rate limit is busy, with or without `retry-after`; the reviewer's diff applied, its new assertion failing on `c63a4f035` first | GitHub sends `retry-after` on a secondary limit only sometimes, so the header rule alone read that limit as a bad credential, against C-B4.2; the README's pasted output drops the setup lines of a first run |
| 13:40 | I5's review fixes in `c7f329be6` (60 lines, at the cap), then I5d for the README: rows for the two new tests, the C-B5.26 line under "not shown", a findings section, the output rerun, the xfail reason wrapped | The ACE's revised C-B5.26 reading (`WP38-decisions.md`, 13:38): the stubs assert only what holds on `spec/` as built, with a strict xfail for the decision on the merits; the claims riding into events move from an assertion to a finding |
| 13:46 | Delta-review fixes: T1's Q3 test asserts only that the second holder never gets the first holder's decision; `identify` checks the claim set's shape inside the verified branch, so a bad reply with a non-mapping is a `TypeError` again, with a test that failed on `c7f329be6` first | The Q3 assert still pinned `spec/`'s refusal, against the ACE's revised C-B5.26 reading; `c7f329be6` read the claim set before checking the reply, an `AttributeError` where the docstring promises `TypeError` |

## Size

`github.py` 75 lines, `tests/test_identity_github.py` 89, the README 23 added and 4 removed, this trace 20: 207 lines added.
