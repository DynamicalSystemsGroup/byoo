# Matrix fragment: WP35-C8

- **Unit:** C8: the actuator worker across dock gate, review desk, route choice and stock gauging (C6's rows "not yet run, at the gate"), each replayed from the blocks on (g), WP35-M7f's pick; FinalizeBlock reading the cursor's `changed` (C-B1.4); and the "cannot say" path (C-B1.10, C-B1.3). The driver is `c8.py`, the tests `tests/test_c8.py` (11 passed).
- **Sequences run:** `dock_gate.calls`, `review_desk.desk`, `route_choice.rules`, `stock_gauging.readings` (C2's and C3a's), and `stock_gauging.unrecorded` with the gauge giving the proposer no answer (`silent`) and giving none to each first try (`again`).
- **Command:** `uv run --frozen --with grpcio-tools==1.86.1 --with grpcio==1.86.1 --with protobuf==7.37.1 --with websockets==17.4 python notes/mission-3/research/reuse/roundtrip/coverage/c8.py <game>.<sequence> [silent|again gauge]`
- **Runs:** Fri 01 Jan 2027, 11:05:57 to 11:07:43, on CometBFT v0.38.17 with one validator on 127.0.0.1, each node started and stopped by its own PID (`compare.started`).

Each line gives the base, the reply's move, and the line settled through the worker (`compare_worker.py`'s form); a line refused at entry is judged against the contract base (F-4). The summary line counts the lines that differ, then those that differ in decision, refusals, move or n. As M7f's, the attachment's records and `changed` are unchecked values with one validator, the bound of WP35's R-10, as M5's clock item is. The ledger count is `run.ledger`'s, which only gating's run keeps; these games' entries go to their own pipelines.

