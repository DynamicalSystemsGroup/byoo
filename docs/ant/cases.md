# ANT's worked cases in the tool

Two worked cases of ant-rdf (commit `d71b34e`, the snapshot in `packages/ant-entry/src/ant_entry/cases/`) read
into the base's step through ANT's pairing (`ant_entry.pairing.PAIRING`): `hotel-keys` and `koi`. The koi case
names real people as holders of its perspectives. It is kept as published, and this record gives counts and
structure only: no name, label or text of koi is restated here or in the tests.
The provenance tests that compare the snapshot with ant-rdf read the clone's path from `BYOO_ANT_RDF_CLONE` (set it to a local clone of ant-rdf at `d71b34e`); the tests that need the clone skip when it is unset.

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

**Where a record is placed, and what ant-rdf reads.** The entry's form writes and reads each record by the place of
its files: `cases/<case>/perspectives/<p>/` gives the case and the perspective, `cases/<case>/` the case only, and
`shared/` neither. A record whose scope lists perspectives and no case (a shared item, DC-8) is written in a folder
`perspectives/<p>/` for each perspective, beside `cases/`, and the entry's reader reads that place back as the list
of perspectives with no case. ant-rdf's own loader (`d71b34e`) reads only `instances/shared/` and
`instances/cases/<case>/`: it does not read `perspectives/<p>/` beside the cases, so those files are read by the
entry and not by ant-rdf's tools.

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

## Locality

R-12 of WP6 (DC-15): every rule of ANT's domain states how far it looks, and judging a change over its checked
region gives the findings of judging the whole state. Tested by `tests/ant/test_locality_ant.py` with WP5f's
harness (`byoo.domain.region`; the method is in `docs/mechanics/locality.md`). Counts, rule ids and times only.

**The declarations** (`packages/ant-entry/src/ant_entry/domain/rules.ini`, the `locality` key of each rule; 11
record, 12 neighbourhood 1, no global rule, so no reason is owed). A shape rule is a record rule exactly when its
shape reads only the judged record's own statements; the test reads each shape and checks this.

