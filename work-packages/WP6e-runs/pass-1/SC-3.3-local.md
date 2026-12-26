# Run record: SC-3.3/local, pass 1

From `../TEMPLATE.md`. UC-4's twin (scenarios.md, SC-3.3's form): the evaluator replays the hosted run's
recorded requests on a local instance seeded from the same start, and compares the landed results and refusals,
ignoring time and identity values. No user is needed. Checked by `tests/usertest/test_record.py` and
`tests/usertest/test_binding_glossary.py`.

## E-1 Identity of the run (filled before the run)

- Run: persona P3, scenario SC-3.3, variant local (personas.md and scenarios.md at 0ad1ccdf), pass 1, after SC-3.3's hosted run; the date is the replay's
- Pairing: agentic-glossary; process byoo agentic process 0.1.0, domain Glossary domain entry (the glossary knowledge complex's published schema) 1+5216ac9b.1, at the start; the versions at the end are read after the replay
- Surface: operating surface
- Form: local (an instance in a local store, started from the same seed), as the instance records it at the replay
- Real or synthetic run: synthetic
- Clients: no user; the evaluator replays each request under the identity it was made by.

| id | kind | role | class | client |
|---|---|---|---|---|
| ana | person | chief-engineer | synthetic person | the replay of R1's requests, local |
| bot | agent | ace | machine | the replay of A1's requests, local |

## E-2 What the user read (filled before the run)

No user reads anything and no brief is given: the replay's input is SC-3.3's operation log (E-3).

## E-3 The operation log

Not recorded yet: filled at the replay, with the comparison.

## E-4 Hashes (filled before the run)

The same seed as SC-3.3 (`AGENTIC`), built locally:
- state start 4fedd720eb49dcf3159364432eadb798108831c1c3ee2e46435a44ade850e632 (the instance's digest)
- trajectory start c65d35675270626428c4ecac6383a0368afac3ad0ca2250550e5b5d65dd48ba5 (only each time and a waiver's expiry value left out; every attachment word kept)
- candidates start 07809079820fcbe307461ddab94c00da1114d77126436e11eab920b426b6ad6e (the prepared set)
- reviewed record start a137492cc1414f2035db91b20913a750859f839505e224116df4455e7826db9b (t-flue on its own: its content, status and signature, the reviewer's acceptance, each time left out; read and hashed before the run, so that UC-20 (iii) can show it unchanged after the import)

Start-state conditions (protocol 5.1, step 2), checked on the seed before the replay:
- UC-20: met (as in SC-3.3)
- reviewed: met (as in SC-3.3)
- person-second-act: met (as in SC-3.3)
- same-start: met (the start state's digest equals SC-3.3's)

## E-5 The exported product

Not recorded yet: after the replay.

## E-6 Findings

Not recorded yet: after the replay; class and disposition at triage.

## E-7 Verdict per success test

Not recorded yet: after the replay.

## E-8 The measures

Not recorded yet: after the replay.

## E-9 No private content

No private content used: the data are synthetic (the start check, protocol 5.1 step 3). Data source: as SC-3.3's, the worked data `lanterns` and the synthetic prepared set.

## E-10 Recorded statements

Not recorded yet: no user makes a statement in the replay.
