# WP5a — Scope of work: the base carved, part (a) process (stage engine, statuses, admissibility, the `done` refusal and locks)

| | |
|---|---|
| **Status** | DRAFT. Approved only by the recorded act below. Nothing in this package is executed before then. |
| **Supervisor (accountable)** | mzargham |
| **Repository** | `DynamicalSystemsGroup/byoo`; this document at `work-packages/WP5a-scope-of-work.md` |
| **Approval record** | Verbal, quoted verbatim with the time in `work-packages/WP5a-decisions.md` (OD-7). Under the mandate in `work-packages/driver-log.md` the ACE holds this gate. |
| **Acceptance record** | Verbal, quoted verbatim with the time in `work-packages/WP5a-decisions.md` (OD-7). The ACE holds this gate, on its own independent verification; the supervisor sees the result in the milestone M2 PR. |
| **Precondition** | WP2, WP3 and WP4 are accepted (`work-packages/INDEX.md`): TS-1 is decided, the contracts are amended by the ACE's calls C-1 to C-16, and SCAT is in the tree with `scripts/check.sh --full` green at 5741 passed, 26 skipped on macOS (`baselines/scat-tools.md`). |

**Numbering.** The goals, deliverables and requirements below (G1, D-1, R-1, ...) are local to WP5a. Items of `MISSION.md` are cited as "mission G1", "mission R-1" and so on; `PC-n` and `RR-n` are the elements of the process contract and the assembly checks (`docs/contracts/`); "input n" is an entry of D-1 section 11 (`docs/d1-commonality-variability.md`); C-n are the ACE's dispositions in `work-packages/WP3-decisions.md`.

## Purpose

`work-packages/breakdown.md` carves the base out of SCAT in parts, each its own scope. This is part (a), the **process** side. Today SCAT's process is hard-coded: a stage engine that reads and moves one stage in `lifecycle.toml`, the status set (`stub`, `draft`, `done`) and its initial value, the actions each stage offers (with the set of reading actions as a code constant), four refusals that lock a `done` narrative, the two operations that rewrite a `done` narrative and keep its status, the refusal to set `done` while errors stand, and the rule that the assistant neither sets nor leaves `done`. D-1 finds these are mechanism mixed with SCAT's policy (inputs 4, 6, 8, 22).

This package moves the mechanism into `src/byoo/` as a generic process engine, and SCAT's content into SCAT's process-ontology instance, in behaviour-preserving steps with `scripts/check.sh --full` green at each step. The outcome is that the base carries no stage, status, role or permission of SCAT (mission R-1), a second pairing with a different permission rule behaves accordingly (mission R-2), and SCAT behaves exactly as before (mission R-4). It must not need the conformance engine and must not touch storage: the process engine works on a state it reads and writes through a port, and SCAT's port keeps its current files.

## Goals

<!-- Feasible set: what must be achieved. -->

- **G1. A generic process engine in the base.** `src/byoo/` holds the mechanism of the process contract for the elements listed under "Process elements in scope", and nothing of SCAT or ANT. It runs on a process ontology and a state port, with no domain ontology and no store of its own.
- **G2. SCAT's process, as an instance.** SCAT's stages and transitions, its ordered status set and initial status, its status-bearing types, its admissibility table with its exemption and its always-open actions, its roles and permissions, and the guard on the top status are data of one process-ontology instance, and the coded constants and literals they replace are gone from SCAT's process-side code.
- **G3. SCAT's behaviour preserved.** The SCAT pairing passes SCAT's existing suite unchanged in behaviour at every step, and every refusal and result document it emits is what it emitted before.
- **G4. The base holds no policy.** A second, test-only pairing with different stages, statuses and permission rules behaves according to its own rules on the same engine, and a script shows no SCAT or ANT word in the base's code.
- **G5. The process half of assembly.** A malformed process ontology is rejected at assembly with a stated reason, for the rejection reasons of the process half (below).
- **G6. A blast radius disjoint from WP5b.** The files and modules this package changes are named, and WP5b (the domain part, drafted in parallel) changes none of them except under the rule for shared files.

## Process elements in scope

From `docs/contracts/process-contract.md`, as amended by C-1, C-3, C-5 and C-9:

