# WP35-C7b trace

C7's follow-up (brief `briefs/wp35-c7b-brief.txt`, with the common briefs and C7's), on branch `WP35-C7b`, cut from `WP35-C7` at `4071db849`; C7 and C7b gate together. The PM's addendum from C7's fresh review (PASS WITH FIXES) came mid-unit and is folded in. Times from `TZ=America/New_York date`, Fri 01 Jan 2027.

## What was read

Repository files only: the briefs; `coverage/carrier.py`, `c5.py`, `c6.py`, `actors.py`, `drive_entry.py`, `queries.py` and their tests; `proofs/credentials_app.py` (the tag's form), `entries_app.py`, `entries_test.py`, `refusals_app.py`, `refusals_test.py`; `entries.md`, `refusals.md`; `matrix-c7.md`; `queries.py`'s known-gap tagging (M7d). No private source was opened; no command was run in a reference clone or the shared checkout beyond reading the brief.

## Calls and their reasons

1. **The key is made per run** (`carrier.KEY`, `secrets.token_bytes(32)`), never in the source or a block; a test passes its own. The tag is `credentials_app.Intake`'s: HMAC-SHA256 over the request with sorted keys, the tag left out. So C6's `EntryApp` folds into `Carrier` as an alias, and `c6.entry_gate` hands `Intake` the same key.
2. **Verified three times.** CheckTx refuses a request without a valid tag (code 5, `not from intake`), ProcessProposal rejects a block holding one, and FinalizeBlock refuses one with no index (withdrawn by item 8). A request carrying a credential fails the tag check, so C-B4.4 holds on the node itself; matrix-c7's C-B4.4 row overclaimed and matrix-c7b corrects it.
3. **C7's default undone (C-B5.29).** Entry returns `{"entry": {"kinds", "names"}}` in place of a failed request; `carrier.on_node` and `carrier.in_process` make its line (block `entry`, n `-`) and send nothing. `Carrier._identify` lost its refused branch. Intake's form stays at CheckTx, after identification (the addendum's option, not taken).
4. **Known-gap tagging** (`carrier.known`, `tagged`, `report`), in M7d's form: a call entry refused with the base's kinds, and a line differing from the base in n alone by the count of entry refusals before it. Exit 0 when only those lines differ. CheckTx's refusals (F-4's form half) and lines whose chain links also move (the base's refusal entry is not in the node's chain) are not tagged.
5. **The proofs, minimally.** `entries_app.Entries` is a recorder over `GameWorkerApp` (the 66 lines of M7c's copy removed); `entry_run` skips a call refused at entry; `entries_test`'s "before" reads C6 writing the entries. `refusals_app` reads F-15's JSON kinds, `refusals_test` pins them, and `Recorded.finalize_block` calls `record`. One line on each page.
6. **The nit.** `GameWorkerApp._finalize` reads its decision inside the loop over new moves.

## Runs and checks

- Written first: `tests/test_c7b.py` (the forged submission through the node, FinalizeBlock's and ProcessProposal's refusals, C-B5.29's lines, the exit status). The existing tests moved to the markers through `carrier.in_process`.
- Node runs 05:55:30 to 06:07:08: 21 runs, 7 summary lines moved, each by C-B5.29 (matrix-c7b). A first pass of `route_choice_entry.refused` and `stock_gauging_entry.refused` failed in `known` on CheckTx's `-` n; fixed and rerun at 05:58:41.
- Coverage tests 86 passed; the mitigations proofs with WP33's `test_app`, `test_gaps`, `test_worker`, 56 passed (05:58:53 to 06:00:53); dev's M7b and M7f proofs copied in, 11 passed, and removed.
- Size: the code commit `403211ed5` is 577 lines (+358/−219); with these records the unit passes 600, so they are a second commit, reported to the PM.

## The review's fixes (PASS WITH FIXES), with the ACE's revised tag call

7. **Dev merged in** (`git merge dev`); M7f's `replay_g.Proposed` checks the tag at ProcessProposal and calls `record(results)`.
8. **The tag's places, revised.** CheckTx, PrepareProposal (`Carrier.tagged_only`, also in `C5App.prepare_proposal`) and ProcessProposal; FinalizeBlock no longer checks (removed from `Carrier`, `C5App` and `GameWorkerApp`): a committed block is trusted, so replay needs no key. The FinalizeBlock test became a proposal-path test over the three applications.
9. **F1.** `carrier.known` tags an entry refusal only where the base's reading is the node's. Beyond tender's line 5, this also untags `dock_gate.calls` 0 (`-/-`) and `review_desk.desk` 20 (`revision`), whose readings are the case's state, not a record; both runs now exit 1. I applied the fix as written, since those lines differ in their reading as well as n; narrowing it to records is the ACE's call.
10. **F5** in matrix-c7b: the tender row reworded, a C-B3.8 row (F-6, the node's, closed by C7c), and the note on trusted blocks.
11. **Runs** 06:25:59 to 06:34:23: `tender.bids` 14 calls, 9 differ (2 known); `gating.index` carried 13/7 (7 known), replay `67236b3676aaa0be` both runs; coverage tests 86 passed; all proofs with WP33's tests and dev's replay proofs, 67 passed; `replay_g.py` `gating.worker` `206ca674e7b947da` (was M7f's `cac11c3db7ef592c`: C6's 2 entries and the results now hashed), `fishery.fixed` `ef44c343f8c0acb2`, noted in one line on `replay.md`.
12. **F1 narrowed (the PM's ruling, a revisable default).** An entry refusal is known when the kinds match and the readings are equal or the base's reading is a state, not a ledger entry (`carrier.recorded`). A test for each side (`dock_gate.calls` 0 known; `tender.bids` 5 not). Rerun 06:36:27 to 06:37:18: `dock_gate.calls` 10/10 (10 known) exit 0, `review_desk.desk` 21/1 (1 known) exit 0, `tender.bids` 14/9 (2 known) exit 1. C7c replaces the rule with the contract-base form.

13. **The delta review's fixes, applied by the PM.** `replay_g.Proposed.prepare_proposal` proposes only tagged requests (D2). `carrier.recorded` is named a proxy on the reading, and matrix-c7b's C-B3.8, C-B5.29 and review_desk rows name the three lines it misses, `gating.index` 6 and 7 and `review_desk.desk` 20, where the base links a record the node does not write (D1; F-6, C7c). Item 2's FinalizeBlock clause is marked withdrawn (D3).
