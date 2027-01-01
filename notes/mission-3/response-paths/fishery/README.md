# Response paths on the extended fishery

WP37's D-4: phase 3 proof of the picks, not the base (R-18, as `work-packages/MISSION-3-decisions.md`, Fri 01 Jan 2027, 02:21 reads it; the scope's R-6). Each pick is exercised on the closure's extended fishery (`notes/mission-3/closure/fishery/`, E1a's declaration and E1b's application) through the cached CometBFT v0.38.17, one validator on 127.0.0.1, each node started and stopped by its own PID. The fishery and the harness of WP33 and WP35 (`notes/mission-3/research/reuse/roundtrip/coverage/`) are imported, not copied or edited.

## F1: path B's picks

`path_b.py` and `tests/test_path_b.py` (trace `work-packages/WP37-F1-trace.md`). The sample organisation is B2's: the fisheries office (the warden, and the keeper of the register), the licence holders (skippers) and the science panel (the assessor).

What it builds, in `synthesis.md`'s drop-in form:

- **The register sensor** (N5): (b) a sensor hookup under C-B1, with procedure `office register`, over (c) the office's register, one record outside every case. Every case reads it as (a) the observed kind `regime`, and `harvest` holds the MUST guard `running` on it (C-K2.3, C-P2.5). The office writing its register is emulated as an outside change, carried on a survey's block, since a survey is a read and no move goes stale.
- **The declared band** (N2, rung 0): the SHOULD guard `above_band` on `harvest`, the stock after the haul at or above the floor where `depletion` starts to count, read on the posterior. It lies inside the metric's acceptable range, so it warns before the metric leaves it.

Both sides run `spec/`'s rules, one inform-only rule per action. E1b's rules refuse both picks by their own design, on WP36-E2's estimate (on `spec/`'s, G1 refuses the restocks and admits the band's hauls with their warning): `recovery` refuses a restock that leaves `depletion` unchanged (the pause's, with every stock above the floor), and `stock_guard` refuses every haul that raises it, so the band's hauls. F1b, on E1b's rules with E2, restocks a depleted case (stock below 19) and sets the band's edge above the floor (for example 25), so that a band lies between the warning and `stock_guard`'s refusal.

The harness's listing line shows a row's warning in place of its refusals (`queries.cell`), so the run prints each harvest row of the listing in full after it.

| Need (`synthesis.md` section 5) | Status | Named test, or what it waits on |
|---|---|---|
| **N5**, a pause mid-haul | **shown**: *reduced* refuses `harvest` in the bay, the cove and the shoal, naming `running`; `restock` and `survey` admitted; back to *running*, `harvest` admitted | `test_n5_reduced_refuses_harvest_in_every_case_with_its_reason`; `test_n5_reduced_admits_restock_and_survey_then_running_admits_harvest` |
| Stress scenario 7, a game-wide pause | **shown**: one reading of the register reaches every case, with no `close_season` and no move per case | `test_stress_7_one_reading_pauses_every_case_with_no_move` |
| Stress scenario 8, cascading degradation | **shown in part**: under *reduced* the listing names the guard `running` not admissible in every case's harvest row, and a register that cannot be read (it holds nothing, so the sensor gives no reading) refuses `harvest` as cannot be determined under the MUST. The gauge failing waits on N3 (E2), the ledger down on N10 (E4 and his ruling), and the receipt that never comes on N6 (E4) | `test_stress_8_the_listing_names_the_reduced_service_and_an_unread_register_refuses` |
| WP35's crash rule (09:55) | **shown**: a stock of text set from outside gives a refusal line, not a crash | `test_a_stock_of_text_set_from_outside_gives_a_refusal_line_not_a_crash` |
| **N2**, rung 0's declared band | **shown**: a haul into the band admitted with a warning naming `above_band`; split in two, the part that lands in the band meets the same warning | `test_n2_rung_0_in_the_band_harvest_is_admitted_with_a_warning_as_is_the_split_haul` |
| N2, the band coupling and the latch | not shown: waits on WP36-E2's couplings and its playbooks (the latch play) | F1b |
| N1, assessments recorded and read out | not shown: waits on WP36-E4, the ledger rule recording each assessment (C-K5) | F1b |
| N3, recovery in the game | not shown: waits on WP36-E2's playbooks (the agent's recovery play); the handler's hold follows with it | F1b |
| N4, report and escalate | not shown here: WP36-E3 runs T2's carried item, with E4 for the chain; F1 cites it | E3 |
| N6, wind down in order | not shown: waits on WP36-E2's playbooks (the wind-down play) and E4 (the chain checked against the anchor); *draining* is not run | F1b |
| N10, its in-game part | not shown: C-B5.18's binding option waits on his ruling (H20), and the register's *unrecorded* reading on E4's ledger through the node | F1b |

