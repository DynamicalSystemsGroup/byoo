# WP28-U18a: trace of the re-read of S3, S5, S8 and S7 against the contracts at the head

Each study is re-read against the contract clauses it cites, as they stand at `df47fcbdb` on `dev`, 1 Jan 2027, 00:22 (`git diff 47c866fd7 df47fcbdb -- notes/mission-2/architecture/contracts/`), as WP28-review G-1 and the unit's brief (`work-packages/briefs/wp28-u18-brief.txt`) ask. Each closing note is in the study, after the earlier one. No contract, `spec/`, glossary or weight is changed, and no option is dropped.

| Study | Clauses that changed and bear | Cells rescored | Totals before and after | Recommendation |
|---|---|---|---|---|
| S3 metrics (`notes/mission-3/design/trade-studies/metrics.md`) | C-P3.5 (fourth form, several rules, zero refused under it), with C-K4.3 and C-K4.7; C-B5.5 (no cell) | Criterion 4, M1 5 to 4, M2 5 to 4 | M1 4.70 to 4.55, M2 4.65 to 4.50; lead 0.05 as before | Stands (M1); no flip |
| S5 ledger (`ledger.md`) | C-B3.8 and C-B5.16 (a head per chain kept by the base); C-B3.13 (a retry resends the entry as written); C-B3.9, C-B3.18, C-B3.4, C-B3.14 and item (b) (no cell) | Criterion 1, A 4 to 5, B 4 to 5; criterion 4, A 5 to 4, B 4 to 3, C 4 to 3 | A 4.35 to 4.40, B 4.05 to 4.10, C 3.45 to 3.30; lead 0.30 as before | Stands (A); no flip |
| S8 sensor (`sensor.md`) | C-B1.5 and C-P1.9 (several sensors, each reading held apart); C-P1.13, C-K2.3, C-B1.16 (no cell) | Criterion 2, A 5 to 4 | A 4.48 to 4.36; others unchanged | Stands (A); no flip |
| S7 the coupling slot (`coupling-slot.md`) | C-K7 (new, Version 0.4), C-K7.1 to C-K7.8; C-B2.5 | T3 and T5 dropped (R-2), weights spread in proportion (80/3, 20, 80/3, 40/3, 40/3); A's T1 3 to 4, A's T2 2 to 4 | A 3.25 to 4.53, B 4.25 to 4.00, C 4.20 to 4.27, D 4.05 to 3.73, E 2.75 to 2.67, F 2.05 to 1.73 | Changes from B or C to A, by the ACE's option (a), `work-packages/WP28-decisions.md`, 1 Jan 2027, 00:23 |

## S7: re-cut after the ACE's call (a)

The first commit held S7 and reported it, because C-K7's Interface says the base composes nothing and leaves out a text form and the comparison of results. The ACE chose option (a) (`work-packages/WP28-decisions.md`, 1 Jan 2027, 00:23): T3 and T5 are dropped under R-2, their weight spread over the rest in proportion and written exactly, A's T1 and T2 rescored on C-K7, the old tables kept as the record at the end of the study, and A recommended (callables over declared facts with declared schemas). Sweeps at seed 4: only T1 flips the leader, above 42.11, to C; at T4 weight 0 A, B, C and D tie. Random weights (20,000 draws): A 87.2%, C 12.8%. Cell shifts: A 57.3%, C 30.9%, B 9.7%, D 2.1%. Kept at their weights with A's cells rescored, B would still lead (4.25 against A 3.75); the drop is the decision. A text form in the base reopens as a new decision.

## Text fixes after the fresh review (no cell moves)

In `ledger.md`, criterion 1, column C: the id fault no longer applies (C-B3.13), and the 3 rests on the scalar-only extensions, the single `time` and the mapping. In criterion 6, A's and B's cells no longer say the spec cell is 2 with old totals, and A's "to be fixed by name (finding 1)" now says item (b) names the lists. In `metrics.md`, the C-K4 line says C-K4.4 to C-K4.6 and C-K4.8 changed and bear on no cell.

## S7 after the fresh review (no cell value changes)

The study now states that with the drop alone C leads at 4.27 and A totals 3.87 (T1 alone gives A 4.13, T2 alone 4.27, a tie), and that A leads only with both rescores; the recommendation rests on conformance to C-K7 (a text form is not here; A is the one option it admits), and A's T2 cell says its move rests on C-K7.4 to C-K7.6 asking what A's definition already holds, scored as a design. The T4 sweep tie is A, B, C and D at 4.36, and C's T4 raised by one ties at 4.53 (`work-packages/WP28-decisions.md`, 1 Jan 2027, 00:34).
