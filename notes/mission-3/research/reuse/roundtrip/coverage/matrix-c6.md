# Matrix fragment: WP35-C6

- **Unit:** C6: identity gating, each refusal kind, the actuator worker across games, and replay. The driver, the sequences and the tests came in C6 (`c6.py`, `sequences/gating.py`, `tests/test_c6.py`); this fragment and the trace came in C6b.
- **Sequences run:** `gating.index`, `gating.entry` and `gating.worker` on the call for bids (`sequences/gating.py`, read from `tests/contract_examples/tender.py`), and `fishery.fixed` (C1's) through the worker.
- **Paths** (`c6.py`'s docstring): `carried` is WP33's path, where the request carries its credential and is identified at its index; `entry` is WP35-M7a's entry beside the node (`../../mitigations/credentials.md`); `worker` is `compare_worker.py`'s form for any game, followed by a replay; `replay` is the carried path, followed by a fresh application given the node's stored blocks.
- **Command:** `uv run --frozen --with grpcio-tools==1.86.1 --with grpcio==1.86.1 --with protobuf==7.37.1 --with websockets==17.4 python notes/mission-3/research/reuse/roundtrip/coverage/c6.py <path> <game>.<sequence>`
- **Runs:** Fri 01 Jan 2027, 04:27:35 to 04:28:51, on CometBFT v0.38.17 with one validator on 127.0.0.1, each node started and stopped by its own PID (`compare.started`).

Calls are numbered by their line in each run's output. The columns compare as in C1: the decision, the refusals (kinds and names), the move state, the index n and the reading. The kinds the base gave are shown after the mark, as `[base: ...]`. A line refused before an index shows n as `-` and says where it ended: at entry (M7a's intake) or at CheckTx, with its code.

Kinds not reached here: improvement rule broken, malformed measure output, malformed answer and code failure are the estimate's and the couplings' (C4). A guard that cannot be determined at the state check needs a sensor fault per call, and WP33's transaction forms carry none.

| Clause | What the calls show | Reached by | Status |
|---|---|---|---|
| C-B4.1 | the authority's three replies: a verified identity continues (1); not verified (7) and cannot be determined (8) refuse | `gating.index` 1, 7, 8 (carried) | passes |
| C-B4.2 | the two refusals are typed apart: credential not verified (7), authority unreachable (8) | `gating.index` 7, 8; `gating.entry` 2, 3 | passes |
| C-B4.3 | one subject under two issuers is two actors: `ana2`'s use of `b1` is not `ana`'s repeat (4) | `gating.index` 2 to 4 | passes |
| C-B4.5 | `dee`, mapped to two roles, bids for bo: granted to one of them, allowed (10) | `gating.index` 10 | passes |
| C-B4.6 | `zed`'s claim maps to no role: refused not permissible to the role, not as not verified (6) | `gating.index` 6 | passes |
| C-B4.7 | `dee`'s claim `x`, which the mapping does not name, adds no role (10) | `gating.index` 10 | passes |
| C-B5.2 | identification refuses with its own type and no later check is reported (7, 8); only the act is run, not the other four operations | `gating.index` 7, 8 | passes |
| C-B5.7 | whether the case is held is read at the index: `close` on `t9` passes entry and is refused case not held at its index (G-R1, fixed by WP33-U7) | `gating.index` 9; `gating.entry` 6 (block 3) | passes |
| C-B5.8 | the role check and the state check each refuse with their own type: the role alone (5), both together (12) | `gating.index` 5, 12 | passes |
| C-B5.9 | a write beyond the stage's scope and a MUST NOT guard each refuse as not admissible (12) | `gating.index` 12 | passes |
| C-B5.11 | a refusal reports every check that failed, in the fixed order: the role check, then the state check (12) | `gating.index` 12 | passes |
| C-B5.12 | a bid after the close is refused not afforded (12) | `gating.index` 12 | passes |
| C-B5.25 | through the worker every write replies queued and settles at its receipt: applied, or stale (fishery 5); for both games every settled line is the base's | `gating.worker` 1 to 5; `fishery.fixed` 1 to 10 (worker) | passes |
| C-B5.26 | `ana`'s repeat of `b1` returns the first move's state (3). Another actor's use of `b1` (4) is refused not permissible to the role, on both sides: that is `spec/`'s reading today, and the contract's scoping by actor (6.3, `../../sequencing/README.md`) is phase 4's | `gating.index` 2 to 4 | passes |
| C-B3.17 | a fresh application given the stored blocks rebuilds the ledger's entries (9; 2), each with the same hash, and reads no log back | `gating.index`, `gating.worker` (replay) | passes |
| C-P4.6 | the working state is rebuilt from the blocks, not the log: the same results and app hash on the carried path | `gating.index`, `gating.worker` (replay) | passes |
| C-B5.29 | four requests are refused before an index: two by entry's identification (2, 3) and two by CheckTx, as undeclared action (code 3) and malformed draft (code 2) (4, 5). `spec/` gives each an n, and the two indexed calls after them differ in n alone (6, 7). The signal half (a receipt with no key) is not run: `spec/` has no entry for signals, and WP33's `decode` refuses it as code 1 | `gating.entry` 2 to 7 | differs: F-4 |
| C-B4.4 | on WP33's path every credential sent is kept in three of the node's stores: `data/blockstore.db`, `data/cs.wal` and `data/tx_index.db`. Through M7a's entry, none is kept; and WP33's form carrying a credential is refused by `EntryApp`'s CheckTx as "not from intake" (code 5), shown in `tests/test_c6.py` and not through the node | `gating.index` (carried); `gating.entry` | differs: G-C2 (M7a's page) |
| C-B5.6 | CheckTx's refusal names the kind only (`undeclared action`, `malformed draft`), not the check or the declared names (`frob`, `bid bo`) that `spec/`'s verdict carries | `gating.entry` 4, 5 | differs: finding below |
| C-B5.16 | a restart through the worker does not rebuild the state from the blocks: the node halts at the first receipt's block, for both games. WP33's app hash covers the emulated system of record, which the worker writes outside the blocks; left out of the hash, the replay still diverges at the first request that reads a written key | `gating.worker`, `fishery.fixed` (worker) | differs: finding below |
| C-B5.7 (the log step) | the settled state is the base's, but a write that settles at its receipt writes no ledger entry: 0 entries through the worker, against 2 (`bid by ana`, `bid by bo`) on the carried path for the same calls | `gating.worker` (worker, and replay) | differs: finding below |

