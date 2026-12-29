# WP21: the package check (R-1 to R-8)

What proves each requirement of `WP21-scope-of-work.md`, and the output of the run that shows it. Written by the package check's builder for the ACE's reading at
acceptance; the acceptance record is the ACE's. Every command below was run from one checkout, at `71732cbca50da88a32a3aaec692957e8adccda74` (`dev` after the PM's records of
U3's merge: its tree is the U3 merge `0159eb8d` plus records), on a clean tree, on Tue 29 Dec 2026 from 16:09 (New York; times from `TZ=America/New_York date`).
The two files this check adds (this document and `work-packages/briefs/wp21-pc-driver.txt`) change nothing under `spec/`, `tests/`, `scripts/`, `docs/` or `notes/`, so the
output of a command at the document's own commit is the same. `scripts/check.sh --full` was run at the document's first commit, on a clean tree (below, 'Held at acceptance').
The scripts that produced the pasted output, and a replay note, are in the driver record; `<worktree>` stands for the checkout's path.

The package has four units, all merged to `dev` by merge commits: U0 `c37e5b38`, U1 `d6a3dff8`, U2 `ee8a3d44` and U3 `0159eb8d`. Its two deliverables that carry
code are the record's check, `tests/scripts/test_documentation_scope.py` (D-2; 1,088 lines; 80 tests), and the move (D-3); the record, `notes/mission-3/documentation-scope.md`
(D-1), is 412 lines. In what follows `record:N` is a line of the record and `test:N` a line of the check; `progress:N` and `decisions:N` are lines of `WP21-progress.md` and
`WP21-decisions.md` at this head (the PM's and the ACE's files, which grow).

The check's whole run at this head, for the reader who wants the 80 ids at once:

```text
$ uv run --frozen pytest tests/scripts/test_documentation_scope.py -q -p no:cacheprovider
........................................................................ [ 90%]
........                                                                 [100%]
80 passed in 3.11s
```

The counts that the check computes, and the plants of the fault tables, come from two scripts of the driver record: `pc_counts.py` imports the check and prints what its functions
read from the record (the page counts, the coverage, the concept map, the generated table, the build checks, the questions), and `pc_mutations.py` plants one fault at a time in the
real record's text, in memory, and prints what the check says. Each requirement below says which of its tests reports which plant (a fault test plants the fault on a small
record and passes only when the check reports it) (`FILES`, `GOOD`, `COVERAGE_ROWS`, `MAP_GOOD` and the like, `test:572` to `test:980`), and the plants in the real record are a second line of proof.

## R-1: every page has an audience, a quadrant, a source, a generated flag and a phase; each audience has a how-to or tutorial and an explanation page

Proof: the record's page table (`record:147` to `record:219`: 59 rows, the columns `Page | Audience | Quadrant | Fed by | Generated | Written in | First release`) read by
`problems()` (`test:347`), which runs `cell_problems` (`test:182`: audience, quadrant, written in and first release each from its set), `fed_problems` (`test:210`: each source a
backticked path that exists inside the repository, or `phase N` with N from 1 to 6), `generated_problems` (`test:231`), `duplicate_problems`, `audience_problems` (`test:262`:
each of the four audiences, not counting `all`, has a tutorial or how-to page and an explanation page, in the table and again in the first release), and the tree and release
checks. The test that runs it on the real record is `test_the_record_passes_every_check` (`test:518`), which is also not vacuous: the table has pages, generated pages and first-release pages.

```text
$ uv run --frozen pytest -v -p no:cacheprovider tests/scripts/test_documentation_scope.py -k 'the_record_has_the_sections or the_record_passes_every_check or the_small_record_is_clean or page_table_with_no_rows or cell_outside_its_set or fed_by_that_is_not or path_outside_the_repository or generated_page_without or audience_without or duplicate_page_name or table_with_other_columns_or_a_short_row or missing_tree or page_in_the_tree or missing_page_table_or_first_release'
test_the_record_has_the_sections_this_unit_writes PASSED [  3%]
test_the_record_passes_every_check PASSED [  7%]
test_the_small_record_is_clean PASSED [ 11%]
test_a_page_table_with_no_rows_is_found PASSED [ 14%]
test_a_cell_outside_its_set_is_found_with_no_other_fault[audience-operator] PASSED [ 18%]
test_a_cell_outside_its_set_is_found_with_no_other_fault[quadrant-guide] PASSED [ 22%]
test_a_cell_outside_its_set_is_found_with_no_other_fault[written in-phase 4] PASSED [ 25%]
test_a_cell_outside_its_set_is_found_with_no_other_fault[first release-maybe] PASSED [ 29%]
test_a_fed_by_that_is_not_an_existing_path_or_a_phase_is_found[-fed by names no source] PASSED [ 33%]
test_a_fed_by_that_is_not_an_existing_path_or_a_phase_is_found[--fed by names no source] PASSED [ 37%]
test_a_fed_by_that_is_not_an_existing_path_or_a_phase_is_found[a/source.md-neither a backticked path nor] PASSED [ 40%]
test_a_fed_by_that_is_not_an_existing_path_or_a_phase_is_found[phase 0-outside 1 to 6] PASSED [ 44%]
test_a_fed_by_that_is_not_an_existing_path_or_a_phase_is_found[`a/source.md`; `a/gone.md`-does not exist] PASSED [ 48%]
test_a_path_outside_the_repository_is_found_though_it_exists[climbs out] PASSED [ 51%]
test_a_path_outside_the_repository_is_found_though_it_exists[absolute] PASSED [ 55%]
test_a_generated_page_without_its_generator_or_check_is_found[generator: `gen/make.py`; check:-a generator and a check] PASSED [ 59%]
test_a_generated_page_without_its_generator_or_check_is_found[generator: phase 9; check: `gen/test_make.py`-outside 1 to 6] PASSED [ 62%]
test_a_generated_page_without_its_generator_or_check_is_found[generator: `gen/make.py`; check: `gen/test_absent.py`-check path] PASSED [ 66%]
test_a_generated_page_without_its_generator_or_check_is_found[generator: `gen/make.py`, `gen/absent.py`; check: a test-generator path] PASSED [ 70%]
test_an_audience_without_a_how_to_or_an_explanation_is_found_where_it_lacks_it[3-audience-all-player has no tutorial or how-to page-True] PASSED [ 74%]
test_an_audience_without_a_how_to_or_an_explanation_is_found_where_it_lacks_it[6-first release-later-governance has no explanation page-False] PASSED [ 77%]
test_a_duplicate_page_name_is_found PASSED [ 81%]
test_a_page_in_the_tree_that_is_not_a_row_is_found PASSED [ 85%]
test_a_missing_tree_is_found[a missing fence] PASSED [ 88%]
test_a_table_with_other_columns_or_a_short_row_is_found PASSED [ 92%]
test_a_missing_page_table_or_first_release_section_is_found[## 4. The page table-missing section: the page table-1] PASSED [ 96%]
test_a_missing_page_table_or_first_release_section_is_found[## 6. The first release-missing section: the first release-2] PASSED [100%]
====================== 27 passed, 53 deselected in 0.44s =======================
```

What the check computes on the real record (`pc_counts.py`):

```text
page table: rows 59 shape problems []
problems(record): []
by audience: {'all': 8, 'custodian': 8, 'designer': 31, 'governance': 4, 'player': 8}
by quadrant: {'explanation': 11, 'how-to': 26, 'reference': 18, 'tutorial': 4}
by written in: {'phase 5': 5, 'phase 6': 53, 'phase 7': 1}
generated pages: 18
  designer: table quadrants ['explanation', 'how-to', 'reference', 'tutorial']; first-release quadrants ['explanation', 'how-to', 'reference', 'tutorial']
  player: table quadrants ['explanation', 'how-to', 'reference', 'tutorial']; first-release quadrants ['explanation', 'how-to', 'reference', 'tutorial']
  governance: table quadrants ['explanation', 'how-to']; first-release quadrants ['explanation', 'how-to']
  custodian: table quadrants ['explanation', 'how-to', 'reference']; first-release quadrants ['explanation', 'how-to', 'reference']
audience problems (table): []
tree pages: 59 tree problems: []
```

Each of the four audiences has a how-to or tutorial page and an explanation page in the table, and its own quadrants in the first release (the `table quadrants` lines print both).
Governance has only how-to and explanation pages (4 rows) and the custodian has no tutorial: R-1 asks for no more.

The fault tests (each plants the fault named on the small record and passes only when the check reports it, with the message shown; the small record is clean before the plant, `test_the_small_record_is_clean`, `test:650`):

| Test | The plant | The check says |
|---|---|---|
| `test_a_page_table_with_no_rows_is_found` | a table with a header and no rows | `the page table has no rows` |
| `test_a_cell_outside_its_set_is_found_with_no_other_fault` (4 cases) | audience `operator`; quadrant `guide`; written in `phase 4`; first release `maybe` | one problem, `<page>: <column> '<value>' is not one of ...` |
| `test_a_fed_by_that_is_not_an_existing_path_or_a_phase_is_found` (5) | fed by empty; `-`; a path without backticks; `phase 0`; a backticked path that does not exist | `fed by names no source`; `neither a backticked path nor`; `outside 1 to 6`; `does not exist` |
| `test_a_path_outside_the_repository_is_found_though_it_exists` (2) | `../outside.md` and an absolute path, both existing files | `is not a repository path` |
| `test_a_generated_page_without_its_generator_or_check_is_found` (4) | a generated cell with no check; generator `phase 9`; a check path that is absent; a generator path that is absent | `a generator and a check`; `outside 1 to 6`; `check path`; `generator path` |
| `test_an_audience_without_a_how_to_or_an_explanation_is_found_where_it_lacks_it` (2) | the player's only how-to marked `all` (no stand-in); the governance explanation page marked `later` | `player has no tutorial or how-to page` in the table and in the first release; `governance has no explanation page` in the first release only |
| `test_a_duplicate_page_name_is_found` | a row repeated | `the page name is used twice` |
| `test_a_table_with_other_columns_or_a_short_row_is_found` | a renamed column; a row of 6 cells | `exactly the columns`; `6 cells, 7 expected` |
| `test_a_page_in_the_tree_that_is_not_a_row_is_found`, `test_a_missing_tree_is_found` | a page in section 3's tree that the table lacks; the tree's fence removed | `the tree names 'Invented'`; `missing the tree` |
| `test_a_missing_page_table_or_first_release_section_is_found` (page table case) | the page table's heading renamed | `missing section: the page table` |

The same faults planted in the real record (`pc_mutations.py`; the control is the real record with no plant, which has no problem):

```text
$ uv run --frozen python -I pc_mutations.py   (the plants of R-1)
control: the real record, no plant: 0 problems
[R-1] plant: Home's audience 'all' -> 'operator'
    problems: 1; first: Home: audience 'operator' is not one of designer, player, governance, custodian, all
[R-1] plant: a Fed by path that does not exist (Tutorial 1's first source renamed)
    problems: 1; first: Tutorial 1: your first game: fed by path 'spec/logical/examples/gone.py' does not exist
[R-1] plant: governance's only explanation page set to reference
    problems: 2; first: governance has no explanation page
```

