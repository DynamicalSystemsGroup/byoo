# WP36-E3b: trace

The Slack hookup on an emulated platform, and WP36-T2's report case, through the actuator worker on the extended fishery (`work-packages/briefs/wp36-e3b-brief.txt`, `wp36-common.txt`, and carried item 1 of `wp36-e3-brief.txt`). Worktree `../byoo-wt/WP36-E3b`, branch `WP36-E3b`, cut from `dev` at `8070aa307`. The first time recorded from `date` was Fri 01 Jan 2027, 19:00:49.

## Read

`AGENTS.md`; the three briefs, and E3a's, E3c's and E4's, to keep apart from them; `WP36-decisions.md` (all rows); `notes/mission-3/closure/README.md`; `fishery/declaration.py`, `applied.py`, `slots.py`, `README.md` and their tests; `WP36-E2-trace.md`; `trades/t2-incident-reporting.md`; WP34's `hookup-layer/recommendation.md`, `gaps.md` (SL-1, SL-2, the Slack pages it cites) and `platforms.md` (Slack); `notes/mission-3/design/candidate.md` section 4 (the PM's standing addition, received mid-unit); the harness, imported and not edited: `coverage/c8.py`, `actors.py`, `app/worker.py`, `app/worker_app.py`, `mitigations/proofs/replay_g.py` (`Gated`, `Proposed`), `tests/support/world.py`, `tests/support/harness.py` (`emulated_bind`); `spec/logical/declarations.py` (`Action`, `Roles`, `Updates`, `GameDeclaration`, `rel`, `reads`, `records`), `components.py` (`raise_events`, `ledger_rules`, the state check's scope), `oracles.py` (`inputs`, `questions_for`), `functional/base.py` (`entry`, `check_chain`, `PROVENANCES`); the glossary's section 8. No private source was opened.

## Missing rows turned (the ACE's rule)

