# WP6-U2 handoff (complete, ready for review; this file is removed in the unit's last commit)

## Done

- `packages/ant-entry/src/ant_entry/process.py`: roles ethnographer (person) and scribe (machine); reads
  `verify`, `compile`, `query`; writing actions `ingest` (trial by default, the `confirmation` attestation),
  `upload`, `create_record`, `edit_record`, `remove_record`, `waive` (ledger only, `justification` and
  optional `expiry`); permission rules enforced by the base; `TIERS`, `WAIVER_RULE`, `WRITES`, `RECORD_TYPES`.
- `attributes.py`: `PROVISIONAL = True`, `ATTRIBUTES` keyed by the four questions, each citing declarations.
- `docs/ant/process.md`: the tables the test parses, the states on the step, the differences from ant-rdf,
  NEEDS (all classed (i), two with a (ii) candidate noted), the changed-test list.
- R-7: `tests/mechanics/shapes/light.py` runs on the entry's ontology, with plain-dict operations for every
  writing action; the light row and note of `docs/mechanics/shapes.md` updated.
- The PC-27 row in `docs/contracts/assembly-checks.md` and `traceability.md` (check.py passes).
- Changed tests: `test_attributes.py` (whitespace-normalised comparison with the amendment, a genuine error);
  `test_process_entry.py` (lint and format only); the light literal `candidate` to `Actant` (its own commit).
- Mutation run: 22 mutants over process.py, attributes.py and the light operation, all killed.
- Only the public ant-rdf clone at `d71b34e` was read, from outside it.

## Next

- Fresh review, and the PM's `--full` gate.

## Open needs

- See `docs/ant/process.md`, NEEDS. For U3: the written type names must be reconciled with U1's record
  types; if U1 flattens the four moments or the inscription subclasses, `WRITES` must follow.
