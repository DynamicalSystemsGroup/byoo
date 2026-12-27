# Component map (WP15-D1)

Every physical item of byoo's core, surface and extras, derived from the logical records and the decision records PD-1 to PD-10. Nothing here is decided: each figure is taken from a decision's yaml or prose, and a row without a record is a finding. The test `tests/physical/test_physical_component_map.py` checks this file against `notes/mission-2/logical/board.md`, `boundaries.md` section 6, `FA-1.md` section 4, the decisions' yaml and `pyproject.toml` (requirements R-1, R-2, R-3, R-6).

## 1. How to read it

- **One row per logical component.** The twenty blocks of the board, `listing evaluation`, the six stores, the clock sensor fitting, and the thirteen items of FA-1's additions list (basis `block`, `listing`, `store`, `fitting`, `fa1`). Each appears once.
- **Cross rows** (basis `cross`) are the physical items that realise several logical items or none of the board's ids: the MCP seam, the codec, the hash, the adapters, the role policy and the rest. They trace to a requirement (`LR-n`), a handed-on item (`7.3-row-n`, `P-n`, `WP13-Dn`) or a logical block (`LB`, `OB`, `CN`). Lines are counted on the cross row that holds the code; the logical rows it serves say `via` and count none, so no estimate is counted twice.
- **Kinds.** `import` (a library from outside the standard library), `stdlib` (the standard library's module, with wrapper lines), `thin` (byoo's own code, with why no import does the job), `via` (realised by the rows it names).
- **Where.** `core` is `.py` under `src/byoo`; `surface` is `packages/byoo-surface` (PD-1); `extra:rdf` and `extra:mongo` are the extras of the one `byoo` distribution (PD-6, PD-8); `test` is a test group; `image` is the container file (PD-9).
- **Record.** The decision, or `default` with its paragraph. A default row is a block whose code no decision estimates: its lines are the kept core or phase 4's rewrite, inside the baseline.
- **Lines** are estimated code lines (ruling R-O), not measured, and are exactly the decisions' yaml figures: `thin_code_lines` (core), `surface_lines`, `extra_lines`.

## 2. The map

