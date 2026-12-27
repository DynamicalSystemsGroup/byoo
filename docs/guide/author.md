# Author guide

> **Superseded.** This page describes byoo 0.1.0, the first mission's surface; `MISSION-2.md` replaces it (deliverable D-8). Here *operator* means the person who runs the service, whom Mission 2 calls the custodian.

You are a tool maker. You write an **entry**: a domain ontology (what the state is), a process ontology (what may be done), the tiers that grade findings, and the functions that carry out its actions. byoo holds the mechanism and no policy, so every name you use, a role, a stage, a tier, is yours. This guide takes you from an empty file to an entry that assembles, runs and is found by name, shows what assembly says when it refuses, and says how an entry reaches a hosted service.

*As of version 0.1.0.* Each command and Python snippet below is run by a test, in an empty folder, and the results shown are the ones it saw; lines marked `...` are left out. You write against four contracts: the [process contract](../contracts/process-contract.md), the [domain contract](../contracts/domain-contract.md), the [coupling form](../contracts/coupling-constraints.md) and the [assembly checks](../contracts/assembly-checks.md). Their elements are cited by id: `PC-n` for the process side, `DC-n` for the domain side, `RR-n` for a reason assembly refuses for.

## The smallest entry

An entry is a bundle of five parts: a `name`, a `pairing`, `operations` (one function for each action that changes a record), a `judge` (a function that finds what is wrong in a state) and `versions`. The pairing holds the process ontology, the domain declaration, the tiers and what the two sides share. Install byoo from a checkout of the repository (it is not published), with Python 3.12 and `uv`:

```sh
uv sync --frozen --all-packages
source .venv/bin/activate
```

Run everything below in one shell, in an empty folder, with the virtual environment you just activated (byoo is installed in it) and `PYTHONPATH` set to `.`, as the first `export` below does, so that the module you write can be imported.

Write the entry as one module, `notes_entry.py`: one person role, one action that adds a note, and one rule, that a note has text.

```sh
cat > notes_entry.py <<'EOF'
from dataclasses import dataclass

from byoo.assembly import Pairing
from byoo.assembly.domain import Constraint, DomainDeclaration, FieldDecl, TypeDecl
from byoo.assembly.pair import PairDeclaration
from byoo.assembly.tiers import TierDecl, TierDeclaration
from byoo.process import (
    Action,
    AdmissibilityEntry,
    Attribute,
    Attribution,
    Effect,
    ProcessOntology,
    Role,
    RoleKind,
)
from byoo.step import Finding, WholeJudge


def silent(key):  # PC-33: a question you say nothing on is declared silent, with its reason
    return Attribute(key, silent=True, reason="a one-action example")


PROCESS = ProcessOntology(
    name="notes-process",  # PC-34: a name and a version others may cite
    version="1",
    roles=(Role("author", RoleKind.PERSON),),  # PC-20: roles are data, each a person or a machine
    actions=(
        # PC-13: an action says its effect and the record types it may write; PC-23: who must be named
        Action("add_note", Effect.RECORD, Attribution.REQUIRED, writes=("note",)),
    ),
    admissibility=(AdmissibilityEntry("add_note"),),  # PC-14: in every stage and status
    attributes=tuple(
        silent(k) for k in ("who-acts", "what-is-carried", "how-deep", "what-is-signed")
    ),
)

DOMAIN = DomainDeclaration(
    name="notes-domain",  # DC-14
    version="1",
    types=(TypeDecl("note", identity="by its name", fields=(FieldDecl("text"),)),),  # DC-1, DC-2
    constraints=(  # DC-9: an id, a kind, its tier and sense, then what it reads
        Constraint("note-text", "field-presence", "must", "hard", ("note",), (("note", "text"),)),
    ),
)

TIERS = TierDeclaration(  # PC-28: a tier says whether a finding at it blocks, can be waived, only advises
    (TierDecl(name="must", blocks=True, waivable=False, advisory=False),)
)
PAIRING = Pairing(PROCESS, DOMAIN, TIERS, PairDeclaration(operations=frozenset({"add_note"})))


def add_note(copy, params):  # the operation: it changes a trial copy, never the real state
    copy.records[params["name"]] = dict(params["record"])


def findings(copy):
    for name, rec in sorted(copy.records.items()):
        if rec.get("type") == "note" and not rec.get("text"):
            yield Finding(
                kind="constraint",  # a constraint (DC-9), a completeness rule or a coupling constraint
                id="note-text",  # the rule's id, as the domain declares it
                record=name,
                tier="must",
                sense="hard",
                message="no text",
                place="text",  # the field the finding is about
            )


@dataclass(frozen=True)
class Bundle:
    name: str
    pairing: Pairing
    operations: dict
    judge: object
    versions: dict


BUNDLE = Bundle(
    "notes",
    PAIRING,
    {"add_note": add_note},
    WholeJudge(findings),
    {"process": "notes-process 1", "domain": "notes-domain 1"},
)
EOF
```

