# WP36-E3a2: trace

The base and the block reading an adversarial engine alike (PM15's new unit after E3a's delta review of rounds C to E; the common brief's rules hold). Worktree `../byoo-wt/WP36-E3a2`, branch `WP36-E3a2`, cut from WP36-E3a's tip `d1096dcd8`. The first time recorded from `date` was Fri 01 Jan 2027, 19:50:59.

## Read

PM15's message (the six cases, their causes and the fix); the reviewer's tested diffs and patched copies in the session scratchpad (`rev-e3a3/e3a3-fix-oracle.diff`, `e3a3-fix-tests.diff`, `e3a3-node.py`), read and not copied whole; `fishery/oracle.py` and `tests/test_oracle.py` as E3a left them; `WP36-E3a-trace.md`.

## Calls, each with its reason

1. **The cause.** The base read an engine's output with the numbers' own `>=` and `len()`, and the proposer recorded `float(x)` and iterated unbounded, outside its guard. So a float subclass whose `>=` says true read admitted on the base and malformed on the node, one whose `__float__` gives 7 read 1 and 7, a row misstating its length read differently or made a 12.5 MB record, and a row or output whose items raise was a code failure on the base and raised out of `PrepareProposal` on the node, stopping the run.
2. **The fix, one reading for both.** `measure(x)` reads a number, not a bool, once as `float(x)` under `try`, and gives it where finite and non-negative, else None; `real` is `measure(x) is not None`. `_items(xs, n)` reads at most `n + 1` items of a list or tuple, and none where they cannot be read. `_row` and `checked` are bounded by `_items`, `_row` mapping `measure`. `_ask` records `checked`'s own reading, each row its floats or `"no row"`, so the block holds exactly what the base reads; `_number`, `_held` and the `json` import are deleted. `assemble` reads the bound through `measure`, and the name's last fallback is `type.__dict__["__name__"].__get__(type(oracle))`, past any metaclass.
3. **Tests first.** The classes `Nameless`, `Ge`, `Seven`, `Row` and `Unreadable`; `test_c_b2_4_the_base_and_the_block_read_an_adversarial_output_alike`, over seven cases, each record under 100 bytes and the node's reading the base's; `Nameless` in `test_c_b2_3`; and `test_c_b2_4_adversarial_rows_read_alike_through_the_node`, planted rows (`ADVERSE`) through the node beside the base. `--tb=line`, since pytest's traceback formatting raises on `Nameless`. Failing on `d1096dcd8`, in process:

```text
E   ZeroDivisionError: division by zero
E   ZeroDivisionError: division by zero
notes/mission-3/closure/fishery/tests/test_oracle.py:71: ZeroDivisionError: division by zero
E   assert [None, (-1.0, 0.0)] == [None, None]
      At index 1 diff: (-1.0, 0.0) != None
notes/mission-3/closure/fishery/tests/test_oracle.py:187: assert [None, (-1.0, 0.0)] == [None, None]
E   assert [(7.0, 0.0), (1.0, 0.0)] == [(7.0, 0.0), (7.0, 0.0)]
      At index 1 diff: (1.0, 0.0) != (7.0, 0.0)
notes/mission-3/closure/fishery/tests/test_oracle.py:187: assert [(7.0, 0.0), (1.0, 0.0)] == [(7.0, 0.0), (7.0, 0.0)]
E   assert [None, (0.0, 0.0, 0.0)] == [None, None]
      At index 1 diff: (0.0, 0.0, 0.0) != None
notes/mission-3/closure/fishery/tests/test_oracle.py:187: assert [None, (0.0, 0.0, 0.0)] == [None, None]
E   assert [None, (0.0,)] == [None, None]
      At index 1 diff: (0.0,) != None
notes/mission-3/closure/fishery/tests/test_oracle.py:187: assert [None, (0.0,)] == [None, None]
E   AssertionError: assert 12500002 < 100
notes/mission-3/closure/fishery/tests/test_oracle.py:185: AssertionError: assert 12500002 < 100
E   RuntimeError: no items
notes/mission-3/closure/fishery/tests/test_oracle.py:100: RuntimeError: no items
E   RuntimeError: no items
notes/mission-3/closure/fishery/tests/test_oracle.py:100: RuntimeError: no items
FAILED notes/mission-3/closure/fishery/tests/test_oracle.py::test_c_b2_3_each_fault_refused_at_assembly_naming_the_oracle[nameless]
FAILED notes/mission-3/closure/fishery/tests/test_oracle.py::test_c_b2_4_the_base_and_the_block_read_an_adversarial_output_alike[says not negative]
FAILED notes/mission-3/closure/fishery/tests/test_oracle.py::test_c_b2_4_the_base_and_the_block_read_an_adversarial_output_alike[7 as a float]
FAILED notes/mission-3/closure/fishery/tests/test_oracle.py::test_c_b2_4_the_base_and_the_block_read_an_adversarial_output_alike[3 as 2]
FAILED notes/mission-3/closure/fishery/tests/test_oracle.py::test_c_b2_4_the_base_and_the_block_read_an_adversarial_output_alike[1 as 2]
FAILED notes/mission-3/closure/fishery/tests/test_oracle.py::test_c_b2_4_the_base_and_the_block_read_an_adversarial_output_alike[2.5M as 2]
FAILED notes/mission-3/closure/fishery/tests/test_oracle.py::test_c_b2_4_the_base_and_the_block_read_an_adversarial_output_alike[a row]
FAILED notes/mission-3/closure/fishery/tests/test_oracle.py::test_c_b2_4_the_base_and_the_block_read_an_adversarial_output_alike[output]
8 failed, 27 deselected in 1.38s
```

   and through the node (level 86 raised out of `PrepareProposal`, so the call was never committed):

```text
E   RuntimeError: broadcast_tx_commit?tx=0x7b2272657175657374223a207b22616374696f6e223a202270726f6a656374222c202263617365223a2022626179222c2022706172616d73223a207b226c6576656c73223a20223836227d2c20226964656e74697479223a206e756c6c2c20226163746f72223a2
E   RuntimeError: no items
notes/mission-3/closure/fishery/tests/test_oracle.py:100: RuntimeError: no items
FAILED notes/mission-3/closure/fishery/tests/test_oracle.py::test_c_b2_4_adversarial_rows_read_alike_through_the_node
1 failed, 34 deselected in 6.73s
```

4. **Documents.** The C-B2 row: the base and the block reading each alike, with the planted run through the node; C-B2.3's text names the probe until WP28-T2 applies his ruling of 19:30. The S10 row counts 35 tests. The node run, the tests and the adversarial run re-pasted in `fishery/README.md`.

## Checks

The node run of 19:52:10 to 19:52:24, exit status 0, its output the same as at `cb371463d`; `test_oracle.py -v --tb=line`, 19:52:24 to 19:52:47, `35 passed in 22.12s`; the adversarial run through the node, 19:52:57 to 19:53:05, 6 calls, 0 differ, the replay the same, exit status 0. Each node was started and stopped by its own PID; the CometBFT left after the red node run was another unit's (parent: the adapter's tests), and was not touched.

