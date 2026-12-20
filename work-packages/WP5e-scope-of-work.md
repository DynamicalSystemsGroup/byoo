# WP5e — Scope of work: the base carved, part (e), the declared rule form and the R-11 checks

| | |
|---|---|
| **Status** | DRAFT. Approved only by the recorded act below. Nothing in this package is executed before then. |
| **Supervisor (accountable)** | mzargham |
| **Repository** | `DynamicalSystemsGroup/byoo`; this document at `work-packages/WP5e-scope-of-work.md` |
| **Approval record** | Verbal, quoted verbatim with the time in `work-packages/WP5e-decisions.md` (OD-7). Under the mandate in `work-packages/driver-log.md` the ACE holds this gate. |
| **Acceptance record** | Verbal, quoted verbatim with the time in `work-packages/WP5e-decisions.md`. The ACE holds this gate on its own verification (a fresh-context review in `work-packages/WP5e-review.md`); the supervisor accepts by merging the milestone PR. |
| **Precondition** | WP2 (TS-1 decided: pySHACL as is, a declared rule form only for what plain shapes cannot express), WP3 (the contracts) and WP4 (SCAT in the tree) are accepted. WP5b is accepted (`WP5b-decisions.md`, 15:49: the declared rule form is for 8 rules, the differential test's stand-in loader is carried forward). WP2b is accepted and D-6 is decided: option (iv-a), pages canonical for X_D, process records appended to a store for X_P (`MISSION-decisions.md`, 12:51). WP5a-U6 (vocabulary script, process assembly, trace test) is in flight in another worktree. WP5c (coupling, waivers, assembly, pairings) and WP5d (storage per D-6 iv-a) are being scoped in parallel; their contents here are read from `breakdown.md` and are to be reconciled by the PM (see "Disjointness"). |

**Numbering.** Goals, deliverables and requirements below (G1, D-1, R-1, ...) are local to WP5e. Items of `MISSION.md` are cited as "mission R-1" and so on. `DC-n`, `CC-n`, `PC-n` are elements of `docs/contracts/`; "the registry" is `src/byoo/domain/registry.py`; "the eight" are SCAT-CAP-CONFIG, SCAT-FM-PARSE, SCAT-FM-SHAPE, SCAT-NARRATIVE-PARTS, SCAT-OLD-SHAPE, SCAT-STATEMENT, SCAT-TABLE-HEADER, SCAT-TABLE-ROW (the rules `docs/domain-rules.md` classes as not plain shapes); "the stand-in" is `tests/domain/scat_records.py`; "the records loader" is the production code that turns a vault into the records graph the base conforms (it does not exist yet, see "Disjointness"). Words are used in the senses of `glossary.yaml`: base, domain ontology, X_D, X_P, coupling constraint, hard and soft, mechanism, policy, pairing.

## Purpose

Two things are left over from the carve. **First**, the ACE closed the TS-1 trigger on 2026-12-20 14:55 (`WP5b-decisions.md`): 23 of SCAT's 31 rule ids are plain shapes proven equal to SCAT's checks, so the declared rule form of TS-1 option C is built, for the eight only, in a later WP5 part. This is that part. The classification of the eight was made by reading: WP5b's review says "none was tried as a shape". **Second**, mission R-11 (X = X_D x X_P; with no coupling the factors are checked independently, and a declared coupling is checked by the base's generic mechanism) has per-factor tests in WP5a and WP5b but no check of the pair, and the differential test that backs the 23 shapes runs over a graph built by the test's own stand-in loader, which the review named as a limit (and which makes 13 calls on SCAT's own check context `Ctx` (19 lines with its helpers), so it is not independent of the oracle).

The package does four things: it tries the eight by run and records what a plain shape can and cannot say of each; it records the choice of the rule form by a small trade study (mission R-12); it builds the form in the base and states the eight in it, proven equal to SCAT's checks by the differential test; and it checks mission R-11 and the differential test against a records loader that does not borrow SCAT's check logic. It does not switch SCAT's runtime to the base (OD3), and it builds no storage.

## Size of the package, counted in units

