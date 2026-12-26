# Figures for the M5 review

Seven figures of Mission 2's architecture, each matched to the records it depicts. They add nothing to the records: every box, edge and label is taken from the files named under each figure, and where a figure and a record differ, the record governs. Ids are the records' own (LB, CA, C-, F-, rec n).

The figures are in `figures/`; `review-package.md` holds the decisions they support.

## Figure 1. Every contract sits on one boundary of the core

![Figure 1. Every contract sits on one boundary of the core](figures/f1-contract-map.svg)

The base is the only code in the core. A class is data declared to it (C-P1 to C-P5); the outside is reached only through four drop-in bindings (C-B1 to C-B4); every surface comes in through one action contract over the five operations (C-B5). The six couplings (C-K1 to C-K6) are declared with the class and enter the base the same way, at assembly (figure 2).

**What to look for.**

- Does any arrow cross into the core except at these sixteen places?
- Does each outside binding meet exactly one interface block (LB12, LB9, LB10, LB11), and nothing in the class call an adapter?

**In the text.**

- [`logical.md`](logical.md): 1.1 the levels; 1.2 the blocks LB1 to LB13 and OB1 to OB6; 1.4 the shape
- [`contracts/README.md`](contracts/README.md): 1 the sixteen ids
- [`contracts/surface.md`](contracts/surface.md): C-B5.1 the five operations and no other

## Figure 2. Six pairs of parts meet, four never do

![Figure 2. Six pairs of parts meet, four never do](figures/f2-coupling-graph.svg)

The class-level matrix drawn as a graph. Each solid edge is one coupling contract; each dotted edge is a pair that no coupling may join, which assembly refuses. The process ontology is the hub and binds nothing outside. The role policy reaches the domain only through it: a role's grants (C-K1), and each granted action's declared writes within the write scopes of the stages and steps that afford it (C-K2), bound what the role can change in the domain, with no coupling of their own. The base's own events reach the logging policy without a coupling.

**What to look for.**

- Is every dependency you expect between two parts on a solid edge? A needed one on a dotted edge would be a seventh coupling, which the analysis rules out.
- Is each part reached from outside by at most one binding?

**In the text.**

- [`coupling-analysis.md`](coupling-analysis.md): 2.1 the matrix and indirect reach; 2.2 why each non-meeting pair does not meet; 2.3 the two strains; 2.4 base events
- [`contracts/couplings.md`](contracts/couplings.md): C-K1 to C-K6; 2 the matrix and its four checks
- [`contracts/parts.md`](contracts/parts.md): C-P1 to C-P5

## Figure 3. An action passes six steps, and the log step is last on every path

![Figure 3. An action passes six steps, and the log step is last on every path](figures/f3-action-path.svg)

Identify first; then the role check and the state check run independently; the estimate is the state check's second stage and need not wait on the role check (whether it may be gated on it is phase 3's); decide is their conjunction; landing re-tests for staleness; the log step is last whether the action landed or was refused, and logs what the policy names.

**What to look for.**

- Can any refusal, from intake on, skip the log step? Can anything land without both checks permitting?
- Is it right that a failed identification ends the action before either check reads anything?

**In the text.**

- [`coupling-analysis.md`](coupling-analysis.md): 4 the order of checks (steps 1 to 6); 1.5 CA-24 to CA-30
- [`contracts/surface.md`](contracts/surface.md): point 14: gating the estimate on the role check is phase 3's
- [`contracts/surface.md`](contracts/surface.md): C-B5.2, C-B5.6 to C-B5.18: identification, intake, the checks, the estimate, deciding, landing, logging
- [`contracts/bindings.md`](contracts/bindings.md): C-B1 the stale test and declared outcomes; C-B4 identification

## Figure 4. The two checks share no input, so they commute

![Figure 4. The two checks share no input, so they commute](figures/f4-check-inputs.svg)

What each check reads. The role check reads roles, the action's name and the grants; the state check reads position, affordance, observed state, write scope and parameters; the estimate reads the proposed action, the oracles' inputs, the metric vector and the rule. The actor and credential reach only identification.

**What to look for.**

- Is any line missing, for example something the role check would need from the case? That would be a permission that depends on state, which the mission rules out (R-16).
- Does the state check never read who is acting?

**In the text.**

- [`coupling-analysis.md`](coupling-analysis.md): 4 the independence table and "Do they commute?"
- [`contracts/parts.md`](contracts/parts.md): C-P2.6 and C-P5.4 the two checks' independence
- [`functional.md`](functional.md): F-B12, F-B13, F-B14

## Figure 5. A case is a position: a stage, and inside it a loop step with its status

![Figure 5. A case is a position: a stage, and inside it a loop step with its status](figures/f5-case-position.svg)

Lifecycles and AICC loops are the two blocks. A stage may hold an AICC loop (ask, ingest, conform, confirm); actions are guarded by strengths, and a loop step moves only by a guarded move; the confirm step is held by a role. A start action declared at the entry stage creates the case.

**What to look for.**

- Can every procedure you have in mind be written as stages with loops inside them, with no third block?
- Is a start action at the entry stage enough to begin a case, with no separate operation?

**In the text.**

- [`logical.md`](logical.md): LB4, LB5, LB6, LB7; LR-5
- [`contracts/parts.md`](contracts/parts.md): C-P2.1 to C-P2.3 and C-P2.10 the start action
- [`fit-check.md`](fit-check.md): point 12 nested lifecycles; R7 and R8

## Figure 6. The log records exactly what the policy names, in an envelope the core builds

![Figure 6. The log records exactly what the policy names, in an envelope the core builds](figures/f6-log.svg)

Process and domain events reach the logging policy through their couplings; the base's own events are named directly. The policy picks what is logged, and a declared deviation is always logged. The core builds each event and its content hash; the store links each partition's events by hash, one writer per partition, and never updates or deletes an event except by retaining whole partitions.

**What to look for.**

- Is the envelope enough to answer who did what, in which role, under which versions?
- Rec 5 is a close call: the chain could be dropped or deferred. Item (c) says a chain cannot be added to a log's past.

**In the text.**

- [`contracts/bindings.md`](contracts/bindings.md): C-B3 the envelope fields and C-B3.8 the chain
- [`contracts/parts.md`](contracts/parts.md): C-P4.1 exactly what the policy names, and the deviation exception
- [`review-package.md`](review-package.md): 4.3 the log store cut; 4.8 rec 5; 6 the F-B31 against F-B34 finding

## Figure 7. What re-opens if you change a recommendation at M5

![Figure 7. What re-opens if you change a recommendation at M5](figures/f7-rec-impact.svg)

Each of WP13's seven recommendations against the sixteen contracts that rest on it. A change to a recommendation re-opens the contracts in its row, which are revised and reviewed again before the review closes. Rec 5 (the logging form) is the close call.

**What to look for.**

- Rec 1 (two blocks) reaches seven contracts: changing it is the widest revision.
- Rec 6 (the MCP surface) re-opens the fewest contracts: only C-B5.

**In the text.**

- [`review-package.md`](review-package.md): 5 the change table; 4.4 to 4.10 recs 1 to 7
- [`README.md`](README.md): the recommendations table
