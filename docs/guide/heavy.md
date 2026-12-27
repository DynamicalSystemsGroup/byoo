# Getting started: a heavy process (SCAT)

> **Superseded.** This page describes byoo 0.1.0, the first mission's surface; `MISSION-2.md` replaces it (deliverable D-8). Here *operator* means the person who runs the service, whom Mission 2 calls the custodian.

A heavy process is one where people decide and sign, and the process refuses what its rules do not allow. SCAT's is the example: a page moves from `stub` through `draft` to `done`, a person signs each change, and a page reaches `done` only when its check passes. This page takes you from nothing to a first data product on it, with the entry named `scat`.

*As of version 0.1.0.* Each command below is run by a test, in an empty folder, and the results shown are the ones it saw. Lines of output marked `...` are left out.

## What is offered

Only two of SCAT's actions run through the surface: `stub` (make a page) and `set_status` (move a page's status, with a signature). SCAT's other actions that change pages are **not offered**: a page's body is not carried through the surface, so you cannot write a page's fields, rows or links here. Its reads are offered (`describe` lists them). Use this page to learn the process, its refusals and the product; the writing stays in SCAT.

## Install

byoo 0.1.0 is not published. Install from a checkout of the repository, with Python 3.12, `uv` and `git`:

```sh
uv sync --frozen --all-packages
source .venv/bin/activate
```

Everything below uses the `byoo` command from that environment. Three settings keep it short: the entry to install, the folder that holds the instance, and the instance's name.

```sh
export BYOO_SURFACE_INSTALLED=scat
export BYOO_SURFACE_STORE=./scat-store
export BYOO_SURFACE_INSTANCE=scat-1
```

## Read the entry first

These need no instance and no identity. `entries` shows that SCAT is installed, its versions and the seed it starts from:

```sh
byoo entries
```

```text
-
  name: scat
  versions:
    process: SCAT lifecycle 0.2.0
    domain: SCAT ontology 0.3.0
  accepted: true
  reasons: []
...
  seeds:
    - small
```

`attributes` is the entry's own statement of when and why to use it. Read it before you choose heavy, and cite it in your reason:

```sh
byoo attributes --entry scat
```

```text
entry: scat
attributes:
  who acts, agents or people:
    answer: Both. The person roles (the organiser and the coder) decide the stage moves; ...
...
  what a decision must carry to be admitted:
    answer: A status change carries a person's signature; ...
...
  how deep review goes:
    answer: A page reaches done only when SCAT's check of the page, run as if it were done, passes; ...
...
  what is signed and by whom:
    answer: A status change: a person's signature, an attestation, lands with it. Leaving done is the coder's.
...
```

There are four keys: *who acts, agents or people*; *what a decision must carry to be admitted*; *how deep review goes*; *what is signed and by whom*. Each has an answer and the elements it cites. A reason that cites them names the key and says what you take from it, for example: "heavy, because a person must sign every status change (what is signed and by whom) and a page cannot reach done unchecked (how deep review goes)".

`describe` lists every operation with the keys its `params` reads. For `stub`, `name` and `type` are required:

```sh
byoo describe --entry scat
```

```text
    name: act.stub
...
        description: the parameters handed to the action's operation, as given. It reads these members: `name` (required): ...
...
```

## Start

```sh
byoo start --entry scat --seed small --justification "heavy: a person signs each status change (what is signed and by whom)"
```

```text
act: start
version: ...
entry:
  action: @start
  actor: ...
  role: coder
```

The first state is admitted only if it is inside the domain's state space, and your words are recorded with it. The `version` identifies this state; every change makes a new one. You act as your operating system user, in a person role (`coder`).

```sh
byoo state
```

```text
stage: code
records:
  concern/quick-checkout.md:
    type: concern
    status: done
...
  stakeholder/funders.md:
    type: stakeholder
    status: stub
...
version: ...
digest: ...
```

## Land an action: make a page

```sh
byoo act stub --mode land --params '{"name": "late-returns", "type": "concern"}'
```

```text
landing:
  action: stub
  touched:
    - concern/late-returns.md
  entry:
    action: stub
    actor: ...
    role: coder
```

