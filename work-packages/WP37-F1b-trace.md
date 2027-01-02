# WP37-F1b: trace

Path B's plays on E2's couplings and playbooks through the node, D-4 (`work-packages/briefs/wp37-f1b-brief.txt`; the scope's D-4 and R-5, amendments 4 to 6). Worktree `../byoo-wt/WP37-F1b`, branch `WP37-F1b`, cut from `dev` at `8070aa307`. First date taken Fri 01 Jan 2027, 19:00:30.

## Read

`AGENTS.md`; the brief; `WP37-scope-of-work.md` whole with its amendments; `WP37-decisions.md` (the F1 rows, 17:43 to 18:50); `synthesis.md` sections 1, 1.1, 2, 5 and the close calls; `fishery/README.md` (F1 and F2); the F1 and F2 traces; `path_b.py`, its tests, and `f2/quota.py`. E1b's and E2's work: `closure/fishery/applied.py`, `declaration.py`, `slots.py`, their README sections and `WP36-E2-trace.md`. The harness's `queries.py` and `drive.py`, the parts read, with `c5.py`'s outside change and `app/fishery_app.py`'s `outcome`. From `spec/`: `Coupling`, `Play`, `Action`, `Condition`, `_facts`, `ask`, `state_check`'s guard loop, `undetermined_guard` and `binding.bind`'s handler; `tests/support/world.py` (`Sensor`, the actuator's stale test); contracts C-P2.5, C-B5.9 and C-B5.24.

No web source opened; no private source opened; no command run in a reference clone.

## Calls, each with its reason

