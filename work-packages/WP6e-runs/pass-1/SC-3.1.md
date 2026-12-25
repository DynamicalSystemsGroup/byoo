# Run record: SC-3.1, pass 1

From `../TEMPLATE.md`. The binding (protocol 5.1, step 1) fills E-1, E-2 and E-4, and the start check E-9;
the rest is filled after the run. Checked by `tests/usertest/test_record.py` and
`tests/usertest/test_binding_glossary.py`.

## E-1 Identity of the run (filled before the run)

- Run: persona P3, scenario SC-3.1 (personas.md and scenarios.md at 0ad1ccdf), pass 1, both sessions and the product reader; the date is the run's
- Pairing: agentic-glossary (the ACE's ruling of 23 Dec 20:58); process byoo agentic process 0.1.0, domain Glossary domain entry (the glossary knowledge complex's published schema) 1+5216ac9b.1, at the start; the user chooses the pairing in session 1, and the versions at the end are read after the run
- Surface: operating surface
- Form: hosted, on the disposable environment (`deploy/disposable/up.sh --entries agentic-glossary`, instance agentic-glossary-1), as the instance records it at the run
- Real or synthetic run: synthetic
- Clients: each actor's own MCP tools against the hosted instance, with its identity's bearer. The product reader holds no identity: it is given the product only.

| id | kind | role | class | client |
|---|---|---|---|---|
| ana | person | chief-engineer | synthetic person | R1 in session 1, and the fresh user playing R1 in session 2: own MCP tools, ana's bearer |
| bot | agent | ace | machine | A1, the assistant agent: own MCP tools, bot's bearer |

## E-2 What the user read (filled before the run)

Documents given, by set, each named by its path as the harness gives it (under `documents/`, at its path from the folder its set shares), versioned by its git blob, and followed by the repository path it is given from; nothing else. The user's list of documents opened is added after the run.

