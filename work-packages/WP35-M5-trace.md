# WP35-M5: trace of the time page (F-7, L-7)

The unit writes `notes/mission-3/research/mitigations/time.md` and this trace, nothing else (R-8). It works under `work-packages/WP35-scope-of-work.md` (D-5; R-5 to R-8, R-11), the briefs `work-packages/briefs/wp35-common.txt` and `wp35-m5-brief.txt`, and the standing rule of `MISSION-3-decisions.md`, Fri 01 Jan 2027, 02:22, in the worktree `WP35-M5`, cut from dev at `d7274783f`. Research and design only: no code written, no node run, no binary fetched. Started Fri 01 Jan 2027, 02:20; written by 02:31 (`TZ=America/New_York date`).

## What was read

- `AGENTS.md`; both briefs; `WP35-scope-of-work.md` whole; `WP35-decisions.md` (both rows); `MISSION-3-decisions.md`, rows of 19:33 (31 Dec), 02:08 and 02:09.
- `notes/mission-3/research/reuse/roundtrip/`: `README.md`, `findings.md` (F-1 to F-8), `node/TAG.md`, `prior-art.md` (Connect's part), `app/fishery_app.py`, `app/worker_app.py`, `app/worker.py` (its header), `tests/test_gaps.py` (L-7); `notes/mission-3/design/whole-design-review.md` (L-4 to L-7, A2, PC1).
- The contracts, `notes/mission-2/architecture/contracts/`: C-P4.6 to C-P4.13; C-B2.6; C-B1.12, C-B1.15, C-B1.16; C-B3's interface and C-B3.17, C-B3.18; C-B5.10, C-B5.28, C-B5.30, C-B5.31, C-B5.34 to C-B5.37; the C-B5 sequencing paragraph of `adapter.md`.
- `spec/logical/clock.py` (the clock sensor; "byoo has no clock"); the glossary, sections 8 and 9, read by eye.
- Public sources, each read on Fri 01 Jan 2027 between 02:20 and 02:29, by WebFetch or `gh api` (read only; nothing downloaded to run):
  - CometBFT v0.38.17: [`spec/consensus/bft-time.md`](https://github.com/cometbft/cometbft/blob/v0.38.17/spec/consensus/bft-time.md), [`spec/abci/abci++_methods.md`](https://github.com/cometbft/cometbft/blob/v0.38.17/spec/abci/abci++_methods.md), [`docs/core/configuration.md`](https://github.com/cometbft/cometbft/blob/v0.38.17/docs/core/configuration.md), [`mempool/clist_mempool.go`](https://github.com/cometbft/cometbft/blob/v0.38.17/mempool/clist_mempool.go) (`Update`, the `txsMap` check), [`config/config.go`](https://github.com/cometbft/cometbft/blob/v0.38.17/config/config.go) (defaults), [`consensus/state.go`](https://github.com/cometbft/cometbft/blob/v0.38.17/consensus/state.go) (`enterPropose`).
  - Proposer-based timestamps: [the spec's README at v0.40.1](https://github.com/cometbft/cometbft/blob/v0.40.1/spec/consensus/proposer-based-timestamp/README.md), [ADR-112 at v0.40.1](https://github.com/cometbft/cometbft/blob/v0.40.1/docs/references/architecture/adr-112-proposer-based-timestamps.md), [`types/params.go` at v1.0.1](https://github.com/cometbft/cometbft/blob/v1.0.1/types/params.go); the trees of v0.38.17, v0.38.27, v0.39.4, v0.40.1, v1.0.1 and v2.0.0-rc1, searched for PBTS files; the releases of v1.0.0, v1.0.1, v0.40.1 and v0.38.17 (dates and asset counts).
  - [Connect's `abci/proposals/README.md`](https://github.com/skip-mev/connect/blob/main/abci/proposals/README.md) and [its repository page](https://github.com/skip-mev/connect).
  - [IBC ICS-004](https://github.com/cosmos/ibc/blob/main/spec/core/ics-004-channel-and-packet-semantics/README.md).
  - Temporal: [workflow definition](https://docs.temporal.io/workflow-definition), [timers](https://docs.temporal.io/workflow-execution/timers-delays).
  - Tried and not used: Chainlink Automation's job scheduler page, which now reads as a deprecation notice; the CometBFT documentation site's PBTS page, which redirects off site (the same text read from the repository instead).
- No private source was opened, and no read-only clone was read.

## Calls (the writer's, as defaults)

1. **Option (c), the proposer's clock item, over (b), F-7's clock transaction.** (b) serves the four clauses but leaves arrivals on block time (G-T1) and enters a second clock as an item the null would hold for a request; (c) reads one clock, the custodian's, in the one process that is not replayed (`PrepareProposal`, P-2), and records it where the replay finds it. It wraps the engine as PBTS does (P-4) and injects as Connect does (P-5).
2. **The timer wakes and carries no time.** Its only role is to make the mempool non-empty when a due instant passes with nothing pooled, so a late or stopped timer delays a close but never changes its content. `create_empty_blocks_interval` is the fallback, not the default, since it gives up blocks on traffic (PC1, R-6).
3. **No clock item in a block with nothing to carry**, so the block carrying the last app hash stays empty and the node goes idle; a clock item that changed the state in every block would make that block follow every block.
4. **An execute job's bound counts from its resolving block's instant**, where `spec/` takes the job; whether the worker's dispatch moves the taking is F-3's, M2's page.
5. **The estimate's oracle is asked in `PrepareProposal`** and its answer attached to the request's item, so it is never pooled and takes no index (C-B5.34). The interaction with `timeout_propose` is named for the proof, not settled.
6. **No contract text is proposed.** The contracts name the base's clock, not how it is read; the logical record is the base's, and only the reply's delay differs, which C-B2.6 calls physical. C-B5.30's "at once" is read as the first block after the bound; if he reads it as a bound on the delay, the point is his (R-15), as the page says.
7. **New gaps, by the standing rule of 02:22.** G-T1 (arrivals on the base's clock, C-B5.28) is traded in the page, option by option. G-T2 (a byte-identical repeat while pooled is dropped by the mempool even with no cache: C-B5.26, C-B5.36) is not time's and is reported to the PM for F-2's page (M1).

## Evidence bearing on past trades (standing rule, 02:22 (2))

- **WP33's tag ruling (`WP33-decisions.md`, 00:36) and the adoption's cost (A1, F-1).** PBTS, which would put the clock item's instant in the header, is implemented only on the v1.0 line (`PbtsEnableHeight` in `types/params.go` at v1.0.1, default 0): not at v0.38.x, and not at v0.39.4 or v0.40.1, which carry ADR-112's text and no implementation. v1.0.1 is the release with binaries the ACE refused. The chosen design does not need PBTS, so no flip is asked; the evidence is named for the trade's record.
- **PC1's blocks on traffic (R-6) and L-5.** `Update` at v0.38.17 signals transactions available after every commit while the mempool is not empty, so a batch `PrepareProposal` withholds makes an empty block each round until it closes. The WP33 README names this as not examined; the source confirms it.

## Checks

Run in the worktree at 02:32; output below.

```text
$ uv run --frozen ruff format --check notes/mission-3/research/mitigations work-packages/WP35-M5-trace.md
2 files already formatted
$ uv run --frozen python scripts/check_vocabulary.py --terms scripts/vocabulary-prose-terms.txt --base notes/mission-3/research/mitigations
vocabulary: no listed word in notes/mission-3/research/mitigations (13 terms, 0 allowed hits)
$ uv run --frozen python scripts/check_vocabulary.py --terms scripts/vocabulary-prose-terms.txt --base work-packages | grep -c WP35-M5-trace
0
$ uv run --frozen pytest tests/scripts/test_no_local_paths.py -q
2 passed in 0.37s
```

No Python was written, so `ruff check` has nothing to check. The script's `--base` takes folders, so the trace was checked through `work-packages/`, whose other files' existing hits are not this unit's. Section 8's other words were read by eye in both files.
