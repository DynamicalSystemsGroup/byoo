# PD-6: The world's adapters, and the contract for a read that starts nothing

Written 27 Dec 2026. From sprint S6 (`notes/mission-2/physical/sprints/S6-adapters.md`).

## Call

**Where.** Four adapters in the `byoo` distribution as `byoo.adapters.{rdf,sqlite,sysml,mongo}`, each a `Plant` subclass (`record`, `put`, `held`) behind `binding.Sensor` and `binding.Actuator`, imported lazily. One extra only: `byoo[mongo]`.

| Adapter | Import or write | Library, range, licence | Lives in | Lines (est.) |
|---|---|---|---|---|
| RDF | import | `rdflib>=7.6,<8` (7.6.0, 13 Feb 2026, BSD-3-Clause); already core; remote graphs through rdflib's own `SPARQLStore` (urllib, no new dependency) | `byoo.adapters.rdf`; becomes extra `rdf` if S-rdflib moves rdflib out of the core | 170 |
| SQLite | import (stdlib) | `sqlite3`, Python 3.12 (build 3.40.1 here; `PRAGMA data_version` since 3.7.x) | `byoo.adapters.sqlite` | 150 |
| SysML v2 | write | stdlib `urllib.request` and `json`; OMG Systems Modeling API 1.0 (adopted 30 Jun 2025); no client library | `byoo.adapters.sysml` | 260 |
| MongoDB | import | `pymongo>=4.20,<5` (4.20.3, 10 Dec 2026, Apache-2.0; requires `dnspython>=2.7,<3`, ISC); extra `byoo[mongo]` | `byoo.adapters.mongo` | 120 |

