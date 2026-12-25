# Civic claims

1. **System.** Civic claims; public part and a private part. Public sources used: the `civic-claim-provenance` repository (<https://github.com/DynamicalSystemsGroup/civic-claim-provenance>: its README, interface-contracts note and closure shapes) and the index row. The private part: not opened, not described. Everything below that the repository does not state is marked *(inferred)*.
2. **Domain ontology.** Kinds of fact, five node types and five relations in the repository's schema:
   - Evidence readings (source, version, query, finding, retrieval time, payload hash): the upstream public datasets, which byoo only observes; the pin (hash, time) is the observation's source and time.
   - Claims, assumptions, judgments (verdict, rationale, attributer) and attestations (attester, signing time, what is attested over): the governed model on a version-controlled graph store (Flexo MMS), byoo reads and writes.
   - Views (the node, edge and detail projections): derived facts, inputs named; not authoritative. *(Inferred)* each kind has the model as its one authority.
3. **Process ontology.** *(Inferred from the repository's pipeline and its closure rules; the repository is a demonstration, not a running procedure.)* Per claim: a lifecycle of evidence pinned, link judged, attested, with re-entry to judging when evidence is added or an assumption changes. AICC at each judgment, between the analyst who proposes the link (form) and the named official who judges (substance); the verdict may be passed, failed or cannot-tell. Guards: MUST NOT record a verdict without a rationale and an attributed person; MUST NOT let a machine actor judge.
4. **Metric vector.** One loss from the index: claims lacking support (evidence or an explicit cannot-tell). The oracle is the closure check over the model (a count). Inform only: the process never requires its improvement, because the human's judgment stays authoritative (the repository's stated principle).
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
10. **Misfits.**
    - Domain ontology and process–domain: the closure rules (every claim supported or cannot-tell) are conditions over the whole graph of a case, not over a single fact; the base's named conditions may need a graph-wide form.
    - Process ontology: "evidence supports, never verifies" is a rule about which actor kinds may confirm a kind of action; role–process can say it, but a machine actor with a role is not distinguished from a person in the role policy.
    - Domain ontology: a verdict of cannot-tell is a value of a fact, not a stage; the process must treat it as admissible for attesting. No new concept needed.
