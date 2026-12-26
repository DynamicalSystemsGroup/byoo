# Derivation trial B: the logical step of the two worked examples

Inputs only: `conceptual.md`, `spec.md`, `glossary.md`, `requirements.md` (all in
`notes/mission-2/functional/`), and the module docstrings of `spec/functional/examples/minimal.py`
(class `Review`, instance `Desk`) and `traceability.py` (class `Trace`, instance `Office`). No other
file was read.

Citation shorthand. §n.m is a section of `spec.md`. T4.2 is the block table (§4.2), T4.3t the type
table, T4.3w the wire table (§4.3), T4.4 the cross-step table, T2.1 and T2.2 the part and coupling
tables, T3 the coupling-to-wire table (§3). FR-n is a row of `requirements.md`; G: is a glossary row;
Doc-R and Doc-T are the two docstrings.

Disposition vocabulary (§4.2, second paragraph; G: null filling, dropped block):
**base** = abstract, the base fills it; **class** = the class fills it (concrete); **inst** = the
instance binds it (bound); **null/fold** = null filling, constant output, folded away in the reduced
step; **drop** = dropped with its wires; **ext** = bound, but filled from outside byoo (the agent,
the world), not by the instance object the docstring names.

---

## 1. Example A: the minimal class `Review` (instance `Desk`)

What the docstring states: domain with two variables per case, `text` and `note`; process with
stages drafting, review, accepted and actions `write`, `decide`; C-K2 declared (conditions read the
observed text; each action's writes lie within its stage's scope); concrete fills intake, state check,
advance, raise events; `Desk` binds identify (toy authority over a fixed token table), observe and land
(an in-memory `(value, token)` record standing in for the systems) and the verbose switch; roles,
metrics, logging null; `Review(coupled=False)` nulls C-K2 too. This is §4.8's minimal class (§2.1,
last paragraph; FR-11).

### 1.1 Block list

Tier and GDS role from T4.2 for every row; the count check is §4.2's last paragraph (2 abstract,
10 concrete, 8 bound; 2 BoundaryActions, 11 Policies, 2 Mechanisms, 5 ControlActions).

| # | Block | GDS role | Tier | Review | What fills it here | Source |
|---|---|---|---|---|---|---|
| 1 | request | BoundaryAction | bound | ext | the agent, once per action; Doc-R does not say `Desk` binds it | T4.2; FR-59 |
| 2 | disturbance input | BoundaryAction | bound | ext | the world ($\mathcal W$) and the systems' dispositions ($\Omega$); Doc-R silent on what supplies them for `Desk` | T4.2; §1.4 |
| 3 | intake | Policy | concrete | class | $A = \{\texttt{write}, \texttt{decide}\}$, $P_a$ (not given); held ids $C$ from Held | Doc-R "concrete fills"; T4.2 |
| 4 | identify | Policy | bound | inst | `Desk`'s toy authority over a fixed token table | Doc-R; T4.2 |
| 5 | role assignment | Policy | concrete | null/fold | constant $\{\mathrm{none}\}$ for every verified actor | §4.8 bullet 2; §2.5 empty role policy |
| 6 | observe | Policy | bound | inst | `Desk`'s in-memory `(value, token)` record; reads the variables $K_\varphi$ names (at least `text`); $\beta_i$ and Log name none | Doc-R; T4.2 observe row |
| 7 | role check | Policy | concrete | null/fold | constant permit, for every verified actor | §4.8; T4.2 |
| 8 | state check | Policy | concrete | class | $\mathrm{Aff}_P$, $\mathcal C$, guard, $\mathrm{Pl}=\mathrm{cov}=\varnothing$ (assumed, G-a6); C-K2's $K_\varphi \ni \texttt{text}$, Sc, Wr | Doc-R; T4.2 |
| 9 | loss inputs | Policy | concrete | null/fold | no query ($m=0$) | §4.8; T2.1 metric row |
| 10 | oracle calls | Policy | bound | null/fold | the empty family; `Desk` binds no oracle | §4.8; T4.2 |
| 11 | loss evaluation | Policy | concrete | null/fold | none on `estimate` and on `losses` | §4.8; T4.2 |
| 12 | rule check | Policy | concrete | null/fold | constant permit (rule defined nowhere) | §4.8; T4.2 |
| 13 | decide | Policy | abstract | base | the base | T4.2 |
| 14 | land | Mechanism | bound | inst | `Desk`'s in-memory record, under the base's stale test | Doc-R; T4.2 |
| 15 | advance | Mechanism | concrete | class | the process's $\tau_a$ | Doc-R; T4.2 |
| 16 | raise events | ControlAction | concrete | class | $E_P$, $E_D$ (contents not given) beside $E_B$ | Doc-R; T4.2 |
| 17 | verbose persistence | ControlAction | bound | inst, or drop | `Desk`'s verbose switch $\chi$; in the step iff $\chi=\top$; $\mathcal S_\chi$ binding not stated | Doc-R; §4.8 bullet 1 |
| 18 | logging rules | ControlAction | concrete | drop | logging policy null | §4.8 bullet 1; FR-16 |
| 19 | logging pipeline | ControlAction | bound | drop | logging policy null | §4.8 bullet 1 |
| 20 | reply | ControlAction | abstract | base | the base | T4.2 |

