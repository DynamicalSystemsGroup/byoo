# Trade study S3: the metrics slot

| | |
|---|---|
| **Status** | WP28 study S3, a record of D-1 (`work-packages/WP28-scope-of-work.md`). A recommendation for the ACE's call, logged in `work-packages/WP28-decisions.md`. No dependency is added and no contract or `spec/` file is edited. |
| **Reads** | C-P3 (Version 0.2) as merged on `dev` at `a675cfed` (the contracts last changed at `ddd632bf`); the symbols below as at that commit. A-side study: before WP27's remaining units, which edit none of the symbols cited. |
| **Level** | Logical, with the one physical choice below. |

## Question

What does the base build the metrics slot on: its own code, or a library for the metric, its range, and the check of a set of values against ranges? And what does a metric expose, read-only, to a view that shows play against the envelope (Q4's seam)?

- **Serves.** C-P3 (Version 0.2), invariants C-P3.1 to C-P3.8; the mission's R-8 (each metric has an acceptable range, the envelope is checkable metric by metric, the potential is computable, a game with no metrics runs with no envelope), G4 (rescope without a code change), G7 and R-12 (thin core), R-18 (a study before any dependency). The oracle side is C-B2 (Version 0.2); the measure inputs are bound by C-K3 (Version 0.3); which actions need an estimate is C-K4 (Version 0.3). None is studied here.
- **Hard to undo.** Every game's declaration names its metrics, ranges and rules in the form chosen; a dependency in the core is in every game.
- **The physical choice.** The scope's table assigns S3 no physical choice, and the contract C-P3 states none for phase 3 (`grep -nE "phase 3's|physical choice"` finds nothing in C-P3). Recorded: none left.
- **Carried from Mission 2.** `notes/mission-2/architecture/trade-studies/blocks-and-metrics.md`, part B, chose a versioned data declaration apart from the oracles (B1) over a declaration in class code (B2) and a pipeline convention (B3), by 4.85 to 3.10 and 2.05. That ruling stands as the base of option M1; the options here weigh the slot's remaining parts. Its criteria are re-cut to the contract's invariants, so its scores are not copied cell by cell; where a cell is the same reasoning it says so.
- **Moved since Mission 2.** His ruling of 30 Dec 2026, 14:17 (2.1, 2.2): the potential is not required (C-P3.8) and an improvement rule admits a change of zero (C-P3.5). The retired word for the computation of the metrics, measurement, is assessment (ruling of 29 Dec 2026, 19:48). A metric with no declared range is refused (C-P3.3); `spec/logical/declarations.py::Metric` has no default for it, which closes research finding F6.

## Sources

Read now, 30 Dec 2026, from public pages and repository files only.

- The research entry: `notes/mission-3/research/slots.md#metrics`, whose candidates are re-read below, and `notes/mission-3/research/gaps.md#cacp-for-games`, tests 1 to 3 (what a view reads).
- Contracts: `notes/mission-2/architecture/contracts/parts.md` (C-P3), `bindings.md` (C-B2, C-B3), `couplings.md` (C-K3, C-K4), `adapter.md` (C-B5, Version 0.7), all at the commit read.
- Symbols, as merged: `spec/logical/declarations.py::Metric`, `spec/logical/declarations.py::Metrics`, `spec/logical/declarations.py::nonneg`, `spec/logical/components.py::metric_evaluation`, `spec/logical/oracles.py::metrics_of`, `spec/logical/oracles.py::estimate`, `spec/logical/oracles.py::rule_holds`, `spec/functional/base.py::Assessment`, `spec/functional/base.py::Estimated`, `spec/functional/examples/game.py::potential`.
- `docs/vocabulary/glossary.md`: *metric*, *envelope*, *potential*, *assessment*, *unquantified*.

| Candidate | Link | Licence | Last release | Read |
|---|---|---|---|---|
| scikit-learn | https://pypi.org/project/scikit-learn/ ; https://scikit-learn.org/stable/modules/model_evaluation.html | BSD-3-Clause (PyPI licence expression) | 1.10.0, uploaded 2026-12-09 (https://pypi.org/pypi/scikit-learn/1.10.0/json; requires numpy, scipy, joblib, narwhals, threadpoolctl) | 2026-12-30 |
| Hugging Face Evaluate | https://pypi.org/project/evaluate/ ; https://huggingface.co/docs/evaluate/index | Apache-2.0 (PyPI) | 0.4.6, uploaded 2025-09-18, still the latest; core requirements include datasets, pandas, numpy, huggingface-hub, requests | 2026-12-30 |
| RTAMT | https://pypi.org/project/rtamt/ ; https://github.com/nickovic/rtamt | BSD-3-Clause (PyPI metadata) | 0.4.10, uploaded 2026-09-19; one requirement, antlr4-python3-runtime pinned to 4.7 | 2026-12-30 |

Read in the research record and not scored, with the reason: PyViability (BSD-2-Clause; 0.2.0, no dated release, latest commit 2018-09-25) and VIKAASA (Apache-2.0; 2.1.2, latest commit 2019-07-23) compute viability kernels from a state space and its dynamics, which is a designer's analysis of a world model and no part of the slot; the potential-game and viability articles (CC-BY-SA-4.0 as read) are theory with nothing to install. They stay where the research put them (`slots.md#metrics`, Takes).

**Re-read after WP27's acceptance (`47c866fd7`).** Commit read: `a675cfed` (the Reads row). `git diff a675cfed 47c866fd7 --stat` on the cited files: `parts.md` +6 -4; `bindings.md` +9 -7; `adapter.md` +8 -6; `base.py` +419 -18; `game.py` +24 -8; `components.py` +54 -21; `couplings.md`, `declarations.py` and `oracles.py` unchanged. Changes that bear, and why none moves a cell: the three contracts' *status* wording and Versions (U10) touch no clause the study cites for a metric (C-P3, C-B2, C-B3, C-K3, C-K4 and C-B5.1 and C-B5.5 are as read); in `base.py`, `Assessment` and `Estimated` are untouched, `Permissible` gained `repeat` and `actor` (U5) beside its `metrics` field, and `Envelope` gained `schema` (U2b) and `covered_extra` with its `versions` field as it was, so the emit route's reading of the version in force from the event `Envelope` still holds; in `components.py`, `metric_evaluation` and `oracle_calls` are untouched, and `spec/functional/examples/game.py::potential` is untouched (its hunks are the receipt input and the *status* wording). The line and the routing check (U8, U6) add no way for a view to pull a metric, so the study's reason for emit stands. Versions cited have risen since: C-B5 read at 0.7, now 0.8 (the *status* wording only), noted and not rewritten; C-B3 stays 0.5, C-P3 0.2. No cell, total, sweep or draw moved, no script was needed, and the recommendation stands. The two notes under Findings stay as they stand (neither is resolved by WP27).

## Alternatives

| Id | Option | Concretely |
|---|---|---|
| M1 | Own code, as the specification stands | The declaration is `Metrics` of `Metric` (name, input names, a conditioning function, an acceptable range); the assessment is `metric_evaluation`, giving `Assessment` (values, within, reads); the estimate and the three rules are `estimate` and `rule_holds`; the potential, where a game provides one, is the game's function. Standard library only. This is Mission 2's B1. |
| M2 | Own code, with a signed margin in the assessment | As M1, and `Assessment` also carries, for each metric, its range minus its value (negative outside), the idea RTAMT's robustness degree shows. One more field the base fills. |
| M3 | scikit-learn scorers | A metric is a scorer made by `make_scorer`, with `greater_is_better`; the values come from the scorer, and the base wraps them with a range and the check. Research candidate: scikit-learn metrics and scorers. |
| M4 | RTAMT as the range check | Each range is a signal temporal logic bound; the monitor's robustness degree gives within or outside and how far. Research candidate: RTAMT. |
| M5 | Hugging Face Evaluate modules | A metric is an Evaluate module with a card. Research candidate: Hugging Face Evaluate. |

## Criteria and weights

Weights sum to 1.00.

| Id | Criterion | Trace | Weight |
|---|---|---|---|
| 1 | Range and envelope, metric by metric: a declared range as data and each value reported within or outside it | C-P3.3; R-8 | 0.25 |
| 2 | Versioned data declaration: a rescope is a new version with no code change, and each computation names its version | C-P3.1, C-P3.4; G4 | 0.15 |
| 3 | Direction and conditioning: non-negative, smaller better; a malformed output refused, never summed into a value | C-P3.3, C-P3.6; C-B2 (Version 0.2) | 0.10 |
| 4 | Rules and the estimate: elementwise, directional, inform only; a change of zero admitted; no scalar unless declared | C-P3.5, C-P3.6 | 0.15 |
| 5 | Thin core and upkeep: no dependency, the smallest seam, nothing duplicated | G7, R-12, R-18 | 0.20 |
| 6 | What a view reads: plain, read-only data from which each metric against its range, and the version, can be shown | Q4's seam; CA/CP tests 1 to 3 | 0.15 |

## Scores

Scale 1 to 5, higher is better. Totals are weights times scores.

| Criterion | M1 | M2 | M3 | M4 | M5 |
|---|---|---|---|---|---|
| 1 | 5: `Metric.eps` is the range and `Assessment.within` the answer per metric, as `spec/logical/components.py::metric_evaluation` computes it (C-P3.3) | 5: the same (C-P3.3) | 2: a scorer has a natural range but no declared one and no check of a set of values against ranges (scikit-learn page above; research `slots.md#metrics`); the base would write both | 3: a bound is a formula over a signal in time and the degree says how far (RTAMT page above), but C-P3.3's range bounds one assessment's values, so each range is a formula to write | 2: the Evaluate page (read in full) shows a card of limitations in prose and no range or check of values; scored as absent |
| 2 | 4: the declaration is data with a conditioning function in it (C-P3.1; `spec/logical/declarations.py::Metrics`); not 5, because `Metrics` has no version field and the version reaches an entry through its `versions` (finding note below); Mission 2's B1 carried | 4: the same | 2: scorers are code objects with no version or range (scikit-learn page above; Mission 2's B3 cell, carried), so C-P3.1's rescope needs code | 3: a formula is text and can be versioned (C-P3.1), but nothing in the tool names a vector version (RTAMT repository page) | 2: modules load by name with their own versions (Evaluate page above), which govern no rescope (C-P3.1) |
| 3 | 5: `spec/logical/declarations.py::nonneg` refuses a malformed value and smaller is better by construction (C-P3.3) | 5: the same (C-P3.3) | 3: `greater_is_better=False` negates the value (scikit-learn page above), so a negative number must be conditioned back to non-negative (C-P3.3) | 3: the degree is positive when the bound holds (RTAMT page above), so the sign is flipped and conditioned (C-P3.3) | 2: the Evaluate page shows no call signature or direction convention; scored as absent, so a game conditions each module (C-P3.3) |
| 4 | 5: `spec/logical/oracles.py::estimate` and `spec/logical/oracles.py::rule_holds` give the delta and the three rules, a zero delta admitted (C-P3.5, C-P3.6) | 5: the same (C-P3.5, C-P3.6) | 2: the scorer supplies values only (scikit-learn page above); the delta and rules are still own code (C-P3.5) | 2: it checks a formula and has no delta or rule form (RTAMT page above); own code for C-P3.5 | 2: values only (Evaluate page above); C-P3.5 is own code |
| 5 | 5: standard library only, nothing to keep (G7, R-12) | 4: the same, and the seam grows by a field a view can compute from two others, a second source of one fact (C-P3.6 spirit: nothing derived is declared twice) | 1: five requirements incl. numpy and scipy (PyPI metadata above) for a range check the core does not need (R-12) | 2: one pinned requirement, antlr4-python3-runtime 4.7, and a formula language for a bound (PyPI metadata above) | 1: core requirements include datasets, pandas and huggingface-hub, and no release since 2025-09-18 (PyPI page above) |
| 6 | 4: `spec/functional/base.py::Assessment` is a frozen tuple of values, within and reads; names and ranges come from `Metric`; positional, so a view zips them (CA/CP tests 1 to 3 of `gaps.md`) | 5: also carries the distance, so a view shows how far with no arithmetic (test 2 of `gaps.md`) | 2: scorer objects are callables, and a view reads numbers only (scikit-learn page above; test 1 of `gaps.md`) | 3: a robustness series is time-ordered and fits test 4 of `gaps.md`, but it is a monitor's output and not the slot's (RTAMT page above) | 2: as M3 (Evaluate page above; test 1 of `gaps.md`) |
| **Total** | **4.70** | **4.65** | **1.90** | **2.65** | **1.80** |

