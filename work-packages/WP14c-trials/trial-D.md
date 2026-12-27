# Derivation trial D: the logical level of two worked examples, from the functional inputs alone

Inputs read: `conceptual.md`, `spec.md`, `glossary.md`, `requirements.md`, and the module docstrings of
`examples/minimal.py` (class `Review`, instance `Desk`) and `examples/traceability.py` (class `Trace`,
instance `Office`). Nothing else was read. "§" is `spec.md`. "MD" is the minimal docstring, "TD" the
traceability one. Tier order used below: abstract (base), concrete (class), bound (instance).

---

## Part A. `Review` / `Desk`, the minimal class (MD; §4.8)

### A.1 Declarations, as derived

| Part | Declaration | Value in `Review` | Tier | Cite |
|---|---|---|---|---|
| domain | K | {text, note} | concrete | §1.1 table; MD |
| domain | X_text, X_note | not given (text is checked for emptiness and length > 280, so a string is implied) | concrete | §1.1 table |
| domain | K^der, in | ∅ | concrete | §1.1 table; MD "no derived variable" |
| domain | K^ext, Υ_D | undeclared, so K^ext = K and Υ_D = X_D × X_D | concrete | §1.3, last paragraph and table |
| domain | DW | not declared in MD | concrete | §1.3 table; §2.1 Domain row |
| domain | E_D | no kind named; "one event per outside change the adapters report (here none)" | concrete | §2.4 item 1; §2.1 |
| process | S; S₀; Q | {drafting, review, accepted}; {drafting}; Q(s) = ∅ for every s | concrete | §1.4 table |
| process | Θ | not given ("closed" is used as a status at accepted) | concrete | §1.4 table |
| process | A; P_a | write(text, submit); decide(verdict, note, edit) | concrete | §1.4 table |
| process | Aff_P | ∅ ↦ {write}; drafting ↦ {write}; review ↦ {decide}; accepted ↦ ∅ | concrete | §1.4; MD |
| process | τ_write | (∅, p) ↦ drafting; (drafting, p) ↦ review if submit, else drafting | concrete | §1.4; MD |
| process | τ_decide | (review, p) ↦ (accepted, status closed) if verdict = "accept", else drafting | concrete | §1.4; MD |
| process | 𝒞; guard | {has_text, too_long}; guard(decide) = [(MUST, has_text)], guard(write) = [(SHOULD NOT, too_long)] | concrete | §1.4 table; §1.5 |
| process | Pl; cov | not mentioned; taken as ∅ | concrete | §1.4 table |
| process | E_P | {stage entered} | concrete | §2.4 table; MD |
| C-K2 | K_φ | K_has_text = K_too_long = {text} (the proposal's case's record) | concrete | §2.2 table; §1.1 |
| C-K2 | Wr | Wr(write, p) = {text} if text given, else ∅; Wr(decide, p) = {note} ∪ ({text} on an edit) | concrete | §2.2 table |
| C-K2 | Sc | Sc(drafting) = {text}, Sc(review) = {note}, Sc(accepted) = ∅; at ∅, Sc(τ_write(∅, p)) = {text} | concrete | §2.2, paragraph after DEP-7 |
| roles | R, μ | null part, folded: R = {none} | concrete (null) | §2.1 Role row; §2.5 "The empty role policy" |
| metric | m, In, cond, ε, version | null: m = 0, no a_y, Y_∅ = {∅} | concrete (null) | §2.1 Metric row |
| logging | 𝒮, N_B, Log | null: no store, no rule, T(e) = ⊥ | concrete (null) | §2.1 Logging row |
| C-K1, C-K3, C-K4, C-K5, C-K6 | all | null, since each touches a null part | concrete (null) | §2.2 "A coupling with a null part is null" |
| instance | Aff_S | MD: "none declared; observe affords every action", so ⊤ for every (a, p) | bound per §1.5 table (see G-2) | §1.5 table |
| instance | χ; 𝒮_χ | χ = ⊤ by default; 𝒮_χ not named in MD | bound | §2.4 table |
| instance | C, x₀ | from the run's initial state | bound | §1.4 table; §6.5 |
| instance | authority | toy token table (ana, ben; claims unused) | bound | §4.2 identify row |
| instance | adapters, systems, δ, ans | one in-memory record of (value, token) per case and variable fills observe and land | bound | §4.2 observe and land rows |