| Group | Elements | What WP5a does with them |
|---|---|---|
| Status | PC-3, PC-4, PC-5, PC-6; PC-2 for SCAT's one listed field | The ordered status set with its least element and an "at or above" comparison, the initial status, the status-bearing types, and status changes as declared actions (C-1). The field that holds a status stays where it is stored today; the process ontology only lists it |
| Stages | PC-7, PC-8, PC-9, PC-10, PC-11, PC-12 | The stage set and the unrecorded stage; transitions as tuples, only listed transitions exist; detect predicates advise and never move state (C-9: a base test); person predicates; the registry of reader functions; deciders. The base owns reading and moving the stage (C-3). A pairing with one stage or none and no transition is well formed (C-5) |
| Admissibility | PC-13, PC-14, PC-15, PC-16 | Declared actions, the admissibility table, declared exemptions, the always-admissible set |
| Guard | PC-17, and of PC-18 only what SCAT's guard uses | The guard hook; its predicate is a function the pairing supplies and names, which asks the domain side (SCAT's existing done check). C-1: SCAT's status-following constraints stay soft; the `done` refusal is a transition guard that reads them |
| Roles | PC-20, PC-21, PC-22, PC-23 | Roles with a kind; a machine role never decides a person predicate; permissions as data with an enforcement mode (enforced by the base, or enforced outside it and only recorded); attribution required, optional or none per action |
| Refusals | PC-25, the kinds these elements raise | Not admissible; not permitted for the role; guard failed; decider not allowed; undeclared move; machine role deciding a person predicate; required actor missing |

**Not in scope** (named so the review does not look for them): PC-19 evaluation under a hypothetical status (open decision OD1); PC-24 role voice (the wording stays in SCAT's instance; the split of `prompts.py` is WP5b's, input 15); PC-26 to PC-31 (signatures, tiers, waivers, plan mode, atomic apply: part (c) and later); PC-1's storage side; the coupling form (`CC-n`), `requiredFrom` and the BY_STATUS ladder (part (c)); the pair check against a domain ontology (part (c)).

## Non-goals

<!-- Feasible set: the boundary. Keeps the package small. -->

- **Storage.** No change to where or how stage, status or any record is stored or read: `lifecycle.toml`, the `status:` frontmatter line, the vault, and the functions that read and write them stay as they are. D-6 is open and a spike (WP2b) runs in parallel. The base reaches state only through a port that SCAT implements with its present code.
- **The conformance engine.** No SHACL, no rule form, no check registry (TS-1 is decided; the domain part, WP5b, and part (c) use it). The guard calls SCAT's existing done check as it is.
- **The domain side.** The TBox loader, the check registry and rules by status, templates and guidance, and `prompts.py` are WP5b's. WP5a touches `tbox.py` only for the status seam (see "Blast radius").
- **Coupling, waivers, tiers, plan mode, atomic apply, signatures, the pair check, assembly of a pair** (part (c)); **serialization and storage per WP2** (part (d)).
- **ANT's process ontology** (WP6), and any ANT term in the base beyond what R-2 below needs for the vocabulary script.
- **A change to SCAT's user-facing behaviour**, wording, result documents, schema (`machine-interface.schema.json`) or guide content (mission non-goal). Gating that the Python API does not do today is not added.
- **New interfaces, performance work, releases, and any change to `MISSION.md`** (mission R-10: anything found goes to the decisions log as an amendment candidate).
- **Merging to `main`.**

## Blast radius

WP5a **owns** the following. WP5b must not edit them.

**In `src/byoo/` (new):** the whole subpackage `src/byoo/process/` (the engine, the process-ontology structures, the state port, the process half of assembly, typed refusals).