1. **A module of its own.** `path_b_plays.py` and `tests/test_path_b_plays.py`, new, so F1's pasted run stays as it is. F1's register, office world and `running` condition are imported from `path_b.py`, and E2's `from_update`, `real` and `answer` from `slots.py`.
2. **The base and the node.** The base is `spec/` alone on the declaration; the node runs E1b's rule check (`ap.several`, `d.RULES`, `d.ENTRIES`) on E2's estimate (`slots.from_update`), as E2's potential run does. The one line that differs is expected and named (`EXPECTED`): a haul below the floor, which `stock_guard` refuses.
3. **The band coupling**, parameterised by kind, inner edge, clearing edge and latch fact. Its edge is 25 and it clears at 30. It answers `out_of_band`, a SHOULD guard read on the posterior. A fact it is given as cannot be determined is passed back as its answer (C-K7.3).
4. **The agent.** The role `steward` is mapped from the claim `office-agent`. E1b's stand-in authority is wrapped, not edited (`identify`), to verify the agent's credential. The latch is a case fact `latch` (green or amber), written by the agent's granted `latch` move within the open stage's scope, and read back by a kit `Sensor`, the latch book. `tau` keeps a latched case at its stage.
5. **Recovery reads the trawl alone.** A first draft read either gauge. On the rig that draft could not stand: with the unknown mark, a plain condition's read of the failed gauge is cannot be determined before it runs (a coupling is given it as such, C-K7.3), and the mark crashed the harness (call 6, H3); with no reading, the move went stale, since an absent read is stale-tested (token 0; WP14c, 26 Dec 12:56). The restock's guards, `trawl_reads` and `room_to_grow`, now read the trawl only; the harvest keeps its guard on both gauges. This matches the synthesis's "guarded on a second gauge".
6. **A failed gauge gives no reading.** The world marks the gauge out and its view returns none. A first draft returned the unknown mark at the stock's token. That crashed WP33's `fishery_app.outcome` in FinalizeBlock: it JSON-encodes the bay's `stock_sonar` reading on a harvest, and the mark is not JSON. This is a harness fault where a refusal belongs (the 09:55 rule). It is reached only by a sensor that gives the mark, which a kit sensor never does. It is reported to the PM, and the harness is not edited. A draft that gave no reading but read the sonar in the restock's guard made the restock stale, since the actuator compares a missing reading's token of 0 with the stock's. Call 5 removes that read.
7. **Outside changes land on the game's case.** `drive.py` applies a survey's outside change to `bay`: WP33's form carries an outside change on the game's case (C5's per-case form is not in the listing harness). So the depleted case in the wind-down run is the bay, and the shoal carries the register's effect on a second case.
8. **N3's withdrawn claim is run; its second breach is not.** With the trawl out, the handler holds each restock the trawl cannot read for the warden, the agent's and then the warden's own (it is not given the mover, C-B5.24); each is refused as cannot be determined under the MUST. A claim withdrawn (C-B4.5) is run: F1b's `identify` gives the withdrawn credential (`tok-steward-withdrawn`) the agent's subject with no claims, and the agent's next move is refused as not permissible to the role. A second breach adjudicated is governance's second game (N9, F2c), not run. The README's row says so.
9. **Test first, in part.** The module was drafted first. The tests were written before its first run, which failed (calls 5 to 7). By hand, with no latch (clearing edge set to the band's edge), the haul to 27 is admitted with no warning. With no handler, nothing is held and the refusal is unchanged. So the latch test and the handler test each fail without what they test.

## Checks

The run of 19:11:24 to 19:12:13 (three sequences: 14 calls, 1 differing as expected; 9 calls and 10 calls with 0 differing; listing rows only the known gap; exit status 0) and the tests (7 passed, 19:12:13 to 19:13:02), pasted in `fishery/README.md`. Each node was started and stopped by `compare.serving` with its own PID. Another unit's CometBFT process (PID 81889) was running throughout and was not touched.

## Size

`path_b_plays.py` 327 lines, the tests 120, the README 118 changed (111 added, 7 removed; about 75 of them the pasted run and tests), and this trace 33: 598 changed in all. A first count was about 637, over the 600 stop. The module was compacted (the plays, grants, sensors, `move` and the docstring), with no change in behaviour, and re-run: its output is byte-identical to the run before, and the run and tests above are the re-run.

## Checks run

`ruff format --check` and `ruff check --no-force-exclude` on `fishery/` (9 files formatted, all checks passed); the vocabulary check on `response-paths/` (no listed word); R-7's `git diff --exit-code` against the merge base (clean); R-8's two greps (empty); `tests/scripts/test_no_local_paths.py` after staging.

## Fix round (fresh review, passed with fixes)

First date taken Fri 01 Jan 2027, 19:25:25; this record 19:33:01. One commit for the six fixes.

- **The latch outside its colours.** `band_coupling` read a latch of "purple" as green, so a haul to 27 was admitted with no warning. `colour` now stands above `fn`, and a latch it does not accept is cannot be determined (C-K7.3); the docstring and the README's N2 row say so. Test: `test_n2_a_latch_outside_its_colours_is_cannot_be_determined_never_green`.
- **The withdrawn claim, run.** Two calls end the band sequence: the shoal opened, then the withdrawn credential's `latch` on it, refused as not permissible to the role, on the base and the node alike (call 8). The step is on the shoal, not the bay: after call 13 the bay's stock is 19 on the base and 21 on the node, so a move on the bay differs by its reading alone. The sequence now has 16 calls, 1 differing as expected. Test: `test_n3_a_claim_withdrawn_the_agents_next_move_is_refused_as_not_permissible`.
- Calls 5, 7 and 8 reworded as the review set out; `test_n6_...`'s docstring names the bay; the README's N3 row matches call 8 and names the new test.

**Failing first.** Both tests were written before any fix (19:25:25 to 19:25:47): the latch test failed with `isinstance(True, Undetermined)` (the purple latch read as green, `True`), and the withdrawal test with `IndexError` (no step yet). With one step added, the withdrawn credential's `latch` on the bay, and `identify` unchanged (19:25:57 to 19:26:20), the latch test passed and the withdrawal test failed: the credential was not verified, and the line differed from the base (`assert [13, 14] == [13]`). With `identify` changed and the step on the bay (19:26:28), it failed again, on the reading alone, as above; on the shoal (19:27:35 to 19:27:59), both passed.

**Re-run.** The plays, 19:31:05 to 19:31:56 (exit status 0; recovery and wind-down byte-identical to the run before), and the tests, 19:31:56 to 19:32:47 (9 passed), pasted whole in `fishery/README.md`. Each node was started and stopped by `compare.serving` with its own PID; two other CometBFT processes (PIDs 95401 and 98413) were running and were not touched.

**Count.** 60 changed lines, the stop (added plus removed): `path_b_plays.py` 16 (12 added, 4 removed), the tests 16 (15, 1), the README 28 (16, 12; 24 of them the re-paste), and this trace beside. To stay within it, `identify` was kept to one extra branch and the README's band coupling bullet was left as it was, the N2 row carrying the latch outside its colours. At the PM's request the bullet was then added in a second commit, `f99b9fd37` (2 changed lines), so it too names a latch outside its colours.

**Checks.** `ruff format --check` and `ruff check --no-force-exclude` on `response-paths/`; the vocabulary check; `tests/scripts/test_no_local_paths.py` after staging. No private source opened; no command run in a reference clone.
