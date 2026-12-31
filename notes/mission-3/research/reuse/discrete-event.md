# Reuse survey: discrete-event simulation

| | |
|---|---|
| **Package** | WP32, the reuse spike for the engine (`work-packages/WP32-scope-of-work.md`), deliverable D-1, family (2); requirements R-1 to R-3, R-7; unit U2 |
| **Read** | Thu 31 Dec 2026, 17:28 to 17:38 (New York), by web fetch, the PyPI and GitHub interfaces, and the projects' own documentation and source files; every source below was opened |
| **Judged against** | `dev` at `4c7f8d7e6`, merged into this branch: C-B3 0.8, C-B5 0.14, C-P3 0.5, C-P4 0.6, and `notes/mission-3/design/sequencing.md` as merged |
| **Starts from** | WP30's `notes/mission-3/research/sequencing/sources-blockscience.md`, whose cadCAD sources (B6 to B10) and gds-sim (B17) are cited by id and not repeated |
| **What it is not** | It recommends nothing (D-2 does) and changes no contract. Fit is judged against the engine's functions as the contracts state them (default 2) |

## What the family is, and why it bears on byoo

A discrete-event simulation (DES) advances a clock from one event to the next, and each event changes the state at one instant. Outside words, glossed once here: the *event queue* (OMNeT++ says *future event set*) is the kernel's list of scheduled events in time order; the *kernel* is the loop that takes the next one. *DEVS*, the Discrete Event System Specification, is Zeigler's formalism. Its *atomic model* is a timed state machine: a *time advance* `ta` says how long the current state lasts, an *external transition* `δext` takes an input and the time elapsed, an *internal transition* `δint` fires when `ta` runs out, and an *output function* `λ` emits just before it. A *coupled model* wires atomic models port to port. *Parallel DEVS* (PDEVS) hands an atomic model all its simultaneous inputs as one *bag*, an unordered multiset, and settles an input that coincides with an internal transition by a *confluent transition* `δcon`. In SimPy and salabim a *process* is a Python generator that yields to wait. A *real-time mode* paces the kernel's clock to the wall clock. cadCAD's `policy` and *partial state update block* are used as `sources-blockscience.md` glosses them. "Model" appears only in these DEVS names, in *world model*, in *model checking*, as Mesa's `Model` class, and as radCAD's own word.

byoo's engine is a discrete-event loop in all but name. Items arrive with two instants (E-1, C-B5.28), wait in a pool (E-3, C-B5.30), close into batches on a count or a time (E-4, C-B5.31), and are fixed in one total order whose last tie-break is arrival (E-5, E-6, C-B5.32, C-B5.33). DES kernels have ordered simultaneous events deterministically for decades, at scale, and cadCAD is the BlockScience tool closest to byoo's game. The question is whether one of them could carry the sequencing and the two state machines (C-B5.25, C-B5.26), and what each lacks for admission (C-B5.6 to C-B5.14) and the ledger (C-B3, C-P4).

**Beyond the named list.** Mesa, ns-3 and OMNeT++ each get an entry. Found by search and given one line: SystemC, Cadmium, desmod, Ciw, DEVS# and XSY, radCAD-core and RustyCAD, and cadCAD-tools. Searched: PyPI and GitHub, the DEVStone benchmark paper (<https://arxiv.org/abs/2402.05483>, read 31 Dec 2026), and Wikipedia's DEVS and Adevs pages.

**What holds across the family.**