Contract and shared helpers (the read-purity declaration, the token rule, the conformance suite's base): 80 lines in `byoo.adapters`. Total about 780; tests are separate.

**The token and outside-change signal per adapter** (token per record, store-level signal only a precheck; where a signal is unavailable the adapter answers "cannot say, re-read"):

- RDF: token is a SHA-256 of the subject's canonical concise bounded description (canonical N-Triples, blank nodes by `rdflib.compare`); precheck is file digest or the graph's remote ETag where the endpoint gives one. Write: read digest, compare, replace whole file (temp plus `os.replace`) or SPARQL update; scope: one document.
- SysML v2: signal is the branch's `head` commit id (OMG API `GET /projects/{p}/branches/{b}`); a read is pinned to that commit (`GET .../commits/{c}/elements`, immutable); token per element is a SHA-256 of its canonical JSON payload, so element-wise change is a compare of two commits' element sets by `@id`. Write: one `POST .../commits` with `previousCommit` = the observed head; where Flexo is the store, `If-Match` with the branch etag, so a 412 is the refusal. Where no precondition exists the adapter re-reads the head immediately before the post (a check, not a guard: the race is declared in the write's scope). Credentials are the caller's, passed in; byoo stores none.
- SQLite: precheck `PRAGMA data_version` on the sensor's own read-only connection; token is the declared version column, else a digest of the row; reports come from a change-log table only where the system owner has one (byoo adds no trigger to a system it does not own, F-I3). Write: `UPDATE ... WHERE key=? AND ver=?`; `rowcount 0` is the stale refusal; scope: one database file, local host only.
- MongoDB: token is a declared `version` field, else a digest of the canonical document; precheck is a change stream where a replica set exists, else "cannot say, re-read". Write: `update_one` with the version filter, `matched_count 0` is the refusal; scope: one document.

## The contract for a read that starts nothing (P-3)

A sensor's `read` and `news`-free `sense` MUST be pure with respect to the world and to byoo: it issues only operations the store defines as reads (SQL `SELECT` and `PRAGMA data_version` on a connection opened `mode=ro`; HTTP `GET`; MongoDB `find` under a read-only role; a graph parse), it starts no job, takes no lock held past the call, writes nothing, and keeps no memory that a later read could observe; so repeated reads with no outside change return the same value and the same token, and the token is derived from the store (row version, element digest at a pinned commit, content digest, etag) and never from a count of reads. The only memory a sensor may advance is the report memory (`seen`), advanced by `news` alone, which is called once per step by the step's own `observe`; a listing evaluation, in simulator or flight, calls `read`/`sense` only and never `news`, so no listing consumes a report (this requires `observe`'s fill to skip `news` for a listing's per-row read: a one-line logical-level change, proposed to D-8, not made here). A sensor whose value moves by itself and that cannot meet the idempotence rule declares itself `volatile`; the only such sensor in the kit is the clock, whose value is the source's instant and whose token is a read sequence number meaning nothing but order, so "reads are counted" is the clock's exception and no one else's: the clock's token takes no part in the stale test (as `Actuator._stale` already excludes it), in any hash, or in any comparison across reads, so each listing row's read advancing the count is harmless. Each adapter's contract suite checks it: read twice and compare records; compare the store's change signal (`data_version`, branch head, etag, collection digest) before and after a read; run a listing evaluation then the step and compare with the step alone.

## Why

Import where a stable library exists (rdflib, sqlite3, PyMongo); write where the alternatives are young (RS1: `flexo-sysml` one release, `sysml2kit` an Alpha by one author, both pulling pydantic or httpx) and the surface is about ten routes. One distribution keeps the first release to one version and one CI; the shape is a near tie with a separate package (score 415 against 410) and costs a rename to change. Making the idempotence a rule of the fitting, with the clock as the one declared exception, keeps listings free of side effects without a copy of a source that cannot be copied.

## Losing options

- Separate `byoo-adapters` distribution: close second; adds a version and release to coordinate before there is a first release.
- Write nothing, the class supplies its own: no real adapter would ever be tested; each user rewrites the same fitting.
- Reads-are-counted as the general rule: it would move every token on every listing row and so refuse the step's own landing as stale.
- SysML libraries `flexo-sysml` 0.2.0, `sysml2kit` 0.5.0, `mbse4u-sysmlv2-helpers` 0.1.5, and the Rust binding `sysmlv2` (not on PyPI): young, single-author or weighty (RS1 11, 12); `sysml-toolkit check --strict` remains an out-of-process oracle only.
- A SQLite update hook or session extension: not in the stdlib (RS2 5).

## What reopens it

- A second maintainer releases a stable Python client for the OMG API (or a Flexo client with a user base): re-score import against write.
- The first release needs adapters versioned apart from the core, or a third-party adapter wants to depend on adapters alone: move to the package shape.
- Flexo's OMG-to-Layer-1 mapping or stale `previousCommit` handling, read on a running service, contradicts the head-as-signal assumption.
- `mongod` runs in CI and PyMongo behaviour differs from the documentation read here.
- The rdflib sprint moves rdflib out of the core: RDF takes the extra `rdf`.

## Traces

- logical: world's boundary basic affordances 1 to 4 (boundaries.md section 3)
- logical: W-47, W-48, W-53 (observe, land, reports)
- logical: R-10 (rebind), mission R-6 (outside change, refused confirm, remote store), mission R-12
- handed-on: P-3
- handed-on: 7.3-row-11 (batching and caching)
- handed-on: 7.3-row-10 (the World handle, physical part)
- handed-on: WP13-D4 (SysML v2 tool)

## Dependency effect

Core runtime: none added (rdflib, pyshacl unchanged). Extras: `byoo[mongo]` = `pymongo>=4.20,<5` (plus `dnspython`). Test groups: MongoDB contract tests gated on `BYOO_MONGO_URI` (a real local `mongod`, not a mock; `mongomock` 4.3.0 last released Nov 2024 and not a faithful store); SysML contract tests against a local stub server in the stdlib, and a live Flexo run optional.

## Code estimate

About 780 lines in all (adapters 700, contract and helpers 80); none in the thin core beyond the 80. No import does the SysML job within the dependency rule, and the others are the libraries' own calls wrapped in the token and refusal contract.

```yaml
decision: PD-6
status: proposed
core_runtime_deps_added: []
thin_code_lines: 780
serves: [P-3, 7.3-row-11, 7.3-row-10, WP13-D4, R-10, W-47, W-48, W-53]
```
