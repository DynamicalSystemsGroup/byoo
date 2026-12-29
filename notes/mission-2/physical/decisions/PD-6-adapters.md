# PD-6: The world's adapters: the `byoo.adapters` module, the clients, and the contract for a read that starts nothing

Written 27 Dec 2026; revised the same day after a fresh review. From sprint S6 (`notes/mission-2/physical/sprints/S6-adapters.md`).

## Call

**Where (a default, S6).** Modules `byoo.adapters.{rdf,sqlite,sysml,mongo}` in the one `byoo` distribution, imported lazily; extras `byoo[rdf]` (rdflib and pyshacl, per the PM's ruling R-C; the RDF adapter and the RDF representation live under it) and `byoo[mongo]`. SQLite and SysML v2 need no extra. Each adapter is a concrete hookup outside the base: it fills the sensor and actuator slots of the one `bind` and is bound like any other filling.

| Adapter | Import or write | Library, range, licence | Lines (est.) |
|---|---|---|---|
| RDF | import | `rdflib>=7.6,<8` (7.6.0, 13 Feb 2026, BSD-3-Clause), in `byoo[rdf]`. That extra also pulls `pyshacl` (about 10.8 MB, a figure from the first review's reading of PyPI, not verified here), which the adapter does not need; the conformance runner does | 170 |
| SQLite | import (stdlib) | `sqlite3`; `PRAGMA data_version` exists since SQLite 3.8.8; Python 3.12 builds on this machine linked 3.40.1 and 3.50.4 (the interpreters differ; neither is below 3.8.8) | 100 (the 50-line shared helper `byoo/stores/_sqlite.py` serves both SQLite hookups and is counted once, in PD-5) |
| SysML v2 | write (S6 sub-study) | stdlib `urllib.request`, `json`; OMG Systems Modeling API 1.0, read as the services repository's OpenAPI (https://raw.githubusercontent.com/Systems-Modeling/SysML-v2-API-Services/master/public/docs/openapi.json); the specification page answered 403, so the adoption date of 30 Jun 2025 is RS1's and unverified here | 400 |
| MongoDB | import | `pymongo>=4.20,<5` (4.20.3, 10 Dec 2026, Apache-2.0) with `dnspython>=2.7,<3` (ISC), in `byoo[mongo]` | 120 |

Declined: `flexo-sysml` 0.2.0, `sysml2kit` 0.5.0, `mbse4u-sysmlv2-helpers` 0.1.5, the Python reference client `Systems-Modeling/SysML-v2-API-Python-Client` (last commit Oct 2021), and the Rust `sysml-toolkit` binding (the name `sysmlv2` on PyPI is an unrelated 0.0.1 placeholder; RS1 11, 12). `sysml-toolkit check --strict` stays an out-of-process oracle only.

**The SQLite adapter and PD-5's store share one helper.** PD-5's held-state and job store (read-write, owned by byoo) and this world adapter both need what PD-5 records as the helper's contract: owner-only file mode (0600), WAL, `synchronous=FULL`, a busy timeout, the conditional write, a `mode=ro` open and the `data_version` read. The helper is `byoo/stores/_sqlite.py` (50 lines, shared by the two SQLite hookups, PD-5's store and this adapter, counted once, in PD-5; PD-6 refers to it and does not recount). The world adapter holds two connections: a reader (`mode=ro`, the only one `record`, `records` and `changed` use) and a writer (read-write, used by `put` alone, issuing the conditional `UPDATE ... WHERE key=? AND ver=?`); so it is read-only on the read path, not as a whole. They stay two classes because their ownership differs: PD-5's tables are byoo's schema; the world adapter's tables belong to the owner of the system of record, and byoo adds no column, trigger or log table to them (F-I3).

### The `byoo.adapters` module

A subclass of the `EmulatedWorld` was the first draft and is withdrawn: `EmulatedWorld.put(key, value)` takes no expected token and returns nothing, and the kit's `Actuator.actuate` stale-tests, then calls `world.write` (`tests/support/world.py`: the emulated world is test support, a tool of the tests and the examples and not a component of byoo). An adapter is not an emulated world: it is a filling of the sensor and actuator slots, bound by the one `bind` like any other.

**Real today** (in `spec/`): `bind(decl, sensors, actuators, custodian, *, oracle_calls=None, afforded=None)` (`spec/logical/binding.py`), which checks no filling's type or origin; a sensor offers `claims`, `name`, `news(n)`, `sense(key, n)` and `reports`, and may offer `apart()`; an actuator offers `actuate(i)` and may offer `clocks`; `bind` builds `observation`'s filling over the sensors (key selection through `decl.records`, each sensor's claims, `Report`s from `news`), sets `clocks` on a copy of an actuator that has the attribute, and gives `observation` an `apart` when every sensor offers one, which `listing._reading` honours through `getattr` (a filling without one is read as given); and the types `Read`, `MoveResult`, `Permissible`.

**Proposed here** (new code, `byoo.adapters`, beside `binding.py`, no edit to it):

```
record(key) -> (value, token) | None
records(keys) -> {key: (value, token)}                # optional batch inside one observation (7.3-row-11); no cache across resolutions
held() -> keys
changed(cursor) -> (keys, new_cursor) | CannotSay     # the outside-change signal; "cannot say, re-read" is an answer
put(key, value, expected_token) -> Written(token) | Refused(current_token)   # Unreachable raised
volatile: bool = False                                # proposed; no such attribute exists in clock.py today
reports: str | None                                   # the E_D kind a changed reading is reported as (as Sensor.reports)
```

An adapter is bound by the one `bind` as a sensor and an actuator from the `byoo.adapters` module (the names of their constructors are phase 4's); there is no separate flight assembly, because `bind` already supplies `observation`'s body, the clock exclusion and the listing's copy. What remains the adapter's, beyond the contract (which is why the estimate is 330 lines and not 230):

- the sensor's `claims` and `name`, and a map from each declared variable to its store key (`Sensor.reads`' role in the kit);
- the sensor's `sense(key, n)`, from `record` or `records`, and its `news(n)`, the keys `changed` says moved since the sensor last looked, with `reports` the kind a change is reported as (`bind`'s `observation` builds the `Report`s from them);
- the actuator's `actuate(i)`: the stale test by token against `record`, then `put` with the expected token, `Refused` giving the move result `stale` and `Unreachable` giving `cannot_be_determined`; and a `world` state, which the kit's `Actuator.actuate` returns from `world.snapshot()` and `listing.py` reads as `state["world"]` (a real store has no snapshot: the state is the records the resolution read, with their tokens);
- the clock exclusion from that stale test: `bind` sets `clocks` on a copy of an actuator that has the attribute, from the claims of the `ClockSensor` objects, so the adapter's actuator offers `clocks` and its stale test leaves those variables out (an actuator without the attribute owns its stale test and is not touched);
- the sensor's optional `apart()`, an independent copy with its own cursor and report memory: the kit's `Sensor.apart` copies the kit's sensor and nothing else, so an adapter's sensor offers its own. `bind`'s `observation` offers an `apart` only when every sensor does, so one adapter sensor with none leaves the listing reading the filling as given.

What `bind` supplies and the adapter does not: `observation`'s filling (key selection through `decl.records(...)`, each sensor's claims and the refusals for two claims of one variable) and the clock sensor's entry, since a `ClockSensor` is one more sensor in the collection `bind` is given (PD-10's actuate re-read of clock-reading guards goes through it).

