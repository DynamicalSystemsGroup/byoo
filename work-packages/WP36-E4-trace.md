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
