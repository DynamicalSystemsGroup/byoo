# WP31-U6a: trace of the frozen list's named fixes

These are the fixes named for WP31-U6 when the ACE froze WP31's list after U4n, from the brief `work-packages/briefs/wp31-u6a-brief.txt`. Basis: the defects mandate; the U4m and U4n reviews; the stack round's "Named for WP31-U6" (`work-packages/WP31-U4n-trace.md`). Contracts: C-K2.3, C-P1.13, C-K6, C-K7.5. Built on `WP31-U6a` from dev at `6c056f401`. Started Thu 31 Dec 2026 at 18:19 and finished at 18:24. 28 added hand lines in `spec/` and `tests/` (spec 15, tests 13), under the cap of 60.

| Fix | Clause | Change | Where | Test |
|---|---|---|---|---|
| 1 | C-K2.3, C-K6 | An entry fits its record's shape only if it also has as many fields as the shape declares (`len(e) == len(cls.fields)`). A named tuple built around its constructor with too few or too many fields now reads cannot be determined with the shape's reason in both layers, in the guards, the metrics and the rerun, and never raises | `spec/functional/examples/traceability.py` (`_Of.fits`) | Two rows join the logical comparison list, compared port for port in both layers: "an evidence entry cut short", `({"evidence": {"R1": Ev cut to ("e",)}}, REVISED, ("R1", "R2"))`, and "a requirements entry cut short", `({"evidence": EVIDENCE}, {"R1": Req cut to (0.9,)}, ("R1",))`. One row joins the functional stored-record test: evidence whose `R1` entry is cut short, keyed after a well-shaped `R2`. Red on `6c056f401`: IndexError, `tuple index out of range`, at `changed` (line 160) from `rerun_record` in Log, for both logical rows; the functional row's submit gave no warning (the record read as fitting). Green here |
| 2 | C-K2.3, C-P1.13 | The shape describes what it found. `_Of.found(value)` gives the value's type name and, for a mapping, its first entry in `sorted(key=str)` order that does not fit, by its key and its type's name, never a value: "dict whose entry 'R1' is of type int". The functional `_misfit` asks the declared shape for it; the logical `_misfit` asks `getattr(shape, "found", _named)(value)`, so every other shape keeps today's reason. Both layers give the same reason | `spec/functional/examples/traceability.py` (`_Of.found`, `_misfit`), `spec/logical/components.py` (`_misfit`, on its existing line) | The logical comparison reads the reason as the type's name plus, for a mapping, " whose entry 'R1' is of type <entry's type>". The functional stored-record rows for a mapping now expect "dict whose entry 'R1' is of type int" (and "... Ev" for the cut entry). Red on `6c056f401`: the reason read "a value of the shape dict, not a mapping of ..." in the six earlier mapping rows of the logical list and in two of the functional test (the two cut rows failed first by fix 1's red). Green here. The rows whose record is not a mapping (a list, text, none) keep their reasons and were green throughout |
| 3 | C-K7.5 | Held, not done: see below | — | — |
| 4 | C-B5.10 | Not done: see below | — | — |
| — | — | WP31-U4n-trace.md gains a line: "never raises" now holds as written, with the probe below | `work-packages/WP31-U4n-trace.md` | (record) |

The probe: `rerun_record` over the 100 pairs of ten requirements records and ten evidence records of other shapes (none, empty, a list, text, an entry with no revision, well-shaped, a revision or value as text, an entry cut short, an entry with a field too many, and ids of mixed types with an empty entry) raised none.

Targeted tests run green here: both layers' traceability and eligibility example tests, the FA-1 invariants and expected-metric tests, `test_logical_components.py`, `test_logical_oracle_answer.py`, `test_contract_shapes.py`, `test_contract_couplings.py` and `tests/scripts/test_examples_anchors.py` (477 passed); `test_check_vocabulary.py`, `test_unique_test_basenames.py` and the two vocabulary script tests (315 passed). `ruff format --check` and `ruff check` are clean on `spec/` and `tests/`, and both vocabulary checks pass. No anchor moved: no anchor points into either traceability module, and the components change keeps its line.

## Held and not done

| Fix | Why | What it needs |
|---|---|---|
| 3: `socket.gaierror` in `CANNOT_SAY` | Built and green, then held. The exception can be named only through its module, and the module's name is a section 8 avoided word: the prose check flagged both spec lines and both test lines, and the brief bars section 8 words on `spec/` and `tests/` lines. No other standard-library name reaches the class. The build also had to place the import beside `CANNOT_SAY`, not at the top of `spec/functional/base.py`: an import at the top moves five line anchors into the base (`Belief`, `MoveResult`, `entry`, `intact`, `check_chain`), each of which points at its symbol's first line | A call by the PM or the ACE: either allow the module's name in `spec/functional/base.py` and `tests/contract_examples/test_contract_couplings.py` (two rows in `scripts/vocabulary-prose-allow.txt`, the reason being that it names the standard library's module, not the avoided sense), or leave the fix out. The build is 7 hand lines (spec 4, tests 3): the import with its reason beside `CANNOT_SAY`, the tuple and its docstring, and a third cause, the resolver's error, in the couplings test of what times out or cannot be reached. Red on `6c056f401` there: `code failure`, not cannot be determined. C-K7.5 says "could not be reached" and names no exception type, so whether an unresolved name is one is the PM's reading, a low-level call |
| 4: tests for an execute measure and a directional measure that raise | Optional. "U4k N3" has no record in the repository: the U4k trace names only the expected-metric execute's raising measure as untested (its judgement calls), and the eligibility tests already drive "a measure that raises" under their variants. The target is not clear enough to build without guessing | The test the PM means, named by file and test |

