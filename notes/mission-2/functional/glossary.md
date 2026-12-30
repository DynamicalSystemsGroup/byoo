# The functional glossary

Generated from `glossary.yaml` by `spec/functional/glossary.py`; do not edit by hand. Each term is bound to
one symbol and one interpretation (WP14c, D-3). Tiers: abstract (fixed by the base), concrete (declared by
a game), bound (supplied by a rig, or a value that exists only at run time), n/a (outside the resolution and not held by byoo, such as the strategies, or analysis only).

## What byoo is, and the levels

| Term | Symbol | Type | Tier | Meaning | Also known as | Sources |
|---|---|---|---|---|---|---|
| machine-mediated standard operating procedure |  | concept | n/a | The layman's view of byoo. People and programs carry out a procedure through an MCP server that checks each step. | executable SOP; deployed instance (byoo records (terms.md)) | CON-1 |
| common operating picture |  | concept | n/a | A shared view of where every case stands, once reporting pipelines are attached to the record. |  | CON-1 |
| cooperative control problem |  | concept | n/a | The engineer's view of a game. Agents with one shared objective act on shared dynamics under constraints. | concrete class (byoo records (terms.md)) | CON-2 |
| potential game |  | concept | n/a | A game in which one scalar function tracks every player's gain. With one shared metric vector, any declared weighting of it is a potential. | identical-interest or team game (game theory) | CON-2, CON-17 |
| reference architecture |  | concept | abstract | The canonical form byoo encodes: the types, the order of checks, the resolution map and the wirings that may exist. A game is one way of filling it. | the base; abstract base class (byoo records (terms.md)); the GDS framework (gds-core (glossary.md)) | CON-3 |
| game |  | concept | concrete | The base with every concrete slot filled by a user's world model, rules and other components; it assembles only if they type-check. | class (byoo records (terms.md)); part def specialising the base (SysML v2) | CON-3, CON-4 |
| deployment |  | concept | bound | A running game bound to real systems of record, an authority, oracles and stores, with actual actors. One deployment is one running game. | deployed instance (byoo records (terms.md)); part usage (SysML v2) | CON-3 |
| binding |  | concept | bound | The deployment's binding of a game: how its slots are filled, its hookups bound, by `bind`; one binding, whatever fills them (see plugin and emulated world in the logical glossary). The binding of one slot is that slot's part of it. Not the measure input bindings, a map from input names to variables, and not the glossary's own binding of a term to a symbol. | Binding (executable specification (spec/functional)) | CON-3 |
| tier |  | one of abstract, concrete, bound, n/a | n/a | Who fixes a type or map. Abstract: the base, including its constructions over a game's declarations; concrete: a game, directly; bound: a deployment, and every run-time value. A variable has the tier of the set it ranges over; n/a is analysis only. Not a guard's strength (MUST, SHOULD), which the approved glossary says without the word. | definition against usage (SysML v2) | CON-27 |
| discrete event system |  | concept | abstract | A system whose state changes at events, here the actions the base processes, not at clock ticks. | the resolution index (WP14b (math-spec.md)); slices of the unrolled diagram (influence diagrams) | CON-24 |
| functional architecture |  | concept | n/a | What byoo must do and refuse, as mathematics, block diagrams and influence diagrams mapped to computation DAGs. | functional.md and math-spec.md (WP14b (math-spec.md)) | CON-26, CON-27 |
| logical architecture |  | concept | n/a | The components made modules, each working while it meets its data standard and every wire's types match. | logical.md and the contracts (byoo records (contracts)) | CON-28 |
| physical architecture |  | concept | n/a | The package as abstract base classes, with worked examples showing a user can bring their own ontology. |  | CON-29 |

## 1.1 The world, the world model and the observer

| Term | Symbol | Type | Tier | Meaning | Also known as | Sources |
|---|---|---|---|---|---|---|
| world |  | concept | n/a | Where the full state is, and what is controlled: the systems of record, which byoo does not own and never holds, and the cases moving through the process. | the authoritative systems (byoo records (contracts)); the true plant (control theory); plant (control theory); the domain and the cases (WP14b (math-spec.md)) | CON-5, CON-9 |
| world model |  | concept | concrete | The game's representation of the world's state. It is never mistaken for the world. | domain ontology (byoo records (terms.md)); plant model (control theory) | CON-6 |
| observer |  | concept | abstract | What forms the belief on which every decision conditions, by reading the systems of record that hold the world. | state estimator (control theory); reads through domain adapters (byoo records (contracts)) | CON-6, C-B1 |
| state variables | $K$ | finite set | concrete | The variables the world model declares: the kinds of record each case has. The records are the pairs (c, k), with C bound by the deployment. | kinds of fact (byoo records (terms.md)); Entity variables (gds-core (glossary.md)); attribute usages (SysML v2) | C-P1 |
| state variable | $k$ | $K$ | concrete | One state variable. | kind of fact (byoo records (terms.md)); chance node of a slice (influence diagrams) | C-P1 |
| value set | $X_k$ | set | concrete | The values state variable k may take. | TypeDef (gds-core (glossary.md)); attribute def (SysML v2) | C-P1 |
| domain state space | $X_D$ | $\prod_{c \in C,\, k \in K} X_k$ | abstract | The product of the value sets over the records (c, k): what the world model can represent. | the state space (byoo records (terms.md)); state space X (in part) (gds-core (glossary.md)); World (executable specification (spec/functional)) | C-P1, CON-6 |
| domain state | $\xi$ | $X_D$ | bound | The world's state in the world model's terms, as the systems of record hold it. | domain state (byoo records (terms.md)); plant state (control theory); state x (in part) (gds-core (glossary.md)) | CON-5, CON-6 |
| observation space | $\hat X_D$ | set | abstract | Partial assignments of values to state variables, each value with its record's token, source and time. | observed state (byoo records (contracts)); Observation (executable specification (spec/functional)) | C-B1.5 |
| observation | $\hat\xi$ | $\hat X_D$ | bound | What byoo reads of the domain state for a check. It may be stale or wrong. Not a metric assessment. | observation; read through a domain adapter (byoo records (contracts)); an exogenous signal read inside g (gds-core (glossary.md)); measurement of the plant (control theory) | C-B1.5, F-B22, CON-6 |
| record token | $\mathrm{tok}$ | opaque value per record | bound | A value that changes after any change to its record, by anyone; the stale test compares tokens. Read as carried in the world state with the record's value. | token (byoo records (contracts)) | C-B1.1 |
| derived variables | $K^{\mathrm{der}}$ | subset of $K$ | concrete | Variables computed from others by their authority, outside the base, and never written. | derived kinds (byoo records (contracts)); deterministic nodes (influence diagrams) | C-P1.8 |
| derivation inputs | $\mathrm{in}$ | $K^{\mathrm{der}} \to 2^K$ | concrete | The variables each derived variable is computed from. | a derived kind's inputs (byoo records (contracts)) | C-P1.8 |

## 1.2 The state space

