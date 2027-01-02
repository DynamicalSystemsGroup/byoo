# WP33-U1: trace of the prior-art read

The unit writes D-1, `notes/mission-3/research/reuse/roundtrip/prior-art.md` (R-12), under `work-packages/briefs/wp33-common.txt` and `work-packages/briefs/wp33-u1-brief.txt`. Worked in the worktree `WP33-U1`, on branch `WP33-U1` from dev at `da7c06921`, on Fri 01 Jan 2027 from 00:31 to 00:41 (`TZ=America/New_York date`). No private source was opened, no local clone outside byoo was read, and nothing was downloaded, cloned or installed; outside pages were read with a web fetch only.

## First commit

The ACE's wording fix (`WP33-decisions.md`, 00:28; PM15's 00:29 (2)): default 6 of `work-packages/WP33-scope-of-work.md` reads "The 00:21 row's condition" for "His 00:21 condition". Nothing else in the scope changed.

## What was read in the repository

`AGENTS.md`; the two briefs; `WP33-scope-of-work.md` whole; `WP33-decisions.md` (both rows); `MISSION-3-decisions.md`, Fri 01 Jan 2027, 00:21 and 00:22; `WP28-decisions.md`, 00:16, 00:18 and 00:19; `notes/mission-3/research/reuse/recommendation.md`, the opening and sections 1 and 2 (P-1 to P-6 and their clauses); `notes/mission-3/research/reuse/proofs/README.md`, section 1; `notes/mission-3/design/whole-design-review.md`, A2, PC1 and L-1 to L-8; from `notes/mission-2/architecture/contracts/`: C-B5's Interface and C-B5.14, C-B5.15, C-B5.25 to C-B5.37 (`adapter.md`), C-B1.5, C-B1.12, C-B1.15, C-B1.16, C-B2.6 and C-B2.8 (`bindings.md`), C-P1.9 to C-P1.13, C-P4.7 to C-P4.13 and C-P6 (`parts.md`), with each Version line; `docs/vocabulary/glossary.md`, sections 4, 8 and 9; `scripts/vocabulary-prose-terms.txt`. Dev moved to `2c92a62ed` during the unit; `git diff da7c06921 2c92a62ed -- notes/mission-2/architecture/contracts docs/vocabulary` is empty, so the basis names `2c92a62ed`.

## Calls made, with their reasons

Each page was read on Fri 01 Jan 2027. A failed fetch is listed with what replaced it.

| Page | Reason | Result |
|---|---|---|
| github.com/skip-mev/connect; its `abci/ve`, `abci/proposals` and `pkg/math/voteweighted` pages | Connect's own description of the sidecar, vote extensions, injection and aggregation | read; `abci/preblock` returned 404, and the aggregation rule was read from `voteweighted` |
| github.com/skip-mev/slinky | Slinky's own page | redirects to Connect's repository, which says nothing of the rename |
| github.com/dydxprotocol/slinky | dYdX's use and the rename | read: the rename and dYdX's fork at the pre-rename code |
| docs.dydx.exchange (oracle) | dYdX v4's own account | 404; a web search found docs.dydx.xyz, read |
| docs.skip.money and docs.skip.build (Slinky overview) | Skip's documentation | redirect, then 404; not used |
| github.com/cometbft/cometbft, `spec/abci/abci++_methods.md` at main and at v0.38.17; `abci++_app_requirements.md` | vote extensions, `FinalizeBlock` events, determinism | read; docs.cometbft.com redirected to docs.cosmos.network, not used for the spec |
| docs.cosmos.network, CometBFT's websocket subscription page | how a worker subscribes to events | read, after a web search; the main-branch GitHub path returned 404 |
| github.com/classic-terra/core, `x/oracle/spec` README and concepts | Terra's module | read; the directory page showed no spec text |
| Sei: GitHub tree and README, docs.sei.io price-feeder page, pkg.go.dev module page | Sei's module | GitHub paths 404; docs.sei.io page holds no mechanism; pkg.go.dev (v0.0.38) read, after a web search |
| Umee: GitHub tree, pkg.go.dev v6 module page | Umee's module | GitHub path 404; pkg.go.dev (v6.7.9) read |
| Ojo: pkg.go.dev module page | Ojo's module | read (v0.5.1) |
| Band: docs.bandchain.org home, overview, data source, data script and yoda pages; github.com/bandprotocol/chain; bootcamp.bandprotocol.com chapter 3 | Band's request, report and aggregation flow | read; the request lifecycle is only on Band's bootcamp page, found by a web search |
| IBC: ibc.cosmos.network overview | IBC's own overview | redirected twice; the specification itself was read instead: github.com/cosmos/ibc ICS-004 and ICS-018 |
| THORChain: a web search; docs.thorchain.org Bifrost page; dev.thorchain.org Bifrost and delays pages | observers, joint signing, the outbound queue | read |
| Axelar: a web search; docs.axelar.dev message flow; github.com/axelarnetwork/axelar-cgp-solidity | votes, batches of commands, the gateway | read |

