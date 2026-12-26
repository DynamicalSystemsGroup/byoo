# The functional architecture as a multi-agent dynamical system

WP14b, deliverable D-1. This file states the functional architecture (`functional.md`) as a multi-agent dynamical system in the Generalized Dynamical Systems (GDS) formalism that DSG's `gds-core` implements. It covers:

- each part of a class and each coupling, in mathematical form (sections 2 and 3);
- one step, and the sequence of states it generates (section 4);
- how a class is drawn as a multi-agent influence diagram and mapped to a computation DAG (section 5).

It adds no requirement. Every object traces to a record id (section 6). Where the chief engineer's frame (`MISSION-2-decisions.md`, 26 Dec 09:05) and the records differ, the spec follows his frame and lists the difference as a decision for him. Where the formalisation finds a gap in the records, it names it. Both lists are in section 7. Figures 8 and 9 (`figures/f8-maid.svg`, `figures/f9-step-dag.svg`) draw sections 5.2 and 5.3.

**How to read it.**
- "F-", "LB", "CA-" and "C-" ids are the architecture records'. "Mission R-n" and "mission Gn" are `MISSION-2.md`'s.
- `gds-core` is cited by file in the reference clone at `1285009`, read by file reads only.
- Time is indexed by $n$, one index per proposal the base processes (section 4.5).
- Where this file renames a `gds-core` symbol to avoid a clash, it says so.

## 1. Symbols

Every symbol used later is defined here, with its set or type. No symbol has two meanings.

### 1.1 The domain

| Symbol | Set or type | Meaning | Record |
|---|---|---|---|
| $K$ | finite set | kinds of fact the domain ontology declares | C-P1 |
| $X_k$ | set | the values of kind $k$ | C-P1 |
| $X_D = \prod_{k \in K} X_k$ | set | the domain state space | C-P1 |
| $\xi \in X_D$ | | a domain state; $\xi_k$ is its value at kind $k$ | |
| $\mathrm{tok}_k(\xi)$ | opaque token | the token of the record holding kind $k$; it differs after any change, by anyone | C-B1.1 |
| $\hat\xi$ | | an observation of $\xi$: each $\xi_k$ read with its token, source and time | C-B1.5; F-B22 |
| $K^{\mathrm{der}} \subseteq K$; $\mathrm{in}(k) \subseteq K$ | | derived kinds and the kinds each derives from; the value is computed by its authority, outside the core, and is never written | C-P1.8 |
| $\mathcal W$ | set of maps $X_D \to X_D$ | outside changes; $w \in \mathcal W$ is one; $\xi \oplus w := w(\xi)$ | F-B23 |
| $\mathcal D_w$ | finite set | declared writes; each names its kinds, its consistency scope, and the outcome a refused confirm leaves | C-P1.3; C-B1.6 |
| $O$ | set | an adapter's answer to a write: landed; deferred, staged or compensated (the declared outcome); stale; cannot be determined | C-B1.2, C-B1.7, C-B1.10; C-B5.15 |

### 1.2 The process

| Symbol | Set or type | Meaning | Record |
|---|---|---|---|
| $S$; $S_0 \subseteq S$ | finite sets | lifecycle stages; entry stages | C-P2.1; LB4 |
| $Q(s)$ | ordered cycle | the AICC steps of stage $s$ (ask, ingest, conform, confirm), or empty | C-P2.2; LB5 |
| $\Theta$ | finite set | step statuses | C-P2.3 |
| $\Sigma$ | set | case positions $(s, q, \vartheta)$, with $q \in Q(s)$ or no step, and status $\vartheta \in \Theta$ | C-P2.3; LB7 |
| $\Sigma_\varnothing = \Sigma \cup \{\varnothing\}$ | | a position, or no case | C-P2.10 |
| $C$ | countable set | case identifiers | LB7 |
| $\sigma : C \to \Sigma_\varnothing$ | map | the positions of all cases | C-P2.3 |
| $A$ | finite set | action names the process declares | C-P2 |
| $P_a$ | set | the parameter space of action $a$ | C-B5.6 |
| $\mathrm{Pl}$ | finite set | deviation places the process declares | C-P2.7 |
| $\mathcal U$ | set | proposals: $(a, p, c)$, or a deviation $(a, p, c, \pi, \text{why})$ at place $\pi \in \mathrm{Pl}$ with a rationale | C-B5.6, C-B5.13 |
| $\iota(u)$ | $A \cup \mathrm{Pl}$ | what the role check reads: the action's name, or the place's for a deviation | C-B5.8 |
| $\mathrm{Aff}_P : \Sigma_\varnothing \to 2^A$ | map | actions the process affords at a position; at $\varnothing$, the start actions of entry stages | C-P2.8, C-P2.10 |
| $\mathrm{Aff}_S(a,p)$ | $\{\top, \bot\}$ | whether each system the action writes or calls declares the affordance, through its adapter | C-B5.12; C-B1.9 |
| $\mathbb B_? = \{\top, \bot, ?\}$ | set | holds, fails, cannot be determined | C-K2.8 |
| $\Phi$ | finite set | conditions in guards. A process-state condition reads only $\sigma_c$, with no coupling (CA section 5, row 1). A named condition reads only observed kinds $K_\varphi$ | C-P2.5; C-K2.3 |
| $\varphi(\sigma_c, \hat\xi)$ | $\mathbb B_?$ | the value of condition $\varphi$ | C-K2.3, C-K2.8 |
| $\mathrm{guard}(a)$ | finite list | pairs (strength, $\varphi$), strength one of MUST, MUST NOT, SHOULD, SHOULD NOT, MAY, MAY NOT | C-P2.5; LB6 |
| $\mathrm{cov}(\pi)$ | subset of guards | the guards a deviation at place $\pi$ departs from (section 7.2, gap G-4) | C-P2.7 |
| $\tau_a : \Sigma_\varnothing \times P_a \to \Sigma$ | map | the position action $a$ moves a case to | C-P2.10; LB4 |
| $\mathrm{Wr}(a,p) \subseteq K$ | | the kinds of the declared writes action $a$ makes with parameters $p$ (where this is declared: gap G-1) | C-K2.7 |
| $\delta_{a,p} : X_D \to X_D$ | map | the effect of those writes when they land; it changes only kinds in $\mathrm{Wr}(a,p)$ | C-P1.3 |

