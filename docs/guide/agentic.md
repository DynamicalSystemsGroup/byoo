# Getting started: an agentic process (agentic on the glossary)

> **Superseded.** This page describes byoo 0.1.0, the first mission's surface; `MISSION-2.md` replaces it (deliverable D-8). Here *operator* means the person who runs the service, whom Mission 2 calls the custodian.

An agentic process is one where agents do the work and a person accepts it. byoo's own practice is the example: an agent adds, revises and retires records, and waives a finding it may waive, each act carrying a justification and a log entry; only a person accepts a record, with an acceptance that is recorded as theirs. Here it runs on the glossary knowledge complex, whose canonical definitions only a person may sign off. This page takes you from nothing to a data product you keep up, with the pairing named `agentic-glossary`.

*As of version 0.1.0.* Each command below is run by a test, in an empty folder, and the results shown are the ones it saw. Lines of output marked `...` are left out. It is the same walk as the record of the finish line, `docs/agentic/use-path.md`, and a test checks that the two give the same commands. The records are the glossary entry's worked data, `lanterns`: an invented subject, lantern making, with no real source.

## Install

byoo 0.1.0 is not published. Install from a checkout of the repository, with Python 3.12, `uv` and `git`:

```sh
uv sync --frozen --all-packages
source .venv/bin/activate
```

## Who is who

Two identities act on the instance: `chief`, a person in the role `chief-engineer`, and `agent`, a machine in the role `ace` (an assistant agent). A binding file says so. The settings install the three pairings, keep the instance in a folder, and make `agent` the one who acts unless a command says `--actor chief`:

```sh
export BYOO_SURFACE_INSTALLED=scat,ant,agentic-glossary
export BYOO_SURFACE_STORE=./glossary-store
export BYOO_SURFACE_INSTANCE=glossary-1
export BYOO_SURFACE_BINDINGS=roles.json
export BYOO_ACTOR=agent
cat > roles.json <<'EOF'
{"bindings": [
 {"instance": "glossary-1", "subject": "chief", "actor": "Chief", "role": "chief-engineer"},
 {"instance": "glossary-1", "subject": "agent", "actor": "Agent", "role": "ace"}
]}
EOF
```

## Read the entries and choose

`entries` lists what is installed: SCAT (heavy), ANT (light) and agentic on the glossary, each accepted by assembly, with the seed it starts from:

```sh
byoo entries
```

```text
-
  name: scat
...
  name: agentic-glossary
  versions:
...
    process: byoo agentic process 0.1.0
    domain: Glossary domain entry (the glossary knowledge complex's published schema) 1+5216ac9b.1
  accepted: true
  reasons: []
...
  seeds:
    - lanterns
```

Each process states when and why to use it. Read the three, and compare how deep review goes:

```sh
byoo attributes --entry scat
```

```text
entry: scat
...
  how deep review goes:
    answer: A page reaches done only when SCAT's check of the page, run as if it were done, passes; ...
```

```sh
byoo attributes --entry ant
```

```text
entry: ant
...
  how deep review goes:
    answer: Light. ...
```

```sh
byoo attributes --entry agentic-glossary
```

```text
entry: agentic-glossary
attributes:
  who acts, agents or people:
    answer: Both, mostly agents. ...
...
  what a decision must carry to be admitted:
    answer: Every change to a record, every approval and every waiver carries its actor, a justification and a log entry, and lands both. ...
...
  how deep review goes:
    answer: Light per change, firm at acceptance. ...
...
  what is signed and by whom:
    answer: One thing: the chief engineer's acceptance of a record, a person's signature that lands in the process record. ...
...
```

There are four keys: *who acts, agents or people*; *what a decision must carry to be admitted*; *how deep review goes*; *what is signed and by whom*. Each has an answer and the declarations it cites. Choose agentic when an agent is to do most of the work and a person is to accept what matters, and cite the key you rely on in your reason.

## Start

The person starts the instance, with the reason:

```sh
byoo --actor chief start --entry agentic-glossary --seed lanterns --justification "agentic on glossary: agents do the work and a person accepts each canonical definition (who acts, agents or people)"
```

