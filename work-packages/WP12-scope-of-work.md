# WP12 — Scope of work: the catalogue outlines

| | |
|---|---|
| **Status** | DRAFT. Approved only by the recorded act below. Nothing in this package is executed before then. |
| **Supervisor (accountable)** | mzargham |
| **Repository** | `DynamicalSystemsGroup/byoo`; this document at `work-packages/WP12-scope-of-work.md` |
| **Approval record** | The ACE's approval under the chief engineer's mandate, quoted with its time in `work-packages/WP12-decisions.md` |
| **Acceptance record** | The ACE's acceptance, quoted with its time in `work-packages/WP12-decisions.md` |
| **Precondition** | `MISSION-2.md` approved (25 Dec 2026, 13:44). Reads the base and the first mission's entries; writes nothing under `src/byoo` (R-13). |

Terms are `MISSION-2.md`'s: the five parts (domain ontology, process ontology, metric vector, logging policy, role policy), the coupling policies, persistence points, the surface. The six couplings are those of `notes/mission-2/architecture/coupling-hypothesis.md`, a hypothesis WP13 will test.

## Purpose

The catalogue is the test of generality (R-13): each catalogued system should be expressible as a concrete class, checked on paper before any code changes. This package writes those outlines, in one fixed form, so that WP14 can check every one for fit against the interface contracts, and so that WP13's coupling analysis and WP16's prototypes have concrete cases. D-1 carries the outlines.

## Goals

- **G1. One outline form.** The same for every system, short enough to read in a few minutes, fixed so that outlines compare and misfits show.
- **G2. Every catalogued system outlined.** The sixteen systems of the prior-art index's "Ad hoc instances" table, each as a concrete class.
- **G3. The existing examples outlined.** The first mission's process and domain entries, as the classes Mission 2 rebuilds (G7).
- **G4. Confidential by construction.** Private systems appear by domain only; nothing private is read or committed.
- **G5. Misfits surfaced, not smoothed.** Each outline names what the form cannot express, so WP14 resolves it in the contracts or declares it out of scope.

## Non-goals

- Building, prototyping or testing any class (WP16, D-6, D-7), or writing a coupling or contract (WP13, WP14).
- Resolving a misfit: an outline names it; WP14 decides.
- Reading any private repository or vault, or quoting any private source. Outlines come from the prior-art index's public descriptions and the public sources it names.
- The research spikes (WP10), the concept audit (WP11) and the D-1 index (the ACE writes it).
- Any change to `src/byoo`, to the first mission's packages, or to any file outside the blast radius.

## The outline form *(default)*

One file per system, the same headings in the same order:

1. **System.** Name (domain only if private), public or private, and the public sources used.
2. **Domain ontology.** Kinds of fact, each with its authoritative system (one authority per kind), and whether byoo reads, writes or only observes it.
3. **Process ontology.** Stages, steps, actions, guards, re-entry loops; where AICC sits and between whom.
4. **Metric vector.** The losses and their oracles, or "empty" with the reason.
5. **Logging policy.** What triggers a log and what is logged.
6. **Role policy.** The roles, and where the identity and role authority sits.
7. **Couplings.** One line each for the six: role–process, process–domain, domain–metric, process–metric, process–logging, domain–logging; "none" where none is needed.
8. **Persistence points.** Where each kind of fact, event and attestation lives, and what a refused confirm leaves.
9. **Surface.** The operator's view and the MCP and command line operations.
10. **Misfits.** Anything the outline cannot express in these parts and couplings; "none" only when checked.

## Deliverables

| ID | Deliverable | Serves |
|---|---|---|
| D-1 | The outline form, stated once at the head of the summary, and a template file `notes/mission-2/research/catalogue/_form.md` | G1 |
| D-2 | Sixteen outlines, one file per system, `notes/mission-2/research/catalogue/<slug>.md` | G2, G4, G5 |
| D-3 | Outlines of the existing examples (below), same folder | G3, G5 |
| D-4 | `notes/mission-2/research/catalogue/summary.md`: one page, one row per outline (system, process shape, metric vector empty or not, persistence points, misfits), and the misfits gathered, grouped by the part or coupling they strain | G1, G5 |

## What is outlined

