> Read-only audit of 27 Dec 2026, input to `work-packages/MISSION-2-closing-plan.md`. Where the two differ (the timing of the pruning, moving versus deleting `docs/`), the plan governs.

# Documentation survey and proposed site (read-only survey, 27 Dec 2026)

## 1. What exists

**No byoo `mkdocs.yml`.** The only one is `packages/scat-tools/mkdocs.yml`, SCAT's own site. `pyproject.toml` has no `docs` dependency group and no ruff `D` rules, so R-15's lint and strict build are unbuilt. The house-style pattern to copy is `knowledgecomplex/mkdocs.yml`: Material, plus mkdocstrings with `docstring_style: numpy`.

**`docs/` (29 entries): only `images/` is current.**

| Entry | Status |
|---|---|
| `images/` (abstraction-levels, action-arena, dependency-structure SVGs) | **Current** (used by README and MISSION-2) |
| `guide/` (README, agentic, author, heavy, light, operator, user) | First mission (0.1.0), bannered "Superseded". Shape is reusable: getting-started per kind, user, author, operator (now custodian). Tests read README, user, author |
| `reference/` (generate.py, ant, generic, scat) | First mission, generated from `describe`; `scat.md` SCAT-specific. The generate-and-diff pattern is reusable |
| `contracts/`, `architecture/` | First mission (WP3/WP7 contracts, logical note, trace); tests read `assembly-checks.md` |
| `mechanics/` (shapes, locality) | First mission; "adding a process is writing data" is reusable as explanation |
| `records-store.md`, `records-measurements.md` | First mission (records store); tests read |
| `agentic/`, `ant/`, `glossary/`, `registry/` | First mission, per-entry records; ANT and glossary are example material |
| `surface/`, `release/`, `user-testing/` | First mission; release runbook, personas and scenarios can inform custodian and tutorial pages |
| `trade-studies/`, `d1-*` (7 entries), `recommended-future-work.md` | First mission design records |
| `coupling-build.*`, `domain-rules.*`, `d6-converter-readout.md`, `rule-form/` | First mission, **SCAT-specific** |

**`README.md`**: current framing (base, class, instance, five parts), but it predates the planes-and-sockets terms. It seeds Home.

**`notes/directions/`**: `views-and-reporting.md` (current; feeds command reporting); `undertext-capture.md` (superseded terms; a possible tracking fill); `corpus-catalogue.md` (an example candidate); `README.md` (the index).

**`notes/architecture-practice.md`**: current; it feeds the "levels of architecture" explanation.

**The current material is outside `docs/`**: `notes/mission-2/*`, with SVG and Mermaid figures, `glossary.yaml` and `requirements.yaml`, and `physical/interface-standards.md`.

