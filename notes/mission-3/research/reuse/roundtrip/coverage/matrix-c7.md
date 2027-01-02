# Matrix fragment: WP35-C7

- **Unit:** C7, the harness unit. (1) One credential carrier (`carrier.py`) in place of C2's `ActorApp`, C3b's `CredentialApp`, C6's `Carried` and C5's credential field: entry asks the game's authority, drops the credential, and the request carries the actor and roles (M7a's shape); an identification refusal is carried and refused at its index, as before. (2) F-15 in WP33's `check_tx`. (3) F-14 in C6's `GameWorkerApp`. (4) The app hash over the state of play and a running hash of the results, never `run.world` (G-Y2; C5's pick (f), its hash half).
- **Sequences run:** every sequence of the earlier fragments, each through the node once, with its own driver: `drive.py` (C1, C3a, C4a, C4b), `actors.py` (C2), `drive_entry.py` (C3b), `fourth_run.py` (C4b), `c5.py` in both forms (C5), `c6.py` on its four paths (C6), `queries.py` (M7d).
- **Command:** as each fragment gives it, with `--with websockets==17.4` added to the three pins.
- **Runs:** Fri 01 Jan 2027, 05:27:21 to 05:34:14, on CometBFT v0.38.17 with one validator on 127.0.0.1, each node started and stopped by its own PID (`compare.started`). The whole outputs are in the unit's scratch and not kept; this fragment holds each summary line, as the brief asks.

## The summary lines

Every count is its fragment's record; the last column names what moved.

| Run | Summary line | Moved from the record |
|---|---|---|
| `drive.py fishery.fixed` | 10 calls, 0 differ | none |
| `drive.py route_choice.rules` | 6 calls, 0 differ | none |
| `drive.py stock_gauging.readings` | 14 calls, 0 differ | none |
| `drive.py stock_gauging.unrecorded` | 3 calls, 0 differ | none |
| `drive.py potentials.estimates` | 12 calls, 0 differ | none |
| `drive.py potentials.rules` | 10 calls, 0 differ | none |
| `drive.py two_potentials.both` | 7 calls, 0 differ | none |
| `drive.py coupled_gate.slot` | 23 calls, 0 differ | none |
| `actors.py dock_gate.calls` | 10 calls, 0 differ | none |
| `actors.py dock_gate.lost` | 6 calls, 0 differ | none |
| `actors.py dock_gate.status` | 4 calls, 0 differ | none |
| `actors.py review_desk.desk` | 21 calls, 0 differ | none |
| `drive_entry.py tender.bids` | 14 calls, 2 differ | none in the count; the two lines CheckTx refuses now name `bid ana` beside the kind, and differ in n alone (F-4) |
| `drive_entry.py tender.tie` | 5 calls, 0 differ | none |
| `drive_entry.py route_choice_entry.refused` | 4 calls, 3 differ | as `tender.bids` |
| `drive_entry.py stock_gauging_entry.refused` | 4 calls, 3 differ | as `tender.bids` |
| `fourth_run.py` | batch 2 groups, batch_both 3, batch_settle_off 3, null 4, zero 3, inside 3; each 0 differ | none (M6's application keeps its own hash) |
| `c5.py harbour.cases` | 10 calls, 0 differ, both forms; replay asks 0 times; results, app hash, node running: same, same, same | none |
| `c5.py harbour.jobs`, as it stands | 6 calls, 0 differ; the replay asks 2 times; results, app hash, node running: DIFFER, DIFFER, DIFFER | the app hash now sees the differing results and the handshake halts, so the replay stops after 2 asks, not 3 (pick (f)) |
| `c5.py harbour.jobs`, on the clock item | 6 calls, 0 differ; 0 asks; same, same, same | none |
| `c5.py harbour.counted` | 12 calls, 0 differ; held past their group: [10], both forms; 1 ask, then 0; same, same, same | none |
| `c5.py harbour.bound` | as it stands 5 calls, 2 differ; held, never committed: [4, 5]; on the clock item 5 calls, 0 differ | none |
| `c6.py carried gating.index` | 13 calls, 0 differ | no credential is in any of the node's files, where the record found each in three |
| `c6.py entry gating.entry` | 7 calls, 6 differ | none in the count; lines 4 and 5 show CheckTx's whole refusal |
| `c6.py worker gating.worker` | 5 calls, 0 differ; first run 2 ledger entries, the last `4626cdb0a325ebc6`; the node halts at sequence index 7 of 10 | 0 ledger entries before, now the carried path's 2 (F-14); the halt moves from index 4 to 7, layer 1 gone |
| `c6.py worker fishery.fixed` | 10 calls, 0 differ; the node halts at sequence index 3 of 18 | the index is the record's, but the cause is now layer 2: the second request's gauges read 52.00 in the first run and 40.00 in the replay, and the results' hash halts at that block |
| `c6.py replay gating.index` | 13 calls, 0 differ; app hash `d5a9f4f64290044a` both runs; 9 ledger entries, the last `1d2209300f7291ef` | the app hash only (was `f4c867b8723e08d2`) |
| `c6.py replay gating.worker` | 5 calls, 0 differ; app hash `738e743f39ab04b3` both runs; 2 entries, the last `4626cdb0a325ebc6` | the app hash only (was `3796f94587078cb2`) |
| `queries.py dock_gate` | 3 calls, 0 differ; 4 listings of 6 rows, 0 differ | none |
| `queries.py review_desk` | 3 calls, 0 differ; 8 listings of 20 rows, 4 differ (4 the known spec/ gap) | none |
| `queries.py plays` | 1 calls, 0 differ; 4 listings of 11 rows, 1 differ (1 the known spec/ gap) | none |

## The changed behaviours

| Clause | What the calls show now | Reached by | Status |
|---|---|---|---|
| C-B4.4 | on the carried path, as on M7a's entry, no credential enters a transaction, so none is in the node's files; C6's G-C2 row now holds for every driver | `c6.py carried gating.index`; every driver's requests (`tests/test_c7.py`) | passes |
| C-B5.6 | CheckTx names the check (codespace and log: `intake`), the kinds and the declared names, never a value: `["undeclared action"]`, `["frob"]` and `["malformed draft"]`, `["bid bo"]`, as `spec/`'s verdict does (F-15 now the same as the base; C6's row) | `gating.entry` 4, 5; `tender.bids` 13, 14 | passes |
| C-B5.7 (the log step) | a write settled at its receipt writes its entries there: through the worker 2 entries, `bid by ana` and `bid by bo`, the last `4626cdb0a325ebc6`, the carried path's (F-14 now the same as the base; C6's row) | `c6.py worker gating.worker` | passes |
| C-B5.16 | a restart through the worker no longer halts at the first receipt (layer 1 gone, G-Y2): `gating.worker` halts at index 7, at `close`, whose guard reads what the worker wrote. It still departs where an observation reads the live world (layer 2, F-13), so the closure's replay row stays a stand-in until he rules on M7b's item | `c6.py worker gating.worker`, `worker fishery.fixed` | differs: F-13, layer 2 only |
| C-B2.6 | a replay that asks the oracle again and reads other answers now halts the node at the first differing result, where the record ran on with the same app hash | `c5.py harbour.jobs`, as it stands | differs: an F-7 instance, now caught by the handshake |

**Counts:** 30 runs; every summary count is its record's. Of the changed rows, 3 pass and 2 differ (F-13's layer 2, F-7).
