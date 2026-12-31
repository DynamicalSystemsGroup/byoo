# The potentials check

| | |
|---|---|
| **What** | Whether today's contracts and `spec/` can express and enforce an admissibility rule on a move's expected change in potential, for a game with one or more configured potentials |
| **Asked by** | `work-packages/WP28-decisions.md`, Thu 31 Dec 2026, 08:32 (item 2 reopened), in `work-packages/WP31-scope-of-work.md` (D-2, R-7, default 5) |
| **Run against** | `c895218b1` (the contracts and `spec/` unchanged since) |
| **Test** | `tests/contract_examples/test_contract_potentials.py`: 14 passed, 15 xfailed (strict) |
| **Result** | Rule (i): expressible and enforced, one potential to an action. Rule (ii): not expressible. A move under two potentials at once: not expressible as two rules; held today only by declaring each potential as a metric under the elementwise form. The gaps are one question, `requests/7-potentials.md` |

## What was asked

He has ruled that a game may have one potential or several, each configured by its designer, and that the base must support rules that admit a move only when its expected change in potential is nonpositive, or strictly negative with a coefficient; no game is required to use them (08:32). This is the machinery by which a game is made a potential game with convergence results. The check asks whether the improvement rule of C-P3 (Version 0.2) (C-P3.5) and C-K4 (Version 0.3), as `spec/logical/oracles.py::rule_holds` applies it, can say both rules.

## The fixture

One case, `site`, at the stage `open`, with three variables `v1` to `v3`. The metrics `m1` to `m3` are each one variable's value, so a move that sets the variables sets each metric's change exactly. Two potentials are configured, each a weighting over the metrics with nonnegative weights, so each is a function from the metrics to the nonnegative reals (C-P3.8): P = m1 + m2 and Q = 2 m2 + m3. Every move starts with each metric at 4. A move is played through the contract's blocks as the route choice example plays one: `oracles.questions_for`, `components.oracle_calls`, `components.metric_evaluation` (the estimate of C-B5.10) and `components.rule_check`, which calls `oracles.rule_verdict` and so `rule_holds`. The planted changes are binary fractions, so each weighted sum is exact, and each expected ruling is computed from the rule as stated, never read from the code.

## The two rules

- **Rule (i).** A move is admitted only if its expected change in the potential is nonpositive.
- **Rule (ii).** A move is admitted only if its expected change is at most minus a declared positive coefficient c times a declared positive scale s. The test sets c = 0.5 and s = 2.0, so the bound is -1.0: a change of zero, or one between the bound and zero, is refused; a change at the bound or below is admitted.

Why this form of (ii): a fixed bound below zero means every admitted move lowers the potential by at least c times s. A potential is nonnegative (C-P3.8), so where the expected change is the realised one, a run of admitted moves from a state of potential V has at most V / (c s) moves and ends. That finite bound is the convergence result a potential game rests on. "Strictly below zero" alone gives no such bound when the changes can be arbitrarily small; it differs from the tested form only on the changes between -c s and zero, and the zero case below tests both alike. A third reading takes the scale to be the potential's current value, so a move is admitted only if its change is at most minus c times V: each admitted move then lowers the potential by at least a fraction c of itself, and the potential falls geometrically towards zero rather than in a finite run. The check tests the declared scale; the other two readings are named in request 7.

## The cases

