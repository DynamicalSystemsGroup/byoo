# WP43-L1: trace

The entry and the chain (WP43's L1 row; D-1; R-2, R-7, R-11; defaults 2, 3, 8, 9, 10, 19 and 21), for PM15. Worktree `../byoo-wt/WP43-L1`, branch `WP43-L1`, from `dev` at `8ef907e9f`. Started Sat 02 Jan 2027, 11:59 (`TZ=America/New_York date`).

## The registry frame

WP42-W1's frame commit `bf05543bd` was merged with `git merge --no-ff` (merge commit `b629fd05e`, 11:59), before any of this unit's edits, with no conflict. The merge allows subject `base` and the passing `closes` and `spec_lag` fields. This unit edits neither the frame, nor the eleven passing entries, nor `spec_lag`, nor W1's two re-points (C-B1.18, C-P3.8).

## Runs

| Time | Run | Result |
|---|---|---|
| 12:01:39 | `tests/base/test_base_ledger.py`, before the module | red: collection error, no `byoo.ledger` |
| 12:02:25 | the same, with `src/byoo/ledger.py` | green: 115 passed |
| 12:02:42 | five mutations of the module, one per clause (below), each reverted | red for each: C-B3.2 4 failed, C-B3.4 1, C-B3.5 85, C-B3.9 12, C-B3.14 2 |
| 12:03:18 | the registry's five moves and thirteen re-points; row 27 closed; the suite, `tests/conformance/`, the import graph, renames and module-state tests, the count | green (as below) |
| 12:05:32 | the tests and module condensed to the size limit | green: 112 passed |
| 12:05:46 | the mutations again; every targeted run; ruff check and format; the vocabulary and identifier steps | red for each mutation (C-B3.2 4, C-B3.4 1, C-B3.5 84, C-B3.9 12, C-B3.14 1); everything else green and clean |

The mutations were: the provenance check removed (C-B3.2); the declared extension left out of the text (C-B3.4); the id taken from the hash's last 16 digits (C-B3.5); the link not compared (C-B3.9); `schema` dropped from version 2's list (C-B3.14, replaced at round A by a mutation its own tests catch, below).

The suite, `uv run --frozen pytest -q -rxs -m conformance tests`, at 12:05:

```
208 clauses
by status: failing 185, not runnable 7, passing 16
by closing package or phase: WP42 41, WP43 12, WP44 35, WP45 63, WP46 29, WP47 4, WP48 1, custodian 7
by subject: base 5, spec 203
by package, of the inputs open in phase 4 (R-10): WP42 10, WP43 4, WP44 11, WP45 24, WP46 11, WP48 1
124 passed, 7 skipped, 4384 deselected, 202 xfailed
```

Also: `tests/conformance/` 40 passed, 7 skipped, 182 xfailed; the import graph, `test_vocabulary_renames.py` and `test_module_state_given_back.py` 125 passed.

## Clauses moved to `base`, each with its tests

All in `tests/base/test_base_ledger.py`.

| Clause | Tests | Stand-in |
|---|---|---|
| C-B3.2 | `test_each_provenance_kind_reads_back_as_itself_and_the_four_hash_apart`, `test_a_fifth_provenance_value_is_refused` | none |
| C-B3.4 | `test_a_changed_covered_field_changes_the_hash_and_an_equal_build_does_not` (13 of version 2's 14 covered fields, the schema version by the last test named here, and version 1's 8), `test_a_changed_payload_changes_the_hash_and_1_and_1_0_true_and_1_and_signed_zeros_differ`, `test_a_field_neither_named_nor_declared_leaves_the_hash_unmoved`, `test_a_covered_extension_is_hashed_as_spec_hashes_the_custodians_time`, `test_raising_the_schema_version_moves_the_form_with_it` | none |
| C-B3.5 | `test_the_same_event_built_twice_has_one_id_and_a_changed_field_another` | none |
| C-B3.9 | `test_a_whole_chain_holds_and_the_check_runs_with_no_anchor`, `test_each_break_is_shown_naming_the_first_position`, `test_a_remade_or_dropped_last_entry_is_shown_only_with_the_anchor`, `test_a_failure_names_the_position_and_never_the_content`; each over a case's chain and over the chain of no case | none |
| C-B3.14 | `test_entries_at_two_versions_are_read_from_what_a_pipeline_stub_received_each_by_its_own_list`, `test_a_version_1_entry_keeps_its_hash_and_passes_the_check_with_version_2_added`, `test_the_pinned_version_1_hash_holds_with_version_2_added` | two stubs of the custodian's pipeline, a list's `append` and a keep-by-id mapping (test support) |

R-7 is shown by `test_a_version_1_entry_has_the_hash_and_id_spec_gives`: 60 cases (three sets of covered values, five payloads of every kind rule 1 names, the four provenances), each with the hash and id `spec/functional/base.py::entry` gives. The custodian's time, a covered extension, hashes as `spec/logical/clock.py`'s `TimedEnvelope` does. `test_the_text_is_a_written_rule_a_reader_with_json_and_hashlib_alone_recomputes` shows the text is what a reader outside byoo recomputes from.

**Row 27 closed** (`tests/conformance/inputs.yaml`, commit left `TBD` for the gate): version 2 is built and checked in the base, under the closure's `V2` names, and no version 1 hash moves.

## The thirteen re-points (R-2)

Each entry's `closes` changed, with a comment citing `MISSION-3-decisions.md`, Sat 02 Jan 2027, 11:50; each stays failing on `spec`.

- To WP45: C-P4.1, C-P4.4, C-P4.6, C-K5.4, C-K5.5, C-K5.6, C-K6.5, C-K6.7, C-B3.1, C-B3.3 and C-B3.17.
- To WP42: C-K5.8 and C-K6.8.

WP43 now closes 12: C-P4.2, C-P4.5, C-K5.1 to C-K5.3, C-K5.7, C-K6.1 to C-K6.4, C-K6.6 and C-B3.13.

## Round A: the fresh review's F1 to F7

| Time | Run | Result |
|---|---|---|
| 12:18:00 | F1 to F4 and F7 in the tests | red: F4, `Heads` does not pickle; F2 and F3 pin behaviour already there, so they pass |
| 12:18:14 | `Heads.__reduce__` (F4) and `Heads.moved`'s Raises section (F6) | green: 112 passed |
| 12:18:14 | three mutations, each reverted: `intact` not checking the id (F2); the payload not copied (F3); `text` reading every entry by the latest version's list (F5) | red for each: 1, 1 and 2 failed |

- **F1:** `make`'s default payload is `{"a": 1}` whatever `n` is, so C-B3.4's and C-B3.5's rows that change `n` change nothing else.
- **F2:** `test_a_failure_names_the_position_and_never_the_content` also fails an entry whose id alone is wrong.
- **F3:** `test_a_changed_payload_...` shows that an entry stays intact after its caller alters the payload it passed.
- **F4:** `Heads` pickles and deep-copies, as a plain value WP45 stores.
- **F5:** C-B3.14's mutation is now `text` reading every entry by the latest version's list. It turns `test_the_pinned_version_1_hash_holds_with_version_2_added` and `test_a_version_1_entry_keeps_its_hash_and_passes_the_check_with_version_2_added` red.
- **F6:** `Heads.moved` has a Raises section.
- **F7:** the check that `spec/` names no version 2 is dropped from the test.

Round A's size: 26 (ledger.py 10 + 1, the tests 13 + 2). The two bounds the review asked for under default 9 come to 47 lines, so they are round B.

## Round B: the two bounds of default 9

| Time | Run | Result |
|---|---|---|
| 12:18:34 | the two tests, before the bounds | red: 2 failed; 18 levels of `[x, x]` took seconds and were hashed, and the integers were not refused |
| 12:18:52 | `PARTS` and `INT_BITS` in the walk | green: 114 passed |
| 12:22 (on round A, `f870ad047`) | the same, restored; every targeted run below | green |

- **Shared parts.** `PARTS = 100_000`: a covered value or the payload may have that many parts, a part held in several places counted at each. The walk counts each part it meets and refuses the value past the bound, so a list reused at every level is refused in well under a second, not hashed after seconds. This follows the first mission's `step/canonical.py` (`SHARING_EXTRA`, read by `git show f2d8fcec7685:src/byoo/step/canonical.py`), with a plain count of parts beside the depth in place of its count of extra places. Test: `test_a_value_of_more_parts_than_the_bound_is_refused_one_shared_list_counted_at_each_place`.
- **The digit limit.** `INT_BITS = 2126`: an integer may have at most 2126 bits, so at most 640 decimal digits. That is the interpreter's lowest digit limit (`sys.int_info.str_digits_check_threshold`), so JSON writes the integer under any setting, and two readers can't disagree on whether it has text. It is the first mission's bound for parameters (`PARAM_INT_BITS`). Test: `test_an_integer_of_more_than_2126_bits_is_refused_whatever_the_interpreters_digit_limit`. It sets the limit to 640 and restores it.
- **Both are departures from `spec/`** that refuse values at build and move no hash `spec/` gives. `spec/` has neither bound, and `spec/`'s `loggable` accepts such values. The 60-case R-7 comparison stays green with both.
- `canonical` is now `canonical(v)`, with the walk in a private `_walk(v, depth, left)`. The public `depth` argument is gone, since nothing outside the module used it.

Round B's size: 47 (ledger.py 20 + 6, the tests 21 + 0).

## Reuse (mission R-16)

- **`spec/`.** `functional/base.py`: `Envelope` becomes `Bundle` (the glossary's word, default 10), with version 2's five fields on it; `Entry`; `PROVENANCES`; `canonical` and `_dump`, kept rule for rule; `loggable`'s bound of 64, now enforced inside the walk; `COVERED`; `_h`, becoming `text` and the hash over it; `entry`; `intact`; `Chain`; `check_chain`. `logical/clock.py`: `TimedEnvelope`, the model for a covered extension, and the oracle of its test. `tests/functional/test_functional_chain.py`: the model for the chain tests (the break table, the anchor cases, no content in the verdict).
- **The closure.** `fishery/sequenced.py`: `V2`'s list and order and `SEQUENCE`'s names; the base puts version 2 in `COVERED` itself, so the closure's `covering` swap isn't needed. `fishery/ledger.py`: `text` (the byte form, now the base's public `text`) and `check_export`'s reader with `json` and `hashlib` alone (the text test). `chains` isn't reused: an entry's case doesn't say its chain once the chain of no case holds entries of cases the rig doesn't hold (C-B3.8), so the caller names the chain, as `Heads.moved` takes it. `exported` is the pipeline's line form, not needed by the entry; it isn't built here.
- **The first mission** (`git show f2d8fcec7685:<path>`). `step/canonical.py`: its lesson, bounds enforced while copying, is taken. Its iterative walk isn't: with the bound checked before each level, recursion stops at 65 frames, so it can't reach the interpreter's limit, and a value that holds itself stops at the bound. `records/kinds.py`: the id over every covered field and the payload. Nothing of its rdflib store is restored.

## Stand-ins

The two pipeline stubs of C-B3.14 (test support). `spec/`'s `entry`, `Who` and `Stamper` are the comparison's oracle and fixture values, not stand-ins for any part of the base.

## Findings outside the unit

- `spec/functional/base.py::check_chain` fails a chain whose entries name more than one case. Under C-B3.8 (from 0.7), the chain of no case holds entries of cases the rig doesn't hold, so `spec/`'s check would refuse a well-formed chain of no case. The base's check compares no cases; `spec/` isn't edited (WP43's non-goals). The base accepting a valid chain of no case, as C-B3.8 0.7 has it, is shown by `tests/base/test_base_ledger.py::test_a_whole_chain_holds_and_the_check_runs_with_no_anchor[the chain of no case]`, whose chain holds entries of no case and of case `c9`. The ACE's sight is PM15's to report.

## Size

Additions plus deletions, code, tests and data: `src/byoo/ledger.py` 243, `tests/base/test_base_ledger.py` 303, `tests/conformance/registry.yaml` 62 (44 + 18, 26 of them the re-points' reason comments), `tests/conformance/inputs.yaml` 2; 610 in all. This trace is beside the count.

## Count

`uv run --frozen python scripts/count_core.py`, from the working tree at 12:22, with round B (at 12:05, before rounds A and B, `thin_core_lines` was 261):

```
core_lines 285
thin_core_lines 284 of 14998
outside_core_lines adapters 0 of 14998
outside_core_lines stores 1 of 14998
outside_core_lines engines 0 of 14998
limit_lines 14998
dependencies
```
