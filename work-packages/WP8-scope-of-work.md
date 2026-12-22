# WP8 — Scope of work: onboarding, documentation and release readiness (mission amendment 4)

| | |
|---|---|
| **Status** | DRAFT for the ACE's approval, with the chief engineer's sight of the open decisions that touch his acts (OD2, OD3). Approved only by the recorded act below. Nothing in this package is executed before then. |
| **Supervisor (accountable)** | mzargham |
| **Repository** | `DynamicalSystemsGroup/byoo`; this document at `work-packages/WP8-scope-of-work.md`, drafted on the branch `WP8-scope` from `dev` at `dd18b199` |
| **Approval record** | Verbal, quoted verbatim with the time in `work-packages/WP8-decisions.md` (to be opened by the ACE). Under the chief engineer's mandate ("ACE holds them", `MISSION-decisions.md`) the ACE holds this gate, as for WP6b and WP6f. A change to `MISSION.md` goes to the chief engineer under mission R-10. A change to WP6c's criteria or WP6d's scenarios needs an amendment to their accepted records and is never made here. |
| **Acceptance record** | Verbal, quoted verbatim with the time in `work-packages/WP8-decisions.md`, on the ACE's own verification (a fresh-context review in `work-packages/WP8-review.md`). The chief engineer accepts by merging the milestone PR that carries WP8. |
| **Precondition** | Amendment 4 in force (21 Dec 19:27), as amended by the ACE's ruling of 19:43 (`WP6c-decisions.md`, point 2: "WP8's onboarding lands before WP6e's last pass, which tests it, and WP8 finishes after WP6e"). W-A and W-B1 may start on approval; the other units wait on the inputs named in the unit table. |

**Numbering.** Goals, deliverables and requirements below (G1, D-1, R-1, ...) are local to WP8. Items of `MISSION.md` are cited as "mission G9", "mission D-12", "mission R-16"; the amendments as "amendment 4". WP6c's criteria (`docs/user-testing/criteria.md`) are cited by their ids (`UC-n`, `E-n`, `V-n`); WP6d's protocol (`docs/user-testing/protocol.md`) as "protocol section 9"; WP6d's scenarios and personas by `SC-k.n` and `P1` to `P5`. The needs WP8 inherits are `H-1` to `H-21` (section "What WP8 inherits"), so as not to collide with WP6's `N-n`, WP6f's `SN-n` or A0's `R-Nn`. `PC-n`, `DC-n`, `RR-n` are elements of `docs/contracts/`. WP8's units are `W-A` to `W-E`.

## Purpose

The chief engineer, 21 Dec 19:27: "when we hit 0 remaining i start trying to use the tool. that means you need to deliver it with onboarding materials and documentations. plus recommended future work. once i am able to use it confidently myself i will want to publish the package on pypi". Amendment 4 turned that into mission G9 ("Ready to use"), D-12 (the five documents) and R-16.

**The problem WP8 solves.** At zero remaining packages byoo works, but only its builders can use it: nothing tells a first user which process kind to pick, how to set an instance up hosted or locally, what each step should show, how to write and register an entry, or how to host one instance for several people. And the packages do not yet build into distributions that install cleanly outside the workspace with their licences: byoo-surface imports five third-party modules it does not declare, two members have no licence field, and the steps to publish are written nowhere.

**Good enough, in checkable terms** (mission R-16): (1) a first user reaches a working data product by following the onboarding alone, on each of the three process kinds, at least one hosted, judged in WP6e's last pass (UC-5); (2) the documentation covers every operation of the surface and every contract element an author needs, with "every" checked by a test (R-6, R-7); (3) every distribution in the release set builds, installs in a clean environment, passes its checks, and carries every bundled licence (R-10 to R-13). D-13 (recommended future work) is WP7's; WP8 links to it and does not write it.

## Which named items are in this package, and which are not

| Item | Here? | Evidence |
|---|---|---|
| Mission D-12: getting-started paths per process kind, the user guide, the generated reference, the author's guide, the operator's guide | in | amendment 4; mission D-12 |
| Mission R-16, its documentation and release halves | in | mission R-16 |
| Mission R-16, its first-user half (UC-5) | written here; **judged in WP6e's last pass**, not here | amendment 4 "Plan"; criteria 4.2 (WP6e and WP8 rows) |
| Release readiness: declared imports, licence fields and notices, build and clean-install test, the release runbook | in | amendment 4 ("Release readiness, not release"); `WP6f-decisions.md` 00:04, 02:25, 02:58 |
| **Publishing on PyPI, a tag, a GitHub release, a PyPI account or token** | **not here: the chief engineer's act.** WP8 writes the runbook and marks every step his, "not run" | mission non-goals; amendment 4; `ORG.md` ("no tag and no publishing") |
| **The licence decision for scat-tools** | **not here: the chief engineer's call** as scat-tools' owner. WP8 reports it and says what depends on it (section "Reminder for the chief engineer") | amendment 4, "Points found while drafting" |
| Mission D-13, recommended future work | **not here (WP7)**; WP8 only links to it | amendment 4 "Plan"; board (WP7 row) |
| Running the scenarios, triage, fixes to the surface or the entries | **not here (WP6e, WP6f, WP6b)** | amendment 2; criteria 4.2 |
| The registry entries' own guidance and attributes (SCAT's, ANT's, the glossary's domain guidance; each process entry's when-and-why) | **not here (the entries, WP6b)**; WP8 points to them and renders what the surface states | WP6b scope, "To WP8"; protocol section 9 |
| A documentation site, a hosted docs service, a graphical interface | not here (OD1) | mission non-goals |

