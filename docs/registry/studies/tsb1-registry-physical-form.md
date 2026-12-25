# TS-B1: the registry's physical form

Question: TS-B1
Script: tsb1_scoring.py
Decision: pending

Status: a study for the ACE (WP6b-1 unit A1, deliverable D-1, requirement R-14). It recommends and records no decision. Prepared 2026-12-22 from `dev` at `ba46cbcd`. Weights and scores are the analyst's proposals and are the ACE's to change. The form is WP2's (`docs/trade-studies/README.md`, `notes/architecture-practice.md`), and the scores, result and robustness blocks are written by `tsb1_scoring.py` through WP2's `tradelib.py`, imported unedited (WP6b default 1).

## Question and scope

**The question.** In what physical form are the two registries held (process ontologies; domain ontologies), so that an entry is found by name and version, two versions sit side by side, an entry is added with no change to the registry's or the base's code, and an entry's when-and-why attributes can be read without running its code (WP6b scope, G1, G6, "The trade studies")?

**What it is scored against** (functional and logical level; the physical options appear only as alternatives):

1. WP6b's goals and requirements: G1 (two registries, found by name and version, an entry added as data and one bundle), G6 and R-21 (versions stated as the entry declares them, side by side, a pairing version resolving to entries, the comparison stated and the base binding nothing on it: DC-14, default 5), R-16 (each registry lists its entries; a fourth synthetic entry added with no change to the registry's or the base's code; WP6f's lookup filled with no edit to WP6f's files; attributes read without operating the entry), R-3 (the base stays abstract), mission R-5 (entries added with no change to the base).
2. WP6f's seam (`docs/surface/design.md` section 2.3, `packages/byoo-surface/src/byoo_surface/layer/registry.py`): the lookup maps a name to an `Installed` value, filled "from the operator's configuration, a list of `module:attribute` references read at service start", and "replaced by a fuller registry through the same lookup".
3. WP6f's OD2 (a) (`WP6f-decisions.md`, 21:30): a hosted service sets only the pairings its operator installed, because a pairing carries code; locally a maker's pairing may be set directly. Ruling (6) of the same time made a **data-only pairing** a D-13 candidate.
4. The user-side bar, read and not fitted to the design (`docs/user-testing/criteria.md`): UC-17 (a tool maker reaches a tool or a named refusal from the documents alone, with no edit to the base), UC-29 (a revised scheme and its predecessor, migrate without loss), UC-1a (attributes readable so a user's reason can cite them).
5. OD2 (a) of WP6b (`WP6b-1-decisions.md`, 02:29): "a registry element in `logical.md` if TS-B1 puts code in the base". This study says whether that item is needed.

**Out of scope.** The attribute schema itself (A4, A5), how an instance migrates between versions (WP6f F-9, built), TS-B2, and any code. The registry is built by WP6b-2 unit B0 in the home the ACE decides; this study names the form, not classes.

**Words.** Registry, entry version, when-and-why attributes and attribute schema in the senses proposed by the WP6b scope ("Terms"); pairing, step and X_P in the senses of `glossary.yaml`. Proposed here and not added: **descriptor**, one data file stating one entry version (its name, version, predecessor, attributes and code reference); **code reference**, the `module:attribute` string by which an entry's code is imported when it is operated.

## Desk research

### What byoo already has (repository at `ba46cbcd`)

1. **WP6f's lookup.** `Registry(installed)` keys `Installed` values by `name` and raises `ValueError` for two with one name; `Registry.load(references)` imports each `module:attribute` and takes the attribute (`layer/registry.py`). `Installed` carries `versions` (a mapping of the process and domain entries' versions) and an optional `attributes`, both read only after the module is imported. The spike (below) confirms both points.
2. **No entry exports an `Installed` today.** SCAT's `scat_tools.pairing` and ANT's `ant_entry.pairing` export the base's `Pairing` and its parts; the `Installed` values for SCAT and ANT are built in WP6f's test kit (`tests/surface/surface_kit.py`, `scat_installed`, `ant_installed`). `Installed` is a type of `byoo-surface`, so an entry that exported one would depend on the surface. This bears on every option, not on one, and is listed under the recommendation's consequences.
3. **Where names and versions live today.** ANT's domain name and version are read from `ant.ttl`'s `owl:Ontology` node (`rdfs:label`, `owl:versionInfo`, `ant_entry/domain/__init__.py`, lines 101 and 102); SCAT's `scat.ttl` states "SCAT ontology" and `owl:versionInfo "0.3.0"`. ANT's process name is a string only in the test kit ("ant light process"); ANT's attributes are a Python mapping (`ant_entry/attributes.py`, marked provisional). So the domain halves already state name and version as RDF data, and the process halves state them nowhere but code (N-6, SN-7, carried by A5).
4. **How entries are packaged and found.** The workspace (`pyproject.toml`, `members = ["packages/*"]`) installs `scat-tools`, `ant-entry` and `byoo-surface` editable; `scat-tools` declares `[project.scripts]` (console entry points), `ant-entry` declares no entry points. The base's `byoo.assembly` takes a `Pairing` and knows no entry.
5. **The glossary knowledge complex** (read only, by absolute path) describes its schema as OWL and SHACL in Turtle (`glossary/kc/ontology.ttl`, `shapes.ttl`) with no ontology header, name or version and no catalogue: its entry will state those itself.
6. **The logical architecture.** MX-10 lists what the base holds (the step, the stage mechanism, "the registry of reader functions and named domain checks by name", the constraint and coupling kinds, identity and permission, the trajectory). A registry of entries is not in it.
7. **The prior-art survey** (`notes/inputs/prior-art-survey.md`) names one registry-like tool, gds-core's `GDSSpec` registry of blocks; it is a composition algebra's registry of parts, not a catalogue of installable entries, and is not an alternative here.

