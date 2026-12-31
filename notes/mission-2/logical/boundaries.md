# The four boundaries (D-2)

The logical architecture's interface contracts (WP14d, G2, D-2, R-5, R-6). The MCP server, the game engine, meets four outsides: the **players** (humans and agents, who are controllers in the loop), the **world** (what lies beyond the game, through sensors and actuators), **command** (who sets the mandate) and the **custodian** (who runs the facilities and versions the rules). Each boundary is an explicit contract with basic affordances and nothing new: no block, wire, type or tier beyond `spec/functional/` and FA-1's additions list (R-4). Command and custodian are taken to do their own jobs (19:13, 19:16): this record says only what the engine takes from them and gives them, so that a rig can later attach to each stated edge.

Sources: spec 2.4, 2.5, 4.2 to 4.5, 5.2; FA-1 (WP14d scope); the rulings 17:27 to 17:36, 19:12, 19:13, 19:16, 19:26 to 19:31.

## 1. Conventions

- A crossing is written *what (Type, version, owner)*. **Type** is a spec 4.3 type, FA-1's Processed or Listing, or a declaration (a game's declarations, spec 2.1). **Version** is the version in force that the envelope records (spec 2.4): the game's declaration version, the rules version, the metric version, the schema version. A runtime value has no version of its own; its type's schema does. **Owner** is the party that may change it.
- A block, port or store belongs to the boundary where it meets an outside. A port of an inner block that surfaces at a boundary belongs to it, and a port of a bound block belongs to its block's boundary. The concrete and abstract blocks are inside the engine and belong to no boundary; only their wires reach one. The three function slots (state check, metric evaluation, advance) are such blocks: their boundary is none (inside the engine), and their declarations arrive as command's versioned mandate through the custodian's medium (sections 4, 5).
- "Never crosses" statements are written to be tested: each names its boundary, the thing and the structural fact (a wire that does not exist, or a type a port does not take), so a test can read the resolution (`functional.byoo.RESOLUTION`) and the declarations.
- Dispositions of spec 7.3 and the two named open items are in section 7.

## 2. The players' boundary

**Who and where.** Actors, verified at identify, arrive through `request` and are answered by `reply`. This is the one place identity enters (spec 2.5). The listing and the read and execute kinds (FA-1) are the same boundary: they are requests too.

| Direction | What crosses (Type, version, owner) | Through |
|---|---|---|
| In | Credential (bound; the authority's form; owner: the custodian's identity plugin) with a Draft (an action's name, a case, parameters; the base's schema, owner: base). The draft names a write, a read or an execute | `request.credential`, `request.draft` |
| Out | Result (the decision with the move result, or a typed refusal; base schema) with Entries (the append outcomes of this resolution; spec 4.5, DEP-12) | `reply.result` and the entries of the ledger pipeline, gathered by the adapter (row 14, section 7) |
| Out | Listing (FA-1, abstract; the actor's own $\Lambda$, rows carrying $\mathrm{Rel}_a$'s values; owner: base), the read's result | `listing evaluation.listing` (CL-3, CL-5) |
| Out | Processed (FA-1; an interpreted result, a ruling, or none), on a permissible decision and filtered to its move | `reply.processed` (W-54) |

**Basic affordances.**

1. Propose a write, a read or an execute, once per request, each afforded by stage, granted by role and checked like any action.
2. Read one's own listing and listed variables; considering alternatives is an execute.
3. Receive the typed result, refusals named by check, kinds and declared names.
4. Take roles only by claims the authority returns; the roles slot maps them.

**What may never cross.**

- O-1. No wire carries a Credential out of identify: `Credential` is bound, so only `request`, `identify` and `listing evaluation` have a port of that type (spec 4.3), and no Result, Events, Payloads or Entries type carries one (C-B4.4).
- O-2. Permission never reads who the actor is: the role check's only input ports are `move`, `roles` and `positions` (W-6, W-15, W-17), none of type Actor.
- O-3. No player reaches the world's state: no wire joins `request` to `actuate.world` or `observation.world`; a write reaches the world only on a permissible decision through `actuate`.
- O-4. A player never receives another actor's listing: `listing evaluation` outputs the listing of the actor whose credential it holds (I-4).
- O-5. An oracle's result, an execute's included, leaves only on a permissible decision, filtered to the decision's move (I-3): `reply.processed` is fed by `metric evaluation.processed` alone, and decide has no Processed-typed port.
- O-6. No wire carries a prediction (Estimate or Processed) to `decide`, `actuate` or `advance` as an assessment, and no player's request writes $y$: only the assessment action $a_y$ writes $y$ (I-1).
- O-7. The players never receive the raw log or `S`'s contents, beyond the resolution's own entries; the record is read through a read action or by command's views, not a request channel into a store.

