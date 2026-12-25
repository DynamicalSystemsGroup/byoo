# WP11: decisions log

Records typed by the agent. Under the chief engineer's mandate of 2026-12-20, carried into Mission 2 (`MISSION-2.md`, agent's defaults), the ACE holds this package's scope and acceptance gates.

| When (New York) | Item | Decision | Effect on the scope |
|---|---|---|---|
| Fri 25 Dec 2026, 13:53 | **Scope approved (ACE)** | Approved: "WP11's scope is approved as drafted, with its seven defaults; the heavy figure is scat-tools' process/instance.py." Basis: the audit and the guide check are D-1's and the breakdown's WP11; the count script is the R-12 script the scope's defaults place under `scripts/`, outside `src/byoo`, so R-13 holds. Confirmed at 5dc1b1a0 by `git show ... | wc -l`: `packages/scat-tools/src/scat_tools/process/instance.py` 358, `packages/agentic-entry/src/agentic_entry/process.py` 258, `packages/ant-entry/src/ant_entry/process.py` 255; R-12's "heavy 358" is instance.py, and the script's one table names these three paths. | The scope at `work-packages/WP11-scope-of-work.md` as at 5492bb8e; the script and test gate by the sized-gate rule; execution may start. |
