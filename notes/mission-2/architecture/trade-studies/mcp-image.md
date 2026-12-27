# Trade study: MCP serving and container-image packaging

| | |
|---|---|
| **Status** | WP13 unit U4, a record of deliverable D-3 (`work-packages/WP13-scope-of-work.md`; WP13 R-6, R-8). A recommendation for the ACE's call, logged in `work-packages/WP13-decisions.md` and held to the architecture review (M5). |
| **Level** | Logical. A physical option is named only where it is what is compared. |

## Question

Which party owns the MCP wire, and does the core need the MCP SDK? And what is the packaging shape of a class as a container image?

**MCP SDK verdict (mission R-12's allowance; WP13 R-8): the core does not need the MCP SDK.** Reason: what the core owes the MCP surface is the class's declared catalogue of operations (names, input shapes, typed results and typed refusals, role-filtered), the same one the command line serves (F-B39, F-I1, F-I6); the wire (transports, `Origin` and `Host` checks, token audience, tool-list framing) is the surface's. The mission lets the core add the SDK only "where D-2 finds the core needs it" (mission R-12, Agent's defaults); no function in `functional.md` does. Mission R-2 and F-B4 keep every surface library out of the core.

- **Serves.** Mission G6, R-2 (import-graph test; image built and run locally), R-11, R-12, R-14 (two instances side by side; a class outside the repository); F-B39, F-I1, F-I9, F-C15.
- **Hard to undo.** The SDK is the one library the surface leans on and its two lines break each other (RS5 f8); the packaging shape fixes how an author's class reaches an image and how instances are isolated.
- **Not decided here.** Base image, uv version, stage layout and digest pins (D-4, RS5 "Options for D-2 and D-4").
- **Weighed against directions 55 to 57.** RS5 predates them. Its "takes" describe the first mission's surface; direction 56 makes that a starting point, not a constraint, and direction 55 drops its name. This study writes "the first mission's surface" and counts its pattern as evidence only.

## Sources

- `notes/mission-2/research/RS5-mcp-images.md`: findings 2 (typed errors map to `isError`), 3 (tool list varies by authorization, not connection), 5 and 6 (transports; authorization over HTTP only), 7 and 8 (SDK lines, v2 breaks), 9 (one-file SDK seam, 3,099-line adapter), 10 (one process per instance), 11 and 12 (image practice), 13 (local build); "Where sources disagree or are thin"; "Feeds" (R-12 dependency sets).
- `notes/mission-2/research/concept-audit.md`: CN-69 (operating surface moved out), "The M3 baseline" (core runtime dependencies at M3: `pyshacl`, `rdflib`).
- `MISSION-2.md`: R-12 and Agent's defaults ("The MCP SDK sits in the surface package (named in D-5) unless the architecture (D-2) finds the core needs it.").
- Outside sources as RS5 cites them: MCP specification 2026-07-28 [1][2][4]; Python SDK and migration guide [7][8][10]; uv and Docker image practice [17][18].

## Alternatives

| ID | Option | Concretely |
|---|---|---|
| A | **Reuse the SDK 1.x line as is, outside the core** | The surface package uses `mcp` 1.30 (`<2`) behind one seam file; the core exposes the operations interface. Image: one per class. |
| B | **Reuse the SDK 2.x line as is, outside the core** | As A on `mcp` 2.4.1 (23 Dec 2026), which speaks the stateless 2026-07-28 revision; the seam is rewritten for the renamed server types and handlers (RS5 f8). |
| C | **SDK inside the core** | The core hosts serving and imports the SDK. |
| D | **Build** the wire in the surface, no SDK | byoo implements JSON-RPC, stdio, Streamable HTTP, origin and token checks itself. |

What each adds to the **core's** runtime dependencies (M3 core: `pyshacl`, `rdflib`; mission R-2 removes representation libraries from the core):

| | Added to the core | Lands in the surface instead |
|---|---|---|
| A | none | the 1.x tree (RS5 "Feeds": `httpx-sse`, `pydantic-settings`, `sse-starlette`, `python-multipart`, `jsonschema`) |
| B | none | the 2.x tree: `httpx2`, `opentelemetry-api`, an exactly pinned `mcp-types`; drops `pydantic-settings` and `httpx-sse` (RS5 f8) |
| C | the SDK and its tree, against mission R-12 and F-B4 | n/a |
| D | none | an HTTP layer (not studied: gap) |

The full resolved trees were not measured (gap).

**Packaging shape** (the second decision):

| ID | Option | Concretely |
|---|---|---|
| P1 | **Reuse the first mission's shape**: one image per class, one process per instance | RS5 f10, f11: two instances are two containers |
| P2 | One process hosting several instances or classes | one server routes by path; no source says how clients discriminate (RS5 thin) |
| P3 | One generic image; the class supplied at run | the class is mounted or installed at start |

## Criteria and weights

| ID | Criterion (serving) | Traces to | Weight |
|---|---|---|---|
| M1 | Core free of a surface library, and small | mission R-2, R-12, G8; F-B4, F-B40; direction 57 | 25 |
| M2 | Speaks the current MCP revision; typed refusals as results | mission G6, R-5; F-B20, F-I1; RS5 f1, f2 | 15 |
| M3 | Stays maintained: effort to keep current | mission G8, R-12 | 15 |
| M4 | Dependencies of the product beside the core | mission R-12 ("reported beside") | 10 |
| M5 | A change of SDK touches one seam | mission G1, R-17; F-B3 | 15 |
| M6 | Catalogue rendered from declarations; role-filtered, typed | mission G6, R-16; F-B21, F-I6 | 10 |
| M7 | Low risk: protocol and security correctness | mission R-2; RS5 f5, f6 | 10 |

