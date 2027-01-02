# WP42-W3: trace

The rules (WP42's W3 row; D-4; defaults 3, 4, 6, 11 and 12), for PM15. Worktree `../byoo-wt/WP42-W3`, branch `WP42-W3`, from `dev` at `de8461d12` (after gate pm15-48). Started Sat 02 Jan 2027, 12:43 (`TZ=America/New_York date`). W2 ran beside it; its merge and the ACE's ruling on a declaration with no world model or no rules follow as W3b, on this branch (PM15's call).

## What is built

- `src/byoo/rules.py` (D-4):
  - `Position`: a stage, an AICC step (`aicc`) and a status; exactly those three fields (C-P2.3).
  - `Lifecycle`: a name, stages and an entry position (C-P2.1, C-P2.10).
  - `Loop`: the stage it sits in and its steps, `aicc` (C-P2.1, C-P2.2).
  - `Guidance`: a strength of the six in `STRENGTHS` and the condition it names (C-P2.5). This is base defect 24's field: `Action.guidance` holds every item, and the MUST and SHOULD items are the guards.
  - `Action`: a name, afforded positions and guidance.
  - `EventKind`: a name and its payload's field names, with no trigger (C-P2.9).
  - `Rules`: blocks, actions, event kinds and deviation places, each place a name.
  - `names_of`: the names the rules give `DeclaredNames` (stages, aicc, actions, conditions, process_event_kinds, places).
  - `refusals_of(rules, names)`: every refusal, in the order read. It reads only the fields W1's `DeclaredNames` has and never raises on a fault.
  - `afforded`: the actions an assembled rules part affords at a position. A step or status left none holds at any.
- `game.py`: `Declaration.rules`, none by default, in one marked block of three lines (the import, a comment and the field).
- `assembly.py`: `_names` reads the rules' names, and `check` extends its refusals with the rules'. Each touch is one line marked `WP42-W3`, because the import must sit at the top and the hook inside W1's two functions. Nothing of W1's is renamed or reflowed.

### The refusals, each naming the part `rules` and declared names or places, never a value (LR-6)

- C-P2.1: a third block form.
- C-P2.2:
  - a loop outside a stage, naming the stage;
  - a lifecycle inside a step, naming the stage and the step's place;
  - an AICC step that is a stage;
  - a position whose step is not in its stage's loop.
- C-P2.3:
  - a value in a position's place that is not exactly a `Position` (a subclass carrying a `record` field);
  - a status that is not one name (per record), or a status with no step.
- C-P2.4: any name the rules declare that is a role, domain kind, domain event kind, metric, metric rule or coupling of the other parts. This covers stages, steps, actions, conditions, event kinds and their payload fields, places and lifecycle names.
- C-P2.9: an event kind in another form (one carrying a trigger), and a duplicate event kind name. C-P2.4's ledger trigger is the same refusal.
- C-P2.10:
  - a lifecycle's entry outside its own stages;
  - an entry at which no action is afforded. The start action is an ordinary action afforded at the entry, with no form of its own.
- C-P2.5 (form only):
  - a guidance item of an unknown strength;
  - an item not in the guidance form.
- The seam's refusals: a name that is not exact text, a name declared twice, and a collection that is neither a tuple nor a list.

### Names and calls (recorded here as the brief asks)

- **The position's AICC field is `aicc`.** The identifier check retires `step`, so default 3's `aicc_step` can't be used. `aicc` is the glossary's and the contracts' name of the loop (the AICC loop; LB5, LR-5), and it is the name W1 gave `DeclaredNames.aicc`. So one word names a step's place in a position, a loop's steps and the declared names. A loop's steps are `Loop.aicc` for the same reason.
- **The other parts' names** are read from `DeclaredNames` (roles, kinds, world_event_kinds, metrics, metric_rules, couplings). A world event kind is read from `world_event_kinds`, as the brief says. C-P2.4's "plant each in turn" is a name of another part declared in the rules, as C-K5.1's and M-3's test forms read the same words.
- **Left out of the rules, by C-P2.4 and C-K2:**
  - the declared reads of a condition;
  - an action's writes.
  D-4 lists both. But they name domain kinds, which C-P2.4 keeps out of the process. C-P2's interface gives "which facts a condition observes" and "what a stage or step may write" to C-K2, and math-spec G-1 puts the declared writes there too. So they are C-K2's entries (W5b). The ACE's reading of D-4 (WP42-decisions): they go to W5b's moves.
- **Defaults taken:**
  - a status needs a step (C-P2.3: "a step with its status");
  - a lifecycle's entry must afford an action, or no case can start there (C-P2.10);
  - stages are unique across lifecycles, because a position names no lifecycle;
  - steps are unique within a stage, and may repeat across stages (the four AICC steps recur).

## Clauses and their tests

| Clause | Test (`tests/base/test_base_rules.py::`) |
|---|---|
| C-P2.2 | `test_c_p2_2_a_loop_outside_a_stage_and_a_lifecycle_inside_an_aicc_loop_are_each_refused_naming_it`, `test_c_p2_2_two_games_joined_by_a_guard_on_the_other_games_state_each_assemble` |
| C-P2.3 | `test_c_p2_3_a_case_position_is_a_stage_its_aicc_place_and_status_and_no_per_record_status_is_declared`, `test_c_p2_3_cases_at_different_positions_report_each` |
| C-P2.4 | `test_c_p2_4_a_role_kind_metric_or_other_parts_name_in_the_rules_is_refused_naming_it` (six, the first a deviation place with a role's name), `test_c_p2_4_the_rules_forms_have_no_field_for_a_role_kind_metric_trigger_or_other_part`, `test_c_p2_9_c_p2_4_a_duplicate_event_kind_and_a_trigger_field_are_each_refused_naming_the_rules` (the ledger trigger) |
| C-P2.9 | `test_c_p2_9_c_p2_4_a_duplicate_event_kind_and_a_trigger_field_are_each_refused_naming_the_rules` |
| C-P2.1 (assembly refusal only; closes in WP45) | `test_c_p2_1_a_third_block_form_is_refused_at_assembly` |
| C-P2.10 (assembly refusals only; closes in WP45) | `test_c_p2_10_a_lifecycles_entry_is_one_of_its_stages_and_affords_a_start_action` |
| Defect 24 (the guidance field) | `test_defect_24_each_action_carries_its_guidance_with_a_strength_and_an_unknown_strength_is_refused` |

Other tests in the file:
- the game object holding the rules and their names;
- a position's stage and step;
- malformed parts refused, never raised;
- every refusal at once, with no value shown.

Registry: C-P2.2, C-P2.3, C-P2.4 and C-P2.9 move to `passing` with subject `base`, each naming its tests, with no `closes`. Their `n6` field is kept as it was.

## Stand-ins (test support)

- **The other parts' names in C-P2.4's test** are hand-built `DeclaredNames`: roles (W5a), kinds and world event kinds (W2, merged after this commit), metrics and metric rules (W4), and couplings (W5b). The clause's test form needs only that a name of another part, declared in the rules, is refused. The world model's half now runs end to end through `check` (W3e): a world kind `stock` against a rules place `stock`, and a world event kind `harvested` against a process event kind `harvested`, each refused twice, under C-P1.4 (part `world model`) and C-P2.4 (part `rules`), both kept (the ACE). Roles, metrics and couplings join through `check` as W4, W5a and W5b build them.
- **C-P2.3's cases** are three hand-built `Position` values. They stand in for the cases WP45 holds.
- **C-P2.2's two-game fixture** is two rules declarations that each assemble. One guard names a condition on the other game's state. What that condition reads is C-K2's entry (W5b), and the guard names only the condition, as C-P2.5 says.

## Reuse (R-16)

- **`spec/`:**
  - `functional/base.py::Pos`: stage, step and status, renamed `aicc` and narrowed to one status name.
  - `Action.afforded_at`: affordance by stage, with the step and status matched where given, becomes `_holds`.
  - `logical/declarations.py::Action`: its `guards` pairs of a strength and a condition name become `Guidance` over all six strengths, which is defect 24's field.
  - `Condition`: named only. Its `reads` are C-K2's.
  - `Undetermined` and `Hooks` are run-time and execute forms (WP45), so they're not carried.
  - `EventKind`: the name and payload are kept. Its trigger fields are the ledger's, C-P2.9's refusal.
  - `logical/listing.py` and `components.Row`: a row reads the action's guidance apart from the plays (C-B5.3), which `Action.guidance` holds for WP45.
- **The closure** (`fishery/declared.py`):
  - `Lifecycle`, `Loop`, `BLOCKS` and `check_blocks` give the two blocks and their refusals: a third form, a loop outside a stage, a step that is a stage, an entry with no start.
  - Its `Lifecycle.inside` field, which existed only to be refused, is replaced by a lifecycle value refused where a step stands.
  - `check_blocks` raised on the first fault. Here every fault is gathered.
  - `PLACES` gives the places as names. `check_places` is C-K1.6's grant check (W5a), so it's not carried.
- **The first mission** (`git show f2d8fcec7685:`):
  - `process/ontology.py`: frozen, typed declarations as tuples.
  - `process/guard.py`: a repeated name refused, here through the seam's `read_names` and `_once`.
  - `tests/process/test_assembly_process.py`: one broken instance per refusal, each the only refusal raised, with its words asserted.
  - `StatusScheme` (a status per record type) is what C-P2.3 and CN-14 fold into a step's status, and it is the shape the per-record refusal turns away.

## Runs

| Time | Run | Result |
|---|---|---|
| 12:45:12 | `tests/base/test_base_rules.py`, before `rules.py` | red: collection error, no module |
| 12:46:13 | `rules.py`, with `game.py`'s and `assembly.py`'s blocks; `tests/base/` | green: 232 passed |
| 12:46 to 12:49 | trimmed to the 600 stop (the place-name and action-name overlap check, and its test, dropped: not needed, since the closure declares each place as an action of its own name); identifier names freed of `step`; ruff | green: `tests/base/` 229 passed; ruff check and format clean; vocabulary and identifier steps clean |
| 12:49:41 | registry and inputs edits; `tests/conformance/` | green: 40 passed, 7 skipped, 178 xfailed |
| 12:50:19 | the suite; import graph, renames, module state; the count | green: 125 passed |
| 12:51 | the records tests | 213 passed |

## The suite and the count

`uv run --frozen pytest -q -rxs -m conformance tests` at 12:50:

```
208 clauses
by status: failing 181, not runnable 7, passing 20
by closing package or phase: WP42 37, WP43 12, WP44 35, WP45 63, WP46 29, WP47 4, WP48 1, custodian 7
by subject: base 9, spec 199
by package, of the inputs open in phase 4 (R-10): WP42 7, WP43 4, WP44 11, WP45 24, WP46 11, WP48 1
136 passed, 7 skipped, 4489 deselected, 198 xfailed
```

`scripts/count_core.py`: `thin_core_lines 1063 of 14998` (753 at `de8461d12`), outside the core `stores 1`, no dependencies.

## Inputs rows

- **Closed:** S2 F2 (c) and 24, each with `commit: TBD` for PM15 to fill at the gate.
- **Row 33 is left open.** Its kinds half is W2's and is not in this commit, so PM15 closes it at the gate on WP42's share, with the comment naming C-P1.8 (WP44).

## Size

603, counted as additions plus deletions over code, tests and data: `rules.py` 305, the test 279, `game.py` 3, `assembly.py` 4, `registry.yaml` 8, `inputs.yaml` 4. PM15 took it as within "about 600".

## The merge of W2 (PM15's go)

`f4bfb6de5` merges `012641d45` (WP42-W2) with `--no-ff`. It had two conflicts, both resolved by keeping both sides:

- **`game.py`:** both imports kept. `Declaration` holds `world` (W2's block) and then `rules` (W3's block).
- **`assembly.py`:** `_names` now builds the rules' names, `DeclaredNames(**names_of(rules))`, and passes them through W2's `with_world`. Both `refusals.extend` lines stay where each unit put them.

`registry.yaml` and `inputs.yaml` merged with no conflict. After the merge, `tests/base`, `tests/conformance` and the import graph gave 411 passed, 7 skipped, 171 xfailed (12:51:58), and ruff and the identifier check were clean.

## W3b: a game has a world model and rules (the ACE's ruling; PM15's unit on this branch)

- **`assembly.py`:** one marked block after the names are read. A declaration with no world model is refused as "a game declares a world model", naming the part `world model`. One with no rules is refused as "a game declares its rules", naming the part `rules`. Both are reported together. W2's review round leaves the no-world refusal here (PM15).
- **`tests/base/base_minimal.py`:** the shared least parts, as test support.
  - `WORLD`: a world model of no kinds, at version 1.
  - `RULES`: one lifecycle of one stage and the start action afforded at it.
  - Test modules in `tests/base` import it by basename, as `tests/logical` imports its helpers. It adds no `__init__.py` or `conftest.py` (default 4).
- **The tests:**
  - every declaration in `test_base_assembly.py`, `test_base_world.py` and `test_base_rules.py` carries both parts;
  - `test_base_rules.py` declares through `declaring(rules)`;
  - W1's first test, renamed `test_a_declaration_of_the_least_parts_assembles_to_a_frozen_game_object`, and its check-call test now expect the least rules' names.
- **New tests:** `test_a_declaration_with_no_world_model_is_refused_naming_the_part` and `test_a_declaration_with_no_rules_is_refused_naming_the_part` (both missing: both refusals).

| Time | Run | Result |
|---|---|---|
| 12:53:22 | the two new tests, with every other declaration given both parts | red: 2 failed, 280 passed |
| 12:53:29 | the refusal block | green except one declaration the rewrite had missed (a wrapped call): 1 failed |
| 12:53:44 | that declaration through `declaring` | green: `tests/base` 282 passed |
| 12:54 | the suite; `tests/conformance`, the import graph, renames, module state and unique basenames; ruff; the vocabulary and identifier steps; the count; the records tests | green: 168 passed, 7 skipped, 171 xfailed; clean |

The suite at 12:54, on the merged branch:

```
208 clauses
by status: failing 174, not runnable 7, passing 27
by closing package or phase: WP42 30, WP43 12, WP44 35, WP45 63, WP46 29, WP47 4, WP48 1, custodian 7
by subject: base 16, spec 192
by package, of the inputs open in phase 4 (R-10): WP42 6, WP43 4, WP44 11, WP45 24, WP46 11, WP48 1
168 passed, 7 skipped, 4510 deselected, 191 xfailed
```

Count: `thin_core_lines 1299 of 14998` (1292 at the merge), no dependencies. W3b's size is 99. The numstat first sent said 97, because it counted `base_minimal.py`, then untracked, as 10 lines, not 12.

## W3c: tuples only, and C-P1.4 end to end (PM15's round; the ACE's ruling)

- **`declared.py::read_names` takes a tuple only** (W2's review: a list lets a mutable value into the frozen game). Anything else, a list among them, is refused as "names are a tuple" at its place. W1's `_COLLECTIONS` is gone.
- **The rules' own collections take tuples only too:** blocks, steps, actions, afforded positions, guidance and event kinds go through `_seq`, and the names through `read_names`. Anything else is refused as "a collection is a tuple" at its place.
- **Tests:**
  - W1's `read_names` test gains a list, which is refused;
  - the rules' malformed-part test gains a list of places, refused as "names are a tuple";
  - the rules' actions given as a list are refused as "a collection is a tuple".
- **C-P1.4, end to end:** `tests/base/test_base_rules.py::test_c_p1_4_a_world_kind_named_for_a_stage_of_the_rules_is_refused_through_check_naming_the_world_model`. A world model whose kind is named `open`, one of the rules' own stages in the same declaration, is refused through `check`, naming the part `world model` and the name. The refusal is W2's check. The test shows it reads the rules' real stages through the names assembly gathers, not hand-built ones. It passed when first run, since W2's check and W3's names were both already in the branch; the rules' own C-P2.4 refusal of the same name also fires.

| Time | Run | Result |
|---|---|---|
| 12:56:30 | the tuple-only assertions and the C-P1.4 test | red: 4 failed (the tuple-only cases); C-P1.4 green |
| 12:56:39 | `read_names` and `_seq` take tuples only | green: `tests/base` 284 passed |

## W3d: the review's round A (F1 to F3, F6, F7)

The fresh review of `67e817be4` found merge after fix rounds. Round A:

- **F1, tuples only (rest).** The malformed-part test gains a list in each place that takes one: blocks, event kinds, an action's afforded positions and its guidance. It also gains a `Rules` subclass, refused as not the rules' form. The first test checks that the game holding the rules hashes.
- **F2, an empty block.** A lifecycle with no stages and a loop with no steps are each refused as "a block has stages or steps (C-P2.1)", naming `blocks[k]`, as the closure's `check_blocks` does. New test: `test_c_p2_1_an_empty_block_is_refused`. The empty lifecycle's entry is also refused as outside its stages.
- **F3, four checks pinned.** `test_a_stage_an_aicc_name_or_a_lifecycle_name_declared_twice_or_a_lifecycle_named_for_a_role_is_refused` pins four checks that survived mutation:
  - a stage in two lifecycles;
  - a step repeated in two loops of one stage;
  - a lifecycle name declared twice;
  - a lifecycle named for a role.
  The malformed-part test pins the `Rules` subclass.
- **F6.** `game.py`'s module docstring, `Declaration`'s docstring and the two field comments now say the world model and the rules are required, and that `None` is refused at assembly.
- **F7.** W3b's size is corrected to 99 above.
- In the every-refusal test, the loop outside a stage is given a step, so it keeps one refusal.

| Time | Run | Result |
|---|---|---|
| 13:05:58 | the new tests and cases | red: the empty block (1 failed); the other new cases pin existing checks and pass |
| 13:06:21 | the empty-block refusals; `tests/base`, `tests/conformance` | green: 342 passed, 7 skipped, 171 xfailed |
| 13:06:47 | `game.py`'s wording, trimmed to keep the round under 60; ruff | green; clean |

Size: 59 (`game.py` 10, `rules.py` 4, the test 45).

## W3e: the review's round B (F4, F5, the empty rules; game.py's docstring)

- **F4, C-P2.4 end to end:** `test_c_p2_4_a_world_kind_and_event_kind_clashing_with_a_place_and_an_event_kind_are_refused_by_both_parts`. A world kind `stock` clashes with a rules place `stock`, and a world event kind `harvested` with a process event kind `harvested`. Through `check`, each clash gives two refusals, one under C-P1.4 (W2's) and one under C-P2.4 (W3's), and both are kept (the ACE, item 6). W3c's C-P1.4 test now expects both refusals exactly. Both passed when first run: each part's check already read the other's names through assembly, so the tests pin the behaviour.
- **F5, a default (C-P2.10):** an entry at a stage that holds an AICC loop must name its step. If it doesn't, it's refused as "a lifecycle's entry names a step of its stage's AICC loop (C-P2.10)", naming the lifecycle and the stage. Test: `test_c_p2_10_an_entry_at_a_stage_holding_an_aicc_loop_names_a_place_in_it`.
- **The empty rules (the ACE, item 1):** rules whose blocks are a tuple with no lifecycle are refused as "the rules declare a lifecycle (C-P2.1)", naming the part `rules`. Test: `test_c_p2_1_rules_with_no_lifecycle_are_refused_naming_the_part`, which also carries the actions-as-a-list case moved out of the malformed-part table. A world model with no kinds still assembles (`base_minimal.WORLD`), and `base_minimal.RULES` has a lifecycle.
- **`game.py`:** the module docstring no longer says "At WP42-W1". It says the world model and the rules are both required.
- **Deferred to round C (cut to keep W3e under 60, reported to PM15 now):**
  - F8, C-P2.4's test parametrized by the expected name;
  - C-P2.9 (the ACE, item 4), an event kind's name apart from every other name of the rules.
  Both were written, shown red and green, and taken out. The round came to 109 with them in.

| Time | Run | Result |
|---|---|---|
| 13:10:14 | the new tests, with F8 and C-P2.9 | red: 3 failed (the empty rules, the entry's step, C-P2.9); the F4 and C-P1.4 tests green |
| 13:10:26 | the code | green: 345 passed, 7 skipped, 171 xfailed; 109 lines |
| 13:10:47 | F8 and C-P2.9 taken out for round C | green: `tests/base`, `tests/conformance` 344 passed, 7 skipped, 171 xfailed |

## W3f: the review's round C (F8, C-P2.9 across the rules' names)

- **F8:** C-P2.4's test is parametrized by the expected name and asserts the one refusal exactly. It passed when first run: it pins the current behaviour more tightly.
- **C-P2.9 (the ACE, item 4):** an event kind's name must be unique across every name of the rules, matching W2's C-P1.5. It may not reuse a lifecycle, stage, step, action, condition or place name, and one that does is refused as "a declared name is declared once", naming it. The deviation places are now read before the event kinds so that they join that set. Payload field names stay local to their event kind. Test: `test_c_p2_9_an_event_kind_is_named_apart_from_every_other_name_of_the_rules`, with an action, a stage, a condition and a place reused.

| Time | Run | Result |
|---|---|---|
| 13:13:39 | F8 and the C-P2.9 test | red: C-P2.9 (1 failed); F8 green |
| 13:13:47 | the event kinds read against the rules' other names | green: `tests/base`, `tests/conformance` 345 passed, 7 skipped, 171 xfailed |

## W3g: the re-check's one pin

C-P2.9's test now also reuses the lifecycle name `season` and the step `ask` as event kinds, and each is refused as "a declared name is declared once". At 13:17 the two mutants that had survived each made the test fail:
- `named` built without `self.every`, the lifecycle names;
- `seen` without the loops' steps.

With `rules.py` restored, `tests/base` and `tests/conformance` passed: 345 passed, 7 skipped, 171 xfailed. Size: 4.
