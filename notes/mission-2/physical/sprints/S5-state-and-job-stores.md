# S5: Where does an instance hold (sigma, y, n), how is a hosted processor's job ticket stored, and how are observe's held-state reads batched?

## Question and why it is hard to undo

`held_state` is the instance's $\sigma$ (a position per case), $y$ (one value for the instance: the losses and the index) and the step index $n$, as `HeldState` holds them (`spec/logical/binding.py`, `spec/logical/components.py`). `observe` and `land` read it, and only `advance` writes it (LR-13, WB-5). `processor_jobs` is a hosted processor's held job, by ticket. The interface (a version token, a refusing conditional write, a "cannot say" answer; RS2 finding 12) is what the core depends on, and it is hard to change once a running instance holds state; the engine behind it is swappable (R-17).

## Handed-on items closed

- `P-4` (boundaries.md section 7: tickets unguessable, bound to the case, bound to the actor where jobs are private): the ticket form, the lookup, the expiry and the answer on a mismatch.
- `7.3-row-11`, physical part, **the held-state side only** (batching and caching of observe's reads of held state). The sensor side (how a sensor adapter batches its reads) is PD-6's.
- boundaries.md section 8 item 4 and section 5 ("Storage" fitting): the engine for `held_state`.
- Not here: `authority_state` and its file stand-in are PD-7's alone (ruling R-B).

## Research reused

- RS2 findings 1, 4, 5, 6, 7 and 12: SQLite in the stdlib, `data_version`, version column and `rowcount` conditional write, `BEGIN IMMEDIATE`, WAL local only, the interface shape. Not repeated. RS2 finding 11: the first mission's `RecordStore` is whole-file replace with no compare-and-set (candidate 3).
- `spec/logical/processors.py` `Jobs` (`held` by ticket, case-bound, ticket `job-<count>`) and `ask`'s guard for a non-string ticket (lines 438 to 442).
- `notes/mission-2/logical/FA-1.md` (the hosted processor is the custodian's and holds its jobs) and boundaries.md K-4 (byoo stores no job result).

## Candidates

SQLite via the standard library is the one engine of candidates 1 and 2 (3.50.4 under the pinned Python 3.12.12, released 2025-07-30; the newest is 3.55.0, 2026-12-07: https://www.sqlite.org/changes.html; public domain: https://www.sqlite.org/copyright.html; docs https://docs.python.org/3/library/sqlite3.html; checked 27 Dec 2026). byoo states a minimum, not a pin: 3.8.8, where `PRAGMA data_version` appears (as the reviewer reports from the SQLite documentation; the probes ran on 3.50.4 only). All three need only the standard library; that is a gate, not a scored criterion. Probes are committed under `notes/mission-2/physical/sprints/S4-scratch/`.

1. **`sqlite_one_file`: build, about 110 lines.** `held_state` and the jobs table in one database file.
2. **`sqlite_two_files`: build, about 120 lines.** Two files, one engine: `held.db` for `held_state` (the instance's, owned by byoo) and `jobs.db` for `processor_jobs` (owned by the custodian-hosted processor). Tests use an in-memory implementation of the same interface; that is the test double, not a candidate.
3. **`json_file_snapshot`: build, about 70 lines.** One JSON file per store, rewritten whole by temporary file, `fsync` and `os.replace` (the first mission's pattern).

## Criteria

| Criterion | Source | Weight |
|---|---|---|
| crash_safe_durable: a committed step survives a process crash and a half step never shows | LR-13 (advance alone writes the held state, whole) | 20 |
| conditional_write: a write whose expected version is stale is refused where the caller sees it | `spec/logical/binding.py` `_stale` and `land` (the stale test reads the held positions and the index); RS2 finding 12 | 25 |
| thin_code | core limit 14,998 lines; thin-code rule | 15 |
| change_detection: another process's commit is noticed cheaply (moot under the one-process contract below, so weighted low) | RS2 finding 4 | 5 |
| ownership_separation: the jobs sit with the hosted processor, not in byoo's held state | boundaries.md K-4; FA-1.md (the processor holds its jobs) | 15 |
| swappable | R-17 | 20 |

## Scores

| | sqlite_one_file | sqlite_two_files | json_file_snapshot |
|---|---|---|---|
| crash_safe_durable | 5: a `kill -9` mid-transaction left the committed value (probe; process crash only, power loss not tested) | 5: as candidate 1 | 4: `os.replace` is atomic; one file per store |
| conditional_write | 5: `UPDATE ... WHERE ver=?`, `rowcount` 0 on stale (probe) | 5: as candidate 1 | 2: compare-and-set needs a lock and a read-compare-replace |
| thin_code | 4: schema and four calls | 4: the same code over two connections | 4: temporary file, replace, a lock |
| change_detection | 5: `data_version` moved on another connection's commit (probe) | 5: as candidate 1 | 2: stat the file or reread it whole |
| ownership_separation | 2: the processor's jobs live in the instance's file | 5: the jobs file is the processor host's; byoo opens only `held.db` | 4: files can be separate |
| swappable | 4: one interface, a second engine is a second adapter | 4: as candidate 1 | 4: as candidate 1 |

## Robustness

The output of `S4-scratch/score.py` for S5, verbatim (method as S4, including a one-point raise of each loser's score, which printed nothing here):

```text
S5 {'sqlite_one_file': 4.2, 'sqlite_two_files': 4.65, 'json_file_snapshot': 3.4} winner sqlite_two_files
  crash_safe_durable (base 20): first non-win at weight 100.0 -> ['sqlite_one_file', 'sqlite_two_files']
  conditional_write (base 25): first non-win at weight 100.0 -> ['sqlite_one_file', 'sqlite_two_files']
  thin_code (base 15): first non-win at weight 100.0 -> ['sqlite_one_file', 'sqlite_two_files', 'json_file_snapshot']
  change_detection (base 5): first non-win at weight 100.0 -> ['sqlite_one_file', 'sqlite_two_files']
  ownership_separation (base 15): first non-win at weight 0.0 -> ['sqlite_one_file', 'sqlite_two_files']
  swappable (base 20): first non-win at weight 100.0 -> ['sqlite_one_file', 'sqlite_two_files', 'json_file_snapshot']
  winner's conditional_write score lowered by 2 -> sqlite_one_file leads
  (a lowered winner score not listed above changes no winner)
  random weights 20000: {'sqlite_one_file': 0.0, 'sqlite_two_files': 100.0, 'json_file_snapshot': 0.0} %
```

Both SQLite candidates lead the JSON snapshot except at weight 100 on thin code and swappable, where all three tie. The engine is not in doubt; the split into two files **rests on one interpretive score**: `ownership_separation` 2 against 5 (the processor's jobs live in the instance's file or not). With that weight at zero the two SQLite candidates tie, and lowering the winner's conditional-write score by two hands the lead to the one-file candidate (a score both share by construction, so the sweep is not informative there). The first round's 97.4 percent figure belonged to a different candidate set and is replaced by this run.

## Recommendation

**`sqlite_two_files`.**

- **Held state keys.** `held(key TEXT PRIMARY KEY, value TEXT NOT NULL, ver INTEGER NOT NULL)` with keys `sigma:<case>`, `y` (one value for the instance, as `HeldState` has it) and `n`; `value` is PD-2's wire JSON. A case whose position is none has no `sigma:<case>` row (absent reads as none). The schema version is `PRAGMA user_version`. The connection, its settings and the conditional write come from the shared helper `byoo/stores/_sqlite.py` (R-K; PD-5 counts it, PD-6's adapter imports it).
- **Where the version token lives.** `HeldState` has only `sigma`, `y` and `n`, so the token cannot ride in it. The store keeps it: `read(keys)` runs one read transaction and keeps `key -> ver` for the step; `commit(changes)` runs `BEGIN IMMEDIATE` and writes each key `WHERE key=? AND ver=?` against the kept versions, or `INSERT OR IGNORE` at version 0 for a new key (probe `s5_step_token.py`: with an out-of-step writer in between, the commit answered "refused: n stale" and rolled back the whole step). The interface consequence: the store is stateful between `read` and `commit` of one step, so it serves one step at a time, and the logical `HeldState` type is unchanged. **Every step writes `n`**, so the conditional write on `n` serialises steps across cases: this store is for one instance in one process.
- **Step lock, order and recovery.** One per-instance step lock (an `asyncio.Lock` if the surface runs steps on the event loop, a `threading.Lock` if on worker threads; PD-1 decides which, the store needs only exclusion) is held from `observe` to the end of the step, so two steps cannot interleave. Within a step, **the log entries are appended first, then the held state is committed**, and each entry carries `n`. On open, recovery compares PD-4's `last_n()` over the instance's stores with the held `n`: a log ahead of the held state is a divergence, and the next step answers `cannot_be_determined` until the custodian reconciles it, out of band; the rule never proceeds silently. A refused commit after the action has landed (a stale `n`, a locked database) is answered `permitted`, since it landed, with `cannot_be_determined` on `entries`, naming the held state (boundaries.md section 7 row 6; ruling R-D). Flagged: the exact off-by-one between an entry's `n` and the held `n` is the spec's and D-8's to state.
- **Settings.** `journal_mode=WAL`, `synchronous=FULL` (probe: 2), `isolation_level=None`, a `busy_timeout` (default 5 s, a setting); `database is locked` (probe) is `cannot_be_determined`. One connection is used by one thread at a time under the step lock; not probed. The main file is pre-created with `os.open(..., 0o600)` before the first connect; `-wal` and `-shm` came out `0600` (probe).
- **Change detection.** `PRAGMA data_version` moves on another connection's commit and not on the connection's own (probe: 2, 2, then 3). Under the one-process contract no other writer should exist, so this is a safety net for a mistaken second process: the cached value is refreshed after every own write, and a change makes the next step reread and report it. It is held state's own, byoo's record, not an observation; PD-6's rule that a sensor keeps no memory (P-3) does not apply.
- **Batched reads (row 11, held-state side).** One read transaction per step for the declared read set (`WHERE key IN (...)`), a consistent snapshot (probe `s5_snapshot.py`: both reads saw pre-commit values while a writer committed between them); no cache of held values across steps. The sensor side is PD-6's. The batching hook for sensors (`read_many`) is not in `binding.py`, whose fill calls `s.sense` per key; it is a proposed addition, flagged for PD-6.
- **Jobs (`processor_jobs`, P-4).** `jobs.db` belongs to the hosted processor and holds no job result (K-4); byoo's server process opens it, because `Jobs.start` and `Jobs.ask` are process hooks that run there; it lives on the writable state volume (PD-9), not on the read-only root. `jobs(ticket PRIMARY KEY, case_id, actor, handle, expires)`. The ticket is `secrets.token_urlsafe(16)` (128 bits, 22 characters; one in about 58 starts with `-` in the probe, so a command line passes it after `--`), not `job-<count>`. `actor` is the composite subject `<iss>#<sub>` (ruling R-I) and is null unless the processor's jobs are private. `handle` is the processor's opaque handle. The lookup is `WHERE ticket=? AND case_id IS ? AND (actor IS NULL OR actor=?) AND expires>?`, a case-less job being asked case-less (probe); a non-string ticket is answered without a query, as `Jobs.ask` does (probe, in the function the probe defines). A mismatch, an expired ticket and a never-issued ticket all answer "unknown job" (probe).
- **Job expiry.** Setting `job_ttl`, default 24 hours. `expires` is stamped from the bound clock sensor (`Stamper.clock.instant()`), not wall time, so an emulated clock expires jobs in tests. Expired rows are purged on open and on each `start`; no timer thread. A job the processor still runs: the ticket stops answering, and the purge calls the processor's `release(handle)` for each purged ticket so it may cancel; `Jobs` has no such hook, so it is a proposed addition, flagged, and `job_ttl` must exceed the longest job.
- **The `private` flag.** Nothing in the logical record declares a processor's jobs private. It is carried to WP17's internals, which owns the processor's binding, and not invented here.
- **Probe scripts** are the ones in `notes/mission-2/physical/sprints/S4-scratch/`, shared with S4.
- **Flags for the deployment record.** WAL needs a local volume (RS2 finding 7); one process per held-state file; the reconcile act after a divergence.

```yaml
sprint: S5
weights: {crash_safe_durable: 20, conditional_write: 25, thin_code: 15, change_detection: 5, ownership_separation: 15, swappable: 20}
candidates:
  sqlite_one_file: {crash_safe_durable: 5, conditional_write: 5, thin_code: 4, change_detection: 5, ownership_separation: 2, swappable: 4}
  sqlite_two_files: {crash_safe_durable: 5, conditional_write: 5, thin_code: 4, change_detection: 5, ownership_separation: 5, swappable: 4}
  json_file_snapshot: {crash_safe_durable: 4, conditional_write: 2, thin_code: 4, change_detection: 2, ownership_separation: 4, swappable: 4}
winner: sqlite_two_files
```

## Probe output

Run with `uv run --frozen python <script>` (Python 3.12.12, SQLite 3.50.4), one machine, one run; scripts in `S4-scratch/`. Real output, not abridged.

`s5_state.py` (the `kill -9` probe shows an uncommitted transaction rolled back after a process crash; it says nothing of commit durability or power loss) and `s5_snapshot.py`:
```text
json snapshot replace+fsync median us 178
sqlite conditional update median us 49 stale rowcount 0
mode ('wal',) perm 0o644
after kill -9 mid-txn (an uncommitted transaction rolled back; says nothing of commit durability): n = 1000 (not -1)
second writer: database is locked
data_version 2
after other commit 3
right case+actor: ('running',) | other case: None | other actor: None | guessed: None
user_version 1
one read txn, writer committed between the two selects: sigma open n 5 (both pre-commit)
```
`s5_jobs_and_files.py`:
```text
{'main': '0o600', 'wal': '0o600', 'shm': '0o600'}
synchronous 2 (2 = FULL)
update missing key rowcount 0
first insert 1 | second creator's insert 0 (0: lost the race, must reread)
data_version own commit 2 -> 2 | other connection's commit -> 3
error: OperationalError database is locked
live ('h',) | expired None | case-less job, asked case-less ('h',) | asked from c1 None
non-string tickets answer none: None None None
purge removed 1 rows; left 2
```
`s5_step_token.py`:
```text
read {'n': '5', 'sigma:c1': 'open', 'y': '[]'} tokens {'n': 0, 'sigma:c1': 0, 'y': 0}
no interference: committed
out-of-step writer in between: refused: n stale
state after the refusal: [('n', '9'), ('sigma:c1', 'closed'), ('y', '[]')]
```