## Robustness

Computed by a script run in scratch, not kept. Method: the standard library's `random.Random(4)`, a fresh one for each draw set; weights, 20,000 draws, each `[r.expovariate(1.0) for each criterion in table order]` normalised to sum 1; cells, 20,000 draws, each taking for every option in table order and every criterion in table order `r.choice((-1, 0, 1))`, added and clipped to 1 to 5, at the base weights; totals rounded to 9 decimals and a tie shares the draw (each tied option takes an equal fraction of it); single-weight sweeps in steps of 0.001 with the other weights rescaled in proportion. Shares are rounded to one place.

- M1 leads M2 by 0.05, M4 by 2.05, M3 by 2.80 and M5 by 2.90. This is a near tie between two forms of own code.
- Single-weight sweeps: only two weights flip the leader, both to M2. Criterion 5 (thin core and upkeep): M2 leads below 0.158 (base 0.20). Criterion 6 (what a view reads): M2 leads above 0.191 (base 0.15). No weight puts M3, M4 or M5 first.
- Random weights (20,000 draws): M1 50.6%, M2 49.4%, M3 0%, M4 0%, M5 0%.
- Each cell varied by up to one point (20,000 draws): M1 54.1%, M2 45.9%, M3 0%, M4 0%, M5 0%.
- A tool never leads: no weight and no ±1 cell shift puts M3, M4 or M5 first. The single changes of two points or less that flip M1 to M2 are any one-point or two-point fall in an M1 cell, or a one-point rise of M2 in criterion 2 or 5.
- Open point from research (Q6, exact or ordinal potential): left. C-P3.8 requires no potential, so no slot choice depends on it.

