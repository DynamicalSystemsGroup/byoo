# WP5f — Scope of work: process mechanics in the base: action declarations, signatures, plan mode, atomic apply, and local checks

| | |
|---|---|
| **Status** | APPROVED by the ACE under the mandate (`WP5f-decisions.md`), with OD1 (a), OD2 (a), OD3 (b), OD4 (a), OD5 (a), OD6 (a) and the defaults. |
| **Supervisor (accountable)** | mzargham |
| **Repository** | `DynamicalSystemsGroup/byoo`; this document at `work-packages/WP5f-scope-of-work.md` |
| **Approval record** | Verbal, quoted verbatim with the time in `work-packages/WP5f-decisions.md`. Under the mandate in `work-packages/driver-log.md` the ACE holds this gate. An amendment to `MISSION.md` is not the ACE's to make: it goes to the chief engineer under mission R-10. Contract changes inside the mission's goals are the ACE's (precedent: WP3 C-10); OD6 was decided so (`WP5f-decisions.md`). |
| **Acceptance record** | Verbal, quoted verbatim with the time in `work-packages/WP5f-decisions.md`. The ACE holds this gate on its own verification (a fresh-context review in `work-packages/WP5f-review.md`); the supervisor accepts by merging the M3 milestone PR. |
| **Precondition** | WP5a to WP5e accepted (`WP5c-decisions.md` 07:20 carries PC-26, PC-27, PC-30, PC-31, RR-23, CC-7(c) and m1 forward to this package); the M2 tidiness pass merged (`df544396`); mission amendment 1 approved (21 Dec 08:30), whose default 4 puts WP5f first in M3 "because the agentic and heavy processes both need signatures". The chief engineer's direction of 21 Dec 08:43 ("local checks over global", `MISSION-decisions.md`) is an input here and to WP6b. `baselines/scat-tools.md` as it stands on `dev` (5757 passed, 26 skipped, 5783) is the count to hold. |

**Numbering.** Goals, deliverables and requirements below (G1, D-1, R-1, ...) are local to WP5f. Items of `MISSION.md` are cited as "mission R-1"; `PC-n`, `DC-n`, `CC-n`, `AX-n`, `RR-n`, `BI-n` are elements of `docs/contracts/`; `MX-n`, `IF-n`, `PH-n` are elements of `docs/architecture/logical.md`. "The three process shapes" are the agentic, heavy-human and light processes of mission amendment 1, as plain data (G2). Words are used in the senses of `glossary.yaml`; the new terms this package proposes are listed in "Terms" and justified there.

## Purpose

The base decides but does not yet act. WP5a built the engines that refuse (admissibility, permissions, the stage engine, the status gate) and WP5c the coupling evaluator and assembly, but the step of the mission's Purpose ("checks that the action is admissible, applies it, checks that the result is in the state space, and keeps the trajectory"; MX-1 to MX-5, MX-9) is not in `src/byoo/`: every pairing applies its own changes (SCAT's merge and rename each write a trial copy of the vault, judge it and write back with a hand-rolled undo, `ops/merge.py` `_try_out` and `_write`; SCAT's stage move is signed with a `set_by` name in its MCP server). The contracts name what is missing: what an action declares (PC-13), the signature (PC-26, PC-27), plan mode (PC-30) with its assembly reason RR-23, atomic apply (PC-31), and the judging of couplings on the trial copy (CC-7(c)).

Mission amendment 1 adds why it must be done now and generically. Three process ontologies must be registry entries added with no change to the base's code (mission R-5): **agentic** ("its weight is on how each decision is justified and logged"), **heavy human** (SCAT's: stages, statuses, permissions, sign-offs) and **light** (ANT's: dry run, review, the ethnographer's confirmation, commit). So what an action declares must be able to require a justification and a log entry (agentic), a person's signature on a move (heavy), and a reviewable dry run before a confirmation (light), with the base knowing what none of these words means.

The chief engineer's direction of 21 Dec 08:43 refines the check that apply and plan mode run: "local checks that cover the topology can be mathematically equivalent to global checks which can save on computational costs (and thus time) dramatically". So the trial copy is judged over the neighbourhoods the action touches, where that is shown equivalent to judging everything, and each rule says how far it looks.

## Which named items are in this package, and which are not

