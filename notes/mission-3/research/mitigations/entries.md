# Entries at a receipt and at entry: C6's second and third findings

WP35's mitigation page for two findings of WP35-C6 (`../reuse/roundtrip/coverage/matrix-c6.md`; unit M7c; `work-packages/WP35-scope-of-work.md`, D-5, G3; R-5 to R-8, R-12), one heading for each. Written on Fri 01 Jan 2027 from 04:37 (`TZ=America/New_York date`). The proof runs on C6's harness, imported and not edited (section 5). No contract is edited (R-8). The unit's trace is `work-packages/WP35-M7c-trace.md`. The F-4 evidence C3b found is recorded on F-4's page (`refusals.md`, section 8).

## 1. The gaps

**A write settled at its receipt writes no entry** (C-B5.27, C-P1.10, C-K6.6, C-B3.8). Through the actuator worker, `bid ana 5` and `bid bo 4` settle applied at their receipts' indices and the ledger holds no entry; on WP33's carried path the same calls write `bid by ana` and `bid by bo`. The hole is the base's, not the engine's: `spec/`'s `settle` (`spec/functional/base.py`) moves the queue and the position and raises no event, so a write an unreachable system of record leaves queued is never logged when a later resolution's receipt applies it (section 5, first test). W-1 sends every write by that path, as F-9 found for the stale test. What the contracts ask is already plain: each change is recorded with its kind (C-P1.10), a write byoo actuated is logged as actuated (C-K6.6), a trigger fires on its event (C-K5.5), and a signal's entries are written in its case's chain once it clears at its index (C-B3.8, C-B5.33).

**CheckTx names only the kind** (C-B5.6). WP33's `check_tx` (`../reuse/roundtrip/app/fishery_app.py`) puts the kinds alone in its log (`undeclared action`, `malformed draft`). C-B5.6 refuses such a call "naming the check (intake), the kind and the declared names and never the value", and `spec/`'s verdict carries all three (`frob`, `bid bo`). It is a defect of WP33's harness, as G-R1 was.

