# WP11 — Scope of work: the concept audit

| | |
|---|---|
| **Status** | DRAFT. Approved only by the recorded act below. Nothing in this package is executed before then. |
| **Supervisor (accountable)** | mzargham |
| **Repository** | `DynamicalSystemsGroup/byoo`; this document at `work-packages/WP11-scope-of-work.md`, on `dev` |
| **Approval record** | The ACE's approval under the chief engineer's mandate, quoted with its time in `work-packages/WP11-decisions.md` |
| **Acceptance record** | The ACE's acceptance, quoted with its time in `work-packages/WP11-decisions.md` |

**Terms.** "Three levels", "five parts" and "coupling policies" are used in the sense of `MISSION-2.md` (the abstract base; a concrete class with its five parts; a deployed instance). The first mission's terms are read from `glossary.yaml` as history. G, D and R ids are local to this document; "mission R-n" is `MISSION-2.md`'s.

## Purpose

Mission 2 refactors byoo to a thinner design, and must show that it ends smaller and simpler than M3 (mission G8, R-12). Before the architecture is drawn (WP13), each concept the base holds today needs a verdict and a reason, the package's layout and documentation need a measured gap list against the Scientific Python Development Guide, and the simplicity bar needs a script that measures it. The outcome is D-1's audit record, the layout check, and one counting tool, all from reading the base at M3 and changing none of it.

## Goals

- **G1. Every concept has a verdict.** Each concept of today's base is **kept** in the base, made a **block** (a thin reusable piece inside the base or beside it), **moved out** (to a concrete class's part, a coupling policy, a representation package or the surface), or **removed**, with its reason. Each verdict names where it lands among the three levels and the five parts with their coupling policies.
- **G2. The layout and documentation are checked against the guide.** Each gap against mission R-15 is recorded, not fixed.
- **G3. The simplicity bar is measurable.** One script counts what mission R-12 counts, and reproduces the M3 figures.

## Non-goals

