# WP42-W2: trace

The world model, for PM15. This is WP42's W2 row: D-3, with defaults 3, 4, 6, 10, 12, 13 and 14. It runs in worktree `../byoo-wt/WP42-W2`, on branch `WP42-W2`, from `dev` at `de8461d12` (after gate pm15-48). Started Sat 02 Jan 2027, 12:42 (`TZ=America/New_York date`). WP42-W3, the rules, is being built alongside it.

## What is built

- `src/byoo/world.py` (D-3, a core module that imports only the standard library, `byoo.declared` and `byoo.values`):
  - `World`: the name, a comparable `version` (left out, it is `None` and refused), `kinds`, `event_kinds`, and the three updates: `moves` (a tuple of named updates), `forecast` and `observation`.
  - `Kind`: `name`, `authority` (a tuple of exactly one), `does` (`DOES`: read, write, observation), `refused` (`STATUSES`: deferred, staged, compensated, and only on a write), `derived_from`, `start` and `shape`.
  - `EventKind`: a name and a payload of the world model's own kinds. It has no trigger.
  - `Update`: a name, the kinds it `reads` and `writes`, and `apply`, which is `None` for the empty update. Default 13: updates are held as declared and checked by name. WP45 runs them.
- `refusals(world, names)` gives every fault, in the order it reads them, as W1's `Refusal` under part `world model` (or `game` when there is not exactly one world model). It reads values by `type` alone and never shows a value (LR-6). It checks:
  - the name and the comparable version;
  - that the collections are tuples or lists, and each entry has its exact form (a form carrying a trigger field gets its own refusal);
  - that each name is declared once across kinds, event kinds and updates;
  - that no name is another part's, read from `DeclaredNames`;
  - for each kind: one authority, a `does` value, a write's status, a derived kind's declared inputs and that it is observed, a finite starting value (`values.finite`, default 10) and a callable shape;
  - that each event payload names declared kinds;
  - that each update's reads and writes name declared kinds, that no move writes a derived kind (an observation may touch one), and that `apply` is callable.
- `with_names(world, names)` adds the world model's names to W1's existing fields, `kinds` and `world_event_kinds`, and no others.
- **Beside W3, the touches to W1's files** (nothing of W1's is reflowed or renamed):
  - `game.py`: one import, and one field at the end of `Declaration` with its comment line: `world: World | None = None`.
  - `assembly.py`: two import lines; `_names` returns `with_world(declaration.world, DeclaredNames())`; and `check` gains one line after `names = _names(declaration)`, which is `refusals.extend(world_refusals(declaration.world, names))`.
  - W3 touches the same `_names` return line and the line after it in `check`, so the PM merges those by hand.

## Clauses and their tests (all in `tests/base/test_base_world.py`)

| Clause | Tests |
|---|---|
| C-P1.1 | `test_c_p1_1_two_world_models_in_one_game_are_refused` (a tuple and a list of two refused, a non-World refused); `test_c_p1_1_one_world_model_bound_to_two_adapters_assembles` |
| C-P1.2 | `test_c_p1_2_a_kind_with_no_authority_or_two_is_refused_naming_the_kind_and_one_assembles` (none, two, bare text and empty text refused naming the kind; one assembles; no adapter) |
| C-P1.3 | `test_c_p1_3_a_write_with_no_status_or_a_fourth_is_refused_naming_the_kind`; `test_c_p1_3_each_of_the_three_statuses_assembles`; `test_c_p1_3_each_kind_declares_what_byoo_does_with_it_and_only_a_write_a_status` |
| C-P1.4 | `test_c_p1_4_a_role_a_stage_or_a_metric_name_in_a_kind_is_refused_naming_the_part`; `test_c_p1_4_an_event_kind_or_an_update_named_for_a_process_element_is_refused`; `test_c_p1_4_the_world_models_forms_have_no_field_that_could_carry_another_parts_name` |
| C-P1.5 | `test_c_p1_5_two_event_kinds_with_one_name_or_one_carrying_a_trigger_are_refused`; `test_c_p1_5_an_event_kinds_name_is_unique_in_the_world_model_and_its_payload_in_its_own_terms` |
| C-P1.6 | `test_c_p1_6_the_same_world_model_at_two_versions_is_reported_at_each` (through `assemble`, `game.declaration.world.version`); `test_c_p1_6_a_missing_or_non_comparable_version_is_refused` |
| C-P1.12 | `test_c_p1_12_no_declaration_form_or_record_of_the_base_has_a_spread_weight_or_probability`; `test_c_p1_12_a_game_keeping_a_spread_or_a_probability_as_an_ordinary_kind_assembles` |

More tests: the fishery world model assembles and its names join the declared names; 17 planted faults, each refused alone; and a world model with five faults is refused with all five at once through `assemble`, showing no value.

