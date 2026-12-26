# WP6e — Scope of work: user testing to plan C plus the first users (mission amendment 2; mission R-16's first-user scenario)

| | |
|---|---|
| **Status** | APPROVED, Amendment 1 (the ACE, Thu 24 Dec 2026, 19:20, under the chief engineer's mandate; `WP6e-decisions.md`). U1 may start once WP6b-2's pairing (B4) is on `dev`; the runs wait for the rest of the precondition. |
| **Amendment 1 (24 Dec)** | Re-cut to the chief engineer's choice from TS-E1, "C + first users (Recommended)" (`WP6e-decisions.md`, Thu 24 Dec 10:30, OD1 settled): eight runs (SC-2.1, SC-3.1, SC-3.2, SC-3.3, SC-4.1, SC-5.1, `SC-F.1/heavy`, `SC-F.1/light`), two passes, 21 of the 29 criteria, FW-20's heavy-on-glossary pairing as the one product unit, mission R-14 amended to name the 21 criteria run and the 8 relaxed. The study is `docs/user-testing/studies/ts-e1/ts-e1-test-plan.md` (reviewed, head 867170ab), plan `Dc5e8p2`. The earlier draft (three runs) is in git history. |
| **Supervisor (accountable)** | mzargham |
| **Repository** | `DynamicalSystemsGroup/byoo`; this document at `work-packages/WP6e-scope-of-work.md`, drafted on the branch `scope-WP6e` from `dev` at `e0aee078` |
| **Approval record** | To be recorded by the ACE (verbal, quoted verbatim with the time in `work-packages/WP6e-decisions.md`). The ACE holds this gate under the chief engineer's mandate. OD1 went to the chief engineer and is settled by his choice of 24 Dec 10:30 (the relaxation and R-14's amendment are his); the ACE approves the amended scope under the mandate. |
| **Acceptance record** | To be recorded by the ACE (verbal, quoted verbatim with the time in `work-packages/WP6e-decisions.md`), on a fresh-context review in `work-packages/WP6e-review.md` and the chief engineer's walk (D-3). |
| **Precondition** | WP6f accepted (M3 PR merged). WP6b-2 as cut has put the glossary domain entry and the agentic entry on `dev` and assembled the one pairing it builds, **agentic-on-glossary**, with the matrix test that records the other pairings' outcomes. The one other pairing WP6e needs, **heavy-on-glossary** for SC-3.2, is built inside WP6e (U1, FW-20). WP6c and WP6d are accepted and frozen. The getting-started paths for the heavy, the light and the agentic process (`docs/guide/heavy.md`, `light.md`, 0.1.0; `agentic.md`, WP6b-2 B5) are on `dev`. |

**Numbering.** G, D, R and U ids are local to WP6e. `UC-n`, `E-n`, `V-n`, `B-n`, `N-n` are WP6c's (`docs/user-testing/criteria.md`); `SC-k.n` and `P1` to `P5` are WP6d's (`scenarios.md`, `personas.md`); "protocol section n" is `protocol.md`. `FW-n` are rows of `work-packages/future-work.md`.

## Purpose

The chief engineer's end use (`MISSION-decisions.md` 19:16): "at the end of the day i need to actually use byoo to set processes, then operationalize them to produce and maintain useful data products". Amendment 2 asks for loops that run every persona's scenarios until every criterion is met. That is fourteen scenarios and twenty-nine criteria. The ACE's sizing rule is that a package is sized to what use needs. WP6e was first cut to the smallest set that proves the chief engineer can set a process and maintain a data product. The chief engineer asked for a trade study before any relaxation (24 Dec 07:44); TS-E1 found that cut dominated, and he chose plan C plus the two first-user runs (24 Dec 10:30). WP6e therefore runs **eight scenarios for two passes, covering 21 of the 29 criteria**, with a fixed pass count and a fixed finish line. The eight relaxed criteria are recorded as future work with issues (FW-39 to FW-44), never silently dropped.

What exists today (read, not run): the surface offers both adapters, hosted and local, export kept current, snapshot, return and migrate, and two getting-started paths. Through byoo, SCAT offers only `stub` and `set_status` (`docs/guide/heavy.md`, FW-9), so coding a narrative cannot be done there. ANT (light) offers ingest, create, edit, remove and waive. The glossary entry, the agentic entry, their pairing and the agentic getting-started path (`docs/guide/agentic.md`) are WP6b-2's, and none is on `dev` yet. Heavy-on-glossary is not built anywhere (FW-20). The gap to the finish line is therefore not known in advance: the passes find it.

