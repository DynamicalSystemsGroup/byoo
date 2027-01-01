# WP35-M3: trace

Refusals and the chain, F-4 and F-6 (L-6), with the held request refused at its bound. The page is `notes/mission-3/research/mitigations/refusals.md`; the proof is in `notes/mission-3/research/mitigations/proofs/` (`refusals_app.py`, `refusals_test.py`). Worktree `byoo-wt/WP35-M3`, branch `WP35-M3`, from `dev` at `707cc920d`. Times are from `TZ=America/New_York date`.

## What was read

- The briefs: `work-packages/briefs/wp35-common.txt` and `wp35-m3-brief.txt`. `AGENTS.md`. `work-packages/WP35-scope-of-work.md`, whole. `WP35-decisions.md`, every row. `MISSION-3-decisions.md`, the rows of 02:08, 02:09 and 02:22.
- WP33's round trip: `README.md`, `findings.md` (F-1 to F-8), `compare.py`, `app/fishery_app.py`, `bindings/server.py` and `__init__.py`, `node/configure.py` (`node_home`, `start`, `stop`), `tests/test_gaps.py`, `tests/test_profile.py` (its helpers), `tests/conftest.py`, `run.sh`.
- The packet's L-2 and L-4 to L-7, and PC1 (`notes/mission-3/design/whole-design-review.md`). `notes/mission-3/design/sequencing.md`, section 9. `notes/mission-3/design/trade-studies/ledger.md` (criterion 4 and its rescoring). `notes/mission-3/research/reuse/proofs/README.md`, on refusals and heads.
- The contracts (`notes/mission-2/architecture/contracts/`): C-B3.7 to C-B3.9, C-B3.13, C-B3.17, C-B4.4, C-B5.2, C-B5.7, C-B5.16, C-B5.28 to C-B5.31, C-B5.33, C-B5.35, C-B5.36, C-P4.1, C-P4.2, C-P4.6, C-P4.9 and C-P4.11.
- `spec/functional/base.py`: `Event`, `Envelope`, `entry`, `check_chain`. Read, not imported by the proof.
- M5's page, `notes/mission-3/research/mitigations/time.md` at `3974647d8` (branch `WP35-M5`), read by `git show`.
- The glossary, section 8, read by eye.
- Public sources, each read on Fri 01 Jan 2027 between 02:40 and 02:47:
  - CometBFT v0.38.17 `spec/abci/abci++_app_requirements.md` and `spec/abci/abci++_methods.md`;
  - Cosmos SDK v0.50.13 `docs/docs/learn/advanced/00-baseapp.md` and `docs/docs/learn/beginner/01-tx-lifecycle.md`. The docs site's pages answered 404; the tag's tree was listed with `gh api`;
  - Hyperledger Fabric's transaction flow page;
  - etcd's raft `README.md`.
  
  The links are in the page's section 2.

No private source was opened. No command was run inside a reference clone.

## Calls, with their reasons

| Time | Call | Reason |
|---|---|---|
| 02:45 | Option (b), the refusal record carried by the next block, with the rig's file written before the reply | The only option that rebuilds the heads from the blocks alone, replies at once, keeps the credential out and leaves no silent drop. It rides M5's path (clock item, wake) |
| 02:45 | The heads and the last record number go in the state the app hash covers | So a replay that came out differently halts instead of forking a chain (P-1) |
| 02:45 | The record holds no digest of the request | A digest of bytes that carry a credential is a function of the credential (C-B4.4) |
| 02:45 | Records only on `CheckTxType.NEW` | A recheck would write the same refusal twice |
| 02:46 | G-R1 found: WP33's `CheckTx` gives "case not held" code 4 at entry (checked directly: `FisheryApp().check_tx` on a request naming another case) | Against C-B5.7 and C-B5.29. Traded in the page's section 7; WP33's file is not edited; reported to the PM |
| 02:46 | G-R2 named and reported to the PM, not traded here | It is identity's (C-B4.4), not refusals' |
| 02:47 | The wake in the proof is a callable sending a wake item over the RPC from its own thread | The bindings' server runs the application's methods on one event loop, so a blocking call from `CheckTx` would stall it |
| 02:48 | The restart test waits for the empty block that carries the last app hash before refusing | The first run showed that block carrying the pending record (`needProofBlock`); a record may ride any block |
| 02:49 | No contract change. C-B3.8's "when the base records it" is read as the carrying block, for his sight, with no text | As M5 did for "at once" |

