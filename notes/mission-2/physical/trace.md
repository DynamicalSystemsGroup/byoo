# Trace: handed-on items and physical items (WP15-D7)

Every item the logical level handed on has a disposition below, and every physical item (each decision record, each process of `deployment.md`) traces to a logical or handed-on item. `tests/physical/test_physical_trace.py` finds the handed-on items by scanning `boundaries.md` (section 7's rows, `P-1` to `P-4` and two named paragraphs, `K-5`, section 8's flagged list), `deployment.md` section 9's gaps and the decision records' `serves` lists, and checks each is here exactly once. The yaml block at the end is the source of truth; the tables repeat it.

Dispositions:

- `settled`: a decision record settles it; the record's `serves` includes the id.
- `settled-logical`: the logical record settled it and leaves the physical level nothing to add (boundaries.md says so).
- `carried`: not settled here; carried to a named later package, with the reason. `WP17` is the detailed design (the scope's D-8 proposes folding it into WP15; the carry then moves with it). `phase-4` is the core build.
- `proposed-revision`: the fix is a change to a logical, functional or mission record, proposed in D-8 (table A2); this package does not edit those records.

`component-map.md` (D-1) did not exist when this was written; table B traces the decision records and `deployment.md` only. A row of the map traces to its decision record, so the map's rows join table B when it lands.

## A. Handed-on items

| Id | Item | Disposition | Where | Reason |
|---|---|---|---|---|
| `7.3-row-1` | spec 7.3 row 1: revision of the records each departure names | carried | WP14d | the revisions are WP14d's D-9; no physical choice is open |
| `7.3-row-2` | spec 7.3 row 2: revision of the records for the gap readings | carried | WP14d | carried by WP14d's D-9 as row 1 is |
| `7.3-row-3` | spec 7.3 row 3 / G-11: the parameterised listing form (a row evaluated for named parameters; `unevaluated`) | carried | WP17 | boundaries.md sets the whole-listing form as the default and the parameterised form as physical and future; PD-6 finds it no adapter matter (same reads under its clause 6), so it is a component design, not a library choice |
| `7.3-row-4` | spec 7.3 row 4: the predecessor link of an entry | settled | PD-4 | no link field is kept; no hash chain; deletion detection reopens it |
| `7.3-row-5` | spec 7.3 row 5: the schema version and the hash's byte form | settled | PD-3 | `byooschema` `byoo.entry/1` selects the hash rule; the byte form is RFC 8785 text over a type-tagged tree |
| `7.3-row-6` | spec 7.3 row 6: the refusal type for a store that declines an append | settled | PD-4 | no new type: a declined or failed append is cannot-be-determined on `entries`, naming the store, the action staying permitted; PD-5 gives the committed-after-landing case |
| `7.3-row-7` | spec 7.3 row 7: the partition of the measurement's and refusal's events | settled | PD-4 | the `no-case` partition by date, `date=<UTC date>/no-case/` |
| `7.3-row-8` | spec 7.3 row 8: the transport of a class's declarations to a bound fill | settled | PD-1 | the server's mechanism: the declarations travel as the read-only versioned view handed at binding; PD-2 gives their wire form |
| `7.3-row-9` | spec 7.3 row 9: the wire format and encoding of each wire's type | settled | PD-2 | stdlib `json` codec over a tagged layer for the 19 types that cross; PD-1 carries them in the envelope |
| `7.3-row-10` | spec 7.3 row 10: the form of World, a handle | settled | PD-6 | the adapters are the handle; the read contract keeps the dereference to observe and land |
| `7.3-row-11` | spec 7.3 row 11: observe's read set; batching and caching | settled | PD-6 | batched read per adapter under the read contract; the held-state side is PD-5's batched read |
| `7.3-row-12` | spec 7.3 row 12: the source of the metric's version | settled-logical | boundaries.md | the metric vector declares its own version; refusing an undeclared one is K-5, traced separately |
| `7.3-row-13` | spec 7.3 row 13: the reduced step is the class with its instance's settings | settled-logical | boundaries.md | the class with the binding's settings; no physical content |
| `7.3-row-14` | spec 7.3 row 14: how the surface gathers the result and the entries | settled | PD-1 | one JSON envelope: `outcome`, `result`, `entries` |
| `metric-version-source` | boundaries.md section 7, 'The metric version's source' | settled-logical | boundaries.md | settled in the paragraph: declared by the metric vector, fingerprinted with the declarations; the refusal is K-5 |
| `log-partition` | boundaries.md section 7, 'The log's partition': storage keys, indexes, retention | settled | PD-4 | `<root>/<store>/date=<UTC date>/case=<slug>~<hash>/entries.jsonl`; the directory is the index; retention deletes whole date directories |
| `P-1` | boundaries.md section 7, P-1: clock-reading guards and the stale test | settled | PD-10 | re-check clock-reading guards at landing; the permit carries their names and the values they read (see d8-permit-clock-data) |
| `P-2` | boundaries.md section 7, P-2: tolerance-based staleness | settled | PD-10 | an inform-only estimate's reads stay in the permit but leave the stale test (see d8-staleness-propositions) |
| `P-3` | boundaries.md section 7, P-3: listing reads of a stateful source | settled | PD-6 | the sensor read contract: a read starts nothing; a listing consumes nothing; `volatile` is the only exemption |
| `P-4` | boundaries.md section 7, P-4: jobs of the hosted processors (tickets) | settled | PD-5 | `jobs.db`; `secrets.token_urlsafe(16)` tickets, bound to the case, to the actor where private; PD-1 gives the surface side |
| `K-5` | boundaries.md section 5, K-5: policy versions declared, published and refused if undeclared | carried | WP17 | custodian-owned and physical, and no PD realises it (deployment.md section 9, gap 12): the design of where versions are published and fingerprinted is a component design |
| `flag-1` | boundaries.md section 8, flag 1: rows 1 and 2 are record revisions | carried | WP14d | as rows 1 and 2 |
| `flag-2` | boundaries.md section 8, flag 2: Entries whole or only the append outcome | settled | PD-1 | the envelope carries the entries, each PD-4's stored line, per row 14 |
| `flag-3` | boundaries.md section 8, flag 3: listing evaluation placed at the operators' boundary | settled-logical | boundaries.md | the ACE's reading of a boundary placement; no physical content |
| `flag-4` | boundaries.md section 8, flag 4: `held_state` assigned to the custodian's storage fitting | settled | PD-5 | `held.db`, in the custodian's state volume |
| `flag-5` | boundaries.md section 8, flag 5: command's views and their read path | carried | WP17 | the access path is undecided (deployment.md gap 11); scope D-4 allows read actions only, so the reader is a component design |
| `flag-6` | boundaries.md section 8, flag 6: `land.world` names two ports | settled-logical | boundaries.md | a counting convention for a logical test; no physical content |
| `flag-7` | boundaries.md section 8, flag 7: the clock sensor, a fitting not a block | carried | phase-4 | its physical source is carried to phase 4 (deployment.md section 7); PD-4 and PD-5 use the bound clock's `instant()` |
| `flag-8` | boundaries.md section 8, flag 8: the clock-guard exception (P-1) | settled | PD-10 | as P-1 |
| `flag-9` | boundaries.md section 8, flag 9: tolerance staleness (P-2) | settled | PD-10 | as P-2 |
| `flag-10` | boundaries.md section 8, flag 10: listing reads of a stateful source (P-3) | settled | PD-6 | as P-3 |
| `WP13-D4` | WP13's items left to D-4: the MCP SDK line and the envelope | settled | PD-1 | `mcp>=2.4.1,<3` in the surface, none in the core; one JSON envelope |
| `WP13-D3` | WP13's role-policy authority study (trade-studies/role-policy-authority.md), recommendation A | settled | PD-7 | the role check is thin core code; the verifier is the adopter's |
| `authority_state` | boundaries.md section 6: `authority_state` | settled | PD-7 | owned by PD-7 alone (ruling R-B); a stand-in file for tests and local use |
| `identify.credential` | boundaries.md section 6: identify's credential port | settled | PD-7 | the credential reaches identify and is never kept (K-3) |
| `identify.actor` | boundaries.md section 6: identify's actor port | settled | PD-7 | `Who.subject` is `<iss>#<sub>` |
| `identify.verdict` | boundaries.md section 6: identify's verdict port | settled | PD-7 | the one output leading to decide |
| `logical.md section 5.1` | architecture/logical.md section 5.1: core runtime dependencies | settled | PD-8 | rdflib and pyshacl move to the extra `byoo[rdf]` |
| `MISSION-2.md R-12` | MISSION-2.md R-12: the dependency and line limits | settled | PD-8 | no core runtime dependency after the split; the line count is shown under both readings |
| `WP15 scope` | WP15 scope, 'Agent's defaults': rdflib and pySHACL | settled | PD-8 | as above |
| `mcp-image.md P1` | trade-studies/mcp-image.md P1: the image's base | settled | PD-9 | distroless Python on the locked venv, uid 65532 |
| `RS5 "Options for D-2 and D-4"` | RS5, 'Options for D-2 and D-4' | settled | PD-9 | the image options RS5 lists are scored in S9 |
| `WP15 scope D-4` | WP15 scope D-4: the image | settled | PD-9 | the image definition is the surface's |
| `the image's base` | WP15 scope, 'Agent's defaults': the image's base | settled | PD-9 | as above |
| `gap-1` | deployment.md gap 1: package name `byoo-surface` against 'No `byoo-surface`' | proposed-revision | d8-surface-package-name | MISSION-2.md and PD-1/PD-9 disagree; amending either is outside this package |
| `gap-2` | deployment.md gap 2: MCP line against the workspace lock | carried | phase-4 | the lock resolution is a build step; PD-1 states the move and PD-9 the packages |
| `gap-3` | deployment.md gap 3: the command line against the single writer | carried | WP17 | PD-4 and PD-5 allow one owning process per root; which process the CLI is needs a design call |
| `gap-4` | deployment.md gap 4: ports and environment names | carried | phase-4 | the surface build fixes them; no choice is open in the architecture |
| `gap-5` | deployment.md gap 5: the existing Containerfile against PD-9 | carried | phase-4 | PD-9 routes the replacement to its phase-4 unit |
| `gap-6` | deployment.md gap 6: Python 3.13 in the image, 3.12 in CI | carried | phase-4 | PD-9 flags it; CI and image move together at build |
| `gap-7` | deployment.md gap 7: `/healthz` and authentication | carried | phase-4 | the route belongs to the surface's Starlette app built there |
| `gap-8` | deployment.md gap 8: the step lock's owner | carried | WP17 | PD-1 and PD-5 each name the other; a design call between them |
| `gap-9` | deployment.md gap 9: where the stand-in file sits | carried | WP17 | PD-7 owns it, PD-9's two volumes do not hold it; a layout call |
| `gap-10` | deployment.md gap 10: reconciliation of a divergence | carried | WP17 | PD-5 requires the custodian to reconcile and no record gives the procedure |
| `gap-11` | deployment.md gap 11: command's read path and the log volume's mount | carried | WP17 | as flag-5 |
| `gap-12` | deployment.md gap 12: no PD realises K-5 or the clock's physical source | carried | WP17 | K-5 as its own row; the clock source is flag-7, carried to phase 4 |
| `gap-13` | deployment.md gap 13: mounts for the RDF temp file and a SQLite world file | carried | phase-4 | the image's phase-4 unit fixes the mounts, with PD-9's volumes |
| `gap-14` | deployment.md gap 14: secret delivery for world systems and the stdio credential | carried | WP17 | no record decides it |
| `gap-15` | deployment.md gap 15: the `rdf` extra pulls pyshacl for an adapter that does not need it | carried | phase-4 | PD-8 accepts the cost; the split's build measures it |

### A2. Proposed revisions for D-8

| Id | Raised by | Proposal |
|---|---|---|
| `d8-permit-clock-data` | PD-10 | the permit gains its clock-reading guards' names and the values they read; the permit's hash and log entry change with it |
| `d8-staleness-propositions` | PD-10 | spec 4.9 DEP-11 and Propositions 3 and 7a revised for the re-check at landing and the inform-only estimate outside the stale test; placement.md section 4 and P-1, P-2 struck |
| `d8-issuer-in-who` | PD-7, PD-3 | the issuer becomes a first-class field of `Who`; today it rides in `Who.subject` as `<iss>#<sub>` |
| `d8-missing-token-in-trail` | PD-1, PD-7 | an absent token over HTTP is a bare 401 outside the trail, a gap against C-B5.2 and C-P4.1 |
| `d8-count-script-exclusion` | PD-6, PD-7, PD-8 | `scripts/count_core.py` excludes the modules of an extra from the R-12 count (the chief engineer's call) |
| `d8-listing-mode-flag` | PD-6 | an explicit listing-mode flag through `listing._reading`, `binding.observe` and the flight filling, the alternative to the `apart` copy |
| `d8-clock-volatile` | PD-6 | `ClockSensor` gains a `volatile` attribute |
| `d8-k2-startup-guard-reading` | PD-5 | K-2 is read as: no check reads a store; the startup guard comparing the log's `last_n()` with the held `n` is not a check |
| `d8-jobs-release-hook` | PD-5 | a `release(handle)` hook on `Jobs`, called for each expired job |
| `d8-surface-package-name` | PD-1 | settle `byoo-surface` against the mission's 'No byoo-surface' (an amendment to MISSION-2.md or to PD-1 and PD-9) |

## B. Physical items

Each traces to the logical items and handed-on ids its decision record serves; a deployment process traces to the records that host it.

| Item | Traces to |
|---|---|
| `PD-1` | LR-7, LR-8, LR-23, LR-26, LR-30, LR-33, 7.3-row-9, 7.3-row-14, WP13-D4, 7.3-row-8, P-4 |
| `PD-2` | 7.3-row-9, 7.3-row-5, 7.3-row-8, LR-2, LR-25 |
| `PD-3` | 7.3-row-5 |
| `PD-4` | verbose_store, logging_stores, K-2, 7.3-row-4, 7.3-row-7, 7.3-row-6, log-partition |
| `PD-5` | held_state, processor_jobs, LR-13, K-4, P-4, 7.3-row-6 |
| `PD-6` | P-3, 7.3-row-10, 7.3-row-11, WP13-D4 |
| `PD-7` | LR-9, LR-10, LR-16, K-3, C-B4.6, WP13-D3, authority_state, identify.credential, identify.actor, identify.verdict |
| `PD-8` | LB12, LB3, CN-34, logical.md section 5.1, MISSION-2.md R-12, WP15 scope |
| `PD-9` | OB5, mcp-image.md P1, RS5 "Options for D-2 and D-4", WP15 scope D-4, the image's base |
| `PD-10` | LR-42, LR-43, P-1, P-2 |
| `deployment:instance_process` | PD-1, PD-7, PD-9 |
| `deployment:cli_adapter` | PD-1 |
| `deployment:image_build` | PD-9 |

```yaml
trace:
  handed_on:
  - id: 7.3-row-1
    source: 'spec 7.3 row 1: revision of the records each departure names'
    disposition: carried
    to: WP14d
    reason: the revisions are WP14d's D-9; no physical choice is open
  - id: 7.3-row-2
    source: 'spec 7.3 row 2: revision of the records for the gap readings'
    disposition: carried
    to: WP14d
    reason: carried by WP14d's D-9 as row 1 is
  - id: 7.3-row-3
    source: 'spec 7.3 row 3 / G-11: the parameterised listing form (a row evaluated for named parameters; `unevaluated`)'
    disposition: carried
    to: WP17
    reason: boundaries.md sets the whole-listing form as the default and the parameterised form as physical and future; PD-6 finds it no adapter matter (same reads under its clause 6), so it is a component design, not a library choice
  - id: 7.3-row-4
    source: 'spec 7.3 row 4: the predecessor link of an entry'
    disposition: settled
    pd: PD-4
    reason: no link field is kept; no hash chain; deletion detection reopens it
  - id: 7.3-row-5
    source: 'spec 7.3 row 5: the schema version and the hash''s byte form'
    disposition: settled
    pd: PD-3
    reason: '`byooschema` `byoo.entry/1` selects the hash rule; the byte form is RFC 8785 text over a type-tagged tree'
  - id: 7.3-row-6
    source: 'spec 7.3 row 6: the refusal type for a store that declines an append'
    disposition: settled
    pd: PD-4
    reason: 'no new type: a declined or failed append is cannot-be-determined on `entries`, naming the store, the action staying permitted; PD-5 gives the committed-after-landing case'
  - id: 7.3-row-7
    source: 'spec 7.3 row 7: the partition of the measurement''s and refusal''s events'
    disposition: settled
    pd: PD-4
    reason: the `no-case` partition by date, `date=<UTC date>/no-case/`
  - id: 7.3-row-8
    source: 'spec 7.3 row 8: the transport of a class''s declarations to a bound fill'
    disposition: settled
    pd: PD-1
    reason: 'the server''s mechanism: the declarations travel as the read-only versioned view handed at binding; PD-2 gives their wire form'
  - id: 7.3-row-9
    source: 'spec 7.3 row 9: the wire format and encoding of each wire''s type'
    disposition: settled
    pd: PD-2
    reason: stdlib `json` codec over a tagged layer for the 19 types that cross; PD-1 carries them in the envelope
  - id: 7.3-row-10
    source: 'spec 7.3 row 10: the form of World, a handle'
    disposition: settled
    pd: PD-6
    reason: the adapters are the handle; the read contract keeps the dereference to observe and land
  - id: 7.3-row-11
    source: 'spec 7.3 row 11: observe''s read set; batching and caching'
    disposition: settled
    pd: PD-6
    reason: batched read per adapter under the read contract; the held-state side is PD-5's batched read
  - id: 7.3-row-12
    source: 'spec 7.3 row 12: the source of the metric''s version'
    disposition: settled-logical
    reason: the metric vector declares its own version; refusing an undeclared one is K-5, traced separately
  - id: 7.3-row-13
    source: 'spec 7.3 row 13: the reduced step is the class with its instance''s settings'
    disposition: settled-logical
    reason: the class with the binding's settings; no physical content
  - id: 7.3-row-14
    source: 'spec 7.3 row 14: how the surface gathers the result and the entries'
    disposition: settled
    pd: PD-1
    reason: 'one JSON envelope: `outcome`, `result`, `entries`'
  - id: metric-version-source
    source: boundaries.md section 7, 'The metric version's source'
    disposition: settled-logical
    reason: 'settled in the paragraph: declared by the metric vector, fingerprinted with the declarations; the refusal is K-5'
  - id: log-partition
    source: 'boundaries.md section 7, ''The log''s partition'': storage keys, indexes, retention'
    disposition: settled
    pd: PD-4
    reason: '`<root>/<store>/date=<UTC date>/case=<slug>~<hash>/entries.jsonl`; the directory is the index; retention deletes whole date directories'
  - id: P-1
    source: 'boundaries.md section 7, P-1: clock-reading guards and the stale test'
    disposition: settled
    pd: PD-10
    reason: re-check clock-reading guards at landing; the permit carries their names and the values they read (see d8-permit-clock-data)
  - id: P-2
    source: 'boundaries.md section 7, P-2: tolerance-based staleness'
    disposition: settled
    pd: PD-10
    reason: an inform-only estimate's reads stay in the permit but leave the stale test (see d8-staleness-propositions)
  - id: P-3
    source: 'boundaries.md section 7, P-3: listing reads of a stateful source'
    disposition: settled
    pd: PD-6
    reason: 'the sensor read contract: a read starts nothing; a listing consumes nothing; `volatile` is the only exemption'
  - id: P-4
    source: 'boundaries.md section 7, P-4: jobs of the hosted processors (tickets)'
    disposition: settled
    pd: PD-5
    reason: '`jobs.db`; `secrets.token_urlsafe(16)` tickets, bound to the case, to the actor where private; PD-1 gives the surface side'
  - id: K-5
    source: 'boundaries.md section 5, K-5: policy versions declared, published and refused if undeclared'
    disposition: carried
    to: WP17
    reason: 'custodian-owned and physical, and no PD realises it (deployment.md section 9, gap 12): the design of where versions are published and fingerprinted is a component design'
  - id: flag-1
    source: 'boundaries.md section 8, flag 1: rows 1 and 2 are record revisions'
    disposition: carried
    to: WP14d
    reason: as rows 1 and 2
  - id: flag-2
    source: 'boundaries.md section 8, flag 2: Entries whole or only the append outcome'
    disposition: settled
    pd: PD-1
    via: 7.3-row-14
    reason: the envelope carries the entries, each PD-4's stored line, per row 14
  - id: flag-3
    source: 'boundaries.md section 8, flag 3: listing evaluation placed at the operators'' boundary'
    disposition: settled-logical
    reason: the ACE's reading of a boundary placement; no physical content
  - id: flag-4
    source: 'boundaries.md section 8, flag 4: `held_state` assigned to the custodian''s storage fitting'
    disposition: settled
    pd: PD-5
    via: held_state
    reason: '`held.db`, in the custodian''s state volume'
  - id: flag-5
    source: 'boundaries.md section 8, flag 5: command''s views and their read path'
    disposition: carried
    to: WP17
    reason: the access path is undecided (deployment.md gap 11); scope D-4 allows read actions only, so the reader is a component design
  - id: flag-6
    source: 'boundaries.md section 8, flag 6: `land.world` names two ports'
    disposition: settled-logical
    reason: a counting convention for a logical test; no physical content
  - id: flag-7
    source: 'boundaries.md section 8, flag 7: the clock sensor, a fitting not a block'
    disposition: carried
    to: phase-4
    reason: its physical source is carried to phase 4 (deployment.md section 7); PD-4 and PD-5 use the bound clock's `instant()`
  - id: flag-8
    source: 'boundaries.md section 8, flag 8: the clock-guard exception (P-1)'
    disposition: settled
    pd: PD-10
    via: P-1
    reason: as P-1
  - id: flag-9
    source: 'boundaries.md section 8, flag 9: tolerance staleness (P-2)'
    disposition: settled
    pd: PD-10
    via: P-2
    reason: as P-2
  - id: flag-10
    source: 'boundaries.md section 8, flag 10: listing reads of a stateful source (P-3)'
    disposition: settled
    pd: PD-6
    via: P-3
    reason: as P-3
  - id: WP13-D4
    source: 'WP13''s items left to D-4: the MCP SDK line and the envelope'
    disposition: settled
    pd: PD-1
    reason: '`mcp>=2.4.1,<3` in the surface, none in the core; one JSON envelope'
  - id: WP13-D3
    source: WP13's role-policy authority study (trade-studies/role-policy-authority.md), recommendation A
    disposition: settled
    pd: PD-7
    reason: the role check is thin core code; the verifier is the adopter's
  - id: authority_state
    source: 'boundaries.md section 6: `authority_state`'
    disposition: settled
    pd: PD-7
    reason: owned by PD-7 alone (ruling R-B); a stand-in file for tests and local use
  - id: identify.credential
    source: 'boundaries.md section 6: identify''s credential port'
    disposition: settled
    pd: PD-7
    reason: the credential reaches identify and is never kept (K-3)
  - id: identify.actor
    source: 'boundaries.md section 6: identify''s actor port'
    disposition: settled
    pd: PD-7
    reason: '`Who.subject` is `<iss>#<sub>`'
  - id: identify.verdict
    source: 'boundaries.md section 6: identify''s verdict port'
    disposition: settled
    pd: PD-7
    reason: the one output leading to decide
  - id: logical.md section 5.1
    source: 'architecture/logical.md section 5.1: core runtime dependencies'
    disposition: settled
    pd: PD-8
    reason: rdflib and pyshacl move to the extra `byoo[rdf]`
  - id: MISSION-2.md R-12
    source: 'MISSION-2.md R-12: the dependency and line limits'
    disposition: settled
    pd: PD-8
    reason: no core runtime dependency after the split; the line count is shown under both readings
  - id: WP15 scope
    source: 'WP15 scope, ''Agent''s defaults'': rdflib and pySHACL'
    disposition: settled
    pd: PD-8
    reason: as above
  - id: mcp-image.md P1
    source: 'trade-studies/mcp-image.md P1: the image''s base'
    disposition: settled
    pd: PD-9
    reason: distroless Python on the locked venv, uid 65532
  - id: RS5 "Options for D-2 and D-4"
    source: RS5, 'Options for D-2 and D-4'
    disposition: settled
    pd: PD-9
    reason: the image options RS5 lists are scored in S9
  - id: WP15 scope D-4
    source: 'WP15 scope D-4: the image'
    disposition: settled
    pd: PD-9
    reason: the image definition is the surface's
  - id: the image's base
    source: 'WP15 scope, ''Agent''s defaults'': the image''s base'
    disposition: settled
    pd: PD-9
    reason: as above
  - id: gap-1
    source: 'deployment.md gap 1: package name `byoo-surface` against ''No `byoo-surface`'''
    disposition: proposed-revision
    d8: d8-surface-package-name
    reason: MISSION-2.md and PD-1/PD-9 disagree; amending either is outside this package
  - id: gap-2
    source: 'deployment.md gap 2: MCP line against the workspace lock'
    disposition: carried
    to: phase-4
    reason: the lock resolution is a build step; PD-1 states the move and PD-9 the packages
  - id: gap-3
    source: 'deployment.md gap 3: the command line against the single writer'
    disposition: carried
    to: WP17
    reason: PD-4 and PD-5 allow one owning process per root; which process the CLI is needs a design call
  - id: gap-4
    source: 'deployment.md gap 4: ports and environment names'
    disposition: carried
    to: phase-4
    reason: the surface build fixes them; no choice is open in the architecture
  - id: gap-5
    source: 'deployment.md gap 5: the existing Containerfile against PD-9'
    disposition: carried
    to: phase-4
    reason: PD-9 routes the replacement to its phase-4 unit
  - id: gap-6
    source: 'deployment.md gap 6: Python 3.13 in the image, 3.12 in CI'
    disposition: carried
    to: phase-4
    reason: PD-9 flags it; CI and image move together at build
  - id: gap-7
    source: 'deployment.md gap 7: `/healthz` and authentication'
    disposition: carried
    to: phase-4
    reason: the route belongs to the surface's Starlette app built there
  - id: gap-8
    source: 'deployment.md gap 8: the step lock''s owner'
    disposition: carried
    to: WP17
    reason: PD-1 and PD-5 each name the other; a design call between them
  - id: gap-9
    source: 'deployment.md gap 9: where the stand-in file sits'
    disposition: carried
    to: WP17
    reason: PD-7 owns it, PD-9's two volumes do not hold it; a layout call
  - id: gap-10
    source: 'deployment.md gap 10: reconciliation of a divergence'
    disposition: carried
    to: WP17
    reason: PD-5 requires the custodian to reconcile and no record gives the procedure
  - id: gap-11
    source: 'deployment.md gap 11: command''s read path and the log volume''s mount'
    disposition: carried
    to: WP17
    reason: as flag-5
  - id: gap-12
    source: 'deployment.md gap 12: no PD realises K-5 or the clock''s physical source'
    disposition: carried
    to: WP17
    reason: K-5 as its own row; the clock source is flag-7, carried to phase 4
  - id: gap-13
    source: 'deployment.md gap 13: mounts for the RDF temp file and a SQLite world file'
    disposition: carried
    to: phase-4
    reason: the image's phase-4 unit fixes the mounts, with PD-9's volumes
  - id: gap-14
    source: 'deployment.md gap 14: secret delivery for world systems and the stdio credential'
    disposition: carried
    to: WP17
    reason: no record decides it
  - id: gap-15
    source: 'deployment.md gap 15: the `rdf` extra pulls pyshacl for an adapter that does not need it'
    disposition: carried
    to: phase-4
    reason: PD-8 accepts the cost; the split's build measures it
  d8_proposals:
  - id: d8-permit-clock-data
    origin:
    - PD-10
    what: the permit gains its clock-reading guards' names and the values they read; the permit's hash and log entry change with it
  - id: d8-staleness-propositions
    origin:
    - PD-10
    what: spec 4.9 DEP-11 and Propositions 3 and 7a revised for the re-check at landing and the inform-only estimate outside the stale test; placement.md section 4 and P-1, P-2 struck
  - id: d8-issuer-in-who
    origin:
    - PD-7
    - PD-3
    what: the issuer becomes a first-class field of `Who`; today it rides in `Who.subject` as `<iss>#<sub>`
  - id: d8-missing-token-in-trail
    origin:
    - PD-1
    - PD-7
    what: an absent token over HTTP is a bare 401 outside the trail, a gap against C-B5.2 and C-P4.1
  - id: d8-count-script-exclusion
    origin:
    - PD-6
    - PD-7
    - PD-8
    what: '`scripts/count_core.py` excludes the modules of an extra from the R-12 count (the chief engineer''s call)'
  - id: d8-listing-mode-flag
    origin:
    - PD-6
    what: an explicit listing-mode flag through `listing._reading`, `binding.observe` and the flight filling, the alternative to the `apart` copy
  - id: d8-clock-volatile
    origin:
    - PD-6
    what: '`ClockSensor` gains a `volatile` attribute'
  - id: d8-k2-startup-guard-reading
    origin:
    - PD-5
    what: 'K-2 is read as: no check reads a store; the startup guard comparing the log''s `last_n()` with the held `n` is not a check'
  - id: d8-jobs-release-hook
    origin:
    - PD-5
    what: a `release(handle)` hook on `Jobs`, called for each expired job
  - id: d8-surface-package-name
    origin:
    - PD-1
    what: settle `byoo-surface` against the mission's 'No byoo-surface' (an amendment to MISSION-2.md or to PD-1 and PD-9)
  physical:
  - id: PD-1
    traces:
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
  - id: PD-2
    traces:
    - 7.3-row-9
    - 7.3-row-5
    - 7.3-row-8
    - LR-2
    - LR-25
  - id: PD-3
    traces:
    - 7.3-row-5
  - id: PD-4
    traces:
    - verbose_store
    - logging_stores
    - K-2
    - 7.3-row-4
    - 7.3-row-7
    - 7.3-row-6
    - log-partition
  - id: PD-5
    traces:
    - held_state
    - processor_jobs
    - LR-13
    - K-4
    - P-4
    - 7.3-row-6
  - id: PD-6
    traces:
    - P-3
    - 7.3-row-10
    - 7.3-row-11
    - WP13-D4
  - id: PD-7
    traces:
    - LR-9
    - LR-10
    - LR-16
    - K-3
    - C-B4.6
    - WP13-D3
    - authority_state
    - identify.credential
    - identify.actor
    - identify.verdict
  - id: PD-8
    traces:
    - LB12
    - LB3
    - CN-34
    - logical.md section 5.1
    - MISSION-2.md R-12
    - WP15 scope
  - id: PD-9
    traces:
    - OB5
    - mcp-image.md P1
    - RS5 "Options for D-2 and D-4"
    - WP15 scope D-4
    - the image's base
  - id: PD-10
    traces:
    - LR-42
    - LR-43
    - P-1
    - P-2
  - id: deployment:instance_process
    traces:
    - PD-1
    - PD-7
    - PD-9
  - id: deployment:cli_adapter
    traces:
    - PD-1
  - id: deployment:image_build
    traces:
    - PD-9
```
