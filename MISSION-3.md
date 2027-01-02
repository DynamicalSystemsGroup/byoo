# Mission 3: the byoo base, in the glossary's vocabulary

| | |
|---|---|
| **Status** | **Approved** by the chief engineer, verbally, 27 Dec 2026, 16:27 (`work-packages/MISSION-3-decisions.md`), with its defaults. **Amended** for phase 3 on his approval, 1 Jan 2027, 16:09 (`notes/mission-3/design/mission-amendment.md`). |
| **Supervisor (accountable)** | mzargham |
| **Records** | Acceptance: his merge of the closing milestone PR (M8) |
| **Home** | `DynamicalSystemsGroup/byoo` (public), on `dev`, merged to `main` by him at each milestone |
| **Inputs** | The approved glossary (`docs/vocabulary/glossary.md`), its crosswalk and game profiles; Mission 2's architecture and executable specification (`spec/`); the closing plan (`work-packages/MISSION-2-closing-plan.md`); his rulings of 27 Dec 2026 (`work-packages/MISSION-2-decisions.md`); the code inventory (`notes/mission-3/code-inventory.md`); patterns for couplings as typed oracles, from his earlier policy-engine prototype (`notes/mission-3/coupling-oracle-patterns.md`) |

## Intent

byoo is a framework for importing an ontology, specifying a game, and putting it into operation, so that participants at a fieldsite take purposive, coordinated action. Mission 2 settled what that means: an architecture, an executable specification, and a glossary of 81 terms (92 after the rulings of 29 and 30 Dec 2026). Mission 3 builds the base for the games the glossary describes.

Every game is a dynamic game. A game fills slots with components that meet each slot's contract:
- it **must** have a world model and rules, the two parts of the ontology the user must bring;
- it **should** have roles, metrics, a ledger and playbooks;
- it **may** have couplings.

The base supplies the machinery that resolves moves, the slot contracts, and the hookup contracts through which a game takes readings from the world, actuates it, and puts questions to oracles. What orders moves is a slot, defined by what any engine in it must do: put moves in one agreed order, settle each write in its call or by a later receipt, and give the same order and results on every replay. Anything that does so can fill it. The base alone is the default; games that declare sequencing rules take an adopted engine, which the custodian runs, pinned, and which is not a dependency of the core. The user brings the rest. A game sits inside an organisation: governance, the designer, the custodian and the players. Players act inside the game; the other three act on it, in layers of the governance surface. The designer configures and adjusts the game within the ranges governance sets; the custodian runs and changes its facilities (the engine, the hookups, delivery); governance keeps the goals, the ranges and the rules of change. With delivery in place, a designer's change may reach the game as little more than a merged pull request. Players, people and agents, play it.

A game is a live application, not software that shipped once. It needs CI/CD, to test each revision of its code and hand the adopted version to the custodian's deployment, and CA/CP, to monitor how it behaves in play and assess whether it is achieving governance's goals. CI/CD serves the custodian, and is essentially verification: the game is as adopted and runs as written. CA/CP serves the other stakeholders, as their common operating picture, and supports validation: their judgement of whether the game is fit for its purpose at the fieldsite.

**The nearest analogy is a production ML pipeline.** It is not the same, but nothing closer exists. A pipeline hooks up to data sources and downstream consumers, and is made of typed building blocks, with abstract and concrete standards deciding what can plug into what. The analogy runs deep: as in an ML library, components are parameterised classes that the designer fits. Here fitting need not mean fitting from data, though nothing rules out learned components; an ML pipeline of classifiers or regressors can itself be a player's policy, mapping features of the state of play to moves. byoo keeps that discipline and makes one shift: actors are in the loop, so a game is a dynamical system (distributed control and a dynamic game), not a computational DAG. Mission 3 keeps byoo's patterns as familiar as possible, and says plainly where it departs from that prior art and why.

**The spine is a balance.** byoo offers tools that make a game easy to build and govern: the slots, the machinery, CI/CD and CA/CP (G4, G5, G11). It preserves expressivity: it stays unopinionated about the world model and the rules, keeps the stack lean (G7, G10), and is proved on diverse games (G8, R-20). Each design choice in this mission is judged against both.

