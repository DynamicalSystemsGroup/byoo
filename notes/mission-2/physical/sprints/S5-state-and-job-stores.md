# S5: Where does an instance hold (sigma, y, n), how is a hosted processor's job ticket stored, and how are observe's reads batched?

## Question and why it is hard to undo

`held_state` is the instance's position $\sigma$, the measured series $y$ with its index, and the step index $n$. `observe` and `land` read it and only `advance` writes it (WB-5). `processor_jobs` is a hosted processor's held job, looked up by ticket. `authority_state` is the identity fitting's own state, which tests and examples stand in for with a file. The store's interface (version token, refusing conditional write, "cannot say" answer; RS2 finding 12) is what the core depends on, and it is hard to change once examples and the held state of a running instance exist. The engine behind it is swappable (R-10), so the hard-to-undo part is the key layout and ticket form.

## Handed-on items closed

- `P-4` (boundaries.md section 7: tickets unguessable, bound to the case, bound to the actor where jobs are private): the ticket form, the lookup and the answer on a mismatch, below.
- `7.3-row-11` physical part (batching and caching of observe's reads): below.
- `held-state-engine`: the engine for `held_state` (boundaries.md section 8 item 4 names the store; the engine is physical).
- `authority-state-stand-in`: the file stand-in for `authority_state` (not the real authority: byoo does not own authentication).

## Research reused

- RS2 findings 1, 4, 5, 6, 7 and 12: SQLite in the stdlib, `data_version`, version column and `rowcount` conditional write, `BEGIN IMMEDIATE`, WAL local only, the interface shape. Not repeated.
- RS2 finding 11: the first mission's `RecordStore` is whole-file replace with no compare-and-set: that is candidate 2's cost.
- WP13 logging-form study: not applicable (held state is read back and written conditionally, unlike the log; the log is not read back into the step, K-2).
- `spec/logical/processors.py` `Jobs` (the hosted processor's job, `held` by ticket; ticket `job-<count>`, case-bound only) and `spec/logical/components.py` (`Custodian`: `identify`, `persist`, `pipeline`).

## Candidates

Checked 27 Dec 2026; all standard library.

1. **`sqlite_stdlib`: build, about 110 lines.** One database file `held.db` with `held(key PRIMARY KEY, value, ver)`, WAL, `isolation_level=None`, `BEGIN IMMEDIATE` for writes; the jobs table in the same file. SQLite 3.50.4 under the pinned Python 3.12.12; public domain.
2. **`json_file_snapshot`: build, about 70 lines.** One JSON file per store, rewritten whole by temp file, `fsync` and `os.replace` (the first mission's `RecordStore` pattern, RS2 finding 11).
3. **`memory_with_snapshot`: build, about 50 lines.** The store held in a dict; a snapshot written on close or on an interval.

## Criteria

| Criterion | Source | Weight |
|---|---|---|
| crash_safe_durable: a committed step survives a crash; a half step never shows | R-9; spec 4.5 | 20 |
| conditional_write: refuse a write whose expected version is stale, as a refusal the caller sees | RS2 finding 12; G3 | 20 |
| no_dependency | R-12; minimal-dependency rule | 15 |
| thin_code | core size limit; thin-code rule | 15 |
| change_detection: another process's commit is noticed cheaply | RS2 finding 4; G3 | 10 |
| job_ticket_binding: a lookup is by ticket and answers only for its case and actor | P-4 | 10 |
| swappable: one interface; the in-memory form serves tests | R-10 | 10 |

## Scores

| | sqlite_stdlib | json_file_snapshot | memory_with_snapshot |
|---|---|---|---|
| crash_safe_durable | 5: a `kill -9` mid-transaction left the committed value (probe) | 4: `os.replace` is atomic; a step's several writes need one file to be whole | 1: a crash loses everything since the last snapshot |
| conditional_write | 5: `UPDATE ... WHERE ver=?`, `rowcount` 0 on stale (probe) | 2: compare-and-set needs a lock file and a read-compare-replace; none is in the stdlib as one call | 3: easy in one process, meaningless across two |
| no_dependency | 5 | 5 | 5 |
| thin_code | 4: schema and four calls; one line of SQL per rule | 4: temp, replace, a lock | 5: a dict |
| change_detection | 5: `PRAGMA data_version` moved 2 to 3 on another connection's commit (probe) | 2: stat the file's mtime or reread whole | 1: none; no other process sees it |
| job_ticket_binding | 5: one indexed lookup on (ticket, case, actor), answer none on any mismatch (probe) | 3: scan a map and filter | 4: a dict lookup, but gone on a restart |
| swappable | 4: one interface; a second engine is a second adapter | 4: same | 5: it is the test double |

## Robustness

```text
S5 {'sqlite_stdlib': 4.75, 'json_file_snapshot': 3.45, 'memory_with_snapshot': 3.3} winner sqlite_stdlib
  thin_code (base 15): first non-win at weight 65.31 -> ['memory_with_snapshot']
  swappable (base 10): first non-win at weight 63.27 -> ['memory_with_snapshot']
  no_dependency: only at weight 100 (three-way tie)
  crash_safe_durable, conditional_write, change_detection, job_ticket_binding: none in 0..100
  random weights 20000: sqlite_stdlib 97.4 %, memory_with_snapshot 2.6 %, json_file_snapshot 0.0 %
```

The winner flips only if code size or swappability is weighted over 63 percent, far from 15 and 10. The in-memory form remains, as the test double of the same interface, not as an engine.

## Recommendation

**`sqlite_stdlib`.**

- **Held state.** `held(key TEXT PRIMARY KEY, value TEXT, ver INTEGER NOT NULL)` with keys `sigma:<case>`, `y:<case>` and `n`; `value` is canonical JSON. The schema version is `PRAGMA user_version` (probe: 1 read back). `advance` writes inside one `BEGIN IMMEDIATE` transaction that updates every key a step changes and each `WHERE key=? AND ver=?`; a `rowcount` 0 refuses the step as stale, naming the key and the current version. One writer at a time (probe: the second `BEGIN IMMEDIATE` got "database is locked", not corruption).
- **Change detection.** `PRAGMA data_version` per connection says another process committed, not what; the step then rereads. A "cannot say" answer is the default.
- **Locality.** WAL needs one host and no network file system (RS2 finding 7); a shared or remote instance is another adapter behind the same interface. The file is created with owner-only permission (the probe's file came out 0644, so the adapter sets `0600` itself).
- **Jobs (`processor_jobs`, P-4).** The processor host's table `jobs(ticket PRIMARY KEY, case_id, actor, handle, expires)`. The ticket is `secrets.token_urlsafe(16)` (128 bits, 22 characters), not a counter: the spec's `job-<count>` stand-in is guessable. `case_id` is the case it was started for (null for a case-less item); `actor` is set only where the processor declares its jobs private. `handle` is the processor's own opaque job handle: byoo stores no job result (K-4). The lookup is `WHERE ticket=? AND case_id IS ? AND (actor IS NULL OR actor=?)`; **any mismatch, an expired ticket and a never-issued ticket all answer "unknown job"**, so the answer is no oracle for which tickets exist (probe: right case and actor found; other case, other actor, and a counter-form guess all none). A ticket may be kept in the log: it is no credential (K-3 is about credentials).
- **Authority stand-in (`authority_state`).** A read-only JSON file loaded at binding: credential digest to actor and claims. It holds a digest, never the credential (K-3). It exists for tests and examples; the real authority is bound from outside, and byoo owns no authentication.
- **Observe's reads (row 11).** Batched, not cached. Within a step, `observe` makes one read of held state for the whole declared read set (`WHERE key IN (...)` in one read transaction, a consistent snapshot: probe, both reads saw the pre-commit values while a writer committed between them), and one `read_many` per sensor source for the keys that source serves. **No cache across steps**: an observation carries a token, source and time (R-6), and a cached read would hand back an old observation as new. The only cached value is the held state's `data_version`, which says when a reread is needed. A source that cannot batch is called once per key (P-3's contract: a read that starts nothing is the sensor fitting's).

```yaml
sprint: S5
weights: {crash_safe_durable: 20, conditional_write: 20, no_dependency: 15, thin_code: 15, change_detection: 10, job_ticket_binding: 10, swappable: 10}
candidates:
  sqlite_stdlib: {crash_safe_durable: 5, conditional_write: 5, no_dependency: 5, thin_code: 4, change_detection: 5, job_ticket_binding: 5, swappable: 4}
  json_file_snapshot: {crash_safe_durable: 4, conditional_write: 2, no_dependency: 5, thin_code: 4, change_detection: 2, job_ticket_binding: 3, swappable: 4}
  memory_with_snapshot: {crash_safe_durable: 1, conditional_write: 3, no_dependency: 5, thin_code: 5, change_detection: 1, job_ticket_binding: 4, swappable: 5}
winner: sqlite_stdlib
```

## Probe output

`uv run --frozen python` (3.12.12, SQLite 3.50.4), scratchpad `s45/probe2.py` and `probe3.py`, one machine:

```text
json snapshot replace+fsync median us 188
sqlite conditional update median us 52 stale rowcount 0
mode ('wal',) perm 0o644
after kill -9 mid-txn: n = 1000 (not -1)
second writer: database is locked
data_version 2
after other commit 3
right case+actor: ('running',) | other case: None | other actor: None | guessed: None
user_version 1
one read txn, writer committed between the two selects: sigma open n 5 (both pre-commit)
```
