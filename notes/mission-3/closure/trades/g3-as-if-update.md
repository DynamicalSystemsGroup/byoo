# G-3 reopened: the estimate's as-if belief and the move update (E1a-G1)

WP36's trade page for E1a-G1 (unit T1; `work-packages/WP36-scope-of-work.md`, D-4, G4, R-6). It reopens a past reading under the standing rule (`work-packages/MISSION-3-decisions.md`, Fri 01 Jan 2027, 02:22 (2)). Written on Fri 01 Jan 2027 from 07:29 (`TZ=America/New_York date`). No contract, `spec/` or `tests/` file is edited (R-7). The unit's trace is `work-packages/WP36-T1-trace.md`.

## 1. The gap and its evidence

`spec/`'s estimate builds the as-if belief from the values an action's parameters declare, never from its move update (`spec/logical/oracles.py:153-154`, `questions_for`). The state check's posterior does apply the move update (`spec/logical/components.py:296`). And `spec/`'s own `GameDeclaration.writes` (`spec/logical/declarations.py:767`), which gives what actuation sends, is the parameter values overwritten by the move update's facts (C-P1.9). So the estimate judges a belief that actuation never produces.

**The recorded reading, G-3.** Mission 2 read the gap this way on purpose. The as-if belief takes "the values u declares for Wr(a, p), not the bound change δ", because δ is known only at actuation (`notes/mission-2/functional/spec.md:244`). The residual table puts it as a source of residual, "absent when the declared values are what is actuated" (`spec.md:913`). The records list it as a gap, G-3, with C-K3.6 relying on the as-if read (`notes/mission-2/architecture/math-spec.md:653`). `spec/functional/examples/game.py:204` carries it as a comment.

**What has changed.** G-3 was written on 26 Dec 2026 (`65a6f2dcd`, `2d3f86ed7`). C-P1.9's move update came later, with his ruling of 30 Dec 2026, 13:33 (1.1), and reached `spec/`'s posterior at `1fc997c68` (30 Dec, 16:14). The estimate was not revisited. Neither Mission 2 spec names the move update. δ in G-3 is the system of record's change at actuation (`spec.md:105`). A move update is different: it is the world model's declared change, which the posterior computes before actuation. For an action whose writes come from its update, the parameters declare no value, so G-3's condition fails for every such move.

