# WP6e review: user testing to plan C plus the first users

| | |
|---|---|
| **Status** | **SKELETON**, filled before any run (U6a, Fri 25 Dec 2026, 07:14 New York; revised Fri 25 Dec 2026, 07:24 for the PM's review and the ACE's rulings of 25 Dec, which the PM relayed: the relaxed parts, M-1 to M-7). The coverage table's bindings are derived from the scope and the bound pass-1 records as they stand at `dev` `f2d29fba`. Every verdict, check output and hand-off row is blank: the pass verdicts are filled by U3 (pass 1) and U5 (pass 2), and the rest by the review (U6). |
| **Scope** | `work-packages/WP6e-scope-of-work.md` (Amendment 1, approved Thu 24 Dec 2026, 19:20), with its rulings in `work-packages/WP6e-decisions.md` |
| **Sources, read only** | `docs/user-testing/criteria.md` (the 29 criteria and their success tests), `docs/user-testing/scenarios.md` section 8.1 (the matrix), `work-packages/WP6e-runs/pass-1/*.md` (the bindings), `work-packages/future-work.md` (FW-27, FW-29, FW-39 to FW-44) |
| **Checked by** | `tests/usertest/test_review_coverage.py`: every criterion and success test of `criteria.md` is a row, judged or relaxed as the scope lists them; each relaxed row names its FW row; each judged row names an existing record of a scenario that carries it in section 8.1, and none bound as supporting only; each relaxed part names existing test nodes. The review is found by the scope's D-5 |
| **Acceptance** | By the ACE on this review and the chief engineer's walk (scope, acceptance record; D-3) |

## How to read the coverage table

- One row per success test of `criteria.md`: UC-1 has four (its acts UC-1a to UC-1d), every other criterion one, so the 29 criteria give 32 rows (criteria section 1.1).
- **Judged or relaxed** is the scope's: the 21 criteria the finish line judges, and the 8 relaxed, each with its FW row (scope, "The cut"). Relaxed means not run and not claimed (R-9); V-3 for the whole set of 29 is not met, and is stated so here.
- **Bindings** name each record by its path, then the line or section that binds the test. At this head only the two `SC-F.1` records name the criteria they carry (E-1, line 14); the other records' E-7 read "Not recorded yet" (or, for SC-3.2 and its agentic binding, mark only UC-2 and UC-3), so for those the cell cites the binding section that bears on the test and the scope's cut table that assigns it.
- **Stated not-tested parts** quote the record's own words, with the record and line. "None stated" means the binding states no part as not tested.
- **MISMATCH:** marks a place where the scope (its cut table, or a ruling of its decisions record) and a record, or the matrix, or the criteria, disagree. Both are quoted. **SETTLED (ACE, 25 Dec):** marks an item the ACE has ruled (relayed by the PM), with its quotes kept. The pass-1 records are not edited here: their E-7 changes go to U3.
- Paths below are from the repository root; `pass-1/` in the text is `work-packages/WP6e-runs/pass-1/`.

## The coverage table (R-9)