**Counts:** 16 passes, 5 differs (one F-4, one G-C2, three new), 0 cannot run.

**Not yet run, at the gate.** The worker across dock gate, review desk, route choice and stock gauging, once C2 and C3a merge their sequences: `c6.py worker <game>.<sequence>` for each.

## Findings

**Replay through the worker halts the node (C-B5.16; C-P4.6, C-B5.35).** WP33's app hash covers `run.world` (`../app/fishery_app.py`, `app_hash`), the emulated system of record, which the worker writes outside the blocks. A replay starts with a fresh, empty world and no worker, so its hash departs at the first receipt's block, before any observation reads the changed world. *The node gave:* on `gating.worker` the first run's app hash was `0f7ea7daf16325f4` and the replay's `094bebf9dc59ffc2`, with the panic "block.AppHash does not match AppHash after replay" at the receipt's block (sequence index 3; the replayed application had reached 4 of 10). On `fishery.fixed` the halt came at index 3 of 18. The review's probe, with no node, reproduces the halt at index 3. With the world left out of the hash, the replay still diverges at the first request that reads a written key: `close` at index 6 and `award` at index 8, whose observations read the sensors inside FinalizeBlock. *The base gave:* `spec/` has no restart; the carried path, where the world is written inside FinalizeBlock, replays the same. This bears on WP32's engine trade: `../blockchain.md` listed "an observation no longer reads the sensors at the request's index" as a change of contract meaning. The options, untraded:
- (a) the proposer reads the sensors and carries the readings in the block, ahead of the request, as signals (M4's path); this changes C-B5.35's meaning, so it is his;
- (b) a journal of the reads beside the blocks, read back on replay;
- (c) actuation inside FinalizeBlock again, which a replay repeats (W-1's reason);
- (d) restarts from a snapshot only, giving up replay from the blocks.
- (e) readings as their own transactions (the ACE's);
- (f) the system of record kept out of the app hash: necessary, not sufficient (the divergence at `close` stands).

**A write that settles at its receipt writes no ledger entry (C-B5.7, the log step; C-B5.27, C-B3.2).** *The node gave:* through the worker, `bid ana 5` and `bid bo 4` settle applied at their receipts, and the ledger holds 0 entries. *The base gave:* the same calls, each write settled in its resolution, write `bid by ana` and `bid by bo` (2 entries; the replay of the carried path shows them). `spec/`'s `settle` raises no events, so the base already loses the entry of a write left queued by an unreachable system of record; W-1 sends every write that way. Smallest change: the settle at the receipt's index raises the move's events and hands their entries to the pipeline.

**CheckTx's refusal names only the kind (C-B5.6).** *The node gave:* `check_tx`'s log holds only the kinds (`undeclared action`, `malformed draft`). *The base gave:* the check (intake), the kind and the declared names (`frob`, `bid bo`). Smallest change: WP33's `check_tx` puts the verdict's names, and intake as the check, in its log.

## The runs

### `carried gating.index`

Fri 01 Jan 2027, 04:27:35 to 04:27:51, pasted whole; the last line is the exit status:

```text
Using CPython 3.12.12
Creating virtual environment at: .venv
Installed 16 packages in 34ms
sequence gating.index, game call for bids, path carried
call                                | base (spec/)                             | node (CometBFT v0.38.17)
                                    | decision  refused by   move      n gauges | decision  refused by   move      n gauges |
cy: call                            | admitted  -            applied   0      - | admitted  -            applied   0      - | same    block 2 seq 0
ana: bid ana 5 b1                   | admitted  -            applied   1      - | admitted  -            applied   1      - | same    block 3 seq 1
ana: bid ana 5 b1                   | admitted  -            applied   2      - | admitted  -            applied   2      - | same    block 4 seq 2
ana2: bid ana 5 b1                  | refused   bid ana      -         3      - | refused   bid ana      -         3      - | same    block 5 seq 3 [base: not permissible to the role]
ana: bid bo 1                       | refused   bid bo       -         4      - | refused   bid bo       -         4      - | same    block 6 seq 4 [base: not permissible to the role]
zed: close                          | refused   close        -         5      - | refused   close        -         5      - | same    block 7 seq 5 [base: not permissible to the role]
none: close                         | refused   credential   -         6      - | refused   credential   -         6      - | same    block 8 seq 6 [base: credential not verified]
down: close                         | refused   credential   -         7      - | refused   credential   -         7      - | same    block 9 seq 7 [base: authority unreachable]
cy: close                           | refused   close        -         8      - | refused   close        -         8      - | same    block 10 seq 8 [base: case not held]
dee: bid bo 4                       | admitted  -            applied   9      - | admitted  -            applied   9      - | same    block 11 seq 9
cy: close                           | admitted  -            applied  10      - | admitted  -            applied  10      - | same    block 12 seq 10
bo: bid bo 1                        | refused   bid bo/bid bo/bid_bo/has_bid_bo -        11      - | refused   bid bo/bid bo/bid_bo/has_bid_bo -        11      - | same    block 13 seq 11 [base: not permissible to the role/not afforded/not admissible/not admissible]
cy: award                           | admitted  -            applied  12      - | admitted  -            applied  12      - | same    block 14 seq 12

13 calls, 0 differ
tok-cy in the node's files: data/blockstore.db/000001.log, data/cs.wal/wal, data/tx_index.db/000001.log
tok-ana in the node's files: data/blockstore.db/000001.log, data/cs.wal/wal, data/tx_index.db/000001.log
tok-ana2 in the node's files: data/blockstore.db/000001.log, data/cs.wal/wal, data/tx_index.db/000001.log
tok-zed in the node's files: data/blockstore.db/000001.log, data/cs.wal/wal, data/tx_index.db/000001.log
tok-none in the node's files: data/blockstore.db/000001.log, data/cs.wal/wal, data/tx_index.db/000001.log
tok-down in the node's files: data/blockstore.db/000001.log, data/cs.wal/wal, data/tx_index.db/000001.log
tok-dee in the node's files: data/blockstore.db/000001.log, data/cs.wal/wal, data/tx_index.db/000001.log
tok-bo in the node's files: data/blockstore.db/000001.log, data/cs.wal/wal, data/tx_index.db/000001.log
exit status 0
```

### `entry gating.entry`

Fri 01 Jan 2027, 04:27:51 to 04:27:56, pasted whole; the last line is the exit status:

```text
sequence gating.entry, game call for bids, path entry
call                                | base (spec/)                             | node (CometBFT v0.38.17)
                                    | decision  refused by   move      n gauges | decision  refused by   move      n gauges |
cy: call                            | admitted  -            applied   0      - | admitted  -            applied   0      - | same    block 2 seq 0
none: close                         | refused   credential   -         1      - | refused   -            -         -      - | DIFFERS at entry: credential not verified [base: credential not verified]
down: close                         | refused   credential   -         2      - | refused   -            -         -      - | DIFFERS at entry: authority unreachable [base: authority unreachable]
cy: frob                            | refused   frob         -         3      - | refused   -            -         -      - | DIFFERS at CheckTx code 3: undeclared action [base: undeclared action]
bo: bid bo 0                        | refused   bid bo       -         4      - | refused   -            -         -      - | DIFFERS at CheckTx code 2: malformed draft [base: malformed draft]
cy: close                           | refused   close        -         5      - | refused   close        -         1      - | DIFFERS block 3 seq 1 [base: case not held]
ana: bid ana 5                      | admitted  -            applied   6      - | admitted  -            applied   2      - | DIFFERS block 4 seq 2

7 calls, 6 differ
tok-cy in the node's files: none
tok-none in the node's files: none
tok-down in the node's files: none
tok-bo in the node's files: none
tok-ana in the node's files: none
exit status 1
```

### `worker gating.worker`

Fri 01 Jan 2027, 04:27:56 to 04:28:08, pasted whole; the last line is the exit status:

```text
sequence gating.worker, game call for bids, path worker
call                        | base (spec/)                             | reply   | settled through the worker
                            | decision  refused by   move      n gauges | move    | decision  refused by   move      n gauges |
cy: call                    | admitted  -            applied   0      - | queued  | admitted  -            applied   0      - | same    block 2, receipt 3
ana: bid ana 5              | admitted  -            applied   1      - | queued  | admitted  -            applied   1      - | same    block 4, receipt 5
bo: bid bo 4                | admitted  -            applied   2      - | queued  | admitted  -            applied   2      - | same    block 6, receipt 7
cy: close                   | admitted  -            applied   3      - | queued  | admitted  -            applied   3      - | same    block 8, receipt 9
cy: award                   | admitted  -            applied   4      - | queued  | admitted  -            applied   4      - | same    block 10, receipt 11

5 calls, 0 differ

a fresh application given the node's stored blocks:
  first run app hash 0f7ea7daf16325f4, 5 results, 0 ledger entries, the last -
  replay    app hash 094bebf9dc59ffc2, 2 results, 0 ledger entries, the last -
  the node halts at sequence index 4 of 10: panic: block.AppHash does not match AppHash after replay. Got 094BEBF9DC59FFC2C9D520FE3ABD8BC02DDD2DD7215AB0F5A895D58DF2B49BD5, expected 098E63A545EB648B85997120A85934889328AF165A66DB7AE01BF5FF41146FDA.
  results, ledger, app hash: DIFFER, same, DIFFER
exit status 1
```

### `worker fishery.fixed`

Fri 01 Jan 2027, 04:28:08 to 04:28:29, pasted whole; the last line is the exit status:

```text
sequence fishery.fixed, game fishery, path worker
call                        | base (spec/)                             | reply   | settled through the worker
                            | decision  refused by   move      n gauges | move    | decision  refused by   move      n gauges |
open_season                 | admitted  -            applied   0      - | queued  | admitted  -            applied   0      - | same    block 2, receipt 3
harvest 4 h1 unreachable    | admitted  -            queued    1  52.00 | queued  | admitted  -            queued    1  52.00 | same    block 4
harvest 4 h1 +deferred(h1)  | admitted  -            queued    2      - | queued  | admitted  -            queued    2      - | same    block 6
harvest 3 h2 +mismatch(h1)  | admitted  -            applied   3  52.00 | queued  | admitted  -            applied   3  52.00 | same    block 8, receipt 9
harvest 4 outside=30        | admitted  -            stale     4  61.50 | queued  | admitted  -            stale     4  61.50 | same    block 10, receipt 11
harvest 4                   | admitted  -            applied   5  30.00 | queued  | admitted  -            applied   5  30.00 | same    block 12, receipt 13
harvest 4                   | refused   under_quota  -         6  26.00 | -       | refused   under_quota  -         6  26.00 | same    block 14
harvest 3 +done(h9)         | admitted  -            applied   7  26.00 | queued  | admitted  -            applied   7  26.00 | same    block 16, receipt 17
harvest 1                   | refused   under_quota  -         8  23.00 | -       | refused   under_quota  -         8  23.00 | same    block 18
harvest 4 h1                | admitted  -            stale     9      - | stale   | admitted  -            stale     9      - | same    block 19

10 calls, 0 differ

a fresh application given the node's stored blocks:
  first run app hash dfc028fe14b517d5, 10 results, 0 ledger entries, the last -
  replay    app hash 25b2b7a1529b56ba, 2 results, 0 ledger entries, the last -
  the node halts at sequence index 3 of 18: panic: block.AppHash does not match AppHash after replay. Got 25B2B7A1529B56BACDCBAF2E5F3F3EE086DBC61D2D26603415EF596EF86A0518, expected ADE517B11E62DB757B68F3E35796D6DAD78C6B3F4FBAE2108838048F6A655525.
  results, ledger, app hash: DIFFER, same, DIFFER
exit status 1
```

### `replay gating.index`

Fri 01 Jan 2027, 04:28:29 to 04:28:44, pasted whole; the last line is the exit status:

```text
sequence gating.index, game call for bids, path replay
call                                | base (spec/)                             | node (CometBFT v0.38.17)
                                    | decision  refused by   move      n gauges | decision  refused by   move      n gauges |
cy: call                            | admitted  -            applied   0      - | admitted  -            applied   0      - | same    block 2 seq 0
ana: bid ana 5 b1                   | admitted  -            applied   1      - | admitted  -            applied   1      - | same    block 3 seq 1
ana: bid ana 5 b1                   | admitted  -            applied   2      - | admitted  -            applied   2      - | same    block 4 seq 2
ana2: bid ana 5 b1                  | refused   bid ana      -         3      - | refused   bid ana      -         3      - | same    block 5 seq 3 [base: not permissible to the role]
ana: bid bo 1                       | refused   bid bo       -         4      - | refused   bid bo       -         4      - | same    block 6 seq 4 [base: not permissible to the role]
zed: close                          | refused   close        -         5      - | refused   close        -         5      - | same    block 7 seq 5 [base: not permissible to the role]
none: close                         | refused   credential   -         6      - | refused   credential   -         6      - | same    block 8 seq 6 [base: credential not verified]
down: close                         | refused   credential   -         7      - | refused   credential   -         7      - | same    block 9 seq 7 [base: authority unreachable]
cy: close                           | refused   close        -         8      - | refused   close        -         8      - | same    block 10 seq 8 [base: case not held]
dee: bid bo 4                       | admitted  -            applied   9      - | admitted  -            applied   9      - | same    block 11 seq 9
cy: close                           | admitted  -            applied  10      - | admitted  -            applied  10      - | same    block 12 seq 10
bo: bid bo 1                        | refused   bid bo/bid bo/bid_bo/has_bid_bo -        11      - | refused   bid bo/bid bo/bid_bo/has_bid_bo -        11      - | same    block 13 seq 11 [base: not permissible to the role/not afforded/not admissible/not admissible]
cy: award                           | admitted  -            applied  12      - | admitted  -            applied  12      - | same    block 14 seq 12

13 calls, 0 differ

a fresh application given the node's stored blocks:
  first run app hash f4c867b8723e08d2, 13 results, 9 ledger entries, the last 1d2209300f7291ef
  replay    app hash f4c867b8723e08d2, 13 results, 9 ledger entries, the last 1d2209300f7291ef
  results, ledger, app hash: same, same, same
exit status 0
```

### `replay gating.worker`

Fri 01 Jan 2027, 04:28:44 to 04:28:51, pasted whole; the last line is the exit status:

```text
sequence gating.worker, game call for bids, path replay
call                                | base (spec/)                             | node (CometBFT v0.38.17)
                                    | decision  refused by   move      n gauges | decision  refused by   move      n gauges |
cy: call                            | admitted  -            applied   0      - | admitted  -            applied   0      - | same    block 2 seq 0
ana: bid ana 5                      | admitted  -            applied   1      - | admitted  -            applied   1      - | same    block 3 seq 1
bo: bid bo 4                        | admitted  -            applied   2      - | admitted  -            applied   2      - | same    block 4 seq 2
cy: close                           | admitted  -            applied   3      - | admitted  -            applied   3      - | same    block 5 seq 3
cy: award                           | admitted  -            applied   4      - | admitted  -            applied   4      - | same    block 6 seq 4

5 calls, 0 differ

a fresh application given the node's stored blocks:
  first run app hash 3796f94587078cb2, 5 results, 2 ledger entries, the last 4626cdb0a325ebc6
  replay    app hash 3796f94587078cb2, 5 results, 2 ledger entries, the last 4626cdb0a325ebc6
  results, ledger, app hash: same, same, same
exit status 0
```
