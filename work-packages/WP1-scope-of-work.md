# WP1 — Scope of work: the commonality/variability record (D-1)

| | |
|---|---|
| **Status** | DRAFT. Approved only by the recorded act below. Nothing in this package is executed before then. |
| **Supervisor (accountable)** | mzargham |
| **Repository** | `DynamicalSystemsGroup/byoo`; this document at `work-packages/WP1-scope-of-work.md` on `dev` |
| **Approval record** | Verbal, quoted verbatim with the time in `work-packages/WP1-decisions.md` (OD-7). Under the mandate in `work-packages/driver-log.md` the ACE holds this gate. |
| **Acceptance record** | Verbal, quoted verbatim with the time in `work-packages/WP1-decisions.md` (OD-7). The ACE holds this gate, on its own independent verification; the supervisor sees the result in the milestone M1 PR and accepts it by merging to `main`. |
| **Precondition** | WP0 has landed: read-only reference checkouts are recorded in `work-packages/references.md` (scat-tools at `ae1ba7d`; ant-rdf at the `upgrade/5-parity` head). WP1 reads those checkouts and nothing else of SCAT or ANT. |

**Numbering.** The goals, deliverables and requirements below (G1, D-1, R-1, ...) are local to WP1. Items of `MISSION.md` are cited as "mission G1", "mission R-1" and so on (ACE amendment before approval).

## Purpose

`MISSION.md` D-1 asks which parts of SCAT are mechanism, which are domain and which are process, and what ANT needs that SCAT lacks. The work breakdown is planned from the answer, not from the mission, so no build work is sized before this record exists. The outcome intended is a record that the ACE can plan from: every SCAT element is classified with a pointer into the code, every gap ANT exposes has a verdict and evidence, and every place where SCAT carries policy in code is named so that R-1 and R-2 of the mission can be met by the base.

## Goals

<!-- Feasible set: what must be achieved. -->

- **G1. Classify SCAT.** Every SCAT module and TBox element (at `ae1ba7d`) is classified as mechanism, domain ontology content, process ontology content, or mixed, with the reason and a pointer into the code. *(Serves mission G1, G3.)*
- **G2. Locate the coupling and the policy.** The cross terms between X_D and X_P (OD-8) and the policy held in SCAT's code are inventoried completely. *(Serves mission G1, G2, G3.)*
- **G3. Record what ANT requires.** The gaps between what SCAT supplies and what ANT (ant-rdf) requires are named, each with a verdict and evidence, and the "narrative" question has a finding. *(Serves mission G4.)*
- **G4. Hand the breakdown its inputs.** The record ends with an input list for the work breakdown, and the gaps the base needs are written as proposed amendment candidates (R-10), not as amendments. *(Serves mission G1-G4, G2.)*

## Non-goals

<!-- Feasible set: the boundary. Keeps the package small. -->

- The work breakdown itself: a separate step, the ACE's.
- Any base code, and any import of scat-tools code or history.
- Physical choices (storage, conformance engine, serialization). The record may name a trade-study candidate; it decides nothing (R-12).
- Changes to `MISSION.md`. An amendment is the ACE's or the supervisor's under R-10; WP1 only proposes candidates.
- Modifying scat-tools or ant-rdf.
- Treating the prior art (eBike ESF, CAIE EPO/DSO, dsg-governed-system, gds-core) as a pairing, or reading ANT as a process ontology to be adopted from them.
- Writing the contracts (D-2), the ANT process ontology (D-5) or the architecture note (D-7).

## Deliverables

| ID | Deliverable | Serves |
|---|---|---|
| D-1 | **The record** at `docs/d1-commonality-variability.md` *(default path)*: method, findings, coupling inventory, policy-in-code inventory, ANT gap verdicts, the narrative finding, amendment candidates, trade-study candidates, and the input list for the breakdown. Traced to code paths and line ranges in the reference checkouts. | G1, G2, G3, G4 |
| D-2 | **The classification table** at `docs/d1-classification.csv` *(default path and format)*, in a machine-checkable form: one row per classified element, with the columns in R-1. | G1, G2 |
| D-3 | **Check scripts** at `docs/d1-checks/` *(default path)*: small scripts that run the checks in R-2 to R-6, documented as tests of the record, not base code. | G1, G2 |
| D-4 | **WP1 records:** `work-packages/WP1-decisions.md` (verbatim approvals) and `work-packages/WP1-review.md` (the acceptance review). | G4 |

## Requirements

