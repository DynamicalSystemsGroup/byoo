# Trade study S1: the world model's declaration and laws of motion

Serves C-P1 (Version 0.4), as merged on `dev` at `a34c9298` (the commit read). The symbols cited are `spec/logical/declarations.py::GameDeclaration` and `spec/logical/declarations.py::Action`, as merged at that commit; the study does not read the step function, which WP27 still edits. Logical level; the one physical question asked is what the core's declaration form is built on. "Mission" ids are `MISSION-3.md`'s.

## Question

What does the base build the world model's declaration, its checks and its laws of motion on: its own code, or an existing tool, so that:

- a game holds one world model, each kind of fact has one authority, each write declares what a refused confirm leaves, and the declaration names no other part (C-P1.1 to C-P1.5, C-P1.8);
- the world model carries a name and a comparable version (C-P1.6) and assumes no store or representation (C-P1.7);
- the three updates (a move's, the forecast, an observation's) are declared, each possibly empty, and overwrite only the facts they touch (C-P1.9, C-P1.11), with no form of uncertainty in the base (C-P1.12);
- a value of the wrong kind, or a combination a constraint forbids, is refused naming what was found and where (the slot's tests 1 and 2 in `notes/mission-3/research/slots.md`; mission R-4)?

It serves mission G4 and G7 (the world model is the user's, in any representation) and R-12 and R-18 (no dependency without a recorded study). It is hard to undo because every game's world model is written against the form chosen, and a library's types would reach each game's declaration.

The scope assigns S1 no physical choice (`work-packages/WP28-scope-of-work.md`, the parts table). No hit of `grep -nE "phase 3's|physical choice"` falls in C-P1, so none is left here either.

## Sources

- The contract: `notes/mission-2/architecture/contracts/parts.md`, C-P1 (Version 0.4: revisions 0.2 to 0.3 on his ruling of 30 Dec 2026, 13:33, 1.1; 0.3 to 0.4 on his ruling at 14:30, 4.4). Its Rests on names rec 2: the adapter interface consumes the declared authority and refused-confirm status.
- The research entry: `notes/mission-3/research/slots.md`, "world model" (contract, candidates, takes, departs, placement), whose candidates are the alternatives below. Read 29 Dec; the licences and releases below are re-read on 30 Dec.
- The nearest Mission 2 study, an input under default 3: `notes/mission-2/architecture/trade-studies/domain-interface.md`. It weighed how a world model binds to four representations (the adapter side, now C-B1), and its D3 (RDF as the common model, reused in the core) scored 1 on core size and 3 on most else. D3 here is option D, whose scores are carried in kind: the core importing a representation library is still refused (mission G7). Nothing it weighed moved; the new question (the declaration form and the laws of motion) it did not ask. `gds-core.md` was read and bears only on vocabulary.
- The specification as merged: `spec/logical/declarations.py::GameDeclaration` (its `updates`, `events`, `scope`, `conditions`) and `spec/logical/declarations.py::Action` (its `update`, `values`, `wr`), and `Updates`, whose callables are as C-P1.9 reads. `pyproject.toml`: `dependencies = []`.
- Glossary: `docs/vocabulary/glossary.md`, *world model*, *laws of motion*, *state of play*.
- Tools, read on 2026-12-30 from their public pages: https://pypi.org/pypi/pydantic/json; https://pypi.org/pypi/jsonschema/json; https://pypi.org/pypi/pyshacl/json; https://pypi.org/pypi/linkml/json (licence, latest release and its date, declared requirements); https://www.w3.org/TR/shacl/; https://www.w3.org/TR/owl2-overview/; https://www.w3.org/TR/rdf11-concepts/; https://json-schema.org/specification; https://docs.python.org/3/library/dataclasses.html. SysML v2 (https://www.omg.org/spec/SysML/2.0/) and FMI (https://fmi-standard.org/) are carried from the research entry (read 29 Dec) and not scored, for the reason under Alternatives.

**Re-read after WP27's acceptance (`47c866fd7`).** Commit read: `a34c9298` (the study's stated commit; the contracts and the cited symbols are the same at `7142e125`, as no commit between them touches `spec/` or the contracts). `git diff a34c9298 47c866fd7 --stat` on the cited files: `parts.md` +6 -4; `declarations.py` and `pyproject.toml` unchanged. The `parts.md` change is C-P1.3's and its Rests on and Refusals lines' *status* for a write's declared status (U10), with C-P1's Version 0.4 now 0.5; no meaning changes, and the study already wrote *refused-confirm status*, so no cell, criterion or finding moves, and `GameDeclaration`, `Action` and `Updates` are as read. The study's Sources name C-P1 at Version 0.4: read at that Version, now 0.5, not rewritten. No cell, total, sweep or draw moved, no script was needed, and the recommendation stands. No finding is resolved or opened by WP27.

## Alternatives

| Id | Option | Concretely | Licence; latest release; read | Adds to the core |
|---|---|---|---|---|
| A | **Own code, standard library only** | The declaration is frozen dataclasses (as `spec/logical/declarations.py::GameDeclaration` is); a kind of fact and its authority, refused-confirm status, derivation and version are fields; the assembly checks are plain functions naming the kind or part; the three updates are callables. A game may validate its values with any tool it brings. | Python's `dataclasses`: PSF-2.0 page, 0BSD examples; documents 3.15.3; 2026-12-30 | nothing (`dependencies = []`) |
| B | Pydantic as the declaration form | Each kind and the declaration are Pydantic models; `extra="forbid"` closes the fields; validators hold the cross-checks. | MIT; 2.14.4, 2026-11-19; 2026-12-30 | 4 declared requirements (`pydantic-core` pinned to one version, `typing-extensions` and two more); a Rust extension |
| C | JSON Schema for facts and constraints, own mover | The kinds of fact are a JSON Schema document checked by the `jsonschema` package; the updates and cross-checks stay own code. | JSON Schema 2020-12 (the page names no later one); `jsonschema` MIT, 4.26.0, 2026-01-07; 2026-12-30 | 4 requirements (`attrs`, `referencing`, `rpds-py` and one more) |
| D | RDF and SHACL, with pySHACL, own mover | The world model is an RDF graph; SHACL shapes check it, `sh:closed` refuses an undeclared fact; the mover is own code. This is Mission 2's D3 for the core. | W3C Recommendations (RDF 1.1, 25 Feb 2014; SHACL, 20 Jul 2017; OWL 2, 11 Dec 2012); pySHACL Apache-2.0, 0.40.2, 2026-10-28; 2026-12-30 | 5 distinct requirements (`prettytable` is listed twice), among them `rdflib` and `owlrl` |
| E | LinkML as the declaration | One YAML schema, converted to JSON Schema, SHACL, Pydantic or OWL. | Apache-2.0; 1.12.2, 2026-12-18; 2026-12-30 | 28 declared requirements, among them `pydantic`, `rdflib`, `sqlalchemy`, `jsonschema` |

SysML v2 and FMI are not alternatives for this slot. The research entry says the SysML page does not mention states or constraints and that RS1 weighed it as a store with an API (the adapter side, C-B1); FMI exchanges dynamic simulation models between tools, which C-P1.7 and the glossary's local, simplified world model do not ask of the core. Pydantic's and jsonschema's requirement lists are from PyPI's declared requirements; none of the trees was installed or measured.

Each tool in B to E can be a **game's own component** whatever the core does (the research entry's placement). The question is which one the core takes.

