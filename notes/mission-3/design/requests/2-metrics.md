# Request 2: the metrics

| | |
|---|---|
| **Batch** | 2 of 5 |
| **Contract area** | Metrics: the metric vector and the process-metric join (C-P3, C-K4) |
| **Sitting** | The second, with batches 3 to 5 |
| **Settles** | X1 (2.1), X2 and X3 (2.2), and the notice on F6, which asks nothing |

**How to read it.** Each question has one answer, chosen from lettered options. An option that keeps today's behaviour is listed first, and the others follow in the order stated under the options; that order is not a ranking. The evidence is a test that plays a small example game against the contracts as they stand and pins what happens today, and the last part says, for each option, what a ruling would edit and which pin would turn into a check of the new behaviour. Nothing here changes a contract: each is cited by its id and Version, and the specification by path and symbol. Mission 2's title C-K4 *Process–metric coupling* uses *coupling* for a join between two parts of a game, named by those parts; the glossary's *coupling* is an optional rule in a slot that answers a boolean question with three values. This request cites the title as a title and uses the glossary's sense nowhere. The notice at the end concerns an item where the contract is already clear and the specification departs from it.

### 2.1 The potential the metrics make

**Items.** X1

**Contract.** C-P3 (Version 0.1), the metric vector, whose invariants C-P3.1 to C-P3.7 declare names, ranges and improvement rules and name no potential; the glossary's *potential* entry leaves its kind open; `spec/logical/declarations.py::Metrics`, `spec/logical/declarations.py::Metric`, `spec/logical/components.py::metric_evaluation`.

**Question.** What must a game's metrics make of the potential, and must the game declare it?

**Evidence.**
- `tests/contract_examples/test_contract_route_choice.py::test_q6_nothing_in_the_declarations_or_the_estimate_names_a_potential` shows that no declaration or estimate field names a potential and that a metric holds a name, its inputs, a conditioning function and a range.

**Options.** The order is today's behaviour first, then a statement without a declaration (the ordinal kind, then the exact kind), then a declaration. An exact potential is also an ordinal one, so (c) lies within (b). The records name only whether to require or declare a potential, and exact or ordinal; (b), (c) and the form of (d) are constructed for this request. In (b) and (c) the check plays each move and compares the mover's change in its own standing with the change in a potential that the game's own test writes from the metrics' inputs, as the route example's test does; the contract gives it none, and no search for improvement cycles is asked.
- (a) Keep today, and say so in the contract: the contract requires no potential, and accepts a game whose metrics make an exact one, an ordinal one or none.
- (b) The contract requires an ordinal potential: whenever a move improves its mover's own standing, the potential improves, though the sizes of the two changes need not agree; nothing is declared.
- (c) The contract requires an exact potential: a mover's change in its own standing equals the change in the potential; nothing is declared.
- (d) The game declares its potential in the metric vector, as a function of the metrics with its kind, exact or ordinal, and the base computes it with each assessment and records it.

**What a ruling changes.**
- (a) C-P3 gains a clause and its Version is raised; no `spec/` symbol changes; the pin stays and becomes a check of the stated behaviour; the glossary does not change; bears on 2.2: none.
- (b) C-P3 gains an invariant with a test form that plays the moves; no `spec/` symbol changes; the pin stays true and a new check is added; the glossary's *potential* entry says which kind is required; bears on 2.2: the requirement is stated over the mover's own standing, which the rule judges only where 2.2 (c) or (d) is ruled.
- (c) C-P3 gains a stricter invariant with a test form that plays the moves; no `spec/` symbol changes; the pin stays true and a new check is added, which a game with the ordinal kind would fail; the glossary's *potential* entry says which kind is required; bears on 2.2 as (b) does.
- (d) C-P3's interface and invariants gain the declaration and its Version is raised; `Metrics` gains the declaration and `metric_evaluation` computes it; the pin turns, since a declaration then names a potential; the glossary's *potential* entry says the potential is declared; bears on 2.2: the rule may judge the declared potential or the mover's standing, as that ruling says.

### 2.2 What an improvement rule requires of a move

**Items.** X2, X3

