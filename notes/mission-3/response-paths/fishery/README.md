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
