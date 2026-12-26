# WP14b review: the mathematical specification of the functional architecture

| | |
|---|---|
| **Scope** | `WP14b-scope-of-work.md`, approved by the ACE on 26 Dec 2026 at 09:07 and amended at 09:40 (D-4, G6), with the chief engineer's directions of 09:43, 09:50, 09:53, 09:54, 10:01 and 10:05 taken inside G6 (`WP14b-decisions.md`) |
| **Reviews** | Three full fresh reviews (53, 29, and 26 findings with 7 notes), each fixed in place; then, by the call of 09:54, no fourth full round: a fresh check of every third-review item and of the wire table against figure 9 |
| **Reviewed state** | `math-spec.md`, `glossary.md`, `figures/f8-maid.svg`, `figures/f9-step-dag.svg` on `dev` |

## Deliverables

| Id | Met | Evidence |
|---|---|---|
| D-1 | Yes | `notes/mission-2/architecture/math-spec.md`: G1 in sections 1 and 2 (with 2.1's world, model and observer, and 2.6's two admissibilities); G2 in section 3; G3 in section 4; G4 in section 5; G5 in sections 6 and 7 (Δ-1 to Δ-18, G-1 to G-13); G6 in the opening framing and section 5.5 |
| D-2 | Yes | `figures/f8-maid.svg` (the class as an influence diagram over step n with its arcs into step n+1) and `figures/f9-step-dag.svg` (ranks 0 to 9 with GDS roles, wires W1 to W20) |
| D-3 | Yes | This file |
| D-4 | Yes | `notes/mission-2/architecture/glossary.md`: eight tables, each row crosswalked to the records, `gds-core` and the influence diagram |

## Requirements

| Id | Met | Evidence |
|---|---|---|
| R-1 | Yes | The final check listed the symbols missing from section 1 and the letters with two meanings ($n'$; $\mathcal D_w$ against $\mathcal D$; $C$ against $y = C(x, d)$; $U_W$ against $W$). Each was fixed: section 1 gains $W$, $u_n^\alpha$, $\mathrm{Sc}_u$, $\xi^+$, $\sigma_c^+$, $v, v'$, $U_x$ and $A_{\mathrm{deps}}$; the listing's step is $n^-$; declared writes are $\mathrm{DW}$; world-admissible actions are $U^\circ$ and the domain's dynamics $\Upsilon_D$; gds-core's output map is named without its letter |
| R-2 | Yes | Section 6's correspondence table, and the glossary's crosswalk; gds-core cited by file at `1285009` |
| R-3 | Yes | Section 7.1: each difference states which side the spec follows; Δ-4 answered and Δ-16 ruled by him; Δ-18 directed by him, with the records it would change |
| R-4 | Yes | Section 8 derives the influence diagram and the DAG for a synthetic letter-of-support class from its declarations alone; the checks confirmed accept_draft and return_draft, the event, the store and the write reach |
| R-5 | Yes, on CI | `ruff format --check .`: 1025 files formatted. `tests/architecture` and `tests/close`: 38 passed. Linux CI: every change since dev's last green run (53ac58d4) is records only; acceptance is recorded once the run in progress is green |

## Definition of good enough

| Item | Met | Evidence |
|---|---|---|
| D-1 to D-4 exist | Yes | Above |
| R-1 to R-5 hold on the reviewer's report | Yes | The final check's report, with its open items fixed as listed under R-1 and below |
| No finding without a disposition | Yes | All three reviews' findings fixed in place; the final check's five open items fixed: the symbol clashes and missing symbols (R-1); the assembly claim's gap list now names G-3, G-4, G-9 and G-12 too; the partitions' self-loop is wire W20, drawn and in the table, and the partitions have a rank-table row; and on a correct belief the protocol stays within the world-admissible set only if the declared writes are among the changes the world admits, which nothing checks until Δ-18 is closed. The framing now says the domain ontology gives the domain part of the state space (Δ-5) |
| The ACE's recorded acceptance | — | `WP14b-decisions.md` |

## Non-goals

None touched: no code, no tests, no dependency on `gds-core`; `MISSION-2.md`, the contracts and WP13's records are unchanged (differences are in section 7); `dsg-ant-private` was not opened.

## Observations

- The deltas that need him at M5 are Δ-1, Δ-2, Δ-3, Δ-6 and Δ-12, and the terms-only rows Δ-9, Δ-10, Δ-15 and Δ-17. Δ-4 is answered, Δ-16 ruled and Δ-18 directed.
- The contract revision after M5 carries the record changes that the ruled and directed deltas need (Δ-16, Δ-18) and the record gaps G-1 to G-13.

## Recommendation

Recommend acceptance: every deliverable exists, every requirement holds, and every finding of three reviews and the final check has a disposition. The records-only gate passes locally; acceptance is recorded when Linux CI is green.
