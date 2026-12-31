# Trade study S11: the logs' interface

| | |
|---|---|
| **Status** | WP28 study S11, a record of deliverable D-1 (`work-packages/WP28-scope-of-work.md`; R-1 to R-3, R-7, R-8, R-10). A recommendation for the ACE's call, logged in `work-packages/WP28-decisions.md`. No dependency is added and no contract or `spec/` file is edited. |
| **Commit read** | `54ec4ca7b` on `dev`, 31 Dec 2026, which holds WP27-U8 at `5949dc5c`: C-B3 (Version 0.5) in `notes/mission-2/architecture/contracts/bindings.md`; C-P4 (Version 0.3) in `parts.md`; C-B5 (Version 0.7) in `adapter.md`; the symbols below in `spec/` and `tests/` as merged. |
| **Side** | After WP27-U8, the unit that made the call's line. S5 (the ledger) is written beside this study and owns the `Envelope` and the chain; nothing here touches them. |
| **Level** | Logical, with the physical options named because they are what is compared. |

## Question

How does the base hand the custodian's tooling its one line per call: on what seam, in what byte form, at what bound, on which clock, to which destination, and what does an adapter do when the sink fails; and does any tool belong in the core for it?

- **Serves.** C-B3.16 (the five operations give exactly one line per call, bounded, with the time, operation, case, kinds and entry hash and no value or credential; the bound and byte form are "physical choices, not made here"), C-B3.17 (no log store: what is written for the logs is the call's line, handed out, never read back), C-B3.13 (a pipeline that cannot be reached is cannot be determined, never a silent drop), C-P4 (Version 0.3: C-P4.1 the base logs what the ledger slot says; C-P4.6 only writes) and C-B5.18 (logging is the last step on every path; the result carries the log outcome beside the move's state). Mission R-17 and G7, R-12, R-18.
- **Hard to undo.** The line's byte form is what the custodian's collectors parse; a change after lines are kept is a second era to read. The seam's type is what every adapter binds.
- **Physical choices this study answers or leaves (R-3).** The bound's value and the line's byte form: C-B3.16, the index's row "The bound and the byte form of the call's line (S11)". Answered in the Recommendation.
- **Questions WP27-U8's review left here.** (1) the clock the line shows; (2) game-declared refusal kinds; (3) the log's destination (S12 and S13 take it, R-7); (4) what an adapter does when the sink fails. Answered in the Recommendation; each has its own heading.
- **For Q4's seam (R-8).** S11 supplies the emit option and the call's line; the Recommendation's heading "For Q4's seam" gives one answer for each of tests 4, 6 and 7 of the CA/CP entry (`notes/mission-3/research/gaps.md`).
- **Not decided here.** The envelope, its hash and the chain (S5); the five operations' set and their adapters (S12); the image (S13); collectors, stores and retention, which are the custodian's tooling (C-B3.6 to C-B3.12, moved).
- **Carried from Mission 2** (default 3). `notes/mission-2/architecture/trade-studies/logging-form.md` weighed the ledger's envelope, hash and store (CloudEvents plus a chain, D, 3.95), a question the rulings of 30 Dec (14:35, 5.1 and 5.2) split: the envelope and chain went to S5 and the store to the custodian. What stays here is its criterion L2 (readable by another data product without byoo) and L6 (versioned, swappable), and its source reading of CloudEvents and OpenTelemetry (RS4 findings 2 and 3, two clocks). Its cells are not copied: the alternatives are different (a line, not an event).

## Sources

