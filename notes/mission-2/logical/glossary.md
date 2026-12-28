# The logical glossary

Generated from `glossary.yaml` by `spec/logical/glossary.py`; do not edit by hand (WP14d, D-7, R-13).
The terms the logical level adds to the functional glossary, whose terms and symbols they use in its senses and
clash with none. A term that contains, or is contained in, a functional term says in *Overlaps* whether it
specialises that term or is distinct from it.

50 terms.

## FA-1: read, write and execute

| Term | Symbol | Meaning | Also known as | Overlaps | Sources |
|---|---|---|---|---|---|
| relevant information | $\mathrm{Rel}$ | The variables, among K, σ and y, relevant to taking action a, declared beside its writes. By default its guards' reads (with y where a condition reads it), its writes and the positions, and y for the measurement; a declared value replaces the default whole. | Rel_a |  | FA-1.md 1.1, 18:16 |
| action kind |  | What an action is expected to do: write, read or execute. Each is a tool call, afforded by stage, granted by role and checked like any other; the kinds set expectations. | kind of an action | specialises action | FA-1.md 1.2, 19:39 |
| write action |  | An action that changes the state: today's actions, which land and write within their scope. |  | specialises action | FA-1.md 1.2 |
| read action |  | A lookup of what is held: starts nothing, returns at once, writes nothing. The listing is its query form, and its rows carry the values of the relevant information. | read | specialises action | FA-1.md 1.2, 18:17, 19:39 |
| unevaluated |  | A listing row's list of the checks its verdict did not evaluate: the rule check for a write whose values come from its parameters and which declares a rule, empty otherwise. Unrelated to the `not_evaluated` board option, a refusal's label for a stage not run after an earlier refusal. |  |  | boundaries.md 7, FA-1.md 1.2 |
| execute action |  | An action that kicks off a processor's run; its result comes at once or later, at a latency the class declares, and it writes nothing to the domain. | execute | specialises action | FA-1.md 1.2, 18:20, 19:39 |
| considering |  | An execute over one candidate action or several, returning each one's result to inform the choice; the exercise of an affordance, writing nothing and moving no case. | consider |  | FA-1.md 1.2, 18:38 |
| processor |  | The bound code a processor pattern runs, hosted by the custodian: any oracle, such as a query, a data pipeline, a statistical analysis or a trade study. The user fills it. | oracle (in the logical sense) |  | FA-1.md 1.3, 18:25, 18:31 |
| processor pattern |  | A processor named by its hooks, with generic types; the loss metric is one filling of it, which an execute need not use. |  |  | FA-1.md 1.3, 18:25 |
| hook |  | One of the four declarations that name a processor pattern: when (stage, affordance, grants and guards), scope (what the processor is given, from the domain and the process state), process (the run) and interpret (the processed result, in its context). | when, scope, process, interpret; hooks |  | FA-1.md 1.3, 18:25 |
| scoped context |  | What the board attaches to a processor's input from the domain and the process state; the user's processor does not attach it. |  |  | FA-1.md 1.3 |
| processed result |  | The value of the type Processed: an interpreted result, a ruling, or none. It reaches reply on W-54 and raise events on W-55, and no decision, landing or update. | Processed | distinct result | FA-1.md 4 |
| ruling |  | A form a processed result may take: a judgement of a candidate action, not a measurement. |  |  | FA-1.md 5 |
| job |  | The run a long-running processor holds, answered by a later execute that asks that processor; byoo stores no job result. |  |  | FA-1.md 1.2, 18:35 |
| latency |  | How soon an execute's result comes, declared with its hooks (`Hooks.latency`): immediate, or later for a long-running processor, which holds its job so that a later execute asks it. It is no cost and no loss; it was first called an execute's cost. |  |  | FA-1.md 7, 18:20, 18:35, 23:30 |
| scoped item |  | One thing a processor is asked, in the scoped context: a candidate action, or the call's own parameters, with its oracle inputs now and as if the candidate had landed, or the refusal that met it. | scoped items |  | FA-1.md 7 |
| finding |  | One item's result in a processed result: its candidate (none for another execute), its case, the value and the ruling or the refusal the item met. |  |  | FA-1.md 7, boundaries.md 7 |
| candidate |  | An action proposed to the considering execute, for which it returns a result: one act or several, the execute's parameter, in no new type. |  | distinct lyapunov candidate | FA-1.md 7, 18:38 |
| process hook |  | The instance's binding of an execute's process (one of the four hooks): the hosted processor run on the scoped items, giving one plain output per item. It does not attach the scoped context; the board does. |  |  | FA-1.md 7, 18:25 |
| expected-loss impact |  | The prediction and the predicted change of a considered action: the first execute example, in the sense of the functional glossary's prediction and predicted change in loss. |  | distinct loss | FA-1.md 1.3, 18:26 |
| widened type |  | A functional data type that FA-1 widens to the processor pattern's generic types, by subtype and on the ports that carried it (the oracle inputs, the raw output, the result); its tier is kept. |  | specialises data type | FA-1.md 4 |
| execute-declared step |  | A step of a class that declares an execute: it has W-54 and W-55, and W-25 and W-26 even where the process-metric and domain-metric couplings are null; the loss blocks are filled by the hooks and not null-filled. |  | specialises step | FA-1.md 3.1 |
| loop-fed input |  | An input port fed only from the closed loop, by CL-5 into reply's listing, and null-filled in section 4's step alone; FR-48's third case. It is not an error where the loop is absent. | LoopBinding |  | FA-1.md 3.2, FR-48 |

