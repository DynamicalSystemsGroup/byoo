# Trade study S10: the oracle

| | |
|---|---|
| **Status** | WP28 study S10, a record of deliverable D-1 (`work-packages/WP28-scope-of-work.md`; mission R-18). A recommendation for the ACE's call, logged in `work-packages/WP28-decisions.md`. |
| **Commit read** | `7142e125` on `dev` (30 Dec 2026): C-B2 (Version 0.2) in `notes/mission-2/architecture/contracts/bindings.md`; the symbols below in `spec/` as merged. |
| **Level** | Physical: what the base's oracle interface is built on, and where the schema language and the transport sit. |

**Two senses of "oracle".** In this study "an oracle taking a batch" in the Alternatives prose and in criteria 1 to 3 means the measure's computation, which C-B2 describes (the retired sense: C-B2.8 keeps the title only). The glossary's oracle, a machine outside the game that answers an execute, is the sense of criterion 4 and of C-B2.7 and C-B2.8. The two are not mixed inside a cell.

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
- Read 2026-12-30, the packages a tool would bring: https://pypi.org/pypi/grpcio/json and https://pypi.org/project/grpcio/ (grpcio 1.86.1, Apache-2.0, released 2026-12-14; its only runtime requirement is `typing-extensions~=4.12`, and the extra `protobuf` pulls in `grpcio-tools`, which brings protobuf and the compiler); https://pypi.org/pypi/mcp/json and https://pypi.org/project/mcp/ (mcp 2.4.1, MIT, released 2026-12-23; fourteen distinct unconditional runtime packages: `anyio`, `httpx2`, `jsonschema`, `mcp-types`, `opentelemetry-api`, `pydantic`, `pyjwt`, `python-multipart`, `pywin32` (Windows only), `sse-starlette`, `starlette`, `typing-extensions`, `typing-inspection`, `uvicorn`).
- No oracle was run, and no tool was installed.

**Re-read after WP27's acceptance (`47c866fd7`).** Commit read: `7142e125`. `git diff 7142e125 47c866fd7 --stat` on the cited files: `bindings.md` +9 -7 (all in C-B1 and its points; C-B2, its revision 0.1 to 0.2 and point 19 are untouched); `adapter.md` +8 -6; `components.py` +54 -21; `couplings.md`, `oracles.py` and `declarations.py` unchanged. Changes that bear, and why none moves a cell: `adapter.md` says *status* for a write's declared status in C-B5.15 and its Rests on and Refusals lines, a word and no meaning, and C-B5.10, C-B5.11 and point 14 (the clauses cited) are unchanged; `components.py` changed in `intake` (the spent identity, U5), `state_check` (a failed condition or forecast is cannot be determined, with the reason), `advance` and `raise_events` (receipts, U5b), `Custodian` and `board` (the persistence component removed, U7), while `oracle_calls` and `Raw` stand as read, so the oracle's call, its three typed answers and its deadline are as scored. No cell, weight, total, sweep or draw moved; no script was run for a rescore, and the recommendation stands. Versions cited have risen since: C-B5 read at 0.7, now 0.8 (the status wording only), noted and not rewritten; C-B2 stays 0.2, C-K3 and C-K4 stay 0.3. No finding is resolved or opened by WP27.

## Alternatives