### 1.3 The metric vector

| Symbol | Set or type | Meaning | Record |
|---|---|---|---|
| $m \ge 0$ | integer | the number of losses | C-P3.2 |
| $\mathrm{In}_i$; $\ell_i$ | names; map to $\mathbb R_{\ge 0}$ | oracle $i$'s input names, and the oracle on them | C-P3.7; C-B2 |
| $\varepsilon \in \mathbb R_{\ge 0}^m$ | | tolerances | C-P3.3 |
| $\mathcal R$ | set | improvement rules: elementwise; directional with weights $\nu \in \mathbb R_{\ge 0}^m$; inform only | C-P3.5; mission G4 |
| $\hat\xi^{+}(\hat\xi, u)$ | | the observed state as if $u$ had landed (gap G-3) | C-K3.6 |

### 1.4 The log

| Symbol | Set or type | Meaning | Record |
|---|---|---|---|
| $E = E_P \cup E_D \cup E_B$ | finite set | event kinds of the process, the domain and the base | C-P2.9; C-P1.5; CA 2.4 |
| $\mathfrak E$ | set | events; an event $e$ has $\mathrm{kind}(e) \in E$, a case, the index $n$, and a payload | C-B3 |
| $\mathrm{Env}(e)$ | | the envelope the base builds | C-B3; LB10 |
| $H$ | map to byte strings | the content hash | C-B3 |
| $\mathcal S$; partitions | finite set | the stores the policy names; each holds partitions by case and time, fixed by the base | C-P4.3; C-B3.7 |
| $Z^{(s,\pi)}$ | finite sequence | partition $\pi$ of store $s$, append only | C-B3.6 |

### 1.5 Roles

| Symbol | Set or type | Meaning | Record |
|---|---|---|---|
| $\mathcal A$ | set | actors; the base holds none | F-B36 |
| $R$ | finite set | roles | C-P5 |
| $\mu$ | map from claims or groups to $2^R$ | the role policy's mapping | C-P5.2 |
| $\rho(\alpha) \subseteq R$ | | actor $\alpha$'s roles: $\mu$ of the claims the authority verifies | C-B4; F-B36 |

### 1.6 Couplings, steps and outputs

These are defined in sections 3 and 4 and gathered here.

| Symbol | Set or type | Meaning | Record |
|---|---|---|---|
| $\Gamma \subseteq R \times (A \cup \mathrm{Pl} \cup \text{confirm steps})$ | relation | grants | C-K1.3, C-K1.6 |
| $K_\varphi \subseteq K$ | | the kinds a named condition reads | C-K2.3 |
| $\mathrm{Sc}(s)$, $\mathrm{Sc}(q)$ | subsets of $K$ | what a stage, and a step, may write; empty when undeclared | C-K2.5 |
| $\beta_i : \mathrm{In}_i \to K$ | map | oracle input bindings | C-K3.3 |
| $\mathrm{rule} : A \rightharpoonup \mathcal R$ | partial map | which actions need an estimate, under which rule | C-K4.3 |
| $N_P \subseteq E_P$, $N_D \subseteq E_D$, $N_B \subseteq E_B$ | | triggering kinds: through C-K5, through C-K6, named directly | C-P4.2; C-K5; C-K6 |
| $\mathrm{Log}_\kappa : \mathfrak E \times X \to$ payloads | map | what is logged for kind $\kappa$: process state for C-K5, declared facts for C-K6 | C-K5.4; C-K6.4 |
| $x = (\xi, \sigma) \in X = X_D \times \Sigma_\varnothing^{\,C}$ | | the state | section 7, Δ-5 |
| $L$, $\Delta$, $U_R$, $U_P^1$, $U_P$, $U_\alpha$, $\mathrm{Warn}$, $\mathcal D$, $\mathrm{Ev}$, $T$ | | defined in sections 2 and 4 | |

## 2. The five parts

### 2.1 The domain ontology: the state space

The domain ontology declares $K$, the values $X_k$, the declared writes $\mathcal D_w$, the derived kinds with their inputs, and its event kinds $E_D$ (C-P1). Its state space is $X_D$.

The base does not hold $\xi$ and never rebuilds it (F-B28). It reads an observation $\hat\xi$ through a domain adapter, each value with its token, source and time (C-B1.1, C-B1.5). A derived kind's value is computed by its authority and read with its inputs (C-P1.8).

Between a read and a landing the state may change by an outside change $w$, which no action of the base causes, and which the base notices and never overwrites (F-B23; C-B1.3). In `gds-core` terms $w$ is a disturbance: it bypasses the policy and enters the update only (`docs/framework/design/disturbance-formalization.md`, the partition into controlled inputs and disturbances, and check DST-001).

### 2.2 The process ontology: the laws of motion

A case's position is $\sigma_c = (s, q, \vartheta)$: a stage, a step of that stage's AICC loop if it has one, and the step's status (C-P2.3). Stages may be re-entered, and none need be final (C-P2.1). A loop sits inside a stage, and no lifecycle sits inside a step (C-P2.2).

**Write scope at a position.** A step's scope lies inside its stage's, and an undeclared scope is empty (C-K2.5, C-K2.6):

$$
\mathrm{Sc}(s, q, \vartheta) = \mathrm{Sc}(s) \cap \mathrm{Sc}(q), \qquad \mathrm{Sc}(s, \text{no step}, \vartheta) = \mathrm{Sc}(s).
$$

**The first stage of the state check.** For an ordinary proposal $u = (a, p, c)$:

$$
U_P^1(\sigma, \hat\xi) \ni u \iff a \in \mathrm{Aff}_P(\sigma_c) \;\land\; \mathrm{Aff}_S(a,p) \;\land\; \forall (\text{MUST}, \varphi) \in \mathrm{guard}(a) : \varphi(\sigma_c, \hat\xi) = \top \;\land\; \forall (\text{MUST NOT}, \varphi) : \varphi(\sigma_c, \hat\xi) = \bot \;\land\; \mathrm{Wr}(a,p) \subseteq \mathrm{Sc}(\sigma_c).
$$

