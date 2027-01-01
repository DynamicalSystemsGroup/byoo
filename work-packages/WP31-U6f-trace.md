# WP31-U6f: trace of a repeat after its first move has settled

A defect on dev against C-B5.26 with C-B5.25, found by WP32-U7's Hypothesis proof and confirmed by its fresh review, fixed as a new unit under the ACE's freeze. Brief: `work-packages/briefs/wp31-u6f-brief.txt`. Contracts: C-B5.26 (a repeat actuates nothing and returns the first move's state), C-B5.25 (a queued move becomes applied or stale, final), C-B5.27 (receipts move it). Built on `WP31-U6f` from dev at `be03538dc`, with WP31-U6e, U6g and WP32-U7 merged. Finished Thu 31 Dec 2026 at 19:57. 38 added hand lines in `spec/` and `tests/` (spec 12, of which 6 reword docstrings; tests 26), 12 removed, under the cap of 60.

| Fix | Clause | Change | Where | Test |
|---|---|---|---|---|
| 1 | C-B5.26, C-B5.25 | `settle` copies `spent` and, where a receipt moves a queued move out of queued, puts the new state (applied or stale) on that move's entry, keyed by its case and identity; it returns the updated `spent` in the held state. `first_move` and `never_replayed` read it unchanged, so a repeat replies with the first move's state now, also when the settling receipt comes in the repeat's own call | `spec/functional/base.py` (`settle`) | `tests/contract_examples/test_contract_dock_gate.py::test_q2_a_repeat_after_a_late_receipt_returns_the_first_moves_state_now`, done and mismatch: the first call queues `m1`, the repeat carries its late receipt; the reply's kind is applied or stale, the position inside or none, nothing new is actuated, the queue is empty |
| 1a | C-B5.27 | The same at the function: the spent entry's state follows the receipt, and the input held state is left as it was | `spec/functional/base.py` (`settle`) | `tests/functional/test_receipt_settle.py::test_a_receipt_settles_the_state_the_first_move_spent_its_identity_with`, done and mismatch |
| 2 | | The docstrings of `HeldState` (`spent`: its state now, which `settle` updates), `settle` and `first_move` say that settle updates the state | `spec/functional/base.py` | |
| 3 | | WP32-U7's pinned proof: the trace's last line expects `stale`; the script's counted exception for the difference is removed, so it asserts the base and `Plain` agree on every call; the README's pasted run, status and sections 1 to 4 refreshed | `notes/mission-3/research/reuse/proofs/` | The Hypothesis run, below |

`spec/logical` reaches the fix port for port: `binding.py` (the observation fill, line 98) and `components.py` (`advance`, line 625) both call `ex.settle`, and the actuate block of byoo's declaration (`spec/functional/byoo.py`), which the logical binding resolves, is guarded by the base's `never_replayed`, which reads `first_move` from the settled state. No logical module keeps its own copy of `spent`. The dock gate test runs through the logical binding (`bd.bind`, `Evaluator`), so it is the logical test; the settle test is the functional one.

Red on `be03538dc`: the 4 new rows failed, each replying `queued`.

- Dock gate, done: `assert ('queued' == 'applied')` on the repeat's reply kind.
- Dock gate, mismatch: `assert ('queued' == 'stale')`.
- Settle, done and mismatch: `first_move(after, move)` was `MoveResult("queued", ...)`, not applied or stale.

Green here: 1015 passed, 14 xfailed. The targeted tests were `tests/contract_examples`, `test_receipt_settle.py`, `test_move_identity.py`, `test_receipt_input.py`, `test_move_machines.py`, `test_functional_base.py`, `test_functional_chain.py`, `test_example_minimal.py`, the logical binding, core, components and example-game tests, the logical tests that repeat or carry receipts (draft form, expected metric, metric range, placement), the physical tests that do (adapter base, world, trace), `test_examples_anchors.py`, both vocabulary script tests, `test_check_vocabulary.py` and `test_unique_test_basenames.py`. `ruff format --check` and `ruff check` are clean.

The Hypothesis proof, rerun at 19:56 with `uv run --with hypothesis==6.179.0 python notes/mission-3/research/reuse/proofs/hypothesis/fishery_machine.py`: exit 0; the fixed sequence agrees on all 10 calls; its 23 trace lines are `FisheryTrace.tla`'s; every invariant held over 300 generated sequences. TLA+ was neither downloaded nor run: that is held for the chief engineer's approval, and the README says the trace is expected to match all 23 lines but has not been rerun.

The reviewer reran TLC at 20:02, from the cached jar under the chief engineer's allowance (`WP32-decisions.md`, 19:25): the specification found no error with the counts of 19:26, and the trace check matched all 23 lines with no deadlock (TLC exit status: the specification 0, the trace 0); the proofs README, section 3, records it.

## The contract judgement

The glossary's *move* says a repeat is the first move, and its *actuation* says a receipt that comes later settles its move. The first move's state is therefore the node its move machine is in now, not the one it had when its identity was spent. C-B5.26's own test form gives queued under either reading, which is why no test caught it. The decision a repeat returns is unchanged: only the move's state moves.

## Judgement calls

| Call | Reason |
|---|---|
| The state update is written as the brief's, `replace(result, kind=state)`, keeping the result's written variables and changes | The move's written variables and changes are the first move's; only its state follows the receipt. A queued move's result is never none (`sent` requires a queued result), so `replace` always has a result |
| `base.py` stays at 1150 lines: `spent` is copied on the line that copies `sigma` and `y`, the receipt match is folded into its `if` with a walrus, and the `HeldState` docstring loses a sentence that repeated its summary line (the case's position and the identities spent live here) | No anchor in `README.md` or `notes/mission-3/examples/tender.md` moves, and the parallel WP31-U6h, which edits `earlier` and intake in the same file, does not collide on line numbers |
| The `settle` docstring's reason for an unmatched receipt is kept, as a parenthesis | It is content, and it fits in the same three lines |
| The script's `findings`, `found`, `teardown` and last printed count are removed with the exception | They existed only to count the difference, and would be dead once it is asserted away |
| The generated counts changed (8269 to 8451 steps) | Hypothesis's generation follows what earlier examples did, so a change in the base's replies changes the sequences it reaches even derandomised; the README says so |

No private source opened.