The estimate of 330 is not revisited in WP19: the reckoning counts it as stated.

Keeping an adapter's `actuate` consistent with the kit's `Actuator.actuate` is checked by running the same actuate contract tests against both.

**The token and outside-change signal per adapter:**

- RDF: token is a SHA-256 of the subject's canonical concise bounded description (canonical N-Triples, blank nodes by `rdflib.compare`); `changed` compares the document digest or the remote ETag where given, else "cannot say". Write: compare the whole-document digest (conservative: a change to another subject of the same document also refuses the write, which is safe and stricter than the per-subject token), then replace the whole file (temp plus `os.replace`) or SPARQL update; scope: one document, race between compare and replace declared.
- SysML v2: `changed` reads the branch `head` commit id (`GET /projects/{p}/branches/{b}`); a resolution's reads are pinned to that commit (`GET .../commits/{c}/elements`, immutable); an element's token is a SHA-256 of its canonical JSON payload, and element-wise change is a compare of two commits' element sets by `@id` or the server's `/commits/{compareCommitId}/diff` (the services repository's OpenAPI, `info.version` 1.0, has both `/diff` and `/changes`). Write (the corrected line for CT-AD-5: a client head check, then a post to the branch; a 409 or 412 is `Refused`; `If-Match` only for Flexo; never a `previousCommit` in the request): the OMG API as live carries no precondition on a write: `CommitRequest` has only `@type`, `alias`, `change`, `description` and `name` (`additionalProperties` false), `POST /projects/{id}/commits` takes only a `branchId`, and the response's `Commit.previousCommit` is an array of `Identified`. So the write is a post to the branch, and the refusal is the client's own head check immediately before the post, a check and not a guard (the race is declared in the write's scope). Where the store is Flexo the adapter also sends `If-Match` with the branch etag and treats a 412 as `Refused`; that is RS1's source-level finding (RS1 4, 15), not exercised, and an optimisation only. A 409 is `Refused`; a 401 or 403 is a refusal of authority; a 5xx or a network error is `Unreachable`. Credentials are the caller's, passed in; byoo stores none.
- SQLite: `changed` reads `PRAGMA data_version` on the adapter's own connection (it says only that something changed: the answer is "re-read", not keys; RS2 4); token is the declared version column else a digest of the row; reports only where the owner of the system of record keeps a change-log table. Write: `UPDATE ... WHERE key=? AND ver=?`, `rowcount 0` is `Refused`; scope: one database file, one host.
- MongoDB: token is a declared `version` field else a digest of the document as read; `changed` opens a change stream where a replica set exists (the stream is a cursor, so state: it lives in `changed`'s cursor, never in a read) and otherwise answers "cannot say". Write: `update_one` with the version filter, `matched_count 0` is `Refused`; scope: one document.

## The contract for a read that starts nothing (P-3)

**The adapter contract, in one list.** Each clause is one sentence and has a contract case in `tests/physical`. "Today" means executable against the `EmulatedWorld` with its `Sensor` and `Actuator` (`tests/support/world.py`, test support); "byoo.adapters" means it needs the proposed module and an adapter's sensor and actuator, so it is planned until phase 5. Case ids CT-AD-1 to CT-AD-6 are test-design's; CT-AD-7 to CT-AD-12 are added here for the clauses it does not yet have.

| # | Clause | Case | Runs |
|---|---|---|---|
| 1 | A read issues only reads. | CT-AD-7 | byoo.adapters |
| 2 | A repeated read with no outside change returns the same value and token. | CT-AD-1 | today |
| 3 | A read moves no change signal (`data_version`, head, etag, document digest). | CT-AD-8 | byoo.adapters |
| 4 | The token is derived from the store and never from a count of reads. | CT-AD-1 | today |
| 5 | A read leaves the adapter's own memory (cursor, report memory) unchanged; `changed` alone advances it. | CT-AD-9 | byoo.adapters |
| 6 | A listing over an adapter's sensor consumes nothing: the sensor's `apart` copy has its own cursor and report memory, so a listing then a resolution equals the resolution alone, reports included. | CT-AD-10 | byoo.adapters (the kit sensors' `apart` today: CT-WO-2) |
| 7 | `volatile` exempts a sensor from clauses 2 and 4 only; a non-volatile sensor failing either fails. | CT-AD-11 | byoo.adapters |
| 8 | An outside change moves the token, and a write through a stale token is `Refused` and leaves the record. | CT-AD-2 | today (`EmulatedWorld.put` has no refusal, so only the token move; the refusal needs `byoo.adapters`) |
| 9 | "Cannot say, re-read" from `changed` is an accepted answer, and the resolution re-reads. | CT-AD-2 | byoo.adapters |
| 10 | An adapter's `actuate` returns the same move results as the kit's `Actuator.actuate` for the same permissible decisions (actuated, no write, stale, cannot_be_determined). | CT-AD-12 | byoo.adapters |
| 11 | Each backend's token, signal and refusal is as above (RDF, SQLite, SysML v2, MongoDB). | CT-AD-3, CT-AD-4, CT-AD-5, CT-AD-6 | planned (MongoDB gated on `BYOO_MONGO_URI`) |

Clauses 1 to 7 are the read contract, with their checks:

1. **It issues only reads.** SQLite: the reader opens `file:...?mode=ro` (on a WAL database this needs a writable directory or an existing `-shm` file, else the open fails: the adapter reports that as `Unreachable`, not as a write) and installs `sqlite3.set_authorizer`, which denies every action but SELECT, READ, FUNCTION and the `data_version` pragma. HTTP: the stub server records methods; assert every request in a read was a GET. MongoDB: a `pymongo.monitoring.CommandListener` records command names; assert only `find` and `getMore` appear and no write command; a read-only role is not relied on (a `mongod` without auth enforces none) and `dbHash` is never used (it takes locks). RDF: the file's mtime and digest are unchanged after the read, and the read succeeds on a file with read-only mode.
2. **It is repeatable.** Read twice with no outside change; the two `(value, token)` pairs are equal.
3. **It moves no change signal.** Compare before and after a read: SQLite `data_version`, SysML branch head and etag, MongoDB the documents, RDF the document digest; unchanged.
4. **The token comes from the store, never from a count of reads.** Read N times; the token is constant.
5. **It advances no memory of byoo's.** The adapter's attributes (cursor, report memory) are compared before and after a read; equal. `changed` alone advances the cursor and the report memory, once per resolution; a MongoDB change stream is a cursor and so state, held in `changed`'s cursor, never in a read.
6. **A listing consumes nothing.** An adapter's sensor offers `apart()`, a copy with its own cursor and report memory; `bind`'s `observation` offers an `apart` over such copies, and `listing._reading` already reads through it (above), so a row's read advances the copies' memory and the original's stays. If any one sensor offers no `apart`, `observation` offers none and `listing._reading` reads the filling as given: a listing then advances that sensor's cursor, which this clause forbids, so an adapter whose sensor offers no `apart` fails this clause's case unless its reads consume nothing. Check: a listing evaluation followed by a resolution equals the resolution alone, reports included. An explicit listing-mode flag threaded through `listing._reading`, `binding.observation` and the adapter's sensor contract is the alternative and a proposed revision for D-8 (three touch points; not a one-line change).
7. **`volatile` is the exemption from clauses 2 and 4, and nothing else.** A sensor whose value moves by itself sets `volatile = True`; it is exempt from the repeatability and token-from-store clauses and from no other (it still issues only reads, moves no signal, advances no memory except its read count). The contract suite checks that a volatile sensor passes clauses 1, 3 and 5, fails 2 and 4 by design, and that a non-volatile sensor failing 2 or 4 is a failure. The kit's only volatile sensor is the clock; `ClockSensor` has no such attribute today (`spec/logical/clock.py`), so adding it is a proposed revision for D-8, and the contract suite reads it with `getattr(s, "volatile", False)`. The clock's token is a read sequence number meaning only order; it takes no part in the stale test (`bind` sets `clocks` from the claims of the `ClockSensor` objects, and an adapter's `actuate` applies it, as above), in any hash or in any comparison across reads. `ClockSensor.news` returns an empty list (`clock.py`), so the clock reports nothing.

Reconciling test CT-WO-2 (test-design.md: a listing "leaves ... a clock sensor's token where they were") with each listing row's read advancing the clock's count: the listing reads through the `apart` copy, so the originals' count stays where it was and the copy's advances; both statements are true only of their own objects. `ClockSensor.apart` is a copy with its own count over the shared source, so CT-WO-2's clock clause holds whenever every sensor offers a copy. If one adapter's sensor offers none, `observation` offers none and the listing reads the filling as given: the one clock sensor's count then advances on each listing row, which is harmless as above, because no comparison depends on the count.

Costs and limits: `changed` for SQLite says only "re-read", so a resolution re-reads the keys its declarations name (not a full scan: the adapter reads those keys, where the kit's `Sensor.news` scans `world.held()` and every record on each call); a MongoDB or SysML store that cannot give a change signal answers "cannot say" and the resolution re-reads.

## Why

Import where a stable library exists; write where the alternatives are young and the surface about ten routes (S6 sub-study: 355 against 220 and 200). A new module, `byoo.adapters`, beside `binding.py`, because an `EmulatedWorld` cannot carry a refusal and is test support, not a component of byoo; an adapter fills the slots of the one `bind`. The read contract is a list of clauses with a check each, because a prose promise is untested.

## Losing options

- The shape as a separate `byoo-adapters` package, or each adapter beside its representation package: a reversible default, not lost on merit (S6, "Default: the shape").
- Each game supplies its own fittings and byoo ships only the contract: contradicts mission R-6 and OD-2 (a remote store passes the same suite), and no real adapter would be tested.
- Adapters as `EmulatedWorld` subclasses: cannot return a refusal; and the emulated world is test support.
- Reads-are-counted as the general rule: refuses every resolution's own actuation as stale.
- `flexo-sysml`, `sysml2kit`, the Python reference client, the Rust binding: S6.
- A SQLite update hook or session extension: not in the stdlib (RS2 5).

## What reopens it

- A stable, maintained Python client for the OMG API, or for Flexo, with users beyond its author: re-score import against write.
- A third party wanting adapters without the core, or a release needing adapters versioned apart: move to the package shape.
- A run of Flexo showing the OMG-to-Layer-1 mapping, `If-Match` support or the head signal differs from RS1's reading, or the adopted 1.0 API's `previousCommit` field differing from the Cookbook's.
- A `mongod` in CI showing PyMongo behaving otherwise than the documentation read.
- A chief-engineer preference for an explicit listing-mode flag over the `apart` attribute.

## Traces

- logical: LB12 (the domain contract, which the five adapters realise)
- logical: boundaries.md section 3, the world's basic affordances 1 to 4
- logical: W-53 (reports), W-47 and W-48 (the World handle)
- logical: mission R-6 (outside change, refused confirm, remote store) and mission R-10 (rebind)
- handed-on: P-3
- handed-on: 7.3-row-10
- handed-on: 7.3-row-11
- handed-on: WP13-D4

## Dependency effect

Core runtime: none added (the two core dependencies move to `byoo[rdf]` under PD-8, not here). Extras: `byoo[mongo]` = `pymongo>=4.20,<5` (plus `dnspython`); `byoo[rdf]` as above. Test groups: the SQLite, RDF and SysML contract tests run in the default suite (SQLite on a temporary file, SysML against a stdlib `http.server` stub, RDF on temporary files). The MongoDB contract tests need a real `mongod` (not `mongomock`, last released Nov 2024 and not a faithful store): they are gated on `BYOO_MONGO_URI` and skipped by default; running them in CI needs a `mongo` service container, which is a work item this record does not carry (WP15 does not edit CI), so until that lands MongoDB behaviour is documented, unrun. Any live Flexo run is likewise outside the default suite.

## Disposition: the parameterised listing form

Boundaries.md section 7, row 9, says the parameterised listing form (row 3's physical refinement, with WP14d-U33's `unevaluated` field on a row) is physical level. It is not an adapter matter: a row evaluated for named parameters reads the same keys through the same adapters under clause 6, so no adapter or contract clause changes. The wire field `unevaluated` belongs to the data standard (PD-2, the listing row's encoding). The evaluation of a write whose values come from parameters is a logical and phase-4 item (the stage's write scope read), and is carried forward as such, not closed by PD-6.

## Code estimate

Basis (R-O): estimated code lines, not raw newlines (raw is about 1.2 times, per the earlier measure). About 1,120 code lines in all, by module: the adapter contract and the adapters' sensor and actuator fillings 330 (no library; not revisited in WP19: the reckoning counts it as stated), RDF 170, SQLite world adapter 100, SysML v2 client 400, MongoDB 120. By where they sit, as the yaml below gives them: 330 are the core's own (`thin_code_lines`), the SQLite and SysML v2 adapters are hookups outside the base, 100 + 400 = 500 (`hookup_lines`), and the RDF and MongoDB adapters are in pip extras, 170 + 120 = 290 (`extra_lines`). The shared SQLite helper serves both SQLite hookups and is counted once, in PD-5. The cross-record total is D-8's.

Two readings against the base's 15,029 lines (mission limit 14,998 at M3), this record's additions alone, in estimated code lines:

| Reading | Counted from this record | Total at the base |
|---|---|---|
| Extras counted (today's script counts every `.py` under `src/byoo`) | about 1,120 (core 330, hookups 500, extras 290) | about 16,150 |
| Extras excluded (a count-script rule, a proposed revision for D-8, the chief engineer's call; not assumed): the `rdf` (170) and `mongo` (120) modules do not count | about 830 (core 330, hookups 500) | about 15,860 |

SQLite and SysML v2 need no pip extra (they are hookups outside the base, not parts of the core's own, but their modules sit under `src/byoo`, which the count script counts), so they count under both. Either way phase 4 must net down by more than the cap's gap, and this record does not resolve it. No import does the SysML job within the dependency rule (S6); the others are the libraries' calls wrapped in the token and refusal contract.

```yaml
decision: PD-6
status: proposed
core_runtime_deps_added: []
thin_code_lines: 330
hookup_lines: 500
extra_lines: 290
serves: [LB12, P-3, 7.3-row-10, 7.3-row-11, WP13-D4]
```
