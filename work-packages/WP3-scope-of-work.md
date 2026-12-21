# WP3 — Scope of work: the contracts, at the logical level (D-2, and the logical part of D-7)

| | |
|---|---|
| **Status** | DRAFT. Approved only by the recorded act below. Nothing in this package is executed before then. |
| **Supervisor (accountable)** | mzargham |
| **Repository** | `DynamicalSystemsGroup/byoo`; this document at `work-packages/WP3-scope-of-work.md` on `dev` |
| **Approval record** | Verbal, quoted verbatim with the time in `work-packages/WP3-decisions.md` (OD-7). Under the mandate in `work-packages/driver-log.md` the ACE holds this gate. |
| **Acceptance record** | Verbal, quoted verbatim with the time in `work-packages/WP3-decisions.md` (OD-7). The ACE holds this gate, on its own independent verification; the supervisor sees the result in the milestone M2 PR and accepts it by merging to `main`. |
| **Precondition** | D-1 is accepted (`docs/d1-commonality-variability.md`, WP1). ant-rdf at `d71b34e` is available read-only at `/Users/z/Documents/GitHub/byoo-refs/ant-rdf` (WP0). WP2 (the trade studies) runs in parallel; this package waits for nothing it decides (R-12). |

**Numbering.** The goals, deliverables and requirements below (G1, D-1, R-1, ...) are local to WP3. Items of `MISSION.md` are cited as "mission G2", "mission R-3" and so on. Inputs are the numbered rows of section 11 of the D-1 record ("input 4"); `G-n`, `AC-n`, `TS-n` and the row ids (`X-`, `P-`, `K-`, `O-`, `T-`, `C-`) are D-1's.

## Purpose

Mission G2 and D-2 ask for the two contracts: what a process ontology and a domain ontology must each supply to equip the base, and the checks that decide, at assembly, whether a pairing is acceptable. The chief engineer's guidance (`notes/architecture-practice.md`) fixes the level: the work is functional, with logical architecture in its service, and the implementation is left free. So this package states, in prose and tables, **what each contract must supply and what the assembly checks must reject, and why**, with no format, library or storage choice. The outcome intended is that WP5 can build the base against these documents, that a test pairing and a deliberately broken instance can be written from them (WP5), and that the logical part of the architecture note (mission D-7) exists before the code.

The contracts are designed for **both pairings now** (mission R-5; `breakdown.md`): the base may not be changed to fit ANT later, so the generality ANT needs (n-ary records, non-layered edges, scopes, tiered severity, waivers, completeness as data; D-1 G-1 to G-5, G-8, G-10) is in the contracts even though SCAT does not exercise it. SCAT's own needs (ordered statuses, the coupling `requiredFrom`, the done guard and locks) are in the same documents, and nothing is added beyond what one of the two needs (mission non-goal: generality beyond the two pairings).

## Goals

<!-- Feasible set: what must be achieved. -->

- **G1. The process contract.** What a process ontology must supply, at the logical level: the process-state factor X_P (stage, record statuses, signatures), ordered status sets, transitions with detect and person predicates and deciders, the admissibility table, guards, permissions as data, tiers and waivers, plan mode and atomic apply. *(Serves mission G2; D-1 inputs 1, 3, 4, 6, 9, 10, 11, 13.)*
- **G2. The domain contract.** What a domain ontology must supply, at the logical level: types and fields, records carrying several typed references, heterogeneous edge types, scopes, constraints with tiers, and completeness rules as data. *(Serves mission G2; inputs 12, 13, 17.)*
- **G3. The coupling-constraint form.** How a pairing declares a law binding X_D to X_P: absent by default, and expressive enough for SCAT's `requiredFrom` and the other SCAT cross terms D-1 section 4.2 finds that are couplings. *(Serves mission G2, R-11; input 1.)*
- **G4. The assembly checks.** The three checks (well-formed process ontology, well-formed domain ontology, compatible pair), each with its stated rejection reasons and at least one named broken instance it must reject. *(Serves mission G2, R-3.)*
- **G5. The G-7 spike.** A recorded finding on whether the ANT process ontology records a confirmation, from ant-rdf read-only, with what it implies for the contracts. *(Serves mission G2, G4; input 20.)*
- **G6. The logical part of D-7.** The architecture note's logical sections: the factors of the state space, the base's mechanism at the level of logic, the two contracts, assembly, the trajectory, the coupling constraints and the interfaces between them; none of it naming a physical choice. *(Serves mission G5, D-7.)*
- **G7. Traceable and testable.** Every listed input, gap and amendment candidate is answered or deferred by name; each contract element is tied to the D-1 code seams that WP5 will carve; the requirements the contracts impose on the base are checkable by tests WP5 will write. *(Serves mission R-3, R-8, R-9.)*

