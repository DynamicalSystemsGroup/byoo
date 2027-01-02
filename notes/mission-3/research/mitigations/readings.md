# Readings and fusion: a fusion the world model declares, run on the node (F-5, P-4)

WP35's mitigation page for F-5 (unit M4; `work-packages/WP35-scope-of-work.md`, D-5, G3; R-5 to R-8, R-12). Written on Fri 01 Jan 2027 from 03:05 (`TZ=America/New_York date`). No contract and no file of `spec/`, `tests/` or WP33's harness is edited (R-8); the proof is in `proofs/readings_app.py` and `proofs/readings_test.py`, on WP33's harness, and its run is pasted in section 5. The unit's trace is `work-packages/WP35-M4-trace.md`.

## 1. The gap

F-5 (`../reuse/roundtrip/findings.md`): through the node, readings of one variable from several sensors enter as their own transactions, take their own indices, are held apart under the variable and the sensor, and a fact is written only by a fusion the world model declares (`tests/test_gaps.py`, P-4, with the test-only `app/readings.py`). `spec/` has no form to declare a fusion. Three things in `spec/` stand in the way, read at this branch's base:

- `spec/logical/declarations.py::Updates.observation` is one function, `(state, variable, reading) -> facts`, run per reading. A game can fold a second sensor's value in by reading it from `state`, but nothing declares the variable, the sensors or the fact, so assembly checks none of them (C-P1.9's test form: "Declare a fusion over both: the fact it names takes the fused value, and both readings stay held").
- `spec/logical/binding.py::observation` refuses two sensors claiming one variable, so a reading is keyed by (case, variable) and readings are held apart only by declaring one variable per sensor, as the fishery does (`stock_sonar`, `stock_trawl`). The design record already has this check relaxed at phase 4 (`notes/mission-3/design/trade-studies/sensor.md`, criterion 2, A's cell).
- The fishery's `gauged` gives either gauge's reading as the stock, so the fact holds whichever reading came last, where C-P1.9 says no sensor's reading takes another's place unless a fusion is declared.

Three gaps came to light in this research; by the standing rule of 02:22 (`MISSION-3-decisions.md`) each is traded in section 4:

- **G-F1. A fused fact's provenance.** `spec/`'s `bearing` stamps each fact an update writes with the current reading's source and instant. A fused fact read from two sensors would carry one sensor's source, where C-B1.12 and C-B1.16 keep each fact's source and source instant.
- **G-F2. A fusion with a reading missing or stale.** C-P1.9 names the variable, the sensors and the fact, and says nothing of a sensor that has not read, or read long ago.
- **G-F3. A sensor dropped or replaced while its reading is held.** The custodian may drop a compromised sensor (C-B1.9; the glossary's *hookup*). Its last reading stays held apart, and a fusion would go on reading it unless the drop is known at each index, in the replay too.

## 2. The prior art

Each source read on Fri 01 Jan 2027, between 03:04 and 03:08, except where WP33's reading is cited.

| # | Source | What it shows |
|---|---|---|
| P-1 | robot_localization, [`doc/state_estimation_nodes.rst`](https://github.com/cra-ros-pkg/robot_localization/blob/noetic-devel/doc/state_estimation_nodes.rst) (ROS, noetic-devel) | The fusion is declared, not coded: each input is named (`odom0`, `imu0`...), and `~[sensor]_config` is a boolean vector saying which of that sensor's variables are fused. `_differential` and `_relative` are declared per sensor. The page describes its fused output and no store of the inputs beyond a queue until the next update (and a history while `smooth_lagged_data` is set) |
| P-2 | ROS 2 message_filters, [`doc/index.rst`](https://github.com/ros2/message_filters/blob/rolling/doc/index.rst) (rolling) | Each input is its own declared filter; a synchronizer matches one message per input by the header's timestamp (the source's instant, not arrival), exactly or approximately, and hands them to one callback the user writes |
| P-3 | Connect, [`abci/strategies/aggregator/vote_aggregator.go`](https://github.com/skip-mev/connect/blob/main/abci/strategies/aggregator/vote_aggregator.go) and [`abci/preblock/oracle/README.md`](https://github.com/skip-mev/connect/blob/main/abci/preblock/oracle/README.md) (archived; last pushed 13 Mar 2025, GitHub API, read 1 Jan 2027) | The combining function is passed in when the aggregator is built (by default a stake-weighted median); the rule that a pair needs 2/3+ of validators "can be replaced by the application"; each validator's prices are kept in the aggregator's memory (`GetPriceForValidator`), and only the aggregate is written to state, in `PreBlock`, from extensions injected in `PrepareProposal` |
| P-4 | Band, [data script](https://docs.bandchain.org/develop/custom-scripts/data-script/introduction), as WP33 read it (`../reuse/roundtrip/prior-art.md`, Band, read Fri 01 Jan 2027) | Reports enter as their own transactions and are combined by a rule the script's author declares per script, not fixed in the module; the reports are not kept in state beside the result |
| P-5 | Terra, Sei and Umee, as WP33 read them (same page) | A weighted median at the period's end; with too little support Umee's rate keeps its old value, as a fact no update touches keeps its last (C-P1.11) |
| P-6 | CometBFT v0.38.17, [`spec/abci/abci++_methods.md`](https://github.com/cometbft/cometbft/blob/v0.38.17/spec/abci/abci++_methods.md) | `FinalizeBlock` "MUST be deterministic"; a vote extension is seen only at the next height's `PrepareProposal` |

**What they teach.** A fusion is a declaration of its inputs beside a combining the author supplies (P-1, P-2, P-3, P-4). Its inputs are matched by the source's instant, not arrival (P-2). On a chain the combining runs in the replicated step from values carried in the block (P-3, P-6), and a value with too little support leaves the old one (P-3, P-5). None keeps the inputs beside the fused value in the state it keeps (P-1, P-3, P-4), which C-P1.9 and C-B5.34 require.

## 3. The options

| Option | What it is | Cost | Declared (C-P1.9) | Held apart (C-B5.34) | Provenance (G-F1) | Replay |
|---|---|---|---|---|---|---|
| (a) The opaque update (today) | the game's per-reading `observation` reads the other sensor's value from the state | none | no: nothing for assembly to check | only one variable per sensor | the last reading's | yes |
| (b) A declared fusion, run at each reading's index | the world model declares each fusion (its fact, the variable, the sensors, a combining); `FinalizeBlock` holds each reading under its sensor, then runs each fusion over that variable | a declaration of four fields, about forty lines of base, three assembly refusals; the combining must be pure | yes | yes | the fusion and each input | yes: readings and the combining's inputs are in the blocks |
| (c) A fusing sensor (P-1's shape) | a hookup outside computes the fused value and reports it as a derived kind with its inputs (C-P1.8) | a hookup per fusion, and the raw readings sent as well | no: the fusion is the hookup's, not the world model's | only if both are sent | the inputs (C-P1.8) | yes |
| (d) Vote extensions (P-3) | each validator's reading rides its precommit; the next block combines them | the one-validator bound leaves one voter; sensors are not validators; one height late | at best | no: no reading takes an index (C-B5.33) | no | yes |
| (e) In `PrepareProposal` (M5's clock item's shape) | the proposer computes the fused value and injects it; `ProcessProposal` checks it | the fusion runs twice; nothing outside the block is needed, so nothing gains | yes | yes | yes | yes |

(a) fails C-P1.9's declaration and G-F1. (c) suits a heavy fusion (a filter over many inputs) that a world model should not run, and it stays open to any game as a derived kind; it is not C-P1.9's fusion. (d) fails C-B5.33 and the bound. (e) is (b) with a second run and a check. A fusion at the batch's close, as P-5's period, is not needed: readings clear at their indices before the batch's requests (C-B1.16), so every request reads the same fused fact under (b).

**Chosen: (b).** It adopts the declaration's shape from P-1 and P-2 (inputs named, the combining the author's, matched by source instants) and P-3's pluggable combining with each source's value kept, and builds the rest: P-1 to P-3 are ROS and Go code, so adopting any of them would add a requirement to a core that has none (`dependencies = []`; C-B1.11, the interface adds nothing to the core), and none keeps the inputs beside the fused value.

## 4. The mitigation

**What the game declares.** In its world model's observation update, zero or more fusions, each naming the fact it writes, the variable, the sensors whose readings it reads (in an order), and its combining. Assembly refuses, naming it: a fusion whose fact is no declared kind of observation; a sensor not bound to the variable; two fusions writing one fact.

**How readings stay held apart.** Each reading is a signal at its own index (C-B1.16, C-B5.33), held in the state of play under (case, variable, sensor) with its value, source, procedure, source instant and index, replacing only its own sensor's earlier reading (C-B5.34). A guard names the reading it reads, (variable, sensor). A variable with one sensor and no fusion keeps today's update.

**Where the fusion runs.** In `FinalizeBlock`, at the reading's index, after the reading is held: each fusion over that variable is given the held readings of its bound sensors, in its declared order, an absent one left out. It gives a value, none, or cannot be determined. The change is recorded with the kind observation (C-P1.10) and touches only its fact (C-P1.11). The combining reads no clock and calls no hookup.

**G-F1, traded.** (i) The last reading's source and instant (today's `bearing`): wrong for a value read from two sensors. (ii) The fusion's name as the fact's source, and for each input its sensor, procedure, source instant and index, as a derived kind's value carries its inputs (C-P1.8). (iii) The newest input's instant alone: loses which sensors fed it. **Chosen (ii)**, proved. The contracts are silent on a fused fact's source; the sentence below fills that silence and goes to him.

> **Proposed text, for his review (R-15); not merged.** C-P1.9, after "naming the variable, the sensors whose readings it reads and the fact it writes": "A fused fact carries the fusion as its source and, for each reading it read, the sensor, the procedure, the source instant and the index; a guard that reads it reads these with it."

Until he rules, (ii) is the page's reading of C-B1.12's "carries its source and time".

**G-F2, traded.** (i) Fuse only once every named sensor has read (WP33's `app/readings.py`): a fact stays unwritten while a sensor is down. (ii) A quorum or a staleness span as fields of the declaration (P-3's 2/3): a form the base must interpret, and a span on the base's clock would have the observation update read that clock, which C-P1.9 does not give it. (iii) The combining is given the readings present with their source instants and decides: a value; none, so the fact keeps its last (C-P1.11, as P-5); or cannot be determined, so a guard reading the fact reads that (C-P2.6, C-K2.3). **Chosen (iii)**: no new field, and (i) and a staleness among the inputs (P-2's matching) are each a few lines of the game's, proved.

**G-F3, traded.** (i) The binding in the rig's memory, read by `CheckTx` and the fusion: a replay runs the early blocks under the later binding, so its facts and app hash differ from the first run's. (ii) The custodian's binding item enters the block, takes no index (it is none of C-B5.28's signals) and writes no fact; from its place on, no fusion reads the dropped sensor and entry refuses its readings as from an unbound source (C-B5.29); its held reading is kept for the record. (iii) A drop also deletes the held reading: the record loses a reading that was taken in. **Chosen (ii)**, proved with a replay. One reading goes to him for sight, with no text proposed: after a drop the fused fact keeps its value until the variable's next reading, since a fusion re-run at the drop would be a change of none of C-P1.10's kinds.

**How replay rebuilds it.** The readings and the binding items are in the blocks; the combining is the world model's at its recorded version (C-P1.6) and pure; the held readings, the facts with their inputs, and the binding are in the state the app hash covers. A fresh application given the stored blocks rebuilds all of them (section 5).

**What the base adds at phase 4 (`spec/` untouched now).** (1) A fusion in `Updates` (its fact, variable, sensors and combining) with the three refusals. (2) The reading's key gains the sensor, and `binding.observation` drops its two-sensors refusal (already planned: `sensor.md`, criterion 2) while keeping the refusal of a sensor claiming every variable beside another. (3) `bearing` holds each reading under its sensor, then runs each fusion over the variable, stamping the fused fact as G-F1 (ii). (4) A guard's read names (variable, sensor). (5) The fishery declares `stock` as a fusion of the two gauges, and `stock_sighted` names the two readings: F-5's smallest change. On the engine, the binding item is the custodian's machinery, beside M5's clock item.

**Contract change.** None for the mitigation: C-P1.9 and C-B5.34 already say all of (b). G-F1's sentence is proposed text for him; G-F3's point is for his sight.

## 5. The proof

Test first: five of the six tests were written and seen failing (no module) at 03:08, then `readings_app.py`; the sixth, on staleness, came with the combining's change from values to whole readings. The application extends WP33's `ReadingsApp` with no edit. The node is the cached CometBFT v0.38.17 on 127.0.0.1, one validator, started and stopped by its own PID (`compare.started`); every wait is on the node's state (a commit, or the replayed height).

```text
$ uv run --frozen --with grpcio-tools==1.86.1 --with grpcio==1.86.1 --with protobuf==7.37.1 \
    pytest notes/mission-3/research/mitigations/proofs/readings_test.py -v   (filtered to its result lines)
Fri Jan  1 03:12:54 EST 2027
notes/mission-3/research/mitigations/proofs/readings_test.py::test_assembly_refuses_a_fusion_naming_an_unbound_sensor_or_an_undeclared_fact PASSED [ 16%]
notes/mission-3/research/mitigations/proofs/readings_test.py::test_assembly_refuses_two_fusions_writing_one_fact PASSED [ 33%]
notes/mission-3/research/mitigations/proofs/readings_test.py::test_the_combining_reads_in_the_declared_order_whatever_the_arrival_order PASSED [ 50%]
notes/mission-3/research/mitigations/proofs/readings_test.py::test_a_fused_fact_carries_the_fusion_and_each_input_with_its_instant_and_index PASSED [ 66%]
notes/mission-3/research/mitigations/proofs/readings_test.py::test_the_game_s_combining_may_leave_out_a_stale_reading_by_the_source_instants PASSED [ 83%]
notes/mission-3/research/mitigations/proofs/readings_test.py::test_through_the_node_readings_stay_apart_a_dropped_sensor_is_not_read_and_a_replay_rebuilds PASSED [100%]
============================== 6 passed in 8.12s ===============================
```

The node test sends the sonar's and the trawl's readings of the stock and two readings of the depth: the stock is fused to 32.0, the depth, with no fusion, writes no fact. The custodian's item drops the trawl; a trawl reading is then refused at entry; the sonar's 40.0 fuses to 40.0 with one input (the sonar, source instant 6, index 4), while the trawl's 34.0 stays held. A fresh application on the same stored blocks rebuilds the held readings, the facts, the binding and the app hash.

**What the proof does not show.** The base's side: `spec/` has no fusion to compare with, so a coverage sequence on C-P1.9's fusion is a "cannot run" row until phase 4 builds (1) to (5). Then C4's or C6's sequence is the fishery with the fusion declared (the sonar, the trawl, a harvest whose guard reads both readings, a drop, a replay), compared line by line.

## 6. The clauses touched

Read, not edited: C-P1.9 and C-B5.34 (F-5); C-B1.5, C-B1.12, C-B1.16, C-P1.8 (G-F1, and the proposed sentence for C-P1.9); C-P1.10, C-P1.11, C-P2.6, C-K2.3 (G-F2); C-B1.9, C-B5.28, C-B5.29 (G-F3); C-B5.33 and C-P1.6 (indices and replay); C-B1.11 (why build). Proposed text: one sentence for C-P1.9, for his review (R-15).