```text
$ uv run --frozen ruff format --check notes/mission-3/closure
16 files already formatted
$ uv run --frozen ruff check --no-force-exclude notes/mission-3/closure
All checks passed!
$ uv run --frozen python scripts/check_vocabulary.py --terms scripts/vocabulary-prose-terms.txt --base notes/mission-3/closure
vocabulary: no listed word in notes/mission-3/closure (13 terms, 0 allowed hits)
$ uv run --frozen pytest tests/scripts/test_no_local_paths.py -q
2 passed in 0.33s
```


## Round A: a fault or an engine of any name (PM15's fresh review, required)

From 20:09:04. The reviewer's diffs (`rev-e3a2/e3a2-fix-oracle.diff`, `e3a2-fix-tests.diff`) were read. `_ask` read `type(failed).__name__[:80]`: a fault whose metaclass makes its name raise stopped the proposer, and a name of a megabyte, or one that slices to itself, went into the clock item whole. `named(x)` reads the type's name past any metaclass as plain text of at most 80 characters (`str.__str__`); `shown(x)` gives `reprlib.repr` as plain text of at most 80, else "a <name>". `assemble` reads the engine's name under `try`, `named(oracle)` the fallback, and its bound refusal shows `shown(declared)`; `_ask` records `{"raised": named(failed)}`. Tests first: the `Unnamed` metaclass (reused by `Nameless`), `Sly(str)`, `Fault` and `Vast`; a sly name in `test_c_b2_3`, `Nameless()` as a bound in `test_c_b2_6`, and `test_c_b2_5_a_fault_of_any_name_is_a_code_failure_on_the_base_and_in_the_block` (a record under 100 bytes; both sides code failure). Failing on `7e322775d`:

```text
E   RuntimeError: no form
E   test_oracle.Fault
E   ZeroDivisionError: division by zero
E   assert 1048590 < 100
E   ZeroDivisionError: division by zero
FAILED notes/mission-3/closure/fishery/tests/test_oracle.py::test_c_b2_3_each_fault_refused_at_assembly_naming_the_oracle[sly]
FAILED notes/mission-3/closure/fishery/tests/test_oracle.py::test_c_b2_5_a_fault_of_any_name_is_a_code_failure_on_the_base_and_in_the_block[unnamed]
FAILED notes/mission-3/closure/fishery/tests/test_oracle.py::test_c_b2_5_a_fault_of_any_name_is_a_code_failure_on_the_base_and_in_the_block[a 1 MB name]
FAILED notes/mission-3/closure/fishery/tests/test_oracle.py::test_c_b2_6_a_bound_longer_than_the_custodian_s_is_refused_at_assembly[nameless]
4 failed, 1 passed, 34 deselected in 0.21s
```

After the fix, `test_oracle.py -v --tb=line`, 20:09:25 to 20:09:48: `39 passed in 22.14s`, re-pasted (the tests block) in `fishery/README.md`. Documents: S10 counts 39 tests; the C-B2 row's C-B2.5 clause adds a fault of any name. **Over the stop:** +62 and -9 outside the re-paste and trace (the reviewer's estimate was about 52); the excess is the prescribed test classes. Each node was started and stopped by its own PID.

```text
$ uv run --frozen ruff format --check notes/mission-3/closure
16 files already formatted
$ uv run --frozen ruff check --no-force-exclude notes/mission-3/closure
All checks passed!
$ uv run --frozen python scripts/check_vocabulary.py --terms scripts/vocabulary-prose-terms.txt --base notes/mission-3/closure
vocabulary: no listed word in notes/mission-3/closure (13 terms, 0 allowed hits)
$ uv run --frozen pytest tests/scripts/test_no_local_paths.py -q
2 passed in 0.71s
```


## Round B: one reader of plain types (PM's default, the ACE's condition)

From 20:10:25. **PM's default:** no engine code runs past the bound (C-B2.6). `measure` read any `int | float` through its `__float__`, and `_items` any list or tuple through its `__iter__`, both on the proposer's thread after `Bounded` had returned: a subclass whose `__float__` sleeps ran there unbounded. `measure` now reads `float(x) if type(x) in (int, float) else math.nan`, catching only OverflowError; `_items` reads `tuple(islice(xs, n + 1)) if type(xs) in (list, tuple) else ()`, with no `try`.

**The ACE's condition** (PM15's relay, 20:10): the base and the node apply the same plain-type rule through one reader, shown alike on each excluded kind in process and through the node; stop if `spec/`'s own reading admits what the node refuses. Read first: on the execute path `spec/` reads no number of its own. `components.oracle_calls` hands the process hook's output through as raw (`spec/logical/components.py`, the `Scoped` branch), and the game's `interpret` (`typed`) takes it (the metric-evaluation fill). The base's hook (`hooked`) and the block's (`OracleApp._hook`, `_ask`) both read through `checked`, so there is one reader. `ex.measured`, which admits any int or float subclass, serves only the metric path (the measures ell_i, C-P3.3), not an execute. No stop; `spec/` unchanged.