## Terms (proposed)

`glossary.yaml` is the single source of terms. The documents use its terms; a term the documents need that it lacks is added there first, in one append-only block, and nowhere else *(default 7)*. Proposed: **onboarding** (the getting-started paths taken together: what a first user is given, UC-5), **getting-started path** (one path through the onboarding for one process kind, from nothing to a first data product), **generated reference** (the reference rendered from `describe` over an installed pairing, never written by hand), **release set** (the distributions WP8 makes ready, OD2), **release runbook** (the chief engineer's steps to publish, each marked his act). `scripts/check_vocabulary.py` scans the base and, by WP6f's R-4, the surface's package; it does not scan documents (`docs/`), so documents may name SCAT's, ANT's and the agentic entry's words freely. Any code WP8 adds inside `packages/byoo-surface/` is scanned and follows U3-29 (names outside the script's ordinary-word list; a per-word ruling is the ACE's).

## Goals

- **G1. Onboarding.** Three getting-started paths, one per process kind (heavy as in SCAT, light as in ANT, agentic), each from nothing to a first data product, with at least one path set up hosted and a local setup offered where it is honest. Each step states what the user will see, and the path carries or points to its process kind's when-and-why attributes.
- **G2. Documentation for users, authors and operators.** A user guide to the operating surface (MCP and command line); a reference rendered from the surface's self-description; an author's guide from the contracts to a registered entry or a named refusal; an operator's guide to hosting, collective use, store backup and restore, and identity.
- **G3. Documentation that cannot drift unseen.** The reference is regenerated, not written; the onboarding's commands are run by tests; links resolve; coverage of operations and contract elements is checked.
- **G4. Release readiness.** Every distribution in the release set declares its direct imports, carries its licence metadata and bundled notices, builds, installs in a clean environment and passes its checks.
- **G5. The chief engineer's acts left to him, with what he needs.** A release runbook (his steps, "not run") and a licence reminder that says what depends on his answer.

## Non-goals

- **Publishing**: no upload to PyPI or TestPyPI, no account or token, no tag, no GitHub release, no push of anything but `dev` through the PM's gate. Nothing live: no hosted service on a provider (that is WP6f's readiness record and his act).
- **A licence decision** for scat-tools or anything else. WP8 reports; he decides.
- **Code beyond packaging, the reference generator and tests.** No new surface operation, no change to the layer, the adapters, the base (`src/byoo/`) or an entry's behaviour. A documentation need the surface cannot meet goes to the ACE as a need for WP6f or WP6b.
- **D-13**, which is WP7's. **Changing WP6c's criteria or WP6d's scenarios.**
- **A documentation site generator, a docs host, a theme** (OD1).
- **Writing the entries' domain guidance or attributes** (WP6b), or SCAT's own user documents.

## What WP8 inherits (every hand-off found)

