# WP31-U4e: trace of a move's update over an unknown prior

A defect found in WP31-U4c's review: a move's update was given the unknown mark as a prior. Arithmetic on the mark raised a TypeError that escaped the state check, and an update that passed the prior through put the mark into the posterior, where a condition read it raw or, under a declared shape, the move was refused as not admissible with the shape `UnknownFact`. C-P2.6 calls for cannot be determined. Basis: the ACE's call of Thu 31 Dec 2026, 15:48 in `work-packages/WP31-decisions.md`, part (2), on WP31-U4c (the mark, 15:22 (1)). Contracts: C-P2.6, with C-K7.3 for a coupled guard. Built Thu 31 Dec 2026, 15:40 to 15:59.

| Change | Where | Basis |
|---|---|---|
| `_posterior` does not call a move's update when a fact the update declares it reads has the mark as its prior. Each fact the action writes is then unknown with the mark's reason, by the same path as an update that gives no value, so a guard's read of that posterior value is cannot be determined with that reason. The docstring says so. | `spec/logical/components.py` | C-P2.6; 15:48 (2) |
| `Belief.after` raises `Unreadable` with the mark's reason when the posterior value is the mark, so a condition is never handed the mark as a value | `spec/functional/base.py` | C-P2.6; 15:48 (2) |
| A new test: the harvest's update over an unknown catch (the fishery's own arithmetic update, and a planted update that passes the catch through, with and without a declared shape), uncoupled and coupled: `under_quota` is cannot be determined with the mark's reason, and nothing else is found | `tests/contract_examples/test_contract_shapes.py` | C-P2.6, C-K7.3 |
| A new test: a mark on a fact the update does not read leaves the update applied as before (`under_quota` met on the posterior, only `stock_sighted` cannot be determined) | `tests/contract_examples/test_contract_shapes.py` | C-P2.6 |
| A new test: the posterior read of the mark is cannot be determined with its reason | `tests/contract_examples/test_contract_shapes.py` | C-P2.6 |
| The examples' anchors into `spec/functional/base.py` and `spec/logical/components.py` follow the lines this unit moved, each still on the same source line | `notes/mission-3/examples/` | the anchors check |

## Judgement calls

| Call | Reason |
|---|---|
| The facts an update reads are `d.updates.reads[a.update]`, read with `.get` | Assembly requires every move update to declare what it reads, so `.get` changes nothing for an assembled game, and an action with no update reads nothing. |
| Where the mark stops the update, the action's declared write values stay in the posterior and are still checked for shape, and every fact the action writes is also listed as unknown | `Belief.after` reads `unknown` first, so each written fact is cannot be determined with the mark's reason, as 15:48 (2) asks. This matches the existing path for an update that lacks a prior value. |
| The actuator is unchanged | It applies the update to the world's values, not to the observation, so it is never given the mark. |
