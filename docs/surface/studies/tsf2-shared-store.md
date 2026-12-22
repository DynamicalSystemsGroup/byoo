# TS-F2: the shared store of the operating surface

Question: TS-F2
Script: tsf2_scoring.py
Decision: pending

Status: a study for the ACE (WP6f unit U0, deliverable D-1, requirement R-20). It recommends and records no decision. Prepared 2026-12-21 from `dev` at `aefb4d19`. Weights and scores are the analyst's proposals and are the ACE's to change. The form is WP2's (`docs/trade-studies/README.md`), and the scores, result and robustness blocks are written by `tsf2_scoring.py` through WP2's `tradelib.py`, imported unedited (WP6f default 2).

## Question and scope

**The question.** In what does a hosted byoo instance hold its state, so that several people and agents, each through their own client, can work on one instance (amendment 3, "Revision: hosted and collective")? The store holds the domain records X_D, the stage, the process records X_P and the trajectory of one instance, gives every writer the same state version, and lets the base's `STATE_CHANGED` refusal keep two writers apart. It is the scope's hardest physical choice and the slowest to undo (WP6f scope, risk 2).

**What it is scored against** (functional and logical level; the physical options appear only as alternatives):

1. IF-5's operations (`docs/architecture/logical.md`): read the state, read it with a status substituted, hold and judge a trial copy, replace the state whole or not at all, append to the trajectory with actor, role and time, read the trajectory, append a waiver or signature and never alter it, evaluate a check, resolve a name. The criteria PH-1 to PH-19 make these scorable; **PH-15 above all**: two writers from the same state are detectably refused, never silently overwritten.
2. **A state version shared by all writers** (the scope's candidate need 2). Today `byoo.step.state.state_version` is a hash of the stage and the records in memory.
3. The surface's functions that lean on the store: snapshot and return (F-8), versioned pairings and migrate (F-9), outside changes refused or detected (F-12), concurrent writers (F-4, R-10), hosted and local alike (F-14, R-18).
4. The chief engineer's D-6 call, option (iv-a) (`MISSION-decisions.md`, Sun 20 Dec 12:51): SCAT's pages stay canonical for X_D, and X_P is appended to a Turtle records store. ANT's X_D is deterministic Turtle.
5. The ACE's rulings (`WP6f-decisions.md`, 21:30): "disposable test environment" means no account and no charge, on the developer's machine or in the existing CI; every study says what its options would cost the chief engineer to operate hosted, without choosing a provider; the ACE decides this study's store at the decision gate.
6. The user-side bar, read and not fitted to the design (`docs/user-testing/criteria.md`): UC-3 (several writers, `STATE_CHANGED`, nothing lost), UC-4 (hosted first), UC-16 (an append-only trajectory), UC-24 (refusals understood), UC-28 (one rule on every path, outside changes), UC-29 (snapshot, return, migrate without loss).

**Out of scope.** The hosting platform (TS-F1) and the identity provider (TS-F3), whose recommendations this study assumes only as categories (see "Assumptions about the other studies"); the MCP framework (TS-F4); the export forms (TS-F5); any code. The store adapter is built by WP6f U5 behind the trial port; this study names no class or file of it.

**Words.** X_D, X_P, trajectory, state space, pairing and step in the senses of `glossary.yaml`; instance, snapshot, return, pairing version and hosted form in the senses proposed by the WP6f scope ("Terms"). Proposed here and not added: **version ref**, the one name in a store whose value is the state version all writers read and compare; **conditional write**, a write that the store applies only if a named value is still what the writer read (compare and swap).

## Desk research

### What byoo already has (repository at `aefb4d19`)

1. **The step refuses a stale trial, inside one process.** `Step.land` reads `port.version()`, runs the action on a copy and, if a trial was given and its version differs, returns the `STATE_CHANGED` refusal; otherwise it calls `port.replace` (`src/byoo/step/step.py`, around lines 245 to 290). The version read and the replacement are two calls with no lock between them. Two processes that each hold a port on one store could both read the same version, both pass the check and both replace. **So the base's refusal keeps writers apart only if the store makes the replacement conditional on the version read** (a conditional write), or the surface serialises every landing of an instance through one lock. This is the crux of PH-15 for a shared store, and every alternative is scored on it.
2. **The state version is in memory.** `state_version(stage, records)` hashes a JSON dump of the stage and the domain records (`src/byoo/step/state.py`). Two processes agree on it only if they hold byte-equal state; nothing persists it.
3. **The trial ports.** `InMemoryTrialPort` holds the stage and X_D as Python values. `RecordsTrialPort` keeps the same in-memory X_D and stage and puts X_P and the trajectory in WP5d's records store: signatures as `SignOff` and `Participation`, other attachments as `Attached`, each landing as `Landed`, appended together all or none, each numbered by `seq` = the count of `Landed` records plus one (`src/byoo/step/records_port.py`). Two processes numbering from the same count would write two landings with the same `seq`.
4. **The records store** (`docs/records-store.md`, `src/byoo/records/`): one Turtle file per record under `.byoo/records/`, named by a hash of its content; every append first loads and verifies the whole store and refuses an altered, unreadable or foreign file; read order `(at, id)`; actor, role, time and the actor's source (`via`) in each record; `check --since` finds a record removed or changed against an earlier copy or a git ref; a status change names its `from` and is refused if that is not a current head's `to` (`from-not-head`), which is a conditional write for one subject's status, not for the whole state. It holds X_P only. SCAT's adapter writes pages first and records second; no generic writer of X_D exists.
5. **The two X_D forms.** SCAT's X_D is a vault of Markdown pages with frontmatter, canonical under D-6 (iv-a); its graph is a one-way export. ANT's X_D is deterministic Turtle per case and perspective (TS-2's desk research, `docs/trade-studies/ts2-ts4-canonical-store-and-process-state.md`). TS-2's spike measured git's behaviour with two clones moving one stage: a loud conflict on a state file, a clean merge with a fork on event files.
6. **The practice study, section 5** (`notes/inputs/scat-in-practice.md`): items 2 (versioned pairings, migrate with a snapshot first), 3 (first-class snapshot, restore and promote) and 4 (one deletable built output with a fingerprint manifest and an atomic swap) bear on the store. Items 1 and 6 to 11 bear on the layer, not on the store, and do not bear on this choice.

### What the wider ecosystem offers (accessed 2026-12-21; sources under "Sources")

- **Git.** Git 2.98.0 is the current source release (git-scm.com). `git update-ref <ref> <new> <old>` updates a ref "after verifying that the current value of the <ref> matches <old-oid>", and a `--stdin` transaction locks every queued ref and aborts if one cannot be locked (git-update-ref documentation). This is a conditional write on one name, with git's own lock, usable by any number of processes on one file system. GPL-2.0.
- **RDF quad stores.** Apache Jena Fuseki with TDB2: 6.4.0 released 2026-12-12 (Maven Central), Java 21 required (Jena download page). Jena gives "serializable transactions" with multiple readers and a single writer for TDB2 (Jena transactions page); TDB2 is "transactional only". SPARQL 1.1 Update has no conditional request form that reports whether its `WHERE` matched. **Oxigraph** (pyoxigraph 0.5.14 on 2026-12-09, MIT or Apache-2.0, 2,127 stars) is an embedded or served RDF store with transactional updates and a `backup()` to a directory (pyoxigraph store documentation); it is dropped as a separate alternative below.
- **SQL stores.** PostgreSQL 19.0, released 2026-11-19, supported to 2031 (PostgreSQL versioning page); its serializable level makes concurrent transactions behave as if run one at a time, and a conflict returns SQLSTATE 40001 for the application to retry (PostgreSQL isolation page). SQLite (in Python's standard library) allows "only one simultaneous write transaction", and `BEGIN IMMEDIATE` fails with `SQLITE_BUSY` while another writer is active (SQLite transaction page). A pip wheel bundling a PostgreSQL server exists (pgserver 0.1.4, licence not stated in its metadata); it is young and was not tried.
- **Versioned model store: Flexo MMS** (OpenMBEE), the candidate amendment 3 names. Layer 1 is a Kotlin service, Apache-2.0, release v0.2.2 on 2026-01-28 (two releases in the last 12 months), last commit 2026-12-13, 6 stars, 3 forks, 33 open issues; its README says it is "currently under development" and keeps "all of its state information in the quadstore alongside user data" (Fuseki in its test set). Its test composition starts a Fuseki quad store, a MinIO object store and a store service; a deployment adds an auth service with JWT settings and a generated `cluster.trig` loaded into an empty quad store (deployment guide). Its source on branch `develop` reads `If-Match` in `Layer1Context.kt`, returns `PreconditionFailed` (412) for an ETag that does not satisfy the precondition in `Conditions.kt`, and asserts the branch's `mms:etag` as a precondition of the transaction in `routes/sparql/ModelCommit.kt` before it commits; `CommitMutexTest.kt` expects a live branch mutex to answer a concurrent commit with 409 Conflict. OpenMBEE's "Model Mutation Safety" page describes the same ETag and 412 behaviour (read only through a search extract; a direct fetch returned no text). Branches and locks are refs; a lock is "an immutable, user-defined named reference to a specific commit". The ADCS demo, the amendment's reference shape, runs "a locally hosted Flexo service". A generated Python client, flexo-layer1 0.3.0 (Apache 2.0, 2026-05-05), exists.
- **Found by the study: versioned SQL (Dolt).** Dolt, "Git for Data": v2.8.6 on 2026-12-19, Apache-2.0, 25,177 stars, one vendor. Commits with `--author`, tags, branches and reset to a commit are SQL procedures; when two writers modify the same data, "one writer is allowed to commit their transaction and the other is rolled back" (Dolt documentation), under read-committed isolation.
- **Found and dropped: TerminusDB** ("a Knowledge Graph Database with Version Control", Apache-2.0, 3,507 stars): its newest releases are candidates (v12.1.0-rc9, 2026-12-15), and the only Turtle import found is a 2020 tutorial through its own query language (WOQL); no SPARQL support was found. It is not scored; revisit if a final 12.x release documents Turtle import and export.
- **Object stores.** Amazon S3's conditional writes: `If-None-Match` refuses a write when the key exists, `If-Match` refuses it when the ETag differs, both with "412 Precondition Failed"; "the first write operation to finish succeeds" (AWS S3 user guide). Several S3-compatible services document the same headers. For a local server in the disposable environment, MinIO's community repository is archived (AGPL-3.0, last push 2026-04-24), after the project entered maintenance mode in late 2025 (InfoQ, which names RustFS, SeaweedFS and Garage as alternatives); moto 5.2.7 (Apache-2.0) mocks S3 in Python, and whether it or another local server honours `If-Match` was not established.

### Alternatives considered and dropped

Oxigraph is not scored as its own alternative: embedded, it sits behind the service on one disk as B does but with no file form for SCAT's pages and a pre-1.0 version; served, it scores as C does with a lighter runtime. Its revisit trigger is listed under the recommendation's consequences. SQLite is scored as the local form of D, not as an alternative (it cannot be reached by clients on other hosts without a service in front, which is B's shape). TerminusDB is dropped above. No gate eliminates a scored alternative.

### Stability records

Stability records (access date 2026-12-21, from the pages listed under Sources). Thresholds as WP2's default 8, the ACE's to change: a release within 12 months, a commit within 6 months, an OSI-approved licence compatible with a public repository, an adopter beyond the authors. B is a build over A's parts and has no record of its own.

| Alternative | Released | Maintained | Licensed | User base | Accessed | Install |
|---|---|---|---|---|---|---|
| A | git 2.98.0 dated 2026-12-21 (git-scm.com); rdflib 7.6.0 on 2026-02-13; the records store has no release (byoo itself is unreleased) | git: active; rdflib: active; the records store: last changed 2026-12-21 (`b101f54b`) | git GPL-2.0, rdflib BSD-3-Clause, byoo's own code in this public repository | git universal; rdflib widely used; the records store has no user beyond byoo and SCAT's adoption | 2026-12-21 | n/a |
| C | Fuseki 6.4.0 on 2026-12-12; 6.3.0 on 2026-11-17; 6.2.0 on 2026-07-27 | active (TS-1's record: commit 2026-12-20) | Apache-2.0 | Apache top-level project, large user base | 2026-12-21 | n/a |
| D | PostgreSQL 19.0 on 2026-11-19; 18.7 current in the 18 line | supported to 2031 | the PostgreSQL licence (OSI) | very large | 2026-12-21 | n/a |
| E | v0.2.2 on 2026-01-28 (two releases in 12 months; v0.2.0 on 2025-06-16) | last commit 2026-12-13; 33 open issues | Apache-2.0 | 6 stars, 3 forks; OpenMBEE community and the ADCS demo; marks a weak user base | 2026-12-21 | n/a |
| F | v2.8.6 on 2026-12-19, v2.8.5 on 2026-12-18 | last push 2026-12-22 (UTC) | Apache-2.0 | 25,177 stars, 948 forks; one vendor | 2026-12-21 | n/a |
| G | the S3 API (conditional writes from 2024); local servers: MinIO archived; moto 5.2.7 | AWS and other providers active; MinIO community repository archived (fails the maintenance threshold for the local server) | providers' terms; MinIO AGPL-3.0; moto Apache-2.0 | very large for the API | 2026-12-21 | n/a |

Marks against the thresholds: **E passes release, maintenance and licence and is weak on user base** (6 stars; its own README says it is under development). **G's local counterpart is the weak point**: the best-known local server is archived and conditional writes in the others are unverified. A's records store and B's layer are byoo's own code, unreleased. Every other record passes. Nothing was installed or run for this study (hard rule of the unit: desk research only), so no Install command is given.

## Alternatives

| ID | Alternative | Version or commit | Kind |
|---|---|---|---|
| A | Plain files in a git repository behind the service, with WP5d's records store as is: `RecordsTrialPort` over `RecordStore` for X_P and the trajectory; SCAT's pages or ANT's Turtle as files of the repository; one service process | byoo@aefb4d19 (records store, step); git 2.98.0; rdflib 7.6.0 | reuse as is |
| B | A git repository behind the service, with a version ref: X_D files, the stage, the pairing version and the records store in one repository; the state version is the commit id of one ref; a landing commits the new tree and moves the ref with `git update-ref <ref> <new> <old>` (refused if another writer moved it); a snapshot is a tag; a return is a new commit carrying the tagged tree | byoo@aefb4d19 plus a store adapter of the surface; git 2.98.0 | build |
| C | An RDF quad store: Apache Jena Fuseki over TDB2, one named graph per scope, X_P and a version triple in graphs of their own, reached over SPARQL by the service | Fuseki 6.4.0 | reuse as is |
| D | A SQL store: PostgreSQL with a version row, tables for records, X_P and the trajectory, landings in one transaction; SQLite as its local form | PostgreSQL 19.0 | reuse as is |
| E | A versioned model store: Flexo MMS layer 1 with its quad store; one repository per instance, a branch per instance line, commits with `If-Match` on the branch's ETag, locks as snapshots and pairing versions | flexo-mms-layer1-service v0.2.2 | reuse as is |
| F | A versioned SQL store: Dolt as a SQL server, with commits per landing, tags as snapshots and a version row | Dolt v2.8.6 | reuse as is |
| G | An object store with the S3 API: content-addressed objects for records and files, one head object naming the current tree, swapped by a conditional PUT with `If-Match`; bucket versioning for history | S3 API (conditional writes, 2024) | reuse as is |

Every option, B included, needs a store adapter that implements the trial port in the layer (the scope's candidate need 3); "reuse as is" means the store is used as released, not that no adapter is written. The scope's five categories are all here (A and B for plain files in git, C, D, E, G), with F found by the study.

**Hard-wire.** No alternative would hard-wire SCAT's vault into the base: each sits behind IF-5 and the trial port, and the base never learns the layout. A and B keep the vault's file form because D-6 (iv-a) keeps the pages canonical, not because the base reads them.

## Criteria and weights

Gates: none. Every alternative is scored; the weak stability records (E's user base, G's local server) are carried into C9 and C7.

The weights are the analyst's proposals, each with its reason and its source, and are the ACE's to change. C1 to C10 are the scope's criteria for TS-F2 (WP6f scope, "The trade studies"), grouped; C11 is added.

| ID | Criterion | Weight | Kind | Cites | Reason |
|---|---|---|---|---|---|
| C1 | Concurrent writers refused on one shared state version: a second writer from the same version is refused by the store's conditional write, from separate processes and clients, never silently overwritten | 0.20 | oracle, ant | PH-15, MX-4, MX-9; WP6f candidate need 2; R-10; UC-3 (ii) to (iv) | the scope puts PH-15 "above all", and collective work is the reason for a shared store (amendment 3 revision) |
| C2 | IF-5 operations: a trial copy judged without touching the store, a replacement whole or not at all across X_D, the stage and X_P, the trajectory kept and read back, a state that round-trips | 0.10 | other | IF-5; PH-7, PH-10, PH-11, PH-16 | the base needs exactly these of any store; most options meet most of them, so the weight is lower than C1's |
| C3 | Snapshot, return and pairing versions, by the store's own means or cheaply beside it | 0.10 | other | F-8, F-9; R-13, R-14; UC-29 (ii), (iii), (vi); practice study section 5 items 2 and 3 | UC-29 needs them and the base has nothing to stand on for them (scope risk 5) |
| C4 | Append-only waivers and signatures, and attributable writes | 0.10 | other | PH-8, PH-9; PC-23, PC-26, PC-29; UC-16 | a mission-level demand (logical.md scores an option that cannot hold them at 1) |
| C5 | Holds SCAT's page-canonical X_D and ANT's Turtle as they are | 0.12 | oracle, ant | D-6 option (iv-a); PH-1, PH-17, PH-18; mission R-4, mission R-5 | SCAT and ANT are the two real pairings; a store that cannot hold one without conversion reopens D-6 |
| C6 | Outside changes to stored content refused, or detected at the next read and reported | 0.08 | other | F-12; R-17; UC-28 (iii); MX-8 | UC-28 is a bar for every path, and a hosted store reached by other means is such a path |
| C7 | Runs in the disposable environment: no account, no charge, a service and clients on the developer's machine or in CI | 0.08 | other | R-18, R-21; WP6f decisions 21:30 ruling 3; WP6f default 11 | every hosted test (R-18) runs there; a store that cannot is untestable in WP6f |
| C8 | Fit to RDF as the canonical model | 0.06 | other | amendment 3, "Reference shape"; TS-F5 | the products are Turtle; fit eases export and queries but is not required of the store |
| C9 | Stability and licence: released, maintained, licensed for a public repository, used beyond its authors | 0.06 | reuse | R-20; `notes/architecture-practice.md` | the practice's definition of stable; most options pass, so it separates little |
| C10 | Reuse before build, and reversibility behind the trial port | 0.05 | reuse, reversibility | `notes/architecture-practice.md`; IF-5 | nothing is built that a stable tool does well enough; every option sits behind the same port, so reversal costs similar |
| C11 | Operating burden when hosted: what the chief engineer must run, back up and pay for, at a small team's scale, without naming a provider | 0.05 | other | WP6f decisions 21:30 (decision gate); TS-F1 criteria | added because the ACE asks each study for the operating cost; weighted low because TS-F1 and the joint view weigh it in full |

Sum of the weights: 1.00. C1 and C5 together carry 0.32: the two things only the store can give (one version for every writer, and the pairings' own forms). Per `docs/architecture/logical.md` ("How a criterion enters a study"), a cell is 1 for a fail, 2 or 3 for a pass with custom code or a stated cost, 4 for a pass by the option's own means, 5 for a pass by its own means at no added cost.

## Scores and reasons

Scores are 1 to 5, higher better, and the reasons are the analyst's. Nothing was run for this study: every cell rests on the documentation and source cited, and B's cells score a design that is not built. B's C1 cell (the conditional ref update) is the most uncertain and is varied in the robustness section; WP6f U5's concurrency test (R-10) is what would confirm it.

<!-- scores:begin -->
| Criterion | Weight | A Records store and files in git, as is | B Git store with a shared version ref | C RDF quad store (Jena Fuseki, TDB2) | D SQL store (PostgreSQL) | E Flexo MMS | F Versioned SQL store (Dolt) | G S3-compatible object store |
|---|---|---|---|---|---|---|---|---|
| C1 Concurrent writers refused on one shared state version | 0.200 | 2: the step refuses a stale trial inside one process only: the version is computed in memory, the version read and the replacement hold no lock, and two processes would number Landed records alike | 4: state version = the commit id of one ref, moved by git update-ref with the old value under its ref lock; it holds only if each landing builds its tree off the shared working directory (hash-object, mktree, commit-tree), else the read-modify-write moves to the working tree; lock contention gives a safe spurious refusal to retry; not measured | 3: serializable transactions with a single writer; a conditional SPARQL update on a version triple is atomic per request, but the protocol does not say whether it matched, so the layer must read again | 5: a version row updated in a serializable or row-locked transaction: the second writer gets a serialization failure (40001) or no row, from any number of service instances | 4: ETags per branch: the model commit route asserts the branch etag precondition and a mismatch is 412; a live branch mutex answers 409 to a concurrent commit (its source and CommitMutexTest); not run here | 4: two transactions writing the same row: one commits and the other is rolled back (Dolt docs), so a version row refuses the second writer; read-committed isolation otherwise | 4: a conditional PUT with If-Match on one head object: the second writer gets 412 Precondition Failed (AWS docs); support differs among S3-compatible servers |
| C2 IF-5 operations: whole-or-nothing replacement across X_D and X_P | 0.100 | 2: X_P lands all or none (append_together), but RecordsTrialPort keeps X_D and the stage in memory, so nothing persists them and a restart loses them | 4: one commit holds X_D, X_P and the stage, so the ref moves whole or not at all (PH-16 trivially); the trial copy is a tree in memory; the commit-on-land layer is unbuilt: an off-tree tree writer over the records store, a few hundred lines with tests (U5) | 4: one update request is one transaction, so X_D and X_P in named graphs change together | 5: transactions over every table: X_D, X_P and the trajectory land together or not at all | 3: a commit is one update of a branch's model, so X_D and X_P in one repository change together; the mapping of the trial copy to a scratch or branch is ours | 4: SQL transactions over every table; a commit records the whole working set | 3: no transaction across objects: a landing writes content-addressed objects, then swaps the head conditionally; built |
| C3 Snapshot, return and pairing versions | 0.100 | 2: git can hold a commit or tag by hand, but nothing in the store makes a snapshot, returns to one or records the pairing version | 5: a snapshot is a tag on a commit, a return is a new commit carrying the tagged tree (history stays append-only), the pairing version is a file in the tree: git's own means, wired by an unbuilt layer (tag, read and re-commit a tree; U6) | 3: no versions of its own; a snapshot is a copy of the graphs (SPARQL COPY) or a dataset backup, a full copy each time | 2: no versions of its own; snapshot tables or history rows and the return are built beside it | 5: commits, branches and locks (immutable named refs to commits) with snapshots, natively; the pairing version can be a lock | 5: commits, tags, branches and reset to a commit natively; a return is a new commit | 4: bucket versioning keeps earlier objects and content-addressed objects make a snapshot a kept head; the return is a new head |
| C4 Append-only waivers and signatures; attributable writes | 0.100 | 5: one file per record, verified on every append, actor, role and time in each record, removals found by check_since (records-store.md) | 5: the records store as in A, plus commit authorship and an append-only ref history when rewriting the ref is refused | 2: any client with update rights can delete a waiver triple; append-only and attribution are our discipline plus our own hashes | 3: insert-only grants or triggers can keep waivers append-only and columns hold actor, role and time; built, but by the store's own means | 4: commits keep history and the authenticated author; waivers and signatures are triples in commits | 4: commits carry an explicit author and keep history; append-only waivers are rows we must not update | 3: object lock (write once) where the provider has it; attribution sits in our records, not the store |
| C5 Holds SCAT's pages and ANT's Turtle as they are | 0.120 | 3: pages and Turtle sit in the repository as files, byte for byte, but no generic port writes X_D to them (only SCAT's own adapter writes pages) | 5: pages stay canonical files (D-6 option iv-a) and ANT's Turtle stays files, byte for byte, with git diffs a reviewer can read | 2: ANT's Turtle loads as it is; SCAT's pages are not RDF, so they would be opaque literals or converted, which D-6 option iv-a refused | 2: pages and Turtle become text in rows; their file form and git review are lost and a per-record diff is our code | 2: RDF only: ANT's Turtle fits, SCAT's pages need conversion or opaque literals, which D-6 option iv-a refused | 2: pages and Turtle become text in rows, as in D | 4: pages and Turtle as objects, byte for byte; no git review |
| C6 Outside changes detectable | 0.080 | 3: an altered record stops every append and check_since finds removals; a hand edit of X_D is seen only where a pairing reconciles it (SCAT-RECORDS) | 4: a commit the service did not make, a moved ref or a dirty tree is seen at the next read; altered records are refused as in A | 2: a change through the SPARQL endpoint leaves no trace of its own; detection needs our hash over the graphs at each read | 3: any holder of write credentials can change rows; grants narrow it and an audit trigger can record it | 4: every change goes through the service's authenticated API as a commit; the quad store beneath is reachable by its operator only | 4: dolt diff between commits and the working-set status show any change made outside | 3: any holder of bucket credentials can write; versioning shows it and head hashes detect it |
| C7 Runs in the disposable environment | 0.080 | 5: git and files inside the uv environment; nothing to start, no account | 5: git and files inside the uv environment; the test service and its clients need nothing else | 3: no account, but a Java 21 runtime or a container outside the uv environment | 3: needs a PostgreSQL server binary or a container, no account; SQLite in the standard library is a different engine as a stand-in (UC-4) | 2: no account, but a quad store, an object store, a store service, the Kotlin service and an auth service, with an init file generated by Node | 3: a single Go binary or a container, no account; not in the uv environment | 2: needs a local S3-compatible server: MinIO's repository is archived, and If-Match in the others was not verified |
| C8 Fit to RDF as the canonical model | 0.060 | 4: the records are Turtle read by rdflib and ANT's X_D is Turtle; SCAT's pages are not RDF and their graph is a one-way export | 4: as A: Turtle records and Turtle X_D read by rdflib; SCAT's pages are not RDF | 5: a quad store: RDF, named graphs and SPARQL natively | 2: triples as rows or Turtle as text; no SPARQL | 5: RDF in a SPARQL quad store, versioned: byoo's canonical model natively | 2: rows, no RDF or SPARQL | 3: Turtle as bytes, readable by rdflib; no query in the store |
| C9 Stability and licence | 0.060 | 4: git 2.98.0 (GPL-2.0, universal) and rdflib 7.6.0 (BSD-3-Clause); the records store is our own, tested, unreleased | 4: git and rdflib as in A; the version-ref layer is ours to maintain | 5: Apache top-level project, 6.4.0 on 2026-12-12, Apache-2.0, large user base | 5: PostgreSQL 19.0 on 2026-11-19, the PostgreSQL licence (OSI), a very large user base | 2: v0.2.2 on 2026-01-28, Apache-2.0, commits on 2026-12-13, 6 stars; its README says it is still under development | 4: v2.8.6 on 2026-12-19, Apache-2.0, 25,177 stars; one vendor behind it | 3: the S3 API is a de facto standard with many providers, but the local server is the weak part |
| C10 Reuse before build, and reversibility | 0.050 | 5: used as it is, behind the trial port; nothing new to undo | 3: a build (commit on land, version ref, snapshot, return) over reused parts; replaceable behind the trial port | 3: reused as it is as a server; the port, the conditional write and the snapshots are ours; data leaves as N-Quads | 3: a reused database, with the schema, the port and the snapshots ours; leaves by a dump | 3: reused as it is as a service; the port maps onto its API; leaving costs an export of commits | 3: a reused server; schema and port ours; leaves by a SQL dump | 3: a reused API; the head object, the conditional swap and snapshots are ours |
| C11 Operating burden when hosted | 0.050 | 2: one instance with a persistent disk and a pushed backup, but X_D lives in memory, so a restart or redeploy loses state | 3: one writer instance with a persistent disk and a push to a remote as backup; no database to run; more writer instances need a shared disk | 2: a second service to run beside the surface: a JVM, its disk, memory, backups, upgrades and endpoint access control | 4: managed SQL databases with provider backups are offered widely; still a second service, credentials and a standing charge | 1: a multi-service stack with JWT configuration and no managed offering found; the heaviest to run | 3: a second service with a persistent disk, or its vendor's hosting; backup by push to a Dolt remote | 5: a managed bucket needs no server: credentials, versioning and lifecycle settings, charged by use |
<!-- scores:end -->

## Result

<!-- result:begin -->
| Alternative | Weighted score | Rank |
|---|---|---|
| A Records store and files in git, as is | 3.13 | 6 |
| **B Git store with a shared version ref** | **4.30** | 1 |
| C RDF quad store (Jena Fuseki, TDB2) | 2.99 | 7 |
| D SQL store (PostgreSQL) | 3.49 | 3 |
| E Flexo MMS | 3.34 | 5 |
| F Versioned SQL store (Dolt) | 3.56 | 2 |
| G S3-compatible object store | 3.44 | 4 |
<!-- result:end -->

## Robustness

<!-- robustness:begin -->
Winner at the base weights: B Git store with a shared version ref.

One weight at a time (the weight of one criterion from 0.00 to 0.80 in steps of 0.001, the others rescaled in proportion); the winner from each weight on:

- C1 Concurrent writers refused on one shared state version: 0.00 B; 0.56 D
- C2 IF-5 operations: whole-or-nothing replacement across X_D and X_P: 0.00 B; 0.50 D
- C3 Snapshot, return and pairing versions: 0.00 B
- C4 Append-only waivers and signatures; attributable writes: 0.00 B
- C5 Holds SCAT's pages and ANT's Turtle as they are: 0.00 B
- C6 Outside changes detectable: 0.00 B
- C7 Runs in the disposable environment: 0.00 B
- C8 Fit to RDF as the canonical model: 0.00 B; 0.52 E
- C9 Stability and licence: 0.00 B; 0.48 D
- C10 Reuse before build, and reversibility: 0.00 B; 0.40 A
- C11 Operating burden when hosted: 0.00 B; 0.34 G

Random weights (Dirichlet(1), 50000 draws, seed 0): A 2.1%; B 92.7%; C 0.3%; D 3.3%; E 0.1%; F 0.0%; G 1.5%.
Random score error (plus or minus 1 per cell, base weights, 50000 draws, seed 1): A 0.0%; B 94.6%; C 0.0%; D 0.3%; E 0.4%; F 3.2%; G 1.4%.
Both perturbed (50000 draws, seed 2): A 5.0%; B 74.5%; C 1.1%; D 4.9%; E 2.2%; F 7.1%; G 5.2%.

Most uncertain cell (B Git store with a shared version ref on C1 Concurrent writers refused on one shared state version), varied over 2 to 5:

| Score | A Records store and files in git, as is | B Git store with a shared version ref | C RDF quad store (Jena Fuseki, TDB2) | D SQL store (PostgreSQL) | E Flexo MMS | F Versioned SQL store (Dolt) | G S3-compatible object store | Winner |
|---|---|---|---|---|---|---|---|---|
| 2 | 3.13 | 3.90 | 2.99 | 3.49 | 3.34 | 3.56 | 3.44 | B |
| 3 | 3.13 | 4.10 | 2.99 | 3.49 | 3.34 | 3.56 | 3.44 | B |
| 4 | 3.13 | 4.30 | 2.99 | 3.49 | 3.34 | 3.56 | 3.44 | B |
| 5 | 3.13 | 4.50 | 2.99 | 3.49 | 3.34 | 3.56 | 3.44 | B |
<!-- robustness:end -->

Robustness verdict: robust; B leads at the base weights (4.30 against F's 3.56 and D's 3.49) and wins 92.7% of random-weight draws, 94.6% of random score errors and 74.5% with both perturbed. It stays the winner if its unmeasured concurrency cell (C1) falls to 2 (3.90). One weight alone flips it only at large values: to D if the weight of C1 exceeds 0.56, of C2 exceeds 0.50 or of C9 exceeds 0.48; to E if fit to RDF (C8) exceeds 0.52; to A if reuse (C10) exceeds 0.40; to G if the hosted operating burden (C11) exceeds 0.34. What the weights cannot show is feasibility: B, like A, needs one writer instance with a persistent disk, and if TS-F1's category gives none, B drops out whatever its score and D, F or G lead; that is for the joint view.

## Assumptions about the other studies

- **TS-F1 (hosting platform).** B and A need one writer instance with a persistent disk, or a file system shared by every writer instance. A category with no persistent disk (a pure function platform) rules them out and favours D, F or G, which move the state to a store reached over the network; the robustness of this study does not cover that case, because it is a feasibility question for the joint view, not a weight. Whether a category gives a persistent disk differs within the category, so TS-F1 must check it per category and the chief engineer per provider: among managed container services, Cloud Run's container file system is in memory and "data written to the file system doesn't persist when the instance stops" (its container contract), while Fly Volumes are "local persistent storage for Fly Machines", one volume to one machine (its volumes overview). A virtual machine and self-hosting give a disk; a platform-as-a-service gives one only where it attaches volumes. These are examples of the category, not a provider choice.
- **TS-F3 (identity).** No option binds identity: the surface binds it (MX-2, PH-13), and the store keeps the bound actor and role in each record (C4). E's own JWT authentication would be a second identity system beside TS-F3's, which E's C11 cell counts.
- **TS-F4 (MCP framework).** No bearing: the store is behind the layer.
- **TS-F5 (export forms).** The Turtle product is a projection of the store, rebuilt after each landing. A and B hold Turtle already; C and E hold RDF; D, F and G need a serialisation step, already counted in C8.
- **The design (WP6f U3).** X_D is held by `RecordsTrialPort` as a mapping of names to dictionaries. B, like every option, needs the layer to write X_D in the pairing's own form; for SCAT that means pages, which only SCAT's adapter writes today. How a generic layer writes a pairing's X_D form is U3's, and may raise a need under the amendment process.

## Recommendation to the ACE

This is a recommendation, not a decision: the ACE decides, and records the decision in `WP6f-decisions.md` at the decision gate after the studies.

The recommendation is **B: a git repository behind the service, with one version ref moved by a conditional update**. It reuses git and WP5d's records store as they are and builds one thin layer: commit each landing, move the ref only if it still names the commit the landing was judged on, keep snapshots as tags and return by a new commit. It holds SCAT's pages and ANT's Turtle as they are (D-6 option iv-a unchanged), keeps X_P's append-only and attributable records, gives snapshot, return and pairing versions by git's own means, and runs in the disposable environment with nothing outside the uv environment. Its cost is that one instance (or instances sharing one disk) is the writer, which constrains TS-F1. Its main risk is unmeasured: that the conditional ref update, combined with the step's own check, refuses every second writer across processes. A two-process test of that (R-10, in U5) is the first thing to build, and it must build each landing's tree off the shared working directory (see the consequences).

| Alternative | Outcome | Why | Revisit trigger |
|---|---|---|---|
| A | not recommended | reuse as is scores 3.13: X_D and the stage live in memory and the version is not shared, so PH-15 holds only inside one process and a restart loses state | the base gains a persisted X_D and a version that survives the process (an outcome (ii) amendment), and the ACE rules that a hosted instance runs as one process |
| B | recommended | highest score (4.30) and robust; keeps D-6 (iv-a), snapshot, return and pairing versions by git's means, runs in the disposable environment; the version-ref layer is a small build | a two-process test, with each landing's tree built off the shared working directory, lands two writers from one version and both succeed, or a landing is lost, doubled or clobbered in a shared file; TS-F1's category has no persistent disk; a commit per landing takes over 2 s at ten times the largest real instance |
| C | not recommended | lowest score (2.99): SCAT's pages do not fit, append-only and outside-change detection are ours to add, and it is a second service with a JVM | D-6 is revisited to make RDF canonical for SCAT, or cross-instance SPARQL queries become a stated need |
| D | not recommended | third (3.49): the strongest concurrency and atomicity, but pages and Turtle become rows and snapshots are built beside it | more than one writer instance without a shared disk becomes a stated need, or TS-F1's category has no persistent disk |
| E | not recommended | fifth (3.34): versions and conditional commits natively and RDF throughout, but SCAT's pages do not fit, its user base is small, and it is the heaviest stack to run, locally and hosted | Flexo MMS publishes a release with a single local form and a wider user base, or a collective product must live in an existing Flexo service, or the mission takes up the MBSE direction (OpenSysML and Flexo) |
| F | not recommended | second (3.56): versions natively with SQL transactions, but pages and Turtle become rows and it runs as a second service | D's trigger holds and native versions are wanted beside it, or Dolt becomes installable in the uv environment |
| G | not recommended | fourth (3.44): the lightest to run hosted, with a conditional head swap, but no local server with verified conditional writes and no transaction across objects | TS-F1's category has no persistent disk, and a local S3-compatible server is shown in CI to refuse a stale `If-Match` |

**What each option would cost the chief engineer to operate hosted** (categories only; no provider is named or chosen; the joint view adds the platform's own cost):

| Alternative | To operate hosted |
|---|---|
| A | one always-on service instance with a persistent disk, and a push of the repository to a remote as backup; unsafe as it stands, since a restart loses X_D |
| B | one always-on writer instance with a persistent disk, and a scheduled push to a remote git repository as backup and for review; no database to run; scaling out needs a shared disk |
| C | the service plus a JVM database service with its own disk, memory sizing, backups, upgrades and access control on its SPARQL endpoint |
| D | the service plus a managed SQL database (backups by the provider), its credentials and a standing monthly charge; schema migrations are ours |
| E | the service plus a stack of layer 1, an auth service with JWT settings, a quad store, an object store and a store service; no managed offering was found |
| F | the service plus a Dolt SQL server with a persistent disk, or the vendor's own hosting; backup by push to a Dolt remote |
| G | a managed bucket with versioning, lifecycle rules and credentials, charged by use; the service itself can then hold no state |

**Consequences for other studies and the mission.** For TS-F1: B asks for a category that gives one writer instance a persistent disk; the joint view should check this first. For WP6f U3 and U5: the step's version read and its replacement are two calls (`Step.land`), so the store adapter must make `replace` conditional on the version the landing was judged on and refuse otherwise; whether that refusal reaches the caller as the step's own `STATE_CHANGED` refusal object (F-4, R-9) or as a failure the layer translates is a design question, and if the base must turn a refused replacement into its refusal, that is a need for the amendment process (the scope's candidate needs 2 and 3). **A design constraint on B for U3 and U5:** the conditional ref update closes the gap only if each landing builds its tree off the shared working directory (a temporary index or git plumbing: `hash-object`, `mktree` or `write-tree`, `commit-tree`, then `update-ref <ref> <new> <old>`). An adapter that reuses `RecordStore` as is over one shared working directory moves the read-modify-write into the working tree, where a losing writer can clobber a shared file before its ref update is refused (the fresh review of this study showed this). A concurrent `update-ref` can also fail on lock contention ("File exists"): a spurious but safe refusal that the adapter must retry, or report as `STATE_CHANGED`. Under that constraint the `seq` numbering of `RecordsTrialPort` is safe, because only the writer whose ref update succeeds lands. Oxigraph is a revisit candidate if C's trigger holds and an embedded RDF store is wanted (it installs in the uv environment and backs up to a directory). No mission change is needed.

## Checks on this study

| Constraint | Checked by | Result |
|---|---|---|
| Tables equal the script output | `uv run python docs/surface/studies/tsf2_scoring.py --check` | pass |
| WP2's checker, run on this directory (its rules cite D-1, MISSION ids and `WP2-decisions.md`, so several do not apply; WP6f default 2) | `uv run python docs/trade-studies/check_studies.py --root docs/surface/studies --refs <an empty directory>` | R-1, R-2, R-3, R-6, R-7, R-9 and R-12 pass; R-4 fails on every cite (it resolves only MISSION, D-1 and WP2 review ids, not IF-5, PH-n, UC-n or F-n), R-5 fails (it looks up D-1 evidence by a `TS-n` question), R-8 fails only on its demand to name `WP2-decisions.md`, R-13 fails (no index README in this directory, which is outside this unit's files); R-4 warns on 11 criteria. The empty references directory keeps the checker from running git inside a reference checkout |
| No spike | none: the unit is desk research only, and B's C1 cell is the measurement U5's R-10 test makes | n/a |

## Sources

- [A, B] byoo@aefb4d19:docs/records-store.md accessed 2026-12-21 - the records store: one file per record, verified appends, actor and time, check --since, X_P only
- [A, B] byoo@aefb4d19:src/byoo/step/records_port.py accessed 2026-12-21 - RecordsTrialPort: X_D in memory, X_P and the trajectory in the store, seq numbering
- [A, B] byoo@aefb4d19:src/byoo/step/state.py accessed 2026-12-21 - state_version is a hash of the in-memory stage and records; the TrialPort protocol
- [A, B] byoo@aefb4d19:src/byoo/step/step.py accessed 2026-12-21 - land reads the version, then replaces; the STATE_CHANGED refusal
- [A, B] byoo@aefb4d19:docs/architecture/logical.md accessed 2026-12-21 - IF-5 and PH-1 to PH-19, PH-15
- [general] byoo@aefb4d19:work-packages/WP6f-scope-of-work.md accessed 2026-12-21 - TS-F2 options and criteria, candidate needs, R-20
- [general] byoo@aefb4d19:work-packages/WP6f-decisions.md accessed 2026-12-21 - disposable means no account and no charge; the decision gate; operating cost per study
- [E] byoo@aefb4d19:work-packages/MISSION-amendment-3.md accessed 2026-12-21 - hosted and collective; DEER reference shape; Flexo MMS named
- [general] byoo@aefb4d19:docs/user-testing/criteria.md accessed 2026-12-21 - UC-3, UC-4, UC-16, UC-24, UC-28, UC-29
- [A, B, C, D, F, G] byoo@aefb4d19:docs/trade-studies/ts2-ts4-canonical-store-and-process-state.md accessed 2026-12-21 - two clones moving a stage in git; ANT's Turtle form
- [A, B] https://git-scm.com/ accessed 2026-12-21 - latest source release 2.98.0
- [A, B] https://api.github.com/repos/git/git/tags accessed 2026-12-21 - tags up to v2.98.0
- [B] https://git-scm.com/docs/git-update-ref accessed 2026-12-21 - update only if the current value matches the old one; transactions lock every ref
- [A, B, G] https://pypi.org/pypi/rdflib/json accessed 2026-12-21 - rdflib 7.6.0, 2026-02-13, BSD-3-Clause
- [C] https://repo1.maven.org/maven2/org/apache/jena/jena-fuseki-server/ accessed 2026-12-21 - Fuseki releases 6.0.0 to 6.4.0 and dates
- [C] https://jena.apache.org/documentation/txn/ accessed 2026-12-21 - serializable transactions; multiple readers and a single writer for TDB2
- [C] https://jena.apache.org/documentation/tdb2/ accessed 2026-12-21 - TDB2 is transactional only
- [C] https://jena.apache.org/download/ accessed 2026-12-21 - Jena 6 requires Java 21
- [C] https://pypi.org/pypi/pyoxigraph/0.5.14/json accessed 2026-12-21 - Oxigraph (dropped): 0.5.14 on 2026-12-09, MIT or Apache-2.0
- [C] https://pyoxigraph.readthedocs.io/en/stable/store.html accessed 2026-12-21 - Oxigraph (dropped): transactional updates, backup to a directory
- [C] https://api.github.com/repos/oxigraph/oxigraph accessed 2026-12-21 - Oxigraph (dropped): 2,127 stars, push 2026-12-21
- [D] https://www.postgresql.org/support/versioning/ accessed 2026-12-21 - PostgreSQL 19.0 on 2026-11-19, supported to 2031
- [D] https://www.postgresql.org/docs/current/transaction-iso.html accessed 2026-12-21 - serializable behaves as serial; SQLSTATE 40001 on conflict
- [D] https://www.sqlite.org/lang_transaction.html accessed 2026-12-21 - one write transaction at a time; BEGIN IMMEDIATE and SQLITE_BUSY
- [D] https://pypi.org/pypi/pgserver/json accessed 2026-12-21 - pgserver 0.1.4, a bundled PostgreSQL server, licence not stated
- [E] https://api.github.com/repos/Open-MBEE/flexo-mms-layer1-service accessed 2026-12-21 - Apache-2.0, 6 stars, 3 forks, 33 open issues, Kotlin, push 2026-12-13
- [E] https://api.github.com/repos/Open-MBEE/flexo-mms-layer1-service/releases accessed 2026-12-21 - v0.2.2 and v0.2.1 on 2026-01-28, v0.2.0 on 2025-06-16
- [E] https://api.github.com/repos/Open-MBEE/flexo-mms-layer1-service/commits accessed 2026-12-21 - last commits 2026-12-13 and 2026-12-09
- [E] https://github.com/Open-MBEE/flexo-mms-layer1-service accessed 2026-12-21 - README: under development; state in the quad store; local setup
- [E] https://raw.githubusercontent.com/Open-MBEE/flexo-mms-layer1-service/develop/src/test/resources/docker-compose.yml accessed 2026-12-21 - test set: Fuseki, MinIO, store service
- [E] https://flexo-mms-deployment-guide.readthedocs.io/en/latest/flexo-mms-layer1-service/index.html accessed 2026-12-21 - deployment: quad store, auth service with JWT, init file
- [E] https://raw.githubusercontent.com/Open-MBEE/flexo-mms-layer1-service/develop/src/main/kotlin/org/openmbee/flexo/mms/Layer1Context.kt accessed 2026-12-21 - reads the If-Match header
- [E] https://raw.githubusercontent.com/Open-MBEE/flexo-mms-layer1-service/develop/src/main/kotlin/org/openmbee/flexo/mms/Conditions.kt accessed 2026-12-21 - PreconditionFailed (412) for an unsatisfied ETag precondition
- [E] https://raw.githubusercontent.com/Open-MBEE/flexo-mms-layer1-service/develop/src/main/kotlin/org/openmbee/flexo/mms/routes/sparql/ModelCommit.kt accessed 2026-12-21 - the model commit asserts the branch etag as a precondition before committing
- [E] https://raw.githubusercontent.com/Open-MBEE/flexo-mms-layer1-service/develop/src/test/kotlin/org/openmbee/flexo/mms/CommitMutexTest.kt accessed 2026-12-21 - a live branch mutex blocks a concurrent commit with 409
- [E] https://openmbee.atlassian.net/wiki/x/AYCZJ accessed 2026-12-21 - Model Mutation Safety: ETags, If-Match, 412 (search extract only; direct fetch returned no text)
- [E] https://openmbee.atlassian.net/wiki/x/AQCTJ accessed 2026-12-21 - Commits, Refs and Snapshots: a lock is an immutable named ref to a commit (search extract)
- [E] https://pypi.org/pypi/flexo-layer1/json accessed 2026-12-21 - generated Python client 0.3.0, Apache 2.0, 2026-05-05
- [E] https://dynamicalsystemsgroup.github.io/ADCS-lifecycle-demo/ accessed 2026-12-21 - the reference shape runs a locally hosted Flexo service
- [F] https://api.github.com/repos/dolthub/dolt accessed 2026-12-21 - Apache-2.0, 25,177 stars, push 2026-12-22 UTC
- [F] https://api.github.com/repos/dolthub/dolt/releases accessed 2026-12-21 - v2.8.6 on 2026-12-19
- [F] https://www.dolthub.com/docs/concepts/dolt/sql/transaction accessed 2026-12-21 - read committed; of two writers of the same data one commits, the other is rolled back
- [F] https://www.dolthub.com/docs/sql-reference/version-control/dolt-sql-procedures accessed 2026-12-21 - DOLT_COMMIT with --author, DOLT_TAG, DOLT_RESET
- [general] https://api.github.com/repos/terminusdb/terminusdb accessed 2026-12-21 - TerminusDB (dropped): Apache-2.0, 3,507 stars
- [general] https://api.github.com/repos/terminusdb/terminusdb/releases accessed 2026-12-21 - TerminusDB (dropped): newest releases are v12.1.0 candidates
- [B] https://docs.cloud.google.com/run/docs/container-contract accessed 2026-12-21 - managed container example: in-memory file system, not persisted when the instance stops
- [B] https://docs.fly.io/volumes/overview accessed 2026-12-21 - managed container example: a persistent volume attached to one machine
- [general] https://dev.to/terminusdb/loading-data-in-turtle-rdf-format-to-terminusdb-4fhd accessed 2026-12-21 - TerminusDB (dropped): Turtle import through WOQL, a tutorial of 2020
- [G] https://docs.aws.amazon.com/AmazonS3/latest/userguide/conditional-writes.html accessed 2026-12-21 - If-None-Match and If-Match, 412 Precondition Failed, first write wins
- [G] https://api.github.com/repos/minio/minio accessed 2026-12-21 - MinIO: AGPL-3.0, archived, last push 2026-04-24
- [G] https://www.infoq.com/news/2025/12/minio-s3-api-alternatives accessed 2026-12-21 - MinIO community edition in maintenance mode; RustFS, SeaweedFS and Garage named as alternatives
- [G] https://pypi.org/pypi/moto/json accessed 2026-12-21 - moto 5.2.7, Apache-2.0, an S3 mock in Python
