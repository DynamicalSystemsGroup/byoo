# Architecture practice: conceptual, functional, logical, physical

Standing guidance for every package. The chief engineer, 2026-12-20, verbatim: "most of our work is functional (how the
system is intended to behave), and we make some logical architecture in service of that functional architecture, we
leave the actual implementation pretty free. let's make sure to reuse stable available tools when possible. that
means desk research, alternatives explored, trade studies, etc."

## Four levels, four degrees of commitment

Mission 2 builds the architecture level by level, conceptual to physical (CON-26). The functional level is done
only when the logical one derives from it without invention (CON-27), and `notes/mission-2/functional/README.md`
maps each of his rulings to where it is stated. The first mission's levels are its own records (`MISSION.md`).

| Level | What it says | How firmly it is held | Where it lives |
|---|---|---|---|
| **Conceptual** | What byoo is, to a layman and to a control engineer: an enacted SOP whose operators, human and machine, close the loop on a world byoo does not own | Firm. Every functional requirement traces to it | `notes/mission-2/functional/conceptual.md` (CON-n, each with its ruling) |
| **Functional** | How the system is intended to behave, as mathematics: the parts, their couplings, the resolution, the influence diagram and the game; abstract types kept apart from concrete and bound ones | Firm. This is what scopes, requirements and tests are written against | `MISSION-2.md`; `notes/mission-2/functional/` (spec, requirements, figures); the executable spec `spec/functional/` and `tests/functional/` |
| **Logical** | The modules that serve the behaviour: each policy a slot that works while it meets its data standard and the types on every wire match (CON-28), with the boundaries to command, custodian, operators and world | Firm only where the functional level needs it. Changed by a recorded call | WP14d; what the functional level leaves to it, `notes/mission-2/functional/spec.md` section 7.3; interfaces in the contracts |
| **Physical** | The implementation: abstract base classes and worked examples (CON-29), languages, libraries, storage formats, services | Free. Chosen per need, by the process below, and replaceable behind the logical interfaces | Trade-study records; `pyproject.toml`; the code |

A requirement says what, at the functional or logical level. It does not name a library, a format or an engine
unless a recorded trade study chose one and the requirement exists to hold that choice.

## Reuse stable, available tools

Nothing is built that a stable, available tool already does well enough. Stable means maintained, released, licensed
for our use, and with a user base beyond us. The options include our own released tools (scat-tools, ant-rdf, gds-core,
tradespace) and the wider ecosystem (rdflib, pySHACL, pydantic, and others the research turns up).

## How a physical choice is made

Any physical choice that matters enough to be hard to undo (a canonical store, a conformance engine, a serialization,
a dependency the base's interfaces lean on) follows these steps, recorded in the package that needs it:

1. **Desk research.** What exists and its state: maintenance, licence, maturity, fit. Sources cited.
2. **Alternatives.** At least two real options, including "reuse as is" and, where honest, "build". Each is stated
   concretely enough to score.
3. **Trade study.** Criteria from the functional and logical requirements, with weights stated. Every alternative is
   scored with reasons. A robustness check shows which weights or scores would flip the result. Pattern:
   `notes/inputs/trade-study-abstract-vs-fork.md` and its script.
4. **Decision.** A logged call by the ACE, or the chief engineer's where it changes the mission. The record keeps the
   losing options and what would trigger revisiting them.

Small or easily reversed choices are defaults, noted where the review will see them.

This is the research spike → decide → build → quality control → integrate → review-the-cascade lifecycle of
tradespace (`PM-BRIEF.md`, "Bigger candidate edits run the full lifecycle") applied to the physical level. D-6
(the storage trade-off record) is its first instance.
