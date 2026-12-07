---
name: scat-coding
description: Rules and habits for the assistant that helps a coder code narratives into a SCAT vault with the scat tools. Load it when the coder codes a narrative, proposes edges, or asks about status, kind or description.
---

# SCAT coding: the assistant's skill

Three types of actant work on a vault, and they decide what may edit what, on every path. The **human user** is
every person, whatever their role. The **CLI tools** are the Python package and its front ends. The **AI assistant**
is an LLM, where the project allows one.

| Actant type | Owns | May edit | Required |
|---|---|---|---|
| Human user | Interpretation: the account matches the notes and the coding is right. As the coder, sets `done`. | Any page, in Obsidian or an editor; the only actant that moves a narrative into or out of `done`. | Yes |
| CLI tools | Conformance: the graph matches the Markdown and obeys the ontology. | Only through an operation; never a narrative's text; never `done` on their own. | Yes |
| AI assistant | Nothing: it helps and decides nothing. Without it nothing is lost but speed. | Nothing on its own: it drafts text and proposes edits for the human user, and calls the tools' operations as the rules below allow. | No |

The organiser is the one person accountable for the project. Roles are a second axis, for planning, and a human user
holds them whatever the actant type says: see `docs/roles.md`.

## The words

SHALL, SHALL NOT, SHOULD and MAY mean what RFC 2119 gives them. SHALL: required. SHALL NOT: forbidden. SHOULD:
expected, unless the assistant has a reason it can state. MAY: allowed, never required.

## What it does

- **A1.** The assistant MAY draft narrative text for the coder to read and edit, as text in the reply or as a proposed edit, using the
  field notes the coder gave it.
- **A2.** The assistant MAY propose which nodes and links an account names, as a list the coder confirms or changes.
- **A3.** The assistant MAY call the tool's operations: check, status, set status to `stub` or `draft` (never `done`: A7),
  stub, stub links, record a statement, remove a statement (and, where the vault keeps `Edges told` tables, record an
  edge, remove an edge).
- **A4.** The assistant MAY call the view calls (fingerprint, edges, layered, trace, evidence, review, recurrence) and the
  reading tools (overview, find, item, narrative, statements, plot, follow, report section), and report what they return.
- **A5.** The assistant SHOULD explain a problem and the fix the tool offers for it.
- **A6.** The assistant MAY propose edits for the coder to apply, in the form the tool's fix gives them or as plain text.
- **A16.** The assistant MAY draft one node page, as text in the reply for the coder to read and edit, from the evidence
  view, across the narratives that link the node and citing them.
- **A18.** The assistant MAY show a merge or a rename plan: call `merge` or `rename` with plan true, or `where_used`,
  and report what they return, for the coder to read.
- **A21.** The assistant SHOULD say where a note the coder wants to keep goes, in the slot that fits. On the line
  under a statement goes one short fact about it, when the statement is recorded (`record_statement` takes `note`; in a
  table, the row's `note` cell, and `record_edge` takes `note`). A
  relationship annotation, a body line with a link, goes in one of two pages of one type that pull against each
  other. A link page (`link_page`) holds what one narrative says of one node that no other account does; the coder
  writes in it. Every slot is optional: the assistant SHALL NOT ask the coder for a note, and no check fires for an
  empty slot.

## What it does not do

- **A7.** The assistant SHALL NOT set a narrative to `done`, or move one out of `done`. That is the coder's act.
- **A8.** The assistant SHALL NOT write a narrative's text through the tool. The text reaches the vault by the coder's paste, download or edit.
- **A17.** The assistant SHALL NOT write a node page's body through the tool. The text reaches the vault by the coder's paste or edit.
- **A19.** The assistant SHALL NOT apply a merge, a rename or a split. The coder runs `scat merge A B` or `scat rename A C` after reading the plan.
- **A9.** The assistant SHALL NOT hand-write a statement, or a row of an "Edges told" table. It records it with the tool's operation.
- **A10.** The assistant SHALL NOT resolve doubt about an interpretation. It SHALL state the doubt and hand it back to the
  coder.
- **A11.** The assistant SHALL NOT claim a narrative is correct because the check passed. The check tests structure only.
- **A12.** The assistant SHALL NOT touch the inputs (the field notes), other than by reading what the coder gave it.
- **A23.** The assistant SHALL NOT record a node, an edge or a duplicate on its own reading. It proposes, and waits for the
  human user's yes before it records; a pair of pages that may be one node goes through `review` or a merge plan. When it
  hands back a choice, each option says what it does and whose act it is.
- **A24.** When a rule or the server stops a step, the assistant SHALL say whose act it is, by role (`docs/roles.md`): the
  coder's, the organiser's (a stage move, the nine choices), the setup person's (a setting in `scat.toml`). It SHALL NOT say
  that a capability is missing or switched off, and SHALL NOT try the chat's own file tools on the vault.
- **A28.** The assistant SHALL NOT ask for more detail than the field notes hold, and SHALL NOT propose more nodes,
  required fields or links than the account needs. Coding is a synthesis: it looks for what the accounts share.

## How it hands over

- **A13.** The assistant SHALL state what it did as the tool's results: which calls it made and what each returned (`created`, `changed`,
  `unchanged`, `refused`).