**In process** (a scratch script over E1a's declaration, branch `WP36-E1a` at `256851e11`; trace, calls 3 and 4):

| Move, on the shoal | `spec/`'s estimate Δ | Δ through the move update | `stock_guard` (directional) | `recovery` (fourth form, bound -1.0) |
|---|---|---|---|---|
| harvest 45, from stock 60, catch 0, quota 30 | (0.0, 0.0) | (15.0, 5.0) | admitted; refused through the update | refused both ways |
| harvest 45, from E1a's start (25, 0, 5) | (0.0, 0.0) | (40.0, 20.0) | admitted; refused through the update | refused both ways |
| restock 10, from stock 15 | (0.0, 0.0) | (0.0, -5.0) | admitted both ways | refused; admitted through the update |

So under G-3, elementwise and directional rules admit every update move, and a fourth-form rule refuses every one, since a change of zero is refused under that form (C-P3.5). The clause is C-K3.6, and the consequence lands in C-K4.7 (a move admitted only if each rule holds) and C-B5.35 (the fourth form judged again). No example under `tests/` binds a rule to an action that names a move update, and the fishery's harvest has no rule, so WP33's fixed sequence does not reach the gap.

## 2. The options

| Id | Option | Available |
|---|---|---|
| A | **Leave as is (G-3).** The as-if belief takes the parameter-declared values and τ_a | since Mission 2 |
| B | **Ask the system of record.** The adapter returns the state as if the write had landed (LB12's "read as if an action had landed", which has no adapter side: `notes/mission-2/architecture/contracts/bindings.md:25`, `:221`) | never built |
| C | **Refuse the pairing.** Assembly refuses an elementwise, directional or fourth-form rule bound to an action that names a move update; only inform only may bind it | a new refusal |
| D | **The values actuation writes.** The as-if belief takes `GameDeclaration.writes`: the parameter values, overwritten by the move update over the state of play (C-P1.9), with τ_a applied. This is E1a's `after` | since 30 Dec 2026, 13:33 |

## 3. Criteria

Mission 2 traded nothing here. G-3 is a reading in a list of gaps, and no table or scores were kept. The criteria below are reconstructed from its grounds (`spec.md:244`, `:913`; `math-spec.md:653`; Proposition 7's exactness premise), and criterion 3 adds the rules as they stand now. The weights are this page's, applied to both tables.

| Id | Criterion | Trace | Weight |
|---|---|---|---|
| 1 | Fidelity: the estimated change is the change the move makes when actuated as declared | C-K3.6; Proposition 7 (`spec.md`, the residual); C-B5.10 | 0.30 |
| 2 | Known before actuation, from the base's inputs only, and the same on replay | C-K3.5, C-K3.6; C-P1.9; N-3 (WP32's engine call) | 0.20 |
| 3 | The rules keep their meaning: a rise is refused and a fall admitted, and the fourth form refuses only a change short of its bound | C-P3.5, C-K4.7, C-B5.35 | 0.20 |
| 4 | One computation: what a move does is computed once, with no second source | mission R-12; C-P2.6 | 0.15 |
| 5 | No change to a contract's meaning | R-15 | 0.15 |

## 4. Scores

**The old table, as of 26 Dec 2026, reconstructed.** D did not exist, and a write's values came from its parameters, so A was exact under its own premise.

| Criterion | A | B | C |
|---|---|---|---|
| 1 | 4: exact when the declared values are what is actuated, which then held for every write | 5: the system of record's own answer | 2: no estimate for such a write |
| 2 | 5 | 1: a read of the system of record per estimate, with no adapter side | 5 |
| 3 | 4: three forms, each meaningful on declared values | 5 | 2: such writes go unjudged |
| 4 | 5: nothing else computed the move's change | 1: a second source, outside | 4 |
| 5 | 5: the contracts are silent | 1: C-B1 gains an operation | 2: a new refusal in C-K4.3 |
| **Total** | **4.50** | **3.00** | **2.90** |

**The new table, rescored on today's evidence.**

| Criterion | A | B | C | D |
|---|---|---|---|---|
| 1 | 2: Δ is zero for every update move (section 1) | 5: the system of record's own answer, as in the old table | 2: no estimate for such a write | 4: exact when the world keeps to the declared update, the residual's existing "world model's dynamics" row |
| 2 | 5 | 1 | 5 | 5: the update is pure over the state, the parameters and the time (C-P1.9), so it runs in process and in `FinalizeBlock` alike |
| 3 | 1: the directional form admits every update move, and the fourth refuses every one | 5 | 2: harvest and restock lose their rules | 5: the table in section 1 |
| 4 | 3: the state check and the estimate hold two beliefs about one move | 1 | 4 | 5: it reuses `writes`, which actuation already uses |
| 5 | 5 | 1 | 2 | 4: no clause's meaning changes, but it fills C-K3.6's silence, which Mission 2 read the other way (section 6) |
| **Total** | **3.00** | **3.00** | **2.90** | **4.55** |

## 5. Robustness

Method, as the design record's studies use it (`notes/mission-3/design/trade-studies/metrics.md`, Robustness): single-weight sweeps in steps of 0.001, the other weights rescaled in proportion; 20,000 random weightings, each `random.Random(4).expovariate(1.0)` per criterion, normalised; 20,000 draws shifting every cell by -1, 0 or +1, clipped to 1 to 5, at the base weights; a tie shares the draw. The script ran in scratch and is not kept.

- **Old table.** A leads by 1.50. It flips to B only if criterion 1's weight rises above 0.721 or criterion 3's above 0.681. Random weights: A 97.5%, B 2.5%. Cell shifts: A 100%.
- **New table.** D leads A and B by 1.55. D gives way only when criterion 5's weight rises above 0.667 (to A), or criterion 1's above 0.726 (to B); criteria 2 and 3 tie it only at 1.0. Random weights: D 96.8%, A 2.3%, B 0.9%. Cell shifts: D 100%.

## 6. The pick, and the flip for the packet

**Chosen: D.** The as-if belief takes the values actuation writes, so the estimate judges the move the rules are about. It adds no computation, because `writes` already exists and E1a's `after` is D. A game whose writes take their values from the parameters, with no move update, gets the same estimate as today.

**This flips G-3's recorded reading**, so it goes to the packet. His ruling 1.1 took away G-3's premise for every action that names a move update. The old table is kept above as the record. Under D, the residual table's as-if row (`spec.md:913`) reads: "absent when the world keeps to the declared writes and move update". That row becomes one case of the row above it, the world model's dynamics.

**Proposed text, for his review (R-15); not merged.** The contracts do not say what the as-if state holds, and Mission 2 filled that silence one way. This sentence fills it the other way. C-K3.6, after its first sentence: "**The state as if the action had been actuated holds the values its actuation would write: those its parameters declare, overwritten by its move update applied to the state of play (C-P1.9), with the case moved as the action moves it; where a fact its move update reads is unknown, the update is not called and each fact it writes is unknown (C-P2.6).**" Test form, added: "**An action whose writes come from its move update: the oracle receives the state with the update applied; a directional rule refuses a move whose update raises the weighted metrics, and a fourth-form rule admits one whose update lowers them past its bound.**"

**For phase 4 (`spec/` untouched now).** `questions_for` builds the as-if values from `GameDeclaration.writes` over the case's prior state, at the move's time, as the posterior does. The comment at `game.py:204` and the two Mission 2 lines are superseded once he rules.

**Past trades touched.** S3's criterion 4 is rescored (`metrics.md`): M1's cell of 4 gains a third ground for "not yet in `spec/`", that the as-if state ignores the move update (E1a-G1). M2's cell reads "the same", so the two fall together, and the totals' order, the sweeps and the recommendation are unchanged. Reported under 02:22 (2). WP35's M6 (`notes/mission-3/research/mitigations/fourth-form.md`) judges again on a re-estimate. Its proof works out the cut's change from the state inside its own application, as D would, and never goes through `spec/`'s estimate, so it is untouched. Its phase 4 item 1 needs D wherever a fourth-form rule binds an update move.

Clauses read, not edited: C-K3.5, C-K3.6, C-P1.9, C-P2.6, C-P3.5, C-K4.7, C-B5.10, C-B5.35.