The command line installs a bundle by `module:attribute`. The settings below are read from the environment: `BYOO_SURFACE_INSTALLED` is the bundle to serve, `BYOO_SURFACE_STORE` the folder where the instance's records are kept, `BYOO_SURFACE_INSTANCE` the name of the instance (one running state of an entry, created by the first `start`) and `BYOO_ACTOR` who you act as, the actor recorded on every act. `entries` assembles the bundle and says whether it was accepted:

```sh
export PYTHONPATH=.
export BYOO_SURFACE_INSTALLED=notes_entry:BUNDLE
export BYOO_SURFACE_STORE=./notes-store
export BYOO_SURFACE_INSTANCE=notes-1
export BYOO_ACTOR=ana
byoo entries
```

```text
-
  name: notes
  versions:
    process: notes-process 1
    domain: notes-domain 1
  accepted: true
  reasons: []
  note: check 3, pair, ran
  problems: []
  seeds: []
```

## Run it, and meet a refusal

`start` admits the first state. Then add a note with no text: the operation runs on a trial copy, your `judge` finds the hard finding that copy would have, and the base refuses the result because it lies outside the state space (`DC-16`). `--mode land` applies the action to the state; the other mode, `trial`, runs it on a copy and changes nothing, for actions that support a trial (yours does not). The refusal exits 3 and says what was found, where and what is required.

```sh
byoo start --entry notes --justification "first state"
byoo act add_note --mode land --params '{"name": "n1", "record": {"type": "note"}}' # exits 3
```

```text
  "outcome": "refused",
  "kind": "not-in-state-space",
  "found": "record `n1`: no text",
  "where": "constraint `note-text` on record `n1`",
...
```

With text, the note lands:

```sh
byoo act add_note --mode land --params '{"name": "n1", "record": {"type": "note", "text": "hello"}}'
```

```text
landing:
  action: add_note
  touched:
    - n1
...
```

```sh
byoo findings
```

```text
findings: []
```

`describe` lists the operations the surface offers for the entry, yours among them, as it does for every entry (the [reference](../reference/README.md) is generated from it):

```sh
byoo describe --entry notes
```

```text
    name: act.add_note
...
```

## Break it on purpose

Assembly accepts a pairing or refuses it with every reason it found, each as what was found, where and what is required. `check` prints the reasons and `assemble` raises `AssemblyError` with the same text. A reason is named `RR-n`. Take away one of the four statements every process entry makes of when and why to choose it (`PC-33`, refused as `RR-80`):

```python
from dataclasses import replace

from byoo.assembly import check
from notes_entry import PAIRING

process = replace(PAIRING.process, attributes=PAIRING.process.attributes[:3])
print(check(replace(PAIRING, process=process)))
```

```output
RR-80: found no statement for the key `what-is-signed`; at check 1, process ontology, attributes, key what-is-signed; required the key answered with at least one citation, or declared silent with its reason.
check 3, pair, did not run: check 1 or check 2 rejected its instance, and a pair cannot be judged when a side is malformed
```

Check 3, which judges the pair, runs only when check 1 (the process side) and check 2 (the domain side) both accept. Declare no operation for the action:

```python
from dataclasses import replace

from byoo.assembly import check
from byoo.assembly.pair import PairDeclaration
from notes_entry import PAIRING

print(check(replace(PAIRING, pair=PairDeclaration())))
```

```output
RR-50: found action `add_note` that changes a record and has no operation on the domain side; at check 3, pair, action add_note; required one domain operation per such action.
check 3, pair, ran
```

