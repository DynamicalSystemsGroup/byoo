# WP42-W1: trace

The seam (WP42's W1 row; D-1, D-2's frame, D-8's frame changes; defaults 1, 2, 4, 5, 8, 9, 10 and 15), for PM15. Worktree `../byoo-wt/WP42-W1`, branch `WP42-W1`, from `dev` at `8ef907e9f`. Started Sat 02 Jan 2027, 11:57 (`TZ=America/New_York date`).

## Commit 1: the registry frame (default 5), first, for WP43-L1 to merge

- `tests/conformance/test_conformance_registry.py`, the frame's three changes. `base` joins `SUBJECTS`. A passing `spec` entry names `closes`, one of WP42 to WP49. A passing `base` entry names no `closes` and may name `spec_lag`, the `spec/` tests that stay strict-xfail, which the strict-xfail agreement check accepts as it accepts a failing entry's tests. `OPTIONAL` gains `"passing": {"closes", "spec_lag"}`, with the rule by subject in `status_problems`. `spec_lag` is held to the same form as `tests` (a test under `tests/`).
- The plants. "A subject not yet allowed" (`base`) becomes "an unknown subject" (`src`). New refused plants: a passing `base` entry with `closes` (the old "passing with a closing package", now on `base`); a passing `base` entry whose `spec_lag` is outside `tests/`; a passing `spec` entry with no `closes`; a passing `spec` entry closed outside phase 4; a `spec_lag` on a `spec` entry. New good samples: a passing `base` entry, one with `spec_lag`, and a passing `spec` entry with `closes`. The strict-xfail plant gains a mark a passing `base` entry's `spec_lag` names (accepted) and the same named from a `spec` entry (refused).
- `tests/conformance/registry.yaml`: `closes: WP45` on C-K7.1 to C-K7.3, C-K7.5 to C-K7.8, C-K1.5 and C-B5.24, and `closes: WP44` on C-B1.13 and C-B2.8 (the eleven edits, `MISSION-3-decisions.md` 11:40 item 3). WP42's two re-points: C-B1.18 to WP44 (11:50, A1) and C-P3.8 to WP45 (11:50, A2), each with a reason comment. The header names the passing entry's two new fields. WP43's re-points are left to WP43-L1. No entry moves to `base` in this commit; `spec_lag` is first used at W4 (C-P3.5, C-K4.3).

| Time | Run | Result |
|---|---|---|
| 11:57:47 | the new plants and samples, on the old frame | red: 17 failed (every malformed-entry case, since the good samples on `base` were refused, and the strict-xfail plant) |
| not kept | the frame's changes (the run's time was not recorded) | green on the plants; red on the real registry, the eleven passing entries naming no `closes` |
| 11:58:22 | the eleven edits and the two re-points | green: `tests/conformance/` 40 passed, 7 skipped, 187 xfailed; the suite below |
| 11:58:46 | ruff check and format; the vocabulary and identifier steps; the import graph, renames and module-state tests; the count | clean; 125 passed |

The suite, `uv run --frozen pytest -q -rxs -m conformance tests`, at 11:58: only the closing packages of failing entries moved (WP42 41 to 39, WP44 34 to 35, WP45 51 to 52).

```
208 clauses
by status: failing 190, not runnable 7, passing 11
by closing package or phase: WP42 39, WP43 30, WP44 35, WP45 52, WP46 29, WP47 4, WP48 1, custodian 7
by subject: spec 208
by package, of the inputs open in phase 4 (R-10): WP42 10, WP43 5, WP44 11, WP45 24, WP46 11, WP48 1
79 passed, 7 skipped, 4317 deselected, 207 xfailed
```

Count: `thin_core_lines 18 of 14998`, outside the core `stores 1`, no dependencies (unchanged).

## Commit 2: the seam

- `src/byoo/values.py` (D-1): `finite`, the finiteness check (base defect 34, row 34). The conversion is guarded, so `10**400` answers `False` and never raises. `is_name`: a declared name is exactly a `str`, not empty. `comparable`: an `int` or a non-empty tuple of `int` (default 15).
- `src/byoo/declared.py` (D-1):
  - `Refusal`: the check, the part or coupling, and the declared names or places, never a value (LR-6, K-S2). It holds only exact text, names are shown cut and escaped, and it raises `TypeError` if the base builds one from anything else.
  - `AssemblyRefused(ValueError)`: every refusal, with a message bounded at 4,000 characters that counts the rest.
  - `DeclaredNames`, fixed at W1: `kinds`, `world_event_kinds`, `stages`, `aicc`, `actions`, `conditions`, `process_event_kinds`, `places`, `roles`, `metrics`, `metric_rules`, `couplings`.
  - The AICC steps' field is `aicc`, not default 3's `aicc_step`, because the identifier check retires `step` (PM15's call, to carry into W3's brief; no allow row).
  - `Slot`: the slot interface, a `part` and `refusals(names)`.
  - `read_names`: a collection of names read, with one refusal per fault.
