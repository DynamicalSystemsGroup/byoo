# WP40 — Scope of work: four designer games, situated, as design tests of the contracts

| | |
|---|---|
| **Status** | DRAFT for the ACE (Fri 01 Jan 2027, 17:07, by a scope agent for PM15). It is approved only by the recorded act below, and nothing in it is executed before then |
| **Supervisor (accountable)** | mzargham |
| **Approval record** | The ACE's approval under the chief engineer's mandate, quoted with its time in `work-packages/WP40-decisions.md` (not yet written) |
| **Acceptance record** | The ACE's acceptance in `WP40-decisions.md` |
| **Mission** | `MISSION-3.md`, phase 3, feeding phase 5; R-15, R-18, R-20, R-21; `MISSION-3-decisions.md`, Fri 01 Jan 2027: 11:59 (the guild), 16:42 (the design-test cases and WP40), 16:47 (widened; the modelling traditions), 16:50 (the firm, and its concepts), 16:51 (the firm's core), 16:52 (the two shapes of allocation), 16:54 (research first), 16:57 (situated games); 02:22 (gaps traded, not deferred). The PM's record: `WP39-decisions.md`, 16:43 to 16:59. Inputs: the contracts (`notes/mission-2/architecture/contracts/`) at the Versions merged with WP39; the glossary; WP36's extended fishery and closure table (`notes/mission-3/closure/`); the phase 2 examples record (`notes/mission-3/examples/README.md`); `notes/directions/guilds-game-test.md`; WP37's ladder (`WP37-scope-of-work.md`, amendment 5) |

## Purpose

byoo must be easy to use and expressive enough for games people care about. This package tests the accepted contracts the way a designer would meet them: four new games, each grounded in public research on its domain and specified in its real setting, written against the contracts, played, and judged for fitness for purpose in that setting. With the fishery, already built by WP36, the five cases span four traditions of modelling: commons oversight (the fishery), stocks, flows and delays (the supply chain), platform-native contribution (the guild) and qualitative work (the media outlet), with the firm as the guild's traditional counterpart. A contract defect it finds is fixed before the design's acceptance (WP28) under the 02:22 rule, and in any case before WP40's; the package as a whole does not gate WP28. The games feed phase 5's examples and its three preconfigured games (R-21); they do not gate the design's acceptance (WP28).

## Goals and non-goals

- **G1. Research before invention.** For each game, a spike on the web and in the literature, written before any declaration: the domain's established models, measures, roles and failure modes, each claim citing a public source that was read, with its link.
- **G2. Situated.** Each spike specifies the game's action situation in Ostrom's working components (participants, positions, actions, control, information, costs and benefits, outcomes), each mapped onto byoo's slots, and its hookups concretely: the kinds of real system it reads and acts on, what a reading and a receipt look like, who holds the system of record, how fast things change, and how each hookup fails.
- **G3. Four games, each at three levels, written as a designer would.** Declarations against the contracts, with moves played through. Each level is described by how much of the domain it models, and lists the slots it typically fills (the ACE's call, amendment 1):
  - **level 1, simplistic**: just enough structure and grounding; typically the world model and the rules, on the base alone; easy to build and deploy;
  - **level 2, pragmatic**: useful insight, leaving out what could be modelled and recording what and why; typically adds roles, metrics, the ledger and hookups;
  - **level 3, exhaustive**: nearly everything one could realistically want in the model, drawn from the spike's sources; typically adds couplings, potentials, playbooks and response paths, and the adopted engine where the game declares sequencing; it tests expressiveness and realism.

  A level may fill more or fewer slots where its model needs it, and its friction log records which.

  Each level is a change to the one below. The games:
  - **the guild**: a guild maintaining an open-source library to published standards and best practices over a GitHub repository, its organisation documented, with a contribution-credit measure read from the repository by a sensor; work is taken up from below (contributors claim it, the game checks the claim and credits the work);
  - **the supply chain**: an ordering game in the beer game's genre, with orders, shipments and delays; byoo's own game;
  - **the media outlet**: a paid newsletter and a social account, with editorial and marketing loops and engagement measures; the qualitative case, its judgements carried beside the numbers;
  - **the firm**: a small professional services firm with partners and staff, at heart a project-management case. People have qualifications and capacity; work items need qualifications and carry deadlines; partners assign from above, and the game refuses an assignment past a person's qualifications or capacity. The ACE's abstracted concepts (16:50) sit around that core, kept simple.

  The fishery is the fifth column: its contract example stands as its level 1 and WP36's extended fishery as its level 3, and its level 2 is noted, not built.
- **G4. Friction logs, which weigh most.** For each game, what was easy, hard or impossible to say, judged for fitness for purpose in the spike's situation, how the contracts carry its shape of allocation (the guild and the firm especially), and the size of each level's change to the one below; a level that forces a rewrite of the level below is a finding.
- **G5. Defects fixed, gaps traded.** Each contract defect or gap a game finds is traded and fixed before acceptance, under the 02:22 rule; a change to a contract's meaning, a glossary term or a new binary is his (R-15).
- **Not:**
  - rebuilding or re-running the fishery: WP36 owns it, and it enters here as the fifth case, cited;
  - phase 5's examples, its preconfigured games' guides, or any base code (R-18); a change to `spec/`, `tests/` (save `tests/guides/`, amendment 2), `MISSION-3.md`, `pyproject.toml` or `uv.lock` (a `spec/` defect a game finds joins the candidate's phase 4 list of base defects);
  - any source that is not public; the firm's concepts cite only the 16:50 rows;
  - copied or brand-shaped materials: no published version of the beer game copied; platforms named only as examples of a kind;
  - a live platform, workspace or credential; any binary beyond CometBFT v0.38.17; an outward act.

## Deliverables

All paths are under `notes/mission-3/games/` *(default 1)*, one folder per game: `guild/`, `supply_chain/`, `media_outlet/`, `firm/`.

| ID | Deliverable | Serves |
|---|---|---|
| D-1 | **The spikes**, `<game>/spike.md`: sources read (link, date read); the domain's models, measures, roles and failure modes, each claim cited; the action situation table; the hookups table; the game's sketch from them | G1, G2 |
| D-2 | **The games**, at each level, `<game>/level<n>/`: the declaration in `spec/`'s forms, the moves played as named tests, one command, and its output pasted whole in `<game>/README.md`; for level 1, the deploy record: the game deployed on the standard rig path, with the count of files, lines and commands from nothing to a running game, beside the fishery's contract example counted the same way (default 17) | G3 |
| D-3 | **The friction logs**, `<game>/friction.md`: one row per finding (default 7), a section on the shape of allocation, and for the firm, each concept of the two 16:50 rows carried, carried beside the numbers, or left out for simplicity, with why | G4 |
| D-4 | **The trades and fixes**, `trades/`: one page per defect or gap, in the design record's form on WP37's ladder; each fix's contract text, or proposed text for him | G5 |
| D-5 | **The cross-case page**, `README.md`: the R-20 table of the five cases, each game's contracts and slots exercised, and what the cases show together | G3, G4 |
| D-6 | **The records**: `work-packages/WP40-decisions.md`, one trace per unit, `board.md`, WP40's row in `INDEX.md` | G1–G5 |

## Requirements

| ID | Requirement | Checked by |
|---|---|---|
| R-1 | **Research first, nothing invented.** Each spike merges before its game's first commit. Every claim about a domain's models, measures, roles or failure modes cites a public source that was read, with its link and date; a choice that no source makes is marked as the designer's | `git log` order per game; a fresh review that resolves every link and checks at least one claim per section against its source |
| R-2 | **Situated.** Each spike has the action situation table (the seven components, each with the slot it maps onto, or none and why) and the hookups table (the five items for every hookup), each row sourced | Inspection against the 16:57 row |
| R-3 | **The guild's spike is the deepest.** It starts from the guilds reference architecture (Zargham and Gist), adds the wider public work of Zargham, of Rennie and of their immediate network and contribution-accounting systems, draws on the Apache and Linux Foundations' public material on metrics and human dynamics and on the published standards the library is kept to, and follows citations outward. SourceCred's upkeep (latest release and commit, as read, with the date) is recorded before any use of it, as the measure's reference included | Cross-check against the 11:59, 16:42 and 16:54 rows |
| R-4 | **Against the accepted contracts.** Each declaration uses `spec/`'s forms, imports `spec/` without editing it, and names the contract Versions it is written against. Each game shows its core by named tests, each at the first level whose model holds it, and all of it by level 2 at the latest: the guild, a claim admitted and credited from a contribution-credit reading through a sensor on the emulated repository, and a claim refused; the firm, an assignment admitted, and one refused for qualifications and one for capacity, partners assigning from above; the supply chain, orders and shipments resolved across their delays; the media outlet, an editorial and a marketing move, an engagement reading through a sensor, and a judgement carried beside the numbers. Level 3 shows the spike's situation in full | The named tests; the one command's pasted output |
| R-5 | **Friction judged in context.** Each finding names what the designer tried to say, the clause, its kind, the fitness-for-purpose judgement against the spike's situation, and where it went. Each log says how the contracts carry its game's shape of allocation, the guild's and the firm's most fully | Inspection of D-3 against D-1 and D-2 |
| R-6 | **Defects fixed, gaps traded (02:22).** Each finding of kind *defect* or *cannot be said* has a D-4 page before acceptance (a `spec/` defect is listed there as a phase 4 base defect, for the candidate's list), a *cannot be said* finding stopping at the first rung of the ladder that meets it (default 8). Lower-level contract text lands traced to its decisions row, with the Version raised and the his-sight row indexed in the design README in the same push; a change of meaning, a glossary term or a new binary is proposed text for him, and acceptance waits on his ruling | D-3 against D-4; `git log -- notes/mission-2/architecture/contracts`; `test_trade_studies.py::test_his_sight_items` |
| R-7 | **Diverse (R-20).** D-5's table gives each case's world model, rules, game profile, tradition and shape of allocation; no two cases share both world model and rules | Inspection of D-5 |
| R-8 | **Public and own.** Public sources only; the firm's concepts cite only the 16:50 rows; no copied or brand-shaped materials | A fresh review; `tests/scripts/test_no_local_paths.py` |
| R-9 | **Design test, not base (R-18).** The code lives under `notes/mission-3/games/`, says in the README that it is a phase 3 design test, not phase 5's examples; hookups run against emulated platforms, with no credential and no network call; no new runtime dependency | The README; `git diff --exit-code <merge base> -- spec tests MISSION-3.md pyproject.toml uv.lock ':!tests/guides'`, where `<merge base>` is `git merge-base origin/dev HEAD`; `tests/guides/` changes only in a T unit fixing the designer's page (amendment 2) |
| R-10 | **Method.** Test first; units of about 600 lines or fewer, fix rounds of 60 or fewer, a round sized over 60 going to the ACE first, each reviewed fresh; glossary words, with Ostrom's and the domains' terms used as their names; no AI attribution; record times from `date`; writers run targeted tests, the full suite at each gate | The reviews; `ruff format --check` and `ruff check --no-force-exclude` on the folder; the vocabulary check; `test_no_local_paths.py` |
| R-11 | **Level 1 is easy to build and deploy; levels climb.** Each level 1 game is deployed on the standard rig path and its record counts files, lines and commands from nothing to a running game, beside the fishery's contract example. Each level 2 records what it leaves out and why. Each level 2 and 3 adds to the level below without editing it, where the contracts allow; each edit forced on the level below is a friction finding, and each level's change (files, lines added, lines of the level below edited) is in the friction log | The deploy records; `git diff --stat` between levels; D-3 |

## Definitions

- **Good:** he reads five cases at three levels side by side and sees that byoo carries games people care about across four traditions and both shapes of allocation, where it strains, why, and what was fixed. The simplistic level is easy to build and deploy, shown by its counts beside the fishery's; the exhaustive level tests expressiveness and realism; and each level is a small change to the one below.
- **Good enough:**
  - D-1 to D-6 written for all four games at all three levels, in the order spike, level 1, level 2, level 3, friction log (R-1, default 3);
  - each level 1 game deployed on the standard rig path, with its counts beside the fishery's contract example (R-11);
  - each level's change to the one below measured in its friction log (R-11);
  - every defect or gap found has its fix landed, or its proposed text with him (R-6);
  - R-1 to R-11 hold, and a fresh review bounded to them finds no open defect;
  - `scripts/check.sh --full` and CI on `dev` are green.
- **Done:** good enough, **no open item unresolved**, his ruling recorded on any change of meaning, and the ACE's acceptance recorded.

## Units (the PM's call), sized first

| Unit | Work | Size |
|---|---|---|
| S1 | the guild's spike (D-1); S1a and S1b if the literature calls for it | about 450 |
| S2, S3, S4 | the supply chain's, the media outlet's, the firm's spikes (D-1) | about 300 each |
| G0 | the fishery's baseline: its contract example deployed on the standard rig path and counted as level 1 is (D-2) | about 100 |
| G1.1 to G4.1 | each game's level 1, simplistic, with its deploy record (D-2) | about 300 each |
| G1.2 to G4.2 | each game's level 2, pragmatic, added to its level 1 (D-2) | about 450 each |
| G1.3 to G4.3 | each game's level 3, exhaustive, added to its level 2 (D-2) | about 550 each |
| L1 to L4 | each game's friction log (D-3) | about 200 each |
| T | a trade and its fix (D-4), as many as findings need | about 300 each |
| K | the cross-case page (D-5) and the records | about 200 |

Each game runs spike, level 1, level 2, level 3, friction log, in that order *(default 3)*; each level unit stops at 600 lines, the rest in a new unit. The four spikes start on approval, side by side: they touch no code. A T unit starts when a finding needs one; where it changes contract text, T units run one at a time. K follows the last L and T.

**Blast radius.** Writes: `notes/mission-3/games/`; `work-packages/WP40-*.md`, `board.md`, `briefs/`, `INDEX.md` (WP40's row). A T unit also writes the contract files it fixes (contract text only) and the design README's contracts table and his-sight rows; and, where a game finds a defect in the designer's page, `docs/guides/simple-game.md`, `docs/guides/tool_library.py` and `tests/guides/` (amendment 2). Not: anything R-9's diff names, the closure, the response paths, WP33's harness, `.github/`.

## Agent's defaults (approved or changed as one decision; each is a revisable default)

1. The games live in `notes/mission-3/games/<game>/`, beside `closure/` and `response-paths/`, apart from phase 2's `examples/`, since they are design tests at phase 3 and neither phase 2's record nor phase 5's examples.
2. At levels 1 and 2 the moves are played in process on the base filling, the way `tests/closure/test_null_filling.py` plays the dock gate: a game that declares no sequencing rule takes that filling (his 12:13 ruling), it keeps off the harness WP36's E units and WP37's F units load, and it keeps the load low. Level 1 is also deployed on the standard rig path (default 17). At level 3, a game whose spike shows it needs a sequencing rule runs through the node on WP33's harness, imported, never while another package runs a node.
3. Each game's chain is spike, game, friction log; the games do not wait for each other's spikes, so a slow spike (the guild's) holds only its own game.
4. Spikes are research units, not trade units: they cite, map and sketch; they pick no component.
5. Which contracts and slots each game exercises is decided from its spike, not in advance; D-5 lists them. Expected from the rows: roles and grants in the guild and the firm, a sensor on an emulated repository in the guild, metrics in all four, delays as the world model's laws of motion in the supply chain.
6. Hookups run against emulated platforms in the game's folder, shaped by the platforms' documented calls, as WP36's closure does (its default 3).
7. The friction log is one table per game (id, what the designer tried to say, clause, kind, judgement in context, where it went), with four kinds: said plainly, said with effort, cannot be said, defect (the contract contradicts itself or the glossary, or is silent where the game forces an answer).
8. A *cannot be said* finding climbs WP37's ladder (the machinery as built with a guide; a component filling existing slots; a widened contract; a new slot) and stops at the first rung that meets it; only rungs 2 and 3 change a contract.
9. R-20's table for these cases lives in D-5, in the form of the phase 2 record's Diversity table with two columns added (tradition, allocation shape); phase 2's record is not edited, and phase 5's D-8 may take the table up.
10. The fishery gets no spike and no friction log here: WP36 builds and runs it, and the 16:42, 16:47 and 16:50 rows name it as the case already built. D-5 gives its action situation in Ostrom's seven components from the common-pool resource literature, with sources, so all five cases are situated alike (the ACE, 17:16), and takes its declaration and runs from WP36's records. Its contract example is its level 1, counted by G0; WP36's extended fishery is its level 3; its level 2 is noted, not built.
11. *Action situation* is used only as Ostrom's name for her unit of analysis; byoo's *situation* keeps its glossary sense (what one player faces), and each spike says so once.
12. Each game's names, parameters and layout are byoo's own, a choice no source makes marked as the designer's, and each source carries the date it was read; the supply chain cites the published literature for the genre and its findings on delays and amplification.
13. The media outlet's spike names platforms only as examples of a kind; the game declares kinds (a subscription list, a social feed), not products.
14. One trace file per unit, as WP36 and WP37 keep them.
15. A defect found after the design's acceptance is fixed under R-15 alone, the 02:22 rule having lapsed at the design lock.
16. Each level lives in `<game>/level1/`, `level2/` and `level3/`; a level imports the one below and adds to it, so its change is measured by its own files plus any lines it had to edit below. One README per game covers the three levels.
17. *The standard rig path* at phase 3 is read as the one `docs/guides/simple-game.md` teaches: the game's file copied into an empty folder outside the repository, bound by a `rig()` as that guide binds its game (the base, the stand-in world, no change to byoo, as R-13 asks), and run by one command. The record counts the files and lines written and the commands typed from an empty folder to a game answering its first move. The MCP server, the command line and the image (R-11 of the mission) are phase 4's, so the record notes which of those steps wait on them.
18. The G units' first commits (written before amendment 1, with levels 2 and some level 3 material in them) are cut to level 1 by G1.1 to G4.1; what is removed stays in the branch's history for the level 2 unit to restore as a change on top of level 1. Each writer's friction notes so far carry forward.

## Open decisions

None at the problem level: the rows from 16:42 to 16:57 settle what is delivered and how it is judged. The Agent's defaults list goes to the ACE as one item at the gate.

## Amendments

1. **Four games at three levels** (the ACE's call, WP40-decisions, Fri 01 Jan 2027, 18:31 to 18:3x; drafted by PM15 for the ACE). G3 gains the three levels, simplistic, pragmatic and exhaustive, each described by how much it models with the slots it typically fills; G4 measures each level's change; D-2 gains per-level folders and level 1's deploy record; R-4's core tests are shown by level 2 at the latest; R-11 is added; good, good enough, the units (G0, and G1.1 to G4.3 in place of G1 to G4) and defaults 2 and 10 are changed; defaults 16 to 18 are added. The fishery is the fifth column, levels 1 and 3.
2. **The designer's page, fixed where a game finds a defect** (the ACE's call, WP40-decisions, Fri 01 Jan 2027, 18:5x; drafted by PM15). The guide is the level 1 path that the easy-to-build criterion measures, so a T unit may fix `docs/guides/simple-game.md` and `tool_library.py`, test first in `tests/guides/`. The first such unit is T3 (issued as WP28-G5b): `play()` reports how a move ends, not only its decision, and a case given as a list is refused, not crashed. The fixed `play()` is then copied into the four level 1 games (L1b). The non-goals, R-9's check and the blast radius change to match.