## 3. The world's boundary

**Who and where.** The world: the systems of record, sensors and actuators. byoo reads it through sensors and acts on it through actuators, bound to whatever fills the slots: an emulated world in the examples and the tests, the real systems of record at a fieldsite (G4, R-10). The game and the binding are the same either way; only the filling differs. The world is owned by whoever runs the fieldsite.

| Direction | What crosses (Type, version, owner) | Through |
|---|---|---|
| In | Observation $\hat\xi$ (each value with token, source and time; base schema; owner: the sensors, as the world reports it), Reports (outside changes, each with its kind in $E_D$) | `observation` (sensors, W-53) |
| In | Disturbance $(w, \omega)$ (the outside change and the dispositions of the systems of record) | `disturbance input.disturbance` (W-37) |
| In | Receipts that arrive with a resolution, each naming the queued move it answers (C-B5.27) | `receipt input.receipts` (W-56 to W-58) |
| Out | the permissible writes $\delta_{a,p}$ (declared writes of a Decision; owner: the game's declarations), answered by a move result $o$ | `actuate` (actuators) |
| Carried | World, the form of $\xi$ as the systems of record hold it, a handle (row 10, section 7) | `actuate.world`, `observation.world` (W-47, W-48) |

**Basic affordances.**

1. Sense: observe the variables the declarations name, with token, source and time. A clock read is a sensor, ISO 8601 canonical by default (19:29).
2. Act: actuate a permissible write, declined, deferred, staged or compensated as its declared outcome says.
3. Report an outside change with its declared domain event kind.
4. Rebind: a second source of sensors and actuators with the game unchanged (R-10); an emulated world supplies the disturbance apart from the sensors, so that one sensor can be faulted alone (D-4; the emulated world is a tool of the tests and of the examples, not a component of byoo).

**What may never cross.**

- WB-1. No block other than `observation` and `actuate` has a port of type World (spec 4.3, rule 7); no check or decide reads $\xi$.
- WB-2. The disturbance enters `actuate` alone: the only wire out of `disturbance input` is W-37 (DST-001). The receipts enter through `receipt input`, which is not disturbance-tagged: W-56 to W-58 reach `observation`, `actuate` and `advance`.
- WB-3. An actuator is reached only by a Decision that is permissible: `actuate`'s only upstream decision wire is W-33.
- WB-4. No Estimate, Processed or MetricVector value is written to the world as observation: no wire from `metric evaluation` or `oracle calls` reaches `observation` or `actuate`.
- WB-5. A sensor's value is never written to $y$: `observation.last` carries $\mathrm{idx}(y)$ and held values only; only `advance` writes $y$.
- WB-6. The world never sees the credential, the actor or the roles: no wire from `request` or `identify` reaches `actuate`.

## 4. Command's boundary

**Who and where.** Command sets goals and limits and watches convergence; it acts only through a player's role (17:27, 17:30). It is the outer loop: its view is feedback, and it acts on the view by versioned redeclaration. byoo specifies only the interface.

| Direction | What crosses (Type, version, owner) | Through |
|---|---|---|
| In | The mandate as **versioned declarations**: goals and metrics (the metric vector, with its version), budgets, authorities and limits (roles, grants $\Gamma$, scopes), each declared as the game's parts and couplings (spec 2.1, 2.2); owner: command; version: the declaration's, fingerprinted by the custodian (section 5) | the custodian's rules medium; never a request |
| Out | **Read-only views**: the rolled-up convergence and stability of the unit under the mandate: positions $\sigma$, the measured series $y$, persisted estimates and the log's entries, read by reporting pipelines (spec 2.4, last paragraph); no new type: Positions, Measured, Estimate, Entries | the readers of $\sigma$ and of `S`, held and the systems of record |

**Basic affordances.**

1. Declare: submit a new version of the mandate. The engine runs the versions in force and records them in each envelope.
2. View: read, never write, the rolled-up reports above, at the cost of the reader.
3. Act on a view only by redeclaration, or by holding a player's role and proposing as an actor.

**What may never cross.**

- C-1. Command reaches no request, actuate or advance: no wire joins a command's input to `request`, `actuate` or `advance`, and command's declarations arrive by the custodian's medium alone.
- C-2. A command's view never reaches a check, decide or the update: no wire from the ledger pipeline, a store or a reader to any Policy or Mechanism of the resolution (rule 8; C-P4.6).
- C-3. The mandate never rewrites the log or the position: no declaration is applied inside a resolution, and no declaration edits `S` or held state.
- C-4. A view carries no credential, and no Entry payload exceeds the log's own entries.
- C-5. Command is no actor except through a role: a request with command's authority passes identify and the role check like any other.
- C-6. A redeclaration takes effect only as a new version, and a past entry keeps the version it ran under (spec 2.4): custodian-owned, physical level; the logical level holds no declaration to replace.

## 5. The custodian's boundary

**Who and where.** The custodian keeps the facilities and the rules. It holds each game's rules as **versioned executable code** (19:12); a merge is the approval record; each version is fingerprinted and published; a rig runs only declared versions, and a past record keeps the version it ran under. Command's declarations reach the rig through this medium. The custodian reaches no decision.

FA-1's declarations, $\mathrm{Rel}_a$, each action's kind and each execute's hooks, live with the rules' declarations and are delivered as versioned mandate through the custodian, like every declaration; they are not a boundary of their own.

| Direction | What crosses (Type, version, owner) | Through |
|---|---|---|
| In | Rules: a game's declarations as versioned executable code, fingerprinted; owner: command's mandate, kept by the custodian | the rig's binding |
| Out | Bound plugins (below), each a binding of a slot: sensors and actuators belong to the world's boundary; the custodian owns identity, storage and hosting | identify, oracle calls, ledger pipeline |
| Out | Versions in force, in each envelope | `ledger pipeline` |

**The bound plugins.**

- *Identity.* The authority that verifies a credential and returns the actor with claims (`identify`; state: `authority_state`).
- *Storage.* The adapters for the held state $(\sigma, y, n)$ and the ledger slot's stores `S`; each holds its partition (row 7).
- *Hosted oracles.* The oracles that compute the measures $\ell_i$ and the oracles an execute runs (`oracle calls`); a long-running oracle holds its job, and a later execute asks it (18:35; `oracle_jobs`). byoo stores no job result.
- *The clock sensor.* Available to every game, bound by the custodian (19:31). A game may declare several clocks, each a sensor with its own source; none is universal, and the custodian's clock stamps only the log (19:23, 19:28). It stamps the log envelope's time, ISO 8601 by default, and any game may bind it as a sensor read through observation, so time enters through the world model and the rules and byoo has no clock of its own (19:26, 19:28). It is a plugin, not a block, port or store.

**Basic affordances.**

1. Publish and fingerprint a rules version; refuse to run an undeclared version of a game.
2. Bind and rebind plugins to a slot without changing the game (R-10).
3. Persist and partition the ledger pipeline's entries.
4. Stamp each envelope with the time, the versions in force and an id from content.
5. Host an oracle and its jobs; return its result on the oracle's reply.

**What may never cross.**

- K-1. The custodian reaches no decision: the only custodian-boundary outputs that lead to `decide` are `identify.verdict` (W-14) and, through `metric evaluation`, the measures the oracles compute; `ledger pipeline` has no wire to any Policy or Mechanism, and no custodian state rides on a wire into `decide`.
- K-2. No check reads a store: no wire from `S`'s `entries` outputs reaches any check or the update (C-P4.6; rule 8).
- K-3. The credential is never kept, in a store, event, refusal or the log (spec 2.5).
- K-4. A hosted oracle's result is never written as an assessment or an observation, and byoo stores no job result (I-1; 18:35).
- K-5. A rig runs no rules version that is not declared, and refuses one: custodian-owned, physical level. The logical level holds no store of versions, and an envelope names the versions in force it was given.
- K-6. The custodian refuses only what is ill-formed (spec 4.7): a game is refused at assembly only for a type, wire, tier, cycle or null filling that is wrong, never for being a bad game.

## 6. Every bound block, port and store, and its boundary

Each bound block of `spec/functional/byoo.py` (tier bound) with its ports; the five stores, which are this record's labels (D-2's) for the rig's state and the plugins' state, not spec identifiers; and, beside them, `listing evaluation` of spec 5.2, which is also bound, and the FA-1 ports that surface at a boundary. A port belongs to its block's boundary. `actuate` names `world` for one input and one output port; they are one item, `actuate.world`.

