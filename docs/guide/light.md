# Getting started: a light process (ANT)

> **Superseded.** This page describes byoo 0.1.0, the first mission's surface; `MISSION-2.md` replaces it (deliverable D-8). Here *operator* means the person who runs the service, whom Mission 2 calls the custodian.

A light process is one where records are made and edited freely, and a person reviews only what is brought in as a batch. ANT's is the example, over actor-network records: a scribe (a machine) or an ethnographer (a person) makes and edits records; a batch is tried first and lands only on the ethnographer's confirmation. This page takes you from nothing to a first data product on it, with the entry named `ant`.

*As of version 0.1.0.* Each command below is run by a test, in an empty folder, and the results shown are the ones it saw. Lines of output marked `...` are left out. The records are the hotel-keys case, a public actor-network example from ant-rdf at d71b34e, licensed CC-BY-4.0 and credited to its authors.

## Install

byoo 0.1.0 is not published. Install from a checkout of the repository, with Python 3.12, `uv` and `git`:

```sh
uv sync --frozen --all-packages
source .venv/bin/activate
```

Everything below uses the `byoo` command from that environment. Three settings keep it short: the entry to install, the folder that holds the instance, and the instance's name.

```sh
export BYOO_SURFACE_INSTALLED=ant
export BYOO_SURFACE_STORE=./ant-store
export BYOO_SURFACE_INSTANCE=ant-1
```

## Read the entry first

These need no instance and no identity. `entries` shows that ANT is installed and the seed it starts from:

```sh
byoo entries
```

```text
-
  name: ant
  versions:
...
  accepted: true
  reasons: []
...
  seeds:
    - hotel-keys
```

`attributes` is the entry's own statement of when and why to use it. Read it before you choose light, and cite it in your reason:

```sh
byoo attributes --entry ant
```

```text
entry: ant
attributes:
  who acts, agents or people:
    answer: Both. The scribe, a machine, reads, runs the dry run of an ingest, uploads inscriptions and creates and edits records. The ethnographer, a person, confirms an ingest batch, removes records and waives findings.
...
  what a decision must carry to be admitted:
...
  how deep review goes:
    answer: Light. A person reviews an ingest batch as a whole, from its dry run, before it lands; ...
...
  what is signed and by whom:
    answer: One thing: the ethnographer's confirmation of an ingest batch, a signature that lands in the process record. ...
...
```

There are four keys: *who acts, agents or people*; *what a decision must carry to be admitted*; *how deep review goes*; *what is signed and by whom*. Each has an answer and the elements it cites. A reason that cites them names the key and says what you take from it, for example: "light, because records made one at a time are not reviewed and only an ingest batch needs a person's confirmation (how deep review goes)".

`describe` lists every operation with the keys its `params` reads. ANT offers `ingest`, `upload`, `create_record`, `edit_record`, `remove_record` and `waive`, and the reads `verify`, `compile` and `query`:

```sh
byoo describe --entry ant
```

```text
    name: act.create_record
...
        description: the parameters handed to the action's operation, as given. It reads these members: `name` (required): the name of the record; `record` (required): ...
...
```

## Start

```sh
byoo start --entry ant --seed hotel-keys --justification "light: only an ingest batch needs a person's confirmation (how deep review goes)"
```

```text
act: start
version: ...
entry:
  action: @start
  actor: ...
  role: ethnographer
```

The first state is admitted only if it is inside the domain's state space, and your words are recorded with it. The `version` identifies this state; every change makes a new one. You act as your operating system user, in a person role (`ethnographer`), so on your own machine you can do what both roles do: how to separate them is in the [heavy path](heavy.md#who-may-do-what).

```sh
byoo state
```

```text
stage: 
records:
  https://w3id.org/ant/cases/hotel-keys/actant/fob:
    type: Actant
...
version: ...
digest: ...
```

## Land an action, and read a refusal

Make a record. Its `name` is its identifier; `record` holds `type`, `fields` and `scope`. This one has no description, and the domain says no (status 3). The refusal has four parts, `kind`, `found`, `where` and `required`:

```sh
byoo act create_record --mode land --params '{"name": "https://w3id.org/ant/cases/hotel-keys/actant/lobby", "record": {"type": "Actant", "fields": {"label": ["Lobby"]}, "scope": {"case": "hotel-keys"}}}' # exits 3
```

```text
{
  "outcome": "refused",
  "kind": "not-in-state-space",
  "found": "record `https://w3id.org/ant/cases/hotel-keys/actant/lobby`: ant:Actant must have exactly one dcterms:description; ...
...
  "required": "no hard finding that the state before did not have: constraint `ANT-ACTANT-IDENTITY`",
