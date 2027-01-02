# WP28-T2: trace

His rulings, `work-packages/MISSION-3-decisions.md`, Fri 01 Jan 2027, 19:30 (all as recommended), on the packet the ACE put at 19:27: (1) WP40-T5's (a), a move's update always runs at the decision; (2) the oracle sweep's #3, a listing row reads the coupling answer the case last recorded, or else cannot be determined, and never calls the coupling; (3) the sweep's #4, assembly checks the call, signature, names, version and bound without calling the oracle. Brief: `work-packages/briefs/wp28-t2-brief.txt`. Worktree `byoo-wt/WP28-T2`, branch `WP28-T2`, made from WP28-T1 (C-P2 0.9, C-P3 0.7, C-K7 0.4, C-B2 0.8, C-B5 0.24). Written on Fri 01 Jan 2027, 19:39 to 19:42 (`TZ=America/New_York date`).

Before each change the clause's text was checked against the text the page or the sweep quotes: each matched, so no item stopped. (1) is WP40-T5's section 5 (`git show WP40-T5:notes/mission-3/games/trades/update-inputs.md`) word for word, with C-B5 numbered 0.24 to 0.25 after WP28-T1. (2) and (3) give the fix, not the text: each is written with the fewest words changed.

## The changes

Each row gives the text replaced and the text put in its place; unchanged text around them is left out. The source of every row is his ruling, MISSION-3-decisions 19:30.

