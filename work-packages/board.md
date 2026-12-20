# Board

State values: `todo`, `active`, `review`, `merged`, `blocked`. One row per unit of work. Updated by the PM.

| Unit | Agent | Branch | State | Waits on | Done |
|---|---|---|---|---|---|
| WP0 | ACE (PM: pm agent) | dev | review | WP0-U1, WP0-U2, WP0-U3 | WP0 scope R-1 to R-12 checked and the acceptance review recorded |
| WP0-U1 | Python developer | WP0-U1 | merged | | its deliverables committed on its branch and checked |
| WP0-U2 | release engineer | WP0-U2 | merged | | D-4 and D-5 committed; R-7 and R-8 checks pasted |
| WP0-U3 | technical writer | WP0-U3 | merged | | its deliverables committed on its branch and checked |
| WP1 | ACE (PM: pm agent) | dev | active | WP1-U1 to U6, then U7 (checks), U8 (record) | WP1 scope R-1 to R-14 checked and the acceptance review recorded |
| WP1-U1 | ontology designer | WP1-U1 | review | | rows for src/scat_tools top level and guides |
| WP1-U2 | ontology designer | WP1-U2 | review | | rows for checks/ |
| WP1-U3 | ontology designer | WP1-U3 | review | | rows for mcp_server/ and ops/ |
| WP1-U4 | ontology designer | WP1-U4 | review | | rows for scat.ttl, lifecycle, contracts |
| WP1-U5 | systems analyst | WP1-U5 | review | | coupling and policy inventories |
| WP1-U6 | ontology engineer | WP1-U6 | review | | ANT gaps, narrative, K1-K7, prior-art questions |
