# Interface contracts: the base with each of the six parts

| | |
|---|---|
| **Status** | WP14 unit U1 (deliverable D-2 of `work-packages/WP14-scope-of-work.md`; serves WP14 G1), under mission D-3. The version of each contract is its Version line; a proposal for the chief engineer's architecture review at M5. |
| **Contracts** | C-P1 world model, C-P2 rules, C-P3 metric vector, C-P4 ledger slot, C-P5 roles slot, C-P6 playbook slot. The form, the version rule, the change rule and the refusal types are in `README.md` of this folder. |
| **Not here** | The couplings C-K1 to C-K6 (`couplings.md`) and the outside bindings C-B1 to C-B5 (`bindings.md`, `adapter.md`); each is cited by id where a part needs it. |

**How to read it.** Each contract has the five fields of `README.md` section 2. In an invariant table the last column is the test form. "Assembly" is the base's check of a game (LB2); every refusal there is a conformance finding naming the part or coupling and the fault (F-B1). Each part carries a label, a name and a version (LB1), and refers to no other part and no coupling (F-B2); where a contract adds nothing to that, it says so by citing the invariant.

## C-P1 The base with the world model

**Interface.**

- The part declares: the kinds of fact and their shape; for each kind its one authority and what byoo does with it (read, write, observation); for each write, what a refused confirm leaves; the event kinds its facts undergo; its three updates (C-P1.9); its label.
- The base requires: one world model per game, whatever the number of systems of record; declarations typed once at assembly.
- The base offers: the checks of LB2; the domain contract (LB12), through which a kind is observed and written; the application of a move's update and of an observation's update as they come, a forecast only where a condition asks (C-P1.11), each change recorded with its kind (C-P1.10), and no check of a value's shape, which is the state check's (C-P1.13); the recording of the version in force. The adapter side is C-B1; which kinds a stage may write is C-K2; which events log is C-K6.

**Invariants.**

