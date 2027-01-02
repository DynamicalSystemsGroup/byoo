# WP36-T6: trace

The trade page for E4-G3, byoo's own write logged as observed (`work-packages/briefs/wp36-t6-brief.txt`; the ACE's call, `WP36-decisions.md`, Fri 01 Jan 2027, 19:52 (1)). Documents only: no code, `spec/` or contract change, and no node. Worktree `../byoo-wt/WP36-T6`, branch `WP36-T6`, cut from `dev` at `ca2b3e248`. Started Fri 01 Jan 2027, 19:56. No private source opened. The common brief is `work-packages/briefs/wp36-common.txt`.

## Read

`AGENTS.md`; the brief and `wp36-common.txt`; `WP36-decisions.md`, the rows of 19:22 (E4's fresh review), 19:44 (E4's rounds) and 19:52 (the call); WP40-T5's page (`notes/mission-3/games/trades/update-inputs.md`), the form followed; the closure's trade pages of T1 and T2. `spec/logical/binding.py` (`observation`); `spec/functional/base.py` (`Read`, `Receipt`, `settle`, `MoveResult`, `Event`, `Report`, `reported`, `entry`); `tests/support/world.py` (`EmulatedWorld`, `Sensor.news`, `Actuator.actuate`). C-B1's Interface, C-B1.4; C-B3's Interface, C-B3.1 to C-B3.3; C-B5.14, C-B5.16, C-B5.25, C-B5.27; C-K6; C-P4.1 to C-P4.7. The worker (`app/worker.py`, `worker_app.py`) and `coverage/c8.py` (the cursor read, `GameWorker`). `mitigations/worker.md`, section 6. By `git show`: `WP36-E4` at `1d2c63018` (`ledger.py`, `applied.py`, the fishery README's E4 run, the E4 trace with round 3, the closure README's C-K6 row and gap 22); `WP36-E3b` at `5e99fc4ab` (`reporting.py`); `WP36-E3c` at `1ea2a3ef7` (`hookups.py`). The candidate's section 4, item 25.

## Calls, each with its reason