| Term | Symbol | Type | Tier | Meaning | Also known as | Sources |
|---|---|---|---|---|---|---|
| state | $x$ | $X$ | bound | The current value of everything the resolution acts on: the domain state, the case positions and the measured metrics. | state x (gds-core (glossary.md)); domain state and case position (byoo records (terms.md)) | CON-6, CON-25 |
| state space | $X$ | $X_D \times \Sigma_\varnothing^{\,C} \times Y_\varnothing$ | abstract | The set of states, X = X_D × Σ_∅^C × Y_∅. The records use the name for the kinds of fact alone (Departure DEP-1). | state space X (gds-core (glossary.md)); the state space (kinds of fact only) (byoo records (terms.md)) | CON-6, 10:26 |
| measured-metric values | $Y$ | $\mathbb R_{\ge 0}^{m} \times \mathbb N$ | abstract | Metric values with the index at which they were actuated, Y = R≥0^m × N. | output space Y (gds-core (gds-framework)) | CON-16, 10:26 |
| measured-metric record | $Y_\varnothing$ | $Y \cup \{\varnothing\}$ | abstract | Y together with none, before the first assessment. With no metric part it holds only none. |  | 10:26 |
| measured metrics | $y$ | $Y_\varnothing$ | bound | The last assessment's values and the index at which it was actuated. Held by the deployment, written only by the assessment action. | measured output, sampled and held (control theory); ControlAction output (gds-core (gds-framework)) | CON-16, 10:26, 10:27 |
| assessment index | $\mathrm{idx}$ | $Y_\varnothing \to \mathbb N \cup \{\varnothing\}$ | abstract | The index at which the last assessment was actuated, or none. A guard reads it, and the values in y, only through a declared C-K4 condition read (W-20). In the executable specification it is carried as Measured, with the values where that read is declared. | Measured (executable specification (spec/functional)) | 10:26, 12:29, C-K2.4, C-K4.8 |
| belief space | $\hat X$ | $\hat X_D \times \Sigma_\varnothing^{\,C} \times Y_\varnothing$ | abstract | The beliefs, the observation space times the positions and the measured-metric record. |  | CON-6 |
| belief | $\hat x$ | $\hat X$ | bound | The observation with the positions and measured metrics, which byoo holds exactly. Every check conditions on it. | state estimate (control theory); observed state (WP14b (math-spec.md)) | CON-6, CON-8 |

## 1.3 The domain dynamics

