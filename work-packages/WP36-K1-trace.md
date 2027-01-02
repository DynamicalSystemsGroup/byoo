# WP36-K1: trace of the closure table and the amendment

The unit writes D-1, `notes/mission-3/closure/README.md` (G1; R-1, R-2), and D-5, `notes/mission-3/closure/mission-amendment.md` (G5), under `work-packages/briefs/wp36-common.txt` and `work-packages/briefs/wp36-k1-brief.txt`. Worked in the worktree `WP36-K1`, on branch `WP36-K1` from dev at `4593466da`, on Fri 01 Jan 2027 from 02:34 to 02:40 (`TZ=America/New_York date`).

**No private source was opened, and no node was run.** Documents only: no code was written and no test or node was run beyond the checks below. No reference clone was read or entered, and no web page was fetched.

## What was read

`AGENTS.md`; the two briefs; `work-packages/WP36-scope-of-work.md` whole; `work-packages/WP36-decisions.md` (both rows); `work-packages/MISSION-3-decisions.md`, Fri 01 Jan 2027, 02:21 and 02:22; `MISSION-3.md`, the high-level plan and the deliverables table; `notes/mission-3/design/README.md`, the Contracts, Studies and Findings tables; `notes/mission-2/architecture/contracts/README.md`, the id table; `parts.md`, the C-P1, C-P2 and C-P4 invariants; `adapter.md`, the C-B5 invariants; `notes/mission-3/design/whole-design-review.md`, section 2 (PC1 to PC4); `notes/mission-3/research/reuse/roundtrip/README.md` whole, `worker.md` whole, `findings.md` whole, and the test names in `tests/`; `test_compare.py`, `test_app.py` and `test_worker.py` at their heads, to see which run through the node; `work-packages/WP33-U5-trace.md`, Checks; `notes/mission-3/research/hookup-layer/README.md`, sections 1 and 2; `work-packages/WP34-decisions.md` and `WP35-decisions.md`, their last rows; `work-packages/WP35-scope-of-work.md`, its deliverables and units; `tests/contract_examples/fishery.py`, its head and slot; `docs/vocabulary/glossary.md`, section 8; `scripts/vocabulary-prose-terms.txt`; `work-packages/INDEX.md`, rows 22 to 36.

WP35's `mitigations/` and `coverage/` are not merged, so the table cites WP35's units (M1 to M6) and the 02:32 row; WP34 has its method only (U1), so no hookup has a leading call yet.

## Calls, each with its reason

1. **"Working" rests on runs through the node whose output is pasted.** `compare.py` (RT-C) and `compare_worker.py` (RT-W) are comparisons through the node, pasted whole in `roundtrip/README.md` and `worker.md`; `test_profile.py` and `test_gaps.py` run through the node and are in `run.sh`'s run of 01:59, pasted in `WP33-U5-trace.md` (49 passed). `test_app.py`, `test_compare.py` and `test_worker.py` run without the node, so no status rests on them alone.
2. **"Working in part"** is used where some of a contract's clauses run through the node and the rest do not, as the brief's "parts of C-P1, C-P2, C-P4 and C-B5" asks; it counts as missing for the close. The study rows whose own components carry those clauses (S1, S2, S8, S9) read the same, with the calls cited, so a study row and its contract row never disagree.
3. **The engine reads working**: RT-C, RT-P and the smoke test. The release is v0.38.17 by the ACE's ruling; F-1 is a gap line, not a status.
4. **C-B1 reads stand-in in part, not working**: the adapter WP33 binds is `spec/`'s emulated one over its emulated world, a substitute with no platform behind it (default 3's reasoning). S8 and S9 are byoo's own components reading and writing through it, so their clauses can be working.
5. **S5, S11, C-P3 and C-K2 read missing** although the fishery touches them: its ledger slot is empty, its metric is computed but never compared, and no test names C-K2's clauses.
6. **Rows that a default makes stand-ins at the close read missing now**, with the default named (S13, PC3, the hookups): nothing of theirs exists yet, and the brief asks for the status now.
7. **C-B4** will be a stand-in at the close because no credential may be used, and no default names it. Under the standing rule (02:22, item 1) this goes to the PM as a new gap, for a default or a T page.
8. **The amendment** carries the scope's draft, with one change: "the CometBFT engine" for "the engine", since phase 0's row uses "the engine" for the pruned one. The page says so and leaves the choice to the ACE. His words are not quoted; the 02:21 row is cited.
9. **The units in the last column** follow the scope's Units table: E1 world model, rules, metrics, roles and authority; E2 couplings, estimate, potentials, playbooks; E3 execute job, hookups, sensors, actuator; E4 ledger, logs, mitigations; E5 the adapter and the image. C-K1 to C-K6 follow the parts they join.

## Checks

```text
$ uv run --frozen ruff format --check notes/mission-3/closure
2 files already formatted
$ uv run --frozen python scripts/check_vocabulary.py --terms scripts/vocabulary-prose-terms.txt --base notes/mission-3/closure
vocabulary: no listed word in notes/mission-3/closure (13 terms, 0 allowed hits)
$ grep -rnE '([0-9]{1,3}\.){3}[0-9]{1,3}' notes/mission-3/closure | grep -v '127\.0\.0\.1'
(empty)
$ grep -rnoE 'v0\.[0-9]+\.[0-9]+' notes/mission-3/closure | grep -v 'v0\.38\.17'
(empty)
```

No Python was written, so `ruff check` has nothing to check. Section 8 was read by eye against both pages. `tests/scripts/test_no_local_paths.py`, run after staging: 2 passed.

## The kit's supply (the second K1, `work-packages/briefs/wp36-k1-brief.txt`)

The brief names this file, which already holds the first K1's trace, so this section is added below it. Worktree `WP36-K1`, branch `WP36-K1` from dev at `5d4fafecf`, Fri 01 Jan 2027 from 21:07 (`TZ=America/New_York date`). No private source opened; no reference clone read; no node run.

**Read:** the brief; `tests/support/world.py` (`Actuator.actuate`) and its tests; `tests/support/harness.py`; `spec/functional/base.py` (`declared_change`, `settled`, `actuation_state`, `MoveResult`); C-B1.14 in `bindings.md`.

**Calls:**

1. **The same path as "no receipt".** A supply that raises an `Exception`, or gives anything that is not a `Mapping`, settles the move by `actuation_state(has_change, True, False)`, the call the Shock's "no receipt" disposition takes: queued, with no names, no changes and no write, and the world returned as it stood after the outside change. No new value.
2. **A `BaseException` propagates** (`except Exception`, marked `noqa: BLE001` as the brief asks for any exception).
3. **The `LookupError` is unchanged.** A mapping that lacks a value the declarations name, or no supply at all, is a test's wiring, not an answer of the systems of record; C-B1.14's rule does not cover it.

**Red first** (before the fix): the new test failed with the supply's `RuntimeError` out of `actuate`; a scratch run gave `AttributeError` (`.keys()`) for a supply returning `None` and one returning a list.

**Checks** (after the fix): `ruff check` and `ruff format --check` on `tests/support`, clean. `tests/support` 46 passed; `tests/closure` 3 passed; `tests/contract_examples` 157 passed, 14 xfailed; `tests/guides` 7 passed; `tests/logical` and `tests/physical` 1899 passed, 6 xfailed. The level 1 games on the lock alone: firm 19, guild 16, media_outlet 8, supply_chain 18 passed. The closure's fishery and the coverage tests need the `--with` packages their READMEs name and were not run.
