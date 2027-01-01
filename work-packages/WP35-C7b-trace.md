# WP35-C7b trace

C7's follow-up (brief `briefs/wp35-c7b-brief.txt`, with the common briefs and C7's), on branch `WP35-C7b`, cut from `WP35-C7` at `4071db849`; C7 and C7b gate together. The PM's addendum from C7's fresh review (PASS WITH FIXES) came mid-unit and is folded in. Times from `TZ=America/New_York date`, Fri 01 Jan 2027.

## What was read

Repository files only: the briefs; `coverage/carrier.py`, `c5.py`, `c6.py`, `actors.py`, `drive_entry.py`, `queries.py` and their tests; `proofs/credentials_app.py` (the tag's form), `entries_app.py`, `entries_test.py`, `refusals_app.py`, `refusals_test.py`; `entries.md`, `refusals.md`; `matrix-c7.md`; `queries.py`'s known-gap tagging (M7d). No private source was opened; no command was run in a reference clone or the shared checkout beyond reading the brief.

## Calls and their reasons

1. **The key is made per run** (`carrier.KEY`, `secrets.token_bytes(32)`), never in the source or a block; a test passes its own. The tag is `credentials_app.Intake`'s: HMAC-SHA256 over the request with sorted keys, the tag left out. So C6's `EntryApp` folds into `Carrier` as an alias, and `c6.entry_gate` hands `Intake` the same key.
2. **Verified three times.** CheckTx refuses a request without a valid tag (code 5, `not from intake`), ProcessProposal rejects a block holding one, and FinalizeBlock refuses one with no index. A request carrying a credential fails the tag check, so C-B4.4 holds on the node itself; matrix-c7's C-B4.4 row overclaimed and matrix-c7b corrects it.
3. **C7's default undone (C-B5.29).** Entry returns `{"entry": {"kinds", "names"}}` in place of a failed request; `carrier.on_node` and `carrier.in_process` make its line (block `entry`, n `-`) and send nothing. `Carrier._identify` lost its refused branch. Intake's form stays at CheckTx, after identification (the addendum's option, not taken).
4. **Known-gap tagging** (`carrier.known`, `tagged`, `report`), in M7d's form: a call entry refused with the base's kinds, and a line differing from the base in n alone by the count of entry refusals before it. Exit 0 when only those lines differ. CheckTx's refusals (F-4's form half) and lines whose chain links also move (the base's refusal entry is not in the node's chain) are not tagged.
5. **The proofs, minimally.** `entries_app.Entries` is a recorder over `GameWorkerApp` (the 66 lines of M7c's copy removed); `entry_run` skips a call refused at entry; `entries_test`'s "before" reads C6 writing the entries. `refusals_app` reads F-15's JSON kinds, `refusals_test` pins them, and `Recorded.finalize_block` calls `record`. One line on each page.
6. **The nit.** `GameWorkerApp._finalize` reads its decision inside the loop over new moves.

## Runs and checks

- Written first: `tests/test_c7b.py` (the forged submission through the node, FinalizeBlock's and ProcessProposal's refusals, C-B5.29's lines, the exit status). The existing tests moved to the markers through `carrier.in_process`.
- Node runs 05:55:30 to 06:07:08: 21 runs, 7 summary lines moved, each by C-B5.29 (matrix-c7b). A first pass of `route_choice_entry.refused` and `stock_gauging_entry.refused` failed in `known` on CheckTx's `-` n; fixed and rerun at 05:58:41.
- Coverage tests 86 passed; the mitigations proofs with WP33's `test_app`, `test_gaps`, `test_worker`, 56 passed (05:58:53 to 06:00:53); dev's M7b and M7f proofs copied in, 11 passed, and removed.
- Size: the code commit `403211ed5` is 577 lines (+358/−219); with these records the unit passes 600, so they are a second commit, reported to the PM.
