# WP5e — Scope of work: the base carved, part (e), the declared rule form and the real-loader differential

| | |
|---|---|
| **Status** | DRAFT. Approved only by the recorded act below. Nothing in this package is executed before then. |
| **Supervisor (accountable)** | mzargham |
| **Repository** | `DynamicalSystemsGroup/byoo`; this document at `work-packages/WP5e-scope-of-work.md` |
| **Approval record** | Verbal, quoted verbatim with the time in `work-packages/WP5e-decisions.md` (OD-7). Under the mandate in `work-packages/driver-log.md` the ACE holds this gate. |
| **Acceptance record** | Verbal, quoted verbatim with the time in `work-packages/WP5e-decisions.md`. The ACE holds this gate on its own verification (a fresh-context review in `work-packages/WP5e-review.md`); the supervisor accepts by merging the milestone PR. |
| **Precondition** | WP2 (TS-1 decided: pySHACL as is, a declared rule form only for what plain shapes cannot express), WP3 (the contracts) and WP4 (SCAT in the tree) are accepted. WP5b is accepted (`WP5b-decisions.md`, 15:49: the declared rule form is for 8 rules, the differential test's stand-in loader is carried forward). WP2b is accepted and D-6 is decided: option (iv-a), pages canonical for X_D, process records appended to a store for X_P (`MISSION-decisions.md`, 12:51). WP5a-U6 (vocabulary script, process assembly, trace test) is in flight in another worktree. WP5c (coupling, waivers, assembly, pairings) and WP5d (storage per D-6 iv-a) are approved; their scopes are `work-packages/WP5c-scope-of-work.md` and `WP5d-scope-of-work.md`, reconciled with this one as "Disjointness" states. **Start condition:** WP5e starts after WP5c-U2 (the coupling mechanism) is on `dev`, and waits on no unit of WP5d (`WP5e-decisions.md`, approval). |

**Numbering.** Goals, deliverables and requirements below (G1, D-1, R-1, ...) are local to WP5e. Items of `MISSION.md` are cited as "mission R-1" and so on. `DC-n`, `CC-n`, `PC-n` are elements of `docs/contracts/`; "the registry" is `src/byoo/domain/registry.py`; "the eight" are SCAT-CAP-CONFIG, SCAT-FM-PARSE, SCAT-FM-SHAPE, SCAT-NARRATIVE-PARTS, SCAT-OLD-SHAPE, SCAT-STATEMENT, SCAT-TABLE-HEADER, SCAT-TABLE-ROW (the rules `docs/domain-rules.md` classes as not plain shapes); "the stand-in" is `tests/domain/scat_records.py`; "the real loader" is SCAT's own `read_vault`, reached through the adapter that WP5e builds (U6), which turns a vault into the records graph the base conforms; no page loader is built by WP5d (OD4). The numbers U1, U7, G5, D-6 and R-10 to R-12 are not used here: those items moved to WP5c (as U12, U13, G9, D-9 and R-28 to R-30). Words are used in the senses of `glossary.yaml`: base, domain ontology, X_D, X_P, coupling constraint, hard and soft, mechanism, policy, pairing.

## Purpose

Two things are left over from the carve. **First**, the ACE closed the TS-1 trigger on 2026-12-20 14:55 (`WP5b-decisions.md`): 23 of SCAT's 31 rule ids are plain shapes proven equal to SCAT's checks, so the declared rule form of TS-1 option C is built, for the eight only, in a later WP5 part. This is that part. The classification of the eight was made by reading: WP5b's review says "none was tried as a shape". **Second**, the differential test that backs the 23 shapes runs over a graph built by the test's own stand-in loader, which the review named as a limit (and which makes 13 calls on SCAT's own check context `Ctx` (19 lines with its helpers), so it is not independent of the oracle).

The package does four things: it tries the eight by run and records what a plain shape can and cannot say of each; it records the choice of the rule form by a small trade study (mission R-12); it builds the form in the base and states the eight in it, proven equal to SCAT's checks by the differential test; and it checks the differential test against a real loader (SCAT's own `read_vault` through an adapter) whose input is not built by SCAT's check logic. The mission R-11 checks over the pair are WP5c's (its U12 and U13). It does not switch SCAT's runtime to the base (OD3), and it builds no storage.

## Size of the package, counted in units

Six units (U2 to U6 and U8; the numbers U1 and U7 are not reused, those units having moved to WP5c, OD1): two small-to-medium, two large, about 11 agent-days at the rough sizes of "Agent's defaults" (WP5b had eight units). It stands alone: it waits on WP5c-U2 only, and on nothing of WP5d. Two parts lean on other work: the five written-form rules are bound to the page reader that part (d) leaves unchanged, and the real-loader differential uses an adapter over SCAT's `read_vault` that this package builds (OD4). The core is U2 to U5 (about 8 days, two large units).

## Goals

- **G1. The eight are classified by run.** Each of the eight is split into its variants (one id may have a shape variant and a file-state variant); each variant is tried as a plain shape over the records graph, with the outcome and the part of the detection that had to move into loader facts. The TS-1 position is restated with these counts. The ACE's closed call is not reopened by this (see "Agent's defaults").
- **G2. A declared rule form for what remains.** The base holds one declared form, chosen by a recorded trade study, that states every variant the plain shapes cannot, as data a pairing supplies. The registry runs it beside shapes and registered functions. A second pairing's rule of the same form runs with no change to base code (mission R-2 in the domain).
- **G3. The eight, stated and proven.** SCAT's eight rules are declared in that form (or, per variant, as shapes), and for each the findings equal SCAT's check functions' findings over the recorded corpus, counted with multiplicity.
- **G4. The differential test is checked against a loader that is not its oracle.** The stand-in's dependence on SCAT's check logic is inventoried; the differential is rerun over the real loader (SCAT's `read_vault` through WP5e's adapter), built without SCAT's check context; the facts each rule needs of any loader (L1 to L6, and the new ones the eight need) are a stated, tested contract.
- **G5.** Moved to WP5c as its G9 (mission R-11 checked on the pair; units U12, U13). The number is not reused.
- **G6. Behaviour is preserved.** SCAT's suite passes in full at every unit's merge, and the count rule of `baselines/scat-tools.md` holds.

## Non-goals

- **Switching SCAT's runtime to the base.** SCAT's check functions stay the source of SCAT's findings; the base's route for the eight is proved equal in tests, as WP5b did for the 23. See OD3.
- **Storage and a production page loader.** Reading pages, the vault, the structure export and the process-record store (`vault.py`, `rdf.py`, `export.py`) are part (d)'s or SCAT's own, and WP5d builds no page loader. WP5e reads the vault through SCAT's `read_vault` by an adapter it builds and states the facts it needs of any loader. The adapter stays in `tests/` unless the stand-in becomes it (OD4).
- **The coupling mechanism, waivers, tiers, assembly of pairs and the pairings for mission R-2 and R-3** (part (c)), **and the mission R-11 checks over the pair** (WP5c, U12 and U13). WP5e's form emits findings and never reads a status; severity by status stays with the existing `tier_of` seam until part (c) replaces it.
- **The process side** (WP5a), including the mission R-1 vocabulary script (WP5a-U6). WP5e does not edit it.
- **The 23 plain-shape rules**, except that the differential report adds multiplicity counts for them.
- **Rewording any finding or fix text, or any change to SCAT's user-facing behaviour.** Fix text is not data in SCAT (K-021) and is not compared.
- **ANT content** (WP6). No ANT test is added (mission R-5).
- **New dependencies** (`pyproject.toml` and `uv.lock` are the ACE's), new interfaces, performance work and releases.

## Blast radius and the split with the other parts

**WP5e owns** (it alone edits these, or, for shared files, the region the table names):

| Path | What |
|---|---|
| `src/byoo/domain/ruleform.py` (new) | the declared rule form: its structures, its checkers, its refusals (U4) |
| `src/byoo/domain/registry.py` | WP5b's file, shared: only the dispatch of a rule's form in `run` and the loading and refusal of a form's declaration (U4); no edit to `StatusBehaviour`, `tier_of` or the tier lines |
| `src/byoo/domain/__init__.py` | add-only export lines for `ruleform` |
| `tests/domain/test_ruleform*.py`, `tests/domain/data/ruleform_*` (new) | tests and fixtures of the form (U4) |
| `docs/rule-form/**` (new) | the classification by run, the design record and its script, the loader-facts contract, the circularity inventory (U2, U3, U6) |
| `docs/domain-rules.md` and `docs/domain-rules.py` | WP5b's, shared with WP5c ("Status readers") and WP5d (the rule count and id list, if its OD2 is (a)): only the eight rows, the engine-route section, the loader-facts list and the counts block; the script fails on a stale count, so the later two rebase and rerun it |
| `packages/scat-tools/src/scat_tools/checks/rules.ini` | shared with WP5c (the `status_*` keys) and WP5d (one new section for its one new check, if its OD2 is (a)): only the form keys of the eight sections; their `status_*` lines stay byte-identical; the PM serialises the three and the later ones rebase |
| `packages/scat-tools/ontology/rules.shacl` | shared: only shapes for variants U2 shows are plain |
| `tests/domain/test_differential.py`, `scat_differential.py` | WP5b's, shared: the rules the form states, the multiplicity report, the second loader (U5, U6) |
| `tests/domain/scat_records.py` | WP5b's, shared with WP5d: append-only fact functions for the new loader facts (U5) |
| `tests/domain/scat_vault_adapter.py` (new) | the adapter from SCAT's `read_vault` to the records graph, the real loader of the differential (U6); it leaves `tests/` only if the stand-in becomes it (OD4) |
| `baselines/scat-tools.md` | only under the baseline rule (`WP5a-decisions.md`, 14:12), if a unit adds a file under `packages/scat-tools/src/scat_tools/` |
| `glossary.yaml` | append-only: one block of WP5e's terms |
| `work-packages/WP5e-*` | the package's records (U8) |

**Never edited by WP5e:** `packages/scat-tools/src/scat_tools/checks/{frontmatter,vaultwide,statement,table,ctx}.py` and the rest of `checks/**`, `tbox.py`, `vault.py`, `rdf.py`, `export.py`, `ops/**`, `mcp_server/**`, `src/byoo/process/**`, `scripts/check.sh`, `scripts/check_vocabulary.py`, `pyproject.toml`, `uv.lock`, `.github/`, `board.md`, `INDEX.md`, `driver-log.md`.

**Disjointness.** Disjoint by files except at the shared rows above, each split by region and serialised by the PM's merge gate (the second to merge rebases).

- **WP5a-U6** (vocabulary script, process assembly, trace test: `scripts/check_vocabulary.py` and its test, the `check.sh` wiring, `src/byoo/process/` assembly modules, `tests/process/test_trace.py`). WP5e edits none. It **depends on U6** only for one check: when U6 has merged, `scripts/check_vocabulary.py` runs over the new `src/byoo/domain/ruleform.py` and exits 0 (R-13). Before then R-13's own extraction-based test stands. Whether U6's term sets reach domain terms (record types, fields, edge verbs, rule ids) is not known from its scope (it reads SCAT's process instance); U8's review states it, and an extension, if needed, is a small follow-up after U6 merges, not an edit by WP5e.
- **WP5c** (`byoo.coupling.evaluate`, `scat_tools/coupling.ini` and `coupling.py`, `byoo.assembly`, the `Pairing` bundle, the test pairings in `tests/pairings/`, and the mission R-11 checks in `tests/factors/`, which moved there from this package as U12 and U13). WP5e starts after WP5c-U2 and edits nothing of WP5c's, including `tests/factors/`. Meeting points: `registry.py` (WP5c replaces `StatusBehaviour` with the coupling form; WP5e's code never imports `Rule.status` and adds no line to the tier path, so the two edits are in different regions); `rules.ini` (WP5c rewrites the `status_*` keys of STATEMENT, TABLE-HEADER and TABLE-ROW, which are three of the eight; WP5e adds form keys to the same sections and leaves `status_*` alone); `docs/domain-rules.*` ("Status readers" is WP5c's).
- **WP5d** (storage per D-6 iv-a: the vault stays canonical for X_D, process records go to a store, the structure graph is a one-way export). WP5d builds no page loader and WP5e has no deliverable or dependency on one (`WP5d-decisions.md`, OD5): the real loader is SCAT's `read_vault` through WP5e's adapter. Meeting points: `tests/domain/scat_records.py` (append-only for WP5e, and WP5d may move it, in which case WP5e's appended functions move with it); the written-form rules (iv-a keeps pages as the source, so the page reader that finds the five written-form problems is unchanged by D-6; WP5d must not remove the reader's problem records); `checks/rules.ini` and `docs/domain-rules.*` (WP5d's one new rule id, serialised by the PM).
- **Completeness overlap.** The form's graph-property clause (a count of connected parts of one record's subgraph) is distinct from WP5c's completeness families (`src/byoo/domain/completeness.py`: reference resolution, connectivity as a count of edges, coverage as a count of related records), which stay WP5c's; D-2 scores reuse of them, and the form adds no kind that duplicates one.
- **WP5b** is accepted; its files are edited only as the table says.

## Deliverables

| ID | Deliverable | Serves |
|---|---|---|
| D-1 | **Classification of the eight by run.** `docs/rule-form/classification.md` with `docs/rule-form/classify.py`: each rule's variants (with the code site), each tried as a plain shape with its outcome, the loader facts it needs, and the counts. The eight rows and the counts block of `docs/domain-rules.md` updated to match. | G1 |
| D-2 | **The design record of the rule form**: a small trade study with desk research, at least three alternatives, weighted criteria, scores with reasons, a robustness check, its script, and the ACE's recorded decision. `docs/rule-form/design.md`, `docs/rule-form/study.py`. | G2 |
| D-3 | **The declared rule form in the base**: `src/byoo/domain/ruleform.py`, its hook in the registry, its refusals of malformed declarations, and a second-pairing fixture. | G2 |
| D-4 | **The eight, declared and proven**: the form declarations in `rules.ini`, any shapes for plain variants, the loader facts they need, and the differential extended with multiplicity and one seeded-defect test for each kind of clause. | G3 |
| D-5 | **The loader-facts contract and the differential over the real loader**: `docs/rule-form/loader-facts.md`, `docs/rule-form/circularity.md` (every call the stand-in makes into SCAT's check logic, by line), `tests/domain/scat_vault_adapter.py` (SCAT's `read_vault` to the records graph), a test that runs a loader against one probe vault per fact, the differential run over the adapter, and the proof that the differential's input is not built through SCAT's check context. | G4 |
| D-6 | (Moved to WP5c as its D-9: the mission R-11 checks. The number is not reused.) | |
| D-7 | **Regression evidence**: both `check.sh` outputs at the last unit, the list of changed tests with reasons (mission R-4), the time the new tests add. | G6 |
| D-8 | **Records**: `WP5e-decisions.md` (approval and each call, verbatim) and `WP5e-review.md` (evidence, gaps, what was left in SCAT), and the glossary block. | G6 |

Traceability: G1 by D-1; G2 by D-2, D-3; G3 by D-4; G4 by D-5; G6 by D-7, D-8 (G5 and D-6 moved to WP5c).

## Requirements

Functional and logical level. No requirement names the form's data format: that is D-2's recorded choice. pySHACL stays the engine and is called only in `conform.py` (TS-1; WP5b R-8).

| ID | Requirement | Checked by |
|---|---|---|
| R-1 | **Regression oracle (mission R-4, R-9).** After every unit `scripts/check.sh --full` exits 0 with SCAT's counts at `baselines/scat-tools.md` (5746 passed, 26 skipped, 5772 in all on macOS as `dev` stands); no SCAT test is deleted, changed or turned into a skip, except as listed with a reason. A unit that adds a file under `packages/scat-tools/src/scat_tools/` raises the baseline by exactly the guard cases it adds, in the same unit, under the rule of `WP5a-decisions.md` (14:12). The suffix of a new SCAT-side file is chosen by what the file is, not by the guard's list. | `./scripts/check.sh --full` exit 0 and its summary at each merge; `git diff dev -- packages/scat-tools/tests` is empty; `git diff dev -- baselines` read against the added files |
| R-2 | **Classification by run (mission R-12).** Every variant of the eight is named with its code site; each is tried as a plain shape over a records graph built by the loader that exists, and the record says plain (Core or SPARQL), plain only with a loader fact, or not plain, with the reason. For each plain variant the loader fact it relies on is named, and the share of detection that moved into the loader is stated. The TS-1 trigger is restated with these counts. If no variant of the eight is left that needs the form, the unit stops and raises an amendment (R-17) | `uv run python docs/rule-form/classify.py` exits 0 and fails if a variant has no outcome, a cited line does not hold the rule id, or the counts differ from the text; `uv run pytest tests/domain/test_domain_rules_docs.py`; the reviewer reads the reasons |
| R-3 | **The form is chosen by a recorded study (mission R-12).** The study has at least three alternatives, one of which is "reuse as is" (a registered function with declared metadata, which `run(checks=...)` does today) and one the stretch of plain shapes (SHACL-SPARQL or AF); criteria and weights follow R-4 to R-8 below; every cell is scored with a reason; a robustness check shows which weights or scores flip the result; the losing options and their revisit triggers are kept. The ACE records the decision | `uv run python docs/rule-form/study.py` exits 0, reproduces the totals in `design.md` and prints the flips; `WP5e-decisions.md` holds the decision |
| R-4 | **A rule of the form is data.** It is declared in the pairing's declaration file with the rule's id, tier, sense, and the types, fields and clauses it names; the base interprets it; the pairing supplies no code for it beyond a reader or loader that reports the facts the clause names. A second pairing's rule of the same form runs with a different rule set and different tiers and changes the report, with no change to a file of `src/byoo/` | `uv run pytest tests/domain/test_ruleform.py tests/domain/test_ruleform_second.py` (the second test hashes `src/byoo/` before and after, as `test_second_rules.py` does) |
| R-5 | **A malformed declaration of the form is refused** at load, with the reason, the place and what was required, and every reason is reported at once: a clause that names a type, field or fact the domain does not declare; a clause kind outside the form's closed set; a rule of the form with no tier or no sense; a form declaration that names a status (the form reads none). This is the domain half of assembly; pair checks are part (c) | `uv run pytest tests/domain/test_ruleform_malformed.py`: one broken fixture per reason, each refused with its stated reason |
| R-6 | **The form reads no status and holds no SCAT term.** `ruleform.py` and the registry hook contain no status literal, no comparison of statuses and no import of `byoo.process` or `scat_tools`. Severity of a finding of the form is decided by the existing `tier_of` seam, so a rule that follows status (three of the eight do) is graded as today | `uv run pytest tests/domain/test_no_status_literal.py` (extended to `ruleform.py`); `grep -n "pyshacl" src/byoo` lists `conform.py` only; `tests/domain/test_ruleform_status.py` runs a form rule under two tiers of `tier_of` and sees both |
| R-7 | **The eight equal SCAT's checks, with multiplicity.** For each rule of the eight (each variant of it), over the recorded corpus: the rule fires in at least one call (else the corpus is extended with generated broken variants, recorded), the findings (rule id, file, location, severity) are equal as sets, and the number of findings per call is equal. Messages are not compared (K-021). The same report lists, for the other 23, the counts on both sides and the calls where they differ; a difference found there is listed, not a failure | `uv run pytest tests/domain/test_differential.py` (one test per rule, the eight added); the report file it writes |
| R-8 | **Each kind of clause is held by a seeded defect.** For every clause kind the form has, a deliberate defect in a scratch copy of its declaration (a wrong code, a wrong threshold, a dropped variant) fails R-7's comparison | `uv run pytest tests/domain/test_differential.py -k seeded` |
| R-9 | **Loader facts are a contract.** The facts the 31 rules need of a loader (L1 to L6 of `docs/domain-rules.md` and the new ones the eight need) are listed with the rules that need each; a test runs a loader against one probe vault per fact and fails naming the fact a loader does not state. The stand-in passes it today | `uv run pytest tests/domain/test_loader_facts.py`; `docs/rule-form/loader-facts.md` read against the rule table |
| R-10 to R-12 | (Moved to WP5c as R-28 to R-30: the mission R-11 checks, no coupling, static, and with a coupling. The numbers are not reused.) | |
| R-13 | **No pairing vocabulary in the new base code (mission R-1).** Terms are extracted from the instance data (`scat.ttl` types, fields, edge verbs; `rules.ini` rule ids; `rules.shacl`), not from a fixed list, and scanned as whole words in `src/byoo/domain/`; a seeded term in a scratch copy fails it. After WP5a-U6 merges, `scripts/check_vocabulary.py` also exits 0 | `uv run pytest tests/domain/test_ruleform_vocabulary.py`; `uv run python scripts/check_vocabulary.py` (once on `dev`) |
| R-14 | **The oracle is not the loader (G4).** `docs/rule-form/circularity.md` lists every call the stand-in makes into SCAT's check logic (`scat_tools.checks`, by file and line; 13 lines call `ctx` and 19 lines use check helpers in `scat_records.py` today). The real loader is SCAT's `read_vault` reached through the adapter of U6; the adapter imports nothing from `scat_tools.checks`. The differential is replayed over the adapter, and every mismatch against the stand-in's result is classified (a loader fact missing, a defect in a shape, a defect in the stand-in) | `uv run pytest tests/domain/test_real_loader.py` (grep test on the adapter's imports; the replay); `docs/rule-form/circularity.md` read against `grep -n "scat_tools.checks\|ctx\." tests/domain/scat_records.py` |
| R-15 | **Storage and SCAT's runtime are untouched.** No line of `vault.py`, `rdf.py`, `export.py`, `tbox.py`, `ops/`, `checks/**` outside `rules.ini` changes; no new check or file reaches SCAT's users; nothing under `src/byoo/domain/` imports `vault`, `rdf` or an I/O module (WP5b R-14 holds) | `git diff --stat dev...HEAD` read against the list; `uv run pytest tests/domain/test_no_storage.py` |
| R-16 | **The blast radius holds** and a shared file changes only in the region the table names | `git diff --name-only dev...HEAD` per unit and for the package, read against the tables; the review lists every shared-file hunk |
| R-17 | **The package's own checks run from the one command** (new tests under `tests/`, run by `scripts/check.sh` with the rest; no new step), the time they add to the fast tier is measured and stated, and needs found outside these goals are raised as amendments, not built (mission R-10) | `./scripts/check.sh` exit 0; the time in `WP5e-review.md`; the list of amendments there |
| R-18 | **The differential does not call SCAT's check context to build its input.** The adapter and every function that builds the differential's input graph make no call to SCAT's check context (`Ctx`, `scat_tools.checks.ctx`) and reach the vault only through `read_vault`; the oracle side (SCAT's check functions) is run separately and is the only part that uses the check context | `uv run pytest tests/domain/test_real_loader.py -k no_oracle_input`: an import and call scan of the adapter and the input builders finds no `Ctx` or `scat_tools.checks` use, and the whole input graph is built for every vault of the corpus with `Ctx` replaced by a stub that raises on construction (the oracle's findings having been recorded before the stub is installed) |

## Unit split

Each unit is its own branch in its own worktree and merges into `dev` with `scripts/check.sh --full` green. Each is built by one activity-specific agent and checked by a fresh reviewer who runs the stated checks. Tests are written first against the requirement a unit carries (a failing test, then the code). The PM may regroup within the scope. Sizes are rough *(default)*: S about half a day, M about a day and a half, L about three days.

| Unit | Role | Size | Files (its one set) | Carries | Waits on |
|---|---|---|---|---|---|
| **U2** the eight by run | ontology engineer | M | `docs/rule-form/classification.md`, `classify.py`; the eight rows and counts of `docs/domain-rules.md` and `.py`; scratch shapes, none merged into `rules.shacl` | R-2 | WP5c-U2 on `dev` (the package's start condition) |
| **U3** the design record | trade analyst | M | `docs/rule-form/design.md`, `study.py`; the ACE's decision in `WP5e-decisions.md` | R-3 | U2 |
| **U4** the form in the base | Python developer | L | `src/byoo/domain/ruleform.py`, the region of `registry.py`, `__init__.py` exports, `tests/domain/test_ruleform*.py` and fixtures; extends `test_no_status_literal.py` and adds `test_ruleform_vocabulary.py` | R-4, R-5, R-6, R-13 | U3 and the ACE's decision; WP5a-U6 merged for the script half of R-13 |
| **U5** the eight, declared and proven | Python developer, then test engineer | L | form keys in `rules.ini`, shapes in `rules.shacl`, appended facts in `scat_records.py`, `scat_differential.py`, `test_differential.py`, `docs/rule-form/loader-facts.md`; `baselines/scat-tools.md` only under the rule | R-7, R-8, R-9 | U4 |
| **U6** the differential over the real loader | test engineer | M | `tests/domain/scat_vault_adapter.py`, `tests/domain/test_real_loader.py`, `test_loader_facts.py` (probe vaults in `tests/domain/data/`), `docs/rule-form/circularity.md` | R-9, R-14, R-18 | U5 (builds its own adapter; no loader of part (d)) |
| **U8** records and review package | technical writer; a fresh reviewer for the review | S | `work-packages/WP5e-*`, `glossary.yaml` block, `baselines` only under the rule | R-1, R-15, R-16, R-17, D-7, D-8 | all |

Order: the package starts when WP5c-U2 is on `dev`. U2 first; U3 after U2; U4 after U3; U5 after U4; U6 after U5 (the adapter can be started earlier, in parallel with U3 to U5, since it needs only SCAT's `read_vault`); U8 last. The numbers U1 and U7 are not used: those units (the R-11 checks) moved to WP5c as U12 and U13.

## Definition of good

- Every rule SCAT checks is a line of data the base runs, or a plain shape; the eight are the same kind of thing as the other 23, and a second pairing's written-form or graph-property rule is a page of data. The differential test stands over a loader that cannot be accused of agreeing with the oracle because it is the oracle.

## Definition of good enough

- R-1 to R-9 and R-13 to R-18 are met, each with its stated check run and the output kept in `WP5e-review.md` (R-10 to R-12 are WP5c's now); R-14 and R-18 are met on the adapter over `read_vault`.
- All of the eight are either proved equal (R-7, R-8) or listed in `WP5e-review.md` with the reason they stay on their functions, and the TS-1 position is stated with the real counts.
- The design record is decided by the ACE and its script reproduces its totals.
- Every changed SCAT test is listed with a reason; none is expected.
- The ACE has recorded its own run of `scripts/check.sh --full` at the merge commit.

## Definition of done

Good enough is met, **no open item remains unresolved**, and the supervisor has accepted the work by the acceptance record above.

## Agent's defaults

The supervisor's approval of this list is one item. Each is marked *(default)* where it appears.

1. **The ACE's closed TS-1 call stands.** The spike (U2) restates the count and the loader weight and does not reopen the trigger. If it finds the eight all plain with no detection moved into the loader, it stops and raises an amendment (R-2, R-17). *(default)*
2. **Equality only, no switch.** SCAT's check functions stay the source of findings; the form's route for the eight is proved equal in tests, as WP5b did for the 23 (OD3).
3. **The form emits findings and never reads a status.** Severity by status stays with the existing `tier_of` seam, which part (c) replaces. This keeps the two packages off the same lines (R-6).
4. **Candidate shape of the form, for D-2 to score and not fixed here:** a rule is one or more clauses, each a plain shape, a *loader-fact* clause (a typed problem the reader or loader reports, such as an unparsable front matter, a table row with the wrong cell count, a missing configuration file), or a *graph-property* clause (a count of connected parts of the subgraph one record tells). The first alternative of the study is the status quo (a registered function by id with declared metadata) and the second the stretch of SHACL-SPARQL. *(default)*
5. **Where the declarations live.** In `checks/rules.ini` beside the rule's present declaration, and shapes in `ontology/rules.shacl`. Suffixes are the files' own; if a new SCAT-side file falls under the stakeholder guard, the baseline rule applies; WP5b's choice of unguarded suffixes is not repeated *(default; R-1)*.
6. **The real loader** is SCAT's `read_vault` through an adapter WP5e builds in `tests/domain/scat_vault_adapter.py`; the stand-in leaves `tests/` only if it becomes that adapter; no page loader is requested of WP5d (OD4) *(default; R-14, R-18)*.
7. **Multiplicity** is compared for the eight, and reported for the 23 without failing on a difference found there (WP5b found one, SCAT-ATTR-LINK) *(default; R-7)*.
8. **The corpus** is `tests/domain/data/scat_corpus.json.gz` as it stands; if one of the eight never fires in it, generated broken variants are added to a separate recorded file and not to the recorded corpus *(default; R-7)*.
9. **Shared-file rules** are as in "Blast radius", the PM's merge gate serialising and the second to merge rebasing *(default)*.
10. **Glossary:** one appended block holding the terms WP5b proposed and did not append (plain shape, rule registry, declared rule form, written form, status reader, role voice, conformance adapter, differential test) and WP5e's (records loader, loader fact) *(default)*.
11. **Sizes** of units are rough guides to the PM, not estimates the ACE is held to *(default)*.
12. **Recheck before use.** Line numbers cited in this scope (for example `frontmatter.py:42`) are rechecked against the tree at each unit's start; the script of R-2 fails on a moved line *(default)*.

## Decisions OD1 to OD4 (all decided)

Decided by the ACE under the mandate, 20 Dec 2026, 16:15, quoted in `WP5e-decisions.md`. The draft is now written for the decided options; the option texts are kept for the record.

- **OD1. Does WP5e stand alone?** **Decided: (b)** the R-11 units (U1 and U7, with R-10 to R-12) move to WP5c as U12 and U13 and R-28 to R-30, because the R-11 checks are the acceptance tests of WP5c's mechanism, which owns the no-coupling test pairing; WP5e stands alone with the rule form and the real-loader differential, as six units (U2 to U6, U8), starting after WP5c-U2. Folding the whole package into WP5c or WP5d was not chosen. (`WP5e-decisions.md`, OD1; `WP5c-decisions.md`, OD5.)
- **OD2. Is the declared form a change to the domain contract?** **Decided: (b)** the form does not change the domain contract (DC-10 is not amended): the form is how rules of a recorded exception class run, and the contract text is unchanged. (`WP5e-decisions.md`, OD2, OD4.)
- **OD3. Does this part switch SCAT's runtime to the base for any rule?** **Decided: no amendment, and not here.** Mission R-4 asks that the SCAT pairing pass SCAT's suite, and the default makes SCAT's behaviour the oracle; whether SCAT's checks run on the base's engine at runtime is an engineering choice inside the mission. WP5e proves equality for the eight (option (a)); switching SCAT's runtime to the base's engine is weighed in WP5f or the M2 tidiness pass, on evidence (speed, error messages identical). (`WP5e-decisions.md`, OD3.)
- **OD4. Which loader is "the real loader" for U6?** **Decided:** SCAT's own `read_vault`, reached through an adapter that WP5e builds (U6); WP5d builds no page loader (`WP5d-decisions.md`, OD5). The stand-in leaves `tests/` only if it becomes that adapter, and the differential must not call SCAT's check context to build its input (R-18). Accepting the stand-in as is (option (c)) was not chosen. (`WP5e-decisions.md`, OD2, OD4.)
