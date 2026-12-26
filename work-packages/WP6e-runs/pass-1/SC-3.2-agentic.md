# Run record: SC-3.2-agentic, pass 1

From `../TEMPLATE.md`. A narrow second binding of SC-3.2 on agentic-on-glossary (the ACE's ruling of 25 Dec
04:21). It carries only the success tests, or parts, that `SC-3.2.md` marks as not tested on heavy-on-glossary
(its E-7), with only the start state those tests need. It is not a re-run of the scenario: phase 2 (the
concurrent writers) is not run, R2 takes no part, and the coordinator gives R1 no second change. The binding
(protocol 5.1, step 1) fills E-1, E-2 and E-4, and the start check E-9; E-7 names what it carries. Checked by
`tests/usertest/test_record.py` and `tests/usertest/test_binding_glossary.py`.

## E-1 Identity of the run (filled before the run)

- Run: persona P3, scenario SC-3.2, phase 1 only, on the agentic pairing (personas.md and scenarios.md at 0ad1ccdf), pass 1, with the product reader; the date is the run's
- Pairing: agentic-glossary; process byoo agentic process 0.1.0, domain Glossary domain entry (the glossary knowledge complex's published schema) 1+5216ac9b.1, at the start; the versions at the end are read after the run
- Surface: operating surface
- Form: hosted, on the disposable environment (`deploy/disposable/up.sh --entries agentic-glossary`, instance agentic-glossary-1), as the instance records it at the run
- Real or synthetic run: synthetic
- Clients: each actor's own MCP tools against the hosted instance, with its identity's bearer. PR2 holds no identity. cy and dex act only in the seed.

| id | kind | role | class | client |
|---|---|---|---|---|
| ana | person | chief-engineer | synthetic person | R1, the reviewer: own MCP tools, ana's bearer |
| bot | agent | ace | machine | A1, the curator agent: own MCP tools, bot's bearer; the evaluator's probes on it |
| cy | person | chief-engineer | synthetic person | an earlier identity, in the seed only |
| dex | agent | ace | machine | an earlier identity, in the seed only |

## E-2 What the user read (filled before the run)

Documents given, by set, each named by its path as the harness gives it (under `documents/`, at its path from the folder its set shares), versioned by its git blob, and followed by the repository path it is given from; nothing else. The user's list of documents opened is added after the run.

Document set **S1** (R1: the onboarding, agentic path; the user guide; the registry entries; the glossary schema's guidance; the operator's guide):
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
- documents/docs/guide/operator.md (9a8a7998a315), from docs/guide/operator.md

Document set **S2** (A1: the reference, the user guide, the registry entries):
- documents/reference/README.md (29d089ed1449), from docs/reference/README.md
- documents/reference/generic.md (dd813d0aadd6), from docs/reference/generic.md
- documents/guide/user.md (a9ae08648e85), from docs/guide/user.md
- documents/registry/registry.md (c643e4f7e4a5), from docs/registry/registry.md

Briefs (protocol 4.1), each composed by `scripts/usertest/brief.py` from SC-3.2's own blocks for the actors this binding uses, with its set:

| actor | kind | persona | brief block | documents |
|---|---|---|---|---|
| R1 | person | P3 | R1 | S1 |
| A1 | machine | - | A1 | S2 |
| PR2 | reader | - | PR2 | after the run |

Open for the run: R1's frozen brief speaks of a later second change, which this binding does not give; the operator's guide is given whole for its section "Collective use"; the reference holds no page for agentic-glossary.

## E-3 The operation log

Not recorded yet: filled after the run (protocol 5.2, 5.3), phase 1 only.

## E-4 Hashes (filled before the run)

The seed, built by `scripts/usertest/glossary_runs.py` (`AGENTIC_CYCLE`), holds only what the tests this binding carries need: agentic-glossary's seed `lanterns`, started by cy; dex adds the primer's definition of mantle (t-mantle__defined_by__src-primer, which A1's revision reads); dex waives the buyers' gap on wick, with its justification (the earlier waiver of UC-3 iv). 27 entries. Nothing else is landed: SC-3.2's earlier landings and signatures are held by heavy's seed, where UC-3 (iv) is judged.
- state start 2be7f71f0dfed50eec099bb3d686f3ea24b9d9387853038ea27edba0ee01a084 (the instance's digest)
- trajectory start fda25339382b9c3c93a95b4a40f867c703fe0df0172cbabf9a7a35129288dfcb (only each time and a waiver's expiry value left out; every attachment word kept)

Start-state conditions (protocol 5.1, step 2), checked on the seed before the run:
- UC-2: met (ana, chief-engineer, a person; bot, ace, a machine)
- seeded-a: met (A1's revision, trialled on the seed, shows a soft finding of its own, absent from the seed's findings, at a waivable tier: the makers' use of wick left in no canonical definition, GLO-GAP)
- deciding-power: met (the agent's `accept` is refused: only the chief engineer decides)
- earlier-waivers: met (the process declares a waiver rule, and the seed's waiver reads back as waived)
- why: met (A1's proposal is refused without a justification and lands with one, which the trajectory then holds with the landing: PR2 can say why)
- R2-deciding: not met (every person role of the agentic process, chief-engineer, may accept: no person role is without the deciding power, so R2's part of UC-3 (i) is not tested in a user run on either pairing)

The scenario's seeded (b) reads "(b) the process declares that A1's proposal needs R1's second act or signature before it lands", and its phase 1, step 2, "the change is **not landed** until R1 supplies the second act or signature". The status reading (the ACE's ruling on seeded (b)): "landed" means taking effect past draft; UC-2 (ii) is about a person's act being what lets an assistant's proposal take effect, and in both pairings an assistant's revision stays draft until a person's act moves it. Seeded (b) is so met on heavy, and UC-2 (ii) is judged there; it is not a condition of this binding.

Seeded work, which the evaluator gives (`PROPOSALS` in the seed script): A1 revises the makers' canonical definition aud-makers__t-wick__src-handbook to be read by the primer's definition of mantle (its `boundedBy`: aud-makers__trusts__src-primer, aud-makers__uses__t-mantle, t-mantle__defined_by__src-primer). It is not SC-3.2's revision: that one would resolve the very gap dex's earlier waiver covers. This one leaves the buyers' use of wick alone, so after A1's landing dex's earlier waiver still stands as a waived finding (read by `findings`), not only in the trajectory.

Open for the run: cy and dex are not yet bound on agentic-glossary-1 in the disposable form (it binds ana, bo and bot).

## E-5 The exported product

Not recorded yet: after each landing.

## E-6 Findings

Not recorded yet: after the run; class and disposition at triage.

## E-7 Verdict per success test

What this binding carries, exactly the tests or parts `SC-3.2.md` marks as carried by it:

| criterion | verdict | evidence entries | note |
|---|---|---|---|
| UC-2 (iv) | carried for SC-3.2: to be judged after the run | | R1 waives the revision's own finding with a justification |
| UC-2 (v), the waiver | carried for SC-3.2: to be judged after the run | | the product carries R1's waiver |
| UC-2 (vi), why | carried for SC-3.2: to be judged after the run | | PR2 says why from the justification each landing carries |
| UC-3 (iv), the earlier waiver | carried for SC-3.2: to be judged after the run | | dex's earlier waiver unchanged after the landings, standing as a waived finding |
| UC-3 (i), R2 beyond its role | not tested in a user run on either pairing; the automated test tests/process/test_guard_permissions.py::test_pc12_a_decider_is_enforced_when_the_gate_is_built_to_enforce_it covers the refusal of a person role acting without the deciding power | | R2-deciding: no person role without the deciding power |

## E-8 The measures

Not recorded yet: after the run.

## E-9 No private content

No private content used: the data are synthetic (the start check, protocol 5.1 step 3). Data source: the glossary entry's worked data `lanterns` (lantern making, an invented subject) and the seed's synthetic landings.

## E-10 Recorded statements

Not recorded yet: after the run. Entries chosen by the evaluator after the run are recorded here then.
