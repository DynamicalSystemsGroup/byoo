# PD-10: Re-check clock-reading guards at landing; inform-only estimate reads leave the stale test

**No sprint, by design.** PD-10 is a logical-level derivation, not a choice among imports: P-1 and P-2 name two remedies each (boundaries.md section 7), the choice follows from Proposition 3 and the criteria in the comparison table below (serial verdict, new declarations, thin code, new reads at landing), and nothing is imported, so no scored sprint is held. The table is the comparison.

**Call.** Two changes to land and to the permit, written in the core (thin code), neither an import, no new declaration for the class.

- **Permit data (proposed logical-level addition, D-8).** A permit gains the names of its clock-reading guards and the observed values those guards read (their `K_phi` values: the clock read and the records beside it, such as `deadline`). Today a permit holds token counts, positions and an index only (`functional/base.py`, `Permit`), and land's ports are `decision`, `held` and `disturbance` alone (WB-3, W-33, W-37), so the re-check below can run only from what the permit carries: no new wire. The fresh clock read is land dereferencing the bound clock sensor, which the systems' World handle allows (boundaries row 10: `observation` and `land` dereference it, rule 7), so land gains no port; that reading of row 10 is a D-8 revision (item 7), and `test_w3_actuate_is_reached_by_a_decision_from_decide_alone` still holds. Effect: the permit's PD-3 hash covers these fields (a canonical-tree addition, a new key; entries that carry no clock guard are unchanged), and the PD-4 decision line carries them in `data`, so the log shows which clock read a landing was judged on.
- **P-1: re-check at landing.** At landing, before the stale test answers, byoo's land wrapper reads the clock once more through the instance's own bound clock sensor and re-evaluates those guards on the belief rebuilt from the permit's values with only the clock variable replaced by the fresh read. Any change in the guard's kind answers `stale`: true to false or the reverse, either to undetermined (`state_check` refuses any undetermined guard), and a SHOULD or SHOULD NOT guard whose warning appears or disappears. An unchanged kind lands. A clock that cannot be read at landing answers `cannot be determined`, as land does for a source it cannot reach (`binding.py`, land's disposition answer): the guard's kind is then unknown, and a serial check would refuse an undetermined guard, so the permit must not land. A guard that is readable but comes out undetermined from the fresh read is a change of kind and answers `stale`. The clock stays outside the token test; byoo holds no clock: the read is the sensor's, from the source the ontologies inject.
- **P-2: inform-only estimate reads leave the stale test, not the permit.** The estimate's reads stay in the permit, so the log can name them (and name the ones that moved); the stale test compares the reads a check decides on (as now) and leaves out those an inform-only estimate alone took. A record read by both a guard and the estimate is compared. A rule that refuses on the estimate (directional, gated) keeps its reads in the compared set. The condition for leaving a read out is two-part: the rule is inform-only, *and* the oracle's success does not depend on the read value. The second part holds for a total oracle. It fails where the oracle is partial: `rule_check` returns a malformed oracle output, or cannot be determined, as the verdict even for an inform-only rule (components.py, C-B5.10), so a record gone at landing could let the write land where a serial check refuses. So a read stays in the compared set when its record is missing or unobserved at landing; only a changed, present value is tolerated.

**Why.** Exact for guards, and for the estimate where it cannot change the verdict.

- P-1: the permit is wrong at landing exactly when a guard's kind has changed, and a re-evaluation answers that, which a staleness bound cannot (a 5 s bound lets the 119 s permit land at 124 s, past a 120 s deadline). It makes a clock-guarded landing agree with the serial check, so Proposition 3 holds for it. `MUST check_up_due`, safe the monotone way, re-evaluates to the same kind and lands. The cost is one clock read and one condition call per clock-guarded landing. Not covered: a directional rule whose estimate reads the clock still escapes, since the actuator excludes every clock-claimed variable from the token test; the re-check names guards only. No class declares one; if one does, its estimate's clock read needs the same re-check (reopens, below).
- P-2: an inform-only estimate's value informs the crew and changes no verdict when the oracle succeeds (boundaries.md section 7, P-2; tuning.py). The forecast shown may then be from reads the landing no longer matches: an expectation, not an outcome (spec 4.10). The tolerance option is rejected on other grounds than values in the permit (the permit now carries values for the clock guards anyway): it needs a declared tolerance per variable, it still livelocks once drift per step exceeds it, and it loosens the test for records a guard decided on.

**Residual, stated.** Between the re-check and the adapter's write the clock still runs: the window shrinks to the adapter's latency, not to zero, since the systems add no atomicity (spec 4.9, C-B5.15). A declared staleness bound on clock reads can narrow it and is left open. No universal clock is assumed: the re-read uses the instance's bound sensor, the one observe read; a different clock at the adapter's system is the ontologies' to declare.

**Losing options.**

- *A staleness bound on clock reads* (P-1's second remedy): the permit carries the instant of its read and land refuses beyond a declared maximum age. Approximate (it bounds the gap, it does not give the serial verdict), and it needs a declaration per clock-guarded class, with a choice of bound the class cannot get right for both a 120 s deadline and a day's check-up.
- *A staleness tolerance for continuous variables* (P-2's first remedy): stale only if a read value moved by more than a declared tolerance. Needs the values of every continuous read in the permit and a tolerance per variable; for a drifting record it still livelocks once drift per step exceeds it; it loosens the test for records a guard decided on.
- *A full re-run of every check at landing* (the stale test replaced by re-evaluation): exact for all reads, but land would need a whole observe at landing; far beyond what P-1 and P-2 need.

| Criterion | Re-check + estimate outside | Staleness bound + tolerance | Full re-run |
|---|---|---|---|
| Matches the serial verdict (Prop. 3) | yes, for clock guards; inform-only where the oracle succeeds | approximate | yes |
| New declarations by the class | none | a bound and a tolerance | none |
| Thin code in the core | about 65 lines | about 80 lines | large |
| New read at landing | one clock read | one clock read | the whole observation |
| Livelock under drift removed | yes, for inform-only | only below the tolerance | yes |

**What reopens it.** A directional rule whose estimate reads a clock (the re-check covers guards only). A class whose guard reads a drifting continuous variable (not a clock, not an inform-only estimate) and is livelocked under drift: then a declared tolerance, on that variable, is the remedy for it (and a PROPOSED REVISION below grows). An adapter whose write latency makes the clock residual matter: then add the declared bound on clock reads. A rule kind added whose estimate decides the verdict in another way than directional: its reads go in the first set.

**Proposed revision for D-8** (not an edit; the logical records and `spec/logical` stay as they are until D-8 decides).

1. `notes/mission-2/functional/spec.md` section 4.9, DEP-11: an inform-only estimate's reads stay in the permit but leave the stale test, where the oracle succeeds on whatever it reads. Proposition 3's premise "conditional on every token ... its checks and estimate read" becomes "its checks, and the estimate where the rule decides on it or the oracle's success depends on it".
2. Proposition 3's premise "no check reads an observation's time or source" gains: a check that reads a clock variable is re-evaluated at landing on the fresh read.
3. The permit gains the clock-reading guards' names and the values they read (`functional/base.py` Permit; `state_check` in `logical/components.py`); effect on the PD-3 hash and the PD-4 line as in the Call.
4. Consequences of P-2 the logical records do not yet list: (a) the decision event logs the estimate as justification (spec section 4, CON-20); with its reads outside the test the log can record an estimate from reads the landing no longer matches, which the log names from the permit's reads; the loss-estimate residual (Proposition 7a, section 6.6) gains this source. (b) The effect's coverage (spec 1.4, "the stale test covers them only where a check of the action read them") was given incidentally by an inform-only action's estimate reads and shrinks to what checks read; revise spec 4.9, 4.10, Proposition 7 and section 6.6.
5. `placement.md` section 4 and `boundaries.md` section 7, P-1 and P-2: the exception is closed by this record; row 8 of the physical-level list is struck.
6. The emulated world's `Actuator._stale` / `land` (`tests/support/world.py`, test support that writes out spec 4.2's land for the tests) and the permit's data: the test support follows, and the tests in `tests/physical/test_physical_staleness_limits.py` become logical tests.
7. Boundaries row 10 stated for the clock: land's one read of the bound clock sensor, at landing, is the dereference row 10 allows; no wire is added.

**Traces.**

- logical: LR-42
- logical: LR-43
- handed-on: P-1
- handed-on: P-2

**Dependency effect.** Core runtime: none. Extras: none. Test groups: none; the contract tests are `tests/physical/test_physical_staleness_limits.py` (current limits pass; the remedy's contract tests are `xfail(strict=True)` until phase 4 builds this, and then flip).

**Code estimate.** About 65 lines of thin code in the core (estimated, not measured, R-O; baseline: `scripts/count_core.py` counts 15,029 lines in `src/byoo` today against the limit of 14,998, so these 65 are counted toward an already exceeded cap, as R-K states, and none is in an extra): the permit's added data, built at decide (about 15), the guards' re-check at landing (about 35: rebuild the belief from the permit's values, read the sensor, call each condition, compare kinds, warnings included) and the compared/uncompared split of a permit's reads with the missing-record rule (about 15). No import does the job: the stale test and the conditions are byoo's own, and the clock is the instance's sensor.

```yaml
decision: PD-10
status: proposed
core_runtime_deps_added: []
thin_code_lines: 65
serves: [LR-42, LR-43, P-1, P-2]
```
