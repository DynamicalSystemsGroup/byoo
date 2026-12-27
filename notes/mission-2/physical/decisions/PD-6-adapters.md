# PD-6: The world's adapters: the adapter surface, the clients, and the contract for a read that starts nothing

Written 27 Dec 2026; revised the same day after a fresh review. From sprint S6 (`notes/mission-2/physical/sprints/S6-adapters.md`).

## Call

**Where (a default, S6).** Modules `byoo.adapters.{rdf,sqlite,sysml,mongo}` in the one `byoo` distribution, imported lazily; extras `byoo[rdf]` (rdflib and pyshacl, per the PM's ruling R-C; the RDF adapter and the RDF representation live under it) and `byoo[mongo]`. SQLite and SysML v2 need no extra.

| Adapter | Import or write | Library, range, licence | Lines (est.) |
|---|---|---|---|
| RDF | import | `rdflib>=7.6,<8` (7.6.0, 13 Feb 2026, BSD-3-Clause), in `byoo[rdf]`. That extra also pulls `pyshacl` (about 10.8 MB, a figure from the first review's reading of PyPI, not verified here), which the adapter does not need; the conformance runner does | 170 |
| SQLite | import (stdlib) | `sqlite3`; `PRAGMA data_version` exists since SQLite 3.8.8; Python 3.12 builds on this machine linked 3.40.1 and 3.50.4 (the interpreters differ; neither is below 3.8.8) | 100 (the 50-line shared helper is in the core, `byoo/stores/_sqlite.py`, counted once in PD-5) |
| SysML v2 | write (S6 sub-study) | stdlib `urllib.request`, `json`; OMG Systems Modeling API 1.0, read as the services repository's OpenAPI (https://raw.githubusercontent.com/Systems-Modeling/SysML-v2-API-Services/master/public/docs/openapi.json); the specification page answered 403, so the adoption date of 30 Jun 2025 is RS1's and unverified here | 400 |
| MongoDB | import | `pymongo>=4.20,<5` (4.20.3, 10 Dec 2026, Apache-2.0) with `dnspython>=2.7,<3` (ISC), in `byoo[mongo]` | 120 |

Declined: `flexo-sysml` 0.2.0, `sysml2kit` 0.5.0, `mbse4u-sysmlv2-helpers` 0.1.5, the Python reference client `Systems-Modeling/SysML-v2-API-Python-Client` (last commit Oct 2021), and the Rust `sysml-toolkit` binding (the name `sysmlv2` on PyPI is an unrelated 0.0.1 placeholder; RS1 11, 12). `sysml-toolkit check --strict` stays an out-of-process oracle only.

**The SQLite adapter and PD-5's store share one helper.** PD-5's held-state and job store (read-write, owned by byoo) and this world adapter (read-only on a system byoo does not own) both need: opening a connection (`isolation_level=None`, WAL where byoo owns the file, `mode=ro` URI where it does not), the `data_version` read, and the `UPDATE ... WHERE key=? AND ver=?` conditional write returning matched or refused. That is `byoo/stores/_sqlite.py` (50 lines, in the core, counted once, in PD-5; this adapter imports it). They stay two classes because their ownership differs: PD-5's tables are byoo's schema; the world adapter's tables are the system owner's, and byoo adds no column, trigger or log table to them (F-I3).

### The adapter surface

A `Plant` subclass was the first draft and is withdrawn: `Plant.put(key, value)` takes no expected token and returns nothing, `Actuator.land` stale-tests, then calls `plant.write`, and `bind(mode="simulator")` seals and labels a `Plant` binding as a simulator (`spec/logical/binding.py`). A real store is a flight binding.

**Real today** (in `spec/`): `bind(decl, None, observe_fill, land_fill, custodian, mode="flight", real_source=RealSource(name))`; a flight filling that carries an `apart` attribute, which `listing._reading` honours through `getattr` (a filling without one is read as given); and the types `Read`, `Outcome`, `Permit`.

**Proposed here** (new code, `byoo.adapters`, beside `binding.py`, no edit to it):

```
record(key) -> (value, token) | None
records(keys) -> {key: (value, token)}                # optional batch inside one observe (7.3-row-11); no cache across steps
held() -> keys
changed(cursor) -> (keys, new_cursor) | CannotSay     # the outside-change signal; "cannot say, re-read" is an answer
put(key, value, expected_token) -> Written(token) | Refused(current_token)   # Unreachable raised
volatile: bool = False                                # proposed; no such attribute exists in clock.py today
reports: str | None                                   # the E_D kind a changed reading is reported as (as Sensor.reports)
```

`byoo.adapters.flight(decl, adapters)` builds the two fillings. Beyond the protocol it must also supply what the simulator path gets from `binding.py` and the kit, which is why the estimate is 330 lines and not 230:

- observe's body: key selection through `decl.records(...)`, each sensor's claims, building `Report`s from `changed` (the body of `binding.observe`, re-written over adapters);
- a map from each declared variable to its store key (`Sensor.reads`' role);
- from `land`: the stale test by token against `record`, then `put` with the expected token, `Refused` giving the outcome `stale` and `Unreachable` giving `cannot_be_determined`; and a `world` answer, which `Actuator.land` returns from `plant.snapshot()` (binding.py) and `listing.py` reads as `state["world"]` (a real store has no snapshot: the answer is the records the step read, with their tokens);
- the clock exclusion from the stale test, re-implemented from `volatile` (today only the simulator branch of `bind` sets `Actuator.clocks`);
- the clock sensor's entry into the flight observe (and PD-10's land re-read of clock-reading guards goes through it);
- a wholly new flight `apart`: `binding._copy_of` raises `TypeError` for any sensor that is not a kit `Sensor` or `ClockSensor`, so the simulator's copying cannot be reused, and the flight `apart` is a filling that reads and never calls `changed`.

Keeping the land filling consistent with `Actuator.land` is checked by running the same land contract tests against both.

**The token and outside-change signal per adapter:**

- RDF: token is a SHA-256 of the subject's canonical concise bounded description (canonical N-Triples, blank nodes by `rdflib.compare`); `changed` compares the document digest or the remote ETag where given, else "cannot say". Write: compare the whole-document digest (conservative: a change to another subject of the same document also refuses the write, which is safe and stricter than the per-subject token), then replace the whole file (temp plus `os.replace`) or SPARQL update; scope: one document, race between compare and replace declared.
- SysML v2: `changed` reads the branch `head` commit id (`GET /projects/{p}/branches/{b}`); a step's reads are pinned to that commit (`GET .../commits/{c}/elements`, immutable); an element's token is a SHA-256 of its canonical JSON payload, and element-wise change is a compare of two commits' element sets by `@id` or the server's `/commits/{compareCommitId}/diff` (the services repository's OpenAPI, `info.version` 1.0, has both `/diff` and `/changes`). Write: the OMG API as live carries no precondition on a write: `CommitRequest` has only `@type`, `alias`, `change`, `description` and `name` (`additionalProperties` false), `POST /projects/{id}/commits` takes only a `branchId`, and the response's `Commit.previousCommit` is an array of `Identified`. So the write is a post to the branch, and the refusal is the client's own head check immediately before the post, a check and not a guard (the race is declared in the write's scope). Where the store is Flexo the adapter also sends `If-Match` with the branch etag and treats a 412 as `Refused`; that is RS1's source-level finding (RS1 4, 15), not exercised, and an optimisation only. A 409 is `Refused`; a 401 or 403 is a refusal of authority; a 5xx or a network error is `Unreachable`. Credentials are the caller's, passed in; byoo stores none.
- SQLite: `changed` reads `PRAGMA data_version` on the adapter's own connection (it says only that something changed: the answer is "re-read", not keys; RS2 4); token is the declared version column else a digest of the row; reports only where the system owner keeps a change-log table. Write: `UPDATE ... WHERE key=? AND ver=?`, `rowcount 0` is `Refused`; scope: one database file, one host.
- MongoDB: token is a declared `version` field else a digest of the document as read; `changed` opens a change stream where a replica set exists (the stream is a cursor, so state: it lives in `changed`'s cursor, never in a read) and otherwise answers "cannot say". Write: `update_one` with the version filter, `matched_count 0` is `Refused`; scope: one document.

## The contract for a read that starts nothing (P-3)

Every adapter's `record` and `records` meets these clauses, each with its check (the contract suite runs all of them against every adapter):

1. **It issues only reads.** SQLite: the reader opens `file:...?mode=ro` (on a WAL database this needs a writable directory or an existing `-shm` file, else the open fails: the adapter reports that as `Unreachable`, not as a write) and installs `sqlite3.set_authorizer`, which denies every action but SELECT, READ, FUNCTION and the `data_version` pragma. HTTP: the stub server records methods; assert every request in a read was a GET. MongoDB: a `pymongo.monitoring.CommandListener` records command names; assert only `find` and `getMore` appear and no write command; a read-only role is not relied on (a `mongod` without auth enforces none) and `dbHash` is never used (it takes locks). RDF: the file's mtime and digest are unchanged after the read, and the read succeeds on a file with read-only mode.
2. **It is repeatable.** Read twice with no outside change; the two `(value, token)` pairs are equal.
3. **It moves no change signal.** Compare before and after a read: SQLite `data_version`, SysML branch head and etag, MongoDB the documents, RDF the document digest; unchanged.
4. **The token comes from the store, never from a count of reads.** Read N times; the token is constant.
5. **It advances no memory of byoo's.** The adapter's attributes (cursor, report memory) are compared before and after a read; equal. `changed` alone advances the cursor and the report memory, once per step; a MongoDB change stream is a cursor and so state, held in `changed`'s cursor, never in a read.
6. **A listing consumes nothing.** The flight observe filling carries an `apart` that reads and never calls `changed`; `listing._reading` already uses it (above). Check: a listing evaluation followed by a step equals the step alone, reports included. An explicit listing-mode flag threaded through `listing._reading`, `binding.observe` and the flight filling contract is the alternative and a proposed revision for D-8 (three touch points; not a one-line change).
7. **`volatile` is the exemption from clauses 2 and 4, and nothing else.** A sensor whose value moves by itself sets `volatile = True`; it is exempt from the repeatability and token-from-store clauses and from no other (it still issues only reads, moves no signal, advances no memory except its read count). The contract suite checks that a volatile sensor passes clauses 1, 3 and 5, fails 2 and 4 by design, and that a non-volatile sensor failing 2 or 4 is a failure. The kit's only volatile sensor is the clock; `ClockSensor` has no such attribute today (`spec/logical/clock.py`), so adding it is a proposed revision for D-8, and the flight assembly reads it with `getattr(s, "volatile", False)`. The clock's token is a read sequence number meaning only order; it takes no part in the stale test (re-implemented from `volatile` in the flight land, as above), in any hash or in any comparison across reads. `ClockSensor.news` returns an empty list (`clock.py`), so the clock reports nothing.

Reconciling test CT-WO-2 (test-design.md: a listing "leaves ... a clock sensor's token where they were") with each listing row's read advancing the clock's count: the listing reads through the `apart` copy, so the originals' count stays where it was and the copy's advances; both statements are true only of their own objects. A real clock has no copy: in flight the count of the one clock sensor advances on each listing row, which is harmless as above, and CT-WO-2's clock clause then holds for the simulator only; the flight check is that no comparison depends on the count.

Costs and limits: `changed` for SQLite says only "re-read", so a step re-reads the keys its declarations name (not a full scan: the adapter reads those keys, where `Sensor.news` scans `plant.held()` and every record on each call); a MongoDB or SysML store that cannot give a change signal answers "cannot say" and the step re-reads.

## Why

Import where a stable library exists; write where the alternatives are young and the surface about ten routes (S6 sub-study: 415 against 220 and 200). A new surface, beside `binding.py`, because a `Plant` cannot carry a refusal and a real store must not be labelled a simulator. The read contract is a list of clauses with a check each, because a prose promise is untested.

## Losing options

- The shape as a separate `byoo-adapters` package, or each adapter beside its representation package: a reversible default, not lost on merit (S6, "Default: the shape").
- Each class supplies its own fittings and byoo ships only the contract: contradicts mission R-6 and OD-2 (a remote store passes the same suite), and no real adapter would be tested.
- Adapters as `Plant` subclasses: cannot return a refusal; labelled simulator.
- Reads-are-counted as the general rule: refuses every step's own landing as stale.
- `flexo-sysml`, `sysml2kit`, the Python reference client, the Rust binding: S6.
- A SQLite update hook or session extension: not in the stdlib (RS2 5).

## What reopens it

- A stable, maintained Python client for the OMG API, or for Flexo, with users beyond its author: re-score import against write.
- A third party wanting adapters without the core, or a release needing adapters versioned apart: move to the package shape.
- A run of Flexo showing the OMG-to-Layer-1 mapping, `If-Match` support or the head signal differs from RS1's reading, or the adopted 1.0 API's `previousCommit` field differing from the Cookbook's.
- A `mongod` in CI showing PyMongo behaving otherwise than the documentation read.
- A chief-engineer preference for an explicit listing-mode flag over the `apart` attribute.

## Traces

- logical: boundaries.md section 3, the world's basic affordances 1 to 4
- logical: W-53 (reports), W-47 and W-48 (the World handle)
- logical: mission R-6 (outside change, refused confirm, remote store) and mission R-10 (rebind)
- handed-on: P-3
- handed-on: 7.3-row-10
- handed-on: 7.3-row-11
- handed-on: WP13-D4

## Dependency effect

Core runtime: none added (the two core dependencies move to `byoo[rdf]` under PD-8, not here). Extras: `byoo[mongo]` = `pymongo>=4.20,<5` (plus `dnspython`); `byoo[rdf]` as above. Test groups: the SQLite, RDF and SysML contract tests run in the default suite (SQLite on a temporary file, SysML against a stdlib `http.server` stub, RDF on temporary files). The MongoDB contract tests need a real `mongod` (not `mongomock`, last released Nov 2024 and not a faithful store): they are gated on `BYOO_MONGO_URI` and skipped by default; running them in CI needs a `mongo` service container, which is a work item this record does not carry (WP15 does not edit CI), so until that lands MongoDB behaviour is documented, unrun. Any live Flexo run is likewise outside the default suite.

## Code estimate

Code lines, by module, about 1,120: the surface and the two flight fillings 330 (no library), RDF 170, SQLite world adapter 100, SysML v2 client 400, MongoDB 120. R-12's count (`scripts/count_core.py`) is raw `.py` newlines under `src/byoo`, docstrings included, so add about a fifth: about 1,350 raw lines. The shared SQLite helper (50 lines) is in the core and counted once, in PD-5.

Two readings, on the base's 15,029 lines (mission limit 14,998 at M3), this record's additions alone, before any other PD's:

| Reading | Counted from this record | Total at the base |
|---|---|---|
| Extras counted (today's script): every module under `src/byoo` counts | about 1,350 raw | about 16,380 |
| Extras excluded (a count-script rule, a proposed revision for D-8, the chief engineer's call; not assumed): the `rdf` (170) and `mongo` (120) modules, about 350 raw, do not count | about 1,000 raw | about 16,030 |

SQLite and SysML v2 need no extra, so they count under both. Either way phase 4 must net down by well over the cap's gap, and this record does not resolve it. No import does the SysML job within the dependency rule (S6); the others are the libraries' calls wrapped in the token and refusal contract.

```yaml
decision: PD-6
status: proposed
core_runtime_deps_added: []
thin_code_lines: 830
extra_lines: 290
serves: [P-3, 7.3-row-10, 7.3-row-11, WP13-D4]
```
