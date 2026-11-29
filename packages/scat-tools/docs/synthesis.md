# Synthesis: patterns and abstraction

Stage: synthesise. Done by: coder.

!!! tip "Your next step"
    Read the example below, then look through your own node pages for two names that mean one thing.

The people at the sessions supply the detail, in their own words. Your work is not to gather more of it but to see what
it has in common. A **pattern** is what recurs across narratives under different names. **Synthesis** is drawing those
patterns out. The result is a model of a few abstract nodes that many accounts share, not a pile of the details each
account held.

**Concrete** is what one person said: "the drill broke". **Abstract** is the pattern it belongs to: "unsafe equipment".
You choose the abstract name; the tool never does, because only you can judge that two things which look different are
the same underneath, or that two which sound the same are not.

## An example

Three narratives, three concrete concerns:

- A crew says "the broken drill stopped the job".
- Another crew says "the cracked saw guard hurt a hand".
- A third says "the drill's cord was frayed".

Read together, they are one pattern: equipment that puts the crew at risk. Name it for the pattern, not for any one
account:

1. **Rename** the page that was the first account's name, so that it carries the abstract name. The page moves and every
   link and row that named it follows. Nothing is lost.
2. **Merge** each other page that names the same thing into it. Every link to the merged page now points to the abstract
   node, and the narratives still tell what each crew said.

Then look at the **recurrence** view: three narratives now reach one concern. That count is the pattern, and it is
what the analyst reads.

If two names only sound alike, leave them apart. "Broken drill" and "broken promise" share a word and nothing else.

## The commands

The `synthesise` stage offers `merge`, `rename`, `where-used`, `link-page`, `review`, `evidence`, `recurrence`, `remove-edge`, `set-status` and `index`. A `done` narrative stays `done` through `merge` and `rename`. When every narrative is coded, move the project there:

```text
uv run scat set-stage --to synthesise --by "Your Name"
```

Then, for the example:

```text
uv run scat where-used cracked-saw-guard
uv run scat rename broken-drill unsafe-equipment --plan
uv run scat rename broken-drill unsafe-equipment
uv run scat merge cracked-saw-guard unsafe-equipment
```

`where-used` shows where a name appears. Each of `rename` and `merge` takes `--plan`, which shows the change and writes
nothing. A merge keeps the surviving page's own text: what only the merged page said is yours to write into it, in your
own words, and `scat evidence unsafe-equipment` shows the narratives that you read for it. Afterwards run the check.

The [CLI reference](reference/cli.md) has the exact form of each command.

## What not to do

Do not add a node for every detail, or a field, or a link to be safe. A smaller number of nodes that many narratives
share is the better model: the caps set in planning are upper bounds, never targets.

## Where next

[Analysis](analysis.md): read the views of the finished model.
