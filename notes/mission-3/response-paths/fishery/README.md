# Response paths on the extended fishery

WP37's D-4: phase 3 proof of the picks, not the base (R-18, as `work-packages/MISSION-3-decisions.md`, Fri 01 Jan 2027, 02:21 reads it; the scope's R-6). Each pick is exercised on the closure's extended fishery (`notes/mission-3/closure/fishery/`, E1a's declaration and E1b's application) through the cached CometBFT v0.38.17, one validator on 127.0.0.1, each node started and stopped by its own PID. The fishery and the harness of WP33 and WP35 (`notes/mission-3/research/reuse/roundtrip/coverage/`) are imported, not copied or edited.

## F1: path B's picks

`path_b.py` and `tests/test_path_b.py` (trace `work-packages/WP37-F1-trace.md`). The sample organisation is B2's: the fisheries office (the warden, and the keeper of the register), the licence holders (skippers) and the science panel (the assessor).

What it builds, in `synthesis.md`'s drop-in form:

- **The register sensor** (N5): (b) a sensor hookup under C-B1, with procedure `office register`, over (c) the office's register, one record outside every case. Every case reads it as (a) the observed kind `regime`, and `harvest` holds the MUST guard `running` on it (C-K2.3, C-P2.5). The office writing its register is emulated as an outside change, carried on a survey's block, since a survey is a read and no move goes stale.
- **The declared band** (N2, rung 0): the SHOULD guard `above_band` on `harvest`, the stock after the haul at or above the floor where `depletion` starts to count, read on the posterior. It lies inside the metric's acceptable range, so it warns before the metric leaves it.

Both sides run `spec/`'s rules, one inform-only rule per action. E1b's rules refuse both picks by their own design, on WP36-E2's estimate (on `spec/`'s, G1 refuses the restocks and admits the band's hauls with their warning): `recovery` refuses a restock that leaves `depletion` unchanged (the pause's, with every stock above the floor), and `stock_guard` refuses every haul that raises it, so the band's hauls. F1b, below, runs on E1b's rules with E2: it restocks a depleted case (stock below 19) and sets the band's edge above the floor, at 25, so that a band lies between the warning and `stock_guard`'s refusal.

The run also prints each harvest row of the listing in full after it, with every reason (`queries.cell` now shows the verdict, then the warnings: WP37-H1).

