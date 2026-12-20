# WP5b — Scope of work: the base carved, part (b), the domain side

| | |
|---|---|
| **Status** | DRAFT. Approved only by the recorded act below. Nothing in this package is executed before then. |
| **Supervisor (accountable)** | mzargham |
| **Repository** | `DynamicalSystemsGroup/byoo`; this document at `work-packages/WP5b-scope-of-work.md` on `dev` |
| **Approval record** | Verbal, quoted verbatim with the time in `work-packages/WP5b-decisions.md`. Under the mandate in `work-packages/driver-log.md` the ACE holds this gate. |
| **Acceptance record** | Verbal, quoted verbatim with the time in `work-packages/WP5b-decisions.md`. The ACE holds this gate on its own independent verification (a fresh-context review in `work-packages/WP5b-review.md`); the supervisor accepts by merging the milestone PR. |
| **Precondition** | WP2 (TS-1 decided: pySHACL as is), WP3 (the contracts) and WP4 (SCAT brought in, baseline 5741 passed, 26 skipped on macOS) are accepted. WP5b may be drafted and approved before WP5a lands; its execution order against WP5a is in "Blast radius and the split with WP5a". |

**Numbering.** Goals, deliverables and requirements below (G1, D-1, R-1, ...) are local to WP5b. Items of `MISSION.md` are cited as "mission R-1" and so on; "the D-1 record" is `docs/d1-commonality-variability.md` (inputs are its section 11); `DC-n`, `CC-n`, `PC-n` are the elements of `docs/contracts/`. Words are used in the senses of `glossary.yaml`: base, domain ontology, X_D, X_P, coupling constraint, hard and soft, mechanism, policy, pairing.

## Purpose

`breakdown.md` cuts WP5 into parts, each its own scope. This is part (b): the **domain side** of the carve-out. Today SCAT's domain is fused with its machinery: the TBox is read by a loader that is also SCAT's page model (`tbox.py`, imported by 37 modules); the 31 rules of the check catalogue are code whose severities sit in a table in `checks/problem.py` with a marker `BY_STATUS` on eleven of them; and templates, guidance and role voice share the same constants and prose files (`mcp_server/prompts.py`, `guides/*.md`). The mission needs the opposite: a base that takes a domain ontology as a parameter and holds the mechanism only (mission G1), with SCAT's domain content as an instance (mission G3).

The package moves the domain mechanism into `src/byoo/` and SCAT's domain content into declared data, in behaviour-preserving steps with SCAT's suite green throughout (mission R-4, R-9; D-1 inputs 2, 5, 15, 16, 17; domain contract DC-1 to DC-12). Where the base needs a conformance engine it uses pySHACL as is, and builds a declared rule form only for what the SCAT port shows plain shapes cannot express (TS-1, decided by the ACE on 2026-12-20, `WP2-decisions.md`).

It does not touch the process side (WP5a), the coupling mechanism, waivers and assembly checks (part (c)) or storage (part (d); D-6 is open and WP2b is drafting a converter spike).

## Goals

