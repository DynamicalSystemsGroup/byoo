# WP6-U2 handoff (paused by the ACE, 21 Dec 2026)

## Done

- Read the scope, the decisions, the shape test, the base's process, step and tier APIs, SCAT's `instance.py`, and ant-rdf's practice (from outside the clone: `AGENTS.md`, `CLAUDE.md`, `.claude/settings.json`, the ant-ingest skill, `docs/toolchain.md`, `docs/facilitation.md`, `src/ant_rdf/{ingest,new_record,cli}.py`). Nothing was read from dsg-ant-private.
- Tests written first, and red because `ant_entry.process` and `ant_entry.attributes` do not exist yet:
  - `tests/ant/test_process_entry.py` (R-6)
  - `tests/ant/test_attributes.py` (R-8)
- PM4 approved one change to a light-script literal (beat "second act by the ethnographer with the confirmation": `{"type": "candidate"}` becomes `{"type": "Actant"}`; the intent's `writes` is read from the entry). It is **not made yet**. When it is made, it goes in its own last commit, and it is listed in `docs/ant/process.md` with the beat, the old literal, the new literal and the reason. No other beat may change without asking the PM.

## Next (the design the tests pin down)

1. `packages/ant-entry/src/ant_entry/process.py`:
   - Roles: `ethnographer` (PERSON) and `scribe` (MACHINE). "scribe" is ant-rdf's own word (`docs/facilitation.md`), and it keeps the script's role name.
   - Reads, always admissible: `verify`, `compile`, `query`.
   - Writing actions, each with attribution REQUIRED and an unconditional admissibility entry:
     - `ingest` writes INGESTED, carries the attachment `confirmation` (required, lands, person-only, attests), supports trial and is trial by default.
     - `upload` writes the inscription classes.
     - `create_record` writes AUTHORED.
     - `edit_record` writes EDITED.
     - `remove_record` writes AUTHORED.
     - `waive` writes nothing (`LEDGER_ONLY`) and carries `justification` (required, lands, person-only) and `expiry` (optional, lands, person-only).
   - The record types are class local names of ant-rdf:
     - INGESTED: Network, Actant, Translation, Problematization, Interessement, Enrolment, Mobilization, Perspective, Characterization, Inscription, ImmutableMobile, FluidObject, ProgramOfAction.
     - AUTHORED: INGESTED plus Practice.
     - EDITED: AUTHORED without Perspective.
   - Constants: `WRITES`, `RECORD_TYPES`, `ACTANT`, `CONFIRMATION`, `JUSTIFICATION`, `EXPIRY`, `READING`, `LEDGER_ONLY`, `ETHNOGRAPHER`, `SCRIBE`.
   - Permissions, all enforced by the base:
     - `*` allow for ingest, upload, create_record, edit_record (the harness's allow list);
     - scribe deny for remove_record ("ask first");
     - scribe deny for waive.
   - `TIERS = TierDeclaration((tier-1 blocks, not waivable; tier-2 waivable; tier-3 advisory), waiver_rules=("tier-2",))`. `WAIVER_RULE` is a dict: tier, action, by, justification, expiry.
   - `ONTOLOGY`.
2. `attributes.py`: `PROVISIONAL = True`, and `ATTRIBUTES` keyed by amendment 1's four questions. Each entry is `{"answer": str, "cites": tuple of (kind, *names)}`, where kind is one of role, action, attachment, tier, waiver rule, permission, admissibility.
3. `docs/ant/process.md`, with these sections:
   - the tables the test parses: `## Roles`, `## Actions` (action, effect, attribution, writes, attachments, trial, trial by default), `## Attachments`, `## Tiers`, `## Permission rules`;
   - the mapping of ant-rdf's states onto the step (default 4);
   - the differences from ant-rdf: the base lands all or nothing while ant-rdf commits candidate by candidate; only the ethnographer may waive; the confirmation is recorded;
   - NEEDS;
   - the changed-test list.
4. R-7: `tests/mechanics/shapes/light.py` takes `ONTOLOGY` from the entry, with plain-dict operations for every writing action. `test_shapes.py` likely needs no change. Update the light row and the light note in `docs/mechanics/shapes.md`.
5. The PC-27 row in `docs/contracts/assembly-checks.md` and in `traceability.md`. Keep "no code seam yet" in the traceability note, which check.py requires for an element whose only seam is G-7. Use none of the names `ethnographer` or `Tier-1` in the contracts.
6. Run the checks, then commit, with the literal change as the last commit.

## Open needs (for docs/ant/process.md, NEEDS)

- **(i) The waiver writes only to X_P.** The base has no effect value for an action that appends only to X_P. `waive` is declared RECORD with no written types, as the lab pairing does, and listed as `LEDGER_ONLY`.
- **(i) The waive attachments are not checked on the desk's route.** The waiver desk does not read the waive action's attachments. The justification is enforced by `Waiver`, and the person by the permission rule.
- **(i)/(ii) Hand edits.** ant-rdf's harness denies hand edits of TTL, briefs and the wiki. The base holds this by its closed action set: an undeclared action is not admissible. Git rules are outside the process.
- **For U3.** The written type names above must be reconciled with U1's record types. If U1 flattens the four moments or the inscription subclasses, `WRITES` must follow.