Eight units (U1 to U8): three small, three medium, two large, about 12 agent-days at the rough sizes of "Agent's defaults" (WP5b had eight units). It is not too small to stand alone by count. But three of its parts hang on other packages: the coupling half of mission R-11 needs WP5c's mechanism (U7), the real-loader differential needs WP5d's loader (U6), and the five written-form rules are bound to the page reader that part (d) owns. The core that stands alone is U2 to U5 (about 8 days, two large units). **OD1 is therefore first**: stand alone, or move the R-11 units (U1 and U7, about 1 day) into WP5c, where the mission's own check ("a test pairing with no coupling; the SCAT pairing with `requiredFrom` as a coupling constraint") is built. The draft is complete in both shapes: if OD1 chooses a fold, U1 and U7 and requirements R-10 to R-12 move to the package named, unchanged.

## Goals

- **G1. The eight are classified by run.** Each of the eight is split into its variants (one id may have a shape variant and a file-state variant); each variant is tried as a plain shape over the records graph, with the outcome and the part of the detection that had to move into loader facts. The TS-1 position is restated with these counts. The ACE's closed call is not reopened by this (see "Agent's defaults").
- **G2. A declared rule form for what remains.** The base holds one declared form, chosen by a recorded trade study, that states every variant the plain shapes cannot, as data a pairing supplies. The registry runs it beside shapes and registered functions. A second pairing's rule of the same form runs with no change to base code (mission R-2 in the domain).
- **G3. The eight, stated and proven.** SCAT's eight rules are declared in that form (or, per variant, as shapes), and for each the findings equal SCAT's check functions' findings over the recorded corpus, counted with multiplicity.
- **G4. The differential test is checked against a loader that is not its oracle.** The stand-in's dependence on SCAT's check logic is inventoried; the differential is rerun over the records loader; the facts each rule needs of any loader (L1 to L6, and the new ones the eight need) are a stated, tested contract.
- **G5. Mission R-11 is checked on the pair.** With no coupling declared, changing X_P changes no finding on X_D and changing X_D changes no result on X_P, both directions, statically and by test. With a coupling declared, exactly the findings the law names change.
- **G6. Behaviour is preserved.** SCAT's suite passes in full at every unit's merge, and the count rule of `baselines/scat-tools.md` holds.

## Non-goals

- **Switching SCAT's runtime to the base.** SCAT's check functions stay the source of SCAT's findings; the base's route for the eight is proved equal in tests, as WP5b did for the 23. See OD3.
- **Storage and the records loader.** Reading pages, the vault, the structure export and the process-record store (`vault.py`, `rdf.py`, `export.py`) are part (d). WP5e consumes a loader and states the facts it needs; it builds none (OD4 gives the fallback).
- **The coupling mechanism, waivers, tiers, assembly of pairs and the pairings for mission R-2 and R-3** (part (c)). WP5e's form emits findings and never reads a status; severity by status stays with the existing `tier_of` seam until part (c) replaces it.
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
| `tests/factors/**` (new) | the mission R-11 checks (U1, U7) |
| `docs/rule-form/**` (new) | the classification by run, the design record and its script, the loader-facts contract, the circularity inventory (U2, U3, U6) |
| `docs/domain-rules.md` and `docs/domain-rules.py` | WP5b's, shared: only the eight rows, the engine-route section, the loader-facts list and the counts block; not "Status readers" |
| `packages/scat-tools/src/scat_tools/checks/rules.ini` | shared with WP5c: only the form keys of the eight sections; their `status_*` lines stay byte-identical |
| `packages/scat-tools/ontology/rules.shacl` | shared: only shapes for variants U2 shows are plain |
| `tests/domain/test_differential.py`, `scat_differential.py` | WP5b's, shared: the rules the form states, the multiplicity report, the second loader (U5, U6) |
| `tests/domain/scat_records.py` | WP5b's, shared with WP5d: append-only fact functions for the new loader facts (U5) |
| `baselines/scat-tools.md` | only under the baseline rule (`WP5a-decisions.md`, 14:12), if a unit adds a file under `packages/scat-tools/src/scat_tools/` |
| `glossary.yaml` | append-only: one block of WP5e's terms |
| `work-packages/WP5e-*` | the package's records (U8) |

