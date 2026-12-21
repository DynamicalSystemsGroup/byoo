# Mission amendment 1: two registries

Drafted by the ACE from the chief engineer's direction of Mon 21 Dec 2026, 08:24 to 08:28, and **approved by him as drafted on Mon 21 Dec 2026, 08:30** (both quoted in `MISSION-decisions.md`); `MISSION.md` carries it. The glossary's source is `/Users/z/Documents/GitHub/glossary-complex`. M2 is unchanged: this lands in M3.

## The change

The base is shown on **two registries**, not on two pairings:

- **Process-ontology registry**, three entries to start:
  1. **Agentic**: nearly autonomous work by agents; its weight is on how each decision is justified and logged.
  2. **Heavy human**: SCAT's process (stages, statuses, permissions, sign-offs).
  3. **Light**: the ANT process written from ant-rdf's practice (OD-9).
- **Domain-ontology registry**, three entries to start: **SCAT**, **ANT**, and the **glossary knowledge complex**
  (the chief engineer's literature-review glossary).
- **Each process ontology says when and why it would be used**: its attributes (for example who acts, agents or
  people; what a decision must carry to be admitted; how deep review goes; what is signed and by whom) are part of
  the process contract, so a tool's maker can choose a process by them.
- **Separability is shown on the matrix**: every process is tried with every domain (nine pairings). Each pairing
  either assembles with no coupling or is refused by assembly with a named reason. **Coupling rules are codified only
  where a pairing needs them**, through the base's generic mechanism, and live on the pairing, not in either
  registry.

## What it changes in `MISSION.md`

| Where | Now | Amended |
|---|---|---|
| Purpose | Two pairings test the claim (SCAT, ANT) | Two registries test it: three process ontologies, three domain ontologies, and the pairings between them |
| G4 | ANT as a pairing | Kept, as two registry entries (ANT's domain and its light process), read on at least two ant-rdf worked cases |
| new G6 | none | **The registries and the matrix**: both registries with their entries; process ontologies carry when-and-why attributes; the nine pairings assembled or refused with a named reason; at least one coupling codified on a pairing other than SCAT's own |
| G5, D-7 | Describes two pairings | Describes the registries and the matrix; a fourth entry can be added from D-7 alone |
| Non-goals | "Generality beyond the two pairings" | "Generality beyond the registries' entries"; the corpus catalogue stays a non-goal |
| new D-9 | none | The two registries, the attribute schema for process ontologies, the pairing matrix with each outcome, and the codified couplings |
| R-5 | The ANT pairing is assembled with no change to the base's code | Every registry entry is added, and every pairing assembled, with no change to the base's code (`diff` of the base across D-5 and D-9) |
| new R-13 | none | Each process ontology states its when-and-why attributes, and assembly refuses one that does not (checked by a broken instance) |

## Defaults (approved together, or pick any to change)

1. **The agentic process is written from byoo's own practice**: the supervisor-gated work packages, the decisions
   records quoted verbatim, the ACE and PM roles. The project runs on it today, so it is real, not invented.
2. **The glossary knowledge complex's source** is to be named by the chief engineer (candidates seen locally:
   `mission-twin-glossary`, which has `glossary.ttl` and term readiness, and `knowledgecomplex`). It is read, never
   written, like scat-tools and ant-rdf.
3. **Attributes are required on process ontologies only.** Domain ontologies may carry them; nothing requires it.
4. **M3 is re-cut**: WP5f (signatures, plan mode, atomic apply) first, because the agentic and heavy processes both
   need signatures; then WP6 (ANT's two entries), WP6b (the glossary domain, the agentic process, the attribute schema,
   the registries and the matrix), then WP7.
5. **"Registry" is logical first**: what an entry must supply and how it is found. Its physical form is a trade
   study inside WP6b, preferring a stable tool, as the architecture practice asks.
