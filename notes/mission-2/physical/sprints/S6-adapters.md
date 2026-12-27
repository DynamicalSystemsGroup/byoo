# S6: Import or write the SysML v2 client, and what is the adapter surface and a read that starts nothing?

Written 27 Dec 2026 (record times from `TZ=America/New_York date`); revised the same day after a fresh review. Terms are Mission 2's. An "adapter" is a fitting of the world's boundary: it reaches a system of record, and byoo's `observe` and `land` fillings read and write through it.

## Question and why it is hard to undo

Three things are hard to undo, and the sprint scores only the first: (1) whether byoo imports a young SysML v2 client or writes one (RS1 finding 11), because the commit, refusal and pinned-read behaviour is built on it; (2) the adapter surface and its token and refusal contract, because every adapter, example and contract suite is written to it; (3) the sensor fitting's promise about a read, because a listing reads per row. (2) and (3) are specified in PD-6 (they are a contract, not a choice among products); (1) is the scored choice below.

The package shape is cheap to undo, so it closes as a default (next section), not as a scored choice.

**Default: the shape.** Adapters live as modules `byoo.adapters.{rdf,sqlite,sysml,mongo}` in the one `byoo` distribution, each backend's library behind an extra (`byoo[rdf]`, `byoo[mongo]`; per ruling R-C of the PM, rdflib and pyshacl go to `byoo[rdf]`), imported lazily. The alternatives were a separate `byoo-adapters` workspace package (precedent: `packages/byoo-surface`), or each adapter beside its representation or domain package. They differ by a directory and a `pyproject.toml`; the surface and the module boundaries are identical, so moving a module is a rename plus a version range. One distribution means one version and one CI before the first release. The shape is not neutral for the R-12 count, however: `scripts/count_core.py` counts every `.py` under `src/byoo`, so under this default the adapter modules COUNT (about 1,120 code lines, about 1,350 raw; PD-6 shows both totals); a separate workspace package would sit outside the count, and so would a count-script rule excluding extras, which is a proposed revision for D-8 and the chief engineer's call (ruling R-K), not assumed here. The shared SQLite helper (`byoo/stores/_sqlite.py`, 50 lines) lives in the core and is imported by PD-5's store and the adapter. So what is cheap to undo is the file move, not its accounting. Reopens if a third party wants adapters without the core, or the release needs them versioned apart. The shape was first scored as a near tie (415 to 410); that score is dropped because it was a reversible choice scored as if hard to undo.

## Handed-on items closed

