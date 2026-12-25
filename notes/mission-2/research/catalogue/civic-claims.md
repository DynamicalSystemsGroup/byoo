# Civic claims

1. **System.** Civic claims; public part and a private part. Public sources used: the `civic-claim-provenance` repository (<https://github.com/DynamicalSystemsGroup/civic-claim-provenance>: its README, interface-contracts note and closure shapes) and the index row. The private part: not opened, not described. Everything below that the repository does not state is marked *(inferred)*.
2. **Domain ontology.** Kinds of fact, five node types and five relations in the repository's schema:
   - Upstream data (the public datasets and the published study): the data portals and their publisher, byoo only observes; each reading carries source and time.
   - Evidence pins (source, version, query, finding, retrieval time, payload hash): the governed model on a version-controlled graph store (Flexo MMS), byoo writes by pinning.
   - Claims, assumptions, judgments (verdict, rationale, attributer) and attestations (attester, signing time, what is attested over): the same model, byoo reads and writes.
   - Views (the node, edge and detail projections): derived facts, inputs named; not authoritative.
3. **Process ontology.** *(Inferred from the repository's pipeline and its closure rules; the repository is a demonstration, not a running procedure.)* Per claim: a lifecycle of evidence pinned, link judged, attested, with re-entry to judging when evidence is added or an assumption changes. AICC at each judgment, between the analyst who proposes the link (form) and the named official who judges (substance); the verdict may be passed, failed or cannot-tell. Guards: MUST NOT record a verdict without a rationale and an attributed person; MUST NOT attest a claim unless every claim in the case is supported or explicitly cannot-tell (a case-wide named condition, a MUST guard on attesting through process–domain); MUST NOT let a machine actor judge (by role, see couplings).
4. **Metric vector.** One loss from the index: claims lacking support (evidence or an explicit cannot-tell). The oracle is the closure check over the model (a count). Inform only during the work, and the closure guard above is a process–domain condition, not a metric rule; the process never requires its improvement, because the human's judgment stays authoritative (the repository's stated principle).
5. **Logging policy.** Triggers: evidence pinned, judgment recorded, attestation signed, refusal of a closure or role check. Logged: case, actor, node ids, content hash of the payload, verdict. The model already keeps the history; the logs of the instance live in a store outside it *(inferred)*.
6. **Role policy.** Roles *(inferred)*: analyst, judge, attester (the same person may hold the last two). Authority: the organisation's directory, outside byoo.
7. **Couplings.**
   - Role–process: only a judge confirms a judgment; only an attester signs; the analyst proposes.
   - Process–domain: the judging step writes judgment nodes only; pinning writes evidence only; conditions observe the closure shapes (support, rationale, attributer).
   - Domain–metric: the oracle reads claims and their support edges.
   - Process–metric: none required; the metric informs only.
   - Process–logging: the triggers above.
   - Domain–logging: evidence observed changed upstream (hash differs) fires a log.
8. **Persistence points.** Facts and judgments: the version-controlled graph store, owned by the model's owner; evidence upstream: the public data portals. Events: an append-only store outside the instance. Attestations: a node in the model's attestation graph. A refused confirm leaves the judgment staged (a proposed, unsigned node) *(inferred)*.
9. **Surface.** The operator sees their claims awaiting a judgment or a signature, with the evidence each rests on. MCP actions: `pin_evidence`, `propose_judgment`, `confirm_judgment`, `sign_attestation`, `explain` (what a conclusion rests on); the command line mirrors them.
10. **Misfits.** none: checked each part and coupling against the lines above.
    - Checked: the case-wide closure rule is a named condition over observed state (process–domain), so it is expressible.
    - Checked: "evidence supports, never verifies" is role–process: the upstream authority assigns the judge role to people only, and byoo trusts that assignment.
    - Checked: a cannot-tell verdict is a value of a fact, not a stage; the process treats it as admissible for attesting.
