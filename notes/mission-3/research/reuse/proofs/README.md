# The proof for U7: TLA+ and Hypothesis on the fishery

WP32's unit U7 (`work-packages/WP32-scope-of-work.md`, R-4 and default 3), as `recommendation.md` section 3 sets it: the fishery (`tests/contract_examples/fishery.py`) is driven through each of the top two, TLA+ with TLC and Hypothesis's stateful testing, on one fixed sequence of calls, and each compares its outcomes with the base's, as `spec/` states them. It shows what each can check of the engine byoo builds and adopts nothing. Neither proof is part of `scripts/check.sh`; neither touches `spec/` or `tests/`; `uv.lock` and `pyproject.toml` are unchanged. The trace is `work-packages/WP32-U7-trace.md`.

**Status.** The Hypothesis proof ran on Thu 31 Dec 2026 at 19:24 (section 2; `TZ=America/New_York date`). The TLA+ proof ran at 19:26, once the chief engineer allowed the download (`WP32-decisions.md`, 19:25), with `tla2tools.jar` kept outside the repository (section 3). Section 4's finding was then fixed in `spec/` by WP31-U6f (`work-packages/WP31-U6f-trace.md`), and the Hypothesis proof reran at 19:56 against the fix; the TLA+ proof reran at 20:02, from the same jar under the chief engineer's allowance (section 3).

## 1. The fixed sequence

One case, the bay, and one actor, the warden, with the bay's starting facts (stock 40, catch 0, quota 10). Under the null batch each call closes its own batch, so each call is one resolution, with the receipts it carries cleared before its request.

1. The season opened.
2. The stock regrows between resolutions; the gauges read it at the next harvest.
3. A harvest of 4 with identity `h1`, its system of record unreachable: admitted and queued.
4. The same call again, carrying `h1`'s receipt declined as deferred: a repeat, and `h1` stays queued.
5. A harvest of 3 with identity `h2`, carrying `h1`'s receipt of mismatch: `h1` is stale, `h2` applied.
6. The stock regrows; a harvest of 4 meets an outside change to the stock: stale.
7. Two harvests of 4: the first applied (catch 7), the second refused by `under_quota`.
8. A harvest of 3 carrying a receipt that names no move: applied, to the quota (catch 10).
9. A harvest of 1: refused by `under_quota`.
10. `h1` again, after its move settled as stale: a repeat, which replies stale.

## 2. Hypothesis stateful testing

