# WP35-M7c trace: entries at a receipt and at entry (C6's second and third findings); F-4's evidence

Unit M7c of WP35 (`work-packages/briefs/wp35-m7c-brief.txt`). Branch `WP35-M7c`, cut from `WP35-C6b` at `9db033395`, in its own worktree. Times from `TZ=America/New_York date`. No private source opened; no command run inside a reference clone.

## Read

- `AGENTS.md` (Rules); the briefs `wp35-common.txt`, `wp35-c-common.txt`, `wp35-m7c-brief.txt`; `WP35-scope-of-work.md` whole; `WP35-decisions.md`, all rows; `MISSION-3-decisions.md`, 02:22.
- C6's `coverage/matrix-c6.md`, `c6.py`, `game_app.py`, `sequences/gating.py`, `tests/test_c6.py`; WP33's `app/fishery_app.py`, `app/worker_app.py`, `app/worker.py`, `compare.py`; `findings.md` (F-1 to F-12).
- `spec/functional/base.py` (`settle`, `Ruling`, `Refusal`, `repeat_events`, `entry`, the decision), `spec/logical/components.py` (`intake`, `raise_events`, `ledger_rules`), `tests/support/world.py` (`Actuator`), `tests/contract_examples/tender.py` and `stock_gauging.py`.
- Contracts: C-B5.2, C-B5.6, C-B5.7, C-B5.11, C-B5.14 to C-B5.16, C-B5.25 to C-B5.37 (`adapter.md`); C-B1.14, C-B1.15, C-B3's bundle, C-B3.1, C-B3.2, C-B3.8, C-B3.18 (`bindings.md`); C-P1.9, C-P1.10, C-P4.4 (`parts.md`); C-K5, C-K6 (`couplings.md`).
- M3's `refusals.md`, M7a's `credentials.md` (by reference), the packet's H12 (`whole-design-review.md`); `sequencing.md` section 9, item 1; `notes/mission-2/functional/spec.md`, Proposition 3; C3b's `matrix-c3b.md` at `df0682751` (`git show`; branch `WP35-C3b`, not on this branch).
- Public sources, each read on Fri 01 Jan 2027 before 04:37: the CometBFT v0.38.17 ABCI++ methods (`CheckTx`); Cosmos SDK errors v1.0.1 `errors/abci.go` (and `types/errors/abci.go` at v0.50.13); IBC ICS-004; ibc-go v8.5.2 `04-channel/keeper/events.go`; Azure Architecture Center, Saga pattern. Links in `entries.md`, section 2.

## Calls (low-level, each a revisable default)

1. **One new page, `mitigations/entries.md`, for both findings**, each with its own heading; they share a source (C6's run) and the question of what is recorded or named. F-4's evidence goes on F-4's page (`refusals.md`, new section 8), keeping sections 1 to 7 and its table as written (02:22 (2)).
2. **The settled write: option (c)**, the events raised at the receipt's index (4.70 against 3.20 next). No contract's meaning changes: C-P1.10, C-K6.6, C-K5.5 and C-B3.8 already ask for it; the departure is `spec/`'s `settle`.
3. **A stale settlement** raises the decision event again, marked settled, after the precedent of `repeat_events`' marked decision; a game logging decisions sees the move's final state.
4. **The settled move's facts** (the move update's change) are specified in the page (taken at the send, written at settlement); the proof's game declares no move update, so the proof does not reach it, which the page says.
5. **CheckTx: option (b)**, the SDK's triple in ABCI's fields (4.90 against 4.55 next). A harness defect of WP33's; the two-line edit is reported to the PM, not made (brief, rule 2).
6. **G-E1**, a new gap (whose actor and roles the settled entries carry), traded: (i), kept with the queued move, for his sight beside H12.
7. **F-4's evidence:** F-4's smallest change stands; M5's clock item does not remove it as designed; three places rest on "$n$ up to renumbering" and two are outside this unit's folder (`sequencing.md`, Proposition 3), reported to the PM for reopening. No table rescored.
8. **The proof subclasses C6's applications** (`Entries`, `Naming`) and imports WP33's worker's `act` for the runs without a node; nothing of C6's or WP33's is edited.

## Runs

- Test first: `entries_test.py` written, run, failed at collection (`ModuleNotFoundError: No module named 'entries_app'`).
- The four tests without a node: first run 1 failed (the offline run had no worker acting, so the close's guard refused); `offline` then acts through WP33's worker in line; 4 passed.
- The node run, Fri 01 Jan 2027, 04:40:06 to 04:40:25: 1 passed.
- The whole file, 04:43:59 to 04:44:19: 5 passed in 18.63s. The proof's own run, 04:44:19 to 04:44:37, exit status 0, pasted whole in `entries.md`, section 5 (the paste compared with `diff` against the run's output: identical).
- After `ruff format` (layout and two comments only), the whole file again, 04:45:24 to 04:45:43:

```text
.....                                                                    [100%]
5 passed in 18.41s
```

Each node: the cached CometBFT v0.38.17, 127.0.0.1, one validator, started and stopped by its own PID (`compare.started`).

## Checks

- `uv run --frozen ruff format --check notes/mission-3/research/mitigations/`: 23 files already formatted.
- `uv run --frozen ruff check --no-force-exclude notes/mission-3/research/mitigations/`: All checks passed!
- `uv run --frozen python scripts/check_vocabulary.py --terms scripts/vocabulary-prose-terms.txt --base notes/mission-3/research/mitigations`: no listed word (13 terms, 0 allowed hits). With `--allow scripts/vocabulary-prose-allow.txt` over the default tree: no listed word (13 terms, 43 allowed hits). Section 8 read by eye: one "score" reworded.
- `uv run --frozen pytest tests/scripts/test_no_local_paths.py tests/scripts/test_research_record.py -q`: 201 passed.
- `git diff --exit-code 9db033395 -- notes/mission-2 spec tests scripts docs/vocabulary pyproject.toml uv.lock`: empty (R-8).

## Review fixes (PM15's fresh review, Fri 01 Jan 2027, 04:49)

(1) G-E1 (i) marked a possible change of C-B5.2's meaning, with one proposed sentence for his review (R-15); section 6 reads "except as section 7 asks". (2) Section 3: settled entries carry the last resolution's $n$, F-4's renumbering again, pointing to `refusals.md` section 8. (3) `refusals.md` section 8, Proposition 3: "no move update reads the index" narrows the claim (C-P1.9 permits such updates), so it is his; the renumbering comparison narrows nothing. Checks rerun: ruff format (24 files already formatted), vocabulary with `--base` and with `--allow` (no listed word), `test_research_record` and `test_no_local_paths` (201 passed).
