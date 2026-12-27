# PD-3: The hash covers a JCS-style serialisation of the tagged tree, under a domain tag, with SHA-256

Proposed 27 Dec 2026, from S3 (`sprints/S3-canonical-encoding.md`).

## Call

byoo writes, in the core, the entry hash as `SHA-256(schema + "\n" + body)` with `hashlib`, where `schema` is the string `byoo.entry/1` and `body` is the UTF-8 of the spec's type-tagged tree (`functional.base.canonical`: `seq`, `map`, `set`, `dc`, `bytes`) serialised by RFC 8785's rules: no whitespace, raw UTF-8 with only the required escapes, numbers by the ECMAScript algorithm. Two changes to the tagged tree: floats become `["float", x]` and ints beyond 2^53 become `["int", "<decimal>"]`, so the number rules never carry the int and float distinction. About 45 lines in the core. The `schema` string is also written on each stored line, so a verifier picks the rule by it; a new byte form is a new string and old lines verify under theirs. The declarations' fingerprint uses the same function under `byoo.decls/1`. `rfc8785` 0.1.4 (pure Python, Apache-2.0 per its README) is a test-group oracle, not a dependency of the core. The id stays `z-` plus the first 16 hex digits of H.

## Why

The present form is deterministic but its rules are Python's: floats by `repr` (`1e+16`, `1e-05`) and non-ASCII escaped as `\uXXXX`. A verifier in another language would have to copy them. RFC 8785 names the rules and ships test vectors; the tagged tree already holds no JSON object, so only its string and number rules apply. No entry is stored yet, so the change costs least now. The domain tag means the entry hash and the fingerprint of the declarations can never be equal for equal bytes, and a future byte form cannot be confused with this one.

## Losing options

- Pin the current form: scored 4.20 against 4.45; wins only if no verifier outside Python will ever exist, or if fidelity or thin code is weighted above 20 to 32 (S3 robustness). It stays the fallback and costs nothing to keep if the call is reversed before the first entry is stored.
- Deterministic CBOR via `cbor2` 6.3.0: a new core dependency (R-12) and the stored line is JSON, so verification converts first.
- BLAKE2 or SHA-3 in place of SHA-256 were not scored: SHA-256 is in the standard library, is what RFC 6962 trees use (RS4 finding 9), and the `schema` string names the function, so a later function is a new schema, not a migration.

## What reopens it

A verifier requirement for a byte form that is not JSON (then CBOR). A finding that the 2^53 and float tags make the tree harder to explain than the Python rules (then reopen toward A). `rfc8785` or the RFC changing; a SHA-256 weakness. Any of these ships as `byoo.entry/2` beside `/1`.

## Worked example

One real entry (an event on case `c1`, actor `ann`, two roles, two versions, a payload holding a non-ASCII text, a float, a large int and a float of 1e16), hashed by `spec/functional/base.py` as it stands and then by the proposed form. The snippet ran under `PYTHONPATH=spec uv run --frozen python` and is scratch (not committed). Number vectors are RFC 8785's (among them `1e21` as `1e+21`, `1e-7`, `5e-324`, `1.0` as `1`); the line below confirms the hand-rolled serialiser gave the expected text on each.

```
number vectors ok
419
["seq",[["seq",[["seq",["case","c1"]],["seq",["n",3]],["seq",["actor",["dc","Who",[["subject","ann"],["claims",["seq",["author"]]]]]]],["seq",["roles",["set",["editor","writer"]]]],["seq",["versions",["map",[["class","1"],["metric","2"]]]]],["seq",["kind","write"]],["seq",["provenance","observed"]]]],["map",[["big",["int","10000000000000000"]],["f",["float",10000000000000000]],["text","héllo"],["x",["float",1]]]]]]
sha256(domain+body) = d31cd6476996eb871b791434a2c7436a79b9489f7a056a0cd6a4aaffc389fbc1
```

For comparison, the same entry under the current form, hashed with no tag:

```
hash 0b0e57d49febf7a699e0f94fcf1b9ee0c45bfa0b04a86c7c6dbfb9dba932a65c
bytes (383), differing in: "h\u00e9llo" (escaped), ["f",1e+16], ["x",1.0], ["big",10000000000000000]
```

The two byte forms agree on the structure and differ in the escape of `é`, in the tagged floats, and in the tagged large int; the digests differ (the tag alone would also change them). The same hand-rolled number function was checked against `rfc8785` 0.1.4 on the vectors `1e21`, `1e-7`, `1.2345678901234568e20`, `1e-6`, `4.5`, `333333333.33333329`, `1e23`, `5e-324`, `1.0`, `1e16`, `1e-5`, with the same text on each; and the library's `dumps(['é', '\x01', 'a"'])` gave `b'["\xc3\xa9","\\u0001","a\\""]'`, raw UTF-8 for `é` and `\u0001` and `\"` escaped.

## Flags

- `spec/functional/base.py` (`canonical`, `_h`, `intact`) and `spec/logical/clock.py` (`Stamper.stamp`) hash by the present form; phase 4 ports the new form and revises the spec's `intact` tests with it. This record does not edit them.
- A float's tag makes a float `1.0` and an int `1` hash differently, as the spec requires today.
- An int-valued float above 2^53 and a NaN or infinity: NaN and infinity stay refused (as `allow_nan=False` does now).

## Traces

- handed-on: 7.3-row-5
- handed-on: 7.3-row-4 (no link field; unchanged)
- logical: mission R-9 (content-hashed, schema-versioned, immutable)
- logical: `logging-form.md` (per-event content hash; chain in the store)

## Dependency effect

Core runtime: none. Test group: `rfc8785` (0.1.4) as the oracle for the serialiser's tests.

## Code estimate

About 45 lines in the core (string escape, number formatting, the two tags, the domain prefix). No import does the job without a new core dependency; `rfc8785` is pure Python and could be imported, but the core's runtime limit is two and 45 lines do not justify a third.

```yaml
decision: PD-3
status: proposed
core_runtime_deps_added: []
thin_code_lines: 45
serves: [7.3-row-5, 7.3-row-4, R-9]
```
