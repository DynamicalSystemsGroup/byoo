# Trade study S8: the sensor

Serves C-B1 (Version 0.4), the read call, as merged on `dev` at `7142e125` (the commit read), with the clauses that govern what a reading becomes: C-P1 (Version 0.4: C-P1.9 to C-P1.12), C-K2 (Version 0.4: C-K2.3, C-K2.8) and C-B2 (Version 0.2: C-B2.8). The symbols cited are `spec/functional/base.py::Read` and `spec/logical/binding.py::observation`, as merged at that commit; nothing of the actuator or the belief is read. Logical level. "Mission" ids are `MISSION-3.md`'s.

## Question

What does the base build the sensor's reading on: its own code, or an existing tool, so that:

- a reading carries its value, the record's token, its source (a label), the sensor's declared procedure and the time the sensor took it, and never arrives unqualified; a sensor with no procedure is refused at assembly (C-B1.5, C-B1.13; mission R-6);
- the base takes the source as given and checks no proof of it (C-B1.9);
- a reading is a different kind of thing from an oracle's answer or a move, and enters the state of play only through the world model's observation update, recorded with the kind observation (C-B1.12, C-B2.8, C-P1.9 to C-P1.11);
- a sensor is swapped without changing the game (C-P1.7), and the assembly check on which sensor claims which variable is the specification's (`spec/logical/binding.py::observation`);
- time is itself read through a sensor, and the base holds no clock (C-B1.5; mission R-6);
- the base names no vocabulary of what is sensed, and no representation's library is needed to assemble and run a game on a stub sensor (C-B1.11; mission G4, G7)?

It serves mission R-12 and R-18. It is hard to undo because every sensor a game or fieldsite binds is written against the form chosen.

**Physical choices.** The scope assigns S8 none (`work-packages/WP28-scope-of-work.md`, the parts table), and `grep -nE "phase 3's|physical choice"` over the contracts has no hit in C-B1, C-P1.9 to C-P1.12, C-K2 or C-B2; none of its hits (in C-B3, C-B5, C-K4 and the contracts README) concerns a reading's procedure or time. The form of a reading's time is open in C-B1.5 and is answered under Recommendation.

## Sources

- The contracts, at `7142e125`: `notes/mission-2/architecture/contracts/bindings.md` (C-B1, C-B2), `parts.md` (C-P1), `couplings.md` (C-K2), at the Versions above.
- The research entry: `notes/mission-3/research/hookups.md`, "sensor" (read 29 Dec; the pages below re-read on 30 Dec).
- The nearest Mission 2 study, an input under default 3: `notes/mission-2/architecture/trade-studies/domain-interface.md`; nothing it weighed moved, and only its RDF-in-the-core cell (rated 1 on core size) is carried, as B's criterion 5.
- The specification as merged: `spec/functional/base.py::Read` and `spec/logical/binding.py::observation`; `pyproject.toml`: `dependencies = []`. `docs/vocabulary/glossary.md`: *reading*, *observation*, *hookup*, *calibration*.
- Tools, read on 2026-12-30. `vocab-ssn`: https://www.w3.org/TR/vocab-ssn/ (W3C Recommendation, 2017-10-19; its page lists itself as the latest published version). `18-088`: https://docs.ogc.org/is/18-088/18-088.html (OGC SensorThings API Part 1: Sensing, version 1.1; published 2021-08-04, read in the page header on 2026-12-30; licence: royalty free, non-discriminatory, under the OGC licence agreement). `CloudEvents spec`: https://github.com/cloudevents/spec (Apache-2.0; v1.0.2, 2022-02-06; pushed 2026-12-18; via https://api.github.com/repos/cloudevents/spec) and its Python SDK https://pypi.org/pypi/cloudevents/json (Apache-2.0; 2.2.0 on 2026-06-11; 2 declared requirements; PyPI's date is taken over the SDK's GitHub release date of 2026-12-27). `opentelemetry-specification`: https://github.com/open-telemetry/opentelemetry-specification (Apache-2.0; v1.64.0 on 2026-12-18, as the research entry read on 29 Dec) and https://pypi.org/pypi/opentelemetry-api/json (Apache-2.0; 1.46.2 on 2026-12-17; 1 requirement). `wot-thing-description11`: https://www.w3.org/TR/wot-thing-description11/ (W3C Recommendation, 2023-12-05; repository https://api.github.com/repos/w3c/wot-thing-description pushed 2026-12-10; no licence asserted by the repository, GitHub reporting NOASSERTION). https://pypi.org/pypi/rdflib/json (BSD-3-Clause; 7.6.0 on 2026-02-13); https://pypi.org/pypi/jsonschema/json (MIT; 4.26.0 on 2026-01-07; 4 required packages); https://pypi.org/pypi/prov/json (MIT; 3.3.1 on 2026-11-24); https://www.w3.org/TR/prov-o/ (W3C Recommendation, 2013-04-30).

