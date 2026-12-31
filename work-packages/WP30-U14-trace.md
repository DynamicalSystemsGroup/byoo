# WP30-U14: trace of WP30's closing records

The closing records of WP30 (`work-packages/WP30-scope-of-work.md`, D-5 and the acceptance record's inputs), on branch WP30-U14 from `dev` at `a002dd89d`, with WP30-U13 merged at `f94c67e92` and his eighth sitting recorded at `7ed1c15ca`. Brief: `work-packages/briefs/wp30-u14-brief.txt`. Drafted by WP30-U14 on Thu 31 Dec 2026 at 18:35. Two Versions move: C-P4 0.6 to 0.7 (first commit, `482ce495b`) and C-B5 0.16 to 0.17 (second commit, items 6 and 7, added at PM14's request). Nothing under `spec/`, `tests/` or `scripts/` is touched. No private source was opened.

## What each item changed

| Item | File | Change | Basis |
|---|---|---|---|
| 1 | `notes/mission-3/design/requests/8-sequencing.md` | One added `**Ruled**` row in the header table, in request 1's form: for 8.1 to 8.6, the sixth sitting's Q1 to Q3 and the seventh sitting's five points, the sitting and time of his words, the option chosen in a synthesis, and the clauses that carry it, by id, with each contract's Version on `dev` after this unit (C-B1 0.7, C-B2 0.7, C-B3 0.10, C-B5 0.17, C-K4 0.5, C-K5 0.3, C-K6 0.3, C-K7 0.4, C-P1 0.7, C-P3 0.6, C-P4 0.7). It names the four texts he approved as written (`e3ef5c452` at 12:58, `77e8cf69f` at 15:47, WP30-join `01e7cfb7c` at 17:16, WP30-U13 `4081dd6f8` at 18:23) and says the batch boundary is a low-level call, not a ruling. No sent line changes | `MISSION-3-decisions.md` and `WP30-decisions.md`, 31 Dec 2026: 12:58, 14:46, 15:00, 15:47, 17:16, 18:23; the ACE's reading at 17:41 (WP30-decisions only), named as his; each contract's revision lines |
| 2 | `notes/mission-2/architecture/contracts/parts.md` | C-P4.8: one sentence (at a criterion's instant the close comes first, which is the machinery's and not declared), a trace entry and two test forms; Version 0.6 to 0.7; a revision line marked a low-level call (17:17) | WP30-decisions, 18:33 (added by this unit); MISSION-3-decisions, 17:17; `notes/mission-3/research/reuse/discrete-event.md` |
| 2 | `notes/mission-3/design/sequencing.md` | E-4: the same sentence, the Tag line's machinery list, and the Rests on entry | as above |
| 2 | `notes/mission-3/design/README.md` | Contracts table: C-P4 at 0.7 | `tests/scripts/test_trade_studies.py` reads it against the contract |
| 2 | `work-packages/WP30-decisions.md` | The row at 18:33 records the call | the brief; MISSION-3-decisions, 17:59 (the sending row that names the default) |
| 3 | `notes/mission-3/design/README.md` | D-5 checked; changes listed below | WP30 D-5, R-6 |
| 4 | `work-packages/WP30-progress.md` | A closing line for U10 to U14 with hashes | `git log` on `dev`; the board's gate rows |
| 5 | this file | The trace | |

## D-5: what the check found and changed

The eleven folded findings (6.2 to 6.6, 6.8 to 6.13) each have a Findings row whose Ruling cell points to WP30. Batches row 8 is right: the fifth sitting, sent at `e3ef5c452` (MISSION-3-decisions, 11:54, a row whose title says sent), six questions, no notice. Changed:

- S8 F1 (6.8) and S10 F1 (6.11) still read "request 8, 8.2" and "request 8, 8.3", as if open. Both were settled by text he approved in the sixth sitting (15:47). Each now says so, with its clauses (C-P1.9, C-B1.5, C-B5.34; C-B2.6, C-P4.11, C-B5.30), and keeps "after request 8" with its sorting time. S10 F1 also names the bound on an execute's job, approved in the eighth sitting.
- S5 F3, S5 F4, S12 F1 and V1 read "the text for his sixth sitting". For S5 F3, S5 F4 and V1 the text answered the sixth sitting's rulings but was sent and approved in the seventh. For S12 F1, 8.4's text was approved in the sixth sitting and Q1's in the seventh. Each cell now names the ruling the text answers and the sitting that approved it. S5 F4 and S12 F1 also name what the eighth sitting approved (the link of an event with no index; a coupled guard's kept answer). The clauses are unchanged.
- The Findings preamble said a cell names "the question of request 8 that puts it" for an open finding. Since none is open, it now asks for the approving sitting where it came after the fifth, and the request 8 question that put it where there was one.
- The Batches prose gains one sentence: every question of batch 8 is ruled, with the times, the four approvals and a pointer to the Ruled row.

The five findings settled by WP30's first text (S2 F1, S4 F2, S5 F1 remainder, S9 F1, S9 F2) already read "settled in WP30's text" with their clauses, and are left as they are. The section "The sittings" describes the plan for the twenty items' two sittings. It is accurate for them and is not D-5's, so it is left.

## The batch boundary: what `spec/` decides, and the calls made in writing

`spec/` has no batch, pool or closing criterion (`grep -rni "batch\|grace" spec/` finds only unrelated physical and logical names), so it does not decide the instant. The call is written as the brief asks, and nothing under `spec/` changes.