Mission 3 opens with the work Mission 2 left: the tree is pruned to what is on mission, the context of use is carved out of the design, and the records and specification take the glossary's words. The first mission's engine is deleted in that pruning: referenced, not retained. This is not a blank sheet: two missions have iterated quickly towards this deliverable. The new base is built from the specification, taking working code from the engine and the specification wherever it meets the corrected contracts, tested against examples, and documented for its four audiences.

## Stakeholders

| Stakeholder | Stake | Needs |
|---|---|---|
| **Game designers** (primary) | Build and maintain games for a fieldsite; they own the algorithms | To write a game outside byoo's repository, with no byoo code beyond their components; to read it back as the procedure it encodes; to maintain it once deployed, proposing revisions that governance adopts and the custodian puts into use; a common operating picture of how play is going (CA/CP) |
| **Players** | Play the game: people, directly or with an assistant, and agents | A listing of what they may do now and why; results they can rely on; a common operating picture of how play is going (CA/CP); effort lower than without the game |
| **Governance** (background) | Owns the goals and the outcomes, and adjudicates; gives a game its purpose and changes it through the governance surface | Revisions it adopts, in force when adopted; reporting it can trust, as its common operating picture (CA/CP); procedural legitimacy it can prove from the ledger and the record of revisions |
| **Custodian** (background) | Owns the infrastructure: provides the facilities, the hookups among them | byoo to run on its facilities and administer nothing; CI/CD that hands it adopted versions to put into use; logs that go to its own tooling |

Who builds byoo, and who answers for it, is in `ORG.md`; the games it must serve come in as its examples (phases 2 and 5).

## What success looks like

byoo is a dependency of each game: it organises the game and makes it easy to deploy and monitor, without being opinionated about the world model or the rules. A designer writes a game in its own repository, with byoo as a dependency, from the glossary and the guides alone, and runs two deployments of it side by side. Each named game profile, from a bare game to a full game, runs on the same base with nothing added to it. Players see what they may do, and every move resolves to a typed result. byoo cannot tell a game played in a test from one played at a fieldsite, and does not need to. A revision of a game passes its CI/CD to deployment, and its CA/CP shows, while it runs, whether play is achieving governance's goals. The base is smaller than the first mission's engine, and its words are the glossary's.

## Scope at a glance

| In scope | Out of scope |
|---|---|
| Pruning the tree to what is on mission, the first mission's engine included | Keeping off-mission material in the tree: it is referenced at named commits, and what fits is reused from there |
| The base: the slot contracts, the machinery, the hookup contracts, MCP and a command line, an image definition | The fieldsite's own tools and stores, and administering them; the custodian's facilities |
| Examples played against the slot and hookup contracts, to find where the contracts are wrong | The logs' stores and their analysis: the custodian's tooling |
| The examples, one per game profile at least | Organisations' own games; writing oracles for them |
| The documentation site, built locally and strictly, by audience | Changing a game's purpose: governance's |
| The vocabulary applied to code, records, specification and documentation | Changing the glossary, except by his ruling |
| Mission 2's architecture records, conceptual to physical, with their diagrams: kept, and their words brought into the glossary's | Redrawing the architecture: the diagrams keep their structure |

## Goals