| Rule | Locality | What it reads |
|---|---|---|
| `ANT-NETWORK` | record | its own label and description |
| `ANT-ACTANT-IDENTITY` | record | its own label and description (a drift is a second value on the same record) |
| `ANT-PERSPECTIVE` | record | its own label and holder |
| `ANT-TRANSLATION` | record | the count of its own `hasMoment` statements |
| `ANT-CHARACTERIZATION` | record | the counts of its own target, role and network statements |
| `ANT-CHAR-PRACTICE` | record | its own `perPractice` |
| `ANT-CHAR-INVARIANCE` | record | its own `invarianceCriterion` |
| `ANT-TRANSLATION-FRAME` | record | its own `authoredUnder` |
| `ANT-ACTANT-LABEL` | record | its own label and description |
| `ANT-TRANSLATION-COMPLETENESS` | record | the count of its own `hasMoment` statements (not the moments' types) |
| `ANT-INSCRIPTION-SOURCE` | record | its own `source` |
| `ANT-TRANSLATION-ANCHORED` | neighbourhood 1 | an incoming `readsSameProgramAs`, a statement another record makes |
| `ANT-PROGRAM-CARRIED` | neighbourhood 1 | an incoming `hasProgram`, a statement an actant makes |
| `ANT-XREF-ACTANT` | neighbourhood 1 | whether each value of its reference fields names a record |
| `ANT-XREF-TRANSLATION` | neighbourhood 1 | the same, for a translation or a moment |
| `ANT-XREF-CHARACTERIZATION` | neighbourhood 1 | the same, for a characterization |
| `ANT-XREF-BLACKBOX` | neighbourhood 1 | the same, for a black box |
| `ANT-XREF-PROGRAM` | neighbourhood 1 | the same, for a program or an anti-program |
| `ANT-REF-ACTANT` | neighbourhood 1 | the type of each record its reference fields name (DC-4), for an actant |
| `ANT-REF-TRANSLATION` | neighbourhood 1 | the type of each record its reference fields name (DC-4), for a translation or a moment |
| `ANT-REF-CHARACTERIZATION` | neighbourhood 1 | the type of each record its reference fields name (DC-4), for a characterization |
| `ANT-REF-BLACKBOX` | neighbourhood 1 | the type of each record its reference fields name (DC-4), for a black box |
| `ANT-REF-PROGRAM` | neighbourhood 1 | the type of each record its reference fields name (DC-4), for a program or an anti-program |

All 18 localities were found as U1 declared them: no locality was changed, none was missing, and none was
over-declared (each neighbourhood rule lowered to record misses its neighbour seed).
The five `ANT-REF-*` rules (WP6b-1 A11) are declared neighbourhood 1 like the cross-reference rules whose fields they
share, and are tested the same way: 23 localities in all. They declare `existence = elsewhere` (DC-9): a value that
reaches no record is the cross-reference rule's finding alone, except a blank one (empty, or white space only),
which the cross-reference rule reads as absent and the reference-type rule reports: one finding either way.

**The cross-reference rules on the region route** (need N-15, `docs/ant/needs.md`). The base's `judge_region`
runs only the rules a shape states, and carries the findings of the state before. ANT's five cross-reference
rules have no shape (the base's checker of their kind runs them), so the test runs them over their region in the
way `conform` runs a shape: the base's `run` over the records within one hop of the region, keeping the
findings on the region. `judge_region` carries their findings outside it.

**The equivalence, as found.** Every comparison is of findings as sets with multiplicity (rule, tier, sense,
record, message, place), in both directions of each change (written and removed).

| What is judged | Changes | Comparisons | Equal |
|---|---|---|---|
| hotel-keys, each record as the record just written | 30 | 60 | 60 |
| hotel-keys, each file (the shared practices among them) as the file just read | 8 | 16 | 16 |
| koi, each record | 54 | 108 | 108 |
| koi, each file | 16 | 32 | 32 |
| seeded breaks on hotel-keys, one for each of the 18 rules, each first found by the whole run | 18 | 36 | 36 |
| neighbour seeds, one for each of the 7 neighbourhood rules | 7 | 14 | 14 |

Each neighbour seed edits a neighbour B only, and the rule's new finding is on a record A that the edit does not
touch and that stands exactly one hop from it: B is a reading that stops pointing at the translation
(`ANT-TRANSLATION-ANCHORED`), an actant that stops carrying the program (`ANT-PROGRAM-CARRIED`), and for each
cross-reference rule a record that a value names is removed (an actant spoken for, a moment, a practice, the
punctualized actant, the opposed program). For each of the 7, the same seed judged with the rule lowered to a
record rule differs from the whole run, and the difference is that rule's alone.

**The times**, with no target ratio. Each change was timed alone, after a warm-up, as the median of 5 runs, one
process, on a 10-core machine at a load average of 27 to 38 shared with other work: the figures compare the two
runs with each other and are not absolute. The region run is `judge_region` with the cross-reference rules run
over their region, given the findings of the state before.

| Case | Changes | Records | Touched (median, max) | Region at one hop (median, max) | Whole, total | Region, total | Whole, median | Region, median |
|---|---|---|---|---|---|---|---|---|
| hotel-keys | 30 records | 30 | 1, 1 | 2, 12 | 0.24 s | 0.23 s | 6.0 ms | 7.0 ms |
| hotel-keys | 8 files | 30 | 3, 10 | 9, 14 | 0.06 s | 0.06 s | 6.1 ms | 7.7 ms |
| koi | 54 records | 54 | 1, 1 | 3, 17 | 0.59 s | 0.51 s | 9.2 ms | 8.7 ms |
| koi | 16 files | 54 | 1, 10 | 6, 25 | 0.25 s | 0.33 s | 10.2 ms | 11.9 ms |

**No saving, and the network record is a hub** (risk 3). The region run costs about what the whole run costs,
slightly less on single records of koi and slightly more on files. A whole run is under 15 ms on either case,
and the region run pays one engine run per group of rules of one reach, plus the cross-reference run, on a
sub-graph it builds: at this size the set-up is most of the cost. The network record is a hub, as SCAT's vault
was: every actant and every characterization of both cases is one hop from a network (11 of hotel-keys' 30
records are next to its one network, 7 actants and 4 characterizations; 27 of koi's 54 are next to one of its
two). A change to a network's record has a one-hop region of 12 records in hotel-keys and of 16 or 17 in koi.
The shared practices are a second hub: the change that reads their file has a one-hop region of 25 of koi's 54
records. No ratio is claimed. The levers named by WP5f (reach along the predicates a rule reads, and a cheaper
sub-graph) stay with WP6b.

**Reproduce.**

```
uv run --frozen --all-packages pytest tests/ant/test_locality_ant.py -q
# the counts and times of a run (from parallel workers, so the times are noisier than the table above)
BYOO_LOCALITY_REPORT=/path/report.json uv run --frozen --all-packages pytest tests/ant/test_locality_ant.py -q -k report
```
