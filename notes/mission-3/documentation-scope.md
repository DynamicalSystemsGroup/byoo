# The documentation site's scope: audiences, pages and first release

A design input to Mission 3's phase 6, written in the approved glossary's words (`notes/mission-2/glossary-draft.md`). It is read by `tests/scripts/test_documentation_scope.py`, which fails on the faults named in section 4. Its form is fixed: the tree of section 3, the page table of section 4, the concept map of section 5, the list and coverage table of section 6, the generated table of section 7 and the table of section 9 are read by that test, and the other sections are prose.

## 1. Purpose and status

This record is the input to phase 6's opening sprint. It lays out the documentation site's information architecture for the four audiences of mission goal G9 (designers, players, governance and the custodian): which pages there are, in which of the four quadrants (tutorial, how-to guide, explanation, reference), what feeds each, which are generated, in which phase each is written, and which belong to the first release. The sprint's own design is recorded in the mission's D-6 and D-12, extended; this record is not that design. It configures nothing, writes no page and no generator, and chooses no tool beyond the mission's MkDocs, Material and mkdocstrings (R-14): any other tool is a trade study of the sprint (R-18).

Status: sections 1 to 7 and 9 are written. Sections 8 and 10 are placeholders, headed and marked U1, for the build checks and the sprint's questions. The pages and their sources stand at the repository as it is today: Mission 3's own records (the corrected contracts, the base, the examples) do not exist yet, so a source that does not exist is named by the phase that writes it, `phase 3` to `phase 6`, and the test checks that a path named does exist.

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
| Reference: the crosswalk | all | reference | `notes/mission-2/crosswalk/crosswalk.ttl`; `notes/mission-2/crosswalk/sources.md` | generator: `notes/mission-2/crosswalk/build.py`; check: uv run python notes/mission-2/crosswalk/build.py --check and a phase 6 test that the page equals the file the build writes | phase 6 | yes |
| Reference: the requirements trace | designer | reference | `notes/mission-2/physical/trace.md`; `notes/mission-2/logical/requirements.yaml`; phase 4 | generator: `spec/physical/trace.py`, phase 6; check: tests/physical/test_physical_generators.py and a phase 6 test of the new trace | phase 6 | later |
| Reference: the standards map | designer | reference | `notes/mission-2/physical/interface-standards.md` | - | phase 6 | later |

## 5. The concept map