| Clause | What the calls show | Reached by | Status |
|---|---|---|---|
| C-B5.25 | through the worker every write replies queued and settles at its receipt; every settled line's decision, refusals, move and n are the base's, or the contract base's after a call refused at entry | all four games, every line | passes |
| C-B5.16, C-P4.6 | a fresh application given the stored blocks rebuilds the results and app hash on each game, reading no sensor; every replay read was served from an attachment, none missed (F-13's replay, now on four more games); since C8b the replay's system of record is `Unread`, so a replay that reads a sensor fails the run | all six runs (replay) | passes |
| C-B5.34 (the reading) | each reading was made for its request's index: 9 of 9, 20 of 20, 6 of 6, 14 of 14, 3 of 3 (`silent`) and 3 of 3 (`again`) | all six runs | passes |
| C-B1.4 | FinalizeBlock reads from the attachment only the records whose token moved since the committed cursor, and holds the rest from the state of play: the first survey reads all four records, the second (after a grow) the gauge alone, holding the tally's three; 24 read and 16 held in all, the replay the same; the hold alone is shown by C8b's `test_a_record_not_moved_is_read_from_the_state_of_play_not_the_attachment`, which fails without it | `stock_gauging.readings` 2, 3 | passes |
| C-B1.4 (re-read) | a read given no answer is made again within the round: four first tries unanswered, each answered on the next, the lines the base's | `stock_gauging.unrecorded`, `again` | passes |
| C-B1.10, C-B1.3 | a gauge that gives no answer by the bound (three tries) is attached with a token of none and read as no record: each survey refused *cannot be determined* on `sighted`, as the base with no gauge record; the replay the same, the tokens rebuilt (2 and 2) | `stock_gauging.unrecorded`, `silent` 2, 3 | passes |
| C-B5.29 | calls refused at entry take no index, and the indexed calls after them differ from `spec/` in n alone | `dock_gate.calls` 1 to 5, 8, 10; `review_desk.desk` 21 | differs: F-4 |
| C-B5.16 (the reading at the reply) | a line's reading is the reply's, taken before its write settles: `leave` shows `in?/-` for the base's `out/-`, the review desk's stage before `decide`, `request_revision` and `submit` moved it, and stock gauging's `record` and `harvest` no written level; a later line on the case reads the settled state (`dock_gate.calls` 10, `review_desk.desk` 17) | `dock_gate.calls` 9; `review_desk.desk` 14, 16, 19; `stock_gauging.readings` 4, 5, 8, 9, 12, 13 | differs: F-3 (W-1, yielded) |
| C-B5.34 (the unmatched receipt) | a receipt naming no queued move is recorded as an `unmatched_receipt` event on its own result, but the game's log rule writes no entry: the base's `logged` is missing | `dock_gate.calls` 6, 7 | differs: new finding; passes since C8b (`matrix-c8b.md`) |
| C-B1.15 | the worker computes the declared write values itself, at time 0: stock gauging's harvest, whose update carries the level to the move's time, is written unstamped, and the checks and surveys after it read another level (54.20 for 77.59, and on) | `stock_gauging.readings` 6, 7, 10, 11 | differs: new finding; passes since C8b, option (a) (`matrix-c8b.md`) |

**Counts:** 6 passes, 4 differs (one F-4, one F-3, two new), 0 cannot run.

## Findings

**The unmatched receipt writes no log entry through the worker (C-B5.34; C-B3.2).** *The node gave:* the receipts `+done(m9)` (no such move) and `+done(m1)` (already applied) settle nothing and raise an `unmatched_receipt` event on their own results; the next lines' readings have no `logged`. *The base gave:* each carried in the next request's resolution and written to the dock log by the game's rule on unmatched receipts (`logged`). F-14's sibling: M7c's entries run the ledger rule for a settled move, not for a stray receipt. Smallest change: C6's settle runs the game's ledger rule on the unmatched receipt's report and hands the entry to the pipeline, as M7c's do for the settled move.

**The worker computes the write's values at time 0 (C-B1.15; C-B5.25).** *The node gave:* `harvest 6` settled applied, with the level written as the haul taken from the recorded level, stamp 0, so the check after it forecasts 54.20. *The base gave:* the harvest carried to its own time (n 4) first, then the haul taken, and the check 77.59. WP33's worker acts with `spec/`'s actuator on an empty state of play (`HeldState` with n 0), and the actuation carries what was asked (the action and its parameters), not the values. A new gap, traded in the design record's form:

- (a) the actuation carries the declared values the engine computed at the sending index (`writes` over the state of play at n), and the system of record writes them under the tokens, which guard the state they were computed from;
- (b) the actuation carries the move's time as well, and the worker computes the values from the system of record's state, as today;
- (c) the worker takes only games whose writes depend on their parameters alone.

(a) is recommended: the values are the base's by construction, the system of record needs no game's update law, and the values ride in the conditional write's value (bindings.md, Interface), beside C-B1.15's fields, so no clause's text changes. (b) keeps the law on the worker's side and its state read at another time; (c) gives up stock gauging. Reported to the PM for a unit.

## The runs pasted whole

### `dock_gate.calls`

```text
$ TZ=America/New_York date: Fri Jan  1 11:05:57 EST 2027
sequence dock_gate.calls, game dock gate, option (g)
call                        | base (spec/)                             | reply   | settled through the worker
                            | decision  refused by   move      n gauges | move    | decision  refused by   move      n gauges |
tok-none enter              | refused   credential   -         0    -/- | -       | refused   credential   -         - record 1 (no case) | DIFFERS block entry known spec/ gap (F-4)
enter m1 unreachable        | admitted  -            queued    1   -?/- | queued  | admitted  -            queued    0   -?/- | DIFFERS block 3 known spec/ gap (F-4)
enter m1                    | admitted  -            queued    2   -?/- | queued  | admitted  -            queued    1   -?/- | DIFFERS block 4 known spec/ gap (F-4)
b2 enter m1 +done(m1)       | refused   berth_free   -         3   in/- | -       | refused   berth_free   -         2   in/- | DIFFERS block 6 known spec/ gap (F-4)
enter m1                    | admitted  -            applied   4   in/- | applied | admitted  -            applied   3   in/- | DIFFERS block 7 known spec/ gap (F-4)
b2 leave +done(m9)          | refused   leave/confirmed_by_records -         5 in/- logged | -       | refused   leave/confirmed_by_records -         4   in/- | DIFFERS block 9
leave +done(m1)             | refused   confirmed_by_records -         6 in/- logged | -       | refused   confirmed_by_records -         5   in/- | DIFFERS block 11
leave outside=1             | refused   confirmed_by_records -         7   in/- | -       | refused   confirmed_by_records -         6   in/- | DIFFERS block 12 known spec/ gap (F-4)
leave                       | admitted  -            applied   8  out/- | queued  | admitted  -            applied   7  in?/- | DIFFERS block 13, receipt 14
enter                       | refused   enter/confirmed -         9  out/- | -       | refused   enter/confirmed -         8  out/- | DIFFERS block 15 known spec/ gap (F-4)

10 calls, 3 differ (7 the known spec/ gap, F-4); in decision, refusals, move and n: 0 differ
a fresh application given the node's stored blocks:
  first run app hash 702ba97488840d6f, 10 results, 0 ledger entries, the last -
  replay    app hash 702ba97488840d6f, 10 results, 0 ledger entries, the last -
  results, ledger, app hash: same, same, same
  sensor reads: first run 4 (in PrepareProposal's copies), replay 0
  replay's reads served from attachments 5, missed 0
  readings made for their request's index: 9 of 9
  cursor: 2 records; the replay's the same: True
  records read since the cursor 3, held from the state of play 1; the replay's the same: True
  tokens of none: first run 0, replay 0; reads given no answer 0
exit status 1
```

### `review_desk.desk`

```text
$ TZ=America/New_York date: Fri Jan  1 11:06:14 EST 2027
sequence review_desk.desk, game review desk, option (g)
call                        | base (spec/)                             | reply   | settled through the worker
                            | decision  refused by   move      n gauges | move    | decision  refused by   move      n gauges |
None a_y                    | refused   reports outstanding -         0      - | -       | refused   reports outstanding -         0      - | same    block 2
m2 decide                   | refused   reports_settled -         1 review; the reports have not been read | -       | refused   reports_settled -         1 review; the reports have not been read | same    block 3
m2 advise                   | admitted with a warning -            applied   2 review; the reports have not been read; warned cannot be determined | queued  | admitted with a warning -            applied   2 review; the reports have not been read; warned cannot be determined | same    block 4, receipt 5
tok-rae m2 report ('accept' | admitted  -            applied   3 review | queued  | admitted  -            applied   3 review | same    block 6, receipt 7
None a_y                    | admitted  -            applied   4    y=3 | queued  | admitted  -            applied   4    y=3 | same    block 8, receipt 9
decide                      | refused   reports_settled -         5 review; a report is outstanding | -       | refused   reports_settled -         5 review; a report is outstanding | same    block 10
advise                      | admitted with a warning -            applied   6 review; a report is outstanding; warned cannot be determined | queued  | admitted with a warning -            applied   6 review; a report is outstanding; warned cannot be determined | same    block 11, receipt 12
tok-rae report ('accept', ' | admitted  -            applied   7 review | queued  | admitted  -            applied   7 review | same    block 13, receipt 14
decide                      | refused   reports_settled -         8 review | -       | refused   reports_settled -         8 review | same    block 15
advise                      | admitted with a warning -            applied   9 review; warned not met | queued  | admitted with a warning -            applied   9 review; warned not met | same    block 16, receipt 17
tok-rae report ('accept', ' | admitted  -            applied  10 review | queued  | admitted  -            applied  10 review | same    block 18, receipt 19
advise                      | admitted  -            applied  11 review | queued  | admitted  -            applied  11 review | same    block 20, receipt 21
None a_y                    | admitted  -            applied  12    y=2 | queued  | admitted  -            applied  12    y=2 | same    block 22, receipt 23
m2 decide                   | admitted  -            applied  13 decided | queued  | admitted  -            applied  13 review | DIFFERS block 24, receipt 25
tok-ann decide              | refused   decide       -        14 review | -       | refused   decide       -        14 review | same    block 26
request_revision            | admitted  -            applied  15 revision | queued  | admitted  -            applied  15 review | DIFFERS block 27, receipt 28
tok-rae report ('accept', ' | refused   report       -        16 revision | -       | refused   report       -        16 revision | same    block 29
decide                      | refused   decide/decide -        17 revision | -       | refused   decide/decide -        17 revision | same    block 30
tok-ann m3 submit n         | admitted  -            applied  18 review | queued  | admitted  -            applied  18      - | DIFFERS block 31, receipt 32
tok-ann m4 submit o         | refused   submit       -        19      - | -       | refused   submit       -        19      - | same    block 33
tok-zed decide              | refused   x            -        20 revision | -       | refused   x            -         - record 1 (no case) | DIFFERS block entry known spec/ gap (F-4)

21 calls, 3 differ (1 the known spec/ gap, F-4); in decision, refusals, move and n: 0 differ
a fresh application given the node's stored blocks:
  first run app hash 80f664d0b3424250, 21 results, 0 ledger entries, the last -
  replay    app hash 80f664d0b3424250, 21 results, 0 ledger entries, the last -
  results, ledger, app hash: same, same, same
  sensor reads: first run 19 (in PrepareProposal's copies), replay 0
  replay's reads served from attachments 30, missed 0
  readings made for their request's index: 20 of 20
  cursor: 3 records; the replay's the same: True
  records read since the cursor 5, held from the state of play 11; the replay's the same: True
  tokens of none: first run 3, replay 3; reads given no answer 0
exit status 1
```

### `route_choice.rules`

```text
$ TZ=America/New_York date: Fri Jan  1 11:06:52 EST 2027
sequence route_choice.rules, game route choice, option (g)
call                        | base (spec/)                             | reply   | settled through the worker
                            | decision  refused by   move      n gauges | move    | decision  refused by   move      n gauges |
move_a r2                   | admitted  -            applied   0  -2.00 | queued  | admitted  -            applied   0  -2.00 | same    block 2, receipt 3
b move_b r2                 | admitted  -            applied   1   0.00 | queued  | admitted  -            applied   1   0.00 | same    block 4, receipt 5
c move_c r2                 | refused   move_c       -         2   2.00 | -       | refused   move_c       -         2   2.00 | same    block 6
b move_a r1                 | admitted  -            applied   3  -1.00 | queued  | admitted  -            applied   3  -1.00 | same    block 7, receipt 8
c move_c r2                 | admitted  -            applied   4   0.00 | queued  | admitted  -            applied   4   0.00 | same    block 9, receipt 10
d move_a r1                 | refused   move_a       -         5      - | -       | refused   move_a       -         5      - | same    block 11

6 calls, 0 differ; in decision, refusals, move and n: 0 differ
a fresh application given the node's stored blocks:
  first run app hash 8d29c7cdf24e05b9, 6 results, 0 ledger entries, the last -
  replay    app hash 8d29c7cdf24e05b9, 6 results, 0 ledger entries, the last -
  results, ledger, app hash: same, same, same
  sensor reads: first run 15 (in PrepareProposal's copies), replay 0
  replay's reads served from attachments 27, missed 0
  readings made for their request's index: 6 of 6
  cursor: 3 records; the replay's the same: True
  records read since the cursor 6, held from the state of play 9; the replay's the same: True
  tokens of none: first run 0, replay 0; reads given no answer 0
exit status 0
```

### `stock_gauging.readings`

```text
$ TZ=America/New_York date: Fri Jan  1 11:07:05 EST 2027
sequence stock_gauging.readings, game stock gauging, option (g)
call                        | base (spec/)                             | reply   | settled through the worker
                            | decision  refused by   move      n gauges | move    | decision  refused by   move      n gauges |
open_season                 | admitted  -            applied   0      - | queued  | admitted  -            applied   0      - | same    block 2, receipt 3
survey                      | refused   sighted      -         1      - | -       | refused   sighted      -         1      - | same    block 4
survey                      | admitted  -            applied   2  48.02 | applied | admitted  -            applied   2  48.02 | same    block 5
record 48.0162 7.23505 2    | admitted  -            applied   3  48.02 | queued  | admitted  -            applied   3      - | DIFFERS block 6, receipt 7
harvest 6                   | admitted  -            applied   4  66.45 | queued  | admitted  -            applied   4      - | DIFFERS block 8, receipt 9
check                       | admitted  -            applied   5  77.59 | applied | admitted  -            applied   5  54.20 | DIFFERS block 10
survey                      | admitted  -            applied   6  59.25 | applied | admitted  -            applied   6  70.28 | DIFFERS block 11
record 59.2453 4.93788 6    | admitted  -            applied   7  59.25 | queued  | admitted  -            applied   7      - | DIFFERS block 12, receipt 13
harvest 5                   | admitted  -            applied   8  76.55 | queued  | admitted  -            applied   8      - | DIFFERS block 14, receipt 15
check                       | admitted  -            applied   9  85.52 | applied | admitted  -            applied   9  66.66 | DIFFERS block 16
survey                      | admitted  -            applied  10  63.76 | applied | admitted  -            applied  10  74.14 | DIFFERS block 17
record 63.7579 4.14402 10   | admitted  -            applied  11  63.76 | queued  | admitted  -            applied  11      - | DIFFERS block 18, receipt 19
record 120 1 12             | admitted  -            applied  12 120.00 | queued  | admitted  -            applied  12      - | DIFFERS block 20, receipt 21
check                       | admitted with a warning -            applied  13 108.00 | applied | admitted with a warning -            applied  13 108.00 | same    block 22

14 calls, 10 differ; in decision, refusals, move and n: 0 differ
a fresh application given the node's stored blocks:
  first run app hash 66644e8e6645ac01, 14 results, 0 ledger entries, the last -
  replay    app hash 66644e8e6645ac01, 14 results, 0 ledger entries, the last -
  results, ledger, app hash: same, same, same
  sensor reads: first run 40 (in PrepareProposal's copies), replay 0
  replay's reads served from attachments 58, missed 0
  readings made for their request's index: 14 of 14
  cursor: 4 records; the replay's the same: True
  records read since the cursor 24, held from the state of play 16; the replay's the same: True
  tokens of none: first run 0, replay 0; reads given no answer 0
exit status 1
```

### `stock_gauging.unrecorded silent gauge`

```text
$ TZ=America/New_York date: Fri Jan  1 11:07:30 EST 2027
sequence stock_gauging.unrecorded, game stock gauging, option (g), silent gauge
call                        | base (spec/)                             | reply   | settled through the worker
                            | decision  refused by   move      n gauges | move    | decision  refused by   move      n gauges |
open_season                 | admitted  -            applied   0      - | queued  | admitted  -            applied   0      - | same    block 2, receipt 3
survey                      | refused   sighted      -         1      - | -       | refused   sighted      -         1      - | same    block 4
survey                      | refused   sighted      -         2      - | -       | refused   sighted      -         2      - | same    block 5

3 calls, 0 differ; in decision, refusals, move and n: 0 differ
a fresh application given the node's stored blocks:
  first run app hash 602334dfe816b5b0, 3 results, 0 ledger entries, the last -
  replay    app hash 602334dfe816b5b0, 3 results, 0 ledger entries, the last -
  results, ledger, app hash: same, same, same
  sensor reads: first run 8 (in PrepareProposal's copies), replay 0
  replay's reads served from attachments 8, missed 0
  readings made for their request's index: 3 of 3
  cursor: 3 records; the replay's the same: True
  records read since the cursor 3, held from the state of play 3; the replay's the same: True
  tokens of none: first run 2, replay 2; reads given no answer 6
exit status 0
```

### `stock_gauging.unrecorded again gauge`

```text
$ TZ=America/New_York date: Fri Jan  1 11:07:36 EST 2027
sequence stock_gauging.unrecorded, game stock gauging, option (g), again gauge
call                        | base (spec/)                             | reply   | settled through the worker
                            | decision  refused by   move      n gauges | move    | decision  refused by   move      n gauges |
open_season                 | admitted  -            applied   0      - | queued  | admitted  -            applied   0      - | same    block 2, receipt 3
survey                      | admitted  -            applied   1  45.66 | applied | admitted  -            applied   1  45.66 | same    block 4
survey                      | admitted  -            applied   2  42.39 | applied | admitted  -            applied   2  42.39 | same    block 5

3 calls, 0 differ; in decision, refusals, move and n: 0 differ
a fresh application given the node's stored blocks:
  first run app hash f02fbcbad5bef730, 3 results, 0 ledger entries, the last -
  replay    app hash f02fbcbad5bef730, 3 results, 0 ledger entries, the last -
  results, ledger, app hash: same, same, same
  sensor reads: first run 8 (in PrepareProposal's copies), replay 0
  replay's reads served from attachments 12, missed 0
  readings made for their request's index: 3 of 3
  cursor: 4 records; the replay's the same: True
  records read since the cursor 5, held from the state of play 3; the replay's the same: True
  tokens of none: first run 0, replay 0; reads given no answer 4
exit status 0
```
