# WP36-E5c: trace

An unreadable input reads unknown before the estimate: `work-packages/briefs/wp36-e5c-brief.txt`, with `wp36-common.txt`. Worktree `../byoo-wt/WP36-E5c`, branch `WP36-E5c`, cut from `gate-pm15-39` (`5543929c9`, which holds E5b's `several`). The first time recorded from `date` was Fri 01 Jan 2027, 22:37:41.

## Read

The two briefs; `AGENTS.md`; `WP36-decisions.md`, the rows of 21:04, 21:05, 21:07, 21:45, 22:21, 22:27 and 22:30; base defect 29 in `notes/mission-3/design/candidate.md` section 4; `fishery/applied.py` (`several`, `Run`), `fishery/oracle.py` (`run`), `fishery/declaration.py` (`MEASURES`, `extended`'s shape), `fishery/slots.py` (`from_update`) and `fishery/tests/test_applied.py`; in `spec/`, read only: `oracles.inputs`, `questions_for`, `_fit`, `metrics_of`, `estimate`, `components.oracle_calls`, `metric_evaluation`, `rule_check`, `base.measured`, `unknown_input`, `informed`, `UnknownFact`, `binding.observation`; the harness's `c8.py` (`Bounded`: a record with no answer by the bound is attached with a token of none, so no record); on branch `WP36-E3c`, read by `git show` and not touched: `test_hookups.py`'s person's commit of "ten" and `reporting.py`'s `Hooked` and `CannotSay`. No private source was opened; no reference clone was run.

## Calls, each with its reason

1. **Where the input reaches the measure.** The estimate's inputs are `spec/`'s `questions_for`: `oracles.inputs` gives None for a metric input no record holds (defect 29), and `_fit` already marks a value of the wrong declared shape (a text such as "ten" in the observation) unknown. Through the node a read that cannot say becomes no record (`c8.Bounded`), so the person's commit of "ten" reached the overcatch measure as a quota of None; the measure gave None, which `metrics_of` reads as malformed measure output, and E5b's B1 then refused it under every form. A non-finite float (NaN, infinity) passes `_fit` and reaches the measure too.
2. **The reading, `applied.readable(decl, calls)`.** It wraps the oracle calls' fill: on an estimate's or an assessment's questions (`ex.Questions`, never an execute's `Scoped`), each metric input whose declared shape is a number and which is not a plain finite int or float is read as the unknown mark, naming it (`the input 'quota' of 'cove' is not read`, or `is of no form`), before `spec/`'s fill runs. `spec/`'s `measured` then does not call the measure over the mark, and `metrics_of` gives cannot be determined, with the reason under the metric's name. A mark already there is kept. The type test is the one E3a2's `oracle.measure` uses (a plain int or float, so no engine code runs in the reading); `abs(v) < inf` holds for an int too long for a float, with no overflow. Bound in `Run` (every run of the closure on E1b's application) and in `oracle.run`, which replaces the oracle calls. Then `several` does the rest unchanged: under the inform-only rule alone `spec/`'s `informed` warning stands; under a bound rule of another form, refused cannot be determined.
3. **The assessment.** The same inputs feed the assessment, so an unread input there is now cannot be determined rather than malformed; it changes no run below (call 6).
4. **Tests, test first, in process** (`fishery/tests/test_applied.py`; the helper `judged` builds the harvest's estimate through `readable` and `spec/`'s fills, counting each measure called, and runs `several` with `spec/`'s rule check under the inform-only rule alone, then under the harvest's directional rules): `test_an_unreadable_input_reads_unknown_before_the_measure_warned_alone_refused_when_bound` (the cove's quota unread, NaN and infinity: overcatch never called, cannot be determined naming the input, warned alone, refused bound) and `test_c_b2_4_a_malformed_output_over_readable_inputs_is_refused_under_every_form` (a measure of -1.0 over readable inputs: both measures called, malformed, refused under both). Red first: with `readable` turned off (a scratch pytest plugin, `e5c_before.py`), the first fails, the overcatch measure called over the unread quota; the second passes, C-B2.4's behaviour unchanged, as it should.
5. **An in-process probe of the case** (scratch `probe.py`, no node): the cove's quota held by no record, then open the season and restock the bay. After: `spec/` alone admits the restock with a warning, and the applied rules refuse it cannot be determined naming overcatch. Before: `spec/` alone the same (its inform-only branch, defect 20), and the applied rules refuse the season's opening as malformed measure output, so the restock is refused not permissible and not afforded: the shape of E3c's "ten".
6. **No change elsewhere** (scratch `same.py`, no node): the base of every sequence of `applied.py` on `GAME` and `APPLIED`, of `slots.py` on its four games, and of `oracle.py`'s steps, 19 runs, are equal with and without `readable`.
7. **README.** The C-B2 row gains one clause (C-B2.4 covers only what the measure returns; an unread or formless input reads unknown before the measure; warned alone, refused bound; `applied.readable`; the ACE's call at 22:27; defect 29 for `spec/`'s side) and the two tests. The C-K4 row does not name the case and is unchanged.
8. **E3c.** Its files are untouched. With this unit in the same gate, its person's commit of "ten" reads cannot be determined: the season's opening and the haul warn under `spec/` alone, and a write bound to a directional or fourth-form rule is refused cannot be determined; the PM sets that test's expectation and the GitHub row's wording at the gate. Not run through the node here: no existing test touched starts one, so no node was started.

## Rows

No row moves. C-B2 stays a stand-in (its reason unchanged, base defects 19 and 20), now naming the unreadable input's reading; counts unchanged.

## Findings and reports to the PM

- **None new.** Defect 29 is `spec/`'s side; this is the closure's. No past trade is reopened.
- **At the stop:** 60 changed lines (code 27, tests 31, README 2), this trace beside. It reached 78 on the first draft and was cut to 60 before reporting.

Lines by file (`git diff --cached --numstat`, insertions and deletions): README 1/1; `applied.py` 25/1; `oracle.py` 1/0; `tests/test_applied.py` 31/0; this trace beside.

## Checks

```text
$ PYTHONDONTWRITEBYTECODE=1 uv run --frozen --with grpcio-tools==1.86.1 --with grpcio==1.86.1 --with protobuf==7.37.1 --with websockets==17.4 pytest -p no:cacheprovider -p e5c_before notes/mission-3/closure/fishery/tests/test_applied.py -q -k "unreadable or malformed_output"
E           assert ([<function ov... 0x10927c720>] == [<function de... 0x10927c720>]
1 failed, 1 passed, 7 deselected in 0.18s
$ PYTHONDONTWRITEBYTECODE=1 uv run --frozen --with grpcio-tools==1.86.1 --with grpcio==1.86.1 --with protobuf==7.37.1 --with websockets==17.4 pytest -p no:cacheprovider notes/mission-3/closure/fishery/tests/test_applied.py -q -k "unreadable or malformed_output or c_k4_7_an_estimate or c_b4_1"
4 passed, 5 deselected in 0.15s
$ python same.py
19 runs; the same
$ uv run --frozen ruff format --check notes/mission-3/closure
28 files already formatted
$ uv run --frozen ruff check --no-force-exclude notes/mission-3/closure
All checks passed!
$ uv run --frozen python scripts/check_vocabulary.py --terms scripts/vocabulary-prose-terms.txt --base notes/mission-3/closure
vocabulary: no listed word in notes/mission-3/closure (13 terms, 0 allowed hits)
$ uv run --frozen pytest tests/scripts/test_no_local_paths.py -q   # after git add
2 passed in 0.63s
```

Section 8 read by eye: none of its words in the new prose.

## Round A

From the fresh review and E3c's merge (begun Fri 01 Jan 2027, 23:17:21): on E3c's reporting run `readable` also marked the report cases' metric inputs, None by design and read by no measure, so every estimate and assessment there read cannot be determined. The fix is the reviewer's verified line for `applied.py` only (its `test_hookups` hunk is the gate's): `bad = not fit and c in d.CASES and ...`, so only the fishery's own cases are marked; the docstring says so.

Tests, in `fishery/tests/test_applied.py`, with a helper `read` giving `readable` one reading with a shape of choice: `test_an_input_of_a_case_not_the_fishery_s_is_left_alone` (an extra case's unread quota stays None; red before the fix) and `test_a_bool_is_of_no_form_and_an_input_of_no_numeric_shape_is_left_alone` (True marked of no form; a quota shaped as `str`, or no shape at all, left None: the two branches no test held). README: C-B2's clause names the fishery's own cases, says an assessment over the unread input cannot be determined too, and that another case's inputs are left alone; the two tests are cited.

Lines (`git diff --cached --numstat`): README 1/1; `applied.py` 5/4; `tests/test_applied.py` 25/0; 36 in all, this trace beside.

```text
$ cd notes/mission-3/closure/fishery   # before the fix
$ PYTHONDONTWRITEBYTECODE=1 uv run --frozen --with grpcio-tools==1.86.1 --with grpcio==1.86.1 --with protobuf==7.37.1 --with websockets==17.4 pytest -q -p no:cacheprovider tests/test_applied.py -k left_alone
E         {'extra': {'quota': UnknownFact(reason="the input 'quota' of 'extra' is not read")}} != {'extra': {'quota': None}}
FAILED tests/test_applied.py::test_an_input_of_a_case_not_the_fishery_s_is_left_alone
1 failed, 1 passed, 9 deselected in 0.24s
$ # after the fix, the same pins
$ ... pytest -q -p no:cacheprovider tests/test_applied.py tests/test_oracle.py
66 passed in 74.02s (0:01:14)
$ # the two new tests' lines then shortened for ruff format and its default shape made the declaration's (`SHAPE`, for ruff's B008), the fix turned off and on again
$ ... pytest -q -p no:cacheprovider tests/test_applied.py -k left_alone   # fix off
1 failed, 1 passed, 9 deselected in 0.19s
$ ... pytest -q -p no:cacheprovider tests/test_applied.py -k "left_alone or unreadable or malformed_output or c_k4_7_an_estimate or c_b4_1"
6 passed, 5 deselected in 0.21s
```
