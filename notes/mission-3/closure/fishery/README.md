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

## E3a: the oracle's execute job with its bound

`oracle.py` (trace `work-packages/WP36-E3a-trace.md`) puts C-B2's interface in own code, as S10 picks: the assembly checks, the run-time checks on each call's output, and the call's bound, a deadline (a daemon thread whose wait ends at the bound). The execute `project` asks an outside engine, a plain callable, about one to four stock levels, each a state of the batch. The custodian provisions a bound of 1 s and the game declares 0.3 s, held beside the declaration since `spec/`'s `Hooks` has no bound field. On the node the proposer asks the oracle in `PrepareProposal` under the bound and records its rows, none at the bound, or its fault's type in the block's clock item, never more than the batch's shape (WP35-C5's `C5App`, subclassed); each resolution reads the record and checks it, and a replay by a fresh application that may not ask the oracle rebuilds results and app hash. Level 96 answers at 0.6 s, after the game's bound and within the custodian's; 97 never answers; the harvest after them resolves.

```sh
uv run --frozen --with grpcio-tools==1.86.1 --with grpcio==1.86.1 --with protobuf==7.37.1 \
    --with websockets==17.4 python notes/mission-3/closure/fishery/oracle.py
uv run --frozen --with grpcio-tools==1.86.1 --with grpcio==1.86.1 --with protobuf==7.37.1 \
    --with websockets==17.4 pytest notes/mission-3/closure/fishery/tests/test_oracle.py -v
```

The run of Fri 01 Jan 2027, 20:36:22 to 20:36:36, pasted whole, with its exit status:

```text
sequence project, on the clock item: the execute's job behind the game's bound
call                                | base (spec/)                             | node (CometBFT v0.38.17)
                                    | decision  refused by   move      n gauges | decision  refused by   move      n gauges |
open_season bay warden              | admitted  -            applied   0  40.00 | admitted  -            applied   0  40.00 | same    block 2 seq 0
project 30 bay scientist            | admitted  -            applied   1    4,0 | admitted  -            applied   1    4,0 | same    block 3 seq 1
project 30 12 bay scientist         | admitted  -            applied   2 4,0; 7.6,8 | admitted  -            applied   2 4,0; 7.6,8 | same    block 4 seq 2
project 30 12 7 bay scientist       | admitted  -            applied   3 4,0; 7.6,8; 8.6,13 | admitted  -            applied   3 4,0; 7.6,8; 8.6,13 | same    block 5 seq 3
project 91 92 93 94 bay scientist   | admitted  -            applied   4 malformed measure output; malformed measure output; malformed measure output; malformed measure output | admitted  -            applied   4 malformed measure output; malformed measure output; malformed measure output; malformed measure output | same    block 6 seq 4
project 30 98 bay scientist         | admitted  -            applied   5 malformed measure output; malformed measure output | admitted  -            applied   5 malformed measure output; malformed measure output | same    block 7 seq 5
project 95 bay scientist            | admitted  -            applied   6 code failure | admitted  -            applied   6 code failure | same    block 8 seq 6
project 96 bay scientist            | admitted  -            applied   7 cannot be determined | admitted  -            applied   7 cannot be determined | same    block 9 seq 7
project 97 bay scientist            | admitted  -            applied   8 cannot be determined | admitted  -            applied   8 cannot be determined | same    block 10 seq 8
harvest 4 bay skipper-1             | admitted  -            applied   9  40.00 | admitted  -            applied   9  40.00 | same    block 11 seq 9

10 calls, 0 differ

a fresh application given the node's stored blocks:
  the oracle asked in the replay: 0 times
  results, app hash, node running: same, same, same
  late answers held for no one: 2
exit status 0
```

The tests, the run of 21:26:17 to 21:26:52 (WP36-E3a2, round F):

```text
notes/mission-3/closure/fishery/tests/test_oracle.py::test_c_b2_1_one_row_per_state_in_its_order_through_the_node PASSED [  1%]
notes/mission-3/closure/fishery/tests/test_oracle.py::test_c_b2_2_a_plain_callable_drops_in PASSED [  3%]
notes/mission-3/closure/fishery/tests/test_oracle.py::test_c_b2_3_each_fault_refused_at_assembly_naming_the_oracle[oracle0-reported names that differ from the declaration] PASSED [  5%]
notes/mission-3/closure/fishery/tests/test_oracle.py::test_c_b2_3_each_fault_refused_at_assembly_naming_the_oracle[oracle1-reported names that differ from the declaration] PASSED [  7%]
notes/mission-3/closure/fishery/tests/test_oracle.py::test_c_b2_3_each_fault_refused_at_assembly_naming_the_oracle[hidden] PASSED [  9%]
notes/mission-3/closure/fishery/tests/test_oracle.py::test_c_b2_3_each_fault_refused_at_assembly_naming_the_oracle[nameless] PASSED [ 10%]
notes/mission-3/closure/fishery/tests/test_oracle.py::test_c_b2_3_each_fault_refused_at_assembly_naming_the_oracle[sly] PASSED [ 12%]
notes/mission-3/closure/fishery/tests/test_oracle.py::test_c_b2_3_each_fault_refused_at_assembly_naming_the_oracle[42-no call] PASSED [ 14%]
notes/mission-3/closure/fishery/tests/test_oracle.py::test_c_b2_3_each_fault_refused_at_assembly_naming_the_oracle[<lambda>-a signature that does not take a batch] PASSED [ 16%]
notes/mission-3/closure/fishery/tests/test_oracle.py::test_c_b2_3_assembly_checks_without_calling_the_oracle PASSED [ 18%]
notes/mission-3/closure/fishery/tests/test_oracle.py::test_c_b2_3_reported_names_or_version_that_differ_are_refused PASSED [ 20%]
notes/mission-3/closure/fishery/tests/test_oracle.py::test_c_b2_4_malformed_output_refused_on_every_call_through_the_node PASSED [ 21%]
notes/mission-3/closure/fishery/tests/test_oracle.py::test_c_b2_4_the_block_records_at_most_the_batch_s_shape_and_reads_it_malformed[none] PASSED [ 23%]
notes/mission-3/closure/fishery/tests/test_oracle.py::test_c_b2_4_the_block_records_at_most_the_batch_s_shape_and_reads_it_malformed[a fault's form] PASSED [ 25%]
notes/mission-3/closure/fishery/tests/test_oracle.py::test_c_b2_4_the_block_records_at_most_the_batch_s_shape_and_reads_it_malformed[2.5M rows] PASSED [ 27%]
notes/mission-3/closure/fishery/tests/test_oracle.py::test_c_b2_4_the_block_records_at_most_the_batch_s_shape_and_reads_it_malformed[a 1 MB string] PASSED [ 29%]
notes/mission-3/closure/fishery/tests/test_oracle.py::test_c_b2_4_the_block_records_at_most_the_batch_s_shape_and_reads_it_malformed[a bool] PASSED [ 30%]
notes/mission-3/closure/fishery/tests/test_oracle.py::test_c_b2_4_the_block_records_at_most_the_batch_s_shape_and_reads_it_malformed[a long int] PASSED [ 32%]
notes/mission-3/closure/fishery/tests/test_oracle.py::test_c_b2_4_the_block_records_at_most_the_batch_s_shape_and_reads_it_malformed[lying] PASSED [ 34%]
notes/mission-3/closure/fishery/tests/test_oracle.py::test_c_b2_4_the_base_and_the_block_read_an_adversarial_output_alike[says not negative] PASSED [ 36%]
notes/mission-3/closure/fishery/tests/test_oracle.py::test_c_b2_4_the_base_and_the_block_read_an_adversarial_output_alike[subclass] PASSED [ 38%]
notes/mission-3/closure/fishery/tests/test_oracle.py::test_c_b2_4_the_base_and_the_block_read_an_adversarial_output_alike[3 as 2] PASSED [ 40%]
notes/mission-3/closure/fishery/tests/test_oracle.py::test_c_b2_4_the_base_and_the_block_read_an_adversarial_output_alike[1 as 2] PASSED [ 41%]
notes/mission-3/closure/fishery/tests/test_oracle.py::test_c_b2_4_the_base_and_the_block_read_an_adversarial_output_alike[2.5M as 2] PASSED [ 43%]
notes/mission-3/closure/fishery/tests/test_oracle.py::test_c_b2_4_the_base_and_the_block_read_an_adversarial_output_alike[a row] PASSED [ 45%]
notes/mission-3/closure/fishery/tests/test_oracle.py::test_c_b2_4_the_base_and_the_block_read_an_adversarial_output_alike[output] PASSED [ 47%]
notes/mission-3/closure/fishery/tests/test_oracle.py::test_c_b2_4_the_base_and_the_block_read_an_adversarial_output_alike[a float subclass] PASSED [ 49%]
notes/mission-3/closure/fishery/tests/test_oracle.py::test_c_b2_4_the_base_and_the_block_read_an_adversarial_output_alike[an int subclass] PASSED [ 50%]
notes/mission-3/closure/fishery/tests/test_oracle.py::test_c_b2_4_the_base_and_the_block_read_an_adversarial_output_alike[Decimal] PASSED [ 52%]
notes/mission-3/closure/fishery/tests/test_oracle.py::test_c_b2_4_the_base_and_the_block_read_an_adversarial_output_alike[a list subclass] PASSED [ 54%]
notes/mission-3/closure/fishery/tests/test_oracle.py::test_c_b2_4_the_base_and_the_block_read_an_adversarial_output_alike[a tuple subclass] PASSED [ 56%]
notes/mission-3/closure/fishery/tests/test_oracle.py::test_c_b2_4_the_base_and_the_block_read_an_adversarial_output_alike[says] PASSED [ 58%]
notes/mission-3/closure/fishery/tests/test_oracle.py::test_c_b2_4_the_base_and_the_block_read_an_adversarial_output_alike[denies] PASSED [ 60%]
notes/mission-3/closure/fishery/tests/test_oracle.py::test_c_b2_4_the_base_and_the_block_read_an_adversarial_output_alike[a list subclass output] PASSED [ 61%]
notes/mission-3/closure/fishery/tests/test_oracle.py::test_c_b2_5_a_fault_of_any_name_is_a_code_failure_on_the_base_and_in_the_block[unnamed] PASSED [ 63%]
notes/mission-3/closure/fishery/tests/test_oracle.py::test_c_b2_5_a_fault_of_any_name_is_a_code_failure_on_the_base_and_in_the_block[a 1 MB name] PASSED [ 65%]
notes/mission-3/closure/fishery/tests/test_oracle.py::test_c_b2_5_a_fault_of_any_name_is_a_code_failure_on_the_base_and_in_the_block[slow] PASSED [ 67%]
notes/mission-3/closure/fishery/tests/test_oracle.py::test_c_b2_4_adversarial_rows_read_alike_through_the_node PASSED [ 69%]
notes/mission-3/closure/fishery/tests/test_oracle.py::test_c_b2_5_three_types_told_apart_on_one_oracle_through_the_node PASSED [ 70%]
notes/mission-3/closure/fishery/tests/test_oracle.py::test_c_b2_6_the_game_s_shorter_bound_through_the_node_and_no_stall PASSED [ 72%]
notes/mission-3/closure/fishery/tests/test_oracle.py::test_c_b2_6_a_bound_longer_than_the_custodian_s_is_refused_at_assembly[2.0-2] PASSED [ 74%]
notes/mission-3/closure/fishery/tests/test_oracle.py::test_c_b2_6_a_bound_longer_than_the_custodian_s_is_refused_at_assembly[0.3-'0.3'] PASSED [ 76%]
notes/mission-3/closure/fishery/tests/test_oracle.py::test_c_b2_6_a_bound_longer_than_the_custodian_s_is_refused_at_assembly[True-True] PASSED [ 78%]
notes/mission-3/closure/fishery/tests/test_oracle.py::test_c_b2_6_a_bound_longer_than_the_custodian_s_is_refused_at_assembly[a long int] PASSED [ 80%]
notes/mission-3/closure/fishery/tests/test_oracle.py::test_c_b2_6_a_bound_longer_than_the_custodian_s_is_refused_at_assembly[hidden] PASSED [ 81%]
notes/mission-3/closure/fishery/tests/test_oracle.py::test_c_b2_6_a_bound_longer_than_the_custodian_s_is_refused_at_assembly[nameless] PASSED [ 83%]
notes/mission-3/closure/fishery/tests/test_oracle.py::test_c_b2_7_the_oracle_sees_only_its_batch_through_the_node PASSED [ 85%]
notes/mission-3/closure/fishery/tests/test_oracle.py::test_c_b2_8_an_answer_moves_nothing_through_the_node PASSED [ 87%]
notes/mission-3/closure/fishery/tests/test_oracle.py::test_c_b2_6_reading_an_output_runs_no_engine_code_after_the_bound[read] PASSED [ 89%]
notes/mission-3/closure/fishery/tests/test_oracle.py::test_c_b2_6_reading_an_output_runs_no_engine_code_after_the_bound[released] PASSED [ 90%]
notes/mission-3/closure/fishery/tests/test_oracle.py::test_c_b2_7_what_the_engine_writes_in_its_batch_stays_with_it[writes] PASSED [ 92%]
notes/mission-3/closure/fishery/tests/test_oracle.py::test_c_b2_7_what_the_engine_writes_in_its_batch_stays_with_it[leaves] PASSED [ 94%]
notes/mission-3/closure/fishery/tests/test_oracle.py::test_c_b2_6_each_returned_call_is_released_off_the_caller_s_thread[returned] PASSED [ 96%]
notes/mission-3/closure/fishery/tests/test_oracle.py::test_c_b2_6_each_returned_call_is_released_off_the_caller_s_thread[raised] PASSED [ 98%]
notes/mission-3/closure/fishery/tests/test_oracle.py::test_c_b2_6_what_is_still_queued_at_the_rig_s_exit_is_dropped_with_it PASSED [100%]
============================= 55 passed in 34.71s ==============================
```

WP36-E3a2's run through the node with planted adversarial rows (`test_oracle.ADVERSE`): level 89 a measure of a float subclass that reads 7 as a float for a value of 1, 99 one that says it is not negative at -1, 88 a row that says it holds two measures and holds three, 86 a row whose items raise when read, 81 to 85 well-formed rows but for a float subclass, an int subclass, a Decimal, a list subclass and a tuple subclass, 87 a measure whose type says it equals a float and 90 a row whose type raises when compared. Only a plain int or float is a measure and only a plain list or tuple a row, each type compared by identity, so each reads malformed, on the base and in the block alike: the engine's call and the reading of its output both run within the bound, and after it only values byoo built cross. Its command, and the run of 20:36:36 to 20:36:51, pasted whole:

```sh
uv run --frozen --with grpcio-tools==1.86.1 --with grpcio==1.86.1 --with protobuf==7.37.1 \
    --with websockets==17.4 python -c "
import sys
sys.path[:0] = ['notes/mission-3/closure/fishery', 'notes/mission-3/closure/fishery/tests']
import oracle as o, test_oracle as t
o.PLANTED.update(t.ADVERSE)
lines, status, _, _ = o.played([o.STEPS[0], *map(o._p, ('89', '99', '88', '86', *map(str, t.KINDS))), o.STEPS[-1]])
print(*lines, sep='\n')
sys.exit(status)"
```

