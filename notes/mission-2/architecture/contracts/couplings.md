# Interface contracts: the six couplings, the game-level matrix and the coupling slot

| | |
|---|---|
| **Status** | WP14 unit U2 (deliverable D-3 of `work-packages/WP14-scope-of-work.md`; serves WP14 G1), under mission D-3. The version of each contract is its Version line; a proposal for the chief engineer's architecture review at M5. |
| **Contracts** | C-K1 role–process, C-K2 process–domain with what each stage and step may write, C-K3 domain–metric, C-K4 process–metric, C-K5 process–ledger, C-K6 domain–ledger; then the game-level matrix and its four checks (WP14 R-5); then C-K7, the coupling slot, the glossary's coupling, which is not one of the six (C-K7.8). The form, the version rule, the change rule and the refusal types are in `README.md` of this folder; the five parts are `parts.md`'s (C-P1 to C-P5). |
| **Not here** | The outside bindings (C-B1 to C-B4, `bindings.md`), the MCP and command-line adapter and the action contract with the order of checks at action time (C-B5, `adapter.md`), and the fit check. Each is cited by id. |

**How to read it.** Each contract has the five fields of `README.md` section 2. In an invariant table the last column is the test form. "Assembly" is the base's check of a game (LB2); every refusal there is a conformance finding naming the coupling and the fault (F-B1). A coupling names the two parts it joins, by name, and nothing else (F-B2, mission R-17); the part-side declaration of each is in `parts.md`, and the base's evaluation is in LB2, LB8 and the block each row of `logical.md` 1.3 names.

## 1. Clauses shared by the six couplings, and open point 5

The six couplings share one evaluator and one validity rule (LB2). Four clauses hold for each of them; each contract's last invariant says so, and its test form is these tests run on that coupling's fixture.

| Id | Clause | Trace | Test form |
|---|---|---|---|
| K-S1 | A coupling carries a label of its own, a name and a comparable version, read once at assembly. It records no version of the parts it joins: compatibility is by names, which assembly checks, and the versions in force of the parts and of the coupling are recorded together with what runs under them. | LB1; F-B3, F-B35; CA-9; CA 6 question 4; mission G4, R-7, R-17 | Rescope the metric vector to a new version with every coupling text unchanged: the game assembles and the record states each version in force. A coupling declaration with a field for a part's version is refused. A coupling without a name or with a version that cannot be compared is refused. |
| K-S2 | Every coupling is checked by one rule: both parts it names exist, every name it uses is declared by the part it belongs to, and a malformed declaration is refused when it is read. | LB2; F-B1, F-B2, F-B8; CA-1 | For each coupling, plant in turn a missing part, a name the part does not declare, and a malformed entry: each is refused as a conformance finding naming the coupling, the check and the declared names, never the offending value (LR-6). |
| K-S3 | A coupling binds nothing outside and assumes no representation, MCP or command-line adapter or local store; replacing an outside binding of a part leaves it unchanged. | F-B3, F-B4, F-B27; CA-23; mission R-17 | The swap test: replace a domain adapter, an oracle, the ledger's pipeline or the authority by a stub meeting its interface (C-B1 to C-B4): every coupling text is unchanged and the same checks pass. |
| K-S4 | A coupling belongs to its game. Two games that share both parts may reuse a declaration as any data is reused, but the base holds no concept of sharing one. | CA 6 question 4; F-B2; mission R-14; direction 57 | Two games reusing one coupling declaration assemble separately; a game declaration that refers to another game's coupling, rather than holding its own, is refused. |

**Open point 5, whether a coupling's label records the versions of the parts it was written against: verdict, no (K-S1).** Reason: a rescope of the metric vector is a new version with no code change (C-P3.1, mission G4), and a coupling that recorded the vector's version would be revised on every rescope, which is what CA-9 moved the conditioning map into the vector to avoid. The record F-B35 asks for already holds each version in force, so what ran under which parts is readable without a field in the coupling. Where a part's names change, assembly refuses the coupling that still uses the old name (K-S2). What would reopen it: a need to refuse a coupling written against a part version that no name check can see, none of which the catalogue shows.

## C-K1 Role–process coupling

**Interface.**

- The coupling declares: the grants of actions to roles. Each grant names an action of the rules and may name a role of the roles slot and a stage of the rules; a grant with no role holds for every declared role, and one with no stage holds at every stage. It also names, for each place where the process allows a deviation and for the confirm step of an AICC loop, the roles that may take it (F-C6, LB5, LB6).
- The base requires: the coupling in every game, naming the roles slot and the rules only.
- The base offers: the role check (LB11) as a lookup of (role, action, stage) over these grants, run in LB8; the actor's roles come from the authority (C-B4) and are mapped by C-P5. The role check's independence of the state check is C-P5.4 and C-P2.6; the order of checks is C-B5's.

**Invariants.**

