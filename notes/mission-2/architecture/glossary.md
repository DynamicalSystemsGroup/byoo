# The canonical glossary

| | |
|---|---|
| **Status** | WP14b, deliverable D-4 (`work-packages/WP14b-scope-of-work.md`, amended 26 Dec 09:40) |
| **Purpose** | One vocabulary for byoo, in the language of control theory, cooperative control and potential games, with a crosswalk naming each concept as the other sources do |
| **Sources crosswalked** | byoo's records (`terms.md` and the architecture records), `gds-core` (the reference clone at `1285009`, cited by file), multi-agent influence diagrams (Koller and Milch, 2003), and `math-spec.md`'s symbols |
| **Relation to other glossaries** | `terms.md` remains the record of Mission 2's terms and of their sources. `glossary.yaml` remains the first mission's. Where this glossary's canonical term differs from `terms.md`, the crosswalk shows both, and new text uses the canonical term |

**How to read the tables.** The canonical term comes first. "Records" is byoo's own name. "GDS" is `gds-core`'s. "MAID" is the influence-diagram name. A dash means the source has no counterpart. Symbols are `math-spec.md`'s.

## 1. The system and its state

| Canonical term | Meaning | Symbol | Records | GDS | MAID |
|---|---|---|---|---|---|
| Plant | What is controlled: the authoritative systems byoo does not own, and the cases moving through the process | | the domain and the cases | the system | — |
| State | The current value of everything the step map acts on: the domain facts and each case's position | $x = (\xi, \sigma)$ | domain state and case position | state $x$ (`glossary.md`) | the chance nodes of a slice |
| State space | The set of states | $X = X_D \times \Sigma_\varnothing^{\,C}$ | "the state space" names the kinds of fact only (`terms.md`; `math-spec.md` Δ-5) | state space $X$ | — |
| Domain state | The values of the kinds of fact | $\xi \in X_D$ | domain ontology's kinds of fact | Entity variables, typed by TypeDef | chance nodes $\xi_k$ |
| Discrete mode | A case's position in its lifecycle: stage, AICC step and status, as in a hybrid system | $\sigma_c = (s, q, \vartheta)$ | case position; stage; step | state variables of a case entity | chance node $\sigma_c$ |
| Subsystem | One case; cases share only the domain state | $c \in C$ | case | — | the case plate |
| Derived variable | A state variable computed from others by its authority, never written | $K^{\mathrm{der}}$ | derived kind (C-P1.8) | — | deterministic node |
| Trajectory | The sequence of states | $(x_n)_{n \ge 0}$ | not held (F-B28) | trajectory | the unrolled slices |

## 2. Dynamics