## The proof, test first

1. `refusals_test.py` was written first. Run: `ModuleNotFoundError: No module named 'refusals_app'`, 1 error.
2. `refusals_app.py` was written. The unit tests: 4 passed. The full file: 5 passed, 1 failed. The restart test found `first.last == 1`, because the empty block carrying the app hash had carried the record.
3. The test now waits for that block first. Result: 6 passed in 14.11 s, then 6 passed in 11.73 s (02:48).

The nodes were CometBFT v0.38.17 from WP33's cache on 127.0.0.1, one validator, each started and stopped by its own PID through `compare.started`. `pgrep -fl "cometbft start"` after the runs listed none.

## The checks' output

Pasted in the section below, from the run before the commit.

```text
$ uv run --frozen ruff format --check notes/mission-3/research/mitigations work-packages/WP35-M3-trace.md
4 files already formatted
$ ruff check --no-force-exclude notes/mission-3/research/mitigations/proofs
All checks passed!
$ check_vocabulary
vocabulary: no listed word in notes/mission-3/research/mitigations (13 terms, 0 allowed hits)
vocabulary: no files to scan in work-packages/WP35-M3-trace.md
$ pytest tests/scripts/test_no_local_paths.py -q
..                                                                       [100%]
2 passed in 0.41s
```

The vocabulary script takes a folder, so the trace was checked by grepping it for the term file's words: no hit.

## The review's fixes (02:55)

PM15 relayed a fresh review that passed M3 with four wording fixes and one nit, all made in `refusals.md`. (1) The `ProcessProposal` paragraph now says what happens under several validators: one lacking the file rejects every block that carries a record, so the check is dropped or cut to form only (the one-validator bound). (2) Row (d) and the C-B4.4 row now point to G-R2, which is placed in a WP35-M7 unit of its own. (3) The record number and the last number carried are named as new counted state against C-B5.29's "no state but one chain's head", a reading for his sight; $r$ is not the sequence counter. (4) The C-B3.8 row now reads "in the carrying block's order", and the proof covers the chain of no case. The nit: the proof's application is 144 lines, not about 110. No code changed. The checks after the fixes:

```text
$ uv run --frozen ruff format --check notes/mission-3/research/mitigations work-packages/WP35-M3-trace.md
4 files already formatted
$ ruff check --no-force-exclude notes/mission-3/research/mitigations/proofs
All checks passed!
$ check_vocabulary --base notes/mission-3/research/mitigations
vocabulary: no listed word in notes/mission-3/research/mitigations (13 terms, 0 allowed hits)
$ pytest tests/scripts/test_no_local_paths.py -q
2 passed in 0.40s
```

## The restart test under load (03:09)

PM15 reported that `test_a_restart_before_any_block_keeps_the_refusal_in_the_rigs_file` failed once in gate pm15-8, while two other units were running nodes. It passed on both reruns.

**Reproduced.** The test ran 10 times in a loop. Beside it ran WP33's `tests/test_profile.py` and this file's other tests, in parallel, each on nodes this unit started and stopped by their own PIDs. Runs 2 and 6 failed, in the same place: line 157, the harvest's `broadcast_tx_commit` after the restart, with `urllib.error.URLError: <urlopen error [Errno 61] Connection refused>`.

**Cause.** The restart's readiness check waited only for the fresh application's sequence index to reach the first run's (`again.seq == first.seq`). The node's handshake replays the stored blocks to the application before it opens its RPC. So that condition can hold while the RPC still refuses connections, and under load the gap is long enough for the harvest to arrive first. The 2.5 s window was not the cause: no run failed there.

**Fix.** Only the test changed; the application did not.
- Readiness now also waits for the node's own RPC to answer: `answering(home)`, a status call that returns False while the connection is refused.
- The two wall-clock assumptions now assert the property instead of an exact height.
  - The wait for the empty block that carries the app hash is `height > at`, not `== at + 1`.
  - After the window, the test asserts three things: no block up to the current height carries a refusal record, the application has carried none (`first.last == 0`), and the file holds the record.

**Loop after the fix**, with the same load: 12 of 12 passed (6.3 to 6.9 s each). The whole file then passed: 6 in 11.16 s. `pgrep` afterwards listed none of this unit's nodes.