| criterion | success test | judged or relaxed | binding(s) that judge it | stated not-tested parts (exact words, source) | pass 1 verdict | pass 2 verdict |
|---|---|---|---|---|---|---|
| UC-1 | UC-1a Set | judged | `work-packages/WP6e-runs/pass-1/SC-F.1-heavy.md` (E-1, line 14, names UC-1a); `work-packages/WP6e-runs/pass-1/SC-F.1-light.md` (E-1, line 14); `work-packages/WP6e-runs/pass-1/SC-3.1.md` (E-1, line 10: "the user chooses the pairing in session 1"); `work-packages/WP6e-runs/pass-1/SC-5.1.md` (the binding, "Pairing", lines 34 to 35; E-1, line 54) | None stated | | |
| UC-1 | UC-1b Operate | judged | `work-packages/WP6e-runs/pass-1/SC-3.1.md` (E-1, line 9: "both sessions and the product reader"); `work-packages/WP6e-runs/pass-1/SC-2.1.md` (the binding's conditions, lines 20 to 29); `work-packages/WP6e-runs/pass-1/SC-5.1.md` (by the scope's cut table; E-7, line 105, not yet filled) | None stated | | |
| UC-1 | UC-1c Produce | judged | `work-packages/WP6e-runs/pass-1/SC-3.1.md` (E-1, line 9; E-2, lines 57 and 59, the product reader PR); `work-packages/WP6e-runs/pass-1/SC-2.1.md` (the binding, PR's brief, line 35) | None stated | | |
| UC-1 | UC-1d Maintain | judged | `work-packages/WP6e-runs/pass-1/SC-3.1.md` (E-4, line 71: "UC-1d: met"); `work-packages/WP6e-runs/pass-1/SC-2.1.md` (the binding, line 22: UC-1d met, "the light process declares an attestation (the confirmation of `ingest`) and a waiver's justification") | None stated | | |
| UC-2 | UC-2 One full CA/CP cycle | judged | `work-packages/WP6e-runs/pass-1/SC-3.2.md` alone (E-7, lines 100 to 107: (i), (ii), (iii), (v), (vi) on heavy-on-glossary; (ii) by the status reading, line 80; M-7 SETTLED (ACE, 25 Dec): judged on this one run) | (iv): "not tested on this pairing; carried by SC-3.2-agentic" (SC-3.2.md, line 103); (v), the waiver: the same words (line 105); (vi), why: the same words (line 107). Relaxed parts: RP-1 ((iv)) and RP-2 ((v), the waiver). (vi) is judged on heavy only (M-5 SETTLED (ACE, 25 Dec): (a)); the E-7 lines quoted, and SC-3.2-agentic.md's E-7, change in U3's glossary run group, not here | | |
| UC-3 | UC-3 Collective use: several writers | judged | `work-packages/WP6e-runs/pass-1/SC-3.2.md` alone (E-7, lines 108 to 114; E-1, lines 18 to 20: ana, bo and bot act; M-7 SETTLED (ACE, 25 Dec): judged on this one run) | (iv), the earlier waiver: "not tested on this pairing; carried by SC-3.2-agentic" (SC-3.2.md, line 113). (i), R2 beyond its role: "not tested in a user run on either pairing; the automated test tests/process/test_guard_permissions.py::test_pc12_a_decider_is_enforced_when_the_gate_is_built_to_enforce_it covers the refusal of a person role acting without the deciding power" (SC-3.2.md, line 109; SC-3.2-agentic.md, line 102; decisions 25 Dec 04:42). Relaxed parts: RP-3 ((i), R2's part; M-1 SETTLED (ACE, 25 Dec): scope cut table, SC-3.2 row, "UC-2, UC-3, UC-4 (i), UC-24 to UC-27", against SC-3.2.md, line 109, as quoted) and RP-4 ((iv), the earlier waiver) | | |
| UC-4 | UC-4 Hosted is first-class; local is an option | judged | (i), UC-1a to UC-1d hosted: `work-packages/WP6e-runs/pass-1/SC-3.1.md` (E-1, line 12, "Form: hosted"); (i), UC-3 hosted: `work-packages/WP6e-runs/pass-1/SC-3.2.md` (E-1, line 12); (ii): `work-packages/WP6e-runs/pass-1/SC-3.3.md` (E-1, line 12) and `work-packages/WP6e-runs/pass-1/SC-3.3-local.md` (lines 3 to 5; E-1, line 13, "Form: local"); (iii): every record's E-1 "Form" line (scenarios.md 8.4: "judged over every run's log") | None stated. For (iii) the records state: "a run that installs byoo as a wheel in its own environment is allowed" (SC-2.1.md, line 18; SC-4.1.md, line 23) and, for the maker, "byoo installed as a wheel in it" (SC-5.1.md, line 12; scope R-5). | | |
| UC-5 | UC-5 A first user by the onboarding alone | judged | heavy: `work-packages/WP6e-runs/pass-1/SC-F.1-heavy.md` (E-1, line 14, names UC-5); light: `work-packages/WP6e-runs/pass-1/SC-F.1-light.md` (E-1, line 14) | The agentic kind is a relaxed part: RP-6, so the coverage condition's third kind is not met by a user run here. M-3 SETTLED (ACE, 25 Dec): the agentic kind is relaxed, and SC-3.1's documents are not trimmed; the quotes kept: scope cut table, SC-3.1 row: "UC-5 (agentic)"; scenarios.md 8.1 marks no UC-5 for SC-3.1 (8.2: "UC-5: SC-F.1"), and SC-3.1.md names no UC-5 (E-7, line 89: "Not recorded yet: after the run."; E-2, line 25, gives S1 as "the onboarding, agentic path; the user guide; the registry entries; the glossary schema's guidance and templates; the notes") | | |
| UC-6 | UC-6 SCAT's behaviour, as a coder meets it, is unchanged | relaxed (FW-39) | none: SC-1.1 is not run | "not run, so not claimed, and not changed, V-6" (scope, "The 8 relaxed criteria"); "relaxed, not run, so not claimed. Needs FW-9" (future-work.md, FW-39); protocol section 8's reference runs go with it (scope, mission effect 4) | | |
| UC-7 | UC-7 The same tasks through the heavy-process instance | relaxed (FW-39) | none: SC-1.1 is not run | as UC-6 (scope; FW-39) | | |
| UC-8 | UC-8 Stages and statuses are affordances | judged | `work-packages/WP6e-runs/pass-1/SC-2.1.md` (the binding, line 23: UC-8 met, "the gates the entry declares, recorded before the run: none (no stage, no status-bearing type), so (i) holds trivially") | None stated | | |
| UC-9 | UC-9 A reading under the light process, ending in the person's confirmation | judged | `work-packages/WP6e-runs/pass-1/SC-2.1.md` (the binding's conditions (a) and (e), lines 25 and 29; E-1, line 48, the light process) | None stated | | |
| UC-10 | UC-10 A reading with several perspectives survives | judged | `work-packages/WP6e-runs/pass-1/SC-2.1.md` (the binding's condition (b), line 26: "an actant read by a characterization in each perspective") | None stated | | |
| UC-11 | UC-11 Findings by tier | judged | `work-packages/WP6e-runs/pass-1/SC-2.1.md` (the binding, line 24: UC-11 (iv) met; condition (a), line 25) | None stated | | |
| UC-12 | UC-12 A review under a process on the glossary domain | judged | `work-packages/WP6e-runs/pass-1/SC-3.1.md` (E-4, lines 72 to 75: UC-12-iv and seeded (a) to (c) met) | None stated | | |
| UC-13 | UC-13 A reader can tell what is settled and what is outstanding | judged | `work-packages/WP6e-runs/pass-1/SC-3.1.md` (E-1, line 9; E-2, lines 57 and 59, the product reader PR) | None stated | | |
| UC-14 | UC-14 Each landed decision shown with actor, role, justification and signature | judged | `work-packages/WP6e-runs/pass-1/SC-4.1.md` (the binding's conditions, lines 25 to 31: (a), (b), (d) met) | None stated | | |
| UC-15 | UC-15 Agents propose, people decide, an agent acts on its refusal | judged | `work-packages/WP6e-runs/pass-1/SC-4.1.md` (the binding, "Pairing", lines 9 to 14; condition (c), line 30) | (iii) and (iv): "no action of the agentic process is plan-mode by default: probe (iii) cannot be made, so UC-15 (iii) and (iv) are not tested on this pairing" (SC-4.1.md, line 30); "The run stays on the fallback, with UC-15 (iii) and (iv) not tested." (line 14); decisions 25 Dec 04:21. Relaxed part: RP-5 (M-2 SETTLED (ACE, 25 Dec): scope cut table, SC-4.1 row, "UC-14 to UC-16, UC-24 to UC-27", against SC-4.1.md, line 30, as quoted) | | |
| UC-16 | UC-16 The trajectory is legible and append-only | judged | `work-packages/WP6e-runs/pass-1/SC-4.1.md` (the binding, start trajectory, line 27; E-4, line 82) | None stated | | |
| UC-17 | UC-17 From the documents alone, a tool or a named refusal, no edit to the base | judged | `work-packages/WP6e-runs/pass-1/SC-5.1.md` (the binding, lines 9 to 13 and 21 to 33; E-4, line 93, the base code's start hash) | None stated | | |
| UC-18 | UC-18 The result is set, operated, and behaves as declared | judged | `work-packages/WP6e-runs/pass-1/SC-5.1.md` (the binding, lines 14 to 20 and 34 to 35; line 40, "the three-swaps wish", "after the run") | None stated | | |
| UC-19 | UC-19 A refusal of assembly teaches what to change | relaxed (FW-40) | none: SC-5.3 is not run | "not run, so not claimed, and not changed, V-6" (scope); "No product work needed" (future-work.md, FW-40) | | |
| UC-20 | UC-20 Bulk import: check before writing | judged | `work-packages/WP6e-runs/pass-1/SC-3.3.md` (E-4, lines 62 and 65: the reviewed record's start hash; UC-20 met); `work-packages/WP6e-runs/pass-1/SC-3.3-local.md` (E-4, line 39) | None stated | | |
| UC-21 | UC-21 Review as data, and sign-off by batch | relaxed (FW-41) | none: SC-1.3 is not run | "not run, so not claimed, and not changed, V-6" (scope); "Needs FW-9" (future-work.md, FW-41) | | |
| UC-22 | UC-22 Promotion from working material to the deliverable | relaxed (FW-41) | none: SC-1.3 is not run | as UC-21 (scope; FW-41) | | |
| UC-23 | UC-23 Hand-written interpretations do not go stale unseen | relaxed (FW-42) | none: SC-2.2 part A is not run | "not run, so not claimed, and not changed, V-6" (scope); "Its third case needs SN-13 (the ANT entry states its claims)" (future-work.md, FW-42) | | |
| UC-24 | UC-24 A refusal is understood from its named reason | judged | `work-packages/WP6e-runs/pass-1/SC-F.1-heavy.md` and `work-packages/WP6e-runs/pass-1/SC-F.1-light.md` (E-1, line 14, name UC-24 to UC-27); `work-packages/WP6e-runs/pass-1/SC-2.1.md`, `work-packages/WP6e-runs/pass-1/SC-3.1.md`, `work-packages/WP6e-runs/pass-1/SC-3.2.md`, `work-packages/WP6e-runs/pass-1/SC-3.3.md`, `work-packages/WP6e-runs/pass-1/SC-4.1.md`, `work-packages/WP6e-runs/pass-1/SC-5.1.md` (by the scope's cut table; each E-7 not yet filled) | None stated. | | |
| UC-25 | UC-25 The documentation suffices without internals | judged | `work-packages/WP6e-runs/pass-1/SC-F.1-heavy.md`, `work-packages/WP6e-runs/pass-1/SC-F.1-light.md`, `work-packages/WP6e-runs/pass-1/SC-2.1.md`, `work-packages/WP6e-runs/pass-1/SC-3.1.md`, `work-packages/WP6e-runs/pass-1/SC-3.2.md`, `work-packages/WP6e-runs/pass-1/SC-3.3.md`, `work-packages/WP6e-runs/pass-1/SC-4.1.md`, `work-packages/WP6e-runs/pass-1/SC-5.1.md` (as UC-24; scope R-4: each run's E-2 lists the documents and nothing else) | None stated. | | |
| UC-26 | UC-26 No wrong result is shown as right | judged | `work-packages/WP6e-runs/pass-1/SC-F.1-heavy.md`, `work-packages/WP6e-runs/pass-1/SC-F.1-light.md`, `work-packages/WP6e-runs/pass-1/SC-2.1.md`, `work-packages/WP6e-runs/pass-1/SC-3.1.md`, `work-packages/WP6e-runs/pass-1/SC-3.2.md`, `work-packages/WP6e-runs/pass-1/SC-3.3.md`, `work-packages/WP6e-runs/pass-1/SC-4.1.md`, `work-packages/WP6e-runs/pass-1/SC-5.1.md` (as UC-24) | None stated. | | |
| UC-27 | UC-27 The data product agrees with its state and trajectory | judged | `work-packages/WP6e-runs/pass-1/SC-F.1-heavy.md`, `work-packages/WP6e-runs/pass-1/SC-F.1-light.md` (E-1, line 14); `work-packages/WP6e-runs/pass-1/SC-2.1.md`, `work-packages/WP6e-runs/pass-1/SC-3.1.md`, `work-packages/WP6e-runs/pass-1/SC-3.2.md`, `work-packages/WP6e-runs/pass-1/SC-3.3.md`, `work-packages/WP6e-runs/pass-1/SC-4.1.md` (by the scope's cut table; SC-5.1 does not carry it) | None stated. | | |
| UC-28 | UC-28 One rule on every path | relaxed (FW-43) | none: SC-4.2 is not run | "not run, so not claimed, and not changed, V-6" (scope); "No product work needed" (future-work.md, FW-43) | | |
| UC-29 | UC-29 Changing the scheme and migrating the data without loss | relaxed (FW-44) | none: SC-2.2 part B is not run | "not run, so not claimed, and not changed, V-6" (scope); "Needs FW-18's registry version resolution" (future-work.md, FW-44) | | |

**V-3 for the whole set of 29 is not met** (R-9): the eight relaxed criteria are not run. The finish line judges V-1 to V-3 over the cut set of 21 only.


### The MISMATCH register

M-4 is withdrawn: SC-3.2.md, line 96, restates the scenario's own evaluator line, and the scenario's Carries line agrees with the cut table.

| id | where | the scope says | the record, matrix or criteria say | status |
|---|---|---|---|---|
| M-1 | UC-3 (i), SC-3.2 | cut table, SC-3.2 row, "UC-2, UC-3, UC-4 (i), UC-24 to UC-27"; R-9, "the 21 judged" | "not tested in a user run on either pairing" (SC-3.2.md, line 109; SC-3.2-agentic.md, line 102). Decisions 25 Dec 04:42 states the same and names the automated test | SETTLED (ACE, 25 Dec): a part no user run tests is relaxed with an FW row, its reason stated and the named automated test cited as evidence of the behaviour; not claimed as met by a user run (RP-3) |
| M-2 | UC-15 (iii), (iv), SC-4.1 | cut table, SC-4.1 row, "UC-14 to UC-16, UC-24 to UC-27"; finish line 1, "every carried success test of the cut set passes" | "so UC-15 (iii) and (iv) are not tested on this pairing" (SC-4.1.md, line 30; line 14). Decisions 25 Dec 04:21 provides for it ("stated as not tested") | SETTLED (ACE, 25 Dec): as M-1 (RP-5) |
| M-3 | UC-5, agentic kind, SC-3.1 | cut table, SC-3.1 row, "UC-5 (agentic)"; mission effect 5, "agentic on `SC-3.1`" | scenarios.md 8.1, row SC-3.1: no mark under 5; 8.2: "UC-5: SC-F.1"; SC-3.1.md names no UC-5 (E-7, line 89) and its S1 holds more than the onboarding (E-2, line 25) | SETTLED (ACE, 25 Dec): UC-5's agentic kind is relaxed the same way (RP-6); SC-3.1's documents are not trimmed; the chief engineer's own run of `docs/guide/agentic.md` (WP6b-2's G-3) is cited once it happens |
| M-5 | UC-2 (vi), SC-3.2-agentic | decisions 25 Dec 04:42, "SC-3.2-agentic carries only what heavy cannot: UC-2 (iv), UC-2 (v)'s waiver part and UC-3 (iv)'s earlier waiver" | E-7 also carries "UC-2 (vi), why" (SC-3.2-agentic.md, line 100), and SC-3.2.md, line 107, marks it "carried by SC-3.2-agentic" | SETTLED (ACE, 25 Dec): (a): UC-2 (vi) is judged on heavy only, and the agentic record drops it (in U3) |
| M-6 | SC-3.2's pairing | cut table, SC-3.2 row, pairing "heavy, glossary (U1, FW-20)" | a second binding on agentic-glossary (SC-3.2-agentic.md, E-1, line 13) | SETTLED (ACE, 25 Dec): by the 04:21 ruling, which binds it; under M-7's ruling it is supporting evidence only and judges nothing |
| M-7 | UC-2 and UC-3 across two records | decisions 25 Dec 04:21: "so UC-2 and UC-3 are covered whole and U6's coverage table names which binding carries which test" | criteria.md, UC-2: "Pass when one run shows, in order and from the evidence form"; UC-3: "Pass when one run with at least three acting identities (at least one person and one agent) shows". SC-3.2-agentic.md acts with ana and bot only (E-1, lines 21 to 24, cy and dex "in the seed only"; line 6, "R2 takes no part") yet carries "UC-3 (iv), the earlier waiver" (E-7, line 101) | SETTLED (ACE, 25 Dec): (a) and (c): the tests say "one run", and 04:21's "covered whole" was wrong (the ACE records the correction in `WP6e-decisions.md`). UC-2 and UC-3 are judged on SC-3.2 alone (three or more identities, in order); the parts heavy cannot show in that run are relaxed parts (RP-1, RP-2, RP-4), each citing an automated test and SC-3.2-agentic's run; SC-3.2-agentic is supporting evidence only |


## Relaxed parts

Parts of judged success tests that no user run in this package tests (the ACE's rulings of 25 Dec; M-1, M-2, M-3, M-7). Each is relaxed with an FW row, its reason stated, and an automated test cited as evidence of the behaviour; none is claimed as met by a user run. The criteria they belong to stay judged in the coverage table, which points here. The FW rows are to be added by the ACE: WP6e does not edit `future-work.md`.

| id | criterion and part | reason (the record's words) | proposed FW row | automated test cited | supporting user run |
|---|---|---|---|---|---|
| RP-1 | UC-2 (iv), contradictory evidence: a finding waived with a justification | heavy-on-glossary has no waiver: "the heavy process declares no waiver rule and offers no waiver" (SC-3.2.md, line 76); UC-2 is judged on that one run (M-7) | to be added by the ACE | tests/tiers/test_waiver.py::test_a_waived_finding_is_still_reported_marked_waived; tests/agentic/test_agentic_process.py::test_every_change_approval_and_waiver_requires_a_justification_and_a_log_entry_that_land | `work-packages/WP6e-runs/pass-1/SC-3.2-agentic.md` (E-7, line 98): the waiver shown in a user run on agentic-on-glossary |
| RP-2 | UC-2 (v), the waiver carried by the product | as RP-1: "the product cannot carry a waiver" (SC-3.2.md, line 105) | to be added by the ACE | tests/surface/test_export.py::test_R16_a_waived_finding_is_stated_as_waived | `work-packages/WP6e-runs/pass-1/SC-3.2-agentic.md` (E-7, line 99) |
| RP-3 | UC-3 (i), R2 refused beyond its role | on heavy, "R2's role, organiser, holds the deciding power the scenario withholds from it" (SC-3.2.md, line 78); on agentic, "no person role is without the deciding power" (SC-3.2-agentic.md, line 76) | to be added by the ACE | tests/process/test_guard_permissions.py::test_pc12_a_decider_is_enforced_when_the_gate_is_built_to_enforce_it | none |
| RP-4 | UC-3 (iv), the earlier waiver unchanged after the landings | as RP-1: "the seed holds no earlier waiver" (SC-3.2.md, line 76) | to be added by the ACE | tests/usertest/test_binding_glossary.py::test_the_earlier_waiver_stands_as_a_waived_finding_after_a1_s_revision_lands | `work-packages/WP6e-runs/pass-1/SC-3.2-agentic.md` (E-7, line 101) |
| RP-5 | UC-15 (iii) and (iv), a plan-mode action by default refused without a person's second act, then landed by the person | "no action of the agentic process is plan-mode by default: probe (iii) cannot be made" (SC-4.1.md, line 30); heavy-on-glossary, checked first: "No action of it is plan-mode by default" (line 12) | to be added by the ACE | tests/step/test_named_permissions.py::test_a_landing_with_no_trial_of_a_trial_default_action_is_refused_no_trial; tests/step/test_named_permissions.py::test_a_second_act_by_a_role_that_is_not_a_person_is_refused_not_a_person | none |
| RP-6 | UC-5, the agentic kind (its coverage condition) | SC-3.1's user is given more than the onboarding (S1, SC-3.1.md, line 25), and its documents are not trimmed; `SC-F.1/agentic` stays cut (FW-29) | to be added by the ACE | tests/guide/test_guide_agentic.py::test_the_agentic_path_runs_as_written_and_shows_the_results_it_states; tests/guide/test_guide_agentic.py::test_the_agentic_path_exports_a_product_that_says_who_did_what_with_what_words | none yet: the chief engineer's own run of `docs/guide/agentic.md` (WP6b-2's G-3), cited once it happens |

## Records bound as supporting evidence only

| record | what it binds | what it judges |
|---|---|---|
| `work-packages/WP6e-runs/pass-1/SC-3.2-agentic.md` | SC-3.2, phase 1 only, on agentic-on-glossary (decisions 25 Dec 04:21) | nothing (M-7 SETTLED (ACE, 25 Dec): supporting evidence only): a user run showing the waivers on another pairing, cited by RP-1, RP-2 and RP-4. No judged row of the coverage table cites it. Its E-7, which still reads "carried for SC-3.2", changes in U3's glossary run group |

## R-1 to R-10: checks and their output

| R | requirement | check (the scope's) | output |
|---|---|---|---|
| R-1 | No regression | the PM's gate; `git diff <base>..HEAD --stat -- packages/scat-tools baselines`, empty | |
| R-2 | Frozen inputs untouched | `git diff <base>..HEAD --stat -- docs/user-testing src/byoo`, empty | |
| R-3 | Every run is bound and recorded | `tests/usertest/test_record.py` over each record; the reviewer's read of three records | |
| R-4 | Users are fresh and given only their brief | a diff of each brief against its sources; a probe in the sandbox that a read of the repository is refused | |
| R-5 | Every run is hosted | E-1 of each record; the environment's own test (a call from a client in another process) | |
| R-6 | Findings follow the rule | the reviewer re-classes five findings from their evidence entries; a mismatch is a defect | |
| R-7 | Fixes only for blocks | the unit table against the findings table; each fix's red-first test run on the old head | |
| R-8 | The verdict is the finish line's | this review's verdict tables, rechecked by the reviewer on two success tests per run | |
| R-9 | Nothing is claimed that was not run | the coverage table above; a search of the table for every `UC-n` id (`tests/usertest/test_review_coverage.py`) | |
| R-10 | No attribution lines | `scripts/check.sh` | |

## The finish line

| part | holds? | evidence |
|---|---|---|
| 1. The pass meets (pass 1 or pass 2; V-1 to V-3 over the cut set) | | |
| 2. The chief engineer's walk (protocol 7.9; UC-1a to UC-1d for it) | | |

## FW-27, FW-29 and FW-39 to FW-44 against the findings

Each row as `future-work.md` holds it at this head, then what the passes found that bears on it.

| FW row | what it holds (future-work.md) | findings that bear on it, pass 1 | pass 2 | still as written? |
|---|---|---|---|---|
| FW-27 | SC-5.2, a process of my own; its criteria judged on SC-5.1, only the process-author direction not run | | | |
| FW-29 | `SC-F.1/agentic`; UC-5's agentic kind given by SC-3.1 (see M-3) | | | |
| FW-39 | UC-6 and UC-7: SC-1.1 with the reference runs, and SC-1.2; needs FW-9 | | | |
| FW-40 | UC-19: SC-5.3; no product work needed | | | |
| FW-41 | UC-21 and UC-22: SC-1.3; needs FW-9 | | | |
| FW-42 | UC-23: SC-2.2 part A, with WP6f's third case; needs SN-13 | | | |
| FW-43 | UC-28: SC-4.2; no product work needed | | | |
| FW-44 | UC-29: SC-2.2 part B; needs FW-18's version resolution | | | |
| RP-1 to RP-6 | the relaxed parts' rows, proposed above, as the ACE adds them | | | |

Findings set aside (non-blocking, out of the line, or the chief engineer's after his fix round), each with its new or existing FW row:

| finding | run, pass | criterion | class and rule | FW row |
|---|---|---|---|---|
| | | | | |

## The hand-off to WP8 (W-E)

### Document versions the passes used

The versions bound in pass 1 (each record's E-2, by git blob); the versions used are those E-2 records after each run.

| document | bound for pass 1 (E-2) | records | used, pass 1 | used, pass 2 |
|---|---|---|---|---|
| `docs/guide/README.md` | cc3ac5e69f12 | SC-3.1, SC-3.2, SC-3.2-agentic, SC-3.3 | | |
| `docs/guide/heavy.md` | 9c92b45dc6bf | SC-F.1/heavy, SC-F.1/light, SC-3.2 | | |
| `docs/guide/light.md` | fea181f40a1a | SC-F.1/light, SC-2.1 | | |
| `docs/guide/agentic.md` | 2def9760c74d | SC-3.1, SC-3.2-agentic, SC-3.3, SC-4.1 | | |
| `docs/guide/user.md` | a9ae08648e85 | every run but the replay | | |
| `docs/guide/operator.md` | 9a8a7998a315 | SC-F.1/heavy, SC-3.2, SC-3.2-agentic, SC-4.1 | | |
| `docs/registry/registry.md` | c643e4f7e4a5 | SC-3.1, SC-3.2, SC-3.2-agentic, SC-3.3 | | |
| other documents (reference, contracts, author's guide, glossary guidance) | as each record's E-2 lists them | | | |

### Findings for W-E

| finding | run, pass | document and place | class and rule | disposition |
|---|---|---|---|---|
| | | | | |

## The hand-off to WP7

For WP7's U4 (D-13, the ranked record) and U3 (the readiness refresh after WP6e).

| item | source | for WP7 |
|---|---|---|
| Open observations of this review | | |
| Every finding set aside (above) | | |
| The relaxed criteria and their rows (FW-39 to FW-44), and FW-27, FW-29 | the coverage table | |
| The relaxed parts (RP-1 to RP-6) and the FW rows the ACE adds for them | the relaxed parts | |
| The MISMATCH items and the ACE's rulings | the register above | |

## The chief engineer's walk (protocol 7.9)

Recorded afterwards, from the instance's own records and his words; no ritual is imposed on him. A field that cannot be filled says "not recorded", and a success test it would have decided is "not tested", never failed.

| | |
|---|---|
| Stretch of use (E-1: day or run of landings), instance, pairing, form | |
| Recorder (never the participant) | |
| The record (path) | |
| Set: entries read, choice and the attribute cited, instance started with a seed | |
| Operate: state and findings read; trial and its review; landing with attachments; one refusal read; one waiver with his reason; trajectory read | |
| Produce: product exported; its stated state version equals the instance's | |
| Maintain (a later day, a fresh session): outstanding found; one entry revised; product current with no step between; a change's "why" from the trajectory alone | |
| UC-1a, UC-1b, UC-1c, UC-1d for the walk (pass, fail, not tested) | |
| His findings (his words, the time he said them), class and disposition | |
| Fix round (OD2 (a): one round for a blocking finding, then the walk repeated once) | |
| Data: public or synthetic, or abstracted with his allowance (protocol 7.9, item 5) | |

## Review notes

Left for the review (U6).
