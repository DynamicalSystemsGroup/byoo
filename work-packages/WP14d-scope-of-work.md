# WP14d: Scope of work: the logical architecture candidate

| | |
|---|---|
| **Status** | DRAFT. Approved only by the recorded act below; nothing is executed before then. |
| **Supervisor (accountable)** | mzargham (the chief engineer) |
| **Repository** | `DynamicalSystemsGroup/byoo`, on `dev` |
| **Approval record** | His verbal approval, quoted with its time in `work-packages/WP14d-decisions.md`; it approves FA-1 too |
| **Acceptance record** | His verbal acceptance, quoted with its time in the same file; it closes M5's logical part |
| **Inputs** | `MISSION-2.md`; `notes/architecture-practice.md`; WP14c, with spec 7.3 as the hand-off; his directions of 26 Dec from 17:27 in the MISSION-2, WP14c and WP14d decisions files |
| **Precondition** | WP14c's acceptance; its cleanup runs alongside (18:28) |

G, D, R and I ids are local.

## Purpose

This package fixes the logical structure of the MCP server as a game engine that turns the system (operators, world, declarations) into a potential game (19:13). It obeys the declared policies, makes them easy to put in effect and measure, and starts from simple action situations (19:05). The architecture comes out of the box; a user fills the slots, and the system is a crew's SOP, like a crewed flight simulator (18:13, 18:14). Operators are controllers in the loop, analysis is feedback, the world is the plant (18:40).

## Goals

- **G1. A pre-soldered board.** A class wires nothing: every block but the slots is a base component driven by declarations (spec 6.5; 18:08). The slots are **policies** (declarations, named conditions, losses, declared writes) and three bound kinds: **sensors** (observe), **actuators** (land) and **processors** (any oracle) (18:14, 18:25). Identity and storage adapters are the custodian's fittings, and it hosts the processors.
- **G2. Four boundaries, as interface contracts.** Operators, world, command and custodian, each with its basic affordances and no new features, so later machinery can attach (17:27 to 17:36, 19:16).
- **G3. Crew stations.** Each seat is a role, with knobs (grants by role and stage), instruments (reads of what its decisions need), procedures by state, and executes calling processors, considering alternatives; what-if is the worked example, and the loop closes through the crew (18:13 to 18:38).
- **G4. Simulator and flight.** One class, bound to an emulated world in testing and to real sensors and actuators in operation; all tests run in simulator mode (17:46, 18:13).
- **G5. The middle-altitude view.** A generated stage view with slots as sockets, cross-checked by a gds-core-drawn figure of the specification it verifies (18:27).
- **G6. Requirements and vocabulary,** derived from the functional level.
- **G7. The case:** his directions mapped to where they live.

## Functional amendment FA-1: read, write and execute

FA-1 amends the functional architecture (18:16 to 18:38). WP14c's files are untouched, as he ruled when choosing where FA-1 lives: D-10 records the amendment and `spec/logical/` encodes it.

1. **Relevant information.** Each action $a$ declares, beside its writes, the variables relevant to taking it, $\mathrm{Rel}_a \subseteq K \cup \{\sigma, y\}$; *(default)* undeclared, what its guards read, its writes and the positions. Every read of instance-held state (positions, versions, $y$, the listing) is a read action (18:17). A seat's panel at a stage is the union of $\mathrm{Rel}_a$ over the actions its role is granted there.
2. **Three kinds of action,** each a tool call, afforded by stage, granted by role and checked like any other, as $a_y$ is. **Write:** today's actions. The kinds set expectations (19:39). **Read:** a lookup of what is held. It starts nothing and returns at once. It is the listing $\Lambda$'s query form (spec 4.10), closing G-11, and its rows gain $\mathrm{Rel}_a$'s values, the seat's panel. **Execute:** kicks off a process, a processor's run. It may read what a read may, and its result may come at once or later, at a cost the class declares. A long-running processor holds its job for a later execute. **Considering** is an execute over one candidate action or several, returning each one's result to inform the choice (18:38).
3. **One processor pattern,** named by its hooks, with generic types: when (stage, affordance, grants, guards), scope (from the domain and process state), process, interpret (in that context). Spec 4.2's metric blocks (loss inputs, oracle calls, loss evaluation) are its components; the metric is one filling, and an execute needs no metric part. The first example is the expected-loss impact ($\hat L$, $\Delta$, spec 2.3), for any action.

