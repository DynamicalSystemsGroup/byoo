# TS-1 fixture: a minimal valid study

Question: TS-1
Script: ts1_scoring.py
Decision: pending

## Question and scope

Which conformance engine should the base lean on? Functional and logical requirements only.

## Desk research

Evidence from the D-1 record that bears on this question: X-1 to X-12, G-5, G-10, K-021, mission R-12,
and the shared inputs TS-1 to TS-4, AC-10 and X-38.

Stability records (access date 2026-12-20, from the pages listed under Sources):

| Alternative | Released | Maintained | Licensed | User base | Accessed | Install |
|---|---|---|---|---|---|---|
| A | 1.0.0 on 2026-06-01, quarterly | last commit 2026-11-30, issue answered 2026-12-01 | MIT, permits a public repository | three named downstream projects | 2026-12-20 | `uv run --with example==1.0.0 python -c "import example"` |

## Alternatives

| ID | Alternative | Version or commit | Kind |
|---|---|---|---|
| A | Existing validator | example 1.0.0 | reuse as is |
| B | Own rule catalogue | scat-tools@ae1ba7d | build |

## Criteria and weights

Gates: none; every alternative passes the hard requirements.

The weights are the analyst's proposals, each with its reason, and are the ACE's to change.

| ID | Criterion | Weight | Kind | Cites | Reason |
|---|---|---|---|---|---|
| C1 | Fit to SCAT behaviour | 0.25 | oracle | mission G3, mission R-4, mission R-11 | SCAT is the regression oracle |
| C2 | Fit to ANT needs | 0.25 | ant | mission G4, mission R-5, mission R-6, G-5 | ANT is the second pairing |
| C3 | Reuse, stability and maintenance | 0.20 | reuse | mission R-12 | reuse is the first answer |
| C4 | Reversibility | 0.15 | reversibility | D-1 input 19, AC-10 | the choice is hard to undo |
| C5 | Expressing a coupling constraint | 0.10 | other | X-1 to X-12, D-1 input 1 | requiredFrom must be expressible |
| C6 | Diff-ability of results | 0.05 | other | review K5 | results are reviewed as diffs |

## Scores and reasons

<!-- scores:begin -->
| Criterion | Weight | A Existing validator | B Own rule catalogue |
|---|---|---|---|
| C1 Fit to SCAT behaviour | 0.250 | 3: shapes can state most of SCAT's rules, fixes stay in code | 5: SCAT's own rules, no translation |
| C2 Fit to ANT needs | 0.250 | 5: ANT's tiers are already shapes | 2: ANT's shapes would need a second rule form |
| C3 Reuse, stability and maintenance | 0.200 | 4: released and maintained, but a new dependency | 3: our code, no outside release to track |
| C4 Reversibility | 0.150 | 4: rules are data, so a swap costs a rewrite of shapes | 2: rules sit in code that every caller imports |
| C5 Expressing a coupling constraint | 0.100 | 3: requiredFrom needs a SPARQL constraint | 5: a function can read status directly |
| C6 Diff-ability of results | 0.050 | 4: reports are graphs that sort | 3: results are Python objects |
<!-- scores:end -->

## Result

<!-- result:begin -->
| Alternative | Weighted score | Rank |
|---|---|---|
| **A Existing validator** | **3.90** | 1 |
| B Own rule catalogue | 3.30 | 2 |
<!-- result:end -->

## Robustness

<!-- robustness:begin -->
Winner at the base weights: A Existing validator.

One weight at a time (the weight of one criterion from 0.00 to 0.80 in steps of 0.001, the others rescaled in proportion); the winner from each weight on:

- C1 Fit to SCAT behaviour: 0.00 A; 0.42 B
- C2 Fit to ANT needs: 0.00 B; 0.06 A
- C3 Reuse, stability and maintenance: 0.00 A
- C4 Reversibility: 0.00 A
- C5 Expressing a coupling constraint: 0.00 A; 0.31 B
- C6 Diff-ability of results: 0.00 A

Random weights (Dirichlet(1), 2000 draws, seed 0): A 75.8%; B 24.2%.
Random score error (plus or minus 1 per cell, base weights, 2000 draws, seed 1): A 92.5%; B 7.5%.
Both perturbed (2000 draws, seed 2): A 74.5%; B 25.5%.

Most uncertain cell (A Existing validator on C5 Expressing a coupling constraint), varied over 2 to 4:

| Score | A Existing validator | B Own rule catalogue | Winner |
|---|---|---|---|
| 2 | 3.80 | 3.30 | A |
| 3 | 3.90 | 3.30 | A |
| 4 | 4.00 | 3.30 | A |
<!-- robustness:end -->

Robustness verdict: robust at the base weights and to the uncertain cell; A stops leading only if the weight of C1 exceeds 0.42, the weight of C5 exceeds 0.31, or the weight of C2 falls below 0.06, and then B leads.

## Assumptions about the other studies

None of the other studies' alternatives changes this recommendation.

## Recommendation to the ACE

This is a recommendation, not a decision: the ACE decides, and records the decision in
`WP2-decisions.md`.

| Alternative | Outcome | Why | Revisit trigger |
|---|---|---|---|
| A | recommended | highest weighted score | the validator has no release for 12 months |
| B | not recommended | needs a second rule form for ANT | ANT needs fewer than three rule tiers |

## Checks on this study

| Constraint | Checked by | Result |
|---|---|---|
| Tables equal the script output | ts1_scoring.py --check | pass |

## Sources

- [A] https://example.org/validator/releases accessed 2026-12-20 - release page
- [A] https://example.org/validator/repo accessed 2026-12-20 - repository
- [B] scat-tools@ae1ba7d:ontology/scat.ttl accessed 2026-12-20 - the rules' home
- [B] ant-rdf@d71b34e:ontology/material-semiotics-core.ttl accessed 2026-12-20 - the other rule form