1. **Their tie rule is E-5's.** Every kernel read orders simultaneous events by a declared priority and then by insertion order: SimPy by time, priority, event counter; salabim by time, priority, then urgency; Mesa by time, priority, unique id; OMNeT++ by arrival time, scheduling priority, insertion order; ns-3 by time, then a growing id. That is C-P4.10's precedence with arrival as its last key (C-B5.32). But in every kernel the first key is the event's own time. byoo orders by batch first, then signals before requests, and only then by the declared precedence.
2. **None admits.** No candidate knows a credential, a role, a guard's strength, a typed refusal or a refused call with no move. C-B5.6 to C-B5.14 would stay byoo's code under any of them.
3. **None keeps a ledger in C-B3's sense.** They keep traces of state (DEVS tracers, cadCAD's table of every substep, Mesa's data collector), with no bundle, content hash or chain per case (C-B3.1, C-B3.4, C-B3.8). Since his ruling of 15:47 (8.1, WP30-decisions) the engine itself keeps a head per case the rig holds and one for events with no case, and writes each entry's predecessor's hash at its sequence index (C-B3.8, C-B5.33, E-6): ledger work inside the loop that no kernel carries. C-P4.6 holds trivially: nothing is read back.
4. **Their clock is a simulation's.** The base must reply to each call (C-B5.37) and close a batch on its own clock when nothing arrives (C-B5.31). Real-time modes exist (SimPy, PythonPDEVS, xDEVS, DEVS-Suite, ns-3, OMNeT++), but they pace a simulation, best effort, and none has a channel that replies to a caller. Among the Python kernels only PythonPDEVS and xDEVS document input pushed in from outside while the clock runs; OMNeT++'s scheduler interface does so in C++.
5. **Where they fit best** is the designer's test bench rather than the engine: a rig played in a test, driving byoo's resolution under many arrival orders. As the engine, the most any of them carries is the pool and batch closing (a DEVS atomic model) or the event queue (SimPy).
6. **No drop-in slot takes them.** The ledger slot declares the sequencing rules (C-P4.7 to C-P4.13); closing, ordering and fixing are the base's machinery, the same for every game. A kernel would sit inside the base as its loop, not fill a slot, so any reuse here is a wrap inside the base rather than a component a game binds.

| Candidate | Fit | Licence | Live | Python reach |
|---|---|---|---|---|
| PythonPDEVS | A part: pool, batch closing, the state machines as atomic models | Apache-2.0 (public mirror) | Slow: 2.4.1; mirror last pushed May 2018 | Native |
| xDEVS | A part: as PythonPDEVS, with network input handlers | GPL-3.0 (Python); LGPL-3.0 (family) | Yes: pushed Sep and Dec 2026 | Native |
| DEVS-Suite | A part, by formalism; no Python | LGPL-3.0 | Yes: 8.0.0, Aug 2026 | None |
| adevs | A part, by formalism; no Python | BSD (since 2.8) | Slow: 3.3, date not shown | None (C++, Java) |
| SimPy | A part: the event queue, a store as the pool | MIT | Yes: 4.1.2, May 2026 | Native |
| salabim | A part: as SimPy | MIT | Yes: 26.0.9, Nov 2026 | Native |
| cadCAD | A part: the game's shape, for analysis; not the engine | MIT | Dormant: 0.5.3, Apr 2024 | Native |
| radCAD | As cadCAD, with hooks and parallel runs | GPL-3.0 | Slow: 0.14.0, Sep 2024; pushed Jun 2026 | Native |
| Mesa | A part: the event list | Apache-2.0 | Yes: 3.5.5, Dec 2026 | Native |
| ns-3 | The event queue's tie rule only | GPLv2-only (mostly) | Yes: ns-3.49, Oct 2026 | Bindings (cppyy) |
| OMNeT++ | The event queue's tie rule only | Academic Public License | Yes: 6.5.0, Oct 2026 | Client only (results) |

## PythonPDEVS

**What it is.** A family of Python DEVS kernels, classic and Parallel, from the University of Antwerp's MSDL. It offers real-time simulation with outside input on three platforms (threads, Tk, a caller's loop), tracers, checkpointing, and distributed runs over MPI.

**Fit.** *Sequencing:* carries a part. One atomic model can hold the pool: `δext` appends each arriving item with its elapsed time, and `ta` returns the time left to C-P4.8's time criterion, or zero once the count is met. `δint` then closes the batch, and `λ` hands it, ordered, to a resolver atomic model. The order inside a batch is byoo's code, since a bag has no order. *State machines:* carries a part. C-B5.25's table can be written as an atomic model's transitions, but the kernel checks no transition table, and C-B5.26's spent identities are plain state. *Admission:* no fit. There is no identity or guard, and real-time input reaches the atomic model as a string ("portname data"), so intake's plain values (C-B5.6) need a parser in front. *Ledger:* no fit. The tracers write transitions (verbose, XML, VCD) with no bundle or chain.

