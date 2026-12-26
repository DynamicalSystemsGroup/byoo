# Contracts and operations

1. **System.** Contracts and operations; a public part and a private part. Public sources: the `vendor-fraud-review-formal` repository (<https://github.com/mzargham/vendor-fraud-review-formal>: its README, the SysML model, the recorded runs and the judgment record). Its example data is fabricated, as the repository says. The private part (evidence-chain contract negotiation): the index's description only, with no further detail here; this outline casts the public part, a review operation, and says nothing of the negotiation. Content beyond the repository is *(inferred)*.
2. **Domain ontology.**
   - Oracle-service readings (extraction confidence, sensitive-data detection, vendor risk, and the consensus metrics: dissent fraction and undecodability): each oracle's own service, byoo observes them as domain facts with source and time.
   - The run's record (readings each gate read, gate decisions, obligations raised and discharged, whether the output was emitted): the run record as RDF, byoo reads and writes.
   - Obligations discharged (reviews performed, escalation, approval given): the system or person acting; byoo observes the report.
3. **Process ontology.** One review per case. Stages from the model's run states: running, then stopped (on an escalation) or completed (on proceeding). Steps: gather readings, apply the gates (each a process–domain guard of the form observed reading implies obligation), discharge obligations, emit or withhold the output. Obligations are human review, expert review, stop and escalate, and human approval. AICC at human approval, between the approver (substance) and the operator or agent who prepared the summary (form). A stopped run may be re-entered when the escalation target's response arrives as observed domain state *(inferred; the repository has no re-entry)*.
4. **Metric vector.** Empty: the consensus metrics are readings the gates observe as domain facts, not losses with a tolerance to be held; the procedure is gated by thresholds and people, and no improvement is sought *(inferred)*.
5. **Logging policy.** Triggers: a reading taken, a gate fired, an obligation raised, an obligation discharged, a stop, an emission, a refusal. Logged: the reading and its oracle, the gate and threshold, actor, time. The repository's Track (RDF, queried for auditability, governance, learning, debugging and trust) is both its run record and its event log; here the events go to the outside log store (G5) and the Track is read as the domain run record *(inferred)*.
6. **Role policy.** Roles: operator, human reviewer, expert reviewer, approver; the escalation target is another system, not a role of the instance. Authority: *(inferred)* the organisation's directory.
7. **Couplings.**
   - Role–process: the approver confirms approval; reviewers confirm their reviews.
   - Process–domain: conditions observe each reading against its threshold; the discharge steps write the run record only.
   - Domain–metric: none, empty vector.
   - Process–metric: none, empty vector.
   - Process–logging: the triggers above.
   - Domain–logging: a reading that changes after being taken fires a log.
8. **Persistence points.** Readings: the oracles' services. Run record and attestations: the Track as RDF graphs, owned by the operations team *(inferred)*. Events: the outside log store (G5), or the Track where the repository's own Track serves as both. A refused approval confirm leaves the output withheld (the repository's own term), a staged state.
9. **Surface.** The operator sees their reviews and approvals awaiting action with the gate that raised each. MCP actions: `record_reading`, `confirm_review`, `confirm_approval`, `escalate`, `emit_output`; the command line mirrors them.
10. **Misfits.**
    - Process–metric: a guard on a loss within tolerance is none of the improvement settings (strains process–metric); the thresholds on the consensus metrics are of this kind if the metrics are cast as losses, which is why they are cast as readings above.
    - Logging policy and domain–logging: if the Track is both the domain run record and the event log, one store holds a fact and its event, which strains the separation of the two.
    - Checked: the escalation target is an arena system; byoo writes to it through a declared affordance and its response is observed domain state, so it is expressible.
    - Checked: a stopped run is final in the repository; R-3 allows a final state and does not require one.