- A guard whose condition is $?$ refuses as cannot be determined, never as met or broken (C-K2.8).
- An absent affordance refuses as not afforded, naming whose declaration failed. A write beyond the scope refuses as not permitted (C-B5.12).
- SHOULD and SHOULD NOT guards define no membership. They define the warnings $\mathrm{Warn}(\sigma, \hat\xi, u)$, which never block (C-P2.5).
- A deviation $(a, p, c, \pi, \text{why})$ is in $U_P^1$ when $\pi$ is declared at $\sigma_c$, a rationale is given, and every condition above holds except the guards in $\mathrm{cov}(\pi)$. Otherwise it refuses as not permitted (C-P2.7, C-B5.13).

**The second stage, the estimate,** is section 2.3. The process-admissible set is

$$
U_P(\sigma, \hat\xi) = \{\, u \in U_P^1(\sigma, \hat\xi) \;:\; a \notin \operatorname{dom}(\mathrm{rule}) \;\lor\; \mathrm{rule}(a) \text{ holds on } \Delta(\hat\xi, u) \,\}.
$$

**The laws of motion.** When a permitted proposal lands with adapter answer $o$:

- the position moves: $\sigma^{+}_c = \tau_a(\sigma_c, p)$;
- if $o$ is landed, the domain state becomes $\xi^{+} = \delta_{a,p}(\xi \oplus w)$, which changes only kinds in $\mathrm{Wr}(a,p) \subseteq \mathrm{Sc}(\sigma_c)$;
- if $o$ is a declared outcome, the system is as that outcome says, and the case's position is as the outcome says (C-B5.15). How the position follows each outcome is gap G-5.

The base moves $\sigma$ itself. It never computes $\xi^{+}$: the authoritative system applies the write and answers $o$ (F-B28; C-B1.7). In `gds-core` terms the two updates are Mechanisms, "the only blocks that write to state" (`docs/framework/guide/blocks.md`).

### 2.3 The metric vector: non-negative surrogates

The vector declares $m$ losses, each with a tolerance $\varepsilon_i$, the rules, and a version (C-P3). Through the domain–metric coupling, the level of loss $i$ on an observed state is

$$
L_i(\hat\xi) = \ell_i(\hat\xi \circ \beta_i) \in \mathbb R_{\ge 0}.
$$

It is reported against $\varepsilon_i$ (C-P3.3). The aim is a declared tolerance around zero (mission G4).

The chief engineer's $y_i = \mathrm{Loss}_i(x, u)$ is read as the loss after the proposed action, $y_i = L_i(\hat\xi^{+}(\hat\xi, u))$. The estimated change is

$$
\Delta(\hat\xi, u) = L(\hat\xi^{+}(\hat\xi, u)) - L(\hat\xi) \in \mathbb R^m.
$$

The rule $\mathrm{rule}(a)$ holds when:
- elementwise: $\Delta_i \le 0$ for every $i$;
- directional: $\nu^{\top} \Delta \le 0$;
- inform only: always, with the estimate shown.

Both $L$ and $\Delta$ are computed only where the process–metric coupling names the action. They are never computed at every step, and the vector is never summed unless a weighting is declared (C-P3.6; C-K4.5). An oracle output outside $\mathbb R_{\ge 0}^m$ refuses as malformed. An oracle that cannot evaluate refuses as cannot be determined (F-B29; C-B5.10).

### 2.4 The logging policy: a trigger, a log map and an output record

A step produces a finite set of events $\mathcal E_n \subseteq \mathfrak E$ (section 4.2). Each kind comes from one of three sources:

- the process, through the process–logging coupling;
- the domain, through the domain–logging coupling;
- the base itself: refusals, checks, metric computations and authority results, named directly (CA 2.4).

The trigger is

$$
T(e) = [\,\mathrm{kind}(e) \in N_P \cup N_D \cup N_B\,] \;\lor\; [\,e \text{ is a landed deviation}\,],
$$

so nothing is logged but what the policy names, except a deviation, which always is (C-P4.1; C-P2.7).

A triggered event is logged as $z_e = (\mathrm{Env}(e), \mathrm{Log}_{\mathrm{kind}(e)}(e, x))$. The envelope holds:
- an id from content;
- the case, the time, and the actor and roles bound;
- the schema version and the versions in force;
- the kind and payload;
- the content hash $H$, computed over the event without its link;
- the provenance kind (C-B3).

$z_e$ is appended to the partition of each named store that holds its case and time. Within a partition, each event is linked to its predecessor's content hash, one writer per partition. This chain is provisional: it is held to M5 with rec 5 (C-B3.8). The partitions are an output record. No check reads them, and no working state is rebuilt from them (C-P4.6; C-K6.7; F-B28).

The chief engineer's $\mathrm{Trigger}(x,u)$ is $T \circ \mathrm{Ev}$, where $\mathrm{Ev}$ gives a step's events from its state, inputs, decision and next state (section 4.2). In the records a trigger is a set of kinds; a predicate on state values is section 7, Δ-4.

### 2.5 The role policy: populations and admissible actions

The role policy declares the roles $R$ and the mapping $\mu$ from claims or groups to roles, and nothing else (C-P5.2). The authority verifies an actor's credential and returns its claims, which give $\rho(\alpha)$ (C-B4). The base holds no actor and no assignment (F-B36).

Roles overlap, so actors fall into populations by role set: two actors with the same $\rho$ are interchangeable as far as the base is concerned (section 7, Δ-13). Through the role–process coupling, the role factor is

$$
U_R(\alpha) = \{\, u \in \mathcal U \;:\; \exists\, r \in \rho(\alpha),\; (r, \iota(u)) \in \Gamma \,\}.
$$

It depends only on the actor's roles and on the action's name, or the place's for a deviation (C-B5.8; C-K1.4). The actions admissible to actor $\alpha$ in state $x$, judged on the observation $\hat\xi$, are

$$
U_\alpha(x) = U_R(\alpha) \cap U_P(\sigma, \hat\xi).
$$

