# WP36-K5: trace

An outside change of non-finite value stops the node (`work-packages/briefs/wp36-k5-brief.txt`, with `wp36-common.txt`). Worktree `../byoo-wt/WP36-K5` on branch `WP36-K5`, from `dev` at `c9d523e3d`. Started Fri 01 Jan 2027 (`TZ=America/New_York date`); the trace written from 22:51.

## Read

The two briefs and `AGENTS.md`; `roundtrip/app/fishery_app.py`, `app/worker_app.py`, `coverage/carrier.py`, `coverage/game_app.py`, `coverage/c5.py`, `coverage/c6.py`, `coverage/c8.py` and `coverage/tests/test_c8d.py`; `mitigations/proofs/replay_g.py`; `closure/fishery/ledger.py`, `sequenced.py`, `oracle.py` and `closure/adapter/operations.py`; E4c's `batched.py` at branch `WP36-E4c` (not on `dev`), by `git show`; `spec/functional/base.py` around `_dump`; `WP35-findings.md` O-20; the capability matrix's O-20 row; WP33's README on the application.

## Calls, each with its reason

1. **The smallest shared place.** Every application named reads a transaction through WP33's `fishery_app.decode`: `FisheryApp` and `WorkerApp` directly; `GameApp`, `Carrier` and all below it (`C5App`, `Carried`, `GameWorkerApp`, `Logged`, `Stamped`, E4c's `Batched`, `ListingApp`, `OperationsApp`, `OracleApp`) through `carrier.item`, which maps decode's `ValueError` to `(None, None)`. So the value check is decode's "outside" form, and C5App's `_formless` needs no edit: it reads through `carrier.item`, which now gives no form for such a change.
2. **The check is the hash's own.** The crash is `spec/`'s `_dump`, `json.dumps(..., allow_nan=False)`, on a held change. The form is now a non-empty object that `json.dumps(v, allow_nan=False)` encodes, at any depth (so C5's `{case: {fact: value}}` too; an overflowing `1e400` reads as inf and is caught). The brief's words were "plain finite numbers or text"; none and booleans are kept, since path B's sequence sends `None` and the gate sequences `True` through the node, and the hash takes both. A narrower whitelist would refuse those runs; this refuses exactly what raised.
3. **Each phase on `FisheryApp`.** A new `read(tx)` gives decode's pair or `(None, None)`. `PrepareProposal` leaves out one of no form (it raised on it before); `ProcessProposal` rejects a block holding one (it raised); `FinalizeBlock` reads with `read`, and `_finalize` gives a transaction of no form `ExecTxResult(code=1)`, changing no state and hashing nothing (it raised). `Carrier`'s phases already leave out (`tagged_only`) and reject (`peeled`) a `None` kind; its `FinalizeBlock` passes `(None, None)` down to the same guard.
4. **Item 3, a faulty proposer's block.** With one validator every block passes the application's own `ProcessProposal`, which rejects it. A block that reaches `FinalizeBlock` anyway (a faulty proposer past a correct validator's rejection is out of the fault model; a replay re-runs only committed blocks) is given code 1 per such transaction, not hashed: checked by the test's last assertion on the five applications, and on E4c's `Batched` below. One exception, reported to the PM below.
5. **The tests' place.** C8d's `CRASHES` holds blocks `FinalizeBlock` raised on, each checked at `ProcessProposal` on one application. This case runs every phase on five applications, two of them closure's (`Logged`, `Stamped`), which the harness's tests cannot import; so both named tests are in `closure/fishery/tests/test_sequenced.py`, which imports the harness, and `CRASHES` is unchanged.
6. **The node test sends the ledger sequence after the NaN change.** A NaN change is held until a later call hashes it: in process on `Logged`, a NaN change before any of the ledger sequence's first eight calls raised at a later call (scratch run, 16 of 18 placements raised `ValueError`; before the last call none follows). So the test broadcasts the NaN change, then the whole sequence, and asserts code 1 and every call committed.
7. **Records.** WP35's capability matrix, the C-B5.29 row where O-20 is described, names the value check; WP33's README, where the application's outside changes are described, gains one line. `closure/README.md` cites no O-20: unchanged.

## Which applications it reaches, and how each was checked

| Application | Path to decode | Checked |
|---|---|---|
| `FisheryApp` (WP33-U4) | direct | named test, five applications |
| `WorkerApp` (WP33-U5b) | direct, `FisheryApp`'s phases | scratch, in process: code 1, left out, rejected, code 1 |
| `GameWorkerApp` (WP35-C6) | `carrier.item` | named test |
| `C5App` (WP35-C5) | `carrier.item`, then `_formless` | named test |
| `Logged` (E4) | `carrier.item` | named test, and through the node |
| `Stamped` (E4b) | `carrier.item` | named test |
| `Batched` (E4c, branch `WP36-E4c`) | `carrier.item` | scratch: E4c's `batched.py` from `git show`, on this worktree: code 1, none kept, rejected, code 1, for NaN, inf and C5's form with -inf |
| `OracleApp` (E5), `OperationsApp` (adapter) | `carrier.item` | scratch, in process: as above |
| `c8.Worked` (WP35-C8), `replay_g.Proposed` (M7f) | `carrier.item` at entry; `replay_g.decode` in their own `FinalizeBlock` | scratch: refused at CheckTx, left out, rejected; a faulty block: `Proposed` rejects it and `FinalizeBlock` gives code 1 (K5b, round A) |

## Reported to the PM

- **K5-G1, a faulty block on `c8.Worked` and `replay_g.Proposed`.** Their own `FinalizeBlock` reads with `replay_g.decode`, which calls WP33's `decode` and raises on a transaction of no form; the wrap in `c8.Worked.process_proposal` catches it there, not in `FinalizeBlock`. Reached only by a block no correct validator accepts (both reject it at `ProcessProposal`, and CheckTx refuses it). A fix is about 5 lines in `c8.py` (read `replay_g.decode` as `(None, None)` on `ValueError` in `FinalizeBlock` alone; changing `replay_g.decode` itself would let `Proposed.process_proposal` accept a block of no form). Past this unit's 60-line stop: for a T or fix unit (02:22 (1)).

## Tests first

The named tests before the fix (scratch, summary of the `-k k5` run):

```text
16 failed, 18 deselected in 3.85s
  13 x  assert 0 == 1            (CheckTx took the change, code 0)
   2 x  AttributeError: 'float' object has no attribute 'items'   (C5App's FinalizeBlock, the flat form)
   1 x  ValueError: Out of range float values are not JSON compliant: nan
        RuntimeError: broadcast_tx_commit ... 'txSub was canceled (reason: CometBFT exited)'
```

After the fix: `16 passed, 18 deselected in 12.14s`.

## Checks

Each run with the pins written out in full (`uv run --frozen --with grpcio-tools==1.86.1 --with grpcio==1.86.1 --with protobuf==7.37.1 --with websockets==17.4`; the closure's adapter tests also `--with mcp==2.4.1 --with click==8.5.1`, as E5's record says; a first closure run without them stopped at collection, `No module named 'anyio'`), `PYTHONDONTWRITEBYTECODE=1`, `pytest -p no:cacheprovider`, each node the cached CometBFT on 127.0.0.1 started and stopped by its own PID through `compare.started`:

```text
pytest notes/mission-3/research/reuse/roundtrip     216 passed in 248.63s (0:04:08)   exit 0
pytest notes/mission-3/closure                      213 passed in 258.87s (0:04:18)   exit 0   (22:58)
ruff format --check (closure, roundtrip)            149 files already formatted
ruff check --no-force-exclude (closure, roundtrip/app, roundtrip/coverage)   All checks passed!
check_vocabulary --base notes/mission-3/closure     no listed word (13 terms, 0 allowed hits)
check_vocabulary --base .../reuse/roundtrip         no listed word (13 terms, 0 allowed hits)
test_no_local_paths (after git add)                2 passed
```

No private source opened; no reference clone run.

## K5b: K5-G1 closed (PM15, Fri 01 Jan 2027)

K5 was accepted at 56 lines and committed (`bb3e6d115`). PM15 took the hash's own check over a whitelist, for the reason in call 2, and sent K5-G1 back as K5b, on this branch.

1. **The fix.** `replay_g.read(tx)` gives `replay_g.decode`'s pair, or `(None, None)` on its `ValueError`. It is used in FinalizeBlock alone: `Proposed.finalize_block` and `c8.Worked.finalize_block` read with it, so a faulty block's transaction of no form reaches WP33's `_finalize` guard and is given code 1, not hashed. `replay_g.decode` and both ProcessProposals are unchanged: `c8.Worked.process_proposal` rejects on decode's `ValueError`, and `Proposed.process_proposal` would accept a `None` kind.
2. **The test**, in `coverage/tests/test_c8d.py` beside C8d's crashes: `test_a_faulty_block_of_an_outside_change_not_finite_is_given_code_1`, on `c8.Worked` and `replay_g.Proposed`, in process, each on route choice. Before the fix: `2 failed, 6 passed`, each `ValueError: Out of range float values are not JSON compliant: nan`. After: `8 passed in 0.16s`.

Runs with the same pins (and E5's two), `PYTHONDONTWRITEBYTECODE=1`, `pytest -p no:cacheprovider`, each node by its own PID:

```text
pytest notes/mission-3/research/reuse/roundtrip     218 passed in 247.81s (0:04:07)   exit 0
pytest notes/mission-3/research/mitigations/proofs  52 passed in 289.19s (0:04:49)    exit 0
pytest notes/mission-3/closure                      213 passed in 258.49s (0:04:18)   exit 0   (23:13)
```

ruff format --check, ruff check --no-force-exclude, the vocabulary check and test_no_local_paths after `git add`: as pasted in the commit's report.

## Round A: the fresh review's two crashes (Fri 01 Jan 2027)

`Proposed.process_proposal` reads with `read` and rejects a block holding a transaction of no form, where `decode` raised; C5's `_decode` gives one `(None, None)`, so a faulty block's flat outside change gets code 1, where `_finalize` raised `AttributeError` (O-20's leftover), on C5's application and on closure's `OracleApp`, which subclasses it and keeps both methods. The test, in `test_c8d.py`: red at 23:36:44, `ValueError: Out of range float values are not JSON compliant: nan` (the C5 half alone, in scratch: `AttributeError: 'int' object has no attribute 'items'`); green at 23:36:58, `9 passed`. Same pins and flags, each node by its own PID:

```text
pytest roundtrip/coverage/tests                     158 passed in 196.25s (0:03:16)   exit 0
pytest mitigations/proofs/replay_g_test.py          5 passed in 33.14s
pytest closure/fishery/tests/test_sequenced.py      34 passed in 23.84s   (23:41)
ruff format --check, ruff check --no-force-exclude  touched files: formatted, all checks passed
check_vocabulary (prose, identifiers)               no listed word; no retired name
```

Round B (PM15): `test_oracle.py`'s `test_a_faulty_block_s_flat_outside_change_is_given_code_1_not_raised_on`, red at 23:43:44 with the C5 line reverted (`AttributeError: 'float' object has no attribute 'items'`), green at 23:43:49 with it restored; `test_oracle.py` 56 passed in 35.10s (23:44); ruff and the vocabulary check clean.

Round A's numstat (added, deleted): `replay_g.py` 5, 4; `c5.py` 1, 1; `test_c8d.py` 8, 0; `matrix.md` 1, 1; this trace 16, 2: 31 added, 8 deleted.
