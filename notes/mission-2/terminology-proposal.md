# Terminology proposal: user roles, planes, sockets, interfaces

A proposal for the chief engineer's review (27 Dec 2026), from the terms inventory against his framing of 08:41 to 09:00 in `MISSION-2-decisions.md`. Nothing is renamed until he rules. "Replaces" names the current term.

## Revision under discussion (27 Dec, 09:18): four stakeholders on the idealized and realized quadrants

The chief engineer placed the four roles on a two-by-two of idealized and realized models against low and high complexity. All four are stakeholders; in collective governance the same people and agents may hold all four, with different affordances. The arrows between the quadrants are the interfaces.

| Quadrant | Role | Its model | Gives | Receives |
|---|---|---|---|---|
| Idealized, low complexity | **command** (executive or board-level governance) | the narrative model: goals, user stories, theories of change | goals and resources, as stories of preferred futures, to the designer | refinements and expectation management from the designer (**reporting**); experiences of use from the operators |
| Idealized, high complexity | **game designer** (a control systems engineer) | the designer's models: the sockets' components, formal requirements, metrics | a game version, by manufacture or intervention, to the implemented system; refinements to command | monitoring and data from the implemented system (**tracking**) |
| Realized, high complexity | **custodian** | the implemented system, manufactured and emergent: software, hookups (sensors, actuators, oracles), infrastructure, security | affordances (views and controls) to the operators; monitoring and data to the designer | game versions; changes effected through use |
| Realized, low complexity | **operators** (players: people and agents) | each player's own model of the system. Low complexity is their experience, not the system's: the game carries the complexity in aggregate and situates each operator in flow, with the information, tools, decision scope and levers fit for their role and situation | changes through use (actions) to the implemented system; experiences of use to command | affordances (the listing) |

