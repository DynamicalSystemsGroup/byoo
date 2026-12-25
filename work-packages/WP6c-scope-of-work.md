# WP6c — Scope of work: the acceptance criteria (user testing, mission amendment 2)

| | |
|---|---|
| **Status** | **APPROVED** by the ACE under the mandate, Mon 21 Dec 2026, 19:23, with OD1 to OD3 all (a), the defaults, and the three additions (a CA/CP cycle on a collectively maintained data product, collective use, hosted first-class and local optional) (`WP6c-decisions.md`) |
| **Supervisor (accountable)** | mzargham |
| **Repository** | `DynamicalSystemsGroup/byoo`; this document at `work-packages/WP6c-scope-of-work.md`, drafted on the branch `WP6c-scope` from `dev` at `6abba2cd` |
| **Approval record** | Verbal, quoted verbatim with the time in `work-packages/WP6c-decisions.md` (to be opened by the ACE). Under the chief engineer's mandate (`driver-log.md`, `ORG.md`) the ACE holds this gate, as for WP6. A change to `MISSION.md` or to an amendment is not the ACE's to make: it goes to the chief engineer under mission R-10. |
| **Acceptance record** | Verbal, quoted verbatim with the time in `work-packages/WP6c-decisions.md`, on the ACE's own verification (a fresh-context review in `work-packages/WP6c-review.md`). The chief engineer accepts by merging the M3 milestone PR. |
| **Precondition** | Mission amendment 2 approved (Mon 21 Dec 2026, 19:15), recut into WP6c, WP6d and WP6e. Mission amendment 3 in force (19:17, "lift it now, add the operating surface"; `dev` at `5e625397`, after this branch's base, read from `dev`): new G8, D-11, R-15 and package WP6f. No candidate solution is needed: WP6c may run alongside WP6, WP6b and WP6f (amendment 2, "Plan"). |

**Numbering.** Goals, deliverables and requirements below (G1, D-1, R-1, ...) are local to WP6c. Items of `MISSION.md` are cited as "mission G7", "mission R-14"; the amendments as "amendment 2", "amendment 3". `PC-n`, `DC-n`, `AX-n`, `RR-n` are elements of `docs/contracts/`; `MX-n`, `ASM-n`, `IF-n` of `docs/architecture/logical.md`. Criteria written by this package are numbered `UC-n` *(default 2)*. The five personas are cited as P1 to P5 in amendment 2's order.

## Purpose

Mission G7 asks that byoo be "tested by its users": acceptance criteria stated before the candidate solution exists, then personas and scenarios that test them, then loops on the candidate solution "until the criteria are met per the tests" (amendment 2). WP6c is the first of the three: it states **what "usable" means for each persona**, the success tests, what counts as a **blocking** finding and what does not, and the **measures**: how a pass is judged and what evidence a scenario run must leave. Amendment 2 puts it first so that "criteria written before the candidate exists are not fitted to it".

The criteria serve two claims of the mission and the chief engineer's end use:

- **The end use, the top criterion.** His words (19:16): "at the end of the day i need to actually use byoo to set processes, then operationalize them to produce and maintain useful data products". Amendment 3 now gives byoo the means: an operating surface (one operations layer over the base, an MCP adapter for agents, a command line for people, and data-product export kept current as actions land; mission G8, D-11, R-15). The top criterion is that a person or an agent **sets** a process, **operates** it, and **produces and maintains** a data product through that surface. Its worked use is the literature review the chief engineer organises on the glossary knowledge complex (19:14: "if we had byoo ready i would have used that to impose a process ontology in addition to the glossary knowledge complex schema"), which is P3.
- **The "bring your own" claim**: "assembling a new tool means writing two ontologies, not code" (mission, definition of good); amendment 2 names it as P5.
- **SCAT's users notice nothing** (mission, definition of good), which is P1's bar.

The criteria are written against **functions the mission and the contracts specify, not against code that is not built**. Two surfaces carry them, and each criterion says which (see "Which surface tests which criterion"):

- **the operating surface** as amendment 3 states its functions (set, operate, produce and maintain; MCP for agents, the command line for people; export with provenance), whatever WP6f designs;
- **the base's public API and documents**: assembly and its refusals (ASM-1, AX-1 to AX-20, the RR reasons), the step (trial and land, PC-30, PC-31; the refusal kinds of PC-25), the readers (PC-11), the registry entries with their when-and-why attributes (mission G6, D-9), and the documentation a user of that kind reads (amendment 2, default 1).

## Which named items are in this package, and which are not

| Item | Here? | Evidence |
|---|---|---|
| The acceptance-criteria part of mission D-10 | in | amendment 2, D-10 row and "Plan" |
| For each of the five personas: success tests, blocking and non-blocking findings, measures | in | amendment 2, "Plan" |
| The top criterion (set, operate, produce, maintain) through the operating surface | in | 19:16 row ("An input to WP6c's criteria"); amendment 3, G8 |
| The "bring your own" claim and the literature-review worked use as criteria | in | amendment 2, P3 and P5; the 19:14 row |
| The verdict rule by which the last pass "meets every criterion" | in | mission R-14; amendment 2 |
| Which criteria are tested through the operating surface and which through the base's public API | in | amendment 3 (WP6f lands before WP6e "so user testing exercises real use through the surface") |
| **WP6f's design**: the operations layer, its tools and commands, their names, the export forms and their layout, the MCP dependency | **not here (WP6f)** | amendment 3, "Plan" and defaults 1 to 3 |
| The personas' full statements, the scenarios, the scenario-to-criterion map, the protocol for real users | **not here (WP6d)** | amendment 2, "Plan" |
| Running the loops, triaging actual findings, the fixes | **not here (WP6e)** | amendment 2, "Plan" |
| Any change to the base, a pairing, the surface or the docs a user reads | not here | this package is documents only |

## Terms (proposed)

None enters the base or the surface: WP6c writes no code, so `scripts/check_vocabulary.py` (which scans `src/byoo/`, and under mission R-15 the surface's code) is not engaged. The words below are used in the criteria and by WP6d and WP6e, and are proposed for an append-only block of `glossary.yaml` *(default 3)*. Each sense is the amendments' where they give one.

| Term | Sense |
|---|---|
| **persona** | A kind of person who would use byoo, stated with their goal, what they know, what they bring and what would make them give up (amendment 2) |
| **scenario** | A task for a persona with a stated start, a goal and a success test, run on one registry pairing (amendment 2) |
| **synthetic user** | An agent briefed only with a persona and a scenario, reading only what a user of that kind would read (amendment 2, defaults 1 and 2) |
| **candidate solution** | The state after WP6b (amendment 2), with the operating surface of WP6f, which lands before WP6e (amendment 3) |
| **data product** | What an instance exports in a stated form, kept current as actions land, with the provenance the trajectory records (amendment 3) |
| **acceptance criterion** | A statement of what "usable" means for a persona, with a success test that a scenario run can pass or fail from its evidence |
| **finding** (user testing) | A place where a user got stuck, misread, or met a failure or surprise, recorded against a criterion. Distinct from a domain *finding* (a failing constraint, `glossary.yaml`); the block says so |
| **blocking finding** | A finding that, while it stands, makes the criterion it is recorded against fail |
| **disposition** | A finding's triage outcome: a fix inside an approved scope, a candidate for a later package, or an amendment (amendment 2) |
| **pass** | One run of every scenario by fresh synthetic users, with its findings and their dispositions |

## Goals

- **G1. The top criterion.** A criterion with four acts, each with its success test: a person or an agent sets a process, operates it, produces a data product, and maintains it, through the operating surface, with the literature review on the glossary knowledge complex as its worked use.
- **G2. Criteria for each persona.** For each of P1 to P5, what "usable" means as one or more criteria, each with a success test judgeable from a run's evidence alone. P5's cover the "bring your own" claim; P1's cover "SCAT's users notice nothing"; P4's cover showing why each decision was made.
- **G3. Cross-cutting criteria.** What every persona needs whatever the pairing: a refusal names its reason and what is required; the documentation suffices without the code's internals; no wrong result is presented as right; the data product agrees with the state it was exported from.
- **G4. Blocking and non-blocking.** A rule that classes any finding as blocking or not, stated so that two triagers reading the same evidence class it the same way.
- **G5. The measures and the evidence.** The verdict rules (a run, a criterion, a pass) and what evidence a run must leave so that a reviewer, or a later real user, can check the verdict.
- **G6. Surfaces and hand-offs.** For each criterion, the surface it is tested through; what WP6c gives WP6d, WP6e and WP6f, and what it leaves to each.

## Non-goals

- **WP6f's design.** No criterion names a tool, command, flag, file layout or export schema of the surface; criteria name the functions amendment 3 lists. What the surface must do is mission G8 and R-15 and WP6f's scope; WP6c only says how a user's success through it is judged.
- **The scenarios, the full persona statements, the scenario-to-criterion map and the real-user protocol** (WP6d).
- **Running anything, triaging real findings, or fixing anything** (WP6e).
- **Criteria fitted to code.** No criterion names a module, function or file of an unbuilt candidate.
- **Performance targets** (mission non-goal, kept by amendment 3). No criterion states a time or speed threshold *(default 5)*. A graphical interface, hosting and published packages are out (amendment 3), so a request for one is a candidate finding, not blocking.
- **Any use of private content.** The private DSG case, any private review content, the literature review's own content, and the private vaults of the chief engineer's 19:18 direction are never read, quoted or used by WP6c. The literature review is followed in its form only (19:14 row); the scenarios' data are public or synthetic (amendment 2, default 3).
- **Edits outside the blast radius**, including `MISSION.md`, the amendments and other packages' records.

## Which surface tests which criterion

The draft's reading, which U1 confirms criterion by criterion in D-4 *(default 11)*:

| Criterion (by area) | Tested through | Why |
|---|---|---|
| UC-1a *set*: choose a process and a domain by the registries' when-and-why attributes (or bring one), assemble, start an instance with its store | operating surface | amendment 3, function 1 |
| UC-1b *operate*: read state and findings, trial, land with attachments, waive, read the trajectory, all governed by the process | operating surface | amendment 3, function 2; mission R-15 (every operation goes through the step) |
| UC-1c *produce* and UC-1d *maintain*: export a data product; return in a fresh session, revise, and see the product kept current with its provenance | operating surface | amendment 3, function 3 |
| P1, SCAT coder: behaviour unchanged | SCAT's own surface, and the operating surface's heavy-process instance, as OD1 decides | mission definition of good; R-4; R-15 (one instance per process kind) |
| P2, ethnographer with ANT; P3, literature review with the glossary complex | operating surface, command line | the persona is a person operating a tool, not a programmer |
| P4, operator under the agentic process, showing why each decision was made | operating surface, MCP for the agents it runs; the trajectory read back through the surface | amendment 3: MCP "so that agents operate it"; PC-23, PC-26 |
| P5, tool maker, writing the two ontologies and assembling them | the base's public API, the contracts and the documentation; then the operating surface to set and run the result | writing an ontology pair is not an operation of an instance; mission R-3, R-5 |
| Cross-cutting: refusal reasons, docs suffice, no wrong result shown as right, product agrees with state | both, on whichever surface the run used | PC-25, RR reasons; amendment 2, default 1 |

## Blast radius

**WP6c owns:**

| Path | What |
|---|---|
| `docs/user-testing/criteria.md` (new) *(default 1)* | the criteria, the finding rule, the measures and evidence form, the surface table, the hand-offs: WP6c's part of D-10 |
| `glossary.yaml` | append-only: one block with the terms above |
| `work-packages/WP6c-*` | the package's records, apart from those the ACE writes |

**Never edited by WP6c:** `src/**`, `packages/**`, `tests/**`, `scripts/**`, `baselines/**`, `docs/` outside `docs/user-testing/criteria.md`, `MISSION.md`, `work-packages/MISSION-*`, other packages' records, `work-packages/{board,INDEX,driver-log,breakdown}.md`; the ant-rdf clone and glossary-complex (read only); private repositories (never opened).

## Disjointness with other work

- **WP6, WP6b, WP6f**: they own entries, the registries, the surface and code. WP6c shares only `glossary.yaml`, as append-only blocks; the later merge rebases its block *(default 6)*. WP6c reads their approved scopes, the contracts and the amendments, never unmerged branches. **WP6c hands WP6f** the criteria marked "operating surface", as the user-side bar its design will be tested against; it asks nothing of WP6f's design.
- **WP6d** follows WP6c and owns `docs/user-testing/` apart from `criteria.md` *(default 1)*. **WP6c hands WP6d:** the criteria with ids, persona tags and surfaces; the coverage duty (each criterion tested by at least one scenario, mission R-14; every process and every domain at least once, amendment 2); the finding rule; the evidence form. **WP6c leaves to WP6d:** which tasks, which pairing each runs on, the data, the persona statements and the protocol.
- **WP6e** follows WP6b, WP6d and WP6f. **WP6c hands WP6e:** the verdict rules, which are the loop's stopping test, and the blocking rule triage starts from. **WP6c leaves to WP6e:** dispositions, fixes and the pass count. A criterion changes only by an amendment to WP6c's accepted record, approved by the ACE, never during a loop *(default 7)*.
- **WP7** reads the findings later (amendment 2); nothing is shared.

## Deliverables

| ID | Deliverable | Serves |
|---|---|---|
| D-1 | **The criteria**: the top criterion, the criteria per persona and the cross-cutting criteria, each with id, persona, statement, success test, and the cited mission or contract item it rests on | G1, G2, G3 |
| D-2 | **The finding rule**: blocking and non-blocking classes, with an example of each, and how a finding is tied to a criterion | G4 |
| D-3 | **The measures and the evidence form**: the verdict rules, the recorded measures as OD3 decides, the fields every run must leave | G5 |
| D-4 | **Surfaces and hand-offs**: for each criterion its surface; what goes to WP6d, WP6e and WP6f and what each decides | G6 |
| D-5 | **Records**: the glossary block; `WP6c-review.md` with the checks run | all |

D-1 to D-4 are sections of one file, `docs/user-testing/criteria.md` *(default 1)*. Traceability: G1 to G3 by D-1; G4 by D-2; G5 by D-3; G6 by D-4.

## Requirements

Functional level. Each criterion is a statement about what a user can do through a named surface.

| ID | Requirement | Checked by |
|---|---|---|
| R-1 | **The top criterion is stated** (G1) as four acts with a success test each: *set*, *operate*, *produce*, *maintain*, as in the surface table. *Maintain* includes returning in a fresh session, revising the product, and recovering from the trajectory why each change was made. The worked use is the literature review on the glossary complex, followed in form only | Inspection of D-1 against the 19:14 and 19:16 rows and amendment 3's three functions |
| R-2 | **Every persona has criteria** (G2). P1's include that SCAT's behaviour, as a coder meets it, is unchanged (mission definition of good, R-4). P2's include that a reading with several perspectives survives (mission R-6). P4's include that each landed decision can be shown with its actor, role, justification and signature (PC-23, PC-26). P5's include: from the documentation and contracts alone, a person writes a process ontology and a domain ontology, assembles them, and either gets a tool they can then set and operate through the surface, or a refusal whose named reason tells them what to change, with no edit to the base (mission R-3, R-5) | Inspection: a table of persona against criterion ids in D-1, with no empty row |
| R-3 | **Cross-cutting criteria exist** (G3): refusals understood from their named reason (PC-25, the RR reasons); documentation sufficient without internals (amendment 2, default 1); no wrong result shown as right; the exported product agrees with the state and trajectory it came from (amendment 3) | Inspection of D-1 |
| R-4 | **Each criterion is testable from evidence.** Each success test is pass or fail, decided from D-3's evidence form alone, without asking the user or reading the candidate's code | The reviewer's testability read: for each criterion, one passing and one failing evidence sketch, with the verdict following from the test in both; recorded in `WP6c-review.md` |
| R-5 | **No criterion is fitted to code or to WP6f's design.** No criterion names a module, function, file, tool, command, flag or export schema | `grep -nE 'src/|\.py|byoo\.[a-z]|--[a-z]' docs/user-testing/criteria.md` returns only contract or mission citations; inspection |
| R-6 | **The blocking rule is decidable** (G4). Blocking at least: the user cannot reach the scenario's goal through the named surface; a wrong or silently incomplete result, or a stale data product, is taken as right; the user needs internals beyond what their persona reads; the "bring your own" path needs a base change; an action loses or alters data outside the step's refusal rules; an operation of the surface bypasses the process's rules (mission R-15). Non-blocking at least: friction recovered from the documentation, a misreading the user corrects unaided, wording, and a request for something amendment 3 leaves out (a graphical interface, hosting) | The reviewer classes at least ten sample findings, written before reading D-2's examples, by the rule; recorded in `WP6c-review.md` with any case left undecided, and the rule revised until none is |
| R-7 | **The verdict rules are stated** (G5). A run passes a criterion when its success test passes and no blocking finding stands against it; a criterion is met in a pass when every run that tests it passes; a pass meets the criteria when every criterion is met and every finding has a disposition (mission R-14). Real-user runs count as OD2 decides | Inspection of D-3 against mission R-14 and amendment 2 |
| R-8 | **The evidence form is complete** (G5). Every run leaves at least: persona and scenario versions, the pairing, the surface used, the pass number and the agent or person, the sequence of operations with their results and refusals, what the user read, the hash of state and trajectory at start and end, the exported product where the scenario produces one, each finding with its criterion and class, and the verdict per success test. One form for synthetic and real users. No private content | Inspection of D-3 |
| R-9 | **The measures are stated as OD3 decides**, with no time or speed threshold | Inspection of D-3 |
| R-10 | **Surfaces are stated** (G6). Every criterion names its surface (operating surface, the base's public API and documents, SCAT's own surface, or both), consistent with the surface table as the ACE approves it | Inspection of D-4 |
| R-11 | **Hand-offs are stated** (G6): what WP6d, WP6e and WP6f receive, and that scenarios, dispositions, fixes and the surface's design are theirs | Inspection of D-4 |
| R-12 | **Confidentiality.** Nothing in WP6c's files is drawn from private repositories, private review content or the private vaults; the literature review appears only by its form | Inspection; the writer's and reviewer's statements in `WP6c-review.md` that no private repository was opened |
| R-13 | **The blast radius holds** and the glossary block is append-only | `git diff --name-only <base>..HEAD`, read against the table; `git diff <base>..HEAD -- glossary.yaml` shows additions only; `./scripts/check.sh` (fast tier) exits 0 |

## Unit split

Documents only, so two units *(default 8)*:

| Unit | Role | Size | Files | Carries | Waits on |
|---|---|---|---|---|---|
| **U1** the criteria | writer (Sonnet) | M | `docs/user-testing/criteria.md`, the `glossary.yaml` block | R-1 to R-12 | approval; OD1 to OD3 decided |
| **U2** review | fresh reviewer (Sonnet), in a context that did not write U1 | S | `work-packages/WP6c-review.md` | R-4, R-6 (the testability read and the sample classification), R-13 | U1 |

The PM's gate for a documents-only package is the fast `./scripts/check.sh`; `--full` is not needed, since no code, test or SCAT file is touched *(default 9)*. The ACE verifies independently before acceptance.

## Risks

1. **Criteria too abstract to judge**, written without a candidate. Mitigation: R-4's testability read.
2. **Criteria fitted later**, to the candidate or to WP6f's design. Mitigation: R-5 and default 7.
3. **WP6f and WP6c drift apart**: WP6f designs a surface whose functions differ from amendment 3's list. Mitigation: criteria cite amendment 3's functions; a mismatch is found by WP6e and dispositioned, not hidden by rewording criteria.
4. **The top criterion cannot be fully shown by synthetic users.** "Useful" is the chief engineer's judgement, and his review's content is private. Mitigation: public or synthetic data, success tests on the four acts, and OD2 on what a real-user run adds.
5. **P5 pulls against a non-goal.** "Bring your own" tests a pair outside the registries, while "generality beyond the registries' entries" is a non-goal. Mitigation: P5 judges the path (docs, assembly, a named refusal), and a pair the contracts cannot express is a candidate finding, not blocking.
6. **Two senses of "finding".** Mitigation: the glossary block distinguishes them.

## Definition of good

- A person who did not write byoo reads the criteria and knows, for each kind of user, what byoo must let them do, through which surface, how a run is judged and what it must leave behind. The chief engineer reads the top criterion and recognises his own end use. Two triagers class the same finding the same way.

## Definition of good enough

- R-1 to R-13 met, each with its check run and its output kept in `WP6c-review.md`.
- Every persona has a criterion; every criterion has a success test and a surface.
- The reviewer's sample classification left no finding undecided.
- `./scripts/check.sh` exits 0 on the merged tree.

## Definition of done

Good enough is met, **no open item remains unresolved**, and the supervisor has accepted the work by the acceptance record above.

## Agent's defaults

The ACE's approval of this list is one item.

1. **Home**: `docs/user-testing/criteria.md`, one file holding D-1 to D-4; `docs/user-testing/` is D-10's home, with WP6d's and WP6e's parts beside it.
2. **Ids**: criteria are `UC-n`; the top criterion is `UC-1`, its four acts `UC-1a` to `UC-1d`.
3. **Terms** go into one append-only `glossary.yaml` block, as above.
4. **P3's worked use** is the literature review on the glossary knowledge complex, followed in form only; its content is never read.
5. **No time or speed thresholds**; times may be recorded as measures (OD3).
6. **Glossary merge order** with WP6, WP6b and WP6f: the later merge rebases its block.
7. **Criteria are frozen at acceptance.** A change needs an amendment to WP6c, approved by the ACE and recorded, never made during a WP6e loop.
8. **Unit split**: one writer, one fresh reviewer.
9. **Gate**: the fast `./scripts/check.sh`.
10. **Base surface list**: assembly, the step, the readers, the registry entries and the documentation, as the contracts and mission G6 specify them, whatever WP6b's physical form.
11. **The surface table** above is the starting reading; U1 may move a criterion between surfaces with a stated reason, except P2, P3 and the top criterion, which stay on the operating surface.

## Open decisions (for the ACE; problem-level only)

Each has plain options. The agent's recommendation is marked so the ACE can see it; the ACE decides.

- **OD1. Where is P1's "SCAT's users notice nothing" judged?** (a) Both: on SCAT's own surface (its existing tools, unchanged), and on the operating surface's heavy-process instance, where a coder must be able to do the same tasks (*recommended*: the mission's bar and amendment 3's R-15 instance are both kept). (b) SCAT's own surface only; the generic surface's SCAT instance is tested only under R-15's tests. (c) The operating surface only, treating it as SCAT's future surface.
- **OD2. Do real users count toward the stopping rule?** (a) Synthetic passes decide whether the criteria are met; a real-user run, the chief engineer's first, uses the same form and is recorded as evidence for his milestone acceptance, but does not gate WP6e (*recommended*: the loop does not wait on his time, and amendment 2 stops it "per the tests"). (b) In addition, the chief engineer runs the top criterion's scenario himself, and it must pass. (c) Every persona needs at least one real-user run.
- **OD3. How are measures used?** (a) Each success test is pass or fail; measures (operations taken, help consulted, refusals met, time) are recorded in every run with no thresholds and read for trend across passes (*recommended*: no performance targets under the non-goal; the verdict stays binary). (b) Thresholds on some measures as part of a criterion. (c) Pass or fail only, no measures recorded.
- **Agent's defaults**, as one item.

## Inconsistencies and gaps seen in the amendments (for the ACE)

1. **Amendment 2's surface is stale.** Its loops' rule names "assembly, the step, and the readers" and default 1 names "the docs, the registry entries and the public API"; neither names amendment 3's operating surface, which amendment 3 says user testing will exercise. WP6c uses all of them, as the surface table states. Amendment 2's text may want a note.
2. **"Candidate solution"** is defined in amendment 2 as the state after WP6b; amendment 3 adds WP6f before WP6e without redefining it. WP6c's glossary sense includes WP6f.
3. **P5 versus the non-goals.** "Bring your own" needs a pair outside the registries, while "generality beyond the registries' entries" is a non-goal, and the coverage rule speaks only of registry pairings. Whose pair P5 brings is WP6d's choice, but the ACE may need to say whether a pair the contracts cannot express is a finding against byoo (Risk 5 proposes: a candidate, not blocking).
4. **The command line for non-programmers.** Amendment 3 gives people a command line and puts a graphical interface out. Whether an ethnographer (P2) or a literature reviewer (P3) can use a command line is exactly what user testing will show; WP6c classes "needs a graphical interface" as non-blocking, which the ACE should confirm is the intent.
5. **"Measures" and "pass"** are undefined in amendment 2; WP6c defines them (OD3, the glossary block).
6. **Real users**: amendment 2 asks for a protocol real people can run but does not say whether their runs bear on the stopping rule (OD2).
7. **The 19:18 practice study** of private SCAT vaults: its abstracted patterns may later inform WP6d's scenarios through the ACE, but WP6c uses none of it, under the confidentiality rule.
