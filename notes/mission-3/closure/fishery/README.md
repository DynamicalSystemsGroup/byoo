# The extended fishery

WP36's D-2 and D-3: phase 3 proof of the architecture, not the base (R-18, as `work-packages/MISSION-3-decisions.md`, Fri 01 Jan 2027, 02:21 reads it). `declaration.py` is E1a's declaration; `applied.py` is E1b's application of it through the CometBFT node (trace `work-packages/WP36-E1b-trace.md`). The harness of WP33 and WP35 (`notes/mission-3/research/reuse/roundtrip/` and its `coverage/`) is imported, not edited. K2 adds the one command for every unit and its run.

## E1b: the application through the node

Three runs, each on the cached CometBFT v0.38.17, one validator on 127.0.0.1, the node started and stopped by its own PID:

- **season**: seventeen calls by six actors on three cases through the actuator worker under (g), then a replay of the stored blocks by a fresh application whose system of record fails any read. The base is `spec/` alone; the node runs the application's rule check, which judges every rule bound to an action (C-K4.3, C-K4.7). The two calls refused at entry are F-4's known lines. The one line that differs is the last: spec/'s one inform-only rule per action admits the restock, and the application refuses it because its fourth-form rule `recovery` breaks on spec/'s estimate, a change of zero for a move whose writes come from its update (G1, E2's item);
- **rules**: on the carrier, the restock bound to two fourth-form rules, refused naming both;
- **listing**: each listing an `abci_query` from the state the last commit left, in WP35-M7d's form: a row of a write a rule binds names the metric evaluation and the rule check not evaluated, where `spec/`'s listing calls the oracle (C-B5.3, C-B5.4; the known `spec/` gap in the packet's phase 4 inputs).

The settled write's entries are credited to the call's actor, as H16 (b) reads (`work-packages/MISSION-3-decisions.md`, Fri 01 Jan 2027, 15:11): the `entries` line names the skipper who called each landing that its receipt settled.

```sh
uv run --frozen --with grpcio-tools==1.86.1 --with grpcio==1.86.1 --with protobuf==7.37.1 \
    --with websockets==17.4 python notes/mission-3/closure/fishery/applied.py
uv run --frozen --with grpcio-tools==1.86.1 --with grpcio==1.86.1 --with protobuf==7.37.1 \
    --with websockets==17.4 pytest notes/mission-3/closure/fishery/tests/test_applied.py -v
```

The run of Fri 01 Jan 2027, 17:09:27 to 17:10:07, after the review round (the copy fix in the harness, E1b on its class), pasted whole, with its exit status:

```text
sequence season, option (g), the application's rule check
call                        | base (spec/)                             | reply   | settled through the worker
                            | decision  refused by   move      n gauges | move    | decision  refused by   move      n gauges |
open_season                 | admitted  -            applied   0  40.00 | queued  | admitted  -            applied   0  40.00 | same    block 2, receipt 3
cove open_season            | admitted  -            applied   1  70.00 | queued  | admitted  -            applied   1  70.00 | same    block 4, receipt 5
tok-skipper-1 harvest 4 h1  | admitted  -            applied   2  40.00 | queued  | admitted  -            applied   2  40.00 | same    block 6, receipt 7
tok-skipper-2 cove harvest  | admitted  -            applied   3  70.00 | queued  | admitted  -            applied   3  70.00 | same    block 8, receipt 9
tok-skipper-1 close_season  | refused   close_season -         4  36.00 | -       | refused   close_season -         4  36.00 | same    block 10
tok-harbour-master cove har | admitted  -            applied   5  64.00 | queued  | admitted  -            applied   5  64.00 | same    block 11, receipt 12
tok-visitor harvest 1       | refused   harvest      -         6  36.00 | -       | refused   harvest      -         6  36.00 | same    block 13
tok-skipper-2 shoal harvest | refused   harvest/harvest -         7  25.00 | -       | refused   harvest/harvest -         7  25.00 | same    block 14
tok-scientist None a_y      | admitted  -            applied   8 overcatch=0 depletion=0 | queued  | admitted  -            applied   8 overcatch=0 depletion=0 | same    block 15, receipt 16
tok-skipper-1 harvest 9     | refused   under_quota  -         9  36.00 | -       | refused   under_quota  -         9  36.00 | same    block 17
cove close_season           | admitted  -            applied  10  62.00 | queued  | admitted  -            applied  10  62.00 | same    block 18, receipt 19
cove survey                 | admitted  -            applied  11      - | applied | admitted  -            applied  11      - | same    block 20
tok-skipper-1 harvest 1 out | admitted  -            stale    12  36.00 | queued  | admitted  -            stale    12  36.00 | same    block 21, receipt 22
None a_y                    | admitted  -            applied  13 overcatch=0 depletion=8 out | queued  | admitted  -            applied  13 overcatch=0 depletion=8 out | same    block 23, receipt 24
tok-stranger harvest 1      | refused   credential   -        14      - | -       | refused   credential   -         - refusal 8ea905<- (no case) | DIFFERS block entry known spec/ gap (F-4)
tok-down harvest 1          | refused   credential   -        15      - | -       | refused   credential   -         - refusal 189494<8ea905 (no case) | DIFFERS block entry known spec/ gap (F-4)
restock 5                   | admitted  -            applied  16  12.00 | -       | refused   recovery     -        14  12.00 | DIFFERS block 27

17 calls, 1 differ (2 the known spec/ gap, F-4)
a fresh application given the node's stored blocks:
  first run app hash 288a49820bc88a3b, 17 results, 10 ledger entries, the last 019ce91e15b63680
  replay    app hash 288a49820bc88a3b, 17 results, 10 ledger entries, the last 019ce91e15b63680
  results, ledger, app hash: same, same, same
  sensor reads: first run 126, replay 0; the replay's reads served from attachments 231, missed 0
  cursor the same: True; moves kept after settling: 0
  entries: landed bay by https://authority.test#skipper-1; landed cove by https://authority.test#skipper-2; refusal bay by https://authority.test#skipper-1; landed cove by https://authority.test#harbour-master; refusal bay by https://authority.test#visitor; refusal shoal by https://authority.test#skipper-2; refusal bay by https://authority.test#skipper-1; refusal None by None; refusal None by None; refusal bay by https://authority.test#warden

sequence rules, on the carrier, the restock bound to two fourth-form rules
call                                | base (spec/)                             | node (CometBFT v0.38.17)
                                    | decision  refused by   move      n gauges | decision  refused by   move      n gauges |
open_season                         | admitted  -            applied   0  40.00 | admitted  -            applied   0  40.00 | same    block 2 seq 0
tok-skipper-1 harvest 4             | admitted  -            applied   1  40.00 | admitted  -            applied   1  40.00 | same    block 3 seq 1
restock 5                           | admitted  -            applied   2  36.00 | refused   recovery/slow_recovery -         2  36.00 | DIFFERS block 4 seq 2

3 calls, 1 differ

sequence listing, each listing an abci_query
call                                | base (spec/)                             | node (CometBFT v0.38.17)
                                    | decision  refused by   move      n gauges | decision  refused by   move      n gauges |
open_season                         | admitted  -            applied   0  40.00 | admitted  -            applied   0  40.00 | same    block 2 seq 0
tok-skipper-1 harvest 4             | admitted  -            applied   1  40.00 | admitted  -            applied   1  40.00 | same    block 3 seq 1
list tok-skipper-1                  | actor https://authority.test#skipper-1 n 2                | actor https://authority.test#skipper-1 n 2                | same    block 3
  harvest bay                       | harvest          bay refused under_quota      -           | harvest          bay refused under_quota, not evaluated -           | DIFFERS known spec/ gap (C-B5.3; node conforms)
  restock bay                       | restock          bay refused room_to_grow     -           | restock          bay refused room_to_grow, not evaluated -           | DIFFERS known spec/ gap (C-B5.3; node conforms)
list tok-harbour-master             | actor https://authority.test#harbour-master n 2           | actor https://authority.test#harbour-master n 2           | same    block 3
  harvest bay                       | harvest          bay refused under_quota      -           | harvest          bay refused under_quota, not evaluated -           | DIFFERS known spec/ gap (C-B5.3; node conforms)
  restock bay                       | restock          bay refused room_to_grow     -           | restock          bay refused room_to_grow, not evaluated -           | DIFFERS known spec/ gap (C-B5.3; node conforms)
  close_season bay                  | close_season     bay allowed                  -           | close_season     bay allowed, not evaluated   -           | DIFFERS known spec/ gap (C-B5.3; node conforms)
  survey bay                        | survey           bay allowed                  -           | survey           bay allowed                  -           | same
  open_season cove                  | open_season      cove allowed                  -           | open_season      cove allowed, not evaluated   -           | DIFFERS known spec/ gap (C-B5.3; node conforms)
  open_season shoal                 | open_season      shoal allowed                  -           | open_season      shoal allowed, not evaluated   -           | DIFFERS known spec/ gap (C-B5.3; node conforms)
  a_y                               | a_y              -   allowed                  -           | a_y              -   allowed, not evaluated   -           | DIFFERS known spec/ gap (C-B5.3; node conforms)
list tok-scientist                  | actor https://authority.test#scientist n 2                | actor https://authority.test#scientist n 2                | same    block 3
  restock bay                       | restock          bay refused room_to_grow     -           | restock          bay refused room_to_grow, not evaluated -           | DIFFERS known spec/ gap (C-B5.3; node conforms)
  survey bay                        | survey           bay allowed                  -           | survey           bay allowed                  -           | same
  a_y                               | a_y              -   allowed                  -           | a_y              -   allowed, not evaluated   -           | DIFFERS known spec/ gap (C-B5.3; node conforms)
list tok-stranger                   | actor None n 2                                            | actor None n 2                                            | same    block 3

2 calls, 0 differ; 4 listings of 12 rows, 10 differ (10 the known spec/ gap)
exit status 0
```

The tests, the run of 17:10:07 to 17:10:49:

```text
notes/mission-3/closure/fishery/tests/test_applied.py::test_c_b4_1_the_stand_in_authority_gives_exactly_one_of_three_replies PASSED [ 16%]
notes/mission-3/closure/fishery/tests/test_applied.py::test_the_season_matches_the_base_but_for_the_rules_spec_cannot_hold PASSED [ 33%]
notes/mission-3/closure/fishery/tests/test_applied.py::test_c_k4_7_every_bound_rule_judged_and_each_broken_one_named_through_the_node PASSED [ 50%]
notes/mission-3/closure/fishery/tests/test_applied.py::test_carried_item_3_a_settled_writes_entries_name_the_calls_actor PASSED [ 66%]
notes/mission-3/closure/fishery/tests/test_applied.py::test_carried_item_4_a_restart_rebuilds_results_ledger_and_app_hash_with_no_sensor_read PASSED [ 83%]
notes/mission-3/closure/fishery/tests/test_applied.py::test_carried_item_2_the_listing_through_abci_query_conforms PASSED [100%]
============================== 6 passed in 40.22s ==============================
```

## E2: the estimate from the update, couplings and playbooks

`slots.py` (trace `work-packages/WP36-E2-trace.md`) runs three sequences on the cached CometBFT v0.38.17, one validator on 127.0.0.1, each node started and stopped by its own PID:

- **potential**, on the carrier: E1a's rules, the stock guard bound to the restock beside its fourth-form rule, judged on the estimate from the move's update, as the state check's posterior applies it (carried item 1; WP36-T1's pick D). The base is `spec/` alone, whose one inform-only rule per action admits every move. Two lines differ, each the rules': the restock of 0.5 lowers depletion by 0.5, short of the fourth form's bound of 1, so `recovery` refuses it while `stock_guard` holds; the harvest of 4 takes the bay from 17 to 13, raising depletion, so `stock_guard` refuses it while `overcatch_guard` holds. The harvest's stock reads 17.50 on the base because the base applied the restock the node refused. The restock of 5 lowers depletion by 5 and is admitted by both rules; on `spec/`'s estimate the fourth form refuses it (G1, `test_g1_spec_s_estimate_gives_an_update_move_no_change`, in process);
- **coupled**, on the carrier: two couplings in the slot, `spec/` on both sides, so no line differs. The last column shows each warning of an admitted move;
- **plays**, each listing an `abci_query` in WP35-M7d's form, the playbook's six plays numbered P1 to P6 in declared order. The rows that differ are the known `spec/` gap of E1b's listing; the plays agree on every row.

```sh
uv run --frozen --with grpcio-tools==1.86.1 --with grpcio==1.86.1 --with protobuf==7.37.1 \
    --with websockets==17.4 python notes/mission-3/closure/fishery/slots.py
uv run --frozen --with grpcio-tools==1.86.1 --with grpcio==1.86.1 --with protobuf==7.37.1 \
    --with websockets==17.4 pytest notes/mission-3/closure/fishery/tests/test_slots.py -v
```

The run of Fri 01 Jan 2027, 18:09:32 to 18:09:57, after the review round (E2b), pasted whole, with its exit status:

```text
sequence potential, on the carrier: the rules on the estimate from the move's update
call                                | base (spec/)                             | node (CometBFT v0.38.17)
                                    | decision  refused by   move      n gauges | decision  refused by   move      n gauges |
open_season                         | admitted  -            applied   0  40.00 | admitted  -            applied   0  40.00 | same    block 2 seq 0
None a_y outside=22                 | admitted  -            stale     1 overcatch=0 depletion=0 | admitted  -            stale     1 overcatch=0 depletion=0 | same    block 4 seq 1
tok-skipper-1 harvest 1             | admitted  -            applied   2  22.00 | admitted  -            applied   2  22.00 | same    block 5 seq 2
None a_y outside=12                 | admitted  -            stale     3 overcatch=0 depletion=0 | admitted  -            stale     3 overcatch=0 depletion=0 | same    block 7 seq 3
restock 5                           | admitted  -            applied   4  12.00 | admitted  -            applied   4  12.00 | same    block 8 seq 4
restock 0.5                         | admitted  -            applied   5  17.00 | refused   recovery     -         5  17.00 | DIFFERS block 9 seq 5
tok-skipper-1 harvest 4             | admitted  -            applied   6  17.50 | refused   stock_guard  -         6  17.00 | DIFFERS block 10 seq 6

7 calls, 2 differ

sequence coupled, on the carrier: two couplings in the slot, spec/ on both sides
call                                | base (spec/)                             | node (CometBFT v0.38.17)
                                    | decision  refused by   move      n gauges | decision  refused by   move      n gauges |
open_season                         | admitted  -            applied   0  40.00 | admitted  -            applied   0  40.00 | same    block 2 seq 0
shoal open_season                   | admitted  -            applied   1  25.00 | admitted  -            applied   1  25.00 | same    block 3 seq 1
tok-skipper-1 harvest 4             | admitted  -            applied   2  40.00 | admitted  -            applied   2  40.00 | same    block 4 seq 2
tok-skipper-2 shoal harvest 2       | admitted with a warning -            applied   3 25 not met:above_floor | admitted with a warning -            applied   3 25 not met:above_floor | same    block 5 seq 3
tok-skipper-2 shoal harvest 3       | refused   quota_watch  -         4  23.00 | refused   quota_watch  -         4  23.00 | same    block 6 seq 4
tok-skipper-2 shoal harvest 1.5     | admitted with a warning -            applied   5 23 code failure:floor_watch | admitted with a warning -            applied   5 23 code failure:floor_watch | same    block 7 seq 5
tok-skipper-2 shoal harvest 9       | refused   under_quota  -         6  21.50 | refused   under_quota  -         6  21.50 | same    block 8 seq 6

7 calls, 0 differ

sequence plays, each listing an abci_query
call                                | base (spec/)                             | node (CometBFT v0.38.17)
                                    | decision  refused by   move      n gauges | decision  refused by   move      n gauges |
open_season                         | admitted  -            applied   0  40.00 | admitted  -            applied   0  40.00 | same    block 2 seq 0
tok-skipper-1 harvest 4             | admitted  -            applied   1  40.00 | admitted  -            applied   1  40.00 | same    block 3 seq 1
list tok-skipper-1                  | actor https://authority.test#skipper-1 n 2                | actor https://authority.test#skipper-1 n 2                | same    block 3
  harvest bay                       | harvest          bay refused under_quota      P1,P2,P4    | harvest          bay refused under_quota, not evaluated P1,P2,P4    | DIFFERS known spec/ gap (C-B5.3; node conforms)
  restock bay                       | restock          bay refused room_to_grow     P1,P2,P4    | restock          bay refused room_to_grow, not evaluated P1,P2,P4    | DIFFERS known spec/ gap (C-B5.3; node conforms)
list tok-warden                     | actor https://authority.test#warden n 2                   | actor https://authority.test#warden n 2                   | same    block 3
  harvest bay                       | harvest          bay refused under_quota      P1,P3,P4    | harvest          bay refused under_quota, not evaluated P1,P3,P4    | DIFFERS known spec/ gap (C-B5.3; node conforms)
  restock bay                       | restock          bay refused room_to_grow     P1,P3,P4    | restock          bay refused room_to_grow, not evaluated P1,P3,P4    | DIFFERS known spec/ gap (C-B5.3; node conforms)
  close_season bay                  | close_season     bay allowed                  P1,P3,P4    | close_season     bay allowed, not evaluated   P1,P3,P4    | DIFFERS known spec/ gap (C-B5.3; node conforms)
  open_season cove                  | open_season      cove allowed                  P1          | open_season      cove allowed, not evaluated   P1          | DIFFERS known spec/ gap (C-B5.3; node conforms)
  open_season shoal                 | open_season      shoal allowed                  P1          | open_season      shoal allowed, not evaluated   P1          | DIFFERS known spec/ gap (C-B5.3; node conforms)
  a_y                               | a_y              -   allowed                  P1          | a_y              -   allowed, not evaluated   P1          | DIFFERS known spec/ gap (C-B5.3; node conforms)
list tok-scientist                  | actor https://authority.test#scientist n 2                | actor https://authority.test#scientist n 2                | same    block 3
  restock bay                       | restock          bay refused room_to_grow     P1,P4       | restock          bay refused room_to_grow, not evaluated P1,P4       | DIFFERS known spec/ gap (C-B5.3; node conforms)
  survey bay                        | survey           bay allowed                  P1,P4       | survey           bay allowed                  P1,P4       | same
  a_y                               | a_y              -   allowed                  P1          | a_y              -   allowed, not evaluated   P1          | DIFFERS known spec/ gap (C-B5.3; node conforms)
close_season                        | admitted  -            applied   2  36.00 | admitted  -            applied   2  36.00 | same    block 4 seq 2
list tok-scientist                  | actor https://authority.test#scientist n 3                | actor https://authority.test#scientist n 3                | same    block 4
  survey bay                        | survey           bay allowed                  P1,P5,P6    | survey           bay allowed                  P1,P5,P6    | same
  a_y                               | a_y              -   allowed                  P1          | a_y              -   allowed, not evaluated   P1          | DIFFERS known spec/ gap (C-B5.3; node conforms)
list tok-visitor                    | actor https://authority.test#visitor n 3                  | actor https://authority.test#visitor n 3                  | same    block 4

3 calls, 0 differ; 5 listings of 13 rows, 11 differ (11 the known spec/ gap)
exit status 0
```

The tests, the run of 18:09:57 to 18:10:27:

```text
notes/mission-3/closure/fishery/tests/test_slots.py::test_g1_spec_s_estimate_gives_an_update_move_no_change PASSED [ 11%]
notes/mission-3/closure/fishery/tests/test_slots.py::test_carried_item_1_a_directional_rule_refuses_an_update_move_raising_the_potential PASSED [ 22%]
notes/mission-3/closure/fishery/tests/test_slots.py::test_c_k7_couplings_answer_their_guards_through_the_node PASSED [ 33%]
notes/mission-3/closure/fishery/tests/test_slots.py::test_c_k7_1_and_c_k7_4_refused_at_assembly PASSED [ 44%]
notes/mission-3/closure/fishery/tests/test_slots.py::test_c_p6_plays_listed_by_role_and_stage_through_the_node PASSED [ 55%]
notes/mission-3/closure/fishery/tests/test_slots.py::test_c_p6_7_a_play_changes_no_move_s_result_through_the_node PASSED [ 66%]
notes/mission-3/closure/fishery/tests/test_slots.py::test_c_p6_2_c_p6_4_c_p6_5_c_p6_8_refused_at_assembly PASSED [ 77%]
notes/mission-3/closure/fishery/tests/test_slots.py::test_c_p6_3_reworded_plays_list_alike_through_the_node PASSED [ 88%]
notes/mission-3/closure/fishery/tests/test_slots.py::test_from_update_an_update_over_an_unknown_fact_is_not_called PASSED [100%]
============================== 9 passed in 29.21s ==============================
```

## E3b: the Slack hookup and the report case

`reporting.py` (trace `work-packages/WP36-E3b-trace.md`) plays one sequence through the actuator worker under (g), then replays the stored blocks, on the cached CometBFT v0.38.17, one validator on 127.0.0.1, the node started and stopped by its own PID. The base is `spec/` alone; the node runs the application's rule check. Three assessments and a survey that lowers the bay's stock to 12 put depletion out of range twice; the assessor reports it on a new case, `r1`; a skipper's triage and an escalation at *raised* are refused; the warden triages and escalates. The escalation is posted by the worker through the Slack hookup's acting side to the channel its binding names, on an emulated workspace (default 3), and its receipt settles the move. E1b's `test_applied.py` gains `test_the_09_55_rule_a_case_of_no_text_is_refused_not_a_crash` (now 7 tests); the round's run of the closure's tests is in the trace (Review round). The last lines show the report case's chain, the test-side reader's count of exits in a row, and the post with its metadata. The escalation's move update reads the severity and the case concerned, which no guard or write names, so the escalation declares its Rel to name them, or the engine under (g) has no reading to compute the notice from (E3b-G1); that works only because the fishery declares a read action (`survey`), since `spec/`'s `rel_reads` is empty in a game with none.

```sh
uv run --frozen --with grpcio-tools==1.86.1 --with grpcio==1.86.1 --with protobuf==7.37.1 \
    --with websockets==17.4 python notes/mission-3/closure/fishery/reporting.py
uv run --frozen --with grpcio-tools==1.86.1 --with grpcio==1.86.1 --with protobuf==7.37.1 \
    --with websockets==17.4 pytest notes/mission-3/closure/fishery/tests/test_reporting.py -v
```

The run of Fri 01 Jan 2027, 20:28:54 to 20:29:14, after E3c's round G (Slack's token), pasted whole, with its exit status, then the tests' run of 20:29:14 to 20:29:34:

