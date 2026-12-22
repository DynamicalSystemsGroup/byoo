# User-testing acceptance criteria (WP6c)

| | |
|---|---|
| **Package** | WP6c, unit U1 (`work-packages/WP6c-scope-of-work.md`, approved with its decisions in `work-packages/WP6c-decisions.md`) |
| **What this is** | The acceptance criteria of user testing (mission G7, D-10, R-14; amendment 2): what "usable" means for each kind of user, how a finding is classed, how a run and a pass are judged, and what a run must leave as evidence. It is WP6c's part of D-10. |
| **Supervisor (accountable)** | mzargham. The ACE holds the gate under the chief engineer's mandate. |
| **Status** | Written by U1, awaiting review (U2) and the ACE's acceptance. Frozen at acceptance: a change needs an amendment to WP6c's accepted record, approved by the ACE, never made during a refinement loop. |
| **Inputs** | `MISSION.md` (G6 to G9, R-3, R-5, R-6, R-14 to R-16); mission amendments 1 to 4; the contracts (`docs/contracts/`: PC-n, DC-n, CC-n, the AX and RR reasons); `docs/architecture/logical.md` (MX-n, ASM-n, IF-n); the chief engineer's end-use directions in `work-packages/MISSION-decisions.md` (19:14, 19:16, 19:19, 19:21, 19:27, 19:29) and the ACE's rulings of 19:43 in `work-packages/WP6c-decisions.md`; the abstract study `notes/inputs/scat-in-practice.md` (cited as "practice study", by its section numbers) |

## 0. How to read this document

**Ids.** Criteria are `UC-n`. The top criterion is `UC-1`, with its four acts `UC-1a` to `UC-1d`. Evidence fields are `E-n`, verdict rules `V-n`, measures `M-n` (section 3). Finding classes are `B-n` (blocking) and `N-n` (non-blocking) (section 2). Items cited as PC, DC, CC, AX, RR are elements of `docs/contracts/`; MX, ASM, IF of `docs/architecture/logical.md`; "mission" and "amendment n" are `MISSION.md` and `work-packages/MISSION-amendment-n.md`.