| Need (`synthesis.md` section 5) | Status | Named test, or what it waits on |
|---|---|---|
| **N5**, a pause mid-haul | **shown**: *reduced* refuses `harvest` in the bay, the cove and the shoal, naming `running`; `restock` and `survey` admitted; back to *running*, `harvest` admitted | `test_n5_reduced_refuses_harvest_in_every_case_with_its_reason`; `test_n5_reduced_admits_restock_and_survey_then_running_admits_harvest` |
| Stress scenario 7, a game-wide pause | **shown**: one reading of the register reaches every case, with no `close_season` and no move per case | `test_stress_7_one_reading_pauses_every_case_with_no_move` |
| Stress scenario 8, cascading degradation | **shown in part**: under *reduced* the listing names the guard `running` not admissible in every case's harvest row, and a register that cannot be read (it holds nothing, so the sensor gives no reading) refuses `harvest` as cannot be determined under the MUST. The gauge failing is shown with N3 (F1b); the ledger down in play, with N10's in-game part (F1c), its binding option not run (N6; his H20 answer sets no rule); a late receipt with N6's chain part (F1c), and one that never comes, the custodian's to reconcile (B2's N6), is not run here (F2d runs it in the governance game: N9's row) | `test_stress_8_the_listing_names_the_reduced_service_and_an_unread_register_refuses` |
| WP35's crash rule (09:55) | **shown**: a stock of text set from outside gives a refusal line, not a crash | `test_a_stock_of_text_set_from_outside_gives_a_refusal_line_not_a_crash` |
| **N2**, rung 0's declared band | **shown**: a haul into the band admitted with a warning naming `above_band`; split in two, the part that lands in the band meets the same warning | `test_n2_rung_0_in_the_band_harvest_is_admitted_with_a_warning_as_is_the_split_haul` |
| **N2**, the band coupling and the latch (F1b) | **shown**: the band coupling answers a SHOULD guard at an edge of 25; a haul into the band admitted with a warning, as is the split haul's second part; the agent latches amber, a haul to 27 is warned, one to 33 is not, and the agent clears the latch, and a latch outside its colours is cannot be determined; every haul into the band admitted on E1b's rules, and only a haul below the floor refused, by `stock_guard` | `test_n2_the_band_coupling_warns_in_the_band_as_it_does_the_split_haul`; `test_n2_the_agent_latches_amber_the_warning_holds_just_inside_and_clears_well_inside`; `test_the_band_edge_above_the_floor_leaves_a_band_before_stock_guard_refuses`; `test_n2_a_latch_outside_its_colours_is_cannot_be_determined_never_green` |
| **N1**, assessments recorded and read out (F1c) | **shown**: on E4's ledger through the node each assessment is an entry in the chain of no case, by the slot's own rule (C-P4.2; C-K5's stand-in, E4-G2, under the candidate's base defect 13), with the game's and the metric vector's versions (C-B3.3); a test-side reader given the export and the acceptable ranges, with `json` alone past the export's check, finds `depletion` out of its range (8 against 5) in the second of three assessments, as each reply's `within` says; an assessment altered in the export is named by its chain and position, and one remade with a sound hash but no finite metric vector of the ranges' version is refused at its line, neither read out. The chain's grade is E4's stand-in: the Merkle tree, signed head and trusted time named, not built (PC3, default 4) | `test_n1_each_assessment_is_recorded_and_read_out_of_the_export_with_json_alone`; `test_n1_an_altered_assessment_is_refused_by_the_reader_at_its_place`; `test_n1_a_malformed_assessment_is_refused_at_its_line` |
| **N3**, recovery in the game (F1b) | **shown**: the sonar out at a stock of 15 refuses `harvest` as cannot be determined; the agent moves the case to recovery, where `harvest` is not afforded and its restock of the depleted case, read by the trawl alone, is admitted on E1b's rules; with the trawl out as well the handler holds each restock the trawl cannot read for the warden, the agent's and then the warden's own (it is not given the mover, C-B5.24); each is refused as cannot be determined under the MUST; the recovery play offered in the agent's listing row at the recovery stage. A claim withdrawn (C-B4.5) is run: the agent's next move is refused as not permissible. Not run: a second breach adjudicated is governance's second game (N9, F2c) | `test_n3_a_gauge_fails_in_a_collapse_and_the_agent_moves_the_case_to_recovery`; `test_n3_both_gauges_out_the_handler_holds_the_restock_for_the_warden_who_cannot_pass`; `test_n3_n6_the_agents_plays_are_offered_in_its_listing_by_stage`; `test_n3_a_claim_withdrawn_the_agents_next_move_is_refused_as_not_permissible` |
| **N4**, report and escalate (cited) | **shown** by WP36-E3c's run of T2's carried item, E3b's report case on `dev` since gate pm15-41; WP37 builds nothing for it: the assessor reports the exit on a new case, `r1`, by the report move; a skipper's triage and an escalation at *raised* are refused; the warden triages and escalates, the worker posting the notice through the Slack hookup, its receipt settling the move; the case's entries are one chain, and the node agrees with `spec/` line by line. The run is in `notes/mission-3/closure/fishery/README.md`, section E3b (22:26:51, after E3c's rounds J1 and J2) | `notes/mission-3/closure/fishery/tests/test_reporting.py`: `test_t2_a_report_raised_triaged_and_escalated_through_the_node`; `test_c_b1_the_slack_hookup_posts_through_the_worker_and_its_sensor_reads_the_post` |
| **N6**, wind down in order: the playbook part (F1b) | **shown**: under *reduced* the depleted bay's restock admitted on E1b's rules (F1's N5 case); under *draining* `harvest` refused naming `running`; the wind-down play offered in the agent's rows at the open stage; the agent closes each case, and a closed case affords no write | `test_n6_draining_refuses_harvest_and_the_agent_closes_each_case_in_order`; `test_n3_n6_the_agents_plays_are_offered_in_its_listing_by_stage` |
| **N6**, its chain part (F1c) | **shown**: through the worker under (g), F2's holding worker keeps h1, admitted under *running*; the office writes *draining*, a new harvest is refused naming `running`, the restock (F1's, unguarded) acts, and h1's late receipt comes back mismatch, the move stale (its check read the register's token), in block 8, before the warden's closing write (block 10); the bay's chain, exported, holds and meets the anchor its holder took of the closing entry; with that entry dropped it holds alone and fails at the anchor; the replay exports the same. The holder is a test-side anchor (the anchoring pipeline is F2c's) and the chain PC3's stand-in (default 4). h1's stale settlement writes no entry, as C-P4.1 and C-B5.18 ask of a slot naming no decision event (M7c's pick (c); the candidate's base defect 3), and the restock's stock entry holds the 40 it read, not the 42 byoo wrote (the candidate's base defect 25). The agent's quiescence before its closing write is not run here | `test_n6_a_queued_harvest_settles_by_its_late_receipt_before_the_closing_write`; `test_n6_the_closed_chain_checks_against_the_holders_anchor` |
| **N10**, its in-game part (F1c) | **shown in part**: on E4's logging carrier through the node the log's sink is down for calls 2 to 5; the harvest before *unrecorded* is written applies, its log outcome cannot be determined (the window rung 1 leaves open); the custodian's monitor writing it is scripted as an outside change at call 3, not driven by the sink; under *unrecorded* F1's MUST guard `running` refuses `harvest`, naming it, and the unguarded restock still applies unrecorded; with the sink back and *running* written, a harvest is emitted; no result differs from `spec/`'s (S11, answer 4). E4's stand-ins bound it: the log outcome is the carrier's record of each hand-over, not on the result, and the ledger's own pipeline stays reachable, so every entry is committed (C-B3.13's unreachable pipeline is E4b). Not run: C-B5.18's binding option. His H20 answer (MISSION-3-decisions, 22:26) sets no rule: whether the engine and the ledger fail together is their physical coupling, the custodian's choice, and C-B5.18 stands. Its test form is N6's | `test_n10_unrecorded_refuses_harvest_and_the_window_before_it_is_open`; the option after H20 |

Status after WP37-C: of the table's twelve rows, ten are shown (N4 by citing WP36-E3c's run), two in part (stress scenario 8; N10, whose binding option is not run: N6).

```sh
uv run --frozen --with grpcio-tools==1.86.1 --with grpcio==1.86.1 --with protobuf==7.37.1 \
    --with websockets==17.4 python notes/mission-3/response-paths/fishery/path_b.py
uv run --frozen --with grpcio-tools==1.86.1 --with grpcio==1.86.1 --with protobuf==7.37.1 \
    --with websockets==17.4 pytest notes/mission-3/response-paths/fishery/tests/test_path_b.py -v
```

The run of Fri 01 Jan 2027, 18:26:46 to 18:27:20 (re-run at gate pm15-30 after H1), pasted whole, with its exit status:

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
  harvest bay                       | harvest          bay refused under_quota/running, warned above_band -           | harvest          bay refused under_quota/running, warned above_band, not evaluated -           | DIFFERS known spec/ gap (C-B5.3; node conforms)
  restock bay                       | restock          bay refused room_to_grow     -           | restock          bay refused room_to_grow, not evaluated -           | DIFFERS known spec/ gap (C-B5.3; node conforms)
  harvest cove                      | harvest          cove refused under_quota/running, warned above_band -           | harvest          cove refused under_quota/running, warned above_band, not evaluated -           | DIFFERS known spec/ gap (C-B5.3; node conforms)
  restock cove                      | restock          cove refused room_to_grow     -           | restock          cove refused room_to_grow, not evaluated -           | DIFFERS known spec/ gap (C-B5.3; node conforms)
  harvest shoal                     | harvest          shoal refused under_quota/running, warned above_band -           | harvest          shoal refused under_quota/running, warned above_band, not evaluated -           | DIFFERS known spec/ gap (C-B5.3; node conforms)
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

## F1b: path B's plays on E2's couplings and playbooks

`path_b_plays.py` and `tests/test_path_b_plays.py` (trace `work-packages/WP37-F1b-trace.md`). It imports F1's register and office world (`path_b.py`) and WP36-E2's slots (`notes/mission-3/closure/fishery/slots.py`), and edits neither. The sample organisation is F1's, with the office's provisioned agent added: it holds the role `steward`, its principal the warden, and is a scripted player in the sequences.

What it builds, in `synthesis.md`'s drop-in form:

- **The band coupling** (N2, rung 1): (a) in the couplings slot, `band_coupling(kind, edge, clear, latch)`, answering the SHOULD guard `out_of_band` on `harvest` (C-K7, C-P2.5). The stock after the haul must be at or above 25, or at or above 30 while the latch fact reads amber. A fact it cannot be given, or a latch outside its colours, is cannot be determined, never false (C-K7.3).
- **The provisioned agent** (N2, N3, N6): (a) declared in the game. Its role is `steward`, its grants are `latch`, `recover` and `close_season` at the open stage, and it has four plays: latch, recover (at open and at recovery) and wind down (C-P5, C-K1.3, C-P6.5).
- **Recovery** (N3, rung 0): a stage where `harvest` is not afforded; `restock` reads the trawl alone (`trawl_reads`, and `room_to_grow` on the trawl), unlike the harvest's guard on both gauges. A gauge fails by an outside change and then gives no reading.
- **The handler** (N3): (b) the binding's part under C-B5.24, holding for the warden a `restock` the trawl cannot read. The MUST still refuses it as cannot be determined.

The base is `spec/` alone on this declaration; the node runs E1b's rules (C-K4.7) on E2's estimate from the move's update. One line differs, as expected: the band's last haul takes the bay from 21 to 19, below the floor. `spec/`'s one inform-only rule admits it with its warning, and `stock_guard` refuses it. The listing rows that differ are the known `spec/` gap.

```sh
uv run --frozen --with grpcio-tools==1.86.1 --with grpcio==1.86.1 --with protobuf==7.37.1 \
    --with websockets==17.4 python notes/mission-3/response-paths/fishery/path_b_plays.py
uv run --frozen --with grpcio-tools==1.86.1 --with grpcio==1.86.1 --with protobuf==7.37.1 \
    --with websockets==17.4 pytest notes/mission-3/response-paths/fishery/tests/test_path_b_plays.py -v
```

The run of Fri 01 Jan 2027, 19:31:05 to 19:31:56, pasted whole, with its exit status:

```text
sequence band (N2): spec/ alone, and E1b's rules on E2's estimate
call                                | base (spec/)                             | node (CometBFT v0.38.17)
                                    | decision  refused by   move      n gauges | decision  refused by   move      n gauges |
open_season                         | admitted  -            applied   0     40 | admitted  -            applied   0     40 | same    block 2 seq 0
tok-scientist survey outside=27     | admitted  -            applied   1      - | admitted  -            applied   1      - | same    block 4 seq 1
tok-skipper-1 harvest 3             | admitted with a warning -            applied   2 running 27 green warn out_of_band | admitted with a warning -            applied   2 running 27 green warn out_of_band | same    block 5 seq 2
tok-scientist survey outside=27     | admitted  -            applied   3     24 | admitted  -            applied   3     24 | same    block 7 seq 3
tok-skipper-1 harvest 1             | admitted  -            applied   4 running 27 green | admitted  -            applied   4 running 27 green | same    block 8 seq 4
tok-skipper-1 harvest 2             | admitted with a warning -            applied   5 running 26 green warn out_of_band | admitted with a warning -            applied   5 running 26 green warn out_of_band | same    block 9 seq 5
tok-steward latch amber             | admitted  -            applied   6 24 green | admitted  -            applied   6 24 green | same    block 10 seq 6
tok-scientist survey outside=28     | admitted  -            applied   7  amber | admitted  -            applied   7  amber | same    block 12 seq 7
tok-skipper-1 harvest 1             | admitted with a warning -            applied   8 running 28 amber warn out_of_band | admitted with a warning -            applied   8 running 28 amber warn out_of_band | same    block 13 seq 8
tok-scientist survey outside=34     | admitted  -            applied   9     27 | admitted  -            applied   9     27 | same    block 15 seq 9
tok-skipper-1 harvest 1             | admitted  -            applied  10 running 34 amber | admitted  -            applied  10 running 34 amber | same    block 16 seq 10
tok-steward latch green             | admitted  -            applied  11 33 amber | admitted  -            applied  11 33 amber | same    block 17 seq 11
tok-scientist survey outside=21     | admitted  -            applied  12  green | admitted  -            applied  12  green | same    block 19 seq 12
tok-skipper-1 harvest 2             | admitted with a warning -            applied  13 running 21 green warn out_of_band | refused   stock_guard  -        13 running 21 green | DIFFERS block 20 seq 13
shoal open_season                   | admitted  -            applied  14     25 | admitted  -            applied  14     25 | same    block 21 seq 14
tok-steward-withdrawn shoal latch amber| refused   latch        -        15 25 green | refused   latch        -        15 25 green | same    block 22 seq 15

16 calls, 1 differ; 0 listings of 0 rows, 0 differ (0 the known spec/ gap)

sequence recovery (N3): spec/ alone, and E1b's rules on E2's estimate
call                                | base (spec/)                             | node (CometBFT v0.38.17)
                                    | decision  refused by   move      n gauges | decision  refused by   move      n gauges |
open_season                         | admitted  -            applied   0     40 | admitted  -            applied   0     40 | same    block 2 seq 0
tok-scientist survey outside=15,out | admitted  -            applied   1      - | admitted  -            applied   1      - | same    block 4 seq 1
tok-skipper-1 harvest 1             | refused   stock_sighted -         2 running 15 green | refused   stock_sighted -         2 running 15 green | same    block 5 seq 2
tok-steward recover                 | admitted  -            applied   3     15 | admitted  -            applied   3     15 | same    block 6 seq 3
tok-skipper-1 harvest 1             | refused   harvest/harvest/catch/stock_sighted -         4 running 15 green | refused   harvest/harvest/catch/stock_sighted -         4 running 15 green | same    block 7 seq 4
tok-steward restock 3               | admitted  -            applied   5     15 | admitted  -            applied   5     15 | same    block 8 seq 5
list tok-steward                    | actor https://authority.test#steward n 6                  | actor https://authority.test#steward n 6                  | same    block 8
  restock bay                       | restock          bay refused room_to_grow     P4          | restock          bay refused room_to_grow, not evaluated P4          | DIFFERS known spec/ gap (C-B5.3; node conforms)
tok-scientist survey outside=out    | admitted  -            applied   6     18 | admitted  -            applied   6     18 | same    block 10 seq 6
tok-steward restock 1               | refused   trawl_reads  -         7     18 | refused   trawl_reads  -         7     18 | same    block 11 seq 7
restock 1                           | refused   trawl_reads  -         8     18 | refused   trawl_reads  -         8     18 | same    block 12 seq 8

9 calls, 0 differ; 1 listings of 1 rows, 1 differ (1 the known spec/ gap)
  the handler: restock bay held for the warden: MUST trawl_reads, the trawl gives no reading
  the handler: restock bay held for the warden: MUST trawl_reads, the trawl gives no reading

sequence wind-down (N6, and N5's restock): spec/ alone, and E1b's rules on E2's estimate
call                                | base (spec/)                             | node (CometBFT v0.38.17)
                                    | decision  refused by   move      n gauges | decision  refused by   move      n gauges |
open_season                         | admitted  -            applied   0     40 | admitted  -            applied   0     40 | same    block 2 seq 0
shoal open_season                   | admitted  -            applied   1     25 | admitted  -            applied   1     25 | same    block 3 seq 1
tok-scientist survey outside=reduced,17| admitted  -            applied   2      - | admitted  -            applied   2      - | same    block 5 seq 2
tok-skipper-2 shoal harvest 1       | refused   running      -         3 reduced 25 green | refused   running      -         3 reduced 25 green | same    block 6 seq 3
restock 3                           | admitted  -            applied   4     17 | admitted  -            applied   4     17 | same    block 7 seq 4
tok-scientist survey outside=draining| admitted  -            applied   5     20 | admitted  -            applied   5     20 | same    block 9 seq 5
tok-skipper-1 harvest 1             | refused   running      -         6 draining 20 green | refused   running      -         6 draining 20 green | same    block 10 seq 6
list tok-steward                    | actor https://authority.test#steward n 7                  | actor https://authority.test#steward n 7                  | same    block 10
  restock bay                       | restock          bay refused room_to_grow     P1,P2,P3    | restock          bay refused room_to_grow, not evaluated P1,P2,P3    | DIFFERS known spec/ gap (C-B5.3; node conforms)
  close_season bay                  | close_season     bay allowed                  P1,P2,P3    | close_season     bay allowed, not evaluated   P1,P2,P3    | DIFFERS known spec/ gap (C-B5.3; node conforms)
  latch bay                         | latch            bay allowed, not evaluated   P1,P2,P3    | latch            bay allowed, not evaluated   P1,P2,P3    | same
  recover bay                       | recover          bay allowed                  P1,P2,P3    | recover          bay allowed, not evaluated   P1,P2,P3    | DIFFERS known spec/ gap (C-B5.3; node conforms)
  restock shoal                     | restock          shoal refused room_to_grow     P1,P2,P3    | restock          shoal refused room_to_grow, not evaluated P1,P2,P3    | DIFFERS known spec/ gap (C-B5.3; node conforms)
  close_season shoal                | close_season     shoal allowed                  P1,P2,P3    | close_season     shoal allowed, not evaluated   P1,P2,P3    | DIFFERS known spec/ gap (C-B5.3; node conforms)
  latch shoal                       | latch            shoal allowed, not evaluated   P1,P2,P3    | latch            shoal allowed, not evaluated   P1,P2,P3    | same
  recover shoal                     | recover          shoal allowed                  P1,P2,P3    | recover          shoal allowed, not evaluated   P1,P2,P3    | DIFFERS known spec/ gap (C-B5.3; node conforms)
tok-steward close_season            | admitted  -            applied   7     20 | admitted  -            applied   7     20 | same    block 11 seq 7
tok-steward shoal close_season      | admitted  -            applied   8     25 | admitted  -            applied   8     25 | same    block 12 seq 8
shoal restock 1                     | refused   restock/restock/stock -         9     25 | refused   restock/restock/stock -         9     25 | same    block 13 seq 9

10 calls, 0 differ; 1 listings of 8 rows, 6 differ (6 the known spec/ gap)

exit status 0
```

The tests, the run of 19:31:56 to 19:32:47:

```text
notes/mission-3/response-paths/fishery/tests/test_path_b_plays.py::test_n2_the_band_coupling_warns_in_the_band_as_it_does_the_split_haul PASSED [ 11%]
notes/mission-3/response-paths/fishery/tests/test_path_b_plays.py::test_n2_the_agent_latches_amber_the_warning_holds_just_inside_and_clears_well_inside PASSED [ 22%]
notes/mission-3/response-paths/fishery/tests/test_path_b_plays.py::test_the_band_edge_above_the_floor_leaves_a_band_before_stock_guard_refuses PASSED [ 33%]
notes/mission-3/response-paths/fishery/tests/test_path_b_plays.py::test_n2_a_latch_outside_its_colours_is_cannot_be_determined_never_green PASSED [ 44%]
notes/mission-3/response-paths/fishery/tests/test_path_b_plays.py::test_n3_a_claim_withdrawn_the_agents_next_move_is_refused_as_not_permissible PASSED [ 55%]
notes/mission-3/response-paths/fishery/tests/test_path_b_plays.py::test_n3_a_gauge_fails_in_a_collapse_and_the_agent_moves_the_case_to_recovery PASSED [ 66%]
notes/mission-3/response-paths/fishery/tests/test_path_b_plays.py::test_n3_both_gauges_out_the_handler_holds_the_restock_for_the_warden_who_cannot_pass PASSED [ 77%]
notes/mission-3/response-paths/fishery/tests/test_path_b_plays.py::test_n3_n6_the_agents_plays_are_offered_in_its_listing_by_stage PASSED [ 88%]
notes/mission-3/response-paths/fishery/tests/test_path_b_plays.py::test_n6_draining_refuses_harvest_and_the_agent_closes_each_case_in_order PASSED [100%]
============================== 9 passed in 50.83s ==============================
```

## F1c: path B's rows on E4's ledger

`path_b_ledger.py` and `tests/test_path_b_ledger.py` (trace `work-packages/WP37-F1c-trace.md`). It imports F1's register and office world (`path_b.py`), WP36-E4's ledger (`notes/mission-3/closure/fishery/ledger.py`: its slot, pipeline, export with its reader, and logging carrier) and F2's holding worker (`f2/quota.py`), and edits none. The rules are `spec/`'s on both sides, as F1's.

- **N1**: three assessments, the stock set to 12 from outside before the second and restocked before the third. `assessed` is the test-side reader: given the export's lines and the acceptable ranges as plain pairs, it reads only an export whose check holds, and gives each assessment's index, its metrics and the names out of range.
- **N10's in-game part**: the log's sink down for calls 2 to 5 (`OUTAGE`), the custodian's monitor writing *unrecorded* in the register on a survey's block at call 3, and *running* at call 6, each scripted as an outside change, not driven by the sink. In the log outcomes, `e` is emitted and `?` cannot be determined.
- **N6's chain part**: h1 held by F2's worker, as in F2b's queued run, on F1's declaration, where the restock carries no `running` guard; the warden's `close_season` is the closing write, and the holder's anchor is the closing entry's hash, taken by the test.

Each entry is shown with E4's line (kind, case, provenance, hash and predecessor), a stock entry with its stock. Two of E4's stand-ins show in them. The value byoo wrote reaches the chain only as the census reports it, observed (36 after the haul of 4), or not at all (42 after the restock in the closing run, which no census reading follows), since the actuated entry holds the stock the move read: the candidate's base defect 25 (`notes/mission-3/closure/trades/own-write.md`). The chain, its check and the export are PC3's stand-in, with the Merkle tree, signed head and trusted time named, not built (default 4).

```sh
uv run --frozen --with grpcio-tools==1.86.1 --with grpcio==1.86.1 --with protobuf==7.37.1 \
    --with websockets==17.4 python notes/mission-3/response-paths/fishery/path_b_ledger.py
uv run --frozen --with grpcio-tools==1.86.1 --with grpcio==1.86.1 --with protobuf==7.37.1 \
    --with websockets==17.4 pytest notes/mission-3/response-paths/fishery/tests/test_path_b_ledger.py -v
```

The run of Fri 01 Jan 2027, 20:37:56 to 20:38:30, pasted whole, with its exit status:

```text
sequence assessments (N1), spec/'s rules, E4's carrier
call                                | base (spec/)                             | node (CometBFT v0.38.17)
                                    | decision  refused by   move      n gauges | decision  refused by   move      n gauges |
open_season                         | admitted  -            applied   0     40 | admitted  -            applied   0     40 | same    block 2 seq 0
tok-scientist None a_y              | admitted  -            applied   1 overcatch=0 depletion=0 | admitted  -            applied   1 overcatch=0 depletion=0 | same    block 3 seq 1
tok-skipper-1 harvest 4             | admitted  -            applied   2 running 40 | admitted  -            applied   2 running 40 | same    block 4 seq 2
tok-scientist survey outside=12     | admitted  -            applied   3     36 | admitted  -            applied   3     36 | same    block 6 seq 3
tok-scientist None a_y              | admitted  -            applied   4 overcatch=0 depletion=8 out | admitted  -            applied   4 overcatch=0 depletion=8 out | same    block 7 seq 4
restock 5                           | admitted  -            applied   5     12 | admitted  -            applied   5     12 | same    block 8 seq 5
tok-scientist None a_y              | admitted  -            applied   6 overcatch=0 depletion=3 | admitted  -            applied   6 overcatch=0 depletion=3 | same    block 9 seq 6

7 calls, 0 differ
  log outcomes: e e e e e e e
  staged bay actuated be69f9<-
  measurement None actuated 688b3f<-
  landed bay actuated 5a0ea5<be69f9
  stock_seen bay actuated 14f4fc<5a0ea5 stock 40
  stock_seen bay observed 57f4b5<14f4fc stock 36
  measurement None actuated a69a90<688b3f
  stock_seen bay observed 2026bb<57f4b5 stock 12
  restocked bay actuated 85d39a<2026bb
  stock_seen bay actuated d2736d<85d39a stock 12
  measurement None actuated 7ee9a5<a69a90
  stock_seen bay observed c59653<d2736d stock 17
  the reader: assessment n 1: overcatch=0 depletion=0; out of range: -
  the reader: assessment n 4: overcatch=0 depletion=8; out of range: ['depletion']
  the reader: assessment n 6: overcatch=0 depletion=3; out of range: -

sequence unrecorded (N10, the sink down at 2 to 5), spec/'s rules, E4's carrier
call                                | base (spec/)                             | node (CometBFT v0.38.17)
                                    | decision  refused by   move      n gauges | decision  refused by   move      n gauges |
open_season                         | admitted  -            applied   0     40 | admitted  -            applied   0     40 | same    block 2 seq 0
tok-skipper-1 harvest 2             | admitted  -            applied   1 running 40 | admitted  -            applied   1 running 40 | same    block 3 seq 1
tok-skipper-1 harvest 2             | admitted  -            applied   2 running 38 | admitted  -            applied   2 running 38 | same    block 4 seq 2
tok-scientist survey outside=unrecorded| admitted  -            applied   3     36 | admitted  -            applied   3     36 | same    block 6 seq 3
tok-skipper-1 harvest 2             | refused   running      -         4 unrecorded 36 | refused   running      -         4 unrecorded 36 | same    block 7 seq 4
restock 2                           | admitted  -            applied   5     36 | admitted  -            applied   5     36 | same    block 8 seq 5
tok-scientist survey outside=running| admitted  -            applied   6     38 | admitted  -            applied   6     38 | same    block 10 seq 6
tok-skipper-1 harvest 2             | admitted  -            applied   7 running 38 | admitted  -            applied   7 running 38 | same    block 11 seq 7

8 calls, 0 differ
  log outcomes: e e ? ? ? ? e e
  staged bay actuated be69f9<-
  landed bay actuated 5dd339<be69f9
  stock_seen bay actuated 67e184<5dd339 stock 40
  landed bay actuated fdac98<67e184
  stock_seen bay actuated 7d4ef8<fdac98 stock 38
  stock_seen bay observed 7a1d92<7d4ef8 stock 38
  stock_seen bay observed f98fc3<7a1d92 stock 36
  refusal bay observed e38dc5<f98fc3
  restocked bay actuated ff5794<e38dc5
  stock_seen bay actuated 7e6f02<ff5794 stock 36
  stock_seen bay observed 46547d<7e6f02 stock 38
  landed bay actuated 08047e<46547d
  stock_seen bay actuated 0cf55a<08047e stock 38

sequence closing (N6's chain part), option (g), the landing h1 held
call                        | base (spec/)                             | reply   | settled through the worker
                            | decision  refused by   move      n gauges | move    | decision  refused by   move      n gauges |
open_season                 | admitted  -            applied   0     40 | queued  | admitted  -            applied   0     40 | same    block 2, receipt 3
tok-skipper-1 harvest 4 h1  | admitted  -            queued    1 running 40 | queued  | admitted  -            queued    1 running 40 | same    block 4
tok-scientist survey outsid | admitted  -            applied   2      - | applied | admitted  -            applied   2      - | same    block 5
tok-skipper-2 harvest 3     | refused   running      -         3 draining 40 | -       | refused   running      -         3 draining 40 | same    block 6
restock 2                   | admitted  -            applied   4     40 | queued  | admitted  -            applied   4     40 | same    block 7, receipt 9
close_season                | admitted  -            applied   5     42 | queued  | admitted  -            applied   5     42 | same    block 10, receipt 11

6 calls, 0 differ
  late receipt h1: mismatch, the move stale, block 8
  staged bay actuated be69f9<-
  refusal bay observed 08299d<be69f9
  restocked bay actuated 24df92<08299d
  stock_seen bay actuated 7d9990<24df92 stock 40
  staged bay actuated 0ac250<7d9990
  the holder's anchor 0ac250: Chain(ok=True, position=None, anchored=True)
  the closing entry dropped, no anchor: Chain(ok=True, position=None, anchored=None)
  the closing entry dropped, the anchor: Chain(ok=False, position=3, anchored=False)
a fresh application given the node's stored blocks:
  first run app hash b7c7f5a92a8a1762, 6 results, 5 ledger entries, the last 0ac2500f2c58d91c
  replay    app hash b7c7f5a92a8a1762, 6 results, 5 ledger entries, the last 0ac2500f2c58d91c
  results, ledger, app hash: same, same, same
  the replay's export the same: True
exit status 0
```

The tests, the run of 20:57:02 to 20:57:37 (round A):

```text
notes/mission-3/response-paths/fishery/tests/test_path_b_ledger.py::test_n1_each_assessment_is_recorded_and_read_out_of_the_export_with_json_alone PASSED [  9%]
notes/mission-3/response-paths/fishery/tests/test_path_b_ledger.py::test_n1_an_altered_assessment_is_refused_by_the_reader_at_its_place PASSED [ 18%]
notes/mission-3/response-paths/fishery/tests/test_path_b_ledger.py::test_n1_a_malformed_assessment_is_refused_at_its_line[payload0-None] PASSED [ 27%]
notes/mission-3/response-paths/fishery/tests/test_path_b_ledger.py::test_n1_a_malformed_assessment_is_refused_at_its_line[payload1-None] PASSED [ 36%]
notes/mission-3/response-paths/fishery/tests/test_path_b_ledger.py::test_n1_a_malformed_assessment_is_refused_at_its_line[payload2-None] PASSED [ 45%]
notes/mission-3/response-paths/fishery/tests/test_path_b_ledger.py::test_n1_a_malformed_assessment_is_refused_at_its_line[payload3-None] PASSED [ 54%]
notes/mission-3/response-paths/fishery/tests/test_path_b_ledger.py::test_n1_a_malformed_assessment_is_refused_at_its_line[payload4-None] PASSED [ 63%]
notes/mission-3/response-paths/fishery/tests/test_path_b_ledger.py::test_n1_a_malformed_assessment_is_refused_at_its_line[payload5-versions5] PASSED [ 72%]
notes/mission-3/response-paths/fishery/tests/test_path_b_ledger.py::test_n6_a_queued_harvest_settles_by_its_late_receipt_before_the_closing_write PASSED [ 81%]
notes/mission-3/response-paths/fishery/tests/test_path_b_ledger.py::test_n6_the_closed_chain_checks_against_the_holders_anchor PASSED [ 90%]
notes/mission-3/response-paths/fishery/tests/test_path_b_ledger.py::test_n10_unrecorded_refuses_harvest_and_the_window_before_it_is_open PASSED [100%]
============================= 11 passed in 34.13s ==============================
```

## F2: path A's picks through the node (WP37-F2)

WP37's D-4 for A2's needs and N10's custodian part (`../synthesis.md`, section 5, F2's rows). Phase 3 proof, not the base (R-18, as `work-packages/MISSION-3-decisions.md`, Fri 01 Jan 2027, 02:21 reads it). The code is in `f2/`: it imports E1b's extended fishery (`notes/mission-3/closure/fishery/applied.py`) and, through it, the harness of WP33 and WP35, and copies or edits neither. Trace: `work-packages/WP37-F2-trace.md`.

**N7, adapt inside the game, rung 0** (`f2/quota.py`; stress scenario 2, first half). A fishing association's warden changes the bay's `quota` while two landings are queued. The quota is a fact written by a granted `set_quota` (C-K1.3) within the open stage's write scope (C-K2.7), held within bounds of 5 to 20 by a MUST guard on the posterior (C-P2.5). The bounds sit in the declaration, so only a revision moves them (N8). One run on the cached CometBFT v0.38.17, one validator on 127.0.0.1, the node started and stopped by its own PID:

- the worker under (g) holds the two landings, so the system of record takes them only after the warden's change. Each landing's conditional write carries the quota's token its check read, so each is answered mismatch and found stale (C-B1.2, C-B5.14, C-B5.27);
- a value out of bounds is not admissible, and a skipper's `set_quota` is not permissible to the role;
- the quota's record moves from token 1 to token 2, the versioned change, and the next landing reads the new quota of 8;
- the admitted `set_quota` makes no ledger entry in the run: its three entries are the two refusals and h3's landing. This is the candidate's base defect 3, a write settled at its receipt writing no entry; a version named on each event is E4's (C-B3.3);
- `spec/` settles a write in its call, so its base is given the same history in its own terms: each held landing's system of record is unreachable in the call, and its mismatch receipt comes before the next call. Every line is compared with it;
- a fresh application given the node's stored blocks gives the result at every resolution index again, with the same ledger and app hash, and reads no sensor.

```sh
uv run --frozen --with grpcio-tools==1.86.1 --with grpcio==1.86.1 --with protobuf==7.37.1 \
    --with websockets==17.4 python notes/mission-3/response-paths/fishery/f2/quota.py
uv run --frozen --with grpcio-tools==1.86.1 --with grpcio==1.86.1 --with protobuf==7.37.1 \
    --with websockets==17.4 pytest notes/mission-3/response-paths/fishery/f2/tests -v
```

The `gauges` column shows the quota each call's case read. The run of Fri 01 Jan 2027, 18:00:38 to 18:00:54, pasted whole, with its exit status:

```text
sequence quota, option (g), the application's rule check, the landings held
call                        | base (spec/)                             | reply   | settled through the worker
                            | decision  refused by   move      n gauges | move    | decision  refused by   move      n gauges |
open_season                 | admitted  -            applied   0  10.00 | queued  | admitted  -            applied   0  10.00 | same    block 2, receipt 3
tok-skipper-1 harvest 4 h1  | admitted  -            queued    1  10.00 | queued  | admitted  -            queued    1  10.00 | same    block 4
tok-skipper-2 harvest 3 h2  | admitted  -            queued    2  10.00 | queued  | admitted  -            queued    2  10.00 | same    block 5
set_quota 40                | refused   quota_in_bounds -         3  10.00 | -       | refused   quota_in_bounds -         3  10.00 | same    block 6
tok-skipper-1 set_quota 12  | refused   set_quota    -         4  10.00 | -       | refused   set_quota    -         4  10.00 | same    block 7
set_quota 8                 | admitted  -            applied   5  10.00 | queued  | admitted  -            applied   5  10.00 | same    block 8, receipt 11
tok-skipper-1 harvest 2 h3  | admitted  -            applied   6   8.00 | queued  | admitted  -            applied   6   8.00 | same    block 12, receipt 13

7 calls, 0 differ
  late receipt h1: mismatch, the move stale, block 9
  late receipt h2: mismatch, the move stale, block 10
  the bay's quota in the system of record: 8, token 2
a fresh application given the node's stored blocks:
  first run app hash 7a9e1016f2cdc1bd, 7 results, 3 ledger entries, the last 0ab222caa7245cbb
  replay    app hash 7a9e1016f2cdc1bd, 7 results, 3 ledger entries, the last 0ab222caa7245cbb
  results, ledger, app hash: same, same, same
  the result at each of 7 resolution indices: 0 differ
  sensor reads: first run 63, replay 0
exit status 0
```

The tests, the run of 18:00:54 to 18:01:11:

```text
notes/mission-3/response-paths/fishery/f2/tests/test_f2_quota.py::test_c_k1_3_set_quota_is_granted_to_the_warden_alone_at_the_open_stage PASSED [ 20%]
notes/mission-3/response-paths/fishery/f2/tests/test_f2_quota.py::test_c_p2_5_the_bounds_are_a_must_guard_on_the_posterior PASSED [ 40%]
notes/mission-3/response-paths/fishery/f2/tests/test_f2_quota.py::test_n7_each_call_matches_the_base_line_by_line PASSED [ 60%]
notes/mission-3/response-paths/fishery/f2/tests/test_f2_quota.py::test_n7_queued_landings_go_stale_when_the_quota_they_read_changes PASSED [ 80%]
notes/mission-3/response-paths/fishery/f2/tests/test_f2_quota.py::test_n7_replay_is_exact_at_each_resolution_index PASSED [100%]
============================== 5 passed in 15.80s ==============================
```

**N8, adapt onto the game, its first part: the drain guard** (`f2/drain.py`, WP37-F2b; trace `work-packages/WP37-F2b-trace.md`). A2's T-1 pick: a MUST guard `not_draining` on each write the designer chooses, reading the observed kind `regime`. By the PM's default of 10:04 that kind has one build, F1's register sensor (`path_b.register_sensor`, over the office's register outside every case), so the office writing *draining* there is the custodian's posture for a release, reaching every case by observation and by no move. The guard holds for *running*, *reduced* and *unrecorded*, fails for *draining*, and cannot be determined where the register cannot be read or reads anything else (C-B5.9). The declaration is E1a's with F2's `set_quota`, so the writes are `open_season`, `harvest`, `restock`, `close_season` and `set_quota`. Two runs on the cached CometBFT v0.38.17, one validator on 127.0.0.1, each node started and stopped by its own PID, `spec/`'s rules on both sides:

