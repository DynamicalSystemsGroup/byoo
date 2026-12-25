# Mission 2: decisions

Verbal approvals and decisions of the chief engineer, quoted verbatim with the time (New York), as OD-7 of the first mission set. The scope is `MISSION-2.md`; the directions it is drafted from are `notes/inputs/next-mission-directions.md`.

| Time | Item | Record |
|---|---|---|
| Fri 25 Dec 2026, 09:51 | **Draft written (ACE)** | Drafted from the directions 1 to 5, with three open decisions (OD-1 the relation to the first mission, OD-2 how far the non-RDF cases go, OD-3 the simplicity bar) and the agent's defaults as one item. Not approved; nothing in it is executed. |
| Fri 25 Dec 2026, 09:51 | **OD-1 decided (the chief engineer)** | Asked as a pop-up with three options; he chose "Close first, move WP6e": close the first mission at its next milestone without WP6e's runs; WP6e and WP7's rest move into Mission 2 and run on the rebuilt examples. Typed by the ACE. |
| Fri 25 Dec 2026, 09:58 | **OD-2 decided (the chief engineer)** | Asked as a pop-up with three options; he answered in his own words: "RDF + SysML useable + a local mongodb + a local sqlite all useable. this is to force the contracts to be generic. also keep in mind the persistent stores could also be remote. it comes down to 2 state and role based permissions. what we're currently deferring is the identity concept. for now the identifier is a github handle and we're asking the user to bring their own credentials for whatever other system they need to read write or execute (or create, read, update, delete)." Applied to G5, D-5, R-5, a new R-5b (no local-store assumption) and a new non-goal (identity deferred). Typed by the ACE. |
| Fri 25 Dec 2026, 09:58 | **OD-3 decided (the chief engineer)** | Asked as a pop-up with three options; he chose "Measured": the core smaller than at M3 (14,998 lines of Python in `src/byoo` at `5dc1b1a0`), its runtime dependencies no more than at M3, and each process entry shorter than its M3 version. Applied to R-10. Typed by the ACE. |