```text
sequence report, option (g), the application's rule check, the Slack hookup
call                        | base (spec/)                             | reply   | settled through the worker
                            | decision  refused by   move      n gauges | move    | decision  refused by   move      n gauges |
open_season                 | admitted  -            applied   0  40.00 | queued  | admitted  -            applied   0  40.00 | same    block 2, receipt 3
tok-scientist None a_y      | admitted  -            applied   1 overcatch=0 depletion=0 | queued  | admitted  -            applied   1 overcatch=0 depletion=0 | same    block 4, receipt 5
tok-scientist survey outsid | admitted  -            applied   2      - | applied | admitted  -            applied   2      - | same    block 6
tok-scientist None a_y      | admitted  -            applied   3 overcatch=0 depletion=8 out | queued  | admitted  -            applied   3 overcatch=0 depletion=8 out | same    block 7, receipt 8
tok-scientist None a_y      | admitted  -            applied   4 overcatch=0 depletion=8 out | queued  | admitted  -            applied   4 overcatch=0 depletion=8 out | same    block 9, receipt 10
tok-scientist r1 report bay | admitted  -            applied   5      - | queued  | admitted  -            applied   5      - | same    block 11, receipt 12
tok-skipper-1 r1 triage 2   | refused   triage       -         6      - | -       | refused   triage       -         6      - | same    block 13
r1 escalate                 | refused   escalate/escalate/notice -         7      - | -       | refused   escalate/escalate/notice -         7      - | same    block 14
r1 triage 2                 | admitted  -            applied   8      - | queued  | admitted  -            applied   8      - | same    block 15, receipt 16
r1 escalate                 | admitted  -            applied   9      - | queued  | admitted  -            applied   9      - | same    block 17, receipt 18

10 calls, 0 differ
a fresh application given the node's stored blocks:
  first run app hash 95c33a844f1a530a, 10 results, 8 ledger entries, the last b709341908e43214
  replay    app hash 95c33a844f1a530a, 10 results, 8 ledger entries, the last b709341908e43214
  results, ledger, app hash: same, same, same
  sensor reads: first run 117, replay 0
  r1's chain: reported (observed), refusal (observed), refusal (observed), triaged (observed), escalated (observed); check_chain ok: True
  assessments out of range in a row, to the last: 2
  posts in C-WARDENS: 1
    1767225601.000100 'severity 2: a report on the bay' {"case": "r1", "fact": "notice", "player": "https://authority.test#warden", "asked": "{\"action\": \"escalate\", \"case\": \"r1\", \"params\": {}, \"identity\": null}", "arrival": "2027-01-02T01:29:11.787280Z", "source": "2027-01-02T01:29:11.787280Z", "key": "15"}
exit 0

notes/mission-3/closure/fishery/tests/test_reporting.py::test_c_b1_the_slack_hookup_posts_through_the_worker_and_its_sensor_reads_the_post PASSED [ 12%]
notes/mission-3/closure/fishery/tests/test_reporting.py::test_t2_a_report_raised_triaged_and_escalated_through_the_node PASSED [ 25%]
notes/mission-3/closure/fishery/tests/test_reporting.py::test_p_3_the_hookup_s_sides_hold_one_scope_each_and_a_resend_posts_nothing PASSED [ 37%]
notes/mission-3/closure/fishery/tests/test_reporting.py::test_c_b3_2_ruled_in_the_report_s_entry_would_read_reported PASSED [ 50%]
notes/mission-3/closure/fishery/tests/test_reporting.py::test_triage_s_severity_is_an_int_one_to_three PASSED [ 62%]
notes/mission-3/closure/fishery/tests/test_reporting.py::test_the_09_55_rule_a_keyed_post_of_no_form_gives_no_reading PASSED [ 75%]
notes/mission-3/closure/fishery/tests/test_reporting.py::test_the_09_55_rule_a_refusal_or_a_page_of_no_form_gives_no_reading PASSED [ 87%]
notes/mission-3/closure/fishery/tests/test_reporting.py::test_c_b1_1_a_person_s_edit_of_the_post_moves_the_token_and_is_reported PASSED [100%]

============================== 8 passed in 19.68s ==============================
```