| Id | Invariant | Trace | Test form |
|---|---|---|---|
| C-K1.1 | The coupling joins the roles slot and the rules, names both, and names nothing else but a grant's stage: no domain kind, metric, ledger trigger or state. | F-B2; CA-7; mission R-17; his ruling, 30 Dec 2026, 13:10 (1.4) | Plant a domain kind, a metric name and a state in a grant in turn: each is refused naming the coupling. A grant naming a stage of the rules is accepted. |
| C-K1.2 | Every game holds this coupling. | Matrix row 2-5 ("always"); F-B2, F-C7; CA-13 | Delete it from a fixture game: assembly refuses it, naming the pair roles slot and rules. |
| C-K1.3 | A grant names a declared action, and may name a declared role and a declared stage. A grant with no role holds for every declared role; one with no stage holds at every stage. A grant naming an undeclared role, action or stage is refused. A grant only allows: the coupling holds no denial, condition or hierarchy. | F-C7, F-B38; CA-7; mission G9; his ruling, 30 Dec 2026, 13:10 (1.4) | A grant to an undeclared role, one to an undeclared action and one at an undeclared stage: each refused naming it. A denial or a hierarchy field planted: refused. A grant with no role, and one with no stage, each assemble. |
| C-K1.4 | A grant is keyed by the action's name and may name a stage, so permission reads the case's stage. It names no step, status, observed state, parameter, estimate or case history. (Reverses the earlier reading that a grant names no stage.) | F-B14; CA-16; `logical.md` CN-28; mission R-4, R-16; his ruling, 30 Dec 2026, 13:10 (1.4) | Plant each of a step, a status, an observed state, a parameter, an estimate and a case history in a grant in turn: refused. Run one action at every stage with the actor's roles fixed: a grant naming one stage allows it there and refuses it at the others; a grant naming no stage allows it at every stage. Change the state of play alone: the role check's result does not change. |
| C-K1.5 | The coupling allows an action when it grants the action, at the case's stage, to at least one of the actor's roles; a grant with no role counts for every declared role. An actor with no role (an identity the roles slot maps to none), or whose roles hold no grant for the action at that stage, is refused as not permissible to the role, and with no other type, even where a grant names no role. | F-B14, F-B20; item (a); mission R-16; C-P5.3; his ruling, 30 Dec 2026, 13:10 (1.4); the ACE's reading (default 9) | Grant action a to role r1 at stage s1. Actor with {r1, r2} at s1: allowed; at s2: refused. {r2}: refused. {}: refused with the same type. Grant action b with no role: every declared role is allowed it; an actor mapped to no role is refused. |
| C-K1.6 | Every place the process declares for a deviation, and every confirm step of an AICC loop, has at least one role granted here. A place with none is refused at assembly. The process itself names no role (C-P2.4, C-P2.7). | F-C6, F-B34; LB5, LB6; CA-3; mission R-8 | A deviation place and a confirm step with no grant: each refused naming it. With a grant: assembles, and an actor holding the role deviates (C-P2.7) while an actor without it is refused as not permissible to the role. |
| C-K1.7 | There is no separate permission to read. A read is limited only by declaring it as an action of the process and granting it here. Whether the operations interface routes every read through an action is open point 3 (C-B5). | CA 6 question 1; F-B14; mission G9 | The declaration form has no read-permission field. Declare a read as an action granted to r1 only: a role r2 is refused it as not permissible to the role. |
| C-K1.8 | The shared clauses K-S1 to K-S4 hold for this coupling. | Section 1 | The tests of section 1 on a fixture holding this coupling. |

**Version.** 0.2.

**Revision 0.1 to 0.2 (30 Dec 2026, his ruling 13:10, 1.4).** Interface; C-K1.1, C-K1.3, C-K1.4 (reversed), C-K1.5; Rests on (rec 7); Refusals (an undeclared stage).