| Id | Option | Concretely | Licence; last release; read |
|---|---|---|---|
| A | **Own code, a structural interface with explicit checks** (carried from Mission 2's O1) | An oracle (the measure's computation) is any callable taking a batch and returning rows; the declaration holds names, version and acceptable range and a description of each input and output; the base checks the signature, any reported names, one probe call, and every output; three answers are typed; a per-call deadline is declared with the binding. No dependency | own code |
| B | **Own code, a base class** every oracle subclasses (carried O2) | The same checks, by inheritance | own code |
| C | **JSON Schema 2020-12 for the question and the answer, checked by the `jsonschema` package** (research candidate: JSON Schema) | The declaration carries a schema for each; the base validates each question and answer against it; the rest as A | spec: JSON Schema project, BSD-3-Clause and AFL-3.0, 2020-12 current, read 2026-12-29. Package: MIT; 4.26.0 on 2026-01-07; four runtime dependencies (`attrs`, `jsonschema-specifications`, `referencing`, `rpds-py`); read 2026-12-30 |
| D | **An MCP tool as the oracle interface** (research candidate: MCP tools) | An oracle is a tool with `inputSchema` and `outputSchema`; a malformed call is an error of the call (the page's "protocol error"), a failure inside is `isError` | Specification: Apache-2.0 for new code, CC-BY-4.0 documentation, MIT older (repository LICENSE, read 2026-12-29); revision 2026-07-28. Package `mcp`: MIT, 2.4.1, 2026-12-23. Read 2026-12-30 |
| E | **Open Inference Protocol** as the interface (research candidate) | Named, typed, shaped inputs and outputs, a metadata call, an echoed request id | Apache-2.0; no release tagged; latest commit 2025-05-12; read 2026-12-30 |
| F | **gRPC with Protocol Buffers** (research candidate) | A service defined once, typed request and response messages, generated stubs | Apache-2.0 (LICENSE file); v1.86.1 on 2026-12-14; package `grpcio` 1.86.1, Apache-2.0, 2026-12-14. Read 2026-12-30 |

Read and not weighed as options of their own: OpenAPI 3.2.1 (2026-09-10, Apache-2.0) carries JSON Schema 2020-12 for each response, so it is C with an HTTP framing; Thing Description 1.1 (W3C Recommendation, 2023-12-05) only describes an action's input and output schemas and carries no check; SMT-LIB 2.7 (2026-09-09, no licence stated) is a solver language whose answer kinds were not confirmed on the pages read (research record). Mission 2's O3 (scikit-learn's estimator convention) and O4 (tradespace's oracle interface) are not in this round's research candidates and are not carried; each scored 2.5 or less against O1 for reasons that no ruling has moved. Its O5 (a bare callable, 3.30) is not carried because it lacks C-B2.3's assembly checks, so it is a subset of A.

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
| 2 | 4: C-B2.3 and C-B2.4 are met directly; one probe call may refuse too few wrong oracles (point 19) | 4: the signature and probe checks of C-B2.3 are the same as A's; a class check adds none | 5: every question and answer is validated against its schema, besides A's own checks (json-schema.org/specification: a schema validates an instance, the `jsonschema` package's job) | 4: `outputSchema` is optional, and a server must conform where one is given (MCP tools page) | 3: a metadata call returns the declared inputs and outputs, with no probe call of C-B2.3 (repository README) | 4: typed request and response messages are enforced by the generated stubs (grpc.io introduction) |
| 3 | 5: C-B2.5 states the three types and its test plants each | 4: as A once the class is adopted (C-B2.5) | 5: a schema refuses a malformed answer, and the other two types are the same own code as A's (C-B2.5), so C meets the clause as A does | 3: a bad input value is a tool execution error (`isError`), the same channel as a failure inside (MCP tools page) | 2: an error is an HTTP error status with a message (research record, *takes*) | 4: INVALID_ARGUMENT, DEADLINE_EXCEEDED and UNAVAILABLE, and UNKNOWN or INTERNAL, map to the three types (grpc.io status codes) |
| 4 | 5: C-B2.7 holds: the call has no argument for an actor, a role or an actuator | 4: subclassing ties the oracle to byoo, with no hint of acting | 5: a schema names shapes only | 2: a tool is how an agent acts on outside services, and its read-only hints are untrusted (MCP tools page), so C-B2.8's hold cannot come from the interface | 4: a predictor answers questions a pipeline sends (research record, *departs*) | 4: a call and its reply, with no hint of acting (grpc.io introduction) |
| 5 | 3: a description beside each declared input and output, which no check reads (glossary *oracle*) | 3: as A | 3: `enum`, `const` and `$id` fix and name a value's set, but what a value means (a unit, a reading) stays prose that no check reads (research record, *departs*); kept at 3, since the glossary's "schema or data dictionary" asks for meaning and a set of values is not that; at 4, C totals 4.08 and A still leads by 0.44 | 3: as C, descriptions only (MCP tools page) | 3: datatypes and shapes, no meaning (repository README) | 3: field names and comments only (grpc.io introduction) |
| 6 | 4: C-B2.6's late stub passes, and its never-answering stub gives cannot be determined given the deadline of finding 1; a synchronous call can be abandoned, not stopped | 3: C-B2.6 holds, but a heavy engine must subclass | 4: as A | 4: a call may ask for more input and be retried; a lost reply may have run (MCP tools page) | 3: requests are answered in order, with no later answer (research record) | 5: a client deadline ends the wait with DEADLINE_EXCEEDED and the server is cancelled (grpc.io deadlines) |
| 7 | 5: the base's `dependencies = []` stays (`pyproject.toml`) | 5: as A | 2: four runtime dependencies (PyPI metadata, 2026-12-30) in the core | 1: the `mcp` package, with fourteen distinct runtime packages (PyPI metadata, 2026-12-30), in the core | 2: no release tagged and the last commit 2025-05-12 (GitHub, 2026-12-30), and a transport in the core | 2: `grpcio` itself needs only `typing-extensions`, but generated code needs the `protobuf` extra, which brings `grpcio-tools`, protobuf and the compiler (PyPI metadata, 2026-12-30; grpc.io introduction) |
| **Total** | **4.52** | **3.44** | **3.98** | **2.62** | **2.62** | **3.28** |

Carried and rescored. A and B come from Mission 2's O1 and O2; their criteria are now C-B2's clauses and a thin-core criterion, so their totals differ from Mission 2's 4.50 and 3.55. No cell of A or B moved for a ruling except criterion 4, which gains his ruling of 30 Dec 2026, 14:35 (4.6): the base's whole hold is where an answer goes (C-B2.8), which A, B and C meet and D, a tool for acting on outside services, does not help with.

## Robustness

Method (rerunnable, script in scratch, not kept). Seed 4, with the standard library's `random.Random(seed)` for both draw sets. Single-weight sweep: each weight runs from 0 to 1, the other six keep their proportions and rescale, totals are recomputed from the Scores table, and a flip point is where another option first leads (a tie is not a lead; checked on a 0.00001 step, and C2's solved exactly). Random weights: a fresh `random.Random(4)`; for each of 20,000 draws, `expovariate(1.0)` once per criterion in table order, normalised. Cell shifts: a fresh `random.Random(4)`; for each of 20,000 draws, for each option in table order, for each criterion in table order, `choice((-1, 0, 1))` added and clipped to 1 to 5, at the base weights. In both a tie among leaders shares the draw equally. Shares are rounded half up from the exact counts (count / 200); no share sits on a half.

A leads C by 0.54 at the base weights (4.52 against 3.98); F is third at 3.28; D and E tie at 2.62.

| Criterion (base) | Flip point of the leader (A) |
|---|---|
| 1 (0.18) | none in 0 to 1 |
| 2 (0.18) | above 0.4675, C leads |
| 3 (0.14) | none in 0 to 1 (at 1, A and C tie at 5) |
| 4 (0.12) | none in 0 to 1 (at 1, A and C tie at 5) |
| 5 (0.10) | none in 0 to 1 (at 1, all six tie at 3) |
| 6 (0.10) | above 0.5982, F leads |
| 7 (0.18) | none in 0 to 1 (at 0, A and C tie at 4.41; at 1, A and B tie at 5) |

- **Random weights** (20,000 draws, seed 4): A 86.5%, C 12.3%, F 1.2%, B 0.0%, D 0.0%, E 0.0%.
- **Cell shifts** (20,000 draws, seed 4): A 90.2%, C 9.2%, B 0.4%, F 0.1%, D 0.0%, E 0.0%.
- **One cell alone** never flips it: A's cell lowered by a point on any criterion leaves A at 4.34 or above against C at 3.98, and C's cell raised by a point leaves C at 4.16 or below (F's, 3.46 or below).
- **What reopens it.** A weight on strict schema checking (criterion 2) above 0.4675 puts C first; a weight on late and remote answers (criterion 6) above 0.5982 puts F first. The cell most open to doubt is A's criterion 2: a signature check and one probe call may refuse too few wrong oracles (C-B2's point 19). At 3 there, A is at 4.34 and still first.

## Recommendation

**Own code (A), in the core: the oracle interface as C-B2 states it, with the checks written by hand and no dependency.** Place: the core. The core holds the declared form of a question and an answer and the checks of C-B2.3 and C-B2.4; it names no schema language and no transport (mission G7, R-12). A lighter tool would not do: none is lighter than a callable and a few checks, and every tool read adds a dependency (C, D, E, F) or fixes a framing the contract leaves free (D, E, F). A tool in the core therefore has no shown absence of a lighter route, and none is chosen.

**The tool that came closest: JSON Schema with the `jsonschema` package (C), 3.98.** It leads A on criterion 2 only and ties it on criterion 3. It would flip the choice if the base already carried the package (criterion 7 for C at 5, giving 4.52, a tie with A) and any one of A's cells fell by a point, for example criterion 2 because the probe proved too weak (A at 4.34 or above, C first); or if criterion 2's weight passed 0.4675. gRPC (F), 3.28, would lead only above weight 0.5982 on criterion 6 (deadlines that cancel the work).

**Where tools sit, for the ACE's call.** A schema language and a transport are a component's own dependencies (hookups.md, placement). Choice C survives there: a game whose oracle is reached over a wire, or whose answers its author wants validated against JSON Schema, may do so inside the oracle component, and the base needs nothing from it; the study's total for C is the cost of putting it in the core, not of having it. MCP as the adapter's own use is S12's.

**The cost bound (adapter.md point 14), answered in part.** One call's bound is a deadline after which the answer is cannot be determined (C-B2.5, C-B2.6). The mechanism, own code with the standard library, is to run the call in a daemon thread and stop waiting at the deadline. The caveats are real: an abandoned wait leaves the call running; a pool worker (`concurrent.futures`) is joined at interpreter exit, so a never-answering oracle can hang shutdown, which is why a daemon thread is named; only a separate process can be killed, which conflicts with C-B2.8's "the base watches none of it", so the base does not use one; a late answer from an abandoned call is discarded and never reaches the base as a value; each abandoned call leaves a thread running, so repeated hangs accumulate; and an oracle tied to its calling thread cannot be run this way. A deadline declared with the binding is a new declaration field: C-B2 has none, and `spec/logical/declarations.py::Hooks` has only `latency`, "immediate" or "later". It is recorded as finding 1 for a ruling and not designed further here. The bound on the number of calls in a listing, and whether a listing computes every row's estimate at once or on request, is left: it is C-B5.11's and the adapter's, unmeasured (`adapter.md`), and goes to S12 and S4. C-B5.10's gating on the role check is S4's.

**Left.** The probe batch's source and the probe's sufficiency (point 19; the game author's batch, or states built from the declared input names) are left to the first conformance test of phase 4, which has code to prototype on; the lean is the game author's batch with a built one as the fallback, since a built state may not satisfy the world model's constraints.

### Findings

1. **A deadline is an addition to C-B2.6 (proposed, for the ruling).** C-B2.6 says a never-answering engine gives cannot be determined but states no bound and no field that declares one; adapter.md point 14 leaves "the cost of the oracle" to phase 3. The study proposes a per-call deadline declared with the binding, with the caveats of the paragraph above. This goes to him as a request; the study does not decide it (R-4, R-10).
2. **The specification lags C-B2 (a phase 4 input, not a contract finding).** `spec/logical/oracles.py::metric_process` takes `Scoped`, whose items are the batch, and returns for each item a `(now, as_if)` pair, or None for a refused item, which is C-B2.1's one-answer-per-state shape at the process hook but not a bare row. The gaps are: no assembly probe and no signature check (C-B2.3); `spec/logical/declarations.py::nonneg` refuses NaN and negatives but lets +inf through (C-B2.4); a wrong measure count raises `ValueError` from `zip(strict=True)` in `spec/logical/oracles.py::metrics_of`, the only place that checks the output's count (the `zip` in `metric_process` pairs measures with inputs), where C-B2.4 wants a refusal typed malformed measure output; and the measures take one mapping and not a batch of states.
3. **"Cannot be determined" has no oracle type in the specification (a spec gap; C-B2.5 is clear).** `spec/logical/oracles.py::OracleRaw` holds one output per item and a failure is a raised exception; `spec/logical/oracles.py::Jobs` answers an unknown ticket with the string "unknown job". `spec/logical/declarations.py::Undetermined` already exists for guards and is the natural type to reuse.

## Losing options and what would reopen them

- **B (base class).** Reopen if outside oracles prove to be written to byoo anyway, or if the probe proves too weak and membership of a class is the only reliable check.
- **C (JSON Schema in the core).** Reopen if the ACE rules that the base itself must validate meaning-bearing schemas, which weights criterion 2 above 0.4675; or if a game family wants one schema language for oracles and couplings alike, when the dependency's cost spreads over both (S7's question).
- **D (MCP as the interface).** Reopen if the oracle's hosting is decided to be always an MCP server, so that D's framing is already paid for in the adapter; the typed answer and the hold of C-B2.8 would still be the base's own.
- **E (Open Inference Protocol).** Reopen if its repository releases and the production machine-learning pipeline becomes the main oracle host; then the adapter, not the core, maps to it.
- **F (gRPC).** Reopen if late and remote answers dominate (criterion 6 above 0.5982), or if a hosted oracle needs deadlines that cancel the server's work, which the standard library cannot give; then as the component's dependency, since `grpcio` needs only `typing-extensions` without generated code.
