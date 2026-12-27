# Trade study: what gds-core informs in the blocks and the state model

WP13 unit U3, deliverable D-3; form per `notes/architecture-practice.md`. Logical level only. "Mission R-n" and "mission Gn" are `MISSION-2.md`'s; "F-" ids are `functional.md`'s. `gds-core` is DSG's own released library (reference clone read by file reads at `1285009`, 9 Jul 2026). The mission fixes one thing before any scoring: it is **surveyed, never a dependency** (`MISSION-2.md`, Agent's defaults). This study asks what, short of a dependency, byoo should take.

## Question

Should byoo adopt gds-core's concepts as its block and state model, borrow only its vocabulary, or ignore it, given that:

- byoo builds procedures from two blocks, a lifecycle and an AICC loop (F-B9; mission G2, R-3), and holds a state it does not own (F-B5, F-B23; mission G3);
- the core is as small as it can be made and takes on no dependency the MCP SDK does not justify (F-B40; mission G8, R-12; direction 57)?

It is hard to undo because names and shapes set in the architecture reach every contract, example and guide; a second vocabulary is costly to remove later (mission R-13).

## Sources

- gds-core (clone, file reads): `README.md`; `docs/framework/index.md` (the GDS-to-framework table; status "Alpha"); `docs/framework/guide/blocks.md` (four roles, the sealed composition algebra, "Mechanism: the only blocks that write to state"); `docs/framework/guide/glossary.md` (admissible input space: a structural skeleton, behaviour needs runtime); `docs/concepts/specification-vs-execution.md` (verifies structure; runs nothing); `docs/framework/design/disturbance-formalization.md` (disturbances bypass the policy and enter the update); `docs/guides/real-world-patterns.md`, "Pattern 2: State Machine" (a lifecycle as a status field with a guarded update); `docs/software/guide/diagram-types.md` (its state-machine DSL; a Region is an orthogonal partition, not a nested machine); `packages/gds-framework/pyproject.toml` (Apache-2.0, `pydantic>=2.10` its only dependency) and `packages/gds-framework/gds/constraints.py` (`StateMetric`). Size counted by file reads: 4,189 `.py` lines under `packages/gds-framework/gds`.
- `notes/mission-2/research/RS3-oracle-interfaces.md`, finding 10 (`StateMetric` splits declaration from callable; no batch, names, tolerance or version) and "Where sources disagree" (nothing else of its kind found).
- `RS6-mission-twin.md`, finding 3 (a picture derived from records, sources keeping authority): the only place RS6 bears; RS6 names no gds-core content.
- `MISSION-2-prior-art.md`, the gds-core entry (what it takes and leaves). Weighed against directions 55 to 57: its "possible later export of a class to a spec" is not core work and is kept outside the core; its "leaves" (the algebra, the compiler, the dependency) agree with direction 57.
- Gap: a search of the clone's docs for "authority" found no authority-per-kind-of-fact concept (hits concern which view is authoritative); code was not searched.

## Alternatives

| Id | Option | Concretely |
|---|---|---|
| G1 | Adopt its concepts as is (reuse as is, as concepts) | State as entities with typed variables, the four block roles, the composition algebra and its structural checks become byoo's block and state model, reimplemented in byoo. |
| G2 | Borrow vocabulary only | Align names where the meaning is the same (state space, exogenous observation, admissible input, update, disturbance, a declared read and write dependency for each action and metric); keep byoo's two blocks and its own structure; document the mapping in the terms record. A later export of a class to a spec is a separate package, outside the core. |
| G3 | Ignore it | Use byoo's own terms only. |

A dependency on the package is outside the table: the mission excludes it.

## Criteria and weights

| Id | Criterion | Trace | Weight |
|---|---|---|---|
| 1 | Gives the lifecycle and AICC blocks what they need: re-entry, loops in stages, many cases | F-B9 to F-B11; mission G2, R-3 | 0.20 |
| 2 | Gives the state model what it needs: kinds of fact, one authority, outside change noticed | F-B5, F-B23, F-C1; mission G3, R-6 | 0.20 |
| 3 | Core size and dependencies | F-B40; mission G8, R-12; direction 57 | 0.25 |
| 4 | Reads back as the SOP to an operator or class author | F-C13, F-C14; mission R-10, G6 | 0.15 |
| 5 | Alignment with the theory the primer uses (traced to the primer and prior-art index only, hence low weight) | `MISSION-2-primer.md` sections 2 and 3; `MISSION-2-prior-art.md` | 0.10 |
| 6 | Reversibility | mission R-13 | 0.10 |

