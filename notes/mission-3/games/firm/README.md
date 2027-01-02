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

The tests, `uv run --frozen pytest notes/mission-3/games/firm/level1/tests -v`, run on Fri 01 Jan 2027 at 19:36, whole from collection:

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

============================== 19 passed in 0.08s ==============================
```


## Level 2: pragmatic

[`level2/firm2.py`](level2/firm2.py) adds to level 1 without editing it: it imports level 1's roster and work list and puts them in emulated practice records, the firm's system of record. The core, all shown by named tests:
- A partner assigns from above: only the partner role is granted `assign` (C-K1), so staff are refused for the role.
- The records keep who holds an item (`assignee`) and each person's committed hours. They derive `staff`: qualifications, capacity and free hours. `qualified` and `has_capacity` are MUST guards over what the records say, and a name the records do not list cannot be determined, with the reason.
- Roles: partner, staff and reviewer. Staff deliver; a reviewer accepts, with a note, or returns. `self_review` refuses a reviewer named as the assignee.
- The utilisation metric (committed hours over capacity, the whole firm, assessed by a partner) and the one record (each decision goes to the `firm record` ledger store, with the move and its note).
- An outside change to the records between check and write leaves the move stale, and the records win (C-B1).

The command, from the repository's root:

```sh
PYTHONPATH=spec:tests uv run --frozen python notes/mission-3/games/firm/level2/firm2.py
```

Its output, whole, run on Fri 01 Jan 2027 at 21:00, in level 1's words:

```text
ann opens w1: admitted and applied
ann opens w2: admitted and applied
ann opens w3: admitted and applied
ann assigns w1 to ben: admitted and applied
ann assigns w2 to ben: refused (not admissible: qualified)
ann assigns w3 to ben: refused (not admissible: has_capacity)
ben assigns w3 to ben: refused (not permissible to the role: assign)
ann assigns w2 to cal: admitted and applied
ben delivers w1: admitted and applied
cal accepts w1 naming ben: refused (not admissible: self_review)
cal accepts w1: admitted and applied
ann assigns w3 as ben books 10h: admitted and stale
ann assesses: admitted and applied; utilisation 0.30
free hours: {'ann': 10.0, 'ben': 20.0, 'cal': 12.0}
stages: {'w1': 'accepted', 'w2': 'assigned', 'w3': 'open'}
the firm record: 13 entries
```

The tests, `uv run --frozen pytest notes/mission-3/games/firm/level2/tests -v`, run on Fri 01 Jan 2027 at 21:11, whole from collection:

```text
collecting ... collected 31 items