**Meets as they stand.** C-B5.30 (the pool as working state; a checkpoint may keep it, which the clause allows); C-B5.31 and C-P4.8 (`ta` closes a batch on the kernel's clock when nothing arrives); C-B5.33's indices (a counter in state), though its writing of each entry's predecessor's hash from its chain's head stays byoo's code (C-B3.8); it does not prevent C-B5.23 (one process).

**Would change.** No clause and no call. It adds one: PDEVS must settle an item that arrives at the very instant a time criterion is met (`δcon`), and C-P4.8 and C-B5.31 do not say which batch takes it; PythonPDEVS's default `confTransition`, internal first, puts it in the next batch. The same edge holds for source time: E-4 does not say which batch takes an item whose source instant equals the boundary. That is a new low-level call, not a revision. The reply to a call (C-B5.37) must come back from an output port through a wrapper.

**Licence.** Apache-2.0, per the public mirror; the upstream server returned HTTP 503 on the date read.

**Maturity and liveness.** Documentation for 2.4.1. The mirror was last pushed in May 2018. No production users are named on its pages.

**Python reach.** Native (pure Python; PyPy recommended).

**Sources.** <https://msdl.uantwerpen.be/documentation/PythonPDEVS/>; <https://msdl.uantwerpen.be/documentation/PythonPDEVS/realtime.html>; <https://msdl.uantwerpen.be/documentation/PythonPDEVS/tracers_all.html>; <https://github.com/capocchi/PythonPDEVS>; <https://msdl.uantwerpen.be/git/yentl/PythonPDEVS/src/v2.4.1> (HTTP 503 on the date read; the version is taken from the documentation). All read 31 Dec 2026.

## xDEVS

**What it is.** A DEVS framework from Complutense University of Madrid (ISCAR group): xdevs.py in Python, and a multi-language family repository. It has virtual-time and real-time simulation, input and output handlers (MQTT and TCP), and ports that hold bags. Its default `δcon` runs the internal transition first, then the external one with zero elapsed time.

**Fit.** As PythonPDEVS for sequencing and the state machines. Its input handlers come nearest in the family to receiving signals at their own times (E-1): an MQTT or TCP handler injects into an input port while the clock runs. Its default `δcon`, like PythonPDEVS's, would put an item that arrives as a batch closes into the next batch. Admission and ledger: no fit, for PythonPDEVS's reasons.

**Meets as they stand.** As PythonPDEVS: C-B5.30, C-B5.31, C-P4.8, C-B5.33's indices, C-B5.23.

**Would change.** No clause. Its default `δcon`, like PythonPDEVS's, would answer the coincidence call (a new low-level call). The Python package's GPL-3.0 does not sit with byoo's Apache-2.0 (`pyproject.toml`) as a dependency that ships with it.

**Licence.** xdevs.py GPL-3.0; the family repository LGPL-3.0.

**Maturity and liveness.** xdevs 3.0.0 on PyPI, 11 Jul 2024. xdevs.py was pushed 30 Sep 2026 and the family repository 5 Dec 2026. Four and sixteen stars. Research use; no production users named.

**Python reach.** Native.

**Sources.** <https://github.com/iscar-ucm/xdevs.py>; <https://raw.githubusercontent.com/iscar-ucm/xdevs.py/main/xdevs/models.py>; <https://github.com/iscar-ucm/xdevs>; <https://pypi.org/project/xdevs/>. All read 31 Dec 2026.

## DEVS-Suite

**What it is.** A Parallel DEVS simulator from Arizona State University's ACIMS, with animation, trajectory plots, action-level real time, model checking, and database stores for run data.

**Fit.** By formalism, the same part as PythonPDEVS. It runs on the JVM, which byoo's core does not, so it carries nothing byoo could call without a bridge. Admission and ledger: no fit (its database stores hold run data, not a bundle or a chain).

**Meets as they stand.** None in practice: no Python surface to test against.

**Would change.** The physical stack (a JVM beside the core), which is phase 4's; no clause or call.

**Licence.** LGPL-3.0 (Arizona Board of Regents).

**Maturity and liveness.** 8.0.0, August 2026 (7.0.0 in January 2023). Teaching and research use.

**Python reach.** None.

**Sources.** <https://acims.asu.edu/devs-suite>; <https://devs-suitesim.sourceforge.net/>. Both read 31 Dec 2026.

## adevs

**What it is.** A C++ library for Parallel DEVS and Dynamic DEVS, from Oak Ridge National Laboratory, with Java bindings. It has served as a runtime for OpenModelica.

**Fit.** By formalism, the same part as PythonPDEVS, in C++. Admission and ledger: no fit.

**Meets as they stand.** None in practice: no Python surface.

**Would change.** The physical stack (C++ beside the core); no clause or call.

**Licence.** BSD since 2.8 (LGPL 2.0 before); the page for 3.3 does not restate it.

**Maturity and liveness.** 3.3 is the latest stable release; no date shown. Research use, OpenModelica among it.

**Python reach.** None (C++; Java bindings).

**Sources.** <https://web.ornl.gov/~nutarojj/adevs/>; <https://en.wikipedia.org/wiki/Adevs>. Both read 31 Dec 2026.

## SimPy

**What it is.** Process-based DES in Python. Events wait in a heap keyed by time, priority (urgent or normal) and an increasing event counter, so ties are first in, first out. It has resources and stores (filter and priority stores), and a real-time environment that paces to the wall clock (`factor`, `strict`).

**Fit.** *Sequencing:* carries a part. The heap's key is E-5's shape (priority, then the counter as arrival); a store can be the pool; a process closes batches by a timeout or a count. But SimPy documents no way to push an event in from outside the loop, so a call at its own time needs a wrapper that owns the loop and its thread. A lag under `strict` raises an error, and C-B5.31 would need `strict=False`. *State machines:* a process can encode them; nothing checks a table. *Admission:* no fit. *Ledger:* no fit (no trace at all).

**Meets as they stand.** C-B5.32's last tie-break (arrival); C-B5.30 (a store as working state); C-B5.31 (a timeout closes on the kernel's clock).