- Any change under `src/byoo`, `packages/`, `docs/` or `pyproject.toml` (mission R-13). Fixes of the layout gaps, the docstring lint, the documentation build and CI: phase 4.
- The architecture, the coupling analysis and the interface contracts (WP13, WP14); a verdict says where a concept goes, not how the new design is built.
- Trade studies and tool choices (WP15). A verdict never names a tool as a reason.
- The one-page index of research records (the ACE's, with D-1); the catalogue outlines (WP12); the spikes (WP10).
- Auditing `packages/scat-tools/` beyond its process module: it is SCAT's history, kept because its tests read it.

## Deliverables

| ID | Deliverable | Serves |
|---|---|---|
| D-1 | `notes/mission-2/research/concept-audit.md`: the concept list with its sources, then one row per concept (id, concept, where it lives today, verdict, level and part, reason), a summary count by verdict, and the M3 baseline figures from D-3 | G1, G3 |
| D-2 | `notes/mission-2/research/spdg-check.md`: each criterion of mission R-15 and the guide's layout and documentation practice, with the finding, the evidence and a gap flag; a closing list of gaps with the phase-4 fix each implies | G2 |
| D-3 | `scripts/count_core.py`: prints the `.py` line count under `src/byoo`, the core runtime dependencies, and the line count of each process entry's process module, for the working tree or for a given git ref | G3 |
| D-4 | `tests/scripts/test_count_core.py`: runs D-3 at `5dc1b1a0` and asserts the M3 numbers | G3 |

## Requirements

| ID | Requirement | Checked by |
|---|---|---|
| R-1 | **Complete list.** The audit's concept list is generated from stated sources: every module under `src/byoo` and each name in a module's `__all__` or `__init__`; every first-mission term of `glossary.yaml`; every element id of the four contracts under `docs/contracts/` (PC, DC, CC, AX). Each source item maps to a concept row or is listed as folded into one | A reviewer runs the stated listing commands and finds no item unmapped; the audit's own table of source to concept rows |
| R-2 | **Every row complete.** Each concept has exactly one verdict from the four, a level and part from the mission's design, and a reason of one or two sentences that cites a mission goal or requirement, or a measured fact | Inspection of the table; a script-free check that no cell is empty |
| R-3 | **Verdicts agree with the design.** None contradicts `MISSION-2.md` (for example, no domain content kept in the base, no concept removed that a mission requirement needs, no concept kept that the mission calls out of scope) | The reviewer reads the table against `MISSION-2.md`; contradictions are listed with their reconciliation or the row is changed |
| R-4 | **Dispositions are not designs.** No row decides a physical choice that mission R-13 reserves for a trade study | Inspection |
| R-5 | **The count reproduces M3.** `scripts/count_core.py` at `5dc1b1a0` reports 14,998 `.py` lines under `src/byoo`, the two core runtime dependencies (`pyshacl`, `rdflib`), and 258, 255 and 358 lines for the agentic, light and heavy process modules (`packages/agentic-entry/.../process.py`, `packages/ant-entry/.../process.py`, `packages/scat-tools/.../process/instance.py`) | `uv run pytest tests/scripts -q` |
| R-6 | **The count runs on the tree and on a ref.** It reads the working tree by default and a git ref by option, standard library only, and exits non-zero with a message on a missing ref or path | The test; a run by hand on the tree |
| R-7 | **The count is one definition.** The line count is newline count (`wc -l`), the same measure that gave M3's figures; the process modules are listed in one table in the script, so that phase 7 changes one place | Inspection |
| R-8 | **The guide check is evidenced.** Each finding in D-2 cites a path, a command and its output or a section of the guide; each gap is a flag, and each criterion of mission R-15 appears (src layout, `pyproject.toml` metadata, public API apart from private modules, NumPy docstrings, a local documentation build with a reference from the docstrings) | Inspection against mission R-15; the commands re-run |
| R-9 | **Read-only on the base (mission R-13).** Only the four deliverable paths are written; the base, the packages and the contracts have no diff | `git diff --name-only <head before>..<head after>` lists the four paths and nothing else (in particular nothing under `src/`) |
| R-10 | **Checks and house rules.** `scripts/check.sh` exits 0; the script and test pass `ruff` lint and format; no private source is read; no AI attribution | `scripts/check.sh`; `uv run --frozen ruff format --check` on D-3 and D-4 |

## Definition of good

- The audit reads as the reasoned first draft of the logical architecture: a reader sees from the summary count where the 14,998 lines go (kept, blocked, moved, removed) and which concepts carry the weight, and WP13 starts from it without re-reading the base.
- The guide check is short, specific and ordered by the phase-4 work it implies.

## Definition of good enough

- R-1 to R-10 are met, each check run and its output noted in the records or in `WP11-decisions.md`.
- Every verdict has a reason; every gap is flagged; the count test is green on the tree and on the ref.

## Definition of done

Good enough is met, **no open item remains unresolved**, and the supervisor has accepted the work by the acceptance record above.

## Agent's defaults

1. **The concept list** *(default)* has three sources: the base's modules and public names (`src/byoo`, 67 `.py` files; `__all__` and `__init__` exports), the first mission's terms (`glossary.yaml`) and the contract elements (`docs/contracts/`). Where several source items are one concept they fold into one row, listed. Concepts the base lacks but the design adds belong to WP13, not here.
2. **Grain** *(default)*: a concept is a cluster a class author or operator could name (for example "the stage machine", "the waiver", "the record store"), about 40 to 80 rows; a module is not a concept by itself, and neither is a helper.
3. **Verdict vocabulary** *(default)*: kept, block, moved out (with its destination named: a part, a coupling policy, a representation package or the surface), removed. A row may state a dependency on another row.
4. **Where the audit stops**: it reads `packages/` only to learn what each concept does for the entries, and the process modules for R-5.
5. **The count script** *(default)* is `scripts/count_core.py`, standard library only; core runtime dependencies are `[project].dependencies` of the root `pyproject.toml` at the ref; output is plain lines, with `--ref REF` and `--json`; representation packages' lines are reported beside it as mission R-12 asks. Its test is `tests/scripts/test_count_core.py`, skipped with a stated reason where the ref is missing (a shallow clone).
6. **The guide's criteria** *(default)* are read from mission R-15 and the Scientific Python Development Guide's pages on layout, packaging, style, docs and the docstring lint; the guide is cited by page, and a gap is a finding, never a fix. The documentation build is checked by reading what exists (no `mkdocs.yml` today) and not by installing a tool.
7. **Where the work runs**: one performer for D-1, one for D-3 to D-4, D-2 either; the reviewer reads in a fresh context.

## Open decisions (for the supervisor)

None. Every item was resolved through the decision loop.

## Blast radius

Writes, and nothing else:

- `notes/mission-2/research/concept-audit.md`
- `notes/mission-2/research/spdg-check.md`
- `scripts/count_core.py`
- `tests/scripts/test_count_core.py`

Only reads: `src/byoo`, `packages/*` (process modules and `pyproject.toml` files), `glossary.yaml`, `docs/contracts/`, `docs/`, `pyproject.toml`, `MISSION-2.md`, `MISSION-2-primer.md`, `notes/architecture-practice.md`, git history at `5dc1b1a0`. Nothing under `src/`. It adds the new folder `tests/scripts/`, which lands in shard `s4-rest` without a change to `scripts/shards.py`.
