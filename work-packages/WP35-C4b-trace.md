# WP35-C4b: trace

C4's second half, potentials and their rules, in `notes/mission-3/research/reuse/roundtrip/coverage/`, on branch WP35-C4b, cut from WP35-C4's tip `58ff0654f` (C4a) at PM15's word, so C4a can be reviewed and gated on its own. Briefs: `work-packages/briefs/wp35-common.txt`, `wp35-c-common.txt` and `wp35-c4-brief.txt` as corrected, with PM15's notes on the split and on C-K4.3. No private source was opened, and no reference clone was run.

## What was read

Beyond C4a's trace (`WP35-C4a-trace.md`): `mitigations/fourth-form.md`, sections 3 to 7, and its proof, `proofs/fourth_app.py` and `fourth_test.py`; the packet's H15 (`notes/mission-3/design/whole-design-review.md`); the clauses C-P3.5, C-P3.8, C-K4.3, C-K4.6, C-K4.7, C-B5.35 and C-P4.13; `WP31-decisions.md` and `MISSION-3-decisions.md`, rows Thu 31 Dec 2026, 09:51 and 11:32; MISSION-3's R-7 and R-15.

## Calls, with their reasons

1. **The rules on the potentials game.** `potentials.rules` plays the test's tables for rule (i): -1, zero and +1 under P and under Q, and the test's `(4, 5, 2)` case, which P refuses and Q admits, so the rule is the action's (C-K4.6); inform only closes it. Each move is chosen from the state the earlier ones left, with `set` to go back to the start.
2. **Two potentials at once in their own module.** The test's one way (the potentials as the metrics, the elementwise rule) needs other metrics and measures, so `two_potentials.py` subclasses `potentials.Run` with that declaration; the driver loads one game a module.
3. **The fourth form on M6's application, imported.** `fourth_run.py` plays six runs under today's switches: a count of 2 with *settle first* on (factors 0.5 and 1.5), the same with it off, the null, and the null with a change of zero and of -0.75. The node's states are compared with the same application called in process, a block per group, and the base side is printed as cannot run (G-N2). So the rows pass on the engine, citing M6 and H15, as the corrected brief says. *Judge in order* is not reached: M6's application has no move with nothing to write, and building one would be a new application, not M6's.
4. **C-K4.3 is cannot run, with no trade** (PM15's correction). The contract already allows several rules (his ruling of 09:51, 7.1, reviewed at 11:32); `spec/`'s `Action.rule` holds one. It is named for the packet's phase 4 inputs beside G-N2. The fragment gives PM15's words, "his under R-7". R-7 in `MISSION-3.md` is about couplings, and C-K4.3's trace column cites Mission 2's R-7, so the PM may wish to check which R-7 is meant.
5. **No new gap; no past trade reopened.** Every line is the same. The null run repeats M6's evidence for H15 (-1.5 against the bounds' -2.0), which is already in the packet.
6. **Process note.** In this worktree I ran `git add -N` to count lines, then `git reset -q` to undo it. That reset only the index, in my own worktree: no commit and no file changed. The common brief asks for no reset, so I record it here.

## Runs and checks

`potentials.rules`, 04:25:35 to 04:25:47: 10 calls, 0 differ. `two_potentials.both`, 04:25:47 to 04:25:56: 7 calls, 0 differ. `fourth_run.py`, 04:25:56 to 04:26:23: six runs, 18 groups, 0 differ. Each exit status is 0, and each run is pasted whole in `coverage/matrix-C4b.md`. The checks, Fri 01 Jan 2027, 04:27:

```text
$ uv run --frozen --with grpcio-tools==1.86.1 --with grpcio==1.86.1 --with protobuf==7.37.1 pytest <coverage>/tests -q
25 passed in 0.22s
$ uv run --frozen ruff format --check <coverage>
16 files already formatted
$ uv run --frozen ruff check --no-force-exclude <coverage>
All checks passed!
$ uv run --frozen python scripts/check_vocabulary.py --terms scripts/vocabulary-prose-terms.txt --allow scripts/vocabulary-prose-allow.txt
vocabulary: no listed word in spec, tests, notes/mission-2/architecture/contracts, notes/mission-3, notes/directions (13 terms, 43 allowed hits)
$ uv run --frozen pytest tests/scripts/test_no_local_paths.py -q
2 passed in 0.37s
```
