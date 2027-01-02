# WP35-C7 trace

The harness unit (brief `briefs/wp35-c7-brief.txt`, with `briefs/wp35-common.txt` and `briefs/wp35-c-common.txt`), on branch `WP35-C7`, cut from dev at `c52e8ae46`. It is one serialised edit of the shared harness under `notes/mission-3/research/reuse/roundtrip/` (`app/`, `coverage/`, and the two WP33 tests that pin `check_tx`'s log). Started Fri 01 Jan 2027, 05:22 (`TZ=America/New_York date`); all times below are from it.

## What was read

Repository files only. No public source was read afresh: each change adopts a pick already traded with its sources linked and dated on its page (M7a's `credentials.md`, sections 2 and 3; M7c's `entries.md`, sections 2 to 4; C5's `matrix-c5.md`, the gap's trade). No private source was opened, and no command was run inside a reference clone.

- `AGENTS.md` (Rules); the three briefs; `WP35-decisions.md` rows 04:32 and 05:03 to 05:17.
- The harness: `coverage/game_app.py`, `drive.py`, `actors.py`, `drive_entry.py`, `c5.py`, `c6.py`, `queries.py`, `fourth_run.py`, `README.md`, `sequences/` (each game's `identify`), `tests/`; WP33's `app/fishery_app.py`, `app/worker_app.py`, `app/worker.py`.
- The mitigation pages and proofs: `credentials.md` with `proofs/credentials_app.py`; `entries.md` with `proofs/entries_app.py` and `entries_test.py`; `findings.md` F-13 to F-15; `matrix-c5.md` (the gap) and `matrix-c6.md` (rows and runs).
- `spec/`: `functional/base.py` (`Who`, `ended`, `refused`, `with_actor`), `functional/evaluate.py` (`Evaluator`), `logical/binding.py`; `tests/support/world.py`; `docs/vocabulary/glossary.md`, section 8.

## Calls and their reasons

1. **One carrier, in a module of its own** (`coverage/carrier.py`): `Entry` before the node and `Carrier(GameApp)` on the node. Entry asks the game's own authority, its binding's `identify` fill, so no game needs a stand-in of its own, and every game's identification is reached the same way. The node's `identify` is rebound in the game's evaluator to read the block, as M7a's `Verified` does, so the fold needs no game's `Run` to take a hook. `c5.C5App`, `c6.EntryApp` and `queries.ListingApp` subclass it; `c6.Carried` stays as the carrier with its result log, the name M7c's proof imports.
2. **An identification refusal is carried, not refused at entry.** M7a refuses it at entry, before an index. The brief asks the same counts as each fragment, where those calls are refused at their index (`gating.index` 7 and 8, `review_desk.desk`, `tender.bids` 6). So entry carries the refusal's kinds and names (`refused`) in place of the actor, and the node refuses at the index as `spec/` does. Nothing of the credential is carried. M7a's refusal at entry stays on C6's `entry` path, whose lines are unchanged. A default, revisable.
3. **Entry leaves intake's form to CheckTx**, as WP33 has it, and asks the authority for every request; a form refusal still ends at CheckTx, and identification reads `after` at the index as the base does.
4. **The claims are carried as `roles`**, the field M7a and C6's entry name, holding the verified actor's claims; the role check maps them to roles as the base does (C6's call 3).
5. **F-15 in WP33's `check_tx`**: codespace `intake`, the kind's code, and the JSON log of M7c's pick. `drive_entry.at_entry` reads the log, so a line refused at entry now names the declared names beside the kinds; it still differs in n alone (F-4). WP33's `tests/test_app.py` and `tests/test_gaps.py` pinned the old log text and now pin the new one.
6. **F-14 in `c6.GameWorkerApp`**: M7c's `Entries`, moved into it (its `_finalize` keeps each queued move's decision event and reads; its `_settle` raises the settled move's events and hands their entries to the pipeline). M7c's `Naming` is not moved: F-15 is in WP33's `check_tx` itself.
7. **The app hash** (WP33's `app_hash`): the world left out (G-Y2), and a running SHA-256 of each result's data added (C5's pick (f), its hash half). `record` folds the results in `finalize_block`; `C5App`, which has its own `finalize_block`, calls it. M6's and M4's proof applications keep their own hashes.

8. **`coverage/README.md`** gains one line naming `carrier.py`.
9. **M7f's heads-up** (the PM, during the proofs' run): M7b's, M7e's and M7f's proofs import `c6.GameWorkerApp`, `c6.calls`, `c6.on_base`, `c6.replayed`, `c6.worked` and `c6.acting`. Every one is kept. Their four files were read at `WP35-M7f` by `git show`, copied into this worktree only to be run, and removed; none is committed.

## Runs

Each sequence through the node once, by `scratchpad/c7runs/run_all.sh` (not kept), Fri 01 Jan 2027, 05:27:21 to 05:34:14: the summary lines are in `coverage/matrix-c7.md`. Each node was started and stopped by its own PID (`compare.started`).

## Checks

- `uv run --frozen ruff format --check notes/mission-3/research/reuse/roundtrip`: 85 files already formatted (four were reformatted by `ruff format` first).
- `ruff check --no-force-exclude` on the same folder: all checks passed (one import order fixed by `--fix`).
- `scripts/check_vocabulary.py --terms ... --allow ...`: no listed word (13 terms, 43 allowed hits); section 8 read by eye.
- `tests/scripts/test_no_local_paths.py` and `test_research_record.py`: 201 passed.
- The coverage tests with WP33's `tests/test_app.py`, `test_gaps.py` and `test_worker.py`: 96 passed (`tests/test_c7.py` written first; it failed on the missing module, then on F-15, F-14 and the hash, before each change).
- **The mitigations proofs**, `pytest notes/mission-3/research/mitigations/proofs` (05:35 to 05:36): 36 passed, 5 failed, each by a change this unit was asked to make:
  - `entries_test.py`, 3 of 5: M7c's `Entries` is now inside `GameWorkerApp` (F-14). Its "before" check, that C6's worker application writes no entry, now finds the 2 entries; and its own `Entries`, a subclass, raises a settled move a second time (a `KeyError` on the kept move offline; a doubled ledger through the node). The proof's subclass is now redundant.
  - `refusals_test.py`, 2 of 9: M3's proof pins CheckTx's old log, `"malformed draft"`; the log is now F-15's JSON.
  - No hash a proof pins moved: `readings_app.py` and `fourth_app.py` keep their own.
- **M7b's, M7e's and M7f's proofs** on this harness (`replay_test.py`, `replay_g_test.py`, copied in and removed): 11 passed. Their recorded hashes move, as any recorded by C6's worker path must: `replay_app.py gating.worker` today gives first run `7bd9fed9089ae1e7` with 2 ledger entries (their page: `0f7ea7daf16325f4`, 0 entries), the halt at index 7 of 10 with the world in or out (theirs: 4, then 7), and option (e) `dd54b6df3600d830` on both runs; `replay_g.py gating.worker` gives `963c5d59fe11e86a` on both runs, 8 reads in the copies, 0 in the replay, 16 served. On `fishery.fixed` the replay now halts at index 3 of 18, where their page has 13 with the world out of the hash: the results' hash stops it at the first differing reading (52.00 against 40.00).
