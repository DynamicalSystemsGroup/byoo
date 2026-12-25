# Mission 2 theory primer

| | |
|---|---|
| **Status** | DRAFT. One of three documents (with `MISSION-2.md`, the scope, and `MISSION-2-prior-art.md`, the prior-art index) approved before Mission 2 starts; approval is recorded verbatim in `work-packages/MISSION-2-decisions.md`. |
| **Supervisor (accountable)** | mzargham |
| **Sources** | Zargham and Shorish, *Generalized Dynamical Systems Part I: Foundations* (WU Vienna, 2022, doi:10.57938/e8d456ea-d975-4111-ac41-052ce73cb0cc); Zargham and Ben-Meir, *Protocols and Institutions* (doi:10.5281/zenodo.15116452); the chief engineer's directions 1 to 41 (`notes/inputs/next-mission-directions.md`) |

This is not a theory paper. It states, briefly, the theory byoo implements, and where each concept lands in the tool. The scope that builds on it is `MISSION-2.md`; the sources it draws on, and DSG's earlier attempts at the pattern, are in `MISSION-2-prior-art.md`. byoo exists to make this theory a thin, actionable tool for declaring and enacting standard operating procedures, so that coordination mechanisms and policies are delivered in situ.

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

Four further points matter for byoo.

- **Stability, not arrival.** Stability is persistence of function under disturbance; the equilibrium may be a pattern, not a fixed point. Nothing need be "done".
- **Second order.** The rules sit inside the state and change too, on a slower horizon (governance acts on the protocols).
- **Surrogates.** A property V is a measurable surrogate for a goal in the real world, not the goal itself. Holding V in its error ball serves the goal only while the surrogate tracks it; when outcomes show that it no longer does, the party with the authority rescopes V. In byoo that party is command (§4).
- **Imperfect compliance.** The guarantee holds only for actions within Uₓ; violations are bounded, not assumed away.
- **Polycentricity.** Each actor has observables and controllables; dynamics split into local action-situations f = [fₖ], with many properties Vⱼ entangled.

## 3. Where each concept lands in byoo

| Theory | byoo |
|---|---|
| X, the state space | Defined by the **domain ontology**; the facts live in systems byoo does not own, each kind with one authoritative source |
| x, seen in part | byoo's own state is an **observer**: observations with source and time, plus derived and process facts byoo is authoritative for |
| U, all possible actions | Everything the systems afford: read, write, execute |
| Uₓ, the protocol | The **process ontology**: lifecycle and AICC blocks, with admissibility by role, stage, step, observed state, affordance and, where required, the estimated ΔV (scope R-4) |
| g, the choice | Left to people and agents; byoo shows the admissible actions with guidance and asserts no control law |
| f and f\|ₓ | Landing an action through the authoritative system's affordance; a **trial** estimates f(x̂, u) before landing |
| Disturbances | Changes made outside byoo, detected at the next observation and never overwritten |
| V, the properties | The **metric vector** V : X → ℝ₊ⁿ, possibly empty: command's surrogates for its real-world goals, as drop-in oracles checked by type, in a versioned declaration command may rescope (scope R-7) |
| Rules, norms and shared strategies | **Normative guidance**: MUST and MUST NOT bound Uₓ (violations refused); SHOULD and SHOULD NOT shape g without restricting it (warnings); MAY and MAY NOT state freedoms (scope G2, R-5) |
| ΔV ≤ 0 | An **improvement rule** the process may require of the estimated change: elementwise (no Vⱼ rises) or directional (⟨w, ΔV⟩ ≤ 0 for a declared w) |
| Institution | The conditioned measures held within a small error ball around zero, declared as a tolerance, and visible in the logs; zero need not be attained or held |
| Trajectory | Logged only as far as the concrete class's fourth part, its **logging policy**, directs (scope R-8, R-9); the state stays in its authoritative systems. The logs are the evidence |
| Observables and controllables | What each role may read, and may do |
| Second-order change | Out of Mission 2's scope as a governed action; the versions each action ran under are recorded |