**Would change.** No clause, but nothing is gained for C-B5.32: the time-first key must be rebuilt by byoo to put batch and part first. No call revised.

**Licence.** MIT.

**Maturity and liveness.** 4.1.2, 24 May 2026, on GitLab. desmod is a layer built on it; no production engine is named on its pages.

**Python reach.** Native.

**Sources.** <https://simpy.readthedocs.io/en/latest/topical_guides/time_and_scheduling.html>; <https://simpy.readthedocs.io/en/latest/topical_guides/real-time-simulations.html>; <https://gitlab.com/team-simpy/simpy/-/raw/master/src/simpy/core.py> (`schedule`); <https://pypi.org/project/simpy/>. All read 31 Dec 2026.

## salabim

**What it is.** Process-based DES in Python. Components run process methods (generators or, by default, without yields), with queues, resources, states, stores and animation. A component scheduled at the same time and priority goes behind the others unless marked urgent. Queue insertion with a priority goes after the last item of that priority. Animation can be synced to the wall clock.

**Fit.** As SimPy, with richer queues and states for the pool and the move's states. Syncing is for animation; no outside input while the clock runs is documented. Admission and ledger: no fit.

**Meets as they stand.** As SimPy: C-B5.30, C-B5.31, C-B5.32's last tie-break.

**Would change.** No clause or call.

**Licence.** MIT.

**Maturity and liveness.** 26.0.9, 3 Nov 2026; repository pushed 29 May 2026; 417 stars. No production users are named on the pages read.

**Python reach.** Native.

**Sources.** <https://www.salabim.org/manual/>; <https://www.salabim.org/manual/Modeling.html>; <https://raw.githubusercontent.com/salabim/salabim/master/salabim/salabim.py> (the `hold` and `activate` docstrings); <https://pypi.org/project/salabim/>. All read 31 Dec 2026.

## cadCAD

**What it is.** BlockScience's Python framework for stochastic dynamical systems and differential games (B8). Timesteps run partial state update blocks in declared order. Each block pairs `policy` functions with state update functions, all reading the state as the block began, and writes are visible only to later blocks (B6). Several policies' outputs are merged by a declared reduction (B7). Only updates change the state, and outside processes are untouched by players (B9).

**Fit.** The game's shape, not the engine. The world model's facts and laws of motion map to state variables and update functions. A player's policy (byoo's sense) maps to a `policy`. A batch read against the state its signals left is one block, which is C-P4.13's non-null value, and signals clearing first is an earlier block of outside processes (B9; the split of B14). *Admission:* no fit. A guard is an `if` in an update: a refused move has no effect, no decision, no typed refusal and no identity. *Sequencing:* no fit. cadCAD is a closed loop over fixed timesteps with no arrivals, pool or clock, and its batch content is fixed by configuration (`sources-blockscience.md` 2.1 to 2.3). *Ledger:* no fit. A run returns every substep's state as a table: a realisation of states, not of moves (no actor, result or hash). It carries a part well: a designer's analysis of a game, as B10 already reads a MAID's levels as blocks.

