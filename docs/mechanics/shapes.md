# The three process shapes (WP5f D-2, R-5)

Three process ontologies, and a fourth, written as plain Python data in `tests/mechanics/shapes/` and
run through one conformance test, `tests/mechanics/test_shapes.py`. They show that adding a process
ontology is writing data: each assembles and is enforced with no change to `src/byoo/` (mission R-5). They
are test fixtures. The registry entries that replace two of them (the light process, WP6; the agentic
process, WP6b) are separate work and must pass the same test.

| | |
|---|---|
| **Package** | WP5f (`work-packages/WP5f-scope-of-work.md`), deliverable D-2, requirement R-5; defaults 2 to 5 |
| **Written by** | unit U1 (test engineer), before the base has what the shapes use |
| **Files** | `tests/mechanics/shapes/{__init__,agentic,heavy,light,fourth,_api}.py`, `tests/mechanics/test_shapes.py` |
| **Status** | the parts that need only today's base run and pass; the rest is **red until U2 and U3** (below) |

## What a shape is

A `Shape` (`shapes/__init__.py`) holds:

- the **process ontology**, built with the base's public constructors only (`ProcessOntology`, `Action`,
  `Role`, `Transition`, ...), with no file format (the base reads none, `ontology.py`; default 5);
- the **operations**, plain functions on a plain dict state, standing for the domain side's operation that
  the base maps an action to (MX-2); the step runs them on a trial copy;
- the **starting state** and, for the heavy shape, the **guards**;
- the **script**: beats, each a proposed action (who, in which role, with which attachments), a mode
  (trial or land), and what must come of it: a refusal of a named kind that says what was missing, a trial
  with a stated touched set, or a landing with the attachments appended to X_P and a subset of the state
  after;
- the **intent**: what each action's declaration must carry, so that the test compares the base's reading of
  the declaration with what the shape meant.

For every beat the test also checks what holds of every action: a refusal and a trial leave the state, the
trajectory and X_P byte-identical (R-7); a landing appends exactly one trajectory record (R-10) and exactly
the attachments the beat names to X_P, in order, with the content supplied (R-5, R-6).

## The shapes

| Shape | Models | Source | What it requires | What the script shows |
|---|---|---|---|---|
| **agentic** (`agentic.py`) | A process whose weight is on how each decision is justified and logged | Mission amendment 1, process "agentic"; byoo's own practice (default 4); it is a sketch, not WP6b's entry | The deciding action `decide` requires a *justification* and a *log entry* (both attachments, both landing in X_P) and its actor (PC-23). An agent (machine role) supplies them: neither is person-only | Refused with neither, with only one (the refusal names the other), with no actor, and with an attachment the action does not declare; lands with both, both appended to X_P |
| **heavy** (`heavy.py`) | A small SCAT-like lifecycle: stages, statuses, a person's sign-off, an assistant that never decides | SCAT's process instance (`packages/scat-tools/src/scat_tools/process/instance.py`, scat-tools `ae1ba7d`) in miniature: three stages and the unrecorded one, stage moves decided by the coder, statuses stub < draft < done, the guarded move to `done`, the assistant's two denials, the locks on a `done` page, merge exempt from them; plus WP5f's new declaration: the stage move and the status change each require a person's *signature* (an attestation that lands in X_P) | `set_stage` and `set_status` each require `signature`: person-only, an attestation (PC-26, PC-10, PC-21) | Refused without the signature, with a machine role supplying it, for an unlisted move, at a stage that does not admit the change, and when the guard refuses `done`; lands with the coder's signature; the lock on the `done` page still refuses an edit |
| **light** (`light.py`) | ANT's ingest loop: a dry run and a review before anything lands, then the ethnographer's confirmation | D-1 section 7 (`docs/d1-commonality-variability.md`); ant-rdf `src/ant_rdf/ingest.py` (parse candidates, always write a review document, a dry run stops there, commit on a flag) and the ant-ingest skill's explicit "yes, commit these". A sketch, not WP6's entry | `ingest` supports plan mode and plan mode is its default (PC-30). Landing needs a person's second act carrying the `confirmation`, an attestation that lands in X_P | A trial returns the touched set and applies nothing; a landing with no second act is refused (`PLAN_WITHOUT_PERSON`); a second act without the confirmation is refused; with it, the candidates land and the confirmation is appended to X_P |
| **fourth** (`fourth.py`) | Nothing: a one-action process whose one required attachment has a name the base has never seen | Mission R-5 ("added with no change to the base's code"); WP5f R-5 | One required attachment, named at random inside the test (`att-` and 12 hex digits from `uuid4`) | Refused without it and with an extra undeclared one; lands with it. The refusal names the random attachment |

