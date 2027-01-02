# WP43-L1b: trace

The line and its sink (D-4, G4, R-6; defaults 1 and 15), as PM15's brief `briefs/wp43-l1b-brief.txt` has it. Worktree `../byoo-wt/WP43-L1b`, branch `WP43-L1b`, cut from `dev` at `8ef907e9f`. Written Sat 02 Jan 2027, 12:01 (`TZ=America/New_York date`).

## Changes

- `src/byoo/logs.py`: the one line and its sink, on the standard library alone.
  - **The grammar.** `call_line(time, operation, case, kinds, entry_hash)` gives S11's ASCII key=value line, `time=<ISO 8601 with offset> op=<operation> case=<token> kinds=<kind>{,<kind>}[,+n] [hash=<64 hex>]`, written in the module's docstring. No parameter can carry a value or a credential. The five operations are `OPERATIONS`; a kind outside `KINDS` is `OTHER`; a malformed hash is left out. Only a programming error raises: an operation outside `OPERATIONS`, or a time that is not an ISO 8601 instant with its offset.
  - **The bound.** `LINE_BOUND` is 480. Kinds that do not fit become `+n`. The room kept for `+n` is ten characters, as in `spec/`, or the count's own length where that is longer, so the bound holds for any count.
  - **The case.** The case is cut at `CASE_CUT`, 64, after escaping every character outside `[A-Za-z0-9._:/-]` to `?`. A cut or changed case ends with `~` and the first 8 hex digits of its SHA-256.
  - **The time.** `instant(n)` is the logical time of resolution `n`: `n` seconds after 2026-01-01 UTC (S11, answer 1).
  - **The sink.** `emit(time, operation, case, kinds, entry_hash, *, sink=None)` is the one guard. With no sink, no line is made and it returns none. With a sink, the sink is handed exactly `call_line`'s line and the guard returns `EMITTED`; a sink raising an `Exception` gives `CANNOT_BE_DETERMINED`, and a `BaseException` that is not an `Exception` is not caught. A programming error raises before any sink is called, bound or not. Nothing is queued, retried or held.
- `tests/base/test_base_logs.py`: 52 tests, below.

## Calls within the scope