### What the wider ecosystem offers (accessed 2026-12-22; sources under "Sources")

- **Entry points.** A PyPA interoperability specification: an installed distribution can "advertise components it provides to be discovered and used by other code", held in `entry_points.txt` in its `.dist-info` directory; names within one distribution should be unique, and across distributions "the consumer decides" on conflicts. Declared in `pyproject.toml` under `[project.entry-points]` (PEP 621, final; now the PyPA `pyproject.toml` specification). Read by `importlib.metadata`, in the standard library since 3.8 and no longer provisional since 3.10; listing gives name, group and value, and `EntryPoint.load()` imports.
- **Entry-point plugin managers.** stevedore 5.10.0 (Apache-2.0, 2026-11-12, OpenStack) builds "on top of setuptools entry points"; pluggy 1.7.0 (MIT, 2026-10-15) is pytest's hook-calling mechanism. Both add a dependency over what `importlib.metadata` already does and are dropped below. The backport `importlib-metadata` 10.2.0 (Apache-2.0) is not needed on Python 3.12.
- **Catalogue vocabularies.** DCAT 3 is a W3C Recommendation of 22 August 2024; it defines `dcat:Catalog`, `dcat:Resource`, `dcat:Dataset`, `dcat:DataService`, uses `dcterms:identifier`, and adds versioning (section 11: `dcat:version`, `dcat:hasVersion`, `dcat:previousVersion`, `dcat:hasCurrentVersion`), under the W3C Software and Document licence. VoID is a W3C Interest Group Note of 2011 that its authors do not expect to become a Recommendation; it is dropped in favour of DCAT. rdflib 7.6.0 (BSD-3-Clause, already locked) reads Turtle; its bundled `DCAT` namespace is generated from DCAT 2 (2020) and lacks the DCAT 3 version terms, which still resolve as IRIs with a warning (spike).
- **uv workspaces.** "Dependencies between workspace members are editable" (uv documentation); the spike shows the members are installed editable and their entry points listed.

### Alternatives considered and dropped

stevedore and pluggy: a managed layer over entry points, adding a dependency for no criterion B does not meet already (and pluggy is a hook caller, not a catalogue). VoID: a Note, superseded for catalogues by DCAT. A package index (PyPI or a private index) as the registry: an outside service with accounts, against the disposable environment (WP6f ruling 3), and it lists distributions, not entries with attributes. An OCI registry of artifacts: the same, and heavier. A per-entry manifest in TOML or YAML of byoo's own schema: the same shape as C without a standard vocabulary for name, version and predecessor; it is C's fallback if the ACE prefers no RDF in the registry, and scores as C except C9 (one lower). No gate eliminates a scored alternative.

### Spikes (run 2026-12-22 with the packages already in the environment; nothing installed, no pyproject or lock edited)

| Spike | Command | Result |
|---|---|---|
| Reuse as is | `uv run --frozen --all-packages python docs/registry/studies/spikes/tsb1_operator_list.py` (output `tsb1_operator_list.out.txt`) | `Registry.load` ran the entry's module before anything was read; two `Installed` values of ANT differing only in `versions` are refused ("two installed pairings named 'ant'"); side by side only as `ant` and `ant@revised`; ANT's and SCAT's domain name and version read from their Turtle without importing the entries |
| Entry points | `uv run --frozen --all-packages python docs/registry/studies/spikes/tsb1_entry_points.py <empty scratch dir>` (output `tsb1_entry_points.out.txt`) | editable workspace members' entry points are listed (Q1); name, value and distribution version listed with no import (Q2); attributes need a file beside the entry point (Q3); **`entry_points()` returns one distribution per name, the first on the path, though `distributions()` sees both versions** (Q4); a fourth distribution is found with no code change (Q5); for an editable member, `files()` lists no package source, but `find_spec` locates the package without importing it and a data file in it is readable (Q6) |
| RDF catalogue | `uv run --frozen --all-packages python docs/registry/studies/spikes/tsb1_rdf_catalogue.py` (output `tsb1_rdf_catalogue.out.txt`) | rdflib's `DCAT` lacks DCAT 3's version terms (warns), usable as IRIs (Q1); an entry found by `dct:identifier` and `dcat:version`, two versions side by side, the revision naming `dcat:previousVersion` (Q2); attributes and citations read as triples with no entry code imported (Q3); a fourth entry found after merging one more file (Q4); 600 entries parsed and searched in about 24 ms (Q5) |

