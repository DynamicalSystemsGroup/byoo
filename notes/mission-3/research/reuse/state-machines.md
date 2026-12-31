# Reuse: production and safety-critical state machines, and formal verification

| | |
|---|---|
| **Status** | WP32's D-1, family (3), unit U3 (`work-packages/WP32-scope-of-work.md`; R-1, R-2, R-3, R-7; G1). Written on Thu 31 Dec 2026 from 17:35 (`TZ=America/New_York date`). It recommends nothing: the shortlist and the call are U6's |
| **Judged against** | `notes/mission-2/architecture/contracts/` (C-B5 in `adapter.md`, C-P in `parts.md`, C-B3 in `bindings.md`), as on `dev` at 4c7f8d7e6 (C-B2 0.6, C-B3 0.8, C-B5 0.14, C-P3 0.5, C-P4 0.6), and `notes/mission-3/design/sequencing.md` (E-1 to E-12), by clause id. WP30's source files are cited by their ids (`notes/mission-3/research/sequencing/sources-ledgers.md`, `sources-blockscience.md`) and not repeated |
| **Trace** | `work-packages/WP32-U3-trace.md` |

## The family, and why it bears on byoo

The family is the tooling that industry trusts for event-driven behaviour where a wrong transition is costly: statechart engines, synchronous languages, industrial function-block runtimes and actor frameworks, and the tools that check designs before they run. It bears on byoo at three places. The decision and move state machines (C-B5.25), with a move's identity (C-B5.26), are a transition table. Admission (C-B5.6 to C-B5.14) is guarded transitions. The sequencing engine (C-B5.28 to C-B5.37, E-1 to E-12, with the ledger slot's rules C-P4.7 to C-P4.13) fixes items at instants and closes batches, which is what synchronous languages formalise. The verification tools bear on the engine's properties, not on its running.

The candidates split in two, and the split is the main finding. **Runtime candidates** would run inside the base. **Verification candidates** check a written statement of the engine, or its recorded runs, and add nothing to the base.

**Words.** Outside words are kept in their tools' senses and glossed here once. A *statechart* is a state machine with nested states, parallel regions and history (Harel's extension). *Run-to-completion* means one event is handled fully before the next is taken; SCXML calls one such handling a *macrostep*, made of *microsteps*, each taking one set of transitions. A tool's *guard* (SCXML's `cond`) is a true-or-false condition on a transition; a byoo guard is three-valued and has a strength (C-P2.5), and the two are kept apart below. A tool's *actions* are code run on a transition, not byoo's actions. A *synchronous language* reacts in discrete logical steps, each reading all its inputs at once; Esterel calls a step an *instant* and its broadcast present-or-absent values *signals*, neither in byoo's sense, so here a step is a *reaction*. A *function block* is IEC 61499's unit of event-driven code; its *execution control chart* is its state machine. A tool's *actor* (XState, Ptolemy II, QP) is a concurrent unit with its own state and mailbox, not the contracts' actor, the one who calls; an *active object* is such a unit with its own event queue. A *model checker* explores every reachable state of a written specification and returns a counterexample trace when a stated property fails; *bounded* checking stops at a depth, *inductive* checking shows a property holds at every depth. *Safety* properties say nothing bad happens; *liveness* properties say something good eventually happens; *fairness* is an assumption that an action continuously or repeatedly enabled is eventually taken. *SMT* (satisfiability modulo theories) is a solver for logic over integers and data. *Formal verification* is this checking of a design against stated properties by tool, not the glossary's *verification* of a game. *Trace validation* checks that a program's recorded runs are runs the specification allows. *Refinement* proves that a detailed design does only what an abstract one allows.

**Beyond the named list.** Searched on GitHub, PyPI, NuGet, opam and the vendors' pages, by the named candidates' neighbours: transitions (pytransitions), Stateflow, Quantum Leaps' QP, Event-B with Rodin, Quint, Hypothesis's stateful testing, Kind 2 and Heptagon for Lustre, and FizzBee. Each has an entry or a line below. Release dates are the registries' UTC dates.

## The three questions