**Rests on.** F-B2, F-B12, F-B14, F-B20, F-B34, F-B38, F-C6, F-C7; LB5, LB6, LB11; CA-3, CA-7, CA-15, CA-16, CA-25; rec 7 (core role-based access control as a lookup of (role, action) over this coupling, now with the case's stage); rec 1 (the confirm step of an AICC loop); item (a) (the identity with no role); K-S1 to K-S4.

**Refusals.** At assembly, conformance findings: a missing coupling; a grant naming an undeclared role or action; a grant naming an undeclared stage; a name of a domain kind, metric, trigger or state; a denial, condition or hierarchy; a deviation place or confirm step with no grant. At run time: not permissible to the role. Credential not verified and authority unreachable arise before the check (C-B4, C-B5). The gap in F-C6: how a grant names a deviation place is not fixed by WP13; C-K1.6 requires only that a role is granted and leaves the form of the grant to phase 3.

## C-K2 Process–domain coupling, with what each stage and step may write

**Interface.**

- The coupling declares: for each named condition of the process, which kinds of fact of the world model it observes; and for each stage and each step, which kinds of fact an action there may write (mission D-3, F-C8). It names the process's conditions, stages and steps and the domain's kinds and, for an action, the name of its move update (C-P1.9), and nothing else. It holds no strictness that varies with process state and no wording for presentation.
- The base requires: the coupling in every game where the process names a condition or declares a write.
- The base offers: the state check's first stage reads the observed state through these declarations (LB6, LB8, LB12; CA-26), each observation carrying its source and time (F-B22); a write beyond the declared scope is refused. The adapter side is C-B1; the order of checks and actuation, with the stale test, are C-B5's.

**Invariants.**

| Id | Invariant | Trace | Test form |
|---|---|---|---|
| C-K2.1 | The coupling joins the rules and the world model, names both, and names nothing else: no role, metric or ledger trigger. | F-B2; CA-8; mission R-17 | Plant a role name, a metric name and a trigger in an entry in turn: each refused naming the coupling. |
| C-K2.2 | The coupling is present when the process names a condition or declares a write. Without it such a game is refused. | Matrix row 1-2; F-B2, F-C8; CA-13 | A fixture with a named condition and no coupling: refused naming the pair. A fixture whose process names no condition and declares no write assembles without it. |
| C-K2.3 | Each condition the process names has the kinds it observes declared here, each a declared kind of the world model. A condition with none, or naming an undeclared kind, is refused. A condition may also read the move's parameters and the posterior value of a kind (C-P2.6). A condition may also declare that it reads a forecast of named kinds over an interval, and no forecast runs otherwise (C-P1.11). The process defines no condition (C-P2.5). A condition reads as met, unmet or cannot be determined from the kinds it observes, and a condition that cannot be determined may carry a reason: an unknown fact, or an answer malformed or failed; where a coupling of the slot answers it (C-K7), the coupling's failure reads as its own type, never as cannot be determined (C-K7.5); where the reading needs a computation (a coverage, a count, a level's criteria), the kind observed is a derived kind (C-P1.8), so no condition's definition is left unplaced. A move whose update gives a fact a value of the wrong shape for its kind (the shape C-P1 declares, C-P1.13) is refused as not admissible; where an observation gave a fact such a value, a condition that reads it reads as cannot be determined with that reason; each names the fact and the shape found, never the value. | F-C2, F-C8, F-B16; CA-8; C-P1.8; LR-6; mission R-4; his ruling, 30 Dec 2026, 13:10 (1.3); his ruling, 31 Dec 2026, 07:57, confirmed 08:09 (6.1 (c)); his ruling, 31 Dec 2026, 09:51 (C-B2.5 followed) | A named condition with no entry: refused naming it. An entry naming a kind the world model lacks: refused naming the kind. A condition over a derived kind with a stub: reads met, unmet and cannot be determined. A condition that cannot be determined with a reason, and one with none: each is accepted, and the reason is carried to the check's result. A condition a coupling stub answers, the stub raising, then answering outside its schema: reads as code failure, then malformed answer, never cannot be determined. A condition declaring a forecast: the forecast is on that check's reads. One that declares none: no forecast runs. A move whose update writes a value of the wrong shape: refused not admissible, naming the fact and the shape found and not the value. An observation of a value of the wrong shape: a condition reading it reads cannot be determined with that reason. A value of the right shape: as before. |
| C-K2.4 | A gate on observed state (zero, coverage, closure) is a MUST guard on a named condition declared here, and depends on no estimated metric. | F-B16; L1 (CA 5); mission R-4, R-7, G4 | A MUST guard on a condition whose observed fact breaks it: refused as not admissible. An entry that names a metric or an estimate: refused. An acceptable-range gate is a gate over a derived kind (C-P1.8, C-K2.3; `fit-check.md` point 9); an entry that names a metric or an estimate is still refused. |
| C-K2.5 | Each stage and each step declares the kinds of fact an action there may write. A stage or step with no declaration may write nothing. An action names the move update of the world model (C-P1.9) that it applies, or none; the kinds that update writes lie within the stage's and the step's scope. | Mission D-3; F-B17, F-C8; mission R-5; his ruling, 30 Dec 2026, 13:33 (1.1) | In a stage with no declaration, an action that writes any kind is refused as not admissible. With a declared kind, a write of that kind is admitted (subject to the other checks) and a write of another kind is refused as not admissible. An action naming an update that writes a kind outside its step's scope: refused at assembly naming the step. An action naming an undeclared update: refused naming it. |
| C-K2.6 | A kind named in a write scope is a kind whose declared write the world model holds (C-P1.3); a scope cannot widen what the world model declares. Both the stage and the step must allow a write: a step's scope naming a kind outside its stage's scope is refused at assembly (a reading of F-B17: both declare). | F-B17, F-B24; CA-8; C-P1.3 | A scope naming a kind the world model declares as read or observation only: refused naming the kind. A step naming a kind its stage does not: refused naming the step. |
| C-K2.7 | An action's write scope is its stage's and step's, which is its affordance as the process declares it. The write check reads the action's declared writes (the kinds its update writes, C-K2.5) and the case's position, and never the actor or the roles. | F-B13, F-B17; CA 4 (the inputs under F-B13); mission R-4, R-16; his ruling, 30 Dec 2026, 13:33 (1.1) | Vary the actor with the case, the action and its parameters fixed: the write check's result does not change. Vary the stage alone: only the declared scope changes it. |
| C-K2.8 | A system of record that cannot say what a condition observes makes the condition cannot be determined. It is never read as met or as broken, and it may carry the reason it cannot say, which the refusal or the warning names (C-P2.5). | F-I7, F-B20; CA 4 (state check types); mission R-5; his ruling, 30 Dec 2026, 13:10 (1.3) | A stub adapter that cannot say, under a MUST guard: the action is refused as cannot be determined, with no other type, and the refusal is not a guard failure. Two stubs that cannot say for different reasons: two refusals, each naming its reason. A stub that gives no reason: the refusal names none. |
| C-K2.9 | The coupling declares what a condition observes and what a stage or step may write, and nothing more: no ladder of strictness by process state, no wording. | CA preamble (direction 56); F-C8; direction 57 | A field for a threshold from a status, or for presentation text, planted in an entry: refused. Strictness by state is carried as one condition per level over a derived kind (C-K2.3, C-P1.8); the coupling holds no ladder (`fit-check.md` point 10). |
| C-K2.10 | The shared clauses K-S1 to K-S4 hold for this coupling. | Section 1 | The tests of section 1 on a fixture holding this coupling. |

**Version.** 0.6.

**Revision 0.2 to 0.3 (30 Dec 2026, his rulings of 13:10 and 13:33).** C-K2.3, C-K2.8 (1.3); C-K2.3, C-K2.5, C-K2.7 (1.1); C-K2.3 (1.2: the parameters and the posterior a condition may read); Interface; Refusals (an action's move update).

**Revision 0.3 to 0.4 (30 Dec 2026, his ruling 14:30, 4.4).** Refusals (stale is a move's final state, no refusal); C-K2.5 (*admitted* for the decision).

**Revision 0.4 to 0.5 (31 Dec 2026, his ruling 07:57, confirmed 08:09, 6.1 (c)).** C-K2.3 (the check of a value's shape and the reading of an observed one); Refusals.

**Revision 0.5 to 0.6 (31 Dec 2026, his ruling 09:51, C-B2.5 followed).** C-K2.3 (where a coupling answers a condition, its failure reads as its own type, not as cannot be determined with a reason, C-K7.5); Refusals.

**Rests on.** F-B2, F-B13, F-B16, F-B17, F-B19, F-B20, F-B22, F-B24, F-C2, F-C8, F-I7; LB6, LB8, LB12; CA-8, CA-26; L1; rec 1 (stages, and steps inside them, as the places a scope is declared); rec 2 (observation with source and time; the adapter interface itself is C-B1's); rec 4 (the read dependency and writable kinds of a transition: vocabulary only, through `terms.md`); K-S1 to K-S4.

**Refusals.** At assembly, conformance findings: a missing coupling; a condition with no entry; an undeclared kind; a scope that widens the domain's declaration or a step's scope outside its stage's; an action naming an undeclared move update, or one that writes a kind outside its stage's or step's scope; a name of a role, metric or trigger; a strictness or wording field. At run time: not admissible (a MUST or MUST NOT broken, a write beyond scope, a value of the wrong shape given by a move's update); cannot be determined (a system of record that cannot say, a condition reading a value of the wrong shape an observation gave). Not afforded is the process's (C-P2.8). A stale move (a final state, no refusal, C-B5.25) arises at actuation (C-B1, C-B5). Where a coupling answers a condition, its malformed answer and code failure arise in C-K7 (C-K2.3, C-K7.5).

## C-K3 Domain–metric coupling

**Interface.**

- The coupling declares: for each metric's oracle, which domain state each of its measure input names is bound to, as kinds of fact of the world model. It names the vector's measure input names and the domain's kinds, and nothing else (CA-9).
- The base requires: the coupling in every game whose vector holds a metric.
- The base offers: from these bindings the base reads the state (LB12) and gives the oracle a batch of states (LB9); the oracle holds no binding to a system of record. The conditioning map is not here; it is in the vector's declaration (C-P3.1). The oracle side is C-B2; which actions need an estimate is C-K4.

**Invariants.**

| Id | Invariant | Trace | Test form |
|---|---|---|---|
| C-K3.1 | The coupling joins the world model and the metric vector, names both, and names nothing else: no role, stage, action or trigger. | F-B2; CA-9; mission R-17 | Plant a stage name and an action name in an entry in turn: each refused naming the coupling. |
| C-K3.2 | The coupling is present when the vector holds a metric. A game with a metric and no coupling is refused; a vector with no metric needs none. | Matrix row 1-3; F-C9; CA-13; mission R-1 | A fixture with one metric and no coupling: refused naming the pair. An empty vector and no coupling: assembles. |
| C-K3.3 | Every measure input name a metric declares is bound to domain kinds here. An input with no binding, a binding to a name the vector does not declare, and a binding to an undeclared kind are each refused. | F-C9; CA-9; C-P3.7; mission R-7 | Remove one binding, then add a binding for a name no metric declares, then a binding to an unknown kind: each refused naming the input or kind. |
| C-K3.4 | The coupling binds state to inputs and holds no transform, acceptable range, rule or metric definition. A rescope of the vector's conditioning map, acceptable ranges or rules revises the vector alone. | CA-9; C-P3.1, C-P3.7; mission G4 | Plant a transform and an acceptable range in an entry: refused. Rescope the map alone: the vector's version changes, this coupling's text does not, and the game assembles. |
| C-K3.5 | The oracle receives its states from the base only, by these bindings. The coupling gives it no handle to a system of record, and no part's code calls another's. | F-B29, F-B3; CA-20; mission R-17 | An oracle stub that records what it is given receives states of the bound shape and nothing else; replacing the adapter (C-B1) changes the states' source and not the oracle or the coupling. |
| C-K3.6 | One binding serves both the state now and the state as if one proposed action had been actuated (the estimate, F-B18). The coupling names kinds only and has no second form for a hypothetical state. | F-B18, F-B25; LB12; CA-28; mission R-7 | A stub adapter returns the current state and the state as if the action had been actuated: the oracle receives each in the bound shape from the same entry. |
| C-K3.7 | The state handed to an oracle carries each fact's source and time, and a derived fact its inputs. | F-B22; mission R-6, G3 | An observed fact without source or time, in a stub adapter's output: refused as a conformance finding at the base's intake of the state, naming the kind. |
| C-K3.8 | The shared clauses K-S1 to K-S4 hold for this coupling. | Section 1 | The tests of section 1 on a fixture holding this coupling. |

**Version.** 0.3.

**Revision 0.2 to 0.3 (30 Dec 2026, his ruling 14:30, 4.4).** Refusals (stale is a move's final state, no refusal).

**Rests on.** F-B2, F-B3, F-B18, F-B22, F-B25, F-B29, F-C9; LB9, LB12; CA-9, CA-20, CA-28; rec 1 (the vector a versioned declaration apart from the oracles, holding the conditioning map); rec 3 (measure input names, with names, version and acceptable range, in the vector's declaration); rec 2 (observation and the state as if an action had been actuated; the adapter interface is C-B1's); K-S1 to K-S4. The vector holds one metric per level of the ladder and the level never enters an oracle (C-B2.7, C-K3.1); which metric is foregrounded is a reading of the case position (`fit-check.md` point 10).

**Refusals.** At assembly, conformance findings: a missing coupling; an input with no binding; a binding to an undeclared name or kind; a transform or acceptable range in an entry; a name of another part. At run time through the base's intake: a conformance finding for state that lacks source or time. Malformed measure output and cannot be determined arise at the oracle (C-B2, C-K4); a stale move (a final state, no refusal, C-B5.25) arises at actuation (C-B5).

## C-K4 Process–metric coupling

**Interface.**

- The coupling declares which improvement rules bind which actions, each rule by name and one the vector declares (C-P3.5's four forms). A rule is bound universally, to every action the rules declare, with no entry for each action; or contextually, to the actions whose entries name it, each entry naming one action and one or more rules. A rule judges moves only: a read declared as an action (C-B5.5, C-K1.7) is a query, not a move (glossary *move*), so no rule, universal or contextual, binds it. It names actions and rules, never a metric (CA-17).
- The base requires: the coupling in every game whose vector holds a metric; it may bind no action.
- The base offers: where a rule binds an action, the estimate of the change in V for the one proposed action before actuation, and each of the action's rules applied to it: its contextual rules and every universal one (LB8, LB9; F-B18); the estimate is the state check's second stage (CA-28). Where an estimate runs relative to the other checks is C-B5's; in the canonical sequence it runs in a request's resolution (E-8 of the sequencing engine's design, in the Mission 3 design record). An improvement rule, universal or contextual, is not one of the sequencing rules the ledger slot declares there.

**Invariants.**

| Id | Invariant | Trace | Test form |
|---|---|---|---|
| C-K4.1 | The coupling joins the rules and the metric vector, names both, and names nothing else: no role, domain kind or ledger trigger. | F-B2; CA-10; mission R-17 | Plant a role name and a domain kind in an entry in turn: each refused naming the coupling. |
| C-K4.2 | The coupling is present when the vector holds a metric, and may bind no action. A game with a metric and no coupling is refused; one with an empty vector needs none. | Matrix row 2-3; F-C10; CA-13 | A fixture with a metric and no coupling: refused naming the pair. The coupling with no entry and no universal rule: assembles and no estimate is ever computed. |
| C-K4.3 | Each entry names an action the process declares and one or more rules the vector declares, and each universal rule is one the vector declares; an undeclared action or rule is refused. Each rule is of one of C-P3.5's four forms: the fourth departs from mission G4's three settings by his ruling, and the coupling adds no fifth. A rule declared universal and also named in an entry is refused naming it. | F-C10, F-B18; CA-10; mission G4, R-7; his ruling, 31 Dec 2026, 09:51 (7.1): the fourth form and several rules (request 7's option (d)), and universal or contextual binding, his addition beyond request 7's four options; the ACE's reading, 31 Dec 2026, 10:07 (moves only) | An entry naming an undeclared action, then an undeclared rule, then a rule outside the four forms, and a universal rule the vector does not declare: each refused naming it. An entry naming two declared rules for one action, and a universal rule with no entry: each assembles. A rule declared universal and named in an entry: refused naming it. |
| C-K4.4 | The coupling names rules and never a metric, a weighting, a coefficient, a scale or a switch; each lives in the vector (C-P3.5). | CA-17; F-B6; mission R-17; his ruling, 31 Dec 2026, 09:51 (7.1); his ruling, 31 Dec 2026, 15:47 (Q3), as the ACE read it (the switches declared with the rule) | A metric name, then a coefficient, then a switch, planted in an entry: each refused. Rescope the vector's metrics: this coupling's text is unchanged. |
| C-K4.5 | An action that no rule binds (no entry names it and no rule is universal) is estimated by nothing: no oracle is called for it. A universal rule binds every action whose call is a move, so the estimate runs at each act whose state check's first stage allows (C-B5.7, C-B5.10), and for a listing as `adapter.md`'s settled point 14 says; one estimate serves all of an action's rules. | F-B18; C-P3.6; mission R-7; his ruling, 31 Dec 2026, 09:51 (7.1, universal binding) | An oracle stub counts calls. With no universal rule: running an action no entry names adds none; running a named action adds the calls the estimate needs. With a universal rule and no entry: running any action adds them. An action with two rules adds the calls of one estimate. A read declared as an action, with a universal rule: no oracle call. |
| C-K4.6 | Whether an action needs an estimate, and under which rules, is a fact of the action, or of the game for a universal rule, and never of the actor. | F-B13, F-B14; CA 4 (the inputs of the estimate); mission R-4, R-16 | Run a named action, then an action bound only by a universal rule, as two actors: the requirement and the rules are the same. |
| C-K4.7 | A move is admitted by its estimate only if each of its action's rules holds: it is refused as improvement rule broken when the estimate fails any of them that is elementwise, directional or of the fourth form, and the refusal names each rule broken; under inform only the estimate is shown and never refuses. A change of zero is admitted under the elementwise and directional forms, as C-P3.5 says (the rule holds when no metric rises, or the weighted change does not rise), and refused under the fourth. | F-B18, F-B20; mission G4, R-5, R-7; his ruling, 30 Dec 2026, 14:17 (2.2); his ruling, 31 Dec 2026, 09:51 (7.1) | Oracle stubs that raise a metric and lower it: elementwise refuses the first and allows the second; directional refuses when the weighted sum rises; inform only allows both. A stub that leaves every metric unchanged: allowed under the elementwise, directional and inform-only forms, refused under the fourth. Two directional rules on one action over two weightings: a stub lowering one weighted sum and raising the other is refused naming the second rule; one lowering both is allowed. A universal rule beside an action's contextual rule: the move is refused when either fails, naming it. |
| C-K4.8 | The coupling declares no gate on an estimated metric within its acceptable range. The gate is a C-K2.4 gate over a derived kind (C-P1.8; open point 9), and a setting for it is the chief engineer's at M5, for the reasons of `fit-check.md` point 9; C-P3.5's fourth form is not that gate. | CA 5; WP14 default 6; open point 9; mission G4 | An entry with an acceptable-range condition: refused. The recast is tested as a C-K2.4 gate. |
| C-K4.9 | The shared clauses K-S1 to K-S4 hold for this coupling. | Section 1 | The tests of section 1 on a fixture holding this coupling. |

**Version.** 0.5.

**Revision 0.2 to 0.3 (30 Dec 2026, his ruling 14:17, 2.2).** C-K4.7.

**Revision 0.3 to 0.4 (31 Dec 2026, his ruling 09:51, 7.1).** Interface; C-K4.2 to C-K4.8: several rules for one action, the move admitted only if each holds and each broken one named; C-P3.5's fourth form, which departs from mission G4's three settings by that ruling (`MISSION-2.md` is cited, not edited); a rule bound universally, to every action, or contextually, to the actions its entries name, both declarable, which is his addition at 09:51, beyond request 7's four options; and C-K4's Interface (a rule judges moves only; the ACE's reading, 10:07) and C-K4.3 (one binding per rule). The cross-reference to the sequencing engine's E-8.

**Revision 0.4 to 0.5 (31 Dec 2026, his ruling 15:47, Q3, as the ACE read it; his review pending).** C-K4.4: a fourth-form rule's two switches live in the vector, never in the coupling (`work-packages/WP30-U11-trace.md`).

**Rests on.** F-B2, F-B6, F-B13, F-B14, F-B18, F-B20, F-C10; LB8, LB9; CA-10, CA-17, CA-28; rec 1 (the vector a versioned declaration holding the rules); rec 3 (measure output as declared); K-S1 to K-S4. Open point 9 (the acceptable-range gate) and point 14 (the cost of the estimate across a listing) are the fit check's and phase 3's.

**Refusals.** At assembly, conformance findings: a missing coupling; an undeclared action or rule, in an entry or as a universal rule; a rule both universal and in an entry; a rule outside the four forms; a metric or acceptable range in an entry; a name of another part. At run time: improvement rule broken, naming each rule broken; malformed measure output, cannot be determined and code failure, which arise from the estimate through C-B2.

## C-K5 Process–ledger coupling

**Interface.**

- The coupling declares: which process events trigger a log, each named by the declaring part and its own name, and for each trigger what process state is logged when it fires (F-C11). It names the process's event kinds and the process state, and the ledger slot; nothing else.
- The base requires: the coupling in every game whose ledger slot has a trigger on a process event.
- The base offers: the event and its bundle, built by the base (C-B3); the ledger slot's stores (C-P4.1). Which store a fired trigger writes to is the ledger slot's to name (C-P4.1); how a trigger names it is not fixed by WP13, a gap left to C-B3 and not decided here.

**Invariants.**

| Id | Invariant | Trace | Test form |
|---|---|---|---|
| C-K5.1 | The coupling joins the rules and the ledger slot, names both, and names nothing else: no role, metric or domain fact. | F-B2; CA-11; mission R-17 | Plant a role name, a metric name and a domain fact in an entry in turn: each refused naming the coupling. |
| C-K5.2 | The coupling is present when the ledger slot has a trigger on a process event. The ledger slot names a process event only here (C-P4.2). | Matrix row 2-4; F-B7, F-C11; CA-11, CA-13; mission G5 | A trigger on a process event written directly in the ledger slot: refused naming the ledger slot. The same trigger written here: assembles. A game with no process-event trigger holds no such coupling. |
| C-K5.3 | A trigger names an event kind that the rules declare, by the declaring part and the kind's name. An undeclared kind is refused. | CA 6 question 3; F-C2; C-P2.9 | A trigger naming a kind the process does not declare: refused naming it. Two kinds with one name are refused by C-P2.9, not here. |
| C-K5.4 | What is logged when a trigger fires is process state in the process's own terms: the case, its stage and step with status, and the event's payload. It names no domain fact, metric, role or bundle field. | F-C11; CA-11, CA-14; C-P4.4; his ruling, 31 Dec 2026, 15:47 (8.5), as the ACE read it | Plant a domain fact and a bundle field in an entry: each refused. Fire a trigger: the logged event carries the declared state and the base's bundle. |
| C-K5.5 | The base logs exactly what these triggers say: a process event with no trigger is not logged, and a trigger fires on its event only. | F-B31; mission G5, R-9; C-P4.1 | Run one fixture with a trigger on event a and none on b: the log holds a's events only. Remove the trigger: it holds none of them. |
| C-K5.6 | A deviation's event is a base event, named by the ledger slot under C-P4.2, and not by this coupling. The tension of F-B34 (always logged) with F-B31 (exactly what the ledger slot says) is settled by C-P2.7 and C-P4.2. This coupling holds no trigger for it and refuses nothing about it. | F-B34, F-B31; LB6; CN-43; CA-14; mission R-8, G5; C-P2.7, C-P4.2 | A deviation at a declared place, in a fixture with no trigger in this coupling: is admitted and its event is logged (C-P2.7). Plant a trigger for it here: refused, since the process declares no such kind (C-K5.3). |
| C-K5.7 | A trigger on a refused action is the ledger slot's to name directly, as a base event; this coupling holds none. | F-B31; CA-14, CA 2.4 | A trigger on a refusal event written here: refused. Written in the ledger slot: accepted (C-P4.2). |
| C-K5.8 | The shared clauses K-S1 to K-S4 hold for this coupling. | Section 1 | The tests of section 1 on a fixture holding this coupling. |

**Version.** 0.3.

**Revision 0.1 to 0.2 (30 Dec 2026, his rulings 14:30 and 14:35, 4.4 and 5.2).** Interface (the ledger slot's stores, no longer C-P4.3's retention); C-K5.6 (*admitted* for the decision); Rests on (the envelope is C-B3's, the stores C-P4.1's); Refusals (the ledger's pipeline failing an append).

**Revision 0.2 to 0.3 (31 Dec 2026, his ruling 15:47, 8.5, as the ACE read it; his review pending).** The *bundle* for the *envelope* in Interface, C-K5.4, Rests on and Refusals; earlier revision lines keep their word (`work-packages/WP30-U12-trace.md`).

**Rests on.** F-B2, F-B7, F-B31, F-B34, F-C2, F-C4, F-C11; LB10; CA-5, CA-11, CA-14; rec 5 (the logging form: the bundle is C-B3's, the stores C-P4.1's); item (b) (the hash's byte form is not declared here); K-S1 to K-S4. How a part's version reaches the record is open point 4 (C-B3).

**Refusals.** At assembly, conformance findings: a missing coupling; a trigger on an undeclared kind; a process event named directly in the ledger slot; a domain fact, metric, role or bundle field in an entry. There are none at run time from the coupling itself. The ledger's pipeline failing an append has no type yet (`README.md` section 5; C-B3).

## C-K6 Domain–ledger coupling

**Interface.**

- The coupling declares: which domain events trigger a log, each named by the declaring part and its own name, and for each trigger which facts are logged when it fires (F-C12). It names the domain's event kinds and kinds of fact, and the ledger slot; nothing else.
- The base requires: the coupling in every game whose ledger slot has a trigger on a domain event.
- The base offers: the event and its bundle, built by the base (C-B3); the provenance kind that tells actuated, observed and reported apart is the base's, not declared here (F-B34). Which store a trigger writes to is as for C-K5.

**Invariants.**

| Id | Invariant | Trace | Test form |
|---|---|---|---|
| C-K6.1 | The coupling joins the world model and the ledger slot, names both, and names nothing else: no role, stage, action or metric. | F-B2; CA-12; mission R-17 | Plant a role name, a stage name and a metric name in an entry in turn: each refused naming the coupling. |
| C-K6.2 | The coupling is present when the ledger slot has a trigger on a domain event. The ledger slot names a domain event only here (C-P4.2). | Matrix row 1-4; F-B7, F-C12; CA-12, CA-13; mission G5 | A trigger on a domain event written directly in the ledger slot: refused naming the ledger slot. The same trigger written here: assembles. |
| C-K6.3 | A trigger names an event kind that the world model declares, by the declaring part and the kind's name. An undeclared kind is refused. | CA 6 question 3; F-C1; C-P1.5 | A trigger naming a kind the domain does not declare: refused naming it. |
| C-K6.4 | What is logged when a trigger fires is facts of kinds the world model declares, in its own terms. An undeclared kind of fact, a process state and a bundle field are refused. | F-C12; CA-12, CA-14; C-P4.4; his ruling, 31 Dec 2026, 15:47 (8.5), as the ACE read it | Plant an undeclared kind, a stage and a bundle field in an entry in turn: each refused. Fire a trigger: the event carries the declared facts and the base's bundle. |
| C-K6.5 | The base logs exactly what these triggers say: a domain event with no trigger is not logged, and a trigger fires on its event only. | F-B31; mission G5, R-9; C-P4.1 | As C-K5.5, on domain events. |
| C-K6.6 | A change noticed in a system of record byoo does not own is a domain event the world model may declare and this coupling may name. It is logged as observed, never as actuated. | F-B23, F-B34; mission G3, R-6, R-8 | A stub adapter reports an outside change: the triggered event is in the log with the observed provenance kind. A write byoo actuated is logged with the actuated kind. The field itself is C-B3's. |
| C-K6.7 | A logged fact is a copy for the record. It is never read back as the fact, and no working state is rebuilt from it. | F-B28, F-B33; C-P4.6; mission G5, R-9 | Delete a fixture's log: reads of its facts through the adapters are unchanged, and the rig's working state and response time do not depend on the log's size. |
| C-K6.8 | The shared clauses K-S1 to K-S4 hold for this coupling. | Section 1 | The tests of section 1 on a fixture holding this coupling. |

**Version.** 0.3.

**Revision 0.1 to 0.2 (30 Dec 2026, his ruling 14:35, 5.2).** Rests on (the envelope is C-B3's, the stores C-P4.1's); Refusals (the ledger's pipeline failing an append).

**Revision 0.2 to 0.3 (31 Dec 2026, his ruling 15:47, 8.5, as the ACE read it; his review pending).** The *bundle* for the *envelope* in Interface, C-K6.4, Rests on and Refusals; earlier revision lines keep their word (`work-packages/WP30-U12-trace.md`).

**Rests on.** F-B2, F-B7, F-B23, F-B28, F-B31, F-B33, F-B34, F-C1, F-C4, F-C12; LB10, LB12; CA-5, CA-12, CA-14; rec 5 (the logging form: the bundle is C-B3's, the stores C-P4.1's); item (b); K-S1 to K-S4. How a part's version reaches the record is open point 4 (C-B3).

**Refusals.** At assembly, conformance findings: a missing coupling; a trigger on an undeclared kind; a domain event named directly in the ledger slot; an undeclared kind of fact, a process state or a bundle field in an entry. There are none at run time from the coupling itself; the pipeline's append failure has no type yet (`README.md` section 5; C-B3).

## 2. The game-level matrix (WP14 R-5)

The matrix is restated from `coupling-analysis.md` 2.1, with its ten rows in the same order, so that a later test reads it as data (mission R-17); its part names, coupling names and the words of its Declares and Present when cells are the current vocabulary's (`coupling-analysis.md` keeps the names of its day); its pairs, rows and Meets values are unchanged. The five parts in the mission's order are 1 world model, 2 rules, 3 metric vector, 4 ledger slot and 5 roles slot; the ten unordered pairs are in the order (1,2), (1,3), (1,4), (1,5), (2,3), (2,4), (2,5), (3,4), (3,5), (4,5). The matrix is unchanged at 0.1, since no row of it has changed in substance; the version of each coupling is its Version line.

| Pair | Part A | Part B | Meets | Coupling | Declares | Present when |
|---|---|---|---|---|---|---|
| 1-2 | world model | rules | meets | process–domain | which domain facts each named condition observes; which kinds of fact each stage and step may write | the process names a condition or declares a write |
| 1-3 | world model | metric vector | meets | domain–metric | which domain state each metric's oracle evaluates, bound to the measure input names | the vector holds a metric |
| 1-4 | world model | ledger slot | meets | domain–ledger | which domain events trigger a log, and which facts are logged when they fire | the ledger slot has a trigger on a domain event |
| 1-5 | world model | roles slot | does not meet | none | nothing | never |
| 2-3 | rules | metric vector | meets | process–metric | which actions need an estimated improvement, and under which rules, each bound universally or to named actions | the vector holds a metric (it may bind no action) |
| 2-4 | rules | ledger slot | meets | process–ledger | which process events trigger a log, and which process state is logged when they fire | the ledger slot has a trigger on a process event |
| 2-5 | rules | roles slot | meets | role–process | which roles may take which actions | always |
| 3-4 | metric vector | ledger slot | does not meet | none | nothing | never |
| 3-5 | metric vector | roles slot | does not meet | none | nothing | never |
| 4-5 | ledger slot | roles slot | does not meet | none | nothing | never |

Six pairs meet, each joined by one of the six couplings (C-K1 to C-K6); four do not, and no coupling joins them. A pair that does not meet may still be related through two that do: the roles slot reaches the domain through the rules, since a role's grants (C-K1.3) and, for each granted action, its declared writes within the write scopes of the stages and steps that afford it (C-K2.5 to C-K2.7) together bound what that role can change in the domain. That reach is declared by neither coupling and needs no coupling of its own (`coupling-analysis.md` 2.1, indirect reach). The matrix is closed: the base holds no coupling for a seventh pair, and a later mission that admits a richer roles slot or glossary views reopens it by a recorded call (`logical.md` 1.3; F-B38; CA-15, CA-16).

**How a test reads it.** It is the only table whose header row is exactly `| Pair | Part A | Part B | Meets | Coupling | Declares | Present when |`. A test parses its ten rows and uses four columns as data: Part A and Part B (one of the five part names, exactly), Meets (`meets` or `does not meet`) and Coupling (one of the six names, or `none`). Declares and Present when are prose for a reviewer, except that Present when is the condition for check 2.

### The four checks

| Id | Check | Trace | Test form |
|---|---|---|---|
| M-1 | The set of coupling kinds the base knows is the set of non-`none` cells of the matrix, and each kind joins exactly the two parts of its row. | F-B2; CA-1, CA-13; mission R-17; C-K1.1 to C-K6.1 | Parse the matrix and list the base's coupling kinds. They are equal as sets. A seventh kind added to a fixture base, or one removed, fails the comparison. For each kind, the two parts it names are those of its row. |
| M-2 | For each pair marked `meets` whose Present when holds in a fixture game, deleting the coupling makes assembly refuse the game, naming the pair. For each pair marked `does not meet`, an assembly that declares a coupling joining it is refused. | F-B2; CA-13; mission R-17; C-K1.2, C-K2.2, C-K3.2, C-K4.2, C-K5.2, C-K6.2 | For each of the six `meets` rows, build a game where the row's Present when holds, delete the coupling, assemble: refused, naming the pair. For each of the four `does not meet` rows, add a coupling naming that pair: refused. |
| M-3 | No part's declaration type has a field that names another part, and no coupling's declaration names anything but its two parts. | F-B2; CA-1; mission R-17; C-P1.4, C-P2.4, C-P3.7, C-P4.5, C-P5.6 | Inspect the declaration types: no part has such a field and no coupling a field beyond its two parts and its entries. Plant a part name in a part and a third part name in a coupling: each refused. |
| M-4 | One swap test per part and per coupling: replace it, change nothing else, and only the couplings that name it need revising. | F-B3; CA-23; mission R-17; K-S3 | For each of the five parts and six couplings, replace it by a fixture that meets its contract. Every other declaration is unchanged. The couplings that fail assembly are exactly those the matrix shows naming that part, and revising them alone restores assembly. The outside bindings' swaps are C-B1 to C-B4's. |

## C-K7 The base with the coupling slot

**Interface.**

- The slot holds the glossary's couplings, each an oracle in a slot: an optional rule that answers one question over named facts. A coupling declares its label, name and version (`README.md` section 6); the named condition of the rules it answers; the facts it reads, each by a declared name, with a schema from the ontology the user brings that says what the fact means and what values it takes; and the schema of its answer. What answers behind the declaration (code, a solver, an AI model, a service) is free and hidden, outside the game's machinery.
- The base requires: nothing. The slot may be empty; the game profile says couplings or none.
- The base offers: at assembly, the check of each declaration; at run time, the facts each coupling reads, from the state the check reads, and its answer to the guard on the condition it answers (C-P2.5), at an act's state check, and at a listing's row the first time in an adapter session and again once a fact it reads has changed, the answer otherwise kept with its reason (C-B5.4). The facts are among the state check's inputs (C-P2.6), so none is about the actor. The base composes nothing: the answer is the coupling's.
- Not here: a coupling written as text, and the comparison of two couplings' results (request 6, 6.7 (c), not ruled in); the six joins, which this slot does not hold (C-K7.8), so the rule of `README.md` section 6 that a coupling refers to its two parts, and K-S1 to K-S4, are theirs.

**Invariants.**

| Id | Invariant | Trace | Test form |
|---|---|---|---|
| C-K7.1 | A coupling reads only the facts it declares, each by a declared name among those the condition it answers may read (C-K2.3), and answers one declared condition. A name outside them, or a condition the rules do not name, is refused at assembly. | glossary *coupling*; F-B2; mission R-7; C-K2.3; his ruling, 31 Dec 2026, 08:17 (6.7 (b)) | A coupling over a kind its condition observes: assembles. One over a name outside those, and one answering an undeclared condition: each refused naming the coupling and the name. A coupling stub that records its inputs receives exactly its declared facts, by name. |
| C-K7.2 | A coupling gives one answer per call: true, false or cannot be determined, and cannot be determined may carry a reason; or a typed failure, a malformed answer or a code failure, the two failure types C-B2.5 gives an oracle (C-K7.5). | glossary *coupling*; F-I7, F-B8; mission R-7; C-B2.5; his ruling, 31 Dec 2026, 08:17 (6.7 (b)); his ruling, 31 Dec 2026, 09:51 (C-B2.5 followed) | Coupling stubs answering each of the three values, the third with and without a reason, one answering outside its schema and one raising: each reaches the guard as given, with the reason where one was given, and the last two as their failure types. |
| C-K7.3 | An unknown fact never counts as false: a fact unknown in the state the check reads is given to the coupling as cannot be determined, never as false or a default, and the base never reads a cannot-be-determined answer as true or false. | glossary *coupling*; C-P2.5, C-P2.6; mission R-7; his ruling, 31 Dec 2026, 08:17 (6.7 (b)) | A move with an empty update and a coupling over a fact it writes (C-P2.6): the recording stub receives cannot be determined for that fact. A stub that answers cannot be determined under a MUST guard: refused as cannot be determined, never as not admissible. |
| C-K7.4 | Each fact a coupling reads and its answer carry a declared schema. A declaration missing one is refused at assembly. | glossary *coupling*, *oracle*; LR-6; mission R-7; C-K2.3; his ruling, 31 Dec 2026, 08:17 (6.7 (b)) | A declaration with no schema for one fact, then none for the answer: each refused naming the coupling. |
| C-K7.5 | A coupling's failure is typed as C-B2.5 types an oracle's: an answer outside its declared schema is a malformed answer and a fault in what answers is a code failure, each naming the coupling, and neither reads as false, as cannot be determined or as another type; what answers and times out or cannot be reached gives cannot be determined, never a fault (C-B2.5, C-B2.6). A failure gives the guard on the condition no verdict: a MUST guard refuses with the failure's type and a SHOULD guard warns with it (C-P2.5). At assembly a malformed declaration is a conformance finding naming the coupling and the fault, never a value. | F-B8, F-B20, F-I7; LR-6; C-B2.5, C-B2.6; C-P2.5; `README.md` section 5 (malformed answer); his ruling, 31 Dec 2026, 08:17 (6.7 (b)); his ruling, 31 Dec 2026, 09:51 (C-B2.5 followed) | A stub that answers outside its answer's schema, and one that raises: under a MUST guard refused as malformed answer and as code failure, each naming the coupling, never as cannot be determined or not admissible; under a SHOULD each warns with its type. A stub that times out, and one that cannot be reached: cannot be determined, never code failure. A malformed declaration: refused as a conformance finding with no value shown. |
| C-K7.6 | One coupling's failure does not stop the others: every other coupling of the same check is still called and gives its own answer. | glossary *coupling*; F-B12; C-K2.3; his ruling, 31 Dec 2026, 08:17 (6.7 (b)) | Three couplings under MUST guards, the second raising: the first and third are called and their answers stand; the second's failure is named with its type, code failure (C-K7.5). |
| C-K7.7 | A coupling reaches no actuator: it is given no handle to an actuator or a system of record, and its answer is never written as a reading or an observation and is wired to no actuator, as C-B2.8 holds for an oracle. | glossary *oracle*; C-B2.7, C-B2.8; his ruling, 30 Dec 2026, 14:35 (4.6); his ruling, 31 Dec 2026, 08:17 (6.7 (b)) | The call has no argument that names an actuator or a system of record. Over the wiring, no path leads from a coupling's answer to an observation or an actuator. |
| C-K7.8 | The six joins C-K1 to C-K6 are not couplings of this slot: each is a declaration between two parts that assembly checks (LB2), present where the matrix's Present when holds, and none answers a question. A coupling in this slot adds no row to the matrix and no kind to M-1. | `couplings.md` section 2; LB2; F-B2; the ACE's reading (default 4); his ruling, 31 Dec 2026, 08:17 (6.7 (b)) | Assemble one game with and without a coupling in the slot: M-1's set of coupling kinds is the same six, and M-2 gives the same refusals. |

**Version.** 0.4.

**Revision 0.1 to 0.2 (31 Dec 2026, his ruling 09:51, C-B2.5 followed).** C-K7.2 (a typed failure beside the three values); C-K7.5 (a malformed answer and a code failure, C-B2.5's types, in place of cannot be determined with a reason); C-K7.6's test form; Rests on; Refusals.

**Revision 0.2 to 0.3 (31 Dec 2026, his ruling 15:47, Q1, as the ACE read it, and WP30-decisions, 16:07; his review pending).** Interface (a coupling answers at an act's state check; a listing calls none, C-B5.4) (`work-packages/WP30-U10-trace.md`).

**Revision 0.3 to 0.4 (his ruling, 31 Dec 2026, 17:16 (2), as the ACE read it; his review pending).** Interface: a listing's row calls a coupling the first time in an adapter session and when a fact it reads changes, and otherwise reuses the answer kept with its reason (C-B5.4), replacing *a listing calls none* (`work-packages/WP30-U13a-trace.md`).

**Rests on.** F-B2, F-B8, F-B12, F-B20, F-I7; LB2, LB6, LB8; LR-6; mission R-7; the glossary's *coupling* and *oracle*; C-P2.5, C-P2.6, C-K2.3, C-B2.5, C-B2.6, C-B2.8; trade study S7 (`notes/mission-3/design/trade-studies/coupling-slot.md`), whose finding this contract answers.

**Refusals.** At assembly, conformance findings: a fact name outside those its condition may read; an undeclared condition; a fact or an answer with no schema; a malformed declaration. At run time: malformed answer and code failure, each naming the coupling (C-K7.5). These, and a coupling's cannot be determined (an unknown fact, or what answers cannot say), reach the guard on its condition, which refuses under a MUST, with the failure's type or as cannot be determined, and warns under a SHOULD (C-P2.5).
