# WP28-T5: trace

His answers, `work-packages/MISSION-3-decisions.md`, Fri 01 Jan 2027, 22:26, on the packet the ACE re-sorted at 22:19 from his draft of 22:06: the open-circuit check, refuse both (a read nothing can supply, a stage no path can reach); H20, no rule. Brief: `work-packages/briefs/wp28-t5-brief.txt`. Worktree `byoo-wt/WP28-T5`, branch `WP28-T5`, made from `dev` at `77f24492d` (C-B1 0.8). Written on Fri 01 Jan 2027, 22:28 to 22:31 (`TZ=America/New_York date`).

**Where the clause goes.** `bindings.md` holds assembly's refusals beside C-B1.6, C-B1.13 and C-B1.17, in C-B1's table and its Refusals paragraph, so the clause is C-B1.18 there. **T5's oracle check**, as the 22:19 row names it, is C-B2.3: the sweep's #4, assembly checks an oracle's call, signature, names, version and bound without calling it, applied in WP28-T2 with WP40-T5's (a) by his ruling of 19:30. WP40-T5's own text is a move's update, not an oracle check. C-B1.18 cites C-B2.3.

## The changes

| # | Place | Old text | New text | Source |
|---|---|---|---|---|
| 1 | `bindings.md`, C-B1's table | (none: the table ends at C-B1.17) | C-B1.18, a new row: assembly checks that the declaration's wiring closes, as one check over its graph, naming each open end; C-B1.6, C-B1.13, C-B1.17 and C-B2.3 cited as the open ends already refused; two more refused: "a read nothing can supply, that is a fact a guard, update or measure reads with no bound sensor, no oracle answer, no declared starting value and no write by any move or update, naming the fact and what reads it; and a stage no path can reach, that is a stage no sequence of actions from its lifecycle's entry (C-P2.10) leads to, naming the stage"; the check reads the declaration alone. Trace and test form as the row gives them | His answer of 22:26; the ACE's drafts of 22:06 and 22:19; the brief, item 1 |
| 2 | `bindings.md`, C-B1's Version | "**Version.** 0.8." | "**Version.** 0.9." | The brief, Versions |
| 3 | `bindings.md`, C-B1's Revision lines | (the last is 0.7 to 0.8) | "**Revision 0.8 to 0.9 (1 Jan 2027, his ruling of 22:26 on the open-circuit check, refuse both).** C-B1.18 added: [...]; Refusals (`work-packages/WP28-T5-trace.md`)." | The brief, item 1 |
| 4 | `bindings.md`, C-B1's Refusals | "naming the actuate slot (C-B1.17). At run time" | "naming the actuate slot (C-B1.17); a read nothing can supply, naming the fact and what reads it, and a stage no path can reach, naming the stage (C-B1.18). At run time" | C-B1.18 |
| 5 | `candidate.md`, section 4, base defect 13 | "It was traded to phase 4 in WP36-T1." | "It was traded to phase 4 in WP36-T1. It now also covers the open-circuit check's two new refusals (C-B1.18, his ruling of 22:26): a read nothing can supply and a stage no path can reach, built in phase 4 in `spec/`." | The brief, item 2 |
| 6 | `candidate.md`, section 4, H20's line | "later, with the custodian's operating guide." | "no rule, as he answered at 22:26. The engine and the ledger are distinct functions, and whether they fail together is a fact of the physical build. C-B5.18 stands as written, and the custodian's operating guide states it." | His answer of 22:26 on H20; the brief, item 2 |
| 7 | `whole-design-review.md`, H20's row, options cell | "(b) the proposed option \|" | "(b) the proposed option. **His answer** (`MISSION-3-decisions.md`, Fri 01 Jan 2027, 22:26): no rule, and C-B5.18 stands as written. The engine and the ledger are distinct functions, and whether they fail together is a fact of the physical build, so N10's ledger-down part is met by that choice, and the custodian's operating guide states it \|" | His answer of 22:26 on H20; the brief, item 3 |
| 8 | Design README, contracts table, C-B1 | "C-B1.1 to C-B1.17 \| 0.8" | "C-B1.1 to C-B1.18 \| 0.9" | Change 2 |
| 9 | Design README, the 22:06 index row, last cell | "his word: refuse both (a read nothing supplies, a stage not reachable)" | adds "; the two refusals carried in C-B1 (Version 0.9) (WP28-T5), C-B1.18" | As earlier rows name the Version that carries a clause |
| 10 | Design README, the 22:19 index row, last cell | "H20 needs no rule (physical coupling decides); [...]; refuse both" | "H20 needs no rule (physical coupling decides), the candidate's H20 line and the packet's H20 row reworded (WP28-T5); [...]; refuse both, carried in C-B1 (Version 0.9) (WP28-T5)" | As change 9 |
| 11 | `whole-design-review.md`, section 1's summary of 2.2 | "H20: may a binding declare that a write needs a known append, so that no write applies unrecorded while the ledger is down (C-B5.18)?" | "H20, answered at 22:26: no rule, and C-B5.18 stands as written." | His answer of 22:26 on H20; PM15's fix round |
| 12 | `whole-design-review.md`, the N10 coverage row | "\| 0, and 2 for the ledger down \| [...]; for play while the ledger is down, H20 \|" | "\| 0 \| [...]; for play while the ledger is down, the physical build, which the custodian's operating guide states (`MISSION-3-decisions.md`, 22:26; C-B5.18 as written) \|" | The 22:26 row: the ledger-down part is met by the physical choice, rung 0 with the guide; PM15's fix round |
| 13 | `t4-actuation.md`, B's text (two places) | "C-B1.18 (drafted)"; "adds C-B1.18 [...] Numbered C-B1.18 because G5b proposes a C-B1.17;" | "C-B1.19 (drafted; C-B1.18 went to the open-circuit check, WP28-T5)"; "adds C-B1.19 [...] Numbered C-B1.19 because G5b's C-B1.17 and the open-circuit check's C-B1.18 are taken;" | Review round A, item 1; historical traces and decisions rows left as they are |
| 14 | `synthesis.md`, T4's B text bullet (line 99) and the picks paragraph (line 175) | "C-B1.18" (four times); "because G5b proposes a C-B1.17;" | "C-B1.19"; "because G5b's C-B1.17 and the open-circuit check's C-B1.18 (WP28-T5) are taken;" | Review round A, item 1 |
| 15 | `bindings.md`, Gaps and terms | (none) | "A declared starting value (C-B1.18): no part declares a fact's starting value yet; phase 4's build adds the form (base defect 13). Until then that source is empty, and the check runs on the other three." | Review round A, item 2 |
| 16 | `parts.md`, C-P2's Refusals | "a duplicate event kind. At run time" | "a duplicate event kind; a stage no path from its lifecycle's entry can reach, refused by assembly's check of C-B1.18. At run time" | Review round A, item 3: a pointer with no change of meaning, so C-P2's Version (0.11) is not raised |
| 17 | Design README, the 22:06 index row, last cell | "(WP28-T5), C-B1.18 \|" | "(WP28-T5) \|" | Review round A, item 4 |

The 22:26 row needs no index row of its own, since it doesn't carry the phrase the index lists. `spec/` is not edited: the build is phase 4's (base defect 13).

## Checks

All run in the worktree after `git add` of the changed files (five, then seven from round A), on Fri 01 Jan 2027, 22:31 to 22:32, again after PM15's fix round (changes 11 and 12) at 22:33, and after review round A (changes 13 to 17) at 22:38:

- `tests/scripts/test_trade_studies.py`, `test_design_record.py`, `test_no_local_paths.py`, `test_record_pointers.py` and `tests/contract_examples`: 352 passed, 14 xfailed.
- `ruff format --check` on the changed files: already formatted.
- `scripts/check_vocabulary.py --terms scripts/vocabulary-prose-terms.txt --allow scripts/vocabulary-prose-allow.txt`: no listed word.
- No added line carries the phrase that marks a row for the index of items shown to him.
