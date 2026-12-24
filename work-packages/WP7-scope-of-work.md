# WP7: Scope of work: the architecture note and the close (mission D-7, D-8, D-13)

| | |
|---|---|
| **Status** | DRAFT for the ACE's approval. Approved only by the recorded act below. Nothing in this package is executed before then. |
| **Supervisor (accountable)** | mzargham |
| **Repository** | `DynamicalSystemsGroup/byoo`; this document at `work-packages/WP7-scope-of-work.md`, drafted on the branch `scope-WP7` from `dev` at `b7fed784` (23 Dec 2026) |
| **Approval record** | **Approved by the ACE** under the chief engineer's mandate, Wed 23 Dec 2026, 20:58, with one amendment (default 6 reversed; U3 also owns the author's guide and the readiness refresh); quoted verbatim in `work-packages/WP7-decisions.md`. A change to `MISSION.md` goes to the chief engineer under mission R-10. |
| **Acceptance record** | Verbal, quoted verbatim with the time in `work-packages/WP7-decisions.md`, on a fresh-context review in `work-packages/WP7-review.md`. The chief engineer accepts by merging the milestone PR that carries WP7. |
| **Sizing** | The ACE's lean rule of 23 Dec: only what the chief engineer needs to use and then publish; five units; no hardening; observations go to future work. |

Numbering: goals, deliverables, requirements and units here (G1, D-1, R-1, U1) are local to WP7. Mission items are cited as "mission D-7", "mission R-8". `FW-n` rows are in `work-packages/future-work.md`.

## Purpose

WP7 is the last package of the breakdown. The chief engineer (21 Dec 19:27, amendment 4): "when we hit 0 remaining i start trying to use the tool ... plus recommended future work. once i am able to use it confidently myself i will want to publish the package on pypi".

What he needs from WP7 is narrow. WP7 counts toward "zero remaining", at which he gets onboarding, documentation and future work, and D-13 and the architecture note are those (the ACE, 23 Dec 20:58, default 6); his first use, WP6e's walk, may begin before WP7 ends. **To extend byoo and to decide what next** he needs the architecture note complete and traceable (mission D-7, R-8), the decisions log closed (D-8), and the ranked record of what was found and not built (D-13). WP7 delivers those and the mission's close, and nothing else. The architecture note exists at the level of logic (`docs/architecture/logical.md`, the contracts, `traceability.md`); what it lacks is the account of the entries, registries and matrix, and the trace of each element to code and instance data.

**The finish line (the test he can run).** On the final head, `uv run --frozen docs/architecture/check.py` exits 0 and `scripts/check.sh --full` exits 0 (this includes the clean-install test the release readiness record lists as not yet run). The check fails if an element of D-7 has no trace row or a cited path does not exist, if an entry or matrix cell of the registries is missing from the note, or if a future-work row, routed need or open review observation has no row in D-13. He then reads two short records: the cold read (U5) and the top of D-13.

## What remains of WP8 (release readiness is WP8's, not repeated here)

Done and merged: licences, bounded requirements, the four-distribution build, the readiness record and runbook, the heavy and light paths, the user, operator and reference documents. **WP7 U3 owns two things WP8 left:** the author's guide (`docs/guide/author.md`, W-C2: the contract elements an author needs, mission R-16) and the refresh of `docs/release/readiness.md` (still dated `820bb896`; W-E). **The agentic getting-started path is WP6b-2's** (B5, `docs/guide/agentic.md`). **Remaining, WP8's own:** W-E's revision of the other documents as WP6e left them, with `WP8-review.md`. The clean-install test belongs to the final gate: the final `--full` (finish line) is the clean-install evidence. Publishing, tags, tokens and the upstream scat-tools licence file stay the chief engineer's (runbook).

## Goals

