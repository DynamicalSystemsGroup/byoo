# Reference

> **Superseded.** This page describes byoo 0.1.0, the first mission's surface; `MISSION-2.md` replaces it (deliverable D-8). Here *operator* means the person who runs the service, whom Mission 2 calls the custodian.

The operations the surface offers for each installed pairing, with their parameters and returns, and each pairing's attributes. Every page is rendered from the surface's `describe` (the list `byoo --installed <pairing> describe --entry <pairing> --json` prints and the MCP adapter's `tools/list` gives), over the installed pairing alone: no instance, no binding. Do not edit these pages by hand; regenerate them from the repository root with

    uv run --frozen --all-packages python docs/reference/generate.py

## Installed pairings

| Pairing | Operations of its own | Attributes |
|---|---|---|
| [ant](ant.md) | 9 | 4 keys |
| [scat](scat.md) | 33 | none stated |

The [generic operations](generic.md) (26) are offered for every pairing.

## On the command line

Each of these runs as shown, with no instance and no identity:

```bash
byoo --installed ant --installed scat entries
byoo --installed ant attributes --entry ant
byoo --installed ant describe --entry ant --json
byoo --installed scat attributes --entry scat
byoo --installed scat describe --entry scat --json
```

## Reading these pages

- An operation named `act.<action>` runs a declared action; `read.<reader>` runs a declared reader; `surface.<name>` is a generic operation. On the command line `act.code` is `act code` and `surface.state` is `state`; over MCP the name is the tool's name.
- Required marks a parameter the layer itself needs to run the call: a call without it, or with an argument the operation does not name, is answered with the surface's error `surface:bad-arguments` before the base is asked. These are the parameters the MCP input schema lists as required and the command line marks "(required)". An optional parameter may be left out.
- A call whose arguments hold more than 100000 values in all (each scalar and each container counted once, keys not counted) is answered with `surface:bad-arguments` before any value is read; the store setting `call_values` (variable `BYOO_SURFACE_CALL_VALUES`, 1 to 10^9) raises or lowers the limit.
- A declared attachment (kind `attachment`) is the pairing's, supplied with the act. Its cell gives the pairing's declaration: "declared required; checked by the base when the act lands, not before" or "declared optional". The layer never refuses a call for a missing attachment; the base refuses a landing that lacks a required one, and lists the missing ones at a trial.
- Text is shown as `describe` states it: markup characters are escaped so that they show literally, and a control character, a leading or trailing space, or a quote inside a quoted item is shown as `\u{hex}`; the items of a citation are each quoted.
- The refusals an operation can answer are not listed: `describe` does not state them.