Found by grepping `work-packages/WP6*`, `docs/user-testing/`, `docs/surface/`, `docs/registry/` and the mission files for "WP8" (the `WP8` mentions inside `packages/scat-tools/` are scat-tools' own history, a different WP8, and are not inherited).

| Id | Need | Source | Met by |
|---|---|---|---|
| H-1 | A first user reaches a working data product by the onboarding alone; one passing run per process kind, at least one hosted; local optional, never required | UC-5 and its coverage; criteria 4.2 (WP8 row); SC-F.1; `scenarios.md` section 7 | G1; R-1, R-2 |
| H-2 | The onboarding states the results the user will see at each step (UC-5 (ii)) | protocol section 9, first WP8 row; `WP6d-review.md` (UC-5 and SC-F.1 rows; the UC-5 delta) | R-2 |
| H-3 | The onboarding carries, or points to, the process kind's when-and-why attributes | protocol section 9, first WP8 row; `WP6d-review.md` F-5; WP6f F-1, R-7; `design.md` section 13 (`surface.attributes`) | R-3 |
| H-4 | The user can state a reason for the process kind citing those attributes (UC-1a (i); the reason statement SC-F.1 records in E-10) | UC-1a (i); `WP6d-review.md` UC-5 delta ("the reason statement (UC-1a i)") | R-3 |
| H-5 | An onboarding for each process kind, an author's guide, and an operator's guide with **a part on collective use**, in the versions WP6e records (E-2) | protocol section 9, second WP8 row; `WP6d-review.md` SC-3.2 | R-1, R-5, R-8; OD5 |
| H-6 | The documentation suffices without internals (no source, tests or ontology contents beyond the documents) | UC-25; criteria 4.2 | R-4 |
| H-7 | The author's guide carries a tool maker from the contracts to a tool or a named refusal, including the refusal for missing attributes | UC-17, UC-19; criteria 4.2 | R-7 |
| H-8 | The operator's guide lets a person do what UC-3 (several writers, identities, `STATE_CHANGED`) and UC-4 (hosted first, local equal) require | criteria 4.2 | R-8 |
| H-9 | The onboarding lands before WP6e's last pass; WP8 finishes after WP6e, documenting the surface as user testing left it | ruling 19:43 (`WP6c-decisions.md`); amendment 4 "Plan"; criteria 4.2; protocol section 8 | unit order; R-15 |
| H-10 | The reference is rendered from `surface.describe` (the same list as MCP `tools/list` and `describe --json`) | `design.md` 5.3 and 13; WP6f R-6 and inconsistency 8 | R-6 |
| H-11 | The reference is generated from the installed pairing alone, with no instance or binding | `WP6f-decisions.md` 02:14 ("WP8 generates the reference from the installed pairing alone") | R-6 |
| H-12 | The operator's guide is built on WP6f's readiness record (`docs/surface/readiness.md`) and `deploy/`, both from WP6f-U11 | WP6f scope D-7 and "Disjointness" (WP8); `design.md` 12.3, 13 | R-8 |
| H-13 | Every third-party module a package imports directly is declared, with constraints that admit the locked versions, and a test fails on an undeclared import, before anything is published (byoo-surface's `mcp/sdk.py`: starlette, uvicorn, anyio, httpx, pydantic; rdflib for export; found here also: ant-entry imports rdflib and declares only `byoo`) | `WP6f-decisions.md` 02:25 and 02:58 | R-10 |
| H-14 | byoo-surface's `pyproject.toml` has no licence field; WP8 adds it at release readiness (found here also: ant-entry's has none) | `WP6f-decisions.md` 00:04 | R-11 |
| H-15 | ANT's entry ships ant-rdf data under CC0 and CC-BY-4.0; its notices travel with the package | amendment 4, "Points found while drafting" | R-11, R-12 |
| H-16 | scat-tools has no licence file of its own; scat-tools must carry one before byoo ships SCAT's entry, or SCAT's entry stays outside the published package: the chief engineer's call | amendment 4, "Points"; board (WP8 row); TS-F5 stability table | the reminder; OD3; R-14 |
| H-17 | How byoo-surface ships with byoo is WP8's release question | WP6f OD4 (a) | OD2 |
| H-18 | A hosted service sets only operator-installed pairings; makers assemble through the base API (so the author's and operator's guides say how a maker's entry reaches a hosted service) | WP6f OD2 (a), `WP6f-decisions.md` 21:30; protocol section 9 (assembly for a maker with only a client) | R-7, R-8 |
| H-19 | Where each process entry's attributes are read, for the onboarding | WP6b scope, "Disjointness" and "To WP8" | R-3 |
| H-20 | Optional attribute keys beyond the four (when to choose; how much a person underwrites): no action, the entries may state them | `docs/registry/readings.md` R-N26 (B1; WP8) | R-3 (renders whatever keys an entry states) |
| H-21 | The documents each persona's briefs list: onboarding (per path), user guide, reference, registry entries, domain guidance, operator's guide (collective part), author's guide, contracts | `scenarios.md` briefs; `personas.md` table ("Documents read") | R-1, R-4, R-5; OD5 |

## The five documents and their readers

The readers are WP6d's personas: P1 SCAT coder, P2 ethnographer and P3 literature reviewer (no programming; P2 and P3 work through an assistant agent over MCP), P4 operator (command line, scripting, MCP), P5 tool maker (schemas and specifications, never the base's code).

| Document | Reader (persona) | Depends on | Home *(default 1)* |
|---|---|---|---|
| Getting-started paths: heavy, light, agentic | first user of P1, P2, P4 (SC-F.1) | WP6f's surface and U11's disposable form; WP6b-1's attributes; WP6b-2's agentic entry and registry | `docs/guide/getting-started/` |
| User guide (MCP and command line) | P1 to P4 | WP6f as merged | `docs/guide/user.md` |
| Generated reference | P1, P4, P5; P2 and P3 through their agent | `describe` (WP6f U8, U9, merged) | `docs/reference/` |
| Author's guide (write and register an entry) | P5 | WP6b-1's contract amendments; WP6b-2's registry (B0) | `docs/guide/author.md` |
| Operator's guide (hosting, collective use, backup and restore, identity) | P4, and P3 for its collective part | WP6f-U11's readiness record and `deploy/` | `docs/guide/operator.md` |

`docs/guide/` and `docs/reference/` are new and are WP8's alone; `docs/` already holds the builders' records (`contracts/`, `registry/`, `surface/`, `user-testing/`, `ant/`, `mechanics/`, and WP6b-2's `agentic/` and `glossary/` to come), which are not for users. Two new directories keep the user's set apart, so that a brief can name it (E-2) and a reviewer can grep it. The root `README.md` gains one pointer to `docs/guide/` (it now says "Nothing is built yet").

## Blast radius

**WP8 owns:** `docs/guide/**`, `docs/reference/**` (the generator script and its output), `docs/release/**` (the readiness record and runbook), `tests/release/**`, `tests/guide/**`, the root `README.md` (its status line and one pointer), one append-only block of `glossary.yaml`, and `work-packages/WP8-*` apart from those the ACE writes.

**Only on the ACE's word** (`ORG.md`: `pyproject.toml` and `uv.lock` are the ACE's): every member's `pyproject.toml` (`packages/byoo-surface/`, `packages/ant-entry/`, WP6b-2's entries when they exist, and `packages/scat-tools/pyproject.toml` only as OD3 decides), the root `pyproject.toml`, `uv.lock`, and any `LICENSE` or `NOTICE` file added inside a member. Each such diff comes to the ACE before merge.

