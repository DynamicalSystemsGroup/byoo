# Direction: a glossary-complex case as a byoo example

Recorded 27 Dec 2026. This is a motivation, not scope: the chief engineer asked that it be kept as notes and not pursued yet (`work-packages/MISSION-2-decisions.md`).

## Why

byoo sits where several fields meet: institutional economics, AI engineering and control engineering. Each has its own reading of the same words, among them game, player, agent, rules, protocol, policy, state, turn, stability and institution. Building byoo's own glossary on 27 Dec showed the problem first-hand:
- "turn" means a conversation exchange in AI engineering;
- "policy" means something different in each of five fields;
- "institution" means rules to one school and enduring regularities to another.

The chief engineer meets this constantly in his work. His own answer elsewhere is the glossary complex: audiences, terms and sources as vertices, with canonical definitions as faces.

## What the crosswalk work showed

`docs/vocabulary/crosswalk/` holds byoo's terms against three fields, as a SKOS graph with one concept scheme per field, mapped explicitly, with a table generated from it and checked. Lessons for an example:
1. **Senses must be separate concepts,** not one entry with many notes. A shared label is the cause of bleed, not the cure.
2. **The mapping's strength is the information.** Same, close, broader, narrower, related: "related, not the same" is the one to watch.
3. **Every field concept needs a source,** or it drifts into the author's own reading.
4. **The everyday sense is a field too,** and the one that matters most for a general audience.
5. **A generated table keeps the human view honest.** Edit the graph, never the table.
6. **A glossary is already an ontology** in Gruber's broad sense (*Ontology*, 2009), which runs from simple glossaries to logical theories, and a crosswalk is the interoperability work ontologies exist for. A glossary-curation game would be byoo applied to its own name.

## Why it would make a good byoo game

A glossary curated by a team is itself a game:
- **World model:** terms, sources, audiences and definitions.
- **Rules:**
  - a definition needs a source and a locator;
  - only a person signs off a canonical definition;
  - several canonical definitions may stand.
- **Roles:**
  - curators, who propose;
  - reviewers;
  - the audience's steward, who signs off.
- **Metrics:** gaps, unsourced definitions, and terms an audience uses without a canonical definition.
- **Actuation:** publishing a context-specific glossary.
- **Observation:** new sources and new uses found in the fieldsite's documents.
- **Terraforming:** the people who use the terms curate them.

It would exercise every slot and hookup without domain expertise, and it would serve the chief engineer's own recurring need.

## Not yet

It is not in Mission 2's or Mission 3's scope. It is a candidate for the example cases once the glossary, the core and the documentation split are agreed.
