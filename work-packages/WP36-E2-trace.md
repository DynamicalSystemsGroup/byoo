# WP36-E2: trace

The estimate from the move's update, the coupling slot and the playbook slot, through the node on the extended fishery (`work-packages/briefs/wp36-e2-brief.txt`, read from the main checkout where it is current, and `wp36-common.txt`). Worktree `../byoo-wt/WP36-E2`, branch `WP36-E2`, cut from `dev` at `2c85275a2`, after E1b's merge. The first time recorded from `date` was Fri 01 Jan 2027, 17:50:19.

## Read

`AGENTS.md`; the two briefs; `WP36-scope-of-work.md`; `WP36-decisions.md` (all rows); `notes/mission-3/closure/README.md`, `fishery/declaration.py`, `applied.py`, `README.md` and their tests; `WP36-E1b-trace.md`; `trades/g3-as-if-update.md`; WP37-F1's brief and `notes/mission-3/response-paths/synthesis.md` (the band coupling and the plays F1 needs); the harness, imported and not edited: `coverage/actors.py`, `drive.py`, `carrier.py` (head), `queries.py`, `game_app.py` (`Game`), `compare.py` (`serving`, `differs`); `spec/logical/oracles.py` (`questions_for`, `inputs`, `_fit`, `estimate`, `rule_holds`), `components.py` (`_posterior`, `_facts`, `ask`, `state_check`, `measure_inputs`, `rule_check`), `declarations.py` (`Coupling`, `Play`, `writes`, the playbook's and couplings' checks), `listing.py` (`_plays`), `functional/base.py` (`Questions`, `Ruling`, `Reply`); `tests/contract_examples/fishery.py`; contracts C-P6 (`parts.md`), C-K4 and C-K7 (`couplings.md`); the glossary's section 8. No private source was opened.

## Calls, each with its reason

1. **Files.** `fishery/slots.py` and `fishery/tests/test_slots.py`, new; the run pasted in `fishery/README.md`; the rows S6, S7, C-P6, C-K4 and C-K7 in `closure/README.md`, with the three cells that named E2 (S3, C-K3, several rules) and gap 6 brought up to date.
2. **E1b's run takes two optional arguments** (`applied.py`, 12 lines): `shaped`, a function from E1a's declaration to the run's, and `fills`, a fill's name to a function of the declaration and `spec/`'s fill. Reason: E2's games need a shaped declaration and a fill in `spec/`'s place, and WP37-F1 needs both by import without editing E1b's file. With neither given the run is E1b's; E1b's six tests pass after the change (the closure's 51 tests, 17:51:24 to 17:52:30).
3. **The estimate from the move's update (carried item 1).** `from_update` wraps `spec/`'s measure inputs: it keeps `spec/`'s questions and rebuilds the as-if values from `GameDeclaration.writes` over the case's observed state at the readings' time, the case moved by tau, as `_posterior` applies the update. This is T1's pick D on the application only. An update over an unknown fact is not called and each written fact takes its mark (C-P2.6, T1's proposed C-K3.6 text); a move whose writes cannot be had keeps `spec/`'s questions, since the state check refuses it, so no client input raises (WP35's crash rule). After the review it overlays `spec/`'s own as-if values with the writes, so no private helper of `spec/` is used.
4. **The potential run's binding.** E1a's rules, with `stock_guard` bound to the restock beside `recovery`, so one action shows a directional rule and the fourth form judged on one estimate. The outside changes ride on assessments, since a change on a write's own call makes it stale. The two refused lines come last, so that only the harvest's stock reading carries the restock the node refused.
5. **Couplings.** `spec/` holds the slot, so the coupled game is `spec/` alone on both sides, and no line should differ. The two stubs answer by the facts they are given, so one run shows each answer: a floor watch under a new SHOULD guard on the harvest (true from 24, false from 22, a raise below), and a quota watch answering the harvest's MUST guard on the quota (a malformed answer when the catch meets the quota exactly, a planted fault). The floor watch records what it is given (C-K7.1, C-K7.7). The game's lines show each warning of an admitted move, since WP33's columns show none. The thresholds are a stub's, not a band: WP37-F1 builds its band coupling with `couple`.
6. **Playbooks.** `spec/`'s `Play` and the listing's `_plays` hold the slot; six plays over three roles and two stages, two at one address, three saying whether they worked. The listing runs in WP35-M7d's form through `ListingApp`, as E1b's does.
7. **Statuses (R-2), judged clause by clause.** S6 and C-P6 read working: their run-time clauses are through the node; their refusals are at assembly, which runs in process, by `spec/`'s own checks. S7 and C-K7 read working in part, naming the clauses not run. C-K4 reads as the brief words it, stand-in for G1, with its clauses not run named. Counts move from 3/16/1/3/18 to 5/18/1/4/13 of 41.
8. **Not done, reported to the PM.** C-K7.3 (an unknown fact given as cannot be determined), C-K7.2's cannot be determined, the remaining failure cases of C-K7.5, a coupling's answer at a listing's row (C-B5.4) and C-K7.8; C-K4.5's count of oracle calls and C-K4.6 across two actors; gap 8, the potentials' executable form in `tests/contract_examples/test_contract_potentials.py` (PC2's two strict expected failures), which is `tests/` and untouched, and gap 7: each needs a `spec/` change, a phase 4 input, and its closure side is the Fourth-form rules row (gap 8 also the Several rules per action row and the potential run); S10 and C-B2 stay with E3. No new gap was found, and no past trade is reopened beyond T1's G-3, whose pick this unit follows.

## Checks

Tests, pasted in `fishery/README.md`: the run of 17:55:17 to 17:55:43, exit status 0 (potential 7 calls, 2 differ, both the rules'; coupled 7 calls, 0 differ; plays 3 calls, 0 differ, 13 rows, 11 the known `spec/` gap); `test_slots.py -v`, 17:55:43 to 17:56:11, `7 passed in 26.60s`. The closure's tests, 51 passed (17:51:24 to 17:52:30). The nodes of this unit were started and stopped by `compare.serving`, by their own PIDs; after each run the only CometBFT process left was another unit's (parent `response-paths/fishery/path_b.py`), which was not touched.

```text
$ uv run --frozen ruff format --check notes/mission-3/closure
14 files already formatted
$ uv run --frozen ruff check --no-force-exclude notes/mission-3/closure
All checks passed!
$ uv run --frozen python scripts/check_vocabulary.py --terms scripts/vocabulary-prose-terms.txt --base notes/mission-3/closure
vocabulary: no listed word in notes/mission-3/closure (13 terms, 0 allowed hits)
$ uv run --frozen pytest tests/scripts/test_no_local_paths.py -q
2 passed in 1.29s
```