**Never edited by WP8:** `src/byoo/**`; any member's `src/**` (a declared-import fix is made in metadata, never by changing an import); `packages/scat-tools/**` beyond its `pyproject.toml` as above; `docs/contracts/**`, `docs/surface/**`, `docs/registry/**`, `docs/user-testing/**`; `deploy/**`; `scripts/**`; `.github/`; `baselines/**`; every test outside `tests/release/` and `tests/guide/`; `work-packages/{board,INDEX,driver-log}.md` and every `*-decisions.md`; the ant-rdf clone, glossary-complex and every private repository.

## Deliverables

| ID | Deliverable | Serves |
|---|---|---|
| D-1 | **The onboarding**: three getting-started paths in `docs/guide/getting-started/` | G1 |
| D-2 | **The user guide** | G2 |
| D-3 | **The generated reference**, its generator and its tests | G2, G3 |
| D-4 | **The author's guide** | G2 |
| D-5 | **The operator's guide**, with a part on collective use | G2 |
| D-6 | **The documentation tests** in `tests/guide/` (commands run, links, coverage, reproducibility) | G3 |
| D-7 | **Packaging**: declared imports, licence fields and notices for each distribution in the release set, and `tests/release/` (undeclared-import test, build and clean-install test, licence-presence test) | G4 |
| D-8 | **The release readiness record and runbook** (`docs/release/`): what was built and checked, at which commit, and the chief engineer's steps, each marked his act and "not run"; the licence reminder | G4, G5 |
| D-9 | **Records**: the glossary block, `WP8-review.md`, the versions of each document handed to WP6e | all |

Traceability: G1 by D-1, D-6; G2 by D-2 to D-5; G3 by D-3, D-6; G4 by D-7, D-8; G5 by D-8.

## Requirements

