# WP36-E1a: trace

The extended fishery's declaration, in process, with no node (`work-packages/briefs/wp36-e1a-brief.txt`, under `wp36-common.txt`). Worktree `../byoo-wt/WP36-E1a`, branch `WP36-E1a`, cut from `dev` at `ddb5dab19`. Started Fri 01 Jan 2027, 07:13.

## Read

`AGENTS.md`; `briefs/wp36-common.txt`, `wp36-e1-brief.txt` (E1b's carried items, for context) and `wp36-e1a-brief.txt`; `WP36-scope-of-work.md`; `WP36-decisions.md` (all rows); `notes/mission-3/closure/README.md`; `tests/contract_examples/fishery.py` (read, not edited); `spec/logical/declarations.py`, `spec/logical/components.py` (role assignment, role check, measure inputs, oracle calls, metric evaluation, rule check) and `spec/logical/oracles.py` (`inputs`, `questions_for`, `metrics_of`, `estimate`, `rule_holds`); the contracts C-P3, C-P5 (`parts.md`), C-K1 to C-K4 (`couplings.md`); trade studies S3 (`metrics.md`) and S4 (`roles.md`), their alternatives, recommendations and findings; `roundtrip/app/fishery_app.py` and `roundtrip/compare.py` (the fixed sequence); `mitigations/proofs/fourth_app.py` (how M6 holds a fourth-form rule); the glossary's section 8. No file under `notes/mission-3/research/` was edited, and no node was run.

## Calls, each with its reason

1. **Files.** `notes/mission-3/closure/fishery/declaration.py` and `fishery/tests/` (`conftest.py`, `test_declaration.py`), as the scope's D-2 and D-3 name the folder.
2. **Cases and gauges.** Three cases (the bay as WP33 has it, so its fixed sequence still holds under default 7, then a cove and a shoal); the fishery's three gauges and a fourth, a census of the stock itself. Reason: an in-process smoke (item 9) showed the depletion metric malformed at the assessment, the season's opening and closing, since no gauge gives `stock` where no guard asks for the other two.
3. **Metrics.** `overcatch` (range 0.0, the fishery's) and `depletion` (how far the stock lies below a floor of 20, range 5.0), so each can be shown inside and outside its range by `spec/`'s own metric evaluation, not only computed.
4. **Actions.** `open_season` and `harvest` as the fishery has them; `restock` (a move update raising the stock, under a posterior guard on capacity), `close_season` (to a stage `closed` that may write nothing) and `survey` (a read, for C-K1.7 and C-K4's moves-only clause).
5. **Roles.** Three roles, mapped from three claims; six actors with their claims, one holding two roles and one holding none; a grant for every action and for the assessment, one with no role (`restock`) and one at every stage (`survey`). The warden holds `open_season` and `harvest`, so the fixed sequence's calls stay permissible to the role. The authority's three replies are E1b's; only the claims it gives are declared.
6. **Rules.** Four rules: two directional (`overcatch_guard`, `stock_guard`) bound together to `harvest`; a fourth-form `recovery` bound to `restock`, as M6's own form (no `spec/` form), with both switches on; and `shown`, inform only and universal. Each write's `Action.rule` is `shown`, so `spec/` computes the estimate that serves every bound rule and never refuses on it; E1b judges each bound rule and names each broken one.
7. **Held beside the declaration (gaps `spec/`'s forms cannot hold):** the role list (S4 F3); the vector's version (S3's note); several rules per action, their binding and the fourth form (C-K4.3, C-P3.5, rows already in the table).
8. **A new gap, E1a-G1.** `spec/logical/oracles.py::questions_for` builds the as-if belief from `Action.declared` (parameter-declared values) and never from the move update, so `harvest` and `restock`, whose writes come from their updates, are estimated with no change: elementwise and directional rules admit them, and a fourth-form rule refuses them (a zero change, C-P3.5). The clause is C-K3.6. It reopens G-3, the recorded reading that the as-if belief takes the declared write values (`notes/mission-2/functional/spec.md`:244 and :913; `notes/mission-2/architecture/math-spec.md`:653), under 02:22 (2). The state check's posterior does apply the update; only the estimate does not. `declaration.after` applies the update (`GameDeclaration.writes` over the case's state) for E1b. Under 02:22 (1) it is reported to the PM for a T page, with the test `test_gap_e1a_g1_spec_estimates_an_update_move_with_no_change` as its evidence.
9. **An in-process smoke, not committed.** A scratch script bound the declaration through the fishery's `Run` (its authority and measures replaced in the script only) and resolved `open_season`, `harvest`, `restock`, `survey`, `close_season`, `harvest` after the close, and the assessment. Without the census, three resolutions gave `malformed measure output` naming `depletion`; with it, every move was decided as expected (the last `harvest` refused, not afforded once closed), the assessment gave `(0.0, 0.0)` within both ranges, and the estimates of `harvest` (4) and `restock` (5) were `delta=(0.0, 0.0)`, G1 through a whole resolution. For E1b: the application must bind `MEASURES` (the fishery's `Run` binds one measure) and the census gauge.
10. **E1a-G2 (after the fresh review).** `spec/` refuses none of these plants: a condition reading an undeclared kind, a role name or nothing (C-K2.1, C-K2.3); a metric bound to an undeclared kind (C-K3.3); two metrics of one name (C-P3.3); a directional weighting of the wrong length (C-P3.5). The tests that check the declaration alone say so, and `test_gap_e1a_g2_spec_assembles_malformed_conditions_metrics_and_weightings` pins the plants. C-K1.2 and C-K2.6 are dropped from the test names, since nothing tests them; `stock_recovers` is removed; `check_rules`' defaults apply only to None; the fourth form's boundary adds -0.75.
11. **E1a-G3.** A metric's input is read only from a sensor declaring that kind, never from the fact the observation update fuses, so without `census` the depletion metric depends on which guards ran. `census` is the declaration's answer; the trade goes to a T page.
12. **Closure rows unchanged.** A test in process is no run through the node; a short section in the README names E1a's files and G1.

## Clauses and their tests (`notes/mission-3/closure/fishery/tests/test_declaration.py`)

| Clause | Test |
|---|---|
| S1 records, gauges, tokens | `test_records_gauges_and_tokens` |
| C-K2.3 | `test_c_k2_3_conditions_observe_declared_kinds` |
| C-K2.1 | `test_c_k2_1_the_coupling_names_no_role_metric_or_trigger` |
| C-K2.5 | `test_c_k2_5_writes_lie_within_each_stage_scope` |
| C-K3.1 to C-K3.3 | `test_c_k3_1_to_c_k3_3_every_measure_input_is_bound_to_a_declared_kind` |
| C-K3.6 (the estimate) | `test_c_k3_6_the_estimate_from_one_binding_with_the_move_update` |
| E1a-G1 (gap, C-K3.6) | `test_gap_e1a_g1_spec_estimates_an_update_move_with_no_change` |
| E1a-G2 (gap) | `test_gap_e1a_g2_spec_assembles_malformed_conditions_metrics_and_weightings` (6 plants) |
| C-P3.3 | `test_c_p3_3_each_metric_is_compared_with_its_range` |
| C-P3.5 (several rules, the fourth form, its switches) | `test_c_p3_5_several_rules_each_with_its_own_weighting`; `test_c_p3_5_a_fourth_form_rule_needs_a_positive_coefficient_and_scale` |
| C-P3.5, C-K4.3 (refusals) | `test_c_p3_5_and_c_k4_3_a_malformed_rule_or_binding_is_refused` (6 cases) |
| C-P5.1, C-P5.3 | `test_c_p5_1_and_c_p5_3_the_roles_are_declared_and_mapped` |
| C-P5.2 | `test_c_p5_2_the_roles_part_holds_no_identity` |
| S4, the roles each actor holds | `test_the_roles_each_actor_holds` |
| C-K1.3 | `test_c_k1_3_every_action_has_a_declared_grant` |
| C-K1.4, C-K1.5, C-K1.7, C-P5.3, C-P5.4 | `test_c_k1_5_and_c_p5_4_role_membership_of_role_action_stage` (12 cases) |

Held beside and not tested, having no `spec/` form: C-P3.1 (the vector's version).

## Checks

Run at Fri 01 Jan 2027, 07:16, in the worktree, after staging:

```text
$ uv run --frozen pytest notes/mission-3/closure/fishery/tests -q
................................                                         [100%]
32 passed in 0.10s
$ uv run --frozen ruff format --check notes/mission-3/closure
5 files already formatted
$ uv run --frozen ruff check --no-force-exclude notes/mission-3/closure
All checks passed!
$ uv run --frozen python scripts/check_vocabulary.py --terms scripts/vocabulary-prose-terms.txt --base notes/mission-3/closure
vocabulary: no listed word in notes/mission-3/closure (13 terms, 0 allowed hits)
exit 0
$ uv run --frozen pytest tests/scripts/test_no_local_paths.py -q
2 passed in 0.38s
$ R-8 greps
(both greps empty)
$ git diff --cached --exit-code <merge base> -- uv.lock pyproject.toml spec tests scripts notes/mission-2 notes/mission-3/design notes/mission-3/research MISSION-3.md
(no difference)
```

No private source opened.

Rerun after the fresh review's fixes, Fri 01 Jan 2027, 07:23:

```text
$ uv run --frozen pytest notes/mission-3/closure/fishery/tests -q
38 passed in 0.10s
$ uv run --frozen ruff format --check notes/mission-3/closure
5 files already formatted
$ uv run --frozen ruff check --no-force-exclude notes/mission-3/closure
All checks passed!
$ uv run --frozen python scripts/check_vocabulary.py --terms scripts/vocabulary-prose-terms.txt --base notes/mission-3/closure
vocabulary: no listed word in notes/mission-3/closure (13 terms, 0 allowed hits)
$ uv run --frozen pytest tests/scripts/test_no_local_paths.py -q
2 passed in 0.43s
$ R-8 greps
(both greps empty)
$ git diff --exit-code <merge base> -- uv.lock pyproject.toml spec tests scripts notes/mission-2 notes/mission-3/design notes/mission-3/research MISSION-3.md
(no difference)
```
