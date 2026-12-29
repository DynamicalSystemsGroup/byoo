# PD-10: Re-check clock-reading guards at actuation; inform-only estimate reads leave the stale test

**No sprint, by design.** PD-10 is a logical-level derivation, not a choice among imports: P-1 and P-2 name two remedies each (boundaries.md section 7), the choice follows from Proposition 3 and the criteria in the comparison table below (serial verdict, new declarations, thin code, new reads at actuation), and nothing is imported, so no scored sprint is held. The table is the comparison.

**Call.** Two changes to actuate and to the permissible decision, written in the core (thin code), neither an import, no new declaration for the game.

- **Permissible-decision data (proposed logical-level addition, D-8).** A permissible decision gains the names of its clock-reading guards and the observed values those guards read (their `K_phi` values: the clock read and the records beside it, such as `deadline`). Today a permissible decision holds token counts, positions and an index only (`functional/base.py`, `Permissible`), and actuate's ports are `decision`, `held` and `disturbance` alone (WB-3, W-33, W-37), so the re-check below can run only from what the permissible decision carries: no new wire. The fresh clock read is actuate dereferencing the bound clock sensor, which the World handle of the systems of record allows (boundaries row 10: `observation` and `actuate` dereference it, rule 7), so actuate gains no port; that reading of row 10 is a D-8 revision (item 7), and `test_w3_actuate_is_reached_by_a_decision_from_decide_alone` still holds. Effect: the permissible decision's PD-3 hash covers these fields (a canonical-tree addition, a new key; entries that carry no clock guard are unchanged), and the PD-4 decision line carries them in `data`, so the log shows which clock read an actuation was judged on.
- **P-1: re-check at actuation.** At actuation, before the stale test answers, byoo's actuate wrapper reads the clock once more through the deployment's own bound clock sensor and re-evaluates those guards on the belief rebuilt from the permissible decision's values with only the clock variable replaced by the fresh read. Any change in the guard's kind answers `stale`: true to false or the reverse, either to undetermined (`state_check` refuses any undetermined guard), and a SHOULD or SHOULD NOT guard whose warning appears or disappears. An unchanged kind actuates. A clock that cannot be read at actuation answers `cannot be determined`, as actuate does for a source it cannot reach (`binding.py`, actuate's disposition answer): the guard's kind is then unknown, and a serial check would refuse an undetermined guard, so the permissible decision must not actuate. A guard that is readable but comes out undetermined from the fresh read is a change of kind and answers `stale`. The clock stays outside the token test; byoo holds no clock: the read is the sensor's, from the source the world model and rules inject.
- **P-2: inform-only estimate reads leave the stale test, not the permissible decision.** The estimate's reads stay in the permissible decision, so the log can name them (and name the ones that moved); the stale test compares the reads a check decides on (as now) and leaves out those an inform-only estimate alone took. A record read by both a guard and the estimate is compared. A rule that refuses on the estimate (directional, gated) keeps its reads in the compared set. The condition for leaving a read out is two-part: the rule is inform-only, *and* the measure's success does not depend on the read value. The second part holds for a total measure. It fails where the measure is partial: `rule_check` returns a malformed measure output, or cannot be determined, as the verdict even for an inform-only rule (components.py, C-B5.10), so a record gone at actuation could let the write actuate where a serial check refuses. So a read stays in the compared set when its record is missing or unobserved at actuation; only a changed, present value is tolerated.

**Why.** Exact for guards, and for the estimate where it cannot change the verdict.

- P-1: the permissible decision is wrong at actuation exactly when a guard's kind has changed, and a re-evaluation answers that, which a staleness bound cannot (a 5 s bound lets the 119 s permissible decision actuate at 124 s, past a 120 s deadline). It makes a clock-guarded actuation agree with the serial check, so Proposition 3 holds for it. `MUST check_up_due`, safe the monotone way, re-evaluates to the same kind and actuates. The cost is one clock read and one condition call per clock-guarded actuation. Not covered: a directional rule whose estimate reads the clock still escapes, since the actuator excludes every clock-claimed variable from the token test; the re-check names guards only. No game declares one; if one does, its estimate's clock read needs the same re-check (reopens, below).
- P-2: an inform-only estimate's value informs the crew and changes no verdict when the measure succeeds (boundaries.md section 7, P-2; tuning.py). The forecast shown may then be from reads the actuation no longer matches: an expectation, not an outcome (spec 4.10). The acceptable-range option is rejected on other grounds than values in the permissible decision (the permissible decision now carries values for the clock guards anyway): it needs a declared acceptable range per variable, it still livelocks once drift per resolution exceeds it, and it loosens the test for records a guard decided on.

**Residual, stated.** Between the re-check and the adapter's write the clock still runs: the window shrinks to the adapter's latency, not to zero, since the systems of record add no atomicity (spec 4.9, C-B5.15). A declared staleness bound on clock reads can narrow it and is left open. No universal clock is assumed: the re-read uses the deployment's bound sensor, the one observation read; a different clock at the adapter's system of record is for the world model and rules to declare.

**Losing options.**

- *A staleness bound on clock reads* (P-1's second remedy): the permissible decision carries the instant of its read and actuate refuses beyond a declared maximum age. Approximate (it bounds the gap, it does not give the serial verdict), and it needs a declaration per clock-guarded game, with a choice of bound the game cannot get right for both a 120 s deadline and a day's check-up.
- *A staleness acceptable range for continuous variables* (P-2's first remedy): stale only if a read value moved by more than a declared acceptable range. Needs the values of every continuous read in the permissible decision and an acceptable range per variable; for a drifting record it still livelocks once drift per resolution exceeds it; it loosens the test for records a guard decided on.
- *A full re-run of every check at actuation* (the stale test replaced by re-evaluation): exact for all reads, but actuate would need a whole observation at actuation; far beyond what P-1 and P-2 need.

| Criterion | Re-check + estimate outside | Staleness bound + acceptable range | Full re-run |
|---|---|---|---|
| Matches the serial verdict (Prop. 3) | yes, for clock guards; inform-only where the measure succeeds | approximate | yes |
| New declarations by the game | none | a bound and an acceptable range | none |
| Thin code in the core | about 65 lines | about 80 lines | large |
| New read at actuation | one clock read | one clock read | the whole observation |
| Livelock under drift removed | yes, for inform-only | only inside the acceptable range | yes |

**What reopens it.** A directional rule whose estimate reads a clock (the re-check covers guards only). A game whose guard reads a drifting continuous variable (not a clock, not an inform-only estimate) and is livelocked under drift: then a declared acceptable range, on that variable, is the remedy for it (and a PROPOSED REVISION below grows). An adapter whose write latency makes the clock residual matter: then add the declared bound on clock reads. A rule kind added whose estimate decides the verdict in another way than directional: its reads go in the first set.

**Proposed revision for D-8** (not an edit; the logical records and `spec/logical` stay as they are until D-8 decides).

1. `notes/mission-2/functional/spec.md` section 4.9, DEP-11: an inform-only estimate's reads stay in the permissible decision but leave the stale test, where the measure succeeds on whatever it reads. Proposition 3's premise "conditional on every token ... its checks and estimate read" becomes "its checks, and the estimate where the rule decides on it or the measure's success depends on it".
2. Proposition 3's premise "no check reads an observation's time or source" gains: a check that reads a clock variable is re-evaluated at actuation on the fresh read.
3. The permissible decision gains the clock-reading guards' names and the values they read (`functional/base.py` Permissible; `state_check` in `logical/components.py`); effect on the PD-3 hash and the PD-4 line as in the Call.
4. Consequences of P-2 the logical records do not yet list: (a) the decision event logs the estimate as justification (spec section 4, CON-20); with its reads outside the test the log can record an estimate from reads the actuation no longer matches, which the log names from the permissible decision's reads; the metric-estimate residual (Proposition 7a, section 6.6) gains this source. (b) The coverage of declared writes (spec 1.4, "the stale test covers them only where a check of the action read them") was given incidentally by an inform-only action's estimate reads and shrinks to what checks read; revise spec 4.9, 4.10, Proposition 7 and section 6.6.
5. `placement.md` section 4 and `boundaries.md` section 7, P-1 and P-2: the exception is closed by this record; row 8 of the physical-level list is struck.
6. The emulated world's `Actuator._stale` / `actuate` (`tests/support/world.py`, test support that writes out spec 4.2's actuate for the tests) and the permissible decision's data: the test support follows, and the tests in `tests/physical/test_physical_staleness_limits.py` become logical tests.
7. Boundaries row 10 stated for the clock: actuate's one read of the bound clock sensor, at actuation, is the dereference row 10 allows; no wire is added.

**Traces.**

- logical: LR-42
- logical: LR-43
- handed-on: P-1
- handed-on: P-2

**Dependency effect.** Core runtime: none. Extras: none. Test groups: none; the contract tests are `tests/physical/test_physical_staleness_limits.py` (current limits pass; the remedy's contract tests are `xfail(strict=True)` until phase 4 builds this, and then flip).

**Code estimate.** About 65 lines of thin code in the core (estimated, not measured, R-O; baseline: `scripts/count_core.py` counts 15,029 lines in `src/byoo` today against the limit of 14,998, so these 65 are counted toward an already exceeded cap, as R-K states, and none is in an extra): the permissible decision's added data, built at decide (about 15), the guards' re-check at actuation (about 35: rebuild the belief from the permissible decision's values, read the sensor, call each condition, compare kinds, warnings included) and the compared/uncompared split of a permissible decision's reads with the missing-record rule (about 15). No import does the job: the stale test and the conditions are byoo's own, and the clock is the deployment's sensor.

```yaml
decision: PD-10
status: proposed
core_runtime_deps_added: []
thin_code_lines: 65
serves: [LR-42, LR-43, P-1, P-2]
```
