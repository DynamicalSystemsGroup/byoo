# The functional architecture

| | |
|---|---|
| **Status** | WP14c, deliverable D-2 (`work-packages/WP14c-scope-of-work.md`). Accepted by the chief engineer on 26 Dec 2026 at 21:21 (`work-packages/WP14c-decisions.md`): sections 1 to 7, with the departures in section 7. It supersedes `notes/mission-2/architecture/math-spec.md`, which stays as WP14b's record |
| **What it is** | byoo's functional architecture as mathematics: what a game must do and refuse, with no module, interface or code |
| **Symbols** | Defined in `glossary.md`, generated from `glossary.yaml`. A test checks that every symbol here is a glossary symbol or built from them by the glossary's rules (R-2) |
| **Traces to** | `conceptual.md` (`CON-n`); the architecture records (`F-`, `C-`, `CA-` ids); `MISSION-2.md` (mission R-n); the chief engineer's rulings of 26 Dec, cited by time |

**How to read it.**
- Tiers. A type or map is abstract when the base fixes it, including the base's constructions over a game's declarations (such as $X_D$, $X$ and $\mathcal U$). It is concrete when a game declares it directly, and bound when a deployment supplies it. A run-time value (the state and its parts, the belief, the disturbances, the actor, the record) is bound. A dummy variable, one bound by a quantifier or a set-builder, takes the tier of the set it ranges over. Objects outside section 4's resolution are n/a: the strategies (byoo holds none), the Listing type (FA-1 tiers it at the logical level) and analysis-only objects. Listing evaluation is the exception: a block of the closed loop, filled by the deployment's systems of record, it is bound.
- Δ-n ids are WP14b's (`math-spec.md` section 7). "Departure DEP-n" marks where this file departs from `MISSION-2.md` or the records, with the ruling behind it. Section 7.1 lists them all.
- "Observation" and "belief" are about the state. "Estimate" and "measurement" are kept for metrics (section 2.3).
- $n$ indexes the actions the base processes, not clock ticks: the game is a discrete event system (CON-24).

## 1. The world and the world model

### 1.1 The world, the world model and the observer

The world holds the full state, and byoo never holds it (CON-5). The world model is the game's simplified picture of it: state variables $K$, each with a value set $X_k$, giving the domain state space $X_D$. The world's state in the world model's terms is $\xi \in X_D$. A state variable is a kind of record: the game declares $K$, the kinds each case has, and the deployment binds the cases $C$ (section 1.4), so the records are the pairs $(c, k) \in C \times K$. A declaration that names a kind, such as $K_\varphi$, $\mathrm{Wr}$ or $\beta_i$, names that kind's record of the case in question.

byoo is an observer. It reads the systems of record that hold the world through adapters, and gets an observation $\hat\xi \in \hat X_D$: the values of the variables a check needs, each with its record's token $\mathrm{tok}$, its source and its time (C-B1.1, C-B1.5). Every decision conditions on the belief $\hat x$ (section 1.2), never on $\xi$ (CON-6). The belief is formed for the move and carries its case $c$: a condition $\varphi$ reads, at $(\hat x, c)$, that case's position $\sigma_c$ and its records, and other cases' positions and records where it declares them (DEP-6). It reads the belief formed before the resolution, and never the move's parameters. A parameter's validity is checked by intake against $P_a$, and by the affordance $\mathrm{Aff}_S$ of the systems of record through observation; a move's as-if change is the estimate's $\tilde x$ (section 2.3). The belief may be stale or wrong, and an agent may act on an older one still (CON-8). Belief and world part through outside change, staleness and the dispositions of the systems of record (section 1.4).

| Object | Type | Tier | Source |
|---|---|---|---|
| $K$; $k \in K$ | finite set of state variables, the kinds of record each case has | concrete | C-P1 |
| $X_k$ | the values of variable $k$ | concrete | C-P1 |
| $X_D = \prod_{c \in C,\, k \in K} X_k$ | the domain state space, one value per record | abstract | C-P1 |
| $\xi$ | $X_D$ | bound | CON-5, CON-6 |
| $\hat X_D$ | partial assignments of values, each with token, source and the source's own time (no universal clock: each subsystem keeps its own) | abstract | C-B1.5 |
| $\hat\xi$ | $\hat X_D$ | bound | C-B1.5; F-B22 |
| $\mathrm{tok}$ | an opaque token per record, changed by any change to it; read as carried in the world state with the record's value, so the tokens of $w(\xi)$ are defined | bound | C-B1.1 |
| $K^{\mathrm{der}} \subseteq K$; $\mathrm{in} : K^{\mathrm{der}} \to 2^K$ | derived variables and their inputs; computed by their authority, never written | concrete | C-P1.8 |

**Partial assignments.** An adapter may report a record as absent: observed, with no value and token 0. A guard reads that absence as a value. A record left out of $\hat\xi$ is unobserved, and a guard that reads it cannot be determined. Both are literal readings.

### 1.2 The state space

$$
x = (\xi, \sigma, y) \in X = X_D \times \Sigma_\varnothing^{\,C} \times Y_\varnothing .
$$

- The domain part $\xi$ is the world's state in the world model's terms. byoo observes it, and never holds or rebuilds it (F-B28).
- The case positions $\sigma : C \to \Sigma_\varnothing$ give each case its position in the lifecycle, or none yet (section 1.4). The deployment holds them, and only byoo's actuations move them (C-B5.16).
- The measured metrics $y \in Y_\varnothing$ are the last measurement's values and the index at which it was actuated, or none before the first; $\mathrm{idx}(y)$ is that index, or none. The deployment holds them, and only the measurement action writes them (section 2.3).
- The resolution index $n \in \mathbb N$ counts the actions processed (CON-24). The deployment holds it beside $\sigma$ and $y$; advance increments it once per resolution, whatever the result, and raise events reads it from the held state after the resolution. It is the discrete event system's clock, not part of $x$: no check reads it.

Cases interact through $\xi$, and through conditions and metrics that read every case's position. Every check conditions on the belief $\hat x = (\hat\xi, \sigma, y) \in \hat X$. Only its domain part is observed; the positions and measured metrics are byoo's own, and exact. Why $y$ is held by the deployment, and not in the domain or the log, is `trades/T2-measured-losses.md`. With no metric part, $m = 0$ and $Y_\varnothing = \{\varnothing\}$ by definition, since no measurement exists to actuate a value, and the state reduces to $(\xi, \sigma)$.

Departure DEP-1. The records give the state space as the kinds of fact (`terms.md`; C-P1, rec 4), and the 09:05 frame as the world model. Here it also holds the case positions, as WP14b had it (Δ-5), and the measured metrics, by the ruling on OD4 (10:26).

| Object | Type | Tier | Source |
|---|---|---|---|
| $X$; $x$ | the product above; a state | abstract; bound | CON-6; 10:26 |
| $Y = \mathbb R_{\ge 0}^{m} \times \mathbb N$; $Y_\varnothing = Y \cup \{\varnothing\}$ | metric values with the index they actuated at; or none | abstract | 10:26 |
| $y$; $\mathrm{idx}$ | $Y_\varnothing$; $Y_\varnothing \to \mathbb N \cup \{\varnothing\}$ | bound; abstract | 10:26 |
| $\hat X = \hat X_D \times \Sigma_\varnothing^{\,C} \times Y_\varnothing$; $\hat x$ | beliefs; the belief a resolution reads | abstract; bound | CON-6 |

### 1.3 The domain dynamics

The world model may declare what can change, by byoo or outside it (CON-7):

- $K^{\mathrm{ext}} \subseteq K$, the variables the world changes outside byoo;
- $\Upsilon_D \subseteq X_D \times X_D$, the transitions the world model admits.

The world model is a surrogate for the world, as the metrics are surrogates for the objectives (CON-15; section 2.3; direction of 17:46): its writes $\mathrm{Wr}$ and $\mathrm{DW}$, its derived variables $K^{\mathrm{der}}$ and $\mathrm{in}$, $K^{\mathrm{ext}}$ and $\Upsilon_D$. The writes, the derived variables and the scopes inform the as-if belief $\tilde x$ (section 2.3) and $\mathrm{Reach}^{\ast}$ (section 2.2); $\Upsilon_D$ only bounds the analysis. The world may violate the world model. An outside change beyond $K^{\mathrm{ext}}$ may be reported through observation (W-53) where an $E_D$ kind is declared for it; otherwise it shows in the observation and in the residual (section 6.6). An adaptive layer, such as system identification or a model-reference adaptive scheme, may take the residual as its error signal. The analysis computes the residual, where the estimates persist (a persisting hookup is bound, or the decision kind is in $N_B$; section 6.6), and byoo records the versions in force in each envelope (section 2.4; C-B3). A redeclaration of the world model happens outside byoo, and an adapted world model may live in the bound blocks, the oracle calls or observation's adapters. There is no learning in byoo.

byoo changes the domain only through declared writes $\mathrm{DW}$ (C-P1.3). The world's outside change $w$ is any map $X_D \to X_D$. $\mathcal W$ is the world model's assumption of it: the maps that change only variables in $K^{\mathrm{ext}}$ and keep every $(\xi, w(\xi))$ in $\Upsilon_D$. A change outside $\mathcal W$ shows in the observation and in the residual. byoo notices an outside change and never overwrites it (F-B23; C-B1.3). A deployment's writes are to lie in $\Upsilon_D$ too (sections 1.4 and 1.5), relative to the world model.

When the dynamics are not declared, $K^{\mathrm{ext}} = K$ and $\Upsilon_D = X_D \times X_D$: anything may change, which is the records' present reading (F-B23).

**Declarations that fill no block.** Some of the domain's declarations fill no block of section 4.2; they are read through a bound block, or only by the analysis:

- $X_k$ is read by no block: intake checks parameter names against $P_a$, and no block checks a value's type. The value sets bound what the world model can represent, and the data standard is the logical level's (section 7.3).
- $\mathrm{DW}$ defaults to the writes $\mathrm{Wr}$ declares: each write to one case's variable, with no consistency scope beyond it and no refused-confirm outcome. A game that needs either declares $\mathrm{DW}$ beside $\mathrm{Wr}$; actuate's systems of record apply it (gap G-1).
- $K^{\mathrm{der}}$ and $\mathrm{in}$ are read by actuate, whose systems of record compute each derived variable behind the writes (C-P1.8), by the as-if belief, which leaves derived variables as observed (section 2.3), and by $\mathrm{Reach}^{\ast}$ (section 2.2).
- $K^{\mathrm{ext}}$ is read by observation's adapters, which report changes to its variables (W-53), and by the analysis, as the residual's first source (section 6.6).
- $\Upsilon_D$ is read by no block. It bounds, in the world model, what outside change and a deployment's writes may do (sections 1.4 and 1.5), and only the analysis and the tests check it.

Departure DEP-2. The records declare what byoo can change (C-P1.3; mission R-1, a deployment writes to another system of record by a declared action; `terms.md`, the Domain ontology row) and only notice outside change (F-B23). By the direction of 10:05 (Δ-18), C-P1 gains $K^{\mathrm{ext}}$ and $\Upsilon_D$, and C-B1 how an adapter reports a change. The reports reach raise events on W-53, which raises the domain's events from them (sections 2.4 and 4.3).

| Object | Type | Tier | Source |
|---|---|---|---|
| $K^{\mathrm{ext}}$ | subset of $K$; $K$ when undeclared | concrete | CON-7; 10:05 |
| $\Upsilon_D$ | relation on $X_D$, the world model's surrogate for the world's transitions; all of $X_D \times X_D$ when undeclared | concrete | CON-7; CON-15; 10:05; 17:46 |
| $\mathrm{DW}$ | finite set of declared writes, each with its variables, consistency scope and refused-confirm outcome | concrete | C-P1.3; C-B1.6 |
| $\mathcal W$; $w$ | the outside changes the world model assumes; the world's outside change, any map $X_D \to X_D$ | abstract; bound | F-B23; 17:46 |

### 1.4 The laws of motion

The rules give the laws of motion: which actions exist, where they are possible, and where they lead (CON-9; C-P2).

- A position is $(s, q, \vartheta) \in \Sigma$: a stage $s \in S$, a step $q \in Q(s)$ of its AICC loop or none, and a status $\vartheta \in \Theta$ (C-P2.3). $\Sigma_\varnothing = \Sigma \cup \{\varnothing\}$, where $\varnothing$ is no case yet. Stages may be re-entered, and none need be final (C-P2.1). The statuses are the game's; with none declared, every position has the one status open. The base gives no status a meaning: closing a case is moving it to a status the game calls closed, and a closed case may still be afforded actions and re-entered. $\mathrm{stg}(\zeta) \in S_\varnothing = S \cup \{\varnothing\}$ is a position's stage, and $\varnothing$ for no case.
- $A$ is the actions, $P_a$ the parameters of action $a \in A$, read as the assignments of values to its declared parameter names, so $p \in P_a$ is one assignment and intake checks $\operatorname{dom}(p)$ against the names, and $\mathrm{Aff}_P(\zeta) \subseteq A$ the actions afforded at position $\zeta$: at $\varnothing$, the start actions of the entry stages $S_0$ (C-P2.8, C-P2.10).
- $\tau_a(\zeta, p) \in \Sigma$ is where action $a$ moves a case.
- $\mathrm{guard}(a)$ lists pairs of a strength and a named condition $\varphi \in \mathcal C$ (C-P2.5).
- $\mathrm{Pl}$ is the places where a relaxation is declared, $\mathrm{Pl}_{\zeta}$ those at position $\zeta$, and $\mathrm{cov}(\varpi)$ the guards a relaxation at place $\varpi$ departs from (C-P2.7). Both default to empty: a game that declares no place declares no relaxation, and every move is then ordinary.

A move $u \in \mathcal U$ is an ordinary one $(a, p, c)$, a relaxation $(a, p, c, \varpi, \mathrm{why})$ with a rationale, or the measurement $a_y \notin A$ (section 2.3), which the base supplies whenever the metric part is not null and which names no case. $\iota(u) \in A \cup \mathrm{Pl} \cup \{a_y\}$ is the name the role check reads: the action's, the place's for a relaxation, or $a_y$.

$C$ is the set of case ids the deployment holds. Which ids it holds, and how an id enters $C$, are the deployment's (bound). $C$ is fixed along a trajectory: the ids the deployment will hold are in $C$ from the start, and those not yet started sit at $\varnothing$, so $X$ is one space along the trajectory. A held case not yet started has $\sigma_c = \varnothing$, and a start action moves it into an entry stage. A draft naming a case not in $C$ is refused at intake as case not held (section 4.7).

Departure DEP-19. The records exempt a start action from the held check: it names a case not yet held, and creates it (C-B5.6; C-P2.10). Here a start action, like every move but the measurement, names a held case, and moves it from $\sigma_c = \varnothing$ into its entry stage; which ids are held is the deployment's. A start action is needed only for a case at $\varnothing$: the initial state $x_0$ is the deployment's (section 6.5), and may hold a case already in a stage, as the game example's deployment (`examples/game.py`) holds every case at queued and needs no start action.

An ordinary action writes the variables $\mathrm{Wr}(a, p) \subseteq K$, within the write scope $\mathrm{Sc}_u$ at its position (section 2.2). When the writes are actuated, the system of record applies their change $\delta_{a,p}$, which changes only $\mathrm{Wr}(a,p)$. Neither carries the case: read them at the move's case $c$, so that $\mathrm{Wr}(a, p)$ names the records $(c, k)$ and $\delta_{a,p}$ changes those records only, here and in $U^{\circ}$. The change may read variables outside $\mathrm{Wr}(a,p)$. The stale test covers them only where a check of the action read them; otherwise Proposition 3 does not cover what the change applies. A game meets this by a guard that reads the variable; a game that does not still runs (12:09).

**The update.** A permissible decision $d \in \mathcal D$ carries what the update needs: the move $u$, the positions, tokens and measurement index the checks read, and for the measurement the values $L(\hat x)$ computed in its check. The index $n$ is the deployment's, held with $\sigma$ and $y$ (section 1.2), and is fixed when the resolution reaches actuate (section 4.9). The stale test compares the reads $d$ carries with $\sigma$, $\mathrm{idx}(y)$ and the tokens of $w(\xi)$, the world after the resolution's outside change. If $u$ passes it (sections 4.7 and 4.9), its writes receive the result $o = \mathrm{ans}(d, w, \xi, \omega) \in O$, where $\omega \in \Omega$ is the disposition of the systems of record. When $d$ is a refusal, actuate writes nothing and its result is none. The measurement writes nothing either; if it passes the stale test, its result is actuated. Other cases' positions never move.

| Case | $\xi^{+}$ | $\sigma^{+}_c$ | $y^{+}$ |
|---|---|---|---|
| actuated | $\delta_{a,p}(w(\xi))$ | $\tau_a(\sigma_c, p)$ | $y$ |
| no write (the action writes nothing) | $w(\xi)$ | $\tau_a(\sigma_c, p)$ | $y$ |
| a declared outcome: deferred, staged or compensated | as the outcome says (C-B5.15) | $\sigma_c$ | $y$ |
| the measurement $a_y$: result actuated, nothing written | $w(\xi)$ | no case | $(L(\hat x), n)$, with $L(\hat x)$ from $d$ |
| refused, stale, or cannot be determined | $w(\xi)$, with any writes already actuated standing (section 4.9) | $\sigma_c$ | $y$ |

The position moves only at an actuation (C-B5.16). A declared outcome is the system of record declining the write (C-B1.7), so nothing was actuated, and the outcome's three values say nothing of the position (C-P1.3): $\sigma_c$ stays, which is gap G-5 read literally (DEP-21). A process that wants the case to move once the outcome resolves affords an action for it. With several writes, the case's row is actuated only when every write is actuated; otherwise $\sigma_c$ stays, and the writes that were actuated stand (C-B5.15; gap G-9, section 4.9). So $f : \mathbb N \times X \times \mathcal D \times W \to X$ is well defined, the index $n$ entering through $y^{+}$, with the disturbances $W$, each the world's outside change $w$, any map $X_D \to X_D$, with a disposition $\omega \in \Omega$, entering $f$ and never the policy $g$ (`gds-core`, `disturbance-formalization.md`, DST-001). The base computes $\sigma^{+}$ and $y^{+}$ itself. It never computes $\xi^{+}$: the systems of record apply the writes and give the result (F-B28; C-B1.7).

Departure DEP-21. C-B5.15's test has the position follow a declined write "as the outcome says (C-K2)", and no C-K2 declaration says how. Here the position stays under a declared outcome. No expressiveness is lost, since a game affords an action for the move (12:09).

