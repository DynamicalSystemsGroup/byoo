# Run record: <SC-k.n>[/variant], pass <n>

The run record of `docs/user-testing/protocol.md` section 6, in its own form: one document per run, saved as
`work-packages/WP6e-runs/pass-<n>/<SC-k.n>[-variant].md` and filled as section 6.1 says. Copy this file, keep
every `## E-n` heading, and replace each `<...>`. `tests/usertest/test_record.py` checks every record in this
folder against the protocol.

- **Before the run** (protocol 5.1, step 1, the binding): E-1, E-2 and E-4 are filled, from the binding. E-2
  lists the documents given; the user's list of documents opened is added after the run.
- **After the run**: E-1 to E-10 are complete. A field the setting cannot supply says `not recorded` (protocol
  7.9), and the success tests it would have decided are `not tested`.
- Every identity of E-1 carries one of the three classes of protocol section 3 (real person, synthetic person,
  machine). Every operation of E-3 carries its identity's class (section 3, rule 3). In a synthetic run every
  person-role act is made under a test identity marked synthetic, class `synthetic person`, and no real
  person's identity appears.
- E-9 states that no private content was used and that the data are public or synthetic, and names the data
  source.

| Field | Name | Filled by | From | When |
|---|---|---|---|---|
| E-1 | Identity of the run | Evaluator | WP6e's binding; the instance's own records for the pairing versions and the form | before the run (the binding); the versions at the end after |
| E-2 | What the user read | User (the list of documents opened, in the statement log); evaluator (versions; cross-check with access records where the setup keeps them) | the brief's document list; the user's log | before the run (the documents given); the documents opened after |
| E-3 | The operation log | Evaluator | the instance's own records; each client's transcript for what the instance does not keep | after the run |
| E-4 | Hashes | Evaluator | the instance; the maker's environment | before the run (the start hashes); the end hashes after |
| E-5 | The exported product | Evaluator | the export, as the user made it | after the run |
| E-6 | Findings | Evaluator lists; **triager** classes and dispositions | the log, the statements | after the run; class and disposition at triage |
| E-7 | Verdict per success test | Evaluator | the run record only | after the run |
| E-8 | The measures | Evaluator | E-3 and E-10 (M-4 from E-3's times; M-5 from the stops) | after the run; M-6 after triage |
| E-9 | No private content | Evaluator; participant confirms (real runs) | the start check (5.1) | the start check; stated after the run |
| E-10 | Recorded statements | User (the statement log); product reader (answers); evaluator (chosen entries, with time) | the statement logs; the evaluator's record | after the run |

## E-1 Identity of the run (filled before the run)

- Run: persona <Pk>, scenario <SC-k.n>[/variant] (versions <commits of personas.md and scenarios.md>), pass <n>, date <date>
- Pairing: process <entry, version at start / at end>; domain <entry, version at start / at end>
- Surface: <named by function: operating surface / SCAT's own surface / base API and documents>
- Form: <hosted | local> (as recorded by the instance)
- Real or synthetic run: <real | synthetic>
- (real run) Participant's relation to the persona <...>; earlier runs of this scenario <...>; consent <protocol 7.3, verbatim with time>

| id | kind | role | class | client |
|---|---|---|---|---|
| <id> | <person / agent> | <role> | <real person / synthetic person / machine> | <client> |

## E-2 What the user read (filled before the run)

Documents read (with versions), nothing else:

- <document> (<version>)

## E-3 The operation log

Per actor, in the order the instance accepted the calls. The class is the identity's class from E-1.

| actor | n | time | identity | role | class | path | request | result or refusal | records touched | state version produced |
|---|---|---|---|---|---|---|---|---|---|---|
| <actor> | <n> | <time> | <identity> | <role> | <class> | <path> | <request> | <result, or refusal: kind, found, where, required> | <status, stage> | <state version> |

Evaluator's coordination and probes (marked as such): <...>

## E-4 Hashes (filled before the run)

State <start> <end>; trajectory <start> <end>; snapshots <hash, state version>; base code <start> <end> (maker runs)

## E-5 The exported product

<reference>, states state version <v>

## E-6 Findings

| id | criterion | E-3 entries | user's words | class and rule (triager) | disposition (triager, later) |
|---|---|---|---|---|---|
| <id> | <UC-n> | <entries> | <words> | <class, rule> | <disposition> |

## E-7 Verdict per success test

| criterion | verdict | evidence entries | note |
|---|---|---|---|
| UC-<n> (<part>) | <pass / fail / not tested> | <entries> | <note> |

## E-8 The measures

M-1 <...>; M-2 <...>; M-3 <...>; M-4 <...>; M-5 <...>; M-6 <...>

## E-9 No private content

No private content used: <statement that the data are public or synthetic>. Data source: <the scenario's data>. (real run) Participant confirms <...>

## E-10 Recorded statements

| id | time | by | kind | text |
|---|---|---|---|---|
| <id> | <time> | <identity or role> | <kind> | <text> |

Entries chosen by the evaluator after the run: <entries, time chosen>

Fresh session start: <time; what the fresh user was given; nothing carried over>
