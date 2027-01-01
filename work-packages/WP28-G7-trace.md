# WP28-G7: trace of the engine slot's clause text

Brief: `work-packages/briefs/wp28-g7-brief.txt` (PM15; the G-7 rows of `WP28-decisions.md`, Fri 01 Jan 2027, 12:14 and 12:15). Head read: `b185f8c33`. Deliverable: `notes/mission-3/design/proposals/engine-slot.md`. No contract and nothing in `spec/` was edited.

## Sources read

Fri 01 Jan 2027, 12:17 (EST). His ruling (`MISSION-3-decisions.md`, 12:13) and W-1's yield (19:51 on 31 Dec, the same file and `WP32-decisions.md`); `notes/mission-3/design/review-round-2027-01-01.md`; `notes/mission-3/design/sequencing.md` section 6. The brief named the null filling's source as `notes/mission-3/research/mitigations/sequencing.md`, which does not exist; PM15 corrected it to `sequencing.md` section 6 while this unit ran, and that was already the file cited. W-1's clauses come from `notes/mission-3/research/reuse/recommendation.md` section 2, the packet's A3 and H13 to H16 (read, not edited), WP35-M2's section 8 (`notes/mission-3/research/mitigations/worker.md`, read), the WP30 rows of 14:46, 15:00, 15:02, 16:08 and 16:17, the WP31 rows of 11:32 and 19:26, and a search of the contracts for *queued*, *atomic* and *in its call*.

## Calls made here (low-level, for the ACE)

- *C-P4's sequencing sentence* read as C-P4's fourth Interface item, the one that declares the sequencing rules; the proposal adds to it and changes none of its three sentences.
- W-1's text is in no contract yet, so item 3 proposes the reach in a form that enters with W-1's text under either option of A3, leaving A3 open. The clauses keep today's words for the null filling.
- CometBFT is named in the proposed C-P4 text as a physical choice with its record, since the contracts are logical.
- C-B1.2 and C-B2.6 take no reach sentence: WP35-M2 reads neither as needing text, and both hold on either filling. C-B5.2 (H16) is named open, not confined: its question comes up on the null filling too.

## Checks

Quotes checked verbatim against `parts.md` and `adapter.md` with `grep -F`: every quoted passage was found once. The results of the brief's checks are in the commit that carries this trace.

## Fix round

Fri 01 Jan 2027, 12:28 (EST). PM15's fresh-review fixes F1 to F11, with the optional line 51 taken, applied as given, against `9b40bd79c`. The one departure: line 73 keeps its label, "**Proposed reach:** none to the clause.", ahead of F1's sentence. The page no longer settles H13 or H15. It names the two ambiguities in the proposed C-P4 sentence (open points 4 and 6) and adds open point 11, the word *slot*.
