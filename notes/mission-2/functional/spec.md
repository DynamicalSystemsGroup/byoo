# The functional architecture

| | |
|---|---|
| **Status** | WP14c, deliverable D-2 (`work-packages/WP14c-scope-of-work.md`). Draft: sections 1 and 2. One step, the blocks and wires, the game reading and the list of departures follow. On acceptance it supersedes `notes/mission-2/architecture/math-spec.md`, which stays as WP14b's record |
| **What it is** | byoo's functional architecture as mathematics: what a class must do and refuse, with no module, interface or code |
| **Symbols** | Defined in `glossary.md`, generated from `glossary.yaml`. A test checks that every symbol here is a glossary symbol or built from them by the glossary's rules (R-2) |
| **Traces to** | `conceptual.md` (`CON-n`); the architecture records (`F-`, `C-`, `CA-` ids); `MISSION-2.md` (mission R-n); the chief engineer's rulings of 26 Dec, cited by time |

**How to read it.**
- Tiers. A type or map is abstract when the base fixes it, including the base's constructions over a class's declarations (such as $X_D$, $X$ and $\mathcal U$). It is concrete when a class declares it directly, and bound when an instance supplies it. A run-time value (the state and its parts, the belief, the disturbances, the actor, the record) is bound. A variable in a formula has the tier of the set it ranges over. Analysis-only objects are n/a.
- Δ-n ids are WP14b's (`math-spec.md` section 7). "Departure DEP-n" marks where this file departs from `MISSION-2.md` or the records, with the ruling behind it. The full list comes in a later section.
- "Observation" and "belief" are about the state. "Estimate" and "measurement" are kept for losses (section 2.3).
- $n$ indexes the actions the base processes, not clock ticks: the system is a discrete event system (CON-24).

## 1. The plant and the model

### 1.1 The world, the model and the observer

The world holds the full state, and byoo never holds it (CON-5). The domain ontology is a model of it: state variables $K$, each with a value set $X_k$, giving the domain state space $X_D$. The world's state in the model's terms is $\xi \in X_D$.

byoo is an observer. It reads the systems that hold the world through adapters, and gets an observation $\hat\xi \in \hat X_D$: the values of the variables a check needs, each with its record's token $\mathrm{tok}$, its source and its time (C-B1.1, C-B1.5). Every decision conditions on the belief $\hat x$ (section 1.2), never on $\xi$ (CON-6). The belief may be stale or wrong, and an agent may act on an older one still (CON-8). Belief and world part through outside change, staleness and the answering systems' dispositions (section 1.4).

| Object | Type | Tier | Source |
|---|---|---|---|
| $K$; $k \in K$ | finite set of state variables | concrete | C-P1 |
| $X_k$ | the values of variable $k$ | concrete | C-P1 |
| $X_D = \prod_{k \in K} X_k$ | the domain state space | abstract | C-P1 |
| $\xi$ | $X_D$ | bound | CON-5, CON-6 |
| $\hat X_D$ | partial assignments of values, each with token, source and time | abstract | C-B1.5 |
| $\hat\xi$ | $\hat X_D$ | bound | C-B1.5; F-B22 |
| $\mathrm{tok}$ | an opaque token per record, changed by any change to it | bound | C-B1.1 |
| $K^{\mathrm{der}} \subseteq K$; $\mathrm{in} : K^{\mathrm{der}} \to 2^K$ | derived variables and their inputs; computed by their authority, never written | concrete | C-P1.8 |

### 1.2 The state space

$$
x = (\xi, \sigma, y) \in X = X_D \times \Sigma_\varnothing^{\,C} \times Y_\varnothing .
$$

- The domain part $\xi$ is the world's state in the model's terms. byoo observes it, and never holds or rebuilds it (F-B28).
- The case positions $\sigma : C \to \Sigma_\varnothing$ give each case its position in the lifecycle, or none yet (section 1.4). The instance holds them, and only byoo's landings move them (C-B5.16).
- The measured losses $y \in Y_\varnothing$ are the last measurement's values and the index at which it landed, or none before the first; $\mathrm{idx}(y)$ is that index, or none. The instance holds them, and only the measurement action writes them (section 2.3).

Cases interact through $\xi$, and through conditions and losses that read every case's position. Every check conditions on the belief $\hat x = (\hat\xi, \sigma, y) \in \hat X$. Only its domain part is observed; the positions and measured losses are byoo's own, and exact. Why $y$ is held by the instance, and not in the domain or the log, is `trades/T2-measured-losses.md`. With no metric part, $Y_\varnothing = \{\varnothing\}$ and the state reduces to $(\xi, \sigma)$.