- **the drain, every write guarded**, with a listing as a query, as F1's: under *draining* each of the five writes is refused, naming `not_draining`, at the open stage and, for `open_season`, where the case has none; the survey, a read, is admitted; the warden's listing names the guard in every write row of each case; a register reading `lots` or nothing refuses as cannot be determined (the 09:55 rule: a refusal line, not a crash); back to *running*, a landing and the close are admitted;
- **a landing queued before the drain**, on the worker under (g) with F2's holding worker, the recovery move `restock` spared (the PM's default 3 of 10:04; the synthesis, section 2): under *draining* a new landing is refused and the restock admitted. The guard never reaches h1, admitted under *running*: the actuator adapter's late receipt settles it (C-B1.14, C-B5.27), and no move composes one. It comes back mismatch and h1 goes stale: its check read the register's token, which the office's write moved, and the bay's stock, which the spared restock moved (C-B1.2, C-B5.14). Since any write moves a record's token, every write to the register, a return to *running* included, makes stale each queued move whose check read it, in every case (`test_n8_a_write_to_the_register_alone_makes_a_queued_move_stale`: only the register moves, *draining* then *running*, and h1 goes stale; with nothing moved, it is applied);
- the replay of the second run's stored blocks gives its results, ledger and app hash again with no sensor read. The replay across both version boundaries, each event naming its version, is E4's (C-B3.3), and F2c's.