| Term | Symbol | Type | Tier | Meaning | Also known as | Sources |
|---|---|---|---|---|---|---|
| domain dynamics | $\Upsilon_D$ | subset of $X_D \times X_D$ | concrete | The transitions the world model admits, by byoo or outside it: the world model's surrogate for the world's dynamics, as the metrics are for the objectives. The world may violate it, which shows as outside change beyond K^ext or as residual. All of X_D × X_D when undeclared. | admissible transition relation (control theory); declared writes and domain event kinds (in part) (byoo records (contracts)) | CON-7, CON-15, 10:05, 17:46 |
| exogenously driven variables | $K^{\mathrm{ext}}$ | subset of $K$ | concrete | The variables the world changes outside byoo. All of K when undeclared. | what can change outside byoo (10:05) (chief engineer's rulings) | CON-7, 10:05 |
| actuation channels | $\mathrm{DW}$ | finite set | concrete | The domain's declared writes, each with its variables, consistency scope and the outcome a refused confirm leaves. The only way byoo changes the domain. | declared writes (byoo records (contracts)); actuators (control theory) | C-P1.3, C-B1.6 |
| disturbance maps | $\mathcal W$ | set of maps $X_D \to X_D$ | abstract | The outside changes the world model assumes, each changing only exogenously driven variables, within the domain dynamics. The world's outside change is any map on X_D; a change outside this set shows in the observation and the residual. | outside change (byoo records (contracts)) | F-B23, 10:05 |
| disturbance | $w$ | map $X_D \to X_D$; the world model assumes it lies in $\mathcal W$ | bound | One outside change. It bypasses the policy and enters the update only; byoo notices it and never overwrites it. | outside change (byoo records (terms.md)); disturbance (gds-core (gds-framework)); chance node (influence diagrams) | F-B23, C-B1.3 |
| reported outside changes |  | finite set of reports, each a kind in $E_D$, a case and the change | abstract | The outside changes the adapters report with an observation. Raise events raises a domain event from each, in every game. | how an adapter reports a change (byoo records (contracts)); Reports (executable specification (spec/functional)) | C-B1.3, F-B23 |

## 1.4 The laws of motion

| Term | Symbol | Type | Tier | Meaning | Also known as | Sources |
|---|---|---|---|---|---|---|
| laws of motion |  | concept | concrete | What the rules do: which actions exist, where they are possible and where they lead. | process ontology (byoo records (terms.md)); plant automaton (discrete event systems); state def with transitions (SysML v2) | CON-9, C-P2 |
| stages | $S$ | finite set | concrete | The lifecycle's stages. They may be re-entered, and none need be final. | lifecycle stages (byoo records (terms.md)) | C-P2.1 |
| stage | $s$ | $S$ | concrete | One stage. | stage (byoo records (terms.md)) | C-P2.1 |
| entry stages | $S_0$ | subset of $S$ | concrete | The stages a new case may start in. |  | C-P2.10 |
| AICC steps of a stage | $Q$ | for each $s \in S$, an ordered cycle | concrete | Q(s) is the ask, ingest, conform and confirm steps of stage s, or empty. | AICC loop (byoo records (terms.md)) | C-P2.2 |
| step | $q$ | $Q(s)$, or none | concrete | One AICC step. | step (byoo records (terms.md)) | C-P2.2 |
| statuses | $\Theta$ | finite set | concrete | The step statuses a game declares, open by default; the base gives none a meaning, so closing a case is moving it to a status the game calls closed. Not gds-core's parameter space. | step status (byoo records (contracts)) | C-P2.3 |
| status | $\vartheta$ | $\Theta$ | concrete | One status. |  | C-P2.3 |
| discrete modes | $\Sigma$ | set of $(s, q, \vartheta)$ | abstract | Case positions (s, q, ϑ), a stage, a step of it or none, and a status. | case positions (byoo records (terms.md)); discrete modes of a hybrid system (control theory); states of a state def (SysML v2) | C-P2.3 |
| discrete modes or none | $\Sigma_\varnothing$ | $\Sigma \cup \{\varnothing\}$ | abstract | A position, or none for no case yet. |  | C-P2.10 |
| discrete mode | $\zeta$ | $\Sigma_\varnothing$ | abstract | A position, as a variable in formulas. |  | C-P2.3 |
| stages or none | $S_\varnothing$ | $S \cup \{\varnothing\}$ | abstract | The stages with none, read for a start action and for the assessment. |  | 10:21 |
| stage of a position | $\mathrm{stg}$ | $\Sigma_\varnothing \to S_\varnothing$ | abstract | A position's stage, or none for no case. |  | 10:21 |
| case positions | $\sigma$ | $C \to \Sigma_\varnothing$ | bound | Every case's position; σ_c is case c's. Held by the deployment and moved only by actuations. | case position (byoo records (terms.md)); chance node on the case plate (influence diagrams); Positions (executable specification (spec/functional)) | C-P2.3, C-B5.16 |
| subsystems | $C$ | countable set | bound | The case ids the deployment holds. How an id enters is the deployment's; a held case not yet started has position none, and a draft naming an id outside C is refused as case not held. | cases (byoo records (terms.md)); the case plate (influence diagrams) | LB7 |
| subsystem | $c$ | $C$ | bound | One case: a run-time value, so bound, like the case ids it is drawn from. | case (byoo records (terms.md)) | LB7 |
| actions | $A$ | finite set | concrete | The action names the process declares. | actions (byoo records (terms.md)); action defs (SysML v2); events (the alphabet) (discrete event systems) | C-P2 |
| action | $a$ | $A$ | concrete | One action of the process. The assessment is not one. | action (byoo records (terms.md)) | C-P2 |
| parameter space of an action | $P_a$ | set | concrete | The parameters action a takes. | an action's parameters (byoo records (contracts)) | C-B5.6 |
| parameters | $p$ | $P_a$ | concrete | One choice of parameters. |  | C-B5.6 |
| process affordance | $\mathrm{Aff}_P$ | $\Sigma_\varnothing \to 2^A$ | concrete | The actions the process affords at a position; at none, the start actions of the entry stages. | affordance (byoo records (contracts)); enabled events (discrete event systems) | C-P2.8, C-P2.10 |
| transition map | $\tau_a$ | $\Sigma_\varnothing \times P_a \to \Sigma$ | concrete | Where action a moves a case. | a lifecycle move (byoo records (contracts)); transition usage (SysML v2) | C-P2.10, LB4 |
| named conditions | $\mathcal C$ | finite set | concrete | The conditions guards name. Each reads the observation on its variables and the positions, and the assessment index and the measured metric values only under a declared C-K4 condition read (Departure DEP-6; ruling of 12:29). | named conditions (byoo records (terms.md)); constraint defs (SysML v2) | C-P2.5, C-K2.3, 12:29 |
| constraint predicate | $\varphi$ | $\hat X \times C \to \mathbb B_?$ | concrete | One named condition's value on the belief formed before the resolution, read at the move's case: that case's position and records, and other cases' where declared (Departure DEP-6). It never reads the move's parameters. | named condition (byoo records (terms.md)); admissibility constraint (gds-core (gds-framework)) | C-P2.5, C-K2.3, C-K2.8 |
| constraint list | $\mathrm{guard}$ | map from $A$ to lists of strength and condition | concrete | An action's guards. MUST and MUST NOT are hard constraints; SHOULD and SHOULD NOT soft; MAY and MAY NOT guidance. | guard (byoo records (terms.md)); transition guard (SysML v2) | C-P2.5, LB6 |
| relaxation places | $\mathrm{Pl}$ | finite set | concrete | Where a constraint relaxation is declared; Pl_σc is those declared at position σ_c. | deviation places (byoo records (contracts)) | C-P2.7 |
| relaxation place | $\varpi$ | $\mathrm{Pl}$ | concrete | One place. |  | C-P2.7 |
| relaxed constraints | $\mathrm{cov}$ | map from $\mathrm{Pl}$ to sets of guards | concrete | The guards a relaxation at a place departs from (gap G-4). | what a deviation departs from (byoo records (contracts)) | C-P2.7 |
| control inputs | $\mathcal U$ | set | abstract | Moves, an ordinary (a, p, c), a relaxation (a, p, c, ϖ, why), or the assessment. | proposals; constraint relaxation as deviation (byoo records (terms.md)); exogenous signal z (gds-core (glossary.md)); Move (executable specification (spec/functional)) | C-B5.6, C-B5.13 |
| control input | $u$ | $\mathcal U$ | abstract | What an agent proposes. | proposal; action (byoo records (terms.md)); decision node (influence diagrams); BoundaryAction output (gds-core (gds-framework)) | C-B5.6 |
| grant name | $\iota$ | $\mathcal U \to A \cup \mathrm{Pl} \cup \{a_y\}$ | abstract | The name the role check reads, the action's, the place's for a relaxation, or the assessment's. |  | C-B5.8 |
| assessment action | $a_y$ | $\mathcal U$, not in $A$ | abstract | The base's action that measures the metrics of the current state and writes them to y. Exists when the metric part is not null; names no case. | losses computed on demand, as an action (OD4, 10:26) (chief engineer's rulings); assessment (chief engineer's rulings); measurement (chief engineer's rulings); output sampling (control theory) | CON-16, 10:26, 10:27 |
| rationale | $\mathrm{why}$ | text | abstract | The reason a relaxation gives for departing from its guards. | a deviation's rationale (byoo records (contracts)) | C-P2.7, C-B5.13 |
| actuated change | $\delta_{a,p}$ | $X_D \to X_D$ | bound | The change that action a's writes make when they are actuated, applied by the system of record; changes only Wr(a, p). The world model assumes it lies in the domain dynamics; a write outside them is a world model violation that shows as residual. | a declared write landed (byoo records (contracts)); Mechanism (gds-core (glossary.md)) | F-B17, C-K2.5 |
| move results | $O$ | finite set | abstract | An adapter's result for a write: actuated, a declared outcome, stale, cannot be determined, or no write. The assessment's result is actuated, with nothing written. | adapter outcomes (byoo records (contracts)); MoveResult (executable specification (spec/functional)) | C-B1.2, C-B1.7, C-B1.10 |
| move result | $o$ | $O$ | bound | The result one resolution's writes receive; none when the decision is a refusal. |  | C-B1.7 |
| move result map | $\mathrm{ans}$ | map to $O$ | bound | The response of the systems of record, o = ans(d, w, ξ, ω). |  | C-B1.7 |
| dispositions of the systems of record | $\Omega$ | set | bound | The dispositions of the systems of record, which no part of byoo chooses or sees. | disturbance (second component) (gds-core (gds-framework)) | C-B1.7 |
| disposition of a system of record | $\omega$ | $\Omega$ | bound | One disposition. | chance node (influence diagrams) | C-B1.7 |
| disturbance space | $W$ | pairs of an outside change on $X_D$ and a disposition in $\Omega$ | abstract | The disturbances of one resolution: the world's outside change, any map on X_D, which the world model assumes lies in the disturbance maps, with the disposition of the systems of record. | disturbance space W (gds-core (gds-framework)); Disturbance (executable specification (spec/functional)) | F-B23 |
| decisions | $\mathcal D$ | set | abstract | The base's verdicts: a permissible decision, carrying what the update needs (the move, the index, the position and tokens read, and for the assessment the metric values), or a finite set of typed refusals. | permit or refusal (byoo records (terms.md)); decision space D (gds-core (gds-framework)); Decision (executable specification (spec/functional)) | C-B5.11 |
| decision | $d$ | $\mathcal D$ | bound | The base's verdict on one move. | decision d (gds-core (glossary.md)); deterministic node (influence diagrams) | C-B5.11 |
| state update map | $f$ | $\mathbb N \times X \times \mathcal D \times W \to X$ | abstract | How the state changes when a decision is applied, at the resolution index, with the disturbances; the index enters through the assessment's y. Its form is the base's; filled with a deployment's systems of record, it is a bound map. | state update map f; Mechanism (gds-core (glossary.md)) | CON-25 |
| policy | $g$ | map from $X$ and the controlled inputs to $\mathcal D$ | abstract | The base's checks, from the state and the controlled inputs to a decision. No disturbance enters it. Its form is the base's; filled with a deployment's authority and adapters, it is a bound map. | input map g; Policy (gds-core (glossary.md)) | CON-25 |
| resolution index | $n$ | $\mathbb N$ | bound | Indexes the actions the base processes, one per resolution. The deployment holds it beside σ and y; advance increments it once per resolution, and it is fixed when the resolution reaches actuate. No check reads it. A run-time value, so bound. | event index (discrete event systems) | CON-24 |

## 1.5 The world-admissible inputs and the rule-admissible inputs

