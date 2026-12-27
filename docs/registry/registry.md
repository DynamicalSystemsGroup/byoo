# The registry

> **Superseded.** This page describes byoo 0.1.0, the first mission's surface; `MISSION-2.md` replaces it (deliverable D-8). Here *operator* means the person who runs the service, whom Mission 2 calls the custodian.

The place to look for what byoo can be set up as: the process entries (how work is done), the domain entries (what
the work is on) and the pairings (a process on a domain, which an operator installs by name). WP6b-2 B4 (D-4,
R-8 to R-10), in `packages/byoo-registry/`.

## What it holds

A catalogue in RDF (TS-B1 = C): one Turtle descriptor per entry or pairing version, a DCAT 3 dataset, under
`packages/byoo-registry/src/byoo_registry/descriptors/{process,domain,pairing}/`. Each states its list, its
name and version (the version its declaration states), its title, when and why to pick it, the distribution that
ships it and where its declaration is (`module:attribute`). A process entry also states its when-and-why
attributes (PC-33), each key with its answer; a domain entry its record types; a pairing its two entries and the
name it is installed by.

| List | Name | Distribution | What it is |
|---|---|---|---|
| process | `heavy` | `scat-tools` | SCAT's lifecycle: staged, a person signs each status change, a guard on done |
| process | `light` | `byoo-ant` | ANT's practice: stageless, a scribe ingests, a person confirms a batch once |
| process | `agentic` | `byoo-agentic` | byoo's practice: agents act under a mandate, each act justified and logged, a person accepts |
| domain | `scat` | `scat-tools` | SCAT's coded study: stakeholders, concerns, narratives |
| domain | `ant` | `byoo-ant` | ant-rdf's core vocabulary: actants, translations, by case and perspective |
| domain | `glossary` | `byoo-glossary` | the glossary knowledge complex, version 1 |
| pairing | `scat` | `scat-tools` | heavy on scat, with SCAT's couplings |
| pairing | `ant` | `byoo-ant` | light on ant, no coupling |
| pairing | `agentic-glossary` | `byoo-registry` | agentic on glossary, with the sign-off coupling |
| pairing | `heavy-glossary` | `byoo-registry` | heavy on glossary, with a name map and the sign-off coupling |

The versions are in the descriptors, and `tests/registry/test_registry_catalogue.py` checks each against its
entry's declaration.

## Reading it

`byoo_registry.catalogue.read()` reads every descriptor and imports nothing: an entry is listed, found and its
attributes read without being operated. On the catalogue it returns, `listed(kind)` gives one list, `find(kind,
name, version)` one entry (a name or version not listed is refused, naming what is listed), and `pairing_of(process,
domain)` the pairing listed for two entries, found by their names and versions (OD-A0-3). `declared(reference)`
imports the declaration a descriptor names. An operator installs a pairing by its `installs` name:
`byoo --installed agentic-glossary`.

A new entry or a new version is a new descriptor in that folder: no code of the registry or the base changes. An
entry ships its own code in its own distribution, which declares its bundle in the entry-point group
`byoo_surface.entries` if it is installable.

## The pairing `agentic-glossary`

`byoo_registry.pairing`: byoo's agentic process over the glossary's seven record types, so the actions write the
glossary's own type keys and every record is a `draft` until the chief engineer, a person, accepts it with his
acceptance (an attestation, PC-26).

- **The name map** (PC-35) has one part, the tiers: the process's `block` is the glossary's `problem` (kcg refuses
  the change), its `gap` the glossary's `warning` (kcg reports it and refuses nothing). So a glossary warning, such
  as a term used and defined by no source the audience trusts (`GLO-GAP`), may be waived with a justification.