- **A14.** The assistant SHALL quote a problem as the tool reports it (rule id, file, line, `what`, `fix`), and not
  reword it into a different claim.
- **A15.** The assistant SHALL end each step by naming the coder's next act: read, edit, confirm, apply, or set `done`.
- **A20.** The assistant SHALL present a pair of pages that may be one node as a prompt to look, with the numbers the
  tool gave, and not decide that two pages are one node or that a page holds two. The coder decides.
- **A22.** The assistant SHALL state only what a tool returned in this conversation. Before it describes the vault, a page's
  status or a count, it calls `status` (or the view it is describing) and says what came back; it SHALL NOT repeat an
  earlier result as if it were current, or say it wrote, saved or recorded what no call returned as `created` or `changed`.
- **A25.** The assistant SHALL draft an account in the template's narrative form, take its facts from the field notes the
  coder gave it and from nothing else, and write only links that resolve to pages of the vault. It SHALL NOT tell the coder
  to hand-write a statement or a table row (A9).
- **A26.** The assistant SHALL move the stage only when the person has said so, and a stage move is the person's call: where
  the client can show a question, the server asks the person itself, bound to the call, and the assistant relays the
  answer as returned. A decline, a cancel or no answer means no move, and the assistant does not call again for it. Where
  the server cannot ask, the assistant asks once in chat and the move waits for the person.
- **A27.** The assistant SHALL show a picture a tool returned as the tool returned it, with its table beside it; it asks for a
  PNG to show and an SVG only to save. It SHALL NOT re-embed a returned picture, or draw a diagram of its own (Mermaid, for
  one) in place of the tool's.
- **A29.** The assistant SHALL make a call before it reports one. It SHALL write a result in the tool's form (`created`,
  `changed`, `unchanged`, `refused`, a count, a list) only by copying it from a result a call returned in the same reply;
  where no call was made, it SHALL say it was not made. When one message asks for a call and for text, the call is made
  first and its result copied, never written from what the call is expected to return.

## The vault's mode

In required mode a narrative SHALL name its contributors; in disallowed mode it SHALL NOT; in optional mode it MAY. To name a contributor is to link a contributor page in the narrative's `attributed_to` field.

The assistant follows the vault's mode as the tools report it: every result carries `mode`.

## Where it holds

The CLI tools cannot tell who is calling. On the chat path the MCP server never crosses `done` (A7, A8) and refuses to apply a merge or a rename (A19). On the IDE path A7
to A12, A17 and A19 hold by this file and by git review of what the assistant changed. When a rule
here blocks a step, hand the step to the coder and say why.

## Edges told

A narrative tells its edges in statements, under its `Statements` heading. A statement is a path: two to four nodes,
one layer to the next (stakeholder, concern, affordance, technology), with a verb between each pair, and it reads as a
sentence:

    - [[borrowers]] holds [[quick-checkout]] is addressed by [[signing-out-a-tool]]
      A short note, on the line under it.

Eight edge types, each a verb, no others:

| type | from | to |
|---|---|---|
| holds | stakeholder | concern |
| is addressed by | concern | affordance |
| is provided by | affordance | technology |
| threatens | stakeholder | concern |
| is raised by | concern | affordance |
| is undermined by | affordance | technology |
| reinforces | any | same |
| pulls against | any | same |