| Item | Kind | Boundary | Why |
|---|---|---|---|
| request | block | players | the agent's act, once per action |
| request.credential | port | players | $\kappa$ out of the player |
| request.draft | port | players | the draft out of the player |
| disturbance input | block | world | the outside change $w$ and the dispositions $\Omega$ |
| disturbance input.disturbance | port | world | $(w, \omega)$ |
| receipt input | block | world | the receipts the actuators give after the resolution that sent the actuation |
| receipt input.receipts | port | world | the receipts, each naming a queued move |
| identify | block | custodian | the identity plugin, the authority |
| identify.credential | port | custodian | the credential into the authority |
| identify.after | port | custodian | the intake verdict, ordering only |
| identify.actor | port | custodian | the verified actor out |
| identify.verdict | port | custodian | permissible or refusal |
| observation | block | world | the sensors |
| observation.move | port | world | the move that names what to read |
| observation.after | port | world | the identify verdict, ordering only |
| observation.held | port | world | $\sigma$ and $\mathrm{idx}(y)$, from the held state |
| observation.world | port | world | the state of the systems of record, by handle |
| observation.positions | port | world | $\sigma$ as observed |
| observation.observation | port | world | $\hat\xi$ with token, source, time |
| observation.last | port | world | $\mathrm{idx}(y)$ and held values |
| observation.afforded | port | world | the affordance of the systems of record |
| observation.reports | port | world | outside changes reported |
| observation.receipts | port | world | the receipts that settle queued moves before the checks |
| observation.status | port | world | the cases with an actuation sent and no receipt |
| oracle calls | block | custodian | the hosted oracles |
| oracle calls.questions | port | custodian | the inputs to the oracles |
| oracle calls.raw | port | custodian | each oracle's raw output |
| actuate | block | world | the actuators |
| actuate.decision | port | world | the permissible decision |
| actuate.disturbance | port | world | the disturbance, which only actuate takes |
| actuate.held | port | world | positions for the stale test |
| actuate.world | port | world | the state of the systems of record in and out, by handle |
| actuate.receipts | port | world | the receipts, so the stale test reads the settled position |
| actuate.move_result | port | world | the actuators' move result |
| ledger pipeline | block | custodian | the storage plugin, the ledger slot |
| ledger pipeline.payloads | port | custodian | the triggered events' payloads |
| ledger pipeline.entries | port | custodian | the append outcome |
| ledger_stores | store | custodian | $\mathcal S$ |
| held_state | store | custodian | $(\sigma, y, n)$ as the rig holds it |
| world_state | store | world | $\xi$ as the systems of record hold it |
| authority_state | store | custodian | the identity plugin's own state |
| oracle_jobs | store | custodian | a hosted oracle's held job, by handle |
| listing evaluation | block | players | the read's result (the closed loop, spec 5.2) |
| listing evaluation.held | port | players | CL-1 |
| listing evaluation.world | port | players | CL-2 |
| listing evaluation.listing | port | players | CL-3, CL-5 |
| reply.processed | port | players | FA-1, W-54: surfaces at the players' boundary |
| reply.listing | port | players | FA-1, CL-5: surfaces at the players' boundary |

