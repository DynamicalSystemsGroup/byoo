# UA-M dispositions

The chief engineer's own test (UA-M), 30 November 2026, on the chat path: SCATLAB on his machine, a chat assistant
connected to it, Obsidian, GitHub Desktop and the docs site. One private vault, six narratives, every stage from plan
to report. The checklist is `ua-m-checklist.md`. He ruled on the findings as a set (log D-281); the ACE's calls on how each is fixed are in D-282.

Disposition is one of: fix before release (major); fix before release (minor, wording); issue (after v0.1); accepted
with a reason.

## Fix before release, major

| Finding | Disposition |
|---|---|
| The assistant reported a tool result for a call it had not made | Fixed: rule A29, the call is made first and its result copied (WP54, D-279, D-280) |
| The synthesise stage offered no view across narratives (edge table, layered, trace, fingerprint), and no drawing; each needed a move to the code stage and back | Fix: WP55 |
| `review` output was cut off in a chat and could not be narrowed | Fix: WP55 |
| Synthesis had no guidance of its own: re-read each narrative against the consolidated set, expect a node to recur, say what a merge would blend, go back to code for missed rows | Fix: WP55 |
| The docs' check that a tag pins a commit fails for a tag made in GitHub Desktop, which is annotated | Fix: WP55 |

## Fix before release, minor

| Finding | Disposition |
|---|---|
| A page that says a command draws a picture should show one | Fix: WP55 |
| No guidance on when to commit; work piled up uncommitted | Fix: WP55, as SHOULD rules in the docs and the skill |
| Chat-path setup steps differed from the screens (machine rename, connect wait, button labels, saved-agent switches, starting a chat with the agent) | Fix: WP55 |
| Replies were slow and long when the ask was broad | Fix: WP55, how to ask: a narrow source and a stated output shape |
| A finished reply still showed as running; a queued message was never sent | Fix: WP55, the vault is the record; reload |
| Applying a merge or rename, and writing a picture file, needed a terminal | Fix: WP55, the docs say so; closing the gap is issue 29 |
| GitHub Desktop: one file per commit, changes shown only after refocus, a pending stage move shown as a change, how to tag | Fix: WP55 |
| A stage's detect condition read as a gate; it only advises | Fix: WP55 |
| A picture-only result gave the assistant nothing to read | Fix: WP55, ask for the picture with its table; the defect is issue 20 |
| A scenario's fingerprint table lists a technology column and the drawing does not | Fix: WP55 |
| "The coder's statement" is named and nowhere defined | Fix: WP55 |
| The assistant treated warnings as blocking a clean check | Fix: WP55 |

## Issues, after v0.1

| Finding | Issue |
|---|---|
| A layer between narrative-coded nodes and synthesised nodes; the cost of consolidating by merge and rename; page text that restates edges goes stale | 21 |
| A picture-only view result reads as empty to the assistant | 20 |
| Narrow git commands in the chat server | 23 |
| A node name reused across narratives silently shares one node | 24 |
| The evidence view returns no paragraphs when the accounts carry no links; the form of a narrative page is not visible once the example is removed | 25 |
| Recurrence marks every stakeholder a singleton | 26 |
| How to unbundle a product or infrastructure that an account names as one item: an open design area (D-286) | 27 |
| Assistant replies: raw field names, claims wider than the view, one-word summaries, a status read and change out of order | 28 |
| Applying a merge or rename, and writing a picture file, from the chat | 29 |

## Accepted

| Finding | Reason |
|---|---|
| Draft narratives entered synthesis | By design: the condition advises, and he chose to keep them at draft |
| The layered picture was unreadable before consolidation | It is readable after; the density was the uncoded state, not the drawing |
| Stakeholder pages over the cap, and the cap warning reading as a defect | His choice; the warning already says a cap is a planning figure (D-282) |

## What his test did not cover

- Checklist steps A3 and A4, and Claude as the assistant (B2), were not exercised by him.
- No narrative was set to `done`; the report stage's lock was exercised on draft pages.
- The coder's statement was not written.
- All assistant work was on one model on one platform. The A29 rerun was on other models.

## Gaps recorded after the ruling of 1 December (D-283)

Found while the fixes were made and swept. Each is documented and not fixed; none holds the release.

| Gap | Where |
|---|---|
| A sentence calls a check clean and "no problems" beside a warning that would print | `docs/getting-started.md`, the first check |
| The chat-path test plan and walkthrough still start a chat "from the saved agent" and tag through the website's Releases page; the chat-path page now selects the agent in each new chat and tags in GitHub Desktop | `acceptance/chat-path/plan.md`, `acceptance/walkthrough-chat.md` |
| The walkthrough says "no terminal" from its fifth journey on; a merge, a rename and a picture file need Terminal (issue 29) | `acceptance/walkthrough-chat.md` |
| The report stage guide's `docs:` line points at the coding page | `src/scat_tools/guides/report.md` |
| The CLI reference says a drawing's nodes are in order of name; the analysis page says they are ordered to reduce crossings | `docs/reference/cli.md`, `docs/analysis.md` |
| The "Starts from:" line for synthesise reads close to a gate; it is a label and blocks nothing | `contracts/lifecycle.md` |
| The code and synthesise stage guides are at the 400-word cap exactly; a later edit must cut words | `src/scat_tools/guides/` |
| At phone width the node labels in the example pictures are very small; the picture opens full size | `docs/assets/` |
| The chat-path page grew by about 500 words | `docs/chat-path.md` |
| The Claude worked example was not rechecked against Claude's screens | `docs/chat-path.md` |
| The invented-results failure appeared late in one long chat; the rerun on that model was in new chats | `acceptance/chat-path/wp54-unmade-call-rerun.md` |
| The assistant gave a count one too high when asked only for a number; listed by name the items were right (issue 28) | the chat path |
| Tailscale and GitHub Desktop labels are as recorded on 30 November and were not rechecked on screen | `docs/chat-path.md` |
