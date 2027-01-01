# Matrix fragment: WP35-C2

- **Unit:** C2, the dock gate and the review desk (`sequences/dock_gate.py`, `sequences/review_desk.py`), played by `actors.py`, which grows `drive.py` by subclassing so each call names its credential.
- **Sequences run:** `dock_gate.calls` (10 calls), `dock_gate.lost` (6), `dock_gate.status` (4, the gate with `berth_clear`), `review_desk.desk` (21).
- **Command:** `uv run --frozen --with grpcio-tools==1.86.1 --with grpcio==1.86.1 --with protobuf==7.37.1 python notes/mission-3/research/reuse/roundtrip/coverage/actors.py <sequence>`, once each.
- **Run:** Fri 01 Jan 2027, 04:30:35 to 04:31:38, on CometBFT v0.38.17 with one validator on 127.0.0.1.

Calls are named `<sequence> <line>`. The columns compared are C1's; the last shows the game's facts: for the gate each badge's stage after the call (`?` where its status is unknown) and `logged` where the dock log took an unmatched receipt; for the desk the case's stage with the guard's reason or warning, or the measure on an assessment.

| Clause | What the calls show | Reached by | Status |
|---|---|---|---|
| C-B5.2 | a credential not verified is refused with its own type and nothing further runs: no move, no check named | calls 1; desk 21 | passes |
| C-B4.1 | the authority verifies the guard, the author, the referee and the editor, and gives not verified for an unknown credential; cannot be determined is not reached (neither source's authority gives it) | every call | passes (two of three replies) |
| C-B5.29 | a request refused by identification takes no index | calls 1; desk 21 | cannot run: WP33's `CheckTx` checks intake's form alone, so both columns give the request an index (calls 1: seq 0, n 0); entry with identification is WP35-M7a's mitigation, and G-C2's row is C6's. The credential rides in the block (G-R2) |
| C-B5.8 | the role check reads the roles, the action and the stage: the referee reports at review (desk 4, 8, 11) and is refused by the role at revision (17); the editor's decide at revision is refused by the role and, apart, as not afforded (18) | desk 4 to 18 | passes |
| C-K1.4 | a grant names a stage, so the same actor and action are allowed at one stage and refused at another | desk 11, 17 | passes |
| C-K1.5 | the author, holding no grant for decide, is refused not permissible to the role and with no other type | desk 15 | passes |
| C-B5.9 | MUST guards refuse not admissible (`berth_free` calls 4, `confirmed_by_records` calls 6 to 8, `berth_clear` status 2 and 4, `reports_settled` false desk 9), and a write beyond the stage's scope too (calls 10 names `confirmed`); a guard that cannot be determined refuses a MUST as cannot be determined naming its reason (desk 2, 6) and warns on a SHOULD (desk 3, 7); a false SHOULD warns not met (desk 10); a true one warns nothing (desk 12) | as named | passes; reasons and warnings are compared |
| C-B5.11 | a refusal names every check that failed, in the fixed order (calls 6 and 10: not afforded and not admissible; desk 18: the role check, then the state check); a refused decision has no move | calls 6, 10; desk 18 | passes |
| C-B5.12 | an action not afforded at the case's stage: leave before entry (calls 6), enter at gone (calls 10), decide at revision (desk 18) | as named | passes |
| C-B5.7 | a request for a case not held passes entry and is refused at intake at its index, which it keeps (seq 19, n 19) | desk 20 | passes |
| C-P2.10 | a start action naming a case not yet held creates it | desk 20 | cannot run: `spec/` builds no start action (closure item 3, S2 F2 (c)); both columns refuse case not held. The submission is shown on m3, held with no position, as the source holds it (desk 19) |
| C-B5.25 | an admitted move applied or queued; a queued move applied by its receipt (calls 4) or made stale (lost 4, 5, where the status clears once no move is queued); a refused decision has no move | calls 1 to 10; lost; status | passes |
| C-B5.26 | a repeat of `m1` on b1 actuates nothing and replies the first move's state, queued (calls 3) then applied, though b1 is now inside (calls 5); `m1` on b2 is a new move, decided on its merits (calls 4); with no identity each call is a new move (lost 1, 2) | calls 3 to 5; lost 1, 2 | passes |
| C-B5.27 | a late receipt settles the queued move before the next move is checked: done applies b1 before b2's check (calls 4); mismatch and compensated make a move stale, deferred leaves it queued (lost 4, 5); a receipt for a settled move changes nothing (calls 7, lost 6) | as named | passes |
| C-B5.34 | a receipt naming no move (`m9`) changes nothing and is recorded | calls 6 | passes; the record is compared |
| C-K5.5 | the dock log takes exactly what its rule names: each unmatched receipt (calls 6, 7; lost 6) and nothing on the other calls | as named | passes |
| C-B5.16 | an actuation sent with no receipt leaves its case's status unknown; a guard reads it (`berth_clear`, status 2), and it clears at the receipt (status 3); a position changes only at an actuation | calls; lost; status | passes |
| C-B2.4 | a measure that gives none (m2's reports unread) is refused as malformed measure output (C-B5.10's type) | desk 1 | passes |
| C-B2.1 | the measure's value on each assessment: 3, then 2 reports outstanding | desk 5, 13 | passes |
| C-B5.33 | n counts each request and assessment; on the node each receipt takes a sequence index too | every call | passes for n |
| C-B5.3 | the listing for an actor's roles, with the plays that meet each row (C-P6.5, C-P6.6) | none | cannot run: the listing is a query (C-B5.37), and WP33's application answers no ABCI `Query` (its server gives the empty response); below |
| C-B3.8 | each case's entries carry their predecessor's hash: the sequences' pipelines link them, as `test_contract_review_desk.py` checks | none compared | cannot run (not reached): the columns compare no log entry, only that the dock log took an unmatched receipt |
| C-P6.2 | a play with an empty text is refused naming the playbook | none | cannot run: refused at assembly, which no call reaches |
| C-P6.4 | a fourth value for whether a play worked is refused | none | cannot run: refused at assembly, which no call reaches |
| C-P6.5 | a play naming an undeclared role or stage is refused | none | cannot run: refused at assembly, which no call reaches |
| C-P6.8 | a play naming an action, metric or condition is refused | none | cannot run: refused at assembly, which no call reaches |

## Findings

None: every line is the same. Two limits of the harness, not findings:

- **The listing does not reach the node** (C-B5.3, C-B5.37, C-P6.5, C-P6.6); reported to the PM, and (a) is picked.
  - (a) A `query` method on a `GameApp` subclass answers `spec/`'s listing from the state the last commit left, read through the node's `abci_query`, and is compared with the base's listing at the same point. About 40 lines. Exercises all four clauses, C-B5.37 on the engine's own query path (no index, the last fixed state).
  - (b) The listing computed beside the node from the committed state. About 30 lines. Exercises C-B5.3, C-P6.5 and C-P6.6; C-B5.37 only in part, since it bypasses the engine's path.
  - (c) Left cannot run. No cost; exercises none.

  | Criterion | Weight | (a) | (b) | (c) |
  |---|---|---|---|---|
  | Clause fit (the four clauses) | 0.4 | 5 | 3 | 1 |
  | The engine's path exercised | 0.3 | 5 | 1 | 1 |
  | Cost (5 is least) | 0.2 | 3 | 4 | 5 |
  | R-1, no shared state making equality trivial | 0.1 | 4 | 3 | 5 |
  | **Total** | | **4.5** | **2.6** | **2.2** |
- **A receipt for an unreachable write.** The harness gives a lost receipt as the system of record unreachable, so nothing is written, where the source's lost receipt follows a write that landed. A later done receipt applies the move (calls 4) while the confirmation stays unwritten, so b1's leave waits for an outside change (calls 8, 9). Both columns agree; the source's "write landed twice" (Q2) is not shown.

## The runs, pasted whole, each with its exit status

```text
sequence dock_gate.calls, game dock gate
call                                | base (spec/)                             | node (CometBFT v0.38.17)
                                    | decision  refused by   move      n gauges | decision  refused by   move      n gauges |
tok-none enter                      | refused   credential   -         0    -/- | refused   credential   -         0    -/- | same    block 2 seq 0
enter m1 unreachable                | admitted  -            queued    1   -?/- | admitted  -            queued    1   -?/- | same    block 4 seq 1
enter m1                            | admitted  -            queued    2   -?/- | admitted  -            queued    2   -?/- | same    block 5 seq 2
b2 enter m1 +done(m1)               | refused   berth_free   -         3   in/- | refused   berth_free   -         3   in/- | same    block 7 seq 4
enter m1                            | admitted  -            applied   4   in/- | admitted  -            applied   4   in/- | same    block 8 seq 5
b2 leave +done(m9)                  | refused   leave/confirmed_by_records -         5 in/- logged | refused   leave/confirmed_by_records -         5 in/- logged | same    block 10 seq 7
leave +done(m1)                     | refused   confirmed_by_records -         6 in/- logged | refused   confirmed_by_records -         6 in/- logged | same    block 12 seq 9
leave outside=1                     | refused   confirmed_by_records -         7   in/- | refused   confirmed_by_records -         7   in/- | same    block 14 seq 10
leave                               | admitted  -            applied   8  out/- | admitted  -            applied   8  out/- | same    block 15 seq 11
enter                               | refused   enter/confirmed -         9  out/- | refused   enter/confirmed -         9  out/- | same    block 16 seq 12

10 calls, 0 differ
exit status 0
sequence dock_gate.lost, game dock gate
call                                | base (spec/)                             | node (CometBFT v0.38.17)
                                    | decision  refused by   move      n gauges | decision  refused by   move      n gauges |
enter unreachable                   | admitted  -            queued    0   -?/- | admitted  -            queued    0   -?/- | same    block 3 seq 0
enter unreachable                   | admitted  -            queued    1   -?/- | admitted  -            queued    1   -?/- | same    block 5 seq 1
b2 enter                            | admitted  -            applied   2  -?/in | admitted  -            applied   2  -?/in | same    block 6 seq 2
b2 leave +mismatch(0) +deferred(1)  | admitted  -            applied   3 -?/out | admitted  -            applied   3 -?/out | same    block 9 seq 5
enter +compensated(1)               | admitted  -            applied   4 in/out | admitted  -            applied   4 in/out | same    block 11 seq 7
leave +done(1)                      | admitted  -            applied   5 out/out logged | admitted  -            applied   5 out/out logged | same    block 13 seq 9

6 calls, 0 differ
exit status 0
sequence dock_gate.status, game dock gate (berth_clear)
call                                | base (spec/)                             | node (CometBFT v0.38.17)
                                    | decision  refused by   move      n gauges | decision  refused by   move      n gauges |
enter unreachable                   | admitted  -            queued    0   -?/- | admitted  -            queued    0   -?/- | same    block 3 seq 0
b2 enter                            | refused   berth_clear  -         1   -?/- | refused   berth_clear  -         1   -?/- | same    block 4 seq 1
b2 enter +mismatch(0)               | admitted  -            applied   2   -/in | admitted  -            applied   2   -/in | same    block 6 seq 3
enter                               | refused   berth_clear  -         3   -/in | refused   berth_clear  -         3   -/in | same    block 7 seq 4

4 calls, 0 differ
exit status 0
sequence review_desk.desk, game review desk
call                                | base (spec/)                             | node (CometBFT v0.38.17)
                                    | decision  refused by   move      n gauges | decision  refused by   move      n gauges |
None a_y                            | refused   reports outstanding -         0      - | refused   reports outstanding -         0      - | same    block 2 seq 0
m2 decide                           | refused   reports_settled -         1 review; the reports have not been read | refused   reports_settled -         1 review; the reports have not been read | same    block 3 seq 1
m2 advise                           | admitted with a warning -            applied   2 review; the reports have not been read; warned cannot be determined | admitted with a warning -            applied   2 review; the reports have not been read; warned cannot be determined | same    block 4 seq 2
tok-rae m2 report ('accept', 'accept')| admitted  -            applied   3 review | admitted  -            applied   3 review | same    block 5 seq 3
None a_y                            | admitted  -            applied   4    y=3 | admitted  -            applied   4    y=3 | same    block 6 seq 4
decide                              | refused   reports_settled -         5 review; a report is outstanding | refused   reports_settled -         5 review; a report is outstanding | same    block 7 seq 5
advise                              | admitted with a warning -            applied   6 review; a report is outstanding; warned cannot be determined | admitted with a warning -            applied   6 review; a report is outstanding; warned cannot be determined | same    block 8 seq 6
tok-rae report ('accept', 'reject') | admitted  -            applied   7 review | admitted  -            applied   7 review | same    block 9 seq 7
decide                              | refused   reports_settled -         8 review | refused   reports_settled -         8 review | same    block 10 seq 8
advise                              | admitted with a warning -            applied   9 review; warned not met | admitted with a warning -            applied   9 review; warned not met | same    block 11 seq 9
tok-rae report ('accept', 'accept') | admitted  -            applied  10 review | admitted  -            applied  10 review | same    block 12 seq 10
advise                              | admitted  -            applied  11 review | admitted  -            applied  11 review | same    block 13 seq 11
None a_y                            | admitted  -            applied  12    y=2 | admitted  -            applied  12    y=2 | same    block 14 seq 12
m2 decide                           | admitted  -            applied  13 decided | admitted  -            applied  13 decided | same    block 15 seq 13
tok-ann decide                      | refused   decide       -        14 review | refused   decide       -        14 review | same    block 16 seq 14
request_revision                    | admitted  -            applied  15 revision | admitted  -            applied  15 revision | same    block 17 seq 15
tok-rae report ('accept', 'accept') | refused   report       -        16 revision | refused   report       -        16 revision | same    block 18 seq 16
decide                              | refused   decide/decide -        17 revision | refused   decide/decide -        17 revision | same    block 19 seq 17
tok-ann m3 submit n                 | admitted  -            applied  18 review | admitted  -            applied  18 review | same    block 20 seq 18
tok-ann m4 submit o                 | refused   submit       -        19      - | refused   submit       -        19      - | same    block 21 seq 19
tok-zed decide                      | refused   x            -        20 revision | refused   x            -        20 revision | same    block 22 seq 20

21 calls, 0 differ
exit status 0
```
