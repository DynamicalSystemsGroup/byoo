# Test design: the cases by level, and the example cases as a coverage matrix

| | |
|---|---|
| **Status** | WP15, deliverable D-5 (`work-packages/WP15-scope-of-work.md`). Accepted by the chief engineer through A-14 on 27 Dec 2026 at 16:27, with the review's gaps noted (`work-packages/WP15-decisions.md`) |
| **What it is** | The test cases of the physical level, by level (unit, contract, scenario), and the example cases as a matrix of small cases against the parts, the couplings, the three kinds, the binding and time. The cases for PD-1 to PD-10 are among them |
| **What it is not** | No test is written here. D-6 builds the cases marked `executable`, in `tests/physical/`, against `spec/logical/`; the rest are `planned` for phase 4 and 5, when the code they test exists |
| **Machine-checkable** | The two yaml blocks at the end: `matrix:` and `cases:` (section 8) |

## 1. Method

**Three levels.**

- **Unit.** One function or small component, in isolation, with a stdlib fixture (a temporary directory, a byte string). Unit cases hold the decisions that are about bytes: the codec (PD-2), the hash (PD-3), the log files (PD-4), the held-state and job tables (PD-5), the role lookup (PD-7), the envelope (PD-1), the image definition (PD-9).
- **Contract.** One suite per boundary of `notes/mission-2/logical/boundaries.md` (players, world, command, custodian) and one per adapter of PD-6 (rdf, sqlite, sysml, mongo), plus a base suite every adapter also passes. A contract case states a "never crosses" item or a basic affordance of the boundary, or a clause of PD-6's contract for a read that starts nothing (boundaries.md P-3), as something a caller can observe. It is written against a small kit (`tests/physical/phys_kit.py`, not a test file) that gives the case a game, a binding and a run; D-6 binds the kit to `spec/logical/`, and phase 4 binds it to `src/byoo`, so the same case checks both. Structural never-cross items (a wire that does not exist) are already read from the resolution by `tests/logical/test_logical_core.py`; the contract suites take only the observable ones, so nothing is copied.
- **Scenario.** A run of a game over several resolutions, bound over an emulated world. The example cases (section 5) are the scenarios of the matrix; section 4 adds the runs that need real stores or the MCP adapter and so are planned.

**Case ids and files.** `UT-n` unit, `CT-<suite>-n` contract, `SC-n` scenario that is not an example case, `EX-n` example case. Every test file is under `tests/physical/`, is named `test_phys_<level>_<topic>.py`, and has a basename found nowhere else in `tests/` (the `test_example_*` names are taken by the logical battery, hence the `phys` prefix). A case that cites a decision cites its id (PD-n) and the stable fact, never a line.

**Status.** `executable`: D-6 builds it, and it passes on `spec/logical/` today. `planned`: it needs code or a service that phase 4 or 5 builds (the stdlib codec, the JSON Lines store, the SQLite store, the MCP adapter, a world adapter), or a backend (`mongod`, a SysML stub server). A planned case's file is named now so that the plan is checkable and the basenames are reserved.

