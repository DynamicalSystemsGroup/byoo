# Code inventory against the draft Mission 3

Read-only inventory of 27 Dec 2026, 15:41, at `a7d64bc4` on `dev`, against the draft `MISSION-3.md` (G1 to G9, D-1 to D-11, R-1 to R-17). It feeds the pruning list (D-1, R-1) and R-16: each unit that builds the base starts from what is listed here. Nothing here is approved. Its phase numbers and its list of retired names predate the 15:47 revision of the draft: the contract changes it places in phase 2 are now phase 3's, and glossary section 9 has since gained the code's own names.

**How to read it.**
- **Lines** are newline counts (`wc -l`) of non-test `.py` files, unless a row says otherwise. Test lines are in section 4 only.
- **Disposition** is what the new base, its tests and the examples take from the part:
  - **reuse**: carry it in nearly as is, after renaming;
  - **learn from**: the idea is right and the code is not, so read it and rewrite;
  - **move**: to test support, the examples or a documentation generator;
  - **delete**: off mission.
- Under R-1, `src/byoo`, `packages/byoo-surface` and their tests leave the tree whatever their disposition. For them, *reuse* and *learn from* mean "restore or read at the reference commits" (`b19acf7a`, and the last commit before the pruning). `spec/` stays as Mission 2's record until D-2 revises it; its dispositions say what the base takes from it.
- **Retired names** are glossary section 9's: `step`, `land`, `observe`, answer, `Outcome`, domain ontology, process ontology, tracking, event log, oracle (for a loss function), queries (for an oracle's inputs). Words from the avoid list (section 8) are in brackets. In `spec/`, "port" is mostly a block's input or output port (the GDS sense), not a store interface.

## 1. `src/byoo`: the first mission's engine (15,029 lines)

