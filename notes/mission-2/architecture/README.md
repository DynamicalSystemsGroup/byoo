# D-2, the architecture record: index

| | |
|---|---|
| **Status** | **A proposal for the chief engineer's architecture review at M5.** WP13 (deliverables D-1 to D-6 of `work-packages/WP13-scope-of-work.md`) writes it; each trade study's recommendation is for the ACE's call, logged in `work-packages/WP13-decisions.md` and held to M5, and the minimum-viable-product cut (`mvp-cut.md`) is the chief engineer's to decide. Nothing here is decided. |
| **Frame** | Mission 2 aims at a minimum viable product that the chief engineer can use to instantiate MCP servers as executable SOPs: a core as small and simple as it can be made, examples that serve as fixtures and demonstrations, and the first mission binding nothing (directions 55 to 57, `work-packages/MISSION-2-decisions.md`, 25 Dec, 16:59 to 17:02). |
| **Level** | Functional statements firm; logical ones only where the functional level needs them; physical left free (`notes/architecture-practice.md`). No library, format or engine is required except where a trade study chose it and says why. |

## What D-2 is

Mission D-2 (`MISSION-2.md`, Deliverables) is the architecture record for phase 2, in the mission's words "what the base, a class and an instance must do and refuse" and "the parts, blocks and their relations across the three levels", the architecture trade studies, and the coupling analysis of the five parts. It serves mission G1 to G6, G8 and G9. It feeds WP14, which writes the interface contracts (mission D-3), checks the catalogue outlines against them (mission R-13) and prepares the review. This index is the way in; every other file here is a record it points to.

## Where each clause of mission D-2 lives (WP13 R-1)

All files are under `notes/mission-2/architecture/`. Each pointer is a heading of the file named; the clause column quotes the mission in its own words, and the study titles quote the studies in theirs.

| # | Clause of mission D-2 | File | Section |
|---|---|---|---|
| 1 | The functional architecture: what the base, a class and an instance must do and refuse | `functional.md` | 1 (the base), 2 (a concrete class), 3 (a deployed instance); trace tables in 6 |
| 2 | The logical architecture: the parts, blocks and their relations across the three levels | `logical.md` | 1.1 (the levels), 1.2 (the blocks LB1 to LB13 and the outside bindings), 1.3 (the five parts and six couplings), 1.4 (the shape); core boundary in 3 and 5 |
| 3 | Trade study: declaring the blocks and the metric vector | `trade-studies/blocks-and-metrics.md` | Alternatives to Recommendation |
| 4 | Trade study: the domain interface across four representations | `trade-studies/domain-interface.md` | Alternatives to Recommendation |
| 5 | Trade study: oracles | `trade-studies/oracles.md` | Alternatives to Recommendation |
| 6 | Trade study: the logging policy's form | `trade-studies/logging-form.md` | Alternatives to Recommendation |
| 7 | Trade study: `gds-core` | `trade-studies/gds-core.md` | Alternatives to Recommendation |
| 8 | Trade study: MCP and image packaging | `trade-studies/mcp-image.md` | Alternatives to Recommendation |
| 9 | The role policy against role-based access control standards | `trade-studies/role-policy-authority.md` | Question, "The NIST core model and byoo's terms"; Alternatives to Recommendation (this is the seventh study) |
| 10 | The identity and role authority interface | `trade-studies/role-policy-authority.md`; `logical.md` | Recommendation; `logical.md` 1.2 (LB11) |
| 11 | The coupling analysis at class level: which parts must meet, and the coupling policy that joins each pair | `coupling-analysis.md` | 2 (the matrix, 2.1; the hypothesis tested, 1) |
| 12 | The coupling analysis at instance level: what each part binds to outside | `coupling-analysis.md` | 3 |
| 13 | The coupling analysis: the order of the checks at action time | `coupling-analysis.md` | 4 |

