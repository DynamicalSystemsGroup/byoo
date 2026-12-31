# WP31-U4l: trace of a measure that raises, part two, and the rest of U4k

WP31-U4k part one (`4f5bba472`) gave a measure's code failure a path in the logical layer and in traceability. This unit finishes the rest. Eligibility and letters now call their measures the same way. Log's rerun over misshapen stored evidence never under-reports. The docstring and test items from the U4i and U4j reviews are done. Basis: the ACE's calls of Thu 31 Dec 2026, 16:28 (inform only) and 17:16 (2) and (3), in `work-packages/WP31-decisions.md`, and the U4k trace's "Not done" list. Contracts: C-B5.10, C-K2.3, C-K4.7, C-K6, C-P2.6. Built Thu 31 Dec 2026, finished at 17:25. 58 added hand lines in `spec/` and `tests/` (spec 36, tests 22).

| Item | Clause | Change | Where | Basis | Test |
|---|---|---|---|---|---|
| K1, part two | C-B5.10, C-P2.6 | Applied the held patch. Each functional `oracle_calls` calls its measures through `measured`. Each `_cond` reads a `CodeFailure` as code failure with its reason. Letters' `_cond` also reads the mark, which it did not read before. Letters' `_cond` has the same shape as traceability's. | `spec/functional/examples/eligibility.py` (`_cond`, `Board.oracle_calls`), `spec/functional/examples/letters.py` (`_cond`, `Office.oracle_calls`) | 17:16 (2) | A measure that raises ZeroDivisionError is added to each comparison test's measures. Each runs under the default rules and under inform only, with both layers compared on every port. Red on `4f5bba472`: 4 cases fail with `ZeroDivisionError: division by zero` raised out of the functional resolution. Green here |
| K6 | C-P2.6 | Eligibility's `_cond` docstring, in traceability's two-line form | `spec/functional/examples/eligibility.py` | brief | (docstring) |
| K2 | C-K2.3, C-K6 | `changed` lists every requirement of the record when the evidence is not a mapping. The new `rerun_record(reqs, evidence)` gives Log's payload, `{"rerun": changed(...)}`. Over the mark or an evidence record of another shape it adds `"cannot be determined": <reason>`, with the same reason the guards and metrics give (through `_seen`). Both layers call it: the functional `Trace.ledger_rules` and the logical `rerun`. | `spec/functional/examples/traceability.py` (`changed`, `rerun_record`, `Trace.ledger_rules`), `spec/logical/examples/traceability.py` (`rerun`) | 17:16 (3) | The stored-evidence comparison is parametrized over the assessment script and `[(a_y, MOVED), a_y]`, with x₀ `("c1", "evidence"): (None, 1)`. It asserts the rerun record `{"rerun": ("R1", "R2"), "cannot be determined": "the observation gives 'evidence' a value of the shape NoneType, not Mapping"}`. Red on `4f5bba472`: `TypeError: argument of type 'NoneType' is not iterable`. Green here |
| K3 | C-K2.3 | The functional stored-evidence test is parametrized over None, `[1]` and `"x"`, each with its shape's name in the reason | `tests/functional/test_example_traceability.py` | brief | Passes on `4f5bba472` (a test that widens, not a fault) |
| K4 | C-P2.6 | The logical `unknown`'s body is `return ex.unknown_input(inputs)`. Its docstring takes a second line, so the line count holds and no anchor into `oracles.py` moves | `spec/logical/oracles.py` | brief | anchors test green |
| K5 | C-P2.6 | The eligibility metric test asserts kinds, names and reasons | `tests/functional/test_example_eligibility.py` | brief | Passes on `4f5bba472` |
| K7 | C-B5.10, C-K4.7 | `Ruling`'s docstring, the same six lines rewrapped | `spec/functional/base.py` | brief | (docstring) |
| K8 | C-K4.7 | The board's handler parameter: `rule_check`, under an inform-only rule, asks the handler about an estimate with no value, by the metric's name. Kept to one line | `spec/logical/components.py` | brief | (docstring) |

