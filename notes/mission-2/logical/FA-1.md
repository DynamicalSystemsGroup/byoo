# FA-1: read, write and execute

| | |
|---|---|
| **Status** | WP14d, deliverable D-10 (`work-packages/WP14d-scope-of-work.md`, section "Functional amendment FA-1"). Accepted by the chief engineer through A-14 on 27 Dec 2026 at 16:27 (`work-packages/WP14d-decisions.md`) |
| **What it is** | The functional amendment FA-1: the changes to `notes/mission-2/functional/spec.md` and `requirements.yaml` that read, write and execute make, recorded beside WP14c's records, which stay untouched (19:18) |
| **Source of truth** | The scope's FA-1 section (three items, invariants I-1 to I-5, the additions list) and the rulings of 18:16 to 18:31 in `work-packages/WP14c-decisions.md` and of 18:32 to 18:41, 19:18 and 19:39 in `work-packages/WP14d-decisions.md`. Nothing here goes beyond the additions list; what might is under Flagged (section 6) |
| **Encoded by** | `spec/logical/` (the subtypes) and `tests/logical/` (the `test_logical_fa1_*` list of section 2) |
| **Symbols** | Those of `notes/mission-2/functional/glossary.yaml`; the new terms are in section 5, for D-7 |

Ids (FR-n, W-n, CL-n, C-Kn, N-n, spec sections) are those of the functional records. FA-1 adds the ids W-54, W-55 and CL-5, and no block.

## 1. The amendment stated

### 1.1 Relevant information

Each action $a$ declares, beside its writes $\mathrm{Wr}(a, p)$, the variables relevant to taking it:

$$
\mathrm{Rel}_a \subseteq K \cup \{\sigma, y\}.
$$

*(default)* When undeclared, $\mathrm{Rel}_a$ is what $a$'s guards read ($K_\varphi$ of each condition in $\mathrm{guard}(a)$, and $y$ where a condition reads it under C-K4), its writes, and the positions $\sigma$; for $a_y$ it includes $y$. Observation reads $\mathrm{Rel}_a$ as it reads $K_\varphi$ and $\beta_i$ (no block is added).

Every read of deployment-held state (positions, versions, $y$, the listing) is a read action (18:17). The listed variables of a role at a stage are the union of $\mathrm{Rel}_a$ over the actions the role is granted there:

$$
\mathrm{Listed}(r, s) = \bigcup \{\, \mathrm{Rel}_a : (r, a, s) \in \Gamma^{\ast} \,\}, \qquad \mathrm{Listed}(\alpha, s) = \bigcup_{r \in \rho(\alpha)} \mathrm{Listed}(r, s).
$$

Under the empty roles slot, with $\Gamma = \{\mathrm{none}\} \times (A \cup \mathrm{Pl} \cup \{a_y\}) \times \{\ast\}$ (spec 2.5), the listed variables at every stage are the union of $\mathrm{Rel}_a$ over the granted actions, which are every action the process declares.

### 1.2 Three kinds of action

Each is a tool call, afforded by stage ($\mathrm{Aff}_P$), granted by role ($\Gamma$) and checked like any other, as $a_y$ is. The kinds set expectations (19:39). A declaration, the kind of each action, assigns one: write, read or execute.