```text
call                                | base (spec/)                             | node (CometBFT v0.38.17)
                                    | decision  refused by   move      n gauges | decision  refused by   move      n gauges |
open_season bay warden              | admitted  -            applied   0  40.00 | admitted  -            applied   0  40.00 | same    block 2 seq 0
project 89 bay scientist            | admitted  -            applied   1 malformed measure output | admitted  -            applied   1 malformed measure output | same    block 3 seq 1
project 99 bay scientist            | admitted  -            applied   2 malformed measure output | admitted  -            applied   2 malformed measure output | same    block 4 seq 2
project 88 bay scientist            | admitted  -            applied   3 malformed measure output | admitted  -            applied   3 malformed measure output | same    block 5 seq 3
project 86 bay scientist            | admitted  -            applied   4 malformed measure output | admitted  -            applied   4 malformed measure output | same    block 6 seq 4
project 81 bay scientist            | admitted  -            applied   5 malformed measure output | admitted  -            applied   5 malformed measure output | same    block 7 seq 5
project 82 bay scientist            | admitted  -            applied   6 malformed measure output | admitted  -            applied   6 malformed measure output | same    block 8 seq 6
project 83 bay scientist            | admitted  -            applied   7 malformed measure output | admitted  -            applied   7 malformed measure output | same    block 9 seq 7
project 84 bay scientist            | admitted  -            applied   8 malformed measure output | admitted  -            applied   8 malformed measure output | same    block 10 seq 8
project 85 bay scientist            | admitted  -            applied   9 malformed measure output | admitted  -            applied   9 malformed measure output | same    block 11 seq 9
project 87 bay scientist            | admitted  -            applied  10 malformed measure output | admitted  -            applied  10 malformed measure output | same    block 12 seq 10
project 90 bay scientist            | admitted  -            applied  11 malformed measure output | admitted  -            applied  11 malformed measure output | same    block 13 seq 11
harvest 4 bay skipper-1             | admitted  -            applied  12  40.00 | admitted  -            applied  12  40.00 | same    block 14 seq 12

13 calls, 0 differ

a fresh application given the node's stored blocks:
  the oracle asked in the replay: 0 times
  results, app hash, node running: same, same, same
exit status 0
```

## E3b: the Slack hookup and the report case

`reporting.py` (trace `work-packages/WP36-E3b-trace.md`) plays one sequence through the actuator worker under (g), then replays the stored blocks, on the cached CometBFT v0.38.17, one validator on 127.0.0.1, the node started and stopped by its own PID. The base is `spec/` alone; the node runs the application's rule check. Three assessments and a survey that lowers the bay's stock to 12 put depletion out of range twice; the assessor reports it on a new case, `r1`; a skipper's triage and an escalation at *raised* are refused; the warden triages and escalates. The escalation is posted by the worker through the Slack hookup's acting side to the channel its binding names, on an emulated workspace (default 3), and its receipt settles the move. E1b's `test_applied.py` gains `test_the_09_55_rule_a_case_of_no_text_is_refused_not_a_crash` (now 7 tests); the round's run of the closure's tests is in the trace (Review round). The last lines show the report case's chain, the test-side reader's count of exits in a row, and the post with its metadata. The escalation's move update reads the severity and the case concerned, which no guard or write names, so the escalation declares its Rel to name them, or the engine under (g) has no reading to compute the notice from (E3b-G1); that works only because the fishery declares a read action (`survey`), since `spec/`'s `rel_reads` is empty in a game with none.

```sh
uv run --frozen --with grpcio-tools==1.86.1 --with grpcio==1.86.1 --with protobuf==7.37.1 \
    --with websockets==17.4 python notes/mission-3/closure/fishery/reporting.py
uv run --frozen --with grpcio-tools==1.86.1 --with grpcio==1.86.1 --with protobuf==7.37.1 \
    --with websockets==17.4 pytest notes/mission-3/closure/fishery/tests/test_reporting.py -v
```

The run of Fri 01 Jan 2027, 22:26:51 to 22:27:11, after E3c's rounds J1 and J2, pasted whole, with its exit status, then the tests' run of 22:27:11 to 22:28:31:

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
  first run app hash 1775e27ff5fc6add, 10 results, 8 ledger entries, the last b709341908e43214
  replay    app hash 1775e27ff5fc6add, 10 results, 8 ledger entries, the last b709341908e43214
  results, ledger, app hash: same, same, same
  sensor reads: first run 117, replay 0
  r1's chain: reported (observed), refusal (observed), refusal (observed), triaged (observed), escalated (observed); check_chain ok: True
  assessments out of range in a row, to the last: 2
  posts in C-WARDENS: 1
    1767225601.000100 'severity 2: a report on the bay' {"case": "r1", "fact": "notice", "player": "https://authority.test#warden", "asked": "{\"action\": \"escalate\", \"case\": \"r1\", \"params\": {}, \"identity\": null}", "arrival": "2027-01-02T03:27:09.166270Z", "source": "2027-01-02T03:27:09.166270Z", "key": "15"}
exit 0

notes/mission-3/closure/fishery/tests/test_reporting.py::test_c_b1_the_slack_hookup_posts_through_the_worker_and_its_sensor_reads_the_post PASSED [  8%]
notes/mission-3/closure/fishery/tests/test_reporting.py::test_t2_a_report_raised_triaged_and_escalated_through_the_node PASSED [ 16%]
notes/mission-3/closure/fishery/tests/test_reporting.py::test_p_3_the_hookup_s_sides_hold_one_scope_each_and_a_resend_posts_nothing PASSED [ 25%]
notes/mission-3/closure/fishery/tests/test_reporting.py::test_c_b3_2_ruled_in_the_report_s_entry_would_read_reported PASSED [ 33%]
notes/mission-3/closure/fishery/tests/test_reporting.py::test_triage_s_severity_is_an_int_one_to_three PASSED [ 41%]
notes/mission-3/closure/fishery/tests/test_reporting.py::test_the_09_55_rule_a_keyed_post_of_no_form_gives_no_reading PASSED [ 50%]
notes/mission-3/closure/fishery/tests/test_reporting.py::test_the_09_55_rule_a_refusal_or_a_page_of_no_form_cannot_say PASSED [ 58%]
notes/mission-3/closure/fishery/tests/test_reporting.py::test_c_b1_10_a_read_that_cannot_say_at_the_worker_leaves_the_move_queued[failed0] PASSED [ 66%]
notes/mission-3/closure/fishery/tests/test_reporting.py::test_c_b1_10_a_read_that_cannot_say_at_the_worker_leaves_the_move_queued[failed1] PASSED [ 75%]
notes/mission-3/closure/fishery/tests/test_reporting.py::test_c_p2_6_the_world_s_snapshot_marks_a_record_that_cannot_say_and_leaves_out_one_gone PASSED [ 83%]
notes/mission-3/closure/fishery/tests/test_reporting.py::test_c_b1_1_a_person_s_edit_of_the_post_moves_the_token_and_is_reported PASSED [ 91%]
notes/mission-3/closure/fishery/tests/test_reporting.py::test_c_b1_1_through_the_node_a_person_s_edit_between_two_reads_reaches_the_readings PASSED [100%]

======================== 12 passed in 79.49s (0:01:19) =========================
```

## E3c: the GitHub and Google Drive hookups

`hookups.py` (trace `work-packages/WP36-E3c-trace.md`) plays one sequence through the actuator worker under (g), then replays the stored blocks, on the cached CometBFT v0.38.17, one validator on 127.0.0.1, the node started and stopped by its own PID. The base is `spec/` alone; the node runs the application's rule check. Each case's quota is a file in a repository on an emulated GitHub, and its catch the latest landing return in a folder on an emulated Google Drive (N1). The worker files a haul of 4 as a return and commits the warden's quota of 5; the under-quota guard, reading both platforms, refuses a haul of 2; a skipper's quota is refused; a haul of 1 is filed. The last lines list the commits and returns.

```sh
uv run --frozen --with grpcio-tools==1.86.1 --with grpcio==1.86.1 --with protobuf==7.37.1 \
    --with websockets==17.4 python notes/mission-3/closure/fishery/hookups.py
uv run --frozen --with grpcio-tools==1.86.1 --with grpcio==1.86.1 --with protobuf==7.37.1 \
    --with websockets==17.4 pytest notes/mission-3/closure/fishery/tests/test_hookups.py -v
```

The run of Fri 01 Jan 2027, 22:28:31 to 22:28:47, after rounds J1 and J2, pasted whole, with its exit status, then the tests' run of 22:28:47 to 22:29:38:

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
  first run app hash 51fa8d860a6b0a01, 7 results, 5 ledger entries, the last 3fe4b66b0fdf9f56
  replay    app hash 51fa8d860a6b0a01, 7 results, 5 ledger entries, the last 3fe4b66b0fdf9f56
  results, ledger, app hash: same, same, same
  sensor reads: first run 63, replay 0
  commits in fishery-office/season:
    a5c4a26443c6 quota/bay '10.0' the custodian's commit
    2fce48ba2037 quota/cove '20.0' the custodian's commit
    63a4a99ffde5 quota/shoal '5.0' the custodian's commit
    85c99343848f quota/bay '5.0' {"player": "https://authority.test#warden", "asked": "{\"action\": \"set_quota\", \"case\": \"bay\", \"params\": {\"quota\": 5.0}, \"identity\": null}", "arrival": "2027-01-02T03:28:38.004086Z", "source": "2027-01-02T03:28:38.004086Z", "key": "4"}
  returns in F-RETURNS:
    seed-0 catch-bay '0.0' {"case": "bay", "fact": "catch"}
    seed-1 catch-cove '0.0' {"case": "cove", "fact": "catch"}
    seed-2 catch-shoal '0.0' {"case": "shoal", "fact": "catch"}
    gen-0 catch-bay '4.0' {"case": "bay", "fact": "catch", "player": "https://authority.test#skipper-1", "asked": "{\"action\": \"harvest\", \"case\": \"bay\", \"params\": {\"haul\": 4.0}, \"identity\": null}", "arrival": "2027-01-02T03:28:35.739102Z", "source": "2027-01-02T03:28:35.739102Z", "key": "2"}
    gen-1 catch-bay '5.0' {"case": "bay", "fact": "catch", "player": "https://authority.test#skipper-1", "asked": "{\"action\": \"harvest\", \"case\": \"bay\", \"params\": {\"haul\": 1.0}, \"identity\": null}", "arrival": "2027-01-02T03:28:42.356862Z", "source": "2027-01-02T03:28:42.356862Z", "key": "8"}
exit 0

notes/mission-3/closure/fishery/tests/test_hookups.py::test_c_b1_the_github_hookup_commits_the_quota_through_the_worker_and_its_sensor_reads_it PASSED [  7%]
notes/mission-3/closure/fishery/tests/test_hookups.py::test_c_b1_the_drive_hookup_files_each_catch_through_the_worker_and_its_sensor_reads_it PASSED [ 15%]
notes/mission-3/closure/fishery/tests/test_hookups.py::test_p_3_each_hookup_holds_its_scopes_a_stale_sha_is_refused_and_a_resend_files_nothing PASSED [ 23%]
notes/mission-3/closure/fishery/tests/test_hookups.py::test_the_09_55_rule_a_github_reply_of_no_form_cannot_say_and_a_read_never_pairs_stale PASSED [ 30%]
notes/mission-3/closure/fishery/tests/test_hookups.py::test_the_09_55_rule_a_person_s_commit_of_no_number_does_not_end_the_run PASSED [ 38%]
notes/mission-3/closure/fishery/tests/test_hookups.py::test_c_b1_10_a_write_with_no_decision_token_is_never_sent PASSED [ 46%]
notes/mission-3/closure/fishery/tests/test_hookups.py::test_c_b1_10_a_record_that_cannot_say_at_the_write_is_never_written PASSED [ 53%]
notes/mission-3/closure/fishery/tests/test_hookups.py::test_c_b1_10_a_drive_read_that_cannot_say_at_the_stale_test_leaves_the_move_queued PASSED [ 61%]
notes/mission-3/closure/fishery/tests/test_hookups.py::test_the_09_55_rule_a_drive_reply_of_no_form_cannot_say_and_the_feed_is_read_page_by_page PASSED [ 69%]
notes/mission-3/closure/fishery/tests/test_hookups.py::test_e3c_g1_a_resend_commits_once_and_a_write_no_read_saw_is_refused PASSED [ 76%]
notes/mission-3/closure/fishery/tests/test_hookups.py::test_the_09_55_rule_a_page_given_twice_ends_the_read PASSED [ 84%]
notes/mission-3/closure/fishery/tests/test_hookups.py::test_the_09_55_rule_a_write_side_reply_of_no_form_is_a_refusal PASSED [ 92%]
notes/mission-3/closure/fishery/tests/test_hookups.py::test_e3c_g1_the_precondition_is_the_sha_at_the_decision_s_token PASSED [100%]

============================= 13 passed in 50.34s ==============================
```

## E4: the ledger and the logs

`ledger.py` (trace `work-packages/WP36-E4-trace.md`) runs on the cached CometBFT v0.38.17, one validator on 127.0.0.1, each node started and stopped by its own PID:

- **ledger**, on the carrier with each call's line handed to a sink: nine calls on the bay under the ledger slot's process rules (a stage change, a landing, a restock), its domain rule (the stock, written or reported by the census) and the base's own events (each refusal, each assessment's measurement). The four lines that differ are F-4's known gap: the refusal at entry takes no index, so the later calls' n is one less than the base's. Its twelve entries form two chains, the bay's and the chain of no case (the assessment and the refusal at entry's record); each holds, and the export's reader agrees. A stock entry marked observed after a write is the census reading the changed record at the next move; the one of 12 is the outside change;
- **season**: E1b's season through the worker under (g) and its replay; each chain of its ten entries holds, and the two exports are the same.

```sh
uv run --frozen --with grpcio-tools==1.86.1 --with grpcio==1.86.1 --with protobuf==7.37.1 \
    --with websockets==17.4 python notes/mission-3/closure/fishery/ledger.py
uv run --frozen --with grpcio-tools==1.86.1 --with grpcio==1.86.1 --with protobuf==7.37.1 \
    --with websockets==17.4 pytest notes/mission-3/closure/fishery/tests/test_ledger.py -v
```

The run of Fri 01 Jan 2027, 19:36:14 to 19:36:56, pasted whole, with its exit status:

```text
sequence ledger, on the carrier, each call's line to a sink
call                                | base (spec/)                             | node (CometBFT v0.38.17)
                                    | decision  refused by   move      n gauges | decision  refused by   move      n gauges |
open_season                         | admitted  -            applied   0  40.00 | admitted  -            applied   0  40.00 | same    block 2 seq 0
tok-skipper-1 harvest 4             | admitted  -            applied   1  40.00 | admitted  -            applied   1  40.00 | same    block 3 seq 1
tok-visitor harvest 1               | refused   harvest      -         2  36.00 | refused   harvest      -         2  36.00 | same    block 4 seq 2
tok-scientist None a_y              | admitted  -            applied   3 overcatch=0 depletion=0 | admitted  -            applied   3 overcatch=0 depletion=0 | same    block 5 seq 3
tok-skipper-1 harvest 1 outside=12  | admitted  -            stale     4  36.00 | admitted  -            stale     4  36.00 | same    block 7 seq 4
tok-stranger harvest 1              | refused   credential   -         5      - | refused   credential   -         - refusal d859c3<745bd9 (no case) | DIFFERS block entry seq - known spec/ gap (F-4)
restock 5                           | admitted  -            applied   6  12.00 | admitted  -            applied   5  12.00 | DIFFERS block 9 seq 5 known spec/ gap (F-4)
close_season                        | admitted  -            applied   7  17.00 | admitted  -            applied   6  17.00 | DIFFERS block 10 seq 6 known spec/ gap (F-4)
survey                              | admitted  -            applied   8      - | admitted  -            applied   7      - | DIFFERS block 11 seq 7 known spec/ gap (F-4)

9 calls, 4 differ (4 the known spec/ gap, F-4)
12 entries:
  staged bay actuated be69f9<-
  landed bay actuated fd5df0<be69f9
  stock_seen bay actuated 9fdbde<fd5df0
  refusal bay observed ed9be4<9fdbde
  stock_seen bay observed b74084<ed9be4
  measurement None actuated 745bd9<-
  refusal None observed d859c3<745bd9
  restocked bay actuated 700f5b<b74084
  stock_seen bay actuated 26f3dd<700f5b
  stock_seen bay observed cdf164<26f3dd
  staged bay actuated ba9f51<cdf164
  stock_seen bay observed 211e44<ba9f51
chains: bay 10 Chain(ok=True, position=None, anchored=None); no case 2 Chain(ok=True, position=None, anchored=None)
export: 12 lines; the reader's check: True
lines: 9 for 9 calls, sink failures 0
time=2026-01-01T00:00:00+00:00 op=act case=bay kinds=admitted,applied hash=be69f974e3bcdd0ac71f155c0611a33312b0b58be0515264c1e7a2129429c442
time=2026-01-01T00:00:01+00:00 op=act case=bay kinds=admitted,applied hash=9fdbdeed81369c404f1f902909481ed304f260eb6e15849b49033108d4f3736e
time=2026-01-01T00:00:02+00:00 op=act case=bay kinds=refused,not permissible to the role hash=b74084b6c19bd171a89a9ac2b0ea409ba3c6fa0e12bfde093d3eb663e4b7b0e8
time=2026-01-01T00:00:03+00:00 op=act case=- kinds=admitted,applied hash=745bd976932aa990bec72e0cee5ad212960cdea25f64583d0a2c6b3cca8a51d4
time=2026-01-01T00:00:04+00:00 op=act case=bay kinds=admitted,stale
time=2026-01-01T00:00:05+00:00 op=act case=- kinds=refused,credential not verified hash=d859c3943aa0c04366dcd87a02ad764d38e48ab49b8453062fc9dc1f1db25b84
time=2026-01-01T00:00:05+00:00 op=act case=bay kinds=admitted,applied hash=cdf164a60dbc518baf0e817ad9ef72b08eba9033e1fdc04677b23728d41fe6e4
time=2026-01-01T00:00:06+00:00 op=act case=bay kinds=admitted,applied hash=211e449f6767941eabed90904ebd084657e613a20c9c43f66f5fced1c86f432d
time=2026-01-01T00:00:07+00:00 op=act case=bay kinds=admitted,applied

sequence season through the worker: 10 entries, chains True the replay's export the same: True
exit status 0
```

The tests, the run of 20:38:06 to 20:38:48, with E4b's five plants at assembly (E4's own was 19:54:59 to 19:55:41):

