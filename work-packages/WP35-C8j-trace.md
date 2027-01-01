# WP35-C8j: trace

O-21's pick (b) applied in the harness's own copy of stock gauging, on the ACE's call (WP35-decisions, his row after 14:58: (b)). One commit on branch `WP35-C8j`, cut from dev at `ade11d7bf`. Times are from `TZ=America/New_York date`, Fri 01 Jan 2027.

**Read:** `AGENTS.md`; `work-packages/briefs/wp35-common.txt` and `wp35-c8j-brief.txt`; O-21's row (`git show WP35-C8d:work-packages/WP35-findings.md`); `sequences/stock_gauging.py`; `tests/contract_examples/stock_gauging.py` (`carried`, `harvested`, the observation update); `c8.py` (`Worked`, `_valued`, `proved`); `carrier.py` (`Carrier`, `finalize_block`); `actors.py`; `tests/test_c8b.py`, and C8d's and C8e's tests on branch `WP35-C8d` for the in-process forms; the review's probe `<scratchpad>/c8def-review/probes/stamp_client.py`; contracts C-P1.9 (`parts.md`) and C-B2.5 (`bindings.md`). No new public source was needed, as in C8f: the design was traded in O-21, and this unit applies its pick in a few lines of the game's own code. No private source was opened; no command was run in a reference clone.

**Calls:**

1. **The bound is the run's own resolutions.** A stamp is a resolution of this run: `START` stamps 0, and each update stamps the resolution it runs at. So every stamp the game writes lies in 0 to n, and `spanned(stamp, n)` raises outside that range. The carry's loop is then bounded by the resolutions the run has already taken, whatever number a request or an attachment names. `ex.supplied` reads the raise as a code failure and refuses the move, as it already does for a level of `10**400` (C-B2.5).
2. **Why not a fixed span.** A fixed number of resolutions (for example, where the logistic law sits on its fixed point) would refuse an honest long gap, and the number would be the harness's choice, not the game's. A stamp after n has no meaning in the game's law either (a negative span carried nothing before), so it raises too.
3. **Where it sits.** It goes in the two updates that carry from a stamp, the harvest's and the observation update. The forecast carries over the interval asked (`over=1`), not from a stamp, so it is unchanged. `tests/contract_examples/stock_gauging.py` is not edited: it stays the phase 4 input, and its copy still stalls, which the matrix records as a known difference.
4. **The second validator's test runs on `Worked`, in process.** `open_season` is queued under (g), so the test settles it with a receipt item (key 0, "done") before the harvest. The harvest's attachment carries the bad stamp, and the decision refuses it as a code failure before `_valued` is reached. An honest stamp leaves the harvest queued, as before.
5. **Size:** code and tests 60 changed lines (`stock_gauging.py` 11+ 2−, `tests/test_c8j.py` 47+), at the stop.

**Runs:** `tests/test_c8j.py`, five cases. At 15:07:31, on today's code (the fix set aside as a patch, then applied again): 3 failed, 2 passed. The client's `-10**12` and the attachment's `-10**400` failed with "FinalizeBlock did not return in 5 s". The attachment's `10**400` failed on `['admitted', [], 'queued'] == FAILED`. Both honest cases passed. With the fix, at 15:07:53: `test_c8j.py`, `test_c8.py` and `test_c8b.py`, 21 passed.

**Checks** (the four pins; no CometBFT process left running):

```text
$ pytest -q -p no:cacheprovider notes/mission-3/research/reuse/roundtrip/coverage/tests   (15:10:27 to 15:13:49)
122 passed in 200.95s (0:03:20)
$ ruff format --check notes/mission-3/research/reuse/roundtrip/coverage: 65 files already formatted
$ ruff check --no-force-exclude sequences/stock_gauging.py tests/test_c8j.py: All checks passed!
$ check_vocabulary.py --base .../coverage: no listed word (13 terms, 0 allowed hits); the trace, the same
$ test_no_local_paths.py, after git add: 1 passed, 1 failed, on `work-packages/briefs/wp35-c8j-brief.txt:3` alone (the brief at the branch base, fixed on dev since); none of this unit's files
```