**What a case must earn.** Each case checks one thing that a defect would break and no other case would catch. Where `tests/logical/` or `tests/functional/` already holds the check, the case is not repeated; the table says what is new (a different level, a different implementation, or a decision's own fact).

## 2. Unit cases

| Id | Decision, fact | What it checks | File (under `tests/physical/`) | Status |
|---|---|---|---|---|
| UT-1 | PD-2: the codec's round trip | `from_wire(to_wire(v)) == v` for each of the dozen crossing types (`Row`, `Rows`, `Answer`, `ProcessedResult`, `Replied`, `Act`, `Ruling`, `Who`, `Permissible`, `Refusal`, `Estimated`, `Envelope`/`Entry`), built from `spec/logical/` values; and, for an entry, entry to stored line to entry is the identity, the line being PD-4's CloudEvents-shaped line (R-H: the codec writes and reads that line and no `{env, payload}` shape) | `test_phys_unit_codec.py` | planned |
| UT-2 | PD-2: the wire rules | Fields in the code's order; a `type` tag on each union; a non-string map key as a `[key, value]` pair; a frozenset as a sorted list; the `byooschema` string on an entry's line; one value per message; a `None` field omitted from the line and read back as `None` | `test_phys_unit_codec.py` | planned |
| UT-3 | PD-2: schema agrees | The codec's output for each type validates against the schema the MCP adapter derives with `pydantic.TypeAdapter` from the same dataclass (runs in the MCP adapter's test group) | `test_phys_unit_codec_schema.py` | planned |
| UT-4 | PD-3: hash vectors | The serialiser's number and string text equals RFC 8785's vectors (`1e21` as `1e+21`, `1e-7`, `5e-324`, `1.0` as `1`, `é` raw, `\u0001` and `"` escaped), and agrees with the `rfc8785` oracle of the test group; floats carry `["float", x]` and an int beyond 2^53-1 `["int", "<decimal>"]`; and PD-3's published field-to-tag table holds for the line-to-tree rule: `roles` to a set, `versions` to a map, `actor` to a `dc Who` with `claims` a seq, `None` omitted, a large int tagged (R-H) | `test_phys_unit_hash_vectors.py` | planned |
| UT-5 | PD-3: the worked example | The entry of the PD-3 record (case `c1`, actor `ann`, two roles, two versions, a payload with non-ASCII text, a float, a large int, a float of 1e16) hashes to the digest the record gives, computed from the stored line by the table alone (line to tree to hash, with RFC 8785 and no byoo code, as an outside verifier would); the same bytes under `byoo.decls/1` give another digest (the domain tag) | `test_phys_unit_hash_vectors.py` | planned |
| UT-6 | R-9 on today's form | On the spec's own hash, an entry is `intact`; changing one payload value, the actor or one version breaks `intact`; the same entry rebuilt gives the same id and hash. The case stays when UT-4 lands, as the check of the form the spec holds | `test_phys_unit_entry_intact.py` | executable |
| UT-7 | PD-7: the role lookup | `role_assignment` is the union of the declared claim-to-role map over the actor's claims; a claim that maps to nothing gives no role, and the role check then refuses "not permissible to the role" (and under the null roles slot still gives the one role none); a grant at stage `s` allows at `s` only, and a grant at `*` at every stage | `test_phys_unit_roles_slot.py` | executable |
| UT-8 | PD-4: paths and keys | `<root>/<store>/date=<UTC date>/case=<slug>~<16 hex hash>/entries.jsonl`, with `retention.jsonl` at the store's root; the slug is lowercase and at most 40 characters, the hash is SHA-256 of the case; a case id with `/`, `%` and non-ASCII gives a safe name; two case ids differing only in letter case give two directories (a case-insensitive volume cannot merge them); a collision is refused when the first line's `subject` is checked on open; an entry with no case goes under `no-case/`; the date is the envelope's time in UTC | `test_phys_unit_jsonl_store.py` | planned |
| UT-9 | PD-4: append and refusals | One `O_APPEND` write per line; an entry with no time is refused; the append outcome names the store; no function rewrites or deletes a line | `test_phys_unit_jsonl_store.py` | planned |
| UT-10 | PD-4: crash safety | A file whose last line is cut short (written by a killed writer) is cut back to the last whole line on open and the next append lands whole; four writers appending 2,000 lines each leave 8,000 whole lines | `test_phys_unit_jsonl_crash.py` | planned |
| UT-11 | PD-4: retention | Retention drops a whole `date=` directory and nothing smaller, and logs that it did; a read by case and time range lists only the directories in range | `test_phys_unit_jsonl_store.py` | planned |
| UT-12 | PD-4: envelope | The CloudEvents-shaped projection carries `specversion` `1.0`, `id`, `source`, `type`, `time`, `subject`, `datacontenttype`, `data` and the extensions `byooschema`, `n`, `actor`, `roles`, `versions`, `hash`, `provenance`, and no predecessor link; `None` fields omitted; the inverse projection (line to `Entry`) returns the entry whose hash the line carries (R-H) | `test_phys_unit_jsonl_store.py` | planned |
| UT-13 | PD-5: conditional write | `held(key, value, ver)` with a stale `ver` writes nothing and answers stale; a fresh `ver` writes and bumps it; a transaction killed midway leaves the committed value; the file is owner-only; `user_version` is the schema version | `test_phys_unit_sqlite_held.py` | planned |
| UT-14 | PD-5, P-4: job tickets | A ticket is unguessable (not a counter), bound to its case and, where jobs are private, to its actor; an unknown ticket, another case's ticket, another actor's ticket and a malformed ticket all answer "unknown job" alike; byoo's held state and the world hold no job and no result (the processed result may ride on the resolution's events and entries, W-55, so the claim is about held state, not every store) | `test_phys_unit_job_tickets.py` | planned |
| UT-15 | PD-7: the authority's contract | The file stand-in maps a credential digest to a verified claim set (issuer, subject, claims); an unknown credential gives "credential not verified"; an unreadable file gives "authority unreachable"; no credential is kept in the stand-in's state or in any value it returns (K-3). The verified `Who.subject` is the composite `<iss>#<sub>` split at the first `#`, `Who.claims` stays the tuple of group strings, and no `claims["iss"]` exists (R-I) | `test_phys_unit_authority.py` | planned |
| UT-16 | PD-1: the envelope | A result is one JSON object with `outcome` in {`allowed`, `refused`, `cannot_be_determined`}; `isError` is true exactly for the last two; `listing`, `processed` and `ticket` appear only on an allowed result and are absent (not `none`) on a refusal; no field holds the credential; the catalogue is sorted by name, filtered by the actor's roles, and the same for every connection | `test_phys_unit_envelope.py` | planned |
| UT-17 | PD-1, PD-8, R-2: the import graph | No module of `spec/logical/` or `spec/functional/` imports `mcp`, `rdflib` or `pyshacl`. The `src/byoo` half is planned for phase 4: only one seam file of the MCP adapter imports `mcp`, and the core imports none of the three (`import byoo` loads neither representation library); the shared SQLite helper (`byoo/stores/_sqlite.py`, R-K) is defined once and imported by both the held-state store and the SQLite adapter | `test_phys_unit_import_graph.py` | executable |
| UT-18 | PD-9: the image definition | The definition under `deploy/` has two stages, no `git` and no `uv` in the final stage, the distroless nonroot final stage (uid 65532, no shell), an exec-form entrypoint and a health check; base images are pinned by digest when built | `test_phys_unit_image_definition.py` | planned |
| UT-21 | PD-2 owns the `unevaluated` wire field (PD-6 disposition: carried) | `Row.unevaluated` (a tuple of check names, empty by default) round-trips through the codec; a write whose values come from parameters and declares a rule carries `("rule check",)`; the parameterised listing form changes no adapter clause | `test_phys_unit_codec.py` | planned |
| UT-19 | R-I: two issuers | Two verified credentials with one `sub` and two issuers give two distinct `Who` (subjects `iss1#sub` and `iss2#sub`) and two distinct entry hashes; a subject is split at the first `#` only | `test_phys_unit_authority.py` | planned |
| UT-20 | R-L: the permissible decision's clock data | A permissible decision carries the names of its clock-reading guards and the observed values they read (a proposed logical addition for D-8); an inform-only estimate's reads stay in the permissible decision and leave the stale test; the permissible decision's hash and log entry change with the added data and verify under the table | `test_phys_unit_permissible_data.py` | planned |

## 3. Contract cases

A suite carries the cases of one boundary or adapter. Each runs against the kit, so a second implementation passes the same file.

### 3.1 The four boundaries