(The R-2 to R-5 plants are under their requirements; each plant's output is the line under it.)

## R-2: the first release is a marked subset that covers D-9, R-11, R-14 and R-21

Proof: the record's list (`record:260` to `record:291`: the 32 pages marked `yes`) and its coverage table (`record:295` to `record:300`), read by `coverage_problems` (`test:275`)
against the `REQUIRED` map (`test:48` to `test:62`), which says what each mission requirement needs: for D-9 all of the API, glossary and crosswalk pages; for R-11 the examples
gallery and at least one of the two pages on taking a turn; for R-14 the API page and at least one of Tutorial 1 and the first preconfigured game's guide; for R-21 all three
guides. The check fails on a requirement with no row or no page, a page the table lacks, a page not marked `yes`, a row that omits a required page, and a list that differs from the
marked rows (`release_list_problems`, `test:338`). The `REQUIRED` map is the check's own: its expected values come from the scope's R-2 and the mission, not from the record.

```text
$ sed -n '295,300p' notes/mission-3/documentation-scope.md   (the record's coverage table, section 6)
| Requirement | What it asks | Pages |
|---|---|---|
| D-9 | The documentation site, with its generated API reference, glossary and crosswalk | Reference: the API; Reference: the glossary; Reference: the crosswalk |
| R-11 | Each game served through MCP and a command line, from an image: a served example, its command line and its image | The examples gallery and the table of their games; How to take a turn through MCP; How to take a turn from the command line; How to deploy a game and build its image; Reference: the command line and the MCP tools |
| R-14 | A strict build with MkDocs, Material and mkdocstrings; the code in the guides runs as tests | Reference: the API; Tutorial 1: your first game; Guide: preconfigured game A |
| R-21 | A guide for each of the three preconfigured games, run as a test | Guide: preconfigured game A; Guide: preconfigured game B; Guide: preconfigured game C |
```

```text
$ uv run --frozen pytest -v -p no:cacheprovider tests/scripts/test_documentation_scope.py -k 'the_record_passes_every_check or the_real_record_fails_when or coverage_table_that_misses or required_page_the_table_lacks or coverage_table_with_other_columns or release_list_that_differs or missing_page_table_or_first_release or audience_without'
test_the_record_passes_every_check PASSED [  5%]
test_the_real_record_fails_when_a_requirement_row_names_other_pages[R-11-Reference: the API-R-11: the coverage row names none of] PASSED [ 11%]
test_an_audience_without_a_how_to_or_an_explanation_is_found_where_it_lacks_it[3-audience-all-player has no tutorial or how-to page-True] PASSED [ 17%]
test_an_audience_without_a_how_to_or_an_explanation_is_found_where_it_lacks_it[6-first release-later-governance has no explanation page-False] PASSED [ 23%]
test_a_coverage_table_that_misses_a_requirement_or_its_pages_is_found[coverage0-D-9: the coverage table has no row] PASSED [ 29%]
test_a_coverage_table_that_misses_a_requirement_or_its_pages_is_found[coverage1-R-21: its coverage row names no page] PASSED [ 35%]
test_a_coverage_table_that_misses_a_requirement_or_its_pages_is_found[coverage2-R-11: 'Nowhere' is not a row] PASSED [ 41%]
test_a_coverage_table_that_misses_a_requirement_or_its_pages_is_found[coverage3-R-21: 'Later page' is not a first-release page] PASSED [ 47%]
test_a_coverage_table_that_misses_a_requirement_or_its_pages_is_found[coverage4-D-9: the coverage table lists it twice] PASSED [ 52%]
test_a_coverage_table_that_misses_a_requirement_or_its_pages_is_found[coverage5-D-9: the coverage row does not name 'API'] PASSED [ 58%]
test_a_coverage_table_that_misses_a_requirement_or_its_pages_is_found[coverage6-R-14: the coverage row names none of Learn it; Slots] PASSED [ 64%]
test_a_coverage_table_that_misses_a_requirement_or_its_pages_is_found[coverage7-coverage row 'D-9': 2 cells, 3 expected] PASSED [ 70%]
test_a_required_page_the_table_lacks_is_found PASSED [ 76%]
test_a_coverage_table_with_other_columns_is_found PASSED [ 82%]
test_a_release_list_that_differs_from_the_marked_rows_is_found PASSED [ 88%]
test_a_missing_page_table_or_first_release_section_is_found[## 4. The page table-missing section: the page table-1] PASSED [ 94%]
test_a_missing_page_table_or_first_release_section_is_found[## 6. The first release-missing section: the first release-2] PASSED [100%]
====================== 17 passed, 63 deselected in 0.12s =======================
```

What the check computes on the real record:

```text
first release: 32 of 59 later: 27
first release by audience: {'all': 5, 'custodian': 6, 'designer': 13, 'governance': 2, 'player': 6}
first release by quadrant: {'explanation': 7, 'how-to': 13, 'reference': 10, 'tutorial': 2}
  designer: table quadrants ['explanation', 'how-to', 'reference', 'tutorial']; first-release quadrants ['explanation', 'how-to', 'reference', 'tutorial']
  player: table quadrants ['explanation', 'how-to', 'reference', 'tutorial']; first-release quadrants ['explanation', 'how-to', 'reference', 'tutorial']
  governance: table quadrants ['explanation', 'how-to']; first-release quadrants ['explanation', 'how-to']
  custodian: table quadrants ['explanation', 'how-to', 'reference']; first-release quadrants ['explanation', 'how-to', 'reference']
audience problems (first release): []
release list names: 32 problems: []
coverage problems: []
  coverage D-9 -> 3 pages
  coverage R-11 -> 5 pages
  coverage R-14 -> 3 pages
  coverage R-21 -> 3 pages
REQUIRED map:
  D-9: all of 3, at least one of 0
  R-11: all of 1, at least one of 2
  R-14: all of 1, at least one of 2
  R-21: all of 3, at least one of 0
```

The fault tests:

| Test | The plant | The check says |
|---|---|---|
| `test_a_coverage_table_that_misses_a_requirement_or_its_pages_is_found` (8 cases) | the D-9 row deleted; R-21 with no page; R-11 naming a page that is no row; R-21 naming a page marked `later`; D-9 listed twice; D-9 without the API page; R-14 naming neither Tutorial 1 nor the guide; a coverage row of 2 cells | `the coverage table has no row`; `names no page`; `is not a row`; `is not a first-release page`; `lists it twice`; `does not name 'API'`; `names none of`; `2 cells, 3 expected` |
| `test_a_required_page_the_table_lacks_is_found` | a requirement that needs a page the table has not | `required page ... is not a row of the page table` |
| `test_a_coverage_table_with_other_columns_is_found` | the coverage table's header renamed | `the coverage table must have exactly the columns` |
| `test_a_release_list_that_differs_from_the_marked_rows_is_found` | the list gains a `later` page; the list loses a `yes` page | `the first release names 'Later page'`; `the first release leaves out` |
| `test_a_missing_page_table_or_first_release_section_is_found` (first release case) | the first release's heading renamed | `missing section: the first release`, twice (the list and the table) |
| `test_an_audience_without_a_how_to_or_an_explanation_is_found_where_it_lacks_it` (the first release case) | as under R-1 | `the first release: governance has no explanation page` |
| `test_the_real_record_fails_when_a_requirement_row_names_other_pages` | the real record's R-11 row rewritten to name only the API page | `R-11: the coverage row names none of` |

The same faults planted in the real record:

```text
$ uv run --frozen python -I pc_mutations.py   (the plants of R-2)
[R-2] plant: the R-21 coverage row drops Guide B
    problems: 1; first: R-21: the coverage row does not name 'Guide: preconfigured game B'
[R-2] plant: Reference: the glossary marked 'later' (it is a D-9 page)
    problems: 2; first: D-9: 'Reference: the glossary' is not a first-release page
```

## R-3: each of the closing plan's 18 concepts and each of WP19's four hand-off rows is in the concept map with a page or a reason

Proof: the record's section 5 (`record:221` to `record:254`; the table `record:225` to `record:248`) read by `map_problems` (`test:397`) against the two source tables the check
parses itself: the closing plan's section 1 (`plan_names`, `test:380`: the number and the bold name of each row of `work-packages/MISSION-2-closing-plan.md`'s table) and the carve
list's 'Hand-off to the documentation' table (`handoff_names`, `test:390`, in the table's order: concepts 1, 3, 5 and 10). Every concept must be a row with its number and name
exactly, its source column right, and either pages that are rows of the page table (with the reason `-`) or a reason (with no page); none may be both or neither.

```text
$ uv run --frozen pytest -v -p no:cacheprovider tests/scripts/test_documentation_scope.py -k 'the_concept_map_holds or concepts_are_read_by_number or the_small_concept_map or concept_map_that_misses'
test_the_concept_map_holds_the_closing_plans_18_concepts_and_the_four_hand_off_rows PASSED [  8%]
test_the_small_concept_map_and_generated_table_are_clean PASSED [ 16%]
test_the_closing_plans_and_the_carve_lists_concepts_are_read_by_number_and_name PASSED [ 25%]
test_a_concept_map_that_misses_a_concept_or_its_page_or_reason_is_found[rows0-C1 Alpha one: the concept map leaves it out] PASSED [ 33%]
test_a_concept_map_that_misses_a_concept_or_its_page_or_reason_is_found[rows1-C3 Gamma: is not a concept of] PASSED [ 41%]
test_a_concept_map_that_misses_a_concept_or_its_page_or_reason_is_found[rows2-C1: the concept map lists it twice] PASSED [ 50%]
test_a_concept_map_that_misses_a_concept_or_its_page_or_reason_is_found[rows3-C1: expected 'Alpha one'] PASSED [ 58%]
test_a_concept_map_that_misses_a_concept_or_its_page_or_reason_is_found[rows4-H1: expected 'Alpha one' from carve list hand-off] PASSED [ 66%]
test_a_concept_map_that_misses_a_concept_or_its_page_or_reason_is_found[rows5-C1: page 'Nowhere' is not a row of the page table] PASSED [ 75%]
test_a_concept_map_that_misses_a_concept_or_its_page_or_reason_is_found[rows6-C2: names no page and gives no reason] PASSED [ 83%]
test_a_concept_map_that_misses_a_concept_or_its_page_or_reason_is_found[rows7-C1: names pages, so its reason must be -] PASSED [ 91%]
test_a_concept_map_that_misses_a_concept_or_its_page_or_reason_is_found[rows8-C1: names no page and gives no reason] PASSED [100%]
====================== 12 passed, 68 deselected in 0.05s =======================
```

What the check reads and computes:

```text
closing plan concepts read: 18 numbers 1 to 18
carve list hand-off rows read: 4 ['Contexts of use', 'The crew-station picture', "The custodian's duties", 'Building an emulated world']
concept map rows: 22 C rows 18 H rows 4
  rows with pages: 22 rows with a reason instead: 0
  rows with both empty: 0
  distinct pages used: 38
map problems: [] []
```

The 22 rows and the pages each names (the count is of pages named in the row):

