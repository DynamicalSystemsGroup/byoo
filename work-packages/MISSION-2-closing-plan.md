# Closing Mission 2: what goes to the documentation, the examples, the overbuild, and the new packages

Prepared by the ACE on 27 Dec 2026, for the chief engineer's review. It answers his instruction of 08:54 and his direction of 09:00 (`MISSION-2-decisions.md`). It rests on three read-only audits (overbuild and pruning, terminology, documentation), the interface-standards note (`notes/mission-2/physical/interface-standards.md`) and the terminology proposal (`notes/mission-2/terminology-proposal.md`). Nothing here is approved. Each package in section 5 gets a scope for his approval before work starts, and nothing is deleted before then.

Terms follow the terminology proposal (game, socket, component, hookup, plane, tracking), pending his ruling.

## 1. User concepts that belong in the documentation, not the codebase

byoo's code knows the planes, the sockets, their contracts and the step. Everything about how and where a game is used is explained in the guides, where a user meets it as practice and not as code.

| # | Concept | Where it goes in the docs | What the code keeps instead |
|---|---|---|---|
| 1 | **Contexts of use:** design in simulation, training (real operators in a simulated world), agentic operators in a real world, mixed crews, production | Explanation: contexts of use | Nothing. One `bind`, and hookups meet the same contract whether the world behind them is real or emulated |
| 2 | **The chip-and-socket picture:** functional slots, logical contracts, physical builds left free | Explanation: the reference architecture | The socket Protocols and the conformance suite |
| 3 | **The crew-station picture:** seats, knobs, panels, instruments, interlocks; the flight-simulator analogy | Explanation and operator how-to | The listing (the actions an operator may take, with their relevant information) |
| 4 | **Command's accountability:** setting goals and resources, answering for agentic operators, acting on reports by redeclaring | Command how-to; explanation of the outer loop | The mandate as versioned declarations, and read-only reporting |
| 5 | **The custodian's duties:** hosting, cloud infrastructure, identity providers, security, backup, snapshots, migration, container images | Custodian how-to | The hookup contracts (identity, storage, oracle hosting) and the event log |
| 6 | **Agents as players:** an agent at an operator seat or behind an oracle; no LLM in the base | Explanation: players and rules; operator how-to | Nothing agent-specific. An operator is an operator |
| 7 | **Person-level separation of duty and human sign-off** | Placement how-to: a role grant plus identity claims from the custodian's authority | The roles socket and identity hookup; the person/machine distinction leaves the base |
| 8 | **Player models and the game theory:** better reply, log-linear learning, convergence premises, what the potential guarantees | Explanation: cooperative control and potential games | The metrics socket, the descent rule and the expected-loss execute |
| 9 | **Validation and calibration practice:** keeping estimates honest against measurements, checking a game behaves as intended | How-to: test, validate and calibrate | `byoo.testing` checks |
| 10 | **Building an emulated world:** plants, dynamics, fault models (stuck, biased, dropout, noise), drift | How-to: instrumentation; the examples | Emulated hookups in test-only support and in the examples, never shipped with byoo (section 3) |
| 11 | **Where a common policy goes** (D-11): what can be expressed, and how | Placement how-to | Nothing new |
| 12 | **Long-running work:** jobs and tickets on the oracle's side | How-to: oracles | The execute's declared latency; job hosting is the hookup's |
| 13 | **Reconfiguring a game:** versions, comparing deployments, rolling back | Tutorial 3; command how-to | A new version is a new declaration |
| 14 | **Using the interface standards:** RDF and SHACL, statecharts, scikit-learn metrics, CloudEvents, Casbin, OpenTelemetry | Reference: standards map; socket how-tos | Exporters for the required sockets only (interface-standards section 5) |
| 15 | **The levels of architecture** and how byoo was designed | Explanation: design records | Nothing |
| 16 | **The name.** byoo is "bring your own ontology" (the designer brings the two required sockets), pronounced "by you" (a game governed by those who play it) | Home and the explanation of the four roles and self-governance | Nothing |
| 17 | **Two principles for every game:** make the right way the easy way (what is right comes from governance); as simple as possible, but no simpler (the simplest world model that produces the desired behaviour; legibility serves governability and legitimacy) | Home, and the designer's walk-through | Nothing |
| 18 | **What a game must, should and may have, and its game profile.** Every byoo game is a dynamic game; its profile says which optional slots it fills. Must: a world model and the rules of the game, the two ontologies the user brings; with only these, a game is permissionless. Should, each optional but easy: permissions (identity, roles), goals measured against acceptable ranges for reporting, playbooks guiding each situation, and record keeping in the ledger that explains movements in the goals on drill-down (the custodian's low-level logs come with the tooling, always). May, possible but possibly bespoke: couplings, boolean circuits over boolean facts from the parts (oracles from booleans to booleans) | Home and the designer's walk-through; one explanation page | Couplings optional, as boolean oracles; reconcile the six couplings at the refactor |

## 2. Example cases: features and contexts of use

Each example is small. Together they show every socket, every coupling, the three actions (write, read, execute) and the contexts of use. Each runs in CI with emulated hookups; the code tested is the code a deployment runs, and where an example's context is "live" or "real", the docs tell that story, not the code. Each brings its own hookups, emulated or real, and its tools as its own dependencies. Seven reuse the logical spec's reduced examples (EX-1 to EX-7 in WP15's test design). Four are new, marked *new*; the first of those is the cooperative control game proper, which nothing demonstrates yet.

| # | Example | Features it shows | Context of use it shows |
|---|---|---|---|
| E1 | **Draft and decide** (EX-1) | Only the required sockets; empty-socket defaults | Scripted player, emulated world: the smallest game |
| E2 | **Review desk** (EX-3) | Roles and grants; two roles, several cases at once; separation of duty by grants | Human operators through MCP in an emulated world: training |
| E3 | **Tank** (EX-6) | Time: clocks as sensors; a deadline guard; a level-error loss | Emulated physics behind sensor and actuator hookups |
| E4 | **Sensor anomaly** (EX-4) | Two sensors, one faulted; conditions that cannot be determined; stale checks | Fault injection in simulation |
| E5 | **Tuning rig** (EX-5) | Read, write and execute; considering candidates by expected loss; the potential does not rise | An agentic operator |
| E6 | **Job desk** (EX-7) | A long-running execute; a ticket passed as an ordinary argument | An oracle hosted by the custodian; an agent downstream of the oracle |
| E7 | **Eligibility** (EX-2) | Guards with strength (MUST, SHOULD); warnings that never block; an amendment that must change something | Scripted player |
| E8 | *new* **Shared coverage** | A cooperative control potential game proper: several players, one potential, convergence under better reply | Many agentic players in simulation |
| E9 | *new* **Reconfigure and compare** | Command changes the metrics by a new mandate version; two deployments side by side; reporting | Two deployments side by side, the game unchanged; the docs show one of them going live |
| E10 | *new* **Standards-built game** | The domain ontology authored in Turtle with SHACL shapes; the process exported to SCXML and run on a statechart library; losses through scikit-learn metrics | The tools as the example's own dependencies, never byoo's |
| E11 | *new* **Mixed crew** | Tracking and reporting; process and domain tracking to a real store | Human and agentic operators sharing a document workflow; the docs show it against a real store |

## 3. Where byoo is overbuilt

Figures are non-test Python lines; the audits are in `notes/mission-2/audits/` (overbuild, terminology, documentation).

**The first mission's core (`src/byoo`, 15,029 lines) carries about 8,000 lines that are off mission.**
- **Tiers and waivers** (1,062). Guards already carry MUST and SHOULD; a waiver becomes a declared deviation that tracking records.
- **Vault records and the records command line** (about 1,920). These are first-mission legacy, with no place in the planes.
- **Text hardening** (`shown`, `bounded`, `shown_registry` and four kind-checking modules, about 1,750). They collapse to about 300 lines at the surface, where untrusted values enter.
- **The RDF representation and the rule registry** (about 2,200). These go to an extra, with a small validator Protocol in the base. SHACL is the standard.
- **The in-memory trial port** (about 750). It becomes test support behind a Protocol.
- **Person-only attestations** (about 200). They break "agents are players".

**The surface (`packages/byoo-surface`, 14,534) carries about 10,000.** About 6,200 lines are SCAT and vault code: forms, the git store, the rdflib export, flags and promotion. Another 937 are instance snapshot and migration, which are the custodian's. The MCP glue itself shrinks toward PD-1's ~550-line seam.

**Mission 2's own design added context of use:**
- the simulator and flight modes, the seal and `assert_simulator` (about 95);
- the kit's exact-type checks in `bind` (about 35);
- the emulated world (`Plant`, the kit's sensors and actuator, faults: about 430), which belongs in test-only support and the examples, not in anything byoo ships;
- seat views (378), which become a documentation generator;
- verbose mode, which is the custodian's event log and not a socket.

In WP15's proposed decisions:
- PD-6's separate flight path (330) folds into the one `bind`;
- the SysML and SQLite adapters (500) are concrete hookups, outside the base;
- PD-5's SQLite held state becomes an extra behind an in-memory default;
- PD-8's lazy-import split (65) goes once RDF leaves the core.

**The repository.** These are off mission:
- `packages/scat-tools` (870 files; byoo's Mission 2 tests do not need it), with `baselines/`;
- the three entry packages and `byoo-registry`;
- `spikes/` (8.4k lines);
- `docs/` except its images (about 39k lines of first-mission records and superseded guides);
- the first mission's work-package records and briefs;
- `MISSION.md` and the first mission's `glossary.yaml`;
- the superseded WP13 and WP14 drafts under `notes/mission-2/architecture/`;
- about 148k lines of first-mission tests that go with the code they test.

**The choice that shapes the order.** The first mission's engine (`src/byoo`) and surface are off mission in their bulk, and Mission 3 builds a new base from the logical spec. Two ways to close:
- **(a) Keep the engine and its tests until Mission 3 replaces them.** It stays a running check of an engine. But 73 of its test files import scat-tools or the entry packages, or read `docs/`, so pruning those means rewriting their fixtures for code that will be thrown away. About 8,000 off-mission core lines and most of the 148k test lines then survive his merge.
- **(b) Delete the first mission's engine, surface and their tests in the pruning, with everything else off mission.** Mission 2 closes as the architecture plus its executable specification (`spec/`, about 7,800 lines, with its own battery of tests). Mission 3 builds the base from it, restoring any first-mission code it wants from history. This honours "nothing off mission in the tree" fully and costs no fixture rewrites. Until Mission 3's base lands, byoo has no installable runtime, only the executable spec.

The ACE recommends **(b)**. The spec already re-derives what Mission 2 inherits, and history keeps the rest. Sections 4 and 5 are written so either works: under (a), WP18 rewrites the 73 files' fixtures, and WP19 does the carve inside `src/byoo`.

## 4. Mission 3

Recommended: **yes.** The reframing changes the mission's statement, not just its plan:
- byoo as a reference architecture of planes and sockets;
- the game designer as its user;
- context of use in the docs;
- interface standards rather than dependencies.

Phases 4 to 7 of Mission 2 (core, examples, surface and guides, release) were never broken down, so nothing is lost by restating them. Mission 2 then closes on an architecture, a lean tree and a clear vocabulary, and the chief engineer merges it to `main`.

**Mission 2's close, before his merge:**
1. His acceptance of WP14d, and of WP15 with his rulings. The carve-back (WP19) revises WP15's proposed decisions.
2. **An amendment to `MISSION-2.md`**, for his approval before WP18 starts. Mission 2 closes at phase 3, with the four packages below; phases 4 to 7 move to Mission 3. Its "good enough" and acceptance (now the phase-7 PR) are restated. R-13 (no change to `src/byoo` before the detailed design is accepted), D-4 and R-8's verbose mode are revised to fit.
3. The four packages of section 5.

**Mission 3, after the merge** (to be drafted after the merge):
1. The game cases in simulation, built against the sockets to find where the contracts are wrong. This was WP16, recast.
2. Detailed design of each socket and hookup, correcting the contracts by what the cases found. This was WP17.
3. The new base, built from the logical spec, with its contract suite. Under (a), the first mission's engine and its tests retire with it.
4. The examples of section 2.
5. The documentation site, built.
6. A release.

## 5. New packages for Mission 2's close

Numbered after WP17, which moves to Mission 3 with WP16.

| Package | What it delivers | Depends on | Size |
|---|---|---|---|
| **WP18 Pruning** | Deletes the off-mission material of section 3's repository paragraph, with the tests, scripts, CI job and links that depend on it. Under (b) this includes the first mission's engine, surface and their tests. Under (a) it rewrites the fixtures of the 73 engine test files instead. First, it freezes R-12's figures for the entry packages (258, 255, 358) in the count script. It keeps `MISSION-decisions.md`, which `ORG.md` cites. Consolidates `work-packages/` (keeping the decisions files, driver log, board, INDEX and README, and WP10 onward until Mission 3 cites them) and `notes/directions/`. Keeps `notes/inputs/`, Mission 2's records, `spec/`, the engine and its tests. Ends with CI green and a list of everything deleted, recoverable by commit | His approval of the plan and the amendment; WP15 merged to dev (done, cf96c961) | Large in files, small in thought; split by path group (scat-tools and its tests; docs, spikes and records; entry packages and registry) |
| **WP19 Carve-back** | Removes the context of use from Mission 2's design and spec: one `bind` with no mode or seal; the emulated world and faults moved to test-only support and the examples; seat views to a docs generator; verbose mode re-cast as the custodian's event log. Revises PD-1, PD-5, PD-6 and PD-8 to keep adapters and stores as extras. Under (a) only, deletes the separable first-mission modules where tests allow: the surface's SCAT and vault code, and the records command. Restates the core-size reckoning (R-12) after the carve | WP18; his WP15 rulings | Medium; units of about 600 lines |
| **WP20 Terminology** | Applies the vocabulary he rules on across Mission 2's records, glossaries, spec and tests, and `MISSION-2.md` by amendment. Leaves the first mission's engine, which Mission 3 replaces, unrenamed. A check fails on any retired term in the renamed files | WP19; his ruling on the terminology proposal | Medium; mechanical, with a fresh consistency review |
| **WP21 Documentation site scope** | A scope and an information architecture for the site, not the site: the Diátaxis tree by audience (game designer, command, custodian, operator), the minimum first release, what is generated (API, socket contracts, glossary, requirements trace), and the build checks (strict MkDocs build, docstring lint, examples run as tests). Its build is Mission 3's | His approval; his terminology ruling; it can run beside WP19 and WP20 | Small |

Order: WP18 first, so later packages neither rename nor carve what is about to be deleted. WP19 next, then WP20. WP21 can run alongside WP19 and WP20, since it writes no code.

## 6. For his decision

1. WP14d's acceptance, and WP15's, with the rulings in the morning brief.
2. Mission 3 as framed in section 4, with the amendment to `MISSION-2.md`, Mission 2 closing at WP18 to WP21, and his merge.
3. **Keep the first mission's engine (a), or delete it now (b)** (section 3). The ACE recommends (b).
4. The four packages, in that order. Each comes to him as a scope.
5. The terminology proposal's four close calls, before WP20 and WP21.
6. The four calls in the interface-standards note's section 6, including PD-3's fingerprint defect.
7. Whether deleting `packages/scat-tools` ends SCAT's regression check in byoo for good. Its history keeps it.
