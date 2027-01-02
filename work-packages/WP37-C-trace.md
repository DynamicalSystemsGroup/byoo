# WP37-C: trace

N4 cited and N11 shown, now that WP36-E3c is on `dev` (`work-packages/briefs/wp37-c-brief.txt`, under `wp37-common.txt`; the ACE's call of Fri 01 Jan 2027, 23:58). Worktree `../byoo-wt/WP37-C`, branch `WP37-C`, cut from `dev` at `e576a4cd2`. First date taken Sat 02 Jan 2027, 00:02.

## Read

`AGENTS.md`; both briefs; `WP37-decisions.md`'s rows of 20:28 and 23:58; the fishery README's table at the top, section F2c and "F2's other row, not shown yet"; F2c's build, `f2/revision.py` and `f2/tests/test_f2_revision.py`; WP36's report case, `closure/fishery/reporting.py`, `closure/fishery/tests/test_reporting.py`, the T2 row in `closure/README.md` and E3b's section in `closure/fishery/README.md`; `spec/`'s `Action`, `EventKind`, `LogRule`, `Belief.param`, the draft check in `components.py` (a draft's parameters a subset of the action's) and the event and log rule payloads (`ctx[f]` for each field).

No web source opened; no private source opened; no command run in a reference clone.

## Calls, each with its reason

1. **N4 cited, not built.** The report case is E3b's build, revised in E3c's rounds and merged with E3c at gate pm15-41; its run in the closure fishery README is the one after E3c's rounds J1 and J2. The row names that run and its two tests.
2. **The naming is a parameter of `propose`.** `answers` joins `propose`'s parameters, which a draft need only be a subset of, so F2c's proposals stand unchanged. A MUST guard, `answers_raised`, reads the register of reports on the deployment's record, and admits a proposal naming none, or one naming a raised case as text. With no register its reading is cannot be determined.
3. **The entry carries the case by `derive`.** An event kind's fields are read as `ctx[f]`, so a field `answers` would fail a proposal naming none. The event kind's and log rule's `derive` add it only when given, so F2c's entries, and their hashes, are unchanged (the last ledger hash of each of F2c's four runs is as pasted).
4. **The register is seeded from WP36's ledger.** `raised` reads the report cases from a reporting run's `reported` entries; `answering` gives F2c's game with that register. The reporting run is `reporting.proved`, imported, through the node, as E3c runs it. The two games run one after the other, joined through the record, as F2c joins the second game and the fishery.
5. **Red first.** The two tests, written before the build, failed at 00:02:11 to 00:02:33: `AttributeError: module 'revision' has no attribute 'raised'` and `... 'answering'`. On F2c's build, in process, the proposal answering `r1` is refused as a malformed draft, since `propose` declared no `answers`. Green at 00:03:01 to 00:03:33.
6. **App hashes.** F2c's pasted app hashes differ from any fresh run, dev's own build included (a copy of dev's `revision.py`, run once and deleted, gave other app hashes with the same ledger hashes). So F2c's paste is not re-pasted.

## Runs

- The f2 tests folder, Sat 02 Jan 2027, 00:06:27 to 00:10:11: 26 passed in 223.52s.
- The response paths' fishery tests, 00:12:11 to 00:14:13: 26 passed in 121.15s.
- `test_f2_revision.py` again after `answer` moved above the event kinds (no change in behaviour), 00:16:01 to 00:18:30: 14 passed in 148.50s.

## Size

123 lines by `git diff --numstat` over code, tests and README (revision.py 49+6, the tests 38+0, the README 23+7), of which the pasted run is 10 lines of the README's; 113 without it. This trace is beside the count.
