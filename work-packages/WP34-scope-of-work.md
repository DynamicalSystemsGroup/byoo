# WP34 — Scope of work: a trade of technologies for the custodian's hookups, applied to Slack, GitHub and Google Drive

| | |
|---|---|
| **Status** | DRAFT for the ACE (Fri 01 Jan 2027, 01:58, by PM15; reframed for the 01:54 and 01:56 rows, after a fresh drift review of the first draft). Approved only by the recorded act below. Nothing in this package is executed before then |
| **Supervisor (accountable)** | mzargham |
| **Approval record** | The ACE's approval under the chief engineer's mandate, quoted with its time in `work-packages/WP34-decisions.md` (not yet written) |
| **Acceptance record** | The ACE's acceptance in `WP34-decisions.md` |
| **Mission** | `MISSION-3.md`, phase 3 (research; a phase 4 input), G10; `MISSION-3-decisions.md`, Fri 01 Jan 2027: 01:53, the two rows (the second governs: KOI-net is one candidate and is chosen only on its merits), 01:54 (each candidate classed by its powers, not its label) and 01:56 (a trade of technologies for the hookups as whole layers, then applied per platform); 31 Dec 2026, 19:33 (adopt over invent); the contracts C-B1 (the domain adapter: sensors and actuators) and C-B2 (the oracle; the custodian's bounds, C-B2.6) in `notes/mission-2/architecture/contracts/bindings.md`, and C-B5's reading, actuation and receipt clauses in `adapter.md`; his rulings P-3, P-4 and P-6 as `notes/mission-3/research/reuse/recommendation.md` section 1 names them; WP33's `notes/mission-3/research/reuse/roundtrip/prior-art.md` (how sensors and an actuator worker meet the engine). It starts from the research record's `notes/mission-3/research/hookups.md` (its sensor and actuator entries), citing what that record already weighs rather than repeating it |

## Purpose

A game reaches outside itself through hookups: sensors that take readings and actuators that act and return receipts, each served by an adapter (the glossary's *hookup*, *adapter*, *plugin*). The custodian owns and secures the hookups and may bound them more tightly than byoo does (P-3). This package trades the technologies that could carry that layer, each judged as a whole: how a hookup is declared, secured and bounded by the custodian; how its readings and receipts reach byoo as signals; and how a new platform is added. It then applies each to Slack, GitHub and Google Drive. KOI-net, built by DSG, is one candidate among five and is scored as any other. The outcome is one recommended layer and one recommendation per platform (adopt, wrap or build), as an input to phase 4.

## Goals and non-goals

- **G1. The method, fixed first.** One set of criteria and weights, each criterion traced to a clause or ruling or to maturity, committed and reviewed before any candidate is scored.
- **G2. The layer trade.** Five candidate technologies for the hookup layer, each judged as a whole layer: KOI-net (its rules between nodes, coordinator and nodes); MCP servers; the platforms' own SDKs and APIs behind byoo's adapter slot (adapters bound into byoo's slots as plugins, C-B1); mature integration or connector frameworks; and build.
- **G3. The platforms.** Each candidate applied to Slack, GitHub and Google Drive: the concrete component it offers there (a node, a server, a client library, a connector, or byoo's own code), classed by its actual powers (a sensor where it reads, an actuator where it writes or executes, both where it does both), not by its label.
- **G4. The recommendation.** One layer recommended, and one call per platform (adopt, wrap or build) with its reason and the clauses it meets or would need.
- **Not:**
  - a contract, `spec/`, `tests/`, glossary, `pyproject.toml` or `uv.lock` change; a finding against a clause goes to his review (MISSION-3 R-15);
  - adopting a technology or writing an adapter (phase 4's);
  - running anything: no code from a candidate or a clone is executed, nothing runs against a live workspace, and no credential or token is used;
  - opening the KOI-net specification marked confidential or the private repository that holds it; KOI-net is read from its public implementation only;
  - naming or quoting a private repository (the Google Drive sensor node among them), which is read for understanding only and written as "a private DSG repository";
  - platforms beyond the three (HackMD's node is read only as evidence of KOI-net's pattern);
  - merges to `main` (the chief engineer's).

## Deliverables

All paths are under `notes/mission-3/research/hookup-layer/` unless named otherwise.

| ID | Deliverable | Serves |
|---|---|---|
| D-1 | **The method**, `README.md`: the five candidates, each named with its public sources; the criteria, each traced (R-1); the weights; the 1 to 5 scale; the method paragraph every trade's numbers follow, stated as the design record's trade studies state it (the generator, seed, draws, rounding and ties), so a reviewer reruns them (R-8); the no-bias rules (R-3); the powers table's form (R-11). Written and reviewed before any score | G1 |
| D-2 | **The layer trade**, `layers.md`: each candidate read as a whole layer (declaration, securing and bounds by the custodian; readings and receipts as signals; adding a platform; maturity), scored, with totals, a one-at-a-time weight sweep with flip points, 20,000 random weight draws and 20,000 one-point cell shifts at seed 4, the recommended layer, and what would reopen each losing candidate | G2, G4 |
| D-3 | **The platforms**, `platforms.md`: for Slack, GitHub and Google Drive, each candidate's concrete component there, its powers table (R-11), the gaps found in the components (a missing receipt, an unbounded scope, a write power on a sensor-labelled component), and a call per platform. Where a layer offers no component for a platform, the file says so, with where it looked | G3, G4 |
| D-4 | **The summary**, `recommendation.md`: the layer and the three calls, the clauses met or needed, the gaps D-3 found that D-2's scores did not see, where a platform's call lies outside the recommended layer and what that costs, and the findings for his review (a sensor-labelled component with a write scope among them) | G4 |
| D-5 | **The records**: `work-packages/WP34-decisions.md`, `work-packages/WP34-progress.md`, `work-packages/WP34-U1-trace.md` to `WP34-U4-trace.md` (one per unit; each states that no private or confidential source was opened and nothing was run), `work-packages/board.md`, and WP34's row in `work-packages/INDEX.md` (added), which points to `hookup-layer/README.md`. The research index, `notes/mission-3/research/README.md`, is not edited: its Items table is fixed and checked (`tests/scripts/test_research_record.py`) | G1–G4 |

## Requirements

| ID | Requirement | Checked by |
|---|---|---|
| R-1 | **Criteria traced.** Each criterion traces to C-B1, C-B2 or C-B5 clauses (reading, observation and its cursor, the source label, actuation scoped to what is provisioned, the conditional write and its receipt, signals), to P-3, P-4 or P-6, to adding a platform, or to maturity (maintenance, licence, users); none traces to who built a candidate | A fresh review of D-1 against the clauses |
| R-2 | **Fixed before scoring.** D-1's criteria and weights are committed and reviewed before any candidate is scored; a change after that is recorded with its reason, and the trade is rescored at both weight sets | `git log` order of D-1 and D-2; the decisions file |
| R-3 | **No bias.** No criterion, weight or cell rests on DSG having built a candidate. D-2 states KOI-net's total and rank and the weight change that would flip it into or out of the lead. The reviews are told to look for a lean either way; any change made in D-4 after D-2 is shown rescored both ways | D-2's robustness section; a fresh review bounded to R-3 |
| R-4 | **Every candidate, every platform.** Each of the five candidates is scored in D-2 and applied to each platform in D-3, or marked as offering nothing there with the reason and where the search looked; a public KOI-net actuator node is sought and the file says whether one exists (the 01:53 row: none was found in the public list); candidates of the same kind found beyond the named ones are listed. No claim or score rests on a private read: for Google Drive, KOI-net is scored from public material only (its framework and its public nodes' pattern), and the file says so | D-2's and D-3's candidate lists; a fresh review |
| R-5 | **Sources.** Every claim about a candidate cites its public documentation or repository, with the date read; maturity figures (latest release and its date, activity in the last year, licence, known users) are read from public pages | The source lists |
| R-6 | **Private and confidential.** No private repository is named or quoted; the confidential KOI-net specification and the private repository that holds it are not opened; each trace says so | The traces; every repository or page cited in the package's files is public, and the reviewer opens each cited link; no file names or quotes a private repository (the reviewer, told privately which names to look for, reads the files for them); a fresh review |
| R-7 | **Nothing runs.** No candidate's code is executed, nothing touches a live workspace, no credential is used; reference clones are read by file reads or `git --git-dir show` only | The traces; a fresh review |
| R-8 | **Numbers reproduce.** Every total, flip point and draw count reproduces by the method paragraph (seed 4, 20,000 weight draws, 20,000 cell shifts, 9-decimal rounding, ties shared) | A rerun by the reviewer, output in the review |
| R-9 | **No outward change.** No contract, `spec/`, `tests/`, glossary, `scripts/`, `pyproject.toml`, `uv.lock` or research index change | `git diff --exit-code <merge base> -- spec tests scripts docs/vocabulary pyproject.toml uv.lock notes/mission-2 notes/mission-3/research/README.md notes/mission-3/research/hookups.md notes/mission-3/research/slots.md notes/mission-3/research/gaps.md` passes; `git diff --name-only <merge base>` lies inside the blast radius |
| R-10 | **Method.** Each unit about 600 lines or fewer, reviewed fresh; glossary words; no AI attribution; record times from `date` | The units' reviews; `uv run --frozen python scripts/check_vocabulary.py --terms scripts/vocabulary-prose-terms.txt --base notes/mission-3/research/hookup-layer`; `uv run --frozen ruff format --check notes/mission-3/research/hookup-layer`; `uv run --frozen pytest tests/scripts/test_no_local_paths.py -q`; `git log` shows no AI-attribution line |
| R-11 | **Classed by powers, not by label.** For each platform component, the platform API calls it makes and the permission scopes it requests (read from its code, manifest or documentation) are listed and mapped onto byoo's action kinds: read makes it a sensor, write or execute an actuator, both makes it both. For each write power: how byoo would see its effect (a receipt, or a reading that observes it; C-B5, C-B1.14, C-B1.16) and the least scope that does the job. A component labelled a sensor that holds a write scope is a finding under P-3 (the custodian owns and may bound the hookups) | D-3's powers tables, one row per component, every call and scope cited to a file or page; a `grep` that every component in D-3's lists has a row; each sensor-labelled component with a write scope appears in D-4's findings; a fresh review spot-checks scopes against the components' manifests or code |

## Definitions

- **Good:** the chief engineer reads one page for the layer and one per platform, and sees which technology should carry byoo's hookups, why, what each platform needs, and what would change the call; KOI-net's place is plain, earned or not.
- **Good enough:**
  - D-1 to D-5 are written;
  - R-1 to R-11 hold;
  - a fresh review bounded to R-1 to R-11 finds no open defect;
  - `scripts/check.sh --full` and CI on `dev` are green.
- **Done:** good enough, **no open item unresolved**, and the ACE's acceptance recorded.

## Units (the PM's call), sized first

| Unit | Work | Size |
|---|---|---|
| U1 | the method (D-1) | about 150 lines |
| U2 | the layer trade (D-2): each candidate read as a whole layer and scored | about 350 |
| U3 | the platforms (D-3): the components and their powers tables for Slack, GitHub and Google Drive | about 350 |
| U4 | the summary (D-4), the records (D-5) and the closing review | about 150 |

U1 first, reviewed and merged before any scoring (R-2). U2 and U3 then run in parallel, each by its own researcher: U2 reads the layers, U3 reads the components and their powers, and neither scores the other's table. U4 follows both, and may change the layer call only where D-3 finds a gap the scores did not see; D-4 names the gap and the clause, shows the totals rescored with it as a criterion, and states KOI-net's rank before and after; the change rests on no candidate's builder (R-3). Each is reviewed fresh before it merges. WP34 holds no gate of WP33.

**Blast radius.** Writes: `notes/mission-3/research/hookup-layer/`; `work-packages/WP34-*.md`, `work-packages/board.md`, `work-packages/briefs/`, `work-packages/INDEX.md` (WP34's row only). Not: `spec/`, `tests/`, `scripts/`, `docs/vocabulary/`, the contracts, the research index and its entries (`notes/mission-3/research/README.md`, `hookups.md`, `slots.md`, `gaps.md`), `.github/`, `pyproject.toml`, `uv.lock`, any reference clone.

## Agent's defaults (approved or changed as one decision; each is a revisable default)

1. The record lives in `notes/mission-3/research/hookup-layer/`, beside WP32's `reuse/`.
2. The trade form is the design record's (criteria, weights, a 1 to 5 scale, totals, sweeps, 20,000 weight draws and 20,000 cell shifts at seed 4), so its numbers reproduce the same way.
3. The five candidates are read as: KOI-net, its public Python implementation, node template, coordinator, and its public Slack, GitHub and HackMD nodes (for Google Drive, a private DSG repository may be read for understanding only; it is stated as "a private DSG repository", with no detail that identifies it, and no claim or score rests on it); MCP, its public specification and the platforms' official or most used servers; the platforms' SDKs and APIs, the official client libraries with the platform's change feed or events (Slack's Web API and Events API, GitHub's REST and GraphQL APIs and webhooks, Google Drive's API with its changes feed and push notifications) behind byoo's adapter slot (C-B1); one or two mature open-source integration or connector frameworks; and build, byoo's own thin adapters over the APIs.
4. Maturity is read as: latest release and its date, commits in the last year, open and closed issues, licence, and known users where the project names them.
5. A component that needs a credential or a live workspace to judge is judged from its documentation and code only (R-7), and the file says so.
6. A platform call may differ by side, for example "adopt X for readings, build for actuation", where the powers tables and the scores part.
7. The criteria and weights are D-1's, set by U1's researcher from R-1's traces and reviewed before scoring; the PM does not see any candidate's score while setting them.

## Open decisions

None. Every item was resolved through the decision loop.
