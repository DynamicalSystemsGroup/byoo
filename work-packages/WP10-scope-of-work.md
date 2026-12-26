# WP10: Scope of work: research spikes RS1 to RS7 (phase 1, part of D-1)

| | |
|---|---|
| **Status** | DRAFT |
| **Supervisor (accountable)** | mzargham |
| **Repository** | `DynamicalSystemsGroup/byoo`; this document at `work-packages/WP10-scope-of-work.md` |
| **Approval record** | The ACE's approval under the chief engineer's mandate, quoted with its time in `work-packages/WP10-decisions.md` |
| **Acceptance record** | The ACE's acceptance, quoted with its time in the same file |
| **Governing documents** | `MISSION-2.md` governs; `work-packages/MISSION-2-breakdown.md` (phase 1, WP10) plans; `MISSION-2-prior-art.md` and `MISSION-2-primer.md` inform |

Ids G, D, R are Mission 2's (`MISSION-2.md`); WP10 adds only its own deliverable and requirement ids.

## Purpose

Mission 2's hard-to-undo choices (the representations, the log formats, oracle and authority interfaces, packaging) are
made by trade studies, and a trade study needs evidence first. WP10 answers the seven research questions of the
breakdown, each as a short record that ends in what byoo takes and what it leaves. It changes nothing in the base.

## Goals

- **G-A. Evidence for D-2 and D-4.** Each question answered from cited sources, so that WP13's architecture trade
  studies and D-4's component trade studies start from facts.
- **G-B. A fixed form.** Seven records of one shape, each readable alone and each mapped to the Mission 2 goals and the
  later studies it feeds, so that the ACE's one-page index (D-1) can be written from them.
- **G-C. The base untouched (R-13).** No change under `src/`, `packages/` or `tests/`.

## Non-goals

- **The one-page index of D-1** under `notes/mission-2/research/`: written by the ACE, outside this package.
- **The concept audit and the catalogue outlines** (WP11, WP12), **the trade studies** (WP13 and later) and any
  choice of tool: a record says what it learned and what byoo might take, and decides nothing.
- **Code, prototypes and dependencies** committed anywhere: prototypes are D-4's.
- **Opening `/Users/z/Documents/GitHub/dsg-ant-private`**: no unit opens it unless the ACE rules otherwise.

## Deliverables (each a Markdown record at a path, traced to a goal)

| ID | Question, as the breakdown states it | Path | Serves |
|---|---|---|---|
| RS1 | Flexo MMS and SysML v2 tooling: reading, writing and versioning a model from Python; what an outside change looks like | `notes/mission-2/research/RS1-flexo-sysml.md` | G-A, G-B |
| RS2 | SQLite and MongoDB: access from Python, change detection, what a store interface must cover; the dependency cost of each | `notes/mission-2/research/RS2-sqlite-mongodb.md` | G-A, G-B |
| RS3 | Oracle interfaces: data-science pipeline conventions (batch in, row of losses out), type checks, conditioning maps as tradespace declares them | `notes/mission-2/research/RS3-oracle-interfaces.md` | G-A, G-B |
| RS4 | Logging practice for large event logs: structured events, JSON Lines, columnar and table formats, partitioning, compaction, retention | `notes/mission-2/research/RS4-event-logs.md` | G-A, G-B |
| RS5 | MCP servers: the SDK's server patterns, serving one concrete class, packaging as a container image with a local build | `notes/mission-2/research/RS5-mcp-images.md` | G-A, G-B |
| RS6 | The fit with DSG's mission-twin work (private sources as listed in its brief, read and never committed; the record abstracted): byoo as the SOP part of a twin | `notes/mission-2/research/RS6-mission-twin.md` | G-A, G-B |
| RS7 | Role-based access control with identity and roles from an upstream authority: the NIST core model; the MCP authorization specification and the subject it provides; standard claims and groups for roles (OpenID Connect, SCIM); maintained Python libraries that implement core RBAC; what the first mission's bindings already do; what stands as the actor's credential over stdio and the command line | `notes/mission-2/research/RS7-rbac-authority.md` | G-A, G-B |

