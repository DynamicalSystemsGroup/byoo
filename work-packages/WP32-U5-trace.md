# WP32-U5: trace of the evidentiary burden

Unit WP32-U5 writes `notes/mission-3/research/reuse/evidence.md` (D-3; G3, R-6) under the WP32 scope, approved by the ACE (`WP32-decisions.md`, Thu 31 Dec 2026, 17:26), and the common brief `work-packages/briefs/wp32-common.txt`. Started Thu 31 Dec 2026, 17:29; written by 17:43 (`TZ=America/New_York date`). No private source was opened.

## Form

The brief's entry form is for the tool units. This unit's form, as the PM gave it: an opening (scope, method, summary); a requirements table (ID | requirement | source | C-B3 | C-P4); then short notes per topic (where sources part, open points). The table holds 24 rows in three topics.

## How each column was judged

- **C-B3** against `notes/mission-2/architecture/contracts/bindings.md`, C-B3 0.8 (the bundle, item (b), item (c), C-B3.1 to C-B3.18), with C-B4.3 for the actor, C-B5.16 for the heads, and C-B5.28 and C-B5.33 for the instants and the index.
- **C-P4** against `parts.md`, C-P4 0.6 (C-P4.1 to C-P4.13), judged on the slot's share. Met: its clauses keep a declaration from weakening the property, and the requirement asks nothing more of the slot. Not met: the requirement needs something the declaration lacks (only EV-22). Not addressed: the requirement does not reach the slot. A first draft marked EV-7, EV-8 and EV-10 not met for C-P4. They were changed to not addressed once the rule was written down, because the bundle and sealing are the base's (C-P4.4).
- **Partly met counts as not met** (scope default 6), with what is missing.
- **Moved clauses** (C-B3.6, C-B3.7, C-B3.10, C-B3.12, C-P4.3) are read as not addressed, with the move cited (his ruling, `MISSION-3-decisions.md`, Wed 30 Dec 2026, 14:35, 5.2).

## Sources: what was read, and how

All were read on 31 Dec 2026, from 17:29.

- **Read on the page.** RFC 3161, RFC 6962 (header), RFC 9162 and RFC 4998 (rfc-editor.org). FRE 803, 901 and 902 (LII). 15 U.S.C. §7001 (LII). 17 CFR 240.17a-4 (LII), and Release 34-96034 in the Federal Register (govinfo). 12 V.S.A. §1913 (legislature.vermont.gov). Utah H.B. 357, enrolled 2023 (le.utah.gov). Reg. (EU) 2024/1183 and Reg. (EU) 910/2014, the latter's Articles 35, 41, 42 and 46 (EUR-Lex). Implementing Regulation (EU) 2025/2531 (EUR-Lex). GDPR Articles 5(1)(e) and 17(3) (EUR-Lex). The Law Commission's project pages, on DAOs and on electronic execution. Trillian's README. Sigstore's Rekor overview. LoPucki's abstract (law review page). The repository pages of Bayern 2014 and Bayern and others 2017 (no abstract on either).
- **PDF read through pdftotext.** Each file was kept in the session's scratch area and is not committed.
  - Wyoming SF0038, enrolled 2021 (W.S. 17-31-105(d), -106(b), -109, -112, -114).
  - The Law Commission's DAO scoping paper (paras 2.37 to 2.43, 5.17, 5.20).
  - The EDPB's Guidelines 02/2025 v2.0 (paras 52 to 55, 101 to 106).
  - UNCITRAL A/CN.9/WG.IV/WP.185, the draft guide to the Model Law on Automated Contracting (paras 60, 67 to 69, 84 to 87).
  - The public ISO previews from standards.iteh.ai: ISO 15489-1:2016 (5.2.1 to 5.2.2.2, and the table of contents for 5.2.2.3, 5.2.2.4 and 5.2.3), ISO/IEC 27037:2012 (the table of contents, the scope, and 3.17, 3.18, 3.25) and ISO/PRF 14721 (the foreword, the scope and the introduction).