This is the chief engineer's "which actions $u$ are admissible given which state the lifecycle state machine is in", in the form mission R-16 requires. The role factor reads no state. All dependence on the state enters through $U_P$, which reads the lifecycle state and, through the process–domain coupling, the domain state. Actors act through the laws of motion: a role reaches the state only through actions of the process. A role factor that reads the lifecycle state itself is section 7, Δ-1.

## 3. The couplings as cross terms

Each part's map is defined on its own symbols. A coupling is a declared relation between two parts' symbols, and it is the only way one part's map can read the other's. When a coupling is absent, neither map has the other as an argument. When it is present, it is a cross term layered on the primary policies.

| Coupling | Symbols it declares | Cross term it creates | When absent |
|---|---|---|---|
| C-K1 role–process | $\Gamma$ | $U_R$ reads the process's action and place names | assembly refuses the class (C-K1.2); see Δ-2 |
| C-K2 process–domain | $K_\varphi$ for each named condition; $\mathrm{Sc}$ for each stage and step | named conditions read $\hat\xi$ on $K_\varphi$; writes are bounded by $\mathrm{Sc}$ | the process reads no domain fact and writes none |
| C-K3 domain–metric | $\beta_i$ for each loss | $L$ reads $\hat\xi$ | the vector is empty (C-K3.2) |
| C-K4 process–metric | $\mathrm{rule}$ | $U_P$ reads $\Delta$ for the named actions | no action needs an estimate (C-K4.2) |
| C-K5 process–logging | $N_P$, with $\mathrm{Log}_\kappa$ for each | $T$ and $\mathrm{Log}$ read process events and state | no process event is logged |
| C-K6 domain–logging | $N_D$, with $\mathrm{Log}_\kappa$ for each | $T$ and $\mathrm{Log}$ read domain events and facts | no domain event is logged |

**The dependency matrix.** Number the parts 1 domain, 2 process, 3 metric, 4 logging, 5 role. Let $M \in \{0,1\}^{5 \times 5}$ be symmetric, with $M_{pq} = 1$ exactly when a coupling joins $p$ and $q$.

- The six cross terms are the entries (1,2), (1,3), (1,4), (2,3), (2,4) and (2,5).
- The four zeros, (1,5), (3,4), (3,5) and (4,5), are structural: assembly refuses a coupling that would fill one (matrix check M-2; `coupling-analysis.md` 2.1).
- The base's own events reach the logging policy without a coupling, because the base is not a part (CA 2.4).

**Optional and required.** A cross term is needed only where the parts use it. The matrix's Present-when column says when its absence leaves a map undefined; for example, a process that names a condition needs C-K2 to say what the condition reads (C-K2.2). C-K1 alone is required in every class (C-K1.2). The difference from the chief engineer's frame is section 7, Δ-2.

**The least coupled class.** C-K1 is the floor: without it the class does not assemble. With C-K1 and no other coupling:
- $\sigma$ moves only by granted actions whose guards read the process's own state;
- $\xi$ moves only by outside change, since every scope is empty;
- $L$ is empty;
- only the base's own events are logged.

Each further cross term adds one dependence. This is the layering the chief engineer describes.

**Indirect reach of a role into the domain.** The zero at (1,5) is a zero of direct dependence; the role policy reaches the domain through the process. For a role $r$:

$$
\mathrm{Reach}(r) = \bigcup_{a \,:\, (r,a) \in \Gamma} \;\; \bigcup_{\sigma_c \,:\, a \in \mathrm{Aff}_P(\sigma_c)} \;\; \bigcup_{p \in P_a} \big( \mathrm{Wr}(a,p) \cap \mathrm{Sc}(\sigma_c) \big),
\qquad
\mathrm{Reach}^{*}(r) = \mathrm{Reach}(r) \cup \{\, k \in K^{\mathrm{der}} : \mathrm{in}(k) \cap \mathrm{Reach}(r) \ne \emptyset \,\}.
$$

**Proposition 1.** By ordinary proposals, an actor writes only kinds in $\bigcup_{r \in \rho(\alpha)} \mathrm{Reach}(r)$. The values it can change, derived kinds included, lie in $\bigcup_{r \in \rho(\alpha)} \mathrm{Reach}^{*}(r)$.

*Proof.* An ordinary proposal lands only if it is in $U_R(\alpha) \cap U_P^1$ (section 4.1). Membership in $U_R$ needs $(r,a) \in \Gamma$ for some $r \in \rho(\alpha)$. Membership in $U_P^1$ needs $a \in \mathrm{Aff}_P(\sigma_c)$ and $\mathrm{Wr}(a,p) \subseteq \mathrm{Sc}(\sigma_c)$. A landing changes only $\mathrm{Wr}(a,p)$ and, as a consequence, the derived kinds computed from them (C-P1.8). $\square$

Deviations are excluded from Proposition 1, because the records do not say whether a deviation's write may leave the scope (gap G-2).

$\mathrm{Reach}$ is the composition of four declared relations: $\Gamma$ (C-K1), affordance (the process), the writes $\mathrm{Wr}$, and $\mathrm{Sc}$ (C-K2). None of them declares it, and changing it means changing one of them (`coupling-analysis.md` 2.1, indirect reach).

## 4. One step and the trajectory

### 4.1 The step map

At index $n$ the state is $x_n = (\xi_n, \sigma_n)$. An actor $\alpha$ submits a proposal $u$ with a credential. The step runs in this order (C-B5.7; `coupling-analysis.md` 4):

1. **Intake.** A malformed $u$ refuses as a conformance finding and ends the action (C-B5.6).
2. **Identify.** The authority returns claims, giving $\rho(\alpha)$, or the step refuses as credential not verified or authority unreachable. Either refusal ends the action; only the log step follows (C-B4; C-B5.7). Identification precedes any read of a system.
3. **Two checks, independent and in either order.** Both run, and neither ends the other.
   - The role check: $u \in U_R(\alpha)$, or refuse as not permitted to the role.
   - The state check's first stage, on a fresh observation $\hat\xi_n$: $u \in U_P^1(\sigma_n, \hat\xi_n)$, or refuse as not afforded, not permitted, or cannot be determined.