Targeted tests run green here: the logical and functional traceability, eligibility and letters example tests, `test_logical_components.py`, `test_logical_example_game.py`, `test_logical_oracle_answer.py`, the FA-1 expected-metric and invariants tests, `test_logical_records.py`, `test_logical_one_binding.py`, `test_contract_shapes.py`, and `tests/scripts/test_examples_anchors.py` (803 passed). `ruff format --check` and `ruff check` are clean on `spec/` and `tests/`.

## Which path each caller of `changed` takes

| Caller | Over evidence that is not a mapping |
|---|---|
| The functional `Trace.ledger_rules` and the logical `rerun` (Log, on a `changed outside` event) | These go through `rerun_record`. The record lists every requirement as possibly changed and says why which changed cannot be determined. Log always reads both records for a reported case (the adapters add those reads), so `rv` is never none on this path. The `{"rerun": ()}` branch is not reached from a report |
| The functional and logical `outdated` guards (attest's MUST NOT, reopen's MUST) | Since WP31-U4i, a misshapen evidence record reaches a guard as the mark, so the guard cannot be determined before `outdated` runs. If `outdated` were reached, it would read as outdated (every requirement listed). That is the safe side: attest is held and reopen is allowed |

## Judgement calls

| Call | Reason |
|---|---|
| K2: the rerun record carries the reason as well as listing every requirement. This goes beyond the writer's one line in `changed` | The ACE's row 17:16 (3) puts saying cannot be determined, with the shape's reason, first where the result can say it. The Log payload is a dict, not only the tuple, so it can carry a `"cannot be determined"` entry next to `"rerun"`. Listing every requirement keeps the record from under-reporting. The reason says why the list is the whole record. Records over well-shaped evidence are unchanged (`{"rerun": (...)}`), and the existing rerun tests still hold |
| K2: `rerun_record` reads the evidence through `_seen`, so the mark gets its own reason too | Before this unit a planted mark in the evidence raised the same TypeError. One call covers both, with the reason the guards give |
| K2: `rerun_record` lives in the functional module and the logical `rerun` imports it, as it already imported `changed` | One definition keeps the payload the same on every port, as the comparison test requires |
| K1: letters' `_cond` is kept as the held patch wrote it | It matches traceability's `_cond` line for line. A shorter form would differ between two examples that read the same thing |
| K1: the comparison tests do not assert the code-failure kind | The logical layer already reads it as code failure (part one, `metrics_of`), and the test compares every port. Agreement shows the functional layer reads it the same way. This kept the unit under the cap |
| K7: "a guard or metric that cannot be determined or is a code failure", not the brief's "a guard or metric that cannot be determined" | Since part one, a metric that is a code failure also leaves its reason in `reasons`. Six lines are kept, and no anchor moves |
| K8: "by the metric's name" in place of "the metric's name in the guard's place" | This keeps the parameter on one line, so no anchor in `components.py` after line 787 moves |
| `changed`'s docstring is one line | To stay under the cap. `rerun_record`'s docstring says why the list is the whole record |
| `UnknownFact`'s docstring (row 17:16 (1)) is not touched | It already says that a metric's input value of the wrong declared shape is carried as the mark, with the shape's reason (C-K2.3) |

## Left as it was

| Item | Note |
|---|---|
| The game example's measures | As the U4k trace says, its functional `oracle_calls` calls its measures on the whole belief and reads no mark. Left for the ACE, as U4k left it |
| `oracles.unknown` has no caller in `spec/` | Kept so that no anchor moves (K4). Removing it is the ACE's call |

Review round, Thu 31 Dec 2026, 17:32: the review's wording fixes F1 (`Ruling`'s docstring now names a metric's code failure and a failed coupling's reason) and F2 (eligibility's `_cond` docstring names code failure) were applied, wording only, with the anchors unmoved.

No private source opened.
