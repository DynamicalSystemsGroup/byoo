# Matrix fragment: WP35-C1

- **Unit:** C1, the coverage harness (D-1) and the fragment's form (D-3).
- **Sequences run:** `fishery.fixed`, the fishery's fixed sequence (`sequences/fishery.py`), which is WP33's comparison of ten calls.
- **Command:** `uv run --frozen --with grpcio-tools==1.86.1 --with grpcio==1.86.1 --with protobuf==7.37.1 python notes/mission-3/research/reuse/roundtrip/coverage/drive.py fishery.fixed`
- **Run:** Fri 01 Jan 2027, 02:58, on CometBFT v0.38.17 with one validator on 127.0.0.1.

Calls are numbered by their line in the output, 1 to 10. What both columns compare is the decision, the refusals, the move state, the index n and the gauges. The node's block and sequence index are shown but not compared, because `spec/` has no sequence index (the scope's default 3). Events and the app hash are not compared.

| Clause | What the calls show | Reached by | Status |
|---|---|---|---|
| C-B5.25 | a move admitted applied (1, 4, 6, 8) or queued (2); a queued move then stale, in its own resolution (5) or by a later receipt (10); a refused decision has no move (7, 9) | `fishery.fixed` 1 to 10 | passes |
| C-B5.26 | a repeat of `h1` by the same actor on the same case actuates nothing and replies the first move's state: queued (3), then stale (10) | `fishery.fixed` 3, 10 | passes |
| C-B5.27 | a receipt after the resolution that sent the write settles it before the next move is checked: deferred leaves `h1` queued (3) | `fishery.fixed` 3 | passes |
| C-B5.14 | a change since the checks read makes the queued move stale, not refused: the outside change (5) and `h1`'s mismatch receipt (carried by 4, seen at 10) | `fishery.fixed` 4, 5, 10 | passes |
| C-B5.34 | a receipt naming no move (`h9`, 8) changes nothing; the harvest it rides with applies as on the base | `fishery.fixed` 8 | passes; that it is recorded is not compared |
| C-B5.17 | a refusal names only a declared MUST guard (`under_quota`, 7 and 9); that a finding no guard names refuses nothing is not shown | `fishery.fixed` 7, 9 | passes (refusal side only) |
| C-B1.12 | the gauges' readings enter through the observation update: the stock the sonar read on each harvest that reads it, in the gauges column | `fishery.fixed` 2, 4 to 9 | passes |
| C-B5.33 | n counts the moves resolved, one a call (0 to 9); on the node each request and each receipt takes the next sequence index, and the emulated world's inputs take none | `fishery.fixed` 1 to 10 | passes for n; the sequence index is on the node's side only |

## Findings

None. The driver's line for each call is the same as WP33's comparison (`../README.md`, section Result).

## The run

Fri 01 Jan 2027, 02:58:24 to 02:58:44, pasted whole; the last line is the exit status:

```text
sequence fishery.fixed, game fishery
call                                | base (spec/)                             | node (CometBFT v0.38.17)
                                    | decision  refused by   move      n gauges | decision  refused by   move      n gauges |
open_season                         | admitted  -            applied   0      - | admitted  -            applied   0      - | same    block 2 seq 0
harvest 4 h1 unreachable            | admitted  -            queued    1  52.00 | admitted  -            queued    1  52.00 | same    block 5 seq 1
harvest 4 h1 +deferred(h1)          | admitted  -            queued    2      - | admitted  -            queued    2      - | same    block 7 seq 3
harvest 3 h2 +mismatch(h1)          | admitted  -            applied   3  52.00 | admitted  -            applied   3  52.00 | same    block 9 seq 5
harvest 4 outside=30                | admitted  -            stale     4  61.50 | admitted  -            stale     4  61.50 | same    block 12 seq 6
harvest 4                           | admitted  -            applied   5  30.00 | admitted  -            applied   5  30.00 | same    block 13 seq 7
harvest 4                           | refused   under_quota  -         6  26.00 | refused   under_quota  -         6  26.00 | same    block 14 seq 8
harvest 3 +done(h9)                 | admitted  -            applied   7  26.00 | admitted  -            applied   7  26.00 | same    block 16 seq 10
harvest 1                           | refused   under_quota  -         8  23.00 | refused   under_quota  -         8  23.00 | same    block 17 seq 11
harvest 4 h1                        | admitted  -            stale     9      - | admitted  -            stale     9      - | same    block 18 seq 12

10 calls, 0 differ
exit status 0
```
