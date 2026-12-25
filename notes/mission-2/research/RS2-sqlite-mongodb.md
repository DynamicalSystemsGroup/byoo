# RS2: SQLite and MongoDB as stores: access, change detection, interface, dependency cost

Question (verbatim from the scope's table): SQLite and MongoDB: access from Python, change detection, what a store interface must cover; the dependency cost of each

## Findings

1. **SQLite costs no dependency.** Python's `sqlite3` module is in the standard library; this machine's build links SQLite 3.40.1 [1][9]. For R-12 the count is zero for a SQLite representation.

2. **PyMongo is one package with one required dependency.** Latest read: 4.20.3, Apache-2.0, Python 3.11 or later, requires `dnspython` 2.7 or later (nothing else). Wheels are about 0.8 to 1.2 MB, the sdist 2.8 MB [3]. Kerberos, AWS auth, OCSP, encryption and compression arrive only as optional extras [3]. A MongoDB representation therefore adds two packages (PyMongo, dnspython), and belongs outside the core (R-12 counts the core only; MISSION-2.md).

3. **MongoDB needs a server byoo does not ship.** The store is a separate `mongod` or a hosted cluster, reached over the network. No claim here is tested: MongoDB was not installed or run.

4. **SQLite change detection from outside, cheap: `PRAGMA data_version`.** It changes between two reads on one connection when any other connection (other process included) committed; it does not change for that connection's own commits; values compare only within one connection [2]. Probe (SQLite 3.40.1, WAL, two connections): the value moved 2 to 3 after the other connection's commit and stayed 3 after the first's own commit [8]. It says that something changed, not what, by whom or when.

5. **SQLite cannot report what changed through the stdlib hooks.** The stdlib exposes `set_authorizer`, `set_progress_handler` and `set_trace_callback` but no update hook [4]; probe confirmed no `*hook*` attribute [8]. The C update hook fires only for rowid tables, skips `WITHOUT ROWID`, `REPLACE` conflict deletes and truncate-optimised deletes, and is per connection [5]. The session extension (changesets) is a compile-time option (`SQLITE_ENABLE_SESSION`), also per connection [6]. So row-level change detection across writers is by data in the database: a version column per row and/or a change-log table filled by `AFTER` triggers. Probe: a trigger recorded another connection's update in a log table with a sequence number and timestamp [8]. The writer identity needs a column the writer sets; SQLite knows no user.

6. **SQLite conditional write is plain SQL.** `UPDATE ... WHERE id=? AND ver=?` with `ver=ver+1`; the cursor's `rowcount` is 1 on success and 0 when stale (probe: stale 0, fresh 1) [8]. With `isolation_level=None` the caller controls `BEGIN IMMEDIATE`; Python's default (3.12 legacy mode) opens transactions implicitly only before DML, and the documented recommended mode is `autocommit=False` [4]. Writers are serialised: one writer at a time, readers do not block [7].

7. **SQLite is a local store by construction.** WAL (the mode with concurrent readers) needs shared memory on one host and does not work over a network filesystem [7]; without WAL, locking over network files is the file system's problem. A shared SQLite file is "outside" only for processes on the same host. A remote SQLite needs a server in front, which is another store with its own interface.

8. **MongoDB conditional write is a single-document atomic filter [13].** `findOneAndUpdate({_id, version: n}, {$set..., $inc: {version: 1}})` returns null when the filter no longer matches, so a stale version is a refusal the caller sees [10]; the `null` return is read from the upsert section of that page (no match, nothing inserted), not checked on a server. The atomicity page states write operations are atomic at the single-document level and gives the same expected-value filter [13]. PyMongo's `update_one` reports `matched_count` for the same test (driver docs; not read). Multi-document atomicity is by distributed transactions [13]; that they need a replica set is stated on a Transactions page not read here.

9. **MongoDB change detection is change streams.** Events carry a resume token; resume depends on the oplog still holding the token; only majority-committed changes appear; the page lists replica sets and sharded clusters as where they are available; it does not state that standalone `mongod` is excluded (that exclusion is inferred from the list, not stated) [11]. An event names the operation and document key; the source/time of an observation is by byoo's own fields, as in SQLite.

10. **Neither store gives "who" for free.** In both, the writer, the source and the observation time are fields byoo defines in the stored record or log row (R-6: observations carry source and time).

11. **The first mission's store is local, whole-file and unconditional.** `RecordStore` writes one Turtle file per record with temp file plus `os.replace`; it has no compare-and-set. Outside change is found afterwards by `check_since`, which compares file bytes with an earlier copy and reports `removed` or `changed` [12]. A conditional-write interface would be new.

12. **What a store interface must cover, as these two stores show** (candidates, not a design):
    - **read** by key and by query, returning the value together with a **version token** (SQLite: row `ver`; MongoDB: `version` field or document revision; file store: byte digest);
    - **conditional write** `put(key, value, expected_token)` that refuses on mismatch, with the refusal distinguishable from an error (rowcount 0, null return) and naming the current token;
    - **observe** `changes(since_cursor)` returning events with source and time, plus a cursor to resume; the cursor may be unavailable (MongoDB oplog trimmed; SQLite `data_version` only says "something changed"), so the interface needs a "cannot say, re-read" answer;
    - **a declared consistency scope**: one key, one set, or none (MongoDB single document; SQLite one database file; file store one file), because R-6 needs the refused-confirm outcome (deferred, staged or compensated) to be declared per write, and a multi-key write may not be atomic on every store;
    - **no assumption of locality**: no path, no file handle, no shared clock; tokens and cursors are opaque; every call may fail as "unreachable" (R-6: a remote store passes the same suite).

## Where sources disagree or are thin

- The update-hook page does not state outright that other connections' changes are not reported; the claim of per-connection scope rests on its wording plus the `data_version` page [2][5].
- PyMongo sizes come from PyPI pages truncated by the fetch; the figures are those visible, and the transitive-dependency list is from the package metadata [3].
- MongoDB claims in 8 and 9 are from documentation only (no server run); multi-document transaction requirements and `matched_count` were not read.
- Python 3.15 docs were read for `sqlite3` [4]; the 3.12 semantics of `autocommit` should be checked against the interpreter byoo pins (3.12).

## What byoo takes, what it leaves

- Takes: SQLite through the stdlib as a zero-dependency representation, with a version column, `data_version` as the cheap "changed" signal and a trigger-filled log for what changed; MongoDB through PyMongo as an optional package outside the core, conditional write by version filter, change streams where a replica set exists; the interface shape of finding 12 (version token, refusing conditional write, resumable observation with a "re-read" answer, declared consistency scope, no locality).
- Leaves: update hooks and the session extension (not in the stdlib, build-dependent); SQLite over a network file system; assuming change streams exist (standalone MongoDB has none); a MongoDB server in byoo's image; any claim of multi-document atomicity across stores.

## Feeds

- G3 (outside change noticed, never overwritten): version tokens and observation cursors are the two mechanisms; both stores support them by fields byoo defines.
- R-6: finding 12 lists what each write must declare (scope, refusal outcome); a remote store is the MongoDB case, SQLite the local one.
- R-12: SQLite adds 0 dependencies; MongoDB adds 2 (PyMongo, dnspython), outside the core.
- D-2's domain-interface study: the candidate interface; D-4's tool studies: SQLite and MongoDB entries; D-6: the two representations' examples.

## Sources

1. https://docs.python.org/3/library/sqlite3.html (Python 3.15 docs read 25 Dec 2026; the 3.12 docs also checked for the behaviours used, and the probe was re-run by the reviewer under Python 3.12.12, SQLite 3.50.4, with identical behaviour).
2. https://www.sqlite.org/pragma.html#pragma_data_version (read 25 Dec 2026).
3. https://pypi.org/pypi/pymongo/json and https://pypi.org/project/pymongo/ (4.20.3, released 10 Dec 2026; read 25 Dec 2026).
4. Same as 1 (hooks list, transaction control).
5. https://www.sqlite.org/c3ref/update_hook.html (read 25 Dec 2026).
6. https://www.sqlite.org/sessionintro.html (read 25 Dec 2026).
7. https://www.sqlite.org/wal.html (read 25 Dec 2026).
8. Probe, run in a throwaway folder (Python 3, SQLite 3.40.1, 25 Dec 2026; reviewer re-run on 3.12.12 / SQLite 3.50.4 identical). Two connections `a`,`b` on one file in WAL; `isolation_level=None`:
   ```
   a: pragma data_version -> 2 ; b: update t set v='2',ver=ver+1 ; a: pragma data_version -> 3   (other's commit)
   a: update ...(own commit)                                        ; a: pragma data_version -> 3   (unchanged)
   a: update t set ... where id='x' and ver=1 -> rowcount 0 (stale) ; ... and ver=3 -> rowcount 1
   create trigger tr after update on t begin insert into log(id) values(new.id); end
   b: update t set v='9' ; select * from log -> [(1,'x','2026-12-25 18:55:31')]
   hasattr(a,'set_update_hook') -> False ; hooks present: set_authorizer, set_trace_callback
   ```
9. Same probe: `sqlite3.sqlite_version` = 3.40.1 (the run above).
10. https://www.mongodb.com/docs/manual/reference/method/db.collection.findOneAndUpdate/ (read 25 Dec 2026).
11. https://www.mongodb.com/docs/manual/changeStreams/ (read 25 Dec 2026).
12. `src/byoo/records/store.py` (`_write`, `check_since`) at the branch base `5492bb8e`.

13. https://www.mongodb.com/docs/manual/core/write-operations-atomicity/ (read 25 Dec 2026).