- **G1. A tree on mission.** Everything off mission leaves the tree, the first mission's engine and its tests included, with a list of what went and the commit that removed it.
- **G2. The context of use out of the design.** One binding, with no mode and no seal; emulated hookups and faults live only in test support and the examples.
- **G3. One vocabulary.** Code, records, specification and documentation use the glossary's words; the retired names of its section 9 are gone.
- **G4. Slots behind contracts.** Each slot's contract is stated once, assumes no representation, and is met by any component that conforms. Only an ill-formed game is refused, naming the slot and the fault.
- **G5. Machinery that resolves moves.** Queries, writes and executes; typed results (refused, stale, applied, applied and actuated, each with any warning); readings that carry their source; actuations that are qualified and return a receipt.
- **G6. Contracts tested by play.** Examples played against the contracts find where the slot and hookup contracts are wrong before the base is built, and the contracts are corrected first.
- **G7. A thin core.** The core, which is the base without its MCP and command-line adapter, imports no library of a representation, an adapter (MCP or command line) or a standard tool; such tools are components' own dependencies.
- **G8. Examples that test and teach.** Each example is a test fixture and a demonstration, and together they are diverse in subject (their world models) and in their rules of play, and cover every slot, the named game profiles (bare, permissionless, unquantified, memoryless and full), the three actions, and couplings. Three of them are preconfigured games, simple but distinct enough from each other to show the breadth, that a user can hook up to their own fieldsite and use almost out of the box.
- **G9. Documentation by audience.** Tutorials, how-to guides, explanation and reference, organised for designers, players, governance and the custodian, with the glossary and crosswalk in the site.
- **G10. A lean stack, chosen by study.** Existing tools are used where they fit; each is chosen by a recorded trade study that weighs reuse against its upkeep, so the stack stays lean and maintainable.
- **G11. Games as live applications.** CI/CD tests each revision of a game and hands the adopted version to the custodian's deployment; CA/CP monitors play and assesses it against governance's goals, from the metrics, the envelope, the ledger and reporting, with outcomes left to adjudication.

## Non-goals

- Publishing the documentation site or a release to a package index (his acts) *(default)*.
- A graphical interface, a hosted service, performance work *(default)*.
- Persisting or rebuilding the full state *(default)*.
- Libraries of components users can grab and use, organised the way scientific Python packages organise components for pipelines (future scope). Pipelines are linear information processing; byoo's games are loopy knowledge processing, so its libraries will differ in kind.
- Telling a test from a fieldsite in code (glossary: byoo cannot tell the two apart, and does not need to).
- byoo owning identity: it connects to authorities the custodian chooses (R-10).
- Charging players for moves.

## How the work is organised

As in Mission 2, per `ORG.md` and `work-packages/README.md`: every package has an explicit scope before work starts, units are about 600 lines and reviewed fresh before merge, and state lives in files.

## High-level plan

