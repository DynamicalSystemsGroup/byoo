# D-3: Crew stations

> The seat views of this picture are documentation: the listing views in `tests/support` produce them until the documentation generator takes them over.

| | |
|---|---|
| **Status** | WP14d, deliverable D-3 (`work-packages/WP14d-scope-of-work.md`). Accepted by the chief engineer through A-14 on 27 Dec 2026 at 16:27 (`work-packages/WP14d-decisions.md`) |
| **What it is** | Each role of the crew at a stage, with its granted actions, its listing, its procedures by state and the executes that weigh alternatives; how a role's listing is derived from declarations; how the loop closes through the crew; what a role at a stage may never see or do; a worked table of listings checked by script; one binding, whatever fills the slots |
| **Serves** | G3 and G4; R-7, R-16 and, through them, R-8 to R-10 |
| **Traces to** | FA-1 (items 1 to 3, I-1 to I-5); `notes/mission-2/functional/spec.md` (2.2, 2.3, 2.5, 4.1, 4.6, 4.10, 5.2); the chief engineer's directions of 26 Dec, 18:13 to 18:41, cited by time |
| **Adds** | No block, wire or type. Everything below is derived from the specification, FA-1's additions list, or a direction (R-4). New terms (role at a stage, granted action, listed variables, guard on a live action, procedure, consider) go to D-7 |

**How to read it.** Symbols are the glossary's, in its senses. $\mathrm{Rel}_a$ is FA-1's relevant information of action $a$. $\Gamma^{\ast}$ is the grants with each stage-free grant expanded to every stage (spec 2.5). A position is $\zeta = (s, q, \vartheta)$ and $\mathrm{stg}(\zeta) = s$. Section 9 lists what the generator and the tests check; section 10 lists what is flagged and not decided.

## 1. The frame: a crewed simulator

A crewed flight simulator has seats; each seat is a role, comes with its instruments and knobs, and follows operating procedures that depend on the state (18:13). The analogy pictures the seat views, which are documentation (the note at the head of this record); it names no mode of byoo. A game is bound once, over whatever fills its slots (section 8). In byoo the crew operates the game's SOP. The players are controllers in a closed loop, the analysis is feedback, and the world is what the loop controls (18:37, 18:40). A seat is a role as the roles slot declares it (spec 2.5), seen at a stage. Four things make up a seat, and each is read off declarations that already exist or that FA-1 adds. The glossary's words for the picture: a seat is a role at a stage, a knob a granted action, the instruments the role's listing, the panel its listed variables, and an interlock a guard on a live action; the sections below use them.

| A seat's | Is | Derived from | Direction |
|---|---|---|---|
| knobs | the actions the role may take at a stage, by name | the grants $\Gamma$ (C-K1), expanded to $\Gamma^{\ast}$ (spec 2.5); with FA-1, read and execute actions too | 18:13, 18:17 |
| instruments | the panel: the slice of the state the role needs at the stage to decide | $\mathrm{Rel}_a$ of the granted actions (FA-1 item 1), read through read actions | 18:16, 18:17 |
| procedures | what the process affords at the position, and what must hold first | $\mathrm{Aff}_P$, $\tau_a$, $\mathrm{guard}$, $\mathrm{Sc}$ (spec 1.4, 1.5, 2.2); presented as the listing's rows (spec 4.10) | 18:13 |
| considering | executes that call oracles on one candidate action or several, returning each one's result | FA-1 item 2 and 3: execute kind, the oracle pattern, the expected-metric impact (spec 2.3) | 18:20 to 18:26, 18:38 |

The base holds no strategy (spec 5.2): the player behind a role at a stage is a person or an agent, or a scripted strategy in a run of an example or a test. A role at a stage is what that player is given to work with, never what it decides.

## 2. How a role's listing is derived

### 2.1 The algorithm, in prose

The inputs are the game's declarations only: $R$, $\mu$, $\Gamma$; the actions $A$ with their kind (write, read or execute, FA-1 item 2), $\mathrm{Aff}_P$, $\tau_a$, $\mathrm{guard}$, $K_\varphi$, $\mathrm{Wr}$, $\mathrm{Sc}$, $\mathrm{rule}$; and, where a game declares one, $\mathrm{Rel}_a$. The deployment supplies nothing: a role's listing is a function of the game.

1. **Expand the grants.** Take $\Gamma^{\ast}$. With the role part null, or declared empty, the one role $\mathrm{none}$ holds every action, every place and $a_y$ at every stage (spec 2.5), so the crew has one role. With roles declared and C-K1 null, every actor has that unrestricted view whatever its roles, and the roles only sort actors into populations.
2. **Granted actions.** For role $r$ and stage $s \in S_\varnothing$, the granted actions are the names granted there.
3. **Live actions.** At a position $\zeta$ of a case, the live actions are the granted actions the process affords at $\zeta$ (and the places declared at $\zeta$). A granted action not afforded is shown as such: the grant exists, the process does not afford the action here. The measurement $a_y$ names no case, so the role check reads $\varnothing$ for it (spec 2.5): its grant is $(r, a_y, \varnothing) \in \Gamma^{\ast}$, and it is live at every position.
4. **Relevant information.** For each action take the declared $\mathrm{Rel}_a$. When undeclared, take the default of FA-1 item 1: what the action's guards read (with $y$ where a guard's condition reads it under C-K4), its writes, and the positions; for $a_y$ it includes $y$. A declared $\mathrm{Rel}_a$ replaces the default whole (R-7).
5. **Listed variables.** The listed variables at stage $s$ are the union of $\mathrm{Rel}_a$ over the granted actions at $s$, the measurement's included where granted.
6. **Procedures.** For each live action, read from the process: where it leads ($\tau_a$), what it writes and the scope it must stay in ($\mathrm{Wr}$, $\mathrm{Sc}$), the guards (MUST and MUST NOT block, SHOULD and SHOULD NOT warn, spec 1.5), and the metric rule if the action has one. These are the columns of a listing row (spec 4.10): the first stage's verdict, its reasons and warnings, and the estimate where $\mathrm{rule}(a)$ is defined.
7. **The actor.** An actor holding several roles has the union of its roles' listings at the stage, as $U_R$ takes $\exists\, r \in \rho(\alpha)$ (spec 2.5). Actors with the same roles are one player type and have the same listing (CON-11).