| Kind | What it is | Starts | Returns | Writes |
|---|---|---|---|---|
| **Write** | today's actions (spec 1.4) | an actuation | the decision with the move result | $\mathrm{Wr}(a, p)$, within the scope |
| **Read** | a lookup of what is held | nothing | at once | nothing |
| **Execute** | kicks off an oracle's run | an oracle's run | at once or later, at a latency the game declares (the scope's "cost"; `Hooks.latency`) | nothing to the domain (I-2) |

- A read may be of positions, versions, $y$, or the listing. It is $\Lambda$'s query form (spec 4.10), which closes gap G-11. Its rows gain $\mathrm{Rel}_a$'s values: the role's listed variables.
- An execute may read what a read may. A long-running oracle holds its job; the result comes back through a later execute that asks that oracle, via W-54. byoo stores no job results (18:35). The oracles are hosted by the custodian (scope G1).
- **Considering** is an execute over one candidate action or several, returning each one's result to inform the choice (18:38). It writes nothing to the domain.

### 1.3 One oracle pattern

An oracle is named by four hooks, with generic types.

| Hook | What it fixes | Read as, in the base's blocks |
|---|---|---|
| **when** | the stage, the affordance, the grants and the guards | the existing checks: $\mathrm{Aff}_P$, $\Gamma$, $\mathrm{guard}$ (intake to state check) |
| **scope** | what the oracle is given, from the domain and the process state | measure inputs (scoped context) |
| **process** | the oracle's run | oracle calls |
| **interpret** | the processed result, in that context | metric evaluation, giving `processed: Processed` |

Spec 4.2's metric blocks (measure inputs, oracle calls, metric evaluation) are the pattern's components. The metric is one filling of it, which an execute need not use. The first example is the expected-metric impact of any action: $\hat L$ and $\Delta$ (spec 2.3), computed for the considered action.

The board, not the user's oracle, attaches the scoped context *(default)*.

The row "read as" is the amendment's mapping of hooks to blocks; the additions list names no block (see Flagged F-3).

## 2. Invariants, and the check that holds each

Each check is a test in `tests/logical/`, named `test_logical_fa1_*`. The units that write them follow this list. Tests T-1 to T-17 are numbered once (T-2, T-16 and T-17 are each carried by more than one test); a test may serve one invariant and one requirement (R-8, R-9, R-16) of the scope.

### I-1. Forecasts and analysis affect decisions; only their values are held apart from the measured (10:27, 18:37)

No oracle result is written as a measurement or observation, and only $a_y$ writes $y$. Results reach decisions through declared checks (as the rule reads $\Delta$) and the players (listing, execute results, CL-4); W-55 records them.

- T-1 `test_logical_fa1_no_processed_wire_reaches_decide_actuate_or_advance`: on the built resolution, no wire typed Processed or Estimate targets decide, actuate or advance (structural, as FR-28's wiring).
- T-2 `test_logical_fa1_an_execute_never_writes_y_or_the_domain_in_letters` and `test_logical_fa1_an_execute_never_writes_y_or_the_domain_in_each_reduced_example`: after any execute or considering, in each reduced example, $y$, $\xi$ and $\sigma$ are those of a run with no such call, except the resolution index and the record.
- T-3 `test_logical_fa1_a_result_reaches_a_decision_only_through_a_declared_check`: a declared rule that reads $\Delta$ changes decide's verdict; with no such rule, the same execute changes no verdict.
- T-4 `test_logical_fa1_w55_records_the_processed_result_when_named_or_a_persisting_hookup_is_bound`: a ledger rule naming the decision kind, or verbose persistence (a persisting hookup bound), persists the Processed that informed the action (CON-20); neither, nothing is persisted.

### I-2. A read, and *(default)* an execute, is actuated but writes nothing and moves no case; a rule naming its actuation's kind records it

- T-5 `test_logical_fa1_a_read_actuates_writing_nothing_and_moving_no_case`: a granted read gives the move result "no write", $\xi^{+} = w(\xi)$, $\sigma$ and $y$ unchanged.
- T-6 `test_logical_fa1_an_execute_actuates_writing_nothing_and_moving_no_case`: the same for an execute.
- T-7 `test_logical_fa1_a_rule_naming_the_actuation_kind_records_it`: with a ledger rule naming the actuation kind of a read or execute, its actuation event is persisted; without one and with no persisting hookup bound, none (spec 2.4).

### I-3. Reply returns a listing or an execute's result, ruling included, only on a permissible decision, filtered to the decision's move

- T-8 `test_logical_fa1_reply_returns_a_listing_or_result_only_on_a_permissible_decision`: a refused read or execute (each refusal kind: role, state, rule) returns `processed` none and `listing` none.
- T-9 `test_logical_fa1_reply_filters_the_result_to_the_permissible_decisions_move`: for a considering over several candidates, the result holds only the rows of the decision's move; and a ruling is returned on the same terms.

### I-4. The listing on CL-5 is actor $\alpha = \psi_n$'s, as on CL-4

- T-10 `test_logical_fa1_cl5_carries_the_listing_of_the_actor_processed`: with two actors and an arrival order, the listing reply returns at index $n$ is that of $\psi_n$, never the other's.

### I-5. The players' loop is the game's: `spec/logical/` runs listing evaluation, so a granted read returns its rows; only section 4's resolution, one slice of that loop, null-fills `reply.listing` (FR-48)

- T-11 `test_logical_fa1_a_granted_read_returns_its_rows_in_the_logical_run`: in the logical run (resolution with listing evaluation and CL-5), a granted read returns the rows, with $\mathrm{Rel}_a$'s values.
- T-12 `test_logical_fa1_section4_resolution_alone_null_fills_the_listing_port`: built as section 4's resolution alone, `reply.listing` is null-filled and the resolution builds (FR-48's third case); with CL-5 it is fed.

### The remaining items of the amendment

- T-13 `test_logical_fa1_the_listed_variables_are_the_union_of_rel_over_granted_actions`: per role and stage; an override of $\mathrm{Rel}_a$ replaces the default (R-7); the default is guards' reads (with $y$ where a condition reads it), writes and positions, and for $a_y$ it includes $y$.
- T-14 `test_logical_fa1_w54_and_w55_exist_exactly_with_an_execute`: W-54 and W-55 are present in every game with a metric part or an execute, and absent only when both are null; W-25 and W-26 present with an execute even where C-K4's binding and C-K3 are null, and absent in the minimal game.
- T-15 `test_logical_fa1_the_new_types_have_the_abstract_tier_and_pass_the_tier_check`: Processed and Listing abstract; the widened MeasureInputs, Measures, listing rows and Result keep their tiers; a block uses no type of a tier farther out.
- T-16 `test_logical_fa1_considering_one_candidate_returns_its_estimate_alone` and `test_logical_fa1_considering_several_returns_one_answer_per_candidate_in_order`: considering one or several candidates returns $\hat L$ and $\Delta$ as the resolution computes them under a rule, and by spec 2.3's formula otherwise (R-9), and reaches reply on W-54, and raise events on W-55 and W-31 (`test_logical_fa1_the_estimate_reaches_reply_on_w54_and_raise_events_on_w55` and `test_logical_fa1_w55_records_the_processed_result_when_named_or_a_persisting_hookup_is_bound`).
- T-17 `test_each_cycle_shows_the_order_interval_read_consider_actuate_measure` and `test_the_listing_the_tuner_reads_is_its_own_the_result_returns_on_reply_and_the_loop_feeds_back` (both in `tests/logical/test_logical_fa1_crew_loop.py`): a scripted player reads, considers, chooses and actuates over a run bound to an emulated world; the measured metric follows (R-16). The execute's results move no state except through the player's actuated moves.

## 3. What FA-1 amends

"Carried by" names the wire, type or declaration of the additions list; "none" is where the statement changes and the additions list adds nothing of its own. Section 4.6 is not amended; its neighbour is new.

### 3.1 Sections of `spec.md`

| Section | Current text, in brief | Amended statement | Carried by |
|---|---|---|---|
| 1.4 The laws of motion | $A$ is the actions; a move is $(a, p, c)$, a relaxation or $a_y$; $\iota(u)$ is the name the role check reads; the update table has actuated, no-write, declared outcome, measurement and refused rows | $A$ holds three kinds: write, read, execute. A read or execute is a move like any other, afforded by $\mathrm{Aff}_P$, granted by $\Gamma$, checked by the same blocks. Each action declares $\mathrm{Rel}_a$. A read and *(default)* an execute take the update's "no write" row with $\sigma_c^{+} = \sigma_c$ (I-2) | Rel$_a$; the kind of each action |
| 2.2 Couplings and cross terms | C-K2 declares $K_\varphi$, $\mathrm{Sc}$, $\mathrm{Wr}$; C-K4 declares $\mathrm{rule}$, bindings to $\sigma$ and conditions on $y$; a coupling adds wires only when its declaration is non-empty | $\mathrm{Rel}_a$ is declared with the action; its reads of $K$ are read through the process–domain declarations, its reads of $\sigma$ and $y$ through the positions and the measurement index that C-K4 conditions read. W-25 and W-26 are also present where an execute is declared, with C-K4's binding and C-K3 null (spec 4.3 amended). The listed variables are composed of grants, affordances and $\mathrm{Rel}_a$, as $\mathrm{Reach}$ is composed of grants, affordances, writes and scopes | Rel$_a$; W-25; W-26 |
| 2.3 The metrics, the estimate and the measurement | The estimate is computed inside the check of an action in $\operatorname{dom}(\mathrm{rule})$ and nowhere else; no wire takes it to decide or reply; the reply carries the decision and not $\hat L$ or $\Delta$; forecasts affect decisions through the rule and the listing | The estimate is also computed for any action considered, by an execute, and reaches reply on W-54 as part of Processed, on a permissible decision and filtered to its move (I-3). Still no wire takes it to decide, actuate or advance. A sentence is added that forecasts and analysis affect decisions and only their values are held apart from the measurement (I-1; 18:37). The estimate is the metric's one filling of the oracle pattern | W-54; Processed |
| 2.4 The raw log | Raise events reads the decision, the move result, held state, estimate, reports; the decision's event carries the estimate | Raise events also reads `processed`, on W-55, so a ledger rule or verbose persistence (a persisting hookup bound) may record what informed a decision (CON-20). A read's or execute's actuation is recorded exactly when a rule names its kind or verbose persistence is on (a persisting hookup is bound) (I-2) | W-55; Processed |
| 2.5 Roles, permission assignment and attribution | A grant $(r, \iota(u), s)$ allows a role to take an action or place at stage $s$ | Read and execute actions are granted in the same form. The listed variables of a role at a stage are the union of $\mathrm{Rel}_a$ over the actions the role is granted there (item 1) | Rel$_a$ |
| 3 Couplings and the interconnection matrix | Each coupling adds its wires "when non-empty"; the table's Adds column | The Adds column for C-K3 (W-26) and C-K4 (W-25) gains "or an execute is declared". With an execute, measure inputs, oracle calls and metric evaluation are filled by the hooks, not null-filled. The matrix is unchanged: no coupling is added | W-25; W-26; W-54; W-55 |
| 4.1 The order of checks | Stage 5 runs for an action in $\operatorname{dom}(\mathrm{rule})$, and for the measurement without the rule | Stage 5 also runs for an execute: its blocks compute the oracle pattern, and `processed` reaches reply and raise events. For a read, stage 5 returns none. Stage 8 reply receives the listing from CL-5 in the closed loop | W-54; W-55 |
| 4.2 The blocks | Measure inputs, oracle calls and metric evaluation are the metric's; their output types are MeasureInputs, Measures, Estimate and MetricVector; metric evaluation outputs `estimate` and `metrics`; raise events and reply have the inputs the table lists | Measure inputs take the scoped context; metric evaluation outputs `processed: Processed` beside `estimate` and `metrics`; raise events takes `processed`; reply takes `processed` and `listing: Listing` and outputs `result: Result`. The three metric blocks are components of the oracle pattern. Observation reads $\mathrm{Rel}_a$. No block is added: twenty, as before | Processed; Listing; widened MeasureInputs, Measures, Result; W-54; W-55 |
| 4.3 The data types and the wires | 25 types, Listing n/a; wiring rule 2 (a coupling-marked wire exists exactly when its declaration is non-empty); rule 6 (the estimate reaches only the rule check and raise events); 47 wires inside the resolution | Processed is new, abstract; Listing becomes abstract. MeasureInputs and the listing's rows and Result widen to the pattern's generic types, Measures (with the scoped context) too. Rule 2 gains: W-25 and W-26 also exist with an execute; W-54 and W-55 exist with an execute. Rule 6 gains: Processed reaches only reply, on W-54, and raise events, on W-55, and none of them reaches decide, actuate or advance. W-54: `metric evaluation.processed` to `reply.processed`; W-55: `metric evaluation.processed` to `raise events.processed` | W-54; W-55; W-25; W-26; Processed; Listing |
| 4.5 Verbose persistence and the ledger pipeline | The estimate reaches raise events on W-31; the resolution's outputs are reply's `result` and the entries | Processed reaches raise events on W-55 beside the estimate; the result reply returns carries the listing or execute's result on a permissible decision. An oracle's result persists only by a rule or verbose persistence (a persisting hookup bound) | W-55; W-54 |
| 4.8 The minimal game | Reduced resolution: W-1 to W-5, W-7, ..., W-53; no measurement; metric blocks null-filled | Unchanged for a game declaring no execute: no W-54, W-55 and no metric blocks. A minimal game with an execute declared has measure inputs, oracle calls and metric evaluation filled by the hooks, and gains W-54 and W-55 and the W-25 and W-26 wires | W-54; W-55 |
| 4.10 The information set | The listing $\Lambda_n^\alpha$ has a row for each action the actor's roles hold, with verdict, reasons, warnings, estimate; which parameters a row is evaluated for is gap G-11 | The listing is the read action's rows: a lookup of what is held, started by no resolution, gaining $\mathrm{Rel}_a$'s values (the listed variables). Gap G-11 is closed: the query form is a read action with the actor's parameters. The listing is the actor's, $\alpha = \psi_n$ (I-4) | Listing; Rel$_a$; CL-5 |
| 5.2 Information arcs and the closed loop | CL-1 to CL-4; listing evaluation outputs `listing`; the resolution's request is a BoundaryAction; no information arc has a wire inside the resolution | CL-5: `listing evaluation.listing` to `reply.listing`, at the same index, the actor's (I-4). `reply.listing` is null-filled in section 4's resolution alone and fed in the closed loop (I-5). The closed-loop DAG $\mathcal H$ adds CL-5; it is still acyclic, since listing evaluation reads only carries out of $n'-1$ and reply feeds a later index only through CL-4 | CL-5; Listing |
| 5.3 The node map | 61 arc templates; every arc but those into N-5 and N-6 maps into section 4's resolution; N-15 carries `estimate` | N-15 gains the port `processed` (flagged F-5). Arcs: N-15 to N-26 by W-54; N-5 to N-26 by CL-5; the arc N-15 to N-22 gains W-55 as a path. 63 arc templates; Proposition 4 (c) covers W-54, W-55 and CL-5, and (d) excepts the arcs into N-5, N-6 and the arc N-5 to N-26 | W-54; W-55; CL-5 |
| 6 The game reading | 6.1: information is the listing and results; 6.2: a strategy maps listings and results to a move; 6.5: analysis data include the oracle's behaviour; 6.6: expected reduction sums the estimates of the actions that were actuated | 6.1 and 6.2: the history also holds read and execute results; a strategy may consider alternatives before it chooses. 6.5: an oracle's behaviour (a function of its inputs or not) is a datum, for any oracle. 6.6: the estimates of considered actions that were not actuated do not enter $\mathrm{Exp}_j$; those of actuated actions of $\operatorname{dom}(\mathrm{rule})$ do, as before. Proposition 5 to 7 hold unchanged | Processed |
| 7.3 The logical architecture | G-11: the parameters a listing row is evaluated for, left to the adapter's query (C-B5.3) | G-11 is closed (4.10). The data standard of the new wires and types (Processed, Listing, the widened ones) is left to the logical level, like every wire's | Listing; Processed |
| New, beside 4.6: 4.6a The read and execute actions | none | The read and execute actions as 4.6 gives the measurement's: a table of how each block treats a read (lookup, stage 5 none, move result no write) and an execute (stage 5 the pattern, move result no write, `processed` on W-54 and W-55). The two structural facts: results enter no check except through a declared rule, and write nothing to $X$ | W-54; W-55; Processed; kinds |

### 3.2 Functional requirements of `requirements.yaml`

| FR | Current text, in brief | Amended statement | Carried by |
|---|---|---|---|
| FR-28 | The estimate $\hat L$, $\Delta$ is computed only inside the check of an action in $\operatorname{dom}(\mathrm{rule})$, writes nothing, reaches only the rule check and raise events, never decide, actuate or advance | The estimate is computed for any considered action (an execute), and reaches reply, on a permissible decision and filtered to the move, on W-54, and raise events on W-55; it still reaches decide, actuate and advance on no wire and writes nothing to the state | W-54; W-55; Processed |
| FR-48 | Every input port is fed, by a wire or a folded block's constant, except where a coupling is null | A closed-loop port null in section 4's resolution is a third case: `reply.listing` is null-filled in the resolution alone and fed by CL-5 in the loop | CL-5; Listing |
| FR-68 | The common operating picture is formed outside the resolution, by readers of the positions and the stores, which read and never write | The operating picture is read through read actions, which actuate and write nothing (I-2); readers of the stores, outside the resolution, remain | read actions |
| FR-12 | A block whose part is null takes its null filling (none from the metric blocks when the metric part is null); a slot is null exactly when the part or coupling that owns it is | With an execute declared, the metric blocks are filled by the oracle pattern, so a null metric part no longer makes them null. The null filling applies only when no execute is declared | the hooks (declarations) |
| FR-17 | Spec 4.3 rule 2; FR-17: a coupling shall be the only way one part's map reads another part's symbols; present, it adds its wires and fills and never a block, and null, the map that would read through it is constant in that argument; by rule 2 a coupling-marked wire exists exactly when its declaration is non-empty, so W-25 and W-26 exist only under their coupling | W-25 and W-26 also exist where an execute is declared, even with C-K3 and C-K4 null | W-25; W-26 |
| FR-23 | W-25 (bindings of measure inputs to positions) is present only where that declaration is non-empty | W-25 is also present with an execute | W-25 |
| FR-26 | Each metric reads the observation through C-K3 and the positions through C-K4; with neither, it reads nothing | An oracle reads, through W-25 and W-26, what its hooks scope; the metric is one filling | W-25; W-26; widened MeasureInputs |
| FR-27 | A measure output that is malformed or cannot be evaluated refuses on the port metric evaluation was computing (`estimate` or `metrics`) | An oracle's refusals are carried on `processed` likewise, taken by reply on W-54 and by raise events on W-55; Measures widens | Processed; widened Measures |
| FR-33 | Raise events raises the resolution's raw events on every path, with the decision's event carrying what the decision carries | The decision's event also carries `processed` when one was computed, on W-55 | W-55 |
| FR-38 | The decision's event carries the estimate where one was computed, so a ledger rule may record it as the justification | It carries Processed too, so a rule may record what informed a decision (CON-20); it persists only by a rule or verbose persistence (a persisting hookup bound) | W-55 |
| FR-39 | The resolution ends in reply's result with the entries; reply runs beside the persisting blocks | The result carries the listing or execute's result on a permissible decision (I-3) | W-54; CL-5 |
| FR-46 | Exactly the twenty blocks, the 47 wires of section 4.3 and the six cross-resolution wires | Still twenty blocks. The inside wires gain W-54 and W-55, present with an execute (so the 47 is for a game with none), and W-25 and W-26 present with one. CL-5 is a closed-loop wire, not one of the resolution's | W-54; W-55; CL-5 |
| FR-47 | Every block, port and type has a tier; a block uses no type of a tier farther from the base | Processed and Listing are abstract; reply, abstract, uses both; the widened types keep their tiers (abstract MeasureInputs and Result; concrete Measures) | Processed; Listing |
| FR-50 | The order is fixed by the wiring; the estimate runs after the first stage by W-24 | Stage 5 also runs for an execute, after the first stage by W-24 as for an estimate; W-54 and W-55 add no ordering that an earlier wire does not give | W-54; W-55 |
| FR-55 | Reply returns the decision with the move result | Reply also returns, on a permissible decision and filtered to its move, the listing (on CL-5) or the execute's result (on W-54) | W-54; CL-5 |
| FR-59 | Strategies map an actor's listing to a move or none; request has no input inside the resolution | A strategy's history also holds the results of its reads and executes, and it may consider alternatives; request's inputs `listing_α` and `result_α` are unchanged (CL-3, CL-4) | none |
| FR-60 | The listing gives, for each running case, a row for each action the roles hold, computed by the act's own blocks, actuating nothing | The listing is a read action's result: its rows gain $\mathrm{Rel}_a$'s values, the role's listed variables; reply returns it on CL-5 and `spec/logical/` runs the evaluation | CL-5; Listing; Rel$_a$ |
| FR-64 | Every node maps to a block, every arc to paths of wires, every wire lies on an image of an arc | W-54, W-55 and CL-5 lie on the images of the new arcs (5.3 above) | W-54; W-55; CL-5 |
| FR-66 | The resolution and each reduction translate into a gds-core GDSSpec | The translation keeps the new wires and types (R-12) | W-54; W-55 |

The FR ids FR-28, FR-48 and FR-68 are the scope's; the others follow from the additions list.

## 4. New wires, types and declarations

The tier of a wire is that of its type, by spec 4.2's tier rule (a block uses only types of its own tier or nearer the base). The boundary column is that of `boundaries.md` (D-2): an item crosses a boundary only where it is a port of a bound block or surfaces at one; the rest is inside the engine and has none.

| Item | Kind | Defined as | Present | Tier | Boundary |
|---|---|---|---|---|---|
| W-54 | wire | `metric evaluation.processed` to `reply.processed`; type Processed | with an execute | abstract (reply is abstract, so is Processed) | players, at `reply.processed`: the result out |
| W-55 | wire | `metric evaluation.processed` to `raise events.processed`; type Processed | with an execute | abstract | none (inside the engine: `metric evaluation.processed` and `raise events.processed` cross no boundary); the record reaches the stores only by persisted events |
| CL-5 | closed-loop wire | `listing evaluation.listing` to `reply.listing`, same index; type Listing | with a read, in the closed loop | abstract wire; fed by listing evaluation, bound | players: the listing out |
| W-25, W-26 (existing) | wire | `observation.positions` to `measure inputs.positions`; `observation.observation` to `measure inputs.observation`; present with an execute even where C-K4 and C-K3 are null | with an execute, or its coupling | abstract (Positions, Observation) | world, at observation's ports; the wire itself is inside the engine |
| Processed | type, new | an interpreted result, a ruling, or none | n/a | abstract | players, at `reply.processed` only; none elsewhere |
| Listing | type | one actor's listing, rows with $\mathrm{Rel}_a$'s values | n/a | abstract (FA-1 tiers it, spec 4.3) | players |
| MeasureInputs, widened | type | the pattern's generic input to the process hook | n/a | abstract | custodian, at `oracle calls.questions` (hosted oracles) |
| Measures, widened | type | the process hook's raw output with the scoped context | n/a | concrete (fixed by the game's interpret hook) | custodian, at `oracle calls.raw` (hosted oracles) |
| Listing's rows, widened | type | rows of the pattern's generic types | n/a | abstract | players |
| Result, widened | type | $d$ with the move result, and on a permissible decision the listing or `processed`, filtered | n/a | abstract | players |
| $\mathrm{Rel}_a$ | declaration | per action, $\subseteq K \cup \{\sigma, y\}$; default as in 1.1; observation also reads it | n/a | concrete | none (declarations of the rules; they arrive as versioned mandate through the custodian) |
| each action's kind | declaration | write, read or execute | n/a | concrete | none (as $\mathrm{Rel}_a$: with the declarations of the rules) |
| each execute's hooks | declaration | when, scope, process, interpret | n/a | when, scope and interpret concrete; process bound | none for the declaration (with the declarations of the rules); the hosted oracle is the custodian's, at `oracle calls` |

