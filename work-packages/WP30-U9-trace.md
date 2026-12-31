# WP30-U9: trace of the delta review's fixes to the text for 8.2 to 8.6

The delta review of WP30-U56 (WP30-U5 and WP30-U6 joined) failed (`work-packages/WP30-decisions.md`, 15:14). Each change made to the joined text, with the finding it answers and its basis by time. Drafted by WP30-U9 on Thu 31 Dec 2026 at 15:19, after WP31's merged text, which sequences C-B2's revision for this sitting as 0.4 to 0.5. Versions: C-B5 0.12, C-B2 0.5, C-P4 0.5, C-P3 0.4.

| Change | Finding | Basis (time) |
|---|---|---|
| C-B5.34 (text and test form), C-B5.37 (text and test form), C-B5's Interface (*C-B5 sequencing*), C-B2's Interface (run time), `sequencing.md` E-7 and E-12: the oracle holds an execute's answer, and a later execute asking it reads the answer in its own resolution, within that call's bound; byoo keeps no answer between calls, as `spec/logical/declarations.py::Hooks` has it | "Taken when the oracle gives it, read by a later query" had nothing behind it: no operation returns an answer and the working state holds none; it also clashed with C-B2.6's bound per call | the ACE's call (a), 15:14, reading his choice of 15:00 |
| C-B5.35, C-P4.13, `sequencing.md` E-8: 8.6's composition claimed only for moves with a write that the stale test judges again and settles in that resolution, and, under the null, for every move settled where it is judged; the two cases outside it named for his sight | The claim read wider than it holds: a move with nothing to write is judged and applied in one resolution and never judged again | the ACE's call, 15:02; the delta review's finding 2, 15:14 |
| `sequencing.md` E-1 (*Takes*): an oracle's answer is no item; an estimate's is E-8's, an execute's is read later | Followed from the call on an execute's answer | 15:14 |
| C-B5.37, E-12: "replied to with its answer unresolved" | Every request is resolved at its index, so "replied to unresolved" was wrong | 15:14 (non-blocking fixes) |
| C-B5.37's null test form: a write's result | "An act's result" also covered an execute, whose answer is not in its call | 15:14 (non-blocking fixes) |
| C-B5.34, C-B5.35, C-B5.37 and C-P4.13 trace cells: his choice and the ACE's calls cited by time | The cells cited the decisions file without a time | 15:00; 15:02; 15:14 |
| C-P3.6's test form (C-P3 0.3 to 0.4, after WP31's 0.2 to 0.3) and its README cell: no oracle call for an estimate at run time | An execute's oracle is called at run time, so the test as written failed for an execute | 15:14 |
| Revision lines of C-B5 0.11 to 0.12, C-B2 0.4 to 0.5 and C-P4 0.4 to 0.5 | They described the replaced text | 15:14 |
