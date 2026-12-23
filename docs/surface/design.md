# The operating surface: design note

| | |
|---|---|
| **Deliverable** | WP6f D-2 (unit U3): the functions F-1 to F-14 mapped to surface operations and to the base's API, how the adapters are derived from the declarations, OD1's mechanism written, and the needs raised (`docs/surface/needs.md`) |
| **Status** | A design for the ACE to approve with the needs list. It decides nothing that the scope or the decision gate left to the ACE. Every choice beyond the scope is marked *(default U3-n)* and listed in section 15 for approval as one item |
| **Stands on** | `work-packages/WP6f-scope-of-work.md` (approved 21:30); `work-packages/WP6f-decisions.md` (the 21:30 approval and rulings, the 22:15 decision gate); `work-packages/MISSION-amendment-3.md`; the five decided studies in `docs/surface/studies/`; `docs/architecture/logical.md` (MX-n, IF-n, PH-n); `docs/contracts/` (PC-n, DC-n); `docs/user-testing/criteria.md` (UC-n) and `docs/user-testing/protocol.md` (sections 3 and 9); `notes/inputs/scat-in-practice.md` section 5 (the practice study); the base at `dev` `234ae76c` |
| **Not here** | Detailed requirements and code. Names of operations, modules and files are engineering's judgement inside the approved scope (scope default 1) and may be changed by the unit that builds them, keeping the mapping and the traces |

**Words.** X_D, X_P, trajectory, pairing, step, base and policy in the senses of `glossary.yaml`. Operating surface, operations layer, surface operation, adapter, instance, pairing version, snapshot, return, migration, staleness, build manifest, hosted form and local form in the senses of the scope's "Terms". Four words of this note only: an **installed pairing** is a pairing the operator has made available to a service, with what the surface needs beside its declarations (section 2.3); an **admission** is OD1's act (section 6); the **version ref** and a **conditional write** are TS-F2's (section 7); a **view** is the store as one surface operation sees it, pinned to one version (section 3).

**Rule for this note (scope G2, R-4, R-15 of the mission).** The sections that describe the surface name no stage, status, role, action, type or rule of any pairing. SCAT and ANT are named only as the worked instances and as examples, and each such passage says so.

## 1. What is already decided, and what each decision binds here

| Decision | Source | What it binds in this design |
|---|---|---|
| OD1 (a): starting, snapshot, return and migrate are admitted through MX-8's membership check and recorded in the trajectory; any base change by outcome (ii) | `work-packages/WP6f-decisions.md` 21:30 | section 6 |
| OD2 (a): a hosted service sets only the pairings its operator installed; makers assemble through the base API | 21:30 | sections 2.3, 4 (F-1) |
| OD3: the agentic instance runs in U12 if WP6b's entry is on `dev`, else in WP6e's first pass | 21:30 | section 14 |
| OD4: the surface lives in `packages/byoo-surface/` (Python package `byoo_surface`) | 21:30 | section 2 |
| Rulings: F-8 to F-10 are in; the X_P vocabulary study is WP6b's; "disposable" means no account and no charge; no assembly over a hosted service; UC-23's third case is not applicable where a pairing states no claims; UC-29's return compares state, not trajectory; D-13 candidates | 21:30 | sections 4, 6.4, 10, 12 |
| **TS-F2: store B.** A git repository behind the service, one version ref moved by a conditional `update-ref`; snapshots are tags; a return is a new commit carrying the tagged tree; keeps D-6 (iv-a) | 22:15 | sections 3, 7 |
| **TS-F1: one long-running OCI container with a persistent volume behind a reverse proxy that terminates TLS**; the provider is the chief engineer's | 22:15 | section 12 |
| **TS-F3: Q** (the MCP authorisation flow with an OpenID Connect provider behind it) for hosted use; **T** (actor from the environment or a flag) for local | 22:15 | section 8 |
| **TS-F4: A.** The official SDK as locked (`mcp` 1.30.0) on its low-level server, the imports of `mcp` in one module; B (2.x) the planned successor; SCAT's pin does not move | 22:15 | sections 2, 5 |
| **OP-1 ruled: a return restores the snapshot's state (X_D, stage, pairing version), keeps every X_P record and trajectory entry and adds one entry for the return; "a new commit carrying the tagged tree" applies to the state's files, never to the records store; U6's tests pin that nothing is lost across a return** | 23:01 | sections 6.2, 7.4, 14 |
| **TS-F5: W1 and X0.** rdflib's Turtle, a generic Markdown writer, a manifest with sha256 per output, a fresh folder swapped in whole; X1 (PROV-O) if WP6b's mapping is on `dev` when U10 starts; GSN dropped; P-Plan not used | 22:15 | section 10 |

Where a study left a point open (TS-F2's design constraint, TS-F3's findings, TS-F4's open point, TS-F5's open points), this note either meets it inside the decision or lists it as an open point in `docs/surface/needs.md`. It changes no decided study.

## 2. The architecture of the layer

### 2.1 Layers and the one dependency rule

```
  clients:  MCP client (agent or person)          person at a terminal
                 |  streamable HTTP or stdio            |  in-process, or as an MCP client
                 v                                      v
  adapters: byoo_surface.mcp  (U8)                 byoo_surface.cli  (U9)
                 \_____________________   ____________/
                                       v v
  layer:    byoo_surface.layer  (U4 core; U6 snapshot, migrate; U7 bulk, review, promote, staleness)
              |  catalogue | session and identity | operations | admission (OD1) | trials | refusals
              |                                          \
              v                                           v
  base:     byoo.assembly, byoo.step, byoo.tiers,     byoo_surface.stores (U5: the git store)
            byoo.records (public API only)            byoo_surface.export (U10, reads through the layer)
```

The rule *(default U3-1)*: an adapter calls the layer and nothing else (IF-4: "a front-end gates nothing"); the layer calls the base's public API and the store protocol it defines (section 3); a store adapter implements that protocol and is reached only through it; export reads through the layer. Nothing in the surface imports `src/byoo` private names (a leading underscore) or edits `src/byoo` (R-2). Nothing imports a pairing package: an installed pairing reaches the surface as an object handed to the registry lookup (section 2.3), so the import rule of R-4's vocabulary check finds none.

### 2.2 The module map

Inside `packages/byoo-surface/src/byoo_surface/`, split to match the scope's blast zones (unit table and "Blast zones, parallel safety"):

| Module | Holds | Unit | Base or library it uses |
|---|---|---|---|
| `layer/catalogue.py` | the derivation of the offered operations from a pairing's declarations (section 5) | U4 | `byoo.assembly.Pairing`, `byoo.process.ProcessOntology`, `Action`, `Attachment` |
| `layer/registry.py` | the registry lookup (scope default 4) and the installed-pairing form (section 2.3) | U4 | `byoo.assembly.check`, `assemble` |
| `layer/session.py` | a caller's session: the bound identity, the instance, a fresh view and a fresh step per operation | U4 | `ConcreteTool.step`, `Request` |
| `layer/identity.py` | the identity, the binding from identity to role (operator configuration), token claims to identity; no `mcp` import | U4 | none of the base (MX-2: the binding is outside the base) |
| `layer/operations.py` | the generic surface operations of F-1 to F-4 and F-11's trigger | U4 | `Step.trial`, `Step.land`, `Step.trajectory`, `Step.process_records`, the judge, `byoo.tiers.apply_waivers` |
| `layer/admission.py` | OD1's one routine (section 6); used by start (U4) and by snapshot, return, migrate (U6) | U4 | the judge, `byoo.step.judge.refuse_outside`, `TrajectoryEntry`, `ProcessRecord` |
| `layer/trials.py` | the trial table: a trial kept between the trial call and the landing call (section 3.4) | U4 | `Trial`, `Finding` |
| `layer/refusals.py` | one encoder of the base's refusals and of the surface's own errors (section 11) | U4 | `Refusal`, `StateSpaceRefusal`, `Rejection`, `AssemblyError` |
| `layer/store.py`, `layer/memory.py` | the store protocol (section 3) and the in-memory local store used by unit tests | U4 | `TrialPort`, `TrialCopy`, `state_version` |
| `layer/snapshot.py`, `layer/migrate.py` | F-8, F-9 over the admission routine | U6 | as `admission.py`; `byoo.assembly.check` for a revised pairing |
| `layer/bulk.py`, `layer/review.py`, `layer/promote.py`, `layer/staleness.py` | F-5, F-6, F-7, F-10 | U7 | `Step.trial`, `Step.land`, the batch view |
| `stores/git.py`, `stores/outside.py` | the git store of TS-F2 B (section 7) and outside-change detection (section 9) | U5 | `byoo.step.RecordsTrialPort`, `byoo.records.RecordStore`, `record_id`; the `git` program |
| `mcp/sdk.py` | **the only module that imports `mcp`** (TS-F4): the low-level server, the streamable HTTP and stdio transports, the token-verifier hook, and the client used by the command line's remote mode | U8 | `mcp` 1.30.0 |
| `mcp/server.py`, `mcp/__main__.py` | the catalogue rendered as tools, each call sent to the layer | U8 | `mcp/sdk.py` only |
| `cli/main.py` | the catalogue rendered as commands; local mode calls the layer, remote mode calls a hosted service through `mcp/sdk.py`'s client (section 5.4) | U9 | standard library argument parser (scope default 7) |
| `export/build.py`, `export/turtle.py`, `export/markdown.py`, `export/manifest.py` | W1 and X0 (section 10) | U10 | rdflib (locked), `byoo.records.to_turtle` |

Outside the package: `deploy/` (U11; section 12); `tests/surface/` (U4 to U12; the vocabulary test of R-4 runs over the package directory only). The installed-pairing modules for the worked instances are test fixtures in `tests/surface/` (U12) and the image's configuration in `deploy/` (U11), never in the package *(default U3-2)*.

