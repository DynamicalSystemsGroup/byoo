# PD-8: Neither rdflib nor pySHACL is a core runtime dependency

**Call.** The core's runtime dependencies are none beyond the standard library. `rdflib` (7.6.x, BSD-3-Clause) and `pyshacl` (0.40.x, Apache-2.0) leave `[project].dependencies` and are declared by the RDF representation package (an extra, `byoo[rdf]`, or its own distribution; the component map names the packaging), where the loader (CN-33), conformance runner (CN-35), locality (CN-36) and Turtle view (CN-59) live, 1,025 lines of M3's core. The core calls `conform` only through the domain contract (LB12) and types the finding itself (LB3). Version ranges carry over: `pyshacl>=0.40.2,<0.41`, `rdflib>=7.6,<8`. Basis: sprint S8 (`sprints/S8-conformance-engine.md`), winner `move_both` 4.70 against 2.90 and 1.75.

**Why.** No kept concept needs an engine: assembly's checks read declarations (CN-05 to CN-09), and `spec/logical/` imports neither library. Measured on the existing venv: `import byoo` 25 ms and loads neither; `import byoo.domain` today costs about 106 ms and pulls `rdflib`; `rdflib` is 3.6 MB and `pyshacl` with its closure 10.8 MB (14.4 MB together). Mission R-2 and R-12 are met by zero rather than by the limit of two.

**Losing options.**
- `keep_both` (1.75): two representation libraries in the core against R-2, 14 MB and 127 to 290 ms of import for nothing the core calls.
- `rdflib_only` (2.90): still a representation's library in the core; no logical call needs it.

**What reopens it.**
- The encoding of declarations, or a wire form the core itself reads, is chosen as RDF (Turtle, JSON-LD): then `rdflib` has a core use and `rdflib_only` returns. The encoding sprint must not do this without reopening this record.
- A function in the core's contracts calls a shape engine directly rather than the `conform` call.
- The RDF package turns out to be the only representation anyone installs and the extra is judged a hurdle: then it is a packaging default, not a core dependency.

**Traces.**
logical: LB12
logical: LB3
logical: CN-34
handed-on: WP13-logical-5.1
handed-on: WP15-default-rdflib-pyshacl
handed-on: R-12-count

**Dependency effect.** Core runtime: removed (`pyshacl`, `rdflib`), none remain. Extras: `rdf` (`rdflib`, `pyshacl`), owned by the RDF representation package. Test groups: the contract suite for the RDF adapter installs the extra; the core's own tests need neither, and an import-graph test (mission R-2) asserts it.

**Code estimate.** 0 lines of core code: the call is a protocol on LB12, written in the domain contract, and no import is involved. The 1,025 lines move out of the core's count, which is where R-12 is gained; they are not written again.

```yaml
decision: PD-8
status: proposed
core_runtime_deps_added: []
thin_code_lines: 0
serves: [LB12, LB3, CN-34, WP13-logical-5.1, WP15-default-rdflib-pyshacl, R-12-count]
```