```sh
uv run --frozen --with grpcio-tools==1.86.1 --with grpcio==1.86.1 --with protobuf==7.37.1 \
    --with websockets==17.4 python notes/mission-3/response-paths/fishery/path_b.py
uv run --frozen --with grpcio-tools==1.86.1 --with grpcio==1.86.1 --with protobuf==7.37.1 \
    --with websockets==17.4 pytest notes/mission-3/response-paths/fishery/tests/test_path_b.py -v
```

The run of Fri 01 Jan 2027, 18:06:10 to 18:06:44, pasted whole, with its exit status:

```text
sequence pause (N5, stress 7 and 8), spec/'s rules on both sides
call                                | base (spec/)                             | node (CometBFT v0.38.17)
                                    | decision  refused by   move      n gauges | decision  refused by   move      n gauges |
open_season                         | admitted  -            applied   0     40 | admitted  -            applied   0     40 | same    block 2 seq 0
cove open_season                    | admitted  -            applied   1     70 | admitted  -            applied   1     70 | same    block 3 seq 1
shoal open_season                   | admitted  -            applied   2     25 | admitted  -            applied   2     25 | same    block 4 seq 2
tok-skipper-1 harvest 2             | admitted  -            applied   3 running 40 | admitted  -            applied   3 running 40 | same    block 5 seq 3
tok-skipper-2 cove harvest 3        | admitted  -            applied   4 running 70 | admitted  -            applied   4 running 70 | same    block 6 seq 4
tok-scientist survey outside=reduced| admitted  -            applied   5      - | admitted  -            applied   5      - | same    block 8 seq 5
tok-skipper-1 harvest 2             | refused   running      -         6 reduced 38 | refused   running      -         6 reduced 38 | same    block 9 seq 6
tok-skipper-2 cove harvest 3        | refused   running      -         7 reduced 67 | refused   running      -         7 reduced 67 | same    block 10 seq 7
tok-skipper-2 shoal harvest 1       | refused   running      -         8 reduced 25 | refused   running      -         8 reduced 25 | same    block 11 seq 8
shoal restock 2                     | admitted  -            applied   9     25 | admitted  -            applied   9     25 | same    block 12 seq 9
tok-scientist cove survey           | admitted  -            applied  10      - | admitted  -            applied  10      - | same    block 13 seq 10
list tok-skipper-1                  | actor https://authority.test#skipper-1 n 11               | actor https://authority.test#skipper-1 n 11               | same    block 13
  harvest bay                       | harvest          bay warned above_band        -           | harvest          bay warned above_band, not evaluated -           | DIFFERS known spec/ gap (C-B5.3; node conforms)
  restock bay                       | restock          bay refused room_to_grow     -           | restock          bay refused room_to_grow, not evaluated -           | DIFFERS known spec/ gap (C-B5.3; node conforms)
  harvest cove                      | harvest          cove warned above_band        -           | harvest          cove warned above_band, not evaluated -           | DIFFERS known spec/ gap (C-B5.3; node conforms)
  restock cove                      | restock          cove refused room_to_grow     -           | restock          cove refused room_to_grow, not evaluated -           | DIFFERS known spec/ gap (C-B5.3; node conforms)
  harvest shoal                     | harvest          shoal warned above_band        -           | harvest          shoal warned above_band, not evaluated -           | DIFFERS known spec/ gap (C-B5.3; node conforms)
  restock shoal                     | restock          shoal refused room_to_grow     -           | restock          shoal refused room_to_grow, not evaluated -           | DIFFERS known spec/ gap (C-B5.3; node conforms)
tok-scientist survey outside=None   | admitted  -            applied  11      - | admitted  -            applied  11      - | same    block 15 seq 11
tok-skipper-1 harvest 2             | refused   running      -        12     38 | refused   running      -        12     38 | same    block 16 seq 12
tok-scientist survey outside=running| admitted  -            applied  13      - | admitted  -            applied  13      - | same    block 18 seq 13
tok-skipper-1 harvest 2             | admitted  -            applied  14 running 38 | admitted  -            applied  14 running 38 | same    block 19 seq 14
tok-skipper-2 shoal harvest 1       | admitted  -            applied  15 running 27 | admitted  -            applied  15 running 27 | same    block 20 seq 15
tok-scientist survey outside=lots   | admitted  -            applied  16      - | admitted  -            applied  16      - | same    block 22 seq 16
tok-skipper-1 harvest 2             | refused   harvest/stock_sighted -        17 running lots | refused   harvest/stock_sighted -        17 running lots | same    block 23 seq 17

18 calls, 0 differ; 1 listings of 6 rows, 6 differ (6 the known spec/ gap)
listing 1 through the node, each harvest row in full
  harvest bay   refused cannot be determined under_quota, not admissible running; warned cannot be determined above_band
  harvest cove  refused cannot be determined under_quota, not admissible running; warned cannot be determined above_band
  harvest shoal refused cannot be determined under_quota, not admissible running; warned cannot be determined above_band

sequence band (N2 on rung 0's band), spec/'s rules on both sides
call                                | base (spec/)                             | node (CometBFT v0.38.17)
                                    | decision  refused by   move      n gauges | decision  refused by   move      n gauges |
open_season                         | admitted  -            applied   0     40 | admitted  -            applied   0     40 | same    block 2 seq 0
tok-scientist survey outside=23     | admitted  -            applied   1      - | admitted  -            applied   1      - | same    block 4 seq 1
tok-skipper-1 harvest 4             | admitted with a warning -            applied   2 running 23 warn above_band | admitted with a warning -            applied   2 running 23 warn above_band | same    block 5 seq 2
restock 4                           | admitted  -            applied   3     19 | admitted  -            applied   3     19 | same    block 6 seq 3
tok-skipper-1 harvest 2             | admitted  -            applied   4 running 23 | admitted  -            applied   4 running 23 | same    block 7 seq 4
tok-skipper-1 harvest 2             | admitted with a warning -            applied   5 running 21 warn above_band | admitted with a warning -            applied   5 running 21 warn above_band | same    block 8 seq 5

6 calls, 0 differ; 0 listings of 0 rows, 0 differ (0 the known spec/ gap)

exit status 0
```

The tests, the run of 18:06:44 to 18:07:21:

```text
notes/mission-3/response-paths/fishery/tests/test_path_b.py::test_n5_reduced_refuses_harvest_in_every_case_with_its_reason PASSED [ 16%]
notes/mission-3/response-paths/fishery/tests/test_path_b.py::test_n5_reduced_admits_restock_and_survey_then_running_admits_harvest PASSED [ 33%]
notes/mission-3/response-paths/fishery/tests/test_path_b.py::test_stress_7_one_reading_pauses_every_case_with_no_move PASSED [ 50%]
notes/mission-3/response-paths/fishery/tests/test_path_b.py::test_stress_8_the_listing_names_the_reduced_service_and_an_unread_register_refuses PASSED [ 66%]
notes/mission-3/response-paths/fishery/tests/test_path_b.py::test_a_stock_of_text_set_from_outside_gives_a_refusal_line_not_a_crash PASSED [ 83%]
notes/mission-3/response-paths/fishery/tests/test_path_b.py::test_n2_rung_0_in_the_band_harvest_is_admitted_with_a_warning_as_is_the_split_haul PASSED [100%]
============================== 6 passed in 35.75s ==============================
```