### Stability records

Access date 2026-12-22, from the pages listed under Sources. Thresholds as WP2's default 8, the ACE's to change: a release within 12 months, a commit within 6 months, an OSI-approved licence compatible with a public repository, an adopter beyond the authors. D and E are builds of byoo's own code and have no record beyond byoo's.

| Alternative | Released | Maintained | Licensed | User base | Accessed | Install |
|---|---|---|---|---|---|---|
| A | no release (byoo-surface 0.0.0, a workspace member); `importlib` in CPython 3.12 | byoo-surface: active in WP6f (last changed at `ba46cbcd`'s parents) | byoo's own code, Apache-2.0 at the root; CPython PSF licence | none beyond byoo | 2026-12-22 | n/a |
| B | the entry-points specification (PyPA, last updated January 2026); `importlib.metadata` in CPython since 3.8, not provisional since 3.10 | CPython: active; the backport `importlib-metadata` 10.2.0, pushed 2026-11-09 | PSF licence; the specification is PyPA's | universal in Python packaging (console scripts, pytest and Pygments plugins) | 2026-12-22 | n/a |
| C | DCAT 3, W3C Recommendation 2024-08-22; rdflib 7.6.0 on 2026-02-13 | rdflib: pushed 2026-12-22, 2,583 stars, an 8.0 alpha on main | W3C Software and Document licence; rdflib BSD-3-Clause | DCAT: European and national data portals; rdflib widely used, already byoo's dependency | 2026-12-22 | n/a |
| F | as B and C together | as B and C | as B and C | as B and C | 2026-12-22 | n/a |

Marks against the thresholds: every record passes except A's (byoo-surface is unreleased and has no user beyond byoo), D's and E's (unbuilt). C's own terms (the attribute and code-reference properties) are byoo's vocabulary and have no user base; DCAT supplies only name, version and predecessor. Nothing needs installing for any option: A is in the workspace, B is the standard library, C's rdflib is already locked, so the Install column says n/a.

## Alternatives

| ID | Alternative | Version or commit | Kind |
|---|---|---|---|
| A | WP6f's operator list as is: one `module:attribute` reference per entry in the operator's configuration, imported at start by `Registry.load`; each entry exports an `Installed` value | byoo@ba46cbcd (`byoo_surface.layer.registry`) | reuse as is |
| B | Package entry points: each entry an installable distribution declaring an entry point in a group per registry (for example `byoo.process_ontologies`, `byoo.domain_ontologies`), whose value is the code reference; the registry lists the group with `importlib.metadata` and hands the values to `Registry.load` | PyPA entry-points specification; CPython 3.12 `importlib.metadata` | reuse as is |
| C | An RDF catalogue: one Turtle descriptor per entry version, a `dcat:Resource` stating `dct:identifier`, `dcat:version`, `dcat:previousVersion` when revised, the when-and-why attributes with their citations, and the code reference as a literal; descriptors gathered from catalogue directories (the registry's own for the six entries, others named by the operator), read by rdflib; operating resolves the code reference through `Registry.load` | DCAT 3 (2024); rdflib 7.6.0 | reuse (DCAT, rdflib) with a small reader built |
| D | A registry module beside the base (`packages/byoo-registry/`) listing the bundles in Python: names to versions to code references or `Installed` values | byoo@ba46cbcd plus the module | build |
| E | A registry in the base (`src/byoo/registry`), entries registering by name and version when imported | byoo@ba46cbcd plus a base element | build |
| F | Entry points for discovery with a DCAT descriptor shipped in each bundle's package, located without import and read by rdflib (found by the study) | PyPA entry-points specification; CPython 3.12 `importlib.metadata`; DCAT 3 (2024); rdflib 7.6.0 | reuse with a reader built |

"Reuse as is" (A, B) means the mechanism is used as released; each option still needs B0 to state the six entries in it.

**Hard-wire.** No alternative names an entry in the base; E puts a registry element in the base, which needs the conditional logical-architecture amendment OD2 left open.

## Criteria and weights

Gates: none. The weights are the analyst's proposals, each with its reason and source, and are the ACE's to change. C1 to C10 are the scope's criteria for TS-B1 ("The trade studies"); C11 and C12 are added from the brief.

| ID | Criterion | Weight | Kind | Cites | Reason |
|---|---|---|---|---|---|
| C1 | An entry found by name and version | 0.12 | other | G1; R-16; R-21; DC-14 | the registry's first job |
| C2 | Versions side by side, the predecessor findable | 0.12 | other | G6; R-21; UC-29; default 5 | WP6f's migrate needs the revision it moves to and the one it left |
| C3 | Adding an entry changes no registry or base code | 0.14 | other | mission R-5; R-16; G1 | the mission's demonstration rests on it; the highest weight |
| C4 | Attributes readable without running the entry's code | 0.12 | other | R-16; WP6f OD2; UC-1a | a hosted operator and a maker choosing an entry must read them first |
| C5 | No pairing word or registry policy in the base | 0.08 | other | R-3; mission R-1; MX-10 | a hard rule, met by most options, so it separates little |
| C6 | Fits WP6f's lookup seam with no edit to WP6f's files | 0.10 | other | R-16; design section 2.3; WP6b default 11 | the surface is in flight and its files are not WP6b's |
| C7 | Works hosted and local | 0.07 | other | WP6f OD2; WP6f F-14 | both forms of the surface read the same registry |
| C8 | Bring your own | 0.06 | other | UC-17; WP6f OD2 (local form) | a maker's own entry must be findable without editing byoo |
| C9 | Stability and licence | 0.06 | reuse | `notes/architecture-practice.md`; R-14 | the practice's definition of stable |
| C10 | Cost to build and maintain; reuse before build | 0.06 | reuse, reversibility | `notes/architecture-practice.md` | nothing is built that a stable tool does well enough |
| C11 | Testability in the disposable environment | 0.04 | other | R-16; WP6f ruling 3 | the fourth-entry test must run with no install and no account |
| C12 | Affordances, not force | 0.03 | other | `notes/inputs/scat-in-practice.md`; the supervisor's standing preference | a registry offers entries and forces no progression or shape beyond the schema |

Sum of the weights: 1.00. C1 to C4 carry 0.50: the four things only the registry's form decides. A cell is 1 for a fail, 2 or 3 for a pass with custom code or a stated cost, 4 for a pass by the option's own means, 5 for a pass by its own means at no added cost (`docs/architecture/logical.md`, "How a criterion enters a study").

## Scores and reasons

Scores are 1 to 5, higher better, and the reasons are the analyst's. Cells resting on a spike say so. C's C4 cell is the most uncertain (the descriptor is a copy of what the entry declares, and could drift) and is varied below.

<!-- scores:begin -->
| Criterion | Weight | A Operator list of module:attribute references, as is | B Package entry points | C RDF catalogue (DCAT 3) read by rdflib | D Registry module beside the base, listing bundles | E Registry in the base | F Entry points with a DCAT descriptor per bundle |
|---|---|---|---|---|---|---|---|
| C1 An entry found by name and version | 0.120 | 2: Registry.lookup takes a name only; the version is a field of Installed, not a key, so a version is matched by reading every entry | 3: name is the entry-point name; version is the distribution's version, which may differ from the version the declaration states (R-21), so a check must tie them | 5: one query on dct:identifier and dcat:version finds the entry (spike Q2); an unknown version finds nothing | 5: keyed by name and version as designed | 5: the base keys entries by name and version | 5: the descriptor states name and version, as in C |
| C2 Versions side by side, the predecessor findable | 0.120 | 1: two Installed values under one name are refused (spike: two installed pairings named 'ant'); side by side only by writing the version into the name | 2: entry_points() keeps one distribution per name, the first on the path (spike Q4); two versions side by side need two distribution names; no predecessor link | 5: two versions are two dcat:Resource nodes, the revision names dcat:previousVersion (DCAT 3 section 11; spike Q2); both codes must stay importable, as for every option | 5: a mapping of versions per name, by design | 5: by design | 4: descriptors name their predecessor, but two installed versions still need two distribution names (spike Q4) |
| C3 Adding an entry changes no registry or base code | 0.140 | 4: a new entry is one more reference in the operator's configuration, which is data; the entry must export an Installed value (none of SCAT or ANT does today) | 5: a new installed distribution is found by the same call (spike Q5); no registry or base code changes | 4: a new entry is one Turtle file in a catalogue directory plus its bundle (spike Q4): data, not code; the file sits in the registry's tree unless the operator names another directory | 1: adding an entry edits the module's list: the registry's code changes, which R-16's fourth-entry diff forbids | 3: entries register themselves on import, so no registry code changes per entry; the base itself changes once, in WP6b-1 | 5: installing a bundle with its descriptor adds the entry; nothing in the registry's tree changes |
| C4 Attributes readable without running the entry's code | 0.120 | 1: Registry.load imports the module to reach the Installed value (spike: the entry's module ran before anything was read) | 2: an entry point carries only name = module:attribute (spike Q3); attributes need load(), which imports the entry, or a separate file (that is F) | 4: attributes and their citations are triples read with no entry code imported (spike Q3); the copy can drift from the declaration assembly checks, so a test must tie them | 2: a list of Installed values or references: attributes need the entry imported | 2: self-registration means importing the entry before reading anything | 4: the descriptor is found by locating the package without importing it (spike Q6); the same drift risk as C |
| C5 No pairing word or registry policy in the base | 0.080 | 5: lives in byoo-surface; nothing in the base | 5: the group names live in the registry package; nothing in the base | 5: the reader lives beside the base; nothing in src/byoo | 5: beside the base | 3: no entry name, but a registry element in the base needs the logical.md amendment OD2 left conditional, and MX-10 does not list it | 5: beside the base |
| C6 Fits WP6f's lookup seam with no edit to WP6f's files | 0.100 | 5: it is the seam | 5: an entry point's value is already a module:attribute reference, the exact form Registry.load takes | 4: the descriptor's code reference is a module:attribute literal handed to Registry.load; a small reader is new | 5: hands Registry its Installed values directly | 4: the surface would adapt through a module of the registry; no WP6f file edited | 4: the entry point's value feeds Registry.load; the descriptor reader is new |
| C7 Works hosted and local | 0.070 | 4: the same configuration hosted and local; an entry's code runs at service start, which OD2 accepts for installed pairings | 4: editable workspace members expose entry points locally (spike Q1); hosted, the operator installs bundles into the image, as OD2 expects | 5: plain files read anywhere; a hosted operator can list and show entries without running their code (WP6f OD2; the data-only pairing direction) | 4: the same module hosted and local | 4: the same base hosted and local | 4: as B: bundles installed into the image hosted, editable members locally |
| C8 Bring your own | 0.060 | 3: locally a maker adds a reference to an importable module; nothing about the entry is readable before its code runs | 3: a maker writes a [project.entry-points] table and installs the bundle: standard, but one packaging step beyond the declarations | 4: a maker writes one Turtle descriptor from a template beside the bundle; DCAT is unfamiliar to most makers | 2: a maker's own entry needs an edit of the registry module or a side door | 4: a maker's own code registers locally | 3: a maker writes a descriptor, an entry-points table and installs the bundle |
| C9 Stability and licence | 0.060 | 4: importlib in the standard library plus byoo-surface's own tested, unreleased code | 5: the PyPA entry-points specification and importlib.metadata in the standard library, not provisional since 3.10 | 4: DCAT 3 is a W3C Recommendation (2024) and rdflib 7.6.0 is locked (BSD-3-Clause); the attribute and code terms are byoo's own, and rdflib's DCAT namespace lacks DCAT 3's version terms (spike Q1) | 3: byoo's own code, unreleased | 3: byoo's own code, unreleased | 4: the PyPA specification, the standard library, DCAT 3 and rdflib, with byoo's own terms |
| C10 Cost to build and maintain; reuse before build | 0.060 | 5: exists and is tested; nothing to build | 4: a few lines to list a group; each workspace entry adds a pyproject table and a lock change on the ACE's word | 3: a built reader of about 150 lines, a small vocabulary of its own, a shape for descriptors and a test tying each descriptor to its declaration | 3: small at first, and grows with every entry | 2: a base element, its contract text, its tests and one more WP6b-1 unit the split does not plan | 2: two mechanisms to build and keep in step, and pyproject and lock edits per entry |
| C11 Testability in the disposable environment | 0.040 | 4: already tested in tests/surface with in-process Installed values | 3: a synthetic fourth entry needs a distribution on the path: a dist-info directory in a temporary folder works (spike), a real member needs pyproject and uv.lock edits | 5: pure data parsed in process; no install, no path tricks (spike: 600 entries in 24 ms) | 4: in-process tests | 4: in-process tests | 3: as B: a fourth entry needs a distribution on the path |
| C12 Affordances, not force | 0.030 | 4: forces nothing on an entry; offers no browsable list before code runs | 4: forces nothing; an entry chooses its own group and name | 4: forces nothing; optional parts of an entry stay optional in its descriptor | 3: a central list decides which entries exist | 3: a base-held registry is policy-adjacent: it decides what an entry must be to be found | 4: forces nothing |
<!-- scores:end -->

## Result

<!-- result:begin -->
| Alternative | Weighted score | Rank |
|---|---|---|
| A Operator list of module:attribute references, as is | 3.22 | 6 |
| B Package entry points | 3.68 | 3 |
| **C RDF catalogue (DCAT 3) read by rdflib** | **4.37** | 1 |
| D Registry module beside the base, listing bundles | 3.49 | 5 |
| E Registry in the base | 3.57 | 4 |
| F Entry points with a DCAT descriptor per bundle | 4.12 | 2 |
<!-- result:end -->

## Robustness

<!-- robustness:begin -->
Winner at the base weights: C RDF catalogue (DCAT 3) read by rdflib.

One weight at a time (the weight of one criterion from 0.00 to 0.80 in steps of 0.001, the others rescaled in proportion); the winner from each weight on:

- C1 An entry found by name and version: 0.00 C
- C2 Versions side by side, the predecessor findable: 0.00 C
- C3 Adding an entry changes no registry or base code: 0.00 C; 0.31 F
- C4 Attributes readable without running the entry's code: 0.00 C
- C5 No pairing word or registry policy in the base: 0.00 C
- C6 Fits WP6f's lookup seam with no edit to WP6f's files: 0.00 C; 0.47 B
- C7 Works hosted and local: 0.00 C
- C8 Bring your own: 0.00 C
- C9 Stability and licence: 0.00 C; 0.44 B
- C10 Cost to build and maintain; reuse before build: 0.00 C; 0.40 A
- C11 Testability in the disposable environment: 0.00 C
- C12 Affordances, not force: 0.00 C

Random weights (Dirichlet(1), 50000 draws, seed 0): A 1.8%; B 4.8%; C 91.9%; D 0.1%; E 0.0%; F 1.4%.
Random score error (plus or minus 1 per cell, base weights, 50000 draws, seed 1): A 0.0%; B 0.5%; C 76.1%; D 0.0%; E 0.3%; F 23.1%.
Both perturbed (50000 draws, seed 2): A 5.0%; B 8.3%; C 67.0%; D 1.9%; E 2.1%; F 15.6%.

Most uncertain cell (C RDF catalogue (DCAT 3) read by rdflib on C4 Attributes readable without running the entry's code), varied over 2 to 5:

| Score | A Operator list of module:attribute references, as is | B Package entry points | C RDF catalogue (DCAT 3) read by rdflib | D Registry module beside the base, listing bundles | E Registry in the base | F Entry points with a DCAT descriptor per bundle | Winner |
|---|---|---|---|---|---|---|---|
| 2 | 3.22 | 3.68 | 4.13 | 3.49 | 3.57 | 4.12 | C |
| 3 | 3.22 | 3.68 | 4.25 | 3.49 | 3.57 | 4.12 | C |
| 4 | 3.22 | 3.68 | 4.37 | 3.49 | 3.57 | 4.12 | C |
| 5 | 3.22 | 3.68 | 4.49 | 3.49 | 3.57 | 4.12 | C |
<!-- robustness:end -->

Robustness verdict: robust at the base weights, close to F under score error. C leads with 4.37 against F's 4.12 (a margin of 0.25) and B's 3.68, and wins 91.9% of random-weight draws, 76.1% of random score errors (F 23.1%) and 67.0% with both perturbed (F 15.6%). One weight alone flips it only at large values: to F if the weight of C3 (no registry code changed) exceeds 0.31, because F's descriptors travel with the bundle and nothing is added to the registry's tree; to B if C6 (the seam) exceeds 0.47 or C9 (stability) exceeds 0.44; to A if C10 (reuse before build) exceeds 0.40. If C's attribute cell (C4) fell to 2, C would still lead by 0.01, a tie in substance with F. F is C plus entry points: the two share the descriptor, so choosing C does not foreclose F (see the revisit triggers).

## Assumptions about the other studies

- **TS-B2 (X_P vocabularies).** No bearing on the form; if TS-B2 adopts PROV-O for the mapping, C's descriptors could state an entry's provenance in the same graph, which neither favours nor needs C.
- **WP6f's TS-F2 (store B) and its `form` part.** No bearing: the registry is read at start, not stored per instance. An instance records its pairing version (F-9), which C resolves by `dct:identifier` and `dcat:version`.
- **A5 (names, versions, attributes in the declarations).** Every option assumes A5 puts the name, version and attributes in the declarations. Under C and F the descriptor repeats them, so B0 must test that each descriptor equals its entry's declaration (or generate the descriptor from it).

## Recommendation to the ACE

This is a recommendation, not a decision: the ACE decides, and records the decision in `WP6b-1-decisions.md` before B0 starts.

The recommendation is **C: an RDF catalogue of entry descriptors in DCAT 3, read with rdflib, beside the base**. Each entry version is one Turtle descriptor stating its name (`dct:identifier`), version (`dcat:version`), predecessor (`dcat:previousVersion`), when-and-why attributes with their citations, and its code reference; the registry reads the descriptors in its catalogue directories, finds an entry by name and version, lists versions side by side, shows attributes with no entry code run, and hands the chosen code reference to WP6f's `Registry.load` unchanged. It reuses a W3C Recommendation and the already locked rdflib, puts nothing in the base, and keeps a hosted operator able to show entries before running them. Its costs are a small reader and vocabulary to build, and a descriptor that repeats what the declaration states, which a test must tie.

**Decision needed (the ACE):** choose the registry's form among A to F (recommended C), and with it B0's shape:

| Choice | What B0 (the registry unit) must build in WP6b-2 | Amendment |
|---|---|---|
| A | nothing new in form; the six entries each export an `Installed` value (or B0 adapts them), a version encoded in each name for side by side; R-16's "attributes without operating" and R-21's side by side are not met as written | none; R-16 and R-21 need the ACE's relief |
| B | `packages/byoo-registry/` listing two groups; a `[project.entry-points]` table in each entry's `pyproject.toml` and a `uv.lock` change (the ACE's word); a second distribution name for each revised version; attributes read by loading, so R-16's attribute clause is not met | none; R-16's attribute clause needs relief |
| **C** | `packages/byoo-registry/`: the reader (find by name and version, list versions, read attributes, give the code reference), a catalogue directory with six descriptors plus a revised one for R-21, a SHACL shape for descriptors, a test tying each descriptor to its declaration, and a function giving WP6f's lookup its references | none (no base code); OD2's conditional `logical.md` item lapses |
| D | `packages/byoo-registry/` with a list in code; R-16's fourth-entry diff fails as written | none; R-16 needs relief |
| E | a base element, its contract text and tests, and one more WP6b-1 base unit the split does not plan | OD2's registry element in `docs/architecture/logical.md` (MX-10 extended) |
| F | as C, plus an entry point in each entry's `pyproject.toml` and a `uv.lock` change, and descriptors shipped inside each bundle's package | none |

| Alternative | Outcome | Why | Revisit trigger |
|---|---|---|---|
| A | not recommended | last (3.22): found by name only, versions under one name refused, nothing readable before the entry's code runs (spike) | the ACE relieves R-16's attribute clause and R-21's side by side, or WP6b-2 is cut to a single version per entry |
| B | not recommended | third (3.68): the packaging standard, but one version per distribution name in an environment (spike Q4) and no attributes without import | entries are published to an index and installed by operators as packages, or the weight of the seam (C6) passes 0.47 |
| C | recommended | highest (4.37) and robust; all four registry criteria met by data, nothing in the base | the descriptor-declaration test fails repeatedly in B0 (drift is real; generate descriptors or move to F), rdflib has no release for 12 months, or descriptors in the registry's tree are ruled to be registry code under R-16 (then F) |
| D | not recommended | fifth (3.49): simple, but every entry edits the registry's code | R-16's fourth-entry clause is relieved |
| E | not recommended | fourth (3.57): needs a base element and an unplanned base unit, and finds entries only by importing them | a later mission makes the registry a contract element (for example AC-10 as a base mechanism) |
| F | not recommended | second (4.12), and the nearest: C's descriptors plus discovery by entry points, so nothing lands in the registry's tree; costs two mechanisms and a pyproject and lock edit per entry | entries are distributed as separate installable packages by outside makers, or the weight of C3 passes 0.31; moving from C to F keeps every descriptor |

**Consequences for other units and the mission.** (1) **What the code reference names** is open under every option: WP6f's `Registry.load` expects an `Installed`, a type of `byoo-surface`, and no entry exports one today (they live in WP6f's test kit). Either each entry exports one (the entries then depend on the surface), or the registry package builds `Installed` values from the parts an entry exports generically (no per-entry code in the registry). The recommendation is the second, so the entries stay beside the base only; it is a question for B0's brief, not an amendment. (2) **Versions are labels** (default 5): the descriptor's `dcat:version` must equal the declaration's version (A5); found by equality; the base binds nothing on comparison. (3) **Two versions' code**: every option needs both versions' code importable side by side, which means a revised entry lives under a module name of its own (as WP6f's revised copy does); the catalogue records both. (4) rdflib's bundled `DCAT` namespace lacks DCAT 3's version terms, so B0 uses the namespace IRI directly (spike Q1). (5) No mission change is needed, and under C OD2's conditional `logical.md` item is not used.