### A.2 Block list (20 blocks; §4.2 table, §4.8)

| # | Block | GDS role | Tier | In `Review`/`Desk` | Fill or constant | Cite |
|---|---|---|---|---|---|---|
| 1 | request | BoundaryAction | bound | bound | the agent | §4.2; MD instance |
| 2 | disturbance input | BoundaryAction | bound | bound | the world and the systems | §4.2; MD instance |
| 3 | intake | Policy | concrete | filled | A, P_a; C read from Held | §4.2 |
| 4 | identify | Policy | bound | bound | toy authority | §4.2; MD instance |
| 5 | role assignment | Policy | concrete | null-filled, folded | constant {none} | §4.2 row; §4.8 |
| 6 | observe | Policy | bound | bound | in-memory adapters reading K_φ = {text}; reports none | §4.2; MD instance |
| 7 | role check | Policy | concrete | null-filled, folded | constant permit | §4.2; §4.8 |
| 8 | state check | Policy | concrete | filled | Aff_P, 𝒞, guard; K_φ, Sc, Wr | §4.2 |
| 9 | loss inputs | Policy | concrete | null-filled, folded | no query | §4.2; §4.8 |
| 10 | oracle calls | Policy | bound | null-filled, folded | the empty family | §4.2; §4.8 |
| 11 | loss evaluation | Policy | concrete | null-filled, folded | none on `estimate` and `losses` | §4.2; §4.8 |
| 12 | rule check | Policy | concrete | null-filled, folded | constant permit | §4.2; §4.8 |
| 13 | decide | Policy | abstract | base | base | §4.2 |
| 14 | land | Mechanism | bound | bound | in-memory record; stale test on positions and tokens | §4.2; MD instance |
| 15 | advance | Mechanism | concrete | filled | τ_a | §4.2 |
| 16 | raise events | ControlAction | concrete | filled | E_P = {stage entered}; E_D from reports; E_B | §4.2; §2.4 |
| 17 | verbose persistence | ControlAction | bound | bound, present (χ = ⊤) | χ, 𝒮_χ | §4.2; §4.8 |
| 18 | logging rules | ControlAction | concrete | dropped | n/a | §4.2; §4.8 |
| 19 | logging pipeline | ControlAction | bound | dropped | n/a | §4.2; §4.8 |
| 20 | reply | ControlAction | abstract | base | base | §4.2 |

Reduced step (§4.8): blocks 1–4, 6, 8, 13–16, 20, and 17 while χ = ⊤: 12 blocks. Positions-only variant
`Review(coupled=False)`: the same blocks.

### A.3 Couplings (§2.2, §3)

| Coupling | In `Review` | Reason from MD | Wires |
|---|---|---|---|
| C-K1 | null | role part null | W-17 absent |
| C-K2 | declared (K_φ, Sc, Wr) | the guards read text; actions write text and note within scopes | W-19 present |
| C-K3 | null | metric null | W-26 absent |
| C-K4 (rule, binding, condition read) | null | metric null | W-29, W-25, W-20 absent |
| C-K5 | null | logging null | W-44 absent |
| C-K6 | null | logging null | W-45 absent |

`Review(coupled=False)` nulls C-K2 too: W-19 absent, Wr = Sc = ∅, K_φ = ∅ (§4.8 last sentences). MD also
says "so there are no guards" (see G-14).

### A.4 Wire table: see Part C (shared with `Trace`).

