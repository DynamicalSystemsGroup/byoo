# WP35-C5: trace

Execute jobs with their bound, several cases and actors, and batches under a count rule (D-1 to D-3), in `notes/mission-3/research/reuse/roundtrip/coverage/`.
- **C5a** (`42568828f`, 647 lines): the code and tests, on branch WP35-C5 from dev at `9a41f6032`. It stopped at the 600-line bound.
- **C5b** (this commit): the fragment, this trace, and C5a's review fix, on branch WP35-C5b from `42568828f`.

Briefs: `work-packages/briefs/wp35-common.txt`, `wp35-c-common.txt` and `wp35-c5-brief.txt`, with PM15's messages accepting the split and giving the review's fix and the 02:22 trade. No private source was opened, and no read-only clone was run.

## What was read

- `AGENTS.md`, its rules; `work-packages/WP35-scope-of-work.md`, whole; `WP35-decisions.md`, every row.
- The coverage harness: `README.md`, `drive.py`, `game_app.py`, `sequences/fishery.py`, `matrix-c1.md`, `tests/`.
- WP33's `compare.py`, `app/fishery_app.py`, `tests/test_profile.py` (R-8, the count's form), `bindings/server.py`, `node/configure.py`, and `findings.md` F-2, F-4, F-7 and F-11.
- `../../mitigations/time.md`, sections 3 to 5 (M5: option (c), the estimate's recorded answer, the proof plan); `mitigations/proofs/` (no proof of M5's to import); `credentials.md` (G-C2); the packet's section 4 (V1, V3) in `notes/mission-3/design/whole-design-review.md`.
- `tests/contract_examples/fishery.py` and `tender.py` (`identify`), and `tests/physical/test_phys_example_jobdesk.py` (the execute), all read, not imported.
- `spec/logical/oracles.py` (`execute`, `Jobs`), `spec/logical/components.py` (`oracle_calls`, `raise_events`, `reply`), and `spec/functional/base.py` (`supplied`, `decide`, `HeldState.spent`).
- `../../proofs/README.md`, section 2 (what `spec/` does not build), and `../../../sequencing/README.md`, 6.3.
- The clauses cited in `matrix-c5.md`, each checked to exist in `notes/mission-2/architecture/contracts/`: C-B2.6, C-B3.13, C-B3.17, C-B5.2, C-B5.26, C-B5.27, C-B5.31, C-B5.33, C-B5.34, C-B5.36, C-B5.37, C-P4.6, C-P4.8, C-P4.10, C-P4.13.
- For the trade, CometBFT at the tag v0.38.17 (public, read Fri 01 Jan 2027):
  - [`consensus/replay.go`](https://github.com/cometbft/cometbft/blob/v0.38.17/consensus/replay.go): `replayBlocks`, `ExecCommitBlock`, and the app-hash assertions;
  - [`state/execution.go`](https://github.com/cometbft/cometbft/blob/v0.38.17/state/execution.go): `ExecCommitBlock`, and `TxResultsHash` in `updateState`;
  - [`state/validation.go`](https://github.com/cometbft/cometbft/blob/v0.38.17/state/validation.go): `validateBlock`'s `LastResultsHash` check.

## Calls, with their reasons

1. **One game for the three capabilities.** The harbour is the fishery (imported from `sequences/fishery.py`) on two cases, with two actors and an execute. Several cases and actors, the job's bound and the count rule are all shown on one declaration.
2. **Several actors need a credential per call.** C3b's and C6's carriers are not on dev, so C5a carries a synthetic token in the request transaction. It is folded with theirs after the gate (PM15). The tokens sit in the node's block store, G-C2's shape.
3. **n from the index.** `spec/`'s `raise_events` always raises the decision event, so no resolution raises none. The limit is lifted anyway, and held to WP33's base column on the fishery's fixed sequence, on the base and in the application.
4. **The count rule holds a batch.** WP33's `close_at` caps a block (its R-8 accepts blocks below the count). `C5App` withholds a batch until its count of requests and receipts, or until a job at its bound closes it (V1). A held batch makes empty blocks while pooled, as M5 found.
5. **The execute's bound, in `spec/`'s form.** `spec/` takes an execute's answer in its resolution, and reads an oracle's TimeoutError as cannot be determined. So the base column is that, and the answer as a signal at its own index is a cannot-run row (default 3). The stub `Oracle` is slow on its first ask of a deep survey and fast on a later ask, as a warm oracle is; nothing in `c5.py` times the wait.
6. **The clock item's stand-in.** No proof of M5's is under `mitigations/proofs`, so `c5.py` states the stand-in. It is option (c), with the answer recorded in the block (M5, section 4). Arrivals, due instants, the wake and time criteria are left out, since no sequence reads them.
7. **The driver.** A group is broadcast without waiting, then waited on until committed or `HOLD` blocks pass: it waits on the node's state, with no fixed sleep. Under the null, each call is waited on, as C1's driver does. A call is known by its request's hash.
8. **G-T2 reproduced.** This happened on C5a's first try, when the null's calls were sent together. It is recorded in the fragment as evidence that agrees with M1's trade. It is not a new gap.
9. **Review fix (PM15, C5a's fresh review).** `c5.py`'s docstring no longer says the answer is "waited on at most the job's bound". It now says nothing in the module times the wait: the bound is the oracle's own TimeoutError, read as `spec/` reads it. The docstring changed and no code did, so no test was added.
10. **Gaps (02:22 rule).** One new gap: WP33's app hash covers neither an execute's answer nor the results. It is traded in the fragment over six options, five criteria and a sweep. The pick is (f), the answer recorded in the block with the app hash covering the results. No contract's meaning changes, so nothing goes to him, and no past trade is reopened. The two differs rows are F-7 instances, with no new finding numbered.

## The runs and checks

Each sequence was run through the node once, in both forms with their replays, from 04:58:05 to 04:59:31:
- `harbour.cases`: 10 calls, 0 differ, in both forms.
- `harbour.jobs`: 6 calls, 0 differ, in both forms. As it stands, the replay asked the oracle 3 times and its results differed (exit 1). On the clock item, the replay was the same.
- `harbour.counted`: 12 calls, 0 differ, with call 10 held past its group, in both forms.
- `harbour.bound`: 5 calls, 2 differ, as it stands (held, never committed; exit 1). On the clock item: 0 differ.

They are pasted whole in `matrix-c5.md`. Every node was started and stopped by its own PID (`compare.started`), and none was left running.

The checks, at 05:01:

```text
$ uv run --frozen --with grpcio-tools==1.86.1 --with grpcio==1.86.1 --with protobuf==7.37.1 pytest <coverage>/tests -q
15 passed in 1.74s
$ uv run --frozen ruff format --check <coverage>
12 files already formatted
$ uv run --frozen ruff check --no-force-exclude <coverage>
All checks passed!
$ uv run --frozen python scripts/check_vocabulary.py --terms scripts/vocabulary-prose-terms.txt --allow scripts/vocabulary-prose-allow.txt
vocabulary: no listed word in spec, tests, notes/mission-2/architecture/contracts, notes/mission-3, notes/directions (13 terms, 43 allowed hits)
$ uv run --frozen python scripts/check_vocabulary.py --terms scripts/vocabulary-prose-terms.txt --base <coverage>
vocabulary: no listed word in notes/mission-3/research/reuse/roundtrip/coverage (13 terms, 0 allowed hits)
$ uv run --frozen pytest tests/scripts/test_no_local_paths.py -q
2 passed in 0.31s
```
- Fri 01 Jan 2027 05:04: the fresh review's four wording fixes applied by the PM: the counts line, the replay row (only `jobs` differs), the pick's note on C-B5.34's form, and the docstring's line break. No code changed.
