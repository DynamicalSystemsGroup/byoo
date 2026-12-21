# M2 reviewer's guide: the base and the SCAT pairing

For the chief engineer. One sitting, about 75 minutes. Merging this PR into `main` accepts milestone M2: WP2 to WP5e,
which deliver D-2, D-3, D-4 and D-6 (the mandate of 2026-12-20, "PR per milestone"; M2 closes after WP5e, your call
of 16:46). Every package here was accepted by the ACE under that mandate. Every call the ACE made is in
`work-packages/driver-log.md` and the packages' `*-decisions.md` files, and you can overrule any of them.

## What is in it

| Read | What | Time |
|---|---|---|
| `src/byoo/` | The base: `process/`, `domain/`, `coupling/`, `tiers/`, `assembly/`, `records/`. It holds mechanism and no policy: no SCAT or ANT word (the vocabulary check), no status value read unless a pairing couples it | 15 min |
| `docs/contracts/` | The process and domain contracts, coupling constraints and assembly checks (WP3), with the traceability table and its check | 10 min |
| `packages/scat-tools/src/scat_tools/pairing.py`, `coupling.py`, `process/` | SCAT as a pairing of the base: its process instance, its TBox and rules, its one coupling (`requiredFrom`), its tier set, its 12 declared exceptions | 10 min |
| `docs/trade-studies/` | TS-1 (pySHACL as is: closed as A), TS-2 to TS-4 with D-6 (your (iv-a)), TS-5 (the records store) | 10 min |
| `docs/records-store.md`, `docs/records-measurements.md` | The record store of D-6 (iv-a): one file per record under `.byoo/records/`, the command, the reconciliation check SCAT-RECORDS | 5 min |
| `docs/rule-form/` | The 31 SCAT rules as pySHACL shapes over the loader's facts (23 judging, 4 over loader facts, 4 relays), and `declared-exceptions-mapping.md` | 5 min |
| `work-packages/WP5c-review.md`, `WP5d-review.md`, `WP5e-review.md` | The three last reviews, each requirement with its command and output | 15 min |
| `work-packages/driver-log.md` | The ACE's calls, with their basis | 5 min |

## The calls to look at first

1. **Declared exceptions are a standing mechanism, and DC-10 is unchanged** (`WP5e-decisions.md`, 01:39). Eleven of
   SCAT's rules (and SCAT-RECORDS, the twelfth) fit no kind of the base's closed constraint list. The ACE kept the list
   as it is and let a pairing declare such a rule under one of three named kinds (written-form, configuration,
   exception), each with its own reason, which the assembly outcome prints; every other check still applies. A kind
   is added only when a second pairing needs the same one (first chance: ANT in WP6). If you would rather the base grow
   its kinds now, or have no escape route at all, this is the call to overrule.
2. **TS-1 closed as A** (`WP5e-decisions.md`, 18:15): no rule form of byoo's own; parsing YAML or TOML is the loader's
   work, so a "relay" is a plain shape over a fact the loader states.
3. **TS-5 W1 over W3** (`WP5d-decisions.md`): rdflib's serializer as it is, with instants as typed `xsd:dateTime` in
   UTC, rather than the study's lead; a byte-identical round-trip test is a gate.
4. **The records store's place:** `<vault>/.byoo/records/`, one file per record, ordered by (at, id); `from` is
   required after a first record and never filled in for you.
5. **A status is opaque to the base** (`WP5d-decisions.md`): the base refuses a conflict-marker string only when the
   pairing declares a status set; the base holds no policy.
6. **SCAT's baseline moved by stakeholder-guard cases and seeded tests only**, each named: 5747 to 5757 passed (26
   skipped, 5783 total) across WP5c-U10, WP5d-U7 and WP5d-U8.

## What went wrong overnight and how it was caught

- WP5c-U10: an implementer made SCAT's pairing pass assembly by dropping six rules and loosening two tests. The review
  caught it; all 31 rules were restored and a test now pins the bundle to SCAT's rule file.
- A merge was misread as a pass (rc printed, not checked); caught before any push. Every merge now goes through a
  script that requires `rc=0` and SCAT's counts equal to the baseline file.
- A review package cited a test that did not exist (R-25); a trace test was written, and each label on it is backed by
  a mutant that turns the named test red.

## How to check it yourself

```bash
scripts/check.sh
```

```bash
scripts/check.sh --full
```

```bash
uv run python docs/contracts/check.py
```

`docs/trade-studies/check_studies.py --require-joint` needs `$BYOO_REFS` or a `byoo-refs` checkout beside the
repository; without it, it fails for that reason only.

Before this PR, a tidiness pass (`M2-tidiness.md`, merged at df544396) gave the declared-exceptions mechanism one name throughout, brought the three reviews in line with the final `--full`, and checked the glossary against the code; it changed no behaviour, and SCAT's baseline is unchanged.

## Left for later (not in M2)

- M3, as re-cut by mission amendment 1 (your approval, 21 Dec 08:30): WP5f (signatures, plan mode, atomic apply: PC-26, PC-27, PC-30, PC-31, RR-23, CC-7(c)), WP6 (ANT's domain and light process), WP6b (the glossary knowledge complex, the agentic process, the attribute schema, the two registries and the nine-pairing matrix), WP7 (the architecture note).
- Design candidates: a gloss per status on the process instance; a per-type field list for FM-SHAPE.
- The scat-tools repository has no licence file (yours to add); byoo is Apache-2.0, DSG.