Counts for `Review`/`Desk` with χ = ⊤:
- unfolded step: the 36 always-wires, plus W-19 and W-42: 38 in-step, plus W-47 to W-52: 44 (§4.3 counts).
- reduced step (folded): W-1 to W-5, W-7, W-10, W-12 to W-14, W-18, W-19, W-21, W-23, W-33 to W-41,
  W-53, W-42, plus six cross-step: 25 + 6 = 31 (§4.8). The folded blocks' outputs reach consumers as
  constants: W-16 → `raise events.roles` = {none}; W-22 → `decide.role` = permit; W-30 → `decide.losses`
  = none; W-31 → `raise events.estimate` = none; W-32 → `decide.rule` = permit (§4.2 "Folding").
- positions-only variant: also without W-19: 24 + 6 = 30.
- with χ = ⊥ (not the default): W-42 and verbose persistence also leave.

### A.5 Types used (§4.3 table)

| Type | Tier | Used by `Review` on |
|---|---|---|
| Credential | bound | W-1 |
| Draft | abstract | W-2 (its parameter values range over the concrete P_a; see G-8) |
| Proposal | abstract | W-5, W-7, W-10 (and W-6, W-8, W-9 in the unfolded step) |
| Verdict | abstract | W-3, W-4, W-13, W-14, W-23; constants on `decide.role`, `decide.rule` |
| Actor | abstract | W-12 (W-11 unfolded) |
| RoleSet | abstract | constant {none} on `raise events.roles` (W-15, W-16 unfolded) |
| Positions | abstract | W-18 |
| Observation | abstract | W-19 (absent in the positions-only variant) |
| Measured | abstract | observe's `last` port only, no wire (§4.2 "An output with no consumer…") |
| Affordance | abstract | W-21 |
| Reports | abstract | W-53 (always empty for `Desk`) |
| OracleInputs, RawLosses, Estimate, Losses | abstract, concrete, abstract, abstract | only as folded constants (Estimate none on W-31's port, Losses none on W-30's port); RawLosses is concrete with m = 0 (see G-16) |
| Decision, Answer, Result, Events, Entries | abstract | W-33 to W-36; W-38 to W-40; reply; W-41's target and W-42; verbose entries |
| Disturbance, World, Held | abstract | W-37; W-47, W-48; W-41, W-49 to W-52 |
| Payloads | concrete | not used (logging dropped) |

Class-level concrete types: X_text, X_note, P_write, P_decide, S, Θ, the guard conditions' signatures
φ : X̂ × C → 𝔹_? (§1.4 table).

---

## Part B. `Trace` / `Office`, the traceability class (TD)

### B.1 Declarations, as derived