**Re-read after WP27's acceptance (`47c866fd7`).** Commit read: `7142e125`. `git diff 7142e125 47c866fd7 --stat` on the cited files: `bindings.md` +9 -7 (C-B1's *status* wording and Version only; C-B2 untouched); `parts.md` +6 -4 (C-P1.3's *status* wording and Version; C-P1.9 to C-P1.12 untouched); `base.py` +419 -18; `binding.py` +8 -3; `spec/logical/clock.py` +44 -49 (the hunks are `Stamper`, `TimedEnvelope` and the imports, U2c; `ClockSensor` is unchanged, so criterion 6, the base holds no clock, stays 5); `couplings.md` and `pyproject.toml` unchanged. `Read` is not touched in `base.py` (the growth is the receipts, `settle`, the call's line and the envelope's `schema`, none of them a reading), so option A's value, token, source, time, procedure and `taken_at` stand. In `binding.py`, `observation` now settles a late receipt before it fills the board and returns the actuation `status`; that is the actuators' side (U5b) and adds nothing to what a sensor offers, to the core's dependencies (`dependencies = []`) or to the six alternatives' cells, so no criterion or cell moves. Versions cited have risen since: C-B1 read at 0.4, now 0.5, and C-P1 read at 0.4, now 0.5, both for the *status* wording only, noted and not rewritten; C-K2 stays 0.4. No cell, total, sweep or draw moved, no script was needed, and the recommendation stands. No finding is resolved or opened by WP27.

## Alternatives

| Id | Option | Concretely | Licence; latest release; read | Adds to the core |
|---|---|---|---|---|
| A | **Own code, standard library only** | `Read` is a frozen dataclass of value, token, source, time (the resolution's index), procedure and `taken_at`; a sensor offers `claims`, `name`, `procedure`, `news`, `sense` and `reports`; `observation` fills the board from the sensors and refuses what the contracts and its checks name. | Python standard library; 2026-12-30 | nothing (`dependencies = []`) |
| B | SOSA/SSN as the form of a reading | A reading is an RDF observation by one sensor, with result, procedure and two times. Research candidate "SOSA/SSN". | W3C Recommendation, 2017-10-19; 2026-12-30; Python side `rdflib` BSD-3-Clause, 7.6.0, 2026-02-13 | `rdflib` and its requirements, a representation library in the core |
| C | SensorThings entities as the form | A reading is an Observation of a Datastream of one Sensor and one ObservedProperty, as JSON with an own mapping. Research candidate "OGC SensorThings API". | OGC; royalty free, non-discriminatory, under the OGC licence agreement; version 1.1, published 2021-08-04; 2026-12-30 | no package; six entity kinds to define and keep |
| D | CloudEvents as the wrapper | A reading is a CloudEvent, via the Python SDK. Research candidate "CloudEvents". | Apache-2.0; spec v1.0.2 2022-02-06, SDK 2.2.0 2026-06-11; 2026-12-30 | 2 declared requirements |
| E | OpenTelemetry's API for the producer's identity and time | The producer's resource and capture time on each value. Research candidate "OpenTelemetry". | Apache-2.0; API 1.46.2, 2026-12-17; 2026-12-30 | 1 declared requirement; no output without an SDK |
| F | Thing Description as the declaration of a sensor | Each sensor is a Thing whose properties carry data schemas and forms. Research candidate "W3C Web of Things". | W3C Recommendation, 2023-12-05; no licence asserted by the repository; 2026-12-30 | a JSON Schema checker (4 required packages) or own code |

PROV-O (derivation of a reading from others, as C-P1.8's derived kinds carry their inputs) costs the same as B (`rdflib` or `prov`, MIT, 3.3.1, 2026-11-24) and is not scored apart. Sparkplug (its messages could not be confirmed) and IETF RFC 9334 (an architecture, and the custodian's judging of a source, C-B1.9) are not scored.

Each tool in B to F can be a **component's own dependency** whatever the core does (research entry, Placement); the question is which one the core takes.

## Criteria and weights

| Id | Criterion | Trace | Weight |
|---|---|---|---|
| 1 | A reading carries source, procedure and time in a declared form; one without is refused | C-B1.5, C-B1.13; mission R-6; the entry's test 1 | 0.18 |
| 2 | A source is named, dropped and replaced without changing the game; a sensor's claim of a variable is checked at assembly | `spec/logical/binding.py::observation`; C-B1.9, C-P1.7; the entry's tests 3 and 4 | 0.12 |
| 3 | A reading is a different kind from an answer or a command, and enters only through the observation update | C-B1.12, C-B2.8, C-P1.9 to C-P1.11; the entry's test 2 | 0.12 |
| 4 | No vocabulary of what is sensed; the value is opaque | mission G4, G7; the entry's test 5 | 0.10 |
| 5 | Core free of a dependency and of a representation | C-B1.11; mission G7, R-12, R-18 | 0.18 |
| 6 | Two times kept apart: the sensor's and the resolution's; no clock in the base | C-B1.5; mission R-6 | 0.08 |
| 7 | Upkeep: effort to keep the form current | mission R-18 | 0.07 |
| 8 | Established practice: another data product reads a reading without byoo | mission G10 | 0.15 |

Criterion 8 is the one that favours the tools (mission G10).

## Scores

Scale 1 (poor) to 5 (good). Totals are weighted means (maximum 5). Each cell gives its reason, from a source named in Sources or a clause.

| | A Own code | B SOSA/SSN | C SensorThings | D CloudEvents | E OpenTelemetry | F Thing Description |
|---|---|---|---|---|---|---|
| 1 | 5: `Read` holds value, token, source, procedure and `taken_at`; `observation` raises on a reading lacking the time or the procedure (C-B1.5, C-B1.13) | 4: SOSA gives the sensor, `usedProcedure` and `resultTime` natively (vocab-ssn), but RDF does not make them required (C-B1.13 stays own code) | 3: the procedure sits on the Sensor entity and the time on the Observation (18-088); a reading does not carry its procedure (C-B1.5) | 3: `source` and `time` are native attributes; the procedure is an extension attribute the base would define (CloudEvents spec) | 2: the resource names the producer and a data point a capture time; the page shows no procedure of a reading (opentelemetry-specification) | 3: a description declares a sensor's forms and schemas (wot-thing-description11), not the form of one reading as C-B1.5 asks |
| 2 | 5: `observation` refuses a variable claimed by two sensors and a sensor claiming every variable beside another; C-B1.9 leaves rebinding to the custodian | 3: a sensor is an individual that can be replaced (vocab-ssn), but no claim of a variable by a sensor | 4: a Datastream groups one sensor with one observed property, the claim seen from the other side (18-088; research entry) | 3: `source` plus `id` is unique per producer (CloudEvents spec); it names no variable | 2: the resource names a producer; nothing binds a variable to one (opentelemetry-specification) | 4: a Thing's description is separate from the game and replaceable, as C-P1.7's swap test asks (wot-thing-description11) |
| 3 | 5: `Read` is a type apart from an oracle's answer and a move; it enters only through the observation update (C-B1.12, C-B2.8) | 3: SOSA keeps observation and actuation apart (vocab-ssn) but has no place for an oracle's answer, which C-B2.8 keeps out of readings | 3: observation and tasking are separate parts (18-088); no place for an oracle's answer (C-B2.8) | 2: an event is any `type` string (CloudEvents spec); nothing tells a reading from a command or an answer | 2: signals describe software to its owner (opentelemetry-specification); no reading, answer or command split | 4: properties, actions and events are separate affordances, a reading being a property (wot-thing-description11); an oracle's answer has no place |
| 4 | 5: the value is opaque to the base (C-B1.12; research entry, Departs) | 2: observed property, feature of interest and units are the vocabulary's (vocab-ssn); the world model's business (mission G4) | 2: an ObservedProperty and a FeatureOfInterest are entities every Observation needs (18-088) | 4: `data` is opaque and a `dataschema` optional (CloudEvents spec) | 3: attribute keys are free, but the semantic conventions steer a vocabulary (opentelemetry-specification) | 3: each property declares a data schema (wot-thing-description11) (mission G4) |
| 5 | 5: nothing added: `dependencies = []` in `pyproject.toml` (C-B1.11) | 1: `rdflib` in the core, refused by C-B1.11 and mission G7; Mission 2's RDF option rated 1 on this (domain-interface.md) | 3: no package, but own code for six entity kinds and their links (18-088), and the mapping to `Read` to keep | 3: the SDK declares 2 requirements, `deprecation` and `python-dateutil` (PyPI, 2026-12-30), and the base would own the mapping | 3: the API declares 1 requirement, `typing-extensions` (PyPI, 2026-12-30), and emits nothing without an SDK and exporter | 2: checking a description needs a JSON Schema package, `jsonschema` declaring 4 required packages (PyPI, 2026-12-30), or own code |
| 6 | 5: `Read.time` is the index of the resolution, beside the sensor's `taken_at`: two times and no clock in the base (C-B1.5; mission R-6) | 4: `phenomenonTime` and `resultTime` are two times (vocab-ssn), but wall-clock, with no index of a resolution (C-B1.5) | 4: `phenomenonTime` and `resultTime` as SOSA (18-088), wall-clock, no index of a resolution | 3: one optional `time`, wall-clock (CloudEvents spec); no index of a resolution (C-B1.5) | 3: a capture time only, wall-clock (opentelemetry-specification); no index (C-B1.5) | 2: a description holds no reading's time (wot-thing-description11), so C-B1.5's time is wholly own code |
| 7 | 4: a few lines under the base's own tests, changed only by contract rulings | 3: a Recommendation of 2017-10-19 whose page lists itself as the latest published version (vocab-ssn), so stable; `rdflib` 7.6.0 of 2026-02-13 is current (PyPI) | 2: version 1.1 published 2021-08-04, superseding 15-078r6 (18-088 page); the base keeps a mapping of six entity kinds current | 4: specification repository pushed 2026-12-18; SDK 2.2.0 of 2026-06-11 (PyPI; GitHub API) | 4: `opentelemetry-api` 1.46.2 of 2026-12-17, a release about monthly (PyPI) | 3: a Recommendation of 2023-12-05; repository pushed 2026-12-10 (GitHub API) |
| 8 | 2: a form of byoo's own: another data product reads it from the specification alone, or through a component's mapping (mission G10) | 5: a W3C and OGC Recommendation made for sensor readings (vocab-ssn) | 5: an OGC standard made for sensor readings (18-088) | 4: a widely used event wrapper, not specific to sensors (CloudEvents spec) | 3: established for software telemetry, not a game's sensors (opentelemetry-specification) | 4: a W3C Recommendation for describing things and their properties (wot-thing-description11) |
| **Total** | **4.48** | **3.10** | **3.33** | **3.20** | **2.65** | **3.13** |

## Robustness

Throwaway script, not kept. Method: the one generator of WP28's study brief, standard-library `random.Random`, seed 4. Random weights: a fresh `random.Random(4)`, 20,000 draws, each `[r.expovariate(1.0) for each criterion in table order]` normalised. Cell shifts: a fresh `random.Random(4)`, 20,000 draws, for each option in table order and each criterion in table order `r.choice((-1, 0, 1))` added and clipped to 1 to 5, at the base weights. In both draw sets a tie among leaders shares the draw equally; totals are rounded to 9 decimals; shares are to one decimal place, rounded half up from the exact counts. Sweeps run each weight from 0 to 1 in steps of 0.00001, the others rescaled in proportion.

- A leads C by 1.15 (4.48 against 3.33), D by 1.28, F by 1.35, B by 1.38 and E by 1.83. Lowering any one of A's cells by one point, or raising any one other cell by one point, keeps A first; a cell moves a total by at most 0.18.
- **Single-weight sweeps:** no weight from 0 to 1 moves A from first except criterion 8 (established practice, base 0.15): above 0.3855 C leads; at weight 1.0 B and C tie at 5. At weight 1.0, criterion 7 ties A with D and E at 4.
- **Random weights** (20,000 draws, seed 4; counts 19,166, 480, 298, 55, 1, 0): A 95.8%, C 2.4%, B 1.5%, D 0.3%, F 0.0%, E 0.0%. **Cells shifted by one point** (20,000 draws, seed 4; counts 19,853, 72, 53, 21, 1, 0): A 99.3%, C 0.4%, D 0.3%, F 0.1%, B 0.0%, E 0.0%. No share sits on a half.
- The cell most open to doubt is A's criterion 8 (2): how much weight another data product's reading of a sensor feed carries. A holds only while criterion 8's weight stays under 0.3855, 2.6 times its base.

## Recommendation

**Own code, standard library only, in the core.** The reading and the sensor's form stay the code that `spec/functional/base.py::Read` and `spec/logical/binding.py::observation` show; the base takes no dependency for the sensor. Place: **the core**.

Why a lighter tool would not do: none is lighter than the code that stands. Every tool read either adds requirements to a core that has none (B, D, E, F) or an own mapping to define and keep (C), and none gives the base's refusals, which are own code whichever form is used: a sensor with no procedure (C-B1.13), a reading without its time (C-B1.5), a variable claimed by two sensors and a sensor that claims every variable beside another (`spec/logical/binding.py::observation`). A reading is six fields.

**The tool that came closest** is C, OGC SensorThings, with B, SOSA/SSN, next on criterion 8. The choice flips to C if criterion 8's weight passes 0.3855 (mission G10 ruled to weigh outside readers more than the core's lightness), or on a ruling that a fieldsite's existing feeds must reach the base unmapped. A fact about a cell is not enough alone: if 18-088 has the Observation itself carry its sensor's procedure (criterion 1 from 3 to 5) and the base need only emit its JSON without owning six entity kinds (criterion 5 from 3 to 5), C gains 0.72 (to 4.05) and still trails A by 0.43. Until a flip holds, a mapping at a component serves: `Read`'s source, procedure, `taken_at` and value correspond to a SOSA observation's sensor, procedure, result time and result (`component dependencies`).

**Physical choices, answered.** C-B1.5 fixes the meaning of a reading's time, "the time the sensor took it", as distinct from the resolution's index, and leaves its form open. The form is:
- the time is a string in ISO 8601 with an offset, as `datetime.isoformat()` gives it (for example `2026-01-01T00:00:01+00:00`); the offset is required; the form `Z` is not the written form and is not accepted as one; the precision is what `isoformat()` gives, whole seconds when the microsecond is zero and six fractional digits otherwise;
- the procedure is a name (C-B1.13);
- the index of the resolution is kept beside the time, as `spec/functional/base.py::Read` has it;
- the gap: `spec/logical/binding.py::observation`'s `complete()` checks only that `taken_at` is nonempty, and only `spec/logical/clock.py`'s `ClockSensor` refuses a naive time, so phase 4 enforces the offset under test.

Point 18 of `bindings.md` (a store's token or digest and what a store can say of outside change) is assigned to no WP28 study; its home stays as `bindings.md`'s points table gives it (row 18), for the index.

**Finding 1 (C-B1, unclear, for him).** C-B1.5's test form says: "Two sensors reading one record under different procedures give readings that differ in procedure and in time." `spec/logical/binding.py::observation` refuses two cases: "the variable ... is claimed by two sensors", and "sensor ... claims every variable, and another sensor is bound". The contract has no clause on how many sensors a record may have, and the research entry contradicts itself: its contract paragraph has each declared variable claimed by one sensor, and its test 4 asks that two sensors give one variable from different sources and stay apart. The decision for him: one sensor per variable, or several kept apart by source and procedure. The recommendation holds either way, since the claim check is own code in every option.

## Losing options and what would reopen them

- **C, SensorThings.** See Recommendation.
- **B, SOSA/SSN.** Reopen if the core may import a representation library (reverses mission G7) and the world models are mostly RDF, or if C-B1.5 needs two times (the contract keeps one).
- **D, CloudEvents.** Reopen as the wrapper of an outside change at the component that receives it (C-K6.6), not as the form of a reading.
- **E, OpenTelemetry.** Not reopened: it describes software to its owner (research entry, Departs).
- **F, Thing Description.** Reopen as a component's declaration of a sensor when a fieldsite already publishes descriptions.
- No tool was installed or run; requirement counts are those PyPI declares.
