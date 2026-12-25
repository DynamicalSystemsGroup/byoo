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
| **light** (`light.py`) | ANT's light process entry: a dry run and a review before anything lands, then the ethnographer's confirmation | The registry entry `ant_entry.process` (WP6 R-7; `docs/ant/process.md`), which replaced WP5f's sketch. Its practice: ant-rdf `src/ant_rdf/ingest.py` (parse candidates, always write a review document, a dry run stops there, commit on a flag) and the ant-ingest skill's explicit "yes, commit these". The script is the sketch's, carried over with one changed literal (listed in `docs/ant/process.md`) | The entry's ontology: `ingest` supports plan mode and plan mode is its default (PC-30), writes ant-rdf's classes, and lands only on a person's second act carrying the `confirmation`, an attestation that lands in X_P. A plain-dict operation stands for every writing action (`ingest`, `upload`, `create_record`, `edit_record`, `remove_record`, `waive`) | A trial returns the touched set, lists the confirmation as still to supply and applies nothing; a landing or second act by the scribe is refused (`PLAN_WITHOUT_PERSON`); the ethnographer's second act without the confirmation is refused (`DECLARATION_UNMET`); with it, the candidates land as `Actant` records and the confirmation is appended to X_P |
| **fourth** (`fourth.py`) | Nothing: a one-action process whose one required attachment has a name the base has never seen | Mission R-5 ("added with no change to the base's code"); WP5f R-5 | One required attachment, named at random inside the test (`att-` and 12 hex digits from `uuid4`) | Refused without it and with an extra undeclared one; lands with it. The refusal names the random attachment |

A note on the light shape. In ant-rdf the confirmation is prose and harness and leaves no artefact (D-1
section 7). WP6's ACE ruling OD5 (a) makes it an attestation that lands in X_P, a stated strengthening of
ant-rdf, and the light shape now runs on the registry entry that declares it (`ant_entry.process`, WP6 R-7),
not on a sketch. The sketch's script is kept; its one changed literal (the landed records' type, `candidate`
to `Actant`, because the entry's `ingest` writes ant-rdf's classes) is listed with its reason in
`docs/ant/process.md`, "Changed tests".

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
`supports_trial`, `trial_default`; `byoo.step` with `InMemoryTrialPort`, `Step`, `Request`, `trial`, `land`,
`trajectory`, `process_records`; the attachment refusal kind). The authors of U2 and U3 adjust that file
and nothing else.

A conformance test **skips, with a reason that names the missing API, only while that import fails**:
`byoo.process.Attachment` (U2) or `byoo.step` (U3). This is by design and no loosening: nothing is edited
when the API lands, the tests turn on by themselves, and from then on a wrong behaviour, or a wrong name
inside the API (an `Action` field, `Step`, `Request`, a trial attribute, the refusal kind), is a failure,
not a skip. Until then the fast tier stays green.

What the gates cannot see is a drifted name of a gated import itself. If U2 names the declaration class
other than `Attachment`, `DECLARATIONS` stays false and all eight tests skip silently until U3 lands. The
standing test `test_the_step_does_not_exist_without_the_declarations` closes that: it fails whenever
`byoo.step` imports while `from byoo.process import Attachment` does not, so a drifted name is red at U3,
never silent.

| Test | Needs | Today |
|---|---|---|
| `test_the_shape_is_valid_plain_data`, `test_the_shape_assembles`, `test_the_fourth_shape_name_is_new_each_time` | the base as it is | runs (the shapes assemble with the declarations the base has) |
| `test_heavy_admissibility_...`, `test_heavy_guard_and_permissions_...`, `test_heavy_stage_engine_...` | the base as it is | runs: the heavy shape's admissibility, permissions, guard and stage engine refuse what they refuse today |
| `test_imports_only_the_public_api`, `test_the_assumed_api_is_public_once_it_exists` | the base as it is | runs |
| `test_a_stageless_shape_admits_its_actions_unconditionally` (agentic, light, fourth) | the base as it is | runs |
| `test_the_step_does_not_exist_without_the_declarations` | nothing | runs (standing: fails if `byoo.step` imports without `Attachment`) |
| `test_the_declarations_carry_what_the_shape_means` | U2 | skipped (4) |
| `test_the_scripted_trajectory_runs_through_the_step` | U2 and U3 | skipped (4) |

**The exact skips** (`pytest tests/mechanics -rs -v`, 18 passed, 8 skipped):

| Node id (in `tests/mechanics/test_shapes.py`) | Skip reason |
|---|---|
| `::test_the_declarations_carry_what_the_shape_means[agentic]`, `[heavy]`, `[light]`, `[fourth]` | `red until the API lands: ` followed by `` `from byoo.process import Attachment` fails (WP5f U2) `` |
| `::test_the_scripted_trajectory_runs_through_the_step[agentic]`, `[heavy]`, `[light]`, `[fourth]` | `red until the API lands: ` followed by `` `from byoo.process import Attachment` fails (WP5f U2); `import byoo.step` fails (WP5f U3) `` (after U2 and before U3 the reason is the U3 clause only) |

Each skip condition is one import failing: `DECLARATIONS` is false only when `from byoo.process import
Attachment` raises `ImportError`; `STEP` is false only when `import byoo.step` raises
`ModuleNotFoundError` for `byoo.step` itself. A name that differs inside an API whose import works
lifts the skip and the test fails (red); a differently named `Attachment` or `byoo.step` is the case the
standing test above catches at U3. **After U3 merges: zero skips.**

Until `Attachment` exists, the adapter builds `Action` without the new fields, so that the heavy shape can
still be run against the engines of today.

## How a registry entry reuses the test

