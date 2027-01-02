# WP33 — Scope of work: the CometBFT round trip, with the engine's operating profile and a prior-art read

| | |
|---|---|
| **Status** | DRAFT for the ACE (Fri 01 Jan 2027, 00:22, by PM15; drift-reviewed and fixed 00:26). Approved only by the recorded act below. Nothing in this package is executed before then |
| **Supervisor (accountable)** | mzargham |
| **Approval record** | The ACE's approval under the chief engineer's mandate, quoted with its time in `work-packages/WP33-decisions.md` (not yet written) |
| **Acceptance record** | The ACE's acceptance in `WP33-decisions.md` |
| **Mission** | `MISSION-3.md`, phase 3, G7, G10 and R-15; R-18 is not engaged (a proof: the base and its design acceptance are phase 4's, and G7 holds because nothing in the core imports the proof); `MISSION-3-decisions.md`, Fri 01 Jan 2027, 00:21 (his allowance and its conditions) and 00:22 (the bindings' dependency); `WP28-decisions.md`, 00:16, 00:18, 00:19; `WP32-decisions.md`, 19:25 (the precedent for the conditions), 19:43, 19:51 (W-1) and 20:39; `WP32-review.md`, G-2 to G-5; `notes/mission-3/research/reuse/recommendation.md`, sections 1 to 3; `notes/mission-3/design/whole-design-review.md`, A2, PC1, and L-8 (the bindings are own code behind the engine's interface, outside the thin core) |

## Purpose

WP32 recommended adopting CometBFT with ABCI++ as the engine, the game's rules being a Python application, and named the proof it needs: the fishery's fixed sequence through a running node, compared with the base's. The chief engineer has allowed one pinned release for it (00:21). This package runs that proof, reading the prior art for oracles, sensors and actuators on CometBFT first. It also tests the engine's operating profile and what WP32 marked gaps (P-4, L-6, L-7, N-3), and measures latency under the null. Its outcome is one of two: the comparison passes, or each difference is a named design finding for his review (MISSION-3 R-15).

## Goals and non-goals

- **G1. The prior art.** The patterns CometBFT networks use for oracles, sensors and actuators, mapped onto byoo's signals and contract clauses, naming the one the application follows.
- **G2. The round trip.** A Python ABCI++ application drives the fishery's fixed sequence through one pinned node; its decisions, refusals, move states and indices equal the base's, or each difference is named.
- **G3. The operating profile.** The four points of 00:16, each tested.
- **G4. The gaps.** P-4, L-6, L-7 and N-3 each examined by a test or a recorded finding, and latency under the null measured.
- **G5. The cost.** The bindings' size recorded, for phase 4's trade.
- **Not:**
  - a contract, `spec/`, glossary or `tests/` change; findings go to his review (MISSION-3 R-15);
  - base code, or any code the base imports: this is a proof, and the bindings are not adopted;
  - the Cosmos SDK, several validators or several nodes, a public network, or any address but localhost;
  - any binary but the one release binary, or a second tag (a mismatch stops the writer, who returns to the ACE);
  - a change to `scripts/check.sh`, `uv.lock` or `pyproject.toml` (default 6);
  - the fishery's ledger, which is empty: the ticket desk is the fallback only where a claim needs the ledger slot's rules;
  - naming or using any private source; merges to `main` (the chief engineer's).

## Deliverables

All paths are under `notes/mission-3/research/reuse/roundtrip/` unless named otherwise.

| ID | Deliverable | Serves |
|---|---|---|
| D-1 | **The prior-art read**, `prior-art.md`, cited from each project's own documentation, nothing downloaded. (1) Oracles: Slinky and Connect on dYdX v4; the price-voting modules of Terra, Sei, Umee and Ojo; Band; each mapped onto byoo's signals and P-4. (2) Sensors and actuators: IBC's packet lifecycle; THORChain's observers and jointly signed outbound transfers; Axelar; each mapped onto C-B5's actuation and receipt clauses and P-3, P-4, P-6. It names the pattern the application follows (`FinalizeBlock` emits the actuation as an event, the actuator worker acts and returns a receipt as a signal, sensors submit readings as their own transactions) | G1 |
| D-2 | **The pinned node and its cache**, `node/`: the tag chosen and recorded, a fetch script with its checksum check, and the node's configuration (the profile of D-4) | G2, G3 |
| D-3 | **The bindings and the application**: Python ABCI++ bindings in `bindings/`, generated from the same tag's message definitions; the application in `app/`, driving the fishery's fixed sequence through the node; and `compare.py`, printing the base's and the node's outcomes line by line, as WP32's Hypothesis proof does | G2, G5 |
| D-4 | **The operating profile, tested** (this package's R-5 to R-8), in `tests/`, with the latency table in the README | G3, G4 |
| D-5 | **The examinations** of P-4, L-6, L-7 and N-3, each a test in `tests/` or a recorded finding in `findings.md` | G4 |
| D-6 | **The bindings' size record**, `size.md`: hand lines, generated lines, dependencies with their versions, licences and last release dates | G5 |
| D-7 | **The records**: `README.md` (method, result pasted whole, the one command that runs the proof and its tests, the latency table), `findings.md` for his review, `work-packages/WP33-decisions.md`, `work-packages/WP33-progress.md`, traces, `work-packages/board.md`, WP33's row in `work-packages/INDEX.md` (added), and a pointer line in `notes/mission-3/research/reuse/README.md` | G1–G5 |

## Requirements

"The proof's command" is the README's one command, with every `--with` pinned; it runs the proof's tests, which sit outside `tests/` and pytest's `testpaths`.

| ID | Requirement | Checked by |
|---|---|---|
| R-1 | **The release.** One official release binary from the CometBFT project's GitHub releases, pinned by tag and checked against the checksum that release publishes. Kept in `${XDG_CACHE_HOME:-$HOME/.cache}/byoo-cometbft`. Nothing installed system-wide, no binary committed. On a mismatch the script stops with a nonzero exit, the writer stops and returns to the ACE, and no other tag is tried | `git ls-files` finds no binary or archive; by the proof's command, a test that the fetch script refuses a wrong checksum and tries no second tag, that its only source URL is `https://github.com/cometbft/cometbft/releases/download/<tag>/…`, and that it writes only under the cache path |
| R-2 | **The tag.** The latest stable release whose ABCI++ carries `PrepareProposal`, `ProcessProposal` and `FinalizeBlock`, recorded with the date read and the release page. The message definitions come from that tag's source. If they import any file the tag's source does not contain, the writer names the file and its pinned source in the README; if it cannot be read from the same tag or from a pinned release already allowed, the writer stops and returns to the ACE | The README names the tag; each `.proto` file used is recorded with its hash and is byte-identical to the tag's; a fresh review compares the tag with the releases page |
| R-3 | **Localhost only.** The node's RPC, P2P and ABCI addresses bind to 127.0.0.1; the process is started and stopped by the harness, by its own PID | By the proof's command, a test that reads the node's configuration and its listening network addresses; `grep` finds no `0.0.0.0` under `roundtrip/` |
| R-4 | **The comparison.** On the fixed sequence of WP32's section 1 (`proofs/README.md`), each call's decision, refusal kinds and guards, move state (C-B5.25) and index equal the base's, line by line; every difference is a finding naming the contract clause it touches (W-1's late resolution is named, not counted a failure, as he yielded it, 19:51) | The proof's command, its output pasted in the README; a test that the comparison fails when an outcome is altered |
| R-5 | **No gas.** The block gas limit is off, gas is reported as zero, and no transaction is refused or ordered by gas | By the proof's command, a test sending large and small transactions and reading the results and the order; the configuration |
| R-6 | **Blocks on traffic.** No block is made without traffic; block time and the batch close follow the game's batch rule (L-5); latency, from the request to its committed reply, is measured under the null and under a count rule, and printed with the run's conditions; the README says whether L-5's block per request under the null holds | By the proof's command, a test that counts no block over an idle interval beyond the proof block after a commit; the README's table, median and 95th percentile over 200 requests |
| R-7 | **One validator, finality on commit.** The default is one validator, several only where custodians share a rig (L-3); the README names finality on commit as what C-B5's indices rest on, with the source | A count of the validators in the genesis file (one); the README's cited passage |
| R-8 | **No priority reordering.** Order stays C-P4.10's | By the proof's command, a test that submitted order equals block order with priorities set |
| R-9 | **The gaps.** P-4: readings enter as their own transactions, held apart until a fusion the world model declares combines them. L-6: a chain head ending in an event no block carries, under a replay of blocks, is rebuilt or the loss is recorded; several nodes are recorded as not examined, by non-goal. L-7: block time against the base's clock, for C-P4.8, C-B2.6, C-P4.11 and C-P4.12. N-3: C-B5.35's re-judgment under fourth-form rules beside the chain | One test or one recorded finding each, by id, in `findings.md` |
| R-10 | **Size.** The bindings' hand and generated lines are counted, and the dependencies named, each with its version, licence and last release date | `wc -l` output in `size.md`; each dependency's version, licence and last release date read from its package page and cited with the date read |
| R-11 | **No outward change.** No contract, `spec/`, glossary, `tests/`, `scripts/check.sh`, `pyproject.toml` or `uv.lock` change; nothing under `spec/` or `tests/` imports the proof; every `--with` is pinned | `git diff --exit-code <merge base> -- uv.lock pyproject.toml scripts spec tests docs/vocabulary` passes; `git diff --name-only <merge base>` lies inside the blast radius; `grep` finds every `--with` in the README with `==<version>`, the same as in `size.md` |
| R-12 | **The prior-art read.** `prior-art.md` covers each of the nine named systems, each with a link to its own documentation and the date read; oracles are mapped onto the signals and P-4, sensors and actuators onto C-B5's actuation and receipt clauses and P-3, P-4 and P-6; it names the one pattern the application follows; nothing is downloaded | `grep` for each system's name and a URL in its section, and for the clause ids; a fresh review |
| R-13 | **Method.** Each unit is about 600 lines or fewer, test first, reviewed fresh; glossary words; no AI attribution; record times from `date` | The units' reviews; `uv run --frozen python scripts/check_vocabulary.py --terms scripts/vocabulary-prose-terms.txt --base notes/mission-3/research/reuse/roundtrip` (no allow table: its entries elsewhere read as stale on a narrower root); `uv run --frozen ruff format --check notes/mission-3/research/reuse/roundtrip`; `git log` of the package shows no AI-attribution line |

## Definitions

- **Good:** the chief engineer reads one page: the fishery ran through a real CometBFT node as the base runs it, or here is each difference and the clause it touches; the four gaps are answered by tests; and the bindings' cost is a number.
- **Good enough:**
  - D-1 to D-7 are written;
  - R-1 to R-13 hold;
  - the comparison passes, or every difference is named as a design finding against a contract clause;
  - a fresh review bounded to R-1 to R-13 finds no open defect;
  - `scripts/check.sh --full` and CI on `dev` are green.
- **Done:** good enough, **no open item unresolved**, and the ACE's acceptance recorded.

## Units (the PM's call), sized first

| Unit | Work | Size |
|---|---|---|
| U1 | the prior-art read (D-1) | about 300 lines |
| U2 | the pinned fetch, checksum, cache and profile configuration (D-2), with its tests | about 250 |
| U3 | the bindings from the tag's message definitions, and the size record (D-3, D-6) | about 300 hand lines |
| U4 | the application and the comparison on the fixed sequence (D-3) | about 500 |
| U5 | the profile's tests, P-4, L-6, L-7, N-3 and latency (D-4, D-5) | about 500 |
| U6 | the records and the findings list (D-7), and the closing review | — |

U1 runs beside U2. U3 follows U2; U4 follows U3 and U1, whose read names the pattern the application follows; U5 follows U4. Each is reviewed fresh before it merges.

**Blast radius.** Writes: `notes/mission-3/research/reuse/roundtrip/` (the prior-art read, node, bindings, application, comparison, tests, size record, findings, README); a pointer line in `notes/mission-3/research/reuse/README.md`; `work-packages/WP33-*.md`, `work-packages/board.md`, `work-packages/briefs/`, `work-packages/INDEX.md` (WP33's row only). Outside the repository: the cache `${XDG_CACHE_HOME:-$HOME/.cache}/byoo-cometbft` (the release and the tag's source) and the node's per-run data directory in a temporary folder. Not: `spec/`, `tests/`, `src/` (when it exists), `docs/vocabulary/`, the contracts, `scripts/`, `.github/`, `pyproject.toml`, `uv.lock`.

## Agent's defaults (approved or changed as one decision; each is a revisable default)

1. The proof lives in `notes/mission-3/research/reuse/roundtrip/`, beside WP32's `proofs/`, outside `scripts/check.sh`, run by one documented command as WP32's were.
2. The prior-art read cites each project's own documentation and repository pages, with the date read; it downloads nothing.
3. The pinned node runs as a local child process started by the harness, with a fresh data directory per run under a temporary folder, removed after.
4. The profile: block gas limit off (`-1`), gas reported zero, empty blocks off, one validator, mempool order first in first out with priorities unused; the batch close is a count or a time chosen in `PrepareProposal`, with the null as a block per request.
5. The fixed sequence is WP32's section 1, ten calls on one bay with one warden; the comparison reuses `tests/contract_examples/fishery.py` and `spec/` by import, unchanged.
6. **The bindings' dependency** (the ACE's call, `MISSION-3-decisions.md`, 00:22): each new Python package runs with `uv run --with <package>==<version>`, the version pinned in the command and recorded in the README and D-6; `uv.lock` and `pyproject.toml` stay unchanged, as WP32's proofs did. The 00:21 row's condition (the lean stack's review and `uv.lock`) is met at phase 4's build, if the adoption stands; D-6 feeds that trade (MISSION-3 G10).
7. The bindings are generated with the protobuf compiler from the tag's `.proto` files into `bindings/`; the compiler runs as a Python package by default 6, and no system tool is installed.
8. Latency is the median and the 95th percentile over 200 requests, with the machine named.
9. A finding names its clause id, says what differs, and proposes the smallest change to the design; it does not edit a contract. The findings go to his review in one list.
10. N-3 is examined by a test where the re-judgment can run beside the chain, and otherwise by a recorded finding that says what is missing.
11. Phase 4's trade is informed by D-6 and not made here.

## Open decisions

None. Every item was resolved through the decision loop.
