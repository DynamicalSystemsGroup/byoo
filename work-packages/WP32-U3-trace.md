# WP32-U3: trace of the state machines and verification survey

Unit U3 of WP32 (`work-packages/WP32-scope-of-work.md`, D-1 family (3); the common brief `work-packages/briefs/wp32-common.txt`), written in the worktree `WP32-U3` from Thu 31 Dec 2026, 17:35, to 17:39 (`TZ=America/New_York date`). Output: `notes/mission-3/research/reuse/state-machines.md`.

## What was read in the repository

- `AGENTS.md`; the scope; `MISSION-3-decisions.md` rows of 31 Dec 2026, 15:47 (the sixth sitting: 8.1 (b), Q2 (b), Q3), 17:17 and 17:21.
- `notes/mission-2/architecture/contracts/adapter.md` (C-B5 whole), `parts.md` (C-P2.5, C-P2.11, C-P4.1, C-P4.5, C-P4.7 to C-P4.13), `bindings.md` (C-B3.8, C-B3.13), as on `dev` at 4c7f8d7e6 (C-B2 0.6, C-B3 0.8, C-B5 0.14, C-P3 0.5, C-P4 0.6), with C-P3.5's two switches, *wait* and *judge again*, read after the merge.
- `notes/mission-3/design/sequencing.md` (E-1 to E-12, sections 4 to 9).
- `notes/mission-3/research/sequencing/sources-ledgers.md` and `sources-blockscience.md`, for their source ids (B6 is cited).
- `WP30-decisions.md` (09:19, 09:41, 11:33, 15:02, 15:14), `WP28-decisions.md` (08:04, 08:18), `MISSION-3-decisions.md` (30 Dec 2026, 14:30), to name the calls a candidate would revise.
- `docs/vocabulary/glossary.md` sections 7 and 8, and `scripts/check_vocabulary.py` with its prose terms, so the file avoids section 8's words and glosses the outside ones once.

## How the web was searched

Release facts were taken from each project's registry or repository on 31 Dec 2026: PyPI's JSON for sismic, python-statemachine, transitions, hypothesis and pyscxml; GitHub's API (licence, last push, stars, latest release) for xstate, tlaplus, apalache, P, quint, 4diac FORTE and IDE, ptII, qpc, qpcpp, kind2, fizzbee, transitions, python-statemachine, sismic and hypothesis; NuGet's registration index for P's compiler package. Feature facts were taken from each project's own pages, listed in the file's Sources lines with the date read. Searches: TLA+ trace validation; the AWS correctness article; Heptagon; Rodin's latest release.

Pages tried and not used: the CACM and ACM Queue pages of *Systems Correctness Practices at Amazon Web Services* (both refused the fetch, HTTP 403), so P's users are taken from P's own page; event-b.org (certificate error), so Rodin is read from its wiki and Wikipedia; Kind 2's documentation site (404), so Kind 2 is read from its repository; fizzbee.io (no text served), so FizzBee is read from its repository README. Heptagon's opam and ENS pages were seen in search results and not opened, and the file says so.

## Calls made in writing (the writer's, revisable under 17:17)

1. **Runtime and verification candidates are split** into two summary tables, as the unit's brief asks, and the entries follow in that order (runtime first).
2. **Kind 2 and Heptagon** are treated with Lustre: Heptagon inside the Lustre entry, Kind 2 as its own verification entry, since it is a check and not a runtime.
3. **Stateflow and FizzBee are set aside** with one line each: Stateflow is proprietary and hosted in MATLAB, so beyond C-B5.25's table it has no runtime fit; FizzBee overlaps Quint and P with less behind it.
4. **Lustre's "Would change" names one low-level call and two contracts' meanings**: a fixed batch bound is a sizing rule fixed in the base, against C-P4.7, C-P4.8 and C-B5.30's last sentence (his direction, `WP28-decisions.md` 08:04: a contract's meaning), and brings into the rules the kind of bound `WP30-decisions.md` 09:41 (4) left to phase 4 (a low-level call); a fixed working state is against C-B5.16's growth (his rulings of 30 Dec 2026, 14:30 (4.5), and 31 Dec 2026, 15:47 (Q2 (b)): a contract's meaning). SCXML's names his direction of 08:04 (signals first, a contract's meaning) and `WP30-decisions.md` 09:41 (2) (the closed list, a low-level call). No other entry revises a call: the statechart engines carry C-B5.25 as it stands, and the verification tools change nothing.
5. **"Meets as they stand" for a verification tool** is read as "every contract, as a check": a check reads the contracts and changes none.
6. **Claims without a page read behind them were dropped** in a self-review: production users not named on a page read (Sismic, XState, QP), the TLA+ Foundation's hosting, and the trace validation paper's adoption by named projects (from a search summary, not the abstract read).

## Review round (Thu 31 Dec 2026, 17:49)

The coordinator's review, PASS WITH FIXES, B1 to B9 and N1 to N10, was applied after merging `dev` into the branch (1b4a3d625). Three departures from its text, each checked against a source:

- **N5, Heptagon's date.** The review gave "in opam since 29 May 2024". The ocaml.org page shows no date for 1.05.00; opam-repository's history for `packages/heptagon/heptagon.1.05.00/opam` begins on 18 Jun 2018 ("Heptagon version 1.05.00"), a change of 10 May 2024 marks it incompatible with OCaml 5.0, and its last change, 29 May 2024, only adds hashes, the review's date. The file says that, citing the opam-repository path. The licence, GPL-3.0-or-later, is read from that opam file, since the ocaml.org page names none.
- **B5, Apalache.** The features page says temporal properties are checked by a liveness-to-safety transformation and that WF and SF must be written by hand; it does not itself say "bounded", which rests on the home page's bounded modes. The review's wording is kept with both pages cited.
- **B6, Rodin.** The main page dates 3.10 to 2 Jul 2026 and the workshop to 18 and 19 May 2026, as the review says. "Updated under a French ANR project" came from a search summary only and was dropped.

## Low-level calls challenged

None.

## Checks

- `uv run --frozen ruff format --check notes/mission-3/research/reuse/state-machines.md`: already formatted.
- The prose vocabulary check over `notes/mission-3/research/reuse` (terms only): no listed word. The check as `scripts/check.sh` runs it: no listed word.
- Line count: 257, under the 300 ceiling, before and after the review round.

No private source was opened; no local clone was read.
