# WP32-U7: trace of the proof for D-2's top two

The unit writes `notes/mission-3/research/reuse/proofs/` under the WP32 scope (R-4, default 3) and its brief, `work-packages/briefs/wp32-u7-brief.txt`, with the brief's hold: the TLA+ specification, its configurations, `run.sh` and its README section are written, and `tla2tools.jar` is neither fetched nor run, pending the chief engineer's approval through the ACE; the hold was lifted at 19:25 and TLC ran at 19:26 (The TLA+ run, below). The Hypothesis proof ran. Worked in the worktree `WP32-U7`, cut from dev at `c5929d882`. Recorded Thu 31 Dec 2026, 19:08 (`TZ=America/New_York date`).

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
13. **The bound** (quota 3, hauls 0 and 2, one identity, four items received while the clock reads 0 or 1, clock to 4) is chosen to check within the brief's minute; it checked in 13 seconds (below).
14. **`run.sh`** downloads to a `.part` file and moves it into place only if its size and SHA-256 are the pinned ones, and rechecks the cached jar on every run. After the hold was lifted it keeps everything outside the repository, in `TLA_CACHE` (default `${XDG_CACHE_HOME:-$HOME/.cache}/byoo-tla` since the delta round): the jar, and a `work/` copy of the modules and configurations where TLC runs and leaves its state folders and trace files. `tla/.gitignore` was removed with that change.

## The finding

