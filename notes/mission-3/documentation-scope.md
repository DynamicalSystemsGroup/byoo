# The documentation site's scope: audiences, pages and first release

A design input to Mission 3's phase 6, written in the approved glossary's words (`docs/vocabulary/glossary.md`). It is read by `tests/scripts/test_documentation_scope.py`, which fails on the faults named in section 4. Its form is fixed: the tree of section 3, the page table of section 4, the concept map of section 5, the list and coverage table of section 6, the generated table of section 7, the table of checks of section 8 and the numbered questions of section 10 are read by that test, and the other sections are prose.

## 1. Purpose and status

This record is the input to phase 6's opening sprint. It lays out the documentation site's information architecture for the four audiences of mission goal G9 (designers, players, governance and the custodian): which pages there are, in which of the four quadrants (tutorial, how-to guide, explanation, reference), what feeds each, which are generated, in which phase each is written, and which belong to the first release. The sprint's own design is recorded in the mission's D-6 and D-12, extended; this record is not that design. It configures nothing, writes no page and no generator, and chooses no tool beyond the mission's MkDocs, Material and mkdocstrings (R-14): any other tool is a trade study of the sprint (R-18).

Status: sections 1 to 10 are written, the later ones being the checks the build must pass (8), the record of the move (9) and the questions for the sprint (10). The pages and their sources stand at the repository as it is today: Mission 3's own records (the corrected contracts, the base, the examples) do not exist yet, so a source that does not exist is named by the phase that writes it, `phase 3` to `phase 6`, and the test checks that a path named does exist.

**What it was read from.**
- `MISSION-3.md` (G9, D-4, D-9, R-11, R-14, R-18 to R-21, D-13); `work-packages/WP21-scope-of-work.md` and its defaults.
- `work-packages/MISSION-2-closing-plan.md`, section 1 (the 18 concepts) and section 2 (the example cases); `work-packages/WP19-carve-list.md`, "Hand-off to the documentation".
- `notes/mission-2/audits/docs.md`, Mission 2's survey of the documentation and its proposed site. It is written in older words: its "operator" is today's player and its "command" is governance. It is recast here, not copied.
- `scripts/check.sh`, `.github/workflows/ci.yml` and `pyproject.toml` as they stand, for where each check of section 8 can run today and what the project's dependency groups hold.
- The approved glossary, sections 1 to 6 for the audiences and sections 8 and 9 for the words to avoid and the names retired; its crosswalk (`docs/vocabulary/crosswalk/`).
- The design records and the specification: `notes/mission-2/logical/`, `notes/mission-2/physical/`, `notes/mission-2/functional/`, `spec/`, `tests/support/` and the examples under `spec/*/examples`; Mission 3's notes (`notes/mission-3/`, `notes/directions/views-and-reporting.md`, `notes/architecture-practice.md`).
- The first mission's engine and documentation are not in the tree; the documentation is read at `f2d8fcec`, the last commit before the pruning, as `work-packages/WP18-pruning-list.md` says, and the engine at `b19acf7a` (the M5 merge). From `f2d8fcec` this record took shapes and nothing else: `docs/guide/README.md` (a page list with a "who is given what" table, which became the audiences and the page table), `docs/guide/author.md`, `docs/guide/user.md` and `docs/guide/operator.md` (the running of every command and snippet by a test, which R-14 keeps; the custodian's guide, in today's words, as the shape of the custodian pages), `docs/reference/generate.py` and its `README.md` (the generate-and-compare pattern with a `--check`, which the generated pages keep), `docs/release/runbook.md` (its steps are the chief engineer's, so no page takes them) and `docs/mechanics/shapes.md` (that adding a game is writing data, which Tutorial 1 shows). For sections 8 and 10 it also read, in the first mission's tool package, `packages/scat-tools/tests/docs/docs_runner.py` and `test_docs.py` (the pages' fenced code blocks run in order by a test, and a reference page compared with the tool's own `--help`; the shapes of the guides' test and of the command-line reference's currency check) and `conftest.py` (the pinned template those tests clone). No text was copied back.

**Older words that the front door and the figures still carry.** `README.md` and the three figures of `docs/images/` (`abstraction-levels.svg`, `action-arena.svg` and `dependency-structure.svg`) are in the words of Mission 2, and the approved glossary retires many of them: no list written by hand has held them all, so this record gives the search that finds them. It reads the words of the vocabulary check's terms file (`scripts/vocabulary-terms.txt`) and adds the words of the glossary's section 8 (to avoid) and section 9 (code names to change) that carry a retired sense of their own (the ordinary words of section 8, such as 'system', 'model' or 'control', are left out because they would drown the rest). It is a search and not a ruling: phase 6 (the figures) and phase 7 (the README) run it again when they edit those files, and judge each hit by its sense. Run it from the repository root with `python3`:

```python
import glob
import re

terms = []
for line in open("scripts/vocabulary-terms.txt", encoding="utf-8"):
    if line.startswith("[allowed]"):
        break
    line = line.strip()
    if line and not line.startswith("#") and ":" not in line:
        terms.append(line)
extra = "operator instance class ontology polic(?:y|ies) oracle logging socket port protocol surface tier queries answer measurement cause effect"
pattern = re.compile(r"\b(?:%s)(?:s|es)?\b" % "|".join(terms + extra.split()), re.I)
for path in ["README.md", *sorted(glob.glob("docs/images/*.svg"))]:
    for number, line in enumerate(open(path, encoding="utf-8"), 1):
        for hit in pattern.finditer(re.sub(r"<[^>]*>", " ", line)):
            print(f"{path}:{number}: {hit.group(0).lower()}")
```

At this head it prints 103 hits (`file:line: word`; the markup of the figures is stripped, so a CSS class is not a hit). By sense:

- **Kept or to judge.** Kept: `README.md:3` 'ontology' (the name's 'bring your own ontology'); `action-arena.svg:56` 'oracles' ('Tools, oracles', machines outside the game); `action-arena.svg:69` and `:93` 'outcomes' (what happens in the world); `dependency-structure.svg:3` and `:76` 'permits' (the ordinary verb); `README.md:40` 'tier' (the merge gate's tier, a level). To judge: `README.md:24` 'surface' and 'pairings' (they name the first mission's parts, where they were true); `dependency-structure.svg:51` 'steps' ('Stages, steps, actions, events'; section 9 retires `step`, say resolving a move); `README.md:7` 'policy' ('holds the mechanism and no policy').
- **The retired sense** (every other hit; the glossary's word in brackets). 'class' and 'classes' (game): `README.md` 3, 5, 7, 8, 14, 16; `abstraction-levels.svg` 3, 44, 46, 53, 55, 71; `dependency-structure.svg` 2, 3, 49, 74. 'instance' and 'instances' (deployment): `README.md` 5, 14, 16, 18; `abstraction-levels.svg` 48, 71; `action-arena.svg` 2, 3, 60. 'operator' and 'operators' (player, participant): `README.md` 5, 16, 18; `abstraction-levels.svg` 3, 65, 73; `action-arena.svg` 2, 3, 66, 85. 'policy' and 'policies', as in 'logging policy', 'role policy' (`README.md:13`) and 'coupling policies' (`README.md:8`) (rules, role, or the part's own name): `README.md` 8, 12, 13, 16; `abstraction-levels.svg` 3, 59, 60, 61; `action-arena.svg` 63, 65; `dependency-structure.svg` 3, 49, 50, 53, 75, 80. 'logging' (ledger; the code names its blocks the ledger pipeline and the ledger rules): `README.md:12`; `abstraction-levels.svg` 3, 59; `action-arena.svg:65`; `dependency-structure.svg` 3, 53, 57, 60. 'domain ontology' and 'process ontology' (world model, rules; the glossary retires 'ontology' on its own except in 'the ontology the user brings'): `README.md` 9, 10; `abstraction-levels.svg` 3, 56, 57; `action-arena.svg` 61, 62; `dependency-structure.svg` 3, 51, 54, 75. 'losses' (metrics): `README.md` 11, 16; `action-arena.svg:64`; `dependency-structure.svg:52`. 'tolerances' (acceptable ranges): `dependency-structure.svg:52`. 'oracle', for a metric's loss functions (the measure computed from the state of play): `dependency-structure.svg` 3, 59.

The search words leave out two that Mission 2's front door uses in a retired sense and that are too common in ordinary English to search blindly: 'command' (governance, as in 'outcomes to command', `action-arena.svg`; README line 18) and 'systems' (README lines 5 and 18); phases 6 and 7 read those lines by eye. README lines 3 and 7 say 'abstract base class' of byoo itself: the object-oriented term, listed above under 'class' because the three levels it names are the retired picture. A search finds words, not omissions: `README.md` line 40 also names the checks of `scripts/check.sh` without the identifiers step. These are inputs, not edits: the rename package held the figures and the front door outside its scope, phase 6 redraws the three figures for the rows that name them ('Home' and 'The levels of architecture') and phase 7 rewrites the README, each in the glossary's words.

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
- A game's lifecycle has two halves and the tree keeps them apart. CI/CD serves the custodian, who puts each adopted version into use, and is essentially verification: its guide is a custodian page. CA/CP serves the other stakeholders as their common operating picture of how play is going, and supports validation: it has a how-to page for each of governance, designers and players (the template's CA/CP guide is the designers'), and one explanation page, "A game as a live application", for everyone, so that the two halves are visible in the tree.
- The contexts of use are an explanation page, "Contexts of use", and nothing in it tells a test from a fieldsite: one game is the same whichever it is played in.
- The reference has a page for each slot's contract and each hookup's contract, where the survey had one page of contracts.
- The examples gallery carries the table of each game's world model, rules and game profile (R-20); the glossary and the crosswalk are reference pages (D-9); the requirements trace and the design records' page (generated glossaries, requirements and figures) are kept.
- Where the survey had three tutorials for the designer, there are four: the fourth is the player's first turn.

## 4. The page table

One row for each page of the tree. The columns are fixed, and the test reads them:
- **Audience** is one of `designer`, `player`, `governance`, `custodian` or `all`.
- **Quadrant** is one of `tutorial`, `how-to`, `explanation` or `reference`. The examples gallery is a catalogue generated from the examples, so it is placed in reference.
- **Fed by** is a list separated by `;` of repository paths in backticks, each existing in the tree, or `phase N` (N from 1 to 6) for a source that does not exist yet.
- **Generated** is `-`, or `generator: <path or phase N>; check: <path or command>`: a generator that exists is named by its path (several are separated by `,`), one still to be written by the phase that writes it, and the check says what keeps the page current. A page is generated when it equals a generator's output, or when it carries a figure that a generator draws (section 7); the check then keeps the page, or the figure, current.
- **Written in** is `phase 5` or `phase 6`, or `phase 7` for the front doors.
- **First release** is `yes` or `later`.

Each audience has a tutorial or how-to page and an explanation page of its own, in the table and again in the first release. The glossary's page is the approved glossary included as it is and is not generated, so its Generated cell is `-`: a test of phase 6 checks that the page equals its source (`docs/vocabulary/glossary.md`), and section 7 will say so.

| Page | Audience | Quadrant | Fed by | Generated | Written in | First release |
|---|---|---|---|---|---|---|
| Home | all | explanation | `README.md`; `docs/images/abstraction-levels.svg`; `docs/images/action-arena.svg`; `docs/images/dependency-structure.svg`; `docs/vocabulary/glossary.md` | - | phase 6 | yes |
| The repository's front doors | all | reference | `README.md`; `AGENTS.md` | - | phase 7 | later |
| Tutorial 1: your first game | designer | tutorial | `spec/logical/examples/minimal.py`; `tests/physical/test_phys_example_minimal.py`; phase 5 | - | phase 6 | yes |
| Tutorial 2: a full game with roles, metrics, a ledger and playbooks | designer | tutorial | `spec/logical/examples/game.py`; `tests/physical/test_phys_example_game.py`; phase 5 | - | phase 6 | later |
| Tutorial 3: revise a game and compare two deployments | designer | tutorial | `notes/mission-2/physical/deployment.md`; phase 5 | - | phase 6 | later |
| Tutorial 4: take your first turn | player | tutorial | `spec/logical/listing.py`; `tests/support/listings.py`; phase 5 | - | phase 6 | yes |
| How to fill the world model and the rules | designer | how-to | `spec/logical/declarations.py`; `spec/logical/components.py`; `notes/mission-2/functional/conceptual.md`; phase 3 | - | phase 6 | yes |
| How to add roles and players' identity | designer | how-to | `spec/logical/declarations.py`; `spec/logical/components.py`; `notes/mission-2/research/RS7-rbac-authority.md`; `notes/mission-2/physical/decisions/PD-7-role-policy-authority.md`; phase 3 | - | phase 6 | later |
| How to add metrics and acceptable ranges | designer | how-to | `spec/logical/declarations.py`; `spec/logical/components.py`; `notes/mission-2/functional/spec.md`; `notes/mission-2/architecture/trade-studies/blocks-and-metrics.md`; phase 3 | - | phase 6 | later |
| How to keep a ledger and write playbooks | designer | how-to | `spec/logical/declarations.py`; `spec/logical/components.py`; `docs/vocabulary/glossary.md`; phase 3 | - | phase 6 | later |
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
| How to read the listing and its playbook | player | how-to | `spec/logical/listing.py`; `tests/support/listings.py`; `notes/mission-2/logical/crew-stations.md` | - | phase 6 | later |
| How to bring an agent to a game as a player | player | how-to | `docs/vocabulary/glossary.md`; `notes/mission-2/logical/crew-stations.md`; phase 5 | - | phase 6 | later |
| How to set goals, acceptable ranges and resources | governance | how-to | `docs/vocabulary/glossary.md`; `notes/directions/views-and-reporting.md`; phase 5 | - | phase 6 | later |
| How to read reporting and the common operating picture | governance | how-to | `notes/directions/views-and-reporting.md`; phase 5 | - | phase 6 | yes |
| How to adopt a revision and adjudicate an outcome | governance | how-to | `docs/vocabulary/glossary.md`; phase 5 | - | phase 6 | later |
| How to deploy a game and build its image | custodian | how-to | `notes/mission-2/physical/deployment.md`; `notes/mission-2/physical/decisions/PD-9-image-base.md`; `notes/mission-2/research/RS5-mcp-images.md`; phase 4 | - | phase 6 | yes |
| How to keep the logs, the stores and the keys | custodian | how-to | `notes/mission-2/physical/decisions/PD-4-log-store.md`; `notes/mission-2/physical/decisions/PD-5-state-and-job-stores.md`; `notes/mission-2/research/RS4-event-logs.md`; phase 4 | - | phase 6 | later |
| How to put an adopted version into use and calibrate hookups | custodian | how-to | `notes/mission-2/logical/boundaries.md`; phase 5 | - | phase 6 | later |
| The slots, the hookups and their contracts | designer | explanation | `notes/mission-2/architecture/README.md`; `notes/mission-2/logical/README.md`; `notes/mission-2/physical/component-map.md`; `MISSION-2-primer.md` | - | phase 6 | yes |
| What a game must, should and may have | all | explanation | `notes/mission-2/game-variants.md`; `docs/vocabulary/glossary.md`; `notes/mission-2/se-spine.md` | - | phase 6 | later |
| Contexts of use | all | explanation | `notes/mission-2/logical/crew-stations.md`; `notes/mission-2/logical/boundaries.md`; `docs/vocabulary/glossary.md` | - | phase 6 | yes |
| Players, agents, roles and the listing | player | explanation | `notes/mission-2/logical/crew-stations.md`; `tests/support/listings.py`; `notes/mission-2/logical/figures/listing-game.mmd` | generator: `tests/support/listing_figures.py`; check: `tests/support/test_support_listing_figures.py` | phase 6 | yes |
| Governance and the outer loop | governance | explanation | `docs/vocabulary/glossary.md`; `notes/directions/views-and-reporting.md`; `notes/mission-2/se-spine.md` | - | phase 6 | yes |
| Shared goals and potential games | designer | explanation | `notes/mission-2/functional/spec.md`; `notes/mission-2/architecture/math-spec.md`; `notes/mission-2/functional/figures/resolution.mmd` | generator: `spec/functional/figures.py`; check: `tests/functional/test_functional_figures.py` | phase 6 | later |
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
| Reference: the glossary | all | reference | `docs/vocabulary/glossary.md` | - | phase 6 | yes |
| Reference: the crosswalk | all | reference | `docs/vocabulary/crosswalk/crosswalk.ttl`; `docs/vocabulary/crosswalk/sources.md` | generator: `docs/vocabulary/crosswalk/build.py`; check: uv run python docs/vocabulary/crosswalk/build.py --check and a phase 6 test that the page equals the file the build writes | phase 6 | yes |
| Reference: the requirements trace | designer | reference | `notes/mission-2/physical/trace.md`; `notes/mission-2/logical/requirements.yaml`; phase 4 | generator: `spec/physical/trace.py`, phase 6; check: tests/physical/test_physical_generators.py and a phase 6 test of the new trace | phase 6 | later |
| Reference: the standards map | designer | reference | `notes/mission-2/physical/interface-standards.md` | - | phase 6 | later |

## 5. The concept map

Each of the closing plan's 18 concepts (`work-packages/MISSION-2-closing-plan.md`, section 1; rows `C1` to `C18`) and each of the four rows of the carve list's "Hand-off to the documentation" (`work-packages/WP19-carve-list.md`; rows `H1` to `H4`, in the order of its table: the closing plan's concepts 1, 3, 5 and 10) is placed here, on the pages of section 4 that carry it, or with the reason that it is not documentation. The names are the closing plan's, so that the checker can compare them with its table; where a name uses a word the glossary retires ('socket', 'policy', 'command', 'model', as the closing plan's names C2, C4, C8 and C11 have them), the pages use the glossary's (slot, rule, governance, world model). Where several pages serve a concept the principal ones are named. A concept that is design only, or the business of the examples and the tests, would carry a reason in the last column and `-` in the one before; none of the 22 does.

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

**The listings and fixtures.** The purpose of the listings, what a role is given at a stage as its listing, drawn from the declarations, appears on the players' pages named in C3 and H2: the explanation "Players, agents, roles and the listing", which carries the figure its generator draws, and "How to read the listing and its playbook". The purpose of the fixtures, the emulated world and its faults, which are test support and are never shipped with byoo, appears in "How to build an emulated world and its faults" and, for the contexts they let a game be tried in, in "Contexts of use". The tree has no page called a reference to the emulated world: that how-to is its reference until the sprint decides otherwise (a question for section 10).

## 6. The first release

The first release is the 32 pages marked `yes`, of 59. It is a set that meets the mission's D-9, R-11, R-14 and R-21 and gives each of the four audiences a tutorial or how-to page and an explanation page, and it adds the pages that the calls below name; the later pages are written as their sources become ready. The five guides written in phase 5 (the template's two and the preconfigured games' three) are bound to the examples and are written with them, so phase 6 only includes them.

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

Of the 32 pages, 17 are what the requirements and the audiences' minimum need: the 12 pages of the coverage table (the API, the glossary, the crosswalk and the examples gallery; the two how-to guides for taking a turn, the custodian's guide to the image and the reference to the command line and the MCP tools; Tutorial 1 and the guides to the three preconfigured games) and 5 more that give each audience a tutorial or how-to page and an explanation page (the explanations of the slots, of the players' listing, of governance and of the facilities, and the governance how-to on reporting). The other 15 are additions, in four calls that are the record's own and are open to the sprint.

1. *Phase 5 and G11 (4 pages).* The template game's two guides and the explanation of a game as a live application are written in phase 5 with the template, and G11, CI/CD for the custodian and CA/CP for the other stakeholders, is one of the tools that the mission's spine, a balance with expressivity, has byoo offer. The ACE's call of 28 Dec at 03:18 gives the common operating picture to every stakeholder but the custodian, so the player's how-to on it stands beside the governance how-to and the designer's CA/CP guide.
2. *The contract pages of what a game must have (5 pages).* The slots the glossary says a game must fill are the world model and the rules, and the base supplies the hookup contracts (the mission's account of the base), so their contract pages are first-release pages and those of the five optional slots are later: a full game's roles, metrics, ledger, playbooks and couplings are first documented in their how-to pages and the API reference.
3. *Two pages with a stated purpose (2 pages).* Home is the front page and carries the name, the two principles and, in short, what a game must, should and may have (concepts 16 to 18 of the concept map), which is why the longer explanation of that is later. How to run two deployments side by side is the designer's task in the mission's own account ("runs two deployments of it side by side").
4. *Four pages with no stated reason.* Tutorial 4, Contexts of use, and the designer's how-tos for filling the world model and the rules and for hooking up sensors, actuators and oracles are in the first release by the record's call alone, open to the sprint, which may move any of them to later.

The reading order of each audience's first-release pages is this, tutorials first, then how-tos, explanations and reference pages; the test compares it with the rows marked `yes`.

| Audience | Pages in reading order |
|---|---|
| designer | Tutorial 1: your first game; How to fill the world model and the rules; How to hook up sensors, actuators and oracles; How to run two deployments side by side; Guide: the template game's CA/CP; Guide: preconfigured game A; Guide: preconfigured game B; Guide: preconfigured game C; The slots, the hookups and their contracts; The examples gallery and the table of their games; Reference: the world model slot; Reference: the rules slot; Reference: the API |
| player | Tutorial 4: take your first turn; How to take a turn through MCP; How to take a turn from the command line; How to read the common operating picture as a player; Players, agents, roles and the listing; Reference: the command line and the MCP tools |
| governance | How to read reporting and the common operating picture; Governance and the outer loop |
| custodian | Guide: the template game's CI/CD; How to deploy a game and build its image; The facilities: what the custodian provides; Reference: the sensor hookup; Reference: the actuator hookup; Reference: the oracle hookup |
| all | Home; Contexts of use; A game as a live application: CI/CD and CA/CP; Reference: the glossary; Reference: the crosswalk |


## 7. What is generated and from what

A generated page is of one of two kinds. Most equal the output of a generator; two are written text that carries a figure a generator draws, 'Players, agents, roles and the listing' (the listing figure) and 'Shared goals and potential games' (the functional figures). A check keeps the generated part current: that part is never edited, the generator is, and the check fails when the two differ. The table is derived from the generated rows of the page table (section 4), and the test reads both and fails when they differ either way: each generated row appears, with the same sources, generator and check, and `Exists now` is `yes` only when every generator path exists at this commit and `no (phase N)` when the generator is still to be written in phase N. It reads `no (phase N)` whenever the generator cell names a phase, even where an existing generator is part of it (the requirements trace: `spec/physical/trace.py` exists, and the new trace is written in phase 6).

| Page | Source | Generator | Check | Exists now |
|---|---|---|---|---|
| Players, agents, roles and the listing | `notes/mission-2/logical/crew-stations.md`; `tests/support/listings.py`; `notes/mission-2/logical/figures/listing-game.mmd` | `tests/support/listing_figures.py` | `tests/support/test_support_listing_figures.py` | yes |
| Shared goals and potential games | `notes/mission-2/functional/spec.md`; `notes/mission-2/architecture/math-spec.md`; `notes/mission-2/functional/figures/resolution.mmd` | `spec/functional/figures.py` | `tests/functional/test_functional_figures.py` | yes |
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
| Reference: the crosswalk | `docs/vocabulary/crosswalk/crosswalk.ttl`; `docs/vocabulary/crosswalk/sources.md` | `docs/vocabulary/crosswalk/build.py` | uv run python docs/vocabulary/crosswalk/build.py --check and a phase 6 test that the page equals the file the build writes | yes |
| Reference: the requirements trace | `notes/mission-2/physical/trace.md`; `notes/mission-2/logical/requirements.yaml`; phase 4 | `spec/physical/trace.py`, phase 6 | tests/physical/test_physical_generators.py and a phase 6 test of the new trace | no (phase 6) |

The generators that exist now are the glossary renderers (`spec/functional/glossary.py`, `spec/logical/glossary.py`), the requirements renderers (`spec/functional/requirements.py`, `spec/logical/requirements.py`), the figures (`spec/functional/figures.py`, `spec/logical/figures.py`), the component map (`spec/physical/component_map.py`), the requirements trace (`spec/physical/trace.py`, which the new trace extends), the crosswalk build (`docs/vocabulary/crosswalk/build.py`) and the listing figures' generator (`tests/support/listing_figures.py`). Each keeps its own currency check, named in its row, and none is changed by this package but for the path and the words 'the approved glossary' in the build's text (section 9); the move relocated the crosswalk build with its source. The glossary is included as it is, not generated, and its Generated cell is `-`: a test of phase 6 checks that the page equals `docs/vocabulary/glossary.md`. The crosswalk page is the file the build writes (`crosswalk.md`, beside its Turtle source), kept current by the build's `--check`, and included as it is; a phase 6 test checks that the page equals that file, and it is named in the page's Check cell here and in section 4.

## 8. The checks the build must pass

These are the checks that the future site's build must pass. None is configured now: there is no `mkdocs.yml` and no `docs` dependency group, and the documentation tools are not installed. Phase 6 configures the site's build checks, after its opening sprint's design is accepted (R-18), and the sprint may change the tools named here by trade study; the docstring lint and the guides' tests come with the base (phase 4) and the examples (phase 5). The table fixes what each check does, where it can run given what exists today, what it needs and the phase that adds it. Two homes exist today. `scripts/check.sh` runs the tests, then the lint, format, lock, attribution, crosswalk, vocabulary and identifiers steps; `scripts/check.sh --full` sets `BYOO_FULL` so that the slow tests run too, and it is what the merge gate runs; `scripts/check.sh --checks` runs its steps without the tests. CI's `tests` job runs the whole test suite with `BYOO_FULL`, and its `checks` job runs `scripts/check.sh --checks`. A step added to `scripts/check.sh` outside its tests therefore runs in CI's `checks` job, and in the fast run too unless it is gated on `BYOO_FULL`, which CI's `checks` job sets (so Q13's option (a) needs that gate); a test runs in `--full` and in CI's `tests` job. Where the record cannot yet say, the cell says `phase 6 decides` or `nightly`.

| Check | What it does | Runs where | Needs | Phase that adds it |
|---|---|---|---|---|
| The strict build | The site builds with every warning an error: a page missing from the navigation, a broken internal reference, an API reference that cannot resolve what it documents | A step of `scripts/check.sh` outside its tests, so `--full` and CI's `checks` job; whether the fast run builds too is a question for the sprint (Q13) | MkDocs, Material and mkdocstrings in a `docs` dependency group (R-14) | phase 6 |
| The docstring lint | NumPy-style docstrings on the public API, enforced by the scientific-Python guide's ruff rules (the `D` rules with the NumPy convention), which keeps the API reference readable | The existing `lint` step, `ruff check .`, so `--full` and CI's `checks` job | ruff, already in the `dev` group, with the `D` rules selected for the base's public API (no `D` rule is selected today: `pyproject.toml` has no `select`) | phase 4 |
| The guides' code run as tests | Every command line and snippet in a guide executes in a test, in an empty folder, and the results the page shows are the ones the test saw (R-14, R-21). The first mission's guides did this, read at `f2d8fcec`: a runner ran each page's fenced blocks in order | A test, so `--full` and CI's `tests` job | pytest, the base and its examples, and a way of reading the code out of a page (Q7) | phase 5 |
| The link check | Internal links and their anchors resolve; whether outside links are checked is a question for the sprint (Q14) | The strict build where MkDocs validates links, else `phase 6 decides` | MkDocs's own link validation, or a link checker chosen by trade study (Q1) | phase 6 |
| The generated pages' currency | Each generated page, or the generated part of a page, equals its generator's output, by the generator's `--check` or by a test, as section 7 names for each page; the generators that exist keep the checks they have today | The tests, so `--full` and CI's `tests` job, and the crosswalk's `--check` step of `scripts/check.sh`, so CI's `checks` job | The generators of section 7, and for the pages of phase 6 their generators and tests | phase 6 |
| The included pages equal their sources | The glossary page equals the approved glossary and the crosswalk page equals the file its build writes, in whichever way the site includes them (Q2) | A test, so `--full` and CI's `tests` job | pytest and the two sources; nothing, if the site serves the files in place | phase 6 |
| The examples' served pages and commands | A served example, its command line and its image (R-11) behave as the page says: the page's command line runs against the served game, and the image definition builds | `nightly` or `phase 6 decides`, because an image build is slow and needs a container tool | pytest, the served examples of phase 5 and a container tool | phase 6 |
| The vocabulary check over the docs | The vocabulary check of WP20 (`scripts/check_vocabulary.py`, a step of `scripts/check.sh`) scans the pages for the glossary's retired words once `docs/` holds pages, as its scope says it takes the documentation's paths when they are written | The existing `vocabulary` step, so `--full` and CI's `checks` job | The check's terms file, and the scan extended to `docs/`: it reads Python today, so reading Markdown is a change of the checker that the sprint decides, not only a longer list of paths | phase 6 |

The test of this record reads this table: its columns, a value in every cell, a phase written `phase N` with N from 1 to 6, and a row for each of the first five checks above, the five the scope names.

## 9. The move of the glossary and the crosswalk

The package's last unit, after WP20's acceptance, moved the approved glossary to `docs/vocabulary/glossary.md` and the crosswalk folder (`crosswalk.ttl`, its build `build.py`, the table `crosswalk.md` that the build writes, and `sources.md`) to `docs/vocabulary/crosswalk/`. The five `git mv`s are a commit of their own, so that `git log --follow` and `git blame` reach the history from the new paths; the glossary's content was not edited. The destinations avoid the paths the first mission's pruning deleted (`work-packages/WP18-pruning-list.md`: `docs/reference/` and `docs/glossary/`), and the glossary's one relative link to the crosswalk stays valid because the two keep their relative places. In the moved crosswalk files the old folder's path and the words 'the glossary draft' became the new path and 'the approved glossary', and `crosswalk.md` was rebuilt by its builder. A one-line pointer stays at the glossary's old path (`notes/mission-2/glossary-draft.md`) and a `README.md` in the old crosswalk folder (`notes/mission-2/crosswalk/`), because the records of history cite them; those records (`work-packages/`, `MISSION-2*.md` and `MISSION-3.md`) are not edited, except that `work-packages/WP18-pruning-list.md` gained a row for the four crosswalk paths the move took, and its totals. Every other tracked file names the new paths, except this record and the test of the move, which name the old ones as data. `tests/scripts/test_documentation_scope.py` checks the new paths and the glossary's link, the pointers, that no other file names an old path, that `git log --follow` reaches each moved file's first commit, and that `docs/images` holds the three figures. The merge of `dev` into `main` has to be a merge commit and not a squash, which would flatten the renames and their history.

## 10. The questions for phase 6's opening sprint

The sprint records its design in the mission's D-6 and D-12, extended; this list is its input, not its design. Each question names the options the record sees, the record's recommendation as a default (the sprint may take another, and records why), and why the question matters. The questions are numbered `Q1` to `Q14`, and the test reads them: they are consecutive, each has a recommendation, and there are at least eight.

**Q1. Which tools beyond MkDocs, Material and mkdocstrings does the site need?** Options: (a) none, relying on MkDocs's own link validation and Material's features; (b) a link checker, a gallery generator and versioned documentation, each by trade study. Why it matters: each new dependency comes from a recorded trade study (R-18), and the checks of section 8 name a link checker only if one is chosen.

Recommendation: (a) for the first release; add a tool only when a check of section 8 cannot be met without it, and record the study.

**Q2. Does the site include the glossary and the crosswalk pages where they are, or copy them?** Options: (a) serve them in place: after the move they sit under `docs/vocabulary/`, which the site reads, so the page is the file; (b) copy them at build time and test that the copy equals the source; (c) include them into a page by a Markdown extension. Why it matters: it decides whether the "page equals its source" checks of sections 4 and 7 are real tests or hold by construction.

Recommendation: (a); then the glossary needs no check of its own beyond its place in the navigation, and the crosswalk keeps its build's `--check`.

**Q3. What does `exclude_docs` hold for the crosswalk folder?** Options: (a) exclude the build script and the Turtle file and publish `crosswalk.md` and `sources.md`; (b) publish the Turtle file as a download; (c) exclude all but `crosswalk.md`. Why it matters: files in the site's source folder that are not pages are warnings of the strict build or are published by accident.

Recommendation: (a), which is the scope's default.

**Q4. Where do the generated pages live, and are they committed?** Options: (a) committed under `docs/`, each with a currency check as the first mission's generate-and-compare pattern had (read at `f2d8fcec`); (b) written at build time and never committed; (c) committed for pages fed by tables of the records (the contracts, the design records, the trace, the gallery) and built for the API reference. Why it matters: a committed page can be reviewed and diffed but needs its check (R-4); a built page cannot drift but cannot be read in review.

Recommendation: (c).

**Q5. How far does the API reference reach: does it cover `tests/support/`?** Options: (a) the base's public API only; (b) the base plus the specification's declarations in `spec/`; (c) both plus `tests/support/` (the emulated world, the listings and the harness). Why it matters: the docstring lint of section 8 covers what the reference covers, and `tests/support/` is test support that is never shipped with byoo.

Recommendation: (a), with the contract pages carrying the specification's slots and hookups and the how-to guides for the emulated world and the harness carrying `tests/support/` (section 5).

**Q6. Where does the examples gallery come from, and how is the R-20 table kept true?** Options: (a) each example declares its world model, its rules and its game profile as data, and the page and the table are rendered from them; (b) a hand-written table that a test compares with the examples. Why it matters: R-20 asks for a table of each game's world model, rules and game profile, and a table written by hand can disagree with the examples it describes; the examples do not exist before phase 5.

Recommendation: (a) if phase 5's design lets an example carry its profile as data, else (b) until it does.

**Q7. How does the guides' code run as tests?** Options: (a) a runner reads each page's fenced blocks and runs them in order, the first mission's way (read at `f2d8fcec`), with a tag for blocks that never run; (b) the code lives in tests and the page includes marked regions of them, with the command lines run by the same tests; (c) both. Why it matters: R-14 and R-21 require it, and the choice decides whether a page can ever show code its test did not run.

Q7 is for both sprints: phase 5's opening sprint picks the mechanism for its guides and phase 6's opening sprint confirms or changes it for the site (R-18: no code before a sprint's design is accepted).

Recommendation: (b) if the sprint's study shows that snippet inclusion, which Material's Markdown extensions already provide, also covers command lines and their output, and a check rejects fenced blocks not included from a test; else (a), the shape proven in the first mission.

**Q8. In what order do phases 5 and 6 write the guides and the pages?** Options: (a) as section 4 has it: the five guides of games to start from are written with their examples in phase 5, as Markdown that nothing builds yet, and every other page in phase 6; (b) all pages in phase 6; (c) the site's skeleton in phase 5, so that the guides are built as they are written. Why it matters: R-18 forbids documentation code before phase 6's design is accepted, and the guides' tests are bound to the examples.

Recommendation: (a), with the guides' tests added in phase 5 and the strict build reaching them in phase 6.

**Q9. Which content of Mission 2's survey and the first mission's guides is reused?** Options: (a) shapes only, as this record did: the page list and its table of who is given what, the running of every snippet, the generate-and-compare pattern; (b) selected passages recast in the glossary's words; (c) nothing. Why it matters: both are written in older words (the survey's "operator" is today's player and its "command" is governance; the first mission's "operator" is the custodian), so a copied passage carries retired senses (R-7).

Recommendation: (a); Mission 2's survey stays a history record, and section 4 supersedes its proposed tree.

**Q10. How is the site versioned against the library?** Options: (a) one site for the current release, showing the library's version; (b) versioned documentation, one build for each release; (c) the site built from a tag by whoever publishes. Why it matters: publishing is the chief engineer's act and versioned documentation is a later page and a trade study (non-goals), but the choice changes what the strict build and the links must handle.

Recommendation: (a) for the first release.

**Q11. Where do the front doors sit, and whose are they?** Options: (a) `README.md` and `AGENTS.md` stay at the repository's root, written in phase 7 by the chief engineer's deliverable D-11, and the page "The repository's front doors" points to them; (b) the site includes them; (c) the site holds copies. Why it matters: a front door that the site copies is a second text to keep current, and `AGENTS.md` is for agents working in the repository, not for the site's readers.

Recommendation: (a); Home reads `README.md` as a source and the sprint designs no more of them.

**Q12. How are pages named in the checks, given that a page rename needs a test edit?** The test of this record names pages by title in its `REQUIRED` map (which first-release pages meet each requirement), and the tree of section 3 repeats the table's titles. Options: (a) keep titles, so a rename edits the test with the record, as now; (b) give each page an identifier that the checks read; (c) when the site's navigation file exists, read the tree from it and drop the tree of section 3. Why it matters: two copies of the tree drift, and the check of this record cannot decide which should be the source.

Recommendation: (a) until the navigation exists, then (c).

**Q13. Where do the strict build and the link check run?** Options: (a) in `scripts/check.sh --full` and CI's `checks` job only; (b) in every run of `scripts/check.sh`; (c) in a job of their own in CI. Why it matters: the fast run is meant to take minutes, a build of the site with an API reference may not, and a job of its own cannot be reached from the merge gate.

Recommendation: (a), the same rule as for slow tests; revisit if the build is under about 20 seconds.

**Q14. Are outside links checked?** Options: (a) not checked; (b) checked on a schedule (`nightly`); (c) checked in the build. Why it matters: a check that reaches the network fails for reasons the change did not cause, and a merge gate must not.

Recommendation: (b) if a link checker is adopted at all (Q1); the build checks internal links and anchors only.