4. **Estimate,** the state check's second stage. It runs where $\mathrm{rule}(a)$ is defined and the first stage permits. It computes $\Delta(\hat\xi_n, u)$ and applies $\mathrm{rule}(a)$, or refuses as improvement rule broken, malformed oracle output, cannot be determined, or code failure (C-B5.10).
5. **Decide.** $d_n \in \mathcal D$, where $\mathcal D = \{\text{permit}\} \cup \{\text{finite sets of typed refusals}\}$. The decision is permit when every check the proposal requires ran and permitted. Otherwise it is the set of failed checks, with any stage not run named as not evaluated (C-B5.11). Warnings travel with a permit (C-P2.5).
6. **Land.** Only on permit. The stale test asks whether the state the checks read still holds (C-B5.14):
   - $\sigma_{n,c}$ is unchanged;
   - every record whose observation the checks read (condition kinds and oracle inputs) still carries the token read;
   - each write's consistency scope still carries its tokens.

   One mismatch refuses as stale, naming the kinds and never the values. An answer of cannot say, or an unreachable system, is cannot be determined. If the test holds, the writes go to the adapters, which answer $o_n \in O$. The next state is $x_{n+1}$ as section 2.2 gives it. On any refusal, $x_{n+1} = (\xi_n \oplus w_n, \sigma_n)$: the position does not move, and only outside change moves $\xi$.
7. **Log,** on every path, landed or refused: each triggered event is appended to its partitions (section 2.4).

### 4.2 In GDS form

GDS writes one step as $h = f \circ g$: a policy $g$ maps state and inputs to a decision, and $f$ maps state and decision to the next state (`docs/framework/guide/glossary.md`; `docs/research/formal-representability.md`, Definition 1.4). With disturbances, $f : X \times D \times W \to X$, and no disturbance may enter $g$ (`disturbance-formalization.md`, DST-001). Here, with `gds-core`'s exogenous signal renamed $\eta$ because $z$ is the log:

- the controlled inputs are $\eta_n = (\alpha, \text{credential}, u, \hat\xi_n)$;
- $g(x_n, \eta_n) = d_n$, steps 1 to 5;
- $f(x_n, d_n, w_n, o_n) = x_{n+1}$, step 6. Its exogenous inputs are $w_n$, the disturbance, and $o_n$, the adapter's answer, which `gds-core` would also take as a boundary input to the update;
- $\mathrm{Ev}(x_n, \eta_n, d_n, o_n, x_{n+1}) = \mathcal E_n$ and step 7 are output maps.

The admissible input space $U_x$ of GDS (`glossary.md`) corresponds to $U_\alpha(x)$, one for each actor; terms.md maps it to the process factor alone (section 7, Δ-10). Its structural skeleton, the kinds each guard reads, is $K_\varphi$. `gds-core` holds the same as `AdmissibleInputConstraint` with dependencies $A_{\mathrm{deps}}$ (`formal-representability.md`, Definition 1.4).

### 4.3 The listing

The listing is the admissible set read as a question, not an act (C-B5.3). For actor $\alpha$ it returns one row for each $u$ with $\iota(u)$ granted to $\alpha$'s roles, in every running case. Each row carries the first stage's result, with its reasons and warnings, and the estimate where $\mathrm{rule}(a)$ is defined. A row is computed by the same checks as the act and gives the same result (C-B5.4). It lands nothing and logs nothing of the action. The listing is what an agent sees before it acts (F-B21, F-I6).

### 4.4 The two checks commute

**Proposition 2.** The role check is a function of $(\rho(\alpha), \iota(u))$ only. The state check, both stages, is a function of $(\sigma_{n,c}, \hat\xi_n \text{ on } K(u), u)$ only, where $K(u) = \bigcup_{\varphi} K_\varphi \cup \bigcup_i \beta_i(\mathrm{In}_i)$ over $u$'s guards and losses. So $d_n$ is the conjunction of two separately evaluated predicates. Evaluating them in either order, or together, gives the same decision and the same set of failed checks.

*Proof.* The role check reads the roles and the name, and nothing about the case or the observation (C-B5.8). The state check reads nothing about the actor (C-B5.8; C-P2.6; C-B5.10). Neither writes, raises an event the other reads, or changes the case before landing (C-B5.8). The only argument they share is the proposal itself. A conjunction of predicates that share no state and have no side effects commutes. $\square$

### 4.5 Time, many actors and many cases

The step of section 4.1 is atomic at index $n$. In practice, two proposals' checks may run before either lands. The stale test makes that harmless.

**Proposition 3.** Take an execution in which checks and landings of different proposals interleave, and each landing is conditional on the tokens and position its checks read (C-B5.14; C-B1.2). It gives the same landed writes and positions as the serial execution of its landed proposals, in landing order.

