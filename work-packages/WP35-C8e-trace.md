# WP35-C8e: trace

`_valued`'s overflow fixed, and a property test over every decode path, on the PM's two messages (the second under the ACE's call widening the unit; `WP35-decisions.md`). One commit on branch `WP35-C8d`, after C8d's `460fcfe04`; times from `TZ=America/New_York date`, Fri 01 Jan 2027.

**Read:** the PM's messages; `WP35-findings.md` (O-13); `c8.py` (`_valued`), `spec/functional/base.py` (`supplied`), `spec/logical/declarations.py` (`writes`), `sequences/stock_gauging.py` (`carried`); `carrier.py`, `c5.py` and `replay_g.py` as C8d read them; WP33's `fishery_app.decode` and `worker_app.py`'s actuation event. No new public source was needed: the fix follows `ex.supplied`, and the property test uses the stdlib alone (no new dependency). No private source was opened; no command was run in a reference clone.

**Calls:** (1) `_valued` catches any Exception, as `supplied` turns any failure of a game's code into a code failure: the values are none. (2) The test is at `_valued`: played in process with receipts, a harvest block whose attachment carries a gauge of `10**400` is refused by FinalizeBlock's own resolution (code failure) before `_valued`, and `10**300` or `1e308` are admitted with no raise; so the block cannot show the overflow, and the unit case does, as the review's probe did. (3) The property test, seed 35 and 500 cases (about 3 s), plays a client's items (CheckTx, PrepareProposal's filters, the proposer's block) and a second validator's block, with requests and records signed under the key. It finds crashes, so, as the PM's rule says when the test alone nears the cap, it is committed xfail strict and the fixes go to C8f; the five crashes and their reproductions are in `matrix-c8e.md`, found by a scratch explorer over seeds 0 to 39 of this generator (crashes 1 to 3) and 0 to 79 of an earlier draft (4 and 5 too), and each reproduced by hand. (4) A halt, not a raise, found on the way (stock gauging's `carried` on a huge negative `stamp`) is listed there too, for the PM. (5) Size: code and tests 82 lines (`c8.py` 1+ 1−, `test_c8d.py` 9+, `test_c8e.py` 71+), over the 60-line cap: the property test alone could not be brought under 49 lines and still cover what the PM listed.

**Runs:** the overflow test failed on `460fcfe04`'s code at 14:06:46 with `OverflowError: int too large to convert to float`, and passed at 14:06:55 with the fix (with `test_c8b.py`, 11 passed). The property test with `--runxfail`: seed 35, cases 231 (TypeError, unhashable list: crash 1) and 290 (TypeError, int not iterable: crash 2); in the suite, XFAIL.

**Checks** (the four pins; no CometBFT process left running):

```text
$ pytest -q -p no:cacheprovider notes/mission-3/research/reuse/roundtrip/coverage/tests   (14:20:09 to 14:23:27)
124 passed, 1 xfailed in 197.78s (0:03:17)
$ ruff format --check notes/mission-3/research/reuse/roundtrip/coverage: 69 files already formatted
$ ruff check --no-force-exclude c8.py tests/test_c8d.py tests/test_c8e.py: All checks passed!
$ check_vocabulary.py --base .../coverage: no listed word (13 terms, 0 allowed hits)
$ test_no_local_paths.py, after git add: 2 passed
```
