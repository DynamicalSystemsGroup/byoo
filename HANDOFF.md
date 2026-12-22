# WP6-U1 handoff

Branch `WP6-U1` (dev a3384668 + U0 c00380c9). Nothing under `src/byoo`, `packages/scat-tools` or the U0 snapshot was touched. Confidentiality: the confidential repository was not read, copied or cited. Only the public ant-rdf was read (the snapshot; `src/ant_rdf/verify.py` and `graph.py` of the clone, read by absolute path, no command run inside it).

## Done

- Red tests: `tests/ant/test_domain_entry.py` (R-3), `test_alignment.py` (R-4), `test_oracle.py` with the reference helper `ant_reference.py` (R-5). Then the entry, green: 118 tests in about 2 s.
- `packages/ant-entry/src/ant_entry/domain/`: `ant.ttl` (17 flattened record types keeping ant-rdf IRIs, 34 field nodes, 16 edge types, labels/comments/sources copied verbatim), `shapes/ant-shapes-{core,warnings}.ttl` (ant-rdf's with only `conform:rule` added; ConstraintWaiverShape and the two Bare shapes removed; lint not carried), `rules.ini` (13 shape rules + 5 ANT-XREF-* rules, every rule with locality), `__init__.py` (DOMAIN, REGISTRY, SHAPES, SHAPE_RULES, RUN_RULES, TIERS, SEVERITY_TIERS, CLASS_OF, FIELD_PREDICATES, NAME, VERSION, `declaration()`, `records()`, `findings()`, CASES, `case_graph()`).
- `docs/ant/alignment.md`, `alignment.tsv` (101 rows), `needs.md` (N-1 to N-9).
- Allowed differences renamed AD-1..AD-6 (an AD-6 was added: a reference to a subject that is no record; ant-rdf resolves it, the entry reports it). None occurs on hotel-keys; each is seeded and shown.
- Oracle: equal on hotel-keys (3 tier-2 findings, no tier-1). conform's `advanced=True` against ant-rdf's `advanced=False`: no difference seen on the case or on any seed.
- Mutants: oracle side in the tests (each carried shape removed: 13; each XREF rule removed: 5; tiers swapped; a shape stating another rule). Tried by hand and killed: identity statement "by key", shareable off, AT_LEAST_ONE cut, reader taking doubly typed subjects, dimensions empty, a row dropped from the tsv, a carried shape marked not carried, a field dropped from an XREF rule, a tier changed in rules.ini.
- Checks: `pytest tests/mechanics -rs` 114 passed, no skips. `scripts/check.sh` (fast tier): exit 0, check passed (2430 passed, 81 skipped).

## Next

1. koi: when U0's koi is merged into this branch, `CASES` finds it with no change; run `uv run --all-packages pytest tests/ant`. If an AD occurs on koi, `test_the_oracle_is_equal_on_each_case` fails and the difference must be named, not hidden.
2. The DC-14 rows (`docs/contracts/assembly-checks.md` coverage row stays `deferred`, its reason saying ANT declares NAME/VERSION; traceability Notes only): left undone because the PM's brief confined docs to `docs/ant/`. PM to decide.
3. When complete: remove this file in a separate commit.

## Open needs (docs/ant/needs.md)

(i) N-1 (DC-10 checkers absent; conform route), N-2 (scopes not carried by records), N-3 (dimension members as records), N-4 (one type per record), N-5 (one target type), N-6 (name/version outside the declaration), N-8 (no symmetry slot), N-9 (a shape holds more than its kind). (ii) candidates: N-1, N-2, N-3, N-5, N-6, N-7 (lint as a new check-2 reason), N-8.
