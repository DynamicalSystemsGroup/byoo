# WP42-W1: trace

The seam (WP42's W1 row; D-1, D-2's frame, D-8's frame changes; defaults 1, 2, 4, 5, 8, 9, 10 and 15), for PM15. Worktree `../byoo-wt/WP42-W1`, branch `WP42-W1`, from `dev` at `8ef907e9f`. Started Sat 02 Jan 2027, 11:57 (`TZ=America/New_York date`).

## Commit 1: the registry frame (default 5), first, for WP43-L1 to merge

- `tests/conformance/test_conformance_registry.py`, the frame's three changes. `base` joins `SUBJECTS`. A passing `spec` entry names `closes`, one of WP42 to WP49. A passing `base` entry names no `closes` and may name `spec_lag`, the `spec/` tests that stay strict-xfail, which the strict-xfail agreement check accepts as it accepts a failing entry's tests. `OPTIONAL` gains `"passing": {"closes", "spec_lag"}`, with the rule by subject in `status_problems`. `spec_lag` is held to the same form as `tests` (a test under `tests/`).
- The plants. "A subject not yet allowed" (`base`) becomes "an unknown subject" (`src`). New refused plants: a passing `base` entry with `closes` (the old "passing with a closing package", now on `base`); a passing `base` entry whose `spec_lag` is outside `tests/`; a passing `spec` entry with no `closes`; a passing `spec` entry closed outside phase 4; a `spec_lag` on a `spec` entry. New good samples: a passing `base` entry, one with `spec_lag`, and a passing `spec` entry with `closes`. The strict-xfail plant gains a mark a passing `base` entry's `spec_lag` names (accepted) and the same named from a `spec` entry (refused).
- `tests/conformance/registry.yaml`: `closes: WP45` on C-K7.1 to C-K7.3, C-K7.5 to C-K7.8, C-K1.5 and C-B5.24, and `closes: WP44` on C-B1.13 and C-B2.8 (the eleven edits, `MISSION-3-decisions.md` 11:40 item 3). WP42's two re-points: C-B1.18 to WP44 (11:50, A1) and C-P3.8 to WP45 (11:50, A2), each with a reason comment. The header names the passing entry's two new fields. WP43's re-points are left to WP43-L1. No entry moves to `base` in this commit; `spec_lag` is first used at W4 (C-P3.5, C-K4.3).

| Time | Run | Result |
|---|---|---|
| 11:57:47 | the new plants and samples, on the old frame | red: 17 failed (every malformed-entry case, since the good samples on `base` were refused, and the strict-xfail plant) |
| after 11:57:47 (not timed) | the frame's changes | green on the plants; red on the real registry, the eleven passing entries naming no `closes` |
| 11:58:22 | the eleven edits and the two re-points | green: `tests/conformance/` 40 passed, 7 skipped, 187 xfailed; the suite below |
| 11:58:46 | ruff check and format; the vocabulary and identifier steps; the import graph, renames and module-state tests; the count | clean; 125 passed |

The suite, `uv run --frozen pytest -q -rxs -m conformance tests`, at 11:58: only the closing packages of failing entries moved (WP42 41 to 39, WP44 34 to 35, WP45 51 to 52).

```
208 clauses
by status: failing 190, not runnable 7, passing 11
by closing package or phase: WP42 39, WP43 30, WP44 35, WP45 52, WP46 29, WP47 4, WP48 1, custodian 7
by subject: spec 208
by package, of the inputs open in phase 4 (R-10): WP42 10, WP43 5, WP44 11, WP45 24, WP46 11, WP48 1
79 passed, 7 skipped, 4317 deselected, 207 xfailed
```

Count: `thin_core_lines 18 of 14998`, outside the core `stores 1`, no dependencies (unchanged).
