# Letters of support

1. **System.** Letters of support; private. The index's description only (`MISSION-2-prior-art.md`, "Ad hoc instances"); nothing else was read. Anything marked *(inferred)* below is the outline's guess, not known.
2. **Domain ontology.** Facts, quotes and sources, the kinds the row names. Authority for each is not in the row; *(inferred)*: a store of recorded facts and prose, with one authority per kind. byoo reads facts, quotes and sources, and writes the compiled letter as a view. Nothing further is known.
3. **Process ontology.** The row gives the build order: ask, ingest, conform, confirm *(taken as stages)*. AICC sits between signer (substance) and drafter (form). Loops, guards and re-entry are not in the row; *(inferred)*: a rejected confirm returns to conform.
4. **Metric vector.** One loss from the row: untraced sentences, a count of sentences with no source. Oracle: a trace check over the letter against the sources *(inferred)*. Whether it must improve before confirm or only informs is not stated; *(inferred)*: it must reach zero to confirm.
5. **Logging policy.** Not in the row. *(inferred)*: triggers are ask, ingest, conform, confirm, and base refusals; logged: letter, actor, the sources behind each sentence, content hash.
6. **Role policy.** Two roles from the row: signer, drafter. Identity authority is not in the row.
7. **Couplings.**
   - Role–process: the signer confirms, the drafter conforms *(from AICC roles)*.
   - Process–domain: ingest writes facts, quotes and sources; conform and confirm write the letter view *(inferred)*.
   - Domain–metric: the trace oracle reads the letter's sentences and the sources *(inferred)*.
   - Process–metric: confirm requires no untraced sentences *(inferred)*.
   - Process–logging: the triggers in 5.
   - Domain–logging: none known; the row says nothing of events in the domain.
8. **Persistence points.** Not in the row. *(inferred)*: facts, quotes and sources in a recorded-fact store; the letter as a view of them; events in an external log. A refused confirm leaves the letter staged *(inferred)*; the row does not say.
9. **Surface.** Not in the row. *(inferred)*: the drafter's list of letters awaiting the signer; actions `ask`, `ingest`, `conform`, `confirm`, mirrored on the command line.
10. **Misfits.** None found, but little was checkable: the row is the only source, so every part beyond the row's own words is inferred. Strains if the row's "views of recorded facts" means views computed on read: domain (a derived kind of fact, process–domain), which the form has no way to say.