```sh
uv run --frozen --with grpcio-tools==1.86.1 --with grpcio==1.86.1 --with protobuf==7.37.1 \
    --with websockets==17.4 python notes/mission-3/response-paths/fishery/f2/drain.py
uv run --frozen --with grpcio-tools==1.86.1 --with grpcio==1.86.1 --with protobuf==7.37.1 \
    --with websockets==17.4 pytest notes/mission-3/response-paths/fishery/f2/tests/test_f2_drain.py -v
```

The `gauges` column shows the register each call's case read; a call that reads no register shows none. The listing's eight differing rows are the known `spec/` gap alone (C-B5.3). The run of Fri 01 Jan 2027, 19:01:49 to 19:02:27, pasted whole, with its exit status:

```text
sequence drain, every write guarded, spec/'s rules on both sides
call                                | base (spec/)                             | node (CometBFT v0.38.17)
                                    | decision  refused by   move      n gauges | decision  refused by   move      n gauges |
open_season                         | admitted  -            applied   0 running | admitted  -            applied   0 running | same    block 2 seq 0
cove open_season                    | admitted  -            applied   1 running | admitted  -            applied   1 running | same    block 3 seq 1
tok-skipper-1 harvest 2             | admitted  -            applied   2 running | admitted  -            applied   2 running | same    block 4 seq 2
tok-scientist survey outside=draining| admitted  -            applied   3      - | admitted  -            applied   3      - | same    block 6 seq 3
tok-skipper-1 harvest 2             | refused   not_draining -         4 draining | refused   not_draining -         4 draining | same    block 7 seq 4
restock 2                           | refused   not_draining -         5 draining | refused   not_draining -         5 draining | same    block 8 seq 5
set_quota 8                         | refused   not_draining -         6 draining | refused   not_draining -         6 draining | same    block 9 seq 6
close_season                        | refused   not_draining -         7 draining | refused   not_draining -         7 draining | same    block 10 seq 7
shoal open_season                   | refused   not_draining -         8 draining | refused   not_draining -         8 draining | same    block 11 seq 8
tok-scientist cove survey           | admitted  -            applied   9      - | admitted  -            applied   9      - | same    block 12 seq 9
list tok-warden                     | actor https://authority.test#warden n 10                  | actor https://authority.test#warden n 10                  | same    block 12
  harvest bay                       | harvest          bay refused under_quota/not_draining -           | harvest          bay refused under_quota/not_draining, not evaluated -           | DIFFERS known spec/ gap (C-B5.3; node conforms)
  restock bay                       | restock          bay refused room_to_grow/not_draining -           | restock          bay refused room_to_grow/not_draining, not evaluated -           | DIFFERS known spec/ gap (C-B5.3; node conforms)
  close_season bay                  | close_season     bay refused not_draining     -           | close_season     bay refused not_draining, not evaluated -           | DIFFERS known spec/ gap (C-B5.3; node conforms)
  set_quota bay                     | set_quota        bay refused quota_in_bounds/not_draining, not evaluated -           | set_quota        bay refused quota_in_bounds/not_draining, not evaluated -           | same
  harvest cove                      | harvest          cove refused under_quota/not_draining -           | harvest          cove refused under_quota/not_draining, not evaluated -           | DIFFERS known spec/ gap (C-B5.3; node conforms)
  restock cove                      | restock          cove refused room_to_grow/not_draining -           | restock          cove refused room_to_grow/not_draining, not evaluated -           | DIFFERS known spec/ gap (C-B5.3; node conforms)
  close_season cove                 | close_season     cove refused not_draining     -           | close_season     cove refused not_draining, not evaluated -           | DIFFERS known spec/ gap (C-B5.3; node conforms)
  set_quota cove                    | set_quota        cove refused quota_in_bounds/not_draining, not evaluated -           | set_quota        cove refused quota_in_bounds/not_draining, not evaluated -           | same
  open_season shoal                 | open_season      shoal refused not_draining     -           | open_season      shoal refused not_draining, not evaluated -           | DIFFERS known spec/ gap (C-B5.3; node conforms)
  a_y                               | a_y              -   allowed                  -           | a_y              -   allowed, not evaluated   -           | DIFFERS known spec/ gap (C-B5.3; node conforms)
tok-scientist survey outside=lots   | admitted  -            applied  10      - | admitted  -            applied  10      - | same    block 14 seq 10
tok-skipper-1 harvest 2             | refused   not_draining -        11   lots | refused   not_draining -        11   lots | same    block 15 seq 11
tok-scientist survey outside=None   | admitted  -            applied  12      - | admitted  -            applied  12      - | same    block 17 seq 12
tok-skipper-1 harvest 2             | refused   not_draining -        13      - | refused   not_draining -        13      - | same    block 18 seq 13
tok-scientist survey outside=running| admitted  -            applied  14      - | admitted  -            applied  14      - | same    block 20 seq 14
tok-skipper-1 harvest 2             | admitted  -            applied  15 running | admitted  -            applied  15 running | same    block 21 seq 15
close_season                        | admitted  -            applied  16 running | admitted  -            applied  16 running | same    block 22 seq 16

17 calls, 0 differ; 1 listings of 10 rows, 8 differ (8 the known spec/ gap)
listing 1 through the node, each row in full
  harvest      bay   refused cannot be determined under_quota, not admissible not_draining
  restock      bay   refused cannot be determined room_to_grow, not admissible not_draining
  close_season bay   refused not admissible not_draining
  set_quota    bay   refused cannot be determined quota_in_bounds, not admissible not_draining
  harvest      cove  refused cannot be determined under_quota, not admissible not_draining
  restock      cove  refused cannot be determined room_to_grow, not admissible not_draining
  close_season cove  refused not admissible not_draining
  set_quota    cove  refused cannot be determined quota_in_bounds, not admissible not_draining
  open_season  shoal refused not admissible not_draining
  a_y          -     allowed

sequence queued, option (g), restock spared, the landing h1 held
call                        | base (spec/)                             | reply   | settled through the worker
                            | decision  refused by   move      n gauges | move    | decision  refused by   move      n gauges |
open_season                 | admitted  -            applied   0 running | queued  | admitted  -            applied   0 running | same    block 2, receipt 3
tok-skipper-1 harvest 4 h1  | admitted  -            queued    1 running | queued  | admitted  -            queued    1 running | same    block 4
tok-scientist survey outsid | admitted  -            applied   2      - | applied | admitted  -            applied   2      - | same    block 5
tok-skipper-2 harvest 3     | refused   not_draining -         3 draining | -       | refused   not_draining -         3 draining | same    block 6
restock 2                   | admitted  -            applied   4      - | queued  | admitted  -            applied   4      - | same    block 7, receipt 9
tok-scientist survey outsid | admitted  -            applied   5      - | applied | admitted  -            applied   5      - | same    block 10
tok-skipper-2 harvest 2 h3  | admitted  -            applied   6 running | queued  | admitted  -            applied   6 running | same    block 11, receipt 12

7 calls, 0 differ
  late receipt h1: mismatch, the move stale, block 8
a fresh application given the node's stored blocks:
  first run app hash 9bf01cfff994bab7, 7 results, 3 ledger entries, the last e7e462a38b931121
  replay    app hash 9bf01cfff994bab7, 7 results, 3 ledger entries, the last e7e462a38b931121
  results, ledger, app hash: same, same, same
  sensor reads: first run 49, replay 0
exit status 0
```