Departure DEP-1. The records give the state space as the kinds of fact (`terms.md`; C-P1, rec 4), and the 09:05 frame as the domain ontology. Here it also holds the case positions, as WP14b had it (Δ-5), and the measured losses, by the ruling on OD4 (10:26).

| Object | Type | Tier | Source |
|---|---|---|---|
| $X$; $x$ | the product above; a state | abstract; bound | CON-6; 10:26 |
| $Y = \mathbb R_{\ge 0}^{m} \times \mathbb N$; $Y_\varnothing = Y \cup \{\varnothing\}$ | loss values with the index they landed at; or none | abstract | 10:26 |
| $y$; $\mathrm{idx}$ | $Y_\varnothing$; $Y_\varnothing \to \mathbb N \cup \{\varnothing\}$ | bound; abstract | 10:26 |
| $\hat X = \hat X_D \times \Sigma_\varnothing^{\,C} \times Y_\varnothing$; $\hat x$ | beliefs; the belief a step reads | abstract; bound | CON-6 |

### 1.3 The domain dynamics

The domain ontology may declare what can change, by byoo or outside it (CON-7):

- $K^{\mathrm{ext}} \subseteq K$, the variables the world changes outside byoo;
- $\Upsilon_D \subseteq X_D \times X_D$, the transitions the world admits.

byoo changes the domain only through declared writes $\mathrm{DW}$ (C-P1.3). An outside change is a map $w \in \mathcal W$, where $\mathcal W$ holds the maps $X_D \to X_D$ that change only variables in $K^{\mathrm{ext}}$ and keep every $(\xi, w(\xi))$ in $\Upsilon_D$. byoo notices an outside change and never overwrites it (F-B23; C-B1.3). An instance's writes must lie in $\Upsilon_D$ too (section 1.4).

When the dynamics are not declared, $K^{\mathrm{ext}} = K$ and $\Upsilon_D = X_D \times X_D$: anything may change, which is the records' present reading (F-B23).

Departure DEP-2. The records declare what byoo can change (C-P1.3) and only notice outside change (F-B23). By the direction of 10:05 (Δ-18), C-P1 gains $K^{\mathrm{ext}}$ and $\Upsilon_D$, and C-B1 how an adapter reports a change.

| Object | Type | Tier | Source |
|---|---|---|---|
| $K^{\mathrm{ext}}$ | subset of $K$; $K$ when undeclared | concrete | CON-7; 10:05 |
| $\Upsilon_D$ | relation on $X_D$; all of $X_D \times X_D$ when undeclared | concrete | CON-7; 10:05 |
| $\mathrm{DW}$ | finite set of declared writes, each with its variables, consistency scope and refused-confirm outcome | concrete | C-P1.3; C-B1.6 |
| $\mathcal W$; $w$ | outside changes; one | abstract; bound | F-B23 |

### 1.4 The laws of motion

The process ontology gives the laws of motion: which actions exist, where they are possible, and where they lead (CON-9; C-P2).

- A position is $(s, q, \vartheta) \in \Sigma$: a stage $s \in S$, a step $q \in Q(s)$ of its AICC loop or none, and a status $\vartheta \in \Theta$ (C-P2.3). $\Sigma_\varnothing = \Sigma \cup \{\varnothing\}$, where $\varnothing$ is no case yet. Stages may be re-entered, and none need be final (C-P2.1). $\mathrm{stg}(\zeta) \in S_\varnothing = S \cup \{\varnothing\}$ is a position's stage, and $\varnothing$ for no case.
- $A$ is the actions, $P_a$ the parameters of action $a \in A$, and $\mathrm{Aff}_P(\zeta) \subseteq A$ the actions afforded at position $\zeta$: at $\varnothing$, the start actions of the entry stages $S_0$ (C-P2.8, C-P2.10).
- $\tau_a(\zeta, p) \in \Sigma$ is where action $a$ moves a case.
- $\mathrm{guard}(a)$ lists pairs of a strength and a named condition $\varphi \in \mathcal C$ (C-P2.5).
- $\mathrm{Pl}$ is the places where a relaxation is declared, $\mathrm{Pl}_{\zeta}$ those at position $\zeta$, and $\mathrm{cov}(\varpi)$ the guards a relaxation at place $\varpi$ departs from (C-P2.7).

A proposal $u \in \mathcal U$ is an ordinary one $(a, p, c)$, a relaxation $(a, p, c, \varpi, \mathrm{why})$ with a rationale, or the measurement $a_y \notin A$ (section 2.3), which the base supplies whenever the metric part is not null and which names no case. $\iota(u) \in A \cup \mathrm{Pl} \cup \{a_y\}$ is the name the role check reads: the action's, the place's for a relaxation, or $a_y$.