| ID | Requirement | Checked by |
|---|---|---|
| R-1 | **Three paths.** One getting-started path per process kind (heavy, light, agentic), each ending in an instance set, at least one action landed through the step, and a data product exported with its provenance (UC-5 (iii)). At least one path is set up hosted; a local setup is offered where it works, and no path requires local | inspection against UC-5; R-2's test per path |
| R-2 | **Every step followable, every stated result true.** Each step that runs a command names the result the user will see. A test runs each path's commands as written, in a fresh temporary environment, against the disposable form of WP6f-U11 (hosted form: the service process and test identity provider started by the test; no account, no provider), and asserts each stated result | `tests/guide/test_getting_started.py`, one case per path; a reviewer's probe: a changed stated result in a scratch copy makes it fail |
| R-3 | **The attributes are carried.** Each path shows, or links to the surface's reading of, its process entry's when-and-why attributes as the entry states them (every key, the four and any further), and invites the user's reason to cite them | a test that reads `attributes` for each process entry and checks every key appears in, or is linked from, its path |
| R-4 | **No internals needed.** No document in `docs/guide/` or `docs/reference/` sends the reader to source code, tests, or an ontology's contents beyond the entry's own guidance; every link resolves inside the user's set, to the registry entries' readable form, or to a public URL | `tests/guide/test_links.py` (every relative link and anchor resolves; no link into `src/`, `packages/*/src/`, `tests/`, `work-packages/`); a reviewer's read |
| R-5 | **The user's set is named.** A list states which documents make up the set each persona is given (H-21), with their versions, so WP6e can fill E-2 | inspection of `docs/guide/README.md` against `personas.md` |
| R-6 | **The reference is generated and complete.** The generator reads `describe` over each installed pairing alone (no instance, no binding, H-11) and renders every operation with its parameters and returns, and each entry's attributes. "Every" is checked: the test takes the set of operation names (and, per operation, parameter names) that `describe` returns for each installed pairing and asserts each appears in the rendered reference, and that the reference names nothing `describe` does not return. Generating twice gives the same bytes; the committed reference equals a fresh generation | `tests/guide/test_reference.py` (coverage both ways; byte equality of two runs; committed equals fresh) |
| R-7 | **The author's guide covers the contracts an author needs.** It takes a maker from an empty entry to a registered entry and an assembled pairing or a named refusal (UC-17, UC-19), and says how an entry reaches a hosted service (H-18). "Every contract element an author needs" is checked: every element a declaration supplies (the PC and DC elements marked as supplied by an entry, the attribute element PC-33, names and versions PC-34 and DC-14) and every assembly reason `RR-n` is cited at least once in the guide | `tests/guide/test_author_coverage.py`, reading the element and reason ids from `docs/contracts/` and grepping the guide; one worked example in the guide is assembled by the test |
| R-8 | **The operator's guide covers hosting, collective use, backup and restore, identity.** Hosting follows the readiness record and `deploy/` (the provider and accounts stay his steps); collective use covers identities and roles, concurrent writers and `STATE_CHANGED`, snapshots (UC-3); backup and restore of the store is stated as commands a test runs on the disposable form; local and hosted give equal results (UC-4) | `tests/guide/test_operator.py` (backup, restore and compare on the disposable form); inspection against UC-3, UC-4 |
| R-9 | **Confidentiality.** No document holds private repository content; ant-rdf is cited at `d71b34e` and only its public content; no glossary-complex definition is copied (cleared for private use only); no person of the koi case is named and no koi text is quoted *(default 6)*; no scat-tools vault or private review content; examples use public or synthetic data | a grep test over `docs/guide/`, `docs/reference/`, `docs/release/` for the private repository names and the listed markers; the reviewer's read; "none opened" stated for `dsg-ant-private` |
| R-10 | **Imports declared.** Every third-party module each distribution in the release set imports directly is declared in its metadata with a constraint that admits the locked version. A test fails on an undeclared import | `tests/release/test_declared_imports.py` (walks each member's sources, maps imports to distributions, compares with the declared set); a planted undeclared import in a scratch copy is caught |
| R-11 | **Licence metadata.** Each distribution in the release set states its licence (SPDX) and lists its licence files; ANT's ant-rdf notices (CC0, CC-BY-4.0) are in the entry's distribution | `tests/release/test_licences.py`, on the built wheels and sdists |
| R-12 | **Builds and installs cleanly.** Each distribution in the release set builds; the set installs from the built artefacts alone into a fresh virtual environment outside the workspace; the installed set imports, `byoo-surface describe` runs on an installed pairing, and the installed package's own smoke checks pass; every bundled licence file is present in the installed artefacts | `tests/release/test_build_install.py`, run by `scripts/check.sh --full` (slow tier); no network beyond the package index cache the lock already uses |
| R-13 | **The checks still pass.** `scripts/check.sh --full` exits 0 at every WP8 merge, with SCAT's counts as `baselines/scat-tools.md` stands | the PM's gate |
| R-14 | **Nothing published, nothing live.** No unit uploads, tags, creates a release, creates an account or token, or deploys to a provider. The runbook marks each such step as the chief engineer's act and "not run" | the reviewer's read of the units' commands and the runbook; `git tag --list` unchanged across WP8 |
| R-15 | **Documented as WP6e left it.** After WP6e's acceptance, every document is revised to the surface and entries as they then stand, the reference regenerated, and every test of R-2 to R-12 rerun on that head | W-E's record in `WP8-review.md`, naming the head |
| R-16 | **The blast radius holds**, and needs found outside it are raised to the ACE | `git diff --name-only` per unit, read against the table |

## How the documentation is tested

Documentation is code for this purpose: what can be run, is run. The onboarding's commands run in a fresh temporary environment against the disposable local form, and the results each step states are asserted (R-2). Links and anchors are checked (R-4). The reference is regenerated and compared byte for byte (R-6). The author's guide's worked entry is assembled (R-7), and the operator's backup and restore are run (R-8). Coverage is checked both ways against `describe` and against the contract and reason ids (R-6, R-7). Whether a first user can follow it is not judged here: only WP6e's loop judges that (UC-5, V-3).

## Unit split

Each unit is its own branch in its own worktree, built by one activity-specific agent, checked by a fresh reviewer who runs the stated checks and at least one probe per requirement, and merged through the PM's gate (`--full` for units that touch packaging or tests, the fast check for documents only). One writer per blast zone. Sizes are rough *(default 9)*: S about half a day, M about one agent-day, L about two.

| Unit | Role | Size | Files (its own set) | Carries | Waits on | Start |
|---|---|---|---|---|---|---|
| **W-A** packaging: declared imports, licence fields and notices, build and clean-install, licence presence | release engineer | M | members' `pyproject.toml` (the ACE's word), `tests/release/**` | R-10 to R-12; H-13 to H-15 | approval; OD2, OD3 | **now** (members present now; WP6b-2's entries are covered when they land, since the tests walk every member) |
| **W-B1** reference generator and its tests | Python developer | S | `docs/reference/**`, `tests/guide/test_reference.py` | R-6; H-10, H-11 | approval (`describe` is on `dev`) | **now** |
| **W-B2** the three getting-started paths and their tests | technical writer, then test engineer | L | `docs/guide/getting-started/**`, `docs/guide/README.md`, `tests/guide/test_getting_started.py`, `test_links.py`, the glossary block, `README.md` pointer | R-1 to R-5, R-9; H-1 to H-5, H-19 to H-21 | WP6f-U11 (`deploy/`, the disposable form) and U12; WP6b-1's attributes (A5) for heavy and light; WP6b-2 (B0, B1) for the agentic path | waits; heavy and light first |
| **W-C1** user guide | technical writer | M | `docs/guide/user.md` | R-4, R-9; H-6 | WP6f merged (U4b, U10, U11) | drafting may start on `design.md`; lands after WP6f |
| **W-C2** author's guide | technical writer, then test engineer | M | `docs/guide/author.md`, `tests/guide/test_author_coverage.py` | R-7; H-7, H-18 | WP6b-1 accepted; WP6b-2's B0 for registering | waits |
| **W-C3** operator's guide | technical writer, then test engineer | M | `docs/guide/operator.md`, `tests/guide/test_operator.py` | R-8; H-5, H-8, H-12, H-18 | WP6f-U11 (readiness record, `deploy/`) | waits |
| *Hand-off to WP6e* | PM | — | the versions of D-1 to D-5 recorded | H-9 | W-B2, W-C1 to W-C3 (OD5) | before WP6e's last pass |
| **W-D** release readiness record and runbook | release engineer | S | `docs/release/**` | R-14; H-16, H-17; the reminder | W-A | after W-A |
| **W-E** documented as WP6e left it, and the review | technical writer; a fresh reviewer | M | the documents above, `WP8-review.md` | R-13, R-15, R-16 | WP6e accepted | last |

Order: W-A and W-B1 start on approval, in parallel (disjoint files). W-B2's heavy and light paths start when WP6f-U11 and WP6b-1's attributes are in; the agentic path follows WP6b-2's B1. W-C1 to W-C3 run in parallel as their inputs land. The hand-off to WP6e happens before its last pass, as the 19:43 ruling requires; WP6e's earlier passes are diagnostic for UC-5 (criteria V-3). W-D follows W-A. W-E is last, after WP6e. About 9 to 10 agent-days at these sizes, of which about 1.5 can start now.

## Risks

1. **The documents drift from the surface.** WP6e will change the surface. Mitigation: the reference is generated (R-6); the paths' commands and stated results are tests (R-2); W-E revises after WP6e (R-15).
2. **The onboarding can be judged only by WP6e's loop.** A test can show the commands run, not that a first user follows them. Mitigation: the hand-off lands before WP6e's last pass; UC-5's findings come back through WP6e's triage.
3. **The licence gap blocks the heavy path from PyPI.** SCAT's process and domain entries live in scat-tools. If scat-tools does not ship, a user installing from PyPI has no heavy-process entry. Mitigation: OD3; the reminder; the runbook makes the scat-tools step conditional on his answer.
4. **Inputs land late.** W-B2 and W-C waits on WP6b-2 and WP6f-U11. Mitigation: heavy and light paths first; the agentic path follows WP6b-2; nothing is claimed before it is shown.
5. **Clean-install testing needs packages outside the workspace.** Mitigation: R-12 installs from built artefacts and the lock's resolved versions; no new dependency, no account.
6. **Confidentiality in examples.** Mitigation: R-9; synthetic or public data only; hotel-keys rather than koi for the light path's example *(default 6)*.

## Findings and inconsistencies seen (for the ACE)

1. **"No licence file" is narrower than stated.** Amendment 4, the board and TS-F5 say scat-tools has no licence file. But the chief engineer chose "Apache-2.0, DSG" on 20 Dec 10:22 (`MISSION-decisions.md`), and byoo's root `NOTICE` says `packages/scat-tools/` is "licensed here under the same terms". What is missing: the upstream `DynamicalSystemsGroup/scat-tools` has no licence file; `packages/scat-tools/` has none of its own, and its `pyproject.toml` has no licence field, so a scat-tools distribution built today would carry no licence. Whether the root `NOTICE` settles it for a published scat-tools distribution is his call (the reminder below).
2. **koi.** The brief for this scope says koi's names and text never appear in documentation; the chief engineer said on 21 Dec 15:36 (`WP6-decisions.md`) that "the koi example is okay to keep without psuedononymizing". This scope follows the stricter rule for the user's documents *(default 6)*; the ACE may relax it.
3. **More than the onboarding must land before WP6e's last pass.** The 19:43 ruling names only the onboarding, but WP6d's briefs give users the user guide, the reference, the author's guide and the operator's guide's collective part (H-21), and UC-17 and UC-25 test them. OD5.
4. **The heavy process lives inside scat-tools** (`scat_tools/process/`), so the release set question (OD2) and the licence (OD3) are linked: without scat-tools there is no heavy entry to install.
5. **ant-entry imports rdflib and declares only `byoo`**, the same gap as byoo-surface's (H-13); and it has no licence field (H-14). Found here; carried by R-10, R-11.
6. **byoo-surface's store runs the `git` executable** (TS-F2 B). A clean install needs git on the machine; the onboarding and the operator's guide state it as a prerequisite *(default 8)*.

## Definition of good

- A person who has never used byoo picks a process kind from what its entry says about when and why, follows one page, and holds a data product that says who did what and why, hosted or on their own machine. A tool maker writes an entry from the author's guide alone. An operator puts an instance in front of a team from the operator's guide and the readiness record. No sentence of the documentation can go stale without a test failing. The chief engineer publishes by following one runbook, with nothing done for him that is his to do.

## Definition of good enough

- R-1 to R-16 met, each with its stated check run and its output kept in `WP8-review.md`.
- D-1 to D-5 handed to WP6e before its last pass, with versions recorded (H-9); UC-5 judged in that pass, and any UC-5 or UC-25 finding WP6e assigns to WP8 dispositioned.
- After WP6e: the documents revised, the reference regenerated, R-2 to R-12 rerun on that head (R-15).
- Every distribution in the release set builds, installs cleanly and passes its checks with every bundled licence present (R-10 to R-12), scat-tools as OD3 decides.
- The runbook and the licence reminder are in `docs/release/`; nothing was published (R-14).
- The ACE has recorded its own `scripts/check.sh --full` at the final merge.

## Definition of done

Good enough is met, **no open item remains unresolved**, and the supervisor has accepted the work by the acceptance record above.

## Agent's defaults

The ACE's approval of this list is one item. Each default is marked *(default)* where it appears.

1. **Homes:** `docs/guide/` for the onboarding and guides, `docs/reference/` for the reference and its generator, `docs/release/` for the readiness record and runbook; tests in `tests/guide/` and `tests/release/`.
2. **The generated reference is committed**, with a test that a fresh generation equals it byte for byte (R-6), so a reader without the tools still has it and a diff shows every change to the surface.
3. **The reference generator lives in `docs/reference/`** as a script beside its output (the pattern of `docs/contracts/check.py` and `docs/coupling-build.py`), not in the surface's package, so the surface's code is untouched.
4. **The paths' pairings** are those SC-F.1 plans (heavy with SCAT's domain, light with ANT on hotel-keys, agentic with the glossary domain), with the fallback SC-F.1 names; the hosted path is the light one unless W-B2 finds another works better, with the choice recorded.
5. **The doc tests run in `--full`** (the slow tier) when they start services or build distributions, and in the fast tier otherwise.
6. **koi** is not named and its text not quoted in the user's documents; examples use hotel-keys, SCAT's public template corpus or synthetic data (finding 2).
7. **New terms** go into one append-only `glossary.yaml` block before they appear in a document.
8. **Prerequisites** stated by the onboarding: Python 3.12, uv or pip, git (finding 6), an MCP client for the agent-facing paths.
9. **Sizes** are rough guides for the PM, rechecked when each unit starts.