## Non-goals

<!-- Feasible set: the boundary. Keeps the package small. -->

- Any code of the base, or any code other than the small checking scripts of D-8.
- Any format, library, storage or conformance-engine choice, and any serialization. Those are WP2's (mission R-12, D-6). Where the logical level needs a property of one, the contracts state the property as a criterion for WP2 and do not state a choice (R-12).
- ANT's ontology itself, and the lighter ANT process ontology (WP6, mission D-5). The spike (G5) is a finding about ant-rdf's practice and what the contract must allow; it designs no ontology.
- SCAT's ontologies as instances (WP5).
- Writing the broken instances and the tests (WP5). WP3 specifies them by name and by the reason each must be rejected.
- The whole of D-7: the description of the pairings and the trace of each element to code and instance data (mission R-8) belong to WP7. WP3 writes the logical sections and the seam ties of its own elements.
- Any change to `MISSION.md`, `glossary.yaml`, `AGENTS.md`. A need found is raised as an amendment candidate under mission R-10, in the package's review, and nothing is built on it.
- The amendment candidates that would widen the mission beyond the two pairings or are directions (AC-5 and AC-10: deferred in table A of D-7 below).
- Nested process machines (G-6, not needed by either pairing).

## Deliverables

| ID | Deliverable | Serves |
|---|---|---|
| D-1 | **The process contract** at `docs/contracts/process-contract.md` *(default path)*: the elements `PC-n`, each with what it supplies, why, which pairing needs it, and its D-1 seams | G1, G7 |
| D-2 | **The domain contract** at `docs/contracts/domain-contract.md` *(default path)*: the elements `DC-n`, same shape | G2, G7 |
| D-3 | **The coupling-constraint form** at `docs/contracts/coupling-constraints.md` *(default path)*: the elements `CC-n`; the default (absent); the mapping of every cross term of D-1 section 4.2 to its home; the worked example for SCAT's `requiredFrom` | G3, G7 |
| D-4 | **The assembly checks** at `docs/contracts/assembly-checks.md` *(default path)*: the checks `AX-n` with their rejection reasons `RR-n`, and a table of named broken instances `BI-n`, each tied to the reason it must trigger. Also what is decidable at assembly and what is the base's per-action check (the dynamic half of closure) | G4, G7 |
| D-5 | **The G-7 spike outcome** at `docs/contracts/g7-spike.md` *(default path)*: question, method, evidence cited as `ant:<path>:<lines>` at `d71b34e`, finding, the implication for the contracts, and the routing | G5 |
| D-6 | **The logical sections of D-7** at `docs/architecture/logical.md` *(default path)*; WP7 completes D-7 from it | G6 |
| D-7 | **The traceability tables** at `docs/contracts/traceability.md` *(default path)*: table A (every listed input, gap and amendment candidate to a named section or an explicit deferral with reason and owner); table B (every `PC-`, `DC-`, `CC-`, `AX-` element to its D-1 seam ids); both parsed by D-8 | G7 |
| D-8 | **The checking script** at `docs/contracts/check.py` *(default path)*, run with `uv run`; stdlib only; nothing added to `pyproject.toml`. Checks the scriptable parts of R-4, R-5, R-8, R-9, R-10, R-13 and R-14 (R-17) | G7 |
| D-9 | **WP3 records:** `work-packages/WP3-decisions.md` (verbatim approvals) and `work-packages/WP3-review.md` (the acceptance review) | all |

