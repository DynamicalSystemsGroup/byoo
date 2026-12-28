# The documentation site's scope: audiences, pages and first release

A design input to Mission 3's phase 6, written in the approved glossary's words (`notes/mission-2/glossary-draft.md`). It is read by `tests/scripts/test_documentation_scope.py`, which fails on the faults named in section 4. Its form is fixed: the tree of section 3, the page table of section 4 and the list and coverage table of section 6 are read by that test, and the other sections are prose.

## 1. Purpose and status

This record is the input to phase 6's opening sprint. It lays out the documentation site's information architecture for the four audiences of mission goal G9 (designers, players, governance and the custodian): which pages there are, in which of the four quadrants (tutorial, how-to guide, explanation, reference), what feeds each, which are generated, in which phase each is written, and which belong to the first release. The sprint's own design is recorded in the mission's D-6 and D-12, extended; this record is not that design. It configures nothing, writes no page and no generator, and chooses no tool beyond the mission's MkDocs, Material and mkdocstrings (R-14): any other tool is a trade study of the sprint (R-18).

Status: sections 1 to 4 and 6 are written. Sections 5 and 7 to 10 are placeholders, headed and marked U1, for the concept map, what is generated and from what, the build checks, the sources that move and the sprint's questions. The pages and their sources stand at the repository as it is today: Mission 3's own records (the corrected contracts, the base, the examples) do not exist yet, so a source that does not exist is named by the phase that writes it, `phase 3` to `phase 6`, and the test checks that a path named does exist.

**What it was read from.**
- `MISSION-3.md` (G9, D-4, D-9, R-11, R-14, R-18 to R-21, D-13); `work-packages/WP21-scope-of-work.md` and its defaults.
- `work-packages/MISSION-2-closing-plan.md`, section 1 (the 18 concepts) and section 2 (the example cases); `work-packages/WP19-carve-list.md`, "Hand-off to the documentation".
- `notes/mission-2/audits/docs.md`, Mission 2's survey of the documentation and its proposed site. It is written in older words: its "operator" is today's player and its "command" is governance. It is recast here, not copied.
- The approved glossary, sections 1 to 6 for the audiences and sections 8 and 9 for the words to avoid and the names retired; its crosswalk (`notes/mission-2/crosswalk/`).
- The design records and the specification: `notes/mission-2/logical/`, `notes/mission-2/physical/`, `notes/mission-2/functional/`, `spec/`, `tests/support/` and the examples under `spec/*/examples`; Mission 3's notes (`notes/mission-3/`, `notes/directions/views-and-reporting.md`, `notes/architecture-practice.md`).
- The first mission's documentation, which is not in the tree. It is read at `f2d8fcec`, the last commit before the pruning, as `work-packages/WP18-pruning-list.md` says; the engine it documented is read at `b19acf7a`, the M5 merge. From `f2d8fcec` this record took shapes and nothing else: `docs/guide/README.md` (a page list with a "who is given what" table, which became the audiences and the page table), `docs/guide/author.md`, `docs/guide/user.md` and `docs/guide/operator.md` (the running of every command and snippet by a test, which R-14 keeps; the custodian's guide, in today's words, as the shape of the custodian pages), `docs/reference/generate.py` and its `README.md` (the generate-and-compare pattern with a `--check`, which the generated pages keep), `docs/release/runbook.md` (its steps are the chief engineer's, so no page takes them) and `docs/mechanics/shapes.md` (that adding a game is writing data, which Tutorial 1 shows). No text was copied back.

## 2. Audiences

**Designers.** Game designers write the game, calibrate its metrics, read the ledger and the logs, and propose revisions. They build a game for a fieldsite and maintain it once deployed, so the site gives them tutorials that build a first game, a full one and a revised one, how-to guides for filling the slots, hooking up sensors, actuators and oracles, testing and calibrating, running two deployments and reading CA/CP, the guides to the template and the preconfigured games, a reference page for each slot's and each hookup's contract, and the explanation of the reference architecture.

