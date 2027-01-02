> Read-only audit of 27 Dec 2026, input to `work-packages/MISSION-2-closing-plan.md`. Where the two differ (the timing of the pruning, moving versus deleting `docs/`), the plan governs.

# Terms inventory against the 27 Dec framing (read-only)

Counts: case-insensitive whole-word grep over src / spec / notes/mission-2 / docs / tests (`s/sp/n/d/t`), .py .md .yaml. Approximate; `class`, `case` and `kind` are inflated by Python keywords and first-mission use.

## 1. Rename table

| Current | Where (s/sp/n/d/t) | Proposed | Why |
|---|---|---|---|
| board | 0/80/187/8/206 | drop; "reference architecture" in docs, `step` in code | his frame names the whole; the IC picture moves to the guide |
| block | 1/278/614/206/286 | keep (internal) | GDS and functional-step term; not user-facing |
| slot (board.md kinds) | 4/35/147/20/41 | drop; split into **socket** (designer-filled) and **hookup** (deployment-filled) | one word now covers part-level policy maps and bound sensors/custodian adapters |
| policy slot | 0/2/16/0/4 | drop; "socket function" | φ, τ_a, cond_i are functions a socket's component supplies |
| fitting | 0/9/42/0/5 | **hookup** | his word for what the custodian provides |
| filling / null filling | 0/116/61/0/119 | drop / **empty-socket default** | code-internal; user sees "what happens when a socket is empty" |
| soldered | 0/5/35/0/4 | drop; "fixed" | analogy only |
| base component | 0/0/19/0/2 | **base block** | "component" should mean what drops in |
| component (functional glossary: one of five policies) | 1/92/145/13/23 | **component** = what drops into a socket | his "dropped in components" |
| part | 81/91/456/293/764 | **socket** (the place) / **component** (the content) | his word; "part" also first-mission and generic |
| boundary | 5/24/158/39/74 | **plane** | four boundaries become four planes |
| operators' boundary | (in boundary) | **operations plane** | his name |
| world's boundary | 0/0/3/0/1 | **instrumentation plane** | sensors, actuators, oracles |
| command's / custodian's boundary | (in boundary) | **command plane** / **custodian plane** | unchanged content |
| world, plant | plant 0/85/89/0/598 | keep **world**; plant docs-only | world is beyond instrumentation |
| operators | 0/19/120/3/12 | keep (user role) | people and agents; the plane is "operations" |
| crew station, seat, knob, instrument, panel, interlock | seat 0/29/98/0/31; knob 0/11/29/0/9; panel 0/25/86/0/49 | drop from code; **role view** if one is needed; analogy to docs | context of use; "instrument" collides with instrumentation |
| flight | 0/17/47/2/16 | drop | 08:46: no production mode in the software |
| simulator, emulated world | 0/29/70/0/32; 0/9/23/0/15 | drop from base; "emulated hookups" in example cases | same |
| `Bound.mode`, `assert_simulator`, `RealSource` | spec/logical/binding.py | drop; one `bind` | same |
| logging policy | 0/5/159/0/1 | **tracking policy** (tracking socket) | his rename |
| logging rules (block) | in logging 0/99/577/6/256 | **tracking rules** | same |
| logging pipeline | same | **tracking store** (hookup) | custodian binds backends for tracked entries |
| verbose mode χ / verbose persistence | 0/66/154/3/182; 0/27/107/2/28 | **event log** (custodian logging), setting `event_log` | this is the custodian's logging (the block and its mode are gone, WP27) |
| log, log entry | 0/85/485/180/303 | **tracking entry** or **event-log entry**, by plane | three meanings today |
| reporting pipeline | 0/0/2/0/0 | **reporting** (command plane) | command's read-only views |
| class / concrete class | 201/403/747/173/942 | **game** in user text; "concrete class" in API docs | he speaks of configuring a game; `class` is also Python and RDF |
| `ClassDecl` | 0/114/36/0/38 | `Game` (or `GameSpec`) | same |
| instance | 6/80/420/523/2456 | **deployment**; "instance" only in Python's sense | also first-mission "model instance" |
| case | 7/445/776/237/1320 | keep for a process case (σ_c); demos are **examples** | his "mix of cases" means example games |
| tier abstract/concrete/bound | 335/104/492/856/1187 | keep abstract, concrete; **bound -> deployed** | src `tiers` is finding severity; "bound" collides with `bounded`, `bind` |
| coupling (policy) | 73/56/681/598/540 | keep **coupling policy** = secondary socket | his frame |
| C-K1..C-K6 | 0/201/775/0/83 | names: **grants** (roles-process), **condition reads** (process-domain), **metric bindings** (domain-metrics), **descent rule** (process-metrics), **process tracking**, **domain tracking** | ids are opaque to a designer; C-K2 is required with the two ontologies (flag) |
| oracle | 0/58/419/88/163 | keep (instrumentation) | his word |
| processor | 0/27/145/1/22 | **oracle** | one word for anything an execute or loss calls |
| processor pattern / hooks | 0/3/19/0/0 | **oracle hooks** (when, scope, process, interpret) | follows |
| execute | 0/72/319/0/59 | keep (action kind) | write/read/execute is clear |
| sensor, actuator | 0/80/138/0/158; 0/12/33/0/52 | keep | instrumentation |
| mandate | 0/0/23/17/4 | keep (command's versioned goals, resources, authorities) | fits command plane |
| custodian, command | 0/54/223/15/93; 14/23/197/308/389 | keep (planes and user roles) | his names; see collisions |
| kind | 621/209/573/704/3904 | split (section 2) | at least seven meanings |
| `byoo.shown`, `byoo.bounded` | 153/27/37/111/1099; 55/5/33/33/194 | keep as private (`byoo._text`) | safe formatting; not vocabulary; "bounded" collides with tier |
| Rel_a | 0/10/8/0/13 | **relevant information** (`relevant`) | symbol in identifiers |
| listing | 7/90/380/18/180 | keep | the operator's read |
| metric vector / role policy | 0/2/132/0/0; 0/11/202/0/5 | **metrics** / **roles** sockets | his names |
| class authors (MISSION-2 stakeholder) | 0/0/7/0/3 | **game designer** | his persona |

## 2. Collisions and overloads

- **log / logging**: logging policy (tracking), verbose persistence (custodian logging), log entries read by command (reporting), Python's `logging`. Three names fix it: tracking, logging, reporting.
- **slot / socket / part / component**: board.md's "slot" is block-level; his "socket" is part-level; the functional glossary's "component" is a part, board.md's "base component" is a base block.
- **instrument(ation)**: crew-stations' instruments (a seat's panel of state) versus the instrumentation plane.
- **operations**: the plane, the first mission's `operations` (domain side's operations by action name, src/byoo/assembly), and "operations layer".
- **command**: the plane, `byoo.records.command` (a CLI subcommand), "the command is `byoo`".
- **case**: process case, example case, test case, Python `match/case`.
- **class**: concrete class, Python class, RDF/OWL class (domain ontology).
- **instance**: deployed instance, Python instance, first mission's model instance and installed pairing.
- **kind**: action kind, slot kind, event kind, kinds of fact (K), record kinds (`records.KINDS`), coupling-law kinds (threshold/ladder/aggregate), refusal kind, `shown_registry.KINDS`, `kinds_of`. Keep action kind and event kind; kinds of fact -> **fact types**; drop slot kind; the rest retire.
- **mode**: simulator/flight (drop), verbose mode (-> event log), discrete mode (= position), enforcement mode, plan mode.
- **tier**: abstract/concrete/bound versus src's finding tiers (blocking, waivable, advisory).
- **bound / binding / bind**: tier, `bounded`, β_i bindings, `LoopBinding`, `Bound`, `bind`. Keep β "metric input bindings" and the verb `bind`.
- **policy**: GDS Policy role, policy slot, role policy, logging policy, coupling policy, "policy declarations". Keep only **coupling policy** and **tracking policy**.
- **port**: spec block ports, src `StatePort`/`TrialPort`. Avoid for planes (hence hookup).
- **player**: functional glossary's players = actors; matches "agents are players", keep as a docs synonym for operator.