| ID | Criterion (packaging) | Traces to | Weight |
|---|---|---|---|
| P-a | Two instances with separate state, cases and logs | mission R-14; F-C15 | 35 |
| P-b | Simple image and surface | mission G8 | 25 |
| P-c | Evidence in hand: a choice rests on read sources, not on assumption | mission R-13 (hard-to-undo choices come from trade studies); `notes/architecture-practice.md` (reuse stable tools, desk research first) | 20 |
| P-d | A class outside the repository runs without changing byoo | mission R-14; F-C14 | 20 |

## Scores

| | A SDK 1.x | B SDK 2.x | C in core | D build |
|---|---|---|---|---|
| M1 | 5: core untouched | 5: core untouched | 1: the SDK's tree in the core | 5: core untouched (the wire is the surface's) |
| M2 | 3: up to 2025-11-25 revisions; sessions; clients fall back (RS5 f1, thin) | 5: speaks 2026-07-28 | 3: either line | 4: to the revision we choose, but we track it |
| M3 | 3: critical and security fixes only; README says keep `<2` (f7) | 4: current line; migration paid once; released 3 days before this record | 3: either line | 1: we maintain a protocol that moved twice (f1) |
| M4 | 3: five extras | 3: three added, two dropped | 1: in the core | 4: an HTTP layer, unstudied |
| M5 | 5: one file today (f9) | 5: same | 2: SDK types spread through the core | 3: our code is the seam |
| M6 | 4: low-level server, input check off, `isError` (f9) | 3: low-level tool errors no longer become `isError` (f8); handled in the seam | 4 | 5: full control |
| M7 | 5: proven path of the first mission | 3: migration guide read to half; new release | 4 | 1: origin, header and token checks by hand |
| **Total** | **4.10** | **4.25** | **2.35** | **3.45** |

Packaging (weights as above): **P1 4.55** (a5, b4, c5, d4), **P2 2.55** (a3 in-process isolation by convention; b2 routing; c1 no source; d4), **P3 4.15** (a5; b4 one image; c2 not in RS5; d5 no rebuild).

## Robustness

**Method (rerunnable).** Single-weight sweep: for each criterion in turn its weight runs from 0 to 100 and the other criteria of its group (M1 to M7 for the line, P-a to P-d for packaging) keep their base proportions and are rescaled to sum to 100 minus that weight; totals are recomputed from the Scores table (weighted mean of the scores) at every point, and the flip point is the weight at which another option first leads (a crossing of two totals, solved exactly; the sweep is checked on a 0.01 step). A tie at a weight is not a lead. Scores are not changed.

| Criterion (base) | Flip point of the leader (B for the line, P1 for packaging) |
|---|---|
| M1 (25) | none in 0 to 100 (B leads throughout; at 100, A, B and D tie at 5) |
| M2 (15) | below 8.1, A leads; B from there up |
| M3 (15) | none in 0 to 100 (at 0, A and B tie; B leads above) |
| M4 (10) | above 50, D leads |
| M5 (15) | none in 0 to 100 (at 100, A and B tie at 5) |
| M6 (10) | above 21.7, A leads; above 45.5, D leads |
| M7 (10) | above 16.3, A leads |
| P-a (35) | none in 0 to 100 (P1 leads throughout; at 100, P1 and P3 tie) |
| P-b (25) | none in 0 to 100 (at 100, P1 and P3 tie) |
| P-c (20) | below 7.7, P3 leads |
| P-d (20) | above 42.9, P3 leads |

- **C is never first.** It trails by 1.7 or more at base weights and leads under no single weight in 0 to 100.
- **A against B is too close to call.** B leads by 0.15; the table gives the single weights at which A takes the lead (M2 low, M6, M7). One point off B's score on M2, M3 or M5 ties it with A; on M1, A leads.
- **Random weights** (20,000 draws, each weight exponential): B 47%, A 45%, D 8%. **Each score shifted by -1, 0 or +1** (independently and with equal chance per cell, clipped to 1 to 5; base weights; 20,000 draws, seed 20261226; a tie shares the draw): B 65%, A 34%, D 1%.
- **Flip point named:** a spike migrating the seam to 2.x (RS5 read the migration guide to half; no SDK code read) that finds more than a one-point cost on M3 or M7 returns the line to 1.x.

## Recommendation

**Reuse the SDK as is, in the surface and never in the core, behind one seam; the core exposes the operations interface.** For the line, B (2.x) leads narrowly on the evidence, and the choice is D-4's with the migration spike above. **Package as P1: one image per class, one process per instance**, an image definition derived from the class's declarations, built locally. The logical interfaces behind the choice: the **operations interface** (F-I1: MCP and command line over one catalogue) and the **identity input** of the authority interface (a verified subject over HTTP, an environment value over stdio; RS5 f6). For the ACE's call.

**Problem-level item for the ACE.** Mission R-12 reads "no new one but the MCP SDK where D-2 finds the core needs it"; the finding is that it does not, so the allowance goes unused.

## Losing options and what would reopen them

- **A (1.x):** reopen if the spike finds B's seam rewrite costly, or if v2 proves unstable in its first releases.
- **C (SDK in core):** reopen only if a function needs SDK types inside the core; none does.
- **D (build):** reopen if the SDK stops being maintained on a line byoo can run, or the SDK's tree is judged too heavy for the product.
- **P2, P3:** reopen P3 if bring-your-own users find the per-class build too heavy (P-d above 43); P2 if a hosted multi-class server is wanted (outside this mission: custodian's).
