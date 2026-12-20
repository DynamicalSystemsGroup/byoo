# WP2b: decisions log

Records typed by the agent. Under the chief engineer's mandate of 2026-12-20 ("ACE holds them", `MISSION-decisions.md`) the ACE holds this package's scope and acceptance gates; each call is also listed in `driver-log.md`.

| When (New York) | Item | Decision | Effect on the scope |
|---|---|---|---|
| Sun 20 Dec 2026, 10:41 | OD1 (what "unchanged" means for pages) | ACE call: the spike measures both. It reports whether a byte-exact round trip is achievable, and where it is not, the size and kind of the diff a first conversion makes to real pages (what a SCAT user would see in git). Canonical-form stability after the first conversion is the pass bar for the spike's scripts; byte-exactness is reported, not required. Basis: the mission's definition of good ("SCAT's users notice nothing") makes the first-conversion diff the fact the chief engineer needs | R-3 and the readout |
| Sun 20 Dec 2026, 10:41 | OD2 (prose in the store) | ACE call: structure only is the spike's main case, as recommended; the readout states what holding prose in the store would need and cost, since a structure-only store leaves pages canonical for prose: a hybrid that is itself a D-6 option | readout options |
| Sun 20 Dec 2026, 10:41 | Scope approval (ACE, under the mandate) | Approved with OD1 and OD2 as above; defaults approved as one item. Runs in parallel with WP5a and WP5b (disjoint) | approved; execute |
| Sun 20 Dec 2026, 12:51 | The readout's use | Taken to the chief engineer as four plain options; he chose (iv-a). The readout's two proposed measurements become inputs to WP5 part (d): an end-to-end prototype of the record command and the reconciliation check (two clones appending; the engine merging X_P with X_D), and stable names for tellings in the one-way export | inputs to WP5 (d) |