**Never edited by WP5e:** `packages/scat-tools/src/scat_tools/checks/{frontmatter,vaultwide,statement,table,ctx}.py` and the rest of `checks/**`, `tbox.py`, `vault.py`, `rdf.py`, `export.py`, `ops/**`, `mcp_server/**`, `src/byoo/process/**`, `scripts/check.sh`, `scripts/check_vocabulary.py`, `pyproject.toml`, `uv.lock`, `.github/`, `board.md`, `INDEX.md`, `driver-log.md`.

**Disjointness.** Disjoint by files except at the shared rows above, each split by region and serialised by the PM's merge gate (the second to merge rebases).

- **WP5a-U6** (vocabulary script, process assembly, trace test: `scripts/check_vocabulary.py` and its test, the `check.sh` wiring, `src/byoo/process/` assembly modules, `tests/process/test_trace.py`). WP5e edits none. It **depends on U6** only for one check: when U6 has merged, `scripts/check_vocabulary.py` runs over the new `src/byoo/domain/ruleform.py` and exits 0 (R-13). Before then R-13's own extraction-based test stands. Whether U6's term sets reach domain terms (record types, fields, edge verbs, rule ids) is not known from its scope (it reads SCAT's process instance); U8's review states it, and an extension, if needed, is a small follow-up after U6 merges, not an edit by WP5e.
- **WP5c** (as `breakdown.md` gives it: coupling, waivers, assembly checks, the pairings for mission R-2 and R-3). Meeting points: `registry.py` (WP5c replaces `StatusBehaviour` with the coupling form; WP5e's code never imports `Rule.status` and adds no line to the tier path, so the two edits are in different regions); `rules.ini` (WP5c rewrites the `status_*` keys of STATEMENT, TABLE-HEADER and TABLE-ROW, which are three of the eight; WP5e adds form keys to the same sections and leaves `status_*` alone); `docs/domain-rules.*` ("Status readers" is WP5c's). WP5e U7 needs WP5c's coupling declaration, and U1 reuses WP5c's no-coupling test pairing if it exists, else builds the small one in `tests/factors/`.
- **WP5d** (storage per D-6 iv-a: the vault stays canonical for X_D, process records go to a store, the structure graph is a one-way export). Meeting points: the records loader (WP5d builds it; WP5e's U6 needs it and U5's new facts L7 onwards are the requirement WP5d's loader must meet, so the fact list in `docs/rule-form/loader-facts.md` goes to the PM to give WP5d); `tests/domain/scat_records.py` (append-only for WP5e, and WP5d may move it, in which case WP5e's appended functions move with it); the written-form rules (iv-a keeps pages as the source, so the page reader that finds the five written-form problems is unchanged by D-6; WP5d must not remove the reader's problem records).
- **WP5b** is accepted; its files are edited only as the table says.

## Deliverables

| ID | Deliverable | Serves |
|---|---|---|
| D-1 | **Classification of the eight by run.** `docs/rule-form/classification.md` with `docs/rule-form/classify.py`: each rule's variants (with the code site), each tried as a plain shape with its outcome, the loader facts it needs, and the counts. The eight rows and the counts block of `docs/domain-rules.md` updated to match. | G1 |
| D-2 | **The design record of the rule form**: a small trade study with desk research, at least three alternatives, weighted criteria, scores with reasons, a robustness check, its script, and the ACE's recorded decision. `docs/rule-form/design.md`, `docs/rule-form/study.py`. | G2 |
| D-3 | **The declared rule form in the base**: `src/byoo/domain/ruleform.py`, its hook in the registry, its refusals of malformed declarations, and a second-pairing fixture. | G2 |
| D-4 | **The eight, declared and proven**: the form declarations in `rules.ini`, any shapes for plain variants, the loader facts they need, and the differential extended with multiplicity and one seeded-defect test for each kind of clause. | G3 |
| D-5 | **The loader-facts contract and the differential over a second loader**: `docs/rule-form/loader-facts.md`, `docs/rule-form/circularity.md` (every call the stand-in makes into SCAT's check logic, by line), a test that runs a loader against one probe vault per fact, and the differential run over the records loader. | G4 |
| D-6 | **The mission R-11 checks**: `tests/factors/`, the no-coupling harness (both directions, with a seeded cross read it must catch), the static import check, and the exact-coupling check. | G5 |
| D-7 | **Regression evidence**: both `check.sh` outputs at the last unit, the list of changed tests with reasons (mission R-4), the time the new tests add. | G6 |
| D-8 | **Records**: `WP5e-decisions.md` (approval and each call, verbatim) and `WP5e-review.md` (evidence, gaps, what was left in SCAT), and the glossary block. | G6 |

Traceability: G1 by D-1; G2 by D-2, D-3; G3 by D-4; G4 by D-5; G5 by D-6; G6 by D-7, D-8.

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
| R-10 | **Mission R-11, no coupling: the factors are independent, both directions.** On a pairing that declares no coupling constraint: for every sampled assignment of statuses and stages (X_P), the findings on every domain record are identical; for every sampled change to the records (add, delete, corrupt a field, X_D), every result the process side gives over X_P alone (status in set, stage valid, admissibility of an action by status and stage) is identical. Sampling is seeded and listed. A cross read planted in a scratch copy of the base (a domain rule that reads a status, a process check that reads a record) fails it | `uv run pytest tests/factors -k no_coupling`, on the shelf domain with WP5a's test process pairing and on a minimal second pair; `-k seeded_cross_read` |
| R-11 | **Mission R-11, static.** `byoo.domain` imports nothing from `byoo.process` and the reverse; neither imports a pairing; the registry's rule declarations carry no status except as the opaque names of an existing status behaviour (until part (c) moves them); the check fails on a planted import | `uv run pytest tests/factors -k static`; WP5a's `tests/process/test_independence.py` still passes |
| R-12 | **Mission R-11, with a coupling: exactly the findings the law names change.** On the SCAT pairing, with part (c)'s coupling declarations in force and with them removed, the findings that differ over the corpus are exactly those of the rules the declarations name (CC-3, CC-4, CC-7), and the findings with them in force equal SCAT's today. Needs part (c) | `uv run pytest tests/factors -k exact_coupling` (skipped with its reason before part (c) merges, and the skip is listed in U8) |
| R-13 | **No pairing vocabulary in the new base code (mission R-1).** Terms are extracted from the instance data (`scat.ttl` types, fields, edge verbs; `rules.ini` rule ids; `rules.shacl`), not from a fixed list, and scanned as whole words in `src/byoo/domain/`; a seeded term in a scratch copy fails it. After WP5a-U6 merges, `scripts/check_vocabulary.py` also exits 0 | `uv run pytest tests/domain/test_ruleform_vocabulary.py`; `uv run python scripts/check_vocabulary.py` (once on `dev`) |
| R-14 | **The oracle is not the loader (G4).** `docs/rule-form/circularity.md` lists every call the stand-in makes into SCAT's check logic (`scat_tools.checks`, by file and line; 13 lines call `ctx` and 19 lines use check helpers in `scat_records.py` today). The records loader under test imports nothing from `scat_tools.checks`. The differential is replayed over that loader, and every mismatch against the stand-in's result is classified (a loader fact missing, a defect in a shape, a defect in the stand-in) | `uv run pytest tests/domain/test_real_loader.py` (grep test on the loader's imports; the replay); `docs/rule-form/circularity.md` read against `grep -n "scat_tools.checks\|ctx\." tests/domain/scat_records.py` |
| R-15 | **Storage and SCAT's runtime are untouched.** No line of `vault.py`, `rdf.py`, `export.py`, `tbox.py`, `ops/`, `checks/**` outside `rules.ini` changes; no new check or file reaches SCAT's users; nothing under `src/byoo/domain/` imports `vault`, `rdf` or an I/O module (WP5b R-14 holds) | `git diff --stat dev...HEAD` read against the list; `uv run pytest tests/domain/test_no_storage.py` |
| R-16 | **The blast radius holds** and a shared file changes only in the region the table names | `git diff --name-only dev...HEAD` per unit and for the package, read against the tables; the review lists every shared-file hunk |
| R-17 | **The package's own checks run from the one command** (new tests under `tests/`, run by `scripts/check.sh` with the rest; no new step), the time they add to the fast tier is measured and stated, and needs found outside these goals are raised as amendments, not built (mission R-10) | `./scripts/check.sh` exit 0; the time in `WP5e-review.md`; the list of amendments there |

## Unit split

Each unit is its own branch in its own worktree and merges into `dev` with `scripts/check.sh --full` green. Each is built by one activity-specific agent and checked by a fresh reviewer who runs the stated checks. Tests are written first against the requirement a unit carries (a failing test, then the code). The PM may regroup within the scope. Sizes are rough *(default)*: S about half a day, M about a day and a half, L about three days.

| Unit | Role | Size | Files (its one set) | Carries | Waits on |
|---|---|---|---|---|---|
| **U1** the no-coupling harness and the static check | test engineer | S | `tests/factors/**` | R-10, R-11 | nothing (reuses WP5c's test pairing if merged) |
| **U2** the eight by run | ontology engineer | M | `docs/rule-form/classification.md`, `classify.py`; the eight rows and counts of `docs/domain-rules.md` and `.py`; scratch shapes, none merged into `rules.shacl` | R-2 | nothing |
| **U3** the design record | trade analyst | M | `docs/rule-form/design.md`, `study.py`; the ACE's decision in `WP5e-decisions.md` | R-3 | U2 |
| **U4** the form in the base | Python developer | L | `src/byoo/domain/ruleform.py`, the region of `registry.py`, `__init__.py` exports, `tests/domain/test_ruleform*.py` and fixtures; extends `test_no_status_literal.py` and adds `test_ruleform_vocabulary.py` | R-4, R-5, R-6, R-13 | U3 and the ACE's decision; WP5a-U6 merged for the script half of R-13 |
| **U5** the eight, declared and proven | Python developer, then test engineer | L | form keys in `rules.ini`, shapes in `rules.shacl`, appended facts in `scat_records.py`, `scat_differential.py`, `test_differential.py`, `docs/rule-form/loader-facts.md`; `baselines/scat-tools.md` only under the rule | R-7, R-8, R-9 | U4 |
| **U6** the differential over the records loader | test engineer | M | `tests/domain/test_real_loader.py`, `test_loader_facts.py` (probe vaults in `tests/domain/data/`), `docs/rule-form/circularity.md` | R-9, R-14 | U5 and the records loader of part (d) (OD4) |
| **U7** the coupling half of mission R-11 | test engineer | S | `tests/factors/test_exact_coupling.py` | R-12 | U1 and part (c)'s coupling mechanism |
| **U8** records and review package | technical writer; a fresh reviewer for the review | S | `work-packages/WP5e-*`, `glossary.yaml` block, `baselines` only under the rule | R-1, R-15, R-16, R-17, D-7, D-8 | all |

Order: U1 and U2 run in parallel (disjoint files); U3 after U2; U4 after U3; U5 after U4; U6 after U5; U7 after U1 and part (c); U8 last. U7 and U6 may merge after the others and hold the package open until part (c) and part (d)'s loader land; if either is late, the PM raises it to the ACE rather than dropping the requirement.

## Definition of good

- Every rule SCAT checks is a line of data the base runs, or a plain shape; the eight are the same kind of thing as the other 23, and a second pairing's written-form or graph-property rule is a page of data. The differential test stands over a loader that cannot be accused of agreeing with the oracle because it is the oracle. Mission R-11 is a test one can read in a minute: change one factor, watch the other not move, and plant a cross term to see the test catch it.

## Definition of good enough

- R-1 to R-17 are met, each with its stated check run and the output kept in `WP5e-review.md`; R-12 and R-14 are met on part (c)'s coupling and part (d)'s loader, or the review states, with the ACE's recorded disposition, which of them waits and why.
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
6. **Sampling for the independence checks** uses a fixed seed and stdlib `random`, with the sampled assignments listed in the test; no new dependency *(default; R-10)*.
7. **Multiplicity** is compared for the eight, and reported for the 23 without failing on a difference found there (WP5b found one, SCAT-ATTR-LINK) *(default; R-7)*.
8. **The corpus** is `tests/domain/data/scat_corpus.json.gz` as it stands; if one of the eight never fires in it, generated broken variants are added to a separate recorded file and not to the recorded corpus *(default; R-7)*.
9. **Shared-file rules** are as in "Blast radius", the PM's merge gate serialising and the second to merge rebasing *(default)*.
10. **Glossary:** one appended block holding the terms WP5b proposed and did not append (plain shape, rule registry, declared rule form, written form, status reader, role voice, conformance adapter, differential test) and WP5e's (records loader, loader fact) *(default)*.
11. **Sizes** of units are rough guides to the PM, not estimates the ACE is held to *(default)*.
12. **Recheck before use.** Line numbers cited in this scope (for example `frontmatter.py:42`) are rechecked against the tree at each unit's start; the script of R-2 fails on a moved line *(default)*.

## Open decisions (for the supervisor)

- **OD1. Does WP5e stand alone?** By count it can (eight units), but its R-11 half (U1, U7; R-10 to R-12) tests the coupling mechanism that WP5c builds with the pairings the mission's own check names, and its loader differential and written-form rules lean on WP5d. Options: **(a)** stand alone, all eight units, U6 and U7 merging after the packages they wait on; **(b)** move the R-11 units (U1, U7 and R-10 to R-12, about one day) into WP5c and keep the rest as WP5e, which then has six units and is the "conformance remainder"; **(c)** fold the whole package into WP5c; **(d)** fold the whole package into WP5d.
  *Recommended: (b). The R-11 checks are the acceptance tests of WP5c's mechanism, and WP5c owns the test pairing with no coupling, so they cost less there and need no hand-off. The rule form is neither coupling nor storage, and (c) and (d) would make the two largest remaining parts larger. It is the ACE's call, and either shape of the draft is complete.*
- **OD2. Is the declared form a change to the domain contract?** The domain contract closes the kinds of DC-10 and says that adding one is a recorded call, and it puts written-form rules outside the kinds as an open point. Options: **(a)** the form is a small closed set of new kinds in DC-10 (an amendment to `docs/contracts/domain-contract.md` and its assembly checks RR-41); **(b)** no change to DC-10: the form is how rules of a *recorded exception class* are run (the class `written-form` and the exception classes a declaration records), and the contract text is unchanged; **(c)** no form: the eight stay registered functions, and TS-1's option C is held to be met by the registry.
  *Recommended: (b). The mission delivers what SCAT and ANT need and no more (non-goal: generality beyond the two pairings); ANT's rules are shapes over Turtle and need none of these clauses. (c) contradicts the ACE's 14:55 call to build the form.*
- **OD3. Does this part switch SCAT's runtime to the base for any rule?** Today nothing in WP5a to WP5e does: SCAT's 31 check functions still produce SCAT's findings and the base's route is proved equal in tests. Options: **(a)** equality only (this draft); **(b)** switch the eight in this package, which edits `checks/{frontmatter,vaultwide,statement,table}.py`, three of which read status and are WP5c's seam; **(c)** equality only here, and a later package switches all 31 once part (c) has moved the status reads.
  *Recommended: (a), with (c) raised as an amendment candidate for the breakdown (mission G3 says SCAT runs on the base). It keeps this package off the status reads and the oracle in place.*
- **OD4. Which loader is "the real loader" for U6?** Options: **(a)** the records loader of part (d) once its unit has merged (U6 waits); **(b)** if part (d) delivers none, promote the stand-in out of `tests/` into a loader module of its own that imports nothing from `scat_tools.checks` (a small storage-adjacent build, with its own facts test); **(c)** accept the stand-in and record the circularity as a standing limit.
  *Recommended: (a), falling back to (b) only if the PM and the ACE find that part (d) delivers no records loader. (c) leaves the limit WP5b noted in place.*
