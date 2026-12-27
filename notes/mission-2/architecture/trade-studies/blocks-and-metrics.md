# Trade study: declaring the process blocks and the metric vector

WP13 unit U3, deliverable D-3 (`work-packages/WP13-scope-of-work.md`); form per `notes/architecture-practice.md`. Logical level only. "Mission R-n" and "mission Gn" are `MISSION-2.md`'s; "F-" ids are `functional.md`'s; "L5" is the catalogue Lesson in `catalogue/summary.md`; "WP13 R-n" is the scope's.

## Question

Two choices that every class and every later contract leans on, studied together because both are declarations the base checks at assembly.

- **A. The process blocks.** How a class declares a lifecycle (stages re-entered, no final state) with AICC loops inside its stages, and whether a lifecycle may nest inside a step of another (F-B9, F-B11; mission G2, R-3; L5).
- **B. The metric vector.** How a class declares its losses so that the vector is versioned and command can rescope it without a code change, and each computation names the version used (F-B30, F-C3; mission G4, R-7).

Both are hard to undo: every class, every example and every contract in WP14 is written in the form chosen, and a change of form rewrites them all. Whether the blocks sit in the core is U2's; this study decides their declared form only.

## Sources

- `notes/mission-2/research/concept-audit.md`, block rows CN-11 (stage machine, one flat machine), CN-13, CN-14, CN-15 (person decider, status scheme, status change: positions inside a block), CN-22, CN-42, CN-43 (guard, tiers, waiver), and the scope paragraph (line 23) that leaves the AICC block unaudited because the design adds it.
- `research/catalogue/summary.md`, "The outlines" and "Lessons for WP13" (L5), and `catalogue/ai-evaluation.md` (items 3 and 10: the one nested lifecycle).
- `research/RS3-oracle-interfaces.md`, findings 2, 3, 9, 10 (names beside the array, loss orientation, conditioning as a declared fixed map, gds-core's declared-versus-callable split) and "What byoo takes".
- `research/RS6-mission-twin.md`, finding 10 and the Feeds list (versions in force are recorded and readable by a consumer).
- Weighed against directions 55 to 57: the audit proposes blocks on the first mission's concepts, and the catalogue was outlined on the first mission's form. Neither binds; each is evidence of need only. Block placement (core or outside) is U2's.

## Alternatives

**A. Blocks**

| Id | Option | Concretely |
|---|---|---|
| A1 | Two blocks, no nesting | A lifecycle with AICC loops inside stages; a case's position is (stage, step, AICC status). A process that "contains" another is two classes; the outer one gates a step on the inner instance's observed state (L1; F-B26). |
| A2 | Two blocks, nesting allowed | As A1, and a lifecycle may sit in a step of another; a case's position is a path. |
| A3 | One general hierarchical state machine, reused as is | A statechart-style engine; lifecycle and AICC become idioms. No such tool was surveyed in D-1 (gap): scored on the properties the form needs, not on a named product. |
| A4 | The first mission's flat stage machine, as is | One flat machine with deciders and a status scheme (CN-11, CN-14, CN-15). No AICC loop, no stage-internal loop. |

**B. Vector**

| Id | Option | Concretely |
|---|---|---|
| B1 | Versioned data declaration, apart from the oracles | Loss names, orientation (non-negative, smaller is better), tolerance, improvement rule, oracle binding and a version, as data; oracles are callables. |
| B2 | Declaration in class code | The same content as program objects of the class; a rescope is an edit and a release. |
| B3 | A pipeline convention, reused as is | scikit-learn's named-scorer dictionary (RS3 findings 2 and 3), with a wrapper for the sign. |

## Criteria and weights

| Id | Criterion | Trace | A | B |
|---|---|---|---|---|
| 1 | Expresses the function: AICC inside stages, re-entry, no final state (A); rescope without code, version named per computation (B) | F-B9, F-B30; mission G2, R-3, G4, R-7 | 0.25 | 0.30 |
| 2 | Fit: the outlines expressed with no new word (A); oracles drop in unchanged (B) | F-C17, F-B29; L5; mission R-7 | 0.20 | 0.20 |
| 3 | Core size and simplicity (A); assembly can check names, length, tolerance, rule (B) | F-B40, F-B6; mission G8, R-12, direction 57; mission R-1 | 0.25 | 0.20 |
| 4 | Reads back as the SOP (A); the core stays small (B) | F-C13; mission R-10, G6; F-B40 | 0.15 | 0.15 |
| 5 | An inconsistent process is refused at assembly, naming the fault (A); a declaration renders readably (B) | F-B1; mission R-1; F-C13 | 0.15 | 0.15 |

## Scores

Scale 1 to 5, higher is better. Totals are weights times scores.

| A | A1 | A2 | A3 | A4 |
|---|---|---|---|---|
| 1 | 5: it is the mission's own form | 5: same | 3: expressible, but as idioms the author must learn | 1: flat; no loop inside a stage |
| 2 | 3: 18 of 19 outlines need no nesting; `ai-evaluation` is two classes joined by an observed-state guard (not yet checked: WP14) | 5: nests directly | 5: nests directly | 2: cannot express the AICC loops that outlines name |
| 3 | 5: position is three fields; assembly checks one level | 3: position is a path; assembly and rendering recurse | 2: a general model, a dependency and a mapping layer the mission does not need | 3: exists, but the audit sizes it at 247 lines and an AICC block is still to add |
| 4 | 5: stages and steps read as the written SOP | 4: one more concept to read | 2: states and regions, not stages and steps | 3: reads, but without the loops |
| 5 | 5: one level, one check | 3: cycles and re-entry across levels need checks | 3: generic checks; byoo's rules still added | 4: simple, but nothing about AICC |
| **Total** | **4.60** | **4.05** | **3.00** | **2.45** |

| B | B1 | B2 | B3 |
|---|---|---|---|
| 1 | 5: a new version of data; the version is a field | 1: a rescope is a code change, which G4 rules out | 2: no version or tolerance in a scorer dictionary |
| 2 | 5: the oracle is a callable and carries no declaration | 4: the callable drops in, but is tied to the class's code | 3: pipeline scorers work, with the sign negated |
| 3 | 5: every field is checkable data | 4: checkable, but only by importing the class | 2: no tolerance or loss-name check |
| 4 | 4: a declaration form and its check join the core | 5: nothing extra | 1: a pipeline library in the core (RS3 "Leaves") |
| 5 | 5: renders from data | 3: must be read from code | 2: not a declaration of losses |
| **Total** | **4.85** | **3.10** | **2.05** |

## Robustness

Computed by a throwaway script, not kept. Method: Python `random`; weights, 20,000 draws of independent exponential(1) values normalised to sum 1 (Dirichlet(1)), seed 1; cells, 20,000 draws in which every cell of every option shifts independently by -1, 0 or +1 with equal probability, clipped to 1 to 5, at the base weights, seed 2 (reseeded before each); totals rounded to 9 decimals and a tie goes to the first-listed option; single-weight sweeps in steps of 0.001 with the other weights rescaled in proportion. Shares are rounded.

- **A.** A1 leads A2 by 0.55. One weight flips it: the fit criterion (2) above 0.37 (base 0.20), that is, if nesting mattered to more than about one outline in three; the catalogue shows one of 19. No weight flips it to A3 or A4. Random weights (20,000 draws): A1 83%, A2 17%. Each cell varied by up to one point: A1 87%, A2 13%. No single score change of two points or less flips it.
- **B.** B1 leads by 1.75. Only the core-size weight above 0.69 flips it to B2; random weights B1 98%; cells varied by one point, B1 100%.
- **Open point from F section 5, row 2.** An improvement rule may name a single loss: six of the ten outlines with a vector have one loss (`technology-readiness-documentation`, `letters-of-support`, `service-delivery-portfolio`, `civic-claims`, `policy-and-eligibility`, `games-and-education`; `catalogue/summary.md`, "The outlines", metric-vector column; the other four have two), and elementwise and directional rules coincide for one. F-B6 refuses only a rule naming a loss the vector lacks.

## Recommendation

For the ACE's call (logged in `WP13-decisions.md`, held to M5).

- **A1**: two blocks, with AICC loops inside lifecycle stages and no nesting of lifecycles. Nested procedures are two classes; the outer gates a step on the inner instance's observed state. Logical interface: the **process ontology's declaration** (stages, steps, AICC status, guards), which the process part states in its own terms and the base checks at assembly.
- **B1**: the metric vector is a versioned data declaration (names, orientation, tolerance, improvement rule, oracle binding, version), apart from the oracles. A conditioning map, where an oracle needs one, is a fixed declared transform with no fitted constants (RS3 finding 9); whether it sits in this declaration or in the domain–metric coupling (F-C9) is U5's. Logical interface: the **metric vector's declaration** and the **oracle interface** (the oracles study).
- A one-loss vector and an empty vector are valid (F-B6; mission R-1). Nothing here asks the mission to change.

## Losing options and what would reopen them

- **A2 (nesting).** Reopen if the WP14 fit check finds a second outline that two classes joined by an observed-state guard cannot express, or finds the join awkward for operators (one case seen as two). The cost then is the path position and recursive checks.
- **A3 (a general machine).** Reopen if a statechart tool is surveyed and found small, stable and able to carry AICC loops with no mapping layer. D-1 holds no such survey: a gap, and a phase-3 component study if A1's own checks grow.
- **A4 (flat machine).** Not reopened: it has no AICC loop, and direction 56 makes its being first no reason to keep it.
- **B2 (code).** Reopen only if command never rescopes without a release, which contradicts mission G4.
- **B3 (pipeline convention).** Reopen if the core ever needs a pipeline library for another reason (mission R-12).