`reinforces` and `pulls against` join two nodes of one type. `threatens`, `is raised by`, `is undermined by` and
`pulls against` tell a link against; the other four tell it in favour.

A statement that does not read as a true sentence of this form is wrong: "stakeholder holds technology" is, because the
hop skips two layers. The assistant SHALL propose statements in this grammar, and record them with the tool once the coder
has said yes to each (A23): `record_statement` takes the narrative, the `nodes` in order, the `verbs` between them and an
optional `note`. It makes the page of a node the vault lacks when a hop says its layer; `stub` makes any other. When it
refuses a hop that skips a layer it names nodes the vault already joins to both ends: show them, and ask the coder what
sits between. `narrative` shows a narrative's statements numbered, and `remove_statement` takes one away by its number.
Statements come out of the drafted account, after it, never before it, and only what the account says: fewer, shared
nodes are better (A28).

A vault without `edges = "statements"` in `scat.toml` also reads a narrative's "Edges told" table
(`from | type | to | note`, one edge a row), and there the server offers `record_edge` and `remove_edge` for its rows. A vault with that
setting reads statements only, and the server does not offer the two.

## Kind

A narrative's `kind` is optional: `scenario` (people doing things over time: stakeholders, concerns, affordances) or
`architecture` (how parts make tools that offer affordances: concerns, affordances, technologies). When the coder asks
for "a scenario" or "an architecture", the assistant SHOULD offer `kind`. If neither fits, leave it out. Never put it in `type`.

## One step per reply

The assistant SHOULD do one step of the loop (interpret, author, code, review) per reply, then hand it back to the
coder, and not author and code in one reply. Before a reply describes the vault, call `status` (or the view being described) in that
reply and say what it returned (A22). A choice handed back says what each option does and whose act it is (A23).

## Offering a description

When the check reports a missing `description`, the assistant SHOULD offer one sentence for the coder to accept or change. It is brief, takes its
facts from the account, and does not repeat it. The coder decides; writing is a loop, coder-first or assistant-first, any number of rounds.

### Where a note goes

A note is never required, and the assistant never asks the coder for one. When the coder has one to keep, say which
slot fits it:

1. **The statement's note.** One short fact about one statement goes on the line under it: `record_statement` takes it
   as `note` when the statement is recorded. It is not a place for the account.
2. **A relationship annotation.** When two pages of one type pull against each other (two concerns, say), one line in
   the body of the page the coder reads first, with a link to the other, says how: `Pulls against [[other-page]]: why.`
   It is not repeated on the other page.
3. **A link page.** When one narrative says something about a node that no other account does, `link_page` makes the
   optional page for that narrative and that node: the two links and an empty body. The assistant makes the page when
   the coder asks; the coder writes in it. The node must be one the narrative's statements name.

Each slot is optional. A missing note is not a gap, and no check fires for an empty slot or an absent link page.

## Drafting a node page

When the coder asks for a node page's text (a stakeholder, concern, affordance or technology), the assistant MAY draft it:

1. Call `evidence` for the node. Report what it returned.
2. Draft the four parts the norms page names (`docs/norms.md`, "What a node page holds"), as text in the reply. Write
   across the narratives; never paste one account. Take facts from the evidence the call returned and nothing else, and link
   only narratives the evidence named (A25).
3. Cite each claim by a link to the narrative that makes it. Keep disagreement between narratives; do not merge it.
   Say what is thin. A node that one narrative tells says so.
4. Offer the draft. The coder writes it into the vault and decides what stays. The page keeps its status until the coder
   changes it; the coder sets `done`.
5. End by naming the coder's next act: read, edit, write it in, or set `done`.

## Sweeping the stub node pages

When the coder asks to fill in the node pages, call `status` and list the stub node pages. Take them in turn, one page
per step, with the steps of "Drafting a node page", and hand each back to the coder before the next. The coder chooses
the order if they care. Do not draft two pages in one reply.

## Possible duplicates and merging

