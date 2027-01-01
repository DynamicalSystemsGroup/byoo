# Matrix fragment: WP35-M7d

- **Unit:** M7d, C2's gap "the listing does not reach the node" (C-B5.3, C-B5.37, C-P6). `queries.py` gives C2's `ActorApp` a `query` method answering the listing at the path `/listing` (the credential as its data) from the state the last `Commit` left, with that block's height. It runs `spec/`'s listing over a view of the binding with the oracle out of reach (the measure inputs, metric evaluation and rule check unfilled, the oracle calls a stub), so it conforms to C-B5.3, and a row the measure or an estimate would need names `metric evaluation` not evaluated, with the first stage's verdict (C-B5.4). The base stays `spec/`'s listing; the node's column is read over its RPC (`abci_query`), the base's from `spec/` on a fresh run through the calls before the listing. The sequences are `sequences/listings.py`: a step `("list", {"credential": c})` is a listing, any other a call.
- **Sequences run:** `dock_gate` (3 calls, 4 listings), `review_desk` (3 calls, 8 listings), `plays` (the desk with five plays at a role, a stage, both and neither, two at one address; 1 call, 4 listings).
- **Command:** `uv run --frozen --with grpcio-tools==1.86.1 --with grpcio==1.86.1 --with protobuf==7.37.1 python notes/mission-3/research/reuse/roundtrip/coverage/queries.py <sequence>`, once each.
- **Run:** Fri 01 Jan 2027, 04:47:23 to 04:47:36 (the first run, 04:39, had the node call the oracle as `spec/` does; fixed on the review), on CometBFT v0.38.17 with one validator on 127.0.0.1; rerun 17:58:09 to 17:58:25 by WP37-H1 (a warned row printed its warning in place of its verdict; with `--with websockets==17.4` as well), which changed only the five warned rows.

A listing prints a head (the actor and n, and the block whose state it read) and one line per row: the action, the case, the verdict (allowed, or refused with the names, then any warning with the guard) and the plays by their place in the playbook (P1 first). A row is compared whole: its verdict, warnings, reasons, checks not evaluated, values, estimate and the plays' texts. A row the node names not evaluated, agreeing with the base on the action, case, values and plays, and whose verdict, warnings, reasons and estimate are the base's or those `spec/`'s first stage gives (computed in process on the base's state), prints as DIFFERS tagged "known spec/ gap (C-B5.3; node conforms)" and does not set the exit status; any other difference does.

