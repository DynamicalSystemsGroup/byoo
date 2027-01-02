# WP36-E1b: trace

The extended fishery applied through the node (`work-packages/briefs/wp36-e1b-brief.txt`, with `wp36-e1-brief.txt`'s carried items and `wp36-common.txt`). Worktree `../byoo-wt/WP36-E1b`, branch `WP36-E1b`, cut from `dev` at `7065a4792`. The first time recorded from `date` was Fri 01 Jan 2027, 16:45:03.

## Read

`AGENTS.md`; the three briefs (E1b's from `dev`); `WP36-scope-of-work.md`; `WP36-decisions.md` (all rows, with 16:32 from `dev`); `MISSION-3-decisions.md` rows 02:21, 02:22, 12:13, 15:11, 15:24, 16:07 and 16:08; `notes/mission-3/closure/README.md`, `fishery/declaration.py` and its tests; the harness, read and imported, not edited: `roundtrip/app/fishery_app.py`, `coverage/README.md`, `game_app.py`, `carrier.py`, `actors.py`, `drive.py`, `c6.py`, `c8.py`, `queries.py`, `fourth_run.py`, `sequences/fishery.py`, `gating.py`, `review_desk.py`, `tests/test_c8.py`, `tests/test_coverage_m7d.py`; `mitigations/proofs/replay_g.py`, `fourth_app.py`; `mitigations/entries.md` (sections 1, 3, 7: H16's options); `spec/logical/components.py` (metric evaluation, rule check), `oracles.py`, `listing.py`, `binding.py`, `functional/model.py` (`Filling`, `Binding`), `functional/base.py` (`Envelope`, `entry`); `tests/support/world.py`, `harness.py`; contracts C-B4 (`bindings.md`), C-K4 (`couplings.md`), C-B5.2 to C-B5.4, C-B5.29, C-B5.36, C-B5.37 (`adapter.md`); the glossary's section 8. No private source was opened.

## Calls, each with its reason

1. **Files.** `closure/fishery/applied.py`, `fishery/tests/test_applied.py` and `fishery/README.md` (the run pasted, as D-3 places it); the table's rows in `closure/README.md`.
2. **Two games.** `GAME` is `spec/` alone, the base column; `APPLIED` is the same run with the application's rule check, which the node runs. Reason: `spec/` cannot hold several rules per action, so the base must stay `spec/`'s and the one differing line must be the rule's. The restock comes last in the season, so that line alone differs.
3. **The rule check (carried item 1).** Bound in place of `spec/`'s `rule check` fill: `spec/`'s fill first (the universal inform-only rule, its warnings), then each rule the action's entry and the universal list name, judged on the same estimate (`declaration.holds`), refused as `improvement rule broken` naming each broken rule (C-K4.7); `declaration.check_rules` at assembly (C-K4.3). The estimate is `spec/`'s, zero for an update move (G1): E2 carries the update's estimate, so the restock's fourth form breaks and the directional rules hold. A second run binds two fourth-form rules to the restock to show each broken rule named.
4. **The authority, a stand-in (C-B4; `WP36-decisions.md`, 02:39).** It issues `tok-<actor>` to each of E1a's actors with its claims and gives a verified actor (issuer and subject, C-B4.3), not verified, or, for `tok-down`, cannot be determined (C-B4.1, C-B4.2).
5. **The ledger (carried item 3).** `landed`, `restocked` and `refusal`, a head per case, as the call for bids keeps its ledger. Under H16 (b) (15:11) the settled write's entries name the call's actor: C6's `GameWorkerApp._raise` already credits the decision's actor, so no change was needed; the test pins it and that nothing is kept once settled.
6. **The worker under (g) and the replay (carried item 4).** C8's `Worked`, `GameWorker` and `on_node`, and C6's `replayed`, with the replay's system of record `Unread`; `proved` is C8's with the base on `GAME` and the node on `APPLIED`. The module registers itself as `sequences.extended_fishery`, so that `c8.judged` (F-4's contract base) loads its game.
7. **A harness defect, fixed on the PM's authority (the review round).** The first run's ledger held 8 entries and the replay's 10 (the two refusal records linked at entry). The reason: `c8.Worked.copy` builds the proposer's copy from `self.game`, the carrier's wrapping, whose `run` is a closure over the first application; each copy's construction runs it and re-points the first application's `pipeline` (and its head of no case) at the copy's run. `Carrier.__init__` now keeps the caller's game (`self.game = game`), so a copy wraps it afresh; `coverage/tests/test_carrier_copy.py` fails without that line and passes with it, and `applied.py` uses C8's `Worked` unchanged. No rejection became a crash here.
8. **The listing (carried item 2).** WP35-M7d's `ListingApp` on `APPLIED`, with `queries`' base and report: every write's row names the metric evaluation and the rule check not evaluated, with no estimate; the rows that differ are all the known gap.
9. **Not done, reported to the PM.** Gaps 3 to 5 of the table (lifecycle and AICC blocks with start actions; kinds with authority, refused-confirm status, derived kinds, version; identity-less repeats, M1) are E1's in the table but outside E1b's brief and its size; the rows S1, S2, C-P1 and C-P2 keep them as not yet run.

## Checks

Tests, the run of 16:48:34 to 16:49:15 (`fishery/README.md` has the `-v` lines and the runner's output, 16:47:54 to 16:48:34, exit status 0): `6 passed in 39.25s`. E1a's tests: `38 passed in 0.32s`. After the review round (17:02:54 to 17:08:29): the carrier, C7, C8 and replay_g tests 79 passed; closure tests 44 passed; the runner again gives the pasted lines but the app hash (now `22722ddb12baf718`), with 10 ledger entries on both sides. No node of this unit was left running (`ps` showed no CometBFT process after each run).

```text
$ uv run --frozen ruff format --check notes/mission-3/closure
12 files already formatted
$ uv run --frozen ruff check --no-force-exclude notes/mission-3/closure
All checks passed!
$ uv run --frozen python scripts/check_vocabulary.py --terms scripts/vocabulary-prose-terms.txt --base notes/mission-3/closure
vocabulary: no listed word in notes/mission-3/closure (13 terms, 0 allowed hits)
$ uv run --frozen pytest tests/scripts/test_no_local_paths.py -q
2 passed in 1.12s
```

The PM's note after the review round: the run and the tests were rerun at 17:09 to 17:10 and pasted in `fishery/README.md` in place of the run made before the round, so the pasted output is the fixed code's.