1. **C-B3 has no receipt.** The brief asks whether C-B3's receipt carries the token. The receipt with the new token is C-B1's (its Interface, `bindings.md` line 19), settled by C-B5.27; C-B3 is the ledger. The page checks C-B1's, and says so.
2. **The receipt's token, as built.** `spec/`'s `Receipt`, `MoveResult` and `Report` carry none; nor does the worker's receipt transaction (`{"key", "says"}`); nor do the three hookups, whose `write` returns nothing. Each hookup's token is a count (Slack's keyed posts, GitHub's commits, Drive's returns), and each keeps the platform reply's identifier (`ts`, commit `sha`, file id) in `replies` only. So the fix is conformance to C-B1's Interface, not a meaning change.
3. **E4 moved during the unit.** Round 3 (`45312ebbf`, `1d2c63018`) landed at 19:52 to 19:58. Its `ledger.py` changes touch `check_export` and `check_slot` only, not the pipeline, and the probe was rerun on its files (19:59:34) with the same output as the earlier run on round 2's files (19:56:54). Its restated gap 22 says "no contract lets the sensor or the base tell byoo's write from an outside change"; the page names C-B1's receipt against it, for the PM to reword after the pick.
4. **The probe, in process on the base** (the session's scratch folder, `WP36-T6/probe_t6_own_write.py`, over E4's four fishery files copied there by `git show`). E4's `Ledgered` on `actors.on_base`; the kit `Sensor.news` patched in the process to keep the token each reported reading carried; byoo's own token per record taken from the emulated world after each actuated write (what C-B1's done receipt would carry). (a): a reported `stock_seen` whose token equals byoo's own is given actuated. (b): such reports dropped. (c): the exported texts searched for a token. A fourth run puts a regrowth (`grow`) between the restock and the next read. The brief's stock entries are the node's; the base numbers n6 and n7 where the node has n5 and n6 (F-4).
5. **(b) on the node.** Not probed: `c8.py`'s cursor read (lines 11 to 13) holds a record its changed list does not name from the state of play, so a filtered own write would leave the reading from before it. Given in the page as a reading.
6. **The working state.** (a) holds each written record's receipt token until it is next read. C-B5.16's list names no token; the page reads the token as the one C-B1's Interface has the base hold for resumable observation, and names this as the one reading the ACE rules on.
7. **A platform with no token.** C-B1's Interface gives every record a token, a digest where the platform has none, so the cases are a token that does not move (the hookup's C-B1.4 failure), a digest (the same-value limit `worker.md` names) and a receipt not yet come (observed, as today). No fifth provenance value is proposed.
8. **Pick (a), the ACE's call.** No clause's meaning moves under the reading in call 6; no proposed text. The page does not go to the chief engineer.
9. **No past trade reopened (02:22 (2)).** `worker.md`'s G-W2 rejects its option (c), a read-back after a restart, because a read-back cannot tell byoo's write from an outside change. Its case is a receipt lost before it commits, so no receipt's token is held, and (a) does not change that verdict.
10. **The folder.** The brief calls `notes/mission-3/closure/trades/` new; it already holds T1's and T2's pages, so the page joins them. The closure README is not edited: the PM indexes the page at the merge.

## The probe's output

Fri 01 Jan 2027, 19:59:34 to 19:59:34, exit status 0:

```text
== today: 12 entries; chains {'bay': True, 'no case': True}
  stock entries: n1 bay actuated 40.0; n2 bay observed 36.0; n6 bay actuated 12.0; n6 bay observed 12.0; n7 bay observed 17.0
  export's reader agrees: True
== option (a): 12 entries; chains {'bay': True, 'no case': True}
  stock entries: n1 bay actuated 40.0; n2 bay actuated 36.0; n6 bay actuated 12.0; n6 bay observed 12.0; n7 bay actuated 17.0
  export's reader agrees: True
== option (b): 10 entries; chains {'bay': True, 'no case': True}
  stock entries: n1 bay actuated 40.0; n6 bay actuated 12.0; n6 bay observed 12.0
  export's reader agrees: True
== option (a), regrowth after byoo's restock: 14 entries; chains {'bay': True, 'no case': True, 'cove': True, 'shoal': True}
  stock entries: n1 bay actuated 40.0; n2 bay actuated 36.0; n6 bay actuated 12.0; n6 bay observed 12.0; n7 bay observed 24.055; n7 cove observed 80.5; n7 shoal observed 34.375
  export's reader agrees: True
(c): an exported stock entry's text names a token: False
decisions and move states the same under (a) as today: True
same entries (kind, case, n), provenance aside: True
```

One line, n2's exported text under (c), is left out here; it holds the bundle's covered fields and the payload `{"stock": 36.0}`, and no token.

## Checks

Run at Fri 01 Jan 2027, 20:01:51 to 20:01:57, in the worktree, after `git add`:

```text
$ uv run --frozen ruff format --check notes/mission-3/closure/trades/own-write.md work-packages/WP36-T6-trace.md
2 files already formatted
$ uv run --frozen ruff format --check notes/mission-3/closure
15 files already formatted
$ uv run --frozen python scripts/check_vocabulary.py --terms scripts/vocabulary-prose-terms.txt --allow scripts/vocabulary-prose-allow.txt
vocabulary: no listed word in spec, tests, notes/mission-2/architecture/contracts, notes/mission-3, notes/directions (13 terms, 43 allowed hits)
$ uv run --frozen python scripts/check_vocabulary.py --terms scripts/vocabulary-prose-terms.txt --base notes/mission-3/closure
vocabulary: no listed word in notes/mission-3/closure (13 terms, 0 allowed hits)
$ uv run --frozen pytest tests/scripts/test_no_local_paths.py tests/scripts/test_record_pointers.py -q
7 passed in 0.76s
```

The vocabulary check's output names the folders by their absolute paths; they are shortened here to keep local paths out of the record.

## Fix round 1 (Fri 01 Jan 2027, from 20:08): the fresh review's fixes (PM15)

The fresh review passed T6 with fixes. The ACE accepts (a) once they are in and reads the held token as C-B1's existing per-record token, so no clause moves (`WP36-decisions.md`, 20:05). The same row corrects the brief's C-B3 to C-B1, as call 1 above reads it. Each old text was checked before replacement: each occurred once, as given.

1. **F1a** (section 3, (a)): the token is the new token of byoo's own *done* receipt; a mismatch or a declined receipt carries the current token, is never held and matches nothing.
2. **F1b** (section 8, items 2 and 3): only a done result or a done late receipt carries byoo's token; the base holds one token per written record, the latest done receipt's by sequence index, replaced by a later one, cleared at the record's next reading, and established after a restart from the receipts the rig holds.
3. **F2** (section 6): a token that does not move is the hookup's C-B1.1 failure, and so C-B1.4's, with no fallback in the base; an outside rewrite of the same value moves no digest, so it is no change noticed and no outside change is logged actuated (C-K6.6).
4. **F3** (section 6): a new bullet for a token reused (it fails C-B1.1 and the stale test) and for two done writes before a read (only the later token held; the earlier report observed).
5. **F4** (section 4, (c)): the token as a bundle field may be a declared covered extension (C-B3, item (b)) or a new schema version (C-B3.14); (c)'s "Whose" is the ACE's as a covered extension, else his, and it loses on C-B3.2 and C-K6.6 either way.
6. **F5** (section 8, item 5): an edit in place is not phase 4's: Drive's is E3c's recorded defect, and Slack's (the count misses an edit of byoo's post; E3b) is a new defect, reported to the PM for a fix unit now.
7. **F6** (section 4, (a)'s C-K6.6 cell): C-K6.6's first sentence speaks of an outside change, which byoo's own write is not.

Lines (`git diff --numstat`, the trace beside): `own-write.md` 10 added, 9 removed: 19 against the 60 stop, over the estimate of about 14 because F3 adds a line and each of the nine replaced lines counts once each way.

Checks, 20:08:41 to 20:08:46, after `git add`:

```text
$ uv run --frozen ruff format --check notes/mission-3/closure/trades/own-write.md work-packages/WP36-T6-trace.md
2 files already formatted
$ uv run --frozen python scripts/check_vocabulary.py --terms scripts/vocabulary-prose-terms.txt --allow scripts/vocabulary-prose-allow.txt
vocabulary: no listed word in spec, tests, notes/mission-2/architecture/contracts, notes/mission-3, notes/directions (13 terms, 43 allowed hits)
$ uv run --frozen python scripts/check_vocabulary.py --terms scripts/vocabulary-prose-terms.txt --base notes/mission-3/closure
vocabulary: no listed word in notes/mission-3/closure (13 terms, 0 allowed hits)
$ uv run --frozen pytest tests/scripts/test_no_local_paths.py tests/scripts/test_record_pointers.py -q
7 passed in 0.86s
```

## Fix round 2 (Fri 01 Jan 2027, from 20:10): the ACE's ruling recorded (PM15)

1. **The ruling** (`WP36-decisions.md`, 20:05: the held token is C-B1's existing one, no clause moves). Section 7 now says the ACE read it so, citing his row, and the sentence sending the page to the chief engineer on another reading is dropped. Section 4's C-B5.16 cell reads "the ACE's call (20:05): C-B1's held token, no clause moves". Each old text was checked and occurred once.

Lines (`git diff --numstat`, the trace beside): `own-write.md` 2 added, 2 removed.

Checks, 20:10:43 to 20:10:48, after `git add`: `ruff format --check` on both files, 2 files already formatted; the vocabulary check with `--allow`, no listed word (43 allowed hits), and on `notes/mission-3/closure`, 0 hits; `test_no_local_paths.py` and `test_record_pointers.py`, 7 passed.
