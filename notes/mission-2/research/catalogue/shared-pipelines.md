# Shared pipelines

1. **System.** Shared pipelines; private. Sources: the index's description only (a shared operating picture over a team's own canonical tool; its class: the sheet is authoritative, read and write; pipeline stages; the surface is where the team already works). The row is all there is; the outline is as thin, and everything not in the row is *(inferred)*.
2. **Domain ontology.** The sheet: the pipeline's records (rows, their fields), whose one authority is the team's own sheet; byoo reads and writes. *(Inferred)* Nothing else; the operating picture is a view of the sheet, derived.
3. **Process ontology.** *(Inferred.)* Pipeline stages a record moves through, each record a case, many at once; re-entry to an earlier stage allowed. AICC not named in the row; none assumed.
4. **Metric vector.** Empty: the row names no loss and the team's own judgment gates the stages *(inferred)*.
5. **Logging policy.** *(Inferred.)* Triggers from three sources: process events (stage moves), domain events (an edit to the sheet made outside byoo) and the base's own (refusals). Logged: row, field, actor, old and new value, time. The sheet holds only the current state, so the history goes to a store outside.
6. **Role policy.** *(Inferred.)* One role, team member, since the row names none; authority is whatever the team's tool already uses.
7. **Couplings.**
   - Role–process: every action granted to the one role.
   - Process–domain: a stage move writes the stage field of a row only; conditions observe fields of the row.
   - Domain–metric: none, empty vector.
   - Process–metric: none, empty vector.
   - Process–logging: stage moves and refusals.
   - Domain–logging: a sheet edit made outside byoo fires a log (outside change noticed, never overwritten).
8. **Persistence points.** Facts: the sheet, owned by the team. Events: a log store outside the instance. Attestations: none named. A refused confirm leaves the move deferred (the sheet is unchanged); a write to the sheet cannot be rolled back, so a write that lands is compensated by a further declared write.
9. **Surface.** Where the team already works: the operator sees the rows that are theirs to move, with the stages each may move to. MCP actions: `propose_move`, `confirm_move`; the command line mirrors them. A view inside the sheet itself is the row's point and is outside the base *(inferred)*.
10. **Misfits.**
    - Domain ontology and process–domain: people edit the sheet at any time, so outside change is constant, not exceptional; the base must notice it per field, which strains the domain part's adapter contract (whether a cell-level change counts) rather than the outline.
    - Surface: the in-sheet view is outside the base, and surfaces beyond MCP and the command line are a non-goal; this strains the surface against the operators' need to act where they already work.
    - Process ontology: a row, edited by anyone, may move stage without byoo; the stage becomes an observed fact, not one byoo owns. Expressible as a domain fact with an observed stage; the process then only guides.
