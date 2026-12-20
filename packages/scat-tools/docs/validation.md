# Validate a coded vault

Stage: validate. Done by: organiser.

!!! tip "Your next step"
    Open the vault in Obsidian, pick one node page, and read each of its lines against the account it names.

Validation asks whether the coded vault and its report can be stood behind. The organiser does it, with colleagues who
are given a copy of the vault and its built report. They explore both as the report's readers will and check them
against the accounts. Nothing in the vault is changed in this stage.

## Three ways to explore

Take them in this order.

1. **Open the vault in Obsidian and navigate.** A node page shows one line for each account that names the node, so
   you see who said what about it. A note that begins `Imputed:` marks something the coder supplied and the account
   did not say in words. Follow the link to the account and read it there.
2. **Read the built report site.** Each section asks a question, shows its plots and gives the author's readings under
   them. A reading is the author's interpretation of a plot.
3. **Ask questions in a chat, through SCATLAB.** The chat is connected as [The chat path](chat-path.md) says. The
   reading tools below answer in every stage, so nothing has to be set first. Setting the stage to validate, in
   SCATLAB's **Stage** menu, leaves the chat the reading tools and the check, and nothing that changes a page
   ([Stages](chat-path.md#stages)).

## The eight tools

In the chat the assistant answers from eight tools, and each one only reads. They call a node an **item** and a
narrative's text an **account**. A **statement** is one short path an account tells through the layers, read as a
sentence.

| Tool | What it gives |
|---|---|
| `overview` | Where to start: how many accounts and statements the vault holds, the four layers and the widest categories of each, the link words, the sections of the report, and the rules for reading. |
| `find` | Names: the items and accounts whose name, title or one-line description contains the words you give. The other tools take these names. |
| `item` | One item, or a category of items: its definition, the categories above it, what sits under it, what each account says about it, and the items it is linked to, with counts. |
| `narrative` | One narrative as written: where it comes from, its text, and the statements it was coded into, each with the note it rests on. |
| `statements` | Statements as sentences, each with its note and its account, narrowed by an item, a category, an account, a link word, for or against, imputed or told, or words. |
| `plot` | One plot of one scope, as the numbers behind it, its picture when asked, or its rows as CSV or JSON. |
| `follow` | One item followed through the layers: every link reached from it, up toward the stakeholders and down toward the technologies, as counts. |
| `report_section` | One section of the report: its question and the author's readings under each numbered plot, including what the author judged was not said. Asked for one plot by its number, it gives the numbers that plot was built from. |

The assistant reports only what a tool returned, keeps names and link words as returned, and says when a note is
marked `Imputed:`. The exact arguments are in the [MCP server reference](reference/mcp.md#reading-tools).

## What to check

- **A node page's line against its account.** Open the account the line names and read whether it says that.
- **A narrative's statements against its text.** `narrative` shows both. Each statement is told by the text, or its note
  is marked `Imputed:`.
- **A reading against its plot's numbers.** `report_section` with a plot's number gives the numbers that plot was
  built from. The reading says no more than they show.
- **An account's source reference**, if you have the source files. Open the file the account cites and read the
  account against it.

For example, in a vault about a tool-lending library, the page of the concern `late-returns` has a line from the
account `volunteers-evening`. The reader opens that account and finds the volunteers spoke of tools that came back
broken, not late. That is a doubt about how the narrative was coded.

## What happens to a doubt

A reader changes nothing. A doubt goes to the organiser, with the page or the answer it came from. The organiser
decides each one and sends the work back to the stage that owns it: to **code** for how a narrative was coded, to
**synthesise** for codes to consolidate or define, to **report** for a reading or the report.

## Sign-off

Sign-off is the organiser's act, in git. The organiser checks that what is signed is what was validated. No tool and
no assistant signs off.
