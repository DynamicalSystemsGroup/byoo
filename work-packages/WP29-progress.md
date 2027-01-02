# WP29 progress (PM13)

Newest at the top. Written by the PM at each event: a unit reported, merged or pushed back; a gate result; a blocker. Times are New York.

## Wed 30 Dec 2026, 20:06: WP29 accepted

- **Accepted by the ACE** at 20:06 (WP29-decisions), with Linux CI green at `e1155352`. Units: U1 (the text, `57b3d91f`), U2 (the playbook executable, `c59840ca`), U3 (the records, `30f4290c`), U3b (the working copy as the head, `79b9755b`). Nothing open.

## Wed 30 Dec 2026, 20:01: U3b merged; WP29 ready for acceptance

- **U3b** merged into `dev`: `history_of_index(root)` reads the record's history and appends the working copy as the head; a temporary repository whose uncommitted working copy reverts an item pins it (the mutation red on the test's own assertion; the newest-first mutation equivalent, since the check unions earlier statuses). Fix round: the temporary commit is independent of the user's git config (`--no-verify`, `commit.gpgsign=false`), passing under a failing template hook, signing on, and no global identity. Fresh review and delta check PASS. Gate: `scripts/check.sh --full` rc 0, 3,849 passed, 4 skipped, 6 xfailed; Linux CI green at gate merge `742d614d`.
- **WP29 is ready for the ACE's acceptance.** The closing review's R-1 to R-9 were MET but for D1 and D2, both fixed in U3 and freshly reviewed; the ACE's two carry-forwards (applied stays applied; the working copy is the head) are in.

## Wed 30 Dec 2026, 19:31: U3 merged; U3b building

