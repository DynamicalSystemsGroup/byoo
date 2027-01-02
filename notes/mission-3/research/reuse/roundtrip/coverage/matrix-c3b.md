# Matrix fragment: WP35-C3b

- **Unit:** C3b: the tender, the calls that entry refuses in route choice and stock gauging (games from C3a), and `drive_entry.py`, which carries a credential per call and shows entry's refusals as lines.
- **Sequences run:** `tender.bids` and `tender.tie` (`sequences/tender.py`); `route_choice_entry.refused` and `stock_gauging_entry.refused`.
- **Command:** `uv run --frozen --with grpcio-tools==1.86.1 --with grpcio==1.86.1 --with protobuf==7.37.1 python notes/mission-3/research/reuse/roundtrip/coverage/drive_entry.py <sequence>`
- **Run:** Fri 01 Jan 2027, 04:28:12 to 04:28:40, on CometBFT v0.38.17 with one validator on 127.0.0.1.

Calls are named by sequence and their line in its output, from 1. The columns are C1's. For the tender, the last column shows each ledger entry the call wrote: its kind, the award's awardee and amount, then the first six hex digits of the entry's hash and of its predecessor's (`-` for a chain's first). It is compared whole. A label ends with the caller's credential. `drive.py`'s label prints a boolean value as a number: `bid ana 1` (`tender.bids` 14) and `record 1 1 2` (`stock_gauging_entry.refused` 3) send `True`. A line refused at entry has no names, no move, n `-` and no block, because `CheckTx` gives only the kinds.

| Clause | What the calls show | Reached by | Status |
|---|---|---|---|
| C-K1.5 | the role check allows an action only where a grant gives it to one of the actor's roles: ana's bid for bo (4) and ana's close (5) are refused as not permissible to the role, and the auctioneer's and each bidder's own actions are allowed | `tender.bids` 1 to 12 | passes |
| C-K1.4 | a grant names the case's stage: bo's bid after the close is refused by the role check, since the bidder's grant holds at the stage open only (11) | `tender.bids` 11 | passes |
| C-B5.9 | MUST NOT (`has_bid_ana`, a second bid, 3) and MUST (`any_bid`, a close with no bid, 9) refuse as not admissible | `tender.bids` 3, 9 | passes |
| C-B5.12 | a bid at the stage closed, whose write scope is empty, is refused as not afforded (11) | `tender.bids` 11 | passes |
| C-B5.11 | a refused decision has no move, and the refusal reports every check that failed in the fixed order: 11 names the role check (`bid bo`), then the state check (`bid bo`, `bid_bo`, `has_bid_bo`) | `tender.bids` 3 to 6, 9, 11 | passes |
| C-B4.1 | an unknown credential is not verified: refused by identification (6). Both sides identify at the index, so the refusal takes n 5 and links in t1's chain. C-B5.7 and C-B5.29 place identification at entry, and C-B3.8 then puts the link in the chain of no case: M7a's gap (`../../mitigations/credentials.md`, option (a)), carried by C6 | `tender.bids` 6 | passes (node as the base); the placement is M7a's gap |
| C-B4.4 | each request's credential rides in its transaction, so the node keeps it in every block, where `spec/` drops it after identification: G-C2's instance (`../../mitigations/credentials.md`). It is not shown in the columns; the test shows it rides in the transaction | every `tender` call | differs: G-C2, not a new finding |
| C-K6.5 | the base logs exactly what the triggers say: a bid's entry on each admitted bid, the award's on the award, a refusal's on each refusal, and none on a call or a close | `tender.bids` 1 to 12; `tender.tie` | passes |
| C-B3.5 | an event's id and hash come from its content: every entry's hash on the node is the base's, and the tie's entries equal the contract example's entry for entry (the test) | `tender.bids` 2 to 12; `tender.tie` 2, 3, 5 | passes |
| C-B3.8 | each sequenced entry names its case's previous entry's hash: t1's chain runs 2 to 12, and t2's starts afresh (9, `-`) | `tender.bids` 2 to 12 | passes |
| C-B3.8 (a request refused at entry) | the contract links it in the chain of no case. The base resolves it at an index and links it in the chain of no case (13, `4978bc`, no predecessor; 14, linking to 13); the node writes no entry | `tender.bids` 13, 14 | differs: F-4 (the base resolves it at an index), F-6 (the node keeps no entry) |
| C-B3.9 | a check over one chain's entries in order (Q7's integrity: `intact` and `check_chain`, with an optional anchor), which `test_contract_tender.py` tests. No call reads a chain check, so the node is not asked for one; the entries it would check are the base's, hash for hash (C-B3.5) | none | cannot run: no call reads a chain check |
| C-B5.29 | a request whose draft is malformed (a bid of 0 or `True`, a route outside the two, a harvest of nothing, a record whose level is not a number) or whose action is undeclared is refused at `CheckTx`, with no index, and the kinds agree. `spec/` resolves each at an index, with n and names | `tender.bids` 13, 14; `route_choice_entry.refused` 2, 3; `stock_gauging_entry.refused` 2, 3 | differs: F-4 |
| C-B5.33 | after two refusals at entry, the next resolution is n 3 on the base and n 1 on the node | `route_choice_entry.refused` 4; `stock_gauging_entry.refused` 4 | differs: F-4 |
| C-P1.9 (a move's update reads the move's time) | the harvest after those refusals carries the level from stamp 0 to its own n, 3 on the base and 1 on the node, so the written level differs (69.93 against 46.00) | `stock_gauging_entry.refused` 4 | differs: F-4, in a fact as well as in n |

