# Prior-art survey for D-1

**Status:** input to D-1, not a finding. Read-only surveys of the local checkouts, 2026-12-20.

## The two pairings

**scat-tools** (`origin/dev` = `ae1ba7d`; the local `dev` branch is stale at `75c91f2`).

- uv, hatchling, Python ≥ 3.12; pydantic, PyYAML, rdflib. About 1,677 tests. CI runs ruff, pytest, lock check, assistant sync, metrics, `mkdocs build --strict`.
- The lifecycle is already data: the ` ```yaml lifecycle ` block in `contracts/lifecycle.md` (7 stages plus `unknown`; 20 transitions L1–L20, each with trigger, predicate `person` or `detect`, and decider), parsed by `src/scat_tools/guides/__init__.py` and checked against the code and the diagram by `tests/contracts/test_lifecycle.py`.
- Process state is mixed. The stage is a separate factor (`lifecycle.toml` at the vault root). Record status (stub, draft, done) is page frontmatter, declared in the domain TBox (`ontology/scat.ttl`, `scat:StatusValues`), and required fields depend on it (`scat:requiredFrom`): a coupling constraint.
- Policy in code (what R-1 and R-2 must remove from the base): the refusal of `done` (`mcp_server/server.py`, `ops/status.py`); the literal `"done"` across `checks/` and `ops/`; `STAGE_TOOLS` and `READING` in `mcp_server/stage.py`; attribution `MODES` in `vault.py:43`; role names in prose in `prompts.py`, `checks/vaultwide.py`.
- Domain models are generated from the TBox (`models.py`): the pattern to keep.
- Storage: a Markdown vault is canonical; TBox in Turtle; RDF export.

**ant-rdf** (branch `upgrade/5-parity`).

- uv, Python ≥ 3.11; rdflib, pyshacl, pydantic, typer; mypy strict. About 106 tests.
- Ontology: `ontology/material-semiotics-core.ttl`, `ant-prov-align.ttl`; SHACL in three tiers (`shapes/ant-shapes-{core,warnings,lint}.ttl`). Pydantic models hand-written, so a term change touches OWL, models, serializer and CLI together (the ant-gvrn atomicity rule).
- Commitments C1–C9 (`ONTOLOGICAL_COMMITMENTS.md`): symmetry, relationality, enactment (`perPractice`), precariousness with waivers, multiplicity (perspective = named graph), machine verification vs human validation, one mechanism with many front-ends.
- No project lifecycle. Process is the ingest loop (dry run, review document, confirmation, commit), tiered severity, append-only waivers, and a harness-level permission list in `.claude/settings.json`.
- `ant:hasStatus` (Stabilized, Precarious, Unravelled) is domain content, not process state: not to be confused with SCAT's status.
- Worked cases: `instances/cases/{hotel-keys,koi,pi-learning,scallops}`; koi has several perspectives.
- Storage: deterministic Turtle per perspective is canonical; briefs and wiki are derived, and byte-determinism is tested.

## Prior art (not pairings)

- **eBike** (`ebike`, `packages/expert-systems-framework/src/esf/types.py`): the closest existing framework/domain split. The framework fixes the loop (ASK → INGEST → CONFORM → CONFIRM), four gate outcomes (accepted, accepted with modifications, rejected, rejected with re-entry) and source layers (human, LLM interpretation, deterministic); "workflow stages are domain-defined strings". A domain supplies a `DomainConfig` (stages, transition graph, guards keyed `"A->B"`, tools, views). Admissible actions are deontic tables (SHALL, SHOULD, SHALL NOT per tool per stage and step). `eBike-library` treats the lifecycle as a process grammar of gated blocks; `eBike-GDS-documentation` holds the GDS primer (X, U: X → ℘(U), g, f, h = f∘g).
- **CAIE with Humane Intelligence** (`caie-spec`, `caie-epo-prototpye`): an explicit pairing of a domain-independent process ontology (EPO: P-Plan + EARL + PROV-O) with an expert-supplied domain ontology (DSO) as a parameter; derived artifacts are a function of (EPO, DSO). Two nested cycles (contracting; evaluation) with a nesting shape check. Distinct roles (domain expert attests; operator never attests; sponsor signs). Conformance (record vs shapes) kept apart from conformity (attested by a person); three-valued outcomes. Open concern C-43: shapes alone pass a record missing a plan approval, so completeness needs its own check. The 7-step OB-CAIE paper itself is not held locally.
- **dsg-governed-system**: a fixed core bound by domain realisations that must bind every core interface; per-object state machines with independent dimensions and no global state enum; events and projections; typed refusals recorded as results.
- **gds-core** (`gds-framework`, imported as `gds`): a composition algebra and `GDSSpec` registry (BoundaryAction, Policy, Mechanism). No surveyed tool imports it.

## What D-1 should test against this

1. The loop shape (propose, conform, confirm, commit or return) and gate outcomes as candidate base mechanism; stages, roles and statuses as parameters.
2. Nesting of process machines, with a check that inner steps are wired to outer ones.
3. Admissibility as data (a deontic table over stage, step, role, action); typed, recorded refusals; only person predicates attest.
4. Coupling constraints between X_D and X_P (OD-8), starting from SCAT's `requiredFrom`.
5. Completeness as its own check, beyond shape conformance.
6. Neither canonical store (Markdown, RDF) nor conformance engine (Python rules, SHACL) hard-wired: the substance of D-6.
