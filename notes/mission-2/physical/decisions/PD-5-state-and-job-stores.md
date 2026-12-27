# PD-5: Held state and processor jobs in SQLite via the standard library, in two files

**Call.** byoo writes, in the core package (`.py` under `src/byoo/stores/`), an adapter on stdlib `sqlite3` for `held_state` and `processor_jobs` behind the store interface (an in-memory implementation is the test double), on a shared helper `byoo/stores/_sqlite.py` that opens a connection (pre-created `0600`, WAL, `synchronous=FULL`, `isolation_level=None`, a `busy_timeout`) and does the conditional write; PD-6's adapter imports it (PD-4's store is files and does not), and it is counted once, here. SQLite minimum 3.8.8 (`data_version`), probed on 3.50.4 under Python 3.12.12; public domain.
`held.db`: `held(key, value, ver)` keyed `sigma:<case>` (absent for a case at no position), `y` and `n`; values in PD-2's wire JSON; `user_version` as the schema version. The store keeps the per-step `key -> ver` map from its one read transaction and commits against it with `BEGIN IMMEDIATE`, so the logical `HeldState` is unchanged and the store serves one step at a time; every step writes `n`, which serialises steps (single process). A per-instance step lock (the kind is PD-1's) is held from observe to the step's end. **Order and recovery:** the step's log entries are appended first, then the held state is committed; each entry carries `n`; on open, a log whose PD-4 `last_n()` is ahead of the held `n` is a divergence and the next step answers `cannot_be_determined` until the custodian reconciles it; a refused commit after the action landed is `permitted` with `cannot_be_determined` on `entries` naming the held state. `database is locked` is `cannot_be_determined`. `data_version` (refreshed after own writes) is a safety net, not a mechanism. Observe's held-state reads are one batched read transaction per step with no cache across steps.
`jobs.db` belongs to the hosted processor, is opened by byoo's server process (the `Jobs` hooks run there) and lives on the writable state volume (PD-9): `jobs(ticket, case_id, actor, handle, expires)`, `secrets.token_urlsafe(16)` tickets, lookup by ticket, case (a case-less job asked case-less), actor (the composite `<iss>#<sub>`, only where private) and `expires>?`, every mismatch answering "unknown job"; no job result stored. `job_ttl` defaults to 24 hours, expiry is stamped from the bound clock sensor, expired rows are purged at open and on each `start`, and the processor is told `release(handle)` for each (a proposed hook). `authority_state` and its stand-in are PD-7's.

**Why.** It wins the sprint (4.65 against 4.20 and 3.40; S5). Conditional write is one SQL statement and the stale test of `land` needs exactly that; the separate jobs file keeps K-4. Writing the log first makes a crash leave the log ahead, which is detectable, rather than a landed step with no entry.

**Losing options.** One file for both: ties except on ownership, which it fails (the two-file call rests on that one score). JSON file snapshot: no compare-and-set or change signal.

**What reopens it.** More than one process or host sharing the held state (a remote store behind the same interface; WAL is local only); concurrent steps across cases, which `n` serialises; a hosted processor with its own job store (then `processor_jobs` is its adapter); a power-loss test showing `synchronous=FULL` insufficient (macOS needs `fullfsync`, not enabled); the spec stating the `n` off-by-one differently; the `private` flag, owned by WP17's internals, changing the jobs key.

**Traces.**
logical: held_state
logical: processor_jobs
logical: LR-13
logical: K-4
handed-on: P-4
handed-on: 7.3-row-11 (held-state side; the sensor side is PD-6's)

**Dependency effect.** Core runtime: none. Extras: none. Test groups: none.

**Code estimate.** 155 lines in the core, counted under mission R-12's code limit (`.py` under `src/byoo`, as `scripts/count_core.py` counts it): the shared helper (50, counted once here); held read, the kept version map, commit and creation (25); the step lock, the order and the recovery compare (30); jobs table, ticket issue, lookup, expiry and purge (35); batched read and error mapping (15). `src/byoo` is 15,029 lines today against 14,998 (ruling R-K), so this record's 155 are counted on top, and the store is core, not an extra. No import does it: the standard library's `sqlite3` is the import; the first mission's whole-file store has no conditional write. `surface_lines` is 0.

```yaml
decision: PD-5
status: proposed
core_runtime_deps_added: []
thin_code_lines: 155
surface_lines: 0
serves: [held_state, processor_jobs, LR-13, K-4, P-4]
```
