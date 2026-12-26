# Derivation trial C: Letters and Eligibility at the logical level

Inputs read: `conceptual.md`, `spec.md`, `glossary.md`, `requirements.md`, and the module docstrings of
`spec/functional/examples/letters.py` and `eligibility.py`. Nothing else was read. "Doc" below means the
example's docstring; "§" means `spec.md`. Where the inputs do not settle something, the entry says
**not derivable** or **guess**, and section 4 collects every such point.

## 0. The base the derivation starts from

- Twenty blocks (§4.2 table; count line after it: 2 abstract, 10 concrete, 8 bound; 2 BoundaryActions,
  11 Policies, 2 Mechanisms, 5 ControlActions).
- 47 in-step wires (§4.3 wire table and count line: 36 always, 8 coupled, 3 with a droppable target) and
  six cross-step wires W-47 to W-52 (§4.4).
- Wire presence: rule 2 of §4.3 (a coupled wire exists exactly when its declaration is non-empty; any
  other wire leaves only with a dropped block). C-K4's three reads are separate (§3, paragraph after table).
- Null handling: §4.2 opening paragraphs (null filling vs dropping; folding); FR-12.
- Type tiers: §4.3 type table (Credential bound; RawLosses and Payloads concrete; the rest abstract).

---

## 1. Letters

### 1.1 What the class declares (from the doc), mapped to spec symbols