| Object | Type | Tier | Source |
|---|---|---|---|
| $S$, $S_0$; $Q(s)$; $\Theta$ | stages and entry stages; a stage's AICC steps, possibly none; statuses | concrete | C-P2.1 to C-P2.3 |
| $\Sigma$, $\Sigma_\varnothing$; $\zeta$ | positions $(s, q, \vartheta)$, and none; a position | abstract | C-P2.3 |
| $\sigma$ | $C \to \Sigma_\varnothing$ | bound | C-P2.3; C-B5.16 |
| $S_\varnothing$; $\mathrm{stg}$ | $S \cup \{\varnothing\}$; $\Sigma_\varnothing \to S_\varnothing$ | abstract | 10:21 |
| $C$; $c$ | the case ids the deployment holds, fixed along a trajectory; one | bound | LB7 |
| $A$; $P_a$; $\mathrm{Aff}_P$; $\tau_a$ | actions; parameters; $\Sigma_\varnothing \to 2^A$; $\Sigma_\varnothing \times P_a \to \Sigma$ | concrete | C-P2; C-B5.6 |
| $\mathcal C$, $\varphi$; $\mathrm{guard}$ | named conditions $\hat X \times C \to \mathbb B_?$, read at the move's case on the belief before the resolution, never on its parameters; lists of strength and condition | concrete | C-P2.5; C-K2.3 |
| $\mathrm{Pl}$; $\mathrm{cov}$ | relaxation places, empty by default; the guards each departs from (gap G-4) | concrete | C-P2.7 |
| $\mathcal U$; $\iota$; $a_y$; $\mathrm{why}$ | moves; the name a grant reads; the measurement; a rationale | abstract | C-B5.6, C-B5.13; 10:26 |
| $\delta_{a,p}$; $\mathrm{ans}$; $\Omega$, $\omega$ | an actuated write's change; the result of the systems of record; their dispositions | bound | F-B17; C-B1.7 |
| $O$ | move results: actuated (for the measurement, with nothing written), a declared outcome, stale, cannot be determined, no write | abstract | C-B1.2, C-B1.7, C-B1.10 |
| $\mathcal D$; $d$ | permissible decisions carrying the update's inputs, or finite sets of typed refusals; one | abstract; bound | C-B5.11 |
| $f$; $g$; $W$ | the update map; the policy; the disturbances of one resolution, the world's outside change, which the world model assumes lies in $\mathcal W$, with a disposition | abstract | `gds-core` |

### 1.5 The world-admissible inputs and the rule-admissible inputs

Two admissibilities are kept apart (CON-10). What the world admits from $\xi$, read as what the systems of record afford within the world model's dynamics, is

$$
U^{\circ}(\xi) = \{\, u \in \mathcal U : u = a_y \;\lor\; \big(\mathrm{Aff}_S(a, p) \land (\xi, \delta_{a,p}(\xi)) \in \Upsilon_D\big) \,\},
$$

the moves of action $a$ with parameters $p$ whose systems of record declare the affordance (C-B5.12; C-B1.9) and whose writes the world model's dynamics admit. The conjuncts belong to different layers. $\mathrm{Aff}_S$ and $\delta_{a,p}$ are those of the systems of record: bound, and observed through observation and actuate. Membership in $\Upsilon_D$ is the world model's, a surrogate (section 1.3). The rules, $U_P$, are a third layer, the process's (below). The measurement writes no system of record.

What the rules allow actor $\alpha$ on the belief $\hat x$ is

$$
U_\alpha(\hat x) = U_R(\alpha, \sigma) \cap U_P^{1}(\hat x),
$$

the role factor of section 2.5 and the process factor's first stage below. The rule check filters after it: of $U_\alpha(\hat x)$, only the moves in $U_P(\hat x)$, the process factor's second stage, may actuate. The process factor's first stage, for an ordinary move $u = (a, p, c)$, is

$$
u \in U_P^{1}(\hat x) \iff a \in \mathrm{Aff}_P(\sigma_c) \land \mathrm{Aff}_S(a, p) \land \mathrm{Wr}(a, p) \subseteq \mathrm{Sc}_u \land \forall (\text{MUST}, \varphi) \in \mathrm{guard}(a) : \varphi(\hat x, c) = \top \land \forall (\text{MUST NOT}, \varphi) \in \mathrm{guard}(a) : \varphi(\hat x, c) = \bot .
$$

- A condition that cannot be determined refuses as such (C-K2.8). SHOULD and SHOULD NOT guards define no membership: they give the warnings $\mathrm{Warn}$, which never block (C-P2.5). A SHOULD or SHOULD NOT whose condition cannot be determined also only warns, with its own warning kind, cannot be determined, distinct from a failed SHOULD: it is read neither as met nor as broken (C-K2.8).
- A relaxation is in $U_P^{1}(\hat x)$ when $\varpi \in \mathrm{Pl}_{\sigma_c}$, a rationale is given, $a \in \mathrm{Aff}_P(\sigma_c)$, $\mathrm{Aff}_S(a, p)$ and $\mathrm{Wr}(a, p) \subseteq \mathrm{Sc}_u$ hold, and every MUST and MUST NOT guard holds but those in $\mathrm{cov}(\varpi)$ (C-P2.7). It passes the same checks as an ordinary move, with its place in the name's position (C-B5.13), and only guards are relaxed: affordance and the write scope are not guards (C-P2.5, C-P2.8, C-K2.5). Mission R-5 types a write beyond the stage and step as not admissible, as it types a broken MUST, but that groups the refusal's type, not the guards: the scope is C-K2's declaration for the stage and step, and $\mathrm{cov}(\varpi)$ names guards of the action (C-P2.7).
- $a_y \in U_P^{1}(\hat x)$ always.

The second stage keeps the moves whose estimate passes the rule, where one is declared (section 2.3). An ordinary move or relaxation of action $a$ stays if $a \notin \operatorname{dom}(\mathrm{rule})$ or $\mathrm{rule}(a)$ holds on $\Delta(\hat x, u)$; the measurement always stays, since $\operatorname{dom}(\mathrm{rule}) \subseteq A$. This gives $U_P(\hat x) \subseteq U_P^{1}(\hat x)$, and the moves permissible to $\alpha$ are $U_\alpha(\hat x) \cap U_P(\hat x)$. $U_\alpha$ is the rules' restriction by role and process; the rule is a filter on estimates, kept out of it (12:09).

**The rules only restrict.** Each deployment must satisfy $(\xi, \delta_{a,p}(\xi)) \in \Upsilon_D$ at every state $\xi$, for every action $a$ and parameters $p$ its systems of record afford. That is an obligation on the deployment's writes relative to the world model: the analysis checks it, and no block enforces it. $U_P^{1}$ requires that affordance, which is the declaration of the systems of record and not a belief, read at the resolution through observation. So $U_\alpha(\hat x)$ lies within the affordance of the systems of record for every belief, unconditionally, with $\mathrm{Aff}_S$ as it stands when observation reads; and within $U^{\circ}(\xi)$, the $\Upsilon_D$ part included, only while the deployment's writes keep to $\Upsilon_D$. A change of $\mathrm{Aff}_S$ between that read and the actuation is not covered: the stale test compares positions, tokens and $\mathrm{idx}(y)$ only (section 4.9), and Proposition 3 assumes such a change away. A stale belief may make the rules allow what they would refuse on the world's state, or refuse what they would allow. The stale test refuses the former at actuation (section 4.9); the latter wastes a move (section 6.7). The rules never enlarge what the systems of record afford.

| Object | Type | Tier | Source |
|---|---|---|---|
| $U^{\circ}$ | $X_D \to 2^{\mathcal U}$ | abstract | CON-10; 10:05 |
| $\mathrm{Aff}_S$ | the affordance of the systems of record at the resolution, read through observation: on pairs $(a, p)$ with $a \in A$, $p \in P_a$, to $\mathbb B$ | bound | C-B5.12; C-B1.9 |
| $U_\alpha$; $U_P^{1}$, $U_P$ | rule-admissible moves, by role and the process's first stage; the process factor's two stages | abstract | CON-10; mission R-4, R-16 |
| $\mathrm{Warn}$ | the SHOULD and SHOULD NOT guards that fail or cannot be determined, each with its kind | abstract | C-P2.5; C-K2.8 |
| $\mathbb B$; $\mathbb B_?$ | $\{\top, \bot\}$; with cannot be determined | abstract | C-K2.8; CON-30 |

## 2. Parts and null parts

### 2.1 The parts

The parts are independent components (CON-22). Only the domain and the process are required. Every other part may be null, and the architecture still works: roles, metrics and a ledger are layered in as a real game needs them, never forced (CON-23).

| Part | Declares (concrete) | What it gives | When null |
|---|---|---|---|
| Domain, required | $K$, $X_k$, $\mathrm{DW}$, $K^{\mathrm{der}}$, $\mathrm{in}$, event kinds $E_D$; optionally $K^{\mathrm{ext}}$, $\Upsilon_D$ | the world model and its dynamics (1.1, 1.3) | never null; undeclared dynamics as in 1.3 |
| Process, required | $S$, $S_0$, $Q$, $\Theta$, $A$, $P_a$, $\mathrm{Aff}_P$, $\tau_a$, $\mathcal C$, $\mathrm{guard}$, $\mathrm{Pl}$, $\mathrm{cov}$, event kinds $E_P$ | the laws of motion (1.4) | never null |
| Metric vector | $m$ metrics, each with input names $\mathrm{In}_i$, a conditioning map $\mathrm{cond}_i$ and an acceptable range $\varepsilon_i$; a version | the metrics $L$ (2.3) | $m = 0$: $L$ maps to $\mathbb R^{0}$, there is no $a_y$, $Y_\varnothing = \{\varnothing\}$, and any potential is constant |
| Ledger slot | stores $\mathcal S$; base kinds named, $N_B$; the log map $\mathrm{Log}$ | the ledger rules (2.4) | no store and no rule: $T(e) = \bot$ for every event |
| Roles slot | roles $R$; the mapping $\mu$ from claims to roles | populations and permission (2.5) | folded to one role, $R = \{\mathrm{none}\}$, held by every verified actor; declared with no roles or mapping, it is the empty roles slot (2.5), filled concretely, with the same result |

The minimal game declares only the domain, the process and their coupling C-K2 (section 4.8). Any verified actor may take any afforded action, no metric exists, and byoo persists its record only while a persisting hookup is bound (section 2.4). Its positions-only variant leaves C-K2 null too.

Departure DEP-3. Mission R-1 lists five parts, and allows only an empty metric vector and a one-role roles slot; mission R-9 gives every game a ledger slot. By the ruling of 10:43, every part but the domain and the process may be null.

### 2.2 Couplings and cross terms

A coupling is a declared relation between two parts' symbols, and the only way one part's map reads the other's. Present, it is a cross term layered on the parts. Null, neither map reads the other. A coupling with a null part is null.

| Coupling | Declares (concrete) | Cross term | When null |
|---|---|---|---|
| C-K1 role–process | grants $\Gamma$ | $U_R$ reads action and place names and stages | $U_R(\alpha, \sigma) = \mathcal U$ for every verified $\alpha$ (DEP-4) |
| C-K2 process–domain | $K_\varphi$ for each condition; scopes $\mathrm{Sc}$; each action's writes $\mathrm{Wr}$ (gap G-1) | conditions read $\hat\xi$ on $K_\varphi$, the move's case's records and others' where declared; writes lie within $\mathrm{Sc}$ | conditions read no domain variable; $\mathrm{Wr}$ and every scope are empty, so no action writes |
| C-K3 domain–metric | bindings $\beta_i$ of input names to variables | $L$ reads $\hat\xi$ | $L$ reads no domain variable |
| C-K4 process–metric | the rule map $\mathrm{rule}$; bindings $\beta_i$ of input names to $\sigma$; conditions that read $\mathrm{idx}(y)$ or the values in $y$ | $U_P$ reads $\Delta$; $L$ reads positions (DEP-5); guards read when the metrics were last measured and, where declared, their values (DEP-6) | no action needs an estimate; $L$ reads no position; no guard reads $y$ |
| C-K5 process–ledger | process kinds named, $N_P$, with $\mathrm{Log}$ | $T$ reads process kinds; $\mathrm{Log}$ reads $\sigma$ | no process event is named |
| C-K6 domain–ledger | domain kinds named, $N_D$, with $\mathrm{Log}$ | $T$ reads domain kinds; $\mathrm{Log}$ reads $\hat\xi$ | no domain event is named |

Departure DEP-7. The records refuse a game whose parts need a coupling it lacks: conditions with no C-K2, metrics with no C-K3, and so on (C-K2.2, C-K3.2, C-K4.2, C-K5.2, C-K6.2; matrix check M-2; `logical.md`, which pairs must meet in every game). Here every coupling is optional and its null is the column above, by the directions of 09:05 (couplings are optional, layered on the parts) and 10:43.

The write scope at position $\zeta$ for action $a$ with parameters $p$ is $\mathrm{Sc}(\zeta; a, p) = \mathrm{Sc}(s) \cap \mathrm{Sc}(s, q)$ at $\zeta = (s, q, \vartheta)$, $\mathrm{Sc}(s)$ when the stage has no step, and the scope of $\tau_a(\varnothing, p)$ at $\zeta = \varnothing$ (C-K2.5, C-K2.6; gap G-6). An undeclared scope is empty. For a move $u$ of action $a$ on case $c$, $\mathrm{Sc}_u = \mathrm{Sc}(\sigma_c; a, p)$.

The four pairs domain–role, metric–ledger, metric–role and ledger–role stay structural zeros: no coupling joins them (`coupling-analysis.md` 2.1). The estimate reaches the log through the base's own events (section 2.4), not through a metric–ledger coupling.

**A role reaches the domain only through the process** (CON-13; 08:48). Write $\Gamma^{\ast} \subseteq R \times (A \cup \mathrm{Pl} \cup \{a_y\}) \times S_\varnothing$ for the grants with each stage-free grant expanded to every stage (section 2.5). Since a write outside the scope refuses the whole action, the variables role $r$ can write are

$$
\mathrm{Reach}(r) = \bigcup \{\, \mathrm{Wr}(a, p) : \zeta \in \Sigma_\varnothing,\; a \in \mathrm{Aff}_P(\zeta),\; p \in P_a,\; \mathrm{Wr}(a, p) \subseteq \mathrm{Sc}(\zeta; a, p),\; (r, a, \mathrm{stg}(\zeta)) \in \Gamma^{\ast} \lor \exists\, \varpi \in \mathrm{Pl}_{\zeta} : (r, \varpi, \mathrm{stg}(\zeta)) \in \Gamma^{\ast} \,\}.
$$

It is composed of the grants, the affordances, the writes and the scopes, and none of them declares it. $\mathrm{Reach}^{\ast}(r)$ closes it under derivation: it adds each derived variable $k$ whose inputs $\mathrm{in}(k)$ meet it.

| Object | Type | Tier | Source |
|---|---|---|---|
| $\Gamma$ | subset of $R \times (A \cup \mathrm{Pl} \cup \{a_y\}) \times (S_\varnothing \cup \{\ast\})$ | concrete | C-K1; 10:21 |
| $K_\varphi$; $\mathrm{Sc}$; $\mathrm{Wr}$ | variables a condition reads, as the move's case's records (section 1.1); stage and step to a subset of $K$; action and parameters to a subset of $K$ | concrete | C-K2.3, C-K2.5, C-K2.7 |
| $\beta_i$ | $\mathrm{In}_i \to K \cup \{\sigma\}$ | concrete | C-K3.3; 10:23 |
| $\mathrm{rule}$ | partial map from $A$ to the rule forms $\mathcal R$ | concrete | C-K4.3 |
| $N_P$, $N_D$ | subsets of $E_P$, $E_D$ | concrete | C-K5; C-K6 |
| $\Gamma^{\ast}$ | the expanded grants | abstract | 10:21 |
| $\mathrm{Reach}$, $\mathrm{Reach}^{\ast}$ | role to a subset of $K$ | n/a | `coupling-analysis.md` 2.1 |

### 2.3 The metrics, the estimate and the measurement

The metrics are non-negative surrogates (CON-15). Metric $i$ on a belief is

$$
L_i(\hat x) = \mathrm{cond}_i\big(\ell_i(\hat x \circ \beta_i)\big) \in \mathbb R_{\ge 0},
$$

where the measure $\ell_i$ (C-B2), computed by an oracle, receives each input name's value: $\hat\xi$ at the variable it is bound to, or $\sigma$. Read $\hat x \circ \beta_i$ per case, as $c \mapsto \hat\xi_{c,k}$, with $k$ the variable the name is bound to, or $\sigma$. $L$, $\hat L$ and $\Delta$ are partial maps: undefined where they refuse, on an unobserved input or a malformed or missing measure output; $\tilde x$ is defined on $\mathcal U \setminus \{a_y\}$. $L = (L_1, \ldots, L_m)$ reads $\hat\xi$ and $\sigma$, never $y$. With C-K4's binding null (W-25 absent), the metrics read the held cases only through the observation, which observation forms over the held set it reads on W-50. Each $L_i$ is reported against its acceptable range $\varepsilon_i$ (C-P3.3): metric evaluation, whose fill takes $\varepsilon$, puts with each measured value whether it lies within $\varepsilon_i$, and the decision carries it into its event. The actuation writes the values and the index only, so $y$ holds no flag. A malformed measure output, or one outside $\mathbb R_{\ge 0}$, refuses as malformed; an oracle that cannot evaluate refuses as cannot be determined (F-B29; C-B5.10).

Departure DEP-5. The records let a metric read domain kinds only (C-K3; C-P3.7). By the ruling on OD3 (10:23, Δ-3), it may read the case positions too.

Two computations are held apart (CON-16; 10:27).

- **The estimate** is the metric the state would have after a proposed action, and with it the change in metric conditioned on that action. With $\tilde x(\hat x, u)$ the belief as if $u$ had been actuated ($\hat\xi$ with the values $u$ declares for $\mathrm{Wr}(a, p)$, not the bound change $\delta_{a,p}$, which is known only at actuation; gap G-3; and $\sigma_c$ moved to $\tau_a(\sigma_c, p)$),
  $$
  \hat L(\hat x, u) = L(\tilde x(\hat x, u)) \in \mathbb R_{\ge 0}^{m}, \qquad \Delta(\hat x, u) = \hat L(\hat x, u) - L(\hat x) \in \mathbb R^{m}.
  $$
  It is computed inside the check of an action in $\operatorname{dom}(\mathrm{rule})$ and nowhere else. It writes nothing to $X$. The ledger slot may record it, with the action, as the justification for taking it (section 2.4; CON-20). The rule $\mathrm{rule}(a)$ holds when $\Delta_i \le 0$ for every $i$ (elementwise), when $\nu^{\top} \Delta \le 0$ for declared weights $\nu$ (directional), or always, with the estimate shown (inform only) (C-P3.5). Shown means in the actor's listing before it acts (section 4.10) and in the decision event, which raise events builds from the estimate (W-31); it persists by verbose persistence or a ledger rule (C-K4.7). The reply carries the decision and not $\hat L$ or $\Delta$: no wire takes the estimate to decide or reply (the wire table, 4.3), and a permissible decision holds metrics only for the measurement, $L(\hat x)$. To log an action's estimate without gating the action, a game declares an inform-only rule for it: a choice made here under the direction of 10:28. The as-if state holds the declared values for $\mathrm{Wr}(a, p)$ only. A derived variable stays as observed unless the oracle recomputes it from its inputs. A metric on a derived variable then has an inexact estimate, the game's choice, which section 6.6 shows as residual.
