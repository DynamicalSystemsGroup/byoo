# The protocol: how a run is made, recorded, and run by a real person (WP6d)

| | |
|---|---|
| **Package** | WP6d, unit U1 (`work-packages/WP6d-scope-of-work.md`, approved with its decisions in `work-packages/WP6d-decisions.md`) |
| **What this is** | D-4 and D-5 of WP6d: the roles in a run, how a brief is made and a synthetic user kept fresh, how a multi-actor run is coordinated, the run record template, the protocol for real users (the chief engineer first), the hand-off to WP6e, and the needs the scenarios raise for other packages. It is WP6d's part of mission D-10. |
| **Supervisor (accountable)** | mzargham. The ACE holds the gate under the chief engineer's mandate. |
| **Status** | Written by U1, awaiting review (U2) and the ACE's acceptance. Frozen at acceptance: a change needs an amendment to WP6d's accepted record, approved by the ACE, never made during a refinement loop (scope, default 7). |
| **Read with** | `docs/user-testing/criteria.md` (the criteria, the finding rule, the verdict rules `V-n`, the evidence form `E-n`, the measures `M-n`), `docs/user-testing/personas.md`, `docs/user-testing/scenarios.md` |

## 1. Purpose and reading

A run is one scenario worked by one or more actors on one pairing and form. This document fixes what every run has in common, so that a synthetic run and a real person's run leave the same record and are judged by the same rules (criteria 3.3: "the same for synthetic and real users"; amendment 2: "the protocol is written so that real people, the chief engineer first, can run the same scenarios").

