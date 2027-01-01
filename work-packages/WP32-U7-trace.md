# WP32-U7: trace of the proof for D-2's top two

The unit writes `notes/mission-3/research/reuse/proofs/` under the WP32 scope (R-4, default 3) and its brief, `work-packages/briefs/wp32-u7-brief.txt`, with the brief's hold: the TLA+ specification, its configurations, `run.sh` and its README section are written, and `tla2tools.jar` is neither fetched nor run, pending the chief engineer's approval through the ACE. The Hypothesis proof ran. Worked in the worktree `WP32-U7`, cut from dev at `c5929d882`. Recorded Thu 31 Dec 2026, 19:08 (`TZ=America/New_York date`).

## What was read

- `AGENTS.md`; the brief; `notes/mission-3/research/reuse/recommendation.md` in full (sections 3 and 5 for the proof); `state-machines.md`'s three questions and its TLA+ and Hypothesis entries; the reuse README's Words.
- `notes/mission-3/design/sequencing.md`, E-1 to E-12; the contract rows C-B5.25 to C-B5.37 (`adapter.md`), C-B3.8 (`bindings.md`) and C-P4.8 to C-P4.13 (`parts.md`).
- `tests/contract_examples/fishery.py` and its tests; `tests/functional/test_move_identity.py`; `tests/support/world.py` (the emulated world, its sensors' news and its actuator); in `spec/functional/base.py`, the move table, `HeldState`, `settle`, `advanced`, `spend`, `never_replayed`, `entry` and `check_chain`.
- No private source was opened, and no read-only clone was read.

## Judgement calls (the writer's, as defaults)

1. **The reference, `Plain`, is a plain statement of the null batch, written apart from `spec/`.** It imports only the fishery's constants and its regrowth law, which are the game's declarations, not the base's machinery; its receipt table (`SETTLES`) and its guards are restated, so that agreement means something. The invariants use `spec/`'s move table where they check `spec/` against the contract's own table.
2. **Rules for what `spec/` does not implement are left out, not faked**, and the README lists them: the pool and batches, signals at their own index, refusal at entry with no index, per-actor order, identity span, a batch's state, the switches, an execute's answer and bound, the base keeping chain heads, a restart, a second actor, queries. A malformed haul is not generated, since `spec/` gives it a resolution and an $n$ where C-B5.29 gives none.
3. **The proof keeps the chains' heads.** `spec/`'s `entry` takes the predecessor from the pipeline, so the proof acts as the pipeline and checks each case's chain with `check_chain` after every step.
4. **The gauges' reading is compared on harvests only.** Other calls carry a reading only as news of a change (`Sensor.news`), which the reference would have to restate token by token; left out and said.
5. **A queued move's done receipt writes nothing to the emulated world**, as `tests/support/world.py` has it, and both the reference and the specification follow the base there. The fixed sequence settles its queued harvest by a mismatch, so the trace depends on nothing the emulated world leaves out.
6. **A disagreement is counted, not raised, only for one kind**: a repeat whose first move has settled. Every other disagreement fails the run. So the generated sequences go on checking every invariant while reporting that kind (section 4 of the README).
7. **Hypothesis is pinned** (`uv run --with hypothesis==6.179.0`, the version the recommendation cites) **and derandomised**, so each run prints the same counts; 300 sequences of up to 30 steps, about ten seconds.
8. **The TLA+ trace is TLA+ lines, not JSON.** The recommendation says JSON; reading JSON in TLC needs a module outside the standard ones. The Hypothesis script writes the lines from `spec/`'s outcomes and compares them with `FisheryTrace.tla` on every run, so the file cannot drift from the base. A line no step matches ends TLC in a deadlock, so the trace configuration checks deadlock and the specification's does not.
9. **`survey` is the specification's own execute.** The fishery declares none, and the brief asks for the execute's bound as a safety property over the clock; the README says so.
10. **Both batch criteria in one run.** The null and a time criterion are chosen in the initial state, so one TLC run checks the null's batch and, under the time criterion, the liveness property; the null's waiting signals are why liveness is stated for the time criterion only (recommendation, section 5).
11. **The clock moves only once no batch is due** (C-B5.31: the base closes a batch when its criterion is met), which is also what lets weak fairness carry the liveness property within the bound.
12. **An admitted write is fixed as applied, queued or stale in its own step**, as `spec/`'s `settled` passes through queued within a resolution; so *stale only from queued* is checked for later steps. Said in the README.
13. **The bound** (quota 3, hauls 0 and 2, one identity, four items received while the clock reads 0 or 1, clock to 4) is chosen to check within the brief's minute. Unconfirmed until TLC runs.
14. **`run.sh`** downloads to a `.part` file and moves it into place only if its size and SHA-256 are the pinned ones, rechecks the cached jar on every run, and keeps TLC's state directories under `.cache/`. `tla/.gitignore` holds `.cache/` and TLC's trace-file pattern, the only ignore lines added.

## The finding

A repeat after its first move has settled replies with the state kept when the identity was spent (`HeldState.spent`; `settle` does not update it): queued, where C-B5.26 with C-B5.25 gives the move's state now, stale or applied. The fixed sequence's last call shows it, and 43 repeats of the generated runs (after the review round's queue check; 17 before it); the TLA+ trace check should stop at the same line. R-4 keeps this unit out of `spec/`, so it is reported to the ACE, not fixed here.

## Left out, and why

- The ticket desk (the recommendation's fallback for the ledger slot's rules): no claim here needed the ledger slot's rules.
- `notes/mission-3/research/reuse/README.md`'s index: not in the brief's list of files.
- TLC: not run, by the hold.

## Checks

- `uv run --with ruff ruff format` and `ruff check` on `fishery_machine.py` (the repository's settings; `notes/` is outside the default lint, so the file is named): clean.
- `uv run --with hypothesis==6.179.0 python notes/mission-3/research/reuse/proofs/hypothesis/fishery_machine.py`: exit 0, 19:07; after the review round, exit 0 at 19:24, output pasted whole in the README.
- `sh -n run.sh`: clean; its size-and-hash check, run on a scratch file with no download, refused it.
- `scripts/check_vocabulary.py --terms scripts/vocabulary-prose-terms.txt --base notes/mission-3/research/reuse`: no listed word in the new files; its three reports are `evidence.md`'s known lines (U5's and U6's traces).
- `git diff --stat` shows neither `uv.lock` nor `pyproject.toml`, and nothing under `spec/` or `tests/`.

## Size

About 610 hand lines, not blank, against the brief's 300: the script 279 (the reference, the machine's rules and five invariants, the fixed sequence, the table), the specification and its trace 190 and 34, `run.sh` 36, the README 71 (about 48 without the paste); the README's pasted run and the trace's 23 generated lines are not counted. The specification states both criteria and the execute's bound because the brief's item 2 asks for them.

## Review round (PASS WITH FIXES)

Thu 31 Dec 2026, 19:24 (`TZ=America/New_York date`), one commit on `b38465bee`, the hold kept (no jar, no TLC, no network). The finding is confirmed as a defect on dev and is fixed in `spec/` by WP31-U6f, which also updates this proof's pinned expectations; they are left as they are here. F2: the local JDK path replaced by `JAVA=/path/to/jdk/bin/java` in the README and `run.sh`. F3: `move_machines` also asserts that the base's queue is `Plain`'s; rerun, the README's run refreshed (8269 and 6536 checks, 43 repeats; the reviewer's 8516, 6525 and 22 came from a differently placed line, and derandomised runs seed from the source, so the counts follow the file; two runs of this file agree). F4: overcatch through a queued harvest later settled done added to both could-not-check lists, with a comment above `QuotaKept`. F5: the C-B3.8 bullet says the base's linking is not checked. F7: every TLA+ claim put in the future or conditional. F8: the unit id dropped from the two code headers. F9: the README's size given without the paste. Optional: the trace module's `k` renamed `matched`.
