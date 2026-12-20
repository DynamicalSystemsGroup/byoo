# WP5a: decisions log

Records typed by the agent. Under the chief engineer's mandate of 2026-12-20 ("ACE holds them", `MISSION-decisions.md`) the ACE holds this package's scope and acceptance gates; each call is also listed in `driver-log.md`.

| When (New York) | Item | Decision | Effect on the scope |
|---|---|---|---|
| Sun 20 Dec 2026, 10:41 | OD1 (PC-19, evaluation under a hypothetical status) | ACE call: deferred to the later part (c), as recommended; neither WP5a nor WP5b builds it. SCAT's current as-done evaluation stays where it is and the suite keeps it honest | non-goal |
| Sun 20 Dec 2026, 10:41 | F-2 and the ANT term file | Accepted as defaults: `packages/scat-tools` declares a dependency on `byoo` (workspace); the vocabulary script's ANT term list is hand-seeded from D-1 and ant-rdf until WP6 replaces it | defaults |
| Sun 20 Dec 2026, 10:41 | Scope approval (ACE, under the mandate) | Approved; defaults approved as one item. U1 (the wiring) merges before any WP5b unit starts, per the reconciled shared-file rules | approved; execute |
| Sun 20 Dec 2026, 14:12 | SCAT test counts under the carve-out (ACE call; I asked to see any change to SCAT's counts) | WP5a-U2's review found 5745 passed, 26 skipped (total 5771, baseline 5767). The +4 are new passing cases of `tests/test_stakeholder_guard.py::test_the_old_word_does_not_name_the_s_layer`, which is parametrized over every file in `src/scat_tools`; U2 adds four files there. No existing test was lost, changed or turned into a skip. Rule from now on: a unit that adds files under `packages/scat-tools/src/scat_tools/` raises `baselines/scat-tools.md` (`Passed:` and `Total:`) by exactly the guard cases those files add, in the same unit, with a dated line naming the files and the reason. Skips stay exact; any other change to SCAT's counts still comes to the ACE before it merges. Units that each bump the baseline merge in sequence, the later one rebasing | baseline rule; U2 pushed back on this item alone |
