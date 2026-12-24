# The registry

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

The versions are in the descriptors, and `tests/registry/test_registry_catalogue.py` checks each against its
entry's declaration.

## Reading it

`byoo_registry.catalogue.read()` reads every descriptor and imports nothing: an entry is listed, found and its
attributes read without being operated. On the catalogue it returns, `listed(kind)` gives one list, `find(kind,
name, version)` one entry (a name or version not listed is refused, naming what is listed), and `pairing_of(process,
domain)` the pairing listed for two entries, found by their names and versions (OD-A0-3). `declared(reference)`
imports the declaration a descriptor names. An operator installs a pairing by its `installs` name:
`byoo-surface --installed agentic-glossary`.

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
- **The sign-off coupling**, `SIGNOFF-BY-ATTESTATION`, is the one law of X_P over X_D, declared on the pairing and
  graded by the base's evaluator. The glossary holds that an explicit canonical definition carries `signedOffBy`
  and `signedOffAt` (`GLO-SIGNOFF`), and that only a person makes a face explicit. The coupling is a ladder on
  `GLO-SIGNOFF` read at the face's status: at `draft` the rule holds as the glossary states it, so an agent who
  makes a face explicit with no sign-off is refused; at `accepted` it is silent. The chief engineer's `accept` of
  a face is its sign-off: the operation makes the face explicit, and his acceptance lands in X_P with who and when,
  which is what `signedOffBy` and `signedOffAt` would say. Without the coupling that acceptance is refused by the
  domain (`tests/registry/test_registry_pairing.py`).
- **Why a ladder.** R-N7 (`docs/registry/readings.md`) proposed CC-3's threshold, which makes a constraint
  required from a status. Here the person's act relaxes a domain rule at the top status instead, which a threshold
  cannot say and a ladder's silent rung can. CC-11's closed form reads a status, never a signature, so the law
  reads the face's status, which only the person's acceptance moves.
- **Stated differences.** A face an agent writes explicit with both sign-off fields filled is a valid record of
  the domain at `draft`: that the fields name a person is the domain's claim, not an attestation. An accepted
  face holds its sign-off in X_P, not in `signedOffBy` and `signedOffAt`, so the complex's own tool would report it.
  The coupling is judged whole, over all the findings of a state (OD5 (a)); it is record-local by nature (R-N27).
- **The operations** act on records held as plain values (the record's type key, its status and its fields):
  `add_entry` adds one as a draft, `revise_entry` changes its fields, `retire_entry` removes it, `accept` moves its
  status (and makes a face explicit). `approve` and `waive` append to X_P only. The seed `lanterns` is the glossary
  entry's worked data, its signed-off face seeded as accepted.

## The matrix

All nine pairings of the three process entries and the three domain entries are tried, and each outcome is
recorded in `docs/registry/matrix.md`, which `tests/registry/test_matrix.py` renders and compares exactly. Three
assemble: `scat` and `agentic-glossary` with their couplings, `ant` with none. The other six are tried with the
default construction and refused, each with every reason: the record types the process writes and the tiers it
judges by are not the domain's, and nothing maps them (RR-48, RR-82, RR-54); heavy's done-check guard is also not
supplied (RR-73). Name maps and couplings for them are FW-20.
