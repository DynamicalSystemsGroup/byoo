# WP2b — Scope of work: converter spike for mission D-6 (pages to a Turtle store and back)

| | |
|---|---|
| **Status** | DRAFT. Approved only by the recorded act below. Nothing in this package is executed before then. |
| **Supervisor (accountable)** | mzargham |
| **Repository** | `DynamicalSystemsGroup/byoo`; this document at `work-packages/WP2b-scope-of-work.md` on `dev` |
| **Approval record** | Verbal, quoted verbatim with the time in `work-packages/WP2b-decisions.md`. Under the mandate in `work-packages/driver-log.md` the ACE holds this gate. |
| **Acceptance record** | Verbal, quoted verbatim with the time in `work-packages/WP2b-decisions.md`. The ACE holds this gate, on its own independent verification (a fresh-context review in `work-packages/WP2b-review.md`). The readout then goes to the chief engineer, who decides D-6; that decision is not this package's acceptance. |
| **Precondition** | WP2 and WP4 accepted (`WP2-decisions.md`, `WP4-decisions.md`): the studies in `docs/trade-studies/` and SCAT's code and example vaults at `packages/scat-tools/`. |

**Numbering.** G1, D-1, R-1 below are local to WP2b. Items of `MISSION.md` are cited as "mission D-6", "mission R-12". "TS-2 B", "TS-3 A", "TS-4 R" are the alternatives of the WP2 studies (`docs/trade-studies/joint-consistency.md`, "Alternatives as the studies name them").

## Purpose

WP2 left mission D-6 (storage) undecided on one unmeasured piece. The clean set (a deterministic Turtle store per scope, TS-2 B, with Turtle as the form, TS-3 B) removes hand editing of SCAT's pages, which is a change to SCAT's user-facing behaviour, a mission non-goal and so the chief engineer's call (`WP2-decisions.md`, 10:22). The alternative keeps SCAT's hand-edited pages (frontmatter and Markdown tables, TS-3 A) beside the store, through a converter whose cost and fidelity nobody measured. This package measures it, on SCAT's own example vaults and golden fixtures, and writes the evidence as plain options for D-6 that the ACE can take to the chief engineer. **It decides nothing.**

It is a spike: it answers five questions and stops. It builds no product code.

## Goals

- **G1. Round trip.** Know whether pages to Turtle to pages comes back byte-stable on SCAT's examples, and where it does not, why.
- **G2. Determinism.** Know whether the Turtle the converter writes is deterministic (same input, same bytes, across runs and processes).
- **G3. Losses and conventions.** Know what the pages carry that the store does not keep, or keeps only with a convention: n-ary process records written on pages (TS-3 A with TS-4 R), the narratives' tables, status fields as process state (X_P, mission R-11), and anything else the measurement turns up.
- **G4. Effort.** Have an estimate of the effort to build and maintain a converter that closes the gaps G1 to G3 find.
- **G5. Reuse.** Know what already exists that a converter would reuse: rdflib, and what in `scat_tools` (`rdf.py`, `export.py`, `vault.py`) and in ant-rdf's deterministic writer applies as it is.
- **G6. The options for D-6.** Give the ACE a readout that states the options for mission D-6 plainly, each with what SCAT's users would notice, resting on the measures of G1 to G5.

## Non-goals

- **Deciding D-6.** The ACE brings the options to the chief engineer; no part of this package records or implies a choice. A recommendation is allowed, marked as the ACE's to adopt or not.
- **Product code.** No converter to keep, no store implementation, no code under `src/` or `tests/`. Spike scripts only, in the spike directory, and they may be thrown away.
- **Any write to `packages/scat-tools/`.** It is read and run, never changed. Round-tripped pages and Turtle are written under a scratch directory outside the repository tree, or under `spikes/wp2b/out/`, which is git-ignored (no vault page is committed as output).
- **Any change to `pyproject.toml` or `uv.lock`.** Dependencies are borrowed per run with `uv run --with`.
- **A new trade study** (scoring, weights, robustness). The WP2 studies stand; this adds measurements to their open cells, and the readout says which cells it bears on.
- **Storage not in the question:** the trajectory store, the event log and quad store alternatives (TS-2 C, D, E) are not measured; the conformance engine (TS-1, decided) and anything WP5a or WP5b own are not touched.
- **Changing SCAT's pages, checks or behaviour,** or designing the base's storage interface, the contracts (mission D-2) or the architecture note (mission D-7).

## Deliverables

