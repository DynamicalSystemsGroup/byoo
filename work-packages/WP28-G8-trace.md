# WP28-G8: trace of the engine row as a slot

Brief: `work-packages/briefs/wp28-g8-brief.txt` (PM15; the G-8 row of `WP28-decisions.md`, Fri 01 Jan 2027, 12:14, from his ruling of 12:13 in `MISSION-3-decisions.md`). Head read: `b185f8c33`.

The brief cites the null filling as `notes/mission-3/research/mitigations/sequencing.md` section 6; no such file exists. The null filling is section 6 of `notes/mission-3/design/sequencing.md` ("With nothing declared"), which the review round cites as `sequencing.md` section 6; this unit cites that file.

## Test first

Before Fri 01 Jan 2027, 12:17 (EST), the unit's first recorded time. `tests/closure/test_null_filling.py` plays the dock gate (`tests/contract_examples/dock_gate.py`, a bare game that declares no sequencing rule) through the base alone: `functional.evaluate.Evaluator` over `logical.components.BASE`, bound by `support.harness.emulated_bind` to the kit's sensor and actuator. Three tests:

1. A write replies at once with its result: `enter b1` replies `MoveResult("applied", ("confirmed",))`, the world holds the write when the reply is given, and nothing is queued.
2. Requests resolve in arrival order: `enter b1, enter b2, leave b1, enter b2` give applied, refused, applied, applied; swapped, `enter b2, enter b1` let b2 in and refuse b1.
3. Nothing of the engine is loaded, in one process: a child interpreter loads the test file by `runpy`, plays the four moves, and reports no module of `tendermint`, `bindings`, `app`, `node`, `grpc` or `google.protobuf`, no module file under `roundtrip/`, and one thread.

The base already behaves so, so the red run is against fillings that break each claim, made by a temporary edit and then reverted:

- the kit's `Actuator.actuate` patched to return a queued result (the fresh review's correction: `emulated_bind` refuses the dock gate's `Slow`): tests 1 and 2 fail, `kind: 'queued' != 'applied'`, test 3 passes;
- the child importing the round trip's `bindings` package first: test 3 fails, `{'engine': ['bindings']} != {'engine': []}` and `files` naming `roundtrip/bindings/__init__.py`.

The round-trip harness is read for its module names only; nothing in it is imported by the test or changed.

## The change

`notes/mission-3/closure/README.md`:

- The engine row becomes two rows. **The engine slot: the null filling**: C-P4's null (`sequencing.md` section 6); the base alone, `spec/` in one process, each request its own batch in arrival order, each write atomic with its reply; his ruling of 12:13 and WP28's 12:14; working, shown by this test. **The engine slot: the sequencing filling**: today's row kept, its reason now opening "for a game that declares sequencing (12:13; W-1 applies only to such games)" and naming `recommendation.md` as the earlier record; working, RT-C, RT-P and the smoke tests.
- *working* is read, for the null filling, which has no node, as exercised through the base alone.
- The opening paragraph no longer says every part runs through the CometBFT engine: it states the slot and its two fillings, citing 12:13, and that the fishery runs on the sequencing filling and on the base alone where a part allows (12:14). The row list names the engine slot's two fillings. The status line names this unit.
- Counts: of 41 rows, working 3 (was 40 and 2); the rest unchanged.

## Checks

Fri 01 Jan 2027, 12:18 (EST). `uv run --frozen pytest tests/closure/test_null_filling.py -v`:

```
tests/closure/test_null_filling.py::test_a_write_replies_at_once_with_its_result_not_queued PASSED [ 33%]
tests/closure/test_null_filling.py::test_requests_resolve_in_the_order_they_arrive PASSED [ 66%]
tests/closure/test_null_filling.py::test_nothing_of_the_engine_is_loaded_and_it_runs_in_one_process PASSED [100%]

============================== 3 passed in 0.20s ===============================
```

`tests/scripts/test_record_pointers.py`, `test_research_record.py`, `test_trade_studies.py`, with `tests/test_unique_test_basenames.py` and `tests/test_no_state_at_import.py`: 285 passed. `ruff format --check .` and `ruff check .`: clean. The vocabulary check: exit 0 (13 terms, 43 allowed hits).
