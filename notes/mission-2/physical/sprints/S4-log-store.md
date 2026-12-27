# S4: What is the default local store for `verbose_store` and `logging_stores`, and what is the envelope on disk?

## Question and why it is hard to undo

The custodian's storage fitting appends each entry the verbose persistence and the logging pipeline produce. The mission's default is local append-only files partitioned by date and case, standard library only; its non-goal is a data platform for the logs (`MISSION-2.md`, R-12 and non-goals). Which store and which envelope shape is written first matters because a log is immutable: an envelope or key layout changed later leaves two eras to read, or a rewrite the log refuses. The store itself sits behind the storage fitting and is swappable (R-10); the envelope and the partition keys are what stay.

## Handed-on items closed

- `7.3-row-4` (boundaries.md section 7, row 4: the predecessor link). Closed: **no link field is kept**, in the envelope or the store. What the append and ordering semantics give instead is below (Recommendation, "Ordering").
- `7.3-row-7` as storage keys (the partition of the measurement's event and of a refused measurement's refusal event). Closed: the "no case" partition, by time, is the key `no-case` in the layout below, in every store the event goes to.
- `log-partition` (boundaries.md section 7, "The log's partition", physical part: keys, indexes, retention). Closed: keys, indexes and retention below.
- Not closed here: `7.3-row-5` (the hash's byte form is the canonical-encoding sprint's); this sprint only fixes that the envelope names its schema version.

## Research reused

- RS4 findings 1 (JSON Lines framing), 2 (CloudEvents attributes, extension rules), 3 (two clocks), 8 (Hive-style directories), 10 (`O_APPEND`, one writer per file), 11 (probe: flat latency, tail read), 12 (no scan on the write path); "What byoo takes" (a) to (d).
- RS2 findings 1, 4 to 7 for SQLite (stdlib, `data_version`, WAL local-only, one writer).
- WP13 `architecture/trade-studies/logging-form.md`: envelope A to D, scored. Not re-scored: the logical level changed one criterion. Row 4 keeps no chain link, so D (CloudEvents plus chain) falls to A (CloudEvents as is, per-entry hash), the study's runner-up by 0.10. The envelope below is A.
- `spec/logical/clock.py` (`TimedEnvelope`, `Stamper`): the stamped time is ISO 8601 with offset; the entry's hash and id cover it.

## Candidates

Checked 27 Dec 2026. All three need only the standard library.

1. **`jsonl_partitioned`: build, about 140 lines.** One JSON Lines file per (store, UTC date, case): `<root>/<store>/date=YYYY-MM-DD/case=<percent-encoded case>/entries.jsonl`; the no-case partition is `.../date=YYYY-MM-DD/no-case/entries.jsonl`. One `os.write` per line on an `O_APPEND` descriptor, then `fsync`. JSON Lines: https://jsonlines.org/. Python 3.12.12.
2. **`sqlite_append_table`: build, about 90 lines.** One database file per store, `log(seq INTEGER PRIMARY KEY AUTOINCREMENT, case_id, time, id UNIQUE, body)` with an index on (case_id, time), WAL, triggers that abort `UPDATE` and `DELETE`. SQLite 3.50.4 under the pinned interpreter (3.40.1 under the system Python); public domain: https://www.sqlite.org/copyright.html. https://docs.python.org/3/library/sqlite3.html.
3. **`logging_rotating_handler`: reuse as is.** The standard library's `logging.handlers.TimedRotatingFileHandler` writing one JSON line per record: a stable, licensed (PSF) tool, but rotating by time only, not by case: https://docs.python.org/3/library/logging.handlers.html.

Not candidates: Parquet, Iceberg and Delta (RS4 findings 5 to 7: write-once files and a commit protocol; a data platform, a non-goal and a new dependency). They are reached by an exporter outside byoo.

## Criteria

