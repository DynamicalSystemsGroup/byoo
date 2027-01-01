# Matrix fragment: WP35-C8b

- **Unit:** C8b: C8's two findings closed, the stray receipt's log entry (C-B5.34) and option (a), the actuation carrying the values the engine computed (C-B1.15), approved by the ACE on the condition that no clause's text changes; and the fresh review's two test fixes to C8. The driver is C8's `c8.py`, grown by subclassing; the tests are `tests/test_c8b.py` (5 passed) beside `tests/test_c8.py` (11 passed).
- **Sequences run:** C8's six, unchanged.
- **Command:** as `matrix-c8.md`'s.
- **Runs:** Fri 01 Jan 2027, 12:01:56 to 12:03:42, on CometBFT v0.38.17 with one validator on 127.0.0.1, each node started and stopped by its own PID (`compare.started`).

**Option (a), and no clause's meaning moved.** At FinalizeBlock each actuation the worker acts on gains the values the engine computed at its index: the game's declared write values over the readings the attachment gave that request, at the request's n. The worker writes them under the tokens, as the conditional write's value (`bindings.md`, Interface), beside C-B1.15's fields, whose text stands. A write naming a variable the engine gives no value for (the dock gate's `confirmed`) is still supplied by the system of record, as the base's emulated actuator supplies it.

**The stray receipt.** At its index, a receipt naming no queued move is run through the game's ledger rule as the base runs it (an unmatched receipt's report, `spec/`'s `unmatched` and `reported`), with M7c's n, the last resolution's; the entry is handed to the pipeline there. The line shows the entries of its call: the receipts sent with it, and its request's.

**The fresh review's two crashes, fixed.** D1: a stray receipt keyed NaN or Infinity passed CheckTx and then raised in `canonical`, in PrepareProposal's copy and in FinalizeBlock; it is now recorded as its `unmatched_receipt` event alone, with no entry. D2: a harvest whose stamp record had no answer (a token of none) raised KeyError in `_valued` and halted the node; the write values are now carried as none, the worker sends no receipt (C-B1.14) and its reachability is spent, so the move stays queued with its status unknown (C-B5.16). D2's answer is the PM's default, kept by the ACE: `spec/`'s emulated base raises KeyError on the same input, so there is no base line to match. No bound then makes that move stale on the rig: only a receipt settles a queued move (`spec/`'s `settle`, through `_settle`), C-B5.16 sets no timeout for one, and the carrier's expiry (`carrier._past`, C7d to C7h) passes over only request and refusal transactions before inclusion.

## The summary lines that moved

- `dock_gate.calls`: from "10 calls, 3 differ (7 the known spec/ gap, F-4)" to "10 calls, 1 differ (9 the known spec/ gap, F-4)": lines 6 and 7 gain `logged` and are now the contract base's. Line 9 stays (F-3).
- `stock_gauging.readings`: from "14 calls, 10 differ" to "14 calls, 6 differ": lines 6, 7, 10 and 11 are the base's (77.59, 59.25, 85.52, 63.76). The six left are the record and harvest lines (F-3).
- `review_desk.desk`, `route_choice.rules` and both `stock_gauging.unrecorded` runs: every line as in C8, but for the app hashes, which differ from run to run (the nonces).

Every run still gives 0 lines differing in decision, refusals, move and n, and results, ledger and app hash "same, same, same" on replay.