| Id | Invariant | Trace | Test form |
|---|---|---|---|
| C-P1.1 | A game holds exactly one world model, however many systems of record hold its facts. | LR-1; F-C1; mission G3 | Declare two world models in one game: refused. Declare one world model bound to two adapters (C-B1): assembles. |
| C-P1.2 | Every kind of fact names exactly one authority. | F-B5; LR-2, LR-3; mission R-6, R-1 | Fixtures with no authority, one and two for a kind: the first and last refused naming the kind, the middle assembles. No adapter is involved. |
| C-P1.3 | Each kind declares what byoo does with it, and each write declares what a refused confirm leaves: deferred, staged or compensated, and no other value. | F-C1; F-B25; mission R-6 | Omit the status of one write, then give it a fourth value: each refused naming the kind. Each of the three values assembles. |
| C-P1.4 | The world model names no other part, no coupling, no role, no process element, no metric and no ledger trigger. | F-B2; CA-1, CA-2; mission R-17 | Plant a role name, a stage name and a metric name in a kind in turn: each refused naming the part. The declaration form has no field that could carry them. |
| C-P1.5 | Each event kind its facts undergo has a name unique in the world model and a payload shape in its own terms. | CA section 6, question 3; F-C1 | Two kinds with one name: refused naming it. A kind declaration that carries a trigger is refused (triggers are C-K6's). |
| C-P1.6 | The world model carries a name and a comparable version; the version in force is recorded with what runs under it. How it reaches an event is C-B3's (point 4). | F-B35; LB1; mission R-7 | Assemble the same world model at two versions: the assembled game reports each. A missing or non-comparable version is refused. |
| C-P1.7 | The declaration assumes no local store and no representation: replacing an adapter, or a local store with a remote one, leaves it unchanged. | F-B3, F-B4, F-B27; mission R-6, R-17 | The swap test: replace an adapter stub by another meeting C-B1; the world model and the other parts are byte-for-byte unchanged and the same checks pass. |
| C-P1.8 | A kind may be declared derived, naming the kinds it derives from. A derived kind is observed and never written, each value read carries its inputs, and its authority is the system of record or adapter that computes it (C-P1.2 holds). Its value is computed outside the core: the declaration adds no block and no core function. | F-B22; F-B5; LR-2; mission R-6 | Declare a derived kind with no inputs: refused naming the kind. Declare a write of one: refused. Read one through an adapter stub: the value carries its inputs. |
| C-P1.9 | The world model declares three updates of the state of play, each possibly empty: what a move does to the facts, the forecast by the laws of motion, and how an observation bears on the facts. A move's update is declared under a name of the world model's own, which C-K2.5 joins to an action; so the world model names no process element (C-P1.4). A move's update reads the state of play, the move's parameters and the move's time; the forecast reads the state of play and the interval asked for; an observation's update reads the state of play and the reading with its source and time. An update gives the state of play only; what a system of record holds stays as C-P1.2 and C-B1.2 say. A game whose three updates are empty and whose guards read only the prior state is as it was before this clause. | F-C1; mission R-6; `glossary.md` (world model, laws of motion, observation); his ruling, 30 Dec 2026, 13:33 (1.1); the ACE's reading (default 6) | Declare a game with all three updates empty: it assembles and runs as before. Declare one with each update: it assembles, and a stub update reads exactly the inputs named. Plant a role name and a stage name in an update: each refused naming the part (C-P1.4). |
| C-P1.10 | Each change is recorded with its kind: move, forecast or observation. | F-C1; mission R-9; his ruling, 30 Dec 2026, 13:33 (1.1); the ACE's reading (default 4) | Run a move, an observation and a check whose condition asks for a forecast: the records carry move, observation and forecast in that order, and no record carries another kind or none. |
| C-P1.11 | A move's update and an observation's update overwrite the facts they touch and no other fact. A forecast runs only where a condition declares that it reads one (C-K2.3), is carried with its kind on the reads of the check that asked, overwrites no fact and never reaches the world. | F-C1; F-B23; C-K2.3; his ruling, 30 Dec 2026, 13:33 (1.1); the ACE's reading (default 5) | An observation touching one of three facts: the other two keep their values. A move with an empty update: it overwrites no fact by its update. Run a game with no condition asking: no forecast runs. Run one asking: the forecast is on that check's reads, the state of play is unchanged and no write reaches a system of record stub. |
| C-P1.12 | The base holds no form of uncertainty about the facts: no declaration, record or check of the base carries a spread, a weight or a probability over a fact. Any uncertainty is the game's, kept as facts of its own world model, and the base applies the updates as they come and combines none. | F-C1; direction 57; his ruling, 30 Dec 2026, 13:33 (1.1) | Read every declaration form and record the base defines: none has a field for a spread, weight or probability. A game that keeps such a fact as an ordinary kind of its world model assembles. |
| C-P1.13 | The world model checks no value as an update applies it: the state check reads the shape this part declares for each kind of fact, refusing a move whose update gives a value of the wrong shape and reading such a value, where an observation gave it, as cannot be determined (C-K2.3, C-B5.9). A combination of values that a constraint forbids is not a shape: the game states it as a guard on the posterior (C-P2.5, C-P2.6). | F-C1; LR-6; C-K2.3; his ruling, 31 Dec 2026, 07:57, confirmed 08:09 (6.1 (c)); the ACE's readings (defaults 1, 2) | Apply an observation, then a move's update, each giving a value of the wrong shape: each update applies it as given and no refusal arises at the update; the move is refused by the state check and the observed value reads as cannot be determined (C-K2.3). A forbidden combination of right-shape values: admitted with no guard, refused not admissible under a MUST guard on the posterior. |

**Version.** 0.6.

**Revision 0.2 to 0.3 (30 Dec 2026, his ruling 13:33, 1.1).** Interface; C-P1.9 to C-P1.12 added; Rests on (F-B23).

**Revision 0.3 to 0.4 (30 Dec 2026, his ruling 14:30, 4.4).** Refusals (stale is a move's final state, no refusal).

**Revision 0.4 to 0.5 (31 Dec 2026, the vocabulary review, the ACE's ruling of 31 Dec).** C-P1 says *status* where it said *outcome* for a write's declared status (glossary section 9 keeps *outcome* for the world); no meaning changes.

**Revision 0.5 to 0.6 (31 Dec 2026, his ruling 07:57, confirmed 08:09, 6.1 (c)).** Interface; C-P1.13 added (the shape is checked by the state check, a forbidden combination is a guard); Refusals.

**Rests on.** F-B1, F-B2, F-B3, F-B5, F-B22, F-B23, F-B25, F-B27, F-B35, F-C1; LB1, LB2, LB12; LR-1 to LR-3; CA-2; rec 2 (the declaration slots the adapter interface consumes: authority and refused-confirm status; the version token and the interface are C-B1's; rec 2 and `domain-interface.md` D1 also have each write declare its consistency scope, which this contract leaves to C-B1 by id and does not decide, a gap: the term is not in `terms.md`); rec 4 (the state space is the kinds of fact: vocabulary only).

**Refusals.** At assembly, conformance findings: a second world model; a kind with no authority or with two; a write with no declared refused-confirm status (a reading of F-B25's "MUST state"); a duplicate event kind; a derived kind with no inputs or with a write; a name of another part. None at run time from the part itself: a value of the wrong shape is refused, or read as cannot be determined, at the state check (C-P1.13, C-K2.3); cannot be determined arises at actuation and observation (C-B1, C-B5), and a stale move (a final state, no refusal, C-B5.25) at actuation.

## C-P2 The base with the rules

**Interface.**

- The part declares: lifecycles of stages, AICC loops of steps inside stages, actions with their affordance, guards (named conditions with a strength), guidance with a strength, the places a deviation is allowed, the event kinds it emits, its label. It states conditions by name and defines none.
- The base requires: the two blocks and no other form; a case's position as a stage and, inside it, a step with its status; the process names no role, domain kind, metric or ledger trigger.
- The base offers: the blocks (LB4, LB5), the guard and strengths (LB6), the case (LB7), admissibility from its inputs (LB8; C-P2.6 lists them). What a stage or step may write, and which facts a condition observes, are C-K2's; who may take an action is C-K1's; which actions need an estimate is C-K4's; which events log is C-K5's.

**Invariants.**

| Id | Invariant | Trace | Test form |
|---|---|---|---|
| C-P2.1 | A process is built from two blocks only: a lifecycle, whose stages can be re-entered and which needs no final state, and an AICC loop, whose steps repeat. | F-B9, F-B10; mission G2, R-3; rec 1 | Run a fixture through a re-entered stage and a repeated loop with no final stage: admitted. A third block form in a declaration is refused. Three cases sit at different stages at once. |
| C-P2.2 | An AICC loop sits inside a lifecycle stage; an AICC step is not a stage; no lifecycle sits inside a step (a nested procedure is two games). | F-B11; LR-5; rec 1 | A loop outside a stage, and a lifecycle inside a step: each refused naming the stage or step. A two-game fixture joined by an observed-state guard assembles. |
| C-P2.3 | A case's position is a stage and, inside it, a step with its status; the part declares no per-record status. | LR-5; `logical.md` 4.3 (CN-14); F-B10 | The case position has exactly those three fields; a declaration with a per-record status is refused. Cases at different positions report each. |
| C-P2.4 | The process names no role, no domain kind, no metric and no ledger trigger, and no other part; where a deviation is allowed it names no role, the role being granted in C-K1. | F-B2; CA-3, CA-17; mission R-17 | Plant each in a declaration in turn: refused naming the part. A deviation place with a role name is refused. |
| C-P2.5 | Each action carries guidance with a strength: MUST and MUST NOT are guards and refuse, SHOULD and SHOULD NOT raise typed warnings that never block, MAY and MAY NOT guide. A guard names a condition and the process defines none. A guard answers true, false or cannot be determined, and may attach a reason to cannot be determined; the refusal or the warning names the reason where there is one. Unless a binding names another part to handle it (C-B5.24), a MUST guard that cannot be determined refuses as cannot be determined and a SHOULD guard warns; nothing reads cannot be determined as true or false. The declaration fixes no handling of cannot be determined. Where a coupling of the slot answers the condition a guard names (C-K7), the guard reads the coupling's answer as whether the condition is met, unmet or cannot be determined, with its reason, or as a failure of a stated type (malformed answer or code failure, C-K7.5), which gives no verdict: a MUST guard refuses with that type and a SHOULD guard warns with it, and nothing reads a failure as true, false or cannot be determined; the process names no coupling. | F-B15, F-C2; mission G2, R-5, R-7; his ruling, 30 Dec 2026, 13:10 (1.3); his ruling, 31 Dec 2026, 08:17 (6.7 (b)); his ruling, 31 Dec 2026, 09:51 (C-B2.5 followed) | One action per strength: a broken MUST is refused not admissible, a broken SHOULD is admitted with its warning, MAY is admitted. A condition given a definition in the process is refused. A guard that cannot be determined, with and without a reason, under a MUST and under a SHOULD: the MUST refuses as cannot be determined, the SHOULD warns, each naming the reason given; neither reads as true or as false. A guard on a condition a coupling stub answers: true is met, false unmet, and cannot be determined refuses a MUST and warns on a SHOULD with the coupling's reason. A stub that answers outside its schema, and one that raises: the MUST refuses as malformed answer and as code failure, the SHOULD warns with each, each naming the coupling. |
| C-P2.6 | Admissibility reads only stage, step, the prior state (the observed state before the move), the move's parameters, the posterior state (the move's update, C-P1.9, applied to the prior), affordance and, where required, the estimate; the declaration offers a guard no other input, and none about the actor. Where a move's update is empty, each fact the move writes is unknown in the posterior: a guard's read of that posterior value is cannot be determined, and its read of the prior is as before. | F-B13; mission R-4, R-16; his ruling, 30 Dec 2026, 13:10 (1.2); the ACE's reading (default 7) | Vary each input alone with the others fixed: only the declared dependence changes the result. Change the actor alone: unchanged. Run with the role check stubbed to allow and to refuse: same result. A guard over the haul parameter, with a haul of 4 at a catch of 8 against a quota of 10: refused not admissible. A move with an empty update and a guard over a fact it writes: cannot be determined; a guard over the prior of that fact: as before. |
| C-P2.7 | A deviation is allowed only where the process declares a place for it, to the role C-K1 names and with a rationale, and a declared deviation is always logged (F-B34), including when the ledger slot names no trigger for it (C-P4.2: the base's own events). An undeclared one is refused as not admissible, a MUST broken (F-B20). | F-C6, F-B34, F-B20; CA-3; C-P4.2; mission R-8 | Deviate at a declared place with a rationale under a ledger slot that names no trigger for it: is admitted and an event is logged. At an undeclared place, or without a rationale: refused not admissible. |
| C-P2.8 | An action whose affordance does not hold is refused as not afforded. | F-B13, F-B20, F-I3; mission R-5 | Withdraw the affordance in a stub: refused with that type and no other. |
| C-P2.9 | Each event kind the process emits has a name unique in the rules and a payload shape in its own terms; the process states no trigger. | CA section 6, question 3; F-C2 | As C-P1.5: a duplicate name and a trigger field are each refused. |
| C-P2.10 | A start action is an ordinary action: the rules declare it at a lifecycle's entry (the stage a case enters first), and it creates the case in the stage and step the declaration names (C-P2.3). The base knows an action starts a case from where it is declared, so there is no declaration form for it. It starts a case only when the case it names is not yet held, and is an ordinary action for a held case (stages may be re-entered, F-B9); the caller names the new case, at intake (C-B5.6). Who may take it is C-K1's, and the operations interface keeps its five operations (the start is an act, LB13). | C-P2.3; LB7, LB13; C-K1; `WP14-decisions.md` 06:46 (the gap) | Declare an action at a lifecycle's entry and act with a granted role: a case exists at the declared stage and step. Act with a role not granted: refused not permissible to the role, and no case exists. Act with the entry action on a case already held: an ordinary action, not a new start. |

**Version.** 0.7.

**Revision 0.3 to 0.4 (30 Dec 2026, his rulings of 13:10 and 13:33).** Interface; C-P2.5 (1.3); C-P2.6 (1.2).

**Revision 0.4 to 0.5 (30 Dec 2026, his ruling 14:30, 4.4).** Refusals (stale is a move's final state, no refusal); C-P2.1, C-P2.5 and C-P2.7 (*admitted* for the decision).

**Revision 0.5 to 0.6 (31 Dec 2026, his ruling 08:17, 6.7 (b)).** C-P2.5 (a guard reads the answer of a coupling that answers its condition, C-K7).

**Revision 0.6 to 0.7 (31 Dec 2026, his ruling 09:51, C-B2.5 followed).** C-P2.5 (a coupling's failure, of a stated type, refuses a MUST and warns on a SHOULD, C-K7.5); Refusals.

**Rests on.** F-B2, F-B9 to F-B13, F-B15, F-B17, F-B34, F-C2, F-C6, F-I3; LB4 to LB8, LB13; LR-5; CA-3, CA-17; rec 1 (two blocks, AICC loops inside stages, no nesting); `logical.md` 4.3.

**Refusals.** At assembly, conformance findings: a third block form; a loop outside a stage; a lifecycle in a step; a per-record status; a name of a role, kind, metric or trigger; a duplicate event kind. At run time, from its declarations: not admissible (including an undeclared deviation, C-P2.7), not afforded, and the SHOULD warning; a start action refused for the role is not permissible to the role (C-K1, C-P2.10). Improvement rule broken and cannot be determined arise in C-K2, C-K4 and C-B5, and a coupling's malformed answer and code failure in C-K7; a stale move (a final state, no refusal, C-B5.25) arises at actuation.

## C-P3 The base with the metric vector

**Interface.**

- The part declares, as one versioned data declaration apart from the oracles: the metric names; for each metric its acceptable range, its oracle by name and its measure input names; where an oracle needs one, the conditioning map; the improvement rules, with any weighting over metrics and, for a rule of the fourth form, its coefficient and scale; the version. It may be empty.
- The base requires: unique metric names, an acceptable range for each metric, improvement rules that name only declared metrics, a name and comparable version. It computes V only when the process calls for it, and never sums it unless declared.
- The base offers: the version named by every computation, the estimate per proposed action, the four forms of rule (LB9; C-P3.5). The oracle side and the run-time output checks are C-B2; which state feeds a measure input is C-K3; which actions need an estimate is C-K4.

**Invariants.**

| Id | Invariant | Trace | Test form |
|---|---|---|---|
| C-P3.1 | The vector is a versioned data declaration, apart from the oracles, with the conditioning map inside it; a rescope is a new version and needs no code change, and each computation names the version it used. | rec 1; F-B30; mission G4, R-7; CA-9 | Rescope a vector mid-run (new metric names and acceptable ranges, new map): the game reassembles with no code change, and computations before and after name their versions. |
| C-P3.2 | The vector may be empty or hold one metric. | F-B1, F-B6; mission R-1; `blocks-and-metrics.md` | An empty vector and a one-metric vector assemble; with one metric an elementwise and a directional rule give the same verdict. |
| C-P3.3 | Metric names are unique; each metric has an acceptable range and is non-negative, smaller being better; each is reported against its acceptable range. | F-B30, F-C3; rec 3; mission R-7 | A duplicate name and a missing acceptable range: refused naming the metric. A metric inside and one outside acceptable range are each reported as such. |
| C-P3.4 | Names, version and acceptable range belong to the declaration. An oracle may report them, and a mismatch is refused; an oracle needs no byoo metadata. | rec 3; F-B6, F-B29; mission R-7 | An oracle stub reporting other names: refused at assembly. A stub reporting none: assembles unchanged. |
| C-P3.5 | An improvement rule is elementwise, directional (a declared weighting), inform only, or of the fourth form: a declared weighting, a declared positive coefficient and a declared positive scale, holding when the weighted change is at most minus the coefficient times the scale. A rule names metrics only in this declaration, where its weighting, coefficient and scale are declared; a rule that names an absent metric, or a rule of the fourth form without a positive coefficient and a positive scale, is refused. A change of zero is admitted under the elementwise and directional forms (an elementwise rule holds when no metric rises, and a directional rule when the weighted change does not rise) and refused under the fourth. A game may declare several rules, each with its own weighting, over one or more potentials (C-P3.8). An improvement rule is expressible and enforceable, and no game is required to declare one. | F-B6, F-B18; CA-17; mission G4; his ruling, 30 Dec 2026, 14:17 (2.2); the last sentence goes beyond option (a); his ruling, 31 Dec 2026, 09:51 (7.1, request 7's option (d)): the fourth form, which departs from mission G4's three settings by that ruling, and several rules; item 2, 31 Dec 2026, 08:32 (one or more potentials) | A weighting naming an absent metric, and a metric removed while a rule names it: each refused naming the rule. A one-metric directional rule assembles. A move whose weighted change is zero: admitted under the directional form, refused under the fourth; one whose change rises: refused under both. Under the fourth form with coefficient 0.5 and scale 2.0: weighted changes of -2.0 and -1.0 admitted, -0.75 refused. A rule of the fourth form with no coefficient, then with a scale of zero: each refused naming the rule. Two directional rules with different weightings in one declaration assemble. A game with metrics and no rule assembles. |
| C-P3.6 | V is never summed unless the declaration says so, and is computed only where the process calls for it. | F-B18; mission R-7 | With no declared weighting, no scalar is derived from V anywhere; with no action requiring an estimate, no call to an oracle stub occurs at run time outside assembly's one probe call. |
| C-P3.7 | The vector names no domain fact, no process element and no other part; a measure input name is its own, and C-K3 binds it. | F-B2; CA-4, CA-9; mission R-17 | Plant a domain kind in a metric: refused naming the part. Rescope the conditioning map alone: only the vector's version changes and no coupling is revised. |
| C-P3.8 | The contract requires no potential: a game's metrics need not make one. A game may provide one; where it does, it is a function from the metrics to the nonnegative reals. | mission G4; his ruling, 30 Dec 2026, 14:17 (2.1); "a game may provide one" goes beyond option (a) | A game with metrics and no potential assembles and runs. A potential a game provides, applied to the metric values of a batch of states, gives a nonnegative real for each; one that gives a negative value is not a potential. |

**Version.** 0.3.

**Revision 0.1 to 0.2 (30 Dec 2026, his ruling 14:17, 2.1 and 2.2).** C-P3.5 (2.2); C-P3.8 added (2.1).

**Revision 0.2 to 0.3 (31 Dec 2026, his ruling 09:51, 7.1).** C-P3.5: the fourth form, with its coefficient and scale declared in the vector, which departs from mission G4's three settings by that ruling (`MISSION-2.md` is cited, not edited); a change of zero refused under the fourth form only; several rules, each with its own weighting; the Interface and the Refusals follow. How a rule binds actions, universally or contextually, is C-K4's: that binding is his addition at 09:51, beyond request 7's four options.

**Rests on.** F-B1, F-B2, F-B6, F-B18, F-B29, F-B30, F-C3; LB1, LB9; CA-4, CA-9, CA-17; rec 1 (the vector a versioned declaration apart from the oracles); rec 3 (names, version and acceptable range in the declaration); rec 4 (the metric structure: vocabulary only).

**Refusals.** At assembly, conformance findings: a duplicate metric name; a missing acceptable range; a rule naming an absent metric; a rule of the fourth form without a positive coefficient and a positive scale; an oracle that breaks the interface or reports other names (C-B2 holds the check); a name of another part. The run-time types the declaration fixes the basis of, produced through C-B2 and C-K4: malformed measure output (length k, non-negative, finite), cannot be determined, code failure and improvement rule broken.

## C-P4 The base with the ledger slot

**Interface.**

- The part declares: the stores it names for its entries (the stores themselves, and their retention, are the custodian's); the triggers over the base's own events (refusals, check results, metric computations, authority results) with what is logged when each fires; its label. The triggers over process and domain events are C-K5 and C-K6's.
- The base requires: nothing logged but what the ledger slot says, except a declared deviation's event (C-P4.1); the ledger slot names the process and the domain only through those couplings, and no role.
- The base offers: the event and its envelope, built by the base with its predecessor's hash (LB10; C-B3), handed to the pipeline the custodian binds. The part declares no field of the envelope and no byte form (rec 5; item (b)).

**Invariants.**

| Id | Invariant | Trace | Test form |
|---|---|---|---|
| C-P4.1 | The base logs exactly what the ledger slot says, to the stores it names through the custodian's pipeline: nothing more, nothing less, except that a declared deviation is always logged, whether or not the ledger slot names a trigger for it (C-P2.7; F-B34). A ledger slot naming no store logs nothing else. | F-B31, F-B34; C-P2.7; mission G5, R-8, R-9 | Run one fixture under two ledger slot declarations: each log holds its own events and no others. An empty ledger slot writes nothing but the event of a deviation at a declared place, if the fixture makes one; under a ledger slot that names no trigger for it, that deviation is still logged. |
| C-P4.2 | The ledger slot names a process or domain event only through C-K5 or C-K6; it may name the base's own events directly. | F-B7; CA-5, CA-14; mission R-17 | A ledger slot trigger naming a process event kind directly: refused naming the ledger slot. A trigger on a refusal event: accepted. |
| C-P4.3 | **Moved to the custodian's tooling.** The base keeps no store, so retention and partitioning are not the base's. It was: each store the ledger slot names declares its retention; partitioning by time and case is fixed by the base. | his ruling, 30 Dec 2026, 14:35 (5.2); the ACE's reading (default 11) | None in the base; that the base keeps no store is C-B3.17's test. |
| C-P4.4 | The ledger slot cannot alter the envelope: attribution, schema version, predecessor's hash, content hash and provenance kind are the base's, and the byte form of the hash is not declared here. A ledger slot can neither name nor break a case's chain (C-B3.8). | F-B32, F-B34; CA-14; rec 5; item (b); his ruling, 30 Dec 2026, 14:35 (5.1) | The declaration form has no envelope field; one planted is refused. Each event of a fixture run carries every envelope field whatever the ledger slot says. A ledger slot that declares a link or a hash: refused naming the ledger slot. |
| C-P4.5 | The ledger slot names no role, no metric and no other part, and conditions no trigger on a role. | F-B2; `coupling-analysis.md` 2.2; mission R-17 | Plant a role condition and a metric name in a trigger: each refused naming the part. |
| C-P4.6 | The ledger slot only writes: no part of a rig's working state is rebuilt from the log. | F-B28, F-B33; mission R-9 | Run a long log: working-state size and response time stay flat. A ledger slot declaring a read-back is refused. |

**Version.** 0.3.

**Revision 0.2 to 0.3 (30 Dec 2026, his rulings 14:35, 5.1 and 5.2).** C-P4.4 (5.1: the predecessor's hash is the base's); C-P4.1 and Interface (5.2: the pipeline); C-P4.3 moved to the custodian (5.2).

**Rests on.** F-B2, F-B7, F-B28, F-B31 to F-B35, F-C4, F-I8; LB10; CA-5, CA-14; rec 5 (the logging form: as far as the declaration goes; the envelope is C-B3's); item (b).

**Refusals.** At assembly, conformance findings: a process or domain event named directly; an envelope field in the declaration; a role, metric or part name. A failing pipeline has no type yet (`README.md` section 5; C-B3).

## C-P5 The base with the roles slot

**Interface.**

- The part declares: the roles, at least one; the mapping from the authority's claims or groups to those roles; its label.
- The base requires: the mapping is the only identity-related thing byoo holds; no identity, no assignment, no credential is kept.
- The base offers: the role check (LB11), a lookup of (role, action, stage) over C-K1, and the typed authority interface (C-B4). The grants are C-K1's. Roles are bound for one call; whether one call may hold more than one active role is point 2, C-B4's.

**Invariants.**

| Id | Invariant | Trace | Test form |
|---|---|---|---|
| C-P5.1 | A roles slot holds at least one role; role names are unique. | F-C5; F-B1; mission G9, R-1 | No role, and a repeated role name: each refused. One role assembles. |
| C-P5.2 | The part holds the roles and the claims-or-groups mapping and nothing else: no identity, no assignment, no credential; no persistent session. | F-B36; mission G9, R-16; rec 7 | Run calls under two identities: afterward the rig holds neither. The declaration form has no field for an identity or an assignment. |
| C-P5.3 | A mapping names only declared roles. A verified identity whose claims map to no declared role is bound to no role, and an action by it is refused as not permissible to the role. | item (a); F-B20; mission R-16; rec 7 | A mapping to an undeclared role: refused at assembly. A stub authority returning unmapped claims: the action is refused with that type. The interface form is C-B4's. |
| C-P5.4 | The roles slot allows an action when C-K1 grants it to one of the actor's roles at the case's stage, and depends on those roles, the action's name and the case's stage only, and on nothing of the state of play. | F-B14; mission R-16, R-4; rec 7; CA-25; his ruling, 30 Dec 2026, 13:10 (1.4) | Run the role check with the state check stubbed to allow, then to refuse: same result. Vary the roles alone, the stage alone and the state of play alone: the first two move the role check where a grant names them, the third does not, and none moves the state check's own result. |
| C-P5.5 | The part has no hierarchy, constraint, attribute or delegation, and nothing that reads the case's history; those are future scope. The case's stage is its position, not its history. | F-B38; CA-15, CA-16; mission G9; his ruling, 30 Dec 2026, 13:10 (1.4) | The declaration form has none of them; a hierarchy field planted is refused. A grant conditioned on case state other than its stage is refused (C-K1). |
| C-P5.6 | The roles slot names no process action, domain kind or metric, and no other part: only C-K1 joins it to the process. | F-B2; `coupling-analysis.md` 2.1 (the pairs that do not meet); mission R-17 | Plant an action name in a role: refused naming the part. A coupling joining the roles slot to the domain, metric vector or ledger slot is refused. |

**Version.** 0.2.

**Revision 0.1 to 0.2 (30 Dec 2026, his ruling 13:10, 1.4).** Interface; C-P5.4, C-P5.5; Rests on (rec 7).

**Rests on.** F-B1, F-B2, F-B12, F-B14, F-B20, F-B36 to F-B38, F-C5, F-C7; LB11; CA-6, CA-7, CA-15, CA-16; rec 7 (core role-based access control as a lookup of (role, action, stage) over the role–process coupling; claims or groups mapped to roles by the game); item (a) (the identity with no role).

**Refusals.** At assembly, conformance findings: no role; a repeated role; a mapping to an undeclared role; a hierarchy, constraint, attribute or delegation field; a name of another part. At run time: not permissible to the role. Credential not verified and authority unreachable (cannot be determined) arise at the authority interface (C-B4) and are listed here because they end an action before this part's check runs.

## C-P6 The base with the playbook slot

**Interface.**

- The part declares: a playbook, a collection of plays, empty by default; for each play its text, its address (a role and a stage, each optional) and, where given, whether it worked (yes, no or cannot be determined); its label.
- The base requires: one playbook per game; a nonempty text for each play; an address that names only roles the roles slot declares (C-P5) and stages the rules declare (C-P2), and copies neither. A play names no action, domain kind, metric, ledger trigger or condition of the state of play.
- The base offers: the plays to the listing (C-B5.3), and nothing else: it does not choose, rank, run or enforce a play.

**Invariants.**

| Id | Invariant | Trace | Test form |
|---|---|---|---|
| C-P6.1 | A game has one playbook, a collection of plays, empty by default. A game with no playbook runs as one with an empty playbook. | mission R-4; his ruling, 30 Dec 2026, 14:17 (3.1) | A bare game, a game with an empty playbook and a game with one play each assemble; the first two run alike. |
| C-P6.2 | A play is a text, an address and, where given, whether it worked. The text is nonempty; the base checks that and nothing else of it. | his ruling, 30 Dec 2026, 14:17 (3.1) | A play with an empty text is refused naming the playbook. Two plays with different texts, alike in all else, assemble and are listed alike. |
| C-P6.3 | A play's text gives a recommended course of action, how to assess or interpret it, and when it has run its course. It is for the player to read; the base reads none of it. | his ruling, 30 Dec 2026, 14:17 (3.1); mission R-5 | Vary the wording of a play's text alone, keeping it nonempty: the listing and every move's result are unchanged. |
| C-P6.4 | Whether a play worked, where given, is yes, no or cannot be determined, none read as another. The base reads none of it and keeps no record of whether a play worked; a play with none given is not a play that failed. The declaration admits no fourth value. | his ruling, 30 Dec 2026, 14:17 (3.1); the ACE's reading (default 4) | Plays with each of the three values and with none are listed alike, in declared order. A fourth value planted is refused naming the playbook. The ledger slot and the event kinds hold no field for whether a play worked. |
| C-P6.5 | A play addresses a situation by role and stage, each optional: with no role it is for every role, with no stage for every stage. A play names only a role the roles slot declares and a stage the rules declare (C-P5, C-P2); an undeclared name is refused at assembly as a conformance finding naming the playbook and the fault. | his ruling, 30 Dec 2026, 14:17 (3.1); F-B1; the ACE's reading (default 1) | A play naming an undeclared role, and one naming an undeclared stage: each refused. A play with a declared role only, a declared stage only, both and neither: each assembles. |
| C-P6.6 | Coverage need not be complete, and a situation may have several plays. The base requires a play at no address and limits no address to one. | his ruling, 30 Dec 2026, 14:17 (3.1) | A game with a play at one address and none at another assembles. Two plays at one address assemble, and both are kept in declared order. |
| C-P6.7 | A play is guidance, not rules: no play is an input to admissibility (C-P2.6) or to the role check (C-P5.4), and the base enforces nothing from one. | the glossary's *playbook*; mission R-5; F-B12 | Run one fixture with its playbook and with every play removed: each move gets the same result, check by check. |
| C-P6.8 | The playbook names no action, domain kind, metric, ledger trigger or condition of the state of play, and no other part. A play's address holds names only; joining them to the roles and the rules is the base's assembly check (LB2), and adds no coupling. | F-B2; CA-3; mission R-17 | Plant an action name, a metric name and a condition in a play: each refused naming the playbook. No coupling is needed for the address to assemble. |

**Version.** 0.1.

**Rests on.** F-B1, F-B2, F-B12, F-B21; LB2, LB13; CA-3; mission R-4, R-5, R-17; his ruling, 30 Dec 2026, 14:17 (3.1). C-P2 (stages) and C-P5 (roles) are cited for the address's two names; C-B5.3 is where the listing returns the plays.

**Refusals.** At assembly, conformance findings: an empty text; a role or stage the game does not declare; a value of whether it worked outside the three; a name of an action, domain kind, metric, ledger trigger or condition. None at run time: a play is never a reason to refuse a move.