The additions list adds no block. The count of blocks stays twenty (FR-46).

The declaration fields `Hooks.metric`, `Hooks.reads`, `Hooks.latency`, `Condition.y` and the `derive` callables (`EventKind.derive`, `LogRule.derive`) are parts of the hooks pattern and of the functional declarations, not additions to FA-1's list. The other public fields of the declaration classes are the functional declarations' own: `Action.params` is $P_a$, `Condition.fn` is the condition's map $\varphi$, `Metric.beta` and `Metric.eps` are a metric's input names and its acceptable range, and `Action.valid` checks the parameters' values ($X_k$).

## 5. New terms, for the glossary (D-7)

| Term | Symbol | Meaning |
|---|---|---|
| relevant information | $\mathrm{Rel}_a$ | the variables, among $K$, $\sigma$ and $y$, relevant to taking action $a$; declared beside its writes; by default its guards' reads (with $y$ where a condition reads it), its writes and the positions, and $y$ for $a_y$ |
| listed variables | $\mathrm{Listed}$ | a role's reads at a stage: the union of $\mathrm{Rel}_a$ over the actions the role is granted there |
| action kind | | write, read or execute: what an action is expected to do; each is a tool call |
| write action | | an action that changes the state: today's actions |
| read action | | a lookup of what is held; starts nothing, returns at once, writes nothing; the listing is its query form |
| execute action | | an action that kicks off an oracle's run; its result comes at once or later, at a latency the game declares (the scope's "cost"; `Hooks.latency`); writes nothing to the domain |
| considering | | an execute over one candidate action or several, returning each one's result to inform the choice |
| oracle | | the bound code an oracle pattern runs, hosted by the custodian: a machine outside the game |
| oracle pattern | | an oracle named by its hooks, with generic types; the metric is one filling |
| hook: when, scope, process, interpret | | when: stage, affordance, grants and guards; scope: what the oracle is given, from the domain and the process state; process: the run; interpret: the processed result, in context |
| scoped context | | what the board attaches to an oracle's input from the domain and process state |
| Processed | | the type of an interpreted result, a ruling, or none |
| ruling | | a form a processed result may take: a judgement of a candidate action, not a measurement |
| job | | the run a long-running oracle holds, answered by a later execute that asks that oracle |
| expected-metric impact | | $\hat L$ and $\Delta$ of a considered action: the first execute example, in the glossary's "estimate" sense |
| soldered | | a block the base alone fills; its tier is abstract (the board, D-1) |
| base component | | a block that is the base's fixed computation driven by a game's declarations in forms the base fixes; its tier is concrete |
| function slot | | a slot of kind function: a concrete block whose declaration carries a map the game writes (a named condition, a conditioning map, a position map); distinct from the glossary's policy-map, the roles slot and the ledger slot |
| slot kinds | | the kinds of slot: function, sensor, actuator, oracle, custodian (and request and disturbance input, unassigned) |
| listing (type) | $\Lambda$ | existing; its tier becomes abstract and its rows gain $\mathrm{Rel}_a$'s values |

