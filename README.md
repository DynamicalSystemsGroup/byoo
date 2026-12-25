# byoo

byoo turns a standard operating procedure (SOP) into a service that helps the people and agents who carry it out. It is an abstract base class for MCP servers that serve the SOP role in an organisation: bring your own ontology, and byoo provides the mechanism.

![The three levels: the abstract byoo base class; a concrete class with its five parts; a deployed instance, a working MCP server in an action situation with operators and systems.](docs/images/abstraction-levels.svg)

- **byoo**, the abstract base class, holds the mechanism and no policy.
- **A concrete class** equips it with five parts, joined by coupling policies so that no part depends on another:
  - a domain ontology (the state space);
  - a process ontology (lifecycle and AICC state machines that decide which actions are admissible, with guidance);
  - a metric vector (losses that stand in for the organisation's goals);
  - a logging policy (what triggers a log, what is logged when it fires, how and where);
  - a role policy (which roles may take which actions, in standard role-based access control kept minimal; identities and role assignments come from an upstream authority).
- **A deployed instance** is a running MCP server of one class, in one situation. A class can have any number of instances.

Operators use an instance together to coordinate the work that regulates the real world. byoo's job is to make the right way the easy way: show each operator what is theirs to do and why, given the state and their role, refuse what a MUST forbids, warn on what a SHOULD discourages, and record what was done.

![A byoo instance in its action arena: operators coordinate through its MCP server; machine systems on the left; sensors, actuators and the real world on the right; command and the custodian in the background.](docs/images/action-arena.svg)

## Status

Version 0.1.0 is the first mission's base. It supports RDF domain ontologies and flat process ontologies, ships the SCAT and ANT pairings and an agentic process on a glossary, and serves them over a command line and MCP. It is not yet on PyPI (#31).

Mission 2 refactors byoo to the design above. The documents are:

- [`MISSION-2.md`](MISSION-2.md), the scope;
- [`MISSION-2-primer.md`](MISSION-2-primer.md), the theory;
- [`MISSION-2-prior-art.md`](MISSION-2-prior-art.md), sources and earlier attempts.

## Getting started

byoo needs Python 3.12 or later and [uv](https://docs.astral.sh/uv/). From a clone of the repository:

    uv sync --frozen --all-packages

Then follow a getting-started path in the guide, [`docs/guide/README.md`](docs/guide/README.md). The agentic path, [`docs/guide/agentic.md`](docs/guide/agentic.md), is the shortest. The 0.1.0 guides use the first mission's terms: a *pairing* is a concrete class, and their *operator* guide is about hosting, which Mission 2 gives to the custodian.

## Packages

| Package | Where | What |
|---|---|---|
| `byoo` | `src/byoo/` | The base |
| `byoo-surface` | `packages/byoo-surface/` | The command line and MCP surface over the base |
| `byoo-registry` | `packages/byoo-registry/` | The registry of entries and pairings |
| `byoo-agentic`, `byoo-ant`, `byoo-glossary` | `packages/*-entry/` | Example process and domain entries |
| `scat-tools` | `packages/scat-tools/` | The SCAT tools, imported at `ae1ba7d` |

## How it is built

The chief engineer owns the product. Agents do the work in supervisor-gated work packages; see [`ORG.md`](ORG.md) and [`work-packages/README.md`](work-packages/README.md).

## Licence

Apache-2.0 for byoo. Some packages carry their own terms (`byoo-ant` adds CC0-1.0 and CC-BY-4.0 for its data); the imported scat-tools has no licence file upstream, which is still open.