## Open decisions (for the ACE; problem-level only)

- **OD1. Format and home of the documentation.** (a) Plain Markdown in the repository under `docs/guide/` and `docs/reference/`, read on GitHub, with no site generator (*recommended*: no new dependency, and what the tests check is what the user reads; a site is a D-13 candidate). (b) A static site from the same Markdown (scat-tools' docs group already locks mkdocs-material), built but not hosted. (c) A hosted documentation site: a live service, so the chief engineer's act.
- **OD2. The release set and its names.** (a) One distribution per workspace member: `byoo` (the base), `byoo-surface`, and each entry under a `byoo-` prefixed name (for example `byoo-ant` for today's `ant-entry`), with the runbook publishing them in dependency order (*recommended*: matches the workspace as built, keeps the base free of surface and entries, and lets an entry be withheld, as OD3 may need). (b) A single `byoo` distribution carrying the base, the surface and the entries: one install, but members' code moves and the base's distribution then holds pairing content. (c) Only `byoo` and `byoo-surface`; entries not published: the onboarding then cannot reach any pairing from PyPI.
- **OD3. scat-tools in the release set, given the licence gap.** (a) W-A makes scat-tools build-ready (licence field and files per the root `NOTICE`, declared imports, the same tests), and the runbook marks its publication conditional on the chief engineer's licence answer (*recommended*: no decision is taken for him, and the heavy path is ready either way). (b) scat-tools is left out of the release set; the heavy path's onboarding is written for a workspace checkout only. (c) WP8 waits for his answer before any scat-tools packaging.
- **OD4. Version scheme.** (a) PEP 440 versions starting at `0.1.0`, the same number across byoo's own distributions for the first release (*recommended*: 0.x says the interfaces may still change; one number makes the set's compatibility plain). (b) Independent versions per distribution from the start. (c) Calendar versions.
- **OD5. What must land before WP6e's last pass.** (a) A first version of all five documents (the three paths, the user guide, the reference, the author's guide, the operator's guide with its collective part), revised again after WP6e (*recommended*: WP6d's briefs give users these documents, and UC-17 and UC-25 cannot be judged without them). (b) Only the onboarding, as the 19:43 ruling reads literally; the other documents land after WP6e, and the scenarios that list them are diagnostic for UC-17 and UC-25.
- **Agent's defaults**, as one item.