- `P-3`: the sensor fitting's contract for a read that starts nothing (boundaries.md section 7, "Listed for the physical level"; section 8 item 10): PD-6, "The contract for a read that starts nothing".
- `7.3-row-11` (physical part: batching and caching of observe's reads): sensor side here (an optional `records(keys)` batch inside one observe; no cache across steps); the held-state side is PD-5's (S5 notes).
- `7.3-row-10` (the World handle, physical part): the handle is the adapter set held by the flight fillings; only `observe` and `land` dereference it.
- `WP13-D4` (SysML v2 tool): the scored sub-study below.
- Carried, not closed: `P-1`, `P-2` (clock-guard and tolerance staleness): PD-6 only fixes that the clock's token is outside the stale test.

## Research reused

- RS1 (`notes/mission-2/research/RS1-flexo-sysml.md`): findings 4, 5, 7, 8, 10 to 17 and "Thin" (OMG API routes; commit as write; branch head and Flexo etag as signals; `If-Match` 412 as source-level finding, not exercised; no mature Python client). Not repeated.
- RS2 (`notes/mission-2/research/RS2-sqlite-mongodb.md`): findings 1 to 10, 12 and "thin" (stdlib SQLite, `data_version`, version column, trigger log; PyMongo, single-document filter, change streams; interface needs). Not repeated.
- `notes/mission-2/architecture/trade-studies/domain-interface.md`: D1 (one narrow interface, a token per record) is inherited and not re-scored.
- Live re-check, 27 Dec 2026, PyPI JSON: `flexo-sysml` 0.2.0 (5 May 2026, Apache-2.0, one release, https://pypi.org/project/flexo-sysml/); `sysml2kit` 0.5.0 (18 Dec 2026, Apache-2.0, Alpha; seven releases, six on 21 Aug 2026 and one on 18 Dec; https://pypi.org/project/sysml2kit/); `pymongo` 4.20.3 (10 Dec 2026, Apache-2.0, requires `dnspython>=2.7,<3`, https://pypi.org/project/pymongo/); `dnspython` 2.9.2 (3 Nov 2026, ISC); `rdflib` 7.6.0 (13 Feb 2026, BSD-3-Clause, https://pypi.org/project/rdflib/). The specification text (https://www.omg.org/spec/SystemsModelingAPI/1.0 answered 403; the PDF in `Systems-Modeling/SysML-v2-Release/doc/` was not read) is unread, so the adoption date of 30 Jun 2025 (RS1, from the release repository's statement) is unverified here. What is read, and settles the write path, is the services repository's OpenAPI, `info.version` 1.0 (https://raw.githubusercontent.com/Systems-Modeling/SysML-v2-API-Services/master/public/docs/openapi.json, fetched 27 Dec 2026): `CommitRequest` has only `@type`, `alias`, `change`, `description` and `name`, with `additionalProperties` false, so a write carries no precondition; `POST /projects/{id}/commits` takes only a `branchId` parameter; the response `Commit.previousCommit` is an array of `Identified`; and `/projects/{id}/commits/{compareCommitId}/diff` and `/commits/{id}/changes` exist, so an element diff may be computed server-side. The write path is therefore: post to the branch; the refusal is the client's own head check with a declared race; Flexo's `If-Match` where it works (RS1 4, 15, source-level, unexercised). The Python reference client `Systems-Modeling/SysML-v2-API-Python-Client` (last commit 14 Oct 2021, LGPL/GPL, not on PyPI) is declined (RS1 11).

## Candidates

The SysML v2 adapter's client. The written client needs no extra; the two imports would each need one (`byoo[sysml]`), which exists only for them and is not created if the client is written.

| Id | Concretely |
|---|---|
| `import_flexo_sysml` | `flexo-sysml` 0.2.0, an OpenAPI-generated client: dependencies `pydantic>=2.11`, `urllib3`, `python-dateutil`, `typing-extensions`. Wrapped by about 200 lines of byoo code (token by element digest, head pinning, refusal mapping). |
| `import_sysml2kit` | `sysml2kit` 0.5.0: `httpx`, `pint`, `pydantic`, `typer`; one author, Alpha. Wrapped by about 250 lines. |
| `write_urllib_client` | An owned client over the stdlib `urllib.request` and `json`: pagination, bearer or header credential given by the caller, 4xx and 5xx mapping (409 and 412 are refusals, 401 and 403 are refusals of authority, 5xx and network are "unreachable"), element diff by `@id`, canonical-JSON hashing, commit payloads. About 350 to 400 lines (the first estimate, 260, was low). The element diff is client-side by `@id` or the server's `/diff` (below). |

## Criteria

| Id | Criterion | Source | Weight |
|---|---|---|---|
| `size` | Lines byoo writes (fewer is better) | mission R-12, thin code | 15 |
| `deps` | Dependencies added (none best) | mission R-12, minimal-dependency rule | 25 |
| `fit` | Fit to the adapter contract: a refusal that names the current token, a read pinned to one commit, a head check or `If-Match` on the write | R-6; PD-6 contract | 30 |
| `maintenance` | Stability and maintenance: releases, users beyond us | AGENTS.md ("each import must be stable") | 20 |
| `testability` | Contract-testable against a local stub in CI, no network | WP15 D-5, R-8 | 10 |

## Scores

The clients' source was not read beyond their PyPI metadata and RS1; the `fit` cells for the two imports are therefore the lower of what is known, and they would rise if a read showed `If-Match` and pinned reads exposed (they are generated clients with no body schemas, RS1 4, 11).

| | `import_flexo_sysml` | `import_sysml2kit` | `write_urllib_client` |
|---|---|---|---|
| `size` | 4: wrapper about 200 lines | 3: wrapper about 250 lines | 2: about 400 lines |
| `deps` | 2: four packages, pydantic 2.11 or later | 1: four packages including `typer` and `pint`, which the adapter does not use | 5: stdlib only |
| `fit` | 2: generated client with no body schemas (RS1 4); headers and precondition control not shown | 2: Alpha; element and commit models, no stated refusal or pin | 3: it controls headers, pinned reads and the head check, but the API offers no write precondition (`CommitRequest` carries none), so the refusal is check-then-act with a declared race, whatever the client |
| `maintenance` | 1: one release, 5 May 2026 | 2: seven releases (six on 21 Aug 2026, one on 18 Dec), one author, Alpha | 3: ours; about ten routes; the spec is the moving part |
| `testability` | 3: a stub server works, the client's models fight it | 3: the same | 5: a stdlib `http.server` stub, no dependency |

## Robustness

The snippet (seed 1 weights, seed 2 cells, the domain-interface method: Dirichlet(1) weights, cells shifted by -1, 0 or +1, clipped to 1..5, 20,000 draws each):

```python
w = {"size": 15, "deps": 25, "fit": 30, "maintenance": 20, "testability": 10}
c = {
    "import_flexo_sysml": {"size": 4, "deps": 2, "fit": 2, "maintenance": 1, "testability": 3},
    "import_sysml2kit": {"size": 3, "deps": 1, "fit": 2, "maintenance": 2, "testability": 3},
    "write_urllib_client": {"size": 2, "deps": 5, "fit": 3, "maintenance": 3, "testability": 5},
}
tot = lambda w, s: sum(w[k] * s[k] for k in w)
for n, s in c.items():
    print(n, tot(w, s), tot(w, s) / 100)
print("winner", max(c, key=lambda n: tot(w, c[n])))
```

Real output of the full script (`/private/tmp/claude-501/s/347766081206/scratchpad/s6b.py`, which also holds the sweeps; the snippet above prints the first four lines):

```
import_flexo_sysml 220 2.2
import_sysml2kit 200 2.0
write_urllib_client 355 3.55
winner write_urllib_client
size first weight at which the winner changes: 49.3
deps first weight at which the winner changes: None
fit first weight at which the winner changes: None
maintenance first weight at which the winner changes: None
testability first weight at which the winner changes: None
random weights {'import_flexo_sysml': 7.0, 'import_sysml2kit': 0.0, 'write_urllib_client': 93.0}
cells +-1 {'import_flexo_sysml': 0.9, 'import_sysml2kit': 0.2, 'write_urllib_client': 98.9}
```

Only the `size` weight, raised from 15 to 49.3 or more, hands the win to an import (`import_flexo_sysml`); no other single weight does. Random weights: the written client wins 93.0% of draws; cell shifts of one point: 98.9%. The lead is 135 points of 500. Caveat: the two imports' `fit` and `testability` cells rest on metadata, not on their code; raising both imports' `fit` to 4 gives 280 and 260 (computed) against 355, still a win for the written client.

## Recommendation

Write the SysML v2 client over the stdlib, about 400 lines; the contract (a refusal naming the current token by the client's own head check, pinned reads, `If-Match` where Flexo's Layer 1 supports it) is better held by code byoo owns than by a young single-author or one-release client; no client can make the OMG write conditional, since `CommitRequest` has no precondition. RDF, SQLite and MongoDB import their libraries (rdflib, `sqlite3`, PyMongo), as RS1 and RS2 found; their surface is PD-6's. Flags: the Flexo `If-Match` behaviour is a source-level reading (RS1 4), not run; the specification text is unread (the OpenAPI is read); MongoDB behaviour is documentation only; the MongoDB and live-Flexo contract tests need services CI does not yet run (PD-6 says which are skipped).

```yaml
sprint: S6
weights: {size: 15, deps: 25, fit: 30, maintenance: 20, testability: 10}
candidates:
  import_flexo_sysml: {size: 4, deps: 2, fit: 2, maintenance: 1, testability: 3}
  import_sysml2kit: {size: 3, deps: 1, fit: 2, maintenance: 2, testability: 3}
  write_urllib_client: {size: 2, deps: 5, fit: 3, maintenance: 3, testability: 5}
winner: write_urllib_client
```
