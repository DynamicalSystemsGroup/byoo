# WP28-G5: trace of the designer's page for a simple game

Brief: `work-packages/briefs/wp28-g5-brief.txt` (PM15; the G5 row of `WP28-decisions.md`, Fri 01 Jan 2027, 12:15). Head read: `b185f8c33`. Trace written Fri 01 Jan 2027, 12:22 (EST).

## Test first

`tests/guides/test_tool_library.py` was written before the game. Run with no `docs/guides/tool_library.py`, every test errored on the missing file (`3 errors`). The page test was added later, once the game passed, and failed the same way (`FileNotFoundError` on `simple-game.md`) before the page was written. The tests are now: a borrow, a refused second borrow of the same tool (`not afforded`), a return and a borrow after it; a borrow longer than the loan length (`not admissible`) and an unknown card (`card not known`); and the page shows the game's code whole, line for line (blank lines aside).

## The game

`docs/guides/tool_library.py`, stripped from `tests/contract_examples/dock_gate.py`: the declaration form (actions, the position map, a write scope, one condition), the authority (`identify`) and the binding on the base as it runs today (`bind`, `Evaluator`, `BASE`). Dropped from dock gate: the outside confirmation and its sensor, the ledger and its pipeline, the lost and late actuators, and the status-reading guard. A tool is a case; a borrow is afforded only where no one holds the tool (never lent, or on shelf), so the second borrow is refused by affordance; a return puts the tool back on shelf; `LOAN_DAYS` is read by the borrow's one guard. The game declares no sequencing and no ledger, so the base resolves it alone in one process, each move checked and applied at once (the null filling, `notes/mission-3/design/sequencing.md`, section 6).

One thing the game cannot skip today: the base asks every rig for an actuator. The rig binds test support's `Actuator` over an `EmulatedWorld` that holds nothing, and the page says so. The game file therefore imports `support.world`, as dock gate does, and runs with `PYTHONPATH=spec:tests`.

## The page

`docs/guides/simple-game.md`: what you are making; the code in six parts, each with a line or two; fifteen glossary terms, each in a line linked to its glossary section; six skip lines; the committee's revision (proposed, adopted under the rules of change, put into use; not a move); how to run it, with its printed output.

## Size

293 lines in all: page 174, game 75, test 44. The page repeats the game's code, as the brief asks, so about 70 lines are counted twice. A first draft came to 335; it was cut under 300 by shortening the game's docstring, making `play` return a plain sentence (which also simplified the test and the demo), and merging two tests.

## Checks

`tests/guides`, `tests/scripts/test_record_pointers.py`, `test_research_record.py`, `test_trade_studies.py`, `test_documentation_scope.py`, `tests/test_no_state_at_import.py`, `tests/test_unique_test_basenames.py`; `ruff format --check .`, `ruff check .`; the vocabulary prose check and the identifiers check; `tests/scripts/test_no_local_paths.py` after staging. The prose check does not scan `docs/guides/`, so the page and the game were also searched by hand for section 8's words: none.

## Legibility fixes (F1 to F8)

Fri 01 Jan 2027, 12:27 (EST), on PM15's review (PASS WITH FIXES). Each meaning was checked against the code first: `[]` in `bind` is the sensors; `after` is intake's verdict (`spec/functional/byoo.py`, wiring `intake.verdict` to `identify.after`), and `base.ended` turns a refusal there into "not evaluated"; the condition's empty set is the facts it reads; `scope` is each stage's write scope. The glossary has no entry for *base* or *guard* (a guard is defined under *rules*), and its entries are table rows with no anchors, so the links point at sections. F8 took one comment, on `d, at = ...`, in the page and the file.
- Fri 01 Jan 2027, 12:28, the legibility re-read: PASS; its three optional one-line fixes applied by the PM (the verdict's mapping to `ALLOWED`, "the engine" for "the engine filling", the test command written out).
