# Coupling of the five parts: a first hypothesis

A first cut, written before the research, for the chief engineer to react to. WP13 tests it and replaces it with D-2's coupling analysis (`MISSION-2.md`, R-17). It extends the first mission's process-domain coupling work (`coupling.ini`, `docs/coupling-build.md`) to all five parts.

**The rule it proposes.** A part refers to another only by name, in its declarations; no part's code calls another's; the base alone composes them; the references form no cycle.

## Class level: what each part's declarations refer to

Read across: the row's part refers to the column's.

| | Domain | Process | Metric vector | Logging policy | Role policy |
|---|---|---|---|---|---|
| **Domain ontology** | | none | none | none | none |
| **Process ontology** | kinds of fact its guards read and its steps may write | | only where an improvement rule is declared | none | **none** |
| **Metric vector** | the states its oracles evaluate | none | | none | none |
| **Logging policy** | none directly: event types from the base's event schema | likewise | likewise | | likewise |
| **Role policy** | none | action names | none | none | |

The references run one way: the domain is the root; the process and the metric vector refer to it; the role policy refers to the process's action names; the logging policy refers only to the base's event schema. There is no cycle.

## Where coupling would creep in

1. **Sign-offs held by a role.** The process declares a confirm action; the role policy grants it to a role. The process names no role.
2. **Separation of duty** (whoever authored may not confirm). This rule needs both the case's history and the actor, so it couples the two checks. Core role-based access control leaves it out, and so does Mission 2: it is future scope.
3. **Ownership** (only the case's owner may act). This makes a permission depend on domain state. Core permissions attach to actions, not to objects' contents, so ownership is future scope too.
4. **Improvement rules naming single metrics.** A rescoped metric vector would then break the process. A rule over the vector as a whole (elementwise or directional) is the looser form; a rule that names a metric is checked at assembly.
5. **A logging policy naming domain kinds.** Filtering on attributes of the event schema keeps the logging policy apart from the domain.

## Instance level: what each part binds to

| Part | Binds to | Through |
|---|---|---|
| Domain ontology | the systems that hold its facts | domain adapters |
| Process ontology | nothing outside; it runs in the base | none |
| Metric vector | oracles | the oracle interface |
| Logging policy | log stores | the store interface |
| Role policy | the identity and role authority | the authority interface |

An instance is a class, plus these four bindings, plus its cases' state. Each binding swaps on its own.

## At action time

1. **Identify.** The authority turns the credential into an identity and its roles. If it fails, the result is a refusal: credential not verified, or authority unreachable.
2. **Check.**
   - The role check (role policy, given the roles) and the state check (process, given the observed domain state) are evaluated independently.
   - They commute.
   - The action proceeds only if both permit, and a refusal reports every check that failed.
3. **Estimate.** Only where the process requires it, and only after both checks permit, the oracles estimate the change in the metric vector and the improvement rule is applied.
4. **Land** through the domain adapter.
5. **Log** as the logging policy says.

An operator's view is the intersection of the two checks' results, computed by the base.

## Open for WP13

- Whether the role policy also limits what a role may read (the primer leaves this open).
- Whether improvement rules may name single metrics.
- Whether the base owns the event schema outright, or each part contributes its event types to it.
