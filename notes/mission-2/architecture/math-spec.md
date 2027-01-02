# The functional architecture as a multi-agent dynamical system

WP14b, deliverable D-1. This file states the functional architecture (`functional.md`) as a multi-agent dynamical system in the Generalized Dynamical Systems (GDS) formalism that DSG's `gds-core` implements. It covers:

- each part of a class and each coupling, in mathematical form (sections 2 and 3);
- one resolution, and the sequence of states it generates (section 4);
- how a class is drawn as a multi-agent influence diagram and mapped to a computation DAG (section 5);
- why a well-typed class, once the record gaps are closed, is a cooperative game, with the base as its reference architecture (section 5.5).

It adds no requirement. Every object traces to a record id (section 6). Where the chief engineer's frame (`MISSION-2-decisions.md`, 26 Dec 09:05 onward) and the records differ, the spec follows the records unless he has ruled, and lists the difference, as a decision for him where his choice would change them. Where the formalisation finds a gap in the records, it names it. Both lists are in section 7. Figures 8 and 9 (`figures/f8-maid.svg`, `figures/f9-step-dag.svg`) draw sections 5.2 and 5.3. The text uses the records' words; their canonical equivalents in control theory, cooperative control and potential games, and each source's name for the same concept, are in `glossary.md`.

**What byoo is.** To a layman, byoo makes a machine-mediated standard operating procedure: a procedure that agents, people or programs, carry out through an MCP server that checks each step, and, once reporting pipelines are attached, a common operating picture of where every case stands. To a control engineer, a class encodes a cooperative control problem, modeled as a potential game whose agent types are heterogeneous and defined by roles: the domain ontology gives the domain part of the state space, the process ontology the laws of motion, and the loss vector the shared objective. The system is a discrete event system: its steps are indexed by the proposals it processes, not by clock time. The state held and observed through the MCP server is a model, never taken for the world: the authoritative systems hold the world, and the base reads them, writes to them through declared writes, and notices when they move without it (F-B23, F-B28).

**Where this file sits.** Of the three levels of architecture (`notes/architecture-practice.md`), this is the functional one, stated as mathematics, as block diagrams and as influence diagrams with their computation DAGs. The logical architecture (`logical.md`, the contracts) modularises the policies, so that any policy works as long as it conforms to its data standard and the types on every wire match. The physical architecture is the package: abstract base classes, with worked examples showing that byoo truly lets one bring one's own ontology.

**How to read it.**
- "F-", "LB", "CA-" and "C-" ids are the architecture records'. "Mission R-n" and "mission Gn" are `MISSION-2.md`'s.
- `gds-core` is cited by file in the reference clone at `1285009`, read by file reads only.
- Time is indexed by $n$, one index per proposal the base processes (section 4.7).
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
| $\mathrm{rec}(k)$; $\mathrm{tok}(\mathrm{rec}(k))$ | record; opaque token | the record holding kind $k$ in a case; that record's token, which differs after any change to it, by anyone | C-B1.1 |
| $\hat\xi$ | | an observation of $\xi$ on the kinds a check needs: each value read with its record's token, its source and its time | C-B1.5; F-B22 |
| $\hat X_D$ | set | the observations; conditions and losses are maps on it | C-B1.5 |
| $\check\xi$ | $\hat X_D$ | an analysis's full observation, of every kind, at one time (section 5.5) | |
| $K^{\mathrm{der}} \subseteq K$; $\mathrm{in}(k) \subseteq K$ | | derived kinds and the kinds each derives from; the value is computed by its authority, outside the core, and is never written | C-P1.8 |
| $\Upsilon_D \subseteq X_D \times X_D$ | relation | the domain's dynamics: the changes the world admits, by byoo's writes or outside it (section 2.1; Δ-18) | C-P1.3, C-P1.5; Δ-18 |
| $U^{\circ}(\xi) \subseteq \mathcal U$ | set | world-admissible proposals: those whose writes the world admits from $\xi$ (section 2.6) | C-B5.12; Δ-18 |
| $W = \mathcal W \times \Omega$ | set | the disturbances of one resolution (section 4.2) | `disturbance-formalization.md` |
| $\mathcal W$ | set of maps $X_D \to X_D$ | outside changes; $w \in \mathcal W$ is one; $\xi \oplus w := w(\xi)$ | F-B23 |
| $\mathrm{DW}$ | finite set | declared writes; each names its kinds, its consistency scope, and the outcome a refused confirm leaves | C-P1.3; C-B1.6 |
| $O$ | set | an adapter's answer to a write: landed; deferred, staged or compensated (the declared outcome); stale; cannot be determined; and no write, for an action that writes nothing | C-B1.2, C-B1.7, C-B1.10; C-B5.15 |
| $\Omega$; $\omega$ | set | the answering systems' dispositions, which no part of byoo chooses or sees | section 4.2 |
| $\mathrm{ans}$ | map to $O$ | the answer a write receives: $o = \mathrm{ans}(d, w, \xi, \omega)$ | C-B1.7 |

### 1.2 The process

| Symbol | Set or type | Meaning | Record |
|---|---|---|---|
| $S$; $S_0 \subseteq S$ | finite sets | lifecycle stages; entry stages | C-P2.1; LB4 |
| $Q(s)$ | ordered cycle | the AICC steps of stage $s$ (ask, ingest, conform, confirm), or empty | C-P2.2; LB5 |
| $\Theta$ | finite set | step statuses, declared by the class | C-P2.3 |
| $\Sigma$ | set | case positions $(s, q, \vartheta)$, with $q \in Q(s)$ or no step, and status $\vartheta \in \Theta$ | C-P2.3; LB7 |
| $\Sigma_\varnothing = \Sigma \cup \{\varnothing\}$ | | a position, or no case yet | C-P2.10 |
| $C$ | countable set | case identifiers | LB7 |
| $\sigma : C \to \Sigma_\varnothing$ | map | the positions of all cases; $\sigma_c$ is case $c$'s | C-P2.3; C-B5.16 |
| $A$ | finite set | action names the process declares | C-P2 |
| $P_a$ | set | the parameter space of action $a$ | C-B5.6 |
| $\mathrm{Pl}$; $\mathrm{Pl}(\sigma_c) \subseteq \mathrm{Pl}$ | finite set | deviation places the process declares; those declared at a position | C-P2.7 |
| $\mathcal U$ | set | proposals: $(a, p, c)$, or a deviation $(a, p, c, \varpi, \text{why})$ at place $\varpi \in \mathrm{Pl}$ with a rationale | C-B5.6, C-B5.13 |
| $u_n$; $a_n$; $u_n^\alpha$ | $\mathcal U$; $A$; $\mathcal U \cup \{\text{none}\}$ | the proposal processed at resolution $n$, and its action; actor $\alpha$'s choice at resolution $n$ (section 5.2) | |
| $\iota(u)$ | $A \cup \mathrm{Pl}$ | what the role check reads: the action's name, or the place's for a deviation | C-B5.8 |
| $\mathrm{Aff}_P : \Sigma_\varnothing \to 2^A$ | map | actions the process affords at a position; at $\varnothing$, the start actions of entry stages | C-P2.8, C-P2.10 |
| $\mathrm{Aff}_S(a,p)$ | $\mathbb B$ | whether each system the action writes or calls declares the affordance, through its adapter | C-B5.12; C-B1.9 |
| $\mathbb B = \{\top, \bot\}$; $\mathbb B_? = \{\top, \bot, ?\}$ | sets | holds or fails; and cannot be determined | C-K2.8 |
| $\mathcal C$ | finite set | named conditions in guards; each reads only observed kinds $K_\varphi$ (a condition on the position alone is gap G-8) | C-P2.5; C-K2.3 |
| $\varphi : \hat X_D \to \mathbb B_?$ | map | the value of condition $\varphi \in \mathcal C$ | C-K2.3, C-K2.8 |
| $\mathrm{guard}(a)$ | finite list | pairs (strength, $\varphi$), strength one of MUST, MUST NOT, SHOULD, SHOULD NOT, MAY, MAY NOT | C-P2.5; LB6 |
| $\mathrm{cov}(\varpi)$ | subset of guards | the guards a deviation at place $\varpi$ departs from (gap G-4) | C-P2.7 |
| $\tau_a : \Sigma_\varnothing \times P_a \to \Sigma$ | map | the position action $a$ moves a case to | C-P2.10; LB4 |
| $\mathrm{Wr}(a,p) \subseteq K$ | | the kinds of the declared writes action $a$ makes with parameters $p$ (where this is declared: gap G-1) | C-K2.7 |
| $\mathrm{Sc}_u$ | subset of $K$ | the write scope at proposal $u$'s case position (section 2.2) | C-K2.5 |
| $\xi^{+}$; $\sigma^{+}_c$ | | the next domain state and position after one update (section 2.2) | |
| $\delta_{a,p} : X_D \to X_D$ | map | the effect of those writes when they land; it changes only kinds in $\mathrm{Wr}(a,p)$, and is the identity when $\mathrm{Wr}(a,p) = \emptyset$ | F-B17; C-K2.5 |

### 1.3 The metric vector

| Symbol | Set or type | Meaning | Record |
|---|---|---|---|
| $m \ge 0$ | integer | the number of losses, indexed by $i$ | C-P3.2 |
| $\mathrm{In}_i$; $\ell_i$ | names; map to raw outputs | oracle $i$'s input names, and the oracle on them | C-P3.7; C-B2 |
| $\mathrm{cond}_i$ | map from raw outputs to $\mathbb R_{\ge 0}$ | the conditioning map for loss $i$, inside the vector's declaration | C-P3.1; CA-9 |
| $\varepsilon \in \mathbb R_{\ge 0}^m$ | | tolerances | C-P3.3 |
| $\mathcal R$ | set | improvement rules: elementwise; directional with weights $\nu \in \mathbb R_{\ge 0}^m$; inform only | C-P3.5; mission G4 |
| $\hat\xi^{+}(\hat\xi, u)$ | $\hat X_D$ | the observed state as if $u$ had landed (gap G-3) | C-K3.6 |
| $L : \hat X_D \to \mathbb R_{\ge 0}^m$; $\Delta(\hat\xi, u) \in \mathbb R^m$ | maps | loss levels; their estimated change under $u$ (section 2.3) | C-K3; C-K4 |

