# Facilitating claim type

!!! tip "Your next step"
    Decide which block you are in, what actually happens or what people only conjecture, and ask the questions for that block.

Every [narrative](narratives.md) claims something about the world: what could be checked, what is only conjectured, or a mix that has not been sorted. That is its claim type, and it is recorded on the page as `actual`, `hypothetical` or `unclassified`. As a heuristic it tells you what to ask and what to note, in a scenario or an architecture alike. It is also a filter: the analysis views can be limited to one value, so that what people only conjecture can be set apart from facts about the world that could be verified independently.

The mark is about whether what is told could be checked, not about the verb or the tense. Anything that exists or has happened, and that someone else could observe, is actual: a habit, a record, something in use now. Anything only imagined, proposed or hoped for is hypothetical. A narrative that has not been sorted either way is unclassified, which is also what a page without the field counts as.

| | Actual | Hypothetical |
|---|---|---|
| Scenarios | what people did, which a record or another witness could confirm | what people could do or would want to do |
| Architectures | a system that exists, or once did | a system that is proposed |

A narrative cannot be forced into these buckets, and nothing requires a value: the claim type gates no status. The two lenses guide the capture toward data that is easier to read.

## One at a time

People mix the two freely. Lead them to one at a time: accounts of what happens in one block, and what could happen in another. If the other comes up early, jot it on a scrap or the board, carry it to that block, and return to it then.

## What to ask in each

| Block | Ask | Note |
|---|---|---|
| Actual | "Tell us about a time when ..." "What happened next?" "Who else saw it?" | What was done, in order, what it let people do or stopped them doing, and what could confirm it. |
| Hypothetical | "What could happen if ...?" "What would you want it to do?" | What is hoped for, and the concern behind it, marked as not yet checkable. |

For a trial under way, the trial itself is actual, and what it is meant to achieve is hypothetical. Ask for each separately.

## Telling them apart

| Phrase | Claim type | Why |
|---|---|---|
| "We usually run out of drills by noon." | actual | The sheet could show it. |
| "People can see who has what on the sheet." | actual | Present tense, and anyone can look. |
| "We tried a spreadsheet once and dropped it." | actual | It happened, though it is no longer in use. |
| "What would happen if we lent drills overnight?" | hypothetical | A counterfactual cannot be checked. |
| "We are moving to a new sheet this month." | hypothetical | Intended, not yet in the world. |
| "The new app will replace the sheet." | hypothetical | Proposed. |
| "The sheet stays, and an app will sit on top of it." | unclassified | Part exists, part is proposed, and they hang together. |

Leave a narrative `unclassified` when it blurs the two and cannot be cleanly separated, for example "it never worked, so we hope the new one will". It is the honest record, not a failure. For an architecture it is the normal mark when one account describes what exists and what is proposed.

The coder sets the `claim_type` field when making the page: [Coding](coding.md).

## Where next

- [Facilitating scenarios](facilitate-scenarios.md)
- [Facilitating architectures](facilitate-architectures.md)
- [Narratives](narratives.md)
