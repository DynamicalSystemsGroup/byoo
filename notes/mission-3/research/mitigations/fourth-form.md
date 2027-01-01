# Fourth-form rules: the judgment again on the node (F-8, N-3)

WP35's mitigation page for F-8 (unit M6; `work-packages/WP35-scope-of-work.md`, D-5, G3; R-5 to R-8, R-12). Written on Fri 01 Jan 2027 from 03:25 (`TZ=America/New_York date`). The proof ran on WP33's harness, imported and not edited. No contract, `spec/` or `tests/` file is edited (R-8). The unit's trace is `work-packages/WP35-M6-trace.md`.

## 1. The gap

F-8 (`../reuse/roundtrip/findings.md`): `spec/` builds three of C-P3.5's four rule forms (`spec/logical/declarations.py`, `FORMS`; `Rule` has no coefficient or scale, and `tests/contract_examples/test_contract_potentials.py` holds rule (ii) as a strict expected failure). So C-B5.35's judgment again under a fourth-form rule has nothing to run. His ruling 8.6 (`MISSION-3-decisions.md`, Thu 31 Dec 2026, 14:46) is that for this form the guarantee composes: moves that each meet the bound meet it together, the potential's change over the sequence being at most the sum of the bounds. His answer of 15:47 (Q3) gave each such rule two switches, *settle first* and *judge in order*, named at 17:16 (5); at 17:16 (4) they act under the batch's state only.

Two more gaps came to light, each traded in section 7 under the standing rule of 02:22:

- **G-N1. W-1 takes the null's claim away from writes.** He yielded the atomic write at 19:51 (`WP32-decisions.md`): on the engine a write is sent at actuation and applied only by its receipt at a later index. C-B5.35 leaves a move applied by a later receipt outside the claim under the null, and under the batch's state unless *settle first* is on. Before W-1 that was a rare case; on the engine it is every write. Under the null, a second fourth-form write sent before the first's receipt is judged against a state without the first, and the sum of the bounds can be breached (section 5, the null's test). The same holds across batches, since *settle first* waits only on earlier moves of the move's own batch.
- **G-N2. `spec/` builds no batch's state.** Besides the fourth form, `spec/` builds neither C-P4.13's batch's state nor C-B5.35's stale test at actuation or its switches (no clause id of the two appears in `spec/`). The scope's default 3 resolves a count-rule batch one request at a time in block order, which is the null's reading. So C-B5.35's base exists for no form of rule.

## 2. The prior art

Each source read on Fri 01 Jan 2027, between 03:21 and 03:25.

