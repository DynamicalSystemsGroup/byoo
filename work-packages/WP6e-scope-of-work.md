# WP6e — Scope of work: user testing cut to the shortest path to use (mission amendment 2; mission R-16's first-user scenario)

| | |
|---|---|
| **Status** | DRAFT for the ACE's approval. Approved only by the recorded act below. Nothing in this package is executed before then. |
| **Supervisor (accountable)** | mzargham |
| **Repository** | `DynamicalSystemsGroup/byoo`; this document at `work-packages/WP6e-scope-of-work.md`, drafted on the branch `scope-WP6e` from `dev` at `e0aee078` |
| **Approval record** | To be recorded by the ACE (verbal, quoted verbatim with the time in `work-packages/WP6e-decisions.md`, to be opened by the ACE). The ACE holds this gate under the chief engineer's mandate. Dropping scenarios and criteria from the loop (see "Mission effect") may need the chief engineer under mission R-10; the ACE decides that. Approval waits on OD1, which goes to the chief engineer (ACE ruling, 23 Dec 20:58, `WP6e-decisions.md`). |
| **Acceptance record** | To be recorded by the ACE (verbal, quoted verbatim with the time in `work-packages/WP6e-decisions.md`), on a fresh-context review in `work-packages/WP6e-review.md` and the chief engineer's walk (D-3). |
| **Precondition** | WP6f accepted (M3 PR merged). WP6b-2 as cut has put the glossary domain entry and the agentic entry on `dev` and assembled the one pairing it builds, **agentic-on-glossary** (no other pairing is built for WP6e). WP6c and WP6d are accepted and frozen. The getting-started paths for the heavy, the light and the agentic process (`docs/guide/heavy.md`, `light.md`, 0.1.0; `agentic.md`, WP6b-2 B5) are on `dev`. |

**Numbering.** G, D, R and U ids are local to WP6e. `UC-n`, `E-n`, `V-n`, `B-n`, `N-n` are WP6c's (`docs/user-testing/criteria.md`); `SC-k.n` and `P1` to `P5` are WP6d's (`scenarios.md`, `personas.md`); "protocol section n" is `protocol.md`. `FW-n` are rows of `work-packages/future-work.md`.

## Purpose

The chief engineer's end use (`MISSION-decisions.md` 19:16): "at the end of the day i need to actually use byoo to set processes, then operationalize them to produce and maintain useful data products". Amendment 2 asks for loops that run every persona's scenarios until every criterion is met. That is fourteen scenarios and twenty-nine criteria. The ACE's sizing rule is that a package is sized to what use needs. WP6e is therefore cut to **the smallest set of passes and scenarios that proves the chief engineer can set a process and maintain a data product** with the tool as it stands, with a fixed pass count and a fixed finish line. What is left out is recorded as findings and future work, never silently dropped.

What exists today (read, not run): the surface offers both adapters, hosted and local, export kept current, snapshot, return and migrate, and two getting-started paths. Through byoo, SCAT offers only `stub` and `set_status` (`docs/guide/heavy.md`, FW-9), so coding a narrative cannot be done there. ANT (light) offers ingest, create, edit, remove and waive. The glossary entry, the agentic entry, their pairing and the agentic getting-started path (`docs/guide/agentic.md`) are WP6b-2's, and none is on `dev` yet. The gap to the finish line is therefore not known in advance: the passes find it.

## The cut (what the finish line covers)

| In the finish line | Scenario (frozen, run as written) | Why it is on the shortest path |
|---|---|---|
| Set a process, first data product, heavy | `SC-F.1/heavy` (SCAT, onboarding alone) | UC-5, UC-1a: a first user sets the heavy kind |
| Set a process, first data product, light | `SC-F.1/light` (ANT, hotel-keys) | UC-5, UC-1a: the light kind |
| Operate, produce, **maintain** a data product, two sessions | `SC-3.1` (the worked use: a literature review on the glossary domain, **agentic process**, the pairing WP6b-2 builds) | UC-1a to UC-1d, UC-4 (i) and (iii), UC-5 for the agentic kind, UC-12, UC-13: the chief engineer's own use, and the third process kind |

