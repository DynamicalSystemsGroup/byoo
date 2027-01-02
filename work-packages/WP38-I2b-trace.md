# WP38-I2b: trace

T1b, a change of authority during play, a page of D-2 of WP38 (`work-packages/WP38-scope-of-work.md`, G2; R-1, R-3, R-4, R-9), on the ACE's call of Fri 01 Jan 2027, 12:52 (`WP38-decisions.md`). The page is `notes/mission-3/identity/t1b-authority-change.md`. Worktree `byoo-wt/WP38-I2b`, branch `WP38-I2b`, cut from `WP38-I2` at `ab531d0c8` with `dev` merged in (`3d9d47ba9`). Times are from `TZ=America/New_York date`.

## What was read

- The brief, `work-packages/briefs/wp38-i2b-brief.txt`; `WP38-scope-of-work.md`, whole (read for I2); the ACE's row of 12:52 in `WP38-decisions.md`; PM15's message adding F6's widened case (a change of the subject's value).
- `notes/mission-3/identity/t1-authorities.md` and `cases.md`; H16 in `notes/mission-3/design/whole-design-review.md`; WP37's T-1 R0 in `notes/mission-3/response-paths/a-trade.md`.
- The contracts: C-B4's interface, C-B4.3, C-B4.4 and C-B4.8; C-B3's interface, C-B3.1, C-B3.3 and C-B3.8; C-B5.5, C-B5.16, C-B5.26, C-B5.27, C-B5.34 and C-B5.36; C-P5.1 to C-P5.3; C-P4.11 and C-P4.12.
- No new public page: the sources are I1's and I2's, read on Fri 01 Jan 2027 before 12:59. No sign-in or credential was used, and no command was run inside a reference clone.

## Calls, with their reasons

Made while the page was written, between the readings of 13:03 and 13:04.

| Call | Reason |
|---|---|
| Federation (the brief's example) folded into M, as its light form | One decision: federation where the broker passes on the upstream id, a mapping otherwise. Scored apart, federation would lead (4.60, with C6 at 2) and the pick would read the same; folded, M's cells are the blend, with C1, C2 and C4 at 4 for players no form can match |
| Q, change at quiescence, added as an option | It is the custodian's natural procedure (WP37's drain), and it shows a point of C-B5.36: spent identities and held answers outlive the queue, so a drain alone does not protect a retry |
| No contract text proposed | M is no change from the base's side. A, enforced by the base, would need text letting the base compare the binding's declared issuer and subject form; it is named under A's reopening, not proposed |
| F6's widened case answered option by option | PM15's message asks for it; only M's federation form misses it |

## The checks of the numbers

Computed with `breakpoints` and `draws` from `tests/scripts/trade_study_checks.py` by a scratch script that is not kept. `number_problems` and `form_problems` run on the page directly, since it has one table of each: both clean. A planted copy (C6's flip at 45.00 for 50.00, M's weight share at 70.8% for 72.8%) was red on both faults.

## Size

The page 112 lines and this trace 29: 141 lines in all, under the brief's 200 and the stop at 600.

## The review's fix round (PM15's fixes 1 to 4)

The ledger does record the issuer: C-B3's bundle field *actor* is the issuer and subject, `<iss>#<sub>` in `spec/` (PD-7, `spec/physical/trace.py`), checked in the tree; the page now says what shows (a change of issuer) and what does not (the link from old actor to new; a change of the subject's value). M's C1, C2 and C4 fall from 5 to 4 for unmatched players: M 4.15, still first; the flip points and both draw sets were recomputed with `breakpoints` and `draws` at seed 4 and agree with the reviewer's, and the rows that changed are kept under Scores as the reading before the review. M's links are confirmed at the old authority, not by email alone, to stay within T1's proposed C-B4.3 text. `number_problems` and `form_problems` clean.