| Part | Declaration | Value in `Trace` | Tier | Cite |
|---|---|---|---|---|
| domain | K | {requirements, evidence, attestation} | concrete | §1.1 |
| domain | X_k | requirements: id ↦ (floor, revision); evidence: requirement id ↦ (evidence id, measured value, revision covered); attestation: rationale text | concrete | §1.1 |
| domain | K^der | ∅ | concrete | §1.1 |
| domain | K^ext; Υ_D | {requirements}; undeclared, so X_D × X_D | concrete | §1.3 |
| domain | DW | not declared in TD | concrete | §1.3 |
| domain | E_D | {changed outside}, from the adapters' reports (W-53) | concrete | §2.4 item 1 |
| process | S; S₀; Q | {analyse, review, attest, closed}; {analyse}; Q(s) = ∅ | concrete | §1.4 |
| process | Θ | not given (closed is used as a status) | concrete | §1.4 |
| process | A; P_a | open, record(evidence), submit, pass, redirect, attest(attestation), reopen | concrete | §1.4 |
| process | Aff_P | ∅: open; analyse: record, submit; review: pass, redirect; attest: attest, reopen; closed: reopen | concrete | §1.4 |
| process | τ | open → analyse; record → analyse (stays); submit → review; pass → attest; redirect → analyse; attest → (closed, status closed); reopen → analyse | concrete | §1.4 |
| process | 𝒞; guard | {all_evidenced, outdated}; attest: (MUST, all_evidenced), (MUST NOT, outdated); submit: (SHOULD, all_evidenced); reopen: (MUST, outdated) | concrete | §1.4; §1.5 |
| process | Pl; cov | not mentioned; taken as ∅ | concrete | §1.4 |
| process | E_P | {attested}, "raised on attest's landing with its estimate" | concrete | §2.4 (but see G-4) |
| C-K2 | K_φ | both conditions: {requirements, evidence} of the proposal's case | concrete | §2.2 |
| C-K2 | Wr | record ↦ {evidence}; attest ↦ {attestation}; every other action ↦ ∅ | concrete | §2.2 |
| C-K2 | Sc | analyse {evidence}, review ∅, attest {attestation}, closed ∅; open at ∅ takes Sc(analyse) | concrete | §2.2 |
| roles | R; μ | {operator, reviewer, engineer}; operators ↦ operator, reviewers ↦ reviewer, engineers ↦ engineer | concrete | §2.5 table |
| C-K1 | Γ | (operator, open, ∅), (operator, record, analyse), (operator, submit, analyse), (operator, reopen, ∗); (reviewer, pass, review), (reviewer, redirect, review); (engineer, record, analyse), (engineer, submit, analyse), (engineer, attest, attest), (engineer, reopen, ∗); (reviewer, a_y, ∅ or ∗), (engineer, a_y, ∅ or ∗) | concrete | §2.2 table; §2.5; §4.6 |
| metric | m; i | 2: untraced, shortfall | concrete | §2.3 table |
| metric | In_i; β_i | names not given; β binds requirements and evidence (C-K3), no σ | concrete | §2.2 table |
| metric | cond_i | a non-negative number read as a real | concrete | §2.3 |
| metric | ε | (0, 0.5) | concrete | §2.3 table |
| metric | version | "version 1 in force", listed under the instance (see G-12) | concrete per §2.1 | §2.1 Metric row |
| C-K4 | rule; ν | record ↦ inform only; attest ↦ inform only; no ν | concrete | §2.2; §2.3 |
| logging | 𝒮 | {attestations store, case log, re-run records} | concrete; backends bound | §2.4 table |
| logging | N_B; N_P; N_D | {refusal}; {attested}; {changed outside} | concrete | §2.2; §2.4 |
| logging | Log | attested: reads σ before the step (W-44); refusal: base payload; changed outside: reads ξ̂ (W-45), "the requirements revised after their evidence" | concrete | §2.4 item 3 |
| instance | Aff_S | TD lists "attest needs a non-empty attestation" under the class | bound per §1.5 (see G-2) | §1.5 table |
| instance | authority | token table: assistant-1 (operators), ivy (reviewers), eli (engineers) | bound | §4.2 identify |
| instance | adapters | remember each requirements record's token, report a change once as changed outside, read that case's requirements and evidence for Log; absent record = none with token 0 | bound | §4.2 observe; §1.1 "Partial assignments" |
| instance | ℓ₁, ℓ₂ | "the two oracles" | bound | §2.3 table |
| instance | store backends | "the stores" | bound | §2.4 table (𝒮) |
| instance | χ | ⊥ by default | bound | §2.4 table |

### B.2 Block list

