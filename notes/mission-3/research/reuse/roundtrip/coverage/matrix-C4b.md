# Matrix fragment: WP35-C4b

- **Unit:** C4b, potentials and their rules (C4's second half, after C4a's couplings and estimates).
- **Sequences run:** `potentials.rules` (`sequences/potentials.py`) and `two_potentials.both` (`sequences/two_potentials.py`), both from `tests/contract_examples/test_contract_potentials.py`, through `drive.py`; and the six runs of `fourth_run.py`, fourth-form rules on WP35-M6's application (`mitigations/proofs/fourth_app.py`, imported).
- **Commands:** `uv run --frozen --with grpcio-tools==1.86.1 --with grpcio==1.86.1 --with protobuf==7.37.1 python notes/mission-3/research/reuse/roundtrip/coverage/drive.py <sequence>`, and the same with `fourth_run.py` and no argument.
- **Runs:** Fri 01 Jan 2027, 04:25 to 04:26, on CometBFT v0.38.17 with one validator on 127.0.0.1.

`drive.py`'s lines are as in `matrix-C4a.md`: WP33's columns, then the kinds, short (`IR` improvement rule broken), and the estimate's change in each metric (m1 to m3, or P and Q). In `potentials.rules` the potentials are P = m1 + m2 and Q = 2 m2 + m3. `fourth_run.py` has no base column: `spec/` builds no fourth form and no batch's state (G-N2, `mitigations/fourth-form.md`, section 7), so that side is cannot run on every line. Its node column is compared with M6's application called in process, a block per group; a fourth-form row therefore passes on the engine, citing M6, and only its side-by-side with `spec/` cannot run. The rule is coefficient 0.5 and scale 2.0, so the bound is -1.0; `cut` changes the potential by minus the rate r (1 at the start); today's switches: *settle first* on unless a run says off, acting under the batch's state only (his ruling of 17:16 (4) standing; H15 in `notes/mission-3/design/whole-design-review.md`).

| Clause | What the calls show | Reached by | Status |
|---|---|---|---|
| C-P3.5 (three forms) | directional under P: -1 and a change of zero admitted (2, 3), +1 refused (4); under Q: +1 refused (5), -1 admitted (6); inform only admits a rising change and shows it (10); elementwise over P and Q admits when neither rises (2, 4) and refuses when either does (6, 7) | `potentials.rules` 2 to 10; `two_potentials.both` 2 to 7 | passes |
| C-P3.5 (fourth form) | -1.0 admitted (`zero` and `inside`, group 1), -0.75 refused (`inside` 3) and a change of zero refused (`zero` 3); *settle first* on holds the batch's second move until the first's receipt (`batch` 1, `batch_both` 1), off sends both (`batch_settle_off` 1); *judge in order* is not reached, since M6's application has no move with nothing to write | `fourth_run.py`: `batch`, `batch_both`, `batch_settle_off`, `zero`, `inside` | passes on the engine (M6); the side-by-side with `spec/` cannot run (G-N2) |
| C-K4.7 | a move is refused as improvement rule broken when its rule fails, the refusal naming the action whose one rule broke (4, 5, 8); inform only never refuses (10); zero admitted under directional (3) and refused under the fourth form (`zero` 3) | `potentials.rules` 3 to 10; `fourth_run.py` `zero` | passes for the three forms; the fourth form's part passes on the engine (M6), its side-by-side cannot run (G-N2); two rules on one action cannot run (C-K4.3) |
| C-K4.3 | an entry naming two rules for one action | none | cannot run: `spec/`'s `Action.rule` holds one rule; the contract allows several (his ruling of Thu 31 Dec 2026, 09:51, 7.1, reviewed at 11:32: `WP31-decisions.md` and `MISSION-3-decisions.md`, rows 09:51 and 11:32); `spec/` work for phase 4, his (WP35's non-goals: a `spec/` change is proposed text for his review); `spec/`'s assembly refusal of a rule outside the forms it builds is held by `test_a_rule_outside_the_three_forms_is_refused_at_assembly` (`tests/contract_examples/test_contract_potentials.py`), not a node call |
| C-K4.6 | one change, (0, 1, -2), is refused under `move` (P rises by 1) and admitted under `move_q` (Q unchanged): the rule is a fact of the action | `potentials.rules` 8, 9 | passes (action side; one actor plays, so the actor side is not shown) |
| C-P3.8 | the two potentials are weightings with nonnegative weights, nonnegative on every state reached; a move under both at once, with the potentials as the metrics, is admitted only if neither rises | `two_potentials.both` 2 to 7 | passes |
| C-B5.35 | under the batch's state the second move is judged again against the state the first left: at the first's receipt, -0.5 is stale (`batch` 2) and -1.5 is sent (`batch_both` 2); with *settle first* off both are judged against the batch's state and the change, -1.5, lies outside the claim (`batch_settle_off` 3); under the null each reads the previous index's state, so the second, judged before the first's receipt, is sent and the change, -1.5, exceeds the bounds' sum, -2.0: today's text is not violated, and its guarantee reaches no write on the engine (H15) | `fourth_run.py`: `batch`, `batch_both`, `batch_settle_off`, `null` | passes on the engine (M6, H15); the side-by-side with `spec/` cannot run (G-N2) |
| C-P4.13 | the batch's two requests read the state its signals left (both cut at r = 1, one block); under the null each reads the state the previous index left | `fourth_run.py`: `batch`, `batch_both`, `batch_settle_off`, `null` | passes on the engine (M6); the side-by-side with `spec/` cannot run (G-N2) |