1. **`emit` takes the call and builds the line itself**, so that "with no sink, no line is made" (C-B3.17) is shown at the module, not only at WP45's operations. The sink is keyword-only and none by default (default 15). S11's answer 4 writes the helper as `emit(sink, line)`; the guard and the outcomes are that helper's. `emit` raises `ValueError` on a programming error before its guard, where `spec/logical/listing.py` (lines 227 to 230) builds the line inside its try; the raise is kept, so a programming error stays loud.
2. **No sink is no log outcome** (none), not a third word: a run with none bound keeps no log (C-B3.17), and the contracts name no outcome for it. WP45 carries the guard's answer into a result's log outcome (C-B5.18).
3. **`KINDS` is written out** in `logs.py`, since the states it holds (`spec/`'s `DECISION_STATES`, `MOVE_STATES`) are WP45's to define in the base. A test holds it equal to `spec/`'s.
4. **Departures from `spec/`'s `call_line`, each only where `spec/` raises, overflows or gives a non-ASCII line.** A kind or hash that is not a string is `OTHER` or left out, where `spec/` can raise a `TypeError`. A time that is not a string is a `ValueError`. A time that is not ASCII is a `ValueError`: `fromisoformat` takes any character as the separator, so `spec/` gives a non-ASCII line of 482 bytes (round A, F2). The `+n` room grows with the count's length, one character past its digits: `spec/` gives 483 characters at `sys.maxsize` kinds, over the bound (shown in scratch at 12:00), and a line differs from `spec/`'s only at 10^9 kinds or more (round A, F1).

## Each clause served, with its tests

No registry clause closes here; C-B3.16 and C-B3.17 close in WP45 with the five operations, and the registry and `inputs.yaml` are untouched. These tests stand outside the registry.

| Clause or pick | Tests in `tests/base/test_base_logs.py` |
|---|---|
| C-B3.16: one line, bounded, holding the time, operation, case, kinds and hash, and no value or credential | `test_the_line_takes_no_field_that_can_carry_a_value`, `test_the_line_holds_the_time_operation_case_kinds_and_hash`, `test_every_line_is_one_ascii_line_of_s11s_grammar_within_the_bound` (7 calls, every operation), `test_an_unknown_kind_is_other_and_a_planted_secret_or_credential_is_absent`, `test_a_malformed_hash_is_left_out`, `test_a_case_cannot_break_the_line` (10 cases), `test_a_planted_newline_gives_one_line_with_the_forged_one_absent`, `test_only_a_programming_error_raises` |
| R-6, S11's grammar, 480 and the case cut at 64 with its digest | `test_the_bound_is_480_and_the_case_cut_64` (the bound by name and value), `test_many_kinds_are_cut_at_the_bound_with_the_count_left_out`, `test_a_count_of_kinds_too_long_for_the_usual_room_still_keeps_the_bound`, `test_the_room_for_the_count_is_spec_s_below_a_billion_kinds`, `test_a_long_case_is_cut_at_64_with_the_first_8_hex_of_its_digest`, `test_long_cases_that_share_a_prefix_past_the_cut_give_different_lines`, `test_cases_the_escape_makes_equal_stay_distinct` |
| R-6, the logical time `instant(n)` (S11, answer 1) | `test_the_time_is_the_logical_instant_of_the_index` |
| R-6, S11's pick is the merged line | `test_the_line_is_spec_s_byte_for_byte` (7 calls), `test_the_time_and_the_kinds_are_spec_s`, `test_every_refusal_type_the_contracts_name_is_a_kind_of_the_line` |
| C-B3.17: handed out, never held; no sink, no line | `test_the_sink_is_handed_exactly_the_one_line_and_the_guard_says_emitted`, `test_with_no_sink_bound_no_line_is_made_and_the_guard_says_nothing`, `test_the_base_holds_neither_the_sink_nor_the_line_afterward` (each operation's name; no list, dict or set in the module) |
| C-B3.13, C-B5.18, R-6: one guard, `Exception` and never `BaseException` | `test_a_failing_sink_gives_cannot_be_determined_and_nothing_raises` (4 errors), `test_an_interrupt_in_the_sink_is_not_swallowed` (`KeyboardInterrupt`, `SystemExit`, `GeneratorExit`), `test_a_programming_error_raises_before_any_sink_is_called`, `test_what_a_sink_returns_is_ignored` |

## Stand-ins

- `tests/support/sink.py::Sink`, the emulated log sink: test support, standing in for the custodian's sink (S11 answer 3's standard error is WP47's).
- Raising and interrupting sinks, written in the tests, standing in for a failing destination.

## Reuse (mission R-16)

- **`spec/`.** `spec/functional/base.py`: `call_line`, `_case_text`, `instant`, `OPERATIONS`, `LINE_BOUND`, `CASE_CUT`, `OTHER` and `KINDS` are taken over, with the departures under call 4. `spec/logical/listing.py`: `run_with_listing`'s `sink` and its `except Exception` guard become `emit`; `_act_line` shows how an operation gives its kinds and its last entry's hash, which is WP45's. The tests follow `tests/functional/test_functional_call_line.py` (escapes, surrogates, the cut, section 5's kinds) and `tests/logical/test_logical_call_line.py` (the raising sink, the interrupt, no sink, the weak reference), and use `tests/support/sink.py`.
- **The closure.** `notes/mission-3/closure/fishery/ledger.py`: `emit`, the one guard giving `emitted` or `cannot be determined`, taken over. `Logged` keeps each hand-over's outcome and never a line; the base keeps neither, so the outcome goes back to the caller.
- **The first mission at P (`f2d8fcec7685`).** `src/byoo/records/hooks.py`: its clock and actor are callables the caller injects, as the sink is here. Nothing else fits, since the first mission had no call line.

## Runs

| Time | Run | Result |
|---|---|---|
| 11:59:31 | `tests/base/test_base_logs.py` on a skeleton `logs.py` | red: collection failed, since the test module called `instant` at import; the module's time made a literal |
| 11:59:38 | the same | red: 50 failed, 1 passed (the signature test, which the skeleton's signature met) |
| 12:00:07 | the same, `logs.py` written | 50 passed, 1 failed: the test's own filter of section 5 kept `warning` |
| 12:00:12 | the same, the filter fixed | green: 51 passed |
| 12:00:21 | `tests/base/test_base_logs.py`, `tests/conformance/`, `tests/physical/test_phys_unit_import_graph.py`, `tests/scripts/test_vocabulary_renames.py`, `tests/test_module_state_given_back.py`, `tests/test_no_state_at_import.py`, `tests/test_unique_test_basenames.py`; the suite command; `count_core.py` | green: 232 passed, 7 skipped, 187 xfailed; the suite below |
| 12:01 | ruff check and format; the vocabulary, identifier and crosswalk steps | clean after three test names lost the word *outcome* (the world's, glossary) |

## Round A (the fresh review's F1 to F4)

F1: the `+n` room holds back one character past the count's digits, not two, so no line below 10^9 kinds moves from `spec/`'s. F2: a time must be ASCII. F3: the "holds nothing" test also finds no list, dict or set in the module. F4: this trace.

| Time | Run | Result |
|---|---|---|
| 12:11:16 | `tests/base/test_base_logs.py` with round A's tests | red: 2 failed, F1's at case length 5 and F2's "did not raise"; F3's check passes, as a guard |
| 12:11:23 | the same, `logs.py` fixed | green: 52 passed |
| 12:11:46 | the targeted runs as before; the suite command; ruff; the vocabulary and identifier steps | green: 233 passed, 7 skipped, 187 xfailed; the suite below with 4369 deselected; clean |

After round A, `count_core.py` gives `thin_core_lines 220 of 14998`.

## The suite and the count

`uv run --frozen pytest -q -rxs -m conformance tests` at 12:01:

```
================================= conformance ==================================
208 clauses
by status: failing 190, not runnable 7, passing 11
by closing package or phase: WP42 41, WP43 30, WP44 34, WP45 51, WP46 29, WP47 4, WP48 1, custodian 7
by subject: spec 208
by package, of the inputs open in phase 4 (R-10): WP42 10, WP43 5, WP44 11, WP45 24, WP46 11, WP48 1
75 passed, 7 skipped, 4368 deselected, 207 xfailed
```

No failure and no XPASS; no clause moved. `scripts/count_core.py`: `thin_core_lines 219 of 14998` at `81b72ab96` (18 before), outside the core `stores 1`, no dependencies.