An ordinary action writes the variables $\mathrm{Wr}(a, p) \subseteq K$, within the write scope $\mathrm{Sc}_u$ at its position (section 2.2). When the writes land, the authoritative system applies their effect $\delta_{a,p}$, which changes only $\mathrm{Wr}(a,p)$.

**The update.** A permit $d \in \mathcal D$ carries what the update needs: the proposal $u$, the index $n$, the position and tokens the checks read, and for the measurement the values $L(\hat x)$ computed in its check. If $u$ passes the stale test (section 4, to follow), its writes receive the answer $o = \mathrm{ans}(d, w, \xi, \omega) \in O$, where $\omega \in \Omega$ is the answering systems' disposition. Other cases' positions never move.

| Case | $\xi^{+}$ | $\sigma^{+}_c$ | $y^{+}$ |
|---|---|---|---|
| landed | $\delta_{a,p}(w(\xi))$ | $\tau_a(\sigma_c, p)$ | $y$ |
| no write (the action writes nothing) | $w(\xi)$ | $\tau_a(\sigma_c, p)$ | $y$ |
| a declared outcome: deferred, staged or compensated | as the outcome says (C-B5.15) | as the outcome says (gap G-5) | $y$ |
| the measurement $a_y$ landed | $w(\xi)$ | no case | $(L(\hat x), n)$, from $d$ |
| refused, stale, or cannot be determined | $w(\xi)$ | $\sigma_c$ | $y$ |

The position moves only at a landing (C-B5.16). So $f : X \times \mathcal D \times W \to X$ is well defined, with the disturbances $W = \mathcal W \times \Omega$ entering $f$ and never the policy $g$ (`gds-core`, `disturbance-formalization.md`, DST-001). The base computes $\sigma^{+}$ and $y^{+}$ itself. It never computes $\xi^{+}$: the systems apply the writes and answer (F-B28; C-B1.7).

| Object | Type | Tier | Source |
|---|---|---|---|
| $S$, $S_0$; $Q(s)$; $\Theta$ | stages and entry stages; a stage's AICC steps, possibly none; statuses | concrete | C-P2.1 to C-P2.3 |
| $\Sigma$, $\Sigma_\varnothing$; $\zeta$ | positions $(s, q, \vartheta)$, and none; a position | abstract | C-P2.3 |
| $\sigma$ | $C \to \Sigma_\varnothing$ | bound | C-P2.3; C-B5.16 |
| $S_\varnothing$; $\mathrm{stg}$ | $S \cup \{\varnothing\}$; $\Sigma_\varnothing \to S_\varnothing$ | abstract | 10:21 |
| $C$; $c$ | case identifiers; one | abstract | LB7 |
| $A$; $P_a$; $\mathrm{Aff}_P$; $\tau_a$ | actions; parameters; $\Sigma_\varnothing \to 2^A$; $\Sigma_\varnothing \times P_a \to \Sigma$ | concrete | C-P2; C-B5.6 |
| $\mathcal C$, $\varphi$; $\mathrm{guard}$ | named conditions $\hat X \to \mathbb B_?$; lists of strength and condition | concrete | C-P2.5; C-K2.3 |
| $\mathrm{Pl}$; $\mathrm{cov}$ | relaxation places; the guards each departs from (gap G-4) | concrete | C-P2.7 |
| $\mathcal U$; $\iota$; $a_y$; $\mathrm{why}$ | proposals; the name a grant reads; the measurement; a rationale | abstract | C-B5.6, C-B5.13; 10:26 |
| $\delta_{a,p}$; $\mathrm{ans}$; $\Omega$, $\omega$ | a landed write's effect; the systems' answer; their dispositions | bound | F-B17; C-B1.7 |
| $O$ | answers: landed, a declared outcome, stale, cannot be determined, no write | abstract | C-B1.2, C-B1.7, C-B1.10 |
| $\mathcal D$; $d$ | permits carrying the update's inputs, or finite sets of typed refusals; one | abstract | C-B5.11 |
| $f$; $g$; $W$ | the update map; the policy; the disturbances of one step | abstract | `gds-core` |

### 1.5 The world-admissible inputs and the protocol-admissible inputs

Two admissibilities are kept apart (CON-10). What the world admits from $\xi$ is

$$
U^{\circ}(\xi) = \{\, u \in \mathcal U : u = a_y \;\lor\; \big(\mathrm{Aff}_S(a, p) \land (\xi, \delta_{a,p}(\xi)) \in \Upsilon_D\big) \,\},
$$

the proposals of action $a$ with parameters $p$ whose systems declare the affordance (C-B5.12; C-B1.9) and whose writes the world admits. The measurement writes no system.

What the protocol permits to actor $\alpha$ on the belief $\hat x$ is

$$
U_\alpha(\hat x) = U_R(\alpha, \sigma) \cap U_P(\hat x),
$$