**The five personas** (amendment 2; their full statements and scenarios are WP6d's):

| | Persona | One line |
|---|---|---|
| P1 | SCAT coder | codes narratives with SCAT; the heavy human process on the SCAT domain |
| P2 | Ethnographer | reads a network with ANT; the light process on the ANT domain. Works through an agent over the MCP surface (ACE's decision of 19:23) |
| P3 | Literature reviewer | organises a literature review on the glossary knowledge complex with a process imposed on it. Works through an agent over the MCP surface |
| P4 | Operator | runs agents under the agentic process and has to show why each decision was made. Uses the command line and the MCP surface |
| P5 | Tool maker | brings their own process or domain ontology: the "bring your own" claim |

A criterion carries a **primary persona** (whose bar it is) or **All** (every persona's bar). "A first user" in UC-5 is any of them, before they have used byoo.

**Surfaces.** Each criterion names the surface it is tested through (the full table is in section 4):

- **operating surface**: the functions amendment 3 states (set, operate, produce and maintain; MCP for agents, command line for people; export with provenance), whatever WP6f designs;
- **base API and documents**: assembly and its refusals (ASM-1, AX-1 to AX-21, the RR reasons), the step (trial and land, PC-30, PC-31), the readers (PC-11), the registry entries with their when-and-why attributes (mission G6, D-9), and the documentation a user of that kind reads;
- **SCAT's own surface**: SCAT's existing tools as a coder meets them (UC-6 only).

**Drafting rules** that bind every criterion:

1. **Hosted is first-class; local is an option, never a requirement** (the chief engineer, 19:19; amendment 3). No criterion assumes a local install, a local folder or a local store. Where a criterion says "the instance", it is an instance wherever it is held. UC-4 tests this directly; section 3 records the form of every run.
2. **No criterion names a tool, command, flag, file layout or export schema** (the surface's design is WP6f's). Criteria name the functions amendment 3 lists and the contracts' own elements.
3. **No criterion names a module, function or file of the code**, built or unbuilt.
4. **No time or speed threshold.** Times are recorded as measures only (section 3, OD3).
5. **Public or synthetic data only.** The private DSG case, any private review content and the private vaults are never used. The literature review of the worked use is followed in its form only (mission-decisions, 19:14).
6. **A success test is pass or fail, decided from the evidence form (section 3) alone**, including the statements it records (E-10), without asking the user and without reading the candidate's code.

---

## 1. D-1: The criteria

### 1.1 Persona against criteria (no empty row)

| Persona | Primary criteria | Also applies |
|---|---|---|
| **P1** SCAT coder | UC-6, UC-7, UC-8, UC-21, UC-22 | UC-1, UC-5, UC-20, UC-24 to UC-29 |
| **P2** Ethnographer | UC-9, UC-10, UC-11, UC-23 | UC-1 to UC-3, UC-5, UC-8, UC-24 to UC-29 |
| **P3** Literature reviewer | UC-12, UC-13, UC-20 (and UC-1 as its worked use) | UC-1 to UC-5, UC-8, UC-21 to UC-23, UC-24 to UC-29 |
| **P4** Operator | UC-14, UC-15, UC-16 | UC-1 to UC-3, UC-5, UC-8, UC-20, UC-24 to UC-29 |
| **P5** Tool maker | UC-17, UC-18, UC-19 | UC-1, UC-4, UC-5, UC-8, UC-24 to UC-27, UC-29 |
| **All** | UC-1, UC-2, UC-3, UC-4, UC-5, UC-24, UC-25, UC-26, UC-27, UC-28, UC-29 | |

Primary criteria per persona: P1 five, P2 four, P3 three, P4 three, P5 three, All eleven. That is twenty-nine criterion ids; UC-1 has four acts, so thirty-two success tests.

### 1.2 The top criterion: real use

**The end use** (the chief engineer, 19:16): "at the end of the day i need to actually use byoo to set processes, then operationalize them to produce and maintain useful data products". Amendment 3 gives the means (G8, D-11, R-15). **UC-1** is that: a person or an agent **sets** a process, **operates** it, **produces** a data product and **maintains** it, through the operating surface. Its **worked use** is the literature review on the glossary knowledge complex, followed in form only: a reviewer organises sources and entries under the glossary schema with a process imposed on top (19:14), which is P3. Each act is a success test of its own; UC-1 passes in a run when all four pass in the same instance. The acts are tested on whichever pairing the scenario names; the scenario must run on a pairing whose process declares at least one justification or attestation for the actions the run lands, or UC-1d's "why" is not tested and the run does not count for UC-1d.

#### UC-1a Set
- **Persona and surface:** All (worked use P3). Operating surface.
- **Statement:** From a goal stated in a sentence, the user chooses a process and a domain by the registries' when-and-why attributes (or brings their own), assembles the pairing, and starts an instance with its store.
- **Success test:** Pass when, in the evidence: (i) the entries the user read include the attributes of the process chosen, and the user's stated reason for the choice cites at least one of them; (ii) assembly ended in acceptance, or in a refusal with named reasons that the user acted on to reach acceptance; (iii) an instance exists whose pairing is the one chosen, and its initial state, stage and findings can be read back (start hash present, E-4). Fail when the user cannot reach an instance, or the instance's pairing is not the one chosen.
- **Rests on:** mission G6, G8; amendment 1 (attributes), amendment 3 (function 1); ASM-1, ASM-3; 19:16 row.

#### UC-1b Operate
- **Persona and surface:** All (worked use P3). Operating surface.
- **Statement:** On the instance the user reads the state and its findings, trials an action, lands it with its attachments, waives a finding, and reads the trajectory, all governed by the process.
- **Success test:** Pass when the operation log shows, in a single instance: (i) a read of state and findings; (ii) a trial whose review artefact was shown (changes, findings, attachments still required) with the state version unchanged by it; (iii) a landing of an action with the attachments its declaration requires; (iv) one action the process refuses, with the refusal read; (v) a waiver of a waivable finding with a justification, the finding still reported and marked waived; (vi) a read of the trajectory in which the landing and the waiver appear with actor, role and time; and (vii) every change of state version in the log follows from a landing in the trajectory (nothing changed state outside the step). Fail on any of (i) to (vii).
- **Rests on:** amendment 3 (function 2); mission R-15; PC-29, PC-30, PC-31, PC-32; MX-1, MX-9.

#### UC-1c Produce
- **Persona and surface:** All (worked use P3). Operating surface.
- **Statement:** The user exports the instance's records as a data product, in a form the instance states, that a reader outside the session can use, with the provenance the trajectory records.
- **Success test:** Pass when (i) a product is exported in a form the instance states; (ii) it is delivered to a reader who has only the product, and that reader, asked about three entries chosen by the evaluator, names for each the landing that made it (who, role, time) and the justification or signature the process attached; (iii) the product states the state version it was exported at, and that version equals the instance's at export (E-5). Fail when the product is absent, unreadable without the session, or any chosen entry cannot be traced.
- **Rests on:** amendment 3 (function 3: "with the provenance that the trajectory records"); mission G8, D-11.

#### UC-1d Maintain
- **Persona and surface:** All (worked use P3). Operating surface.
- **Statement:** The user returns in a fresh session, finds what is outstanding, revises the product, sees it kept current, and recovers from the trajectory why each change was made.
- **Success test:** Pass when (i) a fresh user (a fresh agent with no memory of the earlier session, or the person on another day) reaches the existing instance using only the surface and the documents, and reads what is outstanding (findings, trials not landed); (ii) lands a revision of an existing entry; (iii) the product, read after that landing with no step by the user in between, carries the revision (UC-27); (iv) for every change landed across both sessions, the trajectory gives action, actor, role, time and the justification or attestation the process declared for it, and the evaluator's chosen change can be explained from these alone. Fail when the fresh user cannot find the instance's state, the product is stale after the landing, or the "why" of a landed change that the process required to carry one is absent.
- **Rests on:** amendment 3 (function 3, "kept current as actions land"); MX-9; PC-23, PC-26, PC-32; 19:16 row.

### 1.3 Collective, cycle, reach and first use

#### UC-2 One full CA/CP cycle on a collectively maintained data product
- **Persona and surface:** All (P3 and P4 in practice). Operating surface, hosted form.
- **Statement:** On a data product that several people and agents maintain, one cycle of the shape amendment 3 gives (the DEER layers; continuous analysis and continuous publication) completes: the declared shape, an agent's proposal, the re-judgement at landing, a person's closing act, a person's contradicting judgement recorded with its rationale, the republished product, and the evidence that ties each landing to a state version.
- **Success test:** Pass when one run shows, in order and from the evidence form: (i) **Declaration**: the pairing and the product's declared shape are readable from the instance before any change; (ii) **Execution**: a change proposed by an agent is trialled, its findings shown, and not landed until a person in a deciding role supplies the second act or signature that the process requires (a tool says pass, a person says satisfied); (iii) **Analysis**: at the landing the state is re-judged and the findings reported at that landing are recorded; (iv) **Contradictory evidence**: a finding the person judges acceptable is waived with a justification, and the waived finding is still reported as waived in the product; (v) **Publication**: the product read after the landing, with no step by the user between, is at the landing's state version and carries the landing and the waiver; (vi) **Evidence**: each landing is tied to the state version it produced, and a person who was not present can say for each landing who, in what role, what and why. Fail on any of (i) to (vi), or if the run did not involve at least one agent and one person acting under different roles.
- **Rests on:** amendment 3 ("Reference shape: DEER and CA/CP", and "Revision: hosted and collective"); PC-26, PC-29, PC-30, PC-31; MX-9; WP6c-decisions addition 1.

#### UC-3 Collective use: several writers, one data product
- **Persona and surface:** All. Operating surface, hosted form.
- **Statement:** Several people and agents work on one instance. Each call is made under its own identity and role, concurrent writers are kept apart, and each refusal is understood by the writer who meets it.
- **Success test:** Pass when one run with at least three acting identities (at least one person and one agent) shows: (i) each operation recorded under the identity and role it was made by, and one identity unable to act under another's identity or beyond its role (the attempt refused with a named reason); (ii) two writers who trialled from the same state version: the first lands, the second's landing is refused as the state having changed since the trial (STATE_CHANGED), leaving the state as it was, with the refusal saying what was found, where and what is required; (iii) the second writer then trials again on the new state and lands, using only the refusal's content; (iv) afterwards the first landing, and every earlier record, signature and waiver, is unchanged, and the trajectory shows both landings in their order; (v) UC-24's test holds for each refusal met. Fail on any of (i) to (v), or if one writer's landing overwrote or lost another's.
- **Rests on:** amendment 3 ("Revision: hosted and collective": identity binding, concurrent writers, shared store); PC-31 (STATE_CHANGED), PC-22, PC-25; MX-2; WP6c-decisions addition 2.

#### UC-4 Hosted is first-class; local is an option
- **Persona and surface:** All. Operating surface.
- **Statement:** Every act the criteria require can be done by a user who holds only a client and an identity, against an instance served to them over a remote transport, with no copy of the code, the store or a working folder; and the same acts give the same results when the instance is run locally.
- **Success test:** Pass when (i) at least one run of UC-1a to UC-1d and one run of UC-3 are in hosted form (E-1: the instance is served over a remote transport to clients that do not share its store) and pass; (ii) for one scenario run in both forms with the same requests, the landed results and refusals (kind, found, where, required) are equal, ignoring time and identity values; (iii) no step of any run recorded as passing needed a local install to proceed. Fail when an act is reachable only locally, or the forms differ in results. Whether the hosted form runs on a provider or in a disposable test environment is not decided here: putting a live service on a provider is the chief engineer's act (amendment 3).
- **Rests on:** amendment 3 ("Revision: hosted and collective"; default 3); the chief engineer, 19:19 ("local is always an option but not a requirement"); WP6c-decisions addition 3.

#### UC-5 A first user reaches a working data product by the onboarding alone
- **Persona and surface:** All, as a first user. Operating surface, with the onboarding as a document.
- **Statement:** A user who has not used byoo before, and who is given the onboarding and no other help, reaches a working data product by following it, on the process kind they choose (heavy, light or agentic), set up hosted or locally as the onboarding offers.
- **Success test:** Pass when, in a run whose user is briefed only with a persona, a goal and the onboarding as a document (E-2 lists the onboarding and the documents it points to, and nothing else): (i) the log shows each step of the onboarding as written followed; (ii) wherever the onboarding states what the user will see, the log shows that result (the document's own stated expectations are the checks); (iii) the run ends with an instance set (UC-1a), at least one action landed through the step, and a data product exported that agrees with the state it came from (UC-27) and can be shown with its provenance; (iv) nothing outside the onboarding and the documents it points to was consulted. Fail when a step cannot be followed as written, a stated expectation is not met, or the user needs a source outside. **Coverage:** the criterion is met in a pass only if it has a passing run for each of the three process kinds, and at least one of them was set up in hosted form; where the onboarding offers a local setup, a run of it passes the same test, and no run requires local. The onboarding lands before the refinement loop's last pass, which tests it (amendment 4, as amended by the ACE's ruling of 19:43); the version each run used is recorded (E-2), and the version the last pass was given is the one judged.
- **Rests on:** mission G9, R-16 and amendment 4 ("A first user reaches a working data product by following the onboarding alone"); amendment 2, default 1; mission G8.

### 1.4 P1: the SCAT coder

#### UC-6 SCAT's behaviour, as a coder meets it, is unchanged
- **Persona and surface:** P1. SCAT's own surface, as the coder meets it today. (That surface is local by SCAT's design; this is SCAT's property, not a requirement of byoo, and no other criterion depends on it.)
- **Statement:** A coder doing the tasks they do with SCAT today notices nothing different.
- **Success test:** Pass when, for each task of a set the scenario fixes, the run's operation log on SCAT's own surface gives the same results and the same refusals (kind, found, where, required) as the reference run of the same task on SCAT as it stood at the pinned reference (the regression oracle of the mission's defaults), and the coder needs no new document or step. Fail when any result or refusal differs, or a new step is needed.
- **Rests on:** mission definition of good ("SCAT's users notice nothing"), G3, R-4; OD1 (a) of WP6c-decisions; IF-4.

#### UC-7 The same tasks through the operating surface's heavy-process instance
- **Persona and surface:** P1. Operating surface (the heavy-process instance on the SCAT domain).
- **Statement:** A coder can do the same tasks through the operating surface and meets the same decisions, refusals and sign-offs.
- **Success test:** Pass when the tasks of UC-6 run through the operating surface give, for each task, results and refusals equal in kind, found, where and required to those of UC-6's reference, including that an agent proposing a stage move or an attestation is refused as a machine role deciding (PC-21), and a person landing it. Where a result differs, the difference is recorded as a finding against UC-7. Fail on any unrecorded or unexplained difference.
- **Rests on:** OD1 (a); mission R-15 ("one instance per process kind"); PC-10, PC-21, PC-25.

#### UC-8 Stages and statuses are affordances: work is never blocked for want of progression, unless a gate is declared
- **Persona and surface:** P1 primary; applies to every process kind and so to every persona. Operating surface (tested on each process kind, the heavy process first).
- **Statement:** A process ontology's stages and statuses are affordances that people may use or leave. The tool never forces progression, and never blocks work for want of it, unless the process ontology explicitly declares a gate. A user who leaves everything at draft still produces and maintains the data product.
- **Success test:** A run tests UC-8 when its user leaves every record at its initial status and moves no stage that the work does not require, while carrying out UC-1b to UC-1d on the instance (the steps are WP6d's). Pass when: (i) at the end every record the user touched still reads its initial status, and the run's log shows no landed stage or status change that the user did not choose; (ii) UC-1b, UC-1c and UC-1d pass in the run; (iii) every refusal in the log that is for want of a status or a stage (not admissible in this stage or status, a guard failed, a decider not allowed) cites the declared element of the process ontology that makes it (an admissibility entry, a guard, a coupling), so that each gate met is one the process ontology declares; (iv) the product exported at the end states the statuses and stage as they are (initial), and a reader is not misled by it (UC-13); (v) no prompt or step of the surface or the documents makes progression a precondition of an operation that the process ontology admits at the current stage and status. Fail when work is refused or a step is required for want of progression and no declared element of the process ontology stands behind it, when the surface or the documents push the user to advance a status or stage, or when the product cannot be produced or maintained with everything left at draft. A gate the process ontology declares is not a failure: the test is that every gate the user meets is declared, never that none exists.
- **Rests on:** the chief engineer's correction of 19:29 (the practice finding that no record ever left draft is a success: the tool allowed it and did not force progression); practice study section 1 ("Stages", "Statuses"); mission R-2 (the base holds no policy: only the process ontology declares a gate); PC-3 to PC-6, PC-14, PC-17, PC-25; MX-3.

### 1.5 P2: the ethnographer

#### UC-9 A reading is carried out under the light process, ending in the person's confirmation
- **Persona and surface:** P2. Operating surface, through an agent over MCP.
- **Statement:** The ethnographer has an agent carry out a reading on the ANT domain under the light process: the agent trials it, the ethnographer reviews and confirms it, and it lands.
- **Success test:** Pass when (i) the review artefact was shown to the ethnographer before the state changed (state version unchanged by the trial); (ii) the confirmation is recorded as an act of the ethnographer's own identity in a person role, and an attempt by the agent to confirm is refused as a machine role deciding (PC-21); (iii) the landing follows the confirmation; (iv) the ethnographer needed no programming and nothing beyond the documents their persona is given (E-2). Fail otherwise.
- **Rests on:** mission G4; amendment 1 (the light process); PC-10, PC-21, PC-30; the ACE's decision that P2 operates through an agent over MCP.

#### UC-10 A reading with several perspectives survives
- **Persona and surface:** P2. Operating surface, through an agent over MCP.
- **Statement:** Readings of the same material by different observers stay separate, each attributed to its observer, and none overwrites another.
- **Success test:** Pass when, after two observers' readings of the same material have landed: (i) a read of the state returns both, each with its observer; (ii) an operation on one leaves the other unchanged (read back before and after); (iii) a read asked by observer returns that observer's reading only; (iv) the exported product carries both with their observers. Fail when either is lost, merged, or unattributed.
- **Rests on:** mission R-6, G4; DC-7, DC-8 (scopes and shared identity).

#### UC-11 Findings by tier: a blocking finding is not waived; a waivable one is, with a reason
- **Persona and surface:** P2. Operating surface, through an agent over MCP.
- **Statement:** The ethnographer meets findings at their tiers: one that blocks cannot be waived, and one that surfaces can be waived by a person with a justification that stays in the record.
- **Success test:** Pass when (i) an attempt to waive a finding of a non-waivable tier is refused with the reason (not waivable) and the state unchanged; (ii) a waiver of a waivable finding, made by the person with a justification, lands; (iii) the waived finding is still reported, marked waived, with the justification, in the state report and in the product; (iv) an expired waiver, if the run has one, is treated as none. Fail otherwise.
- **Rests on:** mission G4 (tiered severity; waivers); PC-28, PC-29; CC-10.

### 1.6 P3: the literature reviewer

#### UC-12 A review proceeds under a process on the glossary domain
- **Persona and surface:** P3. Operating surface, through an agent over MCP. (UC-1 is its worked use.)
- **Statement:** The reviewer, through an agent, adds sources and entries, relates them, and sees each addition judged by the domain's shape and the process, with what is incomplete readable and actionable.
- **Success test:** Pass when (i) an addition is trialled and its findings shown before it lands; (ii) an addition that would take the state outside the domain's shape is refused with the introduced findings named (not in the state space), and the state is unchanged; (iii) the reviewer states, from the findings read, what is outstanding, and after acting on it the corresponding finding is no longer in the state read back; (iv) where the domain supplies a template or guidance for the kind of record being added, the surface offers it at the point of use. Fail otherwise.
- **Rests on:** mission G6; amendment 1 (the glossary domain); 19:14 row; DC-12, DC-16; amendment 3.

#### UC-13 A reader can tell what is settled and what is outstanding from the product
- **Persona and surface:** P3. Operating surface.
- **Statement:** A reader who has only the exported product can tell, for each entry, how settled it is (its process status and the findings standing or waived) and where it came from. An entry left at its initial status is reported as such: that is a true statement, not a gap.
- **Success test:** Pass when a reader with only the product, asked about three entries chosen by the evaluator, states for each its status, any standing or waived findings, and its origin (who, role, when), and the statements equal a read of the instance at the exported version. Fail when any statement cannot be made from the product or differs from the instance.
- **Rests on:** amendment 3 (function 3); PC-1 (X_P); UC-8 (statuses are used or left); practice study section 5 item 7.

### 1.7 P4: the operator

#### UC-14 Each landed decision can be shown with its actor, role, justification and signature
- **Persona and surface:** P4. Operating surface (MCP for the agents the operator runs; the command line for the operator).
- **Statement:** The operator, asked why any decision was made, can show who made it, in what role, when, on what justification, and the signature where the action required one.
- **Success test:** Pass when, for three landed decisions chosen by the evaluator after the run, the operator shows from the trajectory the actor, role and time, the justification where the action declares one, and the signature where it declares an attestation; and each is present wherever the process required it. Fail when any item the process required is absent or any item shown differs from the trajectory.
- **Rests on:** PC-23, PC-26, PC-32; MX-9; amendment 2 (P4).

#### UC-15 Agents propose and people decide, and an agent can act on its refusal
- **Persona and surface:** P4. Operating surface (MCP for agents).
- **Statement:** Agents work under machine roles. What a machine role may not decide is refused with a named reason, and the agent, or the operator, can proceed from the reason alone.
- **Success test:** Pass when (i) an agent's attempt to decide a person predicate or supply an attestation is refused with the kind for a machine role deciding (PC-10, PC-21), state unchanged; (ii) an agent's action that carries a missing required attachment is refused as the declaration not being met, and the agent's next action supplies what the refusal said was required; (iii) a plan-mode action by default is not landed without a person's second act, and an attempt is refused as such; (iv) the person then lands. Fail otherwise.
- **Rests on:** PC-10, PC-21, PC-25, PC-30, PC-32; amendment 2 (P4).

#### UC-16 The trajectory is legible and append-only
- **Persona and surface:** P4. Operating surface.
- **Statement:** The operator can read back the trajectory in order, and what was landed, signed or waived is never edited or removed.
- **Success test:** Pass when (i) the trajectory read in order accounts for every state version in the operation log, from the start hash to the end hash; (ii) every landing, signature and waiver read at the start of the run is, at the end, identical when read again; (iii) a plan-mode run appears as no step. Fail when a state version has no landing, or any earlier item differs.
- **Rests on:** MX-9; PC-26, PC-29, PC-30.

### 1.8 P5: the tool maker

#### UC-17 From the documentation and contracts alone, a tool maker reaches a tool or a named refusal, with no edit to the base
- **Persona and surface:** P5. Base API and documents.
- **Statement:** From the documentation and the contracts alone (the author's guide, where amendment 4 provides one), a person writes a process ontology and a domain ontology, assembles them, and gets a tool or a refusal whose reasons are named.
- **Success test:** Pass when (i) the two declarations were written from the documents listed in E-2 and nothing else (no source code of the base or the surface); (ii) assembly ended in acceptance or in a refusal that carries every reason it found, by code (ASM-3); (iii) the base's code is the same at the start and at the end of the run (E-4: base hash); (iv) the process ontology states its when-and-why attributes, or assembly refused it for lacking them (mission R-13). Fail when the maker had to read internals, or edited the base, or no outcome was reached.
- **Not a blocker:** if what the maker wanted is not expressible in the contracts' forms, the need is a finding with a disposition (candidate or amendment); it is not by itself a failure of this criterion (WP6c-decisions; risk 5 of the scope).
- **Rests on:** mission R-3, R-5, R-13; amendment 2 (P5); ASM-1 to ASM-3; amendment 4 (author's guide).

#### UC-18 The result is set and operated through the surface, and behaves as the maker declared
- **Persona and surface:** P5. Base API and documents to write; then the operating surface to set and run.
- **Statement:** The accepted pairing can be set and operated through the operating surface, and its behaviour matches what the maker declared, including a permission rule the maker wrote.
- **Success test:** Pass when (i) UC-1a and UC-1b hold for the maker's pairing; (ii) before operating, the maker recorded a prediction for at least one action admitted and one refused under their own declarations; (iii) the observed results equal the predictions. Fail when a prediction differs from what was observed, or the surface adds a policy the maker did not declare.
- **Rests on:** mission R-2, R-3; amendment 3 (G8; R-15); IF-4.

#### UC-19 A refusal of assembly teaches what to change
- **Persona and surface:** P5. Base API and documents.
- **Statement:** For each reason an assembly refuses, the maker can say what to change from the refusal and the documents, and the change clears that reason.
- **Success test:** Pass when, for each reason in each refusal the run meets (including a process ontology lacking its when-and-why attributes), (i) it carries its code, what was found, where and what is required; (ii) the maker's recorded statement of what they will change agrees with what is required; (iii) after the change, that reason no longer appears. Fail when a reason lacks any part, or the statement disagrees, or the reason recurs after the stated change.
- **Rests on:** mission R-3, R-13; ASM-2, ASM-3; the RR reasons; MX-7.

### 1.9 Criteria from the study of SCAT in practice

These rest on `notes/inputs/scat-in-practice.md`. Its section 5 implications for the surface are WP6f's and are not designed here; the criteria say only what a user must be able to do and how it is judged. Where the candidate cannot meet one, WP6e dispositions the finding (a candidate or an amendment), and the criterion does not change during a loop. UC-8, above, and UC-29, below, are also from this study.

#### UC-20 Bulk import: check before writing, and reviewed work is never overwritten
- **Persona and surface:** P3 primary (also P1, P4). Operating surface.
- **Statement:** A person or an agent brings a set of candidate records prepared outside the instance into it as one act, with the check made before anything is written and the work already reviewed protected.
- **Success test:** A run tests UC-20 only if its set has at least two records, one deliberately outside the domain's shape and one matching a record already reviewed. Pass when (i) before any write the user is shown the set's findings and which candidates would be added and which refused, with reasons, and the state version is unchanged by the trial; (ii) what is reported as landed is in the state read back, and a refusal leaves no part of the set in the state, unless the process declares landing candidate by candidate, in which case the report says which landed and which did not; (iii) the reviewed record's content, status and signatures are identical before and after, unless the process admits a change and a person decided it; (iv) the import leaves a trajectory entry naming the actor and the set. Fail otherwise.
- **Rests on:** practice study sections 1 ("Large vault": extraction into staged files, review sheets), 3, 4, 5 item 1; PC-30, PC-31, DC-16.

#### UC-21 Review as data, and sign-off by batch
- **Persona and surface:** P1 primary (also P3). Operating surface.
- **Statement:** A reviewer reviews a batch through a list of flags, each with a category and a before and after, kept as data of the instance and out of the product's content, and signs off the batch in one act that names it.
- **Success test:** A run tests UC-21 only if its seeded batch spans at least two flag categories. Pass when (i) the flags can be read as a list, each with category, record, before and after; (ii) the flags are retained as data of the instance, and the exported product holds none of them (no flag text, confidence tag or working note in its content); (iii) one act of a person signs off the batch, and the trajectory shows one signature naming the batch, the person and the role, covering every item in it and none outside; (iv) the same act by a machine role is refused (PC-21); (v) a per-item status is required only where the process declares one (UC-8). Fail otherwise.
- **Rests on:** practice study sections 1 ("Review and signing"), 3 ("process residue"), 5 item 7; PC-21, PC-26.

#### UC-22 Promotion from working material to the deliverable
- **Persona and surface:** P1 primary (also P3). Operating surface.
- **Statement:** A user can keep working material apart from the deliverable and promote the reviewed part, with the promotion checked before it lands, working material refused, and the final act a person's.
- **Success test:** A run tests UC-22 only if its scenario holds working material (seeded, marked as working) and reviewed material, however the pairing separates them. Pass when (i) a trial of the promotion shows what would enter the deliverable, the findings it would have and what it refuses, with the deliverable unchanged by the trial; (ii) the working material and seeded residue are refused or left out, with a reason; (iii) at landing the deliverable is re-judged and the findings reported equal a fresh read after; (iv) the landing needs a person's act, and an agent's attempt to complete it is refused; (v) the product after promotion is current (UC-27). Fail otherwise.
- **Rests on:** practice study sections 3 ("Scratch was kept apart"), 5 item 3; PC-30, PC-31.

#### UC-23 Hand-written interpretations do not go stale unseen
- **Persona and surface:** P2 primary (also P3). Operating surface.
- **Statement:** Where a product holds hand-written interpretations (readings, summaries) tied to the records they read, the user can list those that have drifted from, or lost, their ground before presenting them as current.
- **Success test:** A run tests UC-23 only if it seeds at least three interpretations, then changes the records they rest on so that one is orphaned (its ground removed), one has changed figures, and one keeps its figures while its claim is no longer supported. Pass when the surface, asked, lists each of the three as drifted or orphaned, and the product does not present any of them as current. Fail when any is presented as current or missed.
- **Rests on:** practice study sections 3 ("Interpretive prose drifted"), 5 item 6; amendment 3 (function 3).
- **Note for the triager:** the means are WP6f's. All three cases stay. Whatever the candidate cannot do is a finding with a disposition (a fix, a candidate or an amendment), not a reason to drop a case (the ACE's ruling of 19:43).

#### UC-29 Maintaining includes changing the scheme and migrating the data without loss
- **Persona and surface:** All (P1, P2 and P3 in practice, whose data outlive their scheme). Operating surface. It follows UC-23 here because it rests on the same study; it is a part of what UC-1d calls maintaining.
- **Statement:** Maintaining a data product includes revising the pairing's scheme and migrating the existing data to the revised scheme without loss, with a snapshot taken first and a report of what changed.
- **Success test:** A run tests UC-29 only if its instance holds landed data that includes at least one signature and one waiver, and its scenario revises the scheme in two ways: one the existing data satisfies, and one it cannot satisfy as it stands (WP6d decides the revisions). Pass when: (i) before anything changes, the user is shown what the revision would do to the existing data (the records it would change, the findings the data would have under the revised scheme, what it would refuse), with the state version unchanged by that look; (ii) a snapshot of the instance exists before the migration lands, and reading it gives the pre-migration state version; (iii) the user can return to the snapshot, and the state read back then equals the pre-migration state; (iv) the migration lands whole or is refused, and every record, signature and waiver that existed before is, after it, either unchanged, or changed as the report says, or held with a named reason: none is unaccounted for; (v) the report of what changed is readable by a person and names the revision, the pairing version before and after, and each record changed with its before and after; (vi) the trajectory records the migration as a landing with actor, role and justification, and the instance states the pairing version it was made under and the one it now has; (vii) the data product afterwards agrees with the state (UC-27). Fail when a revision is applied with no snapshot before it, when any earlier item is lost or altered and not reported, when data the revised scheme cannot hold is dropped instead of held and named, when the scheme changes by a path outside the step (UC-28), or when the product is stale after it.
- **Rests on:** practice study sections 3 ("The scheme changed under the data", three times), 4 (scheme tests and migrations; snapshot and revert), 5 item 2; AC-10 (`docs/d1-commonality-variability.md`; deferred in `docs/contracts/domain-contract.md`, now a user-side bar by the ACE's ruling of 19:43); PC-26, PC-29, PC-31; MX-8.
- **A need, not a design:** the means (how a pairing is versioned, how the store records the version, what migrating is, how a snapshot is held) are WP6b's and WP6f's. Where the candidate cannot meet this criterion, that is a finding with a disposition, and the criterion does not change during a loop.

### 1.10 Cross-cutting criteria (every persona, every pairing)

#### UC-24 A refusal is understood from its named reason
- **Persona and surface:** All. Both surfaces, whichever the run used.
- **Statement:** Every refusal says what was found, where and what is required, under a named kind, and the user can act on it or say whose act is needed.
- **Success test:** Pass when, for every refusal in the run (the process side's kinds, the domain side's not-in-state-space, STATE_CHANGED, and the assembly reasons), (i) the refusal carries the kind or code, what was found, where and what is required; (ii) the user's recorded statement of what the refusal means agrees with those parts; (iii) the user's next action follows what is required, or names the role that must act. Fail when a refusal lacks a part, or the user misreads it and acts on the misreading.
- **Rests on:** PC-25, PC-31, DC-16; MX-7; ASM-2; mission R-3.

#### UC-25 The documentation suffices without internals
- **Persona and surface:** All. Both surfaces.
- **Statement:** The user completes the scenario having read only the documents a user of their kind is given.
- **Success test:** Pass when the documents read (E-2) are all within the set the scenario gives that persona, and the scenario's goal is reached. Fail when the log shows the user opening, or needing, the source of the base or the surface, test files, or the contents of an ontology beyond the documents.
- **Rests on:** amendment 2, default 1; amendment 4 (documentation for users, authors and operators).

#### UC-26 No wrong result is shown as right
- **Persona and surface:** All. Both surfaces.
- **Statement:** Every result the surface presents as success is true of the state, and nothing partial is presented as whole.
- **Success test:** Pass when, in the run: (i) every action reported as landed is present in the state read back; (ii) every action reported as refused leaves the state version unchanged; (iii) the findings reported at a landing equal a fresh read of the findings; (iv) a trial's changes equal the landing's when the state did not change in between; (v) an operation that fails reports itself as failed and leaves no part applied. Fail on any discrepancy.
- **Rests on:** PC-30, PC-31; DC-16; MX-4, MX-5.

#### UC-27 The data product agrees with the state and trajectory it came from
- **Persona and surface:** All. Both surfaces.
- **Statement:** The exported product equals the records of the state at the version it states, with the provenance of the trajectory, and is current after every landing.
- **Success test:** Pass when (i) the product's stated state version equals the instance's at the time of the read; (ii) its entries equal a fresh read of the records at that version; (iii) its provenance entries equal the trajectory's. Fail when any differs, or the product states a version earlier than the latest landing.
- **Rests on:** amendment 3 (function 3); mission G8.

#### UC-28 One rule on every path
- **Persona and surface:** All (P1, P4 and P5 in practice). Both surfaces.
- **Statement:** The process's rules hold on every path by which the state can change: the MCP surface, the command line, a script or library call, and any change made to stored content outside the surface. Where a path cannot be gated, the change is detected and reported, or the path is stated to be advisory.
- **Success test:** Pass when, for a set of requests the process admits and a set it refuses (every refusal kind the run meets), (i) each path gives the same outcome in landed or refused, kind, found, where and required; (ii) a read is admitted at every stage (PC-16); (iii) a change made outside the surface to stored content, where the instance's form makes the store reachable, is refused, or detected at the next read and reported as made outside the step, and is not accepted into the trajectory unless it is in the state space (MX-8); (iv) no change lands silently. Fail when one path admits what another refuses, or an outside change is accepted unreported. (The rule each path applies is the process ontology's; UC-8 holds that no path adds a gate the process ontology does not declare.)
- **Rests on:** mission R-15; IF-4 ("a front-end gates nothing"); MX-1, MX-8; practice study sections 3 ("Stage gating was bypassed"), 5 item 8; the records-store decision (`MISSION-decisions.md`, D-6: a check flags a status hand edit with no record).

---

## 2. D-2: The finding rule

A **finding** (user testing) is a place where a user got stuck, misread, or met a failure or surprise, recorded against a criterion. It is not a domain *finding* (a failing constraint of the domain, `glossary.yaml`).

**How a finding is tied to a criterion.** Each finding is recorded with: the run it came from; the evidence entries it rests on (E-3 numbers); the **one** criterion it is recorded against, being the criterion whose pass condition it makes fail; if none fails, the criterion whose statement it concerns; if two remain, the lower id, with the others cross-referenced; if the finding touches no criterion at all (a request, for example), it is recorded against **none**, which allows only N-4 and N-6, and it is listed as an input to the recommended future-work record (mission D-13); its class; the class rule that fired (B-n or N-n); and, later, its disposition (a fix inside an approved scope, a candidate for a later package, or an amendment: amendment 2). A disposition never changes a finding's class.

**The rule.** Try the specific blocking rules before the general ones, in this order: B-3, B-4, B-5, B-6, B-7, B-8, then B-2, then B-1. The first that holds makes the finding **blocking** and is the rule recorded as having fired (the examples in the table are the cases of their own rule, which holds first for them). If none holds, try N-1 to N-5 in order; the first that holds makes it **non-blocking**. If none of the B or N rules holds, the finding is **N-6**, non-blocking. If the evidence does not let the triager decide between a B rule and an N rule, the finding is classed blocking provisionally, with the missing evidence named, and goes to the ACE at the next triage.

| Class | Rule | Example |
|---|---|---|
| **B-1** | The user cannot reach the scenario's goal through the named surface. Hosting is first-class (the ACE's ruling of 19:43): a hosted run that cannot reach its goal is blocking, including when no hosted instance exists yet for the run to reach. That a live service on a provider is the chief engineer's act does not make this N-4, since a disposable test environment suffices for a hosted run (UC-4) | An agent over MCP cannot land any action on the light process because no way to supply the confirmation exists; or a hosted instance cannot be reached by a client that shares no store with it |
| **B-2** | (a) A wrong or silently incomplete result, or a stale data product, that the surface presents as right or current: the test is what the surface presents, whether or not the user notices it or corrects it, so a product the user must refresh to make it current is blocking; (b) a refusal that lacks any of what was found, where or required, whether or not the user recovers from it by the documents | (a) The product shows an entry a landing had removed, and the user notices and re-exports; (b) a refusal says "not allowed" and nothing more, and the agent works out the fix from the guide |
| **B-3** | The user needs internals beyond what their persona reads | The ethnographer's agent has to read the code to learn how to supply a confirmation |
| **B-4** | A "bring your own" pair that is within the contracts' forms needs a change to the base | A maker's process ontology, using only declared forms, is accepted only after an edit to the base |
| **B-5** | An action loses or alters data outside the step's refusal rules | Two concurrent landings and the second silently replaces the first; or an import overwrites a reviewed record |
| **B-6** | An operation, route or path bypasses the process's rules (mission R-15) | The command line lands an action that the MCP surface refuses for the same role and stage |
| **B-7** | An act the criteria require is reachable only locally, or an identity can act as another or beyond its role | A first data product can be made only on a local install |
| **B-8** | Progression is forced, or work is blocked for want of it, by something the process ontology does not declare (UC-8) | The surface refuses to export a product until some record has been moved off its initial status, though no admissibility entry, guard or coupling says so |
| **N-1** | Friction the user recovered from using the documents their persona is given | The user first tries the wrong order of two steps, then finds the right one in the guide |
| **N-2** | A misreading the user corrects unaided before any state depends on it | The user takes a trial for a landing, reads the state, sees nothing changed, and trials again |
| **N-3** | Wording, naming, layout or presentation | A heading in the review artefact is unclear but its content is complete |
| **N-4** | A request for what the amendments leave out: a graphical interface, a published package or performance work (hosting is not on this list: it is first-class, see B-1 and B-7); or a need beyond the contracts' forms for a bring-your-own pair (a finding with a disposition, by itself not a blocker) | The ethnographer asks for a graphical view of the network; a maker wants a constraint kind the contracts do not list |
| **N-5** | A convenience that is missing, where the goal is reached through another admitted route without internals | A command that exists on one route and not the other, with the same result available on both |
| **N-6** | Anything else: no B rule and no N-1 to N-5 rule holds, and no success test is affected | A hosted call fails on a transient network fault, the agent retries, it lands and no state depends on the first attempt |

A trend in the measures (section 3) is never a finding by itself. A gate that the process ontology declares, and that a user meets and finds inconvenient, is not B-8: it is N-1, N-2 or N-3 according to the rule, or N-4 if the user asks for a different process.

---

## 3. D-3: Measures, verdict rules and the evidence form

### 3.1 The measures (OD3: pass or fail, measures recorded with no thresholds)

Each success test is pass or fail. Every run also records the measures below. They carry **no threshold**, no measure is part of any criterion, and the verdict never reads them. The ACE reads them for trend, across passes, for the same scenario, in the pass summary.

| Id | Measure |
|---|---|
| M-1 | Operations taken, by kind (reads, trials, landings, refusals) |
| M-2 | Documents consulted: how many, and which |
| M-3 | Refusals met, by kind, and how many were recovered from unaided |
| M-4 | Elapsed time per success test and per run |
| M-5 | Times the user stopped and could not proceed |
| M-6 | Findings, by class and criterion |

### 3.2 The verdict rules

- **V-1 A run passes a criterion** when its success test passes and no blocking finding stands against it in that run. A blocking finding stands from its recording to the end of its pass, whatever its disposition. The class of a finding matters only when the test passes: a failing success test fails the criterion in that run whatever the class of the findings beside it, and a non-blocking finding beside a failing test is recorded and classed but does not change the verdict.
- **V-2 A criterion is met in a pass** when every run in that pass that tests it passes it, and at least one such run exists. A criterion with a coverage condition (UC-4, UC-5) needs its coverage as well.
- **V-3 A pass meets the criteria** when every criterion is met and every finding of the pass has a disposition (mission R-14).
- **V-4 The stopping rule.** Refinement stops at the first pass that meets the criteria. Only **synthetic** passes count (OD2 (a)). A pass is one run of every scenario by fresh synthetic users. If three passes do not converge, the ACE brings the criteria and the findings to the chief engineer (amendment 2).
- **V-5 A real-user run** (the chief engineer's first, or any person's) uses the same form. It is recorded as evidence for his milestone acceptance. It neither counts toward nor against V-2 or V-3. Its findings are classed by section 2, carry dispositions by the same triage, and go to him with the milestone.
- **V-6 Criteria are frozen** at acceptance. A change needs an amendment to WP6c's accepted record, approved by the ACE.

### 3.3 The evidence form (the same for synthetic and real users)

Every run leaves at least the following. A reviewer, or a later real user, must be able to decide every verdict from it alone. No field may hold private content.

| Id | Field |
|---|---|
| E-1 | **Identity of the run**: persona and scenario (each with its version); the pairing (process entry, domain entry, versions, at the start and at the end of the run); the surface used and the **form** of the instance (hosted or local, recorded, never assumed); the pass number; the person or the agent, with whether it was synthetic or real |
| E-2 | **What the user read**: each document, with its version (the onboarding included, where used). Nothing else is read |
| E-3 | **The operation log**: in order, each operation with the acting identity and role, the path used, the request, the result or refusal (kind, found, where, required), the time, the status and stage of the records it touched as read back, and for a landing the state version it produced. For a run with several actors, a log per actor and the order in which the instance accepted them |
| E-4 | **Hashes** of state and trajectory at the start and at the end, and of each snapshot taken (with its state version); for runs in which the maker writes ontologies, of the base's code at the start and at the end |
| E-5 | **The exported product** where the scenario produces one, with the state version it states |
| E-6 | **Findings**: each with its criterion, its class and the rule that fired, and the E-3 entries it rests on; its disposition is added at triage |
| E-7 | **Verdict per success test**: pass or fail, with the evidence entries it rests on |
| E-8 | **The measures** M-1 to M-6 |
| E-9 | **A statement that no private content was used**: the data are public or synthetic |
| E-10 | **Recorded statements**: each statement made by the user, a product reader or the evaluator that a success test compares (a stated reason for a choice, an answer about an entry, a prediction made before operating, what a refusal means, what is outstanding), with who made it and when; the entries the evaluator chose, recorded as chosen after the run; and the start of a fresh session, with what the fresh user was given (nothing carried over) |

---

## 4. D-4: Surfaces and hand-offs

### 4.1 The surface of each criterion

The approved table's reading is kept; no criterion was moved. The ACE's decisions apply: P2 and P3 operate through an agent over MCP; the command line is the tool maker's and the operator's; "needs a graphical interface" is non-blocking.

| Criterion | Tested through |
|---|---|
| UC-1a to UC-1d | operating surface |
| UC-2, UC-3 | operating surface, hosted form |
| UC-4 | operating surface, hosted and local forms |
| UC-5 | operating surface, with the onboarding as a document |
| UC-6 | SCAT's own surface |
| UC-7 | operating surface (the heavy-process instance) |
| UC-8 | operating surface, on each process kind (the heavy process first) |
| UC-9, UC-10, UC-11 | operating surface, through an agent over MCP |
| UC-12, UC-13 | operating surface (UC-12 through an agent over MCP) |
| UC-14, UC-15, UC-16 | operating surface (MCP for agents; command line for the operator) |
| UC-17, UC-19 | base API and documents |
| UC-18 | base API and documents to write; operating surface to set and run |
| UC-20 to UC-23, UC-29 | operating surface |
| UC-24 to UC-28 | both, on whichever surface the run used (UC-28 on every path) |

### 4.2 Hand-offs

| To | Receives | Decides (and WP6c does not) |
|---|---|---|
| **WP6d** (the tests) | The criteria with ids, persona tags and surfaces; the coverage duty (each criterion tested by at least one scenario, mission R-14; every process and every domain at least once; the coverage conditions of UC-4 and UC-5; the "tests only if" conditions of UC-8, UC-20 to UC-23 and UC-29); the finding rule; the evidence form; the need for a scenario in DEER terms (UC-2) and for one in which a user leaves everything at draft (UC-8); the abstract patterns of the practice study (not the private vaults) as a source of scenarios, through the ACE | Which tasks and their steps, which pairing each runs on, the data, the full persona statements, the protocol real users follow, which runs are hosted beyond what UC-3 to UC-5 require |
| **WP6e** (refinement) | The verdict rules (V-1 to V-6) as the loop's stopping test; the blocking rule triage starts from; the measures, to be read for trend; the first-user scenario of mission R-16, which the last pass runs on the onboarding WP8 has landed | Dispositions, fixes, the pass count; the call to the chief engineer after three passes that do not converge |
| **WP6f** (the operating surface) | The criteria marked "operating surface" as the user-side bar its design is tested against, without any design request; the practice study's section 5 needs that bear on it (bulk import with trial and land, snapshot and restore, one deletable built output, default exports, staleness tracking, review as data, gating on every path, a privacy gate on generated text, a run report, one vocabulary), of which UC-20 to UC-23, UC-28 and UC-29 state only the user-side bar, and UC-8 states that the surface adds no gate of its own | Everything of the design: operations layer, tools, commands, names, export forms and layout, the MCP dependency, the hosting platform, the shared store, the identity provider |
| **WP8** (onboarding, documentation, release readiness; amendment 4) | UC-5 (a first user reaches a working data product by the onboarding alone), UC-25 (documentation suffices), UC-17 and UC-19 (the author's guide must carry a tool maker from contracts to a tool or a named refusal), UC-3 and UC-4 (what the operator's guide must let a person do) | The onboarding itself, the user guide, the generated reference, the author's guide, the operator's guide, release readiness and the future-work record; none is written or designed here. The onboarding lands before WP6e's last pass, which tests it; WP8 finishes after WP6e, documenting the surface as user testing left it (amendment 4, as amended 19:43) |
| **WP6b** (registries, the glossary domain, the agentic process) | UC-8 (a process ontology's stages and statuses are affordances; any gate is declared by the entry); UC-29 and the need below | Whether and how any entry's declarations change |

**Need for WP6b and WP6f: pairing versioning and migration.** The practice study found that the scheme changed three times under the data (section 3) and implies a store that records its pairing's version, and a migrate operation that takes a snapshot first and reports what changed (section 5 item 2). That is AC-10 (ontology change as a governed action, deferred in `docs/contracts/domain-contract.md`). By the ACE's ruling of 19:43 it is a criterion, UC-29, which states only the user-side bar. How a pairing is versioned, where the store records it, what migrating is and how a snapshot is held are WP6b's (the registry entries carry versions) and WP6f's to decide. Neither is designed here.

---

## 5. Sources and confidentiality

- Nothing in this file is drawn from a private repository, private review content or the private vaults. The practice study is cited by its public, abstract sections only. The literature review appears by its form only (a reviewer, the glossary schema, a process imposed on top).
- The mission's items and the contracts' elements are cited as the repository states them.