Add the entry's process ontology, operations, starting state and script as a `Shape` and one line in
`SHAPES` in `test_shapes.py`. It then has to assemble, be refused where its script says, and land what its
script says, with no change to `src/byoo/` (R-5). The agentic entry of WP6b and the light entry of WP6
replace the fixtures of the same names.

## Readings settled by the ACE's rulings (`WP5f-decisions.md`)

The shapes had to take readings the scope left open; the ACE has ruled on each and none stays open for
U2 and U3 except item 6, a detail of the step's form. A different reading is one line to change in
a script or in `_api.py`.

1. **Attachments are checked at land, not at trial.** A trial still carries any admissibility, permission
   or guard refusal, and lists the required attachments not yet supplied as information, not as a refusal.
   The light shape's dry run therefore succeeds, touching three candidates and listing `confirmation` as
   still to supply (`Expect.pending`; the adapter reads the trial's `pending_attachments`).
2. **One tenth refusal kind, `DECLARATION_UNMET`** (`"declaration-unmet"`): the action's declaration is not
   met. It covers a missing, undeclared or wrongly supplied attachment and an undeclared record type
   written. The scripts keep two symbolic keys (`ATTACHMENT_MISSING`, `ATTACHMENT_UNDECLARED`) and the
   adapter maps both to it. A machine role supplying a person-only attestation stays
   `MACHINE_DECIDES_PERSON` (PC-10, PC-21): the heavy shape's beats of that kind expect it.
3. **A machine role's second act on a plan-mode-by-default action is `PLAN_WITHOUT_PERSON`** (PC-25's own
   kind), by the order of checks in item 4 and with no special clause. The light script asserts it three
   times: a landing by the scribe with nothing supplied, one with a confirmation and no trial, and a second
   act by the scribe from the trial with a confirmation.
4. **Order of checks.** Resolve, admit (admissibility, permission, guard), trial, judge. Then `land`
   checks, in this order: (1) for a plan-mode-by-default action, that the second act is a person's, else
   `PLAN_WITHOUT_PERSON`; (2) the declaration: `DECLARATION_UNMET`, or `MACHINE_DECIDES_PERSON` when a
   machine supplies an attestation; (3) that the state is unchanged since the trial; and only then applies
   everything at once. The first refusal in that order is returned, so a beat that breaks two rules expects
   the first: the light script's "landing at once by the scribe, nothing supplied" breaks the second act and
   the declaration and expects `PLAN_WITHOUT_PERSON`, while the ethnographer's second act without the
   confirmation passes (1) and expects `DECLARATION_UNMET`. Every other beat breaks one rule; the agentic
   opening beat accepts either missing attachment's name.
5. **Stageless ontologies (for the U3 brief).** The agentic, light and fourth shapes declare no stage
   (`stages=()`, seed stage `""`). Rule: *a stageless ontology: the step passes no stage; admissibility
   entries are unconditional.* Each of those shapes declares an unconditional `AdmissibilityEntry` for its
   deciding action (`decide`, `ingest`, `act`, `stray`), so the scripts do not depend on how the step
   treats an empty stage (`Admissibility.check` counts `""` as asked, and an action with no entry is then
   closed). `test_a_stageless_shape_admits_its_actions_unconditionally` runs now and checks both calls.
6. **The guard's subject and the parameters of a stage move and a status change** (`to`, `record`) are the
   step's to settle; the adapter assumes a mapping with `record`, `to` and `records`. The requirement enum
   of `Attachment` is U2's choice; the adapter follows it.

## Beats added after review, and the ruling each rests on

Each beat is behind the same skips and expects per the ACE's order of checks (item 4 above).

| Shape | Beat | Expects | Rests on |
|---|---|---|---|
| agentic | a trial of `decide` | refused, `DECLARATION_UNMET` | ACE ruling (B): a trial of an action that does not support plan mode is refused with that kind (R-7) |
| heavy | a trial of `record_edge` (admitted at the stage, no plan mode) | refused, `DECLARATION_UNMET` | ruling (B) |
| heavy | a trial of `merge` at a stage that does not admit it | refused, `NOT_ADMISSIBLE` | R-7 and the ACE: a trial carries admissibility, permission and guard refusals |
| heavy | a trial of `set_status` to `done` on a page the guard refuses; one by the assistant | refused, `GUARD_FAILED`; refused, `NOT_PERMITTED` | the same (`set_status` is declared to support plan mode for these two beats) |
| heavy | `merge` in plan mode: a trial | trialled, touched `p3`, nothing applied | PC-30, R-7 |
| heavy | `merge` landed at once, the optional `remark` absent | landed, nothing appended to X_P | PC-30 (only plan-mode-by-default needs a second act; ruling (A): such an action lands at once, the step running its trial inside); R-4 (an optional attachment may be absent) |
| heavy | `merge` landed with the optional `remark` by the coder | landed, `remark` appended to X_P | R-2 (an attachment may land in X_P) |
| heavy | `merge` with the person-only, non-attestation `remark` supplied by the assistant | refused, `DECLARATION_UNMET` (not `MACHINE_DECIDES_PERSON`) | ruling 2: a wrongly supplied attachment is `DECLARATION_UNMET`; `MACHINE_DECIDES_PERSON` only for a machine supplying an attestation |
| heavy | `merge` on the `done` page | landed, status kept, text merged | PC-15 (the exemption) |
| fourth | `stray`, whose operation writes a record type its declaration does not list | refused, `DECLARATION_UNMET` | ruling 2 and OD4 (a): an undeclared record type written |
| light | the ethnographer lands at once with a confirmation and no trial | refused, `PLAN_WITHOUT_PERSON` | ruling (A): a plan-mode-by-default action lands only on a person's act on a trial of it |

Nothing the reviewer asked for is left open: the two questions that were (a trial of an action without
plan mode; a person landing a plan-by-default action at once) are ruled (B) and (A).
