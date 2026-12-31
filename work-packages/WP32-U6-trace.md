# WP32-U6: trace of the shortlist, the recommendation and the record's README

The unit writes `notes/mission-3/research/reuse/README.md` (D-1's README) and `notes/mission-3/research/reuse/recommendation.md` (D-2) under the WP32 scope, approved by the ACE (`WP32-decisions.md`, Thu 31 Dec 2026, 17:26), and its brief, `work-packages/briefs/wp32-u6-brief.txt` (PM14, committed at `fc117e1ed`, read from the main checkout). Worked in the worktree `WP32-U6`, cut from dev at `50469cdf6`, from Thu 31 Dec 2026, 18:09, to 18:13 (`TZ=America/New_York date`). No private source was opened, no local clone was read, and no outside page was fetched: every claim is drawn from the five records and the repository.

## What was read

- `AGENTS.md`; the scope (G2, D-1, D-2, R-1, R-2, R-5, R-7, defaults 2, 3 and 5); `work-packages/briefs/wp32-common.txt`.
- The five records in full, as merged at `d5ad313b3`: `blockchain.md`, `discrete-event.md`, `state-machines.md`, `event-sourcing-workflow.md`, `evidence.md`. Their traces, `WP32-U1-trace.md` to `WP32-U5-trace.md`, in full.
- `notes/mission-3/research/sequencing/README.md`, for the README's form (what it is, an index, words glossed once).
- `MISSION-3-decisions.md`, 17:16, 17:17 and 17:21; `WP30-decisions.md`, 17:16 and 17:41; `WP32-decisions.md`, 17:26; the board's rows for WP30-U13 and WP32-U6.
- The contracts at `50469cdf6`, their Version lines: C-B1 0.7, C-B2 0.6, C-B3 0.8, C-B4 0.1, C-B5 0.14, C-P1 0.7, C-P2 0.8, C-P3 0.5, C-P4 0.6, C-P5 0.2, C-P6 0.1, C-K1 0.2 to C-K7 0.3. Read in full: C-B2.6, C-B3.8, C-B3.9, C-B3.17, C-B5.4, C-B5.23, C-P4.6. `git diff --stat 4c7f8d7e6 50469cdf6` over the contracts, `sequencing.md` and `spec/` is empty, so the records' basis still holds on this dev.
- WP30-U13's text at `4081dd6f8` (branch `ci/WP30-U13`, not on dev), read by `git diff` and nothing else: it touches C-B2.6, C-B3.8, C-B3.18, C-B5.3, C-B5.4, C-B5.7, C-B5.16, C-B5.22, C-B5.29, C-B5.30, C-B5.33 to C-B5.37 and C-P3.5, and lists the switch names in C-B3's and C-P3's revision lines. Read to name which shortlisted claims rest on it. It is not cited as contract text.
- The docstrings of `tests/contract_examples/fishery.py` and `tests/logical/test_logical_roles_metric_ledger.py`, for default 3.
- `docs/vocabulary/glossary.md`, sections 4, 6 and 8 (*hookup*, *oracle*, *slot*, *binding*, *rig*, *verification*, the words to avoid); `scripts/vocabulary-prose-terms.txt`; `scripts/check.sh`.

## Judgement calls (the writer's, preferred defaults under 17:17)

1. **The call is build, not wrap.** Every tool that meets the contracts as they stand sits outside the engine (a store behind the custodian's pipeline, C-B3.17; a job behind an oracle, C-B2.8) or checks it. Those placements are the custodian's provisioning, so byoo adopts nothing in them. Inside the engine, no slot takes it: the engine is the base's machinery, as `discrete-event.md` finding 6 says. So "wrap behind a slot" has no slot to name.
2. **Fit is a count of the engine's functions carried or checked in the candidate's role.** The functions are default 2's, as `README.md` section 3 lists them. Carrying inside the base ranks above sitting beside it. *Cost* counts the contracts' meanings first, then low-level calls. Ties go to an open-source licence, then Python reach, then liveness. Licence comes first among the tie-breaks because the repository is public and Apache-2.0. It places Tessera above immudb, and TLA+ above P (equal on the rest; TLA+'s release is the later).
3. **A check counts as fit.** The scope asks for a recommendation on which tool carries the engine. U3 found that the load-bearing value lies in checking it, so verification aids are ranked with runtimes on the same count. This puts TLA+ and P above CometBFT, which carries sequencing in part and a store (two functions) at three contracts' meanings.
4. **Seven rows, each with its alternates named in its entry.** The alternates are Apalache and Quint under TLA+, DBOS under Temporal, and immudb under Tessera. Each fills the same place on the same contracts, and separate rows would repeat one judgement. Candidates left off get one sentence each with their reason.
5. **Temporal's role is the oracle's job only.** Its record also fits a move's machine on a workflow, but that is the C-B5.25 table python-statemachine already carries, and it needs receipts to pass the base's sequence (C-B5.27). Counting it would add no function the shortlist lacks.
6. **U7's two are ranks 1 and 3, not 1 and 2.** P is TLA+'s alternative of the same shape (`state-machines.md`, For U6), so a second proof of that shape would add little. Hypothesis runs in the repository's own language with `uv run --with`.
7. **U7 drives the fishery.** It has the move machine and receipts. The ticket desk is the fallback where a claim needs the ledger slot's rules, since the fishery's ledger slot is empty.
8. **The coincidence gap is named, not settled.** `discrete-event.md` (PythonPDEVS, Would change) and U2's trace leave open which batch takes an item at a time criterion's instant. Settling it would be contract text, which this package does not write. The recommendation names it as a new low-level call for the PM.
9. **The U13 line names more clauses than the brief lists.** The brief names C-B2.6, C-B3.8, C-B5.4 and the switch names. U13's text at `4081dd6f8` also changes C-B5.29, C-B5.30, C-B5.33, C-B5.34 and C-B5.36, on which CometBFT's *Meets* rest. The recheck after U13 merges needs that list, so the record carries it.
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
