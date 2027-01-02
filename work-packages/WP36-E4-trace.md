# WP36-E4: trace

The ledger and the logs through the node on the extended fishery (`work-packages/briefs/wp36-e4-brief.txt` and `wp36-common.txt`). Worktree `../byoo-wt/WP36-E4`, branch `WP36-E4`, cut from `dev` at `8070aa307`. No private source opened.

## Read

The two briefs; `notes/mission-3/closure/README.md`; `fishery/` (`applied.py`, `slots.py`, `declaration.py`, their tests and `README.md`); `WP36-decisions.md`; `WP36-E2-trace.md`; studies S5 (`ledger.md`) and S11 (`logs.md`); C-P4 (`parts.md`), C-B3 (`bindings.md`), C-K5 and C-K6 (`couplings.md`); PC3 and EV-3 to EV-21 (`whole-design-review.md`, `research/reuse/evidence.md`); `coverage/matrix-c7c.md`; the candidate's section 4; the mitigations README, sections 2 and 9; `spec/functional/base.py` (the envelope to `call_line`), `spec/logical/components.py` (`raise_events`, `ledger_rules`), `spec/logical/listing.py`, `spec/logical/declarations.py` (`EventKind`, `LogRule`); the harness's `carrier.py`, `game_app.py`, `actors.py`, `app/fishery_app.py`; `tests/support/world.py` (`Sensor`).

## Calls, each with its reason

