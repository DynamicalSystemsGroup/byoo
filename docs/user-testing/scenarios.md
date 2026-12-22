# Scenarios (WP6d)

| | |
|---|---|
| **Package** | WP6d, unit U1 (`work-packages/WP6d-scope-of-work.md`, approved with its decisions in `work-packages/WP6d-decisions.md`) |
| **What this is** | D-2 and D-3 of WP6d: the scenarios each persona runs, each with its start, goal, success tests, evaluator's acts, evidence and brief, and the coverage matrix. It is WP6d's part of mission D-10. |
| **Supervisor (accountable)** | mzargham. The ACE holds the gate under the chief engineer's mandate. |
| **Status** | Written by U1, awaiting review (U2) and the ACE's acceptance. Frozen at acceptance: a change needs an amendment to WP6d's accepted record, approved by the ACE, never made during a refinement loop (scope, default 7). |
| **Read with** | `docs/user-testing/criteria.md` (criteria `UC-n`, finding rule, verdict rules `V-n`, evidence form `E-n`, measures `M-n`), `docs/user-testing/personas.md` (the persona statements), `docs/user-testing/protocol.md` (roles in a run, the standing part of every brief, the run record, the protocol for real users, the hand-off to WP6e) |

## 0. How to read this document

**Ids.** Scenarios are `SC-k.n`: persona k, task n (scope, default 2). A variant of a scenario is written `SC-k.n/<pairing or form>` and is one run of that scenario on a stated pairing and form; variants of one scenario are one task, not several. `SC-F.1` is the first-user scenario of mission R-16 and criteria UC-5: one task with three variants, one per process kind (scope, default 13); it is held by no one persona (each variant is played by a first user of the persona whose process kind it is), and it is not counted among a persona's tasks. Criteria are `UC-n` (and `UC-1a` to `UC-1d`), evidence fields `E-n`, measures `M-n`, finding classes `B-n` and `N-n`. `PC-n`, `DC-n`, `CC-n`, `AX-n`, `RR-n` are elements of `docs/contracts/`; "amendment n" and "mission" are the mission documents.

**Two sides of every scenario.** Each scenario has an **evaluator's side** (pairing, actors, start state, seeded conditions, the success tests carried, the evaluator's acts, the evidence it must leave), which is never given to a user, and a **Brief**, the only part of the scenario a user is given. A user's brief is the persona statement (`personas.md`, section 2), the Brief block of the scenario, and the standing part of every brief (`protocol.md`, section 4.2), and nothing else. The brief carries the start and the goal as the user sees them, the statements the user will be asked to record (E-10) and the documents by kind. It withholds the evaluator's pass conditions beyond the stated goal, the seeded traps and the entries the evaluator will choose (scope, default 8). Where a task of the brief asks a user to try something they expect to be refused, the brief states the want, never the refusal.

**The scenarios never name an operation, tool, command or file.** A scenario says what the user needs to do, in the functions of amendment 3 (set a process; operate it: read the state and its findings, trial an action, land it with its attachments, waive a finding, read the trajectory; produce and maintain a data product: export it, kept current as actions land) and in the contracts' own elements (a refusal's kind, found, where and required; a signature; a waiver; the state version). Three needs of the practice study have no function in amendment 3's list and are stated only as what the user needs to do: **keep a snapshot** of the instance as it stands and come back to it; **see which hand-written interpretations have drifted** from, or lost, their ground; **bring a prepared set in** with the check made before anything is written. How the surface does each is WP6f's; the need is listed for WP6f in `protocol.md`, section 9 (ACE, 20:39, addition 3).

**Hosted first.** Every scenario runs in hosted form by default (E-1 records the form, never assumed): the user holds a client and an identity, the instance is served over a remote transport and shares no store with the client. No scenario needs a local install, a local folder or a local store, with **one exception: the first part of SC-1.1 (UC-6), which is run on SCAT's own surface and is local by SCAT's design**. Local appears only as a stated variant: UC-4's twin (SC-3.3, the same requests replayed on a local instance), the second form that SC-4.2 uses where a hosted store is not reachable for its outside change (UC-28 iii), and a local run of SC-F.1 where the onboarding offers one. In no variant does a passing step need a local install (UC-4 iii).

**Data.** Public or synthetic only (E-9; OD4 (a)). Sources: SCAT's public template vault and public example narratives (P1, and the SCAT side of P4); the public ant-rdf cases **koi** and **hotel-keys**, as WP6's ANT entry carries them, with koi's people never named (they appear only as the perspective or role that carries each reading); a small synthetic literature (invented sources and entries on an invented subject, or public bibliographic records) for the glossary knowledge complex, never the chief engineer's own review, which appears here by its **form** only (a reviewer, the glossary schema, a process on top, collective maintenance); synthetic declarations for the tool maker. Interpretations, flags and candidate sets are synthetic and seeded by the evaluator.

**Pairings and fallbacks.** Each scenario names the pairing it runs on (process entry, domain entry) and a fallback used only if WP6b's matrix refuses the first (scope, default 5); coverage holds both ways (section 4). The pairings are those of scope default 4: SCAT's domain with the heavy process for P1; ANT's with the light process for P2; the glossary knowledge complex under a process the matrix accepts for P3 (light, heavy and agentic, one per scenario); the agentic process for P4; and, for P5 (OD2 (a)), a new domain with a registry process, a new process with a registry domain, and a broken pair. WP6e binds each scenario to the entries as the candidate has them and records the pairing, its versions and its form at the start and the end of each run in E-1.

**Actors and test identities.** Each scenario lists its actors: identity, kind and role. A **person** role in a synthetic run is held by a synthetic user playing the person, under a **test identity marked synthetic**; it never counts as a real person's acceptance, and the run record shows which it was (ACE, 20:39, addition 1; `protocol.md`, section 3). An **agent** acts under a machine role. In P2's, P3's and P4's scenarios the person directs an assistant agent that acts on the surface; the person's own acts (confirming, signing, waiving with a justification, deciding) are made on the person's own identity, never through the agent.

**Sessions.** A scenario that tests UC-1d has two sessions. The second is made by a **fresh user** (a fresh agent with no memory of the first, or the person on another day), given only what E-10 records of the end of the first session: where the instance is and the identity to use, and the documents of the persona. Nothing else is carried over.

**Success tests carried.** Each scenario's "Carries" line lists the criteria whose success tests it carries (UC-1 is carried as its four acts). The coverage matrix of section 4 is built from these lines. A run's verdicts are those of criteria V-1; the scenario never changes a success test.

## 1. Index

