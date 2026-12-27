# S2: What data standard and wire encoding do the logical types that cross a boundary take?

One choice, one table. Checked on 27 Dec 2026.

## Question and why it is hard to undo

The logical values that cross a boundary are 19 types in `spec/functional/base.py`, `spec/logical/components.py` and `spec/logical/processors.py`: `Act`, `Ruling`, `Who`, `Pos`, `Read`, `Queries`, `Estimated`, `Measurement`, `Permit`, `Refusal`, `Outcome`, `Reply`, `Replied`, `Row`, `Rows`, `Finding`, `ProcessedResult`, `Event`, `Report`; the declarations' data crosses to a fill as well (row 8 below). `boundaries.md` section 7 row 9 settled the fields; only the encoding is physical. `Envelope`, `TimedEnvelope` and `Entry` are not wire types of their own: every entry that crosses a boundary or is stored is PD-4's line, and the three dataclasses exist on the wire side only as the line's projection (PD-4). Which standard (stdlib dataclasses with a thin codec, msgspec, pydantic) holds the types and writes them to the wire?

Hard to undo because every client and every stored line reads the wire form, and because a core dependency is an R-12 breach: the core has two runtime dependencies today (rdflib, pyshacl; PD-8 moves both to an extra) and the limit is two, with an exception only for the MCP SDK where the core needs it.

## Handed-on items closed

