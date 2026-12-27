# S8: Do rdflib and pySHACL stay in the core's runtime dependencies?

Checked 27 Dec 2026, 01:55 (`TZ=America/New_York date`). Reversibility: moving a dependency out of the core is a breaking change for anyone who imported it through byoo, and putting one back is one line; so the choice is hard to undo in one direction only, and is made now, before a release.

## Question and why it is hard to undo

Today the core's two runtime dependencies are `rdflib` and `pyshacl` (`pyproject.toml`, `[project].dependencies`). Mission R-2 removes every representation's library from the core; R-12 allows no more than two core dependencies and no new one but the MCP SDK. The logical level uses neither library (`spec/logical/` imports neither; `logical.md` 5.1: "the logical need is none beyond the standard library"). The question is what, if anything, the core still needs a conformance engine for. Once released, `pip install byoo` pulls whatever is listed, and removing a dependency later breaks users who relied on it transitively.

**What the core needs a conformance engine for (measured by reading).**

- **The assembly checks** read declarations and count authorities (LR-3, LB2). `concept-audit.md` CN-05 to CN-09 (process and pair checks, attributes) are `kept` and import no graph library; only CN-06's `assembly/domain.py` is a domain check, and `grep` finds no `rdflib` or `pyshacl` import in it.
- **The declarations' conformance** is the typed finding (LB3) and one call, `conform`, on the domain contract (LB12); `logical.md` CN-34: "running rules is the representation's (a rule engine over a graph, a query over a table)".
- **SHACL on declarations**: no verdict keeps it. CN-35 (`domain/conform.py`, 158 lines, imports `pyshacl`) is `moved out` to the RDF representation package, "R-2 and R-12 keep a representation's engine out of the core".
- **A prerequisite in kept code (phase 4).** Three kept modules import names from the rdflib-bound loader and `byoo.domain`: `src/byoo/assembly/domain.py:29` (`REFERENCE`, `TEXT`, `VALUE_SET`, `Domain`), `src/byoo/domain/registry.py:28` (`Domain`) and `src/byoo/step/judge.py:29` (`CONFORM`, `conform`, `checked_region`, `judge_region` from `byoo.domain`). The in-memory model (the three kind constants, `FieldDecl`, `RecordTypeDecl`, `EdgeTypeDecl`, `Domain`: `loader.py` lines 32 to 141, about 110) must be split out of `loader.py` into a graph-free core module, and `judge.py` must stop importing `byoo.domain` names (its graph-bound `RegionJudge`, from line 165, about 130 lines, goes with the extra). Until then `import byoo.assembly` loads rdflib (measured below). The package `__init__` files carry more of it: with the three libraries blocked, 36 of 66 modules fail to import (assembly 8, domain 8, records 13, step 7), so `domain/`, `records/` and `step/__init__.py` are rewritten too, and `records/store.py` (which writes Turtle, lines 109, 116, 376) first gives way to PD-4's store; PD-8 lists them and sets the exit criterion (an import-graph test). This is phase-4 work; the move reverses the first mission's install surface.
- Today's `import rdflib` sites in `src/` are seven files, all with a moved-out verdict except one part of a kept concept: `records/serialize.py` 139 and `records/view.py` 182 (CN-59), `domain/loader.py` 305 (CN-33), `domain/region.py` 196 and `domain/neighbourhood.py` 45 (CN-36), `domain/conform.py` 158 (CN-35), and `step/judge.py` 298 (CN-50, kept; its `RegionJudge` is graph-bound and `rdflib` is a `TYPE_CHECKING` import there, so the kept `WholeJudge` needs none of it, once `step` stops importing the graph-bound `byoo.domain` names). The six whole files total 1,025 lines (139 + 182 + 305 + 196 + 45 + 158). One figure for what leaves the core's count: 1,025 minus the 110-line model that stays in the core, plus the 130-line `RegionJudge` that leaves `judge.py`, is about 1,045 (estimates, from line counts and ranges read, not from a built result).

## Handed-on items closed

