# WP14c: Scope of work: the functional architecture candidate (a sub-mission of Mission 2)

| | |
|---|---|
| **Status** | DRAFT. Approved only by the recorded act below. Nothing in this package is executed before then. |
| **Supervisor (accountable)** | mzargham |
| **Repository** | `DynamicalSystemsGroup/byoo`; this document at `work-packages/WP14c-scope-of-work.md`, on `dev` |
| **Approval record** | The chief engineer's verbal approval, quoted with its time in `work-packages/WP14c-decisions.md` |
| **Acceptance record** | The chief engineer's verbal acceptance, quoted with its time in the same file, on the case (D-8) and the review (D-9). The acceptance is his, not the ACE's: the logical architecture starts only after it |
| **Governing documents** | `MISSION-2.md` governs, with the chief engineer's rulings in `MISSION-2-decisions.md`. His directions of 26 Dec at 09:05, 09:40, 09:43, 09:50, 09:53, 09:54, 10:01, 10:05, 10:13, 10:17 and 10:18 set the frame. WP14b's records are the starting draft. WP13's records are input and history, not a base this package must keep |
| **Precondition** | WP14b accepted (`WP14b-decisions.md`) |

**Numbering.** G, D, R and OD ids are local to this document. "Mission R-n" ids are `MISSION-2.md`'s; "F-", "LB", "CA-" and "C-" ids are the architecture records'; "Δ-n" and "G-n" are `math-spec.md`'s.

## Purpose

The architecture is to be rebuilt level by level, from conceptual through functional and logical to physical. The previous iteration went from functional requirements straight to logical blocks and contracts, and the chief engineer judged that this is where it became muddled (26 Dec 10:13). This package is the functional level, treated as a sub-mission (10:17). It locks in a functional architecture candidate and makes the case to the chief engineer that his functional architecture has been fully internalised, documented and encoded. The candidate is built of explicit blocks of logic and wiring rules, and keeps abstract functions and data types separate from concrete ones (10:13). Whether it is done is judged partly by whether it is suitable for defining the logical architecture (10:13).

## Goals

