# WP32-U2: trace of the discrete-event simulation survey

The research writer's trace for `notes/mission-3/research/reuse/discrete-event.md` (WP32 D-1, family (2); R-1 to R-3, R-7), written on Thu 31 Dec 2026, 17:28 to 17:39 (New York), with the review round's fixes after, in the worktree `WP32-U2`.

## Inputs read

- `work-packages/briefs/wp32-common.txt`; `work-packages/WP32-scope-of-work.md` (defaults 1 to 6); `MISSION-3-decisions.md` rows at 17:17 and 17:21.
- The contracts: `adapter.md` (C-B5.1 to C-B5.37), `parts.md` (C-P4.1 to C-P4.13), `bindings.md` (C-B3, C-B4); `notes/mission-3/design/sequencing.md` (E-1 to E-12).
- The decisions rows named in the file: WP30-decisions 09:41 (1) and (2), 14:46 (8.6), 15:02.
- WP30's `sources-blockscience.md`: cadCAD is cited there as B6 to B10 and gds-sim as B17; this file cites those ids and adds only maturity, licence and fit.

## Search

| Where | What for | Found |
|---|---|---|
| PyPI JSON interface | Latest version, date and licence of simpy, salabim, cadCAD, radcad, mesa, xdevs, gds-sim, desmod, ciw, cadcad-tools, radcad-core | All but PythonPDEVS and adevs, which are not on PyPI |
| GitHub interface | Last push, licence, stars of each repository; release tags of OMNeT++, ns-3 | As in the file |
| Project documentation and source | Each kernel's tie rule (SimPy `core.py`, salabim docstrings, Mesa `events.py`, OMNeT++ `cevent.h`, ns-3 events manual); DEVS transitions and bags (xdevs.py `models.py`); real-time input (PythonPDEVS, xDEVS, SimPy, OMNeT++ `cscheduler.h`) | The cross-cutting findings 1 and 4 |
| Web search | adevs, DEVS-Suite, Mesa's event API, cadCAD's successors, SystemC's phases, ns-3 and OMNeT++ Python reach | Beyond the list: SystemC, Cadmium, desmod, Ciw, radCAD-core, RustyCAD, cadCAD-tools |

## What could not be confirmed, and how the file says so

- PythonPDEVS's licence: the upstream server (`msdl.uantwerpen.be/git`) returned HTTP 503; the licence is taken from the public GitHub mirror, and the file says so.
- adevs 3.3's licence: the page states BSD from 2.8 and does not restate it for 3.3; the file says so.
- OMNeT++'s API pages returned HTTP 404; the ordering rule and the scheduler interface are read from its public source headers on GitHub.
- SystemC's scheduler phases: the Accellera forum returned HTTP 403; the phases are read from the kernel's source (`sc_simcontext.cpp`, `crunch`).
- No production users are named for the DEVS kernels, SimPy, salabim or cadCAD on the pages read; claims of use that were not on a page read were removed.

## Low-level calls

No low-level call is challenged or revised by this unit (MISSION-3-decisions, 17:17). The file names, per candidate, the calls an adoption would revise: for cadCAD as the engine, the batch's state fixed by the base, which removes C-P4.13's null for batches of more than one request and breaks C-P4.7 (his direction, 08:04 and 08:09), revising WP30-decisions 09:41 (1), which sends a choice that cannot be declared at parity to him (contract's meaning, for him; corrected after review from "low-level call"); and 09:41 (2) for Mesa's shuffled stepping (with C-B5.32, contract's meaning, for him). It names one gap, not a revision: C-P4.8 and C-B5.31 do not say which batch takes an item that arrives at the instant a time criterion is met; a PDEVS kernel must settle it by its confluent transition (the defaults of both PythonPDEVS's `confTransition` and xDEVS's `deltcon` run internal first, so the next batch). The same edge holds for source time: E-4 does not say which batch takes an item whose source instant equals the boundary. It is left for D-2 or the PM, as a candidate low-level call.

## Clause ids sampled against the contracts

C-B5.1, C-B5.6, C-B5.23, C-B5.25, C-B5.26, C-B5.30 to C-B5.33, C-B5.35, C-B5.37; C-P4.6, C-P4.8, C-P4.10, C-P4.13; C-B3.1, C-B3.4, C-B3.8: each read in its contract before being cited.

## Checks

- `uv run --frozen ruff format --check notes/mission-3/research/reuse/discrete-event.md`: already formatted.
- The prose vocabulary check, run as `scripts/check.sh` runs it and again with `--base notes/mission-3/research/reuse`: no listed word in the file (the second run reports only allow entries that are stale for that base, as expected).
- Words to avoid (glossary section 8): after review, "model" appears only in DEVS names, *world model*, *model checking*, Mesa's `Model` class and radCAD's own word, glossed; four uses on its own were fixed in the review round (the first draft's claim here was wrong). cadCAD's `policy` is kept in code type.

No private source was opened. No local clone was read.