*(default)* The glossary may keep "listing" and "estimate" as they are, with the senses above in their entries; kind and hook names are given here without symbols, for D-7 to settle.

## 6. Flagged

Nothing below is added. Each carries its state: resolved or ruled (with the ruling), or open.

- **F-1. The cost of an execute (resolved: `Hooks.latency`, 26 Dec 23:30 (3)).** FA-1 item 2 says an execute's result comes at once or later at a latency the game declares (the scope's "cost"; `Hooks.latency`). The additions list has no declaration for that cost. Either it is part of the execute's hooks, or it is not declared in FA-1.
- **F-2. Where a candidate set is declared (resolved: the execute's parameters, 26 Dec 21:35 (2)).** Considering takes one candidate or several; which declaration carries the set is not on the additions list. Reading it as the execute's parameters $P_a$ needs a parameter value that is a set of moves; the widened types name MeasureInputs, Measures, the listing's rows and Result, not Draft or Move.
- **F-3. The hooks' blocks (resolved: section 1.3's mapping, 26 Dec 21:35 (3)).** The additions list names no block for when, scope, process and interpret. Section 1.3's mapping (the existing checks; measure inputs; oracle calls; metric evaluation) is this amendment's reading, from "the metric blocks are its components"; settled: `processed` is a port of metric evaluation (21:35 (3)). A new block is not proposed.
- **F-4. W-25 and W-26 in a minimal game with an execute (resolved: present, `resolution.minimal(execute=True)`, section 7).** The amendment makes them present with an execute, which conflicts with wiring rule 2 and with the minimal game's removal of them. The rule's amendment is stated in 3.1 but not added to the additions list's sections beyond 4.3; the wire count of FR-46 ("47") becomes conditional.
- **F-5. Node for `processed` (open: N-15 widened, no new node).** Section 5.3 has no node for Processed. This record puts it on N-15 widened; a distinct node is the alternative, and the node count of 5.1 (26 templates) changes with it.
- **F-6. Where read and execute events belong (resolved: the existing actuation event, no partition without a case; 26 Dec 22:29).** A read and an execute name a case or not: a lookup of positions, or of the listing, names no case, like the measurement (DEP-20), and its actuation event's partition is open, as is a refused one's.
- **F-7. Default $\mathrm{Rel}_a$ and $y$ (ruled for the default; the declared-$\mathrm{Rel}_a$ case is open).** The default includes $y$ where a guard's condition reads it under C-K4, and for $a_y$ (PM default of 26 Dec 21:35 (5), `work-packages/WP14d-decisions.md`). What remains open: a declared $\mathrm{Rel}_a$ that names $y$ with no condition reading it is not a check, so W-20 is absent, and whether such a read passes through observation's `last` or by another path is not fixed by the list.
- **F-8. Name of the new subsection (open: "4.6a" is a working name).** The scope says "a subsection beside 4.6"; "4.6a" is a working name here, and spec 4.6 itself is unchanged.
- **F-9. Name clash (open).** `spec.md` 7.1 speaks of "the mission's amendments (D-10)" meaning WP14c's D-10; WP14d's D-10 is this record. No change is proposed; D-9 may rename one.
- **F-10. Execute's actuation without a case (resolved: section 7, "No case"; 26 Dec 21:35 (4)).** An execute of no case or of a placeless move at $\varnothing$ reads the stage $\varnothing$ for its grants, as the measurement does; the list gives no rule for this.
- **F-11. Considering reveals the estimate for candidates beyond the actor's grants (ruled in section 7, accepted by the PM).** Because the expected-metric execute checks neither a candidate's affordance nor its grant (section 7), the actor's information set exceeds $\mathrm{Listed}(\alpha, s)$, which is $\mathrm{Rel}_a$ over the *granted* actions: a worker who considers `approve` learns its $\Delta$. This is an information-structure consequence, accepted. The actor's metric estimate of an ungranted candidate is its own view of the state and writes nothing (I-2, I-4); granting is unchanged. A role at a stage that wants candidates filtered to its grants chooses them itself.