```text
notes/mission-3/closure/fishery/tests/test_ledger.py::test_c_b3_8_c_b3_9_each_chain_of_the_committed_entries_holds_through_the_node PASSED [  2%]
notes/mission-3/closure/fishery/tests/test_ledger.py::test_c_b3_9_the_export_checked_with_no_byoo_code_names_the_first_failure PASSED [  4%]
notes/mission-3/closure/fishery/tests/test_ledger.py::test_c_b3_9_the_export_s_reader_refuses_a_malformed_line_at_its_place[not JSON] PASSED [  6%]
notes/mission-3/closure/fishery/tests/test_ledger.py::test_c_b3_9_the_export_s_reader_refuses_a_malformed_line_at_its_place[a JSON non-object] PASSED [  9%]
notes/mission-3/closure/fishery/tests/test_ledger.py::test_c_b3_9_the_export_s_reader_refuses_a_malformed_line_at_its_place[no id] PASSED [ 11%]
notes/mission-3/closure/fishery/tests/test_ledger.py::test_c_b3_9_the_export_s_reader_refuses_a_malformed_line_at_its_place[non-canonical text] PASSED [ 13%]
notes/mission-3/closure/fishery/tests/test_ledger.py::test_c_b3_9_the_export_s_reader_refuses_a_malformed_line_at_its_place[an unhashable case] PASSED [ 15%]
notes/mission-3/closure/fishery/tests/test_ledger.py::test_c_b3_9_the_export_s_reader_refuses_a_malformed_line_at_its_place[a surrogate] PASSED [ 18%]
notes/mission-3/closure/fishery/tests/test_ledger.py::test_c_b3_9_the_export_s_reader_refuses_a_malformed_line_at_its_place[deep nesting] PASSED [ 20%]
notes/mission-3/closure/fishery/tests/test_ledger.py::test_c_b3_9_the_export_s_reader_refuses_a_malformed_line_at_its_place[None] PASSED [ 22%]
notes/mission-3/closure/fishery/tests/test_ledger.py::test_c_b3_9_the_export_s_reader_refuses_a_malformed_line_at_its_place[shown kind] PASSED [ 25%]
notes/mission-3/closure/fishery/tests/test_ledger.py::test_c_b3_9_the_export_s_reader_refuses_a_malformed_line_at_its_place[shown case] PASSED [ 27%]
notes/mission-3/closure/fishery/tests/test_ledger.py::test_c_b3_9_the_export_s_reader_refuses_a_malformed_line_at_its_place[shown provenance] PASSED [ 29%]
notes/mission-3/closure/fishery/tests/test_ledger.py::test_c_k5_the_process_rules_log_the_process_state_through_the_node PASSED [ 31%]
notes/mission-3/closure/fishery/tests/test_ledger.py::test_c_k6_the_domain_rule_logs_the_fact_actuated_or_observed_through_the_node PASSED [ 34%]
notes/mission-3/closure/fishery/tests/test_ledger.py::test_wp37_n1_each_assessment_is_recorded_with_its_versions_through_the_node PASSED [ 36%]
notes/mission-3/closure/fishery/tests/test_ledger.py::test_c_b3_16_c_b3_17_one_line_per_call_to_the_sink_through_the_node PASSED [ 38%]
notes/mission-3/closure/fishery/tests/test_ledger.py::test_s11_answer_4_a_failing_sink_changes_no_result PASSED [ 40%]
notes/mission-3/closure/fishery/tests/test_ledger.py::test_c_k5_c_k6_c_p4_2_refused_at_assembly[process-planted0-C-K5: the trigger 'surveyed_x' names no] PASSED [ 43%]
notes/mission-3/closure/fishery/tests/test_ledger.py::test_c_k5_c_k6_c_p4_2_refused_at_assembly[process-planted1-names no declared process kind] PASSED [ 45%]
notes/mission-3/closure/fishery/tests/test_ledger.py::test_c_k5_c_k6_c_p4_2_refused_at_assembly[process-planted2-names \\['skipper'\\]] PASSED [ 47%]
notes/mission-3/closure/fishery/tests/test_ledger.py::test_c_k5_c_k6_c_p4_2_refused_at_assembly[process-planted3-C-K5: .* names \\['stock'\\]] PASSED [ 50%]
notes/mission-3/closure/fishery/tests/test_ledger.py::test_c_k5_c_k6_c_p4_2_refused_at_assembly[domain-planted4-C-K6: .*'depletion'] PASSED [ 52%]
notes/mission-3/closure/fishery/tests/test_ledger.py::test_c_k5_c_k6_c_p4_2_refused_at_assembly[domain-planted5-names \\['position'\\]] PASSED [ 54%]
notes/mission-3/closure/fishery/tests/test_ledger.py::test_c_k5_c_k6_c_p4_2_refused_at_assembly[domain-planted6-'provenance'] PASSED [ 56%]
notes/mission-3/closure/fishery/tests/test_ledger.py::test_c_k5_c_k6_c_p4_2_refused_at_assembly[own-planted7-names the process event 'landed' \\(C-P4.2\\)] PASSED [ 59%]
notes/mission-3/closure/fishery/tests/test_ledger.py::test_c_k5_c_k6_c_p4_2_refused_at_assembly[own-planted8-no event of the base's \\(E4-G2\\)] PASSED [ 61%]
notes/mission-3/closure/fishery/tests/test_ledger.py::test_c_k5_c_k6_c_p4_2_refused_at_assembly[own-planted9-C-P4.5: .* \\['skipper'\\]] PASSED [ 63%]
notes/mission-3/closure/fishery/tests/test_ledger.py::test_c_k5_c_k6_c_p4_2_refused_at_assembly[own-planted10-C-P4.5: .*'depletion'] PASSED [ 65%]
notes/mission-3/closure/fishery/tests/test_ledger.py::test_c_k5_c_k6_c_p4_2_refused_at_assembly[own-planted11-\\['actor', 'hash'\\]] PASSED [ 68%]
notes/mission-3/closure/fishery/tests/test_ledger.py::test_c_k5_c_k6_c_p4_2_refused_at_assembly[own-planted12-C-P4.2: .* outside a coupling] PASSED [ 70%]
notes/mission-3/closure/fishery/tests/test_ledger.py::test_c_k5_c_k6_c_p4_2_refused_at_assembly[own-planted13-outside a] PASSED [ 72%]
notes/mission-3/closure/fishery/tests/test_ledger.py::test_c_k5_c_k6_a_malformed_slot_is_refused_naming_the_ledger_slot[fields None] PASSED [ 75%]
notes/mission-3/closure/fishery/tests/test_ledger.py::test_c_k5_c_k6_a_malformed_slot_is_refused_naming_the_ledger_slot[a bare string] PASSED [ 77%]
notes/mission-3/closure/fishery/tests/test_ledger.py::test_c_k5_c_k6_a_malformed_slot_is_refused_naming_the_ledger_slot[derive] PASSED [ 79%]
notes/mission-3/closure/fishery/tests/test_ledger.py::test_c_k5_c_k6_a_malformed_slot_is_refused_naming_the_ledger_slot[not a LogRule] PASSED [ 81%]
notes/mission-3/closure/fishery/tests/test_ledger.py::test_c_k5_c_k6_a_malformed_slot_is_refused_naming_the_ledger_slot[None rules] PASSED [ 84%]
notes/mission-3/closure/fishery/tests/test_ledger.py::test_c_k5_c_k6_a_malformed_slot_is_refused_naming_the_ledger_slot[None events] PASSED [ 86%]
notes/mission-3/closure/fishery/tests/test_ledger.py::test_c_k5_c_k6_a_malformed_slot_is_refused_naming_the_ledger_slot[an unhashable kind] PASSED [ 88%]
notes/mission-3/closure/fishery/tests/test_ledger.py::test_c_k5_c_k6_a_malformed_slot_is_refused_naming_the_ledger_slot[observation variables as a string] PASSED [ 90%]
notes/mission-3/closure/fishery/tests/test_ledger.py::test_c_k5_c_k6_a_malformed_slot_is_refused_naming_the_ledger_slot[a derived payload] PASSED [ 93%]
notes/mission-3/closure/fishery/tests/test_ledger.py::test_c_k5_c_k6_a_malformed_slot_is_refused_naming_the_ledger_slot[an unhashable field] PASSED [ 95%]
notes/mission-3/closure/fishery/tests/test_ledger.py::test_e4_g1_spec_s_entry_logs_a_declared_kind_observed PASSED [ 97%]
notes/mission-3/closure/fishery/tests/test_ledger.py::test_c_b3_8_the_season_s_ledger_through_the_worker_checks_and_its_replay_exports_alike PASSED [100%]
============================= 44 passed in 40.95s ==============================
```

## E4b: the ledger's version 2, its pipeline and the null's machinery

`sequenced.py` (trace `work-packages/WP36-E4b-trace.md`) runs on the cached CometBFT v0.38.17, one validator on 127.0.0.1, its node started and stopped by its own PID: E4's ledger sequence on `Stamped`, E4's logging carrier stamping each item, the version raised from index 4, each entry handed to a stub of the custodian's pipeline that cannot be reached for the sixth entry and loses the outcome of the third. The first six entries are version 1, with E4's hashes; the rest are version 2, each sequenced one with its index, its batch (under the null, its index) and place, and its block's time as both instants, and the refusal at entry's with its record's instants and the last resolution's $n$ alone. What the pipeline holds before the retry shows the lost entry at the next one's link in the chain of no case; the retry resends the two lines, and the pipeline then holds all twelve once.

Round B's harness change (E4b-G2) moves the hash of each refusal at entry's entry, which now covers the last resolution's $n$, and so the next link in the chain of no case; every other line stands. E1b's season run above now reads `8f8e29<-` and `60de23<8f8e29` for `8ea905<-` and `189494<8ea905`, and E4's run `78283b` for `d859c3`. WP35-C7c's pasted lines (`coverage/matrix-c7c.md`) move likewise; they stay as the record of its run.

```sh
uv run --frozen --with grpcio-tools==1.86.1 --with grpcio==1.86.1 --with protobuf==7.37.1 \
    --with websockets==17.4 python notes/mission-3/closure/fishery/sequenced.py
uv run --frozen --with grpcio-tools==1.86.1 --with grpcio==1.86.1 --with protobuf==7.37.1 \
    --with websockets==17.4 pytest notes/mission-3/closure/fishery/tests/test_sequenced.py -v
```

The run of Fri 01 Jan 2027, 21:11:47 to 21:11:59, after round B, pasted whole, with its exit status:

```text
sequence ledger at version 2 from index 4, a pipeline down and lost once
call                                | base (spec/)                             | node (CometBFT v0.38.17)
                                    | decision  refused by   move      n gauges | decision  refused by   move      n gauges |
open_season                         | admitted  -            applied   0  40.00 | admitted  -            applied   0  40.00 | same    block 2 seq 0
tok-skipper-1 harvest 4             | admitted  -            applied   1  40.00 | admitted  -            applied   1  40.00 | same    block 3 seq 1
tok-visitor harvest 1               | refused   harvest      -         2  36.00 | refused   harvest      -         2  36.00 | same    block 4 seq 2
tok-scientist None a_y              | admitted  -            applied   3 overcatch=0 depletion=0 | admitted  -            applied   3 overcatch=0 depletion=0 | same    block 5 seq 3
tok-skipper-1 harvest 1 outside=12  | admitted  -            stale     4  36.00 | admitted  -            stale     4  36.00 | same    block 7 seq 4
tok-stranger harvest 1              | refused   credential   -         5      - | refused   credential   -         - refusal 3c57a6<745bd9 (no case) | DIFFERS block entry seq - known spec/ gap (F-4)
restock 5                           | admitted  -            applied   6  12.00 | admitted  -            applied   5  12.00 | DIFFERS block 9 seq 5 known spec/ gap (F-4)
close_season                        | admitted  -            applied   7  17.00 | admitted  -            applied   6  17.00 | DIFFERS block 10 seq 6 known spec/ gap (F-4)
survey                              | admitted  -            applied   8      - | admitted  -            applied   7      - | DIFFERS block 11 seq 7 known spec/ gap (F-4)

9 calls, 4 differ (4 the known spec/ gap, F-4)
12 entries:
  v1 staged bay actuated be69f9<-
  v1 landed bay actuated fd5df0<be69f9
  v1 stock_seen bay actuated 9fdbde<fd5df0
  v1 refusal bay observed ed9be4<9fdbde
  v1 stock_seen bay observed b74084<ed9be4
  v1 measurement None actuated 745bd9<-
  v2 refusal None observed 3c57a6<745bd9 sequence=None batch=None place=None arrived=1798855907854953000 source=1798855907854953000
  v2 restocked bay actuated a01efe<b74084 sequence=5 batch=5 place=0 arrived=1798855916266623000 source=1798855916266623000
  v2 stock_seen bay actuated b53f12<a01efe sequence=5 batch=5 place=0 arrived=1798855916266623000 source=1798855916266623000
  v2 stock_seen bay observed 192d32<b53f12 sequence=5 batch=5 place=0 arrived=1798855916266623000 source=1798855916266623000
  v2 staged bay actuated 06520c<192d32 sequence=6 batch=6 place=0 arrived=1798855917303069000 source=1798855917303069000
  v2 stock_seen bay observed d5e4ec<06520c sequence=6 batch=6 place=0 arrived=1798855917303069000 source=1798855917303069000
chains: bay Chain(ok=True, position=None, anchored=None); no case Chain(ok=True, position=None, anchored=None)
the pipeline's answers: appended appended cannot be determined appended appended cannot be determined appended appended appended appended appended appended
held before the retry: {None: Chain(ok=False, position=0, anchored=None), 'bay': Chain(ok=True, position=None, anchored=None)}
the retry: appended appended held 12 of 12
exit status 0
```

The tests, the run of 21:12:16 to 21:12:28:

