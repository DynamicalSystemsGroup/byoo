# PD-5: Held state and processor jobs in SQLite via the standard library

**Call.** byoo writes, about 130 lines, an adapter for `held_state` and `processor_jobs` on stdlib `sqlite3` (SQLite 3.50.4 under Python 3.12.12; public domain), in the core package as the default storage adapter behind the store interface; an in-memory implementation of the same interface serves tests. `held(key, value, ver)` keyed `sigma:<case>`, `y:<case>`, `n`, WAL, `isolation_level=None`, `BEGIN IMMEDIATE` writes with `WHERE ver=?`; `PRAGMA user_version` as the schema version; `data_version` as the change signal; owner-only file permission. `jobs(ticket, case_id, actor, handle, expires)` with `secrets.token_urlsafe(16)` tickets; every mismatch answers "unknown job"; no job result stored. `authority_state`'s stand-in is a read-only JSON file of credential digests to actor and claims, for tests and examples. Observe's reads: batched per step, per source, no cache across steps.

**Why.** It wins the sprint (4.75 against 3.45 and 3.3; S5). Conditional write is one SQL statement, and a crash mid-transaction left the committed state. It adds no dependency and the same code serves the held state and the jobs. Tickets are unguessable and bound to case and actor by the lookup itself.

**Losing options.** JSON file snapshot: no compare-and-set or change signal (the first mission's `RecordStore` shape). In-memory with snapshot: loses state on a crash; kept only as the test double.

**What reopens it.** More than one host sharing the held state (a remote store behind the same interface; WAL is local only); a hosted processor with its own job store (then `processor_jobs` is its adapter); row-level change reporting (RS2 finding 5); a need to cache sensor reads for a source that charges per call.

**Traces.**
logical: held_state
logical: processor_jobs
logical: authority_state
logical: K-3
logical: K-4
handed-on: P-4
handed-on: 7.3-row-11
handed-on: held-state-engine
handed-on: authority-state-stand-in

**Dependency effect.** Core runtime: none. Extras: none. Test groups: none.

**Code estimate.** 130 lines in the core: connection and schema (20), held read and conditional write (35), jobs table, ticket issue and lookup (30), batched read (15), authority stand-in loader (30). No import does it: SQLite's stdlib binding is the import, and the first mission's whole-file store has no conditional write.

```yaml
decision: PD-5
status: proposed
core_runtime_deps_added: []
thin_code_lines: 130
serves: [held_state, processor_jobs, authority_state, K-3, K-4, P-4, 7.3-row-11, held-state-engine, authority-state-stand-in]
```
