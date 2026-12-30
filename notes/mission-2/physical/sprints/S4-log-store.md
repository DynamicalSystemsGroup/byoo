# S4: What is the default local store for `verbose_store` and `logging_stores`, and what is the envelope on disk?

## Question and why it is hard to undo

The custodian's storage plugin appends each entry the verbose persistence and the logging pipeline produce. The mission's default is local append-only files partitioned by date and case, standard library only; its non-goal is a data platform for the logs (`MISSION-2.md`, R-12 and non-goals). A log is immutable, so the stored line's shape and the key layout written first are what stay: a change later leaves two eras to read or a rewrite the log refuses. The store behind the plugin is swappable (R-17), so a different engine can take new days while closed days are exported. MISSION-2.md line 178 names the default (local append-only files partitioned by date and case, standard library only); a departure from it needs a clear win, ruling R-N. This sprint keeps the default.

## Handed-on items closed

- `7.3-row-4` (boundaries.md section 7, row 4: the predecessor link). Closed: no link field is kept, in the line or the store. What the append and ordering semantics give instead is in the Recommendation, "Ordering and integrity".
- `7.3-row-7` as storage keys (the partition of the assessment's event and of a refused assessment's refusal event): the no-case partition, by time, is `case_id` NULL in each store's day file.
- boundaries.md section 7, "The log's partition", physical part (keys, indexes, retention): the layout, indexes and retention below.
- Not closed here: `7.3-row-5` (the hash's byte form is S3 and PD-3's). The line carries `byooschema` with value `byoo.entry/1`, and a verifier selects its hash rule by it (ruling R-A).

## Research reused

