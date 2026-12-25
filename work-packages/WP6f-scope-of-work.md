# WP6f — Scope of work: the operating surface (mission amendment 3): one operations layer over the base, an MCP server and a command line derived from any pairing, and data-product export

| | |
|---|---|
| **Status** | **APPROVED** by the ACE under the mandate, Mon 21 Dec 2026, with OD1 (a), OD2 (a), OD3 and OD4 as recommended, the defaults, units and study plan, and the rulings in `WP6f-decisions.md` (the ACE decides store, MCP and export; for hosting and identity only the category; the chief engineer picks the provider when he goes live) |
| **Supervisor (accountable)** | mzargham |
| **Repository** | `DynamicalSystemsGroup/byoo`; this document at `work-packages/WP6f-scope-of-work.md`, drafted on the branch `WP6f-scope` from `dev` at `ae847573` |
| **Approval record** | Verbal, quoted verbatim with the time in `work-packages/WP6f-decisions.md` (to be opened by the ACE). Under the chief engineer's mandate (`driver-log.md`, `ORG.md`) the ACE holds this gate, as for WP6 and WP6d. A change to `MISSION.md` or an amendment goes to the chief engineer under mission R-10. A change to WP6c's accepted criteria needs an amendment to WP6c's record (criteria V-6) and is never made here. |
| **Acceptance record** | Verbal, quoted verbatim with the time in `work-packages/WP6f-decisions.md`, on the ACE's own verification (a fresh-context review in `work-packages/WP6f-review.md`). The chief engineer accepts by merging the M3 milestone PR. |
| **Precondition** | Amendment 3 in force (19:17), with its revisions "hosted and collective" (19:19) and "reference shape: DEER and CA/CP" (19:21). WP6c accepted (criteria frozen). The trade-study units (U0 to U2) may start on approval. The code units wait for WP6's merge of U3 and U6 (ANT's pairing assembled and run through the step), so that SCAT and ANT are two real pairings (amendment 3, "Plan"). The `dev` commit at which WP6f's first code unit branches is **the base reference** of R-2. `baselines/scat-tools.md` as `dev` stands (5757 passed, 26 skipped, 5783) is the count to hold. |

**Numbering.** Goals, deliverables and requirements below (G1, D-1, R-1, ...) are local to WP6f. Items of `MISSION.md` are cited as "mission R-15"; the amendments as "amendment 3"; WP6c's criteria (`docs/user-testing/criteria.md`) by their ids (`UC-n`, `E-n`, `V-n`); WP6d's protocol (`docs/user-testing/protocol.md`, branch `WP6d-U1` at `995e696c`, not yet merged) as "protocol section 9"; the WP6d review (`work-packages/WP6d-review.md`, branch `WP6d-U2`) as "WP6d review", its section 4.2 listing the needs its dry-run read confirmed or added. `PC-n`, `DC-n`, `CC-n`, `AX-n`, `RR-n` are elements of `docs/contracts/`; `MX-n`, `ASM-n`, `IF-n`, `PH-n` of `docs/architecture/logical.md`. The abstract study `notes/inputs/scat-in-practice.md` is cited as "practice study", by section and item numbers only. WP6f's trade studies are `TS-F1` to `TS-F5` *(default 2)*, so as not to collide with WP2's `TS-1` to `TS-5` or a WP6b study.

## Purpose

The chief engineer's end use (19:16): "at the end of the day i need to actually use byoo to set processes, then operationalize them to produce and maintain useful data products". Today byoo is a library a tool's maker assembles in code. Amendment 3 adds mission G8: "A person or an agent sets a process, operates it, and produces and maintains a data product through a generic operating surface (an MCP server, hosted for collective work or run locally, and a command line) that holds no process content."

WP6f builds that surface: **one operations layer over the base**, with two thin adapters, an MCP server for agents and a command line for people, both derived from the pairing's declarations, and **data-product export** (Turtle and Markdown) kept current as actions land. The layer holds no process content, so it works for any pairing. Three facts shape the package:

- **Hosted is first-class; local is an option, never a requirement** (the chief engineer, 19:19). Several people and agents work on one instance, so the surface binds each call's identity and role, keeps concurrent writers apart by the base's own `STATE_CHANGED` refusal, and holds the instance in a shared store. Putting a live service on a provider, or creating accounts there, is the chief engineer's act: WP6f plans for it and stops short of it.
- **The physical choices are trade studies first** (mission R-12, `notes/architecture-practice.md`): the hosting platform, the shared store, the identity provider and binding, the MCP server framework and the export forms. This scope lists the options and the criteria. It makes no choice.
- **The user-side bar is fixed already.** WP6c's criteria marked "operating surface" (criteria section 4.1), the practice study's section 5, and protocol section 9 say what a user must be able to do. Amendment 3's function list names no snapshot, return, staleness or migrate operation, but UC-23 and UC-29 need them, so WP6f carries them. WP6f designs to that bar and does not fit the bar to its design. A criterion that looks wrong or untestable against a sensible design is raised as a finding (see "Findings on the criteria and the needs"), not changed.

## Which named items are in this package, and which are not

