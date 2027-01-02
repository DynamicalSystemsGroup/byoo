# WP37-F2c: trace

N8's release and return, N9's second game and N10's custodian part through the node with E4's ledger, D-4 (`work-packages/briefs/wp37-f2c-brief.txt`, under `wp37-common.txt`). Worktree `../byoo-wt/WP37-F2c`, branch `WP37-F2c`, cut from `dev` at `fd509e9bf`, which has WP36-E4 merged. First date taken Fri 01 Jan 2027, 20:34.

## Read

`AGENTS.md`; both briefs; `WP37-scope-of-work.md` whole with its amendments; `WP37-decisions.md`; `synthesis.md`'s rows for N8 to N11, the drop-in rows of the posture sensor, the second game and the anchoring pipeline, and the scenario table; `a-trade.md`'s T-2 and T-3; the fishery README's F2 section; the F2b trace. E4 on `dev`: `closure/fishery/ledger.py` and its tests, the closure README's C-B3, C-K5, C-K6, PC3 and S11 rows and E4's section. As imported: `applied.py`, `declaration.py`, `path_b.py`, `f2/quota.py`, `f2/drain.py`; the harness's `carrier.py` (`Entry`, `Carrier`, `on_node`, `report`), `c6.py` (`Carried`, `replayed`), `game_app.py`, `actors.py`, `drive.py`, `app/fishery_app.py`; `tests/contract_examples/review_desk.py`, as a small game's form; `tests/support/harness.py`, `world.py`; `spec/`'s `Action`, `GameDeclaration`, `Belief.param`, `check_chain`.

No web source opened; no private source opened; no command run in a reference clone.

## Calls, each with its reason

1. **One module, three runs.** `f2/revision.py` runs the second game, then the fishery under the plan read from the second game's record, then the fishery under another plan, replayed by the holder under the adopted one. Each run is on the carrier (`c6.Carried`) beside `spec/`, and then given to a fresh application from the stored blocks (`c6.replayed`). E4's ledger is reused through its slot (`SLOT`, `REPORTS`), its checks (`checked`, `exported`, `check_export`) and its pipeline's form. The pipeline is copied in `appended` (12 lines), because `Ledgered` fixes its versions as a constant.
2. **The version in force at each resolution index.** A version is a declaration. `Switch`, a small dataclass in the evaluator's place, resolves each call on the evaluator of the version the plan puts in force at the held state's index. The carrier replaces the evaluator's binding to carry identification and the headed pipeline, and `Switch` passes those two binds to every version. This follows chain governance's upgrade at a height. The replay is given the same plan, so it is exact, and the holder's replay under another plan shows the first result that differs.
3. **The second game, small.** It is declared in `spec/`'s forms, as the review desk is: one case (the deployment), four facts, four actions, one guard, roles by stage, and a ledger of stage changes, proposals, enactments and refusals. The synthesis sizes it about the fishery's size, but only the moves in the brief are built. Its authority is a stand-in in E1b's form.
4. **Sequential, joined by version.** The second game runs on its node first. `plan_of` reads the plan from its chain and builds the fishery's versions from the proposals' bounds. In a deployment the two would interleave; the join through the record is what is shown.
5. **Reading the brief's "the fix and a return".** The fix is the return to version 1, the known-good version held ready (A2, A1's kind 5). So the two boundaries are 1 to 2 and 2 to 1. The return restores the rules and not the state: the quota of 40, admitted under version 2, stays until the warden sets 8.
6. **N10 folded into N8's first drain.** *Reduced* then *draining* is the custodian's outage before the release. F1's `running` is added to `harvest` so that *reduced* refuses it, as in F1's N5. Under *draining* the landing is refused naming both guards. The dropped last entry is checked on that run's export.
7. **Test first.** The seven tests were written before the module and failed on import. An in-process probe found three wrong expectations, each corrected to what the run shows: a role refusal's kind is "not permissible to the role"; the last enactment is refused by the role and the stage together; and an admitted `set_quota` made no entry (not base defect 3, as first cited: E4's slot had no rule for it; round A adds one), so the version test reads the entries at indices 11 to 13 and 15 and 17.

## Not run, reported

- Not shown yet, buildable now and waiting on nothing: N9's dispute taken to adjudication, and an enactment whose receipt never comes (C-B5.16). F2c's brief listed neither; both run in WP37-F2d.
- N11: waits on WP36-E3 (branch WP36-E3c, not on `dev`).
- C-B3.13's unreachable pipeline is WP36-E4b's, not on `dev`.

8. **Round A** (Fri 01 Jan 2027, 21:09; the fresh review, the 09:55 rule). The second game admitted an `at` of text, which crashed the fishery's FinalizeBlock, and a version of no text, which crashed `plan_of`. It also admitted a negative or overlapping `at` and a bound of text or a bool. Fixed with `proposal_formed` on `propose` and `after_in_force` on `enact`, tested red first through the node. Each version adds a `quota_set` rule to E4's slot, so an admitted `set_quota` is an entry naming its version. `drain.py`'s docstring now points to F2c, and the README takes the review's text.

## Size

Code 395 lines and tests 108, about 30 lines of README prose added and 5 removed: about 540 changed, over the brief's estimate of 450 and under the 600 stop. The estimate missed ruff's expansion of the declarations and the three runs' reporting. Pasted output (about 85 lines) and this trace are beside the count.