The FA-1 ports `metric evaluation.processed` (W-54, W-55's source) and `raise events.processed` (W-55) lie on concrete blocks and cross no boundary. The clock sensor is a plugin of the custodian and bound by a game through observation; it is none of a block, port or store. The authority and the systems of record each reach byoo through their one adapter.

```yaml
items:
  - {item: request, kind: block, boundary: players}
  - {item: request.credential, kind: port, boundary: players}
  - {item: request.draft, kind: port, boundary: players}
  - {item: disturbance input, kind: block, boundary: world}
  - {item: disturbance input.disturbance, kind: port, boundary: world}
  - {item: receipt input, kind: block, boundary: world}
  - {item: receipt input.receipts, kind: port, boundary: world}
  - {item: identify, kind: block, boundary: custodian}
  - {item: identify.credential, kind: port, boundary: custodian}
  - {item: identify.after, kind: port, boundary: custodian}
  - {item: identify.actor, kind: port, boundary: custodian}
  - {item: identify.verdict, kind: port, boundary: custodian}
  - {item: observation, kind: block, boundary: world}
  - {item: observation.move, kind: port, boundary: world}
  - {item: observation.after, kind: port, boundary: world}
  - {item: observation.held, kind: port, boundary: world}
  - {item: observation.world, kind: port, boundary: world}
  - {item: observation.positions, kind: port, boundary: world}
  - {item: observation.observation, kind: port, boundary: world}
  - {item: observation.last, kind: port, boundary: world}
  - {item: observation.afforded, kind: port, boundary: world}
  - {item: observation.reports, kind: port, boundary: world}
  - {item: observation.receipts, kind: port, boundary: world}
  - {item: observation.status, kind: port, boundary: world}
  - {item: oracle calls, kind: block, boundary: custodian}
  - {item: oracle calls.questions, kind: port, boundary: custodian}
  - {item: oracle calls.raw, kind: port, boundary: custodian}
  - {item: actuate, kind: block, boundary: world}
  - {item: actuate.decision, kind: port, boundary: world}
  - {item: actuate.disturbance, kind: port, boundary: world}
  - {item: actuate.held, kind: port, boundary: world}
  - {item: actuate.world, kind: port, boundary: world}
  - {item: actuate.receipts, kind: port, boundary: world}
  - {item: actuate.move_result, kind: port, boundary: world}
  - {item: ledger pipeline, kind: block, boundary: custodian}
  - {item: ledger pipeline.payloads, kind: port, boundary: custodian}
  - {item: ledger pipeline.entries, kind: port, boundary: custodian}
  - {item: ledger_stores, kind: store, boundary: custodian}
  - {item: held_state, kind: store, boundary: custodian}
  - {item: world_state, kind: store, boundary: world}
  - {item: authority_state, kind: store, boundary: custodian}
  - {item: oracle_jobs, kind: store, boundary: custodian}
closed_loop:
  - {item: listing evaluation, kind: block, boundary: players}
  - {item: listing evaluation.held, kind: port, boundary: players}
  - {item: listing evaluation.world, kind: port, boundary: players}
  - {item: listing evaluation.listing, kind: port, boundary: players}
fa1_surface:
  - {item: reply.processed, kind: port, boundary: players}
  - {item: reply.listing, kind: port, boundary: players}
```

The yaml has three lists. `items` is the functional resolution's: its block names are exactly the bound blocks of `functional.byoo.BLOCKS`, its ports exactly the ports of those blocks, and the stores. `closed_loop` is spec 5.2's bound block and `fa1_surface` FA-1's ports that surface; a test reads `items` for the coverage and the other two for the closed loop and FA-1.

**The coverage check.** It reads this file, compares the bound blocks and their ports in `BLOCKS` to `items`, and checks that no item repeats and every boundary is one of the four.

```sh
PYTHONPATH=spec uv run --frozen python -c "
import re, yaml
from functional.byoo import BLOCKS
from functional.model import Tier
t = open('notes/mission-2/logical/boundaries.md').read()
y = yaml.safe_load(re.search(r'\`\`\`yaml\n(.*?)\`\`\`', t, re.S).group(1))
it = y['items']; names = [i['item'] for i in it]
assert len(names) == len(set(names)), 'repeated item'
assert {i['boundary'] for i in it + y['closed_loop'] + y['fa1_surface']} <= {'players','world','command','custodian'}
bound = [b for b in BLOCKS if b.tier == Tier.BOUND]
blocks = {i['item'] for i in it if i['kind'] == 'block'}
ports = {i['item'] for i in it if i['kind'] == 'port'}
want = {f'{b.name}.{p.name}' for b in bound for p in (*b.inputs, *b.outputs)}
assert blocks == {b.name for b in bound}, blocks ^ {b.name for b in bound}
assert ports == want, ports ^ want
stores = [i['item'] for i in it if i['kind'] == 'store']
print(len(bound), 'bound blocks;', len(ports), 'ports;', len(stores), 'stores;', len(names), 'items, each once')
from collections import Counter
print(dict(Counter(i['boundary'] for i in it)))
"
```

Output:

```text
7 bound blocks; 25 ports; 5 stores; 37 items, each once
{'players': 3, 'world': 19, 'custodian': 15}
```

Command owns no block, port or store: it is the outside party that declares and watches (it holds no role at a stage in the resolution), so it appears in the table of section 4 and in C-1 to C-6, not in the yaml.

## 7. Settled, or listed for the physical level

The two named open items first, then each of spec 7.3's fourteen rows. A *(default)* marks a detail the logical level needs and sets.

**The metric version's source.** *Settled here:* the metric vector declares its own version (spec 2.1, "a version"); it is part of command's mandate, the metrics being in it (D-2's command row); the custodian fingerprints it as a rules version with the rest of the declarations; the envelope carries it among the versions in force. It is not a rig setting and no block makes it. Refusing an undeclared metric version is custodian-owned, at the physical level (K-5, C-6).

**The log's partition.** *Settled here (default):* each store's entries are partitioned by (case, time), the time being the envelope's time, which the clock sensor stamps. An event that belongs to no case has its own partition, "no case", also by time. *Physical level:* the storage engine's keys and indexes, retention and the predecessor link.

| # | Spec 7.3 row (brief) | Disposition |
|---|---|---|
| 1 | "the revision of the records each departure names; the mission's amendments (D-10)" | settled here: out of D-2's reach; it is D-9's proposed revisions and D-10's FA-1 (the scope's rows). |
| 2 | "the revision of the records to state this spec's reading of each gap: G-1 to G-7, G-9, G-10, G-12" | settled here: out of D-2's reach; carried by D-9 as 1 is. G-11, in 3, is closed by FA-1. |
| 3 | "G-11: the parameters a listing row is evaluated for" | settled here: FA-1's read is $\Lambda$'s query form; the request names the case, and the action and parameters it asks about; the row is evaluated for them. *(default)* the form implemented is the actor's whole listing: one row per action the process affords at the case's position and the actor's roles hold, parameters' names given and their values unbound. The parameterised form, a row evaluated for named parameters with the stage's write scope read, is physical level and future. |
| 4 | "the predecessor link of an entry (C-B3.8, provisional)" | physical level: no link field is kept, in the envelope or elsewhere; whether an entry names its predecessor depends on the store's append and ordering semantics, which the storage plugin's engine fixes. |
| 5 | "the schema version of C-B3's table, which versions the hash's byte form" | physical level: the schema version is declared, not exercised: no logical test reads it, and an envelope names only the versions it is given. It is the custodian's storage plugin's, with the byte form it versions, an encoding. |
| 6 | "the refusal type for a store that declines an append" | settled here: no new type. Entries carries the append's outcome; a store that declines or cannot be reached gives cannot be determined on its entries, naming the store, beside a result that says the action was actuated (spec 4.5). |
| 7 | "the partition of the assessment's event, and of a refused assessment's refusal event" | settled here (default): the "no case" partition by time, in each store the event goes to (see the log's partition). |
| 8 | "the interface by which a game's declarations reach a bound fill" | settled here: the contract is a read-only, versioned view of the declarations the fill reads (K$_\varphi$, $\beta_i$, $\mathrm{Log}$ for observation), handed at binding by the custodian's rules medium; a fill cannot alter it. The transport is physical level: the server's mechanism. |
| 9 | "the data standard of each wire's type: fields and encoding" | settled here: the logical data model of the two FA-1 types that cross at the players' boundary, Listing's rows and Processed's answers, in the table below; for every type that crosses a boundary D-2 fixes its name, version and owner (sections 2 to 5). Only the encoding, the server's wire format, is physical level. For a write whose values come from parameters the rule is not evaluated: the row's verdict covers the grant, the identity and the guards, and `unevaluated` says so; the parameterised listing form (row 3) is physical. |
| 10 | "the form of World on W-47 and W-48: a value, or a handle" | settled here (default): a handle to the shared state of the systems of record. byoo carries no copy of $\xi$, and only `observation` and `actuate` dereference it (rule 7). |
| 11 | "observation's read set for each move and across cases" | settled here: derived from the declarations, and only from them: the variables that $K_\varphi$, $\beta_i$ and $\mathrm{Log}$ name for the move's case and any case a declaration names; observation reads nothing a declaration does not name. Batching and caching are physical level. |
| 12 | "the source of the metric's version" | settled here: the metric vector declares its own version, as the metric version above says. |
| 13 | "whether the reduced resolution is the game's alone or the game's with its rig's settings, such as whether a persisting hookup is bound" | settled here: the game with its rig's settings, which are the binding's, as `Binding` is. The question's example is gone: the base has no persisting hookup (WP27), so no binding entry changes the reduced resolution. |
| 14 | "how the adapter gathers the result and the entries for the caller" | settled here: a pair, the Result and the Entries of this resolution's own events (spec 4.5, DEP-12), returned together on the players' boundary. *(default)* Entries beyond the resolution's own are not in the pair; a read reaches the rest, if granted. |

Count: fourteen rows of spec 7.3, fourteen dispositions: twelve settled here (rows 1, 2, 3, 6, 7, 8, 9, 10, 11, 12, 13, 14) and two physical level (rows 4, 5); none left open.

**The logical data model of Listing rows and Processed answers (row 9).** Four values, the fields in the order the code gives them (`Row` and `Rows` of `logical.components`, `Answer` and `ProcessedResult` of `logical.oracles`). Their encoding is physical level.

| Value | Meaning | Fields |
|---|---|---|
| `Row` | one row of a listing: an action afforded and granted, its parameters' names, its $\mathrm{Rel}_a$ values, the resolution's verdict on it, its warnings, its estimate and the plays of the playbook whose address it meets | `action` (str), `case` (str or none), `params` (tuple of str), `rel` (map of variable to value), `verdict` (Permissible or Refusal), `warnings` (tuple of (kind, guard name) pairs), `estimate` (Estimated or none), `unevaluated` (tuple of check names, empty by default), `plays` (tuple of Play, empty by default) |
| `Rows` | Listing's value: the actor's rows at index $n$, the actor none where unverified | `actor`, `n`, `rows` |
| `Answer` | one item's result: its candidate (none for another execute), its case, the value and the ruling | `act`, `case`, `value`, `ruling` |
| `ProcessedResult` | Processed's value: an execute's interpreted result, one answer per item | `action`, `answers` |

Each field is the one named by FA-1's and the specification's types: `verdict` is the resolution's decision on the action moved with no parameter values (G-11), a permissible decision or a refusal with its reasons, reflecting Aff_S, which observation computes for that move and the state check reads; `warnings` are the state check's, as (kind, guard name) pairs; `estimate` is the rule's estimate (`Estimated`) where the action has a rule and the check reached it, else none, and none for a write whose declared values come from its parameters (tuning's `adjust`, the game's `fix`, the letters' `write`), because a row has no parameter values and would forecast nothing written (the parameterised listing form is the physical refinement of row 3); `unevaluated` names the checks the verdict did not evaluate, `("rule check",)` for such a write that declares a rule and empty otherwise, so that `verdict` is the resolution's decision except for that write, where the rule is not evaluated and the verdict covers the grant, the identity and the guards; `rel` maps each variable of $\mathrm{Rel}_a$ to its record, with token, source and time (a variable of $K$), to the position, or to the last assessment with its index; `value` is an estimate for the expected-metric execute; `ruling` is the rule's verdict on the change, or the refusal the item met.

**Listed for the physical level** (the reviews' findings; each is a limit of the logical run, not a defect of it).

- **P-1. Clock-reading guards and the stale test.** The actuator leaves clock-claimed variables out of its stale test (the clock is no record of the world; see placement.md section 4), so a permissible decision whose guard reads a clock is outside Proposition 3 of the functional specification: the time of check is not the time of use at actuation. A guard monotone in time is safe in one direction only: `MUST check_up_due` is safe, `MUST NOT past_deadline` is unsafe (the tank's `open_valve` permissible decision formed at 119 s is actuated at 129 s as `no write`, while a serial check at 129 s refuses it). *Remedy, for WP15:* re-check clock-reading guards at actuation, or declare a staleness bound on clock reads.
- **P-2. Acceptable-range staleness for continuous variables.** An inform-only rule's estimate reads enter the permissible decision (spec 4.9, DEP-11), so under drift at every resolution an `adjust` is stale and no write is actuated, a livelock of any write whose permissible decision reads the drifting record; the logical run applies drift between rounds, on the interval's read (the drift condition is stated in crew-stations.md section 9, item 13). *Remedy, for WP15:* an acceptable range for staleness on continuous variables, or estimate reads outside the stale test for inform-only.
- **P-3. Listing reads of a stateful source.** A listing reads through a fresh copy of the sensors per row (`apart`) when every sensor offers a copy of its own (`apart()` is optional on a sensor, and `observation` offers `apart` only when every sensor does), so it changes no state; the world, the views, the sources and the oracles the copies share must be free of side effects for that to hold. A binding with a sensor that offers no copy has no `apart`: its listing reads the filling as given (`logical.listing._reading`), once per afforded row before the resolution's own read, so a source that keeps state or counts reads (a token that counts reads) is advanced by each. *For WP15:* the sensor adapter's contract for a read that starts nothing.
- **P-4. Jobs of the hosted oracles.** Tickets are unguessable (not a counter), bound to the case, and bound to the actor where jobs are private. The specification binds a job to the case it was started for (a later ask for it from another case answers as an unknown job); the rest is the physical level's.

## 8. Flagged

Items for the chief engineer or the ACE, not settled by a default here.

1. **Rows 1 and 2 of 7.3** are neither a boundary matter nor physical: they are the record revisions D-9 proposes. They are marked settled here only in that they are carried; a reviewer may prefer a third disposition.
2. **Row 14.** Whether the caller receives the Entries whole (as spec 4.5 reads) or only the append outcome. Whole entries carry the resolution's own events with the payloads the ledger rules form; the default keeps spec 4.5's reading.
3. **`listing evaluation` at the players' boundary** is the ACE's reading: it is bound (spec 5.2), composes the resolution's checks on the held and world state, and answers a player. It reads the world through the same adapters; a reviewer may place it at the world's.
4. **The held state `held_state`** is assigned to the custodian's storage plugin. spec 4.4 calls it "the rig's"; the custodian is the deployment's keeper (19:16), but `observation` and `actuate` read it, which is a world-side crossing. If the held state should be the engine's own and outside every boundary, the coverage yaml drops that store.
5. **Command's views** read the stores and positions through readers (spec 2.4). The stores are the custodian's; the reader, which no block fills, is not specified here, as the narrow cut of 19:13 requires. The access path (a read action by a command role, or a reporting pipeline on the stores) is open to the physical level.
6. **`actuate.world` names two ports** (an input and an output) in `byoo.py`; the yaml has one item for the two, and a later test that counts ports by name must treat it so (the check above counts 25 names).
7. **The clock sensor** is neither a block, a port nor a store; it is listed as a plugin and not in the yaml. FA-1's additions list does not name a port for it: it is bound through observation like any sensor.
8. **The clock-guard exception (P-1).** A permissible decision whose guard reads a clock is outside the staleness proposition, so a clock-guarded write may be actuated that a serial check would refuse. Recorded here and in placement.md section 4; the remedy is the physical level's.
9. **Acceptable-range staleness (P-2).** Whether continuous variables take an acceptable range for staleness (or inform-only estimate reads leave the stale test) decides whether a write under drift at every resolution can be actuated; the physical level owns the choice.
10. **Listing reads of a stateful source (P-3).** Where a binding's sensors do not all offer a copy of their own (`apart`), a source that keeps state or counts reads is advanced by every row of a listing evaluation as well as by the resolution's own read; where every sensor offers one, the listing reads through copies and avoids it. The first case is a sensor that offers no `apart`, one over a system of record that cannot be copied for example. The physical level owns the adapter's contract for a read that starts nothing.
