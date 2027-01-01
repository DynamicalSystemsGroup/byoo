# The closure: every part of the design, one working component each

WP36's deliverable D-1 (`work-packages/WP36-scope-of-work.md`, G1; R-1, R-2), written by unit K1 under `work-packages/briefs/wp36-common.txt` and `wp36-k1-brief.txt`; its trace is `work-packages/WP36-K1-trace.md`. The table stands as of Fri 01 Jan 2027, 02:36; unit WP28-G8 (`work-packages/briefs/wp28-g8-brief.txt`; trace `work-packages/WP28-G8-trace.md`) made the engine a slot with two rows at 12:17.

## What the closure is

Phase 3 now ends with a closure (`work-packages/MISSION-3-decisions.md`, Fri 01 Jan 2027, 02:21). For every part the design record names, one component is chosen from the trades and run, and all of them run together on an extended fishery, with tests. The engine is a slot (his ruling, `work-packages/MISSION-3-decisions.md`, Fri 01 Jan 2027, 12:13): a game that declares no sequencing rule takes the null filling, the base alone, and a game that declares one takes the sequencing filling, CometBFT. The fishery runs on the sequencing filling, and on the base alone where a part allows (`work-packages/WP28-decisions.md`, 12:14). The closure shows that the architecture works end to end. Each component is provisional and replaceable behind its contract: the closure locks none in. Its code is proof of the architecture at phase 3, under R-18 as 02:21 reads it, and is neither the base nor the examples of phases 4 and 5. Phase 4 may reuse it where it meets the contracts.

## How to read the table

One row per part: the thirteen studies (`notes/mission-3/design/README.md`, Studies), the engine slot's two fillings, the ledger's evidence-grade profile (PC3), the eighteen contracts (`notes/mission-2/architecture/contracts/README.md`), and the hookups for three platforms. A study's row is byoo's own component; a contract's row is its clauses; a hookup's row is the platform's side.

Status now is one of:

- **working**: exercised through the node by a named test whose output is pasted (R-2); for the null filling, which has no node, through the base alone;
- **working in part**: some clauses are working as above, and the rest read missing, with the unit that will close them; such a row counts as missing for the close;
- **stand-in**: a substitute behind the same contract, named as one, with its reason, what the real component needs and the test it passes, never working (the ACE, `WP36-decisions.md`, 02:26); **stand-in in part** is a stand-in for some clauses, the rest missing;
- **missing**: nothing runs through the node yet.

