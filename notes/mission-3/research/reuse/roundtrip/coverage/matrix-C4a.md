# Matrix fragment: WP35-C4a

- **Unit:** C4a, couplings and estimates (C4's first half; C4b, potentials and their rules, follows it).
- **Sequences run:** `coupled_gate.slot` (`sequences/coupled_gate.py`, the coupling slot's game from `tests/contract_examples/test_contract_couplings.py`) and `potentials.estimates` (`sequences/potentials.py`, the game from `test_contract_potentials.py`).
- **Command:** `uv run --frozen --with grpcio-tools==1.86.1 --with grpcio==1.86.1 --with protobuf==7.37.1 python notes/mission-3/research/reuse/roundtrip/coverage/drive.py <sequence>`
- **Runs:** Fri 01 Jan 2027, 04:20 and 04:21, on CometBFT v0.38.17 with one validator on 127.0.0.1.

Calls are numbered by their line in each run, from 1. Both columns compare WP33's decision, refusals (kinds and names), move state and n, and a last column each game gives: the refusals' and warnings' kinds, short (`NA` not admissible, `NM` not met, `CD` cannot be determined, `MA` malformed answer, `CF` code failure, `NF` not afforded, `IR` improvement rule broken, `MM` malformed measure output; `w:` a warning), then `~` and four hex digits of the SHA-256 of the reasons, so the reasons are compared without being printed; for the potentials game, then the estimate's change in each metric where one ran. The reasons `spec/` gives are listed under the table. The node's block and sequence index are shown, not compared (the scope's default 3). A clause's assembly refusals are not played: a declaration refused at assembly builds no game, so no call reaches the node; the contract tests hold them.

| Clause | What the calls show | Reached by | Status |
|---|---|---|---|
| C-K7.1 | the plan is given `pressure` alone, a fact its condition observes, and its answer follows each outside change to it; that `latched` is withheld is the same game's on both sides, not shown by a call | `coupled_gate.slot` 2 to 21 | passes (run side; the assembly refusals are not played) |
| C-K7.2 | one answer per call, reaching the guard as given: true (2), false (4, 5), none (7), cannot be determined with a reason (9), outside its schema (11) and a fault (14) as their failure types | `coupled_gate.slot` 2 to 15 | passes |
| C-K7.3 | none under a MUST is cannot be determined, never not admissible (7); a fact of the wrong shape goes to the coupling as cannot be determined, and its answer is the guard's (21); a fact `fill` writes with an empty update is unknown in the posterior (22) | `coupled_gate.slot` 7, 21, 22 | passes |
| C-K7.4 | a missing schema is an assembly refusal | none | cannot run: refused at assembly, before any call; `test_contract_couplings.py` holds it |
| C-K7.5 | an answer outside the schema and a fault refuse a MUST as malformed answer and code failure naming the coupling (11, 14), and warn a SHOULD with their type (12, 15); a timeout and an unreachable service are cannot be determined (17, 19) | `coupled_gate.slot` 11 to 19 | passes (run side; a malformed declaration is not played) |
| C-K7.6 | the second coupling's fault stops neither the first (false) nor the third (cannot be determined); all three are named | `coupled_gate.slot` 23 | passes |
| C-K7.7 | that a coupling is given no handle to an actuator and its answer is wired to none | none | cannot run: a property of the call's signature and the wiring, with nothing a call's outcome shows; `test_contract_couplings.py` holds it |
| C-K7.8 | that a coupling adds no join and no refusal of the matrix | none | cannot run: an assembly property; `test_contract_couplings.py` holds it |
| C-B5.9 | MUST false refuses as not admissible (4); SHOULD false warns and never blocks (5); a guard that cannot be determined refuses a MUST with its reason (9, 21, 22); a guard whose coupling fails refuses a MUST and warns a SHOULD with the failure's type, naming the coupling (11, 12, 14, 15) | `coupled_gate.slot` 4 to 22 | passes (the coupling and guard sentences) |
| C-B5.24 | with no handler named, a MUST that cannot be determined refuses and a SHOULD warns | `coupled_gate.slot` 7, 9, 12, 15 | passes (no handler side) |
| C-K2.3 | a fact's update of the wrong shape is refused, the reason naming the fact and the shape, not the value (21) | `coupled_gate.slot` 21 | passes (partial: the absent-record mark and the move overwriting a wrongly shaped record are not played; the contract test holds them) |
| C-P2.6 | an empty update leaves the posterior unknown (22) | `coupled_gate.slot` 22 | passes (partial: the posterior-against-prior contrast and the `row=True` variant are not played; the contract test holds them) |
| C-B5.11 | a SHOULD that departed admits with a warning; a refused decision has no move state | `coupled_gate.slot` 5, 12, 15, 4; `potentials.estimates` 9, 5 | passes (the decision's states; the report of a stage not evaluated is not in either column) |
| C-B5.10 | the estimate runs only where the first stage allows (1: not afforded, no estimate) and a rule binds (3, 11: none); it is the move's change (4, 12), and ends the action only with its own types: improvement rule broken (5), malformed measure output (6), code failure (7), cannot be determined (8) | `potentials.estimates` 1 to 12 | passes (that it names the vector's version is not compared) |
| C-K4.5 | an action no rule binds calls no oracle: `set` has no estimate (3, 11); a named action has one (4, 12) | `potentials.estimates` 3, 4, 11, 12 | passes |
| C-B2.4 | a negative measure is a malformed measure output | `potentials.estimates` 6 | passes |
| C-B2.5 | malformed output (6), a code failure (7) and cannot be determined (8) are told apart on one oracle, `m3` | `potentials.estimates` 6 to 8 | passes |
| C-B2.6 | a measure that times out is cannot be determined, never a fault | `potentials.estimates` 8 | passes (the bound on a call's wait is not played) |

The reasons `spec/` gives, in the order of the digests: `coupled_gate.slot` 9 `cleared`: "the plan is not filed"; 11, 12 `cleared by the plan`: "the answer is outside its declared schema"; 14, 15: "what answers raised RuntimeError"; 17 and 19 `cleared`: "what answers could not say: TimeoutError" and "... ConnectionError"; 21: "the observation gives 'pressure' a value of the shape str, not float" (the fact and the shape, not the value: C-K2.3); 22 `level_ok`: "the move's update gives no value of 'level'" (C-P2.6); 23: `second` "what answers raised RuntimeError", `c3` "late". In `potentials.estimates` 6 to 10 the reasons are `m3`'s.

One behaviour both columns share, not a finding: under the inform-only form a failed estimate only warns (9), so the move applies and writes 66 into the world; the next estimate's belief then reads 66 and fails too (10), until a move no rule binds sets it back (11).

## Findings

None. Every line of both runs is the same on the node as on `spec/`.

## The runs

`coupled_gate.slot`, Fri 01 Jan 2027, 04:20:42 to 04:21:16, pasted whole; the last line is the exit status:

```text
sequence coupled_gate.slot, game coupled gate
call                                | base (spec/)                             | node (CometBFT v0.38.17)
                                    | decision  refused by   move      n gauges | decision  refused by   move      n gauges |
arrive                              | admitted  -            applied   0      - | admitted  -            applied   0      - | same    block 2 seq 0
open                                | admitted  -            applied   1      - | admitted  -            applied   1      - | same    block 3 seq 1
note outside=2                      | admitted  -            applied   2      - | admitted  -            applied   2      - | same    block 5 seq 2
open                                | refused   cleared      -         3     NA | refused   cleared      -         3     NA | same    block 6 seq 3
advise                              | admitted with a warning -            applied   4   w:NM | admitted with a warning -            applied   4   w:NM | same    block 7 seq 4
note outside=3                      | admitted  -            applied   5      - | admitted  -            applied   5      - | same    block 9 seq 5
open                                | refused   cleared      -         6     CD | refused   cleared      -         6     CD | same    block 10 seq 6
note outside=4                      | admitted  -            applied   7      - | admitted  -            applied   7      - | same    block 12 seq 7
open                                | refused   cleared      -         8 CD~e3c3 | refused   cleared      -         8 CD~e3c3 | same    block 13 seq 8
note outside=5                      | admitted  -            applied   9      - | admitted  -            applied   9      - | same    block 15 seq 9
open                                | refused   cleared by the plan -        10 MA~eafd | refused   cleared by the plan -        10 MA~eafd | same    block 16 seq 10
advise                              | admitted with a warning -            applied  11 w:MA~eafd | admitted with a warning -            applied  11 w:MA~eafd | same    block 17 seq 11
note outside=6                      | admitted  -            applied  12      - | admitted  -            applied  12      - | same    block 19 seq 12
open                                | refused   cleared by the plan -        13 CF~da06 | refused   cleared by the plan -        13 CF~da06 | same    block 20 seq 13
advise                              | admitted with a warning -            applied  14 w:CF~da06 | admitted with a warning -            applied  14 w:CF~da06 | same    block 21 seq 14
note outside=7                      | admitted  -            applied  15      - | admitted  -            applied  15      - | same    block 23 seq 15
open                                | refused   cleared      -        16 CD~70bf | refused   cleared      -        16 CD~70bf | same    block 24 seq 16
note outside=8                      | admitted  -            applied  17      - | admitted  -            applied  17      - | same    block 26 seq 17
open                                | refused   cleared      -        18 CD~8fd9 | refused   cleared      -        18 CD~8fd9 | same    block 27 seq 18
note outside=high                   | admitted  -            applied  19      - | admitted  -            applied  19      - | same    block 29 seq 19
open                                | refused   cleared      -        20 CD~376b | refused   cleared      -        20 CD~376b | same    block 30 seq 20
fill                                | refused   level_ok     -        21 CD~531d | refused   level_ok     -        21 CD~531d | same    block 31 seq 21
three                               | refused   c1/second/c3 -        22 NA/CF/CD~0d10 | refused   c1/second/c3 -        22 NA/CF/CD~0d10 | same    block 32 seq 22

23 calls, 0 differ
exit status 0
```

`potentials.estimates`, Fri 01 Jan 2027, 04:21:16 to 04:21:30, pasted whole; the last line is the exit status:

```text
sequence potentials.estimates, game potentials
call                                | base (spec/)                             | node (CometBFT v0.38.17)
                                    | decision  refused by   move      n gauges | decision  refused by   move      n gauges |
move 5 4 4                          | refused   move         -         0     NF | refused   move         -         0     NF | same    block 2 seq 0
start                               | admitted  -            applied   1      - | admitted  -            applied   1      - | same    block 3 seq 1
set 5 4 4                           | admitted  -            applied   2      - | admitted  -            applied   2      - | same    block 4 seq 2
move 4 4 4                          | admitted  -            applied   3 -1,0,0 | admitted  -            applied   3 -1,0,0 | same    block 5 seq 3
move 4 6 4                          | refused   move         -         4 IR 0,2,0 | refused   move         -         4 IR 0,2,0 | same    block 6 seq 4
move 4 4 -1                         | refused   m3           -         5 MM~1f1e | refused   m3           -         5 MM~1f1e | same    block 7 seq 5
move 4 4 66                         | refused   m3           -         6 CF~681f | refused   m3           -         6 CF~681f | same    block 8 seq 6
move 4 4 77                         | refused   m3           -         7 CD~424b | refused   m3           -         7 CD~424b | same    block 9 seq 7
inform 4 4 66                       | admitted with a warning -            applied   8 w:CF~681f | admitted with a warning -            applied   8 w:CF~681f | same    block 10 seq 8
move_q 4 4 3                        | refused   m3           -         9 CF~681f | refused   m3           -         9 CF~681f | same    block 11 seq 9
set 4 4 4                           | admitted  -            applied  10      - | admitted  -            applied  10      - | same    block 12 seq 10
move_q 4 4 3                        | admitted  -            applied  11 0,0,-1 | admitted  -            applied  11 0,0,-1 | same    block 13 seq 11

12 calls, 0 differ
exit status 0
```