Tests first: `Seven` reads None (id "subclass"); `KINDS`, a float subclass, an int subclass, a Decimal, a list subclass and a tuple subclass, otherwise well formed, in the in-process test (ids by kind, plus a list-subclass output) and planted through the node at levels 81 to 85 beside 89, 99, 88 and 86, each read malformed; and `test_c_b2_6_reading_an_output_runs_no_engine_code_after_the_bound` (a slow `__float__`, "no row" within twice the bound). Failing on `e5b158157` (the Decimal case already passed: it was never an `int | float`):

```text
E   assert [(7.0, 0.0), (7.0, 0.0)] == [None, None]
E   assert [(1.0, 0.0), (1.0, 0.0)] == [None, None]
E   assert [(1.0, 0.0), (1.0, 0.0)] == [None, None]
E   assert [(0.0, 0.0), (0.0, 0.0)] == [None, None]
E   assert [(0.0, 0.0), (0.0, 0.0)] == [None, None]
E   assert [(0.0, 0.0), (0.0, 0.0)] == [None, None]
E   AssertionError: assert ['7,0', 'malf...', '1,0', ...] == ['malformed m... output', ...]
E   AssertionError: assert [[1.0, 0.0]] == ['no row']
FAILED notes/mission-3/closure/fishery/tests/test_oracle.py::test_c_b2_4_the_base_and_the_block_read_an_adversarial_output_alike[subclass]
FAILED notes/mission-3/closure/fishery/tests/test_oracle.py::test_c_b2_4_the_base_and_the_block_read_an_adversarial_output_alike[81]
FAILED notes/mission-3/closure/fishery/tests/test_oracle.py::test_c_b2_4_the_base_and_the_block_read_an_adversarial_output_alike[82]
FAILED notes/mission-3/closure/fishery/tests/test_oracle.py::test_c_b2_4_the_base_and_the_block_read_an_adversarial_output_alike[84]
FAILED notes/mission-3/closure/fishery/tests/test_oracle.py::test_c_b2_4_the_base_and_the_block_read_an_adversarial_output_alike[85]
FAILED notes/mission-3/closure/fishery/tests/test_oracle.py::test_c_b2_4_the_base_and_the_block_read_an_adversarial_output_alike[a list subclass output]
FAILED notes/mission-3/closure/fishery/tests/test_oracle.py::test_c_b2_4_adversarial_rows_read_alike_through_the_node
FAILED notes/mission-3/closure/fishery/tests/test_oracle.py::test_c_b2_6_reading_an_output_runs_no_engine_code_after_the_bound
8 failed, 7 passed, 31 deselected in 14.87s
```

After the fix, `test_oracle.py -v --tb=line`, 20:12:08 to 20:12:36: `46 passed in 27.31s`. The planted run, 20:12:53 to 20:13:07: 11 calls, 0 differ; each planted level malformed on both sides; replay same, same, same. Both are re-pasted in `fishery/README.md`, with level 89's prose (a float subclass) and the kinds 81 to 85. Documents: S10 counts 46 tests; the C-B2 phrase reads "one reader: a measure a plain int or float, read once, a row or output a plain list or tuple". **Over the stop:** +62 and -20 outside the re-pastes and trace (the estimate was about 30); the excess is the ACE's five kinds in both tests. Each node was started and stopped by its own PID.

```text
$ uv run --frozen ruff format --check notes/mission-3/closure
16 files already formatted
$ uv run --frozen ruff check --no-force-exclude notes/mission-3/closure
All checks passed!
$ uv run --frozen python scripts/check_vocabulary.py --terms scripts/vocabulary-prose-terms.txt --base notes/mission-3/closure
vocabulary: no listed word in notes/mission-3/closure (13 terms, 0 allowed hits)
$ uv run --frozen pytest tests/scripts/test_no_local_paths.py -q
2 passed in 0.58s
```