| Term | Symbol | Type | Tier | Meaning | Also known as | Sources |
|---|---|---|---|---|---|---|
| world-admissible inputs | $U^{\circ}$ | $X_D \to 2^{\mathcal U}$ | abstract | What the systems of record afford within the world model's dynamics: the moves whose systems of record declare the affordance (observed, bound) and whose writes the domain dynamics admit (the world model's), and the assessment. | system affordance and declared writes (byoo records (contracts)); physically feasible inputs (control theory) | CON-10, 10:05 |
| affordance of the systems of record | $\mathrm{Aff}_S$ | on $(a, p)$ with $a \in A$ and $p \in P_a$, to $\mathbb B$ | bound | Whether every system of record an action writes or calls declares the affordance, through its adapter: the affordance of the systems of record at the resolution, read by observation. | system affordance (byoo records (contracts)); Affordance (executable specification (spec/functional)) | C-B5.12, C-B1.9 |
| rule-admissible inputs | $U_\alpha$ | $\hat X \to 2^{\mathcal U}$, for each $\alpha$ | abstract | What the rules allow an actor, the role factor intersected with the process factor's first stage; the rule check filters after it. Within U° while the world and the deployment's writes keep to the world model; always within the affordance of the systems of record. | admissible input set (control theory); admissible input space U_x; AdmissibleInputConstraint (gds-core (glossary.md)); admissibility (process factor only) (byoo records (terms.md)); supervisor's control pattern (discrete event systems) | CON-10, mission R-16 |
| process factor, first stage | $U_P^{1}$ | $\hat X \to 2^{\mathcal U}$ | abstract | Moves afforded by the process and the systems of record, within scope, whose hard constraints hold. | the state check's first stage (byoo records (contracts)) | C-P2.5, C-B5.12 |
| process factor | $U_P$ | $\hat X \to 2^{\mathcal U}$ | abstract | The first stage's moves whose estimate passes the rule, where one is declared. | admissibility (byoo records (terms.md)) | mission R-4, C-K4 |
| soft-constraint violations | $\mathrm{Warn}$ | finite set of guards | abstract | The SHOULD and SHOULD NOT guards that fail, or whose condition cannot be determined, each with its own warning kind. They never block. | warnings (byoo records (terms.md)) | C-P2.5 |
| Booleans | $\mathbb B$ | $\{\top, \bot\}$ | abstract | Holds or fails: {⊤, ⊥}. |  | C-K2.8 |
| three-valued Booleans | $\mathbb B_?$ | $\mathbb B \cup \{?\}$ | abstract | Holds, fails, or cannot be determined. A condition's type. | cannot be determined (byoo records (contracts)) | C-K2.8, CON-4 |

## 2.1 The parts

| Term | Symbol | Type | Tier | Meaning | Also known as | Sources |
|---|---|---|---|---|---|---|
| component |  | concept | concrete | One of the five independent components a game supplies. Only the domain and process are required; the rest may be null. | part (byoo records (terms.md)); part usage (SysML v2) | CON-22, CON-23 |
| null part |  | concept | abstract | A part left out. Each has a defined null, and the architecture still works with it. |  | CON-23, 10:43 |
| number of metrics | $m$ | $\mathbb N$ | concrete | The length of the metric vector; zero when the metric part is null. |  | C-P3.2 |
| measure input names | $\mathrm{In}$ | for each $i$, a finite set of names | concrete | In_i is measure i's input names. |  | C-P3.7 |
| conditioning map | $\mathrm{cond}$ | raw output to $\mathbb R_{\ge 0}$ | concrete | cond_i turns measure i's raw output into metric i. | conditioning (byoo records (contracts)) | C-P3.1, CA-9 |
| performance specification | $\varepsilon$ | $\mathbb R_{\ge 0}^{m}$ | concrete | The acceptable ranges; metric i is good enough within ε_i of zero. Metric evaluation's fill takes them and reports each measured metric against its acceptable range in the decision; a C-K4 condition read compares y's values with them in the state check. | tolerance (byoo records (terms.md)) | C-P3.3 |
| persistent stores | $\mathcal S$ | finite set | concrete | The stores the ledger slot names, each bound by the deployment to a backend. | stores (byoo records (contracts)) | C-P4.3 |
| log map | $\mathrm{Log}$ | $\mathfrak E \times \Sigma_\varnothing^{\,C} \times \hat X_D$ to payloads | concrete | What is logged for a triggered event. Reads the event, the positions only through C-K5, the observation only through C-K6, never y. | what is logged when a trigger fires (byoo records (contracts)) | C-K5.4, C-K6.4 |
| roles | $R$ | finite set | concrete | The roles slot's roles; just none when the roles slot is null. | roles (byoo records (terms.md)) | C-P5 |
| role mapping | $\mu$ | claim to $2^R$ | concrete | How the authority's claims or groups map onto roles. | the role policy's mapping (byoo records (contracts)); user assignment (access control) | C-P5.2 |
| the null role | $\mathrm{none}$ | $R$ | abstract | The one role of a null roles slot, held by every verified actor and granted every afforded action. |  | CON-14, 10:23 |

## 2.2 Couplings and cross terms

| Term | Symbol | Type | Tier | Meaning | Also known as | Sources |
|---|---|---|---|---|---|---|
| written variables | $\mathrm{Wr}$ | map from $(a, p)$ to subsets of $K$ | concrete | The variables an action's declared writes change (gap G-1). | the action's declared writes (byoo records (contracts)) | C-K2.7 |
| interconnection |  | concept | concrete | A declared relation letting one part's map read another's; a cross term layered on the parts, null by default. It fills parameters of blocks and adds the wires that carry what one part's map reads of the other; it adds no block (section 3). | coupling policy; coupling (byoo records (terms.md)); connection (SysML v2) | CON-22 |
| cross term |  | concept | abstract | The dependence a coupling adds to a map. With the coupling null the dependence is absent. | what a coupling lets a part read (byoo records (contracts)) | CON-22 |
| permission assignment | $\Gamma$ | subset of $R \times (A \cup \mathrm{Pl} \cup \{a_y\}) \times (S_\varnothing \cup \{\ast\})$ | concrete | Which roles may take which actions or places at which stage; a grant marked ∗ names no stage. | grants; role–process coupling (byoo records (contracts)); permission assignment (access control) | C-K1, 10:21 |
| expanded permission assignment | $\Gamma^{\ast}$ | subset of $R \times (A \cup \mathrm{Pl} \cup \{a_y\}) \times S_\varnothing$ | abstract | The grants with each stage-free grant expanded to every stage; what the role check reads. |  | 10:21 |
| any stage | $\ast$ | mark | abstract | The mark of a grant that names no stage, and so holds at every stage. |  | 10:21 |
| condition reads | $K_\varphi$ | subset of $K$ | concrete | The variables condition φ reads. | what a named condition observes (byoo records (contracts)) | C-K2.3 |
| write scope | $\mathrm{Sc}$ | map from stages and steps to $2^K$ | concrete | What a stage, and a step of it, may write; empty when undeclared. Sc_u is the scope at move u's position. | write scope (byoo records (contracts)) | C-K2.5, C-K2.6 |
| measure input bindings | $\beta$ | $\mathrm{In}_i \to K \cup \{\sigma\}$ | concrete | β_i binds measure i's input names to state variables (domain–metric) or to the case positions (process–metric, Departure DEP-5). | oracle input bindings (byoo records (contracts)) | C-K3.3, 10:23 |
| write reach | $\mathrm{Reach}$ | $R \to 2^K$ | n/a | The variables a role can write through the process; with derivation closure, Reach^* is what it can change. Sets of variables, not reachable states. | indirect reach (byoo records (contracts)); reachability (of states, a different notion) (gds-core (glossary.md)) | CON-13, 08:48 |
| write reach under derivation | $\mathrm{Reach}^{\ast}$ | $R \to 2^K$ | n/a | Reach closed under derivation: what a role can change, derived variables included. |  | CON-13, 08:48 |
| role | $r$ | $R$ | concrete | One role. | role (byoo records (terms.md)) | C-P5 |

## 2.3 The metrics, the estimate and the assessment