| Phase | Work | Output | Gate |
|---|---|---|---|
| 0. Opening | Pruning (the closing plan's WP18), the engine with it; the carve-back (WP19); the vocabulary applied to records and specification (WP20); the documentation site's scope (WP21) | D-1 to D-4 | ACE; **M6**, his merge |
| 1. Research sprint | Existing tools and standards for each slot and hookup, and for what the code inventory found missing (receipts, playbooks, the logs' interface, the image, CI/CD and CA/CP for games); what the inventory says to reuse | D-12 | ACE |
| 2. Examples against the contracts | Examples played against the slot and hookup contracts, to find where they are wrong (the closing plan's WP16, recast) | D-5 | ACE |
| 3. Design sprint | Detailed design of each slot and hookup, correcting the contracts by what phase 2 found, the result kinds among them (WP17, recast); component trade studies, choosing an existing tool or own code for each part; and the closure: for every part the design names, one working component, provisional and replaceable behind its contract, all run together in an extended fishery, with tests, so the architecture is shown working | D-6, with the closure | His read of the design; the ACE accepts it |
| 4. The base | The base built from the specification, reusing the engine's and the specification's code where it meets the contracts, with its contract suite | D-7 | ACE; **M7**, his merge |
| 5. Examples | A short research and design sprint, then the examples (G8), the three preconfigured games among them (R-21), and a template game with its CI/CD and CA/CP (G11). Building the preconfigured games tests the base: what they show it lacks goes back into the base, and a contract change goes to him (R-15) | D-8, D-13 (D-6, D-7 and D-12 extended) | ACE accepts the sprint's design, then the phase |
| 6. Documentation | A short research and design sprint, then the documentation site, built | D-9 (D-6 and D-12 extended) | ACE accepts the sprint's design, then the phase |
| 7. Close | Simplicity record; front doors; fresh acceptance review | D-10, D-11 | His acceptance; **M8**, his merge |

Phase 2 plays examples against the contracts in the specification, before the base exists; phase 5 builds the examples on the base, as tests and demonstrations, starting from phase 2's. No code for the base, the examples or the documentation site starts before its design is accepted (R-18): phase 3's for the base, and each phase's own opening sprint's for phases 5 and 6. Phase 0's packages are scoped one at a time after this mission is approved; later phases are broken down when the phase before them is accepted *(default)*.

## Deliverables

| ID | Deliverable | Serves |
|---|---|---|
| D-1 | **The pruned tree**, with the list of what was deleted, the commit that removed each part, and the reference commits for the old code: `b19acf7a` on `main` (the M5 merge) and the last commit before the pruning | G1 |
| D-2 | **The carve-back**: the design and specification without the context of use | G2 |
| D-3 | **The vocabulary applied** to records and specification, Mission 2's architecture records and diagrams among them, with a check that fails on the retired code identifiers (R-3) | G3 |
| D-4 | **The documentation site's scope**: its information architecture by audience and what is generated | G9 |
| D-5 | **Examples record**: the examples played against the contracts, diverse in world model and rules, and each place a contract proved wrong | G6 |
| D-6 | **Design record**: the corrected contracts, each slot's and hookup's, with invariants and version; the component trade studies; and the designs of phases 5 and 6's opening sprints | G4, G5, G6, G10 |
| D-7 | **The base**, implementing D-6 and serving each game through MCP and a command line, with an image definition | G3, G4, G5, G7 |
| D-8 | **Examples** covering every slot, the named game profiles, the three actions and couplings; three of them preconfigured games, ready to hook up and use | G8 |
| D-9 | **The documentation site**, with its generated API reference, glossary and crosswalk | G3, G9 |
| D-10 | **Simplicity record**: the base against the first mission's engine | G7 |
| D-11 | **Front doors**: `README.md` and `AGENTS.md`, short and current | G9 |
| D-12 | **Research record**: the existing tools and standards for each slot and hookup, and for each gap, with what byoo takes from each, and where and why it departs; and the research of phases 5 and 6's opening sprints | G6, G10, G11 |
| D-13 | **A game's lifecycle**: a template game, in byoo's tree (for example under `examples/`), whose CI/CD tests and builds each revision and hands the adopted version to a rig in test, publishing nothing; and CA/CP on that running rig | G11 |

## Requirements

| ID | Requirement | Checked by |
|---|---|---|
| R-1 | The paths in the closing plan's section 3 (its repository paragraph), except Mission 2's architecture records and diagrams under `notes/mission-2/`, which are kept; `src/byoo`, `packages/byoo-surface` and the tests that go with them are gone; the deletions are listed with their commits; CI is green after the pruning | A path check against that list; CI |
| R-2 | byoo has one binding, with no mode, seal or flag that tells a test from a fieldsite; emulated hookups exist only under test support and the examples | An import-graph test; a search for mode flags |
| R-3 | Code, records, specification and documentation use the glossary's words: no retired name from its section 9 and no word from its avoid list (section 8) remains, outside history and the decisions files | A check that fails on the retired code identifiers (such as `step`, `land`, `observe`, `Outcome`, `ClassDecl`, `Plant`, `.logging`); a fresh vocabulary review at each gate for the avoided words and for every name retired in one sense only (answer, outcome, oracle, query, class, instance, logging, loss, surface, permit, finding, plant, proposal, tier) |
| R-4 | A game is assembled from components in slots: a world model and rules required; roles, metrics, a ledger, playbooks and couplings optional; only an ill-formed game is refused, naming the slot and the fault | Contract tests; one example for each of a bare game, a permissionless, an unquantified and a memoryless game, and a full game |
| R-5 | Every move resolves to a typed result: refused, stale, applied, or applied and actuated, each with any warning; a query changes nothing; a query of the listing returns it, with the playbook's guidance where there is one | Contract tests planting each result; a listing on a full example |
| R-6 | Readings carry their source and time; an actuation carries the move and player it serves, what was asked and when, and returns a receipt; only an applied write that is not stale can actuate; an oracle takes a question and returns an answer, each with its declared schema | Tests with emulated hookups and an emulated oracle |
| R-7 | Couplings are three-valued, with schemas; a fact that cannot be determined never counts as false | Tests planting each value |
| R-8 | Where a game has metrics, each has an acceptable range, whether play is within the envelope can be checked, metric by metric, and the potential is computable; a game without metrics runs, with no envelope | Tests on an unquantified and a full example |
| R-9 | Where a game has a ledger, it records each move, by whom and why, its result and any actuation; with the version of the game in force, it proves which rules applied to each move | A test reconstructing the version in force for each move |
| R-10 | byoo owns no identity. It connects to an identity authority the custodian chooses, and the roles slot maps what that authority vouches for onto the game's roles. Players play as themselves, so a move on an outside tool is done only if the player's own standing there allows it. A permissionless game checks admissibility only | Tests of each |
| R-11 | Each game is served through MCP and a command line over the same interface, from an image definition built locally | Each example served and built in CI |
| R-12 | The core imports no library of a representation, an adapter or a standard tool; it has fewer lines than the first mission's engine at M3 (14,998 in `src/byoo` at `5dc1b1a0`) and no more runtime dependencies | An import-graph test; the count script |
| R-13 | A designer writes a game outside the repository with no change to byoo; any game runs as two rigs side by side, with separate state, and ledgers where kept | A game in a temporary folder; two rigs of one example |
| R-14 | The package follows the Scientific Python Development Guide, with NumPy-style docstrings on the public API; the site builds strictly with MkDocs, Material and mkdocstrings, and the code in its guides runs as tests | Docstring lint; a strict build in CI; the guides' tests |
| R-15 | From phase 3 on, each change to a slot or hookup contract is traced to its decisions row and listed for his sight. A change to what a slot or hookup is for, a change to the mission, a glossary entry, a new binary and a milestone merge are his. Lower-level contract text is the ACE's call, as a revisable default | `git log` of the contracts against the decisions file |
| R-16 | Each unit that builds the base or the examples starts from what exists: its brief names what it reuses or learns from the first mission's engine (at the reference commits) and from the specification, or says why nothing fits | The briefs, at each gate |
| R-17 | The base emits its logs to the custodian's tooling, and keeps no log store of its own *(default)* | A test with an emulated log sink |
| R-18 | No code for the base, the examples or the documentation site starts before its phase's design is accepted (the closure's code proves the architecture at phase 3; it is neither the base nor the examples, and phase 4 may reuse it where it meets the contracts); each new runtime dependency comes from a recorded trade study naming the alternatives, its upkeep, and why a lighter tool or own code would not do | First code commits against the design acceptances in the decisions file; the trade studies in D-6 |
| R-19 | A game built from the template runs its tests and builds its image on each revision (CI), and hands the adopted version to a rig in test, publishing nothing (CD); a running rig reports, continuously, play against governance's goals: where the game has metrics, each metric against its acceptable range and whether play is within the envelope; where it has a ledger, its record (CA/CP), leaving outcomes to adjudication | The template's CI run on an example game; a CD run handing an example's adopted version to a rig in test; CA/CP reports from that rig |
| R-20 | The examples are diverse: they span different subjects (world models) and different rules of play, and no two share both | A table in D-5 and D-8 of each game's world model, rules and game profile |
| R-21 | Three examples are preconfigured games: each is simple, runs once its hookups are bound with no other change, and is documented as a starting point; the three differ from each other in world model, rules and game profile, to show the breadth | A guide for each that binds emulated hookups and plays it, run as a test; the R-20 table |

## Definitions

- **Good:** a designer builds and runs a game from the glossary and guides alone; players carry out their part with less effort than without it; governance can prove procedural legitimacy from the ledger and the record of revisions; byoo is smaller and clearer than the first mission's engine.
- **Good enough:** R-1 to R-21 met and D-1 to D-13 complete.
- **Done:** good enough, no open item, and his acceptance by the record above.

## Agent's defaults

- His mandate carries over from Mission 2: the ACE holds package scopes and acceptance; contract changes from phase 3 on are his, as R-15 reads; milestone PRs M6, M7 and M8 at the ends of phases 0, 4 and 7.
- Diagram labels are brought into the glossary's words where their source is editable (Mermaid); a rendered SVG with no source gets a caption mapping its old names to the glossary's, until it is redrawn for the documentation. The three figures in `docs/images/` move to the documentation source.
- A real deployment is the custodian's, and publishing is his; Mission 3 shows CI/CD and CA/CP on a rig in test (D-13).
- The code inventory (`notes/mission-3/code-inventory.md`) is the starting map for the research sprint and for R-16.
- The pruning also edits what still reads the deleted paths: `spec/physical`'s component map and its test, the core count script, `check.sh`, CI's SCAT job and the vocabulary check (the inventory's section 9).
- Mission 3's decisions go in `work-packages/MISSION-3-decisions.md`; Mission 2's file stays as its record.
- The approved glossary moves from `notes/mission-2/` to the documentation source in phase 0, with its crosswalk; the first mission's `glossary.yaml` goes in the pruning.
- The closing plan's examples (E1 to E11), recast in the glossary's words, are the starting list for D-8, cut to those that each show something the others do not.
- The emulated hookups, their faults and the listings (`tests/support/listings.py`) of Mission 2's design move to test support, the examples and a documentation generator, as the closing plan proposes.
- Interface standards (RDF and SHACL, statecharts, scikit-learn metrics, CloudEvents, Casbin, OpenTelemetry) are components' dependencies, never the core's.
- The non-goals marked *(default)*.

## Decisions

- **The glossary is approved** (27 Dec 2026, 15:25): byoo's vocabulary from Mission 3 on.
- **Mission 2's closing packages open Mission 3** (27 Dec 2026, 15:26).
- **The first mission's engine is deleted in the pruning** (15:27), referenced rather than retained (15:29).
- **Learn from the old code and reuse it**: this is not a blank sheet (15:29; R-16).
- **Research and design sprints before code**: use existing tools, but keep the stack lean and maintainable (15:47; phases 1 and 3, G10, R-18).
- **Mission 2's conceptual architecture and its diagrams are kept** (15:52): they were instrumental, and only their language is out of date (scope, D-3, R-1).
- **Who owns what** (15:56): designers maintain deployed games and own the algorithms; the custodian owns the infrastructure; governance owns the goals and outcomes, and adjudicates (stakeholders).
- **Games are live applications** (15:58): CI/CD for deploying code, and CA/CP for monitoring behaviour and assessing whether goals are achieved (G11, D-13, R-19).
- **byoo is a dependency that organises a game** (16:01), unopinionated about its world model and rules (success).
- **Diverse games** (16:03): the examples differ in subject (world models) and in rules of play (G8, R-20).
- **The spine** (16:03): balance tools that make a game easy to build and govern against preserving expressivity (intent).
- **Examples** (16:05): the word for the games byoo is shown and tested on; "games in test" was confusing (phases 2 and 5).
- **Whom CI/CD and CA/CP serve** (16:06): CI/CD serves the custodian; CA/CP serves the other stakeholders as a common operating picture (G11, stakeholders).
- **Verification and validation** (16:07): CI/CD is essentially verification; CA/CP supports validation (intent, G11).
- **Three preconfigured games; component libraries later** (16:12): three simple, distinct games a user can hook up and use almost out of the box (G8, D-8, R-21); libraries of components, after scientific Python's organisation but for loopy knowledge processing, are future scope (non-goals).
- **The preconfigured games come near the end and test the base** (16:12): changes they show the base needs go back into it (phase 5, R-15).
- **The production ML pipeline as the nearest analogy** (16:16; 16:17; 16:23): typed building blocks, parameterised components the designer fits (from data or not), and standards for what plugs into what, with actors in the loop and dynamics in place of a DAG; patterns as familiar as possible, departures stated (intent).