## Land an action with its attachment: move a status

`set_status` takes `record` and `to`, and a required attachment, the `signature` of the person making the change:

```sh
byoo act set_status --mode land --params '{"record": "stakeholder/funders.md", "to": "draft"}' --signature "signed: the page is started"
```

```text
landing:
  action: set_status
  touched:
    - stakeholder/funders.md
...
    attachments:
      - signature
...
        message: field `description`: missing (required once the page is done)
...
```

The landing carries a finding: a page needs a `description` before it can be `done`.

## Read a refusal

Try to finish the page. The process refuses, with four parts: `kind`, `found`, `where`, `required`. The command exits with status 3.

```sh
byoo act set_status --mode land --params '{"record": "stakeholder/funders.md", "to": "done"}' --signature "signed: finished" # exits 3
```

```text
{
  "outcome": "refused",
  "kind": "guard-failed",
  "found": "1 error(s) would stand at status done; status unchanged",
  "where": "status change reach-done: draft to done",
  "required": "no error at that status",
  "cause": "done-check",
...
      "what": "missing on a page with status: done",
...
```

That is the done guard: a page reaches `done` only when SCAT's check passes. Nothing was written. The page's body is not carried through the surface, so the description cannot be added here; in SCAT you add it to the page and then set the status.

## Export the product

The data product is rebuilt after every landing, in a folder next to the store. `product` names it and its files:

```sh
byoo product
```

```text
instance: scat-1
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

`product.ttl` is the records and their provenance as Turtle; `product.md` is the same for a reader; `manifest.json` holds the state version, the digest and a checksum of each file. In `product.md`, under Landings, each landing names its actor, role and time and the words it carried, here your signatures.

## Who may do what

With no binding file, as above, you hold every person role: the same user is the coder and the organiser. To separate the people and the assistant, an operator writes a binding file. This one binds the coder `cora`, the organiser `olga` and the assistant `bot` (a machine) on a second instance:

```sh
cat > roles.json <<'EOF'
{"bindings": [
 {"instance": "scat-2", "subject": "cora", "actor": "Cora", "role": "coder"},
 {"instance": "scat-2", "subject": "olga", "actor": "Olga", "role": "organiser"},
 {"instance": "scat-2", "subject": "bot", "actor": "Bot", "role": "assistant"}
]}
EOF
export BYOO_SURFACE_BINDINGS=roles.json
export BYOO_SURFACE_STORE=./scat-roles
export BYOO_SURFACE_INSTANCE=scat-2
byoo --actor cora start --entry scat --seed small --justification "first state"
```

```text
act: start
version: ...
entry:
  action: @start
  actor: Cora
  role: coder
```

Moving a `done` page out of `done` is the coder's. The organiser's attempt is refused, because the move belongs to another role:

```sh
byoo --actor olga act set_status --mode land --params '{"record": "concern/quick-checkout.md", "to": "draft"}' --signature "olga" # exits 3
```

```text
{
  "outcome": "refused",
  "kind": "decider-not-allowed",
  "found": "role 'organiser' tried the change",
  "where": "change done to draft (leave-done)",
  "required": "the decider, role 'coder'",
...
```

The assistant's is refused too, because it may never move a page out of `done`:

```sh
byoo --actor bot act set_status --mode land --params '{"record": "concern/quick-checkout.md", "to": "draft"}' --signature "bot" # exits 3
```

```text
{
  "outcome": "refused",
  "kind": "not-permitted",
  "found": "role 'assistant' may not `set_status` at stage `code` from status `done` to status `draft`",
...
```

The coder may:

```sh
byoo --actor cora act set_status --mode land --params '{"record": "concern/quick-checkout.md", "to": "draft"}' --signature "Cora reopens it"
```

```text
landing:
  action: set_status
  touched:
    - concern/quick-checkout.md
  entry:
    action: set_status
    actor: Cora
    role: coder
...
```

## Next

Hosting an instance for several people is the [operator guide](operator.md); the commands to read and operate an instance are in the [user guide](user.md); every operation of SCAT is in the [reference](../reference/scat.md).