**Meets as they stand.** In a test bench: C-P4.13 (its batch's-state value is the block rule for what every request reads, where no fourth-form rule is declared or that rule's *judge again* is declared off; the stale test at actuation is not carried, below); C-B5.32's signals first (block order); C-P4.6 (no read-back).

**Would change.** As the engine: one reading for every batch, the batch's state, fixed by the base. This removes C-P4.13's null for batches of more than one request and breaks C-P4.7's rule that the base fixes no sequencing rule of its own, each being a ledger slot declaration with a null (C-P4.8 to C-P4.13) (his direction, 08:04 and 08:09). It revises WP30-decisions 09:41 (1), which sends a choice that cannot be declared at parity to him: contract's meaning, for him. No re-judging of a batch's later moves at actuation, and neither of C-P3.5's switches, *wait* and *judge again* (each on unless declared off; his ruling of 15:47, Q3), so the improvement bound would no longer compose along a batch (C-B5.35; his ruling of 14:46 on 8.6, WP30-decisions 15:02): contract's meaning, for him. Several moves merged in one block by reduction (B7), where C-B5.33 and C-B5.35 resolve one request per index: contract's meaning, for him. Players inside the run as `policy` functions, where byoo's players call in through five operations (C-B5.1): contract's meaning, for him.

**Licence.** MIT.

**Maturity and liveness.** 0.5.3, 19 Apr 2024; no push since. 636 stars. No production engine is named on its pages.

**Python reach.** Native (Python 3.9 and later).

**Sources.** B6 to B10 of `sources-blockscience.md`; <https://pypi.org/project/cadCAD/>; <https://github.com/cadCAD-org/cadCAD>. Read 31 Dec 2026.

## radCAD

**What it is.** A cadCAD-compatible framework from CADLabs: radCAD's *models* (its word) of state update blocks with policies and update functions, simulations, experiments, parameter sweeps, Monte Carlo runs, and an engine with backends (Ray among them), hooks and exception handling that returns partial results. **cadCAD's successors** were searched for: gds-sim (B17; Apache-2.0, 0.1.0 alpha, 4 Mar 2026); radCAD-core (Rust, 0.1.2, Dec 2020) and RustyCAD (last pushed April 2022), both inactive; and cadCAD-tools (MIT, 0.1.0, Dec 2023). None adds arrivals, admission or a ledger.

**Fit.** As cadCAD. Its hooks are where byoo's resolution could be called from inside a run, a test-bench use. Admission, sequencing and ledger: no fit.

**Meets as they stand.** As cadCAD, in a test bench.

**Would change.** As cadCAD, as the engine. Its GPL-3.0 does not sit with byoo's Apache-2.0 as a shipped dependency.

