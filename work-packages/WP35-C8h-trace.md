# WP35-C8h: trace of the trade on a coupling's answer on CometBFT

The unit writes `notes/mission-3/research/mitigations/c8h-coupling-answer.md` and this trace, nothing else (R-8). It works under `work-packages/WP35-scope-of-work.md` (D-5; R-6, R-8, R-12), the briefs `work-packages/briefs/wp35-common.txt` and `wp35-c8h-brief.txt`, C8g's finding 1 and the PM's row of Fri 01 Jan 2027, 14:37 (`WP35-decisions.md`), and the standing rule of `MISSION-3-decisions.md`, 02:22, (1), in the worktree `WP35-C8h`, cut from dev at `5d0caffe2`. Research only: no code, no node run, no binary fetched. Started Fri 01 Jan 2027 (the first `date` read, 14:39:16); the page written from 14:43 (`TZ=America/New_York date`).

## What was read

- `AGENTS.md`; both briefs; `WP35-scope-of-work.md` whole; `WP35-decisions.md`, rows 127 to 134 (C8d to C8g); `MISSION-3-decisions.md`, rows of 31 Dec 2026 at 09:51, 12:58 (8.3), 15:47, 17:16 and 19:33, and of 1 Jan 2027 at 02:08, 02:09 and 02:22; `WP28-decisions.md`, the row of 31 Dec 2026 at 08:17 (6.7 (b)).
- C8g's page and trace at `e11571e4c` on WP35-C8g, by `git show`; after review, its page at `263f90618` (as reviewed) and the ACE's call on its meter (`WP35-decisions.md`, Fri 01 Jan 2027, 14:46): a deterministic step bound per call, meter physical, with no default meter; the meter is phase 4's trade, which an adopted sandbox (F, whose binary needs his allowance) leads, and B's standard-library count re-enters only if its count is shown the same fresh and warm.
- The contracts: C-K7 whole and C-K2.3 (`couplings.md`); C-B2.5, C-B2.6 (`bindings.md`); C-B5.4, C-B5.7, C-B5.10, C-B5.23, C-B5.33 to C-B5.35 (`adapter.md`); C-P4.1 to C-P4.13 (`parts.md`).
- `notes/mission-3/research/mitigations/time.md` whole; `profile.md`, its headings and PC1; the coverage harness's `matrix-C4a.md`, `sequences/coupled_gate.py` (its docstring) and `queries.py` (its docstring); `spec/logical/components.py::ask`; `spec/functional/base.py` (`CANNOT_SAY`); `notes/mission-3/design/trade-studies/coupling-slot.md`, its alternatives, criteria and recommendation; `tests/scripts/trade_study_checks.py` (the form and the number checks); the glossary, section 8, by eye.
- Public sources, each read on Fri 01 Jan 2027 between 14:39 and 14:43, by WebFetch, with no sign-in:
  - CometBFT v0.38.17: [`spec/abci/abci++_methods.md`](https://github.com/cometbft/cometbft/blob/v0.38.17/spec/abci/abci++_methods.md); [`spec/abci/abci++_app_requirements.md`](https://github.com/cometbft/cometbft/blob/v0.38.17/spec/abci/abci++_app_requirements.md) (Requirements 6 to 12); [`consensus/replay.go`](https://github.com/cometbft/cometbft/blob/v0.38.17/consensus/replay.go).
  - Connect: [`abci/ve/README.md`](https://github.com/skip-mev/connect/blob/main/abci/ve/README.md); [`abci/proposals/README.md`](https://github.com/skip-mev/connect/blob/main/abci/proposals/README.md).
  - [Cosmos SDK v0.53, vote extensions](https://docs.cosmos.network/sdk/v0.53/build/abci/vote-extensions); [BandChain, data scripts](https://docs.bandchain.org/develop/custom-scripts/data-script/introduction).
  - Tried and not used: the Cosmos SDK's `main` page for vote extensions (404); BandChain's introduction and data-source pages (no request lifecycle); `bandprotocol/chain`'s `x/oracle/README.md` on `master` (404).
- No private source was opened, and no read-only clone was read.

## The PM's messages during the unit

1. The ACE confirmed the unit with options (a) to (c) and any the prior art adds; any contract text joins C8g's C-B5.38 as one addendum item; C8g's pick is named "a deterministic step bound per call, meter physical". Followed: the page adds no text (the pick changes no meaning) and names C8g's pick that way.
2. From C8g's review: the gap is any coupling answer read in `FinalizeBlock` and not recorded, the timeout one case of it; and a standard-library `sys.monitoring` count varies with the process's history, so option B leans on a physical meter. Followed: the Question is framed that way, finding 1 records it, and B's and F's alternatives and cells lean on the physical meter. No cell's number changed.

3. The fresh review's fixes, in a second commit: C8g's meter as reviewed (`263f90618`; the ACE's call, 14:46); the record carries the facts given and `ProcessProposal` checks them; the budget cuts whole batches; finding 2 is not new (`oracle.md`); C-B2.6's reading for a coupling stated, with an optional clarification for the addendum that changes no meaning. No score changed.

## Calls (the writer's, as defaults)

1. **Six options.** The brief's four ((a) to (d) as A to D) and two from the prior art: E, the answer entering as a signal, from BandChain's reports and C-B2.6's execute; F, couplings narrowed to code the image fixes, the consensus-first reading of C8g's bound.
2. **Criteria.** Agreement 0.25 (the gap); the slot as ruled 0.20 (his 6.7 (b), and C-K7's Interface: what answers free and hidden, the base composing nothing); the bound's form and types 0.15; facts at the index 0.15; liveness and delay 0.10, since every option but D ends each call at a bound; thinness 0.15, since a contract change or binary is his. Reasons in the page.
3. **B's and F's agreement cells stay 4.** Each agrees only for code the image fixes under a physical meter; the remote half of B is recorded as A. The PM's second message adds a condition already named as their "not 5".
4. **The pick, A, by 1.00.** Robust: no flip on the four heaviest weights; only liveness above 0.429 (F) or thinness above 0.595 (D) moves it; no cell shift or pair closes the lead.
5. **No change of meaning.** The contracts fix that the act's state check calls the coupling at its index, and never in which process; A is the time page's reading of C-B2.6 for the estimate, which proposed no text. So nothing joins the addendum with C8g's C-B5.38, whose last sentence stands.
6. **His words are synthesized**, per `AGENTS.md`, citing each ruling's row; only contract text is quoted.

## Standing rule (02:22)

- **(1) No new gap:** `spec/` builds no wait at C-B2.6's bound for a coupling (`ask` relies on what answers raising `TimeoutError`), nor for any awaiting call, which is already recorded in `oracle.md` as a `spec/` gap for phase 4; the page's finding 2, retitled (not new). Phase 4's item 2 builds the wait. No contract change follows.
- **(2) Past trades.** C8g: no flip; its line between game code and couplings is borne out. The time page's option (c): extended to couplings, not re-traded. S7: no cell moves.
- **(3)** No contract-meaning change is proposed, and no binary was fetched.

## Checks

Run in the worktree after `git add` of the two files; output below. No Python is added, so `ruff check` has nothing to check.

Run at 14:46 (`TZ=America/New_York date`: 14:46:36 before the tests).

```text
$ uv run --frozen python -I <scratch>/rob.py . <the page>    (number_problems and form_problems on the page)
number []
form []
$ uv run --frozen pytest -q tests/scripts/test_trade_studies.py tests/scripts/test_trade_study_numbers.py tests/scripts/test_record_pointers.py tests/scripts/test_research_record.py tests/scripts/test_no_local_paths.py
335 passed in 28.99s
$ uv run --frozen ruff format --check notes/mission-3/research/mitigations work-packages/WP35-C8h-trace.md
30 files already formatted
$ uv run --frozen python scripts/check_vocabulary.py --terms scripts/vocabulary-prose-terms.txt --allow scripts/vocabulary-prose-allow.txt
vocabulary: no listed word in spec, tests, notes/mission-2/architecture/contracts, notes/mission-3, notes/directions (13 terms, 43 allowed hits)
$ uv run --frozen python scripts/check_vocabulary.py --terms scripts/vocabulary-prose-terms.txt --base notes/mission-3/research/mitigations
vocabulary: no listed word in notes/mission-3/research/mitigations (13 terms, 0 allowed hits)
```

With `--allow` and `--base` together the check reports every allow entry outside the base as stale, so each was run alone. Over `work-packages` the check lists older records' words, none in this trace. The page and trace were also read by eye against the glossary's section 8.

Rerun after the review's fixes, at 14:56 (`TZ=America/New_York date`: 14:56:43), after `git add`: `number []`, `form []`; the five test files, 335 passed in 25.48s; `ruff format --check`, 30 files already formatted; the vocabulary check, no listed word (13 terms, 43 allowed hits; over the mitigations folder, 0 allowed hits).
