# WP35-M6: trace of the fourth-form page (F-8, N-3)

The unit writes `notes/mission-3/research/mitigations/fourth-form.md`, `proofs/fourth_app.py`, `proofs/fourth_test.py` and this trace, nothing else (R-8). It works under `work-packages/WP35-scope-of-work.md` (D-5; R-5 to R-8, R-11, R-12), the briefs `work-packages/briefs/wp35-common.txt` and `wp35-m6-brief.txt`, and the standing rule of `MISSION-3-decisions.md`, Fri 01 Jan 2027, 02:22. The worktree is `WP35-M6`, cut from dev at `179cbb621`. Started Fri 01 Jan 2027 after gate pm15-8 (03:21); the first time read in the unit was 03:25, and the trace was written by 03:32 (`TZ=America/New_York date`).

## What was read

- `AGENTS.md`; both briefs; `WP35-scope-of-work.md` whole; `WP35-decisions.md` (all rows); `MISSION-3-decisions.md`, the rows of 31 Dec 2026 at 14:46 (8.6), 15:47 (Q3) and 17:16 ((4), (5)), and of 1 Jan 2027 at 02:08, 02:09 and 02:22; `WP32-decisions.md`, 19:51 (W-1) and 20:39.
- `notes/mission-3/research/reuse/roundtrip/`: `findings.md` (F-1 to F-12), `compare.py`, `app/fishery_app.py`, `bindings/server.py`, `node/configure.py`, `tests/test_profile.py` (R-8) and `tests/conftest.py`. The mitigation pages `time.md`, `refusals.md` and `profile.md`, with the proofs `duplicates.py`, `test_duplicates.py`, `refusals_app.py` and `refusals_test.py` (read for the form only; not edited).
- `notes/mission-3/design/whole-design-review.md` (section 1, A2, A3); `notes/mission-3/design/sheets/8-followups.md` (the switches' origin); `notes/mission-3/design/potentials-check.md` and `sequencing.md` (the grep hits for the fourth form).
- The contracts: C-P3.5, C-P3.8, C-P4.11, C-P4.13 (`parts.md`); C-K4.3 (`couplings.md`); C-B5.16, C-B5.34, C-B5.35, C-B5.36 (`adapter.md`); C-B3.8 (`bindings.md`).
- `spec/logical/declarations.py` (`FORMS`, `Rule`), `spec/logical/oracles.py` (`rule_holds`), `spec/logical/components.py` (`rule_check`); a grep of `spec/` and `tests/` for the fourth form, C-P4.13 and C-B5.35; `tests/contract_examples/test_contract_potentials.py` (rule (ii)'s strict expected failure); `tests/contract_examples/fishery.py` (its header).
- The glossary, section 8, read by eye.
- Public sources, each read on Fri 01 Jan 2027 between 03:21 and 03:25, by WebFetch or `curl` of raw files (read only; nothing downloaded to run):
  - [PostgreSQL 19, Transaction Isolation](https://www.postgresql.org/docs/current/transaction-iso.html) (the Serializable level, write skew).
  - [Block-STM, arXiv 2203.06871](https://arxiv.org/abs/2203.06871) (its abstract page).
  - Cosmos SDK v0.50.10: [`x/crisis/abci.go`](https://github.com/cosmos/cosmos-sdk/blob/v0.50.10/x/crisis/abci.go), [`x/crisis/keeper/keeper.go`](https://github.com/cosmos/cosmos-sdk/blob/v0.50.10/x/crisis/keeper/keeper.go) (`AssertInvariants`), [README](https://github.com/cosmos/cosmos-sdk/blob/v0.50.10/x/crisis/README.md).
  - CometBFT v0.38.17, [`spec/abci/abci++_methods.md`](https://github.com/cometbft/cometbft/blob/v0.38.17/spec/abci/abci++_methods.md) (`FinalizeBlock`'s usage; `PrepareProposal` and `ProcessProposal` on determinism).
  - [Dissipative system](https://en.wikipedia.org/wiki/Dissipative_system), for Willems 1972 (doi:10.1007/BF00276493), read through its summary only.
  - Tried and not used: `docs.cosmos.network/v0.50/build/modules/crisis`, which returned 404 (the repository's files were read instead).
- No private source was opened, and no read-only clone was read.

## Calls (the writer's, as defaults)

1. **Option (a), judged again in `FinalizeBlock`.** It is the only option that runs C-B5.35 as written: stale, with its index, at actuation, in sequence order. (b) drops or reorders moves; (c) overrides the declared reading and the batch's close; (d) is all or nothing.
2. **The proof is its own small application over WP33's bindings server, not the fishery.** `spec/` has no fourth form, so a fishery rule of that form cannot be written without building it in `spec/`, which is out of bounds (R-8). The application uses C-B5.35's own numbers (coefficient 0.5, scale 2.0), so each line of the proof is one of that clause's test lines. A write is applied only by its receipt, as W-1 makes it on the engine.
3. **The count rule holds requests until the count** (as M1's `HeldCount` does) and carries receipts alone when no request is pooled, so a batch's two moves land in one block reliably. It imports WP33's `compare`, `configure` and `server`, and edits none of them.
4. **Node tests wait on the application's state** (its sequence counter), polled every 0.1 s, never on a fixed sleep.
5. **The re-estimate is recorded in the block by M5's pattern.** The proof's change is computed in place; an oracle stub is left to C4 and C5.
6. **New gaps, by the standing rule of 02:22.** G-N1 (W-1 takes the null's claim away from writes) and G-N2 (`spec/` builds no batch's state) are each traded in the page, section 7. G-N1's recommended option changes three contracts' meaning and flips his 17:16 (4), so its text is proposed for his review (R-15) and goes to the PM for the packet. "On their case" rather than "of the rig" is a low-level default, shown.

## Evidence bearing on past trades (standing rule, 02:22 (2))

- **His 17:16 (4), "(a) Batch only".** It was given before W-1 (19:51). Under W-1 a write under the null is no longer settled in the resolution that judges it, so the premise of (a) falls. The proof's null test shows the sum breached (change $-1.5$ against $-2.0$) under today's text, and closed under G-N1's option (ii). This is reported to the PM for reopening; the flip is his.
- **8-followups' trade.** Its option (a)'s con, "a move settled by a later receipt", is every write under W-1. Its pick, (d), both switches, stands, and the evidence extends it to the null through G-N1.
- **WP32's engine call.** It is supported: the judgment again runs in `FinalizeBlock` in block order, and is the same on replay. No rescore is asked.

## The test-first record

Between 03:25 and 03:28, `fourth_test.py` was run before `fourth_app.py` existed:

```text
E   ModuleNotFoundError: No module named 'fourth_app'
1 error in 0.06s
```

## Checks

Run in the worktree between 03:29 and 03:31; output below.

```text
$ uv run --frozen --with grpcio-tools==1.86.1 --with grpcio==1.86.1 --with protobuf==7.37.1 \
    pytest notes/mission-3/research/mitigations/proofs/fourth_test.py -q
......                                                                   [100%]
6 passed in 13.86s
$ uv run --frozen ruff format --check notes/mission-3/research/mitigations
11 files already formatted
$ uv run --frozen ruff check --no-force-exclude notes/mission-3/research/mitigations/proofs/fourth_app.py notes/mission-3/research/mitigations/proofs/fourth_test.py
All checks passed!
$ uv run --frozen python scripts/check_vocabulary.py --terms scripts/vocabulary-prose-terms.txt --base notes/mission-3/research/mitigations
vocabulary: no listed word in notes/mission-3/research/mitigations (13 terms, 0 allowed hits)
$ uv run --frozen pytest tests/scripts/test_no_local_paths.py -q
2 passed in 0.39s
$ git diff --stat dev -- notes/mission-2 spec tests scripts docs/vocabulary pyproject.toml uv.lock
(empty)
```
