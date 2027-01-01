# WP35: observations, traded at S

Findings outside a unit's bound, recorded under the ACE's call of Fri 01 Jan 2027, 09:24 (`WP35-decisions.md`): each gives its reach on the one-validator localhost rig and is traded at WP35-S, not cut into another unit, unless it breaks a requirement.

| # | Found by | Observation | Reach on the rig | Traded at |
|---|---|---|---|---|
| O-1 | C7g's fresh review | A clock item whose `at` is infinite, or at least about 1.8e299, makes `round(at * 1e9)` raise OverflowError in `C5App`'s ProcessProposal. Malformed `at` values raised errors before C7g as well. | None: only a byzantine proposer could send one, and the rig has one validator, our own. | **Moved to C7e's review round** (the ACE's call after C7e: a crash where a rejection belongs is a defect, whoever can reach it) |
| O-2 | C7h's fresh review | `C5App` reads the clock item's `at` before the oracle is asked, not after, so the instant can precede its answers by up to the job's bound. Both phases and replay agree, since `at` is committed. | None: harbour's oracle is synchronous and in process. | S |
| O-3 | C7h's fresh review | `C5App` takes no file argument and each app gets a fresh rig's file, so a restarted process does not reload `held`; a CheckTx record held but not yet linked at a crash is never proposed again. It predates C7h; the test simulates the reload by assignment. | None in the runs: no process restarts mid-run, and the replay app starts on the stored blocks with nothing held. | S |
| O-4 | C7h's fresh review | The retag signs whatever `held` holds from the rig's file without checking the original tag; the file is the only check on held records. | None: the file is in the rig's own temporary folder. | S |
| O-5 | C7h's fresh review | The retag no longer consults `seen` and relies on linked records leaving `held`. If `held` held a linked nonce (a reload without a replay), the proposer's own ProcessProposal would reject its block as resent at every round. | None: `held` is reloaded only at construction, and the handshake replays from height 0 before any proposal. | S |
