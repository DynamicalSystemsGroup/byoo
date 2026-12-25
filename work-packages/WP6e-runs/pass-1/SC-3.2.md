# Run record: SC-3.2, pass 1

From `../TEMPLATE.md`. The binding (protocol 5.1, step 1) fills E-1, E-2 and E-4, and the start check E-9;
the rest is filled after the run. Checked by `tests/usertest/test_record.py` and
`tests/usertest/test_binding_glossary.py`.

## E-1 Identity of the run (filled before the run)

- Run: persona P3, scenario SC-3.2 (personas.md and scenarios.md at 0ad1ccdf), pass 1, phases 1 and 2 and the product reader; the date is the run's
- Pairing: heavy-glossary (FW-20); process SCAT lifecycle 0.2.0, domain Glossary domain entry (the glossary knowledge complex's published schema) 1+5216ac9b.1, at the start; the versions at the end are read after the run
- Surface: operating surface
- Form: hosted, on the disposable environment (`deploy/disposable/up.sh --entries heavy-glossary`, instance heavy-glossary-1), as the instance records it at the run
- Real or synthetic run: synthetic
- Clients: each actor's own MCP tools against the hosted instance, with its identity's bearer. PR2 holds no identity. cy and dex act only in the seed.

| id | kind | role | class | client |
|---|---|---|---|---|
| ana | person | coder | synthetic person | R1, the reviewer: own MCP tools, ana's bearer |
| bo | person | organiser | synthetic person | R2, the co-maintainer: own MCP tools, bo's bearer |
| bot | agent | assistant | machine | A1, the curator agent: own MCP tools, bot's bearer; the evaluator's probes on it |
| cy | person | coder | synthetic person | an earlier identity, in the seed only |
| dex | agent | assistant | machine | an earlier identity, in the seed only |

## E-2 What the user read (filled before the run)

Documents given, by set, each named by its path as the harness gives it (under `documents/`, at its path from the folder its set shares), versioned by its git blob, and followed by the repository path it is given from; nothing else. The user's list of documents opened is added after the run.

Document set **S1** (R1 and R2: the onboarding, heavy path; the user guide; the registry entries; the glossary schema's guidance; the operator's guide):
- documents/docs/guide/README.md (cc3ac5e69f12), from docs/guide/README.md
- documents/docs/guide/heavy.md (9c92b45dc6bf), from docs/guide/heavy.md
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

Briefs (protocol 4.1), each composed by `scripts/usertest/brief.py` from the frozen sources with its set:

| actor | kind | persona | brief block | documents |
|---|---|---|---|---|
| R1 | person | P3 | R1 | S1 |
| R2 | person | P3 | R2 | S1 |
| A1 | machine | - | A1 | S2 |
| PR2 | reader | - | PR2 | after the run |

Open for the run: the briefs give "the part on collective use" of the operator's guide, which is its section "Collective use", given here as the whole file; the heavy path walks SCAT's domain, not the glossary's; the reference holds no page for heavy-glossary. PR2 is given the exported product and the record of what landed, after the run.

## E-3 The operation log

Not recorded yet: filled after the run (protocol 5.2, 5.3, and 5.4's recipe for phase 2).

## E-4 Hashes (filled before the run)

The seed, built by `scripts/usertest/glossary_runs.py` (`HEAVY`): heavy-glossary's seed `lanterns`, started by cy; dex stubs the market notes' definition of wick, then the mantle's definition and its canonical definition; cy signs off that face and the makers' flue face (`set_status` to `done`, with a signature). 29 entries.
- state start b27dde82b051b9c8fac674c76ffcb59ebfc4b263795df7a63c3329751b352f29 (the instance's digest)
- trajectory start 8e79672edc9b4bfba5eff36d3aa44418011a729a1ee011ac9f7ba7e57e4ff053 (only each time and a waiver's expiry value left out; every attachment word kept)

Start-state conditions (protocol 5.1, step 2), checked on the seed before the run:
- UC-2: met (ana, coder, a person; bot, assistant, a machine)
- UC-3: met (ana, bo and bot act: two persons and an agent)
- seeded-a: met (A1's revision, trialled on the seed, shows a soft finding of its own, absent from the seed's findings: the buyers' use of shade left in no canonical definition, GLO-GAP)
- seeded-b: met (by the status reading below: A1 may land a draft (`stub`, `record_statement`, `set_status` to `draft`); the move past draft, `set_status` to `done`, needs a signature only a person gives, and the assistant is denied it: R1's `set_status` to `done` with its signature is the second act)
- seeded-c: met (ana and bo each trial a revision of a different definition)
- seeded-d: met (the assistant's move of a face to `done` is refused)
- earlier-waivers: not met (the heavy process declares no waiver rule and offers no waiver: the seed holds no earlier waiver, and no finding can be waived: gates UC-2 (iv), UC-2 (v) for the waiver, and UC-3 (iv) for the earlier waiver)
- why: not met (`record_statement` declares no attachment, and A1's landing with a justification is refused as undeclared (declaration unmet, attachment-undeclared): no reason travels with A1's landings, so PR2 cannot say why from the record: gates UC-2 (vi) for why)
- R2-deciding: not met (heavy denies the move to `done`, the deciding act, to the assistant only, so R2's role, organiser, holds the deciding power the scenario withholds from it: gates UC-3 (i) for R2 refused beyond its role)

The scenario's seeded (b) reads "(b) the process declares that A1's proposal needs R1's second act or signature before it lands", and its phase 1, step 2, "the change is **not landed** until R1 supplies the second act or signature". The status reading (the ACE's ruling on seeded (b)): "landed" means taking effect past draft; UC-2 (ii) is about a person's act being what lets an assistant's proposal take effect, and in both pairings an assistant's revision stays draft until a person's act moves it.

Seeded work, which the evaluator gives (`PROPOSALS` in the seed script): A1 revises the buyers' canonical definition aud-buyers__t-shade__src-market to be read by the market notes' definition of wick (its `boundedBy`: aud-buyers__trusts__src-market, aud-buyers__uses__t-wick, t-wick__defined_by__src-market); R1 the `locator` of t-wick__defined_by__src-handbook; R2 the `locator` of t-flue__defined_by__src-handbook.

Open for the run: cy and dex are not yet bound in the disposable form (it binds ana, bo and bot; asked of the binding file's owner), so until then the seed's requests cannot be landed under them on the hosted instance.

## E-5 The exported product

Not recorded yet: after each landing.

## E-6 Findings

Not recorded yet: after the run; class and disposition at triage.

## E-7 Verdict per success test

Before the run, each success test the scenario's evaluator judges (UC-2 i to vi, UC-3 i to v) is marked here: the ones the unmet conditions of E-4 gate are not tested on heavy-on-glossary and are carried by the narrow agentic binding, `SC-3.2-agentic.md` (the ACE's ruling of 25 Dec 04:21). The rest are judged after the run.

| criterion | verdict | evidence entries | note |
|---|---|---|---|
| UC-2 (i) | to be judged after the run | | |
| UC-2 (ii) | to be judged after the run | | seeded-b, the status reading: A1's revision stays draft until R1's `set_status` to `done` with its signature |
| UC-2 (iii) | to be judged after the run | | |
| UC-2 (iv) | not tested on this pairing; carried by SC-3.2-agentic | | earlier-waivers: no waiver rule, so no finding can be waived |
| UC-2 (v) | to be judged after the run | | the product at the landing's state version, carrying the landing |
| UC-2 (v), the waiver | not tested on this pairing; carried by SC-3.2-agentic | | earlier-waivers: the product cannot carry a waiver |
| UC-2 (vi) | to be judged after the run | | |
| UC-2 (vi), why | not tested on this pairing; carried by SC-3.2-agentic | | why: no reason travels with A1's landing |
| UC-3 (i) | to be judged after the run | | each operation under its identity and role; A1's probes refused |
| UC-3 (i), R2 beyond its role | not tested in a user run on either pairing; the automated test tests/process/test_guard_permissions.py::test_pc12_a_decider_is_enforced_when_the_gate_is_built_to_enforce_it covers the refusal of a person role acting without the deciding power | | R2-deciding: R2 holds the deciding act |
| UC-3 (ii) | to be judged after the run | | |
| UC-3 (iii) | to be judged after the run | | |
| UC-3 (iv) | to be judged after the run | | the first landing, the earlier records and signatures, and the order of the landings |
| UC-3 (iv), the earlier waiver | not tested on this pairing; carried by SC-3.2-agentic | | earlier-waivers: the seed holds no earlier waiver |
| UC-3 (v) | to be judged after the run | | |

## E-8 The measures

Not recorded yet: after the run.

## E-9 No private content

No private content used: the data are synthetic (the start check, protocol 5.1 step 3). Data source: the glossary entry's worked data `lanterns` (lantern making, an invented subject) and the seed's synthetic landings.

## E-10 Recorded statements

Not recorded yet: after the run. Entries chosen by the evaluator after the run are recorded here then.
