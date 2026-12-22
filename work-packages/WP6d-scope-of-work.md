# WP6d — Scope of work: the tests: personas, scenarios and a protocol for real users (user testing, mission amendment 2)

| | |
|---|---|
| **Status** | **APPROVED** by the ACE under the mandate, Mon 21 Dec 2026, with OD1 (b), OD2 to OD4 (a), the 14 defaults, the eight readings, and three additions (synthetic persons' acts under a marked test identity; the chief engineer's ordinary use recorded as real-user runs; scenarios never name an operation) (`WP6d-decisions.md`) |
| **Supervisor (accountable)** | mzargham |
| **Repository** | `DynamicalSystemsGroup/byoo`; this document at `work-packages/WP6d-scope-of-work.md`, drafted on the branch `WP6d-scope` from `dev` at `f78f3f19` |
| **Approval record** | Verbal, quoted verbatim with the time in `work-packages/WP6d-decisions.md` (to be opened by the ACE). Under the chief engineer's mandate (`driver-log.md`, `ORG.md`) the ACE holds this gate, as for WP6 and WP6c. A change to `MISSION.md`, to an amendment or to WP6c's accepted criteria is not this package's: the first two go to the chief engineer under mission R-10, the third needs an amendment to WP6c's accepted record (criteria V-6) |
| **Acceptance record** | Verbal, quoted verbatim with the time in `work-packages/WP6d-decisions.md`, on the ACE's own verification (a fresh-context review in `work-packages/WP6d-review.md`). The chief engineer accepts by merging the M3 milestone PR |
| **Precondition** | Mission amendment 2 approved (Mon 21 Dec 2026, 19:15), recut into WP6c, WP6d and WP6e. WP6c accepted (20:25, `WP6c-decisions.md`), with its leftover F-9 (the order of UC-29's restore and migrate steps) handed to WP6d. Amendments 3 (operating surface; hosted and collective; DEER and CA/CP) and 4 (R-16, WP8) in force. No candidate solution is needed: WP6d may run alongside WP6b (amendment 2, "Plan"), and alongside WP6f and WP8, whose designs it does not wait for or make |

**Numbering.** Goals, deliverables and requirements below (G1, D-1, R-1, ...) are local to WP6d. Items of `MISSION.md` are cited as "mission R-14"; the amendments as "amendment 2"; WP6c's accepted criteria document `docs/user-testing/criteria.md` as "criteria", with its own ids (`UC-n`, `B-n`, `N-n`, `V-n`, `E-n`, `M-n`). `PC-n`, `DC-n`, `CC-n`, `AX-n`, `RR-n` are elements of `docs/contracts/`; `MX-n`, `ASM-n`, `IF-n` of `docs/architecture/logical.md`. The personas are P1 to P5 in amendment 2's order. Scenarios written by this package are numbered `SC-k.n` (persona k, task n) *(default 2)*. The abstract study `notes/inputs/scat-in-practice.md` is cited as "practice study", by its section numbers only.

## Purpose

Mission G7 asks that byoo be "tested by its users". WP6c fixed **how** a user's success is judged: twenty-nine criteria (UC-1 to UC-29, thirty-two success tests), the finding rule, the verdict rules and the evidence form, written before the candidate exists so that they are not fitted to it. WP6d writes **what the users do**: the five personas in full, the scenarios each persona runs (amendment 2: "for each persona, two or three tasks with a stated start, a goal and a success test", each "run on a registry pairing, so the scenarios cover every process and every domain at least once"), the brief a synthetic user receives, the record every run must leave, and the protocol by which a real person, the chief engineer first, runs the same scenarios (amendment 2: "the protocol is written so that real people, the chief engineer first, can run the same scenarios").

Two facts shape the package:

- **The scenarios cannot be run yet.** The candidate solution (WP6b's registries and the nine pairings, WP6f's operating surface, WP8's onboarding) does not exist. WP6d therefore produces documents that WP6e runs. What "validated" can mean before then is a **dry-run read**: a fresh reviewer walks each scenario against the criteria and the contracts and finds that its success tests are decidable from the evidence it would leave, its start state is expressible in the contracts' terms, and it asks for no function that amendment 3 does not list (OD1).
- **The scenarios are written in the functions' terms, not the surface's.** A scenario states a start, a goal and a success test; it never says which tool, command or call reaches the goal. That is both the rule (WP6f's design is not WP6d's) and the point of user testing: the synthetic user finds the way from the documents their persona is given.

The chief engineer's end use is the top criterion and the thread through the scenarios: "at the end of the day i need to actually use byoo to set processes, then operationalize them to produce and maintain useful data products" (19:16).

## Which named items are in this package, and which are not

| Item | Here? | Evidence |
|---|---|---|
| The personas, the scenarios and the protocol for real users: WP6d's part of mission D-10 | in | amendment 2, D-10 row and "Plan"; mission D-10 |
| Each scenario tied to the criteria it tests; every criterion tested by at least one scenario | in | mission R-14; criteria 4.2 ("the coverage duty") |
| Every process and every domain covered at least once | in | amendment 2, "Scenarios"; mission G7 ("across every registry entry") |
| The coverage conditions of UC-4 and UC-5 and the "tests only if" conditions of UC-8, UC-20 to UC-23 and UC-29 | in | criteria 4.2 |
| A scenario in DEER terms (UC-2) and one in which the user leaves everything at draft (UC-8) | in | amendment 3, "Consequences for the packages" ("WP6d's scenarios include one written in DEER terms"); criteria 4.2; the chief engineer, 19:29 |
| The first-user scenario of mission R-16 | in, as a scenario | amendment 4, R-16 row ("checked in WP6e's user-testing loop, which gains this scenario"); criteria UC-5 |
| The order of UC-29's restore and migrate steps (F-9) | in | `WP6c-decisions.md` 20:25 ("F-9 (UC-29's order of restore and migrate) to WP6d"); `WP6c-review.md` F-9 |
| The brief a synthetic user receives; the run record; the roles in a run | in | amendment 2, default 1; criteria 3.3 ("the same for synthetic and real users") |
| Which runs are hosted beyond what UC-3 to UC-5 require | in | criteria 4.2 ("Decides ... which runs are hosted beyond what UC-3 to UC-5 require") |
| **WP6c's criteria, finding rule, verdict rules and evidence fields** | **not here (WP6c, frozen)** | criteria V-6 |
| **WP6f's design**: operations, tools, commands, names, export forms and layout, hosting platform, shared store, identity provider | **not here (WP6f)** | amendment 3; criteria 4.2 |
| **WP6b's** registry entries, the glossary domain, the agentic process, the matrix outcomes, pairing versioning | **not here (WP6b)** | amendment 1; criteria 4.2 |
| **WP8's** onboarding and documents | **not here (WP8)** | amendment 4 |
| **Running the scenarios, triage, dispositions, fixes, the pass count** | **not here (WP6e)** | amendment 2, "Plan"; criteria 4.2 |
| Any change to the base, a pairing, the surface or the documents a user reads | not here | this package is documents only |

## Terms (proposed)

WP6c's glossary block already carries persona, scenario, synthetic user, candidate solution, data product, acceptance criterion, finding (user testing), blocking finding, disposition, pass and measure. WP6d uses them as written. Terms it may add, in one append-only `glossary.yaml` block *(default 3)*:

| Term | Sense |
|---|---|
| **brief** | What a synthetic or real user is given for a run: the persona statement, the scenario's start and goal as the user sees them, and the documents their persona reads. Nothing else |
| **evaluator** | The role that prepares a run's start state, coordinates its actors, makes the choices a success test leaves to the evaluator (the entries chosen after the run, E-10), and judges the verdicts from the run record. Never the user |
| **product reader** | A person or agent given only an exported data product, who answers the evaluator's questions about it (UC-1c, UC-13) |
| **fresh user** | A user with no memory of an earlier session of the same instance (UC-1d) |
| **variant** | One run of a scenario on a stated pairing and form (hosted or local). Variants of one scenario are one task, not several |
| **dry-run read** | A reviewer's walk through a scenario, before the candidate exists, against the criteria and the contracts (OD1) |
| **run record** | The evidence a run leaves, in the form of criteria 3.3 (E-1 to E-10, M-1 to M-6) |

## Goals

- **G1. The personas.** P1 to P5 in full: each with their goal, what they know, what they bring and what would make them give up (amendment 2), the surface they work through and the roles they hold (criteria section 0 and 4.1), and the kinds of document they read.
- **G2. The scenarios.** For each persona two or three tasks, each with a stated start, a goal and a success test made of the criteria's success tests it carries, each on a named registry pairing (or, for P5, as OD2 decides), so that every process and every domain is covered at least once.
- **G3. Coverage.** Every criterion, and every act of UC-1, tested by at least one scenario; the coverage and "tests only if" conditions met by named scenarios; the required themes present (see R-5).
- **G4. The brief and the run.** The brief a synthetic user receives, the roles in a run (user, evaluator, product reader, fresh user, several actors), and the run record every run must leave, one form for synthetic and real users.
- **G5. The protocol for real users.** How a real person is briefed, observed and recorded, with consent and privacy, and how their findings enter the same finding rule (criteria section 2) and count as V-5 says.
- **G6. Validation before the candidate, and the hand-off.** What "validated" means for a scenario before WP6e (OD1), carried out and recorded; and what WP6e receives and decides.

## Non-goals

- **Changing the criteria.** No success test, finding class, verdict rule or evidence field is altered, added or weakened. Where a scenario cannot carry a criterion as written, that is recorded for the ACE as a point against WP6c's record, not fixed by rewording.
- **WP6f's design.** No scenario, brief or protocol names a tool, command, flag, file layout, export schema, hosting platform, store or identity provider beyond what the amendments and contracts already name (MCP, the command line, a remote transport, Turtle and Markdown as amendment 3's default export forms). Steps are stated as the functions of amendment 3 and the contracts' elements.
- **Scenario steps that teach the way.** A scenario states what the user must reach, not how; the "steps" UC-8 leaves to WP6d are what the user does and leaves undone (for example, move no status), never the calls that do it.
- **Running anything**, building seed instances on the candidate, triage or fixes (WP6e).
- **Writing onboarding or documentation** (WP8), or deciding registry entries or matrix outcomes (WP6b).
- **New interfaces or performance targets.** No scenario needs a graphical interface; no scenario has a time threshold (criteria drafting rule 4).
- **Any private content.** The private DSG case, private review content, the private SCAT vaults and the literature review's own content are never read, quoted or used. Scenario data are public (koi and hotel-keys from WP6's ANT entry, SCAT's public corpus, the glossary knowledge complex as the chief engineer allowed, 19:14) or synthetic (amendment 2, default 3). koi's people are not named in WP6d's files. The practice study is used by its abstract sections only.
- **Edits outside the blast radius**, including `criteria.md`, `MISSION.md`, the amendments and other packages' records.