## Reminder for the chief engineer (his decision; WP8 reports it)

scat-tools' licence. You chose Apache-2.0 for byoo, copyright DSG, on 20 Dec, and byoo's root `NOTICE` says it covers `packages/scat-tools/`. But the scat-tools repository itself has no licence file, and the member in byoo has none of its own and no licence field. Before anything containing SCAT's code is published, decide: (a) confirm Apache-2.0 for scat-tools (add the licence to the scat-tools repository and let WP8 put it in the member), or (b) keep scat-tools out of what is published. What depends on it: the scat-tools distribution; SCAT's process and domain entries (the heavy process lives in it); the heavy getting-started path from PyPI; and the release runbook's scat-tools step. Nothing else in the release set depends on it.

## Traceability

- **Mission G9** by G1 to G5. **Mission D-12** by D-1 to D-5. **Mission R-16**: "a first user reaches a working data product by following the onboarding alone" by R-1 to R-3 and UC-5 in WP6e's last pass; "covers every operation of the surface and every contract element an author needs" by R-6, R-7; "builds, installs in a clean environment and passes its checks; every bundled licence is present" by R-10 to R-13. **Mission D-13**: WP7; linked only.
- **Inherited needs:** H-1 R-1, R-2; H-2 R-2; H-3, H-4 R-3; H-5 R-1, R-5, R-8, OD5; H-6 R-4; H-7 R-7; H-8 R-8; H-9 unit order, R-15; H-10, H-11 R-6; H-12 R-8; H-13 R-10; H-14, H-15 R-11, R-12; H-16 the reminder, OD3, R-14; H-17 OD2; H-18 R-7, R-8; H-19, H-20 R-3; H-21 R-1, R-4, R-5, OD5.