The tests, the run of 19:16:19 to 19:17:15 (fix round):

```text
notes/mission-3/response-paths/fishery/f2/tests/test_f2_drain.py::test_n8_the_drain_guard_is_a_must_on_each_write_and_no_read PASSED [ 14%]
notes/mission-3/response-paths/fishery/f2/tests/test_f2_drain.py::test_n8_draining_refuses_each_write_with_its_reason_in_every_stage PASSED [ 28%]
notes/mission-3/response-paths/fishery/f2/tests/test_f2_drain.py::test_n8_reads_are_returned_while_draining_and_running_admits_writes_again PASSED [ 42%]
notes/mission-3/response-paths/fishery/f2/tests/test_f2_drain.py::test_n8_the_listing_names_the_drain_guard_in_each_write_row PASSED [ 57%]
notes/mission-3/response-paths/fishery/f2/tests/test_f2_drain.py::test_n8_a_register_unread_or_of_no_known_reading_refuses_as_cannot_be_determined PASSED [ 71%]
notes/mission-3/response-paths/fishery/f2/tests/test_f2_drain.py::test_n8_a_landing_queued_before_the_drain_settles_by_its_late_receipt PASSED [ 85%]
notes/mission-3/response-paths/fishery/f2/tests/test_f2_drain.py::test_n8_a_write_to_the_register_alone_makes_a_queued_move_stale PASSED [100%]
============================== 7 passed in 55.79s ==============================
```