notes/mission-3/games/firm/level2/tests/test_firm_level2.py::test_a_partner_assigns_within_qualifications_and_capacity_and_the_records_commit_it PASSED [  3%]
notes/mission-3/games/firm/level2/tests/test_firm_level2.py::test_an_assignment_past_the_assignees_qualifications_is_refused PASSED [  6%]
notes/mission-3/games/firm/level2/tests/test_firm_level2.py::test_an_assignment_past_the_free_hours_in_the_records_is_refused PASSED [  9%]
notes/mission-3/games/firm/level2/tests/test_firm_level2.py::test_staff_cannot_assign_partners_assign_from_above PASSED [ 12%]
notes/mission-3/games/firm/level2/tests/test_firm_level2.py::test_an_assignee_the_records_do_not_list_cannot_be_determined_and_the_refusal_says_why PASSED [ 16%]
notes/mission-3/games/firm/level2/tests/test_firm_level2.py::test_accepting_gives_the_hours_back_and_the_note_rides_in_the_firm_record PASSED [ 19%]
notes/mission-3/games/firm/level2/tests/test_firm_level2.py::test_a_reviewer_named_as_the_assignee_is_refused_and_the_work_can_be_returned PASSED [ 22%]
notes/mission-3/games/firm/level2/tests/test_firm_level2.py::test_gap_the_assignee_can_accept_their_own_work_by_naming_another_reviewer PASSED [ 25%]
notes/mission-3/games/firm/level2/tests/test_firm_level2.py::test_gap_a_staff_member_other_than_the_assignee_can_deliver PASSED [ 29%]
notes/mission-3/games/firm/level2/tests/test_firm_level2.py::test_an_outside_change_between_check_and_write_leaves_the_move_stale_and_the_records_win PASSED [ 32%]
notes/mission-3/games/firm/level2/tests/test_firm_level2.py::test_a_malformed_value_in_the_records_is_refused_never_a_crash PASSED [ 35%]
notes/mission-3/games/firm/level2/tests/test_firm_level2.py::test_a_malformed_assignee_or_roster_value_in_the_records_is_never_a_crash PASSED [ 38%]
notes/mission-3/games/firm/level2/tests/test_firm_level2.py::test_an_assignment_that_fills_the_free_hours_exactly_is_admitted PASSED [ 41%]
notes/mission-3/games/firm/level2/tests/test_firm_level2.py::test_a_partner_assesses_utilisation_from_the_records_and_staff_cannot PASSED [ 45%]
notes/mission-3/games/firm/level2/tests/test_firm_level2.py::test_level_2_opens_level_1s_work_list_and_reads_level_1s_roster PASSED [ 48%]
notes/mission-3/games/firm/level2/tests/test_firm_level2.py::test_a_bad_request_is_refused_never_a_crash[ann-open_item-w1-params0-malformed] PASSED [ 51%]
notes/mission-3/games/firm/level2/tests/test_firm_level2.py::test_a_bad_request_is_refused_never_a_crash[ann-open_item-w1-params1-malformed] PASSED [ 54%]
notes/mission-3/games/firm/level2/tests/test_firm_level2.py::test_a_bad_request_is_refused_never_a_crash[ann-open_item-w1-params2-malformed] PASSED [ 58%]
notes/mission-3/games/firm/level2/tests/test_firm_level2.py::test_a_bad_request_is_refused_never_a_crash[ann-open_item-w1-params3-malformed] PASSED [ 61%]
notes/mission-3/games/firm/level2/tests/test_firm_level2.py::test_a_bad_request_is_refused_never_a_crash[ann-open_item-w1-params4-malformed] PASSED [ 64%]
notes/mission-3/games/firm/level2/tests/test_firm_level2.py::test_a_bad_request_is_refused_never_a_crash[ann-open_item-w1-params5-malformed] PASSED [ 67%]
notes/mission-3/games/firm/level2/tests/test_firm_level2.py::test_a_bad_request_is_refused_never_a_crash[ann-assign-w2-params6-malformed] PASSED [ 70%]
notes/mission-3/games/firm/level2/tests/test_firm_level2.py::test_a_bad_request_is_refused_never_a_crash[ann-assign-w2-params7-malformed] PASSED [ 74%]
notes/mission-3/games/firm/level2/tests/test_firm_level2.py::test_a_bad_request_is_refused_never_a_crash[ann-assign-case8-params8-malformed] PASSED [ 77%]
notes/mission-3/games/firm/level2/tests/test_firm_level2.py::test_a_bad_request_is_refused_never_a_crash[cal-accept-w2-params9-malformed] PASSED [ 80%]
notes/mission-3/games/firm/level2/tests/test_firm_level2.py::test_a_bad_request_is_refused_never_a_crash[ann-return-w2-params10-malformed] PASSED [ 83%]
notes/mission-3/games/firm/level2/tests/test_firm_level2.py::test_a_bad_request_is_refused_never_a_crash[ann-bill-w2-params11-undeclared action] PASSED [ 87%]
notes/mission-3/games/firm/level2/tests/test_firm_level2.py::test_a_bad_request_is_refused_never_a_crash[ann-assign-w9-params12-case not held] PASSED [ 90%]
notes/mission-3/games/firm/level2/tests/test_firm_level2.py::test_a_bad_request_is_refused_never_a_crash[ann-deliver-w2-params13-not permissible] PASSED [ 93%]
notes/mission-3/games/firm/level2/tests/test_firm_level2.py::test_a_bad_request_is_refused_never_a_crash[zed-assign-w2-params14-credential not verified] PASSED [ 96%]
notes/mission-3/games/firm/level2/tests/test_firm_level2.py::test_the_one_command_prints_the_core PASSED [100%]

============================== 31 passed in 0.14s ==============================
```

**What level 2 leaves out, and why (R-11).**
- **The actor in a guard.** C-P2.6 now lets a guard read the actor's subject (his ruling on WP40-T1), but `spec/`'s guard does not see it yet (base defect 18). So `self_review` reads the reviewer the caller names, and "only the assignee delivers" is not said. The two `gap` tests show both; each turns by adding one guard once `spec/` follows. The records keep the assignee as the authority's subject, so no data changes then.
- **Overrides with reasons and granted scopes** (the 16:50 row's fifth concept). C-P5 has no delegation (C-P5.5), and no field records why a SHOULD was passed.
- **The playbook, couplings and response paths** are level 3's (G3). So are billing, deadlines with a cost of inaction, licences and the conflict check (the spike's H2 to H5), and money and relationships (fees, engagements, clients, outside authorities): level 2 needs none of them to answer who can take which work.
- **The slow loop.** Recalibrating utilisation, and changing the roster or the rules, are revisions outside play.

**The level's change (R-11).** One game file of 305 lines and a test folder of 166 (a conftest, and 17 tests run as 31 cases); no line of level 1 edited (`git diff --stat` against level 1 shows only `level2/` and this README). Level 1's stage per person (`with ben`) is replaced, not extended: with the practice records the holder is a fact, and capacity is read from the records' derived `staff`, since a metric binds domain kinds and names no stage (C-K3.1, C-K3.3). The reply's line is written again in level 2 (8 lines), since level 1 keeps it inside `rig()`.
