# WP19: the carve list

CARVE IN PROGRESS

What WP19 carves out of the specification and its tests, where each part was, what it became and the commit that did it, and which test ids go, move or are added. Scope: `WP19-scope-of-work.md` (D-1). Skeleton written by unit C0a on Sun 27 Dec 2026, 19:31 (New York); unit C0b filled the inventory sections (records, retired names, cross-imports, the one bind, the requirements, the hand-off) on Sun 27 Dec 2026, 20:07 (New York); unit C1 wrote the note of the one bind, the rows of its carve and the correction of four class rows on Sun 27 Dec 2026, 20:41 (New York); unit C2a wrote the rows of the emulated world's, the faults' and `Key`'s move on Sun 27 Dec 2026, 21:04 (New York); and units C2b to C6 add the rows of their carves. The list holds no row for a carve that has not happened.

Reference commit Q: `aa7fbbf82ba81202be643bfc1ff82bf084ab2115`, the `dev` head the carve branched from: the last state of the specification, tests and records before the carve.

The first mission's engine (R-16): `b19acf7acd0160bd306f2b196932e102cd6e3462` (`b19acf7a`), the reference for the engine's code: units name what they reuse or learn from it, or say nothing fits.

**How to read old code.** Everything the carve removes or changes is at Q: `git show Q:<path>` prints a file (read it with the full hash above in place of `Q`), and `git ls-tree -r --name-only Q -- <folder>` lists a folder. To read the engine as the first mission accepted it, use the same commands at `b19acf7a`.

**The baseline.** `WP19-baseline-ids.txt` holds the 1,899 test ids that `uv run --frozen pytest --collect-only -q tests/functional tests/logical tests/physical tests/scripts` collects at Q, one per line, in collection order. Run at Q, those tests give 1,893 passed and 6 xfailed in 42.75 s, and `scripts/check.sh --checks` takes about 2.5 s. `tests/support/`, the emulated world's home, does not exist at Q.

**What checks the list.** `tests/scripts/test_carve_list.py` reads the rows against git and against the collected tests. Its own ids, which are not carve rows, are outside the comparison. The check that the collected ids equal the baseline as the rows change it is skipped while the marker line above is present; the last unit (C6) removes the marker line, and the check then runs.

**How a row is written.**

- Carved items: one row per item. Was at Q: each path in backticks, separated by `;`, a folder ending in a slash, with an optional line range after a colon (`path:10-40`); the first path is the one the checks read. Became: starts with `removed`, `moved to` (then each new path in backticks) or `reworded`. Removing commit: one commit in backticks, on `dev`, a descendant of Q, whose diff against its first parent touches the first path. Requirement ids touched: the ids, or a dash. Read at Q: a `git show Q:<first path>` command in backticks.
- Test ids: one row per id, the id in backticks (an id may hold spaces and backticks; the cell is read from its first backtick to its last), or a dash where there is none. Dispositions: `removed` (id at Q, a dash at head), `moved` and `re-id'd` (both, and different), `added` (a dash at Q, an id at head). A dropped parametrisation counts as removed and added. The carve item names the row of Carved items whose behaviour the id belongs to.

## Carved items

| Item | Was at Q | Became | Removing commit | Requirement ids touched | Read at Q |
|---|---|---|---|---|---|
| The mode and the seal | `spec/logical/binding.py:360-405`; `spec/logical/binding.py:492-493`; `spec/logical/binding.py:501-502`; `spec/logical/binding.py:532-535` | removed: `Bound` keeps no `mode`, `real_source` or `seal` (it is the declared binding alone); `RealSource`, `MODES`, `_SEAL`, `assert_simulator` and the `bind` lines that checked a mode, a marker, and set and sealed the result are gone | `4ba6eec4f75811f9b54f31e7e60efe4cd018572b` | LR-40 | `git show aa7fbbf82ba81202be643bfc1ff82bf084ab2115:spec/logical/binding.py` |
| The flight form | `spec/logical/binding.py:464-475`; `spec/logical/binding.py:494-499` | removed: `bind` has no `plant`, `mode` or `real_source` parameter and no callable form; its one form is `bind(decl, sensors, actuators, custodian, *, processors=None, afforded=None)` | `4ba6eec4f75811f9b54f31e7e60efe4cd018572b` | LR-40 | `git show aa7fbbf82ba81202be643bfc1ff82bf084ab2115:spec/logical/binding.py` |
| simulator_bind and assert_simulator in the battery | `tests/logical/conftest.py:9-22`; `tests/physical/phys_kit.py:37-41`; `tests/logical/test_logical_fa1_crew_loop.py:95`; `tests/logical/test_logical_fa1_crew_loop.py:311-312`; `tests/logical/test_logical_placement.py:48`; `tests/logical/test_logical_time.py:169`; `tests/physical/test_phys_example_minimal.py:59` | reworded: `simulator_bind` is `emulated_bind` (the fixture in `tests/logical/conftest.py` over `tests/logical/logical_emulated_bind.py`, and `tests/physical/phys_kit.py`'s function), which asserts that every sensor is a kit `Sensor` or `ClockSensor` and the actuator a kit `Actuator` with its own `land`; the calls of `assert_simulator` and the assertions on `mode` and `real_source` after a bind are removed with the marking | `4ba6eec4f75811f9b54f31e7e60efe4cd018572b` | LR-40 | `git show aa7fbbf82ba81202be643bfc1ff82bf084ab2115:tests/logical/conftest.py` |
| The kit-dependent checks in bind | `spec/logical/binding.py:503-523`; `spec/logical/binding.py:524-527` | removed: `bind` checks no filling's type or origin (the kit's `Actuator`, its own `land`, `Sensor` or `ClockSensor` only, one plant, a fault that deep-copies); the clock exclusion is set, on a copy, only on an actuator that has a `clocks` attribute | `4ba6eec4f75811f9b54f31e7e60efe4cd018572b` | LR-40 | `git show aa7fbbf82ba81202be643bfc1ff82bf084ab2115:spec/logical/binding.py` |
| The copy of a sensor | `spec/logical/binding.py:455-461` | moved to `spec/logical/binding.py`; `spec/logical/clock.py`: the helper _copy_of is the optional method apart of the kit's Sensor and of ClockSensor, its logic unchanged, and observe offers apart only when every sensor does | `4ba6eec4f75811f9b54f31e7e60efe4cd018572b` | LR-36 | `git show aa7fbbf82ba81202be643bfc1ff82bf084ab2115:spec/logical/binding.py` |
| The emulated world | `spec/logical/binding.py:87-356` | moved to `tests/support/world.py`: Plant, emulated_world, Sensor, Actuator and the helpers only they use, NOT_WRITTEN (the plant's "no write" answer, used by the plant and read by one test) and _record (the sensor's default view), unchanged but for imports (the proof of C2a's note below); bind, Bound, observe and the clock names stay in `spec/logical/binding.py`, which no longer defines a kit class nor imports the faults | `a2cee5bd859d827965089dee39bdff8775510c93` | LR-41 | `git show aa7fbbf82ba81202be643bfc1ff82bf084ab2115:spec/logical/binding.py` |
| The faults and drift | `spec/logical/faults.py:21-167` | moved to `tests/support/faults.py`: Fault, Stuck, Bias, Dropout, Noise, drifting, departing and the helpers _numeric and _number, unchanged but for imports and one corrected sentence of the Fault docstring (the note below); the module in the specification is deleted | `a2cee5bd859d827965089dee39bdff8775510c93` | LR-41 | `git show aa7fbbf82ba81202be643bfc1ff82bf084ab2115:spec/logical/faults.py` |
| Key | `spec/logical/faults.py:18-19` | moved to `spec/logical/declarations.py`: the alias of a record's key (the case and the variable), the specification's own, which clock.py and the moved kit import from there | `a2cee5bd859d827965089dee39bdff8775510c93` | - | `git show aa7fbbf82ba81202be643bfc1ff82bf084ab2115:spec/logical/faults.py` |

**The moved code against its source (unit C2a).** The proof is a script over the syntax trees, run at the unit's head against `f9898fb9` (the head C2a was cut from, where C1's `Sensor.apart` is already in the kit): each moved top-level class, function and constant, with its docstring, is compared with its source with imports ignored, and `Fill`, `Bound`, `observe`, `bind` and every definition of `clock.py` are compared too. Every definition moved is equal but for one: the docstring of `Fault`. The differences, all of them:

- `Fault`'s docstring: "(``bind`` refuses a simulator sensor whose fault cannot be copied)" became "(:meth:`support.world.Sensor.apart` refuses a fault that cannot be copied)", because the refusal has been raised when the sensor is copied, not by `bind`, since C1.
- The module docstring of `tests/support/faults.py` names `support.world.emulated_world` where the source named `logical.binding.emulated_world`; it keeps the source's unit id (WP14d-U9), a line moved as it was. The module docstring of `tests/support/world.py` is new (the source's description of the emulated world, taken from `binding.py`'s docstring, without the seam).
- Imports: `world.py` imports `A_Y`, `ClassDecl` and `Key` from `logical.declarations`, the faults from `support.faults`, and `ex`, `HeldState`, `Outcome`, `Permit`, `Read` and `Shock` from `functional` as the source did; `faults.py` imports `Key` from `logical.declarations` where it defined it.
- Not a definition: `binding.py`'s export list loses the moved names and `Key`; its module docstring describes the seam alone.
- `clock.py` is edited in its import of `Key` only.

## Test ids

