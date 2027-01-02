# WP41-F2: trace

The registry, run against `spec/` (D-5; R-6 to R-8, R-11; `work-packages/briefs/wp41-f2-brief.txt`). Worktree `../byoo-wt/WP41-F2`, branch `WP41-F2`, cut from `dev` at `cb4465204`. Written Sat 02 Jan 2027, 09:57 (`TZ=America/New_York date`).

## Read

The brief; `AGENTS.md`; `WP41-scope-of-work.md` (D-5, R-6 to R-11, defaults 6 to 11, the blast radius) and `WP41-decisions.md` (09:46); the eighteen contracts' invariants tables, read with `trade_study_checks`' `contracts`; the breakdown's package rows; Mission 2's test design, section 6; the about sixty clause ids cited under `tests/` and the test functions that cite them.

## Changes

- `tests/conformance/registry.yaml`: 208 entries, one line each (id, Version, status, closing package or phase, tests, subject, `n6`), in contract order. `n6` is null for F3 (R-9).
- `tests/conformance/test_conformance_registry.py`, the frame: R-6 (`clause_problems`), R-7 (`status_problems`), placeholders and R-8 (`uncollected`, over a `--collect-only` child run of every named file and the placeholder module; `uncited`, each passing entry's test files citing its clause as `expand` reads runs of ids), default 7 (`strict_xfails`, `disagreements`). Each check is shown failing on planted cases, then run on the registry.
- `tests/conformance/test_conformance_clauses.py`: `test_clause`, with no status of its own.
- `tests/conformance/conftest.py`: `pytest_generate_tests` makes `test_clause[<id>]` from the registry (strict-xfail naming the closing package, or a skip naming the phase); `pytest_terminal_summary` prints the count by status, closing package or phase, and subject when the run selects `conformance` or names the folder. Its docstring names the command.
- `tests/conftest.py`: the collection hook only (`tryfirst`, so `-m conformance` selects what it marks). It registers the mark, marks every named test and everything under `tests/conformance/`, and runs a failing entry's written test strict-xfail unless it already has its own xfail mark. A tree with no registry, such as the copy `test_module_state_given_back.py` makes, is marked by nothing.

## Runs

| Time | Run | Result |
|---|---|---|
| 09:54:50 | the frame, no registry yet | red: 5 failed (every check on the real registry), 19 passed (the planted cases, each asserting its check's failure) |
| 09:55:29 | `pytest -q tests/conformance` after the registry, placeholders and hook | green: 24 passed, 7 skipped, 186 xfailed |
| 09:55:59 | C-K7.4 planted failing with a passing test named | red as meant: the hook's strict-xfail turns it XPASS(strict), FAILED; registry restored byte for byte |
| 09:56:48 | targeted run after the hook tolerates a tree with no registry (`test_module_state_given_back.py` had copied the root conftest alone) | green: 346 passed, 7 skipped, 206 xfailed |

## Round A (the fresh review's fixes, the ACE's rulings)

| Time | Run | Result |
|---|---|---|
| 10:11:33 | `tests/scripts/test_vocabulary_renames.py`, before | red: "deployment" (one of WP23's four words) in `registry.yaml` and in `PHASES` has no kept row |
| 10:12:32 | the planted shared test (a failing entry, then a passing one, naming one passing test) under the hook with the last entry winning | red: the child run passes, so the test fails |
| 10:12:33 | the same, the failing entry winning | green: the child run is XPASS(strict), exit 1 |
| 10:13:13 | the suite command; `test_vocabulary_renames.py` and `test_module_state_given_back.py`; `pytest --markers` | green, no XPASS; 34 passed; the `conformance` mark listed, now registered in `pytest_configure` |

Changes: the hook keeps a failing entry for a test any entry names; the phase value `custodian`, each reason quoting its contract; C-P1.12 failing, WP42, with a placeholder; eleven clauses re-pointed to WP46 (C-B1.14, C-B1.15, C-B2.6, C-B3.8, C-B5.2, C-B5.7, C-B5.14, C-B5.16, C-B5.25, C-B5.29, C-B5.36), each of the five PM15 named for consistency having a later-receipt, signal or span case in its test form; C-B5.14's six PD-10 tests stay named on it; comments beside C-B3.8 and C-B5.26.

## Closing packages (default 9)

By contract, then by the clause's test form, as round A re-pointed it: C-P1 to C-P3, C-P5, C-P6, C-K1 to C-K4 and C-K7 are WP42 where the test form is a declaration refused or assembled, WP45 where it resolves moves (C-P1.9 to C-P1.11, C-P1.13, C-P2.1, C-P2.5 to C-P2.8, C-P2.10, C-P2.11, C-P3.1, C-P3.3, C-P3.6, C-P5.4, C-P6.1 to C-P6.4, C-P6.7, C-K1.4, C-K1.6, C-K1.7, C-K2.3 to C-K2.5, C-K2.7, C-K2.8, C-K3.6, C-K4.2, C-K4.5 to C-K4.7, C-K7.4), and WP44 where it needs a hookup, oracle or the roles mapping (C-P1.7, C-P1.8, C-P3.4, C-P5.2, C-P5.3, C-K3.5, C-K3.7). C-P3.5 and C-K4.3 are WP42, as the breakdown places the fourth form and several rules to an action. C-P4.1, C-P4.2 and C-P4.4 to C-P4.6, C-B3 and C-K5, C-K6 are WP43; C-P4.7 to C-P4.13, C-B1.14 to C-B1.16, C-B2.6, C-B3.8, C-B3.18, C-B5.2, C-B5.7, C-B5.14, C-B5.16, C-B5.25, C-B5.27 to C-B5.37 (receipts settled at a later index, signals, batches, the span) WP46, each test form holding such a case; the rest of C-B1, C-B2 and C-B4 WP44, with C-B1.18 WP42 (the breakdown's open-circuit check); the rest of C-B5 WP45 (C-B5.38 among them); C-B5.19 to C-B5.22 WP47; C-B5.23 WP48. Where a test form spans two packages, the later one closes it. No clause needed WP49.

**Not runnable here (default 10): seven.** C-B3.6, C-B3.7, C-B3.10, C-B3.11, C-B3.12, C-B3.15 and C-P4.3, each with the phase `custodian` and a reason quoting its contract: "Moved to the custodian's tooling", and its test form, "None in the base". The ACE ruled that they stay not runnable (round A).

**Failing with a test already written, strict-xfail (default 7):** C-K4.3 and C-P3.5 (`test_contract_potentials.py`, the two marked tests), and C-B5.14 (the six `test_remedy_*` tests of `test_physical_staleness_limits.py`, PD-10's stale test remedy). These keep their own marks, which the frame checks agree with a failing entry (eight tests).

## Passing entries, each against its test form (R-8)

Eleven after round A. Each named test varies and asserts what the last column of the clause's row states; every other cited clause was left failing where any part of its test form is not asserted.

- **C-K1.5** (`test_logical_grant_forms.py`): a grant to r1 at s1 allows {r1, r2} at s1 and refuses it at s2 and refuses {r2}; identities mapped to no role, including none at all, are refused with the same one type even under a grant with no role; a grant with no role allows every declared role.
- **C-K7.1** (`test_contract_couplings.py`): a coupling over its condition's kind assembles and its recording stub receives exactly its declared fact by name; one over a name outside, and one answering an undeclared condition, are refused naming the coupling and the name.
- **C-K7.2**: stubs answering true, false, cannot be determined with and without a reason, an answer outside its schema and a raise reach the guard as given, with the reason, and as malformed answer and code failure.
- **C-K7.3**: a move whose update gives nothing, with a coupling over the fact it writes: the stub receives cannot be determined; a stub answering cannot be determined under a MUST is refused cannot be determined, never not admissible.
- **C-K7.5**: malformed answer and code failure refuse a MUST and warn a SHOULD, naming the coupling; timeout, connection failure and an unresolved name give cannot be determined; a malformed declaration is refused naming the coupling, with no value shown.
- **C-K7.6**: three couplings, the second raising: all three are called and the first's and third's answers stand beside the second's code failure.
- **C-K7.7**: the stub's one argument is its facts by name; the answer is read inside the state check, whose only output is the verdict; the filling with the coupling equals the one without.
- **C-K7.8**: a game assembles the same with and without a coupling in the slot, with M-1's six kinds, and each join left off gives the same refusal with and without it.
- **C-B1.13** (`test_logical_reading_procedure.py`): a sensor with no procedure, or an empty one, is refused at assembly naming the sensor and no value; one declaring a procedure assembles, and a bare one among others is still named.
- **C-B2.8** (`test_logical_oracle_answer.py`): no path over the wiring from the answer to the observation or the actuator; an oracle offered as a sensor or as an actuator cannot be bound by the checks that exist; an oracle writing to a record on its own is neither seen nor refused.
- **C-B5.24** (`test_logical_undetermined_guard.py`): one game assembles under no handler, a refusing and a holding one, and the declaration has no handler field; under warn, hold and allow a MUST guard that cannot be determined is refused with nothing written (the desk's world and position unchanged); a SHOULD under the allowing handler keeps the handler's answer.

Cited and left failing, for the review: C-P1.12 (WP42, round A: its test sweeps `functional.base` and `logical.declarations` by field name only, and misses the records of `logical.oracles`, `logical.components`, `logical.clock` and `logical.resolution`), C-P1.13 (the forbidden combination), C-P2.5 (MAY, a process condition with a definition), C-P2.6, C-P3.3 (a duplicate name, reporting), C-P3.8 (a negative potential), C-P5.3, C-P5.4, C-K1.3 (a planted denial or hierarchy), C-K2.3, C-K2.5, C-K2.8, C-K4.7 (the fourth form), C-K7.4 (a schema that raises), C-B1.2, C-B1.5, C-B1.12, C-B1.14, C-B2.5, C-B3.2 (a fifth value), C-B3.4, C-B3.8, C-B3.9 (the chain of no case), C-B3.13, C-B3.16 (three operations built only as lines), C-B3.17, C-B5.1, C-B5.4, C-B5.6, C-B5.8 to C-B5.10, C-B5.15, C-B5.16, C-B5.18, C-B5.25 (a batch under C-P4.13), C-B5.26, C-B5.27 (the five operations), C-B5.29, C-K4.3 and C-P3.5 (written tests, failing).

## The suite

`uv run --frozen pytest -q -rxs -m conformance tests` (pasted below, summary lines; the XFAIL and SKIPPED lines are one per placeholder and per written failing test):

After round A (10:13):

```
================================= conformance ==================================
208 clauses
by status: failing 190, not runnable 7, passing 11
by closing package or phase: WP42 41, WP43 31, WP44 34, WP45 50, WP46 29, WP47 4, WP48 1, custodian 7
by subject: spec 208
64 passed, 7 skipped, 4256 deselected, 207 xfailed
```

No failure and no XPASS: 39 named test items and 25 frame checks pass, 187 placeholders and 20 written items fail by design, 7 placeholders skip.

## The count

`uv run --frozen python scripts/count_core.py` at `cb4465204` (F1 extends it beside this unit): `core_lines 0`, `limit_lines 14998`, no dependencies, "no core yet: no .py under src/byoo".

## Reused (R-16)

`trade_study_checks`' `contracts` (clause ids and Versions, R-6) and `expand` (runs of cited ids, R-8's citation check); Mission 2's test design, section 6 (a remedy not built is strict-xfail: the placeholders and the written failing tests); `phys_kit.py`'s note that phase 4 binds the same kit to `src/byoo`, its cases written against the kit's names alone: the registry's `subject` carries that move, clause by clause rather than the suite at once (default 8). The first mission's engine: nothing, since it predates the contracts.

## Outside the unit, for the report

- `test_move_identity.py::test_another_verified_actor_naming_a_spent_identity_is_refused_and_sees_nothing_of_it` passes against `spec/` while C-B5.26 (C-B5 0.25) says another actor's identity is a new move decided on its merits.
- `test_functional_chain.py` holds that the base keeps no head, the reading C-B3.8 now replaces.
- `test_logical_world_updates.py::test_each_kind_is_on_its_change_in_the_order_they_come` asserts observation, forecast, move within one resolution. C-P1.10 predates the test, and its test form's "move, observation and forecast in that order" can be read as one per run, respectively, or as an order within one resolution: an ambiguity, not a stale test. C-P1.10 stays failing either way.

The first two assert the reading their clause replaces; the ACE ruled that such a test never makes an entry passing, and a YAML comment beside C-B3.8 and C-B5.26 names each for its closing package to rewrite.