*Proof.* Order the landed proposals by landing. A proposal lands only if, at landing, every token and the position its checks read are unchanged since it read them. So its checks, evaluated at its landing, read the same arguments and give the same result (Proposition 2's arguments). This includes the case position, so two actions on one case cannot both land on the same position. Refused proposals change neither $\xi$ nor $\sigma$. $\square$

Cases are coordinates of $\sigma$ and interact only through the domain state they share. A trajectory, in GDS's sense of a sequence of states (`glossary.md`), is $(x_n)_{n \ge 0}$ for given proposals, outside changes and answers. The base does not hold it and never rebuilds it (F-B28). What it keeps is the output record, the partitions (section 7, Δ-14).

## 5. The influence diagram and the computation DAG

### 5.1 Multi-agent influence diagrams

A multi-agent influence diagram (Koller and Milch, *Games and Economic Behavior* 45, 2003) is a directed acyclic graph with four kinds of node:

- chance nodes;
- decision nodes, each owned by one agent;
- deterministic nodes;
- utility nodes, each owned by an agent and with no children.

Arcs into a decision node are information arcs: what its owner knows when it chooses. Unrolled over steps, the diagram of a dynamical system is a DAG when the arcs within a step are acyclic and arcs between steps go forward only.

### 5.2 The diagram of a class

From a class's declarations alone, the diagram of step $n$ is determined as follows (figure 8). Arcs are structural: each is the union over every afforded action and parameter, not the arc of one chosen action. Cases form a plate: each case's nodes repeat, sharing the domain nodes.

**Nodes.**
- Chance nodes:
  - $\xi_{n,k}$ for each kind $k \in K$;
  - $\sigma_{n,c}$ for each case, on the plate;
  - $\rho(\alpha)$ for each actor;
  - $w_n$;
  - $o_n$;
  - $\theta_n$, which proposal the base processes at $n$.
- Decision nodes: $u_n^\alpha \in \mathcal U \cup \{\text{none}\}$, one per actor, where none is no proposal. Actors with the same role set see the same listing and may share a decision rule.
- Deterministic nodes:
  - $\varphi_n$ for each condition;
  - $L_n$;
  - the listing $\Lambda_n^\alpha$;
  - the act's checks: the role check, the first stage and $\Delta_n$;
  - $d_n$, $\sigma_{n+1}$, $\xi_{n+1}$ and the partitions $Z_{n+1}$.
- Utility nodes: none is declared by a class. An analysis of the class adds them as leaves, for example a team utility from $L$ under a declared weighting, or one per agent (section 7, Δ-8).

**Arcs, each from one declaration.**

| Arc | From the declaration |
|---|---|
| $\xi_{n,k} \to \varphi_n$ for $k \in K_\varphi$; $\sigma_{n,c} \to \varphi_n$ for process-state conditions | C-K2.3; CA section 5 |
| $\xi_{n,k} \to L_n$ for $k \in \beta_i(\mathrm{In}_i)$ | C-K3 |
| $\sigma_n, \varphi_n, \rho(\alpha), L_n, \xi_n \to \Lambda_n^\alpha$ | the listing: $\Gamma$ (C-K1), affordance and guards (C-P2), scopes (C-K2), estimates per named candidate (C-K4, C-K3.6) |
| information: $\Lambda_n^\alpha \to u_n^\alpha$ | what an agent sees before acting (F-B21, F-I6; C-B5.3) |
| $u_n^{\alpha}$ for every $\alpha$, $\theta_n \to$ the act's checks | the processed proposal |
| $\rho, \sigma_n, \varphi_n, L_n, \xi_n \to$ the act's checks $\to d_n$ | the same checks as the listing (C-B5.4) |
| $\xi_{n,k}, w_n \to \xi_{n+1,k}$ for every $k$ | persistence and outside change (F-B23) |
| $d_n, o_n \to \xi_{n+1,k}$ for $k \in \mathrm{Wr}(a,p) \cap \mathrm{Sc}(\sigma_c)$, over afforded $(a,p)$ | the writes (C-K2.5 to C-K2.7) |
| $d_n, o_n, \sigma_n \to \sigma_{n+1}$ | $\tau_a$ (C-P2); C-B5.15 |
| $d_n, x_n, x_{n+1}, Z_n \to Z_{n+1}$ | $N_P$, $N_D$, $N_B$ and the link to the predecessor (C-K5, C-K6, C-P4; C-B3.8) |

**Proposition 4.** The diagram is acyclic.

*Proof.* The listing reads only step $n$'s chance nodes and $L_n$, never a decision. The decisions feed only the act's checks, which feed only $d_n$ and the step $n+1$ nodes. No node of step $n$ reads a node of step $n+1$. No node reads $Z$ except $Z_{n+1}$ (C-P4.6). $\square$

**A kind with no arc but persistence.** A kind that no condition reads, no oracle binds, no scope names and no trigger logs still has its persistence arc: it moves only by outside change, and the base neither reads it nor writes it. A kind that C-K6 logs is read for the record only (C-K6.7).

### 5.3 The computation DAG of one step

Each node of section 4.1 gets a rank (figure 9):

| Rank | Nodes | GDS role (`docs/framework/guide/blocks.md`) |
|---|---|---|
| 0 | proposal and credential; observation $\hat\xi_n$; outside change $w_n$ (tagged disturbance); adapter answer $o_n$ | BoundaryAction |
| — | the state $x_n = (\xi_n, \sigma_n)$ | state variables of Entities, read by blocks; not a block |
| 1 | intake | Policy |
| 2 | identify | Policy |
| 3 | role check; state check, first stage | Policy |
| 4 | estimate, calling the oracles inside it | Policy |
| 5 | decide | Policy |
| 6 | land: $\tau_a$ on $\sigma$; the writes on $\xi$, through the adapters | Mechanism |
| 7 | log: $\mathrm{Ev}$, $T$, $\mathrm{Log}$, $\mathrm{Env}$, append | output; the append is to a store outside the state |

**Map from diagram to DAG.**
- The act's checks of section 5.2 are ranks 3 to 5; $d_n$ is rank 5.
- $\sigma_{n+1}$ and $\xi_{n+1}$ come from rank 6, and $Z_{n+1}$ from rank 7.
- The chance nodes of step $n$ are rank 0 inputs or the state.
- $\varphi_n$ and $L_n$ are computed inside ranks 3 and 4, and only there.
- The listing $\Lambda_n^\alpha$ is not part of the act: it is the listing operation (C-B5.3), which runs ranks 2 to 4 for each candidate and stops before rank 5.

**Proposition 5.** Within a step every arc goes from a lower rank to a higher one, so one step is a DAG. Between steps there are only two kinds of arc: from rank 6 at $n$ into the state at $n+1$, and from rank 7 at $n$ to rank 7 at $n+1$ (the link to the predecessor). So the graph unrolled over any number of steps is a DAG.

*Proof.* The arcs of section 4.1 go forward in rank. Three facts rule out a backward arc:
- a derived kind is computed by its authority from observed inputs and read at rank 0 or 3, never from an estimate (C-P1.8);
- a guard reads no estimate; only the rule at rank 4 does (C-K2.4; F-B16);
- no check reads the log (C-P4.6; C-K6.7; F-B28).

The arcs between steps run forward in time. $\square$

This is `gds-core`'s check G-006, covariant acyclicity within an evaluation, with the temporal loop as the only arc across a step, and covariant (`docs/framework/guide/verification.md`, G-006; `blocks.md`, Temporal Loop).

Proposition 5 is also a design constraint: the three facts must survive every later change. A guard that read the log would join the case's history to admissibility, which F-B38 holds as future scope, and would add an arc from rank 7 into rank 3.

### 5.4 Two readings of the agents in GDS

In the step DAG the agents are exogenous: their proposals are BoundaryActions, and the base is the environment, implementing $U_\alpha$ and $f$. To study the multi-agent system itself, for example to solve the diagram, each agent becomes a Policy block from its listing to $\mathcal U \cup \{\text{none}\}$, and the base's checks become the admissibility constraint on it. Both readings use the same $X$, $f$, $U_\alpha$ and arcs. They differ only in where the agents' choice is drawn. terms.md maps Policy and Decision to "no counterpart", so this is section 7, Δ-9.

## 6. Correspondence

| Object | Records | Logical block | `gds-core` |
|---|---|---|---|
| $X_D$, kinds, derived kinds | C-P1; F-B28 | LB12 | state space; Entity variables typed by TypeDef (`glossary.md`; `formal-representability.md`, Definition 1.3) |
| $\hat\xi$, tokens, adapter reads | C-B1.1 to C-B1.5 | LB12 | exogenous signal from a BoundaryAction |
| $w$ | F-B23; C-B1.3 | LB12 (noticed, never overwritten) | disturbance (`disturbance-formalization.md`) |
| $o$ | C-B1.7; C-B5.15 | LB12 | a boundary input to the update |
| $\Sigma$, $\sigma$, $\tau_a$ | C-P2.1 to C-P2.3, C-P2.10 | LB4, LB5, LB7 | state variables of a case entity; a Mechanism |
| $U_P^1$, guards, $\mathrm{Warn}$, deviations | C-P2.5 to C-P2.8; C-K2; C-B5.12, C-B5.13 | LB6, LB8 | $U_x$; AdmissibleInputConstraint with $A_{\mathrm{deps}}$ |
| $\delta_{a,p}$, $\mathrm{Sc}$, $\mathrm{Wr}$ | C-P1.3; C-K2.5 to C-K2.7; F-B17, F-B24, F-B25 | LB12, LB6 | a Mechanism and its `updates`; transition signature $R_{\mathrm{deps}}$ (Definition 1.4) |
| $L$, $\Delta$, $\ell_i$, $\beta_i$, $\varepsilon$, rules | C-P3; C-K3; C-K4; C-B2 | LB9 | computed inside a Policy block; versions and tolerances as parameters |
| $T$, $\mathrm{Log}$, $\mathrm{Env}$, $Z$ | C-P4; C-K5; C-K6; C-B3 | LB10 | outputs of the step; no GDS state |
| $\mu$, $\rho$, $\Gamma$, $U_R$ | C-P5; C-K1; C-B4 | LB11 | a constraint on decisions; agents as BoundaryActions or Policies (5.4) |
| the step map, ranks, the listing | `coupling-analysis.md` 4; C-B5.3 to C-B5.18 | LB8 | $h = f \circ g$; `>>` composition; G-006 |
| the matrix $M$ and assembly | `coupling-analysis.md` 2.1; couplings.md M-1 to M-4; C-P/C-K refusals | LB1 to LB3 | wiring; building and verifying a GDSSpec |
| the five operations | C-B5.1 | LB13 | none: the surface is byoo's |

Every logical block LB1 to LB13 appears in the third column, and every object of sections 2 to 4 has a block. This is the check by which the package architecture can be evaluated against the functional one.

## 7. Differences and gaps

### 7.1 Where the chief engineer's frame and the records differ

Each row says what the spec follows and what the records say. Rows marked **decision** change the records if he chooses the other way; the rest are notes.

| Id | His frame | The records | The spec | What would change |
|---|---|---|---|---|
| Δ-1 **decision** | The role policy says which actions are admissible given the lifecycle state | The role factor reads only roles and the action's name; state dependence is the process's | $U_\alpha = U_R \cap U_P$: the role factor reads no state, which is acting through the laws of motion | If a grant may name a stage ($\Gamma \subseteq R \times A \times S$): mission R-4 and R-16; F-B12, F-B14; CA-7, CA-16 and `coupling-analysis.md` 2.3; C-K1.4, C-P5.4, C-P5.5, C-B5.8; logical.md CN-28; Proposition 2. A stage-specific grant is otherwise written as an action afforded only in that stage |
| Δ-2 **decision** | Couplings are optional, layered on the primary policies | Five are optional by their Present-when; C-K1 is required in every class, and a class without it is refused (C-K1.2) | As the records | If C-K1 becomes optional, and its absence means roles are unconstrained ($U_R = \mathcal U$): C-K1.2, C-K1.5, C-K1.6, matrix row 2-5's Present when and the M-2 test, and R-16's "permits ... when the coupling grants it" |
| Δ-3 **decision** | $y_i = \mathrm{Loss}_i(x,u)$ on the whole state | Losses read domain kinds only (C-K3; C-P3.7) | $L$ on $\hat\xi$; $u$ enters through $\hat\xi^{+}$ | If a loss may read case positions (for example the time a case has spent in a stage): a process–metric binding beside C-K3, and C-P3.7 |
| Δ-4 **decision** | $\mathrm{Trigger}(x,u)$, a predicate on state and action | A trigger is a set of event kinds (C-P4.1, C-P4.2, C-K5, C-K6) | $T$ on events | If a trigger may also test a named condition on observed state, as a guard does: C-K5, C-K6 and C-P4.2 gain a condition form |
| Δ-5 note | The domain ontology is the state space $X$ | The case position is the process's (C-P2.3); terms.md maps "State space (X)" to the kinds of fact, and C-P1 rests on rec 4 for it | $X = X_D \times \Sigma_\varnothing^{\,C}$ | terms.md's row and C-P1's rec 4 sentence would name $X_D$, not $X$ |
| Δ-6 **decision** | The code is built on DSG's GDS modeling work | Rec 4: `gds-core` vocabulary only, no structure and no dependency (`MISSION-2.md`, Agent's defaults: "surveyed, never a dependency"; `contracts/README.md` section 2; `trade-studies/gds-core.md`) | GDS is the formal language of the functional architecture; no dependency is assumed | Rec 4 widened to the GDS structure with no dependency: `contracts/README.md` section 2, terms.md's mapping, `trade-studies/gds-core.md`, review-package 4.7, and the wording of C-P1, C-P3 and C-K2. A dependency on `gds-framework` would also change the mission's default |
| Δ-9 decision (terms only) | — | terms.md: Policy and Decision have no counterpart, since decisions are the operators' | The base's checks are Policy blocks, and $d_n$ is a decision of the step; agents' choices are decisions in the influence diagram (5.4) | terms.md's two rows |
| Δ-10 decision (terms only) | — | terms.md maps $U_x$ to the process factor alone | $U_x$ corresponds to $U_\alpha$, the role factor included | terms.md's row |
| Δ-11 note | $x^{+} = f(x,u)$ | The base owns no domain state: outside change $w$ and the adapter's answer $o$ enter the update, and the base computes no $\delta$ (F-B23, F-B28; C-B1.7) | $f(x, d, w, o)$ | Nothing; the frame is refined, not changed |
| Δ-12 **decision** | $y_i$ as an output of every step | Losses are computed only where the process calls for them (C-P3.6) | $y_i$ read as the loss after the proposed action, computed only for estimates | If loss levels are to be reported at every step or on a schedule: C-P3.6 and C-K4.5 |
| Δ-13 note | Roles lump actors into populations | Roles overlap: an actor may hold several (C-B4) | Populations are classes of actors with the same role set | Nothing |
| Δ-14 note | The log, appended, forms a trajectory | A GDS trajectory is a sequence of states, which byoo never rebuilds (terms.md: not mapped; F-B28) | The partitions are the output record; the state trajectory is not held | Nothing |
| Δ-7 note | — | Time is the order of landings; one writer per partition (C-B3.8) | Event-indexed time; interleaving is serialisable (Proposition 3) | Nothing |
| Δ-8 note | Losses are surrogates | One shared vector; agents' utilities are not modeled | A class declares no utility node; an analysis adds them | A per-role objective would be a new declaration, future scope |