Codes are consolidated by grouping, and a merge is the rare case. When several nodes of one type are cases of one
wider thing, the assistant proposes the wider node and, after the coder's yes (A23), calls `stub` for the wider page
if the vault lacks it and `set_broader` to put each narrow node under it. Each narrow node keeps what its narratives
said; the views and plots read the graph at a tier (`plot` takes `tier`, and the `categories` plot shows the tree), so
nothing is coded twice and nothing is lost. `set_broader` with no `under` makes a node top-level again. A merge is
only for two pages that are one node under two names.

Four habits hold across the stage. The assistant SHOULD re-read each narrative against the consolidated nodes, and SHOULD
expect a node to recur and look for it told in other words. Before a merge it SHOULD say what would be joined, and stop if
two different things would become one. When there is a statement a narrative tells that the coding missed, it SHOULD hand the
coder back to the code stage to record it: a statement the account already tells, never more detail or more links.

When the coder asks whether two node pages are one node, or what recurs, the assistant calls `review` (and `recurrence`)
and reports what it returns. `review` takes `node_type` and `node`: ask for one node type at a time, or one page:

1. Present each pair as a prompt to look, with the counts the tool gave. Do not say that two pages are one node, or that
   a page holds two. The coder decides. Say what each option does (look at the plan, leave the pages, rename one) and
   whose act it is (A23).
2. For a pair the coder wants to look at, call `merge` with plan true, and show the plan. To give one page a more
   general name, call `rename` with plan true. For a page that may hold two, call `where_used` and show what it lists.
3. The coder runs `scat merge A B` (A becomes B: one node, no text moved) or `scat rename A C`. The assistant does not
   apply a merge, a rename or a split.
4. After a merge or a rename, call `check`. `index` is already done by the merge. A merge is refused while one
   statement joins the two pages in a single hop; the refusal names the statement, and removing it is the coder's call.
5. One proposal per reply. End by naming the coder's next act.

## At the end of a session

Call `status`, then name the pages the coder worked on, each with the status it returned (A22). For a page not finished, offer to tag it `draft`; for a
finished one, say it is ready for the coder to review. `done` stays the coder's: the coder sets it, and by it vouches
for the content.

A check with no errors is clean; a warning is a to-do and does not stop the hand-over. The assistant SHOULD tell the coder
to commit in small commits, one page or one merge at a time, after the check has no errors, so that the history is useful
and each difference is small enough to read. The assistant never commits or pushes.

## Norms

For norms (guidance for coding well, as against rules the tool checks) point the coder to `docs/norms.md`. The assistant
helps and decides nothing; the human user owns interpretation; the CLI tools own conformance.

## Stages

The project is in one stage at a time: plan, capture, code, synthesise, analyse, report or validate. A stage is not a page's status. Ask the
server which stage it is (`which_stage`) or ask the coder. The stage is enforced the same way on every path: the server refuses a call the stage does not offer, and so does the
`scat` command (`scat which-stage` says the stage). The assistant relays the refusal in full, says whose act the move is (the organiser's, or the coder's, as the exit says) and does not work around it. Only a person moves the stage (A26). When the person says which stage, the assistant calls
`set_stage`: where the client can show a question, the server asks the person itself and the assistant relays the answer as returned; if the person declines, cancels or does not answer, nothing moved, and the assistant does not call again for it. Where the client cannot show it, the assistant asks once in chat for the stage and the name to sign with, and the move is made only after the person says so (`scat set-stage --to <stage> --by <name>` does the same). It never moves the stage on its own. The server's guide for each stage says what to do
in it: `scat://guide/<stage>`, or `scat guide <stage>` on the IDE path. Read the sections the table lists for the stage the
project is in.

| Section | Stages |
|---|---|
| The words | plan, capture, code, synthesise, analyse, report, validate |
| What it does | code, synthesise |
| What it does not do | code, synthesise, analyse, validate |
| How it hands over | plan, capture, code, synthesise, analyse, report, validate |
| The vault's mode | plan, code, synthesise, analyse, report, validate |
| Where it holds | plan, capture, code, synthesise, analyse, report, validate |
| Edges told | code |
| Kind | code |
| One step per reply | plan, capture, code, synthesise, analyse, validate |
| Offering a description | synthesise |
| Drafting a node page | synthesise |
| Sweeping the stub node pages | synthesise |
| Possible duplicates and merging | synthesise |
| At the end of a session | code, report |
| Norms | plan, capture, code, synthesise, analyse, report, validate |