| ID | Requirement | Checked by |
|---|---|---|
| R-1 | The table has one row per element with columns `id, kind, path, lines, class, reason, ref_hash` *(default columns)*. `class` is one of `mechanism`, `domain`, `process`, `mixed`; every `mixed` row names the split (which lines or fields are which). | Script: parse the CSV; reject a missing column, unknown class or a `mixed` row with an empty split. |
| R-2 | Every `.py` module under `src/scat_tools` at `ae1ba7d` (66 files) has at least one row; no row names a module that does not exist. The TBox `ontology/scat.ttl` (337 lines) is classified by its classes and properties (Stakeholder, Concern, Affordance, Technology, EdgeType, ConflictEdgeType, Narrative, Statement, Contributor, Link, Field, StatusValues and the rest the script finds), and the lifecycle block in `contracts/lifecycle.md` by stage and by transition (L1-L20). | Script: `git ls-tree -r --name-only ae1ba7d src/scat_tools` against the table's `path` column (set difference both ways); a SPARQL or rdflib listing of `scat.ttl` classes against the table. |
| R-3 | Every term in the R-1 (mission) grep list is located in the table with a `path:line`: the stage names (plan, capture, code, synthesise, analyse, report, validate, unknown), the statuses (stub, draft, done), the role names and the node types, taken from `lifecycle.md`, `scat.ttl` and the code. The script derives the list from those sources. It matches **string literals** equal to a term (and named constants holding them), not substrings of identifiers or prose, since words such as "code", "plan" and "report" occur throughout ordinary code; any such literal hit not covered by a table row fails. Prose-only uses (prompts, guides) are covered at the module level (ACE amendment before approval). | Script: extract terms, find matching string literals in `src/scat_tools` at `ae1ba7d` (Python `ast` or a quoted-literal regex), compare each hit's file and line to the table rows. |
| R-4 | Every row's `path` and `lines` resolve at the recorded hash: the file exists at `ae1ba7d` (scat-tools) or at the recorded ant-rdf head, and the line range lies inside it. | Script: `git show <hash>:<path>`, line count against `lines`. |
| R-5 | The OD-8 coupling inventory lists every SCAT cross term between status or stage and domain records: `scat:requiredFrom` (every field carrying it in `scat.ttl`; nine occurrences at `ae1ba7d`, count to be confirmed by the script), the status-dependent severity in `checks/`, and any other place the code lets X_P change what is valid in X_D or the reverse. For each: where declared, where enforced, and whether it is expressible as a declared coupling constraint. | Script: grep `requiredFrom`, status comparisons and `"done"` literals in `src/scat_tools/checks` and `ops`, compared to the inventory; inspection of each row. |
| R-6 | Every policy-in-code location listed in `notes/inputs/prior-art-survey.md` ("Policy in code") is classified and cited: the refusal of `done` (`mcp_server/server.py`, `ops/status.py`), the `"done"` literal across `checks/` and `ops/`, `STAGE_TOOLS` and `READING` in `mcp_server/stage.py`, attribution `MODES` in `vault.py:43`, and role names in prose in `prompts.py` and `checks/vaultwide.py`. Further locations the review finds are added, with each marked as process, domain or mechanism. | Script: each survey location appears as a row; inspection that the cited lines show the policy. |
| R-7 | Every candidate gap has a verdict `needed by ANT`, `not needed`, or `unknown`, with ant-rdf evidence (path and line or section) for the verdict, and, for `needed by ANT`, what SCAT has or lacks. The candidates are: relations with more than two parties; non-layered edges; case and perspective scoping; waivers; completeness beyond shape conformance; nesting of process machines. Any further gap found is added the same way. | Script: parse the gap table, reject a gap with no verdict or no evidence cell; inspection of each cited ant-rdf location (checkout at the recorded head). |
| R-8 | The narrative question ("is the record type that tells edges base vocabulary or domain vocabulary?") has a recorded finding, with evidence from SCAT (`Narrative` in `scat.ttl`, its uses in `src/scat_tools`) and from ANT (its inscription and perspective records), and says which it is, or that it remains unknown and why. | Inspection: finding present, evidence cited and resolvable (R-4). |
| R-9 | The inputs are covered. The record cites each of `notes/inputs/commonality-review-process-logic.md` (K1-K7, the variation points of its section 3, the four gaps of its section 4), `notes/inputs/trade-study-abstract-vs-fork.md` and `notes/inputs/prior-art-survey.md`, and states for each K1-K7 whether SCAT's code supports it as read. OD-8 (X = X_D x X_P; coupling absent by default) and OD-9 (a lighter ANT process ontology: dry run, review, ethnographer confirms, commit; tiered SHACL severity; append-only waivers) are applied, with the ant-rdf sources for the OD-9 practice cited. The prior art (eBike ESF, CAIE EPO/DSO, dsg-governed-system, gds-core) appears as prior art, tested against the six questions at the end of `prior-art-survey.md`, and is not classified as a pairing. | Inspection: a section for each input; the six questions each answered; a script check that the record names each input file path. |
| R-10 | Every need the record finds outside the mission's goals is written as a proposed amendment candidate (id, need, evidence, which mission item it would touch), not as an amendment, and `MISSION.md` is unchanged. | `git diff` of `MISSION.md` across WP1 is empty; inspection of the candidate list. |
| R-11 | For each physical choice the record touches (storage and the canonical store, conformance engine, serialization), it states a trade-study candidate (alternatives worth studying, with the evidence from SCAT and ANT that bears on the criteria), and records no decision. | Inspection: each such item reads "candidate" and none states a choice; grep the record for decision language on D-6 and the engine. |
| R-12 | The record ends with an input list for the work breakdown: each item names the classification rows, gaps or candidates it comes from, and no item is a work package. | Inspection: every item cites rows or gap ids that exist (script: the ids resolve). |
| R-13 | Terms follow `glossary.yaml` in its senses (mechanism, policy, domain ontology, process ontology, coupling constraint, state space, and the rest). Where the record needs a term the glossary lacks, it lists it as a proposed addition. | Inspection against `glossary.yaml`. |
| R-14 | The scripts of D-3 run from a clean checkout with `uv run` and exit non-zero on any failure of R-1 to R-8, R-12. They are documented as tests of the record, add no dependency to `pyproject.toml` (tools such as rdflib come in through `uv run --with`), and live outside any base code path. | Run them; inspect that nothing outside `docs/` and `work-packages/` is changed (blast radius). |