## 7. Decisions taken in implementation

Taken by WP14d-U8a (reads, `spec/logical/listing.py`); each is inside the additions list and none adds a block, wire, type or tier.

- **Kind and Rel_a are fields of the action.** `Action.kind` is write (the default), read or execute; `Action.rel` is the declared Rel_a, and `GameDeclaration.rel(name)` gives it or the default of section 1.1 (the guards' K_phi, `y` where a condition reads it, the writes, the positions; `a_y`: `y` and the positions). `GameDeclaration.listed_variables(role, stage)` is the union over the actions granted there, `a_y` through its stage-free grant. A read declares no values, no `wr` and no rule, which the declaration enforces.
- **A read takes the existing move result that writes nothing.** The systems of record answer `no write` (already in `ACTUATED`), so the actuation event is the resolution's existing `actuation` event, recorded by a rule naming `actuation` or by verbose persistence (a persisting hookup bound) and otherwise not. Advance applies no tau to a read, so no case moves and `y` is held; `n` still counts the action. Only an action-triggered E_P event can name a read: no stage changes and no variable is actuated.
- **A read may name no case** (default 4 of the PM row): intake does not require the case held, the role check reads the empty position, and the state check needs no scope or tau. Its listing is whole; a read of a case is filtered to that case's rows and the rows of no case (the measurement's).
- **Observation reads Rel_a for a game that declares a read.** The sensors' reads (`GameDeclaration.reads`, `records`) gain the K variables of Rel_a only then, so a game with no read keeps the reads it had and the reduced examples still equal the functional ones port for port.
- **Listing evaluation is `logical.listing.evaluate(binding, state, credential)`.** It reads the bound `identify` and `observation` slots, so `board` returns a `Declared` binding (a `LoopBinding` that keeps its declarations). A row is for each case's action that Aff_P affords and the actor's roles hold, with the parameters' names and the Rel_a values; a row is the resolution's check of the action moved with no parameter values (G-11), so its verdict reflects Aff_S, which observation computes for that move, and its warnings and estimate are the state check's and the rule's (none where the write values come from parameters). `reply` is the base's, extended: with `listing` fed and a permissible decision it returns the rows filtered to the move; otherwise the plain decision with the move result. `run_with_listing` and `run_read` are one slice of the loop, with CL-5 fed.
- **Not covered by U8a:** T-1 to T-4, T-6, T-14 to T-17 (executes, oracles, W-54 and W-55), and the considering half of T-9 and the execute half of T-7: U8b, below. T-17 (the crew loop) is a later unit's.