## Judgement calls (the writer's, preferred defaults)

1. **Nine sections, one per name.** Slinky and Connect share one section, being one project renamed; each price-voting module has its own, short where it repeats Terra's, so that R-12's grep finds each name with a URL in its section.
2. **P-3, P-4 and P-6 are `recommendation.md`'s rulings**, not C-P3, C-P4 and C-P6; the basis says so, since the brief points at `parts.md` for them and P-6 is not the playbook slot.
3. **Band is read twice**: as an oracle (an execute, its answer a signal) and as the pattern's worker (yoda subscribes to events and returns a transaction).
4. **The vote-extension path is named and not followed**: one extension per validator and one height late (`blockchain.md` C1; it would also bear on reading order, L-1), which under one validator (WP33 R-7; recommendation L-3) cannot keep several sensors' sources apart as transactions can.
5. **Axelar's receipt is recorded as not read**, not inferred: the pages read describe no return of the destination's execution.
6. **Third-party pages** (mirrors, exchange guides, forks under other owners) that the searches returned were not cited.

## Checks

Pasted from the runs before the report.

```text
$ uv run --frozen ruff format --check notes/mission-3/research/reuse/roundtrip
1 file already formatted
$ uv run --frozen python scripts/check_vocabulary.py --terms scripts/vocabulary-prose-terms.txt --base notes/mission-3/research/reuse/roundtrip
vocabulary: no listed word in notes/mission-3/research/reuse/roundtrip (13 terms, 0 allowed hits)
$ uv run --frozen pytest tests/scripts/test_no_local_paths.py -q
..                                                                       [100%]
2 passed in 0.65s
```

R-12's grep: each of Slinky, Connect, Terra, Sei, Umee, Ojo, Band, IBC, THORChain and Axelar has two or three lines with a URL in its own section; C-B5.25, C-B5.27, C-B5.34, C-B1.15, C-B2.6, C-P1.9, P-3, P-4 and P-6 each appear (4, 6, 12, 7, 6, 19, 10, 13 and 6 times). A prose grep for the glossary's section 8 words finds none outside URLs (`sei-protocol`, `dydxprotocol`, `bandprotocol`).

## The fresh review's citation fixes (PM15, 00:42)

Applied at 00:42: "one height late" cites `blockchain.md` C1 (and the P-4 row), with reading order (L-1) as a separate bearing; "R-7, L-3" reads "WP33 R-7; recommendation L-3", and the one bare "R-7" reads "WP33 R-7"; the basis reads "P-3 is the custodian's bounds, with its hookups"; Terra's feeder reads "the spec lists `MsgDelegateFeedConsent` and `FeederDelegation`". The three checks rerun: ruff format, 2 files already formatted; vocabulary, no listed word (13 terms, 0 allowed hits); local paths, 2 passed.