### 7.2 Gaps in the records the formalisation exposes

These are defects in the contracts, not differences of frame. They are fixed in the contract revision that follows M5's rulings. That revision is needed anyway for any recommendation the chief engineer changes (review-package section 5).

| Id | Gap | Where it shows | Proposed home |
|---|---|---|---|
| G-1 | Nothing says where an action names its declared writes. The process names no kind (C-P2.4), and C-K2 declares scopes per stage and step only, yet C-K2.7 reads "the action's declared writes" | $\mathrm{Wr}(a,p)$ | C-K2: for each action, the declared writes of C-P1.3 it makes |
| G-2 | Whether a deviation may write beyond the scope of its stage and step | Proposition 1 | C-P2.7 or C-K2.6 |
| G-3 | The read of a state as if an action had landed is recorded as a gap in C-B1, while C-K3.6 relies on it | $\hat\xi^{+}$ | C-B1 |
| G-4 | Which guards a deviation place departs from | $\mathrm{cov}(\pi)$ | C-P2.7 |
| G-5 | How a case's position follows each declared outcome of a declined write ("as the outcome says", C-B5.15) | $\tau_a$ under $o$ | C-P2 or C-B5.15 |

## 8. A worked example

This is a synthetic letter-of-support class, derived to show section 5.2's construction. Where gap G-1 leaves no home for an action's writes, they are written beside the action.