| Criterion | Source | Weight |
|---|---|---|
| no_dependency: no import beyond the standard library | R-12; minimal-dependency rule | 20 |
| append_durability: an append is whole or absent after a crash, and a failed append is reported | spec 4.5 (append outcome; row 6: cannot be determined) | 15 |
| bounded_partition_reads: a read by case and time never scans the whole log | R-9; RS4 finding 12 | 15 |
| retention_immutability: expire whole partitions, refuse rewrite and delete otherwise | R-9; RS4 findings 7, "What byoo takes" (d) | 15 |
| thin_code: least byoo-owned code | core size limit (14,998 lines); thin-code rule | 15 |
| readable_without_byoo: a log reader needs no byoo | mission G5; WP13 L2 | 10 |
| swappable: sits behind the storage fitting without its shape leaking | R-10; WP13 L6 | 10 |

## Scores

| | jsonl_partitioned | sqlite_append_table | logging_rotating_handler |
|---|---|---|---|
| no_dependency | 5: stdlib `os`, `json` | 5: stdlib `sqlite3` | 5: stdlib `logging` |
| append_durability | 4: one `write` per line; a crash leaves at most a torn last line, cut back to the last newline on open (probe); a failed `write` raises, so the append can be refused | 5: a transaction is whole or absent; `kill -9` mid-transaction left the committed value (probe) | 3: `logging` swallows write errors by design (`handleError`), so no append outcome reaches the caller |
| bounded_partition_reads | 5: the directory name is the index; only matching (date, case) files open | 4: the (case, time) index bounds it; one file holds every case | 2: files rotate by time only; a case read scans every file in range |
| retention_immutability | 5: expiring a date deletes one directory; the writer never opens a file for rewrite | 3: delete needs the abort trigger dropped, and space returns only after `VACUUM` | 2: `backupCount` expires by file count, not by a declared date, and renames files |
| thin_code | 4: about 140 lines with the envelope projection | 4: about 90 lines, plus a schema version to carry | 5: about 40, but the missing pieces would be built around it |
| readable_without_byoo | 5: `cat`, `jq`, DuckDB read it | 3: needs a SQLite client; the rows are JSON text | 5: plain JSON lines |
| swappable | 5: the file layout is behind the fitting; an exporter copies files | 4: one file per store; an exporter reads rows | 2: the logging API has no read, no outcome, no case |

## Robustness

Computed by a single-weight sweep (each weight 0 to 100 in steps of 0.01, the others rescaled in proportion), a score drop on the winner, and 20,000 random weight draws. Output:

```text
S4 {'jsonl_partitioned': 4.7, 'sqlite_append_table': 4.1, 'logging_rotating_handler': 3.5} winner jsonl_partitioned
  append_durability (base 15): first non-win at weight 46.88 -> ['sqlite_append_table']
  thin_code (base 15): first non-win at weight 61.37 -> ['logging_rotating_handler']
  no_dependency / readable_without_byoo: only at weight 100, where all tie or two tie
  bounded_partition_reads, retention_immutability, swappable: none in 0..100
  random weights 20000: jsonl_partitioned 96.6 %, sqlite_append_table 2.6 %, logging_rotating_handler 0.8 %
```

Lowering the winner's score by 2 on any single criterion never changes the winner. The one real flip: SQLite leads only if append durability is weighted above 46.88 (three times its 15). A durable-first reading would choose SQLite, and the adapter swap is local to the fitting.

## Recommendation

**`jsonl_partitioned`**, with the envelope below. Calls:

