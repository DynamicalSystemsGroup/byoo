# WP14c review: the functional architecture candidate

| | |
|---|---|
| **Scope of work** | `work-packages/WP14c-scope-of-work.md` (G, D and R ids are the scope's) |
| **Scope approval verified** | The chief engineer's verbal approval, "Approve the scope", recorded in `WP14c-decisions.md` at 26 Dec 2026, 10:48 (commit 48e853f8) |
| **Work reviewed** | `dev`, 48e853f8 to the head R-15 names: `notes/mission-2/functional/`, `spec/functional/`, `tests/functional/`, the `spec` dependency group. Since 5e18a692 the range adds E4l (`tests/functional/test_derivation_trials.py`), the surrogate-dynamics wording (spec 1.3, 1.5), E4m (`spec/functional/examples/sensing.py` and its tests), the spec 2.3 fix (where the estimate is shown), the clean-up round's spec-side fixes (862f3aab), the corpus audit's wording, the evening's math corrections (Propositions 1 and 3, 6.4, 6.7), the records, and one housekeeping edit (below, "Non-goals and scope") |
| **Supervisor (accepts)** | mzargham (the chief engineer) |
| **Acceptance record** | His verbal acceptance, quoted with its time in `WP14c-decisions.md`. It closes the functional part of M5 |

Checks run for this report on the tree committed as the head R-15 names (26 Dec, 20:04): `uv run --frozen pytest -q tests/functional`, 353 passed (with `tests/close`, `tests/use_path`, `tests/guide` and `tests/records`, 1,204 passed and 3 skipped at 4c3ea5f5); `uv run --frozen python spec/functional/requirements.py --check`, exit 0; `uv run --frozen python spec/functional/glossary.py --check`, exit 0; `PYTHONPATH=spec uv run --frozen python -m functional.figures --check`, exit 0; `uv run --frozen ruff check .`, all checks passed; `uv run --frozen ruff format --check .`, 1071 files already formatted. The full check and CI are R-15's. Earlier runs of the battery: 321 passed on 5e18a692 (14:57), 345 at 17:24 after E4l, 353 at 18:03 after E4m. Paths below are under `notes/mission-2/functional/` unless they say otherwise.

## Deliverables

| ID | Verdict | Evidence |
|---|---|---|
| D-1 | met | `conceptual.md`: CON-1 to CON-34, each with an id; CON-31 carries the 12:09 direction; CON-32 (17:54), CON-33 (18:37, 18:40, with the mission text) and CON-34 (18:44) rest on his conversation (item 16) |
| D-2 | met | `spec.md`: sections 1 to 6 (the mathematics, the step, the influence diagram, the game reading), 7.1 (21 departures), 7.2 (correspondence to `math-spec.md`, which stays unchanged as WP14b's record), 7.3 (left to the logical level) |
| D-3 | met | `glossary.yaml` and the generated `glossary.md`; `glossary.py --check` exit 0; `test_functional_glossary.py` |
| D-4 | met | `requirements.yaml` (64 FRs, 11 retired) and the generated `requirements.md`; `requirements.py --check` exit 0 |
| D-5 | met | `spec/functional/`: `model.py` (blocks, ports, wires, tiers), `byoo.py` (the step), `base.py`, `evaluate.py`, `influence.py`, `gds_bridge.py`; examples `minimal.py`, `letters.py`, `eligibility.py`, `traceability.py`, `sensing.py` (`Watch`, the sensor anomaly) and the game instance `game.py` |
| D-6 | met | `tests/functional/`, 17 modules, 353 functional tests passed at 18:03 and at 862f3aab (356 with the repository's test-name check); the `spec` group is a default group in `pyproject.toml`, so `scripts/check.sh` and CI run the battery |
| D-7 | met | `figures/step.mmd`, `minimal-step.mmd`, `influence.mmd`, `influence-to-step.md`; `figures --check` exit 0; `test_functional_figures.py` |
| D-8 | met | `README.md`: the case table, the definition-of-done map, the worked examples (D-8 review, 14:10; re-checked by the full review). The case table runs to 18:44 |
| D-9 | met | `trades/T1-encoding-form.md` (D-5's form), `trades/T2-measured-losses.md` (where $y$ lives) |
| D-10 | met | This file |

## Requirements

| ID | Verdict | Evidence |
|---|---|---|
| R-1 | met | Full review, math half (14:33): 6 major seams and 7 minors, all fixed; re-check at 34edda59 (14:38): yes on all four claims after the last fixes (cee76e28) |
| R-2 | met | `test_functional_glossary.py`: `test_every_symbol_in_the_spec_is_bound_by_the_glossary`, `test_no_symbol_is_bound_to_two_terms`, `test_ids_and_terms_are_unique`, `test_every_aka_names_a_declared_source`, `test_every_block_and_type_name_of_the_executable_specification_is_bound_by_the_glossary` (E4k, 14:53) |
| R-3 | met | `trades/T1-encoding-form.md`: typed Python is the one source, authored in byoo; the GDSSpec is generated from it (11:07) |
| R-4 | met | `test_model.py::test_a_wire_whose_types_differ_is_refused_when_built`; `test_byoo_step.py::test_the_wires_are_the_spec_s_tables_and_every_wire_s_types_match` |
| R-5 | met | `test_model.py::test_a_class_fills_every_concrete_slot_and_an_instance_binds_every_bound_one`, `test_a_fill_of_the_wrong_tier_is_refused`; each example's fill and wrong-tier tests |
| R-6 | met | `test_model.py::test_a_cycle_inside_a_step_is_refused`, `test_only_a_declared_cross_step_wire_may_close_the_loop`; `test_influence_map.py::test_proposition_4e_the_diagram_and_the_closed_loop_dag_are_acyclic` |
| R-7 | met | `test_gds_bridge.py`; `test_byoo_step.py::test_the_step_translates_and_passes_gds_core_verification` and `test_the_letters_eligibility_and_game_classes_steps_pass_gds_core_verification` (E4k): no errors, the one expected warning SC-007 (no state variables declared). No SysML v2 form exists (T1), so its clause is empty |
| R-8 | met | `test_functional_requirements.py::test_every_requirement_traces_to_a_con_and_is_realised_by_a_block_or_wire`, `test_every_con_is_traced_or_listed_untraced_with_a_reason`, `test_every_block_and_wire_is_realised_beyond_the_group_requirements`. CON-26 (the method) and CON-29 (the physical level) are untraced by the ACE's call of 12:28; CON-34 is untraced because it is realised at the logical level |
| R-9 | met | `test_functional_figures.py::test_the_figures_regenerate_with_no_difference`; `test_influence_map.py` (Proposition 4 a to e, planted-fault probes) |
| R-10 | met | `spec.md` 6.1 to 6.7; `test_game_instance.py` (13 tests: the 6.5 data, expected reduction, residual, Marden's condition, Proposition 6, a bad game's rest point) |
| R-11 | met | Null roles, metrics and logging: `test_example_minimal.py`; stage-named grant: `test_example_letters.py::test_the_signer_may_sign_only_at_the_signing_stage`; empty role policy: `test_example_eligibility.py::test_under_the_empty_role_policy_every_verified_actor_holds_none_and_the_unverified_none`; loss on a position: `test_example_letters.py::test_a_loss_reading_positions_changes_as_the_case_moves`; measurement: `test_the_measurement_lands_writes_y_and_its_event_carries_y_plus`; logged estimate: `test_the_inform_only_estimate_is_logged_as_justification_and_never_written` |
| R-12 | met | `spec.md` 7.1 (DEP-1 to DEP-21); S4 re-check (14:00): no unlisted departure. The amendments are below |
| R-13 | met | Section "Derivation trials" below; `tests/functional/test_derivation_trials.py` checks the trials' tables against the code |
| R-14 | met | D-8 review (14:10), every pointer re-verified; the full review's scope checklist re-run at e54e2544 (14:51); the whole-package clean-up review (18:34) and its re-check at 70854706, converged |
| R-15 | met: `scripts/check.sh --full` and Linux CI green on 229400ba | A first run, on a95a807b (row 17:52): `scripts/check.sh --full` gave 28198 passed, 5 skipped, 2 failed, both the D7 disposable-environment smoke tests in `tests/surface/test_deploy.py`. The ACE's diagnosis: the run was in a scratch worktree under `/private/tmp`, which Docker Desktop does not share, so the container found its mounted operator folder empty; from the main checkout, with identical code, `test_deploy.py` passes 136 of 136. The run on 229400ba, from the main checkout: 28232 passed, 5 skipped in 1:39:36, exit 0. CI run 52035535614 on 229400ba: completed, success, 1h13m59s |

## Definition of good enough

| Item | Verdict | Evidence |
|---|---|---|
| D-1 to D-10 exist | met | Above |
| R-1 to R-15 hold on a fresh reviewer's report and the battery | met, R-15 included (229400ba) | Above; the full review's two halves (14:33 to 14:53) |
| Every finding fixed, or ruled out of scope with a reason | met | Section "Reviews and rework"; nothing ruled out of scope |
| The ACE recommends acceptance in D-10 | met; R-15 holds (229400ba) | Section "Recommendation" |

## Non-goals and scope

- **Logical and physical architecture**: untouched. `git diff --name-only 48e853f8..HEAD` names no file under `src/`; what is left is listed in `spec.md` 7.3.
- **Dependencies of the shipped package**: none added. `[project].dependencies` is unchanged; `gds-framework`, `gds-viz` and PyYAML are in the `spec` group only (11:07).
- **Guarantees and new results**: none. `spec.md` 6.5 says the form guarantees nothing without an instance's policies and dynamics; 6.7's conditions are diagnostics, not guarantees.
- **Mission, WP13's records and contracts**: unchanged (no diff to `MISSION-2.md` or `notes/mission-2/architecture/`); departures listed in 7.1.
- **The private repository named in the non-goals**: not opened; nothing in the package refers to it.
- **Out-of-scope changes**: none by this package. The diff 48e853f8..862f3aab touched only `notes/mission-2/functional/`, `spec/functional/`, `tests/functional/`, `pyproject.toml` and `uv.lock` (the `spec` group, a scope default), the work-package records, and one housekeeping edit that is not WP14c's: `docs/recommended-future-work.md` (b8367382, 15:33), whose rows now point at the `archive/*` tags that replaced the superseded branches, as he approved (`MISSION-2-decisions.md`, 15:33).
- **Since 862f3aab**, the corpus audit's records fixes also touched `docs/` (superseded banners, with `docs/reference/generate.py` and `tests/use_path/test_use_path.py`, which render two of those pages), `notes/mission-2/architecture/`, `notes/architecture-practice.md`, `notes/directions/undertext-capture.md` and `work-packages/future-work.md`. They are Mission 2's records, not WP14c's deliverables, and change no behaviour.

## Derivation trials

R-13 asks that a fresh agent, given D-1 to D-4 and the examples' plain-language descriptions alone, derive a logical block list and wire table for two worked examples, inventing no block, wire, type or tier. Four trials ran in fresh agents, two per round, each given `conceptual.md`, `spec.md`, `glossary.md`, `requirements.md` and two example modules' docstrings, and nothing else.

The four trials' own records are kept in `work-packages/WP14c-trials/` (`trial-A.md` to `trial-D.md`), as each agent wrote them.

| Trial | Round | Examples | Derived |
|---|---|---|---|
| A | 1 | Letters (`Office`); Eligibility (`Board`) | each class's declarations mapped to spec symbols; coupling status; the 20 blocks with GDS role, tier and fill; the wire table with presence, type and dependency; types used |
| B | 1 | Minimal (`Review`, `Desk`), with its positions-only variant; Traceability (`Trace`, `Office`) | the same, plus the unfolded, reduced and positions-only steps and the folded wires |
| C | 2 | Letters; Eligibility | the same, with full $\Gamma$, $\tau$, scopes and write-scope checks from the improved docstrings |
| D | 2 | Minimal; Traceability | the same, with folded constants and the class-level concrete types |

**What they recovered, as checked against the code.** `tests/functional/test_derivation_trials.py` builds each class's step with the code (each instance's binding, then `Binding.reduce()`) and compares it with every wire row and block table of the four trial records in `work-packages/WP14c-trials/`. Round 2 (C, D) matches exactly: every block's role, tier and status, every wire's presence per class, and each row's endpoints, type and coupling mark. Round 1 (A, B) matches the same way, with the one caveat below; the test encodes it explicitly rather than loosening the check. Differences of convention (D counts the cross-step wires in its totals; B and D mark the wires out of folded blocks differently) are asserted as such. The comparison was added after the chief engineer asked, at the gate, whether the recovery had been checked or inferred: until then only the counts had been compared. Round 1 needed inference in two places. Trial A could not tell whether Eligibility's empty role policy declares C-K1, and so whether W-17 is present; the two readings give the same $U_R$, and call (6) of 14:11 settled it. And C-K2, which the round-1 docstrings did not name, was inferred for Letters (trial A, L3) and Traceability (trial B, G-b1) from the guards that read the domain and the actions that write. Round 2 derived every block, tier, coupling status, wire presence and wire type with no guess ("Derivation trials, round 2", 14:21).

| Class | Blocks in the step | In-step wires | Cross-step | Trials |
|---|---|---|---|---|
| Letters (every part; $\chi$ on) | 20 | 47 | 6 | A, C |
| Eligibility (logging null; C-K4's binding null) | 18 (logging rules and pipeline dropped) | 42 (A: 41 or 42, open on W-17) | 6 | A, C |
| Minimal, unfolded ($\chi$ on) | 18 (six null-filled, two dropped) | 38 | 6 | B, D |
| Minimal, reduced | 12 | 25 | 6 | B, D; spec 4.8 |
| Minimal, positions-only variant | 12 | 24 | 6 | B, D |
| Traceability ($\chi$ off) | 19 (verbose persistence dropped) | 44 | 6 | B, D |

**What they named, and where each was settled.** The gaps are grouped below. Round 1's were settled by the calls of 14:11 ("Derivation trials, round 1"), merged at 14:16. Round 2's were settled by the calls of 14:21, as revised at 14:25 so that the code governs, and merged at 14:27 ("round 2"). What remained after that was settled at 14:53 ("Scope-checklist fixes merged").

| Gap (trials) | Settled |
|---|---|
| How process and domain events are raised; Letters' "draft written" unreachable (A, B) | 14:11 (1): $E_P$ from the landing, $E_D$ from landed writes and from reports; spec 2.4 |
| Per-kind declaration of what raises each $E_D$ kind; check events (C, D) | 14:21 (7); 14:25: no check event is raised, and the verdicts travel in the decision's payload; spec 2.4 |
| Conditions take no case argument (B) | 14:11 (2): the belief is formed for the proposal, $\varphi(\hat x, c)$; spec 1.4 |
| Per-case variables against a concrete $K$ (A, B) | 14:11 (3): records are $(c, k)$, $K$ the class's kinds, $C$ bound; spec 1.1 |
| Unfolded or reduced step; unfed inputs and unconsumed outputs (B) | 14:11 (4): the null-feed rule for folded constants; spec 4.2; FR-48 |
| C-K2's granularity and W-19 (A) | 14:11 (5): W-19 exactly when C-K2 is declared; spec 4.3 |
| C-K1 under the empty role policy (A) | 14:11 (6): declared, with stage-free grants to none; spec 2.5 |
| Reading tolerance at a gate; where $\varepsilon$ reaches the state check (A, C, D) | 14:11 (7), 14:21 (3): the C-K4 condition read carries the values and the within-tolerance flag; spec 2.3, 4.2 |
| Whether reading idx($y$) needs C-K4 (C) | 14:25, reverted to the code: only through the C-K4 condition read on W-20; DEP-6 and the glossary aligned |
| Guards and parameters (C, D) | 14:25, reverted to the code: a condition reads the belief before the step, never $p$; intake checks $P_a$, and $\mathrm{Aff}_S$ is read through observe; spec 1.4 |
| Tier order stated both ways (D) | 14:21 (2): stated once, as `model.Tier` checks it; spec 4.2, 4.3, 5.2; FR-47 |
| $\mathrm{Aff}_S$ listed as a class declaration (C, D) | 14:21 (1): bound, reported by observe; the docstrings say so (E4h) |
| Positions-only variant: guards kept or dropped (D) | 14:21 (6), 14:25: by default it drops them; if kept, they give cannot be determined; spec 4.8 |
| Spec, glossary and requirements disagreeing: refusal order, base kinds, "a coupling carries no data", tiers of $c$ and $n$ (A, B) | 14:11, consistency fixes; FR-52b follows spec 4.7 |
| Class content missing from the docstrings: actions, $\tau$, scopes, $\Gamma$, $\Theta$, DW, value sets, parameter types, undefined terms (all four) | 14:11 (E4g), 14:21 (8) and (10) (E4h) |
| Pl and cov unstated (C, D) | 14:53: empty by default; spec 1.4 table |
| Null filling of a bound block; whether a class narrows a port type (C, D) | 14:53: a concrete block's null filling is the class's and a bound block's is the instance's binding; a class narrows no port type; spec 4.2, 4.3 |
| How the class's declarations reach bound fills (C, D) | 7.3 row (interface to bound fills) |
| Data standards: fields of the abstract types; Log's payloads and stores; $\mathrm{In}_i$ and $\beta$ per loss (A, B, C, D) | 7.3 row (data standard of each wire; G-12) |
| The measurement's event partition, and a refused measurement's (A, B, C, D) | DEP-20; 7.3 row |
| World on W-47 and W-48: a value or a handle (D) | 7.3 row |
| Observe's read set per proposal and across cases (B, C, D) | 7.3 row |
| Source of the metric's version (C, D) | 7.3 row |
| Reduction of the class alone or with the instance's $\chi$ (D) | 7.3 row |
| Class declarations that fill no block: $X_k$, DW, $K^{\mathrm{der}}$ and in, $K^{\mathrm{ext}}$, $\Upsilon_D$ (C, item 10; D, G-9) | Spec 1.3, the paragraph on declarations that fill no block |

Several smaller points were already settled in the spec: a partial dynamics declaration, one of $K^{\mathrm{ext}}$ and $\Upsilon_D$ declared without the other (B, G-f10; A, E5), by each one's own default in the 1.3 table; where each loss is reported against its tolerance (D, G-21), in 2.3; the verbose store $\mathcal S_\chi$, bound by the instance with $\chi$ (C, 16; D, G-13), in 2.4; who supplies request and the disturbance input (B, G-f5), the agents and the world with the systems, in the 4.2 block table and 6.5; and who holds the held state (B, G-f7), the instance, in 1.2. Others needed no change, because the trials derived them or they are a class's own choice that runs under 12:09: Letters' system-wide send gate; Release's effect, which reads outside its writes; an outside change that is not reported but is still caught by the stale test; and the name clash between the stage "intake" and the intake block.

**Verdict: R-13 met.** In round 2 neither trial invented a block, wire, type or tier, and their tables match the code exactly (`test_derivation_trials.py`). Every under-determination they named is now either clarified in the spec or listed in 7.3 as the logical level's to settle.

## Reviews and rework

Each review was fresh. The findings are counted as major and minor. Unless a row says otherwise, every finding was fixed before the merge.

| Unit (time) | Rounds | Findings | Disposition |
|---|---|---|---|
| S1: spec 1 to 2, glossary (11:19) | 1 | 6 major, about 20 minor | Fixed by the writer. Calls: a guard reads only idx($y$), not loss values (later widened at 12:29); departures renamed DEP-n; null couplings made DEP-7 |
| E1: framework (11:23) | 1 | 2 major, 7 minor | Fixed, plus one defect the review found (two wires into one port) |
| S2: spec 3 to 4 (11:50) | 1 | 2 major, 10 minor | Fixed. Calls: the payloads of the measurement's event; DEP-12; null C-K1 with roles; an estimate logged under an inform-only rule |
| E2: the step as code (12:10) | 1 | 1 major (fillings must agree with null), 7 minor | Fixed; a bad-game test added under 12:09 |
| S3: spec 5 to 6 (12:17) | 1 | 3 major, 13 minor | Fixed; Marden's condition corrected against the source (12:19) |
| D-4: requirements (12:28) | 1 | 4 major, 8 minor | Fixed. Call (d) raised as one question to him, answered at 12:29 |
| E3: influence map (12:46) | 2 | Round 2 failed on one finding | Fixed forward as E3b. E3b passed (6 minor), and they were fixed (12:57, 12:59) |
| E4a-1, E4a-2: evaluator, minimal (12:52 to 12:56) | 2; 1 | Not yet, then one fix; 8 fixes | Fixed. Running the step exposed spec gaps; the eleven spec calls were applied in spec 1, 2 and 4 |
| E4e, E4b: base fills, Letters (13:15) | 1 each | 1 major, 5 minor; 1 major, 7 minor | Fixed with tests; 23 planted faults caught |
| E4d: game instance (13:16) | 2 | 2 major, 5 minor | Fixed; the focused re-check (13:22) passed |
| E4c-2: policy amendment (13:31) | 1 | 1 major, 4 minor | Fixed |
| S5: domain events from reports (13:42) | 1 | 1 major, 4 minor | Fixed |
| E4c-1: traceability (13:48) | 1 | 6 minor | Fixed; 43 of 43 planted faults caught |
| S4: departures, R-12 (13:54) | 2 | R-12 not met: 4 major, 4 minor | Fixed (DEP-18 to DEP-21; the provenance call corrected); the re-check (14:00) found R-12 met |
| E4f: shared run-time forms (13:55) | 1 | 1 major (a latent defect), 2 minor | Fixed before the merge |
| D-4b: requirements cite tests (14:05) | 1 | 1 major, 6 minor | Fixed; a defect in `base.py` fixed (a read carries its token, source and time) |
| D-8: the case (14:10) | 1 | R-14 not met: 2 major, 6 minor | Fixed; every pointer re-verified |
| Full review, math and code (14:33) | 2 | 6 major seams, 7 minor | Fixed (E4i). The re-check (14:38) found one stale sentence and three minors, all fixed (E4j, 14:41) |
| Full review, scope checklist (14:51) | 2 (at 77aa0659, then e54e2544) | D-1 to D-9 and R-1 to R-14 met; 4 minor; R-15 and D-10 owed | Minors fixed (E4k and spec fixes, 14:53); R-15 and D-10 here |
| D-10: this record (15:06) | 1 | 2 major (A-2 and A-5 omitted G2 and Intent, as did DEP-6 and DEP-10; the trials' question on class declarations that fill no block unsettled), 8 minor | Fixed (15:08): A-2, A-5, DEP-6 and DEP-10 name G2 and Intent; spec 1.3 says which declarations fill no block |
| E4l: the trials against the code (17:24) | 1 | At the gate he asked whether the recovery was checked or assumed: it had rested on counts only | A fresh agent compared every trial's wire rows and block tables with the code: round 2 exact, round 1 with trial A's W-17 caveat. E4l makes the comparison a battery test (7 tests, 24 cases, fault-checked) |
| Surrogate dynamics, spec 1.3 and 1.5 (17:53) | 2 | 1 major ($\Upsilon_D$ given a role in the beliefs it does not have), 5 minor; the re-check: 2 wording seams | Fixed (a9476717); the seams fixed (4e3a6164): $U_\alpha$ lies within $U^{\circ}$ only while the world keeps to the model, and the protocol never enlarges what the systems afford. FR-3 and FR-7, still in the old wording, were caught by the clean-up review (below) |
| E4m: the sensor-anomaly example (18:03) | 1 | No major; 3 minor; 10 of 12 planted faults caught | Fixed: 2 new tests, and the corroborate test runs from a reported jump; both surviving faults now caught |
| Spec 2.3, where the estimate is shown (18:27) | 2 | Found by the WP14d draft: 2.3 said "in the reply", which no wire supports; a fresh review of the first fix found the actor's listing (4.10) omitted | Fixed (2cf15d8b): shown in the listing and in the decision event (W-31); no departure |
| Whole-package clean-up review, at 10cdb3bd (18:34) | 1; re-check converged (70854706) | 5 major (FR-3 and FR-7 still read $\Upsilon_D$ and $U^{\circ}$ as the world's; the README case table stopped at 17:47; this record lacked the evening's reviews, readings and gaps), about 10 minor | Fixed forward as records-only units, with no model change: the spec side in 862f3aab (FR-3 and FR-7 in the surrogate wording; CON-32, traced by FR-33 with a sensing test; the case table to 18:28; glossary and figures fixes), and this record. A fresh re-check follows |
| Corpus audit, against a frame of his words (19:00) | 3: re-check, convergence check | R1 (the loop called "the analysis's"), R2 (the common operating picture fenced from decisions) and R4 (the model's dynamics as the world's law) in the spec, glossary, FR-3, FR-68 and docstrings; 1 major (WP14d) and 6 minor at re-check; 1 minor and 2 nits at convergence | All fixed as wording, with no block, wire, symbol or type changed; one test renamed (FR-31) |
| Game-theory review of section 6 (19:55) | 1; verified with the math re-check | No false claim; Propositions 6 and 7 hold, checked by a scratch probe (100 states; 320 runs). 2 major: the better-reply row lacked its no-neutral-move and information premises; the log-linear row lacked "no rule filters trials". 5 minor | Fixed by stating the premises and weakening the conclusions, with no new theory; a persistence remark added to 6.7 |
| Fresh math check of the spec against the code (20:00) | 1; re-check below | All counts re-derived. Propositions 2, 4, 5 and 7, 6 (b) and (c), the residual algebra and Marden's condition hold (72 seeded runs). 2 major: Proposition 1's bound failed with roles declared and C-K1 null (confirmed in code); Proposition 3 ignored declared outcomes. 7 minor typing and quantifier gaps; 2 nits | Fixed by premises and wording (Proposition 1's bound is Reach(none) when C-K1 is null); glossary aligned; no new block, wire or symbol |

One process slip was fixed forward: a commit took unreviewed files and was untracked in the next commit, with no amend (12:46). The rule kept is to stage named files only, in the checks' chain.

## Departures and mission amendments

The departures in `spec.md` 7.1, by id. The records each one names are revised at the logical level.

- **DEP-1**: the state also holds the positions $\sigma$ and the measured losses $y$.
- **DEP-2**: the domain declares its dynamics ($K^{\mathrm{ext}}$, $\Upsilon_D$); adapters report outside change on W-53.
- **DEP-3**: every part but the domain and the process may be null.
- **DEP-4**: C-K1 is optional; an empty or null role policy gives every verified actor the role none.
- **DEP-5**: a loss may read the positions.
- **DEP-6**: a condition reads every case's positions, and reads idx($y$) and $y$'s values under a declared C-K4 condition read.
- **DEP-7**: every coupling is optional, with a defined null.
- **DEP-8**: the measurement $a_y$ is an on-demand action writing $y$; the estimate writes nothing.
- **DEP-9**: the verbose mode can be turned off; the logging rules are independent of it; with both off, nothing is logged.
- **DEP-10**: a grant may name a stage, so the role check reads it; the two checks still commute.
- **DEP-11**: the stale test covers every position and the idx($y$) that a check read, against $w(\xi)$.
- **DEP-12**: reply runs beside the persisting blocks; the log outcome reaches the caller beside the result.
- **DEP-13**: the game's admissible set $U_\alpha$ includes the role factor.
- **DEP-14**: the checks are Policy blocks; the actors' proposals are the decision nodes.
- **DEP-15**: losses are computed in Policy blocks; advance is a Mechanism.
- **DEP-16**: the request is the BoundaryAction; the disturbances are outside change and dispositions.
- **DEP-17**: only an ill-formed class is refused; a bad game builds, verifies and runs.
- **DEP-18**: events name the verified actor whose action was processed; report-raised and unverified events name none.
- **DEP-19**: a start action names a held case and moves it from $\varnothing$ into its entry stage.
- **DEP-20**: the measurement's event belongs to no case; its partition is left to the logical level.
- **DEP-21**: under a declared outcome the position stays; a class affords an action for the move.

**Proposed amendments to `MISSION-2.md`.** The chief engineer approved them at 21:21 on 26 Dec 2026, by accepting WP14c, and they are applied in the commit that follows. Each row cites the ruling it records.

| # | Amends | Proposed change | Ruling |
|---|---|---|---|
| A-1 | Agent's defaults (`gds-core` "surveyed, never a dependency") | `gds-core` becomes a test-time dependency of the executable specification and its battery, never a runtime one. SysML v2 tools and `tradespace` may be used as tooling only | Δ-6 (10:18); 10:33; 10:34 |
| A-2 | Intent (the role policy); G2; R-4, R-16 | The role check reads the actor's roles and the case's stage (stage-named grants). The two checks stay independent and commute | OD1 (10:21); DEP-10 |
| A-3 | R-1, R-16 | The role–process coupling is optional; an empty role policy gives every verified actor the one role none | OD2 (10:23); DEP-4 |
| A-4 | R-1, R-9 | Only the domain and process are required; every other part and coupling may be null. Only an ill-formed class is refused | 10:43; 12:09; DEP-3, DEP-7, DEP-17 |
| A-5 | Intent; G2; R-4, G4 | Process admissibility may also read any case's positions and, under a declared C-K4 condition read, the measured loss values | OD3 (10:23); 12:29; DEP-6 |
| A-6 | R-7, G4 | The loss is measured by an on-demand action that writes $y$ to byoo's state, and the process may require it; the estimate is held apart and writes nothing | OD4 (10:26, 10:27); DEP-8 |
| A-7 | R-8, R-9 | Every landing is logged while the verbose mode is on or a rule names it. With both off, landings and deviations go unlogged, and the systems' writes are the record. The measurement's event belongs to no case | 09:52; OD6 (10:47, 10:48); DEP-9, DEP-20 |
| A-8 | R-1, R-6 | The domain declares what may change outside byoo, and adapters report it | 10:05 (Δ-18); DEP-2 |

The revisions to the records (contracts, terms and the logical record) are not amendments here. They are made at the logical level, as 7.1 and 7.3 list. Among them is WP13's Rec 4 (`notes/mission-2/architecture/review-package.md` 4.7, `gds-core` vocabulary only), which Δ-6 also changes. By the scope's default, WP15 to WP17 and the logical part of M5 are re-planned after his acceptance.

## For his attention

Readings he may want to revisit. Each is stated in the package and points to its record.

1. **The T1 SysML finding.** On the spike's evidence, SysML v2 text checks wire types no more easily than typed Python: a mismatched flow passed both tools, and a bind was caught only as a warning. A SysML v2 emitter is named as the later route. See `trades/T1-encoding-form.md` and row 11:07.
2. **Deviations go unlogged when nothing is logged.** With the verbose mode off and no logging rules, no landing or deviation is logged. This departs from mission R-8 and C-P2.7, and follows OD6 (10:47, 10:48) and 10:43 literally. See DEP-9 in spec 2.4, row 11:14 (3), and `test_example_minimal.py::test_with_verbose_off_and_no_rules_nothing_is_persisted_and_the_writes_are_the_record`.
3. **DEP-21, the G-5 reading.** Under a declared outcome the position stays where it was ($\sigma_c^+ = \sigma_c$): nothing landed (C-B1.7), and a position moves only at a landing (C-B5.16). This departs from the wording of C-B5.15's test. See spec 1.4 and row 13:58.
4. **Proposition 1's declared-outcome exception.** A declared outcome changes $\xi$ as it says, and the base does not bound that change to $\mathrm{Wr}(a, p)$. A compensating outcome outside the reach is the systems' exception, and the executable specification models none. See spec section 3, Proposition 1 and the paragraph after it, and row 14:37.
5. **A change of $\mathrm{Aff}_S$ before landing** lies outside the stale test, and Proposition 3 assumes it away. See spec 4.9 (Proposition 3's premises) and row 14:37.
6. **The corrected provenance call.** An adapter's report of outside change persists as "observed", not "reported": in the records, "reported" is an operator's report of an act in the world, with evidence (C-B3.2, F-B34, mission R-8). Row 13:54 (M1) corrects the call of 13:34. See also row 13:57 and spec 2.4, item 4.
7. **His 12:09 and 12:29 rulings, as realised.**
   - 12:09 (bad games are admitted): CON-31; DEP-17; spec 4.7, last paragraph; the 6.5 data and 6.7 conditions are diagnostics, never admission rules. Tests: `test_byoo_step.py::test_a_bad_game_builds_and_verifies`, each example's bad-game test, and `test_game_instance.py::test_a_bad_game_stops_at_a_rest_point_of_its_rule_that_is_not_an_admissible_equilibrium`.
   - 12:29 (gates on measured values, as a coupling): DEP-6; spec 2.3 and 4.3, rule 5; FR-31. W-20 carries the type Measured, so no new wire or port was needed, contrary to the 12:29 row's expectation (row 12:31). Tests: `test_example_letters.py::test_a_guard_on_the_measured_loss_blocks_until_a_measurement_shows_it_at_zero`, `test_example_eligibility.py::test_the_release_guard_reads_only_the_measured_loss_and_needs_it_within_tolerance`, and `test_functional_requirements.py::test_measured_loss_values_reach_the_state_check_only_by_the_c_k4_condition_read`.
   - Two limits follow from 12:29 (spec 2.3). $y$ is one vector for the system, so a per-case gate needs a loss component per case. "Measured since the case entered its stage" is not expressible, since the state holds no stage-entry index.
8. **Separation of duty has no slot.** The grants read roles, stages and action names, never the actor, so "the author may not review" cannot be declared at the role check; Eligibility's author may review and release their own amendment (`test_example_eligibility.py::test_the_author_may_review_and_release_their_own_amendment`). This follows 09:50 (attribution to the actor, permission by role). Trial C raised it; the term was dropped from the docstring (E4h).
9. **Units accepted over the 600-line guide.** S1 at about 2,400 lines, the glossary's YAML data being the bulk (row 11:14); E1 at 867 against an 800 guide, for the docstrings the review asked for (11:23); E2 at 834 against a 700 target, for the transcription tables (12:10). E4d, at 731, was also accepted, the excess being real checks (13:22).
10. **Round 2's docstrings state the class declarations, written from the code** (E4g, 14:16; E4h, 14:27). R-13 asks for a derivation from the examples' plain-language descriptions alone. Round 2's descriptions are still prose, but they list each class's declarations in the spec's terms, as the code has them. Round 2 therefore shows that the functional level fixes the logical step once a class's declarations are stated, not that a reader can recover those declarations from a looser description. Round 1, on the earlier docstrings, recovered the blocks and wires all the same; most of its gaps were missing class content.
11. **Section 1.5 after the surrogate wording (17:46, 17:47).** Containment is now unconditional only for the systems' affordance: $U_\alpha$ lies within $\mathrm{Aff}_S$, as observe reads it, for every belief. Containment in $U^{\circ}$, the $\Upsilon_D$ part included, holds only while the world and the instance's writes keep to the model. See spec 1.5, "The protocol only restricts", and row 17:53.
12. **E4m was not written test first.** The class was written before its tests; the review's planted faults made up for it (10 of 12 caught, then both survivors). Row 18:03.
13. **The 2.3 defect.** The estimate reaches the actor's listing (4.10) and the decision event (W-31), never the reply; 2.3 had said "in the reply". Fixed with no departure. Rows 18:27 and 18:34.
14. **FA-1 will amend this architecture.** His directions of 18:16 to 18:26 (instruments as views the process ontology declares; reads as actions; read, write and execute; sensors, actuators and processors; the estimate as one processor) are carried by WP14d as the named amendment FA-1, put to him with that scope's approval. WP14c stands as built.
15. **Forecasts affect decisions.** At 18:37 he challenged the ACE's statement that predictions never reach decide, land or advance. The ACE had overstated it. His 10:27 ruling keeps a prediction from being written as a measured value. FR-28's wiring implements that split, and forecasts do affect decisions: through the rule check's verdict, and through the actor's listing. Spec 4.6 now says so, and WP14d's I-1 is restated. At 18:38 he added that considering an action, or a set of alternatives, is itself an affordance (WP14d).

16. **Provenance: items resting on your conversation or on the ACE.** Every item was traced to its source (`work-packages/WP14-source-trace.md`). Of 30 items, 23 rest on your instructions. These stand unless you strike one:
    - **CON-32** (surprise is the ontologies' to handle, 17:54): a design statement in conversation. "Add it now" (17:56) covered the sensing example, not the statement.
    - **CON-34** (one actor to command, distributed within, 18:44): a design statement. It adds no structure and is realised at the logical level.
    - **A-13** ("machines verify, humans validate" is a class's choice): the ACE's proposal.

    CON-33 also rests on conversation (18:37, 18:40), and now cites the approved mission text (Intent, G2 and G4) and the 10:27 ruling beside it.
17. **The corpus audit, as fixed.** Five auditors read the corpus against a frame drawn from your words only. Root cause R1, labelling the operators' loop "the analysis's", is fixed in the spec (4.3, 5.2, 6.5, the tier rule), the glossary and the docstrings. R2: the common operating picture informs operators' proposals, and only checks, decide and the update never read it (spec 2.4, FR-68). R4: the model's dynamics are the model's assumption of outside change, never the world's law (spec 1.3 and 1.4, FR-3, the glossary). All wording; no block, wire, symbol or type changed. One test was renamed (FR-31). Dispositions are in MISSION-2-decisions, 19:00.
18. **Time.** byoo assumes no universal clock. Each subsystem of the world keeps its own temporality, declared in the domain ontology, and an observation carries its source's own time (spec 1.1). This is your design statement of 19:23, already true of CON-24; it changed one table cell.

19. **Two propositions corrected, and two analysis rows given their premises.** These are the evening's math reviews (Reviews and rework).
    - **Proposition 1 (reach).** With roles declared and C-K1 null, every verified actor, one with no role included, may take any afforded action, so the bound is the process's own reach, Reach(none).
    - **Proposition 3 (interleaving)** now assumes no declared outcome occurs, or counts its change as outside change, and names the adapters and the observation's time among its premises.
    - **The analysis conditions (6.7).**
      - Better-reply dynamics need no neutral moves that change the state, and listings from which an actor can tell a better reply; otherwise the result is a rest point under the rule.
      - Selection by log-linear learning needs that no rule filters the trials.
      - Under persistent outside change that raises the potential no row applies, and persistence of {L ≤ ε} is not treated.

## Gaps and dispositions

| Gap | Disposition | Reason or follow-up |
|---|---|---|
| R-15: the full check and Linux CI on the final head | Met | The R-15 row cites both outputs, on 229400ba |
| `README.md`, two citations of this file said "(D-10, to be written)" | Fixed (a95a807b) | A records edit by the ACE, now that D-10 exists |
| CON-26, CON-29 and CON-34 untraced (R-8's reading, 12:28) | Accept as is | The method, the physical level, and a statement realised at the logical level; none is a statement of function here |
| Separation of duty has no slot (trial C) | Accept as is, noted for him | Item 8 of "For his attention" |
| The step figures draw the cross-step wires (held state, world, from step $n-1$) as stray dotted loops or edges into empty space; found by rendering them for this review. The wiring is right; the drawing is not | Follow-up: WP14d (D-6, R-11), by his call | Rendering only; `figures --check` passes because the figures regenerate unchanged |
| The items left to the logical level (spec 7.3) | Follow-up work package | The logical part of M5, re-planned after acceptance |
| The amendments A-1 to A-13 | His decision | Proposed above, not made; A-9 to A-13 come from the corpus audit |
| Known duplication: each example hand-writes near-identical bodies for the seven concrete blocks (intake, role assignment, role check, state check, advance, raise events, logging rules), with small drift between copies (18:08) | Deferred to WP14d | His decision of 18:13: pre-soldering the concrete blocks, driven by the class's declarations, is the logical level's deliverable |
| E4m not written test first | Accept as is, noted for him | Planted faults made up for it; item 12 of "For his attention" |
| Spec 2.3 said the estimate is shown "in the reply" | Fixed (2cf15d8b) | Item 13 of "For his attention" |
| FA-1: read, write and execute; instruments; processors (18:16 to 18:26) | Follow-up work package, by his ruling | He chose to carry FA-1 in WP14d (WP14d-decisions); WP14c is accepted as it stands; item 14 of "For his attention" |
| The clean-up review's re-check, and the audit's | Done | The clean-up re-check converged at 70854706. The audit batch's re-check found 1 major and 6 minors, all fixed; the convergence check then found no blocker or major, and its 3 small items were fixed |

## Recommendation

**I recommend acceptance, with the readings listed under "For his attention" noted, on the condition that R-15 holds.** The reasons:

- D-1 to D-10 exist.
- R-1 to R-14 are met on fresh reviews and on the battery, which was run for this report.
- Both derivation rounds recovered the step, and the second did so with no guess.
- Every finding listed under "Reviews and rework" is recorded as fixed in `WP14c-decisions.md`. Where a row names a re-check (E4d, S4, the full review), it confirmed the fixes. The surrogate wording's re-check found two seams, fixed and then inside the clean-up review's scope; that review's own re-check converged (70854706), as did the audit batch's re-check and convergence check.
- No non-goal was touched.

The condition is R-15: `scripts/check.sh --full` must pass, and Linux CI must be green, on the final head of `dev`, which includes D-10. R-15 is confirmed at head 229400ba: `scripts/check.sh --full` gave 28232 passed, 5 skipped, 71 warnings in 1:39:36 for the byoo tests and 5759 passed, 26 skipped for scat-tools (equal to its baseline), ruff clean, exit 0; and Linux CI on `dev` for 229400ba (`gh run list --branch dev`, run 52035535614) completed with success in 1h13m59s.

**What he decides.** One act: acceptance of WP14c as it stands, conditional on R-15. FA-1 is carried in WP14d, by his ruling. Accepting keeps the provenance items (item 16), approves amendments A-1 to A-13 and takes the readings under "For his attention" as noted, unless he names an exception. Striking a provenance item removes that entry and its traces, and nothing else.

Acceptance is the chief engineer's act, recorded in `WP14c-decisions.md`. This report does not accept the work.

## Mission amendments proposed by the corpus audit

The corpus audit (`MISSION-2-decisions.md`, rows 18:41 and 19:00) found approved text in `MISSION-2.md`, and in the primer and prior-art index approved with it, that predates his later rulings. Like A-1 to A-8, these are proposals for his approval, and none is made. Each gives the text, the change, the reason, and the tenet with the source of his words. Each tenet comes from the audit's frame, which draws on his words only.

**A-9. The logging and role policies may be null too (widens A-4).**
- *Text.* `MISSION-2.md` R-1's parenthesis (the metric vector may be empty, the role policy may hold one role), R-9 (each class's logging policy states its triggers) and G5 (each class states what triggers a log); and the design rule in `MISSION-2-prior-art.md` that each part says whether it may be empty, "the metric vector may".
- *Change.* A-4 reads across R-1, R-9 and G5: only the domain and process ontologies are required; the metric, logging and role policies may each be null, and a class with no logging policy states no triggers. The prior-art rule becomes: each part of a concrete class says whether it may be empty; only the domain and process ontologies may not.
- *Reason.* A-4 named R-1 and R-9 only. G5 and the prior-art rule still make logging compulsory and name the metric as the one part that may be empty, which reads as a mandatory framework.
- *Tenet.* Optional parts and no forcing: only the domain and process ontologies are required, and the architecture works with the rest null (`WP14c-decisions.md`, 10:43).

**A-10. What command needs: a mandate in, the unit's rolled-up outcomes out.**
- *Text.* `MISSION-2.md`, Stakeholders, command's needs ("Declarations byoo enforces; a record it can trust"); What success looks like ("the record is one command can trust"); Definitions, Good ("command trusts the record").
- *Change.* Command's needs become: declarations byoo enforces (the mandate: goals, authorities and losses); the unit's rolled-up outcomes against its goals (losses against tolerance, convergence, stability), seen at arm's length; a record it can trust. Success and Good gain the same outward view: command judges, from outside the unit, whether its outcomes converge on the goals it set.
- *Reason.* As written, command's only view is a trusted record. His later rulings make the unit one actor to command, with the mandate going in and rolled-up outcomes coming back, and keep command out of the process. WP14d carries this at the logical level (G2, D-2); the mission's own text should say it.
- *Tenet.* One actor to command and distributed within (`MISSION-2-decisions.md`, 18:44); four boundaries, with the rolled-up reporting on convergence and stability given to command (17:27) and command at arm's length (17:30).

**A-11. The primer's operator row: they choose among admissible actions.**
- *Text.* `MISSION-2-primer.md`, the parties table, the operator's row: byoo "shows them their next actions and records what they did".
- *Change.* "byoo shows them the admissible actions, with guidance and each action's estimated effect on the losses; they choose, and byoo logs what its policy names."
- *Reason.* The row reads as a task queue handed down to people who carry out assigned steps. It drops the forecast that informs their choice, and "records what they did" implies a log of every act whatever the logging policy says.
- *Tenet.* Operators, human and machine, are controllers in the loop, and forecasts and analysis affect their decisions (`WP14c-decisions.md`, 18:37); byoo logs what the policy names (`notes/inputs/next-mission-directions.md` §28).

**A-12. The prior-art catalogue's metrics written as losses.**
- *Text.* `MISSION-2-prior-art.md`, the catalogue's "Social media engagement" row ("V: engagement worth, time spent") and "Games and education" row ("V: mission progress").
- *Change.* "V: engagement short of worth, time over budget"; "V: distance from the mission's objective".
- *Reason.* Both write gains, bigger-is-better, where byoo's metrics are non-negative losses. These outlines seed the examples, so the slip would carry into them.
- *Tenet.* The metrics are Lyapunov-like losses that trade off, with zero desirable but not expected to stick (`notes/inputs/next-mission-directions.md` §15 and §17).

**A-13. "Machines verify, humans validate" is a class's choice, not byoo's principle.**
- *Text.* `MISSION-2-prior-art.md`, the compute-governance entry: its principles, "machines verify, humans validate" among them, "are byoo's too".
- *Change.* "Its principles (integrate, do not invent; compliance by construction; machines verify, humans validate) are ones byoo makes easy to declare; who verifies and who validates is each class's process ontology, coupled with its role policy (C-K1)."
- *Reason.* Taken as a base principle, it fixes a human approval gate in every class. Agents are operators too, and the role policy is optional.
- *Tenet.* Operators, human and machine, are part of the control system (`WP14c-decisions.md`, 18:37); optional parts and no forcing (10:43).