A repeat after its first move has settled replies with the state kept when the identity was spent (`HeldState.spent`; `settle` does not update it): queued, where C-B5.26 with C-B5.25 gives the move's state now, stale or applied. The fixed sequence's last call shows it, and 43 repeats of the generated runs (after the review round's queue check; 17 before it); the TLA+ trace check stops at the same line (TLC, 19:26: `matched = 22`). R-4 keeps this unit out of `spec/`, so it is reported to the ACE, not fixed here.

## Left out, and why

- The ticket desk (the recommendation's fallback for the ledger slot's rules): no claim here needed the ledger slot's rules.
- `notes/mission-3/research/reuse/README.md`'s index: not in the brief's list of files.

## Checks

- `uv run --with ruff ruff format` and `ruff check` on `fishery_machine.py` (the repository's settings; `notes/` is outside the default lint, so the file is named): clean.
- `uv run --with hypothesis==6.179.0 python notes/mission-3/research/reuse/proofs/hypothesis/fishery_machine.py`: exit 0, 19:07; after the review round, exit 0 at 19:24, output pasted whole in the README.
- `sh -n run.sh`: clean; its size-and-hash check, run on a scratch file with no download, refused it.
- `scripts/check_vocabulary.py --terms scripts/vocabulary-prose-terms.txt --base notes/mission-3/research/reuse`: no listed word in the new files; its three reports are `evidence.md`'s known lines (U5's and U6's traces).
- `git diff --stat` shows neither `uv.lock` nor `pyproject.toml`, and nothing under `spec/` or `tests/`.

## Size

About 605 hand lines, not blank, against the brief's 300, at the current files: the script 280 (the reference, the machine's rules and five invariants, the fixed sequence, the table), the specification 193 and its trace module 34 (57 with the 23 generated lines), `run.sh` 49, the README 90 (about 50 without its two pasted runs and their fences). The specification states both criteria and the execute's bound because the brief's item 2 asks for them.

## Review round (PASS WITH FIXES)

Thu 31 Dec 2026, 19:24 (`TZ=America/New_York date`), one commit on `b38465bee`, the hold kept (no jar, no TLC, no network). The finding is confirmed as a defect on dev and is fixed in `spec/` by WP31-U6f, which also updates this proof's pinned expectations; they are left as they are here. F2: the local JDK path replaced by `JAVA=/path/to/jdk/bin/java` in the README and `run.sh`. F3: `move_machines` also asserts that the base's queue is `Plain`'s; rerun, the README's run refreshed (8269 and 6536 checks, 43 repeats; the reviewer's 8516, 6525 and 22 came from a differently placed line, and derandomised runs seed from the source, so the counts follow the file; two runs of this file agree). F4: overcatch through a queued harvest later settled done added to both could-not-check lists, with a comment above `QuotaKept`. F5: the C-B3.8 bullet says the base's linking is not checked. F7: every TLA+ claim put in the future or conditional. F8: the unit id dropped from the two code headers. F9: the README's size given without the paste. Optional: the trace module's `k` renamed `matched`.

## The TLA+ run

The hold was lifted by the chief engineer's allowance (`WP32-decisions.md`, Thu 31 Dec 2026, 19:25, on dev at `c9cefd2d3`): the one file `tla2tools.jar` of the official v1.8.0 release, kept outside the repository and run with the installed OpenJDK 21, nothing installed and no binary committed. Made as its own commit on the review round's.

- **Checksum.** `gh api repos/tlaplus/tlaplus/releases/tags/v1.8.0 --jq '.assets[] | select(.name=="tla2tools.jar") | {size, digest, updated_at}'`, at 19:26 (`TZ=America/New_York date`): the release page publishes `sha256:31fe0a81bb10c68f42b1a3fbfb9b3134122e866bfe6191869291b4d41a55191c`, size 4516775, updated 2026-12-31T14:52:18Z. Both equal the pinned values, and `run.sh`'s own size-and-hash check accepted the download.
- **JDK.** `java -version`: openjdk version "21.0.12.1" 2026-08-18, OpenJDK Runtime Environment Homebrew (build 21.0.12.1). TLC reported itself as version 2026.12.31.144741 (rev 7695719).
- **Command**, from the worktree, with the JDK's path given on the command line only: `TLA_CACHE=<the session's scratch folder>/tla-cache JAVA=<the OpenJDK 21 java> sh notes/mission-3/research/reuse/proofs/tla/run.sh`. It ran from 19:26:40 to 19:26:57.
- **Parse.** `Fishery` and `FisheryTrace` both parsed and passed semantic processing on the first run; no change to the specification was needed.
- **The specification.** Two initial states (the two criteria); 528,786 states generated, 137,457 distinct, depth 14, in 13 seconds with 10 workers. No error: the eight invariants (ChainLinks, SignalsFirst, NullBatch, BatchesGrow, RefusedNoMove, SpentByFirst, QuotaKept, BoundKept), the three step properties (IndicesGrow, MovesFinal, HeldOnce) and the liveness property AnswerHeld all held.
- **The trace check.** 23 states generated, 23 distinct, depth 23; deadlock with `matched = 22`: lines 1 to 22 matched and line 23, the close of `h1`'s repeat, did not (the specification replies stale, the base queued), as predicted. TLC's exit status 11 for the trace does not fail `run.sh`, whose status was 0.
- **Clean.** TLC's state folders and its trace-exploration file (`FisheryTrace_TTrace_*.tla`, `.bin`) were written under the scratch folder's `work/`; `git status` shows only the intended edits, and no jar or TLC output is in the worktree.

## Delta review round (PASS WITH FIXES)

Thu 31 Dec 2026, 19:31 (`TZ=America/New_York date`), one commit on `55be626c9`. S1 (security): `run.sh`'s fallback cache moved from the shared `${TMPDIR:-/tmp}/byoo-tla` to `${XDG_CACHE_HOME:-$HOME/.cache}/byoo-tla`, made with umask 077, and refused unless it is a directory, not a symbolic link, owned by the caller and neither group- nor world-writable; the path is then made absolute, which also fixes a relative `TLA_CACHE` (finding 4). The size and SHA-256 refusal is unchanged. `sh -n` is clean; a group-writable directory, a world-writable one and a symbolic link were each refused before any download. Rerun at 19:31 from the cached jar (no download; the scratch cache is mode 755, owned by the caller): the same results, 528,786 states generated, 137,457 distinct, depth 14, no error, in 11 seconds; the trace check deadlocked at `matched = 22`, 23 states, depth 23. Findings 1, 2, 3 and 5: the trace's finding line cites TLC, its opening says the hold was lifted, the Size line restated at the current counts, and the README says the liveness property held within the bound of `tla/Fishery.cfg`. `git status` is clean after the commit.

## Third delta review round (PASS WITH FIXES)

Thu 31 Dec 2026, 19:35 (`TZ=America/New_York date`), one commit on `34d8814e3`, in `run.sh`: F1 strips a trailing slash from the cache path before the symbolic-link check and makes the path absolute with `cd -P` and `pwd -P`; F2 refuses a cached jar that is not a regular file owned by the caller and writable only by them, before the pinned check; F3 adds to the README that `run.sh` does not check parent folders or ACLs. `sh -n` is clean. With `curl` and `java` stubbed on the path, in scratch folders: a symbolic link given with a trailing slash was refused; a 0644 jar owned by the caller passed to the pinned check, which refused its bytes; a group-writable jar and a world-writable one were refused. Rerun at 19:35 from the cached jar, no download: 528,786 states generated, 137,457 distinct, depth 14, no error; the trace check deadlocked at `matched = 22`, 23 states, depth 23.
