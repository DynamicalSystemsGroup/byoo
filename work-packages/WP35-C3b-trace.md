# WP35-C3b: trace

The tender, the calls that entry refuses in route choice and stock gauging, and the driver grown for them, in `notes/mission-3/research/reuse/roundtrip/coverage/`. The branch is WP35-C3b, made from dev at `2adf813f2`, with WP35-C3 (C3a, `dc6a2b78b`) merged in: the two entry sequences use C3a's games. Briefs: `work-packages/briefs/wp35-common.txt`, `wp35-c-common.txt` and `wp35-c3-brief.txt`, with PM15's split of C3 and the note relayed from C6's writer. No private source was opened, and no read-only clone was run.

## What was read

What C3a read (`WP35-C3a-trace.md`), and in addition:
- `tests/contract_examples/tender.py` and `test_contract_tender.py`: read and transcribed, not imported by the sequences.
- `../../mitigations/credentials.md` (M7a), sections 1 to 4, and `refusals.md` (M3), section 4 (F-4's `spec/` departure).
- The clauses cited in `matrix-c3b.md`, each checked to exist in `notes/mission-2/architecture/contracts/`: C-K1.4, C-K1.5, C-K6.5, C-B3.5, C-B3.8, C-B3.9, C-B4.1, C-B4.4, C-B5.7, C-B5.9, C-B5.11, C-B5.12, C-B5.29, C-B5.33, C-P1.9.

## Calls, with their reasons

1. **Files taken from `2198283a8`** with `git checkout 2198283a8 -- <files>`: `drive_entry.py`, `sequences/tender.py`, and the tests, renamed `test_coverage_c3b.py`. The tests of route choice and stock gauging stay with C3a.
2. **C3a merged in, not copied.** `route_choice_entry.py` and `stock_gauging_entry.py` take each game from C3a's module, with `GAME = <module>.GAME`, and hold only their calls. The branch therefore carries C3a's commit. If C3a merges first, C3b's diff against dev is its own files.
3. **A credential per call.** It rides in the request's transaction and is given to the game's authority on both sides by wrapping `GameApp`'s evaluator (`CredentialApp`), with no edit to `drive.py` or `game_app.py`. The alternative was to schedule credentials inside the game's run, by call order. It was rejected because the call itself would then not say who sends it. Riding in the transaction is G-C2's instance, in a row that cites it.
4. **Entry's refusals as lines.** WP33's `on_node` raises on a transaction that `CheckTx` refuses. `drive_entry.on_node` makes such a request a line with n `-`, since WP33's `compare.cells` cannot print an n of None (the C6 writer's note, via PM15; the first run stopped there). A test prints one such line through `drive.report`. Names are kept stable for the fold with C6's `Carried` at the gate.
5. **A call after the refusals in each entry sequence**, to show the renumbering. In stock gauging it showed more: the harvest's level differs, because the move's time is its n. This is recorded as a row citing F-4, with the evidence for the PM in the fragment. It is not a new finding, since F-4's smallest change removes it.
6. **Tests hold the transcription to its source.** The tie's ledger entries have the contract example's hashes, entry for entry. The example gives the same refusals for the second bid, the bid for another bidder and the bid of 0. Each sequence called as the node calls it gives the base's line, except entry's refusals and, after them, n (and, for the harvest, its level).
7. **Gaps (02:22 rule):** none new. The evidence on F-4 goes to the PM for F-4's record. Identification at the index is M7a's gap, carried by C6.

## The runs and checks

Each sequence ran through the node once, 04:28:12 to 04:28:40: `tender.bids` 14 calls, 2 differ; `tender.tie` 5 calls, 0 differ; `route_choice_entry.refused` 4 calls, 3 differ; `stock_gauging_entry.refused` 4 calls, 3 differ. Every difference is a row citing F-4, F-6 or G-C2. They are pasted whole in `matrix-c3b.md`. The first attempt, at 04:27, is described in the fragment. The checks, 04:29:35:

```text
$ uv run --frozen --with grpcio-tools==1.86.1 --with grpcio==1.86.1 --with protobuf==7.37.1 pytest <coverage>/tests -q
21 passed in 0.26s
$ uv run --frozen ruff format --check <coverage>
18 files already formatted
$ uv run --frozen ruff check --no-force-exclude <coverage>
All checks passed!
$ uv run --frozen python scripts/check_vocabulary.py --terms scripts/vocabulary-prose-terms.txt --allow scripts/vocabulary-prose-allow.txt
vocabulary: no listed word in spec, tests, notes/mission-2/architecture/contracts, notes/mission-3, notes/directions (13 terms, 43 allowed hits)
$ uv run --frozen python scripts/check_vocabulary.py --terms scripts/vocabulary-prose-terms.txt --base <coverage>
vocabulary: no listed word in notes/mission-3/research/reuse/roundtrip/coverage (13 terms, 0 allowed hits)
$ uv run --frozen pytest tests/scripts/test_no_local_paths.py -q
2 passed in 0.45s
```

## The review's fixes (PM15)

Three fixes after the fresh review, with C3a's review fixes merged in first.
- The row for C-B3.8 at entry is corrected. The base links the entry-refused requests in the chain of no case (13, `4978bc`, no predecessor; 14, linking to 13), not in t2's. It stays F-4, and the F-6 citation now reads "the node keeps no entry", since this run has no restart.
- The G-C2 row says the credential is not shown in the columns; the test shows it rides in the transaction.
- C-B3.9 (Q7's chain check) gets a cannot-run row, since no call reads a chain check.

The fragment now has 9 passes, 5 differs and 1 cannot run. The checks, 04:35:25:

```text
22 passed in 0.24s
19 files already formatted
All checks passed!
vocabulary: no listed word in spec, tests, notes/mission-2/architecture/contracts, notes/mission-3, notes/directions (13 terms, 43 allowed hits)
vocabulary: no listed word in notes/mission-3/research/reuse/roundtrip/coverage (13 terms, 0 allowed hits)
2 passed in 0.37s
```