What it changes in this proposal:
- **ruled (27 Dec):** the four **roles** replace the four planes of the first draft (command, custodian, instrumentation, operations), with the game designer as the fourth and instrumentation as part of the custodian's implemented system. Open: "command" or "governance" for the first role;
- the three records follow the arrows: **tracking** (implemented system to designer), **reporting** (designer to command), **logging** (the custodian's own);
- "plane" is free for the operators' views and controls, or retires.

## User roles

| # | Item | Proposed term | Definition | Replaces |
|---|---|---|---|---|
| 1 | The person who builds and tunes a game | **game designer** | The data scientist or ML engineer who brings a component for each socket, wires them, and keeps the game integrated, validated and calibrated. | class author |
| 2 | Who sets the goals | **command** | Provides authority, goals and resources, and is accountable for the operators' actions, human or agentic. Reads reporting. | (kept) |
| 3 | Who runs the system | **custodian** | Provides the software, hookups, infrastructure and security. Keeps the event log. | (kept) |
| 4 | Who plays | **player** (ruled 27 Dec: of two kinds, *operators*, humans, and *agents*, machines; byoo does not prescribe the kind) | A human or an agent who plays the game through a role. A player, never part of the rules. | (kept) |

## The reference architecture

| # | Item | Proposed term | Definition | Replaces |
|---|---|---|---|---|
| 5 | The whole | **reference architecture** | byoo's fixed structure, four planes and the sockets, which every game instantiates. | board |
| 6 | An interface to those around the game | **plane** | One of four interfaces, each with what crosses it and what may never cross. | boundary |
| 7 | Command's interface | **command plane** | Mandate in, reporting out. | command's boundary |
| 8 | The custodian's interface | **custodian plane** | Code, hookups and security in; the event log out. | custodian's boundary |
| 9 | Where byoo meets the world | **instrumentation plane** | Sensors, actuators and oracles. | world's boundary |
| 10 | Where the players act | **operations plane** | Operators' requests in, their views out. | operators' boundary |
| 11 | What lies beyond | **world** | What byoo reads and acts on only through the instrumentation plane. Real or emulated, byoo cannot tell. | world; *plant* goes to the docs |

## Sockets

| # | Item | Proposed term | Definition | Replaces |
|---|---|---|---|---|
| 12 | A place the designer fills | **socket** | A place in the game with a function and an interface contract, filled with one component. | part; policy slot |
| 13 | What fills it | **component** | What drops into a socket. Its build is free, up to the contract and the socket's function. | (narrowed: no longer a base block) |
| 14 | Sockets every game fills | **required socket** | The domain ontology, the process ontology, and the condition reads that join them (#22). | (new) |
| 15 | The state | **domain ontology** | The fact types, their value types and the records the game keeps. | domain part |
| 16 | The procedure | **process ontology** | Stages, actions, transitions and guards. | process part |
| 17 | First-class but optional sockets | **primary socket** | Roles, metrics and tracking. | optional part |
| 18 | Who may act | **roles** | Which role may take which action at which stage, and how claims map to roles. | role policy |
| 19 | What counts as better | **metrics** | Named losses over the state. Together they are the game's potential. | metric vector |
| 20 | What the game records about itself | **tracking** | Which events are recorded, with which fields, to which stores. | logging policy |
| 21 | Where two sockets meet | **secondary socket** (a **coupling policy**) | A policy between two sockets, each optional except #22. | coupling |
| 22 | Roles meet process | **grants** | Which role may take which action, by stage. | C-K1 |
| 23 | Process meets domain | **condition reads** | What each guard reads and each action writes. Required. | C-K2 |
| 24 | Domain meets metrics | **metric bindings** | Which facts each loss reads. | C-K3 |
| 25 | Process meets metrics | **descent rule** | How an action must move the losses: no loss may rise (elementwise), a weighted sum may not rise (directional), or the change is only shown (inform only). | C-K4 |
| 26 | Process meets tracking | **process tracking** | Which process events are tracked. | C-K5 |
| 27 | Domain meets tracking | **domain tracking** | Which observed changes are tracked. | C-K6 |
| 28 | An unfilled socket | **empty-socket default** | What a socket does when no component fills it, for example "any verified actor may act" for roles. | null filling |

## Interfaces and contracts

| # | Item | Proposed term | Definition | Replaces |
|---|---|---|---|---|
| 29 | What a socket requires | **interface contract** | The terms a component must meet, at two levels (#30, #31). | slot contract |
| 30 | The outside standard | **standards level** | The external standard a component conforms to, such as RDF and SHACL, a statechart, a metric signature or CloudEvents. | (new) |
| 31 | The Python shape | **type level** | The `typing.Protocol` a component satisfies, checked by byoo's conformance suite. | (new) |
| 32 | What a deployment connects | **hookup** | A connection the custodian provides: a sensor, actuator, oracle, identity source or store. | fitting; bound slot |
| 33 | What byoo computes itself | **base block** | A computation byoo provides, never filled by the designer. | base component; soldered block |

## Instrumentation

| # | Item | Proposed term | Definition | Replaces |
|---|---|---|---|---|
| 34 | Reading the world | **sensor** | Reads facts from the world, each with a token for later stale checks. | (kept) |
| 35 | Acting on the world | **actuator** | Writes an action's values to the world. | (kept) |
| 36 | Asking for an answer | **oracle** | Anything a loss or an execute calls for an answer computed outside the game: a model, a simulator, a solver, or an agent. | oracle; processor |
| 37 | How an oracle is called | **oracle hooks** | When it runs, what it may read, and how its answer is interpreted. | processor hooks |

## Runtime

| # | Item | Proposed term | Definition | Replaces |
|---|---|---|---|---|
| 38 | A configured design | **game** (`Game` in code) | A component in each filled socket: one instantiation of the reference architecture. | concrete class; `ClassDecl` |
| 39 | A running game | **deployment** | A game with its hookups connected. The three tiers become abstract, concrete and deployed. | instance; bound tier |
| 40 | One item moving through the procedure | **case** | One thing moving through the stages, such as one request. Demonstration games are **examples**. | case (narrowed) |
| 41 | A type of fact | **fact type** | A typed variable in the domain ontology. | kind of fact |
| 42 | What an operator does | **action** (write, read or execute) | Write changes state; read looks up without changing it; execute starts a computation whose answer comes later at a declared cost. | (kept) |
| 43 | Information an action needs | **relevant information** | What an action declares it needs read, shown with it in the listing. | Rel_a |
| 44 | The operator's view | **listing** | The actions an operator may take now, with their relevant information. | (kept) |
| 45 | One turn of the game | **step** | One request taken through check, decide, update and track. | (kept) |
| 46 | Command's versioned instructions | **mandate** | Command's goals, resources and authorities, versioned. | (kept) |

## Three words for three records

| # | Item | Proposed term | Definition | Replaces |
|---|---|---|---|---|
| 47 | The game's own record | **tracking entry** | An entry the tracking socket writes. | log entry (logging policy) |
| 48 | The custodian's record | **event log** | The custodian's stamped, versioned record of every step. | verbose persistence; verbose mode |
| 49 | Command's view | **reporting** | Read-only rolled-up views for command. | log reads; reporting pipeline |

## Retired from the code, kept as analogy in the docs where useful

board, soldered, slot, slot kind, filling, fitting, crew station, seat, knob, instrument (of a seat), panel, interlock, flight, simulator, emulated world, mode, plant. The first mission's terms (pairing, waiver, tier as severity, ladder, trial, judge, vault, kind registry) leave with the pruning.

## For his choice

- *game* or keep *concrete class* (#38);
- *deployment* or keep *instance* (#39);
- the six coupling names (#22 to #27);
- whether condition reads (#23) count as a required socket or a required coupling.