1. **Could a statechart engine carry C-B5.25, C-B5.26 and admission's guards?** It carries C-B5.25's table and nothing more. The two machines are six states and ten rows; any engine below holds them, and SCXML's handling of an event no transition takes (ignored) is what C-B5.25 asks of the final states. C-B5.26 is not a transition: it is a memory keyed by actor, case and identity (E-9), which an engine holds only as its own data. Admission does not fit any engine's guards. A tool guard is true or false and the first enabled transition in document order wins, while C-B5.9 and C-B5.11 need true, false or cannot be determined, MUST, SHOULD and MAY with warnings, a refusal that should report every failed check in a fixed order, a stage not run named as not evaluated, and checks that commute (C-B5.8). Admission would be written as engine actions in Python, exactly as it is written now, behind a dispatch it does not need.
2. **Could a synchronous language carry the instants and batches?** As a reading, closely; as a runtime, no. A closed batch reads as one reaction: its items are fixed together, and under C-P4.13's batch's state every request's checks read the state the signals left, the synchronous snapshot, as cadCAD's substep is (B6). The reading stops at actuation. Admitted moves are actuated one by one in sequence order under the stale test (C-B5.35), which catches at run time the write conflicts a synchronous compiler rules out before running. Under a fourth-form rule's switches, on unless declared off (C-P3.5), *judge again* decides a move with nothing to write against the earlier moves' state, and *wait* holds a move until earlier receipts clear, possibly across later batches, up to C-P4.11's bound (C-B5.35, C-B5.37, C-B3.8). The reading is exact only with both switches off. The null filling is sequential composition inside one reaction, which Esterel expresses directly. C-B5.32's signals-first order resembles Esterel's rule that every emitter of a signal runs before its testers in an instant; Esterel derives that order from what each statement reads, where C-B5.32 imposes it by kind, whatever a request reads. Two things do not fit. Synchronous tools hold fixed, bounded memory, while the pool, the unsettled moves, and the spent identities with the execute answers held under them grow with play (C-B5.16, C-B5.30, C-B5.34, C-P4.12). And their clock is logical: the two instants of C-B5.28 and a close by the base's clock or by source time with a grace (C-B5.31, C-P4.8) are environment inputs the language does not supply. None of them has a Python runtime.
3. **Could TLA+ or P verify E-1 to E-12 as a check?** Yes, and this is the family's strongest fit. Most of the engine's claims are safety properties that a model checker states directly: indices only grow and never repeat (E-6, C-B5.33); a refusal at entry takes no index and spends no identity (E-2, C-B5.29); a repeat actuates nothing (E-9, C-B5.26); stale is reached only from queued and final states meet every event unchanged (C-B5.25); every signal of a batch precedes every request (E-5, C-B5.32); a restart that loses the pool loses no fixed event (E-3, C-B5.30); an execute's answer is read only by its move's actor under the identity, within its span (C-B5.5, C-B5.34, C-B5.36); each entry links to the one before in its chain (C-B3.8). The rest need more: closing a batch on the clock when nothing arrives, a held request's expiry (C-B5.31, C-B5.30), and a move held by *wait* until its bound (C-B5.35), are liveness or timed properties, which TLC and P check under fairness, and Apalache only on bounded runs with fairness written by hand; that the order reads no payload, actor or role (C-B5.32) compares two runs, which a specification states by running two copies side by side; C-B5.35's composed bound, under each of the four switch settings (C-P3.5), needs arithmetic, integers in TLC, symbolic in Apalache. Trace validation (TLA+) and PObserve (P) then check the base's recorded runs against the same specification, so the check reaches the Python code without becoming part of it.

## Summary

Runtime candidates:

| Candidate | Fit | Licence | Live | Python reach |
|---|---|---|---|---|
| W3C SCXML | a part: C-B5.25 as a document | W3C Recommendation | 1 Sep 2015; stable | through engines |
| python-statemachine | a part: C-B5.25 | MIT | 3.2.3, 29 Dec 2026 | native |
| Sismic | a part: C-B5.25, with run-time contracts | LGPL-3.0-only | 1.7.0, 11 Dec 2026 | native |
| transitions | a part: C-B5.25 | MIT | 0.9.3, 2 Jul 2025 | native |
| XState | a part: C-B5.25 | MIT | 5.33.5, 6 Dec 2026 | none |
| QP (Quantum Leaps) | a part: C-B5.25 | GPL-3.0-or-later or commercial | 8.1.7, 9 Dec 2026 | none found |
| IEC 61499, Eclipse 4diac | no fit | EPL-2.0 (4diac) | 3.4.0, 8 Dec 2026 | none found |
| Ptolemy II | no fit as runtime; a reading of batches | UC permissive | 11.0.1, 18 Jun 2018 | none found |
| Lustre (Verimag, Heptagon) | a reading of batches | binary (V4); GPL-3.0 (Heptagon) | V4 kept alive only | none |
| SCADE | a reading of batches | commercial | current product | client only |
| Esterel | a reading of batches | various; no live open toolchain | no live release found | none |

