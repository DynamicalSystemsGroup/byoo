# S2: What data standard and wire encoding do the logical types that cross a boundary take?

One choice, one table. Checked on 27 Dec 2026.

## Question and why it is hard to undo

Four logical values cross the operators' boundary (`Row`, `Rows`, `Finding`, `ProcessedResult`), and so do the envelope, the entries, the permit and refusal, and the declarations' data. `boundaries.md` section 7 row 9 settled the fields; only the encoding is physical. Which standard (stdlib dataclasses with a thin codec, msgspec, pydantic) holds the types and writes them to the wire?

Hard to undo because every client and every stored line reads the wire form, and because a core dependency is an R-12 breach: the core has two runtime dependencies (rdflib, pyshacl) and the limit is two, with an exception only for the MCP SDK where the core needs it.

## Handed-on items closed

- `7.3-row-9` (the encoding of each wire type's fields): closed by the call below (JSON, the codec in the core, the schema from the surface).
- `7.3-row-5` (the schema version that versions the hash's byte form): closed with S3 and PD-3. The version is a string constant (`byoo.entry/1`) that PD-3 uses as the hash's domain tag and that a stored line carries as `schema`. It is not an envelope field, so the logical envelope is unchanged and "an envelope names only the versions it is given" holds.
- `7.3-row-8` (the transport of declarations to a bound fill), as far as encoding goes: a class's declarations are code and data. The data (names, parameters, scopes, role grants, rule forms, weights, event kinds, versions) takes the same codec; the callables (`Condition.fn`, `Hooks.scope`, `interpret`, `tau`, `derive`) are named, not encoded, as `module:qualname` strings. A fill in the server's process receives the frozen `ClassDecl` itself, read-only. A fill in another process receives the data part with its fingerprint (S3's `byoo.decls/1` domain) and loads the callables by name. The server mechanism is S1's.

## Research reused

- RS4 (`notes/mission-2/research/RS4-event-logs.md`) findings 1 and 2: JSON Lines framing; a store line is one JSON value. Not repeated.
- `notes/mission-2/architecture/trade-studies/logging-form.md`: the envelope's fields. Not re-scored; only their encoding is open here.
- Logical sources read: `spec/logical/components.py` (`Row`, `Rows`, `Replied`), `spec/logical/processors.py` (`Finding`, `ProcessedResult`), `spec/functional/base.py` (`Act`, `Ruling`, `Who`, `Read`, `Permit`, `Refusal`, `Estimated`, `Envelope`, `Entry`), `spec/logical/declarations.py`.

Two properties of the types decide the encoding. They are frozen dataclasses and NamedTuples (`Estimated`), with tuples and frozensets (`Envelope.roles`), and `Mapping` fields whose keys are not always strings (`Ruling.reads: Mapping[str, Mapping[object, object]]`, `Belief.observation` keyed by `(case, variable)`). They also hold two-armed unions (`Row.verdict: Permit | Refusal`) and `object`-typed values (`Finding.value`, `Row.rel`). Any candidate needs one rule for non-string map keys (a list of key-value pairs) and a tag for the unions.

## Candidates

| ID | Candidate | Concretely |
|---|---|---|
| A | **Stdlib dataclasses and a thin codec** (build) | The logical dataclasses stay as they are. About 90 lines in the core: `to_wire(value)` and `from_wire(type, data)` over `json`, a registry of the dozen crossing types, a `type` tag on the two unions, pairs for non-string keys, a `schema` string on each message. The MCP surface (which has pydantic through the SDK) builds each tool's output schema from the same dataclasses with `pydantic.TypeAdapter` and a test checks that the codec's output validates against it. |
| B | **msgspec** in the core | `msgspec` 0.23.0, BSD-3-Clause, Python >= 3.10, no dependencies, released 28 Nov 2026 (https://pypi.org/project/msgspec/). `msgspec.json.encode`/`decode(type=...)` over dataclasses, tagged unions as `Struct` tags or dataclass support; `msgspec.json.schema`. A new core runtime dependency (a C extension). |
| C | **pydantic** in the core | `pydantic` 2.14.4, MIT, Python >= 3.10, released 19 Nov 2026 (https://pypi.org/project/pydantic/). Four runtime dependencies (`pydantic-core`, `annotated-types`, `typing-extensions`, `typing-inspection`). `TypeAdapter` over the dataclasses, `model_json_schema`. A new core runtime dependency with a transitive tree, though the surface has it anyway. |

attrs (26.1.0, MIT, 19 Mar 2026) was dropped: it would replace the dataclasses the logical level already has and adds a dependency for nothing a codec needs. Neither library's behaviour on the tuple-keyed maps or the `object` fields was run here; both are read from their documentation and assumed to need the same pairs rule as A (unverified, and it does not change the ranking, since the dependency criterion decides).

## Criteria

| ID | Criterion | Source | Weight |
|---|---|---|---|
| deps_r12 | No new core runtime dependency | mission R-12; minimal-dependency rule | 30 |
| thin_core | Least code byoo writes and owns in the core | mission R-12 (14,998-line bound); thin rule | 15 |
| schema_export | A JSON Schema for each tool's output, and a version on the message, without hand-writing it | MCP tool output schema; mission R-9 (schema-versioned) | 15 |
| fidelity | Round-trips each crossing type exactly, including unions, tuples, frozensets, non-string keys | LR-25 (rows reach the caller whole); `boundaries.md` 7 row 9 | 15 |
| outside_readers | A reader that is not byoo can read the wire without byoo | mission R-9; F-I8 (`logging-form.md`) | 10 |
| replaceable | The choice stays behind the logical interface; replacing it does not touch logical types | LR-2 (a class declares data; no codec in a class) | 10 |
| stability | Maintained, released, licensed, user base beyond us | `WP15-common.md` import rule | 5 |

## Scores

| | A stdlib codec | B msgspec | C pydantic |
|---|---|---|---|
| deps_r12 | 5: nothing added | 1: a new core dependency (C extension) | 1: a new core dependency with four transitive ones |
| thin_core | 3: about 90 lines to own and test | 5: no codec written, a few lines of configuration | 4: about 20 lines of adapters |
| schema_export | 3: no schema in the core; the surface derives it with pydantic and a test checks agreement | 4: `msgspec.json.schema` | 5: native, and what the MCP SDK uses |
| fidelity | 4: exact for what the registry names; unions and pairs are written by us and tested | 4: dataclasses and unions supported; `object` fields decode untyped | 4: smart unions; same `object` limit |
| outside_readers | 4: plain JSON objects with a `type` tag and a `schema` string | 4: plain JSON | 4: plain JSON |
| replaceable | 5: it is ours; swapping in B or C later changes `to_wire` only | 4: needs typed decode targets, little leaks | 3: model idioms and validators tend to leak into the types |
| stability | 5: standard library | 3: 0.x, one main maintainer | 5: very wide user base, 2.14 line |
| **Total** | **4.15** | **3.20** | **3.20** |

## Robustness

Method: for each criterion in turn its weight runs 0 to 100, the others keep their proportions and are rescaled to 100 minus it; the totals are recomputed (0.01 step); the flip is the first weight at which another candidate leads alone. Then the winner loses one point on each criterion in turn. Output of the check (`rob.py`, a scratch script, run on 27 Dec 2026):

```
S2 {'stdlib_codec': 4.15, 'msgspec': 3.2, 'pydantic': 3.2} winner stdlib_codec
   deps_r12 30 flip: none in 0..100
   thin_core 15 flip: (42.38, 'msgspec')
   schema_export 15 flip: (42.38, 'pydantic')
   fidelity 15 flip: none in 0..100
   outside_readers 10 flip: none in 0..100
   replaceable 10 flip: none in 0..100
   stability 5 flip: none in 0..100
   winner -1 on deps_r12 -> ['stdlib_codec'] 3.85
   winner -1 on thin_core -> ['stdlib_codec'] 4.0
   winner -1 on schema_export -> ['stdlib_codec'] 4.0
   winner -1 on fidelity -> ['stdlib_codec'] 4.0
   winner -1 on outside_readers -> ['stdlib_codec'] 4.05
   winner -1 on replaceable -> ['stdlib_codec'] 4.05
   winner -1 on stability -> ['stdlib_codec'] 4.1
```

A leads unless thin_core (to msgspec) or schema_export (to pydantic) is weighted above 42 against a base of 15. That is the case where the weights reject R-12, which the mission does not allow. Note the winner is robust because two of three candidates carry the same R-12 breach; if the MCP SDK entered the core (the one R-12 exception), pydantic would no longer be a new dependency and C's deps_r12 would rise to 5: C would then total 4.40 against A's 4.15 (computed by hand: 150+60+75+60+40+30+25 = 440). The call reopens on that condition (see PD-2).

## Recommendation

A. The wire is JSON: one UTF-8 JSON value per message and per store line. Each crossing type is its logical dataclass, written by `to_wire` as a JSON object with its fields in the order the code gives them (the order the `boundaries.md` table gives), a `type` tag on `Permit`/`Refusal` and on any union, maps with non-string keys as lists of `[key, value]` pairs, frozensets as sorted lists, and a top-level `schema` string on a message and on a stored line. The core imports nothing new. The surface derives the JSON Schema from the same dataclasses with the SDK's pydantic, and a test (`tests/physical`) checks the codec's output against it, so the two cannot drift. This form is the wire only; the hashed byte form is S3's and is not the wire form.

```yaml
sprint: S2
weights: {deps_r12: 30, thin_core: 15, schema_export: 15, fidelity: 15, outside_readers: 10, replaceable: 10, stability: 5}
candidates:
  stdlib_codec: {deps_r12: 5, thin_core: 3, schema_export: 3, fidelity: 4, outside_readers: 4, replaceable: 5, stability: 5}
  msgspec: {deps_r12: 1, thin_core: 5, schema_export: 4, fidelity: 4, outside_readers: 4, replaceable: 4, stability: 3}
  pydantic: {deps_r12: 1, thin_core: 4, schema_export: 5, fidelity: 4, outside_readers: 4, replaceable: 3, stability: 5}
winner: stdlib_codec
```
