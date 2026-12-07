# Synthesis: patterns and abstraction

Stage: synthesise. Done by: coder.

!!! tip "Your next step"
    Read the example below, then look through your own node pages for two names that mean one thing.

The people at the sessions supply the detail. Your work is not to gather more of it but to see what it has in common. A
**pattern** is what recurs across narratives under different names. **Synthesis** is drawing those patterns out: a
model of a few abstract nodes that many accounts share, not a pile of details.

**Concrete** is what one person said: "the drill broke". **Abstract** is the pattern it belongs to: "unsafe equipment".
You choose the abstract name; the tool never does, because only you can judge that two things which look different are
one underneath, or that two which sound the same are not.

## An example

Three narratives, three concrete concerns:

- A crew says "the broken drill stopped the job".
- Another crew says "the cracked saw guard hurt a hand".
- A third says "the drill's cord was frayed".

Read together, they are one pattern: equipment that puts the crew at risk. Name it for the pattern, not for any one
account:

1. **Rename** the first account's page so that it carries the abstract name. Every link and row that named it follows.
2. **Merge** each other page that names the same thing into it. Every link to the merged page now points to the abstract
   node, and the narratives still tell what each crew said.

Then look at the **recurrence** view: three narratives now reach one concern. That count is the pattern the analyst reads.

If two names only sound alike, leave them apart. "Broken drill" and "broken promise" share a word and nothing else.

## The commands

The `synthesise` stage offers `merge`, `rename`, `where-used`, `link-page`, `review`, `evidence`, `recurrence`, `remove-edge`, `set-status` and `index`, and the views `fingerprint`, `edges`, `layered` and `trace`, with `draw`, which writes a [picture](analysis.md#layered-picture) of one. A `done` narrative stays `done` through `merge` and `rename`.

The usual sign to move the project here is that every narrative is coded and the check has no errors. You decide:

```text
uv run scat set-stage --to synthesise --by "Your Name"
```

Merging, renaming and writing a [picture](analysis.md#layered-picture) file are done with a command in Terminal, in the vault folder; a chat cannot do them. For the example:

```text
uv run scat where-used cracked-saw-guard
uv run scat rename broken-drill unsafe-equipment --plan
uv run scat rename broken-drill unsafe-equipment
uv run scat merge cracked-saw-guard unsafe-equipment
uv run scat draw layered --out layered.png
```

`where-used` shows where a name appears. `rename` and `merge` take `--plan`, which writes nothing. A merge keeps the
surviving page's own text; what only the merged page said is yours to write into it, and `scat evidence
unsafe-equipment` shows the narratives to read. Afterwards run the check.

## Four habits

Re-read each narrative against the consolidated nodes. Expect a node to recur, told in other words: `review` and
`recurrence` prompt you to look, and you decide. Before a merge, say what would be joined, and stop if two different
things would become one. A statement a narrative tells that was missed goes back to code, not into a merge.

The [CLI reference](reference/cli.md) has the exact form of each command.

## What not to do

Do not add a node for every detail, or a field, or a link to be safe. Fewer shared nodes make the better model.

## Where next

[Analysis](analysis.md): read the views of the finished model.
