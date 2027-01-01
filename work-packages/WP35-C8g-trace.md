# WP35-C8g: trace of the trade on the bound of the base's call into a game's code

The unit writes `notes/mission-3/research/mitigations/c8g-game-call-bound.md` and this trace, nothing else (R-8). It works under `work-packages/WP35-scope-of-work.md` (D-5; R-6, R-8, R-12), the briefs `work-packages/briefs/wp35-common.txt` and `wp35-c8g-brief.txt`, the ACE's call of Fri 01 Jan 2027, 14:25 (`WP35-decisions.md`) and the standing rule of `MISSION-3-decisions.md`, 02:22, in the worktree `WP35-C8g`, cut from dev at `8c229c177`. Research only: no code kept, no node run, no binary fetched. Started Fri 01 Jan 2027 before 14:33 (the first `date` read, 14:32:59); the page written from 14:33 (`TZ=America/New_York date`).

## What was read

- `AGENTS.md`; both briefs; `WP35-scope-of-work.md` whole; `WP35-decisions.md`, rows 127 to 133 (C8d to C8g); `MISSION-3-decisions.md`, rows of 31 Dec 2026 at 12:58 (8.3), 17:16 (3) and 19:33.
- C8e's reproduction: `matrix-c8e.md` at `1afa04fe7` on WP35-C8d, by `git show`; `tests/contract_examples/stock_gauging.py` (`carried` and its three callers).
- The contracts: C-B5's interface, C-B5.4, C-B5.7, C-B5.9, C-B5.16, C-B5.20, C-B5.33 to C-B5.35 and Refusals (`adapter.md`); C-B2's interface, C-B2.5, C-B2.6 (`bindings.md`); C-P1.9, C-P2.5, C-P2.6, C-P4.7 to C-P4.13 (`parts.md`); C-K7's interface, C-K7.2, C-K7.5 (`couplings.md`).
- `notes/mission-3/research/mitigations/time.md` (the estimate recorded in the block); `replay.md`, its sources table; `notes/mission-3/design/trade-studies/metrics.md` and `image.md` (the form; one image per game, bases pinned by digest); `notes/mission-3/research/sequencing/study-6-4.md` (the form); `tests/scripts/trade_study_checks.py`; `spec/logical/components.py` (where a raise becomes a code failure); the glossary, section 8, by eye.
- Public sources, each read on Fri 01 Jan 2027 before 14:33 (the first `date` read of the unit, 14:32:59), by WebFetch, with no sign-in:
  - CometBFT v0.38.17: [`spec/abci/abci++_app_requirements.md`](https://github.com/cometbft/cometbft/blob/v0.38.17/spec/abci/abci++_app_requirements.md) (Requirements 1, 4, 5, 11, 12); [`consensus/replay.go`](https://github.com/cometbft/cometbft/blob/v0.38.17/consensus/replay.go) (`HandshakeWithContext`, `replayBlocks`).
  - [Ethereum, gas and fees](https://ethereum.org/en/developers/docs/gas/); [CosmWasm `docs/GAS.md` at v1.5.0](https://github.com/CosmWasm/cosmwasm/blob/v1.5.0/docs/GAS.md); [Wasmtime `Config`](https://docs.wasmtime.dev/api/wasmtime/struct.Config.html) (`consume_fuel`, `epoch_interruption`); [starlark-go `eval.go`](https://raw.githubusercontent.com/google/starlark-go/master/starlark/eval.go) (`SetMaxExecutionSteps`); [Python `sys.monitoring`](https://docs.python.org/3/library/sys.monitoring.html); [Erlang/OTP supervisor principles](https://www.erlang.org/doc/system/sup_princ.html).
  - Tried and not used: CosmWasm's `docs/GAS.md` on `main` (a stub pointing to a documentation site that now redirects and then gives 404); starlark-go's pkg.go.dev page (the `Thread` methods' text was past the fetched part; the source was read instead).
- No private source was opened, and no read-only clone was read.

## The probe (scratch, not kept)

A meter over `sys.monitoring`'s `JUMP` and `CALL` events under tool id 3, raising at a budget, run with `uv run --frozen python -I` on CPython 3.12.12 from the scratchpad, reading nothing of the repository, before 14:33. Output:

```text
((0.9509900498999999, 1.3848741603916968), 12)
((0.9509900498999999, 1.3848741603916968), 12)
exhausted 0.026
(15849626, 3) 4.509
(4999999950000000, 3) 1.869
overhead x 3.4
```

The lines: `carried` over 5 steps, twice, with its count; `carried` over `10**400` steps at a budget of 100,000, with seconds; `pow(3, 10**7).bit_length()` and `sum(range(10**8))` at the same budget, with their counts and seconds; the metered loop's time over the bare one's at `10**6` steps. The first run raised out of the meter's own `except`: the handler's jumps fired the callback again. Switching the events off before raising fixed it; the page names it for phase 4.

## Calls (the writer's, as defaults)

1. **Six options.** The brief's four (A to D) and two from the prior art: E, the proposer's recorded verdict, which is the time page's pattern for the estimate (G-9) carried to game code; F, a metered sandbox (Wasmtime fuel, Starlark steps). Moving heavy work into an oracle is named and not scored: it is how a game meets a bound, not how the base enforces one.
2. **Weights.** Agreement 0.25, since a split verdict forks or halts a chain and nothing else repairs it; liveness 0.20, the gap itself; the ruling's form and typed outcomes 0.15 each; coverage 0.10, the residue being rarer than a loop and halted by B's watchdog; thinness 0.15, since a binary is his. Reasons in the page.
3. **B and F's agreement cells both 5.** Each rests on a pinned image (the interpreter or the Wasm module and its runtime); neither is more pinned than the other, so they score alike.
4. **The pick, at the contract's level.** A deterministic step bound per call, the meter physical, as the ACE's call of 14:37 states it. The writer scored B 4.30 over F 4.25; the review's probe showed B's count depends on the process's history, so B's agreement cell is 4 and F leads the meter, 4.25 to 4.05 (F 64.6% of the weight draws). The meter is phase 4's trade: B needs no allowance, F's binary is his.
5. **His ruling, synthesised.** AGENTS.md keeps his words verbatim to inputs and approval records, so the page states his bound ruling of 12:58 (8.3) and 17:16 (3) in its own terms, citing `MISSION-3-decisions.md`'s rows, and quotes only C-B2.6's contract text.
6. **A contract change, drafted.** The pick adds a bound no clause has, a reading of cannot be determined and a finding at assembly, so it changes meaning. The text is one new clause, C-B5.38, with its test form and a Refusals line, marked for him as one addendum to the design candidate (R-15). No contract file is edited.
7. **The image study is S13.** The first draft named it S6; corrected before the checks.

## Standing rule (02:22)

- **(1) A new gap: a coupling's answer on CometBFT.** C-K7.5 reads a timed-out coupling as cannot be determined, a wall-clock verdict, and couplings are called at the state check inside `FinalizeBlock`; the time page records only the estimate's oracle answer. Alternatives named in the page's finding 1 ((a) record it in the block, (b) bound in-process couplings by the new count, (c) as today). Reported to the PM for a unit of its own, since a coupling is an oracle in a slot and not this trade's.
- **(2) A past trade.** S13 (the image) fixes one image per game with bases pinned by digest; B's agreement rests on it. Named for its record, no flip.
- **(3)** The proposed C-B5.38 changes a contract's meaning: his (R-15), as the page marks it. No binary was fetched.

## Checks

Run in the worktree at 14:35 (`TZ=America/New_York date`: 14:35:31 before the tests), after `git add` of the two files; output below. No Python is added, so `ruff check` has nothing to check.

```text
$ uv run --frozen python -I <scratch>/chk.py .    (number_problems and form_problems on the page)
number []
form []
$ uv run --frozen pytest -q tests/scripts/test_trade_studies.py tests/scripts/test_trade_study_numbers.py tests/scripts/test_record_pointers.py tests/scripts/test_research_record.py tests/scripts/test_no_local_paths.py
335 passed in 36.31s
$ uv run --frozen ruff format --check notes/mission-3/research/mitigations work-packages/WP35-C8g-trace.md
30 files already formatted
$ uv run --frozen python scripts/check_vocabulary.py --terms scripts/vocabulary-prose-terms.txt --base notes/mission-3/research/mitigations
vocabulary: no listed word in notes/mission-3/research/mitigations (13 terms, 0 allowed hits)
```

The trace was also read by eye against the glossary's section 8.
