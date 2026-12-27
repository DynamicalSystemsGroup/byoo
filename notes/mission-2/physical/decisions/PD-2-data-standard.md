# PD-2: The logical types keep their stdlib dataclasses; a thin JSON codec writes the wire

Proposed 27 Dec 2026, from S2 (`sprints/S2-data-standard.md`).

## Call

byoo writes, in the core, a codec of about 90 lines (`to_wire`, `from_wire`) over the standard library's `json`, for the dozen logical types that cross a boundary (`Row`, `Rows`, `Finding`, `ProcessedResult`, `Replied`, `Act`, `Ruling`, `Who`, `Permit`, `Refusal`, `Estimated`, `Envelope`/`Entry`). The wire is JSON: UTF-8, one value per message and per store line, fields in the code's order, a `type` tag on unions, non-string map keys as `[key, value]` pairs, frozensets as sorted lists, and a `schema` string (`byoo.entry/1` for entries; see PD-3) at the top. No import: the logical dataclasses are the data standard. The surface (MCP SDK, which carries pydantic) derives each tool's output schema from the same dataclasses with `pydantic.TypeAdapter`; a test in `tests/physical` checks that the codec's output validates against it. Declarations: the data part takes the same codec, the callables are named as `module:qualname`; an in-process fill receives the frozen `ClassDecl` itself.

## Why

R-12 allows no new core runtime dependency; the core already has two. The types are few and frozen, the codec is small, and keeping it in the core keeps the logical types free of any library's idioms (LR-2). The schema, which is the part a library does well, lives in the surface, where pydantic is present anyway.

## Losing options

- msgspec 0.23.0 in the core: a new core dependency (C extension) for about 90 lines saved; 0.x.
- pydantic 2.14.4 in the core: a new core dependency with four transitive ones; its model idioms tend to leak into the types.
- attrs: dropped before scoring; replaces dataclasses the logical level already has.

## What reopens it

The MCP SDK entering the core (R-12's one exception) makes pydantic a non-new dependency: C then scores 4.40 against A's 4.15 and the call is reopened. A type that needs a recursive or open-ended union the registry cannot name. A second wire (for example binary) required by a consumer.

## Traces

- handed-on: 7.3-row-9
- handed-on: 7.3-row-5
- handed-on: 7.3-row-8
- logical: LR-2
- logical: LR-25
- logical: boundaries.md section 7 (the logical data model of Row, Rows, Finding, ProcessedResult)

## Dependency effect

Core runtime: none. Extras: none (the surface's pydantic comes with the MCP SDK already planned there). Test group: a check that validates codec output against the pydantic-derived schema runs in the surface's test group.

## Code estimate

About 90 lines in the core. No import does the job without a new core dependency, and a dozen frozen types with two unions and one key rule do not need one.

```yaml
decision: PD-2
status: proposed
core_runtime_deps_added: []
thin_code_lines: 90
serves: [7.3-row-9, 7.3-row-5, 7.3-row-8, LR-2, LR-25]
```
