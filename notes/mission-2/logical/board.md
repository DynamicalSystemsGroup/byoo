# The board: each block soldered, a component or a slot

| | |
|---|---|
| **Status** | WP14d, deliverable D-1 (`work-packages/WP14d-scope-of-work.md`). Accepted by the chief engineer through A-14 on 27 Dec 2026 at 16:27 (`work-packages/WP14d-decisions.md`) |
| **What it is** | The twenty blocks of the functional resolution (`notes/mission-2/functional/spec.md` 4.2; `spec/functional/byoo.py`, `BLOCKS`), each classified once: soldered by the base, a base component driven by declarations, or a slot of a named kind |
| **Source** | The spec's 4.2 table, its tiers, 6.5, and the scope's G1, R-1, R-4 and FA-1's additions list. No block, wire, type or tier is added |
| **Machine-checkable** | The table in the last section, whose block names and tiers a later unit's test compares with `byoo.BLOCKS` |

## 1. The rule

A game wires nothing. The board is pre-soldered: every block is either filled by the base, or is a slot that a user fills, as a part drops into a socket (G1; 6.5). Three classifications, one per block.

- **Soldered.** The base fills the block alone. Its tier is abstract (spec 4.2: "abstract when the base alone fills it").
- **Base component.** The block is the base's fixed computation, driven by a game's declarations. Each declaration is in a form the base fixes: a table, a binding of names, a list of kinds, a choice among the spec's forms, a threshold or a weight. The game declares data; the base computes. Its tier is concrete.
- **Slot.** The block is filled from outside the base, of one of these kinds:
  - **function**: a concrete block whose declaration carries a computation the base cannot fix, because the spec gives no form for it and it ranges over a form the game chooses. The user declares the function: a named condition, a metric's conditioning map, a position map.
  - **sensor**: observation (it reads the world).
  - **actuator**: actuate (it actuates).
  - **oracle**: any machine outside the game that answers a question (oracle calls). The custodian hosts it.
  - **custodian**: the custodian's fittings, identity and the storage adapters.

The test for a component against a function slot, derived from the spec and used throughout: **a concrete block is a base component when the spec gives the declaration a base form, and a function slot when the declared object is a map whose body the game writes.** The spec gives a base form for grants (a set of triples, 2.5), the claim map (a mapping, 2.5), the names and parameter names of actions (a set, 1.4), the bindings $\beta_i$ (names to variables, 2.3), the rule forms (three, with weights $\nu$, 2.3), the event kinds (each with what raises it and its payload, 2.4) and the log (named kinds and stores, 2.4). It gives no base form for a named condition $\varphi$ (a map $\hat X \times C \to \mathbb B_?$, 1.4; only its kinds $K_\varphi$ are declared), for $\mathrm{cond}_i$ (a map from a raw output in "the domain of $\mathrm{cond}_i$: its form is the game's" to $\mathbb R_{\ge 0}$, 2.3; the docstring of `Measures` in `spec/functional/byoo.py`), or for $\tau_a$ (a map $\Sigma_\varnothing \times P_a \to \Sigma$ over the action's parameters, 1.4). Those three are the function slots. ("Function slot" here means a slot of kind function, declared maps the game writes; it is distinct from the functional glossary's policy, the roles slot and the ledger slot.) Section 4 states it again with the evidence, and section 6 flags what the spec leaves open about it.

The null filling is each block's behaviour with its part null (spec 2.1, 2.2, 4.2, 4.8). It is part of the board, since a slot left empty must still output a constant.

The boundary column uses the names players, world and custodian, or "none" for a block inside the engine, and is the board's reading of where a slot sits; `boundaries.md` states the contracts.

## 2. The blocks

Ports are in the spec's 4.2, whose types are the data standard here; the logical level's own data standard of their fields is another record's. Types are written as in `byoo.py`.

### 2.1 Soldered (abstract)

| Block | GDS role | Computation | Null filling |
|---|---|---|---|
| decide | Policy | The base's. Allows only if every check that ran allows, else the typed refusals in the fixed order, each stage not run named as not evaluated with its reason; carries the update's inputs on a permissible decision (4.7). Takes `move`, `intake`, `identity`, `role`, `state`, `rule` (Verdict) and `metrics`; returns `decision: Decision` | Never null |
| reply | ControlAction | The base's. Returns the decision with the move result as the `result: Result`. FA-1 widens Result and adds W-54 (`metric evaluation.processed`) and CL-5 (the listing) to reply: it returns an execute's result or a listing only on a permissible decision, filtered to that decision's move (I-3) | Never null; its closed-loop port `listing`, null in section 4's resolution, is FR-48's third case (I-5) |

