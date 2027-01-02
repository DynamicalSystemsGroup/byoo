# WP35-M2: trace of the actuator worker's page (F-3, F-9 to F-11)

The unit writes `notes/mission-3/research/mitigations/worker.md`, `notes/mission-3/research/mitigations/proofs/worker_batch.py` and `worker_batch_test.py`, and this trace, nothing else (R-8). It works under `work-packages/WP35-scope-of-work.md` (D-5; R-5 to R-8, R-11, R-12), the briefs `work-packages/briefs/wp35-common.txt` and `wp35-m2-brief.txt`, and the standing rule of `MISSION-3-decisions.md`, Fri 01 Jan 2027, 02:22. The worktree is `WP35-M2`, cut from dev at `0a0c062e2`. Written from 03:09 to 03:17 (`TZ=America/New_York date`).

## What was read

- `AGENTS.md`; both briefs; `WP35-scope-of-work.md` whole; `WP35-decisions.md` (all rows); `MISSION-3-decisions.md`, rows of 02:08, 02:09 and 02:22; `WP32-decisions.md`, 19:51 and 20:39; `notes/mission-3/design/whole-design-review.md` (section 1: W-1, A3, L-1 to L-8).
- M1's page and proof from branch `WP35-M1` at `cf790c45a` (`git show`: `profile.md`, `proofs/duplicates.py`, `proofs/conftest.py`); M5's page, `time.md`, on dev.
- The round trip: `findings.md` (F-1 to F-12), `worker.md`, `app/worker_app.py`, `app/worker.py`, `app/fishery_app.py`, `compare.py`, `compare_worker.py`, `node/configure.py` (the profile's keys), `tests/conftest.py`, `tests/test_worker.py`, the head of `tests/test_node.py`.
- `spec/functional/base.py` (`key_of`, `HeldState`, `Queued`, `actuation_state`, `settle`); `spec/logical/components.py` (`raise_events`); `tests/support/world.py` (`Actuator._stale`, `actuate`).
- The contracts: C-B1's interface, C-B1.2, C-B1.6, C-B1.14, C-B1.15, C-B2.6; C-B5.14 to C-B5.16, C-B5.25 to C-B5.31, C-B5.34 to C-B5.37. The glossary, section 8 read by eye.
- Public sources, each read on Fri 01 Jan 2027 between 03:05 and 03:09 (read only; nothing run):
  - CometBFT v0.38.17: [`docs/core/configuration.md`](https://github.com/cometbft/cometbft/blob/v0.38.17/docs/core/configuration.md) (`[rpc]`: the subscription buffer, the slow client); [`rpc/core/events.go`](https://github.com/cometbft/cometbft/blob/v0.38.17/rpc/core/events.go) (the subscription limits); [`docs/core/subscription.md`](https://github.com/cometbft/cometbft/blob/v0.38.17/docs/core/subscription.md) (silent on reliability).
  - [Transactional outbox](https://microservices.io/patterns/data/transactional-outbox.html), microservices.io; [Idempotent requests](https://docs.stripe.com/api/idempotent_requests), Stripe's API reference; [ICS-004](https://github.com/cosmos/ibc/blob/main/spec/core/ics-004-channel-and-packet-semantics/README.md), the IBC specification.
- No private source was opened, and no read-only clone was read.

## Calls (the writer's, as defaults)

1. **F-3: option (c), the packet's A3 (b)**, with text proposed for C-B5.37 (P-1). (a) re-acts on replay; (b) leaves the design contradicting its engine; (d) hangs a call on a lost receipt. `worker.md`, section 2.2.
2. **G-W1 (new): the status guard and the held reply.** Per-case order would add a wait rule the contracts lack (his). Section 2.3.
3. **The execute's taking counts from the resolving block's instant**, answering M5's pointer with no text. Section 2.4.
4. **F-9: the position half at the sending, the tokens at the system of record**, with text for C-B5.14 (P-2). Per-case send order is named for him, not proposed. Section 3.
5. **F-10: the application's map now, `spec/` keyed by sequence index in phase 4**; no contract change. Section 4.
6. **F-11: (d), a lone receipt closes its own batch**, with text for C-B5.31 (P-3). The clause already closes a batch on the cannot be determined entered at a job's bound. (c), the open batch, is proved as the fallback, and (b), the mempool hold, is refused for its endless empty blocks. Section 5.
7. **G-W2 (new): the system of record keyed by C-B1.15's key, otherwise at most once**, with a reading of C-B1.2 for him. Section 6.
8. **G-W3 (new): the worker pulls `block_results` from a durable cursor**, with the slow-client setting on. Section 6.
9. **The proof's evidence of no empty blocks** is the mempool's size (`num_unconfirmed_txs`) once the receipt commits, a state of the node, not a count over a timed window.

## Test first

`worker_batch_test.py` was written before `worker_batch.py` and failed at collection (`No module named 'worker_batch'`). The first code passed 4 of 6, the node test included. Both failures were the tests'. Before open_season a position is none, not a stage. And open_season's write reads no token, so acting on it twice says done twice. The re-act test now uses a harvest, whose second act says mismatch: G-W2 as the page states it. Final: 6 passed in 20.5 s (03:16).

## Evidence bearing on past calls and new gaps (standing rule, 02:22)

- **F-11's smallest change** (WP33's finding: none, or the proposal holding a lone signal): the held signal is refused here on M1's measured empty-block rate. The page proposes (d), with (c) proved. For the PM.
- **The packet's A3** (his): the text for its option (b) is drafted here as P-1, with P-2 for C-B5.14. For the PM, toward the packet.
- **New, traded in the page**: G-W1, G-W2 and G-W3 (sections 2.3 and 6). None is deferred.

## The review's fix round (Fri 01 Jan 2027, 03:19 to 03:23)

PM15 relayed the fresh review, which passed the unit with seven fixes, all made: P-3 reaches declared criteria for a receipt with no request pooled (his, C-P4.8), and its batch-of-two test line is narrowed; P-4 revises C-B5.35's first test line (a change of position alone, caught by the status guard); C-B1.2 is stated as a reading, not text; P-1 revises C-B5.37's test column; the stale section references are fixed; WR-4 is linked and dated; `Keyed`'s record is named the emulation's, with WK-3 carrying the restart; G-W1's 0.3 s is stated as an estimate from F-12. The wait in `worker_batch.py`'s `on_node` stays a bounded poll on the worker's record of each key (50 ms, with a 30 s deadline), named so in a comment: WP33's worker, imported and not edited, offers no event to wait on. The proof ran again at 03:23: 10 calls, 0 differ, the five receipts as pasted.

## Checks

```text
$ uv run --frozen ruff format --check notes/mission-3/research/mitigations/
4 files already formatted
$ uv run --frozen ruff check --no-force-exclude notes/mission-3/research/mitigations/proofs/
All checks passed!
$ uv run --frozen python scripts/check_vocabulary.py --terms scripts/vocabulary-prose-terms.txt --base notes/mission-3/research/mitigations
vocabulary: no listed word in notes/mission-3/research/mitigations (13 terms, 0 allowed hits)
$ uv run --frozen pytest tests/scripts/test_no_local_paths.py -q
2 passed in 0.44s
$ uv run --frozen --with grpcio-tools==1.86.1 --with grpcio==1.86.1 --with protobuf==7.37.1 --with websockets==17.4 pytest notes/mission-3/research/mitigations/proofs/worker_batch_test.py -q
6 passed in 20.55s
```