```text
act: start
version: ...
entry:
  action: @start
  actor: Chief
  role: chief-engineer
...
    content: agentic on glossary: agents do the work and a person accepts each canonical definition (who acts, agents or people)
...
```

The first state is admitted only if it is inside the glossary's state space; the `version` identifies it. Every record starts as a `draft`, except the one canonical definition the worked data shows signed off, which is `accepted`.

```sh
byoo state
```

```text
stage: 
records:
...
    status: draft
...
version: ...
digest: ...
```

```sh
byoo findings
```

```text
version: ...
...
      id: GLO-GAP
      record: https://example.org/glossary#aud-buyers__uses__t-wick
      tier: warning
...
    waived: false
...
      id: GLO-GAP
      record: https://example.org/glossary#aud-makers__uses__t-mantle
...
```

Two gaps: the makers use "mantle", and no source defines it; the buyers use "wick", and only a source they do not trust defines it. A `warning` refuses nothing, and may be waived.

## The agent works

The agent adds the definition of mantle from the handbook, which the makers trust. `add_entry` takes `record` (the name, an IRI), `type` and `fields`, and carries a `justification` and a `log-entry`:

```sh
byoo act add_entry --mode land --params '{"record": "https://example.org/glossary#t-mantle__defined_by__src-handbook", "type": "definition", "fields": {"boundedBy": ["https://example.org/glossary#t-mantle", "https://example.org/glossary#src-handbook"], "definition_text": "the fine mesh that glows white over the flame", "locator": "chapter 4", "uri": "definition.yaml#t-mantle__defined_by__src-handbook"}}' --justification "makers use mantle and no source defines it; the handbook, which they trust, does" --log-entry "added t-mantle__defined_by__src-handbook"
```

```text
landing:
  action: add_entry
  touched:
    - https://example.org/glossary#t-mantle__defined_by__src-handbook
  entry:
    action: add_entry
    actor: Agent
    role: ace
...
    attachments:
      - justification
      - log-entry
...
```

Then the makers' canonical definition of mantle, the face that joins what they trust, what they use and the definition. The agent writes it `inferred`: only a person makes it `explicit`.

```sh
byoo act add_entry --mode land --params '{"record": "https://example.org/glossary#aud-makers__t-mantle__src-handbook", "type": "canonical-definition", "fields": {"boundedBy": ["https://example.org/glossary#aud-makers__trusts__src-handbook", "https://example.org/glossary#aud-makers__uses__t-mantle", "https://example.org/glossary#t-mantle__defined_by__src-handbook"], "provenance": "inferred", "uri": "canonical_definition.yaml#aud-makers__t-mantle__src-handbook"}}' --justification "the makers trust the handbook, which defines mantle, so its reading is their canonical definition" --log-entry "added aud-makers__t-mantle__src-handbook"
```

```text
landing:
  action: add_entry
  touched:
    - https://example.org/glossary#aud-makers__t-mantle__src-handbook
...
      content: the makers trust the handbook, which defines mantle, so its reading is their canonical definition
...
```

The gap on mantle is gone from the findings the landing reports.

## Waive a finding

The agent waives the gap on wick. `waive` takes `rule` and `record`, and carries the reason:

```sh
byoo act waive --mode land --params '{"rule": "GLO-GAP", "record": "https://example.org/glossary#aud-buyers__uses__t-wick"}' --justification "buyers learn wick at the stall; no source they trust is in this review yet" --log-entry "waived GLO-GAP on aud-buyers__uses__t-wick"
```

```text
landing:
  action: waive
  touched: []
...
```

The finding stays in view, marked waived:

```sh
byoo findings
```

```text
version: ...
...
      record: https://example.org/glossary#aud-buyers__uses__t-wick
...
    waived: true
...
```

## The person's sign-off

A canonical definition is accepted, and signed off, only by the person. The agent's attempt is refused (status 3), with four parts, `kind`, `found`, `where` and `required`, and nothing is written:

```sh
byoo signoff --action accept --batch '["https://example.org/glossary#aud-makers__t-mantle__src-handbook"]' --params '{"to": "accepted", "by": "Agent", "at": "2026-12-24"}' --attachments '{"acceptance": "accepted"}' # exits 3
```

