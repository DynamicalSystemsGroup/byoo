# WP37-B2: trace

Path B's trade, D-2 (`work-packages/briefs/wp37-b2-brief.txt`, under `wp37-common.txt`), re-cut by the ACE's amendment 4 (09:38, around the approved needs N1 to N6 and N10's in-game part) and amendment 5 (09:43, the ladder), each relayed by PM15 during the unit and read from the merged brief and scope. Documents only: no code and no node. Worktree `../byoo-wt/WP37-B2`, branch `WP37-B2`, cut from `dev` at `fdd26cccf`; `dev` merged in twice (`c49cb94ec`, then `e9a211617`) to take amendments 4 and 5. First date taken Fri 01 Jan 2027, 09:43.

## Read

`AGENTS.md`; `briefs/wp37-common.txt` and `wp37-b2-brief.txt` with its amendment 4 and 5 paragraphs; `WP37-scope-of-work.md` whole with Amendments 1 to 5; `WP37-decisions.md`; `MISSION-3-decisions.md`, rows 02:22, 08:49, 08:56, 09:06, 09:31, 09:38. `response-paths/b-prior-art.md` (B1) whole; `response-paths/needs-proposal.md`; T2's page (`closure/trades/t2-incident-reporting.md`) whole. The stress review (`notes/consultations/stress-review-adaptive-layers.md`) whole, as research input. The design README's Studies and How to read a study; `trade-studies/coupling-slot.md` for the form. The glossary's *move*, *slot*, *game profile*, *envelope*, *guarantee*, *harm bound*, *recovery*, *custodian*, *agent*, *principal*, *hookup*, *continuous analysis*, *revision*, and section 8 by eye. Contracts: the clauses listed at the foot of the page. The closure's `fishery/declaration.py` (rules, grants, actions, conditions, stages).

No web source opened; B1's and T2's sources are cited through their pages (default 4). No private source opened; no command run in a reference clone.

## Calls, each with its reason

1. **Amendments 4 and 5 govern the brief.** The page trades needs, not kinds of response: a coverage pass by the machinery as built first (N1 to N6, N10's in-game part), then a trade only of what it meets in part, each on the ladder rung 0 to 3. B1's B-a to B-k are placed on the rungs, and each G2 candidate is named where it is taken (R-2).
2. **N1 and N4 are not traded.** N1 is met as built (C-P3.3, Q4's seam, the recorded assessments read out by continuous analysis). N4 is met by T2's merged picks; with no new evidence it is not reopened (02:22 (2)).
3. **N10's split.** This page keeps a hookup or the ledger down as play sees it, and reduced service (through N5); it names what goes to A2: settling a receipt that never came, the record's integrity for a third party, the custodian's own outage and status, keeping the record after a wind-down.
4. **Criteria.** Change to byoo 0.35 (base changes only; rungs 0 and 1 full marks), the bare game unchanged 0.20, fidelity to L2's practice 0.25, visibility 0.10, and what is built and kept 0.10, which carries amendment 5's size and reuse of a rung-1 component with the custodian's L1 burden.
5. **The ladder decides between rungs 0 and 1, not the margin.** They differ only on fidelity and build, so every trade is close between them; the coverage pass finds rung 0 meets each traded need only in part, so each climbs to rung 1. N10's rung 1 also scores 3 on criterion 3, meeting in part, so after the fresh review N10 climbs to rung 2 (the PM's call, option (a)). Said plainly on the page.
6. **Sanctions against one player** (B1's finding 2) are met at rung 0 outside the game: the organisation's authority withdraws the claim (C-B4.5, C-B5.2), with the breach adjudicated in a case. B-i stays a rung-2 loser under his ruling of 30 Dec 2026, 13:10 (1.4).
7. **One proposed text.** Every pick but N10's is rung 0 or 1, with no base change. N10's rung 2 adds a binding option to C-B5.18, written as proposed text for him, not adopted; losing options name the clauses they would touch.
8. **Scenarios are named, not written**, one per need, on the extended fishery, each naming the component it exercises and the stress-review scenario it draws on.
9. **A first draft** scored the amendment-4 form (as built, widened, new slot) before amendment 5 arrived; it was rewritten on the ladder before any commit, and its numbers are not kept.

## The sweep's output (script in scratch, not kept)

Weights 0.35, 0.20, 0.25, 0.10, 0.10. Crossings are exact (fractions); draws as the design README says, seed 4. Output as last run, before the checks of 09:48:

```
N2 totals: R0 4.40, R1 4.55, R2a 3.75, R2b 3.20, R2c 3.25, R3 3.30
  criterion 1 (base 0.35): below 0.114, R2a leads
  criterion 2 (base 0.20): none
  criterion 3 (base 0.25): below 0.118, R0 leads; above 0.583, R2a leads
  criterion 4 (base 0.10): none
  criterion 5 (base 0.10): above 0.163, R0 leads
  Random weights (20,000 draws, seed 4): R1 38.3%, R0 32.5%, R2a 29.2%, R2b 0.0%, R2c 0.0%, R3 0.0%
  Cell shifts (20,000 draws, seed 4): R1 62.4%, R0 35.3%, R2a 2.2%, R2b 0.1%, R3 0.0%, R2c 0.0%
N3 totals: R0 4.50, R1 4.55, R2a 3.75, R2b 3.10, R3 3.10
  criterion 1 (base 0.35): none
  criterion 2 (base 0.20): none
  criterion 3 (base 0.25): below 0.211, R0 leads; above 0.694, R3 leads
  criterion 4 (base 0.10): none
  criterion 5 (base 0.10): above 0.122, R0 leads
  Random weights (20,000 draws, seed 4): R0 65.9%, R1 30.0%, R3 4.1%, R2a 0.0%, R2b 0.0%
  Cell shifts (20,000 draws, seed 4): R1 56.0%, R0 40.0%, R2a 3.9%, R2b 0.1%, R3 0.0%
N5 totals: R0 4.25, R1 4.45, R2 3.65, R3 2.85
  criterion 1 (base 0.35): below 0.114, R2 leads
  criterion 2 (base 0.20): none
  criterion 3 (base 0.25): below 0.167, R0 leads; above 0.583, R2 leads
  criterion 4 (base 0.10): above 0.250, R0 leads
  criterion 5 (base 0.10): above 0.182, R0 leads
  Random weights (20,000 draws, seed 4): R0 59.1%, R2 21.7%, R1 19.1%, R3 0.0%
  Cell shifts (20,000 draws, seed 4): R1 70.7%, R0 25.8%, R2 3.5%, R3 0.0%
N6 totals: R0 4.25, R1 4.55, R2 3.40, R3 3.10
  criterion 1 (base 0.35): none
  criterion 2 (base 0.20): none
  criterion 3 (base 0.25): below 0.118, R0 leads; above 0.694, R3 leads
  criterion 4 (base 0.10): none
  criterion 5 (base 0.10): above 0.217, R0 leads
  Random weights (20,000 draws, seed 4): R0 49.4%, R1 44.8%, R3 3.7%, R2 2.1%
  Cell shifts (20,000 draws, seed 4): R1 77.4%, R0 21.3%, R2 1.3%, R3 0.0%
N10 totals: R0 4.05, R1 4.10, R2 3.65, R3 2.95
  criterion 1 (base 0.35): below 0.235, R2 leads
  criterion 2 (base 0.20): none
  criterion 3 (base 0.25): below 0.211, R0 leads; above 0.388, R2 leads
  criterion 4 (base 0.10): above 0.265, R2 leads
  criterion 5 (base 0.10): above 0.122, R0 leads
  Random weights (20,000 draws, seed 4): R2 46.0%, R0 43.0%, R1 11.0%, R3 0.0%
  Cell shifts (20,000 draws, seed 4): R1 50.0%, R0 37.1%, R2 12.4%, R3 0.6%
```

## Checks

Run at Fri 01 Jan 2027, 09:48 and after, in the worktree; output in the report.

## Fix round (fresh review, PM15)

Five fixes as PM15 listed them: N10 climbs to rung 2 with C-B5.18's proposed text; the agent fills no slot and C-P6.8 holds (C-P6.3, C-P6.7); N3's held move under the handler; the anchor is the custodian's, another holder A2's; the register sensor is a hookup through C-B1's interface, not a game slot. Totals and sweeps unchanged.
- Fri 01 Jan 2027, 10:12, correction by the PM after WP37-S's review: the agent is declared in the game under amendment 6, and only its provisioning is the custodian's; C-B5.18's proposed text is corrected so that the early entry is the one exception to logging as the last step and what follows is logged after it; C-B5.14 is unchanged.
