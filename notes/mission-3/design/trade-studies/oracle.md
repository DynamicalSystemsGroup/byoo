# Trade study S10: the oracle

| | |
|---|---|
| **Status** | WP28 study S10, a record of deliverable D-1 (`work-packages/WP28-scope-of-work.md`; mission R-18). A recommendation for the ACE's call, logged in `work-packages/WP28-decisions.md`. |
| **Commit read** | `7142e125` on `dev` (30 Dec 2026): C-B2 (Version 0.2) in `notes/mission-2/architecture/contracts/bindings.md`; the symbols below in `spec/` as merged. |
| **Level** | Physical: what the base's oracle interface is built on, and where the schema language and the transport sit. |

## Question

What is the oracle hookup's physical form: the interface the base holds, with its own checks, or a tool's interface for questions and answers; and in which of the five places does any tool sit?

- **Serves.** C-B2 (Version 0.2): C-B2.1 (a batch of states in, one row per state, k finite non-negative measures, smaller being better), C-B2.2 (an outside oracle drops in unchanged), C-B2.3 and C-B2.4 (refusals at assembly and at each call), C-B2.5 (three answers told apart), C-B2.6 (a heavy, slow or remote engine binds through the interface alone), C-B2.7 and C-B2.8 (the oracle sees only its batch; the base holds that it never acts by where an answer goes, and that is the whole of its hold). Mission G7, R-12 and R-18 for the thin core.
- **Hard to undo.** Every game's oracles and the conformance suite are written against the form. A tool in the core would be a dependency of every game.
- **Not decided here.** The oracle's meaning: C-B2 binds an abstract question and answer, not a schema language or a transport (Mission G4, G7). Which actions need an estimate is C-K4's.
- **Physical choices this study answers or leaves** (grep `phase 3's|physical choice` over the contracts, then C-B2's own gaps): the oracle's cost bound (C-B5, point 14 of `adapter.md`: "the cost of the oracle is phase 3's to bound"), answered in part; the probe batch's source and the probe's sufficiency (C-B2 gap, point 19 of `bindings.md`), left; C-B5.10's gating on the role check, which is S4's and not C-B2's, so not taken here. The grep finds no hit inside C-B2's text.

## Sources

- Contracts, as read at `7142e125`: `notes/mission-2/architecture/contracts/bindings.md`, C-B2 (Version 0.2) with its revision 0.1 to 0.2 and point 19; `adapter.md`, C-B5 (Version 0.7), C-B5.10 and C-B5.11 and point 14; `couplings.md`, C-K3 (Version 0.3), C-K3.5 to C-K3.7, and C-K4 (Version 0.3).
- Symbols: `spec/logical/oracles.py::execute`, `spec/logical/oracles.py::consider`, `spec/logical/oracles.py::Scoped`, `spec/logical/oracles.py::OracleRaw`, `spec/logical/oracles.py::metric_process`, `spec/logical/oracles.py::Jobs`, `spec/logical/components.py::oracle_calls`, `spec/logical/declarations.py::Hooks`.
- The research record: `notes/mission-3/research/hookups.md`, the entry *oracle* (candidates, takes, departs, placement), pages read 2026-12-29; `notes/mission-3/research/README.md`, row Q3.
- Mission 2's study, an input under default 3: `notes/mission-2/architecture/trade-studies/oracles.md` (O1 and O2 carried; O3 and O4 not carried, see Alternatives). `notes/mission-2/research/RS3-oracle-interfaces.md`.
- His ruling on 4.6, 30 Dec 2026, 14:35, as `notes/mission-3/design/requests/4-hookups.md` and `work-packages/MISSION-3-decisions.md` record it (cited by time).
- Public pages and files read on 2026-12-30 for this study: https://modelcontextprotocol.io/specification/latest/server/tools ; https://pypi.org/project/jsonschema/ ; https://pypi.org/pypi/jsonschema/json (dependencies) ; https://github.com/kserve/open-inference-protocol and https://api.github.com/repos/kserve/open-inference-protocol/commits?per_page=1 (latest commit d49cc23f, 2025-05-12) ; https://api.github.com/repos/grpc/grpc/releases/latest (v1.86.1, 2026-12-14) ; https://raw.githubusercontent.com/grpc/grpc/master/LICENSE (Apache-2.0) ; https://grpc.io/docs/guides/deadlines/ ; https://grpc.io/docs/guides/status-codes/ . Carried from the research record, read 2026-12-29 (specification pages, not tools scored): https://json-schema.org/specification ; https://spec.openapis.org/oas/latest.html ; https://grpc.io/docs/what-is-grpc/introduction/ ; https://www.w3.org/TR/wot-thing-description11/ ; https://smt-lib.org/ .
- Gap: the `grpcio` package's own dependencies and the MCP Python SDK's were not read, so F's and D's criterion 7 cells rest on the generated-code and framing facts alone, and score that doubt low. No oracle was run, and no tool was installed.

## Alternatives

| Id | Option | Concretely | Licence; last release; read |
|---|---|---|---|
| A | **Own code, a structural interface with explicit checks** (carried from Mission 2's O1) | An oracle is any callable taking a batch and returning rows; the declaration holds names, version and acceptable range and a description of each input and output; the base checks the signature, any reported names, one probe call, and every output; three answers are typed; a per-call deadline is declared with the binding. No dependency | own code |
| B | **Own code, a base class** every oracle subclasses (carried O2) | The same checks, by inheritance | own code |
| C | **JSON Schema 2020-12 for the question and the answer, checked by the `jsonschema` package** (research candidate: JSON Schema) | The declaration carries a schema for each; the base validates each question and answer against it; the rest as A | spec: JSON Schema project, BSD-3-Clause and AFL-3.0, 2020-12 current, read 2026-12-29. Package: MIT; 4.26.0 on 2026-01-07; four runtime dependencies (`attrs`, `jsonschema-specifications`, `referencing`, `rpds-py`); read 2026-12-30 |
| D | **An MCP tool as the oracle interface** (research candidate: MCP tools) | An oracle is a tool with `inputSchema` and `outputSchema`; a malformed call is an error of the call (the page's "protocol error"), a failure inside is `isError` | Apache-2.0 for new code, CC-BY-4.0 documentation, MIT older (repository LICENSE, read 2026-12-29); revision 2026-07-28; read 2026-12-30 |
| E | **Open Inference Protocol** as the interface (research candidate) | Named, typed, shaped inputs and outputs, a metadata call, an echoed request id | Apache-2.0; no release tagged; latest commit 2025-05-12; read 2026-12-30 |
| F | **gRPC with Protocol Buffers** (research candidate) | A service defined once, typed request and response messages, generated stubs | Apache-2.0 (LICENSE file); v1.86.1 on 2026-12-14; read 2026-12-30 |

Read and not weighed as options of their own: OpenAPI 3.2.1 (2026-09-10, Apache-2.0) carries JSON Schema 2020-12 for each response, so it is C with an HTTP framing; Thing Description 1.1 (W3C Recommendation, 2023-12-05) only describes an action's input and output schemas and carries no check; SMT-LIB 2.7 (2026-09-09, no licence stated) is a solver language whose answer kinds were not confirmed on the pages read (research record). Mission 2's O3 (scikit-learn's estimator convention) and O4 (tradespace's oracle interface) are not in this round's research candidates and are not carried; each scored 2.5 or less against O1 for reasons that no ruling has moved.

## Criteria and weights

| Id | Criterion | Traces to | Weight |
|---|---|---|---|
| 1 | An oracle written outside byoo drops in unchanged | C-B2.2; mission G1 | 0.18 |
| 2 | Interface breaks refused at assembly, bad output at each call | C-B2.3, C-B2.4 | 0.18 |
| 3 | Cannot be determined, malformed output and a code failure told apart | C-B2.5 | 0.14 |
| 4 | Nothing in the interface requires or lets byoo assume that the oracle acts; the machine behind is named by no one | C-B2.7, C-B2.8; contract tests 4 and 5 | 0.12 |
| 5 | A value's meaning can be declared, not only its type | glossary *oracle*; contract test 2 | 0.10 |
| 6 | A heavy, slow, remote or later-answering engine binds through the interface | C-B2.6; contract test 6 | 0.10 |
| 7 | Thin core: no dependency, least code to keep | mission G7, R-12, R-18 | 0.18 |

The weights sum to 1.00.

## Scores

Scale 1 (poor) to 5 (good). Totals are weighted means (maximum 5).

| | A | B | C | D | E | F |
|---|---|---|---|---|---|---|
| 1 | 5: C-B2.2's test is a plain callable that assembles and runs | 1: C-B2.2 says no byoo metadata, and inheriting is byoo metadata | 4: C-B2.2 holds for the callable; the schemas must be written in JSON Schema (json-schema.org/specification) | 2: an oracle must be a tool with a name and an `inputSchema` (MCP tools page) | 2: a request names each input with name, shape and datatype (Open Inference Protocol repository) | 2: a service is defined in a `.proto` and called through generated stubs (grpc.io introduction) |
| 2 | 4: C-B2.3 and C-B2.4 are met directly; one probe call may refuse too few wrong oracles (point 19) | 4: the signature and probe checks of C-B2.3 are the same as A's; a class check adds none | 5: every question and answer is validated against its schema, besides A's own checks (MCP tools page: clients validate against the schema, the same mechanism) | 4: `outputSchema` is optional, and a server must conform where one is given (MCP tools page) | 3: a metadata call returns the declared inputs and outputs, with no probe call of C-B2.3 (repository README) | 4: typed request and response messages are enforced by the generated stubs (grpc.io introduction) |
| 3 | 5: C-B2.5 states the three types and its test plants each | 4: as A once the class is adopted (C-B2.5) | 3: a schema refuses a malformed answer; the other two types are own code (C-B2.5) | 3: a bad input value is a tool execution error (`isError`), the same channel as a failure inside (MCP tools page) | 2: an error is an HTTP error status with a message (research record, *takes*) | 4: INVALID_ARGUMENT, DEADLINE_EXCEEDED and UNAVAILABLE, and UNKNOWN or INTERNAL, map to the three types (grpc.io status codes) |
| 4 | 5: C-B2.7 holds: the call has no argument for an actor, a role or an actuator | 4: subclassing ties the oracle to byoo, with no hint of acting | 5: a schema names shapes only | 2: a tool is how an agent acts on outside services, and its read-only hints are untrusted (MCP tools page), so C-B2.8's hold cannot come from the interface | 4: a predictor answers questions a pipeline sends (research record, *departs*) | 4: a call and its reply, with no hint of acting (grpc.io introduction) |
| 5 | 3: a description beside each declared input and output, which no check reads (glossary *oracle*) | 3: as A | 3: descriptions are text no check reads (research record, *departs*) | 3: as C, descriptions only (MCP tools page) | 3: datatypes and shapes, no meaning (repository README) | 3: field names and comments only (grpc.io introduction) |
| 6 | 4: C-B2.6 passes late and never-answering stubs; a synchronous call can be abandoned, not stopped | 3: C-B2.6 holds, but a heavy engine must subclass | 4: as A | 4: a call may ask for more input and be retried; a lost reply may have run (MCP tools page) | 3: requests are answered in order, with no later answer (research record) | 5: a client deadline ends the wait with DEADLINE_EXCEEDED and the server is cancelled (grpc.io deadlines) |
| 7 | 5: the base's `dependencies = []` stays (`pyproject.toml`) | 5: as A | 2: four runtime dependencies (PyPI metadata, 2026-12-30) in the core | 2: a framing and an SDK in the core; the SDK's dependencies were not read (a gap, scored low) | 2: no release tagged and the last commit 2025-05-12 (GitHub, 2026-12-30), and a transport in the core | 1: a `.proto` compiler and generated code in the core (grpc.io introduction); the package's dependencies were not read (a gap, scored low) |
| **Total** | **4.52** | **3.44** | **3.70** | **2.80** | **2.62** | **3.10** |

Carried and rescored. A and B come from Mission 2's O1 and O2; their criteria are now C-B2's clauses and a thin-core criterion, so their totals differ from Mission 2's 4.50 and 3.55. No cell of A or B moved for a ruling except criterion 4, which gains his ruling of 30 Dec 2026, 14:35 (4.6): the base's whole hold is where an answer goes (C-B2.8), which A, B and C meet and D, a tool for acting on outside services, does not help with.

## Robustness

Method (rerunnable, script in scratch, not kept). Seed 4, with the standard library's `random.Random(seed)` for both draw sets. Single-weight sweep: each weight runs from 0 to 1, the other six keep their proportions and rescale, totals are recomputed from the Scores table, and a flip point is where another option first leads (a tie is not a lead; checked on a 0.00001 step, and C2's solved exactly). Random weights: a fresh `random.Random(4)`; for each of 20,000 draws, `expovariate(1.0)` once per criterion in table order, normalised. Cell shifts: a fresh `random.Random(4)`; for each of 20,000 draws, for each option in table order, for each criterion in table order, `choice((-1, 0, 1))` added and clipped to 1 to 5, at the base weights. In both a tie among leaders shares the draw equally. Shares are to one decimal place.

A leads C by 0.82 at the base weights (4.52 against 3.70); F is third at 3.10.

| Criterion (base) | Flip point of the leader (A) |
|---|---|
| 1 (0.18) | none in 0 to 1 |
| 2 (0.18) | above 0.5495, C leads |
| 3 (0.14) | none in 0 to 1 |
| 4 (0.12) | none in 0 to 1 (at 1, A and C tie at 5) |
| 5 (0.10) | none in 0 to 1 (at 1, all six tie at 3) |
| 6 (0.10) | above 0.6281, F leads |
| 7 (0.18) | none in 0 to 1 (at 1, A and B tie at 5) |

- **Random weights** (20,000 draws, seed 4): A 94.8%, C 4.1%, F 1.1%, B 0.0%, D 0.0%, E 0.0%.
- **Cell shifts** (20,000 draws, seed 4): A 96.9%, C 2.5%, B 0.6%, D 0.0%, E 0.0%, F 0.0%.
- **One cell alone** never flips it: A's cell lowered by a point on any criterion leaves A at 4.34 or above against C at 3.70, and C's cell raised by a point leaves C at 3.88 or below.
- **What reopens it.** A weight on strict schema checking (criterion 2) above 0.5495 puts C first; a weight on late and remote answers (criterion 6) above 0.6281 puts F first. The cell most open to doubt is A's criterion 2: a signature check and one probe call may refuse too few wrong oracles (C-B2's point 19). At 3 there, A is at 4.34 and still first.

## Recommendation

**Own code (A), in the core: the oracle interface as C-B2 states it, with the checks written by hand and no dependency.** Place: the core. The core holds the declared form of a question and an answer and the checks of C-B2.3 and C-B2.4; it names no schema language and no transport (mission G7, R-12). A lighter tool would not do: none is lighter than a callable and a few checks, and every tool read adds a dependency (C, D, E, F) or fixes a framing the contract leaves free (D, E, F). A tool in the core therefore has no shown absence of a lighter route, and none is chosen.

**The tool that came closest: JSON Schema with the `jsonschema` package (C), 3.70.** It leads A on criterion 2 only. It would flip the choice if the base already carried the package (criterion 7 for C at 5, giving 4.24) and A's criterion 2 fell to 2 because the probe proved too weak (A at 4.16); or if criterion 2's weight passed 0.5495. gRPC (F) would lead only above weight 0.6281 on criterion 6.

**Where tools sit, for the ACE's call.** A schema language and a transport are a component's own dependencies (hookups.md, placement). Choice C survives there: a game whose oracle is reached over a wire, or whose answers its author wants validated against JSON Schema, may do so inside the oracle component, and the base needs nothing from it; the study's total for C is the cost of putting it in the core, not of having it. MCP as the adapter's own use is S12's.

**The cost bound (adapter.md point 14), answered in part.** The bound on one oracle call is a deadline declared with the binding (beside `spec/logical/declarations.py::Hooks`'s `latency`) and enforced where the rig calls the oracle (`spec/logical/components.py::oracle_calls`); when it passes, the answer is cannot be determined (C-B2.5, C-B2.6). Own code with the standard library; no dependency. It limits the wait, not the work: a synchronous call cannot be stopped from outside, so the wrapper abandons it and the engine may still run (the custodian's provisioning, C-B2.8). The bound on the number of calls in a listing, and whether a listing computes every row's estimate at once or on request, is left: it is C-B5.11's and the adapter's, unmeasured (`adapter.md`, "the resolved cost of an estimate across a listing: unmeasured"), and goes to S12 and S4 to hold. C-B5.10's gating on the role check is S4's.

**Left.** The probe batch's source and the probe's sufficiency (point 19; the game author's batch, or states built from the declared input names) are left to the first conformance test of phase 4, which has code to prototype on; the lean is the game author's batch with a built one as the fallback, since a built state may not satisfy the world model's constraints.

### Findings

1. **C-B2.1's form is not the form `spec/` takes (incomplete).** C-B2.1 and the Interface say an oracle takes a batch of states and returns `(n_states, k)`; the specification's oracle call is `spec/logical/components.py::oracle_calls`, whose measures take one mapping of inputs and return one value, and whose process hook takes `spec/logical/oracles.py::Scoped` and returns one output per item. No batch form, no assembly probe and no finiteness or sign check exist (only `metrics_of` refuses a measure whose condition gives none). Why it matters: the contract's tests (C-B2.1, C-B2.3, C-B2.4) cannot be written against the specification as it is. Whether the contract or the specification moves is his or the ACE's call; here the study assumes the contract.
2. **C-B2.5's "cannot be determined" has no type in the oracle path of `spec/`.** `Scoped` to `OracleRaw` holds one output per item, and a failure is a raised exception; `Jobs.ask` answers an unknown ticket with the string "unknown job". Neither is the typed result C-B2.5 asks for.
3. **The title and the clauses read two senses of "oracle" (wording).** The title is kept in its older sense (the measure's computation) and C-B2.8 reads the glossary's sense, as C-B2's revision note says; C-B2.1 to C-B2.4 are the older sense, while `spec/logical/oracles.py::execute` is the glossary's. The contract holds both, so a reader may take the probe call to apply to an execute's oracle, where it has no states to probe. No change is asked; a later contract revision may split the two.

## Losing options and what would reopen them

- **B (base class).** Reopen if outside oracles prove to be written to byoo anyway, or if the probe proves too weak and membership of a class is the only reliable check.
- **C (JSON Schema in the core).** Reopen if the ACE rules that the base itself must validate meaning-bearing schemas, which weights criterion 2 above 0.5495; or if a game family wants one schema language for oracles and couplings alike, when the dependency's cost spreads over both (S7's question).
- **D (MCP as the interface).** Reopen if the oracle's hosting is decided to be always an MCP server, so that D's framing is already paid for in the adapter; the typed answer and the hold of C-B2.8 would still be the base's own.
- **E (Open Inference Protocol).** Reopen if its repository releases and the production machine-learning pipeline becomes the main oracle host; then the adapter, not the core, maps to it.
- **F (gRPC).** Reopen if a hosted oracle needs streaming or deadlines the standard library cannot give, and then as the component's dependency.
