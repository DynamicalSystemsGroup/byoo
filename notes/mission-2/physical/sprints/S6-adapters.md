# S6: How do the world's adapters reach RDF, SysML v2, SQLite and MongoDB, and what is a read that starts nothing?

Written 27 Dec 2026 (record time from `TZ=America/New_York date`). Terms are Mission 2's. "Adapter" is a sensor/actuator fitting of the world's boundary, a representation of the plant (`spec/logical/binding.py`: a `Plant` subclass replaces `record`, `put` and `held`, and nothing else).

## Question and why it is hard to undo

Which adapters does byoo ship, in what package shape, with which libraries; and what does the sensor fitting promise about a read, so that a listing, which reads per row, starts nothing? The adapter contract is hard to undo: every representation package, example and contract suite is written against it (and a read that is not pure would silently corrupt tokens, reports and the stale test). The package shape is cheap to change later (a module move); the contract and the library calls are not.

## Handed-on items closed

- `P-3`: the sensor fitting's contract for a read that starts nothing (boundaries.md sections 7 and 8, item 10). Closed by PD-6, "The contract".
- `7.3-row-11` (physical part): batching and caching of observe's reads. Closed: an adapter may batch reads inside one observe; no cache survives a step (a cached read would be a stale token). Recorded in PD-6.
- `WP13-D4` (SysML v2 tool, RS1 "Feeds" D-4): short owned client over the stdlib; the candidates `flexo-sysml`, `sysml2kit` are declined.
- `7.3-row-10`/W-47: the World is a handle; adapters own the handle's connection. Recorded in PD-6.
- Carried: P-1 and P-2 (staleness of clock guards and tolerance) are not this sprint's; PD-6 only fixes that the clock's token is outside the stale test.

## Research reused

- RS1 (`notes/mission-2/research/RS1-flexo-sysml.md`): findings 4, 5, 7, 8, 11 to 17 (OMG API routes, commit as write, branch head and Flexo etag as the outside-change signal, `If-Match` 412, no mature Python client). Not repeated.
- RS2 (`notes/mission-2/research/RS2-sqlite-mongodb.md`): findings 1 to 10 and 12 (stdlib SQLite, `data_version`, version column, trigger log; PyMongo, single-document filter, change streams; interface needs).
- `notes/mission-2/architecture/trade-studies/domain-interface.md`: D1 (narrow interface, one adapter per system, token per record) is inherited; not re-scored.
- Only re-checked live (27 Dec 2026): versions, licences, dates below.

## Candidates

All three carry the same four adapters' contract (PD-6); they differ in where the adapters live and who writes them.