| # | Block | GDS role | Tier | In `Trace`/`Office` | Fill | Cite |
|---|---|---|---|---|---|---|
| 1 | request | BoundaryAction | bound | bound | the agent | §4.2 |
| 2 | disturbance input | BoundaryAction | bound | bound | world (changes to requirements) and systems | §4.2 |
| 3 | intake | Policy | concrete | filled | A, P_a; C from Held | §4.2 |
| 4 | identify | Policy | bound | bound | token-table authority | §4.2 |
| 5 | role assignment | Policy | concrete | filled | μ | §4.2 |
| 6 | observe | Policy | bound | bound | adapters reading K_φ ∪ β ∪ Log variables; reports changed outside | §4.2 |
| 7 | role check | Policy | concrete | filled | Γ | §4.2 |
| 8 | state check | Policy | concrete | filled | Aff_P, 𝒞, guard; K_φ, Sc, Wr; no C-K4 condition | §4.2 |
| 9 | loss inputs | Policy | concrete | filled | β (C-K3 only); τ and declared write values for x̃ | §4.2 |
| 10 | oracle calls | Policy | bound | bound | ℓ₁, ℓ₂ | §4.2 |
| 11 | loss evaluation | Policy | concrete | filled | cond_i, ε; `estimate` for record and attest, `losses` for a_y | §4.2 |
| 12 | rule check | Policy | concrete | filled | rule (inform only ×2) | §4.2 |
| 13 | decide | Policy | abstract | base | | §4.2 |
| 14 | land | Mechanism | bound | bound | in-memory record; stale test on positions, tokens, idx(y) | §4.2 |
| 15 | advance | Mechanism | concrete | filled | τ_a; y⁺ on a_y | §4.2 |
| 16 | raise events | ControlAction | concrete | filled | E_P {attested}, E_D {changed outside}, E_B incl. measurement | §4.2 |
| 17 | verbose persistence | ControlAction | bound | dropped (χ = ⊥) | | §4.2 row "dropped while χ = ⊥" |
| 18 | logging rules | ControlAction | concrete | filled | N_B, N_P, N_D, Log | §4.2 |
| 19 | logging pipeline | ControlAction | bound | bound | three stores; Env, H | §4.2 |
| 20 | reply | ControlAction | abstract | base | | §4.2 |

No block is null-filled or folded. One is dropped, and only by the instance's χ.

### B.3 Couplings

| Coupling | In `Trace` | Reason from TD | Wire |
|---|---|---|---|
| C-K1 | declared (Γ, stage-named and ∗) | grants name a stage or every stage | W-17 |
| C-K2 | declared | guards read requirements and evidence; record and attest write within scope | W-19 |
| C-K3 | declared (β on requirements, evidence) | losses read the domain alone | W-26 |
| C-K4 rule | declared (inform only on record, attest) | estimates shown, never gate | W-29 |
| C-K4 binding to σ | null | "no loss reads σ" | W-25 absent |
| C-K4 condition read (idx(y), y) | null | "the process never gates on a loss" | W-20 absent |
| C-K5 | declared (N_P = {attested}) | Log reads σ for attested | W-44 |
| C-K6 | declared (N_D = {changed outside}) | Log reads ξ̂ for changed outside | W-45 |

Matrix M (§3): every possible one is one (domain–process, domain–metric, domain–logging, process–metric,
process–logging, process–role).

### B.4 Wire counts

36 always-wires, plus the six present coupled wires (W-17, W-19, W-26, W-29, W-44, W-45), plus W-43 and
W-46 (logging present), without W-42 (χ = ⊥): 44 in-step, plus W-47 to W-52: 50. With χ = ⊤: 51.

### B.5 Types used