- RS4 findings 1 (JSON Lines framing), 2 (CloudEvents attributes, extension rules), 3 (two clocks), 8 (Hive-style directories), 10 (`O_APPEND`, one writer per file), 11 (probe: flat latency), 12 (no scan on the write path); "What byoo takes" (a) to (d).
- RS2 findings 1, 4 and 7 (SQLite in the stdlib, `data_version`, WAL needs one host).
- WP13 `notes/mission-2/architecture/trade-studies/logging-form.md`: envelope A to D. Not re-scored: row 4 keeps no chain link, so D (CloudEvents plus chain) falls to A (CloudEvents as is, per-entry hash), the study's runner-up by 0.10.
- `spec/logical/clock.py` (`TimedEnvelope`, `Stamper`): the time is ISO 8601 with offset, covered by the entry's hash and id.
- S2 and PD-2 (the codec `to_wire` and `from_wire`, which conforms to this record's line), S3 and PD-3 (the hash over the tagged tree, and the field-to-tag table that lets a verifier go from a line to the tree).

## Candidates

All three need only the standard library (`os`, `json`, `hashlib`, `datetime`, `sqlite3`); that is a gate they all pass, not a scored criterion. Checked 27 Dec 2026. Probe scripts are committed under `notes/mission-2/physical/sprints/S4-scratch/`. Lines are this sprint's own estimate of byoo-owned core code, counted as `src/byoo` is counted (every `.py`); the shared SQLite helper (`byoo/stores/_sqlite.py`, 50 lines, R-K) is counted once, in PD-5, and PD-5 needs it whether or not this store does, so its marginal cost to candidate 2 is nil and the rubric below scores candidate 2 on its own 205 lines.

1. **`jsonl_date_case`: build (the mission's default), about 265 lines.** One JSON Lines file per (store, UTC date, case): `<root>/<store>/date=YYYY-MM-DD/case=<slug>~<hash>/entries.jsonl`; no case: `.../no-case/entries.jsonl`. One `os.write` per line on an `O_APPEND` descriptor, then `fsync`. https://jsonlines.org/ (read 25 Dec 2026, RS4).
2. **`sqlite_file_per_date`: build, about 205 lines plus the shared helper.** One SQLite database file per (store, UTC date): `<root>/<store>/date=YYYY-MM-DD.db`, a table `log(seq INTEGER PRIMARY KEY, id TEXT UNIQUE, case_id TEXT, at TEXT, n INTEGER, body TEXT)` with indexes on (case_id, at, seq) and on `n`, WAL, triggers aborting `UPDATE` and `DELETE`; `case_id` is NULL for no case; retention deletes a day's file. SQLite 3.50.4 under the pinned Python 3.12.12, released 2025-07-30 (newest 3.55.0, 2026-12-07, https://www.sqlite.org/changes.html), public domain (https://www.sqlite.org/copyright.html), `sqlite3` in the stdlib (https://docs.python.org/3/library/sqlite3.html).
3. **`jsonl_per_date_case_in_line`: build (hybrid), about 210 lines.** One JSON Lines file per (store, UTC date); the case is a field of the line. A case's read scans the day's file.

Not candidates: Python's rotating logging handlers (no case partition, no outcome, no read), and Parquet, Iceberg and Delta (write-once files or a commit protocol; a data platform, a non-goal; reached by an exporter outside byoo, RS4 findings 5 to 7).

## Criteria

| Criterion | Source | Weight |
|---|---|---|
| append_durability: an append is whole or absent after a process crash, and a failed append is reported without damaging the next | boundaries.md section 7 row 6 (a store that declines gives cannot be determined on its entries) | 18 |
| bounded_partition_reads: a read by case and time range never scans the whole log or another case's entries | mission R-9 (partitioned by time and case); RS4 finding 12 | 14 |
| retention_immutability: expire whole partitions, refuse rewrite and delete otherwise | mission R-9 (retention declared, append-only); RS4 finding 7 | 13 |
| flat_working_state: open handles and memory do not grow with cases or log size | mission R-9 (state and response time do not grow with the logs) | 13 |
| thin_code: least byoo-owned code (4: 150 lines or fewer; 3: 151 to 210; 2: 211 or more) | core limit 14,998 lines; thin-code rule | 14 |
| readable_without_byoo: the fields are readable by a common tool without byoo | mission G5; WP13 L2 | 9 |
| swappable: sits behind the storage plugin without its shape leaking | R-17 | 9 |
| mission_default: it is the chief engineer's default log store: local append-only files partitioned by date and case, standard library only, and no data platform | MISSION-2.md line 178 and its non-goal "no data platform for the logs" (ruling R-N) | 10 |

## Scores

| | jsonl_date_case | sqlite_file_per_date | jsonl_per_date_case_in_line |
|---|---|---|---|
| append_durability | 4: one `write` per line; a failed or short write leaves a fragment that the next append on the held descriptor glues onto (probe), so on any `OSError` the descriptor is closed and evicted and the reopen repairs the tail; power loss rests on `fsync` | 5: an insert is whole or absent, and a refused insert leaves no row (probe); one transaction per resolution's entries for the store | 4: as candidate 1 |
| bounded_partition_reads | 5: the directory names the case | 4: one file per day holds every case; the (case, time) index bounds the read inside it; each day in range is opened | 2: a case read scans every case's lines for the day |
| retention_immutability | 5: delete a date's directory; no line is opened for rewrite | 5: delete the day's file; triggers refuse update and delete | 5: delete the day's file |
| flat_working_state | 4: descriptors grow with active (date, case) unless capped by an LRU, with reopen and tail repair | 4: one connection per open date, capped by an LRU | 5: one descriptor per store-day |
| thin_code | 2: about 265 lines (slug and collision check 35, append with eviction 40, LRU and repair 40, read 35, `last_n` 15, shared parts 100) | 3: about 205 lines (schema and triggers 20, connection LRU 25, append 20, read 30, `last_n` 5, error mapping 5, shared parts 100) | 3: about 210 lines |
| readable_without_byoo | 4: `cat`, `jq` and DuckDB read the fields; `data` is the payload's tagged tree, not plain values | 4: the `sqlite3` shell reads rows and the JSON body | 4: as candidate 1 |
| swappable | 5: an exporter copies files | 4: an exporter reads rows | 5: as candidate 1 |
| mission_default | 5: exactly the default: append-only files by date and case, standard library | 2: standard library and append-only, partitioned by date, but one binary database file per day with the case as an index, not files by case | 4: append-only files by date, with the case a field and not a partition |

## Robustness

The output of `S4-scratch/score.py`, verbatim (single-weight sweep, 0 to 100 in steps of 0.01 with the others rescaled in proportion; a two-point drop of the winner's score; a one-point raise of each loser's score, which printed nothing here; 20,000 random weight draws, each weight exponential, seed 20261227):

```text
S4 {'jsonl_date_case': 4.18, 'sqlite_file_per_date': 3.97, 'jsonl_per_date_case_in_line': 3.93} winner jsonl_date_case
  append_durability (base 18): first non-win at weight 32.24 -> ['sqlite_file_per_date']
  bounded_partition_reads (base 14): first non-win at weight 0.0 -> ['jsonl_per_date_case_in_line']
  retention_immutability (base 13): first non-win at weight 100.0 -> ['jsonl_date_case', 'sqlite_file_per_date', 'jsonl_per_date_case_in_line']
  flat_working_state (base 13): first non-win at weight 30.4 -> ['jsonl_date_case', 'jsonl_per_date_case_in_line']
  thin_code (base 14): first non-win at weight 28.93 -> ['sqlite_file_per_date']
  readable_without_byoo (base 9): first non-win at weight 100.0 -> ['jsonl_date_case', 'sqlite_file_per_date', 'jsonl_per_date_case_in_line']
  swappable (base 9): first non-win at weight 100.0 -> ['jsonl_date_case', 'jsonl_per_date_case_in_line']
  mission_default (base 10): first non-win at weight 0.0 -> ['sqlite_file_per_date']
  winner's append_durability score lowered by 2 -> sqlite_file_per_date leads
  winner's bounded_partition_reads score lowered by 2 -> sqlite_file_per_date leads
  winner's retention_immutability score lowered by 2 -> sqlite_file_per_date leads
  winner's flat_working_state score lowered by 2 -> sqlite_file_per_date leads
  (a lowered winner score not listed above changes no winner)
  random weights 20000: {'jsonl_date_case': 65.6, 'sqlite_file_per_date': 10.6, 'jsonl_per_date_case_in_line': 23.8} %
```

The margin is 0.21 (4.18 against 3.97), and the file candidate leads in 65.6 percent of random weightings. Without the `mission_default` criterion (the other seven weights as they are, over 90) the order reverses (SQLite 4.19, files 4.09), so the SQLite candidate has the better engineering on durability and code and loses on the chief engineer's default; its lead returns if `mission_default` weighs under 3.22 (found by sweeping that weight alone, the others rescaled) or durability above 32.24 (the sweep above). A two-point drop of the winner's durability, bounded-read, retention or flat-state score hands the lead to SQLite.

## Recommendation

**`jsonl_date_case`**, the mission's default, by the weighted maximum (4.18 against 3.97). The runner-up, `sqlite_file_per_date`, leads on engineering alone by 0.10 and is the cheap swap, should the chief engineer prefer it: the line shape below is the same in both, and closed days can be exported between layouts without changing a hash.

- **Layout and keys.** `<root>/<store>/date=<UTC date of the envelope time>/case=<slug>~<hash>/entries.jsonl`; no case: `<root>/<store>/date=<UTC date>/no-case/entries.jsonl`; and `<root>/<store>/retention.jsonl`. `slug` is the case lowercased, non-alphanumerics folded to `-`, cut to 40 characters; `hash` the first 16 hex digits of SHA-256 of the case's UTF-8. Names are lowercase and `case=` plus the slug and hash is at most 62 characters, so a case-insensitive volume (probe: this one is) cannot merge `Alpha` and `alpha`, and the 255-byte limit holds however long the case. The case never becomes a path as written. A case compares by exact string (NFC and NFD forms are different cases: probe). The first line of a file carries `subject`; the store **refuses to append (collision) if an existing file's first `subject` differs from the case**. The store name is validated at assembly as `[a-z0-9][a-z0-9_-]{0,63}`. An empty-string case is refused; no case (none) is the `no-case` partition and cannot collide with a `case=` directory (row 7).
- **Index and reads.** None beyond the directory. `read(case, since, until, limit)` requires a time range or a limit; it lists the store's `date=` directories (a count bounded by retention, not by log size), walks the range newest first, opens the case's file in each and stops at `limit`. A line that does not parse is skipped, counted and reported in the read's result; it never stops the read. `last_n()` returns the largest `n` among the last lines (a tail read) of every retained date's case files, the `no-case` file included, run once at startup and bounded by retention times active cases, not by log size; it takes the maximum over all retained dates because a backward step of the clock can leave the newest date without the highest `n`. PD-5's recovery uses it.
- **Append.** One entry, one line: the compact JSON object and `\n`, written with a loop that handles a short `write` on an `O_APPEND` descriptor, then `fsync`; creating a file also `fsync`s its directory (probe). **On any `OSError` from the write path the descriptor is closed and evicted**, so the next append reopens, repairs the tail and then writes (probe: a short write left a fragment, a held descriptor glued the next line onto it, and evict, reopen and repair gave two good lines and no bad one). A refusal, before any write, of: an empty case, an unencodable string (a lone surrogate raises `UnicodeEncodeError`, probe), an entry with no `time`, a time before the retention horizon, or a time later than now plus a tolerance (default one day, so no far-future date directory is created that retention would not reach for years). "Now" is the instant of the bound clock sensor (`Stamper.clock.instant()`), since byoo has no clock of its own; a test with an emulated clock is therefore not refused, and the same instant sets the retention horizon. Any refusal or error is the entry's `cannot_be_determined` on `entries`, naming the store; the action's outcome stays `permitted` (ruling R-D). Timings on one macOS APFS machine, Python 3.12.12, one run each: median 28 us for `write` with no `fsync` (descriptor reopened each time), 51 us with `fsync` reopened each time, 26 us with `fsync` on a held-open descriptor, 125 us for a new file with directory `fsync`, `F_FULLFSYNC` 4.5 ms. macOS `fsync` does not flush the drive cache, Linux was not measured and no power-loss test was run: the figures say the call is cheap here, not that the append survives power loss.
- **Open descriptors and repair.** An LRU of at most 64 open descriptors per store (a setting; with N stores, 64 N against the usual limit of 1,024, so N is bounded near 16, stated for the deployment record). An evicted file is reopened on demand. Reopening checks the tail: if the last byte is not `\n`, the last line is kept (and a `\n` added) when it parses as JSON, otherwise cut back to the last newline (probe). A reader skips an unterminated last line. Repair assumes **a single owning process per root**: a second writer on the same root is outside this store's contract, and a shared or remote log is another adapter. No timer thread: retention runs at store open and on the first append after the UTC date changes; one lock per store serialises its calls (not probed).
- **Retention.** Per store: each of `verbose_store` and the `logging_stores` declares its own period in days, so one period governs a store. Expiry deletes whole `date=` directories earlier than today minus the period (date granularity), and an append stamped before that date is refused as above. The deletion is one plain line `{"type":"retention","at":...,"dropped":[...]}` in `retention.jsonl`, with no hash and no `byooschema`: it is store-made, not an entry, and sits beside the date directories, never among them. Flagged: there is no logical event kind for it. No sealing: a past date's file may still take an entry stamped on that date. The store offers no other delete and never opens an existing line for rewrite.
- **Ordering and integrity.** Within a partition file the order is the single writer's append order. Across partitions and stores it is the parsed UTC instant of `time`, then `n` (comparing ISO strings mis-sorts across a DST fall-back: probe). No entry names its predecessor (row 4). Every entry line carries `hash`; a verifier recomputes it from the line by PD-3's field-to-tag table and RFC 8785 (S3 and PD-3 publish both, with a worked example), and byoo's `verify` goes line to `Entry` by the inverse projection and recomputes; the adapter needs a round-trip test (entry, line, entry, same hash). **A deleted or truncated line is not detected**, nor a deleted file; `n` cannot show it, because `n` is the instance's resolution index and a case's own `n` has legitimate gaps. Detecting deletion needs an anchored chain, a later option (RS4 finding 9) that adds a field without changing a stored entry.
- **The line (ruling R-H; PD-4 owns the shape).** Each stored line is one CloudEvents-shaped JSON object; `None` fields are omitted. PD-2's codec writes and reads it.

| Member | From |
|---|---|
| `specversion` | `"1.0"` |
| `id` | `env.id` (from content) |
| `source` | `byoo:<instance name>` *(default)* |
| `type` | `env.kind`, bare (CloudEvents recommends a reverse-DNS prefix; byoo's kinds are not prefixed) |
| `time` | the stamped time (ISO 8601 with offset), as stamped; always present, because the store refuses an entry without one, so the inverse projection always yields a `TimedEnvelope` |
| `subject` | `env.case`; omitted for no case |
| `datacontenttype` | `application/json` |
| `data` | the payload in PD-2's wire form |
| extension `byooschema` | `byoo.entry/1` |
| extensions `n`, `actor`, `roles`, `versions`, `hash`, `provenance` | `env.n` (a JSON integer, or a decimal string beyond 2^53-1); `env.actor` (a `Who`, omitted when `None`); `env.roles` as an array in PD-3's order, the UTF-16 order of each element's serialised text (omitted when `None`); `env.versions` as a map; `env.hash`; `env.provenance` |

`source` plus `id` is the duplicate test (RS4 finding 2). The actor's issuer travels in `Who.subject` as `<iss>#<sub>`, split at the first `#` (an OIDC issuer has no fragment; ruling R-I); a first-class issuer in `Who` is a proposed revision for D-8, not made here. CloudEvents extension names are lowercase letters and digits (RS4, spec read 27 Dec 2026), and they "should not exceed 20" characters (`byooschema` is 10). Its type system allows scalars only for extensions, and `actor`, `roles` and `versions` are an object, a list and a map, so the line is "CloudEvents-shaped", not conformant; conformance would string-encode those three, a projection change that does not touch stored lines.

```yaml
sprint: S4
weights: {append_durability: 18, bounded_partition_reads: 14, retention_immutability: 13, flat_working_state: 13, thin_code: 14, readable_without_byoo: 9, swappable: 9, mission_default: 10}
candidates:
  jsonl_date_case: {append_durability: 4, bounded_partition_reads: 5, retention_immutability: 5, flat_working_state: 4, thin_code: 2, readable_without_byoo: 4, swappable: 5, mission_default: 5}
  sqlite_file_per_date: {append_durability: 5, bounded_partition_reads: 4, retention_immutability: 5, flat_working_state: 4, thin_code: 3, readable_without_byoo: 4, swappable: 4, mission_default: 2}
  jsonl_per_date_case_in_line: {append_durability: 4, bounded_partition_reads: 2, retention_immutability: 5, flat_working_state: 5, thin_code: 3, readable_without_byoo: 4, swappable: 5, mission_default: 4}
winner: jsonl_date_case
```

## Probe output

Run with `uv run --frozen python <script>` (Python 3.12.12, SQLite 3.50.4), one machine (macOS, APFS), one run; scripts in `S4-scratch/`. Real output, not abridged, except where marked.

`s4_failed_write.py` (a short write by `RLIMIT_FSIZE`):
```text
write 2 returned 20 of 51 (short write: a fragment landed)
held descriptor kept after the failure: (good, unparseable) = (1, 1)
evict, reopen, repair, then append: (good, unparseable) = (2, 0)
lone surrogate refused before any write: UnicodeEncodeError
rows after the refused insert: 0
```
`s4_time_and_names.py`:
```text
string order says a first: False | instant order says a first: True
normalised UTC keys sort by instant: True
NFC equals NFD as strings: False (distinct cases; byoo does not normalise)
NULL case via IS ?: [(1,)] | case c1: [(2,)]
tickets starting with '-' in 20000: 345 (a CLI must pass them after `--`)
directory-name length for the old layout: case= + 57 = 62
```
`s4_append.py` (the file candidate's append timings; macOS `fsync` does not flush the drive cache, Linux was not measured, no power-loss test was run, and `F_FULLFSYNC` is macOS only):
```text
jsonl no fsync   median us 28
jsonl fsync      median us 51
jsonl F_FULLFSYNC median us 4514
sqlite WAL sync NORMAL median us 23
sqlite WAL sync FULL median us 62
4 procs x 2000 x ~1KB O_APPEND: lines 8000 torn 0
torn tail bytes 6 -> truncate to 16
after: ['{"a":1}', '{"a":2}']
last line via 4 KiB tail: 4999
token_urlsafe(16): -YPD-U14Y9PZIEOj4TQDXw 22
```
`s4_partition.py` (the file candidate: names, LRU, held-open against reopen):
```text
volume is case-insensitive: Alpha and alpha are one directory
alpha~b1a96dd646bccaa2 alpha~8ed3f6ad685b959e distinct: True lowercase: True
long case name length: 57 (<= 255)
non-ASCII: caf-etc~c5f0983bd7dd9dc5
open descriptors never above 8 opens 600 (cap 8; 600 appends over 200 files)
held open, write+fsync   median us 26
reopen each, write+fsync median us 45
new file + dir fsync     median us 125
write_all ok
last line parses but has no newline: keep it, add the newline
['{"a":1}', '{"a":2}', '{"a":3}']
```
