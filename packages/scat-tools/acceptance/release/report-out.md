# v0.1 report-out: from the chief engineer's test to the candidate

What was done between the candidate the chief engineer tested (tools ad496dd, template 62e3b65) and the release
candidate (tools 9f43a30, template 5033afe), and why; and what was left for later, and why. The decisions are D-279 to
D-286 in `decisions/log.md`. The page to sign from is `sign-off.md`.

## The diff

- **Tools, since the tested candidate:** 48 commits; 67 files changed before the release flip, about 2,500 lines
  added and 300 removed. Of that, the source changes are small (10 files, 84 lines added); the rest is docs, tests,
  the skill, the stage guides and the records.
- **Template, since the tested candidate:** one commit. It moves the pin to the new tools and adds one rule to the
  IDE skill.
- **The release flip** (one commit, last): public content names `main`, the pre-release banner goes, Pages deploys
  from `main`, the image publishes from the tag.

## What was done, and why

| What | Why |
|---|---|
| **Rule A29 (WP54).** The assistant makes a call before it reports one, and writes a result only by copying it from a call made in the same reply. | In his test the assistant reported a tool result for a call it had not made. He ruled it a major finding to fix first. |
| **The synthesise stage offers the views across narratives** (fingerprint, edge table, layered, trace) and their drawings. | Synthesis is the stage whose work is looking across narratives, and it was the stage with no view across them; each look cost a move to the code stage and back. |
| **`review` can be narrowed** to one node type or one node; with neither, its output is byte for byte what it was. | Its full output was cut off in a chat. |
| **Synthesis has guidance of its own**: re-read each narrative against the consolidated nodes; expect a node to recur; say what a merge would join and stop if two things would become one; go back to the code stage for a missed row. | He named these habits during his test: clustering by fieldsite was wrong, and a blend of two different things was merged and had to be restored. |
| **The tag check holds for a tag made in GitHub Desktop.** | The docs' check failed for an annotated tag, which is what GitHub Desktop makes. |
| **The chat-path and leave-no-trace pages follow the screens**: the labels, the order, how to start a chat with the saved agent, how to ask, what to do when a reply stalls, how to commit one file and tag in GitHub Desktop, that merge, rename and picture files need Terminal. | Each was a place where he, or the ACE acting as him, had to guess. |
| **One example picture for each kind of drawing**, and every sentence that says a command draws a picture shows or links one. | His words: an example anywhere the docs say a picture is generated. |
| **When to commit**: small commits, one page or one merge at a time, after the check has no errors. | Work piled up uncommitted in his test; he asked for small legible diffs. |
| **A clean check is one with no errors; a warning is a to-do. A stage's condition advises and does not block. "The coder's statement" is removed.** | The assistant treated warnings as blocking; a condition read as a gate; the term was named and nowhere defined. |
| **The image build check is green again**, with a guard so the same fault fails locally. | It had been failing on `dev` since 29 November, unnoticed in the ACE's re-verification. The release publishes that image. |
| **The server was rebuilt from `dev` and the failing case rerun on the model that failed**, in new chats with the updated skill: five of five matched. | The patch had been shown only on other models. |

## What was deferred, and why

The chief engineer ruled on 1 December that from there to release, gaps are documented and not fixed unless the fix is
straightforward or a ripple of a recent edit (D-283).

| Deferred | Why not now | Where |
|---|---|---|
| A layer between narrative-coded nodes and synthesised nodes | An ontology change; he ruled it out before the first release and asked that the learning be kept | Issue 21 |
| Applying a merge or rename, and writing a picture file, from the chat | New server operations with safety questions of their own; the docs now state the Terminal step. It is a known weakness against MISSION G14 | Issue 29 |
| Narrow git commands in the chat server | The same; GitHub Desktop covers it | Issue 23 |
| A picture-only result reads as empty to the assistant | A change to what a view returns; the docs say to ask for the picture with its table | Issue 20 |
| A reused node name silently shares one node; the evidence view with no links; recurrence marks every stakeholder a singleton | Each needs a design decision, not a wording fix | Issues 24 to 26 |
| How to unbundle a product or infrastructure that an account names as one item | An open design area in the method, not a tooling gap: how far to take a named item apart, at which stage, and what keeps its name are not yet understood (D-286) | Issue 27 |
| The assistant's reply habits | Model behaviour; narrow asks with a stated shape are the documented practice | Issue 28 |
| Status labels on pictures; placing a fingerprint picture on a narrative's page | Raised by the chief engineer as issues | Issues 30, 31 |
| Thirteen small gaps (a sentence, a link, test-kit pages that describe earlier steps, word caps with no headroom) | Found after the ruling; none changes what a coder does | `acceptance/ua-m-dispositions.md` |
| A rerun of the invented-results case in a long chat | Hours of chat cannot be reproduced on demand; new chats were run | `acceptance/chat-path/wp54-unmade-call-rerun.md` |

## What the candidate was checked with

- The full suite on the candidate: 5,364 passed, 26 skipped. Lint, format, the lock check and the strict docs build
  clean. CI green on the tools and the template.
- The template on a fresh clone: locked sync, whole-vault check with no problems; its CI runs the notebook.
- The change consultant's sweep after the fixes: three one-line ripples, fixed; four gaps, recorded.
- On screen: the server rebuilt from `dev`, started from the menu-bar app, reached from an existing chat and from new
  chats with no key entered again; the chat app's saved-agent steps.

## What was not checked

- The public smoke test, the published image and the docs site on `main`: these exist only after the merge and the
  tag, and are run then.
- Tailscale and GitHub Desktop labels were not rechecked on 1 December.
- Claude as the assistant on the chat path was not rerun after the fixes.