## The cut (what the finish line covers)

Plan C plus the first users (TS-E1 `Dc5e8p2`; the 10:30 row). Pairings and forms are the scenarios' own (`scenarios.md`), except SC-3.1, which runs on agentic-on-glossary (the ACE's ruling of 23 Dec 20:58).

| In the finish line | Scenario (frozen, run as written) | Pairing | Criteria it carries (`scenarios.md` 8.1) |
|---|---|---|---|
| Set a process, first data product, heavy | `SC-F.1/heavy` | heavy, SCAT | UC-1a, UC-5 (heavy), UC-24 to UC-27 |
| Set a process, first data product, light | `SC-F.1/light` | light, ANT (hotel-keys) | UC-1a, UC-5 (light), UC-24 to UC-27 |
| Operate, produce, **maintain** a data product, two sessions (the worked use) | `SC-3.1` | agentic, glossary | UC-1a to UC-1d, UC-4 (i), UC-5 (agentic), UC-12, UC-13, UC-24 to UC-27 |
| The ethnographer's reading, confirmed; nothing forced | `SC-2.1` | light, ANT (koi) | UC-1b to UC-1d, UC-8 to UC-11, UC-24 to UC-27 |
| A glossary kept by several hands (one CA/CP cycle, concurrent writers) | `SC-3.2` | heavy, glossary (U1, FW-20) | UC-2, UC-3, UC-4 (i), UC-24 to UC-27 |
| A prepared set brought in; the hosted run and its local twin | `SC-3.3` | agentic, glossary | UC-4 (ii), UC-20, UC-24 to UC-27 |
| The operator: why each decision was made | `SC-4.1` | agentic, SCAT; fallback agentic, glossary | UC-14 to UC-16, UC-24 to UC-27 |
| The tool maker: a domain of one's own | `SC-5.1` | the maker's domain with a registry process | UC-1a, UC-1b, UC-17, UC-18, UC-24 to UC-26 |

**The 21 criteria the finish line judges** (24 of the 32 success tests): UC-1 (a to d), UC-2, UC-3, UC-4 (i, ii and iii), UC-5 (heavy and light on `SC-F.1`, agentic on `SC-3.1`), UC-8 to UC-18, UC-20, UC-24 to UC-27. B-8 (forced progression) is triaged wherever it appears, in any run.

**The 8 relaxed criteria** (not run, so not claimed, and not changed, V-6), each a future-work row with an issue: UC-6 and UC-7 (FW-39), UC-19 (FW-40), UC-21 and UC-22 (FW-41), UC-23 (FW-42), UC-28 (FW-43), UC-29 (FW-44).

## Goals

- **G1.** The chief engineer can set a process (heavy, light or agentic) from the onboarding alone, operate an instance, produce a data product and come back another day to maintain it, with the product current and each change explained, on a hosted instance.
- **G2.** The finish line (below) is met over the eight runs in at most two synthetic passes, or the call goes to the chief engineer.
- **G3.** Every finding of a pass is classed by the finding rule and dispositioned. Blocking findings against the finish line are fixed. Everything else becomes a recorded future-work row.
- **G4.** The eight relaxed criteria and the scenarios not run are listed with what they would test and where they went (FW-39 to FW-44), so nothing is claimed that was not shown.

## Non-goals (each goes to future work as a recorded finding)