| Rule | Potential | Change in it | Expected | Today |
|---|---|---|---|---|
| (i) | P | -1.0 | admitted | admitted |
| (i) | P | 0.0 | admitted | admitted |
| (i) | P | +1.0 | refused | refused, improvement rule broken, naming the action |
| (i) | Q | -1.0 | admitted | admitted |
| (i) | Q | 0.0 | admitted | admitted |
| (i) | Q | +1.0 | refused | refused, improvement rule broken, naming the action |
| (i), both at once | P and Q | -1.0 and 0.0 | admitted | cannot be written as two rules |
| (i), both at once | P and Q | -2.0 and -2.0 | admitted | cannot be written as two rules |
| (i), both at once | P and Q | +1.0 and 0.0 | refused | cannot be written as two rules |
| (i), both at once | P and Q | -1.0 and +1.0 | refused | cannot be written as two rules |
| (ii) | P | -2.0 | admitted | cannot be written |
| (ii) | P | -1.25, just inside | admitted | cannot be written |
| (ii) | P | -1.0, at the bound | admitted | cannot be written |
| (ii) | P | -0.75, just outside | refused | cannot be written |
| (ii) | P | 0.0 | refused | cannot be written |
| (ii) | P | +1.0 | refused | cannot be written |
| (ii) | Q | -1.25, just inside | admitted | cannot be written |
| (ii) | Q | -0.75, just outside | refused | cannot be written |
| (ii) | Q | 0.0 | refused | cannot be written |
| (ii) | Q | +1.0 | refused | cannot be written |

The four cases of both at once also run in a second declaration whose two metrics are P and Q themselves, under the elementwise rule; there each ruling is as expected.

## The result per rule

**Rule (i): expressible and enforced.** A potential's rule is the directional form with the potential's weighting as the weights nu (C-P3.5; `spec/logical/declarations.py::Rule`), and `rule_holds` admits exactly the moves whose weighted change is at most zero. Each potential is the rule of the action that names it (`test_rule_i_under_each_potential_is_a_fact_of_the_action_that_names_it`). A mutant check, with the rule declared inform only, fails two of the six cases, so the cases do test enforcement.

**Rule (ii): not expressible (P1).** C-P3.5 allows three forms (elementwise, directional, inform only) and says a change of zero is admitted; C-K4.3 says the coupling adds no fourth. `spec/logical/declarations.py::FORMS` has no strict form and `spec/logical/declarations.py::Rule` no coefficient or scale, so the declaration raises `TypeError` before any move is played. Nothing in today's forms refuses a change of zero.

**Both potentials at once: not expressible as two rules (P2).** C-K4's interface names one improvement rule for each action, and `spec/logical/declarations.py::Action` holds one `Rule` in `rule`; two rules given to one action reach `rule_holds` as a tuple and raise `AttributeError`. Today's only route is to declare each potential as a metric of its own and use the elementwise rule, which binds every metric: the game can then have no metric outside its potentials, and the potentials become metrics themselves, each with an acceptable range under C-P3.3, rather than weightings over other metrics.

P1 and P2 are put to him as one question, 7.1 in `requests/7-potentials.md`, with today's behaviour first. Neither is fixed here.

## Observations outside the question

- **A rule outside the three forms is accepted (the spec lags C-K4.3).** C-K4.3's test form refuses a rule outside the three, naming it. `Rule` and `GameDeclaration` check no form, and `rule_holds` reads a form it does not know as inform only, so a designer who writes a fourth form today gets a rule that admits every move, a rising one included (`test_today_a_rule_outside_the_three_forms_admits_a_move_that_raises_the_potential`; the contract's refusal is `test_a_rule_outside_the_three_forms_is_refused_at_assembly`, xfail). The contract is clear, so this is not a question for him; it is reported for sorting.
- **A potential has no declaration of its own.** It is configured only as a rule's weights, repeated in each action that uses it, where C-K4.4 places the weighting in the vector; no declaration names a potential (`tests/contract_examples/test_contract_route_choice.py::test_q6_nothing_in_the_declarations_or_the_estimate_names_a_potential`). Enforcement does not need the name, so the fixture is unaffected.
- **A potential that is not a weighting is not tested.** C-P3.8 allows any function from the metrics to the nonnegative reals, and the directional form weighs only the change in each metric, so a potential that is not linear in the metrics cannot be the subject of today's rule. The check's potentials are weightings, as asked, so this is noted and not tested.

Request 7's form was checked by review only: `tests/scripts/test_design_record.py` reads batches 1 to 6. The examples record's citations of the new tests are WP31-U6's, under D-4.

No private source was read.