**Players.** A player is whoever makes moves inside the game: a person, directly or with an assistant, or an agent acting for a known principal. The site shows players how to take a turn through MCP and from the command line, how to read the listing of what they may do now and why, what each result means, and the common operating picture of how play is going.

**Governance.** Governance sets the goals, provides resources and authority, adopts changes to the game and answers for it; byoo does not say who that is or how they decide. The site shows governance how to read reporting, which rolls the ledger and the metrics up into its common operating picture, how to change the game on its governance surface and how to adjudicate an outcome, leaving the judgement of fitness for purpose to people.

**The custodian.** The custodian provides, runs and secures the game's facilities, puts adopted versions into use and keeps the logs. The site shows it how to deploy a game and build its image, how to keep the logs, the stores and the keys, how to put an adopted version into use, and the contract of each hookup it provides.

**All.** A page marked `all` is one that every audience reads: the front page, the glossary and its crosswalk, and the explanations of what a game must, should and may have, of the contexts in which a game is used, of how a game lives as an application and of the design records. Such a page is never counted as an audience's own tutorial, how-to or explanation page, so that each of the four has its own.

## 3. The tree

Pages are the lines that start with `- `; the other lines are headings. The test fails on a page here that the table of section 4 does not have, and on one of the table's that is missing here.

```text
- Home
- The repository's front doors
Tutorials
  - Tutorial 1: your first game
  - Tutorial 2: a full game with roles, metrics, a ledger and playbooks
  - Tutorial 3: revise a game and compare two deployments
  - Tutorial 4: take your first turn
How-to guides
  Designers
    - How to fill the world model and the rules
    - How to add roles and players' identity
    - How to add metrics and acceptable ranges
    - How to keep a ledger and write playbooks
    - How to add couplings and place a rule held in common
    - How to hook up sensors, actuators and oracles
    - How to ask an oracle, including long-running work
    - How to build an emulated world and its faults
    - How to test, validate and calibrate a game
    - How to run two deployments side by side
  Games to start from
    - Guide: the template game's CI/CD
    - Guide: the template game's CA/CP
    - Guide: preconfigured game A
    - Guide: preconfigured game B
    - Guide: preconfigured game C
  Players
    - How to take a turn through MCP
    - How to take a turn from the command line
    - How to read the common operating picture as a player
    - How to read the listing and its playbook
    - How to bring an agent to a game as a player
  Governance
    - How to set goals, acceptable ranges and resources
    - How to read reporting and the common operating picture
    - How to adopt a revision and adjudicate an outcome
  Custodians
    - How to deploy a game and build its image
    - How to keep the logs, the stores and the keys
    - How to put an adopted version into use and calibrate hookups
Explanation
  - The slots, the hookups and their contracts
  - What a game must, should and may have
  - Contexts of use
  - Players, agents, roles and the listing
  - Governance and the outer loop
  - Shared goals and potential games
  - The facilities: what the custodian provides
  - A game as a live application: CI/CD and CA/CP
  - The levels of architecture
  - The design records
Examples
  - The examples gallery and the table of their games
Reference
  Contracts
    - Reference: the world model slot
    - Reference: the rules slot
    - Reference: the roles slot
    - Reference: the metrics slot
    - Reference: the ledger slot
    - Reference: the playbooks slot
    - Reference: the couplings slot
    - Reference: the sensor hookup
    - Reference: the actuator hookup
    - Reference: the oracle hookup
  Generated and included
    - Reference: the API
    - Reference: the command line and the MCP tools
    - Reference: the glossary
    - Reference: the crosswalk
    - Reference: the requirements trace
    - Reference: the standards map
```

