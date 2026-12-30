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
| R-13 | Out | A game run from a temporary folder, and two rigs side by side, are tests of the base: the base's phase, not the research. |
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

What byoo takes. Typed, declared building blocks: a slot has a fixed job and a contract, and a component fills it. Schemas that say what each part means: an oracle's question and answer, and a coupling's facts, are each read through a declared schema, and a reading says where it came from. Checks at assembly: an ill-formed game is refused before it runs, naming the slot and the fault. Components as parameterised classes that the designer fits, where fitting need not mean fitting from data, though a fitted predictor may be a player's way of choosing. A typed record of what ran with what, which the ledger keeps for the game's own realisation, apart from the custodian's logs.

Where byoo departs, and why. Actors are in the loop, and a game is a dynamical system (distributed control and a dynamic game), not a computational DAG. A pipeline is a directed acyclic graph: data enters, parts run in order, an output leaves, and no part answers for what it does in the world. In a game, players move, the world answers through sensors and actuators, and governance closes a slower loop by revising the rules, so the graph closes on itself and its parts are actors. byoo takes the pipeline's discipline of typed, declared parts and not its shape. Nothing in this record assumes that a game's parts run once and in order; a tool built on that assumption (a scheduler of a graph, a lineage store of one run) is weighed in an entry only as a part's own tool.

## Contract faults

Each row is a place where reading the contract against the candidates, or against another part of the record, shows the contract wrong, incomplete or ambiguous. The record lists a fault and fixes none: nothing under `spec/` changes (R-15). The proposed home is a proposal; the ACE places each row in a scope at the package's acceptance. The ids follow the order in which the units found the faults, and each entry's **Contract faults** field names the rows of its item.

6 rows