| Id | Suite, item | What it checks | File | Status |
|---|---|---|---|---|
| CT-OP-1 | players; O-1, K-3 | After a resolution on a credential `t`, the string `t` occurs in no Result, no Entry, no refusal and no warning, for a permissible decision, a refusal and an unverified credential alike | `test_phys_contract_players.py` | executable |
| CT-OP-2 | players; O-2 | Two actors holding the same roles get the same verdict on the same draft; two actors holding different roles, one granted and one not, get different verdicts: permission reads roles and stage, never the actor | `test_phys_contract_players.py` | executable |
| CT-OP-3 | players; O-4, O-5 | An actor's listing holds only the rows of that actor's roles; a processed result is on the reply only on a permissible decision and holds only the move's answers | `test_phys_contract_players.py` | planned |
| CT-OP-4 | players; R-5, PD-1 | Each typed refusal (not permissible, not afforded, stale, rule broken, malformed, cannot be determined) maps to one distinct typed reason under `refused` or `cannot_be_determined` (three outcomes in all; stale is `refused`), and a SHOULD departure that actuates carries its warning without blocking | `test_phys_contract_adapter_mcp.py` | planned |
| CT-OP-5 | players; R-J, PD-1, PD-7 | Through the MCP adapter's HTTP path, no token, an invalid token, a wrong-audience token and an unreachable authority answer 401, 401, 401 and 503, with the typed outcome in the body and in the diagnostic log and not in the trail (the trail records resolutions); the verifier populates `AccessToken.resource`. Absence of a token is a bare 401 outside the trail, a gap against C-B5.2 and C-P4.1 carried to D-8. On stdio and the command line identify runs in the core and the envelope carries the typed outcome | `test_phys_contract_adapter_http.py` | planned |
| CT-WO-1 | world; WB-3, affordance 2 | A write that is permissible on a record whose token an outside change has since moved gives the move result `stale`, nothing is written, and the outside change stands (an outside change is never overwritten) | `test_phys_contract_world.py` | executable |
| CT-WO-2 | world; P-3 (PD-6) | A listing evaluation, repeated, returns the same rows, values and tokens, and leaves every sensor's report memory (`seen`) and a clock sensor's token where they were; `news` is the resolution's alone | `test_phys_contract_world.py` | executable |
| CT-WO-3 | world; P-1 (boundaries.md) | A permissible decision whose guard reads a clock is re-checked at actuation (PD-10): the tank's `open_valve` permissible decision formed at 119 s gives what the serial check at 129 s gives (refusal), not `no write`. Built: the `test_current_*` tests pass on `spec/logical`, the guards hold, and the `test_remedy_*` test is `xfail(strict=True)` until phase 4 builds the remedy | `test_physical_staleness_limits.py` | executable |
| CT-WO-4 | world; P-2 (boundaries.md) | Under drift at every resolution an inform-only write that reads a drifting record actuates: the estimate's reads stay in the permissible decision, so the log can name them, but leave the stale test (PD-10, R-L); a record a guard read still stales the permissible decision. Built as above | `test_physical_staleness_limits.py` | executable |
| CT-CM-1 | command; C-3, C-6, K-5 | An entry made under versions `{game: 1}` keeps them and stays `intact` after a later entry is made under `{game: 2}`; no declaration applied between them edits the earlier entry | `test_phys_contract_command.py` | executable |
| CT-CM-2 | command; C-2, C-4 | A reader of the log and of the positions is read-only: a write through it is refused, and what it returns holds no credential and nothing beyond the log's own entries | `test_phys_contract_command.py` | planned |
| CT-CM-3 | command; K-5 | A deployment given an undeclared rules version refuses to run (custodian-owned, physical) | `test_phys_contract_command.py` | planned |
| CT-CU-1 | custodian; 7.3 row 6, K-1 | The executable half: `Entries` is a tuple of `Entry` (`functional.base.CONFORMS`); a store that accepts an append returns the stamped, intact entries beside a result that says the write actuated | `test_phys_contract_custodian.py` | executable |
| CT-CU-7 | custodian; 7.3 row 6, K-1 | The decline half: a store that declines an append gives `cannot be determined` on the entries, naming the store, beside a result that says the write actuated; the decline changes no decision. Planned for phase 4 / D-8: `Entries` must carry the append outcome | `test_phys_contract_custodian.py` | planned |
| CT-CU-2 | custodian; identify | An unverified credential gives the refusal "credential not verified"; observation reads nothing and actuate writes nothing for it (the verdict alone reaches observation, LR-10) | `test_phys_contract_custodian.py` | executable |
| CT-CU-3 | custodian; PD-7 | An unreachable authority reads as cannot be determined, never as a permissible decision or as an unverified credential | `test_phys_contract_custodian.py` | planned |
| CT-CU-4 | custodian; PD-4 | The JSON Lines store passes the store interface's suite: an append gives its outcome, a read by case and range returns the entries in order, a read of one case never scans another's directory, the in-memory double passes the same file | `test_phys_contract_log_store.py` | planned |
| CT-CU-5 | custodian; PD-5 | The SQLite held state and its in-memory double pass one suite: conditional write, stale refusal, the change signal (`data_version`) moves on an outside write, state survives a reopen | `test_phys_contract_held_state.py` | planned |
| CT-CU-6 | custodian; 7.3 row 8 | The declarations a fill reads are a frozen, versioned, read-only view; the JSON form of the view equals the in-process one | `test_phys_contract_custodian.py` | planned |

### 3.2 The adapters

The base suite is PD-6's "contract and shared helpers" (about 80 lines): written once, run on the emulated world (`support.world.EmulatedWorld`, `tests/support/world.py`) now, and by each adapter later. Each adapter file imports the base cases and adds its own.