**In `tests/` (new):** `tests/process/` (the engine's tests and the test pairing for mission R-2), and the vocabulary script's own test.

**In `scripts/` (new):** the mission R-1 vocabulary script and its fixture.

**In `packages/scat-tools/`:**

| Path | Ownership |
|---|---|
| `src/scat_tools/process/` (new): SCAT's process-ontology instance, its reader functions, its state-port adapter | WP5a |
| `src/scat_tools/mcp_server/stage.py`, `mcp_server/detects.py` | WP5a, whole files |
| `src/scat_tools/ops/status.py`, `ops/edges.py`, `ops/statement.py`, `ops/merge.py`, `ops/rename.py` | WP5a, but only the status and stage handling: the done refusals and locks, the exemption, the set-status guard. The rest of each file is untouched |
| `src/scat_tools/mcp_server/server.py` | WP5a only for the status-setting wrapper and the stage `apply` call; every other tool registration is untouched |
| `src/scat_tools/guides/__init__.py` | WP5a only for the lifecycle part (`STAGES` and the instance read); templates and guidance are WP5b's |
| `src/scat_tools/tbox.py` | The **status seam** only: `statuses`, `NO_STATUS_TYPES` and `carries_status`, which become reads of the process instance. Everything else in `tbox.py` is WP5b's |
| `src/scat_tools/checks/ctx.py` | A region only: the status methods `status_of`, `by_status`, `severity` and `as_done`, and only to read statuses through the status seam (ctx.py:147 reads `TBOX.statuses`); `as_done` and the hypothetical-status behaviour stay byte-identical (PC-19 is built in neither WP5a nor WP5b, OD1). WP5b owns the rest of `checks/**` |
| `ontology/scat.ttl` | A region only: `scat:StatusValues` and the declaration of the status-bearing types (`scat:status`, lines about 269 to 295, and `NO_STATUS_TYPES` in `tbox.py`). WP5b owns the rest of `scat.ttl` |
| `src/scat_tools/mcp_server/gate.py`, `mcp_server/reader.py` | Neither package edits them: `gate.py` is the HTTP key gate and `reader.py` registers the reading tools, and neither names a stage or a status (verified: `reader.py` says it "consults no stage"). The set of reading tool names (`READING`) lives in `stage.py` and is WP5a's |
| `src/scat_tools/cli.py` | Only the stage commands (`which_stage_result`, `set_stage_result` callers), and only if a signature changes |
| `contracts/lifecycle.md` (the data block the consistency test reads) | WP5a |
| Tests: `tests/mcp_server/test_stage_*.py`, `tests/ops/test_ops_done.py`, `tests/ops/test_ops_status.py`, `tests/test_wp45_cli_stage.py`, `tests/contracts/test_lifecycle.py`, and new tests of the process instance | WP5a |

**Not touched by WP5a** (WP5b's, or later parts'): the rest of `checks/**` (including `check_page_at_done`) and of `scat.ttl`, `tbox_view.py`, `templates`, `prompts.py`, the rest of `guides/`, `vault.py`, `ops/files.py` and the line editor and file readers and writers in `ops/status.py` and `stage.py` (storage), `graph.py`, `views`, `plots`, `report`, `draw`, `rdf`.

**Shared files and the reconciled rules** (the same text is used in WP5b). Order: WP5a U1 (wiring: both `pyproject.toml` files' dependency on byoo, `src/byoo/__init__.py`, `scripts/check.sh`) merges first, and WP5b's units start after it.

| File | Rule |
|---|---|
| `scripts/check.sh` | WP5a only. WP5b's own scripts are run by pytest tests, not by new `check.sh` steps |
| `packages/scat-tools/pyproject.toml` and the byoo dependency line | WP5a (U1) only |
| Root `pyproject.toml` | WP5a in U1; WP5b afterwards adds only its pySHACL dependency line |
| `src/byoo/__init__.py` | WP5a creates the file in U1 with its exports; WP5b later adds only its own export lines for `byoo.domain` |
| `glossary.yaml` | Append-only, one block per package; each package appends its own |
| `uv.lock` | The PM regenerates it at the merge gate |
| `tbox.py` | WP5a edits only the status seam (`statuses`, `NO_STATUS_TYPES`, `carries_status`); WP5b owns the rest (loader, facade) and keeps those three names |
| `guides/__init__.py` | WP5a only the lifecycle part; WP5b the rest of `guides/**` |
| `checks/ctx.py` | WP5a only the status methods; WP5b the rest of `checks/**` |
| `ontology/scat.ttl` | WP5a only the status values and status-bearing types; WP5b the rest |
| `baselines/scat-tools.md` | Not edited. New tests go under `tests/` at the root so SCAT's own count stays 5767 (R-1) |
| `work-packages/board.md`, `INDEX.md`, `driver-log.md` | The PM's |

## Deliverables

| ID | Deliverable | Serves |
|---|---|---|
| D-1 | **The process engine**, `src/byoo/process/`: the process-ontology structures, the engine (stage read and move, admissibility lookup, guard evaluation, permission and decider enforcement, typed refusals), the state port, the reader and guard registries, the process half of assembly | G1, G4, G5 |
| D-2 | **SCAT's process-ontology instance and adapters**, `packages/scat-tools/src/scat_tools/process/` and the edits listed under "Blast radius", with the replaced constants and literals removed | G2, G3 |
| D-3 | **The test pairing** (mission R-2), `tests/process/`: a process-ontology instance with different stages, statuses, roles and permission rules, with tests that its rules, and not SCAT's, decide | G4 |
| D-4 | **The vocabulary script** (mission R-1), `scripts/`, wired into `scripts/check.sh` from U6, with a planted-term fixture and its test | G4 |
| D-5 | **The process half of the assembly checks**, in D-1's package, with a test for each rejection reason in scope | G5 |
| D-6 | **The tests of the engine**, one or more per element in scope and per refusal kind, each marked with the `PC-n` it tests | G1, G3, G4 |
| D-7 | **The record**: `work-packages/WP5a-review.md` (with the table of every changed SCAT test, its reason and its approval; the list of removed constants; the diff check of R-12) and `work-packages/WP5a-decisions.md` | G3, G6 |
| D-8 | **The glossary entries** for the terms the base's process code uses, and the wiring in the shared files, per the table above | G1, G6 |

Traceability: G1 by D-1, D-6, D-8; G2 by D-2; G3 by D-2, D-6, D-7; G4 by D-1, D-3, D-4; G5 by D-1, D-5; G6 by D-7, D-8.

## Requirements

Functional and logical level. No requirement names a format, library or engine; the form of the instance data and the port are defaults (below).

| ID | Requirement | Checked by |
|---|---|---|
| R-1 | **Regression oracle (mission R-4, R-9).** After every unit, `scripts/check.sh --full` passes, SCAT's count is the baseline (passed plus skipped 5767; skipped 26 on macOS, up to 33 elsewhere), no SCAT test is deleted or turned into a skip, and any SCAT test that was changed is listed in `WP5a-review.md` with its reason. A test may change only when it asserts an internal (an import path, a moved constant), never a behaviour or an emitted text | `./scripts/check.sh --full` exit 0 and its summary line at each unit's merge; `git diff dev -- packages/scat-tools/tests` read against the list |
| R-2 | **No SCAT or ANT word in the base (mission R-1).** `src/byoo/` holds no stage, status, role, action, tool or record-type name of either pairing. The script reads SCAT's terms from SCAT's process instance (so it cannot drift) and ANT's from a listed term file, scans `src/byoo/` as whole words, and exits non-zero naming each hit. An ordinary English word that is also a term is scanned in code (names and string values) and not in prose; the list of such words is in the script | `uv run python scripts/check_vocabulary.py` exits 0 on the tree; its test plants a SCAT term and an ANT term in a copy of the base and sees exit non-zero naming both; `scripts/check.sh` runs it |
| R-3 | **No policy in the base (mission R-2).** In the test pairing (D-3), whose stages, status names, order, roles and permission rules differ from SCAT's, each rule changes behaviour accordingly: at least one action that SCAT's rules refuse is admitted, at least one that SCAT admits is refused, a role that SCAT's rules bar from the top status may take it and one SCAT lets take it may not, a status lock is absent, and a permission declared "enforced outside the base" is recorded and not refused while the same rule "enforced by the base" is refused (PC-22) | `uv run pytest tests/process -k test_pairing` |
| R-4 | **The stage engine is generic (PC-7 to PC-12, C-3).** The base reads and moves the stage through the port; it moves only by a listed transition; any other move is refused with a refusal that names the move; a move by a role other than the decider is refused when enforcement is declared, and recorded as claimed when it is not; a person predicate with only machine deciders cannot be satisfied (PC-10, PC-21). A pairing with one stage or none and no transition is accepted (C-5) | Tests, each marked with its `PC-n`, on the test pairing and on SCAT's instance; the test for C-5 |
| R-5 | **A detect predicate advises and never moves state (PC-9, C-9).** For every detect predicate of the test pairing and of SCAT's instance, evaluating it leaves the process state unchanged, and a failed detect does not refuse a move a person is permitted to make. The base holds this as a rule: a pairing that declares a predicate which moves state is rejected | Test over all declared detects comparing the state before and after; an assembly test with a deliberately broken instance |
| R-6 | **The status set is process data (PC-3 to PC-6, C-1).** The ordered status set, its least element, the initial status and the status-bearing types come from the process instance; the base offers "at or above" over the order; nothing in `src/scat_tools` outside the instance and `scat.ttl` names the status values as literals in the owned modules; `TBOX.statuses` and the "carries a status" fact are read from the instance through the status seam, and SCAT's reports of them are unchanged | Tests of the order and the comparison on both pairings; `grep` of the owned SCAT modules for the three status words returns only the instance; the existing SCAT tests of `tbox`, `status` and `tbox_view` pass unchanged |
| R-7 | **The admissibility table is process data (PC-13 to PC-16, input 4).** The base looks up an action against the stage and the status of each record it touches, refuses one with no admitting entry, admits a declared exemption and reports that the status was kept, and admits the always-admissible actions without consulting the table. SCAT's four `done` locks (add and remove an edge, add and remove a statement), the exemption of merge and rename, the stage-by-action table and the set of reading tools (`READING`) are entries of the instance; the coded refusals, `READING` and `STAGE_TOOLS` are gone from `ops/` and `stage.py` | Table tests on both pairings; the SCAT tests `test_ops_done`, `test_ops_edges`, `test_ops_statement`, `test_ops_merge`, `test_ops_rename` and the stage tests pass unchanged; `grep -n "READING\|STAGE_TOOLS" packages/scat-tools/src` finds none outside the instance |
| R-8 | **The `done` refusal and the roles are data (PC-6, PC-17, PC-20 to PC-23, inputs 4, 22, C-1).** Setting the top status is a declared status change with a decider and a guard; the guard calls the pairing's function, which runs SCAT's existing done check, and the base refuses the change with the guard's reason when errors stand. The assistant's two refusals (never sets the top status, never moves a page out of it) are permission rules of the instance, and the base enforces them for the identity the front-end binds. The CLI and the Python API bind the identity they have today, so they refuse and admit what they do today | `test_ops_status`, `test_wp8_u1_set_status_check`, `test_mcp_tools` and the MCP status tests pass unchanged; a test that the same engine refuses the same status change for a machine role and admits it for a person role on the test pairing |
| R-9 | **Refusals are typed (PC-25), and the emitted text is unchanged.** Every refusal the engine issues carries one kind of the closed set in scope and states what was found, where, and what is required. SCAT's adapters render each into the text and result document SCAT emitted before, byte for byte, with no new field in `machine-interface.schema.json` | One test per kind; the SCAT golden and schema tests (`test_wp42_golden`, `test_machine_schema`, `test_u8_schema_data`) pass unchanged |
| R-10 | **The process half of assembly (mission R-3, RR-1 to RR-10, RR-12 to RR-22, RR-24, RR-25).** Assembly of a process ontology alone accepts SCAT's instance and the test pairing, and refuses each deliberately broken instance with a message in the form found, where, required, naming the reason. RR-11 is withdrawn (C-9); RR-23 and RR-26 to RR-28 (plan mode, tiers) and the checks that need a domain ontology belong to part (c) | One broken-instance test per RR in scope, in `tests/process/`, named by its RR id; `uv run python docs/contracts/check.py` still passes |
| R-11 | **X_P is checked on its own (PC-1, R-11 of the mission; PH-1).** The engine runs, and its tests pass, with no domain ontology and no coupling constraint. `src/byoo/` imports nothing from `scat_tools` (or any pairing), and `byoo.process` imports nothing from `byoo.domain` | `uv run pytest tests/process -k independence` (imports `byoo.process` with `scat_tools` blocked in `sys.modules`); `uv run python scripts/check_vocabulary.py --imports` scans `src/byoo/` for imports of `scat_tools` and of `byoo.domain` from `byoo.process` |
| R-12 | **Storage is untouched (non-goal; D-6).** The functions that read or write the stage file, the `status:` line and any vault file have no changed line, and the base reaches state only through the port (tested on an in-memory port, then on SCAT's adapter, which delegates to the unchanged functions) | `git diff dev -- packages/scat-tools/src` shows no hunk inside the named reader and writer functions (listed in `WP5a-review.md`); the engine's tests run on the in-memory port |
| R-13 | **Detect never moves, stage never sets status, status never sets stage (`lifecycle.md`) hold across the carve.** No process-state change is made except by a declared action | A test that applies every declared action and every refusal path on the test pairing and compares X_P with the declared effect |
| R-14 | **Disjoint blast radius (G6).** Every path changed by this package's units is in the owned set above or is a shared file edited under its rule | `git diff --name-only dev...HEAD` (per unit branch, and for the package at the end) read against the tables; the reviewer's list in `WP5a-review.md` |
| R-15 | **Traceability.** Every element in "Process elements in scope" and every RR in R-10 is named by at least one test, and each module of `src/byoo/process/` states in its docstring the elements it holds | `tests/process/test_trace.py` reads the markers and the element list and fails on a missing id |
| R-16 | **F-2 is settled and wired.** `packages/scat-tools` declares its dependency on `byoo` (a workspace source), the base declares none on SCAT, and the lock agrees | `uv lock --check`; `grep byoo packages/scat-tools/pyproject.toml`; R-11 |
| R-17 | **The package's own gates.** `scripts/check.sh` (fast tier) and `--full` pass at the end; lint and format pass for the new code; no AI-attribution line appears (the existing check) | `./scripts/check.sh --full` |

## Definition of good

<!-- Objective: the direction to push in. Aspirational. -->

- The process engine is small and readable from the process contract alone: a person who has read PC-7 to PC-25 can find each element in one place in `src/byoo/process/`. SCAT's process instance reads like a table of its policy, with no code in it but the pairing's named reader and guard functions. A second pairing is a page of data. The `done` refusal and the locks, which today are scattered over five modules, are one declared rule each.

## Definition of good enough

<!-- Stopping criterion: when met, stop and present for review. Concrete and checkable. -->

- R-1 to R-17 are met, each with its stated check run and the output kept in `WP5a-review.md`.
- The coded constants and literals of the process side that D-1 lists for inputs 4, 6, 8 and 22 are removed or, where a row remains as data, listed with its new home. The one expected remainder is the references to the status words in WP5b's modules (`checks/*`), listed in the review for part (c).
- Every changed SCAT test is listed, with a reason of the kind R-1 allows.
- The ACE has recorded its own run of `scripts/check.sh --full` at the merge commit.

## Definition of done

<!-- Outer loop: closed only by the supervisor's recorded acceptance. -->

Good enough is met, **no open item remains unresolved**, and the supervisor has accepted the work by the acceptance record above.

## Agent's defaults

<!-- Details the supervisor didn't state and that don't change whether the work does what they intend. Each is
marked *(default)* where it appears. The supervisor approves or changes this list as one decision. -->

1. **F-2: scat-tools declares a dependency on byoo.** The member `packages/scat-tools` adds `byoo` as a workspace dependency in U1; the base never depends on SCAT. Needed from the first unit, because the instance and adapters in SCAT import the engine *(default; R-16)*.
2. **Unit split (steps), each its own branch and merge into `dev` with `check.sh --full` green:** U1 wiring and skeleton (F-2, the layout of `src/byoo/`, the process-ontology structures, the state port, the in-memory port and the first engine tests); U2 the stage engine and SCAT's stage instance (stage read and move, deciders, detect registry, typed refusals; replaces the engine and constants of `stage.py` and `detects.py`); U3 the status set and the status seam in `tbox.py`; U4 the admissibility table, exemptions and the always-open set (the four locks, merge and rename); U5 the guard hook, the `done` refusal and the roles and permissions (including the test pairing's permission cases); U6 the vocabulary script wired into `check.sh`, the process half of assembly with the broken-instance tests, and the trace test; U7 cleanup (dead constants removed, glossary, review record). The order of U2 to U5 may change if an earlier step shows a better one; the PM may split a unit. Each unit keeps the suite green *(default)*.
3. **Names and places:** the base's subpackage is `byoo.process` and the pairing's is `scat_tools.process`; the test pairing is under `tests/process/` *(default)*.
4. **Form of the instance and the port.** The process ontology is a set of frozen, typed in-memory structures the base defines; the base reads no file format (serialization is part (d), after D-6). SCAT's instance is a Python module that builds them from `contracts/lifecycle.md`'s data block (which stays the stage data, read by its consistency test) and from tables in code beside it. The state port is a small interface: read and write the stage; read the status of a record; list the records of a status-bearing type; identify the acting role. A different physical form can replace either behind the same interface *(default)*.
5. **Where the SCAT front-ends get the identity and ask the base.** The MCP front-end binds the role `assistant`, the CLI and the Python API bind the person role they act as today. Each front-end asks the base for the decision; none decides. The Python API keeps not being stage-gated, as today (`stage.py` states it): it supplies the status of the record and no stage, and the table's stage-specific entries do not apply to a call that supplies none *(default; preserves behaviour, so mission non-goal holds)*.
6. **The person-confirmation protocol** (`set_stage_asking`, `_can_ask`: the server asks the person before a move) is held as the base's handling of a person predicate (PC-10: the base asks and records); the transport, the MCP elicitation call, stays in SCAT's front-end *(default)*.
7. **The assistant's refusals are enforced by the base.** The two refusals now in the MCP wrapper (never set the top status, never leave it) become permission rules enforced by the base (PC-22) for the identity the front-end binds *(default)*.
8. **Refusal text.** The base's typed refusal carries the kind and the three parts; SCAT's adapters hold the existing wording (PC-24 stays in the instance) and render it unchanged *(default; R-9)*.
9. **Vocabulary script.** Python, under `scripts/`; the term sets are SCAT's stage names, status values, role names and tool names read from the instance, and a plain term file for ANT (its stages, record kinds and role words from D-1 section 7 and ant-rdf's briefs) until WP6 supplies its instance; ordinary English words among them are scanned in code only, listed in the script; the rest are scanned in code and prose *(default; R-2)*.
10. **Tests of the base and the pairing go under the root `tests/`.** SCAT's own suite keeps its count; changed SCAT tests are limited as R-1 says *(default)*.
11. **A process-ontology assembly entry point** is `byoo.process.assemble` (process half): the process ontology alone is checked; the pair check joins later in part (c) *(default)*.
12. **Reader functions and the guard function** are named in the instance and registered by the pairing; the base keeps the registry and calls by name (PC-11, PC-17). The guard's domain call goes to SCAT's existing done check as it is, until PC-19 is placed (OD1) *(default)*.
13. **Shared-file rules** as in "Blast radius" (reconciled with WP5b) *(default)*.
14. **Recheck before moving.** Line ranges of D-1 rows are rechecked against `ae1ba7d` before a module is split (input 24); the carve works from the code, not from the row numbers *(default)*.

## Open decisions (for the supervisor)

<!-- Problem-level items only, resolved through the decision loop (`~/.claude/skills/CLAUDE.md`) before the scope gate. When empty, write: "None. Every item was resolved through the decision loop." -->

- **OD1. Who builds evaluation under a hypothetical status (PC-19)?** SCAT's `done` guard judges a page as if it already had the top status. That needs the domain checker to run on a record with a status substituted for one call, which is a domain-side mechanism but is used by a process-side guard. Until it is placed, WP5a's guard calls SCAT's existing done check as it is, which keeps behaviour and leaves PC-19 to be built later. Options: (a) WP5b builds it with the check registry (WP5b has said it builds nothing here and leaves `as_done` byte-identical, so this needs WP5b's scope changed); (b) the later part (c) builds it with the coupling form, which also needs it (CC-5); (c) WP5a builds only the base-side interface and SCAT's done check stays behind it. Recommended: (b): PC-19 is built in neither WP5a nor WP5b, and the guard keeps calling SCAT's existing done check meanwhile. The ACE decides.