**Requirements.** R-15: NumPy docstrings on the whole public API, a ruff pydocstyle lint, a strict build in CI. D-8/G6: guides from writing a class to two instances and their use, plus the API reference. G7/R-11: the examples test and teach. R-14: the guides run as tests. Constraints: Diátaxis; first-mission records leave `docs/`. Phase 4 sets up MkDocs; phase 6 writes the guides. Publishing (#32) is out of scope.

## 2. Proposed site (Diátaxis)

Audiences: **D** game designer (primary), **C** command, **K** custodian, **O** operator.

```
Home
Tutorials
  1. Your first game
  2. Add roles, metrics and tracking
  3. Reconfigure and compare
How-to guides
  Game design: domain socket · process socket · roles · metrics · tracking ·
               coupling policy · instruments · test a fill · two instances ·
               validate and calibrate
  Command:     goals and resources · reading reports
  Custodian:   deploy an instance · logging and storage · identity authority ·
               security and backup
  Operator:    playing through MCP · playing from the command line
Explanation
  Reference architecture: four planes · sockets and contracts · base, class, instance ·
  cooperative control and potential games · contexts of use · levels of architecture ·
  design records
Examples (gallery)
Reference
  API · socket contracts · CLI · MCP tools · glossary · requirements trace · standards map
```

| Page | Purpose; audience | Fed by | Generated? |
|---|---|---|---|
| Home | What byoo is (a chip with drop-in sockets), who it serves, install; all | README, `images/` | No |
| T1 Your first game | Fill the two required sockets, run against simulated instruments, play a step; D | 0.1.0 getting-started guides (shape) | Example code |
| T2 Roles, metrics, tracking | Add the primary sockets to T1's game; D | `guide/author.md` | Example code |
| T3 Reconfigure and compare | Change a fill, run two instances, compare metrics; D | `registry/matrix.md` idea | Example code |
| How-to: each socket, coupling | Contract, standard, minimal fill, check suite; D | interface-standards, `contracts/`, `mechanics/shapes.md` | Contract tables |
| How-to: instruments | Wire sensors, actuators and oracles; D, K | logical boundaries, `crew-stations.md` | No |
| How-to: test, validate, calibrate | `byoo.testing` checks; keeping the game calibrated; D | interface-standards | No |
| How-to: command (2) | Give goals and resources; read reporting; C | `views-and-reporting.md`, action-arena figure | No |
| How-to: custodian (4) | Hosting, log stores, identity, backup; K | `guide/operator.md`, `release/runbook.md`, `physical/deployment.md` | No |
| How-to: operator (2) | Admissible actions, guidance, acting; O | `guide/user.md` | No |
| Explanation: planes, sockets, levels | Reference architecture; two-level contracts; base, class, instance; D, C, K | MISSION-2, primer, `architecture-practice.md` | Figures |
| Explanation: potential games | The control and game theory behind the step and metrics; D | primer, `functional/spec.md`, `resolution.mmd` | Mermaid |
| Explanation: contexts of use | Simulation, training, agentic operators, accountability; no mode in code; all | 27 Dec decisions | No |
| Examples | One page per example case, its features and use mode; D | example cases list | Yes |
| Reference: API | Every public module of `byoo`; D, K | docstrings | mkdocstrings |
| Reference: socket contracts | Each socket's protocol, invariants and version | `spec/logical/`, contracts | Generated from the spec |
| Reference: CLI, MCP | Commands and tools | surface `describe`, `reference/generate.py` pattern | Generated |
| Reference: glossary | Terms (planes, sockets, roles) | `glossary.yaml` (functional, logical) | Generated |
| Reference: requirements trace | Requirement → test → page | `requirements.yaml`, `physical/trace.md` | Generated |
| Reference: standards map | Socket → standard (RDF/SHACL, SCXML, Casbin, CloudEvents, MCP) | interface-standards | No |

## 3. Minimum first release, and later

**Minimum:** Home; T1; the five socket how-tos and "two instances"; custodian deploy; operator MCP; explanations of planes and sockets, the three levels and contexts of use; reference for the API, socket contracts and glossary. This covers D-8 and R-14.

**Later:** T2 and T3; the command pages; coupling, instruments and calibration how-tos; the potential-games explanation; the CLI/MCP and requirements-trace generators; the full example gallery; versioned docs (mike); publishing (#32).

**Housekeeping first:** move every first-mission entry except `images/` to `notes/mission-1/`, updating the tests that read them. Their relative links outside `docs/` would break a strict build.

## 4. Build and check requirements

- **Strict build.** `mkdocs build --strict` in `scripts/check.sh --full` and CI; tooling in a `docs` dependency group, never at runtime.
- **Link check.** Internal links and anchors by the strict build (`validation` anchors: warn); external by lychee at merge gates.
- **Docstring coverage.** Ruff `D` with `convention = "numpy"` over the public `src/byoo`; `interrogate --fail-under 100` or a griffe check. Neither is configured.
- **Examples as tests.** The examples live under `examples/` and run under pytest. Pages embed them with `pymdownx.snippets`, so the code shown is the code tested. `pytest-markdown-docs` runs the inline blocks, and the guides run end to end through the command and MCP (R-14). mkdocs-gallery comes later, for plots.
- **Generated pages.** The glossary, requirements trace, contracts and CLI/MCP pages come from `mkdocs-gen-files`, or from scripts with byte-for-byte tests (the `reference/generate.py` pattern). Mermaid renders through superfences.
