# Glossaries

1. **System.** Glossaries; private; the index's description only (no public source is named). Everything beyond the row is inferred and marked.
2. **Domain ontology.** Terms, sources and audiences (row). The row describes a master glossary with per-audience views, terms with coordinates and readiness, and an authoritative terminology register. Authority: the register for admitted terms (row); sources for anchors (inferred). byoo writes terms and observes sources. Views are derived, not stored (inferred).
3. **Process ontology.** Stages: propose, rule, admit (row). AICC between term owner (substance) and editor (form) (row). Guards: a term is admitted only when ruled and ready (inferred). Re-entry of an admitted term for revision: inferred.
4. **Metric vector.** Terms not ready, uncited anchors (row), two losses. Oracles: counts over the register and its sources (inferred). Requires improvement or informs: not stated; inferred as informing.
5. **Logging policy.** Triggers (inferred): a term proposed, ruled, admitted, any refusal. Logged: term, actor, time, content hash.
6. **Role policy.** Term owner and editor (row). Authority: not stated; open.
7. **Couplings.** Role–process: the owner proposes, the editor rules (inferred from the row's AICC split). Process–domain: admit writes to the register; propose and rule write drafts (inferred). Domain–metric: readiness and anchor citation of terms. Process–metric: none if the metrics only inform (inferred). Process–logging: stage events. Domain–logging: none beyond the base's.
8. **Persistence points.** Terms in the register (owner: the register, inferred). Events in an append-only store (inferred). A refused confirm leaves the term proposed or ruled, not admitted.
9. **Surface.** The operator's list of terms awaiting a ruling or admission, and per-audience views (row). MCP actions `propose_term`, `rule_term`, `admit_term`; the CLI mirrors them (inferred).
10. **Misfits.** The row says "several" governed glossaries; one class has one domain ontology, so several glossaries are several instances or several kinds of fact, a strain on the domain ontology not settled by the row. Per-audience views are derived reads, which the form lacks a place for; they sit under heading 9 only. Beyond that, none found on the row's evidence; the row is thin, so this is a weak check.
