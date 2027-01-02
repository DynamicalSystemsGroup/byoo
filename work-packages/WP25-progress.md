# WP25 progress (PM12)

Newest at the top. Written by the PM at each event: a unit reported, merged or pushed back; a gate result; a blocker. Times are New York.

## Wed 30 Dec 2026, 13:54: WP25-F merged; for the ACE's acceptance

- **Merged:** `842af82a` (check.sh --full rc=0, 3,497 passed; ci/WP25-F green). Index: Q1 ruled at 13:33; X7, F1, Q8 and F2 at 13:10; the sittings paragraph records the first sitting. Request 1 gains a Ruled header row (13:10, 13:33, 13:34); its questions stay as put. 3.1 (b) to (d) and 4.5 (b) and (c) rewritten to the rulings. The PM added the bearings the builder listed, evenly across options: 4.1, 4.3 (b) and (c), 4.4 (and its Options paragraph), 4.5, 5.1 and 5.2; the 2.1 and 2.2 lines were left out (the rule's estimate is the oracle's play of each move, which no ruling changes). The check (+108 lines) reads each ruling time against a decisions row titled his ruling, in full, keeps a question's items in step, and requires a bearing on a ruled question to say "as ruled (hh:mm)".
- **Review:** PASS WITH FIXES; one round with exact text (3.1 (d) and 4.3 (c) softened to the ruling's "may"; one citation form; 4.5's measured-update wording; the time matched in full), read by the PM.

## Wed 30 Dec 2026, 13:39: WP25-F started (the ACE's direction)

- Request 1 is ruled (`MISSION-3-decisions.md`, 13:10, 13:33, clarified 13:34). Before the second sitting, the ACE asked for a follow-on unit: requests 2 to 5 brought into line where a line rests on a request 1 option he did not choose (3.1 (b) to (d); 4.5 (b) and (c)), batch 1 marked ruled in the index with the row times, and the check extended to read them. Brief: `briefs/wp25-f-brief.txt`. The places where a ruling newly bears are listed for the ACE, not edited.

## Wed 30 Dec 2026, 12:39: accepted by the ACE (12:02)

- **Accepted** at `af18d1ab` over `d3e3f49a` (`WP25-decisions.md`, 12:02), with the five points of the delivery accepted. Request 1 goes to the chief engineer first; WP26 is scoped once his rulings on it are recorded in `MISSION-3-decisions.md`.

## Wed 30 Dec 2026, 11:55: delivered to the ACE for acceptance

- **Merged:** U3 (`d3e3f49a`; check.sh --full rc=0; ci/WP25-U3 green). The every-id test runs unconditionally; a new check holds the index's contract cells equal to each question's Contract cell, red first with four planted mismatches; six index rows reconciled (Q1, X7, F1, Q8, X2, X6); a sitting column (batch 1 first, batches 2 to 5 second).
- **F1:** the dated correction line (11:41) is in the research record's F1 row, the examples record's F1 result and the review desk entry's F1 row, with the clause that *wrong* now rests on the glossary limb (the ACE's calls at 11:38 and 11:46). No relabel.
- **Package reviews:** against R-1 to R-8, PASS WITH FIXES (two questions' form: 5.1's options to one sentence; four questions that asked two things; one bearing; the form aligned across files). Vocabulary, PASS WITH FIXES (seven senses: an assessment's move result; *outcome* kept for the world; a refusal's fault, not its kind; *permit* glossed; the C-B2 title note; *coupling* for a C-K4 entry; *binding* for the custodian's components). Both fixed in one round and read by the PM.
- **Size:** `tests/scripts/test_design_record.py` is 822 non-blank lines (U0's 726, accepted at 10:53, plus U3's check and planted cases).
- **The record:** twenty items; fifteen questions and one notice in five requests; change 14, new 2, ruling 3, none 1; every option marked where no record names it ("constructed for this request").

## Wed 30 Dec 2026, 11:40: U1 and U2 merged; U3 started

- **Merged:** U1 (requests 1 to 3, the F6 notice) and U2 (requests 4 and 5) in one gate (`bb58a4c3`; check.sh --full rc=0; ci/WP25-U1-U2 green; dev's one record commit taken in with the fast check green). With all five files present, the design record check binds every id: 49 passed, none skipped.
- **Reviews:** each unit had a fresh review (PASS WITH FIXES: 18 items for U1, 16 for U2), a fix round, a fresh delta review (PASS WITH FIXES: 9 and 8 items with exact replacement text), and a verbatim round read by the PM. Main fixes: incomplete ruling lines; Mission 2's *guidance* (per-action text with strength) misread; options marked "constructed for this request" where no record names them, evenly; RK's mapping of the result kinds stated as a reading with its two strains; 5.1's limits on a dropped last entry; mutual bearing lists.
- **F1:** U1's review found the research and examples records say the contract is silent on an undetermined condition, while C-K2.3, C-K2.8 and C-B5.9 speak to it. The ACE's call (11:38): U3 adds a dated correction line to each F1 row; blast radius amended for that line.
- **Started:** U3, the record closed (`briefs/wp25-u3-brief.txt`).

## Wed 30 Dec 2026, 11:10: U0 merged; U1 and U2 started

- **Scope:** approved by the ACE at 10:46 with the twentieth item RK (the typed result of a move) at 4.4 and two sittings; counts applied (`39b4285f`).
- **Merged:** U0, the design record's index (`notes/mission-3/design/README.md`, twenty rows) and its form check (`tests/scripts/test_design_record.py`), in one gate with WP23-U1b (`7bf6148c`; check.sh --full rc=0; ci green). Review PASS WITH FIXES, with every check stubbed in turn to show its planted cases go red; one fix round bound the batch counts and the record holders. Size 726 non-blank lines, over the guide; accepted by the ACE at 10:53.
- **Started:** U1 (requests 1 to 3, the F6 notice) and U2 (requests 4 and 5) in parallel (`briefs/wp25-requests-brief.txt`).
