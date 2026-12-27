# Interface standards: building concrete classes and instances

An investigation, requested on 27 Dec 2026 (`MISSION-2-decisions.md`, 08:20). It asks how WP14d's logical slots and WP15's physical decisions let a user build a concrete class and a concrete instance, following established patterns and tools. Those tools are dependencies of concrete classes and deployed systems, never of byoo's base. Nothing here is decided. Each item marked **proposed** waits on the chief engineer, and the findings that touch WP15 are listed for its fix list.

Evidence: the extension-point map of `spec/logical/` and `notes/mission-2/physical/`, a reading of the public tradespace repository (its `pyproject.toml`, `AGENTS.md` and tests), and a web survey of the standards. Versions and licences are as PyPI and the standards bodies gave them on 27 Dec 2026.

## 1. The principle, and a correction

**Conform, do not depend.** byoo's base emits and consumes a standard's shapes using the standard library only, and proves conformance with a test suite that runs the standard's own tooling in a test-only dependency group. This follows scikit-learn's `check_estimator` and NumPy's dunder protocols, which publish conventions and a conformance suite and keep the convenience base classes optional.

**tradespace does not do this for scikit-learn.** It depends on scikit-learn at runtime (`scikit-learn>=1.8` in its main dependencies). Its estimators inherit `BaseEstimator` and are checked by `parametrize_with_checks`. Its real cases of a standard without a dependency are two:
- a test-side oracle `typing.Protocol` at the boundary between configuration and attributes;
- a concrete case's tools (opensysml, z3) confined to a `case` dependency group, with a test that fails if their name leaks onto the package surface.

The second is the pattern byoo wants. Conformance can come either way, by depending or by duck typing plus test-only checks, and only the second fits byoo's base.

**Drop-in slots, like sockets on a chip.** byoo is a circuit with sockets, each made to perform a predetermined function. The slots are functional: each is defined by the function it performs (WP14c). Their boundaries are drawn in the logical architecture (WP14d), as interface contracts. A component dropped into a slot is free in its physical build, up to that contract and its ability to perform the slot's function. CuPy shows the drop-in idea: it mirrors NumPy's interface closely enough to replace it in code written for NumPy. CuPy does still depend on NumPy (its PyPI metadata requires `numpy>=2.0`), so the cleaner no-dependency form is the standard both conform to, the Array API. byoo's sockets follow that form: the base publishes the contract and its checks, and a component meets them without the base importing it.

**Three mechanisms, loosest first:**
1. **Data level.** byoo writes and reads the standard's format: Turtle, SCXML, CloudEvents JSON, Casbin `model.conf`, MCP tool JSON.
2. **Protocol level.** A `typing.Protocol` mirrors the de facto API's method names and signatures. `runtime_checkable` checks only that the methods exist, so the proof is a `byoo.testing.check_*` suite.
3. **Discovery (optional).** Once fittings ship as separate packages, a concrete package registers its fittings under `importlib.metadata` entry points (`byoo.sensors`, `byoo.actuators`, `byoo.processors`). The closest model is xarray's `xarray.backends` group with its `BackendEntrypoint`.

## 2. What the current slots allow (findings)