**C-P1.12's sweep.** `forms()` walks every module under `src/byoo` (`pkgutil.walk_packages`) and reads each dataclass and named tuple that the module defines. That means every declaration form and record present, including WP43's `Bundle`, `Entry`, `Chain` and `Heads`, and each later unit's forms join it as they are written. The sweep refuses any class or field name containing spread, weight, prob, variance, stdev, sigma, confidence or likelihood. The one allowance is `("byoo.metrics", "weighting")`: a rule's weighting (W4, C-P3.5) weights the metrics a move changes, not a fact, and the sweep's docstring says so. As a check outside the suite, I added a dataclass with a `fact_weight` field to `byoo.world` at run time, and the test failed on it (12:46).

## Stand-ins (test support)

- **C-P1.1's two adapters**: two name bindings, each a dict from a system of record to the kinds it holds, passed to assembly as `AssemblyCheck`s (`Binding`, part `adapter`, after round A's F3) that refuse a held kind the world model does not declare. `registry` holds stock, catch and quota; `gauges` holds the sonar and the tally. This follows default 14, where what a binding supplies arrives as names. The test checks that the two cover exactly the world model's authorities and its declared kinds, and that the game assembles with one world model.
- **C-P1.4's other parts**: the role, stage, metric, action and process event kind names are hand-built `DeclaredNames`. That is the one form through which every part's names reach the world model's check. These are not stand-ins for an outside system. They stand in for later units of WP42: W3 (stages, actions, process event kinds), W4 (metrics) and W5a (roles). Each of those units adds an end-to-end plant that declares its part with a name one of the world model's kinds also uses, and shows `assemble` refuse it naming the part (round A, F5).

## Reuse (R-16)

- **`spec/`**:
  - `logical/declarations.py::Updates` gives the three updates, each possibly empty, with declared reads and writes. Here they are one `Update` form, and a move's update carries its own name.
  - `_check_updates` gives the refusal of an update named for a role or stage. It becomes the general "names no other part" check over `DeclaredNames`.
  - `EventKind` is the model, minus its triggers (C-P1.5 puts them in C-K6). `declares` and `DeclaredReads` are run-time reads of the declaration (WP45's), so they are not used here.
  - `tests/logical/test_logical_world_updates.py::test_no_declaration_or_record_of_the_base_has_a_spread_weight_or_probability` is the sweep's model. Here it runs over `src/byoo`'s modules instead of two named `spec/` modules, with the word list widened and the one allowance added.
- **The closure**:
  - `fishery/declared.py`: `Kind`, `World`, `STATUSES` and `DOES` are taken almost as they are. `check_world` becomes `refusals`, detached from `applied`. It now reports every fault instead of raising at the first, and it names no value (the closure's messages show `repr`s).
  - `fishery/tests/test_declared.py`'s planted refusals (no authority or two, no status or a fourth, a derived kind with no inputs or declared a write or read, an undeclared input, a fourth `does`, a kind named twice, versions that are not comparable) are all among this unit's plants.
- **The first mission** (`f2d8fcec7685`):
  - `assembly/domain.py`: `FieldDecl`, `TypeDecl` and `DomainDeclaration` are frozen values that can hold a malformed declaration so that it can be refused, and `check_domain` reports every reason. Those are the shapes of the world model's forms and of `refusals`. `declaration_from` (rdflib) is dropped.
  - `assembly/names.py::check_names` gives one reason per repeated name.
  - `tests/assembly/test_check2.py` gives one planted declaration per reason and "every reason is reported, not the first". `tests/assembly/test_versions.py` gives a label reported from its own declaration (here the version, reported at each of two values).

## Runs

| Time | Run | Result |
|---|---|---|
| 12:43:08 | `tests/base/test_base_world.py`, before `world.py` | red: collection error, no module `byoo.world` |
| 12:44:23 | with `world.py` and the two touches | red: collection error in the test's own helper (`but`'s parameter name) |
| 12:44:28 | helper fixed | 3 failed (three plants whose edits cascaded into other refusals), 255 passed |
| 12:44:36 | those three plants rebuilt on a bare world model | green: `tests/base` 258 passed |
| 12:45:46 | an observation may touch a derived kind (test added); `_named` skips a name that is not text | green: `tests/base` 257 passed; ruff clean |
| 12:46:09 | registry (seven entries) and row S1 F2 closed | green: `tests/conformance` 40 passed, 7 skipped, 175 xfailed |
| 12:46:29 | the suite; import graph, renames and module state; the count | green: 125 passed; see below |
| 12:46:50 | ruff check and format; vocabulary prose and identifier steps | clean, after renaming one test local (`observed` to `sounding`: `observe` is retired) |

## The suite and the count

`uv run --frozen pytest -q -rxs -m conformance tests` at 12:46:29:

```
208 clauses
by status: failing 178, not runnable 7, passing 23
by closing package or phase: WP42 34, WP43 12, WP44 35, WP45 63, WP46 29, WP47 4, WP48 1, custodian 7
by subject: base 12, spec 196
by package, of the inputs open in phase 4 (R-10): WP42 8, WP43 4, WP44 11, WP45 24, WP46 11, WP48 1
156 passed, 7 skipped, 4497 deselected, 195 xfailed
```

WP42 drops from 41 to 34 clauses (seven to `base`), and its open rows from 9 to 8 (S1 F2 closed, `commit: TBD`, for PM15 to fill in at the gate).

`scripts/count_core.py`: `thin_core_lines 981 of 14998` (core_lines 982), outside the core `stores 1`, no dependencies.

## For the PM

- **No world model.** A declaration with no world model still assembles, as in W1's frame (`world=None`; W1's and W3's tests build declarations without one). C-P1.1 says "exactly one", but its test form plants only two. Whether a game with none is refused is for the PM or the ACE. Refusing it is one line in `world.refusals`, but it would change W1's frame test and every W3 declaration.
- **The versions in force.** The game object reports the world model's version through `game.declaration.world.version`. `Game` is left unchanged, beside W3. If the game object should gather the versions in force (C-P1.6, K-S1, the vector's) into one field, W4 or the K-S1 unit is the place for it.
- **Update names are not in `DeclaredNames`.** Only `kinds` and `world_event_kinds` are, as the brief says. So an action naming a move's update (C-K2.5) can't be checked by name through the seam yet. W5b or W6 may add a defaulted field under the ACE's 12:13 ruling (item 2).