Feeds (stated in each record): RS1 and RS2, G3 and R-6, D-2's domain-interface study and D-4's tool studies; RS3, G4
and R-7, D-2's oracle study; RS4, G5 and R-9, D-2's logging-form study and D-4's log-format study; RS5, G1, G6 and
R-2, D-2's MCP and image study; RS6, G1, G3 and G5, D-2's coupling analysis; RS7, G9 and R-16, D-2's role-policy and
authority-interface study.

## Requirements

| ID | Requirement | Checked by |
|---|---|---|
| R-A | Each record answers its question as the table states it, in the shape: question; findings; sources; what byoo takes, what it leaves | A reviewer reads each against its row |
| R-B | Every claim a trade study might lean on cites a source by link or path; no claim stands on memory | A fresh reviewer follows each citation and checks the claim against it |
| R-C | Each record ends in "what byoo takes, what it leaves", and names the Mission 2 goals (G1 to G9) and the later studies (D-2, D-4) it feeds | `grep` for the heading and the two lines in each file |
| R-D | The base is read only (R-13) | `git diff --stat` shows only `notes/mission-2/research/RS1-*.md` to `RS7-*.md`; no change to `pyproject.toml`, `uv.lock` or any dependency list |
| R-E | RS6 is abstracted: domain-level wording, no names of private systems, nothing borrowed verbatim; its private sources are read for understanding only, are listed in its unit brief (kept outside the repository, never committed), and are not named or linked in the record | The reviewer's read; a search of the record for the brief's names |
| R-F | Reference clones outside byoo are read by file reads only; `dsg-ant-private` is never opened | Each unit's report states what it opened |
| R-G | Each record fits its length bound *(default)* | Line count, inspected |

## Definition of good

Each record settles its question well enough that the architecture trade study reads it instead of repeating the
research, and shows where the sources disagree or are thin.

## Definition of good enough

R-A to R-G are met for all seven records, each reviewed fresh and its findings fixed forward, and the ACE has what it
needs for the D-1 index.

## Definition of done

Good enough, and the ACE's acceptance quoted with its time in `work-packages/WP10-decisions.md`.

## Blast radius

**Writes:** `notes/mission-2/research/RS1-*.md` to `RS7-*.md` (the seven paths above) and nothing else. The one-page
index of D-1 in the same folder is the ACE's and is outside this package. The unit briefs and any review notes belong to
the PM's board and `work-packages/briefs/`, not to this package's deliverables.
**Reads only:** the repository, the prior-art index and primer, the first mission's bindings under `packages/`, public
documentation and standards, and the reference clones (by file reads). **Never opened:** `dsg-ant-private`.

## Agent's defaults

1. **Read only on the base (R-13).** No change under `src/`, `packages/` or `tests/`; no dependency added. A spike that
   runs code does it in a throwaway scratch folder outside the repository, and no code is committed. *(default)*
2. **Length.** Each record is 2 to 4 pages (about 60 to 150 lines), the sources in a closing list. *(default)*
3. **Parallel units.** One researcher per RS, one file each, run in parallel; one fresh reviewer per record, who checks
   its sources and claims. *(default)*
4. **RS6's sources.** RS6 works from the prior-art index's abstraction of DSG's mission-twin work and from the sources
   the ACE lists in RS6's unit brief; `dsg-ant-private` stays closed. *(default)*
5. **Private material.** Read for understanding only; whatever is borrowed is abstracted and synthetic; the repository is
   public. *(default)*
6. **Terms.** Mission 2's terms in their `MISSION-2.md` sense; the first mission's `glossary.yaml` is not used. *(default)*

## Open decisions

None. If RS6 proves unanswerable without `dsg-ant-private`, its researcher stops and reports to the PM, who asks the
ACE; no unit opens it otherwise.
