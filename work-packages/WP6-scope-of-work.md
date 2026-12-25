# WP6 — Scope of work: the ANT pairing: ANT's domain ontology and its light process ontology as two registry entries

| | |
|---|---|
| **Status** | **APPROVED** by the ACE under the mandate, Mon 21 Dec 2026, 15:12, with OD1 to OD7 all (a) and the defaults (`WP6-decisions.md`). koi's case files wait for the chief engineer's answer on its named people. |
| **Supervisor (accountable)** | mzargham |
| **Repository** | `DynamicalSystemsGroup/byoo`; this document at `work-packages/WP6-scope-of-work.md`, drafted on the branch `WP6-scope` from `dev` at `0468ff6e` |
| **Approval record** | Verbal, quoted verbatim with the time in `work-packages/WP6-decisions.md` (to be opened by the ACE). Under the chief engineer's mandate in `work-packages/driver-log.md` the ACE holds this gate, as for WP5f (`WP5f-decisions.md`). An amendment to `MISSION.md` is not the ACE's to make: it goes to the chief engineer under mission R-10. Contract changes inside the mission's goals are the ACE's (precedent: WP3 C-10, WP5f OD6). |
| **Acceptance record** | Verbal, quoted verbatim with the time in `work-packages/WP6-decisions.md`. The ACE holds this gate on its own verification (a fresh-context review in `work-packages/WP6-review.md`); the supervisor accepts by merging the M3 milestone PR. |
| **Precondition** | WP5f accepted by the ACE (its units are merged and its final merged-tree gate is recorded, `board.md` at `0468ff6e`; the acceptance itself is the ACE's row in `WP5f-decisions.md`, not yet written). Mission amendment 1 approved (21 Dec 08:30): its default 4 puts WP6 after WP5f in M3. The `dev` commit at which WP6's first unit branches is **the base reference** of R-2. `baselines/scat-tools.md` as it stands on `dev` (5757 passed, 26 skipped, 5783) is the count to hold. |

**Numbering.** Goals, deliverables and requirements below (G1, D-1, R-1, ...) are local to WP6. Items of `MISSION.md` are cited as "mission R-5"; `PC-n`, `DC-n`, `CC-n`, `AX-n`, `RR-n`, `BI-n` are elements of `docs/contracts/`; `MX-n` of `docs/architecture/logical.md`; `G-n` (the gaps), `AC-n` and "section 7" are D-1's (`docs/d1-commonality-variability.md`). `ant:<path>` cites ant-rdf at `d71b34e`, read only (the reference clone `/Users/z/Documents/GitHub/byoo-refs/ant-rdf`). Words are used in the senses of `glossary.yaml`, including WP5f's block (action declaration, attachment, trial, land, touched set, locality, checked region).

## Purpose

The mission's claim is that a new tool is two ontologies and no code. SCAT, from which the base was carved, cannot test that claim: the base was cut to fit it. ANT is the first test from outside. Mission G4 asks that "any material-semiotic reading can be done in a tool assembled from a conformed ANT domain ontology and a lighter process ontology of its own, written from ant-rdf's practice (dry run, review, the ethnographer's confirmation, commit; tiered severity; waivers)". Mission amendment 1 recasts this as **two registry entries**: ANT in the domain-ontology registry, and the light process in the process-ontology registry. Each process ontology must also say when and why it would be used.

The base was built ready for ANT (the breakdown: "the generality ANT needs ... goes into the logical contracts in WP3 even though SCAT does not exercise it"). The contracts already name ANT's needs: n-ary records (DC-5), scopes (DC-7), identity across scopes (DC-8), tiers and waivers (PC-28, PC-29), and plan mode (PC-30). WP5f put a sketch of ANT's process into the base's tests (`tests/mechanics/shapes/light.py`), and **this package replaces that sketch with the real entry**. Mission R-5 and R-6 set the bar: no change to the base's code, and ANT's readings preserved. Where ANT needs something the base lacks, WP6 does not build it. It raises the need as an amendment to the ACE.

## Which named items are in this package, and which are not

| Item | Here? | Evidence |
|---|---|---|
| Mission D-5: a conformed ANT domain ontology, a light process ontology, the alignment to ant-rdf's terms, at least two worked cases read in the tool | in | `breakdown.md` WP6 row; amendment 1, G4 row ("Kept, as two registry entries ... read on at least two ant-rdf worked cases") |
| Mission R-3 (assembly refuses broken instances) for the ANT entries and the pairing | in | The ACE's brief; WP5c built the checks (`src/byoo/assembly/`) |
| Mission R-5 and R-6 | in | R-5 is checked by `diff` of the base across D-5 (amendment 1's R-5 row) |
| Replacing WP5f's light fixture with the entry | in | WP5f scope, "Disjointness": "the real light process (WP6) ... replace the fixtures and must pass the same test with no change to `src/byoo/`" |
| Replacing `scripts/ant_terms.txt` with a reading of ANT's instance | in | The file's own header: "WP6 replaces this file with a read of ANT's process instance" (WP5a decisions, "F-2 and the ANT term file") |
| DC-14 (domain version) and PC-27 (guidance version on a signature) for ANT | in, settled for ANT's entries only | `assembly-checks.md`: both rows "deferred ... WP6"; `g7-spike.md` |
| The when-and-why attributes of ANT's light process (mission R-13) | **recorded provisionally; the schema and the assembly refusal are WP6b's** | Amendment 1 G6 and R-13; `breakdown.md` M3: "the attribute schema for process ontologies" is WP6b's |
| The registries, their physical form, the nine-pairing matrix, codified couplings | **not here (WP6b)** | `breakdown.md` M3; amendment 1 default 5 ("Its physical form is a trade study inside WP6b") |
| The glossary knowledge complex (domain), the agentic process | **not here (WP6b)** | as above |
| The architecture note, D-8 closed | **not here (WP7)** | `breakdown.md` WP7 row |
| The items WP5f routed to WP6b | classified below ("Risks"), none built here | `WP5f-review.md`, "Open, and routed to WP6b" |

## Terms (proposed; each to pass `scripts/check_vocabulary.py`)

None new in the base. WP6 adds no word to `src/byoo/`. Three words are used in this document and in the entry's documentation, and are proposed for the glossary block of D-7:

| Term | Sense |
|---|---|
| **entry** | One instance in a registry: the data and declarations of one domain ontology or one process ontology, with whatever plain functions the contracts let it supply (readers, operations, guards, checkers by rule id; PC-11, MX-10). Amendment 1's word |
| **worked case** | A case of ant-rdf's `instances/cases/`, read into the tool and run through the step |
| **alignment** | For each ant-rdf term, one of: *carried* (the same IRI and sense in the conformed ontology), *mapped* (carried in a changed form, with the change stated), *not carried* (with the reason) |

## Goals

- **G1. ANT's domain ontology as an entry.** ANT's vocabulary and its checks are declared in the base's domain contract: record types, fields, n-ary records, edge types, scopes, shared identity, constraints with tier, sense and locality, completeness rules, name and version. Check 2 accepts the entry. Its findings on ant-rdf's own data agree with ant-rdf's own checks, apart from the differences the alignment states.
- **G2. The alignment.** Every term of ant-rdf's core vocabulary and shapes is listed as carried, mapped or not carried, with a reason. Every term the worked cases use is carried or mapped (mission R-6).
- **G3. ANT's light process as an entry.** It replaces WP5f's light fixture and is written from ant-rdf's practice (section 7): the dry run and its review as a trial, the ethnographer's confirmation, landing, tiered severity, waivers that only grow, deciders, and the permissions now held in the harness. It states its when-and-why attributes provisionally. Check 1 accepts it, and WP5f's shape test passes with the fixture replaced by the entry.
- **G4. The pairing, assembled and run.** ANT's domain with ANT's light process assembles with no coupling (CC-1), unless a worked case shows a coupling is needed. At least two worked cases are read in the tool and run through the base's step (trial, land): koi with its several perspectives, and one more. Observer-relative readings survive.
- **G5. Assembly refuses broken ANT instances** (mission R-3). There is one broken instance per check, each refused with its named reason.
- **G6. The base is unchanged** (mission R-5). `src/byoo/` has no diff across WP6. Every need for a base change is raised as an amendment and recorded.
- **G7. Behaviour is preserved.** SCAT's suite passes in full at every merge and the baseline count holds.

## Non-goals

- **Any edit to `src/byoo/`.** Where ANT needs something the base lacks, the need is raised (see "When ANT needs what the base lacks").
- **The registries, their physical form and the matrix** (WP6b). WP6 builds the smallest entry form that the pairing needs (see "What an entry is"), and WP6b's trade study absorbs it.
- **The attribute schema for process ontologies and its assembly refusal** (mission R-13, WP6b). WP6 records ANT's attributes as plain data under amendment 1's own questions.
- **The glossary knowledge complex, the agentic process, the nine pairings, and any coupling other than one a worked case of ANT needs** (WP6b).
- **The architecture note** (WP7).
- **ant-rdf's tooling** (CLI, compilers, briefs, wiki, skills): neither replaced nor matched (mission non-goal). The worked cases are read and run through the base's step, not through a new front-end.
- **Ontology change as a governed action** (`ant:.claude/skills/ant-gvrn/`; AC-10, a direction outside the mission). ANT's maintainer role and its ontology-edit flow are not modelled.
- **Named graphs per perspective.** That is ant-rdf's deferred target (ADR-0001, decision 4). WP6 follows the single-graph rules ant-rdf runs under today (ADR-0001, decision 5; ADR-0003).
- **Writing to ant-rdf, or to the glossary-complex.** Both are read only, and no command is run inside the clone.
- **Changing SCAT** (`packages/scat-tools/**`) in any way.
- **New third-party dependencies**, performance work beyond the locality record of R-12, releases.

## What an entry is, physically (the minimal form WP6 needs)

SCAT's entry already sets the pattern. `scat_tools.pairing.PAIRING` is one bundle that the composing entry accepts (`byoo.assembly.check`, `assemble`). It holds a process instance built as plain data from the base's public constructors (`scat_tools/process/instance.py`; the base reads no process file format), a domain ontology in the loader's meta-vocabulary (a TBox read by `byoo.domain.load_domain`), rule declarations read by `load_registry` (`checks/rules.ini`), shapes for the `conform` route, a tier declaration, reader functions, guards and operations. WP5c's `tests/pairings/lab_pairing.py` repeats the same pattern at test scale.

**ANT's two entries take the same form, with nothing added** *(default 1)*:

| Part | What it is | Read by |
|---|---|---|
| `domain/ant.ttl` | ANT's vocabulary in the loader's meta-vocabulary, carried terms keeping ant-rdf's IRIs (OD3) | `byoo.domain.load_domain` |
| `domain/shapes/*.ttl` | ant-rdf's shapes as conformed: each shape carries its `conform:rule` id, and the not-carried shapes are removed and listed | `byoo.domain.conform` |
| `domain/rules.ini` | each rule's kind, tier, sense and locality (DC-9, DC-10, DC-11, DC-15) | `byoo.domain.load_registry` |
| `process.py` | the light process as plain data: roles, actions with their declarations, stageless admissibility, permissions with their enforcement mode, tiers and the waiver rule | `byoo.assembly` check 1; the step |
| `attributes.py` | the provisional when-and-why attributes (G3) | tests; WP6b |
| `pairing.py` | `PAIRING`, the bundle as SCAT's: process, domain declaration, tiers, no coupling, readers | `byoo.assembly.check` and `assemble` |
| `cases.py`, `operations.py` | reads a case snapshot into records and a graph; the operations the trial port runs for each writing action | the step; tests |
| `cases/` | the worked cases' data and ant-rdf's unmodified shapes, as OD2 decides, with their provenance and licence notices | `cases.py`; the oracle of R-5 |

Where the files sit is OD1. **How WP6b absorbs it.** Whatever physical form WP6b's trade study picks, an entry stays (a) data files the base's existing loaders read and (b) one module that hands out a bundle of the base's own types (`Pairing`'s fields). Registering the entry means listing that bundle. The provisional attributes are a flat mapping keyed by amendment 1's four questions, which WP6b's schema maps key by key. With SCAT's entry and ANT's in one form, the trade study has two real instances to fit and no third form to invent.

## When ANT needs what the base lacks (the amendment process)

1. The unit that meets the need stops that piece of work, keeps going with the rest, and writes the need down. The note says what ANT requires (`ant:` citation), which contract element or MX covers it or should, the failing test or broken instance that shows it, and the options.
2. The PM passes the note to the ACE, and the ACE records the call in `WP6-decisions.md`. There are three outcomes. (i) **Inside the contracts, pairing-side.** The entry supplies it as the contracts allow (a checker by rule id, a reader, an operation), and the alignment says so. (ii) **A contract or base change inside the mission's goals** (the ACE's call). It is built in a separate base package or unit, under its own scope and outside WP6's blast radius. WP6 then uses it from the `dev` that carries it, and R-2's base reference moves to that commit with the reason recorded. (iii) **A mission change.** It goes to the chief engineer under mission R-10.
3. **WP6 never edits `src/byoo/`.** R-2's diff check catches any edit that slips through.

Needs already visible from the reading are listed under "What in ant-rdf does not fit the base's contracts". OD7 settles the first of them before execution.

## Blast radius

**WP6 owns** (only WP6 edits these, or the region named):

| Path | What |
|---|---|
| the entry's directory (OD1: `packages/ant-entry/` by default *(default 2)*) | the parts above, new |
| `uv.lock` | under OD1 (a) only: the new workspace member, with no third-party package added. The file is the ACE's, so the change is made on the ACE's word |
| `tests/ant/` (new) | the entry's tests: assembly, broken instances, oracle, alignment, worked cases, locality, provenance |
| `tests/mechanics/shapes/light.py`, the light parameter in `tests/mechanics/test_shapes.py`, the light section of `docs/mechanics/shapes.md` | the fixture replaced by the entry (R-7). Each changed test is listed with its reason |
| `tests/domain/test_locality.py` | only if its parameter list needs ANT's domain added. The harness is WP5f's, parameterised by a domain's shapes and corpus |
| `scripts/check_vocabulary.py`, `scripts/ant_terms.txt` (deleted), `tests/test_check_vocabulary.py` | ANT's terms read from the entry; ANT tests added, none removed |
| `docs/ant/` (new) | the entry's documentation: the alignment, the mapping of ant-rdf's process states onto the step, the attributes, the worked cases' record |
| `docs/contracts/assembly-checks.md`, `traceability.md` | only the DC-14 and PC-27 rows, from "deferred, WP6" to what ANT declares, and any amendment the ACE approves. `docs/contracts/check.py` must pass |
| `glossary.yaml` | append-only: one block (the three terms above, and ANT's process words if the ACE wants them) |
| `work-packages/WP6-*` | the package's records, apart from those the ACE writes |

**Never edited by WP6:** `src/byoo/**`; `packages/scat-tools/**`; `baselines/**`; every other test of `tests/` not named above; `scripts/check.sh`, `pyproject.toml` (OD1 (a) needs no edit, since the workspace globs `packages/*`), `.github/`; `work-packages/{board,INDEX,driver-log}.md`, `WP5f-decisions.md`; the ant-rdf clone and the glossary-complex.

## Disjointness with other work

- **WP6b** starts after WP6, or alongside it on disjoint files if the ACE prefers. It owns the registries, the attribute schema, the matrix, the glossary domain and the agentic process. WP6 hands it (1) the entry form above, (2) ANT's two entries, (3) ANT's provisional attributes, (4) the list of needs raised and their outcomes, and (5) ANT's locality record (R-12). The two share no file, except `glossary.yaml` (append-only blocks) and, if both run at once, `scripts/check_vocabulary.py`. For that file the default is that WP6 merges first *(default 9)*.
- **WP5f's fixture.** `tests/mechanics/shapes/light.py` is replaced. The agentic, heavy and fourth shapes are not touched.
- **Nothing else is in flight** on `dev` at `0468ff6e` (`board.md`: WP5f's units all merged).

## Deliverables

| ID | Deliverable | Serves |
|---|---|---|
| D-1 | **ANT's domain entry**: `domain/ant.ttl`, the conformed shapes, `rules.ini` with a locality for each rule, name and version (DC-14). Check 2 accepts it | G1 |
| D-2 | **The alignment**: `docs/ant/alignment.md`, with a machine-readable table beside it that the test reads | G2 |
| D-3 | **ANT's light process entry**: `process.py` with the declarations, tiers and waiver rule; `attributes.py`; the light fixture replaced; `docs/ant/process.md` mapping ant-rdf's implied states (section 7) onto trial, land, finding, waiver and lapse | G3 |
| D-4 | **The pairing and the worked cases**: `pairing.py`; the case snapshot with its provenance; `cases.py` and `operations.py`; `tests/ant/` with the scripted trajectories; `docs/ant/cases.md` recording what each case shows | G4 |
| D-5 | **The broken instances**: one per check of mission R-3 for the ANT entries and the pair | G5 |
| D-6 | **The oracle and the locality record**: ANT's findings against ant-rdf's own checks (R-5); ANT's rules through WP5f's equivalence harness, with times (R-12) | G1 |
| D-7 | **Vocabulary**: ANT's terms read from the entry; `scripts/ant_terms.txt` retired | G6 |
| D-8 | **Regression evidence and records**: `--full` at each merge, the base-diff record, the needs raised and their outcomes, the changed tests with their reasons, `WP6-review.md`, the glossary block | G6, G7 |

Traceability: G1 by D-1, D-6; G2 by D-2; G3 by D-3; G4 by D-4; G5 by D-5; G6 by D-7, D-8; G7 by D-8.

## Requirements

Functional and logical level. The entries declare. The base runs its mechanism and is not edited.

| ID | Requirement | Checked by |
|---|---|---|
| R-1 | **Regression oracle (mission R-4, R-9).** After every unit, `scripts/check.sh --full` exits 0 with SCAT's counts at `baselines/scat-tools.md` (5757 / 26 / 5783 as `dev` stands). No SCAT test is deleted, changed or skipped. Every changed root test is listed with its reason | `./scripts/check.sh --full`, exit code and summary at each merge (the PM's gate); `git diff <base ref>..HEAD --stat -- packages/scat-tools baselines`, which must be empty |
| R-2 | **The base is unchanged (mission R-5).** `src/byoo/` has no diff across WP6. A need for a base change is raised as an amendment (see the section above), never edited in | `git diff <base ref>..HEAD --stat -- src/byoo`, empty at each merge and at the end; the list of needs raised, with outcomes, in `WP6-review.md` |
| R-3 | **ANT's domain is declared in the domain contract.** Record types (DC-1) with their identity statement. Fields (DC-2) and value sets (DC-3), including the claim-like `hasStatus` as a domain value set (G-9) and the role a characterization assigns. References (DC-4), and the characterization as a record with several typed references, each with its role in the record and its cardinality (DC-5, G-1). Edge types with their end pairs and no layer chain (DC-6, G-2). The scope dimensions case and perspective (DC-7, G-3). The actant as shareable across perspectives, with its label and description as identity (DC-8, ADR-0003). Constraints, each with its kind, tier, sense and locality (DC-9, DC-10, DC-15), from ant-rdf's Tier-1 and Tier-2 shapes. The completeness rules ant-rdf checks in code (DC-11: the cross-reference list of `ant:src/ant_rdf/verify.py`, the anchoring and carrying warnings). A name and version (DC-14). No status, role, signature or waiver on the domain side (DC-13) | `uv run pytest tests/ant/test_domain_entry.py` (check 2 accepts; for each listed element, the declaration holds it); `uv run python docs/contracts/check.py` |
| R-4 | **The alignment covers ant-rdf (mission R-6).** Every class, property and named individual of `ant:ontology/material-semiotics-core.ttl`, and every shape of `ant:ontology/shapes/`, has one row: carried, mapped (and how), or not carried (and why). Every term that occurs in the worked cases' data is carried or mapped | `uv run pytest tests/ant/test_alignment.py`, which reads ant-rdf's term list from the snapshot and the table, and fails on a term with no row or a used term that is not carried; `docs/ant/alignment.md`, read |
| R-5 | **ANT's findings agree with ant-rdf's own checks.** For each worked case, the hard and soft findings of the conformed entry (rule, record, tier), with the tiers mapped as the alignment says, equal the findings of pySHACL run as ant-rdf runs it (`advanced=False`, no inference) over ant-rdf's **unmodified** shapes and the same data, plus ant-rdf's cross-reference check. The only allowed differences are the ones the alignment lists as mapped or not carried, each by name | `uv run pytest tests/ant/test_oracle.py`. It runs pySHACL from byoo's environment on the snapshot (OD2) and never runs anything inside the clone |
| R-6 | **ANT's light process is declared in the process contract.** It is stageless, with unconditional admissibility entries (WP5f's stageless rule). Roles carry their kind (PC-10): a person who confirms and justifies, and a machine that proposes and records (OD6). Every action declares its effect, the record types it writes (all writing actions, as U8 did for SCAT's), its attachments, and whether it supports trial and whether trial is its default (PC-13, PC-32). The ingest action is trial-by-default, and lands only on a person's second act (PC-30) carrying the confirmation as OD5 decides. The tiers are three: the first blocks and cannot be waived, the second can be waived, the third is advisory (PC-28). The waiver rule takes a person's justification and an optional expiry (PC-29). Each permission rule states its enforcement mode (PC-22, OD6). Check 1 accepts the entry | `uv run pytest tests/ant/test_process_entry.py` (check 1 accepts; a structural test that every writing action declares types; each declaration matches `docs/ant/process.md`) |
| R-7 | **The fixture is replaced (WP5f's hand-over).** `tests/mechanics/test_shapes.py` runs its light checks on ANT's entry, with the fixture's script carried over where the entry agrees with it and its changes listed. All 26 checks of the shape test, or their successors, pass. No file under `src/byoo/` changes in that unit | `uv run pytest tests/mechanics/test_shapes.py`; `git show --stat <the unit's commit>`; the changed-test list in `WP6-review.md` |
| R-8 | **The when-and-why attributes are stated (amendment 1), provisionally.** The entry states, as plain data, its answers to amendment 1's four questions: who acts (agents or people), what a decision must carry to be admitted, how deep review goes, and what is signed and by whom. Each answer cites the declaration that makes it true. No assembly refusal is built: that is WP6b's R-13 | `uv run pytest tests/ant/test_attributes.py` (the four keys are present, and each cited declaration exists in `process.py`) |
| R-9 | **Assembly accepts the pairing and refuses broken ANT instances (mission R-3).** ANT's domain with ANT's light process assembles, check 3 runs, and no coupling is declared (CC-1). For each of check 1, check 2 and check 3 there is at least one broken copy of an ANT entry, refused with its named RR. The default set *(default 6)*: an attestation suppliable by the machine role (RR-77); trial-by-default without trial support (RR-23); ant-rdf's waiver class carried into the domain (DC-13); a scope used but not declared (RR-39 or RR-40); a constraint whose tier the process does not declare, and a Tier-1 constraint made waivable (AX-18, AX-19) | `uv run pytest tests/ant/test_assembly.py`, one test per RR, named by it |
| R-10 | **The worked cases run through the step.** For each worked case, its records are read into the trial port and the pairing judges them: the soft findings are reported and no hard finding is introduced. Then a scripted trajectory runs. A dry run (a trial) of an ingest batch applies nothing. Landing by the machine role is refused (`PLAN_WITHOUT_PERSON`). Landing by the person without the confirmation is refused (`DECLARATION_UNMET`). Landing with it succeeds, and the confirmation is in X_P as OD5 decides. A batch with one candidate that breaks a Tier-1 rule is refused whole (`NOT_IN_STATE_SPACE`), and the state and the trajectory stay byte-identical. A Tier-2 finding the case really has (for example an unanchored translation) is waived by the person with a justification, and is then absent from the report and present in the ledger. A waiver of a Tier-1 finding is refused | `uv run pytest tests/ant/test_cases.py`, with the state and trajectory hashed before and after each refusal |
| R-11 | **Observer-relative readings survive (mission R-6).** In koi, an actant shared by the architectural and ethnographic perspectives is one item, with an equal label and description in both (DC-8). Its role readings differ by perspective (network and practice), and both are present after reading and after the trajectory. A seeded drift of a shared actant's label in one perspective is a Tier-1 finding, as in ant-rdf (ADR-0003). The second case's readings hold as recorded in `docs/ant/cases.md` | `uv run pytest tests/ant/test_readings.py` |
| R-12 | **Locality on ANT's rules.** Every rule of ANT's domain states its locality, and each global one states its reason (DC-15). WP5f's equivalence harness, run on the worked cases and on states seeded to break each rule (neighbour seeds for each neighbourhood rule, ACE 10:01), shows region equal to whole. The times are recorded with no target ratio | `uv run pytest tests/domain/test_locality.py` with ANT's parameter, or `tests/ant/test_locality.py`; `docs/ant/cases.md` (counts and times) |
| R-13 | **Vocabulary (mission R-1).** `scripts/check_vocabulary.py` reads ANT's terms from the entry (its record type, field, edge type, role, action, attachment and tier names) instead of `scripts/ant_terms.txt`, and passes. A planted ANT term in a scratch base is caught. The base words that collide with ANT's (for example "scope", which the base and the contracts use for DC-7) are listed with their ruling | `uv run python scripts/check_vocabulary.py`; `uv run pytest tests/test_check_vocabulary.py` |
| R-14 | **Provenance of ANT's data.** Every file taken from ant-rdf names its source path and commit (`d71b34e`) and its digest. CC0 (ontology) and CC-BY-4.0 (case data) notices are kept. A test shows the snapshot equals the commit wherever the clone is present, and skips with a reason where it is absent. The clone's `git status --porcelain` is empty before and after WP6, and no `.venv` appears in it | `uv run pytest tests/ant/test_provenance.py`; the before and after status of the clone, pasted into `WP6-review.md` |
| R-15 | **The blast radius holds**, and needs found outside these goals are raised (mission R-10) | `git diff --name-only <merge>^1 <merge>` per unit, read against the table; the needs list in `WP6-review.md` |

## Unit split

Each unit is its own branch in its own worktree, built by one activity-specific agent, checked by a fresh reviewer who runs the stated checks, and merged into `dev` through the PM's gate with `scripts/check.sh --full` green. Tests are written first against the requirement the unit carries. There is one writer per blast zone. Sizes are rough *(default 10)*.

| Unit | Role | Size | Files (its own set) | Carries | Waits on |
|---|---|---|---|---|---|
| **U0** the snapshot and its provenance | data engineer (Haiku-sized, mechanical) | S | `<entry>/cases/` (OD2), its manifest and notices, `tests/ant/test_provenance.py` | R-14 | OD1, OD2 decided |
| **U1** ANT's domain entry and the alignment | ontology engineer | L | `<entry>/domain/**`, `docs/ant/alignment.md` and its table, `tests/ant/test_domain_entry.py`, `test_alignment.py`, `test_oracle.py`, the DC-14 row | R-3, R-4, R-5 | U0; OD3, OD7 decided |
| **U2** ANT's light process entry | Python developer (process) | M | `<entry>/process.py`, `attributes.py`, `docs/ant/process.md`, `tests/ant/test_process_entry.py`, `test_attributes.py`, the PC-27 row, the light fixture, its parameter in `test_shapes.py`, the light section of `shapes.md` | R-6, R-7, R-8 | OD5, OD6 decided; parallel with U1 (the tier names are fixed by default 5) |
| **U3** the pairing, the readers, the worked cases | test engineer | M | `<entry>/pairing.py`, `cases.py`, `operations.py`, `tests/ant/test_assembly.py`, `test_cases.py`, `test_readings.py`, `docs/ant/cases.md` | R-9, R-10, R-11 | U1, U2 |
| **U4** locality on ANT's rules | test engineer | S | ANT's parameter for the harness (or `tests/ant/test_locality.py`), the localities in `rules.ini` (reviewed with U1's owner), the times in `docs/ant/cases.md` (its own section) | R-12 | U1 and U3's reader |
| **U5** vocabulary | Python developer | S | `scripts/check_vocabulary.py`, `scripts/ant_terms.txt` (deleted), `tests/test_check_vocabulary.py` | R-13 | U1, U2 |
| **U6** records and review | test engineer; a fresh reviewer for the review | S | `work-packages/WP6-review.md`, the `glossary.yaml` block, the needs list | R-1, R-2, R-15, D-8 | all |

Order: U0 first (hours); U1 and U2 in parallel; U3 after both; U4 and U5 after U3 and U2 respectively; U6 last, with the final `--full` gate on the merged tree. That is about 6 agent-days at the rough sizes. An amendment raised under outcome (ii) adds a base unit outside this table, which blocks only the units that need it.

**Blast table, per unit.** U0 and U1 share `<entry>/cases/`, which U0 writes and U1 reads. U3 writes the `## Worked cases` section of `docs/ant/cases.md` and U4 writes the `## Locality` section, and no other file is shared between units. `uv.lock` (OD1 (a)) is changed once, by U0, on the ACE's word.

## Risks

1. **The base lacks something the contracts promise, and ANT is the first to call on it.** The reading has found several already (next section). Mitigation: OD7 settles the first before execution, and the amendment process handles the rest. R-2 makes a silent base edit visible.
2. **Conforming loses a reading.** Flattening subclasses, turning a role class into a value, and dropping multiple typing could each lose what an ethnographer meant. Mitigation: the oracle (R-5), which names every difference, and the readings test (R-11).
3. **No saving from local checks on ANT's graph either.** Every actant takes part in its network and every characterization lies within one, so the network record is a hub, as SCAT's vault was (`docs/mechanics/locality.md`). R-12 records the times and claims no ratio.
4. **Personal data and licences in a public repository.** The koi case names real people as holders of its perspectives, and quotes and summarises their framing. ant-rdf publishes it under CC-BY-4.0, which permits reuse with attribution. Mitigation: the notices of R-14 and OD2's choice. The original upload files (a PDF and a note) are not in ant-rdf and are not copied.
5. **Vocabulary collisions.** ANT's ordinary words ("scope", "practice", "translation", "perspective", "network") and the base's own words. "Scope" is both a base word (DC-7, the records store's "scope root") and an ANT class (`ant:Scope`, a stub act artefact). Mitigation: R-13 lists each collision with its ruling. The default is that `ant:Scope` is not carried *(default 7)*.
6. **WP6b's schema may reshape the attributes.** Mitigation: the attributes are kept to amendment 1's four questions, each citing its declaration (R-8).
7. **Two pySHACL settings.** ant-rdf runs with `advanced=False`, and `byoo.domain.conform` runs with `advanced=True`. Mitigation: the oracle runs ant-rdf's setting on ant-rdf's shapes, and any difference that remains is named.

**The items WP5f routed to WP6b, classified** (`WP5f-review.md`, "Open, and routed to WP6b"):

| Item | WP6 meets it? | What WP6 does |
|---|---|---|
| m1, SCAT's `reopened()` and per-action locks | no: ANT declares no status-bearing type and no lock | nothing |
| A locality for couplings | no, unless a worked case needs a coupling (G4) | raises it if a case does |
| The agentic word list | no | does ANT's analogue (R-13) only |
| A graph without a hub, reach along a rule's predicates, incremental global rules | **yes, as an observation** (Risk 3) | measures and records it; the levers stay with WP6b |
| SCAT's equality at the level of touched paths, and SCAT's runtime on the step | no | nothing |
| An assembly reason refusing a writing action with no declared types | **yes: ANT's entry is the second instance** | declares types for every writing action and tests it on the entry side (R-6), as U8 did; raises that the RR now has two users; does not build it |

## What in ant-rdf does not fit the base's contracts (raised, not hidden)

Found by reading ant-rdf at `d71b34e` against `docs/contracts/` and `src/byoo/` at `0468ff6e`. Each one is a candidate need for the amendment process. None is decided here.

1. **Three DC-10 kinds have no checker in the base.** DC-10 says the base provides checkers for reference cardinality, edge ends and identity equal across scopes. `byoo.domain.registry.CHECKERS` has none of the three (it holds field presence, value in set, reference resolves, identity unique, and the completeness families), and `run` raises `LookupError` unless the pairing supplies one by rule id. ANT needs cardinality (a characterization has exactly one target and one role) and identity across perspectives (ADR-0003). The `conform` route (SHACL) covers both as ant-rdf states them. **OD7.**
2. **Scopes are declared, not run.** Check 2 judges scope declarations (AX-11), but the runner's `Record` and the step's records carry no scope, and no checker reads one. ant-rdf runs today as one flat graph (ADR-0001, decision 5), so WP6 can stay faithful without per-scope judging. Its target (shapes per perspective, cross-frame checks over the union, ADR-0001 decision 2) would need the base. **Raised for WP6b and WP7. Not needed by WP6 *(default 8)*.**
3. **No subtyping, and one type per record.** ant-rdf has subclasses (the four Callon moments under Translation; the three kinds of Durability), and two warning shapes (the bare Mediator and Intermediary patterns) fire only on a resource typed twice. The base's record has one type, and DC-1 has no inheritance. ant-rdf validates direct types only, with no inference (`verify.py`), so flattening is faithful to its checks. The two multiple-typing shapes cannot fire in the conformed form, and are listed as not carried.
4. **The Tier-3 lint judges the ontology, not records.** `ant-shapes-lint.ttl` runs on the TBox (`verify.py`, `_run_lint`). The base's rules judge records in X_D. It is listed as not carried. A check of a domain ontology's own documentation would be a new check-2 reason, so it is raised, not built.
5. **A waiver is a domain class in ant-rdf and a process record in the contracts.** `ant:ConstraintWaiver` and its five properties sit in the core TBox. PC-29 and DC-13 put waivers in X_P. They map to the base's waiver desk and ledger, and the broken instance of R-9 carries the class into the domain to show the refusal.
6. **A role is a class, not a record.** `ant:assignsRole` points at ontology classes (Mediator, Intermediary, Spokesperson, ObligatoryPassagePoint, the PROV pair), and ant-rdf leaves it out of its cross-reference check. It maps to a value set (DC-3).
7. **Agents are not records.** `ant:perspectiveHeldBy` names agent IRIs (`ant/agent/mzargham`, `ant/agent/_unspecified`) that no instance file declares, and ant-rdf does not resolve them. It maps to an identifier text field.
8. **Confirmation and permissions live outside ant-rdf's data.** The confirmation leaves no artefact (`g7-spike.md`), and permissions are harness allow and deny lists (`ant:.claude/settings.json`; G-11). The base can record the first and enforce the second, which is a strengthening of ant-rdf's practice. **OD5, OD6.**
9. **ant-rdf commits candidate by candidate, and keeps going past failures** (`ant:src/ant_rdf/ingest.py`). The base lands all or nothing (PC-31; G-13, AC-8). R-10 shows the stronger rule, and the alignment states the difference.
10. **Shared practices sit outside any case** (`instances/shared/practices.ttl`). They are records in no case scope. A scope dimension with an "all cases" member, or no case value, follows DC-7's "one implicit scope" reading *(default 8)*.

## Definition of good

- A third party can see, entry by entry, that ANT was added as data. The domain and process entries sit beside SCAT's in one form, and `src/byoo/` did not move. An ethnographer's reading of koi from two perspectives survives into the tool intact, and every difference from ant-rdf is named in the alignment rather than discovered later. Every gap ANT found in the base is on record with its outcome, so that WP6b and WP7 start from facts.

## Definition of good enough

- R-1 to R-15 are met, each with its stated check run and its output kept in `WP6-review.md`.
- `git diff <base ref>..HEAD -- src/byoo` is empty, or the base reference moved only by an amendment the ACE recorded under outcome (ii).
- Two worked cases (OD4) run through the step, and both readings tests pass.
- Every needed term is carried or mapped, and every difference the oracle finds is named in the alignment.
- Every need raised has an outcome recorded by the ACE. None is open.
- Every changed root test is listed with its reason, and no SCAT test changed. The ACE has recorded its own run of `scripts/check.sh --full` at the final merge.

## Definition of done

Good enough is met, **no open item remains unresolved**, and the supervisor has accepted the work by the acceptance record above.

## Agent's defaults

The ACE's approval of this list is one item. Each default is marked *(default)* where it appears.

1. **The entry's form is SCAT's**: data the base's loaders read, plus one module handing out a `Pairing` bundle (see "What an entry is"). No new format and no loader of WP6's own.
2. **Names**: the entry directory is `packages/ant-entry/` and its Python package is `ant_entry`, under OD1 (a). The tests live in `tests/ant/` and the documentation in `docs/ant/`.
3. **Process actions**, from ant-rdf's commands and skills: reading (`verify`, `compile`, `query`; always admissible). `ingest` (writes the candidate types; trial support, trial by default; the confirmation). `upload` (registers an inscription with its digest). Creating and editing a record of each kind (the machine may do it; in ant-rdf these "run freely"). Removing a record (person only; ant-rdf says "ask first"). Waiving (a person's justification, verbatim). Engineering may merge or split these where the step's tests show it.
4. **ant-rdf's implied states (section 7) are not stored as statuses.** ANT declares no status-bearing type (`assembly-checks.md` worked example). "Proposed" and "reviewed" are a trial, "confirmed" is the person's second act, "committed" is a landing, and "returned for revision" is a trial not landed. For findings, "surfaced" is a finding, "waived" is a waiver, and "lapsed" is a waiver's expiry. `docs/ant/process.md` holds this table.
5. **Tier names are ANT's own** (`tier-1`, `tier-2`, `tier-3`), mapped from SHACL Violation, Warning and Info. tier-1 blocks and cannot be waived. tier-2 can be waived. tier-3 is advisory.
6. **The broken-instance set** is as listed in R-9. Engineering may add more, and may not remove any.
7. **What is not carried**: `ant:Scope`, `ant:Analysis` and `ant:AnalysisReport` (act artefacts that are stubs in ant-rdf's CLI); the PROV alignment module (`ant-prov-align.ttl`, optional and unused by the cases); the Tier-3 lint; the two multiple-typing shapes; ant-rdf's waiver class as a domain term. Every other class of the core vocabulary is carried where it fits, used or not.
8. **Single-graph practice** (ADR-0001, decision 5): perspective and case are declared scope dimensions, the actant is shareable with label and description as identity, and judging is over the whole state. Shared practices take no case value.
9. **Merge order with WP6b**: where both touch `scripts/check_vocabulary.py`, WP6 merges first.
10. **Sizes** are rough guides for the PM. The line numbers and commits cited here are rechecked when each unit starts.
11. **The oracle's reference** is pySHACL 0.40.2 from byoo's lock, with ant-rdf's settings, over ant-rdf's unmodified shapes. ant-rdf's own environment is never installed or run.

## Open decisions (for the ACE; problem-level only)

Each has plain options. The agent's recommendation is marked so the ACE can see it, and the ACE decides.

- **OD1. Where does the entry live, physically, before WP6b's trade study?** (a) A workspace package `packages/ant-entry/`, beside SCAT's: importable like `scat_tools`, with one new workspace member in `uv.lock` and no third-party package (*recommended*: one form for both entries, and the lock change is the ACE's to make). (b) A plain directory (for example `entries/ant/`) loaded by path, as `lab_pairing.py` loads its process: no lock change, but a second form for WP6b to absorb. (c) Fixtures under `tests/`, which makes ANT look like a test pairing rather than a registry entry.
- **OD2. How is ANT's data brought in?** (a) A snapshot of the needed ant-rdf files at `d71b34e`, copied into the entry with a digest manifest and the CC0 and CC-BY-4.0 notices, and checked against the clone where present (R-14) (*recommended*: the tests run in CI and on any checkout, and the source stays read only). (b) Read from the local clone at test time: no copy, but the tests depend on a path outside the repository, and CI cannot run them. (c) The cases rewritten by hand in the entry's form: no licence question, but the oracle and the fidelity claim are lost.
- **OD3. What does "conformed" mean for ant-rdf's terms?** (a) Carried terms keep ant-rdf's IRIs, with the base's meta-vocabulary declared beside them. ant-rdf's shapes are copied with only their `conform:rule` ids added and the not-carried shapes removed. The alignment is identity for carried terms and lists every change (*recommended*: fidelity can be read off the IRIs, and mission G4 allows re-implementation but does not ask for it). (b) A new namespace for ANT in byoo, with an alignment of `skos:exactMatch` rows: more freedom, and every term needs a mapping. (c) Import the whole ontology as it is, waiver class, lint and PROV module included. This breaks DC-13 and check 2 refuses it.
- **OD4. How many worked cases, and which?** (a) koi (two authored perspectives and a stub) and hotel-keys, which adds programs of action and their opposition, which koi lacks (*recommended*: the second case exercises an edge type and a connectivity warning that koi does not). (b) koi and scallops, Callon's founding case, which adds nothing structurally new to koi. (c) All four committed cases. The data are small (about 800 lines of Turtle for the four), so this means more evidence at more review cost.
- **OD5. What does the light process attest, and is it recorded?** (a) The ethnographer's confirmation of an ingest batch is an attestation (a signature, PC-26). It lands in X_P and may name the domain's version (PC-27, DC-14). This is a strengthening of ant-rdf, where the confirmation leaves no artefact (*recommended*: the mission's state space holds signatures, and the light process differs from the heavy one by how much it signs, not by signing nothing). (b) The confirmation is required for the second act but does not land, which matches ant-rdf exactly. (c) No attachment: the person's second act alone (PC-30) is the confirmation. A waiver's justification is a person-only attachment that lands under every option.
- **OD6. Who decides, and does the base enforce it?** (a) Two roles: the ethnographer (person: confirms batches, justifies waivers, removes records) and an assistant (machine: dry runs, creates and edits records, reads). The harness's allow and deny lists become permission rules *enforced by the base* (PC-22) (*recommended*: moving policy into the process ontology is the mission's purpose). (b) The same roles, with rules declared *claimed*: recorded, not enforced, and the harness stays the enforcer, as in ant-rdf today. (c) Person-only: no machine role. Simpler, but it drops the practice ant-rdf documents.
- **OD7. How are ANT's rules run, given that the base lacks three DC-10 checkers?** (a) Through the `conform` route (SHACL), as SCAT's rules have run since WP5e. ANT's own shapes state cardinality and cross-perspective identity, the runner's gap is not met, and it is recorded as a need for WP6b or WP7 (*recommended*: no base change, and ANT's native form). (b) ANT supplies its own checkers by rule id, which `run` allows: no base change, but a pairing doing what DC-10 says the base does. (c) A base unit adds the three checkers before U1, under its own scope (outcome (ii)). This is truest to DC-10, and it is a base change, so it sits outside WP6 and moves R-2's base reference.
- **Agent's defaults**, as one item.
