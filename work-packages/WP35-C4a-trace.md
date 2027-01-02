# WP35-C4a: trace

C4's first half, couplings and estimates, in `notes/mission-3/research/reuse/roundtrip/coverage/`, on branch WP35-C4 from dev at `3826256a6` (C4's brief as corrected by PM15). Briefs: `work-packages/briefs/wp35-common.txt`, `wp35-c-common.txt` and `wp35-c4-brief.txt`. No private source was opened, and no reference clone was run.

## What was read

- `AGENTS.md`; `work-packages/WP35-scope-of-work.md`, whole; `WP35-decisions.md`, every row; `MISSION-3-decisions.md`, Fri 01 Jan 2027, 02:08, 02:09 and 02:22; glossary section 8.
- C1's `coverage/README.md`, `drive.py`, `game_app.py`, `sequences/fishery.py`, `matrix-c1.md` and `tests/`; WP33's `compare.py` and `app/fishery_app.py`.
- `tests/contract_examples/test_contract_couplings.py` and `test_contract_potentials.py`, read, not imported; `tests/support/harness.py` and `world.py`; `spec/logical/components.py` (`oracle_calls`, `ask`, `state_check`, `measure_inputs`, `metric_evaluation`, `rule_check`), `spec/functional/base.py` (`measured`, `supplied`, `Reply`).
- The clauses C-K7.1 to C-K7.8, C-K4.1 to C-K4.9, C-K2.3, C-P2.5, C-P2.6, C-P3.5, C-P3.6, C-B2.4 to C-B2.6, C-B5.9 to C-B5.11, C-B5.24 and C-B5.35, in `notes/mission-2/architecture/contracts/`.
- M6's `mitigations/fourth-form.md`'s proof, `proofs/fourth_app.py` and `fourth_test.py`, for C4b.

## Calls, with their reasons

1. **Split C4 into C4a and C4b** (the brief's rule). C4a is 586 lines with its trace; C4b (the rules over the potentials: C-P3.5, C-P3.8, C-K4.3, C-K4.7, and the fourth form on M6's application) was sized at about 260 more, so C4 whole would pass 600. C4b waits on the PM's word.
2. **Two games, each a sequence module.** `coupled_gate.py` is the coupling test's game, with `arrive` (to put the case at its stage) and `note` (guarded by nothing; it carries an outside change to the facts the next call reads, since the emulated actuator applies an outside change after the checks read). `potentials.py` is the potentials test's game, with `start`, `set` (no rule) and `inform` (inform only). The test's stubs become what answers from the facts alone: the plan answers by the pressure it is given, and each measure is its variable's value, raising at 66 and timing out at 77. So one sequence reaches every answer and failure type without a stub that counts calls, which could not cross the node.
3. **The last column shows what WP33's columns hide.** WP33's outcome has no warnings, no refusal kinds on screen and no reasons. Each game's reading gives the kinds, short, then `~` and four hex digits of the SHA-256 of the reasons; the potentials game adds the estimate's change. The whole outcome is compared, so a reason that differed would make its line differ; `spec/`'s reasons are listed in the fragment. This needs no edit to the harness: the reading is the `Game`'s.
4. **Assembly clauses are cannot run.** C-K7.4, C-K7.7 and C-K7.8 are properties of assembly or of the wiring; a declaration refused at assembly builds no game, so no call reaches the node. The contract tests hold them. No design gap follows: they are checked before any engine is involved.
5. **No new gap; no past trade touched.** Every line of both runs is the same. One shared behaviour is noted in the fragment, not as a finding: under inform only a failed estimate warns, the move writes 66, and the next estimate's belief fails on it.

## Runs and checks

`coupled_gate.slot`, 04:20:42 to 04:21:16: 23 calls, 0 differ, exit status 0. `potentials.estimates`, 04:21:16 to 04:21:30: 12 calls, 0 differ, exit status 0. Both pasted whole in `coverage/matrix-C4a.md`. The checks, Fri 01 Jan 2027, 04:22:

```text
$ uv run --frozen --with grpcio-tools==1.86.1 --with grpcio==1.86.1 --with protobuf==7.37.1 pytest <coverage>/tests -q
16 passed in 0.19s
$ uv run --frozen ruff format --check <coverage>
12 files already formatted
$ uv run --frozen ruff check --no-force-exclude <coverage>
All checks passed!
$ uv run --frozen python scripts/check_vocabulary.py --terms scripts/vocabulary-prose-terms.txt --allow scripts/vocabulary-prose-allow.txt
vocabulary: no listed word in spec, tests, notes/mission-2/architecture/contracts, notes/mission-3, notes/directions (13 terms, 43 allowed hits)
$ uv run --frozen pytest tests/scripts/test_no_local_paths.py -q
2 passed
```