**A risk to R-4 from ordinary words.** R-4 runs `scripts/check_vocabulary.py` over the package. Its `ORDINARY` list holds SCAT and ANT terms that are also English words (among them `review`, `index`, `report`, `fingerprint`, `merge`, `link`, `item`, `find`, `trace`, `code`, `evidence`), scanned in string values and declared names. Names this note uses would trip it: a module `layer/review.py`, a `git update-index` call or a `GIT_INDEX_FILE` variable, a fingerprint field, a symbolic link. Mitigation *(default U3-29)*: the units choose names outside that list (the review-flag module named for flags, inside U7's zone; the tree built with `git mktree` from the pinned tree's listing, so no index file is named; `sha256` or `digest` for fingerprints; the product's `current` pointer replaced by `os.replace` with no `link` name), and U4's brief carries the list so each unit runs the check from its first commit. If a word cannot be avoided, a per-word ruling is the ACE's (open point OP-13); the script and its lists are not edited by WP6f.

`mcp` is the only library the surface adds to its member's dependencies, and it is already locked as SCAT's optional extra; JWT verification uses `pyjwt[crypto]`, which `mcp` 1.30.0 already requires (`uv.lock`). So the decided set adds no new locked package; adding the workspace member and its dependency lines is on the ACE's word (scope, blast radius).

### 2.3 The installed pairing and the registry lookup

OD2 (a) makes a hosted service run only pairings its operator installed. The base's `Pairing` holds the declarations (process, domain, tiers, pair declaration, reader names). To operate one, the surface also needs what the pairing supplies as code beside them, which the base takes as arguments (`ConcreteTool.step(port, operations, guards=, enforce_deciders=, judge=, clock=)`). The layer therefore defines one plain form, the **installed pairing** *(default U3-3)*:

| Part | What it is | Required | Example in the worked instances (SCAT's on `dev`; ANT's on `dev` once WP6's U3 lands, its gate in progress, and the units that use them wait on that merge) |
|---|---|---|---|
| `pairing` | the base's `Pairing` | yes | SCAT's `PAIRING`, ANT's `PAIRING` |
| `operations`, `guards`, `enforce_deciders`, `judge` | what `ConcreteTool.step` takes | operations and judge yes | ANT's `OPERATIONS` and `cases.judge()` |
| `readers` | the reader functions, by the names `Pairing.readers` declares (PC-11) | when the pairing declares readers | SCAT's process readers |
| `name`, `versions` | the process entry's and the domain entry's names and versions (the pairing version, F-9) | yes | ANT's `NAME`, `VERSION` (its N-6) |
| `form` | the X_D codec: files of the store to the step's records and back (section 7.2) | no: the generic codec when absent | SCAT's page form; ANT's per-scope Turtle |
| `attributes` | the when-and-why attributes as the entry states them (R-7) | no | ANT's `ATTRIBUTES` |
| `waivers` | retired: the waivers in force (F-2, R-8) are read through the pairing's own waiver route (`tool.waiver_route()`); a bundle that still carries a `waivers` part is refused with `surface:not-installed` | no part | none |
| `marks` | which record types are working material, review flags or interpretations, and an interpretation's grounds (F-6, F-7, F-10) | no | the synthetic pairing (scope default 5) |
| `migrations` | from an earlier pairing version, the records under this one, with records held and their reasons (F-9) | no: records carried as they are | the revised copy of a real entry (R-14) |

Every part is data or a function the pairing supplies; the surface interprets none of them. The parts beside `pairing`, the operations and the judge answer needs the base's declarations cannot express (needs SN-3, SN-6, SN-7, SN-8 and SN-9 in `docs/surface/needs.md`). The registry lookup maps a name to an installed pairing. Until WP6b's registry plugs in it is filled from the operator's configuration, a list of `module:attribute` references read at service start, so the surface's code names no entry. An entry depends on the base only and exports a bundle of the base's own types, which the registry's descriptor names; one generic adapter on the surface's side (`layer/bundle.py`, `installed_of`) turns the bundle into the installed pairing, and refuses a bundle with a part missing or of the wrong type with `surface:not-installed` naming the part (the ACE's ruling, `WP6b-1-decisions.md` 02:57). At start the layer runs `byoo.assembly.check` on each installed pairing: an accepted one is offered; a refused one is listed with every reason, unchanged, and offered for nothing else (R-7).

## 3. The instance and the store protocol

### 3.1 What the layer asks of a store

The base asks a store for the trial port (IF-5 as `TrialPort`: `copy`, `version`, `replace`, `trajectory`, `process_records`). The layer asks for that and for five more things, all generic *(default U3-4)*:

1. **A view per operation.** `open(instance)` returns a view: a `TrialPort` pinned to the version it first reads. Its `copy()` reads the state at that version, and its `replace()` writes only if the instance is still at that version (a conditional write), else raises `VersionMoved` and writes nothing. One view serves one surface operation and is then dropped. A view also carries the **intent** of the operation it serves, set by the layer before the step or the admission runs and read by `replace()`: today the name of a snapshot tag to create with the commit, and whether the view is a batch view (section 7.3). This is the channel for what `replace(copy, records, entry)` cannot carry in its arguments *(default U3-27)*.
2. **The version and the digest.** The *version* is the value the step compares (`Trial.version`): it changes with every act, never repeats, and is the same for every writer (scope candidate need 2). The *digest* is the base's own `state_version(stage, records)` over X_D and the stage: equal for equal states. The version answers "has anything moved since I looked"; the digest answers "is this the same state" (R-13, UC-29 (iii)).
3. **Snapshots.** Create a named snapshot of a version (create-only, never moved); list them; read the state, digest and pairing version a snapshot holds.
4. **History.** The versions of the instance in order, each with the act that made it; the state at any version (PH-10).
5. **Side data that is not state.** The trial table (section 3.4), the instance's settings (its installed pairing and pairing version) and, for outside-change detection, the last version the surface itself wrote (section 9).

Two stores implement it: the in-memory store (U4, unit tests only; its version is a hash chain over the previous version and the act, so it never repeats) and the git store (U5, TS-F2 B; section 7). The local form uses the git store on a local directory, so local and hosted run the same store code and differ only in transport and identity (R-18, UC-4 (ii)) *(default U3-5)*.

### 3.2 One operation, one view, one step

Each surface operation that may change state builds, in `layer/session.py`: a view from the store; the step `ConcreteTool.step(view, operations, guards=..., enforce_deciders=..., judge=..., clock=...)` from the installed pairing; the `Request(action, actor, role, attachments, params, guidance_version)` with `actor` and `role` from the bound identity (section 8). The step is cheap to build (it holds the ontology and the port) and a fresh one per operation keeps one caller's view out of another's. Reads build a view and read through `view.copy()`, `Step.trajectory()` and `Step.process_records()`.

### 3.3 The conditional replace, and how its refusal reaches `STATE_CHANGED`

`Step.land` reads `port.version()`, computes, compares a given trial's version and then calls `port.replace(copy, records, entry)`; the two calls hold no lock between them, and `replace` takes no version (TS-F2, desk research 1 and its consequences). The design closes the gap without editing `src/byoo`:

1. The view pins the version at the first read of the operation (`version()` or `copy()`, whichever the step calls first; it calls `version()` first today) and `copy()` reads the state at the pinned version, never the live one.
2. `replace()` writes only if the instance is still at the pinned version: in the git store, by `git update-ref <ref> <new> <pinned>` inside one ref transaction (section 7.3). If the ref moved, or its lock is held by another writer, `replace()` raises `VersionMoved` and nothing is written. That is the `TrialPort` contract: "on any failure the state, X_P and the trajectory are left as they were and the failure is raised".
3. `Step.land` does not catch it, so it reaches the layer. **The layer then calls `Step.land(request, trial)` again, on a fresh view.** Now `port.version()` returns the new version. If a trial was given, its version differs, and **the step itself returns its own refusal, `StepRefusalKind.STATE_CHANGED`**, with the base's found, where, required and cause. The caller receives the base's object, unchanged (F-4, R-9, R-10, UC-3 (ii)).
4. If the ref had not moved (the update failed only on lock contention, TS-F2's "File exists" case), the re-run finds the same version and lands: a spurious failure becomes a retry, not a refusal.
5. If no trial was given (an action that is not plan-mode by default, PC-30), the base computes a landing on the state as it is at land; the re-run does exactly that on the new state, which is the base's own meaning of a landing with no trial. The layer re-runs at most three times *(default U3-6)*; if the ref still moves under it, the operation ends with the surface error `surface:busy` (section 11), which is not a refusal and claims no base kind.
6. On re-entry the step may refuse earlier in its order on the new state (for example a record's status moved, so the action is no longer admissible). That is the base's first refusal on the current state, and it equals what the base's step called directly would return (R-5).

Because every act makes a new version that never repeats (a commit id), a version cannot move away and back (no "ABA"): a return to a snapshot makes a new commit with a new id, so a trial made before the return is refused, as it must be. The cost is that a landing that changes only X_P (a waiver, a signature) also moves the version, so a second writer's trial made before it is refused as `STATE_CHANGED` where the in-memory port would have let it land. That is stricter, never looser, than PC-31 (open point OP-5 in `docs/surface/needs.md`). The gap and the options for a base change are need SN-1.

### 3.4 Trials between two calls

Over a remote transport the trial call and the landing call are two requests, perhaps hours apart (UC-2 (i) reads "trials not landed" on another day). The layer keeps each trial it issues in the store's side data (section 7.5), keyed by an unguessable handle, with the request, the bound actor and role, the time and the `Trial`'s fields *(default U3-7)*. A landing names the handle; the layer rebuilds the `Trial` and passes it to `Step.land`. The client never sends a trial's version, so a trial cannot be forged to satisfy PC-30's second act. A handle is not bound to the identity that made it: the base does not ask that the second act be by the trial's maker, and the surface adds no such rule (open point OP-9). Trials are not state: keeping or dropping one never moves the version (MX-9: a plan-mode run is not a step of the trajectory). A trial is listed as outstanding until it lands; one whose version is no longer the instance's is listed as stale.

### 3.5 After a write: the one hook

A service registers after-write observers on its surface: `Surface.observe(observer)`, where an observer is `observer(session, version) -> NotCurrent | None` (`layer/session.py`, `AfterWrite`). Every write of the layer (a landing with or without a trial, a waiver, start, snapshot, return, migrate, a whole set, a sign-off, a promotion, and the two acts that resolve an outside change) is made through a view the session opened (`Session.view()`, the store's own view, never wrapped). When the outermost public operation of the session returns, the session calls each observer once per version written, with the session (enough to read that version again through the layer) and the new version. An observer answers None when its product is current, or `NotCurrent(version, observer, reason, detail)`; one that raises is reported as a `NotCurrent` naming what it raised. The operation's result carries the reports in its `not_current` field, or beside an outcome that has none (`refusals.Answered`), and the write stands: this is U3-23's "the landing with the product reported as not current" (section 10.2). The exporter is such an observer; it does not wrap the store, so every capability of the store stays visible to the layer.

An observer that writes is a limit of the hook, not refused. A write it makes through the session it is handed is reported at that session's next operation, not in the result being settled. A write through a new session is settled there and calls the observers again; the nesting stops at `OBSERVER_DEPTH` (4) after-write calls, where the version is reported as `NotCurrent` with the observer `observer-recursion` and no observer is called. A failed operation that wrote before it failed (a migrate refused after its snapshot) still carries the reports of what it wrote.

## 4. The functions mapped to surface operations and to the base

Operation names are engineering's (scope default 1). The generic operations are the same for every pairing; "derived" operations come from the pairing's declarations (section 5). The unit is the one that builds the operation.

| F | Surface operations | Base calls (public API) | Store and layer | Unit |
|---|---|---|---|---|
| **F-1 Set** | `entries` (installed pairings, each accepted or refused with its reasons); `attributes <entry>` (the entry's when-and-why attributes as stated, R-7); `start <entry> --justification` (start an instance); local only: `assemble <module:attribute>` (OD2 (a)) | `byoo.assembly.check(pairing)` → `Outcome` (`reasons`, each a `Rejection` with its `RR-n`); `assemble(pairing)` → `ConcreteTool`; `byoo.step.judge.refuse_outside` through the admission routine | registry lookup; `admission.admit(start)` (section 6) | U4 |
| **F-2 Read** | `state` (stage, records, version, digest); `findings` (by tier, waived marked); `outstanding` (findings not waived, trials not landed); `trajectory` (in order, with the admission entries); `pairing-version` (made under, has) | `view.copy()`; the judge (`judge(copy, copy).after`); `byoo.tiers.apply_waivers` with `TierSet` from `ConcreteTool.tier_set()` and the installed pairing's `waivers`; `Step.trajectory()`, `Step.process_records()` | trial table; store history | U4 |
| **F-3 Trial and land** | derived: one operation per declared action, with `mode` `trial` or `land`, the action's declared attachments as named parameters and `params` (section 5); a landing names a trial handle when it is the second act. Waiving is the pairing's declared waiver action, landed like any other | `Step.trial(Request)` → `Trial` or `Refusal`; `Step.land(Request, trial)` → `Landing` or `Refusal`; `Request(actor, role)` from the binding | view per operation; section 3.3 for a moved version | U4 |
| **F-4 Refusals understood** | every operation returns the base's refusal whole; a `STATE_CHANGED` refusal carries, beside it, the acts landed since the trial (from history), so the writer sees what changed | `Refusal` (`kind`, `found`, `where`, `required`, `cause`, `detail`), `StateSpaceRefusal` (`findings`, `present`), `StepRefusalKind.STATE_CHANGED`, `Rejection` and `AssemblyError` | `layer/refusals.py` (section 11) | U4 |
| **F-5 Bulk trial and land** | `bulk-trial <set>`: each candidate trialled on the state at one version, nothing written, with which would land, which would be refused and why; `bulk-land <set>`: the set landed as one act, whole | `Step.trial` and `Step.land` per candidate on a batch view (section 7.3) | one commit holding every landing of the set, one conditional ref move (section 7.3); refused whole if any is refused, unless the process declares landing candidate by candidate (UC-20 (ii)) | U7 |
| **F-6 Review and sign-off** | `flags` (records the installed pairing marks as review flags, with category, record, before and after, from history); sign-off by batch is the pairing's declared action over `params["records"]`, derived | `Step.land` (the attestation's `over` names the action and its params, so the signature names the batch: `ProcessRecord.over`) | `marks`; export leaves flags out | U7 |
| **F-7 Promote** | `promote-trial`, `promote` over the pairing's declared promotion action and the `marks` that tell working material from the deliverable | `Step.trial`, `Step.land` (the person's act is PC-30's and PC-21's, by the base) | `marks`; export takes the deliverable only | U7 |
| **F-8 Snapshot and return** | `snapshot <name> --justification`; `snapshots`; `snapshot-read <name>` (version, digest, pairing version); `return <name> --justification` | the judge and `byoo.step.judge.refuse_outside` through the admission routine | `admission.admit(snapshot)`, `admission.admit(return)`; git tags (section 7.4) | U6 |
| **F-9 Versioned pairings and migrate** | `pairing-version`; `migrate-look <entry-version>` (records it would change, findings under the revision, records held or refused, nothing written); `migrate <entry-version> --justification` (snapshot first, then the admission) | `byoo.assembly.check` on the revised pairing; the revised pairing's judge and `byoo.step.judge.refuse_outside` | `migrations` of the revised installed pairing; `admission.admit(migrate)`; the report kept in the store (section 6.3) | U6 |
| **F-10 Staleness** | `stale`: items of the types marked as interpretations whose grounds changed after the item last changed (drifted) or are gone (orphaned) | none beyond reads | store history (section 7.6); `marks`; export marks them not current | U7 |
| **F-11 Produce and keep current** | `export` (rebuild now); `product` (the manifest and outputs of the current product); a rebuild after every act that moves the version, before the operation returns. `export` and `product` are offered by every surface that has a product folder, the folder `--export` names or else the one next to the store root (outside it); `product` states that folder and the files of the current product, a surface with no folder answers `surface:not-installed`, and one function attaches the exporter in the local and the hosted form. `export` writes files and no state, so MCP lists it with `readOnlyHint` false and `idempotentHint` true; `product` is read-only | `byoo.records.to_turtle` (records already Turtle), the declarations for names | `export/` (section 10) | U10 |
| **F-12 One rule on every path** | the same catalogue on the library, MCP and command-line paths; one identity in one role on each; `outside` (changes made outside the surface, section 9) | as F-3 | `stores/outside.py` | U4 (paths), U5 (outside), U8, U9 |
| **F-13 Identity** | every operation runs in a session holding a bound identity; `whoami` (the identity, role and whether it is marked as a test identity) | `Request(actor, role)`; PC-21 and PC-22 refusals come from the base, unsoftened | `layer/identity.py` (section 8) | U4, U8 |
| **F-14 Hosted or local** | every operation above over streamable HTTP (hosted) and over stdio or in-process (local) | as above | the same store code in both forms (section 3.1) | U8, U9, U11 |

Notes on the rows that the table compresses:

- **F-1, assembly.** On a hosted service there is no `assemble`: the scope's ruling (4) and OD2 (a). In the local form `assemble` takes a reference to a maker's installed-pairing object and returns `check`'s `Outcome` unchanged, every reason with its code and the line saying whether check 3 ran (`Outcome.note`). Starting an instance is an admission (section 6): the instance's first state is judged by the membership check, so a pairing that assembles but whose seed data is outside X does not start, and says why.
- **F-2, waived findings.** The base reports a finding as waived through `apply_waivers(findings, ledger, tiers, at=)`, over a `WaiverLedger`. A waiver landed through the step is a process record of the pairing's waiver action; which records are waivers, and which finding each names, is entry-side data today (need SN-6). The installed pairing's `waivers` part turns the landed records into the ledger. `apply_waivers` takes `byoo.tiers.Finding` (constraint, subject, tier), while the judge returns `byoo.step.Finding` (kind, id, record, tier, sense); the base has no mapping between them, so the installed pairing's `waivers` part also supplies it (ANT's entry does this in its own `report`; need SN-14). The surface never uses `ConcreteTool.waiver_desk()` to write, because that path appends to X_P outside the step (R-3, MX-1).
- **F-3, attachments.** The step checks attachments only at landing and lists the missing ones at trial (`Trial.pending_attachments`); the surface passes them through and adds no check of its own (IF-4).
- **F-5, set naming.** UC-20 (iv) asks that the import leave a trajectory entry naming the actor and the set. Each landing of the set is one `Landed` record with its actor; the set is the one commit that holds them all, and the `trajectory` read groups entries by the act that made them. Where the process declares an attachment naming a batch, it lands as declared. Whether a record-level name of the set is also needed is open point OP-10.
- **F-6, F-7, F-10, the marks.** The base has no declaration that marks a record type as working material, a review flag or an interpretation with grounds (need SN-8). The installed pairing's `marks` part says so; the surface lists, filters and exports by it, and holds no list of its own. Where no real pairing declares the needed acts, U7 shows them on the synthetic pairing (scope, "good enough").
- **F-10, the third case.** A claim no longer supported while its figures hold is judged only where a pairing states its claims; otherwise it is recorded as not applicable (ruling 5, 21:30; scope finding 1).

## 5. How the adapters are derived from the declarations (R-5, R-6)

### 5.1 The catalogue

`layer/catalogue.py` computes, from one installed pairing, a list of **operation specifications**: a name, a description, the parameters with their types, what it returns, whether it may change state, and its source (a declaration or the generic set). Both adapters render that one list, and nothing else *(default U3-8)*:

- **One operation per declared action** (`ProcessOntology.actions`), in declaration order. Its name is `act.<action name>`; its description is built from the declaration (its effect, the record types it writes, whether a trial is its default, the stage or status move it makes) with no surface wording about when to use it; its parameters are `mode` (`trial` or `land`), `trial` (a handle, for the second act), `params` (an object: `record`, `records`, `to`, and any other parameter the operation takes, handed through as the step hands them, PC-13), and one named parameter per declared attachment (`Attachment.name`), marked required or optional as `Attachment.requirement` says, with `lands`, `attests` and `person_only` stated in its description. An action of effect `READ` is derived the same way.
- **One read operation per reader the pairing supplies** (`Pairing.readers`, PC-11): `read.<reader name>`, which calls the reader function of the installed pairing over the state at one version and returns its answer. It writes nothing.
- **The generic operations** of section 4, under `surface.<name>`, the same for every pairing.

The prefixes keep a declared name from colliding with a generic one; an installed pairing whose action or reader name cannot form a valid tool name is refused at installation with the name and the rule *(default U3-9)*. The surface reserves no action name inside the pairing's namespace: admission acts are recorded under names that start with `@` (section 6.3), which no tool name and no command takes.

### 5.2 What the derivation must not do (risk 3 of the scope)

The schema describes and never gates. No parameter carries an enumeration or pattern that would let a client or the SDK refuse a value before the base sees it: the declared stages, statuses and roles appear in descriptions, not as constraints, so an undeclared move still reaches the base and comes back as its `undeclared-move` refusal (PC-8, PC-25). No operation is hidden, reordered by stage or offered by role: every declared action is offered to every bound identity, and the base refuses what is not admissible or not permitted (IF-4; practice study section 5 item 7: statuses stay affordances). The catalogue reads the declarations only, never the state.

### 5.3 Self-description (R-6)

`surface.describe` returns the catalogue as data: every operation with its parameters and returns, and, per entry, the attributes as stated. It is the same list the MCP adapter returns from `tools/list` and the command line prints from `describe --json`, so WP8 can render its reference from any one of them (amendment 4; scope inconsistency 8). `entries` and `attributes` list each accepted entry's seed names (the names `start --seed` takes); `describe` gives, for an act whose entry states a `params` table, the members of `params` its operation reads, each marked required or optional with one plain description, and checks none before the call.

### 5.4 The two adapters

- **MCP (U8).** `mcp/server.py` registers on the SDK's low-level server one handler for `tools/list` (the catalogue rendered as tools, input schemas from the parameters) and one for `tools/call` (the call turned into a layer operation with the session's identity). No tool is written per action and no decorator is used (TS-F4, "For U8"). Hosted: streamable HTTP behind the token hook of section 8. Local: stdio, identity from the environment (TS-F3 T). An instance's pairing is fixed while the service runs (OD2 (a)), so the tool list does not change after start.
- **Command line (U9).** `cli/main.py` builds subcommands from the same catalogue: `byoo-surface act <action> --mode trial ...`, `byoo-surface <generic operation> ...`. **Local mode** opens the instance in-process through the layer. In local mode `--store DIR` (or `BYOO_SURFACE_STORE`) opens the same git store the hosted form opens, at DIR (made when first written, so state persists from one command to the next); with no store root the store is in memory for the one process; a DIR that is a file, cannot be written, or holds anything but a store's own entries, and a missing `git` program, are refused as `surface:bad-arguments` or `surface:not-installed` before any command runs. **Remote mode** (`--service <url>`) is an MCP client of a hosted service through `mcp/sdk.py`: it reads the service's `tools/list` and renders the same commands from it, presents the bearer token it reads from the environment variable `BYOO_SURFACE_TOKEN` (no command of the command line gets, refreshes or stores a token: it is obtained elsewhere, and no authorisation flow is run by the client), and sends each command as a `tools/call` *(default U3-10)*. When the connection fails the error is the surface's own and names the cause, never the transport's exception group and never the token: no token set is `surface:bad-arguments` naming `BYOO_SURFACE_TOKEN`, a 401 or 403 is `surface:unbound` naming the variable and the status, and a service not reached (refused, name not found, closed, or no answer in time) is `surface:raised` naming the host and port and the cause's class, answering another status is `surface:raised` naming the status, and answering but not as an MCP service within 30 s is `surface:raised` saying so. So the command line reaches a hosted instance with only a client program and an identity (F-14), and one identity in one role is the same on both adapters and on the library path (F-12).

### 5.5 Checking the derivation

R-5's tests compare the offered set with the catalogue computed from the declarations, for SCAT, ANT and the synthetic pairing; rename, add and remove an action on a copy, and see the offered set follow with the package's `git diff` empty. The path tests run a request set under one identity and role through the library, the MCP adapter and the command line, and compare each outcome (landed or refused; kind, found, where, required) with the base's step called directly on the same store state.

## 6. OD1's mechanism: admission through MX-8, recorded in the trajectory

### 6.1 The routine

MX-8: "A model entering the base (a first load, or one edited outside it) is accepted into the trajectory only if it is in X". The base has no function for MX-8 (need SN-4); the layer composes it from the base's own membership check. `layer/admission.py` holds one routine, `admit(act, candidate, facts, justification, session, expected_version)`, and every admission goes through it:

1. **Bind.** The session's identity is bound to a role (section 8), and the operator's configuration grants that identity the instance capability for this instance (OP-2) *(default U3-11)*. Else the surface error `surface:not-granted`.
2. **Pin.** Open a view. If `expected_version` is given (the version the caller looked at: a migration look, a return's view of the state) and the view's version differs, the admission ends with the surface error `surface:version-moved` (section 11), with found (the two versions), where (the act and the instance) and required (a new look, or the act on the current version). It is the surface's own error, never a base kind: the base issues `STATE_CHANGED` only from `Step.land`, and R-9 compares only refusals the base itself made (need SN-4 records the gap). An act with no expected version (`snapshot`, `start`) does not refuse on a moved version: it re-pins and re-runs, as a landing does (section 3.3, at most three times, then `surface:busy`).
3. **Judge.** Run the installed pairing's judge (for a migration, the revised pairing's) as MX-4 does, with the state before taken as the empty state, `TrialCopy(stage="", records={})`, and the candidate as the state after. The admission's rule is then **refuse on any hard finding of the candidate** *(default U3-12; OP-3)*. `byoo.step.judge.refuse_outside("@" + act, judgement)` alone does not give that: it refuses only the hard findings that the state before lacked (`introduced`, DC-16), and a hard finding the empty state itself already has (a completeness rule that fails on no records, for one) is carried as `present` and does not refuse. So the routine refuses with `refuse_outside`'s `StateSpaceRefusal` (DC-16, `not-in-state-space`, the base's object, unchanged) when it returns one, and otherwise, if the candidate still has a hard finding (`present`), with the surface error `surface:not-in-state-space`, which lists those findings in the base's `Finding` form and says that MX-8 admits only a model in X. The candidate is admitted only when it has no hard finding at all.
4. **Record and replace.** Build one `TrajectoryEntry` (`action="@" + act`, `actor`, `role`, `decider=None`, `at`, `attachments=("justification", "admission")`, `findings=judgement.after`) and two `ProcessRecord`s of the same action: `justification` (the caller's words) and `admission` (the facts below, as canonical JSON). Call `view.replace(candidate, records, entry)`. The candidate, X_P and the trajectory then land together, whole or not at all (PC-31, PH-16), under the same conditional write as a landing. If the version moved, the outcome is as in step 2.

### 6.2 The four acts

| Act | Candidate (the X_D and stage that are admitted) | `admission` facts | Version and snapshots |
|---|---|---|---|
| `start` | the seed the caller names: the installed pairing's seed data read through its `form`, or empty | entry, pairing version made under, digest after | the first version of the instance |
| `snapshot` | the current state, unchanged | snapshot name, digest | a new version (the record), and the snapshot tag on it, in one ref transaction |
| `return` | the snapshot's X_D and stage, and its pairing version (which must still be installed) | snapshot name, the version it holds, digest before and after, pairing version before and after | a new version whose state equals the snapshot's (equal digests) |
| `migrate` | the records as the revised pairing's `migrations` part gives them (carried as they are when it gives none), minus the records it holds | revision (entry and versions before and after), digest before and after, counts and the report's fingerprint, the held records with their reasons | a snapshot is taken first (an admission of its own); then a new version under the revised pairing version |

A fifth use of the same routine, **admitting a change made outside the surface**, is MX-8's own second case ("one edited outside it"; PH-18). It is offered under the name `admit-outside` (section 9) and is open point OP-4, since OD1 names four acts.

**A return keeps the trajectory (OP-1, ruled 23:01).** A return's commit carries the tagged tree's **state** (X_D, the stage and the pairing version), keeps every process and trajectory record, and adds one entry for the return itself, with its actor, role and justification. "A new commit carrying the tagged tree" applies to the state's files, never to the records store (`work-packages/WP6f-decisions.md`, 23:01). Equality after a return is equality of state, not of trajectory (ruling 5, 21:30). U6's tests pin that no record of X_P or the trajectory is lost across a return.

**A migration holds, it does not drop.** Records the revised scheme cannot take, as the `migrations` part names them, are kept in the store beside the state (section 7.1, `held/`), each with its named reason, and listed in the report; X_P is never migrated, so every signature and waiver stays as it was, and one that names a constraint the revision no longer has is reported as no longer applying, with that reason (UC-29 (iv)). Without a `migrations` part, a revision the data does not satisfy is refused whole by the membership check, with its findings: the second of UC-29's two revisions is then shown as a refusal, which UC-29 (iv) allows ("lands whole or is refused"). The look (`migrate-look`) runs the same steps 1 and 3 on a view and writes nothing.

### 6.3 What lands where

| Place | What an admission puts there |
|---|---|
| **X_D and the stage** | the candidate (unchanged for `snapshot`) |
| **X_P** | two process records of the action `@<act>`: `justification` (the person's words, as the caller gave them) and `admission` (the facts of section 6.2). In the store these are the base's own `Attached` records (`byoo.step.records_port`), so `Step.process_records()` lists them |
| **The trajectory** | one entry: the base's `Landed` record with `action` `@<act>`, `by`, `role`, `at`, no decider and the judgement's findings. Its `seq` is numbered with the landings, so `Step.trajectory()` returns admissions and landings in one order. UC-29 (vi) asks that the migration be recorded "as a landing with actor, role and justification": it is, in the base's own form |
| **Beside the state, not in X** | the snapshot tag (section 7.4), the migration report and the held records (section 7.1), the instance settings (pairing version) |

No new record kind is added to the records store: every record an admission writes is of a kind in `STEP_KINDS`. The `@` prefix marks an admission in every read, and no declared action can take it, because the catalogue refuses an action name that is not a valid tool name (section 5.1) and the installation refuses a declared action whose name starts with `@` *(default U3-13)*. A pairing's own code that reads the trajectory and expects only declared actions would meet these entries; that is noted with need SN-10.

### 6.4 Who acts, in which role

An admission is made by a bound identity in its bound role, recorded as actor and role exactly as a landing is (MX-9, PH-8). No process ontology declares these acts, so the process's permissions cannot decide who may make them, and the surface does not borrow a process role's meaning to decide it. Who may is the operator's configuration (a capability per identity per instance), held with the role binding (section 8), as the binding from identity to role already is (MX-2, TS-F3 finding 1). A test identity's admission is marked as such, as any of its acts is (section 8.3). Whether an admission should also require a person role is not asked by the scope and is open point OP-2.

### 6.5 How R-3's test spies "through the step"

R-3: "No code path of the surface writes state, X_P or the trajectory except through [the step or MX-8]". The store has **one write entry**, `view.replace()`; a snapshot's tag, the version ref and the surface's own last-written ref (section 9) move only inside it, in one ref transaction. The test *(default U3-14)*:

1. wraps every view the store hands out so that each `replace()` call records its caller, and fails unless the caller is `byoo.step.Step.land` or `byoo_surface.layer.admission.admit` (the calling frame's code object is compared with those two functions' code objects);
2. for the git store, counts the ref moves before and after each surface operation (the version ref's history and the tags) and fails unless each ref move follows a recorded `replace()` call from one of those two callers, and every operation that made calls moved the ref at most once: one move per landing or admission, and one move for a whole bulk landing, whose `n` calls are the set's landings and whose last call alone commits (section 7.3); an operation whose calls all end refused or `VersionMoved` moves no ref;
3. runs every surface operation of the catalogue on SCAT, ANT and the synthetic pairing under the wrapper.

The reviewer's mutation probe (a surface operation that writes the store directly, or calls `replace()` from elsewhere) fails step 1 or step 2.

### 6.6 Why this is not process content

The mechanism adds no stage, status, role, action, type or rule to any pairing. The four acts are the same for every pairing and are not offered as actions of the process: the process's admissibility table, permissions and guards are not consulted, because these acts are not the process's (MX-3 applies to declared actions). What admits them is the membership check of the domain side, which the base already uses for any model entering it (MX-8), and the operator's grant, which sits with the binding outside the base (MX-2). What records them is the base's own trajectory form. A pairing that declares its own snapshot or migration action keeps it, offered and run as any declared action through the step.

## 7. The shared store: TS-F2 B

### 7.1 The repository

One bare git repository per instance on the service's persistent volume (bare, so there is no working tree an edit can dirty; F-12) *(default U3-15)*. The version ref is `refs/heads/state`. Each commit's tree holds:

```
form/        X_D in the installed pairing's form (section 7.2)
stage        the stage, one line (empty for a stageless process)
records/     the records store: one Turtle file per record, named by its id (WP5d's form)
instance     the installed pairing's name and the pairing version, made under and current
held/        records a migration held, each with its named reason
reports/     migration reports
```

A checkout of `records/` is a valid `RecordStore` directory, so the base's own verification and `check_since` read it unchanged (docs/records-store.md).

### 7.2 X_D in the pairing's own form

`TrialCopy.records` is a mapping of record names to plain data: its containers are exact `dict`, `list` and `tuple` values; a subclass of one, or a mapping that is no dict, is refused by its kind wherever the surface takes a caller's value, and none of its methods runs. The base has no generic writer of X_D in a pairing's form (need SN-3; TS-F2 "Assumptions", the design point it handed to U3). The installed pairing's `form` part is a codec: `read(files) -> records` and `write(records) -> files`, deterministic, and inverse on the records it writes (PH-11, PH-17). D-6 (iv-a) is kept this way: for the worked instances, SCAT's form is its pages and ANT's is its per-scope Turtle, byte for byte (these codecs are the installed-pairing fixtures of U12, outside the package). Where an installed pairing gives no `form`, the layer's generic codec writes one canonical JSON file per record (sorted keys, named by a hash of the record name) *(default U3-16)*. The git store takes the form of each instance from the installed pairing named in that commit's settings (the surface hands the store its registry's forms when it is built), so one store keeps each instance in its own pairing's form (the ACE's ruling of 01:14).

A codec owns only what it writes. Everything else in the state's files is kept verbatim and written back unchanged at every landing: a page's prose, a front-matter line whose value did not change (with its quoting and its place as written), a file that holds no record, and a Turtle statement the entry's reading does not take in (kept after the line `# kept as found`). A landing that would change a value the kept text also states, or write a record where a file that holds no record is kept (at the same path, or one that is the same under Unicode normalisation or case), is refused on one line naming the file, with nothing written; a kept part that cannot be kept (a file a file system would take for a record's folder, or for another file) is refused at admission on one line naming it, with nothing written and the state unchanged. A file that holds no record is kept rather than refused, as SCAT's own vault reader skips a file that is no page; a file the form cannot read (front matter that does not parse, Turtle that does not parse or is not UTF-8, a damaged exact copy, a relative IRI, which would be read against the service's working folder) is refused at admission on one line naming the file.

Reading a state file is bounded by two store settings: `file_bytes`, the largest state file (by default 16 MiB, 16777216 bytes), and `expanded_values`, the most values one page's record holds once its YAML aliases are expanded (by default 100000). A file past either is refused on one line that names the file, the limit, its value and the setting that raises it. The library gives them as `GitStore(root, file_bytes=..., expanded_values=...)` (or `set_limits`), and the command line and the MCP entry point read them from `BYOO_SURFACE_FILE_BYTES` and `BYOO_SURFACE_EXPANDED_VALUES`; each is a whole number from 1 to its largest (2^40 bytes; 10^9 values), and any other value is refused naming the setting or the variable. How deeply a read value nests (250 levels) is fixed, not a setting. A third store setting, `lock_wait`, bounds how long a reader waits on a ref lock another git process holds (by default 10 seconds, from 0 to 3600 seconds; 0 does not wait): the library gives it as `GitStore(root, lock_wait=...)` (or `set_limits`), the command line and the MCP entry point read it from `BYOO_SURFACE_LOCK_WAIT`, and a value out of range is refused naming the setting or the variable. The reader never reports a change made outside while a lock is held; refs that change under a read with no lock held are read again with no limit on the reads; a lock still held after `lock_wait` is refused on one line naming the lock file: "a landing is in progress or a git process stopped mid-move; if no git process runs, remove <file>". A landing whose ref transaction meets a ref lock, its refs not moved, is run again like one whose version moved, and when the lock is still held at the last of its three runs it is refused on one line naming the lock file with the same hint. A fourth store setting, `git_timeout`, bounds how long each git process the store starts may run (by default 60 seconds, above 0 up to 3600 seconds): the library gives it as `GitStore(root, git_timeout=...)` (or `set_limits`), the command line and the MCP entry point read it from `BYOO_SURFACE_GIT_TIMEOUT`, and a value out of range is refused naming the setting or the variable. A process still running when the limit passes is stopped by its own process id (asked to end first, so that git removes the ref locks it holds, and killed if it does not), and the read or the landing ends on one line naming the git command, with the refs as they were; a loop of folders under `refs/` can no longer hang a read.

### 7.3 A landing commit, built off the working directory

TS-F2's design constraint: the conditional ref update closes the gap only if each landing builds its tree off any shared working directory. In `view.replace(copy, records, entry)`:

1. **Records.** In a scratch directory private to this call, materialise `records/` of the pinned commit, open `RecordsTrialPort(RecordStore(scratch, Declaration(kinds=STEP_KINDS)))` and call its `replace(copy, records, entry)`: the base's own mapping writes the `SignOff`, `Participation`, `Attached` and `Landed` records, with their `seq`, and verifies the store as it appends. The files it added are the new records. This reuses the mapping as is, private method included, without importing it (need SN-5 for a public form).
2. **X_D and stage.** `form.write(copy.records)` and `copy.stage` give the files of `form/` and `stage`.
3. **Tree.** `git hash-object -w` for each new or changed file, then `git mktree` level by level from the pinned tree's listing (`git ls-tree`) with the changed entries replaced, records gone from X_D removed, and new records added (section 2.2, the vocabulary risk, is why no index file is used). Nothing in `records/` is ever removed or changed: the adapter refuses a tree that would (PH-9).
4. **Commit.** `git commit-tree <tree> -p <pinned>`, with the author set to the bound actor and the committer to the service, and a message naming the act.
5. **Conditional move.** `git update-ref --stdin` with one transaction: `update refs/heads/state <new> <pinned>`, `update refs/byoo/written <new> <pinned>` (section 9), and for a snapshot `create refs/tags/snapshot/<name> <new>`. Git locks every ref of the transaction and aborts it whole if one does not match or cannot be locked. Then: success, or `VersionMoved` with nothing changed but unreachable objects (removed by git's own garbage collection).

Only the writer whose transaction succeeds lands, so `RecordsTrialPort`'s `seq` numbering (the count of `Landed` records plus one) cannot be doubled (TS-F2's consequences). A snapshot's tag name reaches step 5 through the view's intent (section 3.1), set by the admission routine before it calls `replace()`.

**Bulk (F-5), with one write entry.** A batch view is pinned like any view, and its `replace()` is still the only write entry; what differs is what it does on each call *(default U3-28)*:

- **Bulk trial.** The candidates are trialled in the order given, on a batch view over the pinned commit `P`. The first is trialled by `Step.trial` with the view's `version()` at `P`. If it is not refused, the layer **applies that trial's `changes` and `stage` to the view's in-memory overlay, outside `replace()`** (an overlay is not the store: nothing is written and no ref moves), and advances the overlay's version to `<P>+1`, a value no commit can have. The next candidate is trialled on the overlay as it now stands, at `<P>+1`, and so on: after `n` candidates the overlay is at `<P>+<n>`. So each trial carries exactly the version it will meet at landing. Every trial of the set is kept, in trial order, with its handle.
- **Bulk land.** The landings run in the same order, on a fresh batch view pinned at `P` whose overlay starts empty. Each `Step.land(request, trial)` meets the version its trial carries; its `replace()` call, recorded by the spy (section 6.5) like any other, applies the copy, records and entry to the overlay and advances the overlay's version by one. Example: two plan-mode-by-default candidates A and B (PC-30). A is trialled at `P`, and its changes are applied to the overlay, now at `<P>+1`; B is trialled there, at `<P>+1`. At landing, A's `Step.land` finds `version()` = `P` = A's trial version and lands; its `replace()` moves the overlay to `<P>+1`; B's `Step.land` then finds `<P>+1` = B's trial version and lands. Had B been trialled at `P`, as an independent trial, the step would refuse B as `STATE_CHANGED` (`Step.land`, the version check), which is why the trial phase must advance the overlay. A trial made outside the set never carries a batch-local version, so it cannot land inside one.
- **The commit.** The last `replace()` of the set, marked by the view's intent as final, builds one commit from the overlay holding every landing's records, and makes the one ref transaction of step 5. If the real ref moved since `P`, the transaction fails, nothing is written, and the whole set meets `VersionMoved` as one landing does (section 3.3): every landing of the set is re-run on a fresh batch view, and the first plan-mode landing is then refused by the step as `STATE_CHANGED`. The scratch `InMemoryTrialPort` is not used for any of this: its `version()` is the base's `state_version` (`byoo/step/state.py`), which would not match the versions the landings compare.

**A refused candidate.** If a candidate is refused at trial, the trial phase stops there: the overlay is dropped, nothing is written, and the result lists the candidates that would land, the refused one with the base's refusal, and the ones after it as not trialled, since they would be trialled on a state that will not exist. If a candidate is refused at landing (the state the set was trialled on has changed under it), the overlay is dropped and nothing is written. Either way the set lands whole or is refused whole (F-5, UC-20 (ii)). Where the process declares landing candidate by candidate, each candidate is instead its own trial, view and commit, and the result says which landed. So R-3's count holds: each `replace()` call is recorded, and one bulk landing is one ref move.

### 7.4 Snapshots and returns

A snapshot is the tag `refs/tags/snapshot/<name>`, created in the same transaction as the commit holding the snapshot's admission record, never moved or deleted by the surface (a `create` fails if the name exists). Reading it gives the commit (its version), the digest of its state and its `instance` file (the pairing version). A return's admission takes the tag's `form/`, `stage` and `instance` into the candidate and keeps the current `records/` (section 6.2).

### 7.5 Side data

Trials (section 3.4) are blobs under `refs/byoo/trials/<handle>`; the surface's last-written version is `refs/byoo/written`. Neither is reachable from the version ref, so neither is state and neither moves the version. Exports are not in the repository (section 10).

### 7.6 History for staleness and context

`git log --first-parent refs/heads/state` gives the acts in order. For F-10, the layer reads, for each record of a marked interpretation type, the last act that changed it and the last act that changed or removed each of its grounds; a ground changed later is drift, a ground absent is orphaning (UC-23's first two cases). This uses git's history and needs no fingerprint written into the records by the pairing *(default U3-17)*. The same history gives a `STATE_CHANGED` refusal its context: the acts between the trial's version and the current one (section 4, F-4).

### 7.7 One writer instance

The decided hosting category runs one service container per volume (TS-F1). Writes from that process are kept apart by the conditional move as much as by the step; a command line in local mode on the same repository (an operator's maintenance) is kept apart by git's ref lock in the same way. More than one service instance needs a file system shared by all of them, which is TS-F2 B's stated cost and its revisit trigger. The layer holds a per-instance lock around a landing inside one process to avoid needless retries *(default U3-18)*; correctness does not depend on it, and R-10 runs both the two-client case through one service and the two-process case on one repository.

Backup is a scheduled push of the repository, every ref included, to a remote the chief engineer names; it is his step in the readiness record (section 12). The performance trigger is TS-F2's: a commit per landing over 2 s at ten times the largest real instance.

## 8. Identity at the surface: TS-F3 Q, with T locally

### 8.1 Hosted: Q

The MCP adapter is an OAuth 2.1 resource server (TS-F3, recommendation). `mcp/sdk.py` hands the SDK's bearer middleware a `TokenVerifier` over the service's token hook and publishes the RFC 9728 protected resource metadata naming the configured issuer; a request with no token, a token the hook does not verify, or a token issued for another resource is refused with the transport's 401 and its `WWW-Authenticate` header naming that metadata. The `Bearer` scheme is read in any case, and a token anywhere but the `Authorization` header (a query string, a cookie, another header) is never read. The hook runs in a worker thread, off the event loop.

**The token hook** is, by default, the built-in verifier `mcp/oidc.py` (`Verifier`), which verifies the provider's signed access tokens with PyJWT and its `cryptography` backend; nothing in the surface computes a signature. (The note first placed this verification in `layer/identity.py`; it sits in the adapter, beside the transport that carries the token, and the layer still does the binding.) A token is accepted only when every check holds, and any doubt refuses it (fail closed):

- at most 16 KiB long, checked before it is parsed;
- the header's algorithm in the allow-list, RS256 and ES256 only: `none` and every HMAC algorithm are refused, so a token signed with the provider's public key as an HMAC secret never verifies; no critical header (`crit`), since the surface implements no extension;
- a key id (`kid`) found in the provider's published key set, fetched from the configured key set URL or, with none, from the `jwks_uri` of the issuer's discovery document (which must name the same issuer); a `jku`, `x5u`, `x5c` or `jwk` in the token's header is never read or fetched; keys in the set that are not RSA or EC signing keys (a symmetric `oct` key, say), or whose stated algorithm does not fit their type, are ignored; the key must be of the algorithm's family (PyJWT's own key typing refuses a mismatch as well);
- the signature; `iss` equal to the configured issuer; `aud` the surface's resource URL, or a list holding it (the check the SDK's default verifier lacks, TS-F3 and TS-F4); `exp` present and not past, `nbf` not ahead, each within a leeway of 30 s; `exp`, `nbf` and `iat`, when present, numbers (a numeric text or a boolean is refused);
- a non-empty `sub`.

The key set's time to live is 600 s (`KEY_SET_TTL`, fixed in code). An unknown key id, or a set past its time to live, starts a fetch, but at most one fetch starts in any 60 s (`REFETCH_GAP`, fixed) whatever its outcome, so a flood of tokens with made-up key ids costs the provider at most one request a minute. Only the refresh is serialised, and nobody waits on it: a token whose key id is unknown while a refresh is in flight is refused at once, and a token whose key is held is verified at once; past the time to live it starts the refresh in the background. A failed fetch keeps the held keys, which still verify while the provider cannot be reached for a grace past the time to live: 900 s by default (`KEY_GRACE`), set by the operator with `BYOO_SURFACE_KEY_GRACE_SECONDS` from 0 upward, where 0 fails closed as soon as the time to live lapses. With no keys ever fetched, or past the grace, every token is refused (the trade-off is stated in section 12.4). A fetch is https (or http on the local host), follows no redirect, reads at most 1 MiB, and is cut at an overall deadline of 5 s from the name lookup to the last byte, however slowly the provider answers.

From the verified claims the hook takes the issuer and the subject together (a subject is unique only within its issuer, and the binding is keyed on both; one service trusts one issuer), the client the token was issued to (`azp`, else `client_id`) and the test marker (section 8.3). Roles never come from the token: the client never names a role, and the binding gives it (section 8.2). An operator may name a hook of their own (`BYOO_SURFACE_TOKEN_HOOK`, `module:attribute`) in place of the built-in one, a provider with opaque tokens say; it returns the same `Verified` claim.

**Test identities in the hosted form.** The hosted entry point refuses, as an unverified token, a claim marked as a test identity unless test identities are allowed (`BYOO_SURFACE_TEST_IDENTITIES`), and allowing them needs a resource URL whose host is a name reserved for tests or the local machine (`localhost`, a loopback address, a name under `.test`, `.localhost`, `.invalid` or `.example`); the service then starts with a warning line. A hosted service on a real name cannot accept a marked token, by setting or by accident.

**Hosts and origins.** Every request but the readiness route (its path exactly, with no query) is held to the allowed hosts and origins by the SDK's DNS-rebinding protection (`TransportSecuritySettings`), before any token is read: another `Host` is refused with 421 and another `Origin` with 403 (a request with no `Origin` passes), and so is a request with more than one `Host` (the HTTP server's 400) or more than one `Origin` header (403). Hosts and origins are compared without case, a name in its IDNA form (so an internationalised resource is answered under both its spellings), their ports read by one function for both (digits only, no sign and no leading zero), and the default port of the resource's scheme (443 for https, 80 for http) is the same as no port; any other difference is refused, and an Origin holding anything an origin does not (a path, a query, a fragment, a user or an empty port) is refused whatever it names. Unset, the only host answered is the resource URL's own and the only origin its own origin, as the URL parser reads them (`oidc.url_host`); nothing else, loopback included, is answered unless configured.

**Readiness.** `GET` and `HEAD` of exactly `/healthz`, with no query, read no token and answer whatever `Host` is sent; the same path with a query string is host-checked, and a token sent with it is passed to the hook, but the route answers readiness whatever the hook decides. The token hook is never called for the exact path, whatever `Authorization` header is sent. The answer is an empty body: 200 while the store answers for the instance, 503 when it does not (the store's root gone or not writable, a started instance gone, the store raising, the store answering `surface:busy` because another process still holds a ref lock of the instance's repository after the store's wait on it, or `surface:raised` because the service cannot read the repository's ref folders). The lock file is named in the log only, never in the answer. Every other surface error of the store, an outside change for one, is still an answer. The service holds no lock of its own while it serves; a lock its own landing holds is waited for and is not busy. The probe's read runs in a thread of a limiter of its own, at most 4 reads at once; while 4 are under way a probe is answered 503 at once. A read is held to a fixed 15 seconds, longer than the store's default wait on a lock, and has no setting. A token hook that blocks, tool calls that take long (run off the event loop, one at a time, on a limiter of their own) or a store that does not answer never make the route late or hang. It is the same whatever token or `Host` is sent to the exact path, carries no header but its length and date (the service sends no `Server` header), names no version, pairing, path or identity, and reads the store without writing it.

### 8.2 The binding (MX-2, PH-13)

The binding is operator configuration, read at service start: per instance, entries of issuer and subject, the clients each subject may use, the actor identifier to record, the role in the pairing's process, the capabilities (section 6.4) and whether the entry is a test identity *(default U3-19)*. A verified token whose subject has no entry, or whose client is not one its entry allows, is refused with the surface error `surface:unbound` before any operation runs; this is how one identity cannot act as another, and how a person's token presented by an agent's client is refused (UC-3 (i), TS-F3). A bound identity's role goes into every `Request`; what that role may do is then the base's: a machine role attempting a person's act is refused by the base (PC-21), and the surface neither pre-empts nor softens it (R-11). Role assignment stays operator configuration under every identity category (TS-F3 finding 1); whether it should be a governed act of the instance is open point OP-7.

### 8.3 Test identities

The test provider of the disposable environment (section 12) sets a marker claim on the tokens it issues; the hosted provider never sets it (a step in the readiness record, TS-F3 finding 2). A token with the marker is accepted only for a binding entry marked as a test identity, and the actor it records is written `synthetic:<identifier>`, so every landing, signature, waiver and admission it makes carries the mark into the trajectory and the product (R-11; protocol section 3, rules 1 to 3) *(default U3-20)*.

### 8.4 Local: T

Locally (stdio MCP or the command line in local mode) the actor comes from a flag, then the environment, as the records command does (`byoo.records.command`); the role comes from the same binding file, under the issuer `local`. T cannot stop one local user typing another's name, so the local form is a single user's (TS-F3: never for the hosted form). In the local form with no binding file the actor (`--actor`, `BYOO_ACTOR`, else the operating-system user) is bound on any instance in the person roles of the pairing it runs under, with the operator's grant including `admit-outside` and `return`, and `entries`, `attributes` and `describe` read the installed pairings with no identity; a binding file given replaces this entirely, and the hosted form never defaults an identity. With no binding file one person holds every person role of the pairing, so separation of duties needs a binding file; the log records the role each act was made in, and a local actor's name is not checked.

### 8.5 One identity on every path (F-12)

The library path takes a session built from a bound identity; the MCP adapter builds it from a verified token; the command line builds it locally from T, or remotely by signing in to the hosted service as an MCP client (section 5.4). The same subject meets the same binding entry on each path, so the same request goes to the base as the same `Request(actor, role)`, and is recorded identically (R-11, UC-28 (i), WP6d review F-3).

## 9. Outside changes (F-12, R-17)

A change to the stored content that the surface did not make is detected at the next read and reported, and is never accepted unreported *(default U3-21)*:

- **A moved version ref.** Every surface write moves `refs/byoo/written` with the version ref, in one transaction (section 7.3). Each view compares the two when it opens. If the version ref is elsewhere, a commit was made or a ref moved outside the surface: the operation reports `outside-change` with the commits involved and their claimed authors, and every operation that would write is refused with that report until one of two acts resolves it: `admit-outside` (the admission routine judges the outside state by MX-8 and records it, actor and role being the operator who admits it, with the outside commits named in the `admission` facts) or `return` to the last version the surface wrote.
- **An altered or removed record.** Each read checks the record files of `records/` against their names (`byoo.records.record_id`), and `RecordStore.check_since` against the last surface-written version finds a record removed or changed. Either is reported the same way.
- **A moved or deleted snapshot tag.** Each snapshot's admission record names its tag and version; a tag that no longer matches is reported.

So an outside change enters the trajectory only through MX-8, as PH-18 asks. Since the repository is bare and lives on the service's volume, an outside change needs access to that volume; R-17 tests it on the local and the shared store.

## 10. Export: TS-F5 W1 and X0

### 10.1 What is built

After every act that moves the version, before the operation returns, the layer asks `export/build.py` to build the product of the new version (F-11, R-16):

- **The build reads one version.** It reads the commit's tree once (an immutable read at one stated version), through the layer: the state, the process records, the trajectory, the findings with waivers applied, the stale items and the marks.
- **Turtle** (`product.ttl`): the records of `records/` as they are (already Turtle, `byoo.records.to_turtle`), the X_D records rendered generically in byoo's own terms from the domain declaration (record, type, fields, references, status), and a header stating the version, the digest and the pairing version; serialised by rdflib as TS-5 decided (W1). Statuses are stated as they are. Items the `marks` part makes review flags or working material are left out; stale items are stated as not current.
- **Markdown** (`product.md`): written by the surface's own writer, generic over the base's record kinds and the declarations, with every displayed name read from the declarations: the records by type; the findings by tier, waived ones marked; and per landing the action, actor, role, time and the justification or signature (UC-1c, UC-13). Admissions appear in the same list under their `@` names.
- **The manifest** (`manifest.json`): the version, the digest, the pairing version, the form of each output and its sha256. No build time is written into any output or the manifest, so the same version gives the same bytes *(default U3-22)*.

### 10.2 Kept current, and whole

Each build writes to a fresh folder `builds/<version>/` on the volume, outside the repository, and swaps in whole by replacing the symbolic link `current` with one call (an atomic rename). A failed build leaves `current` as it was. The landing has already committed when the build runs, so a failed build does not undo it: the operation returns the landing with the product reported as not current and the reason, and the next act or `export` rebuilds (UC-26: nothing partial is presented as whole) *(default U3-23; OP-11)*.

### 10.3 The further form

The exporter has one extension point: a function from the records at a version to a graph, run in the same build and fingerprinted in the same manifest. If WP6b's X_P mapping is on `dev` when U10 starts, X1 (PROV-O) plugs in there; otherwise it is a D-13 candidate (22:15). Until then a test checks that the PROV-O namespace is not used (TS-F5, "For U10"). GSN and P-Plan are not used (22:15).

## 11. Refusals and the surface's own errors (F-4, R-9)

`layer/refusals.py` encodes every outcome for both adapters with one function *(default U3-24)*:

- **A base refusal** (`Refusal`, `StateSpaceRefusal`, a `STATE_CHANGED` refusal, an assembly `Rejection`) is encoded field for field: kind (its string value: the ten PC-25 kinds, `not-in-state-space`, `state-changed`), found, where, required, cause and, for a domain refusal, its findings and present findings; a rejection's `RR-n` code. Nothing is reworded, merged or dropped. `detail` is passed as data. In MCP a refusal is a successful tool result whose content is the refusal, not a protocol error, so a client cannot mistake it for a transport failure; on the command line it prints the four parts and exits with a status that says "refused", distinct from success and from error.
- **A surface error** is the surface's own and is never given a base kind: `surface:unbound`, `surface:not-granted`, `surface:busy`, `surface:version-moved`, `surface:not-in-state-space`, `surface:unknown-instance`, `surface:not-installed`, `surface:unknown-snapshot`, `surface:snapshot-exists` (a snapshot name already taken, whether the layer or the git store finds it), `surface:outside-change`, each with found, where and required in the same form (MX-7's form, PH-14) and a code in its own namespace. The transport's own refusals (401 or 403 for a missing or invalid token) stay the transport's.
- **An omitted parameter.** A member of an action's `params` that the action's operation reads and the request omits is refused as `surface:bad-arguments`, naming the member and the operation, never as `surface:raised`, which stays for the pairing's code raising on a value the request gave.
- **An omitted `record` or `to`.** A status change or stage move proposed without its `record` or `to` raises `MissingParam`, a `ValueError` carrying `param` and `action`; the surface refuses it as `surface:bad-arguments` like any omitted parameter.

R-9's test compares each encoded refusal with the base's own object, field for field, on both adapters.

## 12. Hosted first: deployment and the disposable environment (TS-F1, R-18, R-21)

### 12.1 The deployable service (U11, `deploy/`)

One OCI image: Python 3.12 with the workspace installed from `uv.lock`, the `git` program, and an entry point that serves the MCP adapter's streamable HTTP app on one port *(default U3-25)*. It is configured by environment only: the entry point `python -m byoo_surface.mcp` reads every setting from its environment variable (section 12.4), and its options exist for local use and tests; an option, when given, wins over its variable, and the variable over the default. The hosted form (`BYOO_SURFACE_HTTP=1`) needs the store's root on the persistent volume, the installed-pairing references, the binding file, the provider's issuer and the surface's resource URL; the key set URL, the allowed hosts and origins, the bind address and the port are optional. A missing or unsafe setting (a URL that is not https, a test-identity setting on a real name, a local actor; with test identities off, a resource, issuer or key set URL whose host is empty or reserved for tests and examples, section 12.4) stops the service before it serves, with one line naming the setting and exit status 2 (an instance not started with no pairing named, or an empty one, is the entry's setting, not the instance's), and before anything is made on disk (the store's root is made only once the service is built): it never starts unauthenticated. The line written at start names the instance, the resource, the issuer, the bind address and the hosts answered, and never a token or a credential (a URL's user and password are dropped). The installed pairings are `module:attribute` references; the operator module (`mcp/operator.py`, `installed`) is the one place the registry's own descriptors of installed pairings will be read once the registry offers them. The binding file is the command line's JSON format, with two optional fields for the hosted form: `issuer` (default the service's issuer) and `clients`. The container's health check can use the readiness route `/healthz` (section 8.1). A server that cannot take its address ends with `cannot serve on <address>`; one whose application failed to start (its lifespan raised) with `cannot start: the application's startup failed`: each one line, exit status 2, nothing of what failed. The image holds no provider SDK, so moving between a virtual machine, a platform with a volume and self-hosting is a redeployment of the same image (TS-F1). TLS is terminated by a reverse proxy in front; `deploy/` gives a provider-neutral example configuration. The image runs as the decided category requires: one long-running container with the volume mounted.

### 12.2 The disposable environment (scope default 11, ruling 3)

On the developer's machine or in the existing CI, with no account and no charge: the tests start the service process (or the image, where a container runtime is present; tests that need one skip with a reason otherwise), and clients that reach the service over HTTP and share nothing of its store. The test identities carry the marker of section 8.3, so a disposable service runs with `BYOO_SURFACE_TEST_IDENTITIES=1` on a resource under a name reserved for tests (`surface.test`, say). The built-in verifier's tests make their key pairs and key set in the test and serve the set in-process through the verifier's fetch, with a given clock for the cache: no provider process and no network (`tests/surface/test_oidc.py`). Whether a third-party test provider speaks the MCP profile was not checked by TS-F3; a disposable environment may use one if it does, else a test token hook over throwaway values, as the hosted tests do *(default U3-26)*. The hosted-form marker `hosted` is registered in `tests/surface/conftest.py`; R-18 runs every client test of R-7 to R-17 in the hosted form, and no client-side test reads the store through the file system.

### 12.3 What is left to the chief engineer

The readiness record (`docs/surface/readiness.md`, U11) lists his steps, each marked as his act: choose a provider of the container-with-volume kind and an OpenID Connect provider; create the accounts; register the surface with the provider (its resource URL, the audience) and make sure the provider never sets the test marker; write the binding (who is which role, who may make admissions); set the secrets; deploy the image with the volume; put the proxy and TLS in front; name the remote for the repository backups; expose the service. Nothing in WP6f does any of these (R-21, G8).

### 12.4 Environment reference

Every setting of the MCP entry point, `python -m byoo_surface.mcp` (`mcp/settings.py`, `OPTIONS`). A switch is on when its option is given or its variable is `1`, `true`, `yes` or `on`, off when unset or `0`, `false`, `no` or `off`; any other value stops the service. Lists are comma-separated. A wildcard (`*`, or the `host:*` port pattern the SDK knows) in the allowed hosts or origins stops the service with one line naming the variable: a wildcard is never configured by accident, and each host and origin answered is named. So does an allowed host that is not `name` or `name:port`, an allowed origin that is not `scheme://name[:port]` (http or https), an empty entry, an entry given twice, a path, a space or a user name in either; the line says which form is wanted. A refusal of the command line names at most an option of the service, never a value that was given. An abbreviation of an option is not that option (`--ho` is refused, not read as `--host`). The client side reads `BYOO_SURFACE_TOKEN`, the bearer token a remote client presents when none is given.

| Variable | Option | Meaning | Default | Required |
|---|---|---|---|---|
| `BYOO_SURFACE_OPERATOR` | `--surface` | the operator's surface as `module:attribute` (a `Surface`, or a callable returning one); when given, the store, installed pairings and binding file are not read | none | one of the two |
| `BYOO_SURFACE_INSTALLED` | `--installed` | the installed pairings, each the name of an installed entry or a `module:attribute` reference, comma-separated | none | one of the two |
| `BYOO_SURFACE_STORE` | `--store` | the git store's root directory (hosted: required; local mode: opened by default, see section 5.4) | none | hosted, unless `--surface`; local mode |
| `BYOO_SURFACE_EXPORT` | `--export` | the folder the data product is kept in, rebuilt after every landing; none: the folder next to the store root, named after it with `-products` added (never inside the store root); with no store root either, no product is built and `export` says so | none | no |
| `BYOO_SURFACE_BINDINGS` | `--bindings` | the operator's binding file, JSON (hosted: required) | none | hosted, unless `--surface` |
| `BYOO_SURFACE_INSTANCE` | `--instance` | the instance served (required) | none | yes |
| `BYOO_SURFACE_ENTRY` | `--entry` | the installed pairing of an instance not yet started | none | no |
| `BYOO_SURFACE_ACTOR` | `--actor` | the local actor (stdio only; never read hosted) | none | no |
| `BYOO_SURFACE_HTTP` | `--http` | serve the hosted form (streamable HTTP) | none (off) | no |
| `BYOO_SURFACE_RESOURCE` | `--resource` | the service's own URL: the audience a token must name (hosted: required) | none | hosted |
| `BYOO_SURFACE_ISSUER` | `--issuer` | the OpenID Connect provider's issuer URL (hosted: required) | none | hosted |
| `BYOO_SURFACE_JWKS_URL` | `--jwks-url` | the provider's key set URL; unset, read from the issuer's discovery document | none | no |
| `BYOO_SURFACE_TOKEN_HOOK` | `--token-hook` | an operator's own token hook, `module:attribute`, in place of the built-in verifier | none | no |
| `BYOO_SURFACE_KEY_GRACE_SECONDS` | `--key-grace-seconds` | seconds past the key set's time to live (600 s, fixed) that held keys still verify while the issuer cannot be reached; 0 fails closed at once; a whole number from 0 to 86400, warned above 3600 | `900` | no |
| `BYOO_SURFACE_HOST` | `--host` | the address the service binds | `127.0.0.1` | no |
| `BYOO_SURFACE_PORT` | `--port` | the port the service binds | `8000` | no |
| `BYOO_SURFACE_ALLOWED_HOSTS` | `--allowed-hosts` | the Host header values answered, comma-separated; unset, the resource URL's own host only | none | no |
| `BYOO_SURFACE_ALLOWED_ORIGINS` | `--allowed-origins` | the Origin header values answered, comma-separated; unset, the resource URL's own origin only | none | no |
| `BYOO_SURFACE_TEST_IDENTITIES` | `--test-identities` | accept tokens marked as test identities: disposable environments only, on a resource whose host is reserved for tests | none (off) | no |
| `BYOO_SURFACE_LOG_DETAIL` | `--log-detail` | what a log record shows: `fixed` (the service's own fixed messages; for any other logger its event name and exception class names, never a value a request carried) or `full` (every record, one bounded line; refused at start unless the resource and the bind address are both on the local machine, and announced at start) | `fixed` | no |

**Hosts the service refuses or warns about.** With test identities off, a resource, issuer or key set URL whose host is reserved for tests and examples (a name under `.test`, `.localhost`, `.invalid` or `.example`, or `example.com`, `example.net`, `example.org` and their subdomains, whatever its case, trailing dot or IDNA spelling) is a startup refusal naming the variable and the host in one line: such a service would start and refuse every token. So is a resource or issuer URL that holds a user name, a password, a query or a fragment (the service publishes both to every client, in the protected resource metadata and in every refusal's challenge): the line names the variable and never shows the value. So is a key set URL that holds a user name or password, by name and never shown. So is a URL setting with an empty host, an empty port (`host:`), a port out of range or 0, a host with a percent sign (an IPv6 zone id or an escaped character), a backslash, a host the URL parser the service already runs with refuses (pydantic's, which follows IDNA2008 for a non-ASCII host, so a host it would refuse later is refused at start by name; a joiner is taken only where IDNA2008 allows it in context), a host that parser reads as no host name, address or internationalised name, a host the standard library's parser reads differently, or a space or a character that cannot be printed, at any time. Every check of a URL's host (https or the local machine, a placeholder, the test-identity rule, the warning, the start line), the host and origin answered when none is configured, and the host a key set or discovery fetch connects to, are read as that parser reads the URL (`oidc.url_host`). Any setting holding a control character, a lone surrogate, a line or paragraph separator or a bidirectional control is refused the same way, by name (a switch and a port included, at either end of the text or inside it). So is a bind address (`BYOO_SURFACE_HOST`) that is neither an IP address nor a host name in labels of letters, digits, hyphens and underscores (brackets, a colon or a space included); as the program runs, the bind address and port are bound once exactly as the HTTP server binds them (its event loop's `create_server`, on every address the host resolves to) and let go: a bind address that does not resolve, is not an address of this machine, or is one the server's sockets cannot take (an IPv4-mapped IPv6 address such as `::ffff:127.0.0.1`) is refused naming `BYOO_SURFACE_HOST`, and a port already taken or not the service's to take naming `BYOO_SURFACE_PORT`, before the start line. A failure of a named module, the store's path, the binding file, the installed pairings or the entry is one line naming its variable too; nothing before serving writes a traceback. A number setting (the port, the key grace) is a run of at most 16 ASCII digits, a leading zero being a digit, judged by its value; a longer text is refused by name as too long, never read as a number. An entry of an allowed host or origin list that is refused is shown bounded on one line, and not at all if it holds a user name or password. `localhost`, the 127.0.0.0/8 addresses and `::1` are the local machine for every check (`oidc.loopback`), however they are spelt (any case, a trailing dot, an ideographic or full-width dot or letter, a short or numeric IPv4 form such as `127.1`, an IPv4-mapped IPv6 form such as `::ffff:127.0.0.1`, brackets: each is read as the URL parser reads it), and they are not placeholders: they serve local development against a real provider. A loopback resource, issuer or key set URL while the service binds a wider address (`0.0.0.0`, say) starts the service with a warning line naming the variables: a loopback issuer is unreachable from inside a container, so container deployments need a real issuer host. With test identities on, the resource's host must be reserved for tests (localhost, a loopback address, or a name under `.test`, `.localhost`, `.invalid` or `.example`); neither the issuer's nor the key set URL's host is checked then. Every message written at start is one line (characters that cannot be printed are escaped, a long value is shown by its head and its length, and the line is cut under 1 KiB of UTF-8, whatever the script; `mcp/lines.py`).

**The log records.** `mcp/lines.py` shows text as one line (characters that cannot be printed are escaped, a long value is shown by its head and its length, and the line is cut under 1 KiB of UTF-8, whatever the script) and holds one record factory (`lines.install`) and one handler that write every log record of the process, of any logger, made then or later, by the log detail (`BYOO_SURFACE_LOG_DETAIL`). With `fixed`, the default, a record of the service's own loggers (a closed set, `lines.OWN_LOGGERS`, the exact names of the loggers its source makes: a logger under the service's name that is not in it, an operator's token hook say, is any other logger) keeps its message, a fixed template whose fields hold no value a request carried (fixed words, counts, kinds and the operator's own settings), and its exception is shown only by the class names of the exception and its causes; a record of any other logger (the MCP SDK, uvicorn, starlette, anyio, httpx, warnings, an operator's token hook, any other) is written as its logger, its level, a fixed event name (`invalid-host`, `invalid-origin`, `unhandled` and the like, by logger and kind of message; `unclassified` when none is known) and its exception's class names, never its message, arguments or traceback; and no record keeps the name of its thread or task. With `full`, which is refused at start unless the resource and the bind address are both on the local machine and is announced by a warning line at start, every record is shown, as one line under the same bound, its traceback folded in. In both, a JSON Web Token (signed or encrypted, padded or not, in either base64 alphabet) is shown as `[redacted]` wherever it shows, by a scan in linear time; a record whose message, arguments or traceback raise when read becomes one fixed line, so logging never raises; a warning is sent through logging and written the same way; a record made without the factory is written by the same rule in the handler; and a write the handler cannot make is dropped without a report. A failure a request's handling lets out is caught by the outermost layer, logged once as a fixed record of the service's own (`event=unhandled` and the exception's class names) and answered with a bare 500; a stop (an exit, an interrupt, a cancellation) is logged the same way (`event=stopped`) and passed on bare, carrying nothing the request held, so nothing reaches the HTTP server's own logger; and a token hook that raises refuses the token, logged the same way. The table in `tests/surface/test_request_value_channels.py` sends a value of its own through every way a request carries one into the service and finds it in no record with the fixed log detail; its rows are grouped by the way a request carries a value in, the groups being the request line, header names and values, the body, the token's own contents, the key set fetch, the token hook, and readiness, and a group with no row, or a row in no named group, fails the table's own test; and it starts the entry point in a process of its own and reads what that process wrote, so that the record factory, the warnings sent through logging and the log detail the start puts in are tested where it puts them in. The HTTP server's own records at start, stop and error are fixed events in the same table (`server-starting`, `server-started`, `server-stopping`, `server-stopped`, `invalid-request`, `unsupported-upgrade`, `bad-app-return`, `startup-failed`, `lifespan-failed` and the like, `bind-failed`), none `unclassified`; one it logs for a stop (an interrupt, an exit, a cancellation) is `stopped`.

**The key set's times.** The time to live (600 s), the refresh gap (60 s) and the fetch deadline (5 s) are fixed in code (`mcp/oidc.py`); the grace is the operator's (`BYOO_SURFACE_KEY_GRACE_SECONDS`, default 900 s). The trade-off the grace sets: while the issuer cannot be reached, the service keeps verifying tokens with the keys it holds for the time to live plus the grace (about 25 minutes by default), so a short outage of the provider does not stop the service; the cost is that a key the provider has revoked stays acceptable that long. While the issuer is reachable a revoked key stops verifying within the time to live plus one gap (about 11 minutes). A grace of 0 protects against a revoked key at the price of availability: the service refuses every token as soon as the time to live lapses with the issuer unreachable. The grace is capped at 86400 s (one day): a larger value stops the service with one line naming the variable. Above 3600 s the service starts with a warning line saying how long a revoked key stays acceptable while the issuer is unreachable.

## 13. How WP6e and WP8 use it

- **WP6e** runs the scenarios through the surface as WP6f leaves it: the image or the service process in the disposable environment, test identities from the test provider, the command line or an MCP client per scenario. A run record reads the trajectory (with admissions), the product and its manifest, and the refusals as encoded, which are the base's own (protocol section 6). OD3: if WP6b's agentic entry is not on `dev` for U12, WP6e's first pass runs the agentic instance as an installed pairing, with no change to the surface.
- **WP8** takes `surface.describe` (section 5.3) for the generated reference, `surface.attributes` for the onboarding's when-and-why (UC-1a (i), protocol section 9), this note, and the readiness record for the operator's guide.

## 14. Build order and the interfaces between units

As the scope's unit table orders them (U3 waits on the gate and WP6 U3; U4 on U3 and WP6 U6):

1. **U4 (trunk)** delivers, before any parallel unit starts: the store protocol and the in-memory store (section 3.1), the installed-pairing form and the registry lookup (2.3), the session and the binding (3.2, 8.2), the catalogue (5.1), the admission routine with `start` (6), the trial table (3.4), the refusal encoder (11), and the vocabulary and derivation tests. Its interfaces are the contract for U5 to U10.
2. **U5** implements the store protocol over git (7) and the outside-change checks (9), with R-10's two cases and R-17. **U6** adds `snapshot`, `return`, `migrate-look`, `migrate` over the admission routine, with a test that pins that no X_P record or trajectory entry is lost across a return (OP-1, 23:01), tested on the in-memory store and, once U5 is in, on the git store. **U7** adds bulk, flags, promote and staleness; staleness's history read needs U5's history, and runs on the in-memory store's hash-chain history before that. U5, U6 and U7 run in parallel, in disjoint files.
3. **U8, U9, U10** start when U4 is in: the MCP adapter and its token hook (U8; its hosted tests after U5), the command line with its remote mode through U8's `mcp/sdk.py` (U9; remote mode tested after U8), export (U10). U9's remote mode is the one place two adapter units meet: U9 imports U8's client wrapper and does not edit it.
4. **U11** follows U5 and U8: the image, the disposable environment with its test provider, `test_forms.py`, the readiness record.
5. **U12** last: the installed-pairing fixtures for SCAT and ANT (their `form`, `attributes`, `waivers`), the synthetic third pairing with the acts F-5 to F-10 need and its `marks` and `migrations`, the worked runs, the rename test, the glossary block, the review.

## 15. Design defaults for approval

Each is engineering's judgement inside the approved scope, listed so the ACE can approve them as one item (as the scope's defaults were).

1. U3-1: one dependency rule: adapters call the layer only; the layer calls the base's public API and its own store protocol; no import of a pairing or of a private base name.
2. U3-2: installed-pairing modules for the worked instances live in `tests/surface/` and `deploy/`, never in the package.
3. U3-3: the installed-pairing form of section 2.3, with its optional parts `form`, `attributes`, `waivers`, `marks`, `migrations`.
4. U3-4: the store protocol beyond the trial port: a pinned view per operation, version and digest, snapshots, history, side data.
5. U3-5: the local form uses the git store on a local directory; the in-memory store is for unit tests only.
6. U3-6: a moved version is met by re-running `Step.land` on a fresh view, at most three times, then `surface:busy`.
7. U3-7: trials are kept in the store's side data under unguessable handles, not bound to their maker.
8. U3-8: one catalogue, rendered by both adapters.
9. U3-9: operation names `act.<action>`, `read.<reader>`, `surface.<operation>`; an installed pairing whose names cannot form tool names is refused at installation.
10. U3-10: the command line's remote mode is an MCP client of the hosted service, through the one `mcp` module.
11. U3-11: who may make admissions is an operator-granted capability per identity per instance.
12. U3-12: an admission is refused on any hard finding of the candidate (introduced or present), judged against the empty state.
13. U3-13: admissions are recorded as `Landed` and `Attached` records of the action `@<act>`; a declared action starting with `@` is refused at installation.
14. U3-14: R-3's spy: one write entry (`replace`), its caller checked against `Step.land` and `admission.admit`; each ref move must follow recorded calls, at most one move per operation (a bulk landing's `n` calls make one move).
15. U3-15: one bare repository per instance; the tree layout of section 7.1.
16. U3-16: a generic canonical-JSON codec for X_D when an installed pairing gives no `form`.
17. U3-17: drift and orphaning read from the store's history, not from fingerprints written into records.
18. U3-18: a per-instance lock around landings inside one process, for throughput only.
19. U3-19: the binding file's content (issuer and subject, allowed clients, actor identifier, role, capabilities, test flag).
20. U3-20: a test identity's actor is recorded as `synthetic:<identifier>`; marked tokens bind only to test entries.
21. U3-21: outside changes are detected by the surface's own last-written ref, record ids and tags; writes are refused until `admit-outside` or a return.
22. U3-22: no build time in any output or the manifest.
23. U3-23: a failed export after a committed landing leaves the landing and reports the product as not current.
24. U3-24: base refusals encoded field for field as successful tool results; surface errors in their own `surface:` namespace.
25. U3-25: the image's contents and environment configuration.
26. U3-26: the test provider: a third-party test server if it speaks the MCP profile, else a small issuer in `tests/surface/` over the locked `pyjwt`.
27. U3-27: a view carries the operation's intent (a snapshot tag name, a batch), read by `replace()`.
28. U3-28: bulk trial on a batch view whose in-memory overlay applies each trial and advances to batch-local versions `<pinned>+<n>`; bulk land in trial order on a fresh batch view, one commit made by the set's final `replace()`; the set lands or is refused whole.
29. U3-29: surface names chosen outside the vocabulary script's ordinary-word list; a per-word ruling only where one cannot be avoided.

## 16. Traceability

The unit named first is the scope's carrier (its unit table's Carries column); a unit named after it is an additional test site, not a carrier.

| Item | Served by (section) | Built by |
|---|---|---|
| R-1 Regression oracle | 2.1 (no base or pairing edit), 14 | every unit; U12 records |
| R-2 Base unchanged | 2.1, 3.3, 6.1; needs list | every unit; U12 records |
| R-3 Through the step or MX-8 | 3.2, 6.1, 6.5 | U4 (carrier); U5 adds the ref count as a further test site |
| R-4 No pairing vocabulary | 2.1, 2.2, 2.3, 5.1 | U4 (carrier); every unit runs the check (section 2.2) |
| R-5 Derived, not written | 5.1, 5.2, 5.4, 5.5 | U4 (catalogue), U8, U9, U12 (synthetic, rename) |
| R-6 Self-description | 5.3 | U8, U9 |
| R-7 Set | 2.3, 4 (F-1), 6.2 (`start`) | U4 |
| R-8 Operate | 3.2, 3.4, 4 (F-2, F-3) | U4 |
| R-9 Refusals whole | 3.3, 11 | U4 |
| R-10 Concurrent writers | 3.3, 7.3, 7.7 | U5 |
| R-11 Identity | 8 | U4 (carrier); U8 adds the token hook's tests as a further test site |
| R-12 Bulk, review, promote | 4 (F-5 to F-7), 7.3 | U7 |
| R-13 Snapshot and return | 6.2, 7.4 | U6 |
| R-14 Versioned pairings and migrate | 2.3 (`versions`, `migrations`), 6.2 | U6 |
| R-15 Staleness | 4 (F-10), 7.6 | U7 |
| R-16 Export | 10 | U10 |
| R-17 Outside changes | 9 | U5 |
| R-18 Hosted first, local optional | 3.1, 8, 12.2 | U11 |
| R-19 Worked instances | 2.3, 13, 14 | U12 |
| R-20 Studies hold their form | 1 (decided at 22:15) | U0 to U2 (done) |
| R-21 Nothing live | 12.2, 12.3 | U11 |
| R-22 Blast radius | 2.2, 14 | every unit; U12 records |
| D-1 Trade studies | 1 | U0 to U2 (done) |
| D-2 This note | all; `docs/surface/needs.md` | U3 |
| D-3 Layer, stores, identity | 2, 3, 6, 7, 8, 9 | U4, U5, U6, U7 |
| D-4 MCP adapter | 5.4, 8.1 | U8 |
| D-5 Command line | 5.4, 8.4 | U9 |
| D-6 Export | 10 | U10 |
| D-7 Service, environment, readiness | 12 | U11 |
| D-8 Worked instances, generality | 2.3, 5.5, 13 | U12 |
| D-9 Regression evidence and records | 6.5, 16; needs list | U12 |