| Clause | What the calls show | Reached by | Status |
|---|---|---|---|
| C-B5.34 (the unmatched receipt) | a receipt naming no queued move changes nothing and is recorded: its event on its own result, and the game's dock log entry, so the lines read `in/- logged` as the base's; the replay the same | `dock_gate.calls` 6, 7 | passes |
| C-B1.15 | the actuation carries its fields, and the write its values as the engine computed them: the harvest carried to its own time, the check after it 77.59 as the base's, and each later check and survey the base's; the replay the same | `stock_gauging.readings` 5 to 7, 9 to 11 | passes |
| C-B1.4 | the hold alone: a record the attachment carries but `changed` does not name is read from the state of play (`kept`), not from the attachment; with the hold taken out (M7f's behaviour) the test fails | `test_a_record_not_moved_is_read_from_the_state_of_play_not_the_attachment` | passes |
| C-B5.16, C-P4.6 | the replay's system of record is `Unread`, whose read fails the run: all six replays pass, and with FinalizeBlock made to read the sensor, the replay halts on "the replay read the sensor for ('a', 'route')"; that mutation also fails without `Unread`, on `same`, and the one that shows `Unread` is needed, a replay that reads the sensor and discards the value, was not run | all six runs (replay); `route_choice.rules` with the read put back | passes |
| C-B5.34 (no canonical key), C-B1.14, C-B5.16 | D1: a stray receipt keyed NaN is recorded as its event alone, not a crash; D2: write values that cannot be determined are carried as none, the worker sends no receipt and the move stays queued, with no base line (`spec/` raises) and no bound on the rig that makes it stale | `test_a_stray_receipt_with_no_canonical_key_is_recorded_not_a_crash`, `test_write_values_that_cannot_be_determined_are_carried_as_none_not_a_crash` | passes |

**Counts:** 5 passes, 0 differs, 0 cannot run. With C8's rows: 9 passes, 2 differs (F-4 and F-3), 0 cannot run.

## The runs pasted whole

### `dock_gate.calls`

```text
$ TZ=America/New_York date: Fri Jan  1 12:01:56 EST 2027
sequence dock_gate.calls, game dock gate, option (g)
call                        | base (spec/)                             | reply   | settled through the worker
                            | decision  refused by   move      n gauges | move    | decision  refused by   move      n gauges |
tok-none enter              | refused   credential   -         0    -/- | -       | refused   credential   -         - record 1 (no case) | DIFFERS block entry known spec/ gap (F-4)
enter m1 unreachable        | admitted  -            queued    1   -?/- | queued  | admitted  -            queued    0   -?/- | DIFFERS block 3 known spec/ gap (F-4)
enter m1                    | admitted  -            queued    2   -?/- | queued  | admitted  -            queued    1   -?/- | DIFFERS block 4 known spec/ gap (F-4)
b2 enter m1 +done(m1)       | refused   berth_free   -         3   in/- | -       | refused   berth_free   -         2   in/- | DIFFERS block 6 known spec/ gap (F-4)
enter m1                    | admitted  -            applied   4   in/- | applied | admitted  -            applied   3   in/- | DIFFERS block 7 known spec/ gap (F-4)
b2 leave +done(m9)          | refused   leave/confirmed_by_records -         5 in/- logged | -       | refused   leave/confirmed_by_records -         4 in/- logged | DIFFERS block 9 known spec/ gap (F-4)
leave +done(m1)             | refused   confirmed_by_records -         6 in/- logged | -       | refused   confirmed_by_records -         5 in/- logged | DIFFERS block 11 known spec/ gap (F-4)
leave outside=1             | refused   confirmed_by_records -         7   in/- | -       | refused   confirmed_by_records -         6   in/- | DIFFERS block 12 known spec/ gap (F-4)
leave                       | admitted  -            applied   8  out/- | queued  | admitted  -            applied   7  in?/- | DIFFERS block 13, receipt 14
enter                       | refused   enter/confirmed -         9  out/- | -       | refused   enter/confirmed -         8  out/- | DIFFERS block 15 known spec/ gap (F-4)

10 calls, 1 differ (9 the known spec/ gap, F-4); in decision, refusals, move and n: 0 differ
a fresh application given the node's stored blocks:
  first run app hash 316963e2ddc9762e, 10 results, 0 ledger entries, the last -
  replay    app hash 316963e2ddc9762e, 10 results, 0 ledger entries, the last -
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
$ TZ=America/New_York date: Fri Jan  1 12:02:13 EST 2027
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
  first run app hash 4869606562f074d1, 21 results, 0 ledger entries, the last -
  replay    app hash 4869606562f074d1, 21 results, 0 ledger entries, the last -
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
$ TZ=America/New_York date: Fri Jan  1 12:02:51 EST 2027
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
  first run app hash 647ebb7ae66db4fb, 6 results, 0 ledger entries, the last -
  replay    app hash 647ebb7ae66db4fb, 6 results, 0 ledger entries, the last -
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
$ TZ=America/New_York date: Fri Jan  1 12:03:04 EST 2027
sequence stock_gauging.readings, game stock gauging, option (g)
call                        | base (spec/)                             | reply   | settled through the worker
                            | decision  refused by   move      n gauges | move    | decision  refused by   move      n gauges |
open_season                 | admitted  -            applied   0      - | queued  | admitted  -            applied   0      - | same    block 2, receipt 3
survey                      | refused   sighted      -         1      - | -       | refused   sighted      -         1      - | same    block 4
survey                      | admitted  -            applied   2  48.02 | applied | admitted  -            applied   2  48.02 | same    block 5
record 48.0162 7.23505 2    | admitted  -            applied   3  48.02 | queued  | admitted  -            applied   3      - | DIFFERS block 6, receipt 7
harvest 6                   | admitted  -            applied   4  66.45 | queued  | admitted  -            applied   4      - | DIFFERS block 8, receipt 9
check                       | admitted  -            applied   5  77.59 | applied | admitted  -            applied   5  77.59 | same    block 10
survey                      | admitted  -            applied   6  59.25 | applied | admitted  -            applied   6  59.25 | same    block 11
record 59.2453 4.93788 6    | admitted  -            applied   7  59.25 | queued  | admitted  -            applied   7      - | DIFFERS block 12, receipt 13
harvest 5                   | admitted  -            applied   8  76.55 | queued  | admitted  -            applied   8      - | DIFFERS block 14, receipt 15
check                       | admitted  -            applied   9  85.52 | applied | admitted  -            applied   9  85.52 | same    block 16
survey                      | admitted  -            applied  10  63.76 | applied | admitted  -            applied  10  63.76 | same    block 17
record 63.7579 4.14402 10   | admitted  -            applied  11  63.76 | queued  | admitted  -            applied  11      - | DIFFERS block 18, receipt 19
record 120 1 12             | admitted  -            applied  12 120.00 | queued  | admitted  -            applied  12      - | DIFFERS block 20, receipt 21
check                       | admitted with a warning -            applied  13 108.00 | applied | admitted with a warning -            applied  13 108.00 | same    block 22

14 calls, 6 differ; in decision, refusals, move and n: 0 differ
a fresh application given the node's stored blocks:
  first run app hash bdf2b8a02b037f2c, 14 results, 0 ledger entries, the last -
  replay    app hash bdf2b8a02b037f2c, 14 results, 0 ledger entries, the last -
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
$ TZ=America/New_York date: Fri Jan  1 12:03:29 EST 2027
sequence stock_gauging.unrecorded, game stock gauging, option (g), silent gauge
call                        | base (spec/)                             | reply   | settled through the worker
                            | decision  refused by   move      n gauges | move    | decision  refused by   move      n gauges |
open_season                 | admitted  -            applied   0      - | queued  | admitted  -            applied   0      - | same    block 2, receipt 3
survey                      | refused   sighted      -         1      - | -       | refused   sighted      -         1      - | same    block 4
survey                      | refused   sighted      -         2      - | -       | refused   sighted      -         2      - | same    block 5

3 calls, 0 differ; in decision, refusals, move and n: 0 differ
a fresh application given the node's stored blocks:
  first run app hash fe94c7641b967d8b, 3 results, 0 ledger entries, the last -
  replay    app hash fe94c7641b967d8b, 3 results, 0 ledger entries, the last -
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
$ TZ=America/New_York date: Fri Jan  1 12:03:36 EST 2027
sequence stock_gauging.unrecorded, game stock gauging, option (g), again gauge
call                        | base (spec/)                             | reply   | settled through the worker
                            | decision  refused by   move      n gauges | move    | decision  refused by   move      n gauges |
open_season                 | admitted  -            applied   0      - | queued  | admitted  -            applied   0      - | same    block 2, receipt 3
survey                      | admitted  -            applied   1  45.66 | applied | admitted  -            applied   1  45.66 | same    block 4
survey                      | admitted  -            applied   2  42.39 | applied | admitted  -            applied   2  42.39 | same    block 5

3 calls, 0 differ; in decision, refusals, move and n: 0 differ
a fresh application given the node's stored blocks:
  first run app hash 5c648435633cc7b6, 3 results, 0 ledger entries, the last -
  replay    app hash 5c648435633cc7b6, 3 results, 0 ledger entries, the last -
  results, ledger, app hash: same, same, same
  sensor reads: first run 8 (in PrepareProposal's copies), replay 0
  replay's reads served from attachments 12, missed 0
  readings made for their request's index: 3 of 3
  cursor: 4 records; the replay's the same: True
  records read since the cursor 5, held from the state of play 3; the replay's the same: True
  tokens of none: first run 0, replay 0; reads given no answer 4
exit status 0
```