## The board

| Term | Symbol | Meaning | Also known as | Overlaps | Sources |
|---|---|---|---|---|---|
| soldered |  | A block the base alone fills; its tier is abstract. |  |  | board.md 1, 18:08 |
| pre-soldered board |  | The twenty blocks of the step as the base wires them, so that a class wires nothing and a user fills only the slots. | the board; pre-soldered |  | board.md 1, 18:08, 18:14 |
| base component |  | A block that is the base's fixed computation driven by a class's declarations in forms the base fixes (a table, a binding of names, a list of kinds, a choice among the spec's forms, a threshold or a weight); its tier is concrete. |  | distinct component | board.md 1 |
| slot |  | A block filled from outside the base, of one slot kind, where a user drops a policy or binds a fitting: the pre-soldered board's socket. Not a computation slot or a data-flow slot of the functional glossary, which are the places a block or a wire holds. | socket | distinct computation slot; distinct data-flow slot | board.md 1, 18:08 |
| slot kind |  | One of policy, sensor, actuator, processor, custodian (and unassigned, for request and disturbance input, which the specification gives no kind). | slot kinds | specialises slot | board.md 1, 18:14, 18:25 |
| policy slot |  | A slot of kind policy: a concrete block whose declaration carries a map the class writes (a named condition, a conditioning map, a position map). Distinct from the functional glossary's policy (the base's checks, g), role policy and logging policy. |  | distinct policy; specialises slot | board.md 1, FA-1.md 5 |
| sensor |  | A slot of kind sensor: observe's adapters, which read the variables the declarations name and report outside change. A clock read is a sensor. |  |  | board.md 2.4, boundaries.md 5, 18:14, 19:29 |
| actuator |  | A slot of kind actuator: land's systems, which apply the permitted writes and answer. |  |  | board.md 2.4, 18:14 |
| declaration |  | What a class supplies, as data in a form the base fixes, or as the content of a policy slot; the base computes every component from declarations alone. |  |  | board.md 1, FA-1.md 4 |
| slot content |  | The function a class writes for a policy slot: a named condition, a conditioning map or a position map. It is passed to a declaration, never run as a block body. |  | specialises slot | board.md 2.3 |

## The boundaries

| Term | Symbol | Meaning | Also known as | Overlaps | Sources |
|---|---|---|---|---|---|
| boundary |  | One of the four interfaces of the engine: operators, world, command, custodian. Each is a contract of what crosses each way (type, version, owner) and what may never cross; a block, port or store belongs to at most one. |  |  | boundaries.md 1, 17:27, 17:36 |
| fitting |  | A bound adapter of the engine to an outside, bound to a slot without changing the class: identity, storage, hosted processors, and the clock sensor are the custodian's; the sensors and actuators are the world's. | binding of a slot |  | boundaries.md 5, 18:14, 19:31 |
| never-crosses statement |  | A statement of what may not cross a boundary, written as a structural fact (a wire that does not exist, a type a port does not take) so that a test can read it from the step and the declarations. |  |  | boundaries.md 1 |