| Id | Shape | Concretely |
|---|---|---|
| `one_package_extras` | One distribution, modules per backend, one extra where a library is needed | `byoo.adapters.{rdf,sqlite,sysml,mongo}` inside the `byoo` distribution; RDF uses the already-core `rdflib` (7.6.0, BSD-3-Clause, 13 Feb 2026, https://pypi.org/project/rdflib/); SQLite is `sqlite3` (stdlib); SysML v2 is an owned client over `urllib.request` (stdlib); MongoDB is `byoo[mongo]` = `pymongo>=4.20,<5` (4.20.3, Apache-2.0, 10 Dec 2026, https://pypi.org/project/pymongo/; requires `dnspython>=2.7,<3`, 2.9.2, ISC, 3 Nov 2026). Modules import their library lazily. About 650 lines. |
| `separate_dist` | A workspace package `byoo-adapters`, an extra per backend | As above but in `packages/byoo-adapters/` with its own `pyproject.toml`, version and release, extras `mongo`; precedent: `packages/byoo-surface`. Core carries only the contract. About 650 lines outside `src/byoo`, about 120 in it. |
| `write_nothing` | Byoo ships the contract and a conformance suite; each class supplies its own fittings | No adapter code. The examples write toy `Plant` subclasses. The user of SQLite, SysML or MongoDB writes their own. |

SysML v2 libraries considered inside `one_package_extras`/`separate_dist` (import or write), checked 27 Dec 2026 on PyPI: `flexo-sysml` 0.2.0 (5 May 2026, Apache-2.0, one release, urllib3 plus pydantic), `sysml2kit` 0.5.0 (18 Dec 2026, Apache-2.0, Alpha, httpx plus pint, pydantic, typer; single author), https://pypi.org/project/flexo-sysml/ and https://pypi.org/project/sysml2kit/. Both are younger than the "stable, user base beyond us" bar and their size is less than the client; write.

## Criteria

| Id | Criterion | Source | Weight |
|---|---|---|---|
| `core_thin` | Adapter code and dependencies kept out of the core's size and R-12 count | mission R-12, minimal-dependency rule | 25 |
| `new_backend` | A new representation is an adapter only: no edit to the core or another adapter | F-B3, F-C1, mission R-17; domain-interface D1 | 20 |
| `install` | A user of one backend installs only what it needs, in one step | minimal-dependency rule; floor | 15 |
| `conformance` | One contract suite per boundary and adapter runs against every adapter, a remote one included | R-10 (rebind), mission R-6, WP15 D-5 | 20 |
| `release` | Release and maintenance burden: versions to keep consistent, the road to a usable package | MISSION-2 aim (a usable package) | 20 |

## Scores

| | `one_package_extras` | `separate_dist` | `write_nothing` |
|---|---|---|---|
| `core_thin` | 3: about 650 lines sit in the distribution and count toward the limit, though far below it; zero runtime deps added | 5: core holds about 120 lines of contract; adapters outside | 5: nothing added |
| `new_backend` | 4: an adapter module and, if needed, an extra; the core is not edited, but the same release carries it | 5: a new package version or a new package; core untouched | 3: possible, but each class reinvents the fitting; nothing is reusable |
| `install` | 4: `pip install byoo[mongo]`; SQLite, RDF, SysML need nothing more | 3: two distributions to install and pin together | 2: the user writes and tests the fitting |
| `conformance` | 5: the suite and the adapters share a tree; every adapter is tested in CI | 5: same suite, in the workspace | 1: the suite would test only toy fittings; no real adapter is checked |
| `release` | 5: one version, one release, one CI | 2: two versions and compatibility ranges between them; before the first release this is overhead | 4: nothing to release, but the world has no fitting to try |

## Robustness

Computed with the snippet below (seed 1 for weights, seed 2 for cells; method of the domain-interface study: Dirichlet(1) weights, 20,000 draws; cells shifted by -1, 0, +1, clipped to 1..5).

```python
import random
w={"core_thin":25,"new_backend":20,"install":15,"conformance":20,"release":20}
c={"one_package_extras":{"core_thin":3,"new_backend":4,"install":4,"conformance":5,"release":5},
"separate_dist":{"core_thin":5,"new_backend":5,"install":3,"conformance":5,"release":2},
"write_nothing":{"core_thin":5,"new_backend":3,"install":2,"conformance":1,"release":4}}
tot=lambda w,s:sum(w[k]*s[k] for k in w)
for n,s in c.items(): print(n,tot(w,s),tot(w,s)/100)
print("winner",max(c,key=lambda n:tot(w,c[n])))
```

Output, pasted:

```
one_package_extras 415 4.15
separate_dist 410 4.1
write_nothing 315 3.15
winner one_package_extras
```

The lead is five points of 500: thin. Single-weight sweeps (others rescaled in proportion) flip the winner to `separate_dist` when: `core_thin` passes 27 (from 25); `new_backend` passes 24 (from 20); `install` falls below 10 (from 15); `release` falls below 18 (from 20). `conformance` never flips it. Random weights (20,000 draws): `one_package_extras` 58.3%, `separate_dist` 40.4%, `write_nothing` 1.3%. Cells shifted by one point: 64.4%, 35.2%, 0.4%. One cell does it: `separate_dist` `release` from 2 to 3 gives 430 against 415. So the choice between the first two is a coin the shape does not decide; `write_nothing` is out under any weights tried (1.3% of draws at best).

Why the call is still cheap to make: the shapes differ by a directory and a `pyproject.toml`; the contract (PD-6) and the module boundaries are identical, so moving `byoo.adapters` into a workspace package later is a rename plus a version range. Which is why PD-6 takes the lighter shape now and names the reopening condition.

## Recommendation

`one_package_extras`: write the four adapters as modules of `byoo.adapters`, one extra (`mongo`), lazy imports, no change to the core's two runtime dependencies. Write the SysML v2 client over the stdlib; import `rdflib` (core today), `sqlite3` and PyMongo. The P-3 contract is PD-6's. Flags: (1) the shape is a near tie and the weights are the author's; (2) the RDF adapter's home follows the sprint on whether `rdflib` stays in the core (if it leaves, it becomes the extra `rdf`); (3) MongoDB behaviour is read from documentation, unrun (no `mongod` here, RS2 "thin"); (4) Flexo's mapping of OMG commits to Layer 1 commits and whether a stale `previousCommit` is refused are unread (RS1 "thin").

```yaml
sprint: S6
weights: {core_thin: 25, new_backend: 20, install: 15, conformance: 20, release: 20}
candidates:
  one_package_extras: {core_thin: 3, new_backend: 4, install: 4, conformance: 5, release: 5}
  separate_dist: {core_thin: 5, new_backend: 5, install: 3, conformance: 5, release: 2}
  write_nothing: {core_thin: 5, new_backend: 3, install: 2, conformance: 1, release: 4}
winner: one_package_extras
```
