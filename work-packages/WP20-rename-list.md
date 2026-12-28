# WP20: the rename list

RENAME IN PROGRESS

What the vocabulary applied to the specification, its tests and the records renames, to what, by which rule, and which test ids are re-id'd. Scope: `WP20-scope-of-work.md` (D-1). Skeleton written by unit W0, and the ACE's decisions of Mon 28 Dec 2026, 03:17 and 03:30 written in on Mon 28 Dec 2026, 03:38 (New York); later units add the rows of the test-id table and the totals.

Reference commit Q2: `5637f533c1948453c9b321489eddae00529d74fc`, the `dev` head unit W0 branched from: the last state of the specification, tests and records before the renaming. The ACE named `7c6aaec2` or the `dev` head; this is the `dev` head, `5637f533`, which is `7c6aaec2` plus two commits that change only `work-packages/` records (WP19's acceptance and WP20's briefs): `spec/`, `tests/` and the design set read the same at both.

**How to read old code.** Everything the renaming changes is at Q2: `git show Q2:<path>` prints a file (read it with the full hash above in place of `Q2`), `git ls-tree -r --name-only Q2 -- <folder>` lists a folder, and `git grep -w -F -c <term> Q2` counts a term's lines per file.

**The baseline.** `WP20-baseline-ids.txt` holds the 2,191 test ids that `uv run --frozen pytest --collect-only -q tests` collects at Q2 (the whole `tests/` tree), one per line, in collection order. It is read through the rows of 'Test ids'; the ids of this package's own checker, `tests/scripts/test_rename_list.py`, are outside the comparison, and so are the ids of the whole test files that other packages created after Q2, which the checker's exemption table names by file with the package that made each (`test_documentation_scope.py`: the documentation scope record, WP21; `test_vocabulary_identifiers.py`: unit W1; `test_rename_tools.py`: unit W2), each of which still faces the vocabulary check; the baseline is never refreshed.

**What checks the list.** `tests/scripts/test_rename_list.py` (its checks are in `tests/scripts/rename_list_checks.py`) reads the table, the calls, the files rules, the census and the test-id rows against git, the glossary and the collected tests. The check that the ids collected equal the baseline as the rows map it is skipped while the marker line `RENAME IN PROGRESS` stands in this header; the last unit removes the line and the check runs. The section 'Kept hits' lists each retired word that stays in a string, a docstring or a comment, and a check in the same file holds each term that has rows to the tree (`uv run python tests/scripts/rename_list_checks.py`).

**How a row is written.**

