# WP31-U4d: trace of the example sensors' absent records

Defect 1 of WP31-U4b, second part: the Mission 2 example sensors under `spec/functional/examples/` no longer give an absent record as None with token 0. Where the system of record's "no record" has a domain meaning, the sensor's declared procedure gives that domain value; every other absent record is the unknown mark (`UnknownFact`, `spec/functional/base.py`), a true unknown. Basis: the ACE's call of Thu 31 Dec 2026, 15:48 in `work-packages/WP31-decisions.md` (absence with a meaning is the sensor's to state; replacing the reading of 15:22 (2)), with the rows of 15:22 (1) (the mark's form) and 11:44 (an unknown fact). Contracts: C-P2.6, C-K2.3. Built Thu 31 Dec 2026, 15:53 to 16:02. The work came to about 90 added hand lines against the cap of 60, so it is committed in two: the first commit (sensing, traceability and the shared reader, 56 added lines) is the unit; the eligibility rows below are the second commit, the split, for its own review.

## One row per sensor

| Sensor | Absent record | Read as | Meaning stated |
|---|---|---|---|
| sensing (`Post.observation`) | `reading_a`, `reading_b`, `accepted` | the mark, token 0 | none: a sensor that gave no reading, or no accepted value, is a true unknown, so a guard on it cannot be determined with the mark's reason |
| traceability (`Office.observation`) | `requirements` | the empty mapping, token 0 | no requirements record is no requirements; `all_evidenced` reads "no requirements" as not evidenced, so the pinned verdict (not admissible) holds |
| traceability (`Office.observation`) | `evidence` | the empty mapping, token 0 | no evidence recorded is empty evidence |
| eligibility (`Board.observation`) | `draft`, `released`, `cases` | none, none, the empty mapping, token 0 | no draft (the value x_0 holds for it), no released version, no applicants: under each, `changed` finds no change |
| eligibility (`Board.observation`) | `changed` and any other | the mark, token 0 | none: a `changed` the systems of record never derived is a true unknown, so `changes_something` cannot be determined with the mark's reason |

## Changes

| Change | Where | Basis |
|---|---|---|
| `unknown_reason`: the reason of the first fact, in sorted order, whose reading is the mark. A state check reads it before a condition runs, as `_read_value` does in the logical layer, so no condition tests for the mark. Placed at the end of the module so that no anchor into it moves; the mark's docstring loses the 15:22 (2) clause | `spec/functional/base.py` | 15:48 (1); C-P2.6 |
| The sensing sensor gives the mark; its state check reads the mark as cannot be determined, with the reason in the ruling's `reasons`, as the logical state check gives it | `spec/functional/examples/sensing.py` | 15:48 (1); C-K2.3 |
| The traceability sensor gives `NO_RECORD`'s empty mappings; `_both`, `changed`, `all_evidenced`, `untraced` and `shortfall` lose their None tests (`or {}`, `is not None`) | `spec/functional/examples/traceability.py` | 15:48 (1) |
| The logical traceability conditions and `rerun` lose the same None tests; their tests of a read missing from the observation (`req is None`) stay, since that is a fact not read, not a record's absence | `spec/logical/examples/traceability.py` | 15:48 (1) |
| The eligibility sensor gives `NO_RECORD`'s values or the mark; its state check reads the mark as sensing's does; `changes_something` loses `r.value is None` (functional and logical) | `spec/functional/examples/eligibility.py`, `spec/logical/examples/eligibility.py` | 15:48 (1) |
| Red-first tests: a true unknown gives the mark with token 0 and its guard cannot be determined with the mark's reason (sensing, eligibility); a meaningful "no record" is read as its domain value with token 0 and the pinned verdicts hold (traceability, eligibility's case set) | `tests/functional/test_example_*.py` | 15:48 (1); C-P2.6 |

## For his design review

| Reading | Note |
|---|---|
| The ACE's reworded reading, 15:48 (1), replacing 15:22 (2): where a system of record's "holds no record" has a domain meaning (no requirements, no evidence), the example's sensor maps it, as its declared procedure, to that domain value; the unknown mark stays for true unknowns. The mark reads as cannot be determined everywhere, and no condition tests for it. | Built in WP31-U4d over the three Mission 2 example sensors. In the functional examples the state check, not the condition, reads the mark, as `_read_value` does in the logical layer. |