- **G1. D-7 complete at the level of logic** (mission G5, D-7): the account of the process and domain entries, the two registries, the nine-pairing matrix and its couplings, added to the note that exists; stale "left to WP7" flags closed.
- **G2. Every element traced** (mission R-8): each element id of D-7 to where it lives in the code and to the instance data that uses it, checked by a script in the fast tier.
- **G3. D-8 closed:** the decisions log's lists that the mission names (changed SCAT tests, trade-study records, amendments) complete, the breakdown in its final state, and the tidiness pass (stale markers and drift, nothing else).
- **G4. D-13:** the ranked record of recommended future work (mission G9).
- **G5. The cold read** (mission's definition of good, bounded): one fresh reader tests whether a third pairing can be assembled from D-7.

## Non-goals

- **The physical level in D-7.** It stays in the trade studies; the note links them (mission D-7: at the level of logic).
- **Release steps and publishing** (WP8, the chief engineer): see above. A `readme` per distribution for the PyPI page: FW-33.
- **More than one cold-read pass, and building the corpus catalogue's pairing in full:** FW-30.
- **A derived or semantic trace** (from annotations; checking that a cited element is really used there, beyond that the path exists): FW-31.
- **Reorganising `docs/`, retiring superseded records, deleting parked `feature/FW-n` branches, refactors:** FW-32. The tidiness pass fixes stale markers only.
- **Fixing anything WP6e, the reviews or the trace finds**, except a block against an R-item of this scope or a gate red (the 23 Dec convergence rules). Everything else becomes a D-13 row.
- **Hardening:** no new bounded-text, hostile-input or reachability nets (FW-1 to FW-17 stand as recorded).
- **Changes to `src/byoo/`, `packages/`, SCAT's tests, `MISSION.md`.** WP7 is documents, one check script and its test.

## Units

Each is one concern, about 600 changed lines or fewer, built by one agent on its own branch, reviewed by a fresh reviewer, merged through the PM's gate. Sizes are rough (default 9).

| Unit | Concern | Size | Test list (red first where it is code) | Waits on |
|---|---|---|---|---|
| **U1** the pairings account | `docs/architecture/pairings.md`: the entries (SCAT, ANT, glossary, agentic), the two registries, the matrix with each outcome and coupling, in the contracts' terms, no code walk; `logical.md`'s flags and "left to WP7" closed; its changes of WP6b-1 and WP6f read in | M | every registry entry and matrix cell (read from the registry itself) is named; a planted missing cell fails; no "WP7", "planned" or "coming" marker left in D-7; links resolve | WP6b-2 accepted |
| **U2** the trace (R-8) | `docs/architecture/trace.md` (a row per element id: code paths, instance-data paths or "none yet" with the reason) and `docs/architecture/check.py` in the fast tier, beside `docs/contracts/check.py` | M | every id of D-7 has a row; every cited path exists; a planted missing row and a planted bad path fail; the check runs in `scripts/check.sh` | **may start now** on `check.py`, its tests and the rows for elements whose code and data are on `dev` (the base, the contracts, SCAT, ANT, the surface); **needs WP6b-2 merged** (the entries' and registry's paths) and U1's `pairings.md` (the id list for the entries and matrix) for the remaining rows, so it finishes after U1 |
| **U3** D-8 close, the author's guide, readiness and tidiness | `work-packages/D-8-close.md`: the changed SCAT tests with reasons (mission R-4), the trade-study records (R-12), the amendments and R-10 raises, the breakdown's final state, pointers to the decisions files; stale markers closed (`Decision: pending` in studies, "coming", "planned"); **`docs/guide/author.md`** (an author from an empty entry to a registered entry and an assembled pairing or a named refusal, the contract elements an author needs, how an entry reaches a hosted service; mission R-16, WP8 W-C2's text of need H-7, H-18); **the refresh of `docs/release/readiness.md`** to the final head (WP8 W-E) | S to M (if the PM finds it over about 600 changed lines it splits as U3a the D-8 close and tidiness, U3b the author's guide and readiness; one unit is preferred) | the changed-test list equals `git diff --name-only` of `packages/scat-tools/tests` since the import; every `docs/**/studies` header and every guide index carries no stale marker; every trade study appears; **`author.md`: every element a declaration supplies (the PC and DC elements marked as supplied by an entry, PC-33, PC-34, DC-14) and every assembly reason `RR-n` is cited at least once (a coverage test as `tests/guide/test_author_coverage.py` in WP8 W-C2), its worked entry assembles, its links resolve; `readiness.md`: names the final head and the distributions' checks as they stand, no stale commit, a planted stale hash fails** | the lists and the author's guide now (the contracts are on dev; its registry paragraph reads WP6b-2's registry once merged); the markers and the readiness refresh last (after WP6e and WP8 W-E) |
| **U4** D-13, the ranked record | `docs/recommended-future-work.md`: each item with why it matters, a rough size, what it depends on, a rank | M | every FW row, every need routed to D-13 (ANT N-3, N-5, N-7, N-8; the surface's candidates; the amendment candidates left open in `traceability.md`), every open observation of `WP6b-1-review.md`, `WP6f-review.md`, WP6b-2's and WP6e's reviews, and every finding WP6e set aside, has a row with all four fields; a planted missing row fails | **may start now** on the sources that exist (FW-1 to FW-33, the routed needs, `WP6b-1-review.md`, `WP6f-review.md`, the candidates in `traceability.md`); **needs `WP6b-2-review.md`** (its open observations) and **`WP6e-review.md` and its set-aside findings** for the last rows and the closing test, so it closes when WP6e is accepted |
| **U5** the cold read | `docs/architecture/cold-read.md`: one fresh agent is given D-7 and the documents it cites, not the code, and the corpus direction (`notes/directions/corpus-catalogue.md`); it writes the third pairing's two declarations as far as that note states them and runs them through the base's assembly; the record names where it stuck; each gap is fixed in the note; one round | S | the record shows the declarations assembled or refused with a reason the assembly checks name; every "stuck" has a fix in D-7 and a re-read of that part; the fixture is a test fixture, not a registry entry | U1, U2 |

Order: U3's lists and the author's guide, U2's checker and its existing-element rows, and U4's rows from the sources that exist start on approval; U1 starts when WP6b-2 is accepted, and U2 finishes after U1; U4 closes and U3's markers and readiness refresh come after WP6e (and WP8 W-E); U5 after U1 and U2. About 5 agent-days.

## Deliverables and requirements

| ID | Deliverable | Serves |
|---|---|---|
| D-1 | `docs/architecture/pairings.md`; `logical.md` brought current (U1) | G1 |
| D-2 | `docs/architecture/trace.md`, `docs/architecture/check.py` (U2) | G2 |
| D-3 | `work-packages/D-8-close.md`; the tidiness fixes; `docs/guide/author.md`; `docs/release/readiness.md` refreshed (U3) | G3 |
| D-4 | `docs/recommended-future-work.md` (U4) | G4 |
| D-5 | `docs/architecture/cold-read.md` and its fixes to D-7 (U5) | G5 |

| ID | Requirement | Checked by |
|---|---|---|
| R-1 | D-7 names every registry entry and matrix cell, with each outcome and coupling (mission D-7, G5) | U1's tests; `check.py` |
| R-2 | Every element of D-7 is traced to code and to instance data (mission R-8) | `check.py` exit 0; a reviewer's probe of five rows against the files |
| R-3 | D-13 holds every row, routed need and open observation of the sources in U4, each ranked with why, size and dependencies (mission D-13) | U4's tests; the reviewer reads the top ten |
| R-4 | D-8 is closed: changed SCAT tests, trade studies, amendments, final breakdown (mission D-8, R-4, R-10, R-12) | U3's tests |
| R-5 | One cold read is recorded and its gaps fixed (mission definition of good) | `cold-read.md` against U5's list |
| R-6 | No stale status marker in the documents a user or maintainer reads | U3's scan |
| R-9 | The author's guide covers every contract element an author needs (mission R-16), and `docs/release/readiness.md` is refreshed to the final head | U3's coverage test and readiness test |
| R-7 | The package touches only documents, `check.py`, its test and `scripts/check.sh`'s one step | `git diff --stat -- src packages` is empty; the fast check |
| R-8 | The finish line holds on the final head | the PM's final `--full`, its verdict in `work-packages/evidence/` |

## Definition of good

A maintainer who has not met byoo reads D-7 and knows what a fourth entry takes, finds the code and the data for any element in one lookup, and the chief engineer reads D-13 and picks his next package from it without asking anyone.

## Definition of good enough

R-1 to R-9 met, each check run and its output kept in `WP7-review.md`; every D-13 row ranked; the cold read's gaps fixed or in D-13; the ACE has recorded its own `scripts/check.sh --full` at the final merge.

## Definition of done

Good enough is met, **no open item remains unresolved**, and the supervisor has accepted the work by the acceptance record above.

## Agent's defaults

1. **Homes** (all new, none in `src/` or `packages/`): `docs/architecture/pairings.md`, `trace.md`, `check.py`, `cold-read.md`; `docs/recommended-future-work.md`; `work-packages/D-8-close.md`; `docs/guide/author.md` and the refreshed `docs/release/readiness.md` (U3). `check.py` runs in the fast tier like `docs/contracts/check.py` *(U1 to U5)*.
2. **Granularity of the trace:** per element id, at module or file level, not lines. Contract elements (PC, DC, CC, AX) keep the trace of `traceability.md` table B and are not re-traced *(U2)*.
3. **A row that cannot be made** (an element with no code or no data, and no reason) is a block against R-2 and is fixed; "none yet" with a stated reason is a valid row *(U2)*.
4. **The ranking** is by what the chief engineer's own use is likeliest to meet, then breadth of benefit, then size; size is S, M or L as in WP8; he may reorder *(U4)*.
5. **The cold read** uses the corpus catalogue as the third pairing (the mission's own example); the reader is a fresh agent with no access to the code; one round; the fixture is a test fixture *(U5)*.
6. **WP7 counts toward zero remaining** (reversed by the ACE, 23 Dec 20:58). The chief engineer said that at zero he gets onboarding, documentation and future work, and D-13 and the architecture note are those. His first use, WP6e's walk, may begin before WP7 ends; WP7 runs beside it.
7. **Inputs of other packages** (WP6b-2, WP6e, WP8) are used as they are accepted; WP7 does not edit their records or files, only reads them, except `docs/guide/author.md` and `docs/release/readiness.md`, which WP8 hands to U3 (ACE, 23 Dec 20:58).
8. **Tidiness** means a scan for a fixed list of stale-marker phrases in tracked documents outside `work-packages/` records and `packages/scat-tools/`, and the fix of each hit.
9. **Sizes** are S about half a day, M about one agent-day.

**Rows for `work-packages/future-work.md`:**
FW-30, a second cold read of D-7 and the corpus pairing built in full, set aside because one pass finds what a reader stumbles on; FW-31, a trace derived from code annotations and checked for use, not only existence, set aside because path existence serves the cold read; FW-32, reorganise `docs/` (users, builders, studies), retire superseded records, delete parked branches once their donors are used, set aside as cosmetic; FW-33, a `readme` field per distribution so the PyPI page shows more than the summary line, set aside because the upload works without it (`docs/release/readiness.md`). They are in `future-work.md` (numbered after WP6b-2's FW-18 to FW-23 and WP6e's FW-24 to FW-29, the ACE's ruling of 23 Dec 20:58).

## Open decisions (for the ACE)

None. Defaults 1 to 9 (default 6 as the ACE reversed it), as one item.

## Inputs read

`ORG.md`; `MISSION.md` (G5, G9, D-7, D-8, D-13, R-8, good enough); `work-packages/breakdown.md` (WP7 row, M3); `MISSION-amendment-4.md`; `MISSION-decisions.md`; `WP6f-review.md`; `WP6b-1-review.md`; `WP8-scope-of-work.md` and `WP8-decisions.md`; `WP6b-scope-of-work.md` (WP6b-2); `future-work.md`; `board.md`; `docs/architecture/logical.md`; `docs/contracts/traceability.md`; `docs/release/`; `docs/guide/README.md`; `docs/ant/needs.md`; `docs/surface/needs.md`; `notes/directions/`. Not read: `dsg-ant-private`. No command was run inside the ant-rdf or glossary-complex clones; no test, docker or uv was run.