| # | Clause | Old text | New text | Source |
|---|---|---|---|---|
| 1 | C-P2.6 (`parts.md`) | "and its read of the prior is as before." | "and its read of the prior is as before. A move's update reads the facts it declares it reads (C-P1.9) from the prior, whether or not a guard reads the posterior. Where one of them cannot be determined the move is refused as cannot be determined, and where the update fails, with the failure's type, each naming the update (C-B5.9); where it gives a fact a value of the wrong shape, as not admissible (C-P1.13). A listing row computes no posterior and is unchanged (C-B5.4)." | WP40-T5 (a), section 5, word for word |
| 2 | C-P2.6, Trace | "(`notes/mission-3/games/trades/c-p2-6-actor.md`)" | "(`notes/mission-3/games/trades/c-p2-6-actor.md`); his ruling on WP40-T5 (`notes/mission-3/games/trades/update-inputs.md`)" | WP40-T5 (a), section 5 ("Trace, appended to each") |
| 3 | C-P2.6, test form | "a guard over the prior of that fact: as before." | "a guard over the prior of that fact: as before. A move whose update reads a fact no guard reads: with that fact unreadable, refused as cannot be determined naming the update; with it malformed so that the update raises, refused as code failure; with the update giving a value of the wrong shape, not admissible; with the fact changed outside between check and actuation, stale." | WP40-T5 (a), section 5, word for word |
| 4 | C-B5.9 (`adapter.md`) | "as the prior state, the move's parameters" | "as the prior state, with the facts the action's move update declares it reads (C-P1.9, C-P2.6), the move's parameters" | WP40-T5 (a), section 5, word for word |
| 5 | C-B5.9, Trace | "his ruling on WP40-T1 \|" | "his ruling on WP40-T1; his ruling on WP40-T5 (`notes/mission-3/games/trades/update-inputs.md`) \|" | WP40-T5 (a), section 5 |
| 6 | C-B5.14 | "Nothing is written until the decision admits and the stale test holds." | "Nothing is written until the decision admits and the stale test holds. What is written is what the move's posterior gave at the decision (C-P2.6): actuation does not compute a move's update again." | WP40-T5 (a), section 5, word for word |
| 7 | C-B5.14, Trace and test form | Trace ends "section 8)"; test form ends "by another applied action: stale." | Trace adds "; his ruling on WP40-T5 (`notes/mission-3/games/trades/update-inputs.md`)"; test form adds "An update stub counts its calls: one per admitted move, none at actuation." | WP40-T5 (a), section 5, word for word |
| 8 | C-B5.4 | "calls the coupling at any listing where no answer is kept or a fact the coupling reads has changed, and keeps the answer with its reason, a cannot-be-determined answer the coupling gives, and a failure, alike; otherwise it reuses the kept answer, a fact being unchanged while it holds the same value in the state the listing reads." | "calls no coupling: it reads the answer the case's last act kept, with its reason, a cannot-be-determined answer the coupling gave, and a failure, alike, where no fact the coupling reads has changed, a fact being unchanged while it holds the same value in the state the listing reads; otherwise the guard reads in the row as cannot be determined, with that reason." | The sweep's #3 |
| 9 | C-B5.4 | "an act's state check calls the coupling as before and neither reads nor keeps it. A coupling that reads a parameter or the posterior state is not called in a row;" | "an act's state check calls the coupling as before and keeps its answer, reading none kept. A coupling that reads a parameter or the posterior state keeps no answer;" | The sweep's #3: the act is what records the answer a row reads |
| 10 | C-B5.4, test form | "a first listing counts one call, and the row gives its answer with its reason; a second listing, in the same or another adapter session, with the same facts counts none and gives the same; change a fact the coupling reads and list again: one more call; a coupling that times out is called again at the next listing. A stub that answers cannot be determined with a reason: a second listing counts none, [...] An act on the case calls the stub afresh." | "a listing before any act on the case counts none, and the row reads cannot be determined with that reason; an act on the case counts one call, and a listing after it, in the same or another adapter session, with the same facts counts none and gives the act's answer with its reason; change a fact the coupling reads and list again: none, and the row reads cannot be determined. A stub that answers an act cannot be determined with a reason: a listing counts none, [...] A second act on the case calls the stub afresh." | The sweep's #3; the timeout test goes, as the brief says |
| 11 | C-B5.4, Trace | "the ACE's call, WP30-decisions, 17:41 \|" | "the ACE's call, WP30-decisions, 17:41; his ruling, 1 Jan 2027, 19:30 (`work-packages/WP28-oracle-sweep.md` place 3) \|" | The sweep's #3 |
| 12 | C-B5.16 | "the coupling answers a listing keeps" | "the coupling answers an act keeps for a listing"; Trace adds "; his ruling, 1 Jan 2027, 19:30 (`work-packages/WP28-oracle-sweep.md` place 3)" | The sweep's #3 |
| 13 | C-K7, Interface (`couplings.md`) | "and at a listing's row where no answer is kept or a fact it reads has changed, the answer otherwise kept with its reason (C-B5.4)." | "and at a listing's row, with no call, the answer the case's last act kept, with its reason, where no fact it reads has changed, and otherwise cannot be determined (C-B5.4)." | The sweep's #3 |
| 14 | C-B2, Interface, Assembly (`bindings.md`) | "and calls the oracle once on a probe batch of states, checking its shape. The source of the probe batch is a gap." | "and checks the bound on its calls (C-B2.6), without calling the oracle; the shape is checked on each call (C-B2.4)." | The sweep's #4 |
| 15 | C-B2.3 | "Assembly refuses a missing call, a signature that does not take a batch, a probe output of the wrong shape and reported names or version that differ from the declaration, each as a conformance finding naming the oracle and the metric." | "Assembly, without calling the oracle, refuses a missing call, a signature that does not take a batch and reported names or version that differ from the declaration, each as a conformance finding naming the oracle and the metric; a bound is checked as C-B2.6 says." Trace adds "his ruling, 1 Jan 2027, 19:30 (`work-packages/WP28-oracle-sweep.md` place 4)" | The sweep's #4 |
| 16 | C-B2.3, test form | "naming the oracle and never an output value. A conforming stub reporting nothing assembles." | "naming the oracle. A conforming stub reporting nothing assembles. A stub that counts calls: assembly counts none." | The sweep's #4 |
| 17 | C-B2, Refusals | "At assembly, conformance findings: no call, a signature that does not take a batch, a probe output of the wrong shape, reported names or version that differ;" | "At assembly, with no oracle called, conformance findings: no call, a signature that does not take a batch, reported names or version that differ;" | The sweep's #4 |
| 18 | C-P3.6, test form (`parts.md`) | "occurs at run time outside assembly's one probe call." | "occurs at assembly or at run time." Trace adds "his ruling, 1 Jan 2027, 19:30 (`work-packages/WP28-oracle-sweep.md` place 4)" | The sweep's #4 |

