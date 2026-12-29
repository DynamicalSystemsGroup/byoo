# WP21: the package check (R-1 to R-8)

What proves each requirement of `WP21-scope-of-work.md`, and the output of the run that shows it. Written by the package check's builder for the ACE's reading at
acceptance; the acceptance record is the ACE's. The check was first written at `71732cbc` and is refreshed here at the merges of the two records-fix units: the base is **`dev` at
`fb5dceab`** (the merge of WP21-R8), and every command below was run at `ddc2d3ed512e32b13e838d0e429de7fc41593c71`, which is `fb5dceab` plus three files (this document, its driver record
`work-packages/briefs/wp21-pc-driver.txt` and the PM's wording fix in `work-packages/WP21-progress.md`) on a clean tree, on Tue 29 Dec 2026 from 17:10 (New York; times from `TZ=America/New_York date`). `origin/dev` was merged into this branch afterwards (`24812d41` and `8eb70c32`: a row of `WP21-decisions.md`, the ACE's of 17:14, and the driver log) and changes no output below; the citations `decisions:16` and the lines of those two files are of that merge.
The files this check adds or edits change nothing under `spec/`, `tests/`, `scripts/`, `docs/` or `notes/`, so the output of a command at the document's own commits is the same.
`scripts/check.sh --full` was run on a clean tree at this document's last content commit (below, 'Held at acceptance'; the commit after it adds only the output).
The scripts that produced the pasted output, and a replay note, are in the driver record; `<worktree>` stands for the checkout's path.

The package has six units, all merged to `dev` by merge commits: U0 `c37e5b38`, U1 `d6a3dff8`, U2 `ee8a3d44` and U3 `0159eb8d`, then the two records-fix units that followed the vocabulary
review and the whole-package review, R7 `bdc093bc` and R8 `fb5dceab` (R-8). Its two deliverables that carry
code are the record's check, `tests/scripts/test_documentation_scope.py` (D-2; 1,227 lines; 89 tests), and the move (D-3); the record, `notes/mission-3/documentation-scope.md`
(D-1), is 428 lines. In what follows `record:N` is a line of the record and `test:N` a line of the check, both at this head; `progress:N` and `decisions:N` are lines of `WP21-progress.md` and
`WP21-decisions.md` at this head (the PM's and the ACE's files, which grow). The citations were remapped from the lines of the first writing (`71732cbc`) by the hunks of
`git diff -U0 71732cbc HEAD` (`remap.py` of the driver record), and every one was then read, 31 of them listed against the file (section 3 of the driver record lists them).

The check's whole run at this head, for the reader who wants the 89 ids at once:

```text
$ uv run --frozen pytest tests/scripts/test_documentation_scope.py -q -p no:cacheprovider
........................................................................ [ 80%]
.................                                                        [100%]
89 passed in 0.96s
```

The counts that the check computes, and the plants of the fault tables, come from two scripts of the driver record: `pc_counts.py` imports the check and prints what its functions
read from the record (the page counts, the coverage, the concept map, the generated table, the build checks, the questions), and `pc_mutations.py` plants one fault at a time in the
real record's text, in memory, and prints what the check says. Each requirement below says which of its tests reports which plant (a fault test plants the fault on a small
record and passes only when the check reports it) (`FILES`, `GOOD`, `COVERAGE_ROWS`, `MAP_GOOD`, `reading_rows` and the like, `test:637` to `test:1118`), and the plants in the real record are a second line of proof.

## R-1: every page has an audience, a quadrant, a source, a generated flag and a phase; each audience has a how-to or tutorial and an explanation page

Proof: the record's page table (`record:147` to `record:219`: 59 rows, the columns `Page | Audience | Quadrant | Fed by | Generated | Written in | First release`) read by
`problems()` (`test:411`), which runs `cell_problems` (`test:192`: audience, quadrant, written in and first release each from its set), `fed_problems` (`test:220`: each source a
backticked path that exists inside the repository, or `phase N` with N from 1 to 6), `generated_problems` (`test:241`), `duplicate_problems`, `audience_problems` (`test:272`:
each of the four audiences, not counting `all`, has a tutorial or how-to page and an explanation page, in the table and again in the first release), and the tree, release and reading-order
checks (`reading_problems`, under R-2). The test that runs it on the real record is `test_the_record_passes_every_check` (`test:583`), which is also not vacuous: the table has pages, generated pages and first-release pages.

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
====================== 27 passed, 62 deselected in 0.13s =======================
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

The fault tests (each plants the fault named on the small record and passes only when the check reports it, with the message shown; the small record is clean before the plant, `test_the_small_record_is_clean`, `test:738`):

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
    problems: 2; first: Home: audience 'operator' is not one of designer, player, governance, custodian, all
