# Mission: decisions log (BYOO)

| When (Europe/Paris) | Item | Supervisor's words (verbatim) | Effect on the scope |
|---|---|---|---|
| Sat 19 Dec 2026, 18:17 | Direction | "let's go toward a byoo model based on scat as the most mature. We can use scat and ant-RDF as test cases: we want to be able to support those ontologies with the new byoo version." | Purpose, G1–G3 |
| Sat 19 Dec 2026, 18:20 | Form | "It's premature to write a spec. I want you to write a scope of work instead." | Scope of work, not specification |
| Sat 19 Dec 2026, 18:28 | OD-1 | "We can do any ant materials semiotic reading in the tool by equipping an appropriately conformed ontology. We may need to make some updates to how the ant ontology is implemented to conform to the domain ontology of the base class." | G3, D-4, R-3, R-4 |
| Sat 19 Dec 2026, 18:28 | OD-2 | "New repo" | Header (Home) |
| Sat 19 Dec 2026, 18:28 | OD-3 | "Markdown may be a local partial cache for the source content, it can be the canonical content for our rendered model. We allow some flexibility in implementation details to explore trade offs on UX, performance, verifiability, traceability" | Purpose, D-7, R-8 |
| Sat 19 Dec 2026, 18:31 | OD-4 | "Domains can supply their own constraints also templates, guidance, rules etc. I'm imagining the meta model is an abstract base class but the domain ontology is also a class, and you need an instance of it as a parameter to make a concrete class. Then you run the process ontology lifecycle to create and maintain a model instance." | OD-4; the layering to be confirmed (explain-back pending) |
| Sat 19 Dec 2026, 18:35 | OD-5 | "I think the lifecycle engine is also a parameter. I'm think our abstract base class calls for two parameters which are ontologies. One is a process ontology and one is a domain ontology" | Purpose, G1, G2, R-1, non-goals |
| Sat 19 Dec 2026, 18:38 | Mechanism vs policy | "Requirements setting rules like who has permission to write done belong in the process ontology. That's a generic identity+permission construct we don't want to impose on the abstract base class a specific policy. The rule is part of the process ontology" | Purpose, R-9 |
| Sat 19 Dec 2026, 19:40 | Framing | "The abstract class is there to hold the logical separation between the data (domain ontology) and how the data changes (process ontology). It's a generalized dynamical system with a statespace and an admissible action set. The domain ontology characteristizes the statespace and the process ontology characteristizes the admissible actions" | Purpose |
| Sat 19 Dec 2026, 13:42 (New York) | Trajectory storage | "Yes." Taken as answering whether storage of the trajectory belongs to the storage trade-off record. The separate question (process state as its own factor X_D × X_P, or as fields in D's records) is carried as OD-8. | D-6 |
| Sat 19 Dec 2026, 13:42 (New York) | Revision | "Now I'd like you to revisit our scope of work. We're attempting to hone in on what we want to build" | Scope rewritten as v2 (now `MISSION.md`); v1 was not carried into the seed |
| Sat 19 Dec 2026, 14:25 (New York) | OD-2 / OD-6 | "Public repo"; "Dynamical systems group"; name chosen from plain options: "byoo" | Header (Home); OD-6 |

Open: OD-7 (approval record), OD-8 (where process state lives), OD-9 (the process ontology for the ANT pairing). The scope stays a draft until it is approved by the record OD-7 sets.
