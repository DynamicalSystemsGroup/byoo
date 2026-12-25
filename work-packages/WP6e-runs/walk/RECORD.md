# Run record: the chief engineer's walk (`walk/SHEET.txt`)

The run record of `docs/user-testing/protocol.md` section 6, for the chief engineer's own use as section 7.9
makes it: a real run with **no session ritual imposed on him** (no brief, no scenario to follow, no statement log,
no observer, no fresh agent, no time or place). Copy this file to `walk/<date>.md`, keep every `## E-n` heading,
and replace each `<...>`.

- **Who records:** a **recorder** (the ACE, or an agent acting as the evaluator), **never the participant**. He
  fills no field. The record is made **afterwards**, from the instance's own records and his words.
- **What cannot be recorded is not invented:** a field the instance's records and his own words do not give
  says `not recorded`, and a success test it would have decided is `not tested` for the walk, never failed.
- **His findings** are written in his words with the time he said them; the triager classes and dispositions
  them. A blocking one gets one fix round and the walk is repeated once; the rest go to future work.
- **What the walk decides:** the criteria of the finish line's second item (`work-packages/WP6e-scope-of-work.md`),
  in E-7, judged from this record alone. It counts as a real-user run (protocol 7.7): evidence for the
  milestone, neither for nor against a synthetic pass.
- **Before he starts** the recorder adds his own identity, a real person, to the disposable form's bindings
  (never a test identity of that form), and states it in E-1. Every person-role act in E-3 is his, class
  `real person`; an assistant he directs acts as `machine`. Where the instance records an act under a test
  marking, the recorder says so in E-1 and E-6.

| Field | Name | Filled by | From | In the walk (protocol 7.9) |
|---|---|---|---|---|
| E-1 | Identity of the run | Evaluator | WP6e's binding; the instance's own records for the pairing versions and the form | the recorder, from the instance's own records (the pairing, its versions, the form) and the identity the recorder added; states the stretch of use recorded |
| E-2 | What the user read | User (the list of documents opened, in the statement log); evaluator (versions; cross-check with access records where the setup keeps them) | the brief's document list; the user's log | the recorder, only as far as the instance's records and his own words give it; otherwise `not recorded` |
| E-3 | The operation log | Evaluator | the instance's own records; each client's transcript for what the instance does not keep | the recorder, from the instance's own records; his person-role acts as real acts |
| E-4 | Hashes | Evaluator | the instance; the maker's environment | the recorder, from the instance's own records: the trajectory and the hashes |
| E-5 | The exported product | Evaluator | the export, as the user made it | the recorder, from the instance's own records: the products he exported |
| E-6 | Findings | Evaluator lists; **triager** classes and dispositions | the log, the statements | the recorder writes each finding he gave, in his words with the time he said it; the triager classes and dispositions |
| E-7 | Verdict per success test | Evaluator | the run record only | the recorder, from this record alone; a test that a field `not recorded` would decide is `not tested` |
| E-8 | The measures | Evaluator | E-3 and E-10 (M-4 from E-3's times; M-5 from the stops) | the recorder, only as far as the instance's records and his own words give them; otherwise `not recorded` |
| E-9 | No private content | Evaluator; participant confirms (real runs) | the start check (5.1) | the recorder; full where the data are public or synthetic, abstracted as 7.9 item 5 says where they are not; he confirms |
| E-10 | Recorded statements | User (the statement log); product reader (answers); evaluator (chosen entries, with time) | the statement logs; the evaluator's record | the recorder, only as far as the instance's records and his own words give them; otherwise `not recorded` |

## E-1 Identity of the run

- Run: the chief engineer's walk, from `walk/SHEET.txt` (version <commit>); no persona and no scenario is followed (protocol 7.9); pass: none (a real run); dates <first sitting, second sitting>
- Stretch of use recorded: <the walk's two parts and their sittings, with times>
- Pairing: part one, process <entry, version at start / at end>; domain <entry, version at start / at end>; part two, process <entry, version at start / at end>; domain <entry, version at start / at end>
- Surface: operating surface
- Form: <hosted> (as recorded by the instance: the disposable environment, `deploy/disposable/up.sh --entries <name>`)
- Real or synthetic run: real
- Participant's relation to the persona: none followed (protocol 7.9); earlier runs: <his earlier walks, or none>; consent <protocol 7.3, his reply verbatim with the time>

| id | kind | role | class | client |
|---|---|---|---|---|
| <his identity> | person | <his role> | real person | <his client> |
| <the assistant's identity> | agent | <its role> | machine | <its client> |

## E-2 What the user read

Documents read (with versions), as far as the instance's records and his own words give them, nothing else; otherwise `not recorded`:

- <document> (<version>)

## E-3 The operation log

Per actor, in the order the instance accepted the calls, from the instance's own records. The class is the identity's class from E-1.

| actor | n | time | identity | role | class | path | request | result or refusal | records touched | state version produced |
|---|---|---|---|---|---|---|---|---|---|---|
| chief engineer | <n> | <time> | <his identity> | <his role> | real person | <path> | <request> | <result, or refusal: kind, found, where, required> | <status, stage> | <state version> |
| assistant | <n> | <time> | <the assistant's identity> | <its role> | machine | <path> | <request> | <result, or refusal: kind, found, where, required> | <status, stage> | <state version> |

Recorder's notes (marked as such): <...>

## E-4 Hashes

State <start> <end of part one> <end of the first sitting> <end of the second sitting>; trajectory <the same points>; snapshots <hash, state version>; base code not recorded (no maker writes ontologies in the walk)

## E-5 The exported product

<reference for each export>, states state version <v>; the instance's state version at that export <v>

## E-6 Findings

His findings, in his words, with the time he said each; never asked of him in a form or at a set time.

| id | criterion | E-3 entries | user's words | class and rule (triager) | disposition (triager, later) |
|---|---|---|---|---|---|
| <id> | <criterion> | <entries> | <his words, time said> | <class, rule> | <disposition> |

## E-7 Verdict per success test

The criteria the walk decides, from the finish line; each judged from this record alone, `not tested` where a field it needs is `not recorded`.

| criterion | verdict | evidence entries | note |
|---|---|---|---|
| UC-1a | <pass / fail / not tested> | <entries> | <note> |
| UC-1b | <pass / fail / not tested> | <entries> | <note> |
| UC-1c | <pass / fail / not tested> | <entries> | <note> |
| UC-1d | <pass / fail / not tested> | <entries> | <note> |

## E-8 The measures

M-1 <...>; M-2 <...>; M-3 <...>; M-4 <...>; M-5 <...>; M-6 <...> (each `not recorded` where the instance's records and his words do not give it)

## E-9 No private content

No private content used: the data are public or synthetic, the worked data of the guides he followed. Data source: the example data each guide supplies, <named per part>. He confirms: <his reply, with the time>. Where his instance holds content that is not public, this record is abstracted as protocol 7.9 item 5 says, the full record is held with the instance, and this field says so.

## E-10 Recorded statements

As far as the instance's records and his own words give them; otherwise `not recorded`.

| id | time | by | kind | text |
|---|---|---|---|---|
| <id> | <time> | <identity or role> | <kind> | <his words> |

Entries chosen by the recorder after the walk: <entries, time chosen>

Fresh session start: <time of the second sitting; what he was given: where the instance is and his identity; nothing carried over beyond what he remembers>