| ID | Name | Date | Item | Contract path | What is wrong | Evidence | Proposed home |
|---|---|---|---|---|---|---|---|
| F1 | guard conditions may be undetermined | 2026-12-29 | rules | `spec/logical/declarations.py`, `spec/logical/components.py` | A rule's guard condition (`Condition.fn`) returns true, false or none, so a guard may be undetermined. The glossary gives three values to a coupling alone, and the contract does not say whether a rule's condition may be undetermined or what follows when it is. | `spec/logical/declarations.py` (`Condition.fn`) and `spec/logical/components.py` (`state_check`) against `docs/vocabulary/glossary.md`; `notes/mission-3/code-inventory.md`, section 9, item 2; precedents in the rules entry of `notes/mission-3/research/slots.md`: FEEL, XACML's Indeterminate, Rego's undefined; read 2026-12-29 | phase 3 (the contract should say whether a rule's condition may be undetermined and what follows); phase 2 can press it |
| F2 | a grant names a stage, so permission reads the state | 2026-12-29 | roles | `spec/logical/declarations.py`, `spec/logical/components.py` | A grant is a role, an action and a stage (`Roles.grants`), so permission reads the stage of the case, which is state. The glossary has admissibility read the state and permissibility read only who is moving, and the contract does not say whether permission may vary by stage. | `spec/logical/declarations.py` (`Roles.grants`) and `spec/logical/components.py` (`role_check`) against `docs/vocabulary/glossary.md`; `notes/mission-2/research/RS7-rbac-authority.md`, item 2; the roles entry of `notes/mission-3/research/slots.md`; read 2026-12-29 | phase 3 (does permission vary by stage, or does the rules slot alone hold the stage) |
| F3 | a reading's how is not in the reading, and its when is the resolution index, not a time at the sensor | 2026-12-29 | sensor | `spec/functional/base.py` | The glossary's reading says which sensor, how and when. `Read` holds a value, a token, a source and a time, with no field for how, and its time is the resolution index and not a time taken at the sensor. | `docs/vocabulary/glossary.md` (reading) against `spec/functional/base.py` (`Read`); the sensor entry of `notes/mission-3/research/hookups.md`: SOSA/SSN gives a procedure and separate phenomenon and result times; read 2026-12-29 | phase 3 (a contract correction, R-15); phase 2 (two sensors on one variable press it) |
| F4 | the source is a label, not a proof; spoofing resistance rests on it | 2026-12-29 | sensor, actuator | `spec/functional/base.py` | The glossary has the source let a game resist spoofing, but `Read.source` is a name the adapter supplies, so it is a label and not a proof, and no page read makes a source or a receipt unforgeable. | `docs/vocabulary/glossary.md` against `spec/functional/base.py` (`Read.source`); the sensor and actuator entries of `notes/mission-3/research/hookups.md`: CloudEvents defines no authentication, RFC 9334 (attestation), RFC 9943 and Standard Webhooks (signed receipts); read 2026-12-29 | phase 3 (who vouches for a source and a receipt; the custodian's calibration) |
| F5 | the logs' persistence binding still reads as a custodian-bound store | 2026-12-29 | the logs' interface | `spec/logical/components.py`, `spec/functional/byoo.py`, `notes/mission-2/logical/boundaries.md` | The specification binds a verbose persistence, through `Custodian.persist`, to a store that keeps every event whole, so the logs still read as a store the custodian binds. The glossary keeps the logs neither a slot nor a hookup and R-17 has the base keep no log store; it is unclear whether the binding is the logs' interface or the ledger's. | `docs/vocabulary/glossary.md` (logs) and `MISSION-3.md` (R-17) against `spec/logical/components.py` (about lines 413 to 420 and 492), `spec/functional/byoo.py` (about lines 179 and 329) and `notes/mission-2/logical/boundaries.md`, section 5; the logs' interface entry of `notes/mission-3/research/gaps.md`; read 2026-12-29 | phase 3 (a contract correction through the chief engineer, R-15); phase 2 can press it |
| F6 | a metric's range has a silent default | 2026-12-29 | metrics | `spec/logical/declarations.py`, `spec/logical/components.py` | `Metric.eps` defaults to 0.0 and a value is within range when it is at most eps, so a metric declared with no range is in range only at 0.0, though R-8 says each metric has an acceptable range. | `spec/logical/declarations.py` (`Metric.eps`) and `spec/logical/components.py` (`metric_evaluation`); the examples in `spec/logical/examples/` declare a `Metric` with no `eps`; `MISSION-3.md` (R-8); the metrics entry of `notes/mission-3/research/slots.md`; read 2026-12-29 | phase 3 (refuse an undeclared range, or state the default); phase 2's examples press it |

## Inventory dispositions changed

None changed.

0 rows

Every one of the fourteen entries ends its Inventory field with `confirmed` and none says `changed`. Two kinds of difference from the inventory are not changes. The inventory is a dated snapshot (27 Dec 2026, at `a7d64bc4`): where a part it lists has since moved, the entry gives the current path, and the emulated sensor and actuator, which the inventory lists under `spec/logical/binding.py` with the disposition move (test support, examples), now stand in `tests/support/world.py`, so the entries say `confirmed (carried out by WP19)`. And a part that stands only at the first mission's commit (`f2d8fcec`) was deleted by the pruning, which the inventory's own dispositions allowed for. Neither is a discovery, as the ACE called on 29 Dec 2026 at 20:45 (`work-packages/WP22-decisions.md`). The one thing the research adds to the inventory, the workflow definition `.github/workflows/ci.yml` as the pattern for the template's CI, is noted in its entry as an addition and changes no disposition.

## New questions

A new question is something the research shows needs deciding that no slot, hookup or gap entry owns. The ids follow the order in which the units found them, and an entry names a row in its prose where it raises the question.

9 rows

| ID | Name | Date | Item | Evidence | Proposed home |
|---|---|---|---|---|---|
| Q1 | the world model's laws of motion have no owner in the contract | 2026-12-29 | world model | `docs/vocabulary/glossary.md` (laws of motion belong to the world model) against `spec/logical/declarations.py`, where `Action.values`, `Action.wr` and `GameDeclaration.tau` sit with the actions; the inventory's row for the first mission's domain registry, in `notes/mission-3/code-inventory.md`; the world model entry of `notes/mission-3/research/slots.md`; read 2026-12-29 | phase 3 (which slot holds how facts change); phase 2 presses it with a world that changes on its own |
| Q2 | an actuation whose receipt arrives late or never: its retry and its identity | 2026-12-29 | actuator | The specification covers a silent system of record, as cannot be determined in the same resolution, but neither the result kinds nor R-6 say what a missing receipt or a repeat is: `tests/support/world.py` (`actuate`) maps only the world's disposition to cannot be determined. The MCP tools page (a lost response may hide a run), Stripe (the first outcome is saved under a key) and Temporal (an activity may run more than once), in the actuator entry of `notes/mission-3/research/hookups.md`; read 2026-12-29 | phase 3 (with the result-kinds change already in the inventory's row R-5); phase 2 (an emulated actuator that drops a receipt) |
| Q3 | an oracle never acts on the world, and its interface cannot hold that | 2026-12-29 | oracle | The MCP tools page: annotations such as `readOnlyHint` are untrusted unless the server is, in the oracle entry of `notes/mission-3/research/hookups.md`; the glossary, and K-4 and WB-4 of `notes/mission-2/logical/boundaries.md`, rely on where the answer goes and not on the interface; read 2026-12-29 | phase 3 (a check, or the custodian's provisioning rule) |
| Q4 | the interface by which a deployment exposes its readings to CA/CP | 2026-12-29 | CA/CP for games | `MISSION-3.md` (R-19: a running deployment reports continuously) against `notes/mission-2/logical/boundaries.md`, section 4 (read-only views only): no entry owns whether readings are pulled or emitted, or whether they share the logs' emit seam; the overview page of Prometheus describes a pull arrangement, in the CA/CP entry of `notes/mission-3/research/gaps.md`; read 2026-12-29 | phase 2 (the template game's CA/CP presses it), then phase 3 |
| Q5 | CI/CD and CA/CP have no glossary entry, and the mission never expands CA/CP | 2026-12-29 | CI/CD for games, CA/CP for games | `docs/vocabulary/glossary.md` has neither; `MISSION-3.md` uses both unexpanded (lines 22, 69, 114 and 138); the glossary changes only by the chief engineer's ruling; the ACE's call of 21:03 on 29 Dec 2026 in `work-packages/WP22-decisions.md`; read 2026-12-29 | package: the vocabulary package that writes the chief engineer's rulings of 29 Dec (a glossary-entry request to him) |
| Q6 | which potential: exact or ordinal | 2026-12-29 | metrics | The Wikipedia article on potential games (a secondary source, read 2026-12-29) defines an exact and an ordinal potential; the glossary's wording, that the potential improves when any player improves its own standing, fits the ordinal case; R-8 says only computable; weighted sums stand in `spec/logical/examples/tuning.py` and `spec/functional/examples/game.py`; the metrics entry of `notes/mission-3/research/slots.md` | phase 3 (a design question or a trade study) |
| Q7 | ledger integrity across entries | 2026-12-29 | ledger | `spec/functional/base.py` (`entry`: its docstring calls the predecessor link provisional and says it is not kept) and `notes/mission-2/logical/boundaries.md`, row 4; RFC 9162 (read 2026-12-29) gives append-only Merkle logs that show a later log does not contain an earlier one; the glossary says procedural legitimacy can be proved from the ledger, while R-9's test covers only the version in force; the ledger entry of `notes/mission-3/research/slots.md` | phase 3 (a design question) |
| Q8 | why a coupling cannot be determined | 2026-12-29 | couplings | `spec/logical/declarations.py` (`Condition.fn` returns a boolean or none); the CEL language definition (read 2026-12-29) separates an error from an unknown, and cel-go returns a residual for unknown values; the oracle entry's third test tells malformed, undetermined and failed apart (`notes/mission-3/research/hookups.md`); R-7 gives a coupling three values only; the couplings entry of `notes/mission-3/research/slots.md` | phase 3 (a design question) |
| Q9 | what keys a playbook | 2026-12-29 | playbooks | The glossary says a playbook applies once state, role and stage have narrowed the choices and names no key; `spec/logical/listing.py` holds no guidance; the first mission's guidance keys by record type, kind and topic (`f2d8fcec:src/byoo/domain/guidance.py`); AGENTS.md selects by the nearest file, Agent Skills by a description, CDS Hooks by a hook point; the playbooks entry of `notes/mission-3/research/slots.md` | phase 3 (a design question), pressed by the full-game example in phase 2 |

## Quotations

Every quotation in the four research files: text inside quotation marks that an entry gives as the words of a candidate's page or of a standard. A quotation is exact text read on the page, and the check finds each in the entry it names, with a source URL that the entry's Candidates field holds. This is a list and not a verification: no page was read again to make it, and the whole-package review checks every row against its page. Where an entry says it read only part of a page, a quotation must come from the part read. The check also fails a quotation of four words or more in an area file outside the Inventory field that is neither listed here nor found verbatim in a document of byoo; a shorter quotation of a candidate's words is left to the review.

62 rows

| Quotation | Attributed to | Source URL | Entry | Where read |
|---|---|---|---|---|
| with formally defined meaning | OWL 2 Web Ontology Language Document Overview (W3C) | https://www.w3.org/TR/owl2-overview/ | world model | the page, as fetched (the entry states no part limit) |
| a container and an interface to exchange dynamic simulation models | FMI (Functional Mock-up Interface) | https://fmi-standard.org/ | world model | the page, as fetched (the entry states no part limit) |
| model exchange and co-simulation | FMI (Functional Mock-up Interface) | https://fmi-standard.org/ | world model | the page, as fetched (the entry states no part limit) |
| FEEL uses three-valued boolean logic, so a boolean logic expression may have values `true`, `false`, or `null` | Drools DMN guide, version 10.1.0 | https://kie.apache.org/docs/10.1.x/drools/drools/DMN/index.html | rules | the page, as fetched (the entry states no part limit) |
| a language for writing and enforcing authorization policies | Cedar | https://github.com/cedar-policy/cedar | rules | the repository page, as fetched (the entry states no part limit) |
| common authorization models such as RBAC and ABAC | Cedar | https://github.com/cedar-policy/cedar | roles | the repository page, as fetched (the entry states no part limit) |
| a locally unique and never reassigned identifier within the Issuer | OpenID Connect Core 1.0 | https://openid.net/specs/openid-connect-core-1_0.html | roles | the page, to character 100,000 of about 286,000 (as the entry says) |
| all scorer objects follow the convention that higher return values are better than lower return values | scikit-learn: metrics and scoring | https://scikit-learn.org/stable/modules/model_evaluation.html | metrics | the page, the first 100,000 of 175,660 characters (as the entry says) |
| ranges from 0 to 1 | scikit-learn: metrics and scoring | https://scikit-learn.org/stable/modules/model_evaluation.html | metrics | the page, the first 100,000 of 175,660 characters (as the entry says) |
| Scores above .8 are generally considered good agreement | scikit-learn: metrics and scoring | https://scikit-learn.org/stable/modules/model_evaluation.html | metrics | the page, the first 100,000 of 175,660 characters (as the entry says) |
| a library for easily evaluating machine learning models and datasets | Hugging Face Evaluate | https://huggingface.co/docs/evaluate/index | metrics | the page, as fetched (the entry states no part limit) |
| the metrics limitations and usage | Hugging Face Evaluate | https://huggingface.co/docs/evaluate/index | metrics | the page, as fetched (the entry states no part limit) |
| computes how far is the signal w at time t from satisfying/violating phi | RTAMT | https://github.com/nickovic/rtamt | metrics | the repository page, as fetched (the entry states no part limit) |
| still preliminary work | PyViability | https://timziebart.github.io/PyViability | metrics | the page, as fetched (the entry states no part limit) |
| the change in the potential Φ equals the change in the utility of that player | Wikipedia: Potential game (a secondary source) | https://en.wikipedia.org/wiki/Potential_game | metrics | the page, as fetched (the entry states no part limit) |
| as they are issued or observed | RFC 9162 (Certificate Transparency, version 2.0) | https://www.rfc-editor.org/rfc/rfc9162 | ledger | the page, as fetched (the entry states no part limit) |
| append-only and built on Merkle trees | RFC 9162 (Certificate Transparency, version 2.0) | https://www.rfc-editor.org/rfc/rfc9162 | ledger | the page, as fetched (the entry states no part limit) |
| tile-based transparency logs | Tessera | https://github.com/transparency-dev/trillian-tessera | ledger | the repository page, as fetched (the entry states no part limit) |
| an immutable database | immudb | https://github.com/codenotary/immudb | ledger | the repository page, as fetched (the entry states no part limit) |
| can add new versions of existing records, but never change or delete records | immudb | https://github.com/codenotary/immudb | ledger | the repository page, as fetched (the entry states no part limit) |
| cryptographic commit log with parallel Merkle Tree | immudb | https://github.com/codenotary/immudb | ledger | the repository page, as fetched (the entry states no part limit) |
| something that bears some form of responsibility for an activity | PROV-O (W3C) | https://www.w3.org/TR/prov-o/ | ledger | the page, to 100,000 of 263,673 characters (as the entry says) |
| allows for a plan to be specified | PROV-O (W3C) | https://www.w3.org/TR/prov-o/ | ledger | the page, to 100,000 of 263,673 characters (as the entry says) |
| a set of actions or steps intended by one or more agents to achieve some goals | PROV-O (W3C) | https://www.w3.org/TR/prov-o/ | ledger | the page, to 100,000 of 263,673 characters (as the entry says) |
| capture all changes to an application state as a sequence of events | Martin Fowler: Event Sourcing | https://martinfowler.com/eaaDev/EventSourcing.html | ledger | the page, as fetched (the entry states no part limit) |
| must be written only after those changes have been logged | PostgreSQL documentation: write-ahead log | https://www.postgresql.org/docs/current/wal-intro.html | ledger | the page, as fetched (the entry states no part limit) |
| a hook-based pattern for invoking decision support from within a clinician's workflow | CDS Hooks 2.0.1 | https://cds-hooks.hl7.org/ | playbooks | the page, as fetched (the entry states no part limit) |
| in order of increasing urgency | CDS Hooks 2.0.1 | https://cds-hooks.hl7.org/ | playbooks | the page, as fetched (the entry states no part limit) |
| MUST be represented in (GitHub Flavored) Markdown | CDS Hooks 2.0.1 | https://cds-hooks.hl7.org/ | playbooks | the page, as fetched (the entry states no part limit) |
| MAY display | CDS Hooks 2.0.1 | https://cds-hooks.hl7.org/ | playbooks | the page, as fetched (the entry states no part limit) |
| that the user may accept or reject | CDS Hooks 2.0.1 | https://cds-hooks.hl7.org/ | playbooks | the page, as fetched (the entry states no part limit) |
| may be auto-applied without user intervention | CDS Hooks 2.0.1 | https://cds-hooks.hl7.org/ | playbooks | the page, as fetched (the entry states no part limit) |
| without displaying the card | CDS Hooks 2.0.1 | https://cds-hooks.hl7.org/ | playbooks | the page, as fetched (the entry states no part limit) |
| suggestions ... the user may accept or reject | CDS Hooks 2.0.1 | https://cds-hooks.hl7.org/ | playbooks | the page, as fetched (the entry states no part limit) |
| a workflow for security orchestration containing a set of steps | CACAO Security Playbooks 2.0 | https://docs.oasis-open.org/cacao/security-playbooks/v2.0/security-playbooks-v2.0.html | playbooks | the page, as fetched (the entry states no part limit) |
| contains the actual commands to be executed by an agent against a set of targets | CACAO Security Playbooks 2.0 | https://docs.oasis-open.org/cacao/security-playbooks/v2.0/security-playbooks-v2.0.html | playbooks | the page, as fetched (the entry states no part limit) |
| may be executed ad-hoc, periodically, or triggered | CACAO Security Playbooks 2.0 | https://docs.oasis-open.org/cacao/security-playbooks/v2.0/security-playbooks-v2.0.html | playbooks | the page, as fetched (the entry states no part limit) |
| commands to be executed ... against a set of targets | CACAO Security Playbooks 2.0 | https://docs.oasis-open.org/cacao/security-playbooks/v2.0/security-playbooks-v2.0.html | playbooks | the page, as fetched (the entry states no part limit) |
| a README for agents | AGENTS.md | https://agents.md/ | playbooks | the page, as fetched (the entry states no part limit) |
| should describe both what the skill does and when to use it | Agent Skills | https://agentskills.io/specification | playbooks | the page, as fetched (the entry states no part limit) |
| a space-separated string of tools that are pre-approved to run | Agent Skills | https://agentskills.io/specification | playbooks | the page, as fetched (the entry states no part limit) |
| pythonic implementation of behaviour trees | py_trees | https://py-trees.readthedocs.io/en/devel/introduction.html | playbooks | the page, as fetched (the entry states no part limit) |
| a decision making engine often used in the gaming and robotics industries | py_trees | https://py-trees.readthedocs.io/en/devel/introduction.html | playbooks | the page, as fetched (the entry states no part limit) |
| a decision making engine | py_trees | https://py-trees.readthedocs.io/en/devel/introduction.html | playbooks | the page, as fetched (the entry states no part limit) |
| define problems in a simple, intuitive, and planner independent way | Unified Planning | https://unified-planning.readthedocs.io/en/latest/ | playbooks | the page, as fetched (the entry states no part limit) |
| has become the de-facto standard for business processes diagrams | BPMN 2.0.2 | https://www.omg.org/spec/BPMN/2.0.2/About-BPMN | playbooks | the page, as fetched (the entry states no part limit) |
| precise enough to allow BPMN diagrams to be translated into software process components | BPMN 2.0.2 | https://www.omg.org/spec/BPMN/2.0.2/About-BPMN | playbooks | the page, as fetched (the entry states no part limit) |
| independent of any particular implementation environment | BPMN 2.0.2 | https://www.omg.org/spec/BPMN/2.0.2/About-BPMN | playbooks | the page, as fetched (the entry states no part limit) |
| SQL uses a three-valued logic system with true, false, and null, which represents "unknown" | PostgreSQL documentation: logical operators | https://www.postgresql.org/docs/current/functions-logical.html | couplings | the page, as fetched (the entry states no part limit) |
| the output value is NA only if the result cannot be determined solely based on the other input | pandas: nullable boolean data type | https://pandas.pydata.org/docs/user_guide/boolean.html | couplings | the page, as fetched (the entry states no part limit) |
| treated as False | pandas: nullable boolean data type | https://pandas.pydata.org/docs/user_guide/boolean.html | couplings | the page, as fetched (the entry states no part limit) |
| The result is false if one value is false | Camunda: FEEL boolean expressions | https://docs.camunda.io/docs/components/modeler/feel/language-guide/feel-boolean-expressions/ | couplings | the page, as fetched (the entry states no part limit) |
| are considered valid inputs | CEL language definition | https://github.com/google/cel-spec | couplings | the page, as fetched (the entry states no part limit) |
| terminating | CEL language definition | https://github.com/google/cel-spec | couplings | the page, as fetched (the entry states no part limit) |
| side-effect-free | CEL language definition | https://github.com/google/cel-spec | couplings | the page, as fetched (the entry states no part limit) |
| the first [falsy] argument, or the last | JsonLogic | https://jsonlogic.com/ | couplings | the page, as fetched (the entry states no part limit) |
| is specifically designed not to execute Python code | Python documentation: ast | https://docs.python.org/3/library/ast.html | couplings | the page, as fetched (the entry states no part limit) |
| calling it on untrusted data is thus not recommended | Python documentation: ast | https://docs.python.org/3/library/ast.html | couplings | the page, as fetched (the entry states no part limit) |
| no warranty, no guarantee | simpleeval | https://pypi.org/project/simpleeval/ | couplings | the page, as fetched (the entry states no part limit) |
| a system's accuracy | SOSA/SSN (W3C) | https://www.w3.org/TR/vocab-ssn/ | sensor | the page, to 100,000 of 238,983 characters (as the entry says) |
| 06 Feb | CloudEvents: the v1.0.2 release as its releases page shows it | https://github.com/cloudevents/spec | the logs' interface | the repository's releases page, as fetched (the entry states no part limit) |
| a container runtime such as Docker | Dagger | https://github.com/dagger/dagger | CI/CD for games | the repository page, as fetched (the entry states no part limit) |

### Not quotations

178 spans

The rule applied: text in quotation marks is a quotation only when it is given as the words of a candidate or a standard. Not quotations are (1) the words of byoo's own documents, which are the inventory's, the glossary's, the mission's, the specification's, Mission 2's records' and the first mission's code, in their own place; (2) a tool's or standard's own term used as a name (a field, a class, a classifier value, the title of a page or of a paper), marked as the tool's word and not as a sentence of its page; and (3) byoo's own words used as terms (the title of an index section, a disposition). Of the spans that remain, 102 stand in Inventory fields (the inventory's, the glossary's and the first mission's words and paths), 14 stand elsewhere, run to four words or more and are found verbatim in a document of byoo (a glossary entry, a mission requirement, a Mission 2 record), and 62 are shorter terms and names. The index holds no quotation outside this table.

## Sources

No private source was read; text read from the web or a clone was taken as data; reference clones were read by file reads only.
