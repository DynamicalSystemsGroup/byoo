# WP14d: Scope of work: the logical architecture candidate

| | |
|---|---|
| **Status** | DRAFT. Approved only by the recorded act below. Nothing in this package is executed before then. |
| **Supervisor (accountable)** | mzargham (the chief engineer) |
| **Repository** | `DynamicalSystemsGroup/byoo`, on `dev` |
| **Approval record** | His verbal approval, quoted with its time in `work-packages/WP14d-decisions.md`; it approves FA-1 too |
| **Acceptance record** | His verbal acceptance, quoted with its time in the same file; it closes the logical part of M5. A pull request to `main` only when he asks |
| **Inputs** | `MISSION-2.md`; `notes/architecture-practice.md`; WP14c, with spec 7.3 as the hand-off; his directions of 26 Dec, 17:27 to 17:36 in `MISSION-2-decisions.md` and 17:46 to 18:27 in `WP14c-decisions.md` |
| **Precondition** | Not yet met: WP14c's acceptance, which is at his gate |

G, D, R and I ids are local.

## Purpose

This package fixes the logical structure serving WP14c's functional architecture, leaving the physical design free. His frame: byoo provides the architecture out of the box, a user fills in the slots, and the system is the SOP for a crew performing a mission, like a crewed flight simulator (18:13, 18:14).

## Goals

- **G1. Out of the box: a pre-soldered board.** A class wires nothing: every block that is not a slot is a base component driven by declarations (spec 6.5), replacing the examples' hand-written block bodies (18:08). The slots are **policies** (declarations, named conditions, losses, declared writes) and three bound kinds: **sensors** (observe, the disturbance input), **actuators** (land) and **processors** (any oracle: a query, an analysis, a trade study, a simulation battery). The identity and storage adapters are the custodian's fittings, and the custodian hosts the processors (18:14, 18:25).
- **G2. Four stakeholder boundaries.** Operators, world, command and custodian, each a clean cut with explicit conditions and no new features. Command, at arm's length, takes versioned declarations in (goals, budgets, authorities, limits) and gives a read-only view out; acting, it holds an operator role. The custodian provides facilities, verbose-mode logs and deployment tooling. Both are present in every live instance (17:27 to 17:36).
- **G3. Crew stations.** Each seat is a role, with knobs (grants by role and stage), instruments (reads carrying the view its decisions need), procedures by state, and executes calling processors; what-if is the worked example (18:13 to 18:26).
- **G4. Simulator and flight.** One class, bound to an emulated world in testing and to real sensors and actuators in operation; all testing runs in simulator mode (17:46, 18:13).
- **G5. The middle-altitude view.** A generated stage view with slots as sockets, cross-checked by a figure gds-core's renderer draws from the specification it verifies (18:27).
- **G6. Requirements and vocabulary,** derived from the functional level.
- **G7. The case:** his directions mapped to where they live.

## Functional amendment FA-1: read, write and execute

FA-1 amends the functional architecture; WP14c stands (18:16 to 18:26).

1. **Relevant information.** Each action $a$ declares, beside its writes, the variables relevant to taking it, $\mathrm{Rel}_a \subseteq K \cup \{\sigma\}$, a C-K2 cross term; *(default)* undeclared, what its guards read, its writes and the positions. A seat's panel at a stage is the union of $\mathrm{Rel}_a$ over the actions its role is granted there.
2. **Three kinds of action,** each a tool call, afforded by stage, granted by role and checked like any other, as $a_y$ is. **Write:** today's actions, unchanged. **Read:** the listing $\Lambda$'s query form (spec 4.10), closing G-11; its rows gain $\mathrm{Rel}_a$'s values, carrying the seat's panel. **Execute:** a triggered computation that may read what a read may and call processors; a long-running one holds its job and answers a later execute; byoo stores no job results. It may not write the domain, move a case, act on the world, change a declaration or feed a check.
3. **One processor pattern.** The ontologies say when (stage, affordance, grants, guards), how to scope the question and how to interpret the result, from the domain and process state: the metric's triad, loss inputs, oracle calls and loss evaluation, through which an execute runs. The first example is the expected-loss impact ($\hat L$, $\Delta$, spec 2.3), returned for any action, not only one under a rule. Considering is itself an affordance: an execute whose parameters are one candidate action or a set of alternatives, afforded by stage and granted by role, returning each alternative's result to inform the choice (his 18:38 direction, WP14d-decisions).

