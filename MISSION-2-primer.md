# Mission 2 theory primer

| | |
|---|---|
| **Status** | **Approved** 25 Dec 2026, 13:44, in one approval with `MISSION-2.md`, `MISSION-2-prior-art.md`, `work-packages/MISSION-2-breakdown.md` and the scope's defaults. Informative: the scope governs. |
| **Supervisor (accountable)** | mzargham |
| **Sources** | Zargham and Shorish, *Generalized Dynamical Systems Part I: Foundations* (WU Vienna, 2022, doi:10.57938/e8d456ea-d975-4111-ac41-052ce73cb0cc); Zargham and Ben-Meir, *Protocols and Institutions* (doi:10.5281/zenodo.15116452) |

This states, briefly, the theory byoo implements and where each concept lands in the tool. byoo makes the theory a thin tool for declaring standard operating procedures and carrying them out in place.

## 1. Generalized dynamical systems

A GDS describes how a state evolves under inputs when the state is an arbitrary data structure rather than a point in ℝⁿ: a graph, a database record, a set of documents.

| Concept | Definition (Zargham and Shorish, §2) |
|---|---|
| State space X | All objects sufficient to define the system; a data structure, best treated with types |
| State x ∈ X | The current configuration |
| Trajectory | The sequence of states x₀, x₁, … |
| Input space U | Everything that can influence the trajectory: actors' choices and outside influences alike |
| Admissible input map U : X → ℘(U) | The inputs allowed in each state, Uₓ ⊆ U (Def. 2.5) |
| State update map f : X × Uₓ → X | What an admissible input does to the state (Def. 2.6) |
| Restricted update map f\|ₓ | The futures reachable from x; where invariants are declared (Def. 2.7) |
| Input map g : X → Uₓ | How an input is chosen; deliberately left unspecified (Def. 2.8) |
| State transition map h = f ∘ g | The trajectory as observed, with the choices hidden (Def. 2.9) |
| Reachable set R(x) = ∪ᵤ f(x, u) | What can happen next (Def. 4.1) |
| P-controllability | Designing so that an observable property P holds, rather than steering to a state (§4.4); P may be a vector of properties |

The point byoo takes: **the designer specifies U and f, not g.** Restricting admissible actions, not prescribing them, is enough to shape behaviour, and it leaves the choosing to people and agents.

## 2. Protocols and institutions

*Protocols and Institutions* puts that point to work on organisations. Its ontology (§4.3):

| Concept | In the paper |
|---|---|
| Organisation | The concrete action-situation: x⁺ = f(x, u) |
| Situation | The state x, which actors see only in part |
| Individual behaviour | Each actor's choice u, not determined by any outside control |
| Pattern of behaviour | Observed regularities in choices, g : X → U |
| Protocol | A state-dependent restriction Uₓ ⊂ U: rules, norms and shared strategies |
| Property | A loss V : X → ℝ₊, zero at the desired pattern |
| Institution | An enduring pattern: ΔV(x) = V(f(x, u)) − V(x) ≤ 0 for all u ∈ Uₓ |

Five further points matter for byoo.

- **Stability, not arrival.** Stability is persistence of function under disturbance; the equilibrium may be a pattern, not a fixed point. Nothing need be "done".
- **Second order.** The rules sit inside the state and change too, on a slower horizon (governance acts on the protocols).
- **Surrogates.** V measures a stand-in for a real-world goal, not the goal itself. Holding V near zero serves the goal only while the stand-in tracks it; when outcomes show it does not, whoever holds the authority rescopes V. In byoo that is command (§4).
- **Imperfect compliance.** The guarantee holds only for actions within Uₓ; violations are bounded, not assumed away.
- **Polycentricity.** Each actor has observables and controllables; dynamics split into local action-situations f = [fₖ], with many properties Vⱼ entangled.

## 3. Where each concept lands in byoo

