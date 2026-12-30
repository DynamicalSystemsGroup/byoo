# PD-8: Neither rdflib nor pySHACL is a core runtime dependency

**Call.** The core's runtime dependencies are none beyond the standard library. `rdflib` and `pyshacl` leave `[project].dependencies` and become the extra `rdf` of the one `byoo` distribution (PD-6's shape; the extras are `rdf` and `mongo`): `pip install byoo[rdf]`. `pyshacl>=0.40.2,<0.41` (Apache-2.0) pulls `rdflib[html]` (BSD-3-Clause) and `owlrl`; the extra lists both libraries at M3's ranges (`rdflib>=7.6,<8`). Under that extra live the RDF adapter (PD-6) and the RDF representation: loader (CN-33), conformance runner (CN-35), locality (CN-36) and Turtle view (CN-59), with `RegionJudge`. The core calls `conform` only through the domain contract (LB12) and types the finding itself (LB3). What ships in the core: neither library and no module that imports one. What is in the extra `rdf`: both libraries, the RDF adapter, the RDF representation and the conformance runner. Basis: sprint S8, winner `move_both` 4.70; `keep_both` and `rdflib_only` also fail the R-2 gate.

**Why.** No kept concept needs an engine: assembly's checks read declarations (CN-05 to CN-09) and `spec/logical/` imports neither library; PD-2 and PD-3 settle a JSON encoding, so nothing the core reads is RDF. Measured on the existing venv: `import byoo` 25 ms and loads neither; `import byoo.domain` today costs about 150 ms and `import byoo.assembly` about 245 ms, both pulling `rdflib`; `rdflib` with `pyparsing` is 3.05 MB and `pyshacl` with its closure 11.4 MB (14.4 MB together). R-2 and R-12 are met by zero, not by the limit of two.

**Prerequisite (phase 4, kept code): the lazy-import split.** This is the rewrite that lets the first mission's kept modules import without the libraries, while they remain; it goes with the representation library (closing plan, section 3: the split goes once RDF leaves the core), since a base built from the logical specification has no module that imports `rdflib` or `pyshacl` to split. The figures below are that rewrite's; its estimate is not revisited in WP19: the reckoning counts it as stated. With `rdflib`, `pyshacl` and `owlrl` blocked by a meta-path finder, 36 of byoo's 66 modules fail to import (assembly 8, domain 8, records 13, step 7; re-run here, confirming the reviewer's count). The cause is partly the package `__init__` files, so the rewrites are:
- `domain/__init__.py` (lines 3 to 14) imports `conform`, `loader` and `region`: it keeps only the graph-free model module and the registry.
- `records/__init__.py` (lines 62 and 64) imports `serialize` and `view` (Turtle and the joined graph): they go to the extra.
- `records/store.py:36` imports `to_turtle` and `from_turtle` and uses them at lines 109, 116 and 376: the kept store writes Turtle today. **Ordering:** PD-4's JSON Lines store replaces it first; PD-8's split follows.
- `step/__init__.py` imports `judge`, `state` and `records_port`: `judge.py` loses its `byoo.domain` imports (`RegionJudge` goes to the extra); `state` and `records_port` are checked in the same pass.
- Three modules import the loader's names: `assembly/domain.py:29`, `domain/registry.py:28`, `step/judge.py:29`; the model (about 110 lines of `loader.py`) moves to a graph-free core module.
Estimate: about 65 core lines of imports and wiring (the three imports and `judge.py` about 25; the four `__init__` files about 40), plus the 110 model lines moving inside the core; this excludes the store rewrite, which is PD-4's. **Exit criterion:** an import-graph test: no byoo module imports `rdflib`, `pyshacl` or `owlrl` except under the extra's paths, and every core module imports with the three blocked (mission R-2).