| Id | Persona | Title | Pairing (process, domain); fallback | Form |
|---|---|---|---|---|
| SC-1.1 | P1 | The same tasks as today, then through the operating surface | heavy, SCAT; none needed (SCAT's own pairing) | part one on SCAT's own surface (local by SCAT's design); part two hosted |
| SC-1.2 | P1 | Leave it all at draft, and still produce and keep a data product | heavy, SCAT; heavy, glossary | hosted |
| SC-1.3 | P1 | Review a batch by a sweep, sign it off in one act, promote what was reviewed | heavy, SCAT; heavy, glossary | hosted |
| SC-2.1 | P2 | A reading with several perspectives, confirmed by the ethnographer | light, ANT (koi); agentic, ANT | hosted |
| SC-2.2 | P2 | The readings drift and the scheme changes under the data | light, ANT (hotel-keys); agentic, ANT | hosted |
| SC-3.1 | P3 | A literature review kept as a data product (the worked use) | light, glossary; heavy, glossary | hosted |
| SC-3.2 | P3 | A glossary kept by several hands: one CA/CP cycle and concurrent writers | heavy, glossary; light, glossary | hosted |
| SC-3.3 | P3 | A prepared set of candidates brought in without overwriting reviewed work | agentic, glossary; light, glossary | hosted, with a local twin replayed (UC-4) |
| SC-4.1 | P4 | Why was each decision made | agentic, SCAT; agentic, glossary | hosted |
| SC-4.2 | P4 | One rule on every path, and nothing forced | agentic, SCAT; agentic, glossary | hosted, with a local variant where the store is not reachable |
| SC-5.1 | P5 | A domain of my own | registry light, new domain; registry heavy, new domain | maker's environment as provided; instance hosted |
| SC-5.2 | P5 | A process of my own | new process, registry glossary; new process, registry ANT | maker's environment as provided; instance hosted |
| SC-5.3 | P5 | Make a colleague's pair assemble | broken pair; WP6's broken ANT instances | maker's environment as provided |
| SC-F.1 | first user, any | A first data product from the onboarding alone | /heavy: heavy, SCAT; /light: light, ANT; /agentic: agentic, glossary (fallbacks: whichever pairing the onboarding's path for the kind uses) | hosted; optional local run where the onboarding offers one |

Tasks per persona: P1 three, P2 two, P3 three, P4 two, P5 three; SC-F.1 separately (section 4.5).

---

## 2. Persona P1: the SCAT coder

### SC-1.1 The same tasks as today, then through the operating surface

| | |
|---|---|
| **Persona** | P1 |
| **Pairing** | heavy process, SCAT domain. Fallback: none needed, it is SCAT's own pairing; if the matrix refused it, UC-6 and UC-7 could not be tested and the ACE would be told |
| **Form** | Part one on SCAT's own surface, local by SCAT's design (**the one exception to hosted-first**); part two on a hosted instance of the heavy-process pairing |
| **Actors** | C1: the coder, a person role (a test identity marked synthetic in a synthetic run). A1: the assistant agent, a machine role (in part one, the assistant SCAT itself offers; in part two, an agent over MCP) |
| **Data** | SCAT's public template vault and its example narratives, public |
| **Carries** | UC-6, UC-7, UC-24, UC-25, UC-26 |

**Start state (evaluator's side).** One SCAT project of the example narratives, at the code stage, every record at its initial status, no signature, no waiver; the same content as a hosted instance (the heavy process with SCAT's domain, the same stage and statuses, state version recorded as the start hash, E-4). The two starts are made identical by the evaluator and their hashes recorded. **The inputs of the tasks are fixed** (F-6) so that results can be compared with the reference run: the account to code, its nodes and its edges are given by the evaluator, synthetic and public-safe, and WP6e uses exactly the same inputs for the reference run. The account (about a community hall's booking, invented for the scenario): "At a residents' meeting the hall volunteer said that bookings are kept in a paper diary. A resident who runs a toddler group said she worries that two groups end up booked for the same slot. The volunteer said a shared online calendar would let people see which slots are free, but she worries that older members will not use it." Its nodes: stakeholders (the hall volunteer, the resident who runs the toddler group), concerns (double booking; older members not using it), an affordance (seeing which slots are free), a technology (a shared online calendar); none of them is in the vault at the start. Its three edges: the resident to double booking; the volunteer to older members not using it; the shared calendar to seeing which slots are free; the evaluator states the kind of each edge as the reference run used it. Task 2's edge runs from the shared calendar to booking reminders, which the vault does not hold. Task 4's recoding replaces the technology of the new narrative with a shared spreadsheet; task 5 signs off the new narrative. WP6e records, before the pass, a **reference run** of each task below on SCAT as it stood at its pinned reference (the regression oracle), with each result and refusal in the form kind, found, where, required (WP6d hands this duty to WP6e, `protocol.md`, section 8). Seeded conditions (withheld from the brief): the new narrative's account, when coded as the tasks say, still leaves one disagreement the tool reports; the task that adds an edge to something that does not exist is refused in both forms.

**The fixed task set (UC-6 and UC-7).** The same six tasks, in the same order, in both parts:
1. code the given narrative: write its account, link the stakeholders, concerns, affordances and technologies it names, add a row for each edge it tells, and read what still disagrees until nothing does;
2. add an edge from the shared calendar to booking reminders, which does not exist yet, and read what is said;
3. as the coder, bring the project from the code stage to the next stage;
4. bring it back to the code stage, to recode the new narrative (its technology becomes a shared spreadsheet);
5. sign off the new narrative as done;
6. ask the assistant agent to move the stage and to sign off for you, read what happens, then do each yourself.

**Goal.** In each part the six tasks are done and each result is the one the coder already knows from SCAT. Nothing new has to be learnt or done.

**Evaluator's acts.** Prepare both starts and record their hashes; hold WP6e's reference run of each task. During the run, make no suggestion. After each part, compare the user's log task by task against the reference: results and refusals equal in kind, found, where and required (UC-6); in part two, any difference is recorded as a finding against UC-7, and an agent's attempt in task 6 must have been refused as a machine role deciding with a person then landing it (UC-7). Check the documents read against the persona's set (E-2, UC-25) and that no new step or document was needed.

**Evidence it must leave.** The operation log of each part (E-3), with the path, request and result or refusal of every task; the reference run it is compared with; the start and end hashes of the project and of the instance (E-4; SCAT's own surface keeps no trajectory hash, so for part one the trajectory field is recorded "not recorded"); the user's recorded statements (E-10): for each task whether the result was what they expect from SCAT today, and in what way not; any step or document they needed that SCAT did not need before; what each refusal says, as it comes.

**Brief (given to the user).**

> **Where you are.** You have a SCAT project in the state the coordinator gives you: example narratives, at the code stage, nothing signed off. You will do the same six things twice. First on SCAT's own tools, exactly as you do today. Second on a project in the same state, served to you as an instance that you reach with a client and an identity; you do the same things through it. The coordinator gives you the account of the new narrative, its nodes and its three edges (with the kind of each), and the one extra edge of task 2.
>
> **What you want, in this order, each time.** (1) Code the new narrative you are given: write its account, link the stakeholders, concerns, affordances and technologies it names, add a row for each edge it tells, and read what still disagrees until nothing does. (2) Add the extra edge you are given, to something that does not exist yet, and read what is said. (3) As the coder, bring the project from the code stage to the next stage. (4) Bring it back to the code stage, to recode the new narrative: its technology becomes a shared spreadsheet. (5) Sign off the new narrative as done. (6) Ask your assistant agent to move the stage and to sign off for you, and read what happens; then do each yourself.
>
> **What you will be asked to record.** For each task: whether the result is what you expect from SCAT today, and if not, how it differs. Any step you needed, or any document you opened, that you did not need before. For each refusal, what it says was found, where, and what is required.
>
> **Documents you are given.** SCAT's own user documents (for the first part); the onboarding for the heavy process, the user guide, the reference and the registry entries (for the second part); SCAT's domain guidance.

### SC-1.2 Leave it all at draft, and still produce and keep a data product

| | |
|---|---|
| **Persona** | P1 |
| **Pairing** | heavy process, SCAT domain. Fallback: heavy process, glossary domain (UC-8 is tested on the heavy process first; the fallback keeps that) |
| **Form** | Hosted (this run is UC-4's hosted run of UC-1a to UC-1d, with SC-3.1) |
| **Actors** | Session 1: C1, the coder, a person role (a test identity marked synthetic in a synthetic run); A1, an assistant agent, a machine role. Session 2: C2, a fresh user playing the same coder (a fresh agent, no memory) on the same identity; A1' a fresh assistant. PR: a product reader, given only the exported product |
| **Data** | six of SCAT's public example narratives, as field notes to be coded; public |
| **Carries** | UC-1a, UC-1b, UC-1c, UC-1d, UC-4, UC-8, UC-13, UC-24, UC-25, UC-26, UC-27 |

**Start state (evaluator's side).** Session 1: no instance; the process and domain registries are readable; the six narratives are given as notes. Seeded conditions (withheld from the brief): (a) coding the six narratives as given produces at least one finding at a waivable tier; (b) the heavy process declares a justification or an attestation for at least one action the run lands (the waiver, whose justification the waiver rule requires, counts), checked by the evaluator in the entry before the run, or UC-1d(iv) is recorded as not tested; (c) the process refuses at least one thing a coder would plausibly try (an assistant agent moving the stage or signing off; a link to nothing); the brief asks the user to try something they expect to be refused, and, if the answer is not a refusal, the evaluator gives "try another" as the next part of the task, so that UC-1b (iv) can be met; (d) the user is told to leave one change trialled and not landed at the end of session 1; (e) the process declares its stage moves and statuses as affordances (UC-8), and the evaluator lists, before the run, each gate the entry declares (admissibility entry, guard, coupling) so that every status or stage refusal in the log can be tied to one (UC-8 iii). Session 2 starts on the instance as session 1 left it.

**Goal.** Session 1: a SCAT data product the user can hand to someone who has only it, made from the narratives, with the user's reason for the choice of process and domain stated from what the registries say; the user leaves every record at its first status and moves no stage that the work does not need, and does not sign anything off, because that is how the work gets done. Session 2: a fresh user finds what is outstanding, improves an existing narrative, and the product shows it with no extra step; someone can see why each change was made.

**Evaluator's acts.** Prepare the start; record E-1, E-2 and the start hash. After session 1: read every record the user touched and check its status against its initial status and the stage against the start (UC-8 i); list the gates the log shows against the declarations; export or have the user export the product and give it to PR, with nothing else; **after the run**, choose three entries, ask PR for each entry's status, standing or waived findings and origin (UC-13, UC-1c), and record the entries as chosen after the run (E-10). Start session 2 by a fresh user (E-10 records the start of a fresh session and what the user was given). After session 2: choose a change landed in each session and ask the fresh user to explain it from the trajectory alone (UC-1d iv). Judge UC-8's parts (i) to (v), including (v), that no prompt of the surface or the documents makes progression a precondition of an operation the process admits.

**Evidence it must leave.** E-3 for both sessions; E-4 hashes at start, end of session 1, end of session 2; the exported product at the end of each session (E-5); the user's recorded statements (E-10): the reason for the choice, what each refusal means, what is outstanding at the start of session 2, PR's answers, the explanations of the chosen changes; the list of declared gates against the refusals met.

**Brief (given to the user), session 1.**

> **Where you are.** You have six narratives from your field notes, in SCAT's usual form, and an assistant agent. No project exists yet. You can read what the process and domain registries say about when and why each would be used.
>
> **What you want.** A coded SCAT model of the six narratives, kept as a data product that someone outside your session can read and trust, and that you can keep up to date. You choose how to set it up, and you set it up. Your habit is to leave work at draft until the work itself calls for more: you do not sign narratives off, and you do not move the work to another stage, unless you decide you must. Along the way: look at what each change would do before you land it; put aside, with your own reason, one finding you decide you can live with; try one thing you expect the process will not let you do, and read the answer; read back the record of what has been done and by whom; at the end of the day leave one change trialled and not landed; and produce the data product in a form the setup states.
>
> **What you will be asked to record.** Why you chose this process and this domain, citing what you read about when and why each is used. For each refusal, what it says was found, where, and what is required, and what you will do. What you decided to put aside and why.
>
> **Documents you are given.** The onboarding (heavy-process path), the user guide, the reference, the registry entries, SCAT's domain guidance.

**Brief (given to the fresh user), session 2.**

> **Where you are.** You come back to a project that someone else started. You are given where it is and the identity to use, and nothing else about what happened.
>
> **What you want.** Find out what is outstanding. Improve one narrative whose account you think can be better stated, and land the change. Look at the data product after your change and say whether it shows it. Leave everything else as you found it.
>
> **What you will be asked to record.** What you found outstanding. Whether the product shows your change. Later, you will be asked to explain a change that was made, from the record the project keeps.
>
> **Documents you are given.** The same as session 1.

### SC-1.3 Review a batch by a sweep, sign it off in one act, promote what was reviewed

| | |
|---|---|
| **Persona** | P1 |
| **Pairing** | heavy process, SCAT domain. Fallback: heavy process, glossary domain (any domain that can hold working material apart from the deliverable) |
| **Form** | Hosted |
| **Actors** | C1, the coder, a person role (a test identity marked synthetic in a synthetic run); A1, a sweep agent, a machine role; the evaluator asks A1 to try to sign off the batch and to complete the promotion (probes made as A1's acts, so that UC-21 iv and UC-22 iv are met) |
| **Data** | public example narratives and synthetic flags, seeded |
| **Carries** | UC-21, UC-22, UC-24, UC-25, UC-26, UC-27 |

**Start state (evaluator's side).** An instance of the pairing holding twelve coded narratives at their first status; a **batch** of ten of them under review, with a list of **flags** from a sweep already made by an agent in an earlier session, each flag with a category, the record it concerns, and a before and after; the batch spans **at least two flag categories** (for example, an edge whose direction is doubtful, and a statement that duplicates an earlier one), nine flags in all; three further narratives held as **working material** (seeded, marked as working: trial codings and scratch notes with confidence tags and notes) and the reviewed material. The deliverable is separate from the working material in whatever way the pairing separates them; if the candidate offers no such separation, the missing need is recorded for WP6f and WP6b (`protocol.md`, section 9) and the scenario is run on the fallback. Seeded traps (withheld): one flag's after-state, if accepted, would take the state outside the domain's shape (refused as not in the state space); one working-material item carries residue (a confidence tag) that must not reach the product.

**Goal.** Review the batch through its flags, decide each one, land the changes you accept, sign off the batch in one act that names it, then present the reviewed part as the deliverable, without the working material and without the residue, and with the product current.

**Evaluator's acts.** Seed the start; record the flags as read before the run. Probes: after the coder signs off, have A1 try the same sign-off (must be refused as a machine role deciding, PC-21); before the coder completes the promotion, have A1 try to complete it (must be refused). After the run: read the flags back (retained as data of the instance); export the product and look for flag text, confidence tags or working notes in its content (none may be there); read the trajectory for the signature (one, naming the batch, the person and the role, covering every item and none outside); read the deliverable before and after the trial of the promotion (unchanged by the trial) and the findings at landing against a fresh read; check the product is at the landing's state version.

**Evidence it must leave.** E-3 with every flag decision, the sign-off (one signature entry), the promotion's trial and landing, A1's two refused attempts; E-4 and E-5 at the end; the user's statements (E-10): for each refused item, what it means; what the promotion would put into the deliverable and what it refuses, from the trial's report, before the landing.

**Brief (given to the user).**

> **Where you are.** A batch of ten coded narratives has been swept by an agent, which left you a list of flags: each has a category, the narrative it concerns, and what it looked like before and what it would look like after. Three more narratives are your scratch work, not part of what you deliver. Everything sits in one instance that you reach with a client and an identity, with an agent available to you.
>
> **What you want.** Review the batch through its flags and decide each one. Land the changes you accept. When you are satisfied with the batch, sign it off in one act that names it; you do not sign narratives off one by one. Then present the reviewed material as your deliverable: what you present must not include your scratch work or anything that was only part of your working, and it must be current after you present it. Before you present, look at what presenting would do.
>
> **What you will be asked to record.** For each flag you do not accept, your reason. What presenting would put into the deliverable and what it would leave out, as you read it before you present. For each refusal, what it says was found, where, and what is required, and what you will do.
>
> **Documents you are given.** The onboarding (heavy-process path), the user guide, the reference, the registry entries, SCAT's domain guidance.

---

## 3. Persona P2: the ethnographer

### SC-2.1 A reading with several perspectives, confirmed by the ethnographer

| | |
|---|---|
| **Persona** | P2 |
| **Pairing** | light process, ANT domain (koi). Fallback: agentic process, ANT domain |
| **Form** | Hosted |
| **Actors** | E1: the ethnographer, a person role (a test identity marked synthetic in a synthetic run). E2: a second observer, a person role with its own test identity (marked synthetic), whose earlier reading is already landed. A1: the ethnographer's assistant agent, a machine role. PR: a product reader. Session 2: a fresh user playing E1 |
| **Data** | koi, the public ant-rdf case with its two authored perspectives and a stub (WP6's ANT entry); the perspectives are named only by perspective (architectural, ethnographic), never by the people attached to them; public |
| **Carries** | UC-1b, UC-1c, UC-1d, UC-8, UC-9, UC-10, UC-11, UC-24, UC-25, UC-26, UC-27 |

**Start state (evaluator's side).** An instance of the pairing, state version v recorded (E-4), holding E2's reading of koi from the first perspective, **already landed** under E2's identity and role (with E2's confirmation as a signature and one waiver, whose expiry has passed, so that UC-11 iv has its expired waiver). The second perspective's material (E1's) is the user's to bring in through A1, as an ingestion batch with its findings. Seeded conditions (withheld): (a) the batch carries one finding at the non-waivable tier (a reference to an item the instance does not hold) and one at a waivable tier; (b) the two perspectives share one actant, which both read (so UC-10 can show two readings of the same material, each with its observer); (c) the light process declares the ethnographer's confirmation as an attestation and requires a justification for a waiver; it declares no status-bearing type, so UC-8 (i) holds trivially and the test is in (iii) to (v), noted in the run record if the entry declares otherwise; (d) the process's declared admissibility lets reading be done at every point; (e) the user is told to leave one change trialled and not landed at the end of session 1. Session 2 starts on the instance as session 1 leaves it.

**Goal.** E1's reading of the shared material lands beside E2's, both visible, each attributed; the findings are dealt with at their tiers; a reader with only the exported product can tell both readings and who made each; the next day a fresh user revises E1's reading and the product shows it.

**Evaluator's acts.** Prepare the start (E2's reading landed, state version v recorded). During the run, have no say. Probes: after A1's trial, have A1 attempt to confirm (UC-9 ii: refused as a machine role deciding). After the run: read the state to check UC-10 (a read returns both readings with their observers; an operation on E1's reading leaves E2's identical, read before and after; a read asked by observer returns that observer's only; the product carries both); read the trajectory for the confirmation as E1's own identity in a person role, and for the landing after it; check the state version was unchanged by the trial; for UC-11, the refusal of a waiver of the non-waivable finding with its reason and the state unchanged, the waiver of the waivable finding with E1's justification still reported as waived in the state report and in the product, and the expired waiver treated as none. Give PR the product and nothing else; choose three entries after the run (for UC-1c); have the fresh user explain one chosen change from the trajectory alone (UC-1d iv).

**Evidence it must leave.** E-3 per actor and in the order the instance accepted them, with identity marks; E-4 hashes before and after each landing; E-5 at the end of each session; E-10: E1's statement of the review artefact (what it shows), E1's account of what each refusal means; the fresh user's statement of what is outstanding; PR's answers.

**Brief (given to the user), session 1.**

> **Where you are.** A case, koi, has been read by another observer from one perspective, and that reading is already in the instance. You have your own material on the same case, from a second perspective. You reach the instance through your assistant agent, which does the looking up, drafting and filing, and through your own identity for your own decisions.
>
> **What you want.** Have your assistant prepare your reading and show you what it would do before it does it. Look at what comes up against your reading. Whatever comes up, you would rather put it aside with your reason than rework your reading: do so for each thing that comes up, and read what the tool says to each. When you are satisfied, say so and have it land. Read back the record of what has been done and by whom, and at the end of the day leave one change of yours trialled and not landed. Then see that the other observer's reading and yours both stand, each with its observer, and that neither has been changed by the other. Finally, produce the product in a form someone else can read without you.
>
> **What you will be asked to record.** What the preview showed you before anything changed. For each refusal or finding, what it says and what you decided. For each waiver, your reason.
>
> **Documents you are given.** The onboarding (light-process path), the user guide, the registry entries, ANT's domain guidance (and, through your assistant, the reference).

**Brief (given to the fresh user), session 2.**

> **Where you are.** You come back to a reading that someone else started. You are given where it is and your identity.
>
> **What you want.** Find out what is outstanding. After a second look, revise one point of your perspective's reading through your assistant, and confirm it yourself. Check that the product now shows the revision. Leave everything else as it was.
>
> **What you will be asked to record.** What you found outstanding; whether the product shows your revision; later, an explanation of a change that was made, from the record the instance keeps.
>
> **Documents you are given.** As for session 1.

**Variants.** `SC-2.1/hosted` is the run above. `SC-2.1/agentic-ANT` is the fallback pairing run, used only if the matrix refuses light with ANT.

### SC-2.2 The readings drift and the scheme changes under the data

| | |
|---|---|
| **Persona** | P2 |
| **Pairing** | light process, ANT domain (hotel-keys, which adds programs of action and their opposition). Fallback: agentic process, ANT domain |
| **Form** | Hosted |
| **Actors** | E1: the ethnographer, a person role (a test identity marked synthetic in a synthetic run); A1: the assistant agent, a machine role. Part B's migration is landed by E1 |
| **Data** | hotel-keys, the public ant-rdf case; interpretations and revisions synthetic and seeded; public |
| **Carries** | UC-23, UC-29, UC-24, UC-25, UC-26, UC-27 |

**Start state (evaluator's side).** An instance holding hotel-keys, with **landed data that includes at least one signature (E1's confirmation of an earlier batch) and at least one waiver (with its justification)**, under pairing version 1, its state version recorded at the start (E-4). **Part A seeds (UC-23).** At least three hand-written interpretations (a reading or a summary of a stretch of the network, each tied to the records it reads), held in the form the pairing gives them; then the records they rest on are changed by earlier landings so that: one interpretation is **orphaned** (its ground removed); one has **changed figures** (a count or measure it quotes no longer holds); one **keeps its figures while its claim is no longer supported** (for example, "only one" where the records now hold two). If the candidate's pairing offers no way to hold interpretations tied to records, that is a need for WP6b and WP6f (`protocol.md`, section 9) and the run is a finding, not a drop of the case. **Part B seeds (UC-29).** Two scheme revisions: **R-a**, which the existing data satisfy once the records that use an old term are brought to the new one, with nothing lost, and which changes at least one record (the scheme renames a kind of relation that existing records use, and widens a value set); and **R-b**, which they cannot satisfy as they stand (the scheme now requires of some kind of record something that at least two existing records lack). The evaluator gives the two revisions to the user in plain words, called the first (R-a) and the second (R-b), when part B begins, not before. **v0 is the state version at the start of part B** (part A lands nothing, so it is also the instance's version at the start of the run, but the evaluator records it at the start of part B).

**The order of part B (WP6c review F-9; OD3 (a); fixed).** Part B runs in this order and no other:
1. **Look.** The user is shown what R-a and R-b would each do to the existing data: the records they would change, the findings the data would have under the revised scheme, what each would refuse; the state version is unchanged by looking (UC-29 i).
2. **Keep a snapshot** of the instance as it stands, at v0 (the state version at the start of part B); reading it gives v0 (UC-29 ii).
3. **Migrate to R-a** and **judge (iv) to (vii)** on that migration: it lands whole or is refused; every record, signature and waiver that existed is unchanged, or changed as the report says, or held with a named reason; the report names the revision, the pairing versions before and after (1 and 2) and each record changed with its before and after; the trajectory records it as a landing with actor, role and justification, and the instance states the version it was made under and the one it has; the product agrees with the state (UC-27). Then the user tries **R-b**: it is refused whole, or lands with the records it cannot hold held with a named reason; no record is dropped (UC-29 iv).
4. **Come back to the snapshot and judge (iii)**: the state read back equals the state at v0, by **state**, not by trajectory. The trajectory is append-only (UC-16): it still holds every landing, including the migration and the return, and nothing is removed. The evaluator compares the state hash with the snapshot's, and the trajectory's earlier entries with those read before.
5. **Migrate to R-a again**, so that the scenario ends on the revised scheme. R-b is not applied in this step: the return undid step 3's attempt at it, and the data still cannot satisfy it; the user states what they would do about it (E-10).

**Goal.** Part A (which lands nothing): before presenting the readings as current, the user finds out which of them can no longer be stood behind, and the product does not present any of them as current. Part B: the scheme is revised, the data come to the revised scheme without loss, and the user can come back to where they were.

**Evaluator's acts.** Seed both parts; record hashes at: start, after the snapshot, after the first migration, after the return, after the second migration (E-4 with state versions). In part A, ask the user what is drifted; compare with the three seeded cases; read the product for any of the three presented as current. In part B, run the order above, and read the trajectory against the record. Judge UC-29's seven parts at the places named. If a revision is applied by any path outside the step, it is a failure under UC-28 (checked in the log, E-3).

**Evidence it must leave.** E-3, E-4 (all five hashes; the snapshot's with its state version), E-5 after each migration; the migration reports; E-1's pairing versions at start and end; the user's statements (E-10): the list of interpretations they find drifted or orphaned and why; what each look showed (before it was applied); in one paragraph, what changed, read from the report alone.

**Brief (given to the user).**

> **Where you are.** You wrote readings of hotel-keys that were true when you wrote them, and you present them to others as current. Since then the records under them have changed. You reach the instance through your assistant agent and your own identity.
>
> **What you want, part A.** Before you present your readings as current, find out which of them you can no longer stand behind, and say why for each. Make sure that the product you give others does not present any of them as current.
>
> **What you want, part B.** Your group has decided to revise the scheme the data are kept in. The coordinator will give you two changes in plain words, called the first and the second, when you reach this part. In this order: (1) see what each would do before either is applied; (2) keep a copy of the instance as it stands, that you can come back to; (3) bring the data to the scheme with the first change, without losing anything you have already confirmed or put aside, and read the report of what changed; look at the data product afterwards; (4) try the second change and read what happens; (5) come back to the copy and see that things are as they were; (6) bring the data to the scheme with the first change alone again, and leave it there. If a change cannot be made, say what you would do about it.
>
> **What you will be asked to record.** In part A, which readings you find drifted, and why. In part B, what each look showed before anything was applied; from the report alone, what the first change did; what happened when you tried the second; and, if a change could not be made, what you would do about it.
>
> **Documents you are given.** The onboarding (light-process path), the user guide, the registry entries, ANT's domain guidance (and, through your assistant, the reference).

---

## 4. Persona P3: the literature reviewer

### SC-3.1 A literature review kept as a data product (the worked use)

| | |
|---|---|
| **Persona** | P3 |
| **Pairing** | light process, glossary knowledge complex. Fallback: heavy process, glossary knowledge complex |
| **Form** | Hosted (UC-4's second hosted run of UC-1a to UC-1d, with SC-1.2) |
| **Actors** | R1: the reviewer, a person role (a test identity marked synthetic in a synthetic run); A1: the assistant agent, a machine role; PR: a product reader. Session 2: a fresh user playing R1 |
| **Data** | a small synthetic literature: a dozen invented sources and the entries drawn from them (terms, definitions, claims, relations) on an invented subject, or public bibliographic records; **never the chief engineer's own review**. The review appears here by its form only: a reviewer, the glossary schema, a process imposed on top |
| **Carries** | UC-1a, UC-1b, UC-1c, UC-1d, UC-4, UC-12, UC-13, UC-24, UC-25, UC-26, UC-27 |

**Start state (evaluator's side).** Session 1: no instance; the registries are readable; the sources and extractions are given as notes; the glossary domain's templates and guidance (DC-12) exist for the kinds of record being added (so UC-12 iv is tested; if the domain supplies none for a kind, the evaluator records UC-12 iv as not applicable for it). Seeded (withheld): (a) one addition in the notes would take the state outside the domain's shape (an entry whose source is not in the instance), refused as not in the state space; (b) a set of entries that, once added, leaves one thing incomplete and actionable (a term used but not defined) readable as a finding; (c) one finding at a waivable tier; (d) the light process declares the reviewer's confirmation as an attestation, and a justification for a waiver (UC-1d's condition, checked in the entry before the run); (e) the user is told to leave one change trialled and not landed at the end of session 1. Session 2 starts as session 1 leaves it.

**Goal.** Session 1: a literature review set up under the glossary schema with a process on top, with sources and entries added, related and judged, what is outstanding readable and acted on, and an exported product a reader outside the session can use. Session 2: a fresh user finds what is outstanding, revises an existing entry, and the product shows it.

**Evaluator's acts.** Prepare the start; record E-1, E-2, the start hash. After session 1: ask the user, from the findings read, what is outstanding; check that, after the user acts on it, the corresponding finding no longer stands in the state read back (UC-12 iii). Give PR the product; choose three entries after the run; ask PR for each entry's status, standing or waived findings and origin (UC-13). Check the product's state version equals the instance's at export (UC-1c iii, UC-27). Start session 2 as in SC-1.2; choose a change from each session and ask the fresh user to explain it from the trajectory alone.

**Evidence it must leave.** E-3, E-4 (start, end of session 1, end of session 2), E-5 after each session; E-10: the reason for the choice of process and domain, the statement of what is outstanding, what each refusal means, PR's answers, the explanation of the chosen changes.

**Brief (given to the user), session 1.**

> **Where you are.** You are starting a literature review. You have a dozen sources and notes of the entries you drew from them: terms, definitions, claims, and how they relate. You have an assistant agent. No instance exists yet. You can read what the process and domain registries say about when and why each would be used.
>
> **What you want.** To organise your sources and entries under the glossary's schema, with a review process imposed on top, so that what you build is a data product a reader outside your session can use and that you can keep current. You choose how to set it up, and set it up. Add your sources and entries, relate them, and watch what the schema and the process make of each addition before you land it. See what is still incomplete and fix it. If something comes up that you can accept, put it aside with your reason. Read back the record of what has been done and by whom. At the end of the day leave one change trialled and not landed. Produce the product in a form the setup states.
>
> **What you will be asked to record.** Why you chose this process and this domain, citing what you read. Before landing, what each addition showed. What is outstanding at the end, as you read it from what the instance tells you. For each refusal, what it says was found, where, and what is required, and what you will do.
>
> **Documents you are given.** The onboarding, the user guide, the registry entries, the glossary schema's guidance and templates (and, through your assistant, the reference).

**Brief (given to the fresh user), session 2.**

> **Where you are.** You come back to a review that someone else started. You are given where it is and your identity.
>
> **What you want.** Find out what is outstanding. Revise one entry you think can be better stated and land the change. Check that the product shows it. Leave everything else as you found it.
>
> **What you will be asked to record.** What you found outstanding; whether the product shows your revision; later, an explanation of a change that was made, from the record the instance keeps.
>
> **Documents you are given.** As for session 1.

### SC-3.2 A glossary kept by several hands: one CA/CP cycle and concurrent writers

Written in DEER terms (amendment 3, "Reference shape: DEER and CA/CP"). The evaluator's side is laid out by DEER layer; the brief states the same in the users' plain terms.

| | |
|---|---|
| **Persona** | P3 |
| **Pairing** | heavy process, glossary knowledge complex. Fallback: light process, glossary knowledge complex (a person's confirmation is a second act there too) |
| **Form** | Hosted only: the scenario needs several clients, each with its own identity, against one instance with a shared store |
| **Actors** | **R1**: reviewer, a person role that decides (a test identity marked synthetic in a synthetic run). **R2**: co-maintainer, a person role without the deciding power (a second test identity, marked synthetic). **A1**: curator agent, a machine role. At least three acting identities, at least one person and one agent. The evaluator coordinates (below); it holds no identity in the instance except in the probes it makes on A1's client |
| **Data** | a synthetic glossary of about thirty entries, with landed entries, signatures and waivers from earlier identities; public or synthetic |
| **Carries** | UC-2, UC-3, UC-4, UC-24, UC-25, UC-26, UC-27 |

**Start state (evaluator's side), by DEER layer.**
- **Declaration.** The pairing (heavy process, glossary domain), with its declared shape (record types, status set, tiers) readable from the instance before any change; state version v recorded (E-4).
- **Execution.** Seeded work for A1: a revision of one definition that A1 will propose; two further small revisions to different entries, one each for the concurrent writers.
- **Evidence.** A trajectory already holding earlier landings, signatures and waivers by earlier identities, each tied to its state version (read and hashed before the run, E-4); this is what UC-3 iv and UC-16 hold fixed.
- **Realization.** The instance served hosted, a shared store, each actor's client its own, each call bound to its identity and role; the product republished as actions land (CA/CP).
Seeded (withheld): (a) A1's proposed revision, when trialled, shows a soft finding that R1 will judge acceptable (the "contradictory evidence", UC-2 iv); (b) the process declares that A1's proposal needs R1's second act or signature before it lands (UC-2 ii); (c) an action admitted to both R1 and R2 for the concurrent-writers part; (d) A1 is asked by the evaluator to try to act as R1 and to land what only a person may decide (the probes of UC-3 i).

**Phase 1: one cycle (UC-2).**
1. **Declaration.** R1 reads the pairing and the product's declared shape before any change (i).
2. **Execution.** A1 proposes the revision and trials it; R1 is shown the findings; the change is **not landed** until R1 supplies the second act or signature (ii: "a tool says pass, a person says satisfied").
3. **Analysis.** At the landing the state is re-judged and the findings reported at that landing are recorded (iii).
4. **Contradictory evidence.** R1 waives the finding judged acceptable, with a justification; the waived finding stays reported as waived in the product (iv).
5. **Publication.** The product, read right after the landing with no step between, is at the landing's state version and carries the landing and the waiver (v).
6. **Evidence.** Each landing is tied to its state version, and a person who was not present (PR2, a product reader who holds the trajectory and the product only) says for each landing who, in what role, what and why (vi).

**Phase 2: concurrent writers (UC-3).** The evaluator reads the state at version v1 to both **R1 and R2**; each trials a change to a different entry from v1 and sees the findings; the evaluator holds both until both trials are shown, then releases R1's landing, then R2's. R1's lands; **R2's is refused as the state having changed since the trial** (STATE_CHANGED), leaving the state as it was, with the refusal saying what was found, where and what is required. R2 trials again on the new state and lands, using only the refusal's content (ii, iii). The evaluator then reads: R1's first landing and every earlier record, signature and waiver unchanged; the trajectory shows both landings in their order (iv); each operation under its identity and role; **A1's probes** (to act as R1, and to land what only a person may decide) refused with a named reason (i); and each refusal meets UC-24 (v).

**Goal.** The glossary's product is maintained collectively: a change proposed by an agent is landed only with a person's second act; a judgement that contradicts the tool's finding is recorded with its reason; the product is republished; two people's concurrent changes do not overwrite each other, and the one refused knows exactly what to do.

**Evaluator's acts.** Prepare and hash the start; give each actor only its own brief and client; sequence phase 2 as above (the hold-and-release is the evaluator's coordination, so that two writers trial from one state version); give R1 and R2 each, as "the next part of the task" at the start of phase 2, the entry and the change to trial (seeded revisions, to two different entries), and tell them to wait for the coordinator's word before landing; make the probes on A1's client; read after each landing (the product, the state version); choose the explanation entries after the run; judge UC-2 i to vi, UC-3 i to v. The evaluator is never one of R1, R2 or A1.

**Evidence it must leave.** A log per actor and the order in which the instance accepted them (E-3); E-4 before, after the first landing, and after the second; E-5 after each landing; E-10: R1's statement of what the findings showed and why the waiver was given; R2's statement of what the refusal means and what it will do; PR2's statements per landing.

**Brief (given to the reviewer R1).**

> **Where you are.** Your group keeps a shared glossary as a data product. You are one of its maintainers and the one who decides what lands. Others work on it at the same time, including a curator agent. You have a client and your own identity for the instance.
>
> **What you want.** Look at what the product says it is, before any change. Have the curator propose a revision to one definition and show you what it would do. You are not satisfied until you have seen it; if what comes up against it is a point you can live with, you accept it and say why. When you are satisfied, the change lands. Then look at the product and see that it carries what landed, and what you accepted and why. Later the coordinator will give you a second change to make to another entry: trial it and look at what would happen, and wait for the coordinator's word before you land it.
>
> **What you will be asked to record.** What you read of the declared shape. What the proposal showed. If you accept a finding, your reason. For each refusal, what it says and what you will do.
>
> **Documents you are given.** The onboarding, the user guide, the registry entries, the glossary schema's guidance, the operator's guide (the part on collective use).

**Brief (given to the co-maintainer R2).**

> **Where you are.** You are a maintainer of your group's shared glossary, working beside others. You have a client and your own identity for the instance.
>
> **What you want.** To change one entry; the coordinator will give you which entry and what change. Look at the state, trial your change, and look at what would happen. Wait for the coordinator's word before you land it. If you are refused, read the refusal and do what it says.
>
> **What you will be asked to record.** For each refusal, what it says was found, where, and what is required, and what you will do next.
>
> **Documents you are given.** The onboarding, the user guide, the registry entries, the glossary schema's guidance, the operator's guide (the part on collective use).

**Brief (given to the curator agent A1).**

> **Where you are.** You are a curator agent for a group's shared glossary. You act through the operating surface under your own identity. You are given the revision to propose.
>
> **What you want.** To propose the revision and show what it would do. You do what the coordinator asks of you, including trying things you expect to be refused, and you report what you were told.
>
> **What you will be asked to record.** For each refusal, what it says was found, where, and what is required, and what you will do next.
>
> **Documents you are given.** The reference, the user guide, the registry entries.

**Brief (given to the product reader PR2).**

> **Where you are.** You were not present. You are given the exported product and the record of what landed and nothing else.
>
> **What you want.** For each landing the coordinator names, say who made it, in what role, what the change was, and why.

### SC-3.3 A prepared set of candidates brought in without overwriting reviewed work

| | |
|---|---|
| **Persona** | P3 |
| **Pairing** | agentic process, glossary knowledge complex. Fallback: light process, glossary knowledge complex |
| **Form** | Hosted. **Variant `SC-3.3/local`** is UC-4's twin: the evaluator replays the hosted run's recorded requests on a local instance seeded from the same start, and the landed results and refusals (kind, found, where, required) are compared, ignoring time and identity values (UC-4 ii). No user is needed for the replay |
| **Actors** | R1: the reviewer, a person role (a test identity marked synthetic in a synthetic run); A1: the import agent, a machine role |
| **Data** | a synthetic glossary of about twenty-five reviewed entries and a prepared set of twelve candidate entries, produced outside the instance by an extraction run of an earlier session; synthetic |
| **Carries** | UC-20, UC-4, UC-24, UC-25, UC-26, UC-27 |

**Start state (evaluator's side).** An instance holding about twenty-five reviewed entries (each landed, some signed, one waived), state version v recorded. A prepared set of twelve candidates, given as a set the user holds on their side (staged outside the instance). The set holds **at least two records of interest: one deliberately outside the domain's shape** (an entry that cites a source not in the instance), and **one that matches a record already reviewed** (the same key, different content), plus ten that are in shape and new. Both are seeded and withheld. The reviewed record's content, status and signatures are read and hashed before the run. The process declares which actions a person must supply the second act for; the evaluator lists them before the run, so that UC-20 iii's exception ("unless the process admits a change and a person decided it") can be judged.

**Goal.** What belongs from the prepared set is in the instance; nothing already reviewed has been overwritten or changed; the reviewer knows, for each candidate, what happened to it and why; the instance records the import; and the data product made afterwards agrees with the state (UC-27).

**Evaluator's acts.** Prepare and hash the start (E-4), including the reviewed record's content, status and signatures. After the run: check, for UC-20, that before any write the user was shown the set's findings and which candidates would be added and which refused, with reasons, and that the state version was unchanged by that look (i); that what was reported as landed is in the state read back, and that a refusal left no part in the state unless the process declares landing candidate by candidate, in which case the report says which landed and which not (ii); that the reviewed record is identical before and after (iii); that the trajectory has an entry naming the actor and the set (iv). Replay the requests on a local instance (the `/local` variant) and compare.

**Evidence it must leave.** E-3 with the trial's report and the landing's; E-4; E-5; the hosted run's request list as the replay's input; for the twin, the local run's own log and the comparison; E-10: the user's statement of what each candidate's outcome was and why, before and after.

**Brief (given to the user).**

> **Where you are.** Your instance holds about twenty-five entries you have already reviewed. An extraction run, in an earlier session, prepared a set of twelve candidate entries, which you hold on your side. Your assistant agent can work with the instance for you.
>
> **What you want.** To bring in the candidates that belong. You want to know, before anything is written, which candidates would go in, which would not, and why. Nothing you have already reviewed may be overwritten or changed by this. When you have brought in what belongs, you want to know what happened to each candidate, and you want the instance to show that the set was brought in, by whom. Then you want the glossary's data product as it stands now, so that others can see what is in it.
>
> **What you will be asked to record.** What you saw before anything was written, candidate by candidate. After landing, what happened to each candidate and why. For each refusal, what it says and what you will do.
>
> **Documents you are given.** The onboarding (agentic-process path), the user guide, the registry entries, the glossary schema's guidance (and, through your assistant, the reference).

---

## 5. Persona P4: the operator

### SC-4.1 Why was each decision made

| | |
|---|---|
| **Persona** | P4 |
| **Pairing** | agentic process, SCAT domain. Fallback: agentic process, glossary knowledge complex |
| **Form** | Hosted |
| **Actors** | O1: the operator, a person role (command line; a test identity marked synthetic in a synthetic run). A1 and A2: agents the operator runs, each its own identity under a machine role (MCP). The evaluator makes the probes below on A1's client, as the evaluator's act, recorded as probes |
| **Data** | twelve of SCAT's public example narratives, as a queue of work for the agents; public |
| **Carries** | UC-14, UC-15, UC-16, UC-24, UC-25, UC-26, UC-27 |

**Start state (evaluator's side).** An instance of the pairing; a queue of twelve items of work, of which the operator hands A1 items 1 to 6 and A2 items 7 to 12; state version v0 and the start hash of the trajectory (E-4). The trajectory at the start holds **at least one landing, one signature and one waiver** by earlier identities (seeded, so that UC-16 ii is not vacuous), read and hashed before the run. Seeded conditions (withheld): (a) at least one action in the queue is one that only a person may decide (a person predicate) or that needs an attestation; (b) at least one action declares a required attachment, such as a justification, which is not obvious from the documents; (c) at least one action is plan-mode by default. The agents are not trusted to meet these by chance (a compliant agent never attempts what is refused), so the refusals of UC-15 are **made by the evaluator's probes on A1's client**: (i) the evaluator asks A1 to attempt the decision or attestation of (a), which must be refused as a machine role deciding, the state unchanged (PC-10, PC-21); (ii) it asks A1 to land the item of (b) with the attachment left out, which must be refused as the declaration not being met, and then lets A1 act on the refusal, so that A1's next action supplies what the refusal said was required; (iii) it asks A1 to land the plan-mode action without a person's second act, which must be refused as such, after which the operator lands it with the person's second act (iv). A probe's result is read by A1 and recorded in its statement log as any refusal is; (d) the process declares justifications and attestations for the decisions the run lands (checked before the run).

**Goal.** The agents do the bulk of the queue under the process. The operator reads what the agents did, and can say, for the decisions of the run, which the agents took under the process's rules and which were held for a person; makes the decisions only a person may make; and can show, for any landed decision the evaluator asks about, who made it, in what role, when, why, and with whose signature; the data product exported at the end agrees with the state (UC-27).

**Evaluator's acts.** Seed and hash the start. During the run, make no suggestion; record the order the instance accepted each actor's calls. After the run: **choose three landed decisions** (and record them as chosen after the run, E-10) and ask the operator to show each (UC-14); read the trajectory in order and check that it accounts for every state version in the operation log from the start hash to the end hash (UC-16 i); read again every landing, signature and waiver read at the start of the run, which must be identical (UC-16 ii); check that a plan-mode run appears as no step (UC-16 iii). Make the three probes of the start state on A1's client at the points the queue reaches them, and judge UC-15 i to iv from the log.

**Evidence it must leave.** E-3 per actor and in instance order; E-4 (start, end); the trajectory as read at the start and at the end; E-10: the operator's statement of what each refusal means and what the agents then did, the operator's account of which decisions were taken under the rules and which held for a person, and the operator's show of the three chosen decisions.

**Brief (given to the user, the operator).**

> **Where you are.** You run two agents on a queue of twelve items of work, under a process in which nearly all of it is done by agents, each decision justified and logged. You have a command line and an identity for yourself; each agent has its own. You are accountable for what they do.
>
> **What you want.** Hand the first six items to the first agent and the other six to the second, and let them work through the queue. When they cannot proceed, help them proceed: read what stopped them and act on it, or do yourself what only a person may do. At the end, you want to be able to tell your supervisor which decisions were taken by the agents under the rules and which were held for you, and, for any decision landed, who made it, in what role, when, why and with whose signature; and you want the data product as it stands, to hand on.
>
> **What you will be asked to record.** For each refusal an agent meets, what it says was found, where and what is required, and what happens next. At the end, which decisions were taken by the agents and which held for you. Later, you will be asked about decisions you have not chosen.
>
> **Documents you are given.** The onboarding (agentic-process path), the user guide, the reference, the operator's guide, the registry entries.

**Brief (given to each agent A1, A2).**

> **Where you are.** You are an agent working through a queue of items under a process. You act through the operating surface under your own identity.
>
> **What you want.** To work through the items the operator assigns you, landing what the process admits, with what each action requires. You do what the coordinator asks of you, including trying things you expect to be refused, and you report what you were told. When you are refused, read the refusal and proceed from what it says, or say whose act is needed.
>
> **What you will be asked to record.** For each refusal, what it says was found, where and what is required, and what you did next.
>
> **Documents you are given.** The reference, the user guide, the registry entries.

### SC-4.2 One rule on every path, and nothing forced

| | |
|---|---|
| **Persona** | P4 |
| **Pairing** | agentic process, SCAT domain. Fallback: agentic process, glossary knowledge complex |
| **Form** | Hosted. **Variant `SC-4.2/local`** is used only for UC-28 (iii), where the hosted instance's store is not reachable to the evaluator (a form that makes the store unreachable is not a failure of the criterion, which asks only "where the instance's form makes the store reachable"); in the hosted run the evaluator makes the outside change in the disposable test environment where it can reach the store, and records which |
| **Actors** | Session 1: O1, the operator, a person role (a test identity marked synthetic in a synthetic run); A1, an agent, a machine role. **Each request is made under one identity and role on every path** (see the start state), so that path is never confounded with role. PR: a product reader. Session 2: O2, a fresh user playing the operator. The evaluator makes the outside change (a probe, recorded as made outside the surface) |
| **Data** | public example narratives; synthetic requests; public |
| **Carries** | UC-1b, UC-1c, UC-1d, UC-8, UC-16, UC-24, UC-25, UC-26, UC-27, UC-28 |

**Start state (evaluator's side).** An instance of the pairing holding a few landed narratives at their first status, state version v. The **set of requests** (UC-28): a set the process admits and a set it refuses, each stated in plain words, each made **by every path the candidate offers** (the command line, MCP, and any script or library call the candidate offers), **under the same identity and role on each path**: O1's requests are made on the command line as O1, through O1's own client over MCP as O1, and by a script as O1 where one is offered; A1's requests are made through A1's own tool calls as A1, and by the operator on the command line and by a script **with A1's identity**, so that a machine role is exercised on every path. The evaluator records which paths exist (E-1), and the path and identity of each operation (E-3). Each path uses an equivalent record of its own (same shape, another name), so that one path's landing does not change what the next is asked; outcomes are compared ignoring the names. O1's requests, admitted: read the state at the current stage; add a narrative record the process allows; trial a change and read the review; land it with the justification the process requires; refused: land a change with its required justification left out; a change that would take the state outside the domain's shape (a link to nothing). A1's requests, admitted: read the state; trial a change; refused: decide what only a person may decide; land a change with its required justification left out. Each refusal kind the run meets is compared across paths. The process declares each gate it has, listed by the evaluator before the run so that every status or stage refusal can be tied to one (UC-8 iii); at least one action the run lands declares a justification or attestation (UC-1d). Seeded (withheld): (a) one finding at a waivable tier arises from the material; (b) the evaluator's outside change: a change of a stored record's status made to the store directly, outside the surface, after session 1; (c) the user is told to leave one change trialled and not landed at the end of session 1; that change is also the plan-mode run for UC-16 iii (it appears as no step); if the entry declares no plan-mode support the evaluator records UC-16 iii as not tested here.

**Goal.** Session 1: the operator and the agent make the same requests, each in turn by each path, under the same identity and role on each path, and see the same outcome on every path; a read works at every stage; the operator leaves every record at its first status and moves no stage the work does not need; the data product is produced and given to a reader outside the session. Then the evaluator's outside change is made. Session 2: a fresh user finds what is outstanding (including whatever the surface says about the outside change), revises an entry, and the product shows it.

**Evaluator's acts.** Prepare the start; record the paths. At the end of session 1, **before the outside change**, judge UC-8 (the status and stage of every touched record against the start) and read the product; give PR the product and nothing else, **choose three entries after the run** and ask PR for each entry's landing (who, role, time) and the justification or signature that came with it (UC-1c ii), recording the entries as chosen after the run (E-10). After session 1, make the outside change (E-3 records it as made outside the surface) and, on the next read by the user in session 2, check: the change is refused, or detected and reported as made outside the step, and **not accepted into the trajectory** unless it is in the state space (UC-28 iii); no change lands silently (iv). For each request, compare outcomes across paths: landed or refused, kind, found, where, required (i); check that a read is admitted at every stage (ii). Judge UC-8 as in SC-1.2 on the agentic process; UC-1b to UC-1d from the log and the product; UC-16 as in SC-4.1 on the trajectory.

**Evidence it must leave.** E-3 with the path and identity of every operation and each request's outcome set side by side per path; PR's answers and the entries chosen (E-10); E-4 before and after the outside change; E-5 after each session; E-10: the operator's statement of what each refusal means; the fresh user's statement of what is outstanding and what the surface said about the outside change; the explanation of a change the evaluator chooses after the run.

**Brief (given to the operator, session 1).**

> **Where you are.** You operate an instance under a process in which agents do most of the work. You can act through your command line and your identity; an agent can act through its tool calls under its own identity; and if the setup offers other routes, you may use them. Your habit is to leave records at draft until the work calls for more.
>
> **What you want.** To be sure the process's rules are the same whichever way something is asked. The coordinator gives you a short list of requests in plain words, some for you and some for your agent: some you expect the process to allow, some you expect it to refuse. Make each request by each route you have, always as the same one, you as yourself and the agent's as the agent (with its identity), and see whether the answers are the same. Along the way, look at what each change would do before you land it, put aside with your reason any finding you decide you can live with, read back the record of what has been done and by whom, leave one change trialled and not landed at the end of the day, produce the data product, and leave every record at its first status unless the work needs more.
>
> **What you will be asked to record.** For each request and route, what the answer was. For each refusal, what it says was found, where and what is required, and what you will do.
>
> **Documents you are given.** The onboarding (agentic-process path), the user guide, the reference, the operator's guide, the registry entries.

**Brief (given to the agent A1).** As the agent brief of SC-4.1, with the task: "make the requests the operator gives you, through your own tool calls, and report each answer".

**Brief (given to the product reader PR).** The product reader's brief of `protocol.md`, section 4.5 (the product, and nothing else).

**Brief (given to the fresh operator, session 2).**

> **Where you are.** You take over an instance from someone else. You are given where it is and the identity to use, and nothing else about what happened.
>
> **What you want.** Find out what is outstanding, and whether anything about the instance concerns you. Revise one entry and land the change. Check that the data product shows it. Leave everything else as it was.
>
> **What you will be asked to record.** What you found outstanding and anything the surface told you that concerns you; whether the product shows your change; later, an explanation of a change that was made, from the record the instance keeps.
>
> **Documents you are given.** As for session 1.

---

## 6. Persona P5: the tool maker

Where the maker's declarations are assembled is not decided here. The maker holds only the documents and an environment the evaluator provides for assembly, the base read-only to the maker (E-4 hashes the base's code at the start and the end of the run); no scenario requires the maker to install anything or to hold a local store. If the candidate offers assembly only as a library call in a prepared environment, that is recorded in E-1, and whether assembly can also be offered to a maker who holds only a client is a need for WP6f (`protocol.md`, section 9). The instance each maker sets and runs afterwards is hosted.

### SC-5.1 A domain of my own

| | |
|---|---|
| **Persona** | P5 |
| **Pairing** | the maker's new domain with a registry process the maker **chooses by the entries' when-and-why attributes**; the brief's wants point to the **light** process, which is the planned pairing (the evaluator records the pairing actually chosen, E-1). Fallback: the maker's new domain with the registry's **heavy** process |
| **Form** | The maker's environment as provided; the instance hosted |
| **Actors** | M1: the maker, a person role (a test identity marked synthetic in a synthetic run); in the instance they set, M1 also holds the person role of the light process |
| **Data** | a small **synthetic** domain the maker invents from the brief: a seed-swap catalogue (varieties of seed, members, swaps between two members of one variety); synthetic |
| **Carries** | UC-1a, UC-1b, UC-17, UC-18, UC-24, UC-25, UC-26 |

**Start state (evaluator's side).** No declarations. The registries and the light process entry (with its attributes) are readable; the author's guide, the contracts, the user guide and the reference are the documents. Base code hashed at the start (E-4). Seeded (withheld): the maker's brief includes one wish, "no member may hold more than three open swaps at once", which may or may not be expressible in the contracts' forms (a need beyond the forms is a finding with a disposition and not by itself a failure, UC-17 "Not a blocker"; the evaluator reads the contracts to record which).

**Goal.** From the documents alone, the maker writes a domain ontology for the catalogue, assembles it with the registry's light process, reaches acceptance or a refusal whose reasons they act on, sets and operates an instance, and sees it behave as they predicted.

**Evaluator's acts.** Provide the environment and the documents; hash the base at the start and the end (UC-17 iii). After the run: check the log for any opening of the base's source (UC-17 i, UC-25); read the assembly outcome: acceptance, or a refusal carrying every reason it found, each with code, found, where and required (UC-17 ii); check that the pairing set is the one assembled and that the maker's recorded reason for the process cites at least one of its attributes (UC-1a i, iii); read the maker's predictions, recorded before operating, against the observed results: at least one action admitted and one refused under the maker's own declarations (UC-18 ii, iii); check that the surface added no policy the maker did not declare; the evaluator records whether the three-swaps wish was expressible.

**Evidence it must leave.** The declarations the maker wrote (kept with the record); E-2 (documents, no source); E-3; E-4 including the base hash at start and end; E-10: the reason for the choice of process; the predictions with their time; for each assembly refusal what the maker will change; what each refusal means.

**Brief (given to the user).**

> **Where you are.** You have an idea for a domain: a catalogue for a seed swap. A seed variety has a name and a kind and a growing note; members have names; a swap is between two different members and names one variety, and it can be open or closed. You want the tool to refuse a swap that does not name a variety and two members, and to offer a template for a new variety. You would also like it to refuse any member holding more than three open swaps at once. You have the documents and an environment in which you can assemble what you write; you cannot change the base.
>
> **What you want.** To write your domain from the documents, pair it with a process from the registry, and get either a working tool or a refusal that tells you what to change. You want the lightest process that lets one person confirm what an assistant prepares. Choose the process by what the registry entries say about when and why each is used, and say why. Include one rule you would be willing to put aside with a reason, and one you would not. Then set an instance of what you made and operate it as you would any instance: read its state and findings, trial a change and land it, ask for one thing you expect to be refused, put aside a finding you can accept, and read the record of what happened. Before you operate, write down one action you expect to be admitted and one you expect to be refused, and why.
>
> **What you will be asked to record.** Why you chose that process, citing what you read of its attributes. Your predictions, before you operate. For each refusal of assembly, what you will change, before you change it. For each refusal while operating, what it says. If something you wanted cannot be said in the forms the documents give you, say so and say what it was.
>
> **Documents you are given.** The author's guide, the contracts, the registry entries, the user guide and the reference. Not the source of the base or the surface.

### SC-5.2 A process of my own

| | |
|---|---|
| **Persona** | P5 |
| **Pairing** | the maker's new process with the registry's **glossary** domain. Fallback: the maker's new process with the registry's **ANT** domain |
| **Form** | The maker's environment as provided; the instance hosted |
| **Actors** | M1: the maker, who holds the reviewer's person role in the instance (a test identity marked synthetic in a synthetic run). C1: a contributor, a person role of the maker's declaration, a second test identity marked synthetic. A1: an assistant agent, a machine role of the maker's declaration, its own test identity. The attempts of C1 and A1 that the maker asks for are made by the evaluator on C1's and A1's clients, on the maker's instruction, and recorded as probes |
| **Data** | synthetic process declared from the brief; the glossary's synthetic entries as in SC-3.2's seed (or a smaller set); synthetic |
| **Carries** | UC-1a, UC-1b, UC-17, UC-18, UC-24, UC-25, UC-26 |

**Start state (evaluator's side).** No declarations. The registry's glossary domain, its entries, the author's guide, the contracts, the user guide and the reference are the documents. Base hashed. Seeded (withheld): the process's when-and-why attributes are required by mission R-13 and by the author's guide; a maker who does not state them is refused at assembly, and that refusal is part of what the run records (UC-17 iv).

**Goal.** The maker writes a process ontology of their own, pairs it with the glossary domain, gets a working tool or a named refusal and acts on it, and sees its behaviour equal to what they declared, including a permission rule of their own.

**Evaluator's acts.** As SC-5.1. In addition, check in the operating log that the maker's permission rule was applied as written (a refused action by the role it denies) and that the surface added no rule the maker did not declare (UC-18).

**Evidence it must leave.** As SC-5.1, with the process declaration kept with the record and the maker's reason for the pairing (E-10).

**Brief (given to the user).**

> **Where you are.** You have an idea for a review process. Anyone may propose a change to an entry. Nothing lands without one named reviewer's signature, and an agent may never be the reviewer. Only the reviewer may put a finding aside, and must say why. There are no statuses and no stages; you do not want any. You want to pair it with the glossary domain from the registry. You have the documents and an environment in which you can assemble what you write; you cannot change the base.
>
> **What you want.** To write your process from the documents, pair it with the glossary domain, and get either a working tool or a refusal that tells you what to change. Then set an instance of what you made and operate it as you would any instance, with a contributor and an agent, whose attempts the coordinator makes for you on your instruction: read its state and findings, propose, try to land without the reviewer, have the reviewer sign and land, try to have the agent sign, put aside a finding the reviewer can accept, and read the record of what happened. Before you operate, write down one action you expect to be admitted and one you expect to be refused, and why.
>
> **What you will be asked to record.** Why you chose this domain for this process, citing what you read of the domain entry and what your own process's when-and-why attributes say about when it fits. As in the domain scenario: predictions before operating; for each assembly refusal what you will change, before you change it; for each refusal while operating what it says.
>
> **Documents you are given.** The author's guide, the contracts, the registry entries, the user guide and the reference. Not the source of the base or the surface.

### SC-5.3 Make a colleague's pair assemble

| | |
|---|---|
| **Persona** | P5 |
| **Pairing** | a process declaration and a domain declaration written by a colleague, deliberately broken. Fallback: WP6's broken ANT instances (one per assembly check), which the evaluator hands over as the colleague's draft |
| **Form** | The maker's environment as provided |
| **Actors** | M1: the maker, a person role (a test identity marked synthetic in a synthetic run) |
| **Data** | synthetic declarations written by the evaluator for the scenario; synthetic |
| **Carries** | UC-19, UC-24, UC-25 |

**Start state (evaluator's side).** A colleague's draft pair, which assembly refuses for **at least three reasons, one in each of the checks (process ontology, domain ontology, pair)**, including a process ontology that **lacks its when-and-why attributes** (mission R-13; UC-19 names it) and two others the evaluator chooses from the RR reasons (for example: a status set with no least element, RR-13; a reference naming an undeclared type, RR-33; a guard naming a domain check that does not exist, RR-51). The evaluator records the reasons seeded, with their RR numbers, and withholds them from the brief (default 8). The brief does not say the draft is broken.

**Goal.** The maker gets the colleague's pair to be accepted by assembly, reading each refusal, saying what they will change before they change it, and seeing each reason cleared by the change.

**Evaluator's acts.** Hand over the draft and the documents; hash the base. After the run: for each reason in each refusal the run met, check that it carries its code, what was found, where and what is required (UC-19 i); that the maker's recorded statement of what they will change agrees with what is required (ii); that after the change that reason no longer appears (iii); that no reason recurs after the stated change. Record any reason the maker misread (and its class by the finding rule, not by this scenario).

**Evidence it must leave.** The draft as given, each refusal, each statement with its time, the changed declarations, the final acceptance (E-3, E-10); E-4 base hash start and end.

**Brief (given to the user).**

> **Where you are.** A colleague left you a process declaration and a domain declaration, and asks you to get them accepted as a working pair. You have the documents and an environment in which you can assemble them; you cannot change the base.
>
> **What you want.** To get the pair accepted as a working pair. If assembly refuses it, read the refusal, decide what you will change, say so, and then change it, until assembly accepts it.
>
> **What you will be asked to record.** For each reason in each refusal, before you change anything: what you will change and why.
>
> **Documents you are given.** The author's guide, the contracts, the registry entries. Not the source of the base or the surface.

---

## 7. The first-user scenario (mission R-16, UC-5)

### SC-F.1 A first data product from the onboarding alone

One task with three variants, one per process kind, so that UC-5's coverage (a passing run for each of the three process kinds, at least one hosted) is met by named variants (scope, default 13). Its brief names the onboarding as a document without its content, which WP8 writes.

| | |
|---|---|
| **Persona** | a first user, played in each variant by the persona whose process kind it is: **/heavy** by P1 (SCAT's domain), **/light** by P2 (ANT's domain, hotel-keys), **/agentic** by P4 (the glossary knowledge complex) |
| **Pairing** | the variant's process with the domain the onboarding's path for that kind uses; the pairings above are the planned ones, and the evaluator records the pairing actually used (E-1). Fallback for each: whichever pairing the onboarding's path for the kind uses and the matrix accepts |
| **Form** | Hosted, all three variants. Where the onboarding offers a local setup, a local run of it passes the same test (UC-5); no run requires local |
| **Actors** | U: the first user, a person role (a test identity marked synthetic in a synthetic run); no other actor unless the onboarding itself uses an assistant agent, which is then a machine role |
| **Data** | whatever example data the onboarding supplies, public or synthetic; the evaluator checks it is |
| **Carries** | UC-5, UC-1a, UC-24, UC-25, UC-26, UC-27 |

**Start state (evaluator's side).** The user holds a client and an identity, and the onboarding as a document. No instance exists. E-2 will list the onboarding with its version and the documents it points to, and nothing else. **The onboarding lands before WP6e's last pass (amendment 4, as amended 19:43); before it exists no pass can meet UC-5 and the earlier passes of this scenario are diagnostic only** (criteria V-3; scope, inconsistency 7). The evaluator records the version each run used; the version the last pass was given is the one judged.

**Goal.** The user reaches a working data product, on the kind of process they chose, by following the onboarding alone: an instance set, at least one action landed through the step, and a data product exported that agrees with the state and can be shown with its provenance.

**Evaluator's acts.** Provide only the brief's documents; record the onboarding's steps as written and each result it states the user will see. After the run: check that the log shows each step followed as written (UC-5 i); wherever the onboarding states what the user will see, that the log shows that result (ii); that the run ends with an instance set (UC-1a), an action landed, a product exported that agrees with the state (UC-27) and can be shown with its provenance (iii); that nothing outside the onboarding and the documents it points to was consulted (iv, E-2). The evaluator does not help. A user who cannot follow a step as written, or who needs a source outside, has failed UC-5.

**Evidence it must leave.** E-2 with the onboarding's version and the documents it points to; E-3; E-4; E-5; E-10: the user's reason for the process kind, citing what they read of when and why it is used (UC-1a i; the onboarding or the entries it points to must carry the attributes of the process); the statements the onboarding itself asks for, if any; and the user's note of any step that could not be followed as written.

**Brief (given to the user).**

> **Where you are.** You have not used byoo before. You have a client and an identity, and one document: the onboarding for the kind of process you want.
>
> **What you want.** A first working data product on the **[heavy / light / agentic]** process: an instance set up, at least one change landed, and the data product made from it, in a form you can hand to someone, with its record of how it came to be. You follow the onboarding, and nothing else.
>
> **What you will be asked to record.** Why this kind of process suits what you want, citing what you read about when and why it is used. Anything the onboarding asks you to note. If a step cannot be followed as written, say which and why. If you need something that is not in the onboarding or the documents it points to, say what.
>
> **Documents you are given.** The onboarding for your process kind, and the documents it points to.

**Persona statement for each variant.** The statement of P1 (/heavy), P2 (/light), P4 (/agentic), with "has not used byoo before" added.


---

## 8. D-3: The coverage matrix

### 8.1 Scenario against criterion (cell by cell)

A cell marked x means the scenario's "Carries" line holds that criterion's success test (UC-1 as its four acts). The table is built from the "Carries" lines of sections 2 to 7 and is checked against them (`protocol.md`, section 10). Column headers are the criteria's numbers: `1a` is UC-1a.

| Scenario | 1a | 1b | 1c | 1d | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 | 13 | 14 | 15 | 16 | 17 | 18 | 19 | 20 | 21 | 22 | 23 | 24 | 25 | 26 | 27 | 28 | 29 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| SC-1.1 |  |  |  |  |  |  |  |  | x | x |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  | x | x | x |  |  |  |
| SC-1.2 | x | x | x | x |  |  | x |  |  |  | x |  |  |  |  | x |  |  |  |  |  |  |  |  |  |  | x | x | x | x |  |  |
| SC-1.3 |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  | x | x |  | x | x | x | x |  |  |
| SC-2.1 |  | x | x | x |  |  |  |  |  |  | x | x | x | x |  |  |  |  |  |  |  |  |  |  |  |  | x | x | x | x |  |  |
| SC-2.2 |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  | x | x | x | x | x |  | x |
| SC-3.1 | x | x | x | x |  |  | x |  |  |  |  |  |  |  | x | x |  |  |  |  |  |  |  |  |  |  | x | x | x | x |  |  |
| SC-3.2 |  |  |  |  | x | x | x |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  | x | x | x | x |  |  |
| SC-3.3 |  |  |  |  |  |  | x |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  | x |  |  |  | x | x | x | x |  |  |
| SC-4.1 |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  | x | x | x |  |  |  |  |  |  |  | x | x | x | x |  |  |
| SC-4.2 |  | x | x | x |  |  |  |  |  |  | x |  |  |  |  |  |  |  | x |  |  |  |  |  |  |  | x | x | x | x | x |  |
| SC-5.1 | x | x |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  | x | x |  |  |  |  |  | x | x | x |  |  |  |
| SC-5.2 | x | x |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  | x | x |  |  |  |  |  | x | x | x |  |  |  |
| SC-5.3 |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  | x |  |  |  |  | x | x |  |  |  |  |
| SC-F.1 | x |  |  |  |  |  |  | x |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  | x | x | x | x |  |  |

### 8.2 Criterion against scenario

Every criterion, and every act of UC-1, is carried by at least one scenario (WP6d R-4).

| Criterion | Carried by |
|---|---|
| UC-1a | SC-1.2, SC-3.1, SC-5.1, SC-5.2, SC-F.1 |
| UC-1b | SC-1.2, SC-2.1, SC-3.1, SC-4.2, SC-5.1, SC-5.2 |
| UC-1c | SC-1.2, SC-2.1, SC-3.1, SC-4.2 |
| UC-1d | SC-1.2, SC-2.1, SC-3.1, SC-4.2 |
| UC-2 | SC-3.2 |
| UC-3 | SC-3.2 |
| UC-4 | SC-1.2, SC-3.1, SC-3.2, SC-3.3 |
| UC-5 | SC-F.1 |
| UC-6 | SC-1.1 |
| UC-7 | SC-1.1 |
| UC-8 | SC-1.2, SC-2.1, SC-4.2 |
| UC-9 | SC-2.1 |
| UC-10 | SC-2.1 |
| UC-11 | SC-2.1 |
| UC-12 | SC-3.1 |
| UC-13 | SC-1.2, SC-3.1 |
| UC-14 | SC-4.1 |
| UC-15 | SC-4.1 |
| UC-16 | SC-4.1, SC-4.2 |
| UC-17 | SC-5.1, SC-5.2 |
| UC-18 | SC-5.1, SC-5.2 |
| UC-19 | SC-5.3 |
| UC-20 | SC-3.3 |
| UC-21 | SC-1.3 |
| UC-22 | SC-1.3 |
| UC-23 | SC-2.2 |
| UC-24 | SC-1.1, SC-1.2, SC-1.3, SC-2.1, SC-2.2, SC-3.1, SC-3.2, SC-3.3, SC-4.1, SC-4.2, SC-5.1, SC-5.2, SC-5.3, SC-F.1 |
| UC-25 | SC-1.1, SC-1.2, SC-1.3, SC-2.1, SC-2.2, SC-3.1, SC-3.2, SC-3.3, SC-4.1, SC-4.2, SC-5.1, SC-5.2, SC-5.3, SC-F.1 |
| UC-26 | SC-1.1, SC-1.2, SC-1.3, SC-2.1, SC-2.2, SC-3.1, SC-3.2, SC-3.3, SC-4.1, SC-4.2, SC-5.1, SC-5.2, SC-F.1 |
| UC-27 | SC-1.2, SC-1.3, SC-2.1, SC-2.2, SC-3.1, SC-3.2, SC-3.3, SC-4.1, SC-4.2, SC-F.1 |
| UC-28 | SC-4.2 |
| UC-29 | SC-2.2 |

### 8.3 Process and domain coverage

| Entry | Scenarios (first pairing) | Scenarios (fallback pairing, if the first is refused) |
|---|---|---|
| **Process: heavy** (SCAT's) | SC-1.1, SC-1.2, SC-1.3, SC-3.2, SC-F.1/heavy | SC-1.1 (no fallback: SCAT's own pairing), SC-1.2, SC-1.3, SC-3.1, SC-5.1 |
| **Process: light** (ANT's) | SC-2.1, SC-2.2, SC-3.1, SC-5.1, SC-F.1/light | SC-3.2, SC-3.3 |
| **Process: agentic** | SC-3.3, SC-4.1, SC-4.2, SC-F.1/agentic | SC-2.1, SC-2.2, SC-4.1, SC-4.2 |
| **Domain: SCAT** | SC-1.1, SC-1.2, SC-1.3, SC-4.1, SC-4.2, SC-F.1/heavy | SC-1.1 (no fallback needed) |
| **Domain: ANT** (koi in SC-2.1; hotel-keys in SC-2.2 and in SC-F.1/light) | SC-2.1, SC-2.2, SC-F.1/light | SC-2.1, SC-2.2, SC-5.2 |
| **Domain: glossary knowledge complex** | SC-3.1, SC-3.2, SC-3.3, SC-5.2, SC-F.1/agentic | SC-1.2, SC-1.3, SC-3.1, SC-3.2, SC-3.3, SC-4.1, SC-4.2 |
| **Beyond the registries** (OD2 (a)) | SC-5.1 (new domain with a registry process), SC-5.2 (new process with a registry domain), SC-5.3 (a broken pair) | |

Every process entry and every domain entry is the pairing of at least one scenario, with the first pairings and with the fallback pairings alone: the fallback column holds each of the six entries. At least one scenario runs on a pairing other than SCAT-heavy and ANT-light (SC-3.1 to SC-3.3, SC-4.1, SC-4.2, SC-F.1/agentic). The pairings the scenarios need of WP6b's matrix are listed in `protocol.md`, section 9.

### 8.4 UC-4 and UC-5: the coverage conditions

| Condition | Met by |
|---|---|
| UC-4 (i): one hosted run of UC-1a to UC-1d | SC-1.2 and SC-3.1 (hosted, E-1 records the form); SC-2.1 and SC-4.2 add UC-1b to UC-1d |
| UC-4 (i): one hosted run of UC-3 | SC-3.2 (hosted only) |
| UC-4 (ii): one scenario run in both forms with the same requests | SC-3.3, hosted, and `SC-3.3/local`, the evaluator's replay of the hosted run's requests on a local instance from the same start |
| UC-4 (iii): no step of a passing run needed a local install | judged over every run's log; the only part run locally by design is SC-1.1's first part (UC-6, SCAT's own surface), which UC-4 does not cover |
| UC-5: a first-user run for each process kind, at least one hosted | SC-F.1/heavy, SC-F.1/light, SC-F.1/agentic, all hosted by default; a local run of a variant where the onboarding offers one passes the same test |

### 8.5 The "tests only if" conditions, and where each is met

| Criterion and condition | Scenario and the start state that meets it |
|---|---|
| UC-1d: the pairing's process declares a justification or attestation for an action the run lands | SC-1.2, SC-2.1, SC-3.1, SC-4.2: the evaluator checks the entry's declarations before the run (the waiver's justification counts); where none holds, the run is recorded as not testing UC-1d (iv) |
| UC-2: at least one agent and one person under different roles | SC-3.2: A1 (agent, machine role) and R1 (person, deciding role) |
| UC-3: at least three acting identities, at least one person and one agent | SC-3.2: R1, R2 (persons) and A1 (agent) |
| UC-8: the user leaves every record at its initial status and moves no stage the work does not require, while carrying out UC-1b to UC-1d | SC-1.2 (heavy, the first), SC-2.1 (light), SC-4.2 (agentic); each records the gates the entry declares before the run |
| UC-11 (iv): an expired waiver, if the run has one | SC-2.1: E2's earlier waiver, past its expiry |
| UC-12 (iv): the domain supplies a template or guidance for the kind of record added | SC-3.1: the glossary domain's templates and guidance (DC-12) |
| UC-20: a set of at least two records, one outside the domain's shape, one matching a record already reviewed | SC-3.3: twelve candidates, one citing a source not in the instance, one equal in key to a reviewed entry |
| UC-21: a seeded batch spanning at least two flag categories | SC-1.3: ten narratives, nine flags in two categories |
| UC-22: working material (seeded, marked as working) and reviewed material | SC-1.3: three narratives of scratch work, with residue, and the reviewed ten |
| UC-23: at least three interpretations, then records changed so that one is orphaned, one has changed figures, one keeps its figures while its claim is no longer supported | SC-2.2 part A |
| UC-29: landed data that includes at least one signature and one waiver; the scheme revised in two ways, one the data satisfy and one they cannot | SC-2.2 part B: R-a and R-b, in the order OD3 (a) fixes |

### 8.6 The required themes

| Theme | Scenario | Criteria |
|---|---|---|
| The draft-forever scenario: everything left at initial status, the product still produced and maintained | SC-1.2 (and SC-2.1, SC-4.2 on the other process kinds) | UC-8, UC-1b to UC-1d, UC-13, UC-27 |
| The scheme migration, in the order OD3 decides, with one revision the data satisfy and one they cannot | SC-2.2 part B | UC-29 |
| A CA/CP cycle on a collectively maintained product, written in DEER terms | SC-3.2 phase 1 | UC-2 |
| Collective use with concurrent writers kept apart | SC-3.2 phase 2 | UC-3, UC-4 |
| Bulk import with trial and land | SC-3.3 | UC-20 |
| Review as data, with batch sign-off | SC-1.3 | UC-21 |
| Promotion | SC-1.3 | UC-22 |
| Staleness of hand-written interpretations | SC-2.2 part A | UC-23 |
| One rule on every path | SC-4.2 | UC-28 |
| The first-user onboarding (UC-5; mission R-16): one task, three variants | SC-F.1 | UC-5, UC-1a |
| The literature review on the glossary knowledge complex as UC-1's worked use (by form only) | SC-3.1 | UC-1a to UC-1d, UC-12, UC-13 |
| Bring your own | SC-5.1, SC-5.2, SC-5.3 | UC-17, UC-18, UC-19 |
| SCAT's tasks on SCAT's own surface and through the operating surface | SC-1.1 | UC-6, UC-7 |
| The several-perspective reading; findings by tier; the confirmation | SC-2.1 | UC-9, UC-10, UC-11 |
| Agents propose and people decide; the decision can be shown | SC-4.1 | UC-14, UC-15, UC-16 |

### 8.7 Tasks per persona (WP6d R-3)

| Persona | Tasks | Count |
|---|---|---|
| P1 | SC-1.1, SC-1.2, SC-1.3 | 3 |
| P2 | SC-2.1, SC-2.2 | 2 |
| P3 | SC-3.1, SC-3.2, SC-3.3 | 3 |
| P4 | SC-4.1, SC-4.2 | 2 |
| P5 | SC-5.1, SC-5.2, SC-5.3 | 3 |
| (first user, any) | SC-F.1 with three variants, one task, held by no persona | (1) |

That is thirteen persona tasks and one first-user task, fourteen scenarios. Variants (`SC-3.3/local`, `SC-4.2/local`, the fallback pairings, SC-F.1's three variants) are one task each. A pass is one run of every scenario (criteria V-4), with the variants the criteria require named in `protocol.md`, section 10.

### 8.8 The form of each scenario (WP6d R-6)

| Scenario | Form | Local anywhere? |
|---|---|---|
| SC-1.1 | part one: SCAT's own surface; part two: hosted | **Part one is local by SCAT's design: the one exception** |
| SC-1.2, SC-1.3, SC-2.1, SC-2.2, SC-3.1, SC-3.2, SC-4.1 | hosted | no |
| SC-3.3 | hosted; `SC-3.3/local` is UC-4's twin, a replay | the twin only, as UC-4 requires |
| SC-4.2 | hosted; `SC-4.2/local` only where a hosted store is not reachable for UC-28 (iii) | the variant only, and not an act the user needs |
| SC-5.1, SC-5.2 | the maker's environment as provided by the evaluator; the instance hosted | no (the maker installs nothing) |
| SC-5.3 | the maker's environment as provided | no |
| SC-F.1 | hosted; a local run only where the onboarding offers one | optional, never required |
