# ANT's worked cases in the tool

Two worked cases of ant-rdf (commit `d71b34e`, the snapshot in `packages/ant-entry/src/ant_entry/cases/`) read
into the base's step through ANT's pairing (`ant_entry.pairing.PAIRING`): `hotel-keys` and `koi`. The koi case
names real people as holders of its perspectives. It is kept as published, and this record gives counts and
structure only: no name, label or text of koi is restated here or in the tests.

## Worked cases

**How a case is read** (`ant_entry.cases`). A case is the union of its Turtle files with the shared practices,
as ant-rdf reads it (one graph, ADR-0001 decision 5). A record is a subject with exactly one carried type. It is
held in the trial port under its IRI as plain data: its type (the class local name the process entry writes),
the values of the fields its type declares (text, or `{"@id": IRI}`), and its scope (DC-7), taken from where its
files sit: the case, and every perspective whose files state something of it. A shared actant (DC-8) is
therefore one record whose perspective lists both perspectives. The read loses nothing: the graph rebuilt from
the records is isomorphic to the case's graph (`test_each_case_is_read_whole_and_without_loss`). The judge
handed to the step runs the entry's findings over each whole state: the conformed shapes through `conform` and
the cross-reference rules through the base's runner.

**What the pairing finds on each case** (equal to ant-rdf's own checks, re-run on the same data):

| Case | Records | tier-1 (hard) | tier-2 (soft) | Rules |
|---|---|---|---|---|
| hotel-keys | 30 | 0 | 3 | `ANT-PROGRAM-CARRIED` on the two programs of action (no actant carries either), `ANT-TRANSLATION-ANCHORED` on the one translation (no passage is traced) |
| koi | 54 | 0 | 2 | `ANT-TRANSLATION-ANCHORED` on the two translations, one per authored perspective |

Both counts include the ten shared practices. A reading action (`verify`) landed on each case reports these soft
findings in its trajectory record and introduces no hard finding.

**What each case shows.**

- *koi* has two authored perspectives (architectural and ethnographic) and a stub. 4 actants are declared in
  the files of both. Each is one record, with one label and one description, equal to what each perspective's
  files state. 3 of the 4 are read by a characterization in each perspective. Each such pair of readings
  differs in the network it is read within (each perspective has its own) and in the practice it is read from.
  This is the observer-relative reading that must survive (mission R-6). A label drifted in one perspective (the
  same actant declared with a marker appended in that perspective's files) makes the two declarations disagree.
  It is one `ANT-ACTANT-IDENTITY` finding, tier 1, on that actant and on nothing else, as in ant-rdf
  (ADR-0003). This holds for each of the 4 actants and from either side. Through the step, an ingest that
  re-declares a shared actant with a drifted label is refused at its dry run (`NOT_IN_STATE_SPACE`). One that
  re-declares it byte-identically from the stub perspective lands, and the actant stays one record, now in
  three perspectives.
- *hotel-keys* has one perspective (a stub) and adds what koi lacks: programs of action and their opposition.
  The readings recorded here hold: the fob is read by three characterizations within the one network, as an
  `Intermediary` from the room-occupancy practice, and as a `Mediator` and an `ObligatoryPassagePoint` from the
  hotel-administration practice (observer relativity by practice, inside one perspective). The two programs of
  action (`return-keys`, `take-key`) each oppose the other, and no actant carries either.

**What the trajectory proves** (`tests/ant/test_cases.py`, on each case, on the in-memory port and on the
records-store port; the state and the trajectory with X_P are hashed before and after each refusal). The
candidates are synthetic: invented labels in the case's namespace, attached to a network the case already has.

| Beat | Result |
|---|---|
| 1. dry run of an ingest batch (two actants) by the scribe | a trial: the two candidates touched, the confirmation listed as still to supply; state and trajectory unchanged |
| 2. its landing by the scribe (machine), with the confirmation | refused, `PLAN_WITHOUT_PERSON`; unchanged |
| 3. its landing by the ethnographer without the confirmation | refused, `DECLARATION_UNMET`; unchanged |
| 4. its landing by the ethnographer with the confirmation | landed: both records written at once. The confirmation is in X_P as an attestation by the ethnographer, over the ingest, naming the domain's version (OD5). One trajectory record. No hard finding, and the soft findings are the case's own |
| 5. a batch of two good candidates and one network with no label | refused whole at its dry run, `NOT_IN_STATE_SPACE`, naming one finding (`ANT-NETWORK`, tier 1, on that candidate). Its landing cannot happen: an ingest lands only on a person's act on a trial (`PLAN_WITHOUT_PERSON`). The two good candidates alone are accepted by a trial, so the refusal is for the one. Unchanged |
| 5'. the same network created by `create_record` (no trial default) | refused at its landing, `NOT_IN_STATE_SPACE`; unchanged |
| 6. the case's unanchored translation (tier 2) waived | by the scribe: refused (`NOT_PERMITTED`). By the ethnographer, with a justification: a waiver in the ledger. The finding leaves the report, the other soft findings stay, and the state and the trajectory do not move (a waiver filters the report) |
| 7. a waiver of the tier-1 finding of beat 5 | refused, `NOT_WAIVABLE`; ledger, state and trajectory unchanged |

The trajectory lands exactly once, and none of its seven refusals moved the state, the trajectory or X_P. The
other writing actions (`upload`, `edit_record`, `remove_record`, a `waive` landed on the step) land through their
operations. A write of a type the action does not declare is refused (`DECLARATION_UNMET`), and so is the
scribe's removal (`NOT_PERMITTED`). After the trajectory, the readings above are unchanged on both cases.

**Assembly** (`tests/ant/test_assembly.py`). The pairing assembles: checks 1 and 2 accept, check 3 runs and
accepts, and no coupling is declared (CC-1). Each broken copy below is built in the test from a copy of the
entry and refused with its reason only, in its own check:

| Check | Broken copy | Refused with |
|---|---|---|
| 1 | the confirmation (an attestation) suppliable by the machine role | RR-77 |
| 1 | `ingest` a trial by default and not declared to support trials | RR-23 |
| 2 | ant-rdf's waiver class carried into the domain: its type, its `waivedBy` as a decider, its justification as a signature | RR-47 (twice) |
| 2 | the perspective dimension removed while the types use it | RR-39 (once per type using it) |
| 2 | the shared actant's identity naming `comment`, which an actant lacks; or no dimension declared | RR-40 |
| 3 | `ANT-ACTANT-LABEL` left at ant-rdf's severity name (`Warning`) | RR-54 |
| 3 | `tier-1` declared waivable (with a waiver rule, so check 1 accepts) | RR-55, once per hard rule |
| 3 | an operation of a writing action missing | RR-50 |