| ID | Deliverable | Serves |
|---|---|---|
| D-1 | **Spike scripts** under `spikes/wp2b/` *(default)*: one script per measure (round trip, determinism, loss inventory, reuse probe), each runnable with `uv run --with <deps> python spikes/wp2b/<script>.py <vault>` and printing its measure as plain lines; one `run_all.sh` that runs them on the sample set. A `README.md` there lists them and the command lines | G1, G2, G3, G5 |
| D-2 | **Measurements record:** `spikes/wp2b/results.md`, the printed output of D-1 on the sample set, with date, rdflib version, scat-tools commit and the machine's Python version | G1, G2, G3, G5 |
| D-3 | **Readout** at `docs/d6-converter-readout.md` *(default)*: the five measures with the numbers; the loss inventory; the effort estimate with its assumptions; the reuse list; the options for D-6 each with what SCAT's users would notice; which cells of the WP2 studies (TS-2 B, TS-3 A, TS-4 R) the measures bear on and how; what was not measured | G1 to G6 |
| D-4 | **Package records:** `work-packages/WP2b-decisions.md` and `work-packages/WP2b-review.md`, written by the ACE and the fresh-context reviewer, not by the spike's units | G6 |

## Requirements

Functional and logical level. Each measure is printed by a script a reviewer can run; the readout cites the printed figure.

| ID | Requirement | Checked by |
|---|---|---|
| R-1 | **Sample set.** The spike runs on, at least: the example pages in `packages/scat-tools/contracts/examples/`; the vault `research/toolchain/spike/vault` (20 pages); the vault `research/range/koi/vault` (36 pages); and the vault `research/node-pages/vault` (210 pages) *(default set; the readout lists each with its page count and why any was left out)*. The golden fixtures `packages/scat-tools/tests/golden/wp42_outputs.json` and `packages/scat-tools/tests/golden/ttl_provenance_at_wp42.json` are used as the oracle where R-3 says | `run_all.sh` prints the sample set with page counts; inspect against the list |
| R-2 | **The round trip is measured on bytes.** For each vault, the converter goes pages to Turtle store to pages in a scratch directory. The script prints: pages in, pages out, pages byte-identical, pages that differ, and, for each differing page, the first differing line and a class of difference (whitespace, key order, table padding, quoting, body text, lost field, other). A page that cannot be converted is counted and named, not skipped silently | `uv run --with rdflib python spikes/wp2b/roundtrip.py <vault>` prints the counts; a reviewer runs it on one vault and diffs two named pages by hand |
| R-3 | **Behaviour, not only bytes.** On the vaults the golden fixtures cover, the round-tripped vault gives the same results as the original under SCAT's own checks and views: the comparison the fixtures make (the hashes in `packages/scat-tools/tests/golden/wp42_outputs.json`; the provenance of `packages/scat-tools/tests/golden/ttl_provenance_at_wp42.json`). Where the fixture does not apply to a vault, the script says so and compares `scat_tools`'s own check results and exported edge tables for the original and the round-tripped vault. The result is printed as same or different, with the difference named | `roundtrip.py --behaviour <vault>`; a reviewer re-runs it |
| R-4 | **Determinism is measured across processes.** The Turtle store of each vault is written at least 5 times, each time in a fresh process with a different `PYTHONHASHSEED`, from the same pages read in a different file order. The script prints the number of distinct byte sequences (the pass is 1) and, if more, a diff of the first two | `uv run --with rdflib python spikes/wp2b/determinism.py <vault>`; the reviewer re-runs it |
| R-5 | **Losses are inventoried.** The script lists, by field and by construct, what a page carries that the Turtle does not hold, or holds only through a convention the converter had to invent. The inventory covers at least: frontmatter keys by type; the narratives' tables (statements, edge tables, the order of rows and paths); page bodies and links; status as process state, the order of statuses and what a hand edit of the field would mean for attributable writes (joint view, "Not scored by any study"); and an n-ary process record (a waiver with author, justification and expiry) written on a page and read back. Each entry says: kept as is, kept with a convention (the convention stated), or lost | `spikes/wp2b/losses.py <vault>` prints the table; the reviewer checks three entries against a page and its Turtle |
| R-6 | **The n-ary case is tried, not asserted.** One process record of ANT's waiver kind (from `ant-rdf`'s `instances/` or its worked cases, read, not changed) and one SCAT status change are written as page conventions and as Turtle process records (TS-4 R), converted both ways, and the result is reported: round trip yes or no, and the convention each needed | `spikes/wp2b/nary.py` prints it; the readout states the conventions |
| R-7 | **Effort is estimated from the measures.** The readout gives a range (person-days to build, and per year to maintain) for the converter that closes the gaps found, split by component (page reader, Turtle writer, page writer, conventions for the n-ary and status cases, tests), each component tied to a measured gap or a reused part, with the assumptions and what would make the range wrong. It also gives the effort of what option (ii) of D-3 needs instead (no converter), for comparison | Inspection: each component line cites an R-2 to R-6 figure or an R-8 reuse item; no component without one |
| R-8 | **Reuse is probed.** For each candidate (rdflib's Turtle serializer and canonicalisation; `scat_tools.rdf.export_rdf` and `export.py`; `scat_tools.vault.read_vault`; ant-rdf's `serialize.py` writer), the script or the readout states what it does today, what the spike ran it for, and whether it serves as is, with changes, or not. The reuse list answers mission R-12: nothing is proposed for building that one of these already does well enough | `spikes/wp2b/reuse.py` prints what each candidate did on the sample set; the readout's list matches it |
| R-9 | **The options are plain and complete.** The readout states, as separate options each with what SCAT's users would notice, at least: (i) Turtle canonical, pages by converter; (ii) Turtle canonical, no hand-edited pages; (iii) SCAT's Markdown vault canonical; and (iv) any further option the evidence shows (or states that none appeared). For each: what an author does differently, what is lost, what a reviewer or the engine reads, and the figures behind it. The options use the glossary's words in its senses (pairing, state space, X_D, X_P, coupling constraint, trajectory) | Inspection against the list; the reviewer reads each option and checks every figure against D-2 |
| R-10 | **Nothing unmeasured is claimed.** Every number in the readout appears in D-2 or is marked an estimate with its basis; what was not measured is listed under its own heading | The reviewer samples five figures and traces each to D-2 |
| R-11 | **Boundary.** WP2b changes only the paths in the blast radius; `pyproject.toml`, `uv.lock` and `packages/scat-tools/` are unchanged; no spike output file is committed other than D-2 | `git diff --name-only dev...<branch>` against the list below; `git diff --stat -- pyproject.toml uv.lock packages/` is empty |
| R-12 | **Spike scripts are runnable and plain.** Each exits non-zero on a failure it can detect, uses fixed seeds and sorted output, pins the rdflib version it printed (`uv run --with rdflib==<version>`, the version in `uv.lock`), and passes `uv run ruff check spikes/wp2b` and `uv run ruff format --check spikes/wp2b` | Run each; the two ruff commands |
| R-13 | **Form.** No AI attribution, no emojis; terms as in `glossary.yaml`; a term the readout needs that the glossary lacks is listed as a proposed addition. Requirements and options are stated at the functional or logical level, and physical options appear as options (`notes/architecture-practice.md`) | Inspection |