| Id at Q | Disposition | Id at head | Carve item |
|---|---|---|---|
| `tests/logical/test_logical_binding.py::test_every_battery_binding_is_marked_simulator` | removed | - | The flight form |
| `tests/logical/test_logical_binding.py::test_the_simulator_mark_cannot_be_forged_from_outside_bind[a copy that copies the seal into a subclass]` | removed | - | The mode and the seal |
| `tests/logical/test_logical_binding.py::test_the_simulator_mark_cannot_be_forged_from_outside_bind[a flight binding relabelled]` | removed | - | The mode and the seal |
| `tests/logical/test_logical_binding.py::test_the_simulator_mark_cannot_be_forged_from_outside_bind[a flight binding relabelled, source kept]` | removed | - | The mode and the seal |
| `tests/logical/test_logical_binding.py::test_the_simulator_mark_cannot_be_forged_from_outside_bind[a namespace]` | removed | - | The mode and the seal |
| `tests/logical/test_logical_binding.py::test_the_simulator_mark_cannot_be_forged_from_outside_bind[a namespace with the seal]` | removed | - | The mode and the seal |
| `tests/logical/test_logical_binding.py::test_the_simulator_mark_cannot_be_forged_from_outside_bind[a simulator relabelled flight]` | removed | - | The mode and the seal |
| `tests/logical/test_logical_binding.py::test_the_simulator_mark_cannot_be_forged_from_outside_bind[built by hand]` | removed | - | The mode and the seal |
| `tests/logical/test_logical_binding.py::test_the_simulator_mark_cannot_be_forged_from_outside_bind[none]` | removed | - | The mode and the seal |
| `tests/logical/test_logical_binding.py::test_a_simulator_binding_the_caller_marked_with_a_real_source_is_refused` | removed | - | The mode and the seal |
| `tests/logical/test_logical_binding.py::test_the_seal_is_no_init_field_and_no_part_of_equality` | removed | - | The mode and the seal |
| `tests/logical/test_logical_binding.py::test_a_simulator_with_its_fillings_replaced_is_refused` | removed | - | The mode and the seal |
| `tests/logical/test_logical_binding.py::test_a_simulator_refuses_an_actuator_whose_land_is_overridden` | removed | - | The kit-dependent checks in bind |
| `tests/logical/test_logical_binding.py::test_a_simulator_takes_only_sensor_objects_of_the_kit` | removed | - | The kit-dependent checks in bind |
| `tests/logical/test_logical_binding.py::test_an_emulated_world_is_bound_as_any_plant_and_the_binding_is_a_simulator` | re-id'd | `tests/logical/test_logical_binding.py::test_an_emulated_world_is_bound_through_the_harness_as_any_plant` | simulator_bind and assert_simulator in the battery |
| `tests/logical/test_logical_binding.py::test_every_test_module_that_binds_marks_its_bindings_as_simulators` | re-id'd | `tests/logical/test_logical_binding.py::test_every_test_module_that_binds_goes_through_the_emulated_harness` | simulator_bind and assert_simulator in the battery |
| `tests/logical/test_logical_binding.py::test_a_sensor_or_actuator_of_another_plant_is_refused_in_simulator` | removed | - | The kit-dependent checks in bind |
| `tests/logical/test_logical_binding.py::test_the_seal_stops_accidents_only_a_hand_that_sets_it_is_accepted_a_documented_limit` | removed | - | The mode and the seal |
| `tests/logical/test_logical_binding.py::test_a_simulator_refuses_a_sensor_whose_fault_cannot_be_deep_copied` | re-id'd | `tests/logical/test_logical_binding.py::test_a_sensor_whose_fault_cannot_be_deep_copied_is_refused_when_it_is_copied` | The copy of a sensor |
| - | added | `tests/logical/test_logical_binding.py::test_a_hand_written_sensor_and_actuator_are_bound_the_game_runs_and_its_listing_reads[DictSensor]` | The kit-dependent checks in bind |
| - | added | `tests/logical/test_logical_binding.py::test_a_hand_written_sensor_and_actuator_are_bound_the_game_runs_and_its_listing_reads[DictSensorApart]` | The kit-dependent checks in bind |
| - | added | `tests/logical/test_logical_binding.py::test_a_listing_reads_through_a_copy_when_the_sensor_offers_one_and_as_given_when_it_does_not` | The copy of a sensor |
| - | added | `tests/logical/test_logical_binding.py::test_observe_offers_apart_only_when_every_sensor_offers_one` | The copy of a sensor |
| - | added | `tests/logical/test_logical_binding.py::test_bind_checks_no_type_of_a_filling_and_takes_the_actuators_land_as_land` | The kit-dependent checks in bind |
| - | added | `tests/logical/test_logical_binding.py::test_bind_has_one_form_and_a_binding_carries_neither_a_mode_nor_a_seal` | The flight form |
| - | added | `tests/logical/test_logical_binding.py::test_the_clock_exclusion_is_set_on_a_copy_only_for_an_actuator_that_has_clocks` | The kit-dependent checks in bind |
| - | added | `tests/logical/test_logical_binding.py::test_emulated_bind_refuses_a_stand_in_and_binds_the_kits_own` | simulator_bind and assert_simulator in the battery |
| - | added | `tests/logical/test_logical_one_binding.py::test_a_planted_parameter_or_field_named_mode_is_found_with_any_annotation_or_none[literal annotation]` | The mode and the seal |
| - | added | `tests/logical/test_logical_one_binding.py::test_a_planted_parameter_or_field_named_mode_is_found_with_any_annotation_or_none[plain annotation]` | The mode and the seal |
| - | added | `tests/logical/test_logical_one_binding.py::test_a_planted_parameter_or_field_named_mode_is_found_with_any_annotation_or_none[bare last parameter]` | The mode and the seal |
| - | added | `tests/logical/test_logical_one_binding.py::test_a_planted_parameter_or_field_named_mode_is_found_with_any_annotation_or_none[bare first parameter]` | The mode and the seal |
| - | added | `tests/logical/test_logical_one_binding.py::test_a_planted_parameter_or_field_named_mode_is_found_with_any_annotation_or_none[bare parameter on its own line]` | The mode and the seal |
| - | added | `tests/logical/test_logical_one_binding.py::test_a_planted_parameter_or_field_named_mode_is_found_with_any_annotation_or_none[annotated field]` | The mode and the seal |
| - | added | `tests/logical/test_logical_one_binding.py::test_a_planted_parameter_or_field_named_mode_is_found_with_any_annotation_or_none[field with a plain annotation]` | The mode and the seal |
| - | added | `tests/logical/test_logical_one_binding.py::test_a_planted_parameter_or_field_named_mode_is_found_with_any_annotation_or_none[keyword]` | The mode and the seal |
| - | added | `tests/logical/test_logical_one_binding.py::test_a_planted_parameter_or_field_named_mode_is_found_with_any_annotation_or_none[attribute]` | The mode and the seal |
| - | added | `tests/logical/test_logical_one_binding.py::test_a_word_of_another_form_is_not_a_hit[import os\nos.chmod(path, mode)\n]` | The mode and the seal |
| - | added | `tests/logical/test_logical_one_binding.py::test_a_word_of_another_form_is_not_a_hit[def f(modes, model, submode=None):\n    return modes\n]` | The mode and the seal |
| - | added | `tests/physical/test_phys_unit_emulated_bind.py::test_the_kits_emulated_bind_refuses_a_stand_in_and_binds_the_kits_own` | simulator_bind and assert_simulator in the battery |
| `tests/physical/test_phys_unit_import_graph.py::test_no_spec_module_imports_the_mcp_sdk_or_a_representation_library[logical/faults.py]` | removed | - | The faults and drift |
| - | added | `tests/logical/test_logical_one_binding.py::test_a_class_named_plant_is_no_offence_under_support_and_an_offence_in_the_specification` | The emulated world |

## Records: design or history

A record is history when its own status line says it is a dated review, sprint, trade-study record, audit, research note, decisions file or draft (default 7): not edited. The rest of the functional, logical, physical and architecture folders is design.

Unit C0b classed every file at Q under the four folders, and every other file outside `spec/` and `tests/` that a search for the retired names hits (`Sun 27 Dec 2026, 20:07`, New York).

```bash
git ls-tree -r --name-only aa7fbbf82ba81202be643bfc1ff82bf084ab2115 -- notes/mission-2/architecture notes/mission-2/functional notes/mission-2/logical notes/mission-2/physical | wc -l
git grep -lP "<the records pattern below>" aa7fbbf82ba81202be643bfc1ff82bf084ab2115 -- . ':!spec' ':!tests' ':!work-packages/briefs' ':!work-packages/WP19-*' ':!MISSION-3.md'
```

The first prints 103: 51 are design and 52 history (the architecture's trade studies, review and fit-check records, the hypothesis, `math-spec.md` and its figures; the two functional trades; the physical sprints with their scratch scripts and `interface-standards.md`). The records pattern is the table of retired names read over prose (names as words, the kit's classes in code form, `verbose=`, `.verbose`, `verbose:`, chi, the seal, `mode=`, `"simulator"` and `"flight"` as quoted values):

