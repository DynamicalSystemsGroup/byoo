# Policy and eligibility

1. **System.** Policy and eligibility; private. Sources: the index's description only (a demo with a versioned policy graph, deterministic calculations and an AICC agent; its class: domain of policy rules and cases, lifecycle of amend, review, release, loss of cases whose results changed unexpectedly). Everything else below is *(inferred)* from that row and from the byoo form, not known.
2. **Domain ontology.** *(Inferred.)* Policy rules, versioned: the policy graph, byoo reads and, at amend, writes. Cases and their inputs: the case system, byoo reads. Calculated results: derived facts, deterministic, with the rule version and case inputs named; not authoritative.
3. **Process ontology.** *(Inferred.)* Lifecycle of the policy: amend, review, release, with re-entry to amend when review fails or a released rule is changed. AICC at review, between the rule's author (form) and the policy owner (substance), named in the row as an AICC agent. The calculations themselves are not a stage; they run in the domain.
4. **Metric vector.** One loss from the index: cases whose results changed unexpectedly under a proposed amendment. Oracle: a replay of the case set under the current and the proposed rule version (the deterministic calculation), counting changed results against those the amendment declares it intends. Inform or require is not stated; *(inferred)* require improvement before release, within a tolerance of zero unexpected changes.
5. **Logging policy.** *(Inferred.)* Triggers: amendment proposed, review confirmed, release, refusal. Logged: rule version, actor, the count of changed results, a hash of the rule set.
6. **Role policy.** *(Inferred.)* Author, reviewer, releaser. Authority: the organisation's directory.
7. **Couplings.**
   - Role–process: the reviewer confirms review; the releaser releases; the author may not.
   - Process–domain: amend writes a draft rule version only; release writes the released marker; conditions observe the rule version and the case set.
   - Domain–metric: the oracle reads the rule versions and the cases.
   - Process–metric: release requires the changed-results estimate within tolerance.
   - Process–logging: the triggers above.
   - Domain–logging: a rule changed outside byoo fires a log.
8. **Persistence points.** *(Inferred.)* Rules: the policy graph's store; cases: the case system; events: an append-only store outside; attestations of review: the policy graph. A refused release confirm leaves the draft version staged.
9. **Surface.** The operator sees amendments awaiting their review or release with the count of unexpected changes. MCP actions: `propose_amendment`, `confirm_review`, `release`; the command line mirrors them.
10. **Misfits.**
    - Metric vector and process–metric: the loss compares results across two rule versions, so the estimate for an action needs a replay of the whole case set, not a conditioning on a few facts; strains domain–metric's conditioning map.
    - Process–domain: the row gives too little to say whether the case calculations are a byoo action or a domain-side function; unknown, to be asked of the source's owner.
    - Role policy: separation of duty (the author may not review) is named in the coupling hypothesis as future scope; if wanted, it strains role–process.
