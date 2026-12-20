# TS-2 with TS-4: the canonical store and where process state lives (mission D-6)

Question: TS-2, TS-4
Script: ts2_ts4_scoring.py
Decision: pending

Status: a study for the ACE. It recommends and records no decision. Prepared 2026-12-20 (WP2 D-2). Weights and scores are the analyst's proposals.

## Question and scope

**TS-2.** In what form does the base hold its canonical store: the records of the domain factor X_D and the process factor X_P, as the state space of a tool assembled from one process ontology and one domain ontology? **TS-4.** Where does process state (the stage, each record's status, and signatures) live inside or beside that store? Together they are the storage trade-off record the mission calls D-6: how source content, any local Markdown cache, the canonical rendered model and the trajectory are stored, and why, against UX, performance, verifiability and traceability (mission D-6, mission R-7, mission R-12).

**Logical requirements scored against** (stated at the functional and logical level; the physical options appear only as alternatives):

1. The base reads and writes records through a store interface and does not assume a file layout of either pairing (mission R-1, mission R-7).
2. A record belongs to a scope (a case or perspective); records of different scopes do not bleed (G-3, AC-3).
3. Every write is attributable to an actor, and the trajectory can be reconstructed (review K5, G-11, AC-7).
4. Process state is a factor of its own, X = X_D x X_P. With no coupling constraint declared, the factors are checked independently; a coupling constraint, such as SCAT's `requiredFrom`, is declared and checked by the base's generic mechanism. This is the ACE's OD-8 mandate and mission R-11: separate by default, coupling declared.
5. SCAT's behaviour is the regression oracle (mission G3, mission R-4); ANT's practice (dry run, review, confirmation, commit; waivers; per-perspective records) must be carried without a change to the base (mission G4, mission R-5).

**Two stages, one study (WP2 default 11).** TS-2 is scored first over five alternatives. TS-4 is scored second, with its own alternatives and criteria, **conditional on the leading TS-2 alternative**, and the effect of each runner-up TS-2 alternative on the TS-4 result is shown. Why two stages and not one scoring over combinations: the four TS-4 placements read differently under each store (a separate file beside a binary store merges as text, while the store does not), so one table over every pair would hide the coupling; two stages show it. The cost is that the TS-4 stage inherits the TS-2 uncertainty, which the conditional block states.

**Out of scope.** The conformance engine (TS-1), the exchange form (TS-3), any base code, any adapter. Terms are those of `glossary.yaml`. Terms this study needs and the glossary lacks, proposed and not added: *canonical store* (the one place from which every other form is derived), *projection* (a form derived deterministically from the canonical store or its events), *process record* (a record in X_P: a stage move, a status setting, a signature or a waiver), *audit trail* (the attributable history of writes, however kept).

## Desk research

Evidence from the D-1 record that bears on these questions: TS-1 to TS-4 (section 9.2 and section 11, input 19 of the D-1 record), AC-10, X-38, G-3, G-11, review K5. The other ids named there are cited where they bear: AC-3, AC-7, G-14, X-1 to X-12, X-30, X-31.

### What SCAT does (reference checkout `scat-tools@ae1ba7d`)

- **Source content and Markdown.** A vault is a folder of Markdown pages with YAML frontmatter, edited by hand and read on each call: the server is "read afresh on each call" (`scat-tools@ae1ba7d:src/scat_tools/mcp_server/server.py`, `scat-tools@ae1ba7d:src/scat_tools/vault.py`). Field notes are plain text outside the graph (G-14).
- **Derived graph.** The graph is built in memory from the pages; a Turtle export is written only when called, and the page bodies are not part of it (`scat-tools@ae1ba7d:src/scat_tools/rdf.py`).
- **Process state.** The stage is in `lifecycle.toml` at the vault root, with a `set_by` value, written atomically; a status is a field of each page (`scat-tools@ae1ba7d:src/scat_tools/mcp_server/stage.py`; X-38). The lifecycle contract says "git keeps every move" and that a reviewer reads the history of `lifecycle.toml` to see each move and who it names (`scat-tools@ae1ba7d:contracts/lifecycle.md`). The decider of a transition is recorded and not checked against the caller (G-11).
- **Not there.** No scope partition: one vault is one graph (G-3). No record of who confirmed beyond `set_by`.

### What ANT does (reference checkout `ant-rdf@d71b34e`)

- **Canonical store.** Records are deterministic Turtle under `instances/cases/<case>/perspectives/<perspective>/`, written only by the CLI; hand edits are denied by the harness; CI regenerates the briefs and the wiki and fails on a difference (`ant-rdf@d71b34e:CLAUDE.md`, `ant-rdf@d71b34e:README.md`, `ant-rdf@d71b34e:src/ant_rdf/serialize.py`).
- **Scopes.** One named graph per perspective is the accepted target, and the implementation is deferred; a single graph is in force and perspectives are held apart by file scoping and convention (`ant-rdf@d71b34e:adr/0001-perspective-isolation-named-graphs.md`; G-3).
- **Process records.** A waiver is an append-only record with the shape, the target, who waived it, the date and the justification; Tier-1 findings are not waivable (`ant-rdf@d71b34e:src/ant_rdf/models.py`; G-4). There is no stage and no stored batch state (D-1 section 7). Raw material is registered by content hash (`ant-rdf@d71b34e:src/ant_rdf/ingest.py`; G-14).
- **Writers.** The rule that only the CLI writes, and that ingest commits only after the ethnographer confirms, is held by the harness and by prose, not by the tool (`ant-rdf@d71b34e:.claude/settings.json`; G-11).

### Stability records

Thresholds (WP2 default 8, the ACE's to change): a release within 12 months, a commit within 6 months, an OSI-approved licence compatible with a public repository, one adopter beyond the authors. A candidate that misses one is marked, not excluded. Alternative E is a build and has no row. S is git, scored in the TS-4 stage; P, Q and R reuse the tools of A and B.

| Alternative | Released | Maintained | Licensed | User base | Accessed | Install |
|---|---|---|---|---|---|---|
| A | FAILS: no release and no PyPI package (404); one tag v0.1.0; version 0.2.0.dev0 | last push 2026-12-07 (pushed_at); latest commit on the default branch 2026-12-01; most recent issue 38 updated 2026-12-07 | FAILS: no licence file; the GitHub licence endpoint returns 404 | FAILS: no stars, no forks, no adopter beyond us | 2026-12-20 | n/a |
| B | FAILS for ant-rdf: no release, no tag, no PyPI package (404), version 0.1.0; rdflib 7.6.0 released 2026-02-13, five releases between 2025-09-19 and that date | last commit 2026-09-16 (ant-rdf); rdflib commit 2026-12-20 | code Apache-2.0, ontology CC0, docs CC-BY (three licence files); rdflib BSD-3-Clause; both permit a public repository | FAILS for ant-rdf: 3 stars, 2 forks, one author; rdflib 20,283,029 downloads in the last month | 2026-12-20 | `uv run --with rdflib==7.6.0 python -c "import rdflib"` |
| C | pyoxigraph 0.5.14 on 2026-12-09, 58 releases, last five 2026-08-30 to 2026-12-09 (pre-1.0) | last commit 2026-12-19; most recent issue 2133 updated 2026-12-19 | MIT or Apache-2.0, permits a public repository | 2,126 stars; 1,364,534 downloads in the last month; named sponsors including Zazuko and Field 33; third-party oxrdflib 0.5.0 (BSD-3) | 2026-12-20 | `uv run --with pyoxigraph==0.5.14 python -c "import pyoxigraph"` |
| D | eventsourcing 9.5.10 on 2026-12-11, 165 releases, last five 2026-12-09 to 2026-12-17; a 10.0.0b3 pre-release is also out | last commit 2026-12-17; most recent issue 318 updated 2026-12-17 | BSD-3-Clause, permits a public repository | 1,694 stars; 166,187 downloads in the last month; third-party extension packages for Django, SQLAlchemy and DynamoDB | 2026-12-20 | `uv run --with eventsourcing==9.5.10 python -c "import eventsourcing"` |
| S | git: latest stable tag v2.56.1 on 2026-10-23 and a v2.98.0-rc2 pre-release tag | pushed 2026-12-20 | GPL-2.0 (COPYING); use of the tool in a public repository is unaffected | 64,852 stars on the mirror; the standard tool of every repository here | 2026-12-20 | n/a |

**Stability verdicts.** A fails three of four facts: it is maintained and ours, with no release, licence or outside user; it is recommended or not on its other merits, and the study says so. B fails two for ant-rdf (released, user base) and passes four for rdflib, which carries the Turtle; its licence is clear. C and D pass all four (C is pre-1.0; D has a v10 beta in train). S passes all four.

### Considered and not scored

| Candidate | Why not scored | Source |
|---|---|---|
| TerminusDB 12.0.9 (2026-10-28, Apache-2.0) | A knowledge graph database with git-like branch, diff and merge of data, but a server (port 6363) and its own JSON-LD document model: it overlaps C and S and adds a service the base would have to operate | https://github.com/terminusdb/terminusdb |
| Dolt 2.8.6 (2026-12-19, Apache-2.0) | Git-style version control of SQL tables; a relational model, not a graph, and a SQL server for the tools | https://github.com/dolthub/dolt |
| Apache Jena TDB2 (Apache-2.0, active) | A JVM triple store, the same kind as C with a heavier runtime and no Python binding | https://github.com/apache/jena |

Revisit these if the ACE wants history of the store itself (TerminusDB, Dolt) and accepts a server.

### Spike: two clones moving a stage (R-10)

Evidence missing for D5 and for several cells of TS-2 was how git behaves when two clones each move a stage, for each way of holding process state, and whether SSH-signed commits attribute a write. One measurement, standard library and the real git and `ssh-keygen` on this machine, no installed package. Command: `uv run python docs/trade-studies/spikes/ts2-ts4/two_clones.py`. Output, quoted:

```
stage held in one state file (a field or a separate file), different stages: merge conflict, a person must resolve
stage held in one state file (a field or a separate file), same stage, different signer: merge conflict, a person must resolve
stage held in one state file (a field or a separate file), same stage, same signer: merged clean
one sorted triples file, one clone moves the stage and the other adds an unrelated record sorted next to it: merged clean
one sorted triples file, both clones change the same stage triple to different values: merge conflict, a person must resolve
status held as a field of each page, both clones set a status on different pages: merged clean
status held as a field of each page, both clones set a status on the same page: merge conflict, a person must resolve
one event per file, named by event, both clones move the stage from the same stage: merged clean; the projection then reads 3 events and finds 1 fork(s) (code against check)
one append-only log file, both clones append an event: merge conflict, a person must resolve
a binary store file (a quad store's data directory is of this kind), both clones change it: merge conflict, a person must resolve
SSH-signed commit by a key in the allowed-signers file: verifies
SSH-signed commit by a key not in the allowed-signers file: does not verify
unsigned commit: does not verify
```

Reading it: a state file, a sorted triples file and a status field on one page each turn two competing moves of the same value into a loud conflict, which is a safe failure; moves on different pages, or changes in hunks that do not touch, merge clean. Event files merge clean and leave a fork that only a check on the projection can see, so that check is a requirement of any event design. A binary store cannot be merged by git at all. Signed commits attribute and verify, but they attest a commit, not one move. It measures only git's merge and signature behaviour on small files; it says nothing about how any alternative performs, and an append-only record per move in B was measured only in its event-file form.

## Alternatives

### TS-2: the canonical store

| ID | Alternative | Version or commit | Kind |
|---|---|---|---|
| A | Markdown vault with derived graph (SCAT as it is) | scat-tools 0.2.0.dev0 at ae1ba7d | reuse as is |
| B | Deterministic Turtle per scope (ant-rdf as it is) | ant-rdf 0.1.0 at d71b34e, with rdflib 7.6.0 | reuse as is |
| C | Quad store, one graph per scope | pyoxigraph 0.5.14 (Oxigraph v0.5.14) | reuse as is |
| D | Event log with projections | eventsourcing 9.5.10, SQLite recorder | reuse as is |
| E | Event files in git with projections | own code over git and rdflib 7.6.0 | build |

The four seeds of D-1 section 9.2 (a Markdown vault with a derived graph, deterministic Turtle per scope, a quad store with a graph per scope, an event log with projections) are all kept. E is added so that a build alternative stands against the library D: it keeps the event idea and drops the library, at the price of our own projection code. It is honest to offer: nothing reusable gives events that merge as files in git. Alternative D is scored with the library's SQLite recorder, a file database with no service, which the persistence documentation lists beside PostgreSQL.

### TS-4: where process state lives (scored second, under the leading TS-2 alternative)

| ID | Alternative | Version or commit | Kind |
|---|---|---|---|
| P | Separate file (SCAT's `lifecycle.toml` as it is) | scat-tools 0.2.0.dev0 at ae1ba7d | reuse as is |
| Q | Fields in the record (SCAT's page `status` as it is) | scat-tools 0.2.0.dev0 at ae1ba7d | reuse as is |
| R | Records in the store (ANT's waiver records as they are) | ant-rdf 0.1.0 at d71b34e | reuse as is |
| S | Version-control history (signed commits and tags) | git 2.56.1 | reuse as is |

The four seeds are kept. They are scored as the primary home of the current process state; any of them may also keep S as an audit trail, which is why S is not merely an alternative but also a layer.

### What each alternative stores where (mission D-6)

| Alternative | Source content | Markdown cache | Canonical rendered model | Trajectory | Hard-wires SCAT's vault? |
|---|---|---|---|---|---|
| A | Hand-edited Markdown pages with frontmatter, accounts in the page bodies | The vault is the cache and the source in one | Built in memory on each call; a Turtle export only on request | Git history of the vault; `lifecycle.toml` moves in git | Yes: it is the vault, and every reader and check is written against it, so it hard-wires the vault unless D-6 justifies it |
| B | External material registered by content hash as a record; the file by reference | None read back: briefs and the wiki are Markdown compiled one way from the Turtle and never edited | Deterministic Turtle per perspective, byte-identical for the same model | Git history of the Turtle, append-only waiver files, CI regeneration diff | No: it does not hard-wire the vault; it fixes a file layout that the base would keep behind the store interface |
| C | Records in a source graph; blobs outside the store | Generated on demand from the graph, not stored | Quads in an on-disk directory, one graph per scope | None kept by the store: needs a committed N-Quads dump or a log beside it | No: it does not hard-wire the vault; the interface is quads and graphs |
| D | The payload of events (text added, revised) | A projection, rebuilt from the log | The projections, a read model derived from the log | The log is the trajectory | No: it does not hard-wire the vault; the interface is events and projections |
| E | The payload of event files | A projection written beside the events | A projection to deterministic Turtle, committed | The event files and git history | No: it does not hard-wire the vault; git is a transport, not an interface |

### Process state under each alternative (stage, statuses, signatures)

| Alternative | Where stage, statuses and signatures live | Attributable writes (review K5) | Two clones moving a stage (spike) |
|---|---|---|---|
| A | Stage in `lifecycle.toml`; statuses in page frontmatter; a signature is the `set_by` value | Commit authorship and `attributed_to` on narratives; a hand edit leaves no event | One state file: a conflict unless both moves are identical |
| B | No stage in ant-rdf; waivers as records in files per date and target; statuses are domain (G-9); a stage and signatures would be new process records in a graph or file of their own | Commit authorship and `waivedBy`; CLI is the only writer | A sorted file merges clean unless the hunks touch; two moves of one triple conflict (spike); moves written as appended records merge clean and leave a fork |
| C | A graph of its own for X_P | None in the store; needs a log or commit authorship | Binary store: cannot be merged, one clone wins by hand |
| D | Events StageMoved, StatusSet, Signed in the log | Every write is an event with actor and position | The SQLite recorder is a binary file, so two clones cannot merge it (spike); the log would need an export to files |
| E | Event files | One signed file per write | Merges clean, leaves a fork a check must flag |

## Criteria and weights

Gates: (1) the store can hold records of more than one scope with no bleed between scopes; (2) it runs as a library or files, with no network service for the base to operate. All five TS-2 alternatives pass both (A by one vault per scope), so no alternative is eliminated.

The weights are the analyst's proposals, each with its reason, and are the ACE's to change. The four D-6 qualities, UX, performance, verifiability and traceability, are criteria of their own (C5 to C8).

### TS-2 criteria

| ID | Criterion | Weight | Kind | Cites | Reason |
|---|---|---|---|---|---|
| C1 | Fit to SCAT behaviour | 0.13 | oracle | mission G3, mission R-4, mission R-11, X-38 | SCAT is the regression oracle, but the oracle is behaviour and not the file form, so it does not dominate |
| C2 | Fit to ANT needs | 0.14 | ant | mission G4, mission R-5, mission R-6, G-3, G-11, AC-3 | ANT forces the generality: scopes, n-ary records, waivers |
| C3 | Reuse, stability and maintenance | 0.12 | reuse | mission R-12 | reuse is the first answer where it serves |
| C4 | Reversibility | 0.10 | reversibility | D-1 input 19, mission R-12 | a canonical store is hard to undo |
| C5 | UX | 0.11 | other | mission D-6, mission G3 | a D-6 quality; the people who author are SCAT's users |
| C6 | Performance | 0.06 | other | mission D-6 | a D-6 quality; vault and case sizes are small today, so the least weight |
| C7 | Verifiability | 0.12 | other | mission D-6, mission R-3, mission R-9 | a D-6 quality; assembly checks and CI lean on reproducible output |
| C8 | Traceability | 0.12 | other | mission D-6, review K5, G-11, AC-7 | a D-6 quality; review K5 makes attributable writes a core requirement |
| C9 | No hard-wiring of the Markdown vault | 0.10 | other | mission R-7, mission R-1, mission D-6 | mission R-7 forbids hard-wiring unless D-6 justifies it |

### TS-4 criteria (scored in the second stage)

| ID | Criterion | Weight | Kind | Cites | Reason |
|---|---|---|---|---|---|
| D1 | Independence of the process factor X_P | 0.18 | other | mission R-11, D-1 input 19, X-38 | the ACE's OD-8 mandate: separate by default |
| D2 | Fit to SCAT behaviour | 0.14 | oracle | mission G3, mission R-4, X-1 to X-12 | the oracle reads status for requiredFrom and moves the stage |
| D3 | Fit to ANT needs | 0.14 | ant | mission G4, mission R-5, G-4, G-10, AC-4 | waivers and confirmations are process records |
| D4 | Attributable writes and signatures | 0.16 | other | review K5, review K3, AC-7, G-11 | only human roles attest, and every write is attributable |
| D5 | Two clones moving a stage | 0.12 | other | TS-4, review K5 | the case D-1 names; measured by the spike |
| D6 | Reuse and stability | 0.08 | reuse | mission R-12 | reuse first, but the placement is a small part of the cost |
| D7 | Reversibility | 0.08 | reversibility | D-1 input 19, mission R-12 | moving process state later should be cheap |
| D8 | Readability for a coupling check | 0.10 | other | mission R-11, X-1 to X-12 | a coupling constraint such as requiredFrom reads status through one interface |

## Scores and reasons

Scores are integers 1 to 5, higher better, each with its reason, produced by `ts2_ts4_scoring.py`.

### TS-2

<!-- scores:begin -->
| Criterion | Weight | A Markdown vault with derived graph | B Deterministic Turtle per scope | C Quad store, graph per scope | D Event log with projections | E Event files in git with projections |
|---|---|---|---|---|---|---|
| C1 Fit to SCAT behaviour | 0.130 | 5: it is SCAT: hand-edited pages, checks and a derived graph already pass SCAT's suite | 3: SCAT already exports its records as Turtle (rdf.py), so a mapping exists, but hand editing of pages is lost | 3: the same SCAT-to-RDF mapping loads into quads, but hand editing and the Markdown surface need an import loop | 2: SCAT's edit-by-hand practice has no analogue: every change would be a command that emits an event | 2: as D: SCAT's hand editing becomes commands that write event files |
| C2 Fit to ANT needs | 0.140 | 2: one vault is one graph, no scope partition (G-3), no n-ary record, writers not held outside the tool (G-11) | 4: it is ANT's own store: a file set per case and perspective, waivers as records; named graphs still deferred in ADR-0001 | 5: a graph per scope is native, which is the target ADR-0001 names, and SPARQL reads across scopes | 3: scope can be part of the stream, but no ANT practice is evented and the harness rule on writers is still ours | 4: one event file per write carries scope, actor and justification, and merges as plain files; no ANT practice uses it yet |
| C3 Reuse, stability and maintenance | 0.120 | 2: our own tool: no release, no licence file, no adopter beyond us, though maintained | 3: rdflib is mature and widely used, but ant-rdf has no release and one author, and a split licence set | 4: pyoxigraph is released, dual licensed, maintained and widely downloaded, but still pre-1.0 | 4: the eventsourcing library is released often, BSD-3 licensed and downloaded, but a v10 beta is in train | 3: built by us from git and rdflib: stable parts, but our code to own and no user base |
| C4 Reversibility | 0.100 | 4: Markdown pages are plain text any tool reads, and the derived graph is rebuilt from them | 4: standard RDF text that any store loads, so leaving costs a loader, not a rewrite | 3: a documented dump to N-Quads or TriG gives a way out, but data sit in an engine directory | 2: events, aggregates and upcasting are library shapes, so leaving means replaying into a new model | 3: events are small text files in git, so leaving costs a reader, and the projection code is ours to rewrite |
| C5 UX | 0.110 | 5: authors edit pages in an ordinary editor and read them in Obsidian, which SCAT's users do today | 3: diffs of sorted Turtle are reviewable and briefs are compiled to Markdown, but authoring is by the CLI only | 2: no file a person can open or review: every read and edit goes through tooling | 2: people see projections, not the record, and review needs a view built for it | 2: diffs of event files are legible, but a person reads state only through a projection we must also build |
| C6 Performance | 0.060 | 2: the server reads the whole vault afresh on each call and rebuilds the graph in memory | 3: rdflib parses all files into memory on each run, which is fine at case size and slow at large size | 4: an indexed on-disk store with transactional loads, though its own README says evaluation is not yet optimised | 4: a materialised projection with snapshots reads fast, and writes are appends | 3: the projection is rebuilt from files on each run unless cached, which is more code |
| C7 Verifiability | 0.120 | 3: checks run on every read, but the derived graph is written only on request and is not diffed in CI | 5: byte-identical output for the same model, enforced in CI by a diff of regenerated artefacts | 3: the dump is deterministic only if made so, and a binary directory cannot be diffed or merged in git | 4: replay from the log must give the same state, which is a test one can run, but the log is a database | 4: the projection is a pure function of the files, so it can be diffed against the committed form |
| C8 Traceability | 0.120 | 3: git history and a set_by field, and an attributed_to on each narrative, but a hand edit leaves no event | 3: every change is a commit of a readable diff and a waiver names who waived it, but writes are not events | 2: the store keeps current quads and no history, so attribution and trajectory need a second record | 5: every write is an attributable event with an actor and a position, which is review K5 stated directly | 5: one file per event, in git, signable, and every write is attributable by construction |
| C9 No hard-wiring of the Markdown vault | 0.100 | 1: it is the vault: every reader and every check is written against pages, frontmatter and links | 4: records are RDF files per scope, not pages: nothing in it is the vault, though it fixes a file layout | 4: the base would speak quads and graphs, with no file or page layout in its interface | 4: the base would speak events and projections, with no vault layout in its interface | 4: the base would speak events and projections, with git only as a transport |
<!-- scores:end -->

### TS-4, under the leading TS-2 alternative

<!-- ts4-scores:begin -->
| Criterion | Weight | P Separate file | Q Fields in the record | R Records in the store | S Version-control history |
|---|---|---|---|---|---|
| D1 Independence of the process factor X_P | 0.180 | 5: stage, statuses and signatures sit in their own file, a factor apart from every domain record | 1: status sits in the domain record, which is the mixing of X_D and X_P that OD-8 undoes (X-38) | 4: process records in a graph or file of their own, so the factors stay apart if the pairing keeps them so | 4: state lives outside the data in commits and tags, so the factors cannot mix |
| D2 Fit to SCAT behaviour | 0.140 | 3: stage is already a separate file in SCAT, but page statuses would leave their pages, a migration | 4: it is how SCAT keeps statuses; the stage would need a project record instead of lifecycle.toml | 3: the stage and statuses become records, and the oracle's behaviour is reproducible after a migration | 2: SCAT reads the stage from a file on each call; reading history on each call is a different mechanism |
| D3 Fit to ANT needs | 0.140 | 2: an overwritten file cannot hold append-only waivers; making it append-only turns it into the process records of R | 2: a waiver as a field of the finding's target is overwritable, not append-only, and mixes the factors | 5: it is ANT's own form: a waiver is an append-only record with its author, justification and expiry | 3: who confirmed is in history, but a waiver the engine must read is not a commit |
| D4 Attributable writes and signatures | 0.160 | 2: one set_by value is overwritten at each move, so the trail is only in history | 2: a status field holds a value, not who set it or why, so history must carry attribution | 4: each move is a record naming actor, time and reason, but a signature needs more than a name | 4: an SSH-signed commit by a listed key verifies and others do not (spike), but it attests a commit, not a move |
| D5 Two clones moving a stage | 0.120 | 4: the spike shows a loud merge conflict when both clones move the stage, which a person resolves: a safe failure | 4: the spike shows the same page conflicts loudly and different pages merge clean, a safe failure | 3: moves written as append-only records merge clean and leave a fork that a check must detect (spike); a rewritten triple would conflict loudly | 2: git merges two divergent commits without knowing they are two moves from one stage, so the fork is silent |
| D6 Reuse and stability | 0.080 | 4: TOML or Turtle with the standard library, and SCAT's lifecycle.toml is the worked example | 4: nothing new: frontmatter or Turtle fields that exist today | 3: needs our process record types on top of the store the study chose | 5: git is released, licensed, maintained and ubiquitous, and signing is documented |
| D7 Reversibility | 0.080 | 4: a small file, so moving its content elsewhere is cheap | 2: status is spread over every record, so moving it out means rewriting all of them | 3: records are data in the store, so they move with it, but the vocabulary is ours | 2: state derived from history cannot be rewritten without rewriting history |
| D8 Readability for a coupling check | 0.100 | 3: the coupling check reads two sources, records and the process file, behind one interface | 5: a coupling check reads the status beside the fields it governs, in one source | 3: a join across the process records and the domain records, in one store but two graphs | 1: a check would walk history to learn a status |
<!-- ts4-scores:end -->

## Result

### TS-2

<!-- result:begin -->
| Alternative | Weighted score | Rank |
|---|---|---|
| A Markdown vault with derived graph | 3.06 | 5 |
| **B Deterministic Turtle per scope** | **3.58** | 1 |
| C Quad store, graph per scope | 3.33 | 3 |
| D Event log with projections | 3.30 | 4 |
| E Event files in git with projections | 3.36 | 2 |
<!-- result:end -->

### TS-4, under the leading TS-2 alternative

<!-- ts4-result:begin -->
| Alternative | Weighted score | Rank |
|---|---|---|
| P Separate file | 3.34 | 2 |
| Q Fields in the record | 2.80 | 4 |
| **R Records in the store** | **3.62** | 1 |
| S Version-control history | 2.96 | 3 |
<!-- ts4-result:end -->

## Robustness

### TS-2

<!-- robustness:begin -->
Winner at the base weights: B Deterministic Turtle per scope.

One weight at a time (the weight of one criterion from 0.00 to 0.80 in steps of 0.001, the others rescaled in proportion); the winner from each weight on:

- C1 Fit to SCAT behaviour: 0.00 B; 0.31 A
- C2 Fit to ANT needs: 0.00 B; 0.31 C
- C3 Reuse, stability and maintenance: 0.00 B; 0.30 C
- C4 Reversibility: 0.00 B
- C5 UX: 0.00 B; 0.29 A
- C6 Performance: 0.00 B; 0.25 C
- C7 Verifiability: 0.00 B
- C8 Traceability: 0.00 B; 0.21 E
- C9 No hard-wiring of the Markdown vault: 0.00 B

Random weights (Dirichlet(1), 50000 draws, seed 0): A 13.0%; B 43.6%; C 18.6%; D 17.3%; E 7.4%.
Random score error (plus or minus 1 per cell, base weights, 50000 draws, seed 1): A 1.9%; B 52.7%; C 14.6%; D 12.8%; E 18.0%.
Both perturbed (50000 draws, seed 2): A 11.1%; B 35.5%; C 18.3%; D 18.7%; E 16.4%.

Most uncertain cell (B Deterministic Turtle per scope on C2 Fit to ANT needs), varied over 3 to 5:

| Score | A Markdown vault with derived graph | B Deterministic Turtle per scope | C Quad store, graph per scope | D Event log with projections | E Event files in git with projections | Winner |
|---|---|---|---|---|---|---|
| 3 | 3.06 | 3.44 | 3.33 | 3.30 | 3.36 | B |
| 4 | 3.06 | 3.58 | 3.33 | 3.30 | 3.36 | B |
| 5 | 3.06 | 3.72 | 3.33 | 3.30 | 3.36 | B |
<!-- robustness:end -->

### TS-4, under the leading TS-2 alternative

<!-- ts4-robustness:begin -->
Winner at the base weights: R Records in the store.

One weight at a time (the weight of one criterion from 0.00 to 0.80 in steps of 0.001, the others rescaled in proportion); the winner from each weight on:

- D1 Independence of the process factor X_P: 0.00 R; 0.36 P
- D2 Fit to SCAT behaviour: 0.00 R; 0.53 Q
- D3 Fit to ANT needs: 0.00 P; 0.05 R
- D4 Attributable writes and signatures: 0.00 P; 0.02 R
- D5 Two clones moving a stage: 0.00 R; 0.31 P
- D6 Reuse and stability: 0.00 R; 0.28 P; 0.33 S
- D7 Reversibility: 0.00 R; 0.28 P
- D8 Readability for a coupling check: 0.00 R; 0.36 Q

Random weights (Dirichlet(1), 50000 draws, seed 0): P 34.2%; Q 14.9%; R 47.6%; S 3.4%.
Random score error (plus or minus 1 per cell, base weights, 50000 draws, seed 1): P 22.2%; Q 1.1%; R 73.1%; S 3.6%.
Both perturbed (50000 draws, seed 2): P 32.6%; Q 15.8%; R 44.6%; S 7.0%.

Most uncertain cell (R Records in the store on D5 Two clones moving a stage), varied over 2 to 4:

| Score | P Separate file | Q Fields in the record | R Records in the store | S Version-control history | Winner |
|---|---|---|---|---|---|
| 2 | 3.34 | 2.80 | 3.50 | 2.96 | R |
| 3 | 3.34 | 2.80 | 3.62 | 2.96 | R |
| 4 | 3.34 | 2.80 | 3.74 | 2.96 | R |
<!-- ts4-robustness:end -->

### TS-4 under each runner-up TS-2 alternative

<!-- ts4-conditional:begin -->
Under TS-2 alternative E the cells that change are: R on D4 to 5. Totals: P 3.34, Q 2.80, R 3.78, S 2.96. Winner: R Records in the store.

Under TS-2 alternative C the cells that change are: R on D5 to 1; R on D8 to 4; R on D7 to 2; P on D8 to 2. Totals: P 3.24, Q 2.80, R 3.40, S 2.96. Winner: R Records in the store.
<!-- ts4-conditional:end -->

Robustness verdict: TS-2 is not robust: B leads at the base weights (3.58 against 3.36 for E) but wins only 43.6% of random-weight draws and 35.5% of draws with both perturbed; a weight above 0.31 on C1 or 0.29 on C5 puts A first, above 0.31 on C2, 0.30 on C3 or 0.25 on C6 puts C first, and above 0.21 on C8 puts E first, while the most uncertain cell (B on C2, 3 to 5) does not flip it. TS-4 is robust to its uncertain cell (R on D5, 2 to 4) and R leads under both runner-up TS-2 conditions (3.78 under E, 3.40 under C against 3.24 for P), but only 47.6% of random-weight draws, and a weight above 0.31 on D5, 0.36 on D1 or 0.28 on D6 or D7 puts P first.

## Assumptions about the other studies

These two studies are written in parallel; the assumptions are those of the D-1 seeds and are reconciled in `joint-consistency.md`.

| Other study | Assumed leading alternative | If another leads |
|---|---|---|
| TS-1 conformance engine | SHACL through an existing validator over an RDF graph (D-1 seed) | B, C and E hand the engine a graph directly; A and D hand it a derived graph. If a rule catalogue in code leads, nothing here changes, because the store interface is the same; the recommendation holds. |
| TS-3 serialization | Deterministic Turtle (D-1 seed) | It is B's native form and the dump form of C and E, so the score of B on C7 stands. If frontmatter with Markdown tables leads, A's UX and fit rise as an exchange form and B needs a converter for it, but the recommended store does not change; the exchange form would be separate from it. If another form such as JSON-LD leads, B still holds its Turtle files and the exchange form is derived. |

The recommendation changes under none of the leading alternatives of the other studies. If TS-3 leads with frontmatter plus Markdown tables **and** the ACE weights C1 or C5 above 0.29, A leads (see Robustness).

## Recommendation to the ACE

This is a recommendation, not a decision: the ACE decides, and records the decision in `WP2-decisions.md`.

### TS-2

| Alternative | Outcome | Why | Revisit trigger |
|---|---|---|---|
| A | not recommended | scores 3.06, last: it hard-wires the vault, has no scope partition and fails three stability facts; it leads only if the weight of fit to SCAT passes 0.31 or UX passes 0.29 | scat-tools publishes a tagged release with a licence file and an adopter beyond us, or ANT's scopes are dropped from the mission |
| B | recommended | highest weighted score, 3.58: byte-deterministic output, ANT's own form, scopes as files, no vault in the interface; it is not robust (see Robustness) | the largest ANT case takes more than 5 seconds to load in CI, or ant-rdf has no commit for 6 months |
| C | not recommended | scores 3.33: the native home of a graph per scope and the best reuse, but no file to review, no history and no merge in git | pyoxigraph releases 1.0, or the ACE accepts a committed N-Quads dump as the reviewable form |
| D | not recommended | scores 3.30: the strongest traceability, but SCAT's hand editing has no analogue and reviewers see projections | a pairing declares a rule that reads past events, or the ACE rules that every write must be an event |
| E | not recommended | scores 3.36, second: the same traceability in files that merge, but it is code we own and nothing yet uses it | the weight of traceability passes 0.21, or B's commit-level attribution is judged not to meet review K5 |

### TS-4, conditional on B

| Alternative | Outcome | Why | Revisit trigger |
|---|---|---|---|
| P | not recommended | scores 3.34, second: independent, and two moves conflict loudly (a safe failure), but an overwritten file cannot hold append-only waivers or a record per move; it leads if the weight of D5 passes 0.31, and under C it trails R by 0.16 | the weight of D5 is set above 0.31, or ANT's waivers are dropped from the mission |
| Q | not recommended | scores 2.80: it is SCAT's present mixing of the factors, which the ACE's OD-8 mandate undoes (X-38) | the ACE amends OD-8 to allow status in the record, or a SCAT regression test fails only when status is read from a source apart from the record |
| R | recommended | scores 3.62: process records in a graph or file of their own, append-only and attributable, as ANT already writes waivers; it keeps the factors separate and the coupling check reads them through one interface | two clones moving a stage produce a fork a check cannot detect, or a process record is edited rather than appended |
| S | not recommended | scores 2.96: signed commits attribute a commit and verify, but a check cannot read a status from history | the base holds only X_P and no store, or git's signing is withdrawn from the hosting |

**Consequences for another study or the mission.** (1) TS-3: B makes deterministic Turtle the store's own form, so the TS-3 exchange question is separable. (2) TS-1: B and E hand the engine a graph. (3) **Mission, an amendment candidate for the ACE (mission R-10):** under B SCAT's authors lose hand editing of Markdown pages, which the mission's definition of good ("SCAT's users notice nothing") names. D-6 contemplates a local Markdown cache; the study scored where records live, not an authoring surface, and could not score a Markdown cache that is read back into B. That is a candidate for a later study or an addition to the SCAT pairing, and it is the main reason A keeps a place. (4) **The ACE's OD-8:** R keeps process state and domain state separate by default and leaves the coupling (`requiredFrom`, the done guard) declared in the pairing, read by the base through one interface. (5) A tool-level finding (WP2 default 19): ant-rdf already holds a stable form of the pairing's process records, the waiver; no stable tool already does the coupling.

## Checks on this study

| Constraint | Checked by | Result |
|---|---|---|
| Tables equal the script output | `uv run python docs/trade-studies/ts2_ts4_scoring.py --check` | pass |
| Sections, alternatives, stability, criteria, evidence ids, scores, robustness, recommendation, sources, D-6 content | `uv run python docs/trade-studies/check_studies.py --root docs/trade-studies` | pass for this study |
| Spike reproduces the quoted output | `uv run python docs/trade-studies/spikes/ts2-ts4/two_clones.py` | pass |
| Lint | `uv run ruff check .` and `uv run ruff format --check .` | pass |
| Index `README.md` (R-13) | `check_studies.py` | pending: the index is U4b's file and does not exist yet, so the checker reports R-13 until it lands |

## Sources

All accessed 2026-12-20. Tags are the alternative ids of the TS-2 table; `general` is background to the whole study.

- [A] scat-tools@ae1ba7d:src/scat_tools/vault.py accessed 2026-12-20 - how a vault is read
- [A] scat-tools@ae1ba7d:src/scat_tools/mcp_server/stage.py accessed 2026-12-20 - the stage in lifecycle.toml with set_by
- [A] scat-tools@ae1ba7d:src/scat_tools/mcp_server/server.py accessed 2026-12-20 - the server reads the vault afresh on each call
- [A] scat-tools@ae1ba7d:src/scat_tools/rdf.py accessed 2026-12-20 - the Turtle export, written when called
- [A] scat-tools@ae1ba7d:contracts/lifecycle.md accessed 2026-12-20 - where the stage lives and that git keeps each move
- [A] https://api.github.com/repos/DynamicalSystemsGroup/scat-tools accessed 2026-12-20 - pushed 2026-12-07, no stars, no forks
- [A] https://api.github.com/repos/DynamicalSystemsGroup/scat-tools/license accessed 2026-12-20 - returns 404, no licence file
- [A] https://pypi.org/pypi/scat-tools/json accessed 2026-12-20 - returns 404, no package
- [B] ant-rdf@d71b34e:src/ant_rdf/serialize.py accessed 2026-12-20 - Pydantic to deterministic Turtle
- [B] ant-rdf@d71b34e:adr/0001-perspective-isolation-named-graphs.md accessed 2026-12-20 - named graph per perspective, deferred
- [B] ant-rdf@d71b34e:CLAUDE.md accessed 2026-12-20 - Turtle never hand-edited, CLI the only writer
- [B] ant-rdf@d71b34e:README.md accessed 2026-12-20 - records, tiers, CI regeneration
- [B] ant-rdf@d71b34e:src/ant_rdf/models.py accessed 2026-12-20 - the waiver record
- [B] ant-rdf@d71b34e:LICENSE-CODE accessed 2026-12-20 - Apache-2.0 for code
- [B] https://api.github.com/repos/mzargham/ant-rdf accessed 2026-12-20 - pushed 2026-09-16, 3 stars, 2 forks
- [B] https://pypi.org/pypi/rdflib/json accessed 2026-12-20 - rdflib 7.6.0, BSD-3-Clause, release dates
- [B] https://api.github.com/repos/RDFLib/rdflib accessed 2026-12-20 - BSD-3-Clause, pushed 2026-12-20
- [B] https://pypistats.org/api/packages/rdflib/recent accessed 2026-12-20 - 20,283,029 downloads in the last month
- [C] https://pypi.org/project/pyoxigraph/ accessed 2026-12-20 - 0.5.14, uploaded 2026-12-09, MIT or Apache-2.0
- [C] https://pyoxigraph.readthedocs.io/en/stable/store.html accessed 2026-12-20 - Store, named graphs, transactional load, dump to N-Quads and TriG
- [C] https://github.com/oxigraph/oxigraph accessed 2026-12-20 - RocksDB, sponsors, heavy development note
- [C] https://api.github.com/repos/oxigraph/oxigraph accessed 2026-12-20 - Apache-2.0, 2,126 stars, pushed 2026-12-19
- [C] https://pypistats.org/api/packages/pyoxigraph/recent accessed 2026-12-20 - 1,364,534 downloads in the last month
- [D] https://pypi.org/project/eventsourcing/ accessed 2026-12-20 - 9.5.10, uploaded 2026-12-11, features
- [D] https://eventsourcing.readthedocs.io/en/stable/topics/persistence.html accessed 2026-12-20 - SQLite recorder, notification log, tracking
- [D] https://github.com/pyeventsourcing/eventsourcing accessed 2026-12-20 - BSD-3-Clause, v10 pre-release, extensions
- [D] https://api.github.com/repos/pyeventsourcing/eventsourcing accessed 2026-12-20 - 1,694 stars, pushed 2026-12-17
- [D] https://pypistats.org/api/packages/eventsourcing/recent accessed 2026-12-20 - 166,187 downloads in the last month
- [E] https://raw.githubusercontent.com/git/git/master/Documentation/config/gpg.adoc accessed 2026-12-20 - SSH signing and the allowed-signers file
- [E] https://api.github.com/repos/git/git accessed 2026-12-20 - pushed 2026-12-20, 64,852 stars
- [E] https://raw.githubusercontent.com/RDFLib/rdflib/main/rdflib/compare.py accessed 2026-12-20 - canonicalisation of graphs, with its stated warning on degenerate graphs
- [general] https://api.github.com/repos/git/git/tags accessed 2026-12-20 - latest stable tag v2.56.1
- [general] https://raw.githubusercontent.com/git/git/master/COPYING accessed 2026-12-20 - GPL version 2
- [general] https://github.com/terminusdb/terminusdb accessed 2026-12-20 - knowledge graph database with version control
- [general] https://github.com/dolthub/dolt accessed 2026-12-20 - SQL database with git-style version control
- [general] https://github.com/apache/jena accessed 2026-12-20 - Apache Jena