## Findings

None new. Each difference cites a finding already named (F-4, F-6, G-C2).

**Evidence on F-4 (for the PM).** F-4's numbering difference reaches a game's facts, not only n. A move's update reads the move's time (C-P1.9). Stock gauging's law counts in resolutions, so once entry has refused a call, the base and the node write different levels (`stock_gauging_entry.refused` 4). The smallest change F-4 names still removes it: `spec/` splits entry from resolution at phase 4 (`../../mitigations/refusals.md`). So does M5's clock item, if time comes from the block and not from n. But "n up to renumbering" does not cover it where a fact reads the time.

## The runs

Each run is pasted whole, with its exit status last. Times are from `TZ=America/New_York date`. A first attempt at 04:27 stopped while printing the lines: WP33's `cells` cannot print an n of None. It now prints `-`, and the new test covers it.

```text
=== tender.bids, 04:28:12 to 04:28:26
sequence tender.bids, game tender
call                                | base (spec/)                             | node (CometBFT v0.38.17)
                                    | decision  refused by   move      n gauges | decision  refused by   move      n gauges |
call tok-cy                         | admitted  -            applied   0      - | admitted  -            applied   0      - | same    block 2 seq 0
bid ana 5 tok-ana                   | admitted  -            applied   1 bid by ana b0b8a2<- | admitted  -            applied   1 bid by ana b0b8a2<- | same    block 3 seq 1
bid ana 3 tok-ana                   | refused   has_bid_ana  -         2 refusal 7b1f6c<b0b8a2 | refused   has_bid_ana  -         2 refusal 7b1f6c<b0b8a2 | same    block 4 seq 2
bid bo 1 tok-ana                    | refused   bid bo       -         3 refusal 74a80f<7b1f6c | refused   bid bo       -         3 refusal 74a80f<7b1f6c | same    block 5 seq 3
close tok-ana                       | refused   close        -         4 refusal 3cf808<74a80f | refused   close        -         4 refusal 3cf808<74a80f | same    block 6 seq 4
close tok-nobody                    | refused   credential   -         5 refusal e05cc3<3cf808 | refused   credential   -         5 refusal e05cc3<3cf808 | same    block 7 seq 5
bid bo 4 tok-bo                     | admitted  -            applied   6 bid by bo d5a7b8<e05cc3 | admitted  -            applied   6 bid by bo d5a7b8<e05cc3 | same    block 8 seq 6
call tok-cy                         | admitted  -            applied   7      - | admitted  -            applied   7      - | same    block 9 seq 7
close tok-cy                        | refused   any_bid      -         8 refusal 5243f1<- | refused   any_bid      -         8 refusal 5243f1<- | same    block 10 seq 8
close tok-cy                        | admitted  -            applied   9      - | admitted  -            applied   9      - | same    block 11 seq 9
bid bo 1 tok-bo                     | refused   bid bo/bid bo/bid_bo/has_bid_bo -        10 refusal 22d796<d5a7b8 | refused   bid bo/bid bo/bid_bo/has_bid_bo -        10 refusal 22d796<d5a7b8 | same    block 12 seq 10
award tok-cy                        | admitted  -            applied  11 awarded bo 4 9c0df3<22d796 | admitted  -            applied  11 awarded bo 4 9c0df3<22d796 | same    block 13 seq 11
bid ana 0 tok-ana                   | refused   bid ana      -        12 refusal 4978bc<- | refused   -            -         -      - | DIFFERS block - seq -
bid ana 1 tok-ana                   | refused   bid ana      -        13 refusal b66db3<4978bc | refused   -            -         -      - | DIFFERS block - seq -

14 calls, 2 differ
exit status 1
=== tender.tie, 04:28:26 to 04:28:33
sequence tender.tie, game tender
call                                | base (spec/)                             | node (CometBFT v0.38.17)
                                    | decision  refused by   move      n gauges | decision  refused by   move      n gauges |
call tok-cy                         | admitted  -            applied   0      - | admitted  -            applied   0      - | same    block 2 seq 0
bid bo 4 tok-bo                     | admitted  -            applied   1 bid by bo df2207<- | admitted  -            applied   1 bid by bo df2207<- | same    block 3 seq 1
bid ana 4 tok-ana                   | admitted  -            applied   2 bid by ana 47552b<df2207 | admitted  -            applied   2 bid by ana 47552b<df2207 | same    block 4 seq 2
close tok-cy                        | admitted  -            applied   3      - | admitted  -            applied   3      - | same    block 5 seq 3
award tok-cy                        | admitted  -            applied   4 awarded ana 4 5adcc7<47552b | admitted  -            applied   4 awarded ana 4 5adcc7<47552b | same    block 6 seq 4

5 calls, 0 differ
exit status 0
=== route_choice_entry.refused, 04:28:33 to 04:28:37
sequence route_choice_entry.refused, game route choice
call                                | base (spec/)                             | node (CometBFT v0.38.17)
                                    | decision  refused by   move      n gauges | decision  refused by   move      n gauges |
move_a r2                           | admitted  -            applied   0  -2.00 | admitted  -            applied   0  -2.00 | same    block 2 seq 0
move_b r3                           | refused   move_b       -         1      - | refused   -            -         -      - | DIFFERS block - seq -
move_d r1                           | refused   move_d       -         2      - | refused   -            -         -      - | DIFFERS block - seq -
move_b r2                           | admitted  -            applied   3   0.00 | admitted  -            applied   1   0.00 | DIFFERS block 3 seq 1

4 calls, 3 differ
exit status 1
=== stock_gauging_entry.refused, 04:28:37 to 04:28:40
sequence stock_gauging_entry.refused, game stock gauging
call                                | base (spec/)                             | node (CometBFT v0.38.17)
                                    | decision  refused by   move      n gauges | decision  refused by   move      n gauges |
open_season                         | admitted  -            applied   0      - | admitted  -            applied   0      - | same    block 2 seq 0
harvest 0                           | refused   harvest      -         1      - | refused   -            -         -      - | DIFFERS block - seq -
record 1 1 2                        | refused   record       -         2      - | refused   -            -         -      - | DIFFERS block - seq -
harvest 6                           | admitted  -            applied   3  69.93 | admitted  -            applied   1  46.00 | DIFFERS block 3 seq 1

4 calls, 3 differ
exit status 1
```
