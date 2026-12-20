# Pros and cons of each path

Stage: plan. Done by: organiser and setup person.

!!! tip "Your next step"
    Read the row for each path that fits your data policy, then open its page from [Coding paths](coding-paths.md).

Every path gives the same result: the same nodes, edges and checks, and you own the interpretation. The paths differ
in what leaves your computer, how much there is to set up, and what stops an assistant from writing what only the
tool or you should write.

## How each path holds the rules

The tool writes some things itself: the rows of an "Edges told" table (`record-edge`), stub pages and index files. You
write others: a narrative's text, a node page's body, and `status: done`. An assistant should do neither by hand.

| Path | What stops an assistant writing what it should not |
| --- | --- |
| [By hand](coding.md) | There is no assistant. |
| [An AI chatbot](chat-path.md) | The assistant reaches your vault only through the SCAT server's tools. It cannot write a file the tools do not write, and the server refuses to set a page to `done` or move one out of it. |
| [Leave no trace](leave-no-trace.md) | The same as the chatbot: it uses the same server. |
| [An AI IDE](ide.md) | Only its instructions and your review. The agent has your vault's files and a terminal, so it can hand-write a table row or a page, or run `set-status`. Read `git diff` before every commit. |
| [A local LLM](local-llm.md) | The same as the chatbot: the model reaches your vault through the same server. |

## What the model sees in a drawing

Whether the assistant's model can look at a drawing depends on the path; each list below has a **Drawings** line. A
model that cannot see the picture can read the same drawing as a table or as SVG text: ask for `output` `table` or
`both`, or for `format` svg. See [Analysis](analysis.md#drawings).

## By hand

- **Pros:** nothing leaves your computer and no AI provider is involved; every file is written by you or by the tool's
  commands; no setup beyond [Getting started](getting-started.md).
- **Cons:** all the drafting, linking and edge recording is yours, which takes longer across many narratives; you type
  the tool's commands in a terminal.
- **Drawings:** you look at the picture yourself, from the notebook or `uv run scat draw` ([an example picture](analysis.md#layered-picture)); there is no model.

## An AI chatbot

- **Pros:** you code in a chat window (setting up, in [Install once](chat-path.md#install-once), uses a terminal, and
  so do a merge, a rename and a [picture](analysis.md#fingerprint-picture) file); the assistant drafts, proposes links and records edges for you; the server holds the rules, as above.
- **Cons:** a technical helper sets the chat path up once (Terminal, Colima, Tailscale, building SCATLAB) and the
  organiser works from there; what you share in the chat, such as field notes and narrative text, goes to the chat's provider, so your
  data policy has to allow it; the server's
  address is public during a chat run, and only the session key lets a request through; the key is pasted into each
  chat once, and stays the same until you reset it.
- **Drawings:** the chat shows you the [picture](analysis.md#fingerprint-picture) the tool returns; whether its model sees it depends on the chat's
  model, so ask for the table or `format` svg if not.

## An AI chatbot, leave no trace

- **Pros:** everything the chatbot path gives, and nothing stays on the platform afterwards: a temporary chat, the
  field notes attached to it and then deleted, and the server entry, agent and skill removed at the end.
- **Cons:** the content still passes through the platform during the chat run; the clean-up is yours, every chat run,
  so there are more steps.
- **Drawings:** as on the chatbot path.

## An AI IDE

Stage: plan. Done by: setup person.

- **Pros:** little to set up: an editor with an agent, and no server, public address or key.
- **Cons:** nothing enforces the rules, as above, so you review every change; the files the agent reads go to its
  provider, so your data policy has to allow it.
- **Drawings:** `uv run scat draw` writes a PNG or an SVG file you name ([an example picture](analysis.md#fingerprint-picture)); for a model that cannot see a PNG, ask for the
  table or an SVG file ([MCP reference](reference/mcp.md#drawings)).

## A local LLM

Stage: plan. Done by: setup person.

- **Pros:** nothing leaves your computer; the server holds the rules, as above.
- **Cons:** you supply the model and the hardware; a small model may answer from its own guesses instead of calling the
  tool.
- **Drawings:** the server returns a plot as image content (`png`, [an example](analysis.md#trace-picture)) or text (`svg`), and the table as JSON text. If the
  model cannot see a PNG, ask for `output` `table` or `both`, or for `format` svg.