Each of the closing plan's 18 concepts (`work-packages/MISSION-2-closing-plan.md`, section 1; rows `C1` to `C18`) and each of the four rows of the carve list's "Hand-off to the documentation" (`work-packages/WP19-carve-list.md`; rows `H1` to `H4`, in the order of its table: the closing plan's concepts 1, 3, 5 and 10) is placed here, on the pages of section 4 that carry it, or with the reason that it is not documentation. The names are the closing plan's, so that the checker can compare them with its table; where a name uses a word the glossary retires (socket, policy, command, model), the pages use the glossary's (slot, rule, governance, world model). Where several pages serve a concept the principal ones are named. A concept that is design only, or the business of the examples and the tests, would carry a reason in the last column and `-` in the one before; none of the 22 does.

| Concept | Source | Page(s) | Reason it is not documentation |
|---|---|---|---|
| C1 Contexts of use | closing plan section 1 | Contexts of use; The examples gallery and the table of their games | - |
| C2 The chip-and-socket picture | closing plan section 1 | The slots, the hookups and their contracts | - |
| C3 The crew-station picture | closing plan section 1 | Players, agents, roles and the listing; How to read the listing and its playbook; How to read the common operating picture as a player | - |
| C4 Command's accountability | closing plan section 1 | Governance and the outer loop; How to set goals, acceptable ranges and resources; How to read reporting and the common operating picture; How to adopt a revision and adjudicate an outcome | - |
| C5 The custodian's duties | closing plan section 1 | How to deploy a game and build its image; How to keep the logs, the stores and the keys; How to put an adopted version into use and calibrate hookups; The facilities: what the custodian provides; Guide: the template game's CI/CD; Reference: the sensor hookup; Reference: the actuator hookup; Reference: the oracle hookup | - |
| C6 Agents as players | closing plan section 1 | Players, agents, roles and the listing; How to bring an agent to a game as a player; How to read the common operating picture as a player | - |
| C7 Person-level separation of duty and human sign-off | closing plan section 1 | How to add roles and players' identity; How to add couplings and place a rule held in common | - |
| C8 Player models and the game theory | closing plan section 1 | Shared goals and potential games | - |
| C9 Validation and calibration practice | closing plan section 1 | How to test, validate and calibrate a game; How to put an adopted version into use and calibrate hookups; Guide: the template game's CA/CP; A game as a live application: CI/CD and CA/CP | - |
| C10 Building an emulated world | closing plan section 1 | How to build an emulated world and its faults; The examples gallery and the table of their games | - |
| C11 Where a common policy goes | closing plan section 1 | How to add couplings and place a rule held in common | - |
| C12 Long-running work | closing plan section 1 | How to ask an oracle, including long-running work | - |
| C13 Reconfiguring a game | closing plan section 1 | Tutorial 3: revise a game and compare two deployments; How to run two deployments side by side; How to adopt a revision and adjudicate an outcome | - |
| C14 Using the interface standards | closing plan section 1 | Reference: the standards map; How to hook up sensors, actuators and oracles; How to add metrics and acceptable ranges; How to add roles and players' identity | - |
| C15 The levels of architecture | closing plan section 1 | The levels of architecture; The design records | - |
| C16 The name | closing plan section 1 | Home; Governance and the outer loop | - |
| C17 Two principles for every game | closing plan section 1 | Home; Tutorial 1: your first game | - |
| C18 What a game must, should and may have, and its game profile | closing plan section 1 | What a game must, should and may have; Home; Tutorial 2: a full game with roles, metrics, a ledger and playbooks | - |
| H1 Contexts of use | carve list hand-off | Contexts of use | - |
| H2 The crew-station picture | carve list hand-off | Players, agents, roles and the listing; How to read the listing and its playbook; How to build an emulated world and its faults | - |
| H3 The custodian's duties | carve list hand-off | How to deploy a game and build its image; How to keep the logs, the stores and the keys; How to put an adopted version into use and calibrate hookups; The facilities: what the custodian provides; Guide: the template game's CI/CD | - |
| H4 Building an emulated world | carve list hand-off | How to build an emulated world and its faults; The examples gallery and the table of their games | - |

**The two halves of a game's lifecycle.** CI/CD serves the custodian, who puts each adopted version into use, and is essentially verification: its guide is a custodian page, named in C5 and H3. CA/CP serves the other stakeholders as their common operating picture of how play is going, and supports validation: its guide is named in C9, together with the explanation of a game as a live application that shows the two halves side by side, and each of governance, designers and players reads the common operating picture on its own page (C4 for governance; C3 and C6 for players).

**Retired code names.** The board of code names, the glossary's section 9 with each retired name and its replacement, is documented on "Reference: the glossary", which includes the approved glossary as it is, and on the reference to the crosswalk for the field's words.

**Seat views and fixtures.** The purpose of the seat views, what a role is given at a stage as its listing, drawn from the declarations, appears on the players' pages named in C3 and H2: the explanation "Players, agents, roles and the listing", which carries the figure its generator draws, and "How to read the listing and its playbook". The purpose of the fixtures, the emulated world and its faults, which are test support and are never shipped with byoo, appears in "How to build an emulated world and its faults" and, for the contexts they let a game be tried in, in "Contexts of use". The tree has no page called a reference to the emulated world: that how-to is its reference until the sprint decides otherwise (a question for section 10).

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

## 7. What is generated and from what

A generated page is a page that equals the output of a generator, kept current by a check: the page is never edited, the generator is, and the check fails when the two differ. The table is derived from the generated rows of the page table (section 4), and the test reads both and fails when they differ either way: each generated row appears, with the same sources, generator and check, and `Exists now` is `yes` only when every generator path exists at this commit and `no (phase N)` when the generator is still to be written in phase N. It reads `no (phase N)` whenever the generator cell names a phase, even where an existing generator is part of it (the requirements trace: `spec/physical/trace.py` exists, and the new trace is written in phase 6).

| Page | Source | Generator | Check | Exists now |
|---|---|---|---|---|
| Players, agents, roles and the listing | `notes/mission-2/logical/crew-stations.md`; `tests/support/seats.py`; `notes/mission-2/logical/figures/seat-view-game.mmd` | `tests/support/seat_figures.py` | `tests/support/test_support_seat_figures.py` | yes |
| Shared goals and potential games | `notes/mission-2/functional/spec.md`; `notes/mission-2/architecture/math-spec.md`; `notes/mission-2/functional/figures/step.mmd` | `spec/functional/figures.py` | `tests/functional/test_functional_figures.py` | yes |
| The design records | `notes/mission-2/functional/glossary.yaml`; `notes/mission-2/logical/glossary.yaml`; `notes/mission-2/functional/requirements.yaml`; `notes/mission-2/logical/requirements.yaml`; `notes/mission-2/physical/component-map.md`; `notes/mission-2/logical/figures/stage-view.mmd` | `spec/functional/glossary.py`, `spec/logical/glossary.py`, `spec/functional/requirements.py`, `spec/logical/requirements.py`, `spec/logical/figures.py`, `spec/physical/component_map.py` | tests/functional/test_functional_glossary.py and tests/logical/test_logical_requirements_glossary.py and tests/functional/test_functional_requirements.py and tests/logical/test_logical_figures.py and tests/physical/test_physical_generators.py | yes |
| The examples gallery and the table of their games | `spec/logical/examples/tank.py`; `spec/logical/examples/tuning.py`; `tests/physical/test_phys_example_matrix.py`; `notes/mission-2/physical/test-design.md`; `work-packages/MISSION-2-closing-plan.md`; phase 5 | phase 6 | a phase 6 test that the page equals its render of the examples | no (phase 6) |
| Reference: the world model slot | `spec/logical/declarations.py`; `spec/logical/components.py`; `notes/mission-2/physical/component-map.md`; phase 3 | phase 6 | a phase 6 test that each page equals its render of the contract | no (phase 6) |
| Reference: the rules slot | `spec/logical/declarations.py`; `spec/logical/components.py`; `notes/mission-2/physical/component-map.md`; phase 3 | phase 6 | a phase 6 test that each page equals its render of the contract | no (phase 6) |
| Reference: the roles slot | `spec/logical/declarations.py`; `spec/logical/components.py`; `notes/mission-2/physical/component-map.md`; phase 3 | phase 6 | a phase 6 test that each page equals its render of the contract | no (phase 6) |
| Reference: the metrics slot | `spec/logical/declarations.py`; `spec/logical/components.py`; `notes/mission-2/physical/component-map.md`; phase 3 | phase 6 | a phase 6 test that each page equals its render of the contract | no (phase 6) |
| Reference: the ledger slot | `spec/logical/declarations.py`; `spec/logical/components.py`; `notes/mission-2/physical/component-map.md`; phase 3 | phase 6 | a phase 6 test that each page equals its render of the contract | no (phase 6) |
| Reference: the playbooks slot | `spec/logical/declarations.py`; `spec/logical/components.py`; `notes/mission-2/physical/component-map.md`; phase 3 | phase 6 | a phase 6 test that each page equals its render of the contract | no (phase 6) |
| Reference: the couplings slot | `spec/logical/declarations.py`; `spec/logical/components.py`; `notes/mission-2/physical/component-map.md`; phase 3 | phase 6 | a phase 6 test that each page equals its render of the contract | no (phase 6) |
| Reference: the sensor hookup | `spec/logical/binding.py`; `notes/mission-2/logical/boundaries.md`; phase 3 | phase 6 | a phase 6 test that each page equals its render of the contract | no (phase 6) |
| Reference: the actuator hookup | `spec/logical/binding.py`; `notes/mission-2/logical/boundaries.md`; phase 3 | phase 6 | a phase 6 test that each page equals its render of the contract | no (phase 6) |
| Reference: the oracle hookup | `spec/logical/binding.py`; `notes/mission-2/logical/boundaries.md`; phase 3 | phase 6 | a phase 6 test that each page equals its render of the contract | no (phase 6) |
| Reference: the API | phase 4 | phase 6 | mkdocs build --strict (phase 6) and ruff check with the D rules (phase 4) | no (phase 6) |
| Reference: the command line and the MCP tools | phase 4 | phase 6 | a phase 6 test that the page equals the served game's description | no (phase 6) |
| Reference: the crosswalk | `notes/mission-2/crosswalk/crosswalk.ttl`; `notes/mission-2/crosswalk/sources.md` | `notes/mission-2/crosswalk/build.py` | uv run python notes/mission-2/crosswalk/build.py --check and a phase 6 test that the page equals the file the build writes | yes |
| Reference: the requirements trace | `notes/mission-2/physical/trace.md`; `notes/mission-2/logical/requirements.yaml`; phase 4 | `spec/physical/trace.py`, phase 6 | tests/physical/test_physical_generators.py and a phase 6 test of the new trace | no (phase 6) |

The generators that exist now are the glossary renderers (`spec/functional/glossary.py`, `spec/logical/glossary.py`), the requirements renderers (`spec/functional/requirements.py`, `spec/logical/requirements.py`), the figures (`spec/functional/figures.py`, `spec/logical/figures.py`), the component map (`spec/physical/component_map.py`), the requirements trace (`spec/physical/trace.py`, which the new trace extends), the crosswalk build (`notes/mission-2/crosswalk/build.py`) and the seat views' figure generator (`tests/support/seat_figures.py`). Each keeps its own currency check, named in its row, and none is changed by this package; the move unit only relocates the crosswalk build with its source. The glossary is included as it is, not generated, and its Generated cell is `-`: a test of phase 6 checks that the page equals `notes/mission-2/glossary-draft.md` (at its new path after the move). The crosswalk page is the file the build writes (`crosswalk.md`, beside its Turtle source), kept current by the build's `--check`, and included as it is; a phase 6 test checks that the page equals that file, and it is named in the page's Check cell here and in section 4.

## 8. The checks the build must pass (U1)

To be written by U1.

## 9. The sources that move

At the package's last unit, after WP20's acceptance, the approved glossary moves to `docs/vocabulary/glossary.md` and the crosswalk folder to `docs/vocabulary/crosswalk/`, by `git mv` and with their history. The destinations avoid the paths the first mission's pruning deleted (`work-packages/WP18-pruning-list.md`: `docs/reference/` and `docs/glossary/`), and the glossary's one relative link to the crosswalk stays valid because the two keep their relative places. A one-line pointer stays at the glossary's old path and a `README.md` in the old crosswalk folder, because the history records cite them. The table lists each moved path that a row of section 4 names, with the pages that name it (the glossary: 9 pages; each of the three crosswalk paths: the one page of the crosswalk). The crosswalk folder's other file, `crosswalk.md`, which the build writes, moves with the folder and is named by no row, so it has no row here. The test reads the table against the page table both ways: a row of section 4 that names a moved path and is not listed here fails, and so does a row here whose path no row of section 4 names.

| Moves from | Moves to | Rows of this record that name the old path |
|---|---|---|
| `notes/mission-2/glossary-draft.md` | `docs/vocabulary/glossary.md` | Home; How to keep a ledger and write playbooks; How to bring an agent to a game as a player; How to set goals, acceptable ranges and resources; How to adopt a revision and adjudicate an outcome; What a game must, should and may have; Contexts of use; Governance and the outer loop; Reference: the glossary |
| `notes/mission-2/crosswalk/crosswalk.ttl` | `docs/vocabulary/crosswalk/crosswalk.ttl` | Reference: the crosswalk |
| `notes/mission-2/crosswalk/sources.md` | `docs/vocabulary/crosswalk/sources.md` | Reference: the crosswalk |
| `notes/mission-2/crosswalk/build.py` | `docs/vocabulary/crosswalk/build.py` | Reference: the crosswalk |

Note for the move unit: it rewrites the rows of section 4 that name `notes/mission-2/glossary-draft.md` and the crosswalk folder's `build.py`, `crosswalk.ttl` and `sources.md`, and this table with them, so that the checker stays green at the move. It also rewrites section 7's row for the crosswalk page, which names the three old crosswalk paths, and the prose of this record that names the old glossary path, the crosswalk folder or its `build.py`: the line under the title, the list of sources in section 1, the paragraph before section 4's page table, the last paragraph of section 7 and this section. R-6 requires every tracked file outside the history set to name the new paths, so the move unit finds them with a search of this file rather than by this list.

## 10. The questions for phase 6's opening sprint (U1)

To be written by U1.
