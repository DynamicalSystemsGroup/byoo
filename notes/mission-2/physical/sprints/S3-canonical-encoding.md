# S3: What byte form does the content hash cover, and how is it domain-separated?

One choice, one table. Checked on 27 Dec 2026.

## Question and why it is hard to undo

An entry's hash H covers every envelope field but `id` and `hash`, and the payload (`spec/functional/base.py`, `_h`). Which bytes does it hash, and with which function and prefix? The stored hash is recomputed by any verifier (`intact`), so the byte form must be exactly reproducible. Entries are immutable (mission R-9), so a later change of the byte form leaves two eras of entries that each verify only under their own rule: it is a migration or a permanent fork.

## Handed-on items closed

- `7.3-row-5` (the schema version that versions the hash's byte form): the version is the domain tag `byoo.entry/1`, hashed in front of the bytes and written on each stored line as `schema`. A new byte form is a new tag; old lines verify under theirs.
- `7.3-row-4` (the predecessor link): not touched; no link field is kept, the store's (S4's) matter.
- The hash function: SHA-256 from `hashlib`, kept. The domain tag also separates the declarations' fingerprint (`byoo.decls/1`), so the two kinds of digest never collide.

## Research reused

- RS4 finding 4 (no standard envelope carries integrity; content hashing is byoo's own) and finding 9 (a chain and Merkle trees, RFC 6962, use SHA-256). Not repeated.
- `trade-studies/logging-form.md`: per-event content hash, with the chain in the store. Not re-scored.
- First mission: `src/byoo/records/kinds.py` (`Record.id`): `sha256` over `json.dumps(..., sort_keys=True, ensure_ascii=True, separators=(",", ":"))`, ASCII bytes, first 32 hex digits, no domain tag, no schema version. Read only. It had one rule for floats (Python's), as the present spec has.
- Spec as it stands (`spec/functional/base.py`, `canonical` and `_dump`): a type-tagged tree (`seq`, `map`, `set`, `dc`, `bytes`; ints and floats stay distinct), sorted maps and sets, `json.dumps(separators=(",", ":"), allow_nan=False)`, SHA-256 over the UTF-8 of that. `spec/logical/clock.py` re-hashes a `TimedEnvelope` the same way. What is hashed: `case`, `n`, `actor`, `roles`, `versions`, `kind`, `provenance` (plus `time`), and the payload.

Observed on this tree (worked example in PD-3): the tagged tree holds no JSON object at all, only arrays, strings, numbers, booleans and null. So key ordering is already settled by the tagging; what remains open in the serialiser is the string escape and the number format.

## Candidates

| ID | Candidate | Concretely |
|---|---|---|
| A | **Pin the current form** (reuse as is) | The tagged tree and Python's `json.dumps(separators=(",", ":"), allow_nan=False)` as the spec has it, now documented as the byte form: `ensure_ascii` (escapes as `\uXXXX`), floats by Python's `repr` (`1e+16`, `1e-05`, `1.0`). Add the domain tag. Standard library only. |
| B | **JCS-style serialisation, hand-rolled** (build) | The same tagged tree, with floats tagged (`["float", x]`) and ints beyond 2^53 tagged (`["int", "..."]`), serialised by RFC 8785's rules: raw UTF-8, minimal escapes, numbers by the ECMAScript algorithm. About 45 lines in the core; `rfc8785` 0.1.4 (pure Python, Apache-2.0 per its README, 27 Sep 2024, https://pypi.org/project/rfc8785/) is a test-group oracle only, not imported by the core. RFC 8785: https://www.rfc-editor.org/rfc/rfc8785. |
| C | **Deterministic CBOR** | RFC 8949 section 4.2 core deterministic encoding of native values (CBOR has int, float, bytes, tag 258 for a set) via `cbor2` 6.3.0 (MIT, Python >= 3.10, no dependencies, 13 Nov 2026, https://pypi.org/project/cbor2/) with `canonical=True`. A new core dependency (C extension with a pure fallback). The stored line is JSON, so a verifier recomputes the CBOR from the JSON. |

## Criteria

| ID | Criterion | Source | Weight |
|---|---|---|---|
| deps_r12 | No new core runtime dependency | mission R-12 | 25 |
| outside_recompute | A reader outside byoo can recompute the hash from a stored line with a published standard and its test vectors | mission R-9 (content-hashed); F-I8 | 20 |
| cross_platform_stability | The bytes do not depend on a Python version, platform or locale | mission R-9 (immutable, so a verifier years later) | 20 |
| fidelity | Keeps what the hash must tell apart: int and float, tuple and set, bytes, absent and null, large ints | `base.canonical` contract (`1` and `1.0`, `True` and `1` hash differently) | 15 |
| thin_core | Least code byoo owns | mission R-12; thin rule | 10 |
| continuity | Least change to the spec's `canonical`, `_h` and its `intact` tests | cost of change, not a contract | 10 |

## Scores

| | A pin current | B JCS-style, hand-rolled | C CBOR via cbor2 |
|---|---|---|---|
| deps_r12 | 5: standard library | 5: standard library; the oracle is a test dependency | 1: a new core dependency |
| outside_recompute | 2: Python's float `repr` and `ensure_ascii` are the rules; no standard names them, a Go or JS verifier must copy them | 5: RFC 8785 names them, with test vectors and libraries in other languages | 3: RFC 8949 is a standard, but the stored line is JSON so the verifier converts first |
| cross_platform_stability | 4: `repr` of a float and `json` escaping are stable across CPython versions, but only by convention | 5: fully specified; the hand-rolled numbers equal `rfc8785`'s on the test vectors (PD-3) | 5: deterministic by RFC 8949 4.2 |
| fidelity | 5: unchanged; int and float already distinct | 4: needs two extra tags (floats, ints beyond 2^53), both small | 5: native int, float, bytes, tagged set |
| thin_core | 5: about 25 lines already written, moved | 3: about 45 lines (number formatting and escaping) | 4: about 10 lines over the library |
| continuity | 5: no change | 3: float and large-int tagging changes the tree; non-ASCII and float strings change; no entry yet exists | 2: replaces the whole tree and the serialiser |
| **Total** | **4.20** | **4.45** | **3.20** |

## Robustness

Same method as S2 (sweep each weight 0 to 100, rescale the rest; then the winner loses a point per criterion). Output (`rob.py`, scratch):

```
S3 {'pin_current': 4.2, 'jcs_handrolled': 4.45, 'cbor_cbor2': 3.2} winner jcs_handrolled
   deps_r12 25 flip: none in 0..100
   outside_recompute 20 flip: (0.0, 'pin_current')
   cross_platform_stability 20 flip: none in 0..100
   fidelity 15 flip: (32.01, 'pin_current')
   thin_core 10 flip: (20.01, 'pin_current')
   continuity 10 flip: (20.01, 'pin_current')
   winner -1 on deps_r12 -> ['pin_current', 'jcs_handrolled'] 4.2
   winner -1 on outside_recompute -> ['jcs_handrolled'] 4.25
   winner -1 on cross_platform_stability -> ['jcs_handrolled'] 4.25
   winner -1 on fidelity -> ['jcs_handrolled'] 4.3
   winner -1 on thin_core -> ['jcs_handrolled'] 4.35
   winner -1 on continuity -> ['jcs_handrolled'] 4.35
```

This is a close call between A and B: B leads by 0.25, and A leads if outside_recompute is weighted at 0 (nobody outside byoo recomputes), or fidelity above 32, or thin_core or continuity above 20. The standard-form advantage is real only if a verifier outside Python exists; the cost of B is small now (no entry is stored) and large later, which is why the call is taken now. C is out on the dependency under any weight.

## Recommendation

B. Hash `schema + "\n" + body` with SHA-256 (`hashlib`), where `schema` is `byoo.entry/1` and `body` is the UTF-8 of the tagged tree serialised by RFC 8785's rules (the tree has no object, so JCS's key sort is idle; its string and number rules decide). Floats are tagged, ints beyond 2^53 are tagged, so the number rules never have to carry the int and float distinction. `rfc8785` is the test group's oracle for the hand-rolled serialiser. A tie-break would go to B on outside_recompute where totals tie. The port into `functional.base._h` is phase 4's; the spec's `intact` tests are revised there (flagged in PD-3).

```yaml
sprint: S3
weights: {deps_r12: 25, outside_recompute: 20, cross_platform_stability: 20, fidelity: 15, thin_core: 10, continuity: 10}
candidates:
  pin_current: {deps_r12: 5, outside_recompute: 2, cross_platform_stability: 4, fidelity: 5, thin_core: 5, continuity: 5}
  jcs_handrolled: {deps_r12: 5, outside_recompute: 5, cross_platform_stability: 5, fidelity: 4, thin_core: 3, continuity: 3}
  cbor_cbor2: {deps_r12: 1, outside_recompute: 3, cross_platform_stability: 5, fidelity: 5, thin_core: 4, continuity: 2}
winner: jcs_handrolled
```