## Definition of good

- The chief engineer can choose D-6 from the readout alone, without asking what a figure means: each option says in a sentence what a SCAT author would see change on Monday, and the figure behind it. The measures are on the whole sample set including the 210-page vault, the loss inventory is complete enough that no loss surfaces later in WP5, and the effort range is narrow enough to compare the options by cost.
- The spike finds, or rules out, a better option than the three named, and says so.

## Definition of good enough

- R-1 to R-13 met, with every spike script run and its output in D-2.
- The five measures (round trip, determinism, losses and conventions, effort, reuse) are each stated with a number or an inventory, on every vault of R-1 or with a stated reason for an omission.
- D-3 states options (i), (ii), (iii) and (iv) or "none found", each with what SCAT's users would notice, and names the WP2 study cells the evidence bears on.
- Anything the spike could not measure, and any measure that came out differently on different vaults, is stated in D-3 with what would settle it.
- The ACE has the readout and records in `WP2b-decisions.md` whether it takes it to the chief engineer as written.

## Definition of done

Good enough is met, **no open item remains unresolved**, and the supervisor has accepted the work by the acceptance record above.

## Blast radius

WP2b owns, and changes only:

- `spikes/wp2b/` (new: the spike scripts, `README.md`, `run_all.sh`, `results.md`)
- `docs/d6-converter-readout.md` (new)
- `.gitignore` (one added line, ignoring the spike's scratch output directory `spikes/wp2b/out/`; nothing else in the file)
- `work-packages/WP2b-decisions.md` and `work-packages/WP2b-review.md` (new; the ACE's and the reviewer's)
- `work-packages/board.md` (the PM's rows for WP2b's units)
- its row in `work-packages/INDEX.md`, when it lands

It reads, and does not change: `packages/scat-tools/` (including its example vaults and golden fixtures), `docs/trade-studies/`, `/Users/z/Documents/GitHub/ant-rdf` at the commit in `work-packages/references.md`. It does not touch `MISSION.md`, `AGENTS.md`, `ORG.md`, `glossary.yaml`, `pyproject.toml`, `uv.lock`, `src/`, `tests/`, `scripts/`, `.claude/`, the paths WP5a and WP5b own, or the scat-tools and ant-rdf repositories. The `spikes/` directory is new at the repository root; WP5a and WP5b do not use it *(default; the PM keeps the two scopes disjoint)*.

## Units and parallelisation

Planned by the PM from the approved scope, small and few *(default)*. The measures are independent once the converter prototype exists.

| Unit | Work | Owns | Waits on |
|---|---|---|---|
| U1 | The converter prototype, throwaway: read pages (through `scat_tools.vault.read_vault`), write the Turtle store, write pages back (D-1, part) | `spikes/wp2b/convert.py` | none |
| U2 | Round trip and behaviour; determinism (R-2 to R-4) | `roundtrip.py`, `determinism.py` | U1 |
| U3 | Loss inventory and the n-ary case (R-5, R-6) | `losses.py`, `nary.py` | U1 |
| U4 | Reuse probe (R-8); may start before U1 | `reuse.py` | none |
| U5 | Results record, effort estimate and readout (D-2, D-3; R-7, R-9, R-10) | `results.md`, `docs/d6-converter-readout.md` | U2, U3, U4 |

Each unit is reviewed by a fresh reviewer who runs the unit's script; the acceptance review reruns `run_all.sh`.

## Agent's defaults

- The spike directory is `spikes/wp2b/` at the repository root, and the readout is `docs/d6-converter-readout.md` (outside `docs/trade-studies/`, so the study checker and its index are unaffected). Both appear in Deliverables and Blast radius.
- The sample set of R-1: the contracts examples, the 20-page, 36-page and 210-page vaults named. The ACE may add a vault; fewer than these needs a stated reason.
- A measure of "byte-stable" is on file bytes, as written, with no normalisation; differences are classified (R-2) so that the readout can say which would vanish under a normalising converter.
- Determinism is tested with 5 runs, different `PYTHONHASHSEED` values and a shuffled read order (R-4). More runs are allowed.
- The Turtle form is rdflib's Turtle serializer over a graph built in a fixed order, as ant-rdf's writer does, because those are the stable tools of TS-2 B; the spike may try another rdflib serializer setting and report it, but does not search for other serializers.
- The converter prototype maps the page shapes `scat_tools` reads today, using its reader; it does not re-implement SCAT's checks.
- Effort units are person-days at the spike's own pace, with a stated low, likely and high (R-7).
- The golden fixtures are used as SCAT's own tests use them (R-3); if a fixture is bound to a vault the spike does not use, R-3's second route applies.
- The readout may carry a recommendation from the ACE's view, labelled as such and kept apart from the options, which are stated without one.
- The unit split and the agent identities are the PM's.

## Open decisions (for the supervisor)

- **OD1. How exact must "unchanged" be for SCAT's authors?** The answer sets the pass line for the round trip. Options: (a) *Exact*: a page that goes through the store comes back byte for byte as the author wrote it, whitespace and table padding included; (b) *Canonical form*: pages come back in one fixed, tidy form, so the first conversion may reformat a page (spacing, key order, table padding) but never changes its meaning, and after that a page is stable. This changes what counts as success in G1 and what option (i) costs, so the ACE decides before execution, and the readout reports the other reading's figures too. *Recommendation:* (b), because hand-edited pages are normalised anyway; the pass line is then: after one conversion, a second round trip changes zero bytes and no page's meaning changes (R-3 same); under (a) the pass line is every page byte-identical on the first round trip, and the readout counts the pages that are not.
- **OD2. Does the store hold the prose, or only the structure?** SCAT's pages carry accounts and notes in their bodies; `scat_tools.rdf` today writes the structure (nodes, edges, statuses, statements) and deliberately not the bodies. Options: (a) *Structure and prose*: the store holds everything on a page, so the pages are fully reproducible from it; (b) *Structure only*: the pages stay the home of prose and the store holds what the engine and the checks read, so conversion of prose is out of scope and the pages remain files people keep. This changes what is delivered (the feasible set of the round trip) and what option (i) means for users, so the ACE decides before execution. *Recommendation:* (b), because the engine and the checks read structure, prose is not machine-checked, and leaving it on the pages keeps the converter small; the pass line is then: every structural field and edge round-trips, and bodies come back byte-unchanged from the pages. Under (a) the pass line is every page, body included, reproduced from the store alone.