### 1.4 The state and the record

| Symbol | Set or type | Meaning | Record |
|---|---|---|---|
| $x = (\xi, \sigma) \in X = X_D \times \Sigma_\varnothing^{\,C}$ | | the state | section 7, Δ-5 |
| $E = E_P \cup E_D \cup E_B$ | finite set | event kinds of the process, the domain and the base | C-P2.9; C-P1.5; CA 2.4 |
| $\mathfrak E$ | set | events; an event $e$ has $\mathrm{kind}(e) \in E$, a case, the index $n$, and a payload | C-B3 |
| $\mathcal E_n \subseteq \mathfrak E$ | finite set | the raw event log of resolution $n$: every event the resolution raises, byoo's record of its own behaviour | section 2.4 |
| $\mathrm{Env}(e)$ | | the envelope the base builds | C-B3; LB10 |
| $H$ | map to byte strings | the content hash | C-B3 |
| $z_e$ | | a logged entry: envelope and payload | C-B3 |
| $\mathcal S$ | finite set | the persistent stores the policy names, indexed by $b$; each holds partitions by case and time, fixed by the base, indexed by $\pi$ | C-P4.3; C-B3.7 |
| $Z^{(b,\pi)}$ | finite sequence | partition $\pi$ of store $b$, append only | C-B3.6 |
| $Z_n$ | | every partition's contents and head after resolution $n-1$; store state held outside $X$ | C-B3.8 |

### 1.5 Roles

| Symbol | Set or type | Meaning | Record |
|---|---|---|---|
| $\mathcal A$ | set | actors, indexed by $\alpha$: each a verified identity, issuer and subject; the base holds none | C-B4.3; F-B36 |
| $R$ | finite set | roles | C-P5 |
| $\mu$ | map from a claim or group to $2^R$ | the role policy's mapping | C-P5.2 |
| $\rho(\alpha) \subseteq R$ | | actor $\alpha$'s roles: $\bigcup_{\gamma} \mu(\gamma)$ over the claims $\gamma$ the authority verifies | C-B4; F-B36 |

### 1.6 Couplings, steps and outputs

| Symbol | Set or type | Meaning | Record |
|---|---|---|---|
| $\Gamma \subseteq R \times (A \cup \mathrm{Pl} \cup \{(s,\text{confirm}) : s \in S\})$ | relation | grants: of actions, of deviation places, and of each looped stage's confirm step | C-K1.3, C-K1.6 |
| $K_\varphi \subseteq K$ | | the kinds named condition $\varphi$ reads | C-K2.3 |
| $\mathrm{Sc} : S \cup \bigcup_{s} \{s\} \times Q(s) \to 2^K$ | map | what a stage, and a step of that stage, may write; empty when undeclared | C-K2.5 |
| $\beta_i : \mathrm{In}_i \to K$ | map | oracle input bindings | C-K3.3 |
| $\mathrm{rule} : A \rightharpoonup \mathcal R$ | partial map | which actions need an estimate, under which rule | C-K4.3 |
| $N_P \subseteq E_P$, $N_D \subseteq E_D$, $N_B \subseteq E_B$ | | triggering kinds: through C-K5, through C-K6, named directly | C-P4.2; C-K5; C-K6 |
| $\mathrm{Log}_\kappa : \mathfrak E \times X \to$ payloads | map | what is logged for kind $\kappa$: process state for C-K5, declared facts for C-K6 | C-K5.4; C-K6.4 |
| $M \in \{0,1\}^{5 \times 5}$; $v, v'$ | matrix; part indices 1 to 5 | which pairs of parts a coupling joins (section 3) | `coupling-analysis.md` 2.1 |
| $\mathrm{Reach}(r)$, $\mathrm{Reach}^{*}(r)$ | subsets of $K$ | the kinds role $r$ can write, and change, through the process (section 3) | `coupling-analysis.md` 2.1 |
| $U_R(\alpha)$, $U_P^1(\sigma, \hat\xi)$, $U_P(\sigma, \hat\xi)$, $U_\alpha(x)$ | subsets of $\mathcal U$ | role-admissible, first-stage, process-admissible and actor-admissible proposals (section 2) | mission R-16 |
| $\mathrm{Warn}(\sigma, \hat\xi, u)$ | finite set of guards | the SHOULD and SHOULD NOT guards that fail | C-P2.5 |
| $K(u) \subseteq K$ | | the kinds the state check reads for $u$ (section 4.4) | C-B5.14 |
| $g$; $f$; $h = f \circ g$ | maps | the policy, the state update map and the resolution map in GDS's sense (section 4.2) | `glossary.md` (`gds-core`) |
| $U_x$; $A_{\mathrm{deps}}$ | `gds-core`'s | the admissible input space; an admissibility constraint's dependencies (cited, section 4.2) | `formal-representability.md`, Definition 1.4 |
| $\eta_n$ | tuple | the controlled inputs of resolution $n$ (section 4.2); `gds-core`'s exogenous signal, renamed because $z$ is the log | |
| $\mathcal D$ | set | decisions: permit, or a finite set of typed refusals | C-B5.11 |
| $\mathrm{Ev}$ | map to finite subsets of $\mathfrak E$ | a resolution's raw events from its state, inputs, decision, answer and next state | section 4.2 |
| $T : \mathfrak E \to \mathbb B$ | predicate | the trigger, on raw events | C-P4.1 |
| $\Lambda_n^\alpha$ | finite set of rows | actor $\alpha$'s listing at resolution $n$ (section 4.3) | C-B5.3 |
| $\psi_n$ | chance variable | which actor's proposal the base processes at $n$ (section 5.2) | |
| $n'$; $n^{-}$ | indices | a later resolution (section 4.6); the resolution of the listing an agent acts on, $n^{-} \le n$ (section 5.2) | |
| $\bar n$; $J$; $\mathrm{Exp}_{\bar n}$; $\mathrm{Res}_{\bar n}$ | index; scalar map; vectors | a run's horizon; the potential $\nu^{\top} L$; the expected reduction; the residual (section 5.5) | |

## 2. The five parts

### 2.1 The domain ontology: the state space

The domain ontology declares $K$, the values $X_k$, the declared writes $\mathrm{DW}$, the derived kinds with their inputs, and its event kinds $E_D$ (C-P1). Its state space is $X_D$.

**The world, the model and the observer.** The full state is out in the world. The domain ontology is a model of it: $X_D$ is what the model can represent, and $\xi$ is the world's state as the authoritative systems record it in the model's terms. byoo works as an observer in the control sense: it reads the systems and conditions every check on its observation $\hat\xi$, a belief about the world's state, which may be stale or wrong. Staleness, outside change and the answering systems' dispositions are the places where belief and world part (sections 4.5 and 4.6).

**The domain's dynamics.** The model includes what can change. Its declared writes say what byoo can change and how (C-P1.3); its event kinds name what its facts undergo (C-P1.5). The chief engineer's direction is that the domain ontology be able to include the dynamics that describe what can change: a relation $\Upsilon_D$ of the changes the world admits, whether by byoo's writes or outside it. The records do not yet declare the changes that happen outside byoo; outside change is only noticed (F-B23). That is section 7, Δ-18.

The base does not hold $\xi$ and never rebuilds it (F-B28). It reads an observation $\hat\xi$ through a domain adapter, each value with its record's token, source and time (C-B1.1, C-B1.5). A derived kind's value is computed by its authority and read with its inputs (C-P1.8).

Between a read and a landing the state may change by an outside change $w$, which no action of the base causes, and which the base notices and never overwrites (F-B23; C-B1.3). In `gds-core` terms $w$ is a disturbance: it bypasses the policy and enters the update only (`docs/framework/design/disturbance-formalization.md`, the partition into controlled inputs and disturbances, and check DST-001).

### 2.2 The process ontology: the laws of motion

A case's position is $\sigma_c = (s, q, \vartheta)$: a stage, a step of that stage's AICC loop if it has one, and the step's status (C-P2.3). Stages may be re-entered, and none need be final (C-P2.1). A loop sits inside a stage, and no lifecycle sits inside a step (C-P2.2).

**Write scope at a position.** A step's scope lies inside its stage's, and an undeclared scope is empty (C-K2.5, C-K2.6):

$$
\mathrm{Sc}(s, q, \vartheta) = \mathrm{Sc}(s) \cap \mathrm{Sc}(s,q), \qquad \mathrm{Sc}(s, \text{no step}, \vartheta) = \mathrm{Sc}(s), \qquad \mathrm{Sc}(\varnothing; a, p) = \mathrm{Sc}(\tau_a(\varnothing, p)).
$$

The third case, the scope of a start action's writes, is the scope of the position it creates. The records do not say this (gap G-6).

**The first stage of the state check.** For an ordinary proposal $u = (a, p, c)$, writing $\mathrm{Sc}_u$ for the scope at $\sigma_c$ (with the third case when $\sigma_c = \varnothing$):

$$
u \in U_P^1(\sigma, \hat\xi) \iff a \in \mathrm{Aff}_P(\sigma_c) \;\land\; \mathrm{Aff}_S(a,p) \;\land\; \forall (\text{MUST}, \varphi) \in \mathrm{guard}(a) : \varphi(\hat\xi) = \top \;\land\; \forall (\text{MUST NOT}, \varphi) \in \mathrm{guard}(a) : \varphi(\hat\xi) = \bot \;\land\; \mathrm{Wr}(a,p) \subseteq \mathrm{Sc}_u.
$$