**What the mission changed from Mission 2's survey.**
- Players are an audience with how-to pages: taking a turn through MCP and from the command line, and reading the listing and its playbook; governance has its own how-to pages beside the custodian's.
- Three guides for the preconfigured games (R-21), named `preconfigured game A`, `B` and `C` until phase 5 gives the games their names, and two guides for the template game (D-13, R-19), one for CI/CD and one for CA/CP, are how-to guides in the group of games to start from.
- A game's lifecycle has two halves and the tree keeps them apart. CI/CD serves the custodian, who puts each adopted version into use, and is essentially verification: its guide is a custodian page. CA/CP serves the other stakeholders as their common operating picture of how play is going, and supports validation: it has a how-to page for each of governance, designers and players (the template's CA/CP guide is the designers'), and one explanation page, "A game as a live application", for everyone, so that the pairing is visible in the tree.
- The contexts of use are an explanation page, "Contexts of use", and nothing in it tells a test from a fieldsite: one game is the same whichever it is played in.
- The reference has a page for each slot's contract and each hookup's contract, where the survey had one page of contracts.
- The examples gallery carries the table of each game's world model, rules and game profile (R-20); the glossary and the crosswalk are reference pages (D-9); the requirements trace and the design records' page (generated glossaries, requirements and figures) are kept.
- Where the survey had three tutorials for the designer, there are four: the fourth is the player's first turn.

## 4. The page table

One row for each page of the tree. The columns are fixed, and the test reads them:
- **Audience** is one of `designer`, `player`, `governance`, `custodian` or `all`.
- **Quadrant** is one of `tutorial`, `how-to`, `explanation` or `reference`. The examples gallery is a catalogue generated from the examples, so it is placed in reference.
- **Fed by** is a list separated by `;` of repository paths in backticks, each existing in the tree, or `phase N` (N from 1 to 6) for a source that does not exist yet.
- **Generated** is `-`, or `generator: <path or phase N>; check: <path or command>`: a generator that exists is named by its path (several are separated by `,`), one still to be written by the phase that writes it, and the check says what keeps the page current.
- **Written in** is `phase 5` or `phase 6`, or `phase 7` for the front doors.
- **First release** is `yes` or `later`.

Each audience has a tutorial or how-to page and an explanation page of its own, in the table and again in the first release. The glossary's page is the approved glossary included as it is and is not generated, so its Generated cell is `-`: a test of phase 6 checks that the page equals its source (`notes/mission-2/glossary-draft.md`), and section 7 will say so.

