# WP35-C8i: trace

The review's F4 (O-28) fixed and C8e's property test widened, on the PM's message after C8f's review round. One commit on branch `WP35-C8d`, after `6483ce2bb`; times from `TZ=America/New_York date`, Fri 01 Jan 2027.

**Read:** the PM's message; the reviewer's scratch prototypes (the widened property and the survey probe; not committed, and no path to them written here); `c5.py` (`_hook`, `_ask`, `prepare_proposal`, `process_proposal`, `_finalize`); harbour's `Oracle`; the base's `settle` and `CANNOT_SAY`; contract C-B2.5. No private source was opened; no command was run in a reference clone.

**Calls:** (1) O-28: `_ask` catches any raise from the oracle but TimeoutError and carries it in the clock item as `{"raised": ...}`; `_hook` raises it at FinalizeBlock, where `ex.supplied` types it a code failure. The marker is an object with the one key `raised`, so an oracle's object answer with other keys still reads as an answer. A proposer could put it for any execute, as it can put none today. (2) The property test: a survey, a receipt naming a case, and every request route's and stock gauging's sequences send, as items; `Worked` on stock gauging; each application opened first with a signed `open_season` block (`opened`, which `test_c8i.py` reuses); the clock application on a fixed source (`lambda: 1.0`), since on the wall clock a fresh validator's opening came after the proposer's instant and it rejected every proposed block (74 of 74 at seed 35); a clock item with random answers at the head of some blocks; a 5 s alarm per case, a halt failing with its seed and case; `-10**400` dropped from the leaves, so stamps stay in stock gauging's normal range (O-21's halt is C8j's test). (3) Size: code and tests 58 changed lines (`c5.py` 6+ 1−, `test_c8e.py` 31+ 8−, `test_c8i.py` 14+). (4) Left for the next unit, at the cap: O-29's fix and test (about 9 lines: a receipt's case held to text or none in `_formless`, tried in scratch), and the rig's file with held lines as a property-test application.

**Runs:** `tests/test_c8i.py` failed first at 15:04:44 on C8f's code, with TypeError (`'>'` between text and int) and OverflowError (int too large to convert to float), both in PrepareProposal; with the fix, it passes. At 15:18:55, with `c5.py` put back to C8f's and the final tests: the same two failures, and the property test passes at seed 35 (it does not reach F4 there). The explorer over seeds 0 to 39, 500 cases each (20,000 cases), each case under a 5 s alarm: on C8f's `c5.py` with an earlier generator (no fixed clock source, no random clock answers), 4 min 24 s, one crash, F4 itself (seed 5, case 70; TypeError in harbour's oracle at PrepareProposal); with the fix and the final generator, 15:19:15 to 15:22:51, no halt and one crash, O-29 (seed 30, case 34; TypeError, unhashable dict, in the base's `settle` at the proposer's FinalizeBlock on `C5App`). A scratch probe then confirmed O-29's reach: a receipt whose case is `{"bay": 1}` or `[1]`, admitted at CheckTx, then a signed harvest, raises at FinalizeBlock; a case of `"bay"` does not.

**Checks** (the four pins; no CometBFT process left running):

```text
$ pytest -q -p no:cacheprovider notes/mission-3/research/reuse/roundtrip/coverage/tests   (15:24:26 to 15:27:44)
135 passed in 197.37s (0:03:17); no cometbft process after
$ ruff format --check notes/mission-3/research/reuse/roundtrip/coverage: 73 files already formatted
$ ruff check --no-force-exclude c5.py tests/test_c8e.py tests/test_c8i.py: All checks passed!
$ check_vocabulary.py --base .../coverage: no listed word (13 terms, 0 allowed hits)
$ test_no_local_paths.py, after git add: 2 passed
```
