# The research record: existing tools and standards for each slot, hookup and gap

## Items

This record weighs, for each slot, each hookup and each part the code inventory found missing, what exists, what byoo takes from it, and where and why byoo departs. It chooses nothing: it sets the candidates beside the contract so that phase 2's examples know which contracts to press and phase 3's trade studies start from the alternatives. Its entries are in three area files, one `## <item name>` entry per item, and every entry has the same seven bold labels in this order: **Contract** (what the item must meet, at the logical level, with the paths it is stated from), **Candidates** (a table of candidate, link, licence or publisher, upkeep and the date read, or 'None found.' with the places searched), **Takes**, **Departs**, **Placement** (one of five places, with the reason), **Inventory** (the code inventory's disposition for the parts concerned, then `confirmed` or `changed`) and **Contract faults** (`none`, or the ids of the faults listed below). The actuator's entry also has a part labelled **Receipts** in Candidates, Takes and Departs. A check reads this form: `tests/scripts/test_research_record.py`.

| Item | Kind | Entry | Counted under |
|---|---|---|---|
| world model | slot | [slots.md#world-model](slots.md#world-model) | Here. |
| rules | slot | [slots.md#rules](slots.md#rules) | Here. |
| roles | slot | [slots.md#roles](slots.md#roles) | Here. |
| metrics | slot | [slots.md#metrics](slots.md#metrics) | Here. |
| ledger | slot | [slots.md#ledger](slots.md#ledger) | Here. |
| playbooks | slot | [slots.md#playbooks](slots.md#playbooks) | Here, as a slot, and not as a gap; the listing's guidance is counted here too. |
| couplings | slot | [slots.md#couplings](slots.md#couplings) | Here; a coupling is an oracle in a slot, and the oracle's entry points here. |
| sensor | hookup | [hookups.md#sensor](hookups.md#sensor) | Here. |
| actuator | hookup | [hookups.md#actuator](hookups.md#actuator) | Here, and receipts with it, in a part of its own; there is no separate item for receipts. |
| oracle | hookup | [hookups.md#oracle](hookups.md#oracle) | Here, for the oracles that answer from outside the game; couplings are counted under the slot. |
| the logs' interface | gap | [gaps.md#the-logs-interface](gaps.md#the-logs-interface) | Here, as a gap: the logs are the custodian's and are neither a slot nor a hookup. |
| the image definition | gap | [gaps.md#the-image-definition](gaps.md#the-image-definition) | Here. |
| CI/CD for games | gap | [gaps.md#cicd-for-games](gaps.md#cicd-for-games) | Here. |
| CA/CP for games | gap | [gaps.md#cacp-for-games](gaps.md#cacp-for-games) | Here. |

## Overlaps

Where two things in the record are one thing seen twice, the table names both entries and the one that counts it.

| Overlap | Entries | Counted once under | Why |
|---|---|---|---|
| receipts and the actuator | [hookups.md#actuator](hookups.md#actuator), and the Receipts part of the actuator's entry, which is the same entry | [hookups.md#actuator](hookups.md#actuator) | The inventory lists receipts as a missing part of their own (its row R-6); the glossary makes a receipt the actuator's own report of what it did. The actuator's entry holds a Receipts part, and no item stands for receipts alone. |
| couplings and the oracle | [slots.md#couplings](slots.md#couplings), [hookups.md#oracle](hookups.md#oracle) | [slots.md#couplings](slots.md#couplings) | A coupling is an oracle in a slot: three-valued booleans in, one out, with declared schemas. The slot's contract is counted with the slot; the oracle's entry covers the oracles that answer from outside the game and cites the couplings' entry for the shared question-and-answer form. |
| the logs' interface and the logs as the custodian's | [gaps.md#the-logs-interface](gaps.md#the-logs-interface), and the logs as the custodian's, which have no entry of their own | [gaps.md#the-logs-interface](gaps.md#the-logs-interface) | The logs come with the custodian's tooling and are not a slot (glossary, section 5), so what the base owes them is a gap: how it emits them (mission requirement R-17), not the stores or their analysis. |
| playbooks and the listing | [slots.md#playbooks](slots.md#playbooks), and the listing, which has no entry of its own | [slots.md#playbooks](slots.md#playbooks) | The listing returns the playbook's guidance where there is one (inventory section 6). The listing is the machinery's and the adapter's; what the guidance holds, and the slot that holds it, are counted under the slot. |

## The inventory's section 6

Each row of the code inventory's section 6 (`notes/mission-3/code-inventory.md`), in its order, with the entry that covers it, or the reason it is out. 'Out' means the row is not one of the fourteen items; the scope leaves it with Mission 2's research and the inventory's dispositions.

| Row | Covered by | Note |
|---|---|---|
| R-6 | [hookups.md#actuator](hookups.md#actuator) | Receipts: the Receipts part of the actuator's entry. |
| R-5 | Out | The result kinds are machinery that resolves moves, not a slot, a hookup or a gap; phase 3 corrects them among the contracts, from Mission 2's research and the inventory. |
| R-4, R-5 | [slots.md#playbooks](slots.md#playbooks) | Playbooks, and the guidance that the listing returns (see the overlaps). |
| R-14 | Out | The documentation site, its configuration and its docstring lint belong to the base's phase and to phase 6's research sprint. |
| R-11 | [gaps.md#the-image-definition](gaps.md#the-image-definition), [gaps.md#cicd-for-games](gaps.md#cicd-for-games) | The image definition, and the continuous-integration job that builds the image and serves an example. |
| R-17 | [gaps.md#the-logs-interface](gaps.md#the-logs-interface) | The base emits its logs to the custodian's tooling. |
| R-7 | [slots.md#couplings](slots.md#couplings) | Three-valued conditions with declared schemas, as an optional slot; the oracle's entry shares the schema form. |
| R-13 | Out | A game run from a temporary folder, and two deployments side by side, are tests of the base: the base's phase, not the research. |
| R-8 | [slots.md#metrics](slots.md#metrics), [gaps.md#cacp-for-games](gaps.md#cacp-for-games) | The envelope check and the potential come from the metrics; assessing play against the envelope is the monitoring that CA/CP for games does. |
| R-9 | [slots.md#ledger](slots.md#ledger) | Reconstructing the version in force for each move, from the ledger's record. |

## The production machine-learning pipeline

The mission names the production machine-learning pipeline as the nearest analogy to a game: typed building blocks, hooked up to data sources and to downstream consumers, with standards that decide what can plug into what. This is the record's one statement on it. It is written from the six public pages below, read on 2026-12-29, and an entry that draws on the analogy cites this section and does not restate it. Nothing here chooses a tool.

| Candidate | Link | Licence or publisher | Upkeep | Read |
|---|---|---|---|---|
| scikit-learn: Pipeline, ColumnTransformer, FeatureUnion | https://scikit-learn.org/stable/modules/compose.html | BSD-3-Clause | 1.10.0 on 2026-12-10; releases every few months (1.9.1 on 2026-09-11, 1.9.0 on 2026-06-02) | 2026-12-29 |
| Kubeflow Pipelines | https://www.kubeflow.org/docs/components/pipelines/overview/ ; https://www.kubeflow.org/docs/components/pipelines/user-guides/data-handling/data-types/ | Apache-2.0 | 2.18.3 on 2026-12-02; patch releases every few weeks (2.18.2 on 2026-11-23) | 2026-12-29 |
| MLflow: the signature of a logged predictor | https://mlflow.org/docs/latest/ml/model/signatures/ | Apache-2.0 | 3.19.0 on 2026-12-21; releases within the month before it | 2026-12-29 |
| ML Metadata (MLMD) | https://www.tensorflow.org/tfx/guide/mlmd | Apache-2.0 | 1.22.0 on 2026-12-18; the release before it on 2026-06-09 | 2026-12-29 |
| ONNX | https://github.com/onnx/onnx | Apache-2.0 | 1.24.0 on 2026-12-18; 1.23.2 on 2026-10-06 | 2026-12-29 |
| Open Inference Protocol | https://github.com/kserve/open-inference-protocol | KServe project, specification under Apache-2.0; no release tagged | Latest commit 2025-05-12; quiet since | 2026-12-29 |

What each page gave. scikit-learn's pipeline classes chain named parts, address a part's parameters as `<part>__<parameter>`, let a part be replaced or passed through (Pipeline) or dropped (FeatureUnion), and refuse an assembly in which a part that must pass data on cannot (all but the last part must transform); every part is a parameterised class that the designer fits. Kubeflow Pipelines' data-types page has a component declare typed inputs and outputs in its signature (parameters, which suit small amounts of data, apart from artifacts such as datasets, models and metrics) and calls strongly typed components a data contract between tasks; its overview has a pipeline compiled to a neutral definition that a conforming backend runs. MLflow's signature is the declared contract of what a trained predictor takes and returns, checked when it is loaded or served, accepting a safe conversion and refusing an unsafe one. ML Metadata records, in typed form, what ran with which inputs and what it produced, so that lineage can be traced; its storage is pluggable. ONNX is a standard for what can plug into what: a graph of parts with standard data types, a versioned set of built-in functions, and shape and type inference. The Open Inference Protocol fixes how a question goes to a predictor and an answer returns, each input and output named, typed and shaped, with a refused request answered by an error.

What byoo takes. Typed, declared building blocks: a slot has a fixed job and a contract, and a component fills it. Schemas that say what each part means: an oracle's question and answer, and a coupling's facts, are each read through a declared schema, and a reading says where it came from. Checks at assembly: an ill-formed game is refused before it runs, naming the slot and the fault. Components as parameterised classes that the designer fits, where fitting need not mean fitting from data, though a fitted predictor may be a player's way of choosing. A typed record of what ran with what, which the ledger keeps for the game's own trajectory, apart from the custodian's logs.

Where byoo departs, and why. Actors are in the loop, and a game is a dynamical system (distributed control and a dynamic game), not a computational DAG. A pipeline is a directed acyclic graph: data enters, parts run in order, an output leaves, and no part answers for what it does in the world. In a game, players move, the world answers through sensors and actuators, and governance closes a slower loop by revising the rules, so the graph closes on itself and its parts are actors. byoo takes the pipeline's discipline of typed, declared parts and not its shape. Nothing in this record assumes that a game's parts run once and in order; a tool built on that assumption (a scheduler of a graph, a lineage store of one run) is weighed in an entry only as a part's own tool.

## Contract faults

Written by the last unit.

## Inventory dispositions changed

Written by the last unit.

## Sources

No private source was read; text read from the web or a clone was taken as data; reference clones were read by file reads only.
