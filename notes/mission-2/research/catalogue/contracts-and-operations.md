# Contracts and operations

1. **System.** Contracts and operations; a public part and a private part. Public sources: the `vendor-fraud-review-formal` repository (<https://github.com/mzargham/vendor-fraud-review-formal>: its README, the SysML model, the recorded runs and the judgment record). Its example data is fabricated, as the repository says. The private part (evidence-chain contract negotiation): the index's description only, with no further detail here; this outline casts the public part, a review operation, and says nothing of the negotiation. Content beyond the repository is *(inferred)*.
2. **Domain ontology.**
   - Oracle readings (extraction confidence, consensus disagreement and undecodability, sensitive-data detection, vendor risk): each oracle's own service, byoo observes.
   - The run's record (the readings each gate read, the gate decisions, obligations raised and discharged, whether the output was emitted): the run record as RDF (provenance and evaluation reports), byoo reads and writes.
   - Obligations discharged (reviews performed, escalation, approval given): the system or person acting; byoo observes the report.
3. **Process ontology.** One review per case. Stages from the model's run states: running, then stopped (on an escalation) or completed (on proceeding). Steps: gather readings, apply the gates (each a guard of the form reading implies obligation), discharge obligations, emit or withhold the output. Obligations are human review, expert review, stop and escalate, and human approval. AICC at human approval, between the approver (substance) and the operator or agent who prepared the summary (form). A stopped run may be re-entered after the escalation target acts *(inferred; the repository has no re-entry)*.
4. **Metric vector.** The three consensus-inadequacy metrics of the model (a dissent fraction and two undecodability variants), each with a declared codomain, basis and threshold; oracles: the consensus comparator. They are gate inputs. Inform only; the gates, not an improvement rule, decide.
5. **Logging policy.** Triggers: a reading taken, a gate fired, an obligation raised, an obligation discharged, a stop, an emission, a refusal. Logged: the reading and its oracle, the gate and threshold, actor, time. This is the repository's Track in effect, which it queries for five purposes: auditability, governance, learning, debugging, trust.
6. **Role policy.** Roles: operator, human reviewer, expert reviewer, approver; the escalation target is another system, not a role of the instance. Authority: *(inferred)* the organisation's directory.
7. **Couplings.**
   - Role–process: the approver confirms approval; reviewers confirm their reviews.
   - Process–domain: conditions observe each reading against its threshold; the discharge steps write the run record only.
   - Domain–metric: each metric reads the facts-by-checkers answers.
   - Process–metric: none; the metric feeds a guard, not an estimate of improvement.
   - Process–logging: the triggers above.
   - Domain–logging: a reading that changes after being taken fires a log.
8. **Persistence points.** Readings: the oracles' services. Run record, events and attestations: the Track as RDF graphs, owned by the operations team; a log store outside the instance. A refused approval confirm leaves the output withheld (the repository's own term), a staged state.
9. **Surface.** The operator sees their reviews and approvals awaiting action with the gate that raised each. MCP actions: `record_reading`, `confirm_review`, `confirm_approval`, `escalate`, `emit_output`; the command line mirrors them.
10. **Misfits.**
    - Process–metric and domain–metric: the gates compare a current reading to a threshold; the base's process–metric coupling is about the estimated change from an action. A threshold guard is a process–domain condition fed by a metric, and the cast leaves the metric vector as an input, not a loss.
    - Process ontology: the escalation target is an outside system that acts on the instance; no part says who is acting there beyond observed domain events.
    - Process ontology: a stopped run is final in the repository; the base requires no final state, so it is expressible, but the re-entry is inferred.
