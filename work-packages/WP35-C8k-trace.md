# WP35-C8k: trace

O-29 fixed, and the rig's file with held lines added to the property test, as C8i left them, on the PM's message after C8i. One commit on branch `WP35-C8d`, after C8i's `848deb235`; times from `TZ=America/New_York date`, Fri 01 Jan 2027.

**Read:** the PM's message; `c5.py` (`_formless`, `check_tx`, `process_proposal`, `_finalize`'s receipts); `carrier.py` (`_forged_tx`, `tagged_only`); WP33's `fishery_app` (its receipt form and `_finalize`, read only); the base's `settle`; contracts C-B5.6 and C-B5.29. No private source was opened; no command was run in a reference clone.

**Calls:** (1) O-29: `_formless` also flags a receipt whose case is not text or none, the same plain-value rule as O-26's request case. CheckTx refuses it with code 1, and its log now reads "no transaction of a known form", since it is no longer only for outside changes. `C5App._forged_tx` adds `_formless`, so PrepareProposal leaves such an item out. ProcessProposal already rejected any formless item. (2) The paths, probed in scratch for each case form (`{"bay": 1}`, `[1]`, `5`, `"bay"`) and key form (an object, a list, `10**400`), each followed by a signed request: on `C5App`, with and without the clock item, a client's path (CheckTx, PrepareProposal) and a second validator's raw block (ProcessProposal). After the fix every non-text case is refused and rejected, and `"bay"` is admitted. On `Worked` (route choice, stock gauging) nothing raised before or after: WP33's `_finalize` files a receipt as `(key, says)` on its one case. A key is only compared, so no key form raised. (3) The rig: a sixth application in the property test, the carrier on a new file in the carrier's temporary folder. The file holds `[1]`, `"x"` and one refusal record, with a nonce and an `until`. It is not opened first, so the held record is carried in each proposer's block (111 of 111 at seed 35). (4) Size: code and tests 27 changed lines (`c5.py` 8+ 4−, `test_c8e.py` 9+ 1−, `test_c8f.py` 4+ 1−).

**Runs:** the two new cases in `tests/test_c8f.py` at 15:31:18, before the fix. `[O-29 receipt's case]` failed with TypeError (unhashable list) at the validator's FinalizeBlock: its block now carries a signed harvest after the item, a line every case shares but that runs only where ProcessProposal accepts. `[O-29 on the clock]` failed because PrepareProposal proposed the receipt. With the fix, at 15:31:29: `test_c8f.py`, `test_c8d.py`, `test_c8e.py`, `test_c8i.py`, `test_c5.py` and `test_c7c.py` gave 36 passed. The property test passes at seed 35 in about 6 s. The explorer over seeds 0 to 39, 500 cases each (20,000 cases), each case under a 5 s alarm, 15:33:36 to 15:37:29: no crash and no halt.

**Checks** (the four pins; no CometBFT process left running):

```text
$ pytest -q -p no:cacheprovider notes/mission-3/research/reuse/roundtrip/coverage/tests   (15:38:50 to 15:42:09)
137 passed in 198.10s (0:03:18); no cometbft process after
$ ruff format --check notes/mission-3/research/reuse/roundtrip/coverage: 74 files already formatted
$ ruff check --no-force-exclude c5.py tests/test_c8e.py tests/test_c8f.py: All checks passed!
$ check_vocabulary.py --base .../coverage: no listed word (13 terms, 0 allowed hits)
$ test_no_local_paths.py, after git add: 2 passed
```
