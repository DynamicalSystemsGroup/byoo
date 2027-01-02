# WP37-F2b: trace

N8's first part through the node, D-4 (`work-packages/briefs/wp37-f2b-brief.txt`; the scope with amendments 4 to 6). Worktree `../byoo-wt/WP37-F2b`, branch `WP37-F2b`, cut from `dev` at `8070aa307`, which has F1's register sensor merged (gate pm15-30). First date taken Fri 01 Jan 2027, 18:57.

## Read

`AGENTS.md`; the brief; `WP37-scope-of-work.md` whole, with its ladder (amendment 5) and units; `WP37-decisions.md`'s rows for N8, the two defaults of 10:04, F2's rows of 17:54 and 18:00 and the gate of 18:50; `synthesis.md`'s rows for N8 and N10, the posture sensor's drop-in row, section 2 (the drain against recovery) and the scenario table; the fishery README's F1 and F2 sections; the F1 and F2 traces. Code, as imported: `path_b.py`, `f2/quota.py` and their tests; E1b's `applied.py` and `declaration.py`; the harness's `c8.py` (`GameWorker`, `on_node`, the stand-in declaration), `queries.py` (`ListingApp`, `cell`, `report`) and `app/worker.py`; `tests/support/world.py`'s `EmulatedWorld` and `Actuator._stale`.

No web source opened; no private source opened; no command run in a reference clone.

## Calls, each with its reason

1. **One build of `regime`.** The drain guard reads F1's register sensor and the office's world (`path_b.register_sensor`, `path_b.Office`) by import, as the default of 10:04 and F2's call 7 say. `drain.Run` subclasses F1's run. A setter on `decl` swaps in the drain's declaration, as F2's `quota.Run` does. C8's stand-in declaration passes through.
2. **The drain's declaration is E1a's with F2's `set_quota`, and none of F1's guards.** With F1's `running` on `harvest`, a landing under *draining* would be refused twice, and its reason would not be the drain's alone.
3. **The guard's readings.** `not_draining` holds for *running*, *reduced* and *unrecorded* (the synthesis's four readings) and fails for *draining*. Any other value, or no reading, cannot be determined, so a MUST refuses (C-B5.9), and the 09:55 rule gives a refusal line for a register of text it does not know.
4. **Every write guarded in the drain run; `restock` spared in the queued run.** The designer chooses which writes the drain guards (synthesis, section 2). The default 3 of 10:04 makes the drain against recovery a variant inside N8's scenario. The spared restock is also the write whose actuation releases the held landing.
5. **The queued landing is F2's.** It uses `quota.Holding` on the worker under (g), with the base given the same history in `spec/`'s terms, as F2's call 4 does. The late receipt comes back mismatch. A probe run, not kept, printed h1's actuation tokens, which include `("bay", "regime", 1)`, so the office's write alone makes h1 stale, and the restock's move of the bay's stock does too. The README states the consequence: every change to the register makes stale each queued move whose check read it.
6. **Test first, in part.** The tests were written before the module. The first node run turned up two wrong expectations in them: the spared restock reads no register, and the warden's listing also has an assessment row. Both tests were corrected to what the run shows. A display crash in `rows_of` on an allowed row was fixed before the pasted run.
7. **F2's table.** N8's row keeps E4 for the replay across both version boundaries and names F2c. E3 is dropped, since the posture needed only a sensor path. N9's row names F2c. N10's row says its posture could run now but runs whole with E4's dropped entry, in F2c.

8. **Fix round (Fri 01 Jan 2027, 19:17; PM15's review).** F-a: the README names both moved tokens, and says that every write to the register, a return to *running* included, makes stale each queued move that read it. A new test pins this, written first and failing first: only the register moves before cove's `open_season` releases h1, and h1 goes stale; the control applies it. `proved` and `report` take the steps (`MOVED`, `STILL`). F-b: "a landing and the close are admitted", and the test renamed. F-c: N11 waits on E3 too. Tests re-run with the four pins and re-pasted.

## Deferral, reported

N10's posture (*reduced* then *draining*) is buildable now on the register sensor. It is left to F2c so that the outage runs as one scenario with E4's dropped last entry (call 7).

## Size

The module 217 lines, its tests 103, the README 98 added and 4 changed (about 50 of them the pasted runs), and this trace about 30: about 450 in all, over the brief's estimate of 150 to 250 and under the 600 stop. The overrun is the second run and the pastes.
