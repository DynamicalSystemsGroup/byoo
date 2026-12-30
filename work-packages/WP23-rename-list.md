# WP23: the rename list

What the 29 Dec rulings rename in the specification and its tests, to what, and which whole-word hits of the four old words stay, each with its reason. Scope: `WP23-scope-of-work.md` (D-3); the check is `tests/scripts/test_vocabulary_renames.py` (D-5), with the comparison of R-6 in `tests/scripts/rename_equivalence.py`. This list covers the first batch, `spec/` and `tests/`; later batches append the design set's folders to the owned files, and the four current records.

Reference commit: `05c567e365075eb4711ae1381b2883c337456dcb`

Head commit: `418ecdd86d6559ce9b6d7acc86f16c036e233efd`

The reference commit is the `dev` head that unit U2 branched from, after the approved glossary merged (`05c567e3`). The counts below are taken at it and at the head of the unit, the commit that made the renames. The head is named in the line `Head commit` once that commit exists; until then the check reads the working tree.

**How to read old text.** `git show <reference commit>:<path>` prints a file as it was; `git grep -ciEw '<pattern>' <reference commit> -- <path>` counts a pattern's lines per file. The check compares each changed file under `spec/`, `tests/` and `notes/mission-2/architecture/contracts/` with its text at the reference commit.

## Rename table

A hit is sorted by sense (default 8): an old sense is renamed, any other stays as a kept row below. A name such as `deployment_x` is no whole-word hit; other code names and identifiers are not touched (default 2); the two code names of section 9, `Measurement` and `fitting`, and the names built on them were renamed in the second unit of the batch (below).

