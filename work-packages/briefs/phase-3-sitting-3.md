# Phase 3, third sitting: the remaining contract and glossary text

Three texts carry your rulings on requests 2 to 5 into the contracts (`notes/mission-2/architecture/contracts/`) and the glossary. Each has passed a fresh review, and no `spec/` change follows until you have reviewed it (R-15). Each text's trace table cites your rulings by time and marks every point that goes beyond the options you chose.

| Text | Rulings | Read it | Trace table |
|---|---|---|---|
| A. Metrics, done and held (WP26-U1b, `1628b15f`) | 2.1, 2.2 | `git diff 90bb2c4e WP26-U1b` (5 files, +42/-9) | `work-packages/WP26-U1-trace.md`, "Batch 2" |
| B. Hookups, ledger and logs (WP27-U1, `293ee8e4`) | 4.1 to 4.6, 5.1, 5.2 | `git diff dc899f51 WP27-U1` (9 files, +233/-105) | `work-packages/WP27-U1-trace.md` |
| C. Playbooks (WP29-U1, `717d926d`) | 3.1; *play* and *skill file* (14:40) | `git diff dc899f51 WP29-U1` (9 files, +266/-13) | `work-packages/WP29-U1-trace.md` |

## The points beyond your options

**A. Metrics.** No potential is required; one, if declared, is a function from the metrics to the nonnegative reals (C-P3.5, C-P3.8). Glossary lines that said every game has a potential are reworded; no entry is added or removed.

**B. Hookups, ledger and logs.**
- A reading carries its source as a label, the sensor's declared procedure and the time it was taken; a sensor that declares no procedure is refused at assembly.
- The base checks no proof of a source; a stronger rule is the custodian's.
- The two state machines are one table in C-B5. A decision is admitted, admitted with a warning, or refused, and a refused decision makes no move. A move is applied or queued, and a queued move is applied or stale. Stale is reached only from queued, and is a move's final state, not a refusal.
- An actuation with no receipt leaves its move queued with the status unknown. The base sets no timeout, and a late receipt arrives as an input of a resolution.
- A move's identity is optional, given by the caller only where the move must not happen twice, scoped to the case, and spent when the decision is admitted. A refused decision spends none.
- A move that writes several systems of record is applied when every write is done, stale when any is found stale, and queued otherwise. **No atomicity is added.**
- A write's receipt reads *done*, where it read *actuated*.
- The ledger is a hash chain per case. An anchor is accepted by the check, never required or stored by the base.
- One bounded line per call. The base has no store: the store clauses move to the custodian's tooling, listed as moved. C-B3 is retitled "Ledger, with the event schema".
- Consistency edits your rulings force elsewhere: stale removed from four contracts' refusals, *actuated* changed to *admitted* where it meant the decision (including one test form in text A's approved clause C-B5.9), and "log store" removed. Ten contracts rise one minor each; every edit is listed in its own section of the trace.

**C. Playbooks.**
- A playbook is a collection of plays. A play is found by role and stage, each optional. This is your "addressable situations" read in its simplest form; a key on the state of play could be added if you mean more.
- Several plays may share an address and are returned in declared order. No address needs a play.
- A play gives a course of action, how to assess or interpret it, and when it has run its course. Whether it worked is yes, no or cannot be determined. The base keeps no record of that answer, and a fourth value is refused at assembly.
- A playbook names no action, domain kind, metric, ledger trigger or condition of the state of play (C-P6.8).
- The glossary gains *play* as a noun, set apart from playing; *playbook* is reworded; and "skill file" is allowed only as how a play is implemented, enforced by a check.

## Merge order after your review

A, then C, then B. B then takes C-B5 0.6 and rewrites its revision line, with no other change.