- **Not reachable, and so set aside** (named in the file's opening):
  - the UK Electronic Trade Documents Act 2023, s.2 (legislation.gov.uk gave HTTP 503 twice);
  - the Marshall Islands DAO Act as amended in 2023, s.111 (the PacLII host timed out);
  - the UNCITRAL Model Law's own text (HTTP 403); its article 7 is read through the draft guide;
  - iso.org's catalogue pages (HTTP 403); the previews were used instead.
- **Known only from search results, and used only for dates or names:** the Wyoming 2023 amendment SF0075 (not cited); Wyoming's DUNA act (set aside); the adoption date of 2025/2531 (16 Dec 2025, confirmed on EUR-Lex).
- **No quotation** of more than a few words; every source is described in this file's own words. The statutes and the rules are cited, not reproduced.

## Words

- *Autonomous* is in glossary section 8. It is glossed once in the opening and otherwise appears only in proper names: the statutes' *decentralized autonomous organization*, the title *Company Law and Autonomous Systems*, and the Law Commission's URL. The prose check, run on the file alone (`scripts/check_vocabulary.py --terms scripts/vocabulary-prose-terms.txt --base notes/mission-3/research/reuse`), reports those three lines and nothing else. `notes/` is outside the check's default roots, so `scripts/check.sh` does not scan the file, and no allow row is needed.
- Three words were reworded to avoid the glossary's section 8: *operator* became *keeper*, *control* became *sole manager*, and *model* became *way*. *Policy* and *protocol* are not used. *Controller* stays once, as LoPucki's term.

## Calls this unit leaves open (none taken)

- **A change to a contract's meaning, so his:** requiring an anchor (EV-5), which revises his ruling of 14:35, 5.1.
- **A new schema version (C-B3.14), so his:** an agent's principal in the bundle (EV-8).
- **Revises what C-B3.4 covers, so his:** a commitment to the payload, so that erasure leaves the chain checkable (EV-22).
- **A low-level call:** the actor's signature as a covered extension under item (b) (EV-14).
- **The custodian's, in an evidence-grade profile:** a Merkle tree, a signed head, trusted time, retention, export and backup (EV-3, EV-4, EV-16 to EV-21).

## Checks

- `uv run --frozen ruff format --check notes/mission-3/research/reuse/evidence.md`: already formatted.
- The prose vocabulary check as `scripts/check.sh` runs it: clean (the file is outside its roots; see Words).

## Review round (WP32-U5 review: pass with fixes)

Committed Thu 31 Dec 2026, 17:53 (64ea4b1d3). The branch was cut before WP30-join merged, so the file was judged against C-B3 0.6 and C-P4 0.5. Dev at 4c7f8d7e6 was merged in (a37c059de) and the file was read again against C-B3 0.8 and C-P4 0.6.

- **B1.** *Envelope* became *bundle* in the ledger sense (his ruling, 31 Dec 2026, 15:47, 8.5; glossary section 9), both in the file and in this trace.
- **B2.** The versions and the basis line.
- **B3.** Chains are one per case plus one for events with no case, linked by the engine from heads the base keeps (15:47, 8.1 (b); C-B3.8, C-B3.13, C-B5.16, C-B5.33). This reworded EV-2, EV-3, EV-5, the summary and the integrity notes. The base's head is the writer's own, so it is no witness, and the anchor stays optional.
- **B4.** EV-1 and EV-23 were met in part, so both are now not met (scope default 6).
- **N1 to N11, and size.** N1 to N11 were applied. For N5, EV-15 is now not addressed for C-B3, because publishing is a read and reads moved (C-B3.10). The repeated date in each row was dropped.
- **Tally after this round.** C-B3: 4 met, 15 not met, 5 not addressed. C-P4: 6 met, 1 not met, 17 not addressed.

## Delta round (WP32-U5 delta review: pass with fixes)

Thu 31 Dec 2026, 17:58, one commit on 64ea4b1d3. The reviewer accepted the N5 call, that EV-15 is not addressed for C-B3.

- **F1.** Two leftovers from EV-23's earlier reading are corrected, in the retention notes and in the summary: no clause yet names a correcting entry.
- **F2.** EV-1: any change is shown except a remake of a chain's last entry with its hash recomputed, which only an anchor shows.
- **F3.** EV-2: "no unique order across chains". An event that takes no index (C-B5.29, C-B5.30) sits in the chain of no case.
- **F4.** EV-4, C-P4: the base's clock appears in batch closing (C-P4.8) and as the arrival instant an order may use (C-P4.10).
- **F5.** EV-15's reason is restated. The summary's parenthesis is dropped.
- **F6, the PM's call** (scope default 6: a partial meeting is not met). EV-11 is not met for C-B3: in version 1 the schema version, the id and an observed or reported time are not covered by the hash.
- **F7.** EV-8 cites §1913(b)(3)(C).
- **F8.** This trace's layout and times.
- **Tally, recounted from the table.** C-B3: 3 met, 16 not met, 5 not addressed. C-P4: 6 met, 1 not met, 17 not addressed.