- **The measurement** is the metric of the current state. It is the action $a_y$, proposed on demand and checked like any other: identity, the role check, and the stale test on the measure input values it read. Its actuation writes $y^{+} = (L(\hat x), n)$ and nothing else (section 1.4). Where the game declares a C-K4 condition read (W-20), the process may require it through guards that read whether and when a measurement was actuated, $\mathrm{idx}(y)$: for example, a MUST that some measurement has actuated before a case may be closed. The same read lets a guard read the measured values in $y$, and whether each lies within its acceptable range $\varepsilon_i$, which the condition decides from the values on W-20 and the game's $\varepsilon_i$: for example, close a case only when a metric was last measured within the acceptable range. That is feedback on measured output.

The example is deliberately one the state can evaluate. A rule such as "measured since the case entered its stage" would need each case's stage-entry index, which the state does not hold and no ruling adds. A gate on a metric value is allowed as a coupling, by the chief engineer's ruling of 12:29 (MISSION-2-decisions): it needs a declared C-K4 condition read, and is null by default. The stale test needs nothing new for it, since only a measurement writes $y$, and each sets a new $\mathrm{idx}(y)$. $L$ reads every held case, so $y$ is one vector for the game, not one per case. A per-case gate on a measured value needs a metric component per case, which is the game's choice; the gate then reads that case's component. With game-wide components only, the gate reads the same values for every case.

In control terms the estimate is a prediction one resolution ahead, conditioned on an action, and the measurement is an output sampled from the current state and held. Neither feeds the other: $\hat L$ and $\Delta$ never enter $X$, and $y$ enters $X$ only through an actuation. A game is analysed by both (CON-17; section 6.6).

Departure DEP-8. The records compute metrics only where an action needs an estimate, never as an action, and never write them to state (C-P3.6, C-K4.5, F-B18; mission R-7). By the rulings on OD4 (10:26, 10:27, Δ-12), the measurement is an action whose actuation writes to the shared state.

Departure DEP-6. Under C-K2.3 every named condition reads domain kinds; mission R-4 and G2 have the process's admissibility depend only on the case's stage and step, observed state, affordance and the estimated change, and the mission's Intent keeps the roles slot apart from that state-based admissibility; and C-K2.4, tracing to R-4 and G4, keeps gates off metrics. Here a condition reads $\hat\xi$ on $K_\varphi$ and the positions $\sigma$, every case's included. Under a declared C-K4 condition read, on W-20, it also reads $\mathrm{idx}(y)$, so that the process can state when the measurement must be made (10:26). The positions are readable state, which the metrics read too (OD3, 10:23), and the base restricts only what is ill-formed (12:09). The same read may bring the metric values in $y$. C-K2.4 and C-K4.8 reserve that choice to the chief engineer, and his ruling of 12:29 allows it as a coupling.

| Object | Type | Tier | Source |
|---|---|---|---|
| $m$; $i$ | number of metrics; a metric index | concrete | C-P3.2 |
| $\mathrm{In}_i$; $\mathrm{cond}_i$; $\varepsilon$ | input names; raw output to $\mathbb R_{\ge 0}$; acceptable ranges in $\mathbb R_{\ge 0}^{m}$ | concrete | C-P3.1, C-P3.3, C-P3.7 |
| $\ell_i$ | the measure: input values to a raw output, computed by an oracle | bound | C-B2 |
| $L$ | $\hat X \to \mathbb R_{\ge 0}^{m}$, reading $\hat\xi$ and $\sigma$ only | abstract | CON-15; 10:23 |
| $\tilde x$; $\hat L$; $\Delta$ | the as-if belief; $\hat X \times \mathcal U \to \mathbb R_{\ge 0}^{m}$; $\hat X \times \mathcal U \to \mathbb R^{m}$ | abstract | C-K3.6; CON-16 |
| $\mathcal R$; $\nu$ | rule forms: elementwise, directional, inform only; weights in $\mathbb R_{\ge 0}^{m}$ | abstract; concrete | C-P3.5 |

### 2.4 The raw log, verbose persistence and the ledger rules

byoo's log records what byoo did and observed: moves, checks, decisions, writes and reads. It is not the history of the world, which the systems of record hold and byoo never rebuilds (CON-18; F-B28). It runs in stages (CON-19; 09:53).

1. **The raw log.** Resolution $n$ raises a finite set of events $\mathcal E_n$. Each event $e$ has a kind $\mathrm{kind}(e) \in E = E_P \cup E_D \cup E_B$, a case, the index $n$, the actor $\alpha$ and roles $\rho(\alpha)$, or neither for an unverified request, and a payload. The base raises them always, whatever the game declares. The game declares each kind in $E_P$ and $E_D$ with what raises it and its payload, read from the decision, the move result, the held state after the resolution, the estimate, and the actor and roles (W-35, W-39, W-41, W-31, W-12, W-16). The process's events, of kinds in $E_P$, are raised from an actuation: a stage entry when the case's stage changes, the stage before being the one the decision's state-check verdict relied on; or the actuation of a named action. The domain's events, of kinds in $E_D$, are raised from two sources. One is the actuated writes of byoo's own actions: the game names, with each such kind, the variables whose actuated write raises it, so a write maps to its kind. The other is the outside changes observation's adapters report (W-53; DEP-2): each report carries its kind in $E_D$, and raises one event, with its case and the change as its payload, and neither actor nor roles, since no actor made the change. An event raised from an actuation carries the actor and roles of the action that was actuated. The base's own kinds $E_B$ are decisions, refusals, actuations and the measurement. No check has an event of its own: what the checks found travels inside $d$, and the decision's event carries what $d$ carries. A permissible decision carries the move, the reads its checks relied on, merged across the checks, its warnings, and for the measurement the metrics; a refusal carries its typed refusals, each with the check that raised it, its kinds and declared names, and the stages not evaluated, with their reasons. A permissible decision's reads are not attributed to the check that made them. A base event's payload is what its stage read and wrote: a refusal's, $d$, and the move result where actuate refused; a decision's, $d$, and the estimate where one was computed; an actuation's, the result $o$, the variables written and the position $\sigma^{+}_c$; the measurement's actuation, $y^{+}$.
2. **Verbose persistence.** The base always supports it, through the custodian's persisting hookup, which the deployment's binding fills or leaves unbound. While a persisting hookup is bound, every event of $\mathcal E_n$ is persisted whole, with its full payload, to the deployment's verbose store $\mathcal S_\chi$, the custodian's log. It may run in production, and with no persisting hookup bound it is off, because of volume (CON-21; 10:47, 10:48). Whether a persisting hookup is bound is read off the binding, as the analysis datum of section 6.5 reads it; it is no setting of the deployment.
3. **The ledger rules.** Independent of verbose persistence, the trigger is $T(e) = [\mathrm{kind}(e) \in N_P \cup N_D \cup N_B]$, and the log map gives a triggered event's payload $\mathrm{Log}(e, \sigma, \hat\xi)$. Beyond what the base event carries, it reads $\sigma$ only for kinds named through C-K5 and $\hat\xi$ only for kinds named through C-K6, and it never reads $y$ from the belief; the measurement's $y^{+}$ reaches it only as that event's payload. It reads $\sigma$ as observed before the resolution, since W-44 comes from observation, while an actuation event's payload carries the position after it, $\sigma^{+}_c$. It may include a decision's estimate, which the event carries, as the action's justification (CON-20; 10:28).
4. **The ledger pipeline.** It writes each persisted event as $z_e = (\mathrm{Env}(e), \text{payload})$ and appends it to the partition, by case and time, of each store it goes to. The envelope holds an id from content, the case, the time, the actor and roles, the versions in force, the kind, the content hash $H$ and the provenance (C-B3); a domain event raised from an adapter's report persists with provenance observed, since in the records reported is a participant's report of an act in the world, with evidence (C-B3.2; F-B34; mission R-8). The link to the predecessor's hash is provisional (C-B3.8).

So an event goes to $\mathcal S_\chi$ while a persisting hookup is bound, and to the stores named for it when $T(e) = \top$; an event with neither is not persisted, and the base keeps no raw event beyond its resolution. Every actuation is logged whenever a persisting hookup is bound or a ledger rule names it (Δ-16, as read by OD6). With no persisting hookup bound and no ledger rules, byoo persists nothing, and the writes to the systems of record are the record (10:43). No check reads $\mathcal E_n$ or a store (C-P4.6; F-B28).

Departure DEP-9. WP14b's trigger logged every actuation (09:52, Δ-16); the records log an ordinary actuation only when the ledger rules name it (F-B31; C-P4.1; C-K5.6), and every deviation always (C-P2.7; C-B5.13; C-B5.18; mission R-8; `logical.md` LB6, CN-43 and its R-8 trace; `terms.md`, the Deviation row; `functional.md` F-B34; `architecture/glossary.md`, every actuation; `contracts/adapter.md`, ACE item 6); mission R-9 has byoo log exactly what the ledger rules state. By the rulings on OD6 (10:47, 10:48), the verbose mode persists the raw log and can be turned off (the ruling's sense; read as verbose persistence, off while no persisting hookup is bound), and the ledger rules are independent of it. A deviation is an actuation, and is logged on the same terms. With both off, no actuation or deviation is logged (10:43).