| Id | Suite | What it checks | File | Status |
|---|---|---|---|---|
| CT-AD-1 | base; P-3 | A sensor's `read`, repeated with no outside change, returns the same value and the same token; it starts no job, writes nothing, and its token is derived from the store and never from a count of reads. This holds for record sensors; a `ClockSensor`'s token counts reads and is covered by CT-WO-2. The built suite is the `AdapterContract` base class of `test_phys_contract_adapter_base.py`, not collected itself; each adapter file subclasses it | `test_phys_contract_adapter_base.py` | executable |
| CT-AD-2 | base; outside change, clauses 8 and 9 | An outside change moves the record's token (a rewrite of the same value included, as the emulated world does); a write through a stale token is refused and leaves the record; "cannot say, re-read" is an accepted answer where a store gives no signal | `test_phys_contract_adapter_base.py` | executable |
| CT-AD-3 | rdf | The token is the SHA-256 of the subject's canonical concise bounded description (isomorphic graphs with different blank-node labels give one token); the precheck is the file digest; a write replaces the whole file (temp plus `os.replace`) or sends a SPARQL update, and a changed digest refuses it. Installs the extra `rdf` | `test_phys_contract_adapter_rdf.py` | planned |
| CT-AD-4 | sqlite | The sensor's connection is `mode=ro`; the precheck is `PRAGMA data_version`; the token is the declared version column, else a row digest; a write is `UPDATE ... WHERE key=? AND ver=?` and `rowcount 0` is the stale refusal; byoo adds no trigger to a system of record it does not own | `test_phys_contract_adapter_sqlite.py` | planned |
| CT-AD-5 | sysml | Against a local stdlib stub of the OMG Systems Modeling API: the signal is the branch's `head`; a read is pinned to one commit and is immutable; an element's token is the digest of its canonical JSON; a write is a client head check followed by one `POST .../commits`, and a 409 or 412 answer is `Refused`; `If-Match` is used only where Flexo is the store, which takes no `previousCommit`; no credential is stored | `test_phys_contract_adapter_sysml.py` | planned |
| CT-AD-6 | mongo | Gated on `BYOO_MONGO_URI` (a real local `mongod`, not a mock; skipped, with the reason, without it): the token is the declared `version` field, else a digest of the canonical document; a write is `update_one` with the version filter and `matched_count 0` is the refusal; a change stream is the precheck only on a replica set | `test_phys_contract_adapter_mongo.py` | planned |
| CT-AD-7 | base; PD-6 clause 1 | A read issues only reads: SQLite opens `mode=ro` under an authorizer denying all but SELECT, READ, FUNCTION and the `data_version` pragma; HTTP requests of a read are all GET (stub records methods); MongoDB's command listener sees only `find` and `getMore`; RDF file mtime and digest unchanged | `test_phys_contract_adapter_reads.py` | planned (byoo.adapters) |
| CT-AD-8 | base; clause 3 | A read moves no change signal: SQLite `data_version`, SysML head and etag, MongoDB documents, RDF digest equal before and after | `test_phys_contract_adapter_reads.py` | planned (byoo.adapters) |
| CT-AD-9 | base; clause 5 | A read leaves the adapter's own memory (cursor, report memory) unchanged; `changed` alone advances it, once per resolution | `test_phys_contract_adapter_reads.py` | planned (byoo.adapters) |
| CT-AD-10 | base; clause 6 | A listing over an adapter's sensor consumes nothing: its `apart` copy has its own cursor and report memory, so a listing then a resolution equals the resolution alone, reports included. The kit sensors' `apart` today is CT-WO-2 | `test_phys_contract_adapter_reads.py` | planned (byoo.adapters) |
| CT-AD-11 | base; clause 7 | `volatile` exempts a sensor from clauses 2 and 4 only; a non-volatile sensor whose repeated read differs or whose token counts reads fails | `test_phys_contract_adapter_reads.py` | planned (byoo.adapters) |
| CT-AD-12 | base; clause 10 | An adapter's `actuate` returns the same move results as the kit's `Actuator.actuate` for the same permissible decisions (actuated, no write, stale, cannot_be_determined) | `test_phys_contract_adapter_actuate.py` | planned (byoo.adapters) |

## 4. Scenario cases beyond the examples

These need a real store, a real adapter or the MCP adapter, so they are planned. The example cases (section 5) are the scenarios that run on `spec/logical/` now.

| Id | What it runs | What it checks | File | Status |
|---|---|---|---|---|
| SC-1 | EX-1 rebound from the emulated world's `support.world.EmulatedWorld` to the SQLite adapter | The game unchanged; the same drafts give the same verdicts and move results on both (R-10) | `test_phys_scenario_rebind_sqlite.py` | planned |
| SC-2 | `letters` (7 actions, over the example-case bound, so a scenario only) to the JSON Lines store | The three log rules write entries to their stores; each entry's hash verifies from its line; a torn line is repaired on reopen | `test_phys_scenario_letters_log.py` | planned |
| SC-3 | Two deployments of one game, each with its own held state and log store | A resolution on one changes nothing the other holds; the two logs partition apart (mission R-14: two deployments side by side) | `test_phys_scenario_two_deployments.py` | planned |
| SC-4 | The tuning crew loop of `tests/logical/test_logical_fa1_crew_loop.py` on the SQLite held state | The measured potential does not rise for the strategy that follows the considering result; the held state survives a restart between rounds | `test_phys_scenario_crew_sqlite.py` | planned |
| SC-5 | EX-7 over stdio MCP | `tools/list` is role-filtered and sorted; a ticket from one execute is passed to a later one as an ordinary argument and collected; byoo's held state holds no job and no result between the calls; a refused collect's reply has no `processed` attribute (absent, not none) | `test_phys_scenario_mcp_stdio.py` | planned |
| SC-6 | EX-1's image, built locally | The image builds from the definition, runs read-only as the nonroot uid 65532, serves a listing, and holds code only (state is on a volume) (PD-9, mission R-2) | `test_phys_scenario_image.py` | planned |

## 5. The example cases

### 5.1 The bound and the principle

