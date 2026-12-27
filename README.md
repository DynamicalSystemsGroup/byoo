# byoo

byoo turns a standard operating procedure (SOP) into a service that helps the people and agents who carry it out. Mission 2 is making it an abstract base class for MCP servers that serve the SOP role in an organisation: bring your own ontology, and byoo provides the mechanism. The design, in brief:

![The three levels: the abstract byoo base class; a concrete class with its five parts; a deployed instance, a working MCP server in an action situation with operators and systems.](docs/images/abstraction-levels.svg)

- **byoo**, the abstract base class, holds the mechanism and no policy.
- **A concrete class** equips it with five parts, joined by coupling policies so that no part depends on another:
  - a domain ontology (the state space);
  - a process ontology (lifecycle and AICC state machines that decide which actions are admissible, with guidance);
  - a metric vector (losses that stand in for the organisation's goals);
  - a logging policy (what triggers a log, what is logged when it fires, how and where);
  - a role policy (roles mapped from an upstream identity and role authority; core role-based access control, kept minimal).
- **A deployed instance** is a running MCP server of one class, in one situation. A class can have any number of instances.

Operators use an instance together to coordinate the work that regulates the real world. Mission 2 builds byoo to make the right way the easy way: to show each operator the actions open to them and why, given the state and their role, and, where the class declares a rule for it, how each would move the losses. The operators choose, and close the loop. byoo refuses what a MUST forbids, warns on what a SHOULD discourages, and logs what its policy names.

![A byoo instance in its action arena: operators coordinate through its MCP server; machine systems on the left; sensors, actuators and the real world on the right; command and the custodian in the background.](docs/images/action-arena.svg)

## Status

Version 0.1.0 is the first mission's base, closed as delivered. It supports RDF domain ontologies and flat process ontologies, ships the SCAT and ANT pairings and an agentic process on a glossary, and serves them over the `byoo` command line and MCP. It is not yet on PyPI (#31).

Mission 2, the work in hand, supersedes the first mission and builds the design above from 0.1.0, aiming at a minimum viable product; until it lands, 0.1.0 is what runs. The documents are:

- [`MISSION-2.md`](MISSION-2.md), the scope;
- [`MISSION-2-primer.md`](MISSION-2-primer.md), the theory;
- [`MISSION-2-prior-art.md`](MISSION-2-prior-art.md), sources and earlier attempts.

## Getting started

byoo needs Python 3.12 or later and [uv](https://docs.astral.sh/uv/). From a clone of the repository:

    uv sync --frozen --all-packages
    uv run byoo --help

Then follow a getting-started path in the guide, [`docs/guide/README.md`](docs/guide/README.md), such as the agentic one, [`docs/guide/agentic.md`](docs/guide/agentic.md). The 0.1.0 guides use the first mission's terms: a *pairing* is a concrete class, an *entry* a package that supplies a process or a domain, and their *operator* guide is about hosting, which Mission 2 gives to the custodian.

## Packages

| Package | Where | What |
|---|---|---|
| `byoo` | `src/byoo/` | The base |
| `byoo-surface` | `packages/byoo-surface/` | The `byoo` command and MCP server over the base (the first mission's package name) |
| `byoo-registry` | `packages/byoo-registry/` | The registry of entries and pairings |
| `byoo-agentic`, `byoo-ant`, `byoo-glossary` | `packages/*-entry/` | Example process and domain entries |
| `scat-tools` | `packages/scat-tools/` | The SCAT tools, imported at `ae1ba7d` |

## How it is built

Who builds byoo, and how: [`ORG.md`](ORG.md) and [`work-packages/README.md`](work-packages/README.md). Agents start at [`AGENTS.md`](AGENTS.md).

## Licence

Apache-2.0 for byoo. Some packages carry their own terms (`byoo-ant` adds CC0-1.0 and CC-BY-4.0 for its data); the imported scat-tools has no licence file upstream, which is still open.