| Old word | Old sense | New word | Kept senses |
|---|---|---|---|
| deployment | a rig that is not deployed: an example game with its binding, a test's setup | rig | a deployment on the custodian's facilities, connected to its fieldsite: the physical record `deployment.md` and PD-9 |
| measurement | the game's own act of computing its metrics | assessment | a sensor's output (the glossary says reading); none found in this batch |
| fitting | an adapter bound into a slot (plugin), or one serving a hookup (adapter) | adapter (every hit in prose served a hookup: the clock sensor, the custodian's authority and stores) | none: the code name `fitting` is renamed (see the code names below) |
| trajectory | one run of play as moves and resolutions | realisation | a trajectory of states, the sequence x_0 to x_N (every hit in this batch) |
| step | one state update | resolution | a lifecycle's step (AICC), a procedure's step, a work step, a first-mission module path `step/...`: none of the 34 lines in `spec/` and 14 in `tests/` outside the checks is one state update |

## Owned files

The files that the check reads, as globs (`**` any run of characters, `*` a run inside one folder). Batch 1:

- `spec/**`
- `tests/**`

Batch 3 (the functional and architecture records of the design set; the contracts folder is the next batch's):

- `notes/mission-2/functional/**`
- `notes/mission-2/architecture/*`
- `notes/mission-2/architecture/figures/**`
- `notes/mission-2/architecture/trade-studies/**`

Batch 4 (the logical and physical records, the contracts folder and the four current records):

- `notes/mission-2/logical/**`
- `notes/mission-2/physical/**`
- `notes/mission-2/architecture/contracts/**`
- `notes/mission-3/documentation-scope.md`
- `notes/architecture-practice.md`
- `work-packages/README.md`
- `work-packages/INDEX.md`

## Batch comparisons

Each later batch is compared with the commit it was cut from (R-6), at the head named beside its base, the commit that finished its swaps (never the live tree, which living records and contracts leave); batch 3's head is the last commit of batch 4 because the 18:08 row of `functional/README.md` was swapped there: the files it changed under its globs differ from that commit only by the swaps of the table. The reference commit's comparison above covers `spec/` and `tests/`; the contracts folder, whose invariant ids, versions and statuses must not move (R-9), is in the last batch, with the three files of `spec/` and `tests/` that quote the design records (their kept rows are gone). `tests/support/test_support_listing_figures.py` is not compared: its five digests are of the regenerated figures, computed from the figures at the branch point by the plain label edit.

- `7c538b9778701b660bc64b22dfe417ea00dcf23e`, head `9aff164067a8fffcf71591aa1e626224253cf83b`: `notes/mission-2/functional/**`, `notes/mission-2/architecture/*`, `notes/mission-2/architecture/figures/**`, `notes/mission-2/architecture/trade-studies/**`
- `71bed6121ad6f9255d3b24b0821ddff21c7307b9`, head `9aff164067a8fffcf71591aa1e626224253cf83b`: `notes/mission-2/logical/**`, `notes/mission-2/physical/**`, `notes/mission-2/architecture/contracts/**`, `notes/mission-3/documentation-scope.md`, `notes/architecture-practice.md`, `work-packages/README.md`, `work-packages/INDEX.md`, `spec/logical/examples/placement.py`, `tests/support/listings.py`, `tests/support/test_support_listings.py`

Counts of batch 3, branch point `7c538b9778701b660bc64b22dfe417ea00dcf23e` (`git grep -ciEw '<pattern>' <commit> -- <path>`: lines / files), at its branch point and at the head of its commit; the architecture's files directly in the folder are the glob `notes/mission-2/architecture/*`, the contracts folder apart:

| Pattern | Path | Branch point | Head |
|---|---|---|---|
| `deployments?` | `notes/mission-2/functional/` | 124 / 7 | 8 / 4 |
| `deployments?` | `notes/mission-2/architecture/figures/` | 0 / 0 | 0 / 0 |
| `deployments?` | `notes/mission-2/architecture/trade-studies/` | 0 / 0 | 0 / 0 |
| `deployments?` | `:(glob)notes/mission-2/architecture/*` | 8 / 4 | 7 / 4 |
| `measurements?` | `notes/mission-2/functional/` | 144 / 10 | 7 / 2 |
| `measurements?` | `notes/mission-2/architecture/figures/` | 0 / 0 | 0 / 0 |
| `measurements?` | `notes/mission-2/architecture/trade-studies/` | 0 / 0 | 0 / 0 |
| `measurements?` | `:(glob)notes/mission-2/architecture/*` | 2 / 2 | 2 / 2 |
| `fittings?` | `notes/mission-2/functional/` | 2 / 2 | 0 / 0 |
| `fittings?` | `notes/mission-2/architecture/figures/` | 0 / 0 | 0 / 0 |
| `fittings?` | `notes/mission-2/architecture/trade-studies/` | 0 / 0 | 0 / 0 |
| `fittings?` | `:(glob)notes/mission-2/architecture/*` | 0 / 0 | 0 / 0 |
| `trajector(y|ies)` | `notes/mission-2/functional/` | 17 / 5 | 17 / 5 |
| `trajector(y|ies)` | `notes/mission-2/architecture/figures/` | 0 / 0 | 0 / 0 |
| `trajector(y|ies)` | `notes/mission-2/architecture/trade-studies/` | 0 / 0 | 0 / 0 |
| `trajector(y|ies)` | `:(glob)notes/mission-2/architecture/*` | 7 / 3 | 7 / 3 |
| `steps?` | `notes/mission-2/functional/` | 46 / 8 | 39 / 7 |
| `steps?` | `notes/mission-2/architecture/figures/` | 5 / 5 | 3 / 3 |
| `steps?` | `notes/mission-2/architecture/trade-studies/` | 12 / 7 | 12 / 7 |
| `steps?` | `:(glob)notes/mission-2/architecture/*` | 147 / 12 | 104 / 12 |
| `realis?z?ations?` | `notes/mission-2/functional/` | 3 / 3 | 3 / 3 |
| `realis?z?ations?` | `notes/mission-2/architecture/figures/` | 0 / 0 | 0 / 0 |
| `realis?z?ations?` | `notes/mission-2/architecture/trade-studies/` | 0 / 0 | 0 / 0 |
| `realis?z?ations?` | `:(glob)notes/mission-2/architecture/*` | 0 / 0 | 0 / 0 |


Counts of batch 4, branch point `71bed6121ad6f9255d3b24b0821ddff21c7307b9` (`git grep -ciEw '<pattern>' <commit> -- <path>`: lines / files), at its branch point and at the head of its commit; the contracts folder is in this batch (R-9), and `work-packages/README.md` holds none of the six patterns:

| Pattern | Path | Branch point | Head |
|---|---|---|---|
| `deployments?` | `notes/mission-2/logical/` | 35 / 7 | 1 / 1 |
| `deployments?` | `notes/mission-2/physical/` | 105 / 12 | 99 / 10 |
| `deployments?` | `notes/mission-2/architecture/contracts/` | 18 / 5 | 3 / 1 |
| `deployments?` | `notes/mission-3/documentation-scope.md` | 12 / 1 | 6 / 1 |
| `deployments?` | `notes/architecture-practice.md` | 0 / 0 | 0 / 0 |
| `deployments?` | `work-packages/README.md` | 0 / 0 | 0 / 0 |
| `deployments?` | `work-packages/INDEX.md` | 0 / 0 | 0 / 0 |
| `measurements?` | `notes/mission-2/logical/` | 67 / 14 | 0 / 0 |
| `measurements?` | `notes/mission-2/physical/` | 10 / 6 | 4 / 3 |
| `measurements?` | `notes/mission-2/architecture/contracts/` | 0 / 0 | 0 / 0 |
| `measurements?` | `notes/mission-3/documentation-scope.md` | 1 / 1 | 1 / 1 |
| `measurements?` | `notes/architecture-practice.md` | 0 / 0 | 0 / 0 |
| `measurements?` | `work-packages/README.md` | 0 / 0 | 0 / 0 |
| `measurements?` | `work-packages/INDEX.md` | 0 / 0 | 0 / 0 |
| `fittings?` | `notes/mission-2/logical/` | 33 / 9 | 0 / 0 |
| `fittings?` | `notes/mission-2/physical/` | 14 / 8 | 0 / 0 |
| `fittings?` | `notes/mission-2/architecture/contracts/` | 0 / 0 | 0 / 0 |
| `fittings?` | `notes/mission-3/documentation-scope.md` | 0 / 0 | 0 / 0 |
| `fittings?` | `notes/architecture-practice.md` | 0 / 0 | 0 / 0 |
| `fittings?` | `work-packages/README.md` | 0 / 0 | 0 / 0 |
| `fittings?` | `work-packages/INDEX.md` | 0 / 0 | 0 / 0 |
| `trajector(y|ies)` | `notes/mission-2/logical/` | 0 / 0 | 0 / 0 |
| `trajector(y|ies)` | `notes/mission-2/physical/` | 0 / 0 | 0 / 0 |
| `trajector(y|ies)` | `notes/mission-2/architecture/contracts/` | 0 / 0 | 0 / 0 |
| `trajector(y|ies)` | `notes/mission-3/documentation-scope.md` | 0 / 0 | 0 / 0 |
| `trajector(y|ies)` | `notes/architecture-practice.md` | 0 / 0 | 0 / 0 |
| `trajector(y|ies)` | `work-packages/README.md` | 0 / 0 | 0 / 0 |
| `trajector(y|ies)` | `work-packages/INDEX.md` | 1 / 1 | 1 / 1 |
| `steps?` | `notes/mission-2/logical/` | 3 / 2 | 1 / 1 |
| `steps?` | `notes/mission-2/physical/` | 54 / 14 | 39 / 12 |
| `steps?` | `notes/mission-2/architecture/contracts/` | 34 / 4 | 34 / 4 |
| `steps?` | `notes/mission-3/documentation-scope.md` | 8 / 1 | 8 / 1 |
| `steps?` | `notes/architecture-practice.md` | 2 / 1 | 1 / 1 |
| `steps?` | `work-packages/README.md` | 0 / 0 | 0 / 0 |
| `steps?` | `work-packages/INDEX.md` | 1 / 1 | 1 / 1 |
| `realis?z?ations?` | `notes/mission-2/logical/` | 0 / 0 | 0 / 0 |
| `realis?z?ations?` | `notes/mission-2/physical/` | 1 / 1 | 1 / 1 |
| `realis?z?ations?` | `notes/mission-2/architecture/contracts/` | 0 / 0 | 0 / 0 |
| `realis?z?ations?` | `notes/mission-3/documentation-scope.md` | 0 / 0 | 0 / 0 |
| `realis?z?ations?` | `notes/architecture-practice.md` | 0 / 0 | 0 / 0 |
| `realis?z?ations?` | `work-packages/README.md` | 0 / 0 | 0 / 0 |
| `realis?z?ations?` | `work-packages/INDEX.md` | 0 / 0 | 0 / 0 |

## The sorted search

`git grep -ciEw '<pattern>' <commit> -- <path>`: lines / files. The head column counts the head of the unit; the tests' counts include the checks' own data (`tests/scripts/`).

| Pattern | Path | Reference commit | Head |
|---|---|---|---|
| `deployments?` | `spec/` | 107 / 28 | 38 / 2 |
| `deployments?` | `tests/` | 138 / 28 | 114 / 11 |
| `measurements?` | `spec/` | 87 / 18 | 11 / 8 |
| `measurements?` | `tests/` | 83 / 24 | 45 / 18 |
| `fittings?` | `spec/` | 8 / 4 | 0 / 0 |
| `fittings?` | `tests/` | 14 / 4 | 26 / 5 |
| `trajector(y|ies)` | `spec/` | 16 / 3 | 16 / 3 |
| `trajector(y|ies)` | `tests/` | 91 / 9 | 97 / 11 |
| `steps?` | `spec/` | 34 / 16 | 34 / 16 |
| `steps?` | `tests/` | 177 / 9 | 181 / 11 |
| `realis?z?ations?` | `spec/` | 3 / 1 | 3 / 1 |
| `realis?z?ations?` | `tests/` | 4 / 1 | 7 / 3 |

## Kept rows

One row for each remaining whole-word hit of *deployment*, *measurement*, *fitting* and *trajectory* in an owned file: the count is the file's lines with the word, read as the sorted search reads them, and the reason says which sense stays. A rename of the design set, or of a code name, removes its rows.

| File | Word | Count | Reason |
|---|---|---|---|
| `notes/mission-2/architecture/README.md` | deployment | 2 | a deployment on the custodian's facilities, in the glossary's ruled sense: the running game bound to its real systems of record, authority and stores, with actual actors; none is an example, a test or an emulated setup |
| `notes/mission-2/architecture/contracts/adapter.md` | deployment | 3 | the image and the process of a deployment on the custodian's facilities: C-B5.23's one image per game and one process per deployment, and the two lines that cite it; every other line of the file is a rig and is renamed |
| `notes/mission-2/architecture/glossary.md` | deployment | 3 | the layman's row that says what a procedure is not (an executable SOP, a deployment), a game's actors as a deployment's (actual players), and the entry `Deployment of the game`: a running game with actual players and the world, a deployment in the glossary's ruled sense |
| `notes/mission-2/architecture/glossary.md` | measurement | 1 | a sensor's reading (the term `Reading; measurement, observation`: a read of the state with its token, source and time), the sense the glossary calls reading |
| `notes/mission-2/architecture/glossary.md` | trajectory | 1 | a trajectory of states, the sequence x_0 to x_N of a run (GDS's sense, which byoo neither holds nor rebuilds), and the record's term for it: no run of play as moves and resolutions |
| `notes/mission-2/architecture/logical.md` | deployment | 1 | another product's deployments (MongoDB's, in the stale-test study), not a rig of byoo's |
| `notes/mission-2/architecture/math-spec.md` | measurement | 1 | an analysis's read of the systems (the measured change is computed from an analysis's full observations), a reading and not the game's own act of computing its metrics |
| `notes/mission-2/architecture/math-spec.md` | trajectory | 4 | a trajectory of states, the sequence x_0 to x_N of a run (GDS's sense, which byoo neither holds nor rebuilds), and the record's term for it: no run of play as moves and resolutions |
| `notes/mission-2/architecture/mvp-cut.md` | deployment | 1 | another product's local deployment example (Flexo MMS, in a clone), not a rig of byoo's |
| `notes/mission-2/architecture/terms.md` | trajectory | 2 | a trajectory of states, the sequence x_0 to x_N of a run (GDS's sense, which byoo neither holds nor rebuilds), and the record's term for it: no run of play as moves and resolutions |
| `notes/mission-2/functional/conceptual.md` | deployment | 1 | CON-3 says a deployment binds the game to real systems of record: a deployment in the glossary's ruled sense (a rig on the custodian's facilities) |
| `notes/mission-2/functional/glossary.md` | deployment | 1 | the term's own entry (its id, name and definition: one running game bound to real systems of record, with actual actors), a deployment in the glossary's ruled sense; whatever a rig holds, binds, supplies, runs or must satisfy is *rig* and is renamed |
| `notes/mission-2/functional/glossary.md` | measurement | 2 | control theory's measurement of the plant, and the chief engineer's 26 Dec rulings' own word, each quoted in the column of its source |
| `notes/mission-2/functional/glossary.md` | trajectory | 2 | a trajectory of states, the sequence x_0 to x_N of a run (GDS's sense, which byoo neither holds nor rebuilds), and the record's term for it: no run of play as moves and resolutions |
| `notes/mission-2/functional/glossary.yaml` | deployment | 3 | the term's own entry (its id, name and definition: one running game bound to real systems of record, with actual actors), a deployment in the glossary's ruled sense; whatever a rig holds, binds, supplies, runs or must satisfy is *rig* and is renamed |
| `notes/mission-2/functional/glossary.yaml` | measurement | 5 | the yaml term ids `measurement-index`, `measurement-action` and `measurement-number` (identifiers kept by default 2; the glossary check reads them by id); control theory's measurement of the plant and the chief engineer's 26 Dec rulings' own word, each quoted in the column of its source |
| `notes/mission-2/functional/glossary.yaml` | trajectory | 4 | a trajectory of states, the sequence x_0 to x_N of a run (GDS's sense, which byoo neither holds nor rebuilds), and the record's term for it: no run of play as moves and resolutions (the section title, the term id and its text) |
| `notes/mission-2/functional/requirements.md` | trajectory | 2 | a trajectory of states, the sequence x_0 to x_N of a run (GDS's sense, which byoo neither holds nor rebuilds), and the record's term for it: no run of play as moves and resolutions |
| `notes/mission-2/functional/requirements.yaml` | trajectory | 2 | a trajectory of states, the sequence x_0 to x_N of a run (GDS's sense, which byoo neither holds nor rebuilds), and the record's term for it: no run of play as moves and resolutions |
| `notes/mission-2/functional/spec.md` | deployment | 3 | the custodian's log: the verbose store of a deployment (line 273), and a running deployment's concurrent requests (two lines): a deployment in the glossary's ruled sense, running on the custodian's facilities; whatever a rig holds, binds, supplies, runs or must satisfy is *rig* and is renamed |
| `notes/mission-2/functional/spec.md` | trajectory | 7 | a trajectory of states, the sequence x_0 to x_N of a run (GDS's sense, which byoo neither holds nor rebuilds), and the record's term for it: no run of play as moves and resolutions |
| `notes/mission-2/logical/boundaries.md` | deployment | 1 | the custodian as the keeper of the deployment (19:16): a deployment on the custodian's facilities, in the glossary's ruled sense; whatever a rig holds, binds, supplies or runs is *rig* and is renamed |
| `notes/mission-2/physical/component-map.md` | deployment | 1 | PD-9's words 'one process per deployment', in a generated row whose source is `spec/physical/component_map.py`: a deployment on the custodian's facilities |
| `notes/mission-2/physical/decisions/PD-5-state-and-job-stores.md` | deployment | 1 | the per-deployment resolution lock, which serialises the concurrent requests of one running process: a deployment on the custodian's facilities |
| `notes/mission-2/physical/decisions/PD-7-role-policy-authority.md` | deployment | 1 | 'turnkey deployment', how readily a deployment is put into use: a deployment on the custodian's facilities |
| `notes/mission-2/physical/decisions/PD-9-image-base.md` | deployment | 3 | the container image and process of a deployment on the custodian's facilities (one process per deployment, two deployments as two containers, a stdio deployment's missing health check) and the file `deployment.md` named in an open item |
| `notes/mission-2/physical/deployment.md` | deployment | 21 | the file's own title and yaml key, and its lines on the processes, containers, volumes and health check of a deployment on the custodian's facilities |
| `notes/mission-2/physical/sprints/S1-mcp-sdk.md` | deployment | 1 | the proxy in front of an HTTP deployment: a deployment on the custodian's facilities |
| `notes/mission-2/physical/sprints/S1-mcp-sdk.md` | measurement | 1 | ordinary English for measuring ('not new measurement', of judgements changed on newer evidence), not the game's act of computing its metrics |
| `notes/mission-2/physical/sprints/S4-log-store.md` | deployment | 1 | 'the deployment record', the physical record `deployment.md` of a deployment on the custodian's facilities, which the flag is stated for |
| `notes/mission-2/physical/sprints/S5-state-and-job-stores.md` | deployment | 1 | 'the deployment record', the physical record `deployment.md` of a deployment on the custodian's facilities, which the flags are stated for |
| `notes/mission-2/physical/sprints/S7-role-policy-authority.md` | deployment | 2 | an HTTP deployment that works with byoo's own parts, and an option's cost as a client adapter and a deployment: a deployment on the custodian's facilities |
| `notes/mission-2/physical/sprints/S8-conformance-engine.md` | measurement | 2 | the measured numbers of a build study (the section `Measurements` and 'measurements above': import time and install size), ordinary measuring and not the game's act of computing its metrics |
| `notes/mission-2/physical/sprints/S9-image-base.md` | measurement | 1 | the section `Measurements`, the measured numbers of a build study (import time and install size), ordinary measuring and not the game's act of computing its metrics |
| `notes/mission-2/physical/trace.md` | deployment | 67 | generated by `spec/physical/trace.py`: the file `deployment.md` (its gap titles, its sections and its yaml key `deployment`), the physical record of a deployment on the custodian's facilities, and gap 19's deployments as two containers |
| `notes/mission-3/documentation-scope.md` | deployment | 6 | the file name `deployment.md` in a source path (four lines), the mission's own words 'runs two deployments of it side by side', quoted from `MISSION-3.md` (one line), and the retired-word list's gloss of 'instance' and 'instances' (line 44), which are running servers on the facilities, the glossary's deployment |
| `notes/mission-3/documentation-scope.md` | measurement | 1 | section 8's avoided word as a search word of the vocabulary check that the plan quotes: a word list, data of a check |
| `spec/functional/base.py` | measurement | 1 | the event kind `measurement`, a value of code kept by default 2 |
| `spec/functional/evaluate.py` | trajectory | 8 | a trajectory of states, the sequence x_0 to x_N of a run, and the field `trajectory` that holds it: a code name kept by default 2, and no run of play as moves and resolutions |
| `spec/functional/examples/eligibility.py` | measurement | 1 | the event kind `measurement`, a value of code kept by default 2 |
| `spec/functional/examples/game.py` | measurement | 2 | the event kind `measurement`, a value of code kept by default 2 |
| `spec/functional/examples/game.py` | trajectory | 7 | a trajectory of states, the sequence x_0 to x_N of a run, and the field `trajectory` that holds it: a code name kept by default 2, and no run of play as moves and resolutions |
| `spec/functional/examples/letters.py` | measurement | 1 | the event kind `measurement`, a value of code kept by default 2 |
| `spec/functional/examples/traceability.py` | measurement | 1 | the event kind `measurement`, a value of code kept by default 2 |
| `spec/functional/model.py` | trajectory | 1 | a trajectory of states, the sequence x_0 to x_N of a run, and the field `trajectory` that holds it: a code name kept by default 2, and no run of play as moves and resolutions |
| `spec/logical/components.py` | measurement | 1 | the event kind `measurement`, a value of code kept by default 2 |
| `spec/physical/component_map.py` | deployment | 1 | PD-9's words 'one process per deployment', which a test reads: a deployment on the custodian's facilities |
| `spec/physical/trace.py` | deployment | 37 | the file `deployment.md` (its gap titles, its sections and its yaml key `deployment`), the physical record of a deployment on the custodian's facilities, and PD-9's two deployments as two containers |
| `tests/functional/test_derivation_trials.py` | deployment | 4 | the identifier `deployment` (a parameter, a variable or a table's name): a code name that section 9 does not list, kept by default 2 |
| `tests/functional/test_evaluate_resolution.py` | trajectory | 1 | a trajectory of states, the sequence x_0 to x_N of a run, and the field `trajectory` that holds it: a code name kept by default 2, and no run of play as moves and resolutions |
| `tests/functional/test_example_eligibility.py` | measurement | 1 | the event kind `measurement`, a value of code that a test reads: kept by default 2 |
| `tests/functional/test_example_eligibility.py` | trajectory | 19 | a trajectory of states, the sequence x_0 to x_N of a run, and the field `trajectory` that holds it: a code name kept by default 2, and no run of play as moves and resolutions |
| `tests/functional/test_example_letters.py` | measurement | 2 | the event kind `measurement`, a value of code that a test reads: kept by default 2 |
| `tests/functional/test_example_letters.py` | trajectory | 16 | a trajectory of states, the sequence x_0 to x_N of a run, and the field `trajectory` that holds it: a code name kept by default 2, and no run of play as moves and resolutions |
| `tests/functional/test_example_minimal.py` | trajectory | 23 | a trajectory of states, the sequence x_0 to x_N of a run, and the field `trajectory` that holds it: a code name kept by default 2, and no run of play as moves and resolutions |
| `tests/functional/test_example_sensing.py` | trajectory | 4 | a trajectory of states, the sequence x_0 to x_N of a run, and the field `trajectory` that holds it: a code name kept by default 2, and no run of play as moves and resolutions |
| `tests/functional/test_example_traceability.py` | measurement | 2 | the name of a scenario, which is a test id: kept so that no id moves (default 2) |
| `tests/functional/test_example_traceability.py` | trajectory | 17 | a trajectory of states, the sequence x_0 to x_N of a run, and the field `trajectory` that holds it: a code name kept by default 2, and no run of play as moves and resolutions |
| `tests/functional/test_functional_base.py` | deployment | 6 | the identifier `deployment` (a parameter, a variable or a table's name): a code name that section 9 does not list, kept by default 2 |
| `tests/functional/test_functional_base.py` | measurement | 2 | the event kind `measurement`, a value of code that a test reads: kept by default 2 |
| `tests/functional/test_game_deployment.py` | trajectory | 5 | a trajectory of states, the sequence x_0 to x_N of a run, and the field `trajectory` that holds it: a code name kept by default 2, and no run of play as moves and resolutions |
| `tests/functional/test_persisting_hookup.py` | deployment | 12 | the identifier `deployment` (a parameter, a variable or a table's name): a code name that section 9 does not list, kept by default 2 |
| `tests/logical/test_logical_components.py` | measurement | 1 | the event kind `measurement`, a value of code that a test reads: kept by default 2 |
| `tests/logical/test_logical_example_game.py` | measurement | 2 | the name of a scenario, which is a test id: kept so that no id moves (default 2) |
| `tests/logical/test_logical_example_game.py` | trajectory | 4 | a trajectory of states, the sequence x_0 to x_N of a run, and the field `trajectory` that holds it: a code name kept by default 2, and no run of play as moves and resolutions |
| `tests/logical/test_logical_example_traceability.py` | measurement | 4 | the name of a scenario, which is a test id: kept so that no id moves (default 2) |
| `tests/logical/test_logical_fa1_expected_metric.py` | measurement | 1 | the name of a scenario, which is a test id: kept so that no id moves (default 2) |
| `tests/logical/test_logical_one_binding.py` | deployment | 3 | the identifier `deployment` (a parameter, a variable or a table's name): a code name that section 9 does not list, kept by default 2 |
| `tests/logical/test_logical_persisting_hookup.py` | deployment | 7 | the identifier `deployment` (a parameter, a variable or a table's name): a code name that section 9 does not list, kept by default 2 |
| `tests/logical/test_logical_roles_metric_ledger.py` | measurement | 1 | the event kind `measurement`, a value of code that a test reads: kept by default 2 |
| `tests/physical/test_physical_deployment.py` | deployment | 47 | the file `deployment.md` and its `deployment` yaml block, the physical record of a deployment on the custodian's facilities |
| `tests/physical/test_physical_trace.py` | deployment | 8 | the file `deployment.md` and its `deployment` yaml block, the physical record of a deployment on the custodian's facilities |
| `tests/scripts/glossary_gaps.py` | measurement | 1 | section 8's avoided word, as the glossary check's data: a word list |
| `tests/scripts/rename_equivalence.py` | deployment | 2 | the rename table's own words and the planted cases of this check, data of the check |
| `tests/scripts/rename_equivalence.py` | fitting | 4 | the rename table's own words and the planted cases of this check, data of the check |
| `tests/scripts/rename_equivalence.py` | measurement | 3 | the rename table's own words and the planted cases of this check, data of the check |
| `tests/scripts/rename_equivalence.py` | trajectory | 2 | the rename table's own words and the planted cases of this check, data of the check |
| `tests/scripts/rename_list_checks.py` | measurement | 1 | section 8's avoided word, as the vocabulary check's data: a word list |
| `tests/scripts/test_glossary_rulings.py` | deployment | 5 | the glossary check's snapshot and planted text: the old words as data, and the glossary's own rows that name them, among them the approved continuous delivery entry |
| `tests/scripts/test_glossary_rulings.py` | fitting | 5 | the glossary check's snapshot and planted text: the old words as data, and the glossary's own rows that name them |
| `tests/scripts/test_glossary_rulings.py` | measurement | 5 | the glossary check's snapshot and planted text: the old words as data, and the glossary's own rows that name them |
| `tests/scripts/test_glossary_rulings.py` | trajectory | 2 | the glossary check's snapshot and planted text: the old words as data, and the glossary's own rows that name them |
| `tests/scripts/test_rename_list.py` | fitting | 1 | a section 9 code name that the list check expects with no row (`Measurement`, `fitting`): data of that check |
| `tests/scripts/test_rename_list.py` | measurement | 1 | a section 9 code name that the list check expects with no row (`Measurement`, `fitting`): data of that check |
| `tests/scripts/test_vocabulary_identifiers.py` | fitting | 5 | the section 9 code names as the data of the identifier check: the planted tree of names that the real terms file must fail, the new names it must pass, and the terms' own reasons |
| `tests/scripts/test_vocabulary_identifiers.py` | measurement | 3 | the section 9 code names as the data of the identifier check: the planted tree of names that the real terms file must fail, the new names it must pass, and the terms' own reasons |
| `tests/scripts/test_vocabulary_renames.py` | deployment | 16 | the rename table's own words and the planted cases of this check, data of the check |
| `tests/scripts/test_vocabulary_renames.py` | fitting | 11 | the rename table's own words and the planted cases of this check, data of the check |
| `tests/scripts/test_vocabulary_renames.py` | measurement | 12 | the rename table's own words and the planted cases of this check, data of the check |
| `tests/scripts/test_vocabulary_renames.py` | trajectory | 4 | the rename table's own words and the planted cases of this check, data of the check |
| `tests/support/hookup.py` | deployment | 5 | the identifier `deployment` (a parameter, a variable or a table's name): a code name that section 9 does not list, kept by default 2 |
| `work-packages/INDEX.md` | trajectory | 1 | the title of the first mission's package 5f in the index's history (its engine is pruned): not a run of play as moves and resolutions |

## Unowned hits

Listed only (lines with each word, at the head of the unit), for the files that no batch owns yet: the design set, the current records, the history and the rest. This record is not counted.

| File | deployment | measurement | fitting | trajectory |
|---|---|---|---|---|
| `MISSION-2-primer.md` |  |  |  | 5 |
| `MISSION-2-prior-art.md` | 1 |  |  |  |
| `MISSION-2.md` | 1 | 4 |  |  |
| `MISSION-3.md` | 7 |  | 1 |  |
| `docs/vocabulary/crosswalk/crosswalk.md` |  | 4 |  |  |
| `docs/vocabulary/crosswalk/crosswalk.ttl` |  | 4 |  |  |
| `docs/vocabulary/crosswalk/sources.md` |  | 1 |  |  |
| `docs/vocabulary/glossary.md` | 3 | 2 | 1 |  |
| `notes/directions/undertext-capture.md` |  |  |  | 4 |
| `notes/inputs/next-mission-directions.md` | 1 |  |  | 1 |
| `notes/mission-2/audits/docs.md` | 1 | 1 |  |  |
| `notes/mission-2/audits/overbuild.md` | 2 |  | 7 |  |
| `notes/mission-2/audits/terms.md` | 3 |  | 1 |  |
| `notes/mission-2/game-variants.md` |  |  |  | 2 |
| `notes/mission-2/game-vernacular.md` | 1 |  |  |  |
| `notes/mission-2/glossary-frame.md` | 2 |  |  |  |
| `notes/mission-2/research/RS1-flexo-sysml.md` | 4 |  |  |  |
| `notes/mission-2/research/RS3-oracle-interfaces.md` |  | 1 |  |  |
| `notes/mission-2/research/RS5-mcp-images.md` | 1 |  |  |  |
| `notes/mission-2/research/RS7-rbac-authority.md` | 1 |  |  |  |
| `notes/mission-2/research/catalogue/requirements-traceability.md` |  | 1 |  |  |
| `notes/mission-2/research/concept-audit.md` |  |  |  | 3 |
| `notes/mission-2/research/dsg-blog.md` | 1 |  |  |  |
| `notes/mission-2/research/governance-lessons-sourcecred.md` | 1 |  |  |  |
| `notes/mission-2/terminology-proposal.md` | 3 |  | 2 |  |
| `notes/mission-3/code-inventory.md` | 7 | 1 |  | 1 |
| `notes/mission-3/research/README.md` | 1 |  |  |  |
| `notes/mission-3/research/gaps.md` | 10 | 1 |  |  |
| `notes/mission-3/research/slots.md` |  | 2 |  | 1 |
| `scripts/vocabulary-terms.txt` |  | 1 |  |  |
| `work-packages/MISSION-2-breakdown.md` |  |  |  | 1 |
| `work-packages/MISSION-2-closing-plan.md` | 3 | 1 |  |  |
| `work-packages/MISSION-2-decisions.md` | 7 | 7 | 2 | 6 |
| `work-packages/MISSION-3-decisions.md` | 3 | 3 | 3 | 2 |
| `work-packages/MISSION-decisions.md` |  |  |  | 1 |
| `work-packages/WP12-review.md` | 1 |  |  |  |
| `work-packages/WP14-source-trace.md` |  | 2 | 2 |  |
| `work-packages/WP14b-scope-of-work.md` |  |  |  | 2 |
| `work-packages/WP14c-decisions.md` |  | 16 | 2 |  |
| `work-packages/WP14c-review.md` |  | 6 |  |  |
| `work-packages/WP14c-scope-of-work.md` |  | 3 |  | 2 |
| `work-packages/WP14c-trials/trial-A.md` |  | 7 |  |  |
| `work-packages/WP14c-trials/trial-B.md` |  | 3 |  |  |
| `work-packages/WP14c-trials/trial-C.md` |  | 3 |  |  |
| `work-packages/WP14c-trials/trial-D.md` |  | 3 |  |  |
| `work-packages/WP14d-decisions.md` |  | 4 | 6 |  |
| `work-packages/WP14d-review.md` | 1 | 1 | 5 |  |
| `work-packages/WP14d-scope-of-work.md` | 1 | 1 | 3 |  |
| `work-packages/WP15-decisions.md` |  |  | 1 |  |
| `work-packages/WP15-review.md` | 9 |  |  |  |
| `work-packages/WP15-scope-of-work.md` | 2 |  | 2 |  |
| `work-packages/WP18-kept-battery-ids.txt` |  | 54 | 1 |  |
| `work-packages/WP18-pruning-list.md` | 3 | 1 |  |  |
| `work-packages/WP19-baseline-ids.txt` |  | 54 | 1 |  |
| `work-packages/WP19-carve-list.md` | 21 | 2 | 17 |  |
| `work-packages/WP19-final-ids.txt` |  | 54 | 1 |  |
| `work-packages/WP19-progress.md` | 2 |  | 1 |  |
| `work-packages/WP20-baseline-ids.txt` |  | 54 | 1 |  |
| `work-packages/WP20-decisions.md` | 5 | 7 | 1 |  |
| `work-packages/WP20-final-ids.txt` |  | 54 | 1 |  |
| `work-packages/WP20-glossary-proposals.md` | 7 | 9 | 6 |  |
| `work-packages/WP20-package-check.md` |  | 6 |  |  |
| `work-packages/WP20-progress.md` | 1 | 7 |  |  |
| `work-packages/WP20-rename-list.md` | 21 | 131 | 1 | 1 |
| `work-packages/WP20-scope-of-work.md` |  | 1 | 2 |  |
| `work-packages/WP22-decisions.md` | 1 |  |  |  |
| `work-packages/WP22-discoveries.md` | 1 |  |  |  |
| `work-packages/WP22-scope-of-work.md` | 1 |  |  |  |
| `work-packages/WP23-decisions.md` | 2 | 2 | 2 |  |
| `work-packages/WP23-glossary-request.md` | 4 |  |  |  |
| `work-packages/WP23-scope-of-work.md` | 11 | 15 | 14 | 7 |
| `work-packages/WP24-scope-of-work.md` | 1 | 1 | 1 | 1 |
| `work-packages/board.md` | 1 | 2 | 1 |  |
| `work-packages/briefs/morning-2026-12-27.md` | 1 |  |  |  |
| `work-packages/briefs/pm-handover.md` |  | 1 | 1 |  |
| `work-packages/briefs/wp19-c5-brief-common.txt` | 1 |  |  |  |
| `work-packages/briefs/wp19-c5b-brief.txt` |  |  | 1 |  |
| `work-packages/briefs/wp19-c5d-brief.txt` | 4 |  |  |  |
| `work-packages/briefs/wp19-c5e-brief.txt` | 1 |  |  |  |
| `work-packages/briefs/wp20-g-driver.txt` | 25 | 18 | 29 |  |
| `work-packages/briefs/wp20-l-driver.txt` | 2 |  |  |  |
| `work-packages/briefs/wp20-l5-driver.txt` | 13 | 5 |  |  |
| `work-packages/briefs/wp20-later-units-items.txt` | 5 | 1 |  |  |
| `work-packages/briefs/wp20-r-architecture-driver.txt` | 11 | 19 |  |  |
| `work-packages/briefs/wp20-r-functional-driver.txt` | 23 | 27 |  |  |
| `work-packages/briefs/wp20-r-logical-2-driver.txt` | 15 | 22 | 5 |  |
| `work-packages/briefs/wp20-r-logical-3-driver.txt` | 19 | 41 | 2 |  |
| `work-packages/briefs/wp20-r-logical-brief.txt` | 1 | 1 |  |  |
| `work-packages/briefs/wp20-r-logical-driver.txt` | 4 | 19 | 4 |  |
| `work-packages/briefs/wp20-r-physical-brief.txt` | 1 |  |  |  |
| `work-packages/briefs/wp20-r-physical-driver.txt` | 69 | 7 | 1 |  |
| `work-packages/briefs/wp20-records-common.txt` | 2 | 1 |  |  |
| `work-packages/briefs/wp20-w10-brief.txt` |  | 3 |  |  |
| `work-packages/briefs/wp20-w10-driver.txt` |  | 1 |  |  |
| `work-packages/briefs/wp20-w10b-driver.txt` | 1 |  |  |  |
| `work-packages/briefs/wp20-w11b-driver.txt` |  | 4 |  |  |
| `work-packages/briefs/wp20-w12-brief.txt` | 3 |  |  |  |
| `work-packages/briefs/wp20-w12-driver.txt` | 40 |  |  |  |
| `work-packages/briefs/wp20-w13-brief.txt` | 1 | 1 |  |  |
| `work-packages/briefs/wp20-w13-driver.txt` |  | 1 |  |  |
| `work-packages/briefs/wp20-w13b-brief.txt` | 1 | 1 |  |  |
| `work-packages/briefs/wp20-w13b-driver.txt` |  | 3 |  |  |
| `work-packages/briefs/wp20-w15-brief.txt` | 1 | 1 |  |  |
| `work-packages/briefs/wp20-w15-driver.txt` | 13 | 36 |  |  |
| `work-packages/briefs/wp20-w16-driver.txt` | 10 | 1 |  |  |
| `work-packages/briefs/wp20-w17-driver.txt` |  | 25 |  |  |
| `work-packages/briefs/wp20-w8-brief.txt` | 1 |  |  |  |
| `work-packages/briefs/wp20-wk-brief.txt` |  | 1 |  |  |
| `work-packages/briefs/wp20-wk-driver.txt` |  | 2 |  |  |
| `work-packages/briefs/wp21-brief-common.txt` | 1 |  |  |  |
| `work-packages/briefs/wp21-pc-driver.txt` | 1 |  |  |  |
| `work-packages/briefs/wp21-r8-driver.txt` | 1 |  |  |  |
| `work-packages/briefs/wp21-u3-driver.txt` | 1 |  |  |  |
| `work-packages/briefs/wp22-brief-common.txt` | 1 | 1 | 1 |  |
| `work-packages/briefs/wp22-f-brief.txt` |  |  | 1 |  |
| `work-packages/briefs/wp22-u0-brief.txt` | 1 |  |  |  |
| `work-packages/briefs/wp22-u3-brief.txt` | 2 |  |  |  |
| `work-packages/briefs/wp22-u5-brief.txt` | 1 | 1 | 1 |  |
| `work-packages/briefs/wp23-glossary-draft.md` | 3 | 4 | 2 | 2 |
| `work-packages/briefs/wp23-scope-agent-brief.txt` | 2 | 2 | 1 | 2 |
| `work-packages/briefs/wp23-u1-brief.txt` | 1 | 1 | 1 | 1 |
| `work-packages/briefs/wp23-u2-brief.txt` | 1 | 2 | 2 | 1 |
| `work-packages/briefs/wp24-brief-common.txt` | 1 | 1 | 1 | 1 |
| `work-packages/driver-log.md` | 3 | 2 |  |  |

## Totals

- Kept rows: 92 for 65 files; kept lines: 504 (deployment 277, measurement 63, fitting 26, trajectory 138).
- Kept lines by reason:

| Reason | Rows | Lines |
|---|---|---|
| a code name (an identifier) | 6 | 37 |
| a deployment on the custodian's facilities | 22 | 209 |
| a scenario name that is a test id | 4 | 9 |
| a sensor's reading, or an analysis's read of the systems | 2 | 2 |
| a source path to `deployment.md`, and the mission's own words quoted | 1 | 6 |
| a trajectory of states, and its field | 19 | 129 |
| a yaml term id, or a source's word quoted in its source's column | 2 | 7 |
| an event kind, and the code name `Measurement` | 11 | 14 |
| another product's deployment, not a rig of byoo's | 2 | 2 |
| data of the vocabulary checks | 19 | 84 |
| ordinary measuring, not the game's act of computing its metrics | 3 | 4 |
| the title of a first-mission package, in the index's history | 1 | 1 |

- Unowned: 124 files; lines deployment 448, measurement 793, fitting 142, trajectory 47.

## Senses of *step* and *realisation*

Neither word is a row; each line was read by sense (default 8). Lines in `spec/` and `tests/` outside `tests/scripts/` (the checks' data) at the reference commit; none was renamed.

| Sense | Lines | Where |
|---|---|---|
| the AICC step of a position or stage (the lifecycle's step) | 16 | `spec/functional/base.py`, the five functional examples with a stage table, five logical examples |
| ordinary English: a step of the work, a build step, 'in-step', '(next step)' | 5 | `spec/functional/examples/game.py`, `spec/logical/examples/game.py`, `spec/physical/trace.py`, `tests/functional/test_derivation_trials.py` |
| a first-mission module path `step/...` | 20 | `spec/physical/replaces.yaml`, `component_map.py`, `tests/physical/test_physical_component_map.py` |
| the retired term id `execute-declared-step`, named to be absent | 4 | `tests/logical/test_logical_requirements_glossary.py` |
| a procedure's step in a script's text | 3 | `tests/test_check_sh.py` |
| one state update | 0 | |
| *realisation*: how a logical item is built (the component map's column and function) | 3 | `spec/physical/component_map.py` |

### Batch 3: `step` in the functional and architecture records

Lines at the head of the batch, read one by one (the figures `f3`, `f4`, `f5` are three more lines of the first two kinds below). One state update was renamed to *resolution* in 49 lines: 42 in `architecture/math-spec.md` (the section titles 4 and 4.1 and 5.3, the symbol table, the proofs, the gap table) and the two figures `f8-maid.svg` and `f9-step-dag.svg` (the file name is a path and stays), and the 5 lines that cite those titles or terms (`functional/spec.md` twice, `functional/glossary.yaml` twice, the 18:08 row of `functional/README.md`).

| Sense | Lines | Where |
|---|---|---|
| the AICC step of a position or stage (its status, its confirm step, a stage's steps) | 114 | `functional/`, `architecture/*.md`, `math-spec.md` |
| a procedure's step: the order of checks (`Step 1` to `Step 6` of `coupling-analysis.md`), `identify` as one step, a layman's SOP step | 25 | `coupling-analysis.md`, `math-spec.md`, `review-*.md`, `functional/README.md`, `conceptual.md` |
| a sweep's step (`steps of 0.001`) or a step in another source (a game theory's improvement step) | 8 | `trade-studies/`, `functional/glossary.yaml` |
| a name: the term `step` for the AICC step, the file `f9-step-dag.svg`, a tool's own diagram (`gds-viz step diagram`) | 10 | `functional/glossary.yaml`, `architecture/README.md`, `T1-encoding-form.md` |
| one state update | 0 | renamed |

The architecture glossary's row `Resolution map` no longer lists *step map*, the old name that `math-spec.md` used for the same term.

### Batch 4: `step` in the logical and physical records, the contracts and the current records

Lines at the branch point, read one by one (102 lines in the batch's paths). One state update was renamed to *resolution* in 20 lines: the sprint records' step lock (now the resolution lock, as `deployment.md` and PD-5 already name it), a step's entries, a step index, a committed or a half step, one read transaction per step, the cross-step wires of the 21:19 row, the 18:08 row's circuits (`logical/README.md`, as in the functional README), the probe `s5_step_token.py`'s two docstring lines, and `architecture-practice.md`'s functional row (the parts, their couplings, the resolution).

| Sense | Lines | Where |
|---|---|---|
| the AICC step of a position or stage (its status, its confirm step, a stage's steps) | 31 | `contracts/` |
| a procedure's step: the order of checks, a script's or a build's step (and one line that names the retired word) | 15 | `contracts/adapter.md`, `crew-stations.md`, `architecture-practice.md`, `documentation-scope.md`, `trace.md` |
| a first-mission module path or name `step` | 25 | `component-map.md`, `PD-8`, `S8`, `INDEX.md` |
| a sweep's step (`0.01 steps`) | 6 | `S1`, `S2`, `S3-scratch/rob.py`, `S4`, `S8`, `S9` |
| a step of the clock (a backward step) | 2 | `PD-4`, `S4` |
| ordinary English: 'out-of-step' | 3 | `S4-scratch/s5_step_token.py`, `S5` |
| one state update | 20 | renamed |
