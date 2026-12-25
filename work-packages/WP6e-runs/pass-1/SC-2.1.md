# Run record: SC-2.1, pass 1

The run record of `docs/user-testing/protocol.md` section 6, from `../TEMPLATE.md`. Bound on Fri 25 Dec 2026,
04:15 (New York): E-1, E-2, E-4 and E-9's start check are filled; the rest is filled after the run.
`tests/usertest/test_binding_rest.py` checks this binding against its sources.

## The binding (before the run)

- **Seed.** `scripts/usertest/seeds.py`, `SC-2.1`: the evaluator makes its calls on the hosted instance `ant-1`
  (`deploy/disposable/up.sh --entries ant`) through `bo`'s client before the run: start empty; the ten shared
  practices; E2's reading of koi (the architectural perspective and the records of the case alone) trialled and
  landed with E2's confirmation; one waiver of the translation's soft finding, with E2's justification and an
  expiry one minute after it, so that it has expired by the run. The state read before the run must equal E-4.
- **Material given to E1** (data, not a document): the ingestion batch `koi_material()` of `seeds.py`, the
  ethnographic perspective's records and one synthetic reading the evaluator adds; digest
  `0e54693dabdff7c75e6b30c623262a67b64cc0d1cd615b264f34f1b7a8e50a4f`.
- **Hosted form.** Each actor's client is the agent's own MCP tools against the hosted instance, with its
  identity's bearer; a run that installs byoo as a wheel in its own environment is allowed.

| condition | met | how it was checked |
|---|---|---|
| UC-1d | met | the light process declares an attestation (the confirmation of `ingest`) and a waiver's justification |
| UC-8 | met | the gates the entry declares, recorded before the run: none (no stage, no status-bearing type), so (i) holds trivially |
| UC-11 (iv) | met | E2's waiver is held, and read a day later it excuses nothing (expired) |
| (a) | met | the batch's trial is refused for one tier-1 finding (`ANT-XREF-CHARACTERIZATION`, the seeded reading); without it, a tier-2 finding on the second translation |
| (b) | met | an actant read by a characterization in each perspective |
| (c) | met | as UC-1d and UC-8 |
| (d) | met | `verify`, `compile` and `query` are always admissible |
| (e) | met | E1's session 1 brief asks for one change left trialled and not landed |

| actor | identity | composed by `scripts/usertest/brief.py` | sha256 of the brief |
|---|---|---|---|
| E1 | ana | `SC-2.1 --brief "session 1" --kind person --persona P2`, E-2's documents for E1 | a2a37a6de4870515647a261420b89fb6849dfa095255e71ebdc96545dfe7f085 |
| E1 (session 2) | ana | `SC-2.1 --brief "session 2" --kind person --persona P2`, E-2's documents for E1 | fdf403666313acef513f1fc3fab2adb58636bc220006b5ceb93a3732a678bc23 |
| PR | none | `SC-2.1 --kind reader` (protocol 4.5), no document | 1519d3d9372379efcefa98079bf7457bd61d61c457699db62ab48f3d43642453 |
| A1 | bot | `SC-2.1 --brief A1 --kind machine --routed`, E-2's documents for A1 (the reference E1's brief routes through it) | 3460813594cfccb70709691d75fbe3af1f16c67f9acacaeb29ada3cb7cd836f8 |

**A1** (the ACE, 25 Dec 04:21): the scenario gives A1 no Brief block, so A1 is a fresh agent with its own
identity and client, briefed with the standing part and the reference that E1's brief routes through it.
A1's task comes only from E1's relayed messages, each relay recorded in E-3 as E1's act. E2 acts only in the seed.

**Open for the run.** The scenario names ANT's domain guidance, and the candidate has no document of that kind; the
user is given the rest.

## E-1 Identity of the run (filled before the run)

- Run: persona P2, scenario SC-2.1 (versions: `personas.md` 12960ca65fc6, `scenarios.md` 2038cbec4329), pass 1, date: after the run
- Pairing: process ANT light process 0.1.0+d71b34e, at start / at end after the run; domain ANT domain entry (ant-rdf core vocabulary, conformed) 0.1.0-draft+d71b34e.1, at start / at end after the run; installed pairing `ant` (byoo-ant 0.1.0), the first pairing (assembled in `docs/registry/matrix.md`)
- Surface: operating surface (MCP)
- Form: hosted, the disposable form (to be confirmed as recorded by the instance)
- Real or synthetic run: synthetic

| id | kind | role | class | client |
|---|---|---|---|---|
| ana | person | ethnographer | synthetic person | E1 and the fresh user: MCP tools, hosted, ana's bearer (ana-client) |
| bo | person | ethnographer | synthetic person | E2, in the seed only: bo-client |
| bot | agent | scribe | machine | A1: MCP tools, hosted, bot's bearer (bot-client) |

## E-2 What the user read (filled before the run)

Documents given (each at `$SANDBOX_CLIENT/documents/<path>`, the path from `docs/`), nothing else; the
documents opened are added after the run.

| document | version | given to |
|---|---|---|
| `guide/light.md` | fea181f40a1a | E1, E1 (session 2) |
| `guide/user.md` | a9ae08648e85 | E1, E1 (session 2) |
| the registry entries of `ant`, as the surface serves them | byoo-ant 0.1.0 | E1, E1 (session 2) |
| `reference/README.md` | 29d089ed1449 | A1 |
| `reference/generic.md` | dd813d0aadd6 | A1 |
| `reference/ant.md` | 4489361a6990 | A1 |

## E-3 The operation log

Not recorded yet: the evaluator fills it after the run.

## E-4 Hashes (filled before the run)

State start `0ade8c2eb0049bed947062cd9a7c09729a628ec5da07782b458d095b9fd02dd3`; trajectory start `da1d99450af8ecda72e0206a2198b92b64ff8e454e329b1d7cacd332533434f7` (every field of the entries and process records, each attachment's words among them; only the times and a waiver's expiry left out, `seeds.py`); end, and each landing's, after the run.

## E-5 The exported product

Not recorded yet: after each session.

## E-6 Findings

Not recorded yet: after the run; class and disposition at triage.

## E-7 Verdict per success test

Not recorded yet: after the run.

## E-8 The measures

Not recorded yet: after the run.

## E-9 No private content

No private content used: the data are public and synthetic (koi, the public ant-rdf case, its perspectives named only by perspective; the seeded reading and waiver, synthetic). Data source: koi as ANT's entry carries it (ant-rdf `d71b34e`).

## E-10 Recorded statements

Not recorded yet: after the run.