| Page | Audience | Quadrant | Fed by | Generated | Written in | First release |
|---|---|---|---|---|---|---|
| Home | all | explanation | `README.md`; `docs/images/abstraction-levels.svg`; `docs/images/action-arena.svg`; `docs/images/dependency-structure.svg`; `notes/mission-2/glossary-draft.md` | - | phase 6 | yes |
| The repository's front doors | all | reference | `README.md`; `AGENTS.md` | - | phase 7 | later |
| Tutorial 1: your first game | designer | tutorial | `spec/logical/examples/minimal.py`; `tests/physical/test_phys_example_minimal.py`; phase 5 | - | phase 6 | yes |
| Tutorial 2: a full game with roles, metrics, a ledger and playbooks | designer | tutorial | `spec/logical/examples/game.py`; `tests/physical/test_phys_example_game.py`; phase 5 | - | phase 6 | later |
| Tutorial 3: revise a game and compare two deployments | designer | tutorial | `notes/mission-2/physical/deployment.md`; phase 5 | - | phase 6 | later |
| Tutorial 4: take your first turn | player | tutorial | `spec/logical/listing.py`; `tests/support/seats.py`; phase 5 | - | phase 6 | yes |
| How to fill the world model and the rules | designer | how-to | `spec/logical/declarations.py`; `spec/logical/components.py`; `notes/mission-2/functional/conceptual.md`; phase 3 | - | phase 6 | yes |
| How to add roles and players' identity | designer | how-to | `spec/logical/declarations.py`; `spec/logical/components.py`; `notes/mission-2/research/RS7-rbac-authority.md`; `notes/mission-2/physical/decisions/PD-7-role-policy-authority.md`; phase 3 | - | phase 6 | later |
| How to add metrics and acceptable ranges | designer | how-to | `spec/logical/declarations.py`; `spec/logical/components.py`; `notes/mission-2/functional/spec.md`; `notes/mission-2/architecture/trade-studies/blocks-and-metrics.md`; phase 3 | - | phase 6 | later |
| How to keep a ledger and write playbooks | designer | how-to | `spec/logical/declarations.py`; `spec/logical/components.py`; `notes/mission-2/glossary-draft.md`; phase 3 | - | phase 6 | later |
| How to add couplings and place a rule held in common | designer | how-to | `notes/mission-2/logical/placement.md`; `notes/mission-3/coupling-oracle-patterns.md`; `spec/logical/declarations.py`; phase 3 | - | phase 6 | later |
| How to hook up sensors, actuators and oracles | designer | how-to | `spec/logical/binding.py`; `notes/mission-2/logical/boundaries.md`; `tests/support/harness.py`; phase 3 | - | phase 6 | yes |
| How to ask an oracle, including long-running work | designer | how-to | `tests/physical/test_phys_example_jobdesk.py`; `notes/mission-2/research/RS3-oracle-interfaces.md`; phase 3 | - | phase 6 | later |
| How to build an emulated world and its faults | designer | how-to | `tests/support/world.py`; `tests/support/faults.py`; `notes/mission-2/logical/crew-stations.md`; phase 5 | - | phase 6 | later |
| How to test, validate and calibrate a game | designer | how-to | `tests/support/harness.py`; `notes/mission-2/physical/test-design.md`; phase 5 | - | phase 6 | later |
| How to run two deployments side by side | designer | how-to | `notes/mission-2/physical/deployment.md`; phase 4 | - | phase 6 | yes |
| Guide: the template game's CI/CD | custodian | how-to | `MISSION-3.md`; phase 5 | - | phase 5 | yes |
| Guide: the template game's CA/CP | designer | how-to | `MISSION-3.md`; `notes/directions/views-and-reporting.md`; phase 5 | - | phase 5 | yes |
| Guide: preconfigured game A | designer | how-to | `MISSION-3.md`; phase 5 | - | phase 5 | yes |
| Guide: preconfigured game B | designer | how-to | `MISSION-3.md`; phase 5 | - | phase 5 | yes |
| Guide: preconfigured game C | designer | how-to | `MISSION-3.md`; phase 5 | - | phase 5 | yes |
| How to take a turn through MCP | player | how-to | `notes/mission-2/research/RS5-mcp-images.md`; `notes/mission-2/physical/decisions/PD-1-mcp-sdk.md`; phase 4 | - | phase 6 | yes |
| How to take a turn from the command line | player | how-to | `MISSION-3.md`; phase 4 | - | phase 6 | yes |
| How to read the common operating picture as a player | player | how-to | `notes/directions/views-and-reporting.md`; phase 5 | - | phase 6 | yes |
| How to read the listing and its playbook | player | how-to | `spec/logical/listing.py`; `tests/support/seats.py`; `notes/mission-2/logical/crew-stations.md` | - | phase 6 | later |
| How to bring an agent to a game as a player | player | how-to | `notes/mission-2/glossary-draft.md`; `notes/mission-2/logical/crew-stations.md`; phase 5 | - | phase 6 | later |
| How to set goals, acceptable ranges and resources | governance | how-to | `notes/mission-2/glossary-draft.md`; `notes/directions/views-and-reporting.md`; phase 5 | - | phase 6 | later |
| How to read reporting and the common operating picture | governance | how-to | `notes/directions/views-and-reporting.md`; phase 5 | - | phase 6 | yes |
| How to adopt a revision and adjudicate an outcome | governance | how-to | `notes/mission-2/glossary-draft.md`; phase 5 | - | phase 6 | later |
| How to deploy a game and build its image | custodian | how-to | `notes/mission-2/physical/deployment.md`; `notes/mission-2/physical/decisions/PD-9-image-base.md`; `notes/mission-2/research/RS5-mcp-images.md`; phase 4 | - | phase 6 | yes |
| How to keep the logs, the stores and the keys | custodian | how-to | `notes/mission-2/physical/decisions/PD-4-log-store.md`; `notes/mission-2/physical/decisions/PD-5-state-and-job-stores.md`; `notes/mission-2/research/RS4-event-logs.md`; phase 4 | - | phase 6 | later |
| How to put an adopted version into use and calibrate hookups | custodian | how-to | `notes/mission-2/logical/boundaries.md`; phase 5 | - | phase 6 | later |
| The slots, the hookups and their contracts | designer | explanation | `notes/mission-2/architecture/README.md`; `notes/mission-2/logical/README.md`; `notes/mission-2/physical/component-map.md`; `MISSION-2-primer.md` | - | phase 6 | yes |
| What a game must, should and may have | all | explanation | `notes/mission-2/game-variants.md`; `notes/mission-2/glossary-draft.md`; `notes/mission-2/se-spine.md` | - | phase 6 | later |
| Contexts of use | all | explanation | `notes/mission-2/logical/crew-stations.md`; `notes/mission-2/logical/boundaries.md`; `notes/mission-2/glossary-draft.md` | - | phase 6 | yes |
| Players, agents, roles and the listing | player | explanation | `notes/mission-2/logical/crew-stations.md`; `tests/support/seats.py`; `notes/mission-2/logical/figures/seat-view-game.mmd` | generator: `tests/support/seat_figures.py`; check: `tests/support/test_support_seat_figures.py` | phase 6 | yes |
| Governance and the outer loop | governance | explanation | `notes/mission-2/glossary-draft.md`; `notes/directions/views-and-reporting.md`; `notes/mission-2/se-spine.md` | - | phase 6 | yes |
| Shared goals and potential games | designer | explanation | `notes/mission-2/functional/spec.md`; `notes/mission-2/architecture/math-spec.md`; `notes/mission-2/functional/figures/step.mmd` | generator: `spec/functional/figures.py`; check: `tests/functional/test_functional_figures.py` | phase 6 | later |
| The facilities: what the custodian provides | custodian | explanation | `notes/mission-2/logical/boundaries.md`; `notes/mission-2/physical/deployment.md` | - | phase 6 | yes |
| A game as a live application: CI/CD and CA/CP | all | explanation | `MISSION-3.md`; phase 5 | - | phase 6 | yes |
| The levels of architecture | designer | explanation | `notes/architecture-practice.md`; `docs/images/abstraction-levels.svg` | - | phase 6 | later |
| The design records | all | explanation | `notes/mission-2/functional/glossary.yaml`; `notes/mission-2/logical/glossary.yaml`; `notes/mission-2/functional/requirements.yaml`; `notes/mission-2/logical/requirements.yaml`; `notes/mission-2/physical/component-map.md`; `notes/mission-2/logical/figures/stage-view.mmd` | generator: `spec/functional/glossary.py`, `spec/logical/glossary.py`, `spec/functional/requirements.py`, `spec/logical/requirements.py`, `spec/logical/figures.py`, `spec/physical/component_map.py`; check: tests/functional/test_functional_glossary.py and tests/logical/test_logical_requirements_glossary.py and tests/functional/test_functional_requirements.py and tests/logical/test_logical_figures.py and tests/physical/test_physical_generators.py | phase 6 | later |
| The examples gallery and the table of their games | designer | reference | `spec/logical/examples/tank.py`; `spec/logical/examples/tuning.py`; `tests/physical/test_phys_example_matrix.py`; `notes/mission-2/physical/test-design.md`; `work-packages/MISSION-2-closing-plan.md`; phase 5 | generator: phase 6; check: a phase 6 test that the page equals its render of the examples | phase 6 | yes |
| Reference: the world model slot | designer | reference | `spec/logical/declarations.py`; `spec/logical/components.py`; `notes/mission-2/physical/component-map.md`; phase 3 | generator: phase 6; check: a phase 6 test that each page equals its render of the contract | phase 6 | yes |
| Reference: the rules slot | designer | reference | `spec/logical/declarations.py`; `spec/logical/components.py`; `notes/mission-2/physical/component-map.md`; phase 3 | generator: phase 6; check: a phase 6 test that each page equals its render of the contract | phase 6 | yes |
| Reference: the roles slot | designer | reference | `spec/logical/declarations.py`; `spec/logical/components.py`; `notes/mission-2/physical/component-map.md`; phase 3 | generator: phase 6; check: a phase 6 test that each page equals its render of the contract | phase 6 | later |
| Reference: the metrics slot | designer | reference | `spec/logical/declarations.py`; `spec/logical/components.py`; `notes/mission-2/physical/component-map.md`; phase 3 | generator: phase 6; check: a phase 6 test that each page equals its render of the contract | phase 6 | later |
| Reference: the ledger slot | designer | reference | `spec/logical/declarations.py`; `spec/logical/components.py`; `notes/mission-2/physical/component-map.md`; phase 3 | generator: phase 6; check: a phase 6 test that each page equals its render of the contract | phase 6 | later |
| Reference: the playbooks slot | designer | reference | `spec/logical/declarations.py`; `spec/logical/components.py`; `notes/mission-2/physical/component-map.md`; phase 3 | generator: phase 6; check: a phase 6 test that each page equals its render of the contract | phase 6 | later |
| Reference: the couplings slot | designer | reference | `spec/logical/declarations.py`; `spec/logical/components.py`; `notes/mission-2/physical/component-map.md`; phase 3 | generator: phase 6; check: a phase 6 test that each page equals its render of the contract | phase 6 | later |
| Reference: the sensor hookup | custodian | reference | `spec/logical/binding.py`; `notes/mission-2/logical/boundaries.md`; phase 3 | generator: phase 6; check: a phase 6 test that each page equals its render of the contract | phase 6 | yes |
| Reference: the actuator hookup | custodian | reference | `spec/logical/binding.py`; `notes/mission-2/logical/boundaries.md`; phase 3 | generator: phase 6; check: a phase 6 test that each page equals its render of the contract | phase 6 | yes |
| Reference: the oracle hookup | custodian | reference | `spec/logical/binding.py`; `notes/mission-2/logical/boundaries.md`; phase 3 | generator: phase 6; check: a phase 6 test that each page equals its render of the contract | phase 6 | yes |
| Reference: the API | designer | reference | phase 4 | generator: phase 6; check: mkdocs build --strict (phase 6) and ruff check with the D rules (phase 4) | phase 6 | yes |
| Reference: the command line and the MCP tools | player | reference | phase 4 | generator: phase 6; check: a phase 6 test that the page equals the served game's description | phase 6 | yes |
| Reference: the glossary | all | reference | `notes/mission-2/glossary-draft.md` | - | phase 6 | yes |
| Reference: the crosswalk | all | reference | `notes/mission-2/crosswalk/crosswalk.ttl`; `notes/mission-2/crosswalk/sources.md` | generator: `notes/mission-2/crosswalk/build.py`; check: uv run python notes/mission-2/crosswalk/build.py --check | phase 6 | yes |
| Reference: the requirements trace | designer | reference | `notes/mission-2/physical/trace.md`; `notes/mission-2/logical/requirements.yaml`; phase 4 | generator: `spec/physical/trace.py`, phase 6; check: tests/physical/test_physical_generators.py and a phase 6 test of the new trace | phase 6 | later |
| Reference: the standards map | designer | reference | `notes/mission-2/physical/interface-standards.md` | - | phase 6 | later |

