> Read-only audit of 27 Dec 2026, input to `work-packages/MISSION-2-closing-plan.md`. Where the two differ (the timing of the pruning, moving versus deleting `docs/`), the plan governs.

# Overbuild and pruning audit against the reference architecture (read-only, 27 Dec 2026)

**Target.** Four planes (command, custodian, instrumentation, operations). Two required sockets: the domain and process ontologies. Three primary sockets: roles, metrics and tracking. Secondary sockets: the couplings.

**Principles.**
- The codebase stays simple; context of use goes to the docs.
- There is no simulation or production mode.
- Agents are players, not rules.
- The base is base classes a user extends.
- Existing packages are standards to conform to, not dependencies.

**Verdicts:** **keep**; **ext** (move to an extension, example or test support); **docs** (docs only); **del** (delete; git history keeps it). Lines are non-test `.py` lines unless marked.

## Table 1. Code: overbuild candidates

### A. `spec/logical` (6,116): what phase 4 should not lift into the base

| Item (lines) | What it does | Plane / socket | Verdict | Reason | Risk |
|---|---|---|---|---|---|
| Mode, seal, `assert_simulator`, `RealSource`, `MODES`, `Bound.mode` (`binding.py` 355-407, ~55, plus ~40 of mode branches in `bind`) | Marks a binding simulator or flight | context of use | del | One `bind`; emulated and real fittings meet one contract | Low. Eight files call `assert_simulator`; "no test reaches a real system" moves to a test fixture |
| Kit-type checks in `bind` (~35): exact `Sensor`/`ClockSensor`, no overridden `land`, one plant | Admits only the kit's own types | context of use | del | They defeat drop-in fittings (interface-standards finding 4) | Low; replaced by `check_*` suites |
| `Plant`, `emulated_world`, `Sensor`, `Actuator` (~260) | The emulated world | instrumentation (example fittings) | ext (`byoo.testing`) | A case supplies its world. Keep it as the reference fitting for the contract tests. Fix `dynamics(values, t)` to `fun(t, y)` when moving it | Medium: 21 files build on `Plant` |
| `faults.py` 167 | Stuck, Bias, Dropout, Noise; drift; departure | instrumentation (scenario kit) | ext | Scenario tooling for cases | Low |
| `seats.py` 378 | Seat views, tables and diagrams | operations (a derived convenience) | docs (a generator) | A seat view is a pure function of the declarations (crew-stations 2.1); the base's R-4 duty is the listing. Seat, knob, panel and instrument are user-guide words | Low; six files |
| `listing.py` 212; `observe` (~56); `components.py` 489; `step.py` 271 | The listing, the sensor adapter, the blocks, the step | base | keep | The board itself | None |
| `clock.py` 184 | `ClockSensor`, `Stamper`, durations | instrumentation; tracking | keep (thin) | Keep the stamper and a ~15-line stdlib clock; the configurable sensor joins the kit | Low |
| Scripted strategies (`tests/logical/test_logical_fa1_crew_loop.py`; "in simulator mode" in board.md and crew-stations) | Operators driven by scripts | operations (players) | ext (cases harness) | The code is clean; only the records' wording ties strategies to a mode | Low |
| `processors.Jobs` ~45; PD-5's `jobs.db` and tickets (35 est.) | Long-running processor jobs | instrumentation (oracle hosting) | ext (an example processor) | Hosting is the fitting's business | Low |
| `processors.py`, the rest (~400) | Expected-loss execute; consider | metrics | keep | The estimated change in the potential is the game's core | None |
| Verbose mode (the block "verbose persistence", `minimal(verbose=)`, `Custodian.persist`, R-8's clause) | Logs every landing while on | custodian (its logging) | docs plus stdlib `logging` | The custodian's logging is not a game socket. Emit to a stdlib logger; tracking stays the socket. This settles the three uses of "logging" | Medium to high: 20-block spec, R-8 and the board test change; his call (done: WP27 removed the block, leaving 19 blocks) |
| `ClassDecl` 529 | One frozen declaration | all sockets | keep, regrouped | Regroup by socket; add the domain-ontology slot and the transition table (findings 1 and 2) | Renaming across ten examples |
| `slots` 305, `figures` 396, `glossary` 306, `requirements` 395, `board` 56 | Spec tooling | none | keep as tooling, never lift | `slots.py` must not become the conformance test for concrete classes | None |

### B. Physical decisions (1,665 core lines, est., not built)

| Item | What it does | Plane / socket | Verdict | Reason | Risk |
|---|---|---|---|---|---|
| `adapter_flight` 330 (PD-6) | A separate flight path | context of use | del; fold into the one `bind` (~100) | No modes | Low |
| `adapter_sysml` 400, `adapter_sqlite` 100 (core) | Concrete world adapters | instrumentation | ext | Concrete fittings, like the RDF and Mongo extras | Low |
| `core_import_split` 65 (PD-8) | Lazy imports for the RDF extra | none | del once RDF leaves `src/byoo` | It exists only for the extra | Low |
| Held state in SQLite, 170 (PD-5) | Durable state | custodian | keep the protocol and an in-memory store; SQLite as ext | Infrastructure is the custodian's | Medium: the stale test and crash order |
| Log stores 265, codec 130, hash 55, role policy 50, authority 50, staleness 65 | Socket contracts | tracking, roles, custodian | keep | None | None |

### C. `src/byoo` (15,029; the first mission)

| Item | What it does | Plane / socket | Verdict | Reason | Risk |
|---|---|---|---|---|---|
| `tiers/` 751, `assembly/tiers.py` 230, `records/ledger.py` 81 (1,062) | Tiers, waivers, the waiver ledger | first-mission legacy | del | Guards carry MUST and SHOULD (`components.STRONG`); a waiver becomes a declared deviation logged by tracking (CN-42 to CN-44) | High: 35 test files; the entries and `operations.py` import it |
| `records/command.py` 640 | Records command line | legacy | del | The CLI is the surface's (CN-63) | 11 test files |
| `reconcile` 293, `history` 177, `scopes` 327, `records_port` 380, `records/port` 107 (1,284) | Vault pages against records, fork heads, scope dimensions | legacy (vault domain) | del | Outside change is a sensor report; no requirement names scopes (CN-38, CN-55, CN-60 to CN-62) | Medium |
| `loader`, `conform`, `region`, `neighbourhood`, `serialize`, `view`, `judge` (1,323) | The RDF representation | domain-ontology fitting | ext (`byoo[rdf]`) | A standard, not a dependency. PD-8 nets it at 1,045 | Medium |
| `domain/registry` 761, `completeness` 177 | Rule registry and runner | domain ontology | ext; keep a ~60-line validator Protocol | SHACL is the standard | High |
| `step/state.py` 748, `process/port.py` 56 | In-memory trial port | test double | ext; keep the protocol | CN-54 | High: every step test |
| `shown` 568, `bounded` 582 | Formatting that survives hostile values | custodian hardening | collapse to ~150, at the surface's output | Users extend trusted classes; untrusted values enter at MCP. CN-65 calls it "the measured excess" | High: 133 test files |
| `shown_registry` 126 | Producer registry for one test | none | del | CN-66 | 12 test files |
| `kinds_of`, `process/kinds`, `assembly/kinds`, `coupling/facts` (772) | Kind checks by identity | hardening | collapse to ~150 | CN-67 | Medium |
| `process/attachments` 236; the person/machine checks in `step.py` | Person-only attestations | operations: context of use | carve; keep evidence as action parameters (~40) | The base cannot know whether an operator is human. A person's sign-off becomes a role grant plus upstream claims, explained in the docs | Medium: a semantic change |
| `guidance` 54; `permission` 141 | Templates; permission rules | domain; roles | docs; replace with PD-7's role policy (50) | CN-37; R-16 | Low |
| The rest (~6,900) | The engine | base | keep until phase 4 rewrites it from `spec/logical` | None | None |

### D. `packages/byoo-surface` (14,534)

| Item | What it does | Plane / socket | Verdict | Reason | Risk |
|---|---|---|---|---|---|
| `mcp/` 3,099 (`sdk` 781, `settings` 614, `oidc` 469, `lines` 345, `operator` 282, `server` 199, `__main__` 177, `tools` 150, `identity` 75) | MCP glue and hosting | custodian hookup | keep, shrunk to PD-1's ~550. `oidc` becomes an optional fitting; `settings` and `operator` a deployment example | The real glue is about 1,200 lines | Medium |
| Layer 2,892 (`operations` 825, `catalogue` 357, `session` 339, `store` 263, `refusals` 241, `registry` 219, `bundle` 200, and the rest) | Operations over an "installed pairing" | mostly legacy | rewrite thin: a catalogue from `ClassDecl` and a refusal encoder | They fit inside PD-1's 550 | High: the whole surface suite (43.9k test lines) |
| `forms` 1,983, `stores/git` 1,712, `outside` 372, `export/` 1,103, the work on sets (`bulk`, `flags`, `promote`, `staleness`, `product`: 1,056) (6,226) | Vault codecs, git store, rdflib product, promotion | SCAT legacy | del | Not a socket | Medium: ends SCAT regression |
| `snapshot`, `migrate`, `admission` (937) | Instance backup and versioning | custodian | ext/docs | Reconfiguring means a new class version and a new instance | Medium |
| CLI 1,143; `layer/memory` 229 | Command line; test store | hookup; test | rewrite (~200); ext | R-2 | Medium |

### E. Entry packages

| Item | What it does | Plane / socket | Verdict | Reason | Risk |
|---|---|---|---|---|---|
| `ant-entry` 1,204, `glossary-entry` 655, `agentic-entry` 358 | First-mission pairings on the old contracts | legacy examples | del after the merge; record their R-12 figures (258, 255, 358) in the count script | R-12 needs the numbers, not the packages | Low: guides, the `use_path` and `pairings` tests |
| `byoo-registry` 849 | DCAT catalogue; two pairings | custodian distribution | del; entry-point discovery replaces it | rdflib dependency; SCAT's heavy process | Low |

### Carve estimate

**`src/byoo` (15,029).** About **8,000 lines can leave**, leaving about 7,000, roughly 8,000 under R-12's 14,998:
- **Deleted or collapsed, ~3,550:** tiers 1,062, the command 647, the registry 126, the hardening ~1,620, permission net 91.
- **Moved out, ~4,450:** RDF 1,323, the rule registry ~880, the port ~750, the vault records 1,284, attachments ~200.

**Physical additions.** About 830 of the 1,665 are avoidable.

**The phase-4 base:** about 4,400 to 5,000 lines in all:
- the functional engine, ~1,500;
- the logical runtime, ~2,100;
- the physical lines kept, ~835.

**The surface.** About 10,000 of its 14,534 lines go; a target near 1,500 is consistent with PD-1.

## Table 2. Repository pruning (after the Mission 2 merge)

The tree has 166k test lines in 630 files, 107k in `packages/` (870 files of it scat-tools), 31k in `docs/` and 20k in `work-packages/`.

| Path | Contents | Verdict | What depends on it |
|---|---|---|---|
| `packages/scat-tools` (870 files) | The imported SCAT tools, the first mission's regression oracle | **del** | The core does not import it. Needed only by first-mission tests (116 files: domain 28, surface 16, scat_records 15, process 11 and others), CI's SCAT job, `scripts/check-scat-import.sh`, `check.sh --scat`, `count_core.py`, `check_vocabulary.py`, `gate-*.sh`, `baselines/`, NOTICE, and the `pyproject` excludes. Two logical tests (`test_logical_records`, `test_logical_slots`) and `tests/scripts/test_count_core.py` name its paths in their data; edit those. **byoo's Mission 2 tests do not need it** |
| `baselines/` | The SCAT pass-count baseline | del with scat-tools | 5 tests, 3 scripts |
| `packages/*-entry`, `byoo-registry` | First-mission pairings | del (Table 1E) | `tests/{ant,agentic,glossary,registry,pairings,use_path}`; the workspace members (glob, no edit) |
| `packages/byoo-surface` | The surface | consolidate (Table 1D) | `tests/surface`, `deploy/` |
| `src/byoo` | The first-mission core | consolidate (Table 1C), then replace in phase 4 | Most of `tests/`, the entries, the surface, `count_core.py` |
| `spec/` | Functional, logical and physical specs and their generators | keep | `tests/{functional,logical,physical}` and the generated records under `notes/mission-2` |
| `tests/` (166k lines) | Mission 2's tests (functional, logical, physical, architecture, scripts: ~18k) and the first mission's (~148k) | consolidate: keep Mission 2's; retire each first-mission directory with the code it tests (surface 43.9k, step 17.4k, domain 13.8k, shown 5.9k, usertest 6.3k, tiers 3.4k and others). Retire `test_bounded_everywhere` and the producer pins | 29 tests read `work-packages/`, 80 read `docs/`, 11 read `deploy/`; all are first-mission and go together |
| `scripts/` | Checks and gates | consolidate. Keep `check.sh` (drop `--scat`), `count_core.py` (freeze the baselines), `check-refs.sh`. Delete `check-scat-import.sh` and `usertest/`. Simplify `gate-shards.sh` and `shards.py` once the suite shrinks | CI (`ci.yml` SCAT job and shards); `tests/test_ci_shards.py`, `test_check_sh*.py` |
| `spikes/` (8.4k lines) | First-mission spikes (WP2b, WP5d) | del | Nothing |
| `deploy/` | Container, compose, proxy, hosted env for the first-mission surface | consolidate: one Containerfile per PD-9; compose, proxy and env become a deployment example in the docs | `tests/surface/test_deploy.py` and others (11) |
| `docs/` (31k lines) | First-mission contracts, d1 parts, rule form, registry, trade studies, user testing (10.6k), surface, guides | del, except images worth reusing. The M3 documentation site replaces it | 80 tests (domain 15, assembly 9, guide 8, usertest 8 and others); `check-refs.sh` links; README links |
| `notes/architecture-practice.md` | Architecture method | keep | AGENTS.md's read-first list |
| `notes/inputs/` | The chief engineer's verbatim directions | keep (AGENTS.md requires the log) | Approval records cite it |
| `notes/directions/` | Future directions (4 files) | consolidate into one M3 future-work note | None found |
| `notes/mission-2/{functional,logical,physical}` | Mission 2's records, partly generated | keep | `spec/` generators and 11 tests |
| `notes/mission-2/architecture` (33 files, 4.0k), `research` (31 files, 1.7k) | WP13/WP14 drafts, superseded by functional and logical; research spikes | consolidate: keep the research index and the concept audit; delete the superseded drafts after checking test references | A few traces in `spec/physical` cite research ids |
| `work-packages/` (120 files, plus 193 briefs, 2.2 MB) | Package records | consolidate. Delete WP0 to WP9b, `MISSION-decisions`, the M1 and M4 reviewers' guides, `D-8-close`, `future-work.md`, `briefs/` and `evidence/` after the merge. Keep README, INDEX (rewritten), `MISSION-2-decisions.md` (the approvals log), `driver-log.md`, `board.md` and WP10 to WP15 until M3's start record cites them | 29 first-mission tests and `gate-ok.sh` |
| `MISSION.md` | The first mission | del | AGENTS.md links it; `check-scat-import.sh` excludes it (both change) |
| `glossary.yaml` (28k) | The first mission's terms | del; Mission 2's glossaries are under `notes/mission-2` | `tests/records/test_glossary.py`, `tests/use_path`, and AGENTS.md |
| `MISSION-2.md`, `MISSION-2-primer.md`, `MISSION-2-prior-art.md` | The governing mission and the informative primer and index | keep until M3 is approved. Then fold the primer and the prior art into the docs site's concepts and references, and keep the governing mission as the record M3 supersedes | 2 tests read `MISSION-2.md`; `count_core.py` cites R-12 |
| `README.md`, `AGENTS.md`, `CLAUDE.md`, `ORG.md`, `LICENSE`, `NOTICE`, `pyproject.toml`, `uv.lock`, `.github/` | Front doors and config | keep. Update the README and AGENTS links; drop NOTICE's scat-tools paragraph; drop the `pyproject` scat-tools excludes; drop CI's SCAT job | `scripts/check-refs.sh` |

**Order.** Merge Mission 2. Then prune in one package per row group: (1) scat-tools, baselines, spikes and first-mission tests and scripts; (2) docs and work-packages records; (3) the `src/byoo` and surface carves of Table 1. Each package needs a test-retirement list and a green CI. Deleting first-mission tests with their code is safe only once the M3 base has its own contract suite. Until then, `src/byoo`'s step tests are the only running check of the engine.