### 2.2 The same, pseudo-formally

$$
\mathrm{Kn}(r, s) = \{\, a \in A \cup \mathrm{Pl} \cup \{a_y\} : (r, a, s) \in \Gamma^{\ast} \,\}, \qquad s \in S_\varnothing .
$$

$$
\mathrm{Live}(r, \zeta) = \big(\mathrm{Kn}(r, \mathrm{stg}(\zeta)) \cap (\mathrm{Aff}_P(\zeta) \cup \mathrm{Pl}_{\zeta})\big) \;\cup\; (\mathrm{Kn}(r, \varnothing) \cap \{a_y\}) .
$$

$$
\mathrm{Rel}_a^{0} = \{\sigma\} \cup \mathrm{Wr}(a) \cup \bigcup_{(\cdot,\, \varphi) \in \mathrm{guard}(a)} \Big( K_\varphi \cup \big[\{y\} \text{ if } \varphi \text{ reads } y\big] \Big), 
$$

and $\mathrm{Rel}_a$ is $\mathrm{Rel}_a^{0}$, except that a $\mathrm{Rel}_a$ the game declares replaces it whole.

$$

$$
\mathrm{Kn}^{\ast}(r, s) = \big(\mathrm{Kn}(r, s) \setminus \{a_y\}\big) \cup \big(\mathrm{Kn}(r, \varnothing) \cap \{a_y\}\big), \qquad \mathrm{Listed}(r, s) = \bigcup_{a \,\in\, \mathrm{Kn}^{\ast}(r, s)} \mathrm{Rel}_a \;\subseteq\; K \cup \{\sigma, y\}.
$$

For the measurement the default is $\mathrm{Rel}_a^{0} = \{y, \sigma\}$ for $a = a_y$, since $a_y$ writes $y$ and has no guards (spec 2.3, 4.6). For an actor, $\mathrm{View}(\alpha, s) = \bigcup_{r \in \rho(\alpha)} (\mathrm{Kn}, \mathrm{Live}, \mathrm{Listed})(r, s)$. Each map is a finite union and intersection of declared sets, so the view is computable from a game with no deployment, and a change to one grant or one $\mathrm{Rel}_a$ changes only the views it enters.

What the listed variables contain. They name variables, and a read returns their values: for the case in question, the observation's records for the variables in $K$ with each record's token, source and the index $n$ of the resolution that read it (spec 1.1; C-B1.5; `Read.time` holds that resolution index, not a clock time), the position $\sigma_c$, and $y$ with $\mathrm{idx}(y)$, which are exact (spec 1.2). Other cases' records and positions reach the listed variables only where a condition or metric declares them (spec 1.1; DEP-6). The values are the belief's, never the world's (CON-6), and may be stale (CON-8); the token and the resolution index let the role see how old, in resolutions.

### 2.3 Reads and executes are granted actions too

Reads and executes are tool calls of the rules: afforded by stage, granted by role, checked like any action (18:17, FA-1 item 2). They are in $\Gamma^{\ast}$ like the writes, so the derivation above covers them without change.

- **The listing is the first read.** A read of the listing $\Lambda$ (spec 4.10) returns for each running case a row for each action the role holds, with the verdict, reasons, warnings and the estimate where a rule is declared, and now the values of $\mathrm{Rel}_a$: the listed variables. It is evaluated by listing evaluation on CL-1 and CL-2, delivered to the player on CL-5 (to reply) and CL-3 (to the refilled request), and it is the actor's own (I-4).
- **A role at a stage with listed variables and no read grant** has a listing it cannot read. That is a diagnostic of the game, never a refusal (spec 4.7; CON-31).
- **Considering** is an execute granted and afforded like any action (18:38). Section 5 treats it.

## 3. Procedures by state

The rules are the procedure book (18:13). A procedure is a state, an action the role may take there, and what must be true first, and the base derives all of it:

| The role is at | The book says | Derived from |
|---|---|---|
| a case's position $\zeta$ | the actions afforded there, and where each leads | $\mathrm{Aff}_P(\zeta)$, $\tau_a$ (spec 1.4) |
| the same position | what each action must find true: MUST and MUST NOT guards block it; SHOULD and SHOULD NOT warn | $\mathrm{guard}(a)$, $\varphi$ read at $(\hat x, c)$ (spec 1.5) |
| the same position | where each action may write | $\mathrm{Sc}(\zeta; a, p)$, $\mathrm{Wr}$ (spec 2.2) |
| the same position | what an action's estimate must show, where a rule is declared | $\mathrm{rule}(a)$ on $\Delta$ (spec 2.3, 1.5) |
| none live | nothing to take: the role watches, reads and, if granted, considers | $\mathrm{Live}(r, \zeta) = \varnothing$ |