## 3. First-mission terms still in src that the new vocabulary retires

`pairing`/`Pairing`/`ConcreteTool` (150; -> game), `waiver`/`WaiverDesk`/`WaiverLedger` (161), `Tier`/`TierSet` and the `tiers` subpackage (finding severity), `ladder`/threshold/aggregate coupling laws and `coupling constraint` (CC-2 "process-to-domain"; replaced by coupling policies), `trial`/`TrialPort`/`judge`/`decider` (120/32/62; base internals at most), `vault`/`page`/`RecordStore`/`RecordLedger`/`KindRegistry` (custodian hookups or tracking, not base), `attribution` (18; identity hookup), `exemption`/always-admissible set, `machine role`, `detect`/reader functions, `hypothetical status`, `completeness rule`, `locality`/`checked region`/`touched set`, `operations` (domain side), `status scheme`. `assemble` and `domain`/`process` subpackage names can stay.

## 4. Glossary skeleton (30)

**User roles**: game designer; command; custodian; operator (player: human or agent).

**Planes**: reference architecture; plane; command plane (mandate in, reporting out); custodian plane (code, hookups, security; logging out); instrumentation plane (sensors, actuators, oracles; the world beyond); operations plane (operators and their requests).

**Sockets**: socket; component; required socket; domain ontology; process ontology; primary socket; roles; metrics; tracking; secondary socket; coupling policy.

**Interfaces and contracts**: interface contract; standards level (the external standard a component conforms to, e.g. RDF/SHACL, a state-machine model, a metric API); type level (the Python protocol checked at assembly); hookup; empty-socket default.

**Runtime**: game (a concrete class); deployment (a running game); step; case; action (write, read, execute); event log; reporting.
