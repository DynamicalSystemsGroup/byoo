# WP32-U6: trace of the shortlist, the recommendation and the record's README

The unit writes `notes/mission-3/research/reuse/README.md` (D-1's README) and `notes/mission-3/research/reuse/recommendation.md` (D-2) under the WP32 scope, approved by the ACE (`WP32-decisions.md`, Thu 31 Dec 2026, 17:26), and its brief, `work-packages/briefs/wp32-u6-brief.txt` (PM14, committed at `fc117e1ed`, read from the main checkout). Worked in the worktree `WP32-U6`, cut from dev at `50469cdf6`, from Thu 31 Dec 2026, 18:09, to 18:13 (`TZ=America/New_York date`). No private source was opened, no local clone was read, and no outside page was fetched: every claim is drawn from the five records and the repository.

## What was read

- `AGENTS.md`; the scope (G2, D-1, D-2, R-1, R-2, R-5, R-7, defaults 2, 3 and 5); `work-packages/briefs/wp32-common.txt`.
- The five records in full, as merged at `d5ad313b3`: `blockchain.md`, `discrete-event.md`, `state-machines.md`, `event-sourcing-workflow.md`, `evidence.md`. Their traces, `WP32-U1-trace.md` to `WP32-U5-trace.md`, in full.
- `notes/mission-3/research/sequencing/README.md`, for the README's form (what it is, an index, words glossed once).
- `MISSION-3-decisions.md`, 17:16, 17:17 and 17:21; `WP30-decisions.md`, 17:16 and 17:41; `WP32-decisions.md`, 17:26; the board's rows for WP30-U13 and WP32-U6.
- The contracts at `50469cdf6`, their Version lines: C-B1 0.7, C-B2 0.6, C-B3 0.8, C-B4 0.1, C-B5 0.14, C-P1 0.7, C-P2 0.8, C-P3 0.5, C-P4 0.6, C-P5 0.2, C-P6 0.1, C-K1 0.2 to C-K7 0.3. Read in full: C-B2.6, C-B3.8, C-B3.9, C-B3.17, C-B5.4, C-B5.23, C-P4.6. `git diff --stat 4c7f8d7e6 50469cdf6` over the contracts, `sequencing.md` and `spec/` is empty, so the records' basis still holds on this dev.
- WP30-U13's text at `4081dd6f8` (branch `ci/WP30-U13`, not on dev), read by `git diff 7018aa5bb 4081dd6f8 -- notes/` and nothing else. It touches C-B2.6, C-B3.8, C-B3.18, C-B5.3, C-B5.4, C-B5.7, C-B5.16, C-B5.22, C-B5.29, C-B5.30, C-B5.33 to C-B5.37 and C-P3.5 (C-P3 0.5 to 0.6); C-K7's Interface (0.3 to 0.4); the Interface and Refusals of C-B2 and of C-B5; C-B3's bundle-table case row and its Gaps line; and `sequencing.md`'s E-2, E-6, E-7, E-8, E-11, E-12 and its refusals table. Read to name which shortlisted claims rest on it. It is not cited as contract text.
- The docstrings of `tests/contract_examples/fishery.py` and `tests/logical/test_logical_roles_metric_ledger.py`, for default 3.
- `docs/vocabulary/glossary.md`, sections 4, 6 and 8 (*hookup*, *oracle*, *slot*, *binding*, *rig*, *verification*, the words to avoid); `scripts/vocabulary-prose-terms.txt`; `scripts/check.sh`.

## Judgement calls (the writer's, preferred defaults under 17:17)

1. **The call is build, not wrap.** Every tool that meets the contracts as they stand sits outside the engine (a store behind the custodian's pipeline, C-B3.17; a job behind an oracle, C-B2.8) or checks it. Those placements are the custodian's provisioning, so byoo adopts nothing in them. Inside the engine, no slot takes it: the engine is the base's machinery, as `discrete-event.md` finding 6 says. So "wrap behind a slot" has no slot to name.
2. **Fit is a count of the engine's functions carried or checked in the candidate's role.** The functions are default 2's, as `README.md` section 3 lists them. Carrying inside the base ranks above sitting beside it. *Cost* counts the contracts' meanings first, then low-level calls. Ties go to an open-source licence, then Python reach, then liveness. Licence comes first among the tie-breaks because the repository is public and Apache-2.0. It places Tessera above immudb, and TLA+ above P (equal on the rest; TLA+'s release is the later).
3. **A check counts as fit.** The scope asks for a recommendation on which tool carries the engine. U3 found that the load-bearing value lies in checking it, so verification aids are ranked with runtimes on the same count: a function checked counts as one carried. This puts TLA+ (with P as its alternate) and Hypothesis above CometBFT, which carries sequencing in part and a store at three contracts' meanings; the record says so after the table, and that CometBFT ranks first among the candidates that carry a part.
4. **Six rows, each with its alternates named in its entry.** The alternates are P, Apalache and Quint under TLA+ (P being TLA+'s alternative of the same shape, `state-machines.md`, For U6), DBOS under Temporal, and immudb and the eventsourcing library under Tessera. Each fills the same place on the same contracts, and separate rows would repeat one judgement. Tessera leads its row against the tie-break (eventsourcing is native Python; Tessera has no official Python reach) because only it bears on EV-3 and EV-5. Candidates left off get one sentence each with their reason.
5. **Temporal's role is the oracle's job only.** Its record also fits a move's machine on a workflow, but that is the C-B5.25 table python-statemachine already carries, and it needs receipts to pass the base's sequence (C-B5.27). Counting it would add no function the shortlist lacks.
6. **U7's two are ranks 1 and 2: TLA+ and Hypothesis.** With P folded into TLA+'s entry as its alternate, the top two are of different shapes, an exhaustive check and a sampling one inside the repository, and U7 stays bounded to them (R-4).
7. **U7 drives the fishery.** It has the move machine and receipts. The ticket desk is the fallback where a claim needs the ledger slot's rules, since the fishery's ledger slot is empty.
8. **The coincidence gap is named, not settled.** `discrete-event.md` (PythonPDEVS, Would change) and U2's trace leave open which batch takes an item at a time criterion's instant. Settling it would be contract text, which this package does not write. The recommendation names it as a new low-level call for the PM.
9. **The U13 line names every clause U13's text touches, not only the brief's four.** The brief names C-B2.6, C-B3.8, C-B5.4 and the switch names; the full list is from `git diff 7018aa5bb 4081dd6f8 -- notes/`. Section 5 maps each shortlisted claim to it: TLA+ also on C-B5.29 and C-B5.30; Hypothesis on E-2, E-12, C-B5.29 and C-B5.30; CometBFT on C-B5.29, C-B5.30, C-B5.33 to C-B5.36; Temporal and DBOS on C-B5.34, C-B5.36, C-B5.37 and Temporal on C-B5.16; python-statemachine on C-B5.16.
10. **The section 8 word in `evidence.md`'s gloss is not repeated.** The brief asks for every gloss gathered and for no section 8 word. The README describes that gloss, and the *DAO* entry uses the statutes' abbreviation without spelling it out. Both files are clean under the prose check.
11. **Size.** README 150 lines and recommendation 102, about 250 in all against the brief's 200. The gathered glosses are about a hundred list items, one per outside word across the five files; grouping them would make the alphabetical list harder to search.

## Left out, and why

- No outside page was opened. The brief allows confirming a fact the records rely on, and no claim here needed it beyond what the records cite with their dates.
- No new candidate was added: the brief draws candidates only from the five records.
- `notes/mission-3/research/README.md` is not edited, since `tests/scripts/test_research_record.py` checks it (D-4). That test passes on the branch.
- No proof: that is U7's work, under `proofs/`.
- `evidence.md`'s rows and tallies are cited, not changed. The three open points for him (EV-5, EV-8, EV-22) are restated as `evidence.md` states them.

## Checks

- `uv run --frozen ruff format --check` on both files: already formatted.
- `scripts/check_vocabulary.py --terms scripts/vocabulary-prose-terms.txt --base notes/mission-3/research/reuse`: no listed word in either file. Its three reports are `evidence.md`'s known lines (U5's trace, Words).
- The prose check as `scripts/check.sh` runs it: no listed word.
- `uv run --frozen pytest -q tests/scripts/test_research_record.py`: 199 passed.
- No local path in either file.

## Review round (PASS WITH FIXES)

Applied as one commit on `9975dc040`, committed Thu 31 Dec 2026, 18:22 (the commit's own time; `date` was not run for it). B1: P folded into TLA+'s entry, the shortlist renumbered to six, U7's two are ranks 1 and 2. B2: the simulation kernels named in the call and given a bullet in the reason (`discrete-event.md`'s findings 4 and 5 checked: the simulation's clock, and the test bench with the pool and batch closing as the most a kernel carries). B3: the admission bullet restated against C-B5.9 and C-B5.11. B4: the full U13 list, line 9 and section 5. N1 to N10 applied. E-7 and E-8 are added to the U13 list beyond the review's text, since the diff changes them too.

## Delta round (PASS WITH FIXES)

Thu 31 Dec 2026, 18:26 (`TZ=America/New_York date`), one commit on `d74d476d2`: nine wording fixes from the delta review. eventsourcing moved from the left-off line into Tessera's entry and section 5; the tie-break reason narrowed to Python reach; Hypothesis's U13 list adds E-7 and E-11; Fabric's and Canton's share of admission cited by contract; CometBFT's U13 point put as a question; the Raft and event-store cases in what would change it now keep the call as build; the DEVS kernels' facts cited to `discrete-event.md`'s summary table.

## Recheck after WP30-U13 merged

Thu 31 Dec 2026, 18:32 (`TZ=America/New_York date`). dev at `a002dd89d`, holding WP30-U13's merge `f94c67e92`, was merged into the branch as `dbb4eb104` (`git merge --no-ff`; no rebase or reset). The merged contracts are the text read earlier at `4081dd6f8`: `git diff 4081dd6f8 dbb4eb104` over the contracts and `sequencing.md` is empty. New Versions: C-B2 0.7, C-B3 0.10, C-B5 0.16, C-K7 0.4, C-P3 0.6; the others are unchanged. Read again in the merged text: C-B2.6, C-B2.8, C-B3.8, C-B5.16, C-B5.29, C-B5.30, C-B5.33 to C-B5.37, C-P3.5; E-2, E-6, E-7, E-8, E-11, E-12.

Neither the ranking nor the call changed: no claim moved a candidate's fit or its count of contracts' meanings or low-level calls.

| Claim | Result |
|---|---|
| Temporal and DBOS meet C-B2.6 | changed: still met, but no longer because byoo sets no bound. The custodian bounds the job, byoo enters cannot be determined at it, and a late result is held for no one; the workflow's timeouts stay the oracle's (C-B2.8). Entry 5 rewritten |
| Temporal and DBOS: C-B5.34, C-B5.36, C-B5.37 | held |
| Temporal: C-B5.16 (no base timeout; how it is held is phase 3's) | held |
| TLA+: C-B5.29, C-B5.30 (no index for a refusal at entry or at a held request's bound) | held; the specification must model the chain each such event joins |
| TLA+: C-B3.8, the chain-link property | held |
| TLA+: C-B5.35, C-P3.5, the switches | held, renamed *settle first* and *judge in order* |
| TLA+: the execute answer's timed property (C-B2.6, C-B5.34, C-B5.36) | changed: now stated: cannot be determined entered at the job's bound, held under the identity once it clears at its index, within the span; eventual holding is liveness under fair batch closing (C-B5.31) |
| Hypothesis: the execute answers rule | changed: the rules now include the job's bound and the cannot be determined entered at it |
| Hypothesis: its reference (E-2, E-6, E-7, E-11, E-12, C-B5.29, C-B5.30) | held, written against the merged text |
| CometBFT: C-B3.8 | held |
| CometBFT: C-B3.9, an anchor proven against a block hash | held, narrower: a case chain may end in a refusal's event no block carries, so such an anchor reaches only the last sequenced entry; the anchor stays the custodian's choice |
| CometBFT: C-B5.34, the cannot be determined at the bound | changed: answered. It is a signal that passes no entry check, so the application would submit it on its own clock, bypassing `CheckTx`. This is the writer's reading of C-B5.34 with `blockchain.md`'s mapping, and it adds no contract's meaning |
| CometBFT: C-B5.29, C-B5.30, C-B5.33, C-B5.36 | held |
| CometBFT: C-B5.35, its break | held |
| Tessera, immudb, eventsourcing: C-B3.8 | held |
| python-statemachine: C-B5.16 | held |
| C-B5.4 | no shortlisted claim rests on it |

Also updated: the basis line, the U13 line (now past tense), and `README.md`'s method line, which now notes the recheck. The survey records themselves are not edited: `event-sourcing-workflow.md`'s question 3 deferred this recheck to the recommendation, and section 5 holds it.