```text
notes/mission-3/closure/fishery/tests/test_sequenced.py::test_e4b_g1_version_2_is_covered_only_inside_the_block PASSED [  5%]
notes/mission-3/closure/fishery/tests/test_sequenced.py::test_c_b3_13_an_unreachable_pipeline_answers_cannot_be_determined_through_the_node PASSED [ 11%]
notes/mission-3/closure/fishery/tests/test_sequenced.py::test_c_b3_13_a_retry_resends_the_entry_as_written_and_forks_nothing PASSED [ 16%]
notes/mission-3/closure/fishery/tests/test_sequenced.py::test_c_b3_14_entries_of_two_versions_stay_intact_each_by_its_own_list_through_the_node PASSED [ 22%]
notes/mission-3/closure/fishery/tests/test_sequenced.py::test_c_b3_18_each_sequenced_event_carries_its_index_batch_place_and_instants_through_the_node PASSED [ 27%]
notes/mission-3/closure/fishery/tests/test_sequenced.py::test_c_b3_18_under_version_2_the_index_alone_moves_the_hash PASSED [ 33%]
notes/mission-3/closure/fishery/tests/test_sequenced.py::test_c_p4_7_the_null_each_request_its_own_batch_in_arrival_order_through_the_node PASSED [ 38%]
notes/mission-3/closure/fishery/tests/test_sequenced.py::test_c_p4_13_under_the_null_each_request_reads_the_state_the_previous_index_left PASSED [ 44%]
notes/mission-3/closure/fishery/tests/test_sequenced.py::test_c_b3_13_c_b3_14_a_pipeline_down_throughout_changes_no_result PASSED [ 50%]
notes/mission-3/closure/fishery/tests/test_sequenced.py::test_c_b3_18_a_refusal_s_source_sent_as_no_instant_is_none[nan] PASSED [ 55%]
notes/mission-3/closure/fishery/tests/test_sequenced.py::test_c_b3_18_a_refusal_s_source_sent_as_no_instant_is_none[inf] PASSED [ 61%]
notes/mission-3/closure/fishery/tests/test_sequenced.py::test_c_b3_18_a_refusal_s_source_sent_as_no_instant_is_none[1.5] PASSED [ 66%]
notes/mission-3/closure/fishery/tests/test_sequenced.py::test_c_b3_18_a_refusal_s_source_sent_as_no_instant_is_none[noon] PASSED [ 72%]
notes/mission-3/closure/fishery/tests/test_sequenced.py::test_c_b3_13_a_pipeline_s_answer_but_a_quiet_append_is_cannot_be_determined[declined] PASSED [ 77%]
notes/mission-3/closure/fishery/tests/test_sequenced.py::test_c_b3_13_a_pipeline_s_answer_but_a_quiet_append_is_cannot_be_determined[False] PASSED [ 83%]
notes/mission-3/closure/fishery/tests/test_sequenced.py::test_c_b3_13_a_pipeline_s_answer_but_a_quiet_append_is_cannot_be_determined[0] PASSED [ 88%]
notes/mission-3/closure/fishery/tests/test_sequenced.py::test_c_b3_13_a_pipeline_s_answer_but_a_quiet_append_is_cannot_be_determined[said3] PASSED [ 94%]
notes/mission-3/closure/fishery/tests/test_sequenced.py::test_c_b3_13_another_line_under_a_held_id_is_refused PASSED [100%]
============================= 18 passed in 11.91s ==============================
```

## E1c: the two blocks, the kinds of fact, a deviation's record and identity-less repeats

`declared.py` (trace `work-packages/WP36-E1c-trace.md`) runs on the cached CometBFT v0.38.17, one validator on 127.0.0.1, each node started and stopped by its own PID. The blocks sequence runs on the carrier twice, under E1b's ledger slot and under an empty one: the bay and the cove started at the lifecycle's entry, the shoal's start refused for the role, five landings moving the bay's AICC loop round its four steps and on, the start action refused on the open bay and re-entering the closed cove's season, then three early closes at the cove, a deviation place: by a role not granted it, with no rationale, and admitted; last, the warden starts the shoal, so the three cases end at three positions. Each log holds its own entries and the deviation's; the empty slot's holds the deviation's alone. The repeat sends two identity-less harvests in one group under C5's count of three, so the first is pooled while the second arrives; each carries entry's own nonce, and both resolve, at $n$ 1 and 2, in one block.

```sh
uv run --frozen --with grpcio-tools==1.86.1 --with grpcio==1.86.1 --with protobuf==7.37.1 \
    --with websockets==17.4 python notes/mission-3/closure/fishery/declared.py
uv run --frozen --with grpcio-tools==1.86.1 --with grpcio==1.86.1 --with protobuf==7.37.1 \
    --with websockets==17.4 pytest notes/mission-3/closure/fishery/tests/test_declared.py -v
```

The run of Fri 01 Jan 2027, 22:55:36 to 22:56:13, after round B, pasted whole, with its exit status:

```text
sequence blocks, under E1b's ledger slot
call                                | base (spec/)                             | node (CometBFT v0.38.17)
                                    | decision  refused by   move      n gauges | decision  refused by   move      n gauges |
open_season                         | admitted  -            applied   0 open/ask | admitted  -            applied   0 open/ask | same    block 2 seq 0
tok-skipper-1 shoal open_season     | refused   open_season  -         1      - | refused   open_season  -         1      - | same    block 3 seq 1
cove open_season                    | admitted  -            applied   2 open/ask | admitted  -            applied   2 open/ask | same    block 4 seq 2
tok-skipper-1 harvest 1             | admitted  -            applied   3 open/ingest | admitted  -            applied   3 open/ingest | same    block 5 seq 3
tok-skipper-1 harvest 1             | admitted  -            applied   4 open/conform | admitted  -            applied   4 open/conform | same    block 6 seq 4
tok-skipper-1 harvest 1             | admitted  -            applied   5 open/confirm | admitted  -            applied   5 open/confirm | same    block 7 seq 5
tok-skipper-1 harvest 1             | admitted  -            applied   6 open/ask | admitted  -            applied   6 open/ask | same    block 8 seq 6
tok-skipper-1 harvest 1             | admitted  -            applied   7 open/ingest | admitted  -            applied   7 open/ingest | same    block 9 seq 7
open_season                         | refused   open_season/open_season -         8 open/ingest | refused   open_season/open_season -         8 open/ingest | same    block 10 seq 8
cove close_season                   | admitted  -            applied   9 closed | admitted  -            applied   9 closed | same    block 11 seq 9
cove open_season                    | admitted  -            applied  10 open/ask | admitted  -            applied  10 open/ask | same    block 12 seq 10
tok-skipper-1 cove close_early storm warning| refused   close_early  -        11 open/ask | refused   close_early  -        11 open/ask | same    block 13 seq 11
cove close_early                    | refused   close_early  -        12 open/ask | refused   close_early  -        12 open/ask | same    block 14 seq 12
cove close_early storm warning      | admitted  -            applied  13 closed | admitted  -            applied  13 closed | same    block 15 seq 13
shoal open_season                   | admitted  -            applied  14 open/ask | admitted  -            applied  14 open/ask | same    block 16 seq 14

15 calls, 0 differ
  refusal shoal observed
  landed bay observed
  landed bay observed
  landed bay observed
  landed bay observed
  landed bay observed
  refusal bay observed
  refusal cove observed
  refusal cove observed
  deviation cove deviation
sequence blocks, under an empty ledger slot
call                                | base (spec/)                             | node (CometBFT v0.38.17)
                                    | decision  refused by   move      n gauges | decision  refused by   move      n gauges |
open_season                         | admitted  -            applied   0 open/ask | admitted  -            applied   0 open/ask | same    block 2 seq 0
tok-skipper-1 shoal open_season     | refused   open_season  -         1      - | refused   open_season  -         1      - | same    block 3 seq 1
cove open_season                    | admitted  -            applied   2 open/ask | admitted  -            applied   2 open/ask | same    block 4 seq 2
tok-skipper-1 harvest 1             | admitted  -            applied   3 open/ingest | admitted  -            applied   3 open/ingest | same    block 5 seq 3
tok-skipper-1 harvest 1             | admitted  -            applied   4 open/conform | admitted  -            applied   4 open/conform | same    block 6 seq 4
tok-skipper-1 harvest 1             | admitted  -            applied   5 open/confirm | admitted  -            applied   5 open/confirm | same    block 7 seq 5
tok-skipper-1 harvest 1             | admitted  -            applied   6 open/ask | admitted  -            applied   6 open/ask | same    block 8 seq 6
tok-skipper-1 harvest 1             | admitted  -            applied   7 open/ingest | admitted  -            applied   7 open/ingest | same    block 9 seq 7
open_season                         | refused   open_season/open_season -         8 open/ingest | refused   open_season/open_season -         8 open/ingest | same    block 10 seq 8
cove close_season                   | admitted  -            applied   9 closed | admitted  -            applied   9 closed | same    block 11 seq 9
cove open_season                    | admitted  -            applied  10 open/ask | admitted  -            applied  10 open/ask | same    block 12 seq 10
tok-skipper-1 cove close_early storm warning| refused   close_early  -        11 open/ask | refused   close_early  -        11 open/ask | same    block 13 seq 11
cove close_early                    | refused   close_early  -        12 open/ask | refused   close_early  -        12 open/ask | same    block 14 seq 12
cove close_early storm warning      | admitted  -            applied  13 closed | admitted  -            applied  13 closed | same    block 15 seq 13
shoal open_season                   | admitted  -            applied  14 open/ask | admitted  -            applied  14 open/ask | same    block 16 seq 14

15 calls, 0 differ
  deviation cove deviation

sequence repeat, two identity-less harvests in one batch of 3
call                                | base (spec/)                             | node (CometBFT v0.38.17)
                                    | decision  refused by   move      n gauges | decision  refused by   move      n gauges |
open_season bay warden              | admitted  -            applied   0  40.00 | admitted  -            applied   0  40.00 | same    block 2 seq 0
harvest 2 bay skipper-1             | admitted  -            applied   1  40.00 | admitted  -            applied   1  40.00 | same    block 2 seq 1
harvest 2 bay skipper-1             | admitted  -            applied   2  38.00 | admitted  -            applied   2  38.00 | same    block 2 seq 2

3 calls, 0 differ
exit status 0
```

The tests, the run of 22:56:13 to 22:56:51:

```text
notes/mission-3/closure/fishery/tests/test_declared.py::test_c_p2_1_c_p2_10_starts_re_entry_and_a_repeated_loop_through_the_node PASSED [  2%]
notes/mission-3/closure/fishery/tests/test_declared.py::test_c_p2_1_c_p2_2_c_p2_10_the_blocks_refused_at_assembly[planted0-a third block form] PASSED [  4%]
notes/mission-3/closure/fishery/tests/test_declared.py::test_c_p2_1_c_p2_2_c_p2_10_the_blocks_refused_at_assembly[planted1-outside a stage] PASSED [  7%]
notes/mission-3/closure/fishery/tests/test_declared.py::test_c_p2_1_c_p2_2_c_p2_10_the_blocks_refused_at_assembly[planted2-outside a stage] PASSED [  9%]
notes/mission-3/closure/fishery/tests/test_declared.py::test_c_p2_1_c_p2_2_c_p2_10_the_blocks_refused_at_assembly[planted3-inside the step] PASSED [ 12%]
notes/mission-3/closure/fishery/tests/test_declared.py::test_c_p2_1_c_p2_2_c_p2_10_the_blocks_refused_at_assembly[planted4-is not a stage] PASSED [ 14%]
notes/mission-3/closure/fishery/tests/test_declared.py::test_c_p2_1_c_p2_2_c_p2_10_the_blocks_refused_at_assembly[planted5-in no lifecycle] PASSED [ 17%]
notes/mission-3/closure/fishery/tests/test_declared.py::test_c_p2_1_c_p2_2_c_p2_10_the_blocks_refused_at_assembly[planted6-at the entry] PASSED [ 19%]
notes/mission-3/closure/fishery/tests/test_declared.py::test_c_p2_1_c_p2_2_c_p2_10_the_blocks_refused_at_assembly[None-malformed] PASSED [ 21%]
notes/mission-3/closure/fishery/tests/test_declared.py::test_c_p2_1_c_p2_2_c_p2_10_the_blocks_refused_at_assembly[planted8-malformed] PASSED [ 24%]
notes/mission-3/closure/fishery/tests/test_declared.py::test_c_p2_1_c_p2_2_c_p2_10_the_blocks_refused_at_assembly[planted9-no stages or steps] PASSED [ 26%]
notes/mission-3/closure/fishery/tests/test_declared.py::test_c_p2_1_c_p2_2_c_p2_10_the_blocks_refused_at_assembly[planted10-no stages or steps] PASSED [ 29%]
notes/mission-3/closure/fishery/tests/test_declared.py::test_c_p2_10_a_start_action_whose_position_map_fails_is_refused_at_assembly[<lambda>0] PASSED [ 31%]
notes/mission-3/closure/fishery/tests/test_declared.py::test_c_p2_10_a_start_action_whose_position_map_fails_is_refused_at_assembly[<lambda>1] PASSED [ 34%]
notes/mission-3/closure/fishery/tests/test_declared.py::test_c_p1_2_c_p1_3_c_p1_6_c_p1_8_the_world_model_refused_at_assembly[planted0-'stock' names 0 authorities] PASSED [ 36%]
notes/mission-3/closure/fishery/tests/test_declared.py::test_c_p1_2_c_p1_3_c_p1_6_c_p1_8_the_world_model_refused_at_assembly[planted1-'stock' names 2 authorities] PASSED [ 39%]
notes/mission-3/closure/fishery/tests/test_declared.py::test_c_p1_2_c_p1_3_c_p1_6_c_p1_8_the_world_model_refused_at_assembly[planted2-'catch' declares no refused-confirm status] PASSED [ 41%]
notes/mission-3/closure/fishery/tests/test_declared.py::test_c_p1_2_c_p1_3_c_p1_6_c_p1_8_the_world_model_refused_at_assembly[planted3-'catch' declares no refused-confirm status] PASSED [ 43%]
notes/mission-3/closure/fishery/tests/test_declared.py::test_c_p1_2_c_p1_3_c_p1_6_c_p1_8_the_world_model_refused_at_assembly[planted4-derived with no inputs] PASSED [ 46%]
notes/mission-3/closure/fishery/tests/test_declared.py::test_c_p1_2_c_p1_3_c_p1_6_c_p1_8_the_world_model_refused_at_assembly[planted5-derived but declared 'write'] PASSED [ 48%]
notes/mission-3/closure/fishery/tests/test_declared.py::test_c_p1_2_c_p1_3_c_p1_6_c_p1_8_the_world_model_refused_at_assembly[planted6-derived but declared 'read'] PASSED [ 51%]
notes/mission-3/closure/fishery/tests/test_declared.py::test_c_p1_2_c_p1_3_c_p1_6_c_p1_8_the_world_model_refused_at_assembly[planted7-undeclared] PASSED [ 53%]
notes/mission-3/closure/fishery/tests/test_declared.py::test_c_p1_2_c_p1_3_c_p1_6_c_p1_8_the_world_model_refused_at_assembly[planted8-does 'record'] PASSED [ 56%]
notes/mission-3/closure/fishery/tests/test_declared.py::test_c_p1_2_c_p1_3_c_p1_6_c_p1_8_the_world_model_refused_at_assembly[planted9-two kinds named 'stock'] PASSED [ 58%]
notes/mission-3/closure/fishery/tests/test_declared.py::test_c_p1_2_c_p1_3_c_p1_6_c_p1_8_the_world_model_refused_at_assembly[planted10-'stock' names no authority] PASSED [ 60%]
notes/mission-3/closure/fishery/tests/test_declared.py::test_c_p1_2_c_p1_3_c_p1_6_c_p1_8_the_world_model_refused_at_assembly[planted11-no comparable version] PASSED [ 63%]
notes/mission-3/closure/fishery/tests/test_declared.py::test_c_p1_2_c_p1_3_c_p1_6_c_p1_8_the_world_model_refused_at_assembly[planted12-no comparable version] PASSED [ 65%]
notes/mission-3/closure/fishery/tests/test_declared.py::test_c_p1_2_c_p1_3_c_p1_6_c_p1_8_the_world_model_refused_at_assembly[planted13-no comparable version] PASSED [ 68%]
notes/mission-3/closure/fishery/tests/test_declared.py::test_c_p1_2_c_p1_3_c_p1_6_c_p1_8_the_world_model_refused_at_assembly[planted14-no comparable version] PASSED [ 70%]
notes/mission-3/closure/fishery/tests/test_declared.py::test_c_p1_2_c_p1_3_c_p1_6_c_p1_8_the_world_model_refused_at_assembly[planted15-malformed] PASSED [ 73%]
notes/mission-3/closure/fishery/tests/test_declared.py::test_c_p1_2_c_p1_3_c_p1_6_c_p1_8_the_world_model_refused_at_assembly[planted16-0 auth] PASSED [ 75%]
notes/mission-3/closure/fishery/tests/test_declared.py::test_c_p1_3_c_p1_6_each_status_assembles_and_two_versions_report_each[deferred] PASSED [ 78%]
notes/mission-3/closure/fishery/tests/test_declared.py::test_c_p1_3_c_p1_6_each_status_assembles_and_two_versions_report_each[staged] PASSED [ 80%]
notes/mission-3/closure/fishery/tests/test_declared.py::test_c_p1_3_c_p1_6_each_status_assembles_and_two_versions_report_each[compensated] PASSED [ 82%]
notes/mission-3/closure/fishery/tests/test_declared.py::test_c_p4_1_c_p2_7_a_declared_deviation_is_logged_whatever_the_slot_through_the_node PASSED [ 85%]
notes/mission-3/closure/fishery/tests/test_declared.py::test_c_p4_1_a_slot_naming_the_deviation_logs_it_once PASSED [ 87%]
notes/mission-3/closure/fishery/tests/test_declared.py::test_c_p2_7_c_b5_26_a_blank_rationale_is_refused_and_a_repeat_is_logged_once PASSED [ 90%]
notes/mission-3/closure/fishery/tests/test_declared.py::test_c_k1_6_a_deviation_place_with_no_grant_is_refused_at_assembly[grants0-'close_early' has no role granted] PASSED [ 92%]
notes/mission-3/closure/fishery/tests/test_declared.py::test_c_k1_6_a_deviation_place_with_no_grant_is_refused_at_assembly[None-malformed] PASSED [ 95%]
notes/mission-3/closure/fishery/tests/test_declared.py::test_c_k1_6_a_deviation_place_with_no_grant_is_refused_at_assembly[grants2-malformed] PASSED [ 97%]
notes/mission-3/closure/fishery/tests/test_declared.py::test_c_b5_26_two_identity_less_calls_sent_while_the_first_waits_are_two_moves_through_the_node PASSED [100%]
============================= 41 passed in 36.98s ==============================
```

