# WP37-A2 trace: adaptation onto the game and its governance

Unit A2 of WP37 (`work-packages/briefs/wp37-a2-brief.txt`, under `wp37-common.txt`), on branch `WP37-A2` cut from dev at `fdd26cccf`, in its own worktree; dev merged in at `c49cb94ec` (amendments 3 and 4) and `e9a211617` (amendment 5). Written from Fri 01 Jan 2027, 09:43 (`TZ=America/New_York date`). Output: `notes/mission-3/response-paths/a-trade.md`. Documents only: no node, no code kept.

## Read

- `AGENTS.md`; `work-packages/briefs/wp37-common.txt`; `wp37-a2-brief.txt`, with its amendment 4 and 5 paragraphs after each merge.
- `work-packages/WP37-scope-of-work.md`, whole, with amendments 1 to 5; `work-packages/WP37-decisions.md`, whole; `work-packages/MISSION-3-decisions.md`, rows of 02:22, 08:49, 08:56, 09:31, 09:38 and 09:43.
- `notes/mission-3/response-paths/needs-proposal.md`; `a-prior-art.md` (A1), whole; T2's merged page, whole.
- `notes/consultations/stress-review-adaptive-layers.md`, whole; the VSM report by its G1 (b) and section 6, as the stress review and A1 cite it.
- `notes/mission-3/design/README.md`, "How to read a study"; S7's page for the form.
- Glossary: section 8 by eye; *revision*, *rules of change*, *custodian*, *governance*, *governance surface*, *legitimacy*, *verification*, *adjudication*, *continuous analysis*, *continuous publication*, *fieldsite*, *binding*, *rig*, *agent*, *principal*, *hookup*, *slot*, *game profile*, *component*, *plugin*.
- Contracts: each clause the page cites, read at its row; `sequencing.md`, section 8; `closure/fishery/declaration.py` (facts, actions, grants); `MISSION-3.md`'s requirements table.

## Calls, each with its reason