| Canonical term | Meaning | Symbol | Records | GDS | MAID |
|---|---|---|---|---|---|
| Laws of motion; state transition map | How the state changes when an action lands | $f$; $\tau_a$; $\delta_{a,p}$ | the process ontology (with the domain's declared writes) | state update map $f$; Mechanism | arcs into slice $n+1$ |
| Step | One application of the step map, one proposal processed | index $n$ | one action's pass through the checks | one evaluation of $h = f \circ g$ | one slice |
| Control input; action | What an agent proposes | $u \in \mathcal U$ | proposal; action | input; decision $d$ | decision node $u_n^\alpha$ |
| Admissible action set; input constraint | The actions permitted in a state | $U_\alpha(x) = U_R \cap U_P$ | the admissible set; the role and state checks | $U_x$; `AdmissibleInputConstraint` | the listing's rows |
| Constraint | A condition an action must meet to be admissible | $\mathrm{guard}(a)$, $\varphi$ | guard (MUST and MUST NOT) | admissibility constraint | — |
| Soft constraint | A condition that warns but never blocks | $\mathrm{Warn}$ | guard (SHOULD and SHOULD NOT) | — | — |
| Constraint relaxation | An action outside a constraint, permitted at a declared place with a reason | $(a, p, c, \varpi, \text{why})$ | deviation (C-P2.7) | — | — |
| Decision | The base's verdict on one proposal | $d_n \in \mathcal D$ | permit or refusal | decision (`terms.md` maps it to no counterpart: `math-spec.md` Δ-9) | deterministic node $d_n$ |
| Disturbance | An input the controller does not choose, entering the update only | $w$, $o$ | outside change (F-B23); an adapter's answer | disturbance (`disturbance-formalization.md`) | chance nodes $w_n$, $o_n$ |
| Reachable set | The state variables a role can change, through the process | $\mathrm{Reach}$, $\mathrm{Reach}^{*}$ | indirect reach (`coupling-analysis.md` 2.1) | — | — |

## 3. Observation and information

| Canonical term | Meaning | Symbol | Records | GDS | MAID |
|---|---|---|---|---|---|
| Measurement; observation | A read of the state, each value with its token, source and time | $\hat\xi$ | a read through a domain adapter | exogenous signal | — |
| Staleness | An observation no longer matching the state, because the state moved after the read | $\mathrm{tok}$ | stale (C-B5.14) | — | — |
| Information set | What an agent knows when it chooses | $\Lambda_n^\alpha$ | the listing (C-B5.3) | — | the parents of a decision node |
| Imperfect information | Agents choose on observations that may be out of date, without seeing one another's choices | | `math-spec.md` 4.6 | — | information arcs from the listing only |
| Prediction | The expected effect of an action on the losses | $\Delta(\hat\xi, u)$ | estimate | — | deterministic node $\Delta_n$ |
| Realised outcome | What happened after the action, observed later | $L(\hat\xi_{n'}) - L(\hat\xi_n)$ | — (seen only through a later computation or the log) | — | — |
| Output map | What a step emits apart from the state | $\mathrm{Ev}$, $T$, $\mathrm{Log}$ | logging policy | ControlAction, $y = C(x, d)$ | deterministic node $Z_{n+1}$ |
| Event-triggered recording | Recording only when a declared event occurs | $T$ | trigger; logging policy | — | — |
| Record | The append-only output of every step, never read back by a check | $Z$ | log; store; partition | — (not state) | — |

## 4. Objectives

| Canonical term | Meaning | Symbol | Records | GDS | MAID |
|---|---|---|---|---|---|
| Cost; loss | A non-negative measure of distance from the goal | $L_i \ge 0$ | loss; metric vector | `StateMetric` | deterministic node $L_n$ |
| Performance specification | The band around zero within which a loss is good enough | $\varepsilon$ | tolerance | — | — |
| Descent condition | The requirement that an action not increase the objective, by its prediction | $\mathrm{rule}(a)$ | improvement rule (elementwise, directional, inform only) | — | — |
| Potential function | A scalar every admitted action is predicted not to increase | $\Phi = \nu^{\top} L$ | the directional rule's weighting | — | — |
| Expected reduction | The loss reduction the landed actions' predictions add up to | $E_N$ | the sum of logged estimates | — | — |
| Measured change | The change in the losses computed on observations at two times | $L(\hat\xi_N) - L(\hat\xi_0)$ | — (an analysis's read; `math-spec.md` Δ-12) | — | — |
| Residual | Measured change less predicted change: outside change, unpredicted actions, declared outcomes, prediction error | $\mathrm{Res}_N$ | — | — | — |
| Utility | A player's payoff | — | none declared (`math-spec.md` Δ-8) | — | utility node, added by an analysis |

## 5. Agents, roles and identity

| Canonical term | Meaning | Symbol | Records | GDS | MAID |
|---|---|---|---|---|---|
| Agent; player | Whoever proposes actions: a person or a program | $\alpha \in \mathcal A$ | actor | BoundaryAction, or a Policy (`math-spec.md` 5.4) | owner of a decision node |
| Population; player type | Agents with the same roles, interchangeable to the base | role set | — | — | the actor plate |
| Role | A named set of permissions | $r \in R$ | role (C-P5) | — | — |
| Permission assignment | Which roles may take which actions | $\Gamma$ | grants; role–process coupling (C-K1) | — | — |
| Role-based access control | Agents hold roles and roles hold permissions; no check reads who the agent is | $U_R(\alpha)$ | the role check | — | — |
| Identity; credential | A boundary signal: a token with the request, resolved once to roles; it sets no permission except through roles, and is carried to every logged event as attribution | $\rho(\alpha) = \mu(\text{claims})$ | credential; authority (C-B4); attribution (F-B32, F-B34) | — | the chance node $\rho$ |
| Attribution; audit trail | The record of which specific actor did what, kept apart from permission | | logged events attributed by case, time and actor (F-B32; mission R-8) | — | — |
| Feedback policy; decision rule | How an agent maps what it knows to an action | | the operator's choice (outside the base) | Policy | a decision rule |

## 6. Structure

| Canonical term | Meaning | Symbol | Records | GDS | MAID |
|---|---|---|---|---|---|
| Component | One of the five declarations a class supplies | | part | a block family | — |
| Interconnection | A declared relation letting one component's map read another's | | coupling (C-K1 to C-K6) | wiring | arcs between parts' nodes |
| Interconnection matrix | Which pairs of components may be interconnected | $M$ | the dependency matrix (`coupling-analysis.md` 2.1) | — | — |
| Cross term | The dependence an interconnection adds to a map | | what a coupling lets a part read | — | — |
| Interface | Where the controller meets the plant, reading or writing it | | adapter (domain); oracle (losses); authority (identity); store (record) | BoundaryAction; Mechanism | chance nodes |
| Type | The set a policy's output lies in | $\mathbb B_?$, $\mathbb R_{\ge 0}$ | the base's declaration forms | TypeDef | — |
| Well-formedness; type checking | The check that every wiring resolves and has its slot's type | | assembly (couplings.md M-1 to M-4; C-P and C-K refusals) | building and verifying a GDSSpec | — |
| Block; computation slot | A place in the reference architecture that a computation fills, by the base, the class or the instance | ranks 0 to 7 | a check or step of the order of checks | block | a node |
| Wire; data-flow slot | A typed place for data to flow from one block to another | W1 to W15 (`math-spec.md` 5.3) | — | wiring; port | an arc |
| Computation DAG | One step as an acyclic graph of computations | ranks 0 to 7 | the order of checks (`coupling-analysis.md` 4) | composed blocks; G-006 | one slice |

## 7. Levels

| Canonical term | Meaning | Records | GDS | MAID |
|---|---|---|---|---|
| Reference architecture | The canonical form: the types, the order of checks, the step map and the wirings that may exist | byoo, the base | the GDS framework | — |
| Cooperative game | Players with admissible actions, shared dynamics and one shared objective | a concrete class (with an instance's actors) | a GDSSpec with agents as Policies | a multi-agent influence diagram |
| Instance of the game | One running game, with actual players and plant | deployed instance | — | — |