- **U3** merged into `dev` at `30f4290c` after its fix round (D1, the planted case asserts the check's whole answer; D2, the check follows the contract a ruling landed in: an applied item's ids include its request's, read against the live README, a contract's birth Version reached) and a fresh full read PASS (every mutation red on an assertion; WP27's nine rows pass at their landing Versions). Gate: `scripts/check.sh --full` rc 0, 3,809 passed, 4 skipped, 6 xfailed; Linux CI green at gate merge `9af134eb`.
- **U3b** (the ACE's ruling: a surviving mutation is a defect in the test) building: a temporary repository whose uncommitted working copy reverts an item pins that the working copy is the head. WP29 goes to the ACE for acceptance once U3b merges.

## Wed 30 Dec 2026, 19:13: U3's records built; the closing review

- **U3** at `c70c8c4a`: Q9 applied (C-B5 at 0.5, the playbook contract at 0.1), the examples record already current; the check that an item once applied stays applied (the ACE's carry-forward from WP26), about 2 s with its history scan.
- **Closing review (R-1 to R-9)**: OPEN on two items, everything else MET (the gate held, both WP29 merges after his 15:36 review; one mutation per R-3 to R-6 red; the glossary and vocabulary clean; `uv.lock` unchanged). D1: the planted case went red by an unpacking error, which the ACE ruled does not count; the fix asserts the check's whole answer, naming Q1. D2: the check cannot name a contract born after its request (C-P6 for Q9); the reviewer's three-edit fix is put to the ACE.
- The forced edits of U2, in full (the progress entry named two): `notes/mission-2/logical/boundaries.md` (the `Row` line), `tests/scripts/test_examples_record.py` (`PROFILE_ROWS`), `tests/logical/test_logical_fa1_listing_rows.py` (`Row`'s fields gain `plays`), and line-number anchors only in `notes/mission-3/examples/dock_gate.md`, `fishery.md`, `route_choice.md` and `tender.md`.

## Wed 30 Dec 2026, 18:17: U2 merged

- **U2** (R-3 to R-6, D-2, D-3): the playbook executable: `Play`, `GameDeclaration.playbook` (empty by default), the refusals at assembly (empty text, a fourth value for whether a play worked, an undeclared role or stage, naming the playbook), `Row.plays` in declared order chosen by address only, the review desk's guidance as a declared playbook, the Q9 pin turned. Review PASS WITH FIXES, all tests (C-P6.3 over real moves, C-P6.4's four values listed alike, C-P6.8's planted action, condition, metric and ledger names, and three small cases); the fix round's fresh delta review PASS (no leak from the two-roles test; four mutations red). The forced edits to `boundaries.md`'s `Row` line and `PROFILE_ROWS` were judged forced. Gate rc 0 (3,790 passed, 4 skipped, 6 xfailed); `ci/WP29-U2` green at `b75dfe19`; merged `c59840ca`. U3 (records, Q9 applied, the fresh review of R-1 to R-9) follows WP26's design-record edits (WP26-U6).

## Wed 30 Dec 2026, 15:45: U1 merged

- **The texts' gate:** `scripts/check.sh --full` rc 0 (3,620 passed, 4 skipped, 6 xfailed); `ci/texts-3` green at `fced8721`. Merged into `dev` at `57b3d91f`. R-2 holds: no gated path landed before his review row, and the merged text is the reviewed text but for C-B5's Version and revision line.

## Wed 30 Dec 2026, 15:39: U1 approved; at the texts' gate

- **His review of the third sitting** approved the text as written. WP29-U1 at 717d926d merged in one gate with WP26-U1b's and the other text (U1b, WP29-U1, WP27-U1 in that order); WP27-U1 takes C-B5 0.6 and its revision line, no other change. Full check running.

## Wed 30 Dec 2026, 15:21: U1 passed its delta review; sent to the ACE for the sitting

- **Delta review** PASS. Its note on the skill-file check (a negated sentence or a second skill file in one sentence passed) fixed test first at `717d926d`: *skill file* passes only inside a phrase saying it is how a play is implemented; four planted cases flagged; 441 passed over the glossary and rename checks.
- **Sent to the ACE** with WP26-U1b's and WP27-U1's text for the one sitting. A trial merge of the three onto dev: U1b and WP29-U1 clean; WP27-U1 conflicts only on C-B5's revision line (the second takes 0.6).

## Wed 30 Dec 2026, 15:11: U1 reviewed; fix round done; in delta review

- **Review** PASS WITH FIXES. **Fix round** (head `685fe9bd`): "outcome" replaced by "whether it worked" (the ACE: *outcome* is the world's, *result* a move's, *assessment* a glossary term), with a negative check; the skill-file scanner tightened to the noun sense with two planted misses flagged; default 2, C-P6.8's list and the forced edits marked for his sight. Delta review started (`briefs/wp29-u1-delta-review-brief.txt`).

## Wed 30 Dec 2026, 15:01: U1 built, in fresh review

- **U1** built at `020dc445` (9 files, 235 added, 13 removed): C-P6 0.1 (eight invariants), C-B5.3 with C-B5 0.4 to 0.5, the *play* entry, *playbook* reworded, section 8's row narrowed ("except as the way a play is implemented"), the crosswalk's `byoo:play`, a prose check of "skill file" in `test_glossary_rulings.py` (red then green), and the trace table with the ACE's default 1 line.
- **Put to the review:** "outcome" for a play's yes, no or cannot be determined, while the glossary's *outcome* means what happens in the world; a fourth value refused at assembly; a play's address as names only, with no coupling; edits beyond the named zone that the new part forces (parts.md's title and row, README section 1's count). Fresh review started (`briefs/wp29-u1-review-brief.txt`).

## Wed 30 Dec 2026, 14:50: U1 started

- **Scope:** approved by the ACE at 14:47 (`a92b5c64`).
- **U1** started: C-P6, C-B5.3, *play* (noun), *playbook*, section 8's *skill file* row narrowed to a play's implementation (his 14:40 ruling), the vocabulary checks test first, and the trace table (`briefs/wp29-u1-brief.txt`). It goes to him in one sitting with WP26-U1b's and WP27-U1's text; the critical path to that sitting.
