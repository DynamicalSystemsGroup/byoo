# WP30-U15: trace of G-1 fixed forward

G-1 of WP30's acceptance review (at `bf57154af`), fixed forward on branch WP30-U15 from `dev` at `93bc12505`. Brief: `work-packages/briefs/wp30-u15-brief.txt`. The call is the ACE's (WP30-decisions, 19:26), a low-level call under MISSION-3-decisions, 17:17. Drafted by WP30-U15 on Thu 31 Dec 2026 at 19:29. Two Versions move: C-B5 0.17 to 0.18 and C-P4 0.7 to 0.8. Nothing under `spec/`, `tests/` or `scripts/` is touched. No private source was opened.

**For his review of the whole design.** The cannot be determined that byoo enters at an execute job's bound now closes the batch that holds it, under the null and under any criterion. So a stuck job's actor reads it at its index, without waiting on later traffic. This serves the purpose he gave option (a) at 18:23, as the ACE's row at 19:26 names it.

## The problem

U14 aligned the text: the entry at the bound is a signal at its own index, held only once it clears there. Under the null a batch closes only at a request (C-B5.31). So with no later traffic the entry never cleared, and the actor never read that the job had failed or run out.

## What each clause changed

| Clause | Change | Basis |
|---|---|---|
| C-B5.37, invariant | The entry at the bound closes the batch that holds it at once (C-B5.31), so it clears at its own index without waiting on a later item. U14's "held under the identity once it clears there" and "no answer before" are kept | the ACE, WP30-decisions 19:26 |
| C-B5.37, test form | Under the null, with no later item: the read returns no answer before the bound. At the bound cannot be determined enters, closes its batch and clears at its index, and the next read returns it. The same under a count criterion not yet met. An item arriving at the instant of the bound falls in the next batch (C-P4.8). This replaces U14's "returns no answer until a request closes the batch" | as above |
| C-B5.31, invariant and test form | One sentence: under the null and under any declared criterion, the entry at a job's bound also closes the batch that holds it, as a time criterion would. The test form gains the null and count-of-three cases. See call 1 | as above |
| C-P4.8, invariant and test form | One sentence: besides the declared criterion and the null, a batch holding that entry closes at it. This is the machinery's and not declared. The entry is in the batch it closes, and, the close coming first, an item arriving at that instant is not. The test form gains the same two cases | as above; C-P4.8's close-first edge (U14) |
| E-4, `notes/mission-3/design/sequencing.md` | The same sentence in the design's words, after the list of what closes a batch. The Tag line's machinery list gains "the close at a job's bound" | as above |
| E-12, same file | The entry's close (E-4) is added, so the entry clears at its own index without waiting on a later item and the read returns it from then on. "No answer before" is kept. The citation list names the ACE's call of 19:26 | as above |
| C-B5 and C-P4 Versions | 0.17 to 0.18 and 0.7 to 0.8, each with a revision line marked a low-level call (17:17), the ACE's, WP30-decisions 19:26, fixing G-1, named for his review of the whole design | |
| `notes/mission-3/design/README.md`, contracts table; `requests/8-sequencing.md`, the Ruled row | C-B5 at 0.18 and C-P4 at 0.8. `tests/scripts/test_trade_studies.py` reads the table against each contract's Version. The Ruled row cites each contract's Version on `dev` | U14's trace, item 1 |
| `work-packages/WP30-progress.md` | One line for U15 | |

## Calls made in writing

Each call is a preferred default under MISSION-3-decisions 17:17, open to revision with a reason here.

1. **C-B5.31 gains the exception.** Its null sentence, with its test form ("a receipt alone waits for the next request"), reads as if only requests close a batch, and its first sentence reads as if only the declared criterion does. So the exception is added there in the brief's words, as a new sentence. The null sentence and the test form are left as they are, since both remain true for a receipt.
2. **C-B5.34, C-B5.36 and C-B2.6 are left.** C-B5.34 says the entry "takes its own index when its batch closes (C-B5.31)" and is held from that index. C-B5.36 says it is readable "from its index". C-B2.6 says only that byoo enters it. None of them claims who closes the batch, so none contradicts the close, and C-B2's Version does not move.
3. **C-P4.7 is left.** The close is the machinery's response to a bound that C-B2.6 already provides. It is not an ordering, sizing or timing rule that a ledger slot declares. C-P4.7's list of the null's behaviour does not say that only requests close, so it stays true.
4. **The close-first edge applies.** The entry is made on the base's clock at the bound, so C-P4.8's edge holds. The entry is in the batch it closes, as the item that meets a count is, and an item arriving at that instant falls in the next batch.
5. **Under a source-time criterion.** The close at the bound makes later items of that window late. They meet C-P4.9's late rule, as after any close, so nothing is added for them.
6. **Attribution.** The call is attributed to the ACE (WP30-decisions, 19:26). No words of his are quoted outside the decisions files.

## Checks

Run in this worktree before the commit: `tests/scripts/test_design_record.py`, `test_trade_studies.py`, `test_record_pointers.py`, `test_glossary_rulings.py` and `test_research_record.py`; `docs/vocabulary/crosswalk/build.py --check`; `ruff format --check .`; and the prose vocabulary check (`scripts/check_vocabulary.py --terms scripts/vocabulary-prose-terms.txt --allow scripts/vocabulary-prose-allow.txt`). The results are in the commit's report.
