# WP37-F1c: trace

F1's rows that waited on WP36-E4, through the node on E4's ledger, D-4 (`work-packages/briefs/wp37-f1c-brief.txt`; the common brief `wp37-common.txt`; the scope's D-4 and R-5). Worktree `../byoo-wt/WP37-F1c`, branch `WP37-F1c`, cut from `dev` at `fd509e9bf`. First date taken Fri 01 Jan 2027, 20:31:44.

The rows: **N1** (assessments recorded and read out), **N6's chain part** (the closed chain checked against the holder's anchor; a queued harvest settled by its late receipt before the closing write) and **N10's in-game part** (the register's *unrecorded* reading on E4's ledger), with the stress scenario 8 row's waits and a status line under F1's table.

## Read

`AGENTS.md`; the two briefs; `WP37-decisions.md` (F1 to F1c, 17:43 to 20:28); `synthesis.md` sections 1, 1.1, 4.1 and 5; `b-trade.md`'s N10; `fishery/README.md` (F1, F1b and F2); the F1b trace; `path_b.py`, `path_b_plays.py`, `f2/quota.py` and `f2/drain.py`. E4's work: `closure/fishery/ledger.py`, its tests, the closure README's S5, S11, PC3, C-K5, C-K6 and C-B3 rows and E4's section, and gap 22 on `trades/own-write.md` (T6). From the harness: `c8.py`'s `Worked`, `GameWorker` and `on_node`; from `spec/`: `Chain`, `check_chain`, `canonical`, `Metric`, and `metric_evaluation`'s `within`. `MISSION-3-decisions.md` on `dev`: H20 (C-B5.18's binding option) is not ruled.

No web source opened; no private source opened; no command run in a reference clone.

## Calls, each with its reason

1. **A module of its own.** `path_b_ledger.py` and `tests/test_path_b_ledger.py`, new, so F1's and F1b's pasted runs stay as they are. F1's register, office world and `running` guard come from `path_b.py`; E4's slot, pipeline, reports, export, reader and logging carrier from `ledger.py`; F2's holding worker from `f2/quota.py`. None is edited.
2. **The run.** F1's run with E4's slot, the census reporting the stock, and `Ledgered.pipeline` taken as the class's own. `path_b.Run` builds its sensors with no reports, so its fifteen lines are restated with `reports=`, not patched.
3. **N1's reader** reads the export's JSON lines with `json` alone, past E4's `check_export`, and is given the acceptable ranges as plain pairs (governance's surface). The record holds the metric values, not `within`, so the reader compares them itself; the test checks it against each reply's `within`. An export whose check fails is not read.
4. **N10 on E4's sink.** E4's stand-in for the ledger down in play is the logging carrier's sink (`emit`: cannot be determined, no result changed; S11, answer 4). The outage is scripted by call count, so the node's run is repeatable; the monitor's write of *unrecorded* is an outside change on a survey's block, as F1 carries the office's writes. F1's `running` MUST already refuses every reading but *running*, so no new guard is declared. The ledger's own pipeline stays reachable (C-B3.13 is E4b), so every entry is still committed; the row says so.
5. **N6 on F1's declaration.** F2's holding worker releases h1 at the next write it acts on. The closing write would come first if it released h1, so the restock, which F1 leaves unguarded, releases it: h1's receipt is in block 8, the close in block 10. h1 goes stale through the register's token, as F2b found for any queued move whose check read it. The closing write is the warden's; the agent's quiescence and closing write (F1b's plays) are not run here. The holder's anchor is a test-side hash of the closing entry; the anchoring pipeline is F2c's.
6. **H20.** Not ruled on `dev`, so N10's row names the binding option as what it waits on, and only the *unrecorded* reading runs.

## Findings

- **E4's stand-ins bound two rows, with their numbers.** Base defect 25: the value byoo wrote reaches the chain only as the census reports it, observed (36 after the haul of 4 in N1's run), or not at all (42 after the restock in the closing run); the actuated entry holds the stock the move read. PC3, default 4: the chain, check and export stand in for the Merkle tree, signed head and trusted time.
- **For the PM: a stale settlement writes no entry.** h1's settlement by its late receipt (mismatch, stale) leaves no entry in the bay's chain; the slot logs landings, and a stale move lands nothing. F2's quota run shows the same for its two stale landings. Whether a stale settlement owes an entry (C-B3's last step on every path; C-P4.1's deviation clause, E1c) is not decided here. The README's N6 row states the fact.
- The app hash differs between runs (the blocks carry their times); each run's replay gives its own again.

## Test first

The tests were written before the module (20:31:44) and run at 20:32:08: `ModuleNotFoundError: No module named 'path_b_ledger'`. The first full run (20:34:25 to 20:34:59) failed one test, a fault in the test (it read the reply's move, queued, where the settled move is applied); the index was corrected. Three mutations, each run through the node, fail as they should: no outage (N10's outcomes), no *unrecorded* written (N10's refusal), and a wider range for `depletion` (N1's reader).

## Checks

The run of 20:37:56 to 20:38:30 (7, 8 and 6 calls, 0 differing; exit status 0) and the tests (5 passed, 20:38:30 to 20:39:05), pasted in `fishery/README.md`. Each node was started and stopped by `compare.serving` with its own PID; two other CometBFT processes (PIDs 97552 and 97593) were running and were not touched. After the paste one docstring word changed ("measurement's" to "assessment's"); the output is unaffected.

The response-paths tests whole, after it: 32 passed (20:39:44 to 20:42:50). `ruff format --check` and `ruff check --no-force-exclude` on `response-paths/`; the vocabulary check on `response-paths/` (no listed word; section 8 read by eye); `tests/scripts/test_no_local_paths.py` after staging; nothing changed outside `response-paths/` and this trace (R-7).

## Size

`path_b_ledger.py` 238 lines, the tests 95, the README 125 changed (121 added, 4 removed; about 85 of them the pasted run and tests): about 373 counted, under the 600 stop, with the trace and pasted output beside.