## Round C: the reading within the bound (PM15's structural re-cut; the ACE approved it)

From 20:33:12. **The re-cut and why:** E3a2's delta review found round B's reader still running engine code in the proposer. `type(x) in (...)` compares with `==`, which a metaclass answers: True made the engine's value read as a number; a raise crashed the node ("CometBFT exited"). An output, item or fault with a `__del__` ran when released; and `spec/`'s `_named` formatted a fault's metaclass `__name__` on the base, so a slow one stalled it. This is the third round of the same class: engine code running after the bound. So PM15 re-cut it structurally rather than patching each case. The reviewer's `rev-e3a2b/e3a2b-fix-tests.diff` and `e3a2b-adversarial.py` were read; the tests here are my own.

- **Within the bound:** `Bounded`'s thread does the engine's call and `checked` on its output. A fault becomes `Failed(named(fault))`, byoo's own class carrying the plain name, and the engine could not say becomes TimeoutError. After the bound, only values byoo built cross: plain tuples of floats, `Malformed`, a `Failed`, or TimeoutError. Both the base's hook and the node's raise `Failed`, so `spec/`'s `_named` reads only byoo's class.
- **Identity:** `type(x) is int or type(x) is float`, and the same for list and tuple.
- **`held`:** each call's raw answer or fault, so none is released (no `__del__`) in the proposer or the base.
- **One reader, the ACE's point 1:** `hooked` is `lambda s: bounded(tuple(it.now for it in s.items))` (`oracle.py` line 267). `OracleApp._ask` is `rows = self.oracle(states(p))` (line 304), with `self.oracle` the same `face()`. Both go through `Bounded.__call__`, whose thread reads (`out = checked(len(batch), raw := self.oracle(batch))`, line 85). The test `test_c_b2_4_the_base_and_the_block_read_an_adversarial_output_alike` asks one `Bounded` from both sides and asserts `app.oracle.asked[1] == 2` (test line 245).
- **`held`, the ACE's point 2:** its growth is named in the C-B2 row as a stand-in, not bounded in code. It holds one entry per call for the rig's life (in the rig, the steps' batches; a custodian that runs long needs a release off the proposer's thread). No section 4 number of the candidate applies: `held` is own code's cost of S10's pick A, as `late` is, and not a `spec/` defect.
- **`spec/`'s `_named` on other callers** (a fault's type name read and formatted wherever `ex.supplied` catches one) is the ACE's base defect 26; `spec/` is unchanged.
- **Round B's pasted red run** shows ids from before the final test text: `[81]`, `[82]`, `[84]`, `[85]` and `[a list subclass output]`, where the committed test names them `a float subclass` and so on (`SHOWN`).

Tests first:
- `Says` and `Denies` as KINDS 87 and 90, in process and planted through the node;
- a `Slowly` fault (a metaclass `__name__` that sleeps) in the C-B2.5 test, timed on both sides;
- `Kept` (a `__del__`) in the C-B2.6 test;
- the in-process and block-record tests now ask through a `Bounded`.

