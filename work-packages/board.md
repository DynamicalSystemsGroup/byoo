# Board

State values: `todo`, `active`, `review`, `merged`, `blocked`. One row per unit of work. Updated by the ACE.

| Unit | Agent | Branch | State | Waits on | Done |
|---|---|---|---|---|---|
| WP0 | ACE (PM: pm agent) | dev | active | WP0-U1, WP0-U2, WP0-U3 | WP0 scope R-1 to R-12 checked and the acceptance review recorded |
| WP0-U1 | research engineer | WP0-U1 | active | | its deliverables committed on its branch and checked |
| WP0-U2 | research engineer | WP0-U2 | review | | D-4 and D-5 committed; R-7 and R-8 checks pasted |
| WP0-U3 | research engineer | WP0-U3 | active | | its deliverables committed on its branch and checked |