Refusals of actions at run time carry the same three parts and one of a closed set of kinds (`PC-25`); the [user guide](user.md) explains each.

## What you declare

Each row is a part of the entry and the contract elements behind it. The base holds some elements itself and you meet them as refusals: they are marked "base".

| Part | You state | Elements |
|---|---|---|
| Process state | which fields of a record are process state; the record types that carry a status, with an ordered status set, its least element and an initial status; each status change as an action; X_P is a factor of its own | `PC-1`, `PC-2`, `PC-3`, `PC-4`, `PC-5`, `PC-6` |
| Stages | the stage set, the unrecorded stage, transitions as tuples with a decider; a predicate is a detect, which only advises and never moves state (base), read by a reader function you supply, or a person, who says it | `PC-7`, `PC-8`, `PC-9`, `PC-10`, `PC-11`, `PC-12` |
| Actions | each declared action with its effect, the record types it may write, its attachments and whether it supports plan mode; the admissibility table, its exemptions, the actions open everywhere; guards on a move and what a guard may ask the domain side, including a check under a status it does not yet have | `PC-13`, `PC-14`, `PC-15`, `PC-16`, `PC-17`, `PC-18`, `PC-19` |
| Roles and permissions | roles with a kind; a machine role may propose and never decide (base); permissions with who enforces them; attribution; the words addressed to each role; the closed kinds of refusal (base); a signature, and the guidance version it may name; attachments | `PC-20`, `PC-21`, `PC-22`, `PC-23`, `PC-24`, `PC-25`, `PC-26`, `PC-27`, `PC-32` |
| Tiers and landing | tiers and which can be waived, waivers as process records, plan mode, and atomic apply (base): a landing is whole or refused, and refused if the state changed since the trial | `PC-28`, `PC-29`, `PC-30`, `PC-31` |
| What a chooser reads | the four when-and-why attributes, each answered with citations or declared silent; the name and version of the process ontology; the name map, which lets one process ontology pair with a domain it was not written for | `PC-33`, `PC-34`, `PC-35` |
| Types and references | record types, fields, value sets, references, records with several references | `DC-1`, `DC-2`, `DC-3`, `DC-4`, `DC-5` |
| Edges and scopes | edge types, scope dimensions, identity shared across scopes | `DC-6`, `DC-7`, `DC-8` |
| Rules | constraints with a kind, sense and tier, from a closed set of kinds; completeness rules; the locality of each rule | `DC-9`, `DC-10`, `DC-11`, `DC-15` |
| Guidance and limits | templates and guidance the base delivers and never reads; no process state in the domain; the domain's name and version; the base refuses a result outside the state space (base) | `DC-12`, `DC-13`, `DC-14`, `DC-16` |

The pair declaration carries what the two sides share: the operations, the guards and readers, the name map and, if the entry wants one, a coupling of process state to a domain rule. An entry that declares no coupling is accepted and runs as two independent factors; the [coupling form](../contracts/coupling-constraints.md) says how to declare one.

## What assembly refuses

Every reason below is one way a declaration is refused. Read the reason's row in the [assembly checks](../contracts/assembly-checks.md) for its exact condition and the broken instance that shows it.

