# RS4: Logging practice for large event logs

**Question.** Logging practice for large event logs: structured events, JSON Lines, columnar and table formats,
partitioning, compaction, retention.

## Findings

1. **JSON Lines is a trivially appendable framing.** UTF-8 without a byte order mark; one complete JSON value per
   line; `\n` terminator (a final one recommended); no blank lines; extension `.jsonl`; stream compression
   (`.jsonl.gz`) is the recommended way to shrink it [1]. Appending a line never touches earlier bytes, so it needs no
   rewrite and no index.
2. **CloudEvents gives a ready envelope.** Required attributes: `id`, `source`, `specversion`, `type`. Optional:
   `datacontenttype`, `dataschema`, `subject`, `time`. `source` + `id` must be unique per distinct event, which makes
   a re-sent duplicate detectable. Extension attributes are allowed, with the same naming and type rules, and carry no
   defined meaning [2]. `dataschema` is the spec's schema pointer; the spec's version field `specversion` versions the
   envelope only [2]. The JSON format puts extensions at top level, keeps `data` (JSON value) apart from
   `data_base64`, and defines a batch form (an array); it does not mention JSON Lines [3]. One event per line is
   therefore a convention byoo would add, not a CloudEvents rule.
3. **OpenTelemetry's log model separates two clocks.** `Timestamp` is when the event happened at the source
   (optional); `ObservedTimestamp` is when the collector saw it. A record with a non-empty `EventName` is an Event.
   Context sits in `Resource` (the producer), `Attributes` (per occurrence) and `Body` (free or structured) [4]. This
   maps onto R-8's need to tell what byoo landed or observed from what an operator reported: report time versus
   observation time are different fields, not one.
4. **Neither standard carries integrity, attribution by role or hash.** Both leave those to extensions or attributes
   [2][4]. Content hashing and chaining are byoo's own addition.
5. **Columnar files are write-once.** A Parquet file is magic, column chunks per row group, then footer metadata and
   its length; the footer is written last "to allow for single pass writing" [5]. So a Parquet file is closed by its
   writer and is not appended in place (my inference from the layout; [5] does not discuss appends). Streams are
   therefore written row-wise first and converted to columnar later, in batches.
6. **Open table formats add commits over immutable files.** Iceberg: data files are immutable; a table change writes a
   new metadata file and swaps the pointer atomically; writers are optimistic and retry if the base snapshot moved;
   partition specs evolve under spec IDs without rewriting queries [6]. Delta Lake: a `_delta_log` of numbered entries
   with `add`/`remove` actions; checkpoints let readers skip replaying the whole log; removed files are physically
   deleted by `VACUUM` after a retention period (default 7 days); partition values are recorded in the log and
   directory names are only a convention; an `appendOnly` feature exists but is active only when `delta.appendOnly` is
   true [7]. Iceberg's maintenance list names expire snapshots, compact data files, rewrite manifests, delete orphan
   files [8] (headings only; the operation text was not read).
7. **Compaction and retention are two separate acts.** Compaction rewrites many small files into fewer large ones
   without changing content; retention deletes data or history after a period. In both table formats each is a new
   commit followed by lazy physical deletion [6][7][8]. For a log that must be immutable, compaction is the one that
   needs care: it must preserve events byte-for-byte or re-attest them, otherwise it is a rewrite.
8. **Hive-style partitioning is a directory convention.** `key=value` directories (for example
   `date=2026-12-25/case=c1/`) are read by DuckDB as partition keys and values, and filters on those keys skip the
   files in non-matching folders [9]. Delta states the same layout is only a convention while the log holds the truth
   [7]. Iceberg derives partition predicates from column predicates so the layout can change without changing
   queries [6].
9. **Tamper evidence has a known pattern.** RFC 6962 (Certificate Transparency): a log is an ever-growing Merkle tree;
   a later tree contains every earlier tree as a prefix; inclusion (audit) proofs show a record is present and
   consistency proofs show history is unchanged, the latter bounded by ceil(log2(n))+1 nodes; it makes tampering detectable, not impossible, and relies on signed
   roots held by others [10]. A simple hash chain (each event carries the hash of its predecessor) detects an edit
   inside the chain; it cannot detect a rewrite of the whole file that recomputes every hash, unless the latest hash
   is anchored somewhere the writer cannot alter (my reasoning, confirmed by the probe below).
10. **Appends on local files.** POSIX `write` with `O_APPEND` sets the offset to the end before each write with no
    intervening modification; the text does not use the word atomic for it, and the `PIPE_BUF` non-interleaving
    guarantee is for pipes only [11]. A single writer per partition file, one `write` per line, is the safe design;
    multiple writers need a lock or a store that arbitrates.
11. **Probe (standard library only, scratch folder, 20,000 events, one partition file, 4.1 MB).** Per-append median 58
    µs for the first 1,000 and 61 µs for the last 1,000: flat. The writer holds only the last hash per open partition,
    not the log. After a cold restart it recovered that hash by reading the last 4 KiB of the file (270 µs). Full-file
    verification passed; editing one middle line made it fail. Probe:
    `/private/tmp/claude-501/s/224327342969/scratchpad/WP10-RS4/probe.py`, not committed. One machine, one run, a hot
    cache: indicative only. The measured latency includes opening, writing and closing the file on every append.
