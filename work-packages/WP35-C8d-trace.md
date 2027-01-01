# WP35-C8d: trace

Four crashes S2's fresh review reproduced (O-6, O-18 to O-20), fixed under the ACE's call of 09:55 (`WP35-decisions.md`; the 09:24 call is the review bound), as `briefs/wp35-c8d-brief.txt` says. Branch `WP35-C8d`, cut from WP35-C8c at `c55c23652`; times from `TZ=America/New_York date`, Fri 01 Jan 2027.

**Read:** the two briefs; `WP35-findings.md` (O-4 to O-6, O-12, O-13); the reviewer's probe scripts; `carrier.py` (`attested`, `_once`, `carrying`, `peeled`, `_link`), `c8.py` (`Worked.process_proposal`, `_finalize`, `_valued`), `c5.py` (`C5App`, `_outside`), M7f's `replay_g.py` (`decode`, `Proposed.process_proposal`, `_finalize`) and WP33's `fishery_app.decode`; `tests/test_c8.py`, `test_c7f.py`, `test_c5.py`; contracts C-B1.4, C-B3.8, C-B5.29 and C-B5.34. No new public source was needed: each fix is a form check where the block is already checked, traded at S2. No private source was opened; no command was run in a reference clone.

**Calls:** (1) O-6: `attested` holds a record's `kinds` and `names` to strings, so a NaN-named record is forged at CheckTx and ProcessProposal alike. A held record the rig's file gives in that form is left out of the proposal by `_once`, which drops forged items, so the proposer does not stall on its own block (checked by a probe: proposed `[]`, the block accepted). (2) O-18: ProcessProposal (`Worked`) holds an attachment's keys to strings; FinalizeBlock is unchanged. (3) O-19: the item before a request must be an attachment, checked before M7f's `Proposed` reads it, which is not edited. (4) O-20: `C5App` refuses an outside change whose value is not `{case: {fact: value}}` at CheckTx (code 1, as WP33's no known form) and rejects it at ProcessProposal. Inner values of the right form (NaN, a list, text, an unknown case or fact) were probed in process and raise nothing: no further gap. (5) The optional `_valued` line is left out: code and tests reach 59 lines without it; it goes to a new unit (the probe: a gauge of `10**400` raises OverflowError there, reachable only by a second validator's attachment).

**Runs:** `tests/test_c8d.py`, five cases, first at 13:50:03 and again on the final test at 13:55:14 with the code reverse-applied to C8c's: all five failed, with ValueError (NaN, not JSON compliant), TypeError (`'<'` between str and int), AttributeError twice (`'bool'` has no `get`) and AttributeError (`'int'` has no `items`). With the fixes: 5 passed, and with `test_c8.py`, `test_c5.py` and `test_c7f.py` 25 passed at 13:55:16 (107.04 s).

**Checks** (the four pins; no CometBFT process left running):

```text
$ pytest -q -p no:cacheprovider notes/mission-3/research/reuse/roundtrip/coverage/tests   (13:57:09 to 14:00:30)
123 passed in 200.00s (0:03:19)
$ ruff format --check notes/mission-3/research/reuse/roundtrip/coverage: 67 files already formatted
$ ruff check --no-force-exclude c5.py c8.py carrier.py tests/test_c8d.py: All checks passed!
$ check_vocabulary.py --base .../coverage: no listed word (13 terms, 0 allowed hits)
$ test_no_local_paths.py, after git add: 2 passed
```
