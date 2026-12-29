# The canonical glossary

| | |
|---|---|
| **Status** | WP14b, deliverable D-4 (`work-packages/WP14b-scope-of-work.md`, amended 26 Dec 09:40) |
| **Purpose** | One vocabulary for byoo, in the language of control theory, cooperative control and potential games, with a crosswalk naming each concept as the other sources do |
| **Sources crosswalked** | byoo's records (`terms.md` and the architecture records), `gds-core` (the reference clone at `1285009`, cited by file), multi-agent influence diagrams (Koller and Milch, 2003), and `math-spec.md`'s symbols |
| **Relation to other glossaries** | `terms.md` remains the record of Mission 2's terms and of their sources. `glossary.yaml` remains the first mission's. Where this glossary's canonical term differs from `terms.md`, the crosswalk shows both, and new text uses the canonical term |

**How to read the tables.** The canonical term comes first. "Records" is byoo's own name, from `terms.md` where it has one. "GDS" is `gds-core`'s. "MAID" is the influence-diagram name. A dash means the source has no counterpart. Symbols are `math-spec.md`'s. Where `math-spec.md` section 5.4's two readings of the agents differ (agents outside the base as BoundaryActions, or inside the game as Policies), the row says which.

## 1. What byoo is

| Canonical term | Meaning | Records | GDS | MAID |
|---|---|---|---|---|
| Machine-mediated standard operating procedure | The layman's view: a procedure carried out by people or programs through an MCP server that checks each step | an executable SOP; a deployment | — | — |
| Common operating picture | A shared view of where every case stands, once reporting pipelines are attached to the record | — (reporting is outside the base) | — | — |
| Cooperative control problem | The engineer's view: agents with one shared objective acting on shared dynamics under constraints | a concrete game | a GDSSpec with agents as Policies | — |
| Potential game | A game in which one scalar function tracks every player's gain; with one shared cost, any declared weighting of the metrics is one | a game's metric vector under a declared weighting | — | — |
| Heterogeneous agent types | Players differing in what they may do, here by role | role sets | — | the actor plate, grouped by role set |
| Discrete event system | A system whose state changes at events, here the moves processed, not at clock ticks | the resolution index $n$ | — | the slices |
| World model, not the world | The state byoo observes is a model of the systems of record it does not own; those systems of record hold the world | F-B23, F-B28: read, never rebuilt; outside change noticed, never overwritten | — | — |

## 2. Levels

| Canonical term | Meaning | Records | GDS | MAID |
|---|---|---|---|---|
| Functional architecture | What byoo must do and refuse, as mathematics, block diagrams and influence diagrams | `functional.md`; `math-spec.md` | a GDSSpec and its canonical form | the diagram of a game |
| Logical architecture | The modules and the typed wires between them: any implementation works if it meets its data standard and every wire's types match | `logical.md`; the contracts | blocks and wiring | — |
| Physical architecture | The package: abstract base classes, and worked examples showing a user can bring their own ontology | Mission 2's package; the catalogue examples | — | — |
| Reference architecture | The canonical form: the types, the order of checks, the resolution map and the wirings that may exist | byoo, the base | the GDS framework | — |
| Game | Players with admissible actions, shared dynamics and one shared objective | a concrete game, with a deployment's actors | a GDSSpec with agents as Policies (reading 2) | a multi-agent influence diagram |
| Deployment of the game | One running game, with actual players and the world | deployment | — | — |

## 3. The world, the world model and the state