All 24 step types of §4.3 except that Entries arrives only from the logging pipeline (verbose
persistence dropped). Tiers as §4.3: Credential bound; RawLosses concrete (form: one non-negative number
per loss); Payloads concrete (the three kinds' Log payloads with their stores); the rest abstract.
Measured: observe's `last` port has no consumer (W-20 absent). Class-level concrete types: the three X_k,
P_record, P_attest, S, Θ, R, the claims μ reads, ε ∈ ℝ²_{≥0}.

---

## Part C. The wire table, both classes (§4.3 and §4.4 tables; presence per §4.3 rule 2)

Columns: M-u = `Review` unfolded, M-r = `Review` reduced (χ on), T = `Trace` (χ off). "c" = present only as
the folded block's constant on the target port. "–" = absent.

| Id | Source → target | Type | Coupling | M-u | M-r | T |
|---|---|---|---|---|---|---|
| W-1 | request.credential → identify.credential | Credential | – | ✓ | ✓ | ✓ |
| W-2 | request.draft → intake.draft | Draft | – | ✓ | ✓ | ✓ |
| W-3 | intake.verdict → identify.after | Verdict | – | ✓ | ✓ | ✓ |
| W-4 | intake.verdict → decide.intake | Verdict | – | ✓ | ✓ | ✓ |
| W-5 | intake.proposal → observe.proposal | Proposal | – | ✓ | ✓ | ✓ |
| W-6 | intake.proposal → role check.proposal | Proposal | – | ✓ | – | ✓ |
| W-7 | intake.proposal → state check.proposal | Proposal | – | ✓ | ✓ | ✓ |
| W-8 | intake.proposal → loss inputs.proposal | Proposal | – | ✓ | – | ✓ |
| W-9 | intake.proposal → rule check.proposal | Proposal | – | ✓ | – | ✓ |
| W-10 | intake.proposal → decide.proposal | Proposal | – | ✓ | ✓ | ✓ |
| W-11 | identify.actor → role assignment.actor | Actor | – | ✓ | – | ✓ |
| W-12 | identify.actor → raise events.actor | Actor | – | ✓ | ✓ | ✓ |
| W-13 | identify.verdict → observe.after | Verdict | – | ✓ | ✓ | ✓ |
| W-14 | identify.verdict → decide.identity | Verdict | – | ✓ | ✓ | ✓ |
| W-15 | role assignment.roles → role check.roles | RoleSet | – | ✓ | – | ✓ |
| W-16 | role assignment.roles → raise events.roles | RoleSet | – | ✓ | c | ✓ |
| W-17 | observe.positions → role check.positions | Positions | C-K1 | – | – | ✓ |
| W-18 | observe.positions → state check.positions | Positions | – | ✓ | ✓ | ✓ |
| W-19 | observe.observation → state check.observation | Observation | C-K2 | ✓ | ✓ | ✓ |
| W-20 | observe.last → state check.last | Measured | C-K4 condition | – | – | – |
| W-21 | observe.afforded → state check.afforded | Affordance | – | ✓ | ✓ | ✓ |
| W-22 | role check.verdict → decide.role | Verdict | – | ✓ | c | ✓ |
| W-23 | state check.verdict → decide.state | Verdict | – | ✓ | ✓ | ✓ |
| W-24 | state check.verdict → loss inputs.after | Verdict | – | ✓ | – | ✓ |
| W-25 | observe.positions → loss inputs.positions | Positions | C-K4 binding | – | – | – |
| W-26 | observe.observation → loss inputs.observation | Observation | C-K3 | – | – | ✓ |
| W-27 | loss inputs.queries → oracle calls.queries | OracleInputs | – | ✓ | – | ✓ |
| W-28 | oracle calls.raw → loss evaluation.raw | RawLosses | – | ✓ | – | ✓ |
| W-29 | loss evaluation.estimate → rule check.estimate | Estimate | C-K4 rule | – | – | ✓ |
| W-30 | loss evaluation.losses → decide.losses | Losses | – | ✓ | c | ✓ |
| W-31 | loss evaluation.estimate → raise events.estimate | Estimate | – | ✓ | c | ✓ |
| W-32 | rule check.verdict → decide.rule | Verdict | – | ✓ | c | ✓ |
| W-33–W-36 | decide.decision → land / advance / raise events / reply | Decision | – | ✓ | ✓ | ✓ |
| W-37 | disturbance input.disturbance → land.disturbance | Disturbance | – | ✓ | ✓ | ✓ |
| W-38–W-40 | land.answer → advance / raise events / reply | Answer | – | ✓ | ✓ | ✓ |
| W-41 | advance.held → raise events.held_after | Held | – | ✓ | ✓ | ✓ |
| W-42 | raise events.events → verbose persistence.events | Events | droppable (χ) | ✓ | ✓ | – |
| W-43 | raise events.events → logging rules.events | Events | droppable | – | – | ✓ |
| W-44 | observe.positions → logging rules.positions | Positions | C-K5 | – | – | ✓ |
| W-45 | observe.observation → logging rules.observation | Observation | C-K6 | – | – | ✓ |
| W-46 | logging rules.payloads → logging pipeline.payloads | Payloads | droppable | – | – | ✓ |
| W-53 | observe.reports → raise events.reports | Reports | – (§3, after the table) | ✓ | ✓ | ✓ |
| W-47, W-48 | land.world → observe.world, land.world (next step) | World | cross-step | ✓ | ✓ | ✓ |
| W-49–W-52 | advance.held → intake / observe / land / advance .held (next step) | Held | cross-step | ✓ | ✓ | ✓ |

---

## Part D. Where the inputs under-determine the logical level

Each item is a guess I made or a place the inputs are silent or disagree. The higher-numbered items are
smaller.

**G-1. The tier order is stated both ways.** §4.2 says a port's type "is of that tier or higher"; §4.3
says only bound blocks may pass the bound Credential, and only concrete or bound blocks may use the
concrete RawLosses and Payloads, which makes abstract the "highest". §5.2 calls bound "the highest of
the blocks it composes", and FR-47 says "no type of a lower tier than its own". If bound is highest,
FR-47 would forbid a concrete block from using abstract types such as Proposal. I used: a block may use
types of its own tier or of a tier nearer the base. A logical type checker needs one order.

**G-2. Aff_S's tier.** §1.5 makes Aff_S bound (the systems' declaration, read by observe). Both docstrings
list it under "The class declares": MD has "none declared; observe affords every action", and TD has
"attest needs a non-empty attestation". The spec also gives no default for an undeclared Aff_S. I put it
on the instance and took ⊤ as the default, but that is a guess.

