# Matrix fragment: WP35-C3a

- **Unit:** C3a, route choice and stock gauging (C3's first half; the tender and entry's refusals are C3b's).
- **Sequences run:** `route_choice.rules` (`sequences/route_choice.py`), `stock_gauging.readings` and `stock_gauging.unrecorded` (`sequences/stock_gauging.py`).
- **Command:** `uv run --frozen --with grpcio-tools==1.86.1 --with grpcio==1.86.1 --with protobuf==7.37.1 python notes/mission-3/research/reuse/roundtrip/coverage/drive.py <sequence>`
- **Run:** Fri 01 Jan 2027, 04:23:27 to 04:24:00, on CometBFT v0.38.17 with one validator on 127.0.0.1.

Calls are named by sequence and their line in its output, from 1. Both columns compare the decision, the refusals' kinds and names, the move state, n and the last column. That column is the mover's own change in cost for route choice, and for stock gauging the level a call shows: corrected (a survey), forecast (a check) or written (a harvest or a record). It is compared at full precision and printed to two places. Route choice's labels do not show the case: calls 2, 3 and 5 move the case their action names, call 4 moves b under `move_a`, and call 6 names case d. Each call reached `FinalizeBlock`, since entry refuses none of them.

| Clause | What the calls show | Reached by | Status |
|---|---|---|---|
| C-P3.5 | a directional rule weighted at the mover's own cost: a fall is admitted (1, 4), a change of zero is admitted (2, 5) and a rise is refused (3). The rule reads the weighting of the action, not the case it moves: `move_a` on b's case is judged on a's cost (4, -1) | `route_choice.rules` 1 to 5 | passes |
| C-K4.7 | a move whose estimate breaks its rule is refused as improvement rule broken, naming the rule broken (`move_c`, 3) | `route_choice.rules` 3 | passes |
| C-B5.10 | the estimate runs where the rule requires one and the first stage allows (1 to 5), and gives the verdict's change; where intake refuses, none runs (6) | `route_choice.rules` 1 to 6 | passes |
| C-B5.7 | whether the case is held is read at the index: a case the rig does not hold passes entry, takes its index and is refused there (6, n 5, block 7) | `route_choice.rules` 6 | passes |
| C-B5.11 | a refused decision has no move (route choice 3 and 6; stock gauging's `readings` 2) | `route_choice.rules` 3, 6; `stock_gauging.readings` 2 | passes |
| C-P2.5 | a MUST guard that cannot be determined refuses as cannot be determined (`sighted` before any reading, 2), and a SHOULD guard that fails only warns (`recovers` after a level above the capacity, 14, admitted with a warning) | `stock_gauging.readings` 2, 14 | passes |
| C-P1.9 | the three updates: a harvest carries the held level to its own time and lowers it (5, 9), the forecast carries it over the interval asked (6, 10, 14), and the observation update carries it to the reading's time and corrects it with the gauge (3, 7, 11). The correction is the state of play only: it is written when a record writes it (4, 8, 12), and with no record between two readings, the second is corrected from the authority's old value (`unrecorded` 3, 42.39) | `stock_gauging.readings` 3 to 14; `stock_gauging.unrecorded` 2, 3 | passes |
| C-P1.9 (several sensors of a variable, and a declared fusion) | not reachable: `spec/` has no form to declare a fusion, and its binding refuses two sensors on one variable, so readings are held apart only as the gauge and the tally are here, one variable each. The correction is the game's own observation update, reading the tally's facts beside the gauge's reading: M4's option (a), not C-P1.9's declared fusion | none | cannot run: no form in `spec/` (F-5; `../../mitigations/readings.md`, option (b)) |
| C-P1.11 | a forecast overwrites no fact: the survey after each check (7, 11) is carried from what the harvest wrote, not from the check's forecast. The observation update touches only the level, variance and stamp | `stock_gauging.readings` 5 to 11 | passes |
| C-P1.10 | each level shown is read from the record of its kind: the observation report (surveys), the move's change (harvests, records) and the forecast on the check's reads (checks). A record of another kind would leave the column empty | `stock_gauging.readings` 3 to 14 | passes |
| C-B1.12 | the gauge's reading enters only through the observation update, with its time: the correction carries the level over the reading's resolution less the stamp, so the levels depend on each reading's time (3, 7, 11; `unrecorded` 2, 3) | `stock_gauging.readings` 3, 7, 11; `stock_gauging.unrecorded` | passes |
| C-P1.12 | the base holds no uncertainty: the variance is the game's own fact, carried and corrected by its updates and written by a record like the level (record labels 4, 8, 12) | `stock_gauging.readings` 4 to 12 | passes |
| C-B5.33 | n counts the resolutions, one a call (0 to 13). Each request takes the next sequence index, and the gauge's setting (the emulated world's input, as WP33's regrowth) takes none | all three | passes for n; the sequence index is on the node's side only |
| C-K4.3 | a rule outside the three forms built is refused, naming its form, when the declaration is made (`Rule('elementwize')` raises ValueError, as `test_contract_route_choice.py` tests); it is a check of the declaration, so no call reaches it | none | cannot run: a declaration-time check, reached by no call |
| C-B1.16 | a reading the adapter reports unasked is a signal that clears at its own index. Here the gauge's readings are reads a survey asks for, and the harness has no signal step (WP33's application takes the gauge's setting as the emulated world's input, with no index) | none | cannot run: no signal step in the harness; M4's proof runs signals (`../../mitigations/readings.md`, section 5) |
| C-B5.34 | a reading taken in at its own index through the observation update: not reached, for the same reason | none | cannot run: as C-B1.16 |

## Findings

None. Every line is the same on both sides.

## The runs

Each run is pasted whole, with its exit status as the last line. Times are from `TZ=America/New_York date`: `route_choice.rules` 04:23:27 to 04:23:34, `stock_gauging.readings` 04:23:34 to 04:23:54, `stock_gauging.unrecorded` 04:23:54 to 04:24:00.

```text
=== route_choice.rules
sequence route_choice.rules, game route choice
call                                | base (spec/)                             | node (CometBFT v0.38.17)
                                    | decision  refused by   move      n gauges | decision  refused by   move      n gauges |
move_a r2                           | admitted  -            applied   0  -2.00 | admitted  -            applied   0  -2.00 | same    block 2 seq 0
move_b r2                           | admitted  -            applied   1   0.00 | admitted  -            applied   1   0.00 | same    block 3 seq 1
move_c r2                           | refused   move_c       -         2   2.00 | refused   move_c       -         2   2.00 | same    block 4 seq 2
move_a r1                           | admitted  -            applied   3  -1.00 | admitted  -            applied   3  -1.00 | same    block 5 seq 3
move_c r2                           | admitted  -            applied   4   0.00 | admitted  -            applied   4   0.00 | same    block 6 seq 4
move_a r1                           | refused   move_a       -         5      - | refused   move_a       -         5      - | same    block 7 seq 5

6 calls, 0 differ
exit status 0
=== stock_gauging.readings
sequence stock_gauging.readings, game stock gauging
call                                | base (spec/)                             | node (CometBFT v0.38.17)
                                    | decision  refused by   move      n gauges | decision  refused by   move      n gauges |
open_season                         | admitted  -            applied   0      - | admitted  -            applied   0      - | same    block 2 seq 0
survey                              | refused   sighted      -         1      - | refused   sighted      -         1      - | same    block 3 seq 1
survey                              | admitted  -            applied   2  48.02 | admitted  -            applied   2  48.02 | same    block 5 seq 2
record 48.0162 7.23505 2            | admitted  -            applied   3  48.02 | admitted  -            applied   3  48.02 | same    block 6 seq 3
harvest 6                           | admitted  -            applied   4  66.45 | admitted  -            applied   4  66.45 | same    block 7 seq 4
check                               | admitted  -            applied   5  77.59 | admitted  -            applied   5  77.59 | same    block 8 seq 5
survey                              | admitted  -            applied   6  59.25 | admitted  -            applied   6  59.25 | same    block 10 seq 6
record 59.2453 4.93788 6            | admitted  -            applied   7  59.25 | admitted  -            applied   7  59.25 | same    block 11 seq 7
harvest 5                           | admitted  -            applied   8  76.55 | admitted  -            applied   8  76.55 | same    block 12 seq 8
check                               | admitted  -            applied   9  85.52 | admitted  -            applied   9  85.52 | same    block 13 seq 9
survey                              | admitted  -            applied  10  63.76 | admitted  -            applied  10  63.76 | same    block 15 seq 10
record 63.7579 4.14402 10           | admitted  -            applied  11  63.76 | admitted  -            applied  11  63.76 | same    block 16 seq 11
record 120 1 12                     | admitted  -            applied  12 120.00 | admitted  -            applied  12 120.00 | same    block 17 seq 12
check                               | admitted with a warning -            applied  13 108.00 | admitted with a warning -            applied  13 108.00 | same    block 18 seq 13

14 calls, 0 differ
exit status 0
=== stock_gauging.unrecorded
sequence stock_gauging.unrecorded, game stock gauging
call                                | base (spec/)                             | node (CometBFT v0.38.17)
                                    | decision  refused by   move      n gauges | decision  refused by   move      n gauges |
open_season                         | admitted  -            applied   0      - | admitted  -            applied   0      - | same    block 2 seq 0
survey                              | admitted  -            applied   1  45.66 | admitted  -            applied   1  45.66 | same    block 4 seq 1
survey                              | admitted  -            applied   2  42.39 | admitted  -            applied   2  42.39 | same    block 6 seq 2

3 calls, 0 differ
exit status 0
```