## E4c: C-B3.18's one-batch fixture

`batched.py` (trace `work-packages/WP36-E4c-trace.md`) runs on the cached CometBFT v0.38.17, one validator on 127.0.0.1, its node started and stopped by its own PID, with the actuator worker beside it. E4b's `Stamped` runs on WP35-C6's worker application, where a write replies queued and the worker's receipt settles it at its own index, and each batch is held to a count of three sequenced items, as WP35-C5's count rule holds it. Three requests, sent without waiting, make the first batch; the season's opening is queued and raises no entry until its receipt, and the two refusals carry places 1 and 2. A request refused at entry is linked in a block of its own, in no batch, with its record's instants and the last resolution's $n$. Once the worker's receipt of the opening is pooled, two requests are sent without waiting, and the receipt and they make the second batch: the opening's entry at the receipt's index, then the two refusals, the indices 3 to 5 at places 0 to 2, each with the block's time as both instants (M5's clock item not being built; gap 9).

```sh
uv run --frozen --with grpcio-tools==1.86.1 --with grpcio==1.86.1 --with protobuf==7.37.1 \
    --with websockets==17.4 python notes/mission-3/closure/fishery/batched.py
uv run --frozen --with grpcio-tools==1.86.1 --with grpcio==1.86.1 --with protobuf==7.37.1 \
    --with websockets==17.4 pytest notes/mission-3/closure/fishery/tests/test_batched.py -v
```

The run of Fri 01 Jan 2027, 22:42:11 to 22:42:16, after round A, pasted whole, with its exit status:

```text
C-B3.18's fixture under a count of 3, the worker beside the node
  open_season                  admitted  queued   n  0 block 2 seq 0
  tok-visitor harvest 1        refused   -        n  1 block 2 seq 1
  tok-scientist harvest 1      refused   -        n  2 block 2 seq 2
  tok-stranger harvest 1       refused   -        n  - block entry seq -
  tok-visitor harvest 2        refused   -        n  3 block 4 seq 4
  tok-scientist harvest 2      refused   -        n  4 block 4 seq 5
  the worker receipt, opening            applied       block 4 seq 3
6 entries:
  v2 refusal bay observed 4d6109<- sequence=1 batch=0 place=1 arrived=1798861333326906000 source=1798861333326906000
  v2 refusal bay observed 0f1eb0<4d6109 sequence=2 batch=0 place=2 arrived=1798861333326906000 source=1798861333326906000
  v2 refusal None observed 56ff2c<- sequence=None batch=None place=None arrived=1798861334492785000 source=1798861334492785000
  v2 staged bay actuated 829548<0f1eb0 sequence=3 batch=1 place=0 arrived=1798861335411401000 source=1798861335411401000
  v2 refusal bay observed b279f2<829548 sequence=4 batch=1 place=1 arrived=1798861335411401000 source=1798861335411401000
  v2 refusal bay observed 67012f<b279f2 sequence=5 batch=1 place=2 arrived=1798861335411401000 source=1798861335411401000
chains: bay Chain(ok=True, position=None, anchored=None); no case Chain(ok=True, position=None, anchored=None)
exit status 0
```

The tests, the run of 22:41:52 to 22:41:58:

```text
notes/mission-3/closure/fishery/tests/test_batched.py::test_c_p4_8_a_count_of_three_sent_without_waiting_closes_each_batch_at_its_third_item PASSED [ 16%]
notes/mission-3/closure/fishery/tests/test_batched.py::test_c_b3_18_the_worker_s_receipt_and_two_requests_in_one_batch_each_carry_their_fields PASSED [ 33%]
notes/mission-3/closure/fishery/tests/test_batched.py::test_c_b3_18_the_refusal_at_entry_before_the_batch_carries_its_instants_and_the_last_n PASSED [ 50%]
notes/mission-3/closure/fishery/tests/test_batched.py::test_c_p4_13_each_request_in_a_batch_reads_the_state_the_previous_index_left PASSED [ 66%]
notes/mission-3/closure/fishery/tests/test_batched.py::test_the_fixture_stops_at_the_worker_s_error_or_a_missing_receipt PASSED [ 83%]
notes/mission-3/closure/fishery/tests/test_batched.py::test_c_p4_8_a_proposal_short_of_the_count_or_past_it_is_rejected PASSED [100%]
============================== 6 passed in 5.16s ===============================
```

## K2: the one command

Every test of the closure, in one command: the fishery's folder (the table's check and every unit's tests through the node), the adapter and the image (WP36's D-3). It runs on the cached CometBFT v0.38.17, one validator on 127.0.0.1, each node started and stopped by its own PID, with the round trip's four pins (the lock's `roundtrip` group) and the adapter's two:

```sh
uv run --frozen --group roundtrip --with mcp==2.4.1 --with click==8.5.1 \
    pytest -p no:cacheprovider notes/mission-3/closure -v
```

The run of Fri 01 Jan 2027, 23:59:47 to Sat 02 Jan 2027, 00:07:18 (trace `work-packages/WP36-K2-trace.md`), with `PYTHONDONTWRITEBYTECODE=1`, pasted whole with its exit status; the session header's two machine paths are replaced by the names in angle brackets. The earlier units' runs above stand. K2's round A later added two cases to `tests/test_table.py`, so the same command now collects 309; the two run green in `work-packages/WP36-K2-trace.md` (call 21).

