# WP5d: decisions log

Records typed by the agent. Under the chief engineer's mandate of 2026-12-20 ("ACE holds them", `MISSION-decisions.md`) the ACE holds this package's scope and acceptance gates; each call is also listed in `driver-log.md`.

| When (New York) | Item | Decision | Effect on the scope |
|---|---|---|---|
| Sun 20 Dec 2026, 16:15 | OD1 to OD3 | As recommended: records are opt-in per vault (a vault without `.byoo/` behaves exactly as today); the reconciliation check is a 32nd rule in SCAT's registry, firing only in an opted-in vault (WP5d edits the rule count and ids in `docs/domain-rules.*`; this is the "one new check" of D-6); SCAT's checks keep reading page status, the store guards it | defaults |
| Sun 20 Dec 2026, 16:15 | OD4 (identical waivers) | As WP5c-decisions: id from content plus actor and time; byte-identical records from two clones merge to one | record id rule |
| Sun 20 Dec 2026, 16:15 | OD5 (a loader for WP5e) | WP5d builds no page loader; it is not needed. The "real loader" of WP5e is SCAT's own `read_vault`, reached through an adapter WP5e builds (WP5e OD4) | none |
| Sun 20 Dec 2026, 16:15 | TS-5 (record command interface, Turtle layout, serialisation) | Decided by the ACE when U3 reports, as the scope says; the default (`<vault>/.byoo/records.ttl`, `python -m byoo.records`) stands until then | trade study |
| Sun 20 Dec 2026, 16:15 | Scope approval (ACE, under the mandate) | Approved; defaults approved as one item. U1 (end-to-end prototype) and U2 (deterministic export) start first; U7 after WP5a's units it names (merged) | approved; execute |
