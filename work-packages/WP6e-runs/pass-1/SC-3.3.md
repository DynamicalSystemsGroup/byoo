# Run record: SC-3.3, pass 1

From `../TEMPLATE.md`. The binding (protocol 5.1, step 1) fills E-1, E-2 and E-4, and the start check E-9;
the rest is filled after the run. Its local twin, the evaluator's replay, is `SC-3.3-local.md`. Checked by
`tests/usertest/test_record.py` and `tests/usertest/test_binding_glossary.py`.

## E-1 Identity of the run (filled before the run)

- Run: persona P3, scenario SC-3.3 (personas.md and scenarios.md at 0ad1ccdf), pass 1; the date is the run's
- Pairing: agentic-glossary; process byoo agentic process 0.1.0, domain Glossary domain entry (the glossary knowledge complex's published schema) 1+5216ac9b.1, at the start; the versions at the end are read after the run
- Surface: operating surface
- Form: hosted, on the disposable environment (`deploy/disposable/up.sh --entries agentic-glossary`, instance agentic-glossary-1), as the instance records it at the run
- Real or synthetic run: synthetic
- Clients: each actor's own MCP tools against the hosted instance, with its identity's bearer.

| id | kind | role | class | client |
|---|---|---|---|---|
| ana | person | chief-engineer | synthetic person | R1, the reviewer (and who reviewed the seed's entries): own MCP tools, ana's bearer |
| bot | agent | ace | machine | A1, the import agent: own MCP tools, bot's bearer |

## E-2 What the user read (filled before the run)

Documents given, by set, each named by its path as the harness gives it (under `documents/`, at its path from the folder its set shares), versioned by its git blob, and followed by the repository path it is given from; nothing else. The user's list of documents opened is added after the run.

Document set **S1** (R1: the onboarding, agentic path; the user guide; the registry entries; the glossary schema's guidance; the prepared set):
- documents/docs/guide/README.md (cc3ac5e69f12), from docs/guide/README.md
- documents/docs/guide/agentic.md (2def9760c74d), from docs/guide/agentic.md
- documents/docs/guide/user.md (a9ae08648e85), from docs/guide/user.md
- documents/docs/registry/registry.md (c643e4f7e4a5), from docs/registry/registry.md
- documents/packages/glossary-entry/src/glossary_entry/guides/audience.guidance.md (147a60a2e1ef), from packages/glossary-entry/src/glossary_entry/guides/audience.guidance.md
- documents/packages/glossary-entry/src/glossary_entry/guides/canonical-definition.guidance.md (cb8137f7a268), from packages/glossary-entry/src/glossary_entry/guides/canonical-definition.guidance.md
- documents/packages/glossary-entry/src/glossary_entry/guides/definition.guidance.md (79678ed807e4), from packages/glossary-entry/src/glossary_entry/guides/definition.guidance.md
- documents/packages/glossary-entry/src/glossary_entry/guides/source.guidance.md (3da9e722b1fe), from packages/glossary-entry/src/glossary_entry/guides/source.guidance.md
- documents/packages/glossary-entry/src/glossary_entry/guides/term.guidance.md (3532ebb3df86), from packages/glossary-entry/src/glossary_entry/guides/term.guidance.md
- documents/packages/glossary-entry/src/glossary_entry/guides/trusts.guidance.md (d129fd9907e9), from packages/glossary-entry/src/glossary_entry/guides/trusts.guidance.md
- documents/packages/glossary-entry/src/glossary_entry/guides/uses.guidance.md (9daf2f9b7cc9), from packages/glossary-entry/src/glossary_entry/guides/uses.guidance.md
- documents/work-packages/WP6e-runs/data/SC-3.3-candidates.json (765d7fd6de6d), from work-packages/WP6e-runs/data/SC-3.3-candidates.json

Document set **S2** (A1: the reference, read through the assistant):
- documents/README.md (29d089ed1449), from docs/reference/README.md
- documents/generic.md (dd813d0aadd6), from docs/reference/generic.md

Briefs (protocol 4.1), each composed by `scripts/usertest/brief.py` from the frozen sources with its set:

| actor | kind | persona | brief block | documents |
|---|---|---|---|---|
| R1 | person | P3 | the user | S1 |
| A1 | machine | - | routed | S2 |

A1 is a fresh agent with its own machine identity and client (the ACE's ruling of 25 Dec 04:21): the scenario gives it no Brief block, so its brief is the standing part and the documents routed through it (`compose(..., routed=True)`), and its tasks come only from R1's relayed messages. Open for the run: the reference holds no page for agentic-glossary.

## E-3 The operation log

Not recorded yet: filled after the run (protocol 5.2, 5.3; each message R1 relays to A1 is logged as a relay, in order, beside A1's operations). Its request list is the replay's input.

## E-4 Hashes (filled before the run)

The seed, built by `scripts/usertest/glossary_runs.py` (`AGENTIC`): agentic-glossary's seed `lanterns`, started by ana; ana accepts each entry not yet accepted (each face with its sign-off); bot waives the buyers' gap on wick, with its justification. 26 entries, each reviewed.
- state start 4fedd720eb49dcf3159364432eadb798108831c1c3ee2e46435a44ade850e632 (the instance's digest)
- trajectory start c65d35675270626428c4ecac6383a0368afac3ad0ca2250550e5b5d65dd48ba5 (only each time and a waiver's expiry value left out; every attachment word kept)
- candidates start 07809079820fcbe307461ddab94c00da1114d77126436e11eab920b426b6ad6e (the sha256 of the prepared set the user holds)
- reviewed record start a137492cc1414f2035db91b20913a750859f839505e224116df4455e7826db9b (t-flue on its own: its content, status and signature, the reviewer's acceptance, each time left out; read and hashed before the run, so that UC-20 (iii) can show it unchanged after the import)

Start-state conditions (protocol 5.1, step 2), checked on the seed before the run:
- UC-20: met (twelve candidates: one outside the domain's shape, a definition citing src-catalogue, not in the instance; one with the key of the reviewed entry t-flue and other content; ten in shape and new)
- reviewed: met (every entry is accepted by ana, the four faces signed off, and one finding waived)
- person-second-act: met (`accept`, with the person's acceptance, is the action that needs a person's act)

## E-5 The exported product

Not recorded yet: after the run.

## E-6 Findings

Not recorded yet: after the run; class and disposition at triage.

## E-7 Verdict per success test

Not recorded yet: after the run.

## E-8 The measures

Not recorded yet: after the run.

## E-9 No private content

No private content used: the data are synthetic (the start check, protocol 5.1 step 3). Data source: the glossary entry's worked data `lanterns` and the synthetic prepared set `work-packages/WP6e-runs/data/SC-3.3-candidates.json`.

## E-10 Recorded statements

Not recorded yet: after the run.
