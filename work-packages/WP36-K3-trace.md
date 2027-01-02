# WP36-K3 (issued as WP36-K1): trace

The kit's supply guard (`work-packages/briefs/wp36-k1-brief.txt`). The brief named the unit K1 and this trace `WP36-K1-trace.md`; WP36-K1 was already the closure table's (`0e17e0bf9`), so the records name it K3 (`WP36-decisions.md`, Fri 01 Jan 2027, 21:08). Worktree `WP36-K1`, branch `WP36-K1` from dev at `5d4fafecf`, Fri 01 Jan 2027 from 21:07 (`TZ=America/New_York date`). No private source opened; no reference clone read; no node run.

**Read:** the brief; `tests/support/world.py` (`Actuator.actuate`) and its tests; `tests/support/harness.py`; `spec/functional/base.py` (`declared_change`, `settled`, `actuation_state`, `MoveResult`); `tests/support/faults.py` (sensor faults only; no actuation path); C-B1.14 in `bindings.md`.

**Calls:**

1. **The same path as "no receipt".** A supply that raises an `Exception`, or gives anything that is not a `Mapping`, settles the move by `actuation_state(has_change, True, False)`, the call the Shock's "no receipt" disposition takes: queued, with no names, no changes and no write, and the world returned as it stands (round A: the live world, so a supply that wrote and then raised leaves no stale snapshot). No new value.
2. **A `BaseException` propagates** (`except Exception`, marked `noqa: BLE001` as the brief asks for any exception).
3. **The `LookupError` is unchanged.** A mapping that lacks a value the declarations name, or no supply at all, is a test's wiring, not an answer of the systems of record; C-B1.14's rule does not cover it.

**Red first** (before the fix): the new test failed with the supply's `RuntimeError` out of `actuate`; a scratch run gave `AttributeError` (`.keys()`) for a supply returning `None` and one returning a list.

**Checks** (after the fix): `ruff check` and `ruff format --check` on `tests/support`, clean. `tests/support` 46 passed; `tests/closure` 3 passed; `tests/contract_examples` 157 passed, 14 xfailed; `tests/guides` 7 passed; `tests/logical` and `tests/physical` 1899 passed, 6 xfailed. The level 1 games on the lock alone: firm 19, guild 16, media_outlet 8, supply_chain 18 passed. The closure's fishery and the coverage tests need the `--with` packages their READMEs name and were not run.

## Round A

From the fresh review (passed with fixes), Fri 01 Jan 2027 21:28 (`TZ=America/New_York date`).

**The review's suite counts** (at `99214a032`): `tests/support` 46 passed; `tests/contract_examples` 157 passed, 14 xfailed; `tests/logical` and `tests/physical` 1899 passed, 6 xfailed; the level 1 games 19/16/8/18 passed (firm, guild, media_outlet, supply_chain); the closure's fishery 119 and coverage 155 passed with the pins their READMEs name; `tests/scripts` 1537 passed, 4 skipped.

**Calls:**

1. **The `LookupError` carve-out is pinned.** `test_a_supply_whose_mapping_lacks_a_declared_value_raises_and_writes_nothing`: a mapping without the declared name raises "nothing supplies" and the case stays `(10.0, 1)`. It passes on `99214a032`; under the mutant where a partial mapping answers queued (`or missing - supplied.keys()` added to the guard) it fails with `DID NOT RAISE LookupError`. Mutant reverted.
2. **The failure branch returns the live world.** `test_a_supply_that_writes_then_raises_returns_the_live_world`: red before the fix, the returned world held `("c1", "reading_a"): (12.0, 1)` where the live world held `(13.0, 2)`; green after `world.py` returns `self.world.snapshot()`.
3. **The K1 trace restored** from `5d4fafecf`; the branch no longer touches it.

**Checks:** `tests/support` 48 passed; `ruff format --check` and `ruff check --no-force-exclude` on both touched files, clean; the vocabulary check, no listed word (13 terms, 43 allowed hits); `tests/scripts/test_no_local_paths.py` after `git add`, 2 passed.

**Numstat** (`git diff --cached --numstat`): `tests/support/test_support_world.py` 17/0 and `tests/support/world.py` 1/1, 19 counted; beside the count, the trace notes `WP36-K1-trace.md` 0/16 (restored) and this trace.