PM14's call: fix 3 is dropped, not held, since naming the resolver's error needs a section 8 word on spec/ and tests/ lines and the widening is not needed; fix 4 is dropped, since its target is not clear. Recorded Thu 31 Dec 2026 at 18:33.

## Judgement calls

| Call | Reason |
|---|---|
| `found` gives "dict whose entry 'R1' is of type int", with no leading article, and "of type" for the entry | The phrase fills the slot after "a value of the shape", where `_named` gives a bare type name ("dict"), so a leading "a" would read "the shape a dict". "Is a int" and "is a Ev" are ungrammatical; "is of type" takes every name without choosing an article |
| The key is shown by its `repr`; the entry by its type's name only | The key is an id, which the rerun already shows; the entry's value is never shown, as the reasons promise |
| The functional `_misfit` calls `SHAPE[fact].found(value)` directly, not through `getattr` | Every functional shape is an `_Of`, so a fallback would never run. The logical `_misfit` reads shapes of every game, so it falls back to `_named` |
| The test's cut entry is built with `tuple.__new__` (named `CUT` in each test) | It is how a named tuple is built around its constructor, as the brief's row writes it; naming it keeps each row on one line |

## Review round

The review of `df7957680` passed with fixes: one finding blocked, a regression from `found`. Folded in one commit on it, red first. Built Thu 31 Dec 2026, finished at 18:33. 29 added hand lines in `spec/` and `tests/` this round (spec 19, tests 10), 57 in the unit, under the cap of 60.

| Finding | Change | Where | Test |
|---|---|---|---|
| 1 (blocked) | `found` gives the type's name alone where no entry misfits or a key cannot be shown: it picks the first misfitting key by `min(..., key=_order)` and shows it inside a guard. On `6c056f401` the reason read "the shape dict"; on `df7957680` both layers' `_misfit` raised | `spec/functional/examples/traceability.py` (`_Of.found`) | Two functional stored-record rows, evidence `{U: 5}` and requirements `{U: 3}`, expecting "dict", where `U` is a text key whose `str` and `repr` raise. Red on `df7957680`: ZeroDivisionError (the key's `__str__`) at `found` (line 481), from `_misfit` in the state check, in both rows |
| 2 (predates) | One helper, `_order`, gives an id's text, or `""` where that cannot be read; `changed` (twice) and `rerun_record` order by it, in place of `key=str`. This replaces WP31-U4n's `key=str` call, so its "never raises" holds over ids whose text cannot be read | `spec/functional/examples/traceability.py` (`_order`, `changed`, `rerun_record`) | The mixed-ids test reads `changed({U: Req(1.0, 2)}, {U: ev}) == (U,)` and `rerun_record({U: 3}, {})["rerun"] == (U,)`; a logical comparison row, "a requirement's id that cannot be shown", `({"evidence": EVIDENCE}, {U: 3}, (U,))`, asserts the rerun in both layers. Red on `df7957680`: ZeroDivisionError at `changed` (line 160), and at `found` (line 481) in the logical row. With `found` fixed and only the rerun's ids on `key=str`, the logical row raised at `rerun_record` (line 525) |
| 3 | PM14's call recorded above | this trace | (record) |
| 4 | `components._misfit` carries a comment on its line: `found` is the record shape's own description. The line does not move | `spec/logical/components.py` | `tests/scripts/test_examples_anchors.py` green |

`U` is a subclass of text, so the ledger can still log a payload holding it: an id with no canonical form at all makes Log's entry raise `TypeError` from the base's `canonical`, out of `resolve` in both layers, as it does on dev (a defect predating this unit, fixed in WP31-U6c). The probe now covers 156 pairs, keys that cannot be shown included, with no raise.

Targeted tests run green here: the same files as above (480 passed) and the vocabulary and basename tests (315 passed). `ruff format --check` and `ruff check` are clean on `spec/` and `tests/`, and both vocabulary checks pass.

No private source opened.
