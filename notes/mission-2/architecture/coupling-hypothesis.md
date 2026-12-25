# Coupling of the five parts: a first hypothesis

A first cut, written before the research, for the chief engineer to react to. WP13 tests it and replaces it with D-2's coupling analysis (`MISSION-2.md`, R-17). It generalises the first mission's process-domain coupling declaration (`coupling.ini`, `docs/coupling-build.md`) to every pair of parts that must meet.

![Dependency structure of a concrete byoo class](../../../docs/images/dependency-structure.svg)

**The rule it proposes.** No part refers to another. Where two parts must meet, a **coupling policy** joins them: a declaration of its own that refers to both by name. Everything is written in the base class's vocabulary, and the base alone composes the parts. Changing a part means revising only the coupling policies that name it.

## Class level: the parts

| Part | Says, in its own terms only |
|---|---|
| Domain ontology | Kinds of fact, their schemas and their authorities |
| Process ontology | Stages, steps, actions and guards over the process's own state (stage, step, AICC status) and over named conditions it does not define |
| Metric vector | Losses with typed inputs, tolerances, and a version |
| Logging policy | Which of the base's event types to log, when, how and where |
| Role policy | Role names, and how the authority's claims or groups map onto them |

## Class level: the coupling policies

| Coupling | Joins | Declares |
|---|---|---|
| Role–process | role policy, process ontology | Which roles may take which actions: role-based access control's permission assignment |
| Process–domain | process ontology, domain ontology | Which domain facts each named condition observes, and which kinds of fact each stage and step may write |
| Metric–domain | metric vector, domain ontology | Which domain state each loss's oracle evaluates: the conditioning map |
| Process–metric | process ontology, metric vector | Which actions need an estimated improvement, and under which rule |

There is no logging coupling: the logging policy names only the base's event types and filters on their attributes.

## Where coupling would still creep in

1. **Separation of duty** (whoever authored may not confirm). This needs both the case's history and the actor, so it would join the two checks. It is future scope.
2. **Ownership** (only the case's owner may act). This makes a permission depend on domain state. It is future scope too.
3. **Improvement rules naming single metrics.** A rule over the whole vector (elementwise or directional) survives a rescoped metric vector. A rule that names a metric breaks when that metric goes, and assembly catches it.

## Instance level: what each part binds to

| Part | Binds to | Through |
|---|---|---|
| Domain ontology | the systems that hold its facts | domain adapters |
| Process ontology | nothing outside; it runs in the base | none |
| Metric vector | oracles | the oracle interface |
| Logging policy | log stores | the store interface |
| Role policy | the identity and role authority | the authority interface |

Coupling policies bind nothing outside. An instance is a class, plus these four bindings, plus its cases' state. Each binding swaps on its own.

## At action time

1. **Identify.** The authority turns the credential into an identity and its roles.
2. **Check.**
   - **Role check:** the role policy with its role–process coupling.
   - **State check:** the process ontology with its process–domain coupling, reading the observed domain state through the adapters.
   - The base evaluates the two separately. They commute, and the action proceeds only if both permit; a refusal reports every check that failed.
3. **Estimate.** Only where the process–metric coupling requires it, and only after both checks permit: the metric–domain coupling feeds the oracles and the rule is applied.
4. **Land** through the domain adapter.
5. **Log** as the logging policy says.

## Open for WP13

- Whether the role policy also limits what a role may read.
- Whether improvement rules may name single metrics.
- Whether the base owns the event schema outright, or each part contributes its event types to it.
- Whether a coupling policy belongs to the class or can be shared between classes that share parts.
