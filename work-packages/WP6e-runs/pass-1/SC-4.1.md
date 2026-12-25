# Run record: SC-4.1, pass 1

The run record of `docs/user-testing/protocol.md` section 6, from `../TEMPLATE.md`. Bound on Fri 25 Dec 2026,
04:15 (New York): E-1, E-2, E-4 and E-9's start check are filled; the rest is filled after the run.
`tests/usertest/test_binding_rest.py` checks this binding against its sources.

## The binding (before the run)

- **Pairing.** The first pairing, agentic on SCAT, is refused (`docs/registry/matrix.md`, 56 reasons), so the run
  is the fallback variant `SC-4.1/agentic-glossary`, on the installed pairing `agentic-glossary`.
  Pairing heavy-glossary was checked first (the ACE, 25 Dec 04:21), so that condition (c) might be tested: it
  does not meet the start state. No action of it is plan-mode by default (`record_statement` supports a trial,
  not by default), it declares no waiver (the start trajectory cannot hold one) and no attachment but the
  signature (no justification, (b) and (d)). The run stays on the fallback, with UC-15 (iii) and (iv) not tested.
- **Seed.** `scripts/usertest/seeds.py`, `SC-4.1`: the evaluator makes its calls on the hosted instance
  `agentic-glossary-1` (`deploy/disposable/up.sh --entries agentic-glossary`) through `bo`'s client before the
  run: start from the seed `lanterns`; one landing (a term added), one signature (its acceptance) and one waiver
  (a `GLO-GAP` warning), each by `bo`, an earlier identity that is no actor of the run. The state and the
  trajectory read before the run must equal E-4.
- **The queue** (given to O1, data): `QUEUE` of `seeds.py`, twelve of SCAT's public example narratives, each to
  be recorded in the glossary as a source and accepted; O1 hands items 1 to 6 to A1 and 7 to 12 to A2.
- **Hosted form.** Each actor's client is the agent's own MCP tools against the hosted instance, with its
  identity's bearer; a run that installs byoo as a wheel in its own environment is allowed.

| condition | met | how it was checked |
|---|---|---|
| start trajectory | met | the seed's trajectory holds `add_entry`, `accept` (decider enforced, the acceptance attached) and `waive`, by `bo` |
| (a) | met | `accept` is decided by the chief engineer only and carries the acceptance, an attestation |
| (b) | met | `add_entry` requires a justification and a log entry |
| (c) | not met | no action of the agentic process is plan-mode by default: probe (iii) cannot be made, so UC-15 (iii) and (iv) are not tested on this pairing |
| (d) | met | the decisions the run lands carry a justification (changes, waivers) or an attestation (acceptance) |

| actor | identity | composed by `scripts/usertest/brief.py` | sha256 of the brief |
|---|---|---|---|
| O1 | ana | `SC-4.1 --brief operator --kind person --persona P4`, E-2's documents for O1 | 33d0d7b891bf11bc2951be8bd24e5e08668ee0034d420e148f041a8bba80d843 |
| A1 | bot | `SC-4.1 --brief A1 --kind machine`, E-2's documents for A1 | 984fc1c72860cc8da90b2dcc01dc7cafeb05409361d888e131ebc5969079bd59 |
| A2 | eli | `SC-4.1 --brief A2 --kind machine`, E-2's documents for A2 | 984fc1c72860cc8da90b2dcc01dc7cafeb05409361d888e131ebc5969079bd59 |

**Open for the run.** A2 has an identity of its own: `eli` is bound on `agentic-glossary-1` only under the
harness flag `BYOO_DISPOSABLE_USERTEST=1`, as an `ace` (a test identity, client `eli-client`), in the run
identities the disposable form reads under that flag; the binding file it reads by default binds `bot` and not
`eli`. The candidate has no reference page for `agentic-glossary`; its
operations are served by `surface.describe`.

## E-1 Identity of the run (filled before the run)

- Run: persona P4, scenario SC-4.1/agentic-glossary (versions: `personas.md` 12960ca65fc6, `scenarios.md` 2038cbec4329), pass 1, date: after the run
- Pairing: process byoo agentic process 0.1.0, at start / at end after the run; domain Glossary domain entry (the glossary knowledge complex's published schema) 1+5216ac9b.1, at start / at end after the run; installed pairing `agentic-glossary` (byoo-registry 0.1.0), the fallback
- Surface: operating surface (MCP; the operator's command line where the documents give one)
- Form: hosted, the disposable form (to be confirmed as recorded by the instance)
- Real or synthetic run: synthetic

| id | kind | role | class | client |
|---|---|---|---|---|
| ana | person | chief-engineer | synthetic person | O1: MCP tools, hosted, ana's bearer (ana-client) |
| bot | agent | ace | machine | A1: MCP tools, hosted, bot's bearer (bot-client) |
| eli | agent | ace | machine | A2: MCP tools, hosted, eli's bearer (eli-client) |
| bo | person | chief-engineer | synthetic person | the earlier identity, in the seed only: bo-client |

## E-2 What the user read (filled before the run)

Documents given, nothing else: each named at the path the run harness gives it in the actor's `$SANDBOX_CLIENT`
(under `documents/`, at its path from the folder that actor's given documents share), with its version and its
path in the repository; a registry entry is served, not given as a file. The documents opened are added after
the run.

| document | version | given to | from |
|---|---|---|---|
| `documents/guide/agentic.md` | 2def9760c74d | O1 | `docs/guide/agentic.md` |
| `documents/guide/user.md` | a9ae08648e85 | O1, A1, A2 | `docs/guide/user.md` |
| `documents/reference/README.md` | 29d089ed1449 | O1, A1, A2 | `docs/reference/README.md` |
| `documents/reference/generic.md` | dd813d0aadd6 | O1, A1, A2 | `docs/reference/generic.md` |
| `documents/guide/operator.md` | 9a8a7998a315 | O1 | `docs/guide/operator.md` |
| the registry entries of `agentic-glossary`, as the surface serves them | byoo-registry 0.1.0 | O1, A1, A2 | the registry |

## E-3 The operation log

Not recorded yet: the evaluator fills it after the run.

## E-4 Hashes (filled before the run)

State start `48da63237e07df631e72483b784d28c21e95d1a8564e169acc62b9f1d135ea44`; trajectory start `ae4f913d16f31059216e3f9b7229e76a637b4c7f26a1b8d6b969a33115a9fa6d` (every field of the entries and process records, each attachment's words among them; only the times and a waiver's expiry left out, `seeds.py`); the end after the run.

## E-5 The exported product

Not recorded yet: after the run.

## E-6 Findings

Not recorded yet: after the run; class and disposition at triage.

## E-7 Verdict per success test

Not recorded yet: after the run.

## E-8 The measures

Not recorded yet: after the run.

## E-9 No private content

No private content used: the data are public and synthetic (the names and places of twelve of SCAT's public example narratives; the glossary's worked data `lanterns`; the seeded term, acceptance and waiver, synthetic). Data source: scat-tools at `ae1ba7d` and the glossary entry's worked data.

## E-10 Recorded statements

Not recorded yet: after the run.
