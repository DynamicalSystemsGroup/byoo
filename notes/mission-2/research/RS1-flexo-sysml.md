# RS1: Flexo MMS and SysML v2 tooling

**Question (verbatim from the scope's table).** Flexo MMS and SysML v2 tooling: reading, writing and versioning a model
from Python; what an outside change looks like.

Read on 25 Dec 2026. Terms are Mission 2's (`MISSION-2.md`). "Authority" is the one system that holds a kind of fact (G3, R-6).

## Findings

Two interfaces to a SysML v2 model in Flexo must be kept apart: Flexo MMS's own Layer 1 HTTP API over RDF, and the OMG
Systems Modeling API (REST/JSON), which a separate Flexo microservice serves.

**Flexo MMS (Layer 1)**

1. Flexo MMS describes itself as "a version control system for model data", native RDF, not a drop-in for the older JSON-document MMS [1].
   Services: Layer 1 (the API), Auth and Store, over a quad store [1][2].
2. Layer 1 is plain HTTP with Turtle, SPARQL and Graph Store payloads. The shipped examples show: `PUT /orgs/{o}`, `PUT /orgs/{o}/repos/{r}`
   (Turtle with `dct:title`); `PUT .../branches/{b}/graph` loads a model; `GET .../branches/{b}/graph` reads it; `POST .../branches/{b}/query`
   (`application/sparql-query`) reads by SPARQL; `POST .../branches/{b}/update` (`application/sparql-update`) writes;
   `PUT .../branches/{b}` (`mms:ref <./master>`) branches; `PUT .../locks/{l}` (`mms:ref` a branch) makes a lock [3].
3. Versioning: every update through a branch becomes a commit holding a patch (a SPARQL update string stored as a literal, gzipped past a size
   threshold; patches over a maximum are refused) and a parent link; a branch points at its latest commit and a staging snapshot; a lock is an
   immutable named pointer to a commit, readable like a branch; diffs have their own query route [2][4][5].
4. Optimistic concurrency exists in the service: a branch carries an `mms:etag`; a request's `If-Match` precondition is checked in the same
   transaction as the update, and a failed one answers 412 (404 where no precondition was given); the response to a commit sets `ETag` to the
   transaction id and `Location` to the new commit [4][5]. So a stale-write guard is available at the HTTP level, and a client
   can hold the etag it last read. Which routes accept preconditions is a source-level finding (the Layer 1 sources; the hosted OpenAPI page
   returned no content when read, and its generated clients carry no body schemas, because no body uses JSON) [6].
5. Python access to Layer 1: no maintained Python client was found. Plain `requests`/`httpx` plus `rdflib` suffices, since the surface is
   about ten routes with text bodies. byoo's first mission already parses and checks RDF with rdflib and pyshacl in `packages/` [7].
6. Access control is the store's own (permissions per org, repo, branch and lock, from the Auth service); the examples include a second user
   refused on create and read [2][3]. A Layer 1 write therefore carries the caller's credential, not byoo's actor.

**SysML v2 API (OMG)**

7. The Systems Modeling API and Services 1.0 was formally adopted 30 June 2025 (edited March 2026) [8]. Its REST/JSON form has projects,
   commits, branches, tags and elements. Cookbook recipes show: `GET/POST /projects`; `GET/POST /projects/{p}/branches` (a branch has a `head`
   commit); `POST /projects/{p}/tags` (a tag names a `taggedCommit`); `GET /projects/{p}/commits/{c}/elements` reads a model as of one commit [9].
8. A write is a commit: `POST /projects/{p}/commits` with `change` a list of `DataVersion` entries, each `{payload, identity}`. A new element
   has a payload only; an update carries the payload and the element's `identity.@id`; a delete has `payload: null` and the identity; the payload also repeats `identifier`, equal to the element id.
   `previousCommit` names the parent; `?branchId=` commits onto a branch [9]. Commits are addressed by id and, by inference from the commit model (the Cookbook does not state immutability), immutable, so
   "the model as of commit c" is stable and a read is repeatable.
9. The specification text is a PDF; its PDF host answered 403 to this reader, so items 7 and 8 rest on the release repository's statement and the
   Cookbook's executable recipes, not on the specification text [8][9]. Merge and diff: the cookbook page names none; not settled here.

**Flexo's SysML v2 service and Python clients**

10. `Open-MBEE/flexo-mms-sysmlv2`, README on the `develop` branch (the default; `main`'s is a stub) (Apache-2.0, JVM, Gradle, JDK 21, last push 11 Nov 2026) serves the OMG API over Flexo. Optional validation of
    commits (off, warn, reject) and textual notation (via an OpenSysML gRPC service). Its README says validation serialises commits per branch
    within one instance and that writers that bypass the service, or other instances, are not covered [10]. How it maps projects, commits and
    branches onto Layer 1 is not described there.
11. Python clients on PyPI, read 25 Dec 2026 [11]:
    `flexo-sysml` 0.2.0 (5 May 2026, Apache-2.0, pydantic>=2.11, urllib3, python-dateutil; only release; project URL is the Flexo SysML service repository);
    `sysml2kit` 0.5.0 (18 Dec 2026, Apache-2.0, Alpha, Python>=3.11; httpx, pint, pydantic, typer; optional MCP and graph extras; one author);
    `mbse4u-sysmlv2-helpers` 0.1.5 (Apr 2026, Apache-2.0 by README only, `requests`; query helpers).
    `sysml_v2_api_client` (the SST's OpenAPI-generated client, API 1.0.0 draft) is not on PyPI, is LGPL/GPL, and its last commit is Oct 2021 [12].
12. A parsing and transformation toolkit, `Open-MBEE/sysml-toolkit` (Rust, Apache-2.0, last commit 20 Sep 2026 in the clone): text to and from
    interchange JSON, checks, `.kpar` archives, and "Flexo change record" `{payload, identity}` envelopes; Python binding `sysmlv2` built with
    maturin, abi3 wheels [13]. Its declared diagnostics policy: unresolved references are warnings, and a pipeline that gates a Flexo commit
    uses `check --strict` [13]; that oracle was not run here. The binding is not on PyPI under that name (held by an unrelated 0.0.1 placeholder, 3 Aug 2026); the toolkit documents a maturin source
    build [14][13]. This is a dependency-weight fact: a Rust toolchain and a wheel of our own.
13. The Pilot Implementation (Xtext/Eclipse, JVM; EPL) is the reference parser and the normative element-id behaviour; its Jupyter kernel
    talks to the API [15]. It is a tool, not a library for Python.

**What an outside change looks like (G3, R-6)**

14. In the OMG API an outside change is a new commit on the branch whose head moved: detect it by reading the branch's `head` and comparing
    with the commit byoo last observed; the content is the element set at the new head, and element-wise change comes from comparing the two
    commits' element lists by `@id` [9]. Nothing is overwritten by the store, since history is retained, so "never overwritten" is byoo's
    rule of declining to commit over a head it has not observed.
15. In Flexo Layer 1 the same signal is the branch `ETag` (and the commit chain); a write sent `If-Match` with the last observed etag fails with
    412 if anyone committed in between [4][5]. That is a native refused-write; it needs no lock held across the call.
16. Distinct from commits made by another tool: a change made through a path that bypasses the SysML service (item 10) is a Layer 1 commit
    that the OMG view may not validate; byoo observes the head either way.
17. A confirm that a store refuses (R-6): a failed `If-Match` (412), a rejected validation (`reject` level) and a permission refusal are all
    request-level, atomic failures; no partial commit is described in the sources read. So a deferred or staged write (hold the
    intent in byoo, retry after re-reading) fits; a compensating write would be a new commit, never an erasure, since commits are
    immutable [4][9]. The sources do not describe a multi-commit transaction.

## Where sources disagree or are thin

- Specification text unread (403); REST shapes come from the Cookbook, which tracks the pilot services of 2020 to 2021 and may lag the 1.0 text.
- Whether the Flexo SysML service maps one OMG commit to one Layer 1 commit, and whether the OMG `head` equals the Layer 1 branch etag, is not documented.
- The hosted Layer 1 OpenAPI gave no content; route-level precondition support is read from source (Nov 2025) and not exercised: no run was made.
- Maintenance: `flexo-sysml` has one release; `sysml2kit` (seven releases, six on one day in Aug 2026) is a single-author Alpha.
  Neither is a strong dependency; both are small enough to replace by a short client.
- The Cookbook says nothing on merging branches, diff, or on whether a stale `previousCommit` is refused.

## What byoo takes, what it leaves

**Takes:** the SysML v2 domain adapter can be a thin REST client of the OMG API (read: branch head and elements at a commit; write: one `Commit` of
`DataVersion` changes onto a branch), with the observed head as the outside-change signal and, where Flexo is the store, `If-Match` on the branch etag
as the refused-write. Immutable commits give repeatable reads and a clean record of "observed at commit c". The ~10 routes need only an HTTP client; reuse
`rdflib`/`pyshacl` for the Layer 1 RDF side. `sysml-toolkit`'s checks (`--strict`) are a candidate oracle for gating a commit, run out of process.
**Leaves:** a dependency on a young single-author client; the Rust binding as a core dependency (no PyPI wheel); the Eclipse/JVM pilot as a library;
any assumption that the OMG and Layer 1 views are one store; merge and diff semantics, unread. No choice of tool is made here.

## Feeds

- G3: outside change as a moved branch head or etag; one authority per fact (the model store) with byoo observing commit ids.
- R-6: outside-change detection per representation; refused confirm as 412 or validation rejection (deferred or staged; compensation is a new commit).
- R-2 and G1: no local store assumed; the adapter is a client of a remote HTTP store.
- D-2 domain-interface study: the interface needs `head()`, `read_at(ref)`, `write(changes, expected_head)` and a refusal reason.
- D-4 tool study for SysML v2: candidates are a short owned client, `flexo-sysml`, `sysml2kit`, with `sysml-toolkit` as an out-of-process checker.
- D-6 and G7: the SysML v2 representation example, and the DEER-style example spanning Flexo and git (prior art).

## Sources

1. https://flexo-mms-deployment-guide.readthedocs.io/en/latest/index.html (read 25 Dec 2026)
2. https://flexo-mms-deployment-guide.readthedocs.io/en/latest/flexo-mms-layer1-service/index.html (read 25 Dec 2026)
3. `/Users/z/Documents/GitHub/flexo-mms-deployment/docker-compose/Flexo MMS Local Example Bruno/` (`create org`, `create repo`, `load model`, `update master model`, `create branch`, `create lock`, `query model`, `user2 no permissions to read`), Open-MBEE/flexo-mms-deployment at 96a9d3e (2026-05-09)
4. `.../flexo-mms-deployment/submodules/flexo-mms-layer1-service/src/main/kotlin/org/openmbee/flexo/mms/Conditions.kt` and `EntityTags.kt`, Open-MBEE/flexo-mms-layer1-service submodule (commit dated 2025-11-07)
5. same submodule: `routes/sparql/ModelCommit.kt`, `routes/sparql/DiffQuery.kt`, `routes/gsp/`
6. https://github.com/Open-MBEE/flexo-mms-layer1-openapi (README, read 25 Dec 2026; the hosted page https://www.openmbee.org/flexo-mms-layer1-openapi/ returned no content)
7. `packages/byoo-registry/pyproject.toml`, `packages/ant-entry/pyproject.toml` (rdflib and pyshacl use), this repository
8. https://github.com/Systems-Modeling/SysML-v2-Release (README: API and Services 1.0, adopted 30 Jun 2025; https://www.omg.org/spec/SystemsModelingAPI/1.0 returned 403)
9. https://github.com/Systems-Modeling/SysML-v2-API-Cookbook, notebooks `Project_Commit_Branch_Tag_Recipe.ipynb` and `Element_Create_Update_Delete.ipynb` (raw, read 25 Dec 2026)
10. https://github.com/Open-MBEE/flexo-mms-sysmlv2 (README on the `develop` branch; commit date via the GitHub API, 2026-11-11)
11. https://pypi.org/pypi/flexo-sysml/json, https://pypi.org/pypi/sysml2kit/json, https://pypi.org/pypi/mbse4u-sysmlv2-helpers/json (read 25 Dec 2026)
12. https://github.com/Systems-Modeling/SysML-v2-API-Python-Client (README; last commit 2021-10-14 via the GitHub API)
13. `/Users/z/Documents/GitHub/sysml-toolkit` (Open-MBEE/sysml-toolkit at af839f0, 2026-09-20): `README.md`, `INTEROP.md`, `CLI.md`, `SDK.md`, `crates/sysmlv2-py/README.md`, `crates/sysmlv2-py/pyproject.toml`
14. https://pypi.org/pypi/sysmlv2/json (0.0.1 placeholder, 3 Aug 2026)
15. `/Users/z/Documents/GitHub/SysML-v2-Pilot-Implementation` (Systems-Modeling, 692170b71, 2026-09-08): `README.adoc`, `org.omg.sysml.interactive/src/org/omg/sysml/interactive/SysMLInteractive.java`