the role factor of section 2.5 and the process factor below. The process factor's first stage, for an ordinary proposal $u = (a, p, c)$, is

$$
u \in U_P^{1}(\hat x) \iff a \in \mathrm{Aff}_P(\sigma_c) \land \mathrm{Aff}_S(a, p) \land \mathrm{Wr}(a, p) \subseteq \mathrm{Sc}_u \land \forall (\text{MUST}, \varphi) \in \mathrm{guard}(a) : \varphi(\hat x) = \top \land \forall (\text{MUST NOT}, \varphi) \in \mathrm{guard}(a) : \varphi(\hat x) = \bot .
$$

- A condition that cannot be determined refuses as such (C-K2.8). SHOULD and SHOULD NOT guards define no membership: they give the warnings $\mathrm{Warn}$, which never block (C-P2.5).
- A relaxation is in $U_P^{1}(\hat x)$ when $\varpi \in \mathrm{Pl}_{\sigma_c}$, a rationale is given, and every condition holds but the guards in $\mathrm{cov}(\varpi)$ (C-P2.7).
- $a_y \in U_P^{1}(\hat x)$ always.

The second stage keeps the proposals whose estimate passes the rule, where one is declared (section 2.3). An ordinary proposal or relaxation of action $a$ stays if $a \notin \operatorname{dom}(\mathrm{rule})$ or $\mathrm{rule}(a)$ holds on $\Delta(\hat x, u)$; the measurement always stays, since $\operatorname{dom}(\mathrm{rule}) \subseteq A$. This gives $U_P(\hat x) \subseteq U_P^{1}(\hat x)$.

**The protocol only restricts.** Each instance must satisfy $(\xi, \delta_{a,p}(\xi)) \in \Upsilon_D$ at every state $\xi$, for every action $a$ and parameters $p$ its systems afford. $U_P^{1}$ requires that affordance, which is the systems' declaration and not a belief. So $U_\alpha(\hat x) \subseteq U^{\circ}(\xi)$ for every belief. A stale belief can only make the protocol permit what it would refuse on the world's state; the stale test refuses that at landing (section 4). The protocol never enlarges what the world admits.

| Object | Type | Tier | Source |
|---|---|---|---|
| $U^{\circ}$ | $X_D \to 2^{\mathcal U}$ | abstract | CON-10; 10:05 |
| $\mathrm{Aff}_S$ | on pairs $(a, p)$ with $a \in A$, $p \in P_a$, to $\mathbb B$ | bound | C-B5.12; C-B1.9 |
| $U_\alpha$; $U_P^{1}$, $U_P$ | protocol-admissible proposals; the process factor's two stages | abstract | CON-10; mission R-4, R-16 |
| $\mathrm{Warn}$ | the SHOULD and SHOULD NOT guards that fail | abstract | C-P2.5 |
| $\mathbb B$; $\mathbb B_?$ | $\{\top, \bot\}$; with cannot be determined | abstract | C-K2.8; CON-30 |

## 2. Parts and null parts

### 2.1 The parts

The parts are independent policies (CON-22). Only the domain and the process are required. Every other part may be null, and the architecture still works: roles, metrics and logs are layered in as a real system needs them, never forced (CON-23).

| Part | Declares (concrete) | Its policy | When null |
|---|---|---|---|
| Domain, required | $K$, $X_k$, $\mathrm{DW}$, $K^{\mathrm{der}}$, $\mathrm{in}$, event kinds $E_D$; optionally $K^{\mathrm{ext}}$, $\Upsilon_D$ | the model and its dynamics (1.1, 1.3) | never null; undeclared dynamics as in 1.3 |
| Process, required | $S$, $S_0$, $Q$, $\Theta$, $A$, $P_a$, $\mathrm{Aff}_P$, $\tau_a$, $\mathcal C$, $\mathrm{guard}$, $\mathrm{Pl}$, $\mathrm{cov}$, event kinds $E_P$ | the laws of motion (1.4) | never null |
| Metric vector | $m$ losses, each with input names $\mathrm{In}_i$, a conditioning map $\mathrm{cond}_i$ and a tolerance $\varepsilon_i$; a version | the losses $L$ (2.3) | $m = 0$: $L$ maps to $\mathbb R^{0}$, there is no $a_y$, $Y_\varnothing = \{\varnothing\}$, and any potential is constant |
| Logging policy | stores $\mathcal S$; base kinds named, $N_B$; the log map $\mathrm{Log}$ | the logging rules (2.4) | no store and no rule: $T(e) = \bot$ for every event |
| Role policy | roles $R$; the mapping $\mu$ from claims to roles | populations and permission (2.5) | one role: $R = \{\mathrm{none}\}$, held by every verified actor |