- The scope's default "whether rdflib and pySHACL stay in the core" (`work-packages/WP15-scope-of-work.md`, "Agent's defaults").
- `notes/mission-2/architecture/logical.md`, section 5.1, row "Core runtime dependencies": its open line, "a dependency the physical design finds the core needs (phase 3)": none found.
- `MISSION-2.md` R-12: the core's runtime dependency list at the end of phase 4 (this call fixes it at none).

## Research reused

- `notes/mission-2/research/concept-audit.md`: CN-33, CN-35, CN-36, CN-59 (moved out), CN-50 (kept), "The M3 baseline" (core runtime dependencies `pyshacl`, `rdflib`).
- `notes/mission-2/architecture/logical.md` 5.1 and CN-34; `mvp-cut.md` (representation packages hold `rdflib`, "and `pyshacl` if a shape engine is kept").
- `notes/mission-2/architecture/trade-studies/domain-interface.md` D1 and D3 (D3, RDF as the common model in the core, "reused as is", costs `rdflib` and `pyshacl` in the core). RS1 finding 5.

Not repeated: the SDK (S1) and the declarations' encoding (S2, S3: PD-2 and PD-3 settle JSON, so the one risk this sprint first named, an RDF encoding read by the core, is discharged).

## Candidates

| Id | Candidate | Concretely |
|---|---|---|
| `keep_both` | Reuse as is | Core runtime: `pyshacl>=0.40.2,<0.41` (Apache-2.0, 0.40.2, PyPI 28 Oct 2026) and `rdflib>=7.6,<8` (BSD-3-Clause, 7.6.0, PyPI 13 Feb 2026). Sources: https://pypi.org/project/pyshacl/, https://pypi.org/pypi/rdflib/json. |
| `move_both` | Both to the RDF representation package | Core runtime dependencies: none (standard library). The RDF package declares both (an extra such as `byoo[rdf]` or its own distribution; the packaging is the component map's). The adapter's `conform` runs `pyshacl`; the loader and Turtle view use `rdflib`. |
| `rdflib_only` | `rdflib` stays, `pyshacl` leaves | Core runtime: `rdflib` alone, for the graph view and declarations' Turtle; `pyshacl` in the RDF package. |

## Measurements

All with `uv run --frozen` in the WP15 worktree's existing venv (Python 3.12.12; nothing installed, `pyproject.toml` and `uv.lock` untouched). `-X importtime` cumulative microseconds of the last line, three runs.

```text
python -c pass            site: 2676 / 2692 / 2302 us
import byoo               25721 / 26099 / 24320 us      (no rdflib, no pyshacl in sys.modules)
import rdflib             144202 / 131927 / 127244 us   (225 modules loaded)
import pyshacl            296741 / 277862 / 289317 us   (322 modules; includes rdflib)
import byoo.domain        149340 / 147259 / 151248 us (rdflib True, pyshacl False)
import byoo.assembly      251876 / 242200 / 243961 us (rdflib True; assembly imports the domain loader)
import byoo.process       rdflib False
import byoo.step          rdflib True ; byoo.records True ; byoo.domain True
core lines (count_core.py, working tree): 15029; dependencies: pyshacl rdflib
```

Install size, `du -sk` of the venv's packages (closure by `Requires`: pyshacl needs owlrl, packaging, prettytable, rdflib; rdflib needs pyparsing, html5rdf; prettytable needs wcwidth):

```text
rdflib 2568 KB + pyparsing 484                       = 3,052 KB   (rdflib needs only pyparsing here)
pyshacl 6708 + owlrl 232 + prettytable 140 + wcwidth 3200 + packaging 536 + html5rdf 552 = 11,368 KB
   (html5rdf arrives through pyshacl's `rdflib[html]`; packaging and wcwidth may be shared)
both: 14,420 KB (about 14 MB) of a 30,552 KB site-packages (the venv also holds the spec and dev groups)
```

`scripts/count_core.py` counts `.py` lines under `src/byoo` (15,029 now; R-12's ceiling 14,998) and reads `[project].dependencies`. `move_both` takes about 1,045 lines (1,025 - 110 + 130, estimated) out of the count and the dependency count to zero; it is the count script's own measure of R-12 that this call moves most.

## Criteria

| Criterion | Source | Weight |
|---|---|---|
| `floor`: core runtime dependencies stay few; none is a representation's | mission R-2, R-12; the minimal-dependency rule | 30 |
| `logical_need`: the core makes no call that needs the engine | `logical.md` 5.1, CN-34, LB12; LR-3 | 25 |
| `cost`: import time and install size of the core | R-12 ("simpler, measured"); measurements above | 15 |
| `rdf_capability`: the RDF representation loses nothing (conform, load, view) | mission G7, R-6; OB1 | 15 |
| `reversibility`: cost of undoing the call later | `architecture-practice.md` | 15 |

## Scores

| | keep_both | move_both | rdflib_only |
|---|---|---|---|
| floor | 1: two representation libraries in the core against R-2 | 5: none | 3: one dependency, still a representation's library |
| logical_need | 1: no core call needs either (CN-34, CN-35) | 5: none needed | 2: no logical call needs `rdflib`; only the unsettled encoding of declarations could |
| cost | 1: +14 MB, +127 to 290 ms at import | 5: 0 MB, 0 ms (stdlib) | 3: +3.05 MB, +127 to 144 ms |
| rdf_capability | 5: unchanged | 4: unchanged once the extra is installed | 4: as `move_both`; the shapes engine is in the package |
| reversibility | 2: removing later breaks users | 4: adding back is one line, no break | 3: a later removal of `rdflib` still breaks users |

## Gates

`keep_both` and `rdflib_only` each leave a representation's library in the core, which mission R-2 forbids; they fail that gate and would be excluded even if they scored higher. The weighted table is kept to show the margin, not to license them. Only an amendment of R-2 would reopen them.

## Robustness

Recomputed by the snippet below (single-weight sweep, others rescaled in proportion; every single-cell score changed by one).

```text
S8 totals: {'keep_both': 1.75, 'move_both': 4.7, 'rdflib_only': 2.9}
weighted maximum: move_both | yaml winner: move_both | match: True | tie: False
single-weight sweep (others rescaled in proportion; step 0.01; first weight at which another candidate leads):
  floor (base 30): none in 0..100
  logical_need (base 25): none in 0..100
  cost (base 15): none in 0..100
  rdf_capability (base 15): another leads from 78.49 (keep_both)
  reversibility (base 15): none in 0..100
single-cell +-1 changes that unseat the winner: none
```

`move_both` leads by 1.8 points; only if `rdf_capability` carried more than 78.5 of the 100 points does `keep_both` lead. The risk this sprint first named, that the declarations' encoding be an RDF form read by the core, is discharged: PD-2 and PD-3 settle JSON over the standard library. Were it ever changed, R-2 would still keep the library out of the core. Snippet: `/private/tmp/claude-501/s/347766081206/scratchpad/score.py` (yaml and numbers above are its input).

## Recommendation

Move both to the extra `byoo[rdf]` of the one `byoo` distribution (PD-6's shape; extras `rdf` and `mongo`), where the RDF adapter and the RDF representation (loader, conformance runner, locality, Turtle view) live; installing `byoo[rdf]` brings `pyshacl` and, through it, `rdflib[html]`. The core has no runtime dependencies beyond the standard library (the MCP SDK stays in the surface, per WP13 U4), after the phase-4 prerequisite above. 

```yaml
sprint: S8
weights: {floor: 30, logical_need: 25, cost: 15, rdf_capability: 15, reversibility: 15}
candidates:
  keep_both: {floor: 1, logical_need: 1, cost: 1, rdf_capability: 5, reversibility: 2}
  move_both: {floor: 5, logical_need: 5, cost: 5, rdf_capability: 4, reversibility: 4}
  rdflib_only: {floor: 3, logical_need: 2, cost: 3, rdf_capability: 4, reversibility: 3}
winner: move_both
```