The procedure changes only when an actuation moves the case (C-B5.16, spec 1.4), and the role sees the change in its next listing. A closed case may still be afforded actions and re-entered (spec 1.4), so a game with re-entry has no stage at which every role stands down (R-16's game). Statuses refine $\mathrm{Aff}_P$ but not grants, which name a stage only: in the eligibility example the granted actions are the same at both review statuses and the live set differs (section 7.3).

## 4. The loop through the crew

The base holds no strategy. In operation the crew closes the loop, and in the analysis and in the examples' runs modelled strategies and an emulated world do (spec 5.2; 18:13). One cycle of one role, with the ids of spec 5.2 and FA-1:

| # | The player | What byoo does | Wire |
|---|---|---|---|
| 1 | **Reads** its listing, with the values of the listed variables | listing evaluation runs intake to rule check on the held state and world carried in, and stops before decide (except the rule check for a write whose values come from parameters, which a row has none of: the row's `unevaluated` names it); the rows return on a permissible decision, filtered to the decision's move (I-3), as the actor's own (I-4) | CL-1, CL-2 in; CL-5 to reply; CL-3 to request |
| 2 | **Considers** one candidate or several: an execute whose candidates are carried as its parameters, in the draft's payload | the oracle chain runs for each (section 5); results reach reply on W-54, only on a permissible decision | W-54; CL-4 |
| 3 | **Chooses** a move, by its own strategy, informed by the rows and the results | nothing: byoo holds no strategy (spec 5.2) | |
| 4 | **Actuates** it as a write | the eight stages of spec 4.1: role check and state check (the granted actions and guards of the table above), the rule check on the estimate $\Delta$ (a forecast affecting a decision through a declared check, I-1), decide, actuate and advance. The position moves only here | the resolution's wires |
| 5 | **Measures**, when its role holds $a_y$ | the actuation writes $y^{+} = (L(\hat x), n)$, the measured metric: the only write of $y$ (I-1; spec 4.6) | W-30 into decide; the permissible decision into advance |
| 6 | **Reads again**: $y$ is among the listed variables, and a guard may read it (C-K4; DEP-6) | the world has moved by outside change $w_n$ and the dispositions of the systems of record in the meantime (disturbance input), so the new listing differs from what the forecast promised by the residual (spec 6.6) | CL-1, CL-2 |

The estimate of step 2 and the measurement of step 5 never feed each other: no oracle result is written as a measurement or an observation (I-1; 10:27). They meet at the player, who reads both, and in the residual the analysis computes (spec 6.6). That is the loop: the forecast changes the choice, the actuation changes the world, and the measured metric that follows is the feedback on the choice (18:37).

## 5. Considering alternatives

**What it is.** An execute whose candidates, one move or several, are carried as its parameters in the draft's payload, with no new type (the PM default of 26 Dec 21:35 (2), `work-packages/WP14d-decisions.md`) (18:38). It starts an oracle's run, writes nothing to the domain and moves no case (I-2, by the default recorded in the scope), and returns each candidate's result to inform the actor's choice. It is a tool call of its own kind, so a role holds it as a granted action: granted in $\Gamma$, afforded by stage, refused like any action when not (R-8).

**The oracle pattern** (FA-1 item 3), filled by the expected-metric impact, the first example:

| Hook | In general | The expected-metric execute |
|---|---|---|
| when | stage, affordance, grants, guards: the execute is an action | the role holds the execute at the stage; the game declares its guards, if any |
| scope | the domain and process state the question is put on; the board attaches it (the scope's default), not the user's oracle | for each candidate $u$, the as-if belief $\tilde x(\hat x, u)$ and the measure inputs $\beta_i$ names (the metrics' inputs, spec 2.3) |
| process | the oracle, any machine outside the game; the custodian hosts it (18:31) | the metric's measures $\ell_i$, computed by oracles (oracle calls); a long-running oracle holds its job, and a later execute asks it (18:35) |
| interpret | the result in context, given both states | $\mathrm{cond}_i$ and $\varepsilon$: $\hat L(\hat x, u)$ and $\Delta(\hat x, u)$ (metric evaluation), with a ruling where a rule is declared: whether $\mathrm{rule}(a)$ holds on $\Delta$ |

For a candidate whose action is under a rule the values are those the resolution computes (R-9); otherwise they follow spec 2.3's formula, so the estimate is available for any considered action (FR-28 as amended), not only the actions in $\operatorname{dom}(\mathrm{rule})$. The several results come back together, one per candidate, on W-54 to reply and then, as the actor's own result, to its next request on CL-4. They may be recorded as the justification of the choice through W-55 and a ledger rule or verbose persistence, a persisting hookup bound (CON-20; 18:35).

**A worked what-if,** from the game example (`spec/functional/examples/game.py`): worker ana, metrics (remaining, waiting, defects), weights $\nu = (2, 1, 2)$. Case c1 is at doing with no defects, c2 is at queued, and $L(\hat x) = (5, 0, 0)$. She considers two candidates, both afforded and permissible at the first stage:

| Candidate | $\hat L$ | $\Delta$ | $\nu^{\top}\Delta$ | Reading |
|---|---|---|---|---|
| `submit` c1 | (4, 1, 0) | (-1, +1, 0) | -1 | allowed by the rule; one more case now waits for review |
| `take` c2 | (4, 0, 0) | (-1, 0, 0) | -2 | allowed by the rule; no new waiting |

Both pass the directional rule, so the rule does not choose. The metrics conflict (remaining against waiting), and the results let the player choose `take`: the larger reduction, with no new waiting. The execute actuated nothing; the choice is actuated as a write, and the next measurement shows whether the measured change matches $\Delta$. The numbers are the game's measures on this state, and the battery of R-9 and R-16 uses the same example.

## 6. What a role at a stage may never see or do

Each line derives from an invariant of FA-1 or from the specification.

**Never see**

| What | Because | Source |
|---|---|---|
| the world's state $\xi$, or a value without its token, source and time | every decision conditions on the belief; the role reads the values of its listed variables as observed | spec 1.1; CON-6, CON-8 |
| a variable outside its listed variables, by default: the log, the stores, the credentials, the other cases' records not declared | $\mathrm{Rel}_a \subseteq K \cup \{\sigma, y\}$; no check and no update reads the record; the credential never appears in a refusal, an event or the log | FA-1 item 1; spec 5.2 (rule 8), 2.5; CON-18 |
| a listing or an execute's result on a refusal, or for a move other than its decision's | the reply returns them only on a permissible decision, filtered to its move | I-3 |
| another actor's listing | the listing is $\alpha = \psi_n$'s | I-4 |
| another actor's simultaneous choice | no decision node has another actor's decision as parent | spec 5.2 |
| a null where a granted read should return rows | the players' loop is the engine's: listing evaluation runs in `spec/logical/`, and only section 4's resolution null-fills `reply.listing` | I-5; FR-48 |

**Never do**

| What | Because | Source |
|---|---|---|
| write $y$ otherwise than by $a_y$, or write an oracle result as a measurement or an observation | the estimate and the measurement are held apart in value; results reach decisions through declared checks and the players | I-1; spec 1.2, 2.3, 4.6; 10:27, 18:37 |
| change the domain or move a case by a read or an execute | each actuates and writes nothing, by default; a rule naming its actuation's kind records it | I-2 |
| take an action not granted at the stage, or not afforded at the position | refused by the role check and the state check, as for any action; reads and executes included | spec 2.5, 1.5; R-8 |
| reach a variable outside the roles' $\mathrm{Reach}$ | a role reaches the domain only through the process: grants, affordances, writes and scopes | spec 2.2; CON-13; Proposition 1 |
| get a permission from who the actor is | the role check reads roles, name and stage, never the actor, the domain or the measured metrics | spec 2.5; CON-11 |
| hold a strategy in byoo | the strategies are the players' | spec 5.2, 6.5 |

Command and custodian are not roles at a stage: command reaches no request, actuate or advance and acts only through a player's role, and the custodian reaches no decision (D-2; 17:30). Four eyes between persons reads the actor and is outside a role's derivation (R-18).

## 7. The worked table of listings

The table gives, for the examples that declare roles, each role at each position where it holds a case action. It is derived from the examples' own declarations, and the script of section 7.4 regenerates it and compares. Columns: the actions the role holds there (granted), the live ones among them, the guards on the live actions, and the listed variables at the stage, which are the union of the default $\mathrm{Rel}_a$ over all the granted actions (FA-1 item 1). None of the examples declares a $\mathrm{Rel}_a$, a place, a read or an execute, so the listed variables are the default and each granted action is a write; the measurement is in the second table.

### 7.1 Listings by position

| Example | Role | Position | Actions (granted) | Live (afforded) | Guards on the live actions | Listed variables |
|---|---|---|---|---|---|---|
| letters | requester | ∅ | open | open | none | request, σ |
| letters | requester | intake | submit | submit | none | σ |
| letters | drafter | drafting | finish, write | finish, write | finish: MUST has_draft | draft, σ |
| letters | signer | signing | return, send, sign | return, send, sign | send: MUST measured_complete | signature, y, σ |
| eligibility | none | ∅ | amend, release, review, submit | amend | none | changed, draft, released, y, σ |
| eligibility | none | amend/open | amend, release, review, submit | amend, submit | submit: SHOULD changes_something | changed, draft, released, y, σ |
| eligibility | none | review/open | amend, release, review, submit | review | none | changed, draft, released, y, σ |
| eligibility | none | review/approved | amend, release, review, submit | release, review | release: MUST within_acceptable_range | changed, draft, released, y, σ |
| eligibility | none | released/closed | amend, release, review, submit | none | none | changed, draft, released, y, σ |
| traceability | engineer | ∅ | reopen | none | none | evidence, requirements, σ |
| traceability | preparer | ∅ | open, reopen | open | none | evidence, requirements, σ |
| traceability | engineer | analyse | record, reopen, submit | record, submit | submit: SHOULD all_evidenced | evidence, requirements, σ |
| traceability | preparer | analyse | record, reopen, submit | record, submit | submit: SHOULD all_evidenced | evidence, requirements, σ |
| traceability | engineer | review | reopen | none | none | evidence, requirements, σ |
| traceability | preparer | review | reopen | none | none | evidence, requirements, σ |
| traceability | reviewer | review | pass, redirect | pass, redirect | none | σ |
| traceability | engineer | attest | attest, reopen | attest, reopen | attest: MUST all_evidenced, MUST NOT outdated; reopen: MUST outdated | attestation, evidence, requirements, σ |
| traceability | preparer | attest | reopen | reopen | reopen: MUST outdated | evidence, requirements, σ |
| traceability | engineer | closed | reopen | reopen | reopen: MUST outdated | evidence, requirements, σ |
| traceability | preparer | closed | reopen | reopen | reopen: MUST outdated | evidence, requirements, σ |
| game | worker | queued | take | take | none | σ |
| game | worker | doing | fix, submit | fix, submit | submit: MUST no_defects | defects, σ |
| game | reviewer | review | approve | approve | approve: MUST no_defects | defects, σ |
| sensing | watch officer | monitoring | accept, confirm, flag, reject | accept, flag | accept: MUST NOT anomalous; flag: MUST anomalous | accepted, reading_a, reading_b, σ |
| sensing | watch officer | corroborating | accept, confirm, flag, reject | confirm, reject | confirm: MUST corroborated; reject: MUST contradicted | accepted, reading_a, reading_b, σ |

### 7.2 The measurement action

A role holding $(r, a_y, \varnothing) \in \Gamma^{\ast}$ holds the measurement at every position. Its default listed variables are $\{y, \sigma\}$, which join the role's listed variables (`GameDeclaration.listed_variables`) and are shown here, not in the rows above, which are the union over the actions that name a case. The last column shows the variables the metrics read ($\beta_i$), which observation reads for the measurement but which the default $\mathrm{Rel}_a$ of $a_y$ does not name (flagged, section 10).

| Example | Role | Measurement listed variables | Measure inputs read, not in the default listed variables |
|---|---|---|---|
| letters | drafter | y, σ | draft, request, signature, σ |
| letters | signer | y, σ | draft, request, signature, σ |
| eligibility | none | y, σ | cases, draft, released |
| traceability | engineer | y, σ | evidence, requirements |
| traceability | reviewer | y, σ | evidence, requirements |
| game | reviewer | y, σ | defects, σ |
| game | worker | y, σ | defects, σ |

### 7.3 Reading the table

- **letters** (requester, drafter, signer). A baton pass: each role holds one or two stages, and each role has live actions only there. The signer's listed variables are `signature, y, σ`: they carry $y$ because `send`'s guard reads the measured missing parts, and carry no draft. The drafter's carry `draft` because `finish` is guarded by `has_draft`. The measurement is the drafter's and the signer's.
- **eligibility** (the one role `none`). The empty roles slot gives one role holding every action at every stage (spec 2.5), so the granted actions and the listed variables are the same in every row, and only the live set and the guards change with the position and status: `release` is live only at (review, approved) and is guarded by `within_acceptable_range`. A role's listed variables do not narrow when the grants do not.
- **traceability** (preparer, reviewer, engineer). The re-entry is `reopen`: it is granted at every stage but afforded only at attest and closed, so rows at analyse and review show it as a granted action that is not live. The engineer alone attests, with two guards. The reviewer's listed variables at review are `σ` alone, because `pass` and `redirect` write nothing and have no guard (flagged, section 10).
- **game** (worker, reviewer). Two roles and a shared queue. The worker's listed variables at doing have `defects`, read by the guard on `submit`; the reviewer's at review have it for `approve`.
- **sensing** (the one role `watch officer`). Granted every action at every stage, live two at a time: `accept` and `flag` while monitoring, `confirm` and `reject` while corroborating. Its listed variables name both sensors and the accepted value. There is no metric part, so no measurement.
- **minimal** declares no roles. It has the one role $\mathrm{none}$ (spec 2.5), holding every action it affords, and is not in the table.

### 7.4 The checking script and its output

**The check today.** The generator `support.listings` (in `tests/support/`) derives these tables from the logical declarations, and `tests/support/test_support_listings.py` is the check against them (the 25 listing rows and the 7 measurement rows), run from the repository root as `uv run --frozen pytest -q tests/support/test_support_listings.py`. The script below is kept as the record's own derivation, from the functional examples, and is no longer the check.

The script reads the five examples' declarations (their grants, affordances, guards, the variables each condition reads, the writes), applies the algorithm of section 2.1, and compares the result with the two tables of this file. Run from the repository root, with the script saved as `listing_tables.py` in a scratch directory (a file of its own, not the generator `tests/support/listings.py`), as `PYTHONPATH=spec uv run --frozen python listing_tables.py notes/mission-2/logical/crew-stations.md`.

```python
"""Derive each role-bearing example's listing table from its declarations; compare with D-3's table.

Run from the repository root:  PYTHONPATH=spec uv run --frozen python listing_tables.py [crew-stations.md]
"""

import sys
from pathlib import Path

from functional.examples import eligibility, game, letters, sensing, traceability

A_Y, SIGMA = "a_y", "σ"


def guards_of(mod):
    return {a: [(s, f.__name__) for s, f in g] for a, g in mod.GUARDS.items()}


def beta_of(mod):
    """The variables the metrics read (β_i), for information beside the measurement's listed variables."""
    if mod is game:  # remaining and waiting bind σ; defects binds defects
        return {SIGMA, "defects"}
    b = mod.BETA
    return set(b) if isinstance(b, tuple) else set().union(*(set(v) for v in b.values()))


def shape(mod, aff, guards, kphi, wr, ready=()):
    """One example's declarations in one shape: Γ, Aff_P by position, guards, K_φ, Wr, y-reads."""
    return {
        "grants": mod.GRANTS,
        "aff": aff,
        "guards": guards,
        "kphi": kphi,
        "wr": wr,
        "ready": ready,
    }


def params_written(mod):
    """Wr(a) is the parameter of its variable's name (spec 1.4's examples)."""
    return {a: set(p) & set(mod.K) for a, p in mod.PARAMS.items()}


def declared(mod):
    if mod is letters:
        wr = {a: {v} for a, v in mod.WRITES.items()}
        return shape(mod, mod.AFFORDED, guards_of(mod), mod.K_PHI, wr, mod.READS_Y)
    if mod is eligibility:
        return shape(mod, mod.AFFORDED, guards_of(mod), mod.K_PHI, mod.WR, mod.READS_Y)
    if mod is traceability:
        return shape(mod, mod.AFFORDED, guards_of(mod), mod.K_PHI, params_written(mod))
    if mod is game:  # each action departs from one stage; no_defects reads the case's defects
        aff = {None: set(), **{s: set() for pair in mod.TAU.values() for s in pair}}
        for a, (s, _) in mod.TAU.items():
            aff[s].add(a)
        guards = {a: [("MUST", "no_defects")] for a in mod.GUARDED}
        return shape(mod, aff, guards, {"no_defects": {"defects"}}, params_written(mod))
    kphi = {k: set(v) for k, v in mod.K_PHI.items()}  # sensing
    return shape(mod, mod.AFFORDED, guards_of(mod), kphi, mod.WR)


def rel(d, a):
    """Rel_a by default: what a's guards read, its writes and the positions."""
    out = {SIGMA} | set(d["wr"].get(a, ()))
    for _, phi in d["guards"].get(a, ()):
        out |= d["kphi"][phi] | ({"y"} if phi in d["ready"] else set())
    return out


def rows(name, mod):
    d = declared(mod)
    roles = sorted({r for r, _, _ in d["grants"]})
    out = []
    for key in d["aff"]:  # a position key: None, a stage, or (stage, status)
        stage = key[0] if isinstance(key, tuple) else key
        label = "∅" if key is None else "/".join(key) if isinstance(key, tuple) else key
        for r in roles:
            granted = {a for (q, a, s) in d["grants"] if q == r and s in (stage, "*") and a != A_Y}
            if not granted:
                continue
            live = granted & d["aff"][key]
            guarded = "; ".join(
                f"{a}: " + ", ".join(f"{s} {p}" for s, p in d["guards"][a])
                for a in sorted(live)
                if a in d["guards"]
            )
            listed = sorted(set().union(*(rel(d, a) for a in granted)) - {SIGMA}) + [SIGMA]
            out.append(
                (
                    name,
                    r,
                    label,
                    ", ".join(sorted(granted)),
                    ", ".join(sorted(live)) or "none",
                    guarded or "none",
                    ", ".join(listed),
                )
            )
    measure = []
    for r in roles:  # a_y names no case: the role check reads ∅ for it
        if any(q == r and a == A_Y and s in (None, "*") for q, a, s in d["grants"]):
            beta = sorted(beta_of(mod) - {SIGMA}) + ([SIGMA] if SIGMA in beta_of(mod) else [])
            measure.append((name, r, "y, " + SIGMA, ", ".join(beta)))
    return out, measure


EXAMPLES = (
    ("letters", letters),
    ("eligibility", eligibility),
    ("traceability", traceability),
    ("game", game),
    ("sensing", sensing),
)
ROWS, MEASURE = [], []
for n, m in EXAMPLES:
    r, ms = rows(n, m)
    ROWS += r
    MEASURE += ms


def line(cells):
    return "| " + " | ".join(cells) + " |"


def parse(text, head):
    """The data rows of the table whose header starts with ``head`` in the document."""
    lines, i = text.splitlines(), None
    i = next(k for k, s in enumerate(lines) if s.startswith(head))
    got = []
    for s in lines[i + 2 :]:
        if not s.startswith("|"):
            break
        got.append(s)
    return got


if len(sys.argv) < 2:  # print mode
    for r in ROWS:
        print(line(r))
    print()
    for m in MEASURE:
        print(line(m))
else:
    text = Path(sys.argv[1]).read_text()
    for what, derived, head in (
        (" listing rows", ROWS, "| Example | Role | Position"),
        (" measurement rows", MEASURE, "| Example | Role | Measurement listed variables"),
    ):
        want, got = [line(c) for c in derived], parse(text, head)
        assert got == want, (
            what,
            [g for g in got if g not in want],
            [w for w in want if w not in got],
        )
        print(f"{len(got)}{what}: the table in {sys.argv[1]} matches the declarations")
    for n, _ in EXAMPLES:
        print(
            n,
            sum(r[0] == n for r in ROWS),
            "listing rows,",
            sum(m[0] == n for m in MEASURE),
            "measuring roles",
        )
```

Output:

```text
25 listing rows: the table in notes/mission-2/logical/crew-stations.md matches the declarations
7 measurement rows: the table in notes/mission-2/logical/crew-stations.md matches the declarations
letters 4 listing rows, 2 measuring roles
eligibility 5 listing rows, 1 measuring roles
traceability 11 listing rows, 2 measuring roles
game 3 listing rows, 2 measuring roles
sensing 2 listing rows, 0 measuring roles

With the drafter's listed variables cell changed from `draft, σ` to `σ`, the same run stops:
AssertionError: (' listing rows', [... drafter | drafting | ... | σ |], [... drafter | drafting | ... | draft, σ |])
```

## 8. One binding, whatever fills the slots

The game is one object, and one `bind(decl, sensors, actuators, custodian, *, oracle_calls=None, afforded=None)` binds it (18:13; G4, R-10; LR-40). `bind` checks no filling's type or origin: any object that offers what the slot's contract asks of it is bound, and nothing in the binding says what filled it, so there is no mode and no seal. What fills a slot is the filling's own: in the examples and the tests an emulated world, at a fieldsite the real world. A role's listing is a function of the game (section 2), so it is the same under either filling.

| | An emulated world (the examples and the tests) | The real world (a fieldsite) |
|---|---|---|
| the game | the declarations | the same declarations |
| the binding | `bind`, over these fillings | `bind`, over these fillings |
| sensors: observation's adapters, the disturbance input, the clock sensor | an emulated world: the world, supplying the outside change, with the sensors bound apart so one can be faulted alone, drifting and departing from the declared writes, as `support.world.emulated_world` does (D-4) | real sensors reading the systems of record |
| actuators: actuate's adapters | emulated systems of record answering for the declared writes | real actuators |
| oracles | the same slot, hosted by the custodian | the same slot, hosted by the custodian |
| the players: request | scripted or modelled strategies $\pi_\alpha$ and an arrival order $\psi$ (spec 5.2, 6.5) | people and agents in the roles |
| identity and storage | shared emulated fittings (the scope's default) | the custodian's real ones |
| a role's listing | $\mathrm{Kn}$, $\mathrm{Live}$, $\mathrm{Listed}$ from the declarations | identical |
| where the values of the listed variables come from | the emulated sensors | real sensors |

The emulated world is a tool of the tests and of the examples (`tests/support/` and each example's own), not a component of byoo; a role's listing is documentation (the note at the head of this record).

Two consequences. First, a crew trained and tested over an emulated world meets the same granted actions, listed variables and procedures over the real world: the same game bound over a second source gives the same role's listing (R-10), and the only change is the source of the numbers in the listing. Second, an example's sensors and actuators rebind to a second source with the game unchanged (R-10), and the binding is the same call over either.

## 9. Test hooks

What the generator and the tests check, numbered for R-7 and R-16 and the requirements they lean on.

1. **Role's listing generated (R-7).** For each role-bearing example (letters, eligibility, traceability, game, sensing), the generator (`tests/support/listings.py`) produces per role and stage the granted actions, the live set, the procedures (guards, destination, write scope, rule form) and the listed variables from its declarations, and the result equals this file's table (section 7), as `tests/support/test_support_listings.py` checks; the script of 7.4 passes on the file.
2. **Granted actions are the grant slice.** $\mathrm{Kn}(r, s)$ equals the $\Gamma^{\ast}$ slice; a mutated grant changes the granted actions, live set and listed variables of that role and stage and of no other.
3. **Default listed variables (R-7).** With no $\mathrm{Rel}_a$ declared, $\mathrm{Rel}_a$ is the action's guard reads, its writes and $\sigma$, with $y$ where a guard reads it; the listed variables are the union over the granted actions (T-13).
4. **Override replaces (R-7).** A declared $\mathrm{Rel}_a$ replaces the default whole: the listed variables are exactly the union with the override, with none of the default's variables unless the override names them. Tested on one action of each of two examples (T-13).
5. **Closed set.** Every set of listed variables lies in $K \cup \{\sigma, y\}$; no role's listed variables name a log, a store or a credential.
6. **A granted read returns the listed variables (R-8, I-5).** The listing read returns, per running case, a row per live action with verdict, reasons and warnings, and the values of $\mathrm{Rel}_a$ equal to the observation's (token, source and time included), $\sigma_c$ and $y$ exact. It is never null in `spec/logical/`; only section 4's resolution null-fills (T-11, T-12).
7. **Refused like any action (R-8).** A read or an execute not granted at the stage, or not afforded, is refused as not permissible to the role or not afforded; it is recorded exactly when a rule names it or while a persisting hookup is bound (T-7, T-8).
8. **Actuation writes nothing (I-2).** After a read and after an execute, $\xi$, $\sigma$ and $y$ are unchanged and no case moves; a rule naming the actuation's kind records it (T-5, T-6, T-7).
9. **Replies on a permissible decision (I-3, I-4).** A result returns only on a permissible decision and is filtered to its move; a refused read or execute returns none; two actors of different roles get different rows, and neither gets the other's (T-8, T-9, T-10).
10. **Held apart (I-1).** After any considering, $y$ changes only when an $a_y$ is actuated; no oracle result appears in the observation or in $y$; it appears in an event only through W-55 and a rule or while a persisting hookup is bound (T-1, T-2, T-4).
11. **The expected-metric execute (R-9).** For one candidate and for several, it returns $\hat L$ and $\Delta$ equal to the resolution's under a rule and to spec 2.3's formula otherwise, one result per candidate in the order given; on the game state of section 5 the two candidates give $\Delta = (-1, +1, 0)$ and $(-1, 0, 0)$ and $\nu^{\top}\Delta = -1$ and $-2$ (T-16).
12. **Guards shown.** For each live action the row shows each MUST or MUST NOT guard that fails as a reason, and each failing SHOULD or SHOULD NOT as a warning; a condition that cannot be determined shows as such.
13. **Crew in the loop (R-16).** On a game with re-entry and no terminal stage, a drifting emulated world and conflicting metrics, a scripted player reads (CL-5, CL-3), considers two or more alternatives (W-54, CL-4), chooses by the result, actuates, and measures; over a run bound to an emulated world the measured metric follows. The choice differs from the one the same strategy makes without the considering result, so the loop is real; each cycle shows the order read, consider, actuate, measure (T-17). Drift acts between rounds in that run, on the interval's read: an inform-only rule's estimate reads enter the permissible decision (spec 4.9, DEP-11), so under drift at every index an `adjust` is stale and no write is actuated, a livelock of any write whose permissible decision reads the drifting record. The physical level owns the remedy (an acceptable range of staleness for continuous variables, or estimate reads outside the stale test for inform-only).
14. **Feedback closed.** After the actuation, the next $a_y$ actuates $y^{+}$ with a larger index; the residual between $\Delta$ and the measured change is computable from them (spec 6.6); a stale listing ($n' < n$) is processed and the stale test governs.
15. **One listing over a second source (R-10).** A role's listing is identical under the first emulated binding and a second emulated source, game unchanged: the same game bound over a second source gives the same role's listing. No binding carries a mode or a seal (LR-40).
16. **Folded and empty role parts.** Under the null roles part and under the empty roles slot the one role $\mathrm{none}$ has the same live set at every position.
17. **Diagnostics, never refusals.** A role at a stage with listed variables and no read grant, and a granted action never afforded (traceability's preparer holding `reopen` at the start), are listed as diagnostics; the game still builds and runs (CON-31).
18. **Role's listings drawn (D-6).** The listing figure per role-bearing example is generated from the same derivation (documentation, by `tests/support/listing_figures.py`) and regenerates unchanged.

## 10. Flagged

Items found while deriving the listings; none is decided here, and none adds a block, wire or type.

1. **The measurement's default listed variables.** FA-1's default gives $\{y, \sigma\}$, but observation reads the measure inputs $\beta_i$ to measure, and the table shows them outside the listed variables (section 7.2). The same holds for an action under a rule: the estimate reads $\beta_i$, and the default listed variables do not name it. A role that measures then sees the result but not the inputs. Candidate readings: keep the default and let a game override (R-7), or take $\beta_i$'s variables as the metric-reading analogue of the guards' reads. For D-10.
2. **Default listed variables of decision-only actions are thin.** `pass` and `redirect` (traceability) write nothing and have no guard, so the reviewer's listed variables at review are `σ`: the reviewer decides on nothing they show. The letters signer's listed variables have no draft. The override exists for this (18:16, R-7), but the default leaves such a role blind. Whether D-10 keeps the default is for the ACE.
3. **Listed variables over granted, not afforded.** FA-1 takes the union over the actions the role is granted at the stage. A grant at every stage (`*`) therefore puts an action's variables among the listed variables where the action is not afforded (eligibility's listed variables are the same at every position; traceability's reopen). The narrower reading, granted and afforded, is available and is not FA-1's wording; kept literal.
4. **The measurement's stage.** The role check reads $\varnothing$ for $a_y$ (spec 2.5), so its granted action does not depend on the case's stage, and a stage-named grant of $a_y$ other than $\varnothing$ or $\ast$ never fires. The table adds the measurement's listed variables to every row of a role holding it; FA-1's phrase "granted there" is read that way.
5. **The execute's own $\mathrm{Rel}_a$ and its candidates.** An execute declares $\mathrm{Rel}_a$ like any action. For the expected-metric execute the natural declaration is the union over its candidates' $\mathrm{Rel}$ and $\beta_i$; undecided. Also undecided: whether a candidate that the first stage would refuse still gets an estimate (spec 4.1 runs the estimate after the first stage, W-24), and whether a role may consider an action it does not hold. The worked what-if uses candidates that are afforded and permissible.
6. **Places and relaxations.** A relaxation's granted action is the place's name in $\Gamma$ (spec 2.2), but FA-1 declares $\mathrm{Rel}_a$ for actions only, and no example declares a place. The derivation above takes the underlying action's $\mathrm{Rel}_a$ for a place's moves; not tested by any example.
7. **Statuses.** Grants name stages, not statuses, so a role's granted actions and listed variables do not vary with a status, only its live set does (eligibility). Whether a status-sensitive grant is wanted is a question of the roles slot, not of this derivation.
8. **New terms for D-7:** role at a stage, granted action, listed variables, guard on a live action, procedure, live action, consider. None clashes with the glossary's senses (checked by the glossary test).
9. **Defects in existing files:** none found. The examples' declarations are not uniform in form (grants use `None` for $\varnothing$ in letters and traceability, `"*"` in the others; affordances are keyed by stage, by stage and status, or derived from a table of moves), so the script reads each as it stands; a generator in `spec/logical/` will need the reduced examples to declare them in one form.
10. **Answered (crew flag 5, FA-1 section 7, F-11).** The expected-metric execute does not check a candidate's affordance or guards: the estimate follows the formula for any write action on a held case, and a role that wants only the permissible candidates reads the listing.
