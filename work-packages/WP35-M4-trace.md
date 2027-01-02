# WP35-M4: trace

Readings and fusion, F-5 (P-4). The page is `notes/mission-3/research/mitigations/readings.md`; the proof is in `notes/mission-3/research/mitigations/proofs/` (`readings_app.py`, `readings_test.py`). Worktree `byoo-wt/WP35-M4`, branch `WP35-M4`, from `dev` at `0a0c062e2`. Times are from `TZ=America/New_York date`.

## What was read

- The briefs: `work-packages/briefs/wp35-common.txt` and `wp35-m4-brief.txt`. `AGENTS.md`. `work-packages/WP35-scope-of-work.md`, whole. `WP35-decisions.md`, every row. `MISSION-3-decisions.md`, the rows of 02:08, 02:09 and 02:22.
- WP33's round trip: `findings.md` (F-1 to F-12; F-5 whole), `prior-art.md` (the table, Slinky and Connect, Terra, Sei, Umee, Band), `README.md` (P-4), `app/readings.py`, `app/fishery_app.py` (its app hash), `bindings/server.py` (`Application`), `compare.py` (`BINARY`, `rpc`, `started`, `serving`), `node/configure.py` (`node_home`, `start`, `stop`), `node/fetch.py` (the cache), `tests/test_gaps.py` (P-4 and L-6's replay), `tests/test_profile.py` (its helpers), `tests/conftest.py`, `run.sh`.
- The contracts (`notes/mission-2/architecture/contracts/`): C-P1.6, C-P1.8 to C-P1.11, C-P2.6, C-K2.3, C-B1.5, C-B1.9, C-B1.12, C-B1.13, C-B1.15, C-B1.16, C-B2.6, C-B3.18, C-B5.28, C-B5.29, C-B5.33, C-B5.34; `parts.md`'s interface lines.
- `spec/logical/declarations.py` (`Updates`, `bearing`), `spec/logical/binding.py` (`observation`). `tests/contract_examples/fishery.py` (`gauged`, `stock_sighted`) and `test_contract_fishery.py` (the two-sensors pin). Read, not imported.
- The design record: `notes/mission-3/design/trade-studies/sensor.md` (criteria, criterion 2's cells and its rescoring); `notes/mission-3/design/requests/6-phase-3-findings.md`, 6.8.
- M5's page, `notes/mission-3/research/mitigations/time.md` (on `dev`), for the form. M1's and M3's proof folders on their branches, read by `git show`, for the layout only (so no shared `conftest.py` is needed).
- The glossary, sections 4, 5 and 8, section 8 read by eye.
- Public sources, each read on Fri 01 Jan 2027 between 03:04 and 03:08 (the links are in the page's section 2):
  - robot_localization, `doc/state_estimation_nodes.rst` on `noetic-devel` (the ROS docs site refused automated reads, so the repository's raw file was read);
  - ROS 2 message_filters, `doc/index.rst` on `rolling` (its `README.md` first, which points there);
  - Connect's repository record by `gh api repos/skip-mev/connect` (archived; last pushed 13 Mar 2025), read at 03:16 in the review's fix round; Connect, `abci/preblock/oracle/README.md` and `abci/strategies/aggregator/vote_aggregator.go`, listed and read with `gh api` (an `aggregator/README.md` answered 404);
  - Band's data script page answered 404 at another path; Band, Terra, Sei and Umee are cited as WP33's `prior-art.md` read them the same day.

No private source was opened. No command was run inside a reference clone.

## Calls, with their reasons

| Time | Call | Reason |
|---|---|---|
| 03:07 | Option (b), a declared fusion run at each reading's index in `FinalizeBlock` | The only option meeting C-P1.9's declaration, C-B5.34's holding apart and C-B5.33's index with a replay; (e) adds a second run for nothing, (c) moves the fusion out of the world model, (d) fails C-B5.33 and the one-validator bound |
| 03:07 | Build, adopting the declaration's shape (P-1, P-2) and the pluggable combining (P-3) | P-1 to P-3 are ROS and Go code: adopting one would add a requirement to a core that has none (`dependencies = []`; C-B1.11, the interface adds nothing to the core), and none keeps the inputs beside the fused value |
| 03:07 | G-F1 (ii): the fused fact carries the fusion and each input | As a derived kind's value carries its inputs (C-P1.8); the contracts are silent, so one sentence for C-P1.9 is proposed for him (R-15) |
| 03:07 | G-F2 (iii): the combining gets the readings present with their instants and may give none | No new field; a span on the base's clock would have the observation update read that clock, which C-P1.9 does not give it |
| 03:07 | G-F3 (ii): the custodian's binding item in the block, no index, no fact | A binding held only in memory makes a replay fuse the early blocks under the later binding; deleting the held reading loses the record. The fact kept until the next reading is for his sight (C-P1.10 has no kind for a re-run at the drop) |
| 03:08 | The proof in this unit's own module, fixtures in it, no `conftest.py` | The brief: other units write the folder; pytest puts the test's folder on the path |
| 03:10 | The combining is given whole readings (value, source instant, index), not values | G-F2 (iii) needs the instants; the staleness test came with the change |
| 03:13 | Evidence for the PM under 02:22 (2): `sensor.md`, criterion 2, A's cell | The cell's reason leaves rebinding to the custodian (C-B1.9). On the engine a drop must be an item in the ordered blocks for a fusion to replay. The cell scores `spec/`'s form, not the engine, so no move is expected; reported for the PM to decide on reopening |

## The checks

```text
$ uv run --frozen --with grpcio-tools==1.86.1 --with grpcio==1.86.1 --with protobuf==7.37.1 \
    pytest notes/mission-3/research/mitigations/proofs/readings_test.py -q       (03:08, before the module)
E   ModuleNotFoundError: No module named 'readings_app'
1 error in 0.06s
$ ... -v                                                                           (03:12:54)
6 passed in 8.12s   (each line pasted in the page, section 5)
$ uv run --frozen ruff format --check notes/mission-3/research/mitigations
4 files already formatted
$ uv run --frozen ruff check --no-force-exclude notes/mission-3/research/mitigations/proofs/readings_app.py notes/mission-3/research/mitigations/proofs/readings_test.py
All checks passed!
$ uv run --frozen python scripts/check_vocabulary.py --terms scripts/vocabulary-prose-terms.txt --base notes/mission-3/research/mitigations
vocabulary: no listed word in notes/mission-3/research/mitigations (13 terms, 0 allowed hits)
$ uv run --frozen pytest tests/scripts/test_no_local_paths.py -q
2 passed in 0.43s
```

Each node the proof ran was started and stopped by its own PID through `compare.started`. A `cometbft start` seen after the run (PID 93964, started three seconds after it ended) was another unit's and was left alone.