| Term | Symbol | Type | Tier | Meaning | Also known as | Sources |
|---|---|---|---|---|---|---|
| metric | $L$ | $\hat X \to \mathbb R_{\ge 0}^{m}$ | abstract | The metric vector, surrogates for distance from the goal. Reads the observation and the positions, never y. | losses; metric vector (byoo records (terms.md)); StateMetric (gds-core (gds-framework)); deterministic node (influence diagrams); MetricVector (executable specification (spec/functional)); cost (control theory); loss (control theory) | CON-15, 10:23 |
| metric index | $i$ | $\{1, \ldots, m\}$ | concrete | Indexes the metrics. |  | C-P3.2 |
| measure | $\ell$ | input values to a raw output | bound | ℓ_i, metric i's measure: the map an oracle computes from the input values to a raw value. |  | C-B2 |
| predicted belief | $\tilde x$ | $\hat X \times \mathcal U \to \hat X$ | abstract | The belief as if a move had been actuated, its writes applied and its case moved (gap G-3). | the as-if read (byoo records (contracts)) | C-K3.6 |
| predicted change in metric | $\Delta$ | $\hat X \times \mathcal U \to \mathbb R^{m}$ | abstract | The predicted metric less the current metric: the change in metric conditioned on a proposed action. | estimated change in V (MISSION-2.md); delta loss conditioned on the action (10:27) (chief engineer's rulings) | CON-16, 10:27 |
| prediction | $\hat L$ | $\hat X \times \mathcal U \to \mathbb R_{\ge 0}^{m}$ | abstract | The estimate: the metric the state would have after a proposed action. Writes nothing to the state; may be logged, with the change in metric, as the action's justification. | estimate (10:27) (chief engineer's rulings); estimate (byoo records (terms.md)); deterministic node (influence diagrams); Estimate (executable specification (spec/functional)) | CON-16, CON-20, 10:27, 10:28 |
| descent conditions | $\mathcal R$ | finite set | abstract | The rule forms, elementwise, directional with weights, and inform only. | improvement rules (byoo records (terms.md)) | C-P3.5 |
| descent condition | $\mathrm{rule}$ | partial map $A \to \mathcal R$ | concrete | Which actions need an estimate, and the rule their estimate must pass. | improvement rule; process–metric coupling (byoo records (contracts)) | C-K4.3 |
| weighting | $\nu$ | $\mathbb R_{\ge 0}^{m}$ | concrete | The weights of a directional rule, declared with each action's rule. |  | C-P3.5 |

## 2.4 The raw log, verbose persistence and the ledger rules