| # | Source | What it shows |
|---|---|---|
| P-1 | PostgreSQL 19, [Transaction Isolation](https://www.postgresql.org/docs/current/transaction-iso.html), the Serializable level | Write skew: two transactions each read a sum and write on it. Each is valid against its snapshot, but no serial order gives the result. Serializable Snapshot Isolation tracks the read and write dependencies and rolls one back with a serialization failure, for the caller to retry |
| P-2 | Gelashvili et al., [Block-STM](https://arxiv.org/abs/2203.06871), arXiv 2203.06871 (v3, 25 Aug 2022) | A block's preset order is the serial order every result must match. Transactions run optimistically and are validated against the preset order, so the result is the same as running them one after another in block order |
| P-3 | Cosmos SDK v0.50.10, [`x/crisis/abci.go`](https://github.com/cosmos/cosmos-sdk/blob/v0.50.10/x/crisis/abci.go), [`keeper/keeper.go`](https://github.com/cosmos/cosmos-sdk/blob/v0.50.10/x/crisis/keeper/keeper.go) and [README](https://github.com/cosmos/cosmos-sdk/blob/v0.50.10/x/crisis/README.md) | Invariants over the whole state are asserted in `EndBlocker`, every `InvCheckPeriod` blocks, after the block's transactions. A broken one panics and halts the chain; no single transaction is refused |
| P-4 | CometBFT v0.38.17, [`spec/abci/abci++_methods.md`](https://github.com/cometbft/cometbft/blob/v0.38.17/spec/abci/abci++_methods.md) | `FinalizeBlock` runs the block's transactions deterministically in order. `PrepareProposal` may reorder, drop or add transactions and "MAY be non-deterministic"; `ProcessProposal` "MUST be deterministic" |
| P-5 | J. C. Willems, "Dissipative dynamical systems, part I", Archive for Rational Mechanics and Analysis 45 (1972), from p. 321, [doi:10.1007/BF00276493](https://doi.org/10.1007/BF00276493), as summarised in [Dissipative system](https://en.wikipedia.org/wiki/Dissipative_system) | A storage function whose rise is at most the supply along each step rises by at most the summed supply along any sequence of steps. 8.6's composition is this telescoping sum, and it holds only when each step is judged against the state the step before left |

**What they teach.** A bound that each move meets against a shared snapshot may fail for the moves together (P-1's write skew is exactly a fourth-form batch judged against the batch's state). It composes when each move is checked against the state its predecessors left in one agreed order (P-2, P-5). The engine gives that order and a deterministic place to check (P-4). A check over the batch's end can only halt or undo the whole batch (P-3).

## 3. The options

| Option | What it is | Cost | C-B5.35 | C-P4.13 | C-P4.8, C-P4.10 | Replay |
|---|---|---|---|---|---|---|
| (a) Judged again in `FinalizeBlock` (F-8's offer) | each admitted move, at actuation in sequence order, is judged against the state the batch's earlier moves left; under *settle first* a waiting move is held in the working state and judged at the index of the receipt that ends its wait | a waiting set in the working state; the re-estimate recorded in the block (M5's pattern); one receipt round trip per waiting move | yes, as written | yes | yes | yes: every input is in the blocks |
| (b) Judged at `PrepareProposal` | the proposer runs the batch on a copy and drops or reorders a move that would fail | small | no: a dropped move takes no index and no stale record, and a reorder breaks sequence order | no | no: the batch's content is no longer the rule's | yes, but only the survivors are recorded |
| (c) Settle first by holding the batch | `PrepareProposal` closes a batch before a fourth-form move that follows a queued one, so each such move reads a settled state | no waiting set | it avoids the test rather than running it | no: the declared reading is overridden, his (R-15) | no: the criterion's close is changed | yes |
| (d) A check at the batch's end (P-3) | after the block's moves, the potential's change is checked against the sum; on a breach the batch is undone or the chain halts | small | no: per-move stale becomes all or nothing | no | yes | yes |

**Chosen: (a).** It adopts the engine's order and its deterministic `FinalizeBlock` (P-4), in the validation pattern of P-1 and P-2, where the move found stale is the later one, as under first-committer-wins. It builds only what C-B5.35 already says. (b) and (d) change what a move's record says; (c) changes the batch.

## 4. The mitigation

**The declaration.** As C-P3.5 states it: a weighting, a positive coefficient $c$ and a positive scale $s$, the rule holding when the weighted change is at most $-c\,s$; two switches, each on unless declared off. Assembly refuses a fourth-form rule without a positive coefficient and scale (C-P3.5) and admits it in a binding (C-K4.3).

**Where the judgment runs.** In `FinalizeBlock`, at each item's index, in block order, which is submission order (R-8, `tests/test_profile.py`). A request is decided against the state its checks read. Under the null that is the previous index's state; under the batch's state it is the state the batch's signals left. An admitted move is then actuated in sequence order. A move that a fourth-form rule binds is judged again against the state the earlier moves left. If it holds, the write is sent; if it fails, the move is stale and writes nothing (C-B5.14).

**The switches on the engine.**

- *Settle first*: under W-1 every earlier write of the batch is still queued when the later move's turn comes, so with the switch on, the later moves always wait to a later block. A waiting move sits in the working state, in sequence order, under the app hash. At the index of each receipt the waiting moves whose wait has ended are judged, in order. At C-P4.11's bound, a move still waiting writes nothing and the reply is cannot be determined. The bound is carried by M5's clock item, with its wake when nothing is pooled (`time.md`, section 4). With the switch off, the later move is judged against the state without the earlier write and is outside the claim, which on the engine is every write.
- *Judge in order*: a move with nothing to write is decided at its own index against the state the earlier moves left. With *settle first* on, it is decided only at the index that ends its wait. It needs no receipt of its own.

**The re-estimate.** The judgment again estimates the weighted change anew (C-B5.10). That estimate comes from an oracle, so it is asked in `PrepareProposal` and recorded in the block, as M5 records an estimate's answer (`time.md`, section 4). `PrepareProposal` runs the block on a copy of the state to learn which moves it judges: the batch's own moves, or the waiting moves a receipt in the block releases. `FinalizeBlock` reads only the recorded answer. An estimate that ends otherwise leaves the move queued, writing nothing (C-B5.35).

**Replay.** Every input is in the blocks: order, receipts, recorded estimates and the clock item's instants. The waiting set and each stale or sent state are therefore rebuilt with no oracle or clock read (section 5).

**What `spec/` builds at phase 4** (G-N2's option (i), section 7):

1. `Rule` gains the fourth form: weights, coefficient, scale and both switches. `rule_holds` adds the branch $\nu^\top\Delta \le -c\,s$, so a change of zero is refused. Assembly refuses a coefficient or scale that is not positive. Rule (ii)'s strict expected failure in `test_contract_potentials.py` then passes, and is turned into a passing test.
2. C-P4.13's ledger slot value, the batch's state, under which a batch's checks read the state its signals left.
3. C-B5.35's actuation in sequence order, with the stale test judging again, the waiting set, and its bound from C-P4.11.
4. C-B5.35's test lines and C-P4.13's four combinations, as contract tests.

**Contracts.** (a) changes no contract's meaning. G-N1's recommended option does, so its text is proposed in section 7 for his review (R-15).

## 5. The proof

`proofs/fourth_app.py` builds option (a) as an application over WP33's bindings server, with one case, one potential (the gap $g$, weighting 1) and one action, `cut`. A cut writes $g - r$ and $r \times f$, so its weighted change is $-r$. The rule's coefficient is 0.5 and its scale 2.0, C-B5.35's own test numbers, so the bound is $-1.0$. Each write is applied only by its receipt (W-1). `proofs/fourth_test.py` was written first and failed (no module), then passed. The node tests run the cached CometBFT v0.38.17 on 127.0.0.1 with one validator, each node started and stopped by its own PID (`compare.started`), and they wait on the application's state.

- *Judged again in block order and replayed* (node, count of 2, *settle first* on). Two cuts of factor 0.5, each $-1.0$ against the batch's state, commit in one block, in submission order. The first is sent; the second waits. The first's receipt commits in a later block: the first is applied, and the second, judged again, is now $-0.5$ and is stale. The change is $-1.0$, within the one applied move's bound. The node is stopped and started on its stored blocks with a fresh application, which rebuilds the same log and app hash.
- *Under the null* (node, a block per request). The two cuts commit in two blocks, the second before the first's receipt. Under today's text the second reads the state without the first, both are applied, and the change is $-1.5$. That is above the sum of the bounds, $-2.0$ (G-N1). Under option (ii) of section 7 the second waits for the first's receipt, is found stale, and the change is $-1.0$.
- *The unit tests* (no node). The fourth form admits $-2.0$ and $-1.0$, refuses $-0.75$ and $0.0$, and refuses a coefficient or scale that is not positive (C-P3.5's lines). Cuts of factor 1.5: the second, judged again at the first's receipt, is $-1.5$, both are applied, and the change is $-2.5 \le -2.0$. With *settle first* off, both are sent against the batch's state, and the change, $-1.5$, lies outside the claim, as C-B5.35 says.

The run of Fri 01 Jan 2027, 03:29, pasted whole:

```text
......                                                                   [100%]
6 passed in 13.86s
```

Run, from the repository's root:

```sh
uv run --frozen --with grpcio-tools==1.86.1 --with grpcio==1.86.1 --with protobuf==7.37.1 \
    pytest notes/mission-3/research/mitigations/proofs/fourth_test.py -q
```

**For the coverage units** (C4, potentials and their rules; C5, batches under a count rule). These are "cannot run" rows until `spec/` builds section 4's items. After that, each case is compared line by line with the base:

- C-B5.35's test lines and C-P4.13's four switch combinations;
- *judge in order*'s move with nothing to write;
- a receipt declined as deferred, during which the later move still waits;
- a first receipt that never comes, on M5's clock item: at the bound the later move writes nothing, and the reply is cannot be determined;
- a re-estimate that cannot say, which leaves the move queued;
- a replay with a fresh application whose oracle stub raises if called.

## 6. The clauses touched

Read, not edited: C-P3.5, C-K4.3, C-B5.35 and C-P4.13 (the form, its binding, the judgment again and its claim); C-B5.10, C-B5.14, C-B5.15 and C-B5.16 (the estimate, stale, declined and queued); C-P4.11 (the bound); C-B5.34 (receipts at their index); C-P3.8 (the potential); C-B3.8 (entries of a move held past its index). Proposed text: C-P3.5, C-B5.35 and C-P4.13, for G-N1 (section 7).

## 7. New gaps and past trades (the standing rule of 02:22)

**G-N1, traded.** This re-trades his 17:16 (4), "(a) Batch only", which was given before W-1 (19:51). W-1 has since removed its premise, that a write under the null is settled in the resolution that judges it.

| Option | Cost | 8.6 for writes | Contract |
|---|---|---|---|
| (i) Keep 17:16 (4): the switches act under the batch's state only | none | no: under the null and across batches, a write sent before an earlier receipt is outside the claim | unchanged; the claim is read as reaching no write under the null |
| (ii) *Settle first* acts under either value, over every earlier move on the move's case still queued with a write sent, of its batch or an earlier one | one receipt round trip per fourth-form write on a case while an earlier write waits; the waiting set of (a) | yes | C-P3.5, C-B5.35 and C-P4.13 (below), his |
| (iii) Refuse at the decision, as cannot be determined, while an earlier write on the case is queued | a refusal the caller retries; no waiting set | yes, for what is applied | a new refusal in C-B5.35, his |
| (iv) Judge against the state with queued writes presumed applied | small | no: an earlier move that ends stale leaves the later judged against a state that never was | unchanged, but it fails the claim |

**Recommended: (ii).** It keeps *settle first*'s meaning and extends its reach to where W-1 has moved the gap. The proof shows it closing the null's breach. His 17:16 (4) would flip, so this goes to him in the packet. The old table is 8-followups' (`../../design/sheets/8-followups.md`), kept as the record. Proposed text, **for his review (R-15)**:

- C-P3.5: "*settle first*, whether its moves wait until no earlier move ~~of their batch~~ **on their case, of their batch or an earlier one,** is queued with a write sent … ; ~~the switches change nothing under the null~~ ***settle first* acts under either value, and *judge in order* under the batch's state only**".
- C-B5.35: "~~The switches act under the batch's state only: under the null a move applied by a later receipt stays outside the claim whatever they say.~~ ***Settle first* acts under either value, waiting on every earlier move on the move's case still queued with a write sent, of its batch or an earlier one; *judge in order* acts under the batch's state only.**"
- C-P4.13: "~~the switches change nothing under the null~~ ***settle first* acts under either value (C-B5.35)**".

Where a potential reads several cases, "on their case" would read "of the rig". That is a low-level default, shown here.

**G-N2, traded.** (i) `spec/` builds section 4's items at phase 4. This is chosen: it gives the base R-1 needs, and it costs about the size of C-P4.13 and C-B5.35 in `spec/`. (ii) `spec/` keeps the null's reading, and the node alone runs the batch's state. This leaves no base to compare with, against R-1. (iii) The batch's state is dropped from C-P4.13. That is a contract change, his, and it loses batching's reading. Until (i), C4 and C5 keep "cannot run" rows, as the scope's default 3 says.

**Evidence for past calls.** WP32's engine call is supported: the judgment again runs in `FinalizeBlock`, in block order, the same on replay, so N-3 holds beside the chain and no rescore is asked. 8-followups' option (a) named "a move settled by a later receipt" as a con. Under W-1 that is every write, so the evidence bears on that sheet under either value of the ledger slot. Its pick, (d), both switches, stands, and G-N1's (ii) extends it to the null.