The minimal class declares only the domain and the process. Any verified actor may take any afforded action, no loss exists, and byoo persists its record only in the verbose mode (section 2.4).

Departure DEP-3. Mission R-1 lists five parts, and allows only an empty metric vector and a one-role role policy; mission R-9 gives every class a logging policy. By the ruling of 10:43, every part but the domain and the process may be null.

### 2.2 Couplings and cross terms

A coupling is a declared relation between two parts' symbols, and the only way one part's map reads the other's. Present, it is a cross term layered on the parts. Null, neither map reads the other. A coupling with a null part is null.

| Coupling | Declares (concrete) | Cross term | When null |
|---|---|---|---|
| C-K1 role–process | grants $\Gamma$ | $U_R$ reads action and place names and stages | $U_R(\alpha, \sigma) = \mathcal U$ for every verified $\alpha$ (DEP-4) |
| C-K2 process–domain | $K_\varphi$ for each condition; scopes $\mathrm{Sc}$; each action's writes $\mathrm{Wr}$ (gap G-1) | conditions read $\hat\xi$ on $K_\varphi$; writes lie within $\mathrm{Sc}$ | conditions read no domain variable; $\mathrm{Wr}$ and every scope are empty, so no action writes |
| C-K3 domain–metric | bindings $\beta_i$ of input names to variables | $L$ reads $\hat\xi$ | $L$ reads no domain variable |
| C-K4 process–metric | the rule map $\mathrm{rule}$; bindings $\beta_i$ of input names to $\sigma$; conditions that read $\mathrm{idx}(y)$ | $U_P$ reads $\Delta$; $L$ reads positions (DEP-5); guards read when the losses were last measured (DEP-6) | no action needs an estimate; $L$ reads no position; no guard reads $y$ |
| C-K5 process–logging | process kinds named, $N_P$, with $\mathrm{Log}$ | $T$ reads process kinds; $\mathrm{Log}$ reads $\sigma$ | no process event is named |
| C-K6 domain–logging | domain kinds named, $N_D$, with $\mathrm{Log}$ | $T$ reads domain kinds; $\mathrm{Log}$ reads $\hat\xi$ | no domain event is named |

Departure DEP-7. The records refuse a class whose parts need a coupling it lacks: conditions with no C-K2, losses with no C-K3, and so on (C-K2.2, C-K3.2, C-K4.2, C-K5.2, C-K6.2; matrix check M-2). Here every coupling is optional and its null is the column above, by the directions of 09:05 (couplings are optional, layered on the parts) and 10:43.

The write scope at position $\zeta$ for action $a$ with parameters $p$ is $\mathrm{Sc}(\zeta; a, p) = \mathrm{Sc}(s) \cap \mathrm{Sc}(s, q)$ at $\zeta = (s, q, \vartheta)$, $\mathrm{Sc}(s)$ when the stage has no step, and the scope of $\tau_a(\varnothing, p)$ at $\zeta = \varnothing$ (C-K2.5, C-K2.6; gap G-6). An undeclared scope is empty. For a proposal $u$ of action $a$ on case $c$, $\mathrm{Sc}_u = \mathrm{Sc}(\sigma_c; a, p)$.

The four pairs domain–role, metric–logging, metric–role and logging–role stay structural zeros: no coupling joins them (`coupling-analysis.md` 2.1). The estimate reaches the log through the base's own events (section 2.4), not through a metric–logging coupling.

**A role reaches the domain only through the process** (CON-13; 08:48). Write $\Gamma^{\ast} \subseteq R \times (A \cup \mathrm{Pl} \cup \{a_y\}) \times S_\varnothing$ for the grants with each stage-free grant expanded to every stage (section 2.5). Since a write outside the scope refuses the whole action, the variables role $r$ can write are

$$
\mathrm{Reach}(r) = \bigcup \{\, \mathrm{Wr}(a, p) : \zeta \in \Sigma_\varnothing,\; a \in \mathrm{Aff}_P(\zeta),\; p \in P_a,\; \mathrm{Wr}(a, p) \subseteq \mathrm{Sc}(\zeta; a, p),\; (r, a, \mathrm{stg}(\zeta)) \in \Gamma^{\ast} \lor \exists\, \varpi \in \mathrm{Pl}_{\zeta} : (r, \varpi, \mathrm{stg}(\zeta)) \in \Gamma^{\ast} \,\}.
$$

It is composed of the grants, the affordances, the writes and the scopes, and none of them declares it. $\mathrm{Reach}^{\ast}(r)$ closes it under derivation: it adds each derived variable $k$ whose inputs $\mathrm{in}(k)$ meet it.