**Invariants.**

- I-1. Forecasts and analysis affect decisions; only their values are held apart from the measured (10:27, 18:37): no processor result is written as a measurement or observation, and only $a_y$ writes $y$. Results reach decisions through declared checks, as the rule reads $\Delta$, and through the operators (listing, execute results, CL-4); W-55 records them.
- I-2. A read, and *(default)* an execute, lands but writes nothing and moves no case; a rule naming its landing's kind records it.
- I-3. Reply returns a listing or an execute's result, ruling included, only on a permit, filtered to the permit's proposal.
- I-4. The listing on CL-5 is actor $\alpha = \psi_n$'s, as on CL-4.
- I-5. The operators' loop is the system's: `spec/logical/` runs listing evaluation, so a granted read returns its rows; only section 4's step, one slice of that loop, null-fills `reply.listing` (FR-48).

**Additions, exhaustively.**

- Wires: with an execute, W-54 and W-55, `loss evaluation.processed` to `reply.processed` and `raise events.processed`, and W-25 and W-26 even where C-K3 and C-K4 are null; with a read, CL-5, `listing evaluation.listing` to `reply.listing` at the same index.
- Types: Processed, new (an interpreted result, a ruling, or none), and Listing, both abstract by 4.2's tier rule; OracleInputs, RawLosses (with the scoped context), the listing's rows and Result widened to the pattern's generic types.
- Declarations: $\mathrm{Rel}_a$, each action's kind, each execute's hooks; observe also reads $\mathrm{Rel}_a$. No block.
- FR-28: the estimate is computed for any considered action, reaching reply on W-54. FR-48: a closed-loop port null in section 4's step is a third case. FR-68: the operating picture is read through read actions.
- Sections: 1.4, 2.2 to 2.5, 3, 4.1 (stage 5 runs for executes), 4.2, 4.3, 4.5, 4.8, 4.10, 5.2, 5.3, 6, 7.3 (G-11 closed), and a subsection beside 4.6.

## Non-goals

- The physical design: no server implementation, deployment, storage engine or change to `src/byoo`.
- Learning, adaptation or an optimisation engine in byoo.
- Command's and the custodian's internals, assumed capable: how goals are set and authority granted, how facilities run, how policies are versioned and deployed (context, 19:05; 19:13; 19:16).
- Any functional block, wire, type or tier beyond FA-1's list; changes to WP14c's files; editing `MISSION-2.md` or the contracts, whose revisions D-9 proposes.

## Deliverables

Records in `notes/mission-2/logical/` *(default)*; code in units of about 600 lines.

