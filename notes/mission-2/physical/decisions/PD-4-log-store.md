# PD-4: The default log store is partitioned JSON Lines files; the envelope is CloudEvents-shaped

**Call.** byoo writes a file store, about 140 lines, in the core package as the default adapter of the storage fitting (`verbose_store` and each of `logging_stores`), behind the store interface; standard library only (`os`, `json`, `urllib.parse`). Layout `<root>/<store>/date=<UTC date>/case=<percent-encoded case>/entries.jsonl`, no case under `no-case/`; one `O_APPEND` write per line, `fsync` by default; a torn last line cut back on open; retention by whole `date=` directory, itself logged; no rewrite or delete otherwise. The envelope is CloudEvents-shaped (`specversion` `1.0`, `id`, `source`, `type`, `time`, `subject`, `datacontenttype`, `data`; extensions `byooschema`, `n`, `actor`, `roles`, `versions`, `hash`, `provenance`), projected from `Entry` by the adapter. No predecessor link. An entry with no time is refused.

**Why.** It wins the sprint (4.7 against 4.1 and 3.5; S4), is the mission's default, adds no dependency and keeps writer state to open descriptors. The directory is the index, so a read by case and time never scans the log. Probes: 25 us per append, 46 us with `fsync`, a torn tail recovered, four writers 8,000 lines with none torn.

**Losing options.** SQLite append table: stronger crash atomicity, but delete and vacuum for retention and an opaque file; leads only if durability outweighs 46.88 of 100. `logging` rotating handler: swallows write errors, rotates by time not case. Parquet, Iceberg, Delta: write-once or a commit protocol, a data platform (non-goal).

**What reopens it.** A need for detecting deleted lines (anchored chain); several hosts appending to one log; a named consumer needing strict CloudEvents conformance (string-encode `roles` and `versions`); a durability weight over 46.88; fsync cost on a target file system.

**Traces.**
logical: verbose_store
logical: logging_stores
logical: K-2
logical: C-B3
handed-on: 7.3-row-4
handed-on: 7.3-row-7
handed-on: log-partition

**Dependency effect.** Core runtime: none. Extras: none. Test groups: none (a temp directory).

**Code estimate.** 140 lines in the core: path and key encoding (15), append with outcome (25), torn-tail repair (15), read by case and range (30), retention and listing (25), envelope projection (30). No import does it: the stdlib `logging` handlers have no case partition, no read and no append outcome.

```yaml
decision: PD-4
status: proposed
core_runtime_deps_added: []
thin_code_lines: 140
serves: [verbose_store, logging_stores, K-2, C-B3, 7.3-row-4, 7.3-row-7, log-partition]
```