## Checks on this study

| Constraint | Checked by | Result |
|---|---|---|
| Tables equal the script output (R-14) | `uv run python docs/registry/studies/tsb1_scoring.py --check` | pass |
| WP2's checker, run on this directory (its rules cite D-1, MISSION ids and `WP2-decisions.md`, so several do not apply, as for WP6f's studies) | `uv run python docs/trade-studies/check_studies.py --root docs/registry/studies --refs <an empty directory>` | R-1, R-2, R-3, R-6, R-7, R-9 and R-12 pass; R-4 fails on every local cite (it resolves only MISSION, D-1 and WP2 review ids, not R-16, UC-n, MX-n or F-n) and on the kinds `oracle` and `ant`, which no criterion here has; R-5 fails (it looks up D-1 evidence by a `TS-n` question); R-8 fails only on its demand to name `WP2-decisions.md`; R-13 fails (no index README in this directory, outside this unit's files); R-4 warns on 12 criteria |
| Spikes | the three commands above, each exit 0, output recorded beside the script | pass |

## Sources

- [A] byoo@ba46cbcd:packages/byoo-surface/src/byoo_surface/layer/registry.py accessed 2026-12-22 - Installed, Registry, Registry.load imports module:attribute; one name, one entry
- [A] byoo@ba46cbcd:docs/surface/design.md accessed 2026-12-22 - section 2.3, the installed pairing and the registry lookup seam
- [A] byoo@ba46cbcd:tests/surface/surface_kit.py accessed 2026-12-22 - scat_installed and ant_installed build Installed values in the tests
- [D, E] byoo@ba46cbcd:work-packages/WP6b-scope-of-work.md accessed 2026-12-22 - G1, G6, R-3, R-16, R-21, defaults 3 and 5, the TS-B1 row; the unit split (no base unit for a registry)
- [general] byoo@ba46cbcd:work-packages/WP6b-1-decisions.md accessed 2026-12-22 - OD2 (a): the conditional registry element in logical.md
- [A, C] byoo@ba46cbcd:work-packages/WP6f-decisions.md accessed 2026-12-22 - OD2 (a), the data-only pairing as a D-13 candidate
- [C] byoo@ba46cbcd:packages/ant-entry/src/ant_entry/domain/__init__.py accessed 2026-12-22 - NAME and VERSION read from ant.ttl
- [C] byoo@ba46cbcd:packages/scat-tools/ontology/scat.ttl accessed 2026-12-22 - owl:versionInfo 0.3.0
- [D, E] byoo@ba46cbcd:docs/architecture/logical.md accessed 2026-12-22 - MX-10, what the base holds; a registry of entries is not listed
- [general] byoo@ba46cbcd:docs/user-testing/criteria.md accessed 2026-12-22 - UC-17, UC-29
- [general] glossary-complex@5216ac9b:glossary/kc/ontology.ttl accessed 2026-12-22 - the complex's schema in OWL, no ontology header or version (read only, by absolute path; commit read from its HEAD file)
- [B, F] https://packaging.python.org/en/latest/specifications/entry-points/ accessed 2026-12-22 - the PyPA entry-points specification; entry_points.txt; names and conflicts
- [B, F] https://docs.python.org/3.12/library/importlib.metadata.html accessed 2026-12-22 - in the standard library since 3.8, not provisional since 3.10; entry_points, load, files
- [B, F] https://peps.python.org/pep-0621/ accessed 2026-12-22 - final; [project.entry-points] and [project.scripts]
- [B] https://pypi.org/pypi/importlib-metadata/json accessed 2026-12-22 - the backport 10.2.0, Apache-2.0
- [B] https://api.github.com/repos/python/importlib_metadata accessed 2026-12-22 - pushed 2026-11-09
- [B] https://pypi.org/pypi/stevedore/json accessed 2026-12-22 - stevedore (dropped): 5.10.0, Apache-2.0, plugins over entry points
- [B] https://api.github.com/repos/openstack/stevedore accessed 2026-12-22 - stevedore (dropped): pushed 2026-11-12, 250 stars
- [B] https://pypi.org/pypi/pluggy/json accessed 2026-12-22 - pluggy (dropped): 1.7.0, MIT, 2026-10-15, hook calling
- [B, F] https://docs.astral.sh/uv/concepts/projects/workspaces/ accessed 2026-12-22 - workspace member dependencies are editable
- [C, F] https://www.w3.org/TR/vocab-dcat-3/ accessed 2026-12-22 - W3C Recommendation 2024-08-22; versioning terms, section 11; licence
- [C] https://www.w3.org/TR/void/ accessed 2026-12-22 - VoID (dropped): an Interest Group Note of 2011
- [C, F] https://pypi.org/pypi/rdflib/json accessed 2026-12-22 - rdflib 7.6.0, BSD-3-Clause
- [C, F] https://api.github.com/repos/RDFLib/rdflib accessed 2026-12-22 - pushed 2026-12-22, 2,583 stars, BSD-3-Clause
- [C] https://github.com/RDFLib/rdflib/blob/main/rdflib/namespace/_DCAT.py accessed 2026-12-22 - generated from DCAT 2; no version terms