Versions, each with a dated Revision line: C-P2 0.9 to 0.10, C-P3 0.7 to 0.8, C-K7 0.4 to 0.5, C-B2 0.8 to 0.9, C-B5 0.24 to 0.25 (one minor for both (1) and (2)). The design README's contracts table follows. No clause id is added.

## Second commit (PM15's defaults, the ACE told), Fri 01 Jan 2027, 19:42

The first commit left three items open, as consequences of the same rulings outside the brief's list. PM15's defaults close them, in the same Versions, since nothing merged between (C-B5 0.25, C-B2 0.9; their Revision lines name the added clauses). Local `dev` was merged in first (`git merge --no-ff dev`), bringing WP40-T5's page from gate pm15-33. Each text was checked against PM15's quote first and matched.

| # | Clause | Old text | New text | Source |
|---|---|---|---|---|
| 19 | C-B5.3 (`adapter.md`) | "calls no oracle but a coupled guard's coupling as C-B5.4 says" | "calls no oracle or coupling (C-B5.4)" | The sweep's #3 |
| 20 | C-B5.22 | "calls no oracle but a coupled guard's coupling as C-B5.4 says" | "calls no oracle or coupling (C-B5.4)" | The sweep's #3 |
| 21 | C-B5.22, test form | "a first fetch counts one" | "a first fetch counts none" | The sweep's #3 |
| 22 | `bindings.md`, opening | "an outside system of record is called only at run time, except one probe call to an oracle (C-B2)." | "an outside system of record is called only at run time." | The sweep's #4 |
| 23 | `bindings.md`, gaps list | "The source of the oracle's probe batch (C-B2): the game author, or states built from the declared input names. Home: point 19." | "The source of the oracle's probe batch (C-B2): settled by his ruling of 1 Jan 2027, 19:30 (C-B2.3: assembly calls no oracle, so there is no probe batch)." (the list's form for a settled gap, as C-B3.8's entry) | The sweep's #4 |

WP40-T5's page (`notes/mission-3/games/trades/update-inputs.md`): section 5's heading "Proposed text for him (R-15), not applied" becomes "Proposed text for him (R-15), applied in WP28-T2 by his ruling of 19:30".

## Third commit (the fresh review's fixes, relayed by PM15), Fri 01 Jan 2027, 19:50

The fresh review passed with fixes; T5's (a) was found word for word. Each quoted text was checked first and matched. Same Versions (C-B5 0.25, C-B2 0.9, C-K7 0.5).