- **The sixteen systems** *(default: the prior-art index's table, by its rows)*: social media engagement; social media and brand; technology readiness documentation; glossaries; letters of support; requirements traceability; service delivery and portfolio; AI evaluation (the OB-CAIE pattern); civic claims; policy and eligibility; contracts and operations; shared pipelines; document assurance; governed work; games and education; work packages.
- **The existing examples** *(default)*: listed from `docs/registry/registry.md`, the first mission's three processes (`heavy`, `light`, `agentic`) and three domains (`scat`, `ant`, `glossary`) as the three installed pairings with their couplings (`scat`, `ant`, `agentic-glossary`), each outlined as a class; `heavy-glossary` is noted in the glossary outline, not given its own. The DEER pattern is outlined under requirements traceability, its public source being the ADCS demo.
- **Governed work** is the heavy runtime byoo is not. It is outlined for what byoo would sit beside (its misfit line states the custodian level is out of scope), not as a class to build.

## Requirements

| ID | Requirement | Checked by |
|---|---|---|
| R-1 | Every outline has all ten headings in the stated order, none empty | A script or `grep` over the folder listing each file's headings against `_form.md`; the reviewer runs it |
| R-2 | Sixteen catalogue files and the existing examples' files exist, one per system, and the summary has a row for each | `ls` against the lists above; the row count |
| R-3 | Each outline names one authority per kind of fact, the persistence points, and the surface | Reviewer reads each against headings 2, 8 and 9 |
| R-4 | Misfits are named, each with the part or coupling it strains; "none" is justified in a line | Reviewer reads heading 10; the summary's grouped list equals the union of the outlines' lines |
| R-5 | Private systems appear by domain only, as the prior-art index has them; no name, path, quote or detail beyond the index's description; every source cited is public | Reviewer greps for the repositories the index marks private and for quoted passages; "none opened" for `dsg-ant-private` stated in the PM's report |
| R-6 | Outlines use Mission 2's terms in their `MISSION-2.md` sense and add no concept the scope lacks; a need for one is a misfit | Reviewer reads against `MISSION-2.md` |
| R-7 | Blast radius kept | `git diff --name-only` lists only paths under the folder below |

## Units *(default)*

Small and parallel, one file set each, none above about 600 lines:

| Unit | Outlines |
|---|---|
| C0 | `_form.md` (first; the others wait on it) |
| C1 | social media engagement; social media and brand; technology readiness; glossaries |
| C2 | letters of support; requirements traceability (with DEER); service delivery and portfolio; AI evaluation |
| C3 | civic claims; policy and eligibility; contracts and operations; shared pipelines |
| C4 | document assurance; governed work; games and education; work packages |
| C5 | the three existing pairings |
| C6 | `summary.md` (last; reads all) |

## Blast radius

Writes only under `notes/mission-2/research/catalogue/`: one file per outline, `_form.md` and `summary.md`. Reads only `MISSION-2.md`, `MISSION-2-prior-art.md`, the primer, `notes/mission-2/architecture/coupling-hypothesis.md`, `docs/registry/registry.md`, the first mission's entry packages under `packages/`, and public sources the index names. Reads nothing in `dsg-ant-private`.

## Definition of good

- A reader sees at a glance, per system, how the five parts and six couplings carry it and where they do not; WP14 can check fit from the files alone; the misfits grouped in the summary point straight at the contracts that must change.

## Definition of good enough

- R-1 to R-7 met, each check run and its output kept in the PM's report; the ACE has read the summary.

## Definition of done

Good enough is met, **no open item remains unresolved**, and the supervisor has accepted the work by the acceptance record above.

## Agent's defaults

The ACE's approval of this list is one item.

1. The ten-heading form and the file layout above.
2. The sixteen systems are the index's table rows; the existing examples are the registry's three pairings.
3. Units C0 to C6; two to four outlines each.
4. A system's outline records the public sources used; where the index's description is all there is, the outline says so and is as thin as the description.
5. Slugs are lower-case, hyphenated domain names (for example `letters-of-support.md`).
6. The couplings heading follows the hypothesis's six; if WP13 changes that set, WP14's fit check refreshes heading 7 of each outline, and WP12 is not reopened.

## Open decisions (for the supervisor)

None. Every item is a default above.