## E3c: the GitHub and Google Drive hookups

`hookups.py` (trace `work-packages/WP36-E3c-trace.md`) plays one sequence through the actuator worker under (g), then replays the stored blocks, on the cached CometBFT v0.38.17, one validator on 127.0.0.1, the node started and stopped by its own PID. The base is `spec/` alone; the node runs the application's rule check. Each case's quota is a file in a repository on an emulated GitHub, and its catch the latest landing return in a folder on an emulated Google Drive (N1). The worker files a haul of 4 as a return and commits the warden's quota of 5; the under-quota guard, reading both platforms, refuses a haul of 2; a skipper's quota is refused; a haul of 1 is filed. The last lines list the commits and returns.

```sh
uv run --frozen --with grpcio-tools==1.86.1 --with grpcio==1.86.1 --with protobuf==7.37.1 \
    --with websockets==17.4 python notes/mission-3/closure/fishery/hookups.py
uv run --frozen --with grpcio-tools==1.86.1 --with grpcio==1.86.1 --with protobuf==7.37.1 \
    --with websockets==17.4 pytest notes/mission-3/closure/fishery/tests/test_hookups.py -v
```

The run of Fri 01 Jan 2027, 20:22:32 to 20:22:46, pasted whole, with its exit status, then the tests' run of 20:22:46 to 20:23:19:

```text
sequence hookups, option (g), the application's rule check, GitHub and Drive
call                        | base (spec/)                             | reply   | settled through the worker
                            | decision  refused by   move      n gauges | move    | decision  refused by   move      n gauges |
open_season                 | admitted  -            applied   0  40.00 | queued  | admitted  -            applied   0  40.00 | same    block 2, receipt 3
tok-skipper-1 harvest 4     | admitted  -            applied   1  40.00 | queued  | admitted  -            applied   1  40.00 | same    block 4, receipt 5
set_quota 5                 | admitted  -            applied   2  36.00 | queued  | admitted  -            applied   2  36.00 | same    block 6, receipt 7
tok-skipper-1 harvest 2     | refused   under_quota  -         3  36.00 | -       | refused   under_quota  -         3  36.00 | same    block 8
tok-skipper-1 set_quota 50  | refused   set_quota    -         4  36.00 | -       | refused   set_quota    -         4  36.00 | same    block 9
tok-skipper-1 harvest 1     | admitted  -            applied   5  36.00 | queued  | admitted  -            applied   5  36.00 | same    block 10, receipt 11
tok-scientist None a_y      | admitted  -            applied   6 overcatch=0 depletion=0 | queued  | admitted  -            applied   6 overcatch=0 depletion=0 | same    block 12, receipt 13

7 calls, 0 differ
a fresh application given the node's stored blocks:
  first run app hash 14f0154e74dd3f2c, 7 results, 5 ledger entries, the last 3fe4b66b0fdf9f56
  replay    app hash 14f0154e74dd3f2c, 7 results, 5 ledger entries, the last 3fe4b66b0fdf9f56
  results, ledger, app hash: same, same, same
  sensor reads: first run 63, replay 0
  commits in fishery-office/season:
    a5c4a26443c6 quota/bay '10.0' the custodian's commit
    2fce48ba2037 quota/cove '20.0' the custodian's commit
    63a4a99ffde5 quota/shoal '5.0' the custodian's commit
    85c99343848f quota/bay '5.0' {"player": "https://authority.test#warden", "asked": "{\"action\": \"set_quota\", \"case\": \"bay\", \"params\": {\"quota\": 5.0}, \"identity\": null}", "arrival": "2027-01-02T01:22:37.729800Z", "source": "2027-01-02T01:22:37.729800Z", "key": "4"}
  returns in F-RETURNS:
    seed-0 catch-bay '0.0' {"case": "bay", "fact": "catch"}
    seed-1 catch-cove '0.0' {"case": "cove", "fact": "catch"}
    seed-2 catch-shoal '0.0' {"case": "shoal", "fact": "catch"}
    gen-0 catch-bay '4.0' {"case": "bay", "fact": "catch", "player": "https://authority.test#skipper-1", "asked": "{\"action\": \"harvest\", \"case\": \"bay\", \"params\": {\"haul\": 4.0}, \"identity\": null}", "arrival": "2027-01-02T01:22:35.646764Z", "source": "2027-01-02T01:22:35.646764Z", "key": "2"}
    gen-1 catch-bay '5.0' {"case": "bay", "fact": "catch", "player": "https://authority.test#skipper-1", "asked": "{\"action\": \"harvest\", \"case\": \"bay\", \"params\": {\"haul\": 1.0}, \"identity\": null}", "arrival": "2027-01-02T01:22:41.896945Z", "source": "2027-01-02T01:22:41.896945Z", "key": "8"}
exit 0

notes/mission-3/closure/fishery/tests/test_hookups.py::test_c_b1_the_github_hookup_commits_the_quota_through_the_worker_and_its_sensor_reads_it PASSED [ 10%]
notes/mission-3/closure/fishery/tests/test_hookups.py::test_c_b1_the_drive_hookup_files_each_catch_through_the_worker_and_its_sensor_reads_it PASSED [ 20%]
notes/mission-3/closure/fishery/tests/test_hookups.py::test_p_3_each_hookup_holds_its_scopes_a_stale_sha_is_refused_and_a_resend_files_nothing PASSED [ 30%]
notes/mission-3/closure/fishery/tests/test_hookups.py::test_the_09_55_rule_a_github_reply_of_no_form_is_no_record_and_a_read_never_pairs_stale PASSED [ 40%]
notes/mission-3/closure/fishery/tests/test_hookups.py::test_the_09_55_rule_a_person_s_commit_of_no_number_does_not_end_the_run PASSED [ 50%]
notes/mission-3/closure/fishery/tests/test_hookups.py::test_the_09_55_rule_a_drive_reply_of_no_form_is_no_record_and_the_feed_is_read_page_by_page PASSED [ 60%]
notes/mission-3/closure/fishery/tests/test_hookups.py::test_e3c_g1_a_resend_commits_once_and_a_write_no_read_saw_is_refused PASSED [ 70%]
notes/mission-3/closure/fishery/tests/test_hookups.py::test_the_09_55_rule_a_page_given_twice_ends_the_read PASSED [ 80%]
notes/mission-3/closure/fishery/tests/test_hookups.py::test_the_09_55_rule_a_write_side_reply_of_no_form_is_a_refusal PASSED [ 90%]
notes/mission-3/closure/fishery/tests/test_hookups.py::test_e3c_g1_the_precondition_is_the_sha_at_the_decision_s_token PASSED [100%]
============================= 10 passed in 31.86s ==============================
```
