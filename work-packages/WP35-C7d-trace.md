# WP35-C7d trace

The custodian's expiry window on entry's tag (brief `briefs/wp35-c7d-brief.txt`, with `wp35-common.txt`, `wp35-c-common.txt` and C7c's), on branch `WP35-C7d`, cut from dev at `f273e22ba`. Times from `TZ=America/New_York date`, Fri 01 Jan 2027; the first recorded, 08:35:53, is the first test run.

## What was read

Repository files only: `AGENTS.md`; the briefs; WP35-decisions from "C7c passed fresh review with fixes; C7d named" (07:52) to "Gate pm15-16 merged" (08:29), with the 60-line stop (08:04); `coverage/carrier.py` (the nonce, `Carrier.seen`, `_once`, `peeled`, `tagged_only`), `c5.py` (the clock item), `c6.py` (M7a's entry path), `tests/test_c7c.py` and `matrix-c7c.md`; `profile.md` sections 2.2 to 2.5 (M1's trigger 1); `proofs/replay_g.py` and `proofs/credentials_app.py`; WP33's `compare.py` and `node/configure.py`; contracts C-B5.2, C-B5.16, C-B5.26 and C-B5.29. Prior art is M1's, read 02:37 to 02:40: D-2, CometBFT v0.38.17's ABCI++ requirements (replay protection is the application's), and D-4, the Cosmos SDK's ADR-070 (a timeout under an upper bound, kept in state until that time, so the stored set stays small). The pick is theirs and the ACE's, adopted; no new public source was needed. No private source was opened; no command was run in a reference clone.

## Calls and their reasons

1. **The instant under the tag.** `tagged_as` binds `until`, now plus `carrier.WINDOW` (the custodian's, 600 s), in ns, beside the nonce; `attested` requires an integer `until`. An instant, not an index, as the review corrected: entry cannot know the index. M7a's entry path (`c6.entered`) puts `until` in the call with the nonce, before `Intake` tags it.
2. **Below byoo's refusals.** CheckTx refuses a tagged item past its instant, against the wall clock, with code 5 and log `expired`, after the tag and resent checks. No refusal type (C-B5.29), no record (the application's pending records stay empty) and no index.
3. **The set, bounded.** `Carrier.seen` is `{nonce: until}`. FinalizeBlock drops each nonce whose instant is before the block header's time (`request.time`), which the block holds, so a replay prunes alike; the set is in the app hash as `sorted(items)`. A pruned nonce is past its instant, so its resend is refused as `expired`.
4. **The stop.** The full brief came to about 96 changed lines of code before its tests, against the hard stop of 60. The draft was undone and cut to items 1, 2 and 4 with the brief's four checks through the node, 60 lines. Left for a further unit: item 3 (the judgement against the block's time in PrepareProposal and ProcessProposal, and FinalizeBlock's passing over, code 5 `expired`, no index) and C5's application, which keeps its own FinalizeBlock, so its set is not pruned and its items are not judged against the clock item's `at`. The draft of both was about 36 lines of code and 20 of tests. The honest path holds without them: CheckTx refuses an item past its instant, and the pool's recheck after each block evicts one that expires while pooled.
5. **Not built.** A game's shortening of the window has no declaration slot; it would be new contract text, shaped like C-P4.12 and C-B2.6, and is his (R-15), for the PM's packet.

## Runs and checks

- Written first: `tests/test_c7d.py`, one test through the node; it failed (`carrier` has no `WINDOW`), then passed (1 passed in 5.08s).
- The set's size per block, a scratch run (not kept as a test): with a 1 s window and cy's call entered again at each block, heights 2 to 9 held 1, 2, 1, 1, 1, 1, 1, 1 nonces.
- The tests and proofs on the final code, with the four pins (08:39:13 to 08:45:52): proofs with WP33's `test_app`, `test_gaps` and `test_worker` 67 passed; coverage and round-trip tests 154 passed (94 and 60). An earlier proof run on a draft was stopped by its pytest PID with SIGINT (08:37), and its node stopped itself.
- The sequences through the node (08:44:28 to 08:52:46, 25 runs): no summary moved; the listing is in `matrix-c7d.md`.
- Checks: `ruff format --check` (301 files) and `ruff check --no-force-exclude` clean on `coverage/`; the vocabulary check clean (13 terms, 43 allowed hits); `test_no_local_paths` 2 passed; `test_research_record` passed.
- The PM's message after an automated review of the code commit asked for item (3)'s proposal side here (ProcessProposal rejecting, PrepareProposal dropping, C5's application judging by the clock item, and a test). The code and tests were already at 60 lines, so, as the message says, it was not built and is reported for the further unit, with the draft's estimate: about 36 lines of code and 20 of tests.
- Size: code and tests 60 lines (`carrier.py` 16+, 8−; `c6.py` 3+, 1−; `tests/test_c7d.py` 32+), in the first commit; the records (`matrix-c7d.md`, this trace, `profile.md`'s note) in the second.
