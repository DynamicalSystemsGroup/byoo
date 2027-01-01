# Response paths on the extended fishery

WP37's D-4: phase 3 proof of the picks, not the base (R-18, as `work-packages/MISSION-3-decisions.md`, Fri 01 Jan 2027, 02:21 reads it; the scope's R-6). Each pick is exercised on the closure's extended fishery (`notes/mission-3/closure/fishery/`, E1a's declaration and E1b's application) through the cached CometBFT v0.38.17, one validator on 127.0.0.1, each node started and stopped by its own PID. The fishery and the harness of WP33 and WP35 (`notes/mission-3/research/reuse/roundtrip/coverage/`) are imported, not copied or edited.

## F1: path B's picks

`path_b.py` and `tests/test_path_b.py` (trace `work-packages/WP37-F1-trace.md`). The sample organisation is B2's: the fisheries office (the warden, and the keeper of the register), the licence holders (skippers) and the science panel (the assessor).

What it builds, in `synthesis.md`'s drop-in form:

- **The register sensor** (N5): (b) a sensor hookup under C-B1, with procedure `office register`, over (c) the office's register, one record outside every case. Every case reads it as (a) the observed kind `regime`, and `harvest` holds the MUST guard `running` on it (C-K2.3, C-P2.5). The office writing its register is emulated as an outside change, carried on a survey's block, since a survey is a read and no move goes stale.
- **The declared band** (N2, rung 0): the SHOULD guard `above_band` on `harvest`, the stock after the haul at or above the floor where `depletion` starts to count, read on the posterior. It lies inside the metric's acceptable range, so it warns before the metric leaves it.

Both sides run `spec/`'s rules, one inform-only rule per action. E1b's rules refuse both picks by their own design, on WP36-E2's estimate (on `spec/`'s, G1 refuses the restocks and admits the band's hauls with their warning): `recovery` refuses a restock that leaves `depletion` unchanged (the pause's, with every stock above the floor), and `stock_guard` refuses every haul that raises it, so the band's hauls. F1b, on E1b's rules with E2, restocks a depleted case (stock below 19) and sets the band's edge above the floor (for example 25), so that a band lies between the warning and `stock_guard`'s refusal.

The run also prints each harvest row of the listing in full after it, with every reason (`queries.cell` now shows the verdict, then the warnings: WP37-H1).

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

**F2's other rows, not shown yet** (R-5: each names what it waits on; a later unit F2b runs them):

| Need | What it waits on | Buildable now, and why not run here |
|---|---|---|
| N8, adapt onto the game | E4, for the replay across both version boundaries, each event naming its version (C-B3.3); E3 if the posture needs more than the gauges' sensor path | The drain guard refusing each write with its reason reads the `regime` kind. By the PM's default of 10:04 (`WP37-decisions.md`) that kind has one build, the register sensor, and it is F1's N5, in flight beside this unit. A second build here would make two of one component, so F2b runs the drain guard on F1's sensor. The late receipt that settles an outstanding actuation is shown above, in N7's run |
| N9, govern the designer and custodian | E4, for the chain of revisions and the anchoring pipeline with the holder's replay | The second game's propose, adopt and refuse moves could run now, but the game is about the fishery's size (the synthesis, section 1) and its proof is E4's chain, so it is built once, whole, in F2b |
| N10, the custodian's part | F1's register sensor for the posture *reduced* then *draining*; E4 for a dropped last entry shown against the holder's anchor | Nothing of it without one of the two |
| N11, learn | E3 for T2's report case; E4 for the adopted revision's entry; N9's second game | Nothing of it without E3 and E4 |