- **The sign-off coupling holds the human checkpoint.** The glossary holds that only a person makes a canonical
  definition (a face) explicit, and that an explicit face carries `signedOffBy` and `signedOffAt` (`GLO-SIGNOFF`).
  The pairing binds both to the person's act, in two halves read at the face's status:
  - below `accepted`, a face that is explicit or carries either sign-off field is a hard finding of the pairing's
    judgement (`SIGNOFF-ONLY-BY-ACCEPTANCE`), which the base refuses as outside the state space (DC-16). So no
    agent writes a sign-off, by a new entry or a revision, one field or all three;
  - from `accepted`, a CC-3 threshold declared on the pairing (`SIGNOFF-FROM-ACCEPTANCE`, graded by the base's
    evaluator) puts `GLO-SIGNOFF` in force as the glossary states it, so an accepted face carries both fields.

  The one path to a signed face is therefore `accept`, a status change the process lets only the chief engineer
  decide (a machine role is refused, PC-10, PC-21), carrying his acceptance, an attestation that lands in X_P with
  his identity and the time (PC-26). Its operation writes the status, `provenance: explicit` and the two sign-off
  fields (from its `by` and `at`) in that one step; without them the acceptance is refused by `GLO-SIGNOFF`. A
  limit: the sign-off names are the accepting person's word, not checked against the attestation. The base hands
  an operation only the request's parameters, and the judge only the states before and after, before the
  attestation lands; X_P holds the attestation's own identity and time.
  An accepted face is not revised or retired (the process's lock), so its sign-off stays as the person gave it.
  This is R-N7's route: the status change decided by a person, and a threshold from it; the half R-N7 found no CC kind
  for (no sign-off below explicit) is the pairing's own finding. The coupling is judged whole, over each state
  (OD5 (a)); it is record-local by nature (R-N27). `tests/registry/test_registry_pairing.py` pins each case.
- **The deciders are enforced** (`enforce_deciders=True` on the bundle, PC-12). The base checks the role that
  decides `accept`, the process's one transition: any role but the chief engineer is refused
  (`decider-not-allowed`) before its attachments are read, and the trajectory records his acceptance's decider as
  `enforced`, not `claimed`. So a sign-off on the trajectory is one the base checked was the person's, not one an
  actor only said was. The writing actions (`add_entry`, `revise_entry`, `retire_entry`), `approve` and `waive` are
  not transitions and carry no decider. Both agents land the writing actions as before; the ACE lands `approve`
  and `waive` (of the seed's `GLO-GAP` warning), and the PM is refused both (`not-permitted`) by the process's own
  permission rules. `tests/registry/test_registry_deciders.py` drives each case through the surface.
- **The operations** act on records held as plain values (the record's type key, its status and its fields):
  `add_entry` adds one as a draft, `revise_entry` changes its fields, `retire_entry` removes it, `accept` moves its
  status (and signs a face off). `approve` and `waive` append to X_P only. A field the glossary's published shapes
  declare single-valued (`sh:maxCount 1`: `name`, `uri`, `url`, `retrieved`, `license`, `license_page`,
  `definition_text`, `locator`, `provenance`, `signedOffBy`, `signedOffAt`) holds one value: a record holding a
  list there, even of one member whose graph is the same, is a hard finding of the pairing's judgement
  (`SINGLE-VALUED`), refused as outside the state space (DC-16). An operation's error is no refusal (the surface
  reports it as raised), so the state space is where the form is held. The seed `lanterns` is the glossary
  entry's worked data, its signed-off face seeded as accepted.

## The pairing `heavy-glossary`

`byoo_registry.heavy_glossary`: the heavy process (SCAT's lifecycle, as the registry's `heavy` entry declares it)
over the glossary, installed by its name: `byoo --installed heavy-glossary`. Its default construction was
refused with 70 reasons, all at check 3: the process's record types (RR-48, RR-82), the glossary's tier `problem`
(RR-54) and the done check (RR-73). The pairing resolves them as follows.

- **The actions offered** are the writing actions a glossary record can carry, each with an operation on records
  held as plain values: `stub` adds a record at `stub`, `record_statement` writes its fields (an empty value
  removes one) and may be trialled first (PC-30; a trial changes nothing), and `set_status` moves its status.
  As in SCAT's own bundle, the actions whose effect is on a page's body text, its link pages or its generated
  index are not offered, with their admissibility entries and exemptions; so the two types only they write,
  `link` and `index`, need no mapping.
- **The name map** (PC-35). Its record-type part reads each type the offered actions write as the glossary type
  whose definition plays the same part. Both sides' definitions are the reason:

  | heavy (SCAT) | glossary | the part both play |
  |---|---|---|
  | `stakeholder` | `audience` | a group of people that holds the rest |
  | `concern` | `term` | what that group holds (an interest; a word it uses) |
  | `technology` | `source` | what provides (an affordance; a definition) |
  | `contributor` | `source` | to whom an account is attributed |
  | `affordance` | `definition` | the middle link of the chain: SCAT's stakeholder holds a concern, which is addressed by an affordance, which is provided by a technology; set against the glossary's audience uses a term, which a definition gives from a source, the affordance stands where the definition does |
  | `narrative` | `canonical-definition` | the element bounded by edges that a person signs |

  No offered action writes `trusts` or `uses`: those records are kept as the seed holds them. The tier part
  reads the heavy process's `error` as the glossary's `problem` (both block, neither is waived); `warning` is the
  same name on both sides. The heavy process has no waiver, so no glossary finding is waived here.
- **The done check** (`reach-done`'s guard): the record, read at `done`, has no hard finding of the glossary's
  rules but the sign-off the move itself writes. The detect reader of the move from coding holds when every
  face is `done` and the state has no hard finding.
- **The sign-off coupling** is `agentic-glossary`'s rule at the heavy process's top status: below `done` a face
  that is explicit or carries either sign-off field is the hard finding `SIGNOFF-ONLY-BY-ACCEPTANCE`, refused as
  outside the state space (DC-16); from `done` the threshold `SIGNOFF-FROM-ACCEPTANCE` (on the status of
  `narrative`, which the map reads as the face) puts `GLO-SIGNOFF` in force. The one path to a signed face is
  the coder's `set_status` to `done`, which carries a person's signature (an attestation, PC-26) and which only the
  coder decides, past the done check; its operation writes the status, `provenance: explicit` and the two
  sign-off fields (from its `by` and `at`) in that one step. The same limit holds: the sign-off names are the
  signing person's word, not checked against the attestation. A face at `done` is not revised (the process's
  lock on `record_statement`), and a face the coder moves back below `done` gives its sign-off up (`provenance:
  inferred`). The deciders are enforced (PC-12). Part of the coupling is the trial marking: on this pairing
  `record_statement` supports a trial (PC-30), because SC-3.2's review cycle trials a revision; a trial lands
  nothing. Heavy's own declaration is unchanged, its trial set still `merge` and `rename` in its entry and on
  every other domain it pairs with (`tests/registry/test_registry_heavy_glossary.py` guards it).
- **The seed** `lanterns` is the glossary entry's worked data at the stage `code`, its signed-off face at `done`
  and every other record at `stub`. `tests/registry/test_registry_heavy_glossary.py` pins each case and runs an
  instance from the seed to an exported product.

## The matrix

All nine pairings of the three process entries and the three domain entries are tried, and each outcome is
recorded in `docs/registry/matrix.md`, which `tests/registry/test_matrix.py` renders and compares exactly. Four
assemble: `scat`, `agentic-glossary` and `heavy-glossary` with their couplings, `ant` with none. The other five
are tried with the default construction and refused, each with every reason: the record types the process writes
and the tiers it judges by are not the domain's, and nothing maps them (RR-48, RR-82, RR-54); heavy's done-check
guard is also not supplied (RR-73). Name maps and couplings for them are FW-20.