| ID | Deliverable | Serves |
|---|---|---|
| D-1 | `board.md`: each block as a base component, with the declarations driving it, or a slot of a named kind | G1 |
| D-2 | `boundaries.md`: per boundary, what crosses each way, its type, version and owner, and what it may never do. **Operators:** request, reply, reads and executes. **World:** observe and land, through sensors and actuators. **Command:** the mandate in as versioned declarations (goals, budgets, authorities and limits, losses); read-only views out, from which rolled-up reporting of convergence and stability is formed (17:27); it reaches no request, land or advance, and holds an operator role only to act (17:30). **Custodian:** the policies as versioned executable code (19:12), the bound fittings (identity, storage, hosted processors, and a clock sensor that stamps the log envelope's time and that any class may bind; 19:31) and the verbose-mode logs; it reaches no decision. It settles or lists the metric version's source, the log's partition and each spec 7.3 row | G2 |
| D-3 | `crew-stations.md`: per seat, knobs, instruments, procedures, executes | G3 |
| D-4 | `spec/logical/`, in units: the board's components; the examples reduced, about two per unit; FA-1, then the expected-loss execute, the battery and the crew in the loop; the binding seam, the emulated world (the plant, supplying the disturbance) bound apart from the sensors so a sensor can be faulted alone, drifting or departing from the declared writes by default; the view generators | G1, G3 to G5 |
| D-5 | The battery, `tests/logical/` | G1 to G6 |
| D-6 | `figures/`, generated: the stage view, the closed loop across steps through operators and world, the gds-viz figure, a seat view per role-bearing example | G3, G5 |
| D-7 | `requirements.yaml` and `glossary.yaml`, with the `.md` generated from each | G6 |
| D-8 | `README.md`: the case | G7 |
| D-9 | `work-packages/WP14d-review.md`: review, recommendation, proposed record revisions, among them the free reads (C-B5.1, C-B5.3, C-B5.5, C-K1.7, LB13, F-B21, F-B26) and the loss-only oracle contract (C-B2) | all |
| D-10 | `notes/mission-2/functional/amendments/FA-1.md`: FA-1 against each section and FR it amends | G3 |
| D-11 | `placement.md`: for each common policy, can it be expressed, and if so how. Each is natural to declare and none is required: a class that declares none is still valid. Each expressible policy is placed in its slot, either a part (domain, process, role, logging, metric) or a coupling (C-K1 to C-K6), with the declarations that express it. Among them: who verifies and who validates, separation of concerns, four eyes, deadlines and check-ups, corroborating a surprise, budgets, quality targets, audit trails and quarantine with re-entry (19:45) | G1 |

## Requirements

| ID | Requirement | Checked by |
|---|---|---|
| R-1 | D-1 classifies each block once, consistently with its tier | Test |
| R-2 | Each example, reduced to its slots, gives on the board the same decisions, writes, events and entries as its `spec/functional/` filling | Test |
| R-3 | Each reduced example fills only slots, supplying no block body, wire or port type; the sensing example still handles its anomaly by declarations | Test |
| R-4 | No invention: the board is `spec/functional/` plus exactly FA-1's list; each D-1 to D-3 item derives from the spec, FA-1 or a direction | Test; reviewer |
| R-5 | Every bound block, port and store belongs to exactly one boundary; command's interface takes only versioned declarations and gives only read-only views, reaching no request, land or advance; the custodian's reaches no decision | Test; reviewer |
| R-6 | Each D-2 open item and spec 7.3 row is settled, or listed for the physical level, with its reason | Fresh reviewer |
| R-7 | Each role-bearing example's seat view is generated from its declarations: per role and stage, granted actions, procedures and panel; an override of $\mathrm{Rel}_a$ replaces the default | Tests |
| R-8 | I-1 to I-5 hold; a granted read returns its rows with $\mathrm{Rel}_a$'s values; reads and executes are refused like any action, and recorded exactly when named or in verbose mode | Tests |
| R-9 | The expected-loss execute returns the step's $\hat L$ and $\Delta$ for an action under a rule, and 2.3's formula's otherwise, for one candidate or several; a battery of *(default)* at least two simulator-bound runs returns analysis data, directly and through a later execute | Tests |
| R-10 | An example's sensors and actuators rebind to a second source, its class unchanged; every battery binding is marked simulator | Tests |
| R-11 | The loop and stage views are generated from the step and its loop; each block sits in one of spec 4.1's stages *(default)*, the rule check with the estimate it reads, so the stages form an acyclic chain; verdict-only wires fold into gates, record flows into the record stage; slots are sockets | Test; regenerates unchanged |
| R-12 | The gds-viz figure of `gds_bridge.py`'s verified GDSSpec regenerates unchanged; the translation keeps every block and wire | Tests |
| R-13 | Each logical requirement traces to an FR-n, FA-1 or a direction; new terms are in D-7 or D-10, clashing with none | Test |
| R-14 | D-8 maps each of his directions and design statements from 17:27 on to where it lives | Fresh reviewer |
| R-15 | `scripts/check.sh --full` passes and Linux CI is green on `dev` | Both outputs, cited in D-9 |
| R-16 | Crew in the loop: on a class with re-entry (no terminal stage), a drifting world and conflicting losses, a scripted operator strategy reads, considers alternatives, chooses and lands over a simulator-bound run; the measured loss follows, exercising CL-3 to CL-5 | Test |
| R-17 | Time is salient in one example: a simple physics model in the emulated world (a tank that fills and drains, or a body that cools), with time and rates as declared domain variables read by sensors, a deadline guard and a loss on time-to-threshold; a process-side clock rule (after an elapsed time, a check-up is afforded), reading a stage-entry time written as a declared domain write; a clock read is a sensor, with ISO 8601 as the canonical form of a declared time variable (19:29); clocks enter through the ontologies, contextual and varied, and byoo has no clock of its own (19:28; CON-24; 19:26) | Test |
| R-18 | Each D-11 policy is expressed in a test class by filling only its named slots, with no block body, wire or port type. Any policy that cannot be is listed with its reason, as the person-level separation of duty is under CON-11 | Test |

## Definition of good

He recognises the crewed simulator in the board: what is soldered, what fills each socket, what each seat sees and turns; a new SOP only fills slots.

## Definition of good enough

- D-1 to D-10 exist.
- R-1 to R-18 hold on a fresh review and the battery; above all, every example fills only slots (R-3) and behaves as before (R-2).
- Every finding is fixed, or ruled out of scope with a reason; the ACE recommends acceptance in D-9.

## Definition of done

Good enough is met, no open item remains unresolved, and he has accepted the work by the acceptance record above.

## Agent's defaults

- *(default)* The paths above; gds-viz runs at test time from the pinned `spec` group.
- *(default)* FA-1's derived $\mathrm{Rel}_a$, W-55 and new names; the board, not the user's processor, attaches the scoped context.
- *(default)* Request is the operator port, not a slot. An execute writes nothing to the domain (I-2): the ACE's reading of 18:20 to 18:25, for him to rule on.
- *(default)* Shared emulated fittings; R-10's "flight" binding is a second emulated source.
- *(default)* Open items are listed for WP15 to WP17.

## Provenance (for his review)

Every item was traced to its source (`work-packages/WP14-source-trace.md`): his instruction, a design statement he made in conversation, an aside, or the ACE's own reading. The trace is item by item, and he may keep or strike any item below without affecting the rest.

- **From his design statements in conversation (keep or strike):** G3 to G5; FA-1, its lead and items 1 to 3, with the additions' declarations (18:16 to 18:38); the non-goal on learning; D-3 and D-6; D-11, R-18 (19:45); R-7 to R-12, R-16 and R-17 (19:26); the definition of good (18:13, 18:14).
- **From asides, proposed by the ACE:**
  - the purpose's "starts from simple action situations";
  - its framing of the MCP server as the game engine;
  - D-2's custodian keeping the policies as versioned executable code;
  - the cut of the unit-under-mandate figure.
- **The ACE's own reading, proposed:**
  - G7;
  - I-2 (an execute writes nothing to the domain);
  - I-3 (reply only on a permit, filtered to its proposal);
  - I-4;
  - FA-1's additions list (W-54, W-55, CL-5 and the FR amendments);
  - D-8 to D-10, with D-9's proposed record revisions;
  - R-4, R-6 and R-14;
  - D-2's processors hosted by the custodian, and D-4's sensor-fault and drift defaults;
  - the Agent's defaults.

## Open decisions (for the supervisor)

- **OD1. The Agent's defaults**, approved or changed as one item.
- **OD2. The provenance list above:** each item he does not strike stands as scoped.