## Inputs read

`AGENTS.md`; `ORG.md`; `MISSION.md` (G9, D-12, D-13, R-16, non-goals, good enough); `work-packages/MISSION-amendment-4.md`; `work-packages/MISSION-decisions.md` (20 Dec 10:22 licence; 21 Dec 19:27; 22 Dec 02:29); `work-packages/WP6c-decisions.md` (19:43); `work-packages/README.md`; `notes/architecture-practice.md`; `work-packages/WP6b-scope-of-work.md` and `WP6b-1-decisions.md`; `work-packages/WP6f-scope-of-work.md` and `WP6f-decisions.md`; `work-packages/WP6d-scope-of-work.md`, `WP6d-review.md`; `work-packages/WP6c-review.md`; `work-packages/WP6-decisions.md` (15:36); `work-packages/board.md` (WP6b, WP6e, WP6f, WP7, WP8 rows); `docs/user-testing/criteria.md` (UC-1a, UC-3 to UC-5, UC-17, UC-19, UC-25, V-3, E-2, section 4.2), `protocol.md` (sections 8, 9), `personas.md`, `scenarios.md` (briefs; SC-F.1); `docs/surface/design.md` (5.3, 12.3, 13, U3-29), `docs/surface/needs.md` (OP-13); `docs/registry/readings.md` (header, R-N26, section 5); `glossary.yaml`; `pyproject.toml` and each member's; `LICENSE`, `NOTICE`; `scripts/check.sh`, `scripts/check_vocabulary.py` (headers); the direct imports of `src/byoo/`, `packages/byoo-surface/src/`, `packages/ant-entry/src/`. Not read: `dsg-ant-private` (none opened); no command was run inside the ant-rdf or glossary-complex clones.
