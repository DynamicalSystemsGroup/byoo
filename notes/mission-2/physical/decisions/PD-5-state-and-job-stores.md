# PD-5: Held state and oracle jobs in SQLite via the standard library, in two files

**Call.** Behind the store interface for `held_state` and `oracle_jobs`, the base ships an in-memory implementation, the default (it is also the test double); byoo writes, as a concrete hookup outside the base (`.py` under `src/byoo/stores/`), an adapter on stdlib `sqlite3` for the same two stores. What follows describes the SQLite hookup; what the in-memory default does beyond the store interface is not specified here. SQLite minimum 3.8.8 (`data_version`), probed on 3.50.4 under Python 3.12.12; public domain.

*The shared helper, `byoo/stores/_sqlite.py` (50 lines, counted once, here).* Its contract, which PD-6's adapter adopts and refers to: `open(path, mode)` with `mode` `rw` or `ro`; `rw` pre-creates the main file `0600` (so `-wal` and `-shm` follow), sets `journal_mode=WAL`, `synchronous=FULL`, `isolation_level=None` and a `busy_timeout` (default 5 s); `ro` opens by URI `file:...?mode=ro` and sets none of those; `begin_immediate(conn)`; `cas(conn, sql, params)`, an `UPDATE ... WHERE ver=?` that returns whether `rowcount` was 1; `data_version(conn)`; and the mapping of `sqlite3.OperationalError` ("database is locked") to `cannot_be_determined`. PD-6 must use `open(..., "ro")`, `data_version` and the error mapping, and must not carry its own copy.

*`held.db`.* `held(key, value, ver)` keyed `sigma:<case>`, `y` and `n`; values in PD-2's wire JSON; `user_version` as the schema version. A case held at no position is a row whose value is `null`; **the absence of a row means the case is not held**. The store keeps the per-resolution `key -> ver` map from its one read transaction and commits against it with `BEGIN IMMEDIATE`, so the logical `HeldState` is unchanged and the store serves one resolution at a time; every resolution writes `n`, which serialises resolutions (single process). A per-deployment resolution lock, held from observation to the resolution's end, excludes concurrent resolutions; its kind is decided in phase 4 (default an asyncio lock if the MCP adapter is async), a carried item, not PD-1's. **Order and recovery:** the resolution's log entries are appended first, then the held state is committed; each entry carries `n`. At startup a guard in the MCP and command-line adapters and the custodian, outside every check (K-1 and K-2 say no check reads a store; this reading of K-2 is carried to D-8 as proposed), compares PD-4's `last_n()` with the held `n`: a log ahead of the held state is a divergence, and the next resolution answers `cannot_be_determined` until the custodian reconciles it. A refused commit after the action actuated is `allowed` with `cannot_be_determined` on `entries` naming the held state. `data_version`, refreshed after own writes, is a safety net. Observation's held-state read is one batched transaction per resolution, `sigma` whole (`key LIKE 'sigma:%'`, as `observation` returns `dict(held.sigma)` and the stale test compares every case), `y` and `n` by key, with no cache across resolutions.

*`jobs.db`.* The oracle's job data, a separate data set with its own lifecycle (expiry, purge, release); byoo's server process opens it, because the `Jobs` hooks run there; it lives on the writable state volume (PD-9). `jobs(ticket, case_id, actor, handle, expires)`; `secrets.token_urlsafe(16)` tickets; lookup by ticket, case (a case-less job asked case-less), actor (the composite `<iss>#<sub>`, only where private) and `expires>?`; every mismatch answers "unknown job"; no job result stored. `job_ttl` defaults to 24 hours; `expires` is a UTC epoch number from the bound clock sensor's instant (`Stamper.clock.instant()`), not wall time or ISO text; expired rows are purged at open and on each `start`, and the oracle is told `release(handle)` for each (a proposed hook). `authority_state` and its stand-in are PD-7's.

**Why.** It wins the sprint (4.35 against 4.20 and 3.40; S5). Conditional write is one SQL statement and the stale test of `actuate` needs exactly that. The separate jobs file keeps the oracle's data out of the held state's backup and reconcile (K-4). Writing the log first makes a crash leave the log ahead, which is detectable, rather than an actuated resolution with no entry.

**Losing options.** One file for both: 0.15 behind, ahead on code (150 against 155 lines) and behind on ownership (2 against 4); the two-file call is a near call and **one file is the cheap swap**. JSON file snapshot: no compare-and-set or change signal.

**What reopens it.** More than one process or host sharing the held state (a remote store behind the same interface; WAL is local only); concurrent resolutions across cases, which `n` serialises; a hosted oracle with its own job store (then `oracle_jobs` is its adapter); a power-loss test showing `synchronous=FULL` insufficient (macOS needs `fullfsync`, not enabled); the spec stating the `n` off-by-one differently; the `private` flag, owned by WP17's internals, changing the jobs key.

**Top-level `cannot_be_determined` causes this record adds** (for PD-1's list): a startup divergence between the log's `last_n()` and the held `n`, and a held-state read that fails (a locked or unreachable database) before the resolution's action, when nothing has actuated. A failure after actuation stays `allowed` with the result on `entries`.

**Traces.**
logical: held_state
logical: oracle_jobs
logical: LR-13
logical: K-4
handed-on: P-4
handed-on: 7.3-row-6 (a refused or unreachable held-state commit after actuation: `cannot_be_determined` on `entries`)
handed-on: 7.3-row-11 (held-state side; the sensor side is PD-6's)

**Dependency effect.** Core runtime: none. Extras: none (the SQLite hookup is code outside the base, not a pip extra: `sqlite3` is in the standard library). Test groups: none.

**Code estimate.** 155 lines of the SQLite hookup, counted under mission R-12's code limit (`.py` under `src/byoo`, as `scripts/count_core.py` counts it): the shared helper (50, counted once here); held read (whole `sigma`), the kept version map, commit and creation (25); the resolution lock, the order and the startup guard (30); jobs table, ticket issue, lookup, expiry and purge (35); batched read and error mapping (15): the held state's parts are 50 + 25 + 30 + 15 = 120 and the jobs' 35, 155 in all, counted once, with the helper in the held state's. The yaml below gives them as `hookup_lines: 155` and its `thin_code_lines` is 0, because the SQLite hookup is outside the base. `src/byoo` is 15,029 lines today against 14,998 (ruling R-K), so this record's 155 are counted on top, as the reckoning counts them: the SQLite hookup is outside the base, but its modules sit under `src/byoo`, which the count script counts (the reading PD-8 gives the extras' modules). The estimate is not revisited in WP19: the reckoning counts it as stated; this record gives no line estimate for the in-memory default, and does not say how its parts divide between the base and the hookup. No import does it: the standard library's `sqlite3` is the import; the first mission's whole-file store has no conditional write. `adapter_lines` is 0.

```yaml
decision: PD-5
status: proposed
core_runtime_deps_added: []
thin_code_lines: 0
hookup_lines: 155
adapter_lines: 0
serves: [held_state, oracle_jobs, LR-13, K-4, P-4, 7.3-row-6, 7.3-row-11]
```