```text
  C1 Contexts of use (closing plan section 1) -> 2 page(s)
  C2 The chip-and-socket picture (closing plan section 1) -> 1 page(s)
  C3 The crew-station picture (closing plan section 1) -> 3 page(s)
  C4 Command's accountability (closing plan section 1) -> 4 page(s)
  C5 The custodian's duties (closing plan section 1) -> 8 page(s)
  C6 Agents as players (closing plan section 1) -> 3 page(s)
  C7 Person-level separation of duty and human sign-off (closing plan section 1) -> 2 page(s)
  C8 Player models and the game theory (closing plan section 1) -> 1 page(s)
  C9 Validation and calibration practice (closing plan section 1) -> 4 page(s)
  C10 Building an emulated world (closing plan section 1) -> 2 page(s)
  C11 Where a common policy goes (closing plan section 1) -> 1 page(s)
  C12 Long-running work (closing plan section 1) -> 1 page(s)
  C13 Reconfiguring a game (closing plan section 1) -> 3 page(s)
  C14 Using the interface standards (closing plan section 1) -> 4 page(s)
  C15 The levels of architecture (closing plan section 1) -> 2 page(s)
  C16 The name (closing plan section 1) -> 2 page(s)
  C17 Two principles for every game (closing plan section 1) -> 2 page(s)
  C18 What a game must, should and may have, and its game profile (closing plan section 1) -> 3 page(s)
  H1 Contexts of use (carve list hand-off) -> 1 page(s)
  H2 The crew-station picture (carve list hand-off) -> 3 page(s)
  H3 The custodian's duties (carve list hand-off) -> 5 page(s)
  H4 Building an emulated world (carve list hand-off) -> 2 page(s)
```

All 22 concepts name pages; none is placed by a reason. The names are the closing plan's names (the check compares them), so row `C2` reads 'The chip-and-socket picture' and `C4` 'Command's
accountability', words the glossary retires; the record says so at `record:223` and the ACE kept them as kept rows (`decisions:11`, flagged judgement (a)). The four hand-off rows map to
the pages the carve list says the documentation must carry: H1 contexts of use (`Contexts of use`); H2 the crew-station picture (the players' explanation and how-to pages and the
emulated world's how-to); H3 the custodian's duties (the three custodian how-to pages, the facilities explanation and the template game's CI/CD guide); H4 building an emulated world (its how-to
and the examples gallery). The two further statements the carve list asks of the documentation, where the board of retired code names is documented and the purpose of the listings and the
fixtures, are `record:252` and `record:254`.

The fault tests (`test_a_concept_map_that_misses_a_concept_or_its_page_or_reason_is_found`, 9 cases, on a map of two closing-plan concepts and one hand-off row; and the read of the two sources):

| Plant | The check says |
|---|---|
| a concept row deleted (C1) | `C1 Alpha one: the concept map leaves it out` |
| a row for a concept the plan does not have (C3) | `C3 Gamma: is not a concept of the closing plan or the hand-off` |
| a row listed twice | `C1: the concept map lists it twice` |
| a name that is not the plan's name | `C1: expected 'Alpha one'` |
| a hand-off row whose source reads `closing plan section 1` | `H1: expected 'Alpha one' from carve list hand-off` |
| a page that is no row of the page table | `C1: page 'Nowhere' is not a row of the page table` |
| no page and no reason; an empty page cell | `C2: names no page and gives no reason`; `C1: names no page and gives no reason` |
| pages and a reason together | `C1: names pages, so its reason must be -` |

`test_the_closing_plans_and_the_carve_lists_concepts_are_read_by_number_and_name` (`test:853`) checks the two parsers on small texts; `test_the_concept_map_holds_the_closing_plans_18_concepts_and_the_four_hand_off_rows`
(`test:533`) asserts that the real closing plan yields exactly the numbers 1 to 18 and the real carve list exactly four names, so the check cannot pass by reading nothing.

The same faults planted in the real record:

```text
$ uv run --frozen python -I pc_mutations.py   (the plants of R-3)
[R-3] plant: concept map row C5 deleted
    problems: 1; first: C5 The custodian's duties: the concept map leaves it out
[R-3] plant: concept map row H3 loses its pages and gives no reason
    problems: 1; first: H3: names no page and gives no reason
```

## R-4: each generated page names its source, its generator and its check; each existing generator exists and keeps its own currency check

Proof: the 18 generated rows of the page table (`record:196`, `:198`, `:202` to `:215`, `:217` and `:218`) and section 7's table (`record:308` to `record:327`), which `generated_table_problems`
(`test:438`) equals to the page table's generated rows both ways: the same source, generator and check cells, and `Exists now` true to the checkout (`exists_now`, `test:429`: `yes` only when
every generator path exists, `no (phase N)` when the generator is still to be written). The path of each existing generator, and of each check file the rows name, exists
(`generated_problems`, above). Each existing generator keeps its own currency check: a `--check` of its own and a test file, both run below.

```text
$ uv run --frozen pytest -v -p no:cacheprovider tests/scripts/test_documentation_scope.py -k 'the_generated_table_passes or generated_table_that_differs or exists_now_is_yes or generated_page_without or the_small_concept_map_and_generated'
test_the_generated_table_passes_on_this_checkout PASSED [  7%]
test_a_generated_page_without_its_generator_or_check_is_found[generator: `gen/make.py`; check:-a generator and a check] PASSED [ 15%]
test_a_generated_page_without_its_generator_or_check_is_found[generator: phase 9; check: `gen/test_make.py`-outside 1 to 6] PASSED [ 23%]
test_a_generated_page_without_its_generator_or_check_is_found[generator: `gen/make.py`; check: `gen/test_absent.py`-check path] PASSED [ 30%]
test_a_generated_page_without_its_generator_or_check_is_found[generator: `gen/make.py`, `gen/absent.py`; check: a test-generator path] PASSED [ 38%]
test_the_small_concept_map_and_generated_table_are_clean PASSED [ 46%]
test_a_generated_table_that_differs_from_the_page_tables_generated_rows_is_found[rows0-leaves out 'API', a generated row of the page table] PASSED [ 53%]
test_a_generated_table_that_differs_from_the_page_tables_generated_rows_is_found[rows1-names 'Home', which is not a generated] PASSED [ 61%]
test_a_generated_table_that_differs_from_the_page_tables_generated_rows_is_found[rows2-API: the generated table lists it twice] PASSED [ 69%]
test_a_generated_table_that_differs_from_the_page_tables_generated_rows_is_found[rows3-API: generator reads] PASSED [ 76%]
test_exists_now_is_yes_only_when_every_generator_path_exists[generator: `gen/make.py`, phase 5; check: a test-no (phase 5)] PASSED [ 84%]
test_exists_now_is_yes_only_when_every_generator_path_exists[generator: `gen/make.py`, `gen/absent.py`; check: a test-no] PASSED [ 92%]
test_exists_now_is_yes_only_when_every_generator_path_exists[generator: `gen/make.py`, `a/more.md`; check: a test-yes] PASSED [100%]
====================== 13 passed, 67 deselected in 0.08s =======================
```

What the check computes, and which generators and check files the record names (`pc_generators.py`):

```text
generated pages: 18
generated table rows: 18 problems: [] []
  exists now: {'yes': 4, 'no (phase 6)': 14}
  Players, agents, roles and the listing | generator `tests/support/listing_figures.py` | exists now yes
  Shared goals and potential games | generator `spec/functional/figures.py` | exists now yes
  The design records | generator `spec/functional/glossary.py`, `spec/logical/glossary.py`, `spec/functional/requirements.py`, `spec/logical/requirements.py`, `spec/logical/figures.py`, `spec/physical/component_map.py` | exists now yes
  The examples gallery and the table of their games | generator phase 6 | exists now no (phase 6)
  Reference: the world model slot | generator phase 6 | exists now no (phase 6)
  Reference: the rules slot | generator phase 6 | exists now no (phase 6)
  Reference: the roles slot | generator phase 6 | exists now no (phase 6)
  Reference: the metrics slot | generator phase 6 | exists now no (phase 6)
  Reference: the ledger slot | generator phase 6 | exists now no (phase 6)
  Reference: the playbooks slot | generator phase 6 | exists now no (phase 6)
  Reference: the couplings slot | generator phase 6 | exists now no (phase 6)
  Reference: the sensor hookup | generator phase 6 | exists now no (phase 6)
  Reference: the actuator hookup | generator phase 6 | exists now no (phase 6)
  Reference: the oracle hookup | generator phase 6 | exists now no (phase 6)
  Reference: the API | generator phase 6 | exists now no (phase 6)
  Reference: the command line and the MCP tools | generator phase 6 | exists now no (phase 6)
  Reference: the crosswalk | generator `docs/vocabulary/crosswalk/build.py` | exists now yes
  Reference: the requirements trace | generator `spec/physical/trace.py`, phase 6 | exists now no (phase 6)
generated rows: 18
generator paths named (existing, not 'phase N'): 10
  exists  tests/support/listing_figures.py  (named by 1 row(s))
  exists  spec/functional/figures.py  (named by 1 row(s))
  exists  spec/functional/glossary.py  (named by 1 row(s))
  exists  spec/logical/glossary.py  (named by 1 row(s))
  exists  spec/functional/requirements.py  (named by 1 row(s))
  exists  spec/logical/requirements.py  (named by 1 row(s))
  exists  spec/logical/figures.py  (named by 1 row(s))
  exists  spec/physical/component_map.py  (named by 1 row(s))
  exists  docs/vocabulary/crosswalk/build.py  (named by 1 row(s))
  exists  spec/physical/trace.py  (named by 1 row(s))
check files named by path: 8
  exists  tests/support/test_support_listing_figures.py  (named by 1 row(s))
  exists  tests/functional/test_functional_figures.py  (named by 1 row(s))
  exists  tests/functional/test_functional_glossary.py  (named by 1 row(s))
  exists  tests/logical/test_logical_requirements_glossary.py  (named by 1 row(s))
  exists  tests/functional/test_functional_requirements.py  (named by 1 row(s))
  exists  tests/logical/test_logical_figures.py  (named by 1 row(s))
  exists  tests/physical/test_physical_generators.py  (named by 2 row(s))
  exists  docs/vocabulary/crosswalk/build.py  (named by 1 row(s))
```

