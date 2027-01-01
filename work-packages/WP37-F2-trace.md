# WP37-F2: trace

Path A's picks through the node, D-4 (`work-packages/briefs/wp37-f2-brief.txt`, under `wp37-common.txt`; the scope with amendments 4 and 6). Worktree `../byoo-wt/WP37-F2`, branch `WP37-F2`, cut from `dev` at `2c85275a2`, which has WP36-E1b merged. First date taken Fri 01 Jan 2027, 17:49.

## Read

`AGENTS.md`; `briefs/wp37-common.txt` and `wp37-f2-brief.txt`, as current on `dev`; F1's brief, to keep apart from its files; `WP37-scope-of-work.md` whole with its amendments; `WP37-decisions.md` whole; `response-paths/synthesis.md` whole; `a-trade.md`'s N7 rows; the stress review's scenario 2. E1b's folder (`closure/fishery/`: README, `applied.py`, `declaration.py`, the tests). From the harness, as imported: `coverage/c8.py`, `actors.py`, `drive.py`, `carrier.py`'s entry, `c6.py`'s `replayed` and `GameWorkerApp`, `compare_worker.py`, `app/worker.py` and `app/worker_app.py`, `node/configure.py`'s `node_home` and `stop`. In `spec/`: `Action`, `Condition`, `Roles`, `GameDeclaration`, `Belief`, `actuation_state`, `settle`; `tests/support/world.py`'s `Actuator`. Contracts: C-B1.2, C-B5.14, C-B5.35 (for *settle first*, which binds no rule here), C-P4's fillings. The glossary's section 8, by eye.

No web source opened; no private source opened; no command run in a reference clone.

## Calls, each with its reason

1. **Everything in a subfolder, `fishery/f2/`**, so F1's files and F2's never meet; the README gains only F2's section.
2. **The declaration is extended by a property on E1b's `Run`.** E1b's run builds its declaration inline. A setter on `decl` passes each declaration it is given through `with_quota`, so nothing of E1b's is edited or copied, and no module is patched. C8's stand-in for an undeclared action passes through unchanged.
3. **The queued landings are held by the worker, not by signals.** On the filling that settles a write by a later receipt, the stale test is the system of record's, at actuation (C-B5.14). A worker whose system of record takes the two landings after the warden's write lets the real token test find them stale. A scripted mismatch on the node would assert the answer instead of showing it.
4. **The base is given the same history in `spec/`'s terms.** `spec/` settles a write in its call, so it cannot hold an actuation past a later call. Its base marks each held landing's system of record unreachable in the call (queued) and gives its mismatch receipt before the next call (C-B5.27). Every line then compares with the base, and the node's late receipts are checked on their own.
5. **"Versioned change" at rung 0 is the quota record's version**, its token in the system of record, moved once by `set_quota`. A new version of the declaration is N8's, and it waits on E4 (C-B3.3).
6. **"Exact at each resolution index"** is the result at each index of the first run against the replay's, beside E1b's results, ledger and app hash.
7. **N8's drain guard is not built here.** It reads the `regime` kind, whose one build is F1's register sensor by the PM's default of 10:04, and F1 is in flight. A second build would be two of one component. This is flagged to the PM, who may rule otherwise.
8. **N9's second game is not begun.** Its moves could run now, but it is a game of about the fishery's size and its proof is E4's chain, so it is built once, in F2b.
9. **Fix round (Fri 01 Jan 2027, 18:01), the fresh review's fixes, about 13 lines.** The guard test asserts `set_quota`'s MUST guard; the grant test asserts the exact set of `set_quota` grants; `Holding.act` broadcasts a late receipt only for an answer, as the worker's run does; the README's N7 notes that the admitted `set_quota` makes no ledger entry (the candidate's base defect 3; a version on each event is E4's, C-B3.3). Run and tests re-run with the four pins and re-pasted.

## Size

The module 201 lines, its tests and their conftest 73, the README section 65 and this trace 24: 363 in all, against about 300 and the 600 stop.
