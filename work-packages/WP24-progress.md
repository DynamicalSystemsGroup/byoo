# WP24 progress (PM12)

Newest at the top. Written by the PM at each event: a unit reported, merged or pushed back; a gate result; a blocker. Times are New York.

## Wed 30 Dec 2026, 10:18: delivered to the ACE for acceptance

- **Merged:** the five games in one gate (`8ede9826`: check.sh --full rc=0, ci green, then dev's records taken in with the fast check green); U6, the index's results and discoveries tables and the record check's deferred bindings (`0e374287`: check.sh --full rc=0, ci/WP24-U6 green).
- **Results** (`notes/mission-3/examples/README.md`): wrong F1, F2, F3, F4, F6, Q2, Q7 (F1 and Q2 because the contract is silent); not expressible Q1, Q8, Q9; not a fault Q6 (home none). Every other row's home is phase 3. No row held.
- **Discoveries:** seven, all phase 3: one fault (a move that leaves the mover's cost unchanged is admitted) and six questions (the potential, exact or ordinal; the weights name a metric, not a mover; the second badge while a receipt is dropped; a late receipt has no input; no chain check over several entries; a guard cannot read the move's parameters). The last was found by the package review, from fishery's quota overshoot.
- **Package reviews:** the review against R-1 to R-10 found PASS WITH FIXES, with the R-5 scratch changes run for F2, F3, F4, F6 and Q7, each turning its row red. The vocabulary review found PASS WITH FIXES (*reading* used for an assessment's output; *effect* in a test name). Both were fixed in one round of 14 lines and read by the PM.
- **For acceptance:** the PM's call to relabel Q1 from wrong to not expressible; R-8's range from U0's merge includes WP23's merged commits, while WP24's own diff touches only `tests/contract_examples/`, `notes/mission-3/examples/` and `tests/scripts/test_examples_record.py`; the scope's D-1 names `sealed_tender.py`, and the module is `tender.py` (the ACE's rename).

## Wed 30 Dec 2026, 09:56: the five games reviewed; one gate for the five

- **Reviews:** U2 PASS; U1, U3, U4 and U5 PASS WITH FIXES, each fixed in one round and read by the PM. Fishery's Q1 is now **not expressible** (no slot for a law of the world's own motion; same kind as Q8 and Q9), and its field-list pin became a behaviour pin. Tender now binds through `emulated_bind`, and its R-5 scratch is a predecessor field on `Envelope` (one test red, eleven green). Dock gate dropped a retired word.
- **Discovery candidates** named in the entries for U6: route choice three (the potential, exact or ordinal; a move that leaves the mover's cost unchanged is admitted; the weights name a metric, not a mover); dock gate two (the second badge while a receipt is dropped; a late receipt has no input); tender one (no chain check over several entries).
- **Gate:** the five merged in one gate (disjoint files; one full check instead of five). The first run failed CI on the identifier check: two review desk test names used the retired identifier `permit`. They were renamed (`bd1499f0`), and the gate was rebuilt and is running.
- **Next:** U6 (`briefs/wp24-u6-brief.txt`) after the merge.

## Wed 30 Dec 2026, 09:35: U0 merged; the five games started

- **Merged:** U0, the record's check and the index skeleton (`74833f6e`); the size of 781 lines accepted by the ACE; the game once named with a word the one-binding check retires is `tender` (the ACE confirmed); review PASS WITH FIXES (a false claim about the nearest examples' grants; a guard without a planted case), fixed.
- **Started:** U1 fishery, U2 review desk, U3 dock gate, U4 route choice, U5 tender, in parallel from `74833f6e`.

## Wed 30 Dec 2026, 08:52: scope approved; U0 started

- **Scope:** approved by the ACE at 08:51 (`WP24-decisions.md`), after a fresh drift review (PASS WITH FIXES, folded in) and the ACE's note of 08:50 ('not expressible' is a finding).
- **Units:** U0, the record's check and the index skeleton (`briefs/wp24-u0-brief.txt`); then U1 fishery, U2 review desk, U3 dock gate, U4 route choice, U5 sealed tender in parallel (each its module, its test file, its entry); U6 the index's results and discoveries tables, the last real tests, and the fresh reviews.
