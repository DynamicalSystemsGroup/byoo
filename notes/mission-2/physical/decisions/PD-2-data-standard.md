# PD-2: The logical types keep their stdlib dataclasses; a thin JSON codec writes the wire

Proposed 27 Dec 2026, from S2 (`sprints/S2-data-standard.md`).

## Call

byoo writes, in the core, a codec of about 130 lines (`to_wire`, `from_wire`) over the standard library's `json`, for the 19 logical types that cross a boundary (listed in S2); `Envelope`, `TimedEnvelope` and `Entry` are not among them, since every entry that crosses or is stored is PD-4's line and those dataclasses exist only for PD-4's projection. No import: the logical dataclasses are the data standard. The wire is JSON, UTF-8, one value per message and per store line, by the rule table in S2 ("The wire's rule"): a declared-type position is plain JSON (dataclass and NamedTuple as objects in field order, a `type` key for a subclass or a union arm, tuple as array, frozenset as an array in PD-3's order, floats by PD-3's number text so `-0.0` is `0`); a position whose type does not fix its elements (`object`, bare `tuple`, bare `Mapping`) and any map with a non-string key take the tagged tree of PD-3. The stored line is PD-4's CloudEvents-shaped line (`byooschema` (on the stored line only; a tool-result message carries none, PD-1's one envelope schema versions it), `id`, `source`, `type`, `time`, `subject`, `data`, extensions `n`, `actor`, `roles`, `versions`, `hash`, `provenance`; None omitted), written and read by this codec; PD-3 owns the rule from line to tree to hash and PD-4 the line-to-`Entry` projection. Round trips are equal up to the hash's equivalence (a list returns as a tuple, a set as a frozenset, a Mapping as a dict, `-0.0` as `0.0`). The MCP adapter (MCP SDK, which carries pydantic) derives the one envelope schema PD-1 publishes from the same dataclasses with `pydantic.TypeAdapter`; a test in `tests/physical` checks the codec's output against it on declared positions (a schema cannot describe an `object` value; those have the codec's round-trip tests). Declarations: the data part is fingerprinted by PD-3's tagged tree (callables as `["ref", "module:qualname"]`, declaration types in the registry), and an in-process fill receives the frozen `GameDeclaration` itself. The actor's issuer travels in `Who.subject` as `<iss>#<sub>` (PD-7, the PM's ruling R-I); first-class issuer is a proposed revision for D-8.

## Why

R-12 allows no new core runtime dependency; the core has two today (rdflib, pyshacl; none after PD-8 moves them to an extra). The types are few and frozen. The `object` fields and the tuple-keyed maps force a tagged layer under any candidate (run in S2: msgspec raises on a tuple key, pydantic flattens it to text, and both lose a NamedTuple in an `object` field), and that layer is about half of the code, so a library saves about 60 of 130 lines. The schema, which a library does well, lives in the MCP adapter, where pydantic is present anyway. The repository already has the tagged form (`functional.base.canonical`), which this reuses.

## Losing options

- msgspec 0.23.0 in the core: a new core dependency; needs the same tagged layer.
- pydantic 2.14.4 in the core: a new core dependency with four transitive ones; needs the same tagged layer.
- attrs: dropped before scoring; replaces dataclasses the logical level already has.

## What reopens it

The MCP SDK entering the core (R-12's one exception): pydantic would then score 4.25 against A's 4.05 and lead; the call is reopened. A type needing an open-ended union the registry cannot name. A second wire (for example binary) required by a consumer.

## Traces

- handed-on: 7.3-row-9
- handed-on: 7.3-row-5
- handed-on: 7.3-row-8
- logical: LR-2
- logical: LR-25
- logical: `notes/mission-2/logical/boundaries.md` section 7 (the logical data model of Row, Rows, Answer, ProcessedResult)
- cross-reference: PD-3 (the tagged tree and the hash), PD-7 (the issuer)

## Dependency effect

Core runtime: none. Extras: none (the MCP adapter's pydantic comes with the MCP SDK already planned there). Test group: a check that validates codec output against the pydantic-derived schema runs in the MCP adapter's test group.

## Code estimate

About 130 core lines (declared-type walk, the tag reader and registry of the 19 names and the declaration types, the `type` key, the `byooschema` check). The tagged writer is PD-3's 55 lines and the line-to-`Entry` projection is PD-4's, each counted once there; wire and hash together are about 185 core lines. Counted by `scripts/count_core.py` against today's 15,029 lines (limit 14,998), where modules of an extra count until the chief engineer rules otherwise (the PM's ruling R-K); these lines are core, not an extra's. MCP adapter: about 15 lines (the `TypeAdapter` schema builder), outside the core. No import does the job without a new core dependency, and the tagged layer is needed with any of them.

```yaml
decision: PD-2
status: proposed
core_runtime_deps_added: []
thin_code_lines: 130
adapter_lines: 15
serves: [7.3-row-9, 7.3-row-5, 7.3-row-8, LR-2, LR-25]
```
