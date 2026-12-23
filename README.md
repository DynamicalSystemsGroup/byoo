# byoo

An abstract base for ontology-governed models. Give it a **process ontology** (how a model may change, when, and by whom) and a **domain ontology** (what a model may contain), and it becomes a concrete tool. Running that tool's process creates and maintains a model instance.

It is derived from SCAT and tested against two pairings: SCAT and ANT (ant-rdf).

**Status:** the base, the SCAT and ANT entries and a hosted operating surface exist and are tested; version 0.1.0 is not yet published. To use it, start at `docs/guide/README.md`. See `AGENTS.md` for how work proceeds here.

| Where | What |
|---|---|
| `docs/guide/` | The user's documents: getting started, by process kind (start at `docs/guide/README.md`) |
| `MISSION.md` | The mission: scope of work (draft) |
| `ORG.md` | How the team runs: chief engineer, ACE, PM, activity-specific agents |
| `work-packages/` | The build's record: index, decisions, scopes, reviews |
| `notes/architecture-practice.md` | Functional, logical and physical architecture; reuse of stable tools |
| `notes/inputs/` | The analyses the mission was drawn from |
| `notes/directions/` | Future directions and candidate pairings |
| `glossary.yaml` | The terms |