- A guard whose condition is $?$ refuses as cannot be determined, never as met or broken (C-K2.8).
- An absent affordance refuses as not afforded, naming whose declaration failed. A write beyond the scope refuses as not permitted (C-B5.12).
- SHOULD and SHOULD NOT guards define no membership. They define the warnings $\mathrm{Warn}$, which never block (C-P2.5).
- A deviation $(a, p, c, \varpi, \text{why})$ is in $U_P^1$ when $\varpi \in \mathrm{Pl}(\sigma_c)$, a rationale is given, and every condition above holds except the guards in $\mathrm{cov}(\varpi)$. Otherwise it refuses as not permitted (C-P2.7, C-B5.13).

**The second stage, the estimate,** uses $\Delta$ (section 2.3). The process-admissible set is

$$
U_P(\sigma, \hat\xi) = \{\, u \in U_P^1(\sigma, \hat\xi) \;:\; a \notin \operatorname{dom}(\mathrm{rule}) \;\lor\; \mathrm{rule}(a) \text{ holds on } \Delta(\hat\xi, u) \,\}.
$$

**The laws of motion.** When a permitted proposal passes the stale test (section 4.1) and its write receives answer $o$:

| Answer $o$ | Next domain state $\xi^{+}$ | Next position $\sigma^{+}_c$ |
|---|---|---|
| landed | $\delta_{a,p}(\xi \oplus w)$, changing only kinds in $\mathrm{Wr}(a,p) \subseteq \mathrm{Sc}_u$ | $\tau_a(\sigma_c, p)$ |
| no write | $\xi \oplus w$ | $\tau_a(\sigma_c, p)$ |
| a declared outcome | as that outcome says (C-B5.15) | as the outcome says; how is gap G-5 |
| stale, or cannot be determined | $\xi \oplus w$ | $\sigma_c$ |

The position changes only at a landing, never at a refusal (C-B5.16). An action whose several writes receive different answers is gap G-9. The base moves $\sigma$ itself. It never computes $\xi^{+}$: the authoritative system applies the write and answers $o$ (F-B28; C-B1.7). In `gds-core` terms the two updates are Mechanisms, "the only blocks that write to state" (`docs/framework/guide/blocks.md`); that the position's update is one differs from terms.md (section 7, Δ-15).

### 2.3 The metric vector: non-negative surrogates

The vector declares $m$ losses, each with a tolerance $\varepsilon_i$ and its conditioning map, the rules, and a version (C-P3; C-P3.1). The oracle gives raw outputs, and the conditioning map turns them into a loss (CA-9; C-K3.4). Through the domain–metric coupling, the level of loss $i$ on an observed state is

$$
L_i(\hat\xi) = \mathrm{cond}_i\big(\ell_i(\hat\xi \circ \beta_i)\big) \in \mathbb R_{\ge 0}.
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

Both $L$ and $\Delta$ are computed only where the process–metric coupling names the action. They are never computed at every resolution, and the vector is never summed unless a weighting is declared (C-P3.6; C-K4.5; F-B18; mission R-7). A malformed oracle output, or a loss outside $\mathbb R_{\ge 0}$, refuses as malformed. An oracle that cannot evaluate refuses as cannot be determined (F-B29; C-B5.10).

### 2.4 The logging policy: the system's record of its own behaviour

byoo's log is the system's record of its own behaviour: the proposals it received, the checks it ran, its decisions, the writes it made, and what it observed in making them. It is not a record of the modelled system's history, which belongs to the authoritative systems and is never rebuilt from the log (F-B28; C-P4.6). In control terms it is the controller's event log and audit trail, not a plant historian.

It runs in three stages.

1. **The raw event log.** Each resolution raises a finite set of events $\mathcal E_n$. Each kind comes from one of three sources:
   - the process, through the process–logging coupling;
   - the domain, through the domain–logging coupling, for the declared facts byoo read or wrote;
   - the base itself: refusals, checks, metric computations, authority results and landings, named directly (CA 2.4).
2. **The logging policy** acts on the raw events. Its trigger is

   $$
   T(e) = [\,\mathrm{kind}(e) \in N_P \cup N_D \cup N_B\,] \;\lor\; [\,e \text{ is a landing}\,],
   $$

   so nothing goes on to the store but what the policy names, except a landing, which always does: deviations by the records (C-P4.1; C-P2.7), and every other landing by the chief engineer's ruling on Δ-16. For each triggered event the log map gives the payload $\mathrm{Log}_{\mathrm{kind}(e)}(e, x)$.
3. **The logging pipeline** writes each triggered event to the persistent stores as $z_e = (\mathrm{Env}(e), \mathrm{Log}_{\mathrm{kind}(e)}(e, x))$. The envelope holds:
   - an id from content;
   - the case, the time, and the verified identity and roles bound;
   - the schema version and the versions in force;
   - the kind and payload;
   - the content hash $H$, computed over the event without its link;
   - the provenance kind (C-B3).

   $z_e$ is appended to the partition, holding its case and time, of each store the policy names for it. How a trigger names its store is not fixed (gap G-12). Within a partition, each event is linked to its predecessor's content hash, one writer per partition. This chain is provisional: it is held to M5 with rec 5 (C-B3.8).

No check reads the raw event log or the stores, and no working state is rebuilt from them (C-P4.6; C-K6.7; F-B28). The records do not name the raw event log as such, nor say whether it is kept once the pipeline has run (gap G-13).

The chief engineer's $\mathrm{Trigger}(x,u)$ is $T \circ \mathrm{Ev}$: the policy acts on raw events, which carry what the resolution did. His direction of 26 Dec 09:53 places the trigger on the raw events, as the records do (section 7, Δ-4).

### 2.5 The role policy: populations and admissible actions

The role policy declares the roles $R$ and the mapping $\mu$ from claims or groups to roles, and nothing else (C-P5.2).

**Identity stays at the boundary.** A request carries a credential, a token sent with the message the MCP server receives. At identify, the authority verifies it and returns the verified identity, issuer and subject together, which is the actor $\alpha$, and its claims; $\mu$ takes the claims to roles, $\rho(\alpha)$ (C-B4; C-B4.3). The credential is never kept, nor does it appear in a refusal, an event or the log (C-B4.4). After that step no check reads who the actor is, only $\rho(\alpha)$; the base holds no actor and no assignment (F-B36).

**Attribution to the actor, permission by role.** The two are kept apart. Permission is decided by roles alone: the role check reads $\rho(\alpha)$ and never the actor (C-B5.8). Attribution is to the specific actor: every logged event carries the verified identity and the roles bound, with the case and the time (F-B32, F-B34; mission R-8; C-B3). So the record says which actor did what, while the checks and $f$ never read who it was. In the dynamical system identity is a boundary signal: it enters through one map at one step, sets no permission except through roles, and is carried to the record as attribution. This is standard role-based access control with an audit trail.

Every landing is logged, attributed to its actor, whatever the class's policy names. The records say this of deviations (C-P2.7); for every other landing it is the chief engineer's ruling on Δ-16. So every act that changes the system is attributable.

Roles overlap, so actors fall into populations by role set: two actors with the same $\rho$ are interchangeable as far as the base is concerned (section 7, Δ-13). Through the role–process coupling, the role factor is

$$
U_R(\alpha) = \{\, u \in \mathcal U \;:\; \exists\, r \in \rho(\alpha),\; (r, \iota(u)) \in \Gamma \,\}.
$$

It depends only on the actor's roles and on the action's name, or the place's for a deviation (C-B5.8; C-K1.4). In access-control terms, $\Gamma$ is the permission assignment and $U_R(\alpha)$ is the set of permissions the actor's roles hold. A grant of a confirm step does not enter it, because the check reads the action's name alone; how such a grant constrains the actions afforded at that step is gap G-10. The actions admissible to actor $\alpha$ in state $x$, judged on the observation $\hat\xi$, are

$$
U_\alpha(x) = U_R(\alpha) \cap U_P(\sigma, \hat\xi).
$$

This is the chief engineer's "which actions $u$ are admissible given which state the lifecycle state machine is in", in the form mission R-16 requires. The role factor reads no state. All dependence on the state enters through $U_P$, which reads the lifecycle state and, through the process–domain coupling, the domain state. Actors act through the laws of motion: a role reaches the state only through actions of the process. A role factor that reads the lifecycle state itself is section 7, Δ-1.

### 2.6 What the world admits, and what the protocol permits

Two admissibilities are kept apart, as protocols and institutions keep them apart.

- **World-admissible.** $U^{\circ}(\xi)$ is the set of proposals whose writes the world admits from $\xi$: the systems written declare the affordance (C-B5.12; C-B1.9), and each write is a change in $\Upsilon_D$. This is what can be done at all.
- **Protocol-admissible.** $U_\alpha(x) = U_R(\alpha) \cap U_P(\sigma, \hat\xi)$ is what the SOP permits: a restriction imposed by policy functions that the base executes and enforces.

The protocol only restricts. The restriction is judged on belief, $\hat\xi$, while the world answers on its state, $\xi$. On a correct belief, $U_\alpha(x) \subseteq U^{\circ}(\xi)$ holds if the class's declared writes are among the changes the world admits: the first stage of the state check requires the system affordance, but nothing yet checks the declared writes against $\Upsilon_D$, which the records do not declare (Δ-18). On a stale or wrong belief the protocol may permit what the world then refuses; the world's answer at landing (the stale test, $o_n$, a declared outcome) is the arbiter, so every action that lands lies in $U^{\circ}(\xi)$ (section 4.1). The protocol never enlarges what the world admits.

## 3. The couplings as cross terms

Each part's map is defined on its own symbols. A coupling is a declared relation between two parts' symbols, and it is the only way one part's map can read the other's. When a coupling is absent, neither map has the other as an argument. When it is present, it is a cross term layered on the primary policies.

