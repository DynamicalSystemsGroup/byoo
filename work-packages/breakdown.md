# The work breakdown (search strategy)

Planned by the ACE from D-1 (`docs/d1-commonality-variability.md`, section 11) under the mandate of 2026-12-20, which gives the
ACE the breakdown ("ACE holds them"). A plan, not a contract: only the next packages are firm, and the rest is revisited at
each acceptance. The chief engineer sees it in the M1 PR.

## The strategy: carve the base out of SCAT

D-1 finds that "the base is mostly there already" and that "the work is splitting, not rewriting" (section 1). The approved
defaults are to start from scat-tools at `ae1ba7d` with its history kept, and to use SCAT's current behaviour as the regression
oracle. So the base is **extracted, not rewritten**. SCAT is brought in whole with its test suite. The mechanism is then moved
into the base and SCAT's content into ontology instances, in steps that keep the suite green (mission R-4, R-9). The
alternative, building a base fresh and porting SCAT onto it, would rebuild what D-1 finds already generic and lose the oracle
until the end.

Two consequences:

- **The contracts are designed for both pairings from the start.** Mission R-5 forbids changing the base to fit ANT. So the
  generality ANT needs (n-ary records, non-layered edges, scopes, waivers, tiered severity, completeness as data: D-1 G-1 to
  G-5, G-8, G-10) goes into the logical contracts in WP3 even though SCAT does not exercise it, and the base implements it in
  WP5 under test pairings.
- **Physical choices come before the code that depends on them.** The conformance engine, the canonical store and where process
  state is stored (D-1 TS-1 to TS-4) are settled by trade study (mission R-12) before the carve-out reaches them.

## The packages

| WP | Goal | Fixes for later | Depends on | Milestone |
|---|---|---|---|---|
| WP2 Trade studies | Desk research, alternatives and a scored, robustness-checked trade study for each of TS-1 (conformance engine), TS-2 with TS-4 (canonical store and where process state is stored: D-6), TS-3 (serialization). Stable tools first, reuse as is included | The physical substrate the base's interfaces lean on; D-6 | D-1 | M2 |
| WP3 The contracts, logical | The process contract and the domain contract at the logical level (D-2): what each must supply, the X_P factor and ordered status sets (D-1 inputs 1, 6), transitions with detect and person predicates and deciders (inputs 3, 9, 10), the admissibility table (input 4), the coupling-constraint form (input 1; mission R-11), tiers and waivers (input 13; AC-4 as the ACE read it), n-ary records, edge types and scopes (input 12), completeness rules as data (input 17), plan mode (input 11), the assembly checks (mission R-3). Includes the G-7 spike (input 20). Writes the logical part of D-7 | The interfaces every later package builds against; the test pairings' shape | D-1; parallel with WP2 (it binds no format) | M2 |
| WP4 SCAT brought in | scat-tools at `ae1ba7d` imported with its history into a path of its own in byoo; its full suite green under byoo's check and CI; no behaviour change. Its records (work packages, decisions) are not carried into the tree | The regression oracle in the tree; R-4's baseline count | WP0; parallel with WP2 and WP3 (disjoint files) | M2 |
| WP5 The base, carved | Behaviour-preserving steps, each on D-1's rows, that move mechanism into `src/byoo/` and SCAT's process and domain content into ontology instances, with SCAT's suite green throughout. Likely parts: (a) process: stage engine, statuses, admissibility, the `done` refusal and locks as data (inputs 4, 6, 8, 22); (b) domain: TBox loader, check registry and rules by status, templates and guidance split from role voice (inputs 2, 5, 15, 16); (c) coupling, waivers, assembly checks, and the test pairings for mission R-2 and R-3 (inputs 1, 3, 13, 17); (d) storage and serialization per WP2 (input 19); (e) the R-1 vocabulary script and the R-11 checks. Each part is its own scope | D-3; D-4 (the SCAT pairing); the base that ANT must fit unchanged | WP2, WP3, WP4 | M2 |
| WP6 The ANT pairing | A conformed ANT domain ontology, the lighter ANT process ontology from D-1 section 7 (OD-9), the alignment to ant-rdf's terms, and at least two worked cases read in the tool (koi, with several perspectives, and one more), with no change to the base (mission R-5, R-6) | D-5 | WP5 | M3 |
| WP7 Architecture note and close | D-7 complete at the level of logic, each element traced to code and instance data (mission R-8); a cold read: can a third pairing (the corpus) be assembled from D-7 alone (the definition of good); D-8 closed; a tidiness pass | D-7, D-8; the mission's good enough | WP6 | M3 |

A small tidiness instance runs before each milestone PR: cruft deleted, drift closed between docs, glossary and code (the
tradespace practice).

## Milestones (the mandate's PRs)

- **M1:** D-1 and this breakdown. Opened when this file lands.
- **M2:** WP2 to WP5e: the contracts, the base, the SCAT pairing, the storage record (D-2, D-3, D-4, D-6). WP5f is not in M2 (the chief engineer, 2026-12-20, `MISSION-decisions.md`).
- **M3** (re-cut by mission amendment 1): WP5f (signatures, plan mode, atomic apply in the base) first, since the agentic and heavy processes both need signatures; WP6 (ANT's two registry entries: its domain and its light process); WP6b, carried as two packages (WP6b-1: the base changes the routed needs require, the contract amendments and the two trade studies; WP6b-2: the entries, registries and matrix over a base that stays still, so that mission R-5's diff is shown) (the glossary knowledge complex as a domain, the agentic process, the attribute schema for process ontologies, the two registries and the nine-pairing matrix with its couplings; the registry's physical form by a trade study); then user testing (amendment 2): WP6c (the acceptance criteria) and WP6d (the tests: personas and scenarios), which may run alongside WP6 and WP6b, WP6f (the operating surface, amendment 3: an operations layer, an MCP server and a command line generic over pairings, and data-product export), after WP6 and alongside WP6b; and WP6e (iterative refinement on the candidate solution, through the surface, until the criteria are met per the tests), after WP6b, WP6d and WP6f; WP7 (the architecture note, which takes the findings into account; D-8 closed; D-13, the recommended future work); WP8 (amendment 4: onboarding, documentation and release readiness, drafted alongside WP6f and finished after WP6e).

## What is not decided here

- Where in the tree SCAT lands, and the import method (subtree, filtered history): WP4's scope.
- How WP5 is cut into parts and their order: each part's scope, from D-1's rows (recheck line ranges first, input 24).
- The amendment candidates AC-1 to AC-10: each is taken up by the package it touches. Those that would change `MISSION.md`
  go to the chief engineer under R-10 when a package needs them. AC-10 (a change to the domain ontology as a governed action) is a direction,
  outside this mission, and goes to `notes/directions/`.
