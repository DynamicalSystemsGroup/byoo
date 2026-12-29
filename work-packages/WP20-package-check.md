# WP20: the package check (R-1 to R-9)

What proves each requirement of `WP20-scope-of-work.md`, and the output of the run that shows it. Written by the closing unit; the
acceptance record is the ACE's. Every command below was run from one checkout, at `c77e6872a682f85d5fb79ca14fe2c1b7e4a5760f` (the closing unit's work commit);
the records written after it (this document, the unit's driver record, the index and the driver log) change no file under
`spec/`, `tests/` or `scripts/`. `scripts/check.sh --full` was run at the unit's committed head (below, R-3), not at the work commit.

The checks of the tree (the ids collected against the baseline, the rows' new ids, the kept hits against the tree) were run
here against the live tree, at the work commit. The unit that froze them, L-5F, was made after the two whole-package reviews
passed, so that the tree reviewed and the tree frozen are the same: its section is 'L-5F: the freeze', before the chief engineer's list.

## R-1: no retired-in-every-sense identifier in `spec/` or `tests/`

Proof: the identifier check of `scripts/check.sh` (23 terms: the words of the rename table's every-sense, picture and verbose rows, and the three the decisions add), its
allow table with each entry live, no transitional entry, and the terms file equal to the rename table's rows and the decisions.

```text
$ scripts/check.sh --checks
==> lint
All checks passed!
==> format
223 files already formatted
==> lock
Resolved 18 packages in 16ms
==> attribution
==> crosswalk (notes/mission-2/crosswalk/build.py)
==> vocabulary (scripts/check_vocabulary.py)
vocabulary: no files to scan in <worktree>/src/byoo
imports: no files to scan in <worktree>/src/byoo
==> identifiers (scripts/check_vocabulary.py --identifiers)
identifiers: no retired name in <worktree>/spec, <worktree>/tests (23 terms, 36 allowed hits)
check passed
(exit 0)
$ uv run --frozen pytest -v -p no:cacheprovider tests/scripts/test_vocabulary_identifiers.py::test_the_check_passes_this_checkout tests/scripts/test_vocabulary_identifiers.py::test_no_transitional_entry_remains_when_the_renaming_is_done tests/scripts/test_vocabulary_identifiers.py::test_the_terms_file_is_what_the_rename_table_and_the_decisions_say tests/scripts/test_vocabulary_identifiers.py::test_a_term_deleted_from_the_file_is_found_for_every_term_of_the_file tests/scripts/test_vocabulary_identifiers.py::test_a_stale_entry_fails_the_check
tests/scripts/test_vocabulary_identifiers.py::test_the_check_passes_this_checkout PASSED [ 14%]
tests/scripts/test_vocabulary_identifiers.py::test_no_transitional_entry_remains_when_the_renaming_is_done PASSED [ 28%]
tests/scripts/test_vocabulary_identifiers.py::test_the_terms_file_is_what_the_rename_table_and_the_decisions_say PASSED [ 42%]
tests/scripts/test_vocabulary_identifiers.py::test_a_term_deleted_from_the_file_is_found_for_every_term_of_the_file PASSED [ 57%]
tests/scripts/test_vocabulary_identifiers.py::test_a_stale_entry_fails_the_check[over-counted] PASSED [ 71%]
tests/scripts/test_vocabulary_identifiers.py::test_a_stale_entry_fails_the_check[file without a hit] PASSED [ 85%]
tests/scripts/test_vocabulary_identifiers.py::test_a_stale_entry_fails_the_check[term without a hit] PASSED [100%]
============================== 7 passed in 3.75s ===============================
(exit 0)
```


## R-2: the one-sense and avoid words absent in the retired sense, every kept hit a row

Proof: the final search over `spec/`, `tests/` and the 51 design files, every design folder asked for (`ALL_FOLDERS` is on).
The number is the kept hits of the list's two tables, and the list's section 'Totals' states it and the checker reads the two
against each other. The derived nouns (-isation, -ization, -ification) of the no-code-form words have their own search, in the
unit's driver record and in the note of 'Totals': 0 hits in the design set, the hits outside it kept with their reasons.

```text
$ uv run --frozen python tests/scripts/rename_list_checks.py
6081 hits, every one a kept row
(exit 0)
```


## R-3: behaviour unchanged, nothing lost

Proof, ids: every baseline id is collected as the rows map it (and nothing else is), every row's new id is collected, every
chained label names the units that renamed the test (the replay of git), the units table is the merge order. Proof, bodies:
the stock equivalence proof's last run of each by-name unit, which can no longer be run at the head (the tool is removed with the
other renaming tools; it is at `902f3d744086d1ec27a02082112cad686dc3265f`, as the list's section 'The renaming tools' says). Its
output is in the driver records and the merge messages, listed here with the line of each (line numbers are those of `c77e6872a682f85d5fb79ca14fe2c1b7e4a5760f`;
the progress and decisions files are the PM's and the ACE's, and grow).
The units that built tools and checks (W0a, W0, W1, W2, W3a, W9b, W9c, K, R0, W13 part 0, L1 to L4) and those that edited records (RA, RP,
RF, RL1 to RL3, G1, G2) rename no code identifier by script: the first group is held by its tests, the second by the generators'
`--check`, the tests and the list's own checks below.

```text
$ uv run --frozen pytest -v -p no:cacheprovider tests/scripts/test_rename_list.py::test_every_test_id_row_is_true tests/scripts/test_rename_list.py::test_the_ids_collected_equal_the_baseline_as_the_list_maps_it tests/scripts/test_rename_list.py::test_every_chained_label_names_the_units_that_renamed_the_test tests/scripts/test_rename_list.py::test_the_replay_follows_every_re_id_d_row_to_the_id_the_row_gives tests/scripts/test_rename_list.py::test_the_units_table_is_the_merge_order_of_the_units_and_every_label_is_in_it
tests/scripts/test_rename_list.py::test_every_test_id_row_is_true PASSED [ 20%]
tests/scripts/test_rename_list.py::test_the_ids_collected_equal_the_baseline_as_the_list_maps_it PASSED [ 40%]
tests/scripts/test_rename_list.py::test_every_chained_label_names_the_units_that_renamed_the_test PASSED [ 60%]
tests/scripts/test_rename_list.py::test_the_replay_follows_every_re_id_d_row_to_the_id_the_row_gives PASSED [ 80%]
tests/scripts/test_rename_list.py::test_the_units_table_is_the_merge_order_of_the_units_and_every_label_is_in_it PASSED [100%]
============================== 5 passed in 11.94s ==============================
(exit 0)
```


| Unit | Where the proof's output or its statement is | What it says |
|---|---|---|
| W3 | merge message, `WP20-progress.md:176` | the proof's one listed deviation (slots.py bans both resolution and resolve); three review rounds |
| W4 | merge message, `WP20-progress.md:170` | the proof's five listed deviations (variables holding an actuator); review and delta PASS |
| W5 | merge message, `WP20-progress.md:170` | the proof's two listed deviations; review and delta PASS |
| W6 | merge message, `WP20-progress.md:164` | the proof's one listed deviation; review and delta PASS |
| W7 | `WP20-progress.md:157` | the fresh review's independent node pairing: 0 differing of 4,989 definitions |
| W8 | `WP20-progress.md:143`, `:150` | the mechanics review reproduced the four proofs |
| W9 | `wp20-w9-case-driver.txt:286`; `wp20-wk-driver.txt:219` | reproduced with the stock tool: exit 0, compared 2897, differ 0 |
| W9b | `WP20-progress.md:124` | a test-only unit (a planted source for each entry of the slot checker's sibling tables): no name renamed, no body proof |
| W9c | `WP20-progress.md:117` | the slot checker's last leftovers, no name renamed: the two dead allowances cut with an identical-findings proof over about 1,600 sources |
| W10 | `wp20-w10-driver.txt:257` | exit 0: compared 2899, differ 0, missing 0, added 0 |
| W10b | `wp20-w10b-driver.txt:42` | exit 0: compared 2899, differ 0, missing 0, added 0 |
| W11a | `wp20-w11a-driver.txt:44`, `:106` | exit 0: compared 2906, differ 0, missing 0, added 0 |
| K | `wp20-wk-driver.txt:169`, `:172`, `:219`-`:221` | a tool unit: the W11a, W10b and W9 reproductions, each exit 0, differ 0, under the new rule |
| W11b | `wp20-w11b-driver.txt:50`, `:153` | exit 0: compared 2935 and 2937, differ 0, missing 0, added 0 |
| W12 | `wp20-w12-driver.txt:321`, `:690` | exit 0: compared 2940, differ 0, missing 0, added 0 |
| W13 (part 0) | `wp20-w13-driver.txt:8`-`:15` | a tool unit that renames no name: equivalence with the first form, the diff of the two diffs empty (stated in other words) |
| W13b | `wp20-w13b-driver.txt:110`, `:525` | exit 0: compared 3000 and 3003, differ 0, missing 0, added 0 |
| W14 | `wp20-w14-driver.txt:170` | exit 0: compared 3003, differ 0, missing 0, added 0 |
| W15 | `wp20-w15-driver.txt:754`-`:760` | exit 0, the tool's count lines: compared 3003, differ 0, missing 0, added 0 (stated line by line) |
| W16 | `wp20-w16-driver.txt:221`, `:666` | run 1 and the fix round: differ 0, missing 0, added 0 |
| W17 | `wp20-w17-driver.txt:808`-`:809` | the one listed hand edit differs; run 2 with it put back: exit 0, differ 0 |

The full check at the unit's committed head:

```text
head: 3c9c4b6fb455a7bdb92df2c75b6b70cd8ffa3a9f
$ scripts/check.sh --full   (git status: clean; the pytest progress lines are left out)
==> tests
============ 2969 passed, 3 skipped, 6 xfailed in 238.81s (0:03:58) ============
==> lint
All checks passed!
==> format
223 files already formatted
==> lock
Resolved 18 packages in 14ms
==> attribution
==> crosswalk (notes/mission-2/crosswalk/build.py)
==> vocabulary (scripts/check_vocabulary.py)
vocabulary: no files to scan in <worktree>/src/byoo
imports: no files to scan in <worktree>/src/byoo
==> identifiers (scripts/check_vocabulary.py --identifiers)
identifiers: no retired name in <worktree>/spec, <worktree>/tests (23 terms, 36 allowed hits)
check passed
(exit 0)
```


## R-4: the records agree with the code

Proof: the nine generators' `--check`, and the test that every file name a contracts record cites exists. The status lines and
the glossary checks are under R-6 and R-7.

```text
$ uv run --frozen python spec/functional/requirements.py --check
(exit 0)
$ uv run --frozen python spec/functional/glossary.py --check
(exit 0)
$ env PYTHONPATH=spec uv run --frozen python -m logical.requirements --check
(exit 0)
$ env PYTHONPATH=spec uv run --frozen python -m logical.glossary --check
(exit 0)
$ env PYTHONPATH=spec uv run --frozen python -m functional.figures --check
(exit 0)
$ env PYTHONPATH=spec uv run --frozen python -m logical.figures --check
(exit 0)
$ env PYTHONPATH=spec uv run --frozen python -m physical.component_map --check
(exit 0)
$ env PYTHONPATH=spec uv run --frozen python -m physical.trace --check
(exit 0)
$ env PYTHONPATH=spec:tests uv run --frozen python -m support.listing_figures --check
(exit 0)
$ uv run --frozen pytest -q -p no:cacheprovider tests/scripts/test_record_pointers.py
.....                                                                    [100%]
5 passed in 0.09s
(exit 0)
```


## R-5: a planted retired identifier of each kind fails the check

```text
$ uv run --frozen pytest -v -p no:cacheprovider tests/scripts/test_vocabulary_identifiers.py::test_a_planted_retired_identifier_of_each_kind_fails_the_check
tests/scripts/test_vocabulary_identifiers.py::test_a_planted_retired_identifier_of_each_kind_fails_the_check[function] PASSED [  7%]
tests/scripts/test_vocabulary_identifiers.py::test_a_planted_retired_identifier_of_each_kind_fails_the_check[class] PASSED [ 14%]
tests/scripts/test_vocabulary_identifiers.py::test_a_planted_retired_identifier_of_each_kind_fails_the_check[parameter] PASSED [ 21%]
tests/scripts/test_vocabulary_identifiers.py::test_a_planted_retired_identifier_of_each_kind_fails_the_check[attribute] PASSED [ 28%]
tests/scripts/test_vocabulary_identifiers.py::test_a_planted_retired_identifier_of_each_kind_fails_the_check[keyword argument] PASSED [ 35%]
tests/scripts/test_vocabulary_identifiers.py::test_a_planted_retired_identifier_of_each_kind_fails_the_check[import alias] PASSED [ 42%]
tests/scripts/test_vocabulary_identifiers.py::test_a_planted_retired_identifier_of_each_kind_fails_the_check[imported name] PASSED [ 50%]
tests/scripts/test_vocabulary_identifiers.py::test_a_planted_retired_identifier_of_each_kind_fails_the_check[module name] PASSED [ 57%]
tests/scripts/test_vocabulary_identifiers.py::test_a_planted_retired_identifier_of_each_kind_fails_the_check[directory name] PASSED [ 64%]
tests/scripts/test_vocabulary_identifiers.py::test_a_planted_retired_identifier_of_each_kind_fails_the_check[test name] PASSED [ 71%]
tests/scripts/test_vocabulary_identifiers.py::test_a_planted_retired_identifier_of_each_kind_fails_the_check[yaml key] PASSED [ 78%]
tests/scripts/test_vocabulary_identifiers.py::test_a_planted_retired_identifier_of_each_kind_fails_the_check[field] PASSED [ 85%]
tests/scripts/test_vocabulary_identifiers.py::test_a_planted_retired_identifier_of_each_kind_fails_the_check[name] PASSED [ 92%]
tests/scripts/test_vocabulary_identifiers.py::test_a_planted_retired_identifier_of_each_kind_fails_the_check[test id] PASSED [100%]
============================== 14 passed in 2.27s ==============================
(exit 0)
```


## R-6: the replacement terms are defined

Proof: `tests/scripts/test_glossary_gaps.py` reads every replacement name of the rename table against the approved glossary, the two
records' glossaries and the proposals note (`work-packages/WP20-glossary-proposals.md`); `binding` is defined in the functional glossary.

```text
$ uv run --frozen pytest -v -p no:cacheprovider tests/scripts/test_glossary_gaps.py tests/scripts/test_rename_list.py::test_the_functional_glossary_names_what_an_actuated_write_does_an_actuated_change
tests/scripts/test_glossary_gaps.py::test_the_rename_table_has_replacement_names PASSED [  6%]
tests/scripts/test_glossary_gaps.py::test_every_replacement_name_has_a_home PASSED [ 12%]
tests/scripts/test_glossary_gaps.py::test_every_row_without_an_entry_names_a_replacement_name_with_no_other_home PASSED [ 18%]
tests/scripts/test_glossary_gaps.py::test_binding_adapter_game_declaration_and_resolution_are_defined PASSED [ 25%]
tests/scripts/test_glossary_gaps.py::test_the_note_has_an_entry_in_the_glossarys_form_for_each_word_it_proposes PASSED [ 31%]
tests/scripts/test_glossary_gaps.py::test_each_reason_without_an_entry_cites_only_what_exists PASSED [ 37%]
tests/scripts/test_glossary_gaps.py::test_the_derived_noun_cell_of_the_frame_is_where_the_note_says PASSED [ 43%]
tests/scripts/test_glossary_gaps.py::test_a_replacement_name_with_no_home_is_reported PASSED [ 50%]
tests/scripts/test_glossary_gaps.py::test_a_row_for_a_word_that_has_a_home_or_is_no_replacement_name_is_reported PASSED [ 56%]
tests/scripts/test_glossary_gaps.py::test_a_row_with_no_reason_does_not_count PASSED [ 62%]
tests/scripts/test_glossary_gaps.py::test_an_entry_that_lacks_its_parts_is_reported PASSED [ 68%]
tests/scripts/test_glossary_gaps.py::test_a_lean_with_no_reason_is_refused PASSED [ 75%]
tests/scripts/test_glossary_gaps.py::test_the_sections_are_found_by_their_titles_not_their_numbers PASSED [ 81%]
tests/scripts/test_glossary_gaps.py::test_a_sixth_entry_is_read_too_and_a_name_that_no_glossary_has_is_refused PASSED [ 87%]
tests/scripts/test_glossary_gaps.py::test_a_reason_that_cites_what_does_not_exist_is_refused PASSED [ 93%]
tests/scripts/test_rename_list.py::test_the_functional_glossary_names_what_an_actuated_write_does_an_actuated_change PASSED [100%]
============================== 16 passed in 0.98s ==============================
(exit 0)
```


## R-7: the six status lines

```text
$ uv run --frozen pytest -v -p no:cacheprovider tests/scripts/test_status_lines.py
tests/scripts/test_status_lines.py::test_the_six_files_are_the_status_files_of_the_rename_list_checks PASSED [  3%]
tests/scripts/test_status_lines.py::test_a_status_line_says_accepted_by_which_package_when_and_where[notes/mission-2/functional/spec.md] PASSED [  7%]
tests/scripts/test_status_lines.py::test_a_status_line_says_accepted_by_which_package_when_and_where[notes/mission-2/logical/FA-1.md] PASSED [ 11%]
tests/scripts/test_status_lines.py::test_a_status_line_says_accepted_by_which_package_when_and_where[notes/mission-2/logical/board.md] PASSED [ 15%]
tests/scripts/test_status_lines.py::test_a_status_line_says_accepted_by_which_package_when_and_where[notes/mission-2/logical/crew-stations.md] PASSED [ 19%]
tests/scripts/test_status_lines.py::test_a_status_line_says_accepted_by_which_package_when_and_where[notes/mission-2/logical/placement.md] PASSED [ 23%]
tests/scripts/test_status_lines.py::test_a_status_line_says_accepted_by_which_package_when_and_where[notes/mission-2/physical/test-design.md] PASSED [ 26%]
tests/scripts/test_status_lines.py::test_a_status_line_reads_draft_nowhere_in_the_head_of_its_record[notes/mission-2/functional/spec.md] PASSED [ 30%]
tests/scripts/test_status_lines.py::test_a_status_line_reads_draft_nowhere_in_the_head_of_its_record[notes/mission-2/logical/FA-1.md] PASSED [ 34%]
tests/scripts/test_status_lines.py::test_a_status_line_reads_draft_nowhere_in_the_head_of_its_record[notes/mission-2/logical/board.md] PASSED [ 38%]
tests/scripts/test_status_lines.py::test_a_status_line_reads_draft_nowhere_in_the_head_of_its_record[notes/mission-2/logical/crew-stations.md] PASSED [ 42%]
tests/scripts/test_status_lines.py::test_a_status_line_reads_draft_nowhere_in_the_head_of_its_record[notes/mission-2/logical/placement.md] PASSED [ 46%]
tests/scripts/test_status_lines.py::test_a_status_line_reads_draft_nowhere_in_the_head_of_its_record[notes/mission-2/physical/test-design.md] PASSED [ 50%]
tests/scripts/test_status_lines.py::test_a_good_line_has_no_problem PASSED [ 53%]
tests/scripts/test_status_lines.py::test_a_line_that_still_reads_draft_is_found PASSED [ 57%]
tests/scripts/test_status_lines.py::test_a_record_without_a_status_line_is_found PASSED [ 61%]
tests/scripts/test_status_lines.py::test_a_line_that_does_not_say_accepted_is_found PASSED [ 65%]
tests/scripts/test_status_lines.py::test_a_decisions_path_that_is_missing_is_found PASSED [ 69%]
tests/scripts/test_status_lines.py::test_a_decisions_file_of_another_package_is_found PASSED [ 73%]
tests/scripts/test_status_lines.py::test_a_time_that_no_row_has_is_found PASSED [ 76%]
tests/scripts/test_status_lines.py::test_a_row_at_the_time_that_does_not_say_accepted_is_found PASSED [ 80%]
tests/scripts/test_status_lines.py::test_a_scope_reference_that_has_gone_or_does_not_exist_is_found PASSED [ 84%]
tests/scripts/test_status_lines.py::test_a_line_of_another_package_is_found PASSED [ 88%]
tests/scripts/test_status_lines.py::test_a_supersession_or_a_note_that_has_gone_is_found PASSED [ 92%]
tests/scripts/test_status_lines.py::test_a_file_that_is_not_in_the_status_files_is_found PASSED [ 96%]
tests/scripts/test_status_lines.py::test_the_status_files_are_read_from_the_source_of_the_checks_and_not_found_when_it_has_none PASSED [100%]
============================== 26 passed in 0.05s ==============================
(exit 0)
```


## R-8: the method

Proof: the units table against git (below, and in the list's section 'Units', which a test equals to the first-parent merges after
Q2), the reviews and gates of each unit, the added-line search, the attribution step of `scripts/check.sh` (in R-1: its section
is empty, so no trailer or generated-by line), and the totals and the hand-over closing, each read by test.

The added-line search (no package or unit id in a line added under `spec/`, `tests/` or `scripts/`) is pasted below with its
counts, at this head. In the files added after Q2, 44 lines hold something that looks like an id; of these,
16 name a `WP20-*.md` record: each is a path of `work-packages/` or the bare name of a record in a docstring or a
quoted record text (one: `tests/scripts/test_rename_list.py:318`, the text of a decision row that the calls check quotes), and none is an id of
a package or a unit; 3 more are paths of other records (`WP19-carve-list.md`, `WP20-baseline-ids.txt`); the other 25 are in `tests/scripts/test_status_lines.py`, the
test of the six status lines: the package and time that each record's status line must say (`WP14c`, `WP14d`, `WP15`) are the values it
compares with the records, and its fixtures, not names of this package's units. That is the one place a package id stays in a source
file, as data a check compares; the rule 'no package or unit id in added source lines' does not reach them: R-8 does not reach them (the ACE, `WP20-decisions.md:119`).

Each size over the unit mark of about 600 lines was accepted by the ACE in `WP20-decisions.md`; the later ones: W11b (line 60), W12
(line 42, in advance), G-1 (lines 106 and 107), L-1 (lines 110 to 112), unit K (line 115, accepted after the fact, with the miss in the gate named), and the
fix round of this unit (line 117, in advance, whatever its count).

```text
$ uv run --frozen pytest -v -p no:cacheprovider tests/scripts/test_rename_list.py::test_the_units_table_is_the_merge_order_of_the_units_and_every_label_is_in_it tests/scripts/test_rename_list.py::test_a_merge_deleted_from_the_real_units_table_is_found_whatever_the_labels_say tests/scripts/test_rename_list.py::test_every_total_of_the_list_is_what_its_tables_give tests/scripts/test_rename_list.py::test_every_hand_over_row_is_closed_by_a_named_test_or_record_that_exists_at_its_commit tests/scripts/test_rename_list.py::test_a_trailing_row_that_names_a_commit_of_the_unit_branch_is_found tests/scripts/test_rename_list.py::test_a_merge_made_on_a_unit_branch_is_not_a_merge_of_the_line
tests/scripts/test_rename_list.py::test_the_units_table_is_the_merge_order_of_the_units_and_every_label_is_in_it PASSED [ 16%]
tests/scripts/test_rename_list.py::test_a_merge_deleted_from_the_real_units_table_is_found_whatever_the_labels_say PASSED [ 33%]
tests/scripts/test_rename_list.py::test_every_total_of_the_list_is_what_its_tables_give PASSED [ 50%]
tests/scripts/test_rename_list.py::test_every_hand_over_row_is_closed_by_a_named_test_or_record_that_exists_at_its_commit PASSED [ 66%]
tests/scripts/test_rename_list.py::test_a_trailing_row_that_names_a_commit_of_the_unit_branch_is_found PASSED [ 83%]
tests/scripts/test_rename_list.py::test_a_merge_made_on_a_unit_branch_is_not_a_merge_of_the_line PASSED [100%]
============================== 6 passed in 19.08s ==============================
(exit 0)
$ R-8 added-line search: the files added after Q2, the lines that hold an id pattern
lines holding an id pattern: 44
of which name a WP20-*.md record: 16
of which in tests/scripts/test_status_lines.py: 25
the WP20-*.md lines that are not a work-packages path:
tests/scripts/test_rename_list.py:318:DECIDED = "DECIDED Mon 28 Dec 2026, 03:17 (`WP20-decisions.md`): (a)"
the other lines that are not in test_status_lines.py:
tests/scripts/test_documentation_scope.py:72:CARVE = ROOT / "work-packages" / "WP19-carve-list.md"
tests/scripts/test_rename_list.py:36:BASELINE = ROOT / "work-packages" / "WP20-baseline-ids.txt"
tests/scripts/test_rename_list.py:37:CARVE = ROOT / "work-packages" / "WP19-carve-list.md"
the test_status_lines.py lines that hold none of WP14c, WP14d, WP15:
```


The units, in merge order, with the reviews and the gate of each as the PM's progress file and the decisions file say them (the
progress file and the decisions file are cited by file and line at `c77e6872a682f85d5fb79ca14fe2c1b7e4a5760f`). No merge of the line after Q2 that
is named for a unit is missing: the table is the list's own 'Units' table, which the test above equals to git.

| Unit | Merge commit | Reviews and gate | Where it says so |
|---|---|---|---|
| W0a | `a3423ddf` | review PASS; `ci/` green | WP20-progress.md:194 |
| W0 | `6caad23b` | reviews FAIL narrowly, PASS, PASS; size accepted; `ci/` green | WP20-progress.md:188 |
| W1 | `9944139c` | two fresh reviews, a delta review, a last tiny round; size accepted; `ci/` green | WP20-progress.md:182 |
| W2 | `13d97245` | two fresh reviews, delta PASS; size accepted; `ci/` green | WP20-progress.md:182 |
| W3a | `954e2c08` | review PASS; `ci/` green | merge message |
| W3 | `11cb348c` | three review rounds; `ci/` green | WP20-progress.md:176 |
| W4 | `9e2e6026` | review PASS, delta PASS; `ci/` green | WP20-progress.md:170 |
| W5 | `225fac14` | review PASS, delta PASS; `ci/` green | WP20-progress.md:170 |
| W6 | `447b9878` | review PASS, delta PASS; `ci/` green; dev CI green at `94ac90a7` | WP20-progress.md:164 |
| W7 | `c39769cf` | review PASS; `ci/` green | WP20-progress.md:157 |
| W8 | `eefb68ea` | mechanics PASS; senses FAIL on five small fixes; delta PASS; `ci/` and dev green | WP20-progress.md:143 |
| W9 | `b52875c2` | mechanics PASS; senses PASS with one defect; delta PASS; `ci/` and dev green | WP20-progress.md:136 |
| W9b | `1cc4579a` | review FAIL on two small defects; one fix commit; delta PASS; `ci/` green | WP20-progress.md:124 |
| W10 | `921fc31e` | the same entry as W9b: review FAIL on two small defects, one fix commit, delta PASS; `ci/` green | WP20-progress.md:124 |
| W10b | `9febe6d8` | review PASS; `ci/` green | WP20-progress.md:117 |
| W9c | `b75cd848` | review PASS, two delta reviews PASS; `ci/` green | WP20-progress.md:117 |
| W11a | `8a574aeb` | first review PASS, one fix commit, delta PASS; `ci/` green | WP20-progress.md:109 |
| K | `a3a93429` | one fresh review PASS with two small defects, two delta reviews PASS; `ci/` green; size, about 800 hand lines, accepted after the fact | WP20-progress.md:103, WP20-decisions.md:115 |
| W11b | `ce2c97e7` | mechanics and senses reviews, a fix round, a delta review; `ci/` green | WP20-progress.md:97 |
| W12 | `36949a02` | mechanics and senses PASS, a fix round of six items with a delta review, a records commit with a delta check; `ci/` green | WP20-progress.md:91 |
| W13 | `4ba69b43` | review FAIL on six defects, fixed; delta PASS; a coverage gap covered with a second delta PASS; `ci/` green | WP20-progress.md:85 |
| W13b | `e2d8706d` | two reviews failed it; a fix round; delta PASS; `ci/` green | WP20-progress.md:79 |
| W14 | `25e437ff` | one fresh review (mechanics and senses) PASS with one nit; `ci/` green | WP20-progress.md:73 |
| W15 | `f2e68c5c` | mechanics and senses PASS; a delta check PASS; `ci/` green | WP20-progress.md:67 |
| W16 | `3292e6ba` | mechanics PASS (20 mutations red); senses FAIL once (a false reason), delta PASS; a wording round, delta PASS; `ci/` green | WP20-progress.md:61 |
| W17 | `9f0e415c` | mechanics review found the red gate (history lists, terms pin); fix round at `91077c54`, delta review; `ci/WP20-W17` green at `91077c54` (the progress file's line says only 'pushed'; the green is the PM's word in the brief of this round) | WP20-decisions.md:88, WP20-progress.md:47 |
| R0 | `6724122d` | the first merge (the design set read per folder): first review failed on two defects (design-set scope, files renamed by W3 never searched), fixed; then three small rounds (design-set scope, rename threshold, hint wording) | WP20-progress.md:40, :47 |
| R0 | `07090854` | the second merge (rename detection at 30%): first review failed on two defects (design-set scope, files renamed by W3 never searched), fixed; then three small rounds (design-set scope, rename threshold, hint wording) | WP20-progress.md:40, :47 |
| RA | `7a7655b1` | mechanics and senses reviews, one or two rounds of reason fixes, a delta review of the rows commit; gate `check.sh --full` and `ci/` green | WP20-progress.md:26, :33 |
| RP | `82967f20` | as RA | WP20-progress.md:26, :33 |
| RF | `f886b8b3` | as RA; two rounds | WP20-progress.md:26, :33, :42 |
| RL1 | `3fe1b2d1` | reviews, a fix round, a delta review of the rows; gate green | WP20-progress.md:26, :41 |
| RL3 | `18d78df9` | reviews, a fix round, a delta review of the rows; gate green | WP20-progress.md:26 |
| RL2 | `61e0a7e1` | reviews, a fix round, a delta review of the rows; gate green | WP20-progress.md:26 |
| G2 | `b082dd22` | review; gate `check.sh --full` and `ci/` green | WP20-progress.md:19 |
| G1 | `013f91b0` | reviews, two fix rounds (14 text defects, then three false claims and two overstatements); size accepted at 714 hand lines; gate green | WP20-progress.md:19, WP20-decisions.md:106-107 |
| L3 | `72aaa55b` | reviews, a second round; gate green | WP20-progress.md:13 |
| L2 | `5b9e753e` | reviews, a second round; gate green | WP20-progress.md:13 |
| L1 | `902f3d74` | reviews, three fix rounds; size accepted at 694 hand lines; gate green | WP20-progress.md:13, WP20-decisions.md:110-112 |
| L4 | `2076db40` | one fresh review, no defect; the gate worktree's `check.sh --full`, `ci/WP20-L4` and the CI of the pushed head green; the unit's record is `briefs/wp20-l4-driver.txt` | WP20-progress.md:5, :7 |

R0 has two rows because the list's section 'Units' has two merges of it (`6724122d` and `07090854`); this table is that table's replica,
one row for each of its 40 rows, and the test above equals the table to git.

L-5 (`ea7592eb`) and L-5F (`fb11a5ca`) are not Units rows by design: units after the last row with no labelled test ids may wait; the freeze reads X.

## R-9: new prose and vocabulary reviewed by sense

Three fresh reviewers who had not worked on the package read the specification, the tests and the design set at `6545f786`, the head of the
closing unit before its review fixes: one on the words retired in every sense, the picture's words and the words with no code form, with a
sample of the kept rows and the package's own new prose; and two on the words with the most hits (the retired-in-one-sense words and
the avoid list), reading each hit in context. The fixes below were made in the closing unit's review rounds; a fresh delta review read each round.

| Kind | Words | Hits in `spec/`, `tests/`, design set (lines) | Senses found | Result |
|---|---|---|---|---|
| Retired in every sense | 21 words, with `outcome` and `logging` | none outside kept quotation, history rows, first-mission paths and ordinary English | the AICC step, "each step of the work", the verb *land*, the provenance value "observed", the Python `logging` module, file names, aka entries with their sources | no hit in the records' own voice |
| Retired in one sense | 14 words | `answer` 28/108/104, `finding` 28/18/54, `tier` 96/158/491, `class` 216/272/135, `instance` 6/9/12, `surface` 22/35/47, `proposal` 2/31/16, `measurement` 91/113/240, `policy`, `port`, `oracle` and the rest, read in context | the kept senses of each word as the glossary and the decided calls keep them | three retired-sense clusters found, fixed in the closing unit: `tier` as a strictness level (`couplings.md`, three lines, now `level`); an adapter's report as `answer` (`bindings.md`, now `receipt` and `reply`, with the authority's two lines); `effect` as what a write changes (about fourteen lines and the glossary term, now *actuated change*, id `actuated-change`); one `finding` reading was judged a kept sense on a second reading and left |
| Avoid list | the 13 avoid rows of the rename table, plus the 13 no-code-form words, with their forms | `system`, `model`, `control`, `port`, `effect` and `cause` read in full in the design set; the others counted | the kept uses (systems of record, world model, closed-loop control, a block's port, the game's own measurement, the quoted ruling columns) | none outside the kept uses and the effect cluster above |
| The picture's five words | `seat`, `knob`, `panel`, `instrument`, `interlock` | only `crew-stations.md` section 1, the quoted ruling columns and the checker's own data | the picture as an analogy, by call 4 | none |
| No code form | `optimise`, `maximise`, `gamify` and their derived nouns | 0 in the 51 design files | none | none |

The 60 kept rows drawn at random (stratified by kind; the draw is seeded with the date of the review) were each read against their hits:
53 were true of every hit counted, 3 named a sense the file lacks, and 4 were quoted-ruling rows, kept by the decisions of 29 December.
Thirty-six kept rows were edited and four deleted in the closing unit so that each reason is true of every hit it counts (the senses
reviewers' own scan found about twenty-five more with a shared reason that named senses a file lacks). The new prose of the package's
documents uses the glossary's words in its own voice. The review also read three design records as the chief engineer would
(`functional/spec.md` sections 1 to 3, `logical/crew-stations.md`, `logical/boundaries.md`): no retired or avoided word, no leftover of the
renaming that no longer reads. What the reviewers did not read line by line, and say so: the larger code-hit groups of `measurement`
(judged by the kept row and a search for the sensor cue), the planted data of the checker's own tests, and the history records outside
the design set.

## L-5F: the freeze

The frozen commit is X = `ea7592eb2da7bbae320d6b442b50e64da76ca0ef`, the merge of the closing unit into `dev`: the head after the reviews' three fix rounds, each read by a fresh delta review (the senses reviewers read `6545f786`). The unit
adds `work-packages/WP20-final-ids.txt` (the ids that `uv run --frozen pytest --collect-only -q tests` collects at X in a clean clone, less the
ids of this package's own checker: 2,639), the constant `FROZEN` and the reader `final_ids()` in `tests/scripts/test_rename_list.py`, and the
parameter `at` (a commit, read through git) of the checks below; the commands that made the file and the replay are in the unit's driver record.

| What | Reads | Frozen how |
|---|---|---|
| the rows of 'Test ids' against the ids (`test_every_test_id_row_is_true`, `test_the_ids_collected_equal_the_baseline_as_the_list_maps_it`, the two live-row plants) | the saved ids | data: no collection, no skip |
| the saved ids against a collection (`test_the_saved_final_ids_are_the_collection_of_the_frozen_commit`) | `git archive X`, extracted and collected with this checkout's interpreter and packages | the commit, not the checkout; it runs only while `uv.lock`, `pyproject.toml` and `.python-version` are unchanged since X, and skips otherwise (the saved ids are the frozen fact) |
| the kept hits against the tree (`test_the_kept_hits_equal_the_tree`) | `git grep` and `git show` at X | `at=X` |
| the design set's size and the entry (`test_the_real_design_set_resolves_to_the_fixed_count`, `test_the_entry_on_this_checkout_holds_the_design_set_to_the_fixed_count`) | `git ls-tree` and `git diff -M20%` from Q2 to X | `at=X` |
| the Units table (`test_the_units_table_is_the_merge_order_of_the_units_and_every_label_is_in_it`, `test_every_chained_label_names_the_units_that_renamed_the_test`, the deleted-row check) | the first-parent line of X after Q2 | `head=X` (the ACE's decision, `WP20-decisions.md:121`) |
| the hand-over's closing rows (`test_every_hand_over_row_is_closed_by_a_named_test_or_record_that_exists_at_its_commit`) | the named tests and records at X and at the row's commit; each row's commit an ancestor of X | `at=X` |
| the Totals (`test_every_total_of_the_list_is_what_its_tables_give`), with the new row 'test ids at the frozen commit' | the list and the two data files | no tree, no git |

Each of these runs and passes on every later commit and keeps proving X (the ACE's decision, `WP20-decisions.md:122`: they read X through git and do not skip): a later edit of the specification, the tests or the design records,
a renamed test, the merge of `dev` into `main`, a commit on top of it and a squash move none of them. Only a clone that lacks X skips,
with the reason 'this clone lacks the frozen commit ea7592eb2da7bbae320d6b442b50e64da76ca0ef'; the one comparison that collects X's tests (it imports them) also skips, with its own reason, while the toolchain files (`uv.lock`, `pyproject.toml`, `.python-version`) differ from X's: the ACE's refinement of row 122, `WP20-decisions.md:123`, under its own reason (no tax on later work). Of the readings of X, that one imports code; the others are plain-text reads through git (`git grep`, `git ls-tree`, `git show`, `git diff`) or data. Not frozen, as before: the exemption table's two files must exist
(`test_the_exemption_table_names_whole_files_that_are_new_since_q2`), the identifier check of `scripts/check.sh` and the generators' `--check`
(they read the tree by design), and `uv run python tests/scripts/rename_list_checks.py` with no argument (the working tree; with the commit as
its argument it reads that commit through git, R-2).

```text
head: 1f653d1426beede5ef9d288f194ba990dde97a34
$ uv run --frozen python tests/scripts/rename_list_checks.py ea7592eb2da7bbae320d6b442b50e64da76ca0ef
6081 hits, every one a kept row
(exit 0)
$ uv run --frozen python tests/scripts/rename_list_checks.py
6081 hits, every one a kept row
(exit 0)
== the eleven checks of the freeze (the real list, the frozen commit read through git)
$ uv run --frozen pytest -v -p no:cacheprovider tests/scripts/test_rename_list.py::test_the_saved_final_ids_are_the_collection_of_the_frozen_commit tests/scripts/test_rename_list.py::test_the_saved_final_ids_are_well_formed tests/scripts/test_rename_list.py::test_the_kept_hits_equal_the_tree tests/scripts/test_rename_list.py::test_the_entry_on_this_checkout_holds_the_design_set_to_the_fixed_count tests/scripts/test_rename_list.py::test_the_real_design_set_resolves_to_the_fixed_count tests/scripts/test_rename_list.py::test_every_chained_label_names_the_units_that_renamed_the_test tests/scripts/test_rename_list.py::test_the_units_table_is_the_merge_order_of_the_units_and_every_label_is_in_it tests/scripts/test_rename_list.py::test_a_merge_deleted_from_the_real_units_table_is_found_whatever_the_labels_say tests/scripts/test_rename_list.py::test_every_hand_over_row_is_closed_by_a_named_test_or_record_that_exists_at_its_commit tests/scripts/test_rename_list.py::test_every_test_id_row_is_true tests/scripts/test_rename_list.py::test_the_ids_collected_equal_the_baseline_as_the_list_maps_it tests/scripts/test_rename_list.py::test_every_total_of_the_list_is_what_its_tables_give tests/scripts/test_rename_list.py::test_a_live_re_id_row_taken_away_is_found_on_the_real_collection tests/scripts/test_rename_list.py::test_a_live_added_row_taken_away_is_found_on_the_real_collection
tests/scripts/test_rename_list.py::test_the_saved_final_ids_are_the_collection_of_the_frozen_commit PASSED [  7%]
tests/scripts/test_rename_list.py::test_the_saved_final_ids_are_well_formed PASSED [ 14%]
tests/scripts/test_rename_list.py::test_the_kept_hits_equal_the_tree PASSED [ 21%]
tests/scripts/test_rename_list.py::test_the_entry_on_this_checkout_holds_the_design_set_to_the_fixed_count PASSED [ 28%]
tests/scripts/test_rename_list.py::test_the_real_design_set_resolves_to_the_fixed_count PASSED [ 35%]
tests/scripts/test_rename_list.py::test_every_chained_label_names_the_units_that_renamed_the_test PASSED [ 42%]
tests/scripts/test_rename_list.py::test_the_units_table_is_the_merge_order_of_the_units_and_every_label_is_in_it PASSED [ 50%]
tests/scripts/test_rename_list.py::test_a_merge_deleted_from_the_real_units_table_is_found_whatever_the_labels_say PASSED [ 57%]
tests/scripts/test_rename_list.py::test_every_hand_over_row_is_closed_by_a_named_test_or_record_that_exists_at_its_commit PASSED [ 64%]
tests/scripts/test_rename_list.py::test_every_test_id_row_is_true PASSED [ 71%]
tests/scripts/test_rename_list.py::test_the_ids_collected_equal_the_baseline_as_the_list_maps_it PASSED [ 78%]
tests/scripts/test_rename_list.py::test_every_total_of_the_list_is_what_its_tables_give PASSED [ 85%]
tests/scripts/test_rename_list.py::test_a_live_re_id_row_taken_away_is_found_on_the_real_collection PASSED [ 92%]
tests/scripts/test_rename_list.py::test_a_live_added_row_taken_away_is_found_on_the_real_collection PASSED [100%]
======================== 14 passed in 79.90s (0:01:19) =========================
(exit 0)
== the checks on small repositories (a later commit moves none of them)
$ uv run --frozen pytest -v -p no:cacheprovider tests/scripts/test_rename_list.py -k frozen or commit_given or saved_final or hits_are_read or keyword_is_blanked or design_set_is_read or rename_before or ids_of_the_frozen or units_are_read_from or row_deleted_or_naming or equal_a_collection
tests/scripts/test_rename_list.py::test_the_saved_final_ids_are_well_formed PASSED [  6%]
tests/scripts/test_rename_list.py::test_the_saved_final_ids_are_the_collection_of_the_frozen_commit PASSED [ 12%]
tests/scripts/test_rename_list.py::test_the_saved_final_ids_equal_a_collection_exactly_and_in_order PASSED [ 18%]
tests/scripts/test_rename_list.py::test_the_collection_of_the_frozen_commit_runs_only_while_the_toolchain_files_are_unchanged PASSED [ 25%]
tests/scripts/test_rename_list.py::test_a_clone_without_the_frozen_commit_skips_and_says_so PASSED [ 31%]
tests/scripts/test_rename_list.py::test_the_hits_are_read_at_the_commit_given_and_a_later_edit_does_not_move_them PASSED [ 37%]
tests/scripts/test_rename_list.py::test_the_keyword_is_blanked_by_the_file_as_it_was_at_the_commit_given PASSED [ 43%]
tests/scripts/test_rename_list.py::test_the_design_set_is_read_at_the_commit_given_and_a_later_move_or_removal_does_not_move_it PASSED [ 50%]
tests/scripts/test_rename_list.py::test_a_rename_before_the_commit_given_is_followed_there_whatever_comes_after PASSED [ 56%]
tests/scripts/test_rename_list.py::test_the_kept_hits_are_the_tree_at_the_commit_given_and_a_later_edit_does_not_turn_them_red PASSED [ 62%]
tests/scripts/test_rename_list.py::test_the_names_a_hand_over_row_gives_are_read_at_the_frozen_commit_and_not_in_the_checkout PASSED [ 68%]
tests/scripts/test_rename_list.py::test_the_commit_of_a_hand_over_row_is_an_ancestor_of_the_frozen_commit_not_of_the_head PASSED [ 75%]
tests/scripts/test_rename_list.py::test_a_name_the_frozen_commit_does_not_hold_is_found_though_the_row_commit_holds_it PASSED [ 81%]
tests/scripts/test_rename_list.py::test_the_ids_of_the_frozen_commit_are_a_total_when_they_are_given PASSED [ 87%]
tests/scripts/test_rename_list.py::test_the_units_are_read_from_the_frozen_commit_whatever_comes_after PASSED [ 93%]
tests/scripts/test_rename_list.py::test_a_row_deleted_or_naming_an_own_commit_is_found_at_the_frozen_commit PASSED [100%]
===================== 16 passed, 340 deselected in 10.51s ======================
(exit 0)
$ scripts/check.sh --checks
==> lint
All checks passed!
==> format
223 files already formatted
==> lock
Resolved 18 packages in 10ms
==> attribution
==> crosswalk (notes/mission-2/crosswalk/build.py)
==> vocabulary (scripts/check_vocabulary.py)
vocabulary: no files to scan in <worktree>/src/byoo
imports: no files to scan in <worktree>/src/byoo
==> identifiers (scripts/check_vocabulary.py --identifiers)
identifiers: no retired name in <worktree>/spec, <worktree>/tests (23 terms, 36 allowed hits)
check passed
(exit 0)
```

The full check at the unit's committed head:

```text
head: 22d576359b5092ed4d0c29cd947fc484f86ae0f4
$ scripts/check.sh --full   (git status: clean; the pytest progress lines are left out)
==> tests
============ 2986 passed, 3 skipped, 6 xfailed in 254.60s (0:04:14) ============
==> lint
All checks passed!
==> format
223 files already formatted
==> lock
Resolved 18 packages in 10ms
==> attribution
==> crosswalk (notes/mission-2/crosswalk/build.py)
==> vocabulary (scripts/check_vocabulary.py)
vocabulary: no files to scan in <worktree>/src/byoo
imports: no files to scan in <worktree>/src/byoo
==> identifiers (scripts/check_vocabulary.py --identifiers)
identifiers: no retired name in <worktree>/spec, <worktree>/tests (23 terms, 36 allowed hits)
check passed
(exit 0)
```

## For the chief engineer (M6)

What is his to decide or merge; nothing here was edited by the package.

1. **The glossary proposals** (`work-packages/WP20-glossary-proposals.md`): five entries to add to the approved glossary or not
   (`binding`, `tier`, `measurement`, `adapter`, `resolution`: the note gives each its evidence, the choices and a lean) and eight words that
   need no entry (`fault`; `certainty` and its forms; `mcp`; `analysis`; `mode`; `emulated`; `questions`; `case_state`), for his ruling. The `measurement`
   entry is the one the driver log carries as the glossary row for the game's own measurement (the metrics against their ranges).
2. **`MISSION-3.md`, line 158**: it reads "the emulated hookups, their faults and the listing views (`seats.py`) of Mission 2's
   design move to test support". The file `seats.py` is `tests/support/listings.py` since the picture's words were renamed, and the
   word is *listings*. The fix: "the listings (`tests/support/listings.py`)". Not edited here.
3. **The merge to `main` is a merge commit, not a squash, for the glossary move's history.** The Units check does not depend on the merge shape
   once frozen: before the freeze it is green only on `dev`'s own first-parent line and is red on `main` after the merge (merge commit or squash)
   and on a pull request's merge ref, because the unit merges are not on that line; from L-5F it reads the frozen commit, so no shape matters
   (the ACE's decision, `WP20-decisions.md:121`, which supersedes the fallback of `:117`). L-5F is on `dev` (`fb11a5ca`); the milestone pull request may open after the acceptance and WP21's U3.
4. **The history records that name `contracts/surface.md`** stay as they are (the architecture review's records `fit-check.md`,
   `review-figures.md` and `review-package.md`, the records of WP14 and WP14d, and the carve list): they now point to a file that moved to
   `contracts/adapter.md`, and the list's section 'Kept hits (records)' says so once. A rewriting is his to ask for.
5. **Outside this package's scope** (a non-goal, not a deferral), carried by WP21's U3 into the phase 6 and 7 inputs of the front doors and the site
   (`work-packages/briefs/wp21-later-units-items.txt`): the words 'logging policy' in `README.md` (line 12) and in three figures of
   `docs/images` (`abstraction-levels.svg`, `action-arena.svg`, `dependency-structure.svg`); `README.md` still says 'operators' (lines 5, 16, 18),
   'instance' (5, 14, 16, 18), 'MCP surface' and 'pairings' (24); the same three figures carry 'Domain ontology', 'Process ontology',
   'Role policy', 'Operators' and 'instance'; and `README.md` line 40 names the checks without the identifiers step.


## Held at acceptance

What is true of the head at the acceptance, and what lies outside the package's radius, in one place.

**(a) The evidence of the head.** `scripts/check.sh --full` at the unit's final content commit, on a clean tree (the next commit adds this output and the unit's record, and changes nothing else):

```text
head: ce117d0228530a60d9b2cd14a4d2cd76bfb8a463
$ scripts/check.sh --full
==> tests
============================= test session starts ==============================
platform darwin -- Python 3.12.12, pytest-9.2.0, pluggy-1.7.0
rootdir: <worktree>
configfile: pyproject.toml
testpaths: tests
collected 2995 items
R-13: 52 tested, 0 planned (0 tests to write), 2 by inspection; planned and ready to flip: none
============ 2986 passed, 3 skipped, 6 xfailed in 259.26s (0:04:19) ============
==> lint
All checks passed!
==> format
223 files already formatted
==> lock
Resolved 18 packages in 10ms
==> attribution
==> crosswalk (notes/mission-2/crosswalk/build.py)
==> vocabulary (scripts/check_vocabulary.py)
vocabulary: no files to scan in <worktree>/src/byoo
imports: no files to scan in <worktree>/src/byoo
==> identifiers (scripts/check_vocabulary.py --identifiers)
identifiers: no retired name in <worktree>/spec, <worktree>/tests (23 terms, 36 allowed hits)
check passed
exit 0
```

CI on the merged `dev` head: stated by the PM at the merge (this document does not claim a run it did not see).

**(b) to (e), the commands and their output at this head.**

```text
== (b) the marker search
$ git grep -n 'RENAME IN PROGRESS' -- . ':!work-packages'
(exit 1: 1 means no hit)
== (c) the kinds of the rename table
$ git grep -n -i doubtful -- work-packages/WP20-rename-list.md
(exit 1: 1 means no hit)
$ the kind of each row of the rename table, against the five kinds the checker allows
{'every sense': 15, 'one sense': 14, 'picture': 5, 'verbose': 1, 'avoid': 13} rows: 48
kinds the checker allows: ('every sense', 'one sense', 'avoid', 'picture', 'verbose')
a kind outside them: none
problems of the table: none
== (e) sim_bound and simulator
$ git grep -n -w 'sim_bound' -- spec tests
tests/physical/test_phys_example_matrix.py:86:    assert "emulated_bound" in COLUMNS and "sim_bound" not in COLUMNS
(exit 0)
$ the design set (51 files, the list's own resolution of its rules), searched for sim_bound
(exit 1: 1 means no hit)
$ the design set, searched for simulator (every hit: file and line)
notes/mission-2/functional/README.md:16
notes/mission-2/functional/README.md:58
notes/mission-2/logical/README.md:37
notes/mission-2/logical/README.md:44
notes/mission-2/logical/README.md:47
notes/mission-2/logical/crew-stations.md:15
notes/mission-2/logical/crew-stations.md:17
notes/mission-2/logical/glossary.md:78
notes/mission-2/logical/glossary.yaml:374
notes/mission-2/logical/glossary.yaml:375
notes/mission-2/logical/glossary.yaml:378
$ git grep -c -i 'simulator' -- spec tests (the lines in each file)
tests/logical/test_logical_one_binding.py:13
tests/logical/test_logical_requirements_glossary.py:1
tests/physical/test_physical_component_map.py:1
```

(b) No marker is left outside the records. (c) No kind in the rename table is doubtful: the list has no word 'doubtful', every one of the
48 rows has one of the five kinds the checker allows, and the table has no problem. (e) The scope's D-1 asks for `sim_bound` and
'simulator' if C6 leaves any: none remain as a use. `sim_bound` is in `spec/` and `tests/` once, in the assertion that the matrix has
no such column, and nowhere in the design set; 'simulator' is in the tests only as the retired pattern's definition and its planted
sources, the glossary's retired entry 'simulator binding' and the assertions that it is absent, and in the design set only in the
records' own words (the picture's analogy, the rulings of their day and the glossary's retired entry), never as a name in code.

**(d) Outside the package's radius.**

- `MISSION-3.md` line 158 (item 2 of the chief engineer's list above).
- The words of `README.md` and the three figures of `docs/images` (item 5 above), `README.md` line 40, and `AGENTS.md` line 3's
  glossary path (`notes/mission-2/glossary-draft.md`): WP21's U3 owns them (`work-packages/briefs/wp21-later-units-items.txt`).
- The status lines of PD-1 to PD-10 and of the architecture records: they wait for the chief engineer's architecture review, a non-goal of
  the scope (`WP20-scope-of-work.md`, line 38).
- The slot checker's two false-positive edges (a `type` annotation, and `type` inside an `isinstance` union): a hand-over candidate by
  the ACE's decision, `WP20-decisions.md:50`, and recorded in the list's Totals, 'Outside this package'.
- The renaming tools, removed by the package's last unit, are at `902f3d744086d1ec27a02082112cad686dc3265f` for any bulk rename that
  a ruling on the chief engineer's list needs.
