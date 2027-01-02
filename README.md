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

byoo has no installable base yet. What the repository holds is the executable specification (`spec/`, with its tests in `tests/`), Mission 2's architecture records (`notes/mission-2/`), and the records of the work. Mission 3 builds the base from the approved glossary and the specification; it started by deleting everything off its mission (work package WP18).

The first mission's base, version 0.1.0, is gone from the tree: its engine (`src/byoo`), its `byoo` command line and MCP surface, the SCAT and ANT pairings, the agentic process, the registry, the imported scat-tools and its guides and records. It is read in git, at the last commit before the pruning, and [`work-packages/WP18-pruning-list.md`](work-packages/WP18-pruning-list.md) lists each deleted part with the command that prints it. It was never on PyPI.

The documents are:

- [`MISSION-3.md`](MISSION-3.md), the scope of the work in hand;
- [`MISSION-2.md`](MISSION-2.md), the scope of the mission before it, which closed at phase 3;
- [`MISSION-2-primer.md`](MISSION-2-primer.md), the theory;
- [`MISSION-2-prior-art.md`](MISSION-2-prior-art.md), sources and earlier attempts.

## Getting started

There is nothing to install or run yet but the specification and its checks. byoo needs Python 3.12 or later and [uv](https://docs.astral.sh/uv/). From a clone of the repository:

    uv sync --frozen
    scripts/check.sh

`scripts/check.sh` runs the specification's tests, the `notes/mission-3` tests that need only the locked dependencies, and the checks (lint, format, lock, attribution, crosswalk, vocabulary); `--full` is the merge gate's tier.

## What is here

| Folder | What |
|---|---|
| `spec/` | The executable specification: the functional, logical and physical architecture as code |
| `tests/` | The specification's tests, and the tests of the checks |
| `notes/` | Mission 2's architecture and research records, the chief engineer's directions, Mission 3's inventory of the first mission's code |
| `work-packages/` | The records of the work: scopes, decisions, reviews, the pruning list |
| `docs/images/` | The three figures of the design |

## How it is built

Who builds byoo, and how: [`ORG.md`](ORG.md) and [`work-packages/README.md`](work-packages/README.md). Agents start at [`AGENTS.md`](AGENTS.md).

## Licence

Apache-2.0 for byoo. Some of the first mission's packages, removed by WP18, carried terms of their own; read them in git at the commit before the pruning, `f2d8fcec7685`, as [`work-packages/WP18-pruning-list.md`](work-packages/WP18-pruning-list.md) says.