| Part / coupling | Declaration (doc) | Symbol and tier | Cite |
|---|---|---|---|
| Domain | K = {request, draft, signature}; X_draft = section names → text (needs purpose, evidence, commitment); X_request, X_signature **not given** | K, X_k: concrete | §1.1 table |
| Domain | K^der = ∅ ("none is derived") | K^der, in: concrete | §1.1 table |
| Domain | K^ext = {request}; Υ_D: no transition clears a request | concrete | §1.3 table |
| Domain | E_D = {draft written} | concrete | §2.4 table |
| Domain | DW: **not stated** | concrete | §1.3 table, §2.1 |
| Process | S = {intake, drafting, signing, sent}; S₀ = {intake}; Q(s) = ∅ for all s; Θ **not stated** | concrete | §1.4 table |
| Process | A = {open, submit, write, finish, sign, return, send}; P_open = request, P_write = draft, P_sign = signature, others none | concrete | §1.4 table |
| Process | Aff_P: ∅→{open}; intake→{submit}; drafting→{write, finish}; signing→{sign, return, send}; sent→∅ (implied) | concrete | §1.4 table |
| Process | τ: open→intake; submit→drafting; write→drafting; finish→signing; sign→signing; return→drafting; send→sent | concrete | §1.4 table |
| Process | guard(finish) = [(MUST, has_draft)]; guard(send) = [(MUST, measured_complete)] | 𝒞, guard: concrete | §1.4 table |
| Process | Pl, cov: **not stated** (read as ∅) | concrete | §1.4 table |
| Process | E_P = {stage entered} | concrete | §2.4 table |
| (Aff_S) | "open needs a non-empty request" listed among class declarations | spec types Aff_S as **bound** | §1.5 table |
| Metric | m = 2: (1) missing parts, (2) stages to go; cond_i = non-negative count read as a real; ε = (0, 0); version **not stated** | concrete | §2.3 table, §2.1 |
| Logging | N_B = {decision}; S = {justifications store, case log}; Log per kind | concrete | §2.4 table |
| Role | R = {requester, drafter, signer}; μ: requesters→requester, drafters→drafter, signers→signer | concrete | §2.5 table |
| C-K1 | Γ = {(requester, open, ∅), (requester, submit, intake), (drafter, write, drafting), (drafter, finish, drafting), (signer, sign, signing), (signer, return, signing), (signer, send, signing), (drafter, a_y, ∗), (signer, a_y, ∅)} | concrete | §2.2 table |
| C-K2 | K_has_draft = {draft} (the proposal's case); K_measured_complete = ∅ (**guess**: it reads only y); Sc(intake) = {request}, Sc(drafting) = {draft}, Sc(signing) = {signature}, Sc(sent) = ∅; Wr(open) = {request}, Wr(write) = {draft}, Wr(sign) = {signature}, others ∅ | concrete | §2.2 table |
| C-K3 | β_1: inputs → request, draft, signature | concrete | §2.2 table |
| C-K4 rule | rule(write) = directional, ν = (1, 1); rule(finish) = elementwise; rule(sign) = inform only | concrete | §2.2, §2.3 tables |
| C-K4 binding | β_2: input → σ | concrete | §2.2 table |
| C-K4 condition read | measured_complete reads y's missing-parts value and idx(y) | concrete | §2.2 table, §2.3 |
| C-K5 | N_P = {stage entered}; Log reads σ | concrete | §2.2 table |
| C-K6 | N_D = {draft written}; Log reads the observed request | concrete | §2.2 table |

Write-scope check (§2.2, the scope paragraph): open at ∅ takes Sc(τ_open(∅)) = Sc(intake) = {request} ⊇
Wr(open). write ⊆ Sc(drafting), sign ⊆ Sc(signing). Every afforded write lies in scope, so Reach(requester)
= {request}, Reach(drafter) = {draft}, Reach(signer) = {signature} (§2.2, Reach).

### 1.2 Block list (Letters)

Every part and every coupling is present (doc, first line), χ is on (doc, instance), so no block is
null-filled, folded or dropped: the full twenty-block step (§4.2; FR-46).

| # | Block | GDS role | Tier | Letters | Fill, from the doc | Cite |
|---|---|---|---|---|---|---|
| 1 | request | BoundaryAction | bound | binds | the agent | §4.2 |
| 2 | disturbance input | BoundaryAction | bound | binds | the world and the systems | §4.2 |
| 3 | intake | Policy | concrete | fills | A, P_a above; held C from Held | §4.2 |
| 4 | identify | Policy | bound | binds | toy authority, tokens rae, dov, sol | §4.2 |
| 5 | role assignment | Policy | concrete | fills | μ (three claims → three roles) | §4.2 |
| 6 | observe | Policy | bound | binds | in-memory (value, token) record; reads K_φ, β, Log names; every held case's variables for a_y and for write, finish, sign; reports none | §4.2 |
| 7 | role check | Policy | concrete | fills | Γ above (stage-named) | §4.2 |
| 8 | state check | Policy | concrete | fills | Aff_P, 𝒞 = {has_draft, measured_complete}, guard, Pl = ∅; K_φ, Sc, Wr; C-K4 condition on y | §4.2 |
| 9 | loss inputs | Policy | concrete | fills | β_1 (domain), β_2 (σ); τ_a and declared write values for x̃ | §4.2 |
| 10 | oracle calls | Policy | bound | binds | two oracles, missing parts and stages to go | §4.2 |
| 11 | loss evaluation | Policy | concrete | fills | cond_1, cond_2 (count → ℝ≥0, else malformed); ε = (0, 0) | §4.2; §2.3 |
| 12 | rule check | Policy | concrete | fills | rule on write, finish, sign; ν = (1, 1) | §4.2 |
| 13 | decide | Policy | abstract | base | — | §4.2 |
| 14 | land | Mechanism | bound | binds | in-memory record; δ for open, write, sign; stale test on positions, tokens, idx(y) | §4.2 |
| 15 | advance | Mechanism | concrete | fills | τ_a | §4.2 |
| 16 | raise events | ControlAction | concrete | fills | E_P = {stage entered}, E_D = {draft written}; base E_B | §4.2 |
| 17 | verbose persistence | ControlAction | bound | binds | χ = ⊤; S_χ (**not named** in the doc) | §4.2; §2.4 item 2 |
| 18 | logging rules | ControlAction | concrete | fills | N_B, N_P, N_D; Log; kind → store (decision → justifications; the other two → case log) | §4.2; §2.4 item 3 |
| 19 | logging pipeline | ControlAction | bound | binds | the pipeline's stores | §4.2 |
| 20 | reply | ControlAction | abstract | base | — | §4.2 |

Totals: 2 abstract, 10 concrete, 8 bound; nothing folded or dropped. Matches the reduction the requirements
name for this class ("fills every slot and its reduction keeps every block", FR-47 verified-by column).

### 1.3 Types used (Letters)

All 24 step types of §4.3 are used, since every block and wire is present:

| Tier | Types | Cite |
|---|---|---|
| bound | Credential (W-1 only, request → identify) | §4.3 type table; rule 3 |
| concrete | RawLosses (two raw counts, in dom cond_i) on W-28; Payloads (three named kinds with Log payloads and stores) on W-46 | §4.3 type table |
| abstract | Draft, Proposal, Verdict, Actor, RoleSet, Positions, Observation, Measured, Affordance, Reports, OracleInputs, Estimate, Losses, Decision, Disturbance, World, Held, Answer, Result, Events, Entries | §4.3 type table |

Class content riding in abstract types (not given its own type by the spec): Draft carries values in
X_request, X_draft, X_signature; Observation carries values of K; Measured carries y ∈ ℝ≥0² × ℕ with
within-ε flags; Reports is always empty for this instance (doc: "the adapters report no outside change").

---

## 2. Eligibility

### 2.1 What the class declares (from the doc), mapped to spec symbols

| Part / coupling | Declaration (doc) | Symbol and tier | Cite |
|---|---|---|---|
| Domain | K = {draft, released, cases, changed}; X_draft = (integer min_age, integer max_income, intended applicants); X_released = a rule version; X_cases = fixed set of applicants | K, X_k: concrete | §1.1 table |
| Domain | K^der = {changed}; in(changed) **not stated** (guess {draft, released, cases}) | concrete | §1.1 table |
| Domain | K^ext = ∅; Υ_D undeclared, so X_D × X_D | concrete | §1.3 table and paragraph |
| Domain | E_D: "one event per outside change the adapters report"; declared kinds **not stated** (empty in effect) | concrete | §2.4 table |
| Domain | DW **not stated** | concrete | §1.3 table |
| Process | S = {amend, review, released}; Θ = {open, approved, closed}; S₀ = {amend}; Q(s) = ∅ | concrete | §1.4 table |
| Process | A = {amend, submit, review, release}; P_amend = draft, P_review = verdict, others none | concrete | §1.4 table |
| Process | Aff_P: ∅→{amend}; (amend, open)→{amend, submit}; (review, open)→{review}; (review, approved)→{review, release}; (released, closed)→∅ (implied) | concrete | §1.4 table |
| Process | τ: amend→amend (status **guess** open); submit→review (status **guess** open); review: pass→(review, approved), else→amend (status **guess** open); release→(released, closed) | concrete | §1.4 table |
| Process | guard(submit) = [(SHOULD, changes_something)]; guard(release) = [(MUST, within_tolerance)] | concrete | §1.4 table; §1.5 bullets |
| Process | Pl, cov **not stated** (read as ∅); E_P = {stage entered} | concrete | §1.4, §2.4 tables |
| (Aff_S) | "amend must carry a draft" listed among class declarations | spec types Aff_S as **bound** | §1.5 table |
| Metric | m = 1, unexpected changes; cond = non-negative count read as real; ε = (0); "version 1 in force" (**whose** version: not derivable, guess the metric version of §2.1) | concrete | §2.3 table |
| Logging | null | dropped | §2.1 table |
| Role | present as the empty role policy: R = ∅ declared, μ maps no claim, so ρ(α) = {none} | concrete fill (Δ-2) | §2.5, "The empty role policy" |
| C-K1 | Γ = {none} × (A ∪ Pl ∪ {a_y}) × {∗} | concrete | §2.5; §2.2 table |
| C-K2 | K_changes_something = {changed}; K_within_tolerance = ∅ (**guess**); Sc(amend) = {draft}, Sc(review) = {released}, Sc(released) = ∅; Wr(amend) = {draft}, Wr(release) = {released}, others ∅ | concrete | §2.2 table |
| C-K3 | β_1: inputs → draft, released, cases | concrete | §2.2 table |
| C-K4 rule | rule(amend) = elementwise; no ν | concrete | §2.2, §2.3 tables |
| C-K4 binding | null ("no loss reads σ") | — | §2.2 table, §3 |
| C-K4 condition read | within_tolerance reads y's last loss against ε, and idx(y) (12:29) | concrete | §2.3; §3 |
| C-K5, C-K6 | null: they touch the null logging part | — | §2.2, "A coupling with a null part is null" |

Write-scope check: amend at ∅ takes Sc(amend) = {draft}; release at (review, approved) writes released ⊆
Sc(review). δ_release reads draft, outside Wr(release), unread by any release check (doc; §1.4, paragraph
on δ): a class that runs, but outside Proposition 3's cover.

### 2.2 Block list (Eligibility)

| # | Block | GDS role | Tier | Eligibility | Fill, from the doc | Cite |
|---|---|---|---|---|---|---|
| 1 | request | BoundaryAction | bound | binds | the agent | §4.2 |
| 2 | disturbance input | BoundaryAction | bound | binds | world and systems (no outside change possible: K^ext = ∅) | §4.2; §1.3 |
| 3 | intake | Policy | concrete | fills | A, P_a; held C | §4.2 |
| 4 | identify | Policy | bound | binds | toy authority: ivy (claim policy staff), oto (none) | §4.2 |
| 5 | role assignment | Policy | concrete | fills (empty policy, not null-filled) | μ = ∅ ⇒ {none} | §4.2; §2.5 |
| 6 | observe | Policy | bound | binds | in-memory record; K_φ and β names; every held case for a_y and amend; absent → none, token 0 | §4.2; §1.1 "Partial assignments" |
| 7 | role check | Policy | concrete | fills (empty policy) | Γ over none, every name, ∗ | §4.2; §2.5 |
| 8 | state check | Policy | concrete | fills | Aff_P, 𝒞 = {changes_something, within_tolerance}, guard; K_φ, Sc, Wr; C-K4 condition on y | §4.2 |
| 9 | loss inputs | Policy | concrete | fills | β_1 only (positions input unfed, constant) | §4.2; §4.3 last paragraph |
| 10 | oracle calls | Policy | bound | binds | the one oracle (replays cases under draft and released) | §4.2 |
| 11 | loss evaluation | Policy | concrete | fills | cond_1; ε = (0) | §4.2 |
| 12 | rule check | Policy | concrete | fills | rule(amend) = elementwise | §4.2 |
| 13 | decide | Policy | abstract | base | — | §4.2 |
| 14 | land | Mechanism | bound | binds | in-memory record; systems recompute `changed` behind land; δ_release copies draft to released | §4.2; FR-69 |
| 15 | advance | Mechanism | concrete | fills | τ_a | §4.2 |
| 16 | raise events | ControlAction | concrete | fills | E_P = {stage entered}; E_D (empty in effect); E_B | §4.2 |
| 17 | verbose persistence | ControlAction | bound | binds | χ = ⊤; the raw event log is the record | §4.2; §2.4 item 2 |
| 18 | logging rules | ControlAction | concrete | **dropped** (logging part null) | — | §4.2 "dropped with the logging policy"; §4.5; FR-16 |
| 19 | logging pipeline | ControlAction | bound | **dropped** | — | §4.2; FR-16 |
| 20 | reply | ControlAction | abstract | base | — | §4.2 |

Totals: 18 blocks, 2 abstract, 9 concrete, 7 bound. Null-filled: none (role blocks are filled concretely
by the empty policy, §2.5; the metric part is present). Folded: none. Dropped: 2.

### 2.3 Types used (Eligibility)

| Tier | Types | Cite |
|---|---|---|
| bound | Credential | §4.3 |
| concrete | RawLosses (one raw count) | §4.3 |
| abstract | Draft, Proposal, Verdict, Actor, RoleSet, Positions, Observation, Measured, Affordance, Reports, OracleInputs, Estimate, Losses, Decision, Disturbance, World, Held, Answer, Result, Events, Entries | §4.3 |
| not used | Payloads (concrete): its only wire W-46 leaves with the dropped blocks | §4.3 wire table |

23 of the 24 step types.

---

## 3. Wire table (both classes)

Presence: ✓ present; — absent, with the reason. "Dep." is the coupling or switch the wire depends on
(§4.3 Present column; rule 2). Types are from the same table.

| Id | Source → target | Type | Dep. | Letters | Eligibility |
|---|---|---|---|---|---|
| W-1 | request.credential → identify.credential | Credential | always | ✓ | ✓ |
| W-2 | request.draft → intake.draft | Draft | always | ✓ | ✓ |
| W-3 | intake.verdict → identify.after | Verdict | always | ✓ | ✓ |
| W-4 | intake.verdict → decide.intake | Verdict | always | ✓ | ✓ |
| W-5 | intake.proposal → observe.proposal | Proposal | always | ✓ | ✓ |
| W-6 | intake.proposal → role check.proposal | Proposal | always | ✓ | ✓ |
| W-7 | intake.proposal → state check.proposal | Proposal | always | ✓ | ✓ |
| W-8 | intake.proposal → loss inputs.proposal | Proposal | always | ✓ | ✓ |
| W-9 | intake.proposal → rule check.proposal | Proposal | always | ✓ | ✓ |
| W-10 | intake.proposal → decide.proposal | Proposal | always | ✓ | ✓ |
| W-11 | identify.actor → role assignment.actor | Actor | always | ✓ | ✓ |
| W-12 | identify.actor → raise events.actor | Actor | always | ✓ | ✓ |
| W-13 | identify.verdict → observe.after | Verdict | always | ✓ | ✓ |
| W-14 | identify.verdict → decide.identity | Verdict | always | ✓ | ✓ |
| W-15 | role assignment.roles → role check.roles | RoleSet | always | ✓ | ✓ |
| W-16 | role assignment.roles → raise events.roles | RoleSet | always | ✓ | ✓ |
| W-17 | observe.positions → role check.positions | Positions | C-K1 | ✓ stage-named Γ | ✓ (§2.5: the empty policy's C-K1 makes W-17 present, though every grant is ∗) |
| W-18 | observe.positions → state check.positions | Positions | always | ✓ | ✓ |
| W-19 | observe.observation → state check.observation | Observation | C-K2 | ✓ has_draft | ✓ changes_something |
| W-20 | observe.last → state check.last | Measured | C-K4 condition | ✓ measured_complete | ✓ within_tolerance |
| W-21 | observe.afforded → state check.afforded | Affordance | always | ✓ | ✓ |
| W-22 | role check.verdict → decide.role | Verdict | always | ✓ | ✓ |
| W-23 | state check.verdict → decide.state | Verdict | always | ✓ | ✓ |
| W-24 | state check.verdict → loss inputs.after | Verdict | always | ✓ | ✓ |
| W-25 | observe.positions → loss inputs.positions | Positions | C-K4 binding | ✓ stages to go | — binding null (doc; §3) |
| W-26 | observe.observation → loss inputs.observation | Observation | C-K3 | ✓ | ✓ |
| W-27 | loss inputs.queries → oracle calls.queries | OracleInputs | always | ✓ | ✓ |
| W-28 | oracle calls.raw → loss evaluation.raw | RawLosses | always | ✓ | ✓ |
| W-29 | loss evaluation.estimate → rule check.estimate | Estimate | C-K4 rule | ✓ write, finish, sign | ✓ amend |
| W-30 | loss evaluation.losses → decide.losses | Losses | always | ✓ | ✓ |
| W-31 | loss evaluation.estimate → raise events.estimate | Estimate | always | ✓ | ✓ |
| W-32 | rule check.verdict → decide.rule | Verdict | always | ✓ | ✓ |
| W-33 | decide.decision → land.decision | Decision | always | ✓ | ✓ |
| W-34 | decide.decision → advance.decision | Decision | always | ✓ | ✓ |
| W-35 | decide.decision → raise events.decision | Decision | always | ✓ | ✓ |
| W-36 | decide.decision → reply.decision | Decision | always | ✓ | ✓ |
| W-37 | disturbance input.disturbance → land.disturbance | Disturbance | always | ✓ | ✓ |
| W-38 | land.answer → advance.answer | Answer | always | ✓ | ✓ |
| W-39 | land.answer → raise events.answer | Answer | always | ✓ | ✓ |
| W-40 | land.answer → reply.answer | Answer | always | ✓ | ✓ |
| W-41 | advance.held → raise events.held_after | Held | always | ✓ | ✓ |
| W-42 | raise events.events → verbose persistence.events | Events | χ (target) | ✓ χ on | ✓ χ on |
| W-43 | raise events.events → logging rules.events | Events | logging part (target) | ✓ | — target dropped |
| W-44 | observe.positions → logging rules.positions | Positions | C-K5 | ✓ stage entered | — C-K5 null; target dropped |
| W-45 | observe.observation → logging rules.observation | Observation | C-K6 | ✓ draft written | — C-K6 null; target dropped |
| W-46 | logging rules.payloads → logging pipeline.payloads | Payloads | logging part (target) | ✓ | — both ends dropped |
| W-53 | observe.reports → raise events.reports | Reports | always (no coupling, §3) | ✓ (always empty here) | ✓ (empty: K^ext = ∅) |
| W-47 | land.world → observe.world | World | cross-step | ✓ | ✓ |
| W-48 | land.world → land.world | World | cross-step | ✓ | ✓ |
| W-49 | advance.held → intake.held | Held | cross-step | ✓ | ✓ |
| W-50 | advance.held → observe.held | Held | cross-step | ✓ | ✓ |
| W-51 | advance.held → land.held | Held | cross-step | ✓ | ✓ |
| W-52 | advance.held → advance.held | Held | cross-step | ✓ | ✓ |

Counts. Letters: all 47 in-step wires and all 6 cross-step (§4.3 count line). Eligibility: 42 in-step
(47 less W-25, W-43, W-44, W-45, W-46) and 6 cross-step. Input left unfed in Eligibility: loss
inputs.positions, constant in that input (§4.3 last paragraph; FR-48). Output with no consumer: none in
either class (observe.last is consumed on W-20 in both).

---

## 3a. Couplings declared or nulled

| Coupling | Letters | Reason (doc) | Eligibility | Reason (doc) |
|---|---|---|---|---|
| C-K1 | declared, stage-named Γ | "The grants name a stage (C-K1)" | declared, Γ = none × all × ∗ | "C-K1 (the empty policy's Γ)"; §2.5 |
| C-K2 | declared: K_φ, Sc, Wr | has_draft reads the observed draft | declared: K_φ, Sc, Wr | changes_something reads the observed `changed` |
| C-K3 | declared: β_1 | missing parts reads request, draft, signature | declared: β_1 | the loss replays cases under draft and released |
| C-K4 rule | declared | rules on write (directional), finish (elementwise), sign (inform only) | declared | amend elementwise, so a rise is refused |
| C-K4 binding | declared | stages to go reads σ | **null** | "no loss reads σ"; W-25 leaves |
| C-K4 condition read | declared | send gated on measured missing parts = 0 | declared | release gated on loss within ε (12:29) |
| C-K5 | declared | stage entered logged; Log reads σ | **null** | goes with the null logging part |
| C-K6 | declared | draft written logged; Log reads observed request | **null** | goes with the null logging part |

Interconnection matrix (§3): Letters has all six possible ones; Eligibility has domain–process,
domain–metric, process–metric and process–role (four).

---

## 4. Guesses, ambiguities and silences

Ordered roughly by how much they block a logical design.

1. **Aff_S tier.** §1.5's table and §6.5 make Aff_S **bound** (the instance's systems, through observe's
   adapters). Both docs list an Aff_S rule ("open needs a non-empty request", "amend must carry a draft")
   among what the *class* declares. Either the class supplies a concrete predicate that the bound observe
   evaluates, or the docs put an instance fact in the class. The inputs do not say which block holds the
   predicate. Not derivable.
2. **Who computes "within its tolerance" on Measured.** The Measured type carries each y value "with
   whether it lies within its tolerance" (§4.3 type table), and it is produced by observe (bound), but
   observe's fill (§4.2) lists only K_φ, β_i and Log, not ε. The state check's fill lists "C-K4's
   conditions on y", not ε. ε is a metric declaration filling loss evaluation. Eligibility's
   within_tolerance needs ε at the state check. Which block reads ε for that, and on what wire, is not
   derivable.
3. **Is reading idx(y) alone a C-K4 declaration?** §2.2 C-K4 row and §3 say yes ("conditions that read
   idx(y) or the values in y"; W-20 is C-K4-marked and is the only path for idx(y) to the state check).
   DEP-6 and the glossary's `idx` entry say a guard may read idx(y) and needs C-K4 only for the *values*.
   Both examples declare a value read, so the answer does not change them, but a class that only wants
   "measured at least once" is ambiguous.
4. **Statuses in Letters.** Positions are (s, q, ϑ) (§1.4), but Letters declares no Θ. Whether Θ defaults
   to a singleton, or the status is absent, is not stated. "send ... closes the case" also uses a notion
   ("closed") the spec does not define for Letters (stages "need not be final", §1.4). Not derivable.
5. **τ statuses in Eligibility.** The doc gives target stages but statuses only for review-pass
   (approved) and release (closed). I guessed open for amend, submit and review-fail.
6. **Parameters vs written values.** x̃ uses "the values u declares for Wr(a, p)" (§2.3), but the spec
   gives no map from a parameter to the variable it writes. The docs rely on a naming convention ("Wr
   (each from the parameter of its name)"). Likewise whether P_a's value set is X_k (Eligibility:
   "draft, in X_draft") is not stated; FR-53's test name implies intake checks X_draft, but §4.2 fills
   intake only with A and P_a. Guess: P_a = X_k for the same-named k.
7. **Observe's read plan per proposal.** §4.2 says observe reads what K_φ, β_i and Log name, not per
   proposal. The docs narrow it ("every held case for a_y and the rules' actions"); for Letters, Log needs
   the observed request whenever draft written may fire, but the inputs do not say for which proposals
   observe reads Log's variables, or which conditions' K_φ it reads (the action's guards only, or all).
   The logical level must define the read set as a function of the proposal. Not derivable.
8. **How E_P and E_D events are triggered.** Raise events is filled by the *sets* E_P and E_D (§4.2), but
   the predicate saying when each kind fires ("stage entered when a landing changes the stage", "draft
   written on a landing that writes the draft") has no symbol. Also: Letters has K^ext = {request} but no
   E_D kind for a request change; Eligibility's E_D declared kinds are unstated (empty in effect). The kind
   a report carries, if the adapters did report, is not derivable.
9. **Kind → store mapping.** Letters sends decision to the justifications store and the other two kinds to
   the case log. §2.4 has Log produce a payload and Payloads carry "its stores" (G-12, §7.3), but no
   declared symbol maps kinds to stores. Which part of the logging policy holds it is not derivable.
10. **Which declarations fill no block.** X_k, DW, K^der/in, K^ext and Υ_D are concrete declarations
    (§2.1) but no row of §4.2 lists them as a fill. Υ_D and K^ext constrain the instance and the analysis
    (§1.5, §6.5); K^der/in constrain land (FR-69). At the logical level they have no block to sit in, so
    they would be conformance data or nothing. Neither doc states DW at all; Eligibility does not state
    in(changed) (guessed {draft, released, cases}).
11. **Class content in abstract types.** Observation, Draft, Measured and OracleInputs are abstract
    (§4.3), but carry values whose sets are concrete (X_k, ℝ≥0^m). For a logical "data standard per wire"
    (CON-28), each class needs a schema refining these types. Rule 1 allows a subtype on a wire, but the
    inputs do not say whether a class may or must narrow them. Not derivable.
12. **"Version" and the verbose entries.** Eligibility says "version 1 in force", and the envelope holds
    "the versions in force" (§2.4 item 4), but the envelope is formed by the logging pipeline, which is
    dropped. Whether verbose persistence also forms envelopes (Entries carries z_e, so it seems so) and
    whose version (metric, §2.1? the class?) is meant is not stated. Letters states no version.
13. **Separation of duty.** Eligibility says "no separation of duty is declared". No symbol in the inputs
    can declare one: Γ reads roles, names and stages, never the actor (§2.5), so an SoD rule has no slot.
    The phrase suggests a slot that does not exist. Not derivable.
14. **"The forms supported are elementwise and inform only."** 𝓡 is abstract with three forms (§2.3). A
    class restricting the supported forms has no symbol. Read as "this class uses elementwise only, and
    with m = 1 directional is equivalent"; a guess.
15. **The measurement's event partition (DEP-20, §7.3).** Both classes measure, and both persist events
    verbosely; Letters' case log is partitioned by case. Where a no-case measurement event goes is
    explicitly left open. Under Letters' N_B = {decision}, the measurement's *decision* event is logged to
    the justifications store, which must also take a no-case event; open.
16. **S_χ binding.** Neither doc names the verbose store; both instances bind "χ". Guessed that the
    instance binds S_χ with χ.
17. **The empty role policy keeps W-17.** §2.5 says W-17 is present under the empty policy, though Γ is
    stage-free and the role check never needs the stage. That is derivable, but a logical design that
    prunes unused inputs would remove it. The rule (presence by declaration, not by use) should be kept
    explicit.
18. **System-wide gate in Letters.** measured_complete reads the system-wide missing-parts component, so
    one unfinished letter blocks every send (the doc says so, citing §2.3). Derivable, but worth flagging:
    the class as described is a bad game on purpose or by accident (CON-31 lets it run).
19. **Stages-to-go intermediate values.** The doc gives 4 at ∅ and 0 at sent; 3, 2, 1 for intake,
    drafting, signing is a guess (it does not affect the block or wire structure).
20. **Pl and cov.** Neither doc mentions relaxation places; read as ∅. If they were non-empty, Γ would
    need grants of places.

What the inputs determined without guessing: the block set and tiers, the GDS roles, every wire's presence
and type, the dropped blocks, the unfed input, and every coupling's status, for both classes.
