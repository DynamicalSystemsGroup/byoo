# WP37-H1: trace

A defect in the coverage harness's listing cell, cut from F1 (`WP37-decisions.md`, 17:56). Worktree `../byoo-wt/WP37-H1`, branch `WP37-H1`, cut from `dev` at `17ced02be`.

## The defect

`coverage/queries.py`, `cell`: when a listing row had a warning, the line building the verdict replaced the verdict with the warning. A row refused and warned printed as "warned above_band" and lost its refusals; an allowed and warned row printed "warned" with no verdict. The fix keeps the verdict and appends the warnings: "refused running, warned above_band", "allowed, warned reports_settled". One line changed.

The verdict column stays 24 wide. A longer verdict overflows it and pushes the plays along, as "refused reports outstanding" and "refused under_quota, not evaluated" already did in the pasted runs. Widening the column would re-pad every listing line in `matrix-m7d.md` and `closure/fishery/README.md` (about 60 pasted lines), which is past this unit's cap; it can be its own unit if wanted.

## The test, first

`coverage/tests/test_coverage_h1.py` builds rows in `shown`'s shape and asserts `cell`'s text for four cases: allowed; refused; allowed and warned; refused and warned. Before the fix the two warned cases failed (the cell read "warned above_band"); after it, 4 passed.

## Re-pasted

- `coverage/matrix-m7d.md`: its three runs (`queries.py dock_gate`, `review_desk`, `plays`) rerun 17:58:09 to 17:58:25 on the cached CometBFT v0.38.17 on 127.0.0.1, with the four pins, and pasted whole. Only the five warned rows changed (the editor's `advise`, now "allowed, warned reports_settled"); summaries and exit statuses unchanged (0, 0, 0). The head's run line and its sentence on the verdict say so.
- Not changed: `matrix-c2.md`, `matrix-c8.md` and `matrix-c8b.md` hold "warned" inside a call's reasons from `drive.py` and `c8.py`, not listing cells. `sequences/review_desk.py` builds reasons, not cells. `mitigations/c8g-game-call-bound.md` and `response-paths/b-prior-art.md` hold the word in prose. `closure/fishery/README.md` holds listing cells but no warned row, so its lines don't change. F1's branch (`afbe6ba52`, not on `dev`) pastes harvest listing rows that print as "warned above_band" where the rows are refused and warned; they change when F1 is rerun after this merges.

No node was left running (`ps` showed no CometBFT process, 18:04).

## Checks

```text
$ uv run --frozen --with grpcio-tools==1.86.1 --with grpcio==1.86.1 --with protobuf==7.37.1 --with websockets==17.4 pytest notes/mission-3/research/reuse/roundtrip/coverage/tests -q
149 passed in 240.80s (0:04:00)
$ uv run --frozen ruff format --check <queries.py, tests/test_coverage_h1.py, matrix-m7d.md>
3 files already formatted
$ uv run --frozen ruff check --no-force-exclude <the same three>
All checks passed!
$ uv run --frozen python scripts/check_vocabulary.py --terms scripts/vocabulary-prose-terms.txt --allow scripts/vocabulary-prose-allow.txt
vocabulary: no listed word in spec, tests, notes/mission-2/architecture/contracts, notes/mission-3, notes/directions (13 terms, 43 allowed hits)
$ uv run --frozen pytest tests/scripts/test_no_local_paths.py -q   # after git add
2 passed in 1.08s
```

## H2: the known gap's verdict

**The defect.** `known` accepted any row the node leaves unevaluated whose action, case, values and plays agree with the base's. Its verdict was not checked. The verdict may legitimately differ there, since `spec/` calls the oracle and the node gives the first stage's verdict, but any other verdict was hidden too. Now a verdict difference is known only if the node's verdict is the one `spec/`'s first stage gives for that row. `on_base` computes that stage in process (`spec/`'s listing over `view`, the binding with the oracle out of reach, factored out of `ListingApp`) and keeps its rows under `first`. With no first-stage row, a verdict difference counts as differing.

**Test first.** `coverage/tests/test_coverage_h2.py`: a row the node leaves unevaluated, whose verdict is not the first stage's, is not known; the real review_desk and plays rows, some with a differing verdict, are still known. The tests failed first (TypeError and KeyError); now 3 pass. `test_coverage_m7d.py`'s empty listing assertion gains `"first": []`. Code and tests: 60 changed lines.

**Re-run.** The three m7d runs were rerun 18:07:23 to 18:07:38 with the four pins. The output is byte-identical to H1's paste, so nothing was re-pasted. The coverage tests and `closure/fishery/tests` (whose listing through the node must keep status 0) ran 18:07:42 to 18:11:47: `196 passed in 243.65s`. No CometBFT process was left running (18:11).

```text
$ uv run --frozen ruff format --check <queries.py, tests/test_coverage_h2.py, tests/test_coverage_m7d.py>
3 files already formatted
$ uv run --frozen ruff check --no-force-exclude <the same three>
All checks passed!
$ uv run --frozen python scripts/check_vocabulary.py --terms scripts/vocabulary-prose-terms.txt --allow scripts/vocabulary-prose-allow.txt
vocabulary: no listed word in spec, tests, notes/mission-2/architecture/contracts, notes/mission-3, notes/directions (13 terms, 43 allowed hits)
$ uv run --frozen pytest tests/scripts/test_no_local_paths.py -q   # after git add
2 passed in 0.61s
```

**H2's review fix.** On an unevaluated row, `known` now requires the node's verdict, warnings, reasons and estimate to be the base's or the first stage's, not just the verdict. A new assertion, a warning the first stage lacks, failed on `7a4c491f3` and passes now. `matrix-m7d.md`'s sentence on the rule says so.
The three m7d runs were rerun 18:21:39 to 18:21:53 and came out byte-identical. The coverage and `closure/fishery/tests` ran 18:21:57 to 18:25:52: `196 passed in 234.61s`. Ruff format and check are clean on the three files, and the vocabulary check finds no listed word.
`test_no_local_paths` after `git add`: 2 passed. 14 changed lines.
