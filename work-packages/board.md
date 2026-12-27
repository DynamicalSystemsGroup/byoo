# Board
State values: `todo`, `active`, `built` (written, reviewed or awaiting review or gate), `review`, `merged`, `accepted`, `absorbed`, `blocked`. One row per unit of work. Updated by the PM. The finished rows of the first and second missions were dropped by WP18 (the board was reset at Sun 27 Dec 2026, 18:39); `git log -p work-packages/board.md` has them, and `INDEX.md` has each package's status.

| Unit | Agent | Branch | State | Waits on | Done |
|---|---|---|---|---|---|
| WP18 | PM10 (ACE accepts) | dev | active | U6, the package check | scope approved by the ACE 27 Dec 2026, 16:35 (`WP18-decisions.md`) |
| WP18-U0 | test engineer | WP18-U0 | merged | | P (`f2d8fcec`) recorded, kept-battery ids, pruning list skeleton and its checker; review PASS |
| WP18-U1 | Python developer | WP18-U1 | merged | | R-6: component map test reads the engine from git at `b19acf7a`; pushed back once (vacuous guard), re-review PASS |
| WP18-U2 | Python developer | WP18-U2 | merged | | R-7, R-11: count script and vocabulary check without the deleted paths; review PASS, 12 mutations caught |
| WP18-U3a | release engineer | WP18-U3a | merged | | `tests/close/` deleted ahead of U3 (red on dev); review PASS, CI green |
| WP18-U3 | release engineer | WP18-U3 | merged | | engine, surface, entries, registry, their tests, deploy, gate scripts deleted; pyproject, uv.lock, check.sh, CI; review PASS |
| WP18-U4 | release engineer | WP18-U4 | merged | | scat-tools, baselines, the SCAT tier and CI job, NOTICE; merged with U3 as one gate; review PASS, CI green |
| WP18-U5 | technical writer | WP18-U5 | merged | | docs (but images), spikes, MISSION.md, root glossary.yaml, amendments; contracts step; temporary isort setting; review PASS, CI green |
| WP18-U6 | technical writer | WP18-U6 | active | | first-mission work-package records and briefs; pointers; list totals, marker removed; R-12 search |