- **Slack hookup**: missing to **stand-in** on its platform side (default 3: no live workspace, no credential), byoo's side working through the worker, by `test_c_b1_the_slack_hookup_posts_through_the_worker_and_its_sensor_reads_the_post`; the real component's needs are in the row.
- **Reporting, triage and escalation (T2)**: missing to **stand-in in three parts** (the provenance *reported*, his; the persistence rule, phase 5's; the platform, default 3), byoo's side working, by `test_t2_a_report_raised_triaged_and_escalated_through_the_node`. Nothing in the row is missing, so it counts as stand-in.
- Counts move from 5/18/2/3/13 to **5/18/2/5/11** of 41. Of the 11 missing, four read stand-in at the close by default (S13, PC3, the GitHub and Drive hookups, E3c's).
- **Phase 4 citations (the standing addition).** Each stand-in reason cites `candidate.md` section 4: the emulated platform (default 3) N1, his ruling on the provenance (H18) N2, and the persistence rule in phase 5's template game (R-19) N3.

## Calls, each with its reason

1. **Files.** `fishery/reporting.py` and `fishery/tests/test_reporting.py` are new. The run is pasted in `fishery/README.md`. `closure/README.md` gains the two rows, the counts line and an E3b paragraph.
2. **Shared lines touched** (`applied.py`, `Run`, +13 -6). `Run.__init__` now reads `GAUGES, LEDGER, EVENTS, CASES, MEASURES` as class attributes, where it read the module's, and makes its world by a method, `made`. Reason: a subclass can then add a report register, the hookup's reading side, ledger rules, a held case, and a world whose hookup facts lie on the platform, without copying the binding. E3c can follow the same pattern. E1b's run is unchanged: after the change `test_applied.py` gave 6 passed, and `test_slots.py` with `test_declaration.py` gave 47 passed.
3. **The hookup, as WP34 recommends** (layer C, wrap; SL-1 (a); SL-2's catch-up).
   - `Slack` is an emulated workspace. Its client mirrors python-slack-sdk's `WebClient` names and replies for `chat.postMessage` (with `metadata`) and `conversations.history` (paged by `cursor`, with `include_all_metadata`), and holds each token to its scopes.
   - `Hookup` holds two clients: `channels:history` to read and `chat:write` to act (P-3, C-B1.9). A fact it holds is byoo's latest post for the case, found by `event_type` in the metadata; its token is the count of such posts. A write is a new post carrying C-B1.15's fields from the actuation, and a key already posted is not posted again.
   - `Hooked` subclasses the emulated world and keeps the hookup's facts on the platform, the form `support/world.py` allows. So the kit's `Sensor` reads them and the kit's `Actuator` writes them, as `emulated_bind` requires.
   - Under (g) the proposer's copy reads through the system of record, so the replay reads the attachments and never the platform.
   - A subclass of `c8.GameWorker` hands the hookup the actuation's fields while it acts.
4. **The report case** (T2's item, whole).
   - Three actions, each with its scope and the universal inform-only rule: `report` (every role; no case to *raised*; names a fishery case); `triage` (the warden's, at *raised*; a severity from 1 to 3; to *triaged*); and `escalate` (the warden's, at *triaged*; a move update writes the notice from the severity and the case concerned; to *escalated*).
   - Event kinds and ledger rules for the three steps and for each assessment (`spec/`'s `measurement` event, y).
   - The metrics are declared over the fishery's three cases, so the run's measures read those cases alone. A held report case has no stock, and would leave depletion undetermined.
   - `lasting` counts, from the recorded assessments, how many in a row up to the last are out of range. It is the test-side stand-in for G-1 B.
5. **The provenance.** The report's entry reads observed, `spec/`'s default. With `ruled`, the closure's caller of `entry` names it reported, as T2's section 6 item 2 would have it. This is shown in process only, since the reading is his to give (H18).
6. **Test first, in part.** The module ran before its tests were written. That first run showed the escalation left queued on the node (E3b-G1, call 7), and the tests were then written against the fixed run. One test failed at first on the refusals' form, and was corrected to the form `spec/` gives.
7. **E3b-G1, a new gap, reported to the PM (02:22 (1)).**
   - What happens: under (g) with WP35-C8b's option (a), the engine computes an actuation's write values from the readings attached at its index. Those readings are the records `spec/`'s sensor reads for the move (`GameDeclaration.records`: the guards' reads, the metrics, C-K6's observation variables, Rel). They leave out `Updates.reads` unless a guard, a write or a declared Rel names them. The values then cannot be determined, the worker sends no receipt, and the move stays queued. `spec/`'s actuator reads the live world, so it applies the same move.
   - Alternatives: (a) the declaration names the facts in the action's Rel, which is the workaround used here, and works only because the fishery declares a read action (`survey`), since `spec/`'s `rel_reads` is empty in a game with none; (b) `spec/`'s `records` adds the move update's declared reads (C-P1.9, C-P2.6; a phase 4 change, and a candidate base defect); (c) the worker reads them at actuation, which gives up the replay from attachments.
   - It bears on WP35-M7e's (g) and C8b's option (a), which the PM may reopen. It is not traded here, because of the line bound.
8. **Not done.** The Events API side of readings (SL-2 (b)); a deletion in a gap, read as cannot be determined (C-B1.4); a platform refusal through the worker, which would stop WP33's worker run; H6's reading. The C-B1 row still names E3 for the platforms' adapters.

## Review round (PM15's F1 to F6)

F1, the citations N1 to N3. F2, the resend matched on case, player and key, not the key alone (C-B5.26, C-B1.15). F3, a severity is an int, so True and 2.0 are malformed. F4, the Slack row names four things byoo's side does not yet do, and the emulated client returns a refusal where `WebClient` raises it. F5, the Rel workaround's reliance on a read action, in both READMEs and item 7. F6, `applied.reading` gives no reading for a case of no text, where it raised `TypeError` (the 09:55 rule). Each code fix was test first: the three new tests failed, then passed.

The round's run, 19:19:29 to 19:20:58: `test_reporting.py`, `test_applied.py`, `test_slots.py` and `test_declaration.py`, `59 passed in 88.63s`. Then ruff format and check clean, vocabulary clean (13 terms, 0 allowed hits), and `test_no_local_paths` 2 passed after staging.

## The Slack guard (PM15, from E3c's review)

`Hookup.ours()` read `p["case"]` on any post under byoo's event type, so a post of no form raised where the 09:55 rule wants no reading. Test first: `test_the_09_55_rule_a_keyed_post_of_no_form_gives_no_reading` failed with `TypeError` (a payload not a mapping), and, once metadata not a mapping was added, with `AttributeError`. `ours()` now keeps only posts whose metadata is a mapping under byoo's event type and whose payload, case, fact and text have byoo's form (`formed`); `record`, `held` and the resend read nothing else, and player and key were already read by `.get`. Commit `186260449`; `test_reporting.py -v` 6 passed, re-pasted in `fishery/README.md` (19:42:32 to 19:42:53).

## The Slack reading side (PM15, from E3c's delta review; made in E3c's round C)

`Hookup.read()` wraps `ours()`: a refusal, a page of no form or a cursor given twice (`ours()` now stops when a cursor repeats) gives no reading, and `record` and `held` call it; the resend's search keeps `ours()`, so a refusal there still raises. Test first: `test_the_09_55_rule_a_refusal_or_a_page_of_no_form_gives_no_reading` failed with `ConnectionError: ratelimited`.

## Slack's token (PM15, from WP36-T6's review; made in E3c's round G)

The token is the post's revision (`ts`, with `edited.ts` once edited), no longer the count of posts, so an edit of the record's post moves it (C-B1.1; `closure/trades/own-write.md` section 8 item 5 on WP36-T6's branch). E3c's trace, round G, records the choice and the test.

## Checks

Pasted in `fishery/README.md`: the run of 19:07:06 to 19:07:26 (10 calls, 0 differ; the replay the same; exit 0), and `test_reporting.py -v`, run from 19:06:41 to 19:07:01 (`4 passed in 19.85s`). Each run's node was started and stopped by `compare.serving`, by its own PID. The CometBFT processes left afterwards belonged to other units (all started after 19:07:26), and none was touched.

The checks, 19:09, after staging:

```text
$ uv run --frozen ruff format --check notes/mission-3/closure
16 files already formatted
$ uv run --frozen ruff check --no-force-exclude notes/mission-3/closure/fishery
All checks passed!
$ uv run --frozen python scripts/check_vocabulary.py --terms scripts/vocabulary-prose-terms.txt --base notes/mission-3/closure
vocabulary: no listed word in notes/mission-3/closure (13 terms, 0 allowed hits)
$ uv run --frozen pytest tests/scripts/test_no_local_paths.py -q
2 passed in 0.56s
```