- Rename table: Old, the name in backticks; New, the decided replacement in snake_case and backticks (the case form of the old name follows it: a class's name in CamelCase), or, where the decision is by sense, one name for each sense as `` `name` (sense); `name` (sense) `` (each unit sorts a hit by sense and applies the name of its sense; a name kept is written as itself), or `retired` for the one row whose name goes with no replacement (kind `verbose`); there is no open row; Glossary row, the row of section 9 or 8 of `notes/mission-2/glossary-draft.md` in the writer's words; Kind, one of `every sense`, `one sense`, `avoid`, `picture`, `verbose`; Kept senses, the glossary's senses that stay with their reason, or `-`; Call, `-` or the calls (comma-separated) that bear on the row.
- Calls for the ACE: the call's id, the question, each option with its count of whole-word lines at Q2 in `spec/`, `tests/` and the design set, in that order, as `` `word` spec/tests/design `` (the options and counts stay as the record of what was weighed), and the decision, written `DECIDED`, the time and the file that records it, then the decision.
- Files: each tracked file at Q2 matches exactly one rule (a glob: `**` any run, `*` a run inside one folder); the design rules are the design set, listed by path from the previous carve list's table 'Records: design or history'.
- Census: for each term, its role (`retired`, `avoid`, or `replacement` for a new name), and the whole-word lines in the four groups, the names in the syntax trees of the `.py` files of `spec/` and `tests/` (a name is read as lower-case words split at underscores, digits and case changes; a term hits a name when its words are a run of the name's words; a file's name counts once), and the baseline ids that name it. Line counts are case-sensitive and names are not, so `Plant` and `plant` have one names column.
- Kept hits: one row per (file, term) of a term that a unit lists: the unit, the file, the term, the count of whole-word lines left in the file, and the reason in words.
- Test ids: one row per id that is re-id'd, the old id (in the baseline) and the new id (collected now) in backticks, and the unit that did it.

## Rename table

One row per name that section 9 changes and per word of section 8 that has a code form (a name in the syntax trees of `spec/` or `tests/`), with the scope's picture words, `Port` and the ACE's `verbose` call. The identifiers come from the glossary's own entries and the ACE's decisions of Mon 28 Dec 2026, 03:17 and 03:30 (`WP20-decisions.md`); a row whose glossary words are alternatives names one word for each sense. Sorting each hit by sense, and renaming where it carries the retired sense, is each unit's, against this table.

| Old | New | Glossary row | Kind | Kept senses | Call |
|---|---|---|---|---|---|
| `step` | `resolve` | 9: `step` is resolving a move | every sense | ordinary English in prose: the glossary's own *stage* row speaks of 'a step in a process' | - |
| `land` | `actuate` | 9: `land` is actuation | every sense | the ordinary verb in prose, where no actuation is meant | - |
| `observe` | `observation` (the seam that takes a reading into the state of play); `reading` (what a sensor returns) | 9: `observe` is 'reading, then observation' (two words, one code name) | every sense | the glossary's own verb in prose: the world is what the game 'can only observe and actuate'; *observability*, *observation* | 5b |
| `ClassDecl` | `game_declaration` | 9: `class`, `ClassDecl` is 'game; a game's declaration' | every sense | - | - |
| `pairing` | `world_model_and_rules` | 9: pairing is 'a game's world model and rules' (a phrase of two parts, spelt out) | every sense | the vocabulary check's quoted subject: the outside packages the import rule forbids (`scat_tools`, `ant_entry`, `agentic_entry`, `glossary_entry`, `byoo_registry`, the bracketed ids of `test_the_base_imports_none_of_the_pairings_or_entries`) keep their names; the test names `test_imports_of_a_pairing_or_of_the_domain_from_the_process_are_hits` (`tests/test_check_vocabulary.py:393`) and `test_the_base_imports_none_of_the_pairings_or_entries` (`:415`, six ids with the singular) take the spelt-out words, by their unit, as does the docstring at `:6`; the plural `pairings` is a word the census does not count (whole word), and goes with the singular | 5d |
| `waiver` | `warning` | 9: `tier, waiver` is 'none: a guard's strength (MUST, SHOULD) and a warning'; `waiver` takes the warning | every sense | a first-mission module path or name quoted as the record's subject: the five hits in `spec/physical/replaces.yaml` (`tiers/waiver.py`, the waiver ledger of the removed `tiers/ledger.py`) name code that no longer exists and are kept with that reason; every other hit is a warning and is renamed | - |
| `tolerance` | `acceptable_range` | 9: tolerance is 'acceptable range' | every sense | a numeric tolerance that an outside interface names (`pytest.approx`, `math.isclose`) | - |
| `processor` | `oracle` | 9: processor is 'oracle' | every sense | -; the row `oracle` below renames the old sense of that word, so a unit applies the two in one pass, by sense | - |
| `tracking` | `ledger` (a record kept over time); `case_state` (the state of each case) | 9: tracking is 'the ledger, or the state of each case' (two alternatives, by sense) | every sense | - | 5c |
| `plant` | `world` (the world, where no local `world` exists in the scope); `emulated` (the emulated world in test support, and wherever a local `world` exists) | 9: plant is 'the world; in test support, the emulated world behind emulated hookups' | every sense | -; the lower-case `plant` of `tests/support/` and its users is the emulated world: 10 of the 25 files that name it also name a `world` (`spec/functional/examples/game.py` and nine in `tests/`), so there the unit takes `emulated`, never `emulated_world` (the factory of `tests/support/world.py`) and never `world` over a local; the unit that meets a collision picks and says which in its commit | - |
| `Plant` | `emulated_world` | 9: the same row, in test support: the class becomes `EmulatedWorld` (the factory `emulated_world` of `tests/support/world.py` already has the snake form) | every sense | - | - |
| `Outcome` | `move_result` | 9: `Outcome`, for a move's result, is 'result'; the glossary's *result* is the one word, and `Result` already exists at Q2 | every sense | `Result` and `result`, the reply's datum, which keep their names | 5a |
| `domain ontology` | `world_model` | 9: domain ontology is 'world model' | every sense | - | - |
| `process ontology` | `rules` | 9: process ontology is 'rules' | every sense | - | - |
| `event log` | `logs` | 9: event log is 'logs' | every sense | - | - |
| `answer` | `move_result` | 9: answer, for a move's result, is 'result'; *answer* is kept for an oracle's reply | one sense | an oracle's reply: the glossary's *oracle* row ('a question in and an answer out'); the oracle's per-item value `Finding` becomes an `answer` (row `finding`) | 5a, 5f |
| `outcome` | `move_result` | 9: `Outcome`, for a move's result, is 'result'; *outcome* is kept for the world | one sense | what happens in the world as participants experience it: the glossary's *outcome* row | 5a |
| `oracle` | `measure` | 9: oracle, for a metric's loss functions, is 'measure, computed from the state of play' | one sense | machines outside the game's own machinery: the glossary's *oracle* and *hookup* rows | - |
| `query` | `question` | 9: queries, for an oracle's inputs, are 'an oracle's question' | one sense | looking something up inside the game: the glossary's *query* and *action* rows | - |
| `queries` | `questions` | 9: the same row, in the plural | one sense | the same: a read is a query, inside the game | - |
| `class` | `game` | 9: class, `ClassDecl` is 'game; a game's declaration' | one sense | a class of things in the ontology the user brings (the glossary's *The name*, Gruber's sense); Python's own `class` keyword | - |
| `instance` | `deployment` | 9: instance is 'deployment' | one sense | one instance of something to handle: the glossary's *case* row; Python's `isinstance` | - |
| `logging` | `ledger` | 9: `logging`, for the ledger slot, is 'ledger' | one sense | *logs*, the custodian's records (the glossary's *logs* row); the standard library's `logging`, an outside interface; `.logging` takes the kinds table's one sense, the ledger slot | - |
| `loss` | `metric` (a loss, a loss vector); `measure` (a quantity not conditioned to compare) | 9: loss, loss vector is 'metric, metrics'; the glossary adds 'measure for a quantity not conditioned to compare', a sense each hit is sorted by | one sense | - | - |
| `surface` | `adapter` | 9: surface, for the MCP and command-line adapter, is 'the MCP and command-line adapter' (a phrase) | one sense | *governance surface*, which the row leaves unaffected (the glossary's own entry); the first mission's package name `byoo-surface`, which is not a live package (`MISSION-2.md:192`, 'No `byoo-surface`') and appears only as a path in `spec/physical/component_map.py`, kept as the record's subject | 5i |
| `permit` | `admissible` (a check of the state of play alone); `permissible` (the check that adds the role, and the decision that passed it) | 9: permit is 'admissible and permissible' (two words, by sense) | one sense | - | 5e |
| `finding` | `answer` (an oracle's per-item value); `fault` (only where a refusal's fault is meant) | 9: finding is 'the fault a refusal names' (a phrase, and `fault` is a name in use) | one sense | the requirements records' findings (FND-n), a kind of record the glossary does not touch | 5f |
| `proposal` | `move` | 9: proposal is 'move' | one sense | a proposed revision to a game: the glossary's *game designer*, *rules of change* and *revision* rows | - |
| `tier` | `tier` (a level of abstraction: abstract, concrete, bound; kept); `certainty` (a component map row's certainty: firm, likely, possible); `certainties` (its plural, `TIERS`) | 9: `tier, waiver` is 'none: a guard's strength (MUST, SHOULD) and a warning'; `tier` has three senses in code, a level of abstraction, a certainty, and a SCAT term | one sense | a level of abstraction (`Tier.ABSTRACT`, `Tier.CONCRETE`, `Tier.BOUND`, the requirements' `tier` field, `spec/logical/board.py`) is kept and defined in the records' glossary; the first mission's SCAT tier in `tests/test_check_sh.py` (a docstring and the test `test_nothing_of_the_scat_tier_is_left_in_the_script`) and the synthetic term `tier 1` in `tests/test_check_vocabulary.py:268` are read by sense by their units: a SCAT word is an outside interface's name, kept with that reason, and a synthetic term is data | 3 |
| `seat` | `role` (a role at a stage, with its stage beside it); `listing` (its view, the seat view) | 9: seat is 'a role at a stage, whose view is the listing' (a phrase, by sense) | picture | the picture's row in `crew-stations.md`, kept there as the picture's own word | 4, 5g |
| `knob` | `action` | 9: knob is 'action' | picture | the picture's row in `crew-stations.md`, kept there as the picture's own word | 4 |
| `panel` | `listing` | the scope's picture words; the glossary gives panel no replacement, and call 5h gives `listing` | picture | the picture's row in `crew-stations.md`, kept there as the picture's own word | 4, 5h |
| `instrument` | `listing` | the scope's picture words; the glossary gives instrument no replacement, and call 5h gives `listing` | picture | the picture's row in `crew-stations.md`, kept there as the picture's own word | 4, 5h |
| `interlock` | `guard` | the scope's picture words; the glossary gives interlock no replacement, and call 5h gives `guard` | picture | the picture's row in `crew-stations.md`, kept there as the picture's own word | 4, 5h |
| `verbose` | retired | the setting is gone from the specification and the word is retired as a code name: the ACE's call OD1 of Sun 27 Dec 2026, 19:26 (`WP19-decisions.md`: the setting and the `verbose` arguments go, the block stays droppable) and WP19's acceptance of Mon 28 Dec 2026, 02:51 (the same file: the one-binding check's pattern would miss a name such as `with_verbose`, so WP20's terms file lists `verbose` as retired, with the block's own names as its allowed exceptions); W0's brief carries that instruction | verbose | the block's own names `verbose persistence` and `verbose_store`, the allowed exceptions | - |
| `Port` | `port` | 8: socket, port is 'slot'; a block's `Port` (`spec/functional/model.py:108`) is a typed connection point, a structural sense that row does not cover | avoid | kept as a block's typed connection point (`source_port`, `target_port`, `WrongPortError`); `socket` has no code form and is read by sense in prose, as the block or the slot | 1 |
| `port` | `port` | 8: socket, port is 'slot' (an interface to a store, to most readers a network port) | avoid | kept where a block's connection point is meant; a network port or an interface to a store is read by sense in its unit | 1 |
| `operator` | `player` (inside the game: a role's holder, an actor); `participant` (outside the game: a person who reports on the world) | 8: operator is 'participant, player' | avoid | an example's own role name, which is data: its unit renames it with the reason, or keeps it with the reason | 2 |
| `measurement` | `reading` | 8: measurement, for a sensor's output, is 'reading' | avoid | *measure* and *metric*, which the glossary keeps (a measurement that is not a sensor's output is sorted by sense in its unit) | - |
| `cause` | `laws_of_motion` (a cause in the world's dynamics); `actuation` (what a move does to the world) | 8: cause, effect is 'laws of motion; actuation, then observation' (alternatives by sense) | avoid | a name that an outside interface owns is kept as a row with that reason | 5j |
| `effect` | `actuation` (what a move does to the world); `observation` (what is read after it) | 8: cause, effect, as above | avoid | the same | 5j |
| `policy` | `rules` (the rules, or governance's decisions); `role` (what a participant holds); `goals` (what a player seeks); `revision` (a change to a game) | 8: policy, for the rules or governance's decisions, is 'rules, role; goals, revision' (alternatives by sense) | avoid | a player's way of choosing: the glossary's *policy* row; the standard's block role `Role.POLICY`, an outside interface's name, kept with that reason | 5j |
| `protocol` | `mcp` (the Model Context Protocol); `rules` (an agreed way of working) | 8: protocol is 'MCP; rules' (alternatives by sense) | avoid | MCP's own protocol (the glossary's row); `typing.Protocol`, an outside interface | 5j |
| `control` | `governance` (what constrains a game); `actuation` (acting on the world); `controllability` (whether a state can be reached) | 8: control, on its own, is 'governance; actuation; controllability' (alternatives by sense) | avoid | *control system* and *distributed control system*; the standard's block role `Role.CONTROL`, an outside interface's name, kept with that reason | 5j |
| `model` | `world_model` (the world as a game holds it); `analysis` (the designer's analysis) | 8: model, on its own, is 'world model; the designer's analysis' (alternatives by sense) | avoid | *world model*, which the glossary defines | 5j |
| `system` | `control_system` (where a control system is meant) | 8: system, on its own, is 'the precise term' (control system, or name what is meant) | avoid | *control system*, *distributed control system*; `SystemIR`, an outside interface's name; where neither fits, the unit names what is meant (a game, a deployment, an oracle) and says so in its commit | 5j |
| `score` | `metric` (a measure of play); `state_of_play` (how play is going) | 8: win, score, gamify is 'metrics, how play is going' | avoid | - | 5j |

Avoid-list words with no code form at Q2: `ontology`, `institution`, `socket`, `skill`, `cooperative`, `optimise`, `maximise`, `win`, `gamify`, `autonomous`, `game form`, `simulation mode`, `production mode`. Each has no name in any `.py` file of `spec/` or `tests/` (the census shows 0 and 0); its hits are prose, sorted by sense in the units that edit the records.

Three notes on the rows. (1) `answer`, `Outcome` and `outcome` all go to 'result' in the glossary, where `Result` and `result` exist already: call 5a decides `move_result`. (2) `processor` takes `oracle`, the word that the row `oracle` retires for a metric's loss functions: a unit sorts each hit by sense before it renames either. (3) The census's `replacement` rows give the count of each new name at Q2, so that a collision (`fault`, `result`, `game`, `world`, `move`, `metric`, `slot`) is visible before a unit applies it.

## Collisions the applying units will meet

Four new names already exist at Q2 in a sense the row does not mean. The unit that meets each says in its commit how it resolved it. Counts are whole-word lines and files at Q2 (`git grep -w -F -I`, `spec/` then `tests/`).

| New name | What already exists at Q2 | Counts at Q2 | What the unit does |
|---|---|---|---|
| `observation` (row `observe`) | The datum type `Observation` (`spec/functional/byoo.py:62`, in `TYPES` and the `"observation"` role of the types table), and the block's port named `observation`: the wires `observe.observation` (`spec/functional/byoo.py:224,231,250`) would read `observation.observation` | `observation` 99 lines in 23 files of `spec/`, 37 in 22 of `tests/`; `observe` 104 in 24 and 110 in 30 | Decide the block's name by sense: the seam is `observation`, and the port stays the datum; the wire names are renamed with the block |
| `resolve` (row `step`) | `Path.resolve`, used in `spec/` (for example `spec/functional/figures.py:26`, `Path(__file__).resolve()`), which is the standard library's method | `resolve` 12 lines in 9 files of `spec/`, 26 in 23 of `tests/`; `.resolve(` calls in 9 files of `spec/` | Rename only the retired sense (resolving a move); never the `Path` method, an outside interface's name |
| `emulated` (row `plant`, lower case) | A class `Emulated`, a clock stand-in (`tests/logical/test_logical_binding.py:377`, three lines), and ten files with `emulated_bind` names | `emulated` 9 lines in 6 files of `spec/`, 48 in 20 of `tests/`; `Emulated` 3 in 1; `emulated_bind` 30 in 10 | Take `emulated` only where it shadows neither the class nor a local; otherwise name the thing by sense and say which |
| `measure` (row `oracle`) | `MEASURE`, `measure` and `measure_ids` in test support and the tests (`tests/support/seats.py` and others) | `measure` 3 lines in 3 files of `spec/`, 31 in 8 of `tests/`; `MEASURE` 77 in 9 of `tests/`; `measure_ids` 4 in 1 | Sort each hit by sense: an oracle for a metric's loss functions becomes `measure`; an existing `measure` keeps its meaning, and a collision is renamed by sense in the unit |

## How to apply a unit

The tools are `scripts/rename_identifiers.py` (names, files, yaml keys, test-id rows, id collection) and `scripts/check_rename_equivalence.py` (the body proof); their module notes say how each rule works. A unit runs, from the repository root:

1. `rename_identifiers.py --map old=new ... --dry-run --report FILE`, then the same without `--dry-run`. A collision is refused until it is named with `--allow-collision FILE:NAME` and a reason in the commit. An inflected form of a map's term (`steps`, `observed`) is refused until the maps give it an entry: `--map steps=keep` (the plain suffix on the new name reads right: `resolves`) or `--map observed=seen`. The forms the tree holds at this unit: `step`: `steps` (87 tokens); `land`: `landed`, `landing`, `lands`; `observe`: `observed`, `observes`; `processor`: `processors`; `pairing`: `pairings`; `event log`: `event logs` (1 name, `tests/physical/test_phys_example_sensing.py:82`, where `logs` is a verb: give it `=keep`, or a name of its own); `plant`, `outcome` and `tolerance`: none (`planted` and `planting` are allowed names).
2. `rename_identifiers.py --collect DIR OUT` on the old tree and on the new, then `--rows OLD NEW UNIT --map ...` with every map of the unit: the rows go into 'Test ids'. It refuses without a map.
3. `check_rename_equivalence.py --old-tree REV --new-tree DIR --map ... [--string-map ...]` with the same maps and entries: it must pass, and the strings and docstrings it lists are the unit's 'differs in a listed way'. The renamer and the proof share their classification, so the gate of a unit is the proof and `scripts/check.sh --full` together.

## String references a rename will not follow

The renamer changes names, not strings. These are strings and data the applying unit edits by sense (an entry in the unit's commit for each); a stale one fails silently or by a test.

- The slot checker's allow-lists: `spec/logical/slots.py:54` (`"processors"`), `:65` (`"logical.processors"`), `:69` (`"Step"`), `:71` (`"step"`), `:77` and `:80` (`"ClassDecl"`). If one goes stale, the checker stops banning or allowing the new name without a failure.
- Source text in strings: `tests/logical/test_logical_slots.py:42-43` (`"from logical.step import ..."`), `tests/functional/test_diagram.py:22` (`"step"`), `tests/logical/test_logical_one_binding.py:91` and `:466` (`'Plant'`), `:528-537` (test names as strings), `tests/logical/test_logical_binding.py:882` (`"processors"`).
- Test names as strings: `tests/logical/test_logical_records.py:85-148`.
- File names and keys of data: `spec/functional/figures.py:154` and `tests/functional/test_functional_figure_cross_wires.py:25` (`step.mmd`, a file under `notes/mission-2/functional/figures`); `spec/logical/figures.py:90` (`'slot_processor'`); `spec/physical/component_map.py:237` and `:249` (`'processor_jobs'`); `spec/logical/board.py:19` (`"processor"`); `spec/logical/requirements.py:238` (a test file under `tests/logical/` must be named `test_logical_*`: keep the prefix).
- Block and port names (`'land'`, `'observe'`, `'land.answer'`, `'observe.reports'`: about 210 lines) are data.
- Id strings in files outside the roots: `notes/mission-2/functional/requirements.yaml` and its neighbours name `tests/functional/test_byoo_step.py::...` (54 lines in that file for `step` alone), and `scripts/vocabulary-allow.txt` keys its rows by path.
- Keywords are renamed on purpose, including those of outside calls: `dataclasses.replace(..., logging=...)` and `SimpleNamespace(land=...)` build byoo's own fields.
- The `logging` map has no kind filter: it also renames `logging_pipeline`, `logging_rules` and the standard-library sense `_logging_and_warnings_state_given_back_after_the_module` (`tests/conftest.py:23`); the unit reads its report and keeps the outside sense.
- `f"{step=}"` would change the printed text with the name; none exists in the tree.

## Calls for the ACE

Put by unit W0 and decided by the ACE (`WP20-decisions.md`, 'W0's fourteen calls decided', Mon 28 Dec 2026, 03:17, with call 3 amended at 03:30). Counts are whole-word lines at Q2 in `spec/`, `tests/` and the design set; the options are what was weighed.

| Call | Question | Options and their counts at Q2 (spec/ tests/ design) | Decision |
|---|---|---|---|
| 1 | What does a functional block's typed connection point take: `Port` (`spec/functional/model.py:108`, held by `Block.inputs` and `Block.outputs`, 15 names in spec/ and 58 in tests/), and the `source_port`, `target_port` and `WrongPortError` built on it? The glossary says 'socket, port: slot', and `slot` is already a game's part with a contract (`spec/logical/slots.py`). What does `socket` take where a figure's docstring calls a block a socket (`spec/logical/figures.py:6`)? | (a) keep `Port` as a structural sense, a block's typed connection point, which is neither an interface to a store nor a network port: `port` 72/72/146; (b) `slot`, the glossary's word, which collides with the slot of `slots.py`: `slot` 35/24/119; (c) `interface`, a name no glossary entry takes: `interface` 7/1/74 | DECIDED Mon 28 Dec 2026, 03:17 (`WP20-decisions.md`, 'W0's fourteen calls decided'): (a): `Port` is kept as a block's typed connection point, a structural sense that the glossary's 'socket, port: slot' (an interface to a store) does not cover; `socket` is read by sense in prose |
| 2 | Who is meant by `operator` (`spec/functional/base.py:207`, `spec/functional/examples/traceability.py` role names, tests' `operator` names, `figures.py`, `crew-stations.md`): a participant or a player? The glossary offers both. | (a) `participant`, a person in the world around a game: `participant` 0/0/0; (b) `player`, whoever makes moves inside the game: `player` 3/1/40; (c) keep it as an example's own role name, which is data: `operator` 21/35/53 | DECIDED Mon 28 Dec 2026, 03:17 (`WP20-decisions.md`, 'W0's fourteen calls decided'): `player` inside the game and `participant` outside it; an example's own role name is data, renamed by its unit with the reason |
| 3 | What does the `tier` of a block and of a data type take, and the other senses of the word? In code it has three: (a) a level of abstraction (`Tier.ABSTRACT`, `Tier.CONCRETE`, `Tier.BOUND` in `spec/functional/model.py`; the requirements' `tier` field; `spec/logical/board.py`); (b) a component map row's certainty, `TIERS` firm, likely, possible (`spec/physical/component_map.py:745`, `tests/physical/test_physical_component_map.py:521,585,600`; `replaces.yaml` already has the field `certainty`); (c) the first mission's SCAT tier, a mention in `tests/test_check_sh.py`. The glossary says 'none: a guard's strength (MUST, SHOULD)', which is another thing. | (a) keep it as a data field and enum, with its reason, and define it in the records' glossary: `tier` 53/52/401; (b) `strength`, the glossary's word for a guard's MUST or SHOULD, a different sense: `strength` 23/1/9; (c) `level`, which no glossary entry takes: `level` 46/155/204; (d) `certainty`, for the component map's second sense (put at the ACE's call of Mon 28 Dec 2026, 03:30): `certainty` 21/5/17 | DECIDED Mon 28 Dec 2026, 03:17 (`WP20-decisions.md`, 'W0's fourteen calls decided'): `tier` is kept as a level of abstraction (abstract, concrete, bound), defined in the records' glossary and put to the chief engineer as a proposal beside `binding` (D-5); amended at Mon 28 Dec 2026, 03:30 (`WP20-decisions.md`): the component map's certainty takes `certainty` (`TIERS` become `CERTAINTIES`), since one word kept for two meanings is what this pass removes; the SCAT tier of `tests/test_check_sh.py` is read by its unit, which keeps it as an outside interface's own term with that reason, or says what it is |
| 4 | In `crew-stations.md`, whose subject is the picture and which the previous package kept for it, are `seat`, `knob`, `panel`, `instrument` and `interlock` kept as the analogy's named rows, or renamed? (In `spec/` and `tests/` they are retired by the scope.) | (a) keep `seat`: `seat` 3/69/97; keep `knob`: `knob` 0/18/21; keep `panel`: `panel` 3/65/52; keep `instrument`: `instrument` 0/1/6; (b) rename: `role` for a seat: `role` 114/179/485; `action` for a knob: `action` 390/264/457; `listing` for a panel or an instrument: `listing` 65/122/219; `guard` for an interlock: `guard` 23/41/105 | DECIDED Mon 28 Dec 2026, 03:17 (`WP20-decisions.md`, 'W0's fourteen calls decided'): `crew-stations.md` keeps the picture's words as its rows; `spec/` and `tests/` rename them |
| 5a | `Outcome` (`spec/functional/base.py:160`, a move's answer: landed, no write, stale or cannot be determined), the `answer` field that holds it, and `outcome` where it means the same take 'result' by the glossary, but `Result` (`spec/functional/byoo.py:117`) and `result` already name the reply's datum, which is the decision with that answer. What takes the move's own result without a second `result`? | (a) `result`, merging the two senses: `result` 34/98/163; (b) `move_result`, built from two glossary words: `move result` 0/0/0; (c) `resolution`, a word no glossary entry takes: `resolution` 1/0/2 | DECIDED Mon 28 Dec 2026, 03:17 (`WP20-decisions.md`, 'W0's fourteen calls decided'): (b): a move's result is `move_result`; `Result` keeps the reply's datum |
| 5b | `observe` (the seam that takes a reading into the state of play; the glossary: 'reading, then observation') takes which word? | (a) `observation`, a reading taken into the state of play: `observation` 99/37/112; (b) `reading`, what a sensor returns: `reading` 52/83/113; (c) keep the verb: `observe` 104/110/217 | DECIDED Mon 28 Dec 2026, 03:17 (`WP20-decisions.md`, 'W0's fourteen calls decided'): `observation` is the seam taking a reading into the state of play; `reading` is what a sensor returns |
| 5c | `tracking` (prose only at Q2: 41 lines of records) is 'the ledger, or the state of each case': which, by sense? | (a) `ledger`, the record of the trajectory of play: `ledger` 5/25/8; (b) the state of each case, in the state of play's words: `state of play` 0/0/0; (c) `case`, one item moving through the stages: `case` 376/349/328 | DECIDED Mon 28 Dec 2026, 03:17 (`WP20-decisions.md`, 'W0's fourteen calls decided'): by sense: the ledger, or the state of each case |
| 5d | `pairing` (a code comment of one test and 100 lines of records) is 'a game's world model and rules': which word? | (a) `game`, a world model and rules: `game` 8/84/146; (b) 'world model and rules', spelt out: `world model` 0/0/1; (c) `rules` alone: `rules` 83/44/136 | DECIDED Mon 28 Dec 2026, 03:17 (`WP20-decisions.md`, 'W0's fourteen calls decided'): (b): spelt out as 'world model and rules'; the test names that carry the word are renamed by their unit, and the names of the outside packages those tests plant are the vocabulary check's quoted subject, kept |
| 5e | `Permit` (`spec/functional/base.py:124`, the decision that a move passed) and `permit` are 'admissible and permissible': which, and for what? | (a) `admissible`, allowed by the state of play alone: `admissible` 2/3/45; (b) `permissible`, allowed for the mover's role: `permissible` 0/0/0; (c) keep it for the decision that both hold: `permit` 68/103/121 | DECIDED Mon 28 Dec 2026, 03:17 (`WP20-decisions.md`, 'W0's fourteen calls decided'): `admissible` for the state of play alone, `permissible` for the check that adds the role; the decision `Permit` becomes `permissible` |
| 5f | `finding` is 'the fault a refusal names', but the code's `Finding` (`spec/logical/processors.py:78`) is an oracle's per-item interpreted value, and `fault` is already the name of a sensor's fault in test support. What takes it? | (a) `fault`, the glossary's word, which collides with the fault models of `tests/support/faults.py`: `fault` 1/60/8; (b) `answer`, an oracle's reply, which is what `Finding` holds: `answer` 100/158/101; (c) `refusal`: `refusal` 57/48/146 | DECIDED Mon 28 Dec 2026, 03:17 (`WP20-decisions.md`, 'W0's fourteen calls decided'): an oracle's per-item value `Finding` becomes an `answer`; `fault` only where a refusal's fault is meant |
| 5g | `seat` is 'a role at a stage, whose view is the listing': which words? | (a) `role`, with the stage as a separate argument as `panel(role, stage)` already has it: `role` 114/179/485; (b) `stage`: `stage` 174/170/272; (c) `listing` for the seat's view: `listing` 65/122/219 | DECIDED Mon 28 Dec 2026, 03:17 (`WP20-decisions.md`, 'W0's fourteen calls decided'): `seat` becomes a role with its stage beside it; its view is the listing |
| 5h | The glossary gives `panel`, `instrument` and `interlock` no replacement. What do they take in `spec/` and `tests/`? | (a) `listing`, for `panel` and `instrument` (the first instrument is the listing): `listing` 65/122/219; (b) `view`: `view` 10/161/76; (c) `guard`, for `interlock` (a guard on a live action): `guard` 23/41/105 | DECIDED Mon 28 Dec 2026, 03:17 (`WP20-decisions.md`, 'W0's fourteen calls decided'): `panel` and `instrument` become the listing; `interlock` becomes a guard |
| 5i | `surface` (the scope tag and the package name `byoo-surface`, which is not a live package: `MISSION-2.md:192`, 'No `byoo-surface`', so its only hits are paths of the first mission's package in `spec/physical/component_map.py`) is 'the MCP and command-line adapter': one name or two? | (a) `adapter`: `adapter` 33/10/166; (b) `mcp_adapter` and a separate `cli_adapter`: `mcp adapter` 0/0/0; (c) keep `surface` for the package name: `surface` 48/23/162 | DECIDED Mon 28 Dec 2026, 03:17 (`WP20-decisions.md`, 'W0's fourteen calls decided'): `surface` becomes `adapter`; the governance surface stays |
| 5j | The avoid list's words with several say-instead words and a code form (cause, effect, policy, protocol, control, model, system, score): which, by sense? | cause, effect: laws of motion: `laws of motion` 0/0/19; cause, effect: actuation: `actuation` 0/0/8; policy: rules: `rules` 83/44/136; policy: role: `role` 114/179/485; policy: goals: `goals` 0/0/9; policy: revision: `revision` 13/4/30; protocol: MCP: `MCP` 6/1/52; control: governance: `governance` 0/0/1; control: controllability: `controllability` 0/0/0; model: world model: `world model` 0/0/1; system: control system: `control system` 0/0/3; score: metrics: `metrics` 0/3/10 | DECIDED Mon 28 Dec 2026, 03:17 (`WP20-decisions.md`, 'W0's fourteen calls decided'): the avoid list by sense in each unit; an outside interface's own name (`Role.POLICY` and `Role.CONTROL` of the standard, `typing.Protocol`, `SystemIR`) is kept as a row with that reason |

## Files

Every tracked file at Q2 (460) is sorted by exactly one of these rules. `code` is the specification and the tests, renamed by the units that follow; `design` is the design set, the 51 files that the previous carve list classes design (the unit WP19-C6 reworded some of them but moved none, so all 51 read at Q2); `history` is not edited; `deferred` is written in the glossary's words by the gate it names; `generated` is written by a tool; `other` is this package's own records, tooling and configuration. No file is `not text`.

| Pattern | Disposition | Reason |
|---|---|---|
| `spec/**` | code | the specification: python and its data (`spec/physical/replaces.yaml`); renamed in place by the units that follow |
| `tests/**` | code | the tests and their support: python; renamed in place by the units that follow |
| `notes/mission-2/architecture/README.md` | design | a design record (the previous carve list's table 'Records: design or history') |
| `notes/mission-2/architecture/contracts/README.md` | design | a design record (the previous carve list's table 'Records: design or history') |
| `notes/mission-2/architecture/contracts/bindings.md` | design | a design record (the previous carve list's table 'Records: design or history') |
| `notes/mission-2/architecture/contracts/couplings.md` | design | a design record (the previous carve list's table 'Records: design or history') |
| `notes/mission-2/architecture/contracts/parts.md` | design | a design record (the previous carve list's table 'Records: design or history') |
| `notes/mission-2/architecture/contracts/surface.md` | design | a design record (the previous carve list's table 'Records: design or history') |
| `notes/mission-2/architecture/glossary.md` | design | a design record (the previous carve list's table 'Records: design or history') |
| `notes/mission-2/functional/README.md` | design | a design record (the previous carve list's table 'Records: design or history') |
| `notes/mission-2/functional/conceptual.md` | design | a design record (the previous carve list's table 'Records: design or history') |
| `notes/mission-2/functional/figures/influence-to-step.md` | design | a design record (the previous carve list's table 'Records: design or history') |
| `notes/mission-2/functional/figures/influence.mmd` | design | a design record (the previous carve list's table 'Records: design or history') |
| `notes/mission-2/functional/figures/minimal-step.mmd` | design | a design record (the previous carve list's table 'Records: design or history') |
| `notes/mission-2/functional/figures/step.mmd` | design | a design record (the previous carve list's table 'Records: design or history') |
| `notes/mission-2/functional/glossary.md` | design | a design record (the previous carve list's table 'Records: design or history') |
| `notes/mission-2/functional/glossary.yaml` | design | a design record (the previous carve list's table 'Records: design or history') |
| `notes/mission-2/functional/requirements.md` | design | a design record (the previous carve list's table 'Records: design or history') |
| `notes/mission-2/functional/requirements.yaml` | design | a design record (the previous carve list's table 'Records: design or history') |
| `notes/mission-2/functional/spec.md` | design | a design record (the previous carve list's table 'Records: design or history') |
| `notes/mission-2/logical/FA-1.md` | design | a design record (the previous carve list's table 'Records: design or history') |
| `notes/mission-2/logical/README.md` | design | a design record (the previous carve list's table 'Records: design or history') |
| `notes/mission-2/logical/board.md` | design | a design record (the previous carve list's table 'Records: design or history') |
| `notes/mission-2/logical/boundaries.md` | design | a design record (the previous carve list's table 'Records: design or history') |
| `notes/mission-2/logical/crew-stations.md` | design | a design record (the previous carve list's table 'Records: design or history') |
| `notes/mission-2/logical/figures/gds-spec.mmd` | design | a design record (the previous carve list's table 'Records: design or history') |
| `notes/mission-2/logical/figures/loop.mmd` | design | a design record (the previous carve list's table 'Records: design or history') |
| `notes/mission-2/logical/figures/seat-view-eligibility.mmd` | design | a design record (the previous carve list's table 'Records: design or history') |
| `notes/mission-2/logical/figures/seat-view-game.mmd` | design | a design record (the previous carve list's table 'Records: design or history') |
| `notes/mission-2/logical/figures/seat-view-letters.mmd` | design | a design record (the previous carve list's table 'Records: design or history') |
| `notes/mission-2/logical/figures/seat-view-sensing.mmd` | design | a design record (the previous carve list's table 'Records: design or history') |
| `notes/mission-2/logical/figures/seat-view-traceability.mmd` | design | a design record (the previous carve list's table 'Records: design or history') |
| `notes/mission-2/logical/figures/seat-view-tuning.mmd` | design | a design record (the previous carve list's table 'Records: design or history') |
| `notes/mission-2/logical/figures/stage-view.mmd` | design | a design record (the previous carve list's table 'Records: design or history') |
| `notes/mission-2/logical/glossary.md` | design | a design record (the previous carve list's table 'Records: design or history') |
| `notes/mission-2/logical/glossary.yaml` | design | a design record (the previous carve list's table 'Records: design or history') |
| `notes/mission-2/logical/placement.md` | design | a design record (the previous carve list's table 'Records: design or history') |
| `notes/mission-2/logical/requirements.md` | design | a design record (the previous carve list's table 'Records: design or history') |
| `notes/mission-2/logical/requirements.yaml` | design | a design record (the previous carve list's table 'Records: design or history') |
| `notes/mission-2/physical/component-map.md` | design | a design record (the previous carve list's table 'Records: design or history') |
| `notes/mission-2/physical/decisions/PD-1-mcp-sdk.md` | design | a design record (the previous carve list's table 'Records: design or history') |
| `notes/mission-2/physical/decisions/PD-10-staleness.md` | design | a design record (the previous carve list's table 'Records: design or history') |
| `notes/mission-2/physical/decisions/PD-2-data-standard.md` | design | a design record (the previous carve list's table 'Records: design or history') |
| `notes/mission-2/physical/decisions/PD-3-canonical-encoding.md` | design | a design record (the previous carve list's table 'Records: design or history') |
| `notes/mission-2/physical/decisions/PD-4-log-store.md` | design | a design record (the previous carve list's table 'Records: design or history') |
| `notes/mission-2/physical/decisions/PD-5-state-and-job-stores.md` | design | a design record (the previous carve list's table 'Records: design or history') |
| `notes/mission-2/physical/decisions/PD-6-adapters.md` | design | a design record (the previous carve list's table 'Records: design or history') |
| `notes/mission-2/physical/decisions/PD-7-role-policy-authority.md` | design | a design record (the previous carve list's table 'Records: design or history') |
| `notes/mission-2/physical/decisions/PD-8-conformance-engine.md` | design | a design record (the previous carve list's table 'Records: design or history') |
| `notes/mission-2/physical/decisions/PD-9-image-base.md` | design | a design record (the previous carve list's table 'Records: design or history') |
| `notes/mission-2/physical/deployment.md` | design | a design record (the previous carve list's table 'Records: design or history') |
| `notes/mission-2/physical/test-design.md` | design | a design record (the previous carve list's table 'Records: design or history') |
| `notes/mission-2/physical/trace.md` | design | a design record (the previous carve list's table 'Records: design or history') |
| `notes/mission-2/architecture/coupling-analysis.md` | history | L3 banner: "Superseded. WP13's candidate, superseded by WP14c's functional architecture and WP14d's logical architecture; read it as a crosswalk only": a record the later architectures supersede |
| `notes/mission-2/architecture/coupling-hypothesis.md` | history | L2: "this file stays as the dated first hypothesis" |
| `notes/mission-2/architecture/figures/**` | history | the figures of the M5 review and of the math specification (a dated review record and WP14b's record) |
| `notes/mission-2/architecture/fit-check.md` | history | L5 status: "A record for the chief engineer's architecture review at M5. It changes no contract": a check record of the working set |
| `notes/mission-2/architecture/functional.md` | history | L3 banner: "Superseded. WP13's candidate, superseded by WP14c's functional architecture and WP14d's logical architecture; read it as a crosswalk only": a record the later architectures supersede |
| `notes/mission-2/architecture/logical.md` | history | L3 banner: "Superseded. WP13's candidate, superseded by WP14c's functional architecture and WP14d's logical architecture; read it as a crosswalk only": a record the later architectures supersede |
| `notes/mission-2/architecture/math-spec.md` | history | functional/spec.md L5: on acceptance it supersedes this file, "which stays as WP14b's record" |
| `notes/mission-2/architecture/mvp-cut.md` | history | L5 status: "A proposal. The decision is the chief engineer's, at the architecture review (M5)": options and a proposal for that review |
| `notes/mission-2/architecture/review-figures.md` | history | title and header: "Figures for the M5 review"; "they add nothing to the records": a dated review record |
| `notes/mission-2/architecture/review-package.md` | history | L5 status: "A package for the chief engineer's architecture review at M5. It records no decision": a review record |
| `notes/mission-2/architecture/terms.md` | history | L3 banner: "Superseded. WP13's candidate, superseded by WP14c's functional architecture and WP14d's logical architecture; read it as a crosswalk only": a record the later architectures supersede |
| `notes/mission-2/architecture/trade-studies/**` | history | the architecture's trade studies: dated study records |
| `notes/mission-2/functional/trades/**` | history | the functional trade studies: dated study records |
| `notes/mission-2/physical/interface-standards.md` | history | header: "An investigation, requested on 27 Dec 2026 (MISSION-2-decisions.md, 08:20)": a research note, input to the closing plan |
| `notes/mission-2/physical/sprints/**` | history | the physical sprints and their scratch scripts: dated sprint records |
| `notes/mission-2/research/**` | history | Mission 2's research notes and the catalogue: dated research records |
| `notes/mission-2/audits/**` | history | Mission 2's dated audits |
| `notes/mission-2/crosswalk/**` | history | the crosswalk and its source: not edited (the scope's non-goals); WP21 moves it |
| `notes/mission-2/*.md` | history | Mission 2's drafts, proposals and working papers; the approved glossary (`glossary-draft.md`) and `terminology-proposal.md` are not edited (the scope's non-goals) |
| `notes/inputs/**` | history | the chief engineer's directions and the inputs read for them, quoted verbatim: not edited |
| `notes/architecture-practice.md` | deferred | to the phase 3 design gate, which applies the practice; standing guidance not yet written in the glossary's words |
| `notes/directions/**` | deferred | to the phase 1 research gate, which takes a direction up |
| `notes/mission-3/code-inventory.md` | history | header: a read-only inventory of 27 Dec 2026, 15:41, at a7d64bc4 (the previous carve list classes it history) |
| `notes/mission-3/coupling-oracle-patterns.md` | deferred | to the phase 1 research gate, whose research it feeds |
| `README.md` | deferred | to phase 7's front doors (D-11): the scope's non-goals |
| `AGENTS.md` | deferred | to phase 7's front doors (D-11): the scope's non-goals |
| `CLAUDE.md` | deferred | to phase 7's front doors (D-11): it imports AGENTS.md |
| `ORG.md` | deferred | to the phase 7 close, which restates the roles in the glossary's words |
| `docs/images/*.svg` | deferred | to phase 6, the documentation site, whose figures these are |
| `MISSION-2.md` | history | closed at phase 3 (A-14); read as history and not amended |
| `MISSION-2-primer.md` | history | Mission 2's primer, informative history; not amended |
| `MISSION-2-prior-art.md` | history | Mission 2's prior-art index, informative history; not amended |
| `MISSION-3.md` | other | the mission's governing record: not edited by this package |
| `work-packages/MISSION-2-*.md` | history | Mission 2's breakdown, closing plan and decisions: closed records |
| `work-packages/MISSION-decisions.md` | history | the first mission's decisions file |
| `work-packages/MISSION-3-decisions.md` | history | a decisions file: not edited by this package |
| `work-packages/WP1*` | history | the records of the accepted packages WP10 to WP19 (scopes, decisions, reviews, progress, lists, baselines) |
| `work-packages/WP14c-trials/**` | history | WP14c's derivation trials: research notes |
| `work-packages/briefs/wp1*` | history | the unit briefs of WP18 and WP19 |
| `work-packages/briefs/wp13/**` | history | the unit and reviewer briefs of WP13 |
| `work-packages/briefs/wp14/**` | history | the unit and reviewer briefs of WP14 |
| `work-packages/briefs/WP14d-common.md` | history | a brief of an accepted package or of Mission 2's close |
| `work-packages/briefs/WP15-common.md` | history | a brief of an accepted package or of Mission 2's close |
| `work-packages/briefs/WP15-rulings.md` | history | a brief of an accepted package or of Mission 2's close |
| `work-packages/briefs/scope-agent-m2-brief.txt` | history | a brief of an accepted package or of Mission 2's close |
| `work-packages/briefs/morning-2026-12-27.md` | history | a brief of an accepted package or of Mission 2's close |
| `work-packages/WP20-*` | other | this package's own records: written in the glossary's words |
| `work-packages/WP21-*` | other | the documentation package's records, not yet started: not edited by this package |
| `work-packages/INDEX.md` | other | a live record of Mission 3 (kept by the PM and the ACE) |
| `work-packages/README.md` | other | a live record of Mission 3 (kept by the PM and the ACE) |
| `work-packages/board.md` | other | a live record of Mission 3 (kept by the PM and the ACE) |
| `work-packages/driver-log.md` | other | a live record of Mission 3 (kept by the PM and the ACE) |
| `work-packages/references.md` | other | a live record of Mission 3 (kept by the PM and the ACE) |
| `work-packages/briefs/BRIEF-TEMPLATE.txt` | other | a live brief or the template of Mission 3 |
| `work-packages/briefs/ace-orders.md` | other | a live brief or the template of Mission 3 |
| `work-packages/briefs/gate.md` | other | a live brief or the template of Mission 3 |
| `work-packages/briefs/pm-handover.md` | other | a live brief or the template of Mission 3 |
| `work-packages/briefs/pm-mission-3.md` | other | a live brief or the template of Mission 3 |
| `work-packages/briefs/wp20-*` | other | a live brief or the template of Mission 3 |
| `scripts/**` | other | tooling: `scripts/check_vocabulary.py` and its terms file are the check unit's |
| `.github/**` | other | CI: the workflow is untouched by this package |
| `.claude/**` | other | the agents' definitions |
| `.gitignore` | other | project configuration or licence: no vocabulary |
| `.python-version` | other | project configuration or licence: no vocabulary |
| `pyproject.toml` | other | project configuration or licence: no vocabulary |
| `LICENSE` | other | project configuration or licence: no vocabulary |
| `NOTICE` | other | project configuration or licence: no vocabulary |
| `uv.lock` | generated | the lock file, written by `uv lock` |

## Kept hits

What stays after a unit renames a term, in any form: ordinary English in strings, docstrings and comments, the retired word quoted as the subject, test names held as data until edited, and a name that the vocabulary check's allow table keeps. One row for each (file, term): Unit, the unit that lists it; File, the tracked file of `spec/` or `tests/` in backticks; Term, the term in backticks; Count, every line of the file that holds the term as a whole word, case-sensitive (`git grep -c -w -F -I`, as the census counts), identifiers, strings, docstrings and comments alike, as the tree stands after the unit (a line that keeps an identifier under the allow table is a hit too, and its row says so); Reason, one of the kinds table's reasons, in words (for example `ordinary English in prose`, `the retired word quoted as the subject`). A term that has at least one row is checked over the tracked files of `spec/` and `tests/`: each file's lines equal its row, a hit with no row, a row with the wrong count and a row for a file with no hit are each a fault. A term with no row is not checked: the units add their terms one by one, the first by-name unit adds `step`'s rows, and the last unit checks every term of the rename table's every-sense rows and the one-sense words, as R-2 says, so that every hit of a retired word that stays is a kept row. A unit runs `uv run python tests/scripts/rename_list_checks.py`, which prints `N hits, every one a kept row` for the terms that have rows, or each fault. `git grep` reads the tracked files of the working tree, so `git add` a new file before running the command.

| Unit | File | Term | Count | Reason |
|---|---|---|---|---|

## Census at Q2

Each cell is recomputed by the checker from the tree at Q2 (lines by `git grep -c -w -F -I`, names by the syntax trees, ids from the baseline file). Lines count the whole word only: `landed`, `observed`, `steps` and `Plants` are not hits of `land`, `observe`, `step` and `Plant`, a limit of the census and not of the renaming, which the units sort by sense. The design lines are the 51 design files; other lines are every other tracked file.

| Term | Role | spec/ lines | spec/ names | tests/ lines | tests/ names | tests/ ids | design lines | other lines |
|---|---|---|---|---|---|---|---|---|
| `step` | retired | 282 | 116 | 634 | 697 | 578 | 449 | 621 |
| `land` | retired | 79 | 20 | 197 | 73 | 19 | 240 | 174 |
| `observe` | retired | 104 | 30 | 110 | 46 | 11 | 217 | 235 |
| `ClassDecl` | retired | 97 | 85 | 58 | 50 | 0 | 30 | 23 |
| `pairing` | retired | 0 | 0 | 1 | 1 | 1 | 1 | 99 |
| `waiver` | retired | 5 | 0 | 0 | 0 | 0 | 5 | 30 |
| `tolerance` | retired | 17 | 12 | 12 | 5 | 14 | 52 | 126 |
| `processor` | retired | 28 | 13 | 23 | 7 | 4 | 107 | 47 |
| `tracking` | retired | 0 | 0 | 0 | 0 | 0 | 0 | 41 |
| `plant` | retired | 16 | 5 | 388 | 477 | 23 | 50 | 124 |
| `Plant` | retired | 0 | 5 | 110 | 477 | 23 | 28 | 61 |
| `Outcome` | retired | 28 | 28 | 32 | 31 | 0 | 1 | 30 |
| `domain ontology` | retired | 0 | 0 | 0 | 0 | 0 | 38 | 135 |
| `process ontology` | retired | 7 | 0 | 0 | 0 | 0 | 54 | 163 |
| `event log` | retired | 0 | 0 | 0 | 0 | 0 | 29 | 58 |
| `answer` | retired | 100 | 11 | 158 | 39 | 6 | 101 | 105 |
| `outcome` | retired | 11 | 28 | 4 | 31 | 0 | 88 | 95 |
| `oracle` | retired | 54 | 24 | 48 | 34 | 17 | 200 | 276 |
| `query` | retired | 7 | 0 | 1 | 0 | 0 | 19 | 57 |
| `queries` | retired | 26 | 11 | 9 | 5 | 2 | 16 | 24 |
| `class` | retired | 334 | 94 | 252 | 127 | 570 | 414 | 809 |
| `instance` | retired | 74 | 16 | 72 | 45 | 47 | 219 | 386 |
| `logging` | retired | 86 | 28 | 93 | 62 | 52 | 264 | 420 |
| `loss` | retired | 124 | 59 | 141 | 29 | 65 | 354 | 299 |
| `surface` | retired | 48 | 7 | 23 | 9 | 5 | 162 | 424 |
| `permit` | retired | 68 | 71 | 103 | 170 | 22 | 121 | 58 |
| `finding` | retired | 12 | 10 | 15 | 23 | 3 | 35 | 199 |
| `proposal` | retired | 146 | 49 | 47 | 23 | 7 | 170 | 166 |
| `tier` | retired | 53 | 87 | 52 | 177 | 16 | 401 | 127 |
| `seat` | retired | 3 | 0 | 69 | 111 | 17 | 97 | 215 |
| `knob` | retired | 0 | 0 | 18 | 4 | 4 | 21 | 22 |
| `panel` | retired | 3 | 1 | 65 | 54 | 22 | 52 | 32 |
| `instrument` | retired | 0 | 0 | 1 | 0 | 1 | 6 | 16 |
| `interlock` | retired | 0 | 0 | 1 | 0 | 1 | 5 | 9 |
| `verbose` | retired | 31 | 0 | 76 | 7 | 41 | 118 | 547 |
| `Port` | avoid | 16 | 82 | 43 | 169 | 549 | 1 | 4 |
| `port` | avoid | 72 | 82 | 72 | 169 | 549 | 146 | 75 |
| `operator` | avoid | 21 | 0 | 35 | 3 | 37 | 53 | 253 |
| `measurement` | avoid | 79 | 9 | 66 | 34 | 63 | 197 | 153 |
| `cause` | avoid | 6 | 0 | 10 | 2 | 2 | 10 | 27 |
| `effect` | avoid | 16 | 13 | 10 | 7 | 0 | 38 | 53 |
| `policy` | avoid | 40 | 2 | 30 | 32 | 23 | 275 | 625 |
| `protocol` | avoid | 7 | 0 | 1 | 3 | 1 | 39 | 103 |
| `control` | avoid | 1 | 3 | 11 | 23 | 2 | 102 | 194 |
| `model` | avoid | 20 | 14 | 33 | 25 | 16 | 92 | 352 |
| `system` | avoid | 14 | 5 | 6 | 4 | 1 | 140 | 362 |
| `score` | avoid | 0 | 0 | 0 | 2 | 2 | 4 | 71 |
| `ontology` | avoid | 8 | 0 | 0 | 0 | 0 | 103 | 419 |
| `institution` | avoid | 0 | 0 | 0 | 0 | 0 | 0 | 18 |
| `socket` | avoid | 2 | 0 | 0 | 0 | 0 | 10 | 66 |
| `skill` | avoid | 0 | 0 | 0 | 0 | 0 | 0 | 7 |
| `cooperative` | avoid | 0 | 0 | 0 | 0 | 0 | 24 | 34 |
| `optimise` | avoid | 0 | 0 | 0 | 0 | 0 | 0 | 2 |
| `maximise` | avoid | 0 | 0 | 0 | 0 | 0 | 0 | 2 |
| `win` | avoid | 0 | 0 | 0 | 0 | 0 | 0 | 40 |
| `gamify` | avoid | 0 | 0 | 0 | 0 | 0 | 0 | 3 |
| `autonomous` | avoid | 0 | 0 | 0 | 0 | 0 | 1 | 13 |
| `game form` | avoid | 0 | 0 | 0 | 0 | 0 | 0 | 9 |
| `simulation mode` | avoid | 0 | 0 | 0 | 0 | 0 | 0 | 3 |
| `production mode` | avoid | 0 | 0 | 0 | 0 | 0 | 0 | 5 |
| `resolve` | replacement | 12 | 10 | 26 | 27 | 1 | 3 | 19 |
| `actuate` | replacement | 0 | 0 | 0 | 0 | 0 | 0 | 4 |
| `observation` | replacement | 99 | 45 | 37 | 6 | 5 | 112 | 108 |
| `reading` | replacement | 52 | 6 | 83 | 40 | 14 | 113 | 245 |
| `game declaration` | replacement | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `world model and rules` | replacement | 0 | 0 | 0 | 0 | 0 | 0 | 23 |
| `warning` | replacement | 2 | 1 | 3 | 4 | 9 | 12 | 45 |
| `acceptable range` | replacement | 0 | 0 | 0 | 0 | 0 | 0 | 15 |
| `ledger` | replacement | 5 | 0 | 25 | 26 | 8 | 8 | 94 |
| `case state` | replacement | 0 | 0 | 0 | 0 | 0 | 1 | 2 |
| `world` | replacement | 189 | 132 | 417 | 254 | 41 | 296 | 516 |
| `emulated` | replacement | 9 | 0 | 48 | 54 | 17 | 50 | 220 |
| `emulated world` | replacement | 7 | 0 | 44 | 21 | 11 | 43 | 175 |
| `move result` | replacement | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `world model` | replacement | 0 | 0 | 0 | 0 | 0 | 1 | 70 |
| `rules` | replacement | 83 | 54 | 44 | 25 | 95 | 136 | 607 |
| `logs` | replacement | 0 | 0 | 7 | 9 | 2 | 19 | 138 |
| `measure` | replacement | 3 | 0 | 31 | 130 | 12 | 21 | 64 |
| `question` | replacement | 1 | 0 | 2 | 0 | 0 | 24 | 93 |
| `questions` | replacement | 0 | 0 | 0 | 0 | 0 | 3 | 43 |
| `game` | replacement | 8 | 3 | 84 | 89 | 173 | 146 | 817 |
| `deployment` | replacement | 36 | 0 | 53 | 43 | 41 | 70 | 97 |
| `metric` | replacement | 91 | 64 | 44 | 42 | 28 | 142 | 296 |
| `adapter` | replacement | 33 | 0 | 10 | 6 | 18 | 166 | 185 |
| `admissible` | replacement | 2 | 0 | 3 | 2 | 2 | 45 | 94 |
| `permissible` | replacement | 0 | 0 | 0 | 0 | 0 | 0 | 13 |
| `fault` | replacement | 1 | 0 | 60 | 41 | 29 | 8 | 63 |
| `move` | replacement | 19 | 0 | 85 | 90 | 12 | 58 | 260 |
| `certainty` | replacement | 21 | 1 | 5 | 0 | 0 | 17 | 2 |
| `certainties` | replacement | 0 | 0 | 0 | 0 | 0 | 0 | 1 |
| `role` | replacement | 114 | 66 | 179 | 165 | 42 | 485 | 672 |
| `listing` | replacement | 65 | 9 | 122 | 91 | 48 | 219 | 219 |
| `action` | replacement | 390 | 366 | 264 | 291 | 28 | 457 | 518 |
| `guard` | replacement | 23 | 0 | 41 | 41 | 43 | 105 | 172 |
| `player` | replacement | 3 | 1 | 1 | 1 | 1 | 40 | 136 |
| `participant` | replacement | 0 | 0 | 0 | 0 | 0 | 0 | 24 |
| `laws of motion` | replacement | 0 | 0 | 0 | 0 | 0 | 19 | 31 |
| `actuation` | replacement | 0 | 0 | 0 | 0 | 0 | 8 | 35 |
| `goals` | replacement | 0 | 0 | 0 | 0 | 0 | 9 | 233 |
| `revision` | replacement | 13 | 0 | 4 | 0 | 0 | 30 | 136 |
| `mcp` | replacement | 17 | 0 | 10 | 6 | 47 | 50 | 116 |
| `governance` | replacement | 0 | 0 | 0 | 0 | 0 | 1 | 181 |
| `controllability` | replacement | 0 | 0 | 0 | 0 | 0 | 0 | 14 |
| `analysis` | replacement | 5 | 5 | 16 | 29 | 7 | 138 | 230 |
| `control system` | replacement | 0 | 0 | 0 | 0 | 0 | 3 | 15 |
| `state of play` | replacement | 0 | 0 | 0 | 0 | 0 | 0 | 59 |

## Test ids

The units that rename a test add one row per id they re-id, from the collection before and after (`rename_identifiers.py --collect`, then `--rows`). The `added` rows below are the ids that other units of this package and the carve list's end-state freeze added inside files that exist at Q2, found by comparing a collection now with the baseline and the rows (old id a dash, the unit that added it); a unit that renames one of these tests writes the new id in its row. The test files that others created whole after Q2 have no rows: the checker's exemption table names them (below), by file.

| Unit | Disposition | Old id | New id |
|---|---|---|---|
| W0 | added | - | `tests/logical/test_logical_one_binding.py::test_a_file_whose_subject_is_the_retired_words_is_not_read_only_when_it_is_listed` |
| W1 | added | - | `tests/logical/test_logical_one_binding.py::test_the_files_whose_subject_is_the_retired_words_are_listed_with_their_reason` |
| W0 | added | - | `tests/logical/test_logical_one_binding.py::test_every_file_of_the_subject_table_exists_and_names_a_retired_word_even_in_a_string` |
| W0 | added | - | `tests/logical/test_logical_one_binding.py::test_an_entry_whose_file_holds_no_retired_word_even_in_a_string_is_stale` |
| W0 | added | - | `tests/logical/test_logical_one_binding.py::test_a_listed_file_is_read_for_its_code_names_but_not_its_strings_and_comments[tests/scripts/rename_list_checks.py-def zz(verbose=True, mode="simulator"):\n    return 1\n-names0]` |
| W0 | added | - | `tests/logical/test_logical_one_binding.py::test_a_listed_file_is_read_for_its_code_names_but_not_its_strings_and_comments[tests/scripts/rename_list_checks.py-f(verbose=True)\n-names1]` |
| W0 | added | - | `tests/logical/test_logical_one_binding.py::test_a_listed_file_is_read_for_its_code_names_but_not_its_strings_and_comments[tests/scripts/rename_list_checks.py-x.verbose\n-names2]` |
| W0 | added | - | `tests/logical/test_logical_one_binding.py::test_a_listed_file_is_read_for_its_code_names_but_not_its_strings_and_comments[tests/scripts/rename_list_checks.py-import os as verbose\n-names3]` |
| W0 | added | - | `tests/logical/test_logical_one_binding.py::test_a_listed_file_is_read_for_its_code_names_but_not_its_strings_and_comments[tests/scripts/rename_list_checks.py-from os import path as verbose\n-names4]` |
| W0 | added | - | `tests/logical/test_logical_one_binding.py::test_a_listed_file_is_read_for_its_code_names_but_not_its_strings_and_comments[tests/scripts/rename_list_checks.py-match 1:\n    case {**verbose}:\n        pass\n-names5]` |
| W0 | added | - | `tests/logical/test_logical_one_binding.py::test_a_listed_file_is_read_for_its_code_names_but_not_its_strings_and_comments[tests/scripts/test_rename_list.py-def with_verbose():\n    return 1\n-names6]` |
| W0 | added | - | `tests/logical/test_logical_one_binding.py::test_a_listed_file_is_read_for_its_code_names_but_not_its_strings_and_comments[tests/scripts/test_rename_list.py-f(verbose=True)\n-names7]` |
| W0 | added | - | `tests/logical/test_logical_one_binding.py::test_a_listed_file_is_read_for_its_code_names_but_not_its_strings_and_comments[tests/scripts/test_rename_list.py-x.mode\n-names8]` |
| W0 | added | - | `tests/logical/test_logical_one_binding.py::test_the_comments_and_strings_of_a_listed_file_are_not_read_and_its_code_is` |
| W0 | added | - | `tests/logical/test_logical_one_binding.py::test_a_line_break_inside_a_string_or_comment_does_not_move_the_blanking` |
| W0a | added | - | `tests/scripts/test_carve_list.py::test_the_final_ids_are_well_formed` |
| W0a | added | - | `tests/scripts/test_carve_list.py::test_the_final_ids_equal_a_fresh_collection_when_this_checkout_is_the_frozen_commit` |
| W0a | added | - | `tests/scripts/test_carve_list.py::test_rows_that_carry_the_baseline_to_the_final_ids_exactly_have_no_problem` |
| W0a | added | - | `tests/scripts/test_carve_list.py::test_a_final_id_that_no_row_and_no_baseline_entry_carries_is_found` |
| W0a | added | - | `tests/scripts/test_carve_list.py::test_a_row_whose_new_id_is_not_a_final_id_is_found` |
| W0a | added | - | `tests/scripts/test_carve_list.py::test_a_removed_row_whose_old_id_is_still_a_final_id_is_found` |
| W0a | added | - | `tests/scripts/test_carve_list.py::test_a_baseline_id_missing_from_the_final_ids_without_a_row_is_found` |
| W0a | added | - | `tests/scripts/test_carve_list.py::test_a_final_id_listed_twice_is_found` |

## Hand-over

What the previous package hands over to this one (its carve list's leftovers and its three things for WP20), each with the check that closes it.

| Item | What the previous package hands over | The check that closes it |
|---|---|---|
| `binding` and `tier` (D-5) | The records' glossaries (`notes/mission-2/functional/glossary.yaml`, `notes/mission-2/logical/glossary.yaml`, with their `.md`) define *fitting* and *emulated world* but not `binding` (how a game's slots are filled: its hookups bound), nor `tier` (a level of abstraction: abstract, concrete, bound, kept by call 3); both are terms the renamed code and records use | The test that reads the replacement terms of the rename table against the approved glossary and the two `glossary.yaml` files (R-6), and `work-packages/WP20-glossary-proposals.md` putting `binding` and `tier` to the chief engineer |
| The six status lines (D-6) | `notes/mission-2/functional/spec.md`, `notes/mission-2/logical/board.md`, `notes/mission-2/logical/FA-1.md`, `notes/mission-2/logical/placement.md`, `notes/mission-2/logical/crew-stations.md` and `notes/mission-2/physical/test-design.md` still read 'Draft' in their status lines at Q2, though WP14c, WP14d and WP15 are accepted | The search of the six status lines for 'Draft' and their comparison with the decisions files (R-7); this checker reads each file at Q2 and fails if one no longer reads 'Draft' there |
| Moved code that kept its names | `tests/support/` (`world.py`: `Plant`, `emulated_world`, `Sensor`, `Actuator`; `faults.py`; `seats.py`, the seat views; `seat_figures.py`) moved from `spec/` with its old names | The rename table applied to `tests/support/` like the rest, with the vocabulary check finding no retired identifier there (R-1); the seat figures' bodies stay byte-equal (default 11) |
| `operator`, `seat` and `knob` in `crew-stations.md` | The leftover words of the picture's record, which the previous package kept for its subject | Calls 2 and 4, and the sorted search over `crew-stations.md` with each kept hit a row (R-2) |