## 5. The concept map (U1)

To be written by U1: the closing plan's 18 concepts and the four hand-off rows of the carve list, each to a page of the table or to a reason that it is not documentation.

## 6. The first release

The first release is the 32 pages marked `yes`, of 59. It is the smallest set that meets the mission's D-9, R-11, R-14 and R-21 and gives each of the four audiences a tutorial or how-to page and an explanation page; the later pages are written as their sources become ready. The five guides written in phase 5 (the template's two and the preconfigured games' three) are bound to the examples and are written with them, so phase 6 only includes them.

- Home
- Tutorial 1: your first game
- Tutorial 4: take your first turn
- How to fill the world model and the rules
- How to hook up sensors, actuators and oracles
- How to run two deployments side by side
- Guide: the template game's CI/CD
- Guide: the template game's CA/CP
- Guide: preconfigured game A
- Guide: preconfigured game B
- Guide: preconfigured game C
- How to take a turn through MCP
- How to take a turn from the command line
- How to read the common operating picture as a player
- How to read reporting and the common operating picture
- How to deploy a game and build its image
- The slots, the hookups and their contracts
- Contexts of use
- Players, agents, roles and the listing
- Governance and the outer loop
- The facilities: what the custodian provides
- A game as a live application: CI/CD and CA/CP
- The examples gallery and the table of their games
- Reference: the world model slot
- Reference: the rules slot
- Reference: the sensor hookup
- Reference: the actuator hookup
- Reference: the oracle hookup
- Reference: the API
- Reference: the command line and the MCP tools
- Reference: the glossary
- Reference: the crosswalk