**Invariants.**

- I-1. Forecasts and analysis affect decisions; only their values are held apart from what is measured (10:27). No processor result, whether an estimate or an execute's, is written to the state as a measurement or an observation, and advance writes $y$ only for $a_y$. A result affects a decision through a declared check that reads it, as the rule reads $\Delta$, and through the operators: the listing, an execute's result, and the actor's next proposal (CL-4). It may be recorded as the justification (W-55; CON-20). FR-28's wiring, with no Estimate-typed wire into decide, land or advance, is kept as the way this split is implemented.
- I-2. A read or an execute lands but writes nothing and moves no case; a rule naming its landing's kind records it.
- I-3. Reply returns a listing or an execute's result, ruling included, only on a permit, filtered to the permit's proposal.
- I-4. The listing on CL-5 is actor $\alpha = \psi_n$'s, as on CL-4.
- I-5. Without the closed loop, as in the executable step, `reply.listing` takes its null constant (section 4.2's folding; FR-48).
- I-6. The board's oracle-calls component, not the user's processor, attaches the scoped context to the processor's output.

**Additions, exhaustively.** Wires, to and from new ports: W-54 and W-55, `loss evaluation.processed` to `reply.processed` and to `raise events.processed` (so a rule may log it, CON-20), of a new type Processed (an interpreted result, a ruling such as refused or cannot be determined, or none); CL-5, `listing evaluation.listing` at index $n$ to `reply.listing: Listing` at $n$. Widened types, as subtypes in `spec/logical/`: the listing's rows, RawLosses (the context) and Result. FR-48 admits a third case: a closed-loop port null in section 4's step. Declarations: $\mathrm{Rel}_a$, each action's kind, each execute's three hooks; observe also reads $\mathrm{Rel}_a$. No block. Spec 5.2: the closed loop changes only reply's listing port, which section 4's step null-fills. FA-1 amends 1.4, 2.2 to 2.5, 4.1 (stage 5 runs for executes), 4.2, 4.3, 4.10, 5.2 and 6, and adds a subsection beside 4.6.

## Non-goals

- The physical design: no MCP server, deployment, storage engine or change to `src/byoo`.
- Learning, adaptation or an optimisation engine in byoo.
- Any functional block, wire, type or tier beyond FA-1's list; changes to WP14c's deliverables or `spec/functional/`.
- Editing `MISSION-2.md` or the contracts; revisions are proposed in D-13.

## Deliverables

Records in `notes/mission-2/logical/`, code in `spec/logical/` *(default)*; each code deliverable is one or more units of about 600 lines.

| ID | Deliverable | Serves |
|---|---|---|
| D-1 | `board.md`: each block as a base component, with the declarations driving it, or a slot of a named kind | G1 |
| D-2 | `boundaries.md`: per boundary, what crosses each way, with type, version and owner, and what it may never do; settling or listing the metric version's source, the log's partition, command's views, *(default)* the custodian's and world's overlapping stores, and each row of spec 7.3 | G2 |
| D-3 | `crew-stations.md`: per seat, knobs, instruments, procedures and executes | G3 |
| D-4 | The board's generic components | G1 |
| D-5 | The worked examples reduced to their slots, about two per unit | G1 |
| D-6 | FA-1 encoded; then, a unit each, the expected-loss execute and the simulation battery | G3 |
| D-7 | The binding seam with emulated-world adapters, serving the tests and the simulation battery alike | G4 |
| D-8 | The seat and stage view generators | G3, G5 |
| D-9 | The battery, `tests/logical/` | G1 to G6 |
| D-10 | `figures/`, generated: the stage view, the gds-viz figure, a seat view per role-bearing example | G3, G5 |
| D-11 | `requirements.yaml` and `glossary.yaml`, with the `.md` generated from each | G6 |
| D-12 | `README.md`: the case | G7 |
| D-13 | `work-packages/WP14d-review.md`: fresh review, proposed record revisions, the ACE's recommendation | all |
| D-14 | `notes/mission-2/functional/amendments/FA-1.md`: FA-1 against each spec section it amends, with its FR-n and glossary entries | G3 |

## Requirements

| ID | Requirement | Checked by |
|---|---|---|
| R-1 | D-1 classifies each block once: abstract to the base, concrete to components, bound to a slot kind, a fitting or the operator port | Test against `byoo.BLOCKS` |
| R-2 | Each example, reduced to its slots, gives on the board the same decisions, writes, events and entries as its `spec/functional/` filling | Test |
| R-3 | Each reduced example fills only slots and supplies no block body, wire or type; the sensing example still handles its anomaly by its declarations | Test inspecting each example |
| R-4 | No invention: the board's step and closed loop are `spec/functional/`'s plus exactly FA-1's list; each D-1 to D-3 item derives from the spec, FA-1 or a recorded direction | Test; fresh reviewer |
| R-5 | Every bound port and store belongs to one boundary; command's interface takes only versioned declarations, gives only read-only views, and reaches no request, land or advance | Test; fresh reviewer |
| R-6 | Each D-2 item and spec 7.3 row is settled, or listed for the physical level, with its reason | Fresh reviewer |
| R-7 | Each role-bearing example's seat view is generated from its declarations: per role and stage, granted actions, procedures and panel, nothing outside its union; an override of $\mathrm{Rel}_a$ replaces the default | Tests; D-10 |
| R-8 | I-1 to I-6 hold; a read or execute is refused like any action when not afforded or granted, and is recorded exactly when its kind is named or the verbose mode is on; adding them changes no other outcome | Tests |
| R-9 | The expected-loss execute returns the step's $\hat L$ and $\Delta$ for an action under a rule, and 2.3's formula's for one with none, for one candidate and for a set of alternatives; a battery of *(default)* at least two simulator-bound runs of one example returns analysis data, directly and through a later execute | Tests |
| R-10 | One binding seam: an example's sensors and actuators rebind to a second source with its class unchanged; every binding in the battery is marked simulator | Tests |
| R-11 | The stage view is generated from `byoo.STEP` *(default)*: each block in one of spec 4.1's stages, not the prototype's, the rule check (which reads the estimate) in the estimate stage, so the stages form an acyclic chain; verdict-only wires fold into gates, record flows into the record stage; slots are sockets | Test; regenerates unchanged |
| R-12 | The gds-viz figure, drawn from the GDSSpec that `gds_bridge.py` builds and verifies, regenerates unchanged; the translation keeps every block and wire | Tests |
| R-13 | Every logical requirement traces to an FR-n, FA-1 or a direction, and to a component, slot or boundary; every new term is in D-11 or D-14, clashing with none | Test |
| R-14 | D-12 maps each of his directions of 17:27 to 18:27 to where it lives | Fresh reviewer |
| R-15 | `scripts/check.sh --full` passes and Linux CI is green on `dev` | Both outputs, cited in D-13 |

## Definition of good

He recognises the crewed simulator in the board: what is soldered, what fills each socket, what each seat sees and turns, where the stakeholders attach, and that a new SOP only fills slots.

## Definition of good enough

- D-1 to D-14 exist.
- R-1 to R-15 hold on a fresh reviewer's report and the battery; above all, every worked example fills only slots (R-3) and behaves as before (R-2).
- Every finding is fixed, or ruled out of scope with a reason.
- The ACE recommends acceptance in D-13.

## Definition of done

Good enough is met, no open item remains unresolved, and he has accepted the work by the acceptance record above.

## Agent's defaults

- *(default)* The paths above; D-14 amends `spec.md` without editing it; gds-viz runs at test time from the pinned `spec` group.
- *(default)* FA-1's derived $\mathrm{Rel}_a$, W-55, and the new names.
- *(default)* Request is the operator port, not a slot; the disturbance input is a sensor, which the emulated world supplies in simulator mode.
- *(default)* The examples share emulated custodian fittings; R-10's "flight" binding is a second emulated source.
- *(default)* Open items are settled where the functional level fixes them, else listed for WP15 to WP17; the breakdown gains a WP14d row.

## Open decisions (for the supervisor)

- **OD1. The Agent's defaults**, approved or changed as one item.