1. **Shared lines touched.** `applied.py`, `Run.__init__` and its docstring (13 lines): two optional arguments, `slot` (the ledger slot's rules and kinds, E1b's by default) and `reports` (a gauge's report kind, none by default), since E1b's run fixed both. E1b's and E2's tests pass unchanged (15 passed, 19:05:04 to 19:06:11). `closure/README.md`: the rows S5, S11, PC3, C-P4, C-K5, C-K6 and C-B3, the counts line, gaps 14 to 16, and an E4 section. `fishery/README.md`: an E4 section appended.
2. **WP35's mitigations.** Those the ledger needs are merged and already in the harness: M3's record linked in the chain of no case (C7c), M7c's entries at a receipt (C7). Taken in by running on the carrier and on E1b's worker path, not rebuilt.
3. **The slot.** Process rules with the position before the move (C-K5.4); one domain kind, the stock, raised by an actuated write or reported by the census gauge (C-K6.6); the base's refusal and measurement named directly (C-P4.2), so each assessment is recorded (WP37-N1), with the game's version and the metric vector's (C-B3.3). A survey kind is declared with no rule, to show C-K5.5.
4. **The logs.** `Logged`, a carrier subclass, hands `spec/`'s act line (`listing._act_line`, reused rather than copied) to the sink at each resolution, and a refusal at entry's line when its record links, since its hash is known only then. A failing sink is caught as S11's answer 4 says.
5. **The export.** One JSON line per entry with the text its hash is over, so a reader with `json` and `hashlib` alone recomputes each hash and reads case and link from the text, not from the fields beside it.
6. **Two gaps, new (02:22 (1)), reported to the PM.** E4-G1: `spec/`'s `entry` takes provenance from the event's kind, so a game-declared kind raised by an actuation is logged observed (C-B3.2, C-K6.6); no item of the candidate's section 4 covers it. E4-G2: the ledger slot has no coupling form, and a log rule on an unknown kind is read as a base event (C-K5.3, C-K6.3); under section 4's base defect 13. Both stand in the application (the pipeline's provenance; `check_slot`).
7. **Statuses.** S5 and S11 working. PC3 stand-in (default 4); no section 4 item causes it, reported to the PM. C-K5 and C-K6 stand-in, citing base defect 13 and E4-G1. C-B3 stays working in part: C-B3.18's version 2 sequence fields (`spec/`'s `COVERED` holds version 1 only), C-B3.14 and C-B3.13's pipeline go to E4b; C-P4's rules closed by time (gap 9) too. The ACE's standing addition (cite the section 4 item) is folded into each stand-in row.
8. **Missing rows turned:** S5 to working, S11 to working, PC3, C-K5 and C-K6 to stand-in; C-B3 working in part, more clauses working. Counts: working 7, working in part 18, stand-in in part 2, stand-in 6, missing 8, of 41.

## Checks

The run of 19:07:07 to 19:07:49, exit status 0, and `test_ledger.py -v`, 19:10:18 to 19:11:00, `17 passed in 41.07s`, are pasted in `fishery/README.md`.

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

## Fix round 1 (Fri 01 Jan 2027, 19:27 to 19:34): the export's reader and the documents

The fresh review passed E4 with fixes, in two rounds; this is the first, about 45 lines.

1. **The reader refuses what it cannot read** (the 09:55 rule). `check_export` reads each line (its parse, the covered fields, the hash, the shown fields) in one `try`; a `ValueError`, `TypeError`, `KeyError`, `IndexError`, `AttributeError` or `RecursionError` returns the chains so far with `("export",)` failing at the line's place, a key no case can be, since JSON gives no tuple.
2. **The shown fields.** A line holds only if its kind, case and provenance are the text's.
3. **Anchors.** Each line's hash is kept as its chain's last before a failed chain's lines are skipped; after the loop every chain with lines or an anchor is reported, so an anchored chain dropped whole fails at 0 unanchored, and an anchor after an earlier failure gives `anchored` as `check_chain` does.
4. **Tests** (`test_ledger.py`): eleven malformed lines, each a typed result (not JSON, a JSON non-object, no id, non-canonical text, an unhashable case, a surrogate, deep nesting, None, and a kind, case or provenance shown unlike its text); the clean anchor, the dropped anchored chain and the anchor after a failure, each against `spec/`'s `check_chain`, added to the export's test.
5. **Documents** (`closure/README.md`): S5 and S11 to working in part, naming the rest (E4b; E5); the counts line (working 5, working in part 20); PC3 cites the candidate's section 4, N4; E4-G1 cited as the candidate's base defect 21 in the C-K6 and C-B3 rows and the E4 section, and added to the base defects; C-B3 adds C-B3.4 and C-B3.5 and narrows C-B3.16 to act; C-P4 names C-P4.5, C-P4.6, C-P4.7 and C-P4.1's deviation clause with the unit of each; E4-G3, new (02:22 (1)), in the C-K6 row and gap 22, with the worker path's landings still logged observed. C-P4.5 in the base's own rules is named by no unit: reported to the PM.

Failing first, the old `ledger.py` put back for the run only (19:30:35 to 19:31:18): `12 failed, 16 passed in 41.96s`. The export's test failed at the dropped chain (`KeyError: None`); the malformed lines crashed with `JSONDecodeError`, `TypeError` (a non-object, None), `KeyError: 'id'`, `IndexError`, `TypeError: unhashable type: 'list'`, `UnicodeEncodeError` and `RecursionError`, and the three shown fields held. Each anchor case in process, before and after:

```text
== old ledger.py
clean anchor: agrees
dropped anchored chain: DIFFERS: reader None; check_chain Chain(ok=False, position=0, anchored=False)
anchor after a failure: DIFFERS: reader Chain(ok=False, position=3, anchored=None); check_chain Chain(ok=False, position=3, anchored=True)
== ledger.py
clean anchor: agrees
dropped anchored chain: agrees: reader Chain(ok=False, position=0, anchored=False); check_chain Chain(ok=False, position=0, anchored=False)
anchor after a failure: agrees: reader Chain(ok=False, position=3, anchored=True); check_chain Chain(ok=False, position=3, anchored=True)
```

After (19:29:46 to 19:30:28): `28 passed in 41.25s`. E1b's, E2's and E1a's tests (19:32:29 to 19:33:37): `53 passed in 66.71s`.

Lines (`git diff --numstat`, the trace beside): `ledger.py` 20 added or rewritten, 18 removed; `test_ledger.py` 29 added; `README.md` 10 rewritten or added, 8 removed: 59 against the 60 stop.

## Fix round 2 (Fri 01 Jan 2027, 19:35 to 19:39): `check_slot` and the re-paste

1. **`check_slot`** wraps its body (now `_refusals`) so a `TypeError` or `AttributeError` becomes a `ValueError` naming the ledger slot: a rule that is no `LogRule`, rules or events that are None, an unhashable kind or field. A rule whose fields are a string is refused; a rule with `derive` is refused as outside the check (F-3); a rule with fields None is checked against its kind's declared `EventKind.fields`, the payload it logs.
2. **Tests** (`test_ledger.py`): eight plants over the declaration with the stock kind declaring `position`: fields None on the domain rule, a bare string, `derive`, a rule that is a string, None rules, None events, an unhashable kind and an unhashable field.
3. **The re-paste** (`fishery/README.md`): `ledger.py`'s run, 19:36:14 to 19:36:56, exit status 0, its output the same as the 19:07 run's line for line, so only its time changed; `test_ledger.py -v`, 19:36:56 to 19:37:37, `36 passed in 40.92s`, pasted whole.

Failing first (19:35:09 to 19:35:10): `8 failed, 8 passed, 20 deselected in 0.27s`; fields None, the string and `derive` did not raise, and the malformed plants raised `AttributeError: 'str' object has no attribute 'kind'`, `TypeError: 'NoneType' object is not iterable` (rules, events) and `TypeError: unhashable type: 'list'` (kind, field). After (19:35:37 to 19:35:38): `16 passed, 20 deselected in 0.21s`. E1b's, E2's and E1a's tests (19:37:52 to 19:38:58): `53 passed in 66.04s`.

Lines (`git diff --numstat`, the trace beside): `ledger.py` 15 added, 1 removed; `test_ledger.py` 24 added: 39 of code and tests. The re-paste adds 37 and removes 18 in `fishery/README.md` (the run's time, and the test list, whose every line's percentage moves): 76 with it, over the 60 stop, reported; without the pasted output, 39.

## Checks after the rounds

```text
$ uv run --frozen ruff format --check notes/mission-3/closure
16 files already formatted
$ uv run --frozen ruff check --no-force-exclude notes/mission-3/closure
All checks passed!
$ uv run --frozen python scripts/check_vocabulary.py --terms scripts/vocabulary-prose-terms.txt --base notes/mission-3/closure
vocabulary: no listed word in notes/mission-3/closure (13 terms, 0 allowed hits)
$ uv run --frozen pytest tests/scripts/test_no_local_paths.py -q
2 passed in 0.63s
```

## Fix round 3 (Fri 01 Jan 2027, 19:52 to 19:58): the delta review's six fixes (PM15)

1. **F1.** `check_export` reads an anchor of None as no anchor, as `check_chain` does.
2. **F2.** The line's id, hash and predecessor are read before a failed chain's line is skipped, so a line with none in a failed chain is refused as `("export",)`.
3. **F3.** `_refusals` refuses fields or observation variables given as a string (or bytes).
4. **F4.** A rule with fields None over a kind that derives its payload is refused as outside the check (F-3).
5. **F5.** `BASE_KINDS`, the base's own event kinds: a rule among the ledger slot's own naming another kind is refused (E4-G2).
6. **F6** (`closure/README.md`): E4-G3 restated in the C-K6 row, gap 22 and the E4 section as `spec/`'s observation reporting every record a sensor returns as changed (C-B1.4), the base's own write included, a `spec/` and contract gap to the ACE as a candidate item; the citation names `mitigations/worker.md` section 6, since the page has several options (c). The C-P4 row gives C-P4.5's closure, C-P4.7 and C-P4.13 to E4b, and lists C-P4.13 apart from the rules closed by time.

Tests first, each red before its fix: the whole file (19:52:36 to 19:53:18), `4 failed, 35 passed`; F1's anchor of None (`{None: …} == {'bay': …}`), F5's `refusals` and F3's and F4's plants (`DID NOT RAISE ValueError`). F2's assertion follows F1's in the export's test, so it ran red after F1's fix alone (19:53:24 to 19:53:38): `KeyError: ('export',)`. After (19:53:47 to 19:54:29): `39 passed in 41.46s`. The tests re-pasted in `fishery/README.md`, the run of 19:54:59 to 19:55:41, `39 passed in 41.47s`; `ledger.py`'s run (19:55:41 to 19:56:22) gave output the same as round 2's line for line, so its paste stands. E1b's, E2's and E1a's tests (19:56:29 to 19:57:35): `53 passed in 65.63s`.

Lines (`git diff --numstat`, the trace and the re-paste beside): `ledger.py` 13 added, 4 removed; `test_ledger.py` 13 added; `closure/README.md` 4 rewritten: 30 against the 60 stop. The re-paste adds 36 and removes 33.

```text
$ uv run --frozen ruff format --check notes/mission-3/closure
16 files already formatted
$ uv run --frozen ruff check --no-force-exclude notes/mission-3/closure
All checks passed!
$ uv run --frozen python scripts/check_vocabulary.py --terms scripts/vocabulary-prose-terms.txt --base notes/mission-3/closure
vocabulary: no listed word in notes/mission-3/closure (13 terms, 0 allowed hits)
```

## Merge of dev after gate pm15-35 (Fri 01 Jan 2027, 20:11)

`git merge --no-ff dev` (dev at `92eacf3de`, E3a on it), on PM15's word. Two files conflicted, resolved by union. `closure/README.md`: S10 and C-B2 rows from E3a, S11 and C-B3 from E4 (dev's S11 and C-B3 were the merge base's); E3a's section before E4's. `fishery/README.md`: E3a's section and pastes before E4's, each whole. The counts line recounted from the table, reading each of the 41 rows' status cell by its first words (working, working in part, stand-in in part, stand-in, missing): working 5; working in part 20; stand-in in part 2; stand-in 8; missing 6 (S12, S13, the three hookups, T2). The merge base's 13 missing, less E3a's two (S10, C-B2) and E4's five (S5, S11, PC3, C-K5, C-K6), is 6, which agrees.

## WP36-T6 merged, and E4-G3 restated on its pick (Fri 01 Jan 2027, 20:12)

`git merge --no-ff WP36-T6` (tip `38d52b300`), on PM15's word: it adds only `closure/trades/own-write.md` and `work-packages/WP36-T6-trace.md`. T6 finds that C-B1's receipt carries the new token, so round 3's "no contract lets the sensor or the base tell byoo's write from an outside change" no longer held. In `closure/README.md`: the C-K6 row's E4-G3 sentence and gap 22 now say the write is logged only as observed because no built receipt carries C-B1's new token (`spec/`'s `Receipt`, the worker's receipt, the three hookups), and that `trades/own-write.md` picks (a), the engine taking a report whose token equals byoo's done receipt's as the actuation's (the ACE, WP36-decisions, 20:05), built as base defect 25 (phase 4); `logical/binding.py`, C-B1.4 and C-K6.6 kept, the citation of `worker.md`'s option (c) and the `Sensor` clause dropped, since T6 shows option (c) holds only without the token. A sentence after WP36-T1's trades indexes `trades/own-write.md` (T6). E4-G3 added to the base defects beside E4-G1, as the candidate's 25 (a line PM15 did not name, for consistency). On the ACE's call (via PM15), `notes/mission-3/research/mitigations/worker.md`, line 155, option (c)'s read-back now reads "cannot tell byoo's write from an outside change with the same value, without the receipt's token (WP36-T6, `../../closure/trades/own-write.md`)": the file is under `research/mitigations/`, so the path named as `../closure/...` would not resolve; `../../closure/trades/own-write.md` does, checked with `ls`. The phrase follows the cell's whole clause, "with the same value", so it reads as one sentence.

After both merges and this edit: `test_ledger.py` (20:12:37 to 20:13:19), `39 passed in 41.40s`; `ruff format --check` on the closure, 19 files already formatted; `ruff check`, all passed; the vocabulary check, no listed word; `test_no_local_paths.py` and `test_record_pointers.py` after `git add`, `7 passed`. Lines: `closure/README.md` 4 added or rewritten, 3 removed; `worker.md` 1 rewritten: 5 against the 60 stop.
