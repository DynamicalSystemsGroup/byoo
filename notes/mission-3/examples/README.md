# The examples record: five small games played against the contracts

## What this record is

This is the record of phase 2 (D-5): five small example games, played as tests against the specification's contracts as they stand, to press the eleven discoveries that phase 2 inherited (F1, F2, F3, F4, F6, Q1, Q2, Q6, Q7, Q8, Q9). Each game has an entry in this directory, one file per game, and this index holds three tables: the diversity of the games, the results of the eleven rows and the discoveries beyond them. A result is one of four kinds: **wrong** (play contradicts the glossary or mission line the row is read against, or the contract is silent on what the example forces), **held**, **not a fault** (with why), or **not expressible** (the contract could not express or play the row, which is a finding). The record fixes nothing: every change to a contract goes to phase 3 (or phase 5), each to the chief engineer. A check reads the form of the record: `tests/scripts/test_examples_record.py`.

## Diversity

Each game fills the two required slots, the world model and the rules, and some of the other five (roles, metrics, ledger, playbooks, couplings), marked filled or empty. No game fills playbooks, since the specification holds no playbook contract, and none fills couplings, which are wiring in `functional/byoo.py` and not declared by a game. No two games share both world model and rules, and no world model repeats one under `spec/logical/examples/`.

| Game | World model | Rules | Roles | Metrics | Ledger | Playbooks | Couplings | Nearest existing example |
|---|---|---|---|---|---|---|---|---|
| fishery | A fish stock that regrows by a law of its own and is read by two gauges, where `tank.py` moves its level by a fixed inflow and a declared outflow write, and `sensing.py` has two sensors checking one reading for an anomaly rather than reporting one stock under two variables. | A quota guard affords the harvest only while the season's catch is under the quota, a bound on a running total, where `tank.py`'s guards test an instant. | empty | filled | empty | empty | empty | `tank.py` |
| review desk | Manuscripts move through rounds of staged review and each collects several referee reports, where `letters.py` has one drafter and one line of approval and `game.py` has a queue of items worked one at a time. | Guards that read several referee reports, so that one guard may be undetermined because of them, where `eligibility.py` and the other nearest examples guard over the fields of one record, and those guards too already return true, false or undetermined. | filled | filled | filled | empty | empty | `letters.py` |
| dock gate | A gate and its badges, with an outside system of record that confirms each entry after the fact, so that someone else's receipt changes the world, where `minimal.py` has a desk whose records change only by the game's own actions. | Mutual exclusion: a badge enters only while no other badge is inside, where `minimal.py`'s two named conditions each look at one case. | empty | empty | empty | empty | empty | `minimal.py` |
| route choice | Several travellers choose among shared routes whose load sets each route's cost, so that cases interact through shared variables, where `tuning.py` has one case with one setting. | A move is admitted only if it improves the mover's own cost, where `tuning.py`'s rule only informs by default and is directional over the weighted sum of two metrics only in its gated form (`tuning(gated=True)`). | empty | filled | empty | empty | empty | `tuning.py` |
| tender | Bids from several bidders, kept closed until the award, where `traceability.py` chains attestations over requirements that change and no case closes by one award. | One bid each, and the lowest valid bid is awarded, where `traceability.py`'s rules only inform and the log's rules follow changes. | filled | empty | filled | empty | empty | `traceability.py` |

## The form of an entry

An entry is one file per game, `<game>.md` (`fishery.md`, `review_desk.md`, `dock_gate.md`, `route_choice.md`, `tender.md`), with a heading and four bold labels in this order, each written as `**Label.**` at the start of a line:

- **Game.** What the game is, in a few sentences, and that it is synthetic and no private source was read.
- **Rows.** The row ids the game presses (fishery: F3, F6, Q1; review desk: F1, F2, Q8, Q9; dock gate: F4, Q2; route choice: Q6; tender: Q7).
- **Played.** What each play does, row by row, and what was tried where a row is not expressible. Each use of a word in its ruled sense where the new prose otherwise avoids it is listed here, and so is each identifier from the specification that carries such a word.
- **Results.** A table with the columns `id | kind | test | contract path | read against | proposed home`, one row per row the game presses, in this form:

| Column | What it holds |
|---|---|
| id | One of the eleven, and one of the game's rows. |
| kind | `wrong`, `held`, `not a fault` or `not expressible`. |
| test | The test file and function, `tests/contract_examples/test_contract_<game>.py::test_f3_...`; several, separated by commas, if a row has more than one play. The function must exist. |
| contract path | A path under `spec/`, optionally followed by `:<line>`; several, separated by commas. It must exist. |
| read against | The glossary or mission line the result is read against, or the question the contract does not answer. |
| proposed home | `phase 3`, `phase 5` or `none`; a **held** row's home is `none`. |

The index's results table has the same columns with a `game` column after `id`. Its discoveries table has the columns `kind | name | date | item | evidence | proposed home`, where kind is `fault` or `question`; with nothing to list it holds the line `None found.`

## Results

Written by the last unit.

## Discoveries

Written by the last unit.

## Sources

The games are synthetic. No private source was read.
