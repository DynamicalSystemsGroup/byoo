# Letters of support

1. **System.** Letters of support; private. The index's description only (`MISSION-2-prior-art.md`, "Ad hoc instances"); nothing else was read. Anything marked *(inferred)* below is the outline's guess, not known.
2. **Domain ontology.** Facts, quotes and sources, the kinds the row names; the letter is a derived fact whose inputs are those three (R-6) *(inferred)*. Authority for each is not in the row; *(inferred)*: one recorded-fact store per kind. byoo reads facts, quotes and sources and writes the letter.
3. **Process ontology.** The row gives "ask, ingest, conform, confirm": these are the steps of the AICC loop inside a lifecycle stage (G2), not stages. The lifecycle stages are not in the row. AICC sits between signer (substance) and drafter (form). *(inferred)*: a rejected confirm returns to conform, which is AICC re-entry.
4. **Metric vector.** One loss from the row: untraced sentences (a count). Oracle: a trace check of the letter against its sources *(inferred)*. Whether it informs or must improve is not stated.
5. **Logging policy.** Not in the row. *(inferred)*: triggers are ask, ingest, conform, confirm and base refusals; logged: letter, actor, the sources behind each sentence, content hash.
6. **Role policy.** Two roles from the row: signer, drafter. Identity authority is not in the row.
7. **Couplings.**
   - Role–process: the signer confirms, the drafter conforms *(from the AICC roles)*.
   - Process–domain: ingest writes facts, quotes and sources *(inferred)*; conform and confirm write the letter; confirm is guarded by a condition over observed state, every sentence of the letter having a source *(inferred)*, with SHACL as the conform check.
   - Domain–metric: the trace oracle reads the letter's sentences and the sources *(inferred)*.
   - Process–metric: none known; the row names the metric, not a rule on it.
   - Process–logging: the triggers in 5.
   - Domain–logging: none known; the row says nothing of events in the domain.
8. **Persistence points.** Not in the row. *(inferred)*: facts, quotes and sources in recorded-fact stores; the letter in the drafter's store; events in an external log. A refused confirm leaves the letter staged *(inferred)*.
9. **Surface.** Not in the row. *(inferred)*: the drafter's list of letters awaiting the signer; actions `ask`, `ingest`, `conform`, `confirm`, mirrored on the command line.
10. **Misfits.** none: checked the five parts and the couplings against the row's words (a derived fact with inputs, an AICC loop, two roles, one count-valued loss); the row is too thin to show a strain, and the inferred lines are the outline's, not the system's.