| Object | Type | Tier | Source |
|---|---|---|---|
| $\Gamma$ | subset of $R \times (A \cup \mathrm{Pl} \cup \{a_y\}) \times (S_\varnothing \cup \{\ast\})$ | concrete | C-K1; 10:21 |
| $K_\varphi$; $\mathrm{Sc}$; $\mathrm{Wr}$ | variables a condition reads; stage and step to a subset of $K$; action and parameters to a subset of $K$ | concrete | C-K2.3, C-K2.5, C-K2.7 |
| $\beta_i$ | $\mathrm{In}_i \to K \cup \{\sigma\}$ | concrete | C-K3.3; 10:23 |
| $\mathrm{rule}$ | partial map from $A$ to the rule forms $\mathcal R$ | concrete | C-K4.3 |
| $N_P$, $N_D$ | subsets of $E_P$, $E_D$ | concrete | C-K5; C-K6 |
| $\Gamma^{\ast}$ | the expanded grants | abstract | 10:21 |
| $\mathrm{Reach}$, $\mathrm{Reach}^{\ast}$ | role to a subset of $K$ | n/a | `coupling-analysis.md` 2.1 |

### 2.3 The losses, the estimate and the measurement

The losses are non-negative surrogates (CON-15). Loss $i$ on a belief is

$$
L_i(\hat x) = \mathrm{cond}_i\big(\ell_i(\hat x \circ \beta_i)\big) \in \mathbb R_{\ge 0},
$$

where the oracle $\ell_i$ (C-B2) receives each input name's value: $\hat\xi$ at the variable it is bound to, or $\sigma$. $L = (L_1, \ldots, L_m)$ reads $\hat\xi$ and $\sigma$, never $y$, and each $L_i$ is reported against its tolerance $\varepsilon_i$ (C-P3.3). A malformed oracle output, or one outside $\mathbb R_{\ge 0}$, refuses as malformed; an oracle that cannot evaluate refuses as cannot be determined (F-B29; C-B5.10).

Departure DEP-5. The records let a loss read domain kinds only (C-K3; C-P3.7). By the ruling on OD3 (10:23, Δ-3), it may read the case positions too.

Two computations are held apart (CON-16; 10:27).

- **The estimate** is the loss the state would have after a proposed action, and with it the change in loss conditioned on that action. With $\tilde x(\hat x, u)$ the belief as if $u$ had landed ($\hat\xi$ with its writes applied, gap G-3, and $\sigma_c$ moved to $\tau_a(\sigma_c, p)$),
  $$
  \hat L(\hat x, u) = L(\tilde x(\hat x, u)) \in \mathbb R_{\ge 0}^{m}, \qquad \Delta(\hat x, u) = \hat L(\hat x, u) - L(\hat x) \in \mathbb R^{m}.
  $$
  It is computed inside the check of an action in $\operatorname{dom}(\mathrm{rule})$ and nowhere else. It writes nothing to $X$. The logging policy may record it, with the action, as the justification for taking it (section 2.4; CON-20). The rule $\mathrm{rule}(a)$ holds when $\Delta_i \le 0$ for every $i$ (elementwise), when $\nu^{\top} \Delta \le 0$ for declared weights $\nu$ (directional), or always, with the estimate shown (inform only) (C-P3.5).
- **The measurement** is the loss of the current state. It is the action $a_y$, proposed on demand and checked like any other: identity, the role check, and the stale test on the oracle inputs it read. Its landing writes $y^{+} = (L(\hat x), n)$ and nothing else (section 1.4). The process may require it through guards that read whether and when a measurement landed, $\mathrm{idx}(y)$, never the loss values: for example, a MUST that some measurement has landed before a case may be closed.

The example is deliberately one the state can evaluate. A rule such as "measured since the case entered its stage" would need each case's stage-entry index, which the state does not hold and no ruling adds. A gate on a loss value is a different matter, held for the chief engineer (C-K2.4, C-K4.8).

In control terms the estimate is a one-step prediction conditioned on an action, and the measurement is an output sampled from the current state and held. Neither feeds the other: $\hat L$ and $\Delta$ never enter $X$, and $y$ enters $X$ only through a landing. A game is analysed by both (CON-17; a later section).

Departure DEP-8. The records compute losses only where an action needs an estimate, never as an action, and never write them to state (C-P3.6, C-K4.5, F-B18; mission R-7). By the rulings on OD4 (10:26, 10:27, Δ-12), the measurement is an action whose landing writes to the shared state.

Departure DEP-6. Under C-K2.3 every named condition reads domain kinds. Here a condition reads $\hat\xi$ on $K_\varphi$, the positions $\sigma$, and $\mathrm{idx}(y)$, so that the process can state when the measurement must be made (10:26). It never reads the loss values in $y$ (C-K2.4, C-K4.8).