The criteria the finish line judges are those these three carry: UC-1a, 1b, 1c, 1d, UC-4 (i) and (iii), UC-5 (heavy and light on `SC-F.1`, agentic on `SC-3.1`), UC-12, UC-13, UC-24, UC-25, UC-26, UC-27. B-8 (forced progression) is triaged wherever it appears, in any run. Everything else is in the Non-goals, with its pointer.

## Goals

- **G1.** The chief engineer can set a process (heavy, light or agentic) from the onboarding alone, operate an instance, produce a data product and come back another day to maintain it, with the product current and each change explained, on a hosted instance.
- **G2.** The finish line (below) is met in at most two synthetic passes, or the call goes to the chief engineer.
- **G3.** Every finding of a pass is classed by the finding rule and dispositioned. Blocking findings against the finish line are fixed. Everything else becomes a recorded future-work row.
- **G4.** The criteria and scenarios not run are listed with what they would test and where they went, so nothing is claimed that was not shown.

## Non-goals (each goes to future work as a recorded finding)

- **Scenarios not run:** SC-1.1 (SCAT's behaviour unchanged, UC-6, UC-7, with the reference runs the protocol section 8 asks for before the first pass; SCAT's own suite at its baseline stays the guard), SC-1.2 (not scheduled: it asks the user to code six narratives, which SCAT does not offer through byoo, FW-9; its UC-1 and UC-8 on the heavy kind wait), SC-1.3, SC-2.1, SC-2.2, SC-3.2, SC-3.3, SC-4.1, SC-4.2, SC-5.1 to SC-5.3, `SC-F.1/agentic`. Rows (numbered in the order WP6b-2, WP6e, WP7; the ACE's ruling of 23 Dec 20:58): **FW-24** (collective use and the hosted twin: SC-3.2, SC-3.3; UC-2, UC-3, UC-4 ii, UC-20), **FW-25** (a changing scheme and sets of work: SC-1.3, SC-2.2; UC-21 to UC-23, UC-29, and the UC-23 third case WP6f handed over), **FW-26** (the ethnographer and the light process's judgement: SC-2.1; UC-8, UC-9 to UC-11), **FW-27** (operator and tool maker: SC-4.1, SC-4.2, SC-5.x; UC-14 to UC-19, UC-28), **FW-28** (SCAT unchanged and heavy through the surface: SC-1.1, SC-1.2; UC-6, UC-7, with FW-9), **FW-29** (`SC-F.1/agentic` only: a first user alone on the agentic path from the persona's own brief; the agentic kind itself is met for UC-5 and mission R-15 on `SC-3.1`). They are in `future-work.md` (added with the amendment of 23 Dec).
- **A third pass, any pass of all fourteen scenarios, and criteria V-4's "every scenario" pass.** The criteria are not changed (V-6).
- **Changing a criterion, scenario, persona or the protocol** (V-6; protocol section 8). The two low leftovers of WP6c (F-8, F-8b, wording of N-6 and of B-1's example) are read as the review suggests and go to the future-work rows as a note, not into the criteria.
- **Fixing non-blocking findings, observations and new hardening** (no bounded-text, hostile-input or reachability nets). The 23 Dec convergence rules apply.
- **Documents beyond the three getting-started paths and the user guide** (WP8's W-E revises them after WP6e). A blocking document defect is fixed here, in the smallest edit; wording is WP8's.
- A live provider, accounts, spending, publishing: the chief engineer's acts.

## Blast radius

WP6e owns: `work-packages/WP6e-*` (records, run records under `work-packages/WP6e-runs/` *(default 2)*), `tests/usertest/` (new: the binding and the run-record checks), `scripts/usertest/` (new, only if a script is needed), and, in U1 only, the entry listing of the disposable form in `deploy/` (the glossary and agentic entries; nothing else of `deploy/`). **Fix units** may edit the surface, an entry or `docs/guide/` only for a blocking finding, each edit named by the finding and a red-first test. **Never edited:** `docs/user-testing/**`, `src/byoo/**` (a base need goes to the ACE as an outcome (ii) amendment record), `packages/scat-tools/**` tests, `baselines/**`, `future-work.md`, the registries' entries except for a blocking finding, `work-packages/{board,INDEX,driver-log}.md`, every private repository.

## Deliverables

| ID | Deliverable | Serves |
|---|---|---|
| D-1 | **Binding and kit** (U1): per run, E-1, E-2, E-4 (entries and versions, the form, document versions, seed instances with start hashes, test identities marked synthetic, the disposable hosted environment, the sandbox that keeps agent users out of the repository), the briefs as the protocol makes them, the run-record template filled per run | G2, G3 |
| D-2 | **Pass records** (U2, U4): `work-packages/WP6e-runs/pass-1/` and `pass-2/`, each run's record (E-1 to E-10), a pass summary, each finding with class, rule, criterion and disposition | G2, G3 |
| D-3 | **The chief engineer's walk**: a one-page sheet, from the three scenarios, that he can run himself on a clean checkout (see the finish line), with its record template; its readiness is dry-run by a synthetic user in pass 2 | G1 |
| D-4 | **Fixes** (U3): the blocking findings of pass 1 closed, each with its test | G2 |
| D-5 | **Records** (U5): `WP6e-review.md`, the coverage table (each criterion: judged, or not run with its FW row), the text of FW-24 to FW-29 as entered, the hand-off to WP8 (document versions the passes used, and the findings it takes into W-E), the hand-off to WP7 | G4 |

## Requirements

| ID | Requirement | Checked by |
|---|---|---|
| R-1 | **No regression.** After each fix unit `scripts/check.sh --full` exits 0, with SCAT at `baselines/scat-tools.md` and no SCAT or ANT test changed | the PM's gate; `git diff <base>..HEAD --stat -- packages/scat-tools baselines`, empty |
| R-2 | **Frozen inputs untouched** | `git diff <base>..HEAD --stat -- docs/user-testing src/byoo`, empty |
| R-3 | **Every run is bound and recorded.** E-1, E-2, E-4 are filled before the run; E-1 to E-10 are filled after; every person-role act is under a test identity marked synthetic; E-9 states the data are public or synthetic | `tests/usertest/test_record.py` over each record; the reviewer's read of three records |
| R-4 | **Users are fresh and given only their brief.** Each brief equals the persona statement, the scenario's Brief and the standing part (protocol 4.2); no agent user can read the repository (UC-25); each run's E-2 lists the documents and nothing else | a diff of each brief against its sources; a probe in the sandbox that a read of the repository is refused |
| R-5 | **Every run is hosted.** Each run uses an instance served over a remote transport to a client that shares no store with it (E-1 states the form), and no passing step needs a local install | E-1 of each record; the environment's own test (a call from a client in another process) |
| R-6 | **Findings follow the rule.** Each is recorded against one criterion with its class and the rule that fired, tried in the criteria's order, and carries a disposition. A finding the evidence cannot decide is blocking provisionally and goes to the ACE | the reviewer re-classes five findings from their evidence entries; a mismatch is a defect |
| R-7 | **Fixes only for blocks.** A fix unit exists only for a blocking finding against the finish line's criteria. Each fix has a test that fails on the head before it and passes after. A non-blocking or out-of-line finding has no unit | the unit table against the findings table; each fix's red-first test run on the old head |
| R-8 | **The verdict is the finish line's**, judged from the record alone (V-1, V-2 over the cut set; criteria drafting rule 6), with a table for each carried success test, pass or fail, with the entries it rests on | `WP6e-review.md`, rechecked by the reviewer on two success tests per run |
| R-9 | **Nothing is claimed that was not run.** The coverage table lists all twenty-nine criteria and each of the thirty-two success tests as judged or not run, with its FW row. UC-4 (ii) and V-3 for the whole set are stated as not met | `WP6e-review.md`; a search of the table for every `UC-n` id |
| R-10 | **No attribution lines** anywhere in the records or commits | `scripts/check.sh` |

## Units (about five; one concern each; about 600 changed lines or fewer; a fresh reviewer for each)

| Unit | Concern | Test list | Waits on |
|---|---|---|---|
| **U1** Bind and kit | the binding of D-1 and the walk sheet (D-3); **making the disposable form (`deploy/`) list the glossary and agentic entries for the hosted run** (WP6f's files; the ACE's ruling of 23 Dec 20:58) | the seed builds from each of the three start states and its start hash is recorded; **the disposable form (`deploy/`) lists the glossary and agentic entries (and the pairing) so that the hosted run reads them by name**, and a hosted call from a client in another process answers; a brief equals its sources; the sandbox refuses a repository read; a run record with a missing field fails `test_record.py` | approval; the precondition |
| **U2** Pass 1 and triage | run `SC-F.1/heavy`, `SC-F.1/light` and `SC-3.1` (both sessions and the product reader) by fresh synthetic users; judge, list, class and disposition every finding; write the fix list | record completeness (R-3); the reviewer re-classes five findings (R-6) | U1 |
| **U3** Fixes of pass 1 | close the blocking findings of U2 only. The PM may split it into small units, each about 600 lines or fewer, one finding class each. Empty if there are none | each fix: a red-first test; `--full` at each merge (R-1) | U2 |
| **U4** Pass 2, the deciding pass | the same three runs by fresh agents on the fixed head, the walk dry-run by a synthetic user; judge the finish line | as U2; the verdict table (R-8) | U3 (or U2 if none) |
| **U5** Records and the walk | `WP6e-review.md`, coverage table, check of FW-24 to FW-29 against the findings, WP8 and WP7 hand-offs; the chief engineer's walk, recorded in the protocol's form | R-9; the reviewer reads the table against the matrix of `scenarios.md` section 8.1 | U4 |

Order: U1, U2, U3, U4, U5. The two passes are the whole loop. If U2 already meets the finish line, U3 is empty and U4 is the confirming pass; the loop stops at the first pass that meets it (V-4's rule, over the cut set). **If pass 2 does not meet the finish line, there is no pass 3 inside this package:** the ACE takes the criteria and findings to the chief engineer, as amendment 2 asks, sooner than its three passes *(default 3)*.

## The finish line (fixed)

**WP6e is finished when both hold.**

1. **The lean pass meets.** In one pass (at most pass 2), every carried success test of the cut set passes in every run that tests it, no blocking finding stands, and every finding of the pass has a disposition (V-1, V-2, V-3 over the cut set: UC-1a to 1d, UC-4 i and iii, UC-5 for the heavy, light and agentic kinds, UC-12, UC-13, UC-24 to UC-27).
2. **The chief engineer's walk, which he can run himself** on a clean checkout, from `docs/guide/README.md` and the guide for his chosen kind, on a hosted instance in the disposable environment, under his own identity, with the acts of a person made by him:
   - **Set:** read the entries' attributes, choose a process and a domain citing an attribute, start an instance with a seed.
   - **Operate:** read the state and findings, trial an action and read its review, land it with its attachments, try one act the process refuses and read the refusal, waive one finding with his reason, read the trajectory.
   - **Produce:** export the product; its stated state version equals the instance's.
   - **Maintain (a later day, a fresh session):** find what is outstanding, revise one existing entry, read the product (current, with no step between), and say from the trajectory alone why a change was made.
   
   The walk passes when the recorder, from the instance's own records and his words, finds UC-1a to UC-1d pass for it (protocol 7.9: no ritual is imposed on him; the record is made afterwards). His findings go to the triager; a blocking one gets one fix round (U3 form) and the walk is repeated once; the rest go to future work.

## Risks

1. **The worked use needs the agentic-on-glossary pairing** (WP6b-2). Mitigation: it is a precondition. If it has not landed, the ACE may rule that `SC-2.1` (ANT, light; UC-1b to UC-1d) stands in for `SC-3.1`, which gives maintenance on a real light entry but not UC-12, UC-13 or UC-5's agentic kind *(default 4)*.
2. **A blocking finding may need a base change** (an outcome (ii) record) or a large fix, as FW-9 would be. Mitigation: it does not enter this package; the finding stays blocking, and the ACE rules at the pass 1 triage whether the line is narrowed or the work is added by amendment.
3. **Agent users read the repository** and so use internals (B-3). Mitigation: R-4's sandbox.
4. **The record grows.** Mitigation: two passes, three scenarios, records by template.

## Mission effect and inconsistencies (for the ACE)

1. **Mission G7, R-14 and the first-user half of R-16** ask that every criterion be tested and the last pass meet all of them, and that a first user reach a product on each of three process kinds. This package meets none of that in full and says so (R-9); the first-user half is covered on the cut for the three kinds (heavy and light on `SC-F.1`, agentic on `SC-3.1`). The ACE decides whether this is a change to `MISSION.md` that goes to the chief engineer (R-10), and whether amendment 2's wording needs a line.
2. **WP6f's OD3 (a)** sent the agentic instance to WP6e's first pass. It is run there: `SC-3.1` on agentic-on-glossary. Only `SC-F.1/agentic` is cut (FW-29).
3. **Protocol section 8's duty** to record the SCAT reference runs before the first pass belongs to SC-1.1, which is cut; the duty goes with it (FW-28).
4. **UC-5's "three process kinds"** is a coverage condition of a frozen criterion. The cut set covers all three: heavy and light on `SC-F.1`, agentic on `SC-3.1` (the criterion's own scenario for the agentic kind is `SC-F.1/agentic`, cut: FW-29). The criterion is not changed.

## Definition of good

The chief engineer sets a process from the onboarding, produces a data product, and returns the next day to find what is outstanding, revise an entry and trust a product that is current and says who changed what and why, with no help and no internals.

## Definition of good enough

- U1 to U5 are done, each reviewed, and R-1 to R-10 hold, each with its check output in `WP6e-review.md`.
- The finish line holds in a pass no later than pass 2, or the ACE has taken the findings to the chief engineer.
- The coverage table is in `WP6e-review.md`, and FW-24 to FW-29 are checked against the findings.
- Every finding has a class, a rule and a disposition, and no blocking finding against the cut set stands.
- The chief engineer's walk sheet is ready to run and has been run by a synthetic user in pass 2.

## Definition of done

Good enough is met, **no open item remains unresolved**, and the supervisor has accepted the work by the acceptance record above.

## Agent's defaults

1. **The cut set** is the three scenarios above, run as written, with the finish line's criteria list, which the passes judge (no change to a scenario).
2. **Run records** go in `work-packages/WP6e-runs/pass-n/`, so that `docs/user-testing/` stays frozen.
3. **Two passes at most**, and the call to the chief engineer after pass 2, sooner than amendment 2's three.
4. **The agentic-on-glossary pairing's absence** is met by `SC-2.1` standing in for `SC-3.1`, if the ACE so rules (UC-5's agentic kind, UC-12 and UC-13 are then not claimed and are stated as not met, R-9).
5. **Triage** is done by the PM's triager under the criteria's rule, checked by the ACE at the pass summary. A tie goes to the ACE.
6. **The walk** is run by the chief engineer when he chooses, as his acceptance; it is not scheduled by this package.
7. **Names:** `tests/usertest/`, `scripts/usertest/`, `work-packages/WP6e-*`. Sizes are rough guides; the PM rechecks them when each unit starts.

## Open decisions (for the ACE; problem-level only)

- **OD1. Is the cut a change to the mission? (Open; goes to the chief engineer, asked once with these options, 23 Dec 20:58. Approval waits on his answer.)** (a) The ACE records it as the sizing ruling under the mandate, and the mission's G7, R-14 and R-16 stay as written with this package as their recorded partial answer (*recommended*: no document is edited and nothing is claimed). (b) The ACE takes it to the chief engineer under R-10 and amendment 2 is amended. (c) Keep the full scope.
- **OD2. Do the chief engineer's own findings reopen the package?** **Decided (a)** by the ACE, 23 Dec 20:58: one fix round for the chief engineer's own findings, then future work. (b) was: none, his run is evidence for M3 only.
- **Agent's defaults**, as one item.