It decides nothing that belongs to another package. It changes no success test, class, verdict rule or evidence field of the criteria (V-6); it names no tool, command, export schema, platform, store or identity provider (those are WP6f's); and it does not decide what WP6e binds or fixes (section 8). Ids follow `scenarios.md`: `SC-k.n` scenarios, `UC-n` criteria, `E-n` evidence fields, `M-n` measures, `V-n` verdict rules, `B-n` and `N-n` finding classes.

## 2. Roles in a run

| Role | Who holds it | What they do | What they never do |
|---|---|---|---|
| **User** | In a synthetic run, a synthetic user: a fresh agent briefed as in section 4. In a real run, a real person | Does the scenario's task from the brief; keeps the statement log (section 6.3) | Sees the evaluator's side, the criteria's checks, the seeded conditions or the code; judges, classes or dispositions anything |
| **Assistant agent** | In P2's, P3's and P4's scenarios, the agent the person directs; in a real run, the person's own assistant. A fresh agent in a synthetic run | Acts on the operating surface under a machine role; proposes and records | Decides a person predicate or supplies an attestation (PC-21); acts under a person's identity |
| **Actor** | Every identity a scenario lists (the user, a second person, an agent, a fresh user in session 2) | Acts under its own identity and role, with its own client and its own brief | Acts under another's identity or beyond its role |
| **Evaluator** | An agent (synthetic runs) or a person (real runs), **never the user** and never another actor of the run, except in the probes a scenario states (made on a named actor's client and recorded as probes) | Prepares the start; coordinates the actors by the scenario's holds, releases and probes only; chooses, after the run, the entries a success test leaves to the evaluator (E-10); gives the product to the product reader; judges each success test from the run record alone; lists the findings | Helps with how; hints; reads the user's mind (a verdict is decided from the record, drafting rule 6); classes a finding in the user's place |
| **Product reader** | A person or a fresh agent given only the exported product (and, where a scenario says so, the trajectory it carries) | Answers the evaluator's questions about entries chosen after the run (UC-1c, UC-13), or about each landing (UC-2 vi) | Sees the session, the instance, or anything else |
| **Fresh user** | A fresh agent with no memory of the earlier session, or the person on another day (UC-1d) | Begins session 2 from only what E-10 records of the end of session 1: where the instance is, the identity to use, the persona's documents | Receives any statement, note or transcript of session 1 |
| **Observer** | In a real run only, optional: a person who is not the participant, who writes down what the participant says | Records statements as spoken; confirms them with the participant | Helps with how; judges |
| **Triager** | WP6e (the ACE at the milestone). Not a role in the run | Classes each finding by criteria section 2, decides ties, adds dispositions | Is the user |

The evaluator is never the user (WP6d R-10). In a synthetic run the evaluator's findings and judgements are checked, in the pass summary, by the triager, never by the agent that played the user.

## 3. Identities, and a person's act in a synthetic run

Every operation on the instance is made under an identity bound to a role (amendment 3, "identity binding"). Each identity in a run is one of three classes, recorded in E-1's identity table and carried by every entry of E-3 that it acts in:

| Class | Meaning |
|---|---|
| **real person** | an actual person who has consented (section 7), acting in a person role |
| **synthetic person** | a **test identity marked synthetic**, held by a synthetic user playing a person, acting in a person role |
| **machine** | an agent, acting under a machine role |

**Rules (ACE, 20:39, addition 1).**
1. In a synthetic run a person's act (a confirmation, a signature, a waiver's justification, a decision, "a person says satisfied") is made under a **test identity marked synthetic**, held by a synthetic user. A machine identity never makes it (PC-21).
2. A synthetic person's act **never counts as a real person's acceptance**: not as the chief engineer's, not as the ACE's, not as a participant's. It counts only for the success tests of its own run (V-4: only synthetic passes decide the stopping rule), which is what WP6c's OD2 intended.
3. The run record shows which it was: E-1 lists each identity with its class, and the class travels with every operation of E-3. A run that cannot show, for every person-role act, whether it was a synthetic or a real person's, is not a valid run record.
4. Test identities exist in the disposable test environment WP6e provides. They are never reused for a real person, and a real person's identity is never used in a synthetic run.
5. In a real run the person-role acts are the real person's own, made on their own identity through their own client, never through the assistant agent.

## 4. Briefs and freshness

### 4.1 What a brief is

The brief of a run is, for each actor, exactly:
1. the **persona statement** of the persona the actor plays (`personas.md`, section 2), word for word, for an actor that is a person or plays one (the user, a second person, a fresh user). A **machine actor** (an assistant agent, A1, A2, a sweep or import agent) has no persona statement: its scenario brief is its whole brief. A **product reader** receives only the product reader's brief (section 4.5);
2. the scenario's **Brief** block for that actor (`scenarios.md`);
3. the **standing part** of every brief (section 4.2);
4. the **documents by kind** the scenario names, which WP6e supplies in the versions it records in E-2.

Nothing else: no evaluator's side of the scenario, no criterion, success test or verdict rule, no seeded condition, no entry the evaluator will choose, no code or code internals, and no name of a tool, command or file beyond what the documents themselves carry. A user is given what that kind of user would read: the documents, the registry entries and the public surface (amendment 2, default 1). The brief tells the user which statements they will be asked to record (E-10); it does not tell them what is judged.

### 4.2 The standing part of every brief (verbatim)

> You work only from this brief and the documents you are given. Do not look for, open or ask for the source code, the test files, or any document that is not on your list; if you find you need one, say so and stop.
>
> Keep a statement log as you go. Record each statement this brief asks you to record, with the time and in your own words. Also, each time you are refused, record before you act: what the refusal says was found, where, and what is required, in your own words, and what you will do next or whose act is needed.
>
> Record each document you open. If you cannot proceed, say "I cannot proceed" and say why; that ends that part. When you believe you have reached your goal, say so. Your coordinator will not help you with how. They may tell you the next part of the task, or ask you to wait.

### 4.3 Freshness

- Every pass uses **fresh agents** (amendment 2, default 2): a new agent for every actor of every run, with no memory, notes or transcript of an earlier pass or of any other run, and no agent that has seen a scenario's evaluator's side. No agent plays two roles in one run.
- The **evaluator** of a pass is also fresh, so that what one pass learnt of a user's difficulties is not carried into the next briefs. (Briefs are frozen text, so nothing is lost by it.)
- A **product reader** is given only the product (section 2); a **fresh user** only what E-10 records of the end of the earlier session (nothing carried over); neither may be the agent that played an actor of the earlier session.
- A real person's earlier sessions cannot be erased; the record states, for a real participant, which earlier runs of the same scenario they have made (E-1).

### 4.4 What a user may ask

The evaluator answers no question about how. It may say "read your documents", give the next part of the task as the scenario's brief states it, or ask the user to wait. Each question and each stop is recorded (M-5), and a question that could only be answered from outside the persona's documents is evidence for the triager (UC-25, UC-5).

### 4.5 The product reader's brief (verbatim, used wherever a scenario has a product reader and gives no brief of its own)

> **Where you are.** You were not present. You are given an exported data product and nothing else.
>
> **What you want.** For each entry the coordinator names, say what its status is, whether any findings stand against it or have been put aside, and where it came from: who, in what role, when; and the justification or signature that came with the landing.
>
> **What you will be asked to record.** Your answer for each entry named, in your own words.

## 5. Making a run

### 5.1 Before the run

1. **Bind** (WP6e's act, section 8): the entries and versions of the pairing, the form, the seed instance built from the scenario's start state, the test identities, the disposable test environment, the document versions. Record them in E-1 and E-2, and the start hashes in E-4.
2. **Check the start state's conditions.** Each "tests only if" condition of the criteria (scenarios, section 8.5) is checked against the seed before the run and recorded as met. A condition not met makes the run a run that does **not test** that criterion; it is never recorded as a pass of it.
3. **Check the data** are public or synthetic (E-9). A real person's run is on the scenario's data only (section 7.4).
4. **Make the briefs** (section 4) and start fresh agents (section 4.3).

### 5.2 During the run

- The users work; the evaluator coordinates only through the holds, releases and probes the scenario states, and makes no suggestion.
- The instance's own records give E-3 where it keeps them (operations, identities, roles, results and refusals, state versions, the trajectory). Where the instance does not keep a field (the path used, the request as made, the refusal's words as the user saw them), each client's transcript supplies it. The user does not write the operation log; the evaluator assembles it.
- The user keeps the **statement log** (section 6.3) and the list of documents opened. In a real run an observer may write the statements as spoken and confirm them with the participant.

### 5.3 After the run

1. The evaluator **chooses** the entries a success test leaves to the evaluator (UC-1c, UC-13, UC-14, UC-1d iv) and records them in E-10 **as chosen after the run, with the time**.
2. The product reader is given the product and asked about the chosen entries; the fresh user begins session 2 from what E-10 records.
3. The evaluator judges each carried success test, pass or fail, from the run record alone (E-7), with the entries it rests on. It never asks a user for something that is not in the record.
4. The evaluator lists every place where a user got stuck, misread, or met a failure or surprise, with the E-3 entries it rests on and the criterion it appears to concern (E-6). The **triager** classes it by criteria section 2 and adds the disposition later.

### 5.4 Multi-actor runs and sessions

- **One brief and one client per actor.** Each actor is a fresh agent (or the real person), with its own identity and role. The log is kept **per actor**, and the order in which the instance accepted the actors' calls is recorded (E-3).
- **The evaluator's coordination** is limited to the scenario's statements (for example, "hold until both trials are shown"). Each coordination step is recorded as an evaluator's act, never as a user's.
- **Two writers trialling from one state version (UC-3).** The recipe SC-3.2 phase 2 follows: (a) the evaluator has the instance's state read at version v by both writers; (b) each trials its own change from v and is shown the findings; (c) the evaluator waits until both trial reports are in, and records that both were made from v; (d) it releases the first writer's landing and waits for its result; (e) it releases the second writer's landing, which must be refused as the state having changed since the trial (STATE_CHANGED); (f) the second writer reads the refusal, trials again on the new state and lands, using only what the refusal said; (g) the evaluator reads the first landing and every earlier record, signature and waiver and finds them unchanged. The recipe states a coordination, not an operation.
- **A person's act and an agent's** (UC-2, UC-7, UC-9, UC-15, UC-21, UC-22): the person-role act is made by a person-role identity (a synthetic person in a synthetic run, section 3), and the probes that an agent attempt it are made on the agent's own client and recorded as the evaluator's probes.
- **Two sessions (UC-1d).** At the end of session 1 the evaluator records what the fresh user will be given: where the instance is, the identity to use, and the persona's documents. Session 2 begins with a fresh user and the second brief of the scenario.

### 5.5 Ending a run

A run ends when the user says the goal is reached, or says "I cannot proceed" (M-5; the stop and the reason are recorded), or when the evaluator ends it because a pass's practical budget is spent (recorded as a stop with its reason). No criterion has a time threshold (criteria drafting rule 4) and no run is failed for the time it took: M-4 is a measure only.

## 6. The run record

### 6.1 Who fills each field

One form, the same for synthetic and real users (criteria 3.3). Every verdict must be decidable from it alone, and no field may hold private content.

| Field | Content | Filled by | From |
|---|---|---|---|
| **E-1** Identity of the run | persona and scenario with versions (the commit of `personas.md` and `scenarios.md`); the pairing (process entry, domain entry, versions at the start and at the end); the surface used; the **form** (hosted or local), recorded and never assumed; the pass number; the **identity table**: each identity with its kind, role and class (real person, synthetic person, machine), and, for a real run, the participant's relation to the persona and their earlier runs of the scenario | Evaluator | WP6e's binding; the instance's own records for the pairing versions and the form |
| **E-2** What the user read | each document, with its version (the onboarding included where used); nothing else | User (the list of documents opened, in the statement log); evaluator (versions; cross-check with access records where the setup keeps them) | the brief's document list; the user's log |
| **E-3** The operation log | in order, per actor, each operation with the acting identity and role, the path, the request, the result or refusal (kind, found, where, required), the time, the status and stage of the records it touched as read back, and, for a landing, the state version it produced; for several actors, the order the instance accepted them; evaluator's coordination steps and probes marked as such | Evaluator | the instance's own records; each client's transcript for what the instance does not keep |
| **E-4** Hashes | state and trajectory at the start and the end, and of each snapshot with its state version; for runs in which a maker writes ontologies, of the base's code at the start and the end | Evaluator | the instance; the maker's environment |
| **E-5** The exported product | the product(s) the scenario produces, with the state version each states | Evaluator | the export, as the user made it |
| **E-6** Findings | each: the criterion it is recorded against, the E-3 entries it rests on, the user's own words where they described it; the class and the rule that fired, and later the disposition | Evaluator lists; **triager** classes and dispositions | the log, the statements |
| **E-7** Verdict per success test | pass or fail, with the entries it rests on, for each success test the scenario carries; a test whose "only if" condition was not met is recorded "not tested" | Evaluator | the run record only |
| **E-8** The measures | M-1 operations taken by kind; M-2 documents consulted; M-3 refusals met by kind and how many recovered from unaided; M-4 elapsed time per success test and per run; M-5 times the user stopped and could not proceed; M-6 findings by class and criterion (after triage) | Evaluator | E-3 and E-10 (M-4 from E-3's times; M-5 from the stops) |
| **E-9** No private content | a statement that no private content was used and the data are public or synthetic, naming the data source (the scenario's); for a real participant, their confirmation of it | Evaluator; participant confirms (real runs) | the start check (5.1) |
| **E-10** Recorded statements | each statement a success test compares: a stated reason for a choice, an answer about an entry, a prediction made before operating, what a refusal means, what is outstanding, an explanation of a change; with who made it and when; **the entries the evaluator chose, recorded as chosen after the run**; the start of each fresh session with what the fresh user was given | User (the statement log); product reader (answers); evaluator (chosen entries, with time) | the statement logs; the evaluator's record |

The measures carry no threshold and are never read by a verdict (criteria 3.1).

### 6.2 The template

A run's record is one document with these headings, filled as in 6.1. Where a field is not recorded (an ordinary-use run, section 7.9), it says "not recorded", and the success tests it would have decided are "not tested".

```text
RUN RECORD
E-1  Run: persona <Pk>, scenario <SC-k.n>[/variant] (versions <commits>), pass <n>, date <date>
     Pairing: process <entry, version at start / at end>; domain <entry, version at start / at end>
     Surface <named by function: operating surface / SCAT's own surface / base API and documents>
     Form <hosted | local> (as recorded by the instance)   Real or synthetic run <...>
     Identities: <id | kind | role | class: real person / synthetic person / machine | client>
     (real run) Participant's relation to the persona <...>; earlier runs of this scenario <...>; consent <section 7.3, verbatim with time>
E-2  Documents read (with versions): <list>   (nothing else)
E-3  Operation log, per actor, and instance acceptance order:
     <actor> | <n> | <time> | <identity, role> | <path> | <request> | <result or refusal: kind, found, where, required> | <records touched: status, stage> | <state version produced>
     Evaluator's coordination and probes: <marked>
E-4  Hashes: state <start> <end>; trajectory <start> <end>; snapshots <hash, state version>; base code <start> <end> (maker runs)
E-5  Exported product(s): <reference>, states state version <v>
E-6  Findings: <id | criterion | E-3 entries | user's words | class and rule (triager) | disposition (triager, later)>
E-7  Verdicts, one row per carried success test:
     UC-<n> (<part>) | pass / fail / not tested | evidence entries | note
E-8  Measures: M-1 <...> M-2 <...> M-3 <...> M-4 <...> M-5 <...> M-6 <...>
E-9  No private content used: <statement>; data source <scenario data>; (real run) participant confirms <...>
E-10 Statements: <id | time | by (identity or role) | kind | text>
     Entries chosen by the evaluator after the run: <entries, time chosen>
     Fresh session start: <time; what the fresh user was given; nothing carried over>
```

### 6.3 The statement log

The user's statement log is a list of entries, each with the time, the author's identity or role, the kind and the user's own words. The kinds the scenarios ask for are: a reason for a choice (UC-1a); what a preview or review showed before anything changed (UC-9, UC-12, UC-20, UC-22, UC-29); a prediction made before operating (UC-18); what a refusal means and what will be done or whose act is needed (UC-24, UC-19); what is outstanding (UC-1d, UC-12); which interpretations have drifted and why (UC-23); an answer about a chosen entry (UC-1c, UC-13, UC-14); an explanation of a change (UC-1d, UC-14); what the user will change after an assembly refusal (UC-19). The list says what is kept, never what is judged.

### 6.4 One form for every run

The synthetic run, the real person's scripted run and the chief engineer's ordinary use (section 7.9) leave the same record. What differs is who fills a field and which fields the setting can supply (section 7.9). No field is added or removed for a real person, except the consent entry of E-1.

## 7. The protocol for real users

### 7.1 Who may run

The chief engineer first, and then any person he invites, named by him in the run's record. A real run is made on the scenarios as written, by the same rules as a synthetic run except as this section says. The ACE or the evaluator arranges the session; no one is asked to run a scenario who has not been invited by him.

### 7.2 How they are briefed

With the same brief as a synthetic user (section 4.1), and the participant statement of section 7.3. The persona statement is given as the persona of the run: the participant works as that persona would, as themselves, and E-1 records their own relation to it. They are not told the evaluator's side, the criteria's checks or the seeded conditions.

### 7.3 Consent, and the right to stop and to withdraw

Before the run the participant is given this statement, and their reply is recorded verbatim, with the time, in E-1:

> This run will be recorded. What is recorded is: the operations made on the instance, under your identity; the statements you make; the documents you open; and the data product you make. The data you work on are the scenario's, public or synthetic; you will not be asked for anything of your own. The record, with your statements in it, may be put into the project's public repository, and so be public and be kept in its history. You may stop at any point, without giving a reason, and what has been recorded up to then can be used only if you say so. You may withdraw the run: until the record has been put into the repository it is not put there; afterwards it is removed from the current record and does not count as evidence at your word, but the repository keeps its history, and copies of a public repository (clones and forks) cannot be recalled whatever is done to the history here; a person who wants the history rewritten asks the chief engineer, who decides. Your findings (where you got stuck, misread, or were surprised) are recorded in your words; whether a finding is blocking is decided by the triager, not by you, and not as a mark against you.

The record is held by the evaluator until the debrief (section 7.8) and put into the repository only after the participant has read it and agreed.

### 7.4 What data they use (OD4 (a))

The scenario's own public or synthetic data only, so that a real run is comparable with synthetic runs and its record can enter the public repository (criteria E-9). A participant's own data are never used in a scripted run. (The chief engineer's ordinary use, section 7.9, is not a scripted run, and is dealt with there.)

### 7.5 How the operation log and the statements are captured

- **The operation log (E-3)** is the instance's own records, where it keeps them (operations, identities and roles, results and refusals, state versions, the trajectory); the evaluator assembles it. Where the instance does not keep a field, the participant's client transcript supplies it. The participant is not asked to write the log.
- **The statements (E-10)** are kept by the participant in a statement log as they go, or written by an observer as spoken and confirmed with the participant. No means of recording is named here and none is required beyond that.
- **The documents read (E-2)** are listed by the participant, and cross-checked where the setup keeps access records.

### 7.6 Classing and disposition are never the user's

A participant describes where they got stuck, misread, or met a failure or surprise, in their own words, at the time or at the debrief. The evaluator writes each as a finding with their words verbatim (E-6). The **triager** classes it by criteria section 2 and adds the disposition by the same triage as for a synthetic run. A participant who says "this blocked me" has said what they felt; the class is decided by the rule, whatever they said.

### 7.7 How a real run counts

As criteria V-5 says: a real-user run is recorded in the same form, as **evidence for the chief engineer's milestone acceptance**. It **neither counts toward nor against V-2 or V-3** (criteria met in a pass; a pass meets the criteria), and only synthetic passes decide the stopping rule (V-4). Its findings are classed by section 2, carry dispositions by the same triage, and go to him with the milestone. A real person's person-role acts in it are real acts (section 3); their record is evidence of what a real person did, and never a substitute for a synthetic pass.

### 7.8 After the run

The evaluator and the participant read the record together. The participant may strike a statement attributed to them, but not change another's, may correct a misreading of their words, and says whether the record may go into the repository. If not, the run is withdrawn (section 7.3). The record is then put in the repository, in the form of section 6, with E-9's statement.

### 7.9 The chief engineer's own use

When no packages remain he starts using byoo (amendment 4: "when we hit 0 remaining i start trying to use the tool"). His ordinary use counts as real-user runs under the protocol, and **no session ritual is imposed on him** (ACE, 20:39, addition 2): no brief, no scenario to follow, no statement log, no observer, no fresh agent, no time or place. He works as he works.

The record is made **afterwards, from the instance's own records and his findings**:
1. **What is recorded.** A **recorder** (the ACE, or an agent acting as the evaluator, never the participant) takes a stretch of his use (a day, or a run of landings, stated in E-1) and fills the run record of section 6 from the instance's own records: the operation log with identities, roles, paths, requests, results and refusals, times and state versions (E-3); the trajectory and the hashes (E-4); the products exported (E-5); the pairing, its versions and the form (E-1); the person-role acts as real acts (section 3).
2. **His findings.** Whenever he chooses, in chat or in a note, he tells the ACE a place where he got stuck, misread, or met a failure or surprise. The recorder writes each as a finding in his words and the time he said it (E-6). He is never asked to restate one in a form, and never asked to say it at a set time.
3. **What cannot be recorded is not invented.** E-2 (what he read), E-10 (statements) and the measures are filled only as far as the instance's records and his own words give them. A field that cannot be filled says "not recorded", and a success test it would have decided is "not tested" for this run, never failed. There is no brief, so there is no check that he followed a scenario; the criteria his use does decide, from the record alone, are the ones the evidence reaches (for example UC-1b to UC-1d on his own instance, UC-27 from the product against the state, UC-16 from the trajectory, UC-4 from the form of the run).
4. **How it counts.** As a real-user run (section 7.7): evidence for the milestone, neither for nor against V-2 or V-3. His findings go to him with the milestone, classed and dispositioned by the triager.
5. **His data.** His ordinary use may be on data of his own (a review he keeps, for instance). The criteria forbid private content in any run record (E-9), and OD4 (a) keeps real runs on public or synthetic data. These two meet here as follows, and the ACE is asked to confirm this reading before the protocol is accepted: where his instance holds content that is not public, the record that enters the repository is **abstracted**: it carries structure and no content (identities and roles, kinds of operation, refusal kinds with their parts stripped of content, state versions, hashes, counts, finding classes, criteria), and his findings are recorded in words that carry no entry's content; the full record is held with the instance, outside the repository. Such a run counts as evidence for the milestone in its abstracted form, as the practice study was brought in. Its verdicts are judged by the recorder from the **full** record, and the repository holds the verdicts and the abstract, not the evidence that decides them, which the record says. That the recorder reads content that is not public is the chief engineer's to allow, and the record states that he allowed it. Where his instance holds only public or synthetic data, the record is full and E-9's statement is made as usual.

## 8. The hand-off to WP6e

**WP6e receives** (scope R-15): the scenarios, frozen at WP6d's acceptance (`scenarios.md`: the evaluator's side and the briefs); the personas (`personas.md`); the start-state specifications (each scenario's "Start state", which WP6d states and does not build, scope default 12); the run record template (section 6); this protocol; the coverage matrix (`scenarios.md`, section 8); the needs of section 9; and the **duty to record, before the first pass, the reference runs on SCAT at its pinned reference** that UC-6 compares against (SC-1.1's six tasks, each result and refusal in the form kind, found, where, required).

**WP6e binds** (and records in E-1 and E-2 of each run; it is not a change to a scenario): the entries and versions of each pairing, and the fallback pairing where the matrix refuses a first one; the versions of every document given to a persona; the seed instances built on the candidate from each start state, with their start hashes (E-4); the test identities, marked synthetic; the disposable test environment, and which runs are hosted on it; the form of each variant.

**WP6e decides** (and WP6d does not): the scheduling of passes; which agents play which roles; triage (the class by the finding rule, the ties, the dispositions); fixes; the pass count; and the call to the chief engineer after three passes that do not converge (amendment 2).

**What does not change.** A scenario, a brief, a persona statement or this protocol is changed only by an amendment to WP6d's accepted record, approved by the ACE, never during a loop (scope default 7). A start state the candidate cannot build is a finding with a disposition, not a reason to alter the scenario. UC-5 (SC-F.1) cannot be met in any pass until WP8's onboarding has landed, which it does before WP6e's last pass (amendment 4, as amended 19:43), so that earlier passes are diagnostic for it (criteria V-3).

## 9. Needs the scenarios raise for other packages

These are needs, never designs (ACE, 20:39, addition 3). They are stated as what a user must be able to do. A dry-run read may add to them (`WP6d-review.md`).

| For | Need | Raised by | Source |
|---|---|---|---|
| WP6f | keep a **snapshot** of an instance as it stands, read it for the state version it holds, and come back to it, with the return itself recorded and the trajectory kept append-only | SC-2.2 part B (UC-29 ii, iii; UC-16) | practice study section 5, items 2 and 3 |
| WP6f | **see which hand-written interpretations have drifted** from, or lost, their ground, before presenting them as current; a product that does not present them as current | SC-2.2 part A (UC-23) | practice study section 5, item 6 |
| WP6f | **bring a prepared set in** with the check made before anything is written, which candidates would go in and which not and why, and reviewed work never overwritten | SC-3.3 (UC-20) | practice study section 5, item 1 |
| WP6f | hold **review flags as data of the instance**, readable as a list with category, record, before and after, kept out of the product; **sign off a batch** in one act that names it | SC-1.3 (UC-21) | practice study section 5, item 7 |
| WP6f, WP6b | keep **working material apart from the deliverable** and **promote** the reviewed part with a trial first, refusing working material, the final act a person's | SC-1.3 (UC-22) | practice study section 5, item 3 |
| WP6f | one rule on **every path** by which state changes (command line, MCP, a script or library call if offered, a change outside the surface detected and reported) | SC-4.2 (UC-28) | practice study section 5, item 8 |
| WP6f | where a maker's declarations are **assembled** when the maker holds only a client and an identity; whether assembly is offered over the surface (UC-17 and UC-19 are tested on the base's public API and documents, a maker's environment being the evaluator's to provide until then) | SC-5.1 to SC-5.3 (UC-17, UC-19) | WP6c review, section 4 observation |
| WP6f | a person's own acts (confirming, signing, waiving, deciding) on the person's own identity while an assistant agent acts in a machine role, in the same instance | SC-2.1, SC-3.2 (UC-9, UC-2) | amendment 3, identity binding |
| WP6b, WP6f | **pairing versioning and migration** (the store states the pairing version it was made under and the one it has; migrating is a landing with actor, role and justification, with a report of each record changed) | SC-2.2 part B (UC-29 iv to vi) | criteria 4.2, the need for WP6b and WP6f |
| WP6b | the **pairings the scenarios need**: heavy with SCAT; light with ANT (koi, hotel-keys); light, heavy and agentic each with the glossary knowledge complex; agentic with SCAT; and any pairing the onboarding's three paths use; each assembled or refused with a named reason, so that the fallbacks of the scenarios apply | all | amendment 1; scope default 5 |
| WP6b | that each process entry declares a justification or an attestation for at least one action a scenario lands (UC-1d), and states its when-and-why attributes in a form a user can read (UC-1a) | SC-1.2, SC-2.1, SC-3.1, SC-4.2 | criteria 1.2; mission R-13 |
| WP6b, WP6f | that the ANT pairing and the glossary knowledge complex can **hold hand-written interpretations tied to the records they read**, and the glossary domain templates and guidance for the kinds of record a reviewer adds | SC-2.2, SC-3.1 (UC-23, UC-12 iv) | amendment 1; DC-12 |
| WP6f | making the same request under **one identity and role on every path** (command line, MCP, script or library call), so that paths can be compared without role confounding | SC-4.2 (UC-28 i) | WP6c review (UC-28); WP6d dry-run read |
| WP8 | an onboarding that states what the user will see at each step (UC-5 ii) and carries, or points to, the when-and-why attributes of the process kind so that the user's reason for the choice can cite them (UC-1a i) | SC-F.1 | criteria UC-5, UC-1a |
| WP6e | keep synthetic agent users out of the repository and test files (UC-25), by the sandbox it binds | all | criteria UC-25 |
| WP8 | an onboarding for each process kind, an author's guide, and an operator's guide with a part on collective use, in the versions WP6e records | SC-F.1, SC-5.x, SC-3.2, SC-4.x | amendment 4 |

## 10. A pass, and the checks on this record

**A pass** (criteria V-4) is one run of every scenario by fresh synthetic users, with these variants: SC-3.3 and its local twin `SC-3.3/local` (UC-4 ii); SC-F.1/heavy, /light and /agentic (UC-5); `SC-4.2/local` where the hosted instance's store is not reachable for UC-28 (iii); a fallback pairing's variant only where the matrix refuses the first pairing. A local run of an SC-F.1 variant is optional, where the onboarding offers one.

**Checks the reviewer repeats on this record** (WP6d R-4, R-8, R-13, R-16):
- every UC id appears in `scenarios.md`: for each of `1a 1b 1c 1d` and `2` to `29`, a search of `scenarios.md` for `UC-<id>` finds it;
- the matrix of `scenarios.md` section 8.1 equals, cell by cell, the "Carries" lines of sections 2 to 7;
- a search of the three files for source paths, code file names, test directories, qualified code names and option flags returns only contract or mission citations;
- a search of the three files for the names of the private repositories and of the private reviews returns only confidentiality statements.

## 11. Sources and confidentiality

- Nothing in this file, in `personas.md` or in `scenarios.md` is drawn from a private repository, private review content or the private vaults. The practice study is cited by its section numbers only; the literature review appears by its form only; koi's people are not named.
- Data in every run are public or synthetic (E-9). The chief engineer's ordinary use (section 7.9) is the one case where non-public content may be present in an instance, and it enters the repository only abstracted.
