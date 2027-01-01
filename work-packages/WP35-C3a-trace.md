# WP35-C3a: trace

Route choice and stock gauging through the node (D-2, D-3), in `notes/mission-3/research/reuse/roundtrip/coverage/`, on branch WP35-C3 from dev at `2a3bc1fe2`. The coverage harness files there are the same as at the brief's `056c4bb3f`. Briefs: `work-packages/briefs/wp35-common.txt`, `wp35-c-common.txt` and `wp35-c3-brief.txt`, with PM15's split of C3 into C3a and C3b. No private source was opened, and no read-only clone was run.

## What was read

- `AGENTS.md`, its rules; `work-packages/WP35-scope-of-work.md`, whole; `WP35-decisions.md`, every row; `MISSION-3-decisions.md`, Fri 01 Jan 2027, 02:08, 02:09 and 02:22; glossary section 8, by eye.
- The coverage harness: `README.md`, `drive.py`, `game_app.py`, `sequences/fishery.py`, `matrix-c1.md`, `tests/`. WP33's `compare.py` and `app/fishery_app.py`.
- `tests/contract_examples/route_choice.py` and `stock_gauging.py`, read and transcribed, not imported by the sequences. Their tests, `test_contract_route_choice.py` and `test_contract_stock_gauging.py`. `tests/support/world.py` (`Sensor`), `tests/support/harness.py`, and `spec/logical/components.py` (`oracle_calls`, `Custodian`).
- `findings.md` (F-4, F-5); `../../mitigations/readings.md` (M4), sections 1 to 4; `../../mitigations/refusals.md` and `credentials.md`, for entry's refusals and identification.
- The clauses cited in `matrix-c3a.md`, each checked to exist in `notes/mission-2/architecture/contracts/`: C-P1.9 to C-P1.12, C-P2.5, C-P3.5, C-K4.7, C-B1.12, C-B5.7, C-B5.10, C-B5.11, C-B5.33. Also read, and not reached: C-K4.3 (a declaration-time check), and C-B1.16 and C-B5.34 (signals).

## Calls, with their reasons

1. **Route choice is bound to the emulated world.** The contract example plays the blocks alone (`play`), with no run. The sequence module gives it a `Run`: a registry sensor over the three travellers' routes, the kit's actuator, a custodian who allows every draft, and the measures as the oracle's filling under the exact weights. The test holds it to the example: for each of the first five moves, the base's decision and the mover's change in cost equal `route_choice.play`'s verdict and estimate on the same routes.
2. **The gauge's readings are the outside world, set by `grow`.** WP33's regrowth transaction runs `Run.grow()` before the next request, as the example's `read_gauge` applies its shock before the survey. An `outside` change would not serve: it lands after the checks read, so the survey carrying it would not see it. Each run sets the next of three fixed readings. The test holds the module to the example: given the same shocks, the example's `Run` gives the same outcome on every call.
3. **Each record's values are worked out in the module** by the same updates the declaration uses (`corrected`, `harvested`). So each record writes the posterior of the reading before it, as in the example's run.
4. **Edge cases added beyond the example's run:** a survey before any reading (a MUST guard that cannot be determined), a record above the capacity, and a check the SHOULD guard warns on, in `readings`; two readings with no record, in `unrecorded`; a zero change, a cross-case move and a case not held, in `rules`.
5. **The split (PM15).** C3 as first built (`2198283a8`: three games, `drive_entry.py` and its tests, 704 lines) would have passed 600 lines with its fragment and trace, so it went back to the PM. C3a keeps route choice and stock gauging, less the calls entry refuses. C3b takes the tender, `drive_entry.py` and those calls. This commit removes C3b's files from the branch, with no amend.
6. **Harness limits met:** none. Every resolution raises an event, so WP33's one n per resolution holds. No call needs a second case for a receipt or an outside change. No harness file is edited.
7. **Gaps (02:22 rule):** none new. C-P1.9's declared fusion is F-5's, with M4's option (b) as its mitigation: a cannot-run row. No past trade is touched.

## The runs and checks

Each sequence ran through the node once, 04:23:27 to 04:24:00: `route_choice.rules` 6 calls, 0 differ; `stock_gauging.readings` 14 calls, 0 differ; `stock_gauging.unrecorded` 3 calls, 0 differ; each with exit status 0. They are pasted whole in `matrix-c3a.md`. No CometBFT process was left running after them. The checks, 04:24:57:

```text
$ uv run --frozen --with grpcio-tools==1.86.1 --with grpcio==1.86.1 --with protobuf==7.37.1 pytest <coverage>/tests -q
13 passed in 0.18s
$ uv run --frozen ruff format --check <coverage>
12 files already formatted
$ uv run --frozen ruff check --no-force-exclude <coverage>
All checks passed!
$ uv run --frozen python scripts/check_vocabulary.py --terms scripts/vocabulary-prose-terms.txt --allow scripts/vocabulary-prose-allow.txt
vocabulary: no listed word in spec, tests, notes/mission-2/architecture/contracts, notes/mission-3, notes/directions (13 terms, 43 allowed hits)
$ uv run --frozen python scripts/check_vocabulary.py --terms scripts/vocabulary-prose-terms.txt --base <coverage>
vocabulary: no listed word in notes/mission-3/research/reuse/roundtrip/coverage (13 terms, 0 allowed hits)
$ uv run --frozen pytest tests/scripts/test_no_local_paths.py -q
2 passed in 0.37s
```

## The review's fixes (PM15)

Three fixes after the fresh review. C-K4.3 gets a cannot-run row: it is a declaration-time check, reached by no call. C-B1.16 and C-B5.34 get cannot-run rows in place of the prose: readings enter as reads, and the harness has no signal step. Route choice gets an R-1 test in stock gauging's form: altering move_b's zero change makes that line alone differ. The fragment now has 12 passes, 0 differs and 4 cannot run. The checks, 04:34:57:

```text
14 passed in 0.20s
13 files already formatted
All checks passed!
vocabulary: no listed word in spec, tests, notes/mission-2/architecture/contracts, notes/mission-3, notes/directions (13 terms, 43 allowed hits)
vocabulary: no listed word in notes/mission-3/research/reuse/roundtrip/coverage (13 terms, 0 allowed hits)
2 passed in 0.34s
```
