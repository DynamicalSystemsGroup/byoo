# WP39-R2: the requirements trace refreshed to the amended mission

`notes/mission-3/design/requirements-trace.md`, every row read against `MISSION-3.md` as amended (c704292e8, 16:12; `notes/mission-3/design/mission-amendment.md`). Head read: `79c416cec`, Fri 01 Jan 2027, 18:26.

- Snapshot line: the head and time read, and the amended mission named.
- Engine paragraph: restated as the mission's Intent now says it (the base alone is the default filling; an adopted engine is not a core dependency); W-1 keyed on a filling that settles by a later receipt (16:07), not on CometBFT by name; the stale "drafted for his sight" sentence replaced by the clauses that carry it; the slot's definition (16:07), "pinned", and the W-1 clauses (C-B5.14, C-B5.37) added.
- R-1: adds Mission 2's architecture records kept and CI green after, as the requirement says.
- R-2: "no mode, seal or flag telling a test from a fieldsite", as the requirement says.
- R-5: the *narrowed* note keyed on the filling's kind (16:07).
- R-6: adds what was asked and when, and that only an applied write not stale actuates.
- R-10: rewritten to the amended text (byoo owns no identity; the authority the custodian chooses; the roles slot's mapping; the player's own standing on outside tools); status names the missing standing test.
- R-11: "over one interface" and "image definition", as the requirement says.
- R-12: the *narrowed* note uses the Intent's words (an adopted engine is not a core dependency).
- R-13: two rigs of any game, with separate state, and ledgers where kept.
- R-15: rewritten to the amended text (traced and listed for his sight; what stays his; the ACE's default); status names the missing `git log` trace.
- R-18: adds the closure's exception.
- R-21: the three games simple, run once bound, and different in world model, rules and profile.
- R-3, R-4 and R-16: restored on fresh review (the avoided words; the required and optional slots; the reason nothing fits).
- Unchanged, found faithful: R-7, R-8, R-9, R-14, R-17, R-19, R-20. Every cited test exists at the head.

**Checks.** `tests/scripts/test_requirements_trace.py`: 3 passed. `ruff format --check`: formatted. `scripts/check_vocabulary.py` with the prose terms and allow list: no hit. `tests/scripts/test_no_local_paths.py`: fails on `work-packages/briefs/wp40-g-common.txt:20`, a file this unit does not touch, present on `dev` at `79c416cec`.