Document set **S1** (R1 and the fresh user: the onboarding, agentic path; the user guide; the registry entries; the glossary schema's guidance and templates; the notes):
- documents/docs/guide/README.md (cc3ac5e69f12), from docs/guide/README.md
- documents/docs/guide/agentic.md (2def9760c74d), from docs/guide/agentic.md
- documents/docs/guide/user.md (a9ae08648e85), from docs/guide/user.md
- documents/docs/registry/registry.md (c643e4f7e4a5), from docs/registry/registry.md
- documents/packages/glossary-entry/src/glossary_entry/guides/audience.guidance.md (147a60a2e1ef), from packages/glossary-entry/src/glossary_entry/guides/audience.guidance.md
- documents/packages/glossary-entry/src/glossary_entry/guides/audience.template.ttl (652eb062513c), from packages/glossary-entry/src/glossary_entry/guides/audience.template.ttl
- documents/packages/glossary-entry/src/glossary_entry/guides/canonical-definition.guidance.md (cb8137f7a268), from packages/glossary-entry/src/glossary_entry/guides/canonical-definition.guidance.md
- documents/packages/glossary-entry/src/glossary_entry/guides/canonical-definition.template.ttl (db20d96416d4), from packages/glossary-entry/src/glossary_entry/guides/canonical-definition.template.ttl
- documents/packages/glossary-entry/src/glossary_entry/guides/definition.guidance.md (79678ed807e4), from packages/glossary-entry/src/glossary_entry/guides/definition.guidance.md
- documents/packages/glossary-entry/src/glossary_entry/guides/definition.template.ttl (8690982751ee), from packages/glossary-entry/src/glossary_entry/guides/definition.template.ttl
- documents/packages/glossary-entry/src/glossary_entry/guides/source.guidance.md (3da9e722b1fe), from packages/glossary-entry/src/glossary_entry/guides/source.guidance.md
- documents/packages/glossary-entry/src/glossary_entry/guides/source.template.ttl (f02355d89776), from packages/glossary-entry/src/glossary_entry/guides/source.template.ttl
- documents/packages/glossary-entry/src/glossary_entry/guides/term.guidance.md (3532ebb3df86), from packages/glossary-entry/src/glossary_entry/guides/term.guidance.md
- documents/packages/glossary-entry/src/glossary_entry/guides/term.template.ttl (4cbb1806c987), from packages/glossary-entry/src/glossary_entry/guides/term.template.ttl
- documents/packages/glossary-entry/src/glossary_entry/guides/trusts.guidance.md (d129fd9907e9), from packages/glossary-entry/src/glossary_entry/guides/trusts.guidance.md
- documents/packages/glossary-entry/src/glossary_entry/guides/trusts.template.ttl (9db31d801b7d), from packages/glossary-entry/src/glossary_entry/guides/trusts.template.ttl
- documents/packages/glossary-entry/src/glossary_entry/guides/uses.guidance.md (9daf2f9b7cc9), from packages/glossary-entry/src/glossary_entry/guides/uses.guidance.md
- documents/packages/glossary-entry/src/glossary_entry/guides/uses.template.ttl (370754c2e921), from packages/glossary-entry/src/glossary_entry/guides/uses.template.ttl
- documents/work-packages/WP6e-runs/data/SC-3.1-notes.json (0efaebdf3b8a), from work-packages/WP6e-runs/data/SC-3.1-notes.json

Document set **S2** (A1: the reference, read through the assistant):
- documents/README.md (29d089ed1449), from docs/reference/README.md
- documents/generic.md (dd813d0aadd6), from docs/reference/generic.md

Briefs (protocol 4.1), each composed by `scripts/usertest/brief.py` from the frozen sources with its set:

| actor | kind | persona | brief block | documents |
|---|---|---|---|---|
| R1 | person | P3 | session 1 | S1 |
| R1, fresh user | person | P3 | session 2 | S1 |
| A1 | machine | - | routed | S2 |
| PR | reader | - | protocol 4.5 | after the run |

A1 is a fresh agent with its own machine identity and client (the ACE's ruling of 25 Dec 04:21): the scenario gives it no Brief block, so its brief is the standing part and the documents routed through it (`compose(..., routed=True)`), and its tasks come only from R1's relayed messages. Open for the run: the reference holds no page for agentic-glossary. PR is given the exported product, with the state version it states, after the run.

## E-3 The operation log

Not recorded yet: filled after the run (protocol 5.2, 5.3; each message R1 relays to A1 is logged as a relay, in order, beside A1's operations).

## E-4 Hashes (filled before the run)

At the start there is no instance (the scenario's start state): the user starts it in session 1. Its state and trajectory hashes are taken then, at the end of session 1 and at the end of session 2, after the run.
- notes start 9d76a20b98cacdf67d8d968570df7e5e2c559b6026e590ef41659226ccf230a7 (the sha256 of the notes the user holds)

Start-state conditions (protocol 5.1, step 2), checked on the notes and the entry before the run:
- UC-1d: met (the agentic process declares a justification on each writing action and on a waiver, and the person's acceptance as an attestation)
- UC-12-iv: met (the glossary domain gives guidance and a template for each of the seven kinds the notes hold)
- seeded-a: met (one definition cites a source the notes do not give, src-ledger; added, it is outside the domain's shape, GLO-CLOSURE)
- seeded-b: met (the visitors use "sluice gate" and no source defines it: a GLO-GAP once the rest is added)
- seeded-c: met (the millwrights use "tailrace", defined only by a source they do not trust: a GLO-GAP at the process's tier `gap`, which is waivable)
- seeded-d: met (as UC-1d; the scenario names the light process, and the ruled pairing is agentic)
Seeded (e), to leave one change trialled at the end of session 1, is in the brief.

## E-5 The exported product

Not recorded yet: after each session.

## E-6 Findings

Not recorded yet: after the run; class and disposition at triage.

## E-7 Verdict per success test

Not recorded yet: after the run.

## E-8 The measures

Not recorded yet: after the run.

## E-9 No private content

No private content used: the data are synthetic (the start check, protocol 5.1 step 3). Data source: SC-3.1's synthetic literature, `work-packages/WP6e-runs/data/SC-3.1-notes.json` (tide mills, an invented subject; no real document).

## E-10 Recorded statements

Not recorded yet: after the run. Entries chosen by the evaluator after the run, and the start of session 2, are recorded here then.
