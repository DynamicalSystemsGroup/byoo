# WP31-U4k: trace of a measure that raises, part one

On `dev` a measure that raised escaped the resolution as its exception, in both layers, under every rule form. C-B5.10 names code failure as one of the four types that end an estimate, and C-K4.7 says an inform-only rule never refuses. This part gives a measure's code failure a path where the measure is called. The metric then reads as code failure with the exception as its reason. Under inform only, WP31-U4j's rule check already warns on it and asks the binding's handler, and under every other form the estimate refuses as code failure. Basis: the ACE's calls of Thu 31 Dec 2026, 16:28 (inform only) and 17:16 (2) (U4k approved) in `work-packages/WP31-decisions.md`, and WP31-U4j's split. Contracts: C-B5.10, C-K4.7, C-P2.6. Built Thu 31 Dec 2026, finished at 17:18. 56 added hand lines in `spec/` and `tests/` (spec 41, tests 15). The whole of K1 came to 75, so it is cut at a clean point under the cap (see "Not done").

| Clause | Change | Where | Basis | Test |
|---|---|---|---|---|
| C-B5.10, C-P2.6 | `measured(f, inputs)` gives a measure's output on a metric's input values: the unknown mark among them without calling it (as `unknown_input` did), or a `CodeFailure` carrying "the measure raised <type>: <message>" where it raises. `unmeasured(output)` gives the kind of a metric whose measure gave nothing to read: cannot be determined over the mark, code failure over a `CodeFailure`, else none. All three are appended at the end of the module, so no anchor into it moves. | `spec/functional/base.py` | 17:16 (2) | the tests below |
| C-B5.10 | The logical layer calls each measure through `measured`, in both places a measure is called: the estimate's oracle calls and the expected-metric execute's process. `metrics_of` reads a `CodeFailure` as `unmeasured` says, with its reason, as it read the mark. Line counts are kept in `oracle_calls` and `metrics_of`, so the anchors into `components.py` (206 onward) and `oracles.py` (192, 197) do not move. | `spec/logical/components.py` (`oracle_calls`), `spec/logical/oracles.py` (`metrics_of`, `metric_process`) | 17:16 (2) | as below |
| C-B5.10 | Traceability's functional `oracle_calls` calls its measures through `measured`, and `_cond` reads a `CodeFailure` as code failure, with its reason. | `spec/functional/examples/traceability.py` (`_cond`, `Office.oracle_calls`) | 17:16 (2) | as below |
| C-B5.10, C-K4.7 | Traceability, both layers compared on every port. A shortfall measure that raises ZeroDivisionError is added to the measures the comparison runs over three scripts that include the assessment and record and attest (inform only). The inform-only test gains the case: record is admitted with the warning `("code failure", "shortfall")` and its reason, and the evidence is written. An elementwise rule on record refuses it as `("rule check", ("code failure",), ("shortfall",))`. | `tests/logical/test_logical_example_traceability.py` | 17:16 (2) | red on `dev` (`0476d6c43`): 5 cases fail with `ZeroDivisionError: division by zero` raised out of the resolution; green here |

Targeted tests run green here: the logical and functional traceability, eligibility and letters example tests, `test_logical_components.py`, `test_logical_example_game.py`, `test_logical_oracle_answer.py`, the FA-1 expected-metric and invariants tests, `test_contract_shapes.py`, `test_logical_records.py`, and `tests/scripts/test_examples_anchors.py`.

## Not done: into a next unit

| Item | Size | Note |
|---|---|---|
| K1, part two: eligibility and letters call their measures through `measured`, and each `_cond` reads a `CodeFailure` (letters' also the mark, which it did not read before) | spec about 13 added, tests 2 added (a raising measure in each comparison test's measures, run under the elementwise or default rules and under inform only) | Built and green with part one, then cut. Held as a patch: `/private/tmp/claude-501/s/150571196949/scratchpad/u4k-k1-part-b.patch`. Until it lands, a raising measure in those two examples gives code failure in the logical layer and still raises in the functional one. No test or example drives one there |
| The game example | — | Its functional `oracle_calls` calls its measures on the whole belief, not per metric, and reads no mark, so it does not call measures the same way. Its logical board goes through `components.oracle_calls`, so a measure that raises there now gives code failure in the logical layer. No test drives it. Left as it is, for the ACE |
| K2: Log's rerun over stored evidence that is not a mapping | spec about 2, tests about 3 | Redirected by the ACE (17:16 (3)): the rerun never under-reports. Proposed reading: the Log payload `{"rerun": (...)}` is a tuple of requirement ids and has no place to say cannot be determined, so `changed` lists every requirement of the record as possibly changed (`if not isinstance(evidence, Mapping): return tuple(sorted(reqs))`). The logical rerun imports the functional `changed`, so one line covers both layers. The `outdated` guard also calls `changed`, but since WP31-U4i a misshapen evidence record makes it cannot be determined before the condition runs. If it were reached it would read as outdated, which is the safe side. Test: a comparison with x₀ `("c1", "evidence"): (None, 1)` and the script `[(a_y, MOVED), a_y]`, parametrizing the existing stored-evidence comparison |
| K3: parametrize the stored-evidence functional test over None, [1] and "x" | about 4 | |
| K4: the logical `unknown`'s body becomes `return ex.unknown_input(inputs)` | 3 added, 3 removed | After part one, `oracles.unknown` has no caller in `spec/`. K4 keeps it, as the brief asks, so that no anchor moves. Removing it would move the two anchors into `oracles.py` up by six lines. For the ACE |
| K5: the eligibility metric test asserts kinds, names and reasons | 5 added, 1 removed | |
| K6: eligibility's `_cond` docstring | 2 added, 1 removed | Part two rewrites `_cond`, so K6 goes with it (the held patch has it) |
| K7: `Ruling`'s docstring, rewrapped | 6 added, 6 removed | |
| K8: the board's handler parameter | 1 to 2 | |
| `UnknownFact`'s docstring: a misshapen metric input is carried as the mark (17:16 (1)) | about 2 | Named by the 17:16 row, not in the brief |

## Judgement calls

| Call | Reason |
|---|---|
| A `CodeFailure` value is carried in the raw output, as the mark is | It is the path WP31-U4g's metric reading already takes, with no new port, and the expected-metric execute reads it with no change. The stale test is unaffected: an estimate with no value carries no reads into the decision, as since the inform-only change. |
| `measured` lives in the functional `base.py` and both layers call it | The functional examples need it too, and the logical layer already reads the mark through `ex`. One definition keeps the reason string the same on every port. |
| The mark is tested before the `try`, so only the measure's own fault is caught | A fault in reading the inputs is the spec's, not the measure's code failure. |
| `Exception` is caught, not `BaseException` | This matches the coupling's code failure in `components.py` (`ask`). |
| The reason is "the measure raised <type>: <message>" | The brief asks for the exception as the reason. The coupling's reason names the type only ("what answers raised <type>"). The message is kept here because a measure's fault is the game's code, and the message says what failed. |
| K1 is cut into two parts, the logical layer and traceability first | The whole came to 75 against the cap of 60. This follows WP31-U4g's and U4h's cut, logical first, and part one's tests compare the layers only on traceability. |
| The expected-metric execute's raising measure has no test of its own | It takes the same `measured` call. Its candidate row then shows a code-failure refusal through `metrics_of`. This was left out to stay within the cap. |

No private source opened.