Where a default fixes what a row reads at the close (defaults 3 to 5 of the scope), the cell says so after the status now. The last column names the test that shows the row, or the unit that will (E1 to E5, the scope's Units).

`roundtrip/` is `notes/mission-3/research/reuse/roundtrip/`, WP33's round trip on the fishery, and `studies/` is `notes/mission-3/design/trade-studies/`. Four runs through the node are cited by key:

- **RT-C**: `roundtrip/compare.py`, the fixed sequence's ten calls through the node beside the base: 10 calls, 0 differ. Run of Fri 01 Jan 2027, 01:32, pasted whole in `roundtrip/README.md` (Result); again at 01:59 in `run.sh`'s run, pasted in `work-packages/WP33-U5-trace.md` (Checks).
- **RT-W**: `roundtrip/compare_worker.py`, the same ten calls through the node, each write acted on by the actuator worker outside `FinalizeBlock` and settled by its receipt: 10 calls, 0 differ. Run of 01:56, pasted whole in `roundtrip/worker.md` (Result).
- **RT-P**: `roundtrip/tests/test_profile.py`, five tests through the node: R-5 (no gas), R-6 (blocks on traffic), R-7 (one validator), R-8 (block order is the order sent, under a count rule), F-2 (no transaction cache). In `run.sh`'s run of 01:59, 49 passed, pasted in `work-packages/WP33-U5-trace.md`. The paste is the run's total; the named tests are pasted with `-v` by K2 or E1.
- **RT-G**: `roundtrip/tests/test_gaps.py`, three tests through the node: P-4 (readings held apart by sensor, combined only by a declared fusion), L-6 (a refusal at entry takes no index and is in no block), L-7 (block time). Same run. The paste is the run's total (49 passed); K2 or E1 pastes these named tests with `-v`, and the rows resting only on RT-P or RT-G carry that caveat until then.

## The table

| Part | Contract | Provisional component | Trade or reason | Status now | Test, or the unit that will show it |
|---|---|---|---|---|---|
| S1 world model | C-P1 | Own code: `GameDeclaration` and `Action` on the standard library | `studies/world-model.md`; `WP28-decisions.md`, Thu 31 Dec 2026, 04:49 | working in part: the facts and the move's and observation's updates, run by the application over `spec/` | RT-C; the rest (authority per kind, refused-confirm status, version) E1 |
| S2 rules | C-P2 | Own code (A): position as stage, step and status; each guard a named condition | `studies/rules.md`; 04:49 | working in part: the quota guard refuses and admits as the base does (calls 7 and 9) | RT-C; lifecycle and AICC blocks E1 |
| S3 metrics | C-P3 | Own code (M1): metrics with ranges, their check, the estimate and C-P3.5's rules | `studies/metrics.md`; 04:49 | missing: `overcatch` is computed on each call but not compared | E1 |
| S4 roles | C-P5, C-B4 | Own code (A1): role membership of (role, action, stage); authority with three replies | `studies/roles.md`; 04:49 | missing: the fishery declares no roles | E1 |
| S5 ledger | C-P4, C-B3 | Own code (A): `Envelope`, `canonical`, `entry`, `intact`, `check_chain` | `studies/ledger.md`; 04:49 | missing: the fishery's ledger slot is empty | E4 |
| S6 playbooks | C-P6 | Own code: plays as values of the declaration, returned with the rows they meet | `studies/playbooks.md`; 04:49 | missing | E2 |
| S7 coupling slot | C-K7 | Own code (A): couplings as callables over declared facts and schemas | `studies/coupling-slot.md`; 04:49 | missing | E2 |
| S8 sensor | C-B1 (reads) | Own code: `Read` and the sensor's form, time as ISO 8601 with an offset | `studies/sensor.md`; 04:49 | working in part: the gauges' readings reach the checks through the node; readings held apart by sensor | RT-C (gauges column); RT-G (P-4); the rest E3 |
| S9 actuator | C-B1 (writes), C-B5 | Own code (B): the write conditional on tokens, identity spent per actor and case, the receipt a typed input, `HeldState` behind a store | `studies/actuator.md`; 04:49 | working in part: the stale test (call 5), the spent identity's repeat (call 10), receipts settling queued moves | RT-C; RT-W; the store behind its interface E3 |
| S10 oracle | C-B2 | Own code (A): C-B2's interface, checks by hand, the call's bound in own code | `studies/oracle.md`; 04:49 | missing | E2 (the estimate); E3 (the execute job and its bound) |
| S11 logs | C-P4, C-B3 | Own code (A): `call_line`, one ASCII line to a `sink` the caller gives | `studies/logs.md`; 04:49 | missing | E4 |
| S12 MCP and command-line adapter | C-B5 | D: the `mcp` SDK behind a one-file seam, Click for the command line, pinned by `uv run --with` | `studies/mcp-cli-adapter.md`; 04:49; default 6 | missing | E5 |
| S13 image | C-B5 (C-B5.23) | A: byoo's own two-stage Containerfile, from uv's published pattern | `studies/image.md`; 04:49 | missing; at the close stand-in, written and checked, not built (default 5) | E5 (R-3's static check) |
| The engine slot: the null filling | C-P4's null (`notes/mission-3/design/sequencing.md`, section 6) | The base alone: `spec/` in one process, each request its own batch in arrival order, each write atomic with its reply | his ruling of 12:13; `WP28-decisions.md`, 12:14 | working: on the dock gate, a write replies at once with its result, not queued; requests resolve in arrival order; no module of the engine filling is loaded | `tests/closure/test_null_filling.py` (3 passed, 12:18, pasted in `work-packages/WP28-G8-trace.md`) |
| The engine slot: the sequencing filling | C-P4's machinery, C-B5.28 to C-B5.37 | CometBFT v0.38.17 with ABCI++, one validator on 127.0.0.1, a Python application over `spec/`; WP33's bindings and application, imported | for a game that declares sequencing (12:13; W-1 applies only to such games); WP32's call, which read it for every game (`notes/mission-3/research/reuse/recommendation.md`, now the earlier record; `WP32-decisions.md`, Thu 31 Dec 2026, 20:39); the release, `WP33-decisions.md`, Fri 01 Jan 2027, 00:36 | working | RT-C; RT-P; `roundtrip/tests/test_smoke.py` (38 passed, 01:32) |
| The evidence-grade profile (PC3) | C-B3 | The chain and its check (S5); the Merkle tree, signed head and trusted time named, not built; Tessera or immudb named for later | `notes/mission-3/design/whole-design-review.md`, section 2, PC3; default 4 | missing; at the close stand-in for its named parts (default 4) | E4 (the chain, its check and export through the node) |
| C-P1 world model | C-P1 | S1's | S1 | working in part: C-P1.9's move and observation updates; readings held apart by sensor, on a test-only world model (C-P1.9) | RT-C; RT-G (P-4); the rest E1 |
| C-P2 rules | C-P2 | S2's | S2 | working in part: C-P2.5's guard refusing (under quota) | RT-C; the rest E1 |
| Fourth-form rules (C-P3.5, C-B5.35, C-P4.13) | C-P3, C-B5, C-P4 | WP35-M6's judgment again in `FinalizeBlock`, on its own application over WP33's bindings (`notes/mission-3/research/mitigations/proofs/fourth_app.py`) | `notes/mission-3/research/mitigations/fourth-form.md`; his ruling of 17:16 (4) standing; H15 for the null's coverage | stand-in: no `spec/` form (G-N2); on the engine, M6's proof 6 of 6; the side-by-side with `spec/` cannot run until phase 4 builds the fourth form, C-P4.13's batch's state and C-B5.35's actuation (a change to `spec/` is his (WP35's and WP36's non-goals: proposed text for his review), built in phase 4) | `mitigations/proofs/fourth_test.py`; WP35-C4 |
| Several rules per action (C-K4.3) | C-K4, C-P3 | Own code in the engine's application: every rule bound to an action evaluated, the move admitted only if each holds, each broken rule named | C-K4.3 (revision 0.3 to 0.4, his ruling of Thu 31 Dec 2026, 09:51, 7.1); `spec/`'s `Action.rule` holds one rule (WP35-C4) | missing; at the close stand-in: no `spec/` form (C-K4.3); the `spec/` side in the packet's phase 4 inputs (his; a `spec/` change is proposed text for his review) | E1 (`work-packages/briefs/wp36-e1-brief.txt`, item 1) |
| Replay through the actuator worker (C-B5.16, C-P4.6, C-B5.35) | C-B5, C-P4 | (g), the working default: each reading attached to its request's item in `PrepareProposal` and read in `FinalizeBlock`, the sensor cursor in the game's state, the system of record out of the app hash | WP35-C6's finding (F-13), in two layers: WP33's app hash covered the world the worker writes outside the blocks, and an observation read the live world. WP35-M7b's trade, re-traded by M7e with (g) added; (g) leads (e) 4.30 to 4.25, both in the packet side by side, a default he may overturn (the ACE) | working: through the worker, the tender 5 calls and the fishery 10, 0 differ; a replay of the stored blocks rebuilds results, ledger, app hash and cursor, with every read served from an attachment (WP35-M7f). If he takes (e), the row reruns on it | WP35-M7f (`mitigations/proofs/replay_g_test.py`, 5 passed); C8 carries the cursor's unread part and the cannot-say path |
| C-P3 metric vector | C-P3 | S3's | S3 | missing | E1 |
| C-P4 ledger slot | C-P4 | S5's and S11's; its ordering rules held by the engine | S5, S11, the engine | working in part: C-P4.10's order, one request a block under the null; a count rule capping a block (C-P4.8) | RT-C (block and sequence index); RT-P (R-6, R-8); the rest E4 |
| C-P5 roles slot | C-P5 | S4's | S4 | missing | E1 |
| C-P6 playbook slot | C-P6 | S6's | S6 | missing | E2 |
| C-K1 role and process | C-K1 | S2's and S4's, joined | its studies (design README, Contracts) | missing | E1 |
| C-K2 process and domain | C-K2 | S1's and S2's, joined | its studies | missing: the quota guard reads the gauges through a condition, but no test names C-K2's clauses | E1 |
| C-K3 domain and metric | C-K3 | S1's and S3's, joined | its studies | missing | E1 |
| C-K4 process and metric | C-K4 | S2's and S3's, joined | its studies | missing | E2 |
| C-K5 process and ledger | C-K5 | S2's and S5's, joined | its studies | missing | E4 |
| C-K6 domain and ledger | C-K6 | S1's and S5's, joined | its studies | missing | E4 |
| C-K7 coupling slot | C-K7 | S7's | S7 | missing | E2 |
| C-B1 domain adapter | C-B1 | `spec/`'s emulated adapter over its emulated world, in WP33's application and worker | no platform: the emulated binding stands in (default 3) | stand-in in part: the actuation with C-B1.15's fields and its receipt, acted on by the worker | RT-W; sensors and the platforms' adapters E3 |
| C-B2 oracle | C-B2 | S10's | S10 | missing | E2; E3 |
| C-B3 ledger and event schema | C-B3 | S5's and S11's | S5, S11; WP35-C7c (`coverage/matrix-c7c.md`, `tests/test_c7c.py`) | working in part: C-B3.8's chain of no case, where a refusal at entry is recorded as the game's ledger slot says, linked from the pipeline's own head, with the head in the app hash, through the node; the rest of the ledger, its schema and the logs missing | E4 |
| C-B4 identity and role authority | C-B4 | S4's authority interface; today the fishery's authority verifies every credential | S4; WP35-C7b (`coverage/matrix-c7b.md`, `tests/test_c7b.py`) | working in part: credentials stop at entry and CheckTx refuses a request carrying one (C-B4.4), and the actor and roles reach the node under entry's tag, checked before commit, with a forged one refused through the node (C-B5.2). The authority is still the fishery's, verifying every credential; at the close a stand-in, an emulated authority that issues and checks role grants, since no credential may be used (`WP36-decisions.md`, 02:39) | E1 |
| C-B5 adapter and action contract | C-B5 | S9's, S12's and S13's, over the engine | S9, S12, S13, the engine | working in part: C-B5.25's move states; C-B5.26's repeat; C-B5.27 and C-B5.34's receipts; C-B5.29's refusal at entry; C-B5.33's indices | RT-C; RT-W; RT-G (L-6); the operations and listing E1 and E5, C-B5.30's bound E3 |
| Slack hookup | C-B1 | WP34's leading call once it exists (none yet); until then own code, the smallest adapter that meets C-B1, against an emulated Slack shaped by its documented calls | default 2; default 3; WP34 (`notes/mission-3/research/hookup-layer/README.md`, the method only) | missing; at the close stand-in for the platform, working for byoo's side (default 3) | E3 |
| GitHub hookup | C-B1 | As Slack's, against an emulated GitHub | as Slack's | missing; at the close as Slack's | E3 |
| Google Drive hookup | C-B1 | As Slack's, against an emulated Google Drive | as Slack's | missing; at the close as Slack's | E3 |
| Reporting, triage and escalation (T2) | C-P2, C-P5, C-K1, C-B1, C-B3.2, C-B3.8 | A report case in the extended fishery: its stages and grants; escalation by actuation through an emulated channel; a test-side reader for an exit that lasts | `trades/t2-incident-reporting.md` (G-1 B, G-2 A, G-3 B); respond, recover and learn to WP37 | missing; at the close stand-in in three parts: the provenance *reported* if he rules it in (the packet's H18), the persistence rule (phase 5's template game, R-19) and the platform behind the channel (default 3), with byoo's side working | E3 |

Counts now, of 41 rows: working 3; working in part 10; stand-in in part 1; stand-in 1; missing 26. Of the missing, five read stand-in at the close by default (S13, PC3, and the three hookups' platform side); C-B4, working in part, reads stand-in at the close by the common brief's bound; and one by the ACE's call on C-K4.3 (several rules per action, E1).

## The gaps the table shows now

1. No roles, authority, listing or identification beyond the fishery's trivial authority (C-P5, C-K1, C-B4, S4; S4 F3, `Roles` has no list): E1.
2. Metrics and their ranges not compared through the node (C-P3, C-K3, S3; S3's note, no version on `Metrics`): E1.
3. Lifecycle and AICC blocks, start actions and their assembly refusals are not in `spec/` (S2 F2 (c); C-P2.1, C-P2.2, C-P2.10): E1, the expected outcome stated from the contract (R-4).
4. Kinds with authority, refused-confirm status, derived kinds and the version lag C-P1 in `spec/` (S1 F2): E1, from the contract.
5. Identity-less identical calls sent while the first waits become one move (G-T2, with F-2; C-B5.26): E1, taking WP35's M1.
6. Couplings, the estimate through the oracle, playbooks (C-K4, C-K7, C-P6, C-B2; S6, S7, S10; S10 F2 and F3, the oracle in `spec/` lags C-B2): E2.
7. The fourth rule form is not built in `spec/`, so the re-judgment under a count rule has no base to compare with (F-8, N-3; C-B5.35): E2, taking WP35's M6, from the contract.
8. The potentials' executable form (PC2: two strict expected failures in `tests/contract_examples/test_contract_potentials.py`): E2, from the contract.
9. Block time does not serve the execute job's bound, per-actor waits or batches closed by time (F-7, L-7; C-B2.6, C-P4.11, C-P4.8): E3 and E4, on WP35's M5 clock item once merged, else stand-in rows citing M5's page.
10. The three platforms' hookups and the sensors' adapters (C-B1, S8), and S9's store behind its interface: E3; a D-4 page if WP34's accepted call differs from its leading one.
11. Under late resolution the worker tests the tokens only, not the case's position (`roundtrip/worker.md`, its F-5; C-B5.14): E3, taking WP35's M2.
12. `spec/` keys a move with no identity by $n$ where C-B1.15 keys it by sequence index, and a receipt settles in a block of its own where the null would batch it (`worker.md`, its F-6 and F-7; C-B5.31): E3, taking M2.
13. A fusion has no form in `spec/` (F-5, P-4; C-P1.9): E3, taking WP35's M4.
14. The envelope, chain, check, export, logs and the ledger's rules: the fishery's ledger slot is empty (C-P4's rest, C-B3, C-K5, C-K6; S5, S11): E4.
15. A refusal at entry links a chain that a replay of the blocks does not rebuild (F-6, L-6; C-B3.8): E4, taking WP35's M3.
16. PC3's Merkle tree, signed head and trusted time need a new dependency or binary: E4, stand-in by default 4, or a T page if one needs neither.
17. The five operations over MCP and the command line (C-B5.1 to C-B5.5, C-B5.19 to C-B5.22; S12): E5.
18. The image (C-B5.23; S13): E5, the static check.
19. The engine's release lags its line's security patches, and newer releases ship no binary (F-1): WP35's M1; the row stays on v0.38.17, since a new binary is his (R-15).
20. C-B4 can only be a stand-in while no credential may be used: at the close a stand-in, an emulated authority that issues and checks role grants, built by E1 (`WP36-decisions.md`, 02:39).
21. At the pinned release a batch held open makes an empty block every round, evidence on PC1's blocks on traffic and L-5 (`WP35-decisions.md`, 02:32): with the ACE through WP35's M1 (02:22, item 2).

## How the table closes

Each E unit changes only its rows: a row turns working when a named test of the extended fishery passes through the node and its output is pasted, and a stand-in row keeps its reason, what the real component needs and the test it passes. A T page changes a row's component only through its trade, and a flipped trade is marked for the packet. K2 closes the table when no row reads missing or in part, runs the one command, and pastes its output in `fishery/README.md`.

## E1a: the extended fishery's declaration, not yet run

Unit E1a (`work-packages/briefs/wp36-e1a-brief.txt`; trace `work-packages/WP36-E1a-trace.md`) wrote the declaration that E1b applies through the node: `fishery/declaration.py` (three cases, four gauges, six actors, three roles and their grants, two metrics, four rules and their binding), with in-process tests in `fishery/tests/test_declaration.py`, each named by its clause (C-K1, C-K2, C-K3, C-P3, C-P5, C-K4.3). No row above changes: a test in process is no run through the node, so E1's rows stay as they read until E1b runs them.

What `spec/`'s forms cannot hold is held beside the declaration, each naming its gap: the list of roles (S4 F3); the metric vector's version (S3's note); several rules per action, their universal or contextual binding and the fourth form (C-K4.3, C-P3.5; the rows above). One gap is new (E1a-G1): `spec/`'s estimate builds its as-if belief from an action's parameter-declared values only (`spec/logical/oracles.py::questions_for`), so a move whose writes come from its move update, as the fishery's harvest does, is estimated with no change: elementwise and directional rules admit it, and a fourth-form rule refuses it (a zero change, C-P3.5). The clause is C-K3.6. It reopens G-3, the recorded reading that the as-if belief takes the declared write values (`notes/mission-2/functional/spec.md`, lines 244 and 913; `notes/mission-2/architecture/math-spec.md`, line 653), under 02:22 (2). The declaration's `after` applies the move update (C-P1.9) for E1b; the gap goes to the PM for a T page (02:22). A second is new (E1a-G2): `spec/` assembles a condition over an undeclared kind, a role or nothing (C-K2.1, C-K2.3), a metric over an undeclared kind (C-K3.3), two metrics of one name (C-P3.3) and a weighting of the wrong length (C-P3.5), so the declaration meets those clauses with no refusal behind them; a test pins each plant.

WP36-T1 traded the three gaps (`trades/`): `g3-as-if-update.md` reopens G-3 and flips it, with proposed text for C-K3.6 for his review (the packet's H17), and WP36-E2 shows the update's estimate on the engine's application; `e1a-g2-unchecked-declarations.md` puts the checks in `spec/`'s assembly at phase 4; `e1a-g3-metric-inputs.md` finds a gap, a metric reading the fused fact through M4's fusion, a phase 4 item.

WP36-T2 traded incident reporting (`trades/t2-incident-reporting.md`; trace `work-packages/WP36-T2-trace.md`), narrowed to detect, report, and triage and escalate; respond, recover and learn are mapped and go to WP37. Its picks reuse existing slots: an exit that lasts is watched by the rig with a persistence rule in phase 5's template game (G-1 B); a participant's report is a declared `report` action that starts a case (G-2 A, a close call); triage is a stage granted to a role, and escalation an actuation through a hookup with a receipt (G-3 B). Filing the report as *reported* widens C-B3.2's meaning and marks C-P2's action, so it is his (the packet's H18); the word *incident* is proposed for the glossary (H19). The row above is shown in E3.
