# WP28-U18b trace

Unit WP28-U18b (brief: `work-packages/briefs/wp28-u18-brief.txt`), the re-read of S9 (`notes/mission-3/design/trade-studies/actuator.md`), S10 (`oracle.md`) and S12 (`mcp-cli-adapter.md`) against the contracts at head `df47fcbdb`, from `47c866fd7`.

## Method

`git diff 47c866fd7 df47fcbdb -- notes/mission-2/architecture/contracts/` read clause by clause for each clause a study cites, the old and the new text set side by side; `spec/` read at the head for the symbols the cells name. Each cell resting on a changed clause was judged against the new text. The adoption of CometBFT was not weighed for S9 and S12 (their re-read waits for the round trip, U18c).

## Verdicts

| Study | Changed clauses that bear | Verdict |
|---|---|---|
| S9 actuator | C-B5.26 (actor and case), C-B5.16 (span, answers, heads; C-P4.12), C-B5.27 with C-B5.28, C-B5.34 (receipt a signal), C-B1.15 (new: the actuation's player, instants, key); wording in C-B5.14, C-B5.25 | No cell moves; totals, sweeps and draws stand; B stands. Findings 1 and 2 answered by C-P4.12 and C-B1.15; Finding 4 grows |
| S10 oracle | C-B2.6 (the bound stated), C-B2.5 (a coupling's failures), C-B5.10, point 14 (a listing runs no estimate) | No cell moves; A stands. Finding 1 answered by C-B2.6 with a difference (the custodian's bound, a game's shorter one) |
| S12 adapter | C-B5.22 (a tool is an action in a case; a fetch calls no oracle), C-B5.3, C-B5.4, C-B5.5, C-B5.10 (cited only for the gating, S4's; no cell rests on it), point 14 | No cell moves; D stands. F1 answered; two rows of the physical-choices table superseded, left with the note |

## Checks kept as sensitivities, not as rescores

- S9: A, B and C each docked one point (the spec's actor handling in `decide` and its actuation fields lag the contract): on criterion 2 (0.15) B 4.20, A 3.80, C 2.95; on criterion 3 (0.20) B 4.15, A 3.75, C 2.90. B raised to 5 on criterion 4: 4.55. Leader unchanged.
- S10: A and C raised to 5 and F lowered to 4 on criterion 6 (C-B2.6 asks for a wait that ends and a discarded late answer, not the server's cancellation): A 4.62, C 4.08, F 3.18. Leader unchanged.
- S12: none needed; no cell rests on a changed clause in a way that differs between options.

No private source opened.

## Later fix

S9 Recommendation sentence reworded from "spent per case" to "spent per actor and case" (C-B5.26); the spec lag is named in the S9 note; the Alternatives row for A, which describes `spec/` as it stands, is left. No cell moves.