**What it shows.** `hypothesis/fishery_machine.py` is a rule-based state machine (Hypothesis's term: rules that change a state, and invariants asserted after every step). Its rules are the fishery's calls (the season opened, harvests with a haul, an identity, a reachable or unreachable system of record and an outside change), the stock's regrowth, and receipts for the next call. Each call runs on the base through `spec/` and on `Plain`, a plain-Python statement of what the call gives under the null batch (E-1 to E-12 as `spec/` implements them), and the two outcomes are compared: the decision, the refusal's kinds and guards, the reply's move state, the resolution index $n$ and the gauges' reading. Its invariants are the recommendation's that `spec/` implements today:

- E-6 as `spec/` has it: one resolution index per call, each call's events at the one before;
- C-B5.25: a refusal makes no move; a queued move leaves the queue only as the table says, and never returns; the base's queue holds exactly `Plain`'s queued moves;
- C-B5.26 and E-9: spent identities only grow, a refusal spends none, a repeat actuates nothing;
- C-B3.8: each case's entries, built with `spec/`'s `entry` from the heads the proof keeps as the pipeline would, pass `check_chain`; this checks the entries' hashes and links as the proof builds them; the base's linking is not checked (below);
- the fishery's metric, *overcatch*, stays in its range 0.0.

It plays the fixed sequence once and prints its outcomes beside the base's, writes the sequence's 23 lines for the TLA+ trace check and compares them with `tla/FisheryTrace.tla`, then lets Hypothesis generate 300 sequences of up to 30 steps (derandomised, so each run prints the same counts).

**How to run**, from the repository's root: `uv run --with hypothesis==6.179.0 python notes/mission-3/research/reuse/proofs/hypothesis/fishery_machine.py`. It takes about ten seconds and leaves `uv.lock` alone.

**Result** (the run of 19:56, after the fix, pasted whole; the gauges' column is the stock both gauges read):

```text
The fixed sequence, played once
call                                | base (spec/)                             | Plain
                                    | decision  refused by   move      n gauges | decision  refused by   move      n gauges |
open_season                         | admitted  -            applied   0      - | admitted  -            applied   0      - | same
harvest 4 h1 unreachable            | admitted  -            queued    1  52.00 | admitted  -            queued    1  52.00 | same
harvest 4 h1 +deferred(h1)          | admitted  -            queued    2      - | admitted  -            queued    2      - | same
harvest 3 h2 +mismatch(h1)          | admitted  -            applied   3  52.00 | admitted  -            applied   3  52.00 | same
harvest 4 outside=30                | admitted  -            stale     4  61.50 | admitted  -            stale     4  61.50 | same
harvest 4                           | admitted  -            applied   5  30.00 | admitted  -            applied   5  30.00 | same
harvest 4                           | refused   under_quota  -         6  26.00 | refused   under_quota  -         6  26.00 | same
harvest 3 +done(h9)                 | admitted  -            applied   7  26.00 | admitted  -            applied   7  26.00 | same
harvest 1                           | refused   under_quota  -         8  23.00 | refused   under_quota  -         8  23.00 | same
harvest 4 h1                        | admitted  -            stale     9      - | admitted  -            stale     9      - | same

The base's 23 trace lines are FisheryTrace.tla's: True

Generated: 300 sequences of up to 30 steps; checks of each invariant:
    8451  the metric overcatch in its range
    8451  C-B3.8: each case's chain links
    8451  E-6: the resolution index only grows, by one per call
    7073  C-B5.26: identities spent once; a repeat actuates nothing
    7073  C-B5.25: the decision and move machines' transitions
```

Every invariant held on every step, and every outcome agreed: the script asserts that the base's outcome and `Plain`'s are the same on every call. The run of 19:24, before the fix, differed at the fixed sequence's last call and in 43 generated repeats (section 4); the counts above differ from that run's because Hypothesis's generation follows what earlier examples did.

**What it could not check, and why.** What `spec/` does not implement, the rules leave out rather than fake:

- The pool, batches and their criteria, and per-actor order (C-B5.30, C-B5.31, C-P4.8, C-P4.9, C-P4.11): `spec/` resolves each call at once.
- Signals as items with their own sequence index, ordered before a batch's requests (C-B5.28, C-B5.32, C-B5.33): `spec/` has only $n$; receipts and readings come with a resolution.
- A refusal at entry taking no index (C-B5.29): `spec/` gives a malformed request a resolution and an $n$, so such calls are not generated.
- An identity's declared span, a batch's state, *settle first* and *judge in order* (C-P4.12, C-P4.13, C-B5.35).
- An execute's answer and its bound (C-B2.6, C-B5.34, C-B5.36, C-B5.37): the fishery declares no execute, and `spec/` holds no answer as a signal.
- The base keeping each chain's head (C-B3.8): `spec/`'s `entry` is given the predecessor, so the proof keeps the heads.
- A restart, another actor with the same identity, and queries: the fishery has one actor, and `spec/` has no restart of the engine.
- The gauges' reading is compared on harvests only: another call's observation carries a reading only as news of a change. A queued move's done receipt settles its move and writes nothing to the emulated world, as `tests/support/world.py` has it, so `Plain` moves no catch for it.
- Overcatch through a queued harvest later settled done: the emulated world writes no catch for it, and the specification follows it, so the quota holds on that path by construction.

It samples and does not exhaust: 300 sequences of 30 steps find what they reach.

## 3. TLA+ with TLC

**What it states.** `tla/Fishery.tla` is a small specification of the fishery on the engine, with one case and one actor: the decision and move machines (C-B5.25), identities (C-B5.26, E-9), the pool, the null batch and a time criterion (C-P4.8, C-B5.31), signals before requests (C-B5.32), sequence indices (C-B5.33), a refusal at entry with no index, linked in the chain of no case (C-B5.29, C-B3.8), and one execute, `survey`, which is the specification's own because the fishery declares none, with its bound (C-B2.6, C-B5.34). It leaves the stock out (both gauges always sight fish). Which criterion the ledger slot declares is chosen in the initial state, so one run checks both. TLC checked, over every reachable state of the bound in `tla/Fishery.cfg` (quota 3, hauls 0 and 2, one identity, four items received while the clock reads 0 or 1):

- safety: indices only grow and are never undone, moved or given again; batches only grow; every entry links to the one before in its chain, and each head is its chain's last entry; in each batch every signal precedes every request; under the null each batch holds one request, after its signals; a refusal makes no move; only a queued move changes, to applied or stale; the first admitted move spends an identity and a repeat makes no move; the catch stays within the quota; and the execute's bound, over the clock: once the clock reaches a survey's bound, its answer has come or the base has entered cannot be determined, a signal that passes no entry check; a held answer is never replaced, so a later one is held for no one;
- liveness, under weak fairness of closing a batch and of the clock: under the time criterion each survey taken is eventually answered or cannot be determined. Under the null a signal waits for the next request (C-B5.31), so the property is stated for the time criterion only.

`tla/FisheryTrace.tla` checks the base's run of the fixed sequence against the specification (trace validation): its 23 lines, one for each receipt, each request and each batch's close, are the ones the Hypothesis script writes from `spec/`'s outcomes and compares with this file. A close must match the decision, the reply's move state, $n$ (the specification's count of requests, since its sequence indices also count signals) and the catch; a line no step matches leaves TLC in a deadlock, reported with the lines matched before it.

**How to run**, from `tla/`: `TLA_CACHE=/path/outside/the/repo JAVA=/path/to/jdk/bin/java sh run.sh` (`TLA_CACHE` defaults to `${XDG_CACHE_HOME:-$HOME/.cache}/byoo-tla` and must be a directory, not a symbolic link, owned by you and writable only by you, or `run.sh` refuses it; `JAVA` defaults to `java` on the path). It does not check parent folders or ACLs; keep the cache under your home folder. Nothing is written inside the repository: `run.sh` fetches `tla2tools.jar` of the public v1.8.0 release once into `TLA_CACHE` and refuses it unless its size is 4516775 bytes and its SHA-256 is `31fe0a81bb10c68f42b1a3fbfb9b3134122e866bfe6191869291b4d41a55191c`, the digest the release page publishes. It copies the two modules and their configurations to `TLA_CACHE/work/` and runs TLC there, so TLC's state folders and any trace files stay outside too: first on the specification (deadlock not checked, since a run ends when the bound is spent), then on the trace (deadlock checked). Its exit status is the specification's.

**Result** (Thu 31 Dec 2026, 19:26; TLC 2026.12.31.144741 from the v1.8.0 jar, OpenJDK 21.0.12.1; the summary lines of the run, pasted). Both modules parsed and passed semantic processing. The specification, checked with both criteria from its two initial states, found no error: every invariant and property held, the liveness property included, within the bound of `tla/Fishery.cfg`, in 13 seconds (11 on a rerun at 19:31, with the same counts):

```text
Finished computing initial states: 2 distinct states generated at 2026-12-31 19:26:43.
Checking temporal properties for the complete state space with 137457 total distinct states at (2026-12-31 19:26:53)
Finished checking temporal properties in 02s at 2026-12-31 19:26:55
Model checking completed. No error has been found.
528786 states generated, 137457 distinct states found, 0 states left on queue.
The depth of the complete state graph search is 14.
Finished in 13s at (2026-12-31 19:26:56)
```

The trace check ended as predicted: lines 1 to 22 matched (`matched = 22` in its last state), and line 23, the close of `h1`'s repeat after its move settled as stale, matched no step, because the specification replies stale where the base replied queued (section 4). Its last state's pool held that one request:

```text
Error: Deadlock reached.
State 23: <TraceNext line 61, col 17 to line 61, col 90 of module FisheryTrace>
/\ matched = 22
23 states generated, 23 distinct states found, 0 states left on queue.
The depth of the complete state graph search is 23.
TLC exit status: the specification 0, the trace 11
```

After the fix the base replies stale there, so line 23 of `tla/FisheryTrace.tla` now reads `TClose("applied", "admitted", "stale", 9, 10)`, the line the Hypothesis script writes from the base (its run of 19:56 found the file's 23 lines the same). TLC reran on Thu 31 Dec 2026 at 20:02, from the same jar under the chief engineer's allowance (`WP32-decisions.md`, 19:25), with OpenJDK 21.0.12.1. The specification again found no error, with the counts of 19:26 (528786 states generated, 137457 distinct, depth 14, in 11 seconds). The trace check matched all 23 lines with no deadlock: its 24 distinct states are `matched` 0 to 23, the last stuttering at the trace's end:

```text
Model checking completed. No error has been found.
25 states generated, 24 distinct states found, 0 states left on queue.
The depth of the complete state graph search is 24.
TLC exit status: the specification 0, the trace 0
```

**What it could not check, and why.** One case and one actor, so no order across cases or actors; no count or source-time criterion, late items, per-actor order, identity span, batch's state, *settle first* or *judge in order* (C-P4.8 to C-P4.13, C-B5.35); no restart; not that the order reads no payload, which needs two copies run side by side. An admitted write is fixed as applied, queued or stale in its own step (stale through queued, as `spec/`'s `settled` does), so *stale only from queued* is checked for later steps only. Overcatch through a queued harvest later settled done: the emulated world writes no catch for it, and the specification follows it, so the quota holds on that path by construction. The trace is written as TLA+ lines, not JSON, so that the check needs no module beyond the standard ones.

## 4. What the proofs found

**A repeat after its first move had settled replied with the state kept at spending.** `spec/` kept each spent identity with its first move's decision and the state that move had when the identity was spent (`HeldState.spent` in `spec/functional/base.py`). A receipt that later settled the move changed the queue and not that record, so a repeat of a move queued and then settled replied queued. C-B5.26 says a repeat returns the first move's state, and C-B5.25 says that state is by then applied or stale. The Hypothesis proof showed it at the fixed sequence's last call and in 43 of the generated runs' repeats; the TLA+ trace check stopped at the same line. No other outcome differed. This unit changed nothing under `spec/` (R-4) and left the difference to the ACE. **Fixed** by WP31-U6f: `settle` now updates the state `spent` holds for a move as a receipt settles it, so a repeat replies with the first move's state now; the Hypothesis script no longer allows the difference, its run of 19:56 agreed on every call (section 2), and TLC's trace check of 20:02 matched all 23 lines (section 3).

## 5. Words

*Rule-based state machine*, *invariant* and *shrinking* are Hypothesis's (`state-machines.md`, Hypothesis stateful testing). *Safety*, *liveness*, *fairness* (here weak fairness: an action enabled without a break is eventually taken), *model checker* and *trace validation* are glossed in `state-machines.md`'s Words and in `../README.md`, section 5. A *deadlock*, in TLC, is a reachable state with no next step.
