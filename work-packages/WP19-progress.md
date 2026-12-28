# WP19 progress (PM10)

Newest at the top. Written by the PM at each event: a unit reported, merged or pushed back; a gate result; a blocker. Times are New York.

## Sun 27 Dec 2026, 21:10: C0a, C0b and C1 merged; C2a built and in its fix round

- **C0a** merged `0ee6452e` (list skeleton, baseline of 1,899 ids, checker); **C0b** merged `01d64e72` (the inventory: 115 record rows, 242 retired-name hits in 41 files, 28 cross-import rows, 33 requirement rulings, the check of one binding); **C1** merged `f9898fb9` (one `bind`; an optional `apart()` on a sensor; `emulated_bind` in the harness; LR-31b, 36, 38, 40 reworded). Each: fresh review PASS, `ci/` run green, `dev` green after the merge.
- **C2a** (the emulated world and the faults to `tests/support/`, `Key` to `declarations.py`, 21 test files rewired, the proof of an unchanged move by syntax tree): built, one test red outside its zone (WP18's pruning list names the first mission's `tests/support/` as a whole folder; the carve now creates files there). My call: list the 23 deleted files one by one in that row and leave the checker as it is. Fix round running; then review.
- **C2b** next: the kit's own tests out of `test_logical_binding.py`, one `emulated_bind`, a listing-level test of the fault-copy refusal.
- Carried forward: four architecture files reclassed history (done in C1); the prose sweep of 'simulator mode' and 'flight binding' (C3, C5); 56 test ids of the check file need rows before C6; `listing._reading` docstring (C3).
- Blockers: none. Rework: none yet at unit level (C2a one fix round). Deferrals: none.
