# S3: What byte form does the content hash cover, and how is it domain-separated?

One choice, one table. Checked on 27 Dec 2026.

## Question and why it is hard to undo

An entry's hash H covers every envelope field but `id` and `hash`, and the payload (`spec/functional/base.py`, `_h`). Which bytes does it hash, and with which function and prefix? The stored hash is recomputed by any verifier (`intact`), so the byte form must be exactly reproducible. Entries are immutable (mission R-9), so a later change of the byte form leaves two eras of entries that each verify only under their own rule: it is a migration or a permanent fork.

## Handed-on items closed

- `7.3-row-5` (the schema version that versions the hash's byte form): the version is the domain tag `byoo.entry/1`, hashed in front of the bytes and written on each stored line as `byooschema`. A new byte form is a new tag; old lines verify under theirs. A verifier selects its rule by that field, so it is exercised.
- Not closed here: `7.3-row-4` (the predecessor link) is S4's.
- The hash function: SHA-256 from `hashlib`, kept. The domain tag also separates the declarations' fingerprint (`byoo.decls/1`), so the two kinds of digest never collide.

## Research reused

- RS4 finding 4 (no standard envelope carries integrity; content hashing is byoo's own) and finding 9 (a chain and Merkle trees; RFC 6962, obsoleted by RFC 9162, is cited as the pattern only, and both use SHA-256). Not repeated.
- `trade-studies/logging-form.md`: per-event content hash, with the chain in the store. Not re-scored.
- First mission: `src/byoo/records/kinds.py` (`Record.id`): `sha256` over `json.dumps(..., sort_keys=True, ensure_ascii=True, separators=(",", ":"))`, ASCII bytes, first 32 hex digits, no domain tag, no schema version. Read only. It had one rule for floats (Python's), as the present spec has.
- Spec as it stands (`spec/functional/base.py`, `canonical` and `_dump`): a type-tagged tree (`seq`, `map`, `set`, `dc`, `bytes`; ints and floats stay distinct), maps and sets sorted by the serialised text of each element, `json.dumps(separators=(",", ":"), allow_nan=False)`, SHA-256 over the UTF-8 of that. `spec/logical/clock.py` calls `ex._h` for a `TimedEnvelope` and needs no edit. What is hashed: `case`, `n`, `actor`, `roles`, `versions`, `kind`, `provenance` (plus `time`), and the payload. `actor` is a `Who`, so its `claims` (the issuer, by PD-7's reading) are hashed.

The tagged tree holds no JSON object, only arrays, strings, numbers, booleans and null. So key ordering is settled by the tagging; the open parts of the serialiser are the string escape, the number format, and the order of map and set elements.

## Candidates

| ID | Candidate | Concretely |
|---|---|---|
| A | **Pin the current form** (reuse as is) | The tagged tree and Python's `json.dumps(separators=(",", ":"), allow_nan=False)` as the spec has it, documented as the byte form: `ensure_ascii` (non-ASCII as `\uXXXX`), floats by Python's `repr` (`1e+16`, `1e-05`, `1.0`), elements sorted by their escaped text. Add the domain tag. Standard library only. |
| B | **JCS-style serialisation, hand-rolled** (build) | The same tagged tree, with floats tagged (`["float", x]`), integers with |n| > 2^53-1 tagged (`["int", "..."]`) and a NamedTuple tagged `dc`, serialised by RFC 8785's rules: raw UTF-8, minimal escapes, numbers by the ECMAScript algorithm, map and set elements ordered by the UTF-16 code units of the element's serialised text, quotes and brackets included. About 55 lines in the core (serialiser 45, edits to `canonical` about 10). `rfc8785` 0.1.4 (pure Python, Apache-2.0 per its README, 27 Sep 2024, https://pypi.org/project/rfc8785/) is a test-group oracle only. RFC 8785 (an Informational RFC, not a standards-track one): https://www.rfc-editor.org/rfc/rfc8785. |
| C | **Deterministic CBOR** | RFC 8949 section 4.2 core deterministic encoding of native values (int, float, bytes, tag 258 for a set) via `cbor2` 6.3.0 (MIT, Python >= 3.10, no dependencies, 13 Nov 2026, https://pypi.org/project/cbor2/), `canonical=True`. A new core dependency: a compiled extension shipped as platform wheels and an sdist, with no pure-Python wheel on PyPI. The stored line is JSON, so a verifier recomputes the CBOR from the JSON. |

Excluded, not scored: importing `rfc8785` into the core. It would be a third core runtime dependency (R-12 allows two), for about 45 lines.

## Criteria

| ID | Criterion | Source | Weight |
|---|---|---|---|
| deps_r12 | No new core runtime dependency | mission R-12 | 30 |
| outside_recompute | A reader outside byoo can recompute the hash from a stored line, from a published tree rule plus a published text rule with test vectors | mission R-9 (content-hashed); F-I8 | 20 |
| cross_platform_stability | The bytes do not depend on a Python version, platform or locale | mission R-9 (immutable, so a verifier years later) | 20 |
| fidelity | Keeps what the hash must tell apart: int and float, tuple and set, bytes, absent and null, large ints | `base.canonical` contract (`1` and `1.0`, `True` and `1` hash differently) | 15 |
| thin_core | Least code byoo owns | mission R-12; thin rule | 15 |

Cost of change from the spec's present form (its `canonical`, `_h`, `entry` docstring and Raises, and the spec's `intact` tests) is not scored: it is a cost in phase 4 and is the tie-break in favour of A where totals tie. No entry is stored yet, so it is at its lowest now.

## Scores

| | A pin current | B JCS-style, hand-rolled | C CBOR via cbor2 |
|---|---|---|---|
| deps_r12 | 5: standard library | 5: standard library; the oracle is a test dependency | 1: a new core dependency |
| outside_recompute | 2: the same published tree table is needed, and the text rules are Python's (float `repr`, `ensure_ascii`, escaped-text order), named by no standard | 4: RFC 8785 gives the text rule, with the 24 Appendix B vectors passing here; the tree rule is byoo's and published (PD-3's tag and envelope-field table, with a worked line to tree to hash example), so a verifier needs that table and the RFC; the stored line is PD-4's, with the payload as the tagged tree. Not 5: the tree rule is not a standard, and not 3: A leaves the text rules unpublished as well as the tree | 3: RFC 8949 is a standard, but the stored line is JSON, so the verifier converts first, and the tree rule is still needed for sets |
| cross_platform_stability | 4: `repr` of a float and `json` escaping are stable across CPython versions, by convention only | 5: fully specified; the hand-rolled text equals `rfc8785`'s on the oracle run | 5: deterministic by RFC 8949 4.2 |
| fidelity | 5: int and float already distinct; NamedTuple tag is shared by all | 4: needs two extra tags (floats, large ints); -0.0 and 0.0 hash alike (flagged) | 5: native int, float, bytes, tagged set |
| thin_core | 5: about 25 lines already written, moved | 3: about 55 lines (serialiser 45, `canonical` edits about 10) | 4: about 10 lines over the library |
| **Total** | **4.20** | **4.35** | **3.25** |

## Robustness

Same method as S2 (sweep each weight 0 to 100, rescale the rest; then the winner loses a point per criterion). Output of `S3-scratch/rob.py`:

```
S3 {'pin_current': 4.2, 'jcs_handrolled': 4.35, 'cbor_cbor2': 3.25} winner jcs_handrolled
   deps_r12 30 flip: 0.0 -> ['cbor_cbor2']
   outside_recompute 20 flip: 0.0 -> ['pin_current']
   cross_platform_stability 20 flip: 0.0 -> ['pin_current']
   fidelity 15 flip: 26.09 -> ['pin_current']
   thin_core 15 flip: 20.94 -> ['pin_current']
   winner -1 on deps_r12 -> ['pin_current'] 4.05
   winner -1 on outside_recompute -> ['pin_current'] 4.15
   winner -1 on cross_platform_stability -> ['pin_current'] 4.15
   winner -1 on fidelity -> ['pin_current', 'jcs_handrolled'] 4.2
   winner -1 on thin_core -> ['pin_current', 'jcs_handrolled'] 4.2
S3 with outside_recompute of B at 3: {'pin_current': 4.2, 'jcs_handrolled': 4.15, 'cbor_cbor2': 3.25}
```

This is a close call to flag in the morning brief: B leads A by 0.15, and outside_recompute is the decisive score: at 3 for B (the last line of the output) A leads 4.20 to 4.15. The PM may take that reading, and then the call is A. A leads if fidelity is weighted above 26, thin_core above 21, or outside_recompute or cross_platform_stability at 0 (deps_r12 at 0 hands the lead to CBOR); one point off B on deps_r12, outside_recompute or stability alone hands A the lead, and on fidelity or thin_core alone it ties. The standard-text advantage is real only if a verifier outside Python exists; the cost of B is small now (no entry is stored) and larger later, which is why the call is taken now. C is out on the dependency at the base weights; at weight 0 on deps_r12 it leads.

## Recommendation

B. Hash `schema + "\n" + body` with SHA-256 (`hashlib`), where `schema` is `byoo.entry/1` and `body` is the UTF-8 of the tagged tree serialised by RFC 8785's rules, the tree built as PD-3 states. `rfc8785` is the test group's oracle for the hand-rolled serialiser. The port into `functional.base` (`canonical`, `entry`'s docstring and Raises, the `intact` tests) is phase 4's.

```yaml
sprint: S3
weights: {deps_r12: 30, outside_recompute: 20, cross_platform_stability: 20, fidelity: 15, thin_core: 15}
candidates:
  pin_current: {deps_r12: 5, outside_recompute: 2, cross_platform_stability: 4, fidelity: 5, thin_core: 5}
  jcs_handrolled: {deps_r12: 5, outside_recompute: 4, cross_platform_stability: 5, fidelity: 4, thin_core: 3}
  cbor_cbor2: {deps_r12: 1, outside_recompute: 3, cross_platform_stability: 5, fidelity: 5, thin_core: 4}
winner: jcs_handrolled
```