Verification candidates:

| Candidate | Fit | Licence | Live | Python reach |
|---|---|---|---|---|
| TLA+ with TLC | a check of E-1 to E-12, C-B5.25, C-B5.26 | MIT | 1.8.0, 31 Dec 2026 | none (traces read) |
| Apalache | the same, symbolic; liveness on bounded runs | Apache-2.0 | 0.63.0, 10 Nov 2026 | client only |
| Quint | the same, with tests against the code | Apache-2.0 | 0.35.1, 23 Dec 2026 | client only |
| P | the same, with log checking | MIT | 3.1.0, 3 Jun 2026 | none |
| Hypothesis stateful testing | a check run against the base itself | MPL-2.0 | 6.179.0, 25 Dec 2026 | native |
| Event-B with Rodin | refinement of the engine | not stated on pages read | Rodin 3.10, 2 Jul 2026 | none |
| Kind 2 | a check of a bounded Lustre reading | Apache-2.0 | 4.0.0, 11 Dec 2026 | none |

## W3C SCXML

- **What it is.** The W3C standard for statecharts in XML, with an interpretation algorithm: internal and external event queues, the internal one drained first; run-to-completion macrosteps of microsteps; guarded transitions (`cond`); delayed `<send>`; the null, ECMAScript and XPath data models, others left to platforms.
- **Fit.** Carries a part, the decision and move machines (C-B5.25), as a portable document. No fit to admission: `cond` is two-valued and the first enabled transition wins, against C-B5.9 and C-B5.11. No fit to sequencing: the external queue is first in, first out, with no batch, no close criterion and no signals-first order (C-B5.31, C-B5.32). No fit to the ledger. The macrostep matches one request resolved at each index (C-B5.35) and a receipt settled before the next move (C-B5.27), with C-P3.5's *wait* off; under *wait* a move's resolution and its reply span later receipts (C-B5.35, C-B5.37).
- **Meets as they stand.** C-B5.25 (an unmatched event is ignored, so applied and stale meet every event unchanged); C-B5.27 in part.
- **Would change.** None, used for C-B5.25 alone. Carrying sequencing would put arrival order in place of C-B5.32's signals-first order and C-P4.10's precedence: a contract's meaning (his direction, `WP28-decisions.md`, 31 Dec 2026, 08:04; `WP30-decisions.md`, 09:41 (2), a low-level call).
- **Licence.** A W3C Recommendation, open to implement.
- **Maturity and liveness.** Recommendation of 1 Sep 2015, with errata; no later version. Implementations below.
- **Python reach.** Through engines: python-statemachine loads SCXML; PyPI's pyscxml stopped at 0.8.3 in Jan 2012.
- **Sources.** <https://www.w3.org/TR/scxml/> (read 2026-12-31); <https://pypi.org/project/pyscxml/> (read 2026-12-31).

## python-statemachine

- **What it is.** A Python library of state machines and, since 3.0, statecharts: compound, parallel and history states, `cond` and `unless` guards, eventless and delayed transitions, internal and external queues under SCXML's run-to-completion processing, async callbacks, and loading from SCXML, JSON and YAML (3.2.0).
- **Fit.** Carries a part, C-B5.25: each move one `StateChart` instance, its rows the table's. `allow_event_without_transition` is true by default, as C-B5.25's final states need. C-B5.26's identity stays a keyed memory outside the engine. No fit to admission (two-valued guards, as SCXML) or to sequencing (one queue in send order, under a lock). The default `catch_errors_as_events` makes a callback's exception an event; set false, it lets a code failure keep its own type (C-B5.20, C-K7.5).
- **Meets as they stand.** C-B5.25; C-B5.11's "a refused decision has no move" (no instance is made).
- **Would change.** None of the contracts. Holding a move as an engine instance is a reading of C-B5.16's "how it is held is phase 3's", not a revision.
- **Licence.** MIT.
- **Maturity and liveness.** 3.2.3 of 29 Dec 2026; 3.0.0 of 24 Feb 2026 added statecharts, with the W3C SCXML test cases in its suite; 3.2.0 of 17 Jun 2026 fixed CVE-2026-47103, code run by `eval` when loading an untrusted SCXML file. About 1,350 GitHub stars; Django binding shipped; no production users named.
- **Python reach.** Native.
- **Sources.** <https://github.com/fgmacedo/python-statemachine> (read 2026-12-31); <https://python-statemachine.readthedocs.io/en/latest/processing_model.html> (read 2026-12-31); <https://github.com/fgmacedo/python-statemachine/blob/main/docs/releases/3.0.0.md> and `3.2.0.md`, `docs/behaviour.md` (read 2026-12-31); <https://pypi.org/project/python-statemachine/> (read 2026-12-31).