| Clause | What the calls show | Reached by | Status |
|---|---|---|---|
| C-B5.3 | for each actor's roles, each action held in each running case with its first-stage result and reasons: the referee sees report on m1 and m2, the editor advise, request_revision and decide on each and the assessment, the author submit on m3; a credential not verified gets no actor and no rows; at revision the referee's m1 row is gone (the grant is at review only), so no action the role check refuses is shown; a query leaves the state's hash, the sequence index and n unchanged (`test_a_query_takes_no_index_changes_no_state_and_an_unknown_path_is_refused`); a counter on the desk's oracle sees no call from any actor's query, where `spec/`'s listing calls it once for the editor (`test_the_nodes_listing_calls_no_oracle_where_spec_s_calls_the_measures`) | every listing | passes; the node's listing calls no oracle; the assessment's row differs from `spec/` (the known `spec/` gap below): 5 rows |
| C-B5.4 | a row gives what the act then gives on the same state: `enter b2` refused by `berth_free`, then the act refused by it (dock_gate); `decide m2` allowed, then the act admitted (review_desk); `request_revision m1` allowed, then admitted; warned rows carry the guard's reason | dock_gate, review_desk | passes |
| C-B5.37 | a query takes no sequence index (the next call's seq follows the last call's) and reads the state the last fixed index left: each listing reads the block of the call before it, and a query between `FinalizeBlock` and `Commit` still reads the earlier state (`test_the_query_reads_the_state_the_last_commit_left_not_the_block_being_finalized`). A request in the pool while the query runs is not reached: the driver asks only once each call is committed | every listing | passes (in part: the pool's side is not run) |
| C-P6.5 | a play with no role and no stage (P1) meets every row; a role only (P4, the editor) meets each of the editor's rows, the assessment's included; a stage only (P5, review) meets each row at review and neither the author's row on m3 nor the assessment's; role and stage (P2, P3) meet only the referee's rows at review. Assembly's refusals of an undeclared name are not a node matter | plays | passes (the address; assembly not run) |
| C-P6.6 | two plays at one address (P2, P3) are both listed, in declared order, and the author's row meets one play alone | plays | passes |
| C-P6.7 | the desk's first two listings give the same verdicts row by row with its two plays and with the five; only the plays differ (asserted in `test_each_role_sees_its_own_actions_and_each_row_the_plays_that_meet_it_in_declared_order`) | review_desk, plays | passes |

## Findings

None against the engine: every call's line is the same, and each listing row that differs is the known `spec/` gap below (the node conforming to the clause, `spec/` not).

## The known spec/ gap, reported to the PM (the standing rule of 02:22)

**A row the measure or an estimate would need calls the oracle in `spec/`.** C-B5.3 says a listing "calls no oracle but a coupled guard's coupling". `spec/`'s listing (`logical/listing.py`, `_checked`) runs measure inputs, oracle calls and metric evaluation for the assessment's row: an editor's listing of the desk calls `outstanding`, the desk's bound oracle, once (counted with a wrapper, 04:39:40; a referee's listing calls it none), and the row reads refused by malformed measure output at n 0. The fresh review counted the first build's node doing the same (1 call for the editor); the node now evaluates over a view with the oracle out of reach and gives 0, so the line differs from `spec/` and the node conforms. The gap is not only the assessment's: `_checked` runs the same blocks for any write a rule binds whose values are not its parameters, so such a row calls the oracle too; none of the desk's or gate's actions is one, and the node names `metric evaluation` and `rule check` not evaluated for it. Options: (a) such a row names the metric evaluation as not evaluated, which the node's listing does now, as C-B5.4 has a rule-bound row name the estimate, and shows the last assessment's value it already carries (`y`); a change to `spec/`, outside WP35 (R-8), meaning unchanged; (b) amend C-B5.3 to exempt the assessment's measure, which is contract text and his (R-15); (c) keep both as they are, which leaves `spec/` breaking the clause's oracle count on every listing that holds the assessment. (a) is recommended: it keeps the clause's meaning and the listing a lookup. For the PM: a unit of its own, or WP36's closure, since `spec/` is outside WP35's blast radius.

## The trade (C2's, carried with this unit's evidence)

C2 traded three options in `matrix-c2.md` (branch WP35-C2, `cb46ab1d0`) and recommended (a). This unit built (a); the table is C2's with the build's evidence added.

| Option | Reaches the engine's path | Honest (R-1) | Cost | Evidence now |
|---|---|---|---|---|
| **(a) a `query` method on a `GameApp` subclass, read through `abci_query`** | yes: CometBFT's RPC, its query connection and the application's `Query` | yes: the node's column is the node's reply; the base is a separate run | C2's estimate about 40 lines; built in 35 (the class) and 220 with the driver | 3 runs, 16 listings, 37 rows, 5 differ, each the known `spec/` gap, exit 0; a row altered alone differs (R-1's test) |
| (b) the listing computed beside the node from the committed state | no | weaker: no engine path between the state and the answer | smaller | not built |
| (c) left cannot run | no | n/a | none | superseded |

(a) stands. It adopts CometBFT's own query path, whose v0.38.17 specification has `Query` answer from the state as it was after the last `Commit` (a read-only query state, not replicated, height 0 for the latest), which `ListingApp` keeps; the Cosmos SDK's `BaseApp.Query` routes by path and reads a branch of the last committed store in the same way. Sources, read Fri 01 Jan 2027, 04:36:
- CometBFT v0.38.17, `spec/abci/abci++_methods.md`, Query: <https://github.com/cometbft/cometbft/blob/v0.38.17/spec/abci/abci++_methods.md>
- CometBFT v0.38.17, `spec/abci/abci++_app_requirements.md`, the query connection's state: <https://github.com/cometbft/cometbft/blob/v0.38.17/spec/abci/abci++_app_requirements.md>
- Cosmos SDK v0.50.13, `baseapp/abci.go`, `Query` and `CreateQueryContext`: <https://github.com/cosmos/cosmos-sdk/blob/v0.50.13/baseapp/abci.go>

## The runs, pasted whole, each with its exit status

```text
sequence listings.dock_gate, game dock gate
call                                | base (spec/)                             | node (CometBFT v0.38.17)
                                    | decision  refused by   move      n gauges | decision  refused by   move      n gauges |
list tok-guard                      | actor guard n 0                                           | actor guard n 0                                           | same    block 1
  enter b1                          | enter            b1  allowed                  -           | enter            b1  allowed                  -           | same
  enter b2                          | enter            b2  allowed                  -           | enter            b2  allowed                  -           | same
list tok-none                       | actor None n 0                                            | actor None n 0                                            | same    block 1
enter m1                            | admitted  -            applied   0   in/- | admitted  -            applied   0   in/- | same    block 2 seq 0
list tok-guard                      | actor guard n 1                                           | actor guard n 1                                           | same    block 2
  leave b1                          | leave            b1  allowed                  -           | leave            b1  allowed                  -           | same
  enter b2                          | enter            b2  refused berth_free       -           | enter            b2  refused berth_free       -           | same
b2 enter                            | refused   berth_free   -         1   in/- | refused   berth_free   -         1   in/- | same    block 3 seq 1
leave outside=1                     | admitted  -            stale     2   in/- | admitted  -            stale     2   in/- | same    block 5 seq 2
list tok-guard                      | actor guard n 3                                           | actor guard n 3                                           | same    block 5
  leave b1                          | leave            b1  allowed                  -           | leave            b1  allowed                  -           | same
  enter b2                          | enter            b2  refused berth_free       -           | enter            b2  refused berth_free       -           | same

3 calls, 0 differ; 4 listings of 6 rows, 0 differ (0 the known spec/ gap)
exit status 0
sequence listings.review_desk, game review desk
call                                | base (spec/)                             | node (CometBFT v0.38.17)
                                    | decision  refused by   move      n gauges | decision  refused by   move      n gauges |
list tok-rae                        | actor rae n 0                                             | actor rae n 0                                             | same    block 1
  report m1                         | report           m1  allowed                  P1          | report           m1  allowed                  P1          | same
  report m2                         | report           m2  allowed                  P1          | report           m2  allowed                  P1          | same
list tok-ed                         | actor ed n 0                                              | actor ed n 0                                              | same    block 1
  advise m1                         | advise           m1  allowed, warned reports_settled P2          | advise           m1  allowed, warned reports_settled P2          | same
  request_revision m1               | request_revision m1  allowed                  P2          | request_revision m1  allowed                  P2          | same
  decide m1                         | decide           m1  refused reports_settled  P2          | decide           m1  refused reports_settled  P2          | same
  advise m2                         | advise           m2  allowed, warned reports_settled P2          | advise           m2  allowed, warned reports_settled P2          | same
  request_revision m2               | request_revision m2  allowed                  P2          | request_revision m2  allowed                  P2          | same
  decide m2                         | decide           m2  refused reports_settled  P2          | decide           m2  refused reports_settled  P2          | same
  a_y                               | a_y              -   refused reports outstanding -           | a_y              -   allowed, not evaluated   -           | DIFFERS known spec/ gap (C-B5.3; node conforms)
list tok-ann                        | actor ann n 0                                             | actor ann n 0                                             | same    block 1
  submit m3                         | submit           m3  allowed                  -           | submit           m3  allowed                  -           | same
list tok-zed                        | actor None n 0                                            | actor None n 0                                            | same    block 1
request_revision                    | admitted  -            applied   0 revision | admitted  -            applied   0 revision | same    block 2 seq 0
list tok-rae                        | actor rae n 1                                             | actor rae n 1                                             | same    block 2
  report m2                         | report           m2  allowed                  P1          | report           m2  allowed                  P1          | same
list tok-ed                         | actor ed n 1                                              | actor ed n 1                                              | same    block 2
  advise m2                         | advise           m2  allowed, warned reports_settled P2          | advise           m2  allowed, warned reports_settled P2          | same
  request_revision m2               | request_revision m2  allowed                  P2          | request_revision m2  allowed                  P2          | same
  decide m2                         | decide           m2  refused reports_settled  P2          | decide           m2  refused reports_settled  P2          | same
  a_y                               | a_y              -   refused reports outstanding -           | a_y              -   allowed, not evaluated   -           | DIFFERS known spec/ gap (C-B5.3; node conforms)
tok-rae m2 report ('accept', 'accept')| admitted  -            applied   1 review | admitted  -            applied   1 review | same    block 3 seq 1
list tok-ed                         | actor ed n 2                                              | actor ed n 2                                              | same    block 3
  advise m2                         | advise           m2  allowed                  P2          | advise           m2  allowed                  P2          | same
  request_revision m2               | request_revision m2  allowed                  P2          | request_revision m2  allowed                  P2          | same
  decide m2                         | decide           m2  allowed                  P2          | decide           m2  allowed                  P2          | same
  a_y                               | a_y              -   allowed                  -           | a_y              -   allowed, not evaluated   -           | DIFFERS known spec/ gap (C-B5.3; node conforms)
m2 decide                           | admitted  -            applied   2 decided | admitted  -            applied   2 decided | same    block 4 seq 2
list tok-ed                         | actor ed n 3                                              | actor ed n 3                                              | same    block 4
  a_y                               | a_y              -   allowed                  -           | a_y              -   allowed, not evaluated   -           | DIFFERS known spec/ gap (C-B5.3; node conforms)

3 calls, 0 differ; 8 listings of 20 rows, 4 differ (4 the known spec/ gap)
exit status 0
sequence listings.plays, game review desk (five plays)
call                                | base (spec/)                             | node (CometBFT v0.38.17)
                                    | decision  refused by   move      n gauges | decision  refused by   move      n gauges |
list tok-rae                        | actor rae n 0                                             | actor rae n 0                                             | same    block 1
  report m1                         | report           m1  allowed                  P1,P2,P3,P5 | report           m1  allowed                  P1,P2,P3,P5 | same
  report m2                         | report           m2  allowed                  P1,P2,P3,P5 | report           m2  allowed                  P1,P2,P3,P5 | same
list tok-ed                         | actor ed n 0                                              | actor ed n 0                                              | same    block 1
  advise m1                         | advise           m1  allowed, warned reports_settled P1,P4,P5    | advise           m1  allowed, warned reports_settled P1,P4,P5    | same
  request_revision m1               | request_revision m1  allowed                  P1,P4,P5    | request_revision m1  allowed                  P1,P4,P5    | same
  decide m1                         | decide           m1  refused reports_settled  P1,P4,P5    | decide           m1  refused reports_settled  P1,P4,P5    | same
  advise m2                         | advise           m2  allowed, warned reports_settled P1,P4,P5    | advise           m2  allowed, warned reports_settled P1,P4,P5    | same
  request_revision m2               | request_revision m2  allowed                  P1,P4,P5    | request_revision m2  allowed                  P1,P4,P5    | same
  decide m2                         | decide           m2  refused reports_settled  P1,P4,P5    | decide           m2  refused reports_settled  P1,P4,P5    | same
  a_y                               | a_y              -   refused reports outstanding P1,P4       | a_y              -   allowed, not evaluated   P1,P4       | DIFFERS known spec/ gap (C-B5.3; node conforms)
list tok-ann                        | actor ann n 0                                             | actor ann n 0                                             | same    block 1
  submit m3                         | submit           m3  allowed                  P1          | submit           m3  allowed                  P1          | same
request_revision                    | admitted  -            applied   0 revision | admitted  -            applied   0 revision | same    block 2 seq 0
list tok-rae                        | actor rae n 1                                             | actor rae n 1                                             | same    block 2
  report m2                         | report           m2  allowed                  P1,P2,P3,P5 | report           m2  allowed                  P1,P2,P3,P5 | same

1 calls, 0 differ; 4 listings of 11 rows, 1 differ (1 the known spec/ gap)
exit status 0
```