- `7.3-row-9` (the encoding of each wire type's fields): closed by the call below (JSON; the rule for each position; the codec in the core; the output schema from the surface).
- `7.3-row-5` (the schema version that versions the hash's byte form): closed with S3 and PD-3. The version is a string, `byoo.entry/1`, which PD-3 uses as the hash's domain tag and which each stored line carries as its `byooschema` field; a verifier selects its hash rule by it, so it is exercised, not only declared. It is not an envelope field, so the logical envelope is unchanged.
- `7.3-row-8` (the transport of declarations to a bound fill), as far as encoding goes: a class's declarations are code and data. The data (names, parameters, scopes, role grants, rule forms and weights, event kinds, versions) takes this wire; the callables (`Condition.fn`, `Hooks.scope`, `interpret`, `tau`, `derive`) are named, not encoded, as `module:qualname` strings. A fill in the server's process receives the frozen `ClassDecl` itself, read-only. A fill in another process receives the data part with its fingerprint and loads the callables by name. The fingerprint (`byoo.decls/1`) is PD-3's: the tagged tree of the data part (`ClassDecl`, `Condition`, `Rule`, `Hooks`, `Action`, `Roles`, `Loss`, `Metric`, `EventKind` and `LogRule` are in the type registry; a callable is the tag `["ref", "module:qualname"]`; frozensets are ordered by PD-3's rule), serialised by PD-3's rules. It is not this wire's bytes, which carry no callable. The server mechanism is S1's.

## Research reused

- RS4 (`notes/mission-2/research/RS4-event-logs.md`) findings 1 and 2: JSON Lines framing; a store line is one JSON value. Not repeated.
- `notes/mission-2/architecture/trade-studies/logging-form.md`: the envelope's fields. Not re-scored; only their encoding is open here.
- Logical sources read: `spec/logical/components.py` (`Row`, `Rows`, `Replied`), `spec/logical/processors.py` (`Finding`, `ProcessedResult`), `spec/functional/base.py` (the other types and `canonical`), `spec/logical/declarations.py`.

What the types are decides the encoding. They are frozen dataclasses and NamedTuples (`Queries`, `Estimated`, `Measurement`), with tuples and frozensets (`Envelope.roles`). Many fields are typed `object`: `Act.params`, `Finding.value`, the values of `Row.rel` (a `Read` or a position), `Permit.losses`, `Entry.payload`, `Ruling.reads` (a `Mapping[str, Mapping[object, object]]`), `Read.value`. Some maps are keyed by tuples (`Belief.observation` by `(case, variable)`), and `Row.verdict` is a union of `Permit` and `Refusal`. A codec keyed on declared types alone cannot read an `object` field back: the type is not in the data. The repository already has a typed form for exactly this, `functional.base.canonical` (`["dc", name, fields]`, `["map", pairs]`, `["seq", ...]`, `["set", ...]`, `["bytes", hex]`).

## The wire's rule

JSON, UTF-8, one value per message and per stored line. By position:

| Declared position | Wire |
|---|---|
| str, bool, None, int | plain JSON (an int beyond 2^53-1 as its decimal string, the only case where a plain number would lose digits) |
| float | a plain JSON number written by PD-3's number rule (ECMAScript text), so `-0.0` is written `0` and reads back as `0.0`, as the hash treats it |
| dataclass | a JSON object, fields in the code's order; a value whose class is a subclass of the declared class (`Reply` against `Replied`) carries a `type` key naming its class, and so does an arm of a union of dataclasses (`Permit` or `Refusal`) |
| NamedTuple at a declared position (`Row.estimate`: `Estimated` or None) | a JSON object, fields in order, as a dataclass; null for None |
| `tuple[X, ...]`, `list[X]` | a JSON array, read back as a tuple |
| `frozenset[str]` (an envelope's roles, on the line) | a JSON array ordered by PD-3's order rule, read back as a frozenset |
| `Mapping[str, X]` | a JSON object, keys ordered by the same rule, read back as a dict |
| a position whose type does not fix its elements: `object`, bare `tuple`, bare `Mapping` (`Estimated.l_hat`, `delta`, `reads`; `Measurement.values`, `within`, `reads`; `Queries.reads`; `Ruling.reads`; `Act.params`; `Finding.value`; `Permit.losses`; `Entry.payload` (a `Mapping[str, object]`: the object values are tagged, the mapping is the tagged `map`); the values of `Row.rel`), and any map with a non-string key | the tagged tree of PD-3, with its registry of the type names |

`byooschema` (`byoo.entry/1`) rides on the stored line only (and so on each entry a result returns in `entries`, which is that line); a tool-result message carries no schema string of its own (PD-1's one envelope schema versions the message). The stored line is PD-4's CloudEvents-shaped line (`specversion`, `id`, `source`, `type`, `time`, `subject`, `datacontenttype`, `data`, and the extensions `byooschema`, `n`, `actor`, `roles`, `versions`, `hash`, `provenance`; a None field is omitted). The codec writes and reads it: `data` is the payload's tagged tree, `actor` an object (`subject`, `claims`), `roles` an array in PD-3's order. PD-3 owns the rule from line to tree to hash.

A round trip is equal up to the hash's equivalence: a list returns as a tuple, a set as a frozenset, a Mapping as a dict, `-0.0` as `0.0`. The plain claim for outside readers holds at declared positions; the tagged positions follow PD-3's documented table.

## Candidates

| ID | Candidate | Concretely |
|---|---|---|
| A | **Stdlib dataclasses and a thin codec** (build) | The logical dataclasses stay as they are. About 130 core lines: `to_wire` and `from_wire` over `json`: the declared-type walk, the tag reader and the registry of the 19 type names (and the declarations' data types), the `type` key. The tagged writer is PD-3's 55 lines (it also serves the hash) and the line-to-`Entry` projection, both directions, is PD-4's (about 50); each is counted once, in its own record: the wire and the hash together are about 185 core lines. The MCP surface (which has pydantic through the SDK) builds each tool's output schema from the same dataclasses with `pydantic.TypeAdapter`, and a test checks the codec's output against it on the declared positions. |
| B | **msgspec** in the core | `msgspec` 0.23.0, BSD-3-Clause, Python >= 3.10, no dependencies, 28 Nov 2026, compiled extension distributed as platform wheels (https://pypi.org/project/msgspec/). `msgspec.json.encode`/`decode(type=...)`, `msgspec.json.schema`. A new core runtime dependency. |
| C | **pydantic** in the core | `pydantic` 2.14.4, MIT, Python >= 3.10, 19 Nov 2026 (https://pypi.org/project/pydantic/). Four runtime dependencies (`pydantic-core`, `annotated-types`, `typing-extensions`, `typing-inspection`). `TypeAdapter` over the dataclasses, JSON Schema export. A new core runtime dependency with a transitive tree. |

attrs (26.1.0, MIT, 19 Mar 2026) was dropped before scoring: it would replace the dataclasses the logical level already has and adds a dependency for nothing a codec needs.

Run here (`S3-scratch/libs_check.py`; the committed scratch of S2 and S3 shares that folder, the only place the blast zone allows snippets; under `uv run --frozen --with msgspec==0.23.0 --with pydantic==2.14.4 python`, not editing `pyproject.toml`):

```
msgspec 0.23.0 pydantic 2.14.4
msgspec tuple key: TypeError Only dicts with str-like or number-like keys are supported
pydantic tuple key dump: b'{"c1,v":1}'
msgspec NamedTuple in object: b'{"value":[[1.0,2.0]]}' -> Finding(value=[[1.0, 2.0]])
pydantic: b'{"value":[[1.0,2.0]]}' -> Finding(value=[[1.0, 2.0]])
```

So neither library keeps a tuple-keyed map (msgspec raises; pydantic flattens the key to the text `c1,v`, which is lossy and silent) or a NamedTuple in an `object` field (both write a bare array and read back a list). Each would need the tagged layer above for positions of rule 2, the same code A writes; the libraries then do only position 1.

## Criteria

| ID | Criterion | Source | Weight |
|---|---|---|---|
| deps_r12 | No new core runtime dependency | mission R-12; minimal-dependency rule | 30 |
| thin_core | Least code byoo writes and owns in the core, with the tagged layer counted for each | mission R-12 (14,998-line bound); thin rule | 15 |
| schema_export | A JSON Schema for each tool's output, and a version on the message, without hand-writing it | MCP tool output schema; mission R-9 (schema-versioned) | 15 |
| fidelity | Round-trips each crossing type exactly, including `object` fields, unions, NamedTuples, tuples, frozensets and non-string keys | LR-25 (rows reach the caller whole); `boundaries.md` 7 row 9 | 15 |
| outside_readers | A reader that is not byoo can read the wire without byoo | mission R-9; F-I8 (`logging-form.md`) | 10 |
| replaceable | The choice stays behind the logical interface; replacing it does not touch the logical types | LR-2 (a class declares data; no codec in a class) | 10 |
| stability | Maintained, released, licensed, user base beyond us | `WP15-common.md` import rule | 5 |

## Scores

| | A stdlib codec | B msgspec | C pydantic |
|---|---|---|---|
| deps_r12 | 5: nothing added | 1: a new core dependency | 1: a new core dependency, four transitive |
| thin_core | 3: about 130 lines of its own, with the tagged writer (PD-3's 55) shared | 4: still the tag reader and the tagged positions (about 50 lines) plus configuration (about 20), against A's 130; the declared-type walk is the library's | 4: as B (about 50 lines of tag reader and about 20 of adapters) |
| schema_export | 3: none in the core; the surface derives the one envelope schema PD-1 publishes with pydantic, and a test checks agreement on declared positions only, since a schema cannot describe an `object` value | 4: `msgspec.json.schema`, same limit on `object` | 5: native, and what the MCP SDK uses, same limit on `object` |
| fidelity | 4: equal up to the hash's equivalence at every position; the unions and the registry are ours and tested (the round trip in `jcs_example.py` passes) | 3: exact only with A's tagged layer added; alone it raises on tuple keys and loses NamedTuples in `object` fields (run above) | 3: as B; alone it flattens tuple keys silently |
| outside_readers | 3: plain at declared positions, tagged elsewhere (the table is documented) | 3: the same wire, since the tagged layer is needed | 3: the same wire |
| replaceable | 5: it is ours; swapping in B or C later changes `to_wire` only | 4: typed decode targets, little leaks into the types | 4: the plan uses `TypeAdapter` over plain dataclasses, which leaks nothing |
| stability | 5: standard library | 3: version 0.23.0, a pre-1.0 line | 5: a very wide user base, 2.14 line |
| **Total** | **4.05** | **2.80** | **3.05** |

## Robustness

Method: for each criterion in turn its weight runs 0 to 100, the others keep their proportions and are rescaled to 100 minus it; the totals are recomputed (0.01 step); the flip is the first weight at which another candidate leads alone (a tie is reported as such). Then the winner loses one point on each criterion in turn. Output of `S3-scratch/rob.py` (committed), run on 27 Dec 2026:

```
S2 {'stdlib_codec': 4.05, 'msgspec': 2.8, 'pydantic': 3.05} winner stdlib_codec
   deps_r12 30 flip: 0.0 -> ['pydantic']
   thin_core 15 flip: 57.5 -> tie ['pydantic']
   schema_export 15 flip: 43.34 -> ['pydantic']
   fidelity 15 flip: none in 0..100
   outside_readers 10 flip: 100.0 -> tie ['msgspec', 'pydantic']
   replaceable 10 flip: none in 0..100
   stability 5 flip: 100.0 -> tie ['pydantic']
   winner -1 on deps_r12 -> ['stdlib_codec'] 3.75
   winner -1 on thin_core -> ['stdlib_codec'] 3.9
   winner -1 on schema_export -> ['stdlib_codec'] 3.9
   winner -1 on fidelity -> ['stdlib_codec'] 3.9
   winner -1 on outside_readers -> ['stdlib_codec'] 3.95
   winner -1 on replaceable -> ['stdlib_codec'] 3.95
   winner -1 on stability -> ['stdlib_codec'] 4.0
S2 with the SDK in the core: {'stdlib_codec': 4.05, 'msgspec': 2.8, 'pydantic': 4.25}
```

A leads at every base weight and loses under single-weight changes only where deps_r12 is given weight 0 (pydantic then leads), schema_export above 43, or thin_core above 57. It loses one point on any criterion and still leads. The base weight on deps_r12 carries the result: R-12 forbids the other two. If the MCP SDK entered the core (R-12's one exception), pydantic would no longer be a new dependency and would score 4.25 against A's 4.05: it would then lead, and PD-2 is reopened (the last line of the output). The libraries save about 60 of A's 130 lines, since all three need the tagged layer.

## Recommendation

A. The wire is the rule above: JSON, plain at declared positions, tagged (PD-3's tree) at `object` positions and non-string-keyed maps, `byooschema` on a message and a stored line. The core imports nothing new. The surface derives the one envelope schema (PD-1 publishes one, not one per tool) from the same dataclasses with the SDK's pydantic, and a test (`tests/physical`) checks the codec's output against it on declared positions; `object` values are outside any schema and are covered by the codec's own round-trip tests. This wire is for messages and stored lines (PD-4's line); the hashed bytes are PD-3's serialisation of the tagged tree built from the line.

```yaml
sprint: S2
weights: {deps_r12: 30, thin_core: 15, schema_export: 15, fidelity: 15, outside_readers: 10, replaceable: 10, stability: 5}
candidates:
  stdlib_codec: {deps_r12: 5, thin_core: 3, schema_export: 3, fidelity: 4, outside_readers: 3, replaceable: 5, stability: 5}
  msgspec: {deps_r12: 1, thin_core: 4, schema_export: 4, fidelity: 3, outside_readers: 3, replaceable: 4, stability: 3}
  pydantic: {deps_r12: 1, thin_core: 4, schema_export: 5, fidelity: 3, outside_readers: 3, replaceable: 4, stability: 5}
winner: stdlib_codec
```