## Recommendation

For the ACE's call.

- **Place: own code, in the core, as the specification stands (M1).** The metrics seam is a declaration of metrics with ranges, a check of values against ranges, an estimate and three rules, all of which `spec/` already holds in standard-library Python. A tool in the core needs a shown absence of a lighter route; here the lighter route exists and is the code already written, and no tool reads a range as data or checks a set of values against ranges. A metric's measure function, and any library behind it (a scorer, a signal monitor), is the dependency of the component that a game brings (the research's Placement), not the core's.
- **What a metric exposes, read-only (Q4's seam).** For each metric: its name and acceptable range (`spec/logical/declarations.py::Metric`), its assessed value and whether it lies within the range (`spec/functional/base.py::Assessment`, `values` and `within`, a frozen tuple), the reads the values relied on, and the version in force (the entry's versions). Nothing in it is callable or writable, and nothing reaches a check or a move. A game with no metrics exposes none and has no envelope (C-P3.2). That answers tests 1 to 3 of research `gaps.md`'s CA/CP entry for this slot; a series over time (test 4) is the ledger's, not the slot's.
- **How a view gets them.** By emit, from the ledger and S11's line; that is the ACE's default for Q4's seam (`WP28-decisions.md`) and needs no contract change. Values are in an act's reply (`spec/functional/base.py::Permissible`, field `metrics`) and, where an entry's payload carries them, on the ledger (C-B3 (Version 0.5)); and the version in force is on the ledger's event `Envelope` (`spec/functional/base.py::Envelope`), not on `Assessment`. A pull is not an equal option: a view cannot pull a metric's value through C-B5 (Version 0.7), whose C-B5.1 gives five operations and whose C-B5.5 gives a working state, which holds the positions and the versions in force only, so a pull would need a sixth operation or a wider C-B5.5. It is raised to him as a request (mission R-8, R-10) only if U15's seam table names a CA/CP test that emit cannot meet. Nothing in this study names one for the metrics. This study fixes only what is emitted, as above.
- **The closest outside tool is RTAMT (M4, 2.65).** It is the only candidate that returns how far a value lies from its bound. It would flip the choice if the game needed a rule that play stays within range over several resolutions as a monitored specification (a fact that would change criterion 1 and 4 cells, 3 to 5 and 2 to 4, from a ledger-side pattern), or if criterion 1 and 6 outweighed all else: with M4's cells as scored it trails M1 by 2.05, and it would lead only if its cells for criteria 1, 2, 4, 5 and 6 were all 5 (4.80 against 4.70). No weight flips it. Even then it would sit as a component's dependency, not the core.
- **M2 is a low-regret deferral, not a rival.** Choosing M1 over M2 is a judgement within a tie, not a scored lead (0.05). The margin is range minus value; a view derives it from `values` and `Metric.eps` in one line, so the base need not carry a second source of it. Reopen M2 if a view cannot hold the declaration beside the assessment. The regret is not nil: `Assessment` is read by position, so a field added later breaks a positional reader; adding it at the end, and naming the fields, keeps that cost small.
- **No new dependency.** `pyproject.toml` and `uv.lock` are unchanged.
- **Physical choices.** None assigned to S3 and none left.