## Scores

| | G1 | G2 | G3 |
|---|---|---|---|
| 1 | 2: a lifecycle is a status field with a guarded update; no case, re-entry, role or AICC; the algebra wires typed ports, a different structure | 3: names help (Mechanism-style "only a declared write changes state", F-B17); the structure is byoo's own | 3: no help, none needed |
| 2 | 3: typed state variables; exogenous inputs; disturbances bypassing policy match outside change; no authority or observation source | 4: the same ideas as names and pointers, plus declared read and write dependencies | 3: byoo states them itself |
| 3 | 1: a composition algebra, compiler and checks byoo does not need (4,189 lines at gds-core's size) and a pydantic-style model layer; a young Alpha design | 5: words only | 5: nothing |
| 4 | 2: an author must learn a systems-theory vocabulary for an SOP | 4: used only where it reads naturally; the risk is two vocabularies | 4: one vocabulary, the mission's |
| 5 | 5: identical | 4: aligned names | 2: the primer already speaks in its terms |
| 6 | 1: reaches every contract | 5: a mapping table can change | 5: nothing to undo |
| **Total** | **2.15** | **4.15** | **3.75** |

## Robustness

Throwaway script, not kept. Method: Python `random`; weights, 20,000 draws of independent exponential(1) values normalised to sum 1 (Dirichlet(1)), seed 1; cells, 20,000 draws in which every cell of every option shifts independently by -1, 0 or +1 with equal probability, clipped to 1 to 5, at the base weights, seed 2 (reseeded before each); totals rounded to 9 decimals and a tie goes to the first-listed option; single-weight sweeps in steps of 0.001 with the other weights rescaled in proportion. Shares are rounded.

- G2 leads G3 by 0.40, the narrowest lead among U3's four studies (blocks and metrics, domain interface, oracles, and this one); two of U4's studies lead by less (the logging form by 0.10 and the MCP line by 0.15). Random weights (20,000 draws): G2 100%. Cells varied by one point: G2 84%, G3 16% (3% of draws tie and go to G2 as first-listed; with ties counted apart, G2 81%, G3 16%). No single weight moves G2 from first except an alignment weight above 0.70 (to G1).
- G2 and G3 differ on only three cells (state model, alignment, SOP wording). If criterion 5 is dropped as not traced to a mission G or R (weights rescaled), G2 still leads, 4.17 to 3.94: the answer holds, but only just.
- A fair reading: the value of G2 over G3 is small, and the cost low. The decisive result is G1 last.

## Recommendation

For the ACE's call (logged in `WP13-decisions.md`, held to M5).

- **G2: borrow vocabulary, and nothing structural.** Where byoo's meaning is the same, use gds-core's word and record the mapping in `terms.md` (U6): state space (byoo's domain ontology's kinds of fact), exogenous observation (an observation or an outside change), admissible input (the process's admissibility), update (a declared write), a declared read and write dependency (the process–domain coupling's reads and writable kinds), and the structural-versus-callable split of a metric (the vector's declaration and its oracles). byoo keeps its two blocks and its own checks, and adds no dependency.
- Logical interface: none. This is a naming alignment held in the terms record; no part or contract depends on it. gds-core is read-only prior art.
- A later export of a class to a spec (prior-art index) stays future scope in its own package. No change to the mission is asked.

## Losing options and what would reopen them

- **G1 (adopt as is).** Reopen if the mission allows the dependency and the core grows a need to verify composition structurally, which no mission G or R states.
- **G3 (ignore).** Close in score. Reopen as the winner if the terms record finds the borrowed words mislead operators more than they align with the theory (criterion 4); the cost of moving from G2 to G3 is deleting the mapping.
- **Not scored: a dependency.** Excluded by the mission; a change would go to the ACE as a problem-level item.