[R-1] plant: a Fed by path that does not exist (Tutorial 1's first source renamed)
    problems: 1; first: Tutorial 1: your first game: fed by path 'spec/logical/examples/gone.py' does not exist
[R-1] plant: governance's only explanation page set to reference
    problems: 2; first: governance has no explanation page
```

(The R-2 to R-5 plants are under their requirements; each plant's output is the line under it.)

## R-2: the first release is a marked subset that covers D-9, R-11, R-14 and R-21

Proof: the record's list (`record:260` to `record:291`: the 32 pages marked `yes`) and its coverage table (`record:295` to `record:300`), read by `coverage_problems` (`test:285`)
against the `REQUIRED` map (`test:48` to `test:62`), which says what each mission requirement needs: for D-9 all of the API, glossary and crosswalk pages; for R-11 the examples
gallery and at least one of the two pages on taking a turn; for R-14 the API page and at least one of Tutorial 1 and the first preconfigured game's guide; for R-21 all three
guides. The check fails on a requirement with no row or no page, a page the table lacks, a page not marked `yes`, a row that omits a required page, and a list that differs from the
marked rows (`release_list_problems`, `test:348`), and, since the record's review, on a reading-order table that does not list, for each audience, exactly its first-release pages once each in the order tutorials, how-tos, explanations, reference (`reading_problems`, `test:357`). The `REQUIRED` map is the check's own: its expected values come from the scope's R-2 and the mission, not from the record.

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
$ uv run --frozen pytest -v -p no:cacheprovider tests/scripts/test_documentation_scope.py -k 'the_record_passes_every_check or reading_order_table or the_real_record_fails_when or coverage_table_that_misses or required_page_the_table_lacks or coverage_table_with_other_columns or release_list_that_differs or missing_page_table_or_first_release or audience_without'
test_the_record_passes_every_check PASSED [  3%]
test_the_real_record_fails_when_a_requirement_row_names_other_pages[R-11-Reference: the API-R-11: the coverage row names none of] PASSED [  7%]
test_an_audience_without_a_how_to_or_an_explanation_is_found_where_it_lacks_it[3-audience-all-player has no tutorial or how-to page-True] PASSED [ 11%]
test_an_audience_without_a_how_to_or_an_explanation_is_found_where_it_lacks_it[6-first release-later-governance has no explanation page-False] PASSED [ 15%]
test_a_coverage_table_that_misses_a_requirement_or_its_pages_is_found[coverage0-D-9: the coverage table has no row] PASSED [ 19%]
test_a_coverage_table_that_misses_a_requirement_or_its_pages_is_found[coverage1-R-21: its coverage row names no page] PASSED [ 23%]
test_a_coverage_table_that_misses_a_requirement_or_its_pages_is_found[coverage2-R-11: 'Nowhere' is not a row] PASSED [ 26%]
test_a_coverage_table_that_misses_a_requirement_or_its_pages_is_found[coverage3-R-21: 'Later page' is not a first-release page] PASSED [ 30%]
test_a_coverage_table_that_misses_a_requirement_or_its_pages_is_found[coverage4-D-9: the coverage table lists it twice] PASSED [ 34%]
test_a_coverage_table_that_misses_a_requirement_or_its_pages_is_found[coverage5-D-9: the coverage row does not name 'API'] PASSED [ 38%]
test_a_coverage_table_that_misses_a_requirement_or_its_pages_is_found[coverage6-R-14: the coverage row names none of Learn it; Slots] PASSED [ 42%]
test_a_coverage_table_that_misses_a_requirement_or_its_pages_is_found[coverage7-coverage row 'D-9': 2 cells, 3 expected] PASSED [ 46%]
test_a_required_page_the_table_lacks_is_found PASSED [ 50%]
test_a_coverage_table_with_other_columns_is_found PASSED [ 53%]
test_a_release_list_that_differs_from_the_marked_rows_is_found PASSED [ 57%]
test_a_missing_page_table_or_first_release_section_is_found[## 4. The page table-missing section: the page table-1] PASSED [ 61%]
test_a_missing_page_table_or_first_release_section_is_found[## 6. The first release-missing section: the first release-2] PASSED [ 65%]
test_a_reading_order_table_that_differs_from_the_first_release_rows_is_found[reading0-leaves out 'Facilities'] PASSED [ 69%]
test_a_reading_order_table_that_differs_from_the_first_release_rows_is_found[reading1-'Later page' is not a first-release page] PASSED [ 73%]
test_a_reading_order_table_that_differs_from_the_first_release_rows_is_found[reading2-'Invented' is not a row of the page table] PASSED [ 76%]
test_a_reading_order_table_that_differs_from_the_first_release_rows_is_found[reading3-'Goals' is listed under custodian, but the page table gives governance] PASSED [ 80%]
test_a_reading_order_table_that_differs_from_the_first_release_rows_is_found[reading4-no row for audience 'all'] PASSED [ 84%]
test_a_reading_order_table_that_differs_from_the_first_release_rows_is_found[reading5-'Learn it' is listed twice] PASSED [ 88%]
test_a_reading_order_table_that_differs_from_the_first_release_rows_is_found[reading6-designer: the reading-order table lists it twice] PASSED [ 92%]
test_a_reading_order_table_that_differs_from_the_first_release_rows_is_found[reading7-are out of reading order] PASSED [ 96%]
test_a_missing_reading_order_table_or_other_columns_are_found PASSED [100%]
====================== 26 passed, 63 deselected in 0.10s =======================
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

**What makes the 32.** The record no longer calls the first release 'the smallest set'. Its section 6 says that 17 of the 32 pages are what the requirements and the audiences' minimum need (the 12 pages of
the coverage table and 5 that give each audience a tutorial or how-to page and an explanation page) and that the other 15 are additions, in four numbered calls that are the record's own and are open to the
sprint (the paragraph is `record:302`; the calls are `record:304` to `record:307`, each with its page count: 4, 5, 2, and 'Four pages'). `pc_release.py` computes the arithmetic from the record and the check's
readers: the distinct pages of the coverage table, the pages each call names (each a row of the page table marked `yes`, and the count the record states for it), their overlap with the coverage table (none), and
what is left of the 32 (the 5 of the minimum, which are the five pages the record names in the same sentence). The names of the calls' pages are written in the script from the record's prose; the script
checks that each is a first-release row and that the counts agree with the record's, so a call that gained or lost a page would print `False`.

```text
first-release pages (rows marked yes): 32 of 59
pages of the coverage table (distinct): 12; all first-release: True
the four calls state, in the record, pages (call 4 in words, 'Four pages'): [4, 5, 2, 4]
  call 1: 4 pages named here; not first-release rows: []; stated count matches: True
  call 2: 5 pages named here; not first-release rows: []; stated count matches: True
  call 3: 2 pages named here; not first-release rows: []; stated count matches: True
  call 4: 4 pages named here; not first-release rows: []; stated count matches: True
additions: 15 distinct: 15; overlap with the coverage table's pages: []
first-release pages in neither the coverage table nor a call: 5
    How to read reporting and the common operating picture
    The slots, the hookups and their contracts
    Players, agents, roles and the listing
    Governance and the outer loop
    The facilities: what the custodian provides
minimum = coverage pages 12 + these 5 = 17; additions 15; total 32
the 5 of the minimum, by audience and quadrant: [('custodian', 'explanation'), ('designer', 'explanation'), ('governance', 'explanation'), ('governance', 'how-to'), ('player', 'explanation')]
reading-order tables in section 6: 1; rows: 5; problems: []
  designer   13 pages; quadrants in order: ['tutorial', 'how-to', 'how-to', 'how-to', 'how-to', 'how-to', 'how-to', 'how-to', 'explanation', 'reference', 'reference', 'reference', 'reference']
  player      6 pages; quadrants in order: ['tutorial', 'how-to', 'how-to', 'how-to', 'explanation', 'reference']
  governance  2 pages; quadrants in order: ['how-to', 'explanation']
  custodian   6 pages; quadrants in order: ['how-to', 'how-to', 'explanation', 'reference', 'reference', 'reference']
  all         5 pages; quadrants in order: ['explanation', 'explanation', 'explanation', 'reference', 'reference']
pages in the reading-order table: 32 equal to the first release: True
```

The reading-order table of section 6 (`record:309` to `record:317`: the sentence, then the table) is read by `reading_problems`: it is the table headed `Audience`, with exactly the columns `Audience | Pages in reading order`, and for each of the five audiences exactly
the pages marked `yes` for it, each once, in the order of the quadrants (the script's last lines: 5 rows, 32 pages, the quadrants in order, equal to the first release). It is made from the page table, and the check
compares it with the page table both ways.

```text
$ sed -n '309,317p' notes/mission-3/documentation-scope.md | cut -c1-110   (the reading-order sentence and table, section 6)
The reading order of each audience's first-release pages is this, tutorials first, then how-tos, explanations 

| Audience | Pages in reading order |
|---|---|
| designer | Tutorial 1: your first game; How to fill the world model and the rules; How to hook up sensors, a
| player | Tutorial 4: take your first turn; How to take a turn through MCP; How to take a turn from the comma
| governance | How to read reporting and the common operating picture; Governance and the outer loop |
| custodian | Guide: the template game's CI/CD; How to deploy a game and build its image; The facilities: what
| all | Home; Contexts of use; A game as a live application: CI/CD and CA/CP; Reference: the glossary; Referen
```

The fault tests:

| Test | The plant | The check says |
|---|---|---|
| `test_a_coverage_table_that_misses_a_requirement_or_its_pages_is_found` (8 cases) | the D-9 row deleted; R-21 with no page; R-11 naming a page that is no row; R-21 naming a page marked `later`; D-9 listed twice; D-9 without the API page; R-14 naming neither Tutorial 1 nor the guide; a coverage row of 2 cells | `the coverage table has no row`; `names no page`; `is not a row`; `is not a first-release page`; `lists it twice`; `does not name 'API'`; `names none of`; `2 cells, 3 expected` |
| `test_a_required_page_the_table_lacks_is_found` | a requirement that needs a page the table has not | `required page ... is not a row of the page table` |
| `test_a_coverage_table_with_other_columns_is_found` | the coverage table's header renamed | `the coverage table must have exactly the columns` |
| `test_a_release_list_that_differs_from_the_marked_rows_is_found` | the list gains a `later` page; the list loses a `yes` page | `the first release names 'Later page'`; `the first release leaves out` |
| `test_a_missing_page_table_or_first_release_section_is_found` (first release case) | the first release's heading renamed | `missing section: the first release`, twice (the list and the table) |
| `test_a_reading_order_table_that_differs_from_the_first_release_rows_is_found` (8 cases) | a page missing from an audience's row (the custodian's facilities page); an extra page marked `later`; a name that is no row of the page table; a page listed under the wrong audience (governance's page under custodian); a row for `all` missing; a page listed twice in one row; an audience listed twice; a designer's row in reverse order | `leaves out 'Facilities'`; `'Later page' is not a first-release page`; `'Invented' is not a row of the page table`; `'Goals' is listed under custodian, but the page table gives governance`; `no row for audience 'all'`; `'Learn it' is listed twice`; `designer: the reading-order table lists it twice`; `are out of reading order` |
| `test_a_missing_reading_order_table_or_other_columns_are_found` | the table removed; its second column's header renamed to `Pages` | `no table of the audiences and their pages` (both) |
| `test_an_audience_without_a_how_to_or_an_explanation_is_found_where_it_lacks_it` (the first release case) | as under R-1 | `the first release: governance has no explanation page` |
| `test_the_real_record_fails_when_a_requirement_row_names_other_pages` | the real record's R-11 row rewritten to name only the API page | `R-11: the coverage row names none of` |

The same faults planted in the real record:

```text
$ uv run --frozen python -I pc_mutations.py   (the plants of R-2)
control: the real record, no plant: 0 problems
[R-2] plant: the R-21 coverage row drops Guide B
    problems: 1; first: R-21: the coverage row does not name 'Guide: preconfigured game B'
[R-2] plant: Reference: the glossary marked 'later' (it is a D-9 page)
    problems: 3; first: D-9: 'Reference: the glossary' is not a first-release page
[R-2] plant: the custodian's reading-order row drops 'The facilities: what the custodian provides'
    problems: 1; first: custodian: the reading order leaves out 'The facilities: what the custodian provides'
[R-2] plant: the designer's reading-order row starts with 'Reference: the API' (out of reading order)
    problems: 1; first: designer: the pages are out of reading order (tutorials, how-tos, explanations, reference)
[R-2] plant: the player's reading-order row deleted
    problems: 1; first: the reading-order table has no row for audience 'player'
[R-2] plant: a page listed twice in one row: the governance reading-order row lists 'Governance and the outer loop' twice
    problems: 1; first: governance: 'Governance and the outer loop' is listed twice
[R-2] plant: the reading-order table's header renamed (columns other than the two)
    problems: 1; first: the first release has no table of the audiences and their pages, with exactly the columns audience | pages in reading order
```

## R-3: each of the closing plan's 18 concepts and each of WP19's four hand-off rows is in the concept map with a page or a reason

Proof: the record's section 5 (`record:221` to `record:254`; the table `record:225` to `record:248`) read by `map_problems` (`test:462`) against the two source tables the check
parses itself: the closing plan's section 1 (`plan_names`, `test:445`: the number and the bold name of each row of `work-packages/MISSION-2-closing-plan.md`'s table) and the carve
list's 'Hand-off to the documentation' table (`handoff_names`, `test:455`, in the table's order: concepts 1, 3, 5 and 10). Every concept must be a row with its number and name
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
====================== 12 passed, 77 deselected in 0.16s =======================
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
accountability', words the glossary retires; the record says so at `record:223` (since the vocabulary review it quotes the four words and names the rows C2, C4, C8 and C11 that have them) and the ACE kept them as kept rows (`decisions:11`, flagged judgement (a)). The four hand-off rows map to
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

`test_the_closing_plans_and_the_carve_lists_concepts_are_read_by_number_and_name` (`test:992`) checks the two parsers on small texts; `test_the_concept_map_holds_the_closing_plans_18_concepts_and_the_four_hand_off_rows`
(`test:598`) asserts that the real closing plan yields exactly the numbers 1 to 18 and the real carve list exactly four names, so the check cannot pass by reading nothing.

The same faults planted in the real record:

```text
$ uv run --frozen python -I pc_mutations.py   (the plants of R-3)
control: the real record, no plant: 0 problems
[R-3] plant: concept map row C5 deleted
    problems: 18; first: C5 The custodian's duties: the concept map leaves it out
[R-3] plant: concept map row H3 loses its pages and gives no reason
    problems: 1; first: H3: names no page and gives no reason
```

## R-4: each generated page names its source, its generator and its check; each existing generator exists and keeps its own currency check

Proof: the 18 generated rows of the page table (`record:196`, `:198`, `:202` to `:215`, `:217` and `:218`) and section 7's table (`record:324` to `record:343`), which `generated_table_problems`
(`test:503`) equals to the page table's generated rows both ways: the same source, generator and check cells, and `Exists now` true to the checkout (`exists_now`, `test:494`: `yes` only when
every generator path exists, `no (phase N)` when the generator is still to be written). The path of each existing generator, and of each check file the rows name, exists
(`generated_problems`, above). Each existing generator keeps its own currency check: a `--check` of its own and a test file, both run below.

**What 'generated' means (the record's review of the whole package).** A page is generated when it equals a generator's output, or when it carries a figure that a generator draws: section 4's bullet for the column
says so (`record:153`) and so does section 7's first sentence (`record:322`), which names the two pages of the second kind. The flag did not change what the check requires: each generated row names a generator and a check,
and the check keeps the page, or its figure, current. The two rows, in the page table and in section 7:

```text
$ the two pages that carry a generated figure: their rows of the page table (page, audience, generated, first release) and of section 7 (page, generator, check, exists now)
196:| Players, agents, roles and the listing | player | generator: `tests/support/listing_figures.py`; check: `tests/support/test_support_listing_figures.py` | yes 
198:| Shared goals and potential games | designer | generator: `spec/functional/figures.py`; check: `tests/functional/test_functional_figures.py` | later 
326:| Players, agents, roles and the listing | `tests/support/listing_figures.py` | `tests/support/test_support_listing_figures.py` | yes 
327:| Shared goals and potential games | `spec/functional/figures.py` | `tests/functional/test_functional_figures.py` | yes 
```

The two are written text with a figure: the first page carries the listing figure that `tests/support/listing_figures.py` draws (kept by `--check` and by `tests/support/test_support_listing_figures.py`), the second the functional figures
that `spec/functional/figures.py` draws (kept by `--check` and by `tests/functional/test_functional_figures.py`); the generators and the check files are among those run below. Section 8's currency row reads 'each generated page, or the generated part
of a page' (`record:357`).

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
====================== 13 passed, 76 deselected in 0.08s =======================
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
6 spec/functional/glossary.py
5 spec/logical/glossary.py
5 spec/functional/requirements.py
5 spec/logical/requirements.py
5 spec/logical/figures.py
5 spec/physical/component_map.py
3 docs/vocabulary/crosswalk/build.py
5 spec/physical/trace.py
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
195 passed in <secs>s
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
planted in the real record, with two plants in the pages that carry a generated figure:

```text
$ uv run --frozen python -I pc_mutations.py   (the plants of R-4)
control: the real record, no plant: 0 problems
[R-4] plant: a generated row's generator path is made up (crosswalk build.py)
    problems: 3; first: Reference: the crosswalk: generator path 'docs/vocabulary/crosswalk/make.py' does not exist
[R-4] plant: the listing figure page's check path made up (a page that carries a generated figure)
    problems: 2; first: Players, agents, roles and the listing: check path 'tests/support/test_gone.py' does not exist
[R-4] plant: the listing figure page's generated cell emptied to `-` (the page then claims no generator)
    problems: 1; first: the generated table names 'Players, agents, roles and the listing', which is not a generated row of the page table
[R-4] plant: section 7's 'Exists now' for the crosswalk made 'no'
    problems: 1; first: Reference: the crosswalk: exists now reads 'no', the page table and the repository give 'yes'
```

## R-5: each build check of G5 is stated with where it runs, what it needs and the phase that adds it; none is configured

Proof, the record: section 8's table (`record:351` to `record:360`: eight checks, the five the scope names first), read by `build_problems` (`test:534`): the exact columns, a value in every cell, a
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
======================= 6 passed, 83 deselected in 0.05s =======================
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
control: the real record, no plant: 0 problems
[R-5] plant: the link check row of section 8 deleted
    problems: 2; first: the checks leave out the link check
[R-5] plant: the strict build row's phase made 'phase 7'
    problems: 1; first: The strict build: phase 'phase 7' is not `phase N` with N from 1 to 6
```

The record's section 10 (the 14 questions) is D-1's, not R-5's; its check (`question_problems`, `test:550`: numbered `Q1`.. in turn, each with a `Recommendation:` line, at least eight) is run by
`test_the_build_checks_and_the_questions_pass_on_this_checkout` above and has four fault tests:

```text
$ uv run --frozen pytest -v -p no:cacheprovider tests/scripts/test_documentation_scope.py -k 'questions_that_skip'
test_questions_that_skip_a_number_a_recommendation_or_fall_short_are_found[doc0-missing section] PASSED [ 25%]
test_questions_that_skip_a_number_a_recommendation_or_fall_short_are_found[doc1-not numbered Q1.. consecutively] PASSED [ 50%]
test_questions_that_skip_a_number_a_recommendation_or_fall_short_are_found[doc2-Q2: no recommendation] PASSED [ 75%]
test_questions_that_skip_a_number_a_recommendation_or_fall_short_are_found[doc3-at least 3 questions] PASSED [100%]
======================= 4 passed, 85 deselected in 0.05s =======================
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
`git ls-files docs` is the three figures and the vocabulary (R-6). Where each check can run, as the record states it (`record:349`), is true of the two homes at this head. (The sentence now lists the `identifiers` step with the others, as `scripts/check.sh:90` runs it: the omission this check found when it was first written was fixed at `bdc093bc`.)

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

**(a) The new paths, the three figures and the vocabulary folder.** Tests: `test_the_glossary_and_the_crosswalk_are_at_their_new_paths_and_the_glossarys_link_holds` (`test:1178`: the glossary and the
four crosswalk files are files, and every relative link in the glossary resolves from its new place), `test_the_figures_are_the_only_images_the_documentation_holds` (`test:1226`).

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
====================== 11 passed, 78 deselected in 1.16s =======================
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
[wc -l:        1]
$ cat notes/mission-2/crosswalk/README.md
The crosswalk moved to [docs/vocabulary/crosswalk/](../../../docs/vocabulary/crosswalk/): its Turtle source, its build script, its table and the record of how its sources were checked. Records of history cite this folder.
[wc -l:        1]
$ git log --format="%h %s" --diff-filter=R -M --name-status -1 f3d63969   (the move commit)
f3d63969 WP21-U3: move the approved glossary and its crosswalk to docs/vocabulary/ (renames only)

R100	notes/mission-2/crosswalk/build.py	docs/vocabulary/crosswalk/build.py
R100	notes/mission-2/crosswalk/crosswalk.md	docs/vocabulary/crosswalk/crosswalk.md
R100	notes/mission-2/crosswalk/crosswalk.ttl	docs/vocabulary/crosswalk/crosswalk.ttl
R100	notes/mission-2/crosswalk/sources.md	docs/vocabulary/crosswalk/sources.md
R100	notes/mission-2/glossary-draft.md	docs/vocabulary/glossary.md
$ git show --stat -M --format=%h f3d63969 | tail -8
f3d63969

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

**(b) The pointers.** `test_each_old_path_is_a_pointer_to_the_new_one` (`test:1193`): the old glossary path is one line that holds the new path; the old crosswalk folder holds `README.md` only,
and it names the new folder. Their texts are printed in the first block above: each is one line with a relative link.

**(c) The history is reachable.** The move is the commit `f3d63969`, five renames at 100%, and nothing else (the first block above: `R100` five times; `0 insertions(+), 0 deletions(-)`).
`test_git_log_follows_each_moved_file_back_through_its_old_path` (`test:1216`, five cases) asserts that `git log --follow` from each new path reaches the commit that created the file
(`7ef6bfc9` for the glossary, `bbfb897c` for `build.py`, `crosswalk.md` and `crosswalk.ttl`, `cc5115d7` for `sources.md`), and skips, naming the commit, on a clone that lacks it. The counts
at this head are in the second block: the glossary 64 commits by `--follow` (41 distinct commits by `git blame -s`), `build.py` 7 (5), `crosswalk.md` 44 (16), `crosswalk.ttl` 49 (41),
`sources.md` 17 (10). They are one more than before the move for the glossary and `sources.md` (the move itself) and two more for the three crosswalk files that U3 then edited for
the old folder's path and the words 'the glossary draft' (`wp21-u3b-driver.txt` section 4 prints the counts before and after).

**(d) Every tracked file outside the history set that named an old path names the new one.** The search of the scope, run at this head, and every hit classified:

```text
$ git grep -n -E 'glossary-draft|mission-2/crosswalk' -- . ':!work-packages' ':!MISSION-2*.md' ':!MISSION-3.md' | cut -c1-150
notes/mission-3/documentation-scope.md:366:The package's last unit, after WP20's acceptance, moved the approved glossary to `docs/vocabulary/glossary.
tests/scripts/test_documentation_scope.py:1126:OLD_GLOSSARY = "notes/mission-2/glossary-draft.md"
tests/scripts/test_documentation_scope.py:1127:OLD_CROSSWALK = "notes/mission-2/crosswalk"
tests/scripts/test_documentation_scope.py:1128:OLD_NAMES = ("glossary-draft", "mission-2/crosswalk")  # the two names of the old-path search
tests/scripts/test_documentation_scope.py:1205:    "old", ["glossary-draft", "mission-2/crosswalk"]
$ the same, the files with their counts
notes/mission-3/documentation-scope.md:1
tests/scripts/test_documentation_scope.py:4
$ the other spellings: git grep -n -i -E 'glossary draft|draft glossary|glossary_draft' -- . ':!work-packages' ':!MISSION-2*.md' ':!MISSION-3.md' | cut -c1-110
notes/mission-3/documentation-scope.md:366:The package's last unit, after WP20's acceptance, moved the approve
$ git grep -n -E 'glossary-draft|mission-2/crosswalk' -- MISSION-3.md | cut -c1-120   (the history set: MISSION-3.md, approved, not edited)
MISSION-3.md:9:| **Inputs** | The approved glossary (`notes/mission-2/glossary-draft.md`), its crosswalk and game profil
```

| Hit | Class |
|---|---|
| `notes/mission-3/documentation-scope.md:366` (section 9, the record of the move) | allowed by the ACE's call C4 (a): the record names the old paths as what moved (`decisions:14`) |
| `tests/scripts/test_documentation_scope.py:1126`, `:1127`, `:1128`, `:1205` | allowed by C4 (a): the test's data constants (`OLD_GLOSSARY`, `OLD_CROSSWALK`, `OLD_NAMES`, and the parametrised plant) |
| the two pointers | allowed by C4 (a); they do not appear as hits because their text names the new paths (they are the files at the old paths, listed under (a)) |
| `MISSION-3.md:9` | in the history set (`MISSION-3.md`, approved, not owned: its path resolves through the pointer, as the scope's blast radius says); not a hit of the search above, which excludes it, and printed in its last block |

No other file is a hit, so every live reader (`.claude/agents/pm.md`, `AGENTS.md`, `notes/directions/README.md`, `notes/directions/glossary-complex-example.md`, `pyproject.toml`'s comment,
`scripts/check.sh`'s crosswalk step, the two contracts pointer lines, `tests/scripts/glossary_gaps.py`, `tests/scripts/test_rename_list.py` and the moved crosswalk files) names the new
paths; the 12 live files and 16 citations are U3's count (`progress:7`, `wp21-u3b-driver.txt` section 1). The test that holds this is `test_no_file_outside_the_records_of_history_names_an_old_path`
(`test:1200`, over `git ls-files`), with its plant `test_a_file_that_names_an_old_path_is_found` (2 cases, one per old name of R-6's search: a file outside the history set that names the old path is
listed; the same text in `work-packages/`, `MISSION-2.md` and a root `MISSION-3.md` is not). The history set that cites an old path today is 50 files (the first block of the next listing); they are
not edited.

```text
$ git grep -l -E 'glossary-draft|mission-2/crosswalk' -- work-packages 'MISSION-2*.md' MISSION-3.md | wc -l   (the history set's files that cite an old path)
50
$ uv run --frozen python docs/vocabulary/crosswalk/build.py --check
(exit 0)
$ uv run --frozen pytest -q -p no:cacheprovider tests/scripts/test_pruning_list.py
........................                                                 [100%]
24 passed in <secs>s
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
28:this check reads names, not prose. It reads each `.py` file under the roots (`--roots`, default `spec/` and
309:SCANNED = ("spec", "tests")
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
228 files already formatted
==> lock
Resolved 18 packages in 12ms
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
front door and the figures, wrong or incomplete, and the paragraph is now a search (`progress:7`; `decisions:15`; below). A fresh vocabulary review of the whole record by sense,
made after U3 by a reviewer who did not build the package, is the R-7 review below; its five stale sentences were fixed in unit R7 (`bdc093bc`, R-8), and the whole-package review's fixes in unit R8 (`fb5dceab`)
reworded five comment lines of the test that cited the package's own ids (B2; not vocabulary findings).

**(b) The repository's own vocabulary check does not read the record.** `scripts/check_vocabulary.py` reads, by default, the identifiers of `.py` and `.yaml` files under `spec/` and `tests/`
(`scripts/check_vocabulary.py:309`: `SCANNED = ("spec", "tests")`), and its word scan reads `src/byoo`, which does not exist; the identifiers step of `scripts/check.sh --checks` above says
`no retired name in spec, tests (23 terms, 36 allowed hits)` and the vocabulary step says `no files to scan`. The record (`notes/mission-3/documentation-scope.md`) is Markdown under `notes/`, so no step of
`scripts/check.sh` reads its prose; the test of the record (`tests/scripts/test_documentation_scope.py`) is under `tests/`, so its identifiers are read, and its strings are not. The fresh review by sense is
therefore the only reader of the record's words, as the scope's R-7 says ('Checked by: a fresh vocabulary review of the record by sense').

**(c) The one-line search for the three words, classified.** At this head:

```text
$ git grep -n -i -w -E 'operators?|sockets?|instances?' -- notes/mission-3/documentation-scope.md | cut -c1-90
notes/mission-3/documentation-scope.md:14:- `notes/mission-2/audits/docs.md`, Mission 2's 
notes/mission-3/documentation-scope.md:18:- The first mission's engine and documentation a
notes/mission-3/documentation-scope.md:33:extra = "operator instance class ontology polic(
notes/mission-3/documentation-scope.md:44:- **The retired sense** (every other hit; the gl
notes/mission-3/documentation-scope.md:223:Each of the closing plan's 18 concepts (`work-p
notes/mission-3/documentation-scope.md:228:| C2 The chip-and-socket picture | closing plan
notes/mission-3/documentation-scope.md:406:**Q9. Which content of Mission 2's survey and t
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
notes/mission-3/documentation-scope.md:406:operator
notes/mission-3/documentation-scope.md:406:operator
```

| Line | The word | Class |
|---|---|---|
| `record:14` | `operator` | in quotation: the survey's word, named as the older word whose sense is today's player |
| `record:18` | `operator` | a file name: `docs/guide/operator.md`, a path of the first mission's documentation read at `f2d8fcec` |
| `record:33` | `operator`, `instance`, `socket` | the words of the search script's pattern, which the paragraph says finds them (data of the search) |
| `record:44` | `instance(s)`, `operator(s)` | in quotation, in the list of the search's hits by sense: the words as found in `README.md` and the figures, each with the glossary's word in brackets |
| `record:223` | `socket` | named as a retired word in a list of retired words (socket, policy, command, model) |
| `record:228` | `socket` | the closing plan's name for concept 2, 'The chip-and-socket picture': quoted as its name so that the check can compare it (`decisions:11`, judgement (a)) |
| `record:406` | `operator` (twice) | in quotation, Q9: the survey's and the first mission's older sense of the word, named to explain why copied passages are not reused |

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
Lines 43 and 44 are in no hunk of `git diff -U0 71732cbc HEAD` (the units after the first writing did not touch them), and the count is the same, 103. What the two units added to the paragraph is line 46 (R7): the two words that the
search leaves out and that are read by eye ('command', 'systems') and the 'abstract base class' of README lines 3 and 7; each is true at this head (the last command below prints the places).

```text
$ sed -n 23,38p notes/mission-3/documentation-scope.md > older_words.py; python3 -I older_words.py   (the record's own script, extracted and run)
hits: 103
  README.md: 32
  docs/images/abstraction-levels.svg: 25
  docs/images/action-arena.svg: 16
  docs/images/dependency-structure.svg: 30
$ grep -n -i -o -E 'systems?|command' README.md; grep -n -i -o 'outcomes to command' docs/images/action-arena.svg; grep -n -i -o 'abstract base class' README.md   (what record line 46 names as read by eye)
5:systems
18:systems
18:command
24:command
24:command
93:outcomes to command
3:abstract base class
7:abstract base class
```

### R-7 review

The fresh vocabulary review of the record by sense, made at dev `71732cbc` by a reviewer who did not build or direct the package (read-only, scratch clone with history; it reviewed `notes/mission-3/documentation-scope.md`, `tests/scripts/test_documentation_scope.py` and the two pointers). Verdict: PASS WITH FIXES. The record carries **no retired sense in its own voice** and no unquoted audience word; five stale sentences were found and fixed in a unit of their own (merge `bdc093bc`, `check.sh --full` green in the gate, `ci/WP21-R7` and `dev` CI green).

| Kind of word | Hits in the record and its test | Classification |
|---|---|---|
| Retired in every sense (the 23 terms of `scripts/vocabulary-terms.txt`) | 'step' 13, 'outcome' 6, 'logging' 3, 'loss', 'tolerance', 'pairing', 'permit', 'domain/process ontology' 1 each | 0 in the record's own voice: ordinary English or the script's own word ('check.sh steps'), the kept sense (an outcome of the world), or quotation of an older-words finding of the README and figures (`record:43`, `record:44`); 'event log' is part of a file name |
| Retired in one sense | 'oracle' 19, 'class' 6+2, 'instance' 3, 'surface' 3, 'tier' 3, 'answer' 2, 'query' 1 | kept sense (a hookup; a CSS class; the Python keyword; 'governance surface'; a level), regex data at `record:33`, or quotation; 'instance' only at `record:33` and `record:44` |
| Avoid list of section 8 | 'operator' 7+1, 'socket' 3, 'command' 28+2, 'policy' 10, 'model' 15, 'ontology' 7 | 'operator' only in quotation of the survey (`record:14`, `record:406`), a path (`record:18`), regex data or a data constant (`test:749`); 'socket', 'policy', 'command', 'model': names of the closing plan or regex data, and the one unquoted mention (`record:223`) is now quoted; 'ontology' kept in 'bring your own ontology' |
| No-code-form and picture words | 0 | none |

The audiences are named as designers, players, governance and the custodian wherever the record names them. The statement of where the first mission's sources are read is at `record:18` (engine at `b19acf7a`, documentation at `f2d8fcec`, neither in the tree; both commits exist; `f2d8fcec` is the dev head before the first pruning commit, as `WP18-pruning-list.md` defines it). Every repository path the record names resolves at the head (115 paths), the counts hold (59 pages, 32 in the first release, Q1 to Q14), and the older-words script prints the 103 hits the paragraph states. Five sentences no longer read after the mechanical edits and were fixed: the status line's section numbers (`record:9`), the unquoted names of `record:223`, the generators sentence of section 7 (`record:345`), the identifiers step of `record:349`, and the pruning list's edit in section 9 (`record:366`); two sentences were added to the older-words paragraph ('command' and 'systems' are not search words; README lines 3 and 7 say 'abstract base class').

## R-8: the method

Proof: the six units against git and the PM's records. The four units that built the package (U0 to U3) and the two records-fix units that followed its reviews (R7 and R8), in merge order:

```text
$ git log --first-parent --merges --format='%h %s' fb5dceab | grep 'Merge WP21-'   (dev's first-parent merges of the package's units)
fb5dceab Merge WP21-R8: the first release's additions named, the reading order checked, the labels in words
bdc093bc Merge WP21-R7: the record's sentences the vocabulary review found stale
0159eb8d Merge WP21-U3: the approved glossary and its crosswalk move to docs/vocabulary, the move alone in its own commit
ee8a3d44 Merge WP21-U2: the build checks, the sprint's questions and the vocabulary pass of the record (review fixed, ci/ green)
d6a3dff8 Merge WP21-U1: the concept map, what is generated and the sources that move, with their checks (review fixed, ci/ green)
c37e5b38 Merge WP21-U0: the documentation scope record's audiences, tree, page table and first release, with its checker (review PASS, ci/ green, size accepted)

$ git -C <the main checkout> worktree list   (the same repository's list)
<repos>/byoo             fb5dceab [dev]
<worktree>  ddc2d3ed [WP21-PC]
$ git -C <the main checkout> branch -a --merged origin/dev
* dev
  main
  remotes/origin/HEAD -> origin/main
  remotes/origin/dev
  remotes/origin/main
$ git -C <the main checkout> branch -a --no-merged origin/dev   (branches not in origin/dev)
+ WP21-PC
(exit 0)
$ git ls-remote --heads origin   (the remote's branches; refs only)
fb5dceab refs/heads/dev
b19acf7a refs/heads/main
141bfd15 refs/heads/milestone/m1
cc1e9b28 refs/heads/milestone/m2
5dc1b1a0 refs/heads/milestone/m3
9a676d9e refs/heads/milestone/m4
75f9c741 refs/heads/milestone/m5
$ git branch -r | grep -E 'WP21|ci/'
(exit 1; 1 means none)
```

| Unit | Merge commit | Hand lines (git numstat against the first parent, added / deleted) | Reviews | `ci/<unit>` and `dev` CI | Size |
|---|---|---|---|---|---|
| U0 | `c37e5b38` | `tests/scripts/test_documentation_scope.py` +664 / -0; the record +258 / -0 | two: PASS with defects (wrong sources for ten pages, requirement coverage not tied to pages, six surviving mutations; all fixed), then PASS (`progress:26`) | merge message: 'ci/ green'; `dev` CI at the merge commit: success (seen, below) | 664 lines of test against about 600: accepted by the ACE before the merge (`decisions:10`, at 703 lines: the merged file is 664) |
| U1 | `d6a3dff8` | test +352 / -49; the record +74 / -11 | one fresh review: FAIL on small record defects, then fixed (`progress:19`). The second verdict is the ACE's call of Tue 29 Dec, 17:14 (`decisions:16`): the whole-package review (R-1 to R-8, about 70 citations resolved, the commands re-run) and the R-7 vocabulary review (the R-7 review above) both read U1's content as it stands, and together they are U1's second verdict; no further review of U1 | merge message: 'ci/ green'; `dev` CI at the merge commit: success (seen) | within about 600: 'needs no acceptance' (`decisions:11`, at about 393 lines) |
| U2 | `ee8a3d44` | test +116 / -0; the record +82 / -10 | one: PASS with five small defects, fixed (`progress:19`), and the record's whole vocabulary pass | merge message: 'ci/ green'; `dev` CI: success (seen) | within about 600 (the ACE's rule asked about 100 added lines: 116) |
| U3 | `0159eb8d` | test +120 / -115; one-line edits in `scripts/check.sh`, `tests/scripts/glossary_gaps.py`, `tests/scripts/test_rename_list.py`; the record +45 / -26; 12 live files of 1 to 3 lines; the five renames; two pointer lines; the pruning row (+2 / -1); the two driver records (548 lines) | one: the move, the links, the readers and the plants passed; one paragraph wrong or incomplete, fixed in a fix round (`progress:7`) | `progress:7`: '`ci/WP21-U3` and dev CI green on `0159eb8d`' (the PM's statement); `dev` CI at the merge commit: success (seen) | within about 600 (`wp21-u3b-driver.txt` section 7: 'well under 600; no split') |
| R7 | `bdc093bc` | the record +6 / -6 (five sentences; no code, no test) | one: the R-7 vocabulary review, PASS WITH FIXES (the R-7 review above); the five stale sentences were fixed by the PM and read by the PM | the PM saw the gate green and `ci/WP21-R7` and `dev` CI green at the merge (the progress file has no entry for R7 and R8 at this head; the PM is adding them); `dev` CI at the merge commit: success (seen, below) | 6 lines: no size question |
| R8 | `fb5dceab` | test +151 / -12 (of which the fix round +2); the record +21 / -5; its driver record `wp21-r8-driver.txt` +35 | one fresh delta review: FAIL on two checks of the reading-order table that had no fault case (each could be deleted with every test green); fixed by the two cases (`3b3bc8f7`, +2 lines, each red when its check is deleted: `wp21-r8-driver.txt`, 'FIX ROUND 1') and read by the PM; the fix round also made three wording fixes (`017760e0` and the same round: the currency row, call 1's reference to the ACE's call of 28 Dec 03:18, and the word 'spine') | `check.sh --full` green at `a1445360` (2996 passed, `wp21-r8-driver.txt`, before the fix round), the PM saw the gate and CI green at the merge; `dev` CI at the merge commit: success (seen, below) | the test file grew by 139 lines in one unit (+151 / -12), under about 600 |

The hand lines are `git diff --numstat <merge>^1 <merge>`, since the builders' own reports of U0 to U2 are not in the repository (U3's and R8's are: `wp21-u3-driver.txt`, `wp21-u3b-driver.txt`, `wp21-r8-driver.txt`, which print the red and green runs, the
proof and the counts). The numstats of the six merges, and the size of the two files at each:

```text
== c37e5b38
258	0	notes/mission-3/documentation-scope.md
664	0	tests/scripts/test_documentation_scope.py
== d6a3dff8
74	11	notes/mission-3/documentation-scope.md
352	49	tests/scripts/test_documentation_scope.py
== ee8a3d44
82	10	notes/mission-3/documentation-scope.md
116	0	tests/scripts/test_documentation_scope.py
== 0159eb8d
1	1	.claude/agents/pm.md
2	2	AGENTS.md
3	3	{notes/mission-2 => docs/vocabulary}/crosswalk/build.py
1	1	{notes/mission-2 => docs/vocabulary}/crosswalk/crosswalk.md
2	2	{notes/mission-2 => docs/vocabulary}/crosswalk/crosswalk.ttl
0	0	{notes/mission-2 => docs/vocabulary}/crosswalk/sources.md
208	0	docs/vocabulary/glossary.md
1	1	notes/directions/README.md
1	1	notes/directions/glossary-complex-example.md
1	1	notes/mission-2/architecture/contracts/README.md
1	1	notes/mission-2/architecture/contracts/bindings.md
1	0	notes/mission-2/crosswalk/README.md
1	208	notes/mission-2/glossary-draft.md
45	26	notes/mission-3/documentation-scope.md
1	1	pyproject.toml
1	1	scripts/check.sh
1	1	tests/scripts/glossary_gaps.py
120	115	tests/scripts/test_documentation_scope.py
1	1	tests/scripts/test_rename_list.py
2	1	work-packages/WP18-pruning-list.md
262	0	work-packages/briefs/wp21-u3-driver.txt
286	0	work-packages/briefs/wp21-u3b-driver.txt
== bdc093bc
6	6	notes/mission-3/documentation-scope.md
== fb5dceab
21	5	notes/mission-3/documentation-scope.md
151	12	tests/scripts/test_documentation_scope.py
35	0	work-packages/briefs/wp21-r8-driver.txt
c37e5b38: test file 664 lines; record 258 lines
d6a3dff8: test file 967 lines; record 321 lines
ee8a3d44: test file 1083 lines; record 393 lines
0159eb8d: test file 1088 lines; record 412 lines
bdc093bc: test file 1088 lines; record 412 lines
fb5dceab: test file 1227 lines; record 428 lines
```

Red and green runs of U0, U1 and U2 are not at this head to be pasted; the plants in the real record above (`pc_mutations.py`) are run at this head and show that the checks they guard do fail, and the progress file's
record of U0 is 'every check killed by a mutation' (`progress:26`). R8 was test first in git: the commit `c8c629db` adds the reading-order table's tests alone (`tests/scripts/test_documentation_scope.py` +79 / -1, and no change to the record or to the check), and
the commit `a1445360` adds the check and the record's table (`wp21-r8-driver.txt`: red 12 failed, 75 passed; green 87 passed).

**Each reviewed fresh.** U0 two fresh reviews, U1 one (FAIL, fixed) and, as the ACE recorded at `decisions:16`, the second verdict of the whole-package review and the R-7 review, which both read U1's content as it stands (no further review of U1), U2 one, U3 one, R7 one (the R-7 review) and
R8 one delta review. The R-7 review is in this document (above); the whole-package review is cited at `decisions:16`, and what it found is what unit R8 fixed (`wp21-r8-driver.txt`: B2, W8, W9, W10); its own text is not in the repository.

CI, as seen at the time of this run (`gh run list --branch dev`, workflow `CI`; the `ci/<unit>` branches no longer exist, so no run of theirs is claimed here):

```text
$ gh run list --branch dev --limit 300 --json headSha,conclusion,status,createdAt,workflowName   (the rows whose headSha is one of these commits)
c37e5b38  U0 merge                               workflow CI  completed  success  created 2026-12-28T08:36:53Z
d6a3dff8  U1 merge                               workflow CI  completed  success  created 2026-12-28T09:07:53Z
ee8a3d44  U2 merge                               workflow CI  completed  success  created 2026-12-28T09:24:46Z
0159eb8d  U3 merge                               workflow CI  completed  success  created 2026-12-29T21:05:07Z
71732cbc  the first writing's base (records)     workflow CI  completed  success  created 2026-12-29T21:08:14Z
bdc093bc  R7 merge                               workflow CI  completed  success  created 2026-12-29T21:20:15Z
fb5dceab  R8 merge (the base of this refresh)    workflow CI  completed  success  created 2026-12-29T22:02:29Z
```

Dev CI at `bdc093bc` and at `fb5dceab` is also what the PM polled at the two merges; the runs above are the ones this check saw. CI of this branch's commits is not run before they reach `dev`, and no claim is made about it.

**No merged worktree or unit branch left.** The units' branches and their `ci/` branches are gone: the repository's worktrees are the main checkout (on `dev` at `fb5dceab`) and this check's `WP21-PC`, which is this branch (the listing above:
no `WP21-U*`, `WP21-R7` or `WP21-R8` branch, local or remote, no `gate-R7` branch, and no worktree of a unit; the remote's branches are `dev`, `main` and the five milestone branches). The only branch that `origin/dev` does not contain is `WP21-PC`, because it has the commits of this check.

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
== bdc093bc (Merge WP21-R7: the recor): files with added lines under spec tests scripts
   added lines: 0
   added lines holding an id pattern: 0
== fb5dceab (Merge WP21-R8: the first): files with added lines under spec tests scripts
   +151 -12 tests/scripts/test_documentation_scope.py
   added lines: 151
   added lines holding an id pattern: 0
== at the head: lines of the files the units touched under spec tests scripts (grep -c on the files, not git grep)
   tests/scripts/test_documentation_scope.py: lines holding an id pattern: 24
   tests/scripts/glossary_gaps.py: lines holding an id pattern: 2
   tests/scripts/test_rename_list.py: lines holding an id pattern: 36
   of the lines of tests/scripts/test_documentation_scope.py holding the pattern: a path of a record (WP19-carve-list.md): 1; citing R-6 or D-3: 0; the mission requirements D-9, R-11, R-14, R-21: 23; any other: 0
```

Classification. U0's 28 added lines that hold an id pattern are all the mission's requirement ids `D-9`, `R-11`, `R-14` and `R-21` (the keys of the check's `REQUIRED` map, the coverage rows of its fixtures and the
messages it expects): data that the check compares with the record's coverage table. U1's three are a path (`work-packages/WP19-carve-list.md`), a comment citing the scope's `D-3`, and `D-9`
in a fixture. U2 adds none. U3's four were comments and a docstring that cited the package's own `R-6` and `D-3`; the whole-package review found them and unit R8 (`d5c9f783`) reworded them, and a fifth (a comment citing the scope's `G5`), in words. R7 and R8 add none.
At this head `tests/scripts/test_documentation_scope.py` holds 24 lines with the pattern: 1 path of a record, 0 that cite `R-6` or `D-3`, and 23 that hold the mission's requirement ids (the last line of the output); the other two files are WP20's.

**Attribution.** No commit of the package carries a `Co-Authored-By` trailer or a 'generated by' line: the 67 commits of the units and every commit whose message names WP21 (`pc_misc.sh`, below) have no match for `co-authored|generated by`, nor for the trailer and AI-attribution patterns of `scripts/check.sh`; the `attribution` step of `scripts/check.sh --checks`
(under R-6) scans `origin/main..HEAD` and every tracked file and printed nothing.

```text
$ bash pc_misc.sh   (the second half: the attribution search over the WP21 commits)
commits: 67
(lines above are matches)
(none above = no match)
$ git rev-list --count origin/dev..origin/main   (commits on main that dev lacks)
0
$ git log --format=%B 00c74d6b^..HEAD | grep -c -i -E "co-authored|generated by"   (the whole range, WP20 included: 713 commits)
6
```

(`main` has no commit that `dev` lacks, so there is nothing to merge back before M6.) The same grep over the whole range `00c74d6b^..HEAD` (which includes all of WP20's units) matches 6 lines, all in commit messages of WP20 that say a script
'regenerated' something or that files were 'generated by' a script, in the sense of a tool's output and not of an attribution line; none is in a WP21 commit (the first search above). The six, by commit:

```text
$ git log --format=%h:%B 00c74d6b^..HEAD | grep -i -E "co-authored|generated by"   (the matches of the whole range, by commit)
dc5f1857: The list's Units rows were regenerated by units.py (--until dev): two rows more.
ccdb09d3: generated files regenerated by their own commands (functional and logical figures, glossary.md, requirements.md, compone
3e13c947: By sense, by hand or by a scratch script (the phrase table is in the unit report): prose that said the plant of a test s
00676a99: WP20-W8 (B): the records' machine-read data and pointers follow: the board's kind oracle, the store oracle_jobs, the ver
d9eb2aa9: WP20-W8 (A): the records' machine-read data follow: the block measure calls and its ports, wires and node labels, the ty
4f22c8cd: Regenerated by their own commands (checked with --check): the functional figures (files moved to resolve.mmd,
```

## For the chief engineer (M6)

What is his to decide or merge; nothing here was edited by this package.

1. **The merge of `dev` into `main` must be a merge commit, not a squash** (the ACE's direction, `decisions:14`, for the body of the M6 pull request; `record:366`). The move's five renames and the 64, 7, 44, 49 and 17-commit histories of
   the moved files, which `git log --follow` and `git blame` reach, are kept by a merge commit and flattened by a squash. (WP20's units check no longer depends on the merge shape once frozen: `WP20-package-check.md`, M6 item 3; the move's history is the reason.) The check
   of the history is `test:1216` (five cases): it fails when a moved file's follow does not reach its creating commit, and skips only on a clone that does not have the commit.
2. **The questions for phase 6's opening sprint** (`record:368` to `record:428`; 14 questions, each with the options the record sees and a recommendation; the questions are the record's Q1 to Q14, not to be confused with the scope's own `Q3`, its reference commit, below): Q1 the tools beyond MkDocs, Material and mkdocstrings; Q2 include
   the glossary and the crosswalk in place or copy; **the record's Q3, `exclude_docs` for the crosswalk folder** (exclude `build.py` and `crosswalk.ttl`, publish `crosswalk.md` and `sources.md`; recommendation (a)); Q4 where the generated pages live and whether
   they are committed; Q5 the API reference's reach; Q6 the examples gallery's source and the R-20 table; Q7 how the guides' code runs as tests (for phase 5's sprint as well as phase 6's); Q8 the order of phases 5 and 6; Q9 what is reused from Mission 2's
   survey and the first mission's guides; Q10 versioning; Q11 where the front doors sit; Q12 how pages are named in the checks; Q13 where the strict build and the link check run; Q14 outside links.
3. **The older words of the front door and the figures** (`record:20` to `record:46`): `README.md` and the three figures of `docs/images/` still say 'operators', 'instance', 'class', 'policy', 'logging policy', 'domain ontology', 'process ontology'
   and others, 103 hits at this head. The record gives the search that finds them (a python script of `record:23` to `record:38`, which reads `scripts/vocabulary-terms.txt` and the glossary's words), sorts the hits by sense, and says phase 6 (the figures) and
   phase 7 (the README) rerun it. They are outside this package and WP20's scope; they are inputs, not deferrals. `README.md` line 40 also names the checks of `scripts/check.sh` without the identifiers step.
4. **Left open by the units' reports.** (i) `MISSION-3.md` still cites the glossary at its old path (line 9; it resolves through the pointer) and says `seats.py` at line 158 (WP20's list, item 2): the mission file is his. (ii) The
   history records that cite an old path (50 files) are not edited; `notes/directions/undertext-capture.md:3` keeps 'a class's logging policy' under a banner that says the note predates the terms (U3 Phase A, section 2.1). (iii) `wp21-u3-driver.txt` K6: the
   history check pins five creating commits of public history, which are stable; it skips on a clone that lacks them (CI uses a full fetch). (iv) WP20's own list for the milestone
   (`WP20-package-check.md`, 'For the chief engineer (M6)': the glossary proposals, the `seats.py` line, the squash, the history records naming `contracts/surface.md` and the vocabulary inputs) is separate; its item 5 is carried here
   by item 3 above. (v) No deferral and no open item is recorded by any of the four units (`progress:9`, `progress:15`, `progress:22`, `progress:28`); the progress file has no entry yet for R7 and R8.
5. **What U3 changed beyond the five renames** (the merge `0159eb8d`'s numstat against its first parent, without the driver records): one-line edits in `.claude/agents/pm.md`, `scripts/check.sh` (the crosswalk step's path), `pyproject.toml` (the comment on the `records` group),
   `notes/directions/README.md`, `notes/directions/glossary-complex-example.md`, `notes/mission-2/architecture/contracts/README.md` and `bindings.md` (the two pointer lines), `tests/scripts/glossary_gaps.py` and `tests/scripts/test_rename_list.py` (the glossary's path); two lines in
   `AGENTS.md`; three lines in the moved `build.py`, one in `crosswalk.md` and two in `crosswalk.ttl` (the old folder's path and the words 'the glossary draft'); one line each in the two pointers (a pointer replaces the old glossary's 208 lines); the record (+45 / -26);
   the pruning list's row (+2 / -1); the test (+120 / -115). The units that followed (R7 and R8) touch only the record and the test (R-8).
6. **The scope's reference commit.** The scope's own `Q3` is 'the `dev` head when the first unit branches' (`WP21-scope-of-work.md:20`); U0's branch was cut at `a3423ddf79a700cb3febd78523778eacb74e31ec` (`git merge-base c37e5b38^1 c37e5b38^2`, the merge of WP20-W0a, Mon 28 Dec 03:24). The record's status line says that the
   pages and their sources 'stand at the repository as it is today' (`record:9`), and the units took that to be the repository at the time each wrote, not the reference commit alone: the record's checks read the paths of the checkout they run in (a source is a path that exists at that commit), and `dev` moved on past `a3423ddf` (WP20's merges and the units' own).
7. **After the pull request merges** (`AGENTS.md`, 'Branching'): merge `main` back into `dev` and check that `git rev-list --count origin/dev..origin/main` is 0. At this head `origin/main` is behind `origin/dev` by 1,055 commits (`git rev-list --count origin/main..origin/dev`) and holds none that `dev` lacks (R-8).

## Held at acceptance

What is true of the head at the acceptance, and what lies outside the package's radius, in one place.

**(a) The evidence of the head.** `scripts/check.sh --full` at the document's last content commit, on a clean tree (the next commit adds the output to this document and changes nothing else):

```text
head: 4f06967a67057409b9805ad32a2f16e2109d2a6e (the document's last content commit; git status: clean)
$ scripts/check.sh --full   (started Tue 29 Dec 2026, 17:17, New York; the pytest progress lines are left out; the script ended on its own 'check passed' line, which it prints only when every step passed)
==> tests
============================= test session starts ==============================
platform darwin -- Python 3.12.12, pytest-9.2.0, pluggy-1.7.0
rootdir: <worktree>
configfile: pyproject.toml
testpaths: tests
collected 3008 items
R-13: 52 tested, 0 planned (0 tests to write), 2 by inspection; planned and ready to flip: none
============ 2998 passed, 4 skipped, 6 xfailed in 261.34s (0:04:21) ============
==> lint
All checks passed!
==> format
228 files already formatted
==> lock
Resolved 18 packages in 10ms
==> attribution
==> crosswalk (docs/vocabulary/crosswalk/build.py)
==> vocabulary (scripts/check_vocabulary.py)
vocabulary: no files to scan in <worktree>/src/byoo
imports: no files to scan in <worktree>/src/byoo
==> identifiers (scripts/check_vocabulary.py --identifiers)
identifiers: no retired name in <worktree>/spec, <worktree>/tests (23 terms, 36 allowed hits)
check passed
```

CI on the merged `dev` head: the runs seen are in R-8 above (the six merges and the two bases, all `success`); the CI run of this document's commits is the PM's to state at the merge.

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
- The whole-package review's own text is not in the repository (`decisions:16` cites it; unit R8's driver record says what it fixed).
- The builders' reports of U0, U1 and U2 are not in the repository: their red and green runs cannot be re-read (R-8).

**(d) Found false or stale in the records while writing this check.** Six items were found when this check was first written, at `71732cbc`. Items 1 to 4 are now fixed (below). Items 5 and 6 are true at their dates and stay.
The refresh at `fb5dceab` adds item 7, and lists after the items the four defects of the whole-package review that unit R8 fixed.

1. *Fixed.* `WP21-progress.md:7` said U3's paragraph 'is now a command that finds them ... as the ACE ruled', and `wp21-u3b-driver.txt` section 9 is headed 'the PM's review and the ACE's ruling' (Tue 29 Dec, 15:49), but `WP21-decisions.md` had no row for that ruling. The ACE recorded it late at `decisions:15` (Tue 29 Dec, 16:32) and the progress line cites it (`progress:7`).
2. *Fixed (wording).* `WP21-progress.md:7` said that WP20's frozen checks 'needed no edit'; the progress line now says that the two live tools that read the glossary's path, `tests/scripts/test_rename_list.py` and `tests/scripts/glossary_gaps.py`, each took a one-line path edit.
3. *Fixed.* `notes/mission-3/documentation-scope.md` listed the steps of `scripts/check.sh` without the `identifiers` step (`scripts/check.sh:90`); the record's section 8 (`record:349`) now lists it (unit R7, `bdc093bc`). The record's line 46 still says that `README.md` line 40 makes the same omission, which is true of the README and is an input for phase 7.
4. *Fixed (wording).* `WP21-progress.md:19` said the test file 'is 1,000 lines'; it now says about 1,080 (1,083 at U2's merge). `WP21-progress.md:26` now says 703 lines at the acceptance and 664 at the merge.
5. `WP21-scope-of-work.md:88` and `:99` give the counts of history records that cite the old paths at the time of drafting (13 files; the glossary draft 10 times): the history set that cites them is 50 files at this head, since the
   later records (WP20's, WP21's own) cite them too. A count of the scope's drafting, not a defect of the move.
6. `WP21-progress.md:20` (a line of Mon 28 Dec) says `git ls-files docs` is the three figures; since U3 it is the figures and the vocabulary folder (R-5 and R-6 above). A dated entry, true when written.
7. The progress file's entry for R7 and R8 (the PM's, added after this check's runs) and the board rows carry the same facts as R-8's rows; the whole-package review's text is not in the repository (`decisions:16` cites it; what it found is traced through `wp21-r8-driver.txt`).

The defects of the whole-package review that unit R8 fixed (`wp21-r8-driver.txt`, by its ids), each now true: **B2**, five comments of the test that used the package's own ids as labels (`d5c9f783`; none is left, R-8); **W8**, the first release called 'the smallest set' where it is 17 pages of
the minimum and 15 additions in four calls (R-2); **W9**, the reading order of each audience's pages, for which the record had no table and the check no reader (R-2); **W10**, the flag 'generated', read as 'equals a generator's output' where two pages carry a figure that a generator draws (R-4).
