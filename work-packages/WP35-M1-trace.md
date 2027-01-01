# WP35-M1: trace of the engine's profile page (F-1, F-2 with G-T2, L-4, L-5 with F-12)

The unit writes `notes/mission-3/research/mitigations/profile.md`, `notes/mission-3/research/mitigations/proofs/` (`duplicates.py`, `test_duplicates.py`, `conftest.py`) and this trace, nothing else (R-8). It works under `work-packages/WP35-scope-of-work.md` (D-5; R-5 to R-8, R-11, R-12), the briefs `work-packages/briefs/wp35-common.txt` and `wp35-m1-brief.txt`, and the standing rule of `MISSION-3-decisions.md`, Fri 01 Jan 2027, 02:22. The worktree is `WP35-M1`, cut from dev at `ccbe53b75`. Started Fri 01 Jan 2027, 02:34; written by 02:48 (`TZ=America/New_York date`).

## What was read

- `AGENTS.md`; both briefs; `WP35-scope-of-work.md` whole; `WP35-decisions.md` (all rows); `MISSION-3-decisions.md`, rows of 02:08, 02:09 and 02:22; `WP33-decisions.md`, rows of 01:44, 02:05 (both) and 02:06 (both); `WP30-decisions.md`, 09:41 (4).
- M5's page, `time.md`, from branch `WP35-M5` (`git show`). WP33-U6's runs from branch `WP33-U6` at `b79416eb0`, on the PM's message: its README's Latency section and `findings.md` F-12.
- `notes/mission-3/research/reuse/roundtrip/`: `README.md`, `findings.md` (F-1 to F-8), `app/fishery_app.py`, `node/configure.py`, `compare.py`, `latency.py`, `bindings/__init__.py` and `server.py` (`running`), `tests/conftest.py`, `test_profile.py`, the head of `test_gaps.py`. `notes/mission-3/design/whole-design-review.md` (A2, L-1 to L-8, PC1, PC4); `notes/mission-3/design/README.md` (S13, the engine's paragraph); `notes/mission-3/research/reuse/recommendation.md` (the revisions it needs).
- The contracts: C-B5.2, C-B5.6, C-B5.26, C-B5.29, C-B5.31, C-B5.36, C-P4.8, C-P4.10, C-P4.12, C-P4.13; the glossary, section 8 read by eye; `tests/contract_examples/fishery.py` (the world's variables).
- Public sources, each read on Fri 01 Jan 2027 between 02:37 and 02:40 by `curl` of the raw file or the public API (read only; nothing run):
  - CometBFT v0.38.17: [`mempool/clist_mempool.go`](https://github.com/cometbft/cometbft/blob/v0.38.17/mempool/clist_mempool.go) (`CheckTx`, `reqResCb`, `resCbFirstTime`, `Update`), [`mempool/nop_mempool.go`](https://github.com/cometbft/cometbft/blob/v0.38.17/mempool/nop_mempool.go), [ADR-111](https://github.com/cometbft/cometbft/blob/v0.38.17/docs/architecture/adr-111-nop-mempool.md), [`spec/abci/abci++_app_requirements.md`](https://github.com/cometbft/cometbft/blob/v0.38.17/spec/abci/abci++_app_requirements.md), [`types/params.go`](https://github.com/cometbft/cometbft/blob/v0.38.17/types/params.go), [`config/config.go`](https://github.com/cometbft/cometbft/blob/v0.38.17/config/config.go), [`docs/core/running-in-production.md`](https://github.com/cometbft/cometbft/blob/v0.38.17/docs/core/running-in-production.md), [`docs/guides/install.md`](https://github.com/cometbft/cometbft/blob/v0.38.17/docs/guides/install.md), `go.mod`.
  - `go.mod` at v0.38.27 and v0.40.1; `CHANGELOG.md` at v0.38.27; `spec/abci/abci++_methods.md` at v0.40.1, v1.0.1 and `main` (`next_block_delay`), and `proto/cometbft/abci/v1/types.proto` at v1.0.1.
  - [The releases API](https://api.github.com/repos/cometbft/cometbft/releases) (the latest five: tags, dates, assets). [The `cometbft/cometbft` image tags](https://hub.docker.com/r/cometbft/cometbft/tags), through Docker Hub's public tag API.
  - [Cosmos SDK ADR-070](https://github.com/cosmos/cosmos-sdk/blob/main/docs/architecture/adr-070-unordered-account.md); [draft-ietf-httpapi-idempotency-key-header-07](https://datatracker.ietf.org/doc/draft-ietf-httpapi-idempotency-key-header/).
- No private source was opened, and no read-only clone was read.

## Calls (the writer's, as defaults)

1. **F-1: (a) for the round trip; (c), the project's image in a stage of S13's Containerfile, for phase 4; (b) as the fallback.** (c) adds no toolchain and is the project's own build; both need his allowance. None was fetched or tried (default 6).
2. **F-2 with G-T2: (c), the cache off with a per-submission nonce at intake.** It is the only option meeting all four criteria at no cost in blocks or order. The nonce sits inside the request's value, where the application's `decode` and `draft` already ignore an extra field, so the proof needs no change to WP33's files. A same-batch repeat with an identity is joined by the application (C-B5.36), since the mempool does so only for byte-identical bytes.
3. **The 02:05 call is amended, not flipped.** The cache stays off and the move identity stays the only duplicate protection. Its premise that no cache means two calls are two moves fails under G-T2. The refused "nonce with the cache on" loses its reason for a per-submission nonce and becomes revisit trigger 1's answer. Both points are marked for the packet; the old position is kept in the page.
4. **Trigger 2 paces and does not refuse**, so no refusal type is added; refusing by rate is named as his (R-15) and not proposed.
5. **L-4: the block's bound never closes a batch; the item's bound needs text.** A batch cut by the block's bound goes on in the next block. The item's 1 MB bound has no base counterpart, so one sentence for C-B5.6 is proposed, for his review (R-15).
6. **L-5 with F-12: a wait per rig from its batch rule.** The proof's held-batch rate, 13.8 empty blocks a second at 10 ms, bears on F-12's single 10 ms; F-12's pick is kept for the null and refined for held batches. PC1's second point does not hold as worded, and its text is proposed (the ACE's default, not a contract).
7. **The proof's held count** is a subclass, `HeldCount`, that proposes nothing until its count is pooled. WP33's `close_at` only caps a block. Its empty-block count and `new_checks` count only `finalize_block` calls with no transactions and `CheckTx` calls of type NEW (rechecks left out).

## Test first

`test_duplicates.py` was written before `duplicates.py` and failed at collection (`No module named 'duplicates'`). The first code passed 3 of 5. One failure was the test's: a draft with a dict parameter is not hashable, so the test compares by equality. The other was the code's: the node's index lagged `broadcast_tx_commit`, so `waited` polls. The retry test then gained a check that the world did not change, confirmed to discriminate by a run in which a second identity's harvest moved the catch from 1.0 to 2.0. `held_rate`'s test was written and failed (no `held_rate`) before its code. Final: 6 passed.

## Evidence bearing on past trades and new gaps (standing rule, 02:22)

- **The 02:05 call (F-2)**: re-traded in `profile.md`, section 2.4. It is an amendment, for the packet.
- **F-12 (WP33-U6's trade, not yet merged)**: the held batch's empty-block rate at 10 ms, about 14 a second, bears on its single value for phase 4. Rescored in section 4 with U6's table kept. For the PM.
- **New, traded in the page**: G-T2 also holds under the null, inside the round before the first is committed, not only under held batches. An oversize call is refused by the mempool with no record (L-4's item bound). A late gossip of a committed transaction is pooled again with the cache off under several validators (trigger 1). Each is answered in its section.

## Checks

```text
$ uv run --frozen --with grpcio-tools==1.86.1 --with grpcio==1.86.1 --with protobuf==7.37.1 pytest notes/mission-3/research/mitigations/proofs -q
......                                                                   [100%]
6 passed in 29.59s
$ uv run --frozen ruff format --check notes/mission-3/research/mitigations
4 files already formatted
$ uv run --frozen ruff check --no-force-exclude notes/mission-3/research/mitigations
All checks passed!
$ uv run --frozen python scripts/check_vocabulary.py --terms scripts/vocabulary-prose-terms.txt --base notes/mission-3/research/mitigations
vocabulary: no listed word in notes/mission-3/research/mitigations (13 terms, 0 allowed hits)
$ uv run --frozen pytest tests/scripts/test_no_local_paths.py -q
2 passed in 0.42s
```

The proof's run of 02:45 is pasted whole in `profile.md`, section 2.6. Every node the unit ran was started and stopped by its own PID through WP33's `compare.started`; after the last run, no `cometbft start` process of the unit's remained.