| Coupling | Symbols it declares | Cross term it creates | When absent |
|---|---|---|---|
| C-K1 role–process | $\Gamma$ | $U_R$ reads the process's action and place names | assembly refuses the class (C-K1.2); see Δ-2 |
| C-K2 process–domain | $K_\varphi$ for each named condition; $\mathrm{Sc}$ for each stage and step | named conditions read $\hat\xi$ on $K_\varphi$; writes are bounded by $\mathrm{Sc}$ | the process reads no domain fact and writes none |
| C-K3 domain–metric | $\beta_i$ for each loss | $L$ reads $\hat\xi$ | the vector is empty (C-K3.2) |
| C-K4 process–metric | $\mathrm{rule}$ | $U_P$ reads $\Delta$ for the named actions | no action needs an estimate (C-K4.2) |
| C-K5 process–logging | $N_P$, with $\mathrm{Log}_\kappa$ for each | $T$ and $\mathrm{Log}$ read process events and state | no process event is logged, except landings (Δ-16) |
| C-K6 domain–logging | $N_D$, with $\mathrm{Log}_\kappa$ for each | $T$ and $\mathrm{Log}$ read domain events and facts | no domain event is logged |

**The dependency matrix.** Number the parts 1 domain, 2 process, 3 metric, 4 logging, 5 role. $M$ is symmetric, with $M[v,v'] = 1$ exactly when a coupling joins parts $v$ and $v'$.

- The six cross terms are the entries (1,2), (1,3), (1,4), (2,3), (2,4) and (2,5).
- The four zeros, (1,5), (3,4), (3,5) and (4,5), are structural: assembly refuses a coupling that would fill one (matrix check M-2; `coupling-analysis.md` 2.1).
- The base's own events reach the logging policy without a coupling, because the base is not a part (CA 2.4).

**Optional and required.** A cross term is needed only where the parts use it. The matrix's Present-when column says when its absence leaves a map undefined; for example, a process that names a condition needs C-K2 to say what the condition reads (C-K2.2). C-K1 alone is required in every class (C-K1.2). The difference from the chief engineer's frame is section 7, Δ-2.

**The least coupled class.** C-K1 is the floor: without it the class does not assemble. With C-K1 and no other coupling:
- $\sigma$ moves only by granted actions, whose guards can name no condition (C-K2.2);
- $\xi$ moves only by outside change, since every scope is empty;
- $L$ is empty;
- only the base's own events are logged, landings among them.

Each further cross term adds one dependence. This is the layering the chief engineer describes.

**Indirect reach of a role into the domain.** The zero at (1,5) is a zero of direct dependence; the role policy reaches the domain through the process. For a role $r$, write $\mathrm{Sc}(\sigma_c; a, p)$ for the scope at $\sigma_c$, with the start-action case of section 2.2 at $\varnothing$:

$$
\mathrm{Reach}(r) = \bigcup_{a \,:\, (r,a) \in \Gamma} \;\; \bigcup_{\sigma_c \,:\, a \in \mathrm{Aff}_P(\sigma_c)} \;\; \bigcup_{p \in P_a} \big( \mathrm{Wr}(a,p) \cap \mathrm{Sc}(\sigma_c; a, p) \big).
$$

$\mathrm{Reach}^{*}(r)$ is the least set that contains $\mathrm{Reach}(r)$ and contains every derived kind $k$ with $\mathrm{in}(k) \cap \mathrm{Reach}^{*}(r) \ne \emptyset$. It is the closure under derivation, at any depth. Both are sets of kinds, not of states; they are not a reachable set in the control sense (`glossary.md`).

**Proposition 1.** By ordinary proposals, an actor writes only kinds in $\bigcup_{r \in \rho(\alpha)} \mathrm{Reach}(r)$. The values it can change, derived kinds included, lie in $\bigcup_{r \in \rho(\alpha)} \mathrm{Reach}^{*}(r)$.

*Proof.* An ordinary proposal lands only if it is in $U_R(\alpha) \cap U_P^1$ (section 4.1). Membership in $U_R$ needs $(r,a) \in \Gamma$ for some $r \in \rho(\alpha)$. Membership in $U_P^1$ needs $a \in \mathrm{Aff}_P(\sigma_c)$ and $\mathrm{Wr}(a,p)$ inside the scope. A landing changes only $\mathrm{Wr}(a,p)$ and, as a consequence, the derived kinds computed from them, directly or through other derived kinds (C-P1.8). $\square$

Deviations are excluded from Proposition 1, because the records do not say whether a deviation's write may leave the scope (gap G-2).

$\mathrm{Reach}$ is the composition of four declared relations: $\Gamma$ (C-K1), affordance (the process), the writes $\mathrm{Wr}$, and $\mathrm{Sc}$ (C-K2). None of them declares it, and changing it means changing one of them (`coupling-analysis.md` 2.1, indirect reach).

## 4. One resolution and the trajectory

### 4.1 The resolution map

At index $n$ the state is $x_n = (\xi_n, \sigma_n)$. A request arrives with a credential and a proposal $u_n$. The resolution runs in this order (C-B5.7; `coupling-analysis.md` 4):

1. **Intake.** A malformed $u_n$ refuses as a conformance finding and ends the action (C-B5.6).
2. **Identify.** The authority returns the verified identity $\alpha$ and claims, giving $\rho(\alpha)$, or the resolution refuses as credential not verified or authority unreachable. Either refusal ends the action; only logging follows (C-B4; C-B5.7). No system is read before this resolution (C-B5.2, C-B5.7).
3. **Two checks, independent and in either order.** Both run, and neither ends the other.
   - The role check: $u_n \in U_R(\alpha)$, or refuse as not permitted to the role.
   - The state check's first stage. It reads $\sigma_{n,c}$, which the instance holds (C-B5.16), and a fresh observation $\hat\xi_n$ of the kinds it needs, read through the adapters now. It decides $u_n \in U_P^1(\sigma_n, \hat\xi_n)$, or refuses as not afforded, not permitted, or cannot be determined.
4. **Estimate,** the state check's second stage. It runs where $\mathrm{rule}(a_n)$ is defined and the first stage permits. It computes $\Delta(\hat\xi_n, u_n)$ and applies $\mathrm{rule}(a_n)$, or refuses as improvement rule broken, malformed oracle output, cannot be determined, or code failure (C-B5.10).
5. **Decide.** $d_n \in \mathcal D$. The decision is permit when every check the proposal requires ran and permitted. Otherwise it is the set of failed checks, with any stage not run named as not evaluated (C-B5.11). Warnings travel with a permit (C-P2.5).
6. **Update.** On permit, the stale test asks whether the state the checks read still holds (C-B5.14):
   - $\sigma_{n,c}$ is unchanged;
   - every record whose observation the checks read (condition kinds and oracle inputs) still carries the token read;
   - each write's consistency scope still carries its tokens.

   One mismatch refuses as stale, naming the kinds and never the values. An answer of cannot say, or an unreachable system, is cannot be determined. If the test holds, the writes go to the adapters, which answer $o_n \in O$, and $x_{n+1}$ is as section 2.2's table gives it. On a refusal before any write, $x_{n+1} = (\xi_n \oplus w_n, \sigma_n)$: the position does not move (C-B5.16), and only outside change moves $\xi$.
7. **Log,** on every path, landed or refused: the resolution's raw events go through the logging policy, and the pipeline appends each triggered event to its partitions (section 2.4).

### 4.2 In GDS form

GDS writes one resolution as $h = f \circ g$: a policy $g$ maps state and inputs to a decision, and the state update map $f$ maps state and decision to the next state (`docs/framework/guide/glossary.md`; `docs/research/formal-representability.md`, Definition 1.4). With disturbances, $f : X \times \mathcal D \times W \to X$, and no disturbance may enter $g$ (`disturbance-formalization.md`, DST-001). A disturbance is the output of a boundary action with no inputs. Here:

- the controlled inputs are $\eta_n = (\text{credential}, u_n)$. The actor $\alpha$ is identify's output, not an input;
- $g(x_n, \eta_n) = d_n$, steps 1 to 5. Inside $g$ two outside systems are read: the authority, whose answer gives $\alpha$ and $\rho(\alpha)$, and the adapters, which give $\hat\xi_n$ or cannot say. Both are exogenous signals that $g$ reads, issued after identify;
- $f(x_n, d_n, (w_n, \omega_n)) = x_{n+1}$, step 6, with disturbances $W = \mathcal W \times \Omega$: the outside change, and the answering systems' disposition. The adapter's answer $o_n = \mathrm{ans}(d_n, w_n, \xi_n, \omega_n)$ is computed inside the update, from the disturbance and the write;
- $\mathrm{Ev}(x_n, \eta_n, d_n, o_n, x_{n+1}) = \mathcal E_n$, then $T$, $\mathrm{Log}$ and the pipeline, are the output map of step 7. Its result goes to the partitions $Z$, store state held outside $X$ and read by no check.

The admissible input space $U_x$ of GDS (`glossary.md`) corresponds to $U_\alpha(x)$, one for each actor; terms.md maps it to the process factor alone (section 7, Δ-10). Its structural skeleton, the kinds each guard reads, is $K_\varphi$. `gds-core` holds the same as `AdmissibleInputConstraint` with dependencies $A_{\mathrm{deps}}$ (`formal-representability.md`, Definition 1.4). terms.md maps GDS's exogenous signal and disturbance differently (section 7, Δ-17).

### 4.3 The listing

The listing is the admissible set read as a question, not an act (C-B5.3). For actor $\alpha$ at resolution $n$, $\Lambda_n^\alpha$ has one row for each action granted to $\alpha$'s roles in each running case. Each row carries the first stage's result, with its reasons and warnings, and the estimate where $\mathrm{rule}(a)$ is defined. A row is computed by the same checks as the act and gives the same result (C-B5.4). Where a check depends on the parameters $p$ (the system affordance, the writes and the estimate), C-B5.3 does not say which $p$ a row is evaluated for (gap G-11). The listing lands nothing and logs nothing of the action. It is what an agent sees before it acts (F-B21, F-I6).

### 4.4 The two checks commute

Let $K(u) = \bigcup_{\varphi} K_\varphi \cup \bigcup_i \beta_i(\mathrm{In}_i)$, over $u$'s guards and, where $\mathrm{rule}(a)$ is defined, every loss.

**Proposition 2.** The role check is a function of $(\rho(\alpha), \iota(u))$ only. The state check, both stages, is a function of $(\sigma_{n,c}, \hat\xi_n \text{ on } K(u), u)$ only. So $d_n$ is the conjunction of two separately evaluated predicates. Evaluating them in either order, or together, gives the same decision and the same set of failed checks.

*Proof.* The role check reads the roles and the name, and nothing about the case or the observation (C-B5.8). The state check reads nothing about the actor (C-B5.8; C-P2.6; C-B5.10). Neither writes, raises an event the other reads, or changes the case before landing (C-B5.8). The only argument they share is the proposal itself. A conjunction of predicates that share no state and have no side effects commutes. $\square$

### 4.5 Interleaving

The resolution of section 4.1 is atomic at index $n$. In practice, two proposals' checks may run before either lands. The stale test makes that harmless for single writes.

**Proposition 3.** Take an execution in which checks and landings of different proposals interleave. Suppose each landing makes at most one write, and is conditional on the tokens and position its checks read (C-B5.14; C-B1.2). Then the execution gives the same landed writes and positions as the serial execution of its landed proposals, in landing order.

*Proof.* Order the landed proposals by landing. A proposal lands only if, at landing, every token and the position its checks read are unchanged since it read them. So its checks, evaluated at its landing, read the same arguments and give the same result (Proposition 2's arguments). This includes the case position, so two actions on one case cannot both land on the same position. Refused proposals change neither $\xi$ nor $\sigma$. $\square$

**Several writes.** The records add no atomicity across systems, by decision (C-B5.15). An action with several writes may have one land and the next be declined or go stale. How the position then moves, and whether the position test is atomic with a write to an outside system, is gap G-9; Proposition 3 is stated for single writes for that reason.

### 4.6 What agents know, and what they expect

No agent sees the state. Each acts on a listing, which rests on an observation taken when the listing was computed, possibly several resolutions before the act (section 4.3). Between that observation and the act, other agents' actions and outside change may move the state. The stale test refuses an act whose checks read a state that no longer holds, but it compares only what the act's own checks read (C-B5.14).

An estimate is an expectation, not an outcome. $\Delta(\hat\xi_n, u_n)$ is computed on the state as if $u_n$ had landed (C-K3.6). The realised change, $L(\hat\xi_{n'}) - L(\hat\xi_n)$ observed at some later resolution $n' > n$, may differ for four reasons:
- outside change between $n$ and $n'$ (F-B23);
- other agents' landings in between, each of which estimated its own effect only;
- a declared outcome in place of the write (C-B5.15);
- error in the as-if read, or an oracle that answers differently on the same inputs.

The difference is seen only later, and only if a later resolution computes the loss again: an estimate for another action, or a metric event logged (C-K4; CA 2.4). Nothing reconciles the two in the base; the record lets an analysis do it (section 5.5).

In the influence diagram this is the information structure (section 5.2). Each decision node's parents are a listing, of resolution $n$ or earlier, never the true state, others' decisions or the next state. Agents choose without seeing one another's simultaneous choices, and on observations that may be out of date. The diagram does not assume that any subsystem has correct or current information about another.

### 4.7 Cases and trajectories

Cases are coordinates of $\sigma$ and interact only through the domain state they share. A trajectory, in GDS's sense of a sequence of states (`glossary.md`), is $(x_n)_{n \ge 0}$ for given proposals and disturbances. The base does not hold it and never rebuilds it (F-B28). What it keeps is the record of its own behaviour, the partitions (section 7, Δ-14).

## 5. The influence diagram and the computation DAG

### 5.1 Multi-agent influence diagrams

A multi-agent influence diagram (Koller and Milch, *Games and Economic Behavior* 45, 2003) is a directed acyclic graph with four kinds of node:

- chance nodes;
- decision nodes, each owned by one agent;
- deterministic nodes;
- utility nodes, each owned by an agent and with no children.

Arcs into a decision node are information arcs: what its owner knows when it chooses. Unrolled over resolutions, the diagram of a dynamical system is a DAG when the arcs within a resolution are acyclic and arcs between resolutions go forward only. Each slice is one state update drawn as a data pipeline whose terminal nodes are the next state, on which later slices condition.

### 5.2 The diagram of a class

From a class's declarations alone, the diagram of resolution $n$ is determined as follows (figure 8). Arcs are structural: each is the union over every afforded action and parameter, not the arc of one chosen action. Two plates repeat nodes: cases, whose nodes share the domain nodes, and actors. A class declares no actors (F-B36), so the actor plate repeats per actor, its nodes grouped by role set, the populations of the chief engineer's frame; its size is the instance's.

**Nodes.**
- Chance nodes:
  - $\xi_{n,k}$ for each kind $k \in K$ that is not derived;
  - $\sigma_{n,c}$, on the case plate;
  - $\rho$, on the actor plate;
  - $w_n$ and $\omega_n$, the disturbances;
  - $\psi_n$, which actor's proposal the base processes at $n$.
- Decision nodes: $u_n^\alpha \in \mathcal U \cup \{\text{none}\}$, on the actor plate, where none is no proposal. Actors with the same role set see the same listing and may share a decision rule.
- Deterministic nodes:
  - $\xi_{n,k}$ for each derived kind, from $\xi_{n,j}$ for $j \in \mathrm{in}(k)$;
  - $\varphi_n$ for each condition;
  - $L_n$;
  - the listing $\Lambda_n^\alpha$, on the actor plate;
  - the act's checks: the role check, the first stage and $\Delta_n$;
  - $d_n$; $o_n = \mathrm{ans}(d_n, w_n, \xi_n, \omega_n)$; $\sigma_{n+1}$, $\xi_{n+1}$ and the partitions $Z_{n+1}$.
- Utility nodes: none is declared by a class. An analysis of the class adds them as leaves, for example a team utility from $L$ under a declared weighting (section 5.5; section 7, Δ-8).

**Arcs, each from one declaration.**

| Arc | From the declaration |
|---|---|
| $\xi_{n,j} \to \xi_{n,k}$ for $j \in \mathrm{in}(k)$, in every slice | C-P1.8 |
| $\xi_{n,k} \to \varphi_n$ for $k \in K_\varphi$ | C-K2.3 |
| $\xi_{n,k} \to L_n$ for $k \in \beta_i(\mathrm{In}_i)$ | C-K3 |
| $\sigma_n, \varphi_n, \rho, L_n, \xi_n \to \Lambda_n^\alpha$ | the listing: $\Gamma$ (C-K1), affordance and guards (C-P2), scopes (C-K2), estimates per named candidate (C-K4, C-K3.6) |
| information: $\Lambda_{n^{-}}^\alpha \to u_n^\alpha$, for one $n^{-} \le n$ | what an agent sees before acting, possibly earlier (F-B21, F-I6; C-B5.3) |
| $u_n^{\alpha}$ for every $\alpha$, $\psi_n \to$ the act's checks | the processed proposal |
| $\rho, \sigma_n, \varphi_n, L_n, \xi_n \to$ the act's checks $\to d_n$ | the same checks as the listing (C-B5.4) |
| $d_n, w_n, \xi_n, \omega_n \to o_n$ | the answering system (C-B1.7) |
| $\xi_{n,k}, w_n \to \xi_{n+1,k}$ for every kind not derived | persistence and outside change (F-B23) |
| $d_n, o_n \to \xi_{n+1,k}$ for $k \in \mathrm{Wr}(a,p) \cap \mathrm{Sc}$, over afforded $(a,p)$ | the writes (C-K2.5 to C-K2.7) |
| $d_n, o_n, \sigma_n \to \sigma_{n+1}$ | $\tau_a$ (C-P2); C-B5.15, C-B5.16 |
| $d_n, o_n, x_n, x_{n+1}, Z_n \to Z_{n+1}$ | the raw events, $N_P$, $N_D$, $N_B$, every landing, and the link to the predecessor (C-K5, C-K6, C-P4; C-B3.8; Δ-16) |

**Proposition 4.** If the derivation graph on $K$ (an arc from each $j \in \mathrm{in}(k)$ to $k$) is acyclic, the diagram is acyclic.

*Proof.* Within a slice, the derivation arcs are acyclic by premise and run from kinds to kinds. The listing reads only resolution $n$'s chance and derived nodes and $L_n$, never a decision; an information arc from an earlier listing runs forward in time. The decisions feed only the act's checks, which feed only $d_n$; $d_n$ feeds $o_n$ and the resolution $n+1$ nodes. No node of resolution $n$ reads a node of resolution $n+1$. No node reads $Z$ except $Z_{n+1}$ (C-P4.6). $\square$

C-P1.8 does not forbid a cycle of derivations (gap G-7).

**A kind with no arc but persistence.** A kind that no condition reads, no oracle binds, no scope names, no derivation uses and no trigger logs still has its persistence arc: it moves only by outside change, and the base neither reads it nor writes it. A kind that C-K6 logs is read for the record only (C-K6.7).

### 5.3 The computation DAG of one resolution

Each node of section 4.1 gets a rank (figure 9):

| Rank | Nodes | GDS role (`docs/framework/guide/blocks.md`) |
|---|---|---|
| 0 | proposal and credential | BoundaryAction |
| — | the state $x_n = (\xi_n, \sigma_n)$ | state variables of Entities, read by blocks; not a block |
| — | disturbances $w_n$, $\omega_n$ | BoundaryAction with no inputs, into the update only |
| 1 | intake | Policy |
| 2 | identify | Policy |
| 3 | role check; state check, first stage, reading $\sigma_{n,c}$ and $\hat\xi_n$ through the adapters | Policy |
| 4 | estimate, calling the oracles inside it | Policy |
| 5 | decide | Policy |
| 6 | update: on permit, the stale test, the writes through the adapters and their answer $o_n$; on every path, outside change $w_n$ | Mechanism |
| 7 | raw event log: $\mathrm{Ev}$ | output map |
| 8 | logging policy: $T$, $\mathrm{Log}$ | output map |
| 9 | logging pipeline: $\mathrm{Env}$, hash, link, append | output map, writing store state outside $X$ |
| — | the partitions $Z$ | store state outside $X$, written only by rank 9; not a block |

**Blocks are slots for computations; wires are slots for data flows.** In the reference architecture each block is a slot that a computation fills, and each wire a slot for a typed flow of data. Some slots the base fills itself; the rest are filled by the class's policies or the instance's bindings. A coupling does not carry data: it fills parameters of block slots ($\Gamma$, $K_\varphi$, $\mathrm{Sc}$, $\beta$, $\mathrm{rule}$, $N_P$, $N_D$). Figure 9 draws exactly these blocks and wires.

| Block | Rank | Filled by |
|---|---|---|
| proposal | 0 | the agent |
| intake | 1 | the base, against the class's action and parameter declarations (C-B5.6) |
| identify | 2 | the instance's authority, with the class's $\mu$ (C-B4; C-P5) |
| role check | 3 | the base, with the class's $\Gamma$ (C-K1) |
| state check, first stage | 3 | the base, with the class's $\mathrm{Aff}_P$, guards, $K_\varphi$ and $\mathrm{Sc}$, reading through the instance's adapters (C-P2; C-K2; C-B1) |
| estimate | 4 | the base, with the class's $L$, $\beta$ and $\mathrm{rule}$, and the instance's oracles (C-P3; C-K3; C-K4; C-B2) |
| decide | 5 | the base (C-B5.11) |
| update | 6 | the base's stale test and $\tau_a$; the writes by the authoritative systems through the adapters (C-B5.14, C-B5.15) |
| raw event log | 7 | the base, with the class's event kinds (C-P2.9; C-P1.5; CA 2.4) |
| logging policy | 8 | the class's $T$ and $\mathrm{Log}$ (C-P4; C-K5; C-K6), with every landing (Δ-16) |
| logging pipeline | 9 | the base, into the instance's stores (C-B3) |

| Wire | From | To | Type |
|---|---|---|---|
| W1 | proposal | intake | credential $\times\, \mathcal U$ |
| W2 | intake | identify | credential; well-formed $u_n$ |
| W3 | identify | role check | $\rho(\alpha) \subseteq R$; $\iota(u_n)$ |
| W4 | identify | state check | $u_n$ |
| W5 | state $x_n$ | state check | $\sigma_{n,c} \in \Sigma_\varnothing$; $\hat\xi_n$ on $K(u_n)$, with tokens, in $\hat X_D$ |
| W6 | state check | estimate | the first stage's result in $\mathbb B_?$; $u_n$; $\hat\xi_n$ |
| W7 | role check | decide | $\mathbb B$, with the reason |
| W8 | state check | decide | $\mathbb B_?$, with reasons and $\mathrm{Warn}$; $\sigma_{n,c}$ and the tokens read |
| W9 | estimate | decide | $\Delta \in \mathbb R^m$; the rule's result in $\mathbb B_?$; the oracle inputs' tokens |
| W10 | decide | update | $d_n \in \mathcal D$; $u_n$; $\sigma_{n,c}$ and the tokens the checks read |
| W11 | state $x_n$ | update | the current $\sigma_{n,c}$ and tokens, at landing |
| W12 | disturbances | update | $(w_n, \omega_n) \in \mathcal W \times \Omega$ |
| W13 | update | state $x_{n+1}$ | $X$: the temporal loop |
| W14 | intake; identify | raw event log | the refusal that ended the action |
| W15 | decide | raw event log | $d_n$; $u_n$; $\alpha$ and $\rho(\alpha)$; $\mathrm{Warn}$; $\Delta$ |
| W16 | update | raw event log | $x_n$, $x_{n+1}$; $o_n$ |
| W17 | raw event log | logging policy | $\mathcal E_n$ |
| W18 | logging policy | logging pipeline | each triggered event with its payload |
| W19 | logging pipeline | partitions | $z_e$, with envelope and link |
| W20 | partitions at $n$ | partitions at $n+1$ | the partition heads, carried across the resolution |

**Map from diagram to DAG.**
- The act's checks of section 5.2 are ranks 3 to 5; $d_n$ is rank 5.
- $\sigma_{n+1}$, $\xi_{n+1}$ and $o_n$ come from rank 6, and $Z_{n+1}$ from ranks 7 to 9.
- $\varphi_n$, $L_n$ and the derived kinds the checks need are read or computed inside ranks 3 and 4, and only there.
- The listing $\Lambda_n^\alpha$ is not part of the act: it is the listing operation (C-B5.3), which runs ranks 2 to 4 for each candidate and stops before rank 5.

**Where the losses sit.** The chief engineer's $y = \mathrm{Loss}(x,u)$ and the log are outputs, which `gds-core` would draw as ControlAction blocks ("Output observable y = C(x, d)", `blocks.md`), and terms.md maps the vector to `StateMetric`. Here $L$ is computed inside the estimate, at rank 4, because it is computed only where an action needs an estimate and feeds the decision (C-P3.6; C-K4). That difference is section 7, Δ-15.

**Proposition 5.** Within a resolution every arc goes from a lower rank to a higher one, so one resolution is a DAG. Between resolutions there are only two kinds of arc: from rank 6 at $n$ into the state at $n+1$ (W13, the temporal loop on $X$), and from the partitions at $n$, written by rank 9, to the partitions at $n+1$ (W20, the partition heads, store state outside $X$). So the graph unrolled over any number of resolutions is a DAG.

*Proof.* The arcs of section 4.1 and the wires W1 to W20 go forward in rank, except W13 and W20, the two arcs between resolutions. Three facts rule out a backward arc:
- a derived kind is computed by its authority from observed inputs and read at rank 3, never from an estimate (C-P1.8);
- a guard reads no estimate; only the rule at rank 4 does (C-K2.4; F-B16);
- no check reads the raw event log or the stores (C-P4.6; C-K6.7; F-B28).

Both kinds of arc between resolutions run forward in time. $\square$

This is `gds-core`'s check G-006, covariant acyclicity within an evaluation, with covariant temporal arcs as the only arcs across a resolution (`docs/framework/guide/verification.md`, G-006; `blocks.md`, Temporal Loop). The partition heads are a second temporal arc that `gds-core`'s state does not hold.

Proposition 5 is also a design constraint: the three facts must survive every later change. A guard that read the log would join the case's history to admissibility, which F-B38 holds as future scope, and would add an arc from the stores into rank 3.

### 5.4 Two readings of the agents in GDS

In the resolution DAG the agents are exogenous: their proposals are BoundaryActions, and the base is the environment, implementing $U_\alpha$ and $f$. To study the multi-agent system itself, for example to solve the diagram, each agent becomes a Policy block from its listing to $\mathcal U \cup \{\text{none}\}$, and the base's checks become the admissibility constraint on it. Both readings use the same $X$, $f$, $U_\alpha$ and arcs. They differ only in where the agents' choice is drawn. terms.md maps Policy and Decision to "no counterpart", so this is section 7, Δ-9.

### 5.5 A class as a cooperative game

**Typed policies.** The base fixes the type of every policy a class fills in. Two primitive types carry the system's judgements: the Booleans of the guards, $\mathbb B_?$, and the non-negative reals of the losses, $\mathbb R_{\ge 0}$. A class supplies:

| Policy | Type | Part or coupling |
|---|---|---|
| the domain's kinds and declared writes | $K$, $X_k$, $\mathrm{DW}$ | C-P1 |
| the laws of motion | $\tau_a : \Sigma_\varnothing \times P_a \to \Sigma$; $\mathrm{Aff}_P : \Sigma_\varnothing \to 2^A$ | C-P2 |
| each guard's condition | $\varphi : \hat X_D \to \mathbb B_?$, reading $K_\varphi$ | C-P2, C-K2 |
| each loss | $L_i : \hat X_D \to \mathbb R_{\ge 0}$, reading $\beta_i$ | C-P3, C-K3 |
| each rule | $\mathrm{rule}(a) : \mathbb R^m \to \mathbb B$ | C-P3, C-K4 |
| the trigger | $T : \mathfrak E \to \mathbb B$ | C-P4, C-K5, C-K6 |
| the roles and permissions | $\mu$: a claim to $2^R$; $\Gamma \subseteq R \times (A \cup \mathrm{Pl} \cup \{(s,\text{confirm})\})$ | C-P5, C-K1 |
| the write scopes | $\mathrm{Sc} : S \cup \bigcup_s \{s\} \times Q(s) \to 2^K$ | C-K2 |

**Assembly is type checking.** Each coupling fills parameters of the block slots of section 5.3. Assembly checks that every name a coupling uses resolves in the parts it joins, that each filled parameter has the type its slot requires, and that no coupling fills a structural zero of $M$ (couplings.md M-1 to M-4; the C-P and C-K refusals). Once gaps G-1, G-3, G-4, G-5, G-7, G-8, G-9, G-10, G-11 and G-12 are closed, and assembly also checks that derivations form no cycle (Proposition 4's premise), a class that assembles is well typed: every map of sections 2 to 4 is defined on its arguments, and the resolution DAG of section 5.3 exists.

**The game a class instantiates.** A well-typed class, with an instance's actors, defines a game:
- players: the actors, grouped into populations by role set (section 2.5);
- each player's admissible actions in state $x$: $U_\alpha(x)$;
- strategies: decision rules from a player's listing to $\mathcal U \cup \{\text{none}\}$ (section 5.4);
- shared dynamics: $f$, with disturbances $w$ and $\omega$;
- information: a listing, an observation that may be stale (section 4.6);
- a common objective: the loss vector $L$, shared by every player.

The game is cooperative in the sense of cooperative control: there is one shared objective and no per-player payoff (section 7, Δ-8). With one shared cost the game is an identical-interest, or team, game. Under a declared weighting $\nu$, $J = \nu^{\top} L$ is a potential for it, with or without a rule. What the improvement rule adds is a constraint on the actions C-K4 names: estimated descent.
- Under the directional rule with weights $\nu$, such an action is admitted only if its estimate does not increase $J$.
- Under the elementwise rule, such an action is admitted only if its estimate raises no loss: an estimated weak Pareto improvement, so $\nu^{\top} L$ is estimated non-increasing for every $\nu \ge 0$. A single scalar potential exists only under a declared weighting.
- Under inform only, nothing is enforced.

Three limits hold, each from the records:
- descent holds for estimates, not outcomes (section 4.6);
- it holds only for the actions C-K4 names; other actions and outside change may increase $J$;
- it constrains each admitted action, not the order in which actions arrive.

**Analysing a game: expected and measured losses.** A game can be analysed two ways, and the difference between them is part of the analysis. Take a run of resolutions $0, \ldots, \bar n - 1$, with one version of the metric vector throughout (C-P3.1; a change of version makes the two ends incomparable).

- **Expected reduction.** The sum of the estimates of the actions that landed with one:

  $$
  \mathrm{Exp}_{\bar n} = -\sum_{n < \bar n,\; a_n \in \operatorname{dom}(\mathrm{rule}),\; \text{landed}} \Delta(\hat\xi_n, u_n).
  $$

  It says what the players intended, by their predictions. It is read from the record where metric computations are logged ($N_B$; CA 2.4).
- **Measured change.** $L(\check\xi_{\bar n}) - L(\check\xi_0)$, from losses computed on an analysis's full observations at the two times. The base computes losses only where an action needs an estimate (C-P3.6), so a measurement is an analysis's read of the systems; computing it on a schedule is section 7, Δ-12.
- **The residual,** defined as the difference:

  $$
  \mathrm{Res}_{\bar n} := L(\check\xi_{\bar n}) - L(\check\xi_0) + \mathrm{Exp}_{\bar n}, \qquad\text{so}\qquad L(\check\xi_{\bar n}) - L(\check\xi_0) = -\mathrm{Exp}_{\bar n} + \mathrm{Res}_{\bar n}.
  $$

  It collects the causes of section 4.6: outside change, the effects of actions with no estimate, declared outcomes in place of writes, and error in the as-if read. The same oracles compute both sides, so an oracle's own bias does not show in the residual; only its inconsistency does.

A game whose expected reduction is large and whose residual is small is achieving what its players predict. A large residual says the predictions or the information are wrong, and its pattern across resolutions says which: drift with no actions is outside change, and error concentrated on one action kind is that kind's estimate. The base supplies the estimates, the record and the declarations. The analysis is an analyst's, outside the base.

**The base as a reference architecture.** The base encodes the canonical form: the types, the order of checks, the resolution map and the wirings that may exist. A concrete class fills in every policy, and is admitted only if it type-checks. In that sense the base is a reference architecture for a cooperative game, and a class is one game in it.

## 6. Correspondence

| Object | Records | Logical block | `gds-core` |
|---|---|---|---|
| $X_D$, kinds, derived kinds | C-P1; F-B28 | LB12 | state space; Entity variables typed by TypeDef (`glossary.md`; `formal-representability.md`, Definition 1.3) |
| $\hat\xi$, tokens, adapter reads | C-B1.1 to C-B1.5 | LB12 | an exogenous signal read inside the policy (Δ-17) |
| $w$; $\omega$, with $o = \mathrm{ans}(\ldots)$ | F-B23; C-B1.3; C-B1.7; C-B5.15 | LB12 (noticed, never overwritten) | disturbances (`disturbance-formalization.md`); $o$ computed inside the Mechanism |
| $\Sigma$, $\sigma$, $\tau_a$ | C-P2.1 to C-P2.3, C-P2.10; C-B5.16 | LB4, LB5, LB7 | state variables of a case entity; a Mechanism (Δ-15) |
| $U_P^1$, guards, $\mathrm{Warn}$, deviations | C-P2.5 to C-P2.8; C-K2; C-B5.12, C-B5.13 | LB6, LB8 | $U_x$; AdmissibleInputConstraint with $A_{\mathrm{deps}}$ |
| $\delta_{a,p}$, $\mathrm{Sc}$, $\mathrm{Wr}$ | F-B17, F-B24, F-B25; C-K2.5 to C-K2.7 | LB12, LB6 | a Mechanism and the state it `updates` |
| $L$, $\Delta$, $\ell_i$, $\mathrm{cond}_i$, $\beta_i$, $\varepsilon$, rules | C-P3; C-K3; C-K4; C-B2 | LB9 | `StateMetric` in terms.md; here computed inside a Policy (Δ-15); versions and tolerances as parameters |
| $\mathcal E_n$, $T$, $\mathrm{Log}$, $\mathrm{Env}$, $Z$ | C-P4; C-K5; C-K6; C-B3 | LB10 | output map; store state outside $X$ |
| $\mu$, $\rho$, $\Gamma$, $U_R$ | C-P5; C-K1; C-B4 | LB11 | a constraint on decisions; agents as BoundaryActions or Policies (5.4) |
| the resolution map, ranks, the listing | `coupling-analysis.md` 4; C-B5.3 to C-B5.18 | LB8 | $h = f \circ g$; `>>` composition; G-006 |
| the matrix $M$ and assembly | `coupling-analysis.md` 2.1; couplings.md M-1 to M-4; C-P/C-K refusals | LB1 to LB3 | block parameters; building and verifying a GDSSpec |
| the five operations | C-B5.1 | LB13 | none: the surface is byoo's |

Every logical block LB1 to LB13 appears in the third column, and every object of sections 2 to 4 has a block. This is the check by which the package architecture can be evaluated against the functional one.

## 7. Differences and gaps

### 7.1 Where the chief engineer's frame and the records differ

Each row says what the spec follows and what the records say. Rows marked **decision** change the records if he chooses the other way; the rest are notes.

| Id | His frame | The records | The spec | What would change |
|---|---|---|---|---|
| Δ-1 **decision** | The role policy says which actions are admissible given the lifecycle state | The role factor reads only roles and the action's name; state dependence is the process's | $U_\alpha = U_R \cap U_P$: the role factor reads no state, which is acting through the laws of motion | If a grant may name a stage ($\Gamma \subseteq R \times A \times S$): mission R-4 and R-16; F-B12, F-B14; CA-7, CA-16 and `coupling-analysis.md` 2.3; C-K1.1 (which refuses a stage name in a grant), C-K1.4, C-P5.4, C-P5.5, C-B5.8; logical.md CN-28; terms.md's Role check row; Proposition 2. A stage-specific grant is otherwise written as an action afforded only in that stage |
| Δ-2 **decision** | Couplings are optional, layered on the primary policies | Five are optional by their Present-when; C-K1 is required in every class, and a class without it is refused (C-K1.2) | As the records | If C-K1 becomes optional, and its absence means roles are unconstrained ($U_R = \mathcal U$): C-K1.2, C-K1.5, C-K1.6, matrix row 2-5's Present when and the M-2 test, and R-16's "permits ... when the coupling grants it" |
| Δ-3 **decision** | $y_i = \mathrm{Loss}_i(x,u)$ on the whole state | Losses read domain kinds only (C-K3; C-P3.7) | $L$ on $\hat\xi$; $u$ enters through $\hat\xi^{+}$ | If a loss may read case positions (for example the time a case has spent in a stage): a process–metric binding beside C-K3, and C-P3.7 |
| Δ-4 answered (26 Dec 09:53) | $\mathrm{Trigger}(x,u)$, a predicate on state and action | A trigger is a set of event kinds (C-P4.1, C-P4.2, C-K5, C-K6) | His later direction puts the logging policy on the raw event log, as the records do: $T$ on events | Nothing, unless he rules that a trigger may also test a named condition on observed state: then C-K5, C-K6 and C-P4.2 gain a condition form; C-K5.1, which bars domain facts from the process–logging coupling; and matrix row 2-4 |
| Δ-5 note | The domain ontology is the state space $X$ | The case position is the process's (C-P2.3); terms.md maps "State space (X)" to the kinds of fact, and C-P1 rests on rec 4 (`trade-studies/gds-core.md`) for it | $X = X_D \times \Sigma_\varnothing^{\,C}$ | terms.md's row and C-P1's rec 4 sentence would name $X_D$, not $X$ |
| Δ-6 **decision** | The code is built on DSG's GDS modeling work | Rec 4: `gds-core` vocabulary only, no structure and no dependency (`MISSION-2.md`, Agent's defaults: "surveyed, never a dependency"; `contracts/README.md` section 2; `trade-studies/gds-core.md`) | GDS is the formal language in which the functional architecture is stated. The code takes no GDS structure and no dependency, so rec 4 holds as written | Building the code on GDS structure is the trade study's G1, which review-package 4.7 says reopens rec 1 and the structure of every part; that is its reach. Also `contracts/README.md` section 2, terms.md's mapping, `trade-studies/gds-core.md`, review-package 4.7, and the wording of C-P1, C-P3 and C-K2. A dependency on `gds-framework` would also change the mission's default |
| Δ-7 note | — | One writer per partition (C-B3.8) | Event-indexed time; interleaving of single writes is serialisable (Proposition 3) | Nothing |
| Δ-8 note | Losses are surrogates | One shared vector; agents' utilities are not modeled | A class declares no utility node; an analysis adds them | A per-role objective would be a new declaration, future scope |
| Δ-9 decision (terms only) | — | terms.md: Policy and Decision have no counterpart, since decisions are the operators' | The base's checks are Policy blocks, and $d_n$ is a decision of the resolution; agents' choices are decisions in the influence diagram (5.4) | terms.md's two rows |
| Δ-10 decision (terms only) | — | terms.md maps $U_x$ to the process factor alone | $U_x$ corresponds to $U_\alpha$, the role factor included | terms.md's row |
| Δ-11 note | $x^{+} = f(x,u)$ | The base owns no domain state: outside change and the answering systems enter the update, and the base computes no $\delta$ (F-B23, F-B28; C-B1.7) | $f(x, d, (w, \omega))$ | Nothing; the frame is refined, not changed |
| Δ-12 **decision** | $y_i$ as an output of every resolution | Losses are computed only where the process calls for them (C-P3.6; F-B18; mission R-7) | $y_i$ read as the loss after the proposed action, computed only for estimates | If loss levels are to be reported at every resolution or on a schedule: C-P3.6, C-K4.5, F-B18 and mission R-7 |
| Δ-13 note | Roles lump actors into populations | Roles overlap: an actor may hold several (C-B4) | Populations are classes of actors with the same role set | Nothing |
| Δ-14 note | The log, appended, forms a trajectory | A GDS trajectory is a sequence of states, which byoo never rebuilds (terms.md: not mapped; F-B28) | The partitions are byoo's record of its own behaviour; the state trajectory is not held | Nothing |
| Δ-15 decision (terms only) | — | terms.md maps the metric vector to `StateMetric`, and gives Mechanism only to a declared write landed through an adapter | $L$ is computed inside the estimate, a Policy, because it feeds the decision; the case position's update $\tau_a$ is a Mechanism too | terms.md's StateMetric and Mechanism rows |
| Δ-16 **ruled** (26 Dec) | Track which specific actor did what; permission by role | Logged events are attributed to the actor (F-B32, F-B34; R-8); an ordinary landing is logged only if the class's policy names it (F-B31; C-P4.1); deviations always (C-P2.7) | His ruling: every landing is logged as a base event, attributed to the actor, as a deviation is | F-B31, C-P4.1, C-K5.6 and mission R-9, in the contract revision after M5 |
| Δ-17 decision (terms only) | — | terms.md maps GDS's "Exogenous signal; BoundaryAction" to "an observation, or an outside change", and "Disturbance" to outside change only | The proposal is the BoundaryAction; an observation is an exogenous signal read inside $g$; the disturbances are outside change and the answering systems' disposition | terms.md's two rows |
| Δ-18 **directed** (26 Dec 10:05) | The domain ontology is a model of the world's state and must be able to include dynamics describing what can change; the world admits actions and the protocol restricts them | The domain ontology declares kinds, declared writes (what byoo can change) and event kinds (C-P1.3, C-P1.5); outside change is noticed but not declared (F-B23); the system affordance is declared through adapters (C-B5.12) | His direction: $\Upsilon_D$, the domain's dynamics; landed actions lie in $U^{\circ}$, and the protocol restricts within it (section 2.6) | C-P1 gains a declaration of the changes the world admits outside byoo (which kinds change, and from what to what), and C-B1 how an adapter reports them; terms.md's Domain ontology row; mission R-1's domain clause. In the contract revision after M5 |

### 7.2 Gaps in the records the formalisation exposes

These are defects in the contracts, not differences of frame. They are fixed in the contract revision that follows M5's rulings. That revision is needed anyway for any recommendation the chief engineer changes (review-package section 5).

| Id | Gap | Where it shows | Proposed home |
|---|---|---|---|
| G-1 | Nothing says where an action names its declared writes. The process names no kind (C-P2.4), and C-K2 declares scopes per stage and step only, yet C-K2.7 reads "the action's declared writes" | $\mathrm{Wr}(a,p)$ | C-K2: for each action, the declared writes of C-P1.3 it makes |
| G-2 | Whether a deviation may write beyond the scope of its stage and step | Proposition 1 | C-P2.7 or C-K2.6 |
| G-3 | The read of a state as if an action had landed is recorded as a gap in C-B1, while C-K3.6 relies on it | $\hat\xi^{+}$ | C-B1 |
| G-4 | Which guards a deviation place departs from | $\mathrm{cov}(\varpi)$ | C-P2.7 |
| G-5 | How a case's position follows each declared outcome of a declined write ("as the outcome says", C-B5.15) | section 2.2's table | C-P2 or C-B5.15 |
| G-6 | Which scope bounds a start action's writes, when no case position exists yet (C-P2.10 against C-K2.5) | $\mathrm{Sc}(\varnothing; a, p)$ | C-K2.5: the scope of the position the start action creates |
| G-7 | Whether a kind may derive from a derived kind, and that derivations form no cycle (C-P1.8 is silent) | $\mathrm{Reach}^{*}$; Proposition 4 | C-P1.8 |
| G-8 | A condition on the case position alone: CA section 5, row 1 allows it with no coupling, but under C-P2.5 the process defines no condition and under C-K2.2 and C-K2.3 every named condition reads domain kinds | $\mathcal C$ | C-P2.5 or C-K2.3 |
| G-9 | No atomicity across systems is a recorded decision (C-B5.15). What is missing is how the position moves when some of an action's writes land and others are declined or stale, and whether the position test is atomic with a write to an outside system | Proposition 3; section 4.5 | C-B5.14 and C-B5.15, with G-5 |
| G-10 | How a grant of a confirm step enters the role check: LB5 and C-K1.6 say a role holds the step, while C-K1.4 and C-B5.8 key the check by the action's name alone | $\Gamma$, $U_R$ | C-K1.4 and C-B5.8 |
| G-11 | For which parameters a listing row is evaluated, where a check depends on them | $\Lambda_n^\alpha$ | C-B5.3 |
| G-12 | How a trigger names the store it writes to; already recorded as open in C-K5's interface ("a gap left to C-B3") | section 2.4 | C-P4.1 or C-B3 |
| G-13 | The raw event log is not named in the records, nor whether it is kept once the pipeline has run | section 2.4 | C-P4 and C-B3 |

## 8. A worked example

This is a synthetic letter-of-support class, derived to show section 5.2's construction. Where gap G-1 leaves no home for an action's writes, they are written beside the action. Where gap G-6 leaves the start action's scope open, section 2.2's reading is used.

**Domain.**
- Kinds: request, draft, signature, and the derived kind complete, with $\mathrm{in}(\text{complete}) = \{\text{draft}\}$.
- Declared writes: one each for request, draft and signature, each with the outcome deferred.
- Authority: one synthetic document system for all four kinds, which computes complete.

**Process.**
- Stages: intake (entry), drafting (with an AICC loop) and signed. Statuses $\Theta = \{\text{open}, \text{done}\}$.
- Event kinds: draft accepted, in $E_P$, raised when accept\_draft lands.
- Actions, each afforded only at the position it starts from, with $\tau$ and writes:

| Action | From | To | Writes |
|---|---|---|---|
| open | $\varnothing$ | (intake, no step, open) | request |
| submit | (intake, no step, open) | (drafting, ask, open) | none |
| ask\_writer | (drafting, ask, open) | (drafting, ingest, open) | none |
| write\_draft | (drafting, ingest, open) | (drafting, conform, open) | draft |
| review\_draft | (drafting, conform, open) | (drafting, confirm, open) | none |
| accept\_draft | (drafting, confirm, open) | (signed, no step, open) | none |
| return\_draft | (drafting, confirm, open) | (drafting, ask, open) | none |
| sign | (signed, no step, open) | (signed, no step, done) | signature |

- Guards: accept\_draft MUST have complete $= \top$, a named condition reading complete. return\_draft has no guard, so a case at confirm can always move. No guard rests on gap G-8.

**Metric vector.** One loss, missing sections, with input name text, the identity conditioning map, tolerance $\varepsilon = 0$, and the elementwise rule declared.

**Logging policy.** One store, the case log, with retention of one year, partitioned by case and time as the base fixes. It names draft accepted ($N_P$) and no base kinds ($N_B = \emptyset$); every landing goes to the case log by the ruling on Δ-16.

**Roles.** Roles requester, writer and signer. The mapping $\mu$ takes the synthetic groups requesters, writers and signers to the roles of the same names.

**Couplings.**
- C-K1, $\Gamma$:
  - (requester, open), (requester, submit), (requester, ask\_writer);
  - (writer, write\_draft), (writer, review\_draft);
  - (signer, accept\_draft), (signer, return\_draft), (signer, sign);
  - (signer, (drafting, confirm)), as C-K1.6 requires.
- C-K2:
  - complete is read by the accept guard;
  - $\mathrm{Sc}(\text{intake}) = \{\text{request}\}$, $\mathrm{Sc}(\text{drafting}) = \{\text{draft}\}$, $\mathrm{Sc}(\text{drafting}, \text{ingest}) = \{\text{draft}\}$, $\mathrm{Sc}(\text{signed}) = \{\text{signature}\}$;
  - all other step scopes are empty.
- C-K3: the loss's input text is bound to draft.
- C-K4: write\_draft, under the elementwise rule.
- C-K5: draft accepted, logged to the case log with the case position.

**The diagram.**
- Chance nodes: request, draft and signature; the case position, on the case plate; $\rho$, on the actor plate; $w$, $\omega$ and $\psi$.
- Deterministic nodes: complete, with an arc from draft in each slice; the condition node, with an arc from complete; $L$, with an arc from draft. The listing carries an estimate for write\_draft only.
- Write arcs go only into request (from open, whose scope is that of (intake, no step, open)), into draft (from write\_draft at ingest, where $\mathrm{Sc} = \{\text{draft}\} \cap \{\text{draft}\}$), and into signature (from sign).
- Every kind not derived has its persistence arc.
- $Z_{n+1}$ has arcs from $d_n$, $o_n$ and the case positions, for every landing and for draft accepted.

**Reach (Proposition 1).**
- $\mathrm{Reach}(\text{requester}) = \{\text{request}\}$.
- $\mathrm{Reach}(\text{writer}) = \{\text{draft}\}$, and $\mathrm{Reach}^{*}(\text{writer}) = \{\text{draft}, \text{complete}\}$.
- $\mathrm{Reach}(\text{signer}) = \{\text{signature}\}$.

**What this shows.** The signer decides whether the draft is accepted, but only by moving the case (accept\_draft or return\_draft), never by writing the draft. This is the indirect reach of section 3.

**The DAG.** It is figure 9 with these nodes. It is acyclic by Proposition 5, and the derivation graph (draft to complete) is acyclic, so Proposition 4 applies. Complete is computed by its authority and read at rank 3, and the loss only inside the estimate at rank 4.