- **Layout and keys.** `<root>/<store>/date=<UTC date of the envelope time>/case=<quote(case, safe="")>/entries.jsonl`; no case: `.../no-case/entries.jsonl` (no collision with a `case=` directory). The store's name keeps `verbose_store` and each logging store apart. An entry with no `time` is refused at append, as a refusal naming the store: the stamper makes the time, and the store must not invent one. The case name is percent-encoded, so a case can never be a path.
- **Index.** None beyond the directory. A read by case and time range lists `date=` directories in range, opens the case's file in each, and reads lines. No operation scans the whole log (RS4 finding 12). The writer's state is the open descriptors only.
- **Append.** One `os.write` of one line (`\n`-terminated, compact separators) on an `O_APPEND` descriptor, then `os.fsync`; `fsync` can be switched off by setting. Probe: median 25 us without `fsync`, 46 us with it (one machine, APFS); `F_FULLFSYNC` on macOS cost 4.2 ms, so byoo does not use it by default and says so (macOS `fsync` does not flush the drive cache). Any `OSError` becomes the entry's `cannot be determined` outcome naming the store (row 6).
- **Crash safety.** On opening a partition for append by the store's owner, a last line without `\n` is cut back to the last newline (probe). A reader skips an unterminated last line. Single process per root is the default; several processes on one local file system append whole lines (probe: four writers, 8,000 lines of about 1 KB, none torn), but POSIX gives no such guarantee and a network file system may break it (RS4 "Where sources disagree"), so a shared or remote log is another adapter.
- **Ordering and the predecessor link (row 4).** The store keeps the append order inside a partition: file order is the order the single writer appended. Across partitions the order is the envelope's `time`, then its index `n`. No entry names its predecessor. Tamper evidence is therefore per entry: each carries its content `hash`, which a reader recomputes, so an edited entry is detected. **A deleted or truncated line is not detected** by a per-entry hash; that is the cost of no link. The index `n` is the one tool for it: a reader can compare `n` across the partitions of a case. An anchored chain stays a later option (RS4 finding 9), added without changing an existing entry.
- **Retention.** A class declares a period; expiry deletes whole `date=` directories older than it, an act the store itself logs; the store refuses to open any existing line for rewrite and offers no other delete. Closing a partition (no appends after its date) is by date, so a closed day is never reopened.
- **Envelope (CloudEvents-shaped, WP13 A).** Projected from `Entry` by the adapter; the core keeps the functional `Entry`.

| CloudEvents member | From |
|---|---|
| `specversion` | `"1.0"` |
| `id` | `env.id` (from content) |
| `source` | the instance's name, `byoo:<name>` *(default)* |
| `type` | `env.kind` |
| `time` | the stamped time (ISO 8601 with offset) |
| `subject` | `env.case`; omitted for no case |
| `datacontenttype` | `application/json` |
| `data` | the payload in the canonical JSON-ready form (the encoding sprint's) |
| extension `byooschema` | the envelope schema version (declared, not exercised; row 5) |
| extensions `n`, `actor`, `roles`, `versions`, `hash`, `provenance` | `env.n`, `env.actor`, `env.roles` (sorted list), `env.versions` (map), `env.hash`, `env.provenance` |

`source` plus `id` is the duplicate test (RS4 finding 2). Provenance (`landed`, `observed`, `reported`, `deviation`) tells R-8's kinds apart; the occurrence time and the observation time are separate entries' `time`, not one field (RS4 finding 3).

Flagged: CloudEvents extension names are lowercase letters and digits, up to 20 characters (read in the spec, `main`, 1.0.3-wip, 27 Dec 2026), and its type system allows only scalars for extensions; `roles` and `versions` are a list and a map here, so the line is "CloudEvents-shaped", not strictly conformant. Making it conformant means string-encoding those two, a change in the projection only, but not retroactive for lines written.

```yaml
sprint: S4
weights: {no_dependency: 20, append_durability: 15, bounded_partition_reads: 15, retention_immutability: 15, thin_code: 15, readable_without_byoo: 10, swappable: 10}
candidates:
  jsonl_partitioned: {no_dependency: 5, append_durability: 4, bounded_partition_reads: 5, retention_immutability: 5, thin_code: 4, readable_without_byoo: 5, swappable: 5}
  sqlite_append_table: {no_dependency: 5, append_durability: 5, bounded_partition_reads: 4, retention_immutability: 3, thin_code: 4, readable_without_byoo: 3, swappable: 4}
  logging_rotating_handler: {no_dependency: 5, append_durability: 3, bounded_partition_reads: 2, retention_immutability: 2, thin_code: 5, readable_without_byoo: 5, swappable: 2}
winner: jsonl_partitioned
```

## Probe output

`uv run --frozen python` (3.12.12, SQLite 3.50.4), scratchpad `s45/probe1.py`, one machine, one run:

```text
jsonl no fsync   median us 25
jsonl fsync      median us 46
jsonl F_FULLFSYNC median us 4224
sqlite WAL sync NORMAL median us 22
sqlite WAL sync FULL median us 56
4 procs x 2000 x ~1KB O_APPEND: lines 8000 torn 0
torn tail bytes 6 -> truncate to 16
after: ['{"a":1}', '{"a":2}']
last line via 4 KiB tail: 4999
```