| Part | Lines | What it does | Mission 3 items | Disposition | Reason | Retired names |
|---|---:|---|---|---|---|---|
| `__init__.py` | 21 | Package root | none | delete | Replaced by the new base's root | [port] |
| `assembly/` core: `__init__`, `names`, `reason`, `domain`, `pair` | 1,317 | Refuses an ill-formed pairing of world model and rules, naming what was found, where, and what is required | G4, R-4, D-6 | learn from | The refusal form is what R-4 asks for; the checks are bound to the first mission's RDF world model and rules | domain ontology, process ontology, `step`, `land`, answer, `Outcome`, [policy] |
| `assembly/attributes.py` | 147 | Checks the rules state their when-and-why attributes | none | delete | First-mission requirement with no Mission 3 counterpart | process ontology |
| `assembly/kinds.py` | 197 | Exact-type checks on every declared name | none | delete | Hardening; the overbuild audit collapses it | — |
| `assembly/tiers.py` | 230 | Well-formedness of tiers and waivers | none | delete | Tiers and waivers are off mission; guards carry MUST and SHOULD | — |
| `bounded.py`, `shown.py` | 1,150 | Bounds and safely formats any text built from a value byoo did not write | R-11 (the MCP edge) | learn from | Untrusted values enter only at MCP and the command line; about 150 lines there will do | — |
| `shown_registry.py`, `kinds_of.py` | 252 | Producer registry for one test; shared kind rules | none | delete | Hardening support (CN-66, CN-67) | — |
| `coupling/` | 741 | Grades world-model findings by a record's status, including under a hypothetical status | none | delete | A different sense of coupling. The glossary's coupling is a three-valued oracle in a slot, which `spec/` models more closely (conditions, C-K couplings) | answer, process ontology |
| `domain/` RDF: `loader`, `conform`, `region`, `neighbourhood` | 704 | Loads a world model written in RDF and checks it with SHACL | G7, G8 (E10) | move (examples) | A standards-built world-model component for E10, never the core's (G7) | domain ontology |
| `domain/registry.py` | 761 | Rules as declared data (id, kind, tier, sense) and their runner | G4, R-4 | learn from | The base needs only a validator contract for the world-model slot, about 60 lines | domain ontology |
| `domain/completeness.py` | 177 | Completeness rule families over records | none | delete | First-mission rule families | — |
| `domain/guidance.py` | 54 | Holds opaque guidance text per record type and returns it on request | R-4, R-5 (playbooks) | learn from | The only precedent anywhere for the playbooks slot | — |
| `domain/__init__.py` | 61 | Package root | none | delete | — | domain ontology |
| `process/refusal.py` | 123 | A closed set of typed refusals, each with what was found, where, and what is required | G4, G5, R-4, R-5 | reuse | Fits "refused" and "only an ill-formed game is refused, naming the slot and the fault"; drop its dependency on `shown`/`bounded` | — |
| `process/` rules: `ontology`, `admissibility`, `stage`, `status`, `permission`, `assembly` | 1,589 | The rules as data: stages, admissibility table, status changes, permissions by role, and their well-formedness | G4, R-4, R-10 | learn from | Admissibility and permissibility kept apart is right; `spec/logical` and PD-7's set lookup supersede the structures | process ontology, answer, queries, `land`, [port], [policy], [mode] |
| `process/guard.py`, `detect.py` | 99 | Registries of named guard and detect functions | none | delete | `spec/` conditions replace them | — |
| `process/attachments.py` | 236 | Person-only attestations on an action | none | delete | Breaks "an agent can be a player"; evidence becomes move parameters | `land` |
| `process/kinds.py` | 347 | Exact-type checks on declared names | none | delete | Hardening | — |
| `process/port.py`, `__init__.py` | 156 | The state interface and an in-memory version for tests | none | delete | [port] is avoided; the new base defines its own held state | [port] |
| `records/` ledger core: `store`, `batch`, `hooks` | 488 | Append-only store, one file per record written once; injected actor and clock | R-9, D-7 | learn from | The ledger's shape (append-only, attributed, all or nothing); its Turtle form goes | [port] |
| `records/` rest: `command`, `kinds`, `history`, `reconcile`, `port`, `ledger`, `serialize`, `view`, `__init__`, `__main__` | 2,280 | Vault records, their command line, history and fork rule, waiver ledger, RDF serialisation | none | delete | First-mission vault legacy (CN-38, CN-55, CN-60 to CN-63) | answer, queries, [port], [mode] |
| `step/step.py` | 941 | Resolves a proposed action: resolve, admit, trial, judge, then apply; refuses when the state of play changed since the trial | G5, R-5, R-6 | learn from | The resolution order and the stale check are right; the FA-1 step in `spec/logical` is the design to build | `step`, `land`, answer, [mode] |
| `step/state.py` | 748 | In-memory state with a version that tells a stale trial | R-5 (stale) | learn from | The version check; the rest is hardening | `step`, [port] |
| `step/canonical.py` | 377 | Canonical plain copy of content and parameters | R-9 | learn from | Content hashing for ledger entries (PD-3's codec, about 130 lines) | `step` |
| `step/judge.py` | 298 | Counts only the hard findings a move introduces | R-4, R-5 | learn from | "Refuse only what the move introduces" is right; it judges an RDF graph | `step` |
| `step/` rest: `records_port`, `scopes`, `__init__` | 784 | Ties state to the records store; scope dimensions on records | none | delete | CN-55; no requirement names scopes | `step`, `land`, [port] |
| `tiers/` | 751 | Tiers, waivers, waiver ledger and route | none | delete | Off mission (CN-42 to CN-44) | `step`, `land`, queries |

## 2. `packages/`

### `packages/byoo-surface` (14,534 lines)

| Part | Lines | What it does | Mission 3 items | Disposition | Reason | Retired names |
|---|---:|---|---|---|---|---|
| `mcp/tools.py` | 150 | Renders the catalogue as MCP tools and a result as tool output, plain data | R-11, D-7 | reuse | Small, SDK-free, already the right seam | answer |
| `mcp/sdk.py`, `server.py` | 980 | Every use of the MCP SDK in one module; one game served over MCP | R-11, D-7 | learn from | Shrink to PD-1's seam of about 550 lines | answer, [operator], [port] |
| `mcp/identity.py` | 75 | A call's identity comes from the transport, never from its arguments | R-10 | learn from | The rule is right; the claim types change | — |
| `mcp/settings.py`, `__main__.py` | 791 | Entry point configured by environment | R-11, R-13 | learn from | An image needs it; two deployments need separate settings | [operator], [mode] |
| `mcp/lines.py` | 345 | One bounded, printable line per log record | R-17 | learn from | Seed of the logging hookup | — |
| `mcp/oidc.py` | 469 | Verifies an OpenID Connect provider's tokens | R-10 | move (examples) | An identity component a game may bring, never the core's | — |
| `mcp/operator.py` | 282 | A hosted service built from its settings | R-13 | move (examples) | A deployment example for the custodian's how-to | [operator] |
| `mcp/__init__.py` | 7 | Package root | none | delete | — | — |
| `layer/catalogue`, `operations`, `refusals` | 1,423 | The operations offered for a game, derived from its declarations and rendered by every adapter; one dispatcher; one encoder for every result | R-5, R-11, D-7 | learn from | One interface under MCP and the command line is R-11; derive it from the slots instead of a pairing | `land`, `step`, answer, `Outcome` |
| `layer/session`, `store`, `identity` | 762 | One bound identity on one running game; the store interface; a verified claim bound to a role | R-10, R-13 | learn from | Separate state per deployment and identity inherited from the tools | [port] |
| `layer/discover.py` | 50 | Resolves `module:attribute` to an installed game | R-13 | reuse | A game outside byoo's repository is found this way | — |
| `layer/memory.py` | 229 | In-memory store for unit tests | G6 | move (test support) | Test double | — |
| `layer/registry`, `bundle`, `wiring`, `trials`, `__init__` | 657 | Installed pairings, bundle adapter, trial table | none | delete | First-mission packaging | pairing |
| `layer/admission`, `snapshot`, `migrate` | 937 | Snapshot, return and migration of a running game | none | delete | The custodian's; persisting full state is a non-goal | — |
| `layer/bulk`, `flags`, `promote`, `product`, `staleness` | 1,056 | Work on sets, promotion, interpretation staleness | none | delete | SCAT legacy | `land` |
| `forms.py` | 1,983 | Vault codecs | none | delete | SCAT legacy | `step` |
| `stores/` (`git`, `outside`, `__init__`) | 2,091 | Git store; changes made outside | none | delete | SCAT legacy | `land`, [port], [mode] |
| `export/` | 1,103 | rdflib and Markdown product of a running game | none | delete | SCAT legacy | `land`, answer |
| `cli/` core: `main`, `local`, `__init__`, `__main__` | 906 | The catalogue rendered as commands | R-11, D-7 | learn from | The command line over the same interface as MCP | `land`, answer, [operator], [mode] |
| `cli/remote.py`, `outside.py` | 237 | Remote client; outside-change commands | none | delete | Not in Mission 3 | [mode] |
| `__init__.py` | 1 | Package root | none | delete | — | — |

### Entry packages, registry and scat-tools

| Part | Lines | What it does | Mission 3 items | Disposition | Reason | Retired names |
|---|---:|---|---|---|---|---|
| `agentic-entry` | 358 | byoo's own working practice as a first-mission pairing | none | delete | Closing plan section 3 | process ontology |
| `ant-entry` | 1,204 | ANT world model, rules and cases as a pairing | none | delete | Closing plan section 3 | domain ontology |
| `glossary-entry` | 655 | A glossary schema as a world-model entry | none | delete | Closing plan section 3 | domain ontology |
| `byoo-registry` | 849 | DCAT catalogue of entries and pairings | none | delete | Entry-point discovery replaces it | pairing |
| `scat-tools` | 24,489 (34,181 test) | The imported SCAT tools, 811 files | none | delete | Closing plan section 3; ends SCAT's regression check in byoo | — |

## 3. `spec/`: Mission 2's executable specification (13,718 lines, and `replaces.yaml`, 447)

| Part | Lines | What it does | Mission 3 items | Disposition | Reason | Retired names |
|---|---:|---|---|---|---|---|
| `functional/` core: `model`, `evaluate`, `byoo`, `base`, `__init__` | 1,505 | Typed blocks, wires and tiers; a generic evaluator of resolving a move and of play; the values it carries (`Read` with source and time, `Permit` with warnings, `Refusal`, ledger `Envelope` with the versions in force) | G5, G7, R-5, R-6, R-9, D-7 | reuse | Stdlib only; the machinery's core. Rename `Outcome`, `Reply.answer`, `observe` | `step`, `land`, `observe`, answer, `Outcome`, oracle, queries, [policy], [mode] |
| `functional/diagram`, `figures`, `influence` | 822 | Mermaid figures and the influence diagram of resolving a move | G9, D-9 | move (documentation generator) | Explanation pages, generated | `step`, `observe` |
| `functional/glossary`, `requirements` | 751 | Render Mission 2's functional glossary and requirements from yaml | G9 | move (documentation generator) | Design records, not the base | [operator] |
| `functional/gds_bridge.py` | 184 | Checks the specification with gds-core | none | move (test support) | Imports `gds`; never the core's (G7) | `step` |
| `functional/examples/` | 2,662 | Six worked games with hand-written block bodies | G8 | learn from | Superseded by `logical/examples`; `game.py` is the only potential game with better reply, a seed for E8 | `land`, answer, `Outcome`, oracle, queries, [policy] |
| `logical/declarations.py` | 529 | `ClassDecl`: one frozen declaration of a game, with optional roles, metric and logging parts and three-valued conditions | G4, R-4, R-7, D-6 | learn from | Regroup into one contract per slot, add the world-model slot, playbooks and couplings | `observe`, [policy] |
| `logical/components.py` | 489 | The base's blocks computed from a game's declarations: intake, role check, state check, losses, rule check, advance, events, logging rules, reply | G5, R-5, R-8, R-10, D-7 | reuse | The machinery; rename and re-key by slot | `step`, answer, oracle, queries, `land` |
| `logical/resolution.py` | 271 | The FA-1 step: read, write and execute | G5, R-5, D-7 | reuse | The three actions | `step`, oracle |
| `logical/listing.py` | 212 | The listing: what a player may do now, with what it needs to see | R-5, D-7 | reuse | A query that changes nothing | `step`, `observe` |
| `logical/processors.py` (less `Jobs`) | 409 | The execute and the expected-loss estimate; a move must not worsen the potential | R-5, R-8, D-7 | reuse | The potential is the game's core | oracle, queries |
| `logical/processors.py`, `Jobs` | 35 | Long-running jobs behind an execute | G8 (E6) | move (examples) | Hosting is the hookup's | oracle |
| `logical/binding.py`, `observe` and `bind` | ~137 | Assembles the game from its declarations and the bound hookups; reads sensors into the state of play | G2, R-2, R-6, D-7 | reuse | The one binding, once the mode is gone | `observe`, `land` |
| `logical/binding.py`, `Plant`, `emulated_world`, `Sensor`, `Actuator` | ~268 | The emulated world and its hookups | G2, G6, R-2, R-6 | move (test support, examples) | Emulated hookups live only there (R-2) | `land`, `observe` |
| `logical/binding.py`, mode, seal, `assert_simulator`, `RealSource`, kit type checks | ~130 | Tells a simulator binding from a flight one; admits only the kit's own types | G2, R-2 | delete | R-2 forbids a mode or seal; the type checks defeat drop-in components | [mode], [system] |
| `logical/clock.py` | 184 | Time as a sensor; the custodian's stamper; durations | R-6, R-9, R-17 | learn from | Keep the stamper and a small clock; the configurable sensor joins test support | `observe` |
| `logical/faults.py` | 167 | Stuck, bias, dropout, noise; drift and departure of the emulated world | G6, G8 | move (test support) | Faults live only in test support and the examples (G2) | `land` |
| `logical/seats.py` | 378 | Seat views generated from the declarations | G9 | move (documentation generator) | The closing plan's ruling; the base's duty is the listing | `observe` |
| `logical/slots.py` | 305 | Checks a game fills slots and defines no block or wire | R-13, G8 | move (test support) | A check on the examples, never the contract test | oracle |
| `logical/board`, `figures`, `glossary`, `requirements` | 1,153 | Read and render Mission 2's logical records and figures | G9 | move (documentation generator) | Design records | `step`, `land`, [operator], [socket] |
| `logical/__init__.py` | 4 | Package root | — | reuse | — | — |
| `logical/examples/` | 1,445 | Nine games as declarations and slot content only (minimal, eligibility, letters, sensing, traceability, game, tank, tuning, placement) | G8, R-4, D-8 | move (examples) | The starting list for E1 to E7, recast | oracle, [operator], [policy] |
| `physical/` (`component_map`, `trace`) and `replaces.yaml` | 1,678 (+447 yaml) | Generate Mission 2's component map and trace; `replaces.yaml` maps first-mission modules to physical components | R-12, R-16 | move (documentation generator) | `replaces.yaml` is a prior reuse map for R-16 briefs; the R-12 reckoning reads `src/byoo` (section 8, item 5) | `land`, `observe`, [port], [policy], [mode] |

## 4. `tests/` by directory (166,210 test lines in 630 files)

| Directory | Lines | What it tests | Mission 3 items | Disposition | Reason |
|---|---:|---|---|---|---|
| `functional/` | 3,657 | `spec/functional` | G5, D-7 | reuse | Stays with the spec; the core cases seed the base's unit tests |
| `logical/` (less the three below) | 7,246 | Components, listing, invariants, expected loss, roles, metric and logging parts, examples | G5, G6, R-5, R-8, R-10 | reuse | Seeds of the contract suite |
| `logical/` `binding`, `seats`, `time` | 2,004 | The emulated world, seat views, the clock | G2, G9 | move | With their code |
| `physical/` `phys_kit.py`, `test_phys_*` | 2,244 | Contract and example cases written against a kit, to be rebound to the base; the import-graph case | G6, R-2, R-6, R-12, D-7 | reuse | Written to be bound to the base in phase 4; drop `simulator_bind`'s seal check |
| `physical/` `test_physical_*` | 2,089 | The physical records and their generators | G9 | move | With `spec/physical` |
| `scripts/` | 514 | `count_core.py` | R-12 | reuse | With the count script |
| `assembly/` | 8,006 | Ill-formed pairings refused, with reasons | R-4 | learn from | Planted faults as a pattern for contract tests |
| `process/` | 8,868 | Admissibility, permissions, stages | R-4, R-10 | learn from | Cases to re-plant against the rules and roles slots |
| `factors/` | 3,179 | World model and rules kept apart; static import rules | R-2, R-12 | learn from | Import-graph checks |
| `release/` | 1,024 | Build, install, sdist contents, declared imports, licences | R-11, R-12, R-14 | learn from | Packaging checks for the base |
| `step/` `test_land`, `test_trial`, `test_trajectory`, `test_state_space` | 500 | Applying, trial, trajectory, results outside the state space | R-5, R-9 | learn from | Result and ledger cases |
| `step/` rest | 16,898 | Version escape pins, kind checks, hardening | none | delete | Hardening |
| `surface/` MCP and command-line paths (`test_mcp_*`, `test_cli_*`, `test_remote_client_errors`) | 2,655 | MCP and command-line behaviour | R-11 | learn from | One interface, two adapters |
| `surface/` rest | 41,249 | Vault, git store, export, snapshot, deployment | none | delete | With the surface |
| Top level, kept: `conftest`, `test_check_refs_sh`, `test_check_sh_full_env`, `test_unique_test_basenames`, `test_no_state_at_import`, `test_module_state_given_back` | 640 | Test-suite hygiene and check scripts | R-14 | reuse | Generic |
| Top level, `test_check_vocabulary`, `test_import_alone` | 1,294 | The vocabulary and import checks, by planted failures | R-2, R-3, D-3 | learn from | Pattern for the retired-name check |
| Top level, the rest | 2,171 | Bounded texts, impostor kinds, SCAT word guard, shards, gate lock | none | delete | Hardening and first-mission gates |
| `support/` | 3,464 | Child processes, memory watchers, impostors, pins | none | delete | First-mission hardening harness |
| `architecture/` | 558 | `docs/architecture` trace and the future-work record | none | delete | First-mission records, not Mission 2's (section 8, item 6) |
| `agentic/`, `ant/`, `glossary/`, `registry/`, `pairings/`, `use_path/` | 9,469 | Entry packages and registry | none | delete | With the entries |
| `coupling/`, `domain/`, `records/`, `scat_records/`, `shown/`, `tiers/`, `mechanics/`, `guide/`, `close/` | 42,072 | First-mission engine, vault and guides | none | delete | With the engine |
| `usertest/`, `user_testing/` | 6,409 | First-mission user tests | none | delete | Off mission |

## 5. `scripts/`, `deploy/`, `spikes/`, `baselines/`, `docs/`

| Part | Lines | What it does | Mission 3 items | Disposition | Reason |
|---|---:|---|---|---|---|
| `scripts/check.sh`, `check-refs.sh`, `count_core.py` | 465 | The one check; reference clones read only; the core count | R-12, R-14 | reuse | Drop `--scat`, the architecture check and `PROCESS_MODULES`; point the count at the new core |
| `scripts/check_vocabulary.py` | 628 | Whole-word scan of the base for SCAT, ANT and agentic words; import rule | R-2, R-3, D-3 | learn from | Its identifier splitting and code-only rule for ordinary words fit D-3; it reads the entry packages for its word lists |
| `scripts/check-scat-import.sh` | 135 | SCAT import check | none | delete | With scat-tools |
| `scripts/gate-ok.sh`, `gate-shards.sh`, `shards.py`, `gate-lock-path` | 345 | Sharded gate for a 166k-line suite | none | delete | Once the suite shrinks; CI's matrix reads `shards.py` until then |
| `scripts/usertest/` | 2,266 (Python and shell) | First-mission user-test harness | none | delete | Off mission |
| `deploy/Containerfile`, `.dockerignore` | 88 (all lines) | Image of the surface | R-11, D-7 | learn from | The image definition, per PD-9 |
| `deploy/compose.yaml`, `proxy/`, `hosted.env` | 97 (all lines) | Hosted deployment | R-13 | move (examples) | A deployment example for the custodian's how-to |
| `deploy/disposable/`, `README.md` | 752 (all lines) | Disposable user-test deployments | none | delete | Off mission |
| `spikes/` (`wp2b`, `wp5d`) | 8,536 (all lines; 7,276 Python) | First-mission spikes | none | delete | Closing plan section 3 |
| `baselines/scat-tools.md` | 192 (Markdown) | SCAT pass-count baseline | none | delete | With scat-tools |
| `docs/reference/generate.py` | 512 | Generates reference pages from the catalogue | G9, D-9 | learn from | A generated reference from the interface |
| `docs/images/` | 3 SVG files | Architecture figures | G9 | move (documentation source) | Worth reusing in D-9 |
| `docs/` rest | 40,837 (all text lines) | First-mission contracts, rule form, registry, trade studies, user testing, guides | none | delete | D-9 replaces it |

## 6. Gaps: requirements with nothing, or only part, to start from

| Req. | What is missing | Nearest start |
|---|---|---|
| **R-6** | **Receipts**: nothing in the tree returns one. An actuation carries no move, player, request or time; the emulated `Actuator` only stale-tests and writes | None. `spec/logical/binding.py` `Actuator` for the stale test only |
| **R-5** | The result kinds. `spec` has applied, no write, stale and cannot be determined, with refusals apart in `Reply.decision`; there is no "applied and actuated", and warnings ride only on a permit | `spec/functional/base.py` (`Outcome`, `Reply`, `Permit`); `process/refusal.py` |
| **R-4, R-5** | **Playbooks**: no slot, no contract, no code; the listing returns no guidance | `src/byoo/domain/guidance.py` (54) |
| **R-14** | No MkDocs configuration, no docstring lint (ruff runs its defaults), no guide run as a test. Only scat-tools has an `mkdocs.yml`, and it goes in the pruning | Read scat-tools' `mkdocs.yml` at the reference commit |
| **R-11** | No CI job builds an image or serves an example | `deploy/Containerfile`; `tests/release/` |
| **R-17** | No logging hookup. The custodian's logs exist only as the specification's "verbose persistence" and the surface's bounded log line | `spec/logical/components.py` (`Custodian`), `mcp/lines.py` |
| **R-7** | Conditions are three-valued, but no coupling declares schemas for its inputs and output, and couplings are six named couplings (C-K1 to C-K6), not an optional slot | `spec/logical/declarations.py` (`Condition`) |
| **R-13** | No test runs a game from a temporary folder or two deployments side by side | `layer/discover.py`, `layer/session.py` |
| **R-8** | No envelope check as such: losses are measured against tolerances, and the potential is computed only in the examples (`tuning`, `game`) | `spec/logical/processors.py`, `spec/functional/base.py` (`Measurement`) |
| **R-9** | No reconstruction of the version in force per move; `Envelope.versions` records it, nothing reads it back | `spec/functional/base.py` (`Envelope`) |

R-1, R-2, R-3, R-10, R-12, R-15 and R-16 have a start; R-15 and R-16 are practice, not code.

## 7. Totals by disposition

Lines as in each section: non-test Python for `src/byoo`, the packages and `spec/`; all lines for `scripts/`, `deploy/`, `spikes/`, `baselines/` and `docs/`.

| Area | reuse | learn from | move | delete | Total |
|---|---:|---:|---:|---:|---:|
| `src/byoo` | 123 | 7,723 | 704 | 6,479 | 15,029 |
| `packages/byoo-surface` | 200 | 5,282 | 980 | 8,072 | 14,534 |
| Entry packages, `byoo-registry`, scat-tools | 0 | 0 | 0 | 27,555 | 27,555 |
| `spec/` | 3,027 | 3,375 | 7,186 | 130 | 13,718 |
| `scripts/` | 465 | 628 | 0 | 2,746 | 3,839 |
| `deploy/` | 0 | 88 | 97 | 752 | 937 |
| `spikes/`, `baselines/` | 0 | 0 | 0 | 8,728 | 8,728 |
| `docs/` | 0 | 512 | 3 SVG files | 40,837 | 41,349 |
| **All but tests** | **3,815** | **17,608** | **8,967** | **95,299** | **125,689** |
| `tests/` | 14,301 | 25,526 | 4,093 | 122,290 | 166,210 |
| scat-tools' tests | 0 | 0 | 0 | 34,181 | 34,181 |

The base's own candidates (`src/byoo`, the surface, `spec/`, `scripts/`, `deploy/`) are 3,815 lines to reuse and 17,096 to learn from. R-12's limit is 14,998.

## 8. The closing plan's figures: where they no longer hold

| Closing plan (section 3) | Today | Note |
|---|---|---|
| `spec/`, about 7,800 lines | 13,718 | 7,794 is `spec/logical` plus `spec/physical`; `spec/functional` (5,924) was left out |
| `src/byoo` carries about 8,000 off-mission lines; the carve leaves about 7,000 | All 15,029 leave the tree (ruling (b), R-1) | 123 lines to reuse and 7,723 to learn from, restored or read at the reference commits |
| `packages/scat-tools`, 870 files | 811 files on disk outside caches | Counted by `find`; git was not listed |
| `docs/`, about 39k lines (the audit says 31k) | 41,349 text lines | Measured over every file but the three images |
| 73 engine test files import scat-tools or the entries, or read `docs/` | 117 import scat-tools, an entry or the registry; 161 with those that name `docs/` | Moot under (b): they go with the engine |
| R-12's entry figures (258, 255, 358) frozen in the count script | 258 and 255 are the agentic and ANT process modules; 358 is scat-tools' process module | Mission 3's R-12 no longer names them, but `count_core.py`'s `PROCESS_MODULES` still reads all three paths and breaks at the pruning |
| Mission 2's tests about 18k (audit) | 18,312, of which `tests/architecture` (558) tests first-mission `docs/` | Mission 2's own tests are 17,754 |
| Holds | `src/byoo` 15,029; the surface 14,534 (SCAT and vault 6,226; snapshot and migration 937); tiers and waivers 1,062; seat views 378; the emulated world about 435; spikes about 8.5k; first-mission tests about 148k (147,898) | — |

## 9. Surprises that bear on Mission 3

1. **Section 9 of the glossary misses most of the code's own names.** `spec/` names a game a *class* (`ClassDecl`), the ledger slot *logging* (`ClassDecl.logging`, which clashes with the glossary's *logs*, "not a slot"), a measure a *loss* (239 lines), an acceptable range a *tolerance* (44), the oracle behind an execute a *processor* (71), a move a *proposal* (156), and uses *permit*, *verdict*, *plant*, *board*, *seat* and *knob*. The first mission adds *pairing*, *instance*, *surface*, *finding*, *tier* and *waiver*. R-3's check against sections 8 and 9 would pass all of them. D-3 needs a longer list, and adding to section 9 changes the glossary, which takes his ruling.
2. **The result kinds differ.** `spec`'s outcome is applied, no write, stale or cannot be determined, and a refusal sits apart in `Reply.decision`. The glossary's are refused, stale, applied, and applied and actuated. In the glossary, *cannot be determined* belongs to couplings, not results. This is a contract change for phase 2 (R-15), not a renaming.
3. **Receipts and qualified actuations are new.** Nothing in the tree has them (gap R-6). D-6 designs them from scratch.
4. **Playbooks are new.** Nothing in the tree has the slot; `domain/guidance.py` (54 lines) is the only precedent.
5. **The pruning reaches into `spec/`, which is kept.** `spec/physical/component_map.py` computes R-12 against `src/byoo`, and `tests/physical/test_physical_component_map.py` asserts that every `.py` under `src/byoo` is claimed; both fail once `src/byoo` is deleted. Also broken by the pruning: `count_core.py` (`PROCESS_MODULES`), `check.sh` (`--scat` and `docs/architecture/check.py`), CI's SCAT job, and `check_vocabulary.py`, which reads the entry packages. WP18 has to edit these.
6. **`tests/architecture` is first-mission.** It tests `docs/architecture` and `docs/recommended-future-work.md`, so it goes with `docs/`, not with Mission 2's tests.
7. **The contract suite has a seed.** `tests/physical/phys_kit.py` and the `test_phys_*` cases (2,244 lines) were written to be rebound to the phase-4 base. They call `simulator_bind`, which asserts the seal R-2 removes; nine files use the seal or `RealSource`, and 22 build on `Plant`.
8. **Couplings are wired in, not slotted.** The specification's six couplings (C-K1 to C-K6) are named relations between parts, switched off through `ClassDecl.off`. G4 and R-7 make them an optional slot of three-valued oracles with schemas, which is design work for phase 2. The specification's conditions are already three-valued, and *cannot be determined* is reported apart from *not met* (`components.py`), so R-7 has a start.
9. **`spec/physical/replaces.yaml` is a ready R-16 input.** It maps first-mission modules to Mission 2's physical components, with line counts and certainty; units can cite it in their briefs.