| Canonical term | Meaning | Symbol | Records | GDS | MAID |
|---|---|---|---|---|---|
| World | The full state, out in the world; byoo never holds it | — | the authoritative systems of record and what they record | — | — |
| World model; model | The game's representation of the world's state | $X_D$ | world model | state space (in part; Δ-5) | — |
| Observer; state estimator | What forms a belief about the world's state from readings, on which the game conditions its moves | $\hat\xi$ | the reads through domain adapters (C-B1) | — | — |
| Belief | The observer's estimate of the state, possibly stale or wrong | $\hat\xi$ | observed state | — | — |
| Domain dynamics | The changes the world admits, by byoo's writes or outside it | $\Upsilon_D$ | declared writes and domain event kinds (C-P1.3, C-P1.5); outside change undeclared (Δ-18) | — | arcs into $\xi_{n+1}$ |
| World; plant | What the game acts on and reads: the authoritative systems of record that byoo does not own, and the cases moving through the process | | the domain and the cases | the system | — |
| State | The current value of everything the resolution map acts on: the domain facts and each case's position | $x = (\xi, \sigma)$ | domain state and case position | state $x$ (`glossary.md`) | the chance nodes of a slice |
| State space | The set of states | $X = X_D \times \Sigma_\varnothing^{\,C}$ | "the state space" names the kinds of fact only (`terms.md`; `math-spec.md` Δ-5) | state space $X$ | — |
| Domain state | The values of the kinds of fact | $\xi \in X_D$ | world model's kinds of fact | Entity variables, typed by TypeDef | chance nodes $\xi_k$ |
| Discrete mode | A case's position in its lifecycle: stage, AICC step and status, as in a hybrid system | $\sigma_c = (s, q, \vartheta)$ | case position; stage; step | state variables of a case entity | chance node $\sigma_c$ |
| Subsystem | One case; cases share only the domain state | $c \in C$ | case | — | the case plate |
| Derived variable | A state variable computed from others by its authority, never written | $K^{\mathrm{der}}$ | derived kind (C-P1.8) | — | deterministic node |
| Trajectory | The sequence of states | $(x_n)_{n \ge 0}$ | not held (F-B28) | trajectory | the unrolled slices |

## 4. Dynamics

| Canonical term | Meaning | Symbol | Records | GDS | MAID |
|---|---|---|---|---|---|
| State update map | How the state changes when a decision is applied | $f$; $\tau_a$; $\delta_{a,p}$ | the rules' moves, with the domain's declared writes | state update map $f$; Mechanism | arcs into slice $n+1$ |
| Resolution map; step map | One full resolution: policy then update | $h = f \circ g$ | one action's pass through the checks | state transition map $h$ | one slice |
| Laws of motion | The chief engineer's name for the rules' role: which moves exist and where they lead | $\tau_a$, $\mathrm{Aff}_P$ | rules | — | — |
| Move; control input, action | What an agent proposes | $u \in \mathcal U$ | move; action | input; decision $d$ (reading 2) | decision node $u_n^\alpha$ |
| Admissible and permissible moves; input constraint | The moves that the state of play admits and the actor's role allows | $U_\alpha(x) = U_R \cap U_P$ | the role check and the state check together; `terms.md`'s "admissibility" is the process factor $U_P$ alone | $U_x$; `AdmissibleInputConstraint` (`math-spec.md` Δ-10) | — |
| Affordance | Whether the process, and each system of record written, offers an action at a position | $\mathrm{Aff}_P$, $\mathrm{Aff}_S$ | affordance (C-P2.8; C-B5.12) | — | — |
| World-admissible actions | What can be done at all: actions whose writes the world admits | $U^{\circ}(\xi)$ | the affordance of the systems of record (C-B5.12); declared writes | — | — |
| Rules restriction | What the SOP's rules allow within what the world admits, by enforceable rule functions | $U_\alpha$, within $U^{\circ}$ on a correct belief | the role check and the state check | `AdmissibleInputConstraint` | — |
| Constraint | A condition an action must meet to be admissible | $\mathrm{guard}(a)$, $\varphi$ | guard (MUST and MUST NOT) | admissibility constraint | — |
| Soft constraint | A condition that warns but never blocks | $\mathrm{Warn}$ | guard (SHOULD and SHOULD NOT) | — | — |
| Constraint relaxation | An action outside a constraint, allowed at a declared place with a reason | $(a, p, c, \varpi, \text{why})$ | deviation (C-P2.7) | — | — |
| Decision | The base's verdict on one move | $d_n \in \mathcal D$ | a permissible decision or a refusal | decision $d$ (reading 1; `terms.md` maps it to no counterpart: `math-spec.md` Δ-9) | deterministic node $d_n$ |
| Disturbance | An input the controller does not choose, entering the update only | $w$, $\omega$ | outside change (F-B23); the disposition of the answering systems of record | disturbance (`disturbance-formalization.md`; `terms.md` maps it to outside change only: Δ-17) | chance nodes $w_n$, $\omega_n$ |
| Write reach | The kinds of fact a role can write, or change, through the process; a set of kinds, not of states, so not a reachable set in the control sense, nor `gds-core`'s reachability | $\mathrm{Reach}$, $\mathrm{Reach}^{*}$ | indirect reach (`coupling-analysis.md` 2.1) | — (its reachability is of states) | — |

