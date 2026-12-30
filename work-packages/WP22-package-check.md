# WP22: the package check (R-1 to R-12)

What proves each requirement of `WP22-scope-of-work.md`, and the output of the run that shows it. Written by the package check's builder for the ACE's reading at acceptance; the acceptance record is the ACE's.

**The head.** The document was first written at `e3299e0e` (the merge of U6; commits `390304af` and `29b37088`) and is refreshed here at **`dev` `fcd375f7`**, the merge of H, which holds U0 to U6 and the three fix units that followed the whole-package reviews: F `1c72b7b3` (the prose fixes), G `d4cff7eb` (the check's three guards) and H `fcd375f7` (the licences and the couplings contract). The package's base is `2795ac80`, the commit before U0's merge `e9da2a24`. Every command below was run at the refresh, from Wed Dec 30 00:15:51 EST 2026 (New York; the time is from `TZ=America/New_York date`), in a worktree at the merge commit that brought `dev` `fcd375f7` into this branch, whose tree is `fcd375f7` plus the first writing of this document and its driver record; the commands read `notes/`, `tests/`, `spec/`, `docs/` and the history up to `fcd375f7`, and none of them reads the two files this check adds, so a command's output at `fcd375f7` is the same. `scripts/check.sh --full` was run once on a clean tree at this document's last content commit (section 'Held at acceptance'; the commit after it adds only the output). The driver record `work-packages/briefs/wp22-pc-driver.txt` holds the scripts, the order of the runs and a replay note.

**What was read.** `record` is `notes/mission-3/research/`; `README:N` is a line of its index and `test:N` a line of `tests/scripts/test_research_record.py` (1,483 lines; 74 test functions, some parametrised, which make 199 test cases), both at the head above. The citations are the lines printed by `pc_lines.sh` (driver record). The check is written as functions of a text, so each is shown to fail on its fault on a small text (a *planted case*); the real-record tests then run the same functions on the record. Three scripts of the driver record add what a planted case on a small text cannot show:

- `pc_counts.py` imports the check and prints what its functions read from the real record (counts of items, entries, labels, candidates, paths, faults, quotations).
- `pc_mutations.py` plants one fault at a time in the real record's text, in memory, and runs every check the real-record tests run: the unplanted record has 0 problems, each plant is reported. Plants marked *the review's, not the check's* are on what the check does not read; they pass, which is the point (the requirement is read by the whole-package review).
- `pc_checkmutants.py` does the converse: it disables one guard of the check at a time, in a copy, and runs the planted cases of that guard, which must go red. This is the red run, reproduced at the head above; the red runs of the units' own test-first work are in their reports.

Who reads what, at a glance. Both whole-package reviews have run: their results are in `WP22-progress.md` (the rows of 23:15 and 23:55) and `WP22-decisions.md` (23:12 and 23:32), and this document claims nothing beyond what those say: the quotations were raw-read, 53 of 53 verbatim; the review of R-1 to R-12 and of the vocabulary passed with fixes, all made by F, G and H. For the items in the right-hand column that the check does not read, the ACE has accepted that the form check checks form and the review reads content (D-5; `WP22-decisions.md`, 23:32); they are named under 'Known limits' below.

| Requirement | Read by the check (D-5) | Read by the whole-package review |
|---|---|---|
| R-1 | the fourteen items once each, their kinds and anchors; the section order; the overlaps and section-6 tables have their columns and a row | the overlaps table's rows (receipts and the actuator, couplings and the oracle); each section-6 row's entry or reason |
| R-2 | seven labels in order in each entry; a non-empty field; the actuator's Receipts parts, each with a data row in its table | none |
| R-3 | at least one cited path, and each exists | that a contract names no tool; that the slots with no specification contract say so |
| R-4 | the five columns, a non-empty cell, a Link cell with a URL or a repository path, an ISO read date; 'None found' with a trail of three | that a licence is SPDX or a publisher with version and date; upkeep signals |
| R-5 | one of the five placements, then a reason | that no named tool is placed in the core; that no entry records a choice |
| R-6 | each cited path exists; a backticked path or a quoted disposition; a disposition and a verdict; 'None changed.' against the entries | that the disposition quoted is the inventory's |
| R-7 | one section, at least four dated candidates | that both departures are named; that an entry which draws on the analogy cites the section |
| R-8 | the faults table, its columns, ids, counts, paths and homes; each entry's field against the table | that each fault is a fault; `spec/` unchanged (this document shows the diff) |
| R-9 | the Sources section holds the one statement and nothing else | that no private source was opened |
| R-10 | nothing: the check has no vocabulary step | the vocabulary review |
| R-11 | itself | whether the planted cases are the right ones |
| R-12 | nothing (the history is read here) | the units' reports |

The check's whole run at this head, for the reader who wants the count at once:

```text
$ uv run --frozen pytest tests/scripts/test_research_record.py -q -p no:cacheprovider
........................................................................ [ 36%]
........................................................................ [ 72%]
.......................................................                  [100%]
199 passed in <secs>s
```

## R-1: the index lists the fourteen items once each with their entries, an overlaps table, and each row of the inventory's section 6

Proof: the Items table (`README:3`, 14 rows; columns `Item | Kind | Entry | Counted under`) read by `item_table_problems` (`test:212`: each of the fourteen once, the kind, the anchor of its entry in the area file for that kind, a non-empty counted-under cell), the section order by `heading_problems` (`test:233`), and the overlaps (`README:24`) and section-6 (`README:35`) tables by `table_problems` (`test:242`: the columns and at least one row). The tests that run them on the real index are `test_the_index_has_its_sections_in_order` (`test:1373`), `test_the_index_lists_the_fourteen_items_once_each_with_their_entries` (`test:1377`) and `test_the_index_has_the_overlaps_and_section_6_tables` (`test:1381`); the fourteen items, their kinds and the anchors are the check's own data (`ITEMS`, `test:31`), written from the scope and never read from the record.

```text
$ uv run --frozen pytest -v -p no:cacheprovider tests/scripts/test_research_record.py -k 'a_good_index_passes_every_index_check or an_item_missing_from_the_items_table or a_repeated_item_fails or a_fifteenth_item_fails or a_wrong_kind_fails or an_entry_that_is_not_the_items_anchor or an_empty_counted_under_cell or an_items_table_with_other_columns or the_index_sections_must_stand or the_overlaps_and_section_6_tables_need or the_index_has_its_sections_in_order or the_index_lists_the_fourteen_items or the_index_has_the_overlaps_and_section_6'

test_a_good_index_passes_every_index_check PASSED [  3%]
test_an_item_missing_from_the_items_table_fails[world model] PASSED [  6%]
test_an_item_missing_from_the_items_table_fails[rules] PASSED [ 10%]
test_an_item_missing_from_the_items_table_fails[roles] PASSED [ 13%]
test_an_item_missing_from_the_items_table_fails[metrics] PASSED [ 17%]
test_an_item_missing_from_the_items_table_fails[ledger] PASSED [ 20%]
test_an_item_missing_from_the_items_table_fails[playbooks] PASSED [ 24%]
test_an_item_missing_from_the_items_table_fails[couplings] PASSED [ 27%]
test_an_item_missing_from_the_items_table_fails[sensor] PASSED [ 31%]
test_an_item_missing_from_the_items_table_fails[actuator] PASSED [ 34%]
test_an_item_missing_from_the_items_table_fails[oracle] PASSED [ 37%]
test_an_item_missing_from_the_items_table_fails[the logs' interface] PASSED [ 41%]
test_an_item_missing_from_the_items_table_fails[the image definition] PASSED [ 44%]
test_an_item_missing_from_the_items_table_fails[CI/CD for games] PASSED [ 48%]
test_an_item_missing_from_the_items_table_fails[CA/CP for games] PASSED [ 51%]
test_a_repeated_item_fails PASSED [ 55%]
test_a_fifteenth_item_fails PASSED [ 58%]
test_a_wrong_kind_fails PASSED    [ 62%]
test_an_entry_that_is_not_the_items_anchor_fails[slots.md#sensor] PASSED [ 65%]
test_an_entry_that_is_not_the_items_anchor_fails[hookups.md#senzor] PASSED [ 68%]
test_an_entry_that_is_not_the_items_anchor_fails[hookups.md] PASSED [ 72%]
test_an_entry_that_is_not_the_items_anchor_fails[-] PASSED [ 75%]
test_an_empty_counted_under_cell_fails PASSED [ 79%]
test_an_items_table_with_other_columns_fails PASSED [ 82%]
test_the_index_sections_must_stand_in_order PASSED [ 86%]
test_the_overlaps_and_section_6_tables_need_their_columns_and_a_row PASSED [ 89%]
test_the_index_has_its_sections_in_order PASSED [ 93%]
test_the_index_lists_the_fourteen_items_once_each_with_their_entries PASSED [ 96%]
test_the_index_has_the_overlaps_and_section_6_tables PASSED [100%]

29 passed, 170 deselected in <secs>s
```

What the check computes on the real record, and, where it says *script, not the check*, a comparison the check does not make (`pc_counts.py r1`):

```text
$ uv run --frozen python -I pc_counts.py r1
items table: rows 14 shape problems []
by kind: {'slot': 7, 'hookup': 3, 'gap': 4}
item_table_problems: []
heading_problems: []
index sections: ['Items', 'Overlaps', "The inventory's section 6", 'The production machine-learning pipeline', 'Contract faults', 'Inventory dispositions changed', 'New questions', 'Quotations', 'Sources']
table_problems (overlaps, section 6): []
overlaps table: rows 4
  'receipts and the actuator' -> counted once under [hookups.md#actuator](hookups.md#actuator)
  'couplings and the oracle' -> counted once under [slots.md#couplings](slots.md#couplings)
  "the logs' interface and the logs as the custodian's" -> counted once under [gaps.md#the-logs-interface](gaps.md#the-logs-interface)
  'playbooks and the listing' -> counted once under [slots.md#playbooks](slots.md#playbooks)
section-6 table of the index: rows 10
inventory section 6: rows 10: ['R-6', 'R-5', 'R-4,R-5', 'R-14', 'R-11', 'R-17', 'R-7', 'R-13', 'R-8', 'R-9']
(script, not the check) the index's rows are the inventory's, in its order: True
rows out: 3; each has a reason: True
  R-6       -> hookups.md#actuator
  R-5       -> Out
  R-4, R-5  -> slots.md#playbooks
  R-14      -> Out
  R-11      -> gaps.md#cicd-for-games, gaps.md#the-image-definition
  R-17      -> gaps.md#the-logs-interface
  R-7       -> slots.md#couplings
  R-13      -> Out
  R-8       -> gaps.md#cacp-for-games, slots.md#metrics
  R-9       -> slots.md#ledger
```

The two overlaps the scope names are rows of the table: receipts and the actuator (counted under the actuator's entry), couplings and the oracle (counted under the couplings' entry); two more are listed (the logs' interface and the logs as the custodian's, playbooks and the listing). The check reads only that the overlaps table has a row; it does not read which rows. The index's ten section-6 rows are the inventory's ten, in its order (the script's comparison with `notes/mission-3/code-inventory.md`), seven covered by an entry and three out (R-5, R-14, R-13), each with a reason in the note column. The check reads only that the table has a row. Both are read by the whole-package review.

The planted cases of the fault tests (small text; each passes only when the check reports the fault):

| Test | The plant | The check says |
|---|---|---|
| `test_an_item_missing_from_the_items_table_fails` (14 cases, `test:775`) | each of the fourteen items in turn dropped | `missing item: <name>` |
| `test_a_repeated_item_fails` (`test:781`) | an item listed twice | `repeated item` |
| `test_a_fifteenth_item_fails` (`test:788`) | a fifteenth row | `not one of the fourteen` |
| `test_a_wrong_kind_fails` (`test:795`) | a slot listed as a hookup | `kind is ..., expected ...` |
| `test_an_entry_that_is_not_the_items_anchor_fails` (4 cases, `test:801`) | `slots.md#sensor`, `hookups.md#senzor`, `hookups.md`, `-` | `the entry cell must link <anchor>` |
| `test_an_empty_counted_under_cell_fails` (`test:806`) | an empty cell | `the counted-under cell is empty` |
| `test_an_items_table_with_other_columns_fails` (`test:811`) | other columns | `the table must have exactly the columns` |
| `test_the_index_sections_must_stand_in_order` (`test:817`) | a section out of order | `the sections must be, in order` |
| `test_the_overlaps_and_section_6_tables_need_their_columns_and_a_row` (`test:841`) | other columns; no rows | `the table has no rows`; the column message |

The same faults planted in the real record, and the plants the check does not read (`pc_mutations.py`; the unplanted record has no problem):

```text
$ uv run --frozen python -I pc_mutations.py   (the plants of R-1)
control: the real record, no plant: 0 problems
[R-1] plant: the sensor's row dropped from the items table
    problems: 1; first: missing item: sensor
[R-1] plant: the oracle's row repeated in the items table
    problems: 1; first: repeated item: oracle
[R-1] plant: a fifteenth row added to the items table
    problems: 1; first: not one of the fourteen: a fifteenth
[R-1] plant: the world model's entry cell no longer links its entry
    problems: 1; first: world model: the entry cell must link slots.md#world-model
[R-1] plant: every row of the overlaps table removed
    problems: 1; first: Overlaps: the table has no rows
[R-1] plant: every row of the section-6 table removed
    problems: 1; first: The inventory's section 6: the table has no rows
[R-1 (the review's, not the check's)] plant: the overlaps rows of receipts and the actuator and of couplings and the oracle removed; two rows stay
    problems: 0; first: -
[R-1 (the review's, not the check's)] plant: the section-6 row R-9 removed
    problems: 0; first: -
```

## R-2: every entry holds the seven fields in order; the actuator's entry labels a Receipts part in Candidates, Takes and Departs

Proof: `area_problems` (`test:467`: an entry for each item the file is assigned, none repeated, no heading that is no item), `label_problems` (`test:482`: the seven labels once each, in order; a label counts at the start of a paragraph or list item, not inside a sentence), `blank` and `entry_problems` (`test:476`, `test:634`: a field with nothing after its label, once comments, tags and entities are stripped, is empty and fails), and `receipts_problems` (`test:609`: the actuator's Candidates, Takes and Departs each hold a `**Receipts.**` part that is not empty). They run on the real record in `test_the_slots_file_holds_the_entries_of_all_seven_slots_in_form` (`test:1398`), `test_the_hookups_file_has_one_entry_for_each_hookup_in_the_one_form` (`test:1411`) and `test_the_gaps_file_has_one_entry_for_each_gap_and_each_entry_is_in_form` (`test:1427`). The labels are the check's data (`LABELS`, `test:48`).

```text
$ uv run --frozen pytest -v -p no:cacheprovider tests/scripts/test_research_record.py -k 'an_area_file_without_the_entry or an_area_file_with_a_heading_that_is_no_item or an_area_file_with_a_repeated_entry or an_entry_missing_a_label or labels_out_of_order or a_label_inside_a_list_item or the_actuators_entry_needs_a_receipts or the_actuators_receipts_part_may_not or a_receipts_table_with_no_data_row or a_field_or_receipts_part_with_only_markup or a_field_with_nothing_after_its_label or a_good_entry_passes or entry_problems_report_each_fault or the_slots_file_holds or the_hookups_file_has or the_gaps_file_has'

test_a_good_entry_passes_every_entry_check PASSED [  1%]
test_an_area_file_without_the_entry_of_an_item_fails PASSED [  2%]
test_an_area_file_with_a_heading_that_is_no_item_fails PASSED [  3%]
test_an_area_file_with_a_repeated_entry_fails PASSED [  5%]
test_an_entry_missing_a_label_fails[Contract] PASSED [  6%]
test_an_entry_missing_a_label_fails[Candidates] PASSED [  7%]
test_an_entry_missing_a_label_fails[Takes] PASSED [  8%]
test_an_entry_missing_a_label_fails[Departs] PASSED [ 10%]
test_an_entry_missing_a_label_fails[Placement] PASSED [ 11%]
test_an_entry_missing_a_label_fails[Inventory] PASSED [ 12%]
test_an_entry_missing_a_label_fails[Contract faults] PASSED [ 14%]
test_labels_out_of_order_or_repeated_fail PASSED [ 15%]
test_a_label_inside_a_list_item_counts_and_one_inside_a_sentence_does_not PASSED [ 16%]
test_a_field_with_nothing_after_its_label_fails_naming_the_entry_and_the_field[Contract-] PASSED [ 17%]
test_a_field_with_nothing_after_its_label_fails_naming_the_entry_and_the_field[Contract-   ] PASSED [ 19%]
test_a_field_with_nothing_after_its_label_fails_naming_the_entry_and_the_field[Contract-.] PASSED [ 20%]
test_a_field_with_nothing_after_its_label_fails_naming_the_entry_and_the_field[Contract--] PASSED [ 21%]
test_a_field_with_nothing_after_its_label_fails_naming_the_entry_and_the_field[Contract- ;. ] PASSED [ 23%]
test_a_field_with_nothing_after_its_label_fails_naming_the_entry_and_the_field[Contract-`] PASSED [ 24%]
test_a_field_with_nothing_after_its_label_fails_naming_the_entry_and_the_field[Takes-] PASSED [ 25%]
test_a_field_with_nothing_after_its_label_fails_naming_the_entry_and_the_field[Takes-   ] PASSED [ 26%]
test_a_field_with_nothing_after_its_label_fails_naming_the_entry_and_the_field[Takes-.] PASSED [ 28%]
test_a_field_with_nothing_after_its_label_fails_naming_the_entry_and_the_field[Takes--] PASSED [ 29%]
test_a_field_with_nothing_after_its_label_fails_naming_the_entry_and_the_field[Takes- ;. ] PASSED [ 30%]
test_a_field_with_nothing_after_its_label_fails_naming_the_entry_and_the_field[Takes-`] PASSED [ 32%]
test_a_field_with_nothing_after_its_label_fails_naming_the_entry_and_the_field[Departs-] PASSED [ 33%]
test_a_field_with_nothing_after_its_label_fails_naming_the_entry_and_the_field[Departs-   ] PASSED [ 34%]
test_a_field_with_nothing_after_its_label_fails_naming_the_entry_and_the_field[Departs-.] PASSED [ 35%]
test_a_field_with_nothing_after_its_label_fails_naming_the_entry_and_the_field[Departs--] PASSED [ 37%]
test_a_field_with_nothing_after_its_label_fails_naming_the_entry_and_the_field[Departs- ;. ] PASSED [ 38%]
test_a_field_with_nothing_after_its_label_fails_naming_the_entry_and_the_field[Departs-`] PASSED [ 39%]
test_a_field_with_nothing_after_its_label_fails_naming_the_entry_and_the_field[Placement-] PASSED [ 41%]
test_a_field_with_nothing_after_its_label_fails_naming_the_entry_and_the_field[Placement-   ] PASSED [ 42%]
test_a_field_with_nothing_after_its_label_fails_naming_the_entry_and_the_field[Placement-.] PASSED [ 43%]
test_a_field_with_nothing_after_its_label_fails_naming_the_entry_and_the_field[Placement--] PASSED [ 44%]
test_a_field_with_nothing_after_its_label_fails_naming_the_entry_and_the_field[Placement- ;. ] PASSED [ 46%]
test_a_field_with_nothing_after_its_label_fails_naming_the_entry_and_the_field[Placement-`] PASSED [ 47%]
test_a_field_with_nothing_after_its_label_fails_naming_the_entry_and_the_field[Inventory-] PASSED [ 48%]
test_a_field_with_nothing_after_its_label_fails_naming_the_entry_and_the_field[Inventory-   ] PASSED [ 50%]
test_a_field_with_nothing_after_its_label_fails_naming_the_entry_and_the_field[Inventory-.] PASSED [ 51%]
test_a_field_with_nothing_after_its_label_fails_naming_the_entry_and_the_field[Inventory--] PASSED [ 52%]
test_a_field_with_nothing_after_its_label_fails_naming_the_entry_and_the_field[Inventory- ;. ] PASSED [ 53%]
test_a_field_with_nothing_after_its_label_fails_naming_the_entry_and_the_field[Inventory-`] PASSED [ 55%]
test_a_field_with_nothing_after_its_label_fails_naming_the_entry_and_the_field[Contract faults-] PASSED [ 56%]
test_a_field_with_nothing_after_its_label_fails_naming_the_entry_and_the_field[Contract faults-   ] PASSED [ 57%]
test_a_field_with_nothing_after_its_label_fails_naming_the_entry_and_the_field[Contract faults-.] PASSED [ 58%]
test_a_field_with_nothing_after_its_label_fails_naming_the_entry_and_the_field[Contract faults--] PASSED [ 60%]
test_a_field_with_nothing_after_its_label_fails_naming_the_entry_and_the_field[Contract faults- ;. ] PASSED [ 61%]
test_a_field_with_nothing_after_its_label_fails_naming_the_entry_and_the_field[Contract faults-`] PASSED [ 62%]
test_the_actuators_entry_needs_a_receipts_part_in_each_field[Candidates] PASSED [ 64%]
test_the_actuators_entry_needs_a_receipts_part_in_each_field[Takes] PASSED [ 65%]
test_the_actuators_entry_needs_a_receipts_part_in_each_field[Departs] PASSED [ 66%]
test_a_field_or_receipts_part_with_only_markup_is_empty_and_with_text_beside_it_is_not[<!-- TODO -->] PASSED [ 67%]
test_a_field_or_receipts_part_with_only_markup_is_empty_and_with_text_beside_it_is_not[<!--\nTODO\n-->] PASSED [ 69%]
test_a_field_or_receipts_part_with_only_markup_is_empty_and_with_text_beside_it_is_not[<br>] PASSED [ 70%]
test_a_field_or_receipts_part_with_only_markup_is_empty_and_with_text_beside_it_is_not[<b></b>] PASSED [ 71%]
test_a_field_or_receipts_part_with_only_markup_is_empty_and_with_text_beside_it_is_not[&nbsp;] PASSED [ 73%]
test_a_field_or_receipts_part_with_only_markup_is_empty_and_with_text_beside_it_is_not[&#160; <i> </i>] PASSED [ 74%]
test_the_actuators_receipts_part_may_not_be_empty[-Candidates] PASSED [ 75%]
test_the_actuators_receipts_part_may_not_be_empty[-Takes] PASSED [ 76%]
test_the_actuators_receipts_part_may_not_be_empty[-Departs] PASSED [ 78%]
test_the_actuators_receipts_part_may_not_be_empty[ -Candidates] PASSED [ 79%]
test_the_actuators_receipts_part_may_not_be_empty[ -Takes] PASSED [ 80%]
test_the_actuators_receipts_part_may_not_be_empty[ -Departs] PASSED [ 82%]
test_the_actuators_receipts_part_may_not_be_empty[ .-Candidates] PASSED [ 83%]
test_the_actuators_receipts_part_may_not_be_empty[ .-Takes] PASSED [ 84%]
test_the_actuators_receipts_part_may_not_be_empty[ .-Departs] PASSED [ 85%]
test_a_receipts_table_with_no_data_row_fails_though_another_table_has_rows PASSED [ 87%]
test_entry_problems_report_each_fault_with_the_entrys_name_in_front[a label missing from the entry] PASSED [ 88%]
test_entry_problems_report_each_fault_with_the_entrys_name_in_front[a missing path in Contract] PASSED [ 89%]
test_entry_problems_report_each_fault_with_the_entrys_name_in_front[a bad Read date in Candidates] PASSED [ 91%]
test_entry_problems_report_each_fault_with_the_entrys_name_in_front[a placement outside the five] PASSED [ 92%]
test_entry_problems_report_each_fault_with_the_entrys_name_in_front[an inventory with no verdict] PASSED [ 93%]
test_entry_problems_report_each_fault_with_the_entrys_name_in_front[a Contract faults value that is no id] PASSED [ 94%]
test_entry_problems_report_each_fault_with_the_entrys_name_in_front[the actuator without a Receipts part] PASSED [ 96%]
test_the_slots_file_holds_the_entries_of_all_seven_slots_in_form PASSED [ 97%]
test_the_hookups_file_has_one_entry_for_each_hookup_in_the_one_form PASSED [ 98%]
test_the_gaps_file_has_one_entry_for_each_gap_and_each_entry_is_in_form PASSED [100%]

78 passed, 121 deselected in <secs>s
```

```text
$ uv run --frozen python -I pc_counts.py r2
entries by area file:
  slots.md: 7 entries; area_problems []
  hookups.md: 3 entries; area_problems []
  gaps.md: 4 entries; area_problems []
entries: 14 ; the seven labels: ['Contract', 'Candidates', 'Takes', 'Departs', 'Placement', 'Inventory', 'Contract faults']
entries whose labels are exactly the seven, in order: 14 of 14
empty fields: []
the actuator's Receipts parts (text after the label, in words):
  Candidates: parts 1, words [323], receipts_problems []
  Takes: parts 1, words [134], receipts_problems []
  Departs: parts 1, words [107], receipts_problems []
other entries with a Receipts label (none expected): []
```

The planted cases: `test_an_entry_missing_a_label_fails` (7 cases, `test:1090`, one per label), `test_labels_out_of_order_or_repeated_fail` (`test:1095`), `test_a_label_inside_a_list_item_counts_and_one_inside_a_sentence_does_not` (`test:1101`), `test_a_field_with_nothing_after_its_label_fails_naming_the_entry_and_the_field` (`test:1147`), `test_a_field_or_receipts_part_with_only_markup_is_empty_and_with_text_beside_it_is_not` (`test:1215`), `test_the_actuators_entry_needs_a_receipts_part_in_each_field` (`test:1202`), `test_the_actuators_receipts_part_may_not_be_empty` (`test:1232`), and the three area-file cases (`test:1073`, `test:1079`, `test:1085`). Since G, `receipts_problems` also fails a Receipts part whose table has a header and no data row, even when another table of the field has rows: `test_a_receipts_table_with_no_data_row_fails_though_another_table_has_rows` (`test:1292`). In the real record:

```text
$ uv run --frozen python -I pc_mutations.py   (the plants of R-2)
control: the real record, no plant: 0 problems
[R-2] plant: the oracle's Takes label removed
    problems: 1; first: oracle: missing label: Takes
[R-2] plant: the actuator's Takes loses its Receipts label
    problems: 1; first: actuator: Takes: the actuator's entry needs a part labelled Receipts
[R-2] plant: the sensor's Departs left empty
    problems: 1; first: sensor: Departs: is empty
[R-2] plant: the oracle's Departs label written as Takes (a repeated label)
    problems: 2; first: oracle: missing label: Departs
[R-2] plant: the oracle's entry removed from hookups.md
    problems: 2; first: missing entry: oracle
[R-2 (G)] plant: the actuator's Receipts table in Candidates cut to a bare header, the other table keeping its rows
    problems: 1; first: actuator: Candidates: the actuator's Receipts part has a table with no row
```

## R-3: a contract cites the paths it is stated from, every path exists, and it names no tool

Proof: `contract_problems` (`test:563`) reads the Contract field: at least one backticked path (`cited_paths`, `test:542`: a token with a slash or a known file extension, with its anchor or line suffix dropped, and neither a space nor `://` in it), and each exists in the repository (`path_problems`, `exists`, `test:557`, `test:531`; a path that climbs out of the repository or is absolute is refused). It runs inside the three area-file tests of R-2. Its planted cases: `test_a_path_that_does_not_exist_in_a_contract_fails` (`test:1154`), `test_a_contract_that_cites_no_path_fails` (`test:1161`) and the missing-path row of `test_entry_problems_report_each_fault_with_the_entrys_name_in_front` (`test:1357`).

```text
$ uv run --frozen pytest -v -p no:cacheprovider tests/scripts/test_research_record.py -k 'a_path_that_does_not_exist_in_a_contract or a_contract_that_cites_no_path or entry_problems_report_each_fault'

test_a_path_that_does_not_exist_in_a_contract_fails PASSED [ 11%]
test_a_contract_that_cites_no_path_fails PASSED [ 22%]
test_entry_problems_report_each_fault_with_the_entrys_name_in_front[a label missing from the entry] PASSED [ 33%]
test_entry_problems_report_each_fault_with_the_entrys_name_in_front[a missing path in Contract] PASSED [ 44%]
test_entry_problems_report_each_fault_with_the_entrys_name_in_front[a bad Read date in Candidates] PASSED [ 55%]
test_entry_problems_report_each_fault_with_the_entrys_name_in_front[a placement outside the five] PASSED [ 66%]
test_entry_problems_report_each_fault_with_the_entrys_name_in_front[an inventory with no verdict] PASSED [ 77%]
test_entry_problems_report_each_fault_with_the_entrys_name_in_front[a Contract faults value that is no id] PASSED [ 88%]
test_entry_problems_report_each_fault_with_the_entrys_name_in_front[the actuator without a Receipts part] PASSED [100%]

9 passed, 190 deselected in <secs>s
```

```text
$ uv run --frozen python -I pc_counts.py r3
entry                    cited paths  problems
world model                        6  []
rules                              7  []
roles                              6  []
metrics                            7  []
ledger                             8  []
playbooks                          3  []
couplings                         10  []
sensor                             6  []
actuator                           5  []
oracle                             7  []
the logs' interface                6  []
the image definition               3  []
CI/CD for games                    3  []
CA/CP for games                    3  []
paths cited in Contract fields, with repeats: 80
distinct paths: 20 ; all exist: True
(script, not the check) the gaps' Contract fields cite MISSION-3.md: {"the logs' interface": True, 'the image definition': True, 'CI/CD for games': True, 'CA/CP for games': True}
(script, not the check) the first sentence of the world model Contract: 'The specification has no contract for this slot (the code inventory, section 3, says the slot is to be added); it is stated here from the gl'
(script, not the check) the first sentence of the playbooks Contract: 'The specification has no contract for this slot (the code inventory, section 6, says there is no slot, no contract and no code, and that the'
(script, not the check) the first sentence of the couplings Contract: 'The specification has no contract for this slot (the code inventory, section 3, says the slot is to be added, and its section 6, row R-7, th'
the entries that say the specification has no contract (script, not the check):
  world model: The specification has no contract for this slot (the code inventory, section 3, says the slot is to be added); it is stated here from the glossary, `d...
  playbooks: The specification has no contract for this slot (the code inventory, section 6, says there is no slot, no contract and no code, and that the listing r...
  couplings: The specification has no contract for this slot (the code inventory, section 3, says the slot is to be added, and its section 6, row R-7, that the cou...
  the logs' interface: The specification has no contract for them; the nearest thing is the `verbose persistence` binding that the custodian supplies, which takes each event...
the index's fault ids (which the Contract faults fields are checked against): ['F1', 'F2', 'F3', 'F4', 'F5', 'F6']
```

All 14 Contract fields cite at least three paths (80 cited, 20 distinct, all existing). The four gaps cite `MISSION-3.md` (R-11, R-17, R-19 or G11, as the scope says for a gap). Where the specification has no contract the entry says so and states the contract from the glossary: **the world model's, the playbooks' and the couplings' entries each open with 'The specification has no contract for this slot'** (the first sentences are printed above; the couplings' entry opened differently in the first writing, and H changed it, on the ACE's call of 23:32, so that it says first that the specification has no contract for the slot and then that it has three-valued conditions and six named couplings), and the logs' interface says it of the logs. **That a contract names no tool is not read by the check**: a tool's name planted in a Contract field passes (the plant below). It is read by the whole-package review, as are the slots' statements.

```text
$ uv run --frozen python -I pc_mutations.py   (the plants of R-3)
control: the real record, no plant: 0 problems
[R-3] plant: a path in the world model's Contract that does not exist
    problems: 1; first: world model: Contract: path 'spec/logical/gone.py' does not exist
[R-3] plant: the CA/CP entry's Contract cites no path
    problems: 1; first: CA/CP for games: Contract: no path is cited
[R-3 (the review's, not the check's)] plant: a tool's name added to the world model's Contract
    problems: 0; first: -
```

## R-4: each candidate has its facts and its read date; an item with none says 'None found' with a trail of three places

Proof: `candidate_table_problems` (`test:251`: the five columns, no empty cell, since G a Link cell that holds a URL or a repository path (`LINK_PART`, `test:85`; parts joined by `;`, at least one must match), and a Read date that is a real calendar date written YYYY-MM-DD) and `candidates_problems` (`test:507`: a table with a candidate row, or 'None found' with a `Searched:` list of at least three places, `searched_lists`, `test:492`) on each Candidates field; the machine-learning section's candidates by `ml_problems` (`test:275`; R-7). They run inside the three area-file tests of R-2. The upkeep and licence cells are read only as non-empty.

```text
$ uv run --frozen pytest -v -p no:cacheprovider tests/scripts/test_research_record.py -k 'a_candidate_whose_read_date or a_candidate_table_with_other_columns or a_candidate_table_with_a_renamed or none_found_needs or candidates_with_neither or a_candidates_table_with_a_header or the_machine_learning_section_needs or a_candidate_row_whose_link_cell or a_link_cell_with_urls'

test_the_machine_learning_section_needs_four_dated_candidates PASSED [  5%]
test_a_candidate_whose_read_date_is_not_iso_fails[29 Dec 2026] PASSED [ 10%]
test_a_candidate_whose_read_date_is_not_iso_fails[2026-13-40] PASSED [ 15%]
test_a_candidate_whose_read_date_is_not_iso_fails[2026-12] PASSED [ 21%]
test_a_candidate_whose_read_date_is_not_iso_fails[] PASSED [ 26%]
test_a_candidate_whose_read_date_is_not_iso_fails[12/29/2026] PASSED [ 31%]
test_a_candidate_table_with_other_columns_or_cells_fails PASSED [ 36%]
test_a_candidate_table_with_a_renamed_column_fails PASSED [ 42%]
test_none_found_needs_a_searched_list_of_three_places PASSED [ 47%]
test_candidates_with_neither_a_table_nor_none_found_fail PASSED [ 52%]
test_a_candidates_table_with_a_header_and_no_rows_and_no_none_found_fails PASSED [ 57%]
test_a_candidate_row_whose_link_cell_is_not_a_link_fails[-] PASSED [ 63%]
test_a_candidate_row_whose_link_cell_is_not_a_link_fails[n/a] PASSED [ 68%]
test_a_candidate_row_whose_link_cell_is_not_a_link_fails[see the page] PASSED [ 73%]
test_a_candidate_row_whose_link_cell_is_not_a_link_fails[`-`] PASSED [ 78%]
test_a_link_cell_with_urls_or_a_repository_path_is_accepted[https://example.org/a ; https://example.org/b] PASSED [ 84%]
test_a_link_cell_with_urls_or_a_repository_path_is_accepted[`spec/logical/a.py`] PASSED [ 89%]
test_a_link_cell_with_urls_or_a_repository_path_is_accepted[notes/mission-3/research/README.md] PASSED [ 94%]
test_a_link_cell_with_urls_or_a_repository_path_is_accepted[`MISSION-3.md`] PASSED [100%]

19 passed, 180 deselected in <secs>s
```

```text
$ uv run --frozen python -I pc_counts.py r4
entry                    rows  dated  None found  candidate_problems
world model                 9      9       False  []
rules                       9      9       False  []
roles                      10     10       False  []
metrics                     7      7       False  []
ledger                      8      8       False  []
playbooks                   8      8       False  []
couplings                   9      9       False  []
sensor                      8      8       False  []
actuator                   11     11       False  []
oracle                      7      7       False  []
the logs' interface         8      8       False  []
the image definition       13     13       False  []
CI/CD for games            10     10       False  []
CA/CP for games             7      7       False  []
candidate rows in the fourteen entries: 124; with an ISO read date: 124
entries with 'None found': none
Searched: lists found in the fourteen entries: []
machine-learning section's candidates: 6 (the check needs 4); problems []
read dates: ['2026-12-29']
read dates in the entries: {'2026-12-29': 124}
(script, not the check) licence cell: {"no SPDX id: a standard's publisher, version and date": 32, 'an SPDX id (or NOASSERTION) in the licence cell': 92}
(script, not the check) rows whose licence cell says not read, not stated or not confirmed: 0 
(script, not the check) rows whose cell says what the page itself states about a licence ('states none', 'no licence' and the like): 16; of them with an SPDX id or NOASSERTION in the same cell: 14
(script, not the check) rows whose licence cell holds the word NOASSERTION: 13; each says where it looked and the date:
    rules: dd (binary decision diagrams) [GitHub API's value, beside a licence read] dated True, says where it looked True
    metrics: Potential games (Monderer and  [the licence itself] dated True, says where it looked True
    ledger: immudb [GitHub API's value, beside a licence read] dated True, says where it looked True
    ledger: Event sourcing (Martin Fowler' [the licence itself] dated True, says where it looked True
    couplings: Strong Kleene logic (Stanford  [the licence itself] dated True, says where it looked True
    actuator: Stripe: idempotent requests [the licence itself] dated True, says where it looked True
    actuator: Stripe: the saved response of  [the licence itself] dated True, says where it looked True
    oracle: JSON Schema [GitHub API's value, beside a licence read] dated True, says where it looked True
    oracle: gRPC [GitHub API's value, beside a licence read] dated True, says where it looked True
    oracle: SMT-LIB [the licence itself]   dated True, says where it looked True
    the logs' interface: JSON Lines [the licence itself] dated True, says where it looked True
    CI/CD for games: GitHub Actions [the licence itself] dated True, says where it looked True
    CI/CD for games: GitHub artifact attestations [the licence itself] dated True, says where it looked True
(script, not the check) rows whose Upkeep cell has no date (year and month at least): 24
    world model: RDF 1.1 Concepts and OWL 2 (ontolo   | Standards; the pages name no later edition (RDF 1.2 is not mentioned on the RDF 
    world model: SHACL (Shapes Constraint Language)   | Standard; the page names no successor
    world model: dataclasses (Python standard libra   | Ships with each Python release; the page documents 3.15.3 and shows no release d
    world model: SysML v2                             | Standard; the page lists no newer version
    rules: SCXML (State Chart XML)              | Standard; no later version on the page
    rules: DMN (Decision Model and Notation)    | Standard; one beta ahead of the formal version
    rules: XACML 3.0                            | Standard of 2013; the page names no later version
    roles: NIST SP 800-162, Guide to ABAC       | Final; no later update on the page
    roles: XACML 3.0                            | Standard of 2013; the page names no later version
    roles: OpenID Connect Core 1.0 (incorpora   | Standard; the one date on the page
    metrics: Potential games (Monderer and Shap   | A result of 1996; no upkeep applies
    metrics: Viability theory, through a second   | A body of theory the article dates from 1976; no upkeep applies
    ledger: Certificate Transparency: RFC 9162   | Standards of 2013 and 2021; no later version in the part read (the first 100,000
    sensor: IETF RFC 9334, Remote ATtestation    | Published January 2023 (the page gives no day); an architecture, not a wire form
    actuator: IETF RFC 9110, HTTP Semantics (con   | Published June 2022; a Standard
    actuator: Stripe: idempotent requests          | The page names API v1 and v2 and shows no date
    actuator: Stripe: the saved response of the    | The page shows no date
    the logs' interface: Python standard library: logging,    | Documentation for Python 3.15.3; the page shows no release date
    the logs' interface: The Twelve-Factor App: logs          | Page last updated 2017 (its own statement)
    the image definition: Containerfile(5)                     | The page shows no date; it says the file has the same syntax as a Dockerfile and
    the image definition: Docker: building best practices      | The page shows no date
    CI/CD for games: GitHub artifact attestations         | The page shows no date; it names the action `actions/attest@v4`
    CI/CD for games: Semantic Versioning                  | The page shows no release date
    CA/CP for games: Common operational picture (practi   | The page shows no date; the term there is "operational", and the page does not m
```

In the real record 124 candidate rows (in the fourteen entries) have a Read date, all `2026-12-29`; **no entry says 'None found'**, so the trail check is exercised only by its planted cases (the check's guards of a bare 'None found' and of a trail of fewer than three places are proved red in R-11). Since G the Link cell of every row holds a URL or a repository path, and the planted cases are `test_a_candidate_row_whose_link_cell_is_not_a_link_fails` (4 cases, `test:1246`) and `test_a_link_cell_with_urls_or_a_repository_path_is_accepted` (4 cases, `test:1261`). **The licence cells, the first writing's flag 1, are closed by H** (the ACE's call of 23:32): the scan above finds **no cell that says the licence was 'not read', 'not stated' or 'not confirmed'** (the first writing found 33). The script's pattern finds an SPDX identifier or `NOASSERTION` in 92 licence cells; of the other 32, two hold the SPDX identifier `PostgreSQL` (which the pattern does not list) and 30 are a standard's publisher with its version and date, as the scope allows (I read that list). **13 cells hold the word `NOASSERTION`**, and each says where it looked and the date (the list above: the LICENSE file, the repository, the page's footer, GitHub's API, the registry; 2026-12-29): in 9 of them it is the licence itself (a page, a repository or a hosted service that states none), and in 4 it is the value GitHub's API reports beside a licence read from the repository's LICENSE file. 16 cells also say what the page itself states about a licence ('states none', 'no licence'); in every one the same cell gives the licence read elsewhere (an SPDX identifier, `NOASSERTION`, or for the two PostgreSQL rows the identifier `PostgreSQL` from the project's licence page). The upkeep cells: 24 hold no date; 14 of them are standards or papers (whose publisher cell holds the version and date, or for which the cell says no upkeep applies), and 10 are documentation pages whose cell says the page shows no date (nine) or gives the year of its own last update (the Twelve-Factor page); the cells are listed above. The check reads the licence and upkeep cells only as non-empty; the scan is the script's.

```text
$ uv run --frozen python -I pc_mutations.py   (the plants of R-4)
control: the real record, no plant: 0 problems
[R-4] plant: a Read date in the roles' candidates written '29 Dec 2026'
    problems: 1; first: roles: Candidates: NIST RBAC; ANSI/INCITS 359: Read date '29 Dec 2026' is not ISO (YYYY-MM-DD)
[R-4] plant: the sensor's Candidates replaced by a bare 'None found.'
    problems: 2; first: sensor: Candidates: 'None found' needs a `Searched:` list
[R-4] plant: the sensor's Candidates 'None found.' with two places searched
    problems: 2; first: sensor: Candidates: Searched lists 2 place(s), at least 3 are named
[R-4] plant: the sensor's Candidates a header with no row and no 'None found.'
    problems: 2; first: sensor: Candidates: the table has no candidate row and there is no 'None found.'
[R-4 (G)] plant: a Link cell, the sensor's first candidate's, replaced by '-'
    problems: 1; first: sensor: Candidates: SOSA/SSN (Semantic Sensor Network Ontology): the Link cell holds no URL and no repository path
[R-4 (G)] plant: a Link cell replaced by 'see the page'
    problems: 1; first: sensor: Candidates: SOSA/SSN (Semantic Sensor Network Ontology): the Link cell holds no URL and no repository path
[R-4 (a limit of the Link rule)] plant: a Link cell 'and/or' (two slash-joined words) is accepted as a repository path
    problems: 0; first: -
[R-4 (a limit of the Link rule)] plant: a Link cell '<its URL>; -' (a dash beside a real URL) is accepted, by design
    problems: 0; first: -
```

## R-5: placement is one of the five, with its reason; no named tool is placed in the core; no entry records a choice

Proof: `placement_problems` (`test:570`): the field begins with one of the five values (`PLACEMENTS`, `test:49`) and gives a reason of at least three words. Planted cases: `test_each_of_the_five_placements_passes` (5 cases, `test:1189`) and `test_a_placement_outside_the_five_or_without_a_reason_fails` (4 cases, `test:1197`).

```text
$ uv run --frozen pytest -v -p no:cacheprovider tests/scripts/test_research_record.py -k 'each_of_the_five_placements or a_placement_outside_the_five'

test_each_of_the_five_placements_passes[core] PASSED [ 11%]
test_each_of_the_five_placements_passes[component dependencies] PASSED [ 22%]
test_each_of_the_five_placements_passes[custodian's tooling] PASSED [ 33%]
test_each_of_the_five_placements_passes[adapter or image build] PASSED [ 44%]
test_each_of_the_five_placements_passes[template game, examples and test support] PASSED [ 55%]
test_a_placement_outside_the_five_or_without_a_reason_fails[`somewhere`; the reason is here.] PASSED [ 66%]
test_a_placement_outside_the_five_or_without_a_reason_fails[adapters; the reason is here.] PASSED [ 77%]
test_a_placement_outside_the_five_or_without_a_reason_fails[`core`] PASSED [ 88%]
test_a_placement_outside_the_five_or_without_a_reason_fails[`core`; ok] PASSED [100%]

9 passed, 190 deselected in <secs>s
```

```text
$ uv run --frozen python -I pc_counts.py r5
placement by entry (the value the Placement field begins with; the check requires one of the five and a reason):
  world model             component dependencies                    problems []
  rules                   component dependencies                    problems []
  roles                   component dependencies                    problems []
  metrics                 component dependencies                    problems []
  ledger                  custodian's tooling                       problems []
  playbooks               component dependencies                    problems []
  couplings               component dependencies                    problems []
  sensor                  component dependencies                    problems []
  actuator                component dependencies                    problems []
  oracle                  component dependencies                    problems []
  the logs' interface     core                                      problems []
  the image definition    adapter or image build                    problems []
  CI/CD for games         template game, examples and test support  problems []
  CA/CP for games         custodian's tooling                       problems []
count by value: {'component dependencies': 9, "custodian's tooling": 2, 'core': 1, 'adapter or image build': 1, 'template game, examples and test support': 1}
entries placed in the core: ["the logs' interface"]
(script, not the check) the core entries' Placement text, first 330 characters:
  the logs' interface: `core`, as the place of the emit seam that the contract needs: what the core must itself give is the record with its two clocks, the bounded line and no store (tests 1 to 5). What the seam is built on, a tool from the table or none, is for phase 3's trade study (G10, R-18); this entry names no tool for the core and records no ch
(script, not the check) entries whose Takes, Departs or Placement hold a choice word (choose, select, recommend, adopt, chosen): [("the logs' interface", 'Placement', 'chosen')]
    the logs' interface, Placement: ...entry names no tool for the core and records no choice. Where a tool would sit, if one is chosen: a standard-form exporter or a structured-logging library as a component's own depe...
```

Nine entries are placed in component dependencies, two in the custodian's tooling, and one each in the adapter or image build and in the template game, examples and test support; **one entry, the logs' interface, is placed in `core`**, which is the ACE's call of 21:03 on 29 Dec (`WP22-decisions.md`, 'Two of PM11's questions'): the core's own emit seam, with every named candidate placed outside it. The Placement field of that entry says the candidates are for phase 3 and its only choice word is in the sentence 'Where a tool would sit, if one is chosen', which records no choice. **'No named tool in the core' and 'no entry records a choice' are not read by the check**: a core placement whose reason names a tool, and a Takes that says 'We choose ...', both pass (the plants below). Both are read by the whole-package review, and the ACE has accepted them as the review's (`WP22-decisions.md`, 23:32); the script's choice-word search above is an aid to it.

```text
$ uv run --frozen python -I pc_mutations.py   (the plants of R-5)
control: the real record, no plant: 0 problems
[R-5] plant: the sensor's Placement a value outside the five
    problems: 1; first: sensor: Placement: must begin with one of core; component dependencies; custodian's tooling; adapter or image build; template game, examples and test support
[R-5] plant: the logs' interface's Placement 'core' with no reason
    problems: 1; first: the logs' interface: Placement: 'core' needs its reason
[R-5 (the review's, not the check's)] plant: the sensor's Placement is `core` and gives a reason that names a tool
    problems: 0; first: -
[R-5 (the review's, not the check's)] plant: the sensor's Takes becomes a choice
    problems: 0; first: -
```

## R-6: Inventory states the inventory's disposition with its paths, then 'confirmed' or 'changed'

Proof: `inventory_problems` (`test:582`): since G the field holds a backticked path or a quoted disposition (the first writing let a field with neither pass if it named a disposition and a verdict), each backticked path exists in the tree or at the commit it names (`<commit>:<path>`, for the first mission's files), one of the five dispositions (reuse, learn from, move, delete, gap) is named, and the field says `confirmed` or `changed`; `disposition_problems` (`test:354`) reads the index's 'Inventory dispositions changed' section against the entries (`README:86`: a table, or 'None changed.' and then no entry may say changed). Planted cases: `test_a_path_that_does_not_exist_in_an_inventory_field_fails` (`test:1165`), `test_an_inventory_path_may_be_read_at_a_commit_that_has_it` (`test:1170`), `test_an_inventory_field_without_a_disposition_or_a_verdict_fails` (`test:1180`), `test_an_inventory_with_no_path_and_no_quoted_disposition_fails` (5 cases, `test:1276`), `test_an_inventory_with_a_path_or_a_quoted_disposition_alone_is_accepted` (3 cases, `test:1288`), `test_the_dispositions_are_a_table_or_none_changed_and_never_both_ways_wrong` (`test:931`); the real-record test is `test_the_index_accounts_for_the_inventory_dispositions_the_research_changed` (`test:1459`).

```text
$ uv run --frozen pytest -v -p no:cacheprovider tests/scripts/test_research_record.py -k 'a_path_that_does_not_exist_in_an_inventory_field or an_inventory_path_may_be_read or an_inventory_field_without or an_inventory_with_no_path_and_no_quoted or an_inventory_with_a_path_or_a_quoted or the_dispositions_are_a_table or the_index_accounts_for_the_inventory_dispositions'

test_the_dispositions_are_a_table_or_none_changed_and_never_both_ways_wrong PASSED [  7%]
test_a_path_that_does_not_exist_in_an_inventory_field_fails PASSED [ 15%]
test_an_inventory_path_may_be_read_at_a_commit_that_has_it PASSED [ 23%]
test_an_inventory_field_without_a_disposition_or_a_verdict_fails PASSED [ 30%]
test_an_inventory_with_no_path_and_no_quoted_disposition_fails[reuse. confirmed.] PASSED [ 38%]
test_an_inventory_with_no_path_and_no_quoted_disposition_fails[gap. `changed`.] PASSED [ 46%]
test_an_inventory_with_no_path_and_no_quoted_disposition_fails[learn from; confirmed] PASSED [ 53%]
test_an_inventory_with_no_path_and_no_quoted_disposition_fails[gap R-1. confirmed.] PASSED [ 61%]
test_an_inventory_with_no_path_and_no_quoted_disposition_fails[gap G1 changed] PASSED [ 69%]
test_an_inventory_with_a_path_or_a_quoted_disposition_alone_is_accepted[reuse `spec/logical/a.py`; `confirmed`.] PASSED [ 76%]
test_an_inventory_with_a_path_or_a_quoted_disposition_alone_is_accepted[reuse; `confirmed`; the inventory says 'the potential is the core'.] PASSED [ 84%]
test_an_inventory_with_a_path_or_a_quoted_disposition_alone_is_accepted[learn from; `confirmed`; the inventory says "a seed".] PASSED [ 92%]
test_the_index_accounts_for_the_inventory_dispositions_the_research_changed PASSED [100%]

13 passed, 186 deselected in <secs>s
```

```text
$ uv run --frozen python -I pc_counts.py r6
entry                    paths  dispositions named                         confirmed changed  problems
world model                  7  gap, learn from, move                         1       0  []
rules                       12  delete, learn from, reuse                     1       0  []
roles                        7  learn from, move, reuse                       1       0  []
metrics                      8  learn from, move, reuse                       1       0  []
ledger                      11  delete, gap, learn from, move, reuse          1       0  []
playbooks                    3  gap, learn from, reuse                        1       0  []
couplings                    9  delete, gap, learn from                       1       0  []
sensor                      10  learn from, move, reuse                       2       0  []
actuator                     5  gap, move, reuse                              2       0  []
oracle                       9  move, reuse                                   1       0  []
the logs' interface          4  gap, learn from                               1       0  []
the image definition         4  gap, learn from, move                         1       0  []
CI/CD for games              5  gap, learn from, reuse                        1       0  []
CA/CP for games              5  gap, move, reuse                              1       0  []
entries with 'confirmed': 14 ; entries with the word 'changed': 0
disposition_problems (the dispositions section against the entries): []
each Inventory field states its verdict with the word 'confirmed' (the last such word):
  {'confirmed': 14}
```

All fourteen say `confirmed` and none says `changed`, and the index says 'None changed.' (0 rows), as the discoveries file says (no changed disposition). The inventory is a dated snapshot; the ACE's call of 20:45 (`WP22-decisions.md`) is that an entry quotes the inventory's disposition with its path and gives the current path where a part has moved. That each quoted disposition is the inventory's is read by the whole-package review.

```text
$ uv run --frozen python -I pc_mutations.py   (the plants of R-6)
control: the real record, no plant: 0 problems
[R-6 (G)] plant: the roles' Inventory 'reuse; confirmed.' (a disposition and a verdict, no path and no quoted disposition)
    problems: 2; first: roles: Inventory: needs a path in backticks or a quoted disposition
[R-6] plant: the roles' Inventory cites a path that does not exist
    problems: 2; first: roles: Inventory: path 'spec/logical/gone.py' does not exist
[R-6] plant: the roles' Inventory names no verdict
    problems: 2; first: roles: Inventory: neither confirmed nor changed
[R-6] plant: the oracle's Inventory says 'changed' while the index says 'None changed.'
    problems: 1; first: Inventory dispositions changed: 'None changed.', but the Inventory field of oracle says changed
```

## R-7: one section on the production machine-learning pipeline, naming both departures; an entry that draws on the analogy cites it

Proof: `ml_problems` (`test:275`): exactly one heading that names the machine-learning pipeline, and in its section a candidates table of at least four rows, each in the candidate form with an ISO read date. Planted cases: `test_a_second_machine_learning_section_fails` (`test:823`) and `test_the_machine_learning_section_needs_four_dated_candidates` (`test:829`); real: `test_the_index_has_one_machine_learning_section_with_dated_candidates` (`test:1385`).

```text
$ uv run --frozen pytest -v -p no:cacheprovider tests/scripts/test_research_record.py -k 'a_second_machine_learning_section or the_machine_learning_section_needs or the_index_has_one_machine_learning'

test_a_second_machine_learning_section_fails PASSED [ 33%]
test_the_machine_learning_section_needs_four_dated_candidates PASSED [ 66%]
test_the_index_has_one_machine_learning_section_with_dated_candidates PASSED [100%]

3 passed, 196 deselected in <secs>s
```

```text
$ uv run --frozen python -I pc_counts.py r7
headings that name the machine-learning pipeline: ['## The production machine-learning pipeline']
ml_problems: []
(script, not the check) the section's words for the two departures:
  'Actors are in the loop': True
  'dynamical system': True
  'not a computational DAG': True
  'directed acyclic graph': True
(script, not the check) entries that name the pipeline: ['world model', 'rules', 'roles', 'metrics', 'ledger', 'playbooks', 'couplings', 'sensor', 'actuator', 'oracle', 'CI/CD for games', 'CA/CP for games']
how an entry cites the section (the words around the first mention, 150 characters):
  world model: ...m the standards that validate facts. The record's one section on the production machine-learning pipeline (the index's section 'The production machine-learning pipeline') supp...
  rules: ...eclared parts and assembly checks come from the index's section 'The production machine-learning pipeline', cited and not restated. **Departs.** The rules keep admissibility...
  roles: ...es a default that fails safe (`default allow := false`). For the analogy to the machine-learning pipeline see the index's section 'The production machine-learning pipeline'; n...
  metrics: ...-Clause | 1.10.0 on 2026-12-09 (source in the index's section on the production machine-learning pipeline); the page read documents 1.10.0 | 2026-12-29 | | Hugging Face Evalua...
  ledger: ...of what ran with which inputs) is read in the index's section on the production machine-learning pipeline, and the experiment trackers that keep such records were not read her...
  playbooks: ...r may bring as a playbook's content. From the index's section on the production machine-learning pipeline: nothing; no pipeline part gives guidance to an actor. **Departs.**...
  couplings: ...-Clause | 1.10.0 on 2026-12-09 (source in the index's section on the production machine-learning pipeline); the page documents 1.10.0 | 2026-12-29 | Read already, and cited a...
  sensor: ...not streamed on a schedule to a consumer (the index's section on the production machine-learning pipeline names the same departure for data sources). **Placement.** `componen...
  actuator: ...l it completes, and the pipeline's graph (the index's section on the production machine-learning pipeline) has no actor to hand it back to. What a game does with a receipt tha...
  oracle: ...25-05-12; quiet since (the same signal as the index's section on the production machine-learning pipeline) | 2026-12-29 | | W3C Web of Things, Thing Description 1.1 (actions)...
  CI/CD for games: ...description (the index lists it as Q5). The record of CI/CD does not borrow the machine-learning pipeline's shape (see `README.md`, the section on the production machine-learn...
  CA/CP for games: ...self a departure from the goals (see `README.md`, the section on the production machine-learning pipeline). Where a game has no metrics it is unquantified and has no envelope,...
```

The section (`README:52`) has six candidates read on 2026-12-29 and, in its prose, the two departures: 'Actors are in the loop' and 'a game is a dynamical system (distributed control and a dynamic game), not a computational DAG'. Twelve entries name the section; the image definition and the logs' interface do not mention it. In three of the twelve (metrics, couplings, oracle) the mention is inside a candidates row and names the section as the source of a date or an upkeep signal; the first writing found two scikit-learn dates there that disagreed, which F closed (below). **That both departures are named, and that an entry which draws on the analogy cites the section, are not read by the check** (the plant below: removing the first departure passes); the whole-package review reads them, and the ACE has accepted them as the review's.

```text
$ uv run --frozen python -I pc_mutations.py   (the plants of R-7)
control: the real record, no plant: 0 problems
[R-7] plant: a second heading on the machine-learning pipeline in the index
    problems: 1; first: there must be one section on the production machine-learning pipeline, found 2
[R-7] plant: three of the six machine-learning candidates removed
    problems: 1; first: The production machine-learning pipeline: at least 4 candidates are read, found 3
[R-7 (the review's, not the check's)] plant: the machine-learning section no longer says actors are in the loop
    problems: 0; first: -
```

## R-8: the index lists each contract fault once; each entry's Contract faults is 'none' or names a row; `spec/` is unchanged

Proof: `discovery_problems` (`test:323`) on the 'Contract faults' table (`README:71`: columns `ID | Name | Date | Item | Contract path | What is wrong | Evidence | Proposed home`; a count line equal to the rows, unique ids `F<n>`, an ISO date, items among the fourteen, a proposed home that begins `phase 2`, `phase 3` or `package: `, every cited path existing, and a contract path cited); `binding_problems` (`test:377`: each entry's field names exactly the ids whose item it is) and `faults_problems` (`test:594`: `none` or ids that are rows); `fault_ids` (`test:305`); `reference_problems` (`test:391`: a question id in an entry is a row of 'New questions'). Real-record tests: `test:1449`, `test:1454`, `test:1459`, `test:1465`.

```text
$ uv run --frozen pytest -v -p no:cacheprovider tests/scripts/test_research_record.py -k 'fault_ids_are or a_good_faults_table or a_faults_row or faults_need_unique or contract_faults_naming or contract_faults_neither or an_id_that_is_no_row or each_entrys_contract_faults or the_index_lists_each_contract_fault or the_index_lists_each_new_question or new_questions_are_rows or the_dispositions_are_a_table or every_contract_faults_field or a_question_id_in_an_entry'

test_fault_ids_are_the_first_column_of_the_faults_table PASSED [  2%]
test_a_good_faults_table_passes_and_the_three_homes_and_two_items_are_accepted PASSED [  5%]
test_a_faults_row_with_a_bad_cell_fails[an id that is not F<number>] PASSED [  7%]
test_a_faults_row_with_a_bad_cell_fails[a date that is not ISO] PASSED [ 10%]
test_a_faults_row_with_a_bad_cell_fails[an item that is none of the fourteen] PASSED [ 12%]
test_a_faults_row_with_a_bad_cell_fails[one of two items that is none] PASSED [ 15%]
test_a_faults_row_with_a_bad_cell_fails[a contract path that is missing] PASSED [ 17%]
test_a_faults_row_with_a_bad_cell_fails[a contract path that is not cited] PASSED [ 20%]
test_a_faults_row_with_a_bad_cell_fails[an evidence path that is missing] PASSED [ 23%]
test_a_faults_row_with_a_bad_cell_fails[a home that is none of the three] PASSED [ 25%]
test_a_faults_row_with_a_bad_cell_fails[a home of phase 4] PASSED [ 28%]
test_a_faults_row_with_an_empty_cell_fails[0] PASSED [ 30%]
test_a_faults_row_with_an_empty_cell_fails[1] PASSED [ 33%]
test_a_faults_row_with_an_empty_cell_fails[2] PASSED [ 35%]
test_a_faults_row_with_an_empty_cell_fails[3] PASSED [ 38%]
test_a_faults_row_with_an_empty_cell_fails[4] PASSED [ 41%]
test_a_faults_row_with_an_empty_cell_fails[5] PASSED [ 43%]
test_a_faults_row_with_an_empty_cell_fails[6] PASSED [ 46%]
test_a_faults_row_with_an_empty_cell_fails[7] PASSED [ 48%]
test_faults_need_unique_ids_a_matching_count_and_the_columns PASSED [ 51%]
test_new_questions_are_rows_with_q_ids_and_the_same_cells_checked PASSED [ 53%]
test_the_dispositions_are_a_table_or_none_changed_and_never_both_ways_wrong PASSED [ 56%]
test_each_entrys_contract_faults_names_the_faults_of_its_item_and_no_others PASSED [ 58%]
test_a_question_id_in_an_entry_must_be_a_row_of_the_new_questions_table PASSED [ 61%]
test_contract_faults_naming_none_or_ids_pass_before_the_table_has_rows[F1] PASSED [ 64%]
test_contract_faults_naming_none_or_ids_pass_before_the_table_has_rows[`F1`, `F2`] PASSED [ 66%]
test_contract_faults_naming_none_or_ids_pass_before_the_table_has_rows[none] PASSED [ 69%]
test_contract_faults_naming_none_or_ids_pass_before_the_table_has_rows[`none`] PASSED [ 71%]
test_contract_faults_naming_none_or_ids_pass_before_the_table_has_rows[`none`.] PASSED [ 74%]
test_contract_faults_neither_none_nor_an_id_fail[maybe] PASSED [ 76%]
test_contract_faults_neither_none_nor_an_id_fail[] PASSED [ 79%]
test_contract_faults_neither_none_nor_an_id_fail[`none`, `F1`] PASSED [ 82%]
test_contract_faults_neither_none_nor_an_id_fail[F] PASSED [ 84%]
test_contract_faults_neither_none_nor_an_id_fail[no fault found] PASSED [ 87%]
test_contract_faults_neither_none_nor_an_id_fail[F1 is wrong] PASSED [ 89%]
test_an_id_that_is_no_row_of_the_faults_table_fails_once_it_has_rows PASSED [ 92%]
test_the_index_lists_each_contract_fault_once_with_its_evidence_and_a_proposed_home PASSED [ 94%]
test_the_index_lists_each_new_question_once_with_its_evidence_and_a_proposed_home PASSED [ 97%]
test_every_contract_faults_field_names_the_faults_of_its_item_and_each_question_id_is_a_row PASSED [100%]

39 passed, 160 deselected in <secs>s
```

```text
$ uv run --frozen python -I pc_counts.py r8
contract-faults table: rows 6 shape []
discovery_problems: []
id  item                          home                        contract paths
F1  rules                         phase 3 (the contract shou  ['spec/logical/declarations.py', 'spec/logical/components.py']
F2  roles                         phase 3 (does permission v  ['spec/logical/declarations.py', 'spec/logical/components.py']
F3  sensor                        phase 3 (a contract correc  ['spec/functional/base.py']
F4  sensor, actuator              phase 3 (who vouches for a  ['spec/functional/base.py']
F5  the logs' interface           phase 3 (a contract correc  ['spec/logical/components.py', 'spec/functional/byoo.py', 'notes/mission-2/logical/boundaries.md']
F6  metrics                       phase 3 (refuse an undecla  ['spec/logical/declarations.py', 'spec/logical/components.py']
binding_problems: []
Contract faults field of each entry:
  world model             'none'
  rules                   'F1'
  roles                   'F2'
  metrics                 'F6'
  ledger                  'none'
  playbooks               'none'
  couplings               'none'
  sensor                  '`F3`, `F4`'
  actuator                '`F4`'
  oracle                  '`none`'
  the logs' interface     'F5'
  the image definition    'none'
  CI/CD for games         'none'
  CA/CP for games         'none'
each question id, and the entries whose text names it (script, not the check; the check requires only that a named id is a row):
  Q1: ['world model']
  Q2: ['actuator']
  Q3: ['oracle']
  Q4: ['CA/CP for games']
  Q5: ['CI/CD for games', 'CA/CP for games']
  Q6: ['metrics']
  Q7: ['ledger']
  Q8: ['couplings']
  Q9: ['playbooks']
each fault id named in entry fields (count of entries naming it): {'F1': 1, 'F2': 1, 'F3': 1, 'F4': 2, 'F5': 1, 'F6': 1}
entries with 'none': ['world model', 'ledger', 'playbooks', 'couplings', 'oracle', 'the image definition', 'CI/CD for games', 'CA/CP for games']
faults_problems of each entry: none
```

Six faults, F1 to F6, each with its item, its contract paths and a proposed home of phase 3 (with phase 2 pressing four of them); F4 names two items and is named by both entries (sensor and actuator), which the binding check expects. Eight entries say `none`. All nine question ids, Q1 to Q9, are named in the text of at least one entry (the script's search above; the first writing's review had found Q2, Q4 and Q5 in none, which F closed; the check requires only that a question id an entry names is a row). The fault's substance (that each is a fault, and that its evidence bears it) is read by the whole-package review.

```text
$ uv run --frozen python -I pc_mutations.py   (the plants of R-8)
control: the real record, no plant: 0 problems
[R-8] plant: the sensor's Contract faults drops F4
    problems: 1; first: sensor: Contract faults names ['F3'], the index lists ['F3', 'F4'] for it
[R-8] plant: an entry names F9, which is no row
    problems: 2; first: ledger: Contract faults: F9 is no row of the index's table
[R-8] plant: F6's row removed from the contract-faults table
    problems: 3; first: metrics: Contract faults: F6 is no row of the index's table
[R-8] plant: F1's proposed home written 'later'
    problems: 1; first: Contract faults: F1: the proposed home must begin 'phase 2', 'phase 3' or 'package: '
[R-8] plant: F1's contract path does not exist
    problems: 1; first: Contract faults: F1: Contract path: path 'spec/logical/gone.py' does not exist
```

`spec/` is unchanged over the whole package: the diff from the base to the head, over `spec/` and over every forbidden path of R-12, is empty.

```text
$ git diff --stat 2795ac80 fcd375f7 -- spec/ pyproject.toml uv.lock mkdocs.yml docs/ .github/
(end of output; 0 lines)
$ git diff --stat 2795ac80 fcd375f7 -- spec/
(end of output; 0 lines)
$ git diff --stat 2795ac80 fcd375f7 | tail -20   (the whole package)
 notes/mission-3/research/slots.md         |  259 +++++
 tests/scripts/test_research_record.py     | 1483 +++++++++++++++++++++++++++++
 work-packages/MISSION-3-decisions.md      |    1 +
 work-packages/WP22-decisions.md           |   14 +
 work-packages/WP22-discoveries.md         |   23 +
 work-packages/WP22-progress.md            |   59 ++
 work-packages/board.md                    |   13 +-
 work-packages/briefs/BRIEF-TEMPLATE.txt   |    2 +-
 work-packages/briefs/pm10-handover.md     |    2 +
 work-packages/briefs/wp22-area-common.txt |   11 +
 work-packages/briefs/wp22-f-brief.txt     |   19 +
 work-packages/briefs/wp22-g-brief.txt     |   10 +
 work-packages/briefs/wp22-h-brief.txt     |   10 +
 work-packages/briefs/wp22-pc-brief.txt    |   16 +
 work-packages/briefs/wp22-u0b-brief.txt   |   10 +
 work-packages/briefs/wp22-u4-brief.txt    |   11 +
 work-packages/briefs/wp22-u5-brief.txt    |   13 +
 work-packages/briefs/wp22-u6-brief.txt    |   13 +
 work-packages/driver-log.md               |   21 +
 22 files changed, 2450 insertions(+), 2 deletions(-)
```

## R-9: sources are public, and the index says that no private source was opened

Proof: `sources_problems` (`test:294`): the Sources section holds the one statement, 'No private source was read; text read from the web or a clone was taken as data; reference clones were read by file reads only', and nothing else. Planted case `test_sources_hold_the_statement_and_nothing_else` (`test:835`); real: `test_the_index_states_its_sources_once_and_in_the_one_form` (`test:1389`).

```text
$ uv run --frozen pytest -v -p no:cacheprovider tests/scripts/test_research_record.py -k 'sources_hold or the_index_states_its_sources'

test_sources_hold_the_statement_and_nothing_else PASSED [ 50%]
test_the_index_states_its_sources_once_and_in_the_one_form PASSED [100%]

2 passed, 197 deselected in <secs>s
```

```text
$ uv run --frozen python -I pc_counts.py r9
sources_problems: []
Sources section: 'No private source was read; text read from the web or a clone was taken as data; reference clones were read by file reads only.'
the statement the check requires: 'No private source was read; text read from the web or a clone was taken as data; reference clones were read by file reads only.'
```

The check reads the statement; **that it is true is not something a check can read**. It is read by the whole-package review of the record and of each unit's report. The ACE's condition (no private repository, proposal or note named even as not opened) is the reason the statement is the generic one; this document names none.

```text
$ uv run --frozen python -I pc_mutations.py   (the plants of R-9)
control: the real record, no plant: 0 problems
[R-9] plant: a sentence added to the Sources section
    problems: 1; first: Sources must hold only: No private source was read; text read from the web or a clone was taken as data; reference clones were read by file reads only.
[R-9] plant: the Sources statement's last clause dropped
    problems: 1; first: Sources must hold only: No private source was read; text read from the web or a clone was taken as data; reference clones were read by file reads only.
```

## R-10: the record uses the glossary's words

The check has **no vocabulary step**. What it fixes by data are the glossary's words for the fourteen items and the section titles of the index (`ITEMS`, `SECTIONS`), and its quotation check (below) keeps the words in quotation marks apart from byoo's own prose; it does not search for any word of the glossary's section 8 or any name of section 9. R-10 is read by the fresh vocabulary review, which is the whole-package review's: its result is in `WP22-progress.md` (23:15: pass with fixes, among them 'assessment', 'outcome' and 'agent' used wrongly at about eight places; 23:55: F made the R-10 items). This document did not re-read the vocabulary and claims no more than those rows say.

## R-11: D-5's check is green on the record and has a planted case, red before green, for each fault D-5 names

Proof: the check is green on the record at the head (the whole run, above: 199 passed); the check is 1,483 lines (`test:1` to `test:1483`: the checks `test:198` to `test:650`, the small texts `test:652` to `test:760`, the planted cases `test:762` to `test:1362`, the real-record tests `test:1364` to `test:1483`). The faults D-5 names are a missing or repeated item, a missing field, a candidate without its date, a bare 'None found', and a cited path that does not exist; each has planted cases (R-1 to R-4 above), and the ACE's calls of 20:52 and 21:35 added an empty field and a candidate-less table (the guards of U0b), and the ACE's call of 23:12 added the three holes of the whole-package review, closed by G: a Link cell that links nothing, an Inventory with no path and no quoted disposition, a Receipts table with no data row. **The red run is reproduced here at the final head**: each guard was disabled in a copy of the check, one at a time, and its planted cases were run on the copy; the planted cases of each guard went red, and passed on the unbroken copy (`pc_checkmutants.py`; the copy is made in a temporary folder and the repository's file is never changed). 28 guards were disabled, the three of G among them (a Link cell, an Inventory, a Receipts table, whose planted cases are in R-2, R-4 and R-6 above), and each fault D-5 names: a missing item, a repeated item, a missing field, a candidate without its date, a bare 'None found' (and a trail of fewer than three places), and a cited path that does not exist. The three holes are also planted in the real record (the plants marked G under R-2, R-4 and R-6): each is now reported, as it was not at the first writing's head.

```text
guard disabled                                      planted cases run, on the broken copy       
a missing item
    -k 'an_item_missing_from_the_items_table'
    unbroken copy: all pass; broken copy: 14 failed, 185 deselected
        red: test_an_item_missing_from_the_items_table_fails[world model]
        red: test_an_item_missing_from_the_items_table_fails[rules]
        red: test_an_item_missing_from_the_items_table_fails[roles]
        red: ... and 11 more
a repeated item
    -k 'a_repeated_item_fails'
    unbroken copy: all pass; broken copy: 1 failed, 198 deselected
        red: test_a_repeated_item_fails
a fifteenth item
    -k 'a_fifteenth_item_fails'
    unbroken copy: all pass; broken copy: 1 failed, 198 deselected
        red: test_a_fifteenth_item_fails
an item of the wrong kind
    -k 'a_wrong_kind_fails'
    unbroken copy: all pass; broken copy: 1 failed, 198 deselected
        red: test_a_wrong_kind_fails
the index's sections in order
    -k 'the_index_sections_must_stand_in_order'
    unbroken copy: all pass; broken copy: 1 failed, 198 deselected
        red: test_the_index_sections_must_stand_in_order
a missing label (field)
    -k 'an_entry_missing_a_label'
    unbroken copy: all pass; broken copy: 7 failed, 192 deselected
        red: test_an_entry_missing_a_label_fails[Contract]
        red: test_an_entry_missing_a_label_fails[Candidates]
        red: test_an_entry_missing_a_label_fails[Takes]
        red: ... and 4 more
an empty field
    -k 'a_field_with_nothing_after_its_label or a_field_or_receipts_part_with_only_markup'
    unbroken copy: all pass; broken copy: 18 failed, 24 passed, 157 deselected
        red: test_a_field_with_nothing_after_its_label_fails_naming_the_entry_and_the_field[Takes-]
        red: test_a_field_with_nothing_after_its_label_fails_naming_the_entry_and_the_field[Takes-   ]
        red: test_a_field_with_nothing_after_its_label_fails_naming_the_entry_and_the_field[Takes-.]
        red: ... and 15 more
a candidate's date not ISO
    -k 'a_candidate_whose_read_date_is_not_iso_fails'
    unbroken copy: all pass; broken copy: 5 failed, 194 deselected
        red: test_a_candidate_whose_read_date_is_not_iso_fails[29 Dec 2026]
        red: test_a_candidate_whose_read_date_is_not_iso_fails[2026-13-40]
        red: test_a_candidate_whose_read_date_is_not_iso_fails[2026-12]
        red: ... and 2 more
a bare 'None found'
    -k 'none_found_needs_a_searched_list'
    unbroken copy: all pass; broken copy: 1 failed, 198 deselected
        red: test_none_found_needs_a_searched_list_of_three_places
a trail of fewer than three places
    -k 'none_found_needs_a_searched_list'
    unbroken copy: all pass; broken copy: 1 failed, 198 deselected
        red: test_none_found_needs_a_searched_list_of_three_places
a candidates table with no row
    -k 'a_candidates_table_with_a_header_and_no_rows'
    unbroken copy: all pass; broken copy: 1 failed, 198 deselected
        red: test_a_candidates_table_with_a_header_and_no_rows_and_no_none_found_fails
a cited path that does not exist
    -k 'a_path_that_does_not_exist_in_a_contract or a_path_that_does_not_exist_in_an_inventory_field'
    unbroken copy: all pass; broken copy: 2 failed, 197 deselected
        red: test_a_path_that_does_not_exist_in_a_contract_fails
        red: test_a_path_that_does_not_exist_in_an_inventory_field_fails
a contract that cites no path
    -k 'a_contract_that_cites_no_path'
    unbroken copy: all pass; broken copy: 1 failed, 198 deselected
        red: test_a_contract_that_cites_no_path_fails
the actuator's Receipts part
    -k 'the_actuators_entry_needs_a_receipts_part'
    unbroken copy: all pass; broken copy: 3 failed, 196 deselected
        red: test_the_actuators_entry_needs_a_receipts_part_in_each_field[Candidates]
        red: test_the_actuators_entry_needs_a_receipts_part_in_each_field[Takes]
        red: test_the_actuators_entry_needs_a_receipts_part_in_each_field[Departs]
a placement with no reason
    -k 'a_placement_outside_the_five_or_without_a_reason_fails'
    unbroken copy: all pass; broken copy: 2 failed, 2 passed, 195 deselected
        red: test_a_placement_outside_the_five_or_without_a_reason_fails[`core`]
        red: test_a_placement_outside_the_five_or_without_a_reason_fails[`core`; ok]
an inventory with no verdict
    -k 'an_inventory_field_without_a_disposition_or_a_verdict_fails'
    unbroken copy: all pass; broken copy: 1 failed, 198 deselected
        red: test_an_inventory_field_without_a_disposition_or_a_verdict_fails
a fault id that is no row
    -k 'an_id_that_is_no_row_of_the_faults_table'
    unbroken copy: all pass; broken copy: 1 failed, 198 deselected
        red: test_an_id_that_is_no_row_of_the_faults_table_fails_once_it_has_rows
an entry naming the wrong faults
    -k 'each_entrys_contract_faults_names_the_faults_of_its_item'
    unbroken copy: all pass; broken copy: 1 failed, 198 deselected
        red: test_each_entrys_contract_faults_names_the_faults_of_its_item_and_no_others
'None changed.' against an entry that says changed
    -k 'the_dispositions_are_a_table_or_none_changed'
    unbroken copy: all pass; broken copy: 1 failed, 198 deselected
        red: test_the_dispositions_are_a_table_or_none_changed_and_never_both_ways_wrong
a second machine-learning section
    -k 'a_second_machine_learning_section_fails'
    unbroken copy: all pass; broken copy: 1 failed, 198 deselected
        red: test_a_second_machine_learning_section_fails
fewer than four machine-learning candidates
    -k 'the_machine_learning_section_needs_four_dated_candidates'
    unbroken copy: all pass; broken copy: 1 failed, 198 deselected
        red: test_the_machine_learning_section_needs_four_dated_candidates
the Sources statement
    -k 'sources_hold_the_statement'
    unbroken copy: all pass; broken copy: 1 failed, 198 deselected
        red: test_sources_hold_the_statement_and_nothing_else
a quotation absent from its entry
    -k 'a_listed_quotation_is_in_its_entry'
    unbroken copy: all pass; broken copy: 1 failed, 198 deselected
        red: test_a_listed_quotation_is_in_its_entry_with_a_source_url_the_entry_links
an unlisted quotation
    -k 'an_unlisted_quotation_of_four_words_or_more_fails'
    unbroken copy: all pass; broken copy: 1 failed, 198 deselected
        red: test_an_unlisted_quotation_of_four_words_or_more_fails_unless_it_is_byoos_own_text
a count line that is wrong
    -k 'the_count_of_other_spans or faults_need_unique_ids or a_listed_quotation_is_in_its_entry'
    unbroken copy: all pass; broken copy: 2 failed, 1 passed, 196 deselected
        red: test_faults_need_unique_ids_a_matching_count_and_the_columns
        red: test_a_listed_quotation_is_in_its_entry_with_a_source_url_the_entry_links
a Link cell that links nothing
    -k 'a_candidate_row_whose_link_cell_is_not_a_link'
    unbroken copy: all pass; broken copy: 4 failed, 195 deselected
        red: test_a_candidate_row_whose_link_cell_is_not_a_link_fails[-]
        red: test_a_candidate_row_whose_link_cell_is_not_a_link_fails[n/a]
        red: test_a_candidate_row_whose_link_cell_is_not_a_link_fails[see the page]
        red: ... and 1 more
an Inventory with no path and no quoted disposition
    -k 'an_inventory_with_no_path_and_no_quoted_disposition'
    unbroken copy: all pass; broken copy: 5 failed, 194 deselected
        red: test_an_inventory_with_no_path_and_no_quoted_disposition_fails[reuse. confirmed.]
        red: test_an_inventory_with_no_path_and_no_quoted_disposition_fails[gap. `changed`.]
        red: test_an_inventory_with_no_path_and_no_quoted_disposition_fails[learn from; confirmed]
        red: ... and 2 more
a Receipts table with no data row
    -k 'a_receipts_table_with_no_data_row'
    unbroken copy: all pass; broken copy: 1 failed, 198 deselected
        red: test_a_receipts_table_with_no_data_row_fails_though_another_table_has_rows
28 guards disabled one at a time; the planted cases of each went red.
```

The units' own red runs are in their reports; they cannot be reproduced from the final state, and this run replaces them with one that can. The faults D-5 names are also planted in the real record under R-1 to R-4 above (`pc_mutations.py`): a missing item, a repeated item, a missing label, a bad read date, a bare 'None found' and a nonexistent path each give a named problem. The size of each unit's test diff is in the table under R-12.

## R-12: research only; units of about 600 lines; test first; fresh reviews; `scripts/check.sh --full` and CI green; no AI attribution

Proof, from the history. The merges of the package (`pc_git.py`): U0 `e9da2a24`, U1 `00059b9a`, U2 `f535e85a` (the gate's merge of `dev` into the unit's merge `1fe83b53`: `f535e85a` is the commit `dev` took, and the unit's own change is its first parent's diff, so both are shown), U3 `c7895ddf`, U0b `3095e45d`, U4 `49b5abda`, U5 `8713ba20`, U6 `e3299e0e`, and since the first writing F `1c72b7b3` (the prose fixes of the whole-package reviews), G `d4cff7eb` (the form check's three guards) and H `fcd375f7` (the licences and the couplings contract).

```text
$ git log --format="%h %p | %s" -1 <each merge>
e9da2a24 2795ac80 33d95323 | Merge the research record's index and its form check (U0)
00059b9a e34648b2 4b877c49 | Merge the research record's first three slots (U1)
1fe83b53 00059b9a 441d12d6 | Merge the research record's hookups (U2)
f535e85a 1fe83b53 611d6d74 | Merge branch 'dev' into gate-WP22-U2
c7895ddf f535e85a 50bd6ac7 | Merge the research record's gaps (U3)
3095e45d 76349a53 4cc79915 | Merge the form check's three guards (U0b)
49b5abda 858c5f8b 110735fd | Merge the research record's last four slots (U4)
8713ba20 b0cf6056 c2281ff1 | Merge the index's tables of discoveries, its quotations and the vocabulary review (U5)
e3299e0e 9d298600 6e765675 | Merge every quotation of the record checked against its page (U6)
1c72b7b3 c62f203d 6962aa8d | Merge the prose fixes of the whole-package reviews (F)
d4cff7eb 704522f6 5675190d | Merge the form check's three holes closed: a link cell, an Inventory, a Receipts table (G)
fcd375f7 85bfb13e 992b572a | Merge no licence left unread, and the couplings contract stated from the glossary (H)
$ git log --oneline --first-parent 2795ac80..fcd375f7 | wc -l
52
$ git log --oneline 2795ac80..fcd375f7 | wc -l
88
```

For each merge, `git diff --stat <merge>^1 <merge>` (the unit as `dev` received it), then the classes of its files (`pc_git.py`: the blast radius of the scope is `notes/mission-3/research/`, the check's file, the PM's `work-packages/WP22-*.md`, `board.md`, `INDEX.md` and `briefs/`; forbidden are `spec/`, `pyproject.toml`, `uv.lock`, `mkdocs.yml`, `docs/` and `.github/`):

```text
$ git diff --stat e9da2a24^1 e9da2a24
 notes/mission-3/research/README.md    |  81 ++++
 tests/scripts/test_research_record.py | 839 ++++++++++++++++++++++++++++++++++
 2 files changed, 920 insertions(+)
$ git diff --stat 00059b9a^1 00059b9a
 notes/mission-3/research/slots.md     | 114 ++++++++++++++++++++++++++++++++++
 tests/scripts/test_research_record.py |  14 +++++
 2 files changed, 128 insertions(+)
$ git diff --stat 1fe83b53^1 1fe83b53
 notes/mission-3/research/hookups.md   | 133 ++++++++++++++++++++++++++++++++++
 tests/scripts/test_research_record.py |  14 ++++
 2 files changed, 147 insertions(+)
$ git diff --stat f535e85a^1 f535e85a
 work-packages/WP22-decisions.md        |  1 +
 work-packages/WP22-discoveries.md      |  2 +-
 work-packages/briefs/wp22-u4-brief.txt | 11 +++++++++++
 3 files changed, 13 insertions(+), 1 deletion(-)
$ git diff --stat c7895ddf^1 c7895ddf
 notes/mission-3/research/gaps.md      | 147 ++++++++++++++++++++++++++++++++++
 tests/scripts/test_research_record.py |  14 ++++
 2 files changed, 161 insertions(+)
$ git diff --stat 3095e45d^1 3095e45d
 tests/scripts/test_research_record.py | 65 ++++++++++++++++++++++++++++++++++-
 1 file changed, 64 insertions(+), 1 deletion(-)
$ git diff --stat 49b5abda^1 49b5abda
 notes/mission-3/research/slots.md     | 149 +++++++++++++++++++++++++++++++++-
 tests/scripts/test_research_record.py |   9 +-
 2 files changed, 152 insertions(+), 6 deletions(-)
$ git diff --stat 8713ba20^1 8713ba20
 notes/mission-3/research/README.md    | 117 ++++++++-
 notes/mission-3/research/gaps.md      |  10 +-
 notes/mission-3/research/hookups.md   |   8 +-
 notes/mission-3/research/slots.md     |  52 ++--
 tests/scripts/test_research_record.py | 472 +++++++++++++++++++++++++++++++++-
 5 files changed, 616 insertions(+), 43 deletions(-)
$ git diff --stat e3299e0e^1 e3299e0e
 notes/mission-3/research/README.md  | 122 +++++++++++++++++-------------------
 notes/mission-3/research/gaps.md    |   4 +-
 notes/mission-3/research/hookups.md |   2 +-
 notes/mission-3/research/slots.md   |  24 +++----
 4 files changed, 72 insertions(+), 80 deletions(-)
$ git diff --stat 1c72b7b3^1 1c72b7b3
 notes/mission-3/research/README.md  | 12 ++++++------
 notes/mission-3/research/gaps.md    | 14 +++++++-------
 notes/mission-3/research/hookups.md |  8 ++++----
 notes/mission-3/research/slots.md   | 38 ++++++++++++++++++-------------------
 4 files changed, 36 insertions(+), 36 deletions(-)
$ git diff --stat d4cff7eb^1 d4cff7eb
 tests/scripts/test_research_record.py | 76 ++++++++++++++++++++++++++++++++++-
 1 file changed, 75 insertions(+), 1 deletion(-)
$ git diff --stat fcd375f7^1 fcd375f7
 notes/mission-3/research/README.md  |  4 ++--
 notes/mission-3/research/gaps.md    | 30 +++++++++++++++---------------
 notes/mission-3/research/hookups.md | 12 ++++++------
 notes/mission-3/research/slots.md   | 36 ++++++++++++++++++------------------
 4 files changed, 41 insertions(+), 41 deletions(-)
```

```text
unit                      merge     first parent files forbidden outside  added removed test added non-blank test removed
U0                        e9da2a24  2795ac80       2         0       0    920       0        839       649            0
U1                        00059b9a  e34648b2       2         0       0    128       0         14        10            0
U2                        1fe83b53  00059b9a       2         0       0    147       0         14        10            0
U2 (gate, dev merged in)  f535e85a  1fe83b53       3         0       0     13       1          0         0            0
U3                        c7895ddf  f535e85a       2         0       0    161       0         14         9            0
U0b                       3095e45d  76349a53       1         0       0     64       1         64        52            1
U4                        49b5abda  858c5f8b       2         0       0    152       6          5         5            4
U5                        8713ba20  b0cf6056       5         0       0    616      43        468       380            4
U6                        e3299e0e  9d298600       4         0       0     72      80          0         0            0
F                         1c72b7b3  c62f203d       4         0       0     36      36          0         0            0
G                         d4cff7eb  704522f6       1         0       0     75       1         75        63            1
H                         fcd375f7  85bfb13e       4         0       0     41      41          0         0            0

the whole package, 2795ac80..fcd375f7: commits 88, authors ['Michael Zargham']
files changed from 2795ac80 to fcd375f7: 22; forbidden: []
files outside the scope's blast radius: ['work-packages/MISSION-3-decisions.md', 'work-packages/driver-log.md']
  work-packages/MISSION-3-decisions.md: 494e9fa4 Mission 3: the vocabulary step waits for the base (ACE)
  work-packages/driver-log.md: 4f90427f Driver log: step-back (ACE)
  work-packages/driver-log.md: 8c6f9a7e Driver log: a phase 4 input (ACE)
  work-packages/driver-log.md: 9f39696d Driver log: step-back (ACE)

commit messages with 'Co-Authored-By', 'generated by' or 'generated with' (case-insensitive): 0
added lines of the package's diff that hold those words: 1
     + - R-12: for each unit U0 to U6, `git diff --stat` of its merge's first-parent to the merge (`git diff --stat <merge>^1 <merge>`) with the files touc
lines of the check that name a package, unit or PM id: none
```

Each unit's merge touched only the record and the check (U0b one file, G one file, the check's; U6, F and H four files each, the record's), the gate's merge of `dev` into U2 (`f535e85a`) only the PM's and the ACE's records, and none touched a forbidden path; the whole package (88 commits to `fcd375f7`) touches 22 files, none forbidden, and the diff of the whole package over `spec/` and the forbidden paths is empty (above). Two files outside the scope's list were touched by the ACE's own commits (`work-packages/MISSION-3-decisions.md`, `work-packages/driver-log.md`), which the scope's reference-commit note says are not the package's, and no unit touched them. The sizes: U0 added 839 lines to the check (649 not blank) and 81 to the index, which the ACE accepted at 19:52 and 19:58 (`WP22-decisions.md`); U5 added 468 (380 not blank), within the guide; G added 75 lines to the check and removed 1 (76 changed, 63 added lines not blank; two commits), within the guide; the other units' test diffs are 0 to 64 lines. The rule of no package or unit id in a line added under `tests/` holds (the last line of the output above: none).

No attribution: zero commits with `Co-Authored-By` or `generated by` in the 88 commits of the package. The package's diff holds one added line with those words, in the PM's brief of this very unit (`work-packages/briefs/wp22-pc-brief.txt`), which tells the builder to search the log for them; it is the instruction and not an attribution:

```text
$ git log --format=%B 2795ac80..fcd375f7 | grep -i -c -E 'co-authored-by|generated by|generated with'
0
```

CI on `dev`. The five latest runs at the time of the refresh are all `success`; the latest, of H's merge `fcd375f7`, is the first row. The second command shows the runs of U6's merge and of the commit after it (the package's earlier last rows). The package's later merges F `1c72b7b3`, G `d4cff7eb` and H `fcd375f7` are among the five latest:

```text
$ gh run list --branch dev --limit 5
completed	success	Merge no licence left unread, and the couplings contract stated from …	CI	dev	push	52684643349	2m42s	2026-12-30T05:10:52Z
completed	success	WP22: F and G merged; H started (PM)	CI	dev	push	52681217434	4m5s	2026-12-30T04:44:12Z
completed	success	Merge the prose fixes of the whole-package reviews (F)	CI	dev	push	52681186237	2m15s	2026-12-30T04:43:58Z
completed	success	WP22: the package check's three flags (ACE)	CI	dev	push	52679751183	4m35s	2026-12-30T04:32:52Z
completed	success	Merge the form check's three holes closed: a link cell, an Inventory,…	CI	dev	push	52679708941	2m15s	2026-12-30T04:32:33Z
$ gh run list --branch dev --limit 20 | grep -E 'Merge every quotation|U6 merged'   (the runs of U6's merge and of the commit after it)
completed	success	WP22: U6 merged; the package check started (PM)	CI	dev	push	52675914557	3m52s	2026-12-30T04:03:59Z
completed	success	Merge every quotation of the record checked against its page (U6)	CI	dev	push	52675844272	2m14s	2026-12-30T04:03:26Z
```

`scripts/check.sh` (the fast checks) and the formatter, on the clean tree of the merge commit (the tree of `fcd375f7` with the first writing's two files):

```text
$ scripts/check.sh   (started Wed Dec 30 00:15:51 EST 2026)
==> tests
============ 3197 passed, 4 skipped, 6 xfailed
==> lint
All checks passed!
==> format
235 files already formatted
==> lock
==> attribution
==> crosswalk (docs/vocabulary/crosswalk/build.py)
==> vocabulary (scripts/check_vocabulary.py)
==> identifiers (scripts/check_vocabulary.py --identifiers)
check passed
exit 0
```

```text
$ uv run --frozen ruff format --check .
235 files already formatted
$ uv run --frozen ruff check .
All checks passed!
```

`scripts/check.sh --full` is under 'Held at acceptance' below.

## The package's discoveries: a pointer, not a copy

The count is 15: **6 contract faults** (F1 to F6), **0 changed dispositions**, **9 new questions** (Q1 to Q9), in the index at `README:71`, `README:86` and `README:94`, and in the PM's file `work-packages/WP22-discoveries.md`, whose rows the index's tables were written from (the script compares the two by item and finds them the same). By item and proposed home (`pc_counts.py disc`):

```text
$ uv run --frozen python -I pc_counts.py disc
Contract faults: rows 6, shape [], discovery_problems []
  id  item                              home
  F1  rules                             phase 3 (the contract should say whether a rule's condition may be undetermined and what follows); phase 2 can
  F2  roles                             phase 3 (does permission vary by stage, or does the rules slot alone hold the stage)
  F3  sensor                            phase 3 (a contract correction, R-15); phase 2 (two sensors on one variable press it)
  F4  sensor, actuator                  phase 3 (who vouches for a source and a receipt; the custodian's calibration)
  F5  the logs' interface               phase 3 (a contract correction through the chief engineer, R-15); phase 2 can press it
  F6  metrics                           phase 3 (refuse an undeclared range, or state the default); phase 2's examples press it
  by proposed home: {'phase 3': 6}
New questions: rows 9, shape [], discovery_problems []
  id  item                              home
  Q1  world model                       phase 3 (which slot holds how facts change); phase 2 presses it with a world that changes on its own
  Q2  actuator                          phase 3 (with the result-kinds change already in the inventory's row R-5); phase 2 (an emulated actuator that 
  Q3  oracle                            phase 3 (a check, or the custodian's provisioning rule)
  Q4  CA/CP for games                   phase 2 (the template game's CA/CP presses it), then phase 3
  Q5  CI/CD for games, CA/CP for games  package: the vocabulary package that writes the chief engineer's rulings of 29 Dec (a glossary-entry request t
  Q6  metrics                           phase 3 (a design question or a trade study)
  Q7  ledger                            phase 3 (a design question)
  Q8  couplings                         phase 3 (a design question)
  Q9  playbooks                         phase 3 (a design question), pressed by the full-game example in phase 2
  by proposed home: {'phase 3': 7, 'phase 2': 1, 'package': 1}
Inventory dispositions changed: begins 'None changed.': True ; count line: ['0 rows']
work-packages/WP22-discoveries.md rows: 15 {'fault': 6, 'question': 9}
(script, not the check) faults by item: file {'metrics': 1, 'roles': 1, 'rules': 1, 'sensor': 1, 'sensor, actuator': 1, "the logs' interface": 1} | index {'metrics': 1, 'roles': 1, 'rules': 1, 'sensor': 1, 'sensor, actuator': 1, "the logs' interface": 1} | same: True
(script, not the check) questions by item: file {'CA/CP for games': 1, 'CI/CD for games, CA/CP for games': 1, 'actuator': 1, 'couplings': 1, 'ledger': 1, 'metrics': 1, 'oracle': 1, 'playbooks': 1, 'world model': 1} | index {'CA/CP for games': 1, 'CI/CD for games, CA/CP for games': 1, 'actuator': 1, 'couplings': 1, 'ledger': 1, 'metrics': 1, 'oracle': 1, 'playbooks': 1, 'world model': 1} | same: True
```

| Item | Faults | Questions | Proposed home |
|---|---|---|---|
| rules | F1 | | phase 3 |
| roles | F2 | | phase 3 |
| sensor | F3, F4 | | phase 3 (phase 2 presses F3) |
| actuator | F4 | Q2 | phase 3 |
| the logs' interface | F5 | | phase 3 |
| metrics | F6 | Q6 | phase 3 |
| world model | | Q1 | phase 3 (phase 2 presses it) |
| oracle | | Q3 | phase 3 |
| ledger | | Q7 | phase 3 |
| couplings | | Q8 | phase 3 |
| playbooks | | Q9 | phase 3 (phase 2 presses it) |
| CA/CP for games | | Q4 | phase 2, then phase 3 |
| CI/CD for games, CA/CP for games | | Q5 | a package of its own: the vocabulary package (a glossary-entry request to the chief engineer) |

Seven questions and all six faults go to phase 3; one question goes first to phase 2 (Q4), one to the vocabulary package (Q5). The ACE places each at acceptance (`WP22-decisions.md`, 20:16). Eight entries say `none` in Contract faults (world model, ledger, playbooks, couplings, oracle, the image definition, CI/CD for games, CA/CP for games); the question ids appear in entries in prose, and the check requires each to be a row.

## The quotations: the facts

The index's 'Quotations' section (`README:112`) lists **53 rows**: text in quotation marks that an entry gives as the words of a candidate's page or of a standard, each with its source URL, its entry and where it was read. The check reads them by `quotation_problems` (`test:407`): the section's count line equals the rows; each row's quotation stands verbatim in the entry it names; its source URL is a link in that entry's Candidates field; no cell is empty. It also reads the other quotation marks: `unlisted_problems` (`test:448`) fails a quoted text of four words or more, outside the Inventory field, that is in no row and is not byoo's own text (found by `git grep` in the tree outside the record and the check, and in the first mission's tree at `f2d8fcec`: `own_text`, `test:434`); the section's second count, 'Not quotations', must equal the quoted spans left over (`other_spans`, `test:459`, `count_problems`, `test:312`). Real-record test: `test_every_quotation_in_the_record_is_listed_with_its_source_or_is_byoos_own_text` (`test:1473`).

```text
$ uv run --frozen pytest -v -p no:cacheprovider tests/scripts/test_research_record.py -k 'a_listed_quotation or spans_read or an_unlisted_quotation or the_count_of_other_spans or a_sentence_only_in_the_record or the_known_text or every_quotation_in_the_record'

test_a_listed_quotation_is_in_its_entry_with_a_source_url_the_entry_links PASSED [ 14%]
test_spans_read_single_and_double_quotes_and_not_apostrophes PASSED [ 28%]
test_an_unlisted_quotation_of_four_words_or_more_fails_unless_it_is_byoos_own_text PASSED [ 42%]
test_the_count_of_other_spans_is_what_the_listed_quotations_leave PASSED [ 57%]
test_a_sentence_only_in_the_record_or_in_this_check_is_not_byoos_own_text PASSED [ 71%]
test_the_known_text_is_byoos_own_text_outside_the_record_and_this_check PASSED [ 85%]
test_every_quotation_in_the_record_is_listed_with_its_source_or_is_byoos_own_text PASSED [100%]

7 passed, 192 deselected in <secs>s
```

```text
$ uv run --frozen python -I pc_counts.py quot
Quotations: rows 53, shape []
quotation_problems: []
by entry: {'couplings': 9, 'ledger': 10, 'metrics': 8, 'playbooks': 19, 'roles': 2, 'rules': 2, "the logs' interface": 1, 'world model': 2}
distinct source URLs: 31
'Where read' cell, by kind: {'read in full': 30, 'within the first 100,000 characters of a longer page': 22, "other: the repository's releases page, as fetched (the list shows n": 1}
by length: {'four words or more': 47, 'fewer than four words': 6}
unlisted_problems (spans of four words or more, in no row and none of byoo's own text): []
spans in the entries that are not a listed quotation (the 'Not quotations' count): 178 ; its count line problems: []
all quoted spans in the entries: 232 = listed 54 + others 178
the text of the 'Quotations' section before its table, and the 'Not quotations' paragraph, in words: [198, 2, 3, 2, 176]
```

**What the check does not do:** it does not fetch a page, so it cannot know that a listed quotation is on its page. That is the work of U6 and of the whole-package review. Every row was fetched in U6 and raw-read by U6's reviewer; the whole-package review reads every row again. This document does not claim more. The 'Where read' column of the rows says how much of each page was read: 30 rows a page read in full, 22 within the first 100,000 characters of a longer page, and one a releases page as fetched.

```text
$ uv run --frozen python -I pc_mutations.py   (the plants of Quotations)
control: the real record, no plant: 0 problems
[Quotations] plant: a listed quotation changed by one word in its entry
    problems: 3; first: Quotations: with formally defined meaning: the entry does not hold this text verbatim
[Quotations] plant: a quotation of five words added to the rules' Takes and listed nowhere
    problems: 2; first: rules: Takes: '<the planted text>' is in no Quotations row and is none of byoo's own text
[Quotations] plant: the Quotations count line says 52
    problems: 1; first: Quotations: the count line says 52, there are 53
[Quotations] plant: a quotation row's source URL is not a link in its entry
    problems: 1; first: Quotations: with formally defined meaning: the source URL is no link in the entry's Candidates
```

## The first writing's flags: what became of them

The first writing (at `e3299e0e`) flagged six things. State at `fcd375f7`:

1. **R-4, 33 licence cells 'not read'.** Closed by H (the ACE's call of 23:32): the scan under R-4 finds none that says not read, not stated or not confirmed; 13 cells hold `NOASSERTION`, each with where it looked and the date.
2. **Two unreconciled dates.** Closed by F. The index's machine-learning table and the metrics and couplings entries now give one date for scikit-learn 1.10.0, 2026-12-09, and the table says the dates are the PyPI JSON API's upload times (UTC); the DMN row's two statements are kept apart: the page's publication date (September 2026) and the document number `formal/25-12-02`, which 'is not used to date the version':

```text
$ uv run --frozen python -I pc_counts.py dates
the scikit-learn rows, their Upkeep cells:
  the index's machine-learning table: 'scikit-learn: Pipeline, ColumnTransformer, F': 1.10.0 on 2026-12-09; releases every few months (1.9.1 on 2026-09-10, 1.9.0 on 2026-06-02); the dates are the PyPI JSON API's upload times in UTC, rea
  the metrics entry: 'scikit-learn metrics and scorers': 1.10.0 on 2026-12-09 (source in the index's section on the production machine-learning pipeline); the page read documents 1.10.0
  the couplings entry: 'scikit-learn estimator API': 1.10.0 on 2026-12-09 (source in the index's section on the production machine-learning pipeline); the page documents 1.10.0
the dates given for scikit-learn 1.10.0 across those rows: ['2026-12-09']
the DMN row, Licence or publisher cell: OMG, version 1.6; the page gives its publication date as September 2026. Apart from that, the page gives the specification PDF's document number as formal/25-12-02, whose 25-12 reads as a December 2025 document number; it is not used to date the version. 1.7 i
the DMN row, Upkeep cell: Standard; one beta ahead of the formal version
```

3. **What the check does not read** (overlaps and section-6 rows, a tool in a Contract field, a tool in a core placement, a choice in Takes, the first departure of R-7): accepted by the ACE as the review's (23:32); named under 'Known limits'.
4. **No entry says 'None found'.** Unchanged; true at this head (R-4 output: 0 entries). That path of D-5 is proved by planted cases only.
5. **The couplings' entry** now opens with 'The specification has no contract for this slot' (H); the first sentence is printed under R-3.
6. **The units' red runs are not in the history.** Unchanged; the red run reproduced under R-11 is the evidence of this document, and the units' reports hold their own.

## Known limits of the form check

The check is a form check (D-5): it reads the form of the record and not its content, and it guards what it names. **Fourteen changes to the check's own code, in nine functions, leave all 199 tests green** (`pc_survivors.py`: each disabled in a copy of the check, the whole file run on the copy; 14 of 14 survive). They are branches of guards that work, which no planted case reaches; they are not defects of the record, and no real entry falls into them. The ACE reports them to the chief engineer as a deferral (`WP22-decisions.md`, the row of 23:12, which is on `dev` after this head), and there is no further round on the check for them. These are untested branches of guards that work, not defects. By name:

| Function | The branch no planted case reaches | What it would let through |
|---|---|---|
| `table_in` (`test:162`) | the 'rows without N cells' branch; the missing-section return | a table row with the wrong number of cells, not reported by this function (it reads the index's items, overlaps, section-6, faults, questions, dispositions and quotations tables); the return that reports a missing section is not reached either |
| `ml_problems` (`test:275`) | the 'no table of candidates' return | a machine-learning section with no table, not reported by this function |
| `exists` (`test:531`) | the absolute-path and `..` rejections | a cited path that climbs out of the repository or is absolute, when it exists (the planted paths do not exist anyway) |
| `placement_problems` (`test:570`) | the `isalnum` guard | a value that begins with a placement and runs on into a word: `corex; reason` would pass as `core` |
| `searched_lists` (`test:492`) | the stop after a list; the bold `Searched:` form | a trail counted past its own list; the bold form of the label being read |
| `faults_problems` (`test:594`) | the `and` and `;` splits | ids joined by `and` or `;` read as one |
| `cited_paths` (`test:542`) | dropping the `:\d+` line suffix; the space and `://` exclusions | a path with a line number read as a different path; a phrase or a URL in backticks read as a path |
| `blank` (`test:476`) | the underscore handling | a field of only underscores counted as content |
| `fault_ids` (`test:305`) | the strip and the full match | a decorated id (backticks, bold) read as an id; an id with a suffix (`F1x`) read as an id |

```text
control, the check unbroken: 199 passed
table_in            the 'rows without N cells' branch               SURVIVES  (199 passed)
table_in            the missing-section return                      SURVIVES  (199 passed)
ml_problems         the 'no table of candidates' return             SURVIVES  (199 passed)
exists              the absolute-path and '..' rejections           SURVIVES  (199 passed)
placement_problems  the isalnum guard (`corex; reason` would pass)  SURVIVES  (199 passed)
searched_lists      the stop after a list                           SURVIVES  (199 passed)
searched_lists      the bold `Searched:` form                       SURVIVES  (199 passed)
faults_problems     the 'and' and ';' splits                        SURVIVES  (199 passed)
cited_paths         dropping the line suffix `:\d+`                 SURVIVES  (199 passed)
cited_paths         the space exclusion                             SURVIVES  (199 passed)
cited_paths         the `://` exclusion                             SURVIVES  (199 passed)
blank               the underscore handling                         SURVIVES  (199 passed)
fault_ids           the strip                                       SURVIVES  (199 passed)
fault_ids           the fullmatch                                   SURVIVES  (199 passed)
14 of 14 changes survive the whole file (199 passed on the unbroken copy)
done
```

One more limit was added by G and is part of the same deferral: **the Link rule's path alternative is loose.** `LINK_PART` (`test:85`) accepts, as a repository path, any two words joined by a slash, such as `and/or`, and a Link cell with several parts passes if one of them is a URL or a path, so a dash beside a real URL (`<URL>; -`) passes; the second is by design, because real cells hold a part that is a name beside the link. The plants (`pc_mutations.py`, the lines marked 'a limit of the Link rule') are accepted:

```text
$ uv run --frozen python -I pc_mutations.py   (the plants of R-4 (a limit of the Link rule))
control: the real record, no plant: 0 problems
[R-4 (a limit of the Link rule)] plant: a Link cell 'and/or' (two slash-joined words) is accepted as a repository path
    problems: 0; first: -
[R-4 (a limit of the Link rule)] plant: a Link cell '<its URL>; -' (a dash beside a real URL) is accepted, by design
    problems: 0; first: -
```

The whole-package review's own run of 100 changes (75 killed) is its report's; the 14 above are the ones this document reproduced for the named branches, and each was run again at this head. The three holes found by that review are **not** limits: G closed them (a Link cell must hold a URL or a repository path; an Inventory must hold a backticked path or a quoted disposition, with no 'gap' alternative; a Receipts table needs a data row), each with a planted case that went red before it went green (G's report) and that goes red again here when its guard is disabled (R-11).

**What the check does not read, by design.** The ACE accepts these as the whole-package review's, since the form checks form and the review reads content (D-5; `WP22-decisions.md`, 23:32): the content of the overlaps rows and of the section-6 rows (R-1); that a contract names no tool (R-3); that no named tool is placed in the core and that no entry records a choice (R-5); and the first of R-7's two departures, 'actors are in the loop'. The plants under R-1, R-3, R-5 and R-7 marked 'the review's, not the check's' show each passes.

**A property of the quotation check** (not a limit the ACE listed): a quoted text of four words or more that is in no Quotations row passes if it stands in any other tracked document outside the record and the check (`own_text`, `test:434`), because that makes it byoo's own text. So a quotation that is also written in a document such as this one is not reported as unlisted; the plant of R-quotations masks its phrase and leaves this document and its driver record out of the search for that reason (`pc_mutations.py`).

## Flagged and not fixed

Nothing was edited under `notes/mission-3/research/`, `tests/` or `spec/`. After F, G and H the first writing's flags 1, 2 and 5 are closed and 3 is accepted (section above); what is left for the ACE:

1. **No entry says 'None found'**, so that path of D-5 is proved by planted cases only (R-4, R-11). Not a defect: no item lacks a candidate.
2. **The units' red runs are not in the history**: a unit's test and its code are in one file and one commit set, so red-before-green is not reproducible from the final state. R-11 reproduces the red by disabling each of the 28 guards, which is not the same evidence as the units' reports.
3. **24 upkeep cells hold no date**: 14 are standards or papers and 10 are documentation pages, nine of which say the page shows no date and one the year of its own update (the R-4 output lists them). The scope asks for the latest release or commit date and recent activity; for a page with no date the cell says so. Whether that meets R-4 for the ten pages is the review's reading. The whole-package review named eight software rows without an upkeep date (`WP22-progress.md`, 23:15) and F added upkeep dates (23:55); the scan above is what remains, and the check reads these cells only as non-empty.
4. **The Link rule is loose** (`and/or`, a dash beside a URL), and fourteen branches of nine guards are untested: the deferral the ACE reports to the chief engineer, described under 'Known limits'.
5. **`dev` was held at `fcd375f7` by the PM during this refresh.** If it moves again, the refresh script regenerates every output; the places that carry a count or a line are listed in the driver record, section 4.

## Held at acceptance

The refreshed head is `dev` `fcd375f7` plus the merge commit of `dev` into this branch and the files this check adds and changes (the driver record's section 4 says how to refresh again). `scripts/check.sh --full` was run once, in the background, on a clean tree at this document's last content commit, named in the report that delivers it; its steps and last lines follow (added in the last commit).

```text
$ scripts/check.sh --full   (started Wed Dec 30 00:22:16 EST 2026, on a clean tree at the refresh commit 1605a311, the document's last content commit)
==> tests
============ 3197 passed, 4 skipped, 6 xfailed
==> lint
All checks passed!
==> format
235 files already formatted
==> lock
==> attribution
==> crosswalk (docs/vocabulary/crosswalk/build.py)
==> vocabulary (scripts/check_vocabulary.py)
==> identifiers (scripts/check_vocabulary.py --identifiers)
check passed
exit 0
```
