# User guide

> **Superseded.** This page describes byoo 0.1.0, the first mission's surface; `MISSION-2.md` replaces it (deliverable D-8). Here *operator* means the person who runs the service, whom Mission 2 calls the custodian.

You are using an instance of a tool built from byoo: one pairing (a domain ontology that says what the state is, a process ontology that says what may be done) that an operator has installed and started for you. This guide says what you can do with an instance, when, and why a call is refused. It does not repeat what each operation takes: that is in the [reference](../reference/README.md).

Passages marked *as of version 0.1.0* describe behaviour that may change. The examples use the hotel-keys case, a public actor-network example, with the pairing named `ant`. Two roles appear: the **ethnographer** (a person) and the **scribe** (a machine). Another pairing has other roles and other actions, and its [reference page](../reference/README.md) lists them.

## Before you start

Your operator gives you the address of the service and a token that names you. Every command below is the `byoo` command line with that service, written `bs`:

```
export BYOO_SERVICE=<the address your operator gave you>
export BYOO_SURFACE_TOKEN=<your token>
bs() { byoo --service "$BYOO_SERVICE" "$@"; }
```

Where the examples say "as the scribe" or "as the ethnographer", set `BYOO_SURFACE_TOKEN` to that person's token first. The same operations are offered as tools to any MCP client under the names in the reference (`surface.state` is `state` here, `act.ingest` is `act ingest`), with the same arguments and the same answers.

Working alone on your own machine, with no service, the same commands run locally (`byoo --installed ant --store DIR ...`, see the getting-started guides) and need no bindings file: with none you hold every person role, so separation of duties needs a bindings file; the log records the role each act was made in, and a local actor's name is not checked.

Every call answers in one of three ways, and the exit status tells which:

| Answer | Exit status | Meaning |
|---|---|---|
| a result | 0 | it was done, tried or read |
| a refusal | 3 | the process or the domain said no: [read it](#reading-a-refusal) |
| an error | 4 | the surface said no, for instance an unknown name |

A refusal or an error is always printed as JSON. A result prints as indented text, or as JSON with `--json`. A command that does not parse exits 2. Results below are shortened with `...`.

## Set: choose a pairing and start

```
bs entries
bs attributes --entry ant
bs start --entry ant --seed hotel-keys --justification "first state, from the hotel-keys case"
```

`entries` lists the installed pairings, each `accepted: true` or refused with every reason. `attributes` is the pairing's own statement of when and why: who acts, what a decision must carry, how deep review goes, what is signed. Read it before you act. `start` admits the first state only if it is inside the domain's state space, and records the start with your words:

```
act: start
version: ...
entry:
  action: @start
  actor: Ana
  role: ethnographer
```

Your operator may have started the instance already. Then `start` answers the error `surface:instance-exists`, and you go on to read.

## Read

```
bs whoami            # your actor and role
bs state             # stage, records, version and digest
bs findings          # what the domain finds wrong, by tier, waived ones marked
bs outstanding       # findings not waived, and trials not yet landed
bs trajectory        # every landing and admission, in order, with who and when
bs pairing-version   # the pairing version the instance was made under, and the current one
```

A finding has a tier. In `ant`, tier-1 blocks, tier-2 may be waived, tier-3 advises:

```
findings:
  -
    finding:
      id: ANT-PROGRAM-CARRIED
      record: https://w3id.org/ant/cases/hotel-keys/program/take-key
      tier: tier-2
      ...
    waived: false
```

## Try, then land

Some actions are two acts: a trial that changes nothing and shows what would happen, then a landing by a person. `ingest` in `ant` is one. Put the candidate records in a file, `desk.json`:

```
{"source": "notes",
 "candidates": {"https://w3id.org/ant/cases/hotel-keys/actant/desk": {
   "type": "Actant",
   "fields": {"label": ["Front desk"],
              "description": ["The desk where a guest leaves the key."]},
   "scope": {"case": "hotel-keys"}}},
 "records": ["https://w3id.org/ant/cases/hotel-keys/actant/desk"]}
```

As the scribe, trial it:

```
bs act ingest --mode trial --params "$(cat desk.json)"
```

The result holds a `handle`, and a `trial` showing the `changes` it would make, the `findings` after, and `pending_attachments` listing `confirmation`, the one thing the landing must carry. Nothing was written. As the ethnographer, land the trial by its handle (written with `=` because a handle may start with `-`):

```
bs act ingest --mode land --trial=HANDLE --confirmation yes
```

The result is the landing: the entry in the trajectory, naming Ana and her role, and the new `version`. Which actions need a trial, who may land them and which attachments they carry are the pairing's rules, stated in `attributes` and on its reference page. A landing with no trial, or by the machine, is refused (`plan-without-person`); a landing without the attachment is refused (`declaration-unmet`).

An action that needs no trial lands in one call: `bs act edit_record --mode land --params '{"name": "...", "fields": {"label": ["A brass fob"]}}'`.

## Waive a finding

A finding at a waivable tier can be excused by a person, with their reason, and stays visible as waived. As the ethnographer, name the rule and the record from the finding:

```
bs act waive --mode land --params '{"rule": "ANT-PROGRAM-CARRIED", "record": "https://w3id.org/ant/cases/hotel-keys/program/take-key"}' --justification "the carrier is named in chapter 3"
```

`bs findings` then shows `waived: true` for it. Without `--justification` the landing is refused (`declaration-unmet`, naming the attachment). A tier-1 finding cannot be waived (`not-waivable`): change the records instead.

## Land many at once

To bring in a set, trial it whole and land it whole. Put the candidates in `set.json`, a list of `{"action": ..., "params": ...}`, one per record to bring in, then, as the scribe:

```
bs bulk-trial --candidates "$(cat set.json)"
```

Every candidate is trialled in order on the state as it is now. The result gives each candidate's outcome, `would land` or `refused` with the process's own refusal, then `lands: true` and one handle per candidate, or `lands: false` and no handle. Only an action that supports a trial can be in a set. As the ethnographer, land the handles, with the attachments each landing carries, one object per handle:

```
bs bulk-land --handles '["HANDLE1", "HANDLE2"]' --attachments '[{"confirmation": "yes"}, {"confirmation": "yes"}]'
```

The set lands as one act, one new version, and a trajectory entry for each candidate. If a candidate is refused at landing, none lands, and `bulk-land` exits 3 like any refusal (0 when the set landed). The body is JSON with outcome `result` and the base's refusal under `refused`. A `bulk-trial` exits 0 whether or not the set would land: read its `lands`.

## Review and promote

These depend on the pairing marking which record types are review flags, working material or interpretations. *As of version 0.1.0* `ant` marks none, so on hotel-keys the reads are empty and there is nothing to promote:

```
bs flags          # records marked as review flags: category, record, before and after
bs stale          # interpretations whose grounds are gone (orphaned) or changed after them (drifted)
bs deliverable    # the records that make up the deliverable, each marked current or not
```

For a pairing that does mark them, a person signs off a batch of flagged records with one landing, and promotes working material into the deliverable in two acts, like any trial and landing. These commands are shown by shape; they are not run on hotel-keys:

```
bs signoff --action ACTION --batch '["RECORD1", "RECORD2"]'
bs promote-trial --action ACTION --records '["RECORD1"]'
bs promote --handle=HANDLE
```

`signoff` takes every flag when `--batch` is left out. A status change signs one record: give a batch of that one record and the action's other parameters, as in `--params '{"to": "accepted"}'`. An action that lands only on a person's act on a trial is signed off on its trial: `--trial HANDLE`, the trial's own parameters landed. `promote-trial` lists what would enter the deliverable and what is left out as working material, with the reason.

## Snapshot and return

Before a change you may want to undo, keep the state under a name:

```
bs snapshot --name before-relabel --justification "before relabelling the fob"
bs snapshots
```

A snapshot records the state, its version and digest, and its findings, and is never moved or replaced: a second snapshot with the same name is refused (`surface:snapshot-exists`). To go back:

```
bs return --name before-relabel --justification "the relabelling was wrong"
```

A return restores the state and the pairing version as the snapshot held them, and keeps every record and trajectory entry made since: the waivers stay, the acts in between stay, and one entry (`@return`, with who and why) is added. The state then equals the snapshot's (the same digest); the version is new. A name that was never taken is `surface:unknown-snapshot`.

If the files of the store were edited directly, outside this command, every read and write is answered `surface:outside-change` until the operator admits the edit or returns to the last version written: see [When the store was changed outside the surface](operator.md#when-the-store-was-changed-outside-the-surface).

## Migrate to a revised pairing

When the operator installs a revised version of the pairing, look first, then migrate:

```
bs migrate-look --revision NAME
bs migrate --revision NAME --justification "move to the revision" --looked_at VERSION
```

`migrate-look` writes nothing. It shows the records the revision would change, hold or keep, the findings under it, and what would refuse the migration. `migrate` keeps a snapshot first, then admits the whole revised state or refuses it whole with its findings; where the revised pairing says how, records it cannot take are held, never dropped. `--looked_at` is the version you looked at, so the migration lands only if nothing has moved since. A revision the operator has not installed is `surface:not-installed`, and the error lists the names that are.

## Export

Every landing builds the instance's data product (the records in Turtle, a Markdown report and a manifest of checksums) into the product folder before the command returns. `bs product` states where that folder is, each file with its path, form, checksum and size, and the version it states; `bs export` builds it again now, for a change made outside the surface or to be sure. Neither changes the instance's state. If your operator has set no product folder, both answer `surface:not-installed` and name the setting; ask your operator where the product is published. `bs deliverable` reads the deliverable at the current version.

## Reading a refusal

A refusal has four parts that are the same for every pairing:

```
{
  "outcome": "refused",
  "kind": "plan-without-person",
  "found": "`ingest` landed with no trial",
  "where": "action `ingest`",
  "required": "a trial of the action first, and a person's act on it",
  ...
}
```

`kind` says what sort of no it is, `found` what the call did, `where` which action or record, `required` what would have been accepted. `cause` refines the kind and `detail` holds the evidence. Nothing is written when a call is refused. Work from `required`.

## What each refusal means

| Kind | What it means | What to do |
|---|---|---|
| `not-admissible` | the action is not allowed in the state the instance is in, or its subject does not exist | read `state`, then do what `required` names first |
| `not-permitted` | your role may not do this | have someone in a role that may do it; `required` often names the remedy; check yours with `whoami` |
| `guard-failed` | a condition the pairing checks is not met | read `found` for what the check returned, put that right, try again |
| `decider-not-allowed` | the move belongs to another role | ask the role `required` names |
| `not-waivable` | the finding is at a tier that cannot be waived | change the records so the finding goes |
| `undeclared-move` | the stage or status asked for is not one the process declares from here | read `required` for the stages it does declare |
| `machine-decides-person` | a machine supplied a signature or a decision that only a person may | the person does it |
| `actor-missing` | the action must record who acted and no actor reached it | sign in with a token that names you |
| `plan-without-person` | a trial-first action was landed with no trial, or the second act was not a person's | trial it, then have a person land the handle |
| `declaration-unmet` | a required attachment is missing, or one is given that is not allowed or not yours to give, or the action cannot be tried | add the attachment `detail` names, or use the role or mode `required` names |
| `not-in-state-space` | the change would leave the records outside what the domain accepts; `findings` lists why | correct the records named in `findings` |
| `state-changed` | the state moved since the trial was made | see [the version](#the-state-version-and-a-refused-landing) |

## What each error means

An error is the surface's own, not the process's. It has the same `found`, `where` and `required`.

| Error | What it means | What to do |
|---|---|---|
| `surface:unbound` | no role is bound to your identity on this instance | ask the operator to bind you |
| `surface:not-granted` | you have not been granted the capability to start, snapshot, return or migrate this instance | ask the operator for it |
| `surface:instance-exists` | the instance is already started | read it; do not start it again |
| `surface:unknown-snapshot` | no snapshot has that name | `bs snapshots` lists the names |
| `surface:snapshot-exists` | the name is taken | choose another; a snapshot is never moved |
| `surface:not-installed` | no installed pairing has that name | the error lists the names that are |
| `surface:bad-arguments` | the call is missing something it needs or has an argument the operation does not take | check the operation in the [reference](../reference/README.md) |
| `surface:version-moved` | the version you named with `--looked_at` is not the current one | look again, then act on the current version |
| `surface:outside-change` | the store's files were changed outside the surface, so every read and write is refused until the operator admits the change or returns to the last version written | ask the operator: see [the operator's guide](operator.md#when-the-store-was-changed-outside-the-surface) |
| `surface:busy` | other writers kept moving the state while this call tried to land | try again |

## The state version, and a refused landing

Every change to an instance, a landing, a waiver, a start, a snapshot, a return or a migration, makes a new **state version**: an identifier that is never reused. `state` shows the current version and a **digest**, which is equal for equal states: two versions can hold the same digest, as after a return.

A trial remembers the version it was made on. A landing of a trial is accepted only if the instance is still at that version, because the person landing it should be approving what they were shown, not something another act has since changed. If it moved, the landing is refused (`state-changed`), nothing is written, and the refusal lists what landed since in `since`:

```
{
  "outcome": "refused",
  "kind": "state-changed",
  "found": "the state's version at land (...) differs from the one the trial was made on (...)",
  "required": "a state unchanged since the trial, or a new trial",
  "since": [{"action": "edit_record", "actor": "Bo", "role": "ethnographer", ...}]
}
```

Read `since`, then trial again on the current state. `bs outstanding` marks each trial that has gone stale this way. A landing with no trial is judged on the state as it is, so it is not refused for this.
