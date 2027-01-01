# WP28-U18a: trace of the re-read of S3, S5, S8 and S7 against the contracts at the head

Each study is re-read against the contract clauses it cites, as they stand at `df47fcbdb` on `dev`, 1 Jan 2027, 00:22 (`git diff 47c866fd7 df47fcbdb -- notes/mission-2/architecture/contracts/`), as WP28-review G-1 and the unit's brief (`work-packages/briefs/wp28-u18-brief.txt`) ask. Each closing note is in the study, after the earlier one. No contract, `spec/`, glossary or weight is changed, and no option is dropped.

| Study | Clauses that changed and bear | Cells rescored | Totals before and after | Recommendation |
|---|---|---|---|---|
| S3 metrics (`notes/mission-3/design/trade-studies/metrics.md`) | C-P3.5 (fourth form, several rules, zero refused under it), with C-K4.3 and C-K4.7; C-B5.5 (no cell) | Criterion 4, M1 5 to 4, M2 5 to 4 | M1 4.70 to 4.55, M2 4.65 to 4.50; lead 0.05 as before | Stands (M1); no flip |
| S5 ledger (`ledger.md`) | C-B3.8 and C-B5.16 (a head per chain kept by the base); C-B3.13 (a retry resends the entry as written); C-B3.9, C-B3.18, C-B3.4, C-B3.14 and item (b) (no cell) | Criterion 1, A 4 to 5, B 4 to 5; criterion 4, A 5 to 4, B 4 to 3, C 4 to 3 | A 4.35 to 4.40, B 4.05 to 4.10, C 3.45 to 3.30; lead 0.30 as before | Stands (A); no flip |
| S8 sensor (`sensor.md`) | C-B1.5 and C-P1.9 (several sensors, each reading held apart); C-P1.13, C-K2.3, C-B1.16 (no cell) | Criterion 2, A 5 to 4 | A 4.48 to 4.36; others unchanged | Stands (A); no flip |
| S7 the coupling slot (`coupling-slot.md`) | C-K7 (new, Version 0.4), C-K7.1 to C-K7.8; C-B2.5 | Not written: see below | Not written | Reported to the PM before writing |

## S7: stopped before writing

C-K7 answers S7's own finding (the slot had no contract), and it bears on the study's substance. Its Interface says the base composes nothing, the answer being the coupling's, and that a coupling written as text and the comparison of two couplings' results are not here (request 6, 6.7 (c), not ruled in). S7's recommendation is a three-valued evaluator in the base (strong Kleene), over declared facts, with a text form parsed to a tree (B or C). Its criteria T1 (composition of each connective), T3 (text walked by the base) and T5 (equivalence and a glass-box rendering) describe what the contract leaves out. Option A, callables over declared facts with schemas, is the contract's shape (C-K7.1 to C-K7.6).

Cell-only rescoring, weights as stated: A's T2 from 2 to 4 (C-K7.4 to C-K7.6 ask the wrapper A names) and T1 from 3 to 4 or 5 (C-K7.3: an unknown fact is given as cannot be determined, and a cannot-be-determined answer is never read as true or false, as `Undetermined.__bool__` holds). A becomes 3.75 or 3.95; B stays 4.25, C 4.20, D 4.05. The totals do not flip. With T3 and T5 set to weight 0 (a sensitivity, not a rescoring; the contract leaves both out), A 4.80 (or 4.53) against C 4.27, B 4.00: A leads. So the recommendation's text (an evaluator and a text form in the base) does not match the ruled contract, though no score at the stated weights flips. That is a call for the ACE, and nothing of S7 is written here.
