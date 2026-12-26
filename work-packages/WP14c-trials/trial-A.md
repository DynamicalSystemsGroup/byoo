# WP14c derivation trial A: logical step of `Letters` and `Eligibility`

Inputs read: `conceptual.md`, `spec.md`, `glossary.md`, `requirements.md`, and the two module
docstrings only. Citations: "§" = `spec.md` section; "T4.2" = the block table of §4.2; "T4.3t" =
the type table of §4.3; "T4.3w" = the wire table of §4.3; "T2.1"/"T2.2"/"T3" = the part, coupling and
matrix tables; "G:" = a `glossary.md` row; "D-L"/"D-E" = the Letters/Eligibility docstring.
"ND" = not derivable from the inputs.

## 0. Rules applied to both classes

- A block's tier is its fill's (§4.2 opening; T4.2 tier column). A class fills concrete slots, an
  instance binds bound ones, the base fills abstract ones (FR-47; §How to read it).
- A part's block whose outputs reach decide/update takes the null filling; a block reaching only
  droppable blocks and stores is dropped (§4.2, second paragraph; FR-12).
- A wire marked with a coupling exists iff that coupling's declaration is non-empty; others exist
  always or leave with a dropped target (§4.3 rule 2; T4.3w "Present"). C-K4's three reads are
  declared separately, each with its own wire (§3, paragraph after T3; FR-23).
- A coupling touching a null part is null (§2.2 opening; FR-18).
- Cross-step wires W-47..W-52 are in every class (§4.4).

---

## 1. `Letters` (instance `Office`)

### 1.1 Class declarations read from D-L

| Declaration | Value derived | Source |
|---|---|---|
| $K$ | {request, draft, signature}, "per case" | D-L; §1.1 table ($K$ concrete) |
| $X_k$ | request: ND; draft: map section name → text; signature: ND | D-L; §1.1 ($X_k$ concrete) |
| $K^{\mathrm{ext}}$ | {request} | D-L; §1.3 |
| $\Upsilon_D$ | pairs in which no request is cleared | D-L; §1.3 |
| $K^{\mathrm{der}}$, in | none stated: read as empty | D-L silent; §1.1 |
| $\mathrm{DW}$ | ND (writes to draft and signature implied; consistency scope, refused-confirm outcome ND) | §1.3 table |
| $E_D$ | must contain a "draft written" kind, since $N_D$ names it | D-L; §2.2 ($N_D \subseteq E_D$) |
| $S$; $S_0$ | {intake, drafting, signing, sent}; {intake} | D-L; §1.4 |
| $Q(s)$, $\Theta$ | ND | §1.4 table |
| $A$ | seven actions; four named: write, finish, sign, send. Three ND | D-L |
| $P_a$, $\mathrm{Aff}_P$, $\tau_a$ | ND except: sign and send afforded at signing (implied by grants); send leads to sent (implied by name) | D-L; §1.4 |
| $\mathcal C$, guard | two guards; one on send reading measured missing parts (strength ND, presumably MUST; threshold ND); the other ND | D-L |
| $\mathrm{Pl}$, cov | none stated: read as empty | D-L silent |
| $E_P$ | must contain a "stage entered" kind, since $N_P$ names it | D-L; §2.2 |
| Roles $R$; $\mu$ | {requester, drafter, signer}; $\mu$ ND | D-L; §2.5 |
| Metric | $m = 2$: $L_1$ missing parts, $L_2$ stages to go; $\mathrm{In}_i$, $\mathrm{cond}_i$, $\varepsilon$, version ND | D-L; T2.1 |
| $a_y$ | present (metric part not null) | D-L; §1.4; FR-30 |
| Logging | $\mathcal S$ = {justifications, case log}; $N_B$ = {decision}; $\mathrm{Log}$ ND beyond reads | D-L; T2.1 |

### 1.2 Couplings