- Contracts, as read at `54ec4ca7b`: `notes/mission-2/architecture/contracts/bindings.md` (C-B3: the Interface's "append and the line", C-B3.13, C-B3.14, C-B3.16, C-B3.17, with the moved clauses C-B3.6 to C-B3.12); `parts.md` (C-P4.1, C-P4.6); `adapter.md` (C-B5.18, C-B5.1); `README.md` of that folder, section 5 (the refusal types).
- Symbols, as merged at `5949dc5c`: `spec/functional/base.py::call_line`, `spec/functional/base.py::LINE_BOUND`, `spec/functional/base.py::CASE_CUT`, `spec/functional/base.py::KINDS`, `spec/functional/base.py::OPERATIONS`, `spec/functional/base.py::instant`; `spec/logical/listing.py::run_with_listing`, `spec/logical/listing.py::run_read`, `spec/logical/listing.py::listed`; `spec/logical/components.py::Custodian`; `spec/logical/clock.py::ClockSensor`, `spec/logical/clock.py::Stamper`. Tests read: `tests/functional/test_functional_call_line.py`, `tests/logical/test_logical_call_line.py`, `tests/support/sink.py::Sink`.
- The research record: `notes/mission-3/research/gaps.md#the-logs-interface` (tests 1 to 6, candidates, takes, departs, placement), pages read 2026-12-29; `notes/mission-3/research/README.md`, rows F5 and Q4; the CA/CP entry's seven tests in the same file. `docs/vocabulary/glossary.md`: *logs*, *facilities*, *verification*.
- Mission 2's input: `notes/mission-2/architecture/trade-studies/logging-form.md`.
- Public pages read on 2026-12-31 for this study:
  - structlog: https://pypi.org/pypi/structlog/json (26.1.0, 2026-06-06, MIT OR Apache-2.0; `requires_dist`: `typing-extensions` for Python below 3.11) ; https://www.structlog.org/en/stable/processors.html (TimeStamper and JSONRenderer built in; the page mentions no truncation or redaction; only `DropEvent` is said to drop silently).
  - OpenTelemetry for Python: https://pypi.org/pypi/opentelemetry-sdk/1.46.2/json (1.46.2, uploaded 2026-12-17, Apache-2.0; requires `opentelemetry-api` 1.46.2, `opentelemetry-semantic-conventions` and `typing-extensions`) ; https://opentelemetry.io/docs/languages/python/ (Logs: Development; Traces and Metrics: Stable) ; https://opentelemetry.io/docs/specs/otel/logs/data-model/ (Timestamp optional; ObservedTimestamp set when the event is observed by the collecting code; no size limit stated).
  - Python standard library `logging`: https://docs.python.org/3/library/logging.html (the 3.15.3 documentation, updated 2026-12-30; PSF licence; no release to date: it ships with Python). Facts: with no handler found, a record goes to `lastResort`, a stderr handler at WARNING; `Handler.handleError` is called when `emit()` raises, and with `raiseExceptions` False errors are silently ignored; loggers are process-wide by name.
  - CloudEvents: https://github.com/cloudevents/spec/blob/main/cloudevents/formats/json-format.md (a structured JSON event is one object whose members are the attributes; no size limit stated); licence Apache-2.0 and the v1.0.2 date as the research record read them 2026-12-29, not re-read.
  - RFC 5424: https://www.rfc-editor.org/rfc/rfc5424 (Proposed Standard, March 2009; header in seven-bit ASCII; receivers MUST accept 480 octets and SHOULD accept 2048).
  - JSON Lines: https://jsonlines.org/ (UTF-8, one JSON value a line, `\n` ends it; no licence found, research record 2026-12-29).
  - The Twelve-Factor App: https://12factor.net/logs (the app writes its stream unbuffered to stdout; the environment captures and routes it).
  - POSIX: https://pubs.opengroup.org/onlinepubs/9799919799/functions/write.html (a write of PIPE_BUF bytes or fewer to a pipe is atomic) ; https://pubs.opengroup.org/onlinepubs/9799919799/basedefs/limits.h.html (the minimum `_POSIX_PIPE_BUF` is 512). Issue 8, IEEE Std 1003.1-2024.
  - MCP, stdio transport: https://modelcontextprotocol.io/specification/2026-07-28/basic/transports/stdio.md (the server writes only MCP messages to stdout and MAY write UTF-8 logging to stderr).
- No tool was installed or run; probes of the merged `call_line` ran in scratch (`/private/tmp/claude-501/s/658110908725/scratchpad/logs/`). No private source opened.

## Alternatives

All seven put the line through one seam at the end of a call. They differ in the seam's type and the line's form, which are one decision, since a form fixes what a seam can carry.

| Id | Option | Concretely | Licence; last release; read |
|---|---|---|---|
| A | **Own code, as merged** | `call_line` builds `time=... op=... case=... kinds=a,b hash=...` (ASCII); the seam is a `Callable[[str], None]` named `sink`, given by the caller, none by default (`spec/logical/listing.py::run_with_listing`) | own code |
| B | **Own code, a JSON object a line** | As A, with the line one JSON object (`json.dumps`, ASCII-escaped, `\n` ends it: JSON Lines framing); same callable seam | own code (JSON Lines page: no licence found) |
| C | **Standard library `logging`** (research candidate) | The base calls a `logging.Logger` by a fixed name with the line as the message; the custodian attaches handlers; no handler, no line kept | PSF-2.0 (docs); ships with Python 3.15.3, docs 2026-12-30; read 2026-12-31 |
| D | **structlog** (research candidate) | A bound logger with processors; the base passes the kinds, case and hash as event keys, rendered by `JSONRenderer` | MIT OR Apache-2.0; 26.1.0 on 2026-06-06; read 2026-12-31 |
| E | **OpenTelemetry Python SDK, logs** (research candidate) | The base emits a log record (Timestamp, Body, Attributes) through the SDK's logger provider; the custodian binds an exporter | Apache-2.0; 1.46.2 on 2026-12-17; read 2026-12-31 |
| F | **CloudEvents, JSON a line** (research candidate) | Own code builds one structured JSON event a call (`specversion`, `id`, `source`, `type`, `time`, `subject`; kinds and hash as extensions); callable seam | Apache-2.0 (research record); v1.0.2; read 2026-12-29, the JSON format page 2026-12-31 |
| G | **RFC 5424 syslog line** (research candidate) | Own code writes `<PRI>1 TIMESTAMP HOSTNAME APP-NAME PROCID MSGID - MSG`, the message the A form; callable seam | IETF Proposed Standard, 2009-03; read 2026-12-31 |

Read and not scored as options: the Twelve-Factor page and the POSIX pages are rules for the destination and the bound (the Recommendation), not tools. MCP's own logging notification (`notifications/message`) reaches the client, who is a player or an agent, and the logs are the custodian's; it is no destination here. Mission 2's store (files, partitions, a chain) is the custodian's tooling since 30 Dec (14:35, 5.2) and is not an option.

## Criteria and weights

| Id | Criterion | Traces to | Weight |
|---|---|---|---|
| 1 | One line a call, bounded for any input, no value and no credential, never raising on what a result carries | C-B3.16; C-B5.18; research test 4 | 0.20 |
| 2 | No store and no line without a sink; an emulated sink receives every line, one per rig | C-B3.17, C-P4.6; mission R-17, R-13; research test 5 | 0.15 |
| 3 | Last step; a failing sink cannot lose the result and the outcome is reported as cannot be determined | C-B5.18, C-B3.13 | 0.15 |
| 4 | A collector reads a line without byoo's own grammar | mission R-17; research tests 1, 2 | 0.10 |
| 5 | Thin core: no dependency, least code and upkeep | mission G7, R-12, R-18; research test 6 | 0.20 |
| 6 | The form is versioned or mapped at the custodian's edge without touching the base | C-B3.14 (for the envelope); research "Departs" | 0.10 |
| 7 | Two times, when the call happened and when it was recorded | research test 3; C-B3 Interface (the envelope's time) | 0.10 |

The weights sum to 1.00.

## Scores

Scale 1 (poor) to 5 (good). Totals are weighted means (maximum 5).

| | A | B | C | D | E | F | G |
|---|---|---|---|---|---|---|---|
| 1 | 5: `call_line` escapes and cuts the case, closes the kinds (`KINDS`, else `other`), drops a bad hash, and holds `LINE_BOUND` for any input; the merged tests insert newlines, surrogates, secrets and 40 kinds (`test_functional_call_line.py`) | 4: the same inputs reach it; the bound must be met over the encoded object, whose quotes and keys take about 35 characters more, and the encoder must be shown not to raise on a lone surrogate | 4: the line is A's, so the same; but a handler or formatter the custodian attaches can wrap it or span lines, so "one line, within the bound" holds where the base makes it and not where it lands (the logging page) | 3: the event keys are the base's, so the rules are its own processor; no truncation or redaction is on the processors page, and a renderer prints any value it is handed | 3: attributes are typed values the base must filter; the data model states no size limit; the same filter is own code | 4: the same inputs; the bound over about 340 characters of object (probe), room for fewer kinds | 4: the same inputs; a 480-octet receiver minimum (RFC 5424) leaves the message less than 480 after the header |
| 2 | 5: `sink=None` makes nothing and keeps nothing (`spec/logical/listing.py::run_with_listing`); `tests/support/sink.py::Sink` receives every line, per call, so two rigs have two sinks (C-B3.17, R-13) | 5: as A | 3: nothing is kept by the base, but a logger is process-wide by name (the logging page), so two rigs in a process share handlers, and with none a WARNING-level record goes to stderr; an emulated sink needs a handler per test | 3: structlog's configuration is global to the process by default (library page not read on this; scored on the doubt) | 3: a global logger provider by default; scored on the doubt, the SDK's page for it was not read | 5: as A | 5: as A |
| 3 | 5: the sink is one call after the resolution; `run_with_listing` catches `Exception`, sets `call line` to `cannot be determined` and still returns the result (`test_a_raising_sink_after_an_actuation_...`) | 5: as A | 2: `Handler.handleError` swallows a failing `emit()` (or prints) by design (the logging page), so the caller learns nothing and cannot say cannot be determined (C-B3.13) | 3: the page names only `DropEvent` as silent; what other exceptions do is not said, so scored on the doubt | 3: an export is a processor's, often batched, so its outcome is not the call's; scored on the doubt, not read | 5: as A | 5: as A |
| 4 | 3: one regular grammar, but byoo's: kinds hold spaces (`not afforded`), so a reader splits on ` hash=`, not on blanks; no collector has it built in | 5: any JSON Lines reader (jsonlines.org: one value a line, `\n`) | 3: the message is A's string; a JSON formatter is the custodian's to add | 5: `JSONRenderer` output is parsed by aggregators (the processors page) | 4: a standard data model; Logs still Development on the language page | 4: a standard envelope, but a call is not an event of a domain and RS4 reads it as a wrapper for events | 4: every syslog collector reads the header; PRI's facility and severity have no meaning for a refused call and byoo would invent them |
| 5 | 5: `dependencies = []` (`pyproject.toml`); `call_line` and the seam exist (about 95 lines with their docstrings) | 4: about 15 lines more (encode, size over the encoding) and its tests | 4: standard library, but a module-level logger registry is global state in a core that has none, and a library adds a no-op handler (the page does not say so; scored on the doubt) | 2: a dependency of every game (one requirement on Python below 3.11); upkeep about two releases a year | 1: three required packages (API, semantic conventions, typing-extensions) and a Development-status signal | 3: own code to the specification's shape, about 30 lines (id, source, type) and the spec to keep current | 4: about 15 lines to the header; the header fields need values the base lacks (host, process id: the NILVALUE `-` is allowed) |
| 6 | 3: the form has no version token and C-B3.14 versions the envelope, not the line; a change is read by date | 4: a JSON reader ignores a key it does not know, so a field is added without a break | 4: a handler or formatter is swapped without touching the base (the logging page) | 4: processors are swapped by configuration (the processors page) | 5: exporters are the SDK's seam, and the data model maps syslog and others (research) | 5: `specversion` versions the form (RS4 finding 2) | 4: the header's VERSION is 1; a later form is a new version (RFC 5424) |
| 7 | 2: one time, the base's logical `instant(held.n)`; the recorded time is the receiver's to add, outside the line | 2: as A | 3: `created` is stamped at emit from the process clock, which the base has no right to hold (`clock.py`: "byoo holds no clock"), so it cannot be the injected one | 3: `TimeStamper` adds a process-clock time (the processors page); same objection | 5: Timestamp and ObservedTimestamp are both in the data model | 3: one `time`; a recorded time is an extension (RS4 finding 3) | 3: one TIMESTAMP |
| **Total** | **4.30** | **4.20** | **3.35** | **3.10** | **3.10** | **4.10** | **4.20** |

A leads B and G, tied at 4.20, by 0.10; F follows at 4.10. The tools stay below: C is the highest at 3.35.

## Robustness

Method (rerunnable; the script is in scratch and not kept). Seed 4, with the standard library's `random.Random(seed)` for both draw sets. Single-weight sweeps: each weight x runs across 0 to 1, the other six scaled in proportion, w_j (1 - x) / (1 - w_k), and each crossing at which the leader changes is found in closed form from the totals, which are linear in x. Random weights: a fresh `random.Random(4)`; for each of 20,000 draws, `expovariate(1.0)` once per criterion in table order, normalised. Cell shifts: a fresh `random.Random(4)`; for each of 20,000 draws, for each option in table order, for each criterion in table order, `choice((-1, 0, 1))` added and clipped to 1 to 5, at the base weights. Totals are rounded to nine decimals and a tie among leaders shares the draw equally. Shares are rounded half up from the exact counts (count / 200).

A leads at 4.30; B and G are at 4.20, F at 4.10, C at 3.35, D and E tied at 3.10.

| Criterion (base) | Flip point of the leader (A) |
|---|---|
| 1 (0.20) | below 0.111, B and G tie for the lead |
| 2 (0.15) | none in 0 to 1 (at 1, A, B, F and G tie at 5) |
| 3 (0.15) | none in 0 to 1 (at 1, A, B, F and G tie at 5) |
| 4 (0.10) | above 0.143, B leads |
| 5 (0.20) | below 0.111, F leads |
| 6 (0.10) | above 0.182, F leads |
| 7 (0.10) | above 0.182, G leads |

Criterion 1 is not a flip to a different option but a tie: B and G have the same total at every weight of criterion 1, as they differ only on criteria 4 and 7, whose contributions cancel at base. Past criterion 7's 0.182, G leads until 0.419, where E ties it, and E leads above 0.419.

- **Random weights** (20,000 draws, seed 4): A 24.7%, B 27.7%, C 0.0%, D 0.0%, E 7.7%, F 29.7%, G 10.2%.
- **Cell shifts** (20,000 draws, seed 4): A 22.8%, B 27.9%, C 0.2%, D 0.0%, E 0.0%, F 16.4%, G 32.6%.
- **Counts.** In the weight draws A took 4,947, B 5,540, E 1,535, F 5,942 and G 2,035 (C none, D one), so no share sits on a half; in the cell draws A took 4,559.33 and G 6,519 (ties share a draw).
- **The lead is not robust, and the study says so.** The four own-code line forms (A, B, F, G) are within 0.20 of each other; none leads in a third of the draws, and A is not the modal leader in either set. What separates them is one trade: A is the thinnest (criterion 5) and the hardest for an outside reader (criterion 4, and no version, criterion 6); B and G read anywhere and cost about 15 lines. The byte form is the decision itself, and the table ranks A first at base; the draws show that the ranking among A, B, F and G rests on weights the study does not move. The place (own code in the core, one swappable function `call_line`) does not depend on it.
- **The place is robust.** A tool leads in 7.7% of the weight draws (E, when criterion 7 is heavy) and in 0.2% of the cell draws (C); own code leads in the rest. E takes the lead only above 0.419 on criterion 7 (two times).
- **One cell alone** flips or ties the lead: A's criterion 1, 2, 3 or 5 lowered by a point gives A 4.10, 4.15, 4.15 or 4.10, below B and G at 4.20; A's criterion 4, 6 or 7 lowered gives A 4.20, a tie with B and G; B's criterion 5 raised from 4 to 5 gives B 4.40; G's criterion 4 raised from 4 to 5 gives G 4.30, a tie with A.

## Recommendation

**Own code, in the core: the base keeps `call_line` as the one function that makes the line, and hands the line to a `sink` callable the caller gives and none by default (A, as merged).** Place: the core. A lighter tool would not do, because the seam is a parameter and a function and none is lighter than that: every tool read adds a dependency (D, E), global state the base would carry (C, D, E) or the outcome C-B3.13 needs, which it hides (C: `handleError` swallows the failure). A tool in the core has no shown absence of a lighter route, so none is chosen. The collector, the destination's stream, any standard-form export and any stores are the custodian's tooling (C-B3.17, mission R-17).

**The tool that came closest: standard library `logging` (C), 3.35.** It trails A by 0.95 and leads in 0.2% of the cell draws. It would flip the choice if its handler contract reported a failed `emit()` to the caller, a logger could be had per rig and not per process, and a line were one line wherever a handler put it (criteria 1, 2 and 3 for C, from 4, 3 and 2 to 5 each): C would then total 4.30, a tie with A. It would sit in an adapter as the sink the adapter binds (a `logging` handler behind the callable), which needs no change to the base. The tool that leads in some draws, OpenTelemetry (E), would flip only if the weight of two times (criterion 7) passed 0.419; it would sit behind the callable in the custodian's collector, not in the core.

**The lead.** A is chosen for the thinnest core; B and G tie 0.10 behind at base, and B or G leads in a larger share of both draw sets (weights: B 27.7% and G 10.2% against A 24.7%; cells: B 27.9% and G 32.6% against A 22.8%).

**The byte form (answered).** Keep the key=value ASCII form of `call_line`, one line, `\n` added by the destination, with this grammar written down as the form: `time=<ISO 8601 with offset> op=<operation> case=<token> kinds=<kind>{,<kind>}[,+n] [hash=<64 hex>]`, where a kind may hold blanks, so `kinds=` runs to ` hash=` or the line's end. Every character is ASCII by construction (the case is escaped to `[A-Za-z0-9._:/-]`, the kinds are a closed ASCII set, the time is `isoformat`), so characters and bytes are equal and the bound is a byte bound. A and B are close (4.30 against 4.20); the choice is A for a thinner core, and reopens at B (JSON a line) if the custodian's collector accepts JSON only: `call_line` is one pure function, and its tests read `LINE_BOUND`, not its text, in most places. No version token is added: C-B3.16 lists what the line holds and the version is not among them (criterion 6, cell A, 3).

**The bound (answered): 480 characters, in place of the provisional 512.** The probe of the merged `call_line` in scratch: a line with a 73-character case (64 and the `~` digest), a hash, an operation and two kinds is 224 characters; the longest kind is 27 characters, and a 480-bound leaves 269 characters for kinds after the longest head and hash, nine of the longest. Distinct kinds in a refusal are at most one `refused` and one per check, so about seven; the room holds them. Two facts and one comparison fix the value: (a) the line and its `\n` must fit the least `PIPE_BUF` POSIX guarantees, 512 bytes, for a write to a shared pipe not to interleave with another's (POSIX `write` and `limits.h` pages); 512 and a newline is 513, so 512 fails that and 480 gives 481; (b) RFC 5424's 480-octet minimum covers a whole message, header included, so a syslog edge adds its header to the line and relies on the 2048 octets receivers SHOULD accept, or cuts the line; the bound does not rest on it; (c) 256 leaves 45 characters for kinds, one long kind, and fails the natural case. Values 1024 or 2048 carry no more than the natural case needs and give up (a). The merged tests compare against `LINE_BOUND` by name, so the change is one line in `spec/functional/base.py` for the unit that edits it; this study edits nothing. A pipe's `PIPE_BUF` on a given host is not read here: only the POSIX minimum is. If the destination is a file and never a pipe, (a) lapses and 512 is as good, which would flip the value back.

**1. Which clock the line shows (answered): keep the base's logical time, `instant(held.n)`; the recorded time is the receiver's.** The line is a function of the call and its result (C-B3.16) and the envelope's time is the index `n` (`clock.py`: the functional envelope has no time field, its index is the time); a wall clock read inside the base would make the line depend on something the call does not hold, break the exact test of a line (`test_an_admitted_and_a_refused_act_...`) and give the base a clock it is built without (`spec/logical/clock.py::ClockSensor`: "byoo holds no clock"). Two lines at the same `n`, for example two listings between resolutions, share a time; their order is the order they reach the sink, and the custodian's sink adapter stamps the receipt time from a `ClockSensor` as the stamper does for entries (`spec/logical/clock.py::Stamper`), which is the data model's ObservedTimestamp pattern (OpenTelemetry page) outside the line. A counter in the base would be state to keep; if the custodian needs order independent of arrival, the adapter owns the counter. This is why criterion 7 scores A at 2: the two times exist only with the adapter's stamp.

**2. Game-declared refusal kinds (answered, and a finding).** No contract has a game-declared refusal kind: the refusal types are a closed set (`contracts/README.md`, section 5: "invents none"), and a game declares names (guards, events), which the line does not carry. So `KINDS` stays closed and a kind outside it stays `other`. The question rests on a real fault, below (Finding 1): kinds the contracts do name are written `other` today.

**3. The log's destination (answered, for S12 and S13): the process's standard error, one line and `\n` a write, flushed, taken by the image's runtime for the custodian's tooling.** A client may ignore standard error (stdio page), so the image's runtime, not the client, captures it. Twelve-Factor has the app write its stream and the environment route it; the MCP stdio transport reserves standard output for MCP messages and permits logging on standard error (stdio page), and the command line shares the image, so standard error is the one stream free on both. The adapter binds `sink` to a function writing there; the base never opens a stream (C-B3.17, "a run with no sink bound keeps no log"). The line is not sent to the client by an MCP notification: the logs are the custodian's, not the player's. If a custodian's collector needs a network connection or a file, that is a different sink behind the same callable.

**4. What an adapter does when the sink fails (answered).** The adapter catches `Exception` (never `BaseException`: the merged test shows an interrupt is not swallowed), still returns the result, and puts `call line: cannot be determined` beside the move's state, as `run_with_listing` does for an act (C-B5.18, C-B3.13). The one guard belongs in one place: a helper `emit(sink, line)` returning `emitted` or `cannot be determined`, used by act and by the reads alike (the note under Findings). A failing destination is the custodian's to see by its own tooling; the base retries nothing and queues nothing, since either would keep lines (C-B3.17).

### For Q4's seam (R-8)

- **The emit option:** the callable `sink` of `spec/logical/listing.py::run_with_listing`, one line a call, write-only, no tool.
- **The call's line:** `spec/functional/base.py::call_line`, at most 480 characters, ASCII, key=value, no value and no credential.
- **Test 4 (continuous):** the lines are a time-ordered stream of calls, one a call, with the logical time and the receiver's stamp (answer 1); they carry no readings, so the picture's series of metrics comes from the ledger's entries, not from the lines. Source: S11.
- **Test 6 (decides and changes nothing):** the sink is write-only, nothing is read back (C-B3.17), and a failing sink changes no result but the label `cannot be determined` on the log outcome (C-B5.18). Source: S11.
- **Test 7 (the custodian's facilities, no tool a dependency of the core):** the destination is standard error and the sink is the adapter's; the core holds none (this study's Recommendation). Source: S11.
- **Whether the readings share the logs' emit seam (README Q4):** no. The line holds no value (C-B3.16), so a reading cannot ride it. This needs no sixth operation and no wider C-B5.5; nothing here goes to him as a request.

### Findings

Only Finding 1 is a spec defect, fixed in WP27-U8b. A note, not a finding: `listed()` actuates nothing, so C-B5.18 does not apply to it; WP27-U8b adds the docstring reason, and the adapter's one guard (answer 4) covers it.

1. **`KINDS` omits two refusal kinds the contracts and the code name (a spec defect; not a contract finding).** What: `spec/functional/base.py::KINDS` has no `improvement rule broken` or `malformed measure output`, so a refusal of the estimate is written `other` (probe: `call_line` gives `kinds=refused,other,other` for them), although `contracts/README.md` section 5 lists both and `spec/logical/oracles.py` raises them. Why it matters: the line is the custodian's means of verification, and a refusal by the improvement rule, one of the main ones, cannot be told from an unknown. Not scored: the options are scored on the design, which is a closed set. Proposed, without text: derive `KINDS` from the refusal types and add a test that every kind `refused()` is given is in `KINDS`.
2. **Ruled by the ACE (WP28-decisions): the line shows `instant(held.n)` and the sink adapter stamps the recorded time beside it.** The open point of C-B3.16 on which clock is closed; answer 1 stands and no contract change is proposed.

## Losing options and what would reopen them

- **B (JSON a line, 4.20).** Reopen if the custodian's collector reads JSON Lines only, or if two readers beyond the custodian's tooling appear (criterion 4 above 0.143 puts B first). The change is `call_line` and its tests.
- **G (RFC 5424, 4.20).** Reopen as the custodian's edge, not the core: a syslog binding that adds its header to the A line and relies on the 2048 octets receivers SHOULD accept, or cuts the line.
- **F (CloudEvents a line, 4.10).** Reopen if the custodian's pipeline already ingests CloudEvents for the ledger's entries (S5) and wants one form for both; it would sit at the edge as a mapping.
- **C (standard library `logging`).** Reopen as a component's sink in the image (a handler behind the callable), and for the core if the three facts in the Recommendation held together.
- **D (structlog).** Reopen only as a component's dependency where a game's own tooling already uses it; no need in the core.
- **E (OpenTelemetry SDK).** Reopen as the custodian's collector side if two times (criterion 7) weigh above 0.419 or the logs signal leaves Development; never the core's dependency.
