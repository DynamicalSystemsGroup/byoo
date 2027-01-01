# WP38-I5c: trace

T1c, verified claims in the record, a page of D-2 of WP38 (`work-packages/WP38-scope-of-work.md`, G2; R-1, R-3, R-4, R-9), on the ACE's call of Fri 01 Jan 2027, 13:28 (`WP38-decisions.md`). The page is `notes/mission-3/identity/t1c-claims-in-record.md`. Worktree `byoo-wt/WP38-I5c`, branch `WP38-I5c`, cut from `gate-pm15-22` at `d9363b796` with `dev` merged in (`dbe64ab07`). Times are from `TZ=America/New_York date`.

## What was read

- The brief, `work-packages/briefs/wp38-i5c-brief.txt`; the ACE's row of 13:28 and the scope's R-1 to R-9.
- C-B3's interface (the bundle's actor, item (b)), C-B3.1, C-B3.3, C-B3.16, C-B3.17; C-B4's interface and C-B4.3 to C-B4.8; C-B5.2, C-B5.29, C-B5.36; C-P5's interface, C-P5.2, C-P5.4. Mission R-9, R-17; H16; `credentials.md`, section 4; the roles study; `cases.md` 4.2 and T1's Q3.
- `spec/`: `Who`, `Permissible`, `HeldState`, `Event`, `entry`, `canonical` and `COVERED` in `spec/functional/base.py`; `role_assignment` and `raise_events` in `spec/logical/components.py`; PD-7 and `d8-issuer-in-who` in `spec/physical/trace.py`. I5's email test by `git show WP38-I5:...`.
- No new public page, no sign-in or credential, and no command inside a reference clone.

## Calls, with their reasons

Made while the page was written, from 13:31.

| Call | Reason |
|---|---|
| The departure verdict first, on the contract as written | C-B3's actor and C-B4.3 name the issuer and subject; item (b) covers actor and roles, no claims. So `spec/` departs, and the fix is a phase 4 base defect |
| Three places beyond I5's finding, checked in the tree | The decision's `Permissible.actor` reaches the payload through `canonical` (every field, `repr=False` notwithstanding); `HeldState.spent` keeps it between calls; a refusal's event carries unmapped claims. Confirmed by serialising a decision with a planted address (a one-off in the shell, not kept) |
| D (a digest) and L (the authority's log) added | The brief names both; L is A in the base with one line for the custodian's guide |
| Proposed text marked as no change of meaning | It closes the one open phrase (*the verified identity*, with claims in C-B4 and without in C-B3) and gives C-B3.1 a test by serialisation, which a `repr` check misses |

## The checks of the numbers

Computed with `breakpoints` and `draws` from `tests/scripts/trade_study_checks.py` by a scratch script that is not kept. `number_problems` and `form_problems` run on the page: both clean. A planted copy (K6's flip at 45.06 for 47.06, L's weight share at 46.0% for 44.0%) was red on both.

## Size

The page 103 lines and this trace under 35: under the brief's 180 and the stop at 600.