| Object | Type | Tier | Source |
|---|---|---|---|
| $m$; $i$ | number of losses; a loss index | concrete | C-P3.2 |
| $\mathrm{In}_i$; $\mathrm{cond}_i$; $\varepsilon$ | input names; raw output to $\mathbb R_{\ge 0}$; tolerances in $\mathbb R_{\ge 0}^{m}$ | concrete | C-P3.1, C-P3.3, C-P3.7 |
| $\ell_i$ | the oracle: input values to a raw output | bound | C-B2 |
| $L$ | $\hat X \to \mathbb R_{\ge 0}^{m}$, reading $\hat\xi$ and $\sigma$ only | abstract | CON-15; 10:23 |
| $\tilde x$; $\hat L$; $\Delta$ | the as-if belief; $\hat X \times \mathcal U \to \mathbb R_{\ge 0}^{m}$; $\hat X \times \mathcal U \to \mathbb R^{m}$ | abstract | C-K3.6; CON-16 |
| $\mathcal R$; $\nu$ | rule forms: elementwise, directional, inform only; weights in $\mathbb R_{\ge 0}^{m}$ | abstract; concrete | C-P3.5 |

### 2.4 The raw event log, the verbose mode and the logging rules

byoo's log records what byoo did and observed: proposals, checks, decisions, writes and reads. It is not the history of the world, which the systems hold and byoo never rebuilds (CON-18; F-B28). It runs in stages (CON-19; 09:53).

1. **The raw event log.** Step $n$ raises a finite set of events $\mathcal E_n$. Each event $e$ has a kind $\mathrm{kind}(e) \in E = E_P \cup E_D \cup E_B$, a case, the index $n$, the actor $\alpha$ and roles $\rho(\alpha)$, and a payload. The base raises them always, whatever the class declares. The base's own kinds $E_B$ include refusals, checks, landings and the measurement; a decision's event carries the estimate where one was computed.
2. **The verbose mode.** $\chi \in \mathbb B$ is set by the instance, on unless turned off. When $\chi = \top$, every event of $\mathcal E_n$ is persisted whole, with its full payload, to the instance's verbose store $\mathcal S_\chi$. It may run in production, and can be turned off because of volume (CON-21; 10:47, 10:48).
3. **The logging rules.** Independent of $\chi$, the trigger is $T(e) = [\mathrm{kind}(e) \in N_P \cup N_D \cup N_B]$, and the log map gives a triggered event's payload $\mathrm{Log}(e, \sigma, \hat\xi)$. It reads $\sigma$ only for kinds named through C-K5, $\hat\xi$ only for kinds named through C-K6, and never $y$. It may include a decision's estimate, which the event carries, as the action's justification (CON-20; 10:28).
4. **The logging pipeline.** It writes each persisted event as $z_e = (\mathrm{Env}(e), \text{payload})$ and appends it to the partition, by case and time, of each store it goes to. The envelope holds an id from content, the case, the time, the actor and roles, the versions in force, the kind, the content hash $H$ and the provenance (C-B3). The link to the predecessor's hash is provisional (C-B3.8).

So an event goes to $\mathcal S_\chi$ when $\chi = \top$, and to the stores named for it when $T(e) = \top$; an event with neither is not persisted, and the base keeps no raw event beyond its step. Every landing is logged whenever the verbose mode is on or a logging rule names it (Δ-16, as read by OD6). With the verbose mode off and no logging rules, byoo persists nothing, and the writes to the systems are the record (10:43). No check reads $\mathcal E_n$ or a store (C-P4.6; F-B28).

Departure DEP-9. WP14b's trigger logged every landing; the records log an ordinary landing only when the policy names it (F-B31; C-P4.1; C-K5.6), and every deviation always (C-P2.7; mission R-8); mission R-9 has byoo log exactly what the policy states. By the rulings on OD6 (10:47, 10:48), the verbose mode persists the raw event log and can be turned off, and the logging rules are independent of it. A deviation is a landing, and is logged on the same terms.

| Object | Type | Tier | Source |
|---|---|---|---|
| $E$; $E_B$ | event kinds; the base's own | abstract | CA 2.4 |
| $E_P$, $E_D$ | the process's and the domain's event kinds | concrete | C-P2.9; C-P1.5 |
| $\mathfrak E$; $e$; $\mathrm{kind}$ | events; one; its kind | abstract | C-B3 |
| $\mathcal E_n$ | finite subset of $\mathfrak E$ | bound | 09:53 |
| $\chi$; $\mathcal S_\chi$ | $\mathbb B$, on by default; the verbose store | bound | CON-21 |
| $T$ | $\mathfrak E \to \mathbb B$, from the named kinds | abstract | C-P4.1 |
| $N_B$; $\mathrm{Log}$ | subset of $E_B$; event, positions and observation to a payload | concrete | C-P4.2; C-K5.4, C-K6.4 |
| $\mathcal S$ | the stores the policy names, bound by the instance to backends | concrete | C-P4.3 |
| $\mathrm{Env}$; $H$ | the envelope; the content hash | abstract | C-B3 |
| $z_e$; $Z$ | a persisted entry; every partition's contents | bound | C-B3.6 |