Departure DEP-18. The records' envelope names the base as the actor of the base's own events, and says that no identity was verified where none was (C-B3.1; the actor field of C-B3's envelope; CA-14). Here every event of a resolution names the verified actor whose action the resolution processed, with its roles, the base's own events included; the domain's events raised from adapter reports, and every event of an unverified request, carry neither.

| Object | Type | Tier | Source |
|---|---|---|---|
| $E$; $E_B$ | event kinds; the base's own | abstract | CA 2.4 |
| $E_P$, $E_D$ | the process's and the domain's event kinds, each declared with what raises it and its payload | concrete | C-P2.9; C-P1.5 |
| $\mathfrak E$; $e$; $\mathrm{kind}$ | events; one; its kind | abstract; bound; abstract | C-B3 |
| $\mathcal E_n$ | finite subset of $\mathfrak E$ | bound | 09:53 |
| a persisting hookup is bound; $\mathcal S_\chi$ | $\mathbb B$, read off the binding; the verbose store, the custodian's log | bound | CON-21 |
| $T$ | $\mathfrak E \to \mathbb B$, from the named kinds | abstract | C-P4.1 |
| $N_B$; $\mathrm{Log}$ | subset of $E_B$; event, positions and observation to a payload | concrete | C-P4.2; C-K5.4, C-K6.4 |
| $\mathcal S$ | the stores the ledger rules name, bound by the deployment to backends | concrete | C-P4.3 |
| $\mathrm{Env}$; $H$ | the envelope; the content hash | abstract | C-B3 |
| $z_e$; $Z$ | a persisted entry; every partition's contents | bound | C-B3.6 |

The common operating picture of where every case stands (CON-1) is formed outside the resolution, by readers of the positions $\sigma$, which the deployment holds, and of the stores, whether the verbose store, the ledger slot's stores or the systems of record written. Reporting pipelines are such readers. They read and never write. Nothing they form reaches a check, decide's decision $d$ or the update (section 4.3, rule 8); the players may act on it, and so it informs their moves. So they add no block to the resolution.

### 2.5 Roles, permission assignment and attribution

**Identity at the boundary.** A request carries a credential $\kappa$, most likely a token sent with the message (CON-12). The deployment's authority verifies it and returns the actor $\alpha \in \mathcal A$, an issuer and subject, with claims $\gamma$. The actor's roles are $\rho(\alpha) = \bigcup_{\gamma} \mu(\gamma) \subseteq R$ (C-B4; C-B4.3), except under the empty roles slot below. The credential is never kept, and never appears in a refusal, an event or the log (C-B4.4). A credential that fails verification refuses the action, whatever the roles slot, and that request's events carry no actor and no roles. Identity enters at this one point and nowhere else.

**Permission by role, with grants that may name a stage.** A grant $(r, \iota(u), s) \in \Gamma$ with $s \in S_\varnothing$ allows role $r$ to take the action or place named while the case is at stage $s$; at $\varnothing$, for a start action or the measurement. A grant $(r, \iota(u), \ast)$ names no stage and holds at every stage. $\Gamma^{\ast}$ is $\Gamma$ with each such grant expanded to every $s \in S_\varnothing$. The measurement, which names no case, reads $\varnothing$; for any other move on case $c$, write $\mathrm{stg}(\sigma_c)$. The role factor is

$$
U_R(\alpha, \sigma) = \{\, u \in \mathcal U : \exists\, r \in \rho(\alpha),\; (r, \iota(u), \mathrm{stg}(\sigma_c)) \in \Gamma^{\ast} \,\},
$$

with $\varnothing$ in place of $\mathrm{stg}(\sigma_c)$ for the measurement. It reads the actor's roles, the name and the stage: never the actor, the domain or the measured metrics. So a role reaches the domain only through the process (CON-13). The role and process factors share no side effect, so they may run in either order. A confirm step enters only through the actions afforded at it. A grant names no step (C-K1.4) and the role check reads the action's name (C-B5.8), so $U_R$ admits an action at a confirm step exactly when one of $\alpha$'s roles holds a grant of that action, and the role that holds the step (C-K1.6; LB5) is a role granted an action afforded there. That is gap G-10 read literally.

Departure DEP-10. The records key a grant by the action's name alone (C-K1.1, C-K1.4; C-P5.4, C-P5.5; C-B5.8; F-B14; CA-7, CA-16; `logical.md` CN-28; `terms.md`, the Role check row; `coupling-analysis.md` 2.2, 2.3 and the role-check row of its section 4), and mission R-4, R-16 and G2 have the role check read only the actor's roles, neither check reading the other's inputs (F-B12); the mission's Intent calls the roles slot orthogonal to the process's state-based admissibility. By the ruling on OD1 (10:21, Δ-1), a grant may name a stage, so both factors read it.

**Attribution to the actor.** Every raw event of a verified request carries $\alpha$ and $\rho(\alpha)$, and every persisted envelope carries them (F-B32, F-B34; mission R-8). Permission never reads who the actor is; attribution always names them (CON-11; 09:50). When nothing is persisted, attribution remains only in what the systems of record written record.

**Populations.** Actors with the same $\rho(\alpha)$ are interchangeable to the base: they are one player type (CON-2, CON-11).

**The empty roles slot.** It takes two forms with one result (Δ-2). The empty roles slot is a role part declared with no roles or mapping, together with C-K1 declaring stage-free grants to none, so role assignment and the role check are filled concretely and W-17 is present. A null role part is folded: role assignment gives the constant $\{\mathrm{none}\}$, the role check the constant allowed verdict for every verified actor, and W-17 is absent with C-K1. In either, $R = \{\mathrm{none}\}$ and every verified actor holds $\rho(\alpha) = \{\mathrm{none}\}$ whatever its claims, none included. In the first form $\Gamma = \{\mathrm{none}\} \times (A \cup \mathrm{Pl} \cup \{a_y\}) \times \{\ast\}$; in the second the role check reads no grant. Either way $U_R(\alpha, \sigma) = \mathcal U$ for every verified $\alpha$, and the agents are of one type (CON-14). With roles declared and C-K1 null, the role check takes the same constant allowed verdict, so $U_R = \mathcal U$ even for an actor whose claims map to no role, and the roles sort actors into populations only.

Departure DEP-4. The records require the role–process coupling and refuse an actor whose roles hold no grant (C-K1.2, C-K1.5, C-K1.6; matrix row 2-5 and check M-2; mission R-16), and a roles slot with no role (C-P5.1; `logical.md` 1.3, at least one role; `functional.md` F-C5). By the ruling on OD2 (10:23, Δ-2), the coupling is optional, and an empty roles slot falls back to one role, none.

| Object | Type | Tier | Source |
|---|---|---|---|
| $\kappa$ | a credential, a token | bound | CON-12; C-B4.4 |
| $\mathcal A$; $\alpha$ | actors, verified identities; one | bound | C-B4.3; F-B36 |
| $\gamma$ | a claim or group the authority returns | bound | C-P5.2 |
| $R$; $r$; $\mu$ | roles; one; claim to a subset of $R$ | concrete | C-P5.2 |
| $\rho$ | actor to a subset of $R$, the union of $\mu$ over the actor's claims | abstract | C-B4; F-B36 |
| $\mathrm{none}$ | the one role of a null roles slot | abstract | CON-14; 10:23 |
| $\ast$ | the mark of a grant that names no stage | abstract | 10:21 |
| $U_R$ | actor and positions to a subset of $\mathcal U$ | abstract | C-K1; mission R-16 |

## 3. Couplings and the interconnection matrix

Section 2.2 gives each coupling's declarations and its null. Read as a dependency, a coupling lets one part's map take the other part's symbols as an argument. In one resolution that argument travels on a wire (section 4.3), and the coupling's declarations fill block slots (section 4.2). A coupling adds wires and fills; it never adds a block.

| Coupling | The map, and what it reads of the other part | Fills | Adds | When null (DEP-7) |
|---|---|---|---|---|
| C-K1 role–process | $U_R$ reads names in $A \cup \mathrm{Pl} \cup \{a_y\}$ and the stage $\mathrm{stg}(\sigma_c)$ | role check | W-17 | $U_R(\alpha, \sigma) = \mathcal U$ for every verified $\alpha$ (DEP-4) |
| C-K2 process–domain | $U_P^{1}$ reads $\hat\xi$ on $K_\varphi$; writes are named by $\mathrm{Wr}$ and bounded by $\mathrm{Sc}$ | state check; observation | W-19 | the state check reads no domain variable, and no action writes |
| C-K3 domain–metric | $L$ reads $\hat\xi$ through $\beta_i$ | measure inputs; observation | W-26 | $L$ reads no domain variable |
| C-K4 process–metric | $U_P$ reads $\Delta$ through $\mathrm{rule}$; $L$ reads $\sigma$ through $\beta_i$ (DEP-5); conditions read $\mathrm{idx}(y)$ and, where declared, the values in $y$ and whether each lies within its acceptable range (DEP-6) | rule check; measure inputs; state check | W-29; W-25; W-20 | no estimate is gated; $L$ reads no position; no condition reads $y$ |
| C-K5 process–ledger | $T$ reads the kinds in $N_P$; $\mathrm{Log}$ reads $\sigma$ | ledger rules | W-44 | no process event is named, and $\mathrm{Log}$ reads no position |
| C-K6 domain–ledger | $T$ reads the kinds in $N_D$; $\mathrm{Log}$ reads $\hat\xi$ | ledger rules; observation | W-45 | no domain event is named, and $\mathrm{Log}$ reads no domain variable |

C-K4's three reads are declared separately, and each wire exists only where its own declaration is non-empty. C-K2 is one declaration: W-19 is present exactly when C-K2 is declared, whether by $K_\varphi$, $\mathrm{Sc}$ or $\mathrm{Wr}$. W-53, which carries observation's reports of outside change to raise events, has no coupling: $E_D$ belongs to the domain, a required part, so it is in every game. Whether a domain event is logged stays C-K6's choice, through $N_D$. With a coupling null, the map that would read through it is constant in that argument. That dependence, and nothing else, is the cross term. Each coupling layered on adds one dependence and its wires (09:05).

The interconnection matrix $M$ is symmetric over the five parts, with a one where a coupling joins two present parts. Six entries can be one: domain–process, domain–metric, domain–ledger, process–metric, process–ledger and process–role. The other four are the structural zeros of section 2.2. The minimal game (section 4.8) has only the domain–process one, and its positions-only variant none.

Indirect reach. No wire joins the roles slot to the domain: the role check's only inputs are W-6, W-15 and W-17, and none carries an observation. What a role can change in the domain is composed through the process, as $\mathrm{Reach}(r)$ in section 2.2.

Proposition 1. When C-K1 is declared, the ordinary moves and relaxations of actor $\alpha$ write only variables in $\bigcup_{r \in \rho(\alpha)} \mathrm{Reach}(r)$, and the values they change, derived variables included, lie in $\bigcup_{r \in \rho(\alpha)} \mathrm{Reach}^{\ast}(r)$. Otherwise, with C-K1 null, whether the roles slot is null or roles are declared, they write only variables in $\mathrm{Reach}(\mathrm{none})$, the process's own reach, and change values only in $\mathrm{Reach}^{\ast}(\mathrm{none})$, whatever $\rho(\alpha)$ is, $\varnothing$ included.

Proof. An ordinary move $u = (a, p, c)$ is actuated only if decide allows it, so only if $u \in U_R(\alpha, \sigma) \cap U_P^{1}(\hat x)$. With C-K1 declared, the role factor needs $(r, a, \mathrm{stg}(\sigma_c)) \in \Gamma^{\ast}$ for some $r \in \rho(\alpha)$; with C-K1 null, the role check is the constant allowed verdict (section 2.5), so the role factor constrains nothing, and $\mathrm{Reach}(\mathrm{none})$, read with $\Gamma = \{\mathrm{none}\} \times (A \cup \mathrm{Pl} \cup \{a_y\}) \times \{\ast\}$, takes every afforded action and place. The first stage needs $a \in \mathrm{Aff}_P(\sigma_c)$ and $\mathrm{Wr}(a, p) \subseteq \mathrm{Sc}_u$. A relaxation $(a, p, c, \varpi, \mathrm{why})$ needs, with C-K1 declared, $(r, \varpi, \mathrm{stg}(\sigma_c)) \in \Gamma^{\ast}$, and in either case the same affordance and scope (section 1.5). An actuation changes only $\mathrm{Wr}(a, p)$, and, through their authorities, the derived variables computed from them (C-P1.8). $\square$

The proposition covers actuations. A declared outcome changes $\xi$ as the outcome says (C-B5.15), and the base does not bound that change to $\mathrm{Wr}(a, p)$: a compensated outcome that changes a variable outside it is an exception to the proposition that belongs to the systems of record and not to byoo. The executable specification models no declared outcome.

So a relaxation never writes outside its scope: that is gap G-2 read literally. The measurement writes no domain variable. With the roles slot null, $\mathrm{Reach}(\mathrm{none})$ is every variable an afforded action can write within its scope: the process's own reach. With roles declared and C-K1 null, every actor, one whose claims map to no role included, has that same reach. With C-K2 null, every reach is empty.

## 4. The state transition map

One resolution is the state transition map $h$ (CON-24, CON-25). At index $n$,

$$
x_{n+1} = h\big(x_n, \eta_n, (w_n, \omega_n)\big) = f\big(n,\, x_n,\, g(x_n, \eta_n),\, (w_n, \omega_n)\big),
$$

with the controlled inputs $\eta_n$, a credential and a draft, and the disturbances $(w_n, \omega_n) \in W$, which enter $f$ only (section 1.4). The index $n$, held beside the state, enters $f$ through $y^{+}$; $h$ is read at that index. This section is the contract the executable specification implements (D-5). Its resolution has exactly the blocks of section 4.2, the types and wires of section 4.3, and the wires of section 4.4.

In GDS terms (`gds-core`, `blocks.md`):
- The two BoundaryActions are request, carrying $\eta_n$, and disturbance input, carrying $(w_n, \omega_n)$. Disturbance input carries `gds-core`'s disturbance tag, so its check DST-001 applies: no disturbance reaches a Policy.
- $g$ is the Policies, intake to decide. Two of them read outside systems of record: identify reads the authority, and observation the adapters. They are Policies, not BoundaryActions, because what they answer depends on what is asked, and a BoundaryAction has no inputs.
- $f$ is the two Mechanisms. Actuate, which the systems of record fill, gives $\xi_{n+1}$; advance gives $\sigma_{n+1}$ and $y_{n+1}$ (F-B28; C-B1.7).
- The output map is the ControlActions: the record (section 4.5) and reply. No byoo block reads them; the reply returns to the player, who closes the loop (section 5.2).

The state of the authority, of the adapters and of the systems of record belongs to the bound fills of identify, observation and actuate. So $g$ and $f$, as filled, are bound maps; their forms are the base's (section 1.4).

### 4.1 The order of checks

| Stage | Blocks | Reads | Ends the action when it refuses | Source |
|---|---|---|---|---|
| 1. Intake | intake | the draft; whether its case is held | yes | C-B5.6 |
| 2. Identify | identify, role assignment | the credential, then the claims | yes | C-B5.2; C-B4 |
| 3. Observation | observation | $\sigma$ and $\mathrm{idx}(y)$, and $y$'s values under a C-K4 condition read, exactly; $\hat\xi$, $\mathrm{Aff}_S$ and the outside changes they report, through the adapters | does not refuse; what it cannot read reaches the state check as cannot be determined | C-B5.16; C-B1 |
| 4. Two checks, in either order | role check; state check, the first stage | section 4.2 | no | C-B5.7, C-B5.8 |
| 5. Estimate, the second stage | measure inputs, oracle calls, metric evaluation, rule check | the first stage's verdict; the measure input values | no | C-B5.10 |
| 6. Decide | decide | every verdict; the measurement's metrics | not a check | C-B5.11 |
| 7. Actuate | actuate, advance | the permissible decision, the disturbances and the state | refuses only as stale or cannot be determined | C-B5.14 to C-B5.16 |
| 8. Record | raise events, verbose persistence, ledger rules, ledger pipeline, reply | the resolution's result | not a check | section 2.4; DEP-12 |

The order is the wiring's own: each stage reads an output of the stage before it. Three wires carry only a verdict, to fix the order where no data would. W-3 runs identify after intake. W-13 runs observation after identify, so that no system of record is read before identity passes. W-24 runs the estimate after the first stage, so that no oracle is called for a move the first stage refused. No wire joins the role check to the estimate: the estimate need not wait for it (C-B5.10).

When a stage ends the action, each later block receives none where it would have received that stage's output, and a check that receives none returns not evaluated, with the reason (C-B5.4, C-B5.11). A null-filled check, folded to its constant, is reported the same way after an earlier stage ended the action: not evaluated, not its constant. So is a rule check whose estimate never arrived because an earlier check refused. Actuate then writes nothing. The record runs on every path, after actuate. Reply runs beside the persisting blocks, not after them, so the resolution ends in reply's result and the entries of each persisting block (section 4.5; DEP-12). Stage 5 runs for an action in $\operatorname{dom}(\mathrm{rule})$, and for the measurement without the rule (section 4.6). For any other move its blocks return none and the rule check allows.

Proposition 2. The role check and the state check commute.

Proof. The role check reads only W-6, W-15 and W-17: the move, $\rho(\alpha)$ and the positions, of which it uses $\iota(u)$ and $\mathrm{stg}(\sigma_c)$. The state check reads only W-7 and W-18 to W-21. No wire joins them, and neither is a Mechanism, so neither writes. In either order, or together, they give the same pair of verdicts (C-B5.8). They share the stage, by DEP-10, but no side effect. $\square$

### 4.2 The blocks

A block's tier is that of what fills its slot. It is abstract when the base alone fills it, concrete when a game's declarations fill it, and bound when a deployment's systems of record or settings do. The map a block computes may be an abstract construction over its fill, as $U_P^{1}$ is over the process; the block is still concrete. A port takes its block's tier. The tiers are ordered from the base outward: abstract, concrete, bound. A block may use only types of its own tier or of a tier nearer the base: an abstract block abstract types only, a concrete block abstract and concrete ones, and a bound block any (`model.Tier` checks it). This is the one tier order; sections 4.3 and 5.2 apply it.

A null part shows in one of two ways. A block whose outputs reach the decision or the update cannot be left empty, because a null block may feed only null blocks (the null-feed rule of the executable specification). When its part is null, it takes the null filling: the part's empty declarations, as the null columns of sections 2.1 and 2.2 give them, under which the block outputs a constant. A concrete block's null filling is the game's; a bound block's is the deployment's binding, as oracle calls take the empty family when the metric part is null (`model.Binding`). Folding a null-filled block puts its constant on its outputs, and each consumer takes that constant in place of the wire (the null-feed rule; FR-48). An output with no consumer in a game has no wire: observation's `last`, for example, when W-20 is absent. A block whose part can be null, and whose outputs reach only droppable blocks and the stores, is dropped instead: it leaves the resolution with its wires.

Ports are written `name: Type`; the types and their tiers are in section 4.3.

| Block | GDS role | Tier | Inputs | Outputs | Filled by | When its part is null | Trace |
|---|---|---|---|---|---|---|---|
| request | BoundaryAction | bound | none | `credential: Credential`; `draft: Draft` | the agent, once per action | never null | CON-12, CON-24; C-B5.6 |
| disturbance input | BoundaryAction | bound | none | `disturbance: Disturbance` | the world (its outside change $w$, which the world model assumes lies in $\mathcal W$) and the answering systems of record ($\Omega$) | never null | CON-5, CON-7; F-B23; C-B1.7 |
| intake | Policy | concrete | `draft: Draft`; `held: Held` | `move: Move`; `verdict: Verdict` | the process's $A$ and $P_a$; the deployment's held case ids $C$, read from Held | never null | CON-4, CON-9; C-B5.6 |
| identify | Policy | bound | `credential: Credential`; `after: Verdict` | `actor: Actor`; `verdict: Verdict` | the deployment's authority | never null: verification applies whatever the roles slot | CON-12, CON-14; C-B4; C-B5.2 |
| role assignment | Policy | concrete | `actor: Actor` | `roles: RoleSet` | the roles slot's $\mu$ | null filling: every verified actor holds $\{\mathrm{none}\}$ | CON-11, CON-14; C-P5.2 |
| observation | Policy | bound | `move: Move`; `after: Verdict`; `held: Held`; `world: World` | `positions: Positions`; `observation: Observation`; `last: Measured`; `afforded: Affordance`; `reports: Reports` | the deployment's adapters, reading the variables that $K_\varphi$, $\beta_i$ and $\mathrm{Log}$ name, and reporting the outside changes they see | never null; with no coupling naming a variable, it observes none | CON-6, CON-8; C-B1; C-B5.16 |
| role check | Policy | concrete | `move: Move`; `roles: RoleSet`; `positions: Positions` | `verdict: Verdict` | C-K1's $\Gamma$ | null filling: the constant allowed verdict for every verified actor, so $U_R(\alpha, \sigma) = \mathcal U$, even when $\rho(\alpha) = \varnothing$ (DEP-4) | CON-11, CON-13, CON-14; C-K1; C-B5.8 |
| state check | Policy | concrete | `move: Move`; `positions: Positions`; `observation: Observation`; `last: Measured`; `afforded: Affordance` | `verdict: Verdict` | the process ($\mathrm{Aff}_P$, $\mathcal C$, $\mathrm{guard}$, $\mathrm{Pl}$, $\mathrm{cov}$); C-K2's $K_\varphi$, $\mathrm{Sc}$ and $\mathrm{Wr}$; C-K4's conditions on $y$, with the $\varepsilon_i$ they compare against | never null | CON-9, CON-10; C-P2; C-K2; C-B5.9, C-B5.12 |
| measure inputs | Policy | concrete | `move: Move`; `after: Verdict`; `positions: Positions`; `observation: Observation` | `questions: MeasureInputs` | $\beta_i$ (C-K3, C-K4); for $\tilde x$, $\tau_a$ and the write values $u$ declares (section 2.3) | null filling: no question | CON-15, CON-16; C-K3; C-K4 |
| oracle calls | Policy | bound | `questions: MeasureInputs` | `raw: Measures` | the deployment's oracles, which compute the measures $\ell_i$ | null filling: the empty family | CON-15; C-B2 |
| metric evaluation | Policy | concrete | `raw: Measures` | `estimate: Estimate`; `metrics: MetricVector` | the metric's $\mathrm{cond}_i$ and $\varepsilon$, each metric reported against its $\varepsilon_i$; `metrics` only for $a_y$, `estimate` only for $a \in \operatorname{dom}(\mathrm{rule})$, none otherwise | null filling: none on both | CON-15, CON-16; C-P3.3; F-B29 |
| rule check | Policy | concrete | `move: Move`; `estimate: Estimate` | `verdict: Verdict` | C-K4's $\mathrm{rule}$ and $\nu$ | null filling: $\mathrm{rule}$ is defined nowhere, so it allows | CON-16; C-K4.3; C-P3.5 |
| decide | Policy | abstract | `move: Move`; `intake`, `identity`, `role`, `state` and `rule`, each a Verdict; `metrics: MetricVector` | `decision: Decision` | the base | never null | CON-25; C-B5.11 |
| actuate | Mechanism | bound | `decision: Decision`; `disturbance: Disturbance`; `held: Held`; `world: World` | `move_result: MoveResult`; `world: World` | the deployment's systems of record ($\delta_{a,p}$, $\mathrm{ans}$), under the base's stale test | never null | CON-5, CON-10; C-B5.14; C-B1.7 |
| advance | Mechanism | concrete | `decision: Decision`; `move_result: MoveResult`; `held: Held` | `held: Held` | the process's $\tau_a$ | never null | CON-9, CON-16; C-B5.16 |
| raise events | ControlAction | concrete | `decision: Decision`; `actor: Actor`; `roles: RoleSet`; `estimate: Estimate`; `move_result: MoveResult`; `held_after: Held`; `reports: Reports` | `events: Events` | $E_P$ and $E_D$, each kind with what raises it and its payload, beside the base's $E_B$; $E_P$'s events from an actuation; $E_D$'s from the actuated writes the game maps to them and from observation's reports | never null | CON-18, CON-20; C-B3 |
| verbose persistence | ControlAction | bound | `events: Events` | `entries: Entries` | the deployment's persisting hookup and $\mathcal S_\chi$ | dropped while no persisting hookup is bound | CON-21 |
| ledger rules | ControlAction | concrete | `events: Events`; `positions: Positions`; `observation: Observation` | `payloads: Payloads` | $N_B$ and $\mathrm{Log}$; $N_P$ (C-K5); $N_D$ (C-K6) | dropped with the ledger slot | CON-19, CON-20; C-P4; C-K5; C-K6 |
| ledger pipeline | ControlAction | bound | `payloads: Payloads` | `entries: Entries` | the deployment's stores $\mathcal S$, under the base's $\mathrm{Env}$ and $H$ | dropped with the ledger slot | CON-19; C-B3 |
| reply | ControlAction | abstract | `decision: Decision`; `move_result: MoveResult` | `result: Result` | the base | never null | CON-8; C-B5.11 |

Measure inputs is concrete because $\tilde x$ applies the declared write values: a prediction from the declaration, since the bound change is known only at actuation. A malformed measure output, or one that cannot be determined, comes out on the port metric evaluation was computing. On `estimate`, the rule check takes it as its own verdict's refusal (C-B5.10); on `metrics`, decide does.

Of the twenty blocks, two are abstract, ten concrete and eight bound. By GDS role, two are BoundaryActions, eleven Policies, two Mechanisms and five ControlActions. Only decide and reply are the base's alone. Every other slot needs a game's declaration or a deployment's system of record: the base fixes the form of what fills it, not the fill.

Departure DEP-15. `terms.md` maps the metric vector to GDS's `StateMetric`, and gives Mechanism only to a declared write actuated through an adapter (Δ-15). Here the metrics are computed in Policy blocks, measure inputs, oracle calls and metric evaluation, because they feed decide; and advance, which applies $\tau_a$, is a Mechanism beside actuate. Δ-15 is settled here with Δ-12, by the scope's default.

Departure DEP-16. `terms.md` maps GDS's exogenous signal and BoundaryAction to an observation or an outside change, and its disturbance to outside change only (Δ-17). Here the request is the BoundaryAction; the observation is read inside $g$, by observation, a Policy; and the disturbances are outside change and the dispositions of the systems of record, entering through disturbance input (section 1.4). Δ-17 is settled in the glossary (D-3) by the scope's default.

### 4.3 The data types and the wires

A type is abstract when the base fixes its form, concrete when a game declares it, and bound when a deployment's system of record does. A game does not narrow a port's type: the resolution's ports and their types are the base's, and a filling changes neither (`model.Filling`). What an abstract type carries is drawn from the game's declared sets, such as $X_k$ and $P_a$; a per-game data standard for each wire is left to the logical level (section 7.3). Three types of the resolution are not abstract. Credential is bound: its form is the authority's, so, by the tier order of section 4.2, only bound blocks pass it. Measures and Payloads are concrete: their forms are fixed by the game's $\mathrm{cond}_i$ and $\mathrm{Log}$, so only concrete or bound blocks use them.

| Type | Tier | Carries | Section |
|---|---|---|---|
| Credential | bound | $\kappa$ | 2.5 |
| Draft | abstract | an action's name, a case and parameter values, as sent | 4.1 |
| Move | abstract | $u \in \mathcal U$, well formed | 1.4 |
| Verdict | abstract | allowed, a finite set of typed refusals, or not evaluated with its reason; with $\mathrm{Warn}$ and the reads the check relied on (positions, tokens and $\mathrm{idx}(y)$) | 4.7 |
| Actor | abstract | $\alpha$ with its claims $\gamma$ | 2.5 |
| RoleSet | abstract | $\rho(\alpha) \subseteq R$ | 2.5 |
| Positions | abstract | $\sigma \in \Sigma_\varnothing^{\,C}$ | 1.4 |
| Observation | abstract | $\hat\xi \in \hat X_D$, each value with its token, source and time | 1.1 |
| Measured | abstract | $\mathrm{idx}(y) \in \mathbb N \cup \{\varnothing\}$, and the values in $y$ where a C-K4 condition reads them | 1.2 |
| Affordance | abstract | $\mathrm{Aff}_S(a, p) \in \mathbb B$ | 1.5 |
| Reports | abstract | the outside changes the adapters report with this observation, each with its kind in $E_D$, its case and the change | 1.3 |
| MeasureInputs | abstract | each metric's input values on $\hat x$, and on $\tilde x$ for an estimate, with their tokens | 2.3 |
| Measures | concrete | each oracle's raw output, in the domain of $\mathrm{cond}_i$ | 2.3 |
| Estimate | abstract | $\hat L$ and $\Delta$ with the reads; a refusal; or none | 2.3 |
| MetricVector | abstract | $L(\hat x) \in \mathbb R_{\ge 0}^{m}$, each value with whether it lies within $\varepsilon_i$, with the reads; a refusal; or none | 2.3 |
| Decision | abstract | $d \in \mathcal D$ | 1.4 |
| Disturbance | abstract | $(w, \omega) \in W$ | 1.4 |
| World | abstract | $\xi \in X_D$, as the systems of record hold it | 1.1 |
| Held | abstract | $(\sigma, y, n) \in \Sigma_\varnothing^{\,C} \times Y_\varnothing \times \mathbb N$, as the deployment holds them; advance increments $n$ | 1.2 |
| MoveResult | abstract | $o \in O$, or none when $d$ is a refusal | 1.4 |
| Result | abstract | $d$ with the move result, $o$ or none, in the typed result or refusal reply forms; the caller receives it with the entries (DEP-12) | 4.5 |
| Events | abstract | $\mathcal E_n$ | 2.4 |
| Payloads | concrete | each triggered event with its payload $\mathrm{Log}(e, \sigma, \hat\xi)$ and its stores | 2.4 |
| Entries | abstract | the persisted entries $z_e$, with the append's outcome | 2.4 |

The table holds the resolution's types. One more type, Listing, is n/a: it lies outside section 4's resolution. It carries one actor's listing $\Lambda_{n'}^\alpha$ to the player, in the closed loop of section 5.2.

