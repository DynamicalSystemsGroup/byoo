# WP5e: decisions log

Records typed by the agent. Under the chief engineer's mandate of 2026-12-20 ("ACE holds them", `MISSION-decisions.md`) the ACE holds this package's scope and acceptance gates; each call is also listed in `driver-log.md`.

| When (New York) | Item | Decision | Effect on the scope |
|---|---|---|---|
| Sun 20 Dec 2026, 16:15 | OD1 (fold) | The R-11 units (U1, U7) move to WP5c; WP5e stands alone with the rule form and the real-loader differential | units removed |
| Sun 20 Dec 2026, 16:15 | OD2, OD4 | OD2: the form does not change the domain contract. OD4: the real loader is SCAT's `read_vault` through an adapter WP5e builds (the stand-in leaves `tests/` only if it becomes that adapter); the differential must not call SCAT's check context to build its input | defaults |
| Sun 20 Dec 2026, 16:15 | OD3 (SCAT's runtime) | No amendment. Mission R-4 asks that the SCAT pairing pass SCAT's suite, and the default makes SCAT's behaviour the oracle; whether SCAT's checks run on the base's engine at runtime is an engineering choice inside the mission. WP5e proves equality for the eight; switching SCAT's runtime to the base's engine is weighed in WP5f or the M2 tidiness pass, on evidence (speed, error messages identical) | non-goal here |
| Sun 20 Dec 2026, 16:15 | Scope approval (ACE, under the mandate) | Approved with U1 and U7 removed; starts after WP5c's coupling mechanism (U2) and with WP5b's records loader stand-in replaced as above | approved; execute after WP5c U2 |
