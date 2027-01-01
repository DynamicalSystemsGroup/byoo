# WP35: observations, traded at S

Findings outside a unit's bound, recorded under the ACE's call of Fri 01 Jan 2027, 09:24 (`WP35-decisions.md`): each gives its reach on the one-validator localhost rig and is traded at WP35-S, not cut into another unit, unless it breaks a requirement.

| # | Found by | Observation | Reach on the rig | Traded at |
|---|---|---|---|---|
| O-1 | C7g's fresh review | A clock item whose `at` is infinite, or at least about 1.8e299, makes `round(at * 1e9)` raise OverflowError in `C5App`'s ProcessProposal. Malformed `at` values raised errors before C7g as well. | None: only a byzantine proposer could send one, and the rig has one validator, our own. | S |
