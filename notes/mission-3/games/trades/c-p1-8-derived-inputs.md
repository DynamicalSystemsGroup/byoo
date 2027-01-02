# A derived kind's reading carries no inputs in `spec/` (C-P1.8), met in the guild

| | |
|---|---|
| **Status** | WP40's D-4 page for one `spec/` lag of a clause. The guild's row is *said with effort*, since the contract says it plainly and the game had to work around the lag (the ACE's rule on kinds, through PM15); the page is where the lag is listed (unit L1; `work-packages/WP40-scope-of-work.md`, G5, D-4, R-6, default 7; `work-packages/WP40-decisions.md`, Fri 01 Jan 2027, 21:10, which owes the guild's F-6 a page or a candidate listing). The contract is clear, so no contract text is proposed. It is listed here as a phase 4 base defect for the candidate's list, and sent to the PM for the ACE's numbering. Written on Fri 01 Jan 2027 from 23:11 (`TZ=America/New_York date`); the trace is `work-packages/WP40-L1-trace.md` |
| **Finding** | The guild's F-6 (WP40-G1 at `10f0b8a33`, carried through G1.1 to G1.3) |
| **Read at** | `WP40-G1.3` at `dcfe9e1ca`: C-P1 (Version 0.8) in `parts.md`; `spec/functional/base.py::Read`; `notes/mission-3/design/candidate.md` section 4, items 1 to 34, on `dev` at `651007004` |

## 1. The clause and the lag

C-P1.8: "A derived kind is observed and never written, each value read carries its inputs, and its authority is the system of record or adapter that computes it." Its test form: "Read one through an adapter stub: the value carries its inputs."

`spec/`'s `Read` holds a value, its record's token, its source, the resolution's index, the sensor's procedure and the time taken. It has no field for the inputs, so no reading of a derived kind can carry them, and no check or ledger entry can name them.

## 2. Where the guild meets it

The guild reads two derived kinds, each computed by the host from the issues: the open claims per contributor, which the claim limit reads (level 2), and `credit_by`, each contributor's credit entered, which the distribution reads (level 3). The spike asks a credit reading to be legible to those it values (its open question 9, after S35 and S40), and the payout rests on `credit_by`. A contributor who asks which credits made their share gets the sum and its token, never the issues it came from. The game says the inputs only in its own code (`Host.record`) and in the registry's earlier credit entries, which the ledger never reads back (F-23).

## 3. The phase 4 base-defect line, for the ACE's numbering

> **A derived kind's reading carries no inputs** (WP40-L1, the guild's F-6): C-P1.8 says each value read of a derived kind carries its inputs, but `spec/functional/base.py::Read` has no field for them, so no check, listing or ledger entry can name what a derived value rests on.

Item 33 (the kinds' fields missing from `spec/`, derived kinds among them) covers the declaration's form, not the reading. The ACE decides whether this is a new item or joins 33.
