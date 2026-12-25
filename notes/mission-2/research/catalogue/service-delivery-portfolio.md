# Service delivery and portfolio

1. **System.** Service delivery and portfolio; private. The index's description only (`MISSION-2-prior-art.md`, "Ad hoc instances"); nothing else was read. Anything marked *(inferred)* is the outline's guess.
2. **Domain ontology.** Not stated beyond the row's mentions: delivery or portfolio stages, projects and objectives. *(inferred)*: projects and their stage in a tracker; objectives in a register; byoo reads both, and writes the record of a stage move *(inferred)*.
3. **Process ontology.** A lifecycle: the delivery or portfolio stages, looping (row). Hard gates between stages (row). The stage names, the guards and the AICC pairing are not given; AICC is *(inferred)* absent or a human gate only.
4. **Metric vector.** One loss from the row: projects without traced objectives (a count). The oracle is a trace check from project to objective *(inferred)*. Whether it must improve or only informs is not given by the row.
5. **Logging policy.** Not in the row. *(inferred)*: triggers are stage transitions and refused gate crossings; logged: project, stage, actor, time.
6. **Role policy.** Not in the row. *(inferred)* one role at least: the gate-keeper. Identity authority unknown.
7. **Couplings.**
   - Role–process: *(inferred)* the gate-keeper passes the hard gates.
   - Process–domain: gates observe project and objective facts *(inferred)*; a stage move writes the record of the move *(inferred)*.
   - Domain–metric: the oracle reads projects and their objective links *(inferred)*.
   - Process–metric: none known; the row names the metric only.
   - Process–logging: transitions and refusals *(inferred)*.
   - Domain–logging: none known.
8. **Persistence points.** Not in the row. *(inferred)*: projects in the tracker; events in an external log. A refused gate leaves the project in its stage (deferred).
9. **Surface.** Not in the row. *(inferred)*: a view of projects by stage and those lacking objectives; actions to propose and confirm a stage move, mirrored on the command line.
10. **Misfits.** none: checked a looping lifecycle with hard gates, one count-valued loss and declared writes (G3) against the five parts and six couplings; the row is too thin to show a strain.