## Round A (the fresh review's F2 to F6; F1 is the ACE's, in W3b)

- **F2, the game is frozen:** `world.py` accepts only tuples: the collections ("the {place} are a tuple"), the authority, a derived kind's inputs, an update's reads and writes, and the names `with_names` reads. The two planted messages now read "the kinds are a tuple" and "the moves are a tuple". New test `test_the_game_is_frozen_so_a_kind_with_a_list_authority_is_refused`: a list authority is refused, and the assembled fishery game hashes. A list of two world models is still refused as two (C-P1.1).
- **F3:** C-P1.1's two name bindings are `Binding` assembly checks (`part = "adapter"`), each refusing a held kind not in `names.kinds`. They are passed in `Declaration("fishery", bound, world=WORLD)`, and each is read once with `game.names`.
- **F4:** two plants. An observation update reading an undeclared kind is refused as "an update reads and writes declared kinds: world model (sounded, weather)". A forecast named like a move's update is refused as "a declared name is declared once: world model (harvest)".
- **F6 (default 10):** a tuple starting value has each of its numbers checked with `finite`. A mutable container (a list, dict, set or bytearray) is refused as "a starting value is frozen". Two plants cover these.
- **F5:** the C-P1.4 stand-in's wording, under Stand-ins above.

| Time | Run | Result |
|---|---|---|
| 12:55:55 | the round's tests against `HEAD`'s `world.py`, loaded from the scratchpad | red: 5 failed (the frozen test; the two reworded messages; the two starting-value plants). F3's rework and F4's two plants pass on `HEAD`, since they test behaviour that was there but untested |
| 12:55:49, re-run 12:56:58 | with the fixes | green: `test_base_world.py` 56 passed; the same run against `HEAD` still 5 failed |
| 12:57:33 | the suite; `tests/base`, `tests/conformance`, import graph, renames, module state; ruff; the identifier step; the count | green: 427 passed, 7 skipped, 175 xfailed; the suite unchanged (WP42 34, 8 open rows); clean; `thin_core_lines 984 of 14998` |

Size: 57 counted lines (`world.py` 12 and 9, `test_base_world.py` 31 and 5).

## Round B (the re-check's G1 and G2)

- **G1:** three plants pin the tuple-only sites: a list of kinds ("the kinds are a tuple"), a list payload ("a payload names declared kinds: world model (harvested)") and a list of derived inputs ("a derived kind names its inputs"). The messages are the ones PM15 gave.
- **G2:** the denylist of mutable containers is replaced with an allowlist over the start's leaves. `_leaves` opens tuples without recursion. The check refuses "a starting value is finite" when an int or float leaf fails `finite`, and "a starting value is frozen" when a leaf's type is not exactly `NoneType`, `bool`, `int`, `float` or `str` (`SCALARS`). Three plants cover `([1.0],)`, `collections.deque([1.0])` and `((nan,),)`.
- **This narrows a starting value** to exact scalars and tuples of them (nested tuples included). It is a revisable default under default 10. A game whose starting value needs another frozen form (a `frozenset`, say) is refused until the default is widened.

| Time | Run | Result |
|---|---|---|
| 13:00:04 | the six plants on round A's code | red: the three G2 plants failed. The three G1 plants passed on round A's code, and failed (all six red) with `(tuple, list)` put back at the three sites in a scratchpad copy, so they pin those sites |
| 13:00:14 | the allowlist | green: `test_base_world.py` 62 passed |
| 13:00:48 | the suite; `tests/base`, `tests/conformance`, import graph, renames, module state; ruff; the vocabulary and identifier steps; the count | green: 433 passed, 7 skipped, 175 xfailed; the suite unchanged (WP42 34, 8 open rows); clean; `thin_core_lines 998 of 14998` |

Size: 29 counted lines (`world.py` 18 and 4, `test_base_world.py` 7 and 0).