| Term | Symbol | Type | Tier | Meaning | Also known as | Sources |
|---|---|---|---|---|---|---|
| event kinds | $E$ | $E_P \cup E_D \cup E_B$ | abstract | E = E_P ∪ E_D ∪ E_B, the process's, the domain's and the base's own. | event kinds (byoo records (contracts)) | C-P2.9, C-P1.5, CA 2.4 |
| base event kinds | $E_B$ | subset of $E$ | abstract | The base's own kinds: decisions, refusals, actuations and the assessment. No check has an event of its own: the decision's event carries what the decision carries, a permissible decision's merged reads or a refusal's typed refusals, each with the check that raised it. |  | CA 2.4 |
| process event kinds | $E_P$ | subset of $E$ | concrete | The event kinds the process declares, each with what raises it and its payload: raised from an actuation, as a stage entry when the case's stage changes or as a named action's actuation. |  | C-P2.9 |
| domain event kinds | $E_D$ | subset of $E$ | concrete | The event kinds the domain declares, each with what raises it and its payload: raised from the actuated writes of byoo's own actions, the game naming the variables whose write raises each kind, and from observation's reports of outside change, each report carrying its kind. |  | C-P1.5 |
| events | $\mathfrak E$ | set | abstract | Each event has a kind, a case, the index, the actor and roles, and a payload. | events (byoo records (contracts)) | C-B3 |
| event | $e$ | $\mathfrak E$ | bound | One event. |  | C-B3 |
| event kind of | $\mathrm{kind}$ | $\mathfrak E \to E$ | abstract | An event's kind. |  | C-B3 |
| raw log | $\mathcal E$ | for each $n$, a finite subset of $\mathfrak E$ | bound | E_n is every event that resolution n raises, byoo's record of its own behaviour before any filter. Always raised. | raw event logs (09:53) (chief engineer's rulings); controller event stream (control theory); Events (executable specification (spec/functional)) | CON-19, 09:53 |
| persisting hookup bound |  | $\mathbb B$ | bound | Whether the custodian's persisting hookup is bound in the deployment's binding, read off the binding and set by no deployment. While it is, verbose persistence persists every raw event whole; with none bound it is off, which is how CON-21 reads: verbose persistence can be turned off. May run in production. | verbose mode (10:48); debug mode (10:47) (chief engineer's rulings) | CON-21, 10:47, 10:48 |
| verbose store | $\mathcal S_\chi$ | store | bound | Where verbose persistence persists every raw event whole, bound by the deployment: the custodian's log. |  | CON-21, 10:47 |
| event-triggered recording | $T$ | $\mathfrak E \to \mathbb B$ | abstract | The ledger rules' trigger, whether an event's kind is named. Independent of verbose persistence. | logging rules (10:43) (chief engineer's rulings); trigger; logging policy (byoo records (contracts)); event-triggered sampling (control theory) | C-P4.1, CON-19 |
| process triggering kinds | $N_P$ | subset of $E_P$ | concrete | The process event kinds the ledger rules name, through the process–ledger coupling. | triggers through C-K5 (byoo records (contracts)) | C-P4.2, C-K5 |
| domain triggering kinds | $N_D$ | subset of $E_D$ | concrete | The domain event kinds the ledger rules name, through the domain–ledger coupling. | triggers through C-K6 (byoo records (contracts)) | C-P4.2, C-K6 |
| base triggering kinds | $N_B$ | subset of $E_B$ | concrete | The base's own event kinds the ledger slot names directly. | base events named by the policy (byoo records (contracts)) | C-P4.2, CA 2.4 |
| envelope | $\mathrm{Env}$ | map from $\mathfrak E$ to envelopes | abstract | What the pipeline wraps an event in, id, case, time, actor and roles, versions, kind, hash and provenance. | envelope (byoo records (contracts)) | C-B3, LB10 |
| content hash | $H$ | map to byte strings | abstract | The hash over an event without its link. |  | C-B3 |
| log entry | $z$ | envelope and payload | bound | z_e, event e as persisted. | z_e (09:05) (chief engineer's rulings); Entries (executable specification (spec/functional)) | C-B3 |
| controller log | $Z$ | finite sequences, one per partition | bound | Every partition's contents, append only. Store state outside X, read by no check. | log; store; partition (byoo records (contracts)); audit trail (access control) | C-B3.6, C-B3.8 |

## 2.5 Roles, permission assignment and attribution

| Term | Symbol | Type | Tier | Meaning | Also known as | Sources |
|---|---|---|---|---|---|---|
| credential | $\kappa$ | token | bound | What a request presents, a token sent with the message. Never kept, and never in a refusal, event or log. | credential (byoo records (contracts)); Credential (executable specification (spec/functional)) | CON-12, C-B4.4 |
| players | $\mathcal A$ | set | bound | The actors, verified identities (issuer and subject). The base holds none. | actors; operators (byoo records (terms.md)); agents (game theory) | C-B4.3, F-B36 |
| player | $\alpha$ | $\mathcal A$ | bound | One actor, carried to every event as attribution. | verified identity (byoo records (contracts)); owner of a decision node (influence diagrams); user (access control); Actor (executable specification (spec/functional)) | C-B4.3, CON-11 |
| claim | $\gamma$ | claim or group | bound | What the authority returns with a verified identity. |  | C-P5.2 |
| player type | $\rho$ | $\mathcal A \to 2^R$ | abstract | An actor's roles, the union of μ over its claims; {none} for every verified actor under the empty roles slot. Actors with equal ρ form one population. | role set (byoo records (contracts)); population (game theory); active roles (access control); RoleSet (executable specification (spec/functional)) | C-B4, F-B36, CON-11 |
| role factor | $U_R$ | $\mathcal A \times \Sigma_\varnothing^{\,C} \to 2^{\mathcal U}$ | abstract | The moves an actor's roles are granted at the case's stage. All of them when the roles slot or the grants are null. | the role check (byoo records (terms.md)); role-based access control (access control) | C-K1, mission R-16, 10:21, 10:23 |
| attribution |  | concept | abstract | Which specific actor did what, carried on every raw event and envelope, kept apart from permission. | attributed by case, time and actor (MISSION-2.md) | CON-11, F-B32, 09:50 |

## 3. Couplings and the interconnection matrix

| Term | Symbol | Type | Tier | Meaning | Also known as | Sources |
|---|---|---|---|---|---|---|
| interconnection matrix | $M$ | symmetric 0–1 matrix over pairs of parts | abstract | Symmetric over the five parts, with a one where a coupling joins two present parts; four entries are structural zeros. | coupling matrix (byoo records (terms.md)) | CON-22, coupling-analysis.md 2.1 |

## 4. The state transition map

| Term | Symbol | Type | Tier | Meaning | Also known as | Sources |
|---|---|---|---|---|---|---|
| resolution |  | concept | abstract | One state update of the base: its blocks and wires from the request to the actuation, in order. A game fills the base's resolution and a deployment runs it, one per action processed; the resolution index counts them, the state transition map is one full resolution, and the cross-resolution wires carry the world and the held state from one to the next. | Resolution (executable specification (spec/functional)) | CON-25 |
| state transition map | $h$ | map from $X$, the controlled inputs and $W$ to $X$ | abstract | One full resolution: the policy, then the update with the disturbances. | state transition map h (gds-core (glossary.md)); one slice (influence diagrams) | CON-25 |
| controlled inputs | $\eta$ | a credential and a draft | bound | The inputs of one resolution that pass through the policy, carried by the request block. | controlled input space U_c (gds-core (gds-framework)) | CON-12 |

## 4.1 The order of checks

| Term | Symbol | Type | Tier | Meaning | Also known as | Sources |
|---|---|---|---|---|---|---|
| order of checks |  | concept | abstract | The fixed sequence of one resolution: intake, identify, observation, the role check and the state check in either order, the estimate, decide, actuate, record. It is the wiring's topological order. | the order (C-B5.7) (byoo records (contracts)) | C-B5.7, CON-25 |
| stale test |  | concept | abstract | At actuation, the test that every position, token and assessment index the checks and the estimate read still holds; one mismatch refuses as stale. | stale at landing (byoo records (contracts)); conditional write (byoo records (terms.md)) | C-B5.14, C-B1.2, F-B19 |

## 4.2 The blocks

| Term | Symbol | Type | Tier | Meaning | Also known as | Sources |
|---|---|---|---|---|---|---|
| computation slot |  | concept | abstract | A place in the reference architecture a computation fills, by the base, a game or a deployment. | block (gds-core (glossary.md)); action def (SysML v2); node (influence diagrams); Block (executable specification (spec/functional)) | CON-25 |
| GDS role |  | one of BoundaryAction, Policy, Mechanism, ControlAction | abstract | A block's place in the canonical form: an exogenous input, part of the policy, part of the update, or part of the output map. Not a byoo role. | block role (gds-core (glossary.md)); Role (executable specification (spec/functional)) | CON-25, CON-27 |
| null filling |  | concept | abstract | The fill a block takes when its part or coupling is null: the part's empty declarations, under which the block outputs a constant. Used for blocks whose outputs reach the decision or the update. |  | CON-23, 10:43 |
| dropped block |  | concept | abstract | A block that leaves the resolution, with its wires, when its part is null or its hookup is unbound. Only a block whose outputs reach droppable blocks and stores alone may be dropped. | nullable block (executable specification (spec/functional)) | CON-23, 10:43 |
| request |  | block: BoundaryAction, bound | bound | The agent's message: a credential and a draft, once per action. | proposal (WP14b (math-spec.md)) | CON-12, CON-24, C-B5.6 |
| disturbance input |  | block: BoundaryAction, bound | bound | The outside change and the disposition of the systems of record, which enter actuate alone. | disturbances (WP14b (math-spec.md)) | CON-5, CON-7, F-B23 |
| intake |  | block: Policy, concrete | concrete | Checks the draft against the declared actions, parameters and held cases; refusal ends the action. | intake (byoo records (contracts)) | C-B5.6, CON-9 |
| identify |  | block: Policy, bound | bound | The deployment's authority verifies the credential and gives the actor and claims; refusal ends the action. | identification (byoo records (contracts)) | C-B4, C-B5.2, CON-12 |
| role assignment |  | block: Policy, concrete | concrete | Applies the role mapping to the actor's claims, giving its roles. | user assignment (access control) | C-P5.2, CON-11 |
| observation block |  | block: Policy, bound | bound | Reads the positions and assessment index the deployment holds, and through the adapters the observation and affordance of the systems of record a move's checks need, with the outside changes the adapters report. | read through domain adapters (byoo records (contracts)) | C-B1, C-B5.16, CON-6 |
| role check |  | block: Policy, concrete | concrete | Computes the role factor from the roles, the name and the stage. | the role check (byoo records (contracts)) | C-K1, C-B5.8, CON-13 |
| state check |  | block: Policy, concrete | concrete | Computes the process factor's first stage, with its warnings. | the state check, first stage (byoo records (contracts)) | C-P2, C-K2, C-B5.9 |
| measure inputs |  | block: Policy, concrete | concrete | Binds each metric's input names to the belief, and to the predicted belief for an estimate, as measure input values. |  | C-K3, C-K4, CON-16 |
| oracle calls |  | block: Policy, bound | bound | The deployment's oracles, each answering its measure input values with a raw output. | oracle (byoo records (contracts)) | C-B2, CON-15 |
| metric evaluation |  | block: Policy, concrete | concrete | Conditions the raw outputs into the metrics on the belief, and the estimate and predicted change where asked. | the estimate (in part) (byoo records (contracts)) | C-P3.3, F-B29, CON-16 |
| rule check |  | block: Policy, concrete | concrete | Applies the descent condition to the predicted change, the process factor's second stage. | the estimate, second stage (byoo records (contracts)) | C-K4.3, C-P3.5, C-B5.10 |
| decide |  | block: Policy, abstract | abstract | Combines the verdicts into a permissible decision or a set of refusals. | decide (byoo records (contracts)) | C-B5.11, CON-25 |
| actuate |  | block: Mechanism, bound | bound | On a permissible decision, the stale test and the writes the systems of record apply; on every path, outside change. Gives the move result and the next domain state. | landing (byoo records (contracts)) | C-B5.14, C-B1.7, CON-5 |
| advance |  | block: Mechanism, concrete | concrete | Moves the case's position at an actuation, and writes the measured metrics when the assessment is actuated. |  | C-B5.16, CON-16 |
| raise events |  | block: ControlAction, concrete | concrete | Raises the resolution's raw events on every path, whatever the game declares, the domain's among them from the outside changes that observation reports. | raw event log (WP14b (math-spec.md)) | C-B3, CON-18, CON-20 |
| verbose persistence |  | block: ControlAction, bound | bound | Persists every raw event whole to the verbose store while a persisting hookup is bound. |  | CON-21, 10:47, 10:48 |
| ledger rules |  | block: ControlAction, concrete | concrete | Applies the trigger and the log map to the raw events, passing each triggered event with its payload. | logging policy (WP14b (math-spec.md)) | C-P4, C-K5, C-K6, CON-19 |
| ledger pipeline |  | block: ControlAction, bound | bound | Forms each entry with its envelope and hash and appends it to the deployment's stores. | logging pipeline (WP14b (math-spec.md)) | C-B3, CON-19 |
| reply |  | block: ControlAction, abstract | abstract | Forms the typed result or refusal returned to the caller. | typed result (byoo records (contracts)) | C-B5.11, C-B5.18, CON-8 |

## 4.3 The data types and the wires

| Term | Symbol | Type | Tier | Meaning | Also known as | Sources |
|---|---|---|---|---|---|---|
| data-flow slot |  | concept | abstract | A typed place for data to flow from one block to another. | wiring; port (gds-core (glossary.md)); flow connection between ports (SysML v2); arc (influence diagrams); wire (gds-core (gds-framework)); Wire (executable specification (spec/functional)) | CON-25 |
| data type |  | concept | abstract | What a wire carries and a port accepts, named and with a tier: abstract when the base fixes its form, concrete when a game declares it, bound when a deployment's system of record does. | TypeDef (gds-core (glossary.md)); DataType (executable specification (spec/functional)); item def (SysML v2) | CON-25, CON-28 |
| draft |  | an action's name, a case and parameter values | abstract | A move as sent, before intake has checked it. | Draft (executable specification (spec/functional)) | C-B5.6 |
| verdict |  | allowed, typed refusals, or not evaluated | abstract | One check's result, with the warnings and the reads it relied on. | Verdict (executable specification (spec/functional)) | C-B5.11, C-B5.4 |
| measure input values |  | input values with tokens, per metric and belief | abstract | What each measure is computed from, and so what the oracles are asked: each measure's input values on the belief, and on the predicted belief for an estimate. | MeasureInputs (executable specification (spec/functional)) | C-B2, C-K3.6 |
| raw measure output |  | in the domain of each conditioning map | concrete | Each oracle's raw answer, before conditioning. Its form is the game's. | Measures (executable specification (spec/functional)) | C-B2, C-P3.3 |
| held state |  | $\Sigma_\varnothing^{\,C} \times Y_\varnothing \times \mathbb N$ | abstract | What the deployment holds: the case positions, the measured metrics and the resolution index, which advance increments. | Held (executable specification (spec/functional)) | C-B5.16, 10:26 |
| result |  | a typed result or a typed refusal | abstract | The decision with its move result, or with none for a refusal, in the typed result or refusal reply forms. The resolution's outputs are it and the entries of each persisting block in the resolution, which the adapter gathers for the caller (DEP-12). | Result (executable specification (spec/functional)) | C-B5.11, C-B5.18 |
| log payload |  | triggered events with their payloads | concrete | Each triggered event with the payload the log map gives it and the stores it goes to. Its form is the game's. | Payloads (executable specification (spec/functional)) | C-P4.2, C-K5.4 |
| listing |  | data type | n/a | Carries one actor's listing, its information set, from listing evaluation to the player at request. Outside section 4's resolution, in the closed loop; the logical level (FA-1) gives it a tier. | listing operation's rows (byoo records (contracts)) | C-B5.3, CON-8 |

## 4.4 The cross-resolution wires

| Term | Symbol | Type | Tier | Meaning | Also known as | Sources |
|---|---|---|---|---|---|---|
| cross-resolution wire |  | concept | abstract | A named wire from a block's output in one resolution to a block's input in the next. Only two are named: world and held, the temporal loop on the state. | temporal loop (gds-core (glossary.md)); CrossWire (executable specification (spec/functional)) | CON-25, CON-24 |

## 4.7 Refusals

| Term | Symbol | Type | Tier | Meaning | Also known as | Sources |
|---|---|---|---|---|---|---|
| refusal |  | concept | abstract | A typed reason a check denies a move, naming the check and the kinds, never a value or the credential. | typed refusal (byoo records (contracts)) | C-B5.11, F-B20 |

## 4.8 The minimal game

| Term | Symbol | Type | Tier | Meaning | Also known as | Sources |
|---|---|---|---|---|---|---|
| minimal game |  | concept | concrete | A game declaring only the domain, the process and their coupling; every other part null. |  | CON-23, 10:43 |
| reduced resolution |  | concept | n/a | The minimal game's resolution with its null-filled blocks folded into their constants: the domain with the process as its one check. |  | CON-23 |

## 4.9 The trajectory and interleaving

| Term | Symbol | Type | Tier | Meaning | Also known as | Sources |
|---|---|---|---|---|---|---|
| trajectory |  | sequence in $X$ | n/a | The states a run passes through. byoo neither holds nor rebuilds it. | trajectory (gds-core (glossary.md)); unrolled slices (influence diagrams) | CON-25, F-B28 |
| interleaving |  | concept | n/a | An execution in which the checks and actuations of several moves overlap in time. With single writes and the stale test it equals the serial execution in actuation order. | concurrent execution (discrete event systems) | C-B5.14, C-B5.15 |

## 4.10 The information set

| Term | Symbol | Type | Tier | Meaning | Also known as | Sources |
|---|---|---|---|---|---|---|
| information set | $\Lambda$ | finite set of rows | bound | What an actor sees before acting, the actions its roles hold in each case, with check results and estimates. A run-time value, so bound; the Listing type that carries it is n/a, outside section 4's resolution. | admissible set; listing (byoo records (terms.md)); parents of a decision node (influence diagrams) | CON-8, C-B5.3 |

## 5. The influence diagram and the resolution DAG

| Term | Symbol | Type | Tier | Meaning | Also known as | Sources |
|---|---|---|---|---|---|---|
| influence diagram | $\mathcal G$ | directed acyclic graph of chance, decision, deterministic and utility nodes | n/a | One resolution drawn as a decision problem of several agents, its nodes the resolution's variables, one slice per index, unrolled over indices. | multi-agent influence diagram; MAID (influence diagrams); MAID (chief engineer's rulings) | CON-27, 09:05, 09:40 |
| resolution DAG |  | concept | abstract | The resolution of section 4 read as a directed acyclic graph: its blocks as nodes, its wires as arcs. | computation DAG (chief engineer's rulings); computation DAG of one resolution (WP14b (math-spec.md)) | CON-25, CON-27, 09:05 |

## 5.1 Chance nodes, decision nodes, deterministic nodes and utility nodes

| Term | Symbol | Type | Tier | Meaning | Also known as | Sources |
|---|---|---|---|---|---|---|
| chance node |  | concept | n/a | A node that neither an agent nor a block of byoo chooses: the initial state, the disturbances, the arrival order. | chance node (influence diagrams); move of nature (game theory) | CON-5, CON-7, 09:40 |
| decision node |  | concept | n/a | One actor's move at an index, or none, owned by that actor. Its parents are the actor's history: listings of the same or earlier indices, and the results of its own earlier moves. | decision node (influence diagrams); move (game theory) | CON-8, 09:40 |
| deterministic node |  | concept | n/a | A node computed by one block from its parents: a check, the update, a metric or a log. | deterministic node (influence diagrams) | CON-25 |
| utility node |  | concept | n/a | A metric component of the state after a resolution, read through the exact belief map; shared by every player, with no children. | utility node (influence diagrams) | CON-15, CON-17 |
| arrival order | $\psi$ | $\mathbb N \to \mathcal A$ | bound | Which actor's move the base processes at each index. With the staleness of each listing, the interleaving. | scheduler; event ordering (discrete event systems); move order (game theory) | CON-8, CON-24 |
| exact belief map | $\mathrm{ex}$ | $X \to \hat X$ | n/a | The belief that observes every variable of ξ at its current value and token, with σ and y as held. byoo never computes it, since it needs ξ; an analysis does. | full-state observation (control theory) | CON-5, CON-6 |

## 5.2 Information arcs and the closed loop

| Term | Symbol | Type | Tier | Meaning | Also known as | Sources |
|---|---|---|---|---|---|---|
| information arc |  | concept | n/a | An arc into a decision node: what its owner knows when it chooses. Here from the actor's listings, of the same or earlier indices, and from the results of its own earlier moves. | information arc (influence diagrams); information structure (game theory) | CON-8, 09:40 |
| closed loop |  | concept | n/a | The players' loop across resolutions, drawn with request filled by the strategies and reading listings and results, so that information arcs have wires. byoo holds no strategy: real players close the loop in operation, modelled strategies in the analysis and in the examples' runs. Section 4's resolution is unchanged. | agents as Policy blocks (WP14b (math-spec.md)); closed loop (control theory) | CON-2, 09:05 |
| listing evaluation |  | Policy block, on the actor plate | bound | The act's blocks intake to rule check, run for every candidate row on the state carried in and stopping before decide. Outputs a Listing carrying the actor's information set. | listing operation (byoo records (contracts)) | C-B5.3, C-B5.4 |
| initial condition |  | source of the closed-loop DAG | n/a | Carries the initial state into resolution 0 on the world and held carries. | initial state (control theory) | CON-24 |
| closed-loop DAG | $\mathcal H$ | directed acyclic graph of blocks and wires | n/a | Section 4's resolution unrolled along the cross-resolution wires, with the initial condition, listing evaluation and the closed-loop wires CL-1 to CL-4. |  | CON-25, 09:05 |

## 5.3 The node map

| Term | Symbol | Type | Tier | Meaning | Also known as | Sources |
|---|---|---|---|---|---|---|
| node map | $\mathrm{blk}$ | nodes of $\mathcal G$ to blocks of $\mathcal H$ | n/a | Sends each influence-diagram node to the block that computes it. Every arc goes to a non-empty path: a graph homomorphism into the reachability of the closed-loop DAG. |  | CON-27, 09:05 |

## 6. The game reading

| Term | Symbol | Type | Tier | Meaning | Also known as | Sources |
|---|---|---|---|---|---|---|
| game reading |  | concept | n/a | The architecture read as a canonical-form cooperative potential game: players, admissible actions, dynamics, a shared potential, and what a deployment must supply for analysis. |  | CON-2, CON-17, 10:17 |

## 6.2 Strategy and arrival order

| Term | Symbol | Type | Tier | Meaning | Also known as | Sources |
|---|---|---|---|---|---|---|
| strategy | $\pi$ | histories of listings and results to $\mathcal U \cup \{\varnothing\}$ | n/a | An actor's policy, from its history of listings and results to a move or none. The players hold their strategies and byoo never holds one; the analysis and the examples' runs model them. | strategy (game theory); decision rule (influence diagrams); agent policy (control theory) | CON-2, CON-8, 09:40 |

## 6.3 The potential function

| Term | Symbol | Type | Tier | Meaning | Also known as | Sources |
|---|---|---|---|---|---|---|
| potential function | $J$ | $\hat X \to \mathbb R_{\ge 0}$ | n/a | The weighted sum of the metric components, read on a belief; on the state, through the exact belief map. Constant, zero, when there are no metrics. | potential (game theory); Lyapunov candidate (control theory) | CON-2, CON-17, 10:17 |
| potential weights | $\lambda$ | $\mathbb R_{\ge 0}^{m}$ | n/a | The weights of the metric components in the potential. The analysis's; under a directional rule, its weights ν are the natural choice. | team objective weights (control theory) | CON-2, CON-17 |

## 6.4 The canonical form

| Term | Symbol | Type | Tier | Meaning | Also known as | Sources |
|---|---|---|---|---|---|---|
| canonical form |  | concept | n/a | A cooperative potential game whose players share the potential as their cost, so that each player's utility change under a unilateral deviation equals the potential's change, within the rule-admissible actions. | state-based potential game with identical interests (game theory) | CON-2, CON-3, 10:17 |
| one-resolution game |  | concept | n/a | The game at one index, state and disturbance: the processed actor chooses a move, and every player's cost is the potential of the next state. | stage game (game theory) | CON-24, CON-17 |
| state-action potential | $\Phi$ | map from $X$ and $\mathcal U \cup \{\varnothing\}$ to $\mathbb R_{\ge 0}$ | n/a | The potential of the next state under a move and one realisation of the resolution's disturbances, read through the exact belief map: the potential in Marden's state-based form, whose dynamics condition is quantified over every pair of realisations in the support of the disturbance law: the next state under one realisation, scored under the other, is no worse than the current state. | potential of a state-based potential game (game theory) | CON-2, CON-17 |
| null action |  | concept | n/a | No move. Never processed, since the index counts processed actions; the one-resolution game's point of comparison, whose next state is the refused row's. It does not freeze the state: the resolution's disturbances still act. | null action (game theory) | CON-24, CON-17 |
| utility |  | concept | n/a | A player's payoff: minus the potential of the next state, common to every player. A game declares none; the analysis adds it. | payoff (game theory) | CON-17, 09:40 |

## 6.5 Analysis data

| Term | Symbol | Type | Tier | Meaning | Also known as | Sources |
|---|---|---|---|---|---|---|
| analysis data |  | concept | n/a | What a deployment must supply before a stability or convergence analysis: strategies, world dynamics with outside change, weights, oracle behaviour, interleaving, initial state and observer fidelity. | closed-loop model data (control theory) | CON-17, 10:17 |

## 6.6 Expected reduction, measured change and residual

| Term | Symbol | Type | Tier | Meaning | Also known as | Sources |
|---|---|---|---|---|---|---|
| assessment number | $j$ | $\mathbb N$ | n/a | Counts the assessments that are actuated; the j-th is actuated at index n_j. |  | CON-16, 10:26 |
| measured change |  | $\mathbb R^{m}$ | n/a | The difference of two successive assessments' values, read from the held state. | realised change (control theory) | CON-17, 09:43 |
| expected reduction | $\mathrm{Exp}$ | $\mathbb R^{m}$ | n/a | Minus the sum of the estimates of the actions that were actuated with one between two assessments: what the players predicted. Read from the record. | sum of logged estimates (WP14b (math-spec.md)) | CON-17, CON-20, 09:43 |
| residual | $\mathrm{Res}$ | $\mathbb R^{m}$ | n/a | Measured change plus expected reduction: the error term of an analysis made with the estimates. From outside change, the world model's dynamics, actions with no estimate, the as-if belief, declared outcomes, partial actuations, the oracle and the observer. | realised outcome less prediction (control theory) | CON-8, CON-17 |

## 6.7 Analysis conditions

| Term | Symbol | Type | Tier | Meaning | Also known as | Sources |
|---|---|---|---|---|---|---|
| analysis condition |  | concept | n/a | A condition on the analysis data under which a standard stability or convergence result applies. A diagnostic for analysis, never an admission rule or a guarantee: a game that fails it builds, verifies and runs. |  | CON-17, CON-31, 12:09 |
| admissible equilibrium |  | concept | n/a | A state x at which no actor has a move in its rule-admissible set on ex(x) that lowers the potential: a minimiser over admissible unilateral moves, not necessarily a global one. | pure Nash equilibrium (game theory) | CON-10, CON-17 |
| better reply |  | concept | n/a | A move that lowers the potential. | better response; improvement step (game theory) | CON-17 |
| finite improvement property |  | concept | n/a | Every path of strict improvements is finite. Every finite potential game has it. | FIP (game theory) | CON-17 |

## 7. Departures and correspondence

| Term | Symbol | Type | Tier | Meaning | Also known as | Sources |
|---|---|---|---|---|---|---|
| departure |  | concept | n/a | A place where this specification departs from MISSION-2.md or the records, marked DEP-n where it lives and listed in section 7.1 with what it changes and the ruling behind it. | difference (WP14b (math-spec.md)) | 10:48 |
| correspondence |  | concept | n/a | Where the content of WP14b's math-spec.md now lives in this specification, or why it is superseded. | correspondence (WP14b (math-spec.md)) | 10:48 |