Tally: class 4 (exactly Doc-R's four), null/fold 6 (five concrete, one bound), drop 2, inst 3 + the
switch, base 2, ext 2. This matches §4.8 and FR-12.

**Reduced step** (folding the six null/fold blocks): request, disturbance input, intake, identify,
observe, state check, decide, land, advance, raise events, reply, plus verbose persistence while
$\chi=\top$: 11 or 12 blocks (§4.8, second paragraph; FR-11).

**Positions-only variant** `Review(coupled=False)`: same blocks; the state check loses its C-K2 fill
($K_\varphi=\varnothing$, Wr and every Sc empty) but stays class-filled by the process, since it is
"never null" (T4.2). Observe then observes no variable (T4.2 observe row: "with no coupling naming a
variable, it observes none").

### 1.2 Wire table

See section 3 for the full 53-wire table with all three columns. Summary, from §4.8 bullet 3 and
paragraph 2, cross-checked against T4.3w's "Present" column:

- Absent (null couplings): W-17 (C-K1), W-20, W-25, W-29 (C-K4), W-26 (C-K3); W-44 (C-K5), W-45
  (C-K6). Absent with the dropped logging blocks: W-43, W-46. W-42 present iff $\chi=\top$.
- Unfolded step: 38 in-step wires with W-42 (47 − 9 − [W-42 if off]), plus W-47 to W-52.
- Removed by folding (they touch a folded block): W-6, W-8, W-9, W-11, W-15, W-16, W-22, W-24, W-27,
  W-28, W-30, W-31, W-32 (13 wires; derived by me from T4.3w, not listed in §4.8).
- Reduced step: W-1 to W-5, W-7, W-10, W-12 to W-14, W-18, W-19, W-21, W-23, W-33 to W-41, W-53,
  W-42 while on (25 with W-42), plus W-47 to W-52 (§4.8 verbatim list; my count agrees: 38 − 13 = 25).
- Positions-only: the reduced list less W-19 (§4.8, last sentences; FR-11).

The only coupled wire in `Review` is W-19 (`observe.observation` → `state check.observation`,
Observation, C-K2) (T4.3w; T3 C-K2 row).

### 1.3 Types used

Wire types (tier from T4.3t). "Port only" means the port exists on a block in the step but no wire
of this class carries it.

| Type | Tier | Unfolded | Reduced | Positions-only | Carried by |
|---|---|---|---|---|---|
| Credential | bound | yes | yes | yes | W-1 |
| Draft, Proposal, Verdict, Positions, Affordance, Reports, Decision, Disturbance, World, Held, Answer, Result, Events | abstract | yes | yes | yes | see §3 |
| Actor | abstract | yes | yes (W-12 only) | yes | W-11, W-12 |
| RoleSet | abstract | yes | no (constant) | as reduced | W-15, W-16 |
| Observation | abstract | yes | yes | port only | W-19 |
| Measured | abstract | port only | port only | port only | (W-20 absent) |
| OracleInputs | abstract | yes | no | no | W-27 |
| RawLosses | concrete | yes, empty family | no | no | W-28 |
| Estimate | abstract | yes (none) | no | no | W-31 (W-29 absent) |
| Losses | abstract | yes (none) | no | no | W-30 |
| Entries | abstract | iff $\chi=\top$ | iff $\chi=\top$ | iff $\chi=\top$ | step output of verbose persistence (§4.5) |
| Payloads | concrete | no | no | no | (W-46 absent) |
| Listing | n/a | no | no | no | closed loop only (§4.3, after T4.3t) |

Class-declared sets (concrete unless marked; tiers from the §1.1 to §2.5 object tables):

| Object | Tier | Review's value | Source |
|---|---|---|---|
| $K$ | concrete | `text`, `note`, "per case" (indexing over $C$ not derivable, G-a1) | Doc-R; §1.1 table |
| $X_\texttt{text}$, $X_\texttt{note}$ | concrete | not given | §1.1 table |
| $K^{\mathrm{der}}$, in | concrete | none mentioned; taken as $\varnothing$ | §1.1 table |
| $K^{\mathrm{ext}}$, $\Upsilon_D$ | concrete | undeclared, so $K$ and $X_D\times X_D$ | §1.3 |
| DW | concrete | not given (variables, consistency scope, refused-confirm outcome) | §1.3 table |
| $E_D$, $E_P$ | concrete | not given; both are required declarations of their parts | T2.1 |
| $S$; $S_0$ | concrete | {drafting, review, accepted}; $S_0$ not given | Doc-R; §1.4 table |
| $Q$, $\Theta$ | concrete | not given | §1.4 table |
| $A$; $P_a$; $\mathrm{Aff}_P$; $\tau_a$ | concrete | {`write`, `decide`}; rest not given | Doc-R; §1.4 table |
| $\mathcal C$; guard | concrete | at least one condition reading `text`; names and strengths not given | Doc-R; §1.4 table |
| Pl; cov | concrete | none mentioned; taken as empty | §1.4 table |
| $K_\varphi$; Sc; Wr | concrete | $K_\varphi \ni$ `text`; Sc per stage; Wr per action, within its stage's Sc | Doc-R; §2.2 table |
| $R$ | abstract value | {none} (null role policy) | §2.5 "empty role policy" |
| $m$ | concrete | 0; no $a_y$; $Y_\varnothing=\{\varnothing\}$ | T2.1 metric row |
| $\kappa$, token table, $\alpha$, $\gamma$ | bound | `Desk`'s toy authority | Doc-R; §2.5 table |
| $C$, $\sigma$, $n$, tok, $\xi$, $\chi$ | bound | `Desk` (where it holds $\sigma, n$ is not stated) | §1.1, §1.2, §1.4, §2.4 tables |

### 1.4 Couplings

| Coupling | Review | Review(coupled=False) | Reason (Doc-R, with the rule) |
|---|---|---|---|
| C-K1 role–process | null | null | roles null; "a coupling with a null part is null" (§2.2, first paragraph) |
| C-K2 process–domain | declared: $K_\varphi \ni$ `text`, Sc by stage, Wr | null | Doc-R: "its conditions read the observed text, and each action's writes lie within its stage's scope"; variant: "with C-K2 null too" |
| C-K3 domain–metric | null | null | metrics null |
| C-K4 process–metric | null | null | metrics null |
| C-K5 process–logging | null | null | logging null |
| C-K6 domain–logging | null | null | logging null |

Interconnection matrix: one entry, domain–process; none for the variant (§3, last paragraph of the
matrix text). W-53 has no coupling and stays (§3, paragraph after T3).

---

## 2. Example B: the traceability class `Trace` (instance `Office`)

What the docstring states: domain per case of requirements (floor, revision), evidence records
(measured value, revision covered) and an attestation; requirements in $K^{\mathrm{ext}}$; process
stages analyse (entry), review, attest, closed; re-entry to analyse once a requirement has changed
since its evidence; MUST on attest that every requirement has evidence, MUST NOT that none is
outdated; roles operator, reviewer, engineer with grants by stage (C-K1), only the engineer attests,
the operator proposes and operates with no attestation grant; two losses from the domain alone (C-K3),
untraced requirements and margin shortfall; the measurement $a_y$; inform-only rules on record and
attest (C-K4 rule only; σ bindings and condition reads null); logging with $\chi$ off: attestations
($N_P$, reading σ, C-K5), refusals ($N_B$), a re-run record per `changed outside` event ($N_D$,
reading the observation, C-K6). `Office` binds a toy authority, adapters and systems over an in-memory
`(value, token)` record, two oracles and the stores; its adapters report each outside change to a
requirements record once, as a `changed outside` report on W-53.

### 2.1 Block list

| # | Block | GDS role | Tier | Trace | What fills it here | Source |
|---|---|---|---|---|---|---|
| 1 | request | BoundaryAction | bound | ext | the agents (an assistant may hold operator) | T4.2; Doc-T roles |
| 2 | disturbance input | BoundaryAction | bound | ext | outside change to requirements ($K^{\mathrm{ext}}$) and dispositions; Doc-T silent on what generates it | T4.2; §1.3 |
| 3 | intake | Policy | concrete | class | $A$ (at least `record`, `attest`; see G-b4), $P_a$; Office's held $C$ via Held | T4.2; Doc-T |
| 4 | identify | Policy | bound | inst | Office's toy authority | Doc-T |
| 5 | role assignment | Policy | concrete | class | $\mu$: claims to {operator, reviewer, engineer} ($\mu$ itself not given) | Doc-T; T4.2; §2.5 |
| 6 | observe | Policy | bound | inst | Office's adapters over the in-memory record; reads what $K_\varphi$ (requirements, evidence), $\beta_1,\beta_2$ and Log name; emits `changed outside` reports | Doc-T; T4.2; §2.4 item 1 |
| 7 | role check | Policy | concrete | class | C-K1's $\Gamma$, keyed by stage | Doc-T; T4.2; §2.5 |
| 8 | state check | Policy | concrete | class | $\mathrm{Aff}_P$, $\mathcal C$ (all-evidenced, none-outdated, changed-since-evidence), guard, C-K2's $K_\varphi$, Sc, Wr | Doc-T; T4.2 |
| 9 | loss inputs | Policy | concrete | class | $\beta_1,\beta_2$ into $K$ (C-K3); for $\tilde x$, $\tau_a$ and the write values `record`/`attest` declare | Doc-T; T4.2; §2.3 |
| 10 | oracle calls | Policy | bound | inst | Office's two oracles $\ell_1,\ell_2$ | Doc-T; T4.2 |
| 11 | loss evaluation | Policy | concrete | class | $\mathrm{cond}_1,\mathrm{cond}_2$, $\varepsilon$ (values not given) | T4.2; §2.3 |
| 12 | rule check | Policy | concrete | class | rule(`record`) = rule(`attest`) = inform only; no $\nu$ needed | Doc-T; T4.2; §2.3 |
| 13 | decide | Policy | abstract | base | | T4.2 |
| 14 | land | Mechanism | bound | inst | Office's systems over the in-memory record, base stale test | Doc-T; T4.2 |
| 15 | advance | Mechanism | concrete | class | $\tau_a$; writes $y^{+}$ for $a_y$ | T4.2; §4.6 |
| 16 | raise events | ControlAction | concrete | class | $E_P \ni$ an attestation kind; $E_D \ni$ `changed outside`, from W-53 | Doc-T; T4.2; §2.4 |
| 17 | verbose persistence | ControlAction | bound | drop | $\chi=\bot$ ("verbose mode off") | Doc-T; T4.2 |
| 18 | logging rules | ControlAction | concrete | class | $N_B$ (refusal kinds), $N_P$ (attestation), $N_D$ (`changed outside`), Log | Doc-T; T4.2 |
| 19 | logging pipeline | ControlAction | bound | inst | Office's stores $\mathcal S$; base Env, $H$ | Doc-T; T4.2; §2.4 item 4 |
| 20 | reply | ControlAction | abstract | base | | T4.2 |

Tally: 19 blocks in the step; class 10 of 10 concrete; inst 6 (identify, observe, oracle calls,
land, logging pipeline, plus the $\chi=\bot$ setting); ext 2; drop 1; no null/fold. Nothing folds:
every part is present.

### 2.2 Wire table

See section 3. Summary: every in-step wire of T4.3w except W-20 (C-K4 condition read null), W-25
(C-K4 σ binding null) and W-42 (verbose persistence dropped): **44 in-step wires**, plus W-47 to W-52.
Coupled wires present: W-17 (C-K1), W-19 (C-K2, inferred, G-b1), W-26 (C-K3), W-29 (C-K4 rule), W-44
(C-K5), W-45 (C-K6). W-53 carries the `changed outside` reports (Doc-T names it).

### 2.3 Types used

All 24 step types of T4.3t are used, with the tiers there; only Measured is "port only"
(`observe.last` exists, W-20 absent). Credential is bound; RawLosses (form from $\mathrm{cond}_1,
\mathrm{cond}_2$) and Payloads (form from Log) are concrete; the rest abstract. Entries comes from the
logging pipeline only. Listing (n/a) is not in the step.

Class-declared sets:

| Object | Tier | Trace's value | Source |
|---|---|---|---|
| $K$ | concrete | per case: requirements, evidence, attestation (granularity: one variable each, or one per requirement, not derivable, G-a1) | Doc-T; §1.1 |
| $X_\text{req}$ | concrete | sets of requirements, each with a floor and a revision | Doc-T |
| $X_\text{evid}$ | concrete | sets of records, each with a measured value and the revision it covers (no link to its requirement given, G-b6) | Doc-T |
| $X_\text{att}$ | concrete | not given | Doc-T |
| $K^{\mathrm{ext}}$ | concrete | {requirements} | Doc-T "(K_ext)"; §1.3 table |
| $\Upsilon_D$ | concrete | not stated (G-b2) | §1.3 |
| DW; Wr | concrete | inferred: `record` writes evidence, `attest` writes attestation; scopes and refused-confirm outcomes not given | Doc-T implies; §1.3, §2.2 tables |
| $E_D$; $E_P$ | concrete | $\ni$ `changed outside`; $\ni$ an attestation kind (name not given) | Doc-T; §2.4 table |
| $S$; $S_0$ | concrete | {analyse, review, attest, closed}; {analyse} | Doc-T |
| $Q$, $\Theta$, $P_a$, $\mathrm{Aff}_P$, $\tau_a$ | concrete | not given (G-b3, G-b4) | §1.4 table |
| $\mathcal C$; guard | concrete | guard(`attest`) = [(MUST, every requirement evidenced), (MUST NOT, some evidence outdated)]; a re-entry condition (changed since evidence) | Doc-T |
| $K_\varphi$ | concrete | {requirements, evidence} for all three conditions | Doc-T implies |
| $R$; $\mu$ | concrete | {operator, reviewer, engineer}; $\mu$ not given | Doc-T; §2.5 table |
| $\Gamma$ | concrete | includes (engineer, `attest`, s) for some stage s; no attest grant to operator; rest not given (G-b5) | Doc-T |
| $m$; $\mathrm{In}_i$; $\mathrm{cond}_i$; $\varepsilon$; version | concrete | 2; rest not given | Doc-T; §2.3 table |
| $\beta_1$, $\beta_2$ | concrete | into $K$ only (requirements, evidence) | Doc-T "domain alone"; §2.2 table |
| rule; $\mathcal R$ | concrete; abstract | {`record` ↦ inform only, `attest` ↦ inform only} | Doc-T; §2.3 |
| $N_B$, $N_P$, $N_D$ | concrete | refusal kinds; attestation; `changed outside` | Doc-T |
| Log | concrete | attestation events read σ (W-44); `changed outside` events read $\hat\xi$ (W-45); fields not given | Doc-T; §2.4 item 3 |
| $\mathcal S$ | concrete, bound by instance | "the stores": number and partition not given | Doc-T; §2.4 table |
| $a_y$ | abstract | present ($m>0$) | §1.4; FR-30 |
| $\ell_1,\ell_2$, $\kappa$, $C$, $\sigma$, $y$, $n$, tok, $\chi=\bot$ | bound | Office | Doc-T; tables of §1, §2 |

### 2.4 Couplings

| Coupling | Trace | Content | Reason from Doc-T |
|---|---|---|---|
| C-K1 | declared | $\Gamma$ by stage | "grants by stage (C-K1): only the engineer attests" |
| C-K2 | declared (inferred) | $K_\varphi$ = {requirements, evidence}; Sc; Wr for `record`, `attest` | not named in Doc-T; required for the attest guards to read the domain and for `record`/`attest` to write (§4.8 last sentences; T2.2) |
| C-K3 | declared | $\beta_1,\beta_2$ into $K$ | "two losses read from the domain alone (C-K3)" |
| C-K4 | rule only | rule; $\beta$ to σ null; condition reads null | "C-K4's rule only ... since the process never gates on a loss" |
| C-K5 | declared | $N_P$ = {attestation}; Log reads σ | "attestations (N_P, reading σ, C-K5)" |
| C-K6 | declared | $N_D$ = {`changed outside`}; Log reads $\hat\xi$ | "a re-run record (N_D, reading the observation, C-K6)" |

Matrix: all six possible entries are one (§3, matrix paragraph).

---

## 3. The full wire table, per class

Source, target, type and "Present" from T4.3w and T4.4. Columns: **R** = `Review` unfolded step;
**R-red** = reduced step (§4.8); **R0** = `Review(coupled=False)`, reduced; **T** = `Trace`.
Marks: ✓ present; f = present unfolded, removed by folding; χ = present iff $\chi=\top$; – absent.

| Id | Source → target | Type | Coupling | R | R-red | R0 | T |
|---|---|---|---|---|---|---|---|
| W-1 | request.credential → identify.credential | Credential | – | ✓ | ✓ | ✓ | ✓ |
| W-2 | request.draft → intake.draft | Draft | – | ✓ | ✓ | ✓ | ✓ |
| W-3 | intake.verdict → identify.after | Verdict | – | ✓ | ✓ | ✓ | ✓ |
| W-4 | intake.verdict → decide.intake | Verdict | – | ✓ | ✓ | ✓ | ✓ |
| W-5 | intake.proposal → observe.proposal | Proposal | – | ✓ | ✓ | ✓ | ✓ |
| W-6 | intake.proposal → role check.proposal | Proposal | – | ✓ | f | f | ✓ |
| W-7 | intake.proposal → state check.proposal | Proposal | – | ✓ | ✓ | ✓ | ✓ |
| W-8 | intake.proposal → loss inputs.proposal | Proposal | – | ✓ | f | f | ✓ |
| W-9 | intake.proposal → rule check.proposal | Proposal | – | ✓ | f | f | ✓ |
| W-10 | intake.proposal → decide.proposal | Proposal | – | ✓ | ✓ | ✓ | ✓ |
| W-11 | identify.actor → role assignment.actor | Actor | – | ✓ | f | f | ✓ |
| W-12 | identify.actor → raise events.actor | Actor | – | ✓ | ✓ | ✓ | ✓ |
| W-13 | identify.verdict → observe.after | Verdict | – | ✓ | ✓ | ✓ | ✓ |
| W-14 | identify.verdict → decide.identity | Verdict | – | ✓ | ✓ | ✓ | ✓ |
| W-15 | role assignment.roles → role check.roles | RoleSet | – | ✓ | f | f | ✓ |
| W-16 | role assignment.roles → raise events.roles | RoleSet | – | ✓ | f | f | ✓ |
| W-17 | observe.positions → role check.positions | Positions | C-K1 | – | – | – | ✓ |
| W-18 | observe.positions → state check.positions | Positions | – | ✓ | ✓ | ✓ | ✓ |
| W-19 | observe.observation → state check.observation | Observation | C-K2 | ✓ | ✓ | – | ✓ |
| W-20 | observe.last → state check.last | Measured | C-K4 cond. on y | – | – | – | – |
| W-21 | observe.afforded → state check.afforded | Affordance | – | ✓ | ✓ | ✓ | ✓ |
| W-22 | role check.verdict → decide.role | Verdict | – | ✓ | f | f | ✓ |
| W-23 | state check.verdict → decide.state | Verdict | – | ✓ | ✓ | ✓ | ✓ |
| W-24 | state check.verdict → loss inputs.after | Verdict | – | ✓ | f | f | ✓ |
| W-25 | observe.positions → loss inputs.positions | Positions | C-K4 β to σ | – | – | – | – |
| W-26 | observe.observation → loss inputs.observation | Observation | C-K3 | – | – | – | ✓ |
| W-27 | loss inputs.queries → oracle calls.queries | OracleInputs | – | ✓ | f | f | ✓ |
| W-28 | oracle calls.raw → loss evaluation.raw | RawLosses | – | ✓ | f | f | ✓ |
| W-29 | loss evaluation.estimate → rule check.estimate | Estimate | C-K4 rule | – | – | – | ✓ |
| W-30 | loss evaluation.losses → decide.losses | Losses | – | ✓ | f | f | ✓ |
| W-31 | loss evaluation.estimate → raise events.estimate | Estimate | – | ✓ | f | f | ✓ |
| W-32 | rule check.verdict → decide.rule | Verdict | – | ✓ | f | f | ✓ |
| W-33 | decide.decision → land.decision | Decision | – | ✓ | ✓ | ✓ | ✓ |
| W-34 | decide.decision → advance.decision | Decision | – | ✓ | ✓ | ✓ | ✓ |
| W-35 | decide.decision → raise events.decision | Decision | – | ✓ | ✓ | ✓ | ✓ |
| W-36 | decide.decision → reply.decision | Decision | – | ✓ | ✓ | ✓ | ✓ |
| W-37 | disturbance input.disturbance → land.disturbance | Disturbance | – | ✓ | ✓ | ✓ | ✓ |
| W-38 | land.answer → advance.answer | Answer | – | ✓ | ✓ | ✓ | ✓ |
| W-39 | land.answer → raise events.answer | Answer | – | ✓ | ✓ | ✓ | ✓ |
| W-40 | land.answer → reply.answer | Answer | – | ✓ | ✓ | ✓ | ✓ |
| W-41 | advance.held → raise events.held_after | Held | – | ✓ | ✓ | ✓ | ✓ |
| W-42 | raise events.events → verbose persistence.events | Events | with target | χ | χ | χ | – |
| W-43 | raise events.events → logging rules.events | Events | with target | – | – | – | ✓ |
| W-44 | observe.positions → logging rules.positions | Positions | C-K5 | – | – | – | ✓ |
| W-45 | observe.observation → logging rules.observation | Observation | C-K6 | – | – | – | ✓ |
| W-46 | logging rules.payloads → logging pipeline.payloads | Payloads | with target | – | – | – | ✓ |
| W-53 | observe.reports → raise events.reports | Reports | – (§3) | ✓ | ✓ | ✓ | ✓ |
| W-47 | land.world → observe.world (next step) | World | cross-step | ✓ | ✓ | ✓ | ✓ |
| W-48 | land.world → land.world | World | cross-step | ✓ | ✓ | ✓ | ✓ |
| W-49 | advance.held → intake.held | Held | cross-step | ✓ | ✓ | ✓ | ✓ |
| W-50 | advance.held → observe.held | Held | cross-step | ✓ | ✓ | ✓ | ✓ |
| W-51 | advance.held → land.held | Held | cross-step | ✓ | ✓ | ✓ | ✓ |
| W-52 | advance.held → advance.held | Held | cross-step | ✓ | ✓ | ✓ | ✓ |
| | **in-step count** | | | 38 (χ on) | 25 (χ on) | 24 (χ on) | 44 |

---

## 4. Guesses, ambiguities and silences

Grouped by where the gap lies. "Not derivable" means the inputs do not fix it and I did not invent a
value above.

### 4.1 In the functional architecture itself (affect both examples)

- **G-f1. Conditions have no case argument.** $\varphi : \hat X \to \mathbb B_?$ (§1.4 table; formula
  of §1.5). Both examples' conditions are per case ("the observed text"; "every requirement has
  evidence"), and $\hat x$ holds every case's σ. Which case a condition reads must come from the
  proposal (W-7 reaches the state check), but the mathematics does not pass $c$ or $p$ to $\varphi$.
  I assumed the logical signature is $\varphi(\hat x, u)$ or that $\hat\xi$ is formed for the
  proposal's case only. Not derivable which.
- **G-f2. Per-case variables against a concrete $K$.** Both docstrings declare variables "per case",
  but $K$ is concrete (§1.1) and $C$ bound (§1.4). Whether $K$ is a schema instantiated per held case,
  or $X_k$ maps case ids to values, is not stated. This decides the shape of Observation, World and
  the tokens.
- **G-f3. Unfolded or reduced step?** §4.8 gives both, and FR-12 allows null filling with folding.
  Whether the logical architecture keeps null-filled blocks as modules (with constant outputs), or
  removes them, is not decided. In the reduced step, decide's `role`, `rule`, `losses` ports and raise
  events' `roles`, `estimate` ports have no wire; FR-48 and the sentence after T4.3w excuse unfed
  ports only "where a coupling is null", and folding is not a null coupling. The 13 folded-away wires
  are my derivation; §4.8 lists only the surviving ones.
- **G-f4. Unconsumed output ports.** `observe.last` (Measured) has no consumer in either example
  (W-20 is its only wire). Wiring rule 1 does not say whether an unconnected output port is allowed;
  observe still "reads idx(y) exactly" (§4.1 stage 3) with nowhere to send it.
- **G-f5. Who binds request and disturbance input.** Both are bound blocks (T4.2) but neither
  docstring says what the instance supplies for them. In a test run something must generate outside
  change and dispositions; for `Trace` this is what drives `changed outside`.
- **G-f6. How process events are raised.** Raise events is filled by $E_P$ and $E_D$ (T4.2). $E_D$'s
  events come from reports (§2.4 item 1), but no rule says when an $E_P$ event is raised (on which
  action's landing, with what payload). For `Trace`'s attestation event (C-K5) this is load-bearing;
  I assumed "on a landing of `attest`". Not derivable.
- **G-f7. The held state's holder.** Advance is concrete and Held crosses steps (W-49 to W-52), "the
  held loop is the instance's" (§4.4), but neither docstring names what in `Desk`/`Office` holds
  $(\sigma, y, n)$ or how a case id enters $C$ (§1.4, "the instance's").
- **G-f8. Refusal order inconsistent.** §4.7: intake, identify, role check, state check, rule check,
  losses. FR-52b: "identify, role check, state check (first stage, then estimate)". The decide module
  needs one order.
- **G-f9. Tier inconsistencies between spec and glossary.** $c$: bound (§1.4 table) vs abstract
  (G: subsystem). $n$: a run-time value, so bound by §"How to read it", but abstract in G: step index.
  I used the spec.
- **G-f10. Partial dynamics declaration.** §1.3 defines the undeclared case only for both $K^{\mathrm{ext}}$
  and $\Upsilon_D$ together; one declared and the other not (as in `Trace`) is unstated. I took
  $\Upsilon_D = X_D \times X_D$.
- **G-f11. Data standards.** The type table gives what each type carries, not its fields or encoding
  (for example Draft's "parameter values, as sent", Verdict's reads, Reports' change). CON-28 asks the
  logical level to fix these; the functional level is silent by design, but every module boundary
  below depends on them.

### 4.2 Example A, `Review`

- **G-a1.** Value sets $X_\texttt{text}$, $X_\texttt{note}$: not given.
- **G-a2.** $S_0$, start action, $\mathrm{Aff}_P$, $\tau_a$: not given. With two actions and three
  stages, and DEP-19 (a held case starts at ∅ and a start action moves it into an entry stage), one of
  `write`/`decide` must be a start action. The obvious guess (write: ∅/drafting → review; decide:
  review → accepted, perhaps → drafting) is mine.
- **G-a3.** Which action writes which variable (Wr, DW), and what reads or writes `note`: not given.
  "Each action's writes lie within its stage's scope" suggests both actions write.
- **G-a4.** Condition names, which actions they guard, and with which strength: not given. Hence
  whether the positions-only variant still carries a condition on `text` (which would then always give
  cannot be determined and refuse under MUST, §4.8) is not derivable.
- **G-a5.** $Q(s)$, $\Theta$, $P_a$: not given; I could not say whether stages have AICC steps.
- **G-a6.** Pl, cov, $K^{\mathrm{der}}$: not mentioned; I took them empty.
- **G-a7.** $E_D$, $E_P$: required by T2.1 but not given. Whether `Desk`'s adapters ever report
  outside change (W-53 is always present) is not stated.
- **G-a8.** The value of $\chi$ and the binding of $\mathcal S_\chi$: "the verbose switch" only. On by
  default (§2.4 item 2), so W-42 and verbose persistence are probably present; not stated.
- **G-a9.** $\mathrm{Aff}_S$ from `Desk`'s record: not stated (presumably always ⊤).

### 4.3 Example B, `Trace`

- **G-b1.** C-K2 is not named in Doc-T. I inferred it from the attest guards (which read requirements
  and evidence) and from `record`/`attest` writing. Without it, those MUSTs give cannot be determined
  and nothing writes (§4.8), which contradicts the description.
- **G-b2.** $\Upsilon_D$: not stated (see G-f10).
- **G-b3.** The action set is not stated. Named: `record`, `attest` (rules), and verbs "proposes and
  operates" for the operator, which may or may not be action names. Missing actions are needed for
  analyse → review, review → attest, attest → closed and for the re-entry to analyse. Positions move
  only at a landing (§1.4), so the re-entry must be an action, not an automatic transition. Its name,
  the stages it is afforded at and its guard strength are not derivable.
- **G-b4.** Stage of each action: whether `attest` is afforded at stage attest (and moves to closed)
  or at review (and moves to attest). This also sets Sc for each stage.
- **G-b5.** $\Gamma$ beyond "only the engineer attests" and "the operator holds no attestation
  grant": the reviewer's grants, the operator's grants, and **who holds the grant for $a_y$** are not
  given. §4.6 requires a grant at ∅ or ∗; with none, no one can measure. $\mu$ (claims to roles) is not
  given.
- **G-b6.** The evidence record carries "its measured value and the revision it covers" but no
  reference to the requirement it evidences. The guard "every requirement has evidence" and the loss
  "margin shortfall" (value against floor) both need that link. Not derivable; I assumed one exists.
- **G-b7.** The loss formulas, $\mathrm{In}_i$, $\mathrm{cond}_i$, $\varepsilon$, the metric version:
  not given. Whether a loss is one system-wide component or one per case is unstated (§2.3 allows
  both).
- **G-b8.** Set-valued writes: `record` adds an evidence record, but $\tilde x$ uses "the values $u$
  declares for Wr" (§2.3). Whether $p$ carries the whole new set or a delta is not derivable; it
  decides what the inform-only estimate of `record` is.
- **G-b9.** The `changed outside` report concerns a requirements record of some case, perhaps not
  the proposal's. Log for that event reads $\hat\xi$ on W-45, which is the current proposal's
  observation (§2.4 item 3; T4.2 observe row). Whether it contains the changed record, so that the
  "re-run record" can be formed, depends on G-f1/G-f2. Observe must also read Log's variables for
  every step, not only the checked case's.
- **G-b10.** "Refusals" in $N_B$: which base kinds (one refusal kind, or each refusal type of §4.7)
  is not given. The stores: how many, and which kinds go to which (Payloads carry "its stores", gap
  G-12, §7.3), are not given.
- **G-b11.** The partition of the measurement's event, which belongs to no case, is left to the
  logical level (DEP-20, §7.3). It matters only if $N_B$ names the measurement kind, which Doc-T
  does not say.
