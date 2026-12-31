# Sequencing research: BlockScience's MAIDs, GDS and cadCAD, and what they cite

| | |
|---|---|
| **Package** | WP30, the sequencing engine to design parity (`work-packages/WP30-scope-of-work.md`), deliverable D-2 in part, requirement R-2, goal G2 |
| **Source kind** | BlockScience's post on MAIDs, GDS and cadCAD, named by the chief engineer (`notes/inputs/sequencing-engine.md`, 08:17), and the public works it cites or links that bear on sequencing; the public documentation of gds-core, whose split of controlled inputs from outside inputs the ruling on *signal* follows (`work-packages/WP28-decisions.md`, 08:28) |
| **Read** | Thu 31 Dec 2026, 08:40 to 08:49 (New York), by web fetch; every source below was opened, and none was taken from a summary of it |
| **What it is not** | It chooses nothing and writes no contract text. The findings for each folded question and 6.4's trade study are U2d's; the design is U3's |

**How to read it.** The words are the glossary's (`docs/vocabulary/glossary.md`), with *signal* and *verdict* in the sense ruled at 08:28. A source's own words are kept only where the source is described, in code type or glossed once: a MAID's *agent* is any decision maker, a player in byoo's words; cadCAD's `policy` is a function from the current state to a set of named values, which may stand for a player's way of choosing (byoo's *policy*), a rule of the modelled dynamics or an outside process, so the word is kept in code type; cadCAD's `signal` is one of those named values, a sense wider than byoo's *signal* (see part 4, the note after 6.12); a GDS `block` is a typed function box, unrelated to a blockchain's block. *Envelope* is cited as the contracts use it, and not adopted. "Not addressed" means the source was read for the point and says nothing on it.

## 1. Sources

| Id | Source | Link | Publisher or author | Read | Bears on |
|---|---|---|---|---|---|
| B1 | *Exploring Complex Systems Modeling with MAIDs, GDS & cadCAD*, 28 Oct 2024 | <https://blog.block.science/complex-systems-modeling-maids-gds-cadcad/> | BlockScience (the workshops led by its research engineer Octopus) | 31 Dec 2026 | The map of the three frameworks and their links; it names partial state update blocks and the admissible action space as workshop topics but does not explain them |
| B2 | Koller and Milch, *Multi-Agent Influence Diagrams for Representing and Solving Games* (the conference version the post links; its journal version, *Games and Economic Behavior* 45, 2003, DOI 10.1016/S0899-8256(02)00544-4, was not opened) | <https://ai.stanford.edu/~koller/Papers/Koller+Milch:IJCAI01.pdf> | Daphne Koller and Brian Milch, Stanford University | 31 Dec 2026 | What a decision may depend on (its parents), decision rules owned by one agent, moves made together, and strategic relevance |
| B3 | *Exploring MAIDs as a Family of Process DAGs* (no date shown) | <https://hackmd.io/X9sK2r2DTLexvIDyclfw5Q> | Michael Zargham, on HackMD | 31 Dec 2026 | How information edges order decisions and chance events; a fixed order against one the agents choose |
| B4 | Nag, Gupta, Sinha and Datta, *Multi Agent Influence Diagrams for DeFi Governance*, arXiv 2402.15037, v2 of 15 Oct 2024 (abstract and HTML) | <https://arxiv.org/html/2402.15037v2> | The authors, on arXiv | 31 Dec 2026 | Votes in sequence, a follower seeing the leader's vote; a price oracle fed by listed feeders and combined by a median |
| B5 | Zargham and Shorish, *Generalized Dynamical Systems Part I: Foundations*, WU Vienna working paper 8671, 2022: the abstract page only, since the publisher's page refused the fetch (HTTP 403) (the post links DOI 10.57938/e8d456ea-d975-4111-ac41-052ce73cb0cc, which resolves to the same refusing page) | <https://ideas.repec.org/p/wiw/wus051/8671.html> | Michael Zargham and Jamsheed Shorish; WU Vienna, Institute for Cryptoeconomics | 31 Dec 2026 | That a GDS maps a data structure to itself, with constraints on decisions, and that Part III implements it in cadCAD; its definitions are read here through gds-core (B14 to B16) |
| B6 | cadCAD documentation, *Simulation Configuration* | <https://github.com/cadCAD-org/cadCAD/blob/master/documentation/README.md> | cadCAD-org (cadCAD 0.5.3, MIT licence, per B8) | 31 Dec 2026 | Timesteps, substeps, partial state update blocks, what each function reads, and when a write becomes visible |
| B7 | cadCAD documentation, *Policy Aggregation* | <https://github.com/cadCAD-org/cadCAD/blob/master/documentation/Policy_Aggregation.md> | cadCAD-org | 31 Dec 2026 | How the outputs of several functions in one block are combined: a declared reduction, then declared maps |
| B8 | cadCAD repository README | <https://github.com/cadCAD-org/cadCAD> | cadCAD-org | 31 Dec 2026 | The version and licence; the README defers every mechanism to B6 and B7 |
| B9 | *Differential Specification Syntax Key*, 23 Sep 2019 | <https://community.cadcad.org/t/differential-specification-syntax-key/31> | Michael Zargham, on the cadCAD community forum | 31 Dec 2026 | Who may change the state (updates and outside processes only), outside processes untouched by players' actions, and why blocks are ordered |
| B10 | Workshop 4 slides, *The Modeling Process & Future Directions* | <https://www.slideshare.net/slideshow/workshop-4-the-modeling-process-future-directions-complex-systems-modeling-w-maids-gds-cadcad/272835684> | BlockScience, on SlideShare | 31 Dec 2026 | Partial state update blocks as the wiring of decisions to updates; a MAID's levels as stages of play; agents as parameters |
| B11 | *From Nash to Lyapunov*, 1 Oct 2018 | <https://blog.block.science/from-nash-to-lyapunov/> | BlockScience | 31 Dec 2026 | Potential games and descent; legal action sets fixing what can be reached |
| B12 | gds-framework on PyPI, version 0.3.0 of 3 Apr 2026 | <https://pypi.org/project/gds-framework/> | Dynamical Systems Group (repository <https://github.com/BlockScience/gds-core>, Apache-2.0) | 31 Dec 2026 | The four block roles and the mapping of each to GDS's maps |
| B13 | gds-core, *Glossary* | <https://github.com/BlockScience/gds-core/blob/main/docs/framework/guide/glossary.md> | Dynamical Systems Group | 31 Dec 2026 | The outside input z against the chosen action u; the admissible input set; the composed map, applied once per update of the whole state |
| B14 | gds-core, *Disturbance formalization* | <https://github.com/BlockScience/gds-core/blob/main/docs/framework/design/disturbance-formalization.md> | Dynamical Systems Group | 31 Dec 2026 | The split of the outside inputs into controlled inputs and disturbances, and the check that keeps disturbances off the decision map |
| B15 | gds-core, *Blocks* | <https://github.com/BlockScience/gds-core/blob/main/docs/framework/guide/blocks.md> | Dynamical Systems Group | 31 Dec 2026 | Composition in sequence and in parallel, feedback within one application, the loop across applications; only updates write state |
| B16 | gds-core, *Specification versus execution* | <https://github.com/BlockScience/gds-core/blob/main/docs/concepts/specification-vs-execution.md> | Dynamical Systems Group | 31 Dec 2026 | Structural checks at assembly, with every behaviour left to a runtime |
| B17 | gds-sim README, in gds-core | <https://github.com/BlockScience/gds-core/tree/main/packages/gds-sim> | Dynamical Systems Group | 31 Dec 2026 | A runtime loop the README calls cadCAD-like: every block once per timestep, a snapshot after each |

Opened and not bearing on sequencing, so cited nowhere below: the post's equilibrium-refinements paper (<https://arxiv.org/abs/2102.05008v1>, abstract only); the GDS state-space walkthrough notebook (<https://raw.githubusercontent.com/mzargham/gds-statespace-walkthrough/main/introduction.ipynb>, static spaces and points, no update); the MSML README and its *GDS Fundamentals* page (<https://github.com/BlockScience/MSML>, <https://dynamicalsystemsgroup.github.io/MSML/GDS%20Fundamentals.html>), which say only that wirings run blocks in sequence or in parallel; and the cadCAD engine specification the post links (<https://www.scribd.com/document/637260442/cadCAD-specification-document>), whose public page shows only an introduction. The post's *GDS Definitions & Quick Reference* (Google Drive) refused the fetch (HTTP 401).

## 2. How each source works

Each table takes one of R-2's seven dimensions. MAIDs are B2 to B4, GDS is B5 and gds-core B12 to B16, cadCAD is B6 to B10 with gds-sim (B17) beside it, and B11 stands alone. byoo's own reading of the same ground is in `notes/mission-2/functional/spec.md`: section 4.9 (interleaving, Proposition 3) and section 5 (the influence diagram, with the arrival order as a chance node and the player's information set as its listings up to the index). A source absent from a table does not address that dimension: B1 throughout (it maps the frameworks), B10 outside 2.2 and 2.4, and B17 in 2.1, 2.5 and 2.7.

### 2.1 Pending moves (the pool)

A blockchain's *mempool* is the pool of submitted transactions (a transaction: a signed request to change the ledger's state; a request, in byoo's words) not yet placed in a block: in byoo's words, requests received and not yet resolved. It is not byoo's queue of admitted moves waiting for a receipt (C-B5.16).

| Source | How it works |
|---|---|
| MAIDs (B2, B3) | Not addressed. Every decision is made at its node; nothing waits. byoo's diagram adds a "no move" value so that only actors who request are processed (spec section 5.1). |
| DeFi MAID (B4) | Not addressed. Two votes are cast at t=1 and t=2; nothing is held between them. |
| GDS, gds-core (B12 to B16) | Not addressed. gds-core states structure and runs nothing (B16). |
| cadCAD (B6) | Not addressed as such. Each function is called once per substep, synchronously. Its output is handed only to the updates of the same block (B6), so a pool would have to be held as a state variable written by an update: the engine holds nothing between blocks but the state (an inference from B6). |
| B11 | Not addressed. |

### 2.2 Ordering

| Source | How it works |
|---|---|
| MAIDs (B2) | A MAID is a directed acyclic graph. A decision may depend only on its parents, the variables its agent knows when it chooses. To turn a MAID into a game tree the paper takes any total order of the variables consistent with the graph's order. Two decisions with no information edge between them are moves made together, each without seeing the other. |
| MAIDs (B3) | Two ways to order: a strict order consistent with the graph, fixed in advance, or one the agents choose, which may differ between runs; the note conjectures that information edges already force the first. In its example, a missing information edge is what places a decision before a chance event: the agent cannot see the tree's death, so the patio is chosen first. |
| DeFi MAID (B4) | Sequential votes: the second voter sees the first vote; the paper reads it as leader and follower and adds that voting together would likely reach the same decision. |
| gds-core (B13, B15) | One application of the composed map is a decision map then an update map; a trajectory is that map applied again and again. Blocks compose in sequence, by matching outputs to inputs, or in parallel, with no type check; feedback runs backward within one application and the loop runs forward across applications. No order within one application is stated beyond the wiring. |
| cadCAD (B6, B9) | Timesteps run in sequence. Within a timestep the partial state update blocks run in the order of the declared list, each one a substep. Within one block, every function and update is independent of the others: each reads the state as the block began (the first half an inference from B6's visibility rule), and a value written in a block cannot affect that block's functions, only later blocks. The syntax key gives the reason for the ordered list: later blocks depend on what earlier blocks wrote. |
| gds-sim (B17) | The same shape: every declared block once per timestep, a snapshot of the state appended after each. |
| B10 | The slides build a MAID's levels, each node's parents lying in earlier levels, and read them as stages of the game; partial state update blocks wire decisions to updates. |
| B11 | Not addressed: descent is assumed, with no order or timing of the players' moves. |

### 2.3 Block or batch sizing

A blockchain's *block* is a batch of transactions fixed in order together and appended at once; here the word is kept for the sources' own boxes, and the batch is called a batch.

| Source | How it works |
|---|---|
| cadCAD (B6, B9) | The batch is the partial state update block: the set of functions and updates that read one snapshot. Its content is fixed by the declared configuration, not by how many inputs arrive. The syntax key says simple specifications use one or two blocks and complex ones up to eight to ten. A timestep holds every block once. |
| gds-sim (B17) | As cadCAD. |
| gds-core (B13, B15) | One application of the composed map; parallel composition groups independent blocks, with no rule for their size. |
| MAIDs (B2, B3), B4, B11 | Not addressed: a MAID is one graph for the whole game, and B3's stages, which B10 builds as the graph's levels. |

### 2.4 How observations (outside facts) clear

| Source | How it works |
|---|---|
| gds-core (B13, B14) | An outside input enters at a boundary block, as z. The design note splits those inputs into two disjoint parts: controlled inputs, which feed the decision map (a set point, a user's command, and an input a sensor observes and feeds to a controller), and disturbances, which bypass the decision map and enter the update directly (wind, noise, a shock in demand). Its routing check (DST-001) refuses a disturbance wired to a decision block. Within one application, then, a disturbance changes the state beside the decision, and decisions see it only through the next state. |
| cadCAD (B9) | Only updates and outside processes may change the state; players' actions and control functions reach it only through updates. An outside process is driven by a data feed and is unaffected by players' actions and control functions. Every flow is forward. Where the outside update sits in the block order is the configuration's; placed in an earlier block, it is seen by every later block's functions in the same timestep (an inference from B6's visibility rule). |
| MAIDs (B2, B3) | Outside facts are chance nodes. A decision sees one only through an information edge, and in B3's example the missing edge is what puts the decision first. |
| DeFi MAID (B4) | MakerDAO's oracle module, one for each kind of collateral: listed feeders send prices from outside the chain, a median is taken, and the result passes through a security module before another contract reads it. The paper does not describe that module's timing. |
| B10 | Not addressed beyond wiring: the slides name several variables updated together as events that happen together. |
| B11 | Not addressed. |

### 2.5 Identities and replay

A blockchain's *nonce* is a per-account counter that makes each transaction unique and orders an account's transactions; byoo's move identity (C-B5.26) is its nearest word.

| Source | How it works |
|---|---|
| MAIDs (B2) | Every decision variable belongs to exactly one agent, and a strategy is that agent's decision rules for its own variables. A decision is named by its variable, so another agent's decision is another variable. No repeat of a decision is modelled. |
| cadCAD (B6) | No identity for an action and no de-duplication. Every recorded state has a key: the run, the timestep and the substep (with the subset of a parameter sweep). Replay is a rerun of the configuration from its initial state. |
| gds-core (B13) | A trajectory is the sequence of states under the composed map; no identity is given to an input. |
| B4, B11 | Not addressed. |

### 2.6 Finality

A blockchain's *finality* is the point after which a recorded transaction can no longer be reversed; byoo's applied and stale are final states (C-B5.25).

| Source | How it works |
|---|---|
| cadCAD (B6, B9) | A block's writes are final when the block ends: later blocks read them, nothing reverses them, and the history only grows. The syntax key says the state update resolves once every partial update is complete. |
| gds-sim (B17) | As cadCAD: a snapshot after each block. |
| MAIDs (B2) | A decision, once made, is fixed; utilities are computed from fixed values. |
| gds-core (B16), B4 | Not addressed. |
| B11 | Not addressed as finality; see permissioning. |

### 2.7 Permissioning

| Source | How it works |
|---|---|
| MAIDs (B2) | Decisions are partitioned among agents, and only an agent sets its own; no other permission is modelled. |
| GDS, gds-core (B12, B13) | The admissible input set holds the inputs available at the current state; gds-core states it as a structural skeleton, and says checks of behaviour need a runtime. A constraint is a function of the state, and whether it depends on who acts is not addressed. byoo keeps the two apart: admissibility never depends on who moves, permissibility does (glossary, *rules*). |
| cadCAD (B9) | Control functions are the action space of the controlling party, and may change an update's parameters or availability but not the state; players' behaviour reaches the state only through updates; functions should not write state directly. That separates kinds of actor, not named actors. |
| DeFi MAID (B4) | Listed feeders only for prices; equal voting power, or votes weighted by stake. |
| B11 | Legal action sets fix which states can be reached, and the post says a chain's consensus lets only valid actions occur. |

## 3. What machinery and what rule

R-3: the base applies; the game declares through the ledger slot. Each row is a mechanism found above, sorted by whether every game would share it or a game would declare it.

| Mechanism | Source | Machinery or rule | Why |
|---|---|---|---|
| An ordered list of batches within one resolution, applied in list order | B6, B17 | Machinery to apply the list; rule for its content and order | cadCAD's engine only walks the list; the configuration writes it. A byoo game would declare it, except that observations clearing before moves is fixed by R-3 |
| Every update in one batch reads the state as the batch began, and its writes are seen only by later batches | B6 | Machinery | It is what makes the order inside a batch irrelevant, so no game needs to declare it |
| One update writes one variable | B6 | Machinery | A structural rule of the engine; it keeps two writes in one batch from meeting |
| Combining the outputs of several functions in one batch: merged by name, a declared reduction where two share a name, then declared maps | B7 | Machinery to merge by name and apply the declared functions; rule for the functions | The engine supplies the merge and calls whatever list the configuration names |
| The default reduction when none is declared (addition) | B7 | A rule the engine fixes | Under R-3 a default is a base rule unless the slot states it; a design that keeps a default must say whose it is |
| Batch size by declaration, not by count of arrivals | B6, B9 | Rule | The number and content of batches are the configuration's |
| The index of each recorded state (run, timestep, substep) | B6 | Machinery | Every record gets it whatever the game |
| Outside inputs split into controlled inputs and disturbances, disturbances kept off the decision map | B14 | Machinery for the check (DST-001); rule for which input is which | The tag on each boundary input is the specification's; the routing check is the library's, at assembly |
| Only updates write state | B13, B15, B9 | Machinery | A structural invariant every specification meets |
| Structural checks at assembly, behaviour at run time | B16 | Machinery | The split is the library's, not a specification's |
| The admissible input set at each state | B12, B13 | Rule for the set; machinery to test membership | The constraints are the specification's; holding a request against them is common to all |
| What each decision may depend on (its information edges) | B2, B3 | Rule for which facts a player sees; machinery for the fact that a player sees only its listing | In byoo the information structure is fixed (spec section 5.2) and its content follows the game's declarations |
| An order derived from the information edges | B3 | Machinery to derive it; rule for the edges it is derived from | The derivation is graph work every game shares; the edges come from declarations |
| Each decision owned by one agent | B2 | Machinery | It holds in every MAID; in byoo it is the move identity scoped by its actor (6.3's input) |
| Several listed sources combined into one value by a median | B4 | Rule for the combining; the custodian's for the list | The median is a choice; which feeders are listed is the binding's |
| Admissibility tied to a fall in a potential | B11 | Rule | A game declares its potentials and the condition (`WP28-decisions.md`, 08:32); the base evaluates it |

## 4. Bearing on the folded questions

Each entry gives today's behaviour first, from request 6 (`notes/mission-3/design/requests/6-phase-3-findings.md`) and the contracts, then the evidence, then the options the evidence suggests, ordered by how much changes. None is preferred.

### 6.2 What a refusal carries when several guards bear on one move

**Today.** No clause says; the specification's reading is every kind found, each with the name it concerns (`spec/logical/components.py::state_check`, `spec/functional/base.py::refused`). His ruling (c), that the game declares how the kinds combine and that with no declaration the refusal carries every kind, is an input reopened here.

**Evidence.** cadCAD's combining of outputs within one block is the closest analogue (B7). The outputs are merged by name: a name only one function gives passes as it is, and where several give one name, the first function of a declared list reduces them, then the rest of the list maps the merged result. With no list the reduction is addition. The analogy is structural only: cadCAD combines values before an update, not verdicts before a refusal. MAIDs and gds-core say nothing on combining.

**Options it suggests.**
- (i) A merge by name with nothing reduced: every kind found, each with its name. This is today's reading, and cadCAD's behaviour wherever no two outputs share a name.
- (ii) A merge by name with a reduction the game declares for kinds that meet on one name, and with none declared, every kind: the shape of his ruling (c), with cadCAD's reduction.
- (iii) As (ii), with maps the game declares over the merged refusal, such as one headline kind: the whole of cadCAD's declared list, and the largest change. A fixed order of kinds stated in the contract (request 6's option (b)) has no counterpart in these sources.

### 6.3 A spent identity repeated by another actor (an input)

**Today.** The role check refuses it (`tests/functional/test_move_identity.py::test_another_verified_actor_naming_a_spent_identity_is_refused_and_sees_nothing_of_it`). The input ruling: an identity is scoped by its actor, so another actor's call is a new move, decided on its merits.

**Evidence.** In a MAID every decision variable belongs to one agent, and a decision is named by its variable (B2), so the same name used by another agent names another decision. cadCAD has no identity (B6).

**Options it suggests.** None beyond the input: B2 matches a key of actor, case and identity, as ruled.

### 6.5 A retry after the head moved

**Today.** The base keeps no head and takes the predecessor as given (C-B3.8); the id covers the predecessor, so an entry rebuilt on a new head has another id (C-B3.5; `tests/functional/test_functional_chain.py::test_the_link_is_covered_by_the_entrys_own_hash_and_id`); C-B3.13 says only that a retry of the same event is safe.

**Evidence.** In cadCAD and gds-sim one loop places every batch and appends each state after it (B6, B17); nothing is built before its place in the order is fixed, and no other writer touches the history, so no race can be lost. A GDS trajectory gives each state exactly one predecessor (B13).

**Options it suggests.**
- (i) Today's behaviour, stated: a rebuilt entry is a new entry (request 6's (a)).
- (ii) A retry resends the entry as built and names the head it was built on, so a lost race is refused (request 6's (b)).
- (iii) Constructed from these sources: the machinery that fixes the canonical order assigns the predecessor when it places the entry, so no caller builds on a head and a retry carries none. It moves the link from the pipeline to the sequencing machinery, a larger change than (i) or (ii), and touches C-B3.8's "the base keeps no head".

### 6.6 Events with no case

**Today.** Case-less entries pass the check as one chain, and each case has its own chain (`tests/functional/test_functional_chain.py::test_two_cases_each_have_their_own_chain`).

**Evidence.** Each source keeps one order for everything: cadCAD's record is one sequence over every state variable, keyed by run, timestep and substep (B6); a GDS trajectory is one sequence of whole states (B13); a MAID is one graph for the game (B2). None partitions its order by any coordinate.

**Options it suggests.**
- (i) Case-less events form one chain, as today, and the contract says so (request 6's (a)).
- (ii) Constructed from these sources and from his direction of 08:04 (one canonical event sequence): one sequence of every event, with a case or none, and each case's chain read from it. It changes C-B3.8's chain per case and is the largest change.
Request 6's (b) (a chain for each event kind) and (c) (no chain) have no counterpart here.

### 6.8 One sensor for a variable, or several

**Today.** Binding refuses a second sensor for a variable; two gauges on one stock read under two variables (`tests/contract_examples/test_contract_fishery.py::test_f3_bind_refuses_two_sensors_claiming_one_variable`).

**Evidence.** In cadCAD one update writes one variable, but several functions in a block may give values under one name, combined by the declared reduction before the update reads them (B6, B7). MakerDAO's oracle combines prices from several listed feeders into one value by a median (B4). In a MAID a chance node may have many parents and one distribution over them (B2), so the combining belongs to the node.

**Options it suggests.**
- (i) One sensor for a variable, as today, stated (request 6's (a)).
- (ii) Several sensors held apart, each reading keyed by its source (request 6's (b)); no source here does this, since each combines before the state.
- (iii) Several sensors whose readings the game combines into one fact by a declared rule, such as a median (request 6's (c)), as cadCAD and MakerDAO do.

### 6.10 What an actuation carries

**Today.** The write passes a value, the tokens, the declared status and the identity; a receipt names its move by the identity or, with none, by the index of the resolution that sent it (`tests/functional/test_receipt_settle.py::test_the_key_is_the_identity_or_the_index_of_the_sending_resolution`); `Act` has no field for a player or a time.

**Evidence.** A cadCAD update receives the parameters, the substep, the history, the current state and the combined values, and not which function gave each value (B6); its record keys each state by its index. A gds-core update receives the state and the decision (B13). Neither hands its update a player or a time.

**Options it suggests.** Weak bearing: the index as the key of a move with no identity, as today (request 6's (a)), is nearest the sources' practice of keying each recorded state by its index (B6); on the player and the time they say nothing, so (b) and (c) are neither supported nor opposed.

### 6.12 What a tool of the adapter is

**Today.** No adapter is built; the listing has one row for each action and case, each with its own verdict (`tests/logical/test_logical_fa1_listing_rows.py::test_a_row_names_the_rule_check_as_unevaluated_exactly_when_its_write_values_come_from_parameters`), and some rows are estimated, which costs an oracle's call.

**Evidence.** gds-core states the admissible input set as a structural skeleton and leaves checks of behaviour to a runtime (B12, B13, B16): what may be asked is known from declarations, and whether it is admissible now is known only by running the checks. A MAID's decision has a domain and parents, and the paper sets its compact, factored form against a game tree's enumeration of every information set (B2).

**Options it suggests.**
- (i) An entry is one action in one case (request 6's (a)): the enumerated form, one entry for each information set of a game tree.
- (ii) An entry is an action with the case as an argument, and each fetch costs one listing (request 6's (b)): the factored form of B2.
- (iii) An entry is an action the actor's roles hold, from the declarations alone, and the rows with their verdicts are a separate call (request 6's (c)): gds-core's split of structure from behaviour.

**Note on the word *signal* (bears on 6.13's kind of question and on WP31's glossary text, not ruled here).** The 08:28 ruling places a player's request outside *signal*, as the controlled input, after gds-core's split. In gds-core's own text the split runs inside the outside inputs: every boundary input is an outside signal z, and z divides into controlled inputs, which feed the decision map, and disturbances, which bypass it (B13, B14). In gds-core's words, byoo's controlled input is a user command, which gds-core counts among the controlled inputs and so among the outside signals. byoo's *signal* falls partly with the disturbances, where it enters the state and decisions see it only through the next state, and partly with the controlled inputs, since gds-core keeps a sensor's reading fed to a controller out of the disturbances (B14). The 08:28 record's split of controlled inputs *from* outside signals is therefore not gds-core's partition, which places controlled inputs *inside* them. cadCAD's `signal` is wider again: any named value a function gives, a player's choice included (B6).

**Not borne on by these sources:** 6.4 (the covered fields of a byte form), 6.9 (how long a spent identity is kept), 6.11 (a deadline for an oracle's call) and 6.13 (the word *envelope*).

## 5. For the design loop

- Take the snapshot rule: every update in a batch reads the state as the batch began, and its writes are seen only by later batches, so the order inside a batch needs no rule (B6).
- If the design combines concurrent verdicts or values, B7's merge by name with a declared reduction is the nearest worked form; whatever 6.2 chooses, any default is stated as the slot's, not the base's (B7; R-3).
- Take gds-core's disturbance routing as the pattern for observations clearing before moves, noting that it is narrower there: only inputs tagged as disturbances bypass the decision map and reach decisions through the next state, while a sensor's reading fed to a controller, or a user's command, feeds it (B14, B16).
- Keep apart what the player saw (its listings up to the index, the MAID's information edges) and what the checks read when the move resolves; the stale test covers the gap (B2, B3; spec sections 4.9 and 5.2).
- Avoid reading cadCAD as a picture of intake: one synchronous loop with no pool, no identity and no retry informs the order within a resolution, not how requests arrive (B6, B8).

## Sources statement

No private source was read; every source above is public and was opened by web fetch on the date given. The GDS paper itself (B5) could not be opened, and its definitions are taken from gds-core's public documentation. No reference clone was read for this file.
