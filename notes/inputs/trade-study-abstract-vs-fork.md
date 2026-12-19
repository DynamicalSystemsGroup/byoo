# Trade study v2: abstract vs fork for the corpus catalogue

**Status:** Draft for chief engineer review. Supersedes v1 (same date).
**Date:** 2026-12-19
**What changed since v1:** The logical commonality review (`notes/inputs/commonality-review-process-logic.md`) found that the instances share a logical core (K1–K7) even though their code differs. That changes two things: (1) the risk of abstracting first falls for B; (2) it opens a fourth option, **D**, which abstracts the *logic* without abstracting the *code*.

---

## 1. Options

| ID | Option | Concretely |
|---|---|---|
| **A** | Fork | Fork SCAT, swap `scat.ttl` for a corpus TBox, patch the leftover strings. |
| **B** | Abstract (code) | Pull out a shared code core (lifecycle engine, statuses, conformance, waivers) for SCAT, ant-rdf, eBike and HI, then build the corpus on it. |
| **C** | Fork with seams | A, plus all domain literals in config, plus a commonality/variability log. |
| **D** | **Spec-first fork** *(new)* | C, plus: write K1–K7 as a small **process TBox** (OWL classes for Lifecycle, Stage, Transition, Predicate, Role, Status, Waiver; SHACL for the rules). Express SCAT's lifecycle data (already YAML with a consistency test) against it, and make the corpus instance pass the same shapes. The code stays forked; the *logic* is shared and can be checked. |

D splits "abstract" into two layers, which v1 treated as one. **Abstracting the logic** is a specification that every instance conforms to. **Abstracting the implementation** is shared code. The review showed the first is ready and the second isn't.

## 2. What the new evidence does to the scores

| Evidence | Effect |
|---|---|
| K1–K7 hold across five instances at the level of logic (commonality review §1) | B's risk of the wrong abstraction drops (C3: 2 → 3). Code-level divergence remains: SHACL vs a Python rule catalogue, Markdown vs RDF as the canonical store. |
| SCAT's lifecycle is already data (`contracts/lifecycle.md`: stages, 15 transitions with predicate kinds and deciders, plus a consistency test) | D is cheap: SCAT already has the instance, and the TBox gives it a type. |
| Gaps found: SCAT has no waivers; only doc assurance couples a validation to its guidance | D brings these to the surface as conformance failures rather than leaving them to memory. |

## 3. Criteria and weights (unchanged from v1)

C1 time to start tagging 0.20 · C2 12-month effort 0.15 · C3 wrong-abstraction risk (5 = low) 0.15 · C4 maintenance/drift 0.15 · C5 consistent assurance semantics 0.15 · C6 reversibility 0.10 · C7 evidence for the process/domain hypothesis 0.10.

## 4. Scores and reasons

| | A Fork | B Abstract (code) | C Fork+seams | D Spec-first fork |
|---|---|---|---|---|
| **C1** | 5: TBox swap | 1: reconcile divergent engines first | 4: A plus moving literals | **3**: C plus writing the process TBox and mapping SCAT's lifecycle (see §6: 4 if done in parallel with capture) |
| **C2** | 3: repeated for each fork | 3: big upfront, pays off only with two or more new instances | 4: seams make later extraction cheap | **4**: like C; the spec is reused by every instance |
| **C3** | 5: none attempted | **3**: logic is sound now, the code-level core still isn't (was 2) | 4: driven by the log | **4**: abstracts only what five instances already agree on; a spec is cheap to revise |
| **C4** | 2: divergent copy | 5: one core | 3: explicit boundaries | **4**: code still forks, but drift shows up as shape violations |
| **C5** | 3: SCAT's semantics only | 5: one engine | 3: same as A until extraction | **4**: one meaning for attestation, severity and waivers, checked; engines may differ |
| **C6** | 4 | 2: changes ripple | 5: nothing committed | **4**: the spec is a commitment, but a light and revisable one |
| **C7** | 2 | 4 | 4: the C/V log | **5**: tests the claim directly: each instance = K1–K7 + domain module + choices at the variation points |

## 5. Result

| Option | v1 | **v2** |
|---|---|---|
| A Fork | 3.55 | 3.55 |
| B Abstract (code) | 3.05 | 3.20 |
| C Fork + seams | 3.80 | 3.80 |
| **D Spec-first fork** | — | **3.90** |

## 6. Robustness

**One weight at a time.** D wins at the base weights.

- C1 (time to tagging) above 0.27 → C wins; above 0.36 → A wins.
- C4 or C5 below 0.06 → C wins; above 0.50 → B wins.
- C6 (reversibility) above 0.18 → C wins.
- C2, C3 (up to 0.37), C7: D holds.

**Random weights** (Dirichlet(1), 50k draws): D 61%, C 24%, A 10%, B 5%.

**Random scoring error**, each cell ±1 (50k draws): D 54%, C 39%, A 7%, B 1%. With both weights and scores perturbed: D 50%, C 33%, A 9%, B 8%.

**D's most uncertain cell is C1**, i.e. whether writing the spec delays tagging:

| D's C1 | D total | Winner |
|---|---|---|
| 2 (the spec blocks tagging) | 3.70 | C |
| 3 (base) | 3.90 | D |
| 4 (the spec is written during capture) | 4.10 | D |

**How to read this.** A and B are dominated in most of the weight and score space. **D and C are close, and the choice between them comes down to one scheduling question:** can the process TBox be written while the artifact inventory (the capture stage) is under way, so that it doesn't hold up tagging?

## 7. Recommendation

**D, scheduled so the spec does not gate the fork.**

1. **Plan stage:** fork SCAT and write the corpus TBox (Artifact; Method, Subject, Object; `examines`, `is a case of`).
2. **Capture stage**, in parallel:
   - (a) inventory the artifacts with basic metadata;
   - (b) write the process TBox for K1–K7 and express SCAT's lifecycle YAML against it.
3. **Before coding starts:** the corpus lifecycle passes the process shapes. Decide on the two gaps the review found: waivers, and coupling each `done` to the coding-guide version.
4. **Fallback:** if (2b) is still unfinished when the inventory is done, start coding under C and finish the spec alongside. D falls back to C without rework, because C is a strict subset of D.
5. **Start B (shared code)** only if the conformance-engine divergence (Python vs SHACL) turns out to be the last substantive variation point in the C/V log.

## 8. Checks on this study

| Constraint | Checked by | Result |
|---|---|---|
| Weights positive, summing to 1 | assertion | pass |
| Scores integers 1–5, seven per option | assertion | pass |
| Every score has a reason | §4, 28 of 28 cells | pass |
| Totals computed, not hand-added | `notes/inputs/trade_study_scoring.py` | pass |
| v1 numbers reproduced for A–C | script prints both | pass (A and C unchanged; B changes only through C3) |

## Sources

As v1, plus `notes/inputs/commonality-review-process-logic.md` and `scat-tools/contracts/lifecycle.md` (§2, the lifecycle instance and its 15 transitions).
