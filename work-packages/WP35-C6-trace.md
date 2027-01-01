# WP35-C6 trace (C6 and C6b)

The unit: identity gating, each refusal kind, the actuator worker across games, and replay (briefs `briefs/wp35-c-common.txt` and `briefs/wp35-c6-brief.txt`). C6 wrote the driver, the sequences and the tests, on branch `WP35-C6` at `94938d0ae`, cut from dev at `2a3bc1fe2`. It stopped at 607 lines, as the common brief requires. The PM accepted the 7-line overrun and asked for the fragment and this trace as C6b, on `WP35-C6b`, cut from `94938d0ae`. All times are from `TZ=America/New_York date`, Fri 01 Jan 2027.

## What was read

All repository files; no public source was needed, since the unit builds no mitigation. No private source was opened, and no command was run inside a reference clone.

- `AGENTS.md`; the two briefs; `briefs/wp35-common.txt`; `WP35-scope-of-work.md` (D-1 to D-3, R-1 to R-12, defaults 1 to 8).
- The coverage harness: `coverage/README.md`, `drive.py`, `game_app.py`, `sequences/fishery.py`, `matrix-c1.md`, `tests/`.
- WP33's files: `compare.py`, `compare_worker.py`, `app/fishery_app.py`, `app/worker.py`, `app/worker_app.py`, `bindings/server.py`, `tests/test_gaps.py` (L-6's replay form), `findings.md`.
- The mitigation pages `refusals.md`, `credentials.md` and `worker.md` (sections 1 to 4), with M3's and M7a's proofs (`refusals_test.py`, `credentials_app.py`, `credentials_test.py`). `readings.md`, `time.md` and `../blockchain.md` were searched for replay.
- Contracts: `README.md` section 5 (refusal types); C-B4.1 to C-B4.8; C-B5.2, C-B5.6 to C-B5.12, C-B5.16, C-B5.25 to C-B5.29; C-B3.1 to C-B3.18; C-P4.6.
- `spec/`: `logical/components.py` (`intake`, `role_check`, `Custodian`), `functional/base.py` (`KINDS`, `earlier`, `settle`, `key_of`, `decide`); `tests/contract_examples/tender.py` and `test_contract_tender.py`; `tests/support/world.py` (`Actuator`); `docs/vocabulary/glossary.md` section 8.
- `sequencing/README.md`, 6.3: another actor's repeat of an identity is refused at the role check today, which is known.
- The PM's heads-up at 04:21: C3's `drive_entry.py`, read at `2198283a8`.

## Calls and their reasons

1. **The game.** The call for bids, read from `tender.py` and not imported (default 2). Its roles, credentials and ledger reach every identity clause and most refusal kinds; the fishery has no roles. An actor is `issuer#subject` (C-B4.3), as M7a's entry carries it.
2. **Four paths in one driver** (`c6.py`), each by subclassing or wrapping, with nothing edited:
   - `Carried`, for WP33's path and G-C2;
   - `EntryApp` with M7a's `Intake`, imported from its proof, for identification at entry;
   - `GameWorkerApp`, U5b's application over `Carried`; its `_settle` is copied for the game's case, because `worker_app` keys a receipt on the fishery's;
   - `replayed`, in L-6's form, for both the carried path and the worker.
3. **The claims entry carries.** The entry carries the claims the game's mapping names, and the resolution maps them to roles as the base does. M7a's proof carries roles, but `spec/`'s role assignment reads claims.
4. **Entry refusals kept in the middle of `gating.entry`.** The lines after them then show F-4's shift of n honestly, instead of hiding it by putting the refusals last.
5. **The kinds the base gave, printed after each mark.** The columns show names only, and two kinds share the name `credential`.
6. **The overlap with C3's `drive_entry.py`** (the heads-up, 04:21). `Carried`, `calls`, `on_base` and `on_node`'s CheckTx line do what `CredentialApp` and its functions do. They were kept minimal and are left for the PM to fold at the gate (the PM, 04:27).
7. **Finding 1's test.** Replaying the worker's blocks was tried at 04:24 in a scratch script, and the node halted. `replayed` then took the worker path, so the driver's run carries the evidence.
8. **Finding 2's evidence.** The carried path replayed on `gating.worker` shows the 2 entries that the worker's run lacks.
9. **Scope.** The worker across C2's and C3's other games is left at the gate (the PM, 04:27); their sequence modules are not merged.

## Runs

- Tests first: `tests/test_c6.py` was collected at 04:21 and failed with no module `c6`. Then `c6.py` was written. Two test errors were fixed: the second call's caller, and a call action that is a write (the reply is queued under the worker). 14 passed, C1's included.
- The node runs of C6, between 04:22 and 04:25, are superseded by the pasted runs of C6b, 04:27:35 to 04:28:51, in `coverage/matrix-c6.md`, section The runs.
- Each node was started and stopped by its own PID through `compare.started`. Every wait was on the node's state: a commit, the RPC, or the replayed sequence index.

## The review's fixes (C6b)

The PM relayed four fixes from the fresh review. (1) Finding 1 and the C-B5.16 row now say where the halt comes from: WP33's app hash covers the emulated world, and with the world left out the replay still diverges at `close` and `award`. The review's node-free probe showed this (`scratchpad/c6-review/probe.py`, in the session's scratchpad, not committed). Options (e) and (f) were added. (2) The C-B4.4 row notes the CheckTx refusal, code 5, shown in the tests. (3) `gating.py`'s comment on the `ana2` bid now says it is refused. (4) Finding 2's row is now C-B5.7, the log step.

## Checks (C6b, on the worktree's tip)

```text
$ uv run --frozen ruff format --check notes/mission-3/research/reuse/roundtrip/coverage
12 files already formatted
$ uv run --frozen ruff check --no-force-exclude notes/mission-3/research/reuse/roundtrip/coverage
All checks passed!
$ uv run --frozen python scripts/check_vocabulary.py --terms scripts/vocabulary-prose-terms.txt --allow scripts/vocabulary-prose-allow.txt
vocabulary: no listed word in spec, tests, notes/mission-2/architecture/contracts, notes/mission-3, notes/directions (13 terms, 43 allowed hits)
$ uv run --frozen pytest tests/scripts/test_no_local_paths.py -q
2 passed in 0.34s
$ uv run --frozen --with grpcio-tools==1.86.1 --with grpcio==1.86.1 --with protobuf==7.37.1 pytest notes/mission-3/research/reuse/roundtrip/coverage/tests -q
14 passed in 0.19s
```