The paths exist (`ls -l` of the ten, and each file's own `--check` option):

```text
$ ls -l <the ten generator paths>
3956 docs/vocabulary/crosswalk/build.py
8753 spec/functional/figures.py
13834 spec/functional/glossary.py
17115 spec/functional/requirements.py
14663 spec/logical/figures.py
11035 spec/logical/glossary.py
15303 spec/logical/requirements.py
44781 spec/physical/component_map.py
27503 spec/physical/trace.py
3933 tests/support/listing_figures.py
$ grep -c -e "--check" <each>
6 tests/support/listing_figures.py
5 spec/functional/figures.py
5 spec/logical/figures.py
6 spec/functional/glossary.py
5 spec/logical/glossary.py
5 spec/functional/requirements.py
5 spec/logical/requirements.py
5 spec/physical/component_map.py
5 spec/physical/trace.py
3 docs/vocabulary/crosswalk/build.py
```

Each existing generator's `--check` (the nine of the specification as WP20's package check ran them, and the crosswalk's):

```text
$ env PYTHONPATH=spec:tests uv run --frozen python -m support.listing_figures --check
(exit 0)
$ env PYTHONPATH=spec uv run --frozen python -m functional.figures --check
(exit 0)
$ uv run --frozen python spec/functional/glossary.py --check
(exit 0)
$ env PYTHONPATH=spec uv run --frozen python -m logical.glossary --check
(exit 0)
$ uv run --frozen python spec/functional/requirements.py --check
(exit 0)
$ env PYTHONPATH=spec uv run --frozen python -m logical.requirements --check
(exit 0)
$ env PYTHONPATH=spec uv run --frozen python -m logical.figures --check
(exit 0)
$ env PYTHONPATH=spec uv run --frozen python -m physical.component_map --check
(exit 0)
$ env PYTHONPATH=spec uv run --frozen python -m physical.trace --check
(exit 0)
$ uv run --frozen python docs/vocabulary/crosswalk/build.py --check
(exit 0)
```

The seven test files that the rows name as the checks of the generators:

```text
$ uv run --frozen pytest -q -p no:cacheprovider tests/support/test_support_listing_figures.py tests/functional/test_functional_figures.py tests/functional/test_functional_glossary.py tests/logical/test_logical_requirements_glossary.py tests/functional/test_functional_requirements.py tests/logical/test_logical_figures.py tests/physical/test_physical_generators.py
.......................................................................
R-13: 52 tested, 0 planned (0 tests to write), 2 by inspection; planned and ready to flip: none
. [ 36%]
........................................................................ [ 73%]
...................................................                      [100%]
195 passed in 12.47s
```

`scripts/check.sh` runs the crosswalk's `--check` as a step of its own (`scripts/check.sh:88`), so CI's `checks` job runs it too. The glossary pages are not generated (their rows read `-`) and are
under R-6. The generators that do not exist yet (14 rows, all phase 6) are named by `phase 6` with the check each will have, as the scope asks; none is built by this package.

The fault tests of the generated table (`test_a_generated_table_that_differs_from_the_page_tables_generated_rows_is_found`, 4 cases; `test_exists_now_is_yes_only_when_every_generator_path_exists`, 3 cases):

| Plant | The check says |
|---|---|
| the generated table empty | `leaves out 'API', a generated row of the page table` |
| a row for a page that is not generated | `names 'Home', which is not a generated row` |
| a row listed twice | `API: the generated table lists it twice` |
| a generator cell that differs from the page table's | `API: generator reads` |
| `Exists now` read against a generator `gen/make.py, phase 5` (must be `no (phase 5)`), a generator list with an absent path (`no`), and a list of existing paths (`yes`); each with a wrong value | `exists now reads` on the wrong value |

The generated-page faults of R-1's table (a generator or check path that does not exist; a generator phase outside 1 to 6; a generated cell without a check) are R-4's too. The same faults
planted in the real record:

```text
$ uv run --frozen python -I pc_mutations.py   (the plants of R-4)
[R-4] plant: a generated row's generator path is made up (crosswalk build.py)
    problems: 3; first: Reference: the crosswalk: generator path 'docs/vocabulary/crosswalk/make.py' does not exist
[R-4] plant: section 7's 'Exists now' for the crosswalk made 'no'
    problems: 1; first: Reference: the crosswalk: exists now reads 'no', the page table and the repository give 'yes'
```

## R-5: each build check of G5 is stated with where it runs, what it needs and the phase that adds it; none is configured

Proof, the record: section 8's table (`record:335` to `record:344`: eight checks, the five the scope names first), read by `build_problems` (`test:469`): the exact columns, a value in every cell, a
phase written `phase N` with N from 1 to 6, and a row for each of the strict build, the docstring lint, the guides' code, the link check and the currency of the generated pages. Where each runs
is stated in terms of what exists: `scripts/check.sh`'s tiers and CI's two jobs (below).

```text
$ uv run --frozen pytest -v -p no:cacheprovider tests/scripts/test_documentation_scope.py -k 'the_build_checks_and_the_questions_pass or build_checks_table_that_lacks'
test_the_build_checks_and_the_questions_pass_on_this_checkout PASSED [ 16%]
test_a_build_checks_table_that_lacks_a_check_a_cell_or_a_phase_is_found[rows0-None-the checks leave out the link check] PASSED [ 33%]
test_a_build_checks_table_that_lacks_a_check_a_cell_or_a_phase_is_found[rows1-None-The docstring lint: needs is empty] PASSED [ 50%]
test_a_build_checks_table_that_lacks_a_check_a_cell_or_a_phase_is_found[rows2-None-phase 'phase 7' is not `phase N` with N from 1 to 6] PASSED [ 66%]
test_a_build_checks_table_that_lacks_a_check_a_cell_or_a_phase_is_found[rows3-None-phase 'nightly' is not `phase N` with N from 1 to 6] PASSED [ 83%]
test_a_build_checks_table_that_lacks_a_check_a_cell_or_a_phase_is_found[None-head4-exactly the columns] PASSED [100%]
======================= 6 passed, 74 deselected in 0.04s =======================
```

What the check reads (the rows and the phase of each):

```text
build checks rows: 8 problems: [] []
  The strict build | phase phase 6
  The docstring lint | phase phase 4
  The guides' code run as tests | phase phase 5
  The link check | phase phase 6
  The generated pages' currency | phase phase 6
  The included pages equal their sources | phase phase 6
  The examples' served pages and commands | phase phase 6
  The vocabulary check over the docs | phase phase 6
question problems: []
```

The fault tests (`test_a_build_checks_table_that_lacks_a_check_a_cell_or_a_phase_is_found`, 5 cases): a row deleted (`the checks leave out the link check`); an empty cell
(`The docstring lint: needs is empty`); a phase `phase 7` and a phase `nightly` (`is not `phase N` with N from 1 to 6`); a renamed column (`exactly the columns`). The same faults planted in
the real record:

```text
$ uv run --frozen python -I pc_mutations.py   (the plants of R-5)
[R-5] plant: the link check row of section 8 deleted
    problems: 1; first: the checks leave out the link check
[R-5] plant: the strict build row's phase made 'phase 7'
    problems: 1; first: The strict build: phase 'phase 7' is not `phase N` with N from 1 to 6
```

The record's section 10 (the 14 questions) is D-1's, not R-5's; its check (`question_problems`, `test:485`: numbered `Q1`.. in turn, each with a `Recommendation:` line, at least eight) is run by
`test_the_build_checks_and_the_questions_pass_on_this_checkout` above and has four fault tests:

```text
$ uv run --frozen pytest -v -p no:cacheprovider tests/scripts/test_documentation_scope.py -k 'questions_that_skip'
test_questions_that_skip_a_number_a_recommendation_or_fall_short_are_found[doc0-missing section] PASSED [ 25%]
test_questions_that_skip_a_number_a_recommendation_or_fall_short_are_found[doc1-not numbered Q1.. consecutively] PASSED [ 50%]
test_questions_that_skip_a_number_a_recommendation_or_fall_short_are_found[doc2-Q2: no recommendation] PASSED [ 75%]
test_questions_that_skip_a_number_a_recommendation_or_fall_short_are_found[doc3-at least 3 questions] PASSED [100%]
======================= 4 passed, 76 deselected in 0.04s =======================
```

Proof, that nothing is configured: the ACE's call of Mon 28 Dec, 04:08 (`decisions:12`) drops a standing test that `mkdocs.yml` is absent, since such a test would fail the day phase 6 does its
own work; R-5's absence is checked once, here, by command. The listing and the dependency groups at this head:

```text
$ git ls-files | grep -i mkdocs
(grep exit 1: 1 means no match)
$ ls mkdocs.yml mkdocs.yaml
ls: mkdocs.yaml: No such file or directory
ls: mkdocs.yml: No such file or directory
$ grep -n "docs" pyproject.toml
21:# The records tooling: docs/vocabulary/crosswalk/build.py reads and writes RDF (WP18, R-10).
(grep exit 0)
$ sed -n "/dependency-groups/,/^$/p" pyproject.toml
[dependency-groups]
dev = [
    "pytest",
    "ruff",
]
spec = [
    "gds-framework==0.3.0",
    "gds-viz==0.1.2",
    "pyyaml>=6",
]
# The records tooling: docs/vocabulary/crosswalk/build.py reads and writes RDF (WP18, R-10).
records = [
    "rdflib>=7.6,<8",
]

$ git ls-files docs
docs/images/abstraction-levels.svg
docs/images/action-arena.svg
docs/images/dependency-structure.svg
docs/vocabulary/crosswalk/build.py
docs/vocabulary/crosswalk/crosswalk.md
docs/vocabulary/crosswalk/crosswalk.ttl
docs/vocabulary/crosswalk/sources.md
docs/vocabulary/glossary.md
$ grep -n -i -E "mkdocs|material|mkdocstrings" pyproject.toml uv.lock .github/workflows/*.yml scripts/check.sh
pyproject.toml:51:# notes/ holds input material (e.g. notes/inputs/trade_study_scoring.py), not project code; it is not
(grep exit 0)
$ git ls-files | grep -E "(^|/)(mkdocs|docs)[^/]*\.(yml|yaml|toml)$"
(grep exit 1)
```

There is no `mkdocs.yml`; `pyproject.toml` has the groups `dev`, `spec` and `records` and no `docs` group (the one grep hit for `docs` is the comment on the `records` group, which names the crosswalk's
path); `pyproject.toml`, `uv.lock`, the workflows and `scripts/check.sh` name none of MkDocs, Material or mkdocstrings (the one hit, `pyproject.toml:51`, is the English word 'material' in a comment on `notes/`); and
`git ls-files docs` is the three figures and the vocabulary (R-6). Where each check can run, as the record states it (`record:333`), is true of the two homes at this head:

```text
$ grep -n -E "^  [a-z]+:|run:|BYOO_FULL|name:" .github/workflows/ci.yml
1:name: CI
6:  push:
10:  contents: read
16:  BYOO_FULL: '1'
21:  tests:
29:      - run: uv run --frozen pytest -q -p no:cacheprovider
32:  checks:
40:      - run: scripts/check.sh --checks
$ grep -n -E "select|\[tool.ruff" pyproject.toml
48:[tool.ruff]
(exit 0)
```

`scripts/check.sh --checks` is CI's `checks` job and the tests run in the `tests` job with `BYOO_FULL` set for the whole workflow (`ci.yml:16`); `pyproject.toml` has no `select` key anywhere (the grep finds only the
`[tool.ruff]` header at line 48), so the record's statement that no `D` rule is selected today is true.

## R-6: the glossary and the crosswalk are at their new paths, every reader is updated, the pointers exist and the history is reachable