A note on the light shape. In ant-rdf the confirmation is prose and harness and leaves no artefact (D-1
section 7). Making it an attestation that lands in X_P is the sketch's choice, as the scope asks of the
light shape; whether ANT's own process records a signature is the question of PC-26 and the G-7 spike,
settled in WP6, not here.

## The neutral-vocabulary rule (mission R-1, WP5f G6)

The shape files are fixtures and may use process words: decide, justification, log entry, signature,
ingest, stage names, `done`. The base may not use them, and the test code may not either: the test names no
such word as the base's, and `test_shapes.py::test_imports_only_the_public_api` scans the test, the shape
files and the adapter by their syntax trees and fails on an import from `byoo` that is a submodule (not
`byoo` or `byoo.<package>`), a name that begins with an underscore, or a name that is not in the package's
`__all__`. It reads every `from byoo...`, `import byoo...` and a literal `import_module("byoo...")`. The
names the shapes assume of the not-yet-built API are listed in `_api.ASSUMED_PUBLIC` and checked against
`__all__` as soon as the module exists (`test_the_assumed_api_is_public_once_it_exists`).

The base requires no attachment of its own: every attachment, its landing and its supplier rule are the
shape's declaration (WP5f default 2).

## What runs now, and what is red until U2 and U3

The shapes were written before the API they use. Every call to it is in one file, `shapes/_api.py`, whose
module docstring lists each name it assumes (`Attachment`; the new `Action` fields `writes`, `attachments`,
`plan_mode`, `plan_default`; `byoo.step` with `InMemoryTrialPort`, `Step`, `Request`, `trial`, `land`,
`trajectory`, `process_records`; the attachment refusal kind). The authors of U2 and U3 adjust that file
and nothing else.

A conformance test **skips, with a reason that names the missing API, only while that import fails**:
`byoo.process.Attachment` (U2) or `byoo.step` (U3). This is by design and no loosening: nothing is edited
when the API lands, the tests turn on by themselves, and from then on a wrong name or a wrong behaviour is
a failure, not a skip. Until then the fast tier stays green.

| Test | Needs | Today |
|---|---|---|
| `test_the_shape_is_valid_plain_data`, `test_the_shape_assembles`, `test_the_fourth_shape_name_is_new_each_time` | the base as it is | runs (the shapes assemble with the declarations the base has) |
| `test_heavy_admissibility_...`, `test_heavy_guard_and_permissions_...`, `test_heavy_stage_engine_...` | the base as it is | runs: the heavy shape's admissibility, permissions, guard and stage engine refuse what they refuse today |
| `test_imports_only_the_public_api`, `test_the_assumed_api_is_public_once_it_exists` | the base as it is | runs |
| `test_the_declarations_carry_what_the_shape_means` | U2 | skipped: red until U2 |
| `test_the_scripted_trajectory_runs_through_the_step` (one per shape) | U2 and U3 | skipped: red until U2 and U3 |

Until `Attachment` exists, the adapter builds `Action` without the new fields, so that the heavy shape can
still be run against the engines of today.

## How a registry entry reuses the test

Add the entry's process ontology, operations, starting state and script as a `Shape` and one line in
`SHAPES` in `test_shapes.py`. It then has to assemble, be refused where its script says, and land what its
script says, with no change to `src/byoo/` (R-5). The agentic entry of WP6b and the light entry of WP6
replace the fixtures of the same names.

## What the scope leaves open, found while writing the shapes

These are readings the shapes had to take; each is one line to change in a script or in `_api.py` if U2,
U3 or the ACE read it otherwise.

1. **When a required attachment is checked.** The light shape's trial (the first act) carries no
   confirmation and is not refused for it: required attachments are checked when an action lands (R-4 says
   "a proposed action"; R-5 needs the light trial to succeed). If the base checks at trial too, the light
   shape's confirmation must be the second act's own attachment.
2. **The kind for an attachment the action does not declare.** R-4 says it is "refused, not silently kept"
   and OD6 adds one kind. The scripts use two symbolic keys (`ATTACHMENT_MISSING`, `ATTACHMENT_UNDECLARED`)
   that the adapter maps to the one new kind unless the base splits it.
3. **A machine role's second act.** A plan-mode landing by a machine role could be `PLAN_WITHOUT_PERSON`
   (PC-30) or `MACHINE_DECIDES_PERSON` (PC-21, the confirmation being person-only). The scripts do not
   assert it.
4. **Order of checks (MX-3).** Which reason is reported when a request breaks several rules is not fixed.
   Every beat is written to break exactly one rule, except the opening beat of the agentic script, which
   accepts either missing attachment's name.
5. **The guard's subject and the parameters of a stage move and a status change** (`to`, `record`) are the
   step's to settle; the adapter assumes a mapping with `record`, `to` and `records`.
