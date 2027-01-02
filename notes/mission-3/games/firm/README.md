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

## Level 3: exhaustive

[`level3/firm3.py`](level3/firm3.py) adds to level 2 without editing it or level 1. It takes level 2's declaration and replaces two actions (`open_item`, `assign`), adds two (`release`, `bill`) and keeps the rest and all three of level 2's conditions. It draws on the spike's sources:
- **Money and relationships.** Each item carries its engagement: the client, the parties adverse to it and the hourly rate, the fee basis. One engagement per item is the designer's choice: a guard reads its own move's case only (base defect 15), so an engagement on a case of its own could not be read by an item's guards.
- **The conflict check (H5)** is a coupling (C-K7). It answers `conflict_free`, a MUST on `open_item`, over the move's client and parties and over the firm's matters, which the records derive on every item. An opening for a party adverse to a client, or against a client, is refused. Matters that cannot be read give cannot be determined, which refuses the opening.
- **Licences (H4)** are read from a second system of record, the licensing board, through a sensor of their own. `licensed` is a MUST on `assign`: sealed work goes only to a person the board lists as active.
- **Deadlines (H3) and the cost of inaction.** The records keep the calendar's date. A second metric, `inaction`, weights each open or assigned item's hours by how near its deadline is, rising over 14 days and doubled once the deadline has passed (the designer's weights).
- **Billing (H2).** `bill` is a partner's move on an accepted item, a MUST on time recorded in the records (`billable`). It sends a line (time recorded at the item's rate) to the emulated e-billing intake, and the intake's receipt becomes the item's `invoice`. If the intake is down, no receipt is invented and the move stays queued (C-B1.14).
- **Playbook and response path.** The staffing and deadline plays are restored from `a7796a41f`, and a third play says what to do inside the deadline band (C-P6). The band is a SHOULD NOT on `assign` (`near_deadline`, within three days). The response inside the game is `release`: a partner takes an assigned item back to open, and its hours are given back. The listing shows the plays to a partner and none to staff.
- **An override with its reason.** `suits_level` (S20's grinders and finders) is a SHOULD on `assign`. A partner can pass it with a `reason`, which rides in the firm record with the move.
- **Reconciliation (the spike's question 6).** The records derive committed hours from the items on every read, so no running total can drift. An estimate corrected in the records is read at once. Hours that are not a finite amount make capacity cannot be determined until the item is accepted, which gives its hours back.
- **Sequencing (question 5): the base filling, with no sequencing rule declared.** Two partners assigning the same last free hours are played in arrival order, so the second is refused for capacity. Where the first write lands between the second's check and its write, the second is stale and the records win (C-B1.2). The hours are never committed twice, so no node is needed.

The command, from the repository's root:

```sh
PYTHONPATH=spec:tests uv run --frozen python notes/mission-3/games/firm/level3/firm3.py
```

Its output, whole, run on Fri 01 Jan 2027 at 22:47 (unchanged by round A):

```text
ann opens w1: admitted and applied
ann opens w2: admitted and applied
ann opens w3: admitted and applied
ann opens w4 for bolt: refused (not admissible: conflict_free)
ann assigns w1 to ben: admitted and applied
ann assigns w2 to ben: refused (not admissible: qualified, licensed)
ann assigns w3 to ben: refused (not admissible: has_capacity)
ben assigns w3 to ben: refused (not permissible to the role: assign)
dan assigns w2 to cal: admitted and applied
ben delivers w1: admitted and applied
cal accepts w1, 14h recorded: admitted and applied
ann bills w1; the calendar moves to 27 Jan: admitted and applied
ann assigns w3 to ben, due in 2 days: admitted with a warning (not met: near_deadline) and applied
ann releases w3: admitted and applied
ann assesses: admitted and applied; utilisation 0.13, cost of inaction 37.43 hours
free hours: {'ann': 10.0, 'ben': 30.0, 'cal': 12.0}
stages: {'w1': 'billed', 'w2': 'assigned', 'w3': 'open', 'w4': None}
invoice w1: {'status': 'posted', 'number': 1, 'total': 2100.0}
the firm record: 15 entries
```

The tests, `uv run --frozen pytest notes/mission-3/games/firm/level3/tests -v`, run on Fri 01 Jan 2027 at 23:17 after round B, whole from collection:

```text
collecting ... collected 42 items

notes/mission-3/games/firm/level3/tests/test_firm_level3.py::test_the_core_holds_at_level_3 PASSED [  2%]
notes/mission-3/games/firm/level3/tests/test_firm_level3.py::test_the_conflict_check_refuses_an_opening_for_a_party_adverse_to_a_client PASSED [  4%]
notes/mission-3/games/firm/level3/tests/test_firm_level3.py::test_matters_not_sets_of_names_cannot_be_determined_never_a_substring_match[matters0] PASSED [  7%]
notes/mission-3/games/firm/level3/tests/test_firm_level3.py::test_matters_not_sets_of_names_cannot_be_determined_never_a_substring_match[matters1] PASSED [  9%]
notes/mission-3/games/firm/level3/tests/test_firm_level3.py::test_the_conflict_check_with_the_matters_unreadable_refuses_never_a_crash PASSED [ 11%]
notes/mission-3/games/firm/level3/tests/test_firm_level3.py::test_sealed_work_needs_an_active_licence_on_the_boards_record PASSED [ 14%]
notes/mission-3/games/firm/level3/tests/test_firm_level3.py::test_a_malformed_licence_status_cannot_be_determined[None] PASSED [ 16%]
notes/mission-3/games/firm/level3/tests/test_firm_level3.py::test_a_malformed_licence_status_cannot_be_determined[status1] PASSED [ 19%]
notes/mission-3/games/firm/level3/tests/test_firm_level3.py::test_a_licence_suspended_between_check_and_write_leaves_the_move_stale PASSED [ 21%]
notes/mission-3/games/firm/level3/tests/test_firm_level3.py::test_a_senior_on_routine_work_warns_and_the_override_reason_rides_in_the_firm_record PASSED [ 23%]
notes/mission-3/games/firm/level3/tests/test_firm_level3.py::test_an_item_due_inside_the_band_warns_and_a_partner_releases_it_to_reassign PASSED [ 26%]
notes/mission-3/games/firm/level3/tests/test_firm_level3.py::test_the_band_holds_three_days_and_no_more[2027-01-12-True] PASSED [ 28%]
notes/mission-3/games/firm/level3/tests/test_firm_level3.py::test_the_band_holds_three_days_and_no_more[2027-01-11-False] PASSED [ 30%]
notes/mission-3/games/firm/level3/tests/test_firm_level3.py::test_the_playbook_gives_a_partner_the_staffing_and_deadline_plays_and_staff_none PASSED [ 33%]
notes/mission-3/games/firm/level3/tests/test_firm_level3.py::test_the_cost_of_inaction_rises_as_deadlines_near_and_falls_due_when_one_passes PASSED [ 35%]
notes/mission-3/games/firm/level3/tests/test_firm_level3.py::test_a_delivered_item_costs_nothing_and_a_deadline_due_today_is_not_yet_doubled PASSED [ 38%]
notes/mission-3/games/firm/level3/tests/test_firm_level3.py::test_billing_posts_the_time_recorded_at_the_items_rate_and_closes_the_item PASSED [ 40%]
notes/mission-3/games/firm/level3/tests/test_firm_level3.py::test_billing_with_no_time_recorded_cannot_be_determined PASSED [ 42%]
notes/mission-3/games/firm/level3/tests/test_firm_level3.py::test_billing_zero_time_is_not_admissible PASSED [ 45%]
notes/mission-3/games/firm/level3/tests/test_firm_level3.py::test_billing_needs_a_finite_time_and_rate[entry0] PASSED [ 47%]
notes/mission-3/games/firm/level3/tests/test_firm_level3.py::test_billing_needs_a_finite_time_and_rate[entry1] PASSED [ 50%]
notes/mission-3/games/firm/level3/tests/test_firm_level3.py::test_billing_needs_a_finite_time_and_rate[entry2] PASSED [ 52%]
notes/mission-3/games/firm/level3/tests/test_firm_level3.py::test_billing_needs_a_finite_time_and_rate[entry3] PASSED [ 54%]
notes/mission-3/games/firm/level3/tests/test_firm_level3.py::test_assigned_hours_not_a_finite_amount_make_capacity_cannot_be_determined[-5.0] PASSED [ 57%]
notes/mission-3/games/firm/level3/tests/test_firm_level3.py::test_assigned_hours_not_a_finite_amount_make_capacity_cannot_be_determined[nan] PASSED [ 59%]
notes/mission-3/games/firm/level3/tests/test_firm_level3.py::test_assigned_hours_not_a_finite_amount_make_capacity_cannot_be_determined[inf] PASSED [ 61%]
notes/mission-3/games/firm/level3/tests/test_firm_level3.py::test_assigned_hours_not_a_finite_amount_make_capacity_cannot_be_determined[10000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000] PASSED [ 64%]
notes/mission-3/games/firm/level3/tests/test_firm_level3.py::test_billing_while_the_intake_is_down_leaves_the_move_queued_and_invents_no_receipt PASSED [ 66%]
notes/mission-3/games/firm/level3/tests/test_firm_level3.py::test_two_partners_on_the_last_free_hours_one_is_refused_or_stale_never_both PASSED [ 69%]
notes/mission-3/games/firm/level3/tests/test_firm_level3.py::test_committed_hours_reconcile_to_the_records_on_every_read PASSED [ 71%]
notes/mission-3/games/firm/level3/tests/test_firm_level3.py::test_gap_the_assignee_can_accept_their_own_work_by_naming_another_reviewer PASSED [ 73%]
notes/mission-3/games/firm/level3/tests/test_firm_level3.py::test_gap_a_staff_member_other_than_the_assignee_can_deliver PASSED [ 76%]
notes/mission-3/games/firm/level3/tests/test_firm_level3.py::test_a_bad_request_is_refused_never_a_crash[ann-open_item-w4-params0-malformed] PASSED [ 78%]
notes/mission-3/games/firm/level3/tests/test_firm_level3.py::test_a_bad_request_is_refused_never_a_crash[ann-open_item-w4-params1-malformed] PASSED [ 80%]
notes/mission-3/games/firm/level3/tests/test_firm_level3.py::test_a_bad_request_is_refused_never_a_crash[ann-open_item-w4-params2-malformed] PASSED [ 83%]
notes/mission-3/games/firm/level3/tests/test_firm_level3.py::test_a_bad_request_is_refused_never_a_crash[ann-open_item-w4-params3-malformed] PASSED [ 85%]
notes/mission-3/games/firm/level3/tests/test_firm_level3.py::test_a_bad_request_is_refused_never_a_crash[ann-open_item-w4-params4-malformed] PASSED [ 88%]
notes/mission-3/games/firm/level3/tests/test_firm_level3.py::test_a_bad_request_is_refused_never_a_crash[ann-assign-w1-params5-malformed] PASSED [ 90%]
notes/mission-3/games/firm/level3/tests/test_firm_level3.py::test_a_bad_request_is_refused_never_a_crash[ann-bill-w1-params6-malformed] PASSED [ 92%]
notes/mission-3/games/firm/level3/tests/test_firm_level3.py::test_a_bad_request_is_refused_never_a_crash[ann-release-w1-params7-not permissible] PASSED [ 95%]
notes/mission-3/games/firm/level3/tests/test_firm_level3.py::test_a_bad_request_is_refused_never_a_crash[ben-bill-w1-params8-not permissible] PASSED [ 97%]
notes/mission-3/games/firm/level3/tests/test_firm_level3.py::test_the_one_command_prints_level_3 PASSED [100%]

============================== 42 passed in 0.65s ==============================
```

**What level 3 still leaves out, and why (R-11).**
- **The two actor guards and granted scopes.** These are as at level 2: the guard does not see the actor until `spec/` follows C-P2.6 0.9 (base defect 18), so the two `gap` tests are carried. C-P5 has no delegation (C-P5.5), so an agent's granted scope cannot be said as a grant.
- **Realisation and collection** (S13). The intake's receipt gives posting only, and no hookup reads payment.
- **The intake's numbered posting errors** (S16). A declined posting could come back as a late receipt (C-B5.27), and its error number could be a billing record that a sensor reads. Neither is built, since the `billable` guard and the computed total leave no such error reachable here.
- **Acceptance criteria.** The sketch's MUST that criteria be named needs criteria per engagement, which none of the spike's hookups holds; the reviewer's note carries the judgement instead (the 16:50 row's third concept).
- **A MUST that each line is within the fee basis.** The only fee basis here is one hourly rate per item, so every line is at that rate by construction. Fixed, contingent and blended fees are left out.
- **The deadlines-met and leverage measures.** Deadlines met counts a period's outcomes, which needs a windowed measure. Leverage is the roster's mix, which only the slow loop changes.
- **Time recorded against committed hours** (question 6's second half; F7). Both are read from the records, which win; no source says what play should do when they disagree.
- **Outside help** (question 2). The staffing literature buys outside people when no one qualified has the hours (S26). Here the refusal R-4 requires stands, and the records hold no outside person.
- **A potential.** C-P3.8 allows one but does not require it. The firm's two metrics pull against each other, and the sources keep them apart, as a scorecard with judgement beside it (S21; the 16:50 row's third concept).
- **The client as a player** (question 7). Acceptance stays the reviewer's move.
- **The sketch's list kept simple**: partners' pay, up-or-out, several offices and trust accounting.
- **The slow loop.** Recalibrating the metrics and changing the roster, the matters or the rules are revisions outside play.

**The level's change (R-11).** One game file of 366 lines and a test folder of 255 (a conftest, and 25 tests run as 42 cases). No line of level 1 or level 2 is edited. `git diff --stat` of the three levels against the merge base, after round B:

```text
 notes/mission-3/games/firm/level3/firm3.py         | 366 +++++++++++++++++++++
 .../mission-3/games/firm/level3/tests/conftest.py  |   9 +
 .../games/firm/level3/tests/test_firm_level3.py    | 246 ++++++++++++++
 3 files changed, 621 insertions(+)
```

Level 2's lifecycle is extended, not replaced: its `tau` still maps four actions. The game rewrites level 2's `Firm.__init__` (binding two sensors, the intake and two metrics) and its `identify` (a second partner's credential), since level 2 holds both inline.