```text
\b(MODES|_SEAL|RealSource|real_source|assert_simulator|simulator_bind|emulated_world|Plant|Stuck|Dropout|drifting|departing)\b|`(Sensor|Actuator|Fault|Bias|Noise)`|\b(Sensor|Actuator|Fault|Bias|Noise)\(|\bverbose\s*=|\.verbose\b|\bverbose\s*:|["']chi["']|χ|\bsealed?\b|\bmode\s*=|["'`](simulator|flight)["'`]
```

The second command prints 42 files: 25 under the four folders (all classed in the table), 12 outside them that name the carved code or the setting (classed history below), and 5 whose hit is another sense of the word (see the exclusions under Retired names). `MISSION-3.md` and the WP19 documents quote the names to state the carve and are not searched.

Judgement calls, for the reviewer: (1) the status lines of `spec.md`, `FA-1.md`, `board.md`, `crew-stations.md`, `placement.md` and `test-design.md` still read "Draft" (the unit-time status of a deliverable); WP14c, WP14d and WP15 are accepted (`work-packages/INDEX.md`), so they are classed design, since the scope edits `crew-stations.md` itself; (2) `mvp-cut.md`, `fit-check.md` and `interface-standards.md` are classed history as proposal, check and research records, and the glossary of the architecture folder design, as it is not a draft (unit C1 corrected the four rows `functional.md`, `logical.md`, `coupling-analysis.md` and `terms.md` from design to history after the C0b review found the line-3 "Superseded" banner they carry); (3) `conceptual.md` is design, and its CON-21 (line 59) is a chief engineer's ruling (10:47, 10:48: the verbose mode can be turned off): it is read under OD1 (a), as "no persisting hookup bound", and its text is the ruling's and is not edited past that reading.

| File | Class | Reason from the file's own status line |
|---|---|---|
| `notes/mission-2/architecture/README.md` | design | L5 status: "A proposal for the chief engineer's architecture review at M5": the index of the D-2 record (WP13 accepted 26 Dec) |
| `notes/mission-2/architecture/contracts/README.md` | design | L5 status: WP14 unit U1, an interface contract, "a proposal for the chief engineer's architecture review at M5" (WP14 accepted 26 Dec) |
| `notes/mission-2/architecture/contracts/bindings.md` | design | L5 status: WP14 unit U3, an interface contract, "a proposal for the chief engineer's architecture review at M5" (WP14 accepted 26 Dec) |
| `notes/mission-2/architecture/contracts/couplings.md` | design | L5 status: WP14 unit U2, an interface contract, "a proposal for the chief engineer's architecture review at M5" (WP14 accepted 26 Dec) |
| `notes/mission-2/architecture/contracts/parts.md` | design | L5 status: WP14 unit U1, an interface contract, "a proposal for the chief engineer's architecture review at M5" (WP14 accepted 26 Dec) |
| `notes/mission-2/architecture/contracts/surface.md` | design | L5 status: WP14 unit U4, an interface contract, "a proposal for the chief engineer's architecture review at M5" (WP14 accepted 26 Dec) |
| `notes/mission-2/architecture/coupling-analysis.md` | history | L3 banner: "Superseded. WP13's candidate, superseded by WP14c's functional architecture and WP14d's logical architecture; read it as a crosswalk only": a record the later architectures supersede |
| `notes/mission-2/architecture/coupling-hypothesis.md` | history | L2: "this file stays as the dated first hypothesis" |
| `notes/mission-2/architecture/figures/f1-contract-map.svg` | history | a figure that review-figures.md embeds: the figures of the M5 review, a dated review record |
| `notes/mission-2/architecture/figures/f2-coupling-graph.svg` | history | a figure that review-figures.md embeds: the figures of the M5 review, a dated review record |
| `notes/mission-2/architecture/figures/f3-action-path.svg` | history | a figure that review-figures.md embeds: the figures of the M5 review, a dated review record |
| `notes/mission-2/architecture/figures/f4-check-inputs.svg` | history | a figure that review-figures.md embeds: the figures of the M5 review, a dated review record |
| `notes/mission-2/architecture/figures/f5-case-position.svg` | history | a figure that review-figures.md embeds: the figures of the M5 review, a dated review record |
| `notes/mission-2/architecture/figures/f6-log.svg` | history | a figure that review-figures.md embeds: the figures of the M5 review, a dated review record |
| `notes/mission-2/architecture/figures/f7-rec-impact.svg` | history | a figure that review-figures.md embeds: the figures of the M5 review, a dated review record |
| `notes/mission-2/architecture/figures/f8-maid.svg` | history | a figure of math-spec.md (the architecture README lists it with that file), which stays as WP14b's record |
| `notes/mission-2/architecture/figures/f9-step-dag.svg` | history | a figure of math-spec.md (the architecture README lists it with that file), which stays as WP14b's record |
| `notes/mission-2/architecture/fit-check.md` | history | L5 status: "A record for the chief engineer's architecture review at M5. It changes no contract": a check record of the working set |
| `notes/mission-2/architecture/functional.md` | history | L3 banner: "Superseded. WP13's candidate, superseded by WP14c's functional architecture and WP14d's logical architecture; read it as a crosswalk only": a record the later architectures supersede |
| `notes/mission-2/architecture/glossary.md` | design | L5 status: WP14b, deliverable D-4 (amended 26 Dec 09:40): "The canonical glossary", not a draft (WP14b accepted 26 Dec) |
| `notes/mission-2/architecture/logical.md` | history | L3 banner: "Superseded. WP13's candidate, superseded by WP14c's functional architecture and WP14d's logical architecture; read it as a crosswalk only": a record the later architectures supersede |
| `notes/mission-2/architecture/math-spec.md` | history | functional/spec.md L5: on acceptance it supersedes this file, "which stays as WP14b's record" |
| `notes/mission-2/architecture/mvp-cut.md` | history | L5 status: "A proposal. The decision is the chief engineer's, at the architecture review (M5)": options and a proposal for that review |
| `notes/mission-2/architecture/review-figures.md` | history | title and header: "Figures for the M5 review"; "they add nothing to the records": a dated review record |
| `notes/mission-2/architecture/review-package.md` | history | L5 status: "A package for the chief engineer's architecture review at M5. It records no decision": a review record |
| `notes/mission-2/architecture/terms.md` | history | L3 banner: "Superseded. WP13's candidate, superseded by WP14c's functional architecture and WP14d's logical architecture; read it as a crosswalk only": a record the later architectures supersede |
| `notes/mission-2/architecture/trade-studies/blocks-and-metrics.md` | history | a trade study: title "Trade study: ..."; for logging-form, mcp-image and role-policy-authority L5 status: "a record of deliverable D-3 ... a recommendation for the ACE's call" |
| `notes/mission-2/architecture/trade-studies/domain-interface.md` | history | a trade study: title "Trade study: ..."; for logging-form, mcp-image and role-policy-authority L5 status: "a record of deliverable D-3 ... a recommendation for the ACE's call" |
| `notes/mission-2/architecture/trade-studies/gds-core.md` | history | a trade study: title "Trade study: ..."; for logging-form, mcp-image and role-policy-authority L5 status: "a record of deliverable D-3 ... a recommendation for the ACE's call" |
| `notes/mission-2/architecture/trade-studies/logging-form.md` | history | a trade study: title "Trade study: ..."; for logging-form, mcp-image and role-policy-authority L5 status: "a record of deliverable D-3 ... a recommendation for the ACE's call" |
| `notes/mission-2/architecture/trade-studies/mcp-image.md` | history | a trade study: title "Trade study: ..."; for logging-form, mcp-image and role-policy-authority L5 status: "a record of deliverable D-3 ... a recommendation for the ACE's call" |
| `notes/mission-2/architecture/trade-studies/oracles.md` | history | a trade study: title "Trade study: ..."; for logging-form, mcp-image and role-policy-authority L5 status: "a record of deliverable D-3 ... a recommendation for the ACE's call" |
| `notes/mission-2/architecture/trade-studies/role-policy-authority.md` | history | a trade study: title "Trade study: ..."; for logging-form, mcp-image and role-policy-authority L5 status: "a record of deliverable D-3 ... a recommendation for the ACE's call" |
| `notes/mission-2/functional/README.md` | design | header: "WP14c, deliverable D-8 (G8, R-14)": the index and case of the functional architecture; no status line |
| `notes/mission-2/functional/conceptual.md` | design | L5 status: WP14c, deliverable D-1; CON-21 (line 59) is a chief engineer's ruling (10:47, 10:48: the verbose mode can be turned off): read under OD1 (a) as "no persisting hookup bound", its ruling kept |
| `notes/mission-2/functional/figures/influence-to-step.md` | design | generated from the specification ("Generated by spec/functional/figures.py; do not edit by hand") |
| `notes/mission-2/functional/figures/influence.mmd` | design | generated from the specification ("Generated by spec/functional/figures.py; do not edit by hand") |
| `notes/mission-2/functional/figures/minimal-step.mmd` | design | generated from the specification ("Generated by spec/functional/figures.py; do not edit by hand") |
| `notes/mission-2/functional/figures/step.mmd` | design | generated from the specification ("Generated by spec/functional/figures.py; do not edit by hand") |
| `notes/mission-2/functional/glossary.md` | design | header: "Generated from glossary.yaml by spec/functional/glossary.py; do not edit by hand" |
| `notes/mission-2/functional/glossary.yaml` | design | header: the source of the functional glossary (WP14c, D-3), a binding glossary of the level, not a draft |
| `notes/mission-2/functional/requirements.md` | design | header: "Generated from requirements.yaml ... do not edit by hand" (WP14c, D-4) |
| `notes/mission-2/functional/requirements.yaml` | design | header: the functional requirements (WP14c, D-4), the source of requirements.md |
| `notes/mission-2/functional/spec.md` | design | L5 status reads "Draft: sections 1 to 7", but WP14c was accepted by the chief engineer 26 Dec 21:21 (INDEX): the status is the unit-time one, and the file is the functional specification |
| `notes/mission-2/functional/trades/T1-encoding-form.md` | history | a trade record: "T1: the form of the executable specification (D-5)", "T2: Where the measured losses live" (WP14c, deliverable D-9) |
| `notes/mission-2/functional/trades/T2-measured-losses.md` | history | a trade record: "T1: the form of the executable specification (D-5)", "T2: Where the measured losses live" (WP14c, deliverable D-9) |
| `notes/mission-2/logical/FA-1.md` | design | L5 status reads "Draft until WP14d is accepted"; WP14d was accepted 27 Dec 16:27 (INDEX), so FA-1 is the functional amendment in force |
| `notes/mission-2/logical/README.md` | design | header: "WP14d, deliverable D-8 (G7, R-14)": the index and case of the logical architecture; no status line |
| `notes/mission-2/logical/board.md` | design | L5 status reads "Draft for the fresh review" (WP14d, D-1); WP14d accepted 27 Dec 16:27 (INDEX): the unit-time status, the board in force |
| `notes/mission-2/logical/boundaries.md` | design | header: "The logical architecture's interface contracts (WP14d, G2, D-2, R-5, R-6)"; no status line |
| `notes/mission-2/logical/crew-stations.md` | design | L5 status reads "Draft, for the fresh review and the ACE" (WP14d, D-3); WP14d accepted 27 Dec 16:27: design, and the scope keeps it in place with a note at its head that the seat views are documentation |
| `notes/mission-2/logical/figures/gds-spec.mmd` | design | generated from the specification (spec/logical/figures.py), a figure of the logical architecture |
| `notes/mission-2/logical/figures/loop.mmd` | design | generated from the specification (spec/logical/figures.py), a figure of the logical architecture |
| `notes/mission-2/logical/figures/seat-view-eligibility.mmd` | design | generated from the declarations; stays byte-equal in place until the documentation generator takes the seat views over (scope default 3) |
| `notes/mission-2/logical/figures/seat-view-game.mmd` | design | generated from the declarations; stays byte-equal in place until the documentation generator takes the seat views over (scope default 3) |
| `notes/mission-2/logical/figures/seat-view-letters.mmd` | design | generated from the declarations; stays byte-equal in place until the documentation generator takes the seat views over (scope default 3) |
| `notes/mission-2/logical/figures/seat-view-sensing.mmd` | design | generated from the declarations; stays byte-equal in place until the documentation generator takes the seat views over (scope default 3) |
| `notes/mission-2/logical/figures/seat-view-traceability.mmd` | design | generated from the declarations; stays byte-equal in place until the documentation generator takes the seat views over (scope default 3) |
| `notes/mission-2/logical/figures/seat-view-tuning.mmd` | design | generated from the declarations; stays byte-equal in place until the documentation generator takes the seat views over (scope default 3) |
| `notes/mission-2/logical/figures/stage-view.mmd` | design | generated from the specification (spec/logical/figures.py), a figure of the logical architecture |
| `notes/mission-2/logical/glossary.md` | design | header: "Generated from glossary.yaml by spec/logical/glossary.py; do not edit by hand" (WP14d, D-7) |
| `notes/mission-2/logical/glossary.yaml` | design | header: the logical glossary (WP14d, D-7, R-13), the source of glossary.md, a binding glossary of the level |
| `notes/mission-2/logical/placement.md` | design | L5 status reads "Draft, for the fresh review and the ACE" (WP14d, D-11); WP14d accepted 27 Dec 16:27: the placement guide in force |
| `notes/mission-2/logical/requirements.md` | design | header: "Generated from requirements.yaml ... do not edit by hand" (WP14d, D-7, R-13) |
| `notes/mission-2/logical/requirements.yaml` | design | header: the logical requirements (WP14d, D-7, R-13), the source of requirements.md |
| `notes/mission-2/physical/component-map.md` | design | header: "generated by spec/physical/component_map.py ... never edited by hand" (WP15-D1) |
| `notes/mission-2/physical/decisions/PD-1-mcp-sdk.md` | design | a decision record of the physical level with its yaml status `proposed` (PD-1 to PD-10); the carve edits premises only, never the status (scope default 8) |
| `notes/mission-2/physical/decisions/PD-10-staleness.md` | design | a decision record of the physical level with its yaml status `proposed` (PD-1 to PD-10); the carve edits premises only, never the status (scope default 8) |
| `notes/mission-2/physical/decisions/PD-2-data-standard.md` | design | a decision record of the physical level with its yaml status `proposed` (PD-1 to PD-10); the carve edits premises only, never the status (scope default 8) |
| `notes/mission-2/physical/decisions/PD-3-canonical-encoding.md` | design | a decision record of the physical level with its yaml status `proposed` (PD-1 to PD-10); the carve edits premises only, never the status (scope default 8) |
| `notes/mission-2/physical/decisions/PD-4-log-store.md` | design | a decision record of the physical level with its yaml status `proposed` (PD-1 to PD-10); the carve edits premises only, never the status (scope default 8) |
| `notes/mission-2/physical/decisions/PD-5-state-and-job-stores.md` | design | a decision record of the physical level with its yaml status `proposed` (PD-1 to PD-10); the carve edits premises only, never the status (scope default 8) |
| `notes/mission-2/physical/decisions/PD-6-adapters.md` | design | a decision record of the physical level with its yaml status `proposed` (PD-1 to PD-10); the carve edits premises only, never the status (scope default 8) |
| `notes/mission-2/physical/decisions/PD-7-role-policy-authority.md` | design | a decision record of the physical level with its yaml status `proposed` (PD-1 to PD-10); the carve edits premises only, never the status (scope default 8) |
| `notes/mission-2/physical/decisions/PD-8-conformance-engine.md` | design | a decision record of the physical level with its yaml status `proposed` (PD-1 to PD-10); the carve edits premises only, never the status (scope default 8) |
| `notes/mission-2/physical/decisions/PD-9-image-base.md` | design | a decision record of the physical level with its yaml status `proposed` (PD-1 to PD-10); the carve edits premises only, never the status (scope default 8) |
| `notes/mission-2/physical/deployment.md` | design | header: "Written 27 Dec 2026 from the physical decision records ... this record decides nothing" (WP15 D-4) |
| `notes/mission-2/physical/interface-standards.md` | history | header: "An investigation, requested on 27 Dec 2026 (MISSION-2-decisions.md, 08:20)": a research note, input to the closing plan |
| `notes/mission-2/physical/sprints/S1-mcp-sdk.md` | history | a sprint record or its scratch: titles "S1" to "S9" ("One choice, one table. Checked on 27 Dec 2026") |
| `notes/mission-2/physical/sprints/S2-data-standard.md` | history | a sprint record or its scratch: titles "S1" to "S9" ("One choice, one table. Checked on 27 Dec 2026") |
| `notes/mission-2/physical/sprints/S3-canonical-encoding.md` | history | a sprint record or its scratch: titles "S1" to "S9" ("One choice, one table. Checked on 27 Dec 2026") |
| `notes/mission-2/physical/sprints/S3-scratch/jcs_example.py` | history | a sprint record or its scratch: titles "S1" to "S9" ("One choice, one table. Checked on 27 Dec 2026") |
| `notes/mission-2/physical/sprints/S3-scratch/libs_check.py` | history | a sprint record or its scratch: titles "S1" to "S9" ("One choice, one table. Checked on 27 Dec 2026") |
| `notes/mission-2/physical/sprints/S3-scratch/rfc8785_appendix_b.py` | history | a sprint record or its scratch: titles "S1" to "S9" ("One choice, one table. Checked on 27 Dec 2026") |
| `notes/mission-2/physical/sprints/S3-scratch/rfc8785_oracle.py` | history | a sprint record or its scratch: titles "S1" to "S9" ("One choice, one table. Checked on 27 Dec 2026") |
| `notes/mission-2/physical/sprints/S3-scratch/rob.py` | history | a sprint record or its scratch: titles "S1" to "S9" ("One choice, one table. Checked on 27 Dec 2026") |
| `notes/mission-2/physical/sprints/S4-log-store.md` | history | a sprint record or its scratch: titles "S1" to "S9" ("One choice, one table. Checked on 27 Dec 2026") |
| `notes/mission-2/physical/sprints/S4-scratch/s4_append.py` | history | a sprint record or its scratch: titles "S1" to "S9" ("One choice, one table. Checked on 27 Dec 2026") |
| `notes/mission-2/physical/sprints/S4-scratch/s4_failed_write.py` | history | a sprint record or its scratch: titles "S1" to "S9" ("One choice, one table. Checked on 27 Dec 2026") |
| `notes/mission-2/physical/sprints/S4-scratch/s4_partition.py` | history | a sprint record or its scratch: titles "S1" to "S9" ("One choice, one table. Checked on 27 Dec 2026") |
| `notes/mission-2/physical/sprints/S4-scratch/s4_time_and_names.py` | history | a sprint record or its scratch: titles "S1" to "S9" ("One choice, one table. Checked on 27 Dec 2026") |
| `notes/mission-2/physical/sprints/S4-scratch/s5_jobs_and_files.py` | history | a sprint record or its scratch: titles "S1" to "S9" ("One choice, one table. Checked on 27 Dec 2026") |
| `notes/mission-2/physical/sprints/S4-scratch/s5_snapshot.py` | history | a sprint record or its scratch: titles "S1" to "S9" ("One choice, one table. Checked on 27 Dec 2026") |
| `notes/mission-2/physical/sprints/S4-scratch/s5_state.py` | history | a sprint record or its scratch: titles "S1" to "S9" ("One choice, one table. Checked on 27 Dec 2026") |
| `notes/mission-2/physical/sprints/S4-scratch/s5_step_token.py` | history | a sprint record or its scratch: titles "S1" to "S9" ("One choice, one table. Checked on 27 Dec 2026") |
| `notes/mission-2/physical/sprints/S4-scratch/score.py` | history | a sprint record or its scratch: titles "S1" to "S9" ("One choice, one table. Checked on 27 Dec 2026") |
| `notes/mission-2/physical/sprints/S5-state-and-job-stores.md` | history | a sprint record or its scratch: titles "S1" to "S9" ("One choice, one table. Checked on 27 Dec 2026") |
| `notes/mission-2/physical/sprints/S6-adapters.md` | history | a sprint record or its scratch: titles "S1" to "S9" ("One choice, one table. Checked on 27 Dec 2026") |
| `notes/mission-2/physical/sprints/S7-role-policy-authority.md` | history | a sprint record or its scratch: titles "S1" to "S9" ("One choice, one table. Checked on 27 Dec 2026") |
| `notes/mission-2/physical/sprints/S8-conformance-engine.md` | history | a sprint record or its scratch: titles "S1" to "S9" ("One choice, one table. Checked on 27 Dec 2026") |
| `notes/mission-2/physical/sprints/S9-image-base.md` | history | a sprint record or its scratch: titles "S1" to "S9" ("One choice, one table. Checked on 27 Dec 2026") |
| `notes/mission-2/physical/test-design.md` | design | L5 status reads "Draft for the fresh review" (WP15, D-5); WP15 accepted 27 Dec 16:27 (INDEX): the unit-time status, the test design in force |
| `notes/mission-2/physical/trace.md` | design | header: "generated by spec/physical/trace.py ... never edited by hand" (WP15-D7) |
| `notes/mission-2/audits/overbuild.md` | history | L1: "Read-only audit of 27 Dec 2026, input to work-packages/MISSION-2-closing-plan.md" |
| `notes/mission-2/audits/terms.md` | history | L1: "Read-only audit of 27 Dec 2026, input to work-packages/MISSION-2-closing-plan.md" |
| `notes/mission-3/code-inventory.md` | history | header: "Read-only inventory of 27 Dec 2026, 15:41, at a7d64bc4 on dev"; it names the carved code to describe it |
| `work-packages/MISSION-2-closing-plan.md` | history | header: "Prepared by the ACE on 27 Dec 2026, for the chief engineer's review": the plan this carve follows; it names the carved code |
| `work-packages/MISSION-2-decisions.md` | history | header: "Mission 2: decisions": a decisions file (verbatim rulings); it names the carved code |
| `work-packages/WP14-source-trace.md` | history | header: "Read-only trace" of the source rows of WP14c and WP14d: a research note |
| `work-packages/WP14c-trials/trial-B.md` | history | title: "Derivation trial B": a trial of the functional inputs, a research note (it uses the verbose setting chi) |
| `work-packages/WP14c-trials/trial-C.md` | history | title: "Derivation trial C": a trial of the functional inputs, a research note (it uses the verbose setting chi) |
| `work-packages/WP14c-trials/trial-D.md` | history | title: "Derivation trial D": a trial of the functional inputs, a research note (it uses the verbose setting chi) |
| `work-packages/WP14d-decisions.md` | history | title: "WP14d decisions": a decisions file; it names the carved code |
| `work-packages/WP14d-review.md` | history | title: "WP14d review": a review of an accepted package, dated by its acceptance of 27 Dec 16:27 |
| `work-packages/WP14d-scope-of-work.md` | history | L5 status: "DRAFT. Approved only by the recorded act" (the scope of an accepted package): a package record, not design |

## Retired names

The table the check of one binding uses (`tests/logical/test_logical_one_binding.py`, the table `RETIRED`, with its regular expressions; a cell here holds no `|`, so the expressions are in the test). Scope R-2, R-3 and R-5; fixed by unit C0b from the scan below. A name is found in `spec/` and `tests/` (`.py`, `.yaml`) line by line, or, for the emulated world's classes and functions, in the syntax tree as a definition. The check's own file holds the table and is not read.

```bash
PYTHONPATH=tests/logical:spec uv run --frozen python -c "import test_logical_one_binding as m; [print(*h) for h in sorted(m.hits(m.ROOT))]"
uv run --frozen pytest -q tests/logical/test_logical_one_binding.py
```

At Q the scan finds 242 hits in 41 files (16 under `spec/`, 25 under `tests/`), and the 41 files with their names are the debt set in the test (`DEBT`). A later unit that cleans a file removes its entry, or fails the test.

| Name or pattern | Meaning | Allowed places |
|---|---|---|
| `mode` | A binding's mode, as `mode=` (not `==`), `.mode` or `mode: str`; 23 hits in 3 files, one more excluded below | none |
| `MODES` | The tuple of the two modes; 3 hits in 1 file | none |
| `seal` | The seal on a simulator binding, as `seal`, `sealed` or the `Bound.seal` field; 20 hits in 2 files | none |
| `_SEAL` | The token that seals a simulator binding; 6 hits in 2 files | none |
| `RealSource` | The marker class of real fillings; 12 hits in 2 files | none |
| `real_source` | The marker's keyword and field; 19 hits in 3 files | none |
| `assert_simulator` | The assertion that a binding is a simulator; 24 hits in 8 files | none |
| `simulator_bind` | The battery helper that binds and asserts a simulator; 8 hits in 3 files | none |
| `'simulator'` | A binding's mode value, as a quoted string; 16 hits in 3 files | none |
| `'flight'` | A binding's mode value, as a quoted string; 9 hits in 2 files, one more excluded below | none |
| `Plant` | the emulated world, found as a class or function defined; 1 definition at Q | defined only under `tests/support/` and `spec/*/examples/` |
| `emulated_world` | the emulated world as a test has it, found as a class or function defined; 1 definition at Q | defined only under `tests/support/` and `spec/*/examples/` |
| `Sensor` | the kit's sensor, found as a class or function defined; 1 definition at Q | defined only under `tests/support/` and `spec/*/examples/` |
| `Actuator` | the kit's actuator, found as a class or function defined; 1 definition at Q | defined only under `tests/support/` and `spec/*/examples/` |
| `Fault` | the protocol of a sensor's fault, found as a class or function defined; 1 definition at Q | defined only under `tests/support/` and `spec/*/examples/` |
| `Stuck` | a fault: a reading that stays, found as a class or function defined; 1 definition at Q | defined only under `tests/support/` and `spec/*/examples/` |
| `Bias` | a fault: a reading offset, found as a class or function defined; 1 definition at Q | defined only under `tests/support/` and `spec/*/examples/` |
| `Dropout` | a fault: a reading missing, found as a class or function defined; 1 definition at Q | defined only under `tests/support/` and `spec/*/examples/` |
| `Noise` | a fault: a reading with noise, found as a class or function defined; 1 definition at Q | defined only under `tests/support/` and `spec/*/examples/` |
| `drifting` | the emulated world's seeded dynamics, found as a class or function defined; 1 definition at Q | defined only under `tests/support/` and `spec/*/examples/` |
| `departing` | the emulated world's seeded deviation of writes, found as a class or function defined; 1 definition at Q | defined only under `tests/support/` and `spec/*/examples/` |
| `verbose=` | The verbose argument; 65 hits in 18 files | none |
| `.verbose` | The verbose attribute of an instance; 13 hits in 12 files | none |
| `verbose:` | The verbose parameter or field, annotated; 10 hits in 10 files | none |
| `chi` | Chi as an instance setting in analysis data, as the quoted key; 3 hits in 3 files | none |
| `imports support` | An import, from any module under `spec/`, of `support`, of `tests` or of any module of the tests' folders, static or by a constant name; none at Q | none (tests may import `support`) |

Excluded by file and line (another sense of the word; each line is in `EXCLUDED` in the test, which fails if the line stops holding the name):

- `spec/physical/component_map.py:471`, `mode`: SQLite's read-only connection mode `mode=ro` in a row's reason, not a binding's mode.
- `spec/physical/trace.py:502`, `'flight'`: the tail of a map-link row id, `adapter_flight`, in the physical trace; unit C5 edits that row with the component map's flight fillings.

Other-sense hits of the same search outside `spec/` and `tests/` (not edited, named here): `notes/directions/README.md:16` and `notes/directions/undertext-capture.md:13`, `:18` and `:26` ("sealed" traces of a provenance layer), `notes/mission-2/research/RS4-event-logs.md:94` ("a sealed partition"), `notes/inputs/prior-art-survey.md:12` (`MODES`, a constant of the first mission's engine) and `scripts/count_core.py:105` (`mode = os.lstat(...)`, a file mode). Other-sense hits inside the design set's own files are named by unit C5's search (R-8), not here.

Not in the table, and C4's and C5's to find (R-5, R-8 read prose): "the verbose mode" and "verbose switch" in docstrings and records, "simulator mode" and "flight" as a mode in prose, and "seat view" and "crew station".

## Cross-imports the carve breaks

Found by script over every `.py` file at Q (`git ls-tree -r --name-only aa7fbbf82ba81202be643bfc1ff82bf084ab2115`, `git show aa7fbbf82ba81202be643bfc1ff82bf084ab2115:<path>`, the syntax tree): each `from logical import binding` (the tests all write `as bd`), `from logical.binding import`, `from logical.faults import`, `from logical.clock import` and `from logical import seats`. 28 rows. A `bd.<name>` is a name read off the alias in that file.

| Importer at Q | Imports | From | Fixed by |
|---|---|---|---|
| `spec/logical/binding.py:39` | `ClockSensor`, `Stamper`, `TimedEnvelope`, `clock_sensor`, `duration_iso`, `parse_duration` | `logical.clock` | C1 (the re-exports of the clock names go or stay by `bind`'s one form; the clock sensor and stamper stay in `clock.py`) |
| `spec/logical/binding.py:48` | `Bias`, `Dropout`, `Fault`, `Key`, `Noise`, `Stuck`, `departing`, `drifting` | `logical.faults` | C2 (the faults move to `tests/support/`; `Key` stays in the specification) |
| `spec/logical/clock.py:25` | `Key` | `logical.faults` | C2 (`Key` gets its home in the specification, outside `faults`) |
| `spec/logical/figures.py:42` | `seats` (module) | `logical.seats` | C3 (the seat-view figures' generator leaves with the seat views; the figure check of the specification leaves `seat-view-*.mmd` to the generator's own check) |
| `tests/logical/conftest.py:6` | `bd.assert_simulator`, `bd.bind` | `logical.binding` as `bd` | C1 |
| `tests/logical/logical_listing_helpers.py:15` | `bd.Actuator`, `bd.Plant`, `bd.Sensor`, `bd.bind` | `logical.binding` as `bd` | C1 (`bind`'s signature) and C2 |
| `tests/logical/test_logical_binding.py:26` | `bd.Actuator`, `bd.Bias`, `bd.Bound`, `bd.ClockSensor`, `bd.Dropout`, `bd.NOT_WRITTEN`, `bd.Noise`, `bd.Plant`, `bd.RealSource`, `bd.Sensor`, `bd.Stamper`, `bd.Stuck`, `bd._SEAL`, `bd.__file__`, `bd._copy_of`, `bd.assert_simulator`, `bd.bind`, `bd.clock_sensor`, `bd.emulated_world`, `bd.observe` | `logical.binding` as `bd` | C1 and C2 |
| `tests/logical/test_logical_fa1_crew_loop.py:34` | `bd.Actuator`, `bd.Plant`, `bd.Sensor`, `bd.assert_simulator`, `bd.bind`, `bd.departing`, `bd.drifting`, `bd.emulated_world` | `logical.binding` as `bd` | C1 and C2 |
| `tests/logical/test_logical_fa1_listing_state.py:16` | `bd.Bias`, `bd.Dropout`, `bd.Noise`, `bd.Sensor`, `bd.Stuck` | `logical.binding` as `bd` | C2 |
| `tests/logical/test_logical_placement.py:21` | `bd.Actuator`, `bd.Plant`, `bd.Sensor`, `bd.Stamper`, `bd.assert_simulator`, `bd.bind`, `bd.clock_sensor` | `logical.binding` as `bd` | C1 and C2 |
| `tests/logical/test_logical_seats.py:23` | `seats` (module) | `logical.seats` | C3 (rebound to the moved seat views in `tests/support/`) |
| `tests/logical/test_logical_time.py:27` | `bd.Actuator`, `bd.Plant`, `bd.Sensor`, `bd.Stamper`, `bd.assert_simulator`, `bd.bind`, `bd.clock_sensor`, `bd.duration_iso`, `bd.parse_duration` | `logical.binding` as `bd` | C1 and C2 |
| `tests/physical/phys_kit.py:25` | `bd.Actuator`, `bd.Bound`, `bd.Plant`, `bd.Sensor`, `bd.assert_simulator`, `bd.bind` | `logical.binding` as `bd` | C1 and C2 |
| `tests/physical/test_phys_contract_adapter_base.py:20` | `bd.Actuator`, `bd.Plant`, `bd.Sensor` | `logical.binding` as `bd` | C2 |
| `tests/physical/test_phys_contract_command.py:16` | `bd.Plant` | `logical.binding` as `bd` | C2 |
| `tests/physical/test_phys_contract_custodian.py:21` | `bd.Plant`, `bd.Sensor` | `logical.binding` as `bd` | C2 |
| `tests/physical/test_phys_contract_operators.py:24` | `bd.Plant` | `logical.binding` as `bd` | C2 |
| `tests/physical/test_phys_contract_world.py:20` | `bd.Actuator`, `bd.Plant`, `bd.Sensor`, `bd.clock_sensor` | `logical.binding` as `bd` | C2 |
| `tests/physical/test_phys_example_eligibility.py:12` | `bd.Actuator`, `bd.Plant` | `logical.binding` as `bd` | C2 |
| `tests/physical/test_phys_example_game.py:14` | `bd.Plant` | `logical.binding` as `bd` | C2 |
| `tests/physical/test_phys_example_game.py:15` | `seats` (module) | `logical.seats` | C3 (rebound to the moved seat views in `tests/support/`) |
| `tests/physical/test_phys_example_jobdesk.py:19` | `bd.Plant` | `logical.binding` as `bd` | C2 |
| `tests/physical/test_phys_example_jobdesk.py:20` | `seats` (module) | `logical.seats` | C3 (rebound to the moved seat views in `tests/support/`) |
| `tests/physical/test_phys_example_minimal.py:12` | `bd.Plant`, `bd.assert_simulator` | `logical.binding` as `bd` | C1 and C2 |
| `tests/physical/test_phys_example_sensing.py:14` | `bd.Actuator`, `bd.Bias`, `bd.Plant`, `bd.Sensor`, `bd.Stuck` | `logical.binding` as `bd` | C2 |
| `tests/physical/test_phys_example_tank.py:14` | `bd.Actuator`, `bd.Plant`, `bd.Sensor`, `bd.clock_sensor` | `logical.binding` as `bd` | C2 |
| `tests/physical/test_phys_example_tuning.py:13` | `bd.Plant` | `logical.binding` as `bd` | C2 |
| `tests/physical/test_physical_staleness_limits.py:30` | `bd.Actuator`, `bd.Plant`, `bd.Sensor`, `bd.bind`, `bd.clock_sensor`, `bd.emulated_world` | `logical.binding` as `bd` | C1 (`bind`'s signature) and C2 |

### The `bd.` re-exports the tests use

21 test files read `bd.<name>`. By name, with the files that use it and the module that defines it at Q (`binding.py` itself, `faults.py`, `clock.py`):

- `Plant` 19 files, `Sensor` 13, `Actuator` 12, `bind` 8, `assert_simulator` 7, `emulated_world` 3, `Bound` 2, `RealSource` 1, `NOT_WRITTEN` 1, `_SEAL` 1, `_copy_of` 1, `observe` 1: defined in `binding.py`.
- `Bias` 3, `Stuck` 3, `Dropout` 2, `Noise` 2, `departing` 1, `drifting` 1: re-exports from `faults.py`. `Key`, the sixth name of `faults.py`, is imported by `binding.py` and `clock.py` and used through `bd.` by no test.
- `clock_sensor` 6, `Stamper` 3, `ClockSensor` 1, `duration_iso` 1, `parse_duration` 1: re-exports from `clock.py`, which the carve does not move.
- `bd.__file__` 1 (`test_logical_binding.py`, below).

### Tests that read a moved file by path

- `faults.py`, by name in a loop over `binding.py`, `faults.py` and `clock.py`: `tests/logical/test_logical_binding.py::test_the_binding_module_defines_no_clock_of_its_own` (line 841) and `tests/logical/test_logical_time.py::test_byoos_binding_takes_its_clock_source_from_its_caller` (line 487).
- `crew-stations.md`, read as the record: `tests/logical/test_logical_seats.py::test_the_generated_seat_tables_equal_the_records_tables_for_the_five_examples` (`table_rows`, line 40), `tests/logical/test_logical_seats.py::test_the_record_keeps_its_script_and_names_the_test_as_the_check` (line 401), and `tests/logical/test_logical_requirements_glossary.py::test_the_logical_records_use_no_symbol_that_the_glossaries_do_not_bind[crew-stations.md]`. `tests/logical/test_logical_records.py` line 516 names the file as a string of `boundaries.md` and reads no file of it.
- The seat-view figures, through the figure folder: `tests/logical/test_logical_figures.py::test_the_figures_regenerate_with_no_difference`, `::test_check_mode_exits_non_zero_on_any_difference_or_extra_file`, `::test_generation_is_deterministic_across_hash_seeds` and `::test_a_seat_view_is_drawn_for_each_role_bearing_example_and_none_for_minimal`, and `tests/logical/test_logical_seats.py::test_the_seat_figure_per_role_bearing_example_regenerates_unchanged`.
- Ids that carry a moved module's path, which go when the module leaves `spec/logical/`: `tests/physical/test_phys_unit_import_graph.py::test_no_spec_module_imports_the_mcp_sdk_or_a_representation_library[logical/faults.py]` and `[logical/seats.py]`.

### Generators and figures that use seats

- `spec/logical/figures.py`: `seat_view(example)` (line 328) and the generator table entry `seat-view-<n>.mmd` for each of `SEAT_EXAMPLES` (line 343) call `seats.seat_diagram`; the six figures `notes/mission-2/logical/figures/seat-view-{eligibility,game,letters,sensing,traceability,tuning}.mmd` are its output and stay byte-equal.
- `tests/physical/test_phys_example_game.py` (line 39) and `tests/physical/test_phys_example_jobdesk.py` (line 104) call `seats.seat_view`.
- `spec/logical/seats.py` names `crew-stations.md` in its docstring (sections 7, 7.1, 7.2) as the record its tables equal.

### Tests by kind

Counted at Q by running the four folders under a throwaway pytest plugin (not committed: it wrapped `logical.binding.bind` and every dataclass or function with a `verbose` parameter, and noted the test running at each call) and by static reading; ids are as in `WP19-baseline-ids.txt`.

- **Tests that bind through the callable (flight) form: 10 ids**, all in `tests/logical/test_logical_binding.py`: `test_every_battery_binding_is_marked_simulator` (flight binds and refusals), `test_a_simulator_takes_only_sensor_objects_of_the_kit` (callable fillings given to a simulator, refused), and the eight ids of `test_the_simulator_mark_cannot_be_forged_from_outside_bind[...]` (parametrised by `built by hand`, `a flight binding relabelled`, `a flight binding relabelled, source kept`, `a simulator relabelled flight`, `a namespace`, `a namespace with the seal`, `a copy that copies the seal into a subclass` and `none`; their candidates are made by a flight bind). No other test calls `bind` with another mode or a callable filling. `tests/logical/test_logical_fa1_listing_state.py::test_an_observe_fill_without_apart_is_read_as_given` replaces the `observe` filling of a bound binding by hand and does not bind through the callable form: it stays, as the case of a filling with no copy.
- **Tests that assert chi itself: 15 ids.** In analysis data: `tests/functional/test_game_instance.py::test_the_instance_supplies_every_analysis_datum_of_section_6_5` (`{"chi": True, "N_B": ()}`, line 39) and `tests/logical/test_logical_example_game.py::test_the_analysis_data_name_the_reduced_instance_s_objects` (`["persistence"]["chi"]`, line 313), the two assertions R-6 lists as changing with the carve. In the trials' presence columns: `tests/functional/test_derivation_trials.py::test_each_trial_s_wire_set_is_the_code_s_for_each_class_it_derived` (12 ids) and `::test_trial_d_s_c_marks_are_the_wires_out_of_folded_blocks_and_its_totals_count_cross_wires` (1 id), which read chi on or off off the instance.
- **Tests that assert the switched-off case (verbose off): 233 ids in 48 test functions pass `verbose=False` on purpose** (`git grep -c "verbose=False" aa7fbbf82ba81202be643bfc1ff82bf084ab2115 -- tests` reads the same call sites statically); 61 more ids run a default-off example (traceability and sensing) without saying so. Of the 233, 185 ids in 26 functions say the off case in their own text (the name, the docstring, a comment or an assertion on `verbose` or chi); these are the tests R-5 keeps as "no persisting hookup bound": `tests/functional/test_byoo_step.py` (3 functions: `test_the_letters_eligibility_and_game_classes_steps_pass_gds_core_verification` 3 ids, `test_the_minimal_class_reduces_to_the_spec_s_reduced_step`, `test_the_positions_only_variant_also_removes_w19`), `tests/functional/test_derivation_trials.py::test_each_trial_s_wire_set_is_the_code_s_for_each_class_it_derived` (3 of its 12), `tests/functional/test_example_eligibility.py` (2: `test_the_eligibility_class_fills_every_slot_and_drops_its_null_logging_part`, `test_with_logging_null_the_verbose_store_holds_every_event_and_its_entries_are_intact`), `tests/functional/test_example_letters.py` (2: `test_logging_rules_persist_exactly_the_kinds_they_name_and_verbose_adds_the_rest`, `test_the_letters_class_fills_every_slot_and_its_reduction_keeps_every_block`), `tests/functional/test_example_minimal.py` (2: `test_each_variant_fills_every_slot_and_reduces_to_section_4_8_s_step`, `test_with_verbose_off_and_no_rules_nothing_is_persisted_and_the_writes_are_the_record`), `tests/functional/test_example_traceability.py::test_the_traceability_class_fills_every_slot_and_its_reduction_keeps_every_block`, `tests/functional/test_functional_base.py::test_an_outside_change_observe_reports_raises_an_e_d_event_a_c_k6_rule_persists`, `tests/logical/test_logical_components.py::test_the_reduced_class_gives_the_same_value_on_every_port_at_every_step` (5 ids), `tests/logical/test_logical_example_eligibility.py` (`test_the_reduced_binding_reduces_to_the_same_blocks_as_the_functional_one`, `test_the_reduced_class_gives_the_same_value_on_every_port_at_every_step` 22 ids), `tests/logical/test_logical_example_letters.py` (the same two names, 1 and 32 ids), `tests/logical/test_logical_example_sensing.py::test_the_reduced_class_gives_the_same_value_on_every_port_at_every_step` (11 ids), `tests/logical/test_logical_example_traceability.py::test_the_reduced_class_gives_the_same_value_on_every_port_at_every_step` (90 ids), `tests/logical/test_logical_fa1_invariants.py` (6: `test_logical_fa1_a_read_is_not_recorded_when_no_rule_names_its_kind_and_the_verbose_mode_is_off`, `test_logical_fa1_a_rule_naming_the_action_kind_of_a_read_records_that_event_alone`, `test_logical_fa1_a_rule_naming_the_landing_kind_records_an_executes_landing`, `test_logical_fa1_a_rule_naming_the_landing_kind_records_it`, `test_logical_fa1_an_event_kind_declaring_processed_carries_it_under_that_kind_only`, `test_logical_fa1_w55_records_the_processed_result_when_named_or_verbose`) and `tests/logical/test_logical_seats.py::test_a_seats_view_is_identical_under_a_second_emulated_source`. The other 22 functions (48 less 26) hold 48 ids: `tests/logical/test_logical_example_game.py` (16), `test_logical_example_sensing.py` (2 of 13), `test_logical_binding.py` (11), `test_game_instance.py` (9), `test_logical_fa1_expected_loss.py` (9), `test_logical_seats.py` (1 of 2), and small ones in `test_functional_base.py`, `test_example_*.py` and `test_derivation_trials.py`.
- **Tests that read a moved file by path: 2 ids by `faults.py`, 3 by `crew-stations.md`, 5 by the figure folder (4 in the first group, 1 in `test_logical_seats.py`), and 2 ids that carry the module path of `faults.py` and `seats.py`**: the lists above.

## The one bind

Unit C1 filled this note on Sun 27 Dec 2026, 20:41 (New York): the one signature of `bind`, and what became of the kit-dependent copy that lets the listing read apart. The change is the commit of the rows above (`4ba6eec4f75811f9b54f31e7e60efe4cd018572b`).

**The signature.** `bind(decl, sensors, actuators, custodian, *, processors=None, afforded=None)`, returning a `Bound` (the declared binding, with no field of its own). `sensors` is any collection of objects that offer `claims`, `name`, `news`, `sense` and `reports`; `actuators` is any object that offers `land`. No filling's type or origin is checked, and the claim checks of `observe`, which are about the declarations, stay. `processors` and `afforded` stay keyword-only, as at Q. `bind` builds `observe`'s filling over the sensors, takes `actuators.land` as land's, and sets the clock exclusion.

**Decisions (C1).**

- **(a) The copy: an optional method `apart()` on a sensor**, which returns an independent copy of the sensor with its own memory. Reason: the listing must leave every sensor's memory as it found it (I-5), and only the sensor knows what its memory is; `apart` is the word `observe`'s filling and `listing._reading` already use for the copy they read through, so one word names the capability at both places. The kit's `Sensor.apart` and `ClockSensor.apart` hold `_copy_of`'s logic as it was (`Sensor`: `replace` with `seen` copied and `fault` deep-copied, the plant and view shared; `ClockSensor`: `replace`, the source shared); `_copy_of`'s TypeError for any other type goes, since a filling with no copy is now allowed. The kit's refusal of a fault that cannot be deep-copied keeps its message and moves with the copy, from `bind` to `Sensor.apart`: `bind` knows no kit, so the refusal is raised where the copy is made, at the listing's first read of that binding, and the test that asserted it at `bind` is re-id'd to assert it at `apart()`. `observe` offers its own `apart` only when every sensor offers one; with none, or with some, its filling has no `apart` and `listing._reading` returns the filling as given, as it already did for a filling with no `apart`. That is the scope's "through `news`": the listing's reads go through the sensors' `news` and `sense`, and advance their memory. A mix is no copy on purpose: a half copy would leave the sensors without one looked at. `listing.py` needed no edit.
- **(b) The clock exclusion: `bind` sets `clocks`, on a copy of the actuator, only when the actuator has a `clocks` attribute** (the kit's `Actuator` has one). Reason: the exclusion is the kit actuator's stale test, and a general actuator, whose `land` owns its own stale test, is then never copied or touched. The claims of the `ClockSensor` objects still define the set, as at Q.
- **(c) The clock names re-exported from `binding.py`** (`clock_sensor`, `Stamper`, `ClockSensor`, `TimedEnvelope`, `duration_iso`, `parse_duration`) **stay**: six test files read them as `bd.<name>` (`test_logical_binding.py`, `test_logical_placement.py`, `test_logical_time.py`, `test_phys_contract_world.py`, `test_phys_example_tank.py` and `test_physical_staleness_limits.py`), and moving them is outside this unit; `clock.py` is not moved by the carve, so the re-export is only a convenience that a later unit may drop.
- **(d) The harness: `emulated_bind`.** It binds as `bind` does and asserts that every sensor is exactly a kit `Sensor` or `ClockSensor` and the actuator a kit `Actuator` whose `land` is the kit's own: the checks `bind` made at Q, with the same strictness, now in the test harness, where the guarantee that no test reaches a real system belongs. A stand-in is refused by it (`AssertionError`). The one-plant check went with the `plant` parameter: `bind` has no plant to compare with.

No other capability was invented. The first mission's engine (`b19acf7a`, R-16) was read for what fits: its only `bind` binds an actor's claim to a role (`layer/identity.py`), and no code of it chooses between a test and a real source, so nothing fits.

Read by C0b from `spec/logical/binding.py` at Q (`git show aa7fbbf82ba81202be643bfc1ff82bf084ab2115:spec/logical/binding.py`; the line numbers are that file's), as the plan C1 follows.

**The two forms at Q.** `bind(decl, plant, sensors, actuators, custodian, mode="simulator", *, real_source=None, processors=None, afforded=None)` (line 464) has two paths, chosen by `mode` (checked against `MODES`, line 492).

- The object form, `mode="simulator"` (lines 500 to 528). `sensors` is a collection (not a callable) whose every member is exactly a `Sensor` or a `ClockSensor` (`type(s) in (Sensor, ClockSensor)`, line 510); `actuators` is an `Actuator` whose class's `land` is the kit's own (lines 503 and 507); every member's `plant`, where it has one, is the one `plant` given (line 520); a sensor's `fault` must deep-copy (lines 513 to 519). `real_source` must be None. It builds `observe(decl, sensors, afforded)` as observe's filling and takes `actuators.land` as land's, and marks the result simulator and seals it.
- The callable form, `mode="flight"` (lines 494 to 499). `real_source` must be a `RealSource` marker, `plant` must be None, and `sensors` and `actuators` are the real fillings themselves, callables from the input mapping to a dict, passed to `components.board` as they are. Nothing is checked of them; the result is marked flight with its source.

**The surface a sensor must offer**, as `observe` (line 408) uses it, and nothing else: `claims`, a frozenset of the declared variables it gives, or None for every variable (a claim-all sensor is refused beside any other sensor, lines 415 to 418); `name`, in refusals (lines 417 and 422); `news(n)`, the keys whose reading changed since it last looked, which consumes the news (line 437); `sense(key, n)`, the record or None (line 439); and `reports`, the E_D kind it reports a change as, or None (line 441). The kit's `Sensor` has all five (`read` and `sense` are one function, line 253; `claims` is a property); the clock sensor has `claims`, `name`, `news` (always empty), `sense` and `reports` (None). A `plant` attribute is read only by the one-plant check, and a `fault` only by the deep-copy check and the copy below.

**The surface an actuator must offer:** `land(i)`, from `{decision, held, disturbance}` to `{answer, world}` (line 323); `observe`'s counterpart. The kit's `Actuator` also has a `clocks` attribute, which only its own `_stale` reads (line 316).

**The copy that lets the listing read apart.** `observe` sets `fill.apart` (line 451): a function that returns an equivalent filling over `_copy_of` each sensor (lines 429 to 431, 455 to 461). `_copy_of` copies a `Sensor` by `replace` with its `seen` dict copied and its `fault` deep-copied, the plant and view shared; copies a `ClockSensor` by `replace`; and raises TypeError for any other type. `listing._reading` (line 52 of `listing.py`) returns `observe.apart()` when the filling has `apart` and the filling itself otherwise. So every sensor but a `Sensor` or `ClockSensor` lacks the copy, and so does the callable form's filling, a bare function with no `apart`: today that is the flight form alone, since a simulator refuses any other sensor.

**Where the clock exclusion is set:** in `bind`'s simulator path, lines 524 to 527: it copies the actuator (`copy.copy`, so the caller's keeps its own) and sets `actuators.clocks` to the union of the `claims` of the sensors that are `ClockSensor`s. `Actuator._stale` (lines 309 to 321) then leaves out of the stale test every token whose variable is in `clocks`: a clock is no record of the world, its token counts reads. The flight path sets nothing: a real land owns its stale test.

**The use of the plant parameter:** only two checks. In flight it must be None (line 497); in a simulator every sensor's and the actuator's `plant` must be it or None (line 520). The board takes no plant, so nothing else reads it: it goes with the callable form.

**The plan C1 follows** (the scope's single form, `WP19-scope-of-work.md`, the carve table's first row):

- One form, the object form: `bind` keeps `decl`, `sensors`, `actuators`, `custodian`, `processors` and `afforded`, and loses `plant`, `mode` and `real_source`. `Bound` loses `mode`, `real_source` and `seal`; `MODES`, `_SEAL`, `RealSource` and `assert_simulator` go; the callable form and every refusal for a mode, a marker, a plant or a kit type go with them.
- `sensors` is any collection of objects offering `claims`, `name`, `news`, `sense` and `reports`; `actuators` is any object offering `land`. No check of a filling's type or origin. `bind` still builds the `observe` filling (with its claim checks, which are about the declarations and stay) and sets the clock exclusion as today, on a copy of the actuator, from the claims of the `ClockSensor`s.
- The copy is an optional capability: a sensor may offer a copy of itself with its own memory (the kit's `Sensor` and the clock sensor do, as long as they are in `spec/`, and then in `tests/support/`); `observe` offers `apart` only when every sensor offers it, and with none the listing reads through `observe` as given, as `listing._reading` already does, so the rows' reads go through `news` and `sense` and advance their memory. The deep-copy check on a sensor's fault (lines 513 to 519) is a kit check and goes with the kit's copy (C2). The scope calls this reading "through `news`"; the code's behaviour is reading the filling as given.
- Open for C1 (decided above, in (a) and (b)): the name of the copy capability, and whether `clocks` is set unconditionally on the copy, as today, or only on an actuator that has the attribute.

## Requirements: ruling for each

The statements read at Q from `notes/mission-2/functional/requirements.yaml` and `notes/mission-2/logical/requirements.yaml` (`git show aa7fbbf82ba81202be643bfc1ff82bf084ab2115:<path>`), for each requirement the scope names. "Reword" gives the new statement in one line; a status is not extended. No requirement needs a status other than the one it has: none goes to the PM as a flag. The commit column is filled by the unit that makes the change.

The scope's lists are confirmed as they stand, and no requirement is added to them: FR-11, 16, 35, 36, 62 and 63 and LR-6c, 21, 26, 31b, 33, 35 to 38 and 40 to 42 state the context of use and are reworded (18); FR-12, 33, 34, 39, 40b, 46, 47, 64, 66, 68 and 70 and LR-22, 27, 30 and 34 only cite the block or its tests and change at most their test references (15). The scope's own words are "to be confirmed by C0": each is confirmed from the yaml's statement.

| Requirement | Ruling | Reason | Commit |
|---|---|---|---|
| FR-11 | reword to: a class needs only the domain and process parts, and with the other parts null and only C-K2 it reduces to section 4.8's minimal step, the plant with the process as its one check and verbose persistence only while a persisting hookup is bound; with C-K2 null too, to its positions-only variant, which also loses W-19 | States the verbose mode as the switch ("only while the verbose mode is on"); the block stays droppable, so "off" is no hookup bound (OD1 (a)) | - |
| FR-12 | references only | States how a null part is filled and dropped; cites the null-part tests, none of which is a callable-form, chi or seat id, so no id of it changes (an id a later unit changes is re-pointed in its commit) | - |
| FR-16 | reword to: with no logging policy the logging rules and pipeline are dropped and no event is triggered; with no persisting hookup bound as well, byoo persists nothing, and the writes to the systems are the record | States the mode ("with the verbose mode off as well"); CON-21's ruling that it can be turned off is kept as the droppable block | - |
| FR-33 | references only | States which events are raised; cites the block and tests, among them `test_with_verbose_on_every_event_and_every_landing_is_persisted`, whose id stays | - |
| FR-34 | references only | States that the record is byoo's own and no check reads it; cites the wiring tests, unchanged by the carve | - |
| FR-35 | reword to: the base always supports verbose persistence, through the custodian's persisting hookup, which persists every raw event whole, every landing and deviation included, to the verbose store (the custodian's event log); it may run in production, and while no persisting hookup is bound verbose persistence leaves the step | States the setting by the instance ("set by the instance and on unless turned off"), which is the setting chi; it is the one FR that must keep CON-21's two halves: always supported, can be off | - |
| FR-36 | reword to: independently of verbose persistence, the logging chain persists the events of the kinds the class names, on the same terms (the rest of the statement unchanged) | Opens with "Independently of the verbose mode" | - |
| FR-39 | references only | States how the step ends and what reply runs beside; cites the block and the verbose-store test, whose id stays | - |
| FR-40b | references only | States that the credential is never kept; cites tests that run with the setting set, whose ids stay | - |
| FR-46 | references only | States the twenty blocks, 47 wires and six cross-step wires, which R-5 keeps; cites the count tests, unchanged | - |
| FR-47 | references only | States the tiers; cites tests that fill slots, unchanged | - |
| FR-62 | reword to: the game reading states what an instance must supply before any analysis: the players with their claims; the strategies; the plant dynamics; the weights; the oracle behaviour; the interleaving; the initial state; the observer's fidelity; the systems' affordance Aff_S; and the persistence settings, N_B, the kinds the logging rules name, with whether a persisting hookup is bound | Lists chi, the instance's verbose setting, as analysis data ("the persistence settings, chi or N_B"); the cited test's assertion on `{"chi": True, ...}` changes, which R-6 lists | - |
| FR-63 | reword to: the expected reduction needs verbose persistence (a persisting hookup bound) or a logging rule that names the decision kind (the rest unchanged) | Its last sentence names the mode ("shall need the verbose mode on"), as the scope's list of the requirements that state the context has it | - |
| FR-64 | references only | States the influence diagram's map onto the step; cites the proposition tests, unchanged | - |
| FR-66 | references only | States the translation and rendering of the step; cites tests of the step and the figures, unchanged (the figure test reads `notes/mission-2/functional/figures` only) | - |
| FR-68 | references only | States that the common operating picture is formed outside the step; cites a wiring test, unchanged | - |
| FR-70 | references only | States that the analysis conditions are diagnostics; cites the game-instance tests, unchanged | - |
| LR-6c | reword to: each item of the board and the boundaries derives from the functional specification, FA-1 or a direction, and none adds a block, wire, type or tier; its status stays inspection | Names "the crew stations" as an item; the seat views are documentation after the carve, so the clause goes and the rest stays | - |
| LR-21 | reword to: a processed result that informed an action is recorded exactly when a logging rule names the decision kind or verbose persistence is on (a persisting hookup is bound), and otherwise nothing is persisted | States "the verbose mode is on"; its test stays tested | - |
| LR-22 | references only | States what a read or an execute lands; cites the invariants tests, unchanged by the carve (one asserts the unrecorded landing without a hookup, a case R-5 keeps) | - |
| LR-26 | reword to: reads and executes are refused like any action, as not permitted to the role, not afforded or broken by a rule, and a read or execute is recorded exactly when a rule names its kind or verbose persistence is on (a persisting hookup is bound) | States "the verbose mode is on"; the cited test is in `test_logical_seats.py` and follows the seat views if C3 moves it (its reference is re-pointed then) | - |
| LR-27 | references only | States what a granted read returns; the cited test is in `test_logical_seats.py` and follows the seat views if C3 moves it | - |
| LR-30 | references only | States that every action declares its kind and relevant information and the board attaches the scoped context; cites tests of the board and declarations, not of the seat views | - |
| LR-31b | reword to: a battery of at least two runs returns analysis data, directly and through a later execute that asks the processor holding the job, with no job result stored by byoo | Names the runs "simulator-bound", a context of use; the runs stay over the examples' emulated world | `4ba6eec4f75811f9b54f31e7e60efe4cd018572b` |
| LR-33 | reword to: for each role and stage, what the class's declarations alone make of a seat: the actions granted (the grant slice), those afforded at the position, each action's interlocks, destination and write scope, and the union of the relevant information over the granted actions; the views drawn from them are documentation | Its subject, the seat view, moves to test support (a listing view) and to the documentation; what stays true of the specification is the derivation from the declarations; the cited tests move with the seat views | - |
| LR-34 | references only | States that a declared relevant information replaces the default whole, a statement about the declarations (`ClassDecl.rel`); the cited test is in `test_logical_seats.py` and follows the seat views if C3 moves it | - |
| LR-35 | reword to: an action's relevant information lies in the declared variables, the positions and the measured losses, and names no log, store or credential; a role that holds relevant information and no read grant, or a granted action never afforded, is a diagnostic of the class and never a refusal | States a seat's panel and knobs, the seat view's terms; the same rule holds of the declarations; the cited test follows the seat views | - |
| LR-36 | reword to: the listing of what a player may do now, and why, is the same whatever fills the sensors and actuators: a function of the class and the state, with only the source of the numbers changed | States the seat's view "in simulator and in flight"; R-7 words it of the listing; the cited test's second source loses the second office's other persistence mode, which R-6 lists as a changed assertion | `4ba6eec4f75811f9b54f31e7e60efe4cd018572b` |
| LR-37 | reword to: the figures of each role-bearing example are drawn from the class's declarations by one derivation and regenerate unchanged | States "the seat views ... shall be drawn from the same derivation"; R-7 words it as the figures coming from the declarations; the seat-view figures stay byte-equal and the generator's own check keeps them | - |
| LR-38 | reword to: on a class with re-entry and no terminal stage, a drifting world and conflicting losses, a scripted operator reads, considers alternatives, chooses and lands over a run bound to the example's emulated world, the choice differing from the one without the considering result, and the measured loss follows, exercising CL-3 to CL-5 | Names the run "simulator-bound"; the cited tests stay in `test_logical_fa1_crew_loop.py` with their ids, rebound to the stand-in or emulated filling | `4ba6eec4f75811f9b54f31e7e60efe4cd018572b` |
| LR-40 | reword to: one class is bound by one `bind`, whatever fills its sensors and actuators, with its declarations unchanged: `bind` checks no filling's type or origin, and an example's sensors and actuators rebind to a second source; the bindings made by `board()` are the equivalence fittings, the functional examples' own | States two bindings, "an emulated world in testing and real ... in operation", and "marked simulator"; the cited `test_every_battery_binding_is_marked_simulator` goes with the mark (a carve item and a removed id) and a test with a stand-in filling is added | `4ba6eec4f75811f9b54f31e7e60efe4cd018572b` |
| LR-41 | reword to: the emulated world of the examples and the tests supplies the disturbance apart from the sensors, so that one sensor can be faulted alone; the battery's emulated world (`emulated_world`) drifts and departs from the declared writes by default, the plain plant staying exact | Stated of the emulated world as test support (R-7); its tests move with the world to `tests/support/`, and the requirement cites them there | `a2cee5bd859d827965089dee39bdff8775510c93` |
| LR-42 | reword to: time is salient in one example: its domain variables include time and rates, read by sensors, with a deadline guard, a loss on time-to-threshold, and a process rule that affords a check-up a set time after a stage-entry time written as a declared domain write | Says "an emulated physical process"; the process is the test's and the example only declares the variables; the cited test stays in `test_logical_time.py` | - |

## Hand-off to the documentation

Prefilled by C0b from `work-packages/MISSION-2-closing-plan.md`, section 1, concepts 1, 3, 5 and 10 (the concepts the scope names): the design-set records that state each at Q, by path and lines (searched by the words of the concept in the design set, history set left out), and the page the plan names. The unit that removes or rewords a passage keeps this row and adds the commit in its own note; the documentation scope (WP21) takes the pages.

| Closing plan section 1 concept | Record it left | Page that will carry it |
|---|---|---|
| 1. Contexts of use: design in simulation, training, agentic operators in a real world, mixed crews, production | `notes/mission-2/logical/crew-stations.md:13-24` (section 1, the frame, "a crewed simulator"), `:88-90` (the loop, "in simulator mode modelled strategies and a modelled world"), `:398-414` (section 8, simulator and flight, with its table and two consequences), `:431-433` (flagged items 13 and 15); `notes/mission-2/logical/boundaries.md:44` (the world's boundary, bound to an emulated world "in simulator mode and to real fittings in flight"), `:317` and `:333` (listing reads of a flight source); `notes/mission-2/logical/README.md:41` and `:44`; `notes/mission-2/logical/board.md:80-81`; `notes/mission-2/functional/README.md:58`; `notes/mission-2/functional/spec.md:692` and `:867` ("modelled in simulator mode"); `notes/mission-2/logical/requirements.yaml:577-590` (LR-40) | Explanation: contexts of use |
| 3. The crew-station picture: seats, knobs, panels, instruments, interlocks; the flight-simulator analogy | `notes/mission-2/logical/crew-stations.md:1-451` (the record, sections 1 to 10); `notes/mission-2/logical/README.md:9`, `:13` and `:44-46`; `notes/mission-2/logical/glossary.yaml:333-372` (instrument, panel, procedure, interlock, seat view); `notes/mission-2/logical/requirements.yaml:495-562` (LR-33 to LR-38); `notes/mission-2/logical/figures/seat-view-eligibility.mmd` and the five others (`game`, `letters`, `sensing`, `traceability`, `tuning`); `notes/mission-2/functional/README.md:58` | Explanation and operator how-to |
| 5. The custodian's duties: hosting, cloud infrastructure, identity providers, security, backup, snapshots, migration, container images | `notes/mission-2/logical/boundaries.md:93-123` (section 5, the custodian's boundary; lines `:102-103` name the verbose-mode logs and the setting chi); `notes/mission-2/physical/deployment.md:86-92` (section 7, the image), `:119-122` (the custodian, physically), `:145-146` (gaps 21 and 22: keys, backup and restore, schema upgrades and migrations); `notes/mission-2/physical/decisions/PD-9-image-base.md:3`; `notes/mission-2/logical/crew-stations.md:407-409` (hosting and storage fittings in simulator and flight) | Custodian how-to |
| 10. Building an emulated world: plants, dynamics, fault models (stuck, biased, dropout, noise), drift | `notes/mission-2/logical/glossary.yaml:382-412` (simulator binding, declared reads, emulated world, battery); `notes/mission-2/logical/boundaries.md:44`; `notes/mission-2/logical/crew-stations.md:405-411` (the emulated sensors, actuators and fittings) and `:431`; `notes/mission-2/logical/requirements.yaml:591-603` (LR-41); `notes/mission-2/logical/placement.md:117-119` (the clock as a bound sensor over a source the test moves); `notes/mission-2/logical/README.md:41` | How-to: instrumentation; the examples |

## Totals

| Figure | At Q | At head | How counted |
|---|---|---|---|
