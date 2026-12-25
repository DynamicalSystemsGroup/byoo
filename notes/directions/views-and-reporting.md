# Views and reporting: how meaning comes in and how state goes out

Future scope, set by the chief engineer on 25 Dec 2026 (direction 37 in `notes/inputs/next-mission-directions.md`). Both are quality-of-life features outside Mission 2; the contracts must not preclude them.

## Upstream: the glossary view

A glossary, where one exists, lives in a concrete class's domain ontology. It serves the purpose of a data dictionary: a stable view of what the data in the model means, in this service, rather than universal definitions. The service conditions on it. Extracting and surfacing it as a view is future work, because how it is extracted depends on what kind of model the concrete domain model is (RDF, SysML v2, relational, document).

## Downstream: reporting to other data products (CA/CP)

Continuous analysis and publication is an automated reporting stream that feeds another data product: how other systems get briefed information about the state of a byoo service. Mission 2 assumes that a byoo instance will write to another system or be queried by one, and keeps that open in its contracts (scope R-1); building the streams is future work.