## Requirements

Inputs below are those of D-1 section 11. The contracts' elements (`PC-n`, `DC-n`, `CC-n`, `AX-n`) are the units of inspection.

| ID | Requirement | Checked by |
|---|---|---|
| R-1 | **Process contract.** `process-contract.md` states, as elements, what a process ontology must supply: (a) the stage set and the transitions, each a tuple (from, to, trigger, predicate kind in {detect, person}, decider role, direction), with the rule that only listed transitions exist and that a detect predicate advises and never moves state (input 3; K1, K2); (b) the process-state factor X_P: its parts (stage, record statuses, signatures), and that a pairing declares which fields of a record are X_P, a field's name being no evidence (input 6, AC-9, G-9); (c) the ordered status set, the initial status and the status-bearing record types, with the order available to constraints (inputs 1, 6); (d) the admissibility table, action by status by stage, with a declared exemption (input 4); (e) the guard hook, and what a guard predicate may ask of the domain side, including evaluation under a hypothetical status (inputs 3, 5); (f) the reader functions a detect predicate needs from the pairing (input 10); (g) roles and permissions as data, the decider's enforcement or its stated absence, and an optional recorded signature (input 9, AC-7, G-11); (h) tiers, tier-to-waivability and the waiver as a process record (input 13, AC-6, G-4, G-10); (i) plan mode and atomic apply as action semantics (input 11, AC-8, G-12, G-13). Each element names what it supplies, the pairing that needs it (`SCAT`, `ANT`, `both`) and its D-1 seams | Inspection against the list; script: every `PC-` element has a non-empty needed-by cell and at least one D-1 seam id (R-9) |
| R-2 | **Domain contract.** `domain-contract.md` states, as elements, what a domain ontology must supply: types and fields; typed references and a record carrying several of them, resolved and checked by the base (input 12, AC-1, G-1); edge types declared without a built-in chain of layers (AC-2, G-2); scopes (case, perspective) as a dimension of X_D, with per-scope checks and a cross-scope identity rule (AC-3, G-3, G-8); constraints with a kind, a severity tier and a stated hard/soft sense (input 13, AC-6, G-10); completeness rules as data, namely reference resolution, connectivity and coverage, in place of per-pairing code (input 17, G-5); templates and guidance as domain content, with role voice kept in the process ontology (input 15 as a boundary, not as a deliverable). The contract states that the domain supplies no process-state declaration and no policy | Inspection against the list; script as R-1 for `DC-` elements |
| R-3 | **Coupling form.** `coupling-constraints.md` states: (a) the default, that none is declared and the factors are checked independently (mission R-11); (b) the form of a declaration: what it names in X_D, what it names in X_P, and the law that binds them, in terms of the ordered status set; (c) what the base does with a declaration (checks it with its generic mechanism) and with none; (d) that every cross term of D-1 section 4.2 (rows 1 to 10 and 9a) has a stated home, one of: a coupling constraint, a process-contract element (guard, admissibility entry), process-internal, a report; (e) that a waiver is a soft-constraint report filter and not a coupling, following the ACE's reading of AC-4 (`WP1-decisions.md`, `driver-log.md`), and the reason, so that mission R-11 needs no amendment; (f) that the mission delivers the coupling SCAT needs and no more. If the reading of AC-4 cannot be held, the need is raised as an amendment candidate (mission R-10) and not built | Inspection: each of the eleven cross terms has a home; (e) and (f) present; script: the section 4.2 rows are listed in the mapping table |
| R-4 | **Assembly checks.** `assembly-checks.md` states three checks, each with its rejection reasons as stable codes `RR-n` and the message form (what was found, where, what is required): (1) a well-formed process ontology (for example: a transition names an undeclared stage or role; the status set has no initial status or no order; a person predicate has no human decider; an admissibility entry names an undeclared action or status; a waivable tier has no waiver rule; a stage unreachable by any listed transition); (2) a well-formed domain ontology (for example: a reference to an undeclared type; an unknown constraint kind; a constraint with no tier; a scope used and not declared; a completeness rule naming an undeclared type; a domain declaration of process state); (3) a compatible pair, meaning closure holds (mission Purpose; glossary "closure"): every status-bearing type of the process exists in the domain; every coupling constraint names elements that exist on both sides and a status in the set; every guard predicate names a domain check that exists; every admissible action maps a state in X to a state in X or is refused, where the part decidable from the declarations is checked at assembly and the rest is stated as the base's per-action check. The examples are the set to be completed in the document, not a ceiling | Inspection: three checks, codes unique, each message form complete; script: codes unique and every code referenced by a broken instance |
| R-5 | **Broken instances.** Each rejection reason has at least one named broken instance `BI-n`, with a one-paragraph description in words (no file, no format) of the instance and the reason it must trigger, and each of the three checks has at least one. The set includes: a process ontology with a transition into an undeclared stage; a status set with no order; a person predicate with a machine decider; a domain ontology with a dangling type reference; a constraint with no tier; a pair whose coupling constraint names a status not in the set; a pair with a status-bearing type the domain lacks; a waiver declared for the top tier. WP5 writes them as tests (mission R-3) | Script: every `RR-` code has at least one `BI-` row; every `AX-` has at least one; inspection that each description is concrete |
| R-6 | **Both pairings expressible.** Two worked examples on paper, each in its own section headed "Worked example", written against the contracts using their elements by id: (a) SCAT's `requiredFrom`: the field `description` required only from status `done`, with the other five fields required from `stub` (the degenerate case), under the ordered set stub, draft, done (D-1 section 4.1; `X-1` to `X-12`, `T-050`); (b) one ANT practice item, tiered severity with a waiver: a Tier-1 finding that cannot be waived, a Tier-2 finding that can, a waiver with a justification and an expiry, refused for Tier-1 (D-1 section 7; G-4, G-10). Each example shows which element carries each part of it and finds no part left over. A part left over is a gap in the contract and is fixed in it, or raised as an amendment candidate | Inspection: each part of the two examples maps to an element id; none is unmapped |
| R-7 | **Test pairing in view.** The contracts also state, for mission R-2 and R-11, what a test pairing must be able to show: a pairing with a different permission rule behaves accordingly, and a pairing with no coupling is checked as two independent factors. The statement is a paragraph in D-3 and D-4 and leaves the tests to WP5 | Inspection |
| R-8 | **Traceability of the inputs.** Table A of `traceability.md` has a row for each of inputs 1, 3, 4, 6, 9, 10, 11, 12, 13, 17 and 20; for each of `G-1` to `G-14`; for each of `AC-1` to `AC-10`. Each row has `Answered by` (a path and heading that exist) or `deferred` with a reason and an owner. Every gap and amendment candidate cited by the eleven inputs (read from D-1 section 11, not hand-typed) is among the rows. Input 5 is shown as answered with input 3; AC-4 as answered by R-3(e) | Script `check.py`: parses D-1 section 11 and table A; fails on a missing row, a missing path or heading, a deferral with no reason or owner |
| R-9 | **Seams.** Table B of `traceability.md` ties every `PC-`, `DC-`, `CC-` and `AX-` element to at least one D-1 row id (`C-`, `K-`, `O-`, `T-`, `X-`, `P-`) or gap id, in preparation for mission R-8 | Script: every element listed in the contracts appears in table B; every id resolves in `docs/d1-classification.csv`, `docs/d1-coupling-policy.csv` or `docs/d1-gaps.csv`; an element with no SCAT code seam (an ANT-only element) is tied to a gap id and marked `no code seam yet` |
| R-10 | **No physical choice.** No document of this package names a format, a library, a storage engine or a conformance engine. The grep list (in `check.py`, one place) holds the tool and format names the studies of WP2 choose between (the TS-1 to TS-4 alternatives), plus the common library and format names | Script: grep the deliverables other than D-5; D-5 may cite ant-rdf file names and SHACL or Turtle as evidence of ant-rdf's practice and nowhere else; a hit fails |
| R-11 | **Glossary senses.** The documents use the terms of `glossary.yaml` (base, domain ontology, process ontology, contract, pairing, assembly, closure, coupling constraint, concrete tool, model instance, state space, admissible action, mechanism, policy, trajectory) in their senses. "Hard constraint" and "soft constraint" are used as the glossary's state-space entry does: hard bounds X, soft flags states inside it. A term the documents need that the glossary lacks (telling, scope, waiver, review artefact, cross term: D-1 section 10) is listed in a section "Proposed glossary additions" of `docs/contracts/traceability.md`, and `glossary.yaml` is unchanged | Inspection against `glossary.yaml`; `git diff` of `glossary.yaml` across WP3 is empty |
| R-12 | **Binds nothing WP2 decides.** (a) Every physical-level property the logical level leans on is stated as a criterion in a section "What the logical level asks of the physical level" of `docs/architecture/logical.md`, as a requirement a study can score (for example: the constraint form of R-3 is expressible, X_P is independent of X_D, a write is attributable) and not as a choice. (b) No sentence of the contracts becomes false under any of TS-1 to TS-4's alternatives. (c) The package writes no file under WP2's paths and reads none of WP2's drafts | Inspection of the section and of the contracts against each TS alternative in D-1 section 9.2; blast radius (`git diff --stat` of the delivery lists only the paths below) |
| R-13 | **G-7 spike.** `g7-spike.md` records: the question (does ant-rdf's practice, and so the ANT process ontology to be written, record a confirmation of a batch as an artefact, and if so does it name the shapes version it was judged against); the method (a search of the whole checkout at `d71b34e` for any record, field or file written at or after confirmation, and a read of the ingest path, the command line, the skills, the permission list and the ontology files, each cited `ant:<path>:<lines>`); the finding, one of: no confirmation record exists; a record exists without a version; a record exists with a version; the contradiction of any D-1 statement (section 7, G-7) if found; what it implies for `PC-` (an optional signature element, and an optional reference from a signature to the guidance version it was made under, stated as allowed and not required); and the routing (G-7 verdict updated for the breakdown; an amendment candidate if the base needs more; the open point passed to WP6). The checkout is read, never written | Inspection of each cite (resolves at `d71b34e`; `git -C <checkout> show d71b34e:<path>`); `git -C <checkout> status` unchanged; script: the cites parse and the finding is one of the stated forms |
| R-14 | **Logical sections of D-7.** `logical.md` has sections for: the state space and its two factors; the base's mechanism (the check, apply, check-again step and the trajectory), with no policy; the process contract and the domain contract in summary, each pointing to its document; assembly and closure; the coupling constraints; the interfaces between the base, the two ontologies and the physical level; and "What the logical level asks of the physical level" (R-12). It gives each element its seam ties by pointing to table B. It describes no pairing in full (WP7) | Inspection against the list; script: the section headings are present |
| R-15 | **Mission R-1 and R-2 in view.** No contract element states a SCAT or ANT stage, status, role or type name, except inside a section headed "Worked example" (R-6) and in table cells that cite D-1 rows. Every permission, attestation or decider rule appears in the contracts as declared by the process ontology and enforced by the base's generic mechanism, never by the base | Grep of the four contract documents for the terms of D-1's classification (stages, statuses, roles, node types) outside the allowed sections; inspection |
| R-16 | **Amendments raised, not built.** `MISSION.md` is unchanged. Any need found beyond the goals (for example if the base needs a fourth contract element mission G2 does not name) is written as a candidate (id, need, evidence, mission item touched) in `WP3-review.md` | `git diff` of `MISSION.md` across WP3 is empty; inspection |
| R-17 | **The script runs.** `check.py` runs from a clean checkout with `uv run docs/contracts/check.py`, exits non-zero on any failure of R-4, R-5, R-8, R-9, R-10, R-13 (cites and forms) and R-14 (headings), prints one line per check, uses the standard library only, and adds nothing to `pyproject.toml` or `uv.lock` | Run it; `git diff` of `pyproject.toml` and `uv.lock` is empty |

## Definition of good

<!-- Objective: the direction to push in. Aspirational. -->

- WP5 can write the base's interfaces, the two test pairings and the broken instances from these documents alone, without reopening D-1 or asking what a contract element means. A reader who knows neither SCAT nor ANT can see why each element is there and which pairing needs it. The contracts are as small as the two pairings allow: nothing is in them that neither pairing needs, and nothing either pairing needs is left to be added to the base later. The worked examples read as ordinary use of the contract, not as special cases.

## Definition of good enough

<!-- Stopping criterion: when met, stop and present for review. Concrete and checkable. -->

- R-1 to R-17 met, with `check.py` run and its output kept in `WP3-review.md`.
- D-1 to D-9 delivered at their paths, each traced to a goal.
- Table A has no unanswered row; every deferral has a reason and an owner.
- Each of the three assembly checks has at least one broken instance, and each rejection reason has one.
- Both worked examples map to elements with no part left over.
- The spike has a finding of one of the stated forms, with its implication and routing.
- No open item remains in `WP3-decisions.md`.

## Definition of done

<!-- Outer loop: closed only by the supervisor's recorded acceptance. -->

Good enough is met, **no open item remains unresolved**, and the supervisor has accepted the work by the acceptance record above.

## Blast radius

WP3 owns, and changes only:

- `docs/contracts/` (the five documents `process-contract.md`, `domain-contract.md`, `coupling-constraints.md`, `assembly-checks.md`, `g7-spike.md`, plus `traceability.md` and `check.py`)
- `docs/architecture/logical.md`
- `work-packages/WP3-decisions.md`, `work-packages/WP3-review.md`
- its row in `work-packages/INDEX.md`, when it lands

It does not touch `MISSION.md`, `AGENTS.md`, `ORG.md`, `glossary.yaml` (proposed additions go in `traceability.md`), `pyproject.toml` or `uv.lock`, any `src/` or test code, `docs/d1-*` (read only), WP2's files and paths, WP4's import path, `work-packages/references.md`, `notes/`, the ant-rdf and scat-tools checkouts (read only; no write, no worktree), or `work-packages/board.md` (the PM's).

## How WP3 binds nothing WP2 decides

WP2 chooses the conformance engine, the canonical store with the place of process state, and the serialization (TS-1 to TS-4). WP3 runs in parallel with it and the two share no file. Four things keep them apart. The contracts are written in terms of declarations and checks (what a constraint must be able to say, what a refusal must report), not of any engine's vocabulary, and R-10 enforces that mechanically. Where the logical level needs something of the physical level it says so as a scorable criterion (R-12), which WP2's studies may take as input but are not obliged to adopt; if a study finds a criterion unmeetable, the criterion is revisited by a recorded call, and the logical sentence changes, not the study. The contracts say that X_P is a factor of its own and independent of X_D (mission R-11) and say nothing of where it lives, so TS-4 stays open. The assembly checks are specified by their reasons and broken instances in words, so the test forms and the rule forms are free. If WP2 reports first, WP3 reads its decision records only to check R-12(b); it does not take a choice from them.

## Agent's defaults

<!-- Details the supervisor didn't state and that don't change whether the work does what they intend. Each is marked *(default)* where it appears. The supervisor approves or changes this list as one decision. -->

- **Paths and file names** as in the deliverables: `docs/contracts/{process-contract,domain-contract,coupling-constraints,assembly-checks,g7-spike,traceability}.md`, `docs/contracts/check.py`, `docs/architecture/logical.md` (D-1 to D-8).
- **Element ids**: `PC-n`, `DC-n`, `CC-n` for contract elements, `AX-n` for assembly checks, `RR-n` for rejection reasons, `BI-n` for broken instances, local to the documents and stable once written, so WP5 and WP7 can cite them (D-1 to D-4, R-4, R-5, R-9).
- **Element shape**: id, what it supplies, why (the D-1 row, gap or input), needed by (`SCAT`, `ANT`, `both`), seams (D-1 ids) (R-1, R-2).
- **Deferrals recorded in table A** (R-8): AC-5 (the "asserted by records" seam) to WP5's scope, owner the ACE, because D-1 input 14 asks for it to be tested against both pairings before it is a contract element, and the contracts supply records with several references and a derived aggregate only through the coupling form; AC-10 (change to the domain ontology as a governed action) to `notes/directions/`, as the breakdown has it, owner the ACE; G-6 (nesting) deferred, not needed by either pairing; G-14 (external material with content-hash provenance) deferred to WP6, as domain content with no base need (D-1 section 6.1); G-9 and AC-9 answered by R-1(b). If the author finds a contract element that AC-5 requires, it is raised as an amendment candidate, not added.
- **Closure at assembly** (R-4): the part of closure decidable from the declarations is checked at assembly, and the part that depends on the model's content is the base's check on each action; the document says which is which, and where a reasonable reading disagrees, it says so.
- **Cross-term homes** (R-3): the author assigns each of the eleven cross terms of D-1 section 4.2 to a home from the stated four. The expected assignment, to be confirmed in D-3, is: rows 1, 2, 3 and 9a coupling constraints; row 4 a coupling constraint with a hypothetical-status evaluation (R-1(e)); rows 5 and 6 process-contract elements (guard, admissibility entry); rows 7 and 8 process-internal; row 9 a process-contract declaration (R-1(b), (c)); row 10 not cross terms.
- **The spike** (R-13) is read as a question about ant-rdf's practice at `d71b34e`, which is all that exists, and about what the contract must permit so the ANT process ontology (WP6) may record one. It does not decide whether the ANT process ontology will record one: that is WP6's design call, using the finding.
- **Grep list** for R-10: names the alternatives in D-1 section 9.2 and common neighbours (for example rdflib, pySHACL, pydantic, SQLite, a triple store, the file formats Turtle, JSON, YAML, TOML, CSV, Markdown, and SHACL as an engine), kept in one place in `check.py`. Prose about a pairing's source (D-5) is exempt, as R-10 says.
- **Check script**: Python, stdlib only, one file; table A and B are Markdown tables parsed by column header; paths in `Answered by` are `path#heading` (R-8, R-9, R-17).
- **Units** (estimate; the PM splits and orders, the sizes are a guide):
  1. U1 process contract (D-1): 1 unit, medium.
  2. U2 domain contract (D-2): 1 unit, medium. Disjoint from U1; run in parallel.
  3. U3 coupling form (D-3), with the cross-term map and the SCAT worked example: 1 unit, medium. After U1 and U2 drafts (it cites their elements).
  4. U4 assembly checks and broken instances (D-4), with the ANT worked example (R-6b): 1 unit, medium. After U1 to U3.
  5. U5 the G-7 spike (D-5): 1 unit, small. Independent of the rest; may start first.
  6. U6 the logical part of D-7 (D-6): 1 unit, small to medium. After U1 to U4.
  7. U7 integrator: table A and B, the script, the glossary additions list, the consistency pass, the review draft (D-7, D-8, D-9): 1 unit, medium. Last.

  About seven units, three of them small. Files are disjoint per unit; U7 alone edits `traceability.md` and `check.py`.
- **Review**: a fresh-context reviewer runs `check.py` and then reads each document against its requirement, as the PM's merge gate requires. The test-first rule does not apply to documents; it applies to the script, whose failing run on a deliberately defective table is shown before it passes.
- **Scope of the "logical part"**: the sections listed in R-14. The remaining sections of D-7 (the pairings, the trace to code and instance data, the cold-read test) are WP7's.

## Open decisions (for the supervisor)

<!-- Problem-level items only, resolved through the decision loop (`~/.claude/skills/CLAUDE.md`) before the scope gate. When empty, write: "None. Every item was resolved through the decision loop." -->

None. Every item was resolved through the decision loop, except the Agent's defaults list, which goes to the ACE for approval as one item.