## Sismic

- **What it is.** A Python statechart interpreter on SCXML's semantics with stated exceptions, written in YAML, with contracts (preconditions, postconditions, invariants) on states and transitions, property statecharts monitored at run time, a clock that runs real or simulated time, and steps for behaviour-driven tests.
- **Fit.** Carries a part, C-B5.25, and offers what the others lack: its contracts and property statecharts could watch C-B5.25's invariants (stale only from queued; final states unchanged) while the base runs. Its simulated clock suits tests of C-B5.31's close by time. No fit to admission (two-valued guards) or to batches.
- **Meets as they stand.** C-B5.25; C-B5.31's test form, through the clock, in tests only.
- **Would change.** None of the contracts.
- **Licence.** LGPL-3.0-only, usable from byoo's Apache-2.0 code as a library.
- **Maturity and liveness.** 1.7.0 of 11 Dec 2026, which changed when sent events are dispatched (within the macrostep), a semantic change in a minor release; unreleased work in Dec 2026. About 175 stars; a small project; no production users named on the pages read.
- **Python reach.** Native.
- **Sources.** <https://sismic.readthedocs.io/en/latest/> (read 2026-12-31); <https://github.com/AlexandreDecan/sismic/blob/master/CHANGELOG.rst> (read 2026-12-31); <https://pypi.org/project/sismic/> (read 2026-12-31).

## transitions

- **What it is.** A light Python state machine library bound to plain objects, with conditions, callbacks, nested and parallel states, async and locked variants, a queued mode in which a transition finishes before the next trigger, and diagrams.
- **Fit.** Carries a part, C-B5.25. It states no processing order beyond the queued option, so C-B5.27's order (a receipt settled before the next move) rests on the caller. No fit to admission or sequencing.
- **Meets as they stand.** C-B5.25, with `queued=True`.
- **Would change.** None of the contracts.
- **Licence.** MIT.
- **Maturity and liveness.** 0.9.3 of 2 Jul 2025, last push Sep 2025, no 2026 release; about 6,600 stars.
- **Python reach.** Native.
- **Sources.** <https://github.com/pytransitions/transitions> (read 2026-12-31); <https://pypi.org/project/transitions/> (read 2026-12-31).

## XState

- **What it is.** A JavaScript and TypeScript library of statecharts and actors, inspired by SCXML, with inspection, graph traversal for tests, and persistence: an actor's snapshot is saved and restored, or its root events are saved and replayed.
- **Fit.** Carries a part, C-B5.25, in another language. Its replay of saved events to restore an actor is a pattern for C-B5.16's open point (a position re-established from what the rig holds), not a library byoo can use.
- **Meets as they stand.** C-B5.25.
- **Would change.** No contract; byoo's tooling is Python (`AGENTS.md`).
- **Licence.** MIT.
- **Maturity and liveness.** xstate 5.33.5 of 6 Dec 2026; pushes on 31 Dec 2026; about 30,700 stars; no users named on the pages read.
- **Python reach.** None.
- **Sources.** <https://stately.ai/docs/xstate>, <https://stately.ai/docs/persistence> (read 2026-12-31); <https://github.com/statelyai/xstate> (read 2026-12-31).

## QP (Quantum Leaps)

