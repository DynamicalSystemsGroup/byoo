# Mission 2 research record (D-1): index

D-1 is the research record: the seven research spikes (WP10), the concept audit and the count script (WP11), and the catalogue outlined as classes (WP12). All three packages were accepted by the ACE on 25 Dec 2026 (`work-packages/WP10-decisions.md`, `WP11-decisions.md`, `WP12-decisions.md`). This page is the way in. Each record ends in what byoo takes from it and what it leaves.

The records predate the chief engineer's directions 55 to 57 (`notes/inputs/next-mission-directions.md`). Those directions aim Mission 2 at a minimum viable product, supersede the first mission, and hold the core as small as it can be made, with the examples doing double duty as test fixtures and demonstrations. Where a record's "takes" assumes the first mission's behaviour is preserved, or that every example is rebuilt, WP13 weighs it against those directions.

## The research spikes (WP10)

| Record | Question | What byoo takes, in one line | Feeds (main items of its Feeds section) |
|---|---|---|---|
| [RS1](RS1-flexo-sysml.md) | Flexo MMS and SysML v2 tooling | A thin REST client of the OMG API: reads at a commit, one commit per write, the branch head as the outside-change signal. No young client or JVM library as a core dependency | D-2, D-4, D-6, G3 |
| [RS2](RS2-sqlite-mongodb.md) | SQLite and MongoDB as stores | SQLite through the standard library, with a version column and `data_version` as the change signal. MongoDB through PyMongo, as an optional package outside the core | D-2, D-4, D-6, G3 |
| [RS3](RS3-oracle-interfaces.md) | Oracle interfaces | A batch of states in, a row of named losses out, `(n_states, k)`. A structural protocol with assembly checks, and a declared, serialisable metric next to its callable | D-2, D-4, G4 |
| [RS4](RS4-event-logs.md) | Large event logs | Candidates only: JSON Lines partitioned by date and case, one writer per file, and an envelope shaped like CloudEvents. The format and store choice belongs to D-2 and D-4 | D-2, D-4, G5, R-9 |
| [RS5](RS5-mcp-images.md) | MCP servers and container images | The SDK's low-level server, with its tool catalogue rendered from the class's declarations. Typed refusals as results, and role-filtered tool lists. A read-only, non-root image for local builds | D-2, D-4, D-5, R-2 |
| [RS6](RS6-mission-twin.md) | The fit with DSG's mission-twin work | byoo as a candidate SOP part behind four seams, with no change to byoo. State is derived from records, and sources keep their authority | D-2, D-4 |
| [RS7](RS7-rbac-authority.md) | Role-based access control and the upstream authority | The NIST core model as the role policy's contract. The role check is a pure function run beside the state check. A verified claim goes in and roles come out, with a file standing in for the authority in tests | D-2, D-4, G9 |

## The concept audit and the count script (WP11)

- [`concept-audit.md`](concept-audit.md) sorts the 83 concepts of the first mission's base (14,998 lines in `src/byoo` at `5dc1b1a0`, M3). Each concept is kept (18 rows, 25%), made a block (20 rows, 43%), moved out (35 rows, 27%) or removed (10 rows, 5%), each with its reason.
- [`spdg-check.md`](spdg-check.md) checks the layout against the Scientific Python Development Guide.
- [`governance-lessons-sourcecred.md`](governance-lessons-sourcecred.md) reads SourceCred's ethnography and its 2019 research report for lessons on governing a game encoded as code (27 Dec 2026).
- [`dsg-blog.md`](dsg-blog.md) indexes the 13 articles of the Dynamical Systems Group blog, with notes on each and a synthesis for presenting byoo's roles and governance (27 Dec 2026).
- `scripts/count_core.py` measures R-12: core lines, core runtime dependencies and the process entries, on the working tree or at a ref.
- For WP13: the verdicts that directions 55 to 57 put in question, listed in `work-packages/WP11-review.md`. They cover SCAT preservation, the dropped D-9, where blocks sit under a small core, and R-12's entry table.

## The catalogue outlined as classes (WP12)

- [`catalogue/`](catalogue/) outlines each of the sixteen catalogued systems and the first mission's three pairings as a concrete byoo class. Each outline gives the five parts, the six coupling policies, persistence points, surface and misfits, abstracted.
- [`catalogue/summary.md`](catalogue/summary.md) groups the misfits and ends in "Lessons for WP13". Its points:
  - a gate on observed state is a process–domain guard;
  - several systems can share one domain ontology;
  - outside change is expected, not a misfit;
  - AICC loops sit inside lifecycle stages.