| Item | Here? | Evidence |
|---|---|---|
| PC-13 extended (what an action declares) | in | The ACE's brief; PC-13 already holds "whether it can run in plan mode (PC-30)", which `Action` lacks (`src/byoo/process/ontology.py`: name, effect, attribution only) |
| PC-26 signature | in | `WP5c-decisions.md` OD4 (16:15); mission Purpose names "signatures" in X_P; `process/assembly.py:12` "the signature half of RR-8 is part (c)", never built |
| PC-27 guidance version on a signature | in | An optional field of PC-26 (`WP5c-review.md`: "PC-27 is a signature element and sits under signatures in WP5f") |
| PC-30 plan mode, PC-31 atomic apply, RR-23 | in | OD4 above; MX-4, MX-5; RR-23 "not raised" (`WP5c-review.md`, R-18) |
| CC-7(c) couplings judged on the trial copy | in | `WP5c-review.md` R-25 note 3: "CC-7(c), the trial copy of an action, belongs to PC-30 and PC-31" |
| m1 (`coupling.reopened()` conservative for per-action lifecycles, cached) | **not built here; routed to WP6b** *(default 13)* | m1 is SCAT-side code (`packages/scat-tools/src/scat_tools/coupling.py`, `reopened`), a helper that derives the status a page is set back to from SCAT's locks. It is not a signature, a plan or an apply. It is conservative only for a process whose locks differ per action, which none of SCAT's lifecycles has; the agentic process (WP6b) is the first entry that might. WP5f writes the note into `WP5f-review.md` and touches no line of it |
| The trajectory record of a landed action (MX-9) | in, minimal | Apply cannot be "logged" (agentic) or "signed" (heavy) without a record of what landed; only append and read-back, no query or replay API |
| Local checks (the 08:43 direction) | in, for apply and plan mode and for SCAT's rules; **an input to WP6b** | `MISSION-decisions.md` 08:43 row: "An input to WP5f ... and WP6b"; pySHACL 0.40.2 takes `focus_nodes` (`.venv/.../pyshacl/entrypoints.py:46`), and `src/byoo/domain/conform.py` does not use it yet |

## Terms (proposed, neutral, each to pass `scripts/check_vocabulary.py`)

The base may not name SCAT's words (the script reads SCAT's process instance and treats `plan`, `review`, `report`, `merge`, `rename`, `link`, `trace`, `follow`, `index`, `item`, `evidence` as scanned in code), ANT's (`scripts/ant_terms.txt`: `proposed`, `reviewed`, `confirmed`, `committed`, ...) or the agentic process's (decision, ADR, supervisor, work package, ACE, PM, scope of work, acceptance; G6). So "plan mode" and "review artefact", the contracts' words, stay in prose and docstrings, and the code uses:

| Term | Sense | Why this word (against the glossary) |
|---|---|---|
| **action declaration** | What a process ontology declares of one action (PC-13 extended): its effect, the record types it may write, its attachments, whether it supports plan mode and whether plan mode is its default. What the ACE's brief calls the action's "signature" | The glossary's *action* already is "a named operation the process ontology declares, with what it changes ... and whether it must carry its actor"; this extends that entry and does not reuse *signature*, which the mission and PC-26 give to an attestation in X_P (OD1) |
| **attachment** | A named item an action must or may carry when it is proposed (required, optional or none), with whether it lands in X_P as a process record, and whether only a person role may supply it. The process instance names it and gives its meaning (a justification, a log entry, a guidance version); the base checks presence, kind of supplier and landing, never content | Generalises the glossary's *attribution* ("whether an action must carry its actor"): the actor is the one attachment the base has today. "Carry" is the glossary's own verb. Not a word of SCAT, ANT or the agentic process |
| **signature** | Unchanged: PC-26, a recorded attestation by an identity in a role that a stated predicate or move holds, in X_P, append-only. In this package it is the attachment of kind *attestation*, which only a person role may supply (PC-10, PC-21) | Glossary *state space* and *process record* ("a sign-off") already use it in this sense |
| **trial** | The result of running an action without applying it: the proposed state's changes, the touched set, the findings it would have, and the refusal if any. In prose: plan mode's review artefact (PC-30) | logical.md's own word ("trial copy", MX-4); avoids `plan`, `review`, `report` |
| **land** | Make a trial the new state, whole or not at all (PC-31) | logical.md step 6 ("land"); avoids `commit`/`committed` (ANT) |
| **touched set** | The records a trial changes, created or removes, found by comparing the trial copy with the state; for X_P, the records it appends | Plain English; the "Touches" column of the ACE's brief (OD4) |
| **locality** | How far a rule looks from the record it judges: **record** (the record alone), **neighbourhood** (the record and the records within a declared number of hops along references or edges, in either direction), **global** (the whole state; it states why) | The chief engineer's words (08:43: "local", "global", "topology"); *record* is the base's word for an element (glossary *process record*, DC-n); not a word of any registry entry |
| **checked region** | For a trial: the touched set, widened by the reach of the rules in force, over which the record and neighbourhood rules are run; global rules are run whole | Avoids *scope*, which DC-8 and the records store already use for a partition of records |

