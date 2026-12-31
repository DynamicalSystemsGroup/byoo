# Request 7: rules on a move's expected change in potential

| | |
|---|---|
| **Batch** | 7 |
| **Contract area** | Metrics: the improvement rule and the process-metric join (C-P3, C-K4) |
| **Sitting** | The fourth: with the text that applies request 6's rulings, for his review |
| **Settles** | P1 and P2 (7.1), the gaps of the potentials check (`notes/mission-3/design/potentials-check.md`) |

**How to read it.** The question has one answer: choose one lettered option. Each option is a plain statement of what the base and a game would do. The options are listed with today's behaviour first, then each change alone, then both, which is not a ranking; option (a) keeps today's behaviour and states it in the contract. The evidence is the potentials check's test, which plays a small game with two configured potentials against the contracts as they stand; the last label says what a ruling would edit. Nothing here changes a contract: each is cited by its id and Version, and the specification by path and symbol. Mission 2's title C-K4 *Process–metric coupling* uses *coupling* for a join between two parts of a game; it is cited as a title, and the glossary's *coupling* is not meant.

### 7.1 What a rule on a move's expected change in potential can require

**Items.** P1, P2

**Contract.** C-P3 (Version 0.2) (C-P3.5: three forms, a change of zero admitted; C-P3.8: a potential, where a game provides one, is a function from the metrics to the nonnegative reals); C-K4 (Version 0.3) (C-K4.3: one of three settings and no fourth; C-K4.4: the weighting lives in the vector; C-K4.7: refused as improvement rule broken; C-K4.8: a fourth setting reserved for the acceptable-range gate), whose title is *Process–metric coupling*, a join of two parts; `spec/logical/declarations.py::Rule`, `spec/logical/declarations.py::FORMS`, `spec/logical/declarations.py::Action`, `spec/logical/oracles.py::rule_holds`.

**Question.** What must the base let a game's rule require of a move's expected change in a potential, and may one move be judged against more than one potential?

**Evidence.**
- `tests/contract_examples/test_contract_potentials.py::test_rule_i_admits_a_move_exactly_when_its_change_in_the_potential_is_nonpositive` shows that a rule admitting a move only on a nonpositive change is written today as the directional form with the potential's weighting, and is enforced under each of two potentials: changes of -1 and 0 are admitted and +1 is refused as improvement rule broken.
- `tests/contract_examples/test_contract_potentials.py::test_rule_ii_admits_a_move_exactly_when_its_change_is_at_most_minus_the_coefficient_times_the_scale` (marked as an expected failure) shows that a rule admitting a move only when its change is at most minus a declared coefficient times a declared scale cannot be written: `Rule` has no coefficient or scale and `FORMS` no such form (P1).
- `tests/contract_examples/test_contract_potentials.py::test_rule_i_under_both_potentials_at_once_admits_a_move_only_if_neither_rises` (marked as an expected failure) shows that an action cannot carry a rule for each of two potentials, since `Action.rule` holds one rule (P2).
- `tests/contract_examples/test_contract_potentials.py::test_both_potentials_at_once_hold_today_when_each_is_declared_as_a_metric_under_the_elementwise_form` shows today's only route to two potentials at once: each potential declared as a metric of its own, under the elementwise rule, which then binds every metric of the game.

**Options.** The order is today's behaviour first, then each change alone (the stricter form, then several rules on one action), then both. The check names the two points; the forms of (b) to (d) are constructed for this request, and in (b) the bound could instead be strictly below zero with no coefficient, or minus the coefficient times the potential's current value, which makes the potential fall geometrically rather than in a finite run of moves.
- (a) Keep today, and say so in the contract: a potential's rule is the directional form with its weighting, a change of zero is admitted, each action names one rule, and a move is judged against two potentials only by declaring each as a metric under the elementwise rule.
- (b) Add a fourth form, apart from the fourth setting C-K4.8 reserves for the acceptable-range gate: a move is admitted only when its weighted change is at most minus a declared positive coefficient times a declared positive scale, so a change of zero is refused; each action still names one rule.
- (c) An action may name several rules, each with its own weighting, and a move is admitted only when every one holds; the three forms are unchanged.
- (d) Both: the fourth form, and several rules on one action.

**What a ruling changes.**
- (a) C-P3.5 and C-K4.3 state the behaviour and their Versions are raised; no `spec/` symbol changes; the passing tests become checks of the stated behaviour and the two expected failures stay as records of what is not offered; the glossary does not change; bears on 2.1 and 2.2 as ruled (14:17): none.
- (b) C-P3.5 gains the fourth form with its coefficient and scale, its sentence on a change of zero is kept for the three forms, C-K4.3 admits the new form and C-K4.7 its refusal, C-K4.8's sentence on a fourth setting is re-read beside it, and their Versions are raised; `Rule` gains the coefficient and scale, `FORMS` the form and `rule_holds` its test; the rule (ii) cases lose their expected-failure mark and become checks; the glossary does not change; bears on 2.2 as ruled (14:17), whose admitted change of zero then holds for the three forms only.
- (c) C-K4's interface lets an entry name several rules for one action, C-K4.3 and C-K4.7 refuse a move when any fails, and their Versions are raised; C-P3.5 says each rule names its weighting; `Action.rule` holds several rules and `rule_verdict` refuses on any; the cases of both potentials at once lose their expected-failure mark, and the elementwise route stays a check; the glossary does not change; bears on 2.1 as ruled (14:17): a game may then judge a move against each potential it configures.
- (d) The edits of (b) and (c) together; `Rule`, `FORMS`, `Action.rule`, `rule_holds` and `rule_verdict` change; both sets of expected failures turn into checks; the glossary does not change; bears on 2.1 and 2.2 as (b) and (c) do.