1. **The brief changed twice during the unit, and the latest governs.** The brief as first read asked for A1's six kinds, each with three alternatives. PM15's first message carried amendment 4 (needs N7, N8, N9, N11 and N10's custodian parts; a coverage pass first; change to byoo heaviest). Its second carried amendment 5 (the ladder R0 to R3; change to byoo counts base changes only; R1 judged on its size and reuse). Dev was merged in after each. The page follows amendment 5; A1's six kinds are placed against the needs in one paragraph, so nothing from A1 is lost.
2. **Coverage pass first.** N7 is met at R0 and not traded. N8, N9, N10 (three parts) and N11 are met in part or not, so three trades: T-1 (the release boundary, with N10's releases and posture), T-2 (governance's form, with N11), T-3 (proof checkable by others, N9 with N10's integrity). N11 has no trade of its own, since T-2's pick joins findings to revisions.
3. **What goes to B2, named:** behaviour in play while a hookup or the ledger is down (C-B5.9; the stress review's F4), and the game-wide reach of a pause, degraded state or wind-down (F3, route 3), since they serve N3, N5 and N6.
4. **Criteria.** Change to byoo 0.30 (the heaviest, base only); the bare game 0.20; fidelity under stress 0.20; replay and evidence 0.10; accountability 0.10; size and reuse 0.10, added so that R1 is judged on its size and reuse as amendment 5 says.
5. **Recursion scored, not presumed** (default 5): T-2 R1, the second game. It wins on its cells, not by default.
6. **T-1 R2 found to part the record from the world.** Making queued moves stale at a boundary would also make stale a move whose actuation is done, and its late receipt would change nothing (C-B5.27). Scored at fidelity 3, and named as what R2 would have to answer if reopened.
7. **T-1's outstanding actuation** is settled by the actuator adapter's own late receipt, read from the system of record under the actuation's key (C-B1.14, C-B1.15, C-B5.27); a receipt the custodian composes would be invented and is not on R1 (fix round, item 2).
8. **No proposed text.** No pick changes a contract's or the glossary's meaning; the rungs that would are named with their clauses. The stress review's optional glossary line is judged unneeded (*fieldsite* covers it).
9. **Words.** *Pause*, *drain* and *posture* are everyday words; *the second game* describes an example, not a term. Two hits of *cooperative* from the vocabulary check were rewritten as *fishing association*; one *effect* rewritten by eye.

## The sweep's output (script in scratch, not kept)

```
T-1 (N8, N10 releases)
  totals: R0 4.10, R1 4.40, R2 3.30, R3 3.20
  criterion 1 (base 0.30): none [at 0 tie R1/R3; at 1 tie R0/R1]
  criterion 2 (base 0.20): none [at 1 tie R0/R1]
  criterion 3 (base 0.20): above 0.500, R3 leads; above 0.556, R3 leads
  criterion 4 (base 0.10): none [at 1 tie R1/R2/R3]
  criterion 5 (base 0.10): none [at 1 tie R1/R2/R3]
  criterion 6 (base 0.10): above 0.308, R0 leads
  random weights: R1 76.4%, R0 12.5%, R3 11.2%, R2 0.0%
  cell shifts: R1 77.4%, R0 21.6%, R2 0.9%, R3 0.1%
T-2 (N9, N11)
  totals: R0 3.90, R1 4.70, R2 2.90, R3 3.10
  criterion 1 (base 0.30): none [at 1 tie R0/R1]
  criterion 2 (base 0.20): none [at 1 tie R0/R1]
  criterion 3 (base 0.20): above 0.692, R3 leads
  criterion 4 (base 0.10): none [at 1 tie R1/R3]
  criterion 5 (base 0.10): none
  criterion 6 (base 0.10): above 0.500, R0 leads
  random weights: R1 96.1%, R0 2.7%, R3 1.2%, R2 0.0%
  cell shifts: R1 98.1%, R0 1.9%, R2 0.0%, R3 0.0%
T-3 (N9, N10 integrity)
  totals: R0 4.40, R1 4.50, R2 3.50, R3 3.30
  criterion 1 (base 0.30): none [at 0 tie R1/R3; at 1 tie R0/R1]
  criterion 2 (base 0.20): none [at 1 tie R0/R1]
  criterion 3 (base 0.20): below 0.111, R0 leads; above 0.600, R2 leads; above 0.636, R2 leads [at 1 tie R2/R3]
  criterion 4 (base 0.10): above 0.550, R2 leads; above 0.571, R2 leads; above 0.591, R2 leads [at 1 tie R2/R3]
  criterion 5 (base 0.10): above 0.591, R3 leads
  criterion 6 (base 0.10): above 0.182, R0 leads
  random weights: R0 45.3%, R1 32.1%, R3 12.7%, R2 9.9%
  cell shifts: R1 63.3%, R0 36.4%, R2 0.3%, R3 0.0%
```

The script repeats a leader where another pair crosses inside its segment (for example T-3's criterion 3 at 0.636, where R2 still leads); the page states only the crossing where the leader changes. The raw intervals were printed and read to confirm each crossing.

10. **Fix round after fresh review (PM15).** The ladder's stop rule stated per trade; T-1's receipt and its reach by observation (C-B5.35, C-B1.16, C-P1.9); T-3's slot named as C-B3's append face (C-P4.4, C-B3's interface); N7's R0 changes to the fishery's declaration listed (C-P1.3, C-B1.8, C-K2.6, C-K2.7); every score cell given its reason; T-1 R1 criterion 3 from 4 to 3; T-3 criterion 4 equalised (R1 from 5 to 4, no reason distinct from criterion 3's); the governed game's own revision stages left out. Sweep rerun, below.

## Checks

Run before the commit; their output is in the report to PM15.
- Fri 01 Jan 2027, 10:12, correction by the PM after WP37-S's review: T-1 R0's reopen condition now cites the sweep's crossing, 0.308, not 0.400.
