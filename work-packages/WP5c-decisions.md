# WP5c: decisions log

Records typed by the agent. Under the chief engineer's mandate of 2026-12-20 ("ACE holds them", `MISSION-decisions.md`) the ACE holds this package's scope and acceptance gates; each call is also listed in `driver-log.md`.

| When (New York) | Item | Decision | Effect on the scope |
|---|---|---|---|
| Sun 20 Dec 2026, 16:15 | OD1 to OD3 | As recommended: `requiredFrom` and the `rules.ini` status keys move into SCAT's pairing file so SCAT passes its own assembly check 2; SCAT declares no waivers (only the test pairing uses them; SCAT's behaviour is unchanged); the CC-6 derived aggregate is included | defaults |
| Sun 20 Dec 2026, 16:15 | OD4 (PC-26, PC-27, PC-30, PC-31, RR-23: signatures, atomic apply, plan mode) | Not a mission amendment: the mission's state space names signatures in X_P and the contracts (WP3, accepted) carry these items, so they are within the mission. They are not built in WP5c; they go to a further part, WP5f (process mechanics: signatures, plan mode, atomic apply), to be scoped after WP5c's coupling lands. SCAT keeps doing them itself meanwhile (R-4 holds). Sign-off records come with WP5d | non-goal here; WP5f |
| Sun 20 Dec 2026, 16:15 | OD5 (the R-11 units) | Moved into WP5c from WP5e (WP5e OD1): WP5e's U1 (no-coupling independence checks) and U7 (R-11 with a coupling declared) become WP5c units, since R-11 is judged on the coupling mechanism WP5c builds | units added |
| Sun 20 Dec 2026, 16:15 | Waiver identity (with WP5d OD4) | One rule for both: every record has an id derived from its content plus actor and time, so two waivers made at different times are two records; the same record appended by two clones (byte-identical) is one record after merge. WP5c's ledger contract suite asserts this | contract suite |
| Sun 20 Dec 2026, 16:15 | Scope approval (ACE, under the mandate) | Approved with the above; defaults approved as one item. Runs on the ledger stub until WP5d's store passes the contract suite; the SCAT chain (U4 to U6) in sequence; conforms its reason type to WP5a-U6's at U10 | approved; execute |
