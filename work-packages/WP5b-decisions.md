# WP5b: decisions log

Records typed by the agent. Under the chief engineer's mandate of 2026-12-20 ("ACE holds them", `MISSION-decisions.md`) the ACE holds this package's scope and acceptance gates; each call is also listed in `driver-log.md`.

| When (New York) | Item | Decision | Effect on the scope |
|---|---|---|---|
| Sun 20 Dec 2026, 10:41 | OD1 (where the coupling is built) | ACE call: declared in WP5b, built in part (c), as recommended; SCAT's existing enforcement stays in place until then, so behaviour is unchanged | non-goal |
| Sun 20 Dec 2026, 10:41 | OD2 (how far the pySHACL port goes) | ACE call: the draft's bar stands: every SCAT rule classified as a plain shape or not, with evidence; this is the TS-1 trigger ("revisit A if all but two of SCAT's 31 rules are plain shapes") and its result decides whether the declared rule form is built | R on the classification |
| Sun 20 Dec 2026, 10:41 | Scope approval (ACE, under the mandate) | Approved; defaults approved as one item. Starts after WP5a U1 merges; the `tbox.py` seam rule (keep `statuses`, `NO_STATUS_TYPES`, `carries_status`; the second to merge rebases) stands | approved; execute after WP5a U1 |
| Sun 20 Dec 2026, 14:55 | OD2 result and the TS-1 trigger (ACE reading of the WP5b-U4 review) | 23 of SCAT's 31 rule ids are plain SHACL shapes, each matched against SCAT's own checks by the differential test (zero mismatches over the recorded call and vault corpus; a seeded defect is caught). Eight are not plain: SCAT-CAP-CONFIG, FM-PARSE, FM-SHAPE, NARRATIVE-PARTS, OLD-SHAPE, STATEMENT, TABLE-HEADER, TABLE-ROW. The TS-1 trigger ("all but two plain") is not met. Under the TS-1 decision (`WP2-decisions.md`), the declared rule form is built for these eight only, in a later WP5 part; pySHACL stays the engine. Noted limits: the comparison is by set of findings, and the records loader is a stand-in for SCAT's real loader | TS-1 trigger closed: declared rule form for 8 rules |