## The crew stations

| Term | Symbol | Meaning | Also known as | Overlaps | Sources |
|---|---|---|---|---|---|
| seat |  | A role as the role policy declares it, seen at a stage, with its knobs, instruments and procedures: what an operator behind it is given to work with, never what it decides. | station | specialises role | crew-stations.md 1, 18:13 |
| knob | $\mathrm{Kn}$ | An action a role may take at a stage, by name: the grant slice Kn(r, s) of the expanded permission assignment; reads and executes are knobs too. | granted action |  | crew-stations.md 2.1, 18:13 |
| live knob | $\mathrm{Live}$ | A knob the process affords at a case's position, with the places declared there; the measurement is live at every position. A knob granted but not afforded is shown as such. |  |  | crew-stations.md 2.1 |
| instrument |  | An operator-facing view: what a seat needs at a stage to decide, read through read actions; the listing is the first. |  |  | crew-stations.md 1, 18:16 |
| panel | $\mathrm{Panel}$ | A seat's reads at a stage: the union of the relevant information over the actions its role is granted there. |  |  | FA-1.md 1.1, crew-stations.md 2.2, 18:16 |
| procedure |  | What the process affords at a position and what must hold first, derived from the affordance, the position map, the guards and the write scope; presented as the listing's rows. | operating procedure | distinct machine-mediated standard operating procedure | crew-stations.md 3, 18:13 |
| interlock |  | A guard on a live knob: a must or must-not guard blocks the action, and a should or should-not guard warns. |  |  | crew-stations.md 2.1 |
| seat view | $\mathrm{View}$ | A seat's knobs, live knobs, procedures and panel at a stage, a function of the class alone; an actor holding several roles has the union of its roles' views. It is documentation, not a part of the architecture: a generator in `tests/support/` makes it. |  | specialises role | crew-stations.md 2.2, R-7 |

## The executable specification

| Term | Symbol | Meaning | Also known as | Overlaps | Sources |
|---|---|---|---|---|---|
| assembly function |  | A function of a reduced example that only gathers declarations and slot fillings by calling the class declaration or the board; it defines no block body. | assembling function |  | spec/logical/slots.py |
| binding over an emulated world |  | The one binding, `bind`, over the fillings that an emulated world supplies: the world supplying the disturbance, apart from the sensors, so that a sensor can be faulted alone. It is not a kind of binding: over a real system the class and the binding are the same, and only the filling differs, so a binding carries neither a mode nor a seal. | simulator binding; simulator mode | distinct world | crew-stations.md 8, 17:46, 18:13 |
| declared reads |  | The variables of K that a class's declarations name for a sensor to read: the reads of a condition, of a loss, of a log rule and of a declared relevant information. A sensor reads nothing a declaration does not name. |  |  | boundaries.md 7, spec 4.2 |
| emulated world |  | A tool of the tests and of the examples (`tests/support/` and each example's own), not a component of byoo: the true state of the world with a token per record, supplying sensors and actuators with dynamics and faults, and the outside change apart from the sensors. It fills the binding's slots like any other filling. The test support's `emulated_world` drifts and departs from the declared writes by default; with neither it is exact. |  | specialises world | crew-stations.md 8, 18:13, 23:30 |
| battery |  | A set of runs of one class bound over an emulated world, each returning analysis data, directly or through a later execute; the crew-in-the-loop battery uses the drifting, departing emulated world. |  |  | FA-1.md 1.3, crew-stations.md 8, 18:20 |
| board configuration option |  | A setting of a base component's behaviour on the class declaration, with the base behaviour as its default: `rule_reads`, `role_reads`, `token_reads`, `not_evaluated`, `measurement_case`, `records`, `sensed_for` and `sigma_reads` ("all" or "case": which positions the checks' permits read; base behaviour "all"). It is no block, wire, type or tier; it exists so that a reduced example gives the functional one's exact outputs. | board configuration options |  | FA-1.md 7, 23:30, 00:10 |
