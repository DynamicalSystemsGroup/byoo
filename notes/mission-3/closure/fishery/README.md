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