- **What it is.** Real-time event frameworks in C and C++ for embedded devices: active objects with hierarchical state machines, run to completion, events posted first in first out or last in first out, publish and subscribe, deferral and time events; SafeQP editions with certification kits for IEC 61508 SIL 3, IEC 62304 Class C and ISO 26262 ASIL D; QM, a graphical tool; QP/Spy tracing and QUTest.
- **Fit.** Carries a part, C-B5.25, as an active object per case would. Its event queue is per object and unbatched, so no fit to sequencing; no fit to admission.
- **Meets as they stand.** C-B5.25.
- **Would change.** No contract; a C runtime departs from byoo's tooling (`AGENTS.md`).
- **Licence.** GPL-3.0-or-later or commercial; the GPL is not one byoo's Apache-2.0 code can link under without changing its own terms.
- **Maturity and liveness.** QP/C and QP/C++ 8.1.7 of 9 Dec 2026; certified editions sold; no users named on the page read.
- **Python reach.** None found.
- **Sources.** <https://www.state-machine.com/products/qp/> (read 2026-12-31); <https://github.com/QuantumLeaps/qpc> (read 2026-12-31).

## IEC 61499 and Eclipse 4diac

- **What it is.** The IEC standard (2005; edition 2, 2012) for distributed industrial automation in event-driven function blocks, each basic block's behaviour an execution control chart; Eclipse 4diac is its open toolchain, with the 4diac IDE and the FORTE runtime.
- **Fit.** No fit. An execution control chart could hold C-B5.25, but the standard's unit is a device's function block wired by events, not a base admitting players' moves; it has no admission and no batches.
- **Meets as they stand.** None as a runtime; an execution control chart could hold C-B5.25.
- **Would change.** None: no fit.
- **Licence.** EPL-2.0 (4diac).
- **Maturity and liveness.** 4diac IDE and FORTE 3.4.0 of 7 and 8 Dec 2026; pushes in late Dec 2026.
- **Python reach.** None found.
- **Sources.** <https://en.wikipedia.org/wiki/IEC_61499> (read 2026-12-31); <https://eclipse.dev/4diac/> (read 2026-12-31); <https://github.com/eclipse-4diac/4diac-forte> (read 2026-12-31).

## Ptolemy II

- **What it is.** Berkeley's Java framework for actor-oriented design, where a director gives a composition its semantics: discrete-event, synchronous-reactive, dataflow, process networks, and modal state machines nested inside them.
- **Fit.** No fit as a runtime. As a reading it shows the engine's two clocks composed: synchronous reactions (a batch) nested in discrete-event time (the base's clock and the two instants of C-B5.28). That reading supports E-4 and E-8 as written.
- **Meets as they stand.** None as a runtime.
- **Would change.** None.
- **Licence.** The University of California's permissive licence.
- **Maturity and liveness.** 11.0.1 of 18 Jun 2018; nightly builds; repository pushed Oct 2026; commits falling year on year by 2019.
- **Python reach.** None found.
- **Sources.** <https://ptolemy.berkeley.edu/ptolemyII/> (read 2026-12-31); <https://github.com/icyphy/ptII/blob/master/copyright.txt> (read 2026-12-31).

## Lustre

