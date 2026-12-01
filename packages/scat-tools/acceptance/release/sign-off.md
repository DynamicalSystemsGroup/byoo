# v0.1 sign-off

One page for the chief engineer. His merge of the two release pull requests is the acceptance (D-253). This page says
what is in the candidate, what the evidence shows, what is known to be weak, and what was left for later.

## The candidate

| | |
|---|---|
| Tools | `dev` at 9f43a30, pull request 19 into `main` |
| Template | `dev` at 5033afe, which pins tools e6a6647, pull request 2 into `main` |
| Evidence | `acceptance/release/evidence.md` (R-1 to R-23) |
| His own test | `acceptance/ua-m-checklist.md`, `acceptance/ua-m-dispositions.md` (D-281) |
| Since his test | WP54 (rule A29), WP55 (the fixes he ruled in), D-281 to D-284 |

## What the evidence shows

- **Requirements.** 22 of 23 are met on the evidence. R-15 (the music-note logo and one aside on improvisation, plain
  words everywhere else) is his judgement alone and is his to make with the merge.
- **Checks.** The full suite on the candidate: 5,364 passed, 26 skipped. Lint, format, the lock check and the strict docs build are clean. CI is green on the tools and
  on the template, whose CI runs the analysis notebook top to bottom.
- **His test.** Every stage from plan to report was run on the chat path on a real project of his own: six narratives,
  four layers consolidated, views drawn, a report written, the work committed and tagged through GitHub Desktop.
- **What he ruled to fix first is fixed.** The assistant makes a call before it reports one (A29). The synthesise
  stage offers the views across narratives and their drawings. `review` can be narrowed. Synthesis has guidance of its
  own. The tag check holds for a tag made in GitHub Desktop. The chat-path pages follow the screens.
- **The failing case was rerun on the model that failed**, with the server built from `dev`: five new chats, five
  matches against the server's log and the vault.

## Known weaknesses

Each is stated so that the merge is made knowing it. None is hidden by a passing test.

| Weakness | Where it is recorded |
|---|---|
| On the chat path, applying a merge or a rename and writing a picture file need a command in Terminal. MISSION G14 says the chat path needs no terminal. The docs say so plainly. | Issue 29; D-282 point 8 |
| The invented-results failure appeared late in one long chat. The rerun on that model was in new chats; a chat carrying hours of work was not rerun. | `acceptance/chat-path/wp54-unmade-call-rerun.md` |
| All of his assistant work was on one model on one platform. Claude as the assistant on the chat path (B2) was not exercised by him; the tester runs covered it. | `acceptance/ua-m-dispositions.md` |
| Checklist steps A3 and A4 (set up from the website; coding in Obsidian alone) were not exercised by him. R-19 and R-21 are met on the docs tests and the ACE's walk. | `acceptance/ua-m-dispositions.md` |
| No narrative was set to `done` in his test; the report stage was exercised on draft pages. | `acceptance/ua-m-dispositions.md` |
| Consolidating by merge and rename is costly, and page text that restates edges goes stale. A layer between narrative-coded and synthesised nodes is the v0.2 question. | Issue 21 |
| The assistant's replies: a count one too high when asked only for a number, raw field names, a claim wider than its view. | Issue 28 |
| Tailscale and GitHub Desktop labels in the chat-path page are as recorded on 30 November; the chat app's saved-agent steps were rechecked on 1 December. | D-284 |
| The acceptance walkthrough and test plan for the chat path describe the earlier way of starting a chat and of tagging. They are test kit, not docs. | `acceptance/ua-m-dispositions.md`, D-283 |
| The weaknesses listed on the UA-M checklist before his test (the testers' evidence form, SCATLAB's key handling, the noisy candidates list, the slow first stage move) stand as they were. | `acceptance/ua-m-checklist.md` |

## Left for after v0.1

Ruled as issues by the chief engineer (D-281) or recorded as gaps under D-283. None holds the release.

| Issue | What |
|---|---|
| 20 | A picture-only view result reads as empty to the assistant |
| 21 | A layer between narrative-coded nodes and synthesised nodes |
| 23 | Narrow git commands in the chat server |
| 24 | A node name reused across narratives silently shares one node |
| 25 | The evidence view returns no paragraphs when the accounts carry no links |
| 26 | Recurrence marks every stakeholder a singleton |
| 27 | How to unbundle a product or infrastructure that an account names as one item. An open design area, not a tooling gap (D-286) |
| 28 | Assistant reply habits |
| 29 | Apply a merge or rename, and write a picture file, from the chat |
| 30, 31 | Status labels on drawn pictures; placing a narrative's fingerprint picture on its page |

The smaller gaps (a sentence, a link, a word cap with no headroom) are listed in `acceptance/ua-m-dispositions.md`.

## The act

1. Merge pull request 19 (tools) and pull request 2 (template), each with "Create a merge commit".
2. The ACE then tags `v0.1.0`, lets Pages deploy from `main` and the image publish from the tag, sets the template's
   default branch to `main`, runs the public smoke test, and logs the release.