**G-3. Guards cannot read parameters.** φ : X̂ × C → 𝔹_? (§1.4) takes no p. So `too_long` on `write` reads
the *observed* text, the one before the write, not the text proposed. A parameter test such as "attest
needs a non-empty attestation" has no concrete slot. Its only candidate homes are P_a (intake refuses a
value outside P_a) or Aff_S (bound). TD picks Aff_S. The logical level must decide whether intake's
parameter sets, a new guard argument, or Aff_S hold parameter validity.

**G-4. Raise events' fill is under-specified.** The spec declares E_P and E_D only as sets of kinds (§2.1,
§2.4 table). Its rule is that E_P events are stage entries "when σ_c changes" and E_D events come from
landed writes and from reports. TD's `attested` is raised on one action's landing and carries its
estimate. That is not a stage entry, and §2.4 gives the estimate only to the decision's (E_B) event. MD's
`stage entered` fires "when a landing changes the case's stage", while §2.4 says when σ_c changes, which
includes a change of status alone. Neither example says which landed writes raise which E_D kind, and the
spec gives no map from a write to an E_D kind. The block needs a declared map from (decision, answer,
held_after, estimate) to events and payloads, and the spec does not type one.

**G-5. E_D for the minimal class is unnamed.** MD names no E_D kind. A report's kind "in E_D" is assigned by
the bound adapters (§4.3 Reports), so the class may not know its own kinds.

**G-6. The base kinds disagree.** §2.4 gives E_B as refusals, *checks*, decisions, landings and the
measurement. The docstrings list decision, landing, refusal (and measurement), with no check events. I
cannot tell whether check events are raised.

**G-7. Θ and positions.** Neither class gives its statuses or the status a case enters with. "closed" is
used as a status in both. So Positions and τ's codomain cannot be written in full.

**G-8. Value and parameter types.** X_k is not given for MD, and P_a's types are not given for either
class. MD's `edit` could be a flag or the replacement text. Draft and Observation are typed abstract, but
they carry concrete P_a and X_k values. Whether the logical types are generic over the class's
declarations is not said. FR-53 names an "x_draft" that the spec does not define.

**G-9. DW against Wr (gap G-1).** §1.3 and §2.1 put DW, with consistency scope and refused-confirm
outcome, in the required domain part. Neither docstring declares DW; both declare Wr. I assumed no
declared outcomes. The logical level must say whether DW is required, derivable from Wr, or optional.