The coverage table names, for each of the four requirements, the first-release pages that meet it; each is a row of section 4 marked `yes`. The strict build is the check of every page. The API page names it in its own row, and the code of Tutorial 1 and of the guides runs as tests (R-14); the served example, its command line and its image are the gallery, the two how-to guides for taking a turn, the custodian's guide to the image and the reference to the command line and the MCP tools (R-11).

| Requirement | What it asks | Pages |
|---|---|---|
| D-9 | The documentation site, with its generated API reference, glossary and crosswalk | Reference: the API; Reference: the glossary; Reference: the crosswalk |
| R-11 | Each game served through MCP and a command line, from an image: a served example, its command line and its image | The examples gallery and the table of their games; How to take a turn through MCP; How to take a turn from the command line; How to deploy a game and build its image; Reference: the command line and the MCP tools |
| R-14 | A strict build with MkDocs, Material and mkdocstrings; the code in the guides runs as tests | Reference: the API; Tutorial 1: your first game; Guide: preconfigured game A |
| R-21 | A guide for each of the three preconfigured games, run as a test | Guide: preconfigured game A; Guide: preconfigured game B; Guide: preconfigured game C |

Three calls are the record's own and are open to the sprint. The template game's two guides and the explanation of a game as a live application are first-release pages, though no requirement above names them, because they are written in phase 5 with the template and G11, CI/CD for the custodian and CA/CP for the other stakeholders, is the mission's spine; with them each of governance, designers and players has its reading of the common operating picture in the first release. The contract pages of the two required slots and of the three hookups are first-release pages, and those of the five optional slots are later, so a full game's roles, metrics, ledger, playbooks and couplings are first documented in their how-to pages and the API reference. The explanation of what a game must, should and may have is later, because Home carries it in short.

## 7. What is generated and from what (U1)

To be written by U1.

## 8. The checks the build must pass (U1)

To be written by U1.

## 9. The sources that move (U1)

To be written by U1. Note for U1: the move unit rewrites the rows that name `notes/mission-2/glossary-draft.md` and the crosswalk folder's `build.py`, `crosswalk.ttl` and `sources.md`, so that the checker stays green at the move.

## 10. The questions for phase 6's opening sprint (U1)

To be written by U1.