| Coupling | Present/null | Content | Reason from D-L | Wires |
|---|---|---|---|---|
| C-K1 | present | $\Gamma$ with stage-named grants; known rows (signer, sign, signing), (signer, send, signing); rest ND | "grants name a stage (C-K1)" | W-17 |
| C-K2 | present | $\mathrm{Wr}$ non-empty (write/finish write draft, sign writes signature: inferred); $\mathrm{Sc}$ ND; $K_\varphi$ ND (send's guard reads $y$, not $\hat\xi$) | not named in D-L; inferred from actions that write | W-19 |
| C-K3 | present | $\beta_1$: $\mathrm{In}_1$ → {request, draft, signature} | "missing parts ... over requested letters; C-K3" | W-26 |
| C-K4 rule | present | write ↦ directional ($\nu$ ND); finish ↦ elementwise; sign ↦ inform only | "rules on three actions (C-K4)" | W-29 |
| C-K4 binding | present | $\beta_2$: $\mathrm{In}_2$ → $\sigma$ | "stages to go (from the positions; C-K4)" | W-25 |
| C-K4 condition read | present | send's guard reads the values in $y$ (component $L_1$) | "C-K4's condition read" | W-20 |
| C-K5 | present | $N_P$ = {stage entered}; $\mathrm{Log}$ reads $\sigma$ | "stage entries (N_P, reading the positions, C-K5)" | W-44 |
| C-K6 | present | $N_D$ = {draft written}; $\mathrm{Log}$ reads $\hat\xi$ on request | "written drafts (N_D, reading the observed request, C-K6)" | W-45 |

Matrix $M$: all six possible entries are one (§3, the matrix paragraph). D-L calls it "every part
and every coupling present", which agrees.

### 1.3 Block list (20 of 20)

| Block | GDS role (T4.2) | Tier (T4.2) | This class | Fill |
|---|---|---|---|---|
| request | BoundaryAction | bound | bound | agents (§5.2; not in `Office`) |
| disturbance input | BoundaryAction | bound | bound | world's change on request only, within $\Upsilon_D$; systems' dispositions (§1.3) |
| intake | Policy | concrete | fills | $A$, $P_a$ (7 actions + $a_y$); held $C$ from Held |
| identify | Policy | bound | binds | `Office`'s toy authority over a fixed token table |
| role assignment | Policy | concrete | fills | $\mu$ to {requester, drafter, signer} |
| observe | Policy | bound | binds | `Office`'s adapters over in-memory `(value, token)`; reads request, draft, signature ($\beta_1$, $\mathrm{Log}$), any $K_\varphi$; $\sigma$, idx($y$) and $y$'s values (W-20) |
| role check | Policy | concrete | fills | C-K1's $\Gamma$ |
| state check | Policy | concrete | fills | $\mathrm{Aff}_P$, $\mathcal C$, guard (2), $\mathrm{Pl}=\varnothing$, C-K2, C-K4 condition read |
| loss inputs | Policy | concrete | fills | $\beta_1$ (C-K3), $\beta_2$ (C-K4); $\tau_a$ and declared write values for $\tilde x$ |
| oracle calls | Policy | bound | binds | `Office`'s two oracles $\ell_1$, $\ell_2$ |
| loss evaluation | Policy | concrete | fills | $\mathrm{cond}_1$, $\mathrm{cond}_2$, $\varepsilon$ |
| rule check | Policy | concrete | fills | rule on write/finish/sign, $\nu$ for write |
| decide | Policy | abstract | base | — |
| land | Mechanism | bound | binds | `Office`'s systems over the in-memory record; base's stale test |
| advance | Mechanism | concrete | fills | $\tau_a$ |
| raise events | ControlAction | concrete | fills | $E_P \ni$ stage entered; $E_D \ni$ draft written; $E_B$ |
| verbose persistence | ControlAction | bound | binds (present iff $\chi=\top$) | `Office`'s $\chi$ and $\mathcal S_\chi$; value of $\chi$ ND, default on (§2.4 item 2) |
| logging rules | ControlAction | concrete | fills | $N_B$={decision}, $N_P$, $N_D$, $\mathrm{Log}$ |
| logging pipeline | ControlAction | bound | binds | `Office`'s stores (justifications, case log); base Env, $H$ |
| reply | ControlAction | abstract | base | — |

No block null-filled, none dropped (except verbose persistence if $\chi=\bot$, ND).

### 1.4 Wire table

All 47 in-step wires of T4.3w are present (if $\chi = \top$), plus W-47..W-52 (§4.4).
Unmarked rows are "always" in T4.3w; only the conditional ones are annotated.

| Id | Source → target | Type | Depends on |
|---|---|---|---|
| W-1 | request.credential → identify.credential | Credential | — |
| W-2 | request.draft → intake.draft | Draft | — |
| W-3 | intake.verdict → identify.after | Verdict | — |
| W-4 | intake.verdict → decide.intake | Verdict | — |
| W-5..W-10 | intake.proposal → observe / role check / state check / loss inputs / rule check / decide `.proposal` | Proposal | — |
| W-11 | identify.actor → role assignment.actor | Actor | — |
| W-12 | identify.actor → raise events.actor | Actor | — |
| W-13 | identify.verdict → observe.after | Verdict | — |
| W-14 | identify.verdict → decide.identity | Verdict | — |
| W-15 | role assignment.roles → role check.roles | RoleSet | — |
| W-16 | role assignment.roles → raise events.roles | RoleSet | — |
| W-17 | observe.positions → role check.positions | Positions | C-K1 (stage grants) |
| W-18 | observe.positions → state check.positions | Positions | — |
| W-19 | observe.observation → state check.observation | Observation | C-K2 |
| W-20 | observe.last → state check.last | Measured | C-K4 condition read (send) |
| W-21 | observe.afforded → state check.afforded | Affordance | — |
| W-22 | role check.verdict → decide.role | Verdict | — |
| W-23 | state check.verdict → decide.state | Verdict | — |
| W-24 | state check.verdict → loss inputs.after | Verdict | — |
| W-25 | observe.positions → loss inputs.positions | Positions | C-K4 binding ($L_2$) |
| W-26 | observe.observation → loss inputs.observation | Observation | C-K3 ($L_1$) |
| W-27 | loss inputs.queries → oracle calls.queries | OracleInputs | — |
| W-28 | oracle calls.raw → loss evaluation.raw | RawLosses | — |
| W-29 | loss evaluation.estimate → rule check.estimate | Estimate | C-K4 rule |
| W-30 | loss evaluation.losses → decide.losses | Losses | — |
| W-31 | loss evaluation.estimate → raise events.estimate | Estimate | — |
| W-32 | rule check.verdict → decide.rule | Verdict | — |
| W-33..W-36 | decide.decision → land / advance / raise events / reply `.decision` | Decision | — |
| W-37 | disturbance input.disturbance → land.disturbance | Disturbance | — |
| W-38..W-40 | land.answer → advance / raise events / reply `.answer` | Answer | — |
| W-41 | advance.held → raise events.held_after | Held | — |
| W-42 | raise events.events → verbose persistence.events | Events | $\chi=\top$ |
| W-43 | raise events.events → logging rules.events | Events | logging part |
| W-44 | observe.positions → logging rules.positions | Positions | C-K5 |
| W-45 | observe.observation → logging rules.observation | Observation | C-K6 |
| W-46 | logging rules.payloads → logging pipeline.payloads | Payloads | logging part |
| W-53 | observe.reports → raise events.reports | Reports | — (request's outside change) |
| W-47, W-48 | land.world → observe.world, land.world | World | cross-step |
| W-49..W-52 | advance.held → intake / observe / land / advance `.held` | Held | cross-step |

### 1.5 Types used (T4.3t)

All 25 step types are used. Tiers: Credential bound; RawLosses and Payloads concrete (forms fixed
by $\mathrm{cond}_{1,2}$ and $\mathrm{Log}$; §4.3 opening); every other type abstract (Draft,
Proposal, Verdict, Actor, RoleSet, Positions, Observation, Measured, Affordance, Reports,
OracleInputs, Estimate, Losses, Decision, Disturbance, World, Held, Answer, Result, Events, Entries).
Measured carries idx($y$) and the values of $y$ (C-K4 read). Class-level concrete sets inside
abstract carriers: $X_k$ (draft as section→text map), $P_a$, $S$, $R$ (§1.1, §1.4, §2.5 tables).

---

## 2. `Eligibility` (instance `Board`)

### 2.1 Class declarations read from D-E

| Declaration | Value derived | Source |
|---|---|---|
| $K$ | {draft, released, applicants, changed}, per policy case | D-E; §1.1 |
| $X_k$ | draft, released: rule versions; applicants: a fixed case set; changed: a set of applicants; exact sets ND | D-E |
| $K^{\mathrm{der}}$; in | {changed}; in(changed) = {draft, released, applicants} | D-E; §1.1 (C-P1.8) |
| $K^{\mathrm{ext}}$ | $\varnothing$ ("K_ext is empty") | D-E; §1.3 |
| $\Upsilon_D$ | not stated: read as $X_D \times X_D$ | D-E silent; §1.3 |
| $\mathrm{DW}$ | writes to draft (amend) and released (release); details ND | D-E; §1.3 |
| $S$; $S_0$ | {amend, review, released}; {amend} | D-E |
| $A$ | {amend, submit, review, release} | D-E |
| $\tau_a$ | submit: amend → review (inferred); review fail → amend (stated); review pass → ND; release → released (inferred) | D-E |
| $\mathrm{Aff}_P$ | amend not afforded at review (stated); start action at $\varnothing$ ND (amend presumably) | D-E; §1.4 |
| $P_a$ | review must carry a pass/fail parameter, since $\tau_a$ reads only position and $p$ (§1.4); others ND | inferred |
| guard | submit: (SHOULD, "changes some result", reads changed); release: (MUST, "last measured loss within tolerance") | D-E |
| $\mathrm{Pl}$; $Q$; $\Theta$; $E_P$; $E_D$ | ND / none stated | D-E silent |
| $R$; $\mu$ | role part present, empty: $R$ = {none}, $\mu$ empty | D-E; §2.5 (Δ-2) |
| $\Gamma$ | {none} × ($A \cup \{a_y\}$) × {∗} | D-E; §2.5, last paragraph |
| Metric | $m=1$: $L_1$ unexpected changes; $\mathrm{cond}_1$, $\varepsilon_1$, version ND | D-E |
| $a_y$ | present | D-E; FR-30 |
| Logging | null part | D-E; T2.1 |
| $\chi$ | bound by `Board`; on (D-E: "with the verbose mode on") | D-E; §2.4 |

### 2.2 Couplings

| Coupling | Present/null | Content | Reason from D-E | Wires |
|---|---|---|---|---|
| C-K1 | **ambiguous** (see 3, item E1) | $\Gamma$ as above, either declared or the null filling | "granted every action and the measurement at every stage" | W-17 present or absent |
| C-K2 | present | $K_{\text{submit-SHOULD}}$ = {changed}; Wr(amend) = {draft}, Wr(release) = {released}; Sc ND | SHOULD reads the derived variable; release's δ "outside Wr(release)" | W-19 |
| C-K3 | present | $\beta_1$: $\mathrm{In}_1$ → {draft, released, applicants} | "replaying the case set ... under the draft and under the released version (C-K3)" | W-26 |
| C-K4 rule | present | amend ↦ elementwise | "an elementwise rule on amend (C-K4)" | W-29 |
| C-K4 binding | **null** | — | "No loss reads a position, so C-K4's binding declaration is null and W-25 leaves the step" | W-25 absent |
| C-K4 condition read | present | release's MUST reads the value of $L_1$ in $y$ | "C-K4's condition read, the ruling of 12:29" | W-20 |
| C-K5 | null | — | logging part null (§2.2: a coupling with a null part is null) | W-44 absent |
| C-K6 | null | — | same | W-45 absent |

Matrix $M$: domain–process, domain–metric, process–metric = 1; process–role = 1 or 0 (E1);
domain–logging, process–logging = 0.

### 2.3 Block list (18 in the step, 2 dropped)

| Block | GDS role | Tier | This class | Fill |
|---|---|---|---|---|
| request | BoundaryAction | bound | bound | agents |
| disturbance input | BoundaryAction | bound | bound | world: $w$ = identity, since $K^{\mathrm{ext}}=\varnothing$; systems' dispositions |
| intake | Policy | concrete | fills | 4 actions + $a_y$ |
| identify | Policy | bound | binds | `Board`'s toy authority, token table |
| role assignment | Policy | concrete | fills, with the empty policy (every verified actor → {none}) | §2.1 role row: "declared with no roles or mapping, it is the empty policy, filled concretely" |
| observe | Policy | bound | binds | `Board`'s adapters; reads changed ($K_\varphi$), draft, released, applicants ($\beta_1$); $\sigma$, idx($y$), $y$'s values |
| role check | Policy | concrete | fills $\Gamma$ = {none}×…×{∗}, or null filling (E1): same constant $U_R=\mathcal U$ | §2.5; T4.2 |
| state check | Policy | concrete | fills | $\mathrm{Aff}_P$, 2 guards, C-K2, C-K4 condition read |
| loss inputs | Policy | concrete | fills | $\beta_1$ only; $\tilde x$ sets draft to amend's declared value |
| oracle calls | Policy | bound | binds | `Board`'s one oracle (the replay calculation) |
| loss evaluation | Policy | concrete | fills | $\mathrm{cond}_1$, $\varepsilon_1$ |
| rule check | Policy | concrete | fills | rule(amend) = elementwise |
| decide | Policy | abstract | base | — |
| land | Mechanism | bound | binds | `Board`'s systems; derive changed behind land (C-P1.8; FR-69) |
| advance | Mechanism | concrete | fills | $\tau_a$ |
| raise events | ControlAction | concrete | fills | $E_P$, $E_D$ (ND, possibly empty) and $E_B$ |
| verbose persistence | ControlAction | bound | binds | `Board`'s $\chi = \top$, $\mathcal S_\chi$ |
| logging rules | ControlAction | concrete | **dropped** | §4.2; T4.2 "dropped with the logging policy"; D-E "(spec 4.8)" |
| logging pipeline | ControlAction | bound | **dropped** | same |
| reply | ControlAction | abstract | base | — |

### 2.4 Wire table

Present: W-1..W-24, W-26..W-42, W-53 (W-17 per E1), and W-47..W-52.
Absent: W-25 (C-K4 binding null), W-43 and W-46 (dropped targets), W-44 (C-K5 null, and target
dropped), W-45 (C-K6 null, and target dropped). Count: 47 − 5 = 42 in-step wires, or 41 if W-17 is
absent, plus the 6 cross-step wires.

| Id | Source → target | Type | Depends on |
|---|---|---|---|
| W-1..W-16 | as in 1.4 | as in 1.4 | — |
| W-17 | observe.positions → role check.positions | Positions | C-K1: ambiguous (E1) |
| W-18 | observe.positions → state check.positions | Positions | — |
| W-19 | observe.observation → state check.observation | Observation | C-K2 (submit's SHOULD on changed; Wr) |
| W-20 | observe.last → state check.last | Measured | C-K4 condition read (release's MUST) |
| W-21..W-24 | as in 1.4 | Affordance / Verdict | — |
| W-26 | observe.observation → loss inputs.observation | Observation | C-K3 |
| W-27, W-28 | loss inputs → oracle calls → loss evaluation | OracleInputs; RawLosses | — |
| W-29 | loss evaluation.estimate → rule check.estimate | Estimate | C-K4 rule (amend) |
| W-30..W-41 | as in 1.4 | as in 1.4 | — |
| W-42 | raise events.events → verbose persistence.events | Events | $\chi=\top$ |
| W-53 | observe.reports → raise events.reports | Reports | — (always empty in practice: $K^{\mathrm{ext}}=\varnothing$) |
| W-47..W-52 | cross-step | World; Held | — |

### 2.5 Types used

Used (abstract unless noted): Credential (bound), Draft, Proposal, Verdict, Actor, RoleSet,
Positions, Observation, Measured, Affordance, Reports, OracleInputs, RawLosses (concrete, by
$\mathrm{cond}_1$), Estimate, Losses, Decision, Disturbance, World, Held, Answer, Result, Events,
Entries (from verbose persistence only). Not used: Payloads (its only producer, logging rules, is
dropped). Source: T4.3t; §4.3 opening for the tiers.

---

## 3. Where I had to guess, or the inputs were ambiguous or silent

### Shared to both examples

S1. **Per-case variables have no formal home.** Both docstrings declare variables "per case". §1.1
gives $X_D = \prod_{k\in K} X_k$ with $K$ concrete and finite, while $C$ is bound (§1.4). Nothing
says whether $K$ is a per-case schema expanded over $C$, or how $\beta_i$ (In$_i \to K \cup
\{\sigma\}$) binds "over every requested letter". §2.3's sentence that observe "forms over the held
set it reads on W-50" hints at the expansion but does not define it. The logical level must invent
the case index on variables, observations and bindings.

S2. **C-K2's granularity.** C-K4 is split into three reads with three wires (§3); C-K2 is not.
W-19 is the observation into the state check, but C-K2 also covers Wr and Sc, which need no
observation. I took W-19 as present whenever any C-K2 content is non-empty. It is not clear whether
a class with writes but no $K_\varphi$ has W-19.

S3. **Scopes are undeclared in both docstrings, and an undeclared scope is empty** (§2.2). Read
literally, every writing action in both classes would be refused as "a write beyond the scope". I
assumed the classes declare scopes covering their writes. Sc, DW details, $Q(s)$ and $\Theta$ are
ND for both.

S4. **How raise events forms process and domain events is unspecified.** T4.2 fills raise events
with "$E_P$ and $E_D$", but §2.4 only says $E_D$ events come from observe's reports, and says
nothing about when an $E_P$ event (for example, a stage entry) is raised from (decision, answer,
held_after). The map from a landing to process-kind events is a logical-level invention.

S5. **The measurement's grant and its partition.** Who holds $a_y$ is ND for Letters. Eligibility's
$\Gamma$ includes it. The partition of the measurement's event (DEP-20, §7.3) is open. It bites in
Letters, whose case-partitioned justifications store takes decisions, the measurement's included.

S6. **Gate against tolerance.** Both gates compare the measured loss with a threshold ("within
tolerance" in Eligibility). Whether a condition may read $\varepsilon$, a metric declaration, is not
in C-K4's content (§2.2: rule, bindings, conditions on idx/values of $y$). I assumed the threshold is
a constant in the condition, or $\varepsilon$ read through the C-K4 condition read.

S7. **Strength, staleness and whether idx($y$) is also read.** A gate on "the last measured loss"
does not say whether the measurement must postdate the amendment or draft. §2.3 says "measured since
the case entered its stage" is not expressible. Both gates therefore pass on a measurement taken
before the change they guard. Letters' send guard's strength (MUST?) is not stated.

S8. **Inconsistencies inside the inputs.** (a) FR-52b gives decide's refusal order as "identify, role
check, state check (first stage, then estimate)", but §4.7 gives intake, identify, role check, state
check, rule check, then the losses. (b) G:base event kinds lists "refusals, checks, landings and the
measurement", without decisions, while §2.4 includes decisions; Letters' $N_B$ = {decision} depends on
§2.4. (c) G:interconnection says a coupling "carries no data", but §3 says a coupling "adds wires".

S9. **Name clash.** Letters' stage "intake" and the intake block share a name. This is harmless
functionally, but a logical naming scheme must separate them.

### Letters only

L1. **The "written drafts" domain event is unreachable under §2.4.** $N_D$ names a domain kind, but
§2.4 and T4.2 raise $E_D$ events *only* from adapter reports of outside change. Draft is not in
$K^{\mathrm{ext}}$, and is written only by byoo's own actions, so no report ever carries it. Read
literally, W-45 is present (C-K6 is non-empty) but the trigger never fires. Either the spec lacks a
path by which a landing raises a domain kind, or the example means something the spec does not
state. This is the largest under-determination found.

L2. Three of the seven actions, one of the two guards, $P_a$, $\mathrm{Aff}_P$ and $\tau_a$
(except as implied), the full $\Gamma$, $\mu$, $\nu$ for write, $\varepsilon$, $\mathrm{cond}_i$, and
the $X_k$ for request and signature: all ND.

L3. **C-K2 is inferred, not stated.** D-L names C-K1, C-K3, C-K4, C-K5 and C-K6, but never C-K2.
I inferred it from write, finish and sign writing draft and signature. The second guard may read
$\hat\xi$ ($K_\varphi$), but this is ND.

L4. The send gate reads one system-wide component, so it reads the same value for every case. D-L
acknowledges this (spec 2.3). The functional level leaves it to the class.

L5. $\chi$'s value in `Office` is not stated. I assumed the default, on (§2.4), so verbose
persistence and W-42 are present.

L6. $\mathrm{Log}$'s payload for each kind, and which store each kind goes to, are ND beyond D-L's
pairing: decisions go to justifications, and stage entries and drafts go to the case log. G-12 says
Payloads carry the stores, but the form is the class's.

L7. $\Upsilon_D$ "no transition clears a request" also constrains the instance's writes (§1.5, "the
protocol only restricts"). No action may clear a request, but D-L does not say whether any action
writes request.

### Eligibility only

E1. **Is C-K1 declared or null under the empty role policy?** §2.5 gives $\Gamma$ = {none} × (…) ×
{∗} for the empty policy, as a value. §4.3 rule 2 makes W-17 exist iff C-K1's declaration is
non-empty. D-E does not say whether the class declares that $\Gamma$ (role check filled, W-17
present) or leaves C-K1 null (role check null-filled, W-17 absent). The two readings give the same
$U_R$, but different blocks and wires. The spec also does not say whether the "filled concretely"
empty role policy (T2.1) brings a filled C-K1 with it.

E2. Review's failure path forces a parameter on review, because $\tau_a$ reads only position and
parameters. Where a passed review leads, and so where release is afforded, is ND.

E3. Which action is the start action at $\varnothing$ is ND (amend is the likely one, but D-E does
not say). Whether submit and review write anything is ND (I took them to write nothing, the "no
write" row of §1.4).

E4. "Unexpected changes" needs a reference for what is *expected*. Whether it is declared in the
draft, or read from changed or elsewhere, is ND. If $\beta_1$ bound `changed`, the estimate on amend
would be inexact (§2.3: derived variables stay as observed in $\tilde x$). D-E's "replaying"
suggests it binds the three inputs, which I assumed.

E5. $\Upsilon_D$ is left undeclared while $K^{\mathrm{ext}}$ is declared empty. §1.3 gives the
defaults jointly ("when the dynamics are not declared"). I read the two as independently optional
(T2.1 says "optionally $K^{\mathrm{ext}}$, $\Upsilon_D$"), but this is a reading.

E6. $E_P$ and $E_D$ are not mentioned. Raise events still runs (T4.2 "never null"); whether those
sets are empty is ND. W-53 is present but carries no reports, since $K^{\mathrm{ext}}=\varnothing$.

E7. Release's effect reads draft outside Wr(release), and no check reads it (D-E; §1.4). The stale
test therefore does not cover it, and `Board` relies on an assumption. The logical level may or may
not want an observe read of draft for release, so that it is token-checked. The functional level
permits either, by §1.4's last paragraph.
