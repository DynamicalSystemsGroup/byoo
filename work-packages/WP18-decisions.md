# WP18: decisions

Approvals and calls for WP18, the pruning (`WP18-scope-of-work.md`), with the time (New York). The ACE approves the scope and accepts the package under the chief engineer's mandate (`MISSION-3.md`).

| Time | Item | Record |
|---|---|---|
| Sun 27 Dec 2026, 16:35 | **Scope approved, with two edits (ACE)** | The draft at 2ee68726 checked against `MISSION-3.md` (R-1, D-1, R-16, the pruning defaults) and the closing plan's section 3: the deleted set matches the plan's repository paragraph; Mission 2's architecture records stay, the superseded WP13 drafts among them (default 1, agreed: R-1's exception governs); the extra deletions in default 3 exist only for the deleted code (agreed); the 11 defaults are approved. **Edits, made by the PM before U0:** (1) R-10 and default 8: `rdflib` stays, because the crosswalk build (`notes/mission-2/crosswalk/build.py`, kept) imports it; move it to a dependency group for the records tooling, not the runtime. `pyshacl` leaves. (2) D-3: `scripts/check.sh` gains `uv run python notes/mission-2/crosswalk/build.py --check`, so the crosswalk is gated once `tests/records` is deleted; R-12's search and R-10's fresh-checkout sync cover it. **Not in WP18:** `.claude/agents/pm.md` (its default 4) is the ACE's to update, done separately. Next: the PM applies the two edits, pushes, and splits the package into units. |