**One new gap** (the standing rule of 02:22), found in designing the first: **G-E1, whose entry the settlement writes.** An entry carries the actor and the roles bound for the call (C-B3's bundle). At the receipt the call is long over, and C-B5.2 keeps "no identity, role assignment or session" between calls. It is traded in section 7.

## 2. The prior art

Each source was read on Fri 01 Jan 2027, before 04:37.

| # | Source | What it shows |
|---|---|---|
| P-1 | IBC, ICS-004, [channel and packet semantics](https://github.com/cosmos/ibc/blob/main/spec/core/ics-004-channel-and-packet-semantics/README.md), "Processing acknowledgements" and "Sending end" | A packet's acknowledgement, or its timeout, reaches the sending chain as a later transaction, and the sending module's handling of it runs atomically there, not at the send |
| P-2 | ibc-go v8.5.2, [`modules/core/04-channel/keeper/events.go`](https://github.com/cosmos/ibc-go/blob/v8.5.2/modules/core/04-channel/keeper/events.go) | The implementation emits `acknowledge_packet` and `timeout_packet` events in the block that carries the acknowledgement or the timeout, beside `send_packet` at the send |
| P-3 | Azure Architecture Center, [Saga pattern](https://learn.microsoft.com/en-us/azure/architecture/patterns/saga) | Each local step records its own completion and starts the next by an event; a failed step is answered by compensating steps, each recorded in turn |
| P-4 | CometBFT v0.38.17, [`spec/abci/abci++_methods.md`](https://github.com/cometbft/cometbft/blob/v0.38.17/spec/abci/abci++_methods.md), `CheckTx` | `ResponseCheckTx` has a `code`, a `log`, an `info` and a `codespace`, "Namespace for the `code`"; none of them enters consensus |
| P-5 | Cosmos SDK errors v1.0.1, [`errors/abci.go`](https://github.com/cosmos/cosmos-sdk/blob/errors/v1.0.1/errors/abci.go), `ABCIInfo` | Every refusal the SDK returns from `CheckTx` is a triple: the codespace of the module that raised it, a code registered in that codespace, and the error's text as the log |

**What they teach.** Where an outcome arrives after its request, the record of the outcome is written where the outcome arrives, in the block that carries it, beside the record of the send (P-1, P-2, P-3). An engine's refusal names where it was raised as well as what it is, in fields the engine already has (P-4, P-5).

## 3. The settled write: options and trade

Each option is rated 1 (poor) to 5 (good) against five criteria, weights summing to 1.00; totals are weighted means.

| Option | What it is |
|---|---|
| (a) today | the settle raises nothing |
| (b) at the send | the move's events are raised at the sending index as if applied |
| (c) at the receipt | at the receipt's index the base raises the events the move's final state adds, as `spec/`'s `raise events` would have raised them in one resolution: the decision event again, marked settled, with the final state; for an applied move its actuation and every declared kind that fires. The ledger's rules and the pipeline write their entries in the case's chain, from its head as it then stands |
| (d) a receipt event | one base event per receipt, naming the move and its final state; the declared kinds never fire |
| (e) the worker logs | the actuator side hands its own entry to the pipeline |

| Criterion | Weight | (a) | (b) | (c) | (d) | (e) |
|---|---|---|---|---|---|---|
| 1. Contract fit: C-P1.10, C-K6.6, C-K5.5, C-B3.8, C-B5.14 | 0.35 | 1 | 1 | 5 | 3 | 1 |
| 2. The game's declared entries, as a write settled in its resolution writes them | 0.25 | 1 | 3 | 5 | 2 | 3 |
| 3. Rebuilt from the blocks (C-B3.17, C-P4.6) | 0.15 | 4 | 5 | 5 | 5 | 1 |
| 4. Cost | 0.15 | 5 | 4 | 3 | 4 | 3 |
| 5. Adopted pattern | 0.10 | 1 | 1 | 5 | 3 | 2 |
| **Total** | 1.00 | 2.05 | 2.55 | **4.70** | 3.20 | 1.90 |

(b) logs a write before it lands, so a move later found stale leaves a false entry, against C-B5.14. (d) records the receipt but no declared trigger fires on the write (C-K5.5), and the call for bids' `bid by ana` is never written. (e) has the actuator side write a link, which C-B3.8 gives the engine, and its entries are not in the blocks. **Sweeps.** (c) is rated 5 on every criterion but cost, so raising any other weight only widens its lead; it loses the lead only if cost weighs more than 0.63 (to (a); (d) at 0.66, (b) at 0.73), four times its weight.

**Chosen: (c).** It adopts the acknowledgement's shape (P-1, P-2): the send records the decision, queued; the arrival records the outcome, where it arrives. What the events need is kept with the queued move: its decision event (the decision, the actor, the roles and the estimate) and the positions and observation its checks read. It is dropped when the move settles, so the working state grows only with unsettled moves (C-B5.16). The settled entries carry the last resolution's $n$ (item (b)) and, under version 2, the receipt's sequence index (C-B3.18). Where no request intervenes, as in the proof, their $n$ is the sending resolution's and each entry is byte for byte the carried path's. Where one does, the settled entries carry a later $n$ than a write settled in its resolution would: F-4's renumbering again, for any game that reads $n$ (`refusals.md`, section 8). Under version 2 the receipt's sequence index orders them; which $n$ a move's facts read is settled there, with F-4. A move's facts (C-P1.10's move change) are those of the world model's move update at the move's own time over the state its checks read, taken at the send and written at settlement; the receipt carries only the key and what it says (C-B1.15). The proof's game declares no move update, so the proof does not reach this part, and a coverage unit's stock gauging through `Entries` would.

## 4. CheckTx's refusal: options and trade

| Option | What it is |
|---|---|
| (a) today | the log holds the kinds |
| (b) the triple | `codespace` is the check (`intake`), `code` the kind's as today, and `log` one JSON object of the check, the kinds and the declared names, in `spec/`'s verdict's order |
| (c) text | `log` as text, `intake: undeclared action (frob)`; no codespace |
| (d) split | the kinds in `log`, the names in `info`, the check as the codespace |
| (e) the record only | the reply names the kind; the whole refusal is in M3's refusal record, in the next block |

| Criterion | Weight | (a) | (b) | (c) | (d) | (e) |
|---|---|---|---|---|---|---|
| 1. C-B5.6: the check, each kind, the declared names, never a value | 0.40 | 2 | 5 | 4 | 5 | 3 |
| 2. Compared with `spec/`'s verdict by a program (R-1) | 0.25 | 2 | 5 | 3 | 4 | 4 |
| 3. Replied to at once (C-B5.29) | 0.15 | 5 | 5 | 5 | 5 | 2 |
| 4. Adopted convention (P-4, P-5) | 0.10 | 3 | 5 | 3 | 4 | 3 |
| 5. Cost | 0.10 | 5 | 4 | 5 | 4 | 4 |
| **Total** | 1.00 | 2.85 | **4.90** | 3.90 | 4.55 | 3.20 |

**Sweeps.** (b) is rated highest or equal on every criterion but cost, and leads unless cost weighs more than 0.55 (to (c)). **Chosen: (b),** the SDK's triple (P-5) in the engine's own fields (P-4). Nothing later than intake runs at entry, so the reply names no stage not evaluated, and entry adds no refusal type (C-B5.29). M3's refusal record (`refusals.md`, section 4) carries the same check and names beside its kinds; declared names are no value and no credential (C-B4.4).

## 5. The proof

`proofs/entries_app.py` builds both choices by subclassing C6's applications (`coverage/c6.py`): `Entries` over its worker application, `Naming` over either. `proofs/entries_test.py` was written first and failed (no module), then passed. Four tests need no node:

- *The base's own hole.* On `spec/` alone, `bid ana 5` left queued by an unreachable system of record, then applied by the receipt the next resolution carries: the queue empties and the ledger holds no `bid by ana`.
- *The settled write.* `gating.worker` through FinalizeBlock with WP33's worker acting in line: C6's worker application writes no entry; `Entries` writes the carried path's two, the same hashes and links, and keeps nothing once each move has settled.
- *A stale settlement* raises only the decision event, marked settled, with the move stale, and writes no entry.
- *CheckTx* names `["intake", ["undeclared action"], ["frob"]]` and `["intake", ["malformed draft"], ["bid bo"]]` with codespace `intake` and the kind's code, with no value in the log; a case not held passes entry (C-B5.7).

The fifth runs both through the cached CometBFT v0.38.17 on 127.0.0.1, one validator, each node started and stopped by its own PID (`compare.started`). The run of Fri 01 Jan 2027, 04:44:19 to 04:44:37, pasted whole (`python proofs/entries_app.py`); the last line is the exit status:

```text
sequence gating.worker, path worker, with Entries
call                        | base (spec/)                             | reply   | settled through the worker
                            | decision  refused by   move      n gauges | move    | decision  refused by   move      n gauges |
cy: call                    | admitted  -            applied   0      - | queued  | admitted  -            applied   0      - | same    block 2, receipt 3
ana: bid ana 5              | admitted  -            applied   1      - | queued  | admitted  -            applied   1      - | same    block 4, receipt 5
bo: bid bo 4                | admitted  -            applied   2      - | queued  | admitted  -            applied   2      - | same    block 6, receipt 7
cy: close                   | admitted  -            applied   3      - | queued  | admitted  -            applied   3      - | same    block 8, receipt 9
cy: award                   | admitted  -            applied   4      - | queued  | admitted  -            applied   4      - | same    block 10, receipt 11

5 calls, 0 differ

  through the worker     2 entries ['bid by ana', 'bid by bo'], the last 4626cdb0a325ebc6
  on the carried path    2 entries ['bid by ana', 'bid by bo'], the last 4626cdb0a325ebc6
  ledger: same

cy: frob       code 3 codespace intake ["intake", ["undeclared action"], ["frob"]] | base: [[["undeclared action"], ["frob"]]] | same
bo: bid bo 0   code 2 codespace intake ["intake", ["malformed draft"], ["bid bo"]] | base: [[["malformed draft"], ["bid bo"]]] | same
exit status 0
```

The last entry's hash is the one C6's carried replay gave (`matrix-c6.md`, `replay gating.worker`), where C6's worker run gave no entry. The tests' run is in the trace. Run, from the repository's root:

```sh
uv run --frozen --with grpcio-tools==1.86.1 --with grpcio==1.86.1 --with protobuf==7.37.1 \
    --with websockets==17.4 pytest notes/mission-3/research/mitigations/proofs/entries_test.py -q
```

**Since WP35-C7 and C7b.** `Entries` now lives in C6's `GameWorkerApp`; the proof's `Entries` records what it raises, and its "before" case reads C6's worker writing the carried path's entries; `entry_run` skips a call refused at entry.

**For the harness** (reported to the PM, who serialises shared edits). The CheckTx fix is two lines in WP33's `FisheryApp.check_tx`: the codespace and the JSON log. `Entries` belongs in C6's `GameWorkerApp`; WP33's fishery declares no ledger, so its worker application needs none. Replay through the worker still halts the node (C6's first finding, WP35-M7b's page); the entries here are in the blocks' receipts and are rebuilt once that is fixed.

## 6. The clauses touched

Read, not edited: C-B5.27, C-P1.10, C-K6.6, C-K5.5, C-B3.8, C-B3.18, C-B5.33, C-B5.14 and C-B5.16 (the settled write); C-B5.6, C-B5.7, C-B5.11 and C-B5.29 (CheckTx); C-B5.2, C-B1.15 and C-B4.4 (G-E1). **No contract's meaning changes, except as section 7 asks** (G-E1): both choices do what the clauses already say, and the departures are `spec/`'s (its `settle` raises no event) and WP33's (its `check_tx`). At phase 4 `spec/`'s `settle` returns the settled moves with what their events need, and the resolution that takes the receipt raises and logs them. One sentence for C-B5.2 is proposed for his review (section 7).

## 7. G-E1, traded; past trades

| Option | What it is | C-B5.2 (0.50) | The carried path's entries (0.30) | Cost (0.20) | Total |
|---|---|---|---|---|---|
| (i) the call's actor and roles kept with its queued move until it settles, and the settled entries attributed to the call | the move's own record, kept for no other call | 3 | 5 | 5 | **4.00** |
| (ii) the settled entries attributed to the base, the move's actor named in the payload as the key C-B5.36 keeps | no role kept | 4 | 2 | 4 | 3.40 |
| (iii) the actor kept (C-B1.15's player), the roles not | the roles field would say none were bound | 3 | 2 | 5 | 3.10 |

**Chosen: (i),** read as the move's own record, like the actor and roles M7a puts in each call's block (`credentials.md`; the packet's H12). Nothing kept is read by any check or any other call, and it goes when the move settles. It flips to (ii) if the first criterion weighs more than 0.69, or if he reads C-B5.2's "between calls" as reaching a move's own settlement (its cell falls to 1, and (i) to 3.00). **A possible change of meaning, for his review (R-15), beside H12.** The receipt comes after the call, often after later calls, so keeping the roles bound for the call until then may be keeping a role assignment across calls, against C-B5.2. Proposed text, a sentence added to C-B5.2:

> The actor and roles bound for a call are kept as the record of its queued move, read by no check and no other call, until the move settles.

If he declines it, (ii) is taken and no text is needed.

**Past trades.** The actuator study (`../../design/trade-studies/actuator.md`) and M2's choice for W-1 (`worker.md`) weigh where writes go and when receipts settle, not what is logged at a settlement; (c) adds entries to either option alike, so no cell moves and no rescore is asked. The ledger study's head per chain (S5) is unchanged: the settled entries link from the head the case's chain holds at the receipt.
