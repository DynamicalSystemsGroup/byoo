# E1a-G3: where a metric's input is read from

WP36's trade page for E1a-G3 (unit T1; `work-packages/WP36-scope-of-work.md`, D-4, G4, R-6), a question E1a's review raised, traded under the standing rule (`work-packages/MISSION-3-decisions.md`, Fri 01 Jan 2027, 02:22 (1)). Written on Fri 01 Jan 2027 from 07:29 (`TZ=America/New_York date`). No contract, `spec/` or `tests/` file is edited (R-7).

## 1. The gap and its evidence

`GameDeclaration.records` (`spec/logical/declarations.py:739`) asks the sensors, on every held case, for each variable a metric reads. It gets a variable only if some sensor claims it (`spec/logical/binding.py:81`, `sensor_of`). The observation update (`bearing`, `declarations.py:804`) then runs over the readings actually taken. So a fact the update writes from other variables appears only on a case where those variables were read, and that happens when a guard on that case reads them.

E1a's `depletion` reads `stock`. The fishery's gauges claim `stock_sonar` and `stock_trawl`, and its observation update, `gauged`, writes `stock` from either one. T1 resolved E1a's declaration (`256851e11`) in process, with no node: open the season, harvest 4 on the bay, then the assessment (trace, call 6).

| | Without a census gauge | With E1a's census gauge |
|---|---|---|
| call 0, `open_season` | admitted with a warning: the estimate is malformed, naming `depletion`, and the rule is inform only | admitted, Δ (0.0, 0.0) |
| call 1, `harvest` | admitted with the same warning; only the bay's `stock` was read, through the guard's gauges | admitted, Δ (0.0, 0.0) |
| call 2, the assessment | refused as malformed measure output, naming `depletion` | (0.0, 0.0), both within range |
| where `stock` came from on call 1 | bay: trawl; cove and shoal: not read | bay: **trawl**; cove and shoal: census |

With no census, the metric has a value only where a guard happened to run, and the assessment fails. With the census the metric is defined, but its source still depends on which guards ran. On the harvest's case, the update overwrote the census reading with the trawl's, because the guard asked for the gauges. That overwrite is an instance of F-5's defect (`notes/mission-3/research/reuse/roundtrip/findings.md`): the fishery's `gauged` lets either gauge's reading stand for the stock, where C-P1.9 says no sensor's reading takes another's place unless a fusion is declared.

**The design's intent.** A metric's inputs are bound to domain kinds (C-K3.3), and the base reads the state by these bindings (C-K3, "The base offers"). A reading enters the state of play only through the observation update (C-B1.12), and readings are fused only by a fusion the world model declares (C-P1.9). So a metric reads the fact as the state of play holds it, the same at every index whichever guards ran, and carrying its source and time (C-K3.7). No study makes a sensor per metric input a rule. S3 leaves the inputs to C-K3's binding to kinds, and neither S1 nor S8 mentions metrics. This is a gap where the spec lags its contract, not the design's intent, and it sits next to F-5.

## 2. The options

| Id | Option | Concretely |
|---|---|---|
| A | **Leave as is, with the declaration's rule recorded** | A game gives every metric input a sensor that claims it, as E1a's census does. The overwrite on the guarded case stays |
| B | **Read the fused fact** | With the declared fusion WP35 chose (`notes/mission-3/research/mitigations/readings.md`, option (b)), `records` asks, for a metric input a fusion writes, the fusion's sensors on every case the metric reads, so the metric reads the fused fact with its inputs (G-F1 (ii)) |
| C | **A sensor per metric input, required at load** | Binding refuses a metric input that no sensor claims, which turns A's rule into a check |

## 3. Criteria

| Id | Criterion | Trace | Weight |
|---|---|---|---|
| 1 | One value per fact at an index, whichever guards ran, for the assessment and the estimate alike | C-K3.6; C-P3.3; mission R-8 (the envelope checkable metric by metric) | 0.30 |
| 2 | Facts come from the observation update, fused only where declared | C-P1.9, C-B1.12 | 0.25 |
| 3 | The oracle gets each fact's source and time | C-K3.7; G-F1 | 0.15 |
| 4 | Cost, and reuse of what is already chosen | R-18; `readings.md`, phase 4 items | 0.15 |
| 5 | No change to a contract's meaning | R-15 | 0.15 |

## 4. Scores

| Criterion | A | B | C |
|---|---|---|---|
| 1 | 2: defined, but the guarded case reads another sensor (the table) | 5: the same fused fact on every case | 3: defined everywhere, with the overwrite still there |
| 2 | 2: leaves F-5's overwrite | 5: it is C-P1.9's fusion | 2: as A |
| 3 | 3: each reading carries its own source, but which one varies | 5: the fused fact carries the fusion and each input | 3: as A |
| 4 | 5: nothing to build | 4: one rule in `records`, on top of `readings.md`'s items (1) to (5) | 4: one check at binding |
| 5 | 5 | 5 | 3: C-K3.3 binds inputs to kinds, and a required sensor narrows what a game may declare, a new refusal |
| **Total** | **3.05** | **4.85** | **2.90** |

## 5. Robustness

Same method as `g3-as-if-update.md`, section 5 (seed 4, 20,000 draws each).

- B leads A by 1.80 and C by 1.95.
- Single-weight sweeps: only criterion 4 flips it, to A, above 0.697. Criterion 5 ties B with A only at 1.0.
- Random weights: B 98.0%, A 2.0%. Cell shifts: B 100%.

## 6. The pick

**Chosen: B, as a gap, not the design's intent.** A metric reads the fact the state of play holds, fused where the world model declares a fusion. It comes with WP35's M4 at phase 4, as one more item on `readings.md`'s list: "(6) a metric input that a declared fusion writes is read through that fusion's sensors on every case the metric reads, for the assessment and for each estimate."

**No recorded reading flips, and no contract text is proposed.** C-K3, C-P1.9 and C-B1.12 already say B. The evidence supports WP35's chosen option (b) for F-5 (`readings.md`, section 3) and adds the item above. That is reported to the PM as evidence on a past trade, with no rescore asked.

**At phase 3, in the closure.** E1a's census gauge stays, and its rule is recorded here as the declaration's stand-in: every metric input has a sensor that claims it. The depletion row reads stand-in, with two reasons: the census is not a fusion, and on the guarded case the trawl reading overwrites it (F-5). E1b can close the second reason by declaring `stock` as a fusion of the two gauges, as WP35's `proofs/readings_app.py` does through the node.

Clauses read, not edited: C-K3.3, C-K3.6, C-K3.7, C-P1.9, C-B1.12, C-P3.3.