**N8's release and return, N9's second game and N10's outage, on E4's ledger** (`f2/revision.py`, WP37-F2c; trace `work-packages/WP37-F2c-trace.md`). A2's sample organisation, a fishing association: its designer, governance (the council) and custodian. Three runs on the cached CometBFT v0.38.17, one validator on 127.0.0.1, each node started and stopped by its own PID, each on the carrier beside `spec/` and then given whole to a fresh application from the node's stored blocks:

- **the second game** (N9; A2's T-2, R1): a game declared with `spec/` as built over the fishery's deployment. Its one case holds the version proposed with its content (the quota's upper bound) and the version in force with the resolution index it starts at. The designer proposes, governance adopts or refuses, the custodian enacts, each at its stage (C-K1.3): the designer's own adoption is not permissible to the role, enacting a version not adopted is not admissible (`as_adopted`, C-P2.5), and after a refusal nothing is enacted. Its chain is the record of revisions (C-B3.8), and the fishery's plan is read from it, so the two ledgers join by version. A malformed proposal is refused naming `proposal_formed`, and an enactment whose index is no integer or not after the one in force naming `after_in_force`. The custodian's enactment is the emulated actuator's and settles in its call. A dispute goes to adjudication, where only the adjudicator rules, an entry naming the version it settles; an upheld revision may be disputed again, each ruling its own entry (WP37-F2d). This follows the chief engineer's ruling (WP37-decisions, 22:05): a dispute between the two is settled by a role the governance game declares; governance supervises. On the worker under (g), an enactment whose receipt never comes stays queued with its status unknown, a second enactment and a dispute cannot be determined, and nothing is applied or lost (C-B5.16; F2d);
- **the fishery at each version** (N8, N10): a version is F2b's drain with F1's `running` on `harvest` and the revision's upper bound on the quota. The evaluator at each resolution index is the plan's, and every entry names the version in force (C-B3.3). The outage reads *reduced* (the landing refused naming `running`, the restock admitted), then *draining* (each write refused naming `not_draining`). Version 2 starts at index 9, and its wrong bound of 200 admits the quota of 40 that version 1 refused, an entry naming version 2. Drained again, the fix is the return to version 1 at index 14 (A2's fix and return read as one release: the known-good version held ready, A1's kind 5): 40 is refused, and the warden sets 8, since a return restores the rules, not the state. On the carrier each write settles in its call, so the drain is quiet at once; the landing settled by its late receipt is F2b's. The replay across both boundaries gives every result, entry and version again;
- **the anchoring pipeline** (A2's T-3, R1): E4's pipeline, handing each entry's hash to governance's holder as it is appended (C-B3.9, C-P4.4). The bay's last entry dropped from the export passes the check without an anchor and fails at the holder's. A custodian who never returned is found by the holder: replaying the stored blocks under the adopted plan, the first result unlike the recorded one is at index 15, and the node itself halts on the app hash the next block. An unreachable pipeline's cannot be determined (C-B3.13) is WP36-E4b's, not on `dev`.

E4's stand-ins bound these rows: the anchor is a chain's last hash, with no Merkle tree, signed head or trusted time (PC3, default 4; the candidate's N4); and the census logs the stock byoo wrote as observed at its next read (indices 3, 6 and 12; gap 22, the candidate's base defect 25). Each version adds a `quota_set` rule to E4's slot, so an admitted `set_quota` is an entry naming its version (indices 10 and 16).

```sh
uv run --frozen --with grpcio-tools==1.86.1 --with grpcio==1.86.1 --with protobuf==7.37.1 \
    --with websockets==17.4 python notes/mission-3/response-paths/fishery/f2/revision.py
uv run --frozen --with grpcio-tools==1.86.1 --with grpcio==1.86.1 --with protobuf==7.37.1 \
    --with websockets==17.4 pytest notes/mission-3/response-paths/fishery/f2/tests/test_f2_revision.py -v
```

The second game's `gauges` column reads nothing, since no check reads the version in force; the fishery's shows the register each call read. Each app hash covers the nonces the requests carry, fresh each run with their expiry instants, so it differs between runs while the first run and its replay agree; the results and the ledger hashes are fixed whatever the hash seed. The run of Fri 01 Jan 2027, 22:03:47 to 22:05:02 (WP37-F2d round A), pasted whole, with its exit status:

```text
sequence revisions (N9), the second game
call                                | base (spec/)                             | node (CometBFT v0.38.17)
                                    | decision  refused by   move      n gauges | decision  refused by   move      n gauges |
propose 2 200                       | admitted  -            applied   0      - | admitted  -            applied   0      - | same    block 2 seq 0
adopt                               | refused   adopt        -         1      - | refused   adopt        -         1      - | same    block 3 seq 1
tok-council adopt                   | admitted  -            applied   2      - | admitted  -            applied   2      - | same    block 4 seq 2
tok-custodian enact 2 9             | admitted  -            applied   3      - | admitted  -            applied   3      - | same    block 5 seq 3
propose 1 20                        | admitted  -            applied   4      - | admitted  -            applied   4      - | same    block 6 seq 4
tok-council adopt                   | admitted  -            applied   5      - | admitted  -            applied   5      - | same    block 7 seq 5
tok-custodian enact 2 14            | refused   as_adopted   -         6      - | refused   as_adopted   -         6      - | same    block 8 seq 6
tok-custodian enact 1 14            | admitted  -            applied   7      - | admitted  -            applied   7      - | same    block 9 seq 7
propose 3 2000                      | admitted  -            applied   8      - | admitted  -            applied   8      - | same    block 10 seq 8
tok-council refuse                  | admitted  -            applied   9      - | admitted  -            applied   9      - | same    block 11 seq 9
tok-custodian enact 3 18            | refused   enact/enact  -        10      - | refused   enact/enact  -        10      - | same    block 12 seq 10

11 calls, 0 differ

a fresh application given the node's stored blocks:
  first run app hash a1155992010c3a7a, 11 results, 16 ledger entries, the last 413ee21b873f715d
  replay    app hash a1155992010c3a7a, 11 results, 16 ledger entries, the last 413ee21b873f715d
  results, ledger, app hash: same, same, same
the record of revisions, 16 entries, each with its index:
   0 staged fishery actuated 468c6c<- stage=proposed
   0 proposal fishery actuated 02c108<468c6c version=2 bound=200.0
   1 refusal fishery observed 6b784c<02c108 
   2 staged fishery actuated 7ff2b9<6b784c stage=adopted
   3 staged fishery actuated 563c86<7ff2b9 stage=in force
   3 enacted fishery actuated fc649e<563c86 version=2 at=9
   4 staged fishery actuated 2944ff<fc649e stage=proposed
   4 proposal fishery actuated c3b48d<2944ff version=1 bound=20.0
   5 staged fishery actuated cfc2b0<c3b48d stage=adopted
   6 refusal fishery observed 0b3e27<cfc2b0 
   7 staged fishery actuated 4d8766<0b3e27 stage=in force
   7 enacted fishery actuated d7fe8e<4d8766 version=1 at=14
   8 staged fishery actuated d4ea8e<d7fe8e stage=proposed
   8 proposal fishery actuated 54678f<d4ea8e version=3 bound=2000.0
   9 staged fishery actuated cd173c<54678f stage=in force
  10 refusal fishery observed 413ee2<cd173c 
  the holder's check: {'fishery': Chain(ok=True, position=None, anchored=True)}
  the plan it gives: ((0, '1', 20.0), (9, '2', 200.0), (14, '1', 20.0))

sequence season (N8, N10) at that plan
call                                | base (spec/)                             | node (CometBFT v0.38.17)
                                    | decision  refused by   move      n gauges | decision  refused by   move      n gauges |
open_season                         | admitted  -            applied   0 running | admitted  -            applied   0 running | same    block 2 seq 0
set_quota 40                        | refused   quota_in_bounds -         1 running | refused   quota_in_bounds -         1 running | same    block 3 seq 1
tok-skipper-1 harvest 2             | admitted  -            applied   2 running | admitted  -            applied   2 running | same    block 4 seq 2
tok-scientist survey outside=reduced| admitted  -            applied   3      - | admitted  -            applied   3      - | same    block 6 seq 3
tok-skipper-1 harvest 2             | refused   running      -         4 reduced | refused   running      -         4 reduced | same    block 7 seq 4
restock 2                           | admitted  -            applied   5 reduced | admitted  -            applied   5 reduced | same    block 8 seq 5
tok-scientist survey outside=draining| admitted  -            applied   6      - | admitted  -            applied   6      - | same    block 10 seq 6
set_quota 8                         | refused   not_draining -         7 draining | refused   not_draining -         7 draining | same    block 11 seq 7
tok-skipper-1 harvest 2             | refused   running/not_draining -         8 draining | refused   running/not_draining -         8 draining | same    block 12 seq 8
tok-scientist survey outside=running| admitted  -            applied   9      - | admitted  -            applied   9      - | same    block 14 seq 9
set_quota 40                        | admitted  -            applied  10 running | admitted  -            applied  10 running | same    block 15 seq 10
tok-skipper-1 harvest 2             | admitted  -            applied  11 running | admitted  -            applied  11 running | same    block 16 seq 11
tok-scientist survey outside=draining| admitted  -            applied  12      - | admitted  -            applied  12      - | same    block 18 seq 12
set_quota 8                         | refused   not_draining -        13 draining | refused   not_draining -        13 draining | same    block 19 seq 13
tok-scientist survey outside=running| admitted  -            applied  14      - | admitted  -            applied  14      - | same    block 21 seq 14
set_quota 40                        | refused   quota_in_bounds -        15 running | refused   quota_in_bounds -        15 running | same    block 22 seq 15
set_quota 8                         | admitted  -            applied  16 running | admitted  -            applied  16 running | same    block 23 seq 16
tok-skipper-1 harvest 2             | admitted  -            applied  17 running | admitted  -            applied  17 running | same    block 24 seq 17

18 calls, 0 differ

a fresh application given the node's stored blocks:
  first run app hash 0c7f3421b92827a3, 23 results, 20 ledger entries, the last 50939c21e0b38a72
  replay    app hash 0c7f3421b92827a3, 23 results, 20 ledger entries, the last 50939c21e0b38a72
  results, ledger, app hash: same, same, same
  versions the entries name, by index: [(0, 8, '1'), (10, 13, '2'), (15, 17, '1')]
  the holder's check: {'bay': Chain(ok=True, position=None, anchored=True)}
  the bay's last entry dropped: without an anchor Chain(ok=True, position=None, anchored=None) ; at the holder Chain(ok=False, position=18, anchored=False)

sequence season at ((0, '1', 20.0), (9, '2', 200.0)), replayed by the holder at the adopted plan

a fresh application given the node's stored blocks:
  first run app hash 2b8c075ed4ead624, 23 results, 20 ledger entries, the last ffa3fcdcd6b48171
  replay    app hash 552ef2ed1bc9b761, 21 results, 17 ledger entries, the last 244bcf2a5723e872
  the node halts at sequence index 16 of 18: panic: block.AppHash does not match AppHash after replay. Got 552EF2ED1BC9B76158F848CDAF6EA2431DB35EAC7B8E041D909EF95037989DA5, expected C3693B11F45A01805D2035B637115EAC52EB5735E4DFB7DC1ADD3046AA4BCCE6.
  results, ledger, app hash: DIFFER, DIFFER, DIFFER
  the first result unlike the recorded one: index 15

sequence lost (N9, C-B5.16), the enactment e1 never answered
call                        | base (spec/)                             | reply   | settled through the worker
                            | decision  refused by   move      n gauges | move    | decision  refused by   move      n gauges |
propose 2 200               | admitted  -            applied   0      - | queued  | admitted  -            applied   0      - | same    block 2, receipt 3
tok-council adopt           | admitted  -            applied   1      - | queued  | admitted  -            applied   1      - | same    block 4, receipt 5
tok-custodian enact 2 9 e1  | admitted  -            queued    2      - | queued  | admitted  -            queued    2      - | same    block 6
tok-custodian enact 2 9     | refused   after_in_force -         3      - | -       | refused   after_in_force -         3      - | same    block 7
tok-custodian dispute       | refused   settled      -         4      - | -       | refused   settled      -         4      - | same    block 8
a fresh application given the node's stored blocks:
  first run app hash 6cb6f0fc4b264258, 5 results, 5 ledger entries, the last 6fbd8506106a23e4
  replay    app hash 6cb6f0fc4b264258, 5 results, 5 ledger entries, the last 6fbd8506106a23e4
  results, ledger, app hash: same, same, same
  queued, no receipt: ['e1']; in force: ('1', 1)
exit status 0
```

The tests, the run of 22:05:02 to 22:07:01 (WP37-F2d round A):

```text
notes/mission-3/response-paths/fishery/f2/tests/test_f2_revision.py::test_n9_the_designer_proposes_governance_adopts_or_refuses_the_custodian_enacts PASSED [  9%]
notes/mission-3/response-paths/fishery/f2/tests/test_f2_revision.py::test_n9_the_record_of_revisions_is_one_chain_at_the_holder_and_gives_the_plan PASSED [ 18%]
notes/mission-3/response-paths/fishery/f2/tests/test_f2_revision.py::test_n10_reduced_then_draining_each_refusal_naming_the_posture PASSED [ 27%]
notes/mission-3/response-paths/fishery/f2/tests/test_f2_revision.py::test_n8_the_wrong_bound_the_return_and_each_entry_naming_its_version PASSED [ 36%]
notes/mission-3/response-paths/fishery/f2/tests/test_f2_revision.py::test_n8_the_replay_is_exact_across_both_version_boundaries PASSED [ 45%]
notes/mission-3/response-paths/fishery/f2/tests/test_f2_revision.py::test_n10_a_dropped_last_entry_shows_against_the_holders_anchor_not_without_it PASSED [ 54%]
notes/mission-3/response-paths/fishery/f2/tests/test_f2_revision.py::test_n9_a_custodian_running_another_declaration_is_found_by_the_holders_replay PASSED [ 63%]
notes/mission-3/response-paths/fishery/f2/tests/test_f2_revision.py::test_n9_a_malformed_revision_is_refused_not_a_crash PASSED [ 72%]
notes/mission-3/response-paths/fishery/f2/tests/test_f2_revision.py::test_n9_a_dispute_is_settled_by_the_adjudicator_alone_and_recorded PASSED [ 81%]
notes/mission-3/response-paths/fishery/f2/tests/test_f2_revision.py::test_n8_a_version_name_reused_is_told_apart_by_its_start_index PASSED [ 90%]
notes/mission-3/response-paths/fishery/f2/tests/test_f2_revision.py::test_c_b5_16_an_enactment_whose_receipt_never_comes_stays_queued_and_unknown PASSED [100%]
======================== 11 passed in 118.70s (0:01:58) ========================
```

**N11, learn** (`f2/revision.py`, WP37-C; trace `work-packages/WP37-C-trace.md`). A proposal may name, as `answers`, the report case it answers. The deployment's record then holds the register of reports, the cases a reporting run's ledger shows raised (`raised`, over WP36-E3's `reporting.proved`, imported), and a MUST guard on `propose`, `answers_raised`, admits the proposal only if it names one of them as text; with no register, or one of no form, it cannot be determined, and a proposal naming none is F2c's. The proposal's entry carries the case (the event kind's and log rule's `derive`, so F2c's entries are unchanged), and `answered` reads back from the record of revisions the report case each enacted version answers. Through the cached CometBFT v0.38.17, one validator on 127.0.0.1, each node started and stopped by its own PID: E3's report sequence raises `r1`; the designer proposes version 2, bounded at 12, answering `r1`; governance adopts it and the custodian enacts it at index 9; the proposal's entry names `r1`, the holder's anchor meets the chain, and the replay agrees; a second proposal answering `r1`, version 3, refused by governance, is not among the versions `answered` gives. A proposal answering `r9`, which was not raised, `["r1"]` or `1` is refused as not admissible, naming `answers_raised`, not a crash. On F2c's build the proposal answering `r1` was a malformed draft, since `propose` declared no `answers`.

```sh
uv run --frozen --with grpcio-tools==1.86.1 --with grpcio==1.86.1 --with protobuf==7.37.1 \
    --with websockets==17.4 pytest notes/mission-3/response-paths/fishery/f2/tests/test_f2_revision.py -v -k n11
```

The tests, the run of Sat 02 Jan 2027, 00:46:37 to 00:47:09 (round A), the local header lines left out (the first two each start and stop a node by its own PID, the first also running E3's report sequence; the third runs in process):

```text
============================= test session starts ==============================
collecting ... collected 15 items / 12 deselected / 3 selected

notes/mission-3/response-paths/fishery/f2/tests/test_f2_revision.py::test_n11_a_proposal_names_the_report_case_it_answers_and_its_entry_records_it PASSED [ 33%]
notes/mission-3/response-paths/fishery/f2/tests/test_f2_revision.py::test_n11_a_proposal_naming_no_raised_report_case_or_one_of_no_form_is_refused PASSED [ 66%]
notes/mission-3/response-paths/fishery/f2/tests/test_f2_revision.py::test_n11_the_register_of_reports_read_whole_or_cannot_be_determined PASSED [100%]

====================== 3 passed, 12 deselected in 30.93s =======================
```

**F2's rows shown:**

| Need | Status | Named test |
|---|---|---|
| **N7**, adapt inside the game (F2) | **shown**, above | `test_f2_quota.py`, five tests |
| **N8**, the drain guard (F2b) | **shown**, above | `test_f2_drain.py`, seven tests |
| **N8**, the release and its replay (F2c) | **shown**: a wrong bound released at index 9, the return at 14; each entry names its version and its start index, so a reused name is told apart (F2d); the replay exact across both boundaries | `test_n8_the_wrong_bound_the_return_and_each_entry_naming_its_version`; `test_n8_the_replay_is_exact_across_both_version_boundaries`; `test_n8_a_version_name_reused_is_told_apart_by_its_start_index` |
| **N9**, govern the designer and custodian (F2c, F2d) | **shown**: propose, adopt and refuse, each role at its stage; the record of revisions one chain at the holder, giving the plan; another declaration found by the holder's replay; a malformed revision refused, not a crash; a dispute settled by the adjudicator alone; an enactment whose receipt never comes, queued and unknown | `test_n9_the_designer_proposes_governance_adopts_or_refuses_the_custodian_enacts`; `test_n9_the_record_of_revisions_is_one_chain_at_the_holder_and_gives_the_plan`; `test_n9_a_custodian_running_another_declaration_is_found_by_the_holders_replay`; `test_n9_a_malformed_revision_is_refused_not_a_crash`; `test_n9_a_dispute_is_settled_by_the_adjudicator_alone_and_recorded`; `test_c_b5_16_an_enactment_whose_receipt_never_comes_stays_queued_and_unknown` |
| **N10**, the custodian's part (F2c) | **shown**: *reduced* then *draining*, each refusal naming the posture; the dropped last entry shown against the holder's anchor, not without one | `test_n10_reduced_then_draining_each_refusal_naming_the_posture`; `test_n10_a_dropped_last_entry_shows_against_the_holders_anchor_not_without_it` |
| **N11**, learn (WP37-C) | **shown**: `r1`, raised by WP36-E3's report move, is named by a proposal in the second game as the case it answers; governance adopts it and the custodian enacts it; the proposal's entry names `r1`, read back from the record of revisions for the enacted version; a case not raised, or one of no form, refused as not admissible, naming `answers_raised`; a register of no form, or none, cannot be determined | `test_n11_a_proposal_names_the_report_case_it_answers_and_its_entry_records_it`; `test_n11_a_proposal_naming_no_raised_report_case_or_one_of_no_form_is_refused`; `test_n11_the_register_of_reports_read_whole_or_cannot_be_determined` |

Status after WP37-C: all six of F2's rows are shown.