```text
{
  "outcome": "refused",
  "kind": "decider-not-allowed",
  "found": "role 'ace' tried the change",
  "where": "change draft to accepted (accept)",
  "required": "the decider, role 'chief-engineer'",
...
```

The person signs it off. One landing moves it to `accepted`, makes it `explicit` and writes who signed and when (`by`, `at`), and the acceptance lands as the person's attestation:

```sh
byoo --actor chief signoff --action accept --batch '["https://example.org/glossary#aud-makers__t-mantle__src-handbook"]' --params '{"to": "accepted", "by": "Chief", "at": "2026-12-24"}' --attachments '{"acceptance": "I read the handbook on mantle: this is the makers canonical definition"}'
```

```text
batch:
  - https://example.org/glossary#aud-makers__t-mantle__src-handbook
landed:
  landing:
    action: accept
...
      actor: Chief
      role: chief-engineer
...
        name: acceptance
        content: I read the handbook on mantle: this is the makers canonical definition
...
        attests: true
...
```

The names written as `by` and `at` are the person's word; the attestation's own actor and time are in the process record. An accepted record is not revised or retired: it is fixed forward by a new one.

## Try first

A change may be tried before it lands. The agent tries a page number for the locator of the definition, and leaves it for later. A trial writes nothing; it shows the change, the findings after, and the attachments a landing will still need:

```sh
byoo act revise_entry --mode trial --params '{"record": "https://example.org/glossary#t-mantle__defined_by__src-handbook", "fields": {"locator": "chapter 4, p. 52"}}'
```

```text
handle: ...
trial:
  action: revise_entry
...
        locator: chapter 4
...
        locator: chapter 4, p. 52
...
  pending_attachments:
    - justification
    - log-entry
  version: ...
```

## Export the product

The data product is rebuilt after every landing, in a folder next to the store:

```sh
byoo product
```

```text
instance: glossary-1
folder: ...
built: true
rebuilt: false
current: ...
files:
...
    name: product.md
...
    name: product.ttl
...
    name: manifest.json
...
```

`product.ttl` is the records and their provenance as Turtle; `product.md` is the same for a reader; `manifest.json` holds the state version, the digest and a checksum of each file. In `product.md`, under Landings, each landing names its actor, role and time and the words it carried: the agent's justifications and log entries, and the person's acceptance.

The trajectory gives the same, in order:

```sh
byoo trajectory
```

```text
version: ...
entries:
...
    action: waive
    actor: Agent
    role: ace
...
    action: accept
    actor: Chief
    role: chief-engineer
...
process_records:
...
```

## Come back another day

In a new terminal, give the same settings, then ask what is outstanding: the findings not waived, and the trials not landed. The agent's trial is there:

```sh
byoo outstanding
```

```text
version: ...
findings: []
trials:
  -
    handle: ...
    action: revise_entry
    actor: Agent
    role: ace
...
```

Land it by its `handle` (replace `HANDLE` with the one printed; it is written with `=` because a handle may start with `-`), with the words it carries:

```sh
byoo act revise_entry --mode land --trial=HANDLE --justification "the handbook gives mantle on p. 52; a page lets a reader check it" --log-entry "revised the locator of t-mantle__defined_by__src-handbook"
```

```text
landing:
  action: revise_entry
  touched:
    - https://example.org/glossary#t-mantle__defined_by__src-handbook
...
```

The product already carries the revision, rebuilt at the landing:

```sh
byoo product
```

```text
instance: glossary-1
...
rebuilt: false
...
```

And the trajectory says why each change was made, in the words each carried:

```sh
byoo trajectory
```

```text
version: ...
...
    action: revise_entry
...
process_records:
...
    content: the handbook gives mantle on p. 52; a page lets a reader check it
...
```

## Also offered

`retire_entry` takes `record`; `approve`, a decision under the person's mandate, appends to the process record only; `inspect` reads. `describe --entry agentic-glossary` lists every operation with the keys its `params` reads, and the [user guide](user.md) covers the rest. The [reference](../reference/README.md) is where the operations of each installed pairing are listed.
