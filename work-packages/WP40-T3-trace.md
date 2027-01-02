# WP40-T3 (issued as WP28-G5b): trace

The designer's page's `play()` says how a move ends, and no longer crashes where the base refuses a move (`work-packages/briefs/wp28-g5b-brief.txt`; moved to WP40 on the ACE's amendment 2, as WP40-T3). Worktree `../byoo-wt/WP28-G5b`, branch `WP28-G5b`, cut from `dev` at `933cf6a6c`. Written Fri 01 Jan 2027, 18:50.

## Read

`AGENTS.md`; the brief; `docs/guides/simple-game.md` and `tool_library.py`; `tests/guides/test_tool_library.py`; the glossary's *move* and *result* rows; `spec/functional/base.py` (`MOVE_STATES`, `MoveResult`, `settled`, `actuation_state`) and a probe of one resolution's ports, which showed the move's result at `actuate.move_result` (none for a refused decision).

## Calls, each with its reason

1. **The result, not a fallback sentence.** The result is reachable: `seen["actuate.move_result"]` is a `MoveResult` whose `kind` is applied, queued or stale, and none when the decision is refused. `play()` now prints "admitted and <kind>", so a stale move can no longer print as merely admitted. The discriminant is the result itself, so `Refusal` left the imports.
2. **A tool outside the library gets the refusal alone.** A list crashed (TypeError) and so did an unknown name such as "hammer" (KeyError), both after the base had refused the move. `play()` now reads a stage only for one of `TOOLS` (tuple membership, so a list needs no hash) and otherwise returns the refusal line with no stage; the same defect, one fix.
3. **"Result", not "outcome", in the prose.** The glossary's *result* row names applied, queued and stale and says a result never stands in for an outcome; the page's prose and its words entry for *result* follow it.

## Test first

Two tests added: an admitted borrow prints "admitted and applied", and a tool given as a list (and one not in the library) prints a refusal, not a crash. Before the code change:
```
Fri 01 Jan 2027, 18:49 (EST)
FAILED tests/guides/test_tool_library.py::test_the_line_says_an_admitted_move_was_applied
FAILED tests/guides/test_tool_library.py::test_a_tool_given_as_a_list_or_not_in_the_library_is_refused_not_a_crash
2 failed, 3 passed in 0.09s
```

## Checks
```
Fri 01 Jan 2027, 18:50 (EST)
$ uv run pytest tests/guides -q
5 passed in 0.08s
$ uv run ruff format --check docs/guides/simple-game.md docs/guides/tool_library.py tests/guides/test_tool_library.py
3 files already formatted
$ uv run ruff check docs/guides/simple-game.md docs/guides/tool_library.py tests/guides/test_tool_library.py
All checks passed!
$ uv run python scripts/check_vocabulary.py --terms scripts/vocabulary-prose-terms.txt --allow scripts/vocabulary-prose-allow.txt
vocabulary: no listed word in spec, tests, notes/mission-2/architecture/contracts, notes/mission-3, notes/directions (13 terms, 43 allowed hits)
$ uv run python scripts/check_vocabulary.py --terms scripts/vocabulary-prose-terms.txt --allow scripts/vocabulary-prose-allow.txt --base docs/guides
vocabulary: 33 problem(s) in docs/guides
(33 lines, every one a stale allow entry outside docs/guides, reported because --base narrows the tree; no listed word in docs/guides)
```

## Review fix

Fri 01 Jan 2027, 18:54 (EST). The fresh review passed with one prose fix, made as PM15 gave it: in simple-game.md, the reason every admitted move is applied here is now that nothing can hold a move up or change under it, not that the moves write nothing (the old reason was wrong), and "Most of it" is now "Most of `rig`". The "hammer" test now asserts the exact line, "refused (case not held)". Checks afterwards: `tests/guides` 5 passed; `ruff format --check` and `ruff check` on the three files clean; `test_no_local_paths` passed after `git add`.

## T3b

Written Fri 01 Jan 2027, 18:57 (EST), on PM15's round for the ACE's two rulings.

1. **A warning is said.** play() now reads the base's reply, `seen["reply.result"]` (`Reply` in `spec/functional/base.py`), and prints its `decision_state` in the base's own words (admitted, admitted with a warning, or refused), with the first reason: a refusal's kind, or a warning's kind. For a `SHOULD` guard not met, the base's kind is "not met", so a long borrow under such a guard prints "admitted with a warning (not met) and applied; the saw is on loan".
2. **No result, no crash.** The kind comes from `Reply.move_state`, and is left off when that is none: the line is the decision alone ("admitted; the saw is on loan"). Before, an admitted decision with no result fell into the refusal branch and crashed.

Test first: one test, with two small variants inside it and the guide's game unchanged. The first makes the borrow's guard a `SHOULD`. The second is an `Evaluator` that drops the move result from both `actuate.move_result` and the reply. Before the code change:
```
Fri 01 Jan 2027, 18:57 (EST)
E       AssertionError: assert 'admitted and...aw is on loan' == 'admitted wit...aw is on loan'
E         
E         - admitted with a warning (not admissible) and applied; the saw is on loan
E         + admitted and applied; the saw is on loan
FAILED tests/guides/test_tool_library.py::test_a_warning_is_said_and_a_move_with_no_result_says_the_decision_alone
1 failed, 5 passed in 0.21s
```
That run's test expected "(not admissible)"; the base's kind for a `SHOULD` guard not met is "not met", and the test as committed asserts it. Run against play() as committed at 6f11df7c1, the committed test fails the same way: `- admitted with a warning (not met) and applied; the saw is on loan`.
The first assertion stopped that run, so the no-result half was also run alone:
```
The no-result half alone, against play() as committed at 6f11df7c1 (copied to the scratchpad), 18:57:
E       AttributeError: 'Permissible' object has no attribute 'refusals'
<scratchpad copy>/docs/guides/tool_library.py:65: AttributeError
1 failed, 5 deselected in 0.29s
```
The page: the code blocks match the file again. The play() paragraph has one sentence for each case, and its tail is reflowed. Checks afterwards: `tests/guides` 6 passed; `ruff format --check` and `ruff check` on the three files clean; the prose vocabulary check with `--base docs/guides` finds no listed word (only the stale allow entries that narrowing the base reports); `test_no_local_paths` passed after `git add`.

## T3c: the delta review's four fixes

Written Fri 01 Jan 2027, 19:03 (EST), on PM15's round after T3b's delta review.

- **F1.** A refusal with no reasons crashed play(). `decide` returns a refusal with no reasons when a check is not evaluated and nothing refused. play() now takes the first of the refusals' kinds (or of the warnings) only when there is one, and otherwise says the decision alone. Test first, with the reviewer's card reader that gives no verdict (`base.SKIPPED`). Before the code change:
```
Fri 01 Jan 2027, 19:03 (EST)
E       IndexError: tuple index out of range
docs/guides/tool_library.py:66: IndexError
FAILED tests/guides/test_tool_library.py::test_a_refusal_with_no_reason_says_refused_not_a_crash
1 failed, 6 passed in 0.12s
```
- **F2.** The page's play() paragraph takes the reviewer's text, and the words entry for *result* now reads "admitted (with a warning, if any) and then applied, queued or stale".
- **F3.** The comment on `seen["reply.result"]` calls it the result: the decision and, where a move was made, its state.
- **F4.** This trace's note on T3b's first failing run, above.

Checks afterwards: `tests/guides` 7 passed; `ruff format --check` and `ruff check` on the three files clean; the prose vocabulary check with `--base docs/guides` finds no listed word (only the stale allow entries that narrowing the base reports); `test_no_local_paths` passed after `git add`.
