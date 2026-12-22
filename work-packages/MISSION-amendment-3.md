# Mission amendment 3: an operating surface and data products

Drafted by the ACE from the chief engineer's direction and decision of Mon 21 Dec 2026, 19:17 (both quoted in `MISSION-decisions.md`): "lift it now, add the operating surface", after his stated end use, "at the end of the day i need to actually use byoo to set processes, then operationalize them to produce and maintain useful data products". **In force from that decision.** The detail below is the ACE's, under the mandate. WP6f's scope settles it, and a choice that changes the problem goes back to him.

## The change

byoo stops being only a library that a tool's maker assembles in code. It gains a **minimal operating surface**, generic over pairings, through which a person or an agent can:

1. **Set a process**: choose a process and a domain from the registries (or bring one's own), assemble the pairing, and start an instance with its store.
2. **Operate it**: read the state and its findings, trial an action, land it with its attachments (signatures, justifications), waive a finding, and read the trajectory. Every call goes through the base's step, so the process ontology governs it.
3. **Produce and maintain data products**: export the instance's records in a stated form (for example Turtle and Markdown), kept current as actions land, with the provenance that the trajectory records.

The surface is **one operations layer over the base** with two thin adapters on top:
- an **MCP server** generated from any assembled pairing, so that agents operate it (SCAT's `mcp_server/` is the pattern, made generic);
- a **command line** for people.

Neither adapter holds process content: its tools and commands are derived from the pairing's declarations.

## What it changes in `MISSION.md`

| Where | Now | Amended |
|---|---|---|
| Non-goals | "New interfaces, performance work and releases" | "Performance work and releases. A graphical interface, hosting, and publishing packages are out. The operating surface of G8 is in (amendment 3)" |
| new G8 | none | **Usable in operation.** A person or an agent sets a process, operates it, and produces and maintains a data product through a generic operating surface (MCP and command line) that holds no process content |
| new D-11 | none | **The operating surface**: the operations layer, the MCP adapter, the command line, and data-product export, with a worked instance run end to end on a registry pairing |
| new R-15 | none | Every operation of the surface goes through the base's step, and none holds pairing vocabulary or policy (R-1, R-2 extended to the surface). One instance per process kind (heavy, light, agentic) is set up, operated and exported through the surface. Checked by tests and the vocabulary scan over the surface's code |
| Good enough | R-1 to R-14; D-1 to D-10 | R-1 to R-15; D-1 to D-11 |

## Plan

A new package, **WP6f (the operating surface)**, after WP6, since it needs SCAT and ANT as two real pairings to stay generic. It runs alongside WP6b and lands before WP6e, so user testing exercises real use through the surface. The chief engineer's literature review on the glossary complex is its motivating case. M3 becomes WP5f (accepted), WP6, WP6b, WP6c, WP6d, WP6f, WP6e and WP7. Scope rises from 18 to 19.

## Agent's defaults (the ACE's, under the mandate)

1. A dependency the surface leans on, such as the MCP library already locked for SCAT, is chosen by R-12's recorded trade study, with stable tools first.
2. Export forms: Turtle (the canonical model) and Markdown (readable), with others as candidates.
3. The surface runs locally, installed with `uv`, with no hosting and no release.
