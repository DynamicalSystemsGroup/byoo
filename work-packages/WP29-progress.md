# WP29 progress (PM13)

Newest at the top. Written by the PM at each event: a unit reported, merged or pushed back; a gate result; a blocker. Times are New York.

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