| # | Clause | Old text | New text | Fix |
|---|---|---|---|---|
| 24 | `bindings.md`, point 19 | "Named: assembly needs a signature, names and one probe call (C-B2.3); whether that refuses enough wrong oracles" | "Named: assembly checks the call, signature, names, version and bound and calls no oracle (C-B2.3); whether that refuses enough wrong oracles" | F1 |
| 25 | C-B2, Revision 0.8 to 0.9 | "the file's opening and its gap on the probe batch" | "the file's opening, point 19 and its gap on the probe batch" | F1 |
| 26 | C-B5.3, test form (`adapter.md`) | "a listing over actions a rule binds adds none to any, and one over a guard a coupling answers adds none to the oracle and sensor stubs and calls the coupling stub only as C-B5.4's test says." | "a listing over actions a rule binds, and one over a guard a coupling answers, adds none to any." | F2 |
| 27 | C-B5, Revision 0.24 to 0.25 | "C-B5.3, and C-B5.22 and its test form, to match" | "C-B5.3 and its test form, and C-B5.22 and its test form, to match" | F2 |
| 28 | C-B5.22 | "calls no oracle or coupling (C-B5.4) (C-B5.3)" | "calls no oracle or coupling (C-B5.3, C-B5.4)" | F3 |
| 29 | C-B5.4 | "A coupling that reads a parameter or the posterior state keeps no answer; its guard reads as below." | "The guard of a coupling that reads a parameter or the posterior state reads in a row as below." | F4: the first commit's sentence added a rule the ruling does not make |
| 30 | C-B5.4; C-B5 Revision 0.24 to 0.25 | "it reads the answer the case's last act kept"; "reads the coupling answer the case's last act kept" | "it reads the coupling's answer last kept for the case"; "reads the coupling's answer last kept for the case" | F5: the ruling's "the coupling answer the case last recorded" |
| 31 | C-K7, Interface; C-K7 Revision 0.4 to 0.5 (`couplings.md`) | "with no call, the answer the case's last act kept,"; "reads the answer the case's last act kept, or else" | "with no call, the coupling's answer last kept for the case,"; "reads the coupling's answer last kept for the case, or else" | F5 |
| 32 | C-B5.4 and its test form | "cannot be determined, with that reason." (no answer kept); "the row reads cannot be determined with that reason;" (a listing before any act) | "cannot be determined, with the reason that no answer is kept."; "the row reads cannot be determined with the reason that no answer is kept;" | Clarity. The other "with that reason" in C-B5.4 (the estimate, a parameter or posterior guard, a coupling's own reason) are other reasons and unchanged |
| 33 | C-B2, Interface, Assembly | "the bound on its calls (C-B2.6)" | "its bounds (C-B2.6)" | Clarity: the execute job's bound is covered |

WP40-T5's page, Status row: "in section 5 and applied nowhere." becomes "in section 5 and applied in WP28-T2 by his ruling of 19:30."

## Fourth item of the fix round (the ACE's call, WP28-decisions, Fri 01 Jan 2027, 19:50), relayed by PM15

C-P2.6's ruled text says a listing row is unchanged, and C-B5.9's inserted read set had no row exemption. The inserted text was checked first and matched. Wording, the ACE's; no meaning moves. C-B5 stays at 0.25 and its Revision line names the scoping.

| # | Clause | Old text | New text | Source |
|---|---|---|---|---|
| 34 | C-B5.9 (`adapter.md`) | "with the facts the action's move update declares it reads (C-P1.9, C-P2.6)," | "with, at a decision, the facts the action's move update declares it reads (C-P1.9, C-P2.6; a listing row reads none, C-B5.4)," | The ACE's call, WP28-decisions, 19:50 |
| 35 | C-B5, Revision 0.24 to 0.25 | "C-B5.9 (the prior holds the update's reads)" | "C-B5.9 (the prior holds the update's reads; scoped to a decision by the ACE's call, WP28-decisions, 19:50, no meaning moved)" | The ACE's call, WP28-decisions, 19:50 |

## Checks

All run in the worktree after `git add` of the six files, on Fri 01 Jan 2027, 19:41:

- `tests/scripts/test_trade_studies.py`, `test_design_record.py`, `test_no_local_paths.py`, `test_record_pointers.py` and `tests/contract_examples`: 351 passed, 14 xfailed, 1 failed: `test_record_pointers`, on `update-inputs.md` only, as WP40-T5's page was not yet on the branch. `tests/scripts/test_his_sight_items.py` is not present.
- `ruff format --check` on the four contract files, the design README and this trace: already formatted.
- `scripts/check_vocabulary.py --terms scripts/vocabulary-prose-terms.txt --allow scripts/vocabulary-prose-allow.txt`: no listed word.
- Second commit, after `git add` of its four files, on Fri 01 Jan 2027, 19:43: the same tests with `test_record_pointers.py`, 352 passed, 14 xfailed; `ruff format --check` clean; the vocabulary check finds no listed word.
- Third commit, after `git add` of its five files, on Fri 01 Jan 2027, 19:50: the same tests with `test_record_pointers.py`, 352 passed, 14 xfailed; `ruff format --check` clean; the vocabulary check finds no listed word.
- Fourth item, after `git add` of its two files, on Fri 01 Jan 2027, 19:51: the same tests with `test_record_pointers.py`, 352 passed, 14 xfailed; `ruff format --check` clean; the vocabulary check finds no listed word.