**Consequences and reversal.**
- Packages that declare only `rdflib` today and receive `pyshacl` through `byoo` (`ant-entry`, `glossary-entry`, `byoo-registry`, `byoo-surface`, `scat-tools`: `coupling.py`, `tbox.py`, `pairing.py`, `checks/problem.py`) declare `byoo[rdf]` afterwards.
- **Import paths break.** 15 files in the workspace packages (scat-tools 10, glossary-entry 3, ant-entry 1, byoo-surface 1; that package's `stores/git.py:71` imports from `byoo.records`) and about 97 files under `tests/` use `load_domain`, `checked_region`, `judge_region`, `to_turtle`, `from_turtle`, `JoinedGraph`, `names_of`, `RegionJudge` or `byoo.domain` (my `grep` count; the reviewer found 98). Their imports move to the extra's paths; the follow-on is a named phase-4 package (scope R-5), done by that package's PM with the split, and its scope is these files.
- Reversal: adding both libraries back to core is one `pyproject.toml` line plus undoing the split (the model module may stay) and the import rewrites above; a later move out costs a breaking change for users, so the call is made before release.
- **The R-12 count (ruling R-K).** `scripts/count_core.py` counts every `.py` under `src/byoo`, and the extra's modules sit there, so they count until the chief engineer rules otherwise. Two readings of this decision alone, from today's 15,029 (ceiling 14,998): extras counted, 15,029 plus about 65 new lines, about 15,094, the moved lines still counted; extras excluded, about 15,029 minus 1,045 plus 65, about 14,049 (1,045 = 1,025 in the six files, minus the 110 model lines that stay, plus the 130-line `RegionJudge`; all line figures here are estimates), before the other decisions' additions. The exclusion is not one line: the core is a single folder in `count_core.py`, which has a working-tree and a git-ref path and is tested in `tests/scripts/test_count_core.py`; `MISSION-2.md` line 157 defines the measure as `.py` under `src/byoo` and line 176 says representation packages are reported beside it. A count exclusion rule is a proposed revision for D-8, his call, not assumed.

**Losing options.**
- `keep_both` (1.75), `rdflib_only` (2.90): a representation's library in the core, against R-2 (a gate); no logical call needs it.

**What reopens it.**
- A requirement to amend R-2.
- A function in the core's contracts that calls a shape engine directly rather than the `conform` call.

**Traces.**
logical: LB12
logical: LB3
logical: CN-34
handed-on: logical.md section 5.1, "Core runtime dependencies" (`notes/mission-2/architecture/logical.md`)
handed-on: MISSION-2.md R-12
handed-on: WP15 scope, "Agent's defaults", rdflib and pySHACL

**Dependency effect.** Core runtime: removed (`pyshacl`, `rdflib`), none remain. Extras: `rdf` (`pyshacl`, `rdflib`). Test groups: the RDF adapter's contract suite installs the extra; the core's tests need neither, and an import-graph test (mission R-2) asserts it.

**Code estimate.** About 65 core lines (see Prerequisite); no import does the job, since this is the split of our own code. Basis: estimated, as the rest of this record (line counts read from today's files and the ranges named; nothing built). Extra lines: the 1,045 moved lines (one figure, above) are in no other record's estimate; PD-6 gives `extra_lines: 290` (348 raw, of 1,120 in all), so the extras' tally from the two records is about 290 plus 1,045, about 1,335, before PD-6's own revisions. `extra_lines` below counts the moved lines, not new code.

**Notes.** CN-34 (rule registry and runner, `registry.py` 761 plus `completeness.py` 177) is disposed `block`, kept, in `concept-audit.md` line 185; `logical.md` CN-34 puts it outside as the representation's runner: this record moves only the graph-bound runner, and the audit's disposition of the registry as a block stands. PD-6's RDF adapter needs `rdflib` without `pyshacl`; installing `byoo[rdf]` brings `pyshacl` and its closure (about 10.8 MB) for it. That is a conscious cost of one extra; a separate `rdf-core` extra could remove it and is not taken.

```yaml
decision: PD-8
status: proposed
core_runtime_deps_added: []
thin_code_lines: 65
extra_lines: 1045
serves: [LB12, LB3, CN-34, "logical.md section 5.1", "MISSION-2.md R-12", "WP15 scope"]
```
