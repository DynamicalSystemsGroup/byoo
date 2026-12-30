# PD-3: The hash covers a JCS-style serialisation of the tagged tree, under a domain tag, with SHA-256

Proposed 27 Dec 2026, from S3 (`sprints/S3-canonical-encoding.md`).

## Call

byoo writes, in the core, the entry hash as `SHA-256(schema + "\n" + body)` with `hashlib`, where `schema` is the string `byoo.entry/1` and `body` is the UTF-8 of the type-tagged tree below, serialised by RFC 8785's text rules (RFC 8785 is Informational; no whitespace; raw UTF-8 with only the required escapes; numbers by the ECMAScript algorithm). About 55 core lines: the serialiser 45, the edits to `canonical` about 10. `rfc8785` 0.1.4 (pure Python, Apache-2.0 per its README, last released 27 Sep 2024, 27 months before this record) is a test-group oracle, not a dependency of the core. The id stays `z-` plus the first 16 hex digits of H. The stored line is PD-4's CloudEvents-shaped line and carries `byooschema: "byoo.entry/1"` (the PM's ruling R-A: CloudEvents extension names are `[a-z0-9]`); a verifier chooses its hash rule by it, and a new byte form is a new string while old lines verify under theirs. The declarations' fingerprint is the same function under `byoo.decls/1` over the tagged tree of the data part: `GameDeclaration`, `Condition`, `Rule`, `Hooks`, `Action`, `Roles`, `Metric`, `Metrics`, `EventKind` and `LogRule` are in the type registry, a callable is the tag `["ref", "module:qualname"]` (a tag rather than a bare string, so a function and a string of the same text differ), frozensets are ordered by the rule below, so the digest does not depend on `PYTHONHASHSEED`.

**The tree's construction (published rule).** The tree is `functional.base.canonical`'s, with these changes:

| Value | Tree |
|---|---|
| None, True, False, str | itself (bool is tested before int, so `True` is never `1`) |
| int with abs(n) <= 2^53-1 | the JSON integer |
| int with abs(n) > 2^53-1 | `["int", "<decimal digits>"]` |
| float | `["float", x]`, x a finite JSON number by the ECMAScript algorithm; NaN and infinity raise `ValueError` |
| bytes | `["bytes", "<hex>"]` |
| dataclass or NamedTuple | `["dc", "<type name>", [["<field>", tree], ...]]` in field order (the NamedTuple tag is new) |
| mapping | `["map", [[key tree, value tree], ...]]`, ordered as below |
| set, frozenset | `["set", [tree, ...]]`, ordered as below |
| tuple, list | `["seq", [tree, ...]]` (a tuple and a list hash alike) |
| callable (declarations only) | `["ref", "<module>:<qualname>"]` |
| anything else | `TypeError`; a string with a lone surrogate raises `UnicodeEncodeError` at the serialiser |

**Order.** Map pairs and set elements are ordered by the UTF-16 code units of the element's serialised text, quotes and brackets included: the order RFC 8785 section 3.2.3 gives property names, applied here to elements (a byoo extension of it). The elements `a`, `a b`, `a!` order as `"a b"`, `"a!"`, `"a"` (the closing quote sorts after the space and the `!`), not as the raw strings sort (worked example). The present form orders by the text with non-ASCII escaped, which differs from this for an ASCII character above `\` against a non-ASCII one (worked case below).

**What the hash covers, and the line to tree rule.** The tree of the envelope fields but `id` and `hash`, in this order, then the payload: `["seq", [E, D]]`, where `E` is `["seq", [P1, ..., Pk]]`, each `Pi` is `["seq", [name, value tree]]`, and `D` is the line's `data` (already the payload's tagged tree). From PD-4's line, the verifier builds:

| Pair | Value tree, from the line | Absent on the line |
|---|---|---|
| `case` | the `subject` string | `null` |
| `n` | the integer `n` (on the line a decimal string when beyond 2^53-1, a rule PD-4's line states, then `["int", "<decimal>"]`) | never absent |
| `actor` | `["dc", "Who", [["subject", s], ["claims", ["seq", [c1, c2, ...]]]]]` from the `actor` object; `claims` keep their order | `null` |
| `roles` | `["set", [...]]` of the `roles` array, ordered by the rule above | `null` (an empty set is `["set", []]`, present on the line as `[]`) |
| `versions` | `["map", [[k, v], ...]]` of the `versions` object, pairs ordered by the rule | `["map", []]` |
| `kind` | the `type` string | never absent |
| `provenance` | the `provenance` string | never absent |
| `time` | the `time` string | never absent (PD-4 refuses an entry without time) |

`SHA-256(byooschema + "\n" + UTF-8(serialisation of the tree))` is the line's `hash`, and `id` is `z-` plus its first 16 hex digits. The `specversion`, `source` and `datacontenttype` keys are not hashed. A verifier needs this table and RFC 8785's text rules; `verify` in the scratch is 20 lines.

**The actor.** `actor` is a `Who`, so its `subject` and `claims` are covered. The issuer is carried in `Who.subject` as `<iss>#<sub>` (the PM's ruling R-I: an OIDC issuer has no fragment, so the first `#` splits it) and `claims` stays the tuple of group strings, order significant. Two issuers with one `sub` therefore hash differently (checked below). A first-class issuer in `Who` is a proposed revision for D-8 (logical level).

## Why

The present form is deterministic but its rules are Python's: floats by `repr` (`1e+16`, `1e-05`), non-ASCII escaped as `\uXXXX`, elements ordered by the escaped text. A verifier in another language would have to copy them. RFC 8785 names the text rules and ships test vectors. It does not name the tree or the line projection: that is this record's tables, which a verifier must implement as well, so the recomputation is a published rule in two parts, not a library call. No entry is stored yet, so the change costs least now. The domain tag means the entry hash and the declarations' fingerprint can never be equal for equal bytes, and a future byte form cannot be confused with this one.

## Losing options

- Pin the current form: scored 4.20 against 4.35 (a near tie, resting on outside_recompute: at 3 for the JCS form A leads 4.20 to 4.15, S3). It wins if no verifier outside Python will ever exist, or if fidelity (above 26) or thin code (above 21) outweighs, and it is the tie-break on cost of change. The call can be reversed before the first entry is stored at no cost.
- Deterministic CBOR via `cbor2` 6.3.0: a new core dependency (R-12), compiled with platform wheels only, and the stored line is JSON, so verification converts first.
- Importing `rfc8785` into the core: a third core runtime dependency for about 45 lines; excluded by R-12, not scored.
- BLAKE2 or SHA-3 in place of SHA-256 were not scored: SHA-256 is in the standard library, is what RFC 6962 trees use (RS4 finding 9; RFC 9162 obsoletes it, cited as the pattern only), and the `byooschema` string names the function, so a later function is a new schema, not a migration.

The call is a close one and should be flagged in the morning brief: B's `outside_recompute` of 4 is the decisive score, and at 3 the pinned form A leads 4.20 to 4.15.

## What reopens it

A verifier requirement for a byte form that is not JSON (then CBOR). A finding that the tags make the tree harder to explain than the Python rules (then toward A). `rfc8785` or the RFC changing; a SHA-256 weakness. Any of these ships as `byoo.entry/2` beside `/1`.

## Worked example

Output of `sprints/S3-scratch/jcs_example.py` (committed; `PYTHONPATH=spec uv run --frozen python notes/mission-2/physical/sprints/S3-scratch/jcs_example.py`), run on 27 Dec 2026 and identical under `PYTHONHASHSEED=1` and `=2`. The first part hashes one entry (a payload with a non-ASCII text, a float, a large int, a float of 1e16, `-0.0` and a set holding a character outside the BMP) by `spec/functional/base.py` as it stands and by the proposed form; "bytes" are bytes. The second part writes a timed entry as PD-4's line (printed with `json.dumps` for reading; the store writes the same values by PD-2's codec), and `verify` rebuilds its hash from the line by the table above alone. The same run checks two issuers with one `sub` and the claims order.

```
number vectors ok: 12
proposed body: 471 bytes
["seq",[["seq",[["seq",["case","c1"]],["seq",["n",3]],["seq",["actor",["dc","Who",[["subject","ann"],["claims",["seq",["author"]]]]]]],["seq",["roles",["set",["editor","writer"]]]],["seq",["versions",["map",[["class","1"],["metric","2"]]]]],["seq",["kind","write"]],["seq",["provenance","observed"]]]],["map",[["big",["int","10000000000000000"]],["f",["float",10000000000000000]],["neg",["float",0]],["tags",["set",["😀",""]]],["text","héllo"],["x",["float",1]]]]]]
sha256(schema + newline + body) = 39da3b9dcedf086a97316af548086eaabce47aafe047b57bf5e4dc446007416c
current form: 439 bytes, sha256 = 6da9334bece980d1272008bb264bb05e0ee04e5b8495129e3994bf4c840bed1d
["seq",[["seq",[["seq",["case","c1"]],["seq",["n",3]],["seq",["actor",["dc","Who",[["subject","ann"],["claims",["seq",["author"]]]]]]],["seq",["roles",["set",["editor","writer"]]]],["seq",["versions",["map",[["class","1"],["metric","2"]]]]],["seq",["kind","write"]],["seq",["provenance","observed"]]]],["map",[["big",10000000000000000],["f",1e+16],["neg",-0.0],["tags",["set",["\ud83d\ude00","\ue000"]]],["text","h\u00e9llo"],["x",1.0]]]]]
current form, the set   : ["set",["\ud83d\ude00","\ue000"]]
proposed form, the set  : ["set",["😀",""]]
current form, {~, e-acute}     : ["set",["\u00e9","~"]]
proposed form, {~, e-acute}    : ["set",["~","é"]]
-0.0 and 0.0 hash alike    : True
1 and 1.0 hash differently : True
True and 1 hash differently: True
NaN: ValueError
lone surrogate: UnicodeEncodeError
Answer with Estimated in an object field and a tuple-keyed map round-trips: True
line: {"specversion": "1.0", "id": "z-8f4bfc5519357250", "source": "urn:byoo:example", "type": "write", "subject": "c1", "datacontenttype": "application/json", "data": ["map", [["text", "héllo"], ["x", ["float", 1.0]]]], "byooschema": "byoo.entry/1", "n": 3, "actor": {"subject": "https://idp-a.example#ann", "claims": ["author"]}, "roles": ["editor", "writer"], "versions": {"class": "1"}, "hash": "8f4bfc55193572507df26ee3d245b343dab34a18aabdc92ea8ac44c59d5a6858", "provenance": "observed", "time": "2026-12-27T02:00:00+00:00"}
verifier's digest equals the line's hash: True | 8f4bfc55193572507df26ee3d245b343dab34a18aabdc92ea8ac44c59d5a6858
two issuers, one sub, distinct hashes: True
claims order matters: True
order of {a, 'a b', 'a!'}: tree ['a b', 'a!', 'a'] raw ['a', 'a b', 'a!']
decls fingerprint: 41ef84cb0f60174a6262bd804792886aea04412b13d6d62ff3a6d9e114dcb37e
callables are refs: ["ref","logical.examples.minimal:has_text"]
```

What it shows. The proposed text differs from the current in the escape of `é` and the non-BMP character (raw UTF-8), the tagged floats and large int, and the digest. The set `{"~", "é"}` is ordered differently by the two forms (`["\u00e9","~"]` now, `["~","é"]` proposed); the non-BMP set orders emoji first under both, so a code-point sort would be the wrong rule; `a`, `a b`, `a!` order as `['a b', 'a!', 'a']` by the rule against `['a', 'a b', 'a!']` raw. `-0.0` and `0.0` hash alike (JCS writes both `0`), `1` and `1.0` and `True` and `1` still differ. The verifier's digest from the line equals the line's `hash`. The declarations fingerprint is stable (it contains the callables as `["ref", ...]`). Separately, `rfc8785_appendix_b.py` checks the hand-rolled number function against all of RFC 8785 Appendix B's samples (the table copied from the RFC) and `rfc8785_oracle.py` against `rfc8785` 0.1.4 (run with `--with rfc8785==0.1.4`):

```
RFC 8785 Appendix B: 24 samples equal, 2 refused (NaN, infinity)
agrees with rfc8785 on 14 numbers, 8 strings and one nested array
```

## Flags

- `spec/functional/base.py`: `canonical` (the new tags and order), `entry`'s docstring and Raises (`UnicodeEncodeError`, the large-int tag), and the spec's `intact` tests change in phase 4. `spec/logical/clock.py` calls `ex._h` and needs no edit. This record edits none of them.
- `-0.0` and `0.0` collide (above); say so in the port or tag negative zero.
- PD-4's line is the stored form; PD-4 owns its shape and the line-to-`Entry` projection (about 50 lines, both directions, in its estimate; the inverse yields a `TimedEnvelope` always, since a line has `time`), PD-2 the codec.
- The tag table is part of the verifier's contract; it is versioned by `byooschema`.

## Traces

- handed-on: 7.3-row-5
- logical: `MISSION-2.md` R-9 (content-hashed, schema-versioned, immutable)
- logical: `notes/mission-2/architecture/trade-studies/logging-form.md` (per-event content hash; chain in the store)
- cross-reference: PD-2 (the codec), PD-4 (the stored line and `byooschema`), PD-7 (the issuer as `<iss>#<sub>` in `Who.subject`)

## Dependency effect

Core runtime: none. Test group: `rfc8785` (0.1.4) as the oracle for the serialiser's tests.

## Code estimate

About 55 core lines (serialiser 45, edits to `canonical` about 10). No import does the job without a third core dependency; `rfc8785` is pure Python and could be imported, but the core's runtime limit is two (two today, none after PD-8; the core counts 15,029 lines today against a limit of 14,998 by `scripts/count_core.py`, extras counting until the chief engineer rules otherwise, R-K). The scratch sketch is not core code and is not counted.

```yaml
decision: PD-3
status: proposed
core_runtime_deps_added: []
thin_code_lines: 55
adapter_lines: 0
serves: [7.3-row-5]
```
