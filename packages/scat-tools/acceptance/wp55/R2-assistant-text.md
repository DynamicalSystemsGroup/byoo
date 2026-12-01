# WP55-R2: review of the assistant's text for synthesis (commit d7938ec, fixes 8184110)

Reviewer: fresh Sonnet reviewer. Verdict: PASS with five minor items; the three wording items were fixed and the
guide's result was read again by the PM through `scat guide synthesise` (the tests and the full suite ran on 8184110).

| Check | Result |
|---|---|
| Diff inside the blast zone; no attribution, path, name or plan talk; the skill's generated rules region unchanged; `sync_assistant.py --check` | yes |
| The four habits in the synthesise guide, read from the CLI and from the MCP server (instructions, `which_stage`, guide resource) | present, imperative, consistent |
| Habit 4 reads as a row the account already tells, never more detail or links | yes |
| Word counts of the six guides, counted as `tests/guides/test_guides.py` counts them; cap unchanged | 307, 203, 400, 399 (400 after the fixes), 345, 253 |
| The skill's "Possible duplicates and merging" and "At the end of a session": habits, `review` by node type, commit rule, clean means no errors | yes; consistent with A4, A8, A16, A21, A28, A29 |
| `look-for-duplicates` printed through the server; `review` with `node_type` and `recurrence` called on the case study at synthesise | works end to end |
| Sentences cut from the guide (a description cites only narratives the evidence named; link pages only when asked) | still stated in the skill and the rules text |
| Corrections 10, 12, 13 | met in the guides; the "Starts from" line is the contract's |
| Emulation (not a measure) of three requests with only the guide and the skill | led to the habits; one orphan sentence and one noun-like verb misled, both fixed |

Minor items: "Plan (merge, rename)" read as a heading; the "call before you report" sentence sat after the missed-row
sentence; "or two alike" was elliptical (all three fixed); the commit rule "never commits or pushes" appears only in
the skill (no new rule, by ruling); the synthesise guide has no headroom under its cap.