Proof, in clauses (the scope's R-6 and D-3):

**(a) The new paths, the three figures and the vocabulary folder.** Tests: `test_the_glossary_and_the_crosswalk_are_at_their_new_paths_and_the_glossarys_link_holds` (`test:1039`: the glossary and the
four crosswalk files are files, and every relative link in the glossary resolves from its new place), `test_the_figures_are_the_only_images_the_documentation_holds` (`test:1087`).

```text
$ uv run --frozen pytest -v -p no:cacheprovider tests/scripts/test_documentation_scope.py -k 'the_glossary_and_the_crosswalk_are_at or each_old_path_is_a_pointer or no_file_outside_the_records or file_that_names_an_old_path or git_log_follows or figures_are_the_only_images'
test_the_glossary_and_the_crosswalk_are_at_their_new_paths_and_the_glossarys_link_holds PASSED [  9%]
test_each_old_path_is_a_pointer_to_the_new_one PASSED [ 18%]
test_no_file_outside_the_records_of_history_names_an_old_path PASSED [ 27%]
test_a_file_that_names_an_old_path_is_found[glossary-draft] PASSED [ 36%]
test_a_file_that_names_an_old_path_is_found[mission-2/crosswalk] PASSED [ 45%]
test_git_log_follows_each_moved_file_back_through_its_old_path[docs/vocabulary/glossary.md] PASSED [ 54%]
test_git_log_follows_each_moved_file_back_through_its_old_path[docs/vocabulary/crosswalk/build.py] PASSED [ 63%]
test_git_log_follows_each_moved_file_back_through_its_old_path[docs/vocabulary/crosswalk/crosswalk.md] PASSED [ 72%]
test_git_log_follows_each_moved_file_back_through_its_old_path[docs/vocabulary/crosswalk/crosswalk.ttl] PASSED [ 81%]
test_git_log_follows_each_moved_file_back_through_its_old_path[docs/vocabulary/crosswalk/sources.md] PASSED [ 90%]
test_the_figures_are_the_only_images_the_documentation_holds PASSED [100%]
====================== 11 passed, 69 deselected in 1.34s =======================
```

```text
$ git ls-files docs/images
docs/images/abstraction-levels.svg
docs/images/action-arena.svg
docs/images/dependency-structure.svg
$ git ls-files docs/vocabulary
docs/vocabulary/crosswalk/build.py
docs/vocabulary/crosswalk/crosswalk.md
docs/vocabulary/crosswalk/crosswalk.ttl
docs/vocabulary/crosswalk/sources.md
docs/vocabulary/glossary.md
$ git ls-files notes/mission-2/crosswalk notes/mission-2/glossary-draft.md
notes/mission-2/crosswalk/README.md
notes/mission-2/glossary-draft.md
$ cat notes/mission-2/glossary-draft.md
Moved: the approved glossary is [docs/vocabulary/glossary.md](../../docs/vocabulary/glossary.md); records of history cite this path.
[wc -l: 1 ]
$ cat notes/mission-2/crosswalk/README.md
The crosswalk moved to [docs/vocabulary/crosswalk/](../../../docs/vocabulary/crosswalk/): its Turtle source, its build script, its table and the record of how its sources were checked. Records of history cite this folder.
[wc -l: 1 ]
$ git log --format="%h %s" --diff-filter=R -M --name-status -1 f3d63969   (the move commit)
f3d63969 WP21-U3: move the approved glossary and its crosswalk to docs/vocabulary/ (renames only)

R100	notes/mission-2/crosswalk/build.py	docs/vocabulary/crosswalk/build.py
R100	notes/mission-2/crosswalk/crosswalk.md	docs/vocabulary/crosswalk/crosswalk.md
R100	notes/mission-2/crosswalk/crosswalk.ttl	docs/vocabulary/crosswalk/crosswalk.ttl
R100	notes/mission-2/crosswalk/sources.md	docs/vocabulary/crosswalk/sources.md
R100	notes/mission-2/glossary-draft.md	docs/vocabulary/glossary.md
$ git show --stat -M --format=%h f3d63969 | tail -8
f3d63969 WP21-U3: move the approved glossary and its crosswalk to docs/vocabulary/ (renames only)

 {notes/mission-2 => docs/vocabulary}/crosswalk/build.py          | 0
 {notes/mission-2 => docs/vocabulary}/crosswalk/crosswalk.md      | 0
 {notes/mission-2 => docs/vocabulary}/crosswalk/crosswalk.ttl     | 0
 {notes/mission-2 => docs/vocabulary}/crosswalk/sources.md        | 0
 notes/mission-2/glossary-draft.md => docs/vocabulary/glossary.md | 0
 5 files changed, 0 insertions(+), 0 deletions(-)
```

```text
$ bash pc_misc.sh   (the first half: the follow and blame counts of each moved file)
docs/vocabulary/glossary.md follow=64 oldest=7ef6bfc9 blame_commits=41
docs/vocabulary/crosswalk/build.py follow=7 oldest=bbfb897c blame_commits=5
docs/vocabulary/crosswalk/crosswalk.md follow=44 oldest=bbfb897c blame_commits=16
docs/vocabulary/crosswalk/crosswalk.ttl follow=49 oldest=bbfb897c blame_commits=41
docs/vocabulary/crosswalk/sources.md follow=17 oldest=cc5115d7 blame_commits=10
```

(The `git ls-files notes/mission-2/crosswalk notes/mission-2/glossary-draft.md` in the first block shows the two pointers are the only tracked files at the old paths.)

**(b) The pointers.** `test_each_old_path_is_a_pointer_to_the_new_one` (`test:1054`): the old glossary path is one line that holds the new path; the old crosswalk folder holds `README.md` only,
and it names the new folder. Their texts are printed in the first block above: each is one line with a relative link.

**(c) The history is reachable.** The move is the commit `f3d63969`, five renames at 100%, and nothing else (the first block above: `R100` five times; `0 insertions(+), 0 deletions(-)`).
`test_git_log_follows_each_moved_file_back_through_its_old_path` (`test:1077`, five cases) asserts that `git log --follow` from each new path reaches the commit that created the file
(`7ef6bfc9` for the glossary, `bbfb897c` for `build.py`, `crosswalk.md` and `crosswalk.ttl`, `cc5115d7` for `sources.md`), and skips, naming the commit, on a clone that lacks it. The counts
at this head are in the second block: the glossary 64 commits by `--follow` (41 distinct commits by `git blame -s`), `build.py` 7 (5), `crosswalk.md` 44 (16), `crosswalk.ttl` 49 (41),
`sources.md` 17 (10). They are one more than before the move for the glossary and `sources.md` (the move itself) and two more for the three crosswalk files that U3 then edited for
the old folder's path and the words 'the glossary draft' (`wp21-u3b-driver.txt` section 4 prints the counts before and after).

**(d) Every tracked file outside the history set that named an old path names the new one.** The search of the scope, run at this head, and every hit classified:

```text
$ git grep -n -E 'glossary-draft|mission-2/crosswalk' -- . ':!work-packages' ':!MISSION-2*.md' ':!MISSION-3.md' | cut -c1-150
notes/mission-3/documentation-scope.md:350:The package's last unit, after WP20's acceptance, moved the approved glossary to `docs/vocabulary/glossary.
tests/scripts/test_documentation_scope.py:987:OLD_GLOSSARY = "notes/mission-2/glossary-draft.md"
tests/scripts/test_documentation_scope.py:988:OLD_CROSSWALK = "notes/mission-2/crosswalk"
tests/scripts/test_documentation_scope.py:989:OLD_NAMES = ("glossary-draft", "mission-2/crosswalk")  # the two names of R-6's search
tests/scripts/test_documentation_scope.py:1066:    "old", ["glossary-draft", "mission-2/crosswalk"]
$ the same, the files with their counts
notes/mission-3/documentation-scope.md:1
tests/scripts/test_documentation_scope.py:4
$ the other spellings: git grep -n -i -E 'glossary draft|draft glossary|glossary_draft' -- . ':!work-packages' ':!MISSION-2*.md' ':!MISSION-3.md' | cut -c1-110
notes/mission-3/documentation-scope.md:350:The package's last unit, after WP20's acceptance, moved the approve
$ git grep -n -E 'glossary-draft|mission-2/crosswalk' -- MISSION-3.md | cut -c1-120   (the history set: MISSION-3.md, approved, not edited)
MISSION-3.md:9:| **Inputs** | The approved glossary (`notes/mission-2/glossary-draft.md`), its crosswalk and game profil
```

| Hit | Class |
|---|---|
| `notes/mission-3/documentation-scope.md:350` (section 9, the record of the move) | allowed by the ACE's call C4 (a): the record names the old paths as what moved (`decisions:14`) |
| `tests/scripts/test_documentation_scope.py:987`, `:988`, `:989`, `:1066` | allowed by C4 (a): the test's data constants (`OLD_GLOSSARY`, `OLD_CROSSWALK`, `OLD_NAMES`, and the parametrised plant) |
| the two pointers | allowed by C4 (a); they do not appear as hits because their text names the new paths (they are the files at the old paths, listed under (a)) |
| `MISSION-3.md:9` | in the history set (`MISSION-3.md`, approved, not owned: its path resolves through the pointer, as the scope's blast radius says); not a hit of the search above, which excludes it, and printed in its last block |

No other file is a hit, so every live reader (`.claude/agents/pm.md`, `AGENTS.md`, `notes/directions/README.md`, `notes/directions/glossary-complex-example.md`, `pyproject.toml`'s comment,
`scripts/check.sh`'s crosswalk step, the two contracts pointer lines, `tests/scripts/glossary_gaps.py`, `tests/scripts/test_rename_list.py` and the moved crosswalk files) names the new
paths; the 12 live files and 16 citations are U3's count (`progress:7`, `wp21-u3b-driver.txt` section 1). The test that holds this is `test_no_file_outside_the_records_of_history_names_an_old_path`
(`test:1061`, over `git ls-files`), with its plant `test_a_file_that_names_an_old_path_is_found` (2 cases, one per old name of R-6's search: a file outside the history set that names the old path is
listed; the same text in `work-packages/`, `MISSION-2.md` and a root `MISSION-3.md` is not). The history set that cites an old path today is 50 files (the first block of the next listing); they are
not edited.

```text
$ git grep -l -E 'glossary-draft|mission-2/crosswalk' -- work-packages 'MISSION-2*.md' MISSION-3.md | wc -l   (the history set's files that cite an old path)
50
$ uv run --frozen python docs/vocabulary/crosswalk/build.py --check
(exit 0)
$ uv run --frozen pytest -q -p no:cacheprovider tests/scripts/test_pruning_list.py
........................                                                 [100%]
24 passed in 21.35s
$ sed -n 72p work-packages/WP18-pruning-list.md | cut -c1-330   (the pruning list's row for the four crosswalk paths)
| The crosswalk (moved to `docs/vocabulary/crosswalk/` by the documentation site's scope) | `notes/mission-2/crosswalk/build.py`; `notes/mission-2/crosswalk/crosswalk.md`; `notes/mission-2/crosswalk/crosswalk.ttl`; `notes/mission-2/crosswalk/sources.md` | 4 | 864 | `f3d639694f86f7b33771071ab65c948d36761987` | move: the documenta
$ git ls-files docs
docs/images/abstraction-levels.svg
docs/images/action-arena.svg
docs/images/dependency-structure.svg
docs/vocabulary/crosswalk/build.py
docs/vocabulary/crosswalk/crosswalk.md
docs/vocabulary/crosswalk/crosswalk.ttl
docs/vocabulary/crosswalk/sources.md
docs/vocabulary/glossary.md
$ git ls-files notes/mission-2/crosswalk notes/mission-2/glossary-draft.md
notes/mission-2/crosswalk/README.md
notes/mission-2/glossary-draft.md
```

**(e) No path created under `docs/` is a deleted row of the pruning list.** `tests/scripts/test_pruning_list.py` passes (24 tests, above: its `test_every_row_is_true` reads each row's paths as
gone from the tree; `test_every_deletion_since_p_falls_under_a_row` reads every deletion since the pre-pruning commit as a row); the one row added by U3 names the four crosswalk paths that left
`notes/mission-2/crosswalk/` (4 files, 864 lines; `WP18-pruning-list.md:72`); the destinations avoid `docs/reference/` and `docs/glossary/`, which the list keeps deleted.

**(f) The vocabulary check and the crosswalk's `--check`.** The crosswalk build's `--check` exits 0 (above). The vocabulary check's allow table takes the moved files if its scan reaches `docs/`; it does not:
its roots are `spec/` and `tests/` (`scripts/check_vocabulary.py:309`), and no row of the allow table names a moved file:

```text
$ git grep -n -E 'crosswalk|glossary' -- scripts/vocabulary-allow.txt | grep -v '^[^:]*:[0-9]*:#'   (an allow row that names a moved file)
scripts/vocabulary-allow.txt:18:spec/functional/base.py|step|1|kept sense: the AICC lifecycle step, a glossary sense the position carries
(exit 0; 1 means none)
$ grep -n -E 'SCANNED =|default .spec/. and' scripts/check_vocabulary.py
309:SCANNED = ("spec", "tests")
643:    ap.add_argument("--roots", type=Path, nargs="+", default=None, help="default: spec/ and tests/")
$ git ls-files 'docs/*.py' 'docs/**/*.py'   (Python files under docs/, outside the roots of the identifier check)
docs/vocabulary/crosswalk/build.py
```

(The one hit of the first command is the word 'glossary' in a reason text, not a path.) `scripts/check.sh --checks`, which runs the lint, format, lock, attribution, crosswalk, vocabulary and
identifiers steps (`build.py` enters ruff's scope at the move and passes):

```text
$ scripts/check.sh --checks
==> lint
All checks passed!
==> format
227 files already formatted
==> lock
Resolved 18 packages in 18ms
==> attribution
==> crosswalk (docs/vocabulary/crosswalk/build.py)
==> vocabulary (scripts/check_vocabulary.py)
vocabulary: no files to scan in <worktree>/src/byoo
imports: no files to scan in <worktree>/src/byoo
==> identifiers (scripts/check_vocabulary.py --identifiers)
identifiers: no retired name in <worktree>/spec, <worktree>/tests (23 terms, 36 allowed hits)
check passed
(exit 0)
```

`scripts/check.sh --full` is under 'Held at acceptance'.

## R-7: the record's prose uses the glossary's words, no retired sense, no name of section 9, and says where the first mission's sources are read

Proof, in three parts: what was done at the units, what the repository's own checks do and do not reach, and the plain statement that the record must make.

**(a) The units' vocabulary passes.** U2 ended with a pass over the whole record's vocabulary by sense; its report is not in the repository, and the PM's line says what it found: 'the whole record's
vocabulary pass by sense: one retired-sense use, "seat views", fixed' and 'U2 PASS with five small defects, fixed' (`progress:19`). U0's and U1's fresh reviews are recorded at `progress:26` and `progress:19`;
the ACE's rule for the concept names (the closing plan's names kept as kept rows of the vocabulary search) is `decisions:11`. U3's fresh review (bounded to R-6 and D-3) found one paragraph of the record, the older words of the
front door and the figures, wrong or incomplete, and the paragraph is now a search (`progress:7`; below).

**(b) The repository's own vocabulary check does not read the record.** `scripts/check_vocabulary.py` reads, by default, the identifiers of `.py` and `.yaml` files under `spec/` and `tests/`
(`scripts/check_vocabulary.py:309`: `SCANNED = ("spec", "tests")`), and its word scan reads `src/byoo`, which does not exist; the identifiers step of `scripts/check.sh --checks` above says
`no retired name in spec, tests (23 terms, 36 allowed hits)` and the vocabulary step says `no files to scan`. The record (`notes/mission-3/documentation-scope.md`) is Markdown under `notes/`, so no step of
`scripts/check.sh` reads its prose; the test of the record (`tests/scripts/test_documentation_scope.py`) is under `tests/`, so its identifiers are read, and its strings are not. The fresh review by sense is
therefore the only reader of the record's words, as the scope's R-7 says ('Checked by: a fresh vocabulary review of the record by sense').

**(c) The one-line search for the three words, classified.** At this head:

```text
$ git grep -n -i -w -E 'operator|socket|instance' -- notes/mission-3/documentation-scope.md
notes/mission-3/documentation-scope.md:14:- `notes/mission-2/audits/docs.md`, Mission 2's survey of the documentation an
notes/mission-3/documentation-scope.md:18:- The first mission's engine and documentation are not in the tree; the docume
notes/mission-3/documentation-scope.md:33:extra = "operator instance class ontology polic(?:y|ies) oracle logging socket
notes/mission-3/documentation-scope.md:44:- **The retired sense** (every other hit; the glossary's word in brackets). 'c
notes/mission-3/documentation-scope.md:223:Each of the closing plan's 18 concepts (`work-packages/MISSION-2-closing-plan
notes/mission-3/documentation-scope.md:228:| C2 The chip-and-socket picture | closing plan section 1 | The slots, the ho
notes/mission-3/documentation-scope.md:390:**Q9. Which content of Mission 2's survey and the first mission's guides is r
--- with -o (the matching words, with line numbers)
notes/mission-3/documentation-scope.md:14:operator
notes/mission-3/documentation-scope.md:18:operator
notes/mission-3/documentation-scope.md:33:operator
notes/mission-3/documentation-scope.md:33:instance
notes/mission-3/documentation-scope.md:33:socket
notes/mission-3/documentation-scope.md:44:instance
notes/mission-3/documentation-scope.md:44:instances
notes/mission-3/documentation-scope.md:44:operator
notes/mission-3/documentation-scope.md:44:operators
notes/mission-3/documentation-scope.md:223:socket
notes/mission-3/documentation-scope.md:228:socket
notes/mission-3/documentation-scope.md:390:operator
notes/mission-3/documentation-scope.md:390:operator
```

| Line | The word | Class |
|---|---|---|
| `record:14` | `operator` | in quotation: the survey's word, named as the older word whose sense is today's player |
| `record:18` | `operator` | a file name: `docs/guide/operator.md`, a path of the first mission's documentation read at `f2d8fcec` |
| `record:33` | `operator`, `instance`, `socket` | the words of the search script's pattern, which the paragraph says finds them (data of the search) |
| `record:44` | `instance(s)`, `operator(s)` | in quotation, in the list of the search's hits by sense: the words as found in `README.md` and the figures, each with the glossary's word in brackets |
| `record:223` | `socket` | named as a retired word in a list of retired words (socket, policy, command, model) |
| `record:228` | `socket` | the closing plan's name for concept 2, 'The chip-and-socket picture': quoted as its name so that the check can compare it (`decisions:11`, judgement (a)) |
| `record:390` | `operator` (twice) | in quotation, Q9: the survey's and the first mission's older sense of the word, named to explain why copied passages are not reused |

No line uses the word in its retired sense of its own. The audiences are named designers, players, governance and the custodian (`record:50` to `record:56`).

**(d) The statement of where the first mission's sources are read.** `record:18`: 'The first mission's engine and documentation are not in the tree; the documentation is read at `f2d8fcec`, the last commit before the pruning, as `work-packages/WP18-pruning-list.md` says, and the engine at `b19acf7a` (the M5 merge).' It also says what each file read at `f2d8fcec` gave (shapes and nothing else) and that no text was copied back. Both commits exist (`git cat-file -t` gives `commit` for each; `f2d8fcec` is the pruning list's `P`, `WP18-pruning-list.md:22`, and `b19acf7a` its M5 merge, `:21`), and every first-mission path the record cites at `f2d8fcec` (the eight pages and scripts of `docs/` and the three test files of `packages/scat-tools/tests/docs/`) exists there and not in the tree:

```text
$ for p in docs/guide/README.md docs/guide/author.md docs/guide/user.md docs/guide/operator.md docs/reference/generate.py docs/reference/README.md docs/release/runbook.md docs/mechanics/shapes.md packages/scat-tools/tests/docs/docs_runner.py packages/scat-tools/tests/docs/test_docs.py packages/scat-tools/tests/docs/conftest.py; do git cat-file -e f2d8fcec:$p && echo "exists at f2d8fcec"; done | sort | uniq -c
  11 exists at f2d8fcec
$ git ls-files src packages docs/guide docs/reference docs/release docs/mechanics | wc -l
       0
$ git cat-file -t b19acf7a; git cat-file -t f2d8fcec
commit
commit
```

**(e) The 'older words' search of record section 1 (`record:20` to `record:46`) is true at this head.** The script of the record (lines 23 to 38, extracted and run with `python3`) prints 103 hits, the number the record
states (`record:41`): README.md 32, `abstraction-levels.svg` 25, `action-arena.svg` 16, `dependency-structure.svg` 30. The record's lists of lines by sense (`record:43` and `record:44`) were read against the
hits grouped by word and file, and agree: the 'kept or to judge' lines, and each of the retired-sense lists ('class', 'instance', 'operator', 'policy', 'logging', 'domain ontology' and 'process ontology', 'losses', 'tolerances', 'oracle').

### R-7 review

The fresh vocabulary review of the record by sense, made at dev `71732cbc` by a reviewer who did not build or direct the package (read-only, scratch clone with history; it reviewed `notes/mission-3/documentation-scope.md`, `tests/scripts/test_documentation_scope.py` and the two pointers). Verdict: PASS WITH FIXES. The record carries **no retired sense in its own voice** and no unquoted audience word; five stale sentences were found and fixed in a unit of their own (merge `bdc093bc`, `check.sh --full` green in the gate, `ci/WP21-R7` and `dev` CI green).

| Kind of word | Hits in the record and its test | Classification |
|---|---|---|
| Retired in every sense (the 23 terms of `scripts/vocabulary-terms.txt`) | 'step' 13, 'outcome' 6, 'logging' 3, 'loss', 'tolerance', 'pairing', 'permit', 'domain/process ontology' 1 each | 0 in the record's own voice: ordinary English or the script's own word ('check.sh steps'), the kept sense (an outcome of the world), or quotation of an older-words finding of the README and figures (`record:43`, `record:44`); 'event log' is part of a file name |
| Retired in one sense | 'oracle' 19, 'class' 6+2, 'instance' 3, 'surface' 3, 'tier' 3, 'answer' 2, 'query' 1 | kept sense (a hookup; a CSS class; the Python keyword; 'governance surface'; a level), regex data at `record:33`, or quotation; 'instance' only at `record:33` and `record:44` |
| Avoid list of section 8 | 'operator' 7+1, 'socket' 3, 'command' 28+2, 'policy' 10, 'model' 15, 'ontology' 7 | 'operator' only in quotation of the survey (`record:14`, `record:390`), a path (`record:18`), regex data or a data constant (`test:661`); 'socket', 'policy', 'command', 'model': names of the closing plan or regex data, and the one unquoted mention (`record:223`) is now quoted; 'ontology' kept in 'bring your own ontology' |
| No-code-form and picture words | 0 | none |

The audiences are named as designers, players, governance and the custodian wherever the record names them. The statement of where the first mission's sources are read is at `record:18` (engine at `b19acf7a`, documentation at `f2d8fcec`, neither in the tree; both commits exist; `f2d8fcec` is the dev head before the first pruning commit, as `WP18-pruning-list.md` defines it). Every repository path the record names resolves at the head (115 paths), the counts hold (59 pages, 32 in the first release, Q1 to Q14), and the older-words script prints the 103 hits the paragraph states. Five sentences no longer read after the mechanical edits and were fixed: the status line's section numbers (`record:9`), the unquoted names of `record:223`, the generators sentence of section 7 (`record:329`), the identifiers step of `record:333`, and the pruning list's edit in section 9 (`record:350`); two sentences were added to the older-words paragraph ('command' and 'systems' are not search words; README lines 3 and 7 say 'abstract base class').

## R-8: the method

Proof: the four units against git and the PM's records. The units, in merge order:

```text
$ git log --first-parent --merges --format='%h %s' | grep 'WP21'
0159eb8d Merge WP21-U3: the approved glossary and its crosswalk move to docs/vocabulary, the move alone in its own commit
ee8a3d44 Merge WP21-U2: the build checks, the sprint's questions and the vocabulary pass of the record (review fixed, ci/ green)
d6a3dff8 Merge WP21-U1: the concept map, what is generated and the sources that move, with their checks (review fixed, ci/ green)
c37e5b38 Merge WP21-U0: the documentation scope record's audiences, tree, page table and first release, with its checker (review PASS, ci/ green, size accepted)

$ git worktree list
<repos>/byoo             1a29c90f [dev]
<worktrees>/gate     bdc093bc [gate-R7]
<worktree>  71732cbc [WP21-PC]
<worktrees>/WP21-R7  d4613980 [WP21-R7]
$ git branch -a
* WP21-PC
+ WP21-R7
+ dev
+ gate-R7
  main
  remotes/origin/HEAD -> origin/main
  remotes/origin/ci/WP21-R7
  remotes/origin/dev
  remotes/origin/main
  remotes/origin/milestone/m1
  remotes/origin/milestone/m2
  remotes/origin/milestone/m3
  remotes/origin/milestone/m4
  remotes/origin/milestone/m5
$ git branch --merged dev | grep -v -E "^[* +] (dev|main)$"   (merged branches other than dev and main)
* WP21-PC
(exit 0; 1 means none)
$ git branch -r | grep -E "WP21|ci/"
  origin/ci/WP21-R7
(exit 0; 1 means none)
```

| Unit | Merge commit | Hand lines (git numstat against the first parent, added / deleted) | Reviews (progress file) | `ci/<unit>` and `dev` CI | Size |
|---|---|---|---|---|---|
| U0 | `c37e5b38` | `tests/scripts/test_documentation_scope.py` +664 / -0; the record +258 / -0 | two: PASS with defects (wrong sources for ten pages, requirement coverage not tied to pages, six surviving mutations; all fixed), then PASS (`progress:26`) | merge message: 'ci/ green'; `dev` CI at the merge commit: success (seen, below) | 664 lines of test against about 600: accepted by the ACE before the merge (`decisions:10`, at 703 lines: the merged file is 664) |
| U1 | `d6a3dff8` | test +352 / -49; the record +74 / -11 | one: FAIL on small record defects, then fixed (`progress:19`); no second verdict is recorded | merge message: 'ci/ green'; `dev` CI at the merge commit: success (seen) | within about 600: 'needs no acceptance' (`decisions:11`, at about 393 lines) |
| U2 | `ee8a3d44` | test +116 / -0; the record +82 / -10 | one: PASS with five small defects, fixed (`progress:19`), and the record's whole vocabulary pass | merge message: 'ci/ green'; `dev` CI: success (seen) | within about 600 (the ACE's rule asked about 100 added lines: 116) |
| U3 | `0159eb8d` | test +120 / -115; one-line edits in `scripts/check.sh`, `tests/scripts/glossary_gaps.py`, `tests/scripts/test_rename_list.py`; the record +45 / -26; 12 live files of 1 to 3 lines; the five renames; two pointer lines; the pruning row (+2 / -1); the two driver records (548 lines) | one: the move, the links, the readers and the plants passed; one paragraph wrong or incomplete, fixed in a fix round (`progress:7`) | `progress:7`: '`ci/WP21-U3` and dev CI green on `0159eb8d`' (the PM's statement); `dev` CI at the merge commit: success (seen) | within about 600 (`wp21-u3b-driver.txt` section 7: 'well under 600; no split') |

The hand lines are `git diff --numstat <merge>^1 <merge>`, since the builders' own reports of U0 to U2 are not in the repository (U3's are: `wp21-u3-driver.txt`, `wp21-u3b-driver.txt`, which print the red and green runs, the move's proof and the counts).
Red and green runs of U0, U1 and U2 are therefore not at this head to be pasted; the plants in the real record above (`pc_mutations.py`) are run at this head and show that the checks they guard do fail,
and the progress file's record of U0 is 'every check killed by a mutation' (`progress:26`). The test file is 664 lines after U0, 967 after U1, 1,083 after U2 and 1,088 after U3; the record is 258, 321, 393 and 412 lines.

CI, as seen at the time of this run (`gh run list --branch dev`, workflow `CI`; the `ci/<unit>` branches no longer exist, so no run of theirs is claimed here):

```text
$ gh run list --branch dev --limit 300 --json headSha,conclusion,status,createdAt   (the rows whose headSha is a WP21 merge or this check's base)
c37e5b38  U0 merge                       workflow CI  completed  success  created 2026-12-28T08:36:53Z
d6a3dff8  U1 merge                       workflow CI  completed  success  created 2026-12-28T09:07:53Z
ee8a3d44  U2 merge                       workflow CI  completed  success  created 2026-12-28T09:24:46Z
0159eb8d  U3 merge                       workflow CI  completed  success  created 2026-12-29T21:05:07Z
71732cbc  this check's base (records)    workflow CI  completed  success  created 2026-12-29T21:08:14Z
```

(At the time of the run `dev` had one newer commit, `1a29c90f`, a one-line change to the driver log, whose CI run was in progress.)

**No merged worktree or unit branch left.** The four units' branches and their `ci/` branches are gone (the listing above: no `WP21-U*` branch, local or remote, and no worktree of a unit). What is present
is this check's own branch and worktree (`WP21-PC`, which the listing shows as merged into `dev` only because it has no commit of its own yet) and the R-7 review's (`WP21-R7`, `gate-R7`, `ci/WP21-R7`), which are in flight and not units of the package.

**No package or unit id in added source lines.** The search of WP20's method (`WP20-package-check.md`, R-8; its pattern, with `U[0-9]` added) over the lines each merge adds under `spec/`, `tests/` and `scripts/`:

```text
== c37e5b38 (Merge WP21-U0: the docum): files with added lines under spec tests scripts
   +664 -0 tests/scripts/test_documentation_scope.py
   added lines: 664
   added lines holding an id pattern: 28
     +    "D-9": ((API, GLOSSARY, CROSSWALK), ()),
     +    "R-11": (("The examples gallery and the table of their games",), TURNS),
     +    "R-14": ((API,), ("Tutorial 1: your first game", GAMES[0])),
     +    "R-21": (GAMES, ()),
     +        ("R-21", "Home", f"R-21: the coverage row does not name '{GAMES[1]}'"),
     +        ("D-9", "Home", f"D-9: the coverage row does not name '{API}'"),
     +        ("R-11", API, "R-11: the coverage row names none of"),
     +        ("R-14", GAMES[0], f"R-14: the coverage row does not name '{API}'"),
     +    ["D-9", "the generated reference", "API; Home"],
     +    ["R-11", "a served example", "Take a turn; Deploy it"],
     +    ["R-14", "a strict build, tested guides", "API; Learn it"],
     +    ["R-21", "a guide for each game", "Learn it; Slots"],
     +    "D-9": (("API", "Home"), ()),
     +    "R-11": (("Take a turn",), ("Deploy it", "Later page")),
     +    "R-14": (("API",), ("Learn it", "Slots")),
     +    "R-21": (("Learn it", "Slots"), ()),
     +        for gone in ("D-9", "R-11", "R-14", "R-21")
     +        (swap("R-21", ""), "R-21: its coverage row names no page"),
     +        (swap("R-11", "Take a turn; Nowhere"), "R-11: 'Nowhere' is not a row"),
     +        (swap("R-21", "Later page"), "R-21: 'Later page' is not a first-release page"),
     +        ([*COVERAGE_ROWS, COVERAGE_ROWS[0]], "D-9: the coverage table lists it twice"),
     +        (swap("R-21", "Home"), "R-21: the coverage row does not name 'Learn it'"),
     +        (swap("D-9", "Home"), "D-9: the coverage row does not name 'API'"),
     +        (swap("R-11", "Take a turn; Home"), "R-11: the coverage row names none of Deploy it"),
     +        (swap("R-14", "API"), "R-14: the coverage row names none of Learn it; Slots"),
     +        ([COVERAGE_ROWS[0][:2], *COVERAGE_ROWS[1:]], "coverage row 'D-9': 2 cells, 3 expected"),
     +    required = {**SMALL, "D-9": (("Nowhere page",), ())}
     +    assert "D-9: required page 'Nowhere page' is not a row of the page table" in result
== d6a3dff8 (Merge WP21-U1: the conce): files with added lines under spec tests scripts
   +352 -49 tests/scripts/test_documentation_scope.py
   added lines: 352
   added lines holding an id pattern: 3
     +CARVE = ROOT / "work-packages" / "WP19-carve-list.md"
     +# What the move unit moves, by the scope's D-3: the glossary file and the whole crosswalk folder.
     +    [([r for r in COVERAGE_ROWS if r[0] != "D-9"], "D-9: the coverage table has no row")]
== ee8a3d44 (Merge WP21-U2: the build): files with added lines under spec tests scripts
   +116 -0 tests/scripts/test_documentation_scope.py
   added lines: 116
   added lines holding an id pattern: 0
== 0159eb8d (Merge WP21-U3: the appro): files with added lines under spec tests scripts
   +1 -1 scripts/check.sh
   +1 -1 tests/scripts/glossary_gaps.py
   +120 -115 tests/scripts/test_documentation_scope.py
   +1 -1 tests/scripts/test_rename_list.py
   added lines: 123
   added lines holding an id pattern: 4
     +# --- the move of the approved glossary and its crosswalk (D-3, R-6) ---------------------------------
     +OLD_NAMES = ("glossary-draft", "mission-2/crosswalk")  # the two names of R-6's search
     +    """The history set of R-6: the work packages, the first two missions' documents and the mission's."""
     +)  # R-6's search, one name at a time
== at the head: lines of the files the four units touched under spec tests scripts (grep -c on the files, not git grep)
   tests/scripts/test_documentation_scope.py: lines holding an id pattern: 28
   tests/scripts/glossary_gaps.py: lines holding an id pattern: 2
   tests/scripts/test_rename_list.py: lines holding an id pattern: 36
   of the 28 lines of tests/scripts/test_documentation_scope.py: the path of a record (WP19-carve-list.md): 1; citing R-6 or D-3: 4; the mission requirements D-9, R-11, R-14, R-21: 23
```

Classification. U0's 28 added lines that hold an id pattern are all the mission's requirement ids `D-9`, `R-11`, `R-14` and `R-21` (the keys of the check's `REQUIRED` map, the coverage rows of its fixtures and the
messages it expects): data that the check compares with the record's coverage table. U1's three are a path (`work-packages/WP19-carve-list.md`), a comment citing the scope's `D-3`, and `D-9`
in a fixture. U2 adds none. U3's four are comments and a docstring that cite the package's own `R-6` and `D-3` (`test:982`, `:989`, `:1017`, `:1067`). None is a package or unit id in the sense of the rule (no `WP` number
other than the path of a record, no `U0` to `U3`), but those four cite requirement ids of this package; whether the ACE reads them as inside the rule is his, and the lines are easy to reword. At the head,
`tests/scripts/test_documentation_scope.py` holds 28 lines with the pattern: 1 path of a record, 4 that cite `R-6` or `D-3` and 23 that hold the mission's requirement ids (the last line of the output); the other two files are WP20's.

**Attribution.** No commit of the package carries a `Co-Authored-By` trailer or a 'generated by' line: the 48 commits of the units and every commit whose message names WP21 (`pc_misc.sh`, below) have no match for `co-authored|generated by`, nor for the trailer and AI-attribution patterns of `scripts/check.sh`; the `attribution` step of `scripts/check.sh --checks`
(under R-6) scans `origin/main..HEAD` and every tracked file and printed nothing.

```text
$ bash pc_misc.sh   (the second half: the attribution search over the WP21 commits)
commits: 48
(lines above are matches)
(none above = no match)
$ git rev-list --count origin/dev..origin/main   (commits on main that dev lacks)
0
$ git log --format=%B 00c74d6b^..HEAD | grep -c -i -E "co-authored|generated by"   (the whole range, WP20 included: 693 commits)
6
```

(`main` has no commit that `dev` lacks, so there is nothing to merge back before M6.) The same grep over the whole range `00c74d6b^..HEAD` (693 commits, which includes all of WP20's units) matches 6 lines, all in commit messages of WP20 that say a script
'regenerated' something or that files were 'generated by' a script, in the sense of a tool's output and not of an attribution line; none is in a WP21 commit (the first search above).

## For the chief engineer (M6)

What is his to decide or merge; nothing here was edited by this package.

1. **The merge of `dev` into `main` must be a merge commit, not a squash** (the ACE's direction, `decisions:14`, for the body of the M6 pull request; `record:350`). The move's five renames and the 64, 7, 44, 49 and 17-commit histories of
   the moved files, which `git log --follow` and `git blame` reach, are kept by a merge commit and flattened by a squash. (WP20's units check no longer depends on the merge shape once frozen: `WP20-package-check.md`, M6 item 3; the move's history is the reason.) The check
   of the history is `test:1077` (five cases): it fails when a moved file's follow does not reach its creating commit, and skips only on a clone that does not have the commit.
2. **The questions for phase 6's opening sprint** (`record:352` to `record:412`; 14 questions, each with the options the record sees and a recommendation): Q1 the tools beyond MkDocs, Material and mkdocstrings; Q2 include
   the glossary and the crosswalk in place or copy; **Q3 `exclude_docs` for the crosswalk folder** (exclude `build.py` and `crosswalk.ttl`, publish `crosswalk.md` and `sources.md`; recommendation (a)); Q4 where the generated pages live and whether
   they are committed; Q5 the API reference's reach; Q6 the examples gallery's source and the R-20 table; Q7 how the guides' code runs as tests (for phase 5's sprint as well as phase 6's); Q8 the order of phases 5 and 6; Q9 what is reused from Mission 2's
   survey and the first mission's guides; Q10 versioning; Q11 where the front doors sit; Q12 how pages are named in the checks; Q13 where the strict build and the link check run; Q14 outside links.
3. **The older words of the front door and the figures** (`record:20` to `record:46`): `README.md` and the three figures of `docs/images/` still say 'operators', 'instance', 'class', 'policy', 'logging policy', 'domain ontology', 'process ontology'
   and others, 103 hits at this head. The record gives the search that finds them (a python script of `record:23` to `record:38`, which reads `scripts/vocabulary-terms.txt` and the glossary's words), sorts the hits by sense, and says phase 6 (the figures) and
   phase 7 (the README) rerun it. They are outside this package and WP20's scope; they are inputs, not deferrals. `README.md` line 40 also names the checks of `scripts/check.sh` without the identifiers step.
4. **Left open by the units' reports.** (i) `MISSION-3.md` still cites the glossary at its old path (line 9; it resolves through the pointer) and says `seats.py` at line 158 (WP20's list, item 2): the mission file is his. (ii) The
   history records that cite an old path (50 files) are not edited; `notes/directions/undertext-capture.md:3` keeps 'a class's logging policy' under a banner that says the note predates the terms (U3 Phase A, section 2.1). (iii) `wp21-u3-driver.txt` K6: the
   history check pins five creating commits of public history, which are stable; it skips on a clone that lacks them (CI uses a full fetch). (iv) WP20's own list for the milestone
   (`WP20-package-check.md`, 'For the chief engineer (M6)': the glossary proposals, the `seats.py` line, the squash, the history records naming `contracts/surface.md` and the vocabulary inputs) is separate; its item 5 is carried here
   by item 3 above. (v) No deferral and no open item is recorded by any of the four units (`progress:9`, `progress:15`, `progress:22`, `progress:28`).

## Held at acceptance

What is true of the head at the acceptance, and what lies outside the package's radius, in one place.

**(a) The evidence of the head.** `scripts/check.sh --full` at the document's first commit (the next commit adds the output to this document and changes nothing else):

```text
head: 98668f98a5d8469d29f3120912d33a2d1084dda9 (the document's first commit; git status: clean)
$ scripts/check.sh --full   (started Tue 29 Dec 2026, 16:25, New York; the pytest progress lines are left out; the script ended on its own 'check passed' line, which it prints only when every step passed)
==> tests
============================= test session starts ==============================
platform darwin -- Python 3.12.12, pytest-9.2.0, pluggy-1.7.0
rootdir: <worktree>
configfile: pyproject.toml
testpaths: tests
collected 2999 items
R-13: 52 tested, 0 planned (0 tests to write), 2 by inspection; planned and ready to flip: none
============ 2989 passed, 4 skipped, 6 xfailed in 255.15s (0:04:15) ============
==> lint
All checks passed!
==> format
228 files already formatted
==> lock
Resolved 18 packages in 5ms
==> attribution
==> crosswalk (docs/vocabulary/crosswalk/build.py)
==> vocabulary (scripts/check_vocabulary.py)
vocabulary: no files to scan in <worktree>/src/byoo
imports: no files to scan in <worktree>/src/byoo
==> identifiers (scripts/check_vocabulary.py --identifiers)
identifiers: no retired name in <worktree>/spec, <worktree>/tests (23 terms, 36 allowed hits)
check passed
```

CI on the merged `dev` head: the runs seen are in R-8 above (the four merges and the base of this check, all `success`); the CI run of this document's commits is the PM's to state at the merge.

**(b) The marker and open-item search.**

```text
$ git grep -n -i -E 'TODO|FIXME|XXX|TBD|\(U[0-3]\)|placeholder|not yet written|RENAME IN PROGRESS' -- notes/mission-3/documentation-scope.md tests/scripts/test_documentation_scope.py docs notes/mission-2/crosswalk notes/mission-2/glossary-draft.md scripts/check.sh
(exit 1; 1 means no hit)
$ git grep -n 'RENAME IN PROGRESS' -- . ':!work-packages'
(exit 1; 1 means no hit)
$ git grep -n -i -E 'open item|unresolved|none open' -- work-packages/WP21-scope-of-work.md work-packages/WP21-decisions.md work-packages/WP21-progress.md | cut -c1-130
work-packages/WP21-progress.md:9:- **Rework / blockers / deferrals:** none open.
work-packages/WP21-progress.md:15:- **Rework / blockers / deferrals:** none open.
work-packages/WP21-scope-of-work.md:75:Good enough is met, **no open item remains unresolved**, and the ACE has accepted the work 
```

No marker is left in the record, its test, the moved files or `scripts/check.sh`; the only 'open' words in the package's records are 'none open' and the definition of done. The scope's Status cell still reads
DRAFT, as WP19's and WP20's do after their approval: the approval is the row of `decisions:8`.

**(c) Outside the package's radius (not edited here).**

- `README.md` and the three figures (item 3 above), and `README.md` line 40.
- `MISSION-3.md` lines 9 and 158 (item 4(i)).
- The 50 records of the history set that cite an old path, and `notes/directions/undertext-capture.md:3`.
- WP20's open items (its list for the chief engineer: the glossary proposals, the slot checker's two edges, the architecture records' status lines).
- The builders' reports of U0, U1 and U2 are not in the repository: their red and green runs cannot be re-read (R-8).

**(d) Found false or stale in the records while writing this check.** Items 1 (the ACE's ruling of the 15:49 round had no row in `WP21-decisions.md`; the ACE recorded it late at `decisions:15`, and the progress line cites it), 2, 4 (wording) and item 3 (the identifiers step in the record) were fixed by the PM after this check was written; items 5 and 6 are true at their dates and stay. The list as found:

1. `WP21-progress.md:7` says U3's paragraph 'is now a command that finds them ... as the ACE ruled', and `wp21-u3b-driver.txt` section 9 is headed 'the PM's review and the ACE's ruling' (Tue 29 Dec, 15:49): `WP21-decisions.md` has no row for that
   ruling (its last row is Tue 29 Dec, 09:20), though `AGENTS.md` ('Where state lives') puts calls and approvals in the decisions files. The call stands in the progress file and the driver record only.
2. `WP21-progress.md:7` says 'WP20's frozen checks read the old paths at the frozen commit and needed no edit'; the frozen checks did not, but two WP20 test files that read the glossary's live path each took a one-line edit
   in the U3 merge (`tests/scripts/test_rename_list.py` and `tests/scripts/glossary_gaps.py`: the merge's numstat above, and `wp21-u3b-driver.txt` section 2). They are within the move's blast radius ('whatever WP20 adds'), so this is wording, not scope.
3. `notes/mission-3/documentation-scope.md:333` lists the steps of `scripts/check.sh` as 'the tests, then the lint, format, lock, attribution, crosswalk and vocabulary steps'; the script also runs an `identifiers` step
   (`scripts/check.sh:90`), which WP20 added and which `scripts/check.sh:7` names in the `--checks` tier. The record's own line 46 says `README.md` line 40 makes the same omission. It does not change a requirement (R-5 is stated from `--checks` and
   CI's jobs), but it is a stale statement in a record that tells phase 6 what the checks are.
4. `WP21-progress.md:19` says the test file 'is 1,000 lines'; it was 1,083 lines at U2's merge (and is 1,088 now). `WP21-progress.md:26` says the ACE accepted 'the test file's size (664 lines)' where `WP21-decisions.md:10` records the
   acceptance at 703 lines; 664 is the merged size, and both are within the acceptance.
5. `WP21-scope-of-work.md:88` and `:99` give the counts of history records that cite the old paths at the time of drafting (13 files; the glossary draft 10 times): the history set that cites them is 50 files at this head, since the
   later records (WP20's, WP21's own) cite them too. A count of the scope's drafting, not a defect of the move.
6. `WP21-progress.md:20` (a line of Mon 28 Dec) says `git ls-files docs` is the three figures; since U3 it is the figures and the vocabulary folder (R-5 and R-6 above). A dated entry, true when written.