**Contract.** C-P3 (Version 0.1) (C-P3.5: the rule is elementwise, directional or inform only, traced to F-B18 of Mission 2's functional requirements, which has a directional weighting that does not rise); C-K4 (Version 0.2) (C-K4.3, C-K4.4 and C-K4.7: an entry names an action and a rule, never a metric or a weighting, and an action whose estimate fails the rule is refused as improvement rule broken), whose title is *Process–metric coupling*, a join of two parts; `spec/logical/oracles.py::rule_holds`, `spec/logical/declarations.py::Rule`.

**Question.** What must an improvement rule require of a move, and whose standing must it read?

**Evidence.**
- `tests/contract_examples/test_contract_route_choice.py::test_q6_a_move_that_leaves_the_movers_cost_unchanged_is_admitted_in_both_variants` shows that a move leaving the mover's own cost unchanged is admitted, and the potential does not fall, because the rule holds when the weighted change is at most zero.
- `tests/contract_examples/test_contract_route_choice.py::test_q6_a_move_is_judged_on_the_traveller_its_action_names_and_not_the_one_it_moves` shows that a move is judged on the metric its action's weights name and not on the case it moves, and that nothing ties an action to a case in a game without roles.

**Options.** The order is today's behaviour first, then each change alone (the stricter requirement, then the tie to the case), then both. The records name the two points, strict or not and whose standing; the forms of the options are constructed for this request.
- (a) Keep today, and say so in the contract: a move is admitted when its weighted change does not rise, so a change of zero is admitted, and it is judged on the metrics its action's rule reads (its weights, for the directional form).
- (b) A move is admitted only when its weighted change falls (for the elementwise form, no metric rises and one falls), judged on the metrics its action's rule reads (its weights, for the directional form).
- (c) A change of zero is admitted as today, and the action's weighting names the case whose standing it judges, and a move of that action on another case is refused as improvement rule broken.
- (d) Both: a move is admitted only when the weighted change falls, and the action's weighting names the case it judges.

**What a ruling changes.**
- (a) C-P3.5 and C-K4.7 state the behaviour and their Versions are raised; no `spec/` symbol changes; both pins stay and become checks of the stated behaviour; the glossary does not change; bears on 2.1: none.
- (b) C-P3.5 and C-K4.7 require a fall; `rule_holds` changes in its elementwise and directional forms and `Rule` does not; the first pin turns, since the move of zero change is refused; the second stays a pin; the glossary does not change; bears on 2.1: the kind of potential a game's moves are judged against.
- (c) C-P3.5 gains the case a weighting names, and C-K4.4 changes too if a coupling entry names the case; `Rule` gains the case and the rule check reads the move's case; the second pin turns, since an action's move on another traveller's case is refused; the first stays a pin; the glossary does not change; bears on 2.1: the rule then judges the mover's own standing, which a requirement under 2.1 (b), (c) or (d) reads.
- (d) The edits of (b) and (c) together; `rule_holds`, `Rule` and the rule check change; both pins turn; the glossary does not change; bears on 2.1 as (c) does.

### Notice: F6

**Items.** F6

**Contract.** C-P3 (Version 0.1) (C-P3.3: each metric has an acceptable range, and a missing acceptable range is refused naming the metric); `spec/logical/declarations.py::Metric`, `spec/logical/components.py::metric_evaluation`. The contract is clear, and the specification departs from it.

**Evidence.**
- `tests/contract_examples/test_contract_fishery.py::test_f6_a_metric_declared_with_no_range_has_eps_zero_and_is_not_refused` shows that a metric declared with no range takes the range 0.0 and is not refused, where C-P3.3 refuses a missing range.
- `tests/contract_examples/test_contract_fishery.py::test_f6_the_default_range_decides_within_only_at_zero` shows that with that default a catch at the quota is within range and half a fish over is not, so the default decides and not anything the game said.
- `tests/contract_examples/test_contract_fishery.py::test_f6_a_declared_range_decides_the_same_overcatch_otherwise` shows that the same overcatch declared with a range of 1.0 is within range.

**What changes.** No ruling is asked, and no contract text or Version changes. The specification edits that phase 3 will make: `Metric` in `spec/logical/declarations.py` loses its default range, so that a metric declared with no range is refused, naming the metric, the way of refusing being the applying package's choice; removing the default of `eps` while `cond` keeps one is a dataclass ordering error, which the applying package resolves; the four example games under `spec/logical/examples/` that declare a metric with no range (`letters.py`, `game.py`, `tank.py` and `tuning.py`) each gain a declared range, and the tests that declare a metric with no range gain one too; `metric_evaluation` in `spec/logical/components.py` does not change. The three pins change: the first turns into a check that a metric declared with no range is refused, the second goes, since no default decides, and the third stays. The glossary does not change.
