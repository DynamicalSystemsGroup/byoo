# WP35-C8f: trace

The five crashes C8e's property test found (O-22 to O-26) fixed, the test's marker removed, and the halt (O-21) judged and traded, on the PM's message after C8e. One commit on branch `WP35-C8d`, after C8e's `1afa04fe7`; times from `TZ=America/New_York date`, Fri 01 Jan 2027.

**Read:** the PM's message; `matrix-c8e.md`; `carrier.py` (`attested`, `item`, `check_tx`, `tagged_only`, `_identify`, `carry`); `c5.py` (`_batch`); WP33's `fishery_app.decode` and `check_tx`; contracts C-B1.12, C-B5.2, C-B5.6, C-B5.29, C-B5.34 and C-P4.9, and the late reading in `adapter.md`'s refusals and `parts.md`. No new public source was needed: each fix is a form check where items are already checked. No private source was opened; no command was run in a reference clone.

**Calls:** (1) O-23 to O-26: four form lines in `attested` for a request (actor text, roles a list of text, both present, case text or none, as the review desk's assessments send none), so the forged check refuses each at CheckTx, PrepareProposal and ProcessProposal alike. (2) O-22: `item` catches the decode's TypeError as no form; `Carrier.check_tx` catches it from WP33's `check_tx` and refuses with code 1; `tagged_only` also leaves out an item of no form, since `C5App._batch` decodes what it keeps. WP33's files are not edited. (3) The halt: no stamp bound at ProcessProposal. A stamp is a fact of the game; the system of record's values overwrite the facts their update names, unjudged (C-B1.12); a late reading is a source instant under source-time closing (C-P4.9), a ledger slot rule; and C-B5.34's index is the rig's sequence, which no attachment value names. So the check would put one game's meaning in the node. O-21 is traded in `WP35-findings.md`, pick (b), the game's update bounding its span, a phase 4 input; the time bound on the base's call into a game's code goes to the PM for the ACE. (4) Size: code and tests 57 lines (`carrier.py` 11+ 3−, `test_c8e.py` 2−, `test_c8f.py` 41+).

**Runs:** `tests/test_c8f.py`, six cases, at 14:26:47 on C8e's code and again at 14:30:11 with the fixes reverse-applied: all six failed, with TypeError (unhashable list; O-22), TypeError (`'NoneType'` not iterable; O-23), KeyError `'actor'` and KeyError `'roles'` (O-24), TypeError (bad argument type, in the actuation event; O-25) and TypeError (unhashable dict; O-26). With the fixes, 14:30:34: with `test_c8e.py` (no marker), `test_c8d.py` and `test_c8c.py`, 14 passed. The explorer over seeds 0 to 39 of C8e's generator, 500 cases each (20,000 cases), 14:32:24 to 14:34:35: no crash.

**Checks** (the four pins; no CometBFT process left running):

```text
$ pytest -q -p no:cacheprovider notes/mission-3/research/reuse/roundtrip/coverage/tests   (14:34:35 to 14:37:58)
131 passed in 202.23s (0:03:22)
$ ruff format --check notes/mission-3/research/reuse/roundtrip/coverage: 71 files already formatted
$ ruff check --no-force-exclude carrier.py tests/test_c8e.py tests/test_c8f.py: All checks passed!
$ check_vocabulary.py --base .../coverage: no listed word (13 terms, 0 allowed hits)
$ test_no_local_paths.py, after git add: 2 passed
```