**Licence.** GPL-3.0 (the repository's LICENSE; PyPI states none).

**Maturity and liveness.** 0.14.0, 5 Sep 2024; repository pushed 26 Jun 2026; 119 stars; tested on Python 3.10 to 3.12.

**Python reach.** Native.

**Sources.** <https://github.com/CADLabs/radCAD>; <https://pypi.org/project/radcad/>; <https://pypi.org/project/gds-sim/>; <https://pypi.org/project/radCAD-core/>; <https://github.com/benschza/rustycad>; <https://github.com/cadCAD-org/cadCAD-tools>. All read 31 Dec 2026.

## Mesa

**What it is.** A Python framework for agent-based simulation. Since 3.5 its events are scheduled on the `Model` object (`schedule_event`, `schedule_recurring`, `run_until`), and the older simulator classes are deprecated for removal in 4.0. Events are ordered by time, then priority (high, default, low), then a unique id. Agents are commonly stepped in shuffled order (`shuffle_do`).

**Fit.** *Sequencing:* carries a part, the event list, with E-5's tie shape. Shuffled stepping is not byoo's order. *State machines, admission, ledger:* no fit. The data collector gathers tables of agent and `Model` state.

**Meets as they stand.** C-B5.32's last tie-break, through the event list's id.

**Would change.** Shuffled stepping as the order of a batch's requests would replace arrival as the last tie-break, a total order that reads nothing else (C-B5.32, C-P4.10), and the closed list of WP30-decisions 09:41 (2): contract's meaning, for him.

**Licence.** Apache-2.0.

**Maturity and liveness.** 3.5.5, 21 Dec 2026; pushed 31 Dec 2026; over 4,000 stars; wide research use.

**Python reach.** Native.

**Sources.** <https://mesa.readthedocs.io/stable/apis/experimental.html>; <https://raw.githubusercontent.com/mesa/mesa/main/mesa/time/events.py>; <https://raw.githubusercontent.com/mesa/mesa/main/mesa/agentset.py>; <https://raw.githubusercontent.com/mesa/mesa/main/mesa/model.py>; <https://github.com/mesa/mesa>. All read 31 Dec 2026.

## ns-3

**What it is.** A network simulator in C++. Events run in time order, with ties going to the lowest unique id, a growing counter. It offers several schedulers (map by default, list, heap, calendar, priority queue), a best-effort real-time simulator, and Python bindings built at run time by cppyy since ns-3.37.

**Fit.** The event queue's tie rule only, which matches C-B5.32's last key. It is built for networks, so nothing else of the engine is carried.

**Meets as they stand.** C-B5.32's last tie-break, by analogy only.

**Would change.** The physical stack and the licence; no clause or call.

**Licence.** Mostly GPLv2-only.

**Maturity and liveness.** ns-3.49, tagged 7 Oct 2026; pushed 31 Dec 2026; wide use in network research.

**Python reach.** Bindings (cppyy, opt-in, version-pinned).

**Sources.** <https://www.nsnam.org/docs/manual/html/events.html>; <https://www.nsnam.org/docs/manual/html/realtime.html>; <https://www.nsnam.org/docs/manual/html/python.html>; <https://github.com/nsnam/ns-3-dev-git>. All read 31 Dec 2026.

## OMNeT++

**What it is.** A C++ framework for discrete-event simulation, mostly of networks. Its future event set orders by arrival time, then scheduling priority, then insertion order. Pluggable schedulers cover real time and hardware in the loop, with events coming from other processes.

**Fit.** The event queue's ordering is E-5's three keys exactly (time standing in for the batch). Its scheduler interface, which may wait for outside events, is the family's clearest example for E-1. Nothing else of the engine is carried.

**Meets as they stand.** C-B5.32's shape, by analogy only.

**Would change.** The physical stack and the licence; no clause or call.

**Licence.** Academic Public License 1.1, noncommercial use only; commercial use needs a separate licence (OMNEST).

**Maturity and liveness.** 6.5.0, 29 Oct 2026; pushed 28 Dec 2026; wide academic use.

**Python reach.** Client only: Python result analysis (`omnetpp.scave`); a cppyy runtime was presented in 2022 and not confirmed as stable.

**Sources.** <https://raw.githubusercontent.com/omnetpp/omnetpp/master/include/omnetpp/cevent.h>; <https://raw.githubusercontent.com/omnetpp/omnetpp/master/include/omnetpp/cscheduler.h>; <https://www.omnetpp.org/intro/license>; <https://summit.omnetpp.org/2022/assets/pdf/pres-pyscr.pdf>. All read 31 Dec 2026.

## Set aside

- **SystemC** (Accellera, Apache-2.0, C++): a hardware simulation kernel whose evaluate-then-update cycle is cadCAD's snapshot rule again (B6), with no Python (<https://github.com/accellera-official/systemc>; `src/sysc/kernel/sc_simcontext.cpp`, `crunch`; read 31 Dec 2026).
- **Cadmium** (C++ PDEVS): the DEVS part again, with no Python (<https://github.com/SimulationEverywhere/cadmium_v2>, read 31 Dec 2026).
- **desmod** (MIT, on SimPy): 0.6.1 of April 2020, inactive (<https://desmod.readthedocs.io/>, read 31 Dec 2026).
- **Ciw**: open queueing networks only, with no general events (<https://github.com/CiwPython/Ciw>, read 31 Dec 2026).
- **DEVS# and XSY**: DEVS verification libraries, family (3)'s ground (<https://en.wikipedia.org/wiki/DEVS>, read 31 Dec 2026).
