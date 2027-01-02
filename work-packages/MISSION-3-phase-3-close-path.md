# Mission 3, phase 3: the path to its close

| | |
|---|---|
| **Status** | The ACE's working plan, written Fri 01 Jan 2027 at the chief engineer's request to pull the phase's discussions and research into one path. It triages; it adds no scope. Calls stay in the decisions files. |
| **The gate** | `MISSION-3.md`, phase 3: his review of each contract change (R-15), then the ACE accepts the design (WP28's definition of done: good enough met, no open item, the acceptance recorded). Phase 4, the base, follows; **M7** is his merge at phase 4's end. |
| **State at writing** | Gate pm15-18 running, with every unit in it built and reviewed. Units left: 21 at the ACE's 10:16 burn-down, seven of them in that gate. CI on `dev` green at the last completed run. |

## 1. The path

Each step needs the ones above it, except step 5, which can run now.

| # | Step | Package | What it is | Waits on |
|---|---|---|---|---|
| 1 | Gate pm15-18 | WP35, WP37 | The frozen expiry chain (C7d to C7h, C7e) and WP37's trades and synthesis (A2, B2, S), merged after the full checks and CI | running |
| 2 | Coverage closed | WP35 | C8; the coverage gate; S (the summary) merged; WP35 accepted | step 1 |
| 3 | The closure's fishery | WP36 | E1b, then E2 to E5 and K2: the extended fishery running every part end to end through the engine; the remaining T units; WP36 accepted | step 2 |
| 4 | Response paths shown | WP37 | F1 and F2: one scenario per need on the extended fishery (F1 after E2); WP37 accepted | steps 2 and 3 (E1b, E2) |
| 5 | **His review of the packet** | WP28 | `notes/mission-3/design/whole-design-review.md`: A1, A3, H1 to H20, V1 to V13 for sight, the reopened records. H1 to H19 are on `dev`; H20 joins when gate pm15-18 merges | nothing; open now |
| 6 | Contract text | WP28 | If his answers change any contract (A3 (b), any of H1 to H20), one small text package for his review under R-15 | step 5 |
| 7 | The design accepted | WP28 | WP28's open fixes (G-1 studies re-read at the head, G-2 the engine's study in the index, G-4 stale cells; G-3 after his review), its acceptance review rerun, the ACE's acceptance: phase 3 closes | steps 2 to 6 |

**The longest chain is 1 → 2 → 3 → 4 → 7.** Step 5 is the one step only he can take; done in parallel, it takes his review off the critical path.

## 2. Triage of the phase's threads

### 2.1 On the path, already in scope

| Thread | Where it landed | Step |
|---|---|---|
| Incident reporting | WP36-T2 merged in pm15-17: report, triage as a stage, escalation through a hookup with a receipt | 3 (carried into E3) |
| Response paths (needs N1 to N11) | WP37's synthesis: nine needs met as built plus a named guide for governance, the designer or the custodian; N2 by one band coupling; only N10's ledger-down part needs a base change (C-B5.18's binding option, the packet's H20). The synthesis is on the gate branch until pm15-18 merges | 1, 4 |
| *Organisation* in the glossary | His ruling, wording tunable to its neighbours; one small unit applies it with its test | before 7 (small; not on the longest chain) |
| The engine's hardening (expiry, identity, crashes to rejections) | WP35's C7 chain, frozen at C7h and C7e; observations out of bound in `WP35-findings.md`, traded at S | 1, 2 |

### 2.2 For him, in the packet or beside it

| Item | What he decides |
|---|---|
| A1, A3 | Adopting the engine; when the contracts take W-1 |
| H1 to H17 | Contract meanings raised by the studies and the round trip (ledger evidence, time, fusion, identity, writes, measures, rules) |
| H18, H19 | A participant's report filed as *reported*; the word *incident* (WP36-T2) |
| H20 | Whether a binding may require a known ledger append before a write (WP37, N10) |
| V1 to V13 | Revisable defaults, for sight only |
| Beside the packet | The MISSION-3 phase 3 amendment (as text); a Go toolchain, needed only if the engine's pin is to move past v0.38.17; the private-names options |

### 2.3 Background, or a later pass; not on the path

| Thread | Status |
|---|---|
| The VSM review (`notes/consultations/vsm-byoo-substrate.md`), G1 to G10 and its five questions | Research input. Most of its operational points meet WP37's picks (the adaptation loop as N8, N9 and N11 with guides; escalation as N4; the audit holder in N9's proof). Its questions on recursion, sets of games and whether viability is a design target are for a later pass, not this gate. |
| The stress review (`notes/consultations/stress-review-adaptive-layers.md`), F1 to F9 and its questions | Research input to WP37. Its findings are answered by picks or reopen conditions in the synthesis (the version boundary and a bad release by N8's drain; governance on the pair by N9's second game; game-wide reach by N5's register; the ledger outage by N10 and H20; the binary envelope by N2's band; the self-blocking recovery by N3's second gauge and handler; F8 and F9 are already in the packet or in flight). |
| His notes on world, organisation and game, and on adaptation against codification (`notes/inputs/organisation-and-adaptation.md`) | How he thinks, not requirements; they may shape the WP37 guides' wording. |
| His materials read this phase (a deck and papers) | Read for understanding only; not cited. |
| The Heilmeier stream | Separate; not part of this mission's path. |

## 3. What could lengthen the path

- A failure in gate pm15-18's full checks or CI, sent back as a fix round on the unit that caused it.
- A contract change from his review (step 6), which adds one text package before step 7.
- A new gap found in steps 2 to 4: traded under the standing rule (never deferred); a contract-meaning change in it goes to him.
