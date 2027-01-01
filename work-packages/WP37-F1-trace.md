# WP37-F1: trace

Path B's picks through the node, D-4 (`work-packages/briefs/wp37-f1-brief.txt`, read from the main checkout where it is current, under `wp37-common.txt`; the scope's D-4 and R-5, amendments 4 and 6). Worktree `../byoo-wt/WP37-F1`, branch `WP37-F1`, cut from `dev` at `2c85275a2`. First date taken Fri 01 Jan 2027, 17:54; the work ran from about 17:44.

## Read

`AGENTS.md`; both briefs; `WP37-scope-of-work.md` whole with its amendments; `WP37-decisions.md` whole, with the issuing row of 17:43 on `dev`; `synthesis.md` whole (sections 1 and 5 carry F1's rows); `b-trade.md`'s coverage rows, N2 and N5 options and scenarios; the stress review's section 3 (scenarios 1, 6, 7 and 8) and section 5. E1b's work: `notes/mission-3/closure/fishery/` (`README.md`, `applied.py`, `declaration.py`, the tests); the harness's `actors.py`, `carrier.py`, `drive.py`, `game_app.py` and `queries.py`; `tests/support/world.py`; the fishery example; `WP36-E2`'s brief for what F1 waits on; `WP35-decisions.md`'s 09:55 crash rule; the glossary's section 8 by eye.

No web source opened; no private source opened; no command run in a reference clone.

## Calls, each with its reason

1. **One Run, extended by subclass.** `path_b.Run` subclasses E1b's `Run` and builds its own binding, since E1b's `__init__` fixes its world and sensors; nothing in the closure or the harness is edited.
2. **The register outside every case.** `Office` subclasses the emulated world, replacing `record` and `put` as its docstring allows, so every case's `regime` is one record. The register sensor is the kit's `Sensor` with its own procedure; `emulated_bind` accepts it unchanged.
3. **The office's writes ride on a survey.** The harness carries the world's outside changes only on a request's block, so each register write (and the band run's stock fall) is carried on a survey, a read, so no move goes stale.
4. **`spec/`'s rules on both sides.** E1b's rules refuse both picks by their own design, on WP36-E2's estimate (on `spec/`'s, G1 refuses the restocks and admits the band's hauls with their warning): `recovery` refuses a restock that leaves `depletion` unchanged, and `stock_guard` every haul that raises it. F1b, on E1b's rules with E2, restocks a depleted case (stock below 19) and sets the band's edge above the floor (for example 25).
5. **The band's edge is the depletion floor.** It lies inside `depletion`'s acceptable range, so the band warns before the metric leaves it, and it keeps every other run out of the band. The guard reads the posterior, so a split haul cannot pass under it.
6. **The listing through the node** carries stress scenario 8's "the listing reads it". The harness's `queries.cell` prints a row's warning in place of its refusals; the run prints each harvest row in full after it. This is a display fault in WP35's harness, not a crash; it is reported to the PM and the harness is not edited.
7. **The unreadable register** (outside change to none) is S's test form for the sensor: the MUST refuses as cannot be determined.
8. **Shared scratchpad.** A first paste read an output file another session overwrote; the run was repeated into a folder of F1's own, and that run is the one pasted.
9. **Review round (PM15, about 35 lines).** `reading` shows a stock that is not a number as text (the 09:55 rule; a new test sends a stock of text through the node); `verdicts` builds its pairs only for a refused row; `test_stress_7` asserts the three refusals right after the one reading; the register holding nothing gives no reading; `register_sensor` is the one build of `regime` for F2b; the waits in call 4 are corrected.

## Size

`path_b.py` about 200 lines, the tests about 80, the conftest 8, the README 98 (46 of them the pasted run) and this trace about 30.