```text
start Fri Jan  1 23:59:47 EST 2027
Installed 4 packages in 19ms
============================= test session starts ==============================
platform darwin -- Python 3.12.12, pytest-9.2.0, pluggy-1.7.0 -- <uv's temporary environment>/bin/python
rootdir: <the worktree>
configfile: pyproject.toml
plugins: anyio-4.17.0
collecting ... collected 307 items

notes/mission-3/closure/adapter/tests/test_adapter.py::test_c_b5_1_and_c_b5_19_five_operations_and_one_file_touches_the_sdk PASSED [  0%]
notes/mission-3/closure/adapter/tests/test_adapter.py::test_s12_an_mcp_client_plays_a_move_and_reads_the_listing_through_the_node PASSED [  0%]
notes/mission-3/closure/adapter/tests/test_adapter.py::test_s12_the_command_line_plays_a_move_and_reads_the_listing_through_the_node PASSED [  0%]
notes/mission-3/closure/adapter/tests/test_adapter.py::test_c_b5_20_both_adapters_give_the_same_body_for_the_same_call PASSED [  1%]
notes/mission-3/closure/adapter/tests/test_adapter.py::test_c_b5_22_the_tool_list_is_the_listing_less_the_first_stage_s_refusals PASSED [  1%]
notes/mission-3/closure/adapter/tests/test_adapter.py::test_s12_c1_malformed_calls_and_a_node_out_of_reach_are_refused_not_raised PASSED [  1%]
notes/mission-3/closure/adapter/tests/test_adapter.py::test_s12_c1_a_reply_cut_or_garbled_is_the_node_s_code_failure[reply0] PASSED [  2%]
notes/mission-3/closure/adapter/tests/test_adapter.py::test_s12_c1_a_reply_cut_or_garbled_is_the_node_s_code_failure[reply1] PASSED [  2%]
notes/mission-3/closure/adapter/tests/test_adapter.py::test_s12_c1_a_reply_cut_or_garbled_is_the_node_s_code_failure[reply2] PASSED [  2%]
notes/mission-3/closure/adapter/tests/test_adapter.py::test_s12_c1_a_reply_cut_or_garbled_is_the_node_s_code_failure[reply3] PASSED [  3%]
notes/mission-3/closure/adapter/tests/test_adapter.py::test_s12_c1_a_reply_cut_or_garbled_is_the_node_s_code_failure[reply4] PASSED [  3%]
notes/mission-3/closure/adapter/tests/test_adapter.py::test_s12_c1_a_reply_cut_or_garbled_is_the_node_s_code_failure[None] PASSED [  3%]
notes/mission-3/closure/adapter/tests/test_adapter_rest.py::test_c_b5_21_the_wire_s_checks_on_both_adapters PASSED [  4%]
notes/mission-3/closure/adapter/tests/test_adapter_rest.py::test_c_b5_2_an_unreachable_authority_refuses_each_of_the_five_first PASSED [  4%]
notes/mission-3/closure/adapter/tests/test_adapter_rest.py::test_c_b5_5_a_read_copies_no_fact_and_a_fact_read_is_a_granted_action PASSED [  4%]
notes/mission-3/closure/adapter/tests/test_adapter_rest.py::test_c_b5_22_a_fetch_is_one_listing_calling_no_oracle PASSED [  5%]
notes/mission-3/closure/adapter/tests/test_adapter_rest.py::test_c_b5_20_every_refusal_type_gives_one_body_on_both_adapters PASSED [  5%]
notes/mission-3/closure/adapter/tests/test_adapter_rest.py::test_item_6_an_act_whose_reply_is_lost_cannot_be_determined_its_fate_read_from_the_case PASSED [  5%]
notes/mission-3/closure/adapter/tests/test_adapter_rest.py::test_item_7_an_act_too_big_to_carry_is_a_malformed_draft PASSED [  6%]
notes/mission-3/closure/adapter/tests/test_adapter_rest.py::test_item_7_a_garbled_refusal_and_a_key_not_hex_are_refused_with_their_own_type PASSED [  6%]
notes/mission-3/closure/adapter/tests/test_adapter_rest.py::test_item_7_from_env_starts_and_stops_the_node_with_the_seam PASSED [  6%]
notes/mission-3/closure/adapter/tests/test_adapter_rest.py::test_item_6_an_act_the_node_refuses_as_byoo_s_own_fault_is_code_failure PASSED [  7%]
notes/mission-3/closure/fishery/tests/test_applied.py::test_c_b4_1_the_stand_in_authority_gives_exactly_one_of_three_replies PASSED [  7%]
notes/mission-3/closure/fishery/tests/test_applied.py::test_the_season_matches_the_base_but_for_the_rules_spec_cannot_hold PASSED [  7%]
notes/mission-3/closure/fishery/tests/test_applied.py::test_c_k4_7_every_bound_rule_judged_and_each_broken_one_named_through_the_node PASSED [  8%]
notes/mission-3/closure/fishery/tests/test_applied.py::test_carried_item_3_a_settled_writes_entries_name_the_calls_actor PASSED [  8%]
notes/mission-3/closure/fishery/tests/test_applied.py::test_carried_item_4_a_restart_rebuilds_results_ledger_and_app_hash_with_no_sensor_read PASSED [  8%]
notes/mission-3/closure/fishery/tests/test_applied.py::test_carried_item_2_the_listing_through_abci_query_conforms PASSED [  9%]
notes/mission-3/closure/fishery/tests/test_applied.py::test_c_k4_7_an_estimate_of_no_value_is_refused_where_a_bound_rule_refuses_and_malformed_always PASSED [  9%]
notes/mission-3/closure/fishery/tests/test_applied.py::test_the_09_55_rule_a_case_of_no_text_is_refused_not_a_crash PASSED [  9%]
notes/mission-3/closure/fishery/tests/test_applied.py::test_an_unreadable_input_reads_unknown_before_the_measure_warned_alone_refused_when_bound PASSED [ 10%]
notes/mission-3/closure/fishery/tests/test_applied.py::test_c_b2_4_a_malformed_output_over_readable_inputs_is_refused_under_every_form PASSED [ 10%]
notes/mission-3/closure/fishery/tests/test_applied.py::test_an_input_of_a_case_not_the_fishery_s_is_left_alone PASSED [ 10%]
notes/mission-3/closure/fishery/tests/test_applied.py::test_a_bool_is_of_no_form_and_an_input_of_no_numeric_shape_is_left_alone PASSED [ 11%]
notes/mission-3/closure/fishery/tests/test_batched.py::test_c_p4_8_a_count_of_three_sent_without_waiting_closes_each_batch_at_its_third_item PASSED [ 11%]
notes/mission-3/closure/fishery/tests/test_batched.py::test_c_b3_18_the_worker_s_receipt_and_two_requests_in_one_batch_each_carry_their_fields PASSED [ 11%]
notes/mission-3/closure/fishery/tests/test_batched.py::test_c_b3_18_the_refusal_at_entry_before_the_batch_carries_its_instants_and_the_last_n PASSED [ 12%]
notes/mission-3/closure/fishery/tests/test_batched.py::test_c_p4_13_each_request_in_a_batch_reads_the_state_the_previous_index_left PASSED [ 12%]
notes/mission-3/closure/fishery/tests/test_batched.py::test_the_fixture_stops_at_the_worker_s_error_or_a_missing_receipt PASSED [ 12%]
notes/mission-3/closure/fishery/tests/test_batched.py::test_c_p4_8_a_proposal_short_of_the_count_or_past_it_is_rejected PASSED [ 13%]
notes/mission-3/closure/fishery/tests/test_declaration.py::test_records_gauges_and_tokens PASSED [ 13%]
notes/mission-3/closure/fishery/tests/test_declaration.py::test_c_k2_3_conditions_observe_declared_kinds PASSED [ 13%]
notes/mission-3/closure/fishery/tests/test_declaration.py::test_c_k2_1_the_coupling_names_no_role_metric_or_trigger PASSED [ 14%]
notes/mission-3/closure/fishery/tests/test_declaration.py::test_c_k2_5_writes_lie_within_each_stage_scope PASSED [ 14%]
notes/mission-3/closure/fishery/tests/test_declaration.py::test_c_k3_1_to_c_k3_3_every_measure_input_is_bound_to_a_declared_kind PASSED [ 14%]
notes/mission-3/closure/fishery/tests/test_declaration.py::test_c_p3_3_each_metric_is_compared_with_its_range PASSED [ 14%]
notes/mission-3/closure/fishery/tests/test_declaration.py::test_c_k3_6_the_estimate_from_one_binding_with_the_move_update PASSED [ 15%]
notes/mission-3/closure/fishery/tests/test_declaration.py::test_gap_e1a_g1_spec_estimates_an_update_move_with_no_change PASSED [ 15%]
notes/mission-3/closure/fishery/tests/test_declaration.py::test_c_p3_5_several_rules_each_with_its_own_weighting PASSED [ 15%]
notes/mission-3/closure/fishery/tests/test_declaration.py::test_c_p3_5_and_c_k4_3_a_malformed_rule_or_binding_is_refused[plant0-'wide' names an absent] PASSED [ 16%]
notes/mission-3/closure/fishery/tests/test_declaration.py::test_c_p3_5_and_c_k4_3_a_malformed_rule_or_binding_is_refused[plant1-undeclared rule 'nothing'] PASSED [ 16%]
notes/mission-3/closure/fishery/tests/test_declaration.py::test_c_p3_5_and_c_k4_3_a_malformed_rule_or_binding_is_refused[plant2-undeclared action 'trawling'] PASSED [ 16%]
notes/mission-3/closure/fishery/tests/test_declaration.py::test_c_p3_5_and_c_k4_3_a_malformed_rule_or_binding_is_refused[plant3-'survey' is a read] PASSED [ 17%]
notes/mission-3/closure/fishery/tests/test_declaration.py::test_c_p3_5_and_c_k4_3_a_malformed_rule_or_binding_is_refused[plant4-'shown' is universal and named] PASSED [ 17%]
notes/mission-3/closure/fishery/tests/test_declaration.py::test_c_p3_5_and_c_k4_3_a_malformed_rule_or_binding_is_refused[plant5-undeclared rule 'nothing'] PASSED [ 17%]
notes/mission-3/closure/fishery/tests/test_declaration.py::test_c_p3_5_a_fourth_form_rule_needs_a_positive_coefficient_and_scale PASSED [ 18%]
notes/mission-3/closure/fishery/tests/test_declaration.py::test_c_p5_1_and_c_p5_3_the_roles_are_declared_and_mapped PASSED [ 18%]
notes/mission-3/closure/fishery/tests/test_declaration.py::test_c_p5_2_the_roles_part_holds_no_identity PASSED [ 18%]
notes/mission-3/closure/fishery/tests/test_declaration.py::test_the_roles_each_actor_holds PASSED [ 19%]
notes/mission-3/closure/fishery/tests/test_declaration.py::test_c_k1_3_every_action_has_a_declared_grant PASSED [ 19%]
notes/mission-3/closure/fishery/tests/test_declaration.py::test_c_k1_5_and_c_p5_4_role_membership_of_role_action_stage[skipper-1-harvest-open-True] PASSED [ 19%]
notes/mission-3/closure/fishery/tests/test_declaration.py::test_c_k1_5_and_c_p5_4_role_membership_of_role_action_stage[skipper-1-harvest-closed-False] PASSED [ 20%]
notes/mission-3/closure/fishery/tests/test_declaration.py::test_c_k1_5_and_c_p5_4_role_membership_of_role_action_stage[warden-open_season-None-True] PASSED [ 20%]
notes/mission-3/closure/fishery/tests/test_declaration.py::test_c_k1_5_and_c_p5_4_role_membership_of_role_action_stage[skipper-1-open_season-None-False] PASSED [ 20%]
notes/mission-3/closure/fishery/tests/test_declaration.py::test_c_k1_5_and_c_p5_4_role_membership_of_role_action_stage[scientist-restock-open-True] PASSED [ 21%]
notes/mission-3/closure/fishery/tests/test_declaration.py::test_c_k1_5_and_c_p5_4_role_membership_of_role_action_stage[visitor-restock-open-False] PASSED [ 21%]
notes/mission-3/closure/fishery/tests/test_declaration.py::test_c_k1_5_and_c_p5_4_role_membership_of_role_action_stage[skipper-2-survey-open-False] PASSED [ 21%]
notes/mission-3/closure/fishery/tests/test_declaration.py::test_c_k1_5_and_c_p5_4_role_membership_of_role_action_stage[scientist-survey-closed-True] PASSED [ 22%]
notes/mission-3/closure/fishery/tests/test_declaration.py::test_c_k1_5_and_c_p5_4_role_membership_of_role_action_stage[warden-survey-closed-True] PASSED [ 22%]
notes/mission-3/closure/fishery/tests/test_declaration.py::test_c_k1_5_and_c_p5_4_role_membership_of_role_action_stage[warden-survey-open-False] PASSED [ 22%]
notes/mission-3/closure/fishery/tests/test_declaration.py::test_c_k1_5_and_c_p5_4_role_membership_of_role_action_stage[harbour-master-a_y-None-True] PASSED [ 23%]
notes/mission-3/closure/fishery/tests/test_declaration.py::test_c_k1_5_and_c_p5_4_role_membership_of_role_action_stage[skipper-1-a_y-None-False] PASSED [ 23%]
notes/mission-3/closure/fishery/tests/test_declaration.py::test_gap_e1a_g2_spec_assembles_malformed_conditions_metrics_and_weightings[<lambda>0] PASSED [ 23%]
notes/mission-3/closure/fishery/tests/test_declaration.py::test_gap_e1a_g2_spec_assembles_malformed_conditions_metrics_and_weightings[<lambda>1] PASSED [ 24%]
notes/mission-3/closure/fishery/tests/test_declaration.py::test_gap_e1a_g2_spec_assembles_malformed_conditions_metrics_and_weightings[<lambda>2] PASSED [ 24%]
notes/mission-3/closure/fishery/tests/test_declaration.py::test_gap_e1a_g2_spec_assembles_malformed_conditions_metrics_and_weightings[<lambda>3] PASSED [ 24%]
notes/mission-3/closure/fishery/tests/test_declaration.py::test_gap_e1a_g2_spec_assembles_malformed_conditions_metrics_and_weightings[<lambda>4] PASSED [ 25%]
notes/mission-3/closure/fishery/tests/test_declaration.py::test_gap_e1a_g2_spec_assembles_malformed_conditions_metrics_and_weightings[_weighting] PASSED [ 25%]
notes/mission-3/closure/fishery/tests/test_declared.py::test_c_p2_1_c_p2_10_starts_re_entry_and_a_repeated_loop_through_the_node PASSED [ 25%]
notes/mission-3/closure/fishery/tests/test_declared.py::test_c_p2_1_c_p2_2_c_p2_10_the_blocks_refused_at_assembly[planted0-a third block form] PASSED [ 26%]
notes/mission-3/closure/fishery/tests/test_declared.py::test_c_p2_1_c_p2_2_c_p2_10_the_blocks_refused_at_assembly[planted1-outside a stage] PASSED [ 26%]
notes/mission-3/closure/fishery/tests/test_declared.py::test_c_p2_1_c_p2_2_c_p2_10_the_blocks_refused_at_assembly[planted2-outside a stage] PASSED [ 26%]
notes/mission-3/closure/fishery/tests/test_declared.py::test_c_p2_1_c_p2_2_c_p2_10_the_blocks_refused_at_assembly[planted3-inside the step] PASSED [ 27%]
notes/mission-3/closure/fishery/tests/test_declared.py::test_c_p2_1_c_p2_2_c_p2_10_the_blocks_refused_at_assembly[planted4-is not a stage] PASSED [ 27%]
notes/mission-3/closure/fishery/tests/test_declared.py::test_c_p2_1_c_p2_2_c_p2_10_the_blocks_refused_at_assembly[planted5-in no lifecycle] PASSED [ 27%]
notes/mission-3/closure/fishery/tests/test_declared.py::test_c_p2_1_c_p2_2_c_p2_10_the_blocks_refused_at_assembly[planted6-at the entry] PASSED [ 28%]
notes/mission-3/closure/fishery/tests/test_declared.py::test_c_p2_1_c_p2_2_c_p2_10_the_blocks_refused_at_assembly[None-malformed] PASSED [ 28%]
notes/mission-3/closure/fishery/tests/test_declared.py::test_c_p2_1_c_p2_2_c_p2_10_the_blocks_refused_at_assembly[planted8-malformed] PASSED [ 28%]
notes/mission-3/closure/fishery/tests/test_declared.py::test_c_p2_1_c_p2_2_c_p2_10_the_blocks_refused_at_assembly[planted9-no stages or steps] PASSED [ 28%]
notes/mission-3/closure/fishery/tests/test_declared.py::test_c_p2_1_c_p2_2_c_p2_10_the_blocks_refused_at_assembly[planted10-no stages or steps] PASSED [ 29%]
notes/mission-3/closure/fishery/tests/test_declared.py::test_c_p2_10_a_start_action_whose_position_map_fails_is_refused_at_assembly[<lambda>0] PASSED [ 29%]
notes/mission-3/closure/fishery/tests/test_declared.py::test_c_p2_10_a_start_action_whose_position_map_fails_is_refused_at_assembly[<lambda>1] PASSED [ 29%]
notes/mission-3/closure/fishery/tests/test_declared.py::test_c_p1_2_c_p1_3_c_p1_6_c_p1_8_the_world_model_refused_at_assembly[planted0-'stock' names 0 authorities] PASSED [ 30%]
notes/mission-3/closure/fishery/tests/test_declared.py::test_c_p1_2_c_p1_3_c_p1_6_c_p1_8_the_world_model_refused_at_assembly[planted1-'stock' names 2 authorities] PASSED [ 30%]
notes/mission-3/closure/fishery/tests/test_declared.py::test_c_p1_2_c_p1_3_c_p1_6_c_p1_8_the_world_model_refused_at_assembly[planted2-'catch' declares no refused-confirm status] PASSED [ 30%]
notes/mission-3/closure/fishery/tests/test_declared.py::test_c_p1_2_c_p1_3_c_p1_6_c_p1_8_the_world_model_refused_at_assembly[planted3-'catch' declares no refused-confirm status] PASSED [ 31%]
notes/mission-3/closure/fishery/tests/test_declared.py::test_c_p1_2_c_p1_3_c_p1_6_c_p1_8_the_world_model_refused_at_assembly[planted4-derived with no inputs] PASSED [ 31%]
notes/mission-3/closure/fishery/tests/test_declared.py::test_c_p1_2_c_p1_3_c_p1_6_c_p1_8_the_world_model_refused_at_assembly[planted5-derived but declared 'write'] PASSED [ 31%]
notes/mission-3/closure/fishery/tests/test_declared.py::test_c_p1_2_c_p1_3_c_p1_6_c_p1_8_the_world_model_refused_at_assembly[planted6-derived but declared 'read'] PASSED [ 32%]
notes/mission-3/closure/fishery/tests/test_declared.py::test_c_p1_2_c_p1_3_c_p1_6_c_p1_8_the_world_model_refused_at_assembly[planted7-undeclared] PASSED [ 32%]
notes/mission-3/closure/fishery/tests/test_declared.py::test_c_p1_2_c_p1_3_c_p1_6_c_p1_8_the_world_model_refused_at_assembly[planted8-does 'record'] PASSED [ 32%]
notes/mission-3/closure/fishery/tests/test_declared.py::test_c_p1_2_c_p1_3_c_p1_6_c_p1_8_the_world_model_refused_at_assembly[planted9-two kinds named 'stock'] PASSED [ 33%]
notes/mission-3/closure/fishery/tests/test_declared.py::test_c_p1_2_c_p1_3_c_p1_6_c_p1_8_the_world_model_refused_at_assembly[planted10-'stock' names no authority] PASSED [ 33%]
notes/mission-3/closure/fishery/tests/test_declared.py::test_c_p1_2_c_p1_3_c_p1_6_c_p1_8_the_world_model_refused_at_assembly[planted11-no comparable version] PASSED [ 33%]
notes/mission-3/closure/fishery/tests/test_declared.py::test_c_p1_2_c_p1_3_c_p1_6_c_p1_8_the_world_model_refused_at_assembly[planted12-no comparable version] PASSED [ 34%]
notes/mission-3/closure/fishery/tests/test_declared.py::test_c_p1_2_c_p1_3_c_p1_6_c_p1_8_the_world_model_refused_at_assembly[planted13-no comparable version] PASSED [ 34%]
notes/mission-3/closure/fishery/tests/test_declared.py::test_c_p1_2_c_p1_3_c_p1_6_c_p1_8_the_world_model_refused_at_assembly[planted14-no comparable version] PASSED [ 34%]
notes/mission-3/closure/fishery/tests/test_declared.py::test_c_p1_2_c_p1_3_c_p1_6_c_p1_8_the_world_model_refused_at_assembly[planted15-malformed] PASSED [ 35%]
notes/mission-3/closure/fishery/tests/test_declared.py::test_c_p1_2_c_p1_3_c_p1_6_c_p1_8_the_world_model_refused_at_assembly[planted16-0 auth] PASSED [ 35%]
notes/mission-3/closure/fishery/tests/test_declared.py::test_c_p1_3_c_p1_6_each_status_assembles_and_two_versions_report_each[deferred] PASSED [ 35%]
notes/mission-3/closure/fishery/tests/test_declared.py::test_c_p1_3_c_p1_6_each_status_assembles_and_two_versions_report_each[staged] PASSED [ 36%]
notes/mission-3/closure/fishery/tests/test_declared.py::test_c_p1_3_c_p1_6_each_status_assembles_and_two_versions_report_each[compensated] PASSED [ 36%]
notes/mission-3/closure/fishery/tests/test_declared.py::test_c_p4_1_c_p2_7_a_declared_deviation_is_logged_whatever_the_slot_through_the_node PASSED [ 36%]
notes/mission-3/closure/fishery/tests/test_declared.py::test_c_p4_1_a_slot_naming_the_deviation_logs_it_once PASSED [ 37%]
notes/mission-3/closure/fishery/tests/test_declared.py::test_c_p2_7_c_b5_26_a_blank_rationale_is_refused_and_a_repeat_is_logged_once PASSED [ 37%]
notes/mission-3/closure/fishery/tests/test_declared.py::test_c_k1_6_a_deviation_place_with_no_grant_is_refused_at_assembly[grants0-'close_early' has no role granted] PASSED [ 37%]
notes/mission-3/closure/fishery/tests/test_declared.py::test_c_k1_6_a_deviation_place_with_no_grant_is_refused_at_assembly[None-malformed] PASSED [ 38%]
notes/mission-3/closure/fishery/tests/test_declared.py::test_c_k1_6_a_deviation_place_with_no_grant_is_refused_at_assembly[grants2-malformed] PASSED [ 38%]
notes/mission-3/closure/fishery/tests/test_declared.py::test_c_b5_26_two_identity_less_calls_sent_while_the_first_waits_are_two_moves_through_the_node PASSED [ 38%]
notes/mission-3/closure/fishery/tests/test_hookups.py::test_c_b1_the_github_hookup_commits_the_quota_through_the_worker_and_its_sensor_reads_it PASSED [ 39%]
notes/mission-3/closure/fishery/tests/test_hookups.py::test_c_b1_the_drive_hookup_files_each_catch_through_the_worker_and_its_sensor_reads_it PASSED [ 39%]
notes/mission-3/closure/fishery/tests/test_hookups.py::test_p_3_each_hookup_holds_its_scopes_a_stale_sha_is_refused_and_a_resend_files_nothing PASSED [ 39%]
notes/mission-3/closure/fishery/tests/test_hookups.py::test_the_09_55_rule_a_github_reply_of_no_form_cannot_say_and_a_read_never_pairs_stale PASSED [ 40%]
notes/mission-3/closure/fishery/tests/test_hookups.py::test_the_09_55_rule_a_person_s_commit_of_no_number_does_not_end_the_run PASSED [ 40%]
notes/mission-3/closure/fishery/tests/test_hookups.py::test_c_b1_10_a_write_with_no_decision_token_is_never_sent PASSED [ 40%]
notes/mission-3/closure/fishery/tests/test_hookups.py::test_c_b1_10_a_record_that_cannot_say_at_the_write_is_never_written PASSED [ 41%]
notes/mission-3/closure/fishery/tests/test_hookups.py::test_c_b1_10_a_drive_read_that_cannot_say_at_the_stale_test_leaves_the_move_queued PASSED [ 41%]
notes/mission-3/closure/fishery/tests/test_hookups.py::test_the_09_55_rule_a_drive_reply_of_no_form_cannot_say_and_the_feed_is_read_page_by_page PASSED [ 41%]
notes/mission-3/closure/fishery/tests/test_hookups.py::test_e3c_g1_a_resend_commits_once_and_a_write_no_read_saw_is_refused PASSED [ 42%]
notes/mission-3/closure/fishery/tests/test_hookups.py::test_the_09_55_rule_a_page_given_twice_ends_the_read PASSED [ 42%]
notes/mission-3/closure/fishery/tests/test_hookups.py::test_the_09_55_rule_a_write_side_reply_of_no_form_is_a_refusal PASSED [ 42%]
notes/mission-3/closure/fishery/tests/test_hookups.py::test_e3c_g1_the_precondition_is_the_sha_at_the_decision_s_token PASSED [ 42%]
notes/mission-3/closure/fishery/tests/test_ledger.py::test_c_b3_8_c_b3_9_each_chain_of_the_committed_entries_holds_through_the_node PASSED [ 43%]
notes/mission-3/closure/fishery/tests/test_ledger.py::test_c_b3_9_the_export_checked_with_no_byoo_code_names_the_first_failure PASSED [ 43%]
notes/mission-3/closure/fishery/tests/test_ledger.py::test_c_b3_9_the_export_s_reader_refuses_a_malformed_line_at_its_place[not JSON] PASSED [ 43%]
notes/mission-3/closure/fishery/tests/test_ledger.py::test_c_b3_9_the_export_s_reader_refuses_a_malformed_line_at_its_place[a JSON non-object] PASSED [ 44%]
notes/mission-3/closure/fishery/tests/test_ledger.py::test_c_b3_9_the_export_s_reader_refuses_a_malformed_line_at_its_place[no id] PASSED [ 44%]
notes/mission-3/closure/fishery/tests/test_ledger.py::test_c_b3_9_the_export_s_reader_refuses_a_malformed_line_at_its_place[non-canonical text] PASSED [ 44%]
notes/mission-3/closure/fishery/tests/test_ledger.py::test_c_b3_9_the_export_s_reader_refuses_a_malformed_line_at_its_place[an unhashable case] PASSED [ 45%]
notes/mission-3/closure/fishery/tests/test_ledger.py::test_c_b3_9_the_export_s_reader_refuses_a_malformed_line_at_its_place[a surrogate] PASSED [ 45%]
notes/mission-3/closure/fishery/tests/test_ledger.py::test_c_b3_9_the_export_s_reader_refuses_a_malformed_line_at_its_place[deep nesting] PASSED [ 45%]
notes/mission-3/closure/fishery/tests/test_ledger.py::test_c_b3_9_the_export_s_reader_refuses_a_malformed_line_at_its_place[None] PASSED [ 46%]
notes/mission-3/closure/fishery/tests/test_ledger.py::test_c_b3_9_the_export_s_reader_refuses_a_malformed_line_at_its_place[shown kind] PASSED [ 46%]
notes/mission-3/closure/fishery/tests/test_ledger.py::test_c_b3_9_the_export_s_reader_refuses_a_malformed_line_at_its_place[shown case] PASSED [ 46%]
notes/mission-3/closure/fishery/tests/test_ledger.py::test_c_b3_9_the_export_s_reader_refuses_a_malformed_line_at_its_place[shown provenance] PASSED [ 47%]
notes/mission-3/closure/fishery/tests/test_ledger.py::test_c_k5_the_process_rules_log_the_process_state_through_the_node PASSED [ 47%]
notes/mission-3/closure/fishery/tests/test_ledger.py::test_c_k6_the_domain_rule_logs_the_fact_actuated_or_observed_through_the_node PASSED [ 47%]
notes/mission-3/closure/fishery/tests/test_ledger.py::test_wp37_n1_each_assessment_is_recorded_with_its_versions_through_the_node PASSED [ 48%]
notes/mission-3/closure/fishery/tests/test_ledger.py::test_c_b3_16_c_b3_17_one_line_per_call_to_the_sink_through_the_node PASSED [ 48%]
notes/mission-3/closure/fishery/tests/test_ledger.py::test_s11_answer_4_a_failing_sink_changes_no_result PASSED [ 48%]
notes/mission-3/closure/fishery/tests/test_ledger.py::test_c_k5_c_k6_c_p4_2_refused_at_assembly[process-planted0-C-K5: the trigger 'surveyed_x' names no] PASSED [ 49%]
notes/mission-3/closure/fishery/tests/test_ledger.py::test_c_k5_c_k6_c_p4_2_refused_at_assembly[process-planted1-names no declared process kind] PASSED [ 49%]
notes/mission-3/closure/fishery/tests/test_ledger.py::test_c_k5_c_k6_c_p4_2_refused_at_assembly[process-planted2-names \\['skipper'\\]] PASSED [ 49%]
notes/mission-3/closure/fishery/tests/test_ledger.py::test_c_k5_c_k6_c_p4_2_refused_at_assembly[process-planted3-C-K5: .* names \\['stock'\\]] PASSED [ 50%]
notes/mission-3/closure/fishery/tests/test_ledger.py::test_c_k5_c_k6_c_p4_2_refused_at_assembly[domain-planted4-C-K6: .*'depletion'] PASSED [ 50%]
notes/mission-3/closure/fishery/tests/test_ledger.py::test_c_k5_c_k6_c_p4_2_refused_at_assembly[domain-planted5-names \\['position'\\]] PASSED [ 50%]
notes/mission-3/closure/fishery/tests/test_ledger.py::test_c_k5_c_k6_c_p4_2_refused_at_assembly[domain-planted6-'provenance'] PASSED [ 51%]
notes/mission-3/closure/fishery/tests/test_ledger.py::test_c_k5_c_k6_c_p4_2_refused_at_assembly[own-planted7-names the process event 'landed' \\(C-P4.2\\)] PASSED [ 51%]
notes/mission-3/closure/fishery/tests/test_ledger.py::test_c_k5_c_k6_c_p4_2_refused_at_assembly[own-planted8-no event of the base's \\(E4-G2\\)] PASSED [ 51%]
notes/mission-3/closure/fishery/tests/test_ledger.py::test_c_k5_c_k6_c_p4_2_refused_at_assembly[own-planted9-C-P4.5: .* \\['skipper'\\]] PASSED [ 52%]
notes/mission-3/closure/fishery/tests/test_ledger.py::test_c_k5_c_k6_c_p4_2_refused_at_assembly[own-planted10-C-P4.5: .*'depletion'] PASSED [ 52%]
notes/mission-3/closure/fishery/tests/test_ledger.py::test_c_k5_c_k6_c_p4_2_refused_at_assembly[own-planted11-\\['actor', 'hash'\\]] PASSED [ 52%]
notes/mission-3/closure/fishery/tests/test_ledger.py::test_c_k5_c_k6_c_p4_2_refused_at_assembly[own-planted12-C-P4.2: .* outside a coupling] PASSED [ 53%]
notes/mission-3/closure/fishery/tests/test_ledger.py::test_c_k5_c_k6_c_p4_2_refused_at_assembly[own-planted13-outside a] PASSED [ 53%]
notes/mission-3/closure/fishery/tests/test_ledger.py::test_c_k5_c_k6_a_malformed_slot_is_refused_naming_the_ledger_slot[fields None] PASSED [ 53%]
notes/mission-3/closure/fishery/tests/test_ledger.py::test_c_k5_c_k6_a_malformed_slot_is_refused_naming_the_ledger_slot[a bare string] PASSED [ 54%]
notes/mission-3/closure/fishery/tests/test_ledger.py::test_c_k5_c_k6_a_malformed_slot_is_refused_naming_the_ledger_slot[derive] PASSED [ 54%]
notes/mission-3/closure/fishery/tests/test_ledger.py::test_c_k5_c_k6_a_malformed_slot_is_refused_naming_the_ledger_slot[not a LogRule] PASSED [ 54%]
notes/mission-3/closure/fishery/tests/test_ledger.py::test_c_k5_c_k6_a_malformed_slot_is_refused_naming_the_ledger_slot[None rules] PASSED [ 55%]
notes/mission-3/closure/fishery/tests/test_ledger.py::test_c_k5_c_k6_a_malformed_slot_is_refused_naming_the_ledger_slot[None events] PASSED [ 55%]
notes/mission-3/closure/fishery/tests/test_ledger.py::test_c_k5_c_k6_a_malformed_slot_is_refused_naming_the_ledger_slot[an unhashable kind] PASSED [ 55%]
notes/mission-3/closure/fishery/tests/test_ledger.py::test_c_k5_c_k6_a_malformed_slot_is_refused_naming_the_ledger_slot[observation variables as a string] PASSED [ 56%]
notes/mission-3/closure/fishery/tests/test_ledger.py::test_c_k5_c_k6_a_malformed_slot_is_refused_naming_the_ledger_slot[a derived payload] PASSED [ 56%]
notes/mission-3/closure/fishery/tests/test_ledger.py::test_c_k5_c_k6_a_malformed_slot_is_refused_naming_the_ledger_slot[an unhashable field] PASSED [ 56%]
notes/mission-3/closure/fishery/tests/test_ledger.py::test_e4_g1_spec_s_entry_logs_a_declared_kind_observed PASSED [ 57%]
notes/mission-3/closure/fishery/tests/test_ledger.py::test_c_b3_8_the_season_s_ledger_through_the_worker_checks_and_its_replay_exports_alike PASSED [ 57%]
notes/mission-3/closure/fishery/tests/test_oracle.py::test_c_b2_1_one_row_per_state_in_its_order_through_the_node PASSED [ 57%]
notes/mission-3/closure/fishery/tests/test_oracle.py::test_c_b2_2_a_plain_callable_drops_in PASSED [ 57%]
notes/mission-3/closure/fishery/tests/test_oracle.py::test_c_b2_3_each_fault_refused_at_assembly_naming_the_oracle[oracle0-reported names that differ from the declaration] PASSED [ 58%]
notes/mission-3/closure/fishery/tests/test_oracle.py::test_c_b2_3_each_fault_refused_at_assembly_naming_the_oracle[oracle1-reported names that differ from the declaration] PASSED [ 58%]
notes/mission-3/closure/fishery/tests/test_oracle.py::test_c_b2_3_each_fault_refused_at_assembly_naming_the_oracle[hidden] PASSED [ 58%]
notes/mission-3/closure/fishery/tests/test_oracle.py::test_c_b2_3_each_fault_refused_at_assembly_naming_the_oracle[nameless] PASSED [ 59%]
notes/mission-3/closure/fishery/tests/test_oracle.py::test_c_b2_3_each_fault_refused_at_assembly_naming_the_oracle[sly] PASSED [ 59%]
notes/mission-3/closure/fishery/tests/test_oracle.py::test_c_b2_3_each_fault_refused_at_assembly_naming_the_oracle[42-no call] PASSED [ 59%]
notes/mission-3/closure/fishery/tests/test_oracle.py::test_c_b2_3_each_fault_refused_at_assembly_naming_the_oracle[<lambda>-a signature that does not take a batch] PASSED [ 60%]
notes/mission-3/closure/fishery/tests/test_oracle.py::test_c_b2_3_assembly_checks_without_calling_the_oracle PASSED [ 60%]
notes/mission-3/closure/fishery/tests/test_oracle.py::test_c_b2_3_reported_names_or_version_that_differ_are_refused PASSED [ 60%]
notes/mission-3/closure/fishery/tests/test_oracle.py::test_c_b2_4_malformed_output_refused_on_every_call_through_the_node PASSED [ 61%]
notes/mission-3/closure/fishery/tests/test_oracle.py::test_c_b2_4_the_block_records_at_most_the_batch_s_shape_and_reads_it_malformed[none] PASSED [ 61%]
notes/mission-3/closure/fishery/tests/test_oracle.py::test_c_b2_4_the_block_records_at_most_the_batch_s_shape_and_reads_it_malformed[a fault's form] PASSED [ 61%]
notes/mission-3/closure/fishery/tests/test_oracle.py::test_c_b2_4_the_block_records_at_most_the_batch_s_shape_and_reads_it_malformed[2.5M rows] PASSED [ 62%]
notes/mission-3/closure/fishery/tests/test_oracle.py::test_c_b2_4_the_block_records_at_most_the_batch_s_shape_and_reads_it_malformed[a 1 MB string] PASSED [ 62%]
notes/mission-3/closure/fishery/tests/test_oracle.py::test_c_b2_4_the_block_records_at_most_the_batch_s_shape_and_reads_it_malformed[a bool] PASSED [ 62%]
notes/mission-3/closure/fishery/tests/test_oracle.py::test_c_b2_4_the_block_records_at_most_the_batch_s_shape_and_reads_it_malformed[a long int] PASSED [ 63%]
notes/mission-3/closure/fishery/tests/test_oracle.py::test_c_b2_4_the_block_records_at_most_the_batch_s_shape_and_reads_it_malformed[lying] PASSED [ 63%]
notes/mission-3/closure/fishery/tests/test_oracle.py::test_c_b2_4_the_base_and_the_block_read_an_adversarial_output_alike[says not negative] PASSED [ 63%]
notes/mission-3/closure/fishery/tests/test_oracle.py::test_c_b2_4_the_base_and_the_block_read_an_adversarial_output_alike[subclass] PASSED [ 64%]
notes/mission-3/closure/fishery/tests/test_oracle.py::test_c_b2_4_the_base_and_the_block_read_an_adversarial_output_alike[3 as 2] PASSED [ 64%]
notes/mission-3/closure/fishery/tests/test_oracle.py::test_c_b2_4_the_base_and_the_block_read_an_adversarial_output_alike[1 as 2] PASSED [ 64%]
notes/mission-3/closure/fishery/tests/test_oracle.py::test_c_b2_4_the_base_and_the_block_read_an_adversarial_output_alike[2.5M as 2] PASSED [ 65%]
notes/mission-3/closure/fishery/tests/test_oracle.py::test_c_b2_4_the_base_and_the_block_read_an_adversarial_output_alike[a row] PASSED [ 65%]
notes/mission-3/closure/fishery/tests/test_oracle.py::test_c_b2_4_the_base_and_the_block_read_an_adversarial_output_alike[output] PASSED [ 65%]
notes/mission-3/closure/fishery/tests/test_oracle.py::test_c_b2_4_the_base_and_the_block_read_an_adversarial_output_alike[a float subclass] PASSED [ 66%]
notes/mission-3/closure/fishery/tests/test_oracle.py::test_c_b2_4_the_base_and_the_block_read_an_adversarial_output_alike[an int subclass] PASSED [ 66%]
notes/mission-3/closure/fishery/tests/test_oracle.py::test_c_b2_4_the_base_and_the_block_read_an_adversarial_output_alike[Decimal] PASSED [ 66%]
notes/mission-3/closure/fishery/tests/test_oracle.py::test_c_b2_4_the_base_and_the_block_read_an_adversarial_output_alike[a list subclass] PASSED [ 67%]
notes/mission-3/closure/fishery/tests/test_oracle.py::test_c_b2_4_the_base_and_the_block_read_an_adversarial_output_alike[a tuple subclass] PASSED [ 67%]
notes/mission-3/closure/fishery/tests/test_oracle.py::test_c_b2_4_the_base_and_the_block_read_an_adversarial_output_alike[says] PASSED [ 67%]
notes/mission-3/closure/fishery/tests/test_oracle.py::test_c_b2_4_the_base_and_the_block_read_an_adversarial_output_alike[denies] PASSED [ 68%]
notes/mission-3/closure/fishery/tests/test_oracle.py::test_c_b2_4_the_base_and_the_block_read_an_adversarial_output_alike[a list subclass output] PASSED [ 68%]
notes/mission-3/closure/fishery/tests/test_oracle.py::test_c_b2_5_a_fault_of_any_name_is_a_code_failure_on_the_base_and_in_the_block[unnamed] PASSED [ 68%]
notes/mission-3/closure/fishery/tests/test_oracle.py::test_c_b2_5_a_fault_of_any_name_is_a_code_failure_on_the_base_and_in_the_block[a 1 MB name] PASSED [ 69%]
notes/mission-3/closure/fishery/tests/test_oracle.py::test_c_b2_5_a_fault_of_any_name_is_a_code_failure_on_the_base_and_in_the_block[slow] PASSED [ 69%]
notes/mission-3/closure/fishery/tests/test_oracle.py::test_c_b2_4_adversarial_rows_read_alike_through_the_node PASSED [ 69%]
notes/mission-3/closure/fishery/tests/test_oracle.py::test_c_b2_5_three_types_told_apart_on_one_oracle_through_the_node PASSED [ 70%]
notes/mission-3/closure/fishery/tests/test_oracle.py::test_c_b2_6_the_game_s_shorter_bound_through_the_node_and_no_stall PASSED [ 70%]
notes/mission-3/closure/fishery/tests/test_oracle.py::test_c_b2_6_a_bound_longer_than_the_custodian_s_is_refused_at_assembly[2.0-2] PASSED [ 70%]
notes/mission-3/closure/fishery/tests/test_oracle.py::test_c_b2_6_a_bound_longer_than_the_custodian_s_is_refused_at_assembly[0.3-'0.3'] PASSED [ 71%]
notes/mission-3/closure/fishery/tests/test_oracle.py::test_c_b2_6_a_bound_longer_than_the_custodian_s_is_refused_at_assembly[True-True] PASSED [ 71%]
notes/mission-3/closure/fishery/tests/test_oracle.py::test_c_b2_6_a_bound_longer_than_the_custodian_s_is_refused_at_assembly[a long int] PASSED [ 71%]
notes/mission-3/closure/fishery/tests/test_oracle.py::test_c_b2_6_a_bound_longer_than_the_custodian_s_is_refused_at_assembly[hidden] PASSED [ 71%]
notes/mission-3/closure/fishery/tests/test_oracle.py::test_c_b2_6_a_bound_longer_than_the_custodian_s_is_refused_at_assembly[nameless] PASSED [ 72%]
notes/mission-3/closure/fishery/tests/test_oracle.py::test_c_b2_7_the_oracle_sees_only_its_batch_through_the_node PASSED [ 72%]
notes/mission-3/closure/fishery/tests/test_oracle.py::test_c_b2_8_an_answer_moves_nothing_through_the_node PASSED [ 72%]
notes/mission-3/closure/fishery/tests/test_oracle.py::test_c_b2_6_reading_an_output_runs_no_engine_code_after_the_bound[read] PASSED [ 73%]
notes/mission-3/closure/fishery/tests/test_oracle.py::test_c_b2_6_reading_an_output_runs_no_engine_code_after_the_bound[released] PASSED [ 73%]
notes/mission-3/closure/fishery/tests/test_oracle.py::test_c_b2_7_what_the_engine_writes_in_its_batch_stays_with_it[writes] PASSED [ 73%]
notes/mission-3/closure/fishery/tests/test_oracle.py::test_c_b2_7_what_the_engine_writes_in_its_batch_stays_with_it[leaves] PASSED [ 74%]
notes/mission-3/closure/fishery/tests/test_oracle.py::test_c_b2_6_each_returned_call_is_released_off_the_caller_s_thread[returned] PASSED [ 74%]
notes/mission-3/closure/fishery/tests/test_oracle.py::test_c_b2_6_each_returned_call_is_released_off_the_caller_s_thread[raised] PASSED [ 74%]
notes/mission-3/closure/fishery/tests/test_oracle.py::test_c_b2_6_what_is_still_queued_at_the_rig_s_exit_is_dropped_with_it PASSED [ 75%]
notes/mission-3/closure/fishery/tests/test_oracle.py::test_a_faulty_block_s_flat_outside_change_is_given_code_1_not_raised_on PASSED [ 75%]
notes/mission-3/closure/fishery/tests/test_reporting.py::test_c_b1_the_slack_hookup_posts_through_the_worker_and_its_sensor_reads_the_post PASSED [ 75%]
notes/mission-3/closure/fishery/tests/test_reporting.py::test_t2_a_report_raised_triaged_and_escalated_through_the_node PASSED [ 76%]
notes/mission-3/closure/fishery/tests/test_reporting.py::test_p_3_the_hookup_s_sides_hold_one_scope_each_and_a_resend_posts_nothing PASSED [ 76%]
notes/mission-3/closure/fishery/tests/test_reporting.py::test_c_b3_2_ruled_in_the_report_s_entry_would_read_reported PASSED [ 76%]
notes/mission-3/closure/fishery/tests/test_reporting.py::test_triage_s_severity_is_an_int_one_to_three PASSED [ 77%]
notes/mission-3/closure/fishery/tests/test_reporting.py::test_the_09_55_rule_a_keyed_post_of_no_form_gives_no_reading PASSED [ 77%]
notes/mission-3/closure/fishery/tests/test_reporting.py::test_the_09_55_rule_a_refusal_or_a_page_of_no_form_cannot_say PASSED [ 77%]
notes/mission-3/closure/fishery/tests/test_reporting.py::test_c_b1_10_a_read_that_cannot_say_at_the_worker_leaves_the_move_queued[failed0] PASSED [ 78%]
notes/mission-3/closure/fishery/tests/test_reporting.py::test_c_b1_10_a_read_that_cannot_say_at_the_worker_leaves_the_move_queued[failed1] PASSED [ 78%]
notes/mission-3/closure/fishery/tests/test_reporting.py::test_c_p2_6_the_world_s_snapshot_marks_a_record_that_cannot_say_and_leaves_out_one_gone PASSED [ 78%]
notes/mission-3/closure/fishery/tests/test_reporting.py::test_c_b1_1_a_person_s_edit_of_the_post_moves_the_token_and_is_reported PASSED [ 79%]
notes/mission-3/closure/fishery/tests/test_reporting.py::test_c_b1_1_through_the_node_a_person_s_edit_between_two_reads_reaches_the_readings PASSED [ 79%]
notes/mission-3/closure/fishery/tests/test_sequenced.py::test_e4b_g1_version_2_is_covered_only_inside_the_block PASSED [ 79%]
notes/mission-3/closure/fishery/tests/test_sequenced.py::test_c_b3_13_an_unreachable_pipeline_answers_cannot_be_determined_through_the_node PASSED [ 80%]
notes/mission-3/closure/fishery/tests/test_sequenced.py::test_c_b3_13_a_retry_resends_the_entry_as_written_and_forks_nothing PASSED [ 80%]
notes/mission-3/closure/fishery/tests/test_sequenced.py::test_c_b3_14_entries_of_two_versions_stay_intact_each_by_its_own_list_through_the_node PASSED [ 80%]
notes/mission-3/closure/fishery/tests/test_sequenced.py::test_c_b3_18_each_sequenced_event_carries_its_index_batch_place_and_instants_through_the_node PASSED [ 81%]
notes/mission-3/closure/fishery/tests/test_sequenced.py::test_c_b3_18_under_version_2_the_index_alone_moves_the_hash PASSED [ 81%]
notes/mission-3/closure/fishery/tests/test_sequenced.py::test_c_p4_7_the_null_each_request_its_own_batch_in_arrival_order_through_the_node PASSED [ 81%]
notes/mission-3/closure/fishery/tests/test_sequenced.py::test_c_p4_13_under_the_null_each_request_reads_the_state_the_previous_index_left PASSED [ 82%]
notes/mission-3/closure/fishery/tests/test_sequenced.py::test_c_b3_13_c_b3_14_a_pipeline_down_throughout_changes_no_result PASSED [ 82%]
notes/mission-3/closure/fishery/tests/test_sequenced.py::test_c_b3_18_a_refusal_s_source_sent_as_no_instant_is_none[nan] PASSED [ 82%]
notes/mission-3/closure/fishery/tests/test_sequenced.py::test_c_b3_18_a_refusal_s_source_sent_as_no_instant_is_none[inf] PASSED [ 83%]
notes/mission-3/closure/fishery/tests/test_sequenced.py::test_c_b3_18_a_refusal_s_source_sent_as_no_instant_is_none[1.5] PASSED [ 83%]
notes/mission-3/closure/fishery/tests/test_sequenced.py::test_c_b3_18_a_refusal_s_source_sent_as_no_instant_is_none[noon] PASSED [ 83%]
notes/mission-3/closure/fishery/tests/test_sequenced.py::test_c_b3_13_a_pipeline_s_answer_but_a_quiet_append_is_cannot_be_determined[declined] PASSED [ 84%]
notes/mission-3/closure/fishery/tests/test_sequenced.py::test_c_b3_13_a_pipeline_s_answer_but_a_quiet_append_is_cannot_be_determined[False] PASSED [ 84%]
notes/mission-3/closure/fishery/tests/test_sequenced.py::test_c_b3_13_a_pipeline_s_answer_but_a_quiet_append_is_cannot_be_determined[0] PASSED [ 84%]
notes/mission-3/closure/fishery/tests/test_sequenced.py::test_c_b3_13_a_pipeline_s_answer_but_a_quiet_append_is_cannot_be_determined[said3] PASSED [ 85%]
notes/mission-3/closure/fishery/tests/test_sequenced.py::test_c_b3_13_another_line_under_a_held_id_is_refused PASSED [ 85%]
notes/mission-3/closure/fishery/tests/test_sequenced.py::test_k5_an_outside_change_not_finite_is_refused_and_never_hashed[fishery-change0] PASSED [ 85%]
notes/mission-3/closure/fishery/tests/test_sequenced.py::test_k5_an_outside_change_not_finite_is_refused_and_never_hashed[fishery-change1] PASSED [ 85%]
notes/mission-3/closure/fishery/tests/test_sequenced.py::test_k5_an_outside_change_not_finite_is_refused_and_never_hashed[fishery-change2] PASSED [ 86%]
notes/mission-3/closure/fishery/tests/test_sequenced.py::test_k5_an_outside_change_not_finite_is_refused_and_never_hashed[worker-change0] PASSED [ 86%]
notes/mission-3/closure/fishery/tests/test_sequenced.py::test_k5_an_outside_change_not_finite_is_refused_and_never_hashed[worker-change1] PASSED [ 86%]
notes/mission-3/closure/fishery/tests/test_sequenced.py::test_k5_an_outside_change_not_finite_is_refused_and_never_hashed[worker-change2] PASSED [ 87%]
notes/mission-3/closure/fishery/tests/test_sequenced.py::test_k5_an_outside_change_not_finite_is_refused_and_never_hashed[c5-change0] PASSED [ 87%]
notes/mission-3/closure/fishery/tests/test_sequenced.py::test_k5_an_outside_change_not_finite_is_refused_and_never_hashed[c5-change1] PASSED [ 87%]
notes/mission-3/closure/fishery/tests/test_sequenced.py::test_k5_an_outside_change_not_finite_is_refused_and_never_hashed[c5-change2] PASSED [ 88%]
notes/mission-3/closure/fishery/tests/test_sequenced.py::test_k5_an_outside_change_not_finite_is_refused_and_never_hashed[logged-change0] PASSED [ 88%]
notes/mission-3/closure/fishery/tests/test_sequenced.py::test_k5_an_outside_change_not_finite_is_refused_and_never_hashed[logged-change1] PASSED [ 88%]
notes/mission-3/closure/fishery/tests/test_sequenced.py::test_k5_an_outside_change_not_finite_is_refused_and_never_hashed[logged-change2] PASSED [ 89%]
notes/mission-3/closure/fishery/tests/test_sequenced.py::test_k5_an_outside_change_not_finite_is_refused_and_never_hashed[stamped-change0] PASSED [ 89%]
notes/mission-3/closure/fishery/tests/test_sequenced.py::test_k5_an_outside_change_not_finite_is_refused_and_never_hashed[stamped-change1] PASSED [ 89%]
notes/mission-3/closure/fishery/tests/test_sequenced.py::test_k5_an_outside_change_not_finite_is_refused_and_never_hashed[stamped-change2] PASSED [ 90%]
notes/mission-3/closure/fishery/tests/test_sequenced.py::test_k5_a_nan_outside_change_is_refused_and_the_node_commits_the_blocks_after_it PASSED [ 90%]
notes/mission-3/closure/fishery/tests/test_slots.py::test_g1_spec_s_estimate_gives_an_update_move_no_change PASSED [ 90%]
notes/mission-3/closure/fishery/tests/test_slots.py::test_carried_item_1_a_directional_rule_refuses_an_update_move_raising_the_potential PASSED [ 91%]
notes/mission-3/closure/fishery/tests/test_slots.py::test_c_k7_couplings_answer_their_guards_through_the_node PASSED [ 91%]
notes/mission-3/closure/fishery/tests/test_slots.py::test_c_k7_1_and_c_k7_4_refused_at_assembly PASSED [ 91%]
notes/mission-3/closure/fishery/tests/test_slots.py::test_c_p6_plays_listed_by_role_and_stage_through_the_node PASSED [ 92%]
notes/mission-3/closure/fishery/tests/test_slots.py::test_c_p6_7_a_play_changes_no_move_s_result_through_the_node PASSED [ 92%]
notes/mission-3/closure/fishery/tests/test_slots.py::test_c_p6_2_c_p6_4_c_p6_5_c_p6_8_refused_at_assembly PASSED [ 92%]
notes/mission-3/closure/fishery/tests/test_slots.py::test_c_p6_3_reworded_plays_list_alike_through_the_node PASSED [ 93%]
notes/mission-3/closure/fishery/tests/test_slots.py::test_from_update_an_update_over_an_unknown_fact_is_not_called PASSED [ 93%]
notes/mission-3/closure/fishery/tests/test_slots.py::test_a_warned_line_read_as_the_unknown_mark_shows_it_as_the_base_does PASSED [ 93%]
notes/mission-3/closure/fishery/tests/test_table.py::test_section_4_lists_base_defects_1_to_36_and_the_n_items PASSED [ 94%]
notes/mission-3/closure/fishery/tests/test_table.py::test_every_row_has_six_cells_and_a_known_status PASSED [ 94%]
notes/mission-3/closure/fishery/tests/test_table.py::test_every_stand_in_and_in_part_row_cites_its_phase_4_item PASSED [ 94%]
notes/mission-3/closure/fishery/tests/test_table.py::test_the_counts_line_is_the_rows_recounted PASSED [ 95%]
notes/mission-3/closure/fishery/tests/test_table.py::test_a_row_citing_nothing_or_a_number_not_in_the_list_fails[stand-in: no live account (N1)-None] PASSED [ 95%]
notes/mission-3/closure/fishery/tests/test_table.py::test_a_row_citing_nothing_or_a_number_not_in_the_list_fails[stand-in in part (base defect 33, with 13)-None] PASSED [ 95%]
notes/mission-3/closure/fishery/tests/test_table.py::test_a_row_citing_nothing_or_a_number_not_in_the_list_fails[working in part; the rest stands in on block time (the clock item)-None] PASSED [ 96%]
notes/mission-3/closure/fishery/tests/test_table.py::test_a_row_citing_nothing_or_a_number_not_in_the_list_fails[stand-in: held beside the declaration-a stand-in citing no section 4 item] PASSED [ 96%]
notes/mission-3/closure/fishery/tests/test_table.py::test_a_row_citing_nothing_or_a_number_not_in_the_list_fails[stand-in: no form in `spec/` (base defect 37)-cites defects 37, not in section 4] PASSED [ 96%]
notes/mission-3/closure/fishery/tests/test_table.py::test_a_row_citing_nothing_or_a_number_not_in_the_list_fails[stand-in: by design (N9)-cites n 9, not in section 4] PASSED [ 97%]
notes/mission-3/closure/fishery/tests/test_table.py::test_a_row_citing_nothing_or_a_number_not_in_the_list_fails[working: through the node (base defects 19 and 40)-cites defects 40, not in section 4] PASSED [ 97%]
notes/mission-3/closure/fishery/tests/test_table.py::test_a_row_citing_nothing_or_a_number_not_in_the_list_fails[working in part: not run, C-P1.5 (base defect 33)-None] PASSED [ 97%]
notes/mission-3/closure/fishery/tests/test_table.py::test_a_row_citing_nothing_or_a_number_not_in_the_list_fails[working in part: not run, C-P1.5-in part, citing no section 4 item] PASSED [ 98%]
notes/mission-3/closure/fishery/tests/test_table.py::test_a_row_citing_nothing_or_a_number_not_in_the_list_fails[working in part (N1). Not run: C-P1.5-a Not run list citing no section 4 item] PASSED [ 98%]
notes/mission-3/closure/fishery/tests/test_table.py::test_a_row_citing_nothing_or_a_number_not_in_the_list_fails[working in part (N1). Not run: C-P1.5 (N6). Also a, b-None] PASSED [ 98%]
notes/mission-3/closure/fishery/tests/test_table.py::test_a_row_citing_nothing_or_a_number_not_in_the_list_fails[working in part: as WP37-N9 reads, beside G-N7-in part, citing no section 4 item] PASSED [ 99%]
notes/mission-3/closure/image/tests/test_containerfile.py::test_r_3_the_containerfile_parses_and_names_the_pinned_engine_release PASSED [ 99%]
notes/mission-3/closure/image/tests/test_containerfile.py::test_s13_two_stages_pinned_by_digest_and_the_lock_installed_as_locked PASSED [ 99%]
notes/mission-3/closure/image/tests/test_containerfile.py::test_s13_a_numeric_user_one_volume_and_exec_forms PASSED [100%]

======================= 307 passed in 448.99s (0:07:28) ========================
exit status 0
end Sat Jan  2 00:07:18 EST 2027
```