12. **Working state stays flat by construction.** What keeps latency flat is that the writer's state is a handful of
    values (tail hash, partition paths) and reads of the log are not on the write path. In Delta, readers use
    checkpoints for the same reason [7]. In byoo, R-9's "state and response time do not grow with the logs" means no
    operation may scan the log; any need to read history (a case's earlier events) goes through the store interface
    and a partition, not a full scan. This is a design consequence, not a claim by a source.

## Where sources disagree or are thin

- CloudEvents and OpenTelemetry overlap (both define an event with time, source, type, attributes) and neither defines
  integrity; no source says which a SOP log should follow. I found no source for hash-chaining event logs beyond RFC
  6962's Merkle design; per-file chains are common practice, not a standard.
- The Iceberg and Delta pages were long and my fetches covered the first part only (Iceberg spec 100,000 of 266,188
  characters; Delta 100,000 of 215,741); snapshot expiry and Delta's append-only rules were not read in full.
- `O_APPEND` multi-writer behaviour differs by file system (network file systems especially); [11] does not settle it.
- Immutability is enforced differently by each: Delta's `appendOnly` is a table property a writer honours, Iceberg has
  no such flag in what I read, and a plain file can be edited by anyone with access. "A rewrite is refused" is
  therefore the store interface's rule, backed by detection (chain, anchor), not a property of the format.

## What byoo takes, what it leaves

**Takes.** As candidates for D-2 and D-4; the format and store choice belongs to those studies. MISSION-2.md's default
already names local append-only files partitioned by date and case, standard library only; this record decides
nothing beyond it. (a) byoo could take JSON Lines (one event per line, UTF-8, `\n` terminated) in Hive-style
`date=.../case=.../` directories, one writer per file, `O_APPEND`, one `write` per line [1][7][9][11]. (b) byoo could take
a CloudEvents-shaped envelope (`id`, `source`, `type`, `time`, `subject`=case, extension attributes for actor, role,
provenance kind, schema version, hash, previous hash) and OpenTelemetry's two-clock distinction (occurrence versus
observation) [2][4]. (c) byoo could take a per-partition hash chain with the head hash as the only writer state, and
an option to anchor the head outside the store [10][11]. (d) A store interface could cover: append (one event,
returns an identifier or refuses), read by case and time range (a bounded partition scan, never the whole log),
verify (chain and anchor), list partitions, declare and apply retention (whole-partition expiry by date, itself
logged), seal a closed partition (no more appends), and refuse any rewrite or delete outside retention. Compaction,
if any, could be a sealed-partition operation that reproduces the same events and hashes. Capabilities a store lacks
(ranged reads, atomic multi-event append) could be declared, not assumed.
**Leaves.** Parquet or Arrow, Iceberg or Delta, query engines, dashboards, joins across cases, long-term analytics and
the data platform that ingests the logs: all outside byoo, reached by an exporter or by a remote store from D-4.
Remote object stores and their commit protocols, Merkle proofs and signed roots (a later option), and the choice of
anchor are D-4's. Retention periods are each class's declaration, not byoo's.

## Feeds

- G5, R-9: the logging policy's storage form (append-only, partitioned, hashed, flat state, declared retention).
- R-8: the envelope fields that distinguish landed, observed, reported and deviation.
- D-2: the logging-form study (envelope choice, one hash chain or none, what the store interface must cover).
- D-4: the log-format and store study (JSON Lines against Parquet or table formats; remote stores; compaction;
  anchors).
- G6 and D-3: the event schema and store interface contract (versioned, refuses rewrites).

## Sources

1. https://jsonlines.org/ (read 25 Dec 2026)
2. https://github.com/cloudevents/spec/blob/main/cloudevents/spec.md (main, read 25 Dec 2026)
3. https://raw.githubusercontent.com/cloudevents/spec/main/cloudevents/formats/json-format.md (main, read 25 Dec 2026)
4. https://opentelemetry.io/docs/specs/otel/logs/data-model/ (read 25 Dec 2026)
5. https://parquet.apache.org/docs/file-format/ (read 25 Dec 2026)
6. https://raw.githubusercontent.com/apache/iceberg/main/format/spec.md (main, first 100,000 characters, read 25 Dec 2026)
7. https://raw.githubusercontent.com/delta-io/delta/master/PROTOCOL.md (master, first 100,000 characters, read 25 Dec 2026)
8. https://iceberg.apache.org/docs/latest/maintenance/ (headings only, read 25 Dec 2026)
9. https://duckdb.org/docs/2.0/data/partitioning/hive_partitioning.html (read 25 Dec 2026)
10. https://datatracker.ietf.org/doc/html/rfc6962 (RFC 6962, read 25 Dec 2026)
11. https://pubs.opengroup.org/onlinepubs/9799919799/functions/write.html (POSIX.1-2024, read 25 Dec 2026)