## Goals

- **G1. What an action declares, in the base.** The process ontology's action declaration carries its effect, the record types it may write, its attachments, plan-mode support and default (PC-13, PC-30); assembly refuses a malformed one (RR-23 and the reasons of OD6); the base refuses a proposed action whose required attachments are missing or supplied by a role that may not supply them, with one of the closed refusal kinds (PC-25).
- **G2. One declaration shape serves three processes.** The agentic, heavy-human and light processes are each written as plain data in that shape and assembled with no change to the base: the agentic one requiring a justification and a log entry on each deciding action; the heavy one requiring a person's signature on stage moves and status changes, with SCAT's admissibility, statuses and guard; the light one marking its ingest plan-mode-by-default with a person's attestation before landing. A fourth shape with an attachment name the base has never seen also assembles (mission R-5).
- **G3. Signatures.** A signature (PC-26) with the optional guidance version (PC-27) is an attachment of kind attestation: only a person role supplies it (PC-10, PC-21, RR-8's signature half), and on landing it is appended to X_P, never edited.
- **G4. Plan mode and atomic apply, the step.** The base runs a proposed action as resolve, admit, trial, judge, then stop (plan mode: a trial, nothing applied) or land (all or nothing), and appends what landed to the trajectory (MX-1 to MX-5, MX-9). The trial copy is judged with the couplings in force (CC-7(c)). An action that is plan-mode-by-default lands only on a second act by a person (PC-30).
- **G5. Local checks shown equal to the whole check.** Every rule of SCAT's domain states its locality; the trial is judged over the checked region; for SCAT's rules this is tested equal to validating the whole state, on valid states and on states seeded to break each rule. The locality form is what WP6b's glossary knowledge complex will declare.
- **G6. Free of vocabulary and policy.** No word of SCAT, ANT or the agentic process in `src/byoo/` (the vocabulary check, extended with the agentic words); the base requires no attachment of its own and decides no locality for a pairing.
- **G7. Behaviour is preserved.** SCAT's suite passes in full at every unit's merge and the baseline count holds; SCAT's runtime keeps its own merge, rename and stage signing (OD5).

## Non-goals

- **A new constraint engine, or a rule form of the base's own.** pySHACL 0.40.2, chosen by TS-1 (closed as A, `WP2-decisions.md` 18:15), already takes `focus_nodes`; local checks call it through `byoo.domain.conform` only. No incremental-reasoning engine, no SHACL-AF rules.
- **Switching SCAT's runtime to the base's step** (merge, rename, stage signing): proved equal in tests only (OD5).
- **The registry entries themselves**: ANT's light process (WP6), the agentic process, the attribute schema of R-13 and the registries (WP6b). WP5f's three shapes are test fixtures that those entries replace; the agentic and light fixtures are written to be faithful sketches (byoo's practice; D-1 section 7), not entries.
- **Locality for domains other than SCAT's**, and any claim about the glossary knowledge complex's shapes (WP6b).
- **m1** (SCAT's `reopened()`): routed to WP6b *(default 13)*.
- **A trajectory query, replay or history API** beyond append and read-back; nested process machines (G-6); identity recognition (MX-2: the binding is outside the base).
- **Cross-store transactions over SCAT's vault.** Landing is defined over the port (OD3); how SCAT's pages and the records store would land together is not built while SCAT keeps its own apply (OD5).
- **Renaming existing base names.** `StatusGate` (WP5a) keeps its name: `gate` is not a term of SCAT's instance or of the vocabulary check (see "Disjointness").
- **Content meaning.** The base never reads what a justification, log entry or guidance version says.
- **New dependencies** (`pyproject.toml`, `uv.lock` are the ACE's), performance work beyond the locality measurement of R-14, releases.

## Blast radius

**WP5f owns** (it alone edits these, or the region named):

| Path | What |
|---|---|
| `src/byoo/process/ontology.py` | the `Action` region: the declaration's new fields (types written, attachments, plan-mode support and default); a new `Attachment` structure |
| `src/byoo/process/attachments.py` (new) | checking a proposed action's attachments (presence, supplier kind), returning `Refusal` values |
| `src/byoo/process/assembly.py` | RR-23, the signature half of RR-8, and the attachment reasons OD6 settles |
| `src/byoo/process/refusal.py` | only if OD6 adds a refusal kind (an attachment missing or wrongly supplied); PC-25's set is closed, so a new kind is a contract amendment |
| `src/byoo/step/` (new package) | the step: the trial port (IF-5's operations: hold a trial copy, judge it, replace whole, append), an in-memory port, `trial` and `land`, the checked region |
| `src/byoo/domain/conform.py` | a focus argument passed to the engine's `focus_nodes`; no other change |
| `src/byoo/domain/registry.py` | the `Rule` region: the locality field and its reach, and the refusal of a malformed one |
| `src/byoo/records/` | one new module for an all-or-nothing append of several records, if OD3 is (b) |
| `src/byoo/assembly/__init__.py` | `ConcreteTool` hands out the step (one method), nothing else |
| `packages/scat-tools/src/scat_tools/process/instance.py` | declarations only: SCAT's stage moves and status changes require a signature; merge and rename support plan mode. Read by the base's assembly and by the heavy shape; SCAT's runtime does not read them (OD5) |
| `packages/scat-tools/src/scat_tools/checks/rules.ini` | one `locality` key (and reach) per rule section; no other key changes |
| `scripts/check_vocabulary.py`, `scripts/agentic_terms.txt` (new) | the agentic word list, scanned like ANT's; ordinary words among them in code only |
| `docs/contracts/process-contract.md`, `assembly-checks.md`, `domain-contract.md`, `traceability.md` | only the amendments OD6 approves, with their RR and BI rows; `docs/contracts/check.py` must pass |
| `docs/domain-rules.md`, `docs/domain-rules.py` | a locality column for the 32 rule ids, with the reason of each global one |
| `docs/mechanics/` (new) | the three-shape record and the locality equivalence record (R-7, R-13) |
| `tests/mechanics/` (new), `tests/step/` (new), `tests/process/test_rr23*.py`, `tests/domain/test_locality*.py` | the package's tests |
| `baselines/scat-tools.md` | only under the baseline rule (`WP5a-decisions.md`, 14:12), if a unit adds a file under `packages/scat-tools/src/scat_tools/` (none expected) |
| `glossary.yaml` | append-only: one block with the terms above |
| `work-packages/WP5f-*` | the package's records |

**Never edited by WP5f:** SCAT's `ops/**`, `mcp_server/**`, `checks/*.py`, `coupling.py` and `coupling.ini`, `vault.py`, `rdf.py`, `export.py`; `packages/scat-tools/tests/**`; `src/byoo/coupling/**`, `src/byoo/tiers/**`, `src/byoo/process/{stage,status,admissibility,permission,guard,detect,port}.py`; `scripts/check.sh`, `pyproject.toml`, `uv.lock`, `.github/`, `board.md`, `INDEX.md`, `driver-log.md`.

## Disjointness with other work

- **M3 after WP5f.** WP6 (ANT's domain and light process), WP6b (the glossary knowledge complex, the agentic process, the attribute schema, the registries and the nine-pairing matrix) and WP7 start after WP5f is accepted and edit none of its files. **WP5f hands them**: (1) the action-declaration and attachment form, with its assembly reasons; (2) the three-shape conformance test (`tests/mechanics/test_shapes.py`), which takes a process shape as a parameter, so each registry entry is added by pointing the test at its instance: the real light process (WP6) and the real agentic process (WP6b) replace the fixtures and must pass the same test with no change to `src/byoo/`; (3) the step and the trial port; (4) the locality form and the equivalence harness (`tests/domain/test_locality.py`), parameterised by a domain's shapes and its corpus, which WP6b runs on the glossary knowledge complex; (5) the agentic term file, which WP6b replaces with a read of the agentic instance (as WP6 does for ANT's).
- **Shared with nothing in flight.** No other package is open on `dev`. `rules.ini` and `docs/domain-rules.*` were last edited by WP5c to WP5e (accepted); WP5f adds a key per section and a column.
- **The ACE's brief and the existing base.** `StatusGate` and the word "decision" (prose, four files of `src/byoo/records/`, citing TS-5 decisions) are in the base today. Neither is a term the vocabulary check scans; the agentic word list (G6) treats "decision" as an ordinary word, scanned in code only, so the prose stays. Renaming `StatusGate` is not in scope.

## Deliverables

| ID | Deliverable | Serves |
|---|---|---|
| D-1 | **The action declaration and attachments** in `src/byoo/process/` (the `Action` region, `Attachment`, `attachments.py`), RR-23 and the reasons of OD6 in assembly, each with a broken-instance test | G1, G3 |
| D-2 | **The three process shapes and their conformance test**: `tests/mechanics/shapes/` (agentic, heavy, light) as plain data, the heavy shape being SCAT's process instance with its new declarations; `tests/mechanics/test_shapes.py`; `docs/mechanics/shapes.md` saying which attachment of each shape stands for what in its process and where in byoo's practice, SCAT's code or D-1 section 7 it comes from | G2, G6 |
| D-3 | **The step**: `src/byoo/step/` (trial port, in-memory port, `trial`, `land`, the trajectory append), `ConcreteTool` handing it out; `tests/step/` with CC-7(c), PC-30, PC-31 and the plan-mode-by-default second act | G3, G4 |
| D-4 | **Locality**: the field on the rule declaration and its refusal; `conform` with a focus; the checked region in the step; SCAT's 32 rule ids with a locality each (`rules.ini`, the column of `docs/domain-rules.md`); the equivalence harness and its record `docs/mechanics/locality.md` (each rule's locality, why each global rule is global, the run's counts and times) | G5 |
| D-5 | **Vocabulary**: `scripts/agentic_terms.txt` and the script reading it, with its test | G6 |
| D-6 | **Contract amendments**, as OD6 decides, with `docs/contracts/check.py` passing | G1, G3, G5 |
| D-7 | **Regression evidence and records**: both `check.sh` outputs at the last unit, the list of changed tests with reasons (none expected), `WP5f-decisions.md`, `WP5f-review.md` (with the m1 note), the glossary block | G7 |

Traceability: G1 by D-1, D-6; G2 by D-2; G3 by D-1, D-3; G4 by D-3; G5 by D-4, D-6; G6 by D-2, D-5; G7 by D-7.

## Requirements

Functional and logical level. The base declares the form and runs the mechanism; the process instance declares every attachment, every plan-mode default and every rule's locality (mission R-2).

| ID | Requirement | Checked by |
|---|---|---|
| R-1 | **Regression oracle (mission R-4, R-9).** After every unit `scripts/check.sh --full` exits 0 with SCAT's counts at `baselines/scat-tools.md` (5757 / 26 / 5783 on macOS as `dev` stands); no SCAT test is deleted, changed or skipped. A unit that adds a file under `packages/scat-tools/src/scat_tools/` raises the baseline by exactly its guard cases, in the same unit (none expected: WP5f adds keys and declarations to existing SCAT files only) | `./scripts/check.sh --full` exit 0 and summary at each merge; `git diff dev -- packages/scat-tools/tests` empty; `git diff dev -- baselines` read against added files |
| R-2 | **An action declares, as data**: its effect (as today), the record types it may write, its attachments (each: a name, required / optional / none, whether it lands in X_P, whether only a person role may supply it), whether it supports plan mode and whether plan mode is its default. Attribution (PC-23) stays and is read as the actor attachment's requirement, so every existing declaration means what it meant | `uv run pytest tests/process/test_action_declaration.py`; every test under `tests/process/` passes unchanged |
| R-3 | **Assembly refuses a malformed declaration** with a reason in the message form: RR-23 (plan-mode default without support), RR-8's signature half (an attestation attachment on a move whose deciders are all machine roles), and the reasons OD6 approves (at least: an attachment named twice on one action; an attestation attachment declared suppliable by a machine role). Each has a broken instance in `assembly-checks.md` | `uv run pytest tests/process/test_rr23.py tests/process/test_attachment_reasons.py` (one test per RR, named by it); `uv run python docs/contracts/check.py` |
| R-4 | **The base refuses a proposed action** whose required attachment is missing, or whose person-only attachment is supplied by a machine role, with a typed refusal (PC-25: the kind OD6 settles, PC-21's for the machine case), saying what was missing, where, and what is required; an optional attachment may be absent; an attachment the action does not declare is refused, not silently kept | `uv run pytest tests/process/test_attachments.py` |
| R-5 | **The three shapes conform with no change to the base (mission R-5).** The agentic, heavy and light shapes, each plain data in `tests/mechanics/shapes/`, assemble, and for each a scripted trajectory runs through the step: agentic, a deciding action is refused without its justification or its log entry and lands with both, both appended to X_P; heavy, SCAT's stage move and status change are refused without a person's signature and land with one, and SCAT's admissibility and guard still refuse what they refuse today; light, the ingest action yields a trial and applies nothing, and lands only on a person's second act carrying an attestation. A fourth shape whose attachment name is generated at random in the test also assembles and is enforced | `uv run pytest tests/mechanics/test_shapes.py`; the test imports nothing from `src/byoo` but its public API, and `git diff --stat` of the unit that adds the agentic shape touches no file under `src/byoo/` |
| R-6 | **Signatures (PC-26, PC-27).** A landed signature is a process record with the identity, the role, the time, what it attests, and, when given, the guidance version; it is appended and never edited (the records store or the port refuses an edit); a machine role never supplies one | `uv run pytest tests/step/test_signature.py` |
| R-7 | **Plan mode (PC-30).** For an action that supports it, `trial` returns the changes, the touched set and the findings the proposed state would have, and leaves the state and the trajectory byte-identical; for one that does not, it is refused. For a plan-mode-by-default action, `land` without a person's second act is refused with `PLAN_WITHOUT_PERSON`; a trial of an action that would be refused carries the refusal and applies nothing | `uv run pytest tests/step/test_trial.py` (state and trajectory hashed before and after) |
| R-8 | **Atomic apply (PC-31).** `land` makes the trial copy the state whole or not at all: an action touching several records, made to fail on the last write (by a port that raises), leaves every record as it was and appends nothing; a state changed between trial and land is refused, not overwritten; a trial copy outside X (a hard finding) is refused with its findings | `uv run pytest tests/step/test_land.py`, run against the in-memory port and, under OD3 (b), the records-store implementation |
| R-9 | **Couplings on the trial copy (CC-7(c)).** The trial is judged with the pairing's couplings in force: a test pairing with a threshold coupling yields a trial whose finding carries the coupling's id, the status read and the tier; the same pairing with no coupling yields none (CC-1) | `uv run pytest tests/step/test_coupling_on_trial.py` |
| R-10 | **The trajectory (MX-9).** Each landed action appends one record: the action, the acting identity and role, whether the decider was enforced or claimed, the time, the attachments that land and the findings reported; a trial appends nothing | `uv run pytest tests/step/test_trajectory.py` |
| R-11 | **Each rule states its locality.** Every rule of a domain declaration has a locality (record, neighbourhood with a reach of n hops, or global); a global one carries its reason; a declaration missing one is treated as global *(default 9)*, and a malformed one (a reach on a record rule, a neighbourhood with no reach, a global with no reason) is refused when the registry loads. SCAT's 32 rule ids each state one, listed in `docs/domain-rules.md` | `uv run pytest tests/domain/test_locality_declaration.py`; `uv run python docs/domain-rules.py` (fails on a rule without a locality or a global without a reason) |
| R-12 | **The trial is judged over the checked region.** Record and neighbourhood rules are run on the touched set widened by their reach (through `conform` with a focus); global rules are run whole; the findings of records outside the region are carried from the state before | `uv run pytest tests/step/test_region.py` |
| R-13 | **Local equals global, tested on SCAT's rules (the 08:43 direction).** For every state of the recorded corpus, and for each of SCAT's rule ids a state seeded to break that rule by an edit to one record: the findings of the checked region plus the carried findings equal the findings of validating the whole state, as sets with multiplicity; the seeded break is found; a rule declared local whose seeded break is missed by the region check fails the test naming the rule. A rule that cannot be made to pass is declared global with its reason, not exempted | `uv run pytest tests/domain/test_locality.py` (the corpus run in the `--full` tier by `BYOO_FULL` if it passes the fast tier's budget); `docs/mechanics/locality.md` lists each rule, its locality, the counts and the times of the whole and the region runs |
| R-14 | **The saving is measured, not promised.** The record states, over the corpus, the time of the whole check and of the region check for one-record edits, with the method; no requirement is set on the ratio | `docs/mechanics/locality.md`, read; its numbers reproduced by the reviewer's own run |
| R-15 | **No vocabulary, no policy (mission R-1, R-2).** `scripts/check_vocabulary.py` passes with the agentic word list added; the base holds no attachment name, no plan-mode default and no locality of any pairing; SCAT's and the shapes' declarations live in their instance or fixture | `uv run python scripts/check_vocabulary.py`; `uv run pytest tests/test_check_vocabulary.py` (a planted agentic word in a scratch base is caught) |
| R-16 | **Process stays apart from domain.** `byoo.process` imports nothing from `byoo.domain` (the import rule); the step, which uses both, lives outside `byoo.process` | `uv run python scripts/check_vocabulary.py --imports` |
| R-17 | **SCAT's runtime is unchanged.** No line of SCAT's `ops/`, `mcp_server/`, `checks/*.py` changes; the declarations added to `process/instance.py` are not read by SCAT's runtime; SCAT's merge and rename trials equal the base's on the corpus cases the oracle has, if OD5 keeps the equality test | `git diff --stat dev...HEAD` read against the list; `uv run pytest tests/mechanics/test_scat_equality.py` |
| R-18 | **The blast radius holds**, shared files change only in the named region, and needs found outside these goals are raised as amendments (mission R-10) | `git diff --name-only dev...HEAD` per unit, read against the table; the amendments list in `WP5f-review.md` |

## Unit split

Each unit is its own branch in its own worktree, built by one activity-specific agent, checked by a fresh reviewer who runs the stated checks, and merged into `dev` through the PM's gate with `scripts/check.sh --full` green. Tests are written first against the requirement the unit carries. One writer per blast zone. Sizes are rough *(default 14)*.

| Unit | Role | Size | Files (its one set) | Carries | Waits on |
|---|---|---|---|---|---|
| **U0** contract amendments | technical writer | S | the contract documents named in "Blast radius", per OD6 | D-6 | OD6 decided (ACE: (a)) |
| **U1** the three shapes and their test, first | test engineer | M | `tests/mechanics/shapes/`, `tests/mechanics/test_shapes.py` (red until U2 and U3), `docs/mechanics/shapes.md` | R-5 (the test) | nothing; parallel with U0, U4, U6 |
| **U2** the action declaration and attachments | Python developer | M | the `Action` region of `ontology.py`, `attachments.py`, `process/assembly.py`, `refusal.py` if OD6 adds a kind, SCAT's `process/instance.py` declarations, `tests/process/test_{action_declaration,attachments,rr23,attachment_reasons}.py` | R-2, R-3, R-4 | U0 for the reason rows; U1's test exists |
| **U3** the step: trial, land, trajectory | Python developer | L | `src/byoo/step/`, the `ConcreteTool` method, `src/byoo/records/` batch module under OD3 (b), `tests/step/` | R-6 to R-10, R-12; R-5 turns green | U2; U4's `conform` focus for R-12 |
| **U4** locality and its equivalence | ontology engineer, then test engineer | L | the `Rule` region of `registry.py`, `conform.py` focus, `rules.ini` keys, `docs/domain-rules.*` column, `tests/domain/test_locality*.py`, `docs/mechanics/locality.md` | R-11, R-13, R-14 | nothing; parallel with U1, U2 |
| **U6** the agentic word list | Python developer | S | `scripts/check_vocabulary.py`, `scripts/agentic_terms.txt`, `tests/test_check_vocabulary.py` | R-15 (the check) | nothing; parallel |
| **U7** SCAT equality, records and review | test engineer; a fresh reviewer for the review | S | `tests/mechanics/test_scat_equality.py` (if OD5 keeps it), `work-packages/WP5f-*`, the `glossary.yaml` block | R-1, R-15 to R-18, D-7 | all |

Order: U0, U1, U4 and U6 in parallel; U2 after U0 and U1; U3 after U2 and U4; U7 last with the final `--full` gate on the merged tree. About 8 agent-days at the rough sizes.

## Definition of good

- Adding a process ontology is writing data: a fourth process with attachments the base has never heard of assembles and is enforced, and the three entries of amendment 1 are three uses of one form, none fitted to SCAT. Every action of every pairing goes through one step that never leaves a partial state, and the step checks only what the action could have changed, with the equivalence to the whole check shown rule by rule, so WP6b's knowledge complex starts from local checks rather than global ones.

## Definition of good enough

- R-1 to R-18 are met, each with its stated check run and the output kept in `WP5f-review.md`.
- The three shapes pass the conformance test with no change to `src/byoo/` in the unit that adds the agentic shape (R-5).
- Every one of SCAT's 32 rule ids states a locality, each global one with its reason, and the equivalence holds on the corpus and the seeded breaks (R-13); the measured times are recorded (R-14), whatever they show.
- The contract amendments OD6 approves are in the contracts and `docs/contracts/check.py` passes; none is made without the approval.
- Every changed SCAT test is listed with a reason (none expected); the ACE has recorded its own run of `scripts/check.sh --full` at the merge commit.

## Definition of done

Good enough is met, **no open item remains unresolved**, and the supervisor has accepted the work by the acceptance record above.

## Agent's defaults

The supervisor's approval of this list is one item. Each is marked *(default)* where it appears.

1. **The step lives in a new package `src/byoo/step/`**, outside `byoo.process` (which may not import `byoo.domain`, R-16) and beside `byoo.assembly`; `ConcreteTool` hands it out. Plan mode is a mode of the step, not of the assembly checks: assembly judges declarations, the step judges a state (ASM-4's two halves).
2. **Whether an attachment is required is the process instance's declaration** (required, optional, none, as PC-23 is), never the base's; the base requires nothing of its own. The actor's attribution (PC-23) is read as the actor attachment, so existing declarations keep their meaning.
3. **A signature is the attachment of kind attestation**, person-only by the generic rule of PC-21; landing it appends a `SignOff` record (with `Participation`, WP5d's kinds) where the records store is the port, and an equivalent record in the in-memory port.
4. **The agentic shape is written from byoo's own practice** (amendment 1, default 1): each deciding action requires a justification and a log entry, both landing in X_P; the light shape from D-1 section 7 and ant-rdf's practice (dry run, review, confirmation, commit); the heavy shape is SCAT's process instance with its new declarations.
5. **The three shapes are plain Python data in `tests/`** built with the base's public constructors (no file format: the base reads none, `ontology.py`).
6. **The trial port** is IF-5's operations and no more; the in-memory port is the reference implementation every test runs on.
7. **Terms** as in "Terms": action declaration, attachment, trial, land, touched set, locality (record, neighbourhood, global), checked region; `plan` and `review` stay in prose only (the existing `BASE_NAMES` entry `PLAN_WITHOUT_PERSON` stays; no new entry is added).
8. **The touched set is found by comparing the trial copy with the state**, and the declared record types are an upper bound: a trial that writes a type its action does not declare is refused (OD4 (a)).
9. **A rule with no locality is global**: the safe reading, which checks everything; it is not a default of policy, since it changes only cost.
10. **Neighbourhood reach is counted in hops along references and edges in both directions**, so a change at one record reaches every record whose rule could read it.
11. **The equivalence corpus** is `tests/domain/data/scat_corpus.json.gz` as it stands, with one generated seeded break per rule id in a separate recorded file; the shapes route (`byoo.domain.conform`) is the one tested, as WP5b and WP5e proved it equal to SCAT's checks.
12. **The agentic word list** is hand-seeded (decision, decisions, ADR, supervisor, work package, scope of work, ACE, PM, acceptance, sign-off-by-merge words as found), ordinary English words among them scanned in code only, as for ANT; WP6b replaces it with a read of the agentic instance.
13. **m1 is routed to WP6b**, with the note in `WP5f-review.md`; no line of `scat_tools/coupling.py` is touched.
14. **Sizes** are rough guides to the PM; line numbers cited here are rechecked at each unit's start.

## Open decisions (for the ACE; problem-level only)

Each has plain options; the agent's recommendation is marked so the ACE can see it, and the ACE decides.

- **OD1. What "signature" means.** The mission (Purpose: X_P holds "signatures"), the glossary and PC-26 use it for an attestation recorded in X_P; the ACE's brief uses it for what an admissible action declares. (a) Keep the contracts' meaning; call the action's declared shape the *action declaration* (PC-13 extended), and make a signature one kind of attachment (*recommended*: no amendment to the mission, and the brief's intent is met in full). (b) Use "signature" for the action's shape and rename PC-26 to "attestation": changes the mission's Purpose text and the glossary, so it goes to the chief engineer. (c) Build only the action's shape and leave PC-26 for WP6b.
- **OD2. Is the locality of a rule declared or derived?** (a) Declared, a field on the rule declaration, tested by the equivalence harness (*recommended*: SPARQL shapes cannot be analysed reliably, and the test is what makes the claim true). (b) Derived from the shape's paths by the base. (c) Declared, and derived as a cross-check for Core shapes only.
- **OD3. Over what is atomic apply defined?** (a) A port only (IF-5), with the in-memory implementation; the records store and SCAT adapt to it later. (b) The port, plus an implementation over WP5d's records store for X_P (an all-or-nothing append of several records) (*recommended*: the heavy and agentic shapes land process records, and the store is where they live under D-6 iv-a). (c) Over the records store directly, with no port.
- **OD4. What does "touches" mean for an action?** (a) The touched set is what the trial changes, found by comparison; the action's declared record types bound it, and writing outside them is refused (*recommended*). (b) The declared effects alone define it (cheaper, trusts the declaration, and a wrong declaration makes the local check unsound). (c) Comparison only, no declared bound.
- **OD5. Does SCAT's runtime move onto the base's step here?** (a) No: SCAT keeps its merge, rename and stage signing; equality of its merge and rename trials with the base's is tested where the oracle allows (*recommended*, as WP5e OD3 decided for checks). (b) Yes for merge and rename (removes SCAT's duplicate apply; changes SCAT code under the oracle; a larger unit).
- **OD6. Contract amendments (the chief engineer's, under mission R-10; raised, not decided here).** As written, PC-13 has no record types written and no attachments, PC-25's closed set has no kind for a missing attachment, PC-30 fixes the second act to "a person", and DC-n has no locality. (a) Amend: PC-13 extended (types written, attachments), a new element for attachments, one refusal kind added to PC-25 (ten kinds), a locality element in the domain contract, with their RR and BI rows; PC-30 unchanged (the agentic process marks no action plan-mode-by-default, and its justification is an attachment, not an attestation, so PC-21 is not touched) (*recommended*). (b) As (a), and PC-30's second act becomes "by a declared role", so an agentic process could let an agent land a planned action. (c) No amendment: attachments read as an extension of PC-23 and locality as a property of the conformance adapter; weaker trace, and R-3's reasons have no contract row.
- **Agent's defaults**, as one item.