## 4. The three levels, the action arena, the parties and the procedure

Three levels of abstraction: **byoo**, the abstract base for a family of MCP servers that serve the SOP role within an organisation, holds the mechanism and no policy; a **concrete byoo class** is the base equipped with a domain ontology, a process ontology, a logging policy and a metric vector, and is where a procedure is written; an **instance** is a working MCP server of one class, embedded in a concrete action situation, a data product operators use to interpret that situation and coordinate in furtherance of the goals. In machine-learning terms: an abstract family, concrete families, and instances that are data products in production. One class may have any number of instances, one per situation; the theory of §1 to §3 applies to each instance's trajectory.

![The three levels of abstraction](docs/images/abstraction-levels.svg)

A procedure is enacted in an **action arena**: machine systems that actors read from, write to and call tools on, and the real world where the outcomes happen. Operators act on and observe the world directly, and report to the instance; machine reach into the world is through sensors and actuators, the points of integration, which the instance reads and drives through its MCP server under declared affordances, like any other system. Nothing reaches a log except through the instance, as its class's logging policy asserts. A byoo instance, a working MCP server, helps one or more actors adhere to the procedure there; everything else in the arena is outside byoo. Operators are the primary beneficiaries: together, through the instance's MCP server, they perform the control loop that regulates the real world, and byoo's aim is to make the right way the easy way for them. Command and the custodian are abstract, backgrounded stakeholders.

![A byoo instance in its action arena](docs/images/action-arena.svg)

| Party | Its act | In byoo |
|---|---|---|
| Command | Sets the objectives, as measures that are surrogates for its real-world goals, provides the SOPs and grants the authorities; informed by real-world outcomes, it rescopes the measures when they drift from the goals: the slower, second-order loop of §2, outside byoo | The metric vector, and the roles and admissibility of the process ontology: declarations byoo carries out |
| Custodian | Hosts and secures the systems | The runtime (a container image on cloud or local hardware), the persistence points, their affordances and the log stores: systems byoo runs on and does not administer |
| Operator | Produces outcomes in the real world | The actors of the process; byoo represents their world, shows them their next actions, and records what they did |

A written SOP maps onto a concrete byoo class one to one.

| SOP | byoo |
|---|---|
| The procedure | The process ontology |
| A run of it (a letter, a term, an evaluation) | A case, with its own position in the blocks |
| A step, a decision point | A lifecycle stage; an AICC step |
| A role and its responsibilities | A role and the actions admissible to it |
| A record | A fact in its authoritative system |
| What to log, when, where and how | The logging policy, in the concrete class; the logs live in stores outside it |
| A check | Conform, and the metric vector |
| A sign-off | Confirm, held by a role |
| A hand-off | The next admissible action passing to another role |
| A deviation | A declared deviation, with its rationale |
| The procedure as a document | Rendered from the concrete class's declarations |

## 5. What byoo adds to make the theory usable

- **Declarations, not equations.** X, Uₓ, V and the logging policy are written as data (ontologies, oracle bindings, a policy) that an organisation can read, review and change.
- **The two blocks.** Lifecycle and AICC are the recurring shapes of real procedures; both loop, and neither needs a final state.
- **Estimates, not proofs.** byoo evaluates f\|ₓ on its observed state for one proposed action at a time. It checks the protocol's guarantee per action; it does not prove stability.
- **Honest limits.** The guarantee covers mediated actions only (§2), and byoo reports what it cannot see with typed results (stale, not afforded, cannot be determined).

## 6. What byoo leaves out

- The three parties' own acts (§4); for the custodian's, DSG's governed-compute work is the reference (prior-art index), and it is out of scope.
- Asserting a control law g.
- Proofs of stability, reachability analysis and simulation: these are tools a concrete application may call, through declared affordances.
- Contingent derivatives, differential inclusions and the metric-space assumptions they need.
