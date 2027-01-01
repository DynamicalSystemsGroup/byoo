# WP35-C8c: trace

O-12 fixed, picked "fix" at WP35-S2 (`briefs/wp35-c8c-brief.txt`); branch `WP35-C8c` from dev at `e15472131`; times from `TZ=America/New_York date`, Fri 01 Jan 2027.

**Read:** the two briefs; `WP35-findings.md` (O-7, O-12); `carrier.py` (`attested`, `_past`, `forged`, `tagged_only`, `carrying`, `peeled`, `finalize_block`, `in_process`); `tests/test_c7c.py`, `test_c7f.py`, `test_c8.py`; `matrix-c8b.md`. No new public source was needed: the fix brings `tagged_only` into line with `peeled`, already traded. No private source was opened; no command was run in a reference clone.

**Calls:** (1) `tagged_only` drops forged items before it asks `_past`, as `peeled` and `carrying` do; `attested` refuses an `until` that is not an int, so such an item is left out. (2) FinalizeBlock is unchanged, with a comment: it runs only on committed blocks, each accepted by `peeled` (tag first), and a replay re-runs them; `in_process`, the stand-in, finalizes only what CheckTx admitted or `prepare_proposal` gave. (3) A bool `until` (O-7) passes `attested` and is judged past, with no error; O-7 is not changed.

**Runs:** `tests/test_c8c.py` failed on dev's code with `TypeError: '<' not supported between instances of 'str' and 'int'` in `_past` (before 13:36:16); after the fix it passed, with `test_c7c.py`, `test_c7f.py` and `test_c7g.py` (14 passed, 37.27 s).

**Checks** (the four pins; no CometBFT process left running):

```text
$ pytest -q -p no:cacheprovider notes/mission-3/research/reuse/roundtrip/coverage/tests   (to 13:39:50)
118 passed in 195.16s (0:03:15)
$ ruff format --check notes/mission-3/research/reuse/roundtrip/coverage: 65 files already formatted
$ ruff check --no-force-exclude carrier.py tests/test_c8c.py: All checks passed!
$ check_vocabulary.py --base .../coverage: no listed word (13 terms, 0 allowed hits)
$ test_no_local_paths.py, after git add: 2 passed
```
