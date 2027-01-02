# WP37-F2d: trace

The rest of N9 (adjudication; an enactment whose receipt never comes, C-B5.16) and a version's name reused, on F2c's second game and fishery (PM15's message, Fri 01 Jan 2027, after F2c's round A). Worktree `../byoo-wt/WP37-F2d`, branch `WP37-F2d`, cut from WP37-F2c's tip `7f5aa0cdb`. First date taken Fri 01 Jan 2027, 21:25 (round 1's commit; the 21:22 first written was not taken from `date`).

## Read

F2c's `f2/revision.py`, its tests and its trace; `spec/`'s `Belief` (its `actuation` map, C-B5.16) and `Condition`; the harness's `c8.py` (`GameWorker`, `Worked`, `on_node`), `app/worker.py`'s receipt path; `f2/quota.py`'s `Holding` and `proved`.

No web source opened; no private source opened; no command run in a reference clone.

## Calls, each with its reason

1. **Adjudication (round 1).** The second game gains a stage, *in adjudication*. The designer or the custodian may dispute an adopted revision. Only the adjudicator (the tribunal's role) may rule, upholding it (back to *adopted*) or overturning it (to *in force*). The ruling names the version it settles, guarded by `as_adopted`, and the ledger's `ruled` rule records it as an entry. Governance's ruling is not permissible to the role. Written red first: the actions were undeclared, so CheckTx refused them.
2. **Split into rounds.** Adjudication and the reuse of a version's name together came to 88 changed lines, past the 60 stop, so they were split. Round 1 is adjudication, and round 2 is the reuse, kept whole in the scratchpad.
3. **A version's name reused (round 2).** The fishery keyed its versions by name, so a second version 2 would have replaced the first's bound. They are now keyed by start index. Every entry names its version and its start (`extended fishery from`, C-B3.3), and `read` gives `(start, version)` from an entry, as `started` gives it from the plan. The test's plan has a second version 2, bounded at 12, from index 14: it refuses the quota of 40 that the first version 2 admitted at 10. Red first: the plan was undeclared.