Calls made in writing. Each is a preferred default under MISSION-3-decisions 17:17, open to revision with a reason here:

1. **The close comes first, stated once for both clocks.** The brief names two cases: an item arriving at the instant a time criterion is met, and an item whose source instant equals the boundary. A source-time batch also closes on the base's clock, once the boundary's grace has passed, and the same edge arises there. The text states one rule, the DEVS default with the internal transition first: an item arriving at the instant a batch closes on the base's clock is not in that batch. For a time criterion this is the brief's first case, so the item goes in the next batch. For a grace that passes, an item whose source instant falls in the closed batch is late, and it meets C-P4.9's late rule as written: refused at entry, or taken into the open batch, which is the next batch. So the brief's "next batch" holds wherever the declared late rule admits the item, and no new meaning is added. The source-time half of the brief (source instant equal to the boundary) is the half-open reading of a boundary, and is stated as written.
2. **Machinery, not a declaration.** C-P4.7 says the base fixes no ordering, sizing or timing rule of its own. The sentence is tagged as the machinery's reading of a declared criterion, not a further rule a game declares, which keeps C-P4.7 true. E-4's Tag line lists it with the machinery.
3. **C-P4.8 and E-4 only.** C-B5.31 applies C-P4.8 and is unchanged, as the brief limits the text to C-P4.8 and E-4. C-B5.31 reads C-P4.8's criterion, which now includes the instant. Only C-P4's Version moves.
4. **Citation.** WP32's recommendation is not on `dev` at `a002dd89d`, so the records cite the reuse spike's discrete-event record (`notes/mission-3/research/reuse/discrete-event.md`, PythonPDEVS's `confTransition` and xDEVS's `δcon`) and `work-packages/WP32-U2-trace.md`, both on `dev`.
5. **The decisions row's time** (18:33) comes from `TZ=America/New_York date`, and the progress line's (18:35) likewise.

## The progress line

`WP30-progress.md` has lines only up to U3a (09:58). The brief asks for a closing line for U10 to U14. The line written covers those units with their first and last commits, the join's and U13's sent heads and merges, and the gates. U3b to U9, and the pack, have no progress line. Their records are the board's rows, the decisions file (11:54 to 16:34) and their traces. This unit does not reconstruct them. The gap is reported to PM14.

## Item 6: the read at a job's bound (WP32-U6's delta review, relayed by PM14)

The finding: C-B5.37's test form and E-12 said that at the bound on an execute's job, the actor's read under the identity returns cannot be determined. Under C-B2.6 and C-B5.34, byoo enters that cannot be determined as a signal at its own index. It is held only once it clears there, and under the null a lone signal waits for the next request to close its batch (C-B5.31). The fix aligns the text with the clauses he approved. It is a low-level correction under MISSION-3-decisions 17:17, not a change of meaning.

| Place | Change | Trace cell |
|---|---|---|
| C-B5.37, invariant | "which the actor's read then returns" becomes: held under the identity once it clears at its index (C-B5.31, C-B5.34), the read returning it from then on and no answer before | added: WP32-U6's delta review, 17:17, this trace |
| C-B5.37, test form | Under the null, after the bound the read returns no answer until a request closes the batch holding the entered signal, and returns cannot be determined once it clears; a late stub leaves the read unchanged | as above |
| C-B5.34, test form | "at the bound on the job, cannot be determined takes its own index" becomes: entered at the bound, it takes its own index when its batch closes (C-B5.31) and is held from that index. The invariant already says "a signal at its own index, held as an answer would be", which is exact, and is unchanged | added |
| C-B5.36, test form | Readable under the identity "from its index (C-B5.34)" within the span. The invariant (kept with its identity) is exact and unchanged | added |
| E-12, `notes/mission-3/design/sequencing.md` | "which that read then returns" becomes: which that read returns once it clears at its own index (E-4, E-7; C-B5.31, C-B5.34), holding no answer before | E-12 names C-B5.31 and C-B5.34 |
| C-B5, Version and revision line | 0.16 to 0.17, a low-level correction (17:17), on WP32-U6's delta review | |
| `notes/mission-3/design/README.md`, request 8's Ruled row | C-B5 at 0.17 | |

Checked and left: E-7 ("a signal held the same way" holds it at its index, which is exact); C-B5's Interface (*C-B5 sequencing*: "byoo enters cannot be determined as its answer"); C-B2.6, its invariant and its test form ("enters", with nothing about the read). None of these claims the read before the signal clears, so C-B2's Version does not move.

## Item 7: the progress lines for U3b to U9 and the pack

Ten lines were added to `work-packages/WP30-progress.md` between U3a's line (09:58) and the closing line, so the table stays in time order. Each one is taken from the board's rows, the decisions rows (11:33, 11:54, 12:58, 14:46, 15:00, 15:02, 15:14, 15:20, 15:27, 15:36, 15:47) and the units' commits and traces, and invents nothing. Where no record gives a time, the Time cell is the commit's time and says so. Every cited hash is an ancestor of `a002dd89d`.

## Checks

Run in this worktree before the commit: `tests/scripts/test_design_record.py`, `tests/scripts/test_trade_studies.py`, `tests/scripts/test_record_pointers.py`, `tests/scripts/test_glossary_rulings.py`, `docs/vocabulary/crosswalk/build.py --check`, `ruff format --check .` and the prose vocabulary check (`scripts/check_vocabulary.py` with the prose terms and allow list). All passed: the four test files with 230 passed, the crosswalk check, ruff (348 files already formatted) and the vocabulary check (no listed word).