- **G1. The conceptual architecture, recorded.** What byoo is, in the layman's terms and the control engineer's (10:01). The world, the model and the observer, and the difference between what the world admits and what the protocol permits (10:05). The three architecture levels and how they relate (`notes/architecture-practice.md`; 10:01).
- **G2. A mathematically consistent functional architecture** (10:17). This covers:
  - the state space, the laws of motion and the domain's dynamics (09:05; 10:05);
  - the observer and the belief it conditions on (10:05);
  - world-admissible and protocol-admissible actions (10:05);
  - the losses (09:05), which may read case positions as well as domain facts (OD3), and their estimates; two operations held apart (OD4, sharpened at 10:27): the estimate, the loss a proposed action would produce and so its $\Delta$, a pure computation inside the check that writes nothing; and the measurement of the current state's losses, an action of its own, on demand, that writes them to the shared state, with process rules on when it must be called;
  - identity, attribution and role-based permission (09:43; 09:50), with grants that may name a stage (OD1) and a role policy that may be empty, meaning one role held by every verified actor (OD2);
  - logging as the system's record of its own behaviour (09:53; 09:54), whose policy may record an action's expected consequences, its estimate, as the justification for taking it (10:28);
  - one step and a trajectory, as a discrete event system (10:01).

  Every function and data type is stated as abstract (the base's), concrete (a class's) or bound (an instance's) (10:13).
- **G3. Blocks and wiring rules.** One step as explicit blocks of logic with typed ports, and the rules that say which wires may exist and what type each carries (10:13; 09:43, "blocks are slots for computation ... wires represent slots for data flows").
- **G4. Canonical form as a cooperative potential game** (10:17). The architecture reads as a canonical-form cooperative potential game with role-typed heterogeneous agents (10:01), so that an instance admits stability analysis and convergence analysis. The architecture states the conditions on the policies and the plant dynamics under which each analysis applies, and claims no guarantee without them (10:17). A game can be analysed both by the expected reduction in its losses and by the measured losses (09:43).
- **G5. Traceability** (10:17). The architecture traces to the conceptual architecture, in requirements tables.
- **G6. Diagrams** (10:17). These include:
  - block diagrams of the blocks and wires;
  - the class as a multi-agent influence diagram, and its computation DAG (09:05);
  - the abstract–concrete split.
- **G7. The encoding and the conformance battery** (10:17; 10:18). The functional architecture is encoded in byoo's own typed blocks, wires and types, and checked by GDS (10:18, "Own, checked by GDS"). SysML v2, through OpenMBEE's tools, is available beside `gds-core` to express and test it; both are tooling, not dependencies of the package (10:33). A battery of conformance tests passes. One test is the derivation trial: a fresh agent derives a logical block list and wire table from the functional architecture alone (10:13, suitability for the logical architecture).
- **G8. The case.** A reading guide that maps each of the chief engineer's directions to where it is stated, drawn, tabled, encoded and tested, so that he can judge whether his architecture was internalised (10:17).

## Non-goals

- The logical architecture (modules, contracts, interfaces between modules) and the physical architecture (the package's abstract base classes and their implementations). Both wait for his acceptance of this package (10:17).
- A runtime dependency on `gds-core` or on any SysML v2 tool. They are tools for expressing and testing the functional architecture only (10:18; 10:33).
- Guarantees of stability or convergence for any instance (10:17).
- Revising WP13's records or the contracts. Where the candidate departs from them, the departure is listed with the records it would change, for the logical level to apply.
- Changing `MISSION-2.md` beyond what his rulings in this package's decision loop direct. Each such change is recorded as a mission amendment for his approval, not made silently.
- Opening `dsg-ant-private` or any private source. Reference clones are read by file reads only.

## Deliverables

| ID | Deliverable | Serves |
|---|---|---|
| D-1 | `notes/mission-2/functional/conceptual.md`: the conceptual architecture *(default path)* | G1 |
| D-2 | `notes/mission-2/functional/spec.md`: the functional architecture as mathematics, including the game reading and its analysis conditions. It supersedes `math-spec.md`, which stays as WP14b's record *(default)* | G2, G3, G4 |
| D-3 | `notes/mission-2/functional/requirements.md`, with a machine-readable twin (`requirements.yaml`): the functional requirements, each traced to the conceptual architecture and to the blocks and wires that meet it *(default form)* | G5 |
| D-4 | Diagrams under `notes/mission-2/functional/figures/`, generated from the encoding (D-5) *(default)*: block diagrams of one step and of the abstract, concrete and bound levels; the influence diagram; the computation DAG | G6 |
| D-5 | The encoding: `src/byoo/functional/` *(default path)*, with byoo's own typed blocks, ports, wires, data types and levels, and its expression in SysML v2 where the spike (first unit) finds it carries a part better (10:33), and worked examples (D-6's classes) expressed in it | G3, G7 |
| D-6 | The conformance battery: `tests/functional/` *(default path)*, run by `scripts/check.sh` and CI, including the GDS check and the derivation trial's record | G7 |
| D-7 | The glossary with notation: `notes/mission-2/functional/glossary.md`, generated from `glossary.yaml` beside it *(default form)*. It is the locally authoritative source of truth that binds each term to its symbol and its interpretation, with "also known as x in y" entries for the records, `gds-core`, control theory, games and influence diagrams. It starts from WP14b's glossary and is iterated as the work goes (10:31) | G2, G5 |
| D-8 | `notes/mission-2/functional/README.md`: the case. Each of his directions, quoted by time from the decision records, with where it lives in D-1 to D-7 | G8 |
| D-9 | `work-packages/WP14c-review.md`: the fresh review and the ACE's recommendation | all |

## Requirements

| ID | Requirement | Checked by |
|---|---|---|
| R-1 | Mathematical consistency. Every symbol is defined once, with its set or type, before it is used. Each map's domain and codomain agree with its uses. No statement contradicts another | A fresh reviewer, against D-2's symbol table; a test that the symbols in D-5 match D-2's table *(default)* |
| R-2 | Every block has typed input and output ports. On every wire, the source port's type equals the target port's type | A conformance test over D-5 |
| R-3 | Every block, port and data type is marked abstract, concrete or bound. Each worked example fills every concrete slot and binds every bound slot, and fills nothing abstract | A conformance test over D-5 and the worked examples |
| R-4 | One step is acyclic, and the unrolled trajectory is acyclic, with the only cross-step wires those D-2 names | A conformance test over D-5 |
| R-5 | Checked by external tools: D-5's encoding translates into a `gds-core` GDSSpec that passes `gds-core`'s verification (10:18); and, where the spike puts a part in SysML v2, its model parses, resolves and validates, and its constraints verify, under `sysml-toolkit` (10:33) | Conformance tests, with `gds-framework` and the SysML v2 tooling as test-time tools only |
| R-6 | Traceability. Every functional requirement traces to at least one conceptual statement and to at least one block or wire. Every conceptual statement traces to at least one functional requirement. Every block and wire traces to at least one requirement | A conformance test over D-3's YAML and D-5 |
| R-7 | The game reading. D-2 maps the architecture to players, admissible actions, dynamics and a shared potential. It states the conditions on policies and plant dynamics under which stability and convergence analyses apply, and claims no guarantee without them. The expected reduction and the measured losses are both defined for an instance | A fresh reviewer; an executable synthetic instance, with stated policies and dynamics, on which both analyses are carried out *(default)* |
| R-8 | The worked examples (the synthetic letter-of-support class and two catalogue classes *(default)*) are expressed in D-5 and pass R-2 to R-6 | The conformance battery |
| R-9 | Suitability for the logical architecture. Given only D-1 to D-7, a fresh agent derives a logical block list and wire table for two worked examples without inventing a block, a wire, a type, or which level supplies each piece | A trial in a fresh agent, recorded in D-6; each invention becomes a fix to the functional architecture |
| R-10 | The diagrams match the encoding | D-4 is generated from D-5 by a script under test |
| R-11 | Every direction of his listed in the governing documents row, and every ruling made in this package's decision loop, appears in D-8 with where it lives | A fresh reviewer, against `MISSION-2-decisions.md` |
| R-12 | The gate: `scripts/check.sh` (with `--full` before acceptance), `ruff format --check .`, and Linux CI green on `dev` | The gate |
| R-13 | The glossary binds. Every symbol used in D-2, D-5 and D-4 is in D-7 with one term and one interpretation. No term has two symbols, and no symbol two terms. Every "also known as" names its source (10:31) | A conformance test over `glossary.yaml`, D-2's symbols and D-5's names |

## Definition of good

- He reads the case and finds each of his statements in the maths, a diagram, a table, the encoding and a test. He then moves to the logical architecture without a question about what the functional architecture is.

## Definition of good enough

- D-1 to D-9 exist.
- R-1 to R-13 hold on a fresh reviewer's report and on the conformance battery.
- No finding is left without a disposition.
- The ACE recommends acceptance in D-9.

## Definition of done

Good enough is met, **no open item remains unresolved**, and the chief engineer has accepted the work by the acceptance record above.

## Agent's defaults

- *(default)* Package id WP14c, phase 2, inside M5. M5 becomes his gate on this candidate. WP15 to WP17 are re-planned after his acceptance (logical level first), not before.
- *(default)* Paths as in the Deliverables table. The encoding lives at `src/byoo/functional/` so that the GDS check and the derivation trial run on the same code the logical level will build on. It defines types and structure only, with no runtime behaviour.
- *(default)* The diagrams are generated from the encoding, so they cannot drift from it.
- *(default)* Worked examples: the synthetic letter-of-support class from WP14b, plus two catalogue classes chosen for contrast (one with deviations, one with several roles), all synthetic.
- *(default)* R-7's synthetic instance is small, with stated policies (for example, descent on the declared weighting) and stated dynamics. It illustrates that the analyses apply, and proves nothing about other instances.
- *(default, his, 10:35)* The executable specification runs in a controlled uv environment: its tools (`gds-framework`, the SysML v2 bindings, `tradespace`) are pinned in `uv.lock` in a dependency group of their own (`spec`), installed by `uv sync --group spec`, used only under `tests/functional/` and the generators, and never installed with bare `pip`. Fresh clones of `Open-MBEE/sysml-toolkit` (15baacf) and `Open-MBEE/OpenSysML` (94e7718e7d) are read at recorded commits, made apart from the read-only reference clones. OpenSysML's Python client comes from PyPI (`opensysml`, pinned). `sysml-toolkit`'s Python bindings are built from its git repository at a pinned commit (Rust and maturin), never from PyPI's `sysmlv2`, which is an unrelated placeholder.
- *(default, his, 10:34)* When in doubt, an alternatives analysis or trade study settles the choice. Each one names its alternatives and its evaluation criteria, and traces every criterion to `MISSION-2.md` or to his recorded directions. It is recorded under `notes/mission-2/functional/trades/` and cited where the choice is applied. His `tradespace` package may be used where it helps, as tooling only.
- *(default)* The first unit is a spike (a day's work at most) that expresses one block and one wire both ways and picks, as the first such trade study, which toolset carries which part: SysML v2 for blocks, ports, types, wiring and constraints (definition and usage giving the abstract–concrete split), `gds-core` for the canonical dynamical-system form, or one of them for both. `sysml-toolkit` is built from its public repository outside the read-only clone (in the scratchpad or CI), never by running commands inside the clone. If CI cannot build it in reasonable time, its checks run in a separate CI job.
- *(default)* Work runs in small units of about 600 lines or fewer, test first for the encoding, each reviewed fresh before merge, with three failed rounds triggering a re-cut. A full fresh review of the whole runs before D-9.
- *(default)* Δ-9, Δ-10, Δ-15 and Δ-17 are terms only. They are settled in D-7's crosswalk without a ruling.
- *(default)* The ACE reports to him only at the gate, or when the problem itself must change.

## Open decisions (for the supervisor)

- ~~OD1 (Δ-1).~~ Decided: a grant may name a stage (`WP14c-decisions.md`).
- ~~OD2 (Δ-2).~~ Decided: optional; an empty role policy means one role, none, and any verified actor may take any afforded action (`WP14c-decisions.md`).
- ~~OD3 (Δ-3).~~ Decided: a loss may also read case positions (`WP14c-decisions.md`).
- ~~OD4 (Δ-12).~~ Decided: measuring the current state's losses is an on-demand action that writes them to the shared state, and the process ontology may require when it is called; the estimate of a proposed action's losses stays a pure computation inside the check (`WP14c-decisions.md`).
- **OD5.** The Agent's defaults list above, approved or changed as one item.