1. **The domain ontology has no slot.** `ClassDecl` declares no variables K or their types X_k, no stages S, initial stages S₀ or relaxation places, and no metric version. Variables appear only as strings in `reads`, `scope`, `beta` and `wr`, and X_k appears only as an `Action.valid` callable. So an RDF graph, SHACL shapes or a state-machine library has nothing to attach to.
2. **Transitions are an opaque callable.** `ClassDecl.tau` is a function `(action, position, params) -> position`, yet every example writes a transition table. WP14d's flag F-2 already anticipates a table.
3. **Every bound slot is a `Fill`**, a `Mapping -> dict` with string keys documented only in docstrings. The base's one `typing.Protocol` is `Fault`. PD-6 already proposes a named-method protocol for adapters.
4. **The simulator demands exact types** (`bind` accepts only the kit's `Sensor`, `ClockSensor` and an unoverridden `Actuator.land`). That is right for the simulator's guarantee, but no pattern for concrete fittings.
5. **The R-3 slot checker bans tool imports.** `slots.fills_only_slots` refuses imports off an allow-list, so a concrete class importing rdflib, transitions or numpy fails it. It governs the reduced examples only. It must not become the conformance test for concrete classes as written.
6. **Smaller departures:**
   - `Plant.dynamics(values, t)` reverses scipy's `fun(t, y)`;
   - oracles are matched to losses by position, not by name;
   - a condition's reads are declared apart from its function, so they are duplicated.
7. **A defect in PD-3 (confirmed by a probe; the fix is proposed).** The fingerprint hashes a callable by `module:qualname`, so two closures from one factory, or any two lambdas, hash alike. Two different classes can share a fingerprint, and PD-1's load-by-name fails on closures. **For WP15's fix list.**

## 3. Per area: the standard to conform to, and the tool for concrete classes

| Area | byoo's base conforms to (stdlib only) | Concrete classes and instances use | Test-only check |
|---|---|---|---|
| Domain ontology | RDF 1.1 as Turtle and JSON-LD 1.1; constraints as SHACL 1.0 shapes | rdflib 7.6 (BSD-3), pySHACL 0.40 (Apache-2.0), pyoxigraph 0.5 (MIT/Apache-2.0) for a store or SPARQL | parse with rdflib; validate examples with pySHACL |
| Process ontology | W3C SCXML 1.0 export (`xml.etree`); a transitions-style definition dict | python-statemachine 3.2 (MIT; full statecharts; its SCXML loader is experimental); transitions 0.9 (MIT) | load the export, replay a trace, compare the states reached |
| Metric vector | `losses(state) -> Mapping[str, float]`; scikit-learn's `loss(y_true, y_pred, *, sample_weight=None)` signature and `_loss`/`_error` naming; a streaming `update`/`compute`/`reset` protocol after torchmetrics | OpenTelemetry API and SDK 1.46 (observable gauges) for deployed instances; `make_scorer(..., greater_is_better=False)` for scikit-learn pipelines | compute each loss through the scikit-learn signature on fixtures |
| Logging policy | each entry a CloudEvents 1.0.2 envelope (required `id`, `source`, `specversion`, `type`; PD-4 also always sets `subject` and `time`) in JSON Lines, written through a stdlib `logging.Handler`; provenance in PROV-O terms | OpenTelemetry logs and traces; `prov` 3.3 (MIT) where PROV-O is serialised | validate entries with the `cloudevents` SDK |
| Role policy | NIST RBAC data; a Casbin PERM export (`model.conf`, `policy.csv`); roles from RFC 9068 token claims | pycasbin 2.8 (Apache-2.0) in process; OPA or Cedar where the organisation runs one | pycasbin enforces the export and agrees with byoo's check on a role × action × stage grid |
| Arrays and frames | the Array API standard (`__array_namespace__`); the Arrow PyCapsule interface (`__dataframe__` is deprecated in pandas 3.0) | numpy, xarray, pandas or polars, through narwhals 2.31 (MIT) where frames are wanted | array-api-strict in tests |
| MCP surface | tool descriptors as plain dicts shaped by the 2026-07-28 spec's JSON Schema (`inputSchema`, `outputSchema`, annotations) | `mcp>=2.4.1,<3` (MIT) in the surface package only (PD-1) | validate against `mcp_types` or the published schema |

Cautions:
- RDF 1.2 is a Candidate Recommendation and SHACL 1.2 a Working Draft. Emit RDF 1.1 (or `1.2-basic`) and SHACL 1.0 until they are Recommendations. rdflib's RDF 1.2 support was not confirmed.
- MCP's own Logging feature is deprecated in 2026-07-28, so byoo's logs must not build on it.
- python-statemachine's SCXML loader is marked experimental in 3.2.0; its definition dict is the steadier target.
- sismic and owlready2 are LGPL, and cedarpy declares no licence.
- Scientific Python's SPEC 2 is API dispatch, not entry points. The SPECs that apply are 0 (minimum dependency versions), 7 (an `rng` argument for seeded simulated sensors) and 8 (securing releases).

## 4. How a user would build a concrete class (proposed)

A concrete class stays a value returned by a factory, as WP14d made it; the factory's arguments play the part of scikit-learn's `__init__` parameters. These changes would make it easy to build with standard tools:
1. **A declared domain ontology:** variables with types, entities and their stages, as data that byoo emits as Turtle and SHACL. A user may author it in Turtle with rdflib and load it through a concrete adapter. The base never imports rdflib. This closes finding 1.
2. **A declared transition table** for the process ontology: source, action, destination and guard names, emitted as SCXML. A user may run it on python-statemachine in a concrete instance. `tau` becomes a component reading the table. This closes finding 2 and F-2.
3. **Named, typed slots.** The bound `Fill`s become `typing.Protocol`s with named methods (PD-6's adapter protocol, generalised). Entry-point discovery is an option beyond the findings, worth having only once fittings ship as separate packages. A `byoo.testing.check_sensor`, `check_actuator` and `check_processor` suite proves any fitting conforms, as `check_estimator` does. This closes findings 3 and 4.
4. **The metric as a mapping of named losses** with the scikit-learn signature, and oracles bind by name. byoo's losses read named variables of a state, not `(y_true, y_pred)`, so a scikit-learn metric drops in through a small adapter that selects the measured and estimated variables. This closes part of finding 6.
5. **The R-3 checker re-scoped** to its purpose: the reduced examples fill only slots. A separate conformance suite judges concrete classes. This closes finding 5.

## 5. Where the tools live

- **byoo (base):** stdlib only. It holds the Protocols, the declared ontology and transition table, and the exporters the findings need: Turtle and SCXML (findings 1 and 2) and the CloudEvents envelope PD-4 already writes. Their line cost is not yet measured, and it counts against R-12, where the core already stands over the limit (15,029 against 14,998, PD-3). Weighing it against the cutting candidates in WP15's brief is part of item 2 below.
- **Optional, as extras or concrete packages:** the SHACL export (pySHACL's users can build shapes from the declared ontology) and the Casbin export. PD-7 declined a second policy format and no finding asks for one, so Casbin stays a concrete-instance adapter unless he wants it. `byoo.testing` runs in the test group; only its Protocol checks ship.
- **byoo extras** (PD-6, PD-8): `rdf` (rdflib, pySHACL), `mongo`, and possibly `statechart` (python-statemachine) and `otel` (OpenTelemetry). R-K is still his ruling: whether extras count under R-12.
- **Concrete class packages:** depend on the tools their domain needs, the way tradespace's cubesat case keeps opensysml and z3 in its own group.
- **Deployed instances:** add the operational tools (OpenTelemetry SDK, pycasbin or OPA, a store driver) and the surface's `mcp`.

## 6. For his decision

1. Adopt "conform, do not depend", with a `byoo.testing` conformance suite, as a mission-level rule for the base.
2. Items 1 to 5 of section 4 as requirements for WP17 (detailed design) and phase 4, with their line cost weighed against R-12.
3. The standards per area in section 3, and whether a `statechart` and an `otel` extra join `rdf` and `mongo`.
4. PD-3's fingerprint defect (finding 7), fixed in WP15.