...
```

Nothing was written. Give it the description it needs:

```sh
byoo act create_record --mode land --params '{"name": "https://w3id.org/ant/cases/hotel-keys/actant/lobby", "record": {"type": "Actant", "fields": {"label": ["Lobby"], "description": ["Where guests wait."]}, "scope": {"case": "hotel-keys"}}}'
```

```text
landing:
  action: create_record
  touched:
    - https://w3id.org/ant/cases/hotel-keys/actant/lobby
  entry:
    action: create_record
    actor: ...
    role: ethnographer
...
```

`edit_record` takes `name` and `fields` (a field's new list of values; an empty list removes the field):

```sh
byoo act edit_record --mode land --params '{"name": "https://w3id.org/ant/cases/hotel-keys/actant/fob", "fields": {"label": ["A brass fob"]}}'
```

```text
landing:
  action: edit_record
  touched:
    - https://w3id.org/ant/cases/hotel-keys/actant/fob
...
```

## Try, then land, with the attachment

An ingest brings in a batch, and is two acts: a trial that writes nothing, then a landing that carries the person's confirmation. Landing it with no trial is refused:

```sh
byoo act ingest --mode land --params '{"candidates": {"https://w3id.org/ant/cases/hotel-keys/actant/desk": {"type": "Actant", "fields": {"label": ["Front desk"], "description": ["The desk where a guest leaves the key."]}, "scope": {"case": "hotel-keys"}}}}' # exits 3
```

```text
{
  "outcome": "refused",
  "kind": "plan-without-person",
  "found": "`ingest` landed with no trial",
...
```

Try it:

```sh
byoo act ingest --mode trial --params '{"candidates": {"https://w3id.org/ant/cases/hotel-keys/actant/desk": {"type": "Actant", "fields": {"label": ["Front desk"], "description": ["The desk where a guest leaves the key."]}, "scope": {"case": "hotel-keys"}}}}'
```

```text
handle: ...
trial:
  action: ingest
...
  touched:
    - https://w3id.org/ant/cases/hotel-keys/actant/desk
...
```

The trial shows what would change, and the findings after. Land it by its `handle` (replace `HANDLE` with the one printed; it is written with `=` because a handle may start with `-`), carrying the confirmation:

```sh
byoo act ingest --mode land --trial=HANDLE --confirmation "yes, these"
```

```text
landing:
  action: ingest
  touched:
    - https://w3id.org/ant/cases/hotel-keys/actant/desk
  entry:
    action: ingest
...
    attachments:
      - confirmation
...
```

## Read a finding and waive it

The records so far leave findings, each with a tier: tier-1 blocks and cannot be waived, tier-2 may be waived by a person, tier-3 advises.

```sh
byoo findings
```

```text
version: ...
...
findings:
  -
    finding:
      kind: completeness rule
      id: ANT-PROGRAM-CARRIED
...
      tier: tier-2
...
    waived: false
...
```

A waiver needs the person's reason, as the attachment `justification`. Without it the landing is refused:

```sh
byoo act waive --mode land --params '{"rule": "ANT-PROGRAM-CARRIED", "record": "https://w3id.org/ant/cases/hotel-keys/program/take-key"}' # exits 3
```

```text
{
  "outcome": "refused",
  "kind": "declaration-unmet",
  "found": "required attachment `justification` missing",
  "where": "action `waive`",
...
```

With it, the finding stays visible and is marked waived:

```sh
byoo act waive --mode land --justification "the carrier is named in chapter 3" --params '{"rule": "ANT-PROGRAM-CARRIED", "record": "https://w3id.org/ant/cases/hotel-keys/program/take-key"}'
```

```text
landing:
  action: waive
...
    attachments:
      - justification
...
```

```sh
byoo findings
```

```text
version: ...
...
    waived: true
...
```

## Export the product

The data product is rebuilt after every landing, in a folder next to the store. `product` names it and its files:

```sh
byoo product
```

```text
instance: ant-1
folder: ...
built: true
rebuilt: false
current: ...
version: ...
files:
...
    name: product.md
...
    name: product.ttl
...
    name: manifest.json
...
```

`product.ttl` is the records and their provenance as Turtle; `product.md` is the same for a reader; `manifest.json` holds the state version, the digest and a checksum of each file. In `product.md`, under Landings, each landing names its actor, role and time and the words it carried: the confirmation of the ingest, and the justification of the waiver, "the carrier is named in chapter 3".

## Also offered

`upload` takes `name` and `record` for inscriptions, immutable mobiles and fluid objects (not actants: it refuses those with `declaration-unmet`); `remove_record` takes `name`. They are not run on this page. The [user guide](user.md) covers bulk landings, snapshots and the rest; every operation of ANT is in the [reference](../reference/ant.md).
