# WP31: progress

The PM's running record of the applying package's units (append-only). The board holds each unit's state; the decisions file holds the calls.

| Time | Entry |
|---|---|
| Thu 31 Dec 2026, 08:45 | PM14 starts U1 (the text for his review) and U2 (the potentials check) together, as the ACE directed at approval, so D-2's result reaches him with D-1. Briefs: `briefs/wp31-*.txt`. After U1's fresh review, the diff and trace go to the ACE. |
| Thu 31 Dec 2026, 09:21 | U1's fix round (`95bf54525`) passed its delta review: all twelve resolved, one defect (a package id in a tests/ docstring) fixed with two trace wordings in `ac8402868`, verified from the diff. D-1 and request 7 sent to him by the ACE at 09:17. U2b merged at `f7523c1c7`: its gate CI was red on 13 stale anchors from the examples record into `spec/logical/declarations.py` (the new `Rule.__post_init__` moved them four lines); fixed in `08090cf76`, regated (3917 passed, 4 skipped, 6 xfailed; CI green). U2 now merges dev to turn its two unknown-form tests. |
