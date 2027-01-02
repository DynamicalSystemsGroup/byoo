# E1a-G2: refusals at assembly that `spec/` does not make

WP36's trade page for E1a-G2 (unit T1; `work-packages/WP36-scope-of-work.md`, D-4, G4, R-6). It trades a new gap under the standing rule (`work-packages/MISSION-3-decisions.md`, Fri 01 Jan 2027, 02:22 (1)). Written on Fri 01 Jan 2027 from 07:29 (`TZ=America/New_York date`). No contract, `spec/` or `tests/` file is edited (R-7).

## 1. The gap and its evidence

Five clauses say a malformed declaration is refused at assembly, and name what the refusal names. `spec/`'s `GameDeclaration`, `Metrics` and `Rule` assemble each of these with no refusal:

| Malformed declaration | Clause | What the clause refuses |
|---|---|---|
| a condition reading an undeclared kind (`tide`) | C-K2.3 | "naming an undeclared kind" |
| a condition reading a role name (`warden`) | C-K2.1 | a role named in a coupling entry |
| a condition reading nothing | C-K2.3 | "a condition with none" |
| a metric bound to an undeclared kind | C-K3.3 | "a binding to an undeclared kind" |
| two metrics with one name | C-P3.3 | "a duplicate name" |
| a directional weighting of three over two metrics | C-P3.5 | "a rule that names an absent metric" |

The evidence is E1a's `test_gap_e1a_g2_spec_assembles_malformed_conditions_metrics_and_weightings` (six cases, in `notes/mission-3/closure/fishery/tests/test_declaration.py` on branch `WP36-E1a` at `256851e11`). T1's scratch script built the same six and got six assemblies (trace, call 5). No test under `tests/contract_examples/` checks any of these refusals. Where `spec/` does check at assembly, the check sits in `__post_init__`: `Metric` refuses a missing range (C-P3.3), `Rule` a form it does not build (C-K4.3), and `GameDeclaration` checks updates, plays and couplings (`spec/logical/declarations.py:442`).

**Whether it is recorded.** Not as such. The design record's findings hold two neighbours, both treated as phase 4 inputs where the spec lags complete contract text (`notes/mission-3/design/README.md`, Findings). S1 F2 says `GameDeclaration` lacks the kinds of fact, and without a list of kinds, "undeclared kind" (C-K2.3, C-K3.3) cannot be checked. S2 F2 (c) says it has none of the assembly refusals of C-P2.1, C-P2.2 and C-P2.10. A metric's missing range (research F6) is already refused, as S3 records. None of the studies, WP33's findings (`notes/mission-3/research/reuse/roundtrip/findings.md`) or WP35's coverage names these five clauses. WP35's coverage reads every assembly refusal as "cannot run: refused at assembly, which no call reaches" (for example `notes/mission-3/research/reuse/roundtrip/coverage/matrix-c2.md`, C-P6.2 to C-P6.8).

## 2. The options

| Id | Option | Concretely |
|---|---|---|
| A | **Leave as is** | The clauses stay a game's duty with nothing checking them; E1a's declaration meets them and its test pins the gap |
| B | **`spec/`'s assembly** | `__post_init__` refuses each case, naming the part: `Metrics` checks unique names; `GameDeclaration` checks a rule's weighting length against the metrics, conditions against the roles and the declared kinds, and metric inputs against the declared kinds. The kinds come with S1 F2's list at phase 4 |
| C | **The engine's application at load** | The application over the node refuses a malformed declaration when it loads the game, before the first block (InitChain), as the closure's own code can today |
| D | **A separate validator** | A function the custodian's tooling runs on a declaration before it is bound, outside assembly |

## 3. Criteria

| Id | Criterion | Trace | Weight |
|---|---|---|---|
| 1 | Refused at assembly, always, naming the part the clause names | C-K2.1, C-K2.3, C-K3.3, C-P3.3, C-P3.5 (each test form) | 0.30 |
| 2 | In one place, so every runner gets it (in process, the node, a replay) | mission R-12; WP32's engine call (the application drives the base) | 0.25 |
| 3 | Cost and what it waits on | WP36 R-7 (`spec/` untouched now); S1 F2 | 0.15 |
| 4 | Assembly kept apart from run time: nothing checked again per call, and replay unchanged | C-B5.6; N-3 | 0.10 |
| 5 | No change to a contract's meaning | R-15 | 0.20 |

## 4. Scores

| Criterion | A | B | C | D |
|---|---|---|---|---|
| 1 | 1: nothing refuses | 5: beside the checks `spec/` already makes | 3: refused on the node only; in process the same declaration assembles | 2: refused only if someone runs it |
| 2 | 1: nowhere | 5: the base, which every runner imports | 2: a second copy per engine | 3: one function, but each caller must remember to run it |
| 3 | 5: none | 3: about five checks; two of them wait on S1 F2's kinds | 4: can be written now, in the closure | 4: can be written now |
| 4 | 5 | 5 | 4: at load, but a refusal there stops the node instead of naming the part at assembly | 5 |
| 5 | 5 | 5: the clauses already say "refused" | 5 | 4: an optional check makes "refused" read as advice |
| **Total** | **2.80** | **4.70** | **3.40** | **3.25** |

## 5. Robustness

Same method as `g3-as-if-update.md`, section 5 (seed 4, 20,000 draws each).

- B leads C by 1.30, D by 1.45 and A by 1.90.
- Single-weight sweeps: only criterion 3 flips it below 1.0, to A, above 0.565. That is a weighting where cost outweighs everything else together. Criteria 4 and 5 tie B with A only at 1.0.
- Random weights: B 89.1%, A 10.9%. Cell shifts: B 99.2%, C 0.5%, D 0.3%.

## 6. The pick

**Chosen: B, built at phase 4 with S1 F2's list of kinds.** The checks belong beside the assembly checks `spec/` already makes, where every runner meets them. The checks on unique names and weighting length need nothing else. The two on undeclared kinds come with the kinds S1 F2 adds, since without a declared list "undeclared" has no meaning. A role named in a condition can be checked against `Roles` now.

**No recorded reading flips.** This follows the design record's handling of S1 F2 and S2 F2 (c): the spec lags complete contract text. No contract's meaning changes, and no text is proposed.

**For the index, for the PM at the merge.** One finding row, worded like its neighbours: "E1a-G2: `GameDeclaration` refuses no condition over an undeclared kind, a role or nothing (C-K2.1, C-K2.3), no metric over an undeclared kind (C-K3.3), no duplicate metric name (C-P3.3) and no weighting of the wrong length (C-P3.5) (the spec lags its contract); a phase 4 input, with S1 F2."

**At phase 3, in the closure.** The rows for these clauses read stand-in. E1a's declaration meets each clause, its test pins the gap, and its `check_rules` refuses a rule naming an absent metric among the closure's own rules. E1b's application may run the same checks when it loads the game (C, as a stand-in named as one), but that is not the pick.

Clauses read, not edited: C-K2.1, C-K2.3, C-K3.3, C-P3.3, C-P3.5, C-K4.3, C-B5.6.