### 2.5 Roles, permission assignment and attribution

**Identity at the boundary.** A request carries a credential $\kappa$, most likely a token sent with the message (CON-12). The instance's authority verifies it and returns the actor $\alpha \in \mathcal A$, an issuer and subject, with claims $\gamma$. The actor's roles are $\rho(\alpha) = \bigcup_{\gamma} \mu(\gamma) \subseteq R$ (C-B4; C-B4.3). The credential is never kept, and never appears in a refusal, an event or the log (C-B4.4). A credential that fails verification refuses the action, whatever the role policy. Identity enters at this one point and nowhere else.

**Permission by role, with grants that may name a stage.** A grant $(r, \iota(u), s) \in \Gamma$ with $s \in S_\varnothing$ permits role $r$ to take the action or place named while the case is at stage $s$; at $\varnothing$, for a start action or the measurement. A grant $(r, \iota(u), \ast)$ names no stage and holds at every stage. $\Gamma^{\ast}$ is $\Gamma$ with each such grant expanded to every $s \in S_\varnothing$. The measurement, which names no case, reads $\varnothing$; for any other proposal on case $c$, write $\mathrm{stg}(\sigma_c)$. The role factor is

$$
U_R(\alpha, \sigma) = \{\, u \in \mathcal U : \exists\, r \in \rho(\alpha),\; (r, \iota(u), \mathrm{stg}(\sigma_c)) \in \Gamma^{\ast} \,\},
$$

with $\varnothing$ in place of $\mathrm{stg}(\sigma_c)$ for the measurement. It reads the actor's roles, the name and the stage: never the actor, the domain or the measured losses. So a role reaches the domain only through the process (CON-13). The role and process factors share no side effect, so they may run in either order. How a grant of a confirm step (C-K1.6) enters is gap G-10, for a later section.

Departure DEP-10. The records key a grant by the action's name alone (C-K1.1, C-K1.4; C-P5.4, C-P5.5; C-B5.8), and mission R-4 and R-16 have the role check read only the actor's roles, neither check reading the other's inputs. By the ruling on OD1 (10:21, Δ-1), a grant may name a stage, so both factors read it.

**Attribution to the actor.** Every raw event carries $\alpha$ and $\rho(\alpha)$, and every persisted envelope carries them (F-B32, F-B34; mission R-8). Permission never reads who the actor is; attribution always names them (CON-11; 09:50). When nothing is persisted, attribution remains only in what the systems written record.

**Populations.** Actors with the same $\rho(\alpha)$ are interchangeable to the base: they are one player type (CON-2, CON-11).

**The empty role policy.** With the role policy null, $R = \{\mathrm{none}\}$, $\mu(\gamma) = \{\mathrm{none}\}$ for every claim, and $\Gamma = \{\mathrm{none}\} \times (A \cup \mathrm{Pl} \cup \{a_y\}) \times \{\ast\}$. Then $U_R(\alpha, \sigma) = \mathcal U$ for every verified $\alpha$, and the agents are of one type (CON-14). With roles declared and $\Gamma$ null, $U_R$ is the same, and the roles sort actors into populations only.

Departure DEP-4. The records require the role–process coupling and refuse an actor whose roles hold no grant (C-K1.2, C-K1.5, C-K1.6; matrix check M-2; mission R-16). By the ruling on OD2 (10:23, Δ-2), the coupling is optional, and an empty role policy falls back to one role, none.

| Object | Type | Tier | Source |
|---|---|---|---|
| $\kappa$ | a credential, a token | bound | CON-12; C-B4.4 |
| $\mathcal A$; $\alpha$ | actors, verified identities; one | bound | C-B4.3; F-B36 |
| $\gamma$ | a claim or group the authority returns | bound | C-P5.2 |
| $R$; $r$; $\mu$ | roles; one; claim to a subset of $R$ | concrete | C-P5.2 |
| $\rho$ | actor to a subset of $R$, the union of $\mu$ over the actor's claims | abstract | C-B4; F-B36 |
| $\mathrm{none}$ | the one role of a null role policy | abstract | CON-14; 10:23 |
| $\ast$ | the mark of a grant that names no stage | abstract | 10:21 |
| $U_R$ | actor and positions to a subset of $\mathcal U$ | abstract | C-K1; mission R-16 |
