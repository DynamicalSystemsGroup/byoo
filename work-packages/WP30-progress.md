# WP30: progress

The PM's running record of the sequencing engine's units (append-only). The board holds each unit's state; the decisions file holds the calls.

| Time | Entry |
|---|---|
| Thu 31 Dec 2026, 08:38 | PM14 takes WP30 (WP30-decisions 08:33). Units: U1 the spike; U2a to U2c the research by source kind (ledgers; BlockScience's MAIDS, GDS and cadCAD; games that estimate and mechanism design), each writing `notes/mission-3/research/sequencing/sources-<kind>.md`; U2d the README (comparison, findings, 6.4's study); U3 the design, trace and request 7; U4 his changes. U1 and U2a to U2c started together in worktrees under `byoo-wt/`, each to a fresh review. Briefs: `briefs/wp30-*.txt`. |
| Thu 31 Dec 2026, 09:03 | U1 (the spike) merged at `5902161c6`: fresh review PASS WITH FIXES (six), a code round of 38 lines with a delta review PASS WITH FIXES, then a wording round verified from the diff; gate rc 0, CI green. U2a, U2b and U2c each passed a fresh review with fixes (source checks: 25, 17 and 12 sources opened) and a wording round verified from the diff; they are in one gate (`ci/WP30-U2`). One finding reaches WP31: byoo's *signal* matches no single gds-core category (U2b's review); the ACE directed that only the rationale changes. Next: U2d (the README) and U2e (6.4's study) in parallel once the research merges. |
| Thu 31 Dec 2026, 09:21 | U2e (6.4's study) passed its fresh review with fixes; every number matched an independent recomputation. The wording round (`389c479b3`: E7's claim narrowed to what EIP-2930 says, G5 replaced by R-9) verified from the diff. The ACE's call on 6.4 is (b), at 09:19. U2d's README (`50dd30c3f`, 340 lines) is in fresh review; U2d and U2e gate together. |
