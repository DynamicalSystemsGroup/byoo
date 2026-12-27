# PD-4: The default log store is partitioned JSON Lines files (the mission's default); the stored line is CloudEvents-shaped

**Call.** byoo writes a file store in the core package (`.py` under `src/byoo/stores/`), the default adapter of the storage fitting for `verbose_store` and each of `logging_stores`, behind the store interface; standard library only (`os`, `json`, `hashlib`, `datetime`). This is the mission's default log store (MISSION-2.md line 178); it was kept by weighted maximum (4.18 against 3.97 for SQLite per date). Layout `<root>/<store>/date=<UTC date>/case=<slug>~<hash>/entries.jsonl`, no case under `no-case/`, and `<root>/<store>/retention.jsonl`; slug lowercase and at most 40 characters, hash 16 hex digits of SHA-256 of the case, so a case-insensitive volume and the 255-byte limit are safe, and the first line's `subject` is checked against the case on open (a collision is refused). One `O_APPEND` write per line (looping on a short write), `fsync` by default, directory `fsync` for a new file; **on any `OSError` the descriptor is closed and evicted**, and the next append reopens, repairs the tail (cut to the last newline unless the last line parses) and writes. An LRU of at most 64 open descriptors per store; single owning process per root; no timer thread (retention at open and on the first append after the date changes). A refusal before any write of an empty case, an unencodable string, a missing time, a time before the retention horizon or beyond now plus a tolerance (one day), "now" being the bound clock sensor's instant (`Stamper.clock.instant()`; byoo has no clock of its own, and an emulated clock is not refused); any refusal or error is the entry's `cannot_be_determined` on `entries`, naming the store, the action staying `permitted`. Reads take a range or a limit, walk dates newest first and skip, count and report an unparseable line; ordering across partitions is the parsed UTC instant, then `n`. `last_n()` (the largest `n` among the last lines, by tail read, of every retained date's case files, the `no-case` file included, at startup, because a backward clock step can leave the newest date without the highest `n`) serves PD-5's startup guard. Retention is per store, in days, deleting whole `date=` directories by date; the deletion is a plain line in `retention.jsonl` (no hash, no `byooschema`, not an entry). The stored line is CloudEvents-shaped and owned here: `specversion` `1.0`, `id`, `source`, `type` (bare kind), `time`, `subject` (the case), `datacontenttype`, `data` (PD-2's wire form), and extensions `byooschema` (`byoo.entry/1`), `n` (a JSON integer, or a decimal string beyond 2^53-1), `actor` (a `Who`, whose `subject` is `<iss>#<sub>`), `roles` (an array in PD-3's order, the UTF-16 order of each element's serialised text), `versions`, `hash`, `provenance`; `None` is omitted; `time` is always present (an entry without one is refused), so the inverse projection always yields a `TimedEnvelope`. PD-2's codec writes and reads it; a verifier recomputes `hash` by PD-3's field-to-tag table and RFC 8785. No predecessor link.

**Why.** It is the chief engineer's default and wins the sprint by the weighted maximum with a margin of 0.21 (4.18 against 3.97 and 3.93; S4), which a departure would have needed to overcome. It needs no dependency, the directory is the index so a case read never touches another case, and retention is a directory delete. Its working state is bounded by the descriptor LRU, not by the log.

**Losing options.** SQLite file per store and date: leads on engineering alone (4.19 against 4.09 before the mission-default criterion), because an insert is whole or absent and the case needs no path; it scores 2 on the mission default (a binary database per day, case an index not files). **It is the cheap swap**, should the chief engineer prefer it: the line shape and PD-5's `last_n()` interface are the same, and closed days can be exported between layouts without changing a hash. It wins if `mission_default` weighs under 3.22 or durability above 32.24. One JSONL file per date with the case in the line: a case read scans every case's lines. Rotating loggers and Parquet, Iceberg or Delta are not candidates.

**What reopens it.** The chief engineer choosing SQLite per date; a need to detect deleted lines (add an anchored chain); several hosts or processes appending to one log (another adapter); a named consumer needing strict CloudEvents conformance (string-encode `actor`, `roles`, `versions`); a power-loss test showing `fsync` insufficient on a target volume; a logical event kind for the retention line.

**Traces.**
logical: verbose_store
logical: logging_stores
logical: K-2
handed-on: 7.3-row-4
handed-on: 7.3-row-7
handed-on: log-partition (boundaries.md section 7, "The log's partition": keys, indexes, retention)
handed-on: 7.3-row-6 (a store that declines an append: `cannot_be_determined` on `entries`)

**Dependency effect.** Core runtime: none. Extras: none. Test groups: none (a temporary directory).

**Code estimate.** 265 lines in the core (`.py` under `src/byoo`, counted as `scripts/count_core.py` counts it): partition names, collision check and validation (35), append with outcome, short-write loop, eviction and directory `fsync` (40), LRU of descriptors and tail repair (40), read by case and range with skip and count (35), `last_n` (15), retention and purge (25), the projection `Entry` to line and its inverse line to `Entry` (50), time, horizon and error handling (25). Counted against the limit: `src/byoo` is 15,029 lines today against 14,998 (ruling R-K), so this record's 265 lines make 15,294 before any other record; the store is core, not an extra, so no exclusion rule applies, and the limit is a carried matter for the chief engineer. No import does it: the standard library's rotating loggers have no case partition, outcome or read. `surface_lines` is 0.

```yaml
decision: PD-4
status: proposed
core_runtime_deps_added: []
thin_code_lines: 265
surface_lines: 0
serves: [verbose_store, logging_stores, K-2, 7.3-row-4, 7.3-row-7, 7.3-row-6, log-partition]
```