Taken by WP14d-U8b (executes, `spec/logical/oracles.py`); each is inside the additions list and the PM defaults of 26 Dec, and none adds a block, wire, type or tier.

- **An execute declares `Hooks`.** `Action.kind="execute"` carries `Action.hooks`: `scope` (the context to the items the oracle is given), `interpret` (the oracle's output in context, to a Processed value), the `latency` (`immediate` or `later`: when the result comes; the "cost" FA-1 item 2 says a game declares) and the variables its scope reads (`metric` for the metric's). *when* is the action's own `at`, `guards` and grants. *process* is the deployment's bound slot: `components.oracle_calls(oracles, processes)`, the process hook of each execute by name, and the metric's oracles on each item where none is bound. An execute declares no write values, no `wr` and no rule, as a read declares none.
- **Scope is measure inputs, interpret is metric evaluation.** Measure inputs runs the scope hook for an execute (after the first stage, W-24) and metric evaluation runs the interpret hook, giving `processed` and neither `estimate` nor `metrics` (I-1). A game with an execute and no metric part has the metric blocks filled by the hooks, with C-K3 and C-K4 cut (as `resolution.minimal(execute=True)`); `components.board` binds an empty oracle family where it is given none.
- **Candidates and results are plain data.** The candidates of `consider` are the execute's parameter `candidates` (one `Act` or several), no new type. The scoped context is `Scoped` (items with the measure inputs now and as if), the process output is `OracleRaw`, and the Processed value is `ProcessedResult`, one `Answer` per item: candidate, case, value (`Estimated` for the expected metric) and ruling. They are values of the widened types, tuples or dataclasses.
- **The expected metric is one computation.** `oracles.questions_for`, `estimate` and `rule_verdict` are what the resolution's measure inputs, metric evaluation and rule check run, so an action under a rule has the resolution's estimate in whole (reads included) and any other follows spec 2.3's formula. A candidate that is not a write action (undeclared, the measurement, a read, an execute), malformed, or of a case not held has a row with a refusal and no value; the others are computed. **F-11:** a candidate's affordance and guards are not checked (the estimate is defined off Aff_P); crew-stations section 10's question is answered by the formula, and a role at a stage that wants only the permissible candidates reads the listing. The ruling of a candidate is the rule's verdict on its Delta, where a rule is declared, and none otherwise.
- **Reply filters by the move.** `reply` returns `processed` on a permissible decision only, filtered by `ProcessedResult.filtered`: the answers of the move's named candidates, or else those of its case and of no case. A refusal returns none, and no oracle runs after a refusal.
- **Raise events and the ledger rules.** The decision's event carries `processed` only when one was computed, so every game with no execute has the payloads it had. A log rule may name the field `processed` (none for a decision with no result), and an event kind may name it in its fields; no other event carries it. A read's or execute's actuation is the existing `actuation` event.
- **No case.** An execute may name no case, as a read does: no partition, granted by the stage-free grants, and its observation records are those of the metric's variables on every held case.
- **Long-running oracles.** `oracles.Jobs` stands for the custodian-hosted oracle: `start` (latency `later`) holds a job under a ticket and `ask`, a later execute's process hook, returns it. The held state keeps no ticket and no result.
- **Flagged, not changed. F-12:** with a metric part and no execute, `resolution.py` gives W-54 and W-55 no coupling to cut, so they remain in the reduced resolution and carry none; T-14's "absent otherwise" holds for a game with neither a metric part nor an execute. **F-13:** a sensor bound to its own action table (the sensing example's `Watch.reads`) cannot serve an execute it does not know, so T-2 runs on the other reduced examples, with the minimal, eligibility and traceability examples given `peek`.
- **New terms for D-7:** hooks (the declaration), scoped items, answer, candidate (of a considering), process hook (the deployment's binding of an execute), latency (immediate or later; not the metric, whose functional alias is `cost`).

Taken by WP14d-U8c2 (the review's results); each is inside the additions list, and none adds a block, wire, type or tier.

- **Board configuration options, not additions.** `GameDeclaration.rule_reads`, `role_reads`, `token_reads`, `not_evaluated`, `measurement_case`, `records`, `sensed_for` and `sigma_reads` are board configuration options for behaviours of the base components, each with the base behaviour as its default. They are outside FA-1's additions list, and they are not blocks, wires, types or tiers. They exist because R-2 holds the reduced examples to the functional examples' exact outputs, so each example's departure from the base behaviour is a declared option and not a different component. They are glossary terms (D-7) and are listed in D-9 as the price of R-2 (PM ruling, 26 Dec 23:30). `sigma_reads` is `"all"` or `"case"`: which positions the checks read, every held position or the move's case only; the base behaviour is `"all"` (PM ruling, 27 Dec 00:10).
- **`Hooks.latency`, not `cost`.** An execute's declared latency is `"immediate"` or `"later"`; it was first named `cost`, which clashes with the functional glossary's alias `cost` of the metric, and is renamed (PM ruling, 26 Dec 23:30). It resolves F-1 above.
- **The listing rides on any permissible decision, on the state before the resolution.** Listing evaluation reads the state before the resolution. A permissible write returns the rows as they stood before its actuation, and a permissible decision that is not actuated (the move result of the systems of record is not an actuation) still returns the rows. A measurement move, which names no case, gets the whole listing. Each statement has one pinning test in `test_logical_fa1_invariants.py`.
- **F-11 (ruled, accepted by the PM; resolves section 6's F-11).** A candidate's affordance and guards are not checked by the expected-metric execute: the estimate follows the formula for any write action on a held case. Its information-structure consequence, an actor's estimate of candidates beyond its grants, is recorded in section 6.