**G-10. Relaxation places.** Neither docstring mentions Pl or cov. I took them as ∅, but the inputs do not
say "no relaxations".

**G-11. Grants of a_y.** TD says the reviewer and the engineer may measure but not at which stage mark. §4.6
allows ∅ or ∗. I left it open.

**G-12. Version.** §2.1 makes the metric version a class declaration. Both docstrings put "version 1 in
force" under the instance, beside χ. MD has no metric part, so its "version" must be of something else,
perhaps the envelope's "versions in force" (§2.4 item 4), which the spec does not enumerate.

**G-13. The verbose store.** `Desk` turns χ on, but MD never names 𝒮_χ. I cannot derive where the entries
go.

**G-14. What the positions-only variant drops.** §4.8 nulls C-K2 (K_φ = Wr = Sc = ∅) and keeps the guards,
which then give cannot be determined. MD says nulling C-K2 leaves "no guards". guard is a process
declaration, not C-K2's, so removing it is a process change. The two readings give different refusals:
`decide` refused as cannot be determined, or permitted.

**G-15. Observe's read set and the cases it reads.** §4.2 says observe reads the variables K_φ, β_i and Log
name. §1.1 says "the values of the variables a check needs". It is not clear whether the read set depends
on the proposal (a_y needs every case for L; `submit`'s guard needs only its case) or is the union. TD's
adapters read *another* case's records (the reported case) for Log on W-45, but Log's read is not
indexed by the event's case in the spec. Losses read "over every case" through β, which names only
kinds. I read that as every held case (§2.3), which is a derivation but an implicit one.

**G-16. Bound blocks parameterised by class declarations.** Observe, which is bound, must know K_φ, β and
Log. Land, also bound, runs the base's abstract stale test over the reads in d. Oracle calls, bound,
takes a null filling (the empty family) that no instance supplies. The spec does not give the interface
by which concrete declarations reach a bound fill, or who supplies a bound block's null filling. RawLosses
with m = 0 is a concrete type that the class does not declare.

**G-17. World as data.** W-47 and W-48 carry World (ξ) from land to observe and land. But both `Desk` and
`Office` fill observe and land with *one* in-memory object. I cannot tell whether World is a value on a
wire or a handle to shared bound state.

**G-18. Partition of case-less refusals.** DEP-20 leaves the measurement's event without a partition. A
*refused* a_y also raises a refusal, which `Trace` logs to the case log, partitioned by case (§2.4 item 4).
That event has no case either, and the spec leaves it open.

**G-19. Log payloads.** "attested: Log reads σ before the step" and "changed outside: as the requirements
revised after their evidence" do not give the payload's fields. Payloads is concrete, and its form is not
derivable.

**G-20. In_i and β per loss.** Input names are not given. "β binds requirements and evidence" does not say
whether each loss binds both.

**G-21. Where tolerances are reported.** ε = (0, 0.5) is "reported against" (§2.3), but no port or event
field carries the report except Measured (W-20, absent here).

**G-22. Class reduction against instance reduction.** Verbose persistence is dropped by χ, an instance
setting. FR-18 cites a test that "the traceability class … reduction keeps every block", but `Office`
defaults χ to ⊥, which drops a block. So the reduced step is a property of the class and instance
together, and the spec does not say at which level the reduction is taken.

**G-23. τ_write at ∅ with submit set.** MD says "to review when submit is set *at drafting*". I read a start
with submit as going to drafting.

**G-24. Outside change that is not reported.** `Review` leaves K^ext = K, so text and note may change
outside byoo, yet `Desk`'s adapters "report no outside change". The stale test still catches such a
change (§4.9), so this is legal. But "byoo notices an outside change" (§1.3) then rests only on the stale
test, and no E_D event is raised.

Derivable without guessing: the block roles and tiers, every wire's presence for both classes, the wire
counts (`Review`: 44 unfolded and 31 reduced; `Trace`: 50), the coupling column, and the folded constants.
These follow mechanically from §4.2, §4.3 rule 2, §4.8 and the docstrings' coupling lists.
