# ANT's light process

The process entry of ANT's pairing: `packages/ant-entry/src/ant_entry/process.py`, with its provisional
attributes in `attributes.py`. It is declared in the base's process contract (`docs/contracts/process-contract.md`)
and changes nothing in the base. The tables below are read by `tests/ant/test_process_entry.py`, which fails
when one of them and the entry disagree.

| | |
|---|---|
| **Source practice** | ant-rdf at `d71b34e` (public, CC0 and CC-BY-4.0): `CLAUDE.md` ("Permissions"), `.claude/settings.json`, `docs/facilitation.md`, the ant-ingest skill, `src/ant_rdf/ingest.py` |
| **Requirements** | WP6 R-6 (`tests/ant/test_process_entry.py`), R-7 (`tests/mechanics/test_shapes.py`, light), R-8 (`tests/ant/test_attributes.py`) |
| **Decisions** | OD5 (a): the confirmation is an attestation landing in X_P. OD6 (a): two roles, and the harness's allow and deny lists as permission rules enforced by the base. Defaults 3, 4 and 5 of the scope |

The process is stageless: it declares no stage, no transition and no status scheme, and every admissibility
entry is unconditional (WP5f's stageless rule). The reading actions are always admissible.

## Roles

| Role | Kind | Does |
|---|---|---|
| `ethnographer` | person | confirms an ingest batch, removes records, waives findings with a justification |
| `scribe` | machine | reads, runs the dry run of an ingest, uploads inscriptions, creates and edits records |

"Scribe" is ant-rdf's own word for the assistant (`docs/facilitation.md`); the scope's OD6 calls the same
role "an assistant".

## Actions

The record types are the local names of the classes of ant-rdf's core vocabulary
(`ontology/material-semiotics-core.ttl`). None of the classes the scope does not carry (default 7: `Scope`,
`Analysis`, `AnalysisReport`, and the waiver class) is written by any action.

| Action | Effect | Attribution | Writes | Attachments | Trial | Trial by default |
|---|---|---|---|---|---|---|
| `verify` | read | none | none | none | no | no |
| `compile` | read | none | none | none | no | no |
| `query` | read | none | none | none | no | no |
| `ingest` | record | required | `Network`, `Actant`, `Translation`, `Problematization`, `Interessement`, `Enrolment`, `Mobilization`, `Perspective`, `Characterization`, `Inscription`, `ImmutableMobile`, `FluidObject`, `ProgramOfAction` | `confirmation` | yes | yes |
| `upload` | record | required | `Inscription`, `ImmutableMobile`, `FluidObject` | none | no | no |
| `create_record` | record | required | `Network`, `Actant`, `Translation`, `Problematization`, `Interessement`, `Enrolment`, `Mobilization`, `Perspective`, `Characterization`, `Inscription`, `ImmutableMobile`, `FluidObject`, `ProgramOfAction`, `Practice` | none | no | no |
| `edit_record` | record | required | `Network`, `Actant`, `Translation`, `Problematization`, `Interessement`, `Enrolment`, `Mobilization`, `Characterization`, `Inscription`, `ImmutableMobile`, `FluidObject`, `ProgramOfAction`, `Practice` | none | no | no |
| `remove_record` | record | required | `Network`, `Actant`, `Translation`, `Problematization`, `Interessement`, `Enrolment`, `Mobilization`, `Perspective`, `Characterization`, `Inscription`, `ImmutableMobile`, `FluidObject`, `ProgramOfAction`, `Practice` | none | no | no |
| `waive` | process-record | required | none | `justification`, `expiry` | no | no |

Where each comes from in ant-rdf: `ingest` is `ant ingest notes` (`--dry-run`, then `--commit` "only after
the ethnographer confirms the review document"); `upload` is `ant ingest upload`; `create_record` and
`edit_record` are `ant new-record` and `ant edit-record` ("run freely"); `remove_record` is `ant
remove-record` ("ask first"); `waive` is `ant waive add` ("only with the ethnographer's own justification").
The reading actions are `ant verify`, `ant compile` and `ant query`; ant-rdf's other read-only commands
(`refresh`, `list`, `wiki`, `ontology validate`, `waive list`) are derived artefacts or views and are not
declared. A perspective is created and not edited, so `edit_record` does not write `Perspective`.

## Attachments

| Action | Attachment | Requirement | Lands | Person only | Attests |
|---|---|---|---|---|---|
| `ingest` | `confirmation` | required | yes | yes | yes |
| `waive` | `justification` | required | yes | yes | no |
| `waive` | `expiry` | optional | yes | yes | no |

The confirmation is the one signature (PC-26). It is checked when the ingest lands, on the ethnographer's
second act after a trial (PC-30); the trial lists it as still to supply and is not refused for it. When the
landing request names a guidance version, the signature carries it (PC-27): allowed, not required.

## Tiers

| Tier | Blocks | Waivable | Advisory | ant-rdf |
|---|---|---|---|---|
| `tier-1` | yes | no | no | SHACL Violation: breaks the exit code, cannot be waived |
| `tier-2` | no | yes | no | SHACL Warning: surfaces, can be waived |
| `tier-3` | no | no | yes | SHACL Info: advisory |

One waiver rule, for `tier-2` (a `WaiverRule` in `TIERS`, PC-29): the `waive` action, with the
`justification` attachment (required, landing in X_P) and the optional `expiry`, and the landing's
parameters `rule` and `record` naming the finding excused. A waiver lands through the step as a landing of
`waive` (MX-6); the step refuses a waiver of a finding at a tier that is not waivable (`tier-1`, `tier-3`),
and the permission rules refuse a waiver by the scribe. The base's waiver desk goes through the same rule
and gives the same answers (R-8).

## Permission rules

Every rule is enforced by the base (OD6 (a)). An action with no rule (the reading actions) is open to both
roles.

| Role | Action | Rule | Enforcement | Reason |
|---|---|---|---|---|
| `*` | `ingest` | allow | base | ant-rdf's harness allows it for any role; the landing needs the ethnographer's second act |
| `*` | `upload` | allow | base | ant-rdf's harness allows it for any role |
| `*` | `create_record` | allow | base | ant-rdf's harness allows it for any role |
| `*` | `edit_record` | allow | base | ant-rdf's harness allows it for any role |
| `scribe` | `remove_record` | deny | base | ant-rdf asks first before a record is removed |
| `scribe` | `waive` | deny | base | a waiver carries the ethnographer's own justification |

## ant-rdf's states on the step

ant-rdf's implied states are not stored as statuses (default 4): ANT declares no status-bearing type.

| ant-rdf's state | On the base's step |
|---|---|
| proposed (candidates parsed from notes) | a trial of `ingest` by either role |
| reviewed (the review document written) | the same trial: its touched set and the attachments still to supply; nothing is applied |
| returned for revision | a trial that is not landed |
| confirmed ("yes, commit these") | the ethnographer's second act on the trial, carrying the `confirmation` |
| committed | the landing: the records and the confirmation applied at once |
| a finding surfaced | a finding at its tier |
| waived | a waiver appended through the waiver desk |
| lapsed | the waiver's expiry passed |

## Differences from ant-rdf

1. **All or nothing.** The base lands an ingest batch in one apply (PC-31). ant-rdf's commit writes
   candidate by candidate, so a failure part way leaves some written.
2. **Only the ethnographer may waive.** ant-rdf's harness allows `ant waive add` for the assistant, "only
   with the ethnographer's own justification", a convention. Here the scribe's waive is refused by the base.
3. **The confirmation is recorded.** In ant-rdf the confirmation is prose and harness and leaves no artefact.
   Here it is an attestation that lands in X_P (OD5 (a), a stated strengthening).
4. **Removal is refused, not asked.** "Ask first" becomes a deny rule for the scribe: the ethnographer takes
   the action.
5. **Every writing action names its actor.** ant-rdf records an author on authored records; here every
   action that changes X_D must carry its actor (PC-23).

## NEEDS

Each need is classed (i) declared with what the base has, or (ii) a candidate for a base amendment. None
changes the base in WP6.

| Need | Class | How it is met now |
|---|---|---|
| The waiver writes only to X_P | (i) | The base has no effect value for an action that only appends to X_P. `waive` is declared `record` with no written types, as the lab pairing does, and listed in `LEDGER_ONLY`. A structural test allows an empty `writes` only for it. A dedicated effect (or an RR that refuses a writing action with no types, outside a declared ledger-only set) is a candidate (ii) with two users (SCAT's U8 rule, and this entry) |
| The waive attachments are not read on the desk's route | (i) | The waiver desk takes the justification and expiry as arguments and does not read the `waive` action's declared attachments. The justification is enforced by `Waiver` (non-empty), the person by the scribe's deny rule. The desk reading the declaration is a candidate (ii) |
| Hand edits of TTL, briefs and the wiki | (i) | ant-rdf's harness denies them. The base holds this by its closed action set: an undeclared action is not admissible. Git and file-system rules stay outside the process |
| Written type names follow the domain entry | (i) | The types are ant-rdf's class local names. If the domain entry flattens the four moments or the inscription subclasses, `WRITES` must follow; the pairing's tests reconcile the two |

## Changed tests

| Test | Beat or line | Old | New | Reason |
|---|---|---|---|---|
| `tests/ant/test_attributes.py::test_the_four_questions_are_the_keys_in_amendment_1s_words` | the comparison with the amendment's text | `q in amendment` on the raw text | the text whitespace-normalised first | a genuine error: the amendment wraps "agents or / people" across a line, so the check could never pass; the four phrases are unchanged |
| `tests/ant/test_process_entry.py` | lint and format only | `re.M`; two `if` branches with one body; a wrapped list | `re.MULTILINE`; one combined branch; one line | ruff's check and format (`scripts/check.sh`); no assertion changes |
| `tests/mechanics/shapes/light.py` | the ontology, the operations and the intent | a sketch ontology (`inspect` and `ingest`, writing `candidate`) and two operations | `ONTOLOGY` from the entry, a plain-dict operation for every writing action, the intent's `writes` read from the entry | R-7: the fixture is replaced by the entry. No beat's request or expected outcome changes, except the one below |
| `tests/mechanics/shapes/light.py` | "second act by the ethnographer with the confirmation" | `{"type": "candidate"}` | `{"type": "Actant"}` | the entry's `ingest` writes ant-rdf's classes and `candidate` is not one; the operation writes `Actant`, a declared type. The assertion stays an exact equality on the type (approved by PM4) |
