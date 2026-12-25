# The catalogue outline form

## Purpose

Each catalogued system is outlined as a concrete byoo class, on paper, in the
one form below, so that outlines compare and misfits show (WP12 G1, G5). WP14
checks every outline for fit against the interface contracts; WP13 and WP16
take concrete cases from them. Terms are `MISSION-2.md`'s: the five parts, the
coupling policies, persistence points, the surface. An outline adds no concept
the scope lacks; a need for one is a misfit.

## Rules for writers

- **Slug.** One file per system, named for its domain in lower-case hyphenated
  words: `letters-of-support.md`, `social-media-engagement.md`.
- **Confidentiality.** Private systems appear by domain only, as
  `MISSION-2-prior-art.md` has them: no name, path, quote or detail beyond the
  index's description. Use public sources only, and cite each under heading 1.
  Where the index's description is all there is, say so and keep the outline as
  thin as that description; mark what is inferred rather than known.
- **Same headings, same order.** All ten, none empty. Where a part or coupling
  is empty or not needed, write `none` or `empty` with a one-line reason.
- **One line per item** where a line will do. An outline is read in minutes.

## The ten headings

1. **System.** Name (domain only if private), public or private, and the public
   sources used (or "the index's description only").
2. **Domain ontology.** Each kind of fact with its one authoritative system, and
   whether byoo reads, writes or only observes it. Never empty: a class with no
   facts has no procedure; if so, record it as a misfit.
3. **Process ontology.** Stages, steps, actions, guards and re-entry loops; where
   AICC sits and between whom (substance and form). A single stage needs a line
   saying why no lifecycle is wanted.
4. **Metric vector.** Each loss and its oracle, and whether the process requires
   improvement or lets the metric only inform. "Empty" is allowed (R-1) only
   with the reason, for example that the procedure is gated by people alone.
5. **Logging policy.** What triggers a log (event kinds from the process and
   domain ontologies, and the base's own, such as refusals) and what is logged
   when each fires. "Base events only" is a valid answer, with the reason.
6. **Role policy.** The roles, and where the identity and role authority sits.
   One role is allowed, stated as such.
7. **Couplings.** One line each, in this order: role–process, process–domain,
   domain–metric, process–metric, process–logging, domain–logging. Write
   `none` where no coupling is needed, with why (for example, no metric vector
   makes domain–metric and process–metric `none`).
8. **Persistence points.** Where each kind of fact, event and attestation lives
   (store and owner), and what a refused confirm leaves: deferred, staged or
   compensated (R-6).
9. **Surface.** The operator's view of their own work, and the MCP and command
   line operations the instance would serve.
10. **Misfits.** Anything the outline cannot express in these parts and
    couplings, each naming the part or coupling it strains. Write `none` only
    when checked, with a line saying what was checked.

## Illustration (a synthetic system, not in the catalogue)

The seed-lot release desk of an invented co-operative nursery. File: `seed-lot-release.md`.

1. **System.** Seed-lot release, invented for this form; public (none); no sources.
2. **Domain ontology.** Lots and germination results: the lab's LIMS, byoo reads. Release decisions: the desk's ledger, byoo writes.
3. **Process ontology.** Stages: received, tested, released, re-tested (re-entry from released on a failed spot check). AICC between lab lead (substance) and clerk (form) at release.
4. **Metric vector.** Empty: release is a human judgement and no oracle is wanted.
5. **Logging policy.** Triggers: release, re-test, any refusal. Logged: lot, actor, result hash.
6. **Role policy.** Clerk, lab lead; authority is the co-operative's directory.
7. **Couplings.** Role–process: only the lab lead confirms release. Process–domain: release writes the ledger entry only. Domain–metric: none (empty vector). Process–metric: none. Process–logging: the triggers above. Domain–logging: none beyond the base's.
8. **Persistence points.** Facts in the LIMS; decisions in the ledger; events in an append-only store; a refused confirm leaves the lot staged.
9. **Surface.** Clerk's list of lots awaiting a decision; MCP actions `propose_release`, `confirm_release`; CLI mirrors them.
10. **Misfits.** none: checked each part against the lines above; a lot that changes owner mid-process would strain process–domain.