The wiring rules:
1. A wire runs from an output port to an input port, and its source type is the target type or a subtype of it. At most one wire feeds an input port; an output port may feed several.
2. A wire marked with a coupling exists exactly when that coupling's declaration is non-empty (section 3; DEP-7); W-19, for instance, exactly when C-K2 is declared. Every other wire exists in every game, but leaves with a dropped block.
3. The credential travels on W-1 alone, into identify: identity enters at one point (CON-12). The actor travels to role assignment and, for attribution only, to raise events. No check reads it (CON-11).
4. The role check's inputs are W-6, W-15 and W-17 only. No observation and no measured metric reaches it (CON-13).
5. No measured metric value reaches a check except through a declared C-K4 condition read, on W-20 into the state check (12:29; C-K2.4, C-K4.8). Of the blocks that read Held, intake uses only which cases are held, observation passes on only $\sigma$ and $\mathrm{idx}(y)$, and $y$'s values under that read, actuate uses only $\sigma$ and $\mathrm{idx}(y)$, for the stale test, raise events reads it only to form payloads, and advance carries $y$ forward and increments $n$.
6. The estimate reaches only the rule check and raise events. $L(\hat x)$ reaches decide, and through the permissible decision into advance, only for the measurement, so no check sees it (section 2.3).
7. The disturbance enters actuate alone (section 1.4; DST-001, by the disturbance tag). World is read only by observation and actuate, both bound: no block the base or a game fills sees $\xi$ (CON-5).
8. A ControlAction feeds only ControlActions: no check and no update reads the record (C-P4.6; F-B28).
9. Inside a resolution the wires are acyclic. The only wires across resolutions are those of section 4.4 (R-6).

| Id | Source port | Target port | Type | Present |
|---|---|---|---|---|
| W-1 | `request.credential` | `identify.credential` | Credential | always |
| W-2 | `request.draft` | `intake.draft` | Draft | always |
| W-3 | `intake.verdict` | `identify.after` | Verdict | always |
| W-4 | `intake.verdict` | `decide.intake` | Verdict | always |
| W-5 | `intake.move` | `observation.move` | Move | always |
| W-6 | `intake.move` | `role check.move` | Move | always |
| W-7 | `intake.move` | `state check.move` | Move | always |
| W-8 | `intake.move` | `measure inputs.move` | Move | always |
| W-9 | `intake.move` | `rule check.move` | Move | always |
| W-10 | `intake.move` | `decide.move` | Move | always |
| W-11 | `identify.actor` | `role assignment.actor` | Actor | always |
| W-12 | `identify.actor` | `raise events.actor` | Actor | always |
| W-13 | `identify.verdict` | `observation.after` | Verdict | always |
| W-14 | `identify.verdict` | `decide.identity` | Verdict | always |
| W-15 | `role assignment.roles` | `role check.roles` | RoleSet | always |
| W-16 | `role assignment.roles` | `raise events.roles` | RoleSet | always |
| W-17 | `observation.positions` | `role check.positions` | Positions | C-K1 |
| W-18 | `observation.positions` | `state check.positions` | Positions | always |
| W-19 | `observation.observation` | `state check.observation` | Observation | C-K2 |
| W-20 | `observation.last` | `state check.last` | Measured | C-K4, a condition on $y$ |
| W-21 | `observation.afforded` | `state check.afforded` | Affordance | always |
| W-22 | `role check.verdict` | `decide.role` | Verdict | always |
| W-23 | `state check.verdict` | `decide.state` | Verdict | always |
| W-24 | `state check.verdict` | `measure inputs.after` | Verdict | always |
| W-25 | `observation.positions` | `measure inputs.positions` | Positions | C-K4, a binding to $\sigma$ |
| W-26 | `observation.observation` | `measure inputs.observation` | Observation | C-K3 |
| W-27 | `measure inputs.questions` | `oracle calls.questions` | MeasureInputs | always |
| W-28 | `oracle calls.raw` | `metric evaluation.raw` | Measures | always |
| W-29 | `metric evaluation.estimate` | `rule check.estimate` | Estimate | C-K4, a rule |
| W-30 | `metric evaluation.metrics` | `decide.metrics` | MetricVector | always |
| W-31 | `metric evaluation.estimate` | `raise events.estimate` | Estimate | always |
| W-32 | `rule check.verdict` | `decide.rule` | Verdict | always |
| W-33 | `decide.decision` | `actuate.decision` | Decision | always |
| W-34 | `decide.decision` | `advance.decision` | Decision | always |
| W-35 | `decide.decision` | `raise events.decision` | Decision | always |
| W-36 | `decide.decision` | `reply.decision` | Decision | always |
| W-37 | `disturbance input.disturbance` | `actuate.disturbance` | Disturbance | always |
| W-38 | `actuate.move_result` | `advance.move_result` | MoveResult | always |
| W-39 | `actuate.move_result` | `raise events.move_result` | MoveResult | always |
| W-40 | `actuate.move_result` | `reply.move_result` | MoveResult | always |
| W-41 | `advance.held` | `raise events.held_after` | Held | always |
| W-42 | `raise events.events` | `verbose persistence.events` | Events | with its target |
| W-43 | `raise events.events` | `ledger rules.events` | Events | with its target |
| W-44 | `observation.positions` | `ledger rules.positions` | Positions | C-K5 |
| W-45 | `observation.observation` | `ledger rules.observation` | Observation | C-K6 |
| W-46 | `ledger rules.payloads` | `ledger pipeline.payloads` | Payloads | with its target |
| W-53 | `observation.reports` | `raise events.reports` | Reports | always |

The resolution has 47 wires inside it: 36 in every game, eight with a coupling (W-17, W-19, W-20, W-25, W-26, W-29, W-44 and W-45) and three with a droppable target (W-42, W-43 and W-46). A wire that has a coupling and also runs into a droppable block, as W-44 and W-45 do, counts as coupled. W-53 was added after section 4.4's cross-resolution wires were numbered, so it is numbered after them, though it lies inside the resolution. Every input port is fed, by a wire or by the constant of a folded block (section 4.2), except where a coupling is null, and the block's map is then constant in that input. An output port may have no wire.

### 4.4 The cross-resolution wires

| Id | Name | Source port | Target port | Type |
|---|---|---|---|---|
| W-47 | world | `actuate.world` | `observation.world` | World |
| W-48 | world | `actuate.world` | `actuate.world` | World |
| W-49 | held | `advance.held` | `intake.held` | Held |
| W-50 | held | `advance.held` | `observation.held` | Held |
| W-51 | held | `advance.held` | `actuate.held` | Held |
| W-52 | held | `advance.held` | `advance.held` | Held |

Together they carry $x_{n+1} = (\xi_{n+1}, \sigma_{n+1}, y_{n+1})$, with the held index, into the next resolution: the temporal loop on $X$. The world loop is that of the systems of record, and only bound blocks read it; the held loop is the deployment's (section 1.2).

Nothing else crosses a resolution. The raw log is not carried: the base keeps no event beyond its resolution (section 2.4). The store state is not carried either. No check reads a store (C-P4.6), so the stores are outside the game, and the ledger pipeline, which the deployment's stores fill, reads any predecessor link it needs from its own store (C-B3.8, provisional). With every resolution acyclic and only these two named loops across resolutions, the unrolled trajectory is acyclic (R-6; `gds-core` G-006 with a temporal loop).

### 4.5 Verbose persistence and the ledger pipeline

Raise events runs on every path, and raises $\mathcal E_n$ whatever the game declares (section 2.4): the process's events from an actuation, a stage entry or a named action's actuation (W-35, W-41); the domain's events from the actuated writes the game maps to their kinds (W-35, W-39) and from the outside changes observation reports on W-53, each with its kind. When an earlier stage has ended the action, observation reads no system of record, as W-13 orders, so it reports nothing, and an outside change is reported at the adapters' next look. Two chains may persist it, one for verbose persistence and one for the ledger rules.
- Verbose persistence, bound, persists every event whole to $\mathcal S_\chi$. Whether a persisting hookup is bound in the deployment's binding decides whether it is in the resolution at all: with none bound it is off. It may run in production (CON-21).
- Ledger rules, concrete, apply $T$ and $\mathrm{Log}$, and pass each triggered event with its payload to the ledger pipeline. The pipeline, bound, forms $z_e$ with the envelope and hash and appends it to the deployment's stores (C-B3). Ledger rules read $\sigma$ only on W-44 (C-K5) and $\hat\xi$ only on W-45 (C-K6). No wire brings them Held or Measured, so they never read $y$.

The two chains are separate because a dropped block may feed only dropped blocks, and verbose persistence and the ledger slot are independent (section 2.4). With no persisting hookup bound and no ledger slot, both chains are dropped.

The estimate reaches raise events on W-31, so the decision's event carries it, and a ledger rule may record it as the action's justification (CON-20; 10:28), for an action with a rule (section 2.3).

The resolution's outputs are reply's `result` together with the `entries` of verbose persistence and of the ledger pipeline, where each is in the resolution. At the logical level the adapter gathers them into what the caller receives. A store that cannot be reached gives cannot be determined on its `entries`, beside a result that says the action actuated.

Departure DEP-12. C-B5.18 makes logging the last step of every path, with the actuated result carrying the log outcome. Here reply forms the result beside the persisting blocks, not after them, because a droppable block may not feed reply (the null-feed rule; 10:43). The caller still receives the log outcome, beside the result.

### 4.6 The measurement action

The measurement $a_y$ is a move like any other (section 2.3). It takes the same blocks, which treat it as follows.

| Block | For the measurement |
|---|---|
| intake | well formed; it names no case, so no case need be held |
| identify, role assignment | as for any move |
| role check | needs a grant of $a_y$ at $\varnothing$ or $\ast$ |
| observation | reads the measure inputs' variables, with their tokens; the affordance is $\top$, since it writes no system of record |
| state check | allows: $a_y \in U_P^{1}(\hat x)$ always (section 1.5) |
| measure inputs | questions on $\hat x$ only; no as-if belief |
| oracle calls, metric evaluation | $L(\hat x)$ on `metrics`, or malformed measure output, or cannot be determined, which decide reports; none on `estimate` |
| rule check | allows, since $a_y \notin \operatorname{dom}(\mathrm{rule})$ |
| decide | the permissible decision carries $L(\hat x)$ and the reads |
| actuate | the stale test on those reads; no write, so $\xi^{+} = w(\xi)$; the result is actuated |
| advance | $y^{+} = (L(\hat x), n)$; no position moves |
| raise events | a measurement event, of a kind in $E_B$, belonging to no case, carrying $y^{+}$ |

Two facts are structural. Metric values enter $y$ on this path alone: W-30 into decide, and the permissible decision into advance. And no wire carries an Estimate to decide, actuate or advance. So the estimate and the measurement never feed each other (section 2.3; 10:27): a prediction is never written as a measured value. This does not keep forecasts from affecting decisions. The rule check's verdict on $\Delta$ reaches decide, and the actor's listing carries the estimate into its next move (section 4.10): the players are part of the loop. Where the event of no case is partitioned is open in the records (C-B3).

Departure DEP-20. Mission R-9, F-B32 and C-B3.7 partition every logged event by case and time. The measurement names no case, so its event belongs to none (10:26); where it is partitioned is left to the logical level (section 7.3).

### 4.7 Refusals

| Refusal | Raised by | Ends the action | Source |
|---|---|---|---|
| conformance finding: a malformed draft, an undeclared action, a case not held, a start action's included | intake | yes | C-B5.6; DEP-19 |
| credential not verified; authority unreachable, as cannot be determined | identify | yes | C-B5.2 |
| not permissible to the role | role check | no | C-B5.8 |
| not afforded; not admissible, by a MUST or MUST NOT guard or a write beyond the scope; cannot be determined, including a position the deployment cannot establish | state check | no | C-B5.9, C-B5.12, C-B5.16 |
| improvement rule broken | rule check | no | C-B5.10 |
| malformed measure output; cannot be determined; code failure | metric evaluation, from the oracle calls | no | C-B5.10; F-B29 |
| stale; cannot be determined; writes already actuated stand (1.4, 4.9) | actuate | after the decision | C-B5.14 |

Each check returns a Verdict. Decide allows only if every check that ran allows. Otherwise $d$ is the set of refusals in the fixed order intake, identify, role check, state check, rule check, then the metrics' refusal, with each stage that did not run named as not evaluated, with the reason, a folded constant check included, and a rule check whose estimate never arrived because an earlier check refused (C-B5.11). Warnings travel with a permissible decision. A refusal names the check, the kinds and the declared names, never a value or the credential (C-B5.6; C-B4.4). A refusal at actuate leaves $\sigma$ and $y$ as they were, and $\xi^{+} = w(\xi)$, with any writes already actuated standing (sections 1.4 and 4.9). A declared outcome, deferred, staged or compensated, is not a refusal (C-B5.15). The result reply returns is $d$ with the move result.

These are refusals of moves, at run time. A game itself is refused only when it is ill-formed: a type, wire or tier that does not match, a cycle inside a resolution, or a filling that disagrees with the definition of null (section 4.2). The reference architecture is more expressive than the set of useful models (CON-31; 12:09). An unsatisfiable guard, a grant to a role no one holds, an unreachable stage, a metric unrelated to any goal, a rising potential or a deadlock all build, verify and run. Whether a game is a good game is for analysis (section 6), never a refusal.

Departure DEP-17. The records refuse at assembly some games that are well formed: a deviation place or confirm step with no grant (C-K1.6), a roles slot with no role (C-P5.1; DEP-4), a condition with no kinds (C-K2.3), which the minimal game admits (section 4.8), and a missing coupling (DEP-7). Here only an ill-formed game is refused, and the analysis data of section 6.5 and the conditions of section 6.7 are diagnostics, never admission rules (12:09; CON-31).

### 4.8 The minimal game

The minimal game declares only the domain, the process and C-K2 (section 2.1). Its resolution is the resolution of section 4.2 with:
- dropped: ledger rules and the ledger pipeline, and verbose persistence while no persisting hookup is bound;
- null-filled, each with a constant output: role assignment ($\{\mathrm{none}\}$); role check (allowed, for every verified actor); measure inputs, oracle calls and metric evaluation (none, since $m = 0$); rule check (allowed);
- removed: W-17, W-20, W-25, W-26 and W-29, the wires of the null couplings C-K1, C-K3 and C-K4; W-43 to W-46, with the dropped ledger blocks; and W-42 while no persisting hookup is bound.

No measurement exists, since $m = 0$. Folding the null-filled blocks into their constants, which their consumers take (section 4.2), gives the reduced resolution: request, disturbance input, intake, identify, observation, state check, decide, actuate, advance, raise events and reply, with verbose persistence while a persisting hookup is bound. Its wires are W-1 to W-5, W-7, W-10, W-12 to W-14, W-18, W-19, W-21, W-23, W-33 to W-41, W-53, W-42 while a persisting hookup is bound, and the six cross-resolution wires. It is the domain with the process as its one check. The positions-only variant also removes W-19: the state check reads no domain variable, and no action writes. By default it also drops its guards, and is then the pure positions process. A variant may keep them. With C-K2 null, $K_\varphi = \varnothing$ for every condition, so a kept condition that reads $\hat\xi$ reads the empty observation and gives cannot be determined: a MUST on it refuses, and a SHOULD on it warns. That is a bad game, and it builds and runs (CON-31; 12:09).

### 4.9 The trajectory and interleaving

A trajectory is $(x_n)$ for given moves and disturbances: the resolution unrolled along the cross-resolution wires. byoo neither holds nor rebuilds it (F-B28). It holds $\sigma$ and $y$, and its record when one is kept.

Cases are coordinates of $\sigma$. They share only $\xi$, and the conditions and metrics that read positions (section 1.2). Conditions that read $y$ join every case to the last measurement as well.