**Domain.**
- Kinds: request, draft, signature, and the derived kind complete, derived from draft.
- Declared writes: one each for request, draft and signature, each with the outcome deferred.

**Process.**
- Stages: intake (entry), drafting (with an AICC loop) and signed.
- Moves: open takes no case to intake. submit moves intake to drafting, at step ask.
- Actions in drafting's loop:
  - ask: ask\_writer, to ingest;
  - ingest: write\_draft, which writes draft, to conform;
  - conform: review\_draft, to confirm;
  - confirm: confirm\_draft with $p \in \{\text{accept}, \text{return}\}$. Accept moves the case to signed; return moves it back to ask.
- In signed: sign, which writes signature.
- Writes: open writes request. Every other action except write\_draft and sign writes nothing.
- Guards: confirm\_draft MUST have complete $= \top$ (a named condition reading complete). review\_draft MUST be at status done of ingest (a process-state condition).

**Couplings.**
- C-K2:
  - complete is read by the confirm guard;
  - $\mathrm{Sc}(\text{intake}) = \{\text{request}\}$, $\mathrm{Sc}(\text{drafting}) = \{\text{draft}\}$, $\mathrm{Sc}(\text{ingest}) = \{\text{draft}\}$, $\mathrm{Sc}(\text{signed}) = \{\text{signature}\}$;
  - all other step scopes are empty.
- C-K3: one loss, missing sections, binds draft.
- C-K4: write\_draft under the elementwise rule.
- C-K5: confirm\_draft's event is logged.

**Roles.**
- Roles: requester, writer and signer.
- $\Gamma$:
  - (requester, open), (requester, submit), (requester, ask\_writer);
  - (writer, write\_draft), (writer, review\_draft);
  - (signer, confirm\_draft), (signer, sign);
  - (signer, the confirm step), as C-K1.6 requires.

**The diagram.**
- Chance nodes: the four kinds, one case position (a plate), each actor's roles, $w$, $o$ and $\theta$.
- The condition node for complete has an arc from complete. The process-state condition has an arc from the case position.
- $L$ has an arc from draft. The listing carries an estimate for write\_draft only.
- Write arcs go only into draft (from write\_draft at ingest, where $\mathrm{Sc} = \{\text{draft}\} \cap \{\text{draft}\}$), into signature (from sign) and into request (from open).
- Every kind has its persistence arc.

**Reach (Proposition 1).**
- $\mathrm{Reach}(\text{requester}) = \{\text{request}\}$.
- $\mathrm{Reach}(\text{writer}) = \{\text{draft}\}$, and $\mathrm{Reach}^{*}(\text{writer}) = \{\text{draft}, \text{complete}\}$.
- $\mathrm{Reach}(\text{signer}) = \{\text{signature}\}$.

**What this shows.** The signer decides whether the draft is accepted, but only by moving the case (confirm\_draft), never by writing the draft. This is the indirect reach of section 3.

**The DAG.** It is figure 9 with these nodes. It is acyclic by Proposition 5: complete is computed by its authority and read at rank 3, and the loss only inside the estimate at rank 4.