## 5. Observation and information

| Canonical term | Meaning | Symbol | Records | GDS | MAID |
|---|---|---|---|---|---|
| Reading; measurement, observation | A read of the state, each value with its token, source and time | $\hat\xi$ | a read through a domain adapter | an exogenous signal read inside $g$ (`terms.md` maps the exogenous signal to "an observation, or an outside change": Δ-17) | — |
| Staleness | An observation no longer matching the state, because the state moved after the read | $\mathrm{tok}$ | stale (C-B5.14) | — | — |
| Information set | What an agent knows when it chooses | $\Lambda_n^\alpha$ | the listing; `terms.md`'s "admissible set" (F-B21; LB13) | — | the parents of a decision node |
| Imperfect information | Agents choose on observations that may be out of date, without seeing one another's choices | | `math-spec.md` 4.6 | — | information arcs from a listing, of the same resolution or earlier |
| Prediction | The expected change in the metrics from an action | $\Delta(\hat\xi, u)$ | estimate | — | deterministic node $\Delta_n$ |
| Realised change | What happened after the action, observed later | $L(\hat\xi_{n'}) - L(\hat\xi_n)$ | — (seen only through a later computation or the record) | — | — |
| Output map | What a resolution emits apart from the state | $\mathrm{Ev}$, $T$, $\mathrm{Log}$ | the ledger slot | ControlAction (the output observable) | deterministic node $Z_{n+1}$ |
| Raw log; raw event log | Every event a resolution raises: byoo's record of its own behaviour, before any filter | $\mathcal E_n$ | — (gap G-13) | — | — |
| Event-triggered recording | Passing on only the events a declared trigger names, and every actuation | $T$ | trigger; ledger slot | — | — |
| Log; controller event log, audit trail | The persistent, append-only record of what byoo itself did and observed; not an industrial historian, which records the world's own history | $Z$ | log; store; partition; envelope (C-B3) | — (not state) | — |

## 6. Objectives

| Canonical term | Meaning | Symbol | Records | GDS | MAID |
|---|---|---|---|---|---|
| Metric; cost, loss | A non-negative measure of distance from the goal | $L_i \ge 0$ | metric; metric vector | `StateMetric` (`terms.md`); here computed inside a Policy (Δ-15) | deterministic node $L_n$ |
| Measure; cost evaluator | What computes a metric's raw value from observed inputs | $\ell_i$ | measure (C-B2), computed by the oracle | — | — |
| Performance specification | The band around zero within which a metric is good enough | $\varepsilon$ | acceptable range | — | — |
| Descent condition | The requirement that an action not increase the objective, by its prediction | $\mathrm{rule}(a)$ | improvement rule (elementwise, directional, inform only) | — | — |
| Potential function | A scalar that tracks every player's gain; with one shared cost, any declared weighting of the metrics | $J = \nu^{\top} L$ | the directional rule's weighting | — | — |
| Utility | A player's payoff | — | none declared (`math-spec.md` Δ-8) | — | utility node, added by an analysis |
| Expected reduction | The metric reduction the actuated actions' predictions add up to | $\mathrm{Exp}_{\bar n}$ | the sum of logged estimates | — | — |
| Measured change | The change in the metrics computed on full observations at two times | $L(\check\xi_{\bar n}) - L(\check\xi_0)$ | — (an analysis's read; Δ-12) | — | — |
| Residual | Measured change less predicted change: outside change, unpredicted actions, declared outcomes, inconsistency in the as-if read or the oracle | $\mathrm{Res}_{\bar n}$ | — | — | — |

## 7. Agents, roles and identity

| Canonical term | Meaning | Symbol | Records | GDS | MAID |
|---|---|---|---|---|---|
| Agent; player | Whoever proposes actions: a person or a program | $\alpha \in \mathcal A$ | actor; operator (`terms.md`) | BoundaryAction (reading 1), or a Policy (reading 2) | owner of a decision node |
| Population; player type | Agents with the same roles, interchangeable to the base | role set | — | — | the actor plate, grouped by role set |
| Role | A named set of permissions | $r \in R$ | role (C-P5) | — | — |
| Permission assignment | Which roles may take which actions | $\Gamma$ | grants; role–process coupling (C-K1) | — | — |
| Role-based access control | Agents hold roles and roles hold permissions; no check reads who the agent is | $U_R(\alpha)$ | the role check | — | — |
| Credential | What a request presents: a token sent with the message; never kept, and never in a refusal, event or log | | credential (C-B4.4) | — | — |
| Verified identity | The issuer and subject the authority returns for a credential: the actor, carried to every logged event as attribution | $\alpha$; $\rho(\alpha) = \bigcup_\gamma \mu(\gamma)$ | verified identity (C-B4.3); authority (C-B4) | — | the chance node $\rho$ |
| Attribution | The record of which specific actor did what, kept apart from permission | | logged events attributed by case, time and actor (F-B32; mission R-8) | — | — |
| Feedback policy; decision rule | How an agent maps what it knows to an action | | the player's choice (outside the base) | Policy (reading 2) | a decision rule |

## 8. Structure

| Canonical term | Meaning | Symbol | Records | GDS | MAID |
|---|---|---|---|---|---|
| Component | One of the five declarations a game supplies | | part | — | — |
| Interconnection | A declared relation letting one component's map read another's; it fills parameters of block slots, and carries no data itself | $\Gamma$, $K_\varphi$, $\mathrm{Sc}$, $\beta$, $\mathrm{rule}$, $N_P$, $N_D$ | coupling (C-K1 to C-K6) | block parameters | arcs between parts' nodes |
| Interconnection matrix | Which pairs of components may be interconnected | $M$ | the dependency matrix (`coupling-analysis.md` 2.1) | — | — |
| Cross term | The dependence an interconnection adds to a map | | what a coupling lets a part read | — | — |
| Interface | Where the controller meets the world or an outside machine or service | | adapter (domain); oracle (measures); authority (identity); store (record) | BoundaryAction; Mechanism | chance nodes |
| Block; computation slot | A place in the reference architecture that a computation fills, by the base, the game or the deployment | ranks 0 to 9 (`math-spec.md` 5.3) | a check or step of the order of checks. `terms.md`'s "block" means something else: a lifecycle or an AICC loop, or a logical block LB; it does not take `gds-core`'s block | block | a node |
| Wire; data-flow slot | A typed place for data to flow from one block to another | W1 to W20 (`math-spec.md` 5.3) | — | wiring; port | an arc |
| Type | The set the output of a Policy-role block lies in | $\mathbb B_?$, $\mathbb R_{\ge 0}$ | the base's declaration forms | TypeDef | — |
| Well-formedness; type checking | The check that every coupling's names resolve and every filled parameter has its slot's type | | assembly (couplings.md M-1 to M-4; C-P and C-K refusals) | building and verifying a GDSSpec | — |
| Computation DAG | One resolution as an acyclic graph of computations | ranks 0 to 9 | the order of checks (`coupling-analysis.md` 4) | composed blocks; G-006 | one slice |