| Id | Logical item | Realisation | Where | Record |
|---|---|---|---|---|
| `b-request` | request | via `surface_seam` | surface | PD-1 |
| `b-disturbance-input` | disturbance input | via `adapter_flight` | core | PD-6 |
| `b-intake` | intake | thin code, not estimated (kept core) | core | default (board.md 4) |
| `b-identify` | identify | via `role_policy_core`, `s-authority-state`, `authority_http_wrapper` | core | PD-7 |
| `b-role-assignment` | role assignment | via `role_policy_core` | core | PD-7 |
| `b-observe` | observe | via `adapter_flight` | core | PD-6 |
| `b-role-check` | role check | via `role_policy_core` | core | PD-7 |
| `b-state-check` | state check | thin code, not estimated (kept core) | core | default (board.md 4) |
| `b-loss-inputs` | loss inputs | thin code, not estimated (kept core) | core | default (board.md 4) |
| `b-oracle-calls` | oracle calls | via `s-processor-jobs` | core | PD-5 |
| `b-loss-evaluation` | loss evaluation | thin code, not estimated (kept core) | core | default (board.md 4) |
| `b-rule-check` | rule check | thin code, not estimated (kept core) | core | default (board.md 4) |
| `b-decide` | decide | thin code, not estimated (kept core) | core | default (board.md 4) |
| `b-land` | land | via `adapter_flight`, `staleness_recheck` | core | PD-6 |
| `b-advance` | advance | thin code, not estimated (kept core) | core | default (board.md 4) |
| `b-raise-events` | raise events | thin code, not estimated (kept core) | core | default (board.md 4) |
| `b-verbose-persistence` | verbose persistence | via `s-logging-stores` | core | PD-4 |
| `b-logging-rules` | logging rules | thin code, not estimated (kept core) | core | default (board.md 4) |
| `b-logging-pipeline` | logging pipeline | via `s-logging-stores` | core | PD-4 |
| `b-reply` | reply | thin code, not estimated (kept core) | core | default (board.md 4) |
| `l-listing-evaluation` | listing evaluation | via `surface_seam` | surface | PD-1 |
| `s-verbose-store` | verbose_store | via `s-logging-stores` | core | PD-4 |
| `s-logging-stores` | logging_stores | thin code, 265 lines | core | PD-4 |
| `s-held-state` | held_state | stdlib `sqlite3 (standard library)` SQLite 3.8.8 or later, public domain (SQLite); PSF (module); wrapper 120 lines | core | PD-5 |
| `s-world-state` | world_state | via `adapter_flight` | core | PD-6 |
| `s-authority-state` | authority_state | thin code, 50 lines | core | PD-7 |
| `s-processor-jobs` | processor_jobs | stdlib `sqlite3 (standard library)` SQLite 3.8.8 or later, public domain (SQLite); PSF (module); wrapper 35 lines | core | PD-5 |
| `f-clock-sensor` | clock sensor | via `adapter_flight`, `staleness_recheck` | core | PD-6 |
| `a-w54` | W-54 | via `surface_seam` | surface | PD-1 |
| `a-w55` | W-55 | thin code, not estimated (kept core) | core | default (FA-1.md 4) |
| `a-cl5` | CL-5 | via `surface_seam` | surface | PD-1 |
| `a-w25-w26` | W-25, W-26 (existing) | thin code, not estimated (kept core) | core | default (FA-1.md 4) |
| `a-processed` | Processed | via `wire_codec` | core | PD-2 |
| `a-listing` | Listing | via `wire_codec` | core | PD-2 |
| `a-oracleinputs` | OracleInputs, widened | via `wire_codec` | core | PD-2 |
| `a-rawlosses` | RawLosses, widened | via `wire_codec` | core | PD-2 |
| `a-listing-rows` | Listing's rows, widened | via `wire_codec` | core | PD-2 |
| `a-result` | Result, widened | via `wire_codec`, `surface_seam` | core | PD-2 |
| `a-rel` | $\mathrm{Rel}_a$ | via `canonical_hash` | core | PD-3 |
| `a-action-kind` | each action's kind | via `canonical_hash` | core | PD-3 |
| `a-execute-hooks` | each execute's hooks | via `canonical_hash` | core | PD-3 |
| `surface_seam` | LR-7 | import `mcp` >=2.4.1,<3, MIT; wrapper 550 lines | surface | PD-1 |
| `wire_codec` | LR-2 | thin code, 130 lines | core | PD-2 |
| `wire_schema_builder` | LR-25 | import `pydantic` as locked with mcp (2.x); not a byoo pin, MIT (the package's own metadata, not re-verified here); wrapper 15 lines | surface | PD-2 |
| `canonical_hash` | 7.3-row-5 | thin code, 55 lines | core | PD-3 |
| `hash_oracle_test` | 7.3-row-5 | import `rfc8785` 0.1.4, Apache-2.0 (per its README) | test | PD-3 |
| `adapter_flight` | LB12 | thin code, 330 lines | core | PD-6 |
| `adapter_sqlite` | LB12 | stdlib `sqlite3 (standard library)` SQLite 3.8.8 or later, public domain (SQLite); PSF (module); wrapper 100 lines | core | PD-6 |
| `adapter_sysml` | LB12 | stdlib `urllib.request, json (standard library)` OMG Systems Modeling API 1.0, PSF (module); wrapper 400 lines | core | PD-6 |
| `adapter_rdf` | LB12 | import `rdflib` >=7.6,<8, BSD-3-Clause; wrapper 170 lines | extra:rdf | PD-6 |
| `adapter_mongo` | LB12 | import `pymongo` >=4.20,<5, Apache-2.0; wrapper 120 lines | extra:mongo | PD-6 |
| `role_policy_core` | LR-9 | thin code, 50 lines | core | PD-7 |
| `authority_http_wrapper` | LR-16 | thin code, 80 lines | surface | PD-7 |
| `core_import_split` | LB12 | thin code, 65 lines | core | PD-8 |
| `rdf_representation` | CN-34 | thin code, moved 1045 lines | extra:rdf | PD-8 |
| `image_definition` | OB5 | thin code, 0 counted lines | image | PD-9 |
| `staleness_recheck` | LR-42 | thin code, 65 lines | core | PD-10 |

The machine-readable table, with each row's library, range, licence, reason and `why_not_import`, is in section 5.

## 3. Summary

**Rows.** 57 in all, by location: core 45, extra:mongo 1, extra:rdf 2, image 1, surface 7, test 1. By kind: import 5, stdlib 4, thin 23, via 25. Rows carrying core lines: 12.

**Core runtime dependencies: none.** After PD-8 the core's `[project].dependencies` is empty (it is `rdflib` and `pyshacl` today, both moved to the extra `rdf`). The extras are `rdf` (`rdflib>=7.6,<8`, `pyshacl>=0.40.2,<0.41`) and `mongo` (`pymongo>=4.20,<5`, `dnspython>=2.7,<3`). The surface package imports `mcp>=2.4.1,<3` (with `starlette`, `uvicorn` and `pydantic` in its tree). `rfc8785` 0.1.4 is a test-group oracle and `uv` 0.14.0 a build-time tool. `sqlite3` is the standard library. No decision adds a core runtime dependency, so mission R-12's allowance for the MCP SDK in the core goes unused.

**R-12, stated once, per rulings R-O and R-K.** `scripts/count_core.py` counts every `.py` under `src/byoo` (the core, the extras' modules and the SQLite and SysML adapters included). All figures are estimated code lines, except the baseline, which is measured.

The core is already over the limit before any decision adds a line: today it counts 15,029 lines against a limit of 14,998, 31 over. The decisions' core lines are then added on top of a limit that is already passed, and the new estimate sums over it in both readings below. This is not hidden anywhere: PD-4, PD-5, PD-6, PD-7 and PD-10 each say it of their own additions.

| Quantity | Lines |
|---|---|
| Baseline today (`scripts/count_core.py`) | 15,029 |
| Limit (mission R-12) | 14,998 |
| Baseline over the limit | 31 |
| Core lines added by the decisions (sum of yaml `thin_code_lines`) | 1,665 |
| New extra lines: RDF adapter 170 and MongoDB adapter 120 (PD-6) | 290 |
| Moved lines, core to the extra `rdf` (PD-8) | 1,045 |
| Surface lines, outside the count (`surface_lines`: PD-1 550, PD-2 15, PD-7 80) | 645 |

| Reading | Calculation | Total | Over 14,998 |
|---|---|---|---|
| Extras counted (today's script; the moved lines stay in `src/byoo`) | 15,029 + 1,665 + 290 | 16,984 | 1,986 |
| Extras excluded (a count-script rule: a proposed revision for D-8, the chief engineer's call, not assumed) | 15,029 - 1,045 + 1,665 | 15,649 | 651 |

In neither reading does the core meet the limit. The core rows' estimates on their own sum to 1,665, which is below 14,998 (R-3 read alone), but they are additions to a baseline that has already passed it; the figure that bears on R-12 is the total. The SQLite and SysML adapters (500 lines) and the flight fillings (330) are core in both readings. Closing the gap is carried to D-8 as the chief engineer's call: a count rule, a net reduction in phase 4, or a change of the limit. This record does not resolve it.

## 4. Findings of this derivation

1. **The twenty blocks' own code has no estimate.** No decision sizes the base's engine blocks (intake, state check, decide and the rest): those rows are `default`, with 0 lines. The sums therefore count only what the decisions add or move, against the measured baseline.
2. **The decisions' yaml names no dependencies.** The yaml carries only `core_runtime_deps_added`; libraries are named in each record's prose. The test reads the named record's text for each dependency.
3. **Licence of `starlette`, `uvicorn` and `pydantic`** is stated in no decision; the table gives the packages' own metadata, marked not re-verified.
4. **Odd `serves` entries.** PD-8's and PD-9's yaml `serves` hold free-text references (for example `"WP15 scope"`), not ids. They are copied verbatim on the rows so the trace holds; the test cannot check them as ids.
5. **Handed-on ids.** `WP13-D3` and `WP13-D4` are WP13's deliverables D-3 and D-4 (`work-packages/WP13-scope-of-work.md`); `K-n` and `C-B4.6` are the contracts' ids, carried in `serves` and not verified as ids by the test.

## 5. Machine-readable table

```yaml
component_map:
  rows:
  - id: b-request
    logical: request
    basis: block
    kind: via
    location: surface
    pd: PD-1
    realised_by:
    - surface_seam
    note: The agent's credential and draft arrive as MCP tool calls (stdio, Streamable HTTP) or the command line
  - id: b-disturbance-input
    logical: disturbance input
    basis: block
    kind: via
    location: core
    pd: PD-6
    realised_by:
    - adapter_flight
    note: 'byoo ships no source of outside change: the systems'' own change signal is the adapter''s `changed`;
      the simulator''s plant is a test double'
  - id: b-intake
    logical: intake
    basis: block
    kind: thin
    why_not_import: 'The base''s own computation (board.md section 2); no library implements a byoo block. No decision
      estimates its lines: they are the kept core or phase 4''s rewrite, already in the 15,029 baseline'
    lines: 0
    location: core
    pd: default
    default_ref: notes/mission-2/logical/board.md#4-consistency-with-the-tier
  - id: b-identify
    logical: identify
    basis: block
    kind: via
    location: core
    pd: PD-7
    realised_by:
    - role_policy_core
    - s-authority-state
    - authority_http_wrapper
    note: Contract and typed outcomes in the core; verifier supplied by the adopter (none shipped)
  - id: b-role-assignment
    logical: role assignment
    basis: block
    kind: via
    location: core
    pd: PD-7
    realised_by:
    - role_policy_core
  - id: b-observe
    logical: observe
    basis: block
    kind: via
    location: core
    pd: PD-6
    realised_by:
    - adapter_flight
  - id: b-role-check
    logical: role check
    basis: block
    kind: via
    location: core
    pd: PD-7
    realised_by:
    - role_policy_core
  - id: b-state-check
    logical: state check
    basis: block
    kind: thin
    why_not_import: 'The base''s own computation (board.md section 2); no library implements a byoo block. No decision
      estimates its lines: they are the kept core or phase 4''s rewrite, already in the 15,029 baseline'
    lines: 0
    location: core
    pd: default
    default_ref: notes/mission-2/logical/board.md#4-consistency-with-the-tier
    note: PD-10's permit data and landing re-check are their own row (staleness_recheck)
  - id: b-loss-inputs
    logical: loss inputs
    basis: block
    kind: thin
    why_not_import: 'The base''s own computation (board.md section 2); no library implements a byoo block. No decision
      estimates its lines: they are the kept core or phase 4''s rewrite, already in the 15,029 baseline'
    lines: 0
    location: core
    pd: default
    default_ref: notes/mission-2/logical/board.md#4-consistency-with-the-tier
  - id: b-oracle-calls
    logical: oracle calls
    basis: block
    kind: via
    location: core
    pd: PD-5
    realised_by:
    - s-processor-jobs
    note: The processor itself is the adopter's (OB2); byoo's side is the hook, the ticket and the job table
  - id: b-loss-evaluation
    logical: loss evaluation
    basis: block
    kind: thin
    why_not_import: 'The base''s own computation (board.md section 2); no library implements a byoo block. No decision
      estimates its lines: they are the kept core or phase 4''s rewrite, already in the 15,029 baseline'
    lines: 0
    location: core
    pd: default
    default_ref: notes/mission-2/logical/board.md#4-consistency-with-the-tier
  - id: b-rule-check
    logical: rule check
    basis: block
    kind: thin
    why_not_import: 'The base''s own computation (board.md section 2); no library implements a byoo block. No decision
      estimates its lines: they are the kept core or phase 4''s rewrite, already in the 15,029 baseline'
    lines: 0
    location: core
    pd: default
    default_ref: notes/mission-2/logical/board.md#4-consistency-with-the-tier
    note: PD-10's compared and uncompared reads are in staleness_recheck
  - id: b-decide
    logical: decide
    basis: block
    kind: thin
    why_not_import: 'The base''s own computation (board.md section 2); no library implements a byoo block. No decision
      estimates its lines: they are the kept core or phase 4''s rewrite, already in the 15,029 baseline'
    lines: 0
    location: core
    pd: default
    default_ref: notes/mission-2/logical/board.md#4-consistency-with-the-tier
    note: 'PD-10 adds the permit''s clock-guard data, counted in '
  - id: b-land
    logical: land
    basis: block
    kind: via
    location: core
    pd: PD-6
    realised_by:
    - adapter_flight
    - staleness_recheck
  - id: b-advance
    logical: advance
    basis: block
    kind: thin
    why_not_import: 'The base''s own computation (board.md section 2); no library implements a byoo block. No decision
      estimates its lines: they are the kept core or phase 4''s rewrite, already in the 15,029 baseline'
    lines: 0
    location: core
    pd: default
    default_ref: notes/mission-2/logical/board.md#4-consistency-with-the-tier
  - id: b-raise-events
    logical: raise events
    basis: block
    kind: thin
    why_not_import: 'The base''s own computation (board.md section 2); no library implements a byoo block. No decision
      estimates its lines: they are the kept core or phase 4''s rewrite, already in the 15,029 baseline'
    lines: 0
    location: core
    pd: default
    default_ref: notes/mission-2/logical/board.md#4-consistency-with-the-tier
  - id: b-verbose-persistence
    logical: verbose persistence
    basis: block
    kind: via
    location: core
    pd: PD-4
    realised_by:
    - s-logging-stores
  - id: b-logging-rules
    logical: logging rules
    basis: block
    kind: thin
    why_not_import: 'The base''s own computation (board.md section 2); no library implements a byoo block. No decision
      estimates its lines: they are the kept core or phase 4''s rewrite, already in the 15,029 baseline'
    lines: 0
    location: core
    pd: default
    default_ref: notes/mission-2/logical/board.md#4-consistency-with-the-tier
  - id: b-logging-pipeline
    logical: logging pipeline
    basis: block
    kind: via
    location: core
    pd: PD-4
    realised_by:
    - s-logging-stores
  - id: b-reply
    logical: reply
    basis: block
    kind: thin
    why_not_import: 'The base''s own computation (board.md section 2); no library implements a byoo block. No decision
      estimates its lines: they are the kept core or phase 4''s rewrite, already in the 15,029 baseline'
    lines: 0
    location: core
    pd: default
    default_ref: notes/mission-2/logical/board.md#4-consistency-with-the-tier
    note: The base's reply; the envelope that carries it to a caller is the surface's (surface_seam)
  - id: l-listing-evaluation
    logical: listing evaluation
    basis: listing
    kind: via
    location: surface
    pd: PD-1
    realised_by:
    - surface_seam
    note: Rows reach the caller as the catalogue and the envelope's `listing`; the rows' computation is the core's
      operations interface (LB13), which no decision estimates
  - id: s-verbose-store
    logical: verbose_store
    basis: store
    kind: via
    location: core
    pd: PD-4
    realised_by:
    - s-logging-stores
  - id: s-logging-stores
    logical: logging_stores
    basis: store
    kind: thin
    reason: Partitioned JSON Lines files, the mission's default log store, kept by weighted maximum (4.18 against
      3.97 for SQLite per date)
    why_not_import: 'Standard-library `os`, `json`, `hashlib`, `datetime` only; the rotating loggers have no case
      partition, append outcome or read, and no store library is in scope (S4: the mission''s default, files by
      date and case)'
    lines: 265
    location: core
    pd: PD-4
    serves:
    - verbose_store
    - logging_stores
    - K-2
    - 7.3-row-4
    - 7.3-row-7
    - 7.3-row-6
    - log-partition
    note: One adapter serves both stores; the 265 lines are counted once, here
  - id: s-held-state
    logical: held_state
    basis: store
    kind: stdlib
    library: sqlite3 (standard library)
    range: SQLite 3.8.8 or later
    licence: public domain (SQLite); PSF (module)
    reason: 'Conditional write is one SQL statement, which the stale test of land needs (S5: 4.35 against 4.20 and
      3.40)'
    why_not_import: The import is the standard library's; the lines are the shared helper (50, counted once, here),
      the version map and commit (25), the step lock, order and startup guard (30), the batched read (15)
    lines: 120
    location: core
    pd: PD-5
    dependency:
    - sqlite3
    serves:
    - held_state
    - LR-13
    - K-4
    - P-4
    - 7.3-row-6
  - id: s-world-state
    logical: world_state
    basis: store
    kind: via
    location: core
    pd: PD-6
    realised_by:
    - adapter_flight
    note: byoo carries no copy of the systems' state; only observe and land dereference the handle
  - id: s-authority-state
    logical: authority_state
    basis: store
    kind: thin
    reason: The file stand-in; an assertion, not an authentication
    why_not_import: A read-only file of verified claim sets keyed by the digest of the credential, for tests and
      local use; no authority library is in scope and the SDK ships no verifier
    lines: 50
    location: core
    pd: PD-7
    serves:
    - authority_state
    - identify.credential
    - identify.actor
    - identify.verdict
    note: PD-7 gives the stand-in as about 50 of its 100 core lines; the other 50 are role_policy_core
  - id: s-processor-jobs
    logical: processor_jobs
    basis: store
    kind: stdlib
    library: sqlite3 (standard library)
    range: SQLite 3.8.8 or later
    licence: public domain (SQLite); PSF (module)
    reason: 'A separate `jobs.db`: the processor''s data has its own lifecycle (S5)'
    why_not_import: The import is the standard library's; the lines are the jobs table, ticket issue, lookup, expiry
      and purge
    lines: 35
    location: core
    pd: PD-5
    dependency:
    - sqlite3
    serves:
    - processor_jobs
  - id: f-clock-sensor
    logical: clock sensor
    basis: fitting
    kind: via
    location: core
    pd: PD-6
    realised_by:
    - adapter_flight
    - staleness_recheck
    note: A fitting bound through observe; the flight observe's clock entry (PD-6) and the landing re-read (PD-10)
  - id: a-w54
    logical: W-54
    basis: fa1
    kind: via
    location: surface
    pd: PD-1
    realised_by:
    - surface_seam
    note: '`loss evaluation.processed` to `reply.processed`: the envelope''s `processed`'
  - id: a-w55
    logical: W-55
    basis: fa1
    kind: thin
    why_not_import: An engine wire inside the core, crossing no boundary; no library applies
    lines: 0
    location: core
    pd: default
    default_ref: notes/mission-2/logical/FA-1.md#4-new-wires-types-and-declarations
    note: The record reaches the stores only as persisted events (logging_stores)
  - id: a-cl5
    logical: CL-5
    basis: fa1
    kind: via
    location: surface
    pd: PD-1
    realised_by:
    - surface_seam
    note: '`listing evaluation.listing` to `reply.listing`: the envelope''s `listing`'
  - id: a-w25-w26
    logical: W-25, W-26 (existing)
    basis: fa1
    kind: thin
    why_not_import: Engine wires inside the core; present with an execute even where C-K3 and C-K4 are null
    lines: 0
    location: core
    pd: default
    default_ref: notes/mission-2/logical/FA-1.md#4-new-wires-types-and-declarations
  - id: a-processed
    logical: Processed
    basis: fa1
    kind: via
    location: core
    pd: PD-2
    realised_by:
    - wire_codec
  - id: a-listing
    logical: Listing
    basis: fa1
    kind: via
    location: core
    pd: PD-2
    realised_by:
    - wire_codec
  - id: a-oracleinputs
    logical: OracleInputs, widened
    basis: fa1
    kind: via
    location: core
    pd: PD-2
    realised_by:
    - wire_codec
  - id: a-rawlosses
    logical: RawLosses, widened
    basis: fa1
    kind: via
    location: core
    pd: PD-2
    realised_by:
    - wire_codec
  - id: a-listing-rows
    logical: Listing's rows, widened
    basis: fa1
    kind: via
    location: core
    pd: PD-2
    realised_by:
    - wire_codec
  - id: a-result
    logical: Result, widened
    basis: fa1
    kind: via
    location: core
    pd: PD-2
    realised_by:
    - wire_codec
    - surface_seam
  - id: a-rel
    logical: $\mathrm{Rel}_a$
    basis: fa1
    kind: via
    location: core
    pd: PD-3
    realised_by:
    - canonical_hash
    note: A declaration of the process ontology; part of the data fingerprinted by PD-3's tagged tree
  - id: a-action-kind
    logical: each action's kind
    basis: fa1
    kind: via
    location: core
    pd: PD-3
    realised_by:
    - canonical_hash
  - id: a-execute-hooks
    logical: each execute's hooks
    basis: fa1
    kind: via
    location: core
    pd: PD-3
    realised_by:
    - canonical_hash
    note: The hooks' callables are fingerprinted as `ref` tags; the hosted processor is the adopter's
  - id: surface_seam
    logical: LR-7
    basis: cross
    kind: import
    library: mcp
    range: '>=2.4.1,<3'
    licence: MIT
    reason: '2.x speaks the current stateless revision and is the actively released line; 1.x is in maintenance
      (S1: 3.90 against 2.75 and 2.40)'
    why_not_import: The SDK serves a tool list, but not byoo's catalogue from declarations, the envelope or the
      outcome mapping; one seam file holds every `mcp` import
    surface_lines: 550
    location: surface
    pd: PD-1
    dependency:
    - mcp
    - starlette
    - uvicorn
    serves:
    - LR-7
    - LR-8
    - LR-23
    - LR-26
    - LR-30
    - LR-33
    - 7.3-row-9
    - 7.3-row-14
    - WP13-D4
    - 7.3-row-8
    - P-4
    note: The MCP seam, the envelope and the verifier hook, in `byoo-surface`; the command line is a separate adapter
      that imports no `mcp`
  - id: wire_codec
    logical: LR-2
    basis: cross
    kind: thin
    reason: The logical dataclasses are the data standard; JSON, UTF-8, one value per message and per store line
    why_not_import: msgspec and pydantic would each be a new core dependency and still need the tagged layer (about
      half the code); the standard library's `json` is the import
    lines: 130
    location: core
    pd: PD-2
    serves:
    - 7.3-row-9
    - 7.3-row-5
    - 7.3-row-8
    - LR-2
    - LR-25
  - id: wire_schema_builder
    logical: LR-25
    basis: cross
    kind: import
    library: pydantic
    range: as locked with mcp (2.x); not a byoo pin
    licence: MIT (the package's own metadata, not re-verified here)
    reason: '`TypeAdapter` derives the envelope''s one schema from the same dataclasses; pydantic is present with
      the SDK anyway'
    why_not_import: The lines are the schema builder around `TypeAdapter`; the codec itself is wire_codec
    surface_lines: 15
    location: surface
    pd: PD-2
    dependency:
    - pydantic
    serves:
    - LR-25
  - id: canonical_hash
    logical: 7.3-row-5
    basis: cross
    kind: thin
    reason: SHA-256 over a JCS-style serialisation of the tagged tree under the domain tag `byoo.entry/1`
    why_not_import: '`rfc8785` is pure Python and could be imported, but it would be a third core runtime dependency
      against R-12; the serialiser is 45 lines and `hashlib` is the import'
    lines: 55
    location: core
    pd: PD-3
    serves:
    - 7.3-row-5
  - id: hash_oracle_test
    logical: 7.3-row-5
    basis: cross
    kind: import
    library: rfc8785
    range: 0.1.4
    licence: Apache-2.0 (per its README)
    reason: An oracle for the serialiser's tests, not a dependency of the core
    location: test
    pd: PD-3
    dependency:
    - rfc8785
  - id: adapter_flight
    logical: LB12
    basis: cross
    kind: thin
    reason: The adapter protocol and the two flight fillings (observe, land), under `byoo.adapters`
    why_not_import: No library supplies byoo's observe body, the stale test by token, the refused-confirm outcomes
      or the flight `apart`; the simulator's copying cannot be reused (S6)
    lines: 330
    location: core
    pd: PD-6
    serves:
    - P-3
    - 7.3-row-10
    - 7.3-row-11
    - WP13-D4
  - id: adapter_sqlite
    logical: LB12
    basis: cross
    kind: stdlib
    library: sqlite3 (standard library)
    range: SQLite 3.8.8 or later
    licence: public domain (SQLite); PSF (module)
    reason: The world adapter for a system owner's SQLite file; two connections, the reader `mode=ro`
    why_not_import: The import is the standard library's; the lines are the token and refusal contract; the 50-line
      helper is counted once in PD-5 (s-held-state)
    lines: 100
    location: core
    pd: PD-6
    dependency:
    - sqlite3
  - id: adapter_sysml
    logical: LB12
    basis: cross
    kind: stdlib
    library: urllib.request, json (standard library)
    range: OMG Systems Modeling API 1.0
    licence: PSF (module)
    reason: A client over the standard library against the OMG API's OpenAPI (S6 sub-study)
    why_not_import: 'No maintained Python client for the OMG API with users beyond its author: flexo-sysml, sysml2kit,
      mbse4u-sysmlv2-helpers and the reference client were declined (PD-6, RS1)'
    lines: 400
    location: core
    pd: PD-6
  - id: adapter_rdf
    logical: LB12
    basis: cross
    kind: import
    library: rdflib
    range: '>=7.6,<8'
    licence: BSD-3-Clause
    reason: 'The RDF world adapter: token by canonical description digest, whole-document write'
    why_not_import: rdflib is the import; the lines are the token and refusal contract around it
    extra_lines: 170
    location: extra:rdf
    pd: PD-6
    dependency:
    - rdflib
  - id: adapter_mongo
    logical: LB12
    basis: cross
    kind: import
    library: pymongo
    range: '>=4.20,<5'
    licence: Apache-2.0
    reason: 'The MongoDB world adapter: version-field filter on write, change stream where a replica set exists'
    why_not_import: pymongo is the import; the lines are the token and refusal contract around it
    extra_lines: 120
    location: extra:mongo
    pd: PD-6
    dependency:
    - pymongo
    - dnspython
  - id: role_policy_core
    logical: LR-9
    basis: cross
    kind: thin
    reason: The role check and mapping, the identify contract and glue, in the core
    why_not_import: 'The role check is a set lookup (a pure function, LR-9); pycasbin would add a second policy
      format and two dependencies (S7a: direct 450, pycasbin 305)'
    lines: 50
    location: core
    pd: PD-7
    serves:
    - LR-9
    - LR-10
    - LR-16
    - K-3
    - C-B4.6
    - WP13-D3
    note: The remaining 50 of PD-7's 100 core lines
  - id: authority_http_wrapper
    logical: LR-16
    basis: cross
    kind: thin
    reason: 'HTTP path of identify: 401 not verified, 503 authority unreachable (ruling R-J)'
    why_not_import: The SDK's `TokenVerifier` is only a protocol and stock middleware answers only 401; the surface
      needs its own `BearerAuthBackend` subclass and an `on_error` for 503
    surface_lines: 80
    location: surface
    pd: PD-7
    dependency:
    - mcp
    - starlette
  - id: core_import_split
    logical: LB12
    basis: cross
    kind: thin
    reason: 'Neither rdflib nor pyshacl is a core runtime dependency (S8: `move_both` 4.70)'
    why_not_import: 'This is the split of byoo''s own code: the three loader imports, `judge.py` and the four `__init__`
      files; no import does it'
    lines: 65
    location: core
    pd: PD-8
    serves:
    - LB12
    - LB3
    - CN-34
    - logical.md section 5.1
    - MISSION-2.md R-12
    - WP15 scope
  - id: rdf_representation
    logical: CN-34
    basis: cross
    kind: thin
    reason: The RDF representation under the extra; the core calls `conform` only through the domain contract
    why_not_import: 'Moved, not new: the loader, conformance runner, locality, Turtle view and `RegionJudge` leave
      the core for `byoo[rdf]` (1,025 lines in six files, less the 110 model lines that stay, plus the 130-line
      `RegionJudge`)'
    extra_lines: 1045
    moved: true
    location: extra:rdf
    pd: PD-8
    dependency:
    - rdflib
    - pyshacl
  - id: image_definition
    logical: OB5
    basis: cross
    kind: thin
    reason: 'Distroless final stage from a slim Python builder, one process per instance (S9: 4.25 against 4.05
      and 3.45)'
    why_not_import: A container file of about 40 lines under `deploy/`, not Python and not counted; no import exists
      for it
    lines: 0
    location: image
    pd: PD-9
    dependency:
    - uv
    serves:
    - OB5
    - mcp-image.md P1
    - RS5 "Options for D-2 and D-4"
    - WP15 scope D-4
    - the image's base
  - id: staleness_recheck
    logical: LR-42
    basis: cross
    kind: thin
    reason: Permit data for clock-reading guards, the re-check at landing, and the compared/uncompared split of
      reads
    why_not_import: The stale test, the conditions and the permit are byoo's own and the clock is the instance's
      sensor; nothing to import
    lines: 65
    location: core
    pd: PD-10
    serves:
    - LR-42
    - LR-43
    - P-1
    - P-2
  dependencies:
  - name: mcp
    range: '>=2.4.1,<3'
    licence: MIT
    scope: surface
    status: added
    pd: PD-1
    also_pd:
    - PD-7
    note: moves from `>=1.30,<2` in packages/byoo-surface; not in the core
  - name: starlette
    range: transitive of mcp
    licence: BSD-3-Clause (package metadata, not re-verified here)
    scope: surface
    status: transitive
    pd: PD-1
    also_pd:
    - PD-7
  - name: uvicorn
    range: transitive of mcp
    licence: BSD-3-Clause (package metadata, not re-verified here)
    scope: surface
    status: transitive
    pd: PD-1
  - name: pydantic
    range: transitive of mcp
    licence: MIT (package metadata, not re-verified here)
    scope: surface
    status: transitive
    pd: PD-2
  - name: rdflib
    range: '>=7.6,<8'
    licence: BSD-3-Clause
    scope: extra:rdf
    status: moved
    pd: PD-8
    also_pd:
    - PD-6
    note: leaves [project].dependencies
  - name: pyshacl
    range: '>=0.40.2,<0.41'
    licence: Apache-2.0
    scope: extra:rdf
    status: moved
    pd: PD-8
    note: leaves [project].dependencies; pulls owlrl and rdflib[html]
  - name: pymongo
    range: '>=4.20,<5'
    licence: Apache-2.0
    scope: extra:mongo
    status: added
    pd: PD-6
  - name: dnspython
    range: '>=2.7,<3'
    licence: ISC
    scope: extra:mongo
    status: added
    pd: PD-6
  - name: sqlite3
    range: SQLite 3.8.8 or later
    licence: public domain (SQLite)
    scope: stdlib
    status: stdlib
    pd: PD-5
    also_pd:
    - PD-6
  - name: rfc8785
    range: 0.1.4
    licence: Apache-2.0 (per its README)
    scope: test
    status: test
    pd: PD-3
  - name: uv
    range: 0.14.0
    licence: MIT or Apache-2.0
    scope: build
    status: added
    pd: PD-9
    note: build-time only, in the builder stage
  arithmetic:
    baseline_lines: 15029
    limit_lines: 14998
    baseline_over_limit: 31
    core_lines_added: 1665
    surface_lines: 645
    extra_lines_new: 290
    extra_lines_moved: 1045
    extras_counted_total: 16984
    extras_excluded_total: 15649
    extras_counted_over_limit: 1986
    extras_excluded_over_limit: 651
  counts_by_location:
    surface: 7
    core: 45
    test: 1
    extra:rdf: 2
    extra:mongo: 1
    image: 1
```