- `src/byoo/game.py` (D-2's frame): `Declaration` (a name and the slots, no parts yet) and the frozen `Game` (the declaration and the declared names).
- `src/byoo/assembly.py` (D-2's frame): `check` gathers every refusal in order (the declaration itself, its name, the slots' form, each slot's own check over the declared names); `assemble` returns the `Game` or raises `AssemblyRefused` with all of them. It calls no hookup, oracle or coupling.
- `tests/conformance/inputs.yaml`: row 34 closed, `commit: TBD`, for PM15 to fill at the gate.

No registry clause moves to `base` in W1: the W1 row closes row 34 only, and its clauses start at W2.

### Clauses and their tests

No clause of R-1 is closed here. The tests of the seam:

| What | Test |
|---|---|
| Row 34: the overflow's site in `spec/` (`duration_iso`, not edited), and `finite` answering `False` for `10**400`, `-10**400`, `2**1024`, infinities and NaN | `tests/base/test_base_values.py::test_the_overflow_site_spec_keeps_raises_where_its_docstring_promises_a_value_error`, `::test_a_number_past_float_range_or_not_finite_is_answered_false_never_raised` |
| A comparable version (default 15); a declared name as exact text | `test_base_values.py::test_a_comparable_version_is_an_int_or_a_nonempty_tuple_of_ints`, `::test_a_declared_name_is_exact_nonempty_text` |
| The refusal's words, never a value; the bounded error; the fixed names; the slot interface; `read_names` | `tests/base/test_base_declared.py` (7 tests) |
| Every refusal at once; a non-declaration refused, never raised; the game object frozen; each slot's check read once | `tests/base/test_base_assembly.py` (5 tests, 8 cases) |

### Stand-ins

`Counted` in `test_base_assembly.py` is test support: a slot standing in for WP43's ledger slot (the real one arrives at W6). It counts its calls and gives planted refusals.

### Reuse (R-16)

- **`spec/`:** `logical/declarations.py`'s `OutsideDeclared` (a `ValueError` subclass) gives `AssemblyRefused` its base class, and its `__post_init__` refusal style gives `Refusal`'s. `refuse_envelope` is the model for a refusal that names declared names, not values. `logical/clock.py::duration_iso` is the planted overflow site (not edited; default 10).
- **The games and the closure:** `firm3.py::_amount` (an int past float range is not an amount, caught at `OverflowError`) is `finite`'s guard. `fishery/declared.py::check_world`'s version test is `comparable`.
- **The first mission (at `f2d8fcec7685`):**
  - `process/assembly.py`: `AssemblyError` and its bounded `_message` become `AssemblyRefused` and `_message`. `Rejection`'s shape becomes `Refusal`, without `found`, which states the offending value (LR-6).
  - `assembly/reason.py`: one reason type for every check.
  - `assembly/__init__.py`: `check` and `assemble` run their independent checks and report every reason (the retired `Outcome` is not kept).
  - `process/kinds.py`: the `Names` collector, simplified to `read_names`.
  - `kinds_of.py::kind_among`: kinds compared by identity (`type(x) is ...`).

### Runs

| Time | Run | Result |
|---|---|---|
| 12:00:59 | `test_base_values.py`, before `values.py` | red: collection error, no module |
| 12:01:12 | the same, with `values.py` | green: 21 passed |
| 12:01:43 | `test_base_declared.py`, before `declared.py` | red: collection error |
| 12:02:09 | the same | green: 7 passed |
| 12:02:25 | `test_base_assembly.py`, before `game.py` and `assembly.py` | red: collection error |
| 12:02:40 | `tests/base/` | green: 36 passed |
| 12:02:49 | row 34 closed; `tests/conformance/`; the suite | green; WP42's open rows 10 to 9 |
| 12:03:08 | ruff; the vocabulary and identifier steps; import graph, renames, module state and `tests/base`; the count | clean; 161 passed |
| 12:04:09 | docstrings trimmed to keep the unit under 600; `tests/base/` | green: 36 passed |
| 12:04:31 | the suite; `tests/conformance`, import graph, renames, module state, `tests/base`; ruff; the vocabulary and identifier steps; the count | green: 201 passed, 7 skipped, 187 xfailed; clean |

### The suite and the count

`uv run --frozen pytest -q -rxs -m conformance tests` at 12:04:31:

```
208 clauses
by status: failing 190, not runnable 7, passing 11
by closing package or phase: WP42 39, WP43 30, WP44 35, WP45 52, WP46 29, WP47 4, WP48 1, custodian 7
by subject: spec 208
by package, of the inputs open in phase 4 (R-10): WP42 9, WP43 5, WP44 11, WP45 24, WP46 11, WP48 1
79 passed, 7 skipped, 4353 deselected, 207 xfailed
```

`scripts/count_core.py`: `thin_core_lines 287 of 14998` (18 before W1), outside the core `stores 1`, no dependencies.

### Size

Commit 1 was 103 (code, tests and data). Commit 2's count is in the numstat sent to PM15 before the commit.

## Round A (the fresh review's findings 1 to 6 and 8, and the ACE's int bound)

The round came to 92 counted lines, past its 60. I stopped and reported before committing, and the ACE took it as one round (option (a); PM15's relay).

- **F1:** a slot's check must give a tuple of `Refusal`. Anything else (`None`, a text) is refused at `slots[k]` as "a slot's check gives a tuple of refusals", so no value reaches the message. The protocol is annotated `tuple[Refusal, ...]`.
- **F2:** only a tuple of slots is accepted ("the slots are a tuple"), and `Declaration.slots` is `tuple[Slot, ...]`. There is no early return, so the other checks still run (R-6).
- **F3:** `read_names` takes a tuple or a list only, since a set's places are unstable.
- **F4:** a refusal's line over `2 * NAME_SHOWN` is cut and escaped, so one over-long refusal hides no other.
- **F5:** `finite`'s bit-length pre-read is gone (`math.isfinite` raises `OverflowError`, which is caught). The reuse is `firm3._amount` alone; `shown.py::int_text` guards text conversion, not float, and is struck from the reuse list above.
- **F6:** `disagreements` also names a `spec_lag` test that is not strict-xfail, with one plant.
- **F8:** the frame's middle run time was not kept, and the table says so.
- **The ACE's ruling (WP42-decisions):** a comparable version's ints are bounded to 64-bit signed. The ruling also lets W6 or WP44 extend `DeclaredNames` with defaulted fields, or pass more to `refusals`, without breaking WP43's L2; that needs no code change here.

| Time | Run | Result |
|---|---|---|
| 12:13:02 | the tests of F1 to F4 and F6, on the committed code | red: 7 failed |
| 12:13:43 | the fixes | green: `tests/base`, `tests/conformance` 79 passed, 7 skipped, 187 xfailed |
| 12:14:31 | the 64-bit bound's test, with the bound | green: 22 passed |
| 12:14:41 | the same values against `HEAD`'s `values.py`, loaded from the scratchpad | red: all four accepted as comparable |

12:15:56: the suite unchanged from commit 2 (79 passed, 7 skipped, 207 xfailed; WP42 39 clauses, 9 open rows); `tests/conformance`, import graph, renames, module state and `tests/base` 205 passed; ruff and the vocabulary steps clean; `thin_core_lines 284 of 14998`.

## Round B (the ACE's rename)

`Slot` becomes `AssemblyCheck` (in `declared.py`, `assembly.py`, `game.py` and the tests), and `Declaration.slots` becomes `checks`. The glossary's *slot* is a part of a game with a fixed job. WP44's hookups will bring their own checks through the same interface, and they are not slots. So the interface is named for what it is, in the glossary's words and the contracts' "assembly checks", and its method stays `refusals(names)`. The refusals read "the checks are a tuple" (at `checks`), "an entry is an assembly check" and "an assembly check gives a tuple of refusals" (at `checks[k]`). Test names that speak of WP43's ledger slot and its check are kept, since that stand-in is a slot. No other unit imports the name yet (L1 holds only commit 1).

| Time | Run | Result |
|---|---|---|
| 12:17:18 | the tests renamed, on the old code | red: collection error, no `AssemblyCheck` |
| 12:17:31 | the rename | green: `tests/base` 40 passed |
| 12:18:08 | the wording trimmed to keep the round at 60, and the loop's names changed from `slot` to `each` and `checks` | green: 40 passed |

12:18:17: the suite unchanged (79 passed, 7 skipped, 207 xfailed); `tests/conformance`, import graph, renames, module state and `tests/base` 205 passed; ruff and the vocabulary and identifier steps clean; `thin_core_lines 284 of 14998`.

## Round C (the re-check's three items)

- `_message` runs every line through `_shown` with a bound of `2 * NAME_SHOWN`, so a short refusal whose `part` holds a raw line break is escaped and stays on one line. A line over the bound is now cut at 400 characters, not 200.
- The assembly check test that covers a hookups entry is renamed `test_an_assembly_check_giving_no_tuple_of_refusals_is_refused_never_raised_nor_shown`, and the planted non-check value is `"not an assembly check"`. The two names that mean WP43's ledger slot stay.
- `game.py`'s module docstring is rewrapped to 120 characters.

| Time | Run | Result |
|---|---|---|
| 12:21:59 | the new assertion and the renames, on the old code | red: 1 failed (the line break split the message) |
| 12:22:07 | the fix | green: `tests/base` 40 passed |

12:22:16: the suite unchanged (79 passed, 7 skipped, 207 xfailed); `tests/conformance`, import graph, renames, module state and `tests/base` 205 passed; ruff and the vocabulary and identifier steps clean; `thin_core_lines 283 of 14998`.