| Check | What is wrong | Reasons |
|---|---|---|
| 1, process | a transition names no declared stage, two transitions share an id, a declared stage no transition enters, transitions exist with no stages, or a predicate kind or direction is outside the closed sets | `RR-1`, `RR-2`, `RR-3`, `RR-4`, `RR-5` |
| 1, process | a decider is undeclared or missing, a person's act has only machine deciders, a role has no kind, a name is declared twice | `RR-6`, `RR-7`, `RR-8`, `RR-9`, `RR-74` |
| 1, process | a detect predicate names a reader you do not supply, or moves state itself | `RR-10`, `RR-11` |
| 1, process | a status set has no order, no least element or a repeated value; the initial status or a status change names a status outside it; a status field is malformed | `RR-12`, `RR-13`, `RR-14`, `RR-15`, `RR-16`, `RR-17`, `RR-90` |
| 1, process | an admissibility entry, exemption or always-open action names something undeclared; a plan-mode default is unsupported; a record-changing action lists no record type it may write | `RR-18`, `RR-19`, `RR-20`, `RR-21`, `RR-22`, `RR-23`, `RR-84` |
| 1, process | a permission rule names something undeclared; an enforcement mode, attribution or attachment requirement is missing; an attachment is declared twice, or an attestation a machine may supply | `RR-24`, `RR-25`, `RR-76`, `RR-77` |
| 1, tiers | a waivable tier has no waiver rule, a rule sits on a tier that cannot be waived, the tier set has no order or states nothing, a tier is repeated, a waiver rule names what its action does not declare | `RR-26`, `RR-27`, `RR-28`, `RR-72`, `RR-85` |
| 1, attributes | a required attribute key is neither answered with citations nor declared silent, or a citation is of a kind outside the closed set | `RR-80`, `RR-81` |
| 2, domain | type keys repeat, a type has no identity, a field's kind or value set is wrong, a template names no type | `RR-29`, `RR-30`, `RR-31`, `RR-32` |
| 2, domain | a reference names no type, has no role name or cardinality; an edge type has no end pair or an undeclared opposite | `RR-33`, `RR-34`, `RR-35`, `RR-36`, `RR-37`, `RR-38` |
| 2, domain | a scope is undeclared or a shared identity rests on nothing | `RR-39`, `RR-40` |
| 2, domain | a constraint or completeness rule has a kind, tier or sense outside the closed sets, names an undeclared type, field or edge, or declares process state; ids repeat; locality or the existence setting is malformed | `RR-41`, `RR-42`, `RR-43`, `RR-44`, `RR-45`, `RR-46`, `RR-47`, `RR-78`, `RR-79`, `RR-86`, `RR-87`, `RR-88` |
| 3, pair | a name the process uses does not resolve on the domain side, read through the name map (a status-bearing type, a listed field, a written type, a check, a tier); a hard rule sits at a tier that can be waived; a name map target does not exist or sends on to another name | `RR-48`, `RR-49`, `RR-51`, `RR-54`, `RR-55`, `RR-82`, `RR-83`, `RR-89` |
| 3, pair | an action that changes a record has no operation; a guard asks what the contract does not allow, or for a status outside the set, or names no function you supply; two functions share a name; an exemption's action cannot keep a status; a status-changing action has no change behind it | `RR-50`, `RR-52`, `RR-53`, `RR-73`, `RR-75`, `RR-69`, `RR-70` |
| 3, pair | a coupling repeats an id, names what is undeclared, reads a type with no status, names a status or tier outside the sets, has a kind or direction outside the closed sets or no reason; a ladder has a rung stricter than its rule, two rungs at one status, a silent rung above the threshold, or a rung on a hard rule that changes its tier; a derived value is also written by an action; two laws of one kind sit on one rule | `RR-56`, `RR-57`, `RR-58`, `RR-59`, `RR-60`, `RR-61`, `RR-62`, `RR-63`, `RR-64`, `RR-65`, `RR-66`, `RR-67`, `RR-68`, `RR-71` |

## Register the entry and reach a service

An entry is **registered** when its distribution declares the bundle in the entry-point group `byoo_surface.entries`. Write a `pyproject.toml` beside `notes_entry.py`, build the distribution as you build any Python distribution and install it:

```toml
[project]
name = "byoo-notes"
version = "0.1.0"
requires-python = ">=3.12"
dependencies = ["byoo>=0.1.0,<0.2"]

[project.entry-points."byoo_surface.entries"]
notes = "notes_entry:BUNDLE"
```

The command line then finds it by the name: `byoo --installed notes entries` is the `entries` command above with the name in place of `module:attribute`. The surface imports no entry, and the entry imports no surface: it reads your bundle by its parts. A catalogue of entries, the registries of process and of domain ontologies, is not part of this version of the guide.

**A hosted service.** A hosted service serves only the pairings its operator installed, and has no operation for adding one. You assemble and check your entry with the base's own interface, as above, then give the operator the name of your distribution or the `module:attribute` reference. The operator makes it importable, adds it to `BYOO_SURFACE_INSTALLED` and restarts the service; the [operator guide](operator.md#how-an-authors-entry-reaches-a-hosted-service) has the steps. A pairing the service refuses to offer is listed, with its reasons, by `surface.entries`.