Rows 3 to 9 are the seven studies the mission names (one file each; rows 9 and 10 share the seventh). The coupling analysis tests and replaces `coupling-hypothesis.md`, which stays as the dated first hypothesis. Beside the clauses: `mvp-cut.md` (WP13 D-5, the cut proposed) and `terms.md` (Mission 2's terms).

## The trade studies' recommendations

Each is a recommendation, for the ACE's call and held to M5; none is decided.

| Study | Recommendation |
|---|---|
| `blocks-and-metrics.md` | Two blocks, AICC loops inside lifecycle stages, no nesting of lifecycles (nested procedures are two games joined by an observed-state guard); the metric vector a versioned data declaration, apart from the oracles |
| `domain-interface.md` | One narrow domain adapter interface (version token, conditional write, resumable observation with "cannot say, re-read", declared refused-confirm outcome); the token per record; no dependency added to the core |
| `oracles.md` | A structural oracle interface with explicit checks: a batch of states in, an `(n_states, k)` array of non-negative measures out; names, version and acceptable range in the vector's declaration; malformed output, "cannot be determined" and a code failure typed apart |
| `logging-form.md` | The CloudEvents envelope as is, with byoo's fields as extensions; the core builds the event and its content hash; the store links events in a partition by hash and offers verify (the chain is a close call against no chain) |
| `gds-core.md` | Borrow vocabulary only and record the mapping (in `terms.md`); no structure, no dependency |
| `mcp-image.md` | The core does not need the MCP SDK; reuse the SDK as is in the MCP adapter behind one seam (the line, 1.x or 2.x, is D-4's); one image per game, one process per deployment |
| `role-policy-authority.md` | Build core role-based access control as a lookup of (role, action) over the role–process coupling; a typed drop-in authority interface returning a verified identity with claims or groups, or "not verified" or "cannot be determined"; a declared mapping from claims or groups to roles |

**Problem-level items the studies raise for the ACE:** the mission's allowance for the MCP SDK in the core goes unused (`mcp-image.md`); a verified identity that maps to no role is read as the type not permissible to the role (the study's "not permitted to the role", `role-policy-authority.md`); no source fixes a canonical byte form for hashing events, and a log without a chain cannot gain one for its past (`logging-form.md`).

## Open points handed to WP14

Gathered from every record; each is named and not filled. "Phase 3" is detailed design (WP15 to WP17).

| # | Open point | Source | Home |
|---|---|---|---|
| 1 | The exact contract form of "stale" (its meaning is firm) | `functional.md` 5, F-B19 | WP14 |
| 2 | Whether more than one role may be active in a call | `functional.md` 5; `role-policy-authority.md`, sessions | WP14 |
| 3 | Whether the operations interface routes every read of a case or of a deployment's state through an action | `coupling-analysis.md` 6, question 1 | WP14 |
| 4 | How a part's version reaches the record (on each event, or by a versions-in-force event) | `coupling-analysis.md` 6, question 3 | WP14 |
| 5 | Whether a coupling's label records the versions of the parts it was written against | `coupling-analysis.md` 6, question 4 | WP14 |
| 6 | Where a case's position lives and how it survives a restart | `logical.md` 7 | WP14 and phase 3 |
| 7 | Whether the pipeline's judge refuses only findings introduced by an action | `logical.md` 7 | WP14 |
| 8 | A deviation with an expiry (a time condition beyond mission R-8) | `logical.md` 7 | WP14 fit check |
| 9 | The acceptable-range gate: a fourth improvement setting (which the chief engineer's review of mission G4 would first admit) or a recast as readings | `coupling-analysis.md` 5 | WP14 fit check |
| 10 | The name map; strictness of a domain rule by process state; the metric that depends on the level (domain–metric) | `work-packages/WP13-scope-of-work.md` (Non-goals); `research/catalogue/summary.md` | WP14 |
| 11 | An attestation's approver as the verified identity: whether a role–domain pressure appears | `coupling-analysis.md` 2.3 | WP14 fit check |
| 12 | Whether a second outline needs nested lifecycles, or per-field notice of outside change | `blocks-and-metrics.md` and `domain-interface.md`, "Losing options" | WP14 fit check |
| 13 | The contract for a verified identity that maps to no role | `role-policy-authority.md`, Recommendation | WP14, with the ACE's call |
| 14 | The cost of the estimate across a player's listing; whether the estimate runs for an action the role check refuses (F-B12 may stay a SHOULD) | `coupling-analysis.md` 4 and 7 | WP14; phase 3 |
| 15 | Which fit-check set and which representations and log store come first | `mvp-cut.md` | The chief engineer, at M5 |
| 16 | A canonical byte form for hashing; the chain's size (its probe was not committed); the outside anchor | `logging-form.md`, Recommendation and Robustness | Phase 3 (D-4) |
| 17 | The MCP SDK line (1.x or 2.x) and its migration spike; the resolved dependency trees; an HTTP layer if the SDK is not used | `mcp-image.md`, Alternatives and Robustness | Phase 3 (D-4) |
| 18 | Flexo's mapping of an OMG commit to a Layer 1 commit; MongoDB's behaviour; outside change in an RDF store in git (no D-1 record) | `domain-interface.md`, Sources and "Losing options" | Phase 3 prototype |
| 19 | Whether the oracle assembly check (a signature, names and one probe call) refuses enough wrong oracles | `oracles.md`, Robustness | Phase 3 prototype |
| 20 | No statechart tool was surveyed, if the two blocks' own checks grow | `blocks-and-metrics.md`, "Losing options" | Phase 3 component study |
| 21 | The granularity of a human's permission to an actor, if finer than core role-based access control | `functional.md` 5; `role-policy-authority.md`, Granularity | Future scope (mission G9) |

## Added for the architecture review (M5)

| File | What it is | Package |
|---|---|---|
| `review-figures.md`, `figures/f1` to `f7` | Seven figures matched to the records, for reviewing whether the architecture coheres | records, 26 Dec |
| `math-spec.md`, `figures/f8-maid.svg`, `figures/f9-step-dag.svg` | The functional architecture as a multi-agent dynamical system in the GDS formalism: the parts and couplings as maps and cross terms, one resolution, the game as a multi-agent influence diagram and its computation DAG, the game as a cooperative game, the differences from the chief engineer's frame (Δ-1 to Δ-17) and the record gaps (G-1 to G-13) | WP14b |
| `glossary.md` | The canonical glossary, in control-theory, cooperative-control and potential-game terms, with a crosswalk to the records, `gds-core`, the influence diagram and `terms.md` | WP14b |

## Status

D-2 is complete as a proposal for the architecture review (M5). Under the scope, each unit was reviewed fresh and its findings fixed forward; the ACE accepts the package on a fresh reviewer's report, and the studies' recommendations are logged as ACE calls and held to M5. The chief engineer reviews D-2 with WP14's D-3 at M5, and decides the cut there.
