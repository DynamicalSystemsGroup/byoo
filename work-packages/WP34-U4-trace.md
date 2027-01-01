# WP34-U4: trace of the recommendation, the records and the closing check list

The unit writes D-4, `notes/mission-3/research/hookup-layer/recommendation.md`, brings `platforms.md`'s Google Drive actuation call into line with U3b, and writes D-5's records, under `work-packages/briefs/wp34-common.txt` and `work-packages/briefs/wp34-u4-brief.txt` (as amended at `e85f747b4`: D-4 is `recommendation.md`, as the scope's D-4 row says). Worked in the worktree `WP34-U4`, on branch `WP34-U4` from dev at `179cbb621`, on Fri 01 Jan 2027 from 03:22 to about 03:30 (`TZ=America/New_York date` read at 03:22 and 03:26).

**No private or confidential source was opened, and nothing was run.** The confidential KOI-net specification and the private repository that holds it were not opened; no private repository was read or named. No code from a candidate or a clone was run, no reference clone was read, no live workspace was touched, no credential or token was used, and no web page was fetched: the unit reads only byoo's files, and each public page it relies on is cited, with its date read, in the unit file that read it. Its only arithmetic is the closed-form check in D-4's section 3, done by hand from D-2's cells.

## What was read in the repository

`AGENTS.md`; the two briefs (and the amendment `e85f747b4`); `work-packages/WP34-scope-of-work.md` whole; `work-packages/WP34-decisions.md` (all rows); `work-packages/MISSION-3-decisions.md`, Fri 01 Jan 2027, 01:53 (both rows), 01:54, 01:56; `notes/mission-3/research/hookup-layer/README.md`, `layers.md`, `platforms.md` and `gaps.md`, whole; the traces `WP34-U1-trace.md` to `WP34-U3b-trace.md`; `notes/mission-2/architecture/contracts/bindings.md`, the C-B1 invariants table and C-B2.6; `notes/mission-3/design/whole-design-review.md`, H6; `work-packages/board.md`, `INDEX.md` (WP34's row) and `WP33-progress.md` (the form); `docs/vocabulary/glossary.md`, section 8; `scripts/vocabulary-prose-terms.txt`; `tests/scripts/test_record_pointers.py`.

## Calls made, with their reasons

1. **D-4's file.** `recommendation.md`, as the scope's D-4 row names it and the amended brief says; the README is left as D-1.
2. **The layer call holds.** The scope lets U4 change it only for a gap D-3 found that D-2's cells did not see. Five such gaps are named with their clauses (D-4, section 3). The one that fits no existing criterion, reading hookups holding write powers (P-3, R-11), was run as a sensitivity, an eighth criterion outside D-1's frame, with cells read from D-3's powers tables, and the totals checked at 0.14 and swept in closed form: C leads at every weight, ties E at 1.0, and KOI-net is fifth before and after. The other gaps were applied as cell moves (A's criterion 2 to 2; C's and E's criterion 3 to 3) and together: C 3.86, A 2.24, fifth. Since nothing changes, `layers.md` is not edited and R-3's "shown rescored both ways" is met by the before and after totals; no draws were run, and none is claimed.
3. **Platforms.md.** The Drive actuation call now reads U3b's revision (pre-generated IDs first, the hosted MCP server for updates), with one line citing `gaps.md`; GD-1's alternatives paragraph gains one sentence naming (d) and the revised default, so the file does not contradict its own call. Nothing else in it changes.
4. **H6's labels.** D-4 uses the packet's labels, (a) every record the check read, (b) the write's scope only, (c) only writes the platform refuses, which are `gaps.md`'s (ii), (i) and (iii).
5. **The findings.** The scope asks for the findings for his review, a sensor-labelled component with a write scope among them. Six are listed; only H6 asks a ruling, and it is already in the packet (02:49). Whether any other enters the packet is the ACE's call; D-4 states none changes a contract's meaning.
6. **Traces.** U1 to U3b each state, in their second paragraph, that no private or confidential source was opened and nothing was run; no sentence was added.
7. **Progress.** `WP34-progress.md` did not exist; it is written with rows from the decisions file and the commit log, and says so.
8. **The standing rule of 02:22.** No new gap is deferred: each in D-4's section 3 is stated with its clause and its totals. No past trade is reopened by this unit's evidence beyond what U3b already re-traded (S9); D-2's "No platform takes a key" is narrowed in D-4 by U3b's E4, with no cell moved.

## The closing check list, for the ACE's acceptance review

Each deliverable and requirement of the scope, with where it is met and how to check it. Open items are marked **open**.

| Item | Where it is met | How to check |
|---|---|---|
| D-1, the method | `hookup-layer/README.md`, merged before any score (`ddc894320`, 02:21) | Its sections 2 to 7 against the scope's D-1 row |
| D-2, the layer trade | `layers.md`: cells, totals, sweeps, 20,000 weight draws and 20,000 cell shifts at seed 4, at both candidate sets; the recommended layer and what reopens each loser (section 5) | Sections 2, 3 and 5 |
| D-3, the platforms | `platforms.md`: 22 powers-table rows; findings; a call per platform; KOI-net's absence at Drive with where the search looked; the Drive actuation call as U3b revised it | Section 4 lists every component; a grep for each id finds one row (22 found by U4) |
| D-4, the summary | `recommendation.md`: the layer and the three calls (1), the clauses met or needed (2), the gaps D-2 did not see (3), the call outside the layer and its cost (4), KOI-net's place (5), the findings with the sensor-labelled components holding write powers (6) | Against the scope's D-4 row |
| D-5, the records | `WP34-decisions.md`; `WP34-progress.md`; `WP34-U1-trace.md` to `WP34-U4-trace.md`, with U3b's trace besides; `board.md` (U1 to U4 rows); WP34's row in `INDEX.md`, pointing to `hookup-layer/README.md`; the research index not edited | The files exist; `pytest tests/scripts/test_research_record.py` |
| R-1, criteria traced | `README.md`, section 3; U3b's W1 to W5 and R1 to R4 (`gaps.md`, section 2); D-4's criterion 8 (P-3, R-11) | A fresh read against the clauses |
| R-2, fixed before scoring | U1 merged at 02:21 before U2's first commit (`bcaf46874`); NiFi's addition recorded (02:34) and the trade shown at both sets; the eighth criterion a sensitivity, D-1's frame unchanged (`WP34-decisions.md`, 03:30) | `git log --format='%h %ad %s' --date=iso -- notes/mission-3/research/hookup-layer` |
| R-3, no bias | `layers.md`, sections 4 and 8; `gaps.md`, section 7; D-4, sections 3 and 5: KOI-net's total, rank and flip points, before and after D-4's gaps | A fresh review bounded to R-3, told to look for a lean either way |
| R-4, every candidate, every platform | `layers.md`, sections 1 and 6 (NiFi, StackStorm, Kestra); `platforms.md`, the components of each platform and section 4; the public KOI-net node that acts (the Slack bridge) found; Drive judged for KOI-net from public material only | A fresh review |
| R-5, sources | Each unit file's source list, with the date read | The reviewer opens each cited link |
| R-6, private and confidential | Each trace's second paragraph; no file names or quotes a private repository | The reviewer, told privately which names to look for, reads the files; **open** until that review |
| R-7, nothing runs | Each trace's second paragraph | A fresh review |
| R-8, numbers reproduce | `layers.md` (rerun by U2's review, WP34-decisions 02:36); `gaps.md` (its fresh review was briefed to rerun them, WP34-decisions 02:48); D-4's section 3, closed form | A rerun by the acceptance reviewer, output in the review; **open** until then |
| R-9, no outward change | The units' commits touch only `hookup-layer/` and the traces; U4 adds `recommendation.md`, `WP34-progress.md`, this trace, the board and WP34's INDEX row | `git log --after="2026-12-31 00:00" --format= --name-only --grep='^WP34-U' \| sort -u`; at the gate, `git diff --name-only` over WP34's merge commits |
| R-10, method | Each unit reviewed fresh (U1 to U3b); U4's review **open**; glossary words; no AI attribution; times from `date` | The three checks below; `git log --format=%B --grep='^WP34' \| grep -ci co-authored` gives 0 |
| R-11, classed by powers | `platforms.md`'s tables; the sensor-labelled components with write powers (S-A1, G-D2, D-D2) in D-4's findings | The grep above; a fresh review spot-checks scopes against manifests or code |
| Good enough | D-1 to D-5 written; R-1 to R-11 as above | **Open**: U4's fresh review; a fresh review of the package bounded to R-1 to R-11; `scripts/check.sh --full` and CI on dev at the merge gate |
| Done | Good enough, no open item, the ACE's acceptance recorded | H6 waits for him; it does not hold the trade, which carries both readings (`gaps.md`, section 5) |

## Checks

Run in the worktree before the commit:

```
$ uv run --frozen ruff format --check notes/mission-3/research/hookup-layer
5 files already formatted
$ uv run --frozen python scripts/check_vocabulary.py --terms scripts/vocabulary-prose-terms.txt --base notes/mission-3/research/hookup-layer
vocabulary: no listed word in notes/mission-3/research/hookup-layer (13 terms, 0 allowed hits)
$ uv run --frozen pytest tests/scripts/test_no_local_paths.py tests/scripts/test_research_record.py tests/scripts/test_record_pointers.py -q
206 passed in 2.90s
$ git log --after="2026-12-31 00:00" --format= --name-only --grep='^WP34-U' | sort -u
notes/mission-3/research/hookup-layer/README.md
notes/mission-3/research/hookup-layer/gaps.md
notes/mission-3/research/hookup-layer/layers.md
notes/mission-3/research/hookup-layer/platforms.md
work-packages/WP34-U1-trace.md
work-packages/WP34-U2-trace.md
work-packages/WP34-U3-trace.md
work-packages/WP34-U3b-trace.md
```