- **G1. A domain loader in the base.** `src/byoo/` reads a domain ontology (record types, fields, value sets, references, edge types: DC-1 to DC-6) and offers it to the rest of the base through one interface, with no SCAT vocabulary in the base. SCAT's TBox (`ontology/scat.ttl`) is read through it, and SCAT's modules see the same answers they get today.
- **G2. Rules as declared data, with one registry.** Every domain rule SCAT checks (the 31 rule ids of `checks/problem.py`) is declared as data in a registry: its id, its kind from DC-10 or a recorded exception, the types and fields it reaches, its own tier and sense (DC-9), which rules follow status and from what, and the fix it offers as data (D-1 inputs 2, 17, 22). The base runs the registry. SCAT's rules are the first instance.
- **G3. Conformance through the chosen engine.** The rules that are plain constraints over X_D run through pySHACL as is (TS-1). Each rule that plain shapes cannot express is named, with the reason, and is the only place a declared rule form is built. The TS-1 trigger ("revisit A if all but two of SCAT's 31 rules are plain shapes") is applied to the real count and the result recorded.
- **G4. Templates and guidance apart from role voice.** For each record type, the template and the guidance text are domain data the base delivers as opaque content (DC-12). The role voice that now shares their constants (the assistant's rules, the stage prompts) is separated out, left where it stands, and named for the process side (D-1 inputs 15, 16; DC-13).
- **G5. The couplings in the domain files are located, not built.** Every place where the domain files read a status (`requiredFrom` in `scat.ttl`, `BY_STATUS`, the `done` and `stub` literals in the checks) is listed against the coupling form (CC-3, CC-4, CC-5) with its home, so that part (c) carves it without a search, and the present behaviour is held as a regression test.
- **G6. Behaviour is preserved.** SCAT's suite passes in full at every unit's merge, and the count rule of `baselines/scat-tools.md` holds.

## Non-goals

- **The process side.** The stage engine, the ordered status set, the status vocabulary and the born-with status, the admissibility table, the `done` refusal and locks, deciders, signatures and roles, and the `mcp_server` stage and gate modules are WP5a. This package reads a status through the interface it finds and does not change where it comes from.
- **The coupling mechanism.** Evaluating a threshold, a ladder, a hypothetical status or a derived aggregate (CC-3 to CC-8) in the base, waivers and tiers as a process record (PC-28, PC-29), the assembly checks (AX-n) and the two test pairings for mission R-2 and R-3 are part (c). WP5b declares and locates; see OD1.
- **Storage and serialization.** How pages, the vault, front matter, Markdown tables and files are read, written or cached (`vault.py`, `rdf.py`, `export.py`, the written-form rules K-064, K-106, K-109, C-018) is part (d) and waits on D-6. No unit reads or writes a store of its own choosing: the loader takes a graph or a file path it is handed.
- **ANT.** The ANT domain ontology and its pairing (WP6). The base's domain interface is shaped by DC-1 to DC-14 so that ANT fits, but no ANT content is built and no ANT test is added (mission R-5).
- **Multi-reference records, scopes and shared identity (DC-5, DC-7, DC-8).** They are in the contract and the loader's interface must not rule them out; SCAT exercises none of them, so they are built when a pairing needs them (WP6), unless OD2 widens this.
- **Changes to SCAT's user-facing behaviour, guide content, wording of messages or field practices.** Guidance and templates are moved, not rewritten.
- **Plots, reports, views, matrices** (D-1 input 23) stay SCAT's.
- **New interfaces, performance work, releases.**

## Blast radius and the split with WP5a

WP5a (process: stage engine, ordered status set, admissibility table, `done` refusal and locks, the mission R-1 vocabulary script, the R-2 test pairing; `work-packages/WP5a-scope-of-work.md`) is drafted in parallel. The convention below, reconciled with its draft, makes the two packages disjoint by files and says where they cannot be. *(default: the convention, and the split of each file below.)*

**WP5b owns** (it alone edits these):

| Path | What |
|---|---|
| `src/byoo/domain/**` (new) | the domain loader and its interface, the rule registry, the rule runner, the conformance adapter, the template and guidance store |
| `tests/domain/**` (new) | tests for the above |
| `packages/scat-tools/src/scat_tools/tbox.py`, `tbox_view.py` | the TBox facade (kept, thin); the TBox view |
| `packages/scat-tools/src/scat_tools/checks/**` except the status methods of `ctx.py` | the rule modules and the registry wiring |
| `packages/scat-tools/src/scat_tools/mcp_server/prompts.py`, `guides/**` | the prompt text and guides, to be split |
| `packages/scat-tools/ontology/` (new files for the rule declarations, templates and guidance) | SCAT's domain instance data |
| `docs/domain-rules.md`, `docs/domain-rules.py` | D-1 and D-6 |
| `work-packages/WP5b-*` | the package's records (D-8) |
| `packages/scat-tools/tests/checks/**`, `tests/test_tbox.py`, `tests/test_r7_tbox_equality.py`, `tests/guides/test_guides.py` | the tests of the above (changed only for a listed reason: mission R-4) |

**WP5a owns** (WP5b never edits): `src/byoo/process/**` and the other process modules, `tests/process/**`, `packages/scat-tools/src/scat_tools/ops/status.py`, `ops/merge.py` and `ops/rename.py` for the refusal logic, `mcp_server/{stage,gate,detects,reader,server}.py`, `lifecycle.md` and its tests, the vocabulary script of mission R-1 and the process test pairing of mission R-2.

**Shared files, and the rule for who edits them.** Reconciled with WP5a's draft *(default)*. Order: WP5a U1 (wiring: both pyproject member dependency on `byoo`, `src/byoo/__init__.py`, `check.sh`) merges first; WP5b units start after it. Otherwise a shared file is edited region by region, serialised by the PM's merge gate, and the second to merge rebases.

| Shared file | WP5b | WP5a |
|---|---|---|
| `scripts/check.sh` | none: WP5b's own scripts are run by pytest tests, not by new `check.sh` steps | the only editor |
| `packages/scat-tools/pyproject.toml`, the `byoo` dependency line | none (no U0 write) | U1 only |
| root `pyproject.toml` | afterwards, only its pySHACL dependency line, in a hunk of its own | U1 |
| `src/byoo/__init__.py` | later, only its own export lines for `byoo.domain` | creates it in U1 |
| `uv.lock` | none; the PM regenerates it at the merge gate | none |
| `glossary.yaml` | append-only: one block, appended by WP5b for its own terms | append-only: its own block |
| `packages/scat-tools/src/scat_tools/tbox.py` | the rest (loader, facade, dataclasses); it keeps the three names `statuses`, `NO_STATUS_TYPES`, `carries_status`. The `required_from` default (`"done"` when `requiredFrom` is absent, lines 213 to 217) lies outside WP5a's seam and WP5b leaves it byte-identical: it is coupling for part (c) | only the status seam: `statuses`, `NO_STATUS_TYPES`, `carries_status` |
| `packages/scat-tools/src/scat_tools/guides/__init__.py` | the rest of `guides/**` | only the lifecycle part |
| `packages/scat-tools/src/scat_tools/checks/ctx.py` | the rest of `checks/**`, the registry wiring | only the status methods (`status_of`, `by_status`, `severity`, `as_done`) |
| `packages/scat-tools/ontology/scat.ttl` | the rest (types, fields, value sets `claim_type` and `kind`, edge types); `scat:requiredFrom` stays in place and unread by new code (OD1) | only the status values and the status-bearing types |
| `mcp_server/gate.py`, `reader.py` | untouched (checked: `gate.py` is HTTP gating and `reader.py` the reading tools; neither is status or stage logic) | its if status or stage related; otherwise untouched |
| `.github/`, `work-packages/board.md`, `INDEX.md` | the PM's | the PM's |

**Disjointness verdict.** Disjoint by files, with the shared files above, each split by region. Not disjoint in meaning at one point: a rule that follows status reads the status. The convention keeps WP5b off that read: it uses `status_of` as it is and leaves the order to the process side (R-3, R-6). The order is fixed by the wiring: WP5a U1 first, then WP5b's units; after that neither waits for the other. Evaluation under a hypothetical status (PC-19) is built in neither part: it is deferred to part (c).

## Deliverables

| ID | Deliverable | Serves |
|---|---|---|
| D-1 | **Domain classification of the rules.** A table of SCAT's 31 rule ids, each assigned a kind (a DC-10 kind, a completeness family of DC-11, written-form, or an exception with its reason), its expressibility as a plain shape, its tier and sense, and its status behaviour (none, threshold, ladder). `docs/domain-rules.md` with the script that reproduces the counts. | G2, G3, G5 |
| D-2 | **The domain loader and interface** in `src/byoo/domain/`, with SCAT's TBox read through it and `scat_tools.tbox` kept as a facade with unchanged names. | G1, G6 |
| D-3 | **The rule registry and runner** in `src/byoo/domain/`, and SCAT's rule declarations as instance data under `packages/scat-tools/ontology/`. `checks/problem.py`'s severity table is derived from the declarations. | G2, G5, G6 |
| D-4 | **The conformance adapter**: the rules D-1 marks as plain shapes run through pySHACL; a note on each rule that does not, and the TS-1 trigger result. | G3 |
| D-5 | **Templates and guidance** as domain data (per record type, opaque content with a delivery call), and the role voice separated into its own named artifact, left in place. | G4 |
| D-6 | **The coupling locator**: a table of every status-reading place in the domain files, with its CC- home, and the regression tests that pin the present behaviour. In `docs/domain-rules.md`. | G5, G6 |
| D-7 | **Regression evidence**: `scripts/check.sh --full` output at the last unit, a list of every changed test with its reason (mission R-4), and the differential test of D-4. | G6 |
| D-8 | **Records**: `WP5b-decisions.md` (the approval and each call, verbatim) and `WP5b-review.md` (the evidence for R-16 and the acceptance), so that the goals' evidence is kept. | G6 |

## Requirements

Requirements state behaviour and logic. Choices that are hard to undo (the engine, the store, the serialization) are not set here; pySHACL is the ACE's decision of TS-1 and the store is D-6's.

| ID | Requirement | Checked by |
|---|---|---|
| R-1 | The base's domain modules hold no vocabulary from either pairing: no record type, field, edge type, rule id, status or stage name of SCAT or ANT. SCAT's domain content is read from `scat.ttl` and the declaration files only. | `uv run pytest tests/domain/test_no_vocabulary.py`: the test extracts SCAT's terms from the instance data and greps `src/byoo/domain/` (it is replaced by the mission R-1 script when WP5a lands it); a seeded SCAT term in a scratch copy fails it |
| R-2 | The loader takes a domain ontology and exposes record types, fields with value kind and unconditional required-or-optional (DC-2), value sets (DC-3), references (DC-4) and edge types with end pairs and readings (DC-6) through one interface. A second, small test ontology with different names loads and answers the same questions. | `uv run pytest tests/domain/test_loader.py` over SCAT's TBox and over a fixture ontology that shares no name with it |
| R-3 | SCAT sees the same TBox: the names of `scat_tools.tbox` (`TBOX`, `Field`, `PageType`, `EdgeType`, `TableSpec` and the module constants) and the values they return are unchanged, status-related members included. | `packages/scat-tools/tests/test_tbox.py` and `test_r7_tbox_equality.py` unchanged (or each change listed with its reason); a new test that compares every public attribute of `TBOX` before and after on the pinned `ae1ba7d` TTL |
| R-4 | The registry declares all 31 rules of `checks/problem.py`. Every rule id of the code is in the registry, none is in only one; the severity SCAT reports for each rule on each test input is the severity declared. | `uv run pytest tests/domain/test_registry.py` (set equality of ids; derived `SEVERITY` equals the present table recorded in the test); `packages/scat-tools` `tests/checks/` green |
| R-5 | Which rules follow status, and from which status, is declared per rule as data (the eleven `BY_STATUS` rules plus the rule that exists only from the top status: D-1 input 2). The list in the registry equals the present list. A status is a string the registry does not interpret. | `tests/domain/test_registry.py::test_by_status_list` against the eleven ids; a grep test that `src/byoo/domain/` holds no status literal |
| R-6 | The registry reads status through WP5a's seam and leaves `as_done`, `status_of`, `by_status` and `severity` unchanged; nothing new is built for evaluation under a hypothetical status (PC-19, input 5), so judging a record as if done works exactly as today. | `packages/scat-tools/tests/checks/test_done_check.py` and `tests/ops/test_ops_done.py` pass unchanged; `git diff` shows the status methods of `ctx.py` byte-identical |
| R-7 | Each rule has a stated route to the engine. A rule D-1 marks "plain shape" runs through pySHACL and, on every fixture and test input of SCAT's suite, returns the same findings (rule id, file, location, severity) as the code it replaces. A rule marked otherwise names why a plain shape does not express it. The TS-1 trigger is stated with the real count. | `uv run pytest tests/domain/test_differential.py` (old check and shape over the corpus); `uv run python docs/domain-rules.py` prints the counts and exits 0; the reviewer reads the reasons in `docs/domain-rules.md` |
| R-8 | The engine enters as a declared dependency at the version TS-1 evaluated, resolved in `uv.lock` (regenerated by the PM at the merge gate); the engine is called only in the adapter module. No engine type appears in the registry's or the loader's interface. | `uv lock --check`; `grep -rn "pyshacl" src/byoo` lists one module; `uv run pytest tests/domain/test_adapter_isolated.py` |
| R-9 | A pairing's rule is data. A fixture domain with a different rule set and a different tier is run by the base with no change to base code, and reports accordingly. | `tests/domain/test_second_rules.py` (a different rule changes the report; no source file of `src/byoo/` is edited by the test) |
| R-10 | A malformed declaration (a rule naming a field or type the domain does not declare; a rule of a kind outside DC-10 with no recorded exception; a rule with no tier or sense) is refused when the registry is loaded, with the reason, the place and what was required. This is the domain half only; the pair-level assembly checks are part (c). | `tests/domain/test_malformed.py`: one broken fixture per reason, each rejected with a stated reason |
| R-11 | Templates and guidance are held per record type as opaque content and delivered by one call; the base interprets neither. Every guide and template the SCAT tests read is delivered byte for byte. | `tests/domain/test_guidance.py`; `packages/scat-tools/tests/guides/test_guides.py` and `tests/test_read_templates.py` unchanged |
| R-12 | The role voice is separated: after the split, the guidance and template artifacts contain no sentence of the assistant's permissions or of stage moves, and the role-voice artifact contains no record-type guidance. The text SCAT's assistants and MCP prompts return is unchanged. | `tests/guides/test_stage_schema.py`, `test_wp55_starts_from.py` and `tests/mcp_server/test_mcp_actants.py` pass unchanged; a new test that rebuilds each prompt from the two artifacts and compares it to the pre-split text |
| R-13 | Every place in the domain files that reads a status is listed against a coupling element, and each has a regression test of the present behaviour: fields required from a status (the five at the least status degenerate, one is above it), the by-status grading, `description` required from the top status, and the rule that applies only from it. | `docs/domain-rules.md` section "Status readers" (script counts the grep hits of `done`, `stub`, `BY_STATUS`, `required_from` in the domain files and compares them to the table); `tests/domain/test_status_readers.py` |
| R-14 | The base writes no file and opens no store: the loader and the runner take a graph or a path and return values. Nothing under `src/byoo/domain/` imports `vault`, `rdf` or an I/O module of SCAT. | `grep` test in `tests/domain/test_no_storage.py`; `git diff --stat` shows no change to `vault.py`, `rdf.py`, `export.py` or any WP2b path |
| R-15 | The blast radius holds: no file of WP5a's list is edited, and a shared file changes only in the region of the table above. | `git diff --name-only dev...HEAD` read by the reviewer against the table; the review lists every shared-file hunk |
| R-16 | SCAT's behaviour is preserved at every unit's merge and at the end: `scripts/check.sh --full` exits 0 with 5741 passed and 26 skipped on macOS (5767 in all; 33 skipped on Linux) per `baselines/scat-tools.md`, and `scripts/check.sh` exits 0. Any changed test is listed with its reason (mission R-4). | the output of both commands kept in `WP5b-review.md`; CI green on `dev`; the list of changed tests in D-7 |
| R-17 | The package's own checks run from the one command without editing it: new tests are in `tests/`, and a pytest test (`tests/domain/test_domain_rules_docs.py`) runs the scripts of D-1 and D-6, which exit non-zero on a mismatch. | `uv run pytest tests/domain/test_domain_rules_docs.py`, which `scripts/check.sh` runs with the rest of `tests/`; a seeded mismatch in a scratch copy fails it |
| R-18 | Needs found outside these goals are raised as amendments, not built (mission R-10). Where a rule or a template cannot be separated without changing SCAT's behaviour, it is left in SCAT and listed. | `WP5b-review.md` lists each, none built silently |

## Definition of good

- The base takes SCAT's domain as a file and nothing else: `Base[·, domain]` with the domain half real. Each rule is a line of data, and the engine does what it does well with no code of ours beside it. ANT's domain, when written, loads through the same interface without touching the base, and the remaining status-dependent behaviour is a short, named list for part (c).

## Definition of good enough

- R-1 to R-18 met, with the command output kept in `WP5b-review.md`.
- D-1 classifies all 31 rule ids; every plain-shape rule that D-1 names runs through the engine and passes the differential test, or D-1 records why not (the TS-1 trigger stated either way).
- The registry holds all 31 rule ids with tier, sense and status behaviour; `SEVERITY` in SCAT is derived from it.
- Templates and guidance are domain data; the role voice is a separate artifact, still in SCAT and named for the process side.
- Every status-reading place is listed with its coupling home (D-6), and no status comparison was moved or reworded.
- `scripts/check.sh --full` is green at each unit and at the end, with the baseline counts.

## Definition of done

Good enough is met, **no open item remains unresolved**, and the supervisor has accepted the work by the acceptance record above.

## Agent's defaults

The supervisor's approval of this list is one item. Each is marked *(default)* where it appears.

- **The convention for who owns what** (the table in "Blast radius"): WP5b owns the domain modules and tests under `src/byoo/domain/`, `tests/domain/` and the listed SCAT files; WP5a owns the process modules; shared files are edited by region, serialised by the PM's merge gate, with the second to merge rebasing. Placed in the blast-radius section.
- **Module paths**: `src/byoo/domain/` and `tests/domain/`, with `docs/domain-rules.md` and `docs/domain-rules.py` for D-1 and D-6, and rule declarations beside `scat.ttl` under `packages/scat-tools/ontology/`. Names and paths may change inside the scope.
- **The facade stays.** `scat_tools.tbox` keeps its names and becomes a thin layer over the base's loader, because 37 modules import it (R-3). Removing the facade is not in this package.
- **The unit split (the PM may regroup):**
  - **U0** (after WP5a U1 is on `dev`) the pySHACL dependency line in the root `pyproject.toml`, an empty `byoo.domain` and tests directory, the no-vocabulary and no-storage tests (R-1, R-8, R-14). The `byoo` dependency of the member and `check.sh` are WP5a's.
  - **U1** D-1, the classification and its script (R-7 counts, R-4 ids), before any code moves.
  - **U2** the loader and facade (R-2, R-3).
  - **U3** the registry and runner, SCAT's declarations, derived `SEVERITY` (R-4, R-5, R-6, R-9, R-10).
  - **U4** the conformance adapter and the differential test, the plain-shape rules first (R-7, R-8); the declared rule form only for what D-1 shows is needed.
  - **U5** templates and guidance, the role-voice split (R-11, R-12).
  - **U6** D-6, the status-reader locator and its tests (R-13).
  - **U7** the regression evidence and the review package (R-15, R-16).
  - U1 first; U2 and U5 may run in parallel with U1 (disjoint files); U3 after U2; U4 after U1 and U3; U6 after U3.
- **The rule kinds for the registry** are the DC-10 kinds and the DC-11 families, plus one recorded exception class, "written form" (the open point 1 of the domain contract: K-064, K-106, K-109, C-018). Rules in that class are registered, tiered and run as they run today; they move with the written form in part (d).
- **The status string is opaque to the base.** The registry stores a threshold or ladder as status names it does not compare; the comparison stays in `ctx.status_of` and the existing code until part (c) (see OD1). This keeps the packages' boundary at the status read.
- **The differential test** runs the old check and the shape over the corpus of SCAT's own test fixtures and over generated broken variants, comparing rule id, file, location and severity; message wording is compared where the fix text is data (K-021).
- **Role voice stays in place.** The split produces two named artifacts in `prompts.py` and `guides/`; the voice artifact is not moved into any process ontology in this package. Guide frontmatter that names a stage (`starts_from`) is process content and stays in the voice side.
- **Templates are the record skeletons and narrative form the prompts and guides give** (for example the stub skeleton of `ops/stub.py` with its born-with status line, which is process content and stays). Which texts are templates and which are guidance is decided in U5 from the files; anything doubtful stays in SCAT and is listed (R-18).
- **The check for R-15** is a reviewer's reading of the diff against the table.
- **Test location**: new base tests under `tests/domain/`; SCAT's tests stay under `packages/scat-tools/tests/` and are changed only for a listed reason.

## Open decisions (for the supervisor)

- **OD1. Where the coupling that SCAT's domain files carry is built.** `scat:requiredFrom` (required fields depend on status) and the by-status severity cross X_D and X_P, and the contract form (CC-3, CC-4) puts them in a declaration of the pairing, not in either ontology. `breakdown.md` gives that mechanism to part (c) and "rules by status as declared data" to part (b). Options: **(a)** WP5b declares each rule's and field's status behaviour as data and locates every reader (G5), and leaves the evaluation in SCAT's code as it is; part (c) builds the evaluator and moves the reads. **(b)** WP5b also builds the evaluator for threshold and ladder in the base, reading the order through an interface WP5a supplies, so part (c) is left with waivers, assembly checks and the test pairings; this couples the two packages and sets an order (WP5a's ordered status set first). **(c)** Part (c) is brought before (b), so (b) never meets the coupling.
  *PC-19 (evaluation under a hypothetical status) is built in neither WP5a nor WP5b under any option: it is deferred to part (c). The default of this draft is (a): it keeps the packages disjoint and the oracle untouched, but it changes what "rules by status as declared data" delivers, so it is the ACE's.*
- **OD2. How far the engine port goes in this package.** The classification (D-1) tells how many of the 31 rules are plain shapes; part of them are written-form rules that wait for storage. Options: **(a)** every rule D-1 marks plain shape is ported and differential-tested (the good-enough bar of this draft). **(b)** the classification and the trigger are the bar, and the port is done for a representative set (one rule of each DC-10 kind) with the rest registered as code. **(c)** all 31 move to the engine or a declared form, written-form rules included, and part (d) is brought before this.
  *The draft's bar is (a). Under (b) good enough is smaller; under (c) the package is blocked on D-6.*