Failing on `69b847194` (the node test's failure is the `Denies` row crashing the proposer):

```text
E   assert [(1.0, 0.0), (1.0, 0.0)] == [None, None]
E   ZeroDivisionError: division by zero
E   assert (1069097.516387833
E   RuntimeError: broadcast_tx_commit?tx=0x7b2272657175657374223a207b22616374696f6e223a202270726f6a656374222c202263617365223a2022626179222c2022706172616d73223a207b226c6576656c73223a20223930227d2c20226
E   ZeroDivisionError: division by zero
E   assert (1069113.095992083
FAILED notes/mission-3/closure/fishery/tests/test_oracle.py::test_c_b2_4_the_base_and_the_block_read_an_adversarial_output_alike[says]
FAILED notes/mission-3/closure/fishery/tests/test_oracle.py::test_c_b2_4_the_base_and_the_block_read_an_adversarial_output_alike[denies]
FAILED notes/mission-3/closure/fishery/tests/test_oracle.py::test_c_b2_5_a_fault_of_any_name_is_a_code_failure_on_the_base_and_in_the_block[slow]
FAILED notes/mission-3/closure/fishery/tests/test_oracle.py::test_c_b2_4_adversarial_rows_read_alike_through_the_node
FAILED notes/mission-3/closure/fishery/tests/test_oracle.py::test_c_b2_6_reading_an_output_runs_no_engine_code_after_the_bound[released]
5 failed, 45 passed in 30.05s
```

`test_c_b2_6_the_game_s_shorter_bound_through_the_node_and_no_stall` read `late` as `(ok, out)` pairs. Its entries are now read rows, so its check changes by one line.

After the fix:
- `test_oracle.py -v --tb=line`, 20:35:27 to 20:35:58: `50 passed in 30.30s`.
- The reviewer's `e3a2b-adversarial.py`: 20 of 20 the same, no stall, no engine code run after the call, none at gc. The old `e3a2-adversarial.py`: 34 of 34 the same, no stall.
- The main run, 20:36:22 to 20:36:36: identical to the pasted one (10 calls, 0 differ; replay same, same, same; 2 late answers).
- The planted run, 20:36:36 to 20:36:51: 13 calls, 0 differ.

All are re-pasted in `fishery/README.md`, the main run by its times only. Documents:
- S10 counts 50 tests.
- The C-B2 phrase reads "the engine's call and the reading of its output both within the bound; after it, only values byoo built".
- The C-B2 row names `held` as a stand-in.
- The planted-run prose adds 87 and 90.

**Over the stop:** +65 and -35 outside the re-pastes and trace (the estimate was about 55). Each node of mine was started and stopped by its own PID. A CometBFT node seen during the red run belonged to another session's `test_ledger.py` run and was left alone.

```text
$ uv run --frozen ruff format --check notes/mission-3/closure
16 files already formatted
$ uv run --frozen ruff check --no-force-exclude notes/mission-3/closure
All checks passed!
$ uv run --frozen python scripts/check_vocabulary.py --terms scripts/vocabulary-prose-terms.txt --base notes/mission-3/closure
vocabulary: no listed word in notes/mission-3/closure (13 terms, 0 allowed hits)
$ uv run --frozen pytest tests/scripts/test_no_local_paths.py -q
2 passed in 0.44s
```


## Round D: the engine's own copy of its batch (round C's delta review)

From 20:54:40. The review found one path left. The engine was handed byoo's own dicts, so what it wrote into its batch was read, or released, in byoo's thread after the bound: through the rig, a planted `__del__` stalled 1.5 s in MainThread and in PrepareProposal. Also, a `BaseException` fault escaped `call()`. The reviewer's `rev-e3a2c/` diffs were read.

The change:
- `Bounded` hands the engine `given = tuple(map(dict, batch))`, its own copy, never read by byoo.
- It catches `BaseException`.
- It holds `(given, raw)` for each call that returns.
- The docstring says so.

Test first: `test_c_b2_7_what_the_engine_writes_in_its_batch_stays_with_it`, over `writes` (a slow-to-release value left in its batch) and `leaves` (the same, then a `BaseException`). It checks that the batch is unchanged, that nothing of the engine's is released within twice the bound, and that both sides read alike. Failing on `11a81b48c`:

```text
E   AssertionError: assert {'stock': 30.... 0x10b0527e0>} == {'stock': 30.0}
E   AssertionError: assert {'stock': 30.... 0x10b8eb4a0>} == {'stock': 30.0}
FAILED notes/mission-3/closure/fishery/tests/test_oracle.py::test_c_b2_7_what_the_engine_writes_in_its_batch_stays_with_it[writes]
FAILED notes/mission-3/closure/fishery/tests/test_oracle.py::test_c_b2_7_what_the_engine_writes_in_its_batch_stays_with_it[leaves]
2 failed, 50 deselected in 1.84s
```

After the fix, `test_oracle.py -v --tb=line`, 20:54:51 to 20:55:27: `52 passed in 32.85s`, re-pasted. The main and planted runs were not re-run, and their pastes stand. Documents:
- S10 counts 52 tests.
- C-B2.5 reads "a fault of any name or class".
- C-B2.7 adds what the engine writes in its batch.
- The stand-in clause is replaced as PM15 gave it: `held` and `late` grow for the rig's life, and the engine's part is the candidate's other phase 4 inputs.

Within the stop: +42 −7 outside the re-paste and trace.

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


## The merge of dev (after round D)

`09fadcac8` merges `dev` at `9b42f8ad4` into `753f51f82`. The closure README conflicted in two hunks, resolved by union:
- E3a2's S10 and C-B2 rows, which `dev` had not changed since the merge base;
- `dev`'s S11 to S13 and C-B3 rows, which E3a2 had not changed.

The counts line stays `dev`'s. Checks, 20:56:27 to 20:57:03:

```text
Fri Jan  1 20:56:27 EST 2027
....................................................                     [100%]
52 passed in 32.37s
Fri Jan  1 20:57:03 EST 2027
24 files already formatted
All checks passed!
vocabulary: no listed word in notes/mission-3/closure (13 terms, 0 allowed hits)
2 passed in 0.47s
```

## Round E: a returned call released off the proposer's thread (the ACE, via PM15)

From 20:58:34. **Why:** `held` gained an entry for every returned call, so the rig's memory grew with every oracle call in normal play. That is a phase 3 defect, fixed now. PM15 accepted the estimate (+34 −9) before any of it was written.

The change:
- A module-level `RELEASE` queue, drained by a daemon thread named "releaser" that empties each entry (`RELEASE.get().clear()`).
- The call's thread makes the engine's copy of its batch itself (`given`). After it answers, it hands `[given, raw]` to the queue, deleting its own references first, so the last reference is dropped in the releaser's thread. This holds for every returned call, late or not, and for a fault as well as an answer.
- `held` is gone. What is still kept: a stuck call's thread, and `late`, which holds only values byoo built.
- **At the rig's exit**, the releaser is a daemon: entries still on the queue are dropped with the process and their finalizers don't run. The docstring of `RELEASE` says so.

Test first: `test_c_b2_6_each_returned_call_is_released_off_the_caller_s_thread`, over `returns` (a fresh `Noted` measure each call) and `drops` (a fresh `Dropped` fault each call, PM15's second check). It makes 200 calls and asserts all 200 are released, each in "releaser". Failing on `09fadcac8`: the returned objects were never released (`held`), and the raised ones were released in MainThread.

```text
E   AssertionError: assert [] == ['releaser', ...eleaser', ...]
E   AssertionError: assert ['MainThread'...nThread', ...] == ['releaser', ...eleaser', ...]
FAILED notes/mission-3/closure/fishery/tests/test_oracle.py::test_c_b2_6_each_returned_call_is_released_off_the_caller_s_thread[returned]
FAILED notes/mission-3/closure/fishery/tests/test_oracle.py::test_c_b2_6_each_returned_call_is_released_off_the_caller_s_thread[raised]
2 failed, 52 deselected in 10.32s
```

After the fix, `test_oracle.py -v --tb=line`, 20:59:16 to 20:59:52: `54 passed in 35.02s`. That includes round D's `test_c_b2_7_what_the_engine_writes_in_its_batch_stays_with_it`, with nothing of the engine's released in MainThread (PM15's first check). The tests block is re-pasted; the main and planted runs were not re-run, and their pastes stand.

**A re-paste slip, caught before the commit:** my helper replaced the last tests block in `fishery/README.md`, which since the merge is `dev`'s own section's (19:54:59 to 19:55:41). I restored the file and replaced E3a2's block by its label.

Documents:
- S10 counts 54 tests.
- The C-B2 stand-in clause gives the new state: returned calls released off the proposer's thread; stuck calls' threads and late answers kept for the rig's life; the engine's part being the candidate's other phase 4 inputs item (`dev`'s `notes/mission-3/design/candidate.md`, section 4, "Other phase 4 inputs"), which caps them and releases what the cap drops off the proposer's thread.

+59 −8 outside the re-paste and trace: 67 by additions plus removals, over the stop; the ACE accepted it.

```text
$ uv run --frozen ruff format --check notes/mission-3/closure
24 files already formatted
$ uv run --frozen ruff check --no-force-exclude notes/mission-3/closure
All checks passed!
$ uv run --frozen python scripts/check_vocabulary.py --terms scripts/vocabulary-prose-terms.txt --base notes/mission-3/closure
vocabulary: no listed word in notes/mission-3/closure (13 terms, 0 allowed hits)
$ uv run --frozen pytest tests/scripts/test_no_local_paths.py -q
2 passed in 0.53s
```


## Round F: the rig's exit, `SEEN`, and what the releaser does not cover (the delta review of D and E)

From 21:23:58. The review's verified fixes are in `rev-e3a2de/`; I read them and wrote my own.

The change:
- `_release(entries=RELEASE)` holds the queue in the daemon thread's own frame. At the rig's exit, clearing the module's globals no longer releases the queued entries on MainThread.
- `SEEN` is now `deque(maxlen=64)`, so the recording stub keeps the last 64 batches and the rig's memory stays flat.
- `RELEASE`'s docstring names what is not covered: an engine object in a reference cycle is freed by Python's cyclic collector in whichever thread runs it, the proposer's included; and a finalizer that never returns stalls the releaser, the queue then growing for the rig's life.

Test first: `test_c_b2_6_what_is_still_queued_at_the_rig_s_exit_is_dropped_with_it`, a subprocess rig whose engine's finalizer never returns. The first call's finalizer stalls the releaser; the second call's entry stays queued at exit. The test asserts no "MainThread" in stdout, with `timeout=10` and `check=True`.

My first version was racy: the releaser could still be inside `print` when MainThread finalized, so the subprocess died with SIGABRT ("could not acquire lock for <_io.BufferedWriter name='<stdout>'> at interpreter shutdown") about half the time, fix or no fix. The reviewer's version in `rev-e3a2de/` shared the race. The script now waits until the first finalizer has printed before it exits; with the fix, 8 of 8 runs were clean. With the final text, on `c9470d67c` (its `oracle.py` put back for the one run, then mine restored), the second entry was released on MainThread and hung:

```text
notes/mission-3/closure/fishery']' timed out after 10 seconds
FAILED notes/mission-3/closure/fishery/tests/test_oracle.py::test_c_b2_6_what_is_still_queued_at_the_rig_s_exit_is_dropped_with_it
1 failed, 54 deselected in 10.19s
```

After the fix:
- `test_oracle.py -v --tb=line`, 21:26:17 to 21:26:52: `55 passed in 34.71s`, re-pasted by its label;
- the other closure fishery tests (`test_applied`, `test_declaration`, `test_ledger`, `test_slots`): `93 passed in 106.91s (0:01:46)`.

The main and planted runs were not re-run, and their pastes stand. Documents:
- S10 counts 55 tests.
- The C-B2 row's memory clause adds `SEEN`'s last 64 and the exit, and names what is not covered. The cyclic case is shown by the review's runs, in process and through the node, not by a test.

The report's exact wording for that clause was not in `rev-e3a2de/`, so the clause is mine, written from PM15's three points. Round E's count line above is corrected. The numstat was sent to PM15 before the commit. PM15 accepted it at 49, the clause included.

```text
$ uv run --frozen ruff format --check notes/mission-3/closure
24 files already formatted
$ uv run --frozen ruff check --no-force-exclude notes/mission-3/closure
All checks passed!
$ uv run --frozen python scripts/check_vocabulary.py --terms scripts/vocabulary-prose-terms.txt --base notes/mission-3/closure
vocabulary: no listed word in notes/mission-3/closure (13 terms, 0 allowed hits)
$ uv run --frozen pytest tests/scripts/test_no_local_paths.py -q
2 passed in 0.72s
```

No private source opened.
