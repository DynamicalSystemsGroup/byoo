# Synthesis: patterns and abstraction

Stage: synthesise. Done by: coder.

!!! tip "Your next step"
    Read the example below, then look through your own node pages for nodes that are cases of one wider thing.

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
account, and group the three under it:

1. **Make the wider node**: a concern page named for the pattern, `unsafe-equipment`.
2. **Group** each concrete concern under it. Each page keeps its own name and what its crew said; its `broader` field
   now names the wider node.

Then read the vault at the wider tier: three narratives reach one concern. That count is the pattern the analyst
reads, and the three accounts are still there underneath when a reader asks what was said. A node may sit under a
node that sits under another, so a vault can have several tiers.

If two names only sound alike, leave them apart. "Broken drill" and "broken promise" share a word and nothing else.

## The commands

The `synthesise` stage offers `stub`, `set-broader`, `where-used`, `link-page`, `review`, `evidence`, `recurrence`, `remove-statement`, `set-status` and `index`, with `merge` and `rename` for the rare case below, and the views `fingerprint`, `edges`, `layered` and `trace`, with `draw`, which writes a [picture](analysis.md#layered-picture) of one.

The usual sign to move the project here is that every narrative is coded and the check has no errors. You decide:

```text
uv run scat set-stage --to synthesise --by "Your Name"
```

For the example:

```text
uv run scat stub unsafe-equipment --type concern
uv run scat set-broader broken-drill --under unsafe-equipment
uv run scat set-broader cracked-saw-guard --under unsafe-equipment
uv run scat set-broader frayed-cord --under unsafe-equipment
```

`set-broader PAGE --top` takes a page out of its group again. No narrative changes in either direction. Afterwards run
the check.

## When two pages are one node

Sometimes two pages are not two cases of a wider thing but one thing under two names. That is the rare case, and it
is the only one a merge is for. A `done` narrative stays `done` through `merge` and `rename`.

```text
uv run scat where-used cracked-saw-guard
uv run scat merge cracked-saw-guard broken-saw-guard --plan
uv run scat merge cracked-saw-guard broken-saw-guard
uv run scat rename broken-drill drill-failure --plan
```

`where-used` shows where a name appears. `rename` and `merge` take `--plan`, which writes nothing; they are run in
Terminal, in the vault folder, and a chat cannot apply them. A merge keeps the surviving page's own text; what only the
merged page said is yours to write into it, and `scat evidence broken-saw-guard` shows the narratives to read. A merge
is refused while one statement joins the two pages in a single hop. Afterwards run the check.

## Four habits

Re-read each narrative against the consolidated nodes. Expect a node to recur, told in other words: `review` and
`recurrence` prompt you to look, and you decide. Before a merge, say what would be joined, and stop if two different
things would become one. A statement a narrative tells that was missed goes back to code, not into a merge.

The [CLI reference](reference/cli.md) has the exact form of each command.

## What not to do

Do not add a node for every detail, or a field, or a link to be safe. Fewer shared nodes make the better model.

## Where next

[Analysis](analysis.md): read the views of the finished model.