## Findings

None. Every line of the two `drive.py` runs is the same on the node as on `spec/`, and every line of the six fourth-form runs is the same on the node as in process.

For the packet's phase 4 inputs, beside G-N2: C-K4.3's several rules on one action, which `spec/` does not yet build, though the contract allows them.

## The runs

`potentials.rules`, Fri 01 Jan 2027, 04:25:35 to 04:25:47, pasted whole; the last line is the exit status:

```text
sequence potentials.rules, game potentials
call                                | base (spec/)                             | node (CometBFT v0.38.17)
                                    | decision  refused by   move      n gauges | decision  refused by   move      n gauges |
start                               | admitted  -            applied   0      - | admitted  -            applied   0      - | same    block 2 seq 0
move 3 4 4                          | admitted  -            applied   1 -1,0,0 | admitted  -            applied   1 -1,0,0 | same    block 3 seq 1
move 4 3 4                          | admitted  -            applied   2 1,-1,0 | admitted  -            applied   2 1,-1,0 | same    block 4 seq 2
move 4 4 4                          | refused   move         -         3 IR 0,1,0 | refused   move         -         3 IR 0,1,0 | same    block 5 seq 3
move_q 4 3 5                        | refused   move_q       -         4 IR 0,0,1 | refused   move_q       -         4 IR 0,0,1 | same    block 6 seq 4
move_q 4 3 3                        | admitted  -            applied   5 0,0,-1 | admitted  -            applied   5 0,0,-1 | same    block 7 seq 5
set 4 4 4                           | admitted  -            applied   6      - | admitted  -            applied   6      - | same    block 8 seq 6
move 4 5 2                          | refused   move         -         7 IR 0,1,-2 | refused   move         -         7 IR 0,1,-2 | same    block 9 seq 7
move_q 4 5 2                        | admitted  -            applied   8 0,1,-2 | admitted  -            applied   8 0,1,-2 | same    block 10 seq 8
inform 5 6 3                        | admitted  -            applied   9  1,1,1 | admitted  -            applied   9  1,1,1 | same    block 11 seq 9

10 calls, 0 differ
exit status 0
```

`two_potentials.both`, Fri 01 Jan 2027, 04:25:47 to 04:25:56, pasted whole; the last line is the exit status:

```text
sequence two_potentials.both, game two potentials
call                                | base (spec/)                             | node (CometBFT v0.38.17)
                                    | decision  refused by   move      n gauges | decision  refused by   move      n gauges |
start                               | admitted  -            applied   0      - | admitted  -            applied   0      - | same    block 2 seq 0
move 3 4 4                          | admitted  -            applied   1   -1,0 | admitted  -            applied   1   -1,0 | same    block 3 seq 1
set 4 4 4                           | admitted  -            applied   2      - | admitted  -            applied   2      - | same    block 4 seq 2
move 3 3 4                          | admitted  -            applied   3  -2,-2 | admitted  -            applied   3  -2,-2 | same    block 5 seq 3
set 4 4 4                           | admitted  -            applied   4      - | admitted  -            applied   4      - | same    block 6 seq 4
move 4 5 2                          | refused   move         -         5 IR 1,0 | refused   move         -         5 IR 1,0 | same    block 7 seq 5
move 3 4 5                          | refused   move         -         6 IR -1,1 | refused   move         -         6 IR -1,1 | same    block 8 seq 6

7 calls, 0 differ
exit status 0
```

`fourth_run.py`, every run, Fri 01 Jan 2027, 04:25:56 to 04:26:23, pasted whole; the last line is the exit status:

```text
run batch
group                     | base (spec/)      | M6, in process                    | node
cut a 0.5, cut b 0.5      | cannot run (G-N2) | a sent, b waiting                 | a sent, b waiting                 | same
receipt a                 | cannot run (G-N2) | a applied, b stale; change -1     | a applied, b stale; change -1     | same

2 groups, 0 differ

run batch_both
group                     | base (spec/)      | M6, in process                    | node
cut a 1.5, cut b 1.5      | cannot run (G-N2) | a sent, b waiting                 | a sent, b waiting                 | same
receipt a                 | cannot run (G-N2) | a applied, b sent                 | a applied, b sent                 | same
receipt b                 | cannot run (G-N2) | a applied, b applied; change -2.5 | a applied, b applied; change -2.5 | same

3 groups, 0 differ

run batch_settle_off
group                     | base (spec/)      | M6, in process                    | node
cut a 0.5, cut b 0.5      | cannot run (G-N2) | a sent, b sent                    | a sent, b sent                    | same
receipt a                 | cannot run (G-N2) | a applied, b sent                 | a applied, b sent                 | same
receipt b                 | cannot run (G-N2) | a applied, b applied; change -1.5 | a applied, b applied; change -1.5 | same

3 groups, 0 differ

run null
group                     | base (spec/)      | M6, in process                    | node
cut a 0.5                 | cannot run (G-N2) | a sent                            | a sent                            | same
cut b 0.5                 | cannot run (G-N2) | a sent, b sent                    | a sent, b sent                    | same
receipt a                 | cannot run (G-N2) | a applied, b sent                 | a applied, b sent                 | same
receipt b                 | cannot run (G-N2) | a applied, b applied; change -1.5 | a applied, b applied; change -1.5 | same

4 groups, 0 differ

run zero
group                     | base (spec/)      | M6, in process                    | node
cut a 0                   | cannot run (G-N2) | a sent                            | a sent                            | same
receipt a                 | cannot run (G-N2) | a applied; change -1              | a applied; change -1              | same
cut b 0.5                 | cannot run (G-N2) | a applied, b refused; change -1   | a applied, b refused; change -1   | same

3 groups, 0 differ

run inside
group                     | base (spec/)      | M6, in process                    | node
cut a 0.75                | cannot run (G-N2) | a sent                            | a sent                            | same
receipt a                 | cannot run (G-N2) | a applied; change -1              | a applied; change -1              | same
cut b 0.5                 | cannot run (G-N2) | a applied, b refused; change -1   | a applied, b refused; change -1   | same

3 groups, 0 differ

exit status 0
```