- **What it is.** A synchronous dataflow language (1980s, formalised 1991): a program is nodes of equations over streams, `pre` reading the previous reaction's value. Open tools: Verimag's Lustre V4 toolbox with the Lesar model checker (kept alive, no plans), Heptagon (a Lustre-like research compiler to C or Java), and Kind 2 (below, among the checks).
- **Fit.** Carries the instants and batches as a reading (question 2): a batch is a reaction, C-P4.13's two values are snapshot and sequential composition (with both of C-P3.5's switches off, question 2). No runtime fit: memory is fixed at compile time, against the growing pool and working state (C-B5.16, C-B5.30); the base's clock and source time are inputs (C-B5.28, C-B5.31); no admission.
- **Meets as they stand.** As a reading: C-B5.32, C-B5.33; C-B5.35 and C-P4.13 with both of C-P3.5's switches off.
- **Would change.** As a runtime: a fixed bound on every batch and on the working state. The first is a sizing rule fixed in the base, against C-P4.7, C-P4.8's time and source-time criteria and its null, and C-B5.30's last sentence (his direction, `WP28-decisions.md`, 31 Dec 2026, 08:04, that the ledger slot supplies block sizing: a contract's meaning). It would also bring into the rules the kind of bound `WP30-decisions.md` 09:41 (4) left to phase 4 as physical (a low-level call). The second is against C-B5.16's growth with unsettled moves, spent identities and the execute answers held under them, and the pool (his rulings, `MISSION-3-decisions.md`, 30 Dec 2026, 14:30 (4.5), and 31 Dec 2026, 15:47 (Q2 (b)): a contract's meaning).
- **Licence.** Lustre V4: public binary distribution, no licence named; Heptagon: GPL-3.0-or-later (its opam file).
- **Maturity and liveness.** V4 in basic upkeep; Heptagon 1.05.00, in opam since 18 Jun 2018, marked incompatible with OCaml 5.0 on 10 May 2024; its last opam change, of 29 May 2024, only adds hashes.
- **Python reach.** None.
- **Sources.** <https://en.wikipedia.org/wiki/Lustre_(programming_language)> (read 2026-12-31); <https://www-verimag.imag.fr/The-Lustre-Toolbox.html> (read 2026-12-31); <https://ocaml.org/p/heptagon/latest> and <https://github.com/ocaml/opam-repository/tree/master/packages/heptagon/heptagon.1.05.00> (its opam file, licence GPL-3.0-or-later, and its history; read 2026-12-31).

## SCADE

- **What it is.** The commercial environment built on a formally defined dataflow and state machine language descended from Lustre, with KCG, a code generator to C and Ada qualified for DO-178C (DO-330 TQL-1), IEC 61508 SIL 3, EN 50716 SIL 3/4 and ISO 26262 ASIL D.
- **Fit.** As Lustre: a reading of batches, no runtime fit, no admission. Its qualified generator is the strongest assurance in this family, and it targets embedded C, not a Python base.
- **Meets as they stand.** As Lustre.
- **Would change.** As Lustre (C-P4.7, C-P4.8, C-B5.30, C-B5.16), and a closed toolchain for the engine's core.
- **Licence.** Commercial (trial and sales only).
- **Maturity and liveness.** A current Synopsys and Ansys product; Lustre's page names its use in aircraft, helicopters and nuclear plants.
- **Python reach.** Client only: a Python API for customisation and rule checks.
- **Sources.** <https://ansys.synopsys.com/products/embedded-software/ansys-scade-suite> (read 2026-12-31); the Lustre sources above.

## Esterel

- **What it is.** A synchronous imperative language (Berry's team, Mines Paris and INRIA, from the early 1980s): a program runs as a sequence of logical instants, its broadcast signals present or absent in each, every writer before every reader; compilers to C and to hardware.
- **Fit.** A reading only, the closest one for C-B5.32: signals first resembles Esterel's rule that every emitter runs before its testers inside a reaction, though Esterel derives that order from what each statement reads and C-B5.32 imposes it by kind (question 2); the null filling is its sequence inside an instant. No runtime fit, as Lustre.
- **Meets as they stand.** As a reading: C-B5.32; C-B5.35 with both of C-P3.5's switches off.
- **Would change.** As Lustre (C-P4.7, C-P4.8, C-B5.30, C-B5.16).
- **Licence.** Various; the Columbia Esterel Compiler is open source.
- **Maturity and liveness.** The IEEE P1778 working group dissolved in 2011; no live open release found; its commercial line passed into SCADE's vendor.
- **Python reach.** None.
- **Sources.** <https://en.wikipedia.org/wiki/Esterel> (read 2026-12-31).

**Set aside.** *Stateflow* (MathWorks): graphical state machines inside Simulink and MATLAB, generating C, C++, HDL and Structured Text; proprietary and MATLAB-hosted, with no Python named on its page, so no runtime fit beyond C-B5.25's table (<https://www.mathworks.com/products/stateflow.html>, read 2026-12-31). *FizzBee*: a young specification language with Python-like syntax and its own model checker (Apache-2.0, 0.6.2 of 27 Dec 2026, about 400 stars); it overlaps Quint and P with less behind it, a candidate to watch (<https://github.com/fizzbee-io/fizzbee>, read 2026-12-31).

## TLA+ with TLC

- **What it is.** Lamport's specification language over states and actions, with TLC, an explicit-state model checker that checks invariants and temporal properties under fairness, and randomly samples behaviours. Trace validation (Cirstea, Kuppe, Loillier and Merz, 2024) has TLC check a program's recorded traces against the specification.
- **Fit.** A check, not a runtime (question 3): carries the verification of E-1 to E-12, C-B5.25, C-B5.26 and C-P4.7 to C-P4.13. A specification of the engine, small enough for TLC (two actors, two cases, three items per batch), checks each declaration of the ledger slot as a constant. Trace validation then checks the base's test runs or its ledger entries (C-B3) against it.
- **Meets as they stand.** Every contract: a check reads them and changes none.
- **Would change.** None. Writing the specification would surface any claim the contracts state loosely, which is its value.
- **Licence.** MIT.
- **Maturity and liveness.** 1.8.0, "The Clarke release", of 31 Dec 2026 (TLC's random runs, a REPL; the Toolbox no longer maintained, the VS Code extension preferred); 1.7.4 of Aug 2024 before it. Used at AWS since 2011, in Azure Cosmos DB, Intel, Dropbox, Elasticsearch and Kafka work; the trace validation paper reports discrepancies found between specification and code in every program it was applied to.
- **Python reach.** None: a Java tool. Traces are written by the base as JSON and read by the check.
- **Sources.** <https://github.com/tlaplus/tlaplus/releases/tag/v1.8.0> (read 2026-12-31); <https://lamport.azurewebsites.net/tla/industrial-use.html> (read 2026-12-31); <https://arxiv.org/abs/2404.16075> (abstract, v2 of 17 Sep 2024, read 2026-12-31).

## Apalache

- **What it is.** A symbolic model checker for TLA+ that translates a specification into SMT constraints for Z3: bounded checking to a depth, inductive checking at every depth, randomised symbolic runs, the Snowcat type checker, and a JSON-RPC server for scripted exploration.
- **Fit.** A check: the same specification as TLC, with counts of actors, cases and batch sizes left symbolic, and inductive invariants for E-6 and E-9 over runs of any length. C-B5.35's composed bound is arithmetic that SMT handles better than TLC's enumeration. It checks temporal properties on bounded runs by a liveness-to-safety transformation, without the fairness operators WF and SF, which are written by hand; so E-4's close when nothing arrives, C-B5.30's expiry and C-B5.35's wait sit more easily with TLC.
- **Meets as they stand.** Every contract, as for TLC.
- **Would change.** None.
- **Licence.** Apache-2.0.
- **Maturity and liveness.** 0.63.0 of 10 Nov 2026; pushes on 29 Dec 2026; a Linux Foundation series project; about 670 stars.
- **Python reach.** Client only, through its JSON-RPC server.
- **Sources.** <https://apalache-mc.org/> (read 2026-12-31); <https://apalache-mc.org/docs/apalache/features.html> (read 2026-12-31); <https://github.com/apalache-mc/apalache> (read 2026-12-31).

## Quint

- **What it is.** An executable specification language on the temporal logic of actions with a programmer's syntax, a simulator, a REPL and model checking; Quint Connect replays traces generated from a specification against an implementation, through the ITF trace format. From Informal Systems, launched 2022.
- **Fit.** A check: TLA+'s fit in a syntax byoo's writers read more easily, plus tests that drive the base itself from the specification's traces, so a drift between the code and E-1 to E-12 fails a test. Its replay library is Rust; a Python side would read ITF's JSON traces.
- **Meets as they stand.** Every contract, as for TLC.
- **Would change.** None.
- **Licence.** Apache-2.0.
- **Maturity and liveness.** 0.35.1 of 23 Dec 2026, pre-1.0; repository moved to `quint-co`; about 2,500 stars.
- **Python reach.** Client only (JSON traces).
- **Sources.** <https://quint.sh/> (read 2026-12-31); <https://github.com/quint-co/quint> (read 2026-12-31).

## P

- **What it is.** A language of communicating state machines whose checker explores the interleavings of messages and failures and gives reproducible error traces; PObserve checks a running service's logs against P specifications; further backends PEx and PVerifier. Industry and academia since 2013.
- **Fit.** A check, the closest in shape: the base, its sensors and actuators, an oracle and the players are machines exchanging events, and the checker's interleavings are exactly the arrival orders, late receipts, execute answers and lost pools of E-1, E-3 and E-7. PObserve's log checking is the same move as trace validation, over the base's ledger entries.
- **Meets as they stand.** Every contract, as for TLC.
- **Would change.** None.
- **Licence.** MIT.
- **Maturity and liveness.** 3.1.0 on NuGet of 3 Jun 2026; repository pushed on 31 Dec 2026; used by AWS teams (S3, EBS, DynamoDB, MemoryDB, Aurora, EC2, IoT).
- **Python reach.** None: a .NET tool.
- **Sources.** <https://p-org.github.io/P/> (read 2026-12-31); <https://github.com/p-org/P> (read 2026-12-31); <https://api.nuget.org/v3/registration5-gz-semver2/p/index.json> (NuGet's index for the package, read 2026-12-31).

## Hypothesis stateful testing

- **What it is.** Hypothesis's rule-based state machines: rules, preconditions and invariants checked after every step, named pools of generated values (Hypothesis's `Bundle`, not byoo's *bundle*), and shrinking of a failing sequence to a short program that reproduces it, often against a simple reference.
- **Fit.** A check run against the base itself, in Python: rules deliver requests, readings, receipts and execute answers, advance the clock, close batches and restart the rig; invariants assert E-6, E-9, C-B5.25 and C-B5.26 after every step; the reference is a plain-Python statement of E-1 to E-12. It samples and does not exhaust, so it complements a model checker and does not replace one.
- **Meets as they stand.** Every contract: it tests them.
- **Would change.** No contract. It is not in `uv.lock` today; adding it is a later package's change to the lock.
- **Licence.** MPL-2.0.
- **Maturity and liveness.** 6.179.0 of 25 Dec 2026; very active; about 9,500 stars; widely used in Python testing.
- **Python reach.** Native.
- **Sources.** <https://hypothesis.readthedocs.io/en/latest/stateful.html> (read 2026-12-31); <https://pypi.org/project/hypothesis/> (read 2026-12-31).

## Event-B with Rodin

- **What it is.** A formal method of machines whose events have guards and actions, proved against invariants and refined step by step; Rodin is its Eclipse-based toolset (proof obligations, provers, the ProB extension for model checking and animation), built in the EU's RODIN, DEPLOY and ADVANCE projects.
- **Fit.** A check by proof: an abstract machine of one canonical order, refined into batches, would prove what spec 4.9's Proposition 3 argues by hand (the serial run of the actuated moves). The heaviest candidate here; proofs are partly interactive.
- **Meets as they stand.** Every contract, as a check.
- **Would change.** None.
- **Licence.** Not stated on the pages read.
- **Maturity and liveness.** Rodin 3.10 of 2 Jul 2026, on Eclipse 4.38 (2025-12) and Java 21; the 13th Rodin workshop on 18–19 May 2026.
- **Python reach.** None.
- **Sources.** <https://wiki.event-b.org/index.php/Rodin_Platform_3.10_Release_Notes> (read 2026-12-31); <https://wiki.event-b.org/index.php/Main_Page> (read 2026-12-31); <https://en.wikipedia.org/wiki/Rodin_tool> (read 2026-12-31).

## Kind 2

- **What it is.** An SMT-based model checker for safety properties of Lustre programs (its README now names the input Lucent), running bounded checking, k-induction and IC3 in parallel; 4.0.0 added algebraic datatypes, recursive functions and possibly infinite sets and maps.
- **Fit.** A check of a bounded Lustre reading of one batch's reaction (signals first, indices growing); TLA+ or P covers the same claims with the pool and growth that a bounded Lustre reading does not hold.
- **Meets as they stand.** As a check of C-B5.32 and C-B5.33 on bounded batches.
- **Would change.** None.
- **Licence.** Apache-2.0.
- **Maturity and liveness.** 4.0.0 of 11 Dec 2026; pushes on 31 Dec 2026.
- **Python reach.** None (JSON output).
- **Sources.** <https://github.com/kind2-mc/kind2> and its 4.0.0 release notes (read 2026-12-31).

## For U6

The runtime candidates carry only C-B5.25's table, which byoo already holds in a few lines; none carries admission or sequencing, so none takes load off the engine. python-statemachine is the best of them, if a table-driven move machine is wanted. The verification candidates carry what is load-bearing: TLA+ with Apalache or Quint to check E-1 to E-12 and C-B5.25 exhaustively at small sizes, with trace validation against the base's runs; P as the alternative of the same shape, with log checking; Hypothesis's stateful testing as the cheapest check inside the repository. None changes a contract.
