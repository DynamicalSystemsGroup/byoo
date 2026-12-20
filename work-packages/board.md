# Board

State values: `todo`, `active`, `review`, `merged`, `blocked`. One row per unit of work. Updated by the PM.

| Unit | Agent | Branch | State | Waits on | Done |
|---|---|---|---|---|---|
| WP0 | ACE (PM: pm agent) | dev | review | WP0-U1, WP0-U2, WP0-U3 | WP0 scope R-1 to R-11 checked and the acceptance review recorded |
| WP0-U1 | Python developer | WP0-U1 | merged | | its deliverables committed on its branch and checked |
| WP0-U2 | release engineer | WP0-U2 | merged | | D-4 and D-5 committed; R-7 and R-8 checks pasted |
| WP0-U3 | technical writer | WP0-U3 | merged | | its deliverables committed on its branch and checked |
| WP1 | ACE (PM: pm agent) | dev | review | WP1-U1 to U6, then U7 (checks), U8 (record) | WP1 scope R-1 to R-14 checked and the acceptance review recorded |
| WP1-U1 | ontology designer | WP1-U1 | merged | | rows for src/scat_tools top level and guides |
| WP1-U2 | ontology designer | WP1-U2 | merged | | rows for checks/ |
| WP1-U3 | ontology designer | WP1-U3 | merged | | rows for mcp_server/ and ops/ |
| WP1-U4 | ontology designer | WP1-U4 | merged | | rows for scat.ttl, lifecycle, contracts |
| WP1-U5 | systems analyst | WP1-U5 | merged | | coupling and policy inventories |
| WP1-U6 | ontology engineer | WP1-U6 | merged | | ANT gaps, narrative, K1-K7, prior-art questions |
| WP1-U7 | test engineer | WP1-U7 | merged | | check scripts and assembly |
| WP1-U8 | technical writer | WP1-U8 | merged | | the D-1 record |
| WP2 | ACE (PM: pm agent) | dev | review | acceptance review | WP2 R-1..R-17 and WP2-review.md; the ACE's decisions TS-1, TS-2/4, TS-3 |
| WP2-U4a | Python developer / test engineer | WP2-U4a | merged | | tradelib.py, check_studies.py, fixtures |
| WP2-U1 | trade analyst | WP2-U1 | merged | | TS-1 study |
| WP2-U2 | trade analyst | WP2-U2 | merged | | TS-2/TS-4 study (mission D-6) |
| WP2-U3 | trade analyst | WP2-U3 | merged | | TS-3 study |
| WP2-U4b | systems engineer | WP2-U4b | merged | | joint-consistency, README index |
| WP3 | ACE (PM: pm agent) | dev | active | U6 fix, then U7 integrator, then acceptance review | WP3 R-1..R-17 |
| WP3-U1 | ontology designer | WP3-U1 | merged | | process contract |
| WP3-U2 | ontology designer | WP3-U2 | merged | | domain contract |
| WP3-U3 | ontology designer | WP3-U3 | merged | | coupling-constraint form |
| WP3-U4 | ontology designer | WP3-U4 | merged | | assembly checks |
| WP3-U5 | systems analyst | WP3-U5 | merged | | G-7 spike |
| WP3-U6 | systems architect | WP3-U6 | active (push-back fixes, agent working) | review of fixes | logical.md |
| WP3-U7 | integrator | WP3-U7 | todo | WP3-U6 merged | traceability.md, check.py, review draft |
| WP4 | ACE (PM: pm agent) | dev | review | CI green on pushed tip, acceptance review | WP4 R-1..R-13 and WP4-review.md |
| WP4-U1 | release engineer | WP4-U1 | merged | | import, wiring, baseline |
| WP4-U2 | release engineer | WP4-U2 | merged | | CI count rule (environment skips) |