### 2.2 Base components (concrete, driven by declarations)

| Block | GDS role | Declarations that drive it (part; coupling) | Its computation in one sentence |
|---|---|---|---|
| intake | Policy | process: $A$, $P_a$, the entry actions $S_0$, the relaxation places $\mathrm{Pl}$. The held case ids $C$ are the deployment's, read from `held`. No coupling | Checks the draft's action name, parameter names, place and case against those declarations and the held ids, and returns the `move: Move` (an ordinary one, a relaxation, or the measurement $a_y$ when the metric part is not null) with its `verdict: Verdict`, a conformance finding ending the action (4.7) |
| role assignment | Policy | role: $R$ and the claim map $\mu$. No coupling | Returns $\rho(\alpha) = \bigcup_\gamma \mu(\gamma)$, the union over the actor's claims, as `roles: RoleSet` (2.5) |
| role check | Policy | role and process, through C-K1: the grants $\Gamma$, each $(r, \iota(u), s)$ with a stage or $\ast$ | Allows when a role the actor holds has a grant of the move's name at the case's stage (the measurement's at $\varnothing$), else refuses as not permissible to the role (2.5) |
| measure inputs | Policy | metric: the input names $\mathrm{In}_i$ and their bindings $\beta_i$; domain, through C-K3 (the variables read); process, through C-K4's binding (positions, W-25); for the as-if belief $\tilde x$, the declared write values and $\tau_a$ (2.3) | Forms, for the move's case and the held cases, each measure's input values from the observation and the positions, on the belief and on the as-if belief $\tilde x(\hat x, u)$, and returns them with their tokens as `questions: MeasureInputs` |
| rule check | Policy | process and metric, through C-K4's rule: $\mathrm{rule}(a)$ per action in one of three forms (elementwise, directional with weights $\nu$, inform only) | Holds when $\Delta_i \le 0$ for every $i$ (elementwise), $\nu^{\top}\Delta \le 0$ (directional), or always with the estimate shown (inform only), for an action in $\operatorname{dom}(\mathrm{rule})$, else allows; refuses as the rule broken, or on the estimate's refusal (2.3; C-B5.10) |
| raise events | ControlAction | process: $E_P$, domain: $E_D$, each kind with what raises it and its payload; the variables whose actuated write raises each $E_D$ kind. The base's $E_B$ is its own. No coupling | Raises the base's events always, the process's from an actuation (a stage entry, or a named action actuated), the domain's from the declared actuated writes and from observation's reports (W-53), each carrying the actor and roles, as `events: Events` (2.4) |
| ledger rules | ControlAction | ledger: the stores $\mathcal S$, the named kinds $N_B$ and the log map $\mathrm{Log}$; process, through C-K5 ($N_P$, the positions); domain, through C-K6 ($N_D$, the `observation_variables`) | Triggers on $\mathrm{kind}(e) \in N_P \cup N_D \cup N_B$ and returns for each triggered event its payload and stores from the event, and from $\sigma$ and $\hat\xi$ only where C-K5 or C-K6 names the kind, as `payloads: Payloads` (2.4) |

**Null fillings of the components.**

| Block | With its part null |
|---|---|
| intake | Never null (a game declares the process) |
| role assignment | Every verified actor holds $\{\mathrm{none}\}$ (constant) |
| role check | The constant allowed verdict for every verified actor, so $U_R = \mathcal U$, even for an actor whose claims map to no role (DEP-4); also when C-K1 is null |
| measure inputs | No question ($m = 0$) |
| rule check | The constant allowed verdict ($\mathrm{rule}$ defined nowhere) |
| raise events | Never null; the base's events are raised whatever the game declares |
| ledger rules | Dropped with the ledger slot; no rule and no store, so $T(e) = \bot$ |

### 2.3 Function slots (concrete, the game's computation)

| Block | GDS role | Function kind: what the game declares | The base's fixed part | Takes and returns | Boundary | Null filling |
|---|---|---|---|---|---|---|
| state check | Policy | The process's $\mathrm{Aff}_P$, $\mathrm{guard}$, $\mathrm{Pl}$ and $\mathrm{cov}$ (tables), C-K2's $K_\varphi$, $\mathrm{Sc}$ and $\mathrm{Wr}$, and the **named conditions $\varphi$** (the game's maps), with C-K4's conditions on $y$ and the acceptable ranges they compare with | The order and the form of the check (affordance, write scope, MUST, MUST NOT, SHOULD, a relaxation's covered guards; a condition that cannot be determined refuses as such; 1.5) | Takes `move: Move`, `positions: Positions`, `observation: Observation`, `last: Measured`, `afforded: Affordance`; returns `verdict: Verdict` | none (inside the engine); their declarations arrive as command's versioned mandate through the custodian's medium (`boundaries.md` 4, 5) | Never null |
| metric evaluation | Policy | The metric's **conditioning maps $\mathrm{cond}_i$** (the game's maps over the game's raw form) and the acceptable ranges $\varepsilon_i$; under FA-1, the pattern's *interpret* hook, which turns a result into a ruling in its context | Reporting each metric against $\varepsilon_i$, the malformed and cannot-be-determined refusals, `metrics` only for $a_y$ and `estimate` only for $a \in \operatorname{dom}(\mathrm{rule})$ (2.3; 4.2); FA-1: `estimate` for any considered action, and `processed` on W-54 and W-55 | Takes `raw: Measures`; returns `estimate: Estimate`, `metrics: MetricVector`, and FA-1's `processed: Processed` | none (inside the engine); their declarations arrive as command's versioned mandate through the custodian's medium (`boundaries.md` 4, 5) | None on both (and none on `processed`: flagged) |
| advance | Mechanism | The process's **position maps $\tau_a$**, from a position and the action's parameters to a position | Applying $\tau_a$ at an actuation, incrementing $n$ once per resolution, and the position staying under a refusal, a declared outcome or a stale decision (1.4; 4.9) | Takes `decision: Decision`, `move_result: MoveResult`, `held: Held`; returns `held: Held` | none (inside the engine); their declarations arrive as command's versioned mandate through the custodian's medium (`boundaries.md` 4, 5) | Never null |

A function slot, by the test of section 1, is not filled with a wire: the user declares the named function, and the board runs it in the base's fixed part. The tables beside it in each row are declared in base forms and are driven like the components'.

### 2.4 Slots of the bound kinds

Each bound block is filled by a deployment's systems of record or settings, not by a declaration. The board gives the slot's contract: what it takes, what it returns, and what the deployment supplies.

| Block | GDS role | Kind | Takes | Returns | Boundary | The game or the deployment supplies | Null filling |
|---|---|---|---|---|---|---|---|
| request | BoundaryAction | unassigned (flagged F-1) | none | `credential: Credential`; `draft: Draft` | players | The agent, once per action: the credential and the draft; in a run of an example or a test, a scripted stand-in for the crew | Never null |
| disturbance input | BoundaryAction | unassigned (flagged F-1) | none | `disturbance: Disturbance` | world | The world's outside change $w$ and the dispositions $\omega$ of the answering systems of record; in a run of an example or a test, the emulated world (test support, not a part of byoo) | Never null |
| identify | Policy | custodian (identity) | `credential: Credential`; `after: Verdict` | `actor: Actor`; `verdict: Verdict` | custodian | The deployment's authority: verifies the credential and returns the actor with its claims | Never null: verification applies whatever the roles slot |
| observation | Policy | sensor | `move: Move`; `after: Verdict`; `held: Held`; `world: World` | `positions: Positions`; `observation: Observation`; `last: Measured`; `afforded: Affordance`; `reports: Reports` | world | The deployment's adapters, reading the variables the declarations name ($K_\varphi$, $\beta_i$, $\mathrm{Log}$; under FA-1 also $\mathrm{Rel}_a$), the affordance $\mathrm{Aff}_S$ and the outside changes they see; the game's declarations reach the adapters through the interface the logical level fixes (7.3) | Never null; with no coupling naming a variable it observes none |
| oracle calls | Policy | oracle | `questions: MeasureInputs` | `raw: Measures` | custodian (it hosts the oracle) | The deployment's oracles, which compute the measures $\ell_i$, any oracle; under FA-1 the pattern's *process* hook, run for an execute | The empty family |
| actuate | Mechanism | actuator | `decision: Decision`; `disturbance: Disturbance`; `held: Held`; `world: World` | `move_result: MoveResult`; `world: World` | world | The deployment's systems of record: the actuated write's change $\delta_{a,p}$ and the result $\mathrm{ans}$, under the base's stale test; an execute or a read actuates but writes nothing (I-2) | Never null |
| verbose persistence | ControlAction | custodian (storage adapter) | `events: Events` | `entries: Entries` | custodian | The deployment's persisting hookup and store $\mathcal S_\chi$ | Dropped while no persisting hookup is bound |
| ledger pipeline | ControlAction | custodian (storage adapter) | `payloads: Payloads` | `entries: Entries` | custodian | The deployment's stores $\mathcal S$, bound to backends, under the base's envelope $\mathrm{Env}$ and hash $H$ | Dropped with the ledger slot |

## 3. FA-1 on the board

FA-1 adds no block (its additions list: wires W-54 and W-55 from `metric evaluation.processed` to `reply.processed` and `raise events.processed`, W-25 and W-26 present for an execute even where C-K3 and C-K4 are null, CL-5 from `listing evaluation.listing` to `reply.listing`; the type Processed and the listing; the widened MeasureInputs, Measures and Result; declarations $\mathrm{Rel}_a$, each action's kind and each execute's hooks). On the board:

- An **oracle** is the oracle calls' kind: any machine outside the game, whether the expected-metric impact, a forecast or another. It is hosted by the custodian.
- The **oracle pattern** is named by its hooks, and the board places them on the blocks the spec already has: *when* (stage, affordance, grants and guards) is the state check and the role check; *scope* is measure inputs, which attaches the scoped context (the board, not the user's oracle, as the scope's default has it); *process* is oracle calls, the oracle slot; *interpret* is metric evaluation, a function slot.
- The hooks are declarations on no new block. Where they are declared is flagged (F-5).
- The listing evaluation of the players' loop is not one of the twenty blocks of section 4's resolution. Spec 1.1 tiers it bound, supplied by the deployment, and I-5 has `spec/logical/` run it. This record does not classify it (F-4).

## 4. Consistency with the tier

The rule: an abstract block is soldered by the base; a concrete block is a base component driven by the game's declarations, or a function slot where a declared computation cannot be a base form (section 1); a bound block is a slot filled by a deployment's systems of record or settings, of the sensor, actuator, oracle or custodian kind. Two bound blocks have the provisional kind `unassigned` (F-1).

| Block | Tier | Classification | Kind | Rule that justifies it |
|---|---|---|---|---|
| request | bound | slot | unassigned | Filled by the agent; the spec names no kind for it (F-1) |
| disturbance input | bound | slot | unassigned | Filled by the world and the systems of record; the spec names no kind for it (F-1) |
| intake | concrete | base component | none | Declarations $A$, $P_a$ are sets of names; the check is fixed |
| identify | bound | slot | custodian | Identity is the custodian's fitting (G1) |
| role assignment | concrete | base component | none | $\mu$ is a mapping from claims to a subset of $R$ (2.5) |
| observation | bound | slot | sensor | It reads the world (G1) |
| role check | concrete | base component | none | $\Gamma$ is a set of triples (2.5) |
| state check | concrete | slot | function | The named conditions $\varphi$ are the game's maps with no base form (1.4) |
| measure inputs | concrete | base component | none | $\beta_i$ bind names to variables; the as-if belief applies declared values and $\tau_a$ (2.3) |
| oracle calls | bound | slot | oracle | Any oracle; the custodian hosts it (G1; FA-1) |
| metric evaluation | concrete | slot | function | $\mathrm{cond}_i$ is a game's map over a game-formed raw output (2.3; `Measures` in `spec/functional/byoo.py`) |
| rule check | concrete | base component | none | The rule has three base forms and weights $\nu$ (2.3) |
| decide | abstract | soldered | none | The base alone fills it |
| actuate | bound | slot | actuator | It actuates (G1) |
| advance | concrete | slot | function | $\tau_a$ is the game's map over the action's parameters (1.4) |
| raise events | concrete | base component | none | $E_P$ and $E_D$ are kinds with their triggers and payloads (2.4) |
| verbose persistence | bound | slot | custodian | A storage adapter (G1) |
| ledger rules | concrete | base component | none | $N_B$, $N_P$, $N_D$ and $\mathrm{Log}$ name kinds, fields and stores (2.4) |
| ledger pipeline | bound | slot | custodian | Storage adapters (G1) |
| reply | abstract | soldered | none | The base alone fills it |

By tier, two are abstract (both soldered), ten concrete (seven base components and three function slots) and eight bound (eight slots: one sensor, one actuator, one oracle, three custodian, two unassigned). Soldered blocks and components together are nine of the twenty, and eleven are slots (three function, eight bound): every block but the slots is the base's, as 6.5 and G1 have it.

**The concrete blocks with a game-supplied computation that is not a base form.** Three: the state check (the named conditions $\varphi$), metric evaluation (the conditioning maps $\mathrm{cond}_i$) and advance (the position maps $\tau_a$). In each the spec declares only that the map exists, with its signature, and gives no form for its body. The other seven concrete blocks declare tables, bindings, kinds, choices of form and weights, which the base evaluates, so they are components. The metric evaluation's $\mathrm{cond}_i$ is a declaration in the sense of the part's declarations (2.1: "a conditioning map $\mathrm{cond}_i$"), but a map with no base form, so it is a function slot. The same slot carries FA-1's *interpret* hook, which is also a function the game writes.

## 5. What a user fills

In the order of the user's workflow: declare the five parts, then fill the three bound kinds. Each is natural to declare and only the domain and the process are required (CON-22, CON-23).

1. **Domain** (declarations, a part): $K$, $X_k$, $\mathrm{DW}$, $K^{\mathrm{der}}$, $\mathrm{in}$, $E_D$; optionally $K^{\mathrm{ext}}$, $\Upsilon_D$. Drives raise events and observation's reads.
2. **Process** (declarations, a part): $S$, $S_0$, $Q$, $\Theta$, $A$, $P_a$, $\mathrm{Aff}_P$, $\mathrm{guard}$, $\mathrm{Pl}$, $\mathrm{cov}$, $E_P$; and the two game-written maps, the **named conditions $\varphi$** (state check) and the **position maps $\tau_a$** (advance). FA-1 adds each action's $\mathrm{Rel}_a$, its kind (write, read or execute) and each execute's hooks (F-5). Drives intake, state check, advance, raise events.
3. **Roles** (a part, optional): $R$ and $\mu$; with C-K1, the grants $\Gamma$. Drives role assignment and role check.
4. **Metrics** (a part, optional): $m$, $\mathrm{In}_i$, $\beta_i$, the **conditioning maps $\mathrm{cond}_i$**, $\varepsilon$, the version; with C-K4, $\mathrm{rule}$ and $\nu$, and the conditions on $y$. Drives measure inputs, metric evaluation and rule check.
5. **Ledger** (a part, optional; the declarations' field `ledger`): $\mathcal S$, $N_B$, $\mathrm{Log}$; with C-K5 and C-K6, $N_P$ and $N_D$. Drives ledger rules.
6. **The couplings** C-K1 to C-K6, each declared only where its two parts are present: the declarations that read across parts (grants, $K_\varphi$, $\mathrm{Sc}$, $\mathrm{Wr}$, $\beta_i$ bindings, conditions on $y$, the ledger fields).
7. **Sensors** (observation): adapters that read the variables the declarations name and report outside change; a clock read is a sensor (19:29).
8. **Actuators** (actuate): the systems of record that apply the writes, answer, and decline.
9. **Oracles** (oracle calls): any oracle, hosted by the custodian, one per measure and any others an execute calls.
10. **The custodian's fittings**: the authority (identify), the stores and the persisting hookup (verbose persistence, ledger pipeline), and the clock sensor (19:31), which is a fitting and no block.

What a game declares, in the board's sense, is items 1 to 5's declarations and the three game-written maps among them. A deployment fills 7 to 10 and, with the agent and the world, request and disturbance input (F-1).

## 6. Flagged

Left undetermined by the spec, as this classification needs it. None is decided silently; each has a default the board uses, listed here, and none adds a block.

- **F-1. Request and disturbance input have no kind (resolved provisionally: kind `unassigned`).** The scope's G1 names four slot kinds and the custodian's fittings. Request (the agent's credential and draft, players) and disturbance input (the world's outside change and the dispositions of the systems of record) are bound blocks filled from outside the base, but the agent and the world are not sensors, actuators, oracles or custodian fittings. The board classifies both as slots of the provisional kind `unassigned`, so that the table has exactly one classification per block, and leaves the naming to the architect; they sit on the players and world boundaries as ports, not as slots of those parts (PM ruling, 27 Dec 00:10, item 3).
- **F-2. The test for a function slot is the board's derivation, not the spec's (open).** The spec states tiers (4.2) and that every block but the slots is a component (6.5), but gives no criterion for when a declaration is a base form. The board derived it (section 1): the spec gives a base form for grants, $\mu$, names, $\beta_i$, rule forms, event kinds and $\mathrm{Log}$, and none for $\varphi$, $\mathrm{cond}_i$ and $\tau_a$. If the logical level gives a condition language, a conditioning form or a position table, the state check, metric evaluation or advance become components with no change to the tier.
- **F-3. The payload and log declarations' form (open).** The spec says each event kind is declared "with what raises it and its payload" (2.4) and gives $\mathrm{Log}$ as a map from the event, positions and observation to a payload, whose output form "is the game's" (the docstring of `Payloads` in `spec/functional/byoo.py`; 7.3 leaves the data standard to the logical level). The board classifies raise events and ledger rules as components, reading the payload as a selection of what the event, $\sigma$ and $\hat\xi$ carry. If a payload may be computed by a game function, both are function slots.
- **F-4. Listing evaluation (open).** Not one of the twenty blocks, so not classified here. Spec 1.1 tiers it bound, supplied by the deployment; I-5 has `spec/logical/` run it; its kind is not given (it reads held state).
- **F-5. The home of FA-1's declarations (resolved: the rules, 26 Dec 21:35 (7)).** $\mathrm{Rel}_a$, each action's kind and each execute's hooks are declared with no block. The board puts them with the process (items of the action), by the scope's *(default)*, but the part is not stated.
- **F-6. Null filling of `processed` (resolved: the hooks fill the metric blocks, `resolution.minimal(execute=True)`).** FA-1 adds `metric evaluation.processed` and keeps W-25 and W-26 for an execute where C-K3 and C-K4 are null, but states no null filling for the new port when the metric part is null and an execute is declared (FR-48's third case covers only the closed-loop port).
- **F-7. Boundary of the function slots (resolved).** The three function slots have boundary "none (inside the engine)"; their declarations arrive as command's versioned mandate through the custodian's medium (`boundaries.md` 4, 5).
- **F-8. Oracle calls on the custodian boundary (open).** G1 has the custodian host the oracles, while the systems of record an oracle reads are the world's; the board names custodian as the boundary of the slot.

## 7. The table for the test

One entry per block, in the order of `byoo.BLOCKS`. `classification` is one of `soldered`, `component`, `slot`; `kind` is `none` for soldered blocks and components, else `function`, `sensor`, `actuator`, `oracle`, `custodian` or `unassigned`.

```yaml
- block: request
  tier: bound
  classification: slot
  kind: unassigned
- block: disturbance input
  tier: bound
  classification: slot
  kind: unassigned
- block: intake
  tier: concrete
  classification: component
  kind: none
- block: identify
  tier: bound
  classification: slot
  kind: custodian
- block: role assignment
  tier: concrete
  classification: component
  kind: none
- block: observation
  tier: bound
  classification: slot
  kind: sensor
- block: role check
  tier: concrete
  classification: component
  kind: none
- block: state check
  tier: concrete
  classification: slot
  kind: function
- block: measure inputs
  tier: concrete
  classification: component
  kind: none
- block: oracle calls
  tier: bound
  classification: slot
  kind: oracle
- block: metric evaluation
  tier: concrete
  classification: slot
  kind: function
- block: rule check
  tier: concrete
  classification: component
  kind: none
- block: decide
  tier: abstract
  classification: soldered
  kind: none
- block: actuate
  tier: bound
  classification: slot
  kind: actuator
- block: advance
  tier: concrete
  classification: slot
  kind: function
- block: raise events
  tier: concrete
  classification: component
  kind: none
- block: verbose persistence
  tier: bound
  classification: slot
  kind: custodian
- block: ledger rules
  tier: concrete
  classification: component
  kind: none
- block: ledger pipeline
  tier: bound
  classification: slot
  kind: custodian
- block: reply
  tier: abstract
  classification: soldered
  kind: none
```