## Blast radius

**WP6d owns** *(default 1)*:

| Path | What |
|---|---|
| `docs/user-testing/personas.md` (new) | D-1: the five persona statements |
| `docs/user-testing/scenarios.md` (new) | D-2 and D-3: the scenarios, with their briefs, and the coverage matrix |
| `docs/user-testing/protocol.md` (new) | D-4 and D-5: roles in a run, the run record template, the protocol for real users, the hand-off to WP6e |
| `glossary.yaml` | append-only: at most one block, with the terms above that the writer uses |
| `work-packages/WP6d-*` | the package's records, apart from those the ACE writes |

**Never edited by WP6d:** `docs/user-testing/criteria.md`, `src/**`, `packages/**`, `tests/**`, `scripts/**`, `baselines/**`, `docs/` outside the three files above, `MISSION.md`, `work-packages/MISSION-*`, other packages' records, `work-packages/{board,INDEX,driver-log,breakdown}.md`; the ant-rdf clone and glossary-complex (read only, by absolute path, no command run inside them); private repositories (never opened).

## Disjointness with other work

- **WP6c** (accepted): WP6d reads `criteria.md` and never edits it (WP6c's default 1 gives WP6d `docs/user-testing/` apart from `criteria.md`).
- **WP6, WP6b, WP6f, WP8**: they own entries, the registries, the surface, the onboarding and code. WP6d shares only `glossary.yaml`, as append-only blocks; the later merge rebases its block *(default 6)*. WP6d reads their approved scopes, the contracts and the amendments, never unmerged branches. Where a scenario needs a function amendment 3 lists, it names the function; where the dry-run read finds a scenario needs a function no amendment lists, that is recorded as a **need** for WP6f or WP6b in `WP6d-review.md`, not designed.
- **WP6e** follows WP6b, WP6d and WP6f. It receives what R-15 lists. Scenarios are frozen at acceptance, like the criteria: a change needs an amendment to WP6d's accepted record, approved by the ACE, never made during a loop *(default 7)*. Binding a scenario to the candidate (document versions, seed instances, test identities, the disposable test environment) is WP6e's, recorded in each run's E-1 and E-2, and is not a change to the scenario.
- **WP7** reads the findings later; nothing is shared.

## Deliverables

| ID | Deliverable | Serves |
|---|---|---|
| D-1 | **The personas**: P1 to P5, each with goal, knowledge, what they bring, what makes them give up, surface, roles held, documents read (by kind) | G1 |
| D-2 | **The scenarios**: per persona two or three, each with id, persona, pairing (process entry, domain entry) and a fallback pairing, form (hosted or local) and variants, actors and roles, start state (what exists, data source, seeded conditions), goal, the success tests it carries (UC ids), the evaluator's acts, the evidence it must leave, and its brief | G2, G4 |
| D-3 | **The coverage matrix**: scenario against criterion (UC-1a to UC-29), process and domain; the UC-4 and UC-5 coverage conditions and each "tests only if" condition with the scenario that meets it; the required themes of R-5 with their scenarios | G3 |
| D-4 | **The run**: roles in a run; how a synthetic user is briefed and kept fresh; multi-actor runs; the run record template (E-1 to E-10, M-1 to M-6, with who fills each field); the protocol for real users | G4, G5 |
| D-5 | **The hand-off to WP6e**: what WP6e receives, binds and decides | G6 |
| D-6 | **Records**: the glossary block (if any); `WP6d-review.md` with the dry-run read (OD1) and the checks run | G6, all |

D-1 is `personas.md`; D-2 and D-3 are `scenarios.md`; D-4 and D-5 are `protocol.md` *(default 1)*. Traceability: G1 by D-1; G2 by D-2; G3 by D-3; G4 by D-2 and D-4; G5 by D-4; G6 by D-5 and D-6.

## Requirements

| ID | Requirement | Checked by |
|---|---|---|
| R-1 | **Personas are full** (G1). Each of P1 to P5 states goal, what they know, what they bring and what would make them give up (amendment 2); the surface and roles of criteria section 0 and 4.1 (P2 and P3 through an agent over MCP; the command line the tool maker's and the operator's); the kinds of document in their reading set (E-2), with no source code of the base or surface in any set | Inspection: a table of persona against these fields, with no empty cell |
| R-2 | **Each scenario has the form of D-2**, with a start state stated in the contracts' and amendment 3's terms and its data source named as public or synthetic | Inspection of each scenario against the field list |
| R-3 | **Two or three tasks per persona** (amendment 2). Variants of one scenario (other pairings or forms) count as one task | Count per persona in D-3 |
| R-4 | **Coverage** (G3). Every UC id, and UC-1a to UC-1d separately, appears in at least one scenario's carried tests; every process entry (heavy, light, agentic) and every domain entry (SCAT, ANT, glossary knowledge complex) is the pairing of at least one scenario; UC-4's coverage (one hosted run of UC-1a to UC-1d, one hosted run of UC-3, one scenario run in both forms with the same requests) and UC-5's (a first-user run for each process kind, at least one hosted) are met by named variants; each "tests only if" condition (UC-8, UC-20, UC-21, UC-22, UC-23, UC-29) and UC-1d's attachment condition is met by a named scenario's start state | `for t in 1a 1b 1c 1d $(seq 2 29); do grep -qE "UC-$t\b" docs/user-testing/scenarios.md \|\| echo "missing UC-$t"; done` prints nothing; the reviewer checks D-3 against the scenarios, cell by cell |
| R-5 | **The required themes are present**, each in a named scenario with its criteria: the draft-forever scenario (UC-8: everything left at initial status, the product still produced and maintained); the scheme migration (UC-29, in the order OD3 decides, with one revision the data satisfy and one they cannot); a CA/CP cycle on a collectively maintained product written in DEER terms (UC-2); collective use with concurrent writers kept apart (UC-3); bulk import with trial and land (UC-20); review as data with batch sign-off (UC-21); promotion (UC-22); staleness of hand-written interpretations (UC-23); one rule on every path (UC-28); the first-user onboarding (UC-5, R-16); the literature review on the glossary complex as UC-1's worked use, in form only; bring your own (UC-17 to UC-19, as OD2 decides); SCAT's tasks on SCAT's own surface and through the operating surface (UC-6, UC-7) | Inspection: D-3's themes table, with no empty row |
| R-6 | **Hosted first** (criteria drafting rule 1; amendment 3). No scenario requires a local install, folder or store, except the UC-6 task on SCAT's own surface, which is local by SCAT's design (criteria UC-6); hosted is every scenario's default form; local appears only as an optional variant or as UC-4's twin | Inspection of D-3's form column; `grep -niE 'local' docs/user-testing/scenarios.md` read for any requirement of local |
| R-7 | **Multi-actor and role-bound runs are specified.** UC-2's, UC-3's and every scenario that needs both a person's act and an agent's (UC-7, UC-9, UC-15, UC-21, UC-22) name their actors, the identity and role each holds, and the evaluator's coordination (for UC-3, how two writers trial from one state version). In synthetic runs a person role is held by a synthetic user playing the person under a test identity, recorded as synthetic in E-1 *(default 9)* | Inspection |
| R-8 | **Briefs hold only persona and scenario** (amendment 2, default 1). Each brief carries the persona statement, the start and goal as the user sees them, the statements the user will be asked to record (E-10), and the documents by kind. It carries no code internals, no evaluator's pass conditions beyond the goal, no seeded traps, and no names of tools or commands *(default 8)* | `grep -nE 'src/\|\.py\|tests/\|byoo\.[a-z]\|--[a-z]' docs/user-testing/scenarios.md docs/user-testing/personas.md` returns only contract or mission citations; the reviewer reads every brief for leaks and records it |
| R-9 | **The run record is complete and single.** A template mapping every field E-1 to E-10 and M-1 to M-6 to who fills it (the user, the evaluator, the instance's own records, the product reader), the same for synthetic and real users, with E-9's statement and no private content | Inspection of `protocol.md` against criteria 3.3 |
| R-10 | **Roles and freshness.** The protocol states each role in a run (synthetic user, evaluator, product reader, fresh user); that the evaluator is never the user; that each pass uses fresh agents (amendment 2, default 2); that a product reader gets only the product and a fresh user only what E-10 records | Inspection |
| R-11 | **The protocol for real users** (G5). It states: who may run (the chief engineer first; any person he invites); how they are briefed (the same brief as the synthetic user, plus the protocol); consent to being recorded and to the record entering the public repository, with the right to stop at any point and to have their run withdrawn; the data they use (as OD4 decides); how the operation log and statements are captured (by the instance's own records where it keeps them, otherwise by an observer or the user, without naming tools); that classing and disposition are the triager's by criteria section 2, never the user's; and that the run counts as criteria V-5 says (evidence for the milestone, neither for nor against V-2 and V-3) | Inspection of `protocol.md` against this list |
| R-12 | **UC-29's order is fixed** (F-9) as OD3 decides, stated in the migration scenario so that (iii) and (iv) can both be judged, with the state, not the append-only trajectory, as what a return to the snapshot must equal (UC-16) | Inspection; the reviewer's dry-run of UC-29's seven parts in that order |
| R-13 | **No design fitted.** No scenario, brief or protocol names a module, function, file, tool, command, flag, export schema, platform, store or identity provider beyond what the amendments and contracts name | The R-8 grep over all three files; inspection |
| R-14 | **Validated as OD1 decides**, before WP6e. For each scenario the reviewer records, in `WP6d-review.md`: each carried success test is decidable from the evidence the scenario leaves (a passing and a failing evidence sketch); the start state is expressible in the contracts' terms; every step asks only for functions amendment 3 lists or contract elements (any other need listed for WP6f or WP6b); the pairing is one WP6b plans (with its fallback) | `WP6d-review.md`, one row per scenario with no undecided cell |
| R-15 | **The hand-off to WP6e is stated** (G6): WP6e receives the scenarios frozen, the briefs, the start-state specifications, the run record template, the protocol, and the duty to record UC-6's reference runs on SCAT at its pinned reference; WP6e binds (document versions, seed instances on the candidate, test identities, the disposable test environment) and decides (pass scheduling, triage, dispositions, fixes) | Inspection of `protocol.md` |
| R-16 | **Confidentiality.** Nothing in WP6d's files is drawn from private repositories, private review content or the private vaults; the literature review appears by its form only; koi's people are not named; the practice study is cited by its abstract sections only | Inspection; `grep -niE 'dsg-ant-private\|metagov' docs/user-testing/{personas,scenarios,protocol}.md` returns only confidentiality statements; the writer's and reviewer's statements in `WP6d-review.md` that no private repository was opened |
| R-17 | **The blast radius holds** and the glossary block is append-only | `git diff --name-only <base>..HEAD` read against the table; `git diff <base>..HEAD -- glossary.yaml` shows additions only; `./scripts/check.sh` (fast tier) exits 0 |

## Unit split

Documents only, so two units *(default 10)*:

| Unit | Role | Size | Files | Carries | Waits on |
|---|---|---|---|---|---|
| **U1** personas, scenarios, protocol | writer (Sonnet) | M | `docs/user-testing/{personas,scenarios,protocol}.md`, the `glossary.yaml` block | R-1 to R-13, R-15, R-16 | approval; OD1 to OD4 decided |
| **U2** review and dry-run read | fresh reviewer (Sonnet), in a context that did not write U1 | S | `work-packages/WP6d-review.md` | R-4 (the cell-by-cell check), R-8 (the leak read), R-14 (the dry-run read, and the brief check if OD1 (b)), R-17 | U1 |

Defects against a stated requirement go back to U1 and are re-reviewed without asking anyone. The PM's gate for a documents-only package is the fast `./scripts/check.sh` *(default 11)*. The ACE verifies independently before acceptance.

## Risks

1. **Scenarios written ahead of the candidate assume functions WP6f will not have** (snapshot, staleness listing, bulk trial). Mitigation: scenarios state goals in amendment 3's functions; what the candidate cannot do is a finding with a disposition in WP6e (criteria UC-23 and UC-29 notes), not a reason to drop a scenario; the dry-run read lists each such need for WP6f and WP6b.
2. **A named pairing is refused by WP6b's matrix.** Mitigation: each scenario names a fallback pairing on which its criteria can still be tested, and the coverage holds without the refused pairing *(default 5)*.
3. **Briefs teach the test.** A brief that gives away the seeded traps or the evaluator's checks makes passes cheap. Mitigation: R-8 and default 8.
4. **Too many scenarios for a pass.** A pass is one run of every scenario (criteria V-4), and fifteen tasks with variants and multi-actor runs is costly. Mitigation: two tasks per persona by default, a third only where coverage needs it; one task carries several criteria.
5. **Synthetic users in person roles** cannot fully stand for a person's judgement ("a tool says pass, a person says satisfied"). Mitigation: default 9 records it in E-1; the real-user protocol is where a person's own act is seen, as WP6c's OD2 (a) intended.
6. **Scenarios drift during loops** to fit the candidate. Mitigation: default 7 (frozen at acceptance).
7. **Private content leaks through realism.** Mitigation: public or synthetic data only; R-16.

## Definition of good

- A synthetic user given only a brief, and a real person given a brief and the protocol, know what they are trying to reach and what they will be asked to state; an evaluator knows how to prepare the start, what to choose after the run and how to judge it from the run record alone; WP6e can begin its first pass by binding the scenarios to the candidate, with nothing to invent. The chief engineer reads P3's literature-review scenario and the draft-forever scenario and recognises his own use.

## Definition of good enough

- R-1 to R-17 met, each with its check run and its output kept in `WP6d-review.md`.
- Every criterion is carried by at least one scenario; every process and domain is covered; every required theme is present.
- The dry-run read (OD1) left no scenario with an undecidable success test or an undecided cell.
- `./scripts/check.sh` exits 0 on the merged tree.

## Definition of done

Good enough is met, **no open item remains unresolved**, and the supervisor has accepted the work by the acceptance record above.

## Agent's defaults

The ACE's approval of this list is one item.

1. **Home**: three files in `docs/user-testing/` beside `criteria.md`: `personas.md`, `scenarios.md` (with the coverage matrix), `protocol.md` (roles, run record template, real-user protocol, hand-off).
2. **Ids**: scenarios `SC-k.n` (persona k, task n); a variant is written `SC-k.n/<pairing or form>`.
3. **Terms** go into at most one append-only `glossary.yaml` block, only those the writer uses.
4. **Pairings**: P1 on SCAT's domain with the heavy process; P2 on ANT's with the light process (koi for several perspectives, hotel-keys otherwise, both from WP6's entry); P3 on the glossary knowledge complex under a process WP6b's matrix accepts; P4 under the agentic process; the writer places the rest so that every entry is covered and at least one scenario runs on a pairing other than SCAT-heavy and ANT-light.
5. **Fallback pairings**: each scenario names one, used only if WP6b's matrix refuses its first pairing, and coverage is checked both ways.
6. **Glossary merge order** with WP6, WP6b, WP6f and WP8: the later merge rebases its block.
7. **Scenarios are frozen at acceptance.** A change needs an amendment to WP6d's accepted record, approved by the ACE, never made during a WP6e loop. WP6e's binding (document versions, seeds, identities, environment) is recorded per run and is not a change.
8. **What a brief withholds**: the evaluator's pass conditions beyond the stated goal, the seeded traps (the out-of-shape record of UC-20, the drifted interpretations of UC-23, the unsatisfiable revision of UC-29), and the entries the evaluator will choose. The brief does tell the user which statements they will be asked to record (E-10).
9. **Person roles in synthetic runs** are held by a synthetic user playing the person, under a test identity in a person role, recorded as synthetic in E-1; agents act under machine roles.
10. **Unit split**: one writer, one fresh reviewer.
11. **Gate**: the fast `./scripts/check.sh`.
12. **Start states are specified, not built.** WP6d states what must exist at a scenario's start, its data source and its seeded conditions; WP6e builds the seed instances on the candidate and records their start hashes (E-4).
13. **The first-user scenario** (UC-5, R-16) is one task with three variants, one per process kind, at least one hosted; its brief names the onboarding as a document without its content, which WP8 writes.
14. **Documents by kind**: briefs name the kinds of document a persona reads (onboarding, user guide, reference, author's guide, operator's guide, registry entries, contracts for P5) as amendment 4 lists them; WP6e records the versions given (E-2).

## Open decisions (for the ACE; problem-level only)

Each has plain options. The agent's recommendation is marked so the ACE can see it; the ACE decides.

- **OD1. What does "validated" mean for a scenario before WP6e runs it?** (a) A dry-run read: a fresh reviewer walks each scenario against the criteria and the contracts and records that every carried success test is decidable from the evidence the scenario leaves, the start state is expressible, and no step needs an unlisted function. (b) (a), plus a brief check: for each brief, a fresh agent given only that brief states the goal and what it would have to record, and the reviewer compares that with the scenario, which tests the briefs themselves without the candidate (*recommended*: the brief is the one part of WP6d a user meets directly, and the check is cheap and stays inside U2). (c) No validation in WP6d; WP6e's first pass is the first test of the scenarios.
- **OD2. What does P5, the tool maker, bring?** Amendment 2's coverage rule speaks of registry pairings, while "bring your own" is a pair outside the registries. (a) One scenario brings a new domain ontology paired with a registry process, and one brings a new process ontology paired with a registry domain, both small, public or synthetic, and within the contracts' forms; a third may bring a deliberately broken one for UC-19 (*recommended*: tests the claim on each side while one side stays a registry entry, and keeps the generality non-goal). (b) A whole new pair, both ontologies new. (c) The maker re-writes an existing registry entry from the documents alone, and its behaviour is compared with the entry's.
- **OD3. In what order does UC-29's scenario snapshot, migrate and return (F-9)?** (a) Look at the revision, snapshot, migrate and judge parts (iv) to (vii), then return to the snapshot and judge (iii) (the state equals the pre-migration state; the trajectory keeps every landing), then migrate again so the scenario ends on the revised scheme (*recommended*: tests the return on a state that actually changed, on one instance, with the trajectory append-only). (b) Look, snapshot, return at once (judging (iii) on an unchanged state), then migrate: simpler but the return tests little. (c) Migrate on the instance and make the return on a separate copy restored from the snapshot.
- **OD4. What data does a real user run on?** (a) The scenario's own public or synthetic data only, so that a real run is comparable with synthetic ones and its record can enter the public repository (*recommended*: criteria E-9 forbids private content in any run record). (b) The person's own data, with the record kept outside the repository and only abstracted findings brought in by the ACE, as the practice study was. (c) Both: the recorded run on the scenario's data, and any own-data use reported only as abstracted findings, outside V-5's evidence.
- **Agent's defaults**, as one item.

## Inconsistencies and under-specification seen in the amendments and criteria (for the ACE)

1. **"No scenario may require local" against UC-6.** UC-6 is tested on SCAT's own surface, which the criteria note is local by SCAT's design. R-6 states the one exception; the brief's rule needs that reading.
2. **P5 and the coverage rule.** Amendment 2 runs every scenario "on a registry pairing", but "bring your own" is by definition outside the registries (also WP6c's inconsistency 3). OD2 settles it for WP6d.
3. **UC-5 needs three runs; R-16 adds "this scenario".** Amendment 4 speaks of one first-user scenario; UC-5's coverage needs one passing run per process kind. Default 13 reads it as one task with three variants, so it does not consume three of a persona's two or three tasks.
4. **Who holds person roles in synthetic runs is unstated.** UC-2, UC-7, UC-9, UC-15, UC-21 and UC-22 need a person's act and a machine role refused, while synthetic passes alone decide the stopping rule (V-4). Default 9 states the reading; the ACE may want it said in WP6c's record.
5. **UC-29's return and the append-only trajectory.** UC-29 (iii) asks that returning to the snapshot gives the pre-migration state; UC-16 asks that nothing landed is edited or removed. The two agree only if a return is itself recorded and equality is of state, not of trajectory. OD3 (a) and R-12 take that reading; whether a return is a landing is WP6f's and WP6b's to design.
6. **Whether a brief includes the success test.** Amendment 2 briefs users "only with their persona and scenario", and a scenario includes a success test; giving users the evaluator's checks and the seeded traps would make passes cheap. Default 8 withholds them and keeps the goal and the statements to record.
7. **UC-5 cannot be met before WP8's onboarding lands**, so no WP6e pass before then can meet the criteria (V-3). Consistent with amendment 4 as amended at 19:43, but it means WP6e's early passes are diagnostic only.
8. **WP6f's scope does not exist yet.** Scenarios that need snapshot, staleness listing or bulk trial name only the functions; whether amendment 3's function list covers them (it names no snapshot or staleness operation) will surface in the dry-run read as needs for WP6f.