| Theory | byoo |
|---|---|
| X, the state space | Defined by the **domain ontology**; the facts live in systems byoo does not own, each kind with one authoritative source |
| x, seen in part | byoo's own state is an **observer**: observations with source and time, plus derived and process facts byoo is authoritative for |
| U, all possible actions | Everything the systems afford: read, write, execute |
| Uₓ, the protocol | The conjunction of two separately evaluated checks: the **process ontology**'s admissibility (with its process–domain coupling) by stage, step, observed state, affordance and, where required, the estimated ΔV (scope R-4), and the **role policy**'s permissions (its role–process coupling) for the actor's roles (R-16) |
| g, the choice | Left to people and agents; byoo shows the admissible actions with guidance and asserts no control law |
| f and f\|ₓ | Landing an action through the authoritative system's affordance; a **trial** estimates f(x̂, u) before landing |
| Disturbances | Changes made outside byoo, detected at the next observation and never overwritten |
| V, the properties | The **metric vector** V : X → ℝ₊ⁿ, possibly empty: command's surrogates, as typed drop-in oracles in a versioned declaration (scope R-7) |
| Rules, norms and shared strategies | **Normative guidance**: MUST and MUST NOT bound Uₓ (violations refused); SHOULD and SHOULD NOT shape g without restricting it (warnings); MAY and MAY NOT state freedoms (scope G2, R-5) |
| ΔV ≤ 0 | An **improvement rule** the process may require of the estimated change: elementwise (no Vⱼ rises) or directional (⟨w, ΔV⟩ ≤ 0 for a declared w) |
| Institution | The metrics held within a declared tolerance around zero; zero need not be reached or held |
| Trajectory | Logged as far as the **logging policy** directs (scope R-8, R-9); the state stays in its authoritative systems |
| Observables and controllables | What each role may do (the role–process coupling); what it may read stays open for D-2 |
| Second-order change | Out of Mission 2's scope as a governed action; the versions each action ran under are recorded |

## 4. Levels, arena and parties

The theory applies to each **deployed instance** of a **concrete class** (scope, "Intent"): each has its own trajectory.

![The three levels of abstraction](docs/images/abstraction-levels.svg)

No part refers to another; coupling policies join the parts that must meet, so each part can change on its own.

![A concrete class's dependency structure](docs/images/dependency-structure.svg)

Every logged event passes through the instance; operators act on the world directly and report to it.

![A byoo instance in its action arena](docs/images/action-arena.svg)

| Party | Its act | In byoo |
|---|---|---|
| Command | Sets goals as metrics, provides SOPs, grants authorities; rescopes the metrics from outcomes (the second-order loop of §2) | The metric vector, the role policy, and the process ontology's admissibility, as declarations |
| Custodian | Provides and secures the systems | The runtime, the stores and their affordances: systems byoo runs on and does not administer |
| Operator | Produces real-world outcomes | The process's actors: byoo shows them the admissible actions, with guidance and each action's estimated effect on the losses; they choose, and byoo logs what its policy names |

A written SOP maps onto a concrete class:

| SOP | byoo |
|---|---|
| The procedure | The process ontology |
| A run of it (a letter, a term, an evaluation) | A case, with its own position in the blocks |
| A step, a decision point | A lifecycle stage; an AICC step |
| A role and its responsibilities | A role in the role policy; the actions it may take, in the role–process coupling |
| A record | A fact in its authoritative system |
| What to log, when, where and how | The logging policy: triggers and payloads drawn from the process's and domain's events, through its couplings |
| A check | Conform, and the metric vector |
| A sign-off | Confirm, held by a role |
| A hand-off | The next admissible action passing to another role |
| A deviation | A declared deviation, with its rationale |
| The procedure as a document | Rendered from the class's declarations |

## 5. What byoo adds to make the theory usable

- **Declarations, not equations.** X, Uₓ, V, the logging policy, the role policy and the coupling policies are written as data (ontologies, oracle bindings, a policy) that an organisation can read, review and change.
- **The two blocks.** Lifecycle and AICC are the recurring shapes of real procedures; both loop, and neither needs a final state.
- **Estimates, not proofs.** byoo evaluates f\|ₓ on its observed state for one proposed action at a time. It checks the protocol's guarantee per action; it does not prove stability.
- **Honest limits.** The guarantee covers mediated actions only (§2), and byoo reports what it cannot see with typed results (stale, not afforded, cannot be determined).

## 6. What byoo leaves out

- The three parties' own acts (§4). For the custodian's, see governed compute in the prior-art index.
- Asserting a control law g.
- Proofs of stability, reachability analysis and simulation: tools an instance may call.
- Contingent derivatives, differential inclusions and the metric-space assumptions they need.
