# WP36-E3a: trace

The oracle's execute job with its bound, through the node on the extended fishery (`work-packages/briefs/wp36-e3a-brief.txt` and `wp36-common.txt`). Worktree `../byoo-wt/WP36-E3a`, branch `WP36-E3a`, cut from `dev` at `8070aa307`. The first time recorded from `date` was Fri 01 Jan 2027, 19:01:16.

## Read

`AGENTS.md`; the two briefs; `WP36-decisions.md` (all rows); `notes/mission-3/closure/README.md` whole; the extended fishery (`fishery/declaration.py`, `applied.py`, `slots.py`, `README.md`, the tests); `WP36-E2-trace.md`; S10 (`notes/mission-3/design/trade-studies/oracle.md`), its recommendation, the cost bound and findings 1 to 3; C-B2 (Version 0.7) in `notes/mission-2/architecture/contracts/bindings.md`; WP35's mitigations: `c8g-game-call-bound.md` (the step bound and its proposed C-B5.38), `c8h-coupling-answer.md`, `time.md` (section 4, the clock item and the estimate's oracle answer) and the README's rows for C8g and C8h; the candidate's section 2 (`notes/mission-3/design/candidate.md`, "No runaway game code"); the harness, imported and not edited: `coverage/c5.py` and `sequences/harbour.py` (WP35-C5, execute jobs with their bound on the clock item's stand-in), `matrix-c5.md`, `carrier.py`, `actors.py`, `drive.py`, `compare.py`, `game_app.py`; `spec/logical/oracles.py` (`execute`, `Scoped`, `Item`, `Answer`, `ProcessedResult`, `Jobs`), `spec/logical/components.py` (`oracle_calls`, `_unanswered`), `spec/functional/base.py` (`supplied`, `CANNOT_SAY`, `Malformed`, `unmeasured`).

## Calls, each with its reason

1. **Files.** `fishery/oracle.py` and `fishery/tests/test_oracle.py`, new; the run pasted at the end of `fishery/README.md`; in `closure/README.md` the rows S10 and C-B2, the counts line, gaps 6 and 9 (one clause each) and a closing E3a paragraph. **Shared lines touched:** none in `declaration.py`, `applied.py` or `slots.py`; in `closure/README.md` the two rows, the counts line, the ends of gaps 6 and 9, and the new section at the end; in `fishery/README.md` a section appended at the end.
2. **The bound is time, S10's.** S10 picks a deadline per call, own code with the standard library: the call runs in a daemon thread and the wait ends at the bound; an abandoned call runs on and its late answer is discarded. C8g's step limit (the candidate's "no runaway game code") bounds the base's calls into a game's own code and, in its proposed C-B5.38, leaves a call into an oracle to C-B2.6; C8h reads C-B2.6's bound as wall-clock and recorded in the block. So `Bounded` is S10's deadline, and the step limit does not apply here.
3. **Where the bound is waited.** On the node a wall-clock verdict read in `FinalizeBlock` would split a replay (F-7; `matrix-c5.md`). The proposer asks in `PrepareProposal` under the bound and records the rows, none at the bound, or the fault in the block's clock item; `FinalizeBlock` and a replay read the record (M5's option (c), the time page's section 4). WP35-C5's `C5App` already does this for an execute whose one item is its parameters, so `OracleApp` subclasses it: `_ask` builds the batch from the parameters, `_hook` checks the recorded rows (C-B2.4) in the resolution. A draft whose parameters fail the check is not asked, and intake refuses it, so no client input raises in `PrepareProposal`.
4. **The execute.** `project`, granted to the assessor at the open stage, takes one to four stock levels as text; each is a state of the batch, so one call shows C-B2.1's batches of one, two and three. Its scope is a function of its parameters alone, so the proposer and the resolution build the same batch. The engine behind it is a plain callable (C-B2.2) giving two measures per state, the metric vector's two, and planted levels give each other answer (C-B2.4, C-B2.5, C-B2.6). Its interpret hook types a row that fails C-B2.4's checks as malformed measure output, beside `spec/`'s cannot be determined and code failure. The run is added to E1a's declaration through E1b's `Run(shaped=...)`; the oracle calls' bind is replaced on the run's binding, since it is a bind and not a fill, so `applied.py` is unchanged.
5. **The bounds.** The custodian's bound is 1 s and the game declares 0.3 s, held beside the declaration, since `spec/`'s `Hooks` has no bound field (S10's re-read, a `spec/` gap for phase 4). Level 96 answers at 0.6 s, between the two, so the node shows the game's shorter bound honoured; 97 never answers. A bound longer than the custodian's is refused at assembly naming it. The probe batch is the game author's (S10's lean; C-B2's point 19 leaves its source open).
6. **Statuses (R-2).** Both rows read stand-in, with every clause they name exercised by a named test, through the node or, for assembly, in process (the ACE, 18:04). The reasons: `spec/` takes an execute's answer in the resolution that asks and holds none as a signal under the move's identity (C-B2.6's second half, C-B5.34, C-B5.36, C-B5.37; C-B2's Interface names the departure; `matrix-c5.md` could not run them either); and the estimate's oracle is `spec/`'s measures, one mapping each with no bound (S10 F2). What the real component needs is in S10's row.
7. **Missing rows turned (the ACE's rule):** S10 oracle, missing to stand-in; C-B2 oracle, missing to stand-in. The counts move from 5/18/2/3/13 to 5/18/2/5/11 of 41.
8. **Not done, reported to the PM.** C-B2.5's unreachable engine (a `ConnectionError`) is read by the same `spec/` path as the timeout and was not planted. The replay's "asked 0 times" line counts asks of `c5.Refuses`, which a replay never reaches; the replay's evidence is its same results and app hash. No new gap under 02:22: the signal form and the estimate's batch oracle are S10's findings 2 and 3 and C-B2's stated departure, already phase 4 inputs.

## Checks

Tests, pasted in `fishery/README.md`: the run of 19:04:38 to 19:04:52, exit status 0 (10 calls, 0 differ; the replay's results, app hash and node the same; 2 late answers held for no one, one from the base's run and one from the node's); `test_oracle.py -v`, 19:04:52 to 19:05:07, `13 passed in 14.33s`. An earlier run at 19:02:51 gave the same output; only the stub's docstrings and its fault's text changed between them (a section 8 word). The nodes of this unit were started and stopped by `compare.started`, by their own PIDs; the CometBFT processes left after each run were other units', and were not touched. The full closure suite was not run (load is a warning: targeted tests only); no shared code file changed.

```text
$ uv run --frozen ruff format --check notes/mission-3/closure
16 files already formatted
$ uv run --frozen ruff check --no-force-exclude notes/mission-3/closure
All checks passed!
$ uv run --frozen python scripts/check_vocabulary.py --terms scripts/vocabulary-prose-terms.txt --base notes/mission-3/closure
vocabulary: no listed word in notes/mission-3/closure (13 terms, 0 allowed hits)
$ uv run --frozen pytest tests/scripts/test_no_local_paths.py -q
2 passed in 0.59s
```

No private source opened.

## Round A: F1, the block records at most the batch's shape (PM15's fresh review)

From 19:16:30. F1 (the 09:55 rule): the proposer recorded the engine's raw output in the block before any check, so 2.5M rows halted the chain (transaction data size exceeded), None read cannot be determined on the node but malformed on the base (against C-B2.5), and a fault's message went into the block whole. The reviewer's tested diff (`rev-e3a/oracle-fix.diff`) was read. Fix in `OracleApp._ask`: a fault records its type's name, at most 80 characters; output not a list or tuple of the batch's length records `"no rows"`; each row records its `K` numbers through JSON, or `"no row"` (`_held`). `_hook` is unchanged: `checked` reads both marks as malformed measure output.

Test first, `test_c_b2_4_the_block_records_at_most_the_batch_s_shape_and_reads_it_malformed`, over None, a fault's form, 2.5M rows, a 1 MB string and a bool: each record under 100 bytes, each read malformed. On `cb371463d` (the bool already passed: its record is small, and `checked` refuses a bool):

```text
FAILED notes/mission-3/closure/fishery/tests/test_oracle.py::test_c_b2_4_the_block_records_at_most_the_batch_s_shape_and_reads_it_malformed[none]
FAILED notes/mission-3/closure/fishery/tests/test_oracle.py::test_c_b2_4_the_block_records_at_most_the_batch_s_shape_and_reads_it_malformed[a fault's form]
FAILED notes/mission-3/closure/fishery/tests/test_oracle.py::test_c_b2_4_the_block_records_at_most_the_batch_s_shape_and_reads_it_malformed[2.5M rows]
FAILED notes/mission-3/closure/fishery/tests/test_oracle.py::test_c_b2_4_the_block_records_at_most_the_batch_s_shape_and_reads_it_malformed[a 1 MB string]
4 failed, 1 passed, 13 deselected in 1.53s
```

After the fix: the run of 19:17:01 to 19:17:14, exit status 0, its output the same as before the round; `test_oracle.py -v`, 19:17:14 to 19:17:29, `18 passed in 14.25s`; both re-pasted in `fishery/README.md`. Each node was started and stopped by its own PID.

```text
$ uv run --frozen ruff format --check notes/mission-3/closure
16 files already formatted
$ uv run --frozen ruff check --no-force-exclude notes/mission-3/closure
All checks passed!
$ uv run --frozen python scripts/check_vocabulary.py --terms scripts/vocabulary-prose-terms.txt --base notes/mission-3/closure
vocabulary: no listed word in notes/mission-3/closure (13 terms, 0 allowed hits)
$ uv run --frozen pytest tests/scripts/test_no_local_paths.py -q
2 passed in 0.74s
```

## Round B: F2, no crash at assembly; F3, the C-B2 row (PM15's fresh review)

From 19:17:40. F2 (the 09:55 rule): reported names of `5`, or a names report that raises, and a declared bound of `"0.3"` raised out of `assemble`, and `declared=True` was taken as 1 s. The bound check now needs a real number (`real`), shown with `:g` when it is one and `repr` otherwise; the names and version checks are one loop that counts an unreadable report as differing, with the same refusal texts. Tests first: the two names cases in `test_c_b2_3`'s parameters (an engine whose names report raises, and one reporting `5`), and `"0.3"` and `True` in `test_c_b2_6`'s. Failing before the fix, in a first form of the names cases (a class taking the report), then the final form checked against `7b9c123b9`'s `oracle.py` in process:

```text
FAILED notes/mission-3/closure/fishery/tests/test_oracle.py::test_c_b2_3_each_fault_refused_at_assembly_naming_the_oracle[oracle0-reported names that differ from the declaration]
FAILED notes/mission-3/closure/fishery/tests/test_oracle.py::test_c_b2_3_each_fault_refused_at_assembly_naming_the_oracle[oracle1-reported names that differ from the declaration]
FAILED notes/mission-3/closure/fishery/tests/test_oracle.py::test_c_b2_6_a_bound_longer_than_the_custodian_s_is_refused_at_assembly[0.3-'0.3']
FAILED notes/mission-3/closure/fishery/tests/test_oracle.py::test_c_b2_6_a_bound_longer_than_the_custodian_s_is_refused_at_assembly[True-True]
4 failed, 6 passed, 12 deselected in 0.23s
names=5: TypeError escapes
names raises: ZeroDivisionError escapes
declared='0.3': TypeError escapes
declared=True: accepted, bound True
```

F3: the C-B2 row adds what was not run (C-B2.5's unreachable engine, C-B2.7's actor, role and case varied) and that a malformed answer is recorded as its shape. Both rows cite their causes as the candidate's base defects 19 (no execute answer held as a signal) and 20 (`spec/`'s oracle lags C-B2), as `dev`'s `candidate.md` section 4 numbers them.

After the fix: the run of 19:18:57 to 19:19:11, exit status 0, its output the same as before; `test_oracle.py -v`, 19:19:11 to 19:19:27, `22 passed in 14.73s`; both re-pasted in `fishery/README.md`. Each node was started and stopped by its own PID.

```text
$ uv run --frozen ruff format --check notes/mission-3/closure
16 files already formatted
$ uv run --frozen ruff check --no-force-exclude notes/mission-3/closure
All checks passed!
$ uv run --frozen python scripts/check_vocabulary.py --terms scripts/vocabulary-prose-terms.txt --base notes/mission-3/closure
vocabulary: no listed word in notes/mission-3/closure (13 terms, 0 allowed hits)
$ uv run --frozen pytest tests/scripts/test_no_local_paths.py -q
2 passed in 0.74s
```

Lines: round A `7b9c123b9`, +60 and -24 outside the trace; round B, +57 and -32 outside the trace. In each, about 25 of the lines are the re-paste asked for: every test line's percentage moves when tests are added.

## Round C: the assembly crashes and `real` (PM15's delta review)

From 19:36:49. The reviewer's versions (`rev-e3ab2/`) were read. Fixes under the 09:55 rule: `real` catches OverflowError, so a 400-digit number is no measure and `assemble(declared=10**400)` is refused, not a crash; `assemble` reads the engine's name under `try`, at most 80 characters, else its type's; an unreadable bound is shown by `reprlib.repr`; any failure to read a signature leaves the decision to the probe. Tests first: `Hidden` (its signature, attributes and form all raise) in `test_c_b2_3`; `10**400` and `Hidden()` in `test_c_b2_6`, its match loosened to the bound's text. The brief's block case `[(10**4000, 0.0)]` is in round D, with `_held`'s `float`: until then its record is about 4 KB, so it cannot pass here. Failing on `7bf4b93fb`, and why:

```text
FAILED notes/mission-3/closure/fishery/tests/test_oracle.py::test_c_b2_3_each_fault_refused_at_assembly_naming_the_oracle[hidden]
FAILED notes/mission-3/closure/fishery/tests/test_oracle.py::test_c_b2_6_a_bound_longer_than_the_custodian_s_is_refused_at_assembly[a long int]
FAILED notes/mission-3/closure/fishery/tests/test_oracle.py::test_c_b2_6_a_bound_longer_than_the_custodian_s_is_refused_at_assembly[hidden]
3 failed, 10 passed, 12 deselected in 0.23s
E   RuntimeError: __name__
notes/mission-3/closure/fishery/tests/test_oracle.py:55: RuntimeError: __name__
E   OverflowError: int too large to convert to float
notes/mission-3/closure/fishery/oracle.py:99: OverflowError: int too large to convert to float
E   RuntimeError: no form
notes/mission-3/closure/fishery/tests/test_oracle.py:58: RuntimeError: no form
```

After the fix, `test_oracle.py -q` (with the node run), 19:37:18 to 19:37:33: `25 passed in 13.99s`. No re-paste in this round, to stay under its stop; round D re-pastes. Each node was started and stopped by its own PID.

```text
$ uv run --frozen ruff format --check notes/mission-3/closure
16 files already formatted
$ uv run --frozen ruff check --no-force-exclude notes/mission-3/closure
All checks passed!
$ uv run --frozen python scripts/check_vocabulary.py --terms scripts/vocabulary-prose-terms.txt --base notes/mission-3/closure
vocabulary: no listed word in notes/mission-3/closure (13 terms, 0 allowed hits)
$ uv run --frozen pytest tests/scripts/test_no_local_paths.py -q
2 passed in 0.47s
```

## Round D: the record's bound (PM15's delta review)

From 19:37:40. `checked` and `_ask` take at most one row past the batch (`itertools.islice`) before testing the length, so a list that misstates its length cannot give the base and the node different readings; `_held` writes each number as a float, so a 4,000-digit integer is "no row", not a 4 KB record. Tests first, in the block test: `[(10**4000, 0.0)]` (moved here from round C) and `Lying([(0.0, 0.0)] * 2_500_000)`, whose length says 1, with the base's `checked` asserted alike. Failing on `9ce55f641` (round C, whose `checked`, `_ask` and `_held` are `7bf4b93fb`'s):

```text
E   AssertionError: assert 4010 < 100
notes/mission-3/closure/fishery/tests/test_oracle.py:123: AssertionError: assert 4010 < 100
E   AssertionError: assert 30000000 < 100
notes/mission-3/closure/fishery/tests/test_oracle.py:123: AssertionError: assert 30000000 < 100
FAILED notes/mission-3/closure/fishery/tests/test_oracle.py::test_c_b2_4_the_block_records_at_most_the_batch_s_shape_and_reads_it_malformed[a long int]
FAILED notes/mission-3/closure/fishery/tests/test_oracle.py::test_c_b2_4_the_block_records_at_most_the_batch_s_shape_and_reads_it_malformed[lying]
2 failed, 5 passed, 20 deselected in 6.82s
```

Documents: the S10 row counts 27 tests; the C-B2 row says the adversarial answers are tested in process, not through the node. After the fix: the node run of 19:38:15 to 19:38:28, exit status 0, its output the same as before; `test_oracle.py -v`, 19:38:28 to 19:38:43, `27 passed in 14.20s`. **The re-paste is held back:** with it the round is +49 and -30, over the 60 stop, so it goes in a commit of its own after round E, which changes the tests again. Each node was started and stopped by its own PID.

```text
$ uv run --frozen ruff format --check notes/mission-3/closure
16 files already formatted
$ uv run --frozen ruff check --no-force-exclude notes/mission-3/closure
All checks passed!
$ uv run --frozen python scripts/check_vocabulary.py --terms scripts/vocabulary-prose-terms.txt --base notes/mission-3/closure
vocabulary: no listed word in notes/mission-3/closure (13 terms, 0 allowed hits)
$ uv run --frozen pytest tests/scripts/test_no_local_paths.py -q
2 passed in 0.67s
```

## Round E: assembly checks without calling the oracle (his ruling of 19:30)

From 19:39:21, on his ruling of Fri 01 Jan 2027, 19:30 (`MISSION-3-decisions.md`, oracle sweep #4: assembly checks an oracle's call, signature, names, version and bound without calling it; base defect 20 drops its "no assembly probe" clause). `assemble` no longer calls the oracle: the probe call and its shape refusal are removed, and the batch it kept (now `BATCH`) is only bound to the signature. A wrong shape is C-B2.4's, checked on every real call through the node. Test first, `test_c_b2_3_assembly_checks_without_calling_the_oracle`: a recording engine assembles and is never called. Failing on `4b0937936`:

```text
E   oracle.Refused: a probe output of the wrong shape: the oracle '<lambda>' for the metrics overcatch, depletion
notes/mission-3/closure/fishery/oracle.py:163: oracle.Refused: a probe output of the wrong shape: the oracle '<lambda>' for the metrics overcatch, depletion
FAILED notes/mission-3/closure/fishery/tests/test_oracle.py::test_c_b2_3_assembly_checks_without_calling_the_oracle
1 failed, 27 deselected in 0.25s
```

The two tests that expected the probe's refusal are removed from `test_c_b2_3`'s parameters. The C-B2 row drops the probe, cites his ruling of 19:30, and cites base defect 20 as reworded on `dev`; the S10 row counts 26 tests and says assembly calls no oracle. The removal in code is +9 and -15 in `oracle.py`, under the 30-line bound, and the round is 37 changed lines, so it was done here rather than left as a stand-in citing the ruling for a new unit. After the fix, `test_oracle.py -q` (with the node run), 19:39:50 to 19:40:05: `26 passed in 14.82s`. The re-paste follows in its own commit.

```text
$ uv run --frozen ruff format --check notes/mission-3/closure
16 files already formatted
$ uv run --frozen ruff check --no-force-exclude notes/mission-3/closure
All checks passed!
$ uv run --frozen python scripts/check_vocabulary.py --terms scripts/vocabulary-prose-terms.txt --base notes/mission-3/closure
vocabulary: no listed word in notes/mission-3/closure (13 terms, 0 allowed hits)
$ uv run --frozen pytest tests/scripts/test_no_local_paths.py -q
2 passed in 0.70s
```

## The re-paste after rounds D and E

The node run of 19:40:25 to 19:40:39, exit status 0, its output the same as at `cb371463d`; `test_oracle.py -v`, 19:40:39 to 19:40:54, `26 passed in 14.60s`; both re-pasted whole in `fishery/README.md` (+28 and -24, the test lines' percentages moving). Each node was started and stopped by its own PID.

```text
$ uv run --frozen ruff format --check notes/mission-3/closure
16 files already formatted
$ uv run --frozen ruff check --no-force-exclude notes/mission-3/closure
All checks passed!
$ uv run --frozen python scripts/check_vocabulary.py --terms scripts/vocabulary-prose-terms.txt --base notes/mission-3/closure
vocabulary: no listed word in notes/mission-3/closure (13 terms, 0 allowed hits)
$ uv run --frozen pytest tests/scripts/test_no_local_paths.py -q
2 passed in 0.68s
```