## Criteria and weights

| Id | Criterion | Trace | Weight |
|---|---|---|---|
| 1 | Core free of a dependency and of a representation | C-P1.7; mission G7, R-12, R-18 | 0.25 |
| 2 | Assembly refusals name the kind or the part: one world model, one authority per kind, a stated status, no other part's name, unique event kinds, derived kinds | C-P1.1 to C-P1.5, C-P1.8 | 0.15 |
| 3 | The laws of motion: three updates as declared callables over the state of play, overwriting only what they touch | C-P1.9, C-P1.11, C-P1.12 | 0.20 |
| 4 | A wrong kind of value or a forbidden combination refused, naming what and where | the slot's tests 1 and 2 (`research/slots.md`); mission R-4 | 0.15 |
| 5 | Upkeep: effort to keep current, and the version of the world model comparable | C-P1.6; mission R-18 | 0.10 |
| 6 | A game may use any tool or none for its own values and facts | C-P1.7; mission G4, G7 | 0.15 |

Criterion 4 traces to the slot's tests and not to a C-P1 invariant: C-P1 has none on checking values (finding 1 below).

## Scores

Scale 1 (poor) to 5 (good). Totals are weighted means (maximum 5).

| | A Own code | B Pydantic | C JSON Schema | D RDF and SHACL | E LinkML |
|---|---|---|---|---|---|
| 1 | 5: `pyproject.toml` has `dependencies = []`, and C-P1.7 assumes no representation; the declaration is the code already in `spec/` | 3: four declared requirements, `pydantic-core` among them, a compiled part (PyPI page, 2026-12-30); the core's first dependency (mission G7, R-12), no representation forced (C-P1.7) | 3: four declared requirements, `rpds-py` among them, a compiled part (PyPI page); the core's first dependency (mission G7, R-12) | 1: five distinct declared requirements incl. `rdflib` and `owlrl` (PyPI page), a representation library in the core (mission G7) | 1: 28 declared requirements incl. `rdflib`, `sqlalchemy`, `pydantic` (PyPI page), representation libraries in the core (mission G7) |
| 2 | 4: each of C-P1.1 to C-P1.5 and C-P1.8 is a short function naming the kind or part, as `spec/logical/declarations.py::GameDeclaration.__post_init__` does for the updates (C-P1.4); the cross-checks are written either way | 4: `extra="forbid"` leaves no field for another part's name (C-P1.4, whose test form is that the form has none); uniqueness (C-P1.5) and authority (C-P1.2) checks are still own validators | 2: a schema checks a JSON document, and the declaration holds callables (C-P1.9) a document cannot (JSON Schema page) | 2: `sh:closed` refuses an undeclared field (SHACL page, C-P1.4), but the declaration with its callables (C-P1.9) is not a graph | 2: a schema language for data (research entry), so as C for the callables of C-P1.9 |
| 3 | 5: the callables of C-P1.9 are the form of `spec/logical/declarations.py::Updates`; no translation | 4: callables pass through as fields, checked only as callable and not for parameters or return type (https://docs.pydantic.dev/latest/api/standard_library_types/, read 2026-12-30), so C-P1.9's inputs are as unchecked as in A; the library adds nothing to motion, and the frozen dataclasses would be re-expressed as its classes | 3: JSON Schema is silent on change (specification page), so the mover is own code, but the callables of C-P1.9 stay as they are | 2: SHACL changes nothing (research entry, SHACL page), so the mover is own code, and its input is a graph the callables of C-P1.9 must be bridged to | 2: the research entry could not confirm anything on dynamics, so scored 2 for that doubt |
| 4 | 3: type tests and fault lists are own code, small per type, growing with the kinds a game uses; scored 3 on the assumption that the value check is the base's (finding 1), as the research entry's tests 1 and 2 ask | 5: types, constraints and located error lists are what the library does (research entry, Pydantic page) | 4: types and constraints native, errors with a path (JSON Schema page); no cross-fact rule beyond the standard's keywords | 4: a report with a severity and the node (SHACL page, research entry) | 4: types and constraints, through its conversions to JSON Schema and SHACL (research entry) |
| 5 | 4: no outside release to follow; the declaration code already stands in `spec/` under the base's own tests, and its changes come only from contract rulings (C-P1.6 for the version) | 3: current (2.14.4, 2026-11-19, PyPI); `pydantic-core` is pinned to one version (`pydantic-core==2.50.5`, PyPI requirements), so two packages move together | 4: a stable standard (2020-12 on the specification page); the package's last release is 2026-01-07, 12 months before the read | 3: standards fixed (W3C dates in Alternatives), pySHACL at 0.40.2 on 2026-10-28, a 0.x series | 2: current (1.12.2, 2026-12-18) with the widest tree to keep in step (28 requirements, PyPI) |
| 6 | 5: the core holds the contract and a game's own validator is its dependency (C-P1.7; research entry's placement) | 3: its classes become the declaration (C-P1.7 asks for none), so a game on another tool translates | 3: its schema becomes the declaration (C-P1.7 asks for none, mission G4), so a game on another tool translates | 1: the graph form is the world model (glossary: a game's is any representation; mission G4) | 2: its schema is the world model (mission G4) |
| **Total** | **4.45** | **3.65** | **3.10** | **2.00** | **2.05** |

## Robustness

Throwaway script, not kept (in scratch, `world-model/robust.py`). Method: the standard library's `random.Random(4)`, a fresh one for each set; weights, 20,000 draws of `r.expovariate(1.0)` for each criterion in table order, normalised to sum 1; cells, 20,000 draws, for each option in table order and each criterion in table order `r.choice((-1, 0, 1))` added to the score and clipped to 1 to 5, at the base weights; totals rounded to 9 decimals and a tie shares the draw; single-weight sweeps in steps of 0.001 with the other weights rescaled in proportion, a tie at a weight is not a lead.

- A leads B by 0.80 and C by 1.35, and D and E by 2.4 or more. **Single-weight sweeps:** no weight from 0 to 1 moves A from first except criterion 4 (facts and types), above 0.393 (base 0.15), where B leads. At weight 1.0, criterion 2 ties A with B and criterion 5 ties A with C.
- **Random weights** (20,000 draws, seed 4): A 89.1%, B 10.8%, C 0.0% (0.04%), D and E 0%. **Cells shifted by one point** (20,000 draws, seed 4): A 93.7%, B 6.1%, C 0.2%, D and E 0%. Lowering any one of A's cells by one point keeps A first.
- The cell most open to doubt is A's criterion 4 (3): how much of the value checking a game writes for itself. A is robust to it only so long as the weight of 4 stays under 0.393; if the games in phase 5 need many kinds of value checked, that is the flip.

## Recommendation

**Own code, standard library only, in the core.** The declaration, the assembly checks, the three updates and the version stay the code that `spec/logical/declarations.py::GameDeclaration` and `Action` show; the base takes no dependency for the world model. Place: **the core**.

Why a lighter tool would not do: none is lighter. Every tool read adds requirements to a core that has none, and none of them states the laws of motion (the research entry: SHACL changes nothing; the dynamic standard read exchanges simulation models). Pydantic, the nearest, gives located error lists for values but leaves the cross-checks, the updates and the version as own code, and puts a compiled library in the core for one criterion (4) that the contract does not state as an invariant. Own code is chosen, so no tool in the core needs a shown absence of a lighter route.

Subject to the ruling on Finding 1: if he rules the value check belongs to the base, it takes the form of a small contract in the core (values in, a list of faults out, each naming the kind and what was found: the research entry's "takes", and the inventory's "about 60 lines"); A's score on criterion 4 assumes it. Either way a game binds Pydantic, JSON Schema or pySHACL behind it as **its own component's dependency** (the research entry's placement), so that the tools remain open to a game without being the base's.

Physical choices: none assigned by the scope; none left by C-P1.

**The closest outside tool: Pydantic (B, 3.65 against A's 4.45).** It would replace own code in the core if any of these held: (a) the value check (criterion 4) is weighed above 0.393 against the base 0.15, as when the games of phase 5 declare many kinds of value; (b) hand-written value checks prove larger than a few lines per type (A's criterion 4 at 2 gives A 4.30, still ahead of B 3.65) and mission G7 is relaxed to allow the core a first compiled dependency, which rescores criterion 1 as well (for example A 3, B 5, giving A 3.80 and B 4.15); or (c) a fact showing the validator contract cannot be written small. Failing (a) the lead is 0.80; the flip is a weighing, not a fact now known.

**Finding 1 (C-P1, incomplete).** C-P1 declares "the kinds of fact and their shape" and offers "the checks of LB2" but has no invariant saying a value of the wrong kind, or a combination a constraint forbids, is refused and what the refusal names; its Refusals end at assembly. The slot's tests 1 and 2 and mission R-4 ask for it. The check may belong to C-K2's state check rather than to C-P1; the ruling is whose. Criterion 4 is traced to the slot's tests for that reason. Request to him, or the ACE records why it is no change.

**Finding 2 (the specification behind the contract, not a contract change).** `spec/logical/declarations.py::GameDeclaration` carries `updates` (C-P1.9) and events, but no declaration of kinds of fact with authority (C-P1.2), refused-confirm status (C-P1.3), derived kinds (C-P1.8), or the world model's own version (C-P1.6); `grep -rn "authority" spec/logical/declarations.py` finds none. Phase 4 builds the declaration form of the kinds first; where the laws of motion finally sit (Q1 of the design record) does not change this study.

## Losing options and what would reopen them

- **B Pydantic.** The nearest. Reopen if the value check (criterion 4) weighs above 0.393, if the games of phase 5 show many kinds of value written by hand, or if the base accepts one compiled library for it: then B sits in the core and the validator contract is its own seam. A game may already use it as a component.
- **C JSON Schema.** Reopen only if a game's world model is held in JSON by its system of record and the check is wanted there; a component's dependency, not the core's.
- **D RDF and SHACL.** Reopen if the mission lets the core import a representation library (reverses G7); Mission 2's D3 reopening condition carried. It is the right component for a game whose world model is a graph; the inventory's move of the first mission's graph parts to an example stands.
- **E LinkML.** Reopen if a game wants one schema converted to several forms; its tree and its silence on dynamics make it a component, never the core's.
- **Untested here:** how many lines own code costs to keep (criterion 5 rests on the code existing, not on a line count) and the size of a value-check contract, if ruled, against the inventory's 60 lines; phase 4's declaration code settles both.