**Findings.** None. C-P3 (Version 0.2) states what the study needed. Two notes, neither a defect: the cited `Measurement` of the research record is `Assessment` in `spec/functional/base.py` as merged, so the reading there is renamed and no contract changes; and C-P3.1 names a version "the vector" carries while `Metrics` has no version field (the version in force reaches an entry by the entry's `versions`), which phase 4 settles when it writes the declaration's form and which no clause forbids. It is a note and not a finding: the spec lags its contract, and it is **a phase 4 input**, listed in the index with the other places where the spec lags its contract. The seam does not depend on it, because under the emit route a view reads the version from the event `Envelope`.

## Losing options and what would reopen them

- **M2 (signed margin).** Reopen if the view's tool cannot read ranges beside values, or if two views disagree on a margin they each compute. The cost is one field in `Assessment` and one invariant that it equals range minus value.
- **M3 (scikit-learn scorers).** Reopen only for a component, never the core: a game whose measure function is a predictor's score brings scikit-learn itself, conditioned to non-negative, smaller better. Reopen for the core never.
- **M4 (RTAMT).** Reopen if a rule that play must stay in range for several resolutions is wanted as a monitored specification. That is a pattern in the ledger (glossary, *pattern*), not the slot's; it would be a component's dependency or the custodian's tooling.
- **M5 (Hugging Face Evaluate).** Not reopened: no range, no release in over a year, and a heavy core requirement set for a check of a few lines.
- **Unscored candidates.** PyViability and VIKAASA reopen only as a designer's analysis of a world model, outside the base.
