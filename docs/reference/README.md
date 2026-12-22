# Reference

The operations the surface offers for each installed pairing, with their parameters and returns, and each pairing's attributes. Every page is rendered from the surface's `describe` (the list `byoo-surface describe --entry <pairing> --json` prints and the MCP adapter's `tools/list` gives), over the installed pairing alone: no instance, no binding. Do not edit these pages by hand; regenerate them from the repository root with

    uv run --frozen --all-packages python docs/reference/generate.py

## Installed pairings

| Pairing | Operations of its own | Attributes |
|---|---|---|
| [ant](ant.md) | 9 | 4 keys |
| [scat](scat.md) | 33 | none stated |

The [generic operations](generic.md) (24) are offered for every pairing.

## Reading these pages

- An operation named `act.<action>` runs a declared action; `read.<reader>` runs a declared reader; `surface.<name>` is a generic operation. On the command line `act.code` is `act code` and `surface.state` is `state`; over MCP the name is the tool's name.
- Required describes and never gates: nothing is refused before the base for a missing parameter. The base checks a declared attachment when an action lands and lists the missing ones at a trial.
- Text is shown as `describe` states it: markup characters are escaped so that they show literally, and a control character is shown as `\u{hex}`.
- The refusals an operation can answer are not listed: `describe` does not state them.
