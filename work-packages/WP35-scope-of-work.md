# WP35 — Scope of work: capability coverage on the round trip, and a mitigation for each named gap

| | |
|---|---|
| **Status** | DRAFT for the ACE (Fri 01 Jan 2027, 02:12, by PM15). Approved only by the recorded act below. Nothing in this package is executed before then. Mitigation research may start once WP33-U6 is under way; C1 starts only when WP33-U5, U5b and U6 are merged to dev (F-1 to F-11 are then in `findings.md`) |
| **Supervisor (accountable)** | mzargham |
| **Approval record** | The ACE's approval under the chief engineer's mandate, quoted with its time in `work-packages/WP35-decisions.md` (not yet written) |
| **Acceptance record** | The ACE's acceptance in `WP35-decisions.md` |
| **Mission** | `MISSION-3.md`, phase 3 (a phase 4 input), R-15; `MISSION-3-decisions.md`, Fri 01 Jan 2027: 02:08 (research and design of mitigations for the named gaps, pre-approved), 02:09 (the round trip rerun at will and extended to byoo's full capabilities) and 02:22 (new gaps traded, never deferred; past trades reopened on evidence until the design lock); 31 Dec 2026, 19:33 (adopt over invent). Inputs: WP33's round trip, `notes/mission-3/research/reuse/roundtrip/` (its harness, `findings.md` F-1 to F-11 once U6 has folded in the worker's, and the profile); the packet's L-4 to L-7, and N-3 (named in its row A2; WP33's F-8) (`notes/mission-3/design/whole-design-review.md`); the contracts in `notes/mission-2/architecture/contracts/`; the contract example games in `tests/contract_examples/`; `spec/` as the base |

## Purpose

WP33 drove the fishery's fixed sequence through one pinned CometBFT node and named the gaps it found. This package does two things, in that order. First, it runs every capability byoo's contracts define through the node and compares each line with the base, so the gaps are found where they are rather than only where the fishery reaches. Second, it researches and designs one mitigation for each named gap, proved on the same harness where the gap allows. A mitigation that would change a contract's meaning is written as proposed text for his review and is not merged.

## Goals and non-goals

- **G1. Capability coverage.** Each contract example game (dock gate, fishery, review desk, route choice, stock gauging, tender) and the sequences for what the fishery does not reach (couplings and estimates; potentials and their rules; execute jobs with bounds; several cases and actors; batches under a count rule; identity gating; refusals of each kind; the actuator worker; replay) run through the node and are compared with the base line by line.
- **G2. The capability matrix.** For each contract clause the runs exercise: passes, differs (a finding), or cannot run (and why).
- **G3. The mitigations.** For each named gap: the prior art, the options, one mitigation designed at the contracts' level, and its proof on the harness or the reason there is none.
- **G4. The summary for his review.** One page: the matrix's totals, each gap's mitigation, and the proposed contract text awaiting him.
- **Not:**
  - a change to a contract, `spec/`, `tests/`, the glossary, `scripts/`, `pyproject.toml` or `uv.lock`; a mitigation that changes a contract's meaning is proposed text only (R-15);
  - any binary but CometBFT v0.38.17, fetched by WP33's script; any address but 127.0.0.1; more than one validator;
  - building CometBFT from source, or a container (F-1's options are researched, not tried);
  - an outward act: a merge to `main`, a tag, a release, publishing, a repository setting;
  - mitigating a gap first found after S begins (R-9): it goes to WP36, where it is traded (02:22);
  - writing request rows for his review into `notes/mission-3/design/README.md`: the proposed contract text goes to him through the ACE, in a separate step.

## Deliverables

| ID | Deliverable | Serves |
|---|---|---|
| D-1 | **The coverage harness**, `notes/mission-3/research/reuse/roundtrip/coverage/`: a driver that plays a named sequence through the node and through `spec/`, and prints the two side by side, one line a call, with a status of 0 when every line is the same; reusing WP33's node, bindings, application and worker, not copying them | G1 |
| D-2 | **The sequences**, in the same folder: one per game and one per capability G1 names, each drawn from the game's contract tests or the clause it exercises, with its tests | G1 |
| D-3 | **The matrix**, `coverage/matrix.md`: one row per contract clause exercised (its id, the sequences that reach it, passes, differs with the finding's id, or cannot run with the reason); each run's output pasted whole | G2 |
| D-4 | **The findings**, appended to WP33's `findings.md` as F-12 onward, in its form (what differs, the clause, the smallest change) | G1, G2 |
| D-5 | **The mitigation pages**, `notes/mission-3/research/mitigations/`, one per gap: the gap, the prior art (public, linked, dated), the options, the mitigation, its proof (a sequence in D-2 and its result) or why none, and the clause it touches. A contract change appears only as proposed text, marked for his review | G3 |
| D-6 | **The summary**, `mitigations/README.md`: the matrix's totals, one line per gap with its mitigation and proof, and the proposed contract text in one list for his review | G4 |
| D-7 | **The records**: `work-packages/WP35-decisions.md`, `work-packages/WP35-progress.md`, one trace per unit (`work-packages/WP35-<unit>-trace.md`), `work-packages/board.md`, and WP35's row in `work-packages/INDEX.md` | G1–G4 |

## Requirements

| ID | Requirement | Checked by |
|---|---|---|
| R-1 | **Honest comparison.** The node's column is read from the node's committed results; the base's from `spec/` directly; no state is shared that makes equality trivial; a sequence that alters one expected outcome makes that line, and only it, differ | Each sequence's test, including one altered outcome; a fresh review |
| R-2 | **Every game, every named capability.** Each of the six games and each capability G1 names has a sequence that runs, or a matrix row saying why it cannot | D-3 against G1's list; a fresh review |
| R-3 | **The matrix is traced.** Each row names a clause that exists in the contracts, and each status cites a sequence's pasted output or a reason | A reviewer's check of each clause id against the contracts; D-3's pastes |
| R-4 | **Findings in WP33's form.** Each difference is a finding: what differs, the clause, the smallest change; none edits a contract | D-4; `git diff` of the contracts is empty |
| R-5 | **One page per named gap.** The named gaps are WP33's F-1 to F-11 and the packet's L-4 and L-5 (L-6, L-7 and N-3 are F-6, F-7 and F-8), and the findings the coverage units and M1 to M6 add (R-9); one page each, though gaps that share a source may share a page, each with its own heading | D-5's list against `findings.md` and the packet |
| R-6 | **Prior art first.** Each page names what exists (in CometBFT or other adopted tools, or in the literature) before it designs, and says why it adopts, wraps or builds; sources public, linked, with the date read | Each page's prior-art section lists at least two public sources with dates; a fresh review |
| R-7 | **Proof where the gap allows.** A mitigation that runs on the harness has a sequence showing the gap closed (the line now the same, or the difference removed); one that cannot says why (for example, a contract change awaiting him, or a second node) | D-5's proof sections against D-2's outputs |
| R-8 | **Contracts untouched.** A mitigation that changes a contract's meaning is written as proposed text in its page and in D-6's list, marked for his review (R-15), and is not merged | `git diff --exit-code <merge base> -- notes/mission-2 spec tests scripts docs/vocabulary pyproject.toml uv.lock` passes |
| R-9 | **The list closes when S begins.** Every gap found by the coverage units or by M1 to M6 is mitigated in M7 or in its own unit before S begins, and `WP35-decisions.md` records the closed list then. A gap first found after that is paged (gap, prior art, options), named in D-6, and handed to WP36, which trades it (02:22); none is deferred | The decisions row; D-5's list; D-6's hand-overs |
| R-10 | **The allowed machinery only.** Only CometBFT v0.38.17 runs, fetched and checked by WP33's script; localhost; one validator; each node started and stopped by its own PID | The traces; `grep` for any other address or tag in the package's files; a fresh review |
| R-11 | **Method.** Test first; units of about 600 lines or fewer, reviewed fresh; glossary words; no AI attribution; record times from `date`; writers run targeted tests and the full suite runs at each gate | The units' reviews; `uv run --frozen ruff format --check` and `ruff check --no-force-exclude` on the package's folders; `scripts/check_vocabulary.py --terms scripts/vocabulary-prose-terms.txt` on them; `tests/scripts/test_no_local_paths.py` |
| R-12 | **Trades until the design lock (02:22).** A new gap is researched, its alternatives named and traded in the design record's form, in its page or a unit of its own. A past trade (the thirteen studies, WP32's engine, WP34's hookups) on which this package's evidence bears is reopened: the evidence named, the trade rescored, the old table kept as the record, and a flipped recommendation marked for the packet. A re-trade that changes a contract's meaning, and any new binary, are his (R-15) | D-5's pages; each reopened trade's page shows both tables; a fresh review |

## Definitions

- **Good:** he reads one page and sees which of byoo's capabilities hold on the engine, which differ and why, and for each gap what would close it, what it costs, and which contract text awaits him.
- **Good enough:**
  - D-1 to D-7 are written;
  - R-1 to R-12 hold;
  - a fresh review bounded to R-1 to R-12 finds no open defect;
  - `scripts/check.sh --full` and CI on `dev` are green.
- **Done:** good enough, **no open item unresolved**, and the ACE's acceptance recorded.

## Units (the PM's call), sized first

Coverage first: it finds the gaps the mitigations then address. Coverage is expected to be the larger part.

| Unit | Work | Size |
|---|---|---|
| C1 | the coverage harness (D-1) and the matrix's form (D-3), proved on the fishery's fixed sequence (10 calls, 0 differ, as WP33) | about 350 lines |
| C2 | dock gate and review desk | about 350 |
| C3 | route choice, stock gauging and tender | about 400 |
| C4 | couplings and estimates; potentials and their rules | about 450, split if over 600 |
| C5 | execute jobs with bounds; several cases and actors; batches under a count rule. Sequences that depend on the base's clock run as they are and are recorded as instances of F-7 (differs), then rerun on M5's clock item; the matrix keeps both results | about 400 |
| C6 | identity gating; each refusal kind; the actuator worker across the games; replay | about 400 |
| M1 | the engine's profile: F-1 (binaries), F-2 (the cache: kept, by the ACE's call of 02:05; the page designs what its two revisit triggers would need, such as rate-limiting at intake), L-4 (the byte bound), L-5 (the batch and the block interval, from U6's latency runs) | about 300 |
| M2 | the actuator worker: F-3 and the worker's F-9 to F-11 | about 300 |
| M3 | refusals and the chain: F-4 and F-6 (L-6) | about 300 |
| M4 | readings and fusion: F-5 (P-4) | about 250 |
| M5 | time: F-7 (L-7) | about 250 |
| M6 | fourth-form rules: F-8 (N-3) | about 250 |
| M7 | pages for the findings the coverage units and M1 to M6 add (R-9), as many units of this size as they need | about 300 each |
| S | the summary (D-6), the records (D-7) and the closing review | about 200 |

C1 first, reviewed and merged. C2 to C6 then run two at a time, each gated. Each writes its own matrix fragment (`coverage/matrix-<unit>.md`) and its findings unnumbered; the PM numbers the findings from F-12 in merge order, and S joins the fragments into `matrix.md`. At the coverage gate the named-gap list is recorded; M7 absorbs what later units add until S begins (R-9). M1 to M7 then run two at a time, each reviewed fresh; a mitigation page may start research before the coverage gate, but its proof follows it. S follows all. WP35 runs beside WP34; its units hold no gate of WP34's.

**Blast radius.** Writes: `notes/mission-3/research/reuse/roundtrip/coverage/`; `notes/mission-3/research/reuse/roundtrip/findings.md` (F-12 onward appended); `notes/mission-3/research/mitigations/`; `work-packages/WP35-*.md`, `work-packages/board.md`, `work-packages/briefs/`, `work-packages/INDEX.md` (WP35's row only). Outside the repository: WP33's cache and per-run temporary folders. Not: WP33's existing harness files (imported, not edited; a needed change there is a recorded call), `spec/`, `tests/`, `scripts/`, `docs/vocabulary/`, the contracts, the research index (`notes/mission-3/research/README.md` and its entries), the design record's index (`notes/mission-3/design/README.md`), `.github/`, `pyproject.toml`, `uv.lock`.

## Agent's defaults (approved or changed as one decision; each is a revisable default)

1. Coverage lives beside WP33's harness, in `roundtrip/coverage/`, so it imports WP33's node, bindings, application and worker; the mitigation pages live in `notes/mission-3/research/mitigations/`.
2. Each game's sequence is drawn from its contract tests in `tests/contract_examples/`, read, not imported, where importing would couple the harness to `tests/`.
3. The base is `spec/` as it stands; a capability `spec/` does not build (for example the fourth form, F-8) is a "cannot run" row, not a new build. Where `spec/` builds a capability only in part, the base column is what `spec/` resolves: for a batch under a count rule, the requests resolved one at a time in block order (C-P4.13); for replay, the node's first run against its own replay of the blocks (C-P4.6, C-B3.17). A clause with no base in either form is a "cannot run" row with that reason; C-P4.12's memory of spent identities is in that class. Sequences that depend on the base's clock are F-7's instances until M5 (C5's row).
4. The worker's findings are F-9 to F-11 (WP33-decisions, 02:02), so the named gaps are F-1 to F-11 with L-4 and L-5. The 02:08 row names F-1 to F-8 "with F-3's worker pattern as U5b exercised it", and the 02:02 row numbers that pattern's findings F-9 to F-11.
5. Gaps that share a source share a page (F-4 with F-6; F-3 with F-9 to F-11), each with its own heading.
6. F-1's options (building from source, containers, an older release with binaries) are researched and costed only; no other binary is fetched.
7. The pinned libraries are WP33's (`grpcio-tools`, `grpcio`, `protobuf`, `websockets==17.4`), through `uv run --with`; no other dependency without a recorded call.
8. A unit that finds a capability cannot run on one node (for example several validators) records it as "cannot run" with the reason, and does not build a second node.

## Open decisions

None. Every item was resolved through the decision loop.