The resolution is atomic at index $n$. In a running deployment, two moves' checks may run before either is actuated, so the interleaved resolution is $x_{n+1} = f\big(x_n,\, g(x_{n'}, \eta_n),\, (w_n, \omega_n)\big)$ with $n' \le n$: the checks read the state at $n'$, as the listing $\Lambda_{n'}^\alpha$ of section 4.10 does, and the update applies at $n$. The stale test makes that harmless for single writes.

Proposition 3. Take an execution in which the checks and actuations of several moves interleave. Suppose each actuation makes at most one write, and is conditional on every token, position and measurement index its checks and estimate read, including whatever its change reads outside its writes (section 1.4). Here what the checks and estimate read includes the measurement's metric reads. Suppose also that the oracles, the authority and observation's adapters give the same answer to the same input; that no check reads an observation's time or source; that $\mathrm{Aff}_S$ does not change between a check and its actuation; and that no declared outcome occurs, or its change to $\xi$ is counted as outside change at its index. Then the execution gives the same actuated writes, positions and measured metrics as the serial execution of its actuated moves, in actuation order, under the same outside changes and dispositions, with the index $n$ compared up to the renumbering of the refused resolutions.

Proof. Order the actuated moves by actuation. A move is actuated only if what its checks and estimate read is unchanged at actuation. So its checks, evaluated at actuation, read the same arguments and give the same verdicts: each check is a function of its input wires alone (Proposition 2's argument). Refused moves move neither $\sigma$ nor $y$, and change $\xi$ only by outside change, which a declared outcome's change joins by premise. $\square$

The index $n$ is fixed at actuation (section 1.4), so the measured metrics follow actuation order. A run of two interleaved actuations against their serial run checks it (`test_example_minimal.py::test_proposition_3_two_interleaved_actuations_match_the_serial_run_of_the_actuated_moves`).

Departure DEP-11. The stale test of C-B5.14 asks that the case's position and each observed token still hold at actuation. Here it asks the same of every position and of the measurement index a check or the estimate read, and compares the tokens after the resolution's outside change, $w(\xi)$, so that an outside change after the reads refuses the action as stale and is never overwritten (F-B23). A condition or metric may read any case's position (DEP-5, DEP-6; 10:23), and a condition may read $\mathrm{idx}(y)$ (10:26). Without the wider test, Proposition 3 fails for such games.

Several writes. The records add no atomicity across systems of record (C-B5.15). An action with several writes may have one actuated and the next be declined or go stale. Read literally, gap G-9 has one answer: the position moves only at an actuation, never at a refusal (C-B5.16), so $\sigma_c$ moves only when every write is actuated; a stale or undeterminable write refuses the action, a declined one leaves its declared outcome, and the writes already actuated stand (C-B5.15). Proposition 3 is still stated for single writes, since what a refused action left written is not the result of any serial execution of actuated moves.

### 4.10 The information set

No agent sees the state. Before acting it may read its listing $\Lambda_n^\alpha$. For each running case this has a row for each action its roles hold, or every afforded action when the roles slot is null, with the first stage's verdict, its reasons and warnings, and the estimate where $\mathrm{rule}(a)$ is defined (C-B5.3). A row is computed by the act's own blocks, intake to rule check, and stops before decide. It actuates nothing, raises no event of the action, and gives the act's verdicts on the same state (C-B5.4). Which parameters a row is evaluated for is gap G-11.

The listing an agent acts on may be stale: a move processed at index $n$ rests on $\Lambda_{n'}^\alpha$ for some $n' \le n$ (CON-8). In between, other actuations and outside change may move the state. The stale test refuses an act whose checks read a state that no longer holds, but it compares only what that act's own checks read (section 4.9).

An estimate is an expectation, not an outcome. The change it predicts may differ from the change later measured, through outside change, other agents' actuations in between, a declared outcome in place of a write, or error in the as-if belief or the oracle. The difference is seen only when a measurement is actuated (section 4.6), and nothing in the resolution reconciles the two. The game is analysed by both in section 6.6.

## 5. The influence diagram and the resolution DAG

The resolution of section 4 is a computation DAG: its blocks are nodes and its wires arcs. The influence diagram $\mathcal G$ draws the same resolution as a decision problem of several agents (Koller and Milch, *Games and Economic Behavior* 45, 2003). Its nodes are the resolution's variables. This section lists them, closes the loop through the agents, and maps each node to a block, so that each arc of $\mathcal G$ is a path of wires (R-9; 09:05, 09:40).

The diagram is drawn at the grain of the resolution's ports, one slice per index $n$, unrolled over indices. Arcs are structural: an arc exists when the game's declarations let the target read the source for some action and parameters, not only for the action taken. An arc exists exactly when one of its paths survives, judged by declaration: a wire marked with a coupling declaration survives when that declaration's content is non-empty, as section 4.3's rule 2 has it. A node whose block is dropped or null-filled leaves with its arcs. Two plates repeat nodes: the actor plate, over $\mathcal A$, and the metric plate, over $i = 1, \ldots, m$, which is empty when $m = 0$.

A finer diagram, with one node per state variable as WP14b drew it, refines N-10, N-20 and N-21 below and maps into the same wires. Derivations stay inside the systems of record behind actuate (C-P1.8).

### 5.1 Chance nodes, decision nodes, deterministic nodes and utility nodes

- **Chance nodes** are what neither an agent nor a block of byoo chooses: the initial state $x_0$, the disturbances $w_n$ and $\omega_n$, and the arrival order $\psi_n$, which actor's move the base processes at index $n$ (section 4.9).
- A **decision node** is one actor's move, $u_n^\alpha \in \mathcal U \cup \{\varnothing\}$, owned by that actor, where $\varnothing$ is no move. Its parents are the actor's history of listings and results (section 5.2). A $\varnothing$ decision is never processed: $n$ counts the actions the base processes (CON-24), so the arrival order selects only actors who propose.
- **Deterministic nodes** are the checks, the update, the metrics and the log payloads and the log entries. Each is a function of its parents, computed by one block.
- **Utility nodes** are the metric components of the state after the resolution, $L_i(\mathrm{ex}(x_{n+1}))$. The exact belief map $\mathrm{ex} : X \to \hat X$ observes every variable of $\xi$ at its current value and token, with $\sigma$ and $y$ as held. byoo never computes $\mathrm{ex}(x)$, which needs $\xi$ (CON-5); an analysis uses it. Every player shares every utility node (section 6.4).

In slice $n$, the state carried in is $\xi_n$, node N-20 of slice $n-1$, and $(\sigma_n, y_n)$, node N-21 of slice $n-1$. Below, N-20⁻ and N-21⁻ name those nodes of the slice before. In slice 0, each arc from N-20⁻ or N-21⁻ is an arc from N-1, on the same wire, which the initial condition feeds.

| Node | Variable | Kind | Plate | Block ($\mathrm{blk}$) | Port |
|---|---|---|---|---|---|
| N-1 | $x_0$, the initial state | chance, slice 0 only | | initial condition (5.2) | world; held |
| N-2 | $w_n$, outside change | chance | | disturbance input | `disturbance` |
| N-3 | $\omega_n$, the disposition of the systems of record | chance | | disturbance input | `disturbance` |
| N-4 | $\psi_n$, the arrival order | chance | | request | `credential`; `draft` |
| N-5 | $\Lambda_n^\alpha$, the listing | deterministic | actor | listing evaluation (5.2) | `listing` |
| N-6 | $u_n^\alpha$, the actor's move | decision, owned by $\alpha$ | actor | request | `draft` |
| N-7 | $u_n$, the move processed, with intake's verdict | deterministic | | intake | `move`; `verdict` |
| N-8 | $\alpha_n$, the actor, with identify's verdict | deterministic; chance if the authority is not a function of its inputs | | identify | `actor`; `verdict` |
| N-9 | $\rho(\alpha_n)$ | deterministic | | role assignment | `roles` |
| N-10 | $\hat x_n$, with $\mathrm{Aff}_S$; `last` carries $\mathrm{idx}(y)$, and the measured values under a C-K4 condition read (12:29); `reports`, the outside changes the adapters report | deterministic; chance if the adapters are not a function of their inputs | | observation | `positions`; `observation`; `last`; `afforded`; `reports` |
| N-11 | the role verdict | deterministic | | role check | `verdict` |
| N-12 | the first stage's verdict, with $\mathrm{Warn}$ | deterministic | | state check | `verdict` |
| N-13 | the measure questions | deterministic | | measure inputs | `questions` |
| N-14 | the raw measure outputs | deterministic; chance if an oracle is not a function of its inputs | | oracle calls | `raw` |
| N-15 | the estimate $\hat L$ and $\Delta(\hat x_n, u_n)$ | deterministic | | metric evaluation | `estimate` |
| N-16 | the metrics $L(\hat x_n)$, for the measurement | deterministic | | metric evaluation | `metrics` |
| N-17 | the rule verdict | deterministic | | rule check | `verdict` |
| N-18 | $d_n$ | deterministic | | decide | `decision` |
| N-19 | $o_n$ | deterministic | | actuate | `move_result` |
| N-20 | $\xi_{n+1}$ | deterministic | | actuate | `world` |
| N-21 | $(\sigma_{n+1}, y_{n+1})$ | deterministic | | advance | `held` |
| N-22 | $\mathcal E_n$ | deterministic | | raise events | `events` |
| N-23 | the verbose entries | deterministic | | verbose persistence | `entries` |
| N-24 | the log payloads | deterministic | | ledger rules | `payloads` |
| N-25 | the log entries $z_e$ | deterministic | | ledger pipeline | `entries` |
| N-26 | the result | deterministic | | reply | `result` |
| N-27 | $L_i(\mathrm{ex}(x_{n+1}))$ | utility, shared by every player | metric | metric evaluation of slice $n+1$ | `metrics` |

A slice has $23 + 2|\mathcal A| + m$ nodes: 3 chance, $|\mathcal A|$ decision, $20 + |\mathcal A|$ deterministic and $m$ utility nodes; slice 0 adds N-1. Without plates, that is 26 node templates per slice and N-1.

The utility node of slice $n$ maps to the metric evaluation of slice $n+1$. That is the block a measurement of $x_{n+1}$ passes through (section 4.6). The map is structural: the block computes the value only when the next move is the measurement. It then computes $L(\hat x_{n+1})$, which equals the utility $L(\mathrm{ex}(x_{n+1}))$ when the observer is faithful on the metrics' inputs (section 6.5).

### 5.2 Information arcs and the closed loop

An information arc runs into a decision node. The parents of $u_n^\alpha$ are the actor's history: listings $\Lambda_{n'}^\alpha$ with $n' \le n$ (section 4.10), and the results of its own earlier moves (CON-8). A strategy without memory reads one listing. No decision node has as parent the state, another actor's decision or a node of a later slice. So agents choose without seeing one another's simultaneous choices, on information that may be stale (09:40).

In section 4's resolution, request is a BoundaryAction with no inputs. The agents are outside the resolution, and an information arc has no wire. The loop closes through the players, across resolutions: byoo holds no strategy. Real players close it in operation; modelled strategies and a modelled world close it in the analysis and in the examples' runs. Drawing the loop changes nothing in section 4's resolution, which the executable specification implements (D-5). It adds:

- **listing evaluation**, a Policy on the actor plate, one per index. It composes the act's blocks intake to rule check, runs them for every candidate row on the state carried in, and stops before decide (section 4.10; C-B5.3, C-B5.4). It holds the actor's credential and outputs `listing: Listing`, carrying $\Lambda_{n'}^\alpha$. Its tier is bound, the tier farthest from the base among the blocks it composes (section 4.2).
- **request, refilled**, a Policy with an input `listing_α: Listing` and an input `result_α: Result` per actor and per index read, so that one wire feeds each port. The strategies $\pi_\alpha$ and the arrival order $\psi$ fill it (section 6.2). Its outputs are section 4's. Its tier is n/a: byoo never holds a strategy.
- **the initial condition**, a source carrying $x_0$ into resolution 0 on the world and held carries.

| Id | Source port | Target port | Type |
|---|---|---|---|
| CL-1 | `advance.held`, index $n'-1$ | `listing evaluation.held`, index $n'$ | Held |
| CL-2 | `actuate.world`, index $n'-1$ | `listing evaluation.world`, index $n'$ | World |
| CL-3 | `listing evaluation.listing`, index $n'$, actor $\alpha$ | `request.listing_α`, index $n \ge n'$ | Listing |
| CL-4 | `reply.result`, index $n''$ with $\psi_{n''} = \alpha$ | `request.result_α`, index $n > n''$ | Result |

At index 0 the initial condition feeds CL-1, CL-2 and W-47 to W-52. The closed-loop DAG $\mathcal H$ is section 4's resolution unrolled along W-47 to W-52, with the initial condition, listing evaluation and CL-1 to CL-4. A stale listing, $n' < n$, makes CL-3 cross resolutions, and CL-4 always does. Both run forward in time, like the two loops of section 4.4. The battery's R-6 check is of section 4's resolution; the closed loop is the players' loop, which byoo enters only through request, reply and the listing.

Section 4.3's rule 8 governs section 4's resolution: no check and no update reads the record. The refilled request is neither, so CL-4 may bring it the results of the actor's own moves. It reads no store: what an agent remembers is its own, not byoo's record (CON-18).

### 5.3 The node map

The node map $\mathrm{blk}$ sends each node of $\mathcal G$ to the block of $\mathcal H$ in the table of section 5.1. The table below gives every arc, one row each, grouped by its target, with the paths of wires its image follows. In a path, ` → ` chains wires, alternatives are separated by `|` (escaped in the table's source), and a coupling declaration follows its wire in square brackets, named as in the executable specification. A path through a marked wire survives only under that declaration.

| Target | Parent | Path | Notes |
|---|---|---|---|
| N-5 | N-21⁻ | CL-1 | |
| N-5 | N-20⁻ | CL-2 | |
| N-6 | N-5 | CL-3 | information arc; from each index $n' \le n$ read; each actor's decision reads only its own listings |
| N-6 | N-26 | CL-4 | information arc; from each index $n'' < n$ with $\psi_{n''} = \alpha$, so $\psi$ decides which results the actor sees; the template joins every member of the actor plate |
| N-7 | N-4 | W-2 | |
| N-7 | N-6 | W-2 | every member of the actor plate |
| N-7 | N-21⁻ | W-49 | |
| N-8 | N-4 | W-1 | |
| N-8 | N-7 | W-3 | |
| N-9 | N-8 | W-11 | |
| N-10 | N-7 | W-5 | |
| N-10 | N-8 | W-13 | |
| N-10 | N-20⁻ | W-47 | |
| N-10 | N-21⁻ | W-50 | |
| N-11 | N-7 | W-6 | |
| N-11 | N-9 | W-15 | |
| N-11 | N-10 | W-17 [C-K1] | |
| N-12 | N-7 | W-7 | |
| N-12 | N-10 | W-18 \| W-19 [C-K2] \| W-20 [C-K4:condition] \| W-21 | |
| N-13 | N-7 | W-8 | |
| N-13 | N-12 | W-24 | |
| N-13 | N-10 | W-25 [C-K4:binding] \| W-26 [C-K3] | |
| N-14 | N-13 | W-27 | |
| N-15 | N-14 | W-28 | |
| N-16 | N-14 | W-28 | |
| N-17 | N-7 | W-9 | |
| N-17 | N-15 | W-29 [C-K4:rule] | |
| N-18 | N-7 | W-4 \| W-10 | |
| N-18 | N-8 | W-14 | |
| N-18 | N-11 | W-22 | |
| N-18 | N-12 | W-23 | |
| N-18 | N-16 | W-30 | |
| N-18 | N-17 | W-32 | |
| N-19 | N-18 | W-33 | |
| N-19 | N-2 | W-37 | |
| N-19 | N-3 | W-37 | |
| N-19 | N-20⁻ | W-48 | |
| N-19 | N-21⁻ | W-51 | |
| N-20 | N-18 | W-33 | |
| N-20 | N-2 | W-37 | |
| N-20 | N-3 | W-37 | |
| N-20 | N-20⁻ | W-48 | |
| N-20 | N-21⁻ | W-51 | |
| N-21 | N-18 | W-34 | |
| N-21 | N-19 | W-38 | |
| N-21 | N-21⁻ | W-52 | |
| N-22 | N-8 | W-12 | |
| N-22 | N-9 | W-16 | |
| N-22 | N-10 | W-53 | |
| N-22 | N-15 | W-31 | |
| N-22 | N-18 | W-35 | |
| N-22 | N-19 | W-39 | |
| N-22 | N-21 | W-41 | |
| N-23 | N-22 | W-42 | while a persisting hookup is bound |
| N-24 | N-22 | W-43 | with the ledger slot |
| N-24 | N-10 | W-44 [C-K5] \| W-45 [C-K6] | with the ledger slot |
| N-25 | N-24 | W-46 | with the ledger slot |
| N-26 | N-18 | W-36 | |
| N-26 | N-19 | W-40 | |
| N-27 | N-20 | W-47 → W-26 [C-K3] → W-27 → W-28 | the target's block is metric evaluation of slice $n+1$ |
| N-27 | N-21 | W-50 → W-25 [C-K4:binding] → W-27 → W-28 | the target's block is metric evaluation of slice $n+1$ |

The table is complete, and holds no other arc. Each wire from a node's port into a block gives an arc, at the wire's lag, to each node of that block, other than a chance node or N-27; N-27's arcs follow its chains, below. So the arrival order N-4, on request, has no parent. An arc's single-wire paths are every wire that runs from the source's ports to the target's block at the arc's lag. Only N-27's paths are chains, since only N-27's block lies in another slice than its node, apart from N-1, which has no arc of its own. The metrics read $\sigma$ through observation's port `positions` and $\xi$ through its port `observation`. So a chain of N-27 carries its parent's variable into observation, leaves observation by the port the metrics read that variable through, runs straight into measure inputs, and reaches metric evaluation by the measure input values and the raw outputs (W-27, W-28). No other route carries the metrics' inputs: not one through the state check's verdict (W-24), through intake (W-49 → W-8) or through the agents (CL-1 → CL-3), nor one with the ports crossed (W-47 → W-25, W-50 → W-26).

There are 61 arc templates. No arc joins two nodes of one block at one index.

Proposition 4. (a) Every arc of $\mathcal G$ maps under $\mathrm{blk}$ to a non-empty path of $\mathcal H$. So $\mathrm{blk}$ is a graph homomorphism from $\mathcal G$ into the reachability relation of $\mathcal H$, its transitive closure. (b) An arc maps to one or more paths. On each, every marked wire carries the declaration noted, and every other wire is present in every game or leaves with the arc's target. So an arc exists exactly when one of its paths survives, judged by declaration: N-13's arc from N-10, for instance, survives under C-K3 or under C-K4's binding. (c) Every block of section 4.2 is the image of a node, and every wire of sections 4.3 and 4.4 lies on the image of an arc. (d) Every arc but those into N-5 and N-6 maps into section 4's resolution unrolled. (e) $\mathcal G$ is acyclic.

Proof. (a), (b) and (d) are read from the table: each path's first wire leaves the parent's block, its last enters the target's, and each wire is present under the declaration noted. (c): the node table names all twenty blocks, and the arc table names W-1 to W-53. (e): $\mathcal H$ is acyclic. Each resolution is (section 4.3, rule 9). W-47 to W-52 run from index $n$ to $n+1$, CL-1 and CL-2 from $n'-1$ to $n'$. CL-3 runs from listing evaluation at $n'$ to request at $n \ge n'$, and CL-4 from reply at $n''$ to request at $n > n''$. Listing evaluation reads only carries out of index $n'-1$, and every path out of request at $n$ reaches a listing evaluation or a request only at an index above $n$. A cycle of $\mathcal G$ would map, by (a), to a closed walk of positive length in $\mathcal H$. $\square$

So each block is a slot for one to three of the diagram's variables, and each wire a slot for its arcs (CON-25). The resolution DAG has no block or wire the diagram does not account for, and the diagram has no arc the wiring does not carry.

## 6. The game reading

The architecture reads as a canonical-form cooperative potential game (CON-2, CON-17; 10:01, 10:17). The reading maps the resolution to players, admissible actions, dynamics and a shared potential. It states what a deployment must supply before stability or convergence can be analysed, and it defines the expected and measured change by which a game is analysed (09:43). It derives no new result and claims no guarantee (G4).

### 6.1 Players and player types

| Game element | Here | Section |
|---|---|---|
| players | the actors $\alpha \in \mathcal A$, the deployment's; a game declares none (F-B36) | 2.5 |
| player types | role sets $\rho(\alpha) \subseteq R$ | 2.5 |
| state; information | $x \in X$; the listing $\Lambda_{n'}^\alpha$, on a belief that may be stale | 1.2; 4.10 |
| admissible actions | $U_\alpha(\hat x) \cup \{\varnothing\}$, within the affordance of the systems of record always, and within $U^{\circ}(\xi) \cup \{\varnothing\}$ while the deployment's writes keep to $\Upsilon_D$ | 1.5 |
| strategies; move order | $\pi_\alpha$; the arrival order $\psi$ | 6.2 |
| dynamics | $h$, with the disturbances $(w, \omega)$ | 4 |
| potential; utilities | $J = \lambda^{\top} L$; minus $J \circ \mathrm{ex}$ on the next state, common to all | 6.3; 6.4 |
| the diagram | decision nodes N-6; utility nodes N-27 | 5 |

With the roles slot null, every verified actor holds $\{\mathrm{none}\}$, and there is one player type (CON-14; 10:23). With roles, a type is a role set. It is a single role when each actor holds one, but an actor may hold several (C-B4).

Proposition 5. $U_\alpha(\hat x)$ depends on $\alpha$ only through $\rho(\alpha)$. So actors of one type have the same admissible actions on the same belief, and the game is symmetric within each type.

Proof. $U_R$ reads $\rho(\alpha)$, the name $\iota(u)$ and the stage, never the actor (section 2.5). $U_P^{1}$ reads no actor (section 1.5). $\square$

The symmetry is of the game, not of play: actors of one type may follow different strategies.

Departure DEP-13. terms.md maps GDS's admissible input space, `U_x`, to the process's admissibility alone, the role check being a second check (Δ-10). Here the game's admissible set is $U_\alpha$, the role factor included, as section 1.5 defines it. Δ-10 is settled in the glossary (D-3) by the scope's default.

### 6.2 Strategy and arrival order

A strategy $\pi_\alpha$ of actor $\alpha$ maps the actor's history up to index $n$, its listings $\Lambda_{n'}^\alpha$ and the results of its own earlier moves, to a move in $\mathcal U \cup \{\varnothing\}$. It fills the decision node N-6. A strategy profile is $(\pi_\alpha)_{\alpha \in \mathcal A}$. A strategy that picks a row its listing allows proposes inside $U_\alpha$ on the listing's belief. A move outside $U_\alpha$ is refused, and moves the state as none would (section 1.4, the refused row). So letting strategies range over all of $\mathcal U$ changes nothing.

Strategies are the agents', outside byoo: people, programs or models. The architecture fixes their type, not their form.

The arrival order $\psi : \mathbb N \to \mathcal A$ says which actor is processed at each index. It selects only actors who propose, since $\varnothing$ is never processed (section 5.1). With the staleness $n - n'$ of each processed listing, it is the interleaving of section 4.9. One actor moves at each index: the game is played by sequential unilateral moves, as a discrete event system (CON-24).

Departure DEP-14. terms.md gives GDS's Policy and Decision no counterpart, since decisions are the players' and byoo mediates (Δ-9). Here the base's checks are Policy blocks and $d_n$ the resolution's decision (sections 1.4 and 4); the actors' moves are the influence diagram's decision nodes, owned by the actors; and the closed loop fills request with their strategies, as a Policy. byoo still makes no actor's choice. The reading answers the 09:05 direction, which asked that the resolution be drawn as an influence diagram of several agents with the resolution's computation graph as its image; Δ-9 is settled in the glossary (D-3) by the scope's default.

### 6.3 The potential function

The potential is a weighted sum of the metric components:

$$
J(\hat x) = \lambda^{\top} L(\hat x) = \sum_{i=1}^{m} \lambda_i L_i(\hat x) \in \mathbb R_{\ge 0}, \qquad \lambda \in \mathbb R_{\ge 0}^{m}.
$$

- The weights $\lambda$ are the analysis's: a game declares no potential. An action's directional rule declares its own weights $\nu$. Where they equal $\lambda$, that action's rule is a test of estimated descent of $J$; if every directional rule declares the same weights, taking $\lambda$ equal to them serves them all. Under the elementwise rule, any $\lambda$ will do.
- $J \ge 0$, since every metric is non-negative.
- With no metric part, $m = 0$ and $J = 0$. $J$ is also constant when the metrics read nothing, with C-K3's and C-K4's bindings null. A constant potential makes every admissible play an equilibrium, and the reading says nothing beyond the laws of motion.
- $J$ reads $\hat\xi$ and $\sigma$, never $y$ (section 2.3). On the state itself it is $J \circ \mathrm{ex}$.

That the metrics are shared, with no per-player payoff, is the records' (Δ-8) and his framing (09:40). It is not a departure: no declaration changes, and the analysis adds the weights.

### 6.4 The canonical form

Fix an index $n$, the actor processed, $\alpha = \psi_n$, the state $x_n$ and the disturbances $(w_n, \omega_n)$, and fix also the answers of the authority, the adapters and the oracles where they are not functions of their inputs (or take expected costs). For $u \in \mathcal U$, let $x^{u}_{n+1} = h(x_n, \eta, (w_n, \omega_n))$, where the request $\eta$ carries $\alpha$'s credential and $u$. Let $x^{\varnothing}_{n+1} = (w_n(\xi_n), \sigma_n, y_n)$, the next state when nothing is actuated. This is the one-resolution game at $(n, x_n, w_n, \omega_n)$. Every player's cost of $u$ is $J(\mathrm{ex}(x^{u}_{n+1}))$, and its utility is the negative. The utilities are common, so the game is cooperative in the sense of cooperative control.

Proposition 6 (the canonical form). For every player and every $u, u' \in \mathcal U \cup \{\varnothing\}$, the change in that player's cost when $\alpha$ deviates from $u$ to $u'$ is

$$
J(\mathrm{ex}(x^{u'}_{n+1})) - J(\mathrm{ex}(x^{u}_{n+1})).
$$

So $J \circ \mathrm{ex}$ is an exact potential of every one-resolution game. Further:
- (a) when each actuation makes at most one write (Proposition 3's hypothesis), each of the following gives $x^{u}_{n+1} = x^{\varnothing}_{n+1}$: a move outside $U_\alpha(\hat x_n)$; a move of $U_\alpha(\hat x_n)$ refused by the rule check; and a move refused at actuation. In effect deviations range over $(U_\alpha(\hat x_n) \cap U_P(\hat x_n)) \cup \{\varnothing\}$: the rules' restriction, which lies within the affordance of the systems of record, and within $U^{\circ}(\xi_n)$ while the deployment's writes keep to $\Upsilon_D$ (1.5), filtered by the rule where one is declared;
- (b) the measurement is neutral: for $u = a_y$, $J(\mathrm{ex}(x^{u}_{n+1})) = J(\mathrm{ex}(x^{\varnothing}_{n+1}))$;
- (c) if $u$ is of an action in $\operatorname{dom}(\mathrm{rule})$, so that $\Delta(\hat x_n, u)$ is computed, its estimate is exact in the sense of Proposition 7 (a), $w_n$ leaves the metrics' inputs unchanged, and $u$ is actuated, then $\lambda^{\top} \Delta(\hat x_n, u) = J(\mathrm{ex}(x^{u}_{n+1})) - J(\mathrm{ex}(x^{\varnothing}_{n+1}))$. The estimate is then the actor's prediction of its deviation from none.

Proof. The costs are common, so the displayed change is the potential's change by definition. (a): all three take section 1.4's refused row, with section 1.5; with one write per actuation, none leaves an actuated write standing. (b): the measurement's actuation changes only $y$, and $L$ reads no $y$ (section 2.3). (c): exactness gives $L(\hat x_n) = L(\mathrm{ex}(x_n))$ and $L(\tilde x(\hat x_n, u)) = L(\mathrm{ex}(x^{u}_{n+1}))$, and since $w_n$ leaves the metrics' inputs, $L(\mathrm{ex}(x_n)) = L(\mathrm{ex}(x^{\varnothing}_{n+1}))$. $\square$

The proposition is an identity, as for any identical-interest game (Monderer and Shapley, *Games and Economic Behavior* 14, 1996). Its content is the form. There is a state; laws of motion in which one player moves at a time; rules that restrict each move; and a potential shared by all. So the game has the form of a state-based potential game (Marden, *Automatica* 48, 2012), and is one where the dynamics condition below holds. In its terms the potential is defined for each realisation $(w, \omega)$ of the resolution's disturbances: $\Phi_{w,\omega}(x, u) = J(\mathrm{ex}(x^{u}))$, where $x^{u} = h(x, \eta, (w, \omega))$ is the next state under $u$ and that realisation; the null action $\varnothing$, whose next state is the refused row's, is the one-resolution game's point of comparison. Beside the identity above, Marden's form asks a condition of the dynamics. Below it is stated in the minimising convention, as a sufficient stochastic strengthening of Marden's deterministic condition (ours): for every pair of realisations $(w, \omega)$ and $(w', \omega')$ in the support of the resolution's disturbance law, with $x'_{w,\omega} = h(x, \eta, (w, \omega))$ the state the first reaches under $u$, $\Phi_{w',\omega'}(x'_{w,\omega}, u) \le \Phi_{w',\omega'}(x, u)$. The cross form covers disturbances drawn independently at each resolution; deterministic laws, as the executable specification has them, are the special case of a single realisation. It can fail through outside change or through an action whose repetition raises a metric; any such excess enters the residual (section 6.6). Li and Marden (CDC–ECC 2011) give a variant with a state-freezing null action and an equality; byoo's $\varnothing$ does not freeze the state, since the resolution's disturbances still act. The rule check is an optional filter on moves. Under an action's directional rule with $\nu = \lambda$, or the elementwise rule, an action of $\operatorname{dom}(\mathrm{rule})$ is actuated only as an estimated weak improvement on none. Under inform only, nothing is filtered. In the influence diagram every decision node's owner shares the same utility nodes: $\mathcal G$ is a team diagram.

The measurement changes no potential. What it changes is what is known, and, through guards that read $y$, which moves are admissible next (section 2.3).

### 6.5 Analysis data

The form admits analysis once a deployment is given; it guarantees nothing without the specific components and world dynamics (10:17). Before a stability or convergence analysis, the deployment must supply the following. These are data for analysis, never admission rules: a game whose deployment lacks them, or supplies poor ones, still builds, verifies and runs (12:09; CON-31).

| Datum | What it fixes | Who supplies it | Where it enters |
|---|---|---|---|
| the players $\mathcal A$ with their claims $\gamma$, and so $\rho$ and the player types | the actor plate; N-8, N-9 | the deployment's authority | identify; role assignment |
| the strategies $\pi_\alpha$, or a class of them such as better replies | the decision nodes N-6 | the players, who hold them; modelled in the analysis and in the examples' runs | request, in the closed loop |
| the world dynamics: the law of outside change, on maps $X_D \to X_D$ that the world model assumes lie in $\mathcal W$, within $K^{\mathrm{ext}}$ and $\Upsilon_D$ as the world model assumes, a violation entering the residual (6.6); the changes the systems of record make, $\delta_{a,p}$, and move results $\mathrm{ans}$; the law of the dispositions on $\Omega$ | N-2, N-3, N-19, N-20 | the world and the deployment's systems of record; the game bounds them by declaring $K^{\mathrm{ext}}$ and $\Upsilon_D$ | disturbance input; actuate |
| the weights $\lambda$ | $J$ and the utility nodes | the analysis, or the game's $\nu$ | 6.3 |
| the oracle behaviour: whether each $\ell_i$ is a function of its inputs, and its error against what it scores | N-14 and so $L$ | the deployment | oracle calls |
| the interleaving: the law of $\psi$, bounds on $n - n'$, and when measurements are proposed | N-4; CL-3; the windows of 6.6 | the running deployment | request |
| the initial state $x_0$ | N-1 | the deployment | the initial condition |
| the observer's fidelity: $\hat\xi$ against $\xi$ on the variables read | N-10 | the deployment's adapters | observation |
| the affordance of the systems of record $\mathrm{Aff}_S$ | $U^{\circ}$ and $U_P^{1}$ | the deployment's systems of record | observation |
| the persistence settings: whether a persisting hookup is bound (the datum `persisting hookup bound`), or $N_B$ naming the decision kind | whether the expected reduction can be read (6.6) | the deployment's binding; the game's ledger slot | verbose persistence; ledger rules |

The game supplies everything else. Its declarations fix the laws of motion and the metrics, and, with $\mathrm{Aff}_S$ and $\rho$ from the deployment, the admissible sets $U_\alpha$. R-10 asks that the synthetic deployment of the executable specification state one set of these data and run both analyses of section 6.6 on it.

### 6.6 Expected reduction, measured change and residual

The two computations of section 2.3 give two analyses, kept apart (CON-16, CON-17; 09:43, 10:27). Count the measurements that are actuated by $j = 1, 2, \ldots$. The $j$-th is actuated at index $n_j$ and writes $y_{n_j+1} = (L(\hat x_{n_j}), n_j)$. Take one version of the metric vector throughout (C-P3.1).

**The measured change** between measurements $j-1$ and $j$ is

$$
L(\hat x_{n_j}) - L(\hat x_{n_{j-1}}) \in \mathbb R^{m}.
$$

The state holds only the latest $y$, so an analysis collects the successive values: from the measurement events, where they are persisted, or from the replies to the measurements, whose decision carries $L(\hat x_{n_j})$.

**The expected reduction** over the same window is minus the sum of the estimates of the actions that were actuated with one:

$$
\mathrm{Exp}_j = -\sum_{n_{j-1} < n < n_j,\; u_n \text{ actuated, of an action in } \operatorname{dom}(\mathrm{rule})} \Delta(\hat x_n, u_n) \in \mathbb R^{m}.
$$

Each term is the estimate computed in the act's own check at index $n$, on the belief that resolution read. It is read from the record, where the decision events carry it (section 2.4). So it needs a persisting hookup bound, or a ledger rule that names the decision kind in $N_B$.

**The residual** is their gap:

$$
\mathrm{Res}_j = L(\hat x_{n_j}) - L(\hat x_{n_{j-1}}) + \mathrm{Exp}_j, \qquad\text{so}\qquad L(\hat x_{n_j}) - L(\hat x_{n_{j-1}}) = -\mathrm{Exp}_j + \mathrm{Res}_j .
$$

| Source of residual | How it enters | Absent when |
|---|---|---|
| outside change | $\xi^{+} = \delta_{a,p}(w(\xi))$ moves the metrics' inputs | outside change within $\mathcal W$, and no variable the metrics read is in $K^{\mathrm{ext}}$ |
| the world model's dynamics | the world violates the declared dynamics: an outside change beyond $K^{\mathrm{ext}}$, or a transition outside $\Upsilon_D$, moves the metrics' inputs (section 1.3) | the world keeps to $K^{\mathrm{ext}}$ and $\Upsilon_D$ where the metrics read |
| actuated actions with no estimate | their whole change to the metrics | every action whose writes or moves the metrics read has a rule; an inform-only rule suffices |
| the as-if belief | $\tilde x$ takes the declared write values, not $\delta_{a,p}$, and leaves derived variables as they were (gap G-3) | the declared values are what is actuated, and no metric reads a variable derived from a written one |
| declared outcomes | deferred, staged or compensated in place of the write (C-B5.15) | none occurs in the window |
| partial actuations | an action of several writes refused after some were actuated: the actuated writes stand and move the metrics' inputs, while the action counts as refused and adds no estimate (gap G-9) | every actuation makes at most one write, or no action is refused partway |
| the oracle | different answers to the same inputs | each $\ell_i$ is a function of its inputs |
| the observer | a belief that differs from $\mathrm{ex}(x)$ on a variable read | the adapters read exactly |

Proposition 7. (a) Suppose that each actuation makes at most one write (Proposition 3's hypothesis), and that, in window $j$, every actuated action whose writes or moves the metrics read lies in $\operatorname{dom}(\mathrm{rule})$; each of their estimates is exact, $L(\hat x_n) = L(\mathrm{ex}(x_n))$ and $L(\tilde x(\hat x_n, u_n)) = L(\mathrm{ex}(x_{n+1}))$; no outside change and no declared outcome touches the metrics' inputs; and both measurements read exact beliefs. Then $\mathrm{Res}_j = 0$. (b) Suppose instead only that every actuated action of $\operatorname{dom}(\mathrm{rule})$ in window $j$ has a directional rule whose $\nu$ equals $\lambda$, or the elementwise rule. Then $\lambda^{\top} \mathrm{Exp}_j \ge 0$, and

$$
\lambda^{\top} \big( L(\hat x_{n_j}) - L(\hat x_{n_{j-1}}) \big) \le \lambda^{\top} \mathrm{Res}_j .
$$

Proof. (a) Take an index $n$ with $n_{j-1} \le n < n_j$. If an action with an estimate was actuated, $L(\mathrm{ex}(x_{n+1})) - L(\mathrm{ex}(x_n)) = \Delta(\hat x_n, u_n)$ by exactness. Otherwise the metrics' inputs do not move: a refusal changes $\xi$ only by outside change, which leaves them; an actuated action outside $\operatorname{dom}(\mathrm{rule})$ writes none of them, by premise; the measurement changes only $y$. Summing over the window gives $L(\mathrm{ex}(x_{n_j})) - L(\mathrm{ex}(x_{n_{j-1}})) = -\mathrm{Exp}_j$, and the measurements' beliefs are exact. (b) Each such action passed its rule, so $\lambda^{\top} \Delta \le 0$ for it: directly under $\nu = \lambda$, and since $\lambda \ge 0$ under the elementwise rule. Sum, and apply the identity that defines $\mathrm{Res}_j$. $\square$

So the expected reduction says what the players predicted, the measured change what the observer measured of the surrogate metrics, and the residual is the error term of any analysis made with the estimates. Descent shown for the estimates, as the rule enforces it, carries to the measured potential up to $\lambda^{\top} \mathrm{Res}_j$. The residual's pattern shows its source. Drift in a window with no actuation is outside change; error concentrated on one action is that action's estimate. The same oracles compute both sides, so the analysis sees an oracle's inconsistency, not its bias: judging what an oracle scores lies outside the game.

### 6.7 Analysis conditions

Standard results apply when the analysis data meet their conditions. Each row is a condition, not a guarantee. The conditions are diagnostics for analysis, never admission rules: a game that fails every one builds, verifies and runs (12:09; CON-31). An admissible equilibrium is a state $x$ at which no actor has a move in $U_\alpha(\mathrm{ex}(x))$ that lowers $J \circ \mathrm{ex}$, the disturbances aside. It minimises the potential over admissible unilateral moves, and need not minimise it globally. It ranges over $U_\alpha(\mathrm{ex}(x))$, whatever the rules. A rest point under a rule, where no move the rule allows lowers $J \circ \mathrm{ex}$, need not be an admissible equilibrium, since the rule judges estimates by $\nu$. The two coincide when $\nu = \lambda$ with exact estimates. A better reply is a move that lowers the potential. Every row below also takes Proposition 3's hypothesis, that each actuation makes at most one write. Where a row's conditions, or the law of outside change it takes from 6.5, rest on the declared dynamics, it assumes them of the world model; a world that violates them adds residual (6.6).

| Result | Conditions | Conclusion |
|---|---|---|
| finite improvement (Monderer and Shapley, 1996) | $J \circ \mathrm{ex}$ takes finitely many values on the reachable states; every actuated action that changes it lowers it strictly; no outside change or declared outcome raises it | finitely many actuations change $J \circ \mathrm{ex}$, and it is then constant |
| sufficient decrease | as above, without finiteness, but every actuated action that changes $J \circ \mathrm{ex}$ lowers it by at least a fixed positive amount | since $J \ge 0$, there are at most $J(\mathrm{ex}(x_0))$ divided by that amount such actuations |
| better-reply dynamics reach an admissible equilibrium | one of the two rows above; strategies propose a better reply when one exists, and otherwise none or the measurement, never a move that leaves the potential unchanged but changes the state; each actor can tell a better reply from its listing (exact estimates, $\nu = \lambda$, and every action that changes $J \circ \mathrm{ex}$ under a rule), or the conclusion is read as a rest point under the rule; a better reply proposed on a current listing is actuated; the arrival order processes again every actor with a better reply; listings of bounded staleness, a refused move retried on a fresher one | the trajectory reaches an admissible equilibrium after finitely many improving actuations |
| selection of global minimisers, by log-linear learning (Blume, 1993; Marden and Shamma, 2012) | finitely many reachable states; at each index an actor selected at random, each with positive probability; strategies of the binary log-linear form, comparing one trial move with none and taking it with a probability that rises smoothly as it lowers $J \circ \mathrm{ex}$, the payoff, with exact estimates; no rule filters trials (rules inform only), since a descent rule refuses every uphill trial and makes local minima absorbing; every admissible move reversible, so the admissible moves connect the reachable states; no disturbance | as the temperature tends to zero, in the time of the actor-selection clock, the stochastically stable states minimise $J \circ \mathrm{ex}$ on the reachable set |
| stochastic descent (Robbins and Siegmund, 1971) | the laws of 6.5 given; the conditional expectation of the next potential exceeds the current one by at most a summable sequence | $J(\mathrm{ex}(x_n))$ converges almost surely |
| a Lyapunov reading of the measured potential | $\lambda^{\top} \mathrm{Res}_j \le 0$ in every window, with the rules of Proposition 7 (b) | the measured potential is non-increasing across measurements |

Four remarks bound the table. The conditions on actuated actions are met by the strategies, by the rules and by exact estimates (Proposition 7), together; the rule alone gives only estimated descent. Lifecycles without return deny the reversibility that log-linear learning needs, so for most games only the local results can apply. A constant potential makes every row trivial: whether cases reach given stages is then a question for the laws of motion and the strategies, outside the game reading. And under persistent outside change that raises $J \circ \mathrm{ex}$ no row applies: what can then be asked is persistence of a sublevel set such as $\{L \le \varepsilon\}$ (recurrence or invariance), which this reading does not treat; Proposition 7 (b) bounds each window's rise by $\lambda^{\top} \mathrm{Res}_j$.

**Where the reading weakens.**

| Cause | What weakens | What remains |
|---|---|---|
| stale listings, $n' < n$ | a choice best on $\Lambda_{n'}^\alpha$ may not be best at $n$; a refused move wastes a move | the act's own checks run on the current belief, so an actuated action with a rule is still an estimated improvement; the convergence row assumes bounded staleness; no residual, since a refused move moves nothing the metrics read |
| the residual's sources (6.6): outside change, a world that violates the world model's dynamics, dispositions and declared outcomes, an oracle that is not a function of its inputs | the potential's monotone fall along play, equilibria that stay put, and, for such an oracle, $J$ as a function and Proposition 3 | Proposition 7, with each source in the residual; results conditional on the laws of 6.5 |
| no metric part, or metrics that read nothing | the game, which becomes degenerate | the laws of motion |
| missing analysis data (6.5): no measurement in a window, a change of metric version, or estimates not persisted | one of the two analyses of 6.6 | the other |
| no single weighting: elementwise rules only, or directional rules with different weights | a single scalar potential, until the analysis chooses $\lambda$ | estimated descent for every $\lambda \ge 0$ under the elementwise rule |
| several writes per action (gap G-9) | Proposition 3, Propositions 6 (a) and 7 (a), the rows of 6.7, and one actuation per move; a partial actuation enters the residual (6.6) | the reading for single writes |

Null roles weaken nothing: they leave one player type. A null ledger slot leaves the measured change, collected from the replies to the measurements. The minimal game, with no metric part, is the degenerate case of the third row.

## 7. Departures and correspondence

### 7.1 Departures

Each row is a departure from `MISSION-2.md` or the records, marked "Departure DEP-n" where it lives (R-12). A time is the chief engineer's ruling of 26 Dec (`MISSION-2-decisions.md`, `WP14c-decisions.md`); an ACE call is cited by its row's time in `WP14c-decisions.md`; the scope's defaults were approved at 10:48. The records each row names are revised at the logical level, and the mission's amendments are presented in D-10.

| Id | Departs from | What changes | Ruling or call | Where |
|---|---|---|---|---|
| DEP-1 | `terms.md`; C-P1 (rec 4): the state space is the kinds of fact | the state also holds the positions $\sigma$ and the measured metrics $y$ | 10:26 (OD4) for $y$; $\sigma$ as WP14b had it (Δ-5) | 1.2 |
| DEP-2 | C-P1.3; F-B23; C-B1; mission R-1 (writes only by a declared action); `terms.md`, the Domain ontology row | C-P1 gains $K^{\mathrm{ext}}$ and $\Upsilon_D$; C-B1 gains an adapter's report of outside change, which reaches raise events on W-53 and raises the domain's events | 10:05 (Δ-18); ACE call 13:27 (W-53) | 1.3; 2.4; 4.3 |
| DEP-3 | mission R-1, R-9 | every part but the domain and the process may be null | 10:43 | 2.1 |
| DEP-4 | C-K1.2, C-K1.5, C-K1.6, C-P5.1; matrix row 2-5 and check M-2; mission R-16; `logical.md` 1.3; `functional.md` F-C5 | C-K1 is optional; an empty or null roles slot gives every verified actor the one role none; roles declared without C-K1 restrict nothing | 10:23 (OD2, Δ-2); ACE calls 11:19, 13:25 | 2.1; 2.5 |
| DEP-5 | C-K3; C-P3.7 | a metric may read the positions | 10:23 (OD3, Δ-3) | 2.3 |
| DEP-6 | C-K2.3, C-K2.4, C-K4.8; mission R-4, G2, G4 and Intent | a condition reads the positions $\sigma$, every case's included, and, under a declared C-K4 condition read, $\mathrm{idx}(y)$ and the values in $y$ | 10:23 (OD3: positions are readable state); 10:26; 12:09; 12:29; ACE call 13:54 | 2.3; 4.3, rule 5 |
| DEP-7 | C-K2.2, C-K3.2, C-K4.2, C-K5.2, C-K6.2; matrix check M-2; `logical.md`, which pairs must meet in every game | every coupling is optional, and its null is section 2.2's column | 09:05; 10:43; ACE call 11:19 | 2.2 |
| DEP-8 | C-P3.6, C-K4.5, F-B18; mission R-7 | the measurement $a_y$ is an action, proposed on demand, whose actuation writes $y$; the estimate writes nothing | 10:26, 10:27 (OD4, Δ-12) | 2.3; 4.6 |
| DEP-9 | F-B31, C-P4.1, C-K5.6, C-P2.7, C-B5.13, C-B5.18; mission R-8, R-9; `logical.md` LB6, CN-43; `terms.md`, the Deviation row; `functional.md` F-B34; `architecture/glossary.md`; `contracts/adapter.md`, ACE item 6 | the verbose mode persists the raw log and can be turned off; the ledger rules are independent of it; with both off, no actuation or deviation is logged | 09:52 (Δ-16), as read by OD6 (10:47, 10:48); 10:43; ACE call 11:14 | 2.4; 4.5 |
| DEP-10 | C-K1.1, C-K1.4, C-P5.4, C-P5.5, C-B5.8; F-B12, F-B14; CA-7, CA-16; `logical.md` CN-28; `terms.md`, the Role check row; `coupling-analysis.md` 2.2, 2.3, section 4; mission R-4, R-16, G2 and Intent | a grant may name a stage, so the role check reads it; the two checks still commute | 10:21 (OD1, Δ-1) | 2.5; 4.1 |
| DEP-11 | C-B5.14 | the stale test covers every position and $\mathrm{idx}(y)$ a check or the estimate read, and compares the tokens of $w(\xi)$ | DEP-5 and DEP-6 (10:23, 10:26); ACE call 12:52 | 4.9 |
| DEP-12 | C-B5.18 | reply forms the result beside the persisting blocks, and the log outcome reaches the caller beside it | ACE call 11:50, by the null-feed rule (10:43) | 4.5 |
| DEP-13 | `terms.md`, the row for `U_x` (Δ-10) | the game's admissible set is $U_\alpha$, the role factor included | the scope's default | 6.1 |
| DEP-14 | `terms.md`, the Policy and Decision rows (Δ-9) | the checks are Policy blocks and $d_n$ the resolution's decision; the actors' moves are decision nodes, and the closed loop fills request | 09:05; the scope's default | 6.2 |
| DEP-15 | `terms.md`, the StateMetric and Mechanism rows (Δ-15) | the metrics are computed in Policy blocks; advance, applying $\tau_a$, is a Mechanism beside actuate | the scope's default | 4.2 |
| DEP-16 | `terms.md`, the exogenous signal and disturbance rows (Δ-17) | the request is the BoundaryAction; the observation is read inside $g$; the disturbances are outside change and the dispositions | the scope's default | 4.2 |
| DEP-17 | C-K1.6, C-P5.1, C-K2.3 (a condition with no kinds, which 4.8 admits) and DEP-7's refusals: well-formed games refused at assembly | only an ill-formed game is refused; a bad game builds, verifies and runs; section 6's data and conditions are diagnostics | 12:09; ACE call 12:09 | 4.7; 6.5; 6.7 |
| DEP-18 | C-B3.1 and the actor field of C-B3's envelope (CA-14): the base's own events name the base | every event of a resolution names the verified actor whose action the resolution processed; domain events from adapter reports, and an unverified request's events, carry no actor and no roles | ACE calls 12:52 and 13:42; ACE call 13:54 | 2.4 |
| DEP-19 | C-B5.6, C-P2.10: a start action names a case not yet held, and creates it | a start action names a held case, and moves it from $\sigma_c = \varnothing$ into its entry stage | ACE call 12:52 | 1.4; 4.7 |
| DEP-20 | mission R-9; F-B32; C-B3.7: every event partitioned by case and time | the measurement's event belongs to no case; its partition is left to the logical level | 10:26 | 4.6; 7.3 |
| DEP-21 | C-B5.15's test: the position is as a declined write's outcome says (C-K2), with no C-K2 declaration behind it | the position stays under a declared outcome; a game affords an action for the move | ACE call 13:58 (S4 fix round); 12:09 | 1.4 |

### 7.2 Correspondence

This spec supersedes `notes/mission-2/architecture/math-spec.md` (WP14b), which stays as its record.

| `math-spec.md` | Here | Why |
|---|---|---|
| opening: what byoo is; where the file sits; how to read it | the header; `conceptual.md` | the framing is conceptual (D-1) |
| 1. Symbols | `glossary.yaml` (D-3); each section's object table | one binding of term, symbol and meaning (10:31; R-2) |
| 2.1 The domain ontology | 1.1 to 1.3 | the world model, the observer and the domain dynamics (DEP-2) |
| 2.2 The process ontology | 1.4 | the update by move result, with the disturbances |
| 2.3 The metric vector | 2.3 | superseded in part: the measurement (DEP-8); metrics that read positions (DEP-5) |
| 2.4 The logging policy | 2.4; 4.5 | verbose persistence (DEP-9) |
| 2.5 The role policy | 2.5 | stage-named grants (DEP-10); the empty roles slot (DEP-4) |
| 2.6 What the world admits, and what the protocol permits | 1.5 | unchanged in substance |
| 3. The couplings as cross terms | 2.2; 3 | every coupling optional (DEP-7) |
| 4.1 The step map; 4.2 In GDS form | 4, opening; 4.1 to 4.3 | the resolution as typed blocks and wires, which D-5 implements (10:18) |
| 4.3 The listing | 4.10 | unchanged in substance |
| 4.4 The two checks commute | 4.1, Proposition 2 | stage-named grants included |
| 4.5 Interleaving | 4.9, Proposition 3 | the wider stale test (DEP-11) |
| 4.6 What agents know, and what they expect | 4.10; 6.6 | expectation and measurement held apart (10:27, 10:28) |
| 4.7 Cases and trajectories | 1.2; 4.9 | unchanged in substance |
| 5.1 Multi-agent influence diagrams; 5.2 The diagram of a class | 5.1; 5.3 | superseded: the node per state variable is refined into N-10, N-20 and N-21 (section 5) |
| 5.3 The computation DAG of one step | 4.3; 4.4; 5.2 | the DAG is the resolution's wiring, with the closed loop added |
| 5.4 Two readings of the agents in GDS | 5.2; DEP-14 | the closed loop is the second reading |
| 5.5 A class as a cooperative game | 6 | a canonical form with analysis data and conditions (10:17; 12:09) |
| 6. Correspondence | the glossary's "also known as" entries; the source columns | each object's names in the records and `gds-core` bind in D-3 |
| 7.1 Differences | 7.1 | Δ-1, Δ-2, Δ-3, Δ-5, Δ-9, Δ-10, Δ-12, Δ-15, Δ-16, Δ-17 and Δ-18 are departures; Δ-6 is D-10's amendment to Rec 4 (10:18), not a departure, and section 4 uses `gds-core`'s roles by that ruling; Δ-4, Δ-7, Δ-8, Δ-11, Δ-13 and Δ-14 change nothing |
| 7.2 Gaps | where each shows; the open ones in 7.3 | G-2, G-5, G-9 and G-10 read literally from the records (1.4, 1.5, 2.5, 3, 4.9); G-8 closed by DEP-6, G-13 by section 2.4 |
| 8. A worked example | `spec/functional/examples/` (R-11); 4.8 | the games run in the battery, not on paper |

### 7.3 The logical architecture

What this spec leaves to the logical level, by the scope's non-goals.

| Left to the logical level | Noted in |
|---|---|
| the revision of the records each departure names; the mission's amendments (D-10) | 7.1 |
| the revision of the records to state this spec's reading of each gap: G-1, where an action's writes are declared (2.2); G-2, a relaxation stays in its scope (1.5; 3); G-3, the as-if read (2.3); G-4, the guards a place relaxes (1.4); G-5, a declared outcome leaves the position where it was (1.4); G-6, a start action's scope (2.2); G-7, derivation, which $\mathrm{Reach}^{\ast}$ closes either way (2.2); G-9, partial writes (4.9); G-10, a confirm step's grant (2.5); G-12, an event's stores, which Payloads carry (2.4; 4.3) | as listed |
| G-11: the parameters a listing row is evaluated for, a form of the adapter's listing question (C-B5.3) | 4.10 |
| the predecessor link of an entry (C-B3.8, provisional) | 2.4; 4.4 |
| the schema version of C-B3's table, which versions the hash's byte form | `spec/functional/base.py`, `entry` |
| the refusal type for a store that declines an append | `contracts/bindings.md`, gaps; 4.5 |
| the partition of the measurement's event, and of a refused measurement's refusal event, both of which belong to no case (DEP-20) | 4.6; `contracts/bindings.md`, gaps |
| the interface by which a game's declarations reach a bound fill, such as $K_\varphi$, $\beta_i$ and $\mathrm{Log}$ for observation; the executable specification hands the game to the deployment's objects | 4.2 |
| the data standard of each wire's type: the fields and encoding of the abstract types, and of the concrete Payloads and Measures a game's $\mathrm{Log}$ and $\mathrm{cond}_i$ fix (CON-28; G-12) | 4.3 |
| the form of World on W-47 and W-48: a value, or a handle to the shared state of the systems of record | 4.4 |
| observation's read set for each move and across cases: which conditions' $K_\varphi$, which held cases for $\beta_i$, and which records for $\mathrm{Log}$ | 4.2 |
| the source of the metric's version, which the envelope carries among the versions in force | 2.1; 2.4 |
| whether the reduced resolution is the game's alone or the game's with its deployment's settings, such as whether a persisting hookup is bound | 4.8 |
| how the adapter gathers the result and the entries for the caller | 4.5 |
