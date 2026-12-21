# MCP server reference

!!! tip "Your next step"
    To use it from a chat, read [The chat path](../chat-path.md). This page is for looking things up.

The MCP server offers the tool's operations to a chat or an agent. It is a front end to the tool, not part of it:
every tool below calls one operation of the Python package and returns that call's own data, unchanged. It decides
nothing, so it never sets a narrative to `done`. The two stage tools and the eight reading tools are the
exceptions: they belong to the server.

## Starting it

The server is the `scat-mcp` command, in an optional extra of the package (`scat-tools[mcp]`). The core install does
not include it. The chat path's launcher runs it inside a container for you; you start it yourself only to try it.

| Setting | Meaning |
|---|---|
| `--vault PATH` or `SCAT_VAULT` | The vault folder. One server serves one vault, read afresh on each call. |
| `--host`, `--port` | The HTTP address. Defaults: `127.0.0.1`, `8765`. |
| `SCAT_MCP_KEY` | The key. When set, every HTTP request must carry it as `Authorization: Bearer <key>` or `X-API-Key: <key>`. |
| `--stdio` | Serve over standard input and output instead, with no key, for a local agent. |
| `--read` or `SCAT_MCP_MODE=read` | Serve the vault for reading only: the server offers the eight [reading tools](#reading-tools) and nothing else, whatever the stage. |
| `--outline PATH` or `SCAT_OUTLINE` | With `--read`: the report outline, a path in the vault. Default: `report/report.yaml`, else the only `views/*/report.yaml`. |

The transport is streamable HTTP at the path `/mcp`. Without a key, the server serves HTTP only on the local
address and refuses to start on any other.

## Tools

Thirty-four tools. Twenty-four are the operations; eight are the reading tools (see [Reading tools](#reading-tools)); `which_stage` and `set_stage` are the stage tools (see [Stages](#stages)). Each operation returns its own document. The three view tools `fingerprint`, `layered` and `trace` can return a picture, or both, instead (see [Drawings](#drawings), and the pictures of the [fingerprint](../analysis.md#fingerprint-picture), the [layered view](../analysis.md#layered-picture) and the [trace](../analysis.md#trace-picture)).

| Tool | What it does |
|---|---|
| `check` | Check the vault, one page, or a page and every page one link away. Writes nothing. |
| `status` | Show each page's status and the counts. Writes nothing. |
| `set_status` | Set a page to `stub` or `draft`. |
| `stub` | Create a stub page of a type, never a narrative's text. A contributor page only where the vault's attribution mode is `required` or `optional`. |
| `stub_links` | Create the node pages that links name and the vault lacks. |
| `set_broader` | Group node page `page` under the wider node page `under`, a page of the same type, or with no `under` make it top-level. This is how codes are consolidated: narrow nodes keep what each narrative said, and the views read the graph at a tier. Refuses a page of another type and a loop. |
| `record_statement` | Record a statement of a narrative: a path of two or more `nodes` with one of `verbs` between each pair, and an optional `note`. Makes the page of a node the vault lacks when a hop says its layer. Refuses a hop that skips a layer, and then names nodes that could sit between. |
| `remove_statement` | Remove a narrative's statement by its number `n`, with its note. `narrative` shows the statements numbered. |
| `record_edge` | Record an edge by adding its row to each narrative that tells it. Not offered in a vault that reads statements only (`edges = "statements"` in `scat.toml`). |
| `remove_edge` | Remove an edge by deleting its rows from the narratives that tell it. Not offered in a vault that reads statements only. |
| `merge` | Show the plan of making node page `a` into node page `b`, two pages of one type, one node: the files that would change, the links that would be rewritten, the `done` narratives whose text would change, or why it is refused. A merge moves no text. Writes nothing. Applying a merge (`plan` false) is refused, and the refusal names the coder's command, `scat merge a b`. |
| `rename` | Show the plan of giving node page `a` the new name `c`: the page that would move, the links and table rows that would be rewritten, the `done` narratives whose text would change, or why it is refused (a name that is taken is a merge). Writes nothing. Applying a rename (`plan` false) is refused, and the refusal names the coder's command, `scat rename a c`. |
| `where_used` | Show where node page `a` is used: the narratives and node pages that link it, with every link and every `Edges told` row that names it, and its link pages. Lists no contributor page. Writes nothing. |
| `link_page` | Create the optional link page for one `narrative`'s account of one `node`: a page with the two links and an empty body, which you write in. Nothing requires one. Refused when the narrative does not tell the node. |
| `index` | Write the index page of each type that has none. |
| `fingerprint` | View: a narrative's fingerprint, or every narrative's. Takes `output` (`table`, `plot` or `both`; the plot is a [picture](../analysis.md#fingerprint-picture)) and `format` (`png` or `svg`). |
| `edge_table` | View: every edge of one type, with the narratives that tell it. |
| `layered` | View: the layered view of some narratives, or all. Takes `candidates` (also the candidates; default false), `output` (the plot is a [picture](../analysis.md#layered-picture)) and `format`. The document lists the orphans (node pages no row tells) and, with `candidates`, the candidates. |
| `trace` | View: follow edges up, down or both from a node. Takes `output` (the plot is a [picture](../analysis.md#trace-picture)) and `format`. |
| `evidence` | View: one node page's narratives with the paragraph around each link, its edges with the narratives that tell them, and its adjacent nodes. Reads no `attributed_to` and lists no contributor page. |
| `review` | View: every pair of node pages of one type that shares a twin row or an adjacent node, the most shared first, each with the count, the twin rows, the shared adjacent nodes and the link texts coders used. A prompt to read, not a finding. With `node_type` (`stakeholder`, `concern`, `affordance` or `technology`), only the pairs of that type; with `node`, only the pairs that include that page. Reads no `attributed_to` and lists no contributor page. Writes nothing. |
| `recurrence` | View: how many narratives and how many stakeholders reach each node and edge, a count of zero or one marked a singleton. Reads no `attributed_to` and lists no contributor page. Writes nothing. |
| `attribution` | View: the narratives by contributor, and the narratives that name none. Refused where the attribution mode is `disallowed`. |
| `export_edges` | Write the edge tables as CSV and Markdown into `views/`. |
| `which_stage` | Show the project's stage, who set it, the stage's work, tools and prompts, and each move out of it with whether its predicate holds now. Works in every stage. Writes nothing. |
| `set_stage` | Move the project to a stage, only when a person has said so. Takes `to` and `by`. Writes `lifecycle.toml` and nothing else. |

Every tool's description ends with the stages that offer it, for example `Stages: code, analyse.`, or `Stages: all.` The list of tools is the same in every stage and does not change between calls; a call the stage does not offer is refused (see [Stages](#stages)).

## Reading tools

Eight tools explore a coded vault and change nothing. They are offered in every stage, and in a vault with no stage recorded. Each answers in text a chat can show as it is, not in a document. [Validate a coded vault](../validation.md) says how a reader uses them.

| Tool | What it does |
|---|---|
| `overview` | Start here. What the vault holds: how many accounts and statements, the four layers and the widest categories of each with how many accounts reach them, the link words, the sections of the report, and the rules for reading. |
| `find` | Look up names: the items (stakeholders, concerns, affordances, technologies) and accounts whose name, title or one-line description contains every word of `text`. `layer` limits it to one layer, or to `narrative` for accounts. Returns names to pass to the other tools. |
| `item` | One item, or a category of items: its definition, the categories above it, what sits under it, what each account says about it, and the items it is linked to, with counts. |
| `narrative` | One narrative as written: where it comes from, its text, and the statements it was coded into, each with the note it rests on. |
| `statements` | Statements as sentences, each with its note and its account. Narrow with `through` (an item the statement names), `under` (a category), `narrative` (one account), `link` (a link word), `sense` (`for` or `against`), `imputed` (true: the coder supplied something; false: told in the words) or `text`. `offset` and `limit` page through a long list. |
| `plot` | One plot of one scope, as the numbers behind it, and its picture with `picture` true, or its rows as data with `data` (`csv` or `json`). Takes `plot`, `scope` with `value`, `tier` and `layer`; for a network, `at_least` leaves out links told by fewer statements. An item or a category is the scope `trace`, the graph around it; `statements_only` true cuts that down to the statements that name it, for a reader who asks for that. A picture comes back attached, one a call, with the numbers as text; where no link reaches `at_least`, the answer says the most any link is told and what to change. |
| `follow` | One item followed through the layers: every link reached from it, up toward the stakeholders and down toward the technologies, as counts between items read at `tier`. |
| `report_section` | One section of the vault's report. Without `plot`: the section's question and, for each numbered plot, the author's reading under it and what the author judged was not said. With `plot` (a number from that list): the numbers that plot was built from, exactly as the report drew it, and with `data` (`csv` or `json`) those numbers as rows; with `picture` true, the plot's picture as the report drew it, attached, with its numbers (for a network, `at_least` draws it again with only the links told that many times or more). `section` is an id from `overview`. |

Started with `--read`, the server offers these eight tools and no other, has no stage tools, prompts or guides, and answers whatever stage the vault records. Its instructions are the rules for reading: report only what a tool returned, keep item names and link words as returned, say when a note is marked `Imputed:`, and present a reading as the author's interpretation.

## Drawings

`fingerprint`, `layered` and `trace` each take two arguments besides their own, and draw the [fingerprint](../analysis.md#fingerprint-picture), the [layered view](../analysis.md#layered-picture) and the [trace](../analysis.md#trace-picture) as pictures when asked (`fingerprint` and `layered` also take `candidates`, which draws the candidates dashed):

- `output`: `table` (the default), `plot` or `both`.
- `format`: `png` (the default) or `svg`; it applies to the plot.

One call runs the view's query once and gives what `output` asks of that one result. `table` is the view's document, exactly what the tool returns without `output`. `plot` is only the picture `scat draw` and the notebook make for the same vault and arguments, byte for byte (see the [fingerprint](../analysis.md#fingerprint-picture), [layered](../analysis.md#layered-picture) and [trace](../analysis.md#trace-picture) pictures): a `png` is MCP image content, so a client shows or passes on the picture as it does any image, and an `svg` is the drawing's text. `both` is two items: the plot first, then the table as text, the JSON of the same document `table` returns. The plot and the table of one call tell the same nodes and edges, since both come from the one result.

These three tools declare no output schema, since a plot is not JSON: their table comes as text content, the JSON of
the view's document.

A drawing is never written to the vault. To keep a picture as a file (the [fingerprint](../analysis.md#fingerprint-picture), the [layered view](../analysis.md#layered-picture) or the [trace](../analysis.md#trace-picture)), the coder runs `scat draw ... --out`, or saves it from the notebook.

A refusal is returned as the refusal document, as for every other tool, and no image, for every `output`: a name that is not a page, a narrative given to `trace`, a narrative that is excluded, a `direction`, `output` or `format` that is not offered, a plot of no narrative (or of every narrative) from `fingerprint`, which draws one narrative, a vault whose pages the view refuses (the document lists the problems), and a server without the `draw` extra (the document says how to install it). `fingerprint` as a `table` with no `narrative` still returns every narrative's view.

`draw_fingerprint`, `draw_layered` and `draw_trace` are not offered. Ask for the plot from the view tool: `fingerprint` with `output` set to `plot` ([picture](../analysis.md#fingerprint-picture)), `layered` with `output` set to `plot` ([picture](../analysis.md#layered-picture)), and `trace` with `output` set to `plot` ([picture](../analysis.md#trace-picture)).

## Prompts and the rules

Six prompts, each citing `contracts/assistant.md`:

| Prompt | What it gives the assistant |
|---|---|
| `code-a-narrative` | The coding loop for one narrative, each step handed back to the coder. |
| `explain-a-problem` | How to explain a problem the tool reported, quoting it as reported. |
| `review-before-done` | A review of a narrative before the coder sets `done`. |
| `draft-a-node-page` | A draft of one node page as text in the reply, from the evidence view, across the narratives and citing them. You write it into the vault and set `done`. |
| `fill-in-node-pages` | The same for each stub node page in turn, one page per step, each handed back to you before the next. |
| `look-for-duplicates` | The pairs of pages that may be one node, from `review`, one proposal per step, with the merge or rename plan shown. You run the merge or the rename yourself, and each step is handed back to you. |

Each prompt's description also ends with the stages it belongs to. The prompt list is stable too, and a prompt is never refused.

The server offers these resources, all as text:

| Resource | What it gives |
|---|---|
| `scat://assistant-rules` | The assistant's rules. |
| `scat://guide/index` | The seven stages, one line each, and every move between them. |
| `scat://guide/<stage>` | One stage's guide, for `plan`, `capture`, `code`, `synthesise`, `analyse`, `report` or `validate`. |

The guide resources carry the same text as `scat guide` and `scat_tools.guide()`. The server also sends the index as its instructions when a client connects.

## Stages

A project is in one stage at a time: `plan`, `capture`, `code`, `synthesise`, `analyse`, `report` or `validate`. A stage is where the project is in its lifecycle; it is not a page's status, and neither sets the other. The stage is kept for the whole vault, so it is the same in every chat and after a restart.

- **`lifecycle.toml`**, at the vault's root, holds `stage` and `set_by`; git keeps when. The server reads it afresh on every call. `set_stage` is the only writer, and it rewrites the file with these keys only: any other key or comment in it is not kept. The `scat` command reads the same file and holds the stage at the same strength: it refuses a command the stage does not offer, with the same refusal and nothing written, and `scat which-stage` and `scat set-stage` do what the two tools do (see the [CLI reference](cli.md#scat-which-stage)). `scat check` and `scat status` are offered in every stage. The Python functions do not look at the stage.
- **No stage recorded.** The file is missing, has no `stage`, names something that is not one of the seven stages, or cannot be read. Every tool except the two stage tools is refused, and the refusal names the seven stages and says the person decides which one.
- **A call the stage does not offer.** The tool is refused, nothing runs and nothing is written. The refusal says the tool is not offered in this stage, names the stages that offer it, and says a move is the person's say-so.
- **`which_stage`** works in every stage. For each move out of the stage it gives the trigger, who decides, and whether the move's predicate holds now. A predicate the server can read from the vault (every narrative is `done` and the check has no errors) only advises. A predicate that only a person can say is shown as words.
- **`set_stage(to, by)`** records a move after the person has said so. `by` is the name the person gave; it is a signature, not proof of consent. Where the client can show a question, the server asks the person itself before it writes: a form with a yes and the person's own name, sent on this call's own request and waiting 90 seconds at most. An accept signs the move with the name the person typed. A decline, a cancel, a wait that ends or a client that cannot take the question refuses the move and writes nothing; the refusal tells the assistant to ask in chat and not to call again for that move. A form is sent only for a move that can be made, never asks for a secret, and needs the server to run as it does by default, with a session and a streaming reply (not `stateless_http` or `json_response`). Where the client declared no question, the call is as it was: without `by` (missing, empty or blank) it is refused and nothing is written, and the person says so in chat and gives the name to sign with. A stage that is not one of the seven, the stage the project is already in, or a move the model does not list is refused, and the refusal names the stage's exits. A move whose predicate is read from the vault and does not hold is made and carries an advisory line; it is not blocked. From no stage, any stage may be named. An argument of the wrong type, such as a number for `to` or `by`, is rejected by the SDK's own argument check as an error result, like any other tool's.

The assistant never moves the stage itself. See [The chat path](../chat-path.md#stages) for how a coder uses this.

## What it refuses

A refusal is a result, not an error, and says what to do instead.

- **A call the stage does not offer**, or any call while no stage is recorded (see [Stages](#stages)).

- **A request without the key** gets HTTP status 401 with a short "unauthorised" message and nothing else, when a key is set.
- **`done`.** `set_status` refuses to set a page to `done` and refuses to move a page out of `done`. No other tool
  does either. The coder sets `done` in Obsidian. `record_statement`, `remove_statement`, `record_edge` and `remove_edge` refuse a narrative that is `done`.
- **Paths outside the vault.** A page is named by its name or its path from the vault folder; anything else is
  refused ("no page has this name or path"). `export_edges` writes only inside `views/`, and refuses any other
  folder.
- **A narrative's text.** No tool writes it; the coder pastes it.
- **A node page's body.** No tool writes it either; `stub` creates a page with an empty body, and you write the text into the vault.

## The data is the tool's own

A result is the document the same call returns from the command line with `--json` or from Python. The server adds
nothing to it and takes nothing away. The two stage tools return their own documents, of kind `stage`. The fields are in the
[machine interface contract](https://github.com/DynamicalSystemsGroup/scat-tools/blob/main/contracts/machine-interface.md).
