# The firm

This is a phase 3 design test of the contracts (WP40), not one of phase 5's examples (R-18). It is a small professional services firm, at heart a project-management case. People have qualifications and capacity, work items need qualifications and carry deadlines, and work is assigned from above. The research is in [`spike.md`](spike.md). The game is built in three levels, the ACE's plan for WP40: simplistic, pragmatic and exhaustive. Each level adds to the one below.

## Level 1: simplistic

[`level1/firm.py`](level1/firm.py) is a bare game in one file: the world model and the rules, played on the base alone. A work item is a case, and it is assigned to a person on the roster.
- The game refuses an assignment past that person's qualifications (`qualified`) or free hours (`has_capacity`). Both are MUST guards.
- Completing an item frees its hours.
- The roster and the work list are the game's own fixed facts.
- Who holds an item is its stage (`with ben`).

Partners-only assignment, the practice records, metrics and the one record are level 2's. [`level1/DEPLOY.md`](level1/DEPLOY.md) records the game deployed from an empty folder.

The command, from the repository's root:

```sh
PYTHONPATH=spec:tests uv run --frozen python notes/mission-3/games/firm/level1/firm.py
```

Its output, whole, run on Fri 01 Jan 2027 at 19:27 after WP40-L1b. Each line says the base's decision, its first reason (a kind and what it names), and how the move ended (applied here), then the item's stage:

```text
ann assigns w1 to ben: admitted and applied; w1 is with ben
ann assigns w2 to ben: refused (not admissible: qualified); w2 is unassigned
ann assigns w3 to ben: refused (not admissible: has_capacity); w3 is unassigned
ann assigns w2 to cal: admitted and applied; w2 is with cal
ben completes w1: admitted and applied; w1 is done
ann assigns w3 to ben: admitted and applied; w3 is with ben
```

The tests, `uv run --frozen pytest notes/mission-3/games/firm/level1/tests -v`, run on Fri 01 Jan 2027 at 19:27, whole from collection:

```text
collecting ... collected 19 items

notes/mission-3/games/firm/level1/tests/test_firm_level1.py::test_an_assignment_within_qualifications_and_capacity_is_admitted PASSED [  5%]
notes/mission-3/games/firm/level1/tests/test_firm_level1.py::test_an_assignment_past_the_assignees_qualifications_is_refused PASSED [ 10%]
notes/mission-3/games/firm/level1/tests/test_firm_level1.py::test_an_assignment_past_the_assignees_free_capacity_is_refused PASSED [ 15%]
notes/mission-3/games/firm/level1/tests/test_firm_level1.py::test_completing_an_item_frees_its_hours PASSED [ 21%]
notes/mission-3/games/firm/level1/tests/test_firm_level1.py::test_an_item_with_someone_or_done_cannot_be_assigned_again PASSED [ 26%]
notes/mission-3/games/firm/level1/tests/test_firm_level1.py::test_at_level_1_anyone_may_assign_partners_only_is_level_2s PASSED [ 31%]
notes/mission-3/games/firm/level1/tests/test_firm_level1.py::test_a_bad_request_is_refused_never_a_crash[tok-ann-assign-w1-params0-malformed draft] PASSED [ 36%]
notes/mission-3/games/firm/level1/tests/test_firm_level1.py::test_a_bad_request_is_refused_never_a_crash[tok-ann-assign-w1-params1-malformed draft] PASSED [ 42%]
notes/mission-3/games/firm/level1/tests/test_firm_level1.py::test_a_bad_request_is_refused_never_a_crash[tok-ann-assign-w1-params2-malformed draft] PASSED [ 47%]
notes/mission-3/games/firm/level1/tests/test_firm_level1.py::test_a_bad_request_is_refused_never_a_crash[tok-ann-assign-w1-params3-malformed draft] PASSED [ 52%]
notes/mission-3/games/firm/level1/tests/test_firm_level1.py::test_a_bad_request_is_refused_never_a_crash[tok-ann-bill-w1-params4-undeclared action] PASSED [ 57%]
notes/mission-3/games/firm/level1/tests/test_firm_level1.py::test_a_bad_request_is_refused_never_a_crash[tok-ann-assign-w9-params5-case not held] PASSED [ 63%]
notes/mission-3/games/firm/level1/tests/test_firm_level1.py::test_a_bad_request_is_refused_never_a_crash[tok-ann-assign-item6-params6-malformed draft] PASSED [ 68%]
notes/mission-3/games/firm/level1/tests/test_firm_level1.py::test_a_bad_request_is_refused_never_a_crash[tok-ann-complete-w1-params7-not afforded] PASSED [ 73%]
notes/mission-3/games/firm/level1/tests/test_firm_level1.py::test_a_bad_request_is_refused_never_a_crash[tok-zed-assign-w1-params8-card not known] PASSED [ 78%]
notes/mission-3/games/firm/level1/tests/test_firm_level1.py::test_the_line_says_how_the_move_ended_and_with_no_result_the_decision_alone PASSED [ 84%]
notes/mission-3/games/firm/level1/tests/test_firm_level1.py::test_a_refusal_with_no_reason_says_refused_not_a_crash PASSED [ 89%]
notes/mission-3/games/firm/level1/tests/test_firm_level1.py::test_an_item_given_as_a_list_is_refused_with_no_stage_to_show PASSED [ 94%]
notes/mission-3/games/firm/level1/tests/test_firm_level1.py::test_the_one_command_prints_the_core PASSED [100%]

============================== 19 passed in 0.07s ==============================
```
