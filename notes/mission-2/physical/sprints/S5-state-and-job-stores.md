# S5: Where does an instance hold (sigma, y, n), how is a hosted processor's job ticket stored, and how are observe's held-state reads batched?

## Question and why it is hard to undo

`held_state` is the instance's $\sigma$ (a position per case), $y$ (one value for the instance: the losses and the index) and the resolution index $n$, as `HeldState` holds them (`spec/logical/binding.py`, `spec/logical/components.py`). `observe` and `land` read it, and only `advance` writes it (LR-13, WB-5). `oracle_jobs` is a hosted processor's held job, by ticket. The interface (a version token, a refusing conditional write, a "cannot say" answer; RS2 finding 12) is what the core depends on, and it is hard to change once a running instance holds state; the engine behind it is swappable (R-17).

## Handed-on items closed

- `P-4` (boundaries.md section 7: tickets unguessable, bound to the case, bound to the actor where jobs are private): the ticket form, the lookup, the expiry and the answer on a mismatch.
- `7.3-row-11`, physical part, **the held-state side only** (batching and caching of observe's reads of held state). The sensor side (how a sensor adapter batches its reads) is PD-6's.
- boundaries.md section 8 item 4 and section 5 ("Storage" plugin): the engine for `held_state`.
- Not here: `authority_state` and its file stand-in are PD-7's alone (ruling R-B).

## Research reused

- RS2 findings 1, 4, 5, 6, 7 and 12: SQLite in the stdlib, `data_version`, version column and `rowcount` conditional write, `BEGIN IMMEDIATE`, WAL local only, the interface shape. Not repeated. RS2 finding 11: the first mission's `RecordStore` is whole-file replace with no compare-and-set (candidate 3).
- `spec/logical/oracles.py` `Jobs` (`held` by ticket, case-bound, ticket `job-<count>`) and `ask`'s guard for a non-string ticket (lines 438 to 442).
- `notes/mission-2/logical/FA-1.md` (the hosted processor is the custodian's and holds its jobs) and boundaries.md K-4 (byoo stores no job result).

## Candidates

SQLite via the standard library is the one engine of candidates 1 and 2 (3.50.4 under the pinned Python 3.12.12, released 2025-07-30; the newest is 3.55.0, 2026-12-07: https://www.sqlite.org/changes.html; public domain: https://www.sqlite.org/copyright.html; docs https://docs.python.org/3/library/sqlite3.html; checked 27 Dec 2026). byoo states a minimum, not a pin: 3.8.8, where `PRAGMA data_version` appears (as the reviewer reports from the SQLite documentation; the probes ran on 3.50.4 only). All three need only the standard library; that is a gate, not a scored criterion. Probes are committed under `notes/mission-2/physical/sprints/S4-scratch/`.

1. **`sqlite_one_file`: build, about 150 lines.** `held_state` and the jobs table in one database file.
2. **`sqlite_two_files`: build, about 155 lines (PD-5's estimate, helper included).** Two files, one engine: `held.db` for `held_state` (the instance's, owned by byoo) and `jobs.db` for `oracle_jobs` (owned by the custodian-hosted processor). Tests use an in-memory implementation of the same interface; that is the test double, not a candidate.
3. **`json_file_snapshot`: build, about 130 lines (the temporary-file and replace code, a lock, and the version check the others get from SQL).** One JSON file per store, rewritten whole by temporary file, `fsync` and `os.replace` (the first mission's pattern).

## Criteria

| Criterion | Source | Weight |
|---|---|---|
| crash_safe_durable: a committed resolution survives a process crash and a half resolution never shows | LR-13 (advance alone writes the held state, whole) | 20 |
| conditional_write: a write whose expected version is stale is refused where the caller sees it | `spec/logical/binding.py` `_stale` and `land` (the stale test reads the held positions and the index); RS2 finding 12 | 25 |
| thin_code: byoo-owned core lines counted as `src/byoo` is (4: 150 or fewer; 3: 151 to 210; 2: 211 or more) | core limit 14,998 lines; thin-code rule | 15 |
| change_detection: another process's commit is noticed cheaply (moot under the one-process contract below, so weighted low) | RS2 finding 4 | 5 |
| ownership_separation: the processor's jobs are a separate data set with their own lifecycle (expiry, purge, release), not part of byoo's held state | boundaries.md K-4; FA-1.md (the processor holds its jobs) | 15 |
| swappable | R-17 | 20 |

## Scores

| | sqlite_one_file | sqlite_two_files | json_file_snapshot |
|---|---|---|---|
| crash_safe_durable | 5: a `kill -9` mid-transaction left the committed value (probe; process crash only, power loss not tested) | 5: as candidate 1 | 4: `os.replace` is atomic; one file per store |
| conditional_write | 5: `UPDATE ... WHERE ver=?`, `rowcount` 0 on stale (probe) | 5: as candidate 1 | 2: compare-and-set needs a lock and a read-compare-replace |
| thin_code | 4: about 150 lines (the one jobs table needs no second connection) | 3: about 155 lines (the same code over two connections) | 4: about 130 lines |
| change_detection | 5: `data_version` moved on another connection's commit (probe) | 5: as candidate 1 | 2: stat the file or reread it whole |
| ownership_separation | 2: the processor's job data sit in the instance's held-state file, so the held state's backup, restore and reconcile carry them, and the purge shares its transactions | 4: the job data are a separate file with their own lifecycle and can move to the processor's host; byoo's server process still opens it, so not 5 | 4: files can be separate |
| swappable | 4: one interface, a second engine is a second adapter | 4: as candidate 1 | 4: as candidate 1 |

## Robustness

The output of `S4-scratch/score.py` for S5, verbatim (method as S4):

```text
S5 {'sqlite_one_file': 4.2, 'sqlite_two_files': 4.35, 'json_file_snapshot': 3.4} winner sqlite_two_files
  crash_safe_durable (base 20): first non-win at weight 100.0 -> ['sqlite_one_file', 'sqlite_two_files']
  conditional_write (base 25): first non-win at weight 100.0 -> ['sqlite_one_file', 'sqlite_two_files']
  thin_code (base 15): first non-win at weight 26.09 -> ['sqlite_one_file']
  change_detection (base 5): first non-win at weight 100.0 -> ['sqlite_one_file', 'sqlite_two_files']
  ownership_separation (base 15): first non-win at weight 0.0 -> ['sqlite_one_file']
  swappable (base 20): first non-win at weight 100.0 -> ['sqlite_one_file', 'sqlite_two_files', 'json_file_snapshot']
  winner's crash_safe_durable score lowered by 2 -> sqlite_one_file leads
  winner's conditional_write score lowered by 2 -> sqlite_one_file leads
  winner's thin_code score lowered by 2 -> sqlite_one_file leads
  winner's ownership_separation score lowered by 2 -> sqlite_one_file leads
  winner's swappable score lowered by 2 -> sqlite_one_file leads
  (a lowered winner score not listed above changes no winner)
  loser sqlite_one_file: thin_code raised by 1 -> sqlite_one_file leads
  loser sqlite_one_file: ownership_separation raised by 1 -> sqlite_one_file leads
  loser sqlite_one_file: swappable raised by 1 -> sqlite_one_file leads
  random weights 20000: {'sqlite_one_file': 33.2, 'sqlite_two_files': 65.5, 'json_file_snapshot': 1.3} %
```

The engine is not in doubt: both SQLite candidates lead the JSON snapshot except at weight 100 on code and swappable, where all three tie. The split into two files is a **near call: 0.15 (4.35 against 4.20)**, and one point on the one-file candidate's code, ownership or swappable score reverses it; random weights give the two files 65.5 percent. **The two-file choice is the cheap swap**: the interface is the same, one file is two connections fewer, and merging the files is a copy of one table. The first round's 97.4 percent figure belonged to a different candidate set and is replaced by this run.

## Recommendation

**`sqlite_two_files`.**

- **Held state keys.** `held(key TEXT PRIMARY KEY, value TEXT NOT NULL, ver INTEGER NOT NULL)` with keys `sigma:<case>`, `y` (one value for the instance, as `HeldState` has it) and `n`; `value` is PD-2's wire JSON. A case held at no position is a row whose value is JSON `null` (`components.py` refuses a case that is not in `held.sigma`, and a listing iterates it), so the **absence of a row means the case is not held**. The schema version is `PRAGMA user_version`. The connection, its settings and the conditional write come from the shared helper `byoo/stores/_sqlite.py` (R-K; its contract is stated once, in PD-5; PD-5 counts its 50 lines, and PD-6's adapter imports it).
- **Where the version token lives.** `HeldState` has only `sigma`, `y` and `n`, so the token cannot ride in it. The store keeps it: `read(keys)` runs one read transaction and keeps `key -> ver` for the resolution; `commit(changes)` runs `BEGIN IMMEDIATE` and writes each key `WHERE key=? AND ver=?` against the kept versions, or `INSERT OR IGNORE` at version 0 for a new key (probe `s5_step_token.py`: with an out-of-step writer in between, the commit answered "refused: n stale" and rolled back the whole resolution). The interface consequence: the store is stateful between `read` and `commit` of one resolution, so it serves one resolution at a time, and the logical `HeldState` type is unchanged. **Every resolution writes `n`**, so the conditional write on `n` serialises resolutions across cases: this store is for one instance in one process.
- **Resolution lock, order and recovery.** One per-instance resolution lock (the kind is decided in phase 4, with a default of an `asyncio.Lock` if the surface is async and a `threading.Lock` otherwise; PD-1 does not decide it; the store needs only exclusion; a carried item) is held from `observe` to the end of the resolution, so two resolutions cannot interleave. Within a resolution, **the log entries are appended first, then the held state is committed**, and each entry carries `n`. At startup, a guard in the surface and custodian, outside every check, compares PD-4's `last_n()` over the instance's stores with the held `n`: a log ahead of the held state is a divergence, and the next resolution answers `cannot_be_determined` until the custodian reconciles it, out of band; the rule never proceeds silently. K-1 and K-2 say no check reads a store, and this guard is not a check; that reading of K-2 is carried to D-8 as a proposed reading. A refused commit after the action has landed (a stale `n`, a locked database) is answered `permitted`, since it landed, with `cannot_be_determined` on `entries`, naming the held state (boundaries.md section 7 row 6; ruling R-D). Flagged: the exact off-by-one between an entry's `n` and the held `n` is the spec's and D-8's to state.
- **Settings.** `journal_mode=WAL`, `synchronous=FULL` (probe: 2), `isolation_level=None`, a `busy_timeout` (default 5 s, a setting); `database is locked` (probe) is `cannot_be_determined`. One connection is used by one thread at a time under the resolution lock; not probed. The main file is pre-created with `os.open(..., 0o600)` before the first connect; `-wal` and `-shm` came out `0600` (probe).
- **Change detection.** `PRAGMA data_version` moves on another connection's commit and not on the connection's own (probe: 2, 2, then 3). Under the one-process contract no other writer should exist, so this is a safety net for a mistaken second process: the cached value is refreshed after every own write, and a change makes the next resolution reread and report it. It is held state's own, byoo's record, not an observation; PD-6's rule that a sensor keeps no memory (P-3) does not apply.
- **Batched reads (row 11, held-state side).** One read transaction per resolution: `sigma` whole (`key LIKE 'sigma:%'`, because `observe` returns `dict(held.sigma)` and the stale test compares every case), `y` and `n` by key; the size is the instance's held state, one row per held case, not the log. It is a consistent snapshot (probe `s5_snapshot.py`: both reads saw pre-commit values while a writer committed between them); no cache of held values across resolutions. The sensor side is PD-6's. The batching hook for sensors (`read_many`) is not in `binding.py`, whose fill calls `s.sense` per key; it is a proposed addition, flagged for PD-6.
- **Jobs (`oracle_jobs`, P-4).** `jobs.db` belongs to the hosted processor and holds no job result (K-4); byoo's server process opens it, because `Jobs.start` and `Jobs.ask` are process hooks that run there; it lives on the writable state volume (PD-9), not on the read-only root. `jobs(ticket PRIMARY KEY, case_id, actor, handle, expires)`. The ticket is `secrets.token_urlsafe(16)` (128 bits, 22 characters; about one in 64 starts with `-` (345 of 20,000 in the probe), so a command line passes it after `--`), not `job-<count>`. `actor` is the composite subject `<iss>#<sub>` (ruling R-I) and is null unless the processor's jobs are private. `handle` is the processor's opaque handle. The lookup is `WHERE ticket=? AND case_id IS ? AND (actor IS NULL OR actor=?) AND expires>?`, a case-less job being asked case-less (probe); a non-string ticket is answered without a query, as `Jobs.ask` does (probe, in the function the probe defines). A mismatch, an expired ticket and a never-issued ticket all answer "unknown job" (probe).
- **Job expiry.** Setting `job_ttl`, default 24 hours. `expires` is a UTC epoch number taken from the bound clock sensor's instant (`Stamper.clock.instant()`, parsed), not wall time and not ISO text (S4's DST probe shows why), so an emulated clock expires jobs in tests; the probe's `time.time()` is for brevity. Expired rows are purged on open and on each `start`; no timer thread. A job the processor still runs: the ticket stops answering, and the purge calls the processor's `release(handle)` for each purged ticket so it may cancel; `Jobs` has no such hook, so it is a proposed addition, flagged, and `job_ttl` must exceed the longest job.
- **The `private` flag.** Nothing in the logical record declares a processor's jobs private. It is carried to WP17's internals, which owns the processor's binding, and not invented here.
- **Probe scripts** are the ones in `notes/mission-2/physical/sprints/S4-scratch/`, shared with S4.
- **Flags for the deployment record.** WAL needs a local volume (RS2 finding 7); one process per held-state file; the reconcile act after a divergence.

```yaml
sprint: S5
weights: {crash_safe_durable: 20, conditional_write: 25, thin_code: 15, change_detection: 5, ownership_separation: 15, swappable: 20}
candidates:
  sqlite_one_file: {crash_safe_durable: 5, conditional_write: 5, thin_code: 4, change_detection: 5, ownership_separation: 2, swappable: 4}
  sqlite_two_files: {crash_safe_durable: 5, conditional_write: 5, thin_code: 3, change_detection: 5, ownership_separation: 4, swappable: 4}
  json_file_snapshot: {crash_safe_durable: 4, conditional_write: 2, thin_code: 4, change_detection: 2, ownership_separation: 4, swappable: 4}
winner: sqlite_two_files
```

## Probe output

Run with `uv run --frozen python <script>` (Python 3.12.12, SQLite 3.50.4), one machine, one run; scripts in `S4-scratch/`. Real output, complete for each script.

`s5_state.py` (the `kill -9` probe shows an uncommitted transaction rolled back after a process crash; it says nothing of commit durability or power loss):
```text
json snapshot replace+fsync median us 178
sqlite conditional update median us 49 stale rowcount 0
mode ('wal',) perm 0o644
after kill -9 mid-txn (an uncommitted transaction rolled back; says nothing of commit durability): n = 1000 (not -1)
second writer: database is locked
data_version 2
after other commit 3
right case+actor: ('running',) | other case: None | other actor: None | guessed: None
```
`s5_snapshot.py`:
```text
user_version 1
one read txn, writer committed between the two selects: sigma open n 5 (both pre-commit)
batched IN read after: [('n', '6', 1), ('sigma:c1', 'closed', 1)]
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