- **Scenarios not run:** SC-1.1 (SCAT's behaviour unchanged, UC-6, UC-7, with the reference runs the protocol section 8 asks for before the first pass; SCAT's own suite at its baseline stays the guard), SC-1.2 (it asks the user to code six narratives, which SCAT does not offer through byoo, FW-9; its criteria are carried here by SC-3.1 and SC-2.1), SC-1.3, SC-2.2, SC-4.2, SC-5.2 (not needed beside SC-5.1), SC-5.3, `SC-F.1/agentic`. **The relaxed criteria and their rows** (the 10:30 row's grouping, one row per group, each with a GitHub issue): **FW-39** UC-6, UC-7 (SCAT's coders: SC-1.1, needs FW-9), **FW-40** UC-19 (assembly refusal: SC-5.3), **FW-41** UC-21, UC-22 (batch sign-off and promotion: SC-1.3, needs FW-9), **FW-42** UC-23 (stale interpretations: SC-2.2 with SN-13), **FW-43** UC-28 (every path: SC-4.2), **FW-44** UC-29 (migration: SC-2.2 with FW-18's version resolution). **FW-29** (`SC-F.1/agentic`) stays cut: UC-5's agentic kind is met on SC-3.1. **FW-27** is narrowed to SC-5.2 (the process-author direction; its criteria are judged on SC-5.1). The rows FW-24, FW-25, FW-26 and FW-28 of the earlier three-run cut are removed: FW-24 and FW-26 are now run here, FW-25 is superseded by FW-41, FW-42 and FW-44, and FW-28 by FW-39.
- **A third pass, any pass of all fourteen scenarios, and criteria V-4's "every scenario" pass.** The criteria are not changed (V-6).
- **Product work beyond FW-20's one pairing**: FW-9, FW-18's version resolution, SN-13, and the other seven pairings of FW-20.
- **Changing a criterion, scenario, persona or the protocol** (V-6; protocol section 8). The two low leftovers of WP6c (F-8, F-8b, wording of N-6 and of B-1's example) are read as the review suggests and go to the future-work rows as a note, not into the criteria.
- **Fixing non-blocking findings, observations and new hardening** (no bounded-text, hostile-input or reachability nets). The 23 Dec convergence rules apply.
- **Documents beyond the three getting-started paths and the user guide** (WP8's W-E revises them after WP6e). A blocking document defect is fixed here, in the smallest edit; wording is WP8's.
- A live provider, accounts, spending, publishing: the chief engineer's acts.

## Blast radius

WP6e owns: `work-packages/WP6e-*` (records, run records under `work-packages/WP6e-runs/` *(default 2)*), `tests/usertest/` (new: the binding and the run-record checks), `scripts/usertest/` (new, only if a script is needed); in U1 only, the heavy-on-glossary name map and coupling where WP6b-2 keeps agentic-on-glossary's, and the matrix test's expected outcome for that one pairing; and, in U2 only, the entry listing of the disposable form in `deploy/` (the glossary and agentic entries and the two glossary pairings; nothing else of `deploy/`). **Fix units** may edit the surface, an entry or `docs/guide/` only for a blocking finding, each edit named by the finding and a red-first test. **Never edited:** `docs/user-testing/**`, `src/byoo/**` (a base need goes to the ACE as an outcome (ii) amendment record), `packages/scat-tools/**` tests, `baselines/**`, `future-work.md`, the registries' entries except for U1 and a blocking finding, `work-packages/{board,INDEX,driver-log}.md`, every private repository.

## Deliverables

| ID | Deliverable | Serves |
|---|---|---|
| D-1 | **Binding and kit** (U2): per run of the eight, E-1, E-2, E-4 (entries and versions, the form, document versions, seed instances with start hashes, test identities marked synthetic, the disposable hosted environment, the sandbox that keeps agent users out of the repository), the briefs as the protocol makes them, the run-record template filled per run | G2, G3 |
| D-2 | **Pass records** (U3, U5): `work-packages/WP6e-runs/pass-1/` and `pass-2/`, each run's record (E-1 to E-10), a pass summary, each finding with class, rule, criterion and disposition | G2, G3 |
| D-3 | **The chief engineer's walk**: a one-page sheet, from `SC-F.1` and `SC-3.1`, that he can run himself on a clean checkout (see the finish line), with its record template; its readiness is dry-run by a synthetic user in pass 2 | G1 |
| D-4 | **Fixes** (U4): the blocking findings of pass 1 closed, each with its test | G2 |
| D-5 | **Records** (U6): `WP6e-review.md`, the coverage table (each criterion: judged, or relaxed with its FW row), FW-27, FW-29 and FW-39 to FW-44 checked against the findings, the hand-off to WP8 (document versions the passes used, and the findings it takes into W-E), the hand-off to WP7 | G4 |
| D-6 | **Heavy-on-glossary** (U1, FW-20 for one pairing): its name map and coupling, so that the pairing assembles and SC-3.2 runs on it hosted | G1, G2 |

## Requirements

| ID | Requirement | Checked by |
|---|---|---|
| R-1 | **No regression.** After U1 and each fix unit `scripts/check.sh --full` exits 0, with SCAT at `baselines/scat-tools.md` and no SCAT or ANT test changed | the PM's gate; `git diff <base>..HEAD --stat -- packages/scat-tools baselines`, empty |
| R-2 | **Frozen inputs untouched** | `git diff <base>..HEAD --stat -- docs/user-testing src/byoo`, empty |
| R-3 | **Every run is bound and recorded.** E-1, E-2, E-4 are filled before the run; E-1 to E-10 are filled after; every person-role act is under a test identity marked synthetic; E-9 states the data are public or synthetic | `tests/usertest/test_record.py` over each record; the reviewer's read of three records |
| R-4 | **Users are fresh and given only their brief.** Each brief equals the persona statement, the scenario's Brief and the standing part (protocol 4.2); no agent user can read the repository (UC-25); each run's E-2 lists the documents and nothing else | a diff of each brief against its sources; a probe in the sandbox that a read of the repository is refused |
| R-5 | **Every run is hosted.** Each run uses an instance served over a remote transport to a client that shares no store with it (E-1 states the form), and no passing step needs a local install. SC-3.3's local twin is the evaluator's replay (UC-4 ii), and SC-5.1's maker works in the environment provided with the instance hosted (`scenarios.md` forms) | E-1 of each record; the environment's own test (a call from a client in another process) |
| R-6 | **Findings follow the rule.** Each is recorded against one criterion with its class and the rule that fired, tried in the criteria's order, and carries a disposition. A finding the evidence cannot decide is blocking provisionally and goes to the ACE | the reviewer re-classes five findings from their evidence entries; a mismatch is a defect |
| R-7 | **Fixes only for blocks.** Besides U1 (the plan's one product unit), a fix unit exists only for a blocking finding against the finish line's criteria. Each fix has a test that fails on the head before it and passes after. A non-blocking or out-of-line finding has no unit | the unit table against the findings table; each fix's red-first test run on the old head |
| R-8 | **The verdict is the finish line's**, judged from the record alone (V-1, V-2 over the cut set; criteria drafting rule 6), with a table for each carried success test, pass or fail, with the entries it rests on | `WP6e-review.md`, rechecked by the reviewer on two success tests per run |
| R-9 | **Nothing is claimed that was not run.** The coverage table lists all twenty-nine criteria and each of the thirty-two success tests as judged or not run: the 21 judged, the 8 relaxed each with its FW row (FW-39 to FW-44). V-3 for the whole set is stated as not met | `WP6e-review.md`; a search of the table for every `UC-n` id |
| R-10 | **No attribution lines** anywhere in the records or commits | `scripts/check.sh` |

## Units (six; one concern each; about 600 changed lines or fewer; a fresh reviewer for each)

| Unit | Concern | Test list | Waits on |
|---|---|---|---|
| **U1** Heavy-on-glossary (FW-20, one pairing) | the product unit: the name map and coupling that make heavy-on-glossary assemble, in WP6b-2's form for agentic-on-glossary; nothing for the other seven pairings | red first: the matrix test records heavy-on-glossary as assembled, not refused; an instance of it starts from a seed, trials and lands one action and exports; `--full` at the merge (R-1) | approval; the precondition |
| **U2** Bind and kit | the binding of D-1 for the eight runs and the walk sheet (D-3); **the disposable form (`deploy/`) lists the glossary and agentic entries and the two glossary pairings for the hosted runs** (WP6f's files; the ACE's ruling of 23 Dec 20:58) | the seed builds from each run's start state and its start hash is recorded; the disposable form lists the entries and pairings so that the hosted run reads them by name, and a hosted call from a client in another process answers; a brief equals its sources; the sandbox refuses a repository read; a run record with a missing field fails `test_record.py` | approval; the precondition; U1 for SC-3.2's binding only |
| **U3** Pass 1 and triage | run the eight scenarios (SC-3.1 both sessions and the product reader; SC-3.3 with its local twin) by fresh synthetic users; judge, list, class and disposition every finding; write the fix list | record completeness (R-3); the reviewer re-classes five findings (R-6) | U2 |
| **U4** Fixes of pass 1 | close the blocking findings of U3 only; one finding class each. Empty if there are none | each fix: a red-first test; `--full` at each merge (R-1) | U3 |
| **U5** Pass 2, the deciding pass | the same eight runs by fresh agents on the fixed head, the walk dry-run by a synthetic user; judge the finish line | as U3; the verdict table (R-8) | U4 (or U3 if none) |
| **U6** Records and the walk | `WP6e-review.md`, coverage table, FW-27, FW-29 and FW-39 to FW-44 checked against the findings, WP8 and WP7 hand-offs; the chief engineer's walk, recorded in the protocol's form | R-9; the reviewer reads the table against the matrix of `scenarios.md` section 8.1 | U5 |

**Size.** U2, U3 and U5 each carry about two to three agent-days at TS-E1's rates (binding one unit per three scenarios; judging one unit per 23 success tests, 61 a pass), so the PM splits each into run groups of about 600 changed lines or fewer, each with a fresh reviewer: *(default 8)* the first users (`SC-F.1` heavy and light), the glossary (SC-3.1, SC-3.2, SC-3.3), and the rest (SC-2.1, SC-4.1, SC-5.1). U4 is split by finding class in the same way.

Order: U1 and U2 start together (only SC-3.2's binding waits on U1), then U3, U4, U5, U6. The two passes are the whole loop. If U3 already meets the finish line, U4 is empty and U5 is the confirming pass; the loop stops at the first pass that meets it (V-4's rule, over the cut set). **If pass 2 does not meet the finish line, there is no pass 3 inside this package:** the ACE takes the criteria and findings to the chief engineer, as amendment 2 asks, sooner than its three passes *(default 3)*.

**Effort.** About 11 agent-days (TS-E1 `Dc5e8p2`: 11.2, of which 1 is U1) and about 12 hours to first use, both lower bounds; the record runs 1.2 to 2 times the model's figure (TS-E1 section 3), so about 13 to 22 agent-days and 14 to 23 hours. About 0.6 blocking findings are expected to stand after pass 2 (TS-E1's model, a judgement borrowed from code review).

## The finish line (fixed)

**WP6e is finished when both hold.**

1. **The pass meets.** In one pass (at most pass 2) of the eight runs, every carried success test of the cut set passes in every run that tests it, no blocking finding stands, and every finding of the pass has a disposition (V-1, V-2, V-3 over the cut set's 21 criteria: UC-1a to 1d, UC-2, UC-3, UC-4 i to iii, UC-5 for the heavy, light and agentic kinds, UC-8 to UC-18, UC-20, UC-24 to UC-27).
2. **The chief engineer's walk, which he can run himself** on a clean checkout, from `docs/guide/README.md` and the guide for his chosen kind, on a hosted instance in the disposable environment, under his own identity, with the acts of a person made by him:
   - **Set:** read the entries' attributes, choose a process and a domain citing an attribute, start an instance with a seed.
   - **Operate:** read the state and findings, trial an action and read its review, land it with its attachments, try one act the process refuses and read the refusal, waive one finding with his reason, read the trajectory.
   - **Produce:** export the product; its stated state version equals the instance's.
   - **Maintain (a later day, a fresh session):** find what is outstanding, revise one existing entry, read the product (current, with no step between), and say from the trajectory alone why a change was made.
   
   The walk passes when the recorder, from the instance's own records and his words, finds UC-1a to UC-1d pass for it (protocol 7.9: no ritual is imposed on him; the record is made afterwards). His findings go to the triager; a blocking one gets one fix round (U4 form) and the walk is repeated once; the rest go to future work.

## Risks

1. **SC-3.1 and SC-3.3 need the agentic-on-glossary pairing** (WP6b-2). Mitigation: it is a precondition. If it has not landed, the ACE may rule that SC-3.1 and SC-3.3 run on their own scenarios' fallback pairings (light, glossary), which needs FW-20 for that pairing too, and UC-5's agentic kind is then not claimed *(default 4)*.
2. **Heavy-on-glossary may need more than one unit** (FW-20 is sized at one, TS-E1's judgement). Mitigation: U1 is bounded at about 600 lines; if it does not assemble within that, the ACE rules whether SC-3.2 runs on its fallback (light, glossary, also FW-20) or is not run, with UC-2, UC-3 and UC-4 then stated as not met (R-9).
3. **A blocking finding may need a base change** (an outcome (ii) record) or a large fix, as FW-9 would be. Mitigation: it does not enter this package; the finding stays blocking, and the ACE rules at the pass 1 triage whether the line is narrowed or the work is added by amendment.
4. **Agent users read the repository** and so use internals (B-3). Mitigation: R-4's sandbox.
5. **The record grows and the effort runs over** (eight runs, two passes; the record runs 1.2 to 2 times the model). Mitigation: two passes at most, records by template, run groups of about 600 lines.

## Mission effect and inconsistencies (for the ACE)

1. **Mission R-14, as amended by the chief engineer's choice (24 Dec 10:30):** each persona's chosen scenarios run on the candidate solution, each finding has a disposition, and the last pass meets the **21 criteria** UC-1, UC-2, UC-3, UC-4, UC-5, UC-8, UC-9, UC-10, UC-11, UC-12, UC-13, UC-14, UC-15, UC-16, UC-17, UC-18, UC-20, UC-24, UC-25, UC-26 and UC-27; the **8 criteria** UC-6, UC-7, UC-19, UC-21, UC-22, UC-23, UC-28 and UC-29 are relaxed to future work (FW-39 to FW-44), not run and not claimed. Mission G7 and amendment 2's "every criterion" are read through this amendment. The row of R-14 in `MISSION.md` is not edited by this scope; the ACE records it there or in `MISSION-decisions.md`.
2. **Mission R-16's first-user half** is covered for the three kinds: heavy and light on `SC-F.1`, agentic on `SC-3.1`. R-15's one instance per kind is exercised by user runs on all three.
3. **WP6f's OD3 (a)** sent the agentic instance to WP6e's first pass. It is run there: SC-3.1 and SC-3.3 on agentic-on-glossary, SC-4.1 on agentic. Only `SC-F.1/agentic` is cut (FW-29).
4. **Protocol section 8's duty** to record the SCAT reference runs before the first pass belongs to SC-1.1, which is relaxed; the duty goes with it (FW-39).
5. **UC-5's "three process kinds"** is a coverage condition of a frozen criterion. The cut set covers all three: heavy and light on `SC-F.1`, agentic on `SC-3.1` (the criterion's own scenario for the agentic kind is `SC-F.1/agentic`, cut: FW-29). The criterion is not changed.

## Definition of good

The chief engineer sets a process from the onboarding, produces a data product, and returns the next day to find what is outstanding, revise an entry and trust a product that is current and says who changed what and why, with no help and no internals.

## Definition of good enough

- U1 to U6 are done, each reviewed, and R-1 to R-10 hold, each with its check output in `WP6e-review.md`.
- The finish line holds in a pass no later than pass 2, or the ACE has taken the findings to the chief engineer.
- The coverage table is in `WP6e-review.md`, and FW-27, FW-29 and FW-39 to FW-44 are checked against the findings.
- Heavy-on-glossary assembles and SC-3.2 has run on it (U1), or the ACE's Risk 2 ruling is recorded.
- Every finding has a class, a rule and a disposition, and no blocking finding against the cut set stands.
- The chief engineer's walk sheet is ready to run and has been run by a synthetic user in pass 2.

## Definition of done

Good enough is met, **no open item remains unresolved**, and the supervisor has accepted the work by the acceptance record above.

## Agent's defaults

1. **The cut set** is the eight scenarios above, run as written, with the finish line's criteria list, which the passes judge (no change to a scenario).
2. **Run records** go in `work-packages/WP6e-runs/pass-n/`, so that `docs/user-testing/` stays frozen.
3. **Two passes at most**, and the call to the chief engineer after pass 2, sooner than amendment 2's three.
4. **The agentic-on-glossary pairing's absence** is met by SC-3.1 and SC-3.3 running on their scenarios' fallback (light, glossary), if the ACE so rules (UC-5's agentic kind is then not claimed and is stated as not met, R-9).
5. **Triage** is done by the PM's triager under the criteria's rule, checked by the ACE at the pass summary. A tie goes to the ACE.
6. **The walk** is run by the chief engineer when he chooses, as his acceptance; it is not scheduled by this package.
7. **Names:** `tests/usertest/`, `scripts/usertest/`, `work-packages/WP6e-*`. Sizes are rough guides; the PM rechecks them when each unit starts.
8. **Run groups** for splitting U2, U3 and U5: the first users, the glossary, and the rest (above). The PM may regroup by size.

## Open decisions (for the ACE; problem-level only)

- **OD1. Is the cut a change to the mission?** **Settled** by the chief engineer, 24 Dec 10:30, after TS-E1 (his direction of 07:44): plan C plus the first users, with R-14 amended to name the 21 criteria run and the 8 relaxed (this amendment).
- **OD2. Do the chief engineer's own findings reopen the package?** **Decided (a)** by the ACE, 23 Dec 20:58: one fix round for the chief engineer's own findings, then future work. (b) was: none, his run is evidence for M3 only.
- **Agent's defaults**, as one item.