Examples are expressive as a set and simple each (the chief engineer, 23:28 in `work-packages/MISSION-2-decisions.md`). The size bound of each example case *(default)*: at most four stages, six actions, three roles, and about 100 lines of declarations (the lines of the game function and its conditions and maps, not the docstring or the declaration's slots). A case checks the one or two things that make it distinct (three at most) and never the whole game.

The seven example cases are built (D-6): `tests/physical/test_phys_example_{minimal,eligibility,game,sensing,tuning,tank,jobdesk}.py`, the helper `tests/physical/phys_kit.py`, and the matrix check `tests/physical/test_phys_example_matrix.py`, which parses the two yaml blocks below and checks the size bound by script. The staleness cases are built in `tests/physical/test_physical_staleness_limits.py`.

### 5.2 Reuse of `spec/logical/examples/`

The nine modules are `eligibility`, `game`, `letters`, `minimal`, `placement`, `sensing`, `tank`, `traceability` and `tuning`. Introspected from their declarations (stages are those the actions are afforded at, `None` excluded):

| Module | Stages | Actions (kinds) | Roles | Metric, ledger | Use here |
|---|---|---|---|---|---|
| `minimal` | 2 | 2 (write) | none | neither | EX-1 |
| `eligibility` | 2 | 4 (write; `amend` has a rule) | none | one metric, no ledger | EX-2 |
| `game` | 3 | 4 (write; rules on all) | 2 | three metrics, no ledger | EX-3 |
| `sensing` | 2 | 4 (write) | 1 | none, three log rules | EX-4 |
| `tuning` | 2 | 4 (write, write, read, execute) | 1 | two metrics, no ledger | EX-5 |
| `tank` | 2 | 3 (write) | 1 | one metric, two log rules, a clock | EX-6 |
| `letters` | 3 | 7 (write) | 3 | two metrics, three log rules | scenario only (SC-2): seven actions pass the bound |
| `traceability` | 4 | 7 (write) | 3 | two metrics, three log rules | scenario only: seven actions pass the bound |
| `placement` | per common rule | per common rule | per common rule | per common rule | not used: it holds eight single-rule games for the placement guide, each already run by `tests/logical/test_logical_placement.py` |

Seven example cases result, six reused and one new. The new one is proposed because one column, a long-running job, is covered by no module: the logical battery checks `Jobs` only on a game built inside the test file.

| Id | Case | Source | What it checks (the distinct things) | Status |
|---|---|---|---|---|
| EX-1 | The smallest game: a draft is written, then decided | `minimal`, rebound | Only the domain and process parts are declared and every other part is null, yet the game runs (R-1); the same drafts give the same verdicts and move results on a second source, a test-local subclass of `support.world.EmulatedWorld` that stores records as an append-only ledger, game unchanged (R-10) | executable |
| EX-2 | Eligibility: an amendment that must change something | `eligibility` | The rule on `amend` and the guard `within_acceptable_range`, which reads `y`, so its permissible decision reads the measurement index (C-K4's condition read); a stale measurement index refuses the actuation | executable |
| EX-3 | The work queue: two roles, several cases at once | `game` | `worker` and `reviewer` each see only their granted actions (C-K1); three cases at different stages in one run (R-3); the directional rule with weights refuses a write that raises the weighted metric | executable |
| EX-4 | Two sensors and an anomaly | `sensing` | One sensor faulted alone (a stuck one, a biased one) changes which of `confirm` and `reject` the game affords; a change in the world is reported on the next resolution, and the process event `flagged` logs a payload of `{"from": the position left}` (C-K5, C-K6) | executable |
| EX-5 | The tuning rig: read, write, consider | `tuning` | `inspect` (read) writes nothing and moves no case; `consider` (execute) returns each candidate's expected-metric result and writes nothing to the domain; the inform-only rule refuses nothing on the forecast | executable |
| EX-6 | The tank: time is salient | `tank` | The clock is a sensor read through observation, ISO 8601; the deadline guard allows `open_valve` before the deadline and refuses it after; the time-to-threshold metric responds to the written `outflow`; the game declares no clock of its own | executable |
| EX-7 | The job desk: a long-running execute | new, built in the test file from `logical.oracles.execute` and `Jobs` | A `later` execute returns a ticket; a second execute collects the result; byoo's held state and the world hold no job and no result before or after (events and entries may carry the processed result, W-55); a ticket of another case, an unknown one and a malformed one answer "unknown job" or are refused, never crash; a refused collect's reply has no `processed` attribute | executable |

**EX-7's declarations** (the one new case, about 60 lines): one afforded stage, `queued` (`done` is reached by the position map alone; no action is afforded there); roles `requester` and `approver`; actions `open` (write, enters `queued`), `start_job` (execute, latency `later`, granted to `requester`), `collect` (execute, takes `job`, granted to `requester`), `accept` (write, `queued` to `done`, granted to `approver`). Four actions, one afforded stage, two roles. No metric, no ledger: the case is the kind and the ticket, nothing else.

**What stays out.** `letters` and `traceability` are not example cases because each passes the action bound; they are scenario fixtures, which the bound does not govern. A game that grows past the bound is split into two cases (the checks are what are asked of it, not its size).

### 5.3 The matrix

Columns, nineteen: the five parts (domain, process, metric vector, ledger slot, roles slot); the couplings C-K1 role-process, C-K2 domain-process, C-K3 domain-metric, C-K4 process-metric, C-K5 process-ledger, C-K6 domain-ledger; the kinds write, read, execute, considering and long-running job; a run bound over an emulated world (the column `emulated_bound`) and a rebinding; time salience. A cell is true where the case exercises the column, not where the game merely declares it (EX-6 declares no rule, so its C-K4 cell is false).

| Case | domain | process | metric | ledger | role | C-K1 | C-K2 | C-K3 | C-K4 | C-K5 | C-K6 | write | read | execute | consider | job | emulated | rebind | time |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| EX-1 | x | x | | | | | x | | | | | x | | | | | x | x | |
| EX-2 | x | x | x | | | | x | x | x | | | x | | | | | x | | |
| EX-3 | x | x | x | | x | x | x | x | x | | | x | | | | | x | | |
| EX-4 | x | x | | x | x | x | x | | | x | x | x | | | | | x | | |
| EX-5 | x | x | x | | x | x | x | x | x | | | x | x | x | x | | x | | |
| EX-6 | x | x | x | x | x | x | x | x | | x | | x | | | | | x | | x |
| EX-7 | x | x | | | x | x | x | | | | | x | | x | | x | x | | |

Every column has at least one case, and every case that makes a column true is executable, so D-6 touches all nineteen. Where a column has one case only (read, considering, job, time, rebind, C-K6), losing that case loses the column: this is deliberate (small cases, each earns its place) and the check in section 8 reports it.

## 6. The first executable set (D-6)

Twenty-one cases: the seven example cases and fourteen others (UT-6, UT-7, UT-17, CT-OP-1, CT-OP-2, CT-WO-1, CT-WO-2, CT-WO-3, CT-WO-4, CT-CM-1, CT-CU-1, CT-CU-2, CT-AD-1, CT-AD-2). The remedy tests of CT-WO-3 and CT-WO-4 are `xfail(strict=True)`; their limit and guard tests pass. All run on `spec/logical/` and `spec/functional/` with the standard library, `pytest` and `pyyaml`; none needs a service.

- They touch every matrix column (the seven examples alone do).
- They touch every boundary suite and the adapter base, so the kit and the suite layout are proved before the code exists.
- They hold the decisions that already have a fact to test on today's spec: the hash form's tamper test (PD-3's R-9 side), the role lookup (PD-7), the credential never kept (PD-7, K-3), the read that starts nothing (PD-6, P-3), stale refusal (PD-5's and PD-6's shared rule), versions kept (C-6), a store that declines (7.3 row 6), and the import graph (PD-1, PD-8).
- Every other case of PD-1 to PD-10 is planned, since each tests code phase 4 writes. Their files are named here so the phase has its checklist.

## 7. The decisions and their cases

| Decision | Cases | Of which executable |
|---|---|---|
| PD-1 MCP SDK and envelope | UT-16, UT-17, CT-OP-4, CT-OP-5, SC-5 | UT-17 (the spec side) |
| PD-2 data standard and codec | UT-1, UT-2, UT-3, UT-21 | none |
| PD-3 canonical encoding and hash | UT-4, UT-5, UT-6 | UT-6 |
| PD-4 log store | UT-8, UT-9, UT-10, UT-11, UT-12, CT-CU-4, SC-2 | none |
| PD-5 state and job stores | UT-13, UT-14, CT-CU-5, SC-4 | none |
| PD-6 adapters, P-3 | CT-AD-1 to CT-AD-12, CT-WO-2, SC-1 | CT-AD-1, CT-AD-2, CT-WO-2 |
| PD-7 roles slot and authority | UT-7, UT-15, UT-19, CT-CU-2, CT-CU-3, CT-OP-1, CT-OP-2, CT-OP-5 | UT-7, CT-CU-2, CT-OP-1, CT-OP-2 |
| PD-8 conformance engine | UT-17 | UT-17 |
| PD-10 staleness remedy | CT-WO-3, CT-WO-4, UT-20 | CT-WO-3, CT-WO-4 (limit and guard tests; remedy tests `xfail(strict=True)`) |
| PD-9 image | UT-18, SC-6 | none |

The held state's stale refusal (PD-5), the ticket binding (PD-5, P-4), the adapters' read purity (PD-6), the role check (PD-7) and the identify refusals (PD-7) each have a unit or contract case above. The identify case is split: "not verified" is executable on the spec, "unreachable" is planned because the spec has no unreachable authority.

## 8. Flags

1. **The kit.** `tests/physical/phys_kit.py` (a helper, not a test) is needed by the contract cases and EX cases: a game and binding builder over `spec/logical/` that takes the one binding helper of the tests, `emulated_bind` of `tests/support/harness.py` (a second copy is not wanted). D-6 writes it, small, and phase 4 adds the `src/byoo` binding.
2. **P-1 and P-2 are PD-10's.** The staleness limits are built and pass as built; the remedy tests are `xfail(strict=True)` until phase 4 builds PD-10's remedy (R-L), and the permissible decision's added clock data is UT-20, planned.
3. **Counter tickets in the spec.** `logical.oracles.Jobs` issues `job-0`, `job-1`: counters, against P-4 and PD-5. EX-7 checks the case binding only; UT-14 holds the unguessable ticket for the SQLite store. The spec is not changed here.
4. **CT-WO-2 over an adapter.** The case holds over the emulated world, where a listing reads through a fresh copy of each sensor (`apart`, which `bind`'s `observation` offers when every sensor offers one). An adapter's sensor offers its own `apart` (PD-6, clause 6): a copy with its own cursor and report memory, so a listing consumes nothing (`listing._reading` already reads through it); with none, `listing._reading` reads the filling as given and the listing advances that sensor's cursor, so the adapter fails CT-AD-10 unless its reads consume nothing. An explicit listing-mode flag is only the alternative PD-6 names. The suite's adapter half is planned with the adapters.
5. **EX-4's C-K6.** The `reading reported` kind and its logged tuple (`reads_logged`) are the domain–ledger coupling's case in the spec, flagged F-3 there; if the review reads that kind as a process event, C-K6 has no case in the set and a seventh example is owed (the traceability game's `changed outside` kind is the other case, over the bound).
6. **Declaration line counts.** The example modules run 104 to 172 lines in all, docstrings and slot content included; the declarations alone are within about 100 for each reused module, but D-6 should count them with a script before the bound is called met.
7. **Backends.** CT-AD-6 needs `mongod`; CT-AD-5 a stub server written in the standard library (about 60 lines of test code); both stay planned until phase 5.

## 9. The machine-readable blocks

The matrix: its columns, and each example case's cells. A script checks that every column has a true cell, that each case's file is under `tests/physical/` with a basename unique in `tests/`, and that matrix rows are `EX-` cases of the list below.

```yaml
matrix:
  columns: [part_domain, part_process, part_metric, part_ledger, part_role, c_k1, c_k2, c_k3, c_k4, c_k5, c_k6, kind_write, kind_read, kind_execute, kind_considering, kind_job, emulated_bound, rebound, time_salient]
  rows:
    EX-1: {part_domain: true, part_process: true, part_metric: false, part_ledger: false, part_role: false, c_k1: false, c_k2: true, c_k3: false, c_k4: false, c_k5: false, c_k6: false, kind_write: true, kind_read: false, kind_execute: false, kind_considering: false, kind_job: false, emulated_bound: true, rebound: true, time_salient: false}
    EX-2: {part_domain: true, part_process: true, part_metric: true, part_ledger: false, part_role: false, c_k1: false, c_k2: true, c_k3: true, c_k4: true, c_k5: false, c_k6: false, kind_write: true, kind_read: false, kind_execute: false, kind_considering: false, kind_job: false, emulated_bound: true, rebound: false, time_salient: false}
    EX-3: {part_domain: true, part_process: true, part_metric: true, part_ledger: false, part_role: true, c_k1: true, c_k2: true, c_k3: true, c_k4: true, c_k5: false, c_k6: false, kind_write: true, kind_read: false, kind_execute: false, kind_considering: false, kind_job: false, emulated_bound: true, rebound: false, time_salient: false}
    EX-4: {part_domain: true, part_process: true, part_metric: false, part_ledger: true, part_role: true, c_k1: true, c_k2: true, c_k3: false, c_k4: false, c_k5: true, c_k6: true, kind_write: true, kind_read: false, kind_execute: false, kind_considering: false, kind_job: false, emulated_bound: true, rebound: false, time_salient: false}
    EX-5: {part_domain: true, part_process: true, part_metric: true, part_ledger: false, part_role: true, c_k1: true, c_k2: true, c_k3: true, c_k4: true, c_k5: false, c_k6: false, kind_write: true, kind_read: true, kind_execute: true, kind_considering: true, kind_job: false, emulated_bound: true, rebound: false, time_salient: false}
    EX-6: {part_domain: true, part_process: true, part_metric: true, part_ledger: true, part_role: true, c_k1: true, c_k2: true, c_k3: true, c_k4: false, c_k5: true, c_k6: false, kind_write: true, kind_read: false, kind_execute: false, kind_considering: false, kind_job: false, emulated_bound: true, rebound: false, time_salient: true}
    EX-7: {part_domain: true, part_process: true, part_metric: false, part_ledger: false, part_role: true, c_k1: true, c_k2: true, c_k3: false, c_k4: false, c_k5: false, c_k6: false, kind_write: true, kind_read: false, kind_execute: true, kind_considering: false, kind_job: true, emulated_bound: true, rebound: false, time_salient: false}
```

The cases: every case of sections 2 to 5.

```yaml
cases:
  - {id: UT-1, level: unit, file: tests/physical/test_phys_unit_codec.py, checks: "PD-2 codec round trip over the crossing types", status: planned}
  - {id: UT-2, level: unit, file: tests/physical/test_phys_unit_codec.py, checks: "PD-2 wire rules and PD-4 line: field order, union tags, pair keys, sorted sets, byooschema, None omitted, entry-line-entry round trip", status: planned}
  - {id: UT-3, level: unit, file: tests/physical/test_phys_unit_codec_schema.py, checks: "PD-2 codec output validates against the pydantic-derived schema", status: planned}
  - {id: UT-4, level: unit, file: tests/physical/test_phys_unit_hash_vectors.py, checks: "PD-3 RFC 8785 vectors, rfc8785 oracle, line-to-tree table", status: planned}
  - {id: UT-5, level: unit, file: tests/physical/test_phys_unit_hash_vectors.py, checks: "PD-3 worked-example digest and the domain tag", status: planned}
  - {id: UT-6, level: unit, file: tests/physical/test_phys_unit_entry_intact.py, checks: "R-9 an entry is intact on the spec hash and tampering breaks it", status: executable}
  - {id: UT-7, level: unit, file: tests/physical/test_phys_unit_roles_slot.py, checks: "PD-7 claim union, unmapped claim, stage-named and star grants", status: executable}
  - {id: UT-8, level: unit, file: tests/physical/test_phys_unit_jsonl_store.py, checks: "PD-4 path layout case=slug~hash, retention.jsonl, case-insensitive collision, subject checked on open, no-case", status: planned}
  - {id: UT-9, level: unit, file: tests/physical/test_phys_unit_jsonl_store.py, checks: "PD-4 one append per line, no-time entry refused, no rewrite", status: planned}
  - {id: UT-10, level: unit, file: tests/physical/test_phys_unit_jsonl_crash.py, checks: "PD-4 torn tail cut back on open, four writers none torn", status: planned}
  - {id: UT-11, level: unit, file: tests/physical/test_phys_unit_jsonl_store.py, checks: "PD-4 retention by date directory, logged; read by case and range", status: planned}
  - {id: UT-12, level: unit, file: tests/physical/test_phys_unit_jsonl_store.py, checks: "PD-4 CloudEvents-shaped projection and extensions, no predecessor link", status: planned}
  - {id: UT-13, level: unit, file: tests/physical/test_phys_unit_sqlite_held.py, checks: "PD-5 conditional write, stale refusal, crash leaves committed, owner-only file", status: planned}
  - {id: UT-14, level: unit, file: tests/physical/test_phys_unit_job_tickets.py, checks: "PD-5 P-4 unguessable ticket bound to case and actor, every mismatch unknown job, held state holds no result", status: planned}
  - {id: UT-15, level: unit, file: tests/physical/test_phys_unit_authority.py, checks: "PD-7 stand-in outcomes verified, not verified, unreachable; credential never kept", status: planned}
  - {id: UT-19, level: unit, file: tests/physical/test_phys_unit_authority.py, checks: "R-I two issuers with one sub give distinct Who and distinct hashes", status: planned}
  - {id: UT-20, level: unit, file: tests/physical/test_phys_unit_permissible_data.py, checks: "R-L permissible decision carries clock-guard names and observed values; hash and log verify", status: planned}
  - {id: UT-21, level: unit, file: tests/physical/test_phys_unit_codec.py, checks: "PD-2 Row.unevaluated wire field round trip; parameterised listing changes no adapter clause", status: planned}
  - {id: UT-16, level: unit, file: tests/physical/test_phys_unit_envelope.py, checks: "PD-1 envelope outcomes allowed, refused, cannot_be_determined; isError, allowed-only fields, no credential, sorted role-filtered catalogue", status: planned}
  - {id: UT-17, level: unit, file: tests/physical/test_phys_unit_import_graph.py, checks: "PD-1 PD-8 R-2 spec imports no mcp, rdflib or pyshacl; later the core and the one seam", status: executable}
  - {id: UT-18, level: unit, file: tests/physical/test_phys_unit_image_definition.py, checks: "PD-9 two stages, distroless nonroot uid 65532, exec entrypoint, no git or uv in final", status: planned}
  - {id: CT-OP-1, level: contract, file: tests/physical/test_phys_contract_players.py, checks: "O-1 K-3 the credential occurs in no result, entry, refusal or warning", status: executable}
  - {id: CT-OP-2, level: contract, file: tests/physical/test_phys_contract_players.py, checks: "O-2 permission reads roles and stage, never the actor", status: executable}
  - {id: CT-OP-3, level: contract, file: tests/physical/test_phys_contract_players.py, checks: "O-4 O-5 own listing only; processed result only on a permissible decision and filtered", status: planned}
  - {id: CT-OP-4, level: contract, file: tests/physical/test_phys_contract_adapter_mcp.py, checks: "R-5 PD-1 each typed refusal is a distinct reason under refused or cannot_be_determined; SHOULD warns without blocking", status: planned}
  - {id: CT-OP-5, level: contract, file: tests/physical/test_phys_contract_adapter_http.py, checks: "R-J HTTP no token, invalid, wrong audience, unreachable give 401 401 401 503 with typed body outside the trail", status: planned}
  - {id: CT-WO-1, level: contract, file: tests/physical/test_phys_contract_world.py, checks: "WB-3 stale actuation refused, outside change not overwritten", status: executable}
  - {id: CT-WO-2, level: contract, file: tests/physical/test_phys_contract_world.py, checks: "P-3 listing evaluation leaves report memory and clock token unchanged", status: executable}
  - {id: CT-WO-3, level: contract, file: tests/physical/test_physical_staleness_limits.py, checks: "P-1 PD-10 clock-reading guard re-checked at actuation; limits pass, remedy xfail strict", status: executable}
  - {id: CT-WO-4, level: contract, file: tests/physical/test_physical_staleness_limits.py, checks: "P-2 PD-10 inform-only estimate reads leave the stale test; limits pass, remedy xfail strict", status: executable}
  - {id: CT-CM-1, level: contract, file: tests/physical/test_phys_contract_command.py, checks: "C-3 C-6 an entry keeps its versions after a redeclaration and stays intact", status: executable}
  - {id: CT-CM-2, level: contract, file: tests/physical/test_phys_contract_command.py, checks: "C-2 C-4 a log reader is read-only and returns no credential", status: planned}
  - {id: CT-CM-3, level: contract, file: tests/physical/test_phys_contract_command.py, checks: "K-5 an undeclared rules version is refused", status: planned}
  - {id: CT-CU-1, level: contract, file: tests/physical/test_phys_contract_custodian.py, checks: "7.3 row 6 K-1 Entries is a tuple of Entry; an accepting store returns intact stamped entries beside an actuated result", status: executable}
  - {id: CT-CU-7, level: contract, file: tests/physical/test_phys_contract_custodian.py, checks: "7.3 row 6 K-1 a declining store gives cannot be determined naming it; phase 4 / D-8: Entries must carry the append outcome", status: planned}
  - {id: CT-CU-2, level: contract, file: tests/physical/test_phys_contract_custodian.py, checks: "identify refuses an unverified credential and nothing is observed or actuated", status: executable}
  - {id: CT-CU-3, level: contract, file: tests/physical/test_phys_contract_custodian.py, checks: "PD-7 an unreachable authority reads as cannot be determined", status: planned}
  - {id: CT-CU-4, level: contract, file: tests/physical/test_phys_contract_log_store.py, checks: "PD-4 store interface suite on the JSON Lines store and its double", status: planned}
  - {id: CT-CU-5, level: contract, file: tests/physical/test_phys_contract_held_state.py, checks: "PD-5 held state suite on SQLite and its in-memory double", status: planned}
  - {id: CT-CU-6, level: contract, file: tests/physical/test_phys_contract_custodian.py, checks: "7.3 row 8 declarations view is frozen, versioned, read-only; JSON form equals", status: planned}
  - {id: CT-AD-1, level: contract, file: tests/physical/test_phys_contract_adapter_base.py, checks: "P-3 repeated read gives same value and token; token never from a read count", status: executable}
  - {id: CT-AD-2, level: contract, file: tests/physical/test_phys_contract_adapter_base.py, checks: "outside change moves the token; stale write refused; cannot say, re-read accepted", status: executable}
  - {id: CT-AD-3, level: contract, file: tests/physical/test_phys_contract_adapter_rdf.py, checks: "PD-6 rdf canonical description token, file digest precheck, replace-whole-file write", status: planned}
  - {id: CT-AD-4, level: contract, file: tests/physical/test_phys_contract_adapter_sqlite.py, checks: "PD-6 sqlite mode ro, data_version precheck, version-column write, rowcount 0 refusal", status: planned}
  - {id: CT-AD-5, level: contract, file: tests/physical/test_phys_contract_adapter_sysml.py, checks: "PD-6 sysml head signal, pinned read, head check then post, 409/412 Refused, If-Match for Flexo only, against a stdlib stub", status: planned}
  - {id: CT-AD-6, level: contract, file: tests/physical/test_phys_contract_adapter_mongo.py, checks: "PD-6 mongo version filter, matched_count 0 refusal, gated on BYOO_MONGO_URI", status: planned}
  - {id: CT-AD-7, level: contract, file: tests/physical/test_phys_contract_adapter_reads.py, checks: "PD-6 clause 1 a read issues only reads", status: planned}
  - {id: CT-AD-8, level: contract, file: tests/physical/test_phys_contract_adapter_reads.py, checks: "PD-6 clause 3 a read moves no change signal", status: planned}
  - {id: CT-AD-9, level: contract, file: tests/physical/test_phys_contract_adapter_reads.py, checks: "PD-6 clause 5 a read leaves adapter memory unchanged; changed alone advances it", status: planned}
  - {id: CT-AD-10, level: contract, file: tests/physical/test_phys_contract_adapter_reads.py, checks: "PD-6 clause 6 an adapter sensor's apart consumes nothing; listing then resolution equals resolution alone", status: planned}
  - {id: CT-AD-11, level: contract, file: tests/physical/test_phys_contract_adapter_reads.py, checks: "PD-6 clause 7 volatile exempts clauses 2 and 4 only", status: planned}
  - {id: CT-AD-12, level: contract, file: tests/physical/test_phys_contract_adapter_actuate.py, checks: "PD-6 clause 10 an adapter's actuate matches the kit Actuator.actuate move results", status: planned}
  - {id: SC-1, level: scenario, file: tests/physical/test_phys_scenario_rebind_sqlite.py, checks: "R-10 EX-1 gives the same verdicts on the SQLite adapter as on the emulated world", status: planned}
  - {id: SC-2, level: scenario, file: tests/physical/test_phys_scenario_letters_log.py, checks: "letters logs to JSON Lines; hashes verify; torn line repaired", status: planned}
  - {id: SC-3, level: scenario, file: tests/physical/test_phys_scenario_two_deployments.py, checks: "two deployments of one game hold separate state and logs", status: planned}
  - {id: SC-4, level: scenario, file: tests/physical/test_phys_scenario_crew_sqlite.py, checks: "tuning crew loop on SQLite held state across a restart", status: planned}
  - {id: SC-5, level: scenario, file: tests/physical/test_phys_scenario_mcp_stdio.py, checks: "EX-7 over stdio MCP: role-filtered catalogue, ticket across two calls", status: planned}
  - {id: SC-6, level: scenario, file: tests/physical/test_phys_scenario_image.py, checks: "PD-9 EX-1 image builds, runs read-only as the nonroot uid 65532, serves a listing", status: planned}
  - {id: EX-1, level: scenario, file: tests/physical/test_phys_example_minimal.py, checks: "minimal game runs with every other part null; rebinds to a second source unchanged", status: executable}
  - {id: EX-2, level: scenario, file: tests/physical/test_phys_example_eligibility.py, checks: "eligibility rule on amend and y-reading guard; stale measurement index refuses", status: executable}
  - {id: EX-3, level: scenario, file: tests/physical/test_phys_example_game.py, checks: "game two roles see their own actions; three cases at once; directional rule refuses", status: executable}
  - {id: EX-4, level: scenario, file: tests/physical/test_phys_example_sensing.py, checks: "sensing one sensor faulted alone changes the affordance; domain and process events logged", status: executable}
  - {id: EX-5, level: scenario, file: tests/physical/test_phys_example_tuning.py, checks: "tuning read writes nothing; consider returns per-candidate results and writes nothing", status: executable}
  - {id: EX-6, level: scenario, file: tests/physical/test_phys_example_tank.py, checks: "tank clock sensor, deadline guard before and after, metric responds to outflow", status: executable}
  - {id: EX-7, level: scenario, file: tests/physical/test_phys_example_jobdesk.py, checks: "job desk later execute gives a ticket; collect; held state and world hold no job; wrong ticket unknown job", status: executable}
```
