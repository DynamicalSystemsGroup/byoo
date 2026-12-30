# WP25 progress (PM12)

Newest at the top. Written by the PM at each event: a unit reported, merged or pushed back; a gate result; a blocker. Times are New York.

## Wed 30 Dec 2026, 11:40: U1 and U2 merged; U3 started

- **Merged:** U1 (requests 1 to 3, the F6 notice) and U2 (requests 4 and 5) in one gate (`bb58a4c3`; check.sh --full rc=0; ci/WP25-U1-U2 green; dev's one record commit taken in with the fast check green). With all five files present, the design record check binds every id: 49 passed, none skipped.
- **Reviews:** each unit had a fresh review (PASS WITH FIXES: 18 items for U1, 16 for U2), a fix round, a fresh delta review (PASS WITH FIXES: 9 and 8 items with exact replacement text), and a verbatim round read by the PM. Main fixes: incomplete ruling lines; Mission 2's *guidance* (per-action text with strength) misread; options marked "constructed for this request" where no record names them, evenly; RK's mapping of the result kinds stated as a reading with its two strains; 5.1's limits on a dropped last entry; mutual bearing lists.
- **F1:** U1's review found the research and examples records say the contract is silent on an undetermined condition, while C-K2.3, C-K2.8 and C-B5.9 speak to it. The ACE's call (11:38): U3 adds a dated correction line to each F1 row; blast radius amended for that line.
- **Started:** U3, the record closed (`briefs/wp25-u3-brief.txt`).

## Wed 30 Dec 2026, 11:10: U0 merged; U1 and U2 started

- **Scope:** approved by the ACE at 10:46 with the twentieth item RK (the typed result of a move) at 4.4 and two sittings; counts applied (`39b4285f`).
- **Merged:** U0, the design record's index (`notes/mission-3/design/README.md`, twenty rows) and its form check (`tests/scripts/test_design_record.py`), in one gate with WP23-U1b (`7bf6148c`; check.sh --full rc=0; ci green). Review PASS WITH FIXES, with every check stubbed in turn to show its planted cases go red; one fix round bound the batch counts and the record holders. Size 726 non-blank lines, over the guide; accepted by the ACE at 10:53.
- **Started:** U1 (requests 1 to 3, the F6 notice) and U2 (requests 4 and 5) in parallel (`briefs/wp25-requests-brief.txt`).