| Item | Here? | Evidence |
|---|---|---|
| Mission D-11: the operations layer, the MCP adapter, the command line and data-product export, with a worked instance run end to end on a registry pairing | in | amendment 3, D-11 row; `breakdown.md` M3 |
| Mission R-15: every operation through the base's step, no pairing vocabulary or policy in the surface; one instance per process kind set up, operated and exported through it | in, for the heavy (SCAT) and light (ANT) kinds; the agentic kind as OD3 decides | amendment 3, R-15 row; the agentic process is WP6b's (amendment 1, default 4) |
| Hosting by design: remote transport, identity binding, concurrent writers, a shared store | in | amendment 3, "Revision: hosted and collective" |
| The trade studies of the hosting platform, the shared store and the identity provider | in | same: "The physical choices are trade studies under R-12" |
| The MCP framework and the export forms as studied choices | in | amendment 3, defaults 1 and 2 |
| Snapshot and return, staleness, bulk trial and land, versioned pairings and migrate, a repeatable build with a manifest, gating on every path | in, as functions (the means are engineering's) | UC-20, UC-23, UC-28, UC-29; practice study section 5 items 1 to 4, 6, 8; protocol section 9 |
| Review flags as data and sign-off by batch; promotion from working material to the deliverable | in, as functions over what the pairing declares | UC-21, UC-22; practice study section 5 items 3, 7; protocol section 9 |
| A deployable service, tested locally and in a disposable test environment | in | amendment 3: "WP6f delivers a deployable service, tested locally and in a disposable test environment" |
| **A live service on a real provider, accounts there, public exposure, any spending** | **not here: the chief engineer's act.** WP6f writes what he must do and what is ready for it | amendment 3, "Revision"; mission non-goals |
| **The registries, their physical form, entry versions, the glossary domain, the agentic process, the matrix** | **not here (WP6b)** | amendment 1; criteria 4.2 |
| **The X_P vocabulary study (PROV-O, EARL, GSN, P-Plan)** | **not here (WP6b)**; WP6f's export study takes its mapping as a candidate form if it has landed | `MISSION-decisions.md` 10:49; amendment 3, default 2 |
| **Onboarding, the user guide, the generated reference as a document, the author's and operator's guides, release readiness** | **not here (WP8)**; WP6f makes the reference derivable and hands WP8 the readiness record | amendment 4 |
| **Running the scenarios, triage, fixes after acceptance** | **not here (WP6e)** | amendment 2 |
| A privacy gate on generated text; a run report for agent sessions; exports beyond Turtle and Markdown (CSV, JSON, notebook, static site) | not here: candidates for D-13 *(default 9)* | practice study section 5 items 5, 9, 10; not in the criteria |
| A graphical interface; publishing packages; performance work | not here | mission non-goals |

## Terms (proposed)

No word enters `src/byoo/`. The surface's own code uses only generic words like these. The vocabulary scan (R-4) proves that it carries no pairing word. The terms below are proposed for a glossary block (append-only) and are used in `docs/surface/`.

| Term | Sense | Lives in |
|---|---|---|
| **operating surface** | The operations layer and its adapters, through which a person or an agent sets a process, operates it and produces data products (amendment 3) | glossary (already used in the `candidate solution` entry); `docs/surface/` |
| **operations layer** | The one layer of surface operations over the base's public API. The adapters call it and nothing else | glossary; the surface package |
| **surface operation** | One thing the layer does for a caller (for example, trial an action, take a snapshot). It is not the domain **operation** of IF-2, which a pairing supplies for an action | glossary; the surface package |
| **adapter** | A thin front-end over the layer (the MCP server, the command line). An adapter gates nothing (IF-4) | glossary; the surface package |
| **instance** | One pairing at one pairing version, with its store, its state and its trajectory, wherever it is held | glossary (refines "model instance"); the surface package |
| **pairing version** | The versions of the process and domain entries an instance runs under (DC-14, and the entries' versions, which are WP6b's) | glossary; the surface package |
| **snapshot**, **return** | A kept, readable copy of an instance at a state version; going back to it, with the return itself recorded and the trajectory append-only | glossary; the surface package |
| **migration** | Moving an instance's data to a revised pairing version, with a snapshot first and a report of what changed (UC-29) | glossary; the surface package |
| **staleness** | That an item tied to the records it reads has drifted from them, or lost them (UC-23) | glossary; the surface package |
| **build manifest** | The record of one export: the state version, a fingerprint per output and the form, so the same state gives the same bytes (practice study section 5 item 4) | glossary; the surface package |
| **hosted form**, **local form** | An instance served over a remote transport to clients that do not share its store (criteria E-1), or run on the user's machine | glossary; `docs/surface/` |

## Goals

- **G1. The operations layer.** The functions a user needs (see "The functions" below) are offered over the base's public API for any assembled pairing. Every change of state goes through the base's step. Refusals reach the caller whole.
- **G2. No process content.** The layer and both adapters hold no pairing vocabulary or policy, and offer for each pairing exactly what its declarations give. This is shown on SCAT and ANT, and on a third, synthetic pairing (R-4, R-5).
- **G3. An MCP server derived from any pairing**, serving over a remote transport (streamable HTTP) and, as an option, locally. It binds each call's identity and role.
- **G4. A command line** for people, derived from the same declarations, with the same outcomes as the MCP server for the same requests.
- **G5. Data products kept current.** Turtle and Markdown exports of an instance's records carry the trajectory's provenance and state the state version. They are rebuilt as actions land, byte-repeatable, with a build manifest.
- **G6. Collective and hosted by design.** Identity binding, concurrent writers kept apart by `STATE_CHANGED` and surfaced plainly, a shared store, and a deployable service that runs in a disposable test environment.
- **G7. Physical choices by trade study.** Five recorded studies, each with options, weighted criteria, reuse before build, and a recommendation for the ACE.
- **G8. Ready for the chief engineer's act.** A readiness record says what is ready and what he must do to put the service on a provider. Nothing in WP6f creates an account, deploys to a real provider or spends money.
- **G9. The base is unchanged and behaviour is preserved.** `src/byoo/` has no diff across WP6f, except by an amendment the ACE records (outcome (ii)). SCAT's suite passes in full at every merge.

## Non-goals

- **Any edit to `src/byoo/`** by a WP6f unit. Where the surface needs what the base lacks, the need goes through the amendment process below.
- **Process content in the surface**: no stage, status, role, action, type or rule of any pairing named in the surface's code, and no gate the process ontology does not declare (UC-8, UC-18).
- **A live service, accounts on a provider, public exposure, spending money.** These are the chief engineer's acts.
- **Requiring local use.** No requirement, test of hosted behaviour or document assumes a local install, folder or store. The local form exists for tests and as an option.
- **The registries' physical form, entry versions, the agentic process and the glossary domain** (WP6b). WP6f reads entries through a lookup that WP6b's registry plugs into.
- **Changing WP6c's criteria or WP6d's scenarios** (V-6). Findings go to the ACE.
- **User documentation, onboarding and release readiness** (WP8).
- **A graphical interface, publishing, performance work**, and the items listed as D-13 candidates above.
- **Changing SCAT (`packages/scat-tools/**`) or ANT's entry (`packages/ant-entry/**`)**. Both are read and run.

## The functions (what the user needs to do; not a design)

Each row is what a person or an agent must be able to do, with the bar it answers to. How it is done, what it is called and how it splits into surface operations are engineering's, inside this scope. "Through the step" means that the change is made by the base's step (MX-1), or is admitted by the same membership check (MX-8). OD1 settles how the operations that no process ontology declares meet that.

| # | Function | Bar |
|---|---|---|
| F-1 | **Set:** find process and domain entries and read their when-and-why attributes (exposed by the surface in a readable form that the onboarding can point to, so that a user's reason for a choice can cite them), assemble a pairing (or bring one's own, as OD2 decides), and start an instance with its store | amendment 3 function 1; UC-1a (i), UC-17 to UC-19; protocol section 9 (the WP8 row on attributes) |
| F-2 | **Read:** the state, the stage, the findings by tier (waived ones marked), what is outstanding (findings, trials not landed), the trajectory in order, and the instance's pairing version | amendment 3 function 2; UC-1b, UC-1d, UC-13, UC-16 |
| F-3 | **Trial and land:** trial an action and see the review artefact (changes, findings, attachments still required); land it with its attachments; waive a finding with a justification; act as one's own identity in one's own role | amendment 3 function 2; UC-1b, UC-9, UC-11, UC-14, UC-15 |
| F-4 | **Refusals understood:** every refusal (the process kinds, `not-in-state-space`, `STATE_CHANGED`, the assembly reasons) reaches the caller with its kind, what was found, where and what is required, unchanged, and a second writer refused by `STATE_CHANGED` can trial again on the new state | UC-3, UC-24, UC-26; amendment 3, "concurrent writers" |
| F-5 | **Bulk trial and land:** bring a prepared set in as one act, with the check before any write, which candidates would go in and which not and why, and reviewed work never overwritten | UC-20; practice study section 5 item 1 |
| F-6 | **Review and sign-off:** hold review flags as instance data, listed with category, record, before and after, and kept out of the product; sign off a batch in one act that names it, where the process declares such an act | UC-21; practice study section 5 item 7 |
| F-7 | **Promote:** keep working material apart from the deliverable, however the pairing separates them, and promote the reviewed part with a trial first. Working material is refused, and the final act is a person's | UC-22; practice study section 5 item 3 |
| F-8 | **Snapshot and return:** keep a snapshot, read the state version it holds, and return to it, with the return recorded and the trajectory append-only | UC-29 (ii), (iii); UC-16; practice study section 5 items 2, 3; protocol section 9 |
| F-9 | **Versioned pairings and migrate:** the instance states the pairing version it was made under and the one it has. A migration is looked at first (the records it would change, the findings, what it would refuse, with the state unchanged), takes a snapshot first, lands whole or is refused, holds what the revised scheme cannot take with a named reason, and leaves a report of each record changed | UC-29; practice study section 5 item 2; criteria 4.2 |
| F-10 | **Staleness:** list the items tied to the records they read that have drifted or been orphaned, and keep them from being presented as current in the product | UC-23; practice study section 5 item 6 |
| F-11 | **Produce and keep current:** export Turtle and Markdown that state the state version, carry provenance (who, role, time, justification or signature per landing) and statuses as they are, and are rebuilt after each landing, byte-repeatably, with a build manifest. A further form is added as TS-F5 decides | amendment 3 function 3; UC-1c, UC-1d, UC-13, UC-27; practice study section 5 item 4 |
| F-12 | **One rule on every path:** the MCP server, the command line and the layer's library calls give equal outcomes, and the same request can be made under **one identity in one role on every path**, so that a comparison across paths is not confounded by role. A change to stored content made outside the surface is refused, or detected at the next read and reported, and never accepted unreported | UC-28 (i), (iii); IF-4; MX-8; practice study section 5 item 8; protocol section 9 (one identity and role on every path); WP6d review 4.2 (a) |
| F-13 | **Identity:** each call carries an acting identity bound to a role at the surface (MX-2, PH-13). An identity cannot act as another or beyond its role. A marked test identity serves synthetic runs | UC-3, UC-28 (i); amendment 3, "identity binding"; protocol sections 3 and 9 |
| F-14 | **Hosted or local:** every function is reachable by a client holding only a client program and an identity, against a hosted instance. The same requests give the same results locally | UC-4; amendment 3 |

## When the surface needs what the base lacks (the amendment process)

As in WP6's scope. The unit that meets the need stops that piece of work, carries on with the rest, and writes the need down: what the surface requires, the contract element or MX that covers it, the failing test, and the options. The PM passes it to the ACE, who records the call in `WP6f-decisions.md`. There are three outcomes. **(i)** Met inside the contracts or in the layer, with no base change. **(ii)** A base or contract change inside the mission's goals (the ACE's call), built in a separate base unit under its own scope, outside WP6f's blast radius. R-2's base reference then moves, with the reason recorded. **(iii)** A mission change, which goes to the chief engineer under mission R-10. WP6f never edits `src/byoo/`.

**Candidate needs visible now** (inputs only, none decided):

1. **Operations that no process ontology declares** (start an instance, snapshot, return, migrate) and R-15's "every operation goes through the base's step". **OD1.**
2. **A state version that survives the store.** `state_version` (`byoo.step.state`) is computed from the stage and records in memory. A shared store must give two writers the same version for the same state, or `STATE_CHANGED` cannot keep them apart. This may be met in the layer (i).
3. **The trial port for a shared store.** IF-5 lists what any store must achieve. `InMemoryTrialPort` and `RecordsTrialPort` exist. A new store implements the port in the layer (i), unless the port's form needs a change (ii).
4. **Staleness's third case** (a claim no longer supported while its figures hold) needs a domain-side statement of the claim. Where a pairing has none, the layer cannot judge it (see the findings below).
5. **From `docs/ant/needs.md`** (WP6's outcome (ii) candidates, carried as inputs only). N-2 (no scope value on a record) bears on F-2's read by observer (UC-10 (iii)). N-6 (no name or version in the domain declaration) bears on F-9's pairing version. N-1, N-3, N-5, N-7 and N-8 do not bear on the surface.

## Blast radius

**WP6f owns** (only WP6f edits these, or the region named):

| Path | What |
|---|---|
| the surface's package (OD4: `packages/byoo-surface/`, Python package `byoo_surface`, by default *(default 3)*) | the operations layer, the store adapters, the MCP adapter, the command line, export; new |
| `deploy/` (new) | the deployable service definition and the disposable test environment's definition |
| `tests/surface/` (new) | the surface's tests, including the vocabulary test over the surface's package (R-4) |
| `docs/surface/` (new) | the design note, the studies (`docs/surface/studies/`, TS-F1 to TS-F5 and a joint view, reusing `docs/trade-studies/tradelib.py` by import, unedited), the readiness record, the needs list |
| `pyproject.toml`, `uv.lock` | only on the ACE's word: the workspace member, and the dependencies the studies' decisions add |
| `glossary.yaml` | append-only: one block (the terms above) |
| `work-packages/WP6f-*` | the package's records, apart from those the ACE writes |

**Never edited by WP6f:** `src/byoo/**`; `packages/scat-tools/**`; `packages/ant-entry/**`; `baselines/**`; `docs/contracts/**` (outcome (ii) only, by a base unit); `docs/user-testing/**`; `docs/trade-studies/**`; `scripts/**` (the vocabulary scan is run on the surface from a test, R-4, so `check_vocabulary.py` and `check.sh` are not touched); `.github/`; every test outside `tests/surface/`; `work-packages/{board,INDEX,driver-log}.md`; WP6b's files; the ant-rdf clone, the glossary-complex and every private repository.

## Disjointness with other work

- **WP6 (in flight).** U3 to U6 are active or to do. WP6f's study units touch nothing of WP6's. Its code units start after WP6's U3 and U6 merge, and read `packages/ant-entry/` without editing it. The shared file is `glossary.yaml`, with append-only blocks.
- **WP6b (alongside).** WP6b owns the registries and their physical form, entry versions, the agentic process, the glossary domain and the X_P vocabulary study. WP6f's set function takes a registry as a lookup *(default 4)*: the two existing entries until WP6b's registry plugs in, with no file of WP6b's edited. Shared files are `glossary.yaml` (append-only) and `pyproject.toml`/`uv.lock` (the ACE's). WP6f is placed outside `src/byoo/` (OD4) so that WP6b's mission R-5 check (the base diff across D-5 and D-9) stays clean. A WP6b change to the entries' bundle form is met by the lookup. The agentic instance is OD3.
- **WP6e (after).** It runs the scenarios through the surface as WP6f leaves it. Fixes after WP6f's acceptance are WP6e's, under its own scope.
- **WP8 (drafted alongside).** WP6f hands WP8 the surface's self-description (every tool and command with its parameters, readable from the declarations, R-6), the way the surface exposes each process entry's when-and-why attributes (R-7), which the onboarding carries or points to (protocol section 9, the WP8 row; UC-1a (i)), the design note and the readiness record. WP8 writes the user guide, the generated reference as a document, the operator's guide and the onboarding. No shared file.
- **WP6d (merging).** WP6f reads protocol section 9 as needs, and edits nothing of WP6d's.

## Deliverables

| ID | Deliverable | Serves |
|---|---|---|
| D-1 | **Five trade studies and a joint view** (`docs/surface/studies/`): TS-F1 hosting platform, TS-F2 shared store, TS-F3 identity provider and binding, TS-F4 MCP server framework, TS-F5 export forms. Each has desk research, at least two real alternatives including reuse as is (and build where honest), weighted criteria, scores with reasons, a robustness check, a recommendation and revisit triggers. The joint view checks the three hosted choices together | G7 |
| D-2 | **The design note** (`docs/surface/design.md`): the functions F-1 to F-14 mapped to surface operations and to the base's API, how the adapters are derived from the declarations, the needs raised with their outcomes | G1, G2 |
| D-3 | **The operations layer** with its store adapters (a local one for tests, the shared one TS-F2 picks) and identity binding | G1, G6 |
| D-4 | **The MCP adapter** over the remote transport, and as a local option | G3, G6 |
| D-5 | **The command line** | G4 |
| D-6 | **Data-product export**: Turtle, Markdown, the build manifest, kept current | G5 |
| D-7 | **The deployable service and the disposable test environment** (`deploy/`), and **the readiness record** (`docs/surface/readiness.md`): what is ready, and the chief engineer's steps to go live (provider, accounts, secrets, deploy, public exposure), each marked as his act | G6, G8 |
| D-8 | **The worked instances and the generality proof**: SCAT (heavy) and ANT (light) set, operated and exported end to end through both adapters in the hosted form; the synthetic third pairing; the agentic instance as OD3 decides | G2, mission D-11, R-15 |
| D-9 | **Regression evidence and records**: `--full` at each merge, the base-diff record, the needs and outcomes, `WP6f-review.md`, the glossary block | G9 |

Traceability: G1 by D-2, D-3; G2 by D-2, D-8; G3 by D-4; G4 by D-5; G5 by D-6; G6 by D-3, D-4, D-7; G7 by D-1; G8 by D-7; G9 by D-9.

## Requirements

At the functional and logical levels. Each requirement names no library, format or provider beyond what a study decides. Refusal kinds cited are the base's.

| ID | Requirement | Checked by |
|---|---|---|
| R-1 | **Regression oracle (mission R-4, R-9).** After every unit, `scripts/check.sh --full` exits 0 with SCAT's counts at `baselines/scat-tools.md`. No SCAT or ANT test is changed | `./scripts/check.sh --full` at each merge (the PM's gate); `git diff <base ref>..HEAD --stat -- packages/scat-tools packages/ant-entry baselines`, empty |
| R-2 | **The base is unchanged.** `src/byoo/` has no diff across WP6f, except where the ACE recorded an outcome (ii) and the base reference moved | `git diff <base ref>..HEAD --stat -- src/byoo` at each merge and at the end; the needs list in `WP6f-review.md` |
| R-3 | **Every change of state goes through the base's step** (mission R-15, MX-1), or through the membership check of MX-8 where OD1 says so. No code path of the surface writes state, X_P or the trajectory except through them | a test that spies on the trial port and fails on any write not made by the step or MX-8; a reviewer's mutation probe (a surface operation that writes the store directly) must be caught |
| R-4 | **No pairing vocabulary in the surface (mission R-1, R-15).** The vocabulary check run over the surface's package finds no SCAT, ANT or agentic word, and its import rule finds no pairing imported | `tests/surface/test_vocabulary.py`, which runs `scripts/check_vocabulary.py --base <surface package>`; a planted pairing word in a scratch copy is caught |
| R-5 | **No process content: the surface is derived, not written.** For SCAT, ANT and a synthetic third pairing *(default 5)*, the MCP tools and the commands offered equal those derived from the pairing's declarations (its actions, readers and attachments) plus the generic surface operations, and nothing else. A copy of a pairing with an action renamed, added or removed changes the offered set accordingly, with no change to the surface's code. For a request set per pairing, made under one identity in one role on every path, the outcome through each adapter and through the layer's library call equals the outcome of the base's step called directly: landed or refused, kind, found, where, required (UC-18, UC-28 (i)) | `tests/surface/test_derivation.py`, `test_paths.py`; `git diff` of the surface's package across the rename test, empty |
| R-6 | **The surface describes itself.** Every tool and command, with its parameters and what it returns, can be listed from a running surface for a given pairing, in a form WP8 can turn into its reference | a test that lists each adapter's description for SCAT and ANT and compares it with the declarations |
| R-7 | **Set (F-1).** Entries are found through the registry lookup, and each process entry's when-and-why attributes can be read through both adapters, as the entry states them and with no surface wording added. Assembly accepts, or refuses with every reason (ASM-3) passed to the caller unchanged. An accepted pairing starts an instance whose pairing and pairing version are read back. Bring-your-own as OD2 decides | `tests/surface/test_set.py`, on SCAT, ANT and one broken copy per assembly check |
| R-8 | **Operate (F-2, F-3).** On one instance: a read of state and findings; a trial whose review artefact is shown and whose state version is unchanged; a landing with the required attachments; a refusal read; a waiver with a justification, after which the finding is reported as waived; a trajectory read in which the landing and waiver appear with actor, role and time; every state-version change traceable to a landing (UC-1b (i) to (vii)) | `tests/surface/test_operate.py`, on SCAT and ANT, through each adapter |
| R-9 | **Refusals whole (F-4).** For each refusal kind the base can return, the surface passes the kind, found, where and required unchanged, in both adapters. A test compares each against the base's own refusal object. No refusal becomes a bare error or a pass | `tests/surface/test_refusals.py`, one case per kind (the ten PC-25 kinds, `not-in-state-space`, `STATE_CHANGED`, a sample of assembly reasons) |
| R-10 | **Concurrent writers (F-4, UC-3 (ii) to (iv)).** Two writers trial from the same state version over the shared store, each through its own client. The first lands. The second is refused as `STATE_CHANGED`, the state is unchanged, and the refusal says what changed and that a new trial is required. The second then trials again and lands. Both landings and every earlier signature and waiver are intact and in order | `tests/surface/test_concurrency.py`, run on the local store and on the shared store in the disposable environment, with the state hashed around each refusal |
| R-11 | **Identity (F-13).** Every call carries an identity bound to a role at the surface. A call with no identity, or claiming another identity, is refused. A machine role attempting a person's act is refused by the base (PC-21), and the surface does not pre-empt or soften it. Test identities are marked as such in the trajectory. One identity bound to one role can be used on the MCP adapter, the command line and the library call alike, and its operations are recorded identically on each | `tests/surface/test_identity.py`, with three identities (two persons, one agent) |
| R-12 | **Bulk, review, promote (F-5 to F-7).** Bulk: the UC-20 shape (one candidate outside the domain's shape, one matching a reviewed record) shows the findings and the would-land and would-refuse sets before any write; landing is whole unless the process declares otherwise; the reviewed record is unchanged. Review: flags are listed with category, record, before and after, and are absent from the product; a batch sign-off is one landing naming the batch. Promote: a trial shows what would enter, working material is refused, and the landing needs a person's act | `tests/surface/test_bulk.py`, `test_review.py`, `test_promote.py`, on whichever real pairing declares the needed acts, else the synthetic pairing, with the choice recorded |
| R-13 | **Snapshot and return (F-8).** A snapshot is kept and read back with its state version. A return yields a state equal to the snapshot's. The return is recorded, and every earlier trajectory entry, signature and waiver is unchanged | `tests/surface/test_snapshot.py`, with the trajectory read before and after |
| R-14 | **Versioned pairings and migrate (F-9).** The instance states its pairing version. A look at a revision changes nothing and lists the records, findings and refusals it would bring. A snapshot exists before landing. The migration lands whole or is refused. Each prior record, signature and waiver is unchanged, changed as reported, or held with a named reason. The report names the revision, the versions before and after, and each record changed with its before and after. The trajectory records the migration with actor, role and justification. Shown with two revisions: one the data satisfies and one it does not (UC-29) | `tests/surface/test_migrate.py`, on a copy of a real entry with a revised version |
| R-15 | **Staleness (F-10).** For items tied to the records they read, the surface lists those whose ground was removed (orphaned) and those whose ground changed (drifted), and the product does not present them as current. The third case of UC-23 is met where the pairing states its claims, and is otherwise recorded as a finding | `tests/surface/test_staleness.py`, seeded with the three UC-23 cases; the finding in `WP6f-review.md` |
| R-16 | **Export (F-11, UC-27).** The Turtle and Markdown products state the state version, equal a fresh read of the records at that version, carry each landing's actor, role, time and justification or signature, and state statuses as they are. After each landing the product is at the new version with no step by the user between. Exporting the same state twice gives the same bytes, and the build manifest lists each output's fingerprint. A failed build leaves the previous product whole | `tests/surface/test_export.py`; a byte comparison across two runs; a fault injected mid-build |
| R-17 | **Outside changes (F-12, UC-28 (iii)).** A change made to the stored content outside the surface is refused, or detected at the next read and reported as made outside the step, and is not accepted into the trajectory unless it is in the state space (MX-8) | `tests/surface/test_outside_change.py`, on the local and shared stores |
| R-18 | **Hosted first, local optional (F-14, UC-4).** Every surface test of R-7 to R-17 that involves a client runs in the hosted form: the service runs in the disposable environment, and clients in separate processes do not share its store. A chosen scenario run in both forms gives equal results and refusals, ignoring time and identity values. No test of hosted behaviour reads the store through the file system | the hosted-form test marker; `tests/surface/test_forms.py`; a reviewer's grep for store paths in client-side tests |
| R-19 | **The worked instances (mission D-11, R-15).** SCAT (heavy) and ANT (light) are each set, operated and exported end to end through the MCP adapter in the hosted form and through the command line, with a record of the run. The agentic instance follows OD3 | `tests/surface/test_worked.py`; `docs/surface/worked.md` |
| R-20 | **The studies hold their form.** Each of TS-F1 to TS-F5 has at least two real alternatives including reuse as is, criteria with weights and their sources, scores with reasons, a robustness verdict, a recommendation with revisit triggers, and its script's `--check` passing. Each candidate's stability (released, maintained, licensed, user base) is cited with its access date | each study's `uv run python docs/surface/studies/<study>_scoring.py --check`; the reviewer's read against `notes/architecture-practice.md` |
| R-21 | **Nothing live, no accounts, no spending.** No unit creates an account, deploys to a real provider, exposes a service publicly or incurs a charge. The disposable environment runs on the developer's machine or in the existing CI. The readiness record lists every step left to the chief engineer | the reviewer's read of the units' commands and `deploy/`; `docs/surface/readiness.md` |
| R-22 | **The blast radius holds**, and needs found outside it are raised | `git diff --name-only <merge>^1 <merge>` per unit, read against the table |

## The trade studies (planned; options, not choices)

Each study follows the WP2 form (`docs/trade-studies/README.md`, `tradelib.py` for scores and robustness), keeps its losing options with revisit triggers, and ends in a recommendation. The ACE decides in `WP6f-decisions.md`, before the code units that lean on it start. The criteria below are the scope's. The study weights them and may add criteria, and states why.

| Study | Options to start from (the study finds the rest) | Criteria |
|---|---|---|
| **TS-F1 Hosting platform** | Categories: a managed container service; a serverless or function platform; a virtual machine the operator runs; a platform-as-a-service; self-hosting on the operator's own server. The disposable test environment is scored as the local counterpart of each | serves streamable HTTP with long-lived sessions (amendment 3); holds or reaches a persistent shared store; integrates the identity provider TS-F3 recommends; the same artefact runs locally and hosted (UC-4 (ii)); the chief engineer's operating burden and cost at a small team's scale; lock-in and how easily the choice is reversed; stability (maintained, licensed, user base); data location and access control for collective data products |
| **TS-F2 Shared store** | Categories: plain files in a git repository behind the service (the records store of WP5d, as is); an RDF triple or quad store; a SQL store; a versioned model store, of which **Flexo MMS** is the named candidate (amendment 3, "Reference shape"); an object store | IF-5's operations and PH-1 to PH-19, PH-15 above all (concurrent writers detectably refused, never silently overwritten); a state version shared by all writers (candidate need 2); snapshot and return (F-8) and pairing versions (F-9) by the store's own means or cheaply beside it; append-only waivers and signatures (PH-9); attributable writes (PH-8); holds SCAT's page-canonical X_D (D-6, iv-a) and ANT's Turtle; outside changes detectable (F-12); runs in the disposable environment; fit to RDF as the canonical model; stability and licence; reuse before build |
| **TS-F3 Identity provider and binding** | Categories: an external OpenID Connect provider; the MCP authorisation flow with a provider behind it; the hosting platform's own identity; signed tokens issued by the operator; for the local form, the operating-system user or a flag, as the records command does today | binds identity to role at the surface and never inside the base (MX-2, PH-13); one identity cannot act as another (UC-3 (i)); supports persons and agents, including an agent acting for a person in its own machine role (protocol section 9); a marked test identity for synthetic runs (protocol section 3) with no real account; works with the MCP transport's authorisation; no account created by WP6f; stability and reversibility |
| **TS-F4 MCP server framework** | The official MCP Python SDK, already locked for SCAT (reuse as is); a higher-level framework over it; building on the protocol directly; a server in another language over the base | tools derived at run time from declarations (R-5); streamable HTTP and a local transport; the authorisation hooks TS-F3 needs; maintenance, licence and release cadence; fit with SCAT's `mcp_server/` as the pattern; dependency weight |
| **TS-F5 Export forms** | Required: Turtle (the canonical model) and Markdown (readable). Candidates: X_P in standard evidence vocabularies (PROV-O, EARL, GSN, P-Plan), taking WP6b's mapping where it has landed; others the study finds | UC-27 agreement with state and trajectory; provenance per landing (UC-1c); readable by a reader with only the product (UC-13); byte-repeatable with a manifest (practice study section 5 item 4); kept current as actions land; holds no process content (the form is derived from declarations); reuse of existing serialisers (TS-3, TS-5 decisions) |
| **Joint view** | The recommended TS-F1, TS-F2 and TS-F3 together | jointly feasible in the disposable environment; jointly within the chief engineer's operating burden; what changes if one recommendation changes |

## Unit split

Each unit is its own branch in its own worktree, built by one activity-specific agent. Code units write tests first, against the requirement they carry. Each unit is checked by a fresh reviewer who runs the stated checks and, for code, mutation probes (at least one probe per carried requirement that must make a test fail), and is merged into `dev` through the PM's gate: `scripts/check.sh --full` on the merged tree for code units, the fast `scripts/check.sh` for documents-only units. One writer per blast zone. Sizes are rough *(default 10)*.

| Unit | Role | Size | Files (its own set) | Carries | Waits on |
|---|---|---|---|---|---|
| **U0** TS-F2 shared store | trade analyst | M | `docs/surface/studies/tsf2-*` | R-20 (TS-F2) | approval |
| **U1** TS-F1 hosting and TS-F3 identity, and the joint view | trade analyst | M | `docs/surface/studies/tsf1-*`, `tsf3-*`, `joint-*` | R-20 (TS-F1, TS-F3) | approval; the joint view waits on U0's draft |
| **U2** TS-F4 MCP framework and TS-F5 export forms | trade analyst | S | `docs/surface/studies/tsf4-*`, `tsf5-*` | R-20 (TS-F4, TS-F5) | approval |
| *ACE decision gate* | ACE | — | `WP6f-decisions.md` | the studies decided | U0 to U2 |
| **U3** design note | systems architect | S | `docs/surface/design.md`, `docs/surface/needs.md` | D-2; candidate needs to the ACE; OD1's mechanism written | the gate; WP6 U3 merged |
| **U4** layer core: set, read, trial and land, waive, refusals, identity binding, local store | Python developer | L | `<surface>/layer/**` (core modules), `tests/surface/test_{set,operate,refusals,identity,vocabulary,derivation}.py`, the workspace member (on the ACE's word) | R-3, R-4, R-7 to R-9, R-11 | U3; WP6 U6 merged |
| **U5** shared store adapter and concurrent writers | Python developer | M | `<surface>/stores/**`, `tests/surface/test_{concurrency,outside_change}.py` | R-10, R-17 | U4 |
| **U6** maintenance: snapshot and return, versioned pairings and migrate | Python developer | M | `<surface>/layer/{snapshot,migrate}*`, `tests/surface/test_{snapshot,migrate}.py` | R-13, R-14 | U4; parallel with U5 |
| **U7** work on sets: bulk, review flags and batch sign-off, promote, staleness | Python developer | M | `<surface>/layer/{bulk,review,promote,staleness}*`, `tests/surface/test_{bulk,review,promote,staleness}.py` | R-12, R-15 | U4; parallel with U5, U6 |
| **U8** MCP adapter over remote and local transports | Python developer | M | `<surface>/mcp/**`, MCP parts of `test_paths.py` and the self-description test | R-5 (MCP half), R-6 | U4; U5 for hosted tests; parallel with U9, U10 |
| **U9** command line | Python developer | S | `<surface>/cli/**`, command-line parts of `test_paths.py` and the self-description test | R-5 (command-line half), R-6 | U4; parallel with U8, U10 |
| **U10** export: Turtle, Markdown, manifest, kept current | Python developer | M | `<surface>/export/**`, `tests/surface/test_export.py` | R-16 | U4; parallel with U8, U9 |
| **U11** deployable service, disposable environment, readiness record | release engineer | S | `deploy/**`, `docs/surface/readiness.md`, `tests/surface/test_forms.py` | R-18, R-21, D-7 | U5, U8 |
| **U12** worked instances, generality proof, records and review | test engineer; a fresh reviewer for the review | M | `tests/surface/test_worked.py`, the synthetic pairing under `tests/surface/`, `docs/surface/worked.md`, `WP6f-review.md`, the glossary block | R-1, R-2, R-5 (synthetic and rename), R-19, R-22, D-9 | all |

Order: U0, U1 and U2 in parallel (documents only), then the ACE's decision gate, then U3. U4 is the trunk. After it, U5, U6 and U7 run in parallel. U8, U9 and U10 run in parallel as soon as U4 is in (U8's hosted tests after U5). U11 follows U5 and U8. U12 comes last, with the final `--full` gate on the merged tree. That is about 9 to 11 agent-days at the rough sizes. An outcome (ii) amendment adds a base unit outside this table, which blocks only the units that need it.

**Blast zones, parallel safety.** The parallel sets are disjoint by directory: `stores/` (U5), `layer/{snapshot,migrate}*` (U6), `layer/{bulk,review,promote,staleness}*` (U7), `mcp/` (U8), `cli/` (U9), `export/` (U10), `deploy/` (U11). `test_paths.py` and the self-description test are shared by U8 and U9 by section (each writes its own adapter's section *(default 6)*). The layer's core modules are U4's. A later unit that needs a core change asks U4's owner through the PM rather than editing it. `pyproject.toml` and `uv.lock` are changed only on the ACE's word, by U4 (the member) and by whichever unit first needs a decided dependency.

## Risks

1. **R-15's "every operation through the step" against operations that no process ontology declares** (start, snapshot, return, migrate). If the layer does them outside the step, it breaks R-15. If each entry must declare them, the surface needs process content. Mitigation: OD1, settled before U3.
2. **The shared store is the hardest choice and the slowest to undo.** SCAT's X_D is pages (D-6, iv-a) and ANT's is Turtle, and a hosted store must hold both with a version two writers agree on. Mitigation: TS-F2 first, with PH-15 and the shared state version as criteria, and the joint view.
3. **Derivation can leak policy.** An adapter that hides an action, orders tools by stage or pre-checks a role is policy (IF-4). Mitigation: R-5's equality with the base's step on every path, the rename test, and the reviewers' mutation probes.
4. **Hosted testing without accounts.** The disposable environment must be a real remote transport with separate clients and an identity provider, with no provider account. Mitigation: R-18 and R-21, and TS-F3's marked test identity. Where a criterion needs a real provider, the readiness record says so.
5. **Snapshot, migrate and staleness have little in the base to stand on.** Mitigation: these are listed as candidate needs, and the amendment process routes any base change outside WP6f's blast radius.
6. **WP6b moves under WP6f.** The registry form, entry versions and the agentic entry land alongside. Mitigation: the registry lookup (default 4), OD3, and a placement outside `src/byoo/` (OD4).
7. **Running pairing code on a hosted service.** A pairing carries Python (readers, operations, guards). Accepting one over the wire means running someone's code. Mitigation: OD2.
8. **Scope size.** Fourteen functions are more than amendment 3's three. Mitigation: the needs drive them, and good enough (below) names which functions must pass on which pairing.

## Findings on the criteria and the needs (raised, not changed)

1. **UC-23's third case** (a claim no longer supported while its figures hold) is decidable only where a pairing states its claims as checkable statements. For a pairing that does not, no generic surface can judge it. The criterion stays as it is. WP6f records the gap as a finding for WP6e's triage (the ACE's ruling of 19:43 already says the case stays).
2. **UC-29 (vi) and the append-only trajectory** require that a migration and a return each be recorded as landings, while UC-16 requires nothing landed to be edited. Both can hold only if equality after a return is equality of state, not of trajectory (WP6d's inconsistency 5). WP6f takes that reading (R-13).
3. **Amendment 3's function list** has no snapshot, return, staleness or migrate operation, though UC-23 and UC-29 require them. WP6f carries them as F-8 to F-10, and amendment 3's list may want a line saying so.
4. **Mission R-15 asks for one instance per process kind, including the agentic,** which is WP6b's and lands alongside. WP6f cannot meet R-15 alone (OD3).
5. **The X_P vocabulary study** is WP6b's (`MISSION-decisions.md` 10:49; amendment 3, default 2), while the export forms are WP6f's. TS-F5 consumes WP6b's mapping and does not repeat the study *(default 8)*.
6. **"A disposable test environment"** (amendment 3) is not defined. WP6f reads it as an environment it can create and destroy with no account and no charge (R-21). The ACE may want a different reading.
7. **WP6d review F-3 (path and role confounded for UC-28)** is met on WP6f's side by F-12 and R-5: one identity in one role on every path. Whether the scenario uses it is WP6d's.
8. **Protocol section 9, assembly over the surface:** a maker holding only a client cannot assemble code-bearing declarations on a hosted service without the service running their code (OD2).

## Definition of good

- A person or an agent who holds only a client and an identity sets SCAT's or ANT's pairing on a hosted instance, operates it with others under their own identities, meets every refusal in words they can act on, and reads a Turtle or Markdown product that is current after every landing and says who did what and why. A third pairing gets the same surface with no line of the surface changed. Every physical choice is on record with the options that lost and what would revisit them. The chief engineer can go live by following one record, with nothing done for him that is his to do.

## Definition of good enough

- R-1 to R-22 are met, each with its stated check run and its output kept in `WP6f-review.md`.
- The five studies are decided by the ACE in `WP6f-decisions.md`.
- F-1 to F-4, F-11, F-12 and F-14 pass on both SCAT and ANT through both adapters in the hosted form. F-5 to F-10 pass on at least one real pairing each, or on the synthetic pairing where no real one declares the needed act, with the choice recorded.
- The synthetic third pairing and the rename test pass with the surface's code unchanged.
- `git diff <base ref>..HEAD -- src/byoo` is empty, or the base reference moved only by an outcome (ii) the ACE recorded.
- Every need raised has an outcome recorded by the ACE, and every finding above has been seen by the ACE.
- The agentic instance is as OD3 decides.
- The readiness record exists, and R-21 holds.
- The ACE has recorded its own run of `scripts/check.sh --full` at the final merge.

## Definition of done

Good enough is met, **no open item remains unresolved**, and the supervisor has accepted the work by the acceptance record above.

## Agent's defaults

The ACE's approval of this list is one item. Each default is marked *(default)* where it appears.

1. **The functions are named by need, not by tool.** F-1 to F-14 are the bar. Names, splits and parameters are engineering's (U3).
2. **Study ids** are TS-F1 to TS-F5, in `docs/surface/studies/`, reusing WP2's form and `tradelib.py` by import. WP2's `check_studies.py` is not extended: its rules cite D-1 and WP2's decisions file.
3. **Names:** the surface's package is `packages/byoo-surface/` with Python package `byoo_surface`, under OD4 (a). Tests live in `tests/surface/`, documents in `docs/surface/`, and deployment definitions in `deploy/`.
4. **The registry is a lookup** the layer is given (name to bundle). It holds the two existing entries until WP6b's registry plugs in.
5. **The synthetic third pairing** is a small one written in `tests/surface/`, in the form of `tests/pairings/lab_pairing.py`, with names that share no word with SCAT's, ANT's or the agentic list.
6. **Shared test files** are written by section, each adapter's unit owning its own section.
7. **The command line is a thin shell over the layer**, as the records command is over its API (TS-5, I4). Its argument parser is an easily reversed choice, made in U9, not a study.
8. **X_P in standard vocabularies** is a candidate form in TS-F5 that takes WP6b's mapping where it has landed, and is otherwise a D-13 candidate.
9. **Out, as D-13 candidates:** a privacy gate on generated text, a run report for agent sessions, and exports beyond Turtle and Markdown (practice study section 5 items 5, 9, 10). "One vocabulary" (item 11) is met by construction, since both adapters derive their names from the same declarations.
10. **Sizes** are rough guides for the PM. Lines and commits cited here are rechecked when each unit starts.
11. **The disposable environment** is a service process started by the tests, on the developer's machine or in the existing CI, reached over HTTP by clients in other processes, with a test identity provider started the same way. A container definition is delivered, and tests that need a container runtime skip with a reason where none is present.
12. **The MCP library already locked** (mcp 1.30.0, SCAT's optional extra) is used only if TS-F4 recommends it and the ACE decides so.

## Open decisions (for the ACE; problem-level only)

Each has plain options. The agent's recommendation is marked so the ACE can see it, and the ACE decides.

- **OD1. How do start, snapshot, return and migrate meet "every operation goes through the base's step", when no process ontology declares them?** (a) Each is admitted by the base's membership check of a starting model (MX-8). The layer creates or replaces an instance's state only from a state judged in X, and records the act (actor, role, justification, the versions before and after) as an entry of the instance's trajectory. No base change, unless the recording needs one, in which case that goes through outcome (ii) (*recommended*: it uses a mechanism the base already has for a model entering it, adds no process content, and keeps the decision of any base change with the ACE per need). (b) A generic, process-neutral step kind for these acts is added to the base by an outcome (ii) amendment before U4: cleaner in the trajectory, but a base change up front. (c) Each process ontology declares these as actions: they go through the step as is, but every entry must change (WP6b's and WP6's), and the surface then depends on process content.
- **OD2. Can a tool maker bring their own pairing to a hosted service?** (a) No. A hosted service sets only the pairings its operator installed. A maker assembles in their own environment through the base API (where UC-17 and UC-19 are tested), and the operator installs the result. The local form of the surface may set a maker's pairing directly (*recommended*: a pairing carries code, and running uploaded code on a shared service is a security choice that belongs to the chief engineer, not to this package). (b) A hosted service accepts declarations-only pairings over the wire, with no code, and refuses any that need code. This is closer to "a client and an identity", but it excludes most real entries. (c) A hosted service runs uploaded pairing code in isolation. This is out of proportion to the mission.
- **OD3. How is mission R-15's agentic instance shown, given that the agentic process is WP6b's and lands alongside?** (a) WP6f's last unit (U12) runs the agentic instance through the surface if WP6b's entry is on `dev` by then. If it is not, the agentic run moves to WP6e's first pass, with R-15's agentic part recorded as met there (*recommended*: no package waits on the other, and nothing is claimed before it is shown). (b) WP6f's acceptance waits for WP6b's agentic entry. (c) WP6b runs its agentic instance through the surface under its own scope, once WP6f lands.
- **OD4. Where does the surface live?** (a) A workspace package beside the entries (`packages/byoo-surface/`), outside `src/byoo/`, so the base diff of mission R-5 and WP6b stays clean. How it ships with byoo is WP8's release question (*recommended*: keeps "the base" meaning the mechanism, and makes R-4's scan a separate, visible target). (b) A subpackage of the base (`src/byoo/surface/`). It ships with byoo for free, but every WP6f merge is a base diff, which muddies mission R-5's check across D-5 and D-9 while WP6b runs. (c) A second import package in byoo's own distribution (`src/byoo_surface/`), which ships with byoo and stays outside the base directory, at the cost of a root `pyproject.toml` change now.
- **Agent's defaults**, as one item.

## Inconsistencies and under-specification seen (for the ACE)

1. **Amendment 3's three functions do not cover UC-23 or UC-29** (no snapshot, return, staleness or migrate). WP6f carries them as F-8 to F-10. See finding 3.
2. **Mission R-15 "every operation goes through the base's step"** reads literally to include setting and maintenance acts that no process declares. OD1 settles the reading.
3. **Mission R-15 needs an agentic instance**, but WP6f runs alongside WP6b, which owns it. See OD3.
4. **The X_P vocabulary study sits in WP6b** (10:49 row; amendment 3, default 2), and the export forms sit in WP6f. Default 8 joins them.
5. **"A disposable test environment"** is undefined. Default 11 and R-21 give a reading.
6. **Protocol section 9's assembly-over-the-surface need** meets the hosted security question. See OD2.
7. **UC-23's third case** may not be decidable for a pairing with no claim statements. See finding 1.
8. **Amendment 4 asks for "a reference generated from the surface's declarations"** (WP8). WP6f's R-6 makes it derivable. Who renders it is WP8's, and that is consistent if WP8's scope says so.
9. **Practice study section 5 items 5, 9 and 10** (default exports, privacy gate, run report) have no criterion. Default 9 leaves them out as D-13 candidates. The ACE may want any of them in.