## Definition of good

<!-- Objective: the direction to push in. Aspirational. -->

- The ACE can plan the whole breakdown from the record alone, without reopening SCAT's code. Each ANT gap is settled by evidence, not argument. Every `mixed` element is split finely enough that no base module is sized by guesswork, and the coupling and policy inventories are complete in the sense that a later grep by the base's R-1 check finds nothing the record did not name.

## Definition of good enough

<!-- Stopping criterion: when met, stop and present for review. Concrete and checkable. -->

- R-1 to R-14 met, with every check script run and its output kept in `WP1-review.md`.
- D-1 to D-4 delivered at their paths, each traced to a goal.
- No gap without a verdict, no policy location unclassified, no module unclassified.
- The unresolved `unknown` verdicts, if any, are listed with what evidence would settle them, and each is routed to the breakdown as a spike or to an amendment candidate.

## Definition of done

<!-- Outer loop: closed only by the supervisor's recorded acceptance. -->

Good enough is met, **no open item remains unresolved**, and the supervisor has accepted the work by the acceptance record above.

## Blast radius

WP1 owns, and changes only:

- `docs/d1-commonality-variability.md`
- `docs/d1-classification.csv`
- `docs/d1-checks/` (the check scripts and their short README)
- `work-packages/WP1-decisions.md`, `work-packages/WP1-review.md`
- its row in `work-packages/INDEX.md`, when it lands

It does not touch `MISSION.md`, `AGENTS.md`, `glossary.yaml` (proposed additions go in the record), any base code, `work-packages/references.md` (WP0's), the scat-tools or ant-rdf checkouts, or `notes/`.

## Agent's defaults

<!-- Details the supervisor didn't state and that don't change whether the work does what they intend. Each is marked *(default)* where it appears. The supervisor approves or changes this list as one decision. -->

- The record lives at `docs/d1-commonality-variability.md` (D-1).
- The classification table is CSV at `docs/d1-classification.csv` with the columns `id, kind, path, lines, class, reason, ref_hash` (D-2, R-1).
- Check scripts live in `docs/d1-checks/`, are Python run with `uv run`, and are tests of the record, not base code (D-3, R-14).
- The classes are `mechanism`, `domain`, `process`, `mixed` (R-1). The record may refine them in prose, but the table uses these four.
- The unit of classification is the module, the TBox class or property, the lifecycle stage and transition (L1-L20), and, within a module classed `mixed`, the function or line range (R-2).
- The counts quoted here (66 modules; 337 lines in `scat.ttl`; nine `requiredFrom` occurrences) are as read from `ae1ba7d` when this scope was drafted; the scripts recompute them (R-2, R-5).
- The R-3 term list is derived by script from `lifecycle.md`, `scat.ttl` and the code, not hand-typed.
- ant-rdf evidence is cited at the recorded `upgrade/5-parity` head (R-7).
- Gap ids are `G-<n>` and amendment candidates `AC-<n>`, so the breakdown can cite them (R-7, R-10, R-12).
- The record is read by the ACE and the PM; no summary document is produced beyond D-1's own opening section.

## Open decisions (for the supervisor)

<!-- Problem-level items only, resolved through the decision loop (`~/.claude/skills/CLAUDE.md`) before the scope gate. When empty, write: "None. Every item was resolved through the decision loop." -->

None. Every item was resolved through the decision loop, except the Agent's defaults list, which goes to the ACE for approval as one item.